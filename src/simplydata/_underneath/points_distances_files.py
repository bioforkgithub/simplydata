"""Batch 32 (S1-S6, approved by Manish 2026-11-28): spread-out points (SciPy stats.qmc), the new measures of
find_distances_between_rows and the Hausdorff distance (spatial.distance), three more linkages, the tree fit and the
best leaf order (cluster.hierarchy), MATLAB files (io.loadmat, savemat), working days without given dates (NumPy
busdaycalendar) and text from the end (pandas rfind, rsplit), each next to the library code that does the same job."""

from . import Entry

PLANTS = '["clover", "daisy", "buttercup", "dandelion", "nettle", "thistle", "moss", "fern", "orchid", "yarrow"]'
ALSO_POINTS = ("simplydata also prints how even the points are (SciPy qmc.discrepancy and geometric_discrepancy) and "
               "says the seed.")


def _points(option: str, call: str, scipy: str, choice: str = "", grid: bool = True) -> Entry:
    return Entry(
        word="sdata.make_spread_out_points", option=option,
        ours=f"""
            sdata.make_spread_out_points({call})
        """,
        code={"SciPy": f"""
            from scipy.stats import qmc
            # make_spread_out_points({call})
            {scipy}{"   # (1)" if choice else ""}
        """},
        compare="value", tolerance=1e-14,
        choices=(choice,) if choice else (),
        also=ALSO_POINTS if grid else "simplydata also says the seed and turns SciPy's warnings into plain notes.",
    )


def _measure(measure: str, metric: str, present: bool) -> Entry:
    x = "x > 0" if present else "x"
    return Entry(
        word="table.find_distances_between_rows", option=f'measure="{measure}"',
        data="meadow",
        ours=f"""
            table = sdata.get_example("meadow")
            table.find_distances_between_rows(columns={PLANTS}, measure="{measure}", names="plot")
        """,
        code={"SciPy": f"""
            import pandas as pd
            from scipy.spatial.distance import pdist, squareform
            df = pd.read_csv("meadow.csv")
            x = df.iloc[:, 3:].to_numpy(dtype=float)
            # find_distances_between_rows(columns=plants, measure="{measure}", names="plot")
            d = squareform(pdist({x}, "{metric}")){"   # (1)" if present else ""}
            out = pd.DataFrame(d, columns=list(df["plot"]))
            out.insert(0, "plot", df["plot"])
            out
        """},
        compare="table", tolerance=1e-12,
        choices=("present / absent: a value above 0 is present, as measure=\"jaccard\" (vegan binary = TRUE).",)
        if present else (),
        also="simplydata also refuses what the measure cannot compare (values below 0, a flat column, fewer rows "
             "than columns) with a plain sentence.",
    )


def _linkage(linkage: str) -> Entry:
    return Entry(
        word="table.add_clusters", option=f'linkage="{linkage}"',
        data="meadow",
        ours=f"""
            table = sdata.get_example("meadow")
            table.add_clusters(columns={PLANTS}, how_many=3, test_method="hierarchical", linkage="{linkage}")
            table.keep_columns(*["cluster"])
        """,
        code={"SciPy": f"""
            import pandas as pd
            from scipy.cluster import hierarchy
            x = pd.read_csv("meadow.csv").iloc[:, 3:].to_numpy(dtype=float)
            z = (x - x.mean(axis=0)) / x.std(axis=0, ddof=1)
            # add_clusters(columns=plants, how_many=3, test_method="hierarchical", linkage="{linkage}")
            tree = hierarchy.linkage(z, method="{linkage}", metric="euclidean")
            cluster = hierarchy.fcluster(tree, 3, criterion="maxclust")
            pd.DataFrame({{"cluster": pd.factorize(cluster)[0] + 1}})
        """},
        compare="table", tolerance=0,
        also="simplydata also numbers the clusters in the order they first appear and prints their sizes"
             + (" and a note when the tree has an inversion." if linkage != "weighted" else "."),
    )


ENTRIES = [
    # ---------------------------------------------------------------- S1: spread-out points
    _points("", '"sobol", how_many=64, dimensions=2, with_seed=1', "qmc.Sobol(2, rng=1).random(64)",
            "Sobol' points scrambled (SciPy's default: a random linear matrix scramble with a digital shift), so the "
            "seed matters and the points are not the bare Sobol' sequence."),
    _points('kind="halton"', '"halton", how_many=50, dimensions=2, with_seed=1', "qmc.Halton(2, rng=1).random(50)"),
    _points('kind="latin hypercube"', '"latin hypercube", how_many=20, dimensions=3, with_seed=1',
            "qmc.LatinHypercube(3, rng=1).random(20)"),
    _points('kind="poisson disk"', '"poisson disk", how_many=40, dimensions=2, with_seed=1',
            "qmc.PoissonDisk(2, rng=1).random(40)",
            "no two points closer than 0.05 of the unit square (SciPy PoissonDisk's own radius)."),
    _points('kind="normal"', '"normal", how_many=16, averages=[0, 5], covariance=[[1, 0.5], [0.5, 2]], with_seed=1',
            "qmc.MultivariateNormalQMC([0, 5], [[1, 0.5], [0.5, 2]], rng=1).random(16)", grid=False),
    _points('kind="multinomial"', '"multinomial", how_many=8, tries=10, chances=[0.2, 0.3, 0.5], with_seed=1',
            "qmc.MultinomialQMC([0.2, 0.3, 0.5], 10, rng=1).random(8)", grid=False),
    _points("between=", '"sobol", how_many=32, dimensions=2, between=[[0, 10], [5, 6]], with_seed=1',
            "qmc.scale(qmc.Sobol(2, rng=1).random(32), [0, 5], [10, 6])"),
    # ---------------------------------------------------------------- S2: more measures, the Hausdorff distance
    _measure("correlation", "correlation", False),
    _measure("dice", "dice", True),
    _measure("jensen-shannon", "jensenshannon", False),
    _measure("mahalanobis", "mahalanobis", False),
    _measure("rogers-tanimoto", "rogerstanimoto", True),
    _measure("russell-rao", "russellrao", True),
    _measure("standardized euclidean", "seuclidean", False),
    _measure("sokal-sneath", "sokalsneath", True),
    _measure("squared euclidean", "sqeuclidean", False),
    _measure("yule", "yule", True),
    Entry(
        word="table.find_distances_to_rows_of", option='test_method="hausdorff"',
        data="stations",
        ours="""
            table = sdata.get_example("stations")
            other = sdata.table(sdata.get_example("stations"))
            table.keep_first_rows(10)
            other.keep_last_rows(20)
            table.find_distances_to_rows_of(other, using=["east", "north"], test_method="hausdorff", names="station")
        """,
        code={"SciPy": """
            import pandas as pd
            from scipy.spatial.distance import directed_hausdorff
            df = pd.read_csv("stations.csv")
            a, b = df.head(10), df.tail(20)
            # find_distances_to_rows_of(other, using=["east", "north"], test_method="hausdorff", names="station")
            there, i, j = directed_hausdorff(a[["east", "north"]].to_numpy(), b[["east", "north"]].to_numpy())
            back, k, m = directed_hausdorff(b[["east", "north"]].to_numpy(), a[["east", "north"]].to_numpy())
            pd.DataFrame({"way": ["this table to the other", "the other table to this one"],
                          "distance": [there, back],
                          "row of this table": [a["station"].iloc[i], a["station"].iloc[m]],
                          "row of the other table": [b["station"].iloc[j], b["station"].iloc[k]]})
        """},
        compare="table", tolerance=1e-12,
        also="simplydata also prints the Hausdorff distance itself, the larger of the two ways.",
    ),
    # ---------------------------------------------------------------- S3: linkages, tree fit, best leaf order
    _linkage("centroid"),
    _linkage("median"),
    _linkage("weighted"),
    Entry(
        word="table.add_clusters", option='show="tree fit"',
        data="meadow",
        ours=f"""
            table = sdata.get_example("meadow")
            table.add_clusters(columns={PLANTS}, test_method="hierarchical", measure="bray-curtis", show="tree fit")
        """,
        code={"SciPy": """
            import numpy as np, pandas as pd
            from scipy.cluster import hierarchy
            from scipy.spatial.distance import pdist
            d = pdist(pd.read_csv("meadow.csv").iloc[:, 3:].to_numpy(dtype=float), "braycurtis")
            # add_clusters(columns=plants, test_method="hierarchical", measure="bray-curtis", show="tree fit")
            r, heights = hierarchy.cophenet(hierarchy.linkage(d, "average"), d)
            first, second = np.triu_indices(30, k=1)
            pd.DataFrame({"first row": first + 1, "second row": second + 1, "distance": d,
                          "height in the tree": heights})
        """},
        compare="table", tolerance=1e-12,
        also="simplydata also prints the cophenetic correlation r and adds the clusters' sizes.",
    ),
    Entry(
        word="draw_cluster_tree", option="order_leaves_best=",
        data="meadow",
        ours=f"""
            table = sdata.get_example("meadow")
            chart = sdata.chart(table)
            chart.draw_cluster_tree(columns={PLANTS}, measure="bray-curtis", names="plot", order_leaves_best=True)
        """,
        code={"SciPy": """
            import matplotlib.pyplot as plt, pandas as pd
            from scipy.cluster import hierarchy
            from scipy.spatial.distance import pdist
            df = pd.read_csv("meadow.csv")
            d = pdist(df.iloc[:, 3:].to_numpy(dtype=float), "braycurtis")
            # draw_cluster_tree(columns=plants, measure="bray-curtis", names="plot", order_leaves_best=True)
            tree = hierarchy.optimal_leaf_ordering(hierarchy.linkage(d, "average"), d)
            found = hierarchy.dendrogram(tree, labels=list(df["plot"]), no_plot=True)
            fig, ax = plt.subplots()
            for xs, ys in zip(found["icoord"], found["dcoord"]):
                ax.plot(xs, ys)
            ax.set_xticks(range(5, 10 * len(df), 10), found["ivl"])
        """},
        compare="chart", check=("lines", "ticks"), tolerance=1e-9,
        also="simplydata also prints the cophenetic correlation, which the new order does not change.",
    ),
    # ---------------------------------------------------------------- S4: MATLAB files
    Entry(
        word="sdata.number_block", option="values= (a MATLAB file)",
        ours="""
            import os, tempfile
            import numpy as np
            path = os.path.join(tempfile.mkdtemp(), "experiment.mat")
            sdata.number_block(np.arange(12.0).reshape(3, 4)).save(path)
            sdata.number_block(path, values="values")
        """,
        code={"SciPy": """
            import os, tempfile
            import numpy as np
            from scipy.io import loadmat, savemat
            path = os.path.join(tempfile.mkdtemp(), "experiment.mat")
            savemat(path, {"values": np.arange(12.0).reshape(3, 4)})
            # number_block("experiment.mat", values="values")
            loadmat(path, variable_names=["values"], squeeze_me=True)["values"]   # (1)
        """},
        compare="value", tolerance=0,
        choices=("directions of size 1 are dropped (squeeze_me=True): a MATLAB column of 5 numbers is a block of 5.",),
        also="simplydata also lists the variables (SciPy whosmat) when values= is left out, refuses text, cells and "
             "structs plainly, and never opens a web address.",
    ),
    Entry(
        word="block.save", option='"out.mat"',
        ours="""
            import os, tempfile
            import numpy as np
            path = os.path.join(tempfile.mkdtemp(), "out.mat")
            sdata.number_block(np.arange(12.0).reshape(3, 4)).save(path)
            sdata.number_block(path, values="values")
        """,
        code={"SciPy": """
            import os, tempfile
            import numpy as np
            from scipy.io import loadmat, savemat
            path = os.path.join(tempfile.mkdtemp(), "out.mat")
            # save("out.mat")
            savemat(path, {"values": np.arange(12.0).reshape(3, 4)}, do_compression=True)   # (1)
            loadmat(path)["values"]
        """},
        compare="value", tolerance=0,
        choices=("one compressed variable named as in the file the block came from, or \"values\".",),
        also="simplydata also says that a MATLAB file keeps no direction names or labels (.nc keeps them).",
    ),
    # ---------------------------------------------------------------- S5: working days without given dates
    Entry(
        word="sdata.make_run_of_dates", option="skipping_dates=",
        ours="""
            sdata.make_run_of_dates("2026-12-01", to="2026-12-31", every="working day",
                                    skipping_dates=["2026-12-25", "2026-12-26"])
        """,
        code={"NumPy": """
            import numpy as np, pandas as pd
            # make_run_of_dates("2026-12-01", to="2026-12-31", every="working day", skipping_dates=[...])
            calendar = np.busdaycalendar(holidays=["2026-12-25", "2026-12-26"])
            days = np.arange(np.datetime64("2026-12-01"), np.datetime64("2027-01-01"))
            pd.DataFrame({"date": pd.DatetimeIndex(days[np.is_busday(days, busdaycal=calendar)]).as_unit("us")})
        """},
        compare="table",
        also="simplydata also says how many of the dates given fell on working days in the run.",
    ),
    Entry(
        word="table.add_column", option="skipping_dates in count_working_days() and add_working_days()",
        data="shop",
        ours="""
            table = sdata.get_example("shop")
            table.turn_into_dates("date")
            table.add_column("reply_by", "add_working_days(date, 10, skipping_dates=['2026-01-01', '2026-01-06'])")
        """,
        code={
            "NumPy": """
                import numpy as np
                import pandas as pd
                df = pd.read_csv("shop.csv", parse_dates=["date"])
                # add_column("reply_by", "add_working_days(date, 10, skipping_dates=[...])")
                days = df["date"].values.astype("datetime64[D]")
                calendar = np.busdaycalendar(holidays=["2026-01-01", "2026-01-06"])
                due = np.busday_offset(days, 10, roll="forward", busdaycal=calendar)
                df.assign(reply_by=due.astype("datetime64[us]"))
            """,
            "Polars": """
                import datetime as dt
                import polars as pl
                df = pl.read_csv("shop.csv", try_parse_dates=True)
                # add_column("reply_by", "add_working_days(date, 10, skipping_dates=[...])")
                holidays = [dt.date(2026, 1, 1), dt.date(2026, 1, 6)]
                df.with_columns(pl.col("date").dt.add_business_days(10, holidays=holidays, roll="forward")
                                .alias("reply_by"))
            """,
        },
        compare="table",
        also="simplydata also works it out with Polars on a pandas table, so both engines give one answer.",
    ),
    # ---------------------------------------------------------------- S6: text from the end
    Entry(
        word="table.split_column", option="from_the_end=",
        data="fruit",
        ours="""
            table = sdata.get_example("fruit")
            table.split_column("shop", separator=" ", into=["first_words", "last_word"], from_the_end=True)
        """,
        code={"pandas": """
            import pandas as pd
            df = pd.read_csv("fruit.csv")
            # split_column("shop", separator=" ", into=["first_words", "last_word"], from_the_end=True)
            parts = df["shop"].str.rsplit(" ", n=1, expand=True)
            at = df.columns.get_loc("shop")
            df = df.drop(columns="shop")
            df.insert(at, "first_words", parts[0].str.strip())
            df.insert(at + 1, "last_word", parts[1].str.strip())
            df
        """},
        compare="table",
        also="simplydata also says how many texts had fewer or more pieces, and splits Polars tables the same way.",
    ),
    Entry(
        word="table.add_column_with_part_of_text", option="from_the_end=",
        data="marks",
        ours="""
            table = sdata.get_example("marks")
            table.add_column_with_part_of_text("last_a", from_column="name", position_of="a", from_the_end=True)
        """,
        code={"pandas": """
            import pandas as pd
            df = pd.read_csv("marks.csv")
            # add_column_with_part_of_text("last_a", from_column="name", position_of="a", from_the_end=True)
            found = df["name"].str.rfind("a")
            df.assign(last_a=(found + 1).where(found >= 0))
        """},
        compare="table",
        also="simplydata also counts characters on both engines (Polars counts bytes) and says how many texts had "
             "no match.",
    ),
]
