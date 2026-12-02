"""The reliability study for batch 32 (S1-S6, approved by Manish 2026-11-28): spread-out points (SciPy stats.qmc),
the new measures of find_distances_between_rows and the Hausdorff distance, three more linkages, the tree fit and the
best leaf order, MATLAB files, working days without given dates and text from the end. Each runs on real data and is
compared with the parent library (SciPy, NumPy, pandas, Polars) and, where base R does the same in a few lines, with
R.

cases_underneath.py loads this file and adds the cases. The data: Fisher's iris, mtcars, the 50 US state centres and
AirPassengers (R datasets), and the dune meadows (R vegan). Spread-out points take no data of their own, so the ends
(between=), averages, covariance and chances come from real data; they are checked against SciPy with the same seed
(no R package for quasi-random points is in the study's R list). The simplydata side reads its results only with
simplydata words; positions count from 1, as in R.
"""

from __future__ import annotations

import textwrap

IRIS = '["Sepal.Length", "Sepal.Width", "Petal.Length", "Petal.Width"]'
ENDS = f"cols = {IRIS}\nlow = [float(data[c].min()) for c in cols]\nhigh = [float(data[c].max()) for c in cols]\n"
CARS = '["mpg", "cyl", "disp", "hp", "drat", "wt", "qsec", "vs", "am", "gear", "carb"]'
CARS_R = "x <- cbind(mpg, cyl, disp, hp, drat, wt, qsec, vs, am, gear, carb)\n"
DUNE = 'species = [c for c in data.columns if c not in ("Management", "A1")]\n'
DUNE_R = ('e <- new.env(); utils::data(list = c("dune", "dune.env"), package = "vegan", envir = e); '
          "x <- as.matrix(e$dune) > 0\n")
# a, b, c, d of two rows on present / absent (both, only the first, only the second, neither), then the measure
PAIR_R = ("pair <- function(u, v) c(a = sum(u & v), b = sum(u & !v), c = sum(!u & v), d = sum(!u & !v))\n"
          "D <- outer(seq_len(nrow(x)), seq_len(nrow(x)), Vectorize(function(i, j) {{ "
          "k <- pair(x[i, ], x[j, ]); a <- k[[1]]; b <- k[[2]]; c <- k[[3]]; d <- k[[4]]; n <- a + b + c + d; "
          "{formula} }}))\n"
          "diag(D) <- 0\n")  # a row against itself: 0, as SciPy squareform
PRESENT = {"dice": "(b + c) / (2 * a + b + c)",
           "rogers-tanimoto": "2 * (b + c) / (a + d + 2 * (b + c))",
           "russell-rao": "(n - a) / n",
           "sokal-sneath": "2 * (b + c) / (a + 2 * (b + c))",
           "yule": "if (b * c == 0) 0 else 2 * b * c / (a * d + b * c)"}
METRIC = {"correlation": "correlation", "jensen-shannon": "jensenshannon", "mahalanobis": "mahalanobis",
          "standardized euclidean": "seuclidean", "squared euclidean": "sqeuclidean", "dice": "dice",
          "rogers-tanimoto": "rogerstanimoto", "russell-rao": "russellrao", "sokal-sneath": "sokalsneath",
          "yule": "yule"}
CONTINUOUS_R = {
    "correlation": "D <- 1 - cor(t(x))",
    "squared euclidean": "D <- as.matrix(dist(x))^2",
    "standardized euclidean": "D <- as.matrix(dist(sweep(x, 2, apply(x, 2, sd), `/`)))",
    "mahalanobis": ("S <- cov(x)\n"
                    "D <- outer(1:32, 1:32, Vectorize(function(i, j) sqrt(mahalanobis(x[i, ], x[j, ], S))))"),
    "jensen-shannon": ("p <- x / rowSums(x)\n"
                       "js <- function(u, v) { m <- (u + v) / 2; "
                       "k <- function(w) sum(ifelse(w > 0, w * log(w / m), 0)); sqrt((k(u) + k(v)) / 2) }\n"
                       "D <- outer(1:32, 1:32, Vectorize(function(i, j) js(p[i, ], p[j, ])))"),
}


def _code(*parts: str) -> str:
    return "\n".join(textwrap.dedent(part).strip("\n") for part in parts if part and part.strip())
OURS_DISTANCES = """
    d = sdata.table(data).find_distances_between_rows(columns={columns}, measure="{measure}")
    {{"0 to 2": d.get_cell_at(row=0, column="2"), "4 to 19": d.get_cell_at(row=4, column="19"),
     "total": sum(d.get_column(str(i)).find_total() for i in range({rows}))}}
"""
PARENT_DISTANCES = """
    from scipy.spatial.distance import pdist, squareform
    d = squareform(pdist({x}, "{metric}"))
    {{"0 to 2": d[0, 2], "4 to 19": d[4, 19], "total": d.sum()}}
"""
R_LIST = "list(`0 to 2` = D[1, 3], `4 to 19` = D[5, 20], total = sum(D))"  # simplydata names rows from 0: its 0 and 2 are R's 1 and 3


def cases(Case):
    def points(option, title, call, scipy, dataset="iris", start=ENDS):
        return Case("sdata.make_spread_out_points", title, dataset, "real data", option=option,
                    ours=_code(start, f"""
                        points = sdata.make_spread_out_points({call})
                        {{"total of column 1": points.get_column(0).find_total(),
                         "total of the last column": points.get_column(-1).find_total(),
                         "row 1, column 1": points.get_number_at(row=0, column=0), "points": points.count_rows()}}
                    """),
                    parent=_code(start, f"""
                        from scipy.stats import qmc
                        p = {scipy}
                        {{"total of column 1": p[:, 0].sum(), "total of the last column": p[:, -1].sum(),
                         "row 1, column 1": p[0, 0], "points": len(p)}}
                    """), parent_label="SciPy stats.qmc (the same seed)", parent_tolerance=1e-13,
                    note="Spread-out points have no published answer; the same seed gives SciPy's points.")

    def continuous(measure):
        return Case("table.find_distances_between_rows", f"mtcars: the {measure} distances between the 32 cars",
                    "mtcars", "real data", option=f'measure="{measure}"',
                    ours=OURS_DISTANCES.format(columns=CARS, measure=measure, rows=32),
                    parent=_code(f"x = data[{CARS}].to_numpy(dtype=float)",
                                 PARENT_DISTANCES.format(x="x", metric=METRIC[measure])),
                    parent_label=f"SciPy spatial.distance.pdist ({METRIC[measure]})", parent_tolerance=1e-12,
                    r=CARS_R + CONTINUOUS_R[measure] + "\n" + R_LIST, r_tolerance=1e-9)

    def present(measure):
        return Case("table.find_distances_between_rows", f"dune: the {measure} distances between the 20 meadows "
                    "(present / absent)", "dune (vegan)", "real data", option=f'measure="{measure}"',
                    ours=_code(DUNE, OURS_DISTANCES.format(columns="species", measure=measure, rows=20)),
                    parent=_code(DUNE, "x = data[species].to_numpy(dtype=float) > 0",
                                 PARENT_DISTANCES.format(x="x", metric=METRIC[measure])),
                    parent_label=f"SciPy spatial.distance.pdist ({METRIC[measure]})", parent_tolerance=1e-12,
                    r=DUNE_R + PAIR_R.format(formula=PRESENT[measure]) + R_LIST, r_packages=("vegan",),
                    r_tolerance=1e-12)

    def linkage(kind, r_method, r_square):
        r = (f"z <- scale(cbind(Sepal.Length, Sepal.Width, Petal.Length, Petal.Width))\n"
             f"h <- hclust(dist(z){'^2' if r_square else ''}, method = \"{r_method}\")\n"
             "g <- cutree(h, 3); g <- match(g, unique(g))\n"
             "list(`cluster of flower 51` = g[51], `size of cluster 1` = sum(g == 1), "
             "`size of cluster 2` = sum(g == 2))")
        return Case("table.add_clusters", f"iris: three clusters with {kind} linkage (the four measurements, each on "
                    "the same scale)", "iris", "real data", option=f'linkage="{kind}"',
                    ours=f"""
                        t = sdata.table(data).add_clusters(columns={IRIS}, how_many=3, test_method="hierarchical",
                                                           linkage="{kind}")
                        c = t.get_column("cluster")
                        {{"cluster of flower 51": c.get_number_at(50),
                         "size of cluster 1": c.turn_into_yes_or_no(is_equal_to=1).find_total(),
                         "size of cluster 2": c.turn_into_yes_or_no(is_equal_to=2).find_total()}}
                    """,
                    parent=f"""
                        import pandas as pd
                        from scipy.cluster import hierarchy
                        x = data[{IRIS}].to_numpy(dtype=float)
                        z = (x - x.mean(axis=0)) / x.std(axis=0, ddof=1)
                        g = pd.factorize(hierarchy.fcluster(hierarchy.linkage(z, "{kind}"), 3, "maxclust"))[0] + 1
                        {{"cluster of flower 51": g[50], "size of cluster 1": (g == 1).sum(),
                         "size of cluster 2": (g == 2).sum()}}
                    """, parent_label=f"SciPy cluster.hierarchy.linkage ({kind}) and fcluster", parent_tolerance=0,
                    r="" if r_method is None else r, r_tolerance=0)

    return [
        # ---------------------------------------------------------------- S1: spread-out points
        points("", "iris: 64 Sobol' points between the smallest and biggest sepal length and width",
               "\"sobol\", how_many=64, dimensions=2, between=[[low[0], high[0]], [low[1], high[1]]], with_seed=1",
               "qmc.scale(qmc.Sobol(2, rng=1).random(64), low[:2], high[:2])"),
        points('kind="halton"', "iris: 150 Halton points (one for each flower) within the ranges of the four "
               "measurements", "\"halton\", how_many=150, dimensions=4, between=[list(e) for e in zip(low, high)], "
               "with_seed=2", "qmc.scale(qmc.Halton(4, rng=2).random(150), low, high)"),
        points('kind="latin hypercube"', "iris: a Latin hypercube of 150 points within the ranges of the four "
               "measurements", "\"latin hypercube\", how_many=150, dimensions=4, "
               "between=[list(e) for e in zip(low, high)], with_seed=3",
               "qmc.scale(qmc.LatinHypercube(4, rng=3).random(150), low, high)"),
        points('kind="poisson disk"', "iris: Poisson disk points within the ranges of petal length and width",
               "\"poisson disk\", how_many=60, dimensions=2, between=[[low[2], high[2]], [low[3], high[3]]], "
               "with_seed=4", "qmc.scale(qmc.PoissonDisk(2, rng=4).random(60), low[2:], high[2:])"),
        points('kind="normal"', "iris: 32 spread-out points of a normal distribution with the averages and "
               "covariance of the four measurements",
               "\"normal\", how_many=32, averages=m, covariance=s, with_seed=5",
               "qmc.MultivariateNormalQMC(m, s, rng=5).random(32)",
               start=f"m = data[{IRIS}].mean().tolist()\ns = data[{IRIS}].cov().to_numpy().tolist()\n"),
        points('kind="multinomial"', "mtcars: 8 spread-out shares of 32 cars among 4, 6 and 8 cylinders, with the "
               "shares of the data as chances", "\"multinomial\", how_many=8, tries=32, chances=p, with_seed=6",
               "qmc.MultinomialQMC(p, 32, rng=6).random(8)", dataset="mtcars",
               start="p = (data['cyl'].value_counts().sort_index() / len(data)).tolist()\n"),
        points("between=", "iris: 128 Sobol' points, each direction between the smallest and biggest of one "
               "measurement", "\"sobol\", how_many=128, dimensions=4, between=[list(e) for e in zip(low, high)], "
               "with_seed=7", "qmc.scale(qmc.Sobol(4, rng=7).random(128), low, high)"),
        # ---------------------------------------------------------------- S2: the new measures
        *[continuous(m) for m in CONTINUOUS_R],
        *[present(m) for m in PRESENT],
        Case("table.find_distances_to_rows_of", "state.center: the Hausdorff distance between the centres of the "
             "first 25 and the last 25 US states (longitude and latitude in degrees)", "state.center (R datasets)",
             "real data", option='test_method="hausdorff"',
             ours="""
                 first = sdata.table(data); first.keep_first_rows(25)
                 last = sdata.table(data); last.keep_last_rows(25)
                 h = first.find_distances_to_rows_of(last, using=["lon", "lat"], test_method="hausdorff")
                 {"first to last": h.get_cell_at(row=0, column="distance"),
                  "last to first": h.get_cell_at(row=1, column="distance")}
             """,
             parent="""
                 from scipy.spatial.distance import directed_hausdorff
                 a, b = data[["lon", "lat"]].to_numpy(float)[:25], data[["lon", "lat"]].to_numpy(float)[25:]
                 {"first to last": directed_hausdorff(a, b)[0], "last to first": directed_hausdorff(b, a)[0]}
             """, parent_label="SciPy spatial.distance.directed_hausdorff", parent_tolerance=1e-14,
             r="""
                 d <- as.matrix(dist(cbind(lon, lat)))[1:25, 26:50]
                 list(`first to last` = max(apply(d, 1, min)), `last to first` = max(apply(d, 2, min)))
             """, r_tolerance=1e-12),
        # ---------------------------------------------------------------- S3: linkages, tree fit, leaf order
        linkage("centroid", None, True),
        linkage("median", None, True),
        linkage("weighted", "mcquitty", False),
        Case("table.add_clusters", "iris: the tree fit of Ward's tree on the four measurements (each on the same "
             "scale): the height at which each pair of flowers joins", "iris", "real data", option='show="tree fit"',
             ours=f"""
                 fit = sdata.table(data).add_clusters(columns={IRIS}, test_method="hierarchical", show="tree fit")
                 {{"flowers 1 and 2": fit.get_cell_at(row=0, column="height in the tree"),
                  "flowers 1 and 150": fit.get_cell_at(row=148, column="height in the tree"),
                  "total of the heights": fit.get_column("height in the tree").find_total()}}
             """,
             parent=f"""
                 from scipy.cluster import hierarchy
                 from scipy.spatial.distance import pdist
                 x = data[{IRIS}].to_numpy(dtype=float)
                 d = pdist((x - x.mean(axis=0)) / x.std(axis=0, ddof=1))
                 c = hierarchy.cophenet(hierarchy.linkage(d, "ward"), d)[1]
                 {{"flowers 1 and 2": c[0], "flowers 1 and 150": c[148], "total of the heights": c.sum()}}
             """, parent_label="SciPy cluster.hierarchy.cophenet", parent_tolerance=1e-12,
             r="""
                 z <- scale(cbind(Sepal.Length, Sepal.Width, Petal.Length, Petal.Width))
                 c <- as.matrix(cophenetic(hclust(dist(z), "ward.D2")))
                 list(`flowers 1 and 2` = c[1, 2], `flowers 1 and 150` = c[1, 150], `total of the heights` = sum(c) / 2)
             """, r_tolerance=1e-9),
        Case("draw_cluster_tree", "mtcars: the cluster tree of the 32 cars (each measure on the same scale) with the "
             "leaves in the best order", "mtcars", "real data", option="order_leaves_best=",
             ours=f"""
                 chart = sdata.table(data).start_chart()
                 chart.draw_cluster_tree(columns={CARS}, names="model", linkage="average", order_leaves_best=True)
                 leaves = [t.get_text() for t in chart._render().axes[0].get_xticklabels()]
                 {{"first leaf is the Mazda RX4": float(leaves[0] == "Mazda RX4"),
                  "place of the Ferrari Dino": float(leaves.index("Ferrari Dino") + 1),
                  "place of the Volvo 142E": float(leaves.index("Volvo 142E") + 1)}}
             """,
             parent=f"""
                 from scipy.cluster import hierarchy
                 from scipy.spatial.distance import pdist
                 x = data[{CARS}].to_numpy(dtype=float)
                 d = pdist((x - x.mean(axis=0)) / x.std(axis=0, ddof=1))
                 tree = hierarchy.optimal_leaf_ordering(hierarchy.linkage(d, "average"), d)
                 leaves = hierarchy.dendrogram(tree, labels=list(data["model"]), no_plot=True)["ivl"]
                 {{"first leaf is the Mazda RX4": float(leaves[0] == "Mazda RX4"),
                  "place of the Ferrari Dino": float(leaves.index("Ferrari Dino") + 1),
                  "place of the Volvo 142E": float(leaves.index("Volvo 142E") + 1)}}
             """, parent_label="SciPy cluster.hierarchy.optimal_leaf_ordering", parent_tolerance=0),
        # ---------------------------------------------------------------- S4: MATLAB files
        Case("sdata.number_block", "iris: the 150 x 4 measurements read back from a MATLAB file", "iris", "real data",
             option="values= (a MATLAB file)",
             ours=f"""
                 import os, tempfile
                 from scipy.io import savemat
                 path = os.path.join(tempfile.mkdtemp(), "iris.mat")
                 savemat(path, {{"iris": data[{IRIS}].to_numpy(dtype=float), "species": "setosa"}})
                 block = sdata.number_block(path, values="iris")
                 {{"total": block.find_total(), "row 51, column 3": block.get_number_at(row=50, column=2),
                  "rows": block.find_shape()[0]}}
             """,
             parent=f"""
                 import os, tempfile
                 from scipy.io import loadmat, savemat
                 path = os.path.join(tempfile.mkdtemp(), "iris.mat")
                 savemat(path, {{"iris": data[{IRIS}].to_numpy(dtype=float)}})
                 a = loadmat(path)["iris"]
                 {{"total": a.sum(), "row 51, column 3": a[50, 2], "rows": a.shape[0]}}
             """, parent_label="SciPy io.loadmat", parent_tolerance=0),
        Case("block.save", "AirPassengers: the 144 months as a block of 12 years x 12 months, saved to a MATLAB file "
             "and read back", "AirPassengers", "real data", option='"out.mat"',
             ours="""
                 import os, tempfile
                 path = os.path.join(tempfile.mkdtemp(), "out.mat")
                 block = sdata.number_block(np.asarray(data["passengers"], dtype=float).reshape(12, 12).tolist())
                 block.save(path)
                 back = sdata.number_block(path, values="values")
                 {"total": back.find_total(), "1960, December": back.get_number_at(row=11, column=11)}
             """,
             parent="""
                 import os, tempfile
                 from scipy.io import loadmat, savemat
                 path = os.path.join(tempfile.mkdtemp(), "out.mat")
                 savemat(path, {"values": np.asarray(data["passengers"], dtype=float).reshape(12, 12)},
                         do_compression=True)
                 a = loadmat(path)["values"]
                 {"total": a.sum(), "1960, December": a[11, 11]}
             """, parent_label="SciPy io.savemat and loadmat", parent_tolerance=0,
             r="""
                 list(total = sum(passengers), `1960, December` = passengers[144])
             """, r_tolerance=0),
        # ---------------------------------------------------------------- S5: working days without given dates
        Case("sdata.make_run_of_dates", "AirPassengers: the working days of 1949-1960 without the first day of each "
             "month of the series", "AirPassengers", "real data", option="skipping_dates=",
             ours="""
                 run = sdata.make_run_of_dates("1949-01-01", to="1960-12-31", every="working day",
                                               skipping_dates=list(data["month"]))
                 {"working days": run.count_rows(),
                  "first": float(pd.Timestamp(run.get_cell_at(row=0, column="date")).toordinal()),
                  "last": float(pd.Timestamp(run.get_cell_at(row=-1, column="date")).toordinal())}
             """,
             parent="""
                 calendar = np.busdaycalendar(holidays=list(data["month"]))
                 days = np.arange(np.datetime64("1949-01-01"), np.datetime64("1961-01-01"))
                 kept = pd.DatetimeIndex(days[np.is_busday(days, busdaycal=calendar)])
                 {"working days": len(kept), "first": float(kept[0].toordinal()), "last": float(kept[-1].toordinal())}
             """, parent_label="NumPy busdaycalendar and is_busday", parent_tolerance=0,
             r="""
                 d <- seq(as.Date("1949-01-01"), as.Date("1960-12-31"), by = "day")
                 k <- d[!(format(d, "%u") %in% c("6", "7")) & !(d %in% as.Date(month))]
                 list(`working days` = length(k), first = as.numeric(k[1]) + 719163,
                      last = as.numeric(k[length(k)]) + 719163)
             """, r_tolerance=0),
        Case("table.add_column", "AirPassengers: 20 working days after the first of each month, skipping the first of "
             "every month of 1949", "AirPassengers", "real data",
             option="skipping_dates in count_working_days() and add_working_days()",
             ours="""
                 t = sdata.table(data).turn_into_dates("month")
                 skip = ", ".join(f"'{m}'" for m in data["month"][:12])  # 1949: a formula is 500 letters at most
                 t.add_column("due", f"add_working_days(month, 20, skipping_dates=[{skip}])")
                 t.add_column("days", f"count_working_days(month, due, skipping_dates=[{skip}])")
                 {"total of the working days": t.get_column("days").find_total(),
                  "last due": float(pd.Timestamp(t.get_cell_at(row=143, column="due")).toordinal())}
             """,
             parent="""
                 days = pd.to_datetime(data["month"]).to_numpy().astype("datetime64[D]")
                 holidays = list(data["month"][:12])
                 due = np.busday_offset(days, 20, roll="forward", holidays=holidays)
                 counted = np.busday_count(days, due, holidays=holidays)
                 {"total of the working days": counted.sum(), "last due": float(pd.Timestamp(due[-1]).toordinal())}
             """, parent_label="NumPy busday_offset and busday_count (holidays=)", parent_tolerance=0),
        # ---------------------------------------------------------------- S6: text from the end
        Case("table.split_column", "mtcars: each model name split at its last space (make and model, last word)",
             "mtcars", "real data", option="from_the_end=",
             ours="""
                 t = sdata.table(data).split_column("model", separator=" ", into=["first_words", "last_word"],
                                                    from_the_end=True)
                 {"different last words": t.count_different_values_in("last_word"),
                  "names without a space": t.keep_rows_where("last_word", is_empty=True).count_rows()}
             """,
             parent="""
                 parts = data["model"].str.rsplit(" ", n=1, expand=True)
                 {"different last words": parts[1].nunique(), "names without a space": parts[1].isna().sum()}
             """, parent_label="pandas str.rsplit", parent_tolerance=0,
             r="""
                 spaced <- grepl(" ", model)
                 last <- ifelse(spaced, sub(".* ", "", model), NA)
                 list(`different last words` = length(unique(last[spaced])), `names without a space` = sum(!spaced))
             """, r_tolerance=0),
        Case("table.add_column_with_part_of_text", "mtcars: where the last \"a\" of each model name starts",
             "mtcars", "real data", option="from_the_end=",
             ours="""
                 t = sdata.table(data).add_column_with_part_of_text("last_a", from_column="model", position_of="a",
                                                                    from_the_end=True)
                 {"total": t.get_column("last_a").find_total(), "first car": t.get_cell_at(row=0, column="last_a"),
                  "names without an a": t.keep_rows_where("last_a", is_empty=True).count_rows()}
             """,
             parent="""
                 found = data["model"].str.rfind("a")
                 {"total": found[found >= 0].sum(), "first car": found[0],
                  "names without an a": (found < 0).sum()}
             """, parent_label="pandas str.rfind", parent_tolerance=0,
             r="""
                 p <- sapply(gregexpr("a", model, fixed = TRUE), max)
                 # R counts from 1; simplydata from 0, as pandas and Python
                 list(total = sum(p[p > 0] - 1), `first car` = p[1] - 1, `names without an a` = sum(p < 0))
             """, r_tolerance=0),
    ]
