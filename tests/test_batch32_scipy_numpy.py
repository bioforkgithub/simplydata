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
        small.find_distances_between_rows(measure="standardized euclidean")
    with pytest.raises(SimplydataError, match="more rows than columns"):
        small.find_distances_between_rows(measure="mahalanobis")
    flat = sdata.table(pd.DataFrame({"a": [1.0, 2.0, 3.0], "b": [1.0, 5.0, 3.0]}))
    with pytest.raises(SimplydataError, match="no correlation"):
        flat.find_distances_between_rows(measure="correlation")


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
    assert fit["first row"].tolist() == (first + 1).tolist() and fit["second row"].tolist() == (second + 1).tolist()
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
    np.testing.assert_array_equal(vector.as_numpy(), [1.5, np.nan, 3.0])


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
    expected = [None if pd.isna(v) or v < 0 else v + 1 for v in found]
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
