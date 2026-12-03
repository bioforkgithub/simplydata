"""Memory batch 2: the Python words that work on all pairs of rows check their working memory first.

(a) Each word stops with a plain sentence BEFORE the big calculation when it would need more than the limit of one
    word: the limit is made tiny here (and the free memory is not asked), and the SciPy call that would make the big
    table is replaced by one that fails the test if it is ever reached. Small tables, so these tests are fast.
(b) Below the limit the answers are the same as before: the distance tables, now built straight from NumPy, are
    compared with the tables built the old way (a Python float for every cell), cell for cell and type for type.
(c) In a fresh process, the distance tables and the tree fit take far less memory than before (tracemalloc at 1,500
    rows): the old code needed about 57 bytes a cell (find_distances_between_rows, find_distances_to_rows_of) and
    249 bytes a pair of rows (add_clusters(show="tree fit")); now about 16 and 80.

Tests (a) and (c) fail on the code before memory batch 2 (no word refused, and the tables held Python floats).
GB is 1,000,000,000 bytes.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import textwrap

import narwhals as nw
import numpy as np
import pandas as pd
import polars as pl
import pytest
import scipy.cluster.hierarchy
import scipy.interpolate
import scipy.spatial.distance
import scipy.stats
import seaborn
from scipy.spatial.distance import cdist, pdist, squareform

import simplydata as sdata
from simplydata import SimplydataError
from simplydata import _memory_guard as guard

ENGINES = [False, True]  # pandas, Polars


@pytest.fixture(autouse=True)
def _fresh_limit():
    guard._set_word_limit(None)
    yield
    guard._set_word_limit(None)


@pytest.fixture
def tiny(monkeypatch):
    """A limit of one word of `size` bytes (100,000 unless given), and no free-memory check."""
    monkeypatch.setattr(guard, "_ask_free_memory", lambda: None)

    def set_limit(size=100_000):
        monkeypatch.setattr(guard, "_word_limit", [int(size)])

    set_limit()
    return set_limit


def _never(monkeypatch, owner, name):
    """Replace a SciPy (or seaborn) function by one that fails the test: the guard must stop before it."""
    def reached(*args, **kwargs):
        raise AssertionError(f"{name} was called: the memory guard should have stopped before it")

    monkeypatch.setattr(owner, name, reached)


def _numbers(rows, columns=4, seed=0, shift=1.0):
    rng = np.random.default_rng(seed)
    data = rng.integers(0, 20, size=(rows, columns)).astype(float)
    data[:, 0] += shift  # no row with every value 0
    return pd.DataFrame(data, columns=[f"c{i}" for i in range(columns)])


FOUR = ["c0", "c1", "c2", "c3"]  # the number columns of _numbers(rows): columns= of find_distances_between_rows


def _refused(match, call):
    with pytest.raises(SimplydataError, match=match) as caught:
        call()
    text = str(caught.value)
    assert "stopped before starting" in text and " GB" in text, text
    return text


# ---------------------------------------------------------------- the helper
def test_rows_that_fit_for_pairs_cells_and_rows(monkeypatch):
    monkeypatch.setattr(guard, "_ask_free_memory", lambda: None)
    assert guard.rows_that_fit(48) == 9100  # 9,128 rows fit 2 GB at 48 bytes a pair (two significant figures)
    assert guard.rows_that_fit(24, per="cell") == 9100  # sqrt(2e9 / 24) = 9,128
    assert guard.rows_that_fit(100, per="row") == 20_000_000
    for per, size in (("pair", lambda n: guard.pair_bytes(n, bytes_per_pair=48)), ("cell", lambda n: 24 * n * n),
                      ("row", lambda n: 100 * n)):
        bytes_per = {"pair": 48, "cell": 24, "row": 100}[per]
        assert size(guard.rows_that_fit(bytes_per, per)) <= guard.word_limit()
    monkeypatch.setattr(guard, "_ask_free_memory", lambda: int(1e9))  # half of 1 GB free
    assert 24 * guard.rows_that_fit(24, per="cell") ** 2 <= 0.5e9
    assert "table.keep_random_rows(4500, with_seed=1)" in guard.keep_fewer(24, per="cell")  # sqrt(5e8 / 24) = 4,564


# ---------------------------------------------------------------- (a) refusal before the big calculation
@pytest.mark.parametrize("fast", ENGINES)
def test_find_distances_between_rows_refuses_before_the_square_table(monkeypatch, tiny, fast):
    table = sdata.table(_numbers(300), fast=fast)
    for name in ("pdist", "cdist", "squareform"):
        _never(monkeypatch, scipy.spatial.distance, name)
    text = _refused("find_distances_between_rows", lambda: table.find_distances_between_rows(columns=FOUR, measure="euclidean"))
    assert "300 rows (90,000 cells)" in text and "keep_random_rows(" in text and "find_nearest_rows_to" in text
    _refused("find_distances_between_rows", lambda: table.find_distances_between_rows(columns=FOUR, measure="minkowski", power=3))
    _refused("find_distances_between_rows", lambda: table.find_distances_between_rows(columns=FOUR, measure="correlation"))
    _refused("find_distances_between_rows", lambda: table.find_distances_between_rows(columns=FOUR, measure="yule"))


def test_add_clusters_hierarchical_and_tree_fit_refuse_before_the_tree(monkeypatch, tiny):
    table = sdata.table(_numbers(300))
    _never(monkeypatch, scipy.cluster.hierarchy, "linkage")
    _never(monkeypatch, scipy.spatial.distance, "pdist")
    text = _refused("add_clusters", lambda: table.add_clusters(how_many=3, test_method="hierarchical"))
    assert "44,850 pairs of the 300 rows" in text and 'test_method="k-means"' in text
    _refused("add_clusters", lambda: table.add_clusters(how_many=3, test_method="hierarchical", measure="bray-curtis"))
    tiny(3_000_000)  # the tree fits (300 rows x 24 bytes a pair), but not the tree fit (96)
    _refused("add_clusters", lambda: table.add_clusters(how_many=3, test_method="hierarchical", show="tree fit"))


def test_find_distances_to_rows_of_refuses_before_cdist(monkeypatch, tiny):
    mine, theirs = sdata.table(_numbers(300, 2)), sdata.table(_numbers(300, 2, seed=1))
    _never(monkeypatch, scipy.spatial.distance, "cdist")
    text = _refused("find_distances_to_rows_of", lambda: mine.find_distances_to_rows_of(theirs, using=["c0", "c1"]))
    assert "from 300 rows to 300 rows (90,000 cells)" in text and "find_nearest_rows_to" in text


def test_find_nearest_rows_to_checks_its_one_row_of_distances(monkeypatch, tiny):
    table = sdata.table(_numbers(300, 2))
    tiny(1_000)  # 8 bytes for each row that can be found: 300 rows need 2,400 bytes
    _never(monkeypatch, scipy.spatial.distance, "cdist")
    _never(monkeypatch, scipy.spatial.KDTree, "query_ball_point")  # review of batch 2: checked before the query
    _refused("find_nearest_rows_to", lambda: table.find_nearest_rows_to({"c0": 10, "c1": 10}, within=1000))


@pytest.mark.parametrize("fast", ENGINES)
def test_join_with_every_combination_and_where_count_bytes(tiny, fast):
    left = sdata.table(pd.DataFrame({"a": np.arange(300.0), "b": np.arange(300.0)}), fast=fast)
    right = sdata.table(pd.DataFrame({"c": np.arange(300.0), "d": np.arange(300.0)}), fast=fast)
    text = _refused("join_with", lambda: left.join_with(right, keep="every combination"))
    assert "300 x 300 = 90,000 rows of 4 columns" in text
    text = _refused("join_with", lambda: left.join_with(right, where="a >= c"))
    assert "90,000 pairs of 4 columns" in text


def test_join_with_where_counts_bytes_not_pairs(monkeypatch):
    # before memory batch 2, where= refused above 20 million pairs whatever the columns; now the bytes count
    monkeypatch.setattr(guard, "_ask_free_memory", lambda: None)
    left = sdata.table(pd.DataFrame({"a": np.arange(100.0)}))
    right = sdata.table(pd.DataFrame({"c": np.arange(100.0)}))
    monkeypatch.setattr(guard, "_word_limit", [10_000 * 2 * 24 - 1])  # 10,000 pairs of 2 columns: just too big
    _refused("join_with", lambda: left.join_with(right, where="a >= c"))
    monkeypatch.setattr(guard, "_word_limit", [10_000 * 2 * 24])
    assert left.join_with(right, where="a >= c").count_rows() == 5050


@pytest.mark.parametrize("fast", ENGINES)
def test_add_missing_combinations_of_multiplies_first(tiny, fast):
    table = sdata.table(pd.DataFrame({"x": np.arange(300), "y": np.arange(300), "v": np.arange(300.0)}), fast=fast)
    text = _refused("add_missing_combinations_of", lambda: table.add_missing_combinations_of("x", "y"))
    assert "300 x 300 = 90,000 rows" in text


@pytest.mark.parametrize("fast", ENGINES)
def test_repeat_each_row_by_checks_the_total(tiny, fast):
    table = sdata.table(pd.DataFrame({"a": ["yes", "no"], "count": [10 ** 9, 5]}), fast=fast)
    text = _refused("repeat_each_row_by", lambda: table.repeat_each_row_by("count"))
    assert '1,000,000,005 rows (the total of "count")' in text


@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("values", [np.arange(1000.0), [f"w{i}" for i in range(1000)]])
def test_repeat_each_row_by_counts_the_count_column_of_a_narrow_table(monkeypatch, tiny, fast, values):
    # review of memory batch 2: one column (and the count column) measured 71 to 92 bytes a new row; the estimate
    # before (72 a row) let 100 bytes a row through
    table = sdata.table(pd.DataFrame({"a": values, "count": np.full(1000, 10)}), fast=fast)
    tiny(100 * 10_000)
    _refused("repeat_each_row_by", lambda: table.repeat_each_row_by("count"))
    tiny(144 * 10_000)  # 96 a row and 24 for each of its 2 cells
    assert table.repeat_each_row_by("count").count_rows() == 10_000


def test_slow_wasserstein_and_multiscale_graph_say_minutes(monkeypatch, capsys):
    # review of memory batch 2: a plain note in the method sentence when the size means minutes (the thresholds
    # are lowered here so the test stays fast)
    from simplydata.table import distribution_words, summaries

    rng = np.random.default_rng(9)
    table = sdata.table(pd.DataFrame({"a": rng.normal(size=40), "b": rng.normal(size=40), "g": ["x", "y"] * 20}))
    table.compare_distributions_for(["a", "b"], for_each_group_in="g", show="wasserstein distance")
    table.find_correlation_between("a", "b", test_method="multiscale graph")
    assert "takes a minute or more" not in capsys.readouterr().out
    monkeypatch.setattr(distribution_words, "WASSERSTEIN_ND_SLOW_PAIRS", 400)
    monkeypatch.setattr(summaries, "MGC_SLOW_ROWS", 40)
    table.compare_distributions_for(["a", "b"], for_each_group_in="g", show="wasserstein distance")
    out = capsys.readouterr().out
    assert "With 400 pairs of values in the largest pair of groups, each pair of groups takes a minute or more" in out
    table.find_correlation_between("a", "b", test_method="multiscale graph")
    assert "with 40 rows its 1000 shuffles take minutes" in capsys.readouterr().out


def test_theil_sen_lines_and_trend_refuse_before_theilslopes(monkeypatch, tiny):
    rng = np.random.default_rng(3)
    table = sdata.table(pd.DataFrame({"x": rng.normal(size=300), "y": rng.normal(size=300)}))
    _never(monkeypatch, scipy.stats, "theilslopes")
    _never(monkeypatch, scipy.stats, "siegelslopes")
    text = _refused("fit_line", lambda: table.fit_line(x="x", y="y", test_method="theil-sen"))
    assert "300 rows (44,850 pairs)" in text and "least-squares line" in text
    _refused("fit_line", lambda: table.fit_line(x="x", y="y", test_method="siegel"))
    series = sdata.table(pd.DataFrame({"visitors": rng.normal(size=300).cumsum()}))
    text = _refused("find_trend_of", lambda: series.find_trend_of("visitors"))
    assert "300 readings" in text and "find_average_of" in text


def test_passing_bablok_takes_at_most_10000_rows():
    rng = np.random.default_rng(4)
    x = rng.uniform(1, 10, size=10_001)
    table = sdata.table(pd.DataFrame({"x": x, "y": x + rng.normal(0, 0.1, size=10_001) + 1}))
    with pytest.raises(SimplydataError, match="at most 10,000 rows") as caught:
        table.fit_line(x="x", y="y", test_method="passing-bablok")
    assert 'test_method="deming"' in str(caught.value) and "keep_random_rows(10000, with_seed=1)" in str(caught.value)


def test_smooth_surface_has_a_plain_limit_and_a_memory_check(monkeypatch, tiny):
    _never(monkeypatch, scipy.interpolate, "RBFInterpolator")
    rng = np.random.default_rng(5)
    big = sdata.table(pd.DataFrame({"east": rng.uniform(size=5001), "north": rng.uniform(size=5001),
                                    "height": rng.normal(size=5001)}))
    with pytest.raises(SimplydataError, match="at most 5,000") as caught:
        big.find_values_at("height", at={"east": [0.5], "north": [0.5]}, joined_by="smooth surface")
    assert 'joined_by="straight lines"' in str(caught.value)
    small = sdata.table(pd.DataFrame({"east": rng.uniform(size=300), "north": rng.uniform(size=300),
                                      "height": rng.normal(size=300)}))
    _refused("find_values_at", lambda: small.find_values_at("height", at={"east": [0.5], "north": [0.5]},
                                                            joined_by="smooth surface"))


def test_wasserstein_nd_and_multiscale_graph_refuse_first(monkeypatch, tiny):
    rng = np.random.default_rng(6)
    data = pd.DataFrame({"a": rng.normal(size=200), "b": rng.normal(size=200), "g": ["x", "y"] * 100})
    table = sdata.table(data)
    _never(monkeypatch, scipy.stats, "wasserstein_distance_nd")
    text = _refused("compare_distributions_for", lambda: table.compare_distributions_for(
        ["a", "b"], for_each_group_in="g", show="wasserstein distance"))
    assert "100 x 100 = 10,000 pairs of values" in text and "one column at a time" in text
    _never(monkeypatch, scipy.stats, "multiscale_graphcorr")
    text = _refused("find_correlation_between", lambda: table.find_correlation_between(
        "a", "b", test_method="multiscale graph"))
    assert "200 rows" in text and "chatterjee xi" in text


def test_cluster_tree_and_heatmap_refuse_first(monkeypatch, tiny, tmp_path):
    table = _numbers(300, 3)
    _never(monkeypatch, scipy.cluster.hierarchy, "linkage")
    _never(monkeypatch, scipy.spatial.distance, "pdist")
    text = _refused("draw_cluster_tree", lambda: sdata.chart(table).draw_cluster_tree(columns=["c0", "c1", "c2"]))
    assert "300 rows (44,850 pairs" in text
    _refused("draw_cluster_tree", lambda: sdata.chart(table).draw_cluster_tree(
        columns=["c0", "c1", "c2"], measure="bray-curtis", order_leaves_best=True))
    # a chart is drawn when it is saved or shown
    _refused("draw_heatmap", lambda: sdata.chart(table).draw_heatmap(cluster=True).save(tmp_path / "tree.png"))
    _never(monkeypatch, seaborn, "heatmap")
    square = pd.DataFrame(np.arange(400.0).reshape(20, 20), columns=[f"c{i}" for i in range(20)])
    text = _refused("draw_heatmap", lambda: sdata.chart(square).draw_heatmap(with_numbers=True).save(
        tmp_path / "numbers.png"))
    assert "each of the 400 squares" in text and "Leave out with_numbers=True" in text


def test_sensitivity_shape_test_and_power_simulation_refuse_first(monkeypatch, tiny):
    _never(monkeypatch, scipy.stats, "sobol_indices")
    _refused("find_sensitivity_of", lambda: sdata.find_sensitivity_of("a + b", ranges={"a": [0, 1], "b": [0, 1]},
                                                                     how_many=8192))
    _never(monkeypatch, scipy.stats, "goodness_of_fit")
    rng = np.random.default_rng(7)
    table = sdata.table(pd.DataFrame({"days": rng.gamma(2.0, 3.0, size=200)}))
    text = _refused("compare_shape_to", lambda: table.compare_shape_to("days", "gamma", samples=999))
    assert "999 simulated samples of 200 values" in text
    _never(monkeypatch, scipy.stats, "power")
    text = _refused("find_chance_of_finding", lambda: sdata.find_chance_of_finding(
        effect_size=0.5, values_per_group=100, based_on="ranks", tries=2000))
    assert "1,000 simulated studies at a time with 100 values" in text


def test_a_raised_limit_lets_the_same_word_run(monkeypatch, tiny):
    table = sdata.table(_numbers(300))
    _refused("find_distances_between_rows", lambda: table.find_distances_between_rows(columns=FOUR, measure="euclidean"))
    sdata.use_memory_up_to(gigabytes=1)
    assert table.find_distances_between_rows(columns=FOUR, measure="euclidean").count_rows() == 300


# ---------------------------------------------------------------- (b) the same answers below the limit
def _old_square_table(labels, square, first, backend):
    """The table as the code before memory batch 2 built it: a Python float for every cell."""
    data = {first: labels}
    for j, lab in enumerate(labels):
        data[lab] = [float(v) for v in square[:, j]]
    return nw.from_dict(data, backend=backend).to_native()


def _same_frames(got, expected):
    if isinstance(expected, pl.DataFrame):
        assert got.schema == expected.schema
        assert got.equals(expected)
    else:
        pd.testing.assert_frame_equal(got, expected, check_exact=True)


@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("measure, square_of", [
    ("bray-curtis", lambda x: squareform(pdist(x, "braycurtis"), checks=False)),
    ("euclidean", lambda x: squareform(pdist(x, "euclidean"), checks=False)),
    ("jaccard", lambda x: squareform(pdist(x > 0, "jaccard"), checks=False)),
    ("minkowski", lambda x: cdist(x, x, "minkowski", p=3.0)),
    ("correlation", lambda x: squareform(pdist(x, "correlation"), checks=False)),
    ("yule", lambda x: squareform(pdist(x > 0, "yule"), checks=False)),
])
def test_distance_tables_are_the_same_as_before(fast, measure, square_of, capsys):
    data = _numbers(30, 5, seed=2)
    data["plot"] = [f"p{i}" for i in range(30)]
    table = sdata.table(data, fast=fast)
    options = {"power": 3} if measure == "minkowski" else {}
    got = table.find_distances_between_rows(columns=["c0", "c1", "c2", "c3", "c4"], measure=measure, names="plot",
                                            **options)
    x = data[["c0", "c1", "c2", "c3", "c4"]].to_numpy(dtype=float)
    backend = pl if fast else pd
    _same_frames(got._frame.to_native(), _old_square_table(list(data["plot"]), square_of(x), "plot", backend))


@pytest.mark.parametrize("fast", ENGINES)
def test_distances_to_rows_of_are_the_same_as_before(fast):
    mine, theirs = _numbers(20, 2, seed=3), _numbers(15, 2, seed=4)
    got = sdata.table(mine, fast=fast).find_distances_to_rows_of(sdata.table(theirs, fast=fast), using=["c0", "c1"],
                                                                 test_method="manhattan")
    square = cdist(mine.to_numpy(dtype=float), theirs.to_numpy(dtype=float), metric="cityblock")
    expected = {"row": [str(i) for i in range(20)]}
    for j in range(15):
        expected[str(j)] = [float(v) for v in square[:, j]]
    _same_frames(got._frame.to_native(), nw.from_dict(expected, backend=pl if fast else pd).to_native())


@pytest.mark.parametrize("fast", ENGINES)
def test_tree_fit_is_the_same_as_before(fast):
    data = _numbers(25, 4, seed=5)
    data.iloc[3, 1] = np.nan  # a row left out: the row numbers keep the table's own
    got = sdata.table(data, fast=fast).add_clusters(how_many=3, test_method="hierarchical", measure="bray-curtis",
                                                    show="tree fit")
    keep = ~data.isna().any(axis=1).to_numpy()
    x = data.to_numpy(dtype=float)[keep]
    d = pdist(x, "braycurtis")
    tree = scipy.cluster.hierarchy.linkage(d, method="average")
    _, heights = scipy.cluster.hierarchy.cophenet(tree, d)
    rows = np.flatnonzero(keep)
    first, second = np.triu_indices(len(rows), k=1)
    old = {"first row": [int(rows[i]) for i in first], "second row": [int(rows[j]) for j in second],
           "distance": [float(v) for v in d], "height in the tree": [float(v) for v in heights]}
    schema = {"first row": nw.Int64, "second row": nw.Int64, "distance": nw.Float64, "height in the tree": nw.Float64}
    _same_frames(got._frame.to_native(), nw.from_dict(old, schema=schema, backend=pl if fast else pd).to_native())


def test_words_just_below_their_limit_give_the_same_answer(monkeypatch):
    """The check is the only change: at a limit just above each word's estimate, the answer is SciPy's own."""
    monkeypatch.setattr(guard, "_ask_free_memory", lambda: None)
    rng = np.random.default_rng(8)
    x, y = rng.normal(size=200), rng.normal(size=200)
    table = sdata.table(pd.DataFrame({"x": x, "y": y}))
    monkeypatch.setattr(guard, "_word_limit", [guard.pair_bytes(200, bytes_per_pair=72)])
    got = table.fit_line(x="x", y="y", test_method="theil-sen").as_pandas().set_index("term").loc["x"]
    assert got["estimate"] == scipy.stats.theilslopes(y, x, alpha=0.95, method="separate").slope
    monkeypatch.setattr(guard, "_word_limit", [guard.pair_bytes(200, bytes_per_pair=72) - 1])
    _refused("fit_line", lambda: table.fit_line(x="x", y="y", test_method="theil-sen"))


# ---------------------------------------------------------------- (c) far less memory than before, in a fresh process
BOUNDED = textwrap.dedent("""
    import contextlib, io, json, sys, tracemalloc
    import numpy as np, pandas as pd
    import simplydata as sdata

    if sys.platform.startswith("linux"):  # a safety net on CI: a mistake gets MemoryError, not a frozen machine
        import resource
        with open("/proc/self/status", encoding="ascii") as status:
            size = next(int(line.split()[1]) * 1024 for line in status if line.startswith("VmSize:"))
        resource.setrlimit(resource.RLIMIT_AS, (size + 2 * 1024 ** 3, size + 2 * 1024 ** 3))

    rng = np.random.default_rng(0)
    n = 1500
    data = pd.DataFrame(rng.integers(1, 20, size=(n, 4)).astype(float), columns=["a", "b", "c", "d"])
    table, other = sdata.table(data), sdata.table(data.iloc[:, :2])

    def peak(run):
        with contextlib.redirect_stdout(io.StringIO()):
            run(sdata.table(data.iloc[:40]))  # the code paths loaded first
            tracemalloc.start()
            run(table)
            top = tracemalloc.get_traced_memory()[1]
            tracemalloc.stop()
        return top

    out = {"square": peak(lambda t: t.find_distances_between_rows(columns=["a", "b", "c", "d"],
                                                                measure="euclidean")) / n ** 2,
           "to rows": peak(lambda t: t.find_distances_to_rows_of(other, using=["a", "b"])) / n ** 2,
           "tree fit": peak(lambda t: t.add_clusters(how_many=3, test_method="hierarchical", show="tree fit"))
           / (n * (n - 1) / 2)}
    print(json.dumps(out))
""")


def test_distance_tables_and_tree_fit_take_far_less_memory_than_before():
    env = dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", POLARS_MAX_THREADS="1",
               MPLBACKEND="Agg")
    done = subprocess.run([sys.executable, "-c", BOUNDED], capture_output=True, text=True, timeout=600, env=env)
    assert done.returncode == 0, done.stderr[-3000:]
    per = json.loads(done.stdout.strip().splitlines()[-1])
    # before memory batch 2: about 57 bytes a cell and 249 bytes a pair; the guard's estimates (24 + 4 a cell, 96 a
    # pair) are above what the words take now
    assert per["square"] < 28 and per["to rows"] < 24, per
    assert per["tree fit"] < 96, per
