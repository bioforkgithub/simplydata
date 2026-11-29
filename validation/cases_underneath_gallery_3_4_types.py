"""matplotlib gallery, batches 3 and 4: the new chart words and options read back as data on real, published datasets.

The options of the chart types (families H, L, M and Q1): box plot details and boxes from summary numbers, the
back-to-back and the weighted histogram, violins made of bars and what is inside a violin, the confidence ellipse,
polar lines and bars, the bar of pie, names with leader lines, the nested pie and the colour of hatch patterns.

As in cases_underneath_gallery_1_2.py, the simplydata side reads what its own chart drew with the simplydata read-back
words (chart.get_numbers_drawn(), chart.get_text_drawn()) and table words where they read it; what no simplydata word
reads yet (the corners of a box, the lines of a box plot, where a sideways bar starts, an ellipse's size, the colour
of a pattern, where a leader line goes) is read with the same chart_facts() and matplotlib getters the tests use, and
the code says so. The library side draws the same chart with matplotlib or seaborn, independently of simplydata's
code, and reads it the same way; R gives the numbers the chart should show (quantiles, counts, shares, averages,
covariances), in plain base R.

The datasets are those of the study, read from R's datasets package: Fisher's iris, warpbreaks, mtcars and
Seatbelts (UK drivers killed or seriously injured, 1969-84).
"""

from __future__ import annotations

import textwrap

FACTS = "import numpy as np\nfrom simplydata._underneath.check import chart_facts\n"
LIBRARY = ("import matplotlib.pyplot as plt\nimport numpy as np\nimport pandas as pd\nimport seaborn as sns\n"
           "from matplotlib.colors import to_hex\nfrom simplydata._underneath.check import chart_facts\n")


def _code(*parts: str) -> str:
    return "\n".join(textwrap.dedent(p).strip("\n") for p in parts if p)


def _ours(build: str, read: str = "", facts: str = "") -> str:
    """simplydata code: build `chart`, then `read` (ending in the dict of numbers). With `facts` (what no simplydata
    word reads yet), the drawn figure is in fig, its first chart in ax and its chart_facts() in f."""
    if not facts:
        return _code(build, read)
    return _code(FACTS, "from matplotlib.colors import to_hex", build, f"""
        # no simplydata word reads {facts} yet
        fig = chart._render()
        ax = fig.axes[0]
        f = chart_facts(ax)
    """, read)


def _library(*parts: str) -> str:
    """Library code: the drawing (on `ax`, in `fig`), then chart_facts() into f and the reading parts, the last one
    ending in the dict of numbers."""
    return _code(LIBRARY, parts[0], "f = chart_facts(ax)", *parts[1:])


def _case(Case, word, title, dataset, ours, parent, label, tolerance=1e-12, r="", r_tolerance=1e-12, note="",
          option=""):
    return Case(word, title, dataset, "real data", ours=ours, parent=parent, parent_label=label,
                parent_tolerance=tolerance, r=r, r_tolerance=r_tolerance, note=note, option=option)


# ---------------------------------------------------------------- shared readers (the same on both sides)
# the corners of each box (its heights, sorted) by the name under it, and the ends of the lines drawn at each place
# (whiskers, caps, medians: the lowest and the highest), leaving out the marks (lone values, averages)
BOX_PARTS = """
    names = [t.get_text() for t in ax.get_xticklabels()]
    corners = {name: sorted({float(v) for v in points[:, 1]}) for name, (n, points) in zip(names, f["shapes"])}
    ends = {}
    for line in ax.get_lines():
        if line.get_linestyle() in ("None", ""):
            continue
        place = names[int(round(float(np.mean(line.get_xdata()))))]
        low, high = ends.get(place, (np.inf, -np.inf))
        ends[place] = (min(low, float(np.min(line.get_ydata()))), max(high, float(np.max(line.get_ydata()))))
"""
AVERAGE_MARKS = """
    names = [t.get_text() for t in ax.get_xticklabels()]
    marks = {names[int(round(float(line.get_xdata()[0])))]: float(line.get_ydata()[0]) for line in ax.get_lines()
             if line.get_marker() == "^"}
"""
SIDEWAYS_BARS = """
    bars = [r for r in ax.patches if r.__class__.__name__ == "Rectangle" and r.get_height() > 0]
    names = [t.get_text() for t in ax.get_xticklabels()]
    widths = {name: 0.0 for name in names}
    off_centre = 0.0
    for r in bars:
        place = int(round(r.get_x() + r.get_width() / 2))
        widths[names[place]] += r.get_width()
        off_centre = max(off_centre, abs(r.get_x() + r.get_width() / 2 - place))
"""
QUARTILE_LINES = """
    names = [t.get_text() for t in ax.get_xticklabels()]
    at = {name: [] for name in names}
    for xs, ys in f["lines"]:
        if len(ys) == 2 and ys[0] == ys[1]:
            at[names[int(round(float(np.mean(xs))))]].append(float(ys[0]))
    at = {name: sorted(v) for name, v in at.items()}
"""
# each oval's outline in the chart's numbers (matplotlib walks a circle in 8 curves: points 0, 6 and 12 are on the
# outline at -90, 0 and 90 degrees of the circle); its centre and its shape A A^T, A the two half-axes from the
# centre (the same for two ellipses with the same outline)
OVALS = """
    ovals = [p for p in ax.patches if p.__class__.__name__ in ("Ellipse", "PathPatch")]
    shapes = []
    for oval in ovals:
        v = (oval.get_transform() - ax.transData).transform(oval.get_path().vertices)
        centre = (v[0] + v[12]) / 2
        a, b = v[6] - centre, v[12] - centre
        shapes.append((centre[0], centre[1], a[0] ** 2 + b[0] ** 2, a[0] * a[1] + b[0] * b[1], a[1] ** 2 + b[1] ** 2))
"""
OVAL_DICT = """
    {f"{name} {what}": value for name, numbers in zip(["setosa", "versicolor", "virginica"], shapes)
     for what, value in zip(["centre x", "centre y", "shape xx", "shape xy", "shape yy"], numbers)}
"""
PATTERNS = """
    patterned = [a for a in list(ax.patches) + list(ax.collections)
                 if a.get_hatch() or any(getattr(a, "hatches", None) or [])]
    colours = [to_hex(c) for a in patterned for c in np.asarray(a.get_hatchcolor(), dtype=float).reshape(-1, 4)]
"""
PATTERN_DICT = """
    {"patterned": len(patterned), "white": colours.count("#ffffff"),
     "other colours": len(colours) - colours.count("#ffffff")}
"""
NOTCHES = """
    {f"{name} notch {end}": corners[name][i] for name in ("setosa", "versicolor", "virginica")
     for end, i in (("low", 1), ("high", -2))}
"""
WHISKERS = """
    {f"{t} whisker {end}": ends[t][i] for t in ("L", "M", "H") for end, i in (("low", 0), ("high", 1))}
"""
SUMMARY = """
    {f"{t} {what}": value for t in ("L", "M", "H") for what, value in
     (("box low", corners[t][0]), ("box high", corners[t][-1]), ("whisker low", ends[t][0]),
      ("whisker high", ends[t][1]))}
"""


def _boxes_cases(Case):
    """draw_boxes: notched=, with_average_mark=, whiskers_reach= and median=, middle_half=, whisker_ends=."""
    return [
        _case(Case, "draw_boxes", "iris: sepal length of each species, notched boxes", "iris",
              _ours('chart = sdata.chart(data).draw_boxes(x="Species", y="Sepal.Length", notched=True)',
                    _code(BOX_PARTS, NOTCHES), facts="the corners of a box"),
              _library("""
            fig, ax = plt.subplots()
            sns.boxplot(data, x="Species", y="Sepal.Length", notch=True, ax=ax)
        """, BOX_PARTS, NOTCHES), "seaborn boxplot(notch=True): matplotlib's notch, median +- 1.57 IQR / sqrt(n)",
              r="""
            out <- list()
            for (s in c("setosa", "versicolor", "virginica")) {
              x <- Sepal.Length[Species == s]
              q <- stats::quantile(x, c(0.25, 0.75), type = 7)
              half <- 1.57 * (q[[2]] - q[[1]]) / sqrt(length(x))
              out[[paste(s, "notch low")]] <- stats::median(x) - half
              out[[paste(s, "notch high")]] <- stats::median(x) + half
            }
            out
        """, option="notched="),
        _case(Case, "draw_boxes", "mtcars: miles per gallon by cylinders, with the average marked", "mtcars",
              _ours('chart = sdata.chart(data).draw_boxes(x="cyl", y="mpg", with_average_mark=True)', _code(
                  AVERAGE_MARKS, '{f"{cyl} cylinders average": marks[cyl] for cyl in ("4", "6", "8")}'),
                  facts="the marks of a box plot"),
              _library("""
            fig, ax = plt.subplots()
            sns.boxplot(data, x="cyl", y="mpg", showmeans=True, ax=ax)
        """, AVERAGE_MARKS, '{f"{cyl} cylinders average": marks[cyl] for cyl in ("4", "6", "8")}'),
              "seaborn boxplot(showmeans=True)", r="""
            m <- tapply(mpg, cyl, mean)
            list(`4 cylinders average` = m[["4"]], `6 cylinders average` = m[["6"]], `8 cylinders average` = m[["8"]])
        """, option="with_average_mark="),
        _case(Case, "draw_boxes", "warpbreaks: breaks by tension, the whiskers at the 5th and 95th percentiles",
              "warpbreaks",
              _ours('chart = sdata.chart(data).draw_boxes(x="tension", y="breaks", whiskers_reach=[5, 95])',
                    _code(BOX_PARTS, WHISKERS), facts="the lines of a box plot"),
              _library("""
            fig, ax = plt.subplots()
            sns.boxplot(data, x="tension", y="breaks", whis=(5, 95), ax=ax)
        """, BOX_PARTS, WHISKERS), "seaborn boxplot(whis=(5, 95))", r="""
            out <- list()
            for (t in c("L", "M", "H")) {
              x <- breaks[tension == t]
              q <- stats::quantile(x, c(0.05, 0.95), type = 7)
              out[[paste(t, "whisker low")]] <- min(x[x >= q[[1]]])  # the furthest value inside the percentiles
              out[[paste(t, "whisker high")]] <- max(x[x <= q[[2]]])
            }
            out
        """, option="whiskers_reach="),
        _case(Case, "draw_boxes", "warpbreaks: boxes drawn from the summary of breaks by tension (no values)",
              "warpbreaks", _ours("""
            table = sdata.table(data)
            summary = table.find_summary_of("breaks", for_each_group_in="tension",
                                            show=["smallest", "percentile 25", "median", "percentile 75", "biggest"])
            chart = summary.start_chart().draw_boxes(x="tension", median="median",
                                                     middle_half=["percentile 25", "percentile 75"],
                                                     whisker_ends=["smallest", "biggest"])
        """, _code(BOX_PARTS, SUMMARY), facts="the corners of a box"),
              _library("""
            groups = data.groupby("tension", sort=False)["breaks"]
            stats = [dict(label=t, med=x.median(), q1=x.quantile(0.25), q3=x.quantile(0.75), whislo=x.min(),
                          whishi=x.max(), fliers=[]) for t, x in groups]
            fig, ax = plt.subplots()
            ax.bxp(stats, positions=range(len(stats)), widths=0.8, patch_artist=True, showfliers=False)
        """, BOX_PARTS, SUMMARY), "pandas quantiles + matplotlib Axes.bxp", r="""
            out <- list()
            for (t in c("L", "M", "H")) {
              x <- breaks[tension == t]
              q <- stats::quantile(x, c(0.25, 0.75), type = 7)
              out[[paste(t, "box low")]] <- q[[1]]
              out[[paste(t, "box high")]] <- q[[2]]
              out[[paste(t, "whisker low")]] <- min(x)
              out[[paste(t, "whisker high")]] <- max(x)
            }
            out
        """, option="median=, middle_half=, whisker_ends="),
    ]


def _histogram_cases(Case):
    """draw_histogram: back_to_back= and weights=."""
    return [
        _case(Case, "draw_histogram", "warpbreaks: breaks of wool A upwards and wool B downwards", "warpbreaks",
              _ours("""
            chart = sdata.chart(data).draw_histogram(x="breaks", colour="wool", back_to_back=True)
            bars = chart.get_numbers_drawn().keep_rows_where("kind", is_equal_to="bar").as_list()
            heights = {wool: [row["y"] for row in bars if row["series"] == wool] for wool in ("A", "B")}
            {"wool A total": sum(heights["A"]), "wool B total": sum(heights["B"]), "wool A tallest": max(heights["A"]),
             "wool B deepest": min(heights["B"]), "bars": len(bars)}
        """), _library("""
            edges = np.histogram_bin_edges(data["breaks"], bins=10)
            fig, ax = plt.subplots()
            for sign, wool in zip((1, -1), ("A", "B")):
                counts, _ = np.histogram(data.loc[data["wool"] == wool, "breaks"], bins=edges)
                ax.bar(edges[:-1], sign * counts, width=np.diff(edges), align="edge", label=wool)
        """, """
            heights = {wool: [p.get_height() for p in c.patches] for wool, c in zip(("A", "B"), ax.containers)}
        """, """
            {"wool A total": sum(heights["A"]), "wool B total": sum(heights["B"]), "wool A tallest": max(heights["A"]),
             "wool B deepest": min(heights["B"]), "bars": len(f["bars"])}
        """), "NumPy histogram in common bins + matplotlib bar (the second group below 0)", r="""
            edges <- seq(min(breaks), max(breaks), length.out = 11)
            a <- table(cut(breaks[wool == "A"], edges, right = FALSE, include.lowest = TRUE))
            b <- table(cut(breaks[wool == "B"], edges, right = FALSE, include.lowest = TRUE))
            list(`wool A total` = sum(a), `wool B total` = -sum(b), `wool A tallest` = max(a),
                 `wool B deepest` = -max(b), bars = 20)
        """, option="back_to_back="),
        _case(Case, "draw_histogram", "mtcars: miles per gallon, each car counted by its horsepower", "mtcars",
              _ours("""
            chart = sdata.chart(data).draw_histogram(x="mpg", weights="hp")
            bars = chart.get_numbers_drawn().keep_rows_where("kind", is_equal_to="bar").as_list()
            heights = [row["y"] for row in bars]
            {"total": sum(heights), "tallest": max(heights), "first bar": heights[0]}
        """), _library("""
            fig, ax = plt.subplots()
            sns.histplot(data, x="mpg", weights="hp", bins=10, ax=ax)
        """, "heights = [p.get_height() for p in ax.patches]", """
            {"total": sum(heights), "tallest": max(heights), "first bar": heights[0]}
        """), "seaborn histplot(weights=)", r="""
            edges <- seq(min(mpg), max(mpg), length.out = 11)
            s <- tapply(hp, cut(mpg, edges, right = FALSE, include.lowest = TRUE), sum)
            s[is.na(s)] <- 0
            list(total = sum(hp), tallest = max(s), `first bar` = s[[1]])
        """, option="weights="),
    ]


def _violin_cases(Case):
    """draw_violins: drawn_as="bars" and inside=."""
    widths = """
        {"setosa widths": widths["setosa"], "versicolor widths": widths["versicolor"],
         "virginica widths": widths["virginica"], "widest bar": max(r.get_width() for r in bars),
         "off centre": off_centre}
    """
    quartiles = """
        {f"{name} {what}": at[name][i] for name in ("setosa", "versicolor", "virginica")
         for what, i in (("lower quartile", 0), ("median", 1), ("upper quartile", 2))}
    """
    return [
        _case(Case, "draw_violins", "iris: petal length of each species as sideways histograms", "iris",
              _ours('chart = sdata.chart(data).draw_violins(x="Species", y="Petal.Length", drawn_as="bars")',
                    _code(SIDEWAYS_BARS, widths), facts="where a sideways bar starts"),
              _library("""
            edges = np.histogram_bin_edges(data["Petal.Length"], bins=10)
            groups = list(data["Species"].unique())
            counts = [np.histogram(data.loc[data["Species"] == g, "Petal.Length"], bins=edges)[0] for g in groups]
            biggest = max(c.max() for c in counts)
            fig, ax = plt.subplots()
            for place, c in enumerate(counts):
                width = c / biggest * 0.8
                ax.barh(edges[:-1] + np.diff(edges) / 2, width, height=np.diff(edges), left=place - width / 2)
            ax.set_xticks(range(len(groups)), labels=groups)
        """, SIDEWAYS_BARS, widths), "NumPy histogram in common bins + matplotlib barh(left=place - width / 2) (the "
                                       "gallery's \"Multiple histograms side by side\")", r="""
            edges <- seq(min(Petal.Length), max(Petal.Length), length.out = 11)
            counts <- table(Species, cut(Petal.Length, edges, right = FALSE, include.lowest = TRUE))
            biggest <- max(counts)
            list(`setosa widths` = sum(counts["setosa", ]) / biggest * 0.8,
                 `versicolor widths` = sum(counts["versicolor", ]) / biggest * 0.8,
                 `virginica widths` = sum(counts["virginica", ]) / biggest * 0.8, `widest bar` = 0.8,
                 `off centre` = 0)
        """, option="drawn_as="),
        _case(Case, "draw_violins", "iris: sepal width of each species, quartile lines inside the violins", "iris",
              _ours('chart = sdata.chart(data).draw_violins(x="Species", y="Sepal.Width", inside="quartile lines")',
                    _code(QUARTILE_LINES, quartiles), facts="the lines inside a violin"),
              _library("""
            fig, ax = plt.subplots()
            sns.violinplot(data, x="Species", y="Sepal.Width", inner="quart", cut=0, ax=ax)
        """, QUARTILE_LINES, quartiles), "seaborn violinplot(inner=\"quart\")", r="""
            out <- list()
            for (s in c("setosa", "versicolor", "virginica")) {
              q <- stats::quantile(Sepal.Width[Species == s], c(0.25, 0.5, 0.75), type = 7)
              out[[paste(s, "lower quartile")]] <- q[[1]]
              out[[paste(s, "median")]] <- q[[2]]
              out[[paste(s, "upper quartile")]] <- q[[3]]
            }
            out
        """, option="inside="),
    ]


def _dots_and_polar_cases(Case):
    """draw_dots with_oval=; draw_polar drawn_as= (lines with a legend, and bars)."""
    return [
        _case(Case, "draw_dots", "iris: sepal length and width, an oval holding about 95 % of each species",
              "iris", _ours('chart = sdata.chart(data).draw_dots(x="Sepal.Length", y="Sepal.Width", colour="Species", '
                            'with_oval=True)', _code(OVALS, OVAL_DICT), facts="the size of an oval"),
              _library("""
            import matplotlib.transforms as transforms
            from matplotlib.patches import Ellipse
            from scipy.stats import chi2
            fig, ax = plt.subplots()
            sns.scatterplot(data, x="Sepal.Length", y="Sepal.Width", hue="Species", ax=ax)
            n_std = np.sqrt(chi2.ppf(0.95, 2))
            for _, rows in data.groupby("Species", sort=False):
                x, y = rows["Sepal.Length"], rows["Sepal.Width"]
                cov = np.cov(x, y)
                pearson = cov[0, 1] / np.sqrt(cov[0, 0] * cov[1, 1])
                oval = Ellipse((0, 0), width=np.sqrt(1 + pearson) * 2, height=np.sqrt(1 - pearson) * 2,
                               facecolor="none")
                move = transforms.Affine2D().rotate_deg(45).scale(np.sqrt(cov[0, 0]) * n_std,
                                                                  np.sqrt(cov[1, 1]) * n_std)
                oval.set_transform(move.translate(x.mean(), y.mean()) + ax.transData)
                ax.add_patch(oval)
        """, OVALS, OVAL_DICT), "the matplotlib gallery's confidence_ellipse (Ellipse + Affine2D), n_std = "
                                  "sqrt(chi2.ppf(0.95, 2))", tolerance=1e-10, r="""
            out <- list()
            k <- stats::qchisq(0.95, 2)
            for (s in c("setosa", "versicolor", "virginica")) {
              x <- Sepal.Length[Species == s]
              y <- Sepal.Width[Species == s]
              v <- stats::cov(cbind(x, y))
              out[[paste(s, "centre x")]] <- mean(x)
              out[[paste(s, "centre y")]] <- mean(y)
              out[[paste(s, "shape xx")]] <- k * v[1, 1]
              out[[paste(s, "shape xy")]] <- k * v[1, 2]
              out[[paste(s, "shape yy")]] <- k * v[2, 2]
            }
            out
        """, r_tolerance=1e-10, option="with_oval=",
              note="The oval's shape A A^T equals chi2.ppf(0.95, 2) times the covariance matrix: the gallery's "
                   "turned and stretched circle."),
        _case(Case, "draw_polar", "Seatbelts: drivers killed in each month of 1983 and 1984, one line for each year "
              "round the clock of months", "Seatbelts", _ours("""
            table = sdata.table(data).keep_rows_where("year", is_above=1982)
            chart = table.start_chart().draw_polar(angle="month_of_year", distance="DriversKilled", colour="year",
                                                   full_turn=12, drawn_as="lines")
            lines = chart.get_numbers_drawn().keep_rows_where("kind", is_equal_to="line").as_list()
            legend = [row for row in chart.get_text_drawn().as_list() if row["part"].startswith("legend")]
            {"points": len(lines), "total distance": sum(row["y"] for row in lines), "legend words": len(legend)}
        """), _library("""
            fig, ax = plt.subplots(subplot_kw={"projection": "polar"})
            ax.set_theta_zero_location("N")
            ax.set_theta_direction(-1)
            recent = data[data["year"] > 1982]
            for year, rows in recent.groupby("year", sort=False):
                ax.plot(rows["month_of_year"] / 12 * 2 * np.pi, rows["DriversKilled"], label=str(year))
            ax.legend(title="year")
        """, "points = sum(len(ys) for xs, ys in f['lines'])", """
            {"points": points, "total distance": sum(float(np.sum(ys)) for xs, ys in f["lines"]),
             "legend words": len(f["legend"])}
        """), "matplotlib plot(theta, r) on polar axes, one line per group, with a legend", r="""
            list(points = sum(year > 1982), `total distance` = sum(DriversKilled[year > 1982]),
                 `legend words` = 1 + length(unique(year[year > 1982])))
        """, option="drawn_as="),
        _case(Case, "draw_polar", "Seatbelts: drivers killed in each month of 1984 as bars round the clock of "
              "months", "Seatbelts", _ours("""
            table = sdata.table(data).keep_rows_where("year", is_equal_to=1984)
            chart = table.start_chart().draw_polar(angle="month_of_year", distance="DriversKilled", full_turn=12,
                                                   drawn_as="bars")
            bars = chart.get_numbers_drawn().keep_rows_where("kind", is_equal_to="bar").as_list()
            {"bars": len(bars), "total distance": sum(row["y"] for row in bars)}
        """), _library("""
            fig, ax = plt.subplots(subplot_kw={"projection": "polar"})
            ax.set_theta_zero_location("N")
            ax.set_theta_direction(-1)
            year = data[data["year"] == 1984]
            ax.bar(year["month_of_year"] / 12 * 2 * np.pi, year["DriversKilled"], width=0.8 * 2 * np.pi / 12)
        """, """
            {"bars": len(f["bars"]), "total distance": sum(b[3] for b in f["bars"])}
        """), "matplotlib bar(theta, r, width=0.8 of the gap between two months) on polar axes", r="""
            list(bars = sum(year == 1984), `total distance` = sum(DriversKilled[year == 1984]))
        """, option="drawn_as="),
    ]


def _pie_cases(Case):
    """draw_pie: break_down= with by=, with_lines_to_names=, grouped_by=."""
    names = """
        {f"{g} gears {what}": value for g in ("3", "4", "5") for what, value in
         (("name x", notes[g].xyann[0]), ("name y", notes[g].xyann[1]), ("line to y", notes[g].xy[1]))}
    """
    rings = """
        {"slices": len(shares), "4 cylinders": shares[0], "6 cylinders": shares[1], "8 cylinders": shares[2],
         "first outer slice": shares[3]}
    """
    return [
        _case(Case, "draw_pie", "mtcars: cars by cylinders, the 4-cylinder slice broken down by gears", "mtcars",
              _ours("""
            chart = sdata.chart(data).draw_pie(labels="cyl", break_down=4, by="gear")
            bars = chart.get_numbers_drawn().keep_rows_where("kind", is_equal_to="bar").as_list()
            {f"{row['series']} gears share": row["y"] / 2 for row in bars}
        """), _library("""
            fig, ax = plt.subplots()
            sizes = data["cyl"].value_counts(sort=False)
            k, share = list(sizes.index).index(4), (sizes / sizes.sum()).to_numpy()
            ax.pie(sizes, counterclock=False, startangle=(share[:k].sum() + share[k] / 2) * 360,
                   explode=[0.1 * (i == k) for i in range(len(sizes))])
            parts = data[data["cyl"] == 4]["gear"].value_counts(sort=False).sort_index() / sizes[4]
            for gear, part in parts.items():
                ax.bar(1.75, 2 * part, 0.3, label=str(gear))
        """, "pieces = {c.get_label(): c.patches[0].get_height() for c in ax.containers}", """
            {f"{gear} gears share": height / 2 for gear, height in pieces.items()}
        """), "matplotlib pie(startangle=, explode=) + bar, the gallery's \"Bar of pie\"", r="""
            t <- table(gear[cyl == 4]) / sum(cyl == 4)
            list(`3 gears share` = t[["3"]], `4 gears share` = t[["4"]], `5 gears share` = t[["5"]])
        """, option="break_down=, by="),
        _case(Case, "draw_pie", "mtcars: cars by gears, the names outside with leader lines", "mtcars",
              _ours('chart = sdata.chart(data).draw_pie(labels="gear", with_lines_to_names=True)', _code(
                  'notes = {t.get_text(): t for t in ax.texts if hasattr(t, "xyann")}', names),
                  facts="where a leader line goes"),
              _library("""
            fig, ax = plt.subplots()
            sizes = data["gear"].value_counts(sort=False)
            wedges, *_ = ax.pie(sizes, startangle=90, counterclock=False)
            for wedge, name in zip(wedges, sizes.index):
                middle = (wedge.theta2 - wedge.theta1) / 2 + wedge.theta1
                x, y = np.cos(np.radians(middle)), np.sin(np.radians(middle))
                ax.annotate(str(name), xy=(x, y), xytext=(1.35 * np.sign(x), 1.4 * y),
                            arrowprops=dict(arrowstyle="-", connectionstyle=f"angle,angleA=0,angleB={middle}"))
        """, 'notes = {t.get_text(): t for t in ax.texts if hasattr(t, "xyann")}', names),
              "matplotlib pie + annotate(xytext=(1.35 side, 1.4 y)), the gallery's \"Labeling pie charts\"", r="""
            n <- table(factor(gear, levels = unique(gear)))
            share <- as.numeric(n) / sum(n)
            middle <- 90 - 360 * (cumsum(share) - share / 2)
            out <- list()
            for (i in seq_along(share)) {
              g <- names(n)[i]
              y <- sin(middle[i] * pi / 180)
              out[[paste(g, "gears name x")]] <- 1.35 * sign(cos(middle[i] * pi / 180))
              out[[paste(g, "gears name y")]] <- 1.4 * y
              out[[paste(g, "gears line to y")]] <- y
            }
            out
        """, option="with_lines_to_names="),
        _case(Case, "draw_pie", "mtcars: cars by gears inside rings of cylinders (a nested pie)", "mtcars",
              _ours("""
            chart = sdata.chart(data).draw_pie(labels="gear", grouped_by="cyl")
            slices = chart.get_numbers_drawn().keep_rows_where("kind", is_equal_to="slice").as_list()
            shares = [row["value"] for row in slices]
        """, rings), _library("""
            fig, ax = plt.subplots()
            inner = data["cyl"].value_counts().sort_index()
            outer = pd.concat([data[data["cyl"] == c]["gear"].value_counts(sort=False) for c in inner.index])
            ax.pie(inner, radius=0.7, startangle=90, counterclock=False)
            ax.pie(outer, radius=1, startangle=90, counterclock=False, wedgeprops=dict(width=0.3))
        """, "shares = [(w.theta2 - w.theta1) / 360 for w in ax.patches]", rings),
              "two matplotlib pies (radius 0.7, and radius 1 with wedgeprops width=0.3), the gallery's \"Nested pie "
              "charts\"", r="""
            n <- table(cyl) / length(cyl)
            first <- gear[cyl == 4]
            list(`4 cylinders` = n[["4"]], `6 cylinders` = n[["6"]], `8 cylinders` = n[["8"]],
                 `first outer slice` = sum(first == first[1]) / length(cyl))
        """, option="grouped_by="),
    ]


def _pattern_cases(Case):
    """pattern_colour= on draw_bars, draw_area, draw_histogram, draw_pie and draw_contour."""
    def one(word, title, dataset, call, library, r=""):
        return _case(Case, word, title, dataset,
                     _ours(f"chart = sdata.chart(data).{call}", _code(PATTERNS, PATTERN_DICT),
                           facts="the colour of a pattern"),
                     _library(library, PATTERNS, PATTERN_DICT), "matplotlib hatch= with hatchcolor=\"white\"",
                     tolerance=0.0, r=r, r_tolerance=0.0, option="pattern_colour=")

    return [
        one("draw_bars", "warpbreaks: average breaks by tension for each wool, white patterns", "warpbreaks",
            'draw_bars(x="tension", y="breaks", colour="wool", hatched=True, pattern_colour="white")', """
            fig, ax = plt.subplots()
            sns.barplot(data, x="tension", y="breaks", hue="wool", errorbar=None, ax=ax)
            for c, pattern in zip(ax.containers, ("//", "xx")):
                for bar in c.patches:
                    bar.set(hatch=pattern, hatchcolor="white")
        """, r="list(patterned = length(unique(tension)) * length(unique(wool)), "
               "white = length(unique(tension)) * length(unique(wool)))"),
        one("draw_area", "Seatbelts: front-seat casualties, averaged for each month of the year, white patterns",
            "Seatbelts", 'draw_area(x="month_of_year", y="front", hatched=True, pattern_colour="white")', """
            fig, ax = plt.subplots()
            means = data.groupby("month_of_year")["front"].mean()
            ax.fill_between(means.index, means, 0, hatch="//", hatchcolor="white")
        """, r="list(patterned = 1, white = 1)"),
        one("draw_histogram", "Seatbelts: drivers killed each month, white patterns", "Seatbelts",
            'draw_histogram(x="DriversKilled", hatched=True, pattern_colour="white")', """
            fig, ax = plt.subplots()
            sns.histplot(data, x="DriversKilled", bins=10, ax=ax)
            for bar in ax.patches:
                bar.set(hatch="//", hatchcolor="white")
        """, r="list(patterned = 10, white = 10)"),
        one("draw_pie", "mtcars: cars by cylinders, white patterns", "mtcars",
            'draw_pie(labels="cyl", hatched=True, pattern_colour="white")', """
            fig, ax = plt.subplots()
            wedges, *_ = ax.pie(data["cyl"].value_counts(sort=False))
            for wedge, pattern in zip(wedges, ("//", "xx", "..")):
                wedge.set(hatch=pattern, hatchcolor="white")
        """, r="list(patterned = length(unique(cyl)), white = length(unique(cyl)))"),
        one("draw_contour", "mtcars: fuel use over weight and horsepower, white patterns", "mtcars",
            'draw_contour(x="wt", y="hp", z="mpg", hatched=True, pattern_colour="white")', """
            from scipy.interpolate import griddata
            fig, ax = plt.subplots()
            gx, gy = np.meshgrid(np.linspace(data["wt"].min(), data["wt"].max(), 100),
                                 np.linspace(data["hp"].min(), data["hp"].max(), 100))
            gz = griddata((data["wt"], data["hp"]), data["mpg"], (gx, gy), method="linear")
            bands = ax.contourf(gx, gy, np.ma.masked_invalid(gz), levels=10, hatches=["//", "xx"])
            bands.set_hatchcolor("white")
        """),
    ]


def cases(Case):
    return (_boxes_cases(Case) + _histogram_cases(Case) + _violin_cases(Case) + _dots_and_polar_cases(Case)
            + _pie_cases(Case) + _pattern_cases(Case))
