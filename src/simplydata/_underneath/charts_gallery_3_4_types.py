"""matplotlib gallery, batches 3 and 4 (names approved by Manish on 2026-11-29): the options of the chart types:
box plot details and boxes from summary numbers, the back-to-back and the weighted histogram, violins made of bars
and what is drawn inside a violin, the confidence ellipse, polar lines and bars, the bar of pie, names with leader
lines, the nested pie and the colour of hatch patterns. As in charts.py, the chart's data are compared, not its
pixels; where what an option changes is only seen in pixels (the colour of a pattern) or in a shape chart_facts does
not read in the chart's numbers (an ellipse), the entry says so and compares nothing (compare="none"), and the tests
and the reliability cases compare it."""

from . import Entry
from .charts import LOOK, LOOK_BUT_COLOURS

_MARKS = '''
            import numpy as np, pandas as pd, matplotlib.pyplot as plt, seaborn as sns
            df = pd.read_csv("marks.csv")
            fig, ax = plt.subplots()
'''
_FRUIT = '''
            import numpy as np, pandas as pd, matplotlib.pyplot as plt
            df = pd.read_csv("fruit.csv")
            fig, ax = plt.subplots()
'''


def _boxes(option, call, library, check, choice, also=""):
    return Entry(word="draw_boxes", option=option, data="marks",
                 ours=f'''
            chart = sdata.chart(sdata.get_example("marks"))
            chart.{call}
''', code={"seaborn": _MARKS + f"            # {call}\n" + library},
                 compare="chart", check=check, choices=(choice,), also=also + LOOK_BUT_COLOURS)


def _pattern(word, call, data, note):
    return Entry(word=word, option="pattern_colour=", data=data, ours=f'''
            chart = sdata.chart(sdata.get_example("{data}"))
            chart.{call}
''', compare="none", note=note + " The patterns are pixels, which chart_facts does not compare; "
                      "tests/test_mpl_gallery_batch_4_charts.py checks the colour of every pattern, and the "
                      "reliability study compares it with matplotlib's on real data.")


_HATCH = ("Each pattern drawn by hatched=True gets the colour asked, with matplotlib's hatchcolor "
          "(Patch.set_hatchcolor, matplotlib 3.10 and later), the legend's boxes too; without pattern_colour= simplydata draws each pattern "
          "in black or white, whichever shows on its fill.")

ENTRIES = [
    # ------------------------------------------------------------------ draw_boxes
    _boxes("notched=", 'draw_boxes(x="class", y="marks", notched=True)', '''
            sns.boxplot(df, x="class", y="marks", notch=True,                # (1)
                        color="#0072B2", saturation=1, ax=ax)
''', ("shapes", "lines", "ticks"),
           "a notch round each median, as matplotlib's boxplot(notch=True): the median plus and minus 1.57 times "
           "the box height over the square root of the number of values (McGill, Tukey and Larsen 1978), about a "
           "95 % interval."),
    _boxes("with_average_mark=", 'draw_boxes(x="class", y="marks", with_average_mark=True)', '''
            sns.boxplot(df, x="class", y="marks", showmeans=True,            # (1)
                        color="#0072B2", saturation=1, ax=ax)
''', ("shapes", "lines"),
           "the average of each box marked with matplotlib's own mark for it (showmeans=True: a triangle)."),
    _boxes("whiskers_reach=", 'draw_boxes(x="class", y="marks", whiskers_reach=[5, 95])', '''
            sns.boxplot(df, x="class", y="marks", whis=[5, 95],              # (1)
                        color="#0072B2", saturation=1, ax=ax)
''', ("shapes", "lines"),
           "a number is matplotlib's whis= in box heights (1.5, the normal); two numbers are percents (NumPy's "
           "percentile, linear); \"all values\" is whis=(0, 100). Each whisker ends at the furthest value inside "
           "that reach, as matplotlib's boxplot_stats does."),
    Entry(
        word="draw_boxes",
        option="median=, middle_half=, whisker_ends=",
        ours='''
            summary = sdata.table({"site": ["north", "south", "west"], "med": [5.0, 3.0, 4.0], "q1": [4.0, 2.0, 3.0],
                                   "q3": [7.0, 4.5, 6.0], "low": [1.0, 0.5, 2.0], "high": [9.0, 6.0, 8.0]})
            chart = summary.start_chart()
            chart.draw_boxes(x="site", median="med", middle_half=["q1", "q3"], whisker_ends=["low", "high"])
        ''',
        code={"matplotlib": '''
            import matplotlib.pyplot as plt
            sites, med = ["north", "south", "west"], [5.0, 3.0, 4.0]
            q1, q3, low, high = [4.0, 2.0, 3.0], [7.0, 4.5, 6.0], [1.0, 0.5, 2.0], [9.0, 6.0, 8.0]
            fig, ax = plt.subplots()
            # draw_boxes(x="site", median="med", middle_half=["q1", "q3"], whisker_ends=["low", "high"])
            stats = [dict(label=s, med=m, q1=a, q3=b, whislo=lo, whishi=hi, fliers=[])
                     for s, m, a, b, lo, hi in zip(sites, med, q1, q3, low, high)]
            ax.bxp(stats, positions=[0, 1, 2], widths=0.8,                   # (1)
                   patch_artist=True, showfliers=False)
        '''},
        compare="chart",
        check=("shapes", "lines", "ticks"),
        choices=("one box per row, at the places 0, 1, 2 ... of the groups of x, 0.8 wide, as seaborn puts boxes "
                 "(numbers in number order, words in the order they appear); no lone dots, since only the five "
                 "numbers are known.",),
        also="simplydata stops with a plain sentence when the five numbers of a row are not in order, or a group has "
             "two rows. " + LOOK,
    ),
    # ------------------------------------------------------------------ draw_histogram
    Entry(
        word="draw_histogram",
        option="back_to_back=",
        data="school",
        ours='''
            chart = sdata.chart(sdata.get_example("school"))
            chart.draw_histogram(x="marks", colour="breakfast", back_to_back=True)
        ''',
        code={"matplotlib": '''
            import numpy as np, pandas as pd, matplotlib.pyplot as plt
            df = pd.read_csv("school.csv").dropna(subset=["marks"])
            fig, ax = plt.subplots()
            # draw_histogram(x="marks", colour="breakfast", back_to_back=True)
            edges = np.histogram_bin_edges(df["marks"], bins=10)             # (1)
            for sign, group in zip((1, -1), df["breakfast"].unique()):        # (2)
                counts, _ = np.histogram(df.loc[df["breakfast"] == group, "marks"], bins=edges)
                ax.bar(edges[:-1], sign * counts, width=np.diff(edges), align="edge", label=group)
            ax.legend(title="breakfast")
        '''},
        compare="chart",
        check=("bars", "legend"),
        choices=("both groups in the same 10 bins over the range of all the values (as seaborn's common bins).",
                 "the first group upwards and the second downwards; the first is the one listed first (numbers "
                 "from small to big, words in the order they appear); the y axis shows the counts without a minus "
                 "sign."),
        also="simplydata draws a line at 0 and stops with a plain sentence when colour= has not exactly two "
             "groups. " + LOOK,
    ),
    Entry(
        word="draw_histogram",
        option="weights=",
        data="fruit",
        ours='''
            chart = sdata.chart(sdata.get_example("fruit"))
            chart.draw_histogram(x="price", weights="count")
        ''',
        code={"seaborn": '''
            import pandas as pd, matplotlib.pyplot as plt, seaborn as sns
            df = pd.read_csv("fruit.csv")
            fig, ax = plt.subplots()
            # draw_histogram(x="price", weights="count")
            sns.histplot(df, x="price", weights="count", bins=10, ax=ax)     # (1)
        '''},
        compare="chart",
        check=("bars",),
        choices=("each row counts as many times as its weight (seaborn histplot weights=), in simplydata's 10 bins.",),
        also="simplydata stops with a plain sentence for weights below 0. " + LOOK,
    ),
    # ------------------------------------------------------------------ draw_violins
    Entry(
        word="draw_violins",
        option="drawn_as=",
        data="marks",
        ours='''
            chart = sdata.chart(sdata.get_example("marks"))
            chart.draw_violins(x="class", y="marks", drawn_as="bars")
        ''',
        code={"matplotlib": _FRUIT.replace("fruit.csv", "marks.csv") + '''
            # draw_violins(x="class", y="marks", drawn_as="bars")
            edges = np.histogram_bin_edges(df["marks"], bins=10)             # (1)
            groups = list(df["class"].unique())
            counts = [np.histogram(df.loc[df["class"] == g, "marks"], bins=edges)[0] for g in groups]
            biggest = max(c.max() for c in counts)
            for place, c in enumerate(counts):
                width = c / biggest * 0.8                                    # (2)
                ax.barh(edges[:-1] + np.diff(edges) / 2, width, height=np.diff(edges), left=place - width / 2)
            ax.set_xticks(range(len(groups)), labels=groups)
        '''},
        compare="chart",
        check=("bars", "ticks"),
        choices=("10 bins over the range of all the values, the same for every group.",
                 "one scale for every group: the widest bar of all is 0.8 of the room for a group, so the counts of "
                 "the groups compare; the gallery spaces the groups by their counts instead."),
        also="The groups sit at 0, 1, 2 ..., where draw_violins and draw_boxes put them, so the two can be drawn "
             "on one chart. " + LOOK,
    ),
    Entry(
        word="draw_violins",
        option="inside=",
        data="marks",
        ours='''
            chart = sdata.chart(sdata.get_example("marks"))
            chart.draw_violins(x="class", y="marks", inside="quartile lines")
        ''',
        code={"seaborn": _MARKS + '''
            # draw_violins(x="class", y="marks", inside="quartile lines")
            sns.violinplot(df, x="class", y="marks", inner="quart",          # (1)
                           cut=0, color="#0072B2", saturation=1, ax=ax)
        '''},
        compare="chart",
        check=("shapes", "lines"),
        choices=('"quartile lines" is seaborn\'s inner="quart" (lines at the median and the two quartiles), "dots" '
                 'inner="point" (each value), "box" inner="box" (the normal) and None nothing.',),
        also=LOOK_BUT_COLOURS,
    ),
    # ------------------------------------------------------------------ draw_dots
    Entry(
        word="draw_dots",
        option="with_oval=",
        ours='''
            chart = sdata.chart(sdata.get_example("marks"))
            chart.draw_dots(x="hours", y="marks", colour="class", with_oval=True)
        ''',
        compare="none",
        note="For each colour group, the matplotlib gallery's confidence_ellipse (\"Plot a confidence ellipse of a "
             "two-dimensional dataset\"): a circle of radii sqrt(1 + r) and sqrt(1 - r), r Pearson's correlation from "
             "np.cov, turned 45 degrees and stretched by n standard deviations of x and of y, with n = "
             "sqrt(chi2.ppf(0.95, 2)) = 2.45 for with_oval=True, so it holds about 95 % of the dots if they are "
             "normal (with_oval=0.68: about 68 %). matplotlib's Affine2D turns that Ellipse into its outline in the "
             "chart's numbers, drawn as a PathPatch, so chart.get_numbers_drawn() reads it where it is; the gallery's "
             "Ellipse keeps its size in a transform chart_facts does not read, so the tests and the reliability study "
             "compare the outline, centre and shape with the gallery's.",
    ),
    # ------------------------------------------------------------------ draw_polar
    Entry(
        word="draw_polar",
        option="drawn_as=",
        data="weather",
        ours='''
            chart = sdata.chart(sdata.get_example("weather"))
            chart.draw_polar(angle="wind_direction", distance="wind_speed", colour="city", drawn_as="lines")
        ''',
        code={"matplotlib": '''
            import numpy as np, pandas as pd, matplotlib.pyplot as plt
            df = pd.read_csv("weather.csv")
            fig, ax = plt.subplots(subplot_kw={"projection": "polar"})
            # draw_polar(angle="wind_direction", distance="wind_speed", colour="city", drawn_as="lines")
            ax.set_theta_zero_location("N")                                  # (1)
            ax.set_theta_direction(-1)
            for city, rows in df.groupby("city", sort=False):
                ax.plot(np.deg2rad(rows["wind_direction"]), rows["wind_speed"], label=city)  # (2)
            ax.legend(title="city")
        '''},
        compare="chart",
        check=("lines", "legend", "polar_start"),
        choices=("an angle column named like a direction makes the chart a compass: 0 at the top, going round "
                 "clockwise.",
                 "one line per group, joined in the order of the rows (matplotlib's plot(theta, r)), with a legend; "
                 "drawn_as=\"bars\" draws one bar per row, 0.8 of the smallest gap between two angles wide."),
        also=LOOK,
    ),
    # ------------------------------------------------------------------ draw_pie
    Entry(
        word="draw_pie",
        option="break_down=, by=",
        data="fruit",
        ours='''
            chart = sdata.chart(sdata.get_example("fruit"))
            chart.draw_pie(labels="fruit", values="count", break_down="apple", by="shop")
        ''',
        code={"matplotlib": _FRUIT + '''
            # draw_pie(labels="fruit", values="count", break_down="apple", by="shop")
            sizes = df.groupby("fruit", sort=False)["count"].sum()
            k, share = list(sizes.index).index("apple"), (sizes / sizes.sum()).to_numpy()
            w = ax.pie(sizes, labels=sizes.index, autopct="%1.0f%%", counterclock=False,
                       startangle=(share[:k].sum() + share[k] / 2) * 360,              # (1)
                       explode=[0.1 * (i == k) for i in range(len(sizes))])[0][k]
            parts = df[df["fruit"] == "apple"].groupby("shop", sort=False)["count"].sum() / sizes["apple"]
            ax.bar(1.75, 2 * parts, 0.3, bottom=1 - 2 * parts.cumsum())                # (2)
            for t, corner in ((w.theta2, 1), (w.theta1, -1)):                          # (3)
                ax.plot([w.center[0] + np.cos(np.radians(t)), 1.6], [w.center[1] + np.sin(np.radians(t)), corner])
        '''},
        compare="chart",
        check=("bars", "lines", "shapes"),
        choices=("the slice turned so that its middle faces the bar (0 degrees), standing out by 0.1 of the radius; "
                 "the other slices keep their order and colours.",
                 "the bar is the slice: 2 high (the pie's diameter), one piece for each group of by=, as shares of "
                 "the slice, the first group at the top, in shades of the slice's colour.",
                 "two lines join the slice's edges to the top and the bottom of the bar (on the pie's own chart; "
                 "the gallery draws the bar on a second chart and joins them with ConnectionPatch)."),
        also="simplydata writes each share on its piece and names the groups in a legend. " + LOOK,
    ),
    Entry(
        word="draw_pie",
        option="with_lines_to_names=",
        data="fruit",
        ours='''
            chart = sdata.chart(sdata.get_example("fruit"))
            chart.draw_pie(labels="fruit", values="count", with_lines_to_names=True)
        ''',
        code={"matplotlib": _FRUIT + '''
            # draw_pie(labels="fruit", values="count", with_lines_to_names=True)
            sizes = df.groupby("fruit", sort=False)["count"].sum()
            wedges, *_ = ax.pie(sizes, autopct="%1.0f%%", startangle=90, counterclock=False)
            for wedge, name in zip(wedges, sizes.index):
                middle = (wedge.theta2 - wedge.theta1) / 2 + wedge.theta1
                x, y = np.cos(np.radians(middle)), np.sin(np.radians(middle))
                side = 1 if x >= 0 else -1
                ax.annotate(name, xy=(x, y), xytext=(1.35 * side, 1.4 * y), va="center",   # (1)
                            ha="left" if side == 1 else "right", arrowprops=dict(
                                arrowstyle="-", connectionstyle=f"angle,angleA=0,angleB={middle}"))
        '''},
        compare="chart",
        check=("shapes", "texts", "text_places"),
        choices=("each name 1.35 to the side and 1.4 times as high as its slice's middle, with a leader line to "
                 "the middle of the slice's edge, as the gallery's \"Labeling pie charts\" (without its boxes).",),
        also="The shares stay written on the slices. " + LOOK,
    ),
    Entry(
        word="draw_pie",
        option="grouped_by=",
        data="fruit",
        ours='''
            chart = sdata.chart(sdata.get_example("fruit"))
            chart.draw_pie(labels="fruit", values="count", grouped_by="shop")
        ''',
        code={"matplotlib": _FRUIT + '''
            # draw_pie(labels="fruit", values="count", grouped_by="shop")
            inner = df.groupby("shop", sort=False)["count"].sum()
            outer = pd.concat([df[df["shop"] == s].groupby("fruit", sort=False)["count"].sum() for s in inner.index])
            ring = dict(startangle=90, counterclock=False)
            ax.pie(inner, radius=0.7, labels=inner.index, labeldistance=0.5, **ring)    # (1)
            ax.pie(outer, radius=1, labels=outer.index, autopct="%1.0f%%",               # (2)
                   pctdistance=0.85, wedgeprops=dict(width=0.3), **ring)
        '''},
        compare="chart",
        check=("shapes", "texts"),
        choices=("the inside ring (radius 0.7) holds the totals of the larger groups, named in its middle; with "
                 "hole= it becomes a ring too.",
                 "the outside ring, 0.3 wide, holds each label beside its group, in lighter shades of the group's "
                 "colour, with its share of the whole."),
        also=LOOK,
    ),
    # ------------------------------------------------------------------ pattern_colour=
    _pattern("draw_bars", 'draw_bars(x="class", y="marks", colour="subject", hatched=True, pattern_colour="white")',
             "marks", _HATCH),
    _pattern("draw_area", 'draw_area(x="year", y="population", colour="country", hatched=True, '
             'pattern_colour="white")', "growth", _HATCH),
    _pattern("draw_histogram", 'draw_histogram(x="marks", hatched=True, pattern_colour="white")', "marks", _HATCH),
    _pattern("draw_pie", 'draw_pie(labels="fruit", values="count", hatched=True, pattern_colour="white")', "fruit",
             _HATCH),
    _pattern("draw_contour", 'draw_contour(x="east", y="north", z="height", hatched=True, pattern_colour="white")',
             "island", "The bands of contourf(..., hatches=[...]) get the colour asked (ContourSet.set_hatchcolor); "
             "without pattern_colour= matplotlib draws them in black."),
]
