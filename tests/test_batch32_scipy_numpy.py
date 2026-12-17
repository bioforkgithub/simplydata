"""Batch 32 (S1-S7, approved by Manish 2026-11-28): SciPy's spread-out points (stats.qmc), more distances
(spatial.distance), more of the cluster tree (cluster.hierarchy), MATLAB files (io.loadmat, savemat, whosmat), working
days without given dates (NumPy busdaycalendar) and text from the end (rfind, rsplit). Each answer is checked against
the parent library's own call; tables are checked on pandas and Polars. Every option here is new, so each test fails
on the code before batch 32 (an unknown option or value is refused there).
"""

import numpy as np
import pandas as pd
import polars as pl
import pytest

import simplydata as sdata
from simplydata._errors import SimplydataError
from conftest import example_frame

ENGINES = ["pandas", "polars"]


def _table(name, engine):
    frame = example_frame(name)
    return sdata.table(frame if engine == "pandas" else pl.from_pandas(frame))


def _frame(engine, data):
    frame = pd.DataFrame(data)
    return sdata.table(frame if engine == "pandas" else pl.from_pandas(frame))


# ---------------------------------------------------------------- S1: make_spread_out_points
@pytest.mark.parametrize("kind, engine", [("sobol", "Sobol"), ("halton", "Halton"),
                                          ("latin hypercube", "LatinHypercube"), ("poisson disk", "PoissonDisk")])
def test_spread_out_points_are_scipy_qmc_points(kind, engine, capsys):
    from scipy.stats import qmc

    points = sdata.make_spread_out_points(kind, how_many=32, dimensions=2, with_seed=1).as_numpy()
    expected = getattr(qmc, engine)(2, rng=1).random(32)
    np.testing.assert_allclose(points, expected, rtol=0, atol=0)
    out = capsys.readouterr().out
    assert f"Discrepancy {qmc.discrepancy(expected):.3g}" in out
    assert f"smallest distance between two points {qmc.geometric_discrepancy(expected):.3g}" in out


def test_spread_out_points_between_ends_are_scipy_scale():
    from scipy.stats import qmc

    points = sdata.make_spread_out_points("sobol", how_many=64, dimensions=2, between=[[0, 10], [5, 6]],
                                          with_seed=3).as_numpy()
    expected = qmc.scale(qmc.Sobol(2, rng=3).random(64), [0, 5], [10, 6])
    np.testing.assert_allclose(points, expected, rtol=0, atol=1e-15)
    one = sdata.make_spread_out_points("halton", how_many=8, dimensions=1, between=[2, 4], with_seed=1)
    assert isinstance(one, sdata.Numbers)
    np.testing.assert_allclose(one.as_numpy(), qmc.scale(qmc.Halton(1, rng=1).random(8), [2], [4])[:, 0])


def test_spread_out_normal_and_multinomial_points_are_scipy_qmc():
    from scipy.stats import qmc

    cov = [[1, 0.5], [0.5, 2]]
    normal = sdata.make_spread_out_points("normal", how_many=16, averages=[0, 5], covariance=cov, with_seed=2)
    np.testing.assert_allclose(normal.as_numpy(), qmc.MultivariateNormalQMC([0, 5], cov, rng=2).random(16))
    counts = sdata.make_spread_out_points("multinomial", how_many=8, tries=10, chances=[0.2, 0.3, 0.5], with_seed=2)
    np.testing.assert_allclose(counts.as_numpy(), qmc.MultinomialQMC([0.2, 0.3, 0.5], 10, rng=2).random(8))


def test_spread_out_points_with_the_same_seed_are_the_same_and_notes_are_plain(capsys):
    first = sdata.make_spread_out_points("sobol", how_many=10, dimensions=3, with_seed=7).as_numpy()
    again = sdata.make_spread_out_points("sobol", how_many=10, dimensions=3, with_seed=7).as_numpy()
    np.testing.assert_array_equal(first, again)
    out = capsys.readouterr().out
    assert "power of 2" in out and "how_many=8 would be" in out
    sdata.make_spread_out_points("poisson disk", how_many=1000, dimensions=2, with_seed=1)
    assert "only" in capsys.readouterr().out


@pytest.mark.parametrize("call, words", [
    (dict(kind="random"), 'kind="random"'),
    (dict(kind="sobol", dimensions=2), "how_many="),
    (dict(kind="sobol", how_many=8), "dimensions="),
    (dict(kind="sobol", how_many=8, dimensions=2, between=[1, 0]), "lowest value first"),
    (dict(kind="sobol", how_many=8, dimensions=2, between=[[0, 1]]), "between="),
    (dict(kind="sobol", how_many=8, dimensions=2, averages=[0, 0]), 'go with make_spread_out_points("normal")'),
    (dict(kind="normal", how_many=8), "averages="),
    (dict(kind="normal", how_many=8, averages=[0, 0], between=[0, 1]), "between="),
    (dict(kind="multinomial", how_many=8, tries=10, chances=[0.2, 0.3]), "add up to 1"),
    (dict(kind="multinomial", how_many=8, tries=10, chances=[0.5, 0.5], dimensions=2), "no dimensions="),
    (dict(kind="sobol", how_many=0, dimensions=2), "whole number"),
])
def test_spread_out_points_say_plainly_what_is_wrong(call, words):
    kind = call.pop("kind")
    with pytest.raises(SimplydataError, match=None) as found:
        sdata.make_spread_out_points(kind, **call)
    assert words in str(found.value)


# ---------------------------------------------------------------- S2: more measures and the Hausdorff distance
MORE = {"correlation": ("correlation", False), "dice": ("dice", True), "jensen-shannon": ("jensenshannon", False),
        "mahalanobis": ("mahalanobis", False), "rogers-tanimoto": ("rogerstanimoto", True),
        "russell-rao": ("russellrao", True), "standardized euclidean": ("seuclidean", False),
        "sokal-sneath": ("sokalsneath", True), "squared euclidean": ("sqeuclidean", False), "yule": ("yule", True)}
PLANTS = ["clover", "daisy", "buttercup", "dandelion", "nettle", "thistle", "moss", "fern", "orchid", "yarrow"]


@pytest.mark.parametrize("engine", ENGINES)
@pytest.mark.parametrize("measure", list(MORE))
def test_more_measures_are_scipy_pdist(measure, engine, capsys):
    from scipy.spatial.distance import pdist, squareform

    metric, present = MORE[measure]
    found = _table("meadow", engine).find_distances_between_rows(columns=PLANTS, measure=measure, names="plot")
    x = example_frame("meadow")[PLANTS].to_numpy(dtype=float)
    expected = squareform(pdist(x > 0 if present else x, metric))
    got = found.as_pandas().drop(columns="plot").to_numpy(dtype=float)
    np.testing.assert_allclose(got, expected, rtol=1e-13, atol=1e-15)
    assert f'metric "{metric}"' in capsys.readouterr().out


def test_more_measures_refuse_what_they_cannot_compare():
    small = sdata.table(pd.DataFrame({"a": [1.0, -2.0, 3.0], "b": [0.0, 1.0, 2.0], "c": [5.0, 5.0, 5.0]}))
    with pytest.raises(SimplydataError, match="cannot be below 0"):
        small.find_distances_between_rows(columns=["a", "b"], measure="dice")
    with pytest.raises(SimplydataError, match="standard deviation 0"):
        small.find_distances_between_rows(columns=["a", "b", "c"], measure="standardized euclidean")
    with pytest.raises(SimplydataError, match="more rows than columns"):
        small.find_distances_between_rows(columns=["a", "b", "c"], measure="mahalanobis")
    flat = sdata.table(pd.DataFrame({"a": [1.0, 2.0, 3.0], "b": [1.0, 5.0, 3.0]}))
    with pytest.raises(SimplydataError, match="no correlation"):
        flat.find_distances_between_rows(columns=["a", "b"], measure="correlation")


@pytest.mark.parametrize("engine", ENGINES)
def test_hausdorff_distance_is_scipy_directed_hausdorff(engine, capsys):
    from scipy.spatial.distance import directed_hausdorff

    stations = example_frame("stations")
    first = _frame(engine, stations.iloc[:10])
    second = _frame(engine, stations.iloc[10:25])
    found = first.find_distances_to_rows_of(second, using=["east", "north"], test_method="hausdorff",
                                            names="station").as_pandas()
    a = stations.iloc[:10][["east", "north"]].to_numpy(float)
    b = stations.iloc[10:25][["east", "north"]].to_numpy(float)
    there, i, j = directed_hausdorff(a, b)
    back, k, m = directed_hausdorff(b, a)
    assert found["distance"].tolist() == [there, back]
    assert found["row of this table"].tolist() == [stations["station"].iloc[i], stations["station"].iloc[m]]
    assert found["row of the other table"].tolist() == [stations["station"].iloc[10 + j],
                                                       stations["station"].iloc[10 + k]]
    assert f"Hausdorff distance {max(there, back):.6g}" in capsys.readouterr().out


# ---------------------------------------------------------------- S3: linkages, tree fit, best leaf order
@pytest.mark.parametrize("engine", ENGINES)
@pytest.mark.parametrize("linkage", ["centroid", "median", "weighted"])
def test_new_linkages_are_scipy_linkage_and_fcluster(linkage, engine):
    from scipy.cluster.hierarchy import fcluster, linkage as make_tree

    from simplydata.table.patterns import _first_appearance

    table = _table("meadow", engine).add_clusters(columns=PLANTS, how_many=3, test_method="hierarchical",
                                                  linkage=linkage, same_scale=False)
    x = example_frame("meadow")[PLANTS].to_numpy(dtype=float)
    expected = _first_appearance(fcluster(make_tree(x - x.mean(axis=0), linkage, "euclidean"), 3, "maxclust"))
    assert table.as_pandas()["cluster"].tolist() == expected.tolist()


def test_weighted_linkage_works_with_bray_curtis_and_centroid_is_refused():
    from scipy.cluster.hierarchy import fcluster, linkage as make_tree
    from scipy.spatial.distance import pdist

    from simplydata.table.patterns import _first_appearance

    table = _table("meadow", "pandas").add_clusters(columns=PLANTS, how_many=3, test_method="hierarchical",
                                                    measure="bray-curtis", linkage="weighted")
    x = example_frame("meadow")[PLANTS].to_numpy(dtype=float)
    expected = _first_appearance(fcluster(make_tree(pdist(x, "braycurtis"), "weighted"), 3, "maxclust"))
    assert table.as_pandas()["cluster"].tolist() == expected.tolist()
    for linkage in ("centroid", "median"):
        with pytest.raises(SimplydataError, match="straight-line"):
            _table("meadow", "pandas").add_clusters(columns=PLANTS, test_method="hierarchical",
                                                    measure="bray-curtis", linkage=linkage)
        with pytest.raises(SimplydataError, match="straight-line"):
            _table("meadow", "pandas").start_chart().draw_cluster_tree(columns=PLANTS, measure="bray-curtis",
                                                                       linkage=linkage)


@pytest.mark.parametrize("engine", ENGINES)
def test_tree_fit_is_scipy_cophenet(engine, capsys):
    from scipy.cluster.hierarchy import cophenet, linkage as make_tree
    from scipy.spatial.distance import pdist

    fit = _table("meadow", engine).add_clusters(columns=PLANTS, test_method="hierarchical", measure="bray-curtis",
                                                show="tree fit").as_pandas()
    x = example_frame("meadow")[PLANTS].to_numpy(dtype=float)
    d = pdist(x, "braycurtis")
    r, heights = cophenet(make_tree(d, "average"), d)
    np.testing.assert_allclose(fit["distance"], d, rtol=1e-14)
    np.testing.assert_allclose(fit["height in the tree"], heights, rtol=1e-14)
    first, second = np.triu_indices(len(x), k=1)
    assert fit["first row"].tolist() == first.tolist() and fit["second row"].tolist() == second.tolist()
    assert f"Cophenetic correlation {r:.3f}" in capsys.readouterr().out
    with pytest.raises(SimplydataError, match='test_method="hierarchical"'):
        _table("meadow", engine).add_clusters(columns=PLANTS, show="tree fit")


def test_best_leaf_order_is_scipy_optimal_leaf_ordering(capsys):
    from scipy.cluster.hierarchy import dendrogram, linkage as make_tree, optimal_leaf_ordering
    from scipy.spatial.distance import pdist

    chart = _table("meadow", "pandas").start_chart()
    chart.draw_cluster_tree(columns=PLANTS, measure="bray-curtis", names="plot", order_leaves_best=True)
    assert "optimal_leaf_ordering" in capsys.readouterr().out
    frame = example_frame("meadow")
    d = pdist(frame[PLANTS].to_numpy(dtype=float), "braycurtis")
    best = optimal_leaf_ordering(make_tree(d, "average"), d)
    expected = dendrogram(best, labels=[str(v) for v in frame["plot"]], no_plot=True)["ivl"]
    ax = chart._render().axes[0]
    assert [t.get_text() for t in ax.get_xticklabels()] == expected
    with pytest.raises(SimplydataError, match="True or False"):
        _table("meadow", "pandas").start_chart().draw_cluster_tree(columns=PLANTS, order_leaves_best="yes")


# ---------------------------------------------------------------- S4: MATLAB files
def _mat(tmp_path):
    from scipy.io import savemat

    path = tmp_path / "experiment.mat"
    savemat(path, {"signals": np.arange(24.0).reshape(4, 6), "other": np.ones((4, 6)), "label": "run one",
                   "vector": np.array([1.5, -999.0, 3.0])})
    return path


def test_mat_file_variable_is_scipy_loadmat(tmp_path, capsys):
    from scipy.io import loadmat

    path = _mat(tmp_path)
    block = sdata.number_block(str(path), values="signals")
    np.testing.assert_array_equal(block.as_numpy(), loadmat(path)["signals"])
    assert "io.loadmat" in capsys.readouterr().out
    stacked = sdata.number_block(str(path), values=["signals", "other"])
    np.testing.assert_array_equal(stacked.as_numpy(), np.stack([loadmat(path)["signals"], loadmat(path)["other"]]))
    vector = sdata.number_block(str(path), values="vector", empty_values=[-999])
    np.testing.assert_array_equal(vector.as_numpy(), [[1.5, np.nan, 3.0]])  # MATLAB keeps a row as 1 x 3


def test_mat_file_lists_its_variables_and_refuses_what_is_not_numbers(tmp_path, capsys):
    path = _mat(tmp_path)
    with pytest.raises(SimplydataError, match="values= says which one") as found:
        sdata.number_block(str(path))
    assert "signals (4 x 6 double)" in str(found.value) and "label" in str(found.value)
    with pytest.raises(SimplydataError, match="not an array of numbers"):
        sdata.number_block(str(path), values="label")
    with pytest.raises(SimplydataError, match="Did you mean"):
        sdata.number_block(str(path), values="signal")
    with pytest.raises(SimplydataError, match="keep_on_disk"):
        sdata.number_block(str(path), values="signals", keep_on_disk=True)
    with pytest.raises(SimplydataError, match="never downloads"):
        sdata.number_block("https://example.org/experiment.mat", values="signals")
    sdata.show_whats_inside(str(path))
    out = capsys.readouterr().out
    assert "signals: 4 x 6 (double)" in out and "io.whosmat" in out
    newer = tmp_path / "newer.mat"  # the 128-byte header of a MATLAB 7.3 (HDF5) file: version 2 at bytes 124-125
    newer.write_bytes(b"MATLAB 7.3 MAT-file".ljust(116) + b"\0" * 8 + b"\0\x02IM" + b"\0" * 64)
    with pytest.raises(SimplydataError, match="MATLAB 7.3"):
        sdata.number_block(str(newer), values="signals")


def test_block_saves_a_mat_file_that_scipy_reads_back(tmp_path, capsys):
    from scipy.io import loadmat

    path = _mat(tmp_path)
    block = sdata.number_block(str(path), values="signals")
    out_path = tmp_path / "out.mat"
    block.save(str(out_path))
    assert set(p.name for p in tmp_path.iterdir()) == {"experiment.mat", "out.mat"}  # nothing written elsewhere
    np.testing.assert_array_equal(loadmat(out_path)["signals"], loadmat(path)["signals"])
    named = sdata.number_block([[1.0, 2.0], [3.0, 4.0]], directions_named=["time", "channel"])
    named.save(str(tmp_path / "named.mat"))
    out = capsys.readouterr().out
    assert "io.savemat" in out and "not the names and labels" in out
    np.testing.assert_array_equal(loadmat(tmp_path / "named.mat")["values"], [[1.0, 2.0], [3.0, 4.0]])


# ---------------------------------------------------------------- S5: working days without given dates
HOLIDAYS = ["2026-12-25", "2026-12-26", "2027-01-01"]


@pytest.mark.parametrize("fast", [False, True])
def test_working_days_skipping_dates_are_numpy_busdaycalendar(fast, capsys):
    calendar = np.busdaycalendar(holidays=HOLIDAYS)
    run = sdata.make_run_of_dates("2026-12-01", to="2027-01-08", every="working day", skipping_dates=HOLIDAYS,
                                  fast=fast)
    days = np.arange(np.datetime64("2026-12-01"), np.datetime64("2027-01-09"))
    expected = days[np.is_busday(days, busdaycal=calendar)]
    got = pd.to_datetime(pd.Series(run.get_column("date"))).to_numpy().astype("datetime64[D]")
    np.testing.assert_array_equal(got, expected)
    assert "leaving out 2 skipped dates (1 more falls on a weekend" in capsys.readouterr().out
    plain = sdata.make_run_of_dates("2026-12-01", to="2027-01-08", every="working day", fast=fast)
    assert run.as_pandas()["date"].dtype == plain.as_pandas()["date"].dtype  # one time unit, so they join alike
    counted = sdata.make_run_of_dates("2026-12-24", how_many=5, every="working day", skipping_dates=HOLIDAYS)
    start = np.busday_offset("2026-12-24", 0, roll="forward", busdaycal=calendar)
    got = pd.to_datetime(pd.Series(counted.get_column("date"))).to_numpy().astype("datetime64[D]")
    np.testing.assert_array_equal(got, np.busday_offset(start, np.arange(5), busdaycal=calendar))


@pytest.mark.parametrize("engine", ENGINES)
def test_working_day_formulas_skip_the_given_dates_as_numpy(engine):
    data = {"sent": pd.to_datetime(["2026-12-21", "2026-12-01", "2026-12-24"]),
            "back": pd.to_datetime(["2027-01-04", "2026-12-31", "2027-01-05"])}
    table = _frame(engine, data)
    table.add_column("days", "count_working_days(sent, back, skipping_dates=['2026-12-25', '2026-12-26', "
                             "'2027-01-01'])")
    table.add_column("due", "add_working_days(sent, 5, skipping_dates=['2026-12-25', '2027-01-01'])")
    frame = table.as_pandas()
    sent = data["sent"].to_numpy().astype("datetime64[D]")
    back = data["back"].to_numpy().astype("datetime64[D]")
    assert frame["days"].tolist() == np.busday_count(sent, back, holidays=HOLIDAYS).tolist()
    due = np.busday_offset(sent, 5, roll="forward", holidays=["2026-12-25", "2027-01-01"])
    assert frame["due"].to_numpy().astype("datetime64[D]").tolist() == due.tolist()


def test_skipping_dates_say_plainly_what_is_wrong():
    with pytest.raises(SimplydataError, match='every="working day"'):
        sdata.make_run_of_dates("2026-12-01", to="2026-12-31", every="day", skipping_dates=["2026-12-25"])
    with pytest.raises(SimplydataError, match="list of dates"):
        sdata.make_run_of_dates("2026-12-01", to="2026-12-31", every="working day", skipping_dates="2026-12-25")
    with pytest.raises(SimplydataError, match="not one"):
        sdata.make_run_of_dates("2026-12-01", to="2026-12-31", every="working day", skipping_dates=["Christmas"])
    table = sdata.table(pd.DataFrame({"a": pd.to_datetime(["2026-12-01"]), "b": pd.to_datetime(["2026-12-31"])}))
    with pytest.raises(SimplydataError, match="list of dates in quotes"):
        table.add_column("n", "count_working_days(a, b, skipping_dates=a)")
    with pytest.raises(SimplydataError, match="skipping_dates="):
        table.add_column("n", "count_working_days(a, b, holidays=['2026-12-25'])")


# ---------------------------------------------------------------- S6: from the end
@pytest.mark.parametrize("engine", ENGINES)
def test_split_column_from_the_end_is_pandas_rsplit(engine, capsys):
    files = ["report.final.pdf", "readme", "data.csv", None]
    table = _frame(engine, {"file": files, "size": [1, 2, 3, 4]})
    table.split_column("file", separator=".", into=["name", "ending"], from_the_end=True)
    frame = table.as_pandas()
    expected = pd.Series(files, dtype=object).str.rsplit(".", n=1, expand=True)
    assert list(frame.columns) == ["name", "ending", "size"]
    for column, i in (("name", 0), ("ending", 1)):
        assert [None if pd.isna(v) else v for v in frame[column]] == \
            [None if pd.isna(v) else v for v in expected[i]]
    out = capsys.readouterr().out
    assert "from the end" in out and "the rest stays in name" in out


@pytest.mark.parametrize("engine", ENGINES)
def test_position_of_from_the_end_is_pandas_rfind(engine):
    names = ["banana", "kiwi", "ananas", None]
    table = _frame(engine, {"name": names})
    table.add_column_with_part_of_text("last_an", from_column="name", position_of="an", from_the_end=True)
    found = pd.Series(names, dtype=object).str.rfind("an")
    expected = [None if pd.isna(v) or v < 0 else int(v) for v in found]
    assert [None if pd.isna(v) else int(v) for v in table.as_pandas()["last_an"]] == expected


def test_from_the_end_goes_with_position_of_and_is_true_or_false():
    table = sdata.table(pd.DataFrame({"name": ["banana"]}))
    with pytest.raises(SimplydataError, match="goes with position_of="):
        table.add_column_with_part_of_text("x", from_column="name", before="n", from_the_end=True)
    with pytest.raises(SimplydataError, match="True or False"):
        table.split_column("name", separator="n", into=["a", "b"], from_the_end="yes")


# ---------------------------------------------------------------- the names of the parent libraries point here
@pytest.mark.parametrize("typed, word", [
    ("scipy.stats.qmc.Sobol", 'make_spread_out_points("sobol"'),
    ("scipy.stats.qmc.LatinHypercube", 'make_spread_out_points("latin hypercube"'),
    ("scipy.stats.qmc.MultinomialQMC", 'make_spread_out_points("multinomial"'),
    ("scipy.stats.qmc.discrepancy", "make_spread_out_points"),
    ("scipy.spatial.distance.mahalanobis", 'measure="mahalanobis"'),
    ("scipy.spatial.distance.sqeuclidean", 'measure="squared euclidean"'),
    ("scipy.spatial.distance.directed_hausdorff", 'test_method="hausdorff"'),
    ("scipy.cluster.hierarchy.centroid", 'linkage="centroid"'),
    ("scipy.cluster.hierarchy.median", 'linkage="median"'),
    ("scipy.cluster.hierarchy.cophenet", 'show="tree fit"'),
    ("scipy.cluster.hierarchy.optimal_leaf_ordering", "order_leaves_best=True"),
    ("scipy.io.loadmat", 'number_block("experiment.mat"'),
    ("scipy.io.savemat", 'save("out.mat")'),
    ("np.busdaycalendar", "skipping_dates="),
    ("np.strings.rfind", "from_the_end=True"),
    ("np.strings.rpartition", "from_the_end=True"),
    ("scipy.signal.correlation_lags", "rows_back="),
])
def test_parent_names_point_to_the_batch_32_words(typed, word, capsys):
    sdata.help(typed)
    out = capsys.readouterr().out
    assert word in out and "as_numpy()" not in out and "as_pandas()" not in out, out


# ---------------------------------------------------------------- the independent review of batch 32
def test_many_spread_out_points_need_no_table_of_every_pair(capsys):
    """Laptop crash guard: 32,768 points made SciPy geometric_discrepancy build every pair (4.3 GB); the closest pair
    now comes from SciPy spatial.KDTree, and the discrepancy is left out above 10,000 points."""
    from scipy.spatial import KDTree
    from scipy.stats import qmc

    points = sdata.make_spread_out_points("sobol", how_many=2 ** 15, dimensions=2, with_seed=1).as_numpy()
    unit = qmc.Sobol(2, rng=1).random(2 ** 15)
    np.testing.assert_array_equal(points, unit)
    closest = KDTree(unit).query(unit, k=2)[0][:, 1].min()
    out = capsys.readouterr().out
    assert f"Smallest distance between two points {closest:.3g}" in out and "up to 10,000 points only" in out
    small = qmc.Sobol(2, rng=1).random(64)
    sdata.make_spread_out_points("sobol", how_many=64, dimensions=2, with_seed=1)
    assert f"points {qmc.geometric_discrepancy(small):.3g}" in capsys.readouterr().out  # the same number as SciPy's


@pytest.mark.parametrize("call, words", [
    (dict(how_many=2 ** 31, dimensions=2), "at most 1,000,000 points"),
    (dict(how_many=1_000_000, dimensions=20), "at most 10,000,000"),
])
def test_too_many_spread_out_points_are_refused_plainly(call, words):
    with pytest.raises(SimplydataError) as found:
        sdata.make_spread_out_points("sobol", with_seed=1, **call)
    assert words in str(found.value)


def _inverted_points():
    from scipy.cluster.hierarchy import is_monotonic, linkage as make_tree

    rng = np.random.default_rng(3)  # the reviewer's data: the first 8 normal points of seed 3 with an inversion
    for _ in range(200):
        x = rng.normal(size=(8, 2))
        if not is_monotonic(make_tree(x, "centroid")):
            return x
    raise AssertionError("no inverted tree found")


def test_an_inverted_tree_is_named_and_not_said_to_be_cut_by_r(capsys):
    x = _inverted_points()
    table = sdata.table(pd.DataFrame(x, columns=["p", "q"]))
    for k in range(2, 8):
        table.make_copy().add_clusters(how_many=k, test_method="hierarchical", linkage="centroid", same_scale=False)
        out = capsys.readouterr().out
        assert "has an inversion" in out and "R cutree refuses" in out and "cutree(k" not in out, out
        assert "tied heights" not in out, out


def test_a_tree_cut_into_fewer_clusters_is_not_said_to_be_cut_into_the_number_asked(capsys):
    """Chapter 17 of the statistics book: with median linkage the meadow tree has an inversion and gives 2 clusters
    when 3 are asked; the Method line said "cut into 3" (fcluster's maxclust gives at most 3)."""
    plants = ["clover", "daisy", "buttercup", "dandelion", "nettle", "thistle", "moss", "fern", "orchid", "yarrow"]
    _table("meadow", "pandas").add_clusters(columns=plants, how_many=3, test_method="hierarchical", linkage="median")
    out = capsys.readouterr().out
    assert "Made 2 clusters" in out and "could only be cut into 2 clusters, not 3" in out, out
    method = next(line for line in out.splitlines() if line.startswith("Method:"))
    assert "cut into 3" not in method and 'fcluster(t=3, criterion="maxclust"), which gives at most 3 clusters' \
        in method, method


def test_a_silhouette_width_is_printed_in_the_band_its_label_names(monkeypatch, capsys):
    """Chapter 17 of the statistics book: an average width of 0.253 was printed as 0.25 with the label "weak
    structure", while the guide on the same line says "0.25 or less no real structure"."""
    from simplydata import _r
    from simplydata.table import community_r

    monkeypatch.setattr(_r, "r_ready", lambda *a, **k: True)
    for width, shown, label in ((0.253, "0.253", "weak structure"), (0.2504, "0.2504", "weak structure"),
                                (0.248, "0.25", "no real structure"), (0.704, "0.704", "strong structure"),
                                (0.36, "0.36", "weak structure")):
        monkeypatch.setattr(community_r, "silhouettes", lambda *a, w=width, **k: {"average": w})
        _table("meadow", "pandas").add_clusters(columns=["clover", "daisy", "moss"], how_many=3,
                                                test_method="hierarchical")
        out = capsys.readouterr().out
        assert f"Average silhouette width {shown}: {label}" in out, out


SILHOUETTE_GUIDE = ("Kaufman & Rousseeuw's guide: above 0.70 strong, above 0.50 to 0.70 reasonable, above 0.25 to 0.50 "
                    "weak and could be made by the method, 0.25 or less no real structure")


def _band_of_the_guide(width):
    """The band SILHOUETTE_GUIDE puts a printed width in, read literally."""
    if width > 0.70:
        return "strong structure"
    if width > 0.50:
        return "reasonable structure"
    if width > 0.25:
        return "weak structure"
    return "no real structure"


def test_the_silhouette_guide_and_the_label_agree_at_every_boundary(monkeypatch, capsys):
    """Chapter 17 fix round (review FIX-FIRST 1): the guide printed "0.26 to 0.50 weak, 0.25 or less no real
    structure", so 0.253 labelled weak lay in neither band, and 0.25001 was printed as 0.2500 with the label weak.
    The printed guide now uses the cut-offs of the label, and the printed width lies in the band its label names."""
    from simplydata import _r
    from simplydata.table import community_r

    monkeypatch.setattr(_r, "r_ready", lambda *a, **k: True)
    for width, shown, label in ((0.2504, "0.2504", "weak structure"), (0.253, "0.253", "weak structure"),
                                (0.25001, "0.25001", "weak structure"), (0.25, "0.25", "no real structure"),
                                (0.50, "0.50", "weak structure"), (0.505, "0.51", "reasonable structure"),
                                (0.70, "0.70", "reasonable structure"), (0.7004, "0.7004", "strong structure")):
        monkeypatch.setattr(community_r, "silhouettes", lambda *a, w=width, **k: {"average": w})
        _table("meadow", "pandas").add_clusters(columns=["clover", "daisy", "moss"], how_many=3,
                                                test_method="hierarchical")
        out = capsys.readouterr().out
        assert f"Average silhouette width {shown}: {label}" in out, out
        assert SILHOUETTE_GUIDE in out, out
        assert _band_of_the_guide(float(shown)).startswith(label.split(" that")[0]), (width, shown, label)


def test_the_anosim_printout_says_r_runs_from_minus_1_to_1(monkeypatch, capsys):
    """Chapter 17 fix round: the ANOSIM line said only what 0 and 1 mean, as if R ran from 0 to 1; R runs from -1
    to 1 (vegan::anosim), and below 0 the rows are less alike within groups than between them."""
    from simplydata.table import community_r

    plants = ["clover", "daisy", "buttercup", "dandelion", "nettle", "thistle", "moss", "fern", "orchid", "yarrow"]
    table = _table("meadow", "pandas")
    monkeypatch.setattr(community_r, "anosim", lambda *a, **k: {"r": -0.04, "p": 0.71, "spread_f": 0.5,
                                                                "spread_p": 0.5, "distances": np.full(30, 0.3)})
    table.compare_profiles_of(plants, for_each_group_in="grazed", test_method="anosim")
    out = capsys.readouterr().out
    assert "ANOSIM R = -0.0400" in out or "ANOSIM R = -0.04" in out, out
    assert ("R runs from -1 to 1 and is usually between 0 and 1; 0 means the groups are as different as the rows "
            "within them, 1 that they are completely apart, and below 0 that rows are less alike within groups than "
            "between them") in out, out


def test_the_totals_note_leaves_real_amounts_as_raw_counts(capsys):
    """Chapter 17 fix round: on the meadow plots (plants: real amounts) the note told the reader to turn the counts
    into shares or use Aitchison distances; it now says that depends on where the totals come from."""
    plants = ["clover", "daisy", "buttercup", "dandelion", "nettle", "thistle", "moss", "fern", "orchid", "yarrow"]
    _table("meadow", "pandas").find_distances_between_rows(columns=plants)
    out = capsys.readouterr().out
    assert ("Note: the rows have very different totals (from 60 to 136). If the totals come from the effort of "
            "sampling (such as sequencing depth), Bray-Curtis on raw counts mixes them with the make-up: turn the "
            'counts into shares first, or use measure="aitchison". If they are real amounts (such as plants in a '
            "plot), raw counts are right.") in out, out


def test_the_simper_printout_says_the_ratio_is_in_the_table(monkeypatch, capsys):
    """Chapter 17 fix round: the last SIMPER line explained a ratio the printout does not show; it now says the
    ratio is a column of the table given back."""
    from simplydata.table import community_r

    found = {"no_yes": {"column": ["clover", "moss"], "average": np.array([0.1, 0.05]), "sd": np.array([0.08, 0.05]),
                        "ratio": np.array([1.25, 1.0]), "ava": np.array([5.0, 2.0]), "avb": np.array([9.0, 3.0]),
                        "cumsum": np.array([0.6, 0.9]), "p": np.array([0.01, 0.4])}}
    monkeypatch.setattr(community_r, "simper", lambda *a, **k: found)
    result = _table("meadow", "pandas").compare_profiles_of(["clover", "moss"], for_each_group_in="grazed",
                                                            show="contributions")
    out = capsys.readouterr().out
    assert ('The table given back also has each column\'s "ratio": the average contribution over its standard '
            "deviation; a column that adds steadily has a ratio above 1.") in out, out
    assert result.as_pandas()["ratio"].tolist() == [1.25, 1.0]


def test_the_chao1_printout_calls_it_a_lower_bound(monkeypatch, capsys):
    """Chapter 17 fix round: the Chao1 line said "the number there would be if sampling went on"; Chao1 is an
    estimate of the number in all, seen and unseen, and a lower bound (Chao 1987)."""
    from simplydata.table import community_r

    genes = ["blaTEM", "blaCTXM", "sul1", "sul2", "tetA", "tetM"]
    rows = 24
    chao = np.vstack([np.full(rows, 6.0), np.full(rows, 6.5), np.full(rows, 0.4), np.full(rows, 6.0),
                      np.full(rows, 0.1)])
    monkeypatch.setattr(community_r, "diversity", lambda x, *a, **k: {
        "richness": np.full(len(x), 6.0), "shannon": np.full(len(x), 1.5), "simpson": np.full(len(x), 0.7),
        "invsimpson": np.full(len(x), 3.3), "hill": np.full((len(x), 3), 4.0), "chao": chao[:, :len(x)],
        "rarefied": None})
    _table("resistome", "pandas").add_diversity_columns(columns=genes, show="chao1")
    out = capsys.readouterr().out
    assert ("Chao1 averages 6.5 kinds: an estimate of how many kinds there are in all, seen and unseen, and a lower "
            "bound, so the true number can be higher") in out, out
    assert "if sampling went on" not in out, out


def test_mat_files_keep_matlab_sizes(tmp_path):
    from scipy.io import loadmat, savemat

    path = tmp_path / "sizes.mat"
    savemat(path, {"column": np.array([[1.0], [2.0], [3.0]]), "row": np.array([[1.0, 2.0, 3.0]]),
                   "cube": np.arange(12.0).reshape(4, 1, 3), "empty": np.zeros((0, 3))})
    column = sdata.number_block(str(path), values="column")
    assert column.find_shape() == (3, 1)
    column.save(str(tmp_path / "back.mat"))
    assert loadmat(tmp_path / "back.mat")["column"].shape == (3, 1)
    assert sdata.number_block(str(path), values="cube").find_shape() == (4, 1, 3)
    with pytest.raises(SimplydataError, match="holds no numbers"):
        sdata.number_block(str(path), values="empty")
    with pytest.raises(SimplydataError, match="same shape"):
        sdata.number_block(str(path), values=["row", "column"])
    flat = sdata.number_block([1.0, 2.0, 3.0])
    flat.save(str(tmp_path / "flat.mat"))
    assert loadmat(tmp_path / "flat.mat")["values"].shape == (1, 3)
    with pytest.raises(SimplydataError, match="does not exist"):
        flat.save(str(tmp_path / "no_such_folder" / "x.mat"))


def test_show_does_not_say_a_column_was_added(capsys):
    table = _table("meadow", "pandas")
    table.add_clusters(columns=PLANTS, test_method="hierarchical", show="tree fit")
    out = capsys.readouterr().out
    assert "Added the column" not in out and "does not change" in out
    fit = table.add_clusters(columns=PLANTS, test_method="hierarchical", show="cophenetic correlation")
    assert "height in the tree" in fit.as_pandas().columns  # the approved other name of "tree fit"


@pytest.mark.parametrize("measure", ["dice", "rogers-tanimoto", "russell-rao", "sokal-sneath", "yule"])
def test_present_absent_measures_refuse_rows_with_nothing_present(measure):
    table = sdata.table(pd.DataFrame({"a": [0.0, 1, 2], "b": [0.0, 3, 0]}))
    with pytest.raises(SimplydataError, match="nothing present"):
        table.find_distances_between_rows(columns=["a", "b"], measure=measure)


def test_yule_says_where_it_has_no_distance(capsys):
    from scipy.spatial.distance import pdist

    table = sdata.table(pd.DataFrame({"a": [1.0, 1, 0], "b": [1.0, 0, 1], "c": [1.0, 1, 1]}))
    found = table.find_distances_between_rows(columns=["a", "b", "c"], measure="yule").as_pandas()
    assert found["2"][0] == pdist(np.array([[1, 1, 1], [1, 0, 1]]) > 0, "yule")[0] == 0.0
    assert "no Yule distance" in capsys.readouterr().out


def test_skipped_dates_are_counted_in_the_range_asked_for(capsys):
    sdata.make_run_of_dates("2026-12-19", to="2026-12-31", every="working day", skipping_dates=["2026-12-21"])
    assert "leaving out 1 skipped date;" in capsys.readouterr().out


def test_skipping_dates_in_a_formula_once_and_long_lists():
    table = sdata.table(pd.DataFrame({"a": pd.to_datetime(["2026-01-02"]), "b": pd.to_datetime(["2026-12-31"])}))
    with pytest.raises(SimplydataError, match="give it once"):
        table.add_column("n", "count_working_days(a, b, skipping_dates=['2026-12-25'], skipping_dates=['2026-12-24'])")
    days = [str(d) for d in pd.bdate_range("2026-02-02", periods=40).date]
    listed = ", ".join(f"'{d}'" for d in days)
    table.add_column("n", f"count_working_days(a, b, skipping_dates=[{listed}])")
    expected = np.busday_count("2026-01-02", "2026-12-31", holidays=days)
    assert table.as_pandas()["n"].tolist() == [expected]


def test_holidays_is_the_other_name_of_skipping_dates(capsys):
    run = sdata.make_run_of_dates("2026-12-21", to="2026-12-31", every="working day", holidays=["2026-12-25"])
    assert run.count_rows() == 8
    assert "skipping_dates" in capsys.readouterr().out
    table = sdata.table(pd.DataFrame({"a": pd.to_datetime(["2026-12-21"]), "b": pd.to_datetime(["2026-12-31"])}))
    with pytest.raises(SimplydataError, match="holidays= is skipping_dates="):
        table.add_column("n", "count_working_days(a, b, holidays=['2026-12-25'])")


def test_spread_out_point_texts_and_numpy_inputs(capsys):
    from scipy.stats import qmc

    sdata.make_spread_out_points("latin hypercube", how_many=4, dimensions=2, with_seed=1)
    assert "4 Latin hypercube points" in capsys.readouterr().out
    sdata.make_spread_out_points("poisson disk", how_many=4, dimensions=3, with_seed=1)
    assert "radius 0.05, in the unit cube" in capsys.readouterr().out
    for bad in ("2", 2.7):
        with pytest.raises(SimplydataError, match="whole number"):
            sdata.make_spread_out_points("normal", how_many=4, averages=[0, 0], dimensions=bad, with_seed=1)
    with pytest.raises(SimplydataError, match='"multinomial"'):
        sdata.make_spread_out_points("multinomial", how_many=4, tries=0, chances=[0.5, 0.5], with_seed=1)
    normal = sdata.make_spread_out_points("normal", how_many=4, averages=np.zeros(2), covariance=np.eye(2),
                                          with_seed=1)
    np.testing.assert_allclose(normal.as_numpy(), qmc.MultivariateNormalQMC([0, 0], np.eye(2), rng=1).random(4))
    boxed = sdata.make_spread_out_points("sobol", how_many=4, dimensions=2, between=np.array([[0, 10], [5, 6]]),
                                         with_seed=1)
    np.testing.assert_allclose(boxed.as_numpy(), qmc.scale(qmc.Sobol(2, rng=1).random(4), [0, 5], [10, 6]))
