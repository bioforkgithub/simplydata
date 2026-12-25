"""The memory guard (src/simplydata/_memory_guard.py) and memory batch 1: SciPy's resampling in batches.

(a) need_memory refuses BEFORE anything big is made: above the fixed limit of one word (2 GB, the same on every
    computer) or above half of the free memory (monkeypatched here), quickly and without allocating;
(c) the resampling words stay linear: twice the values take less than 2.5 times the memory (tracemalloc, in a
    fresh process; on Linux that process also gets RLIMIT_AS, 2 GB above what its imports reserved, so a mistake
    cannot take the machine down);
(d) the answers are identical: every word that resamples gives exactly the same numbers with small batches as with
    one batch, and one batch is exactly SciPy's call without batch= (the call before memory batch 1). The one
    exception is explain(interval_by="bootstrap") on a big table: its BCa jackknife of a vector of effects, split
    into batches, gives the same ends to about 1e-15; small and medium tables go in one batch, bit for bit.

The batch= spy test and the linear test fail on the code before memory batch 1 (no batch= was passed, and the BCa
jackknife held rows x rows at once). GB is 1,000,000,000 bytes.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import textwrap
import time
import tracemalloc

import numpy as np
import pandas as pd
import pytest
from scipy import stats

import simplydata as sdata
from simplydata import SimplydataError
from simplydata import _memory_guard as guard
from simplydata.table import resampling
from simplydata.table.resampling import (average, bootstrap_interval, correlation, difference_in_averages,
                                         resample_p)

GB = 10 ** 9


@pytest.fixture(autouse=True)
def _fresh_limit():
    guard._set_word_limit(None)
    yield
    guard._set_word_limit(None)


def _free(monkeypatch, gigabytes):
    monkeypatch.setattr(guard, "_ask_free_memory", lambda: None if gigabytes is None else int(gigabytes * GB))


def _batch(monkeypatch, values, batch):
    """Make batch_for(values) give `batch` (the budget of one batch, in bytes)."""
    monkeypatch.setattr(guard, "BATCH_BUDGET", batch * guard.BYTES_PER_RESAMPLED_VALUE * values)
    assert guard.batch_for(values) == batch


def _one_batch(monkeypatch):
    """A budget so big that every call gets one batch: the same as SciPy without batch=."""
    monkeypatch.setattr(guard, "BATCH_BUDGET", 10 ** 15)


def _rows(result):
    return result._frame.to_pandas().to_dict("records")


# ---------------------------------------------------------------- the helper itself
def test_pairs_pair_bytes_and_batch_for():
    assert guard.pairs(30_000) == 449_985_000
    assert guard.pairs(3, 4) == 12
    assert guard.pair_bytes(30_000) == 449_985_000 * 8
    assert guard.pair_bytes(10, 20, bytes_per_pair=4, copies=3) == 2400
    assert guard.batch_for(1000) == 256_000_000 // 24_000 == 10_666
    assert guard.batch_for(10 ** 9) == 1  # never 0
    assert guard.batch_for(100, bytes_per_item=8, budget=8000) == 10


def test_batch_for_tables_never_makes_a_batch_scipy_reads_as_one_table():
    """SciPy's fisher_exact tells one random table from a batch by size: every batch (the last too) must hold more
    cells than the total count. 8 x 21 = 168 cells, 23,000 counts: batch_for gave 99,864 (16 bytes a value), whose
    last batch of 136 tables holds 22,848 cells, read as one table (ValueError)."""
    assert guard.batch_for_tables(100_000, 168, 23_000) == 50_000  # divides 100,000; 50,000 x 168 > 23,000
    assert guard.batch_for_tables(100_000, 6, 54) == 100_000  # fits the budget: all at once, as SciPy alone
    small = 1000 * 168 * guard.BYTES_PER_RESAMPLED_VALUE
    assert guard.batch_for_tables(100_000, 168, 23_000, budget=small) == 1000
    for cells, total, budget in ((168, 23_000, small), (6, 10_000, 997 * 6 * 24), (40, 3_000, 77 * 40 * 24)):
        batch = guard.batch_for_tables(100_000, cells, total, budget)
        assert 100_000 % batch == 0 and batch * cells > total, (cells, total, batch)
    assert guard.batch_for_tables(100_000, 6, 10 ** 9, budget=6 * 24 * 10) == 100_000  # none fits: all at once


def test_refuses_above_the_fixed_limit_whatever_the_free_memory(monkeypatch):
    _free(monkeypatch, 64)
    with pytest.raises(SimplydataError) as error:
        guard.need_memory("add_clusters", 3.2 * GB, "a distance for each of the 450 million pairs of the 30,000 rows",
                          "Give fewer rows, or use test_method=\"k-means\".")
    text = str(error.value)
    assert text.startswith("add_clusters() would need about 3.2 GB of working memory for a distance for each of the "
                           "450 million pairs of the 30,000 rows, more than one word may use (2.0 GB; ")
    assert "stopped before starting" in text and text.endswith('use test_method="k-means".')
    guard.need_memory("add_clusters", 1.9 * GB, "pairs", "Give fewer rows.")  # under both limits: no refusal


def test_sizes_just_over_the_limit_never_read_as_the_limit(monkeypatch):
    _free(monkeypatch, 64)
    with pytest.raises(SimplydataError, match=r"about 2\.04 GB of working memory .*one word may use \(2\.00 GB;"):
        guard.need_memory("add_clusters", 2.04 * GB, "pairs", "Give fewer rows.")
    with pytest.raises(SimplydataError, match=r"about slightly more than 2\.000 GB of working memory"):
        guard.need_memory("add_clusters", 2 * GB + 1, "pairs", "Give fewer rows.")


def test_the_free_memory_of_a_container_counts(tmp_path):
    (tmp_path / "memory.max").write_text("4000000000\n", encoding="ascii")
    (tmp_path / "memory.current").write_text("2500000000\n", encoding="ascii")
    assert guard._container_room(str(tmp_path)) == 1_500_000_000
    (tmp_path / "memory.max").write_text("max\n", encoding="ascii")
    assert guard._container_room(str(tmp_path)) is None
    assert guard._container_room(str(tmp_path / "nothing here")) is None


def test_refuses_above_half_the_free_memory(monkeypatch):
    _free(monkeypatch, 1)
    with pytest.raises(SimplydataError, match=r"about 0\.6 GB of working memory for .*more than half of the memory "
                                              r"this computer has free now \(1\.0 GB free, so 0\.5 GB at most\)"):
        guard.need_memory("find_distances_between_rows", 0.6 * GB, "the 9,000 x 9,000 distances", "Give fewer rows.")
    guard.need_memory("find_distances_between_rows", 0.4 * GB, "the distances", "Give fewer rows.")
    _free(monkeypatch, None)  # the computer cannot be asked (macOS): only the fixed limit
    guard.need_memory("find_distances_between_rows", 1.9 * GB, "the distances", "Give fewer rows.")


def test_the_limit_can_be_raised_for_the_session_but_never_past_half_the_free_memory(monkeypatch):
    _free(monkeypatch, 64)
    guard._set_word_limit(8)
    assert guard.word_limit() == 8 * GB
    guard.need_memory("add_clusters", 6 * GB, "pairs", "Give fewer rows.")
    _free(monkeypatch, 10)
    with pytest.raises(SimplydataError, match="half of the memory"):
        guard.need_memory("add_clusters", 6 * GB, "pairs", "Give fewer rows.")
    guard._set_word_limit(None)
    assert guard.word_limit() == 2 * GB
    for wrong in (0, -1, "8", True, float("nan"), float("inf"), 1e-12, 0.0009):
        with pytest.raises(SimplydataError, match=r"gigabytes= needs a number of at least 0\.001 \(1 MB\)"):
            guard._set_word_limit(wrong)
    for right, size in ((np.int64(8), 8 * GB), (np.float32(0.5), GB // 2), (0.001, 10 ** 6)):
        guard._set_word_limit(right)
        assert guard.word_limit() == size


def test_use_memory_up_to_changes_only_the_limit(monkeypatch, capsys):
    _free(monkeypatch, 64)
    sdata.use_memory_up_to(gigabytes=np.int64(8))
    out = capsys.readouterr().out
    assert guard.word_limit() == 8 * GB
    assert "Each word may now use up to 8 GB of working memory" in out and "the answers never change" in out
    guard.need_memory("add_clusters", 6 * GB, "pairs", "Give fewer rows.")
    sdata.use_memory_up_to()
    assert guard.word_limit() == 2 * GB and "up to 2 GB of working memory again" in capsys.readouterr().out
    with pytest.raises(SimplydataError, match="at least 0.001"):
        sdata.use_memory_up_to(gigabytes=1e-12)
    with pytest.raises(SimplydataError, match="use_memory_up_to"):
        sdata.use_memory_up_to(gigabyte=8)  # a wrong option name gets the friendly sentence
    assert "use_memory_up_to" in sdata.__all__


def test_refusal_comes_before_any_allocation(monkeypatch):
    _free(monkeypatch, 1)

    def word(rows):
        guard.need_memory("example_word", guard.pair_bytes(rows), f"a distance for each pair of the {rows:,} rows",
                          "Give fewer rows.")
        return np.ones((rows, rows))  # would be 80 GB: never reached

    tracemalloc.start()
    start = time.perf_counter()
    with pytest.raises(SimplydataError, match="100,000 rows"):
        word(100_000)
    seconds = time.perf_counter() - start
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    assert seconds < 2 and peak < 50 * 2 ** 20


def test_the_sympy_helper_reads_the_free_memory_through_the_guard_without_importing_simplydata():
    from simplydata import _sympy_worker

    assert _sympy_worker._memory_free_now.__code__.co_filename.endswith("_memory_guard.py")
    assert _sympy_worker._memory_free_now() > 0
    code = textwrap.dedent(f"""
        import runpy, sys
        found = runpy.run_path({_sympy_worker.__file__!r}, run_name="simplydata_sympy_helper")
        assert 1024 ** 3 <= found["memory_limit"]() <= 4 * 1024 ** 3
        assert not [m for m in sys.modules if m == "simplydata" or m.startswith("simplydata.")], "imported simplydata"
        print("ok")
    """)
    done = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, timeout=120)
    assert done.returncode == 0 and done.stdout.strip() == "ok", done.stderr


def test_the_sympy_helper_still_starts_when_the_guard_file_cannot_be_loaded(tmp_path):
    from simplydata import _sympy_worker

    alone = tmp_path / "_sympy_worker.py"
    alone.write_text(open(_sympy_worker.__file__, encoding="utf-8").read(), encoding="utf-8")  # no guard next to it
    code = textwrap.dedent(f"""
        import runpy
        found = runpy.run_path({str(alone)!r}, run_name="simplydata_sympy_helper")
        assert found["_memory_free_now"]() == 2 * 1024 ** 3 and found["memory_limit"]() == 1024 ** 3
        print("ok")
    """)
    done = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, timeout=120)
    assert done.returncode == 0 and done.stdout.strip() == "ok", done.stderr


# ---------------------------------------------------------------- (d) the same answers
RNG = np.random.default_rng(20261128)
A, B = RNG.normal(10, 2, 23), RNG.normal(11, 2, 19)
X = RNG.normal(size=31)
Y = X + RNG.normal(size=31)


def test_one_batch_is_scipys_call_without_batch():
    """What a huge budget gives (batch above both the resamples and the values) is SciPy's call without batch=."""
    for method in ("BCa", "percentile", "basic"):
        plain = stats.bootstrap((X,), np.mean, n_resamples=999, method=method, rng=np.random.default_rng(1))
        big = stats.bootstrap((X,), np.mean, n_resamples=999, method=method, batch=10 ** 9,
                              rng=np.random.default_rng(1))
        assert plain.confidence_interval == big.confidence_interval
    plain = stats.permutation_test((A, B), difference_in_averages, n_resamples=999, rng=np.random.default_rng(1))
    big = stats.permutation_test((A, B), difference_in_averages, n_resamples=999, batch=10 ** 9,
                                 rng=np.random.default_rng(1))
    assert plain.pvalue == big.pvalue


@pytest.mark.parametrize("method", ["bca", "percentile", "basic"])
@pytest.mark.parametrize("vectorized", [True, False])
def test_bootstrap_one_sample_identical_in_batches(monkeypatch, method, vectorized):
    statistic = average if vectorized else (lambda v: float(np.median(v)))
    plain = stats.bootstrap((X,), statistic, n_resamples=999, method=resampling.BOOTSTRAP_METHODS[method],
                            vectorized=vectorized, rng=np.random.default_rng(1)).confidence_interval
    for batch in (7, 37, 998):
        _batch(monkeypatch, len(X), batch)
        low, high, _, _ = bootstrap_interval((X,), statistic, 95, method, 999, 1, vectorized=vectorized)
        assert (low, high) == (float(plain.low), float(plain.high)), batch


@pytest.mark.parametrize("name", ["pearson", "spearman"])
def test_bootstrap_paired_identical_in_batches(monkeypatch, name):
    statistic, vectorized = correlation(name), name == "pearson"
    plain = stats.bootstrap((X, Y), statistic, n_resamples=999, method="BCa", paired=True, vectorized=vectorized,
                            rng=np.random.default_rng(1)).confidence_interval
    _batch(monkeypatch, 2 * len(X), 37)
    low, high, _, _ = bootstrap_interval((X, Y), statistic, 95, "bca", 999, 1, paired=True, vectorized=vectorized)
    if vectorized:  # forced small batches: the same draws; macOS's Accelerate adds a vectorized batch of another size
        assert (low, high) == pytest.approx((float(plain.low), float(plain.high)), rel=1e-14, abs=0)  # in another order
    else:
        assert (low, high) == (float(plain.low), float(plain.high))


@pytest.mark.parametrize("name", ["pearson", "spearman", "kendall"])
def test_bootstrap_paired_of_the_usual_size_is_scipys_own_call(monkeypatch, name):
    # one batch holds everything, so no batch= is given: bit for bit SciPy's own answer on every computer
    statistic, vectorized = correlation(name), name == "pearson"
    plain = stats.bootstrap((X, Y), statistic, n_resamples=999, method="BCa", paired=True, vectorized=vectorized,
                            rng=np.random.default_rng(1)).confidence_interval
    calls = []
    real = stats.bootstrap
    monkeypatch.setattr(stats, "bootstrap", lambda *a, **k: calls.append(k) or real(*a, **k))
    low, high, _, _ = bootstrap_interval((X, Y), statistic, 95, "bca", 999, 1, paired=True, vectorized=vectorized)
    assert calls[-1]["batch"] is None
    assert (low, high) == (float(plain.low), float(plain.high))


def test_bootstrap_of_separate_samples_refuses_when_its_one_batch_would_not_fit(monkeypatch):
    _free(monkeypatch, 64)
    guard._set_word_limit(0.001)  # 1 MB: 999 resamples x 42 values x 24 bytes is 1.007 MB
    with pytest.raises(SimplydataError, match=r"find_interval_of\(\) would need .*999 resamples of the 42 values"):
        bootstrap_interval((A, B), difference_in_averages, 95, "bca", 999, 1)
    bootstrap_interval((A,), average, 95, "bca", 999, 1)  # one sample goes in batches: it fits


def test_bootstrap_of_separate_samples_keeps_one_batch_of_resamples(monkeypatch):
    # SciPy draws each batch sample by sample, so smaller batches would change the draws: one batch of all the
    # resamples, the same interval as before (the BCa jackknife still goes in batches of that size)
    calls = []
    real = stats.bootstrap
    monkeypatch.setattr(stats, "bootstrap", lambda *a, **k: calls.append(k) or real(*a, **k))
    _batch(monkeypatch, len(A) + len(B), 7)
    low, high, _, _ = bootstrap_interval((A, B), difference_in_averages, 95, "bca", 999, 1)
    assert calls[-1]["batch"] in (999, None)  # one batch of all the resamples (None: SciPy's own single batch)
    plain = real((A, B), difference_in_averages, n_resamples=999, method="BCa",
                 rng=np.random.default_rng(1)).confidence_interval
    assert (low, high) == (float(plain.low), float(plain.high))
    seven = real((A, B), difference_in_averages, n_resamples=999, method="BCa", batch=7,
                 rng=np.random.default_rng(1)).confidence_interval
    assert (float(seven.low), float(seven.high)) != (low, high)  # why: batch=7 would have changed the answer


@pytest.mark.parametrize("kind, samples", [("independent", (A, B)), ("paired", (A - 10.5,)), ("pairings", (X, Y))])
def test_shuffling_identical_in_batches(monkeypatch, kind, samples):
    statistic = average if kind == "paired" else difference_in_averages if kind == "independent" else \
        correlation("pearson")
    data, function = samples, statistic
    if kind == "pairings":  # resample_p shuffles the second column only
        first = samples[0]
        data, function = samples[1:], (lambda y, axis=-1: statistic(np.broadcast_to(first, np.shape(y)), y, axis=axis))
    plain = stats.permutation_test(data, function, permutation_type=resampling.KINDS[kind], n_resamples=999,
                                   rng=np.random.default_rng(1)).pvalue
    for batch in (7, 37, 998):
        _batch(monkeypatch, sum(len(s) for s in samples), batch)
        assert resample_p(samples, statistic, kind, shuffles=999)["p"] == plain, batch


def _groups(a=A, b=B):
    return sdata.table(pd.DataFrame({"v": np.concatenate([a, b]), "g": ["a"] * len(a) + ["b"] * len(b)}))


def _same_in_batches(monkeypatch, values, run, batches=(37, 997)):
    """run() with one batch, then with the given batch sizes: all exactly the same."""
    _one_batch(monkeypatch)
    first = run()
    for batch in batches:
        _batch(monkeypatch, values, batch)
        assert repr(run()) == repr(first), batch
    return first


def test_words_compare_averages_and_before_and_after_identical(monkeypatch):
    t = _groups()
    _same_in_batches(monkeypatch, len(A) + len(B),
                     lambda: _rows(t.compare_averages_of("v", for_each_group_in="g", p_value_by="shuffling")))
    pairs = sdata.table(pd.DataFrame({"before": A[:20], "after": A[:20] + RNG.normal(0.5, 1, 20)}))
    _same_in_batches(monkeypatch, 20,
                     lambda: _rows(pairs.compare_before_and_after("before", "after", p_value_by="shuffling")))


def test_word_baumgartner_weiss_schindler_identical(monkeypatch):
    t = _groups()
    got = _same_in_batches(monkeypatch, len(A) + len(B), lambda: _rows(t.compare_averages_of(
        "v", for_each_group_in="g", test_method="baumgartner-weiss-schindler")))
    plain = stats.bws_test(A, B, method=stats.PermutationMethod(n_resamples=9999, rng=np.random.default_rng(1)))
    assert got[0]["p-value"] == plain.pvalue and got[0]["statistic"] == plain.statistic


def test_word_compare_shapes_anderson_darling_identical(monkeypatch):
    c = RNG.normal(10.5, 3, 17)
    t = sdata.table(pd.DataFrame({"v": np.concatenate([A, B, c]), "g": ["a"] * 23 + ["b"] * 19 + ["c"] * 17}))
    got = _same_in_batches(monkeypatch, 59, lambda: _rows(t.compare_shapes_of("v", for_each_group_in="g",
                                                                               shuffles=999)))
    with np.errstate(all="ignore"):
        import warnings

        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            plain = stats.anderson_ksamp([A, B, c], variant="midrank", method=stats.PermutationMethod(
                n_resamples=999, rng=np.random.default_rng(1)))
    assert got[0]["p-value"] == plain.pvalue


def test_words_correlation_shuffling_and_bootstrap_identical(monkeypatch, capsys):
    t = sdata.table(pd.DataFrame({"x": X, "y": Y}))

    def run():
        t.find_correlation_between("x", "y", p_value_by="shuffling", interval_by="bootstrap", resamples=999)
        return capsys.readouterr().out

    _same_in_batches(monkeypatch, 2 * len(X), run)


def test_word_find_interval_of_identical(monkeypatch):
    t = sdata.table(pd.DataFrame({"x": X}))
    for kind in ("bootstrap", "percentile bootstrap", "reverse percentile bootstrap"):
        _same_in_batches(monkeypatch, len(X), lambda: _rows(t.find_interval_of("x", "median", test_method=kind,
                                                                                resamples=999)))


def _big_table_of_counts():
    g = np.random.default_rng(3)
    n = 23_000
    return sdata.table(pd.DataFrame({"a": g.integers(0, 8, n).astype(str),
                                     "b": np.char.add("c", g.integers(0, 21, n).astype(str))}))


def test_fisher_random_tables_on_an_8_by_21_table_of_23000_rows(monkeypatch):
    """The last short batch of random tables made SciPy read it as one table (ValueError); now every batch holds
    more cells than the total, and the p-value is the one of SciPy without batch= (as before memory batch 1)."""
    t = _big_table_of_counts()
    got = _rows(t.compare_counts_of("a", for_each_group_in="b", test_method="fisher"))[0]["p-value"]
    _one_batch(monkeypatch)
    assert _rows(t.compare_counts_of("a", for_each_group_in="b", test_method="fisher"))[0]["p-value"] == got
    monkeypatch.setattr(guard, "BATCH_BUDGET", 1000 * 168 * guard.BYTES_PER_RESAMPLED_VALUE)  # batches of 1000
    assert _rows(t.compare_counts_of("a", for_each_group_in="b", test_method="fisher"))[0]["p-value"] == got


def test_words_counts_by_random_tables_identical(monkeypatch):
    rows = pd.DataFrame({"rating": list("abcabcaabbccabcaab" * 3), "ward": list("xyxyyxxyxyyxyxxyxy" * 3)})
    t = sdata.table(rows)
    _same_in_batches(monkeypatch, 6, lambda: _rows(t.compare_counts_of("rating", for_each_group_in="ward",
                                                                        test_method="fisher")), batches=(997,))
    _same_in_batches(monkeypatch, 6, lambda: _rows(t.compare_counts_of("rating", for_each_group_in="ward",
                                                                        p_value_by="shuffling")))


def test_word_explain_bootstrap_identical_in_one_batch_and_to_1e15_in_batches(monkeypatch):
    """explain(interval_by="bootstrap") bootstraps a vector of effects one resample at a time; split into batches its
    BCa jackknife can move an end in the last bit. So small and medium tables go to SciPy in one batch (bit for
    bit), and only big ones in batches (the same to about 1e-15). batch=1 and 7 show the split here."""
    for seed in range(5):
        g = np.random.default_rng(100 + seed)
        hours = g.uniform(0, 10, 30)
        t = sdata.table(pd.DataFrame({"hours": hours, "marks": 50 + 3 * hours + g.normal(0, 5, 30)}))

        def run():
            return _rows(t.explain("marks", using=["hours"], interval_by="bootstrap", resamples=199))

        _one_batch(monkeypatch)
        first = run()
        monkeypatch.setattr(guard, "BATCH_BUDGET", 256 * guard.MEGABYTE)  # the usual budget: one batch, bit for bit
        assert repr(run()) == repr(first)
        for batch in (1, 7):
            _batch(monkeypatch, 30, batch)
            for row, again in zip(first, run()):
                for key, value in row.items():
                    if isinstance(value, float):
                        assert again[key] == pytest.approx(value, rel=1e-13, abs=1e-13, nan_ok=True), (seed, key)
                    else:
                        assert again[key] == value


def test_every_resampling_word_passes_batch_to_scipy(monkeypatch):
    """Fails on the code before memory batch 1: no batch= was passed, so SciPy held every resample at once."""
    seen = []
    real_bootstrap, real_test = stats.bootstrap, stats.permutation_test

    def spy(real, name):
        def call(*args, **kwargs):
            seen.append((name, kwargs.get("batch")))
            return real(*args, **kwargs)
        return call

    class Permutations(stats.PermutationMethod):
        def __init__(self, *args, **kwargs):
            seen.append(("PermutationMethod", kwargs.get("batch")))
            super().__init__(*args, **kwargs)

    class RandomTables(stats.MonteCarloMethod):
        def __init__(self, *args, **kwargs):
            seen.append(("MonteCarloMethod", kwargs.get("batch")))
            super().__init__(*args, **kwargs)

    monkeypatch.setattr(stats, "bootstrap", spy(real_bootstrap, "bootstrap"))
    monkeypatch.setattr(stats, "permutation_test", spy(real_test, "permutation_test"))
    monkeypatch.setattr(stats, "PermutationMethod", Permutations)
    monkeypatch.setattr(stats, "MonteCarloMethod", RandomTables)
    groups = _groups()
    c = RNG.normal(10.5, 3, 17)
    three = sdata.table(pd.DataFrame({"v": np.concatenate([A, B, c]), "g": ["a"] * 23 + ["b"] * 19 + ["c"] * 17}))
    hours = RNG.uniform(0, 10, 40)
    model = sdata.table(pd.DataFrame({"hours": hours, "marks": 50 + 3 * hours + RNG.normal(0, 5, 40)}))
    counts = sdata.table(pd.DataFrame({"rating": list("abcabcaabbccabcaab" * 3),
                                       "ward": list("xyxyyxxyxyyxyxxyxy" * 3)}))
    runs = [
        (lambda: groups.compare_averages_of("v", for_each_group_in="g", p_value_by="shuffling"),
         "permutation_test", 42),
        (lambda: groups.compare_averages_of("v", for_each_group_in="g", test_method="baumgartner-weiss-schindler"),
         "PermutationMethod", 42),
        (lambda: three.compare_shapes_of("v", for_each_group_in="g", shuffles=999), "PermutationMethod", 59),
        # bootstraps of the usual size: one batch holds everything, so SciPy's own call (batch=None); in batches below
        (lambda: sdata.table(pd.DataFrame({"x": X})).find_interval_of("x", "median", resamples=999), "bootstrap", None),
        (lambda: sdata.table(pd.DataFrame({"x": X, "y": Y})).find_correlation_between(
            "x", "y", p_value_by="shuffling", interval_by="bootstrap", resamples=999), "bootstrap", None),
        # small data: one batch, given as batch=None (bit for bit SciPy without batch=)
        (lambda: model.explain("marks", using=["hours"], interval_by="bootstrap", resamples=999), "bootstrap", None),
        (lambda: counts.compare_counts_of("rating", for_each_group_in="ward", test_method="fisher"),
         "MonteCarloMethod", ("tables", 6, 54)),
        (lambda: counts.compare_counts_of("rating", for_each_group_in="ward", p_value_by="shuffling"),
         "MonteCarloMethod", 6),
    ]
    for run, name, values in runs:
        seen.clear()
        run()
        batches = [batch for called, batch in seen if called == name]
        expected = None if values is None else guard.batch_for_tables(100_000, *values[1:]) if isinstance(
            values, tuple) else guard.batch_for(values)
        assert batches and batches[-1] == expected, (name, seen)
        assert any(called == name for called, _ in seen), name
    # big data (here: a small budget): the bootstraps go in batches of batch_for(values) (no batch= before batch 1)
    for run, values in [(runs[3][0], 31), (runs[4][0], 62)]:
        _batch(monkeypatch, values, 37)
        seen.clear()
        run()
        batches = [batch for called, batch in seen if called == "bootstrap"]
        assert batches and batches[-1] == 37, seen


def test_bca_note_above_many_values(monkeypatch, capsys):
    monkeypatch.setattr(resampling, "MANY_FOR_BCA", 30)
    sdata.table(pd.DataFrame({"x": X})).find_interval_of("x", "median", resamples=999)
    out = capsys.readouterr().out
    assert "with each of the 31 values left out in turn (the jackknife)" in out and "square of the values" in out
    sdata.table(pd.DataFrame({"x": X})).find_interval_of("x", "median", test_method="percentile bootstrap",
                                                         resamples=999)
    assert "jackknife" not in capsys.readouterr().out
    # paired (a correlation): the rows are left out in turn, not the two columns' values
    sdata.table(pd.DataFrame({"x": X, "y": Y})).find_correlation_between("x", "y", interval_by="bootstrap",
                                                                         resamples=999)
    assert "with each of the 31 rows left out in turn" in capsys.readouterr().out
    monkeypatch.setattr(resampling, "MANY_FOR_BCA", 31)
    sdata.table(pd.DataFrame({"x": X, "y": Y})).find_correlation_between("x", "y", interval_by="bootstrap",
                                                                         resamples=999)
    assert "jackknife" not in capsys.readouterr().out


# ---------------------------------------------------------------- (c) linear in a fresh process
LINEAR = textwrap.dedent("""
    import json, sys, tracemalloc
    import numpy as np
    from simplydata import _memory_guard as guard
    from simplydata.table.resampling import average, bootstrap_interval, difference_in_averages, resample_p

    if sys.platform.startswith("linux"):  # a safety net on CI: a mistake gets MemoryError, not a frozen machine
        import resource
        with open("/proc/self/status", encoding="ascii") as status:  # after the imports: what they reserved + 2 GB
            size = next(int(line.split()[1]) * 1024 for line in status if line.startswith("VmSize:"))
        resource.setrlimit(resource.RLIMIT_AS, (size + 2 * 1024 ** 3, size + 2 * 1024 ** 3))

    guard.BATCH_BUDGET = 4 * 10 ** 6  # small batches at these small sizes, as 256 MB is at big ones

    def peak(run):
        tracemalloc.start()
        run()
        top = tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()
        return top

    rng = np.random.default_rng(0)
    out = {}
    for n in (2000, 4000):
        x = rng.normal(size=n)
        out[f"bca {n}"] = peak(lambda: bootstrap_interval((x,), average, 95, "bca", 999, 1))
        out[f"bca by value {n}"] = peak(lambda: bootstrap_interval((x,), lambda v: float(np.median(v)), 95, "bca",
                                                                   999, 1, vectorized=False))
        a, b = x[: n // 2], x[n // 2:]
        out[f"shuffles {n}"] = peak(lambda: resample_p((a, b), difference_in_averages, shuffles=9999))
    print(json.dumps(out))
""")


def test_resampling_memory_grows_linearly_with_the_values():
    env = dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", POLARS_MAX_THREADS="1")
    done = subprocess.run([sys.executable, "-c", LINEAR], capture_output=True, text=True, timeout=600, env=env)
    assert done.returncode == 0, done.stderr[-3000:]
    peaks = json.loads(done.stdout.strip().splitlines()[-1])
    for what in ("bca", "bca by value", "shuffles"):
        small, big = peaks[f"{what} 2000"], peaks[f"{what} 4000"]
        assert big / small < 2.5, (what, peaks)
    # bounded too: before memory batch 1 the 9999 shuffles of 4000 values alone held 9999 x 4000 x 8 bytes (320 MB)
    assert peaks["shuffles 4000"] < 64 * 2 ** 20 and peaks["bca 4000"] < 64 * 2 ** 20, peaks
