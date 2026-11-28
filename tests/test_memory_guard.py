"""The memory guard (src/simplydata/_memory_guard.py) and memory batch 1: SciPy's resampling in batches.

(a) need_memory refuses BEFORE anything big is made: above the fixed limit of one word (2 GB, the same on every
    computer) or above half of the free memory (monkeypatched here), quickly and without allocating;
(c) the resampling words stay linear: twice the values take less than 2.5 times the memory (tracemalloc, in a
    fresh process; on Linux that process also gets RLIMIT_AS so a mistake cannot take the machine down);
(d) the answers are identical: every word that resamples gives exactly the same numbers with small batches as with
    one batch, and one batch is exactly SciPy's call without batch= (the call before memory batch 1).

The batch= spy test and the linear test fail on the code before memory batch 1 (no batch= was passed, and the BCa
jackknife held rows x rows at once).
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

GB = 1024 ** 3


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
    assert guard.batch_for(1000) == 256 * 2 ** 20 // 16_000 == 16_777
    assert guard.batch_for(10 ** 9) == 1  # never 0
    assert guard.batch_for(100, bytes_per_item=8, budget=8000) == 10


def test_refuses_above_the_fixed_limit_whatever_the_free_memory(monkeypatch):
    _free(monkeypatch, 64)
    with pytest.raises(SimplydataError) as error:
        guard.need_memory("add_clusters", 3.2 * GB, "a distance for each of the 450 million pairs of the 30,000 rows",
                          "Give fewer rows, or use test_method=\"k-means\".")
    text = str(error.value)
    assert text.startswith("add_clusters() would need about 3.2 GB of working memory for a distance for each of the "
                           "450 million pairs of the 30,000 rows, more than one word may use (2.0 GB)")
    assert "stopped before starting" in text and text.endswith('use test_method="k-means".')
    guard.need_memory("add_clusters", 1.9 * GB, "pairs", "Give fewer rows.")  # under both limits: no refusal


def test_refuses_above_half_the_free_memory(monkeypatch):
    _free(monkeypatch, 1)
    with pytest.raises(SimplydataError, match=r"about 0\.6 GB of working memory for .*more than half of the memory "
                                              r"this computer has free now \(1\.0 GB free\)"):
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
    for wrong in (0, -1, "8", True, float("nan")):
        with pytest.raises(SimplydataError, match="gigabytes= needs a number above 0"):
            guard._set_word_limit(wrong)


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
    assert (low, high) == (float(plain.low), float(plain.high))


def test_bootstrap_of_separate_samples_keeps_one_batch_of_resamples(monkeypatch):
    # SciPy draws each batch sample by sample, so smaller batches would change the draws: one batch of all the
    # resamples, the same interval as before (the BCa jackknife still goes in batches of that size)
    calls = []
    real = stats.bootstrap
    monkeypatch.setattr(stats, "bootstrap", lambda *a, **k: calls.append(k) or real(*a, **k))
    _batch(monkeypatch, len(A) + len(B), 7)
    low, high, _, _ = bootstrap_interval((A, B), difference_in_averages, 95, "bca", 999, 1)
    assert calls[-1]["batch"] == 999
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
            plain = stats.anderson_ksamp([A, B, c], midrank=True, method=stats.PermutationMethod(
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


def test_words_counts_by_random_tables_identical(monkeypatch):
    rows = pd.DataFrame({"rating": list("abcabcaabbccabcaab" * 3), "ward": list("xyxyyxxyxyyxyxxyxy" * 3)})
    t = sdata.table(rows)
    _same_in_batches(monkeypatch, 6, lambda: _rows(t.compare_counts_of("rating", for_each_group_in="ward",
                                                                        test_method="fisher")), batches=(997,))
    _same_in_batches(monkeypatch, 6, lambda: _rows(t.compare_counts_of("rating", for_each_group_in="ward",
                                                                        p_value_by="shuffling")))


def test_word_explain_bootstrap_identical(monkeypatch):
    hours = RNG.uniform(0, 10, 40)
    t = sdata.table(pd.DataFrame({"hours": hours, "marks": 50 + 3 * hours + RNG.normal(0, 5, 40)}))
    _same_in_batches(monkeypatch, 40, lambda: _rows(t.explain("marks", using=["hours"], interval_by="bootstrap",
                                                              resamples=999)))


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
        (lambda: sdata.table(pd.DataFrame({"x": X})).find_interval_of("x", "median", resamples=999), "bootstrap", 31),
        (lambda: sdata.table(pd.DataFrame({"x": X, "y": Y})).find_correlation_between(
            "x", "y", p_value_by="shuffling", interval_by="bootstrap", resamples=999), "bootstrap", 62),
        (lambda: model.explain("marks", using=["hours"], interval_by="bootstrap", resamples=999), "bootstrap", 40),
        (lambda: counts.compare_counts_of("rating", for_each_group_in="ward", test_method="fisher"),
         "MonteCarloMethod", 6),
        (lambda: counts.compare_counts_of("rating", for_each_group_in="ward", p_value_by="shuffling"),
         "MonteCarloMethod", 6),
    ]
    for run, name, values in runs:
        seen.clear()
        run()
        batches = [batch for called, batch in seen if called == name]
        assert batches and batches[-1] == guard.batch_for(values), (name, seen)


def test_bca_note_above_many_values(monkeypatch, capsys):
    monkeypatch.setattr(resampling, "MANY_FOR_BCA", 30)
    sdata.table(pd.DataFrame({"x": X})).find_interval_of("x", "median", resamples=999)
    out = capsys.readouterr().out
    assert "with each of the 31 values left out in turn (the jackknife)" in out and "square of the values" in out
    sdata.table(pd.DataFrame({"x": X})).find_interval_of("x", "median", test_method="percentile bootstrap",
                                                         resamples=999)
    assert "jackknife" not in capsys.readouterr().out


# ---------------------------------------------------------------- (c) linear in a fresh process
LINEAR = textwrap.dedent("""
    import json, sys, tracemalloc
    if sys.platform.startswith("linux"):  # a safety net on CI: a mistake gets MemoryError, not a frozen machine
        import resource
        resource.setrlimit(resource.RLIMIT_AS, (3 * 1024 ** 3, 3 * 1024 ** 3))
    import numpy as np
    from simplydata import _memory_guard as guard
    from simplydata.table.resampling import average, bootstrap_interval, difference_in_averages, resample_p

    guard.BATCH_BUDGET = 4 * 2 ** 20  # small batches at these small sizes, as 256 MB is at big ones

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
