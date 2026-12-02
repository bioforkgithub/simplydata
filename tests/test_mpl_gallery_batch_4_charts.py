"""matplotlib gallery, batches 3 and 4: the chart-type options (names approved by Manish 2026-11-29;
design_evidence_private/mpl_batches_3_4_names_2026-11-29.md, families H, L, M and Q1): box plot details and boxes
from summary numbers, the back-to-back and weighted histogram, violins made of bars and what is inside a violin, the
confidence ellipse, polar lines and bars, the bar of pie, pie names with leader lines, the nested pie and the colour
of hatch patterns.

Each test draws one job of a gallery example with simplydata words and checks the drawn matplotlib objects (data,
not pixels) against what matplotlib or seaborn itself gives for the same job, plus the plain refusals. Every test of
a new option fails on the code before these batches (68d935e): the option did not exist (TypeError from the
option check).
"""

from __future__ import annotations

import math

import matplotlib.transforms as transforms
import numpy as np
import pandas as pd
import pytest
import seaborn as sns
from matplotlib.colors import to_hex, to_rgba
from matplotlib.container import BarContainer
from matplotlib.figure import Figure
from matplotlib.patches import Ellipse, Rectangle, Wedge
from scipy.stats import chi2

import simplydata as sdata
from simplydata import SimplydataError
from simplydata._underneath.check import chart_facts


def draw(chart):
    """Draw a chart's panel steps and return the drawing context (ax, store, last)."""
    fig = Figure()
    ax = fig.add_subplot(projection=chart._settings["projection"])
    return chart._draw_panel(fig, ax)


def library_ax(projection=None):
    return Figure().add_subplot(projection=projection)


def same_list(a, b):
    """Two lists of (n, array) facts are the same (numbers to 1e-9)."""
    assert len(a) == len(b)
    for x, y in zip(a, b):
        assert len(x) == len(y)
        for p, q in zip(x, y):
            p, q = np.asarray(p, dtype=float), np.asarray(q, dtype=float)
            assert p.shape == q.shape
            assert np.allclose(p, q, equal_nan=True)


@pytest.fixture
def marks():
    return sdata.get_example("marks").as_pandas()


@pytest.fixture
def numbered():
    """Groups named by numbers that appear out of order (seaborn sorts them): 3 first, then 1, then 2."""
    rng = np.random.default_rng(4)
    x = rng.normal(size=90)
    return pd.DataFrame({"group": np.repeat([3, 1, 2], 30), "x": x, "y": 0.6 * x + rng.normal(size=90),
                         "weight": rng.integers(0, 4, size=90), "pair": np.tile([20, 10], 45)})


# ====================================================================== H1: box plot details
def test_notched_boxes_with_average_mark_and_whiskers_at_percents(marks):
    """Artist customization in box plots: seaborn boxplot(notch=True, showmeans=True, whis=[5, 95])."""
    chart = sdata.chart(marks).draw_boxes(x="class", y="marks", notched=True, with_average_mark=True,
                                          whiskers_reach=[5, 95])
    ours = chart_facts(draw(chart).ax)
    ax = library_ax()
    sns.boxplot(data=marks, x="class", y="marks", notch=True, showmeans=True, whis=[5, 95], ax=ax, saturation=1)
    theirs = chart_facts(ax)
    same_list(ours["shapes"], theirs["shapes"])  # the notched boxes
    same_list(ours["lines"], theirs["lines"])  # whiskers, caps, medians and the average marks
    means = [line for line in draw(chart).ax.get_lines() if line.get_marker() not in ("None", "", None)]
    found = sorted(float(m.get_ydata()[0]) for m in means if len(m.get_ydata()) == 1)
    assert found == pytest.approx(sorted(marks.groupby("class")["marks"].mean()))


def test_whiskers_reach_numbers_and_all_values(marks):
    for reach, whis in ((3, 3.0), ("all values", (0, 100))):
        ours = chart_facts(draw(sdata.chart(marks).draw_boxes(x="class", y="marks", whiskers_reach=reach)).ax)
        ax = library_ax()
        sns.boxplot(data=marks, x="class", y="marks", whis=whis, ax=ax, saturation=1)
        same_list(ours["lines"], chart_facts(ax)["lines"])
    ctx = draw(sdata.chart(marks).draw_boxes(x="class", y="marks", whiskers_reach="all values"))
    ends = sorted({round(float(v), 9) for line in ctx.ax.get_lines() for v in line.get_ydata()})
    assert ends[0] == marks["marks"].min() and ends[-1] == marks["marks"].max()


@pytest.mark.parametrize("reach", ["far", [95, 5], [0, 120], True, 0, [5]])
def test_whiskers_reach_refuses_what_it_cannot_read(marks, reach):
    with pytest.raises(SimplydataError, match="says how far the whiskers reach"):
        sdata.chart(marks).draw_boxes(x="class", y="marks", whiskers_reach=reach)


def test_box_switches_are_true_or_false(marks):
    with pytest.raises(SimplydataError, match="notched= in .draw_boxes.. should be True or False"):
        sdata.chart(marks).draw_boxes(x="class", y="marks", notched="yes")
    with pytest.raises(SimplydataError, match="with_average_mark= in .draw_boxes.. should be True or False"):
        sdata.chart(marks).draw_boxes(x="class", y="marks", with_average_mark=1)


# ====================================================================== H6: boxes from summary numbers
@pytest.fixture
def summary():
    return pd.DataFrame({"site": [30, 10, 20], "med": [5.0, 3.0, 4.0], "q1": [4.0, 2.0, 3.0],
                         "q3": [7.0, 4.5, 6.0], "low": [1.0, 0.5, 2.0], "high": [9.0, 6.0, 8.0]})


def test_boxes_from_summary_numbers_are_matplotlib_bxp(summary):
    """Separate calculation and plotting of boxplots: Axes.bxp with the numbers, at 0, 1, 2 in seaborn's order."""
    chart = sdata.chart(summary).draw_boxes(x="site", median="med", middle_half=["q1", "q3"],
                                            whisker_ends=["low", "high"])
    ctx = draw(chart)
    ours = chart_facts(ctx.ax)
    order = summary.sort_values("site")  # numbers are put in number order, as seaborn's boxes
    stats = [{"med": r.med, "q1": r.q1, "q3": r.q3, "whislo": r.low, "whishi": r.high, "fliers": [],
              "label": str(r.site)} for r in order.itertuples()]
    ax = library_ax()
    ax.bxp(stats, positions=[0, 1, 2], widths=0.8, patch_artist=True, showfliers=False)
    theirs = chart_facts(ax)
    same_list(ours["shapes"], theirs["shapes"])
    same_list(ours["lines"], theirs["lines"])
    assert ours["ticks"][0] == ["10", "20", "30"]


def test_boxes_from_summary_numbers_refuse_what_cannot_work(summary, marks):
    chart = sdata.chart(summary)
    with pytest.raises(SimplydataError, match="together"):
        chart.draw_boxes(x="site", median="med", middle_half=["q1", "q3"])
    with pytest.raises(SimplydataError, match="no y="):
        chart.draw_boxes(x="site", y="med", median="med", middle_half=["q1", "q3"], whisker_ends=["low", "high"])
    with pytest.raises(SimplydataError, match="notched="):
        chart.draw_boxes(x="site", median="med", middle_half=["q1", "q3"], whisker_ends=["low", "high"],
                         notched=True)
    with pytest.raises(SimplydataError, match="two column names"):
        chart.draw_boxes(x="site", median="med", middle_half="q1", whisker_ends=["low", "high"])
    bad = summary.assign(q1=[8.0, 2.0, 3.0])
    with pytest.raises(SimplydataError, match="in order"):
        sdata.chart(bad).draw_boxes(x="site", median="med", middle_half=["q1", "q3"], whisker_ends=["low", "high"])
    twice = pd.concat([summary, summary.iloc[:1]])
    with pytest.raises(SimplydataError, match="more than one row"):
        sdata.chart(twice).draw_boxes(x="site", median="med", middle_half=["q1", "q3"], whisker_ends=["low", "high"])
    with pytest.raises(SimplydataError, match="colour="):
        sdata.chart(summary.assign(kind=["a", "b", "a"])).draw_boxes(
            x="site", median="med", middle_half=["q1", "q3"], whisker_ends=["low", "high"], colour="kind")


# ====================================================================== H2, H3: histograms
def test_back_to_back_histogram_is_the_bihistogram(numbered):
    """Bihistogram: the two groups in the same bins, the first upwards and the second downwards."""
    chart = sdata.chart(numbered).draw_histogram(x="x", colour="pair", back_to_back=True)
    ctx = draw(chart)
    edges = np.histogram_bin_edges(numbered["x"], bins=10)
    up, _ = np.histogram(numbered.loc[numbered["pair"] == 10, "x"], bins=edges)  # 10 comes first: number order
    down, _ = np.histogram(numbered.loc[numbered["pair"] == 20, "x"], bins=edges)
    ax = library_ax()
    ax.bar(edges[:-1], up, width=np.diff(edges), align="edge")
    ax.bar(edges[:-1], -down, width=np.diff(edges), align="edge")
    assert np.allclose(chart_facts(ctx.ax)["bars"], chart_facts(ax)["bars"])
    assert [t.get_text() for t in ctx.ax.get_legend().get_texts()] == ["10", "20"]
    containers = [c for c in ctx.ax.containers if isinstance(c, BarContainer)]
    colours = sdata.chart(numbered).draw_histogram(x="x", colour="pair")  # the same colours as the normal histogram
    normal = draw(colours).ax
    assert [to_hex(c.patches[0].get_facecolor()) for c in containers] == \
        [to_hex(h.get_facecolor()) for h in normal.get_legend().legend_handles]
    assert ctx.ax.yaxis.get_major_formatter()(-5, 0) == "5"  # no minus sign below the line


def test_back_to_back_percent_with_weights(numbered):
    ctx = draw(sdata.chart(numbered).draw_histogram(x="x", colour="pair", back_to_back=True, show="percent",
                                                    weights="weight", with_bins=6))
    edges = np.histogram_bin_edges(numbered["x"], bins=6)
    rows = numbered[numbered["pair"] == 20]
    down, _ = np.histogram(rows["x"], bins=edges, weights=rows["weight"])
    heights = [p.get_height() for p in ctx.ax.containers[1].patches]
    assert np.allclose(heights, -down / numbered["weight"].sum() * 100)  # percent of the whole table


def test_back_to_back_refuses_what_cannot_work(numbered):
    chart = sdata.chart(numbered)
    with pytest.raises(SimplydataError, match="exactly two groups"):
        chart.draw_histogram(x="x", colour="group", back_to_back=True)
    with pytest.raises(SimplydataError, match="needs colour="):
        chart.draw_histogram(x="x", back_to_back=True)
    for other in ({"stacked": True}, {"cumulative": True}, {"drawn_as": "outline"}):
        with pytest.raises(SimplydataError, match="back_to_back"):
            chart.draw_histogram(x="x", colour="pair", back_to_back=True, **other)
    with pytest.raises(SimplydataError, match="back_to_back="):
        chart.draw_histogram(x="x", colour="pair", back_to_back="yes")


def test_back_to_back_counts_the_groups_that_have_values(numbered):
    """Regression (review of batches 3-4): the groups were counted before the rows with no x were left out, so a
    group with no x value at all passed the check and the drawing stopped with "list index out of range". Now the
    groups are counted on the rows that are drawn, and fewer than two give a plain message."""
    empty = pd.DataFrame({"m": [1.0, 2.0, np.nan, np.nan], "s": ["a", "a", "b", "b"]})
    with pytest.raises(SimplydataError, match=r'(?s)exactly two groups in colour="s".*have 1: a\..*for: b'):
        sdata.chart(empty).draw_histogram(x="m", colour="s", back_to_back=True)
    no_weight = numbered.assign(weight=np.where(numbered["pair"] == 10, np.nan, numbered["weight"]))
    with pytest.raises(SimplydataError, match="exactly two groups"):
        sdata.chart(no_weight).draw_histogram(x="x", colour="pair", back_to_back=True, weights="weight")
    # a panel of draw_one_chart_for_each_group_in(...) with one of the two groups: a plain message, not a crash
    chart = sdata.chart(numbered).draw_histogram(x="x", colour="pair", back_to_back=True)
    chart.draw_one_chart_for_each_group_in("pair")
    with pytest.raises(SimplydataError, match="needs two groups"):
        chart._render()
    # rows with no x are left out, and two groups with values still draw
    some = numbered.assign(x=np.where(np.arange(len(numbered)) < 5, np.nan, numbered["x"]))
    ctx = draw(sdata.chart(some).draw_histogram(x="x", colour="pair", back_to_back=True))
    assert len(ctx.ax.containers) == 2


def test_weights_count_each_row_that_many_times(numbered):
    """Histogram bins, density and weight: seaborn histplot(weights=)."""
    ctx = draw(sdata.chart(numbered).draw_histogram(x="x", weights="weight"))
    ax = library_ax()
    sns.histplot(data=numbered, x="x", weights="weight", bins=10, ax=ax)
    assert np.allclose(chart_facts(ctx.ax)["bars"], chart_facts(ax)["bars"])
    with pytest.raises(SimplydataError, match="below 0"):
        sdata.chart(numbered.assign(weight=-1)).draw_histogram(x="x", weights="weight")
    with pytest.raises(SimplydataError, match="numbers"):
        sdata.chart(numbered.assign(weight="a")).draw_histogram(x="x", weights="weight")
    with pytest.raises(SimplydataError, match="weights="):
        sdata.chart(numbered).draw_histogram(x="x", y="y", weights="weight")


# ====================================================================== H4, H7: violins
def test_violins_drawn_as_bars_are_side_by_side_histograms(numbered):
    """Multiple histograms side by side: barh(centres, counts, left=place - counts / 2), one scale for all."""
    ctx = draw(sdata.chart(numbered).draw_violins(x="group", y="y", drawn_as="bars"))
    edges = np.histogram_bin_edges(numbered["y"], bins=10)
    heights = np.diff(edges)
    counts = [np.histogram(numbered.loc[numbered["group"] == g, "y"], bins=edges)[0] for g in (1, 2, 3)]
    biggest = max(c.max() for c in counts)
    ax = library_ax()
    for place, c in enumerate(counts):
        widths = c / biggest * 0.8
        ax.barh(edges[:-1] + heights / 2, widths, height=heights, left=place - widths / 2)
    assert np.allclose(chart_facts(ctx.ax)["bars"], chart_facts(ax)["bars"])
    assert [t.get_text() for t in ctx.ax.get_xticklabels()] == ["1", "2", "3"]


def test_violins_drawn_as_bars_refuses_what_cannot_work(numbered):
    chart = sdata.chart(numbered)
    with pytest.raises(SimplydataError, match="takes no in_halves= or inside="):
        chart.draw_violins(x="group", y="y", drawn_as="bars", inside="dots")
    with pytest.raises(SimplydataError, match="one histogram for each group of x"):
        chart.draw_violins(x="group", y="y", drawn_as="bars", colour="pair")
    with pytest.raises(SimplydataError, match='You can use: "bars"'):
        chart.draw_violins(x="group", y="y", drawn_as="violins")


@pytest.mark.parametrize("inside, inner", [("quartile lines", "quart"), ("dots", "point"), (None, None),
                                           ("box", "box")])
def test_what_is_inside_a_violin(marks, inside, inner):
    """Violin plot customization: seaborn violinplot(inner=)."""
    ours = chart_facts(draw(sdata.chart(marks).draw_violins(x="class", y="marks", inside=inside)).ax)
    ax = library_ax()
    sns.violinplot(data=marks, x="class", y="marks", inner=inner, cut=0, saturation=1, ax=ax)
    theirs = chart_facts(ax)
    same_list(ours["lines"], theirs["lines"])
    same_list(ours["shapes"], theirs["shapes"])
    assert np.allclose(np.asarray(ours["dots"], dtype=float).reshape(-1, 2),
                       np.asarray(theirs["dots"], dtype=float).reshape(-1, 2))
    with pytest.raises(SimplydataError, match="inside"):
        sdata.chart(marks).draw_violins(x="class", y="marks", inside="quartiles")


# ====================================================================== H5: the confidence ellipse
def _gallery_ellipse(x, y, n_std):
    """The matplotlib gallery's confidence_ellipse, as data: its outline's points in the chart's numbers."""
    cov = np.cov(x, y)
    pearson = cov[0, 1] / np.sqrt(cov[0, 0] * cov[1, 1])
    ellipse = Ellipse((0, 0), width=np.sqrt(1 + pearson) * 2, height=np.sqrt(1 - pearson) * 2)
    move = transforms.Affine2D().rotate_deg(45).scale(np.sqrt(cov[0, 0]) * n_std, np.sqrt(cov[1, 1]) * n_std) \
        .translate(np.mean(x), np.mean(y))
    return (ellipse.get_patch_transform() + move).transform(ellipse.get_path().vertices)


def _outline(ax, oval):
    return (oval.get_transform() - ax.transData).transform(oval.get_path().vertices)


def test_with_oval_is_the_gallery_confidence_ellipse_for_each_group(numbered):
    ctx = draw(sdata.chart(numbered).draw_dots(x="x", y="y", colour="group", with_oval=True))
    ovals = ctx.store["ovals"]
    assert len(ovals) == 3
    n_std = math.sqrt(chi2.ppf(0.95, 2))
    assert n_std == pytest.approx(2.4477, abs=1e-4)
    dots = [c for c in ctx.ax.collections if c.__class__.__name__ == "PathCollection"][0]
    for g, oval in zip((1, 2, 3), ovals):  # seaborn's order: numbers sorted
        rows = numbered[numbered["group"] == g]
        assert np.allclose(_outline(ctx.ax, oval), _gallery_ellipse(rows["x"], rows["y"], n_std))
        first = int(np.flatnonzero(numbered["group"].to_numpy() == g)[0])
        assert to_hex(oval.get_edgecolor()) == to_hex(dots.get_facecolors()[first])  # the group's own colour
    one = draw(sdata.chart(numbered).draw_dots(x="x", y="y", with_oval=0.68)).store["ovals"]
    assert np.allclose(_outline(draw(sdata.chart(numbered).draw_dots(x="x", y="y", with_oval=0.68)).ax, one[0]),
                       _gallery_ellipse(numbered["x"], numbered["y"], math.sqrt(chi2.ppf(0.68, 2))))


def test_with_ellipse_is_another_name_and_refusals(numbered):
    ctx = draw(sdata.chart(numbered).draw_dots(x="x", y="y", with_ellipse=True))
    assert len(ctx.store["ovals"]) == 1
    shapes = sdata.chart(numbered).draw_dots(x="x", y="y", with_oval=True).get_numbers_drawn()
    shapes.keep_rows_where("kind", is_equal_to="shape")
    points = np.array([[row["x"], row["y"]] for row in shapes.as_list()])  # read back in the chart's numbers
    want = _gallery_ellipse(numbered["x"], numbered["y"], math.sqrt(chi2.ppf(0.95, 2)))
    assert np.allclose(points, want[:len(points)])
    with pytest.raises(SimplydataError, match="only once"):
        sdata.chart(numbered).draw_dots(x="x", y="y", with_oval=True, with_ellipse=True)
    for bad in (1.5, 0, "yes"):
        with pytest.raises(SimplydataError, match="with_oval="):
            sdata.chart(numbered).draw_dots(x="x", y="y", with_oval=bad)
    few = numbered.assign(group=[1, 1] + [2] * 88)
    with pytest.raises(SimplydataError, match='group "1"'):
        sdata.chart(few).draw_dots(x="x", y="y", colour="group", with_oval=True)
    with pytest.raises(SimplydataError, match="show="):
        sdata.chart(numbered).draw_dots(x="group", y="y", with_oval=True, show="average")
    scaled = sdata.chart(numbered)
    scaled.use_colour_scale("viridis")
    with pytest.raises(SimplydataError, match="colour scale"):
        scaled.draw_dots(x="x", y="y", colour="weight", with_oval=True)


# ====================================================================== L1, L2: polar lines and bars
@pytest.fixture
def round_table():
    angles = np.arange(0, 360, 30)
    return pd.DataFrame({"angle": np.tile(angles, 2), "far": np.r_[np.arange(12) + 1.0, 12 - np.arange(12.0)],
                         "season": np.repeat(["summer", "winter"], 12)})


def test_polar_lines_with_a_legend(round_table):
    """Polar plot and Polar legend: plot(theta, r) per group, in the order of the rows, with a legend."""
    ctx = draw(sdata.chart(round_table).draw_polar(angle="angle", distance="far", colour="season",
                                                   drawn_as="lines"))
    ax = library_ax("polar")
    for name, rows in round_table.groupby("season", sort=False):
        ax.plot(np.deg2rad(rows["angle"]), rows["far"], label=name)
    same_list(chart_facts(ctx.ax)["lines"], chart_facts(ax)["lines"])
    legend = ctx.ax.get_legend()
    assert [t.get_text() for t in legend.get_texts()] == ["summer", "winter"]
    assert legend.get_title().get_text() == "season"


def test_polar_bars(round_table):
    """Bar chart on polar axis: bar(theta, r, width=) with 0.8 of the smallest gap between two angles."""
    one = round_table[round_table["season"] == "summer"]
    ctx = draw(sdata.chart(one).draw_polar(angle="angle", distance="far", drawn_as="bars"))
    ax = library_ax("polar")
    ax.bar(np.deg2rad(one["angle"]), one["far"], width=0.8 * np.deg2rad(30))
    assert np.allclose(chart_facts(ctx.ax)["bars"], chart_facts(ax)["bars"])
    with pytest.raises(SimplydataError, match="more than one row"):
        sdata.chart(round_table).draw_polar(angle="angle", distance="far", drawn_as="bars")
    with pytest.raises(SimplydataError, match="drawn_as"):
        sdata.chart(one).draw_polar(angle="angle", distance="far", drawn_as="wedges")


# ====================================================================== M1, M2, M3: pies
@pytest.fixture
def answers():
    return pd.DataFrame({"answer": ["Approve"] * 4 + ["Disapprove", "Undecided"],
                         "age group": ["Under 35", "35-49", "50-65", "Over 65", "all", "all"],
                         "count": [33.0, 54.0, 7.0, 6.0, 200.0, 50.0]})


def test_bar_of_pie(answers):
    """Bar of pie: the slice faces the bar, which is broken down into shares, with two lines to the slice."""
    ctx = draw(sdata.chart(answers).draw_pie(labels="answer", values="count", break_down="Approve",
                                             by="age group"))
    ax = ctx.ax
    wedges = [p for p in ax.patches if isinstance(p, Wedge)]
    slice_ = wedges[0]
    assert (slice_.theta1 + slice_.theta2) / 2 % 360 == pytest.approx(0)  # its middle points at the bar
    assert slice_.theta2 - slice_.theta1 == pytest.approx(100 / 350 * 360)
    pieces = [p for p in ax.patches if isinstance(p, Rectangle) and p.get_width() == pytest.approx(0.3)]
    shares = np.array([33, 54, 7, 6]) / 100
    assert [p.get_height() for p in pieces] == pytest.approx(list(2 * shares))
    tops = [p.get_y() + p.get_height() for p in pieces]
    assert tops == pytest.approx(list(1 - 2 * np.r_[0, np.cumsum(shares)[:-1]]))  # first group at the top
    assert [t.get_text() for t in ax.get_legend().get_texts()] == ["Under 35", "35-49", "50-65", "Over 65"]
    lines = [line for line in ax.get_lines() if len(line.get_xdata()) == 2]
    (cx, cy), r = slice_.center, slice_.r
    for line, theta, corner in zip(lines, (slice_.theta2, slice_.theta1), (1.0, -1.0)):
        assert line.get_xdata()[0] == pytest.approx(cx + r * math.cos(math.radians(theta)))
        assert line.get_ydata()[0] == pytest.approx(cy + r * math.sin(math.radians(theta)))
        assert (line.get_xdata()[1], line.get_ydata()[1]) == pytest.approx((1.6, corner))


def test_bar_of_pie_refuses_what_cannot_work(answers):
    chart = sdata.chart(answers)
    with pytest.raises(SimplydataError, match="go together"):
        chart.draw_pie(labels="answer", values="count", break_down="Approve")
    with pytest.raises(SimplydataError, match="go together"):
        chart.draw_pie(labels="answer", values="count", by="age group")
    with pytest.raises(SimplydataError, match='Did you mean "Approve"'):
        chart.draw_pie(labels="answer", values="count", break_down="approve", by="age group")
    with pytest.raises(SimplydataError, match="Choose one"):
        chart.draw_pie(labels="answer", values="count", break_down="Approve", by="age group",
                       with_lines_to_names=True)


def test_names_outside_with_leader_lines():
    """Labeling pie charts: annotate(name, xy=slice middle, xytext=(1.35 * side, 1.4 * y), arrowstyle "-")."""
    fruit = sdata.get_example("fruit").as_pandas()
    ctx = draw(sdata.chart(fruit).draw_pie(labels="fruit", values="count", with_lines_to_names=True))
    wedges = [p for p in ctx.ax.patches if isinstance(p, Wedge)]
    notes = [t for t in ctx.ax.texts if hasattr(t, "xyann")]
    names = list(pd.unique(fruit["fruit"]))
    assert [n.get_text() for n in notes] == names
    for wedge, note in zip(wedges, notes):
        middle = (wedge.theta2 - wedge.theta1) / 2 + wedge.theta1
        x, y = math.cos(math.radians(middle)), math.sin(math.radians(middle))
        assert note.xy == pytest.approx((x, y))
        assert note.xyann == pytest.approx((1.35 * (1 if x >= 0 else -1), 1.4 * y))
        assert note.arrow_patch is not None
    assert not [t for t in ctx.ax.texts if t.get_text() in names and not hasattr(t, "xyann")]  # no names on slices


def test_nested_pie(numbered):
    """Nested pie charts: an inner ring of the larger groups (seaborn's order: numbers sorted) and an outer ring
    of their labels beside them."""
    table = numbered.assign(label=np.where(numbered.index % 3 == 0, "a", "b"))
    ctx = draw(sdata.chart(table).draw_pie(labels="label", values="weight", grouped_by="group", hole=0.3))
    wedges = [p for p in ctx.ax.patches if isinstance(p, Wedge)]
    inner = [w for w in wedges if w.r == pytest.approx(0.7)]
    outer = [w for w in wedges if w.r == pytest.approx(1.0)]
    totals = table.groupby("group")["weight"].sum()
    parts = [table[table["group"] == g].groupby("label", sort=False)["weight"].sum() for g in (1, 2, 3)]
    ax = library_ax()
    ax.pie(totals.to_numpy(dtype=float), radius=0.7, startangle=90, counterclock=False, wedgeprops=dict(width=0.4))
    ax.pie(np.concatenate([p.to_numpy(dtype=float) for p in parts]), radius=1, startangle=90, counterclock=False,
           wedgeprops=dict(width=0.3))
    want = [p for p in ax.patches if isinstance(p, Wedge)]
    assert np.allclose([(w.theta1, w.theta2, w.r, w.width) for w in inner + outer],
                       [(w.theta1, w.theta2, w.r, w.width) for w in want])
    names = [t.get_text() for t in ctx.ax.texts]
    assert names[:3] == ["1", "2", "3"]
    for i, g in enumerate((1, 2, 3)):  # each label's slice is a lighter shade of its group's colour
        base = np.array(to_rgba(inner[i].get_facecolor())[:3])
        start = sum(len(p) for p in parts[:i])
        shade = np.array(to_rgba(outer[start].get_facecolor())[:3])
        assert np.all(shade >= base - 1e-9)
    with pytest.raises(SimplydataError, match="inner ring"):
        sdata.chart(table).draw_pie(labels="label", grouped_by="group", hole=0.8)
    with pytest.raises(SimplydataError, match="another column"):
        sdata.chart(table).draw_pie(labels="label", grouped_by="label")


# ====================================================================== Q1: the colour of the patterns
def test_pattern_colour_on_every_word_with_patterns(numbered, answers):
    """Hatchcolor Demo: the patterns in the colour asked (matplotlib hatchcolor), the legend's boxes too."""
    hill = sdata.get_example("island").as_pandas()
    charts = [
        sdata.chart(numbered).draw_bars(x="group", y="y", colour="pair", hatched=True, pattern_colour="red"),
        sdata.chart(numbered).draw_area(x="x", y="y", colour="pair", hatched=True, pattern_colour="red"),
        sdata.chart(numbered).draw_histogram(x="x", colour="pair", hatched=True, pattern_color="red"),
        sdata.chart(answers).draw_pie(labels="answer", values="count", hatched=True, pattern_colour="red"),
        sdata.chart(hill).draw_contour(x="east", y="north", z="height", hatched=True, pattern_colour="red"),
    ]
    for chart in charts:
        ax = draw(chart).ax
        hatched = [a for a in list(ax.patches) + list(ax.collections) if getattr(a, "get_hatch", None)
                   and (a.get_hatch() or any(getattr(a, "hatches", None) or []))]  # contourf keeps them in hatches
        legend = ax.get_legend()
        if legend is not None:
            hatched += [h for h in legend.legend_handles if getattr(h, "get_hatch", None) and h.get_hatch()]
        assert hatched
        for artist in hatched:
            colour = np.asarray(artist.get_hatchcolor(), dtype=float).reshape(-1, 4)
            assert {to_hex(c) for c in colour} == {to_hex("red")}, artist
    plain = draw(sdata.chart(numbered).draw_bars(x="group", y="y", hatched=True)).ax
    assert {to_hex(p.get_hatchcolor()) for p in plain.patches if p.get_hatch()} <= {"#000000", "#ffffff"}


def test_pattern_colour_refusals(numbered):
    with pytest.raises(SimplydataError, match="needs hatched=True"):
        sdata.chart(numbered).draw_bars(x="group", y="y", pattern_colour="red")
    with pytest.raises(SimplydataError, match="colour name"):
        sdata.chart(numbered).draw_bars(x="group", y="y", hatched=True, pattern_colour="no such colour")
    with pytest.raises(SimplydataError, match="needs hatched=True"):
        sdata.chart(numbered).draw_histogram(x="x", pattern_colour="red")


def test_the_ovals_fit_inside_the_chart():
    """Found looking at the gallery picture: an oval reaching past the dots was cut off at the edge of the axes (the
    axes kept the dots' range). Now the axes take the ovals in too."""
    chart = sdata.chart(sdata.get_example("marks")).draw_dots(x="hours", y="marks", colour="class", with_oval=True)
    ax = chart._render().axes[0]
    (x_low, x_high), (y_low, y_high) = sorted(ax.get_xlim()), sorted(ax.get_ylim())
    for oval in ax.patches:
        corners = oval.get_path().vertices
        assert x_low <= corners[:, 0].min() and corners[:, 0].max() <= x_high
        assert y_low <= corners[:, 1].min() and corners[:, 1].max() <= y_high
