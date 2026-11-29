"""matplotlib gallery, batches 1 and 2 (names approved by Manish 2026-11-29; design_evidence_private/
mpl_batches_1_2_names_2026-11-29.md): the colour scale and colour bar, contours, relief (hill shading), lines and
bands, the hat graph, error bars and spectra.

Each test draws one job of a gallery example with simplydata words and checks the drawn matplotlib objects (data,
not pixels) against what matplotlib itself gives for the same job. Every test of a new option or word fails on the
code before these batches (the option or word did not exist, or the job stopped with an error, or drew something
else); the one exception is said at its test (steps= with your own edges already worked).
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest
from matplotlib import colors as mcolors
from matplotlib.collections import LineCollection, PatchCollection, QuadMesh
from matplotlib.figure import Figure

import simplydata as sdata
from simplydata import SimplydataError


def draw(chart):
    """Draw a chart's panel steps and return the drawing context (ax, store, last)."""
    fig = Figure()
    ax = fig.add_subplot(projection=chart._settings["projection"])
    return chart._draw_panel(fig, ax)


def figure(chart):
    return chart.as_matplotlib()


@pytest.fixture
def hill():
    g = np.linspace(-2, 2, 12)
    x, y = np.meshgrid(g, g)
    z = np.exp(-x ** 2 - y ** 2) * 10 - 3
    return pd.DataFrame({"east": x.ravel(), "north": y.ravel(), "height": z.ravel(),
                         "uncertainty": np.linspace(0, 1, z.size)})


@pytest.fixture
def weather():
    return sdata.get_example("weather").as_pandas()


@pytest.fixture
def sensor():
    return sdata.get_example("sensor").as_pandas()


def _mesh(ax):
    return [c for c in ax.collections if isinstance(c, QuadMesh)][0]


# ====================================================================== E: colour scale and colour bar
def test_colours_for_empty_cells_and_beyond_the_ends(hill):
    """Image with masked values: Colormap.with_extremes(bad=, under=, over=), and arrows on the colour bar."""
    t = hill.copy()
    t.loc[5, "height"] = np.nan
    chart = sdata.chart(t)
    chart.draw_heatmap(x="east", y="north", value="height")
    chart.use_colour_scale("viridis", between=[0, 5], colour_for_empty_cells="grey", colour_below="white",
                           color_above="black")  # the American spelling of one option works too
    ctx = draw(chart)
    cmap = _mesh(ctx.ax).cmap
    assert np.allclose(cmap.get_bad(), mcolors.to_rgba("grey"))
    assert np.allclose(cmap.get_under(), mcolors.to_rgba("white"))
    assert np.allclose(cmap.get_over(), mcolors.to_rgba("black"))
    assert ctx.store["colour_bar"].extend == "both"
    with pytest.raises(SimplydataError, match="colour_below"):
        sdata.chart(t).use_colour_scale(colour_below="no such colour")


def test_one_colour_below_alone_gives_one_arrow(hill):
    chart = sdata.chart(hill)
    chart.draw_heatmap(x="east", y="north", value="height")
    chart.use_colour_scale("viridis", between=[-5, 10], colour_below="white")  # no value is below or above
    assert draw(chart).store["colour_bar"].extend == "min"


@pytest.fixture
def small():
    """A 4 x 4 grid for the pages of charts (a page draws every chart again)."""
    g = np.linspace(-1, 1, 4)
    x, y = np.meshgrid(g, g)
    return pd.DataFrame({"east": x.ravel().round(2), "north": y.ravel().round(2), "height": (x + 2 * y).ravel()})


def _page(hill, how, word="put_in_rows_and_columns"):
    charts = []
    for k in range(4):
        part = hill.assign(height=hill["height"] * (k + 1))
        one = sdata.chart(part)
        one.draw_heatmap(x="east", y="north", value="height")
        charts.append(one)
    if word == "put_in_rows_and_columns":
        return sdata.put_in_rows_and_columns(*charts, per_row=2, with_one_colour_bar=how)
    return getattr(sdata, word)(*charts[:2], with_one_colour_bar=how)


def test_one_colour_bar_for_a_page(small):
    hill = small
    """Multiple images with one colorbar: one shared norm (the widest ends) and one bar for the page."""
    from simplydata.words.layout import colour_bars_in

    fig = _page(hill, True).as_matplotlib()
    bars = colour_bars_in(fig)
    assert len(bars) == 1
    meshes = [c for ax in fig.get_axes() for c in ax.collections if isinstance(c, QuadMesh)]
    ends = {(round(m.norm.vmin, 9), round(m.norm.vmax, 9)) for m in meshes}
    assert len(ends) == 1  # the same ends on every chart
    low, high = ends.pop()
    assert low == pytest.approx(hill["height"].min() * 4) and high == pytest.approx(hill["height"].max() * 4)
    for word in ("put_side_by_side", "put_one_above_other"):
        assert len(colour_bars_in(_page(hill, True, word).as_matplotlib())) == 1
    fig = sdata.put_in_rows_and_columns(_page(hill, False)._charts[0], with_one_color_bar=True).as_matplotlib()
    assert len(colour_bars_in(fig)) == 1  # American spelling


def test_one_colour_bar_for_each_row_and_each_column(small):
    hill = small
    """Per-row or per-column colorbars: the charts of one row (column) share their own scale and bar."""
    from simplydata.words.layout import colour_bars_in

    for how, first_pair in (("each row", (0, 1)), ("each column", (0, 2))):
        fig = _page(hill, how).as_matplotlib()
        bars = colour_bars_in(fig)
        assert len(bars) == 2
        meshes = [c for ax in fig.get_axes() for c in ax.collections if isinstance(c, QuadMesh)]
        a, b = (meshes[i] for i in first_pair)
        assert (a.norm.vmin, a.norm.vmax) == (b.norm.vmin, b.norm.vmax)
        assert {round(m.norm.vmax, 6) for m in meshes} == {round(bar.mappable.norm.vmax, 6) for bar in bars}
    with pytest.raises(SimplydataError, match="each row"):
        _page(hill, "every row")


def test_one_colour_bar_for_heatmaps_on_both_sides_of_zero(small):
    """Heat maps with numbers on both sides of 0 are centred on 0 by seaborn (center=0), which cuts a piece of the
    two-sided map for each chart's own range. Sharing only the ends left each chart its own piece, so 0 was white on
    one chart and blue on the other, and the bar matched only the first. Now one colour is one number on every chart
    and on the bar, and 0 is the white middle of RdBu_r."""
    import matplotlib

    from simplydata.words.layout import colour_bars_in

    a = sdata.chart(small.assign(height=small["height"] - 1))
    b = sdata.chart(small.assign(height=small["height"] * 4 + 3))
    a.draw_heatmap(x="east", y="north", value="height")
    b.draw_heatmap(x="east", y="north", value="height")
    fig = sdata.put_side_by_side(a, b, with_one_colour_bar=True).as_matplotlib()
    bar, = colour_bars_in(fig)
    meshes = [c for ax in fig.get_axes() if ax is not bar.ax for c in ax.collections if isinstance(c, QuadMesh)]
    assert len(meshes) == 2
    for value in (-4.0, 0.0, 2.0, 8.0):
        seen = [m.cmap(m.norm(value)) for m in meshes] + [bar.mappable.cmap(bar.mappable.norm(value))]
        assert all(np.allclose(s, seen[0]) for s in seen), value
    assert np.allclose(meshes[0].cmap(meshes[0].norm(0.0)), matplotlib.colormaps["RdBu_r"](0.5))
    assert meshes[0].norm.vmin == -meshes[0].norm.vmax


def test_one_colour_bar_needs_the_same_colour_scale(small):
    hill = small
    a, b = sdata.chart(hill), sdata.chart(hill)
    a.draw_heatmap(x="east", y="north", value="height")
    b.draw_heatmap(x="east", y="north", value="height")
    b.use_colour_scale("magma")
    with pytest.raises(SimplydataError, match="same colour scale"):
        sdata.put_side_by_side(a, b, with_one_colour_bar=True).as_matplotlib()


def test_one_colour_bar_on_small_charts_of_one_chart(small):
    hill = small
    """Demo Axes Grid: draw_one_chart_for_each_group_in(with_one_colour_bar=)."""
    from simplydata.words.layout import colour_bars_in

    t = pd.concat([hill.assign(panel=f"p{k}", height=hill["height"] * (k + 1)) for k in range(4)])
    chart = sdata.chart(t)
    chart.draw_heatmap(x="east", y="north", value="height")
    chart.draw_one_chart_for_each_group_in("panel", per_row=2, with_one_colour_bar=True)
    fig = chart.as_matplotlib()
    assert len(colour_bars_in(fig)) == 1
    meshes = [c for ax in fig.axes for c in ax.collections if isinstance(c, QuadMesh)]
    assert len({(m.norm.vmin, m.norm.vmax) for m in meshes}) == 1
    chart.draw_one_chart_for_each_group_in("panel", per_row=2, with_one_colour_bar="each row")
    assert len(colour_bars_in(chart.as_matplotlib())) == 2


def test_smoothed_cells(hill):
    """Interpolations for imshow: the same numbers as a picture with matplotlib's smoothing."""
    chart = sdata.chart(hill)
    chart.draw_heatmap(x="east", y="north", value="height", smoothed=True)
    ctx = draw(chart)
    image = ctx.ax.images[0]
    assert image.get_interpolation() == "bilinear"
    assert np.allclose(np.asarray(image.get_array()), ctx.store["heatmap_table"].to_numpy())
    assert not _mesh(ctx.ax).get_visible()
    chart = sdata.chart(hill)
    chart.draw_heatmap(x="east", y="north", value="height", smoothed="lanczos")
    assert draw(chart).ax.images[0].get_interpolation() == "lanczos"
    with pytest.raises(SimplydataError, match="smoothed"):
        sdata.chart(hill).draw_heatmap(x="east", y="north", value="height", smoothed="blurry")


def test_transparency_from_a_column(hill):
    """Blend transparency with color in 2D images: alpha of each cell = 1 - the column's value."""
    chart = sdata.chart(hill)
    chart.draw_heatmap(x="east", y="north", value="height", transparency="uncertainty")
    ctx = draw(chart)
    alpha = np.asarray(_mesh(ctx.ax).get_alpha())
    wide = hill.pivot_table(index="north", columns="east", values="uncertainty").to_numpy()
    assert np.allclose(alpha, 1 - wide)
    bad = hill.assign(uncertainty=hill["uncertainty"] * 2)
    with pytest.raises(SimplydataError, match="from 0"):
        sdata.chart(bad).draw_heatmap(x="east", y="north", value="height", transparency="uncertainty")


def test_true_spacing_of_uneven_numbers():
    """Image nonuniform / pcolormesh grids: pcolormesh(shading="nearest") puts each cell at its own x and y."""
    t = pd.DataFrame({"depth": [1, 2, 5, 1, 2, 5], "day": [0, 0, 0, 3, 3, 3], "oxygen": [1, 2, 3, 4, 5, 6]})
    chart = sdata.chart(t)
    chart.draw_heatmap(x="depth", y="day", value="oxygen", with_true_spacing=True)
    ax = draw(chart).ax
    mesh = _mesh(ax)
    # matplotlib's own cell edges for these centres: halfway between them, as far again at the ends
    from matplotlib.figure import Figure as Plain

    own = Plain().add_subplot().pcolormesh([1, 2, 5], [0, 3], [[1, 2, 3], [4, 5, 6]], shading="nearest")
    assert np.allclose(mesh.get_coordinates(), own.get_coordinates())
    assert np.allclose(np.asarray(mesh.get_array()).ravel(), [1, 2, 3, 4, 5, 6])
    with pytest.raises(SimplydataError, match="numbers"):
        sdata.chart(t.assign(day=list("aabbcc"))).draw_heatmap(x="depth", y="day", value="oxygen",
                                                               with_true_spacing=True)


def test_stretch_by_a_power(hill):
    """Colormap normalizations: PowerNorm(gamma=)."""
    chart = sdata.chart(hill)
    chart.draw_heatmap(x="east", y="north", value="height")
    chart.use_colour_scale("magma", stretch="square root")
    norm = _mesh(draw(chart).ax).norm
    assert isinstance(norm, mcolors.PowerNorm) and norm.gamma == 0.5
    chart.use_colour_scale("magma", stretch=2)
    assert _mesh(draw(chart).ax).norm.gamma == 2
    with pytest.raises(SimplydataError, match="stretch"):
        sdata.chart(hill).use_colour_scale(stretch="square root", log=True)


def test_log_on_both_signs(hill):
    """Colormap normalizations SymLogNorm: linthresh=log_from, base 10; 0 in the middle of a two-sided map."""
    chart = sdata.chart(hill)
    chart.draw_heatmap(x="east", y="north", value="height")
    chart.use_colour_scale(log="both signs", log_from=1)
    norm = _mesh(draw(chart).ax).norm
    assert isinstance(norm, mcolors.SymLogNorm)
    assert norm.linthresh == 1 and norm.vmin == -norm.vmax
    own = mcolors.SymLogNorm(linthresh=1, vmin=norm.vmin, vmax=norm.vmax, base=10)
    values = hill["height"].to_numpy()
    assert np.allclose(norm(values), own(values))
    chart.use_colour_scale(log="both signs")  # log_from found from the numbers
    assert _mesh(draw(chart).ax).norm.linthresh > 0
    with pytest.raises(SimplydataError, match="log_from"):
        sdata.chart(hill).use_colour_scale(log_from=1)


def test_steps_with_own_edges_already_worked(hill):
    """Colormap normalizations (BoundaryNorm part): no new name. This test passes on the code before the batch too:
    steps= with your own edges was already there (the job needed no change, only this test)."""
    chart = sdata.chart(hill)
    chart.draw_heatmap(x="east", y="north", value="height")
    chart.use_colour_scale("viridis", steps=[-3, 0, 2, 5, 7])
    norm = _mesh(draw(chart).ax).norm
    assert isinstance(norm, mcolors.BoundaryNorm)
    assert list(norm.boundaries) == [-3, 0, 2, 5, 7]


def test_only_non_zero_cells():
    """Spy Demos: the cells that are not zero in one colour, as matplotlib spy(precision=0)."""
    grid = np.array([[0, 1, 0], [2, 0, 0], [0, 0, 3]])
    t = pd.DataFrame([(c, r, grid[r, c]) for r in range(3) for c in range(3)], columns=["column", "row", "weight"])
    chart = sdata.chart(t)
    chart.draw_heatmap(x="column", y="row", value="weight", only_non_zero=True)
    ctx = draw(chart)
    shown = np.asarray(_mesh(ctx.ax).get_array()).reshape(3, 3)
    own = Figure().add_subplot().spy(grid, precision=0).get_array()
    assert np.array_equal(shown.astype(bool), np.asarray(own).astype(bool))
    assert "colour_bar" not in ctx.store


def test_one_strip_without_y():
    """Barcode: draw_heatmap(x=, value=) without y= draws one row of cells (it asked for all three before)."""
    t = pd.DataFrame({"position": range(20), "signal": np.arange(20) % 3})
    chart = sdata.chart(t)
    chart.draw_heatmap(x="position", value="signal")
    ctx = draw(chart)
    assert np.asarray(_mesh(ctx.ax).get_array()).shape in ((1, 20), (20,))
    assert list(ctx.store["heatmap_table"].iloc[0]) == list(t["signal"])
    assert len(ctx.ax.get_yticks()) == 0


def test_counts_on_the_colour_bar(hill):
    """Histogram as colorbar: a histogram of the values along the bar, each bar in its colour."""
    chart = sdata.chart(hill)
    chart.draw_heatmap(x="east", y="north", value="height")
    chart.use_colour_scale("viridis", steps=[-3, 0, 2, 5, 7])
    chart.show_counts_on_color_bar()  # American spelling
    ctx = draw(chart)
    edges, counts = ctx.store["colour_bar_counts"]
    expected, _ = np.histogram(np.clip(hill["height"], -3, 7), bins=[-3, 0, 2, 5, 7])
    assert list(counts) == list(expected)
    assert len(ctx.store["colour_bar"].ax.patches) == 4
    with pytest.raises(SimplydataError, match="colour bar"):
        bars = sdata.chart(hill)
        bars.draw_dots(x="east", y="north")
        bars.show_counts_on_colour_bar()
        draw(bars)


def test_colour_bar_inside(hill):
    """Control the position and size of a colorbar with inset_axes."""
    chart = sdata.chart(hill)
    chart.draw_heatmap(x="east", y="north", value="height")
    chart.label_colour_bar("height (m)")
    chart.put_colour_bar_inside("top right")
    ctx = draw(chart)
    bar = ctx.store["colour_bar"]
    assert bar.ax in ctx.ax.child_axes
    assert bar.ax.get_ylabel() == "height (m)"
    assert len(ctx.fig.axes) == 1  # no bar beside the chart any more
    chart.put_color_bar_inside("bottom")
    assert draw(chart).store["colour_bar"].orientation == "horizontal"
    with pytest.raises(SimplydataError, match="where"):
        sdata.chart(hill).put_colour_bar_inside("middle")


def test_colour_bar_inside_is_not_read_as_cells_of_the_chart(hill):
    """chart.get_numbers_drawn() reads the heat map's cells only: the colour bar inside the chart is a colour bar,
    as one beside it (it was read as a second heat map of 256 cells before)."""
    chart = sdata.chart(hill)
    chart.draw_heatmap(x="east", y="north", value="height")
    chart.put_colour_bar_inside("top right")
    drawn = chart.get_numbers_drawn().as_pandas()
    assert len(drawn) == len(hill) and set(drawn["kind"]) == {"cell"}
    assert drawn["value"].sum() == pytest.approx(hill["height"].sum())


# ====================================================================== F: contours
def test_numbers_and_decimals_on_level_lines(hill):
    """Contour Demo / Contour Label Demo: clabel on filled maps too (with_numbers=True), fmt by with_decimals=."""
    chart = sdata.chart(hill)
    chart.draw_contour(x="east", y="north", z="height", with_numbers=True, with_decimals=1)
    texts = [t.get_text() for t in draw(chart).ax.texts]
    assert texts and all(len(t.split(".")[-1]) == 1 for t in texts)
    chart = sdata.chart(hill)
    chart.draw_contour(x="east", y="north", z="height", filled=False, with_numbers=False)
    assert not draw(chart).ax.texts
    with pytest.raises(SimplydataError, match="with_numbers=False"):
        sdata.chart(hill).draw_contour(x="east", y="north", z="height", with_numbers=False, with_decimals=1)


def test_height_lines_over_a_heatmap(hill):
    """Contour image: level lines over the heat map of the same grid, at the cell centres."""
    chart = sdata.chart(hill)
    chart.draw_heatmap(x="east", y="north", value="height", with_height_lines=True)
    ctx = draw(chart)
    lines = ctx.store["height_lines"]
    values = ctx.store["heatmap_table"].to_numpy()
    own = Figure().add_subplot().contour(np.arange(12) + 0.5, np.arange(12) + 0.5, values, levels=8)
    assert np.allclose(lines.levels, own.levels)


def test_hatched_contour_bands(hill):
    """Contourf hatching: contourf(hatches=)."""
    chart = sdata.chart(hill)
    chart.draw_contour(x="east", y="north", z="height", hatched=True)
    filled = [c for c in draw(chart).ax.collections if getattr(c, "filled", False)][0]
    assert filled.hatches and filled.hatches[0] == "//"
    with pytest.raises(SimplydataError, match="filled"):
        sdata.chart(hill).draw_contour(x="east", y="north", z="height", filled=False, hatched=True)


def test_empty_grid_cells_leave_a_hole(hill):
    """Contour corner mask: a full grid with empty heights keeps them empty (it joined across them before)."""
    t = hill.copy()
    corner = (t.east > 1.5) & (t.north > 1.5)
    t.loc[corner, "height"] = np.nan
    chart = sdata.chart(t)
    chart.draw_contour(x="east", y="north", z="height")
    gx, gy, gz = draw(chart).store["grid"]
    assert gz.shape == (12, 12)
    assert int(np.isnan(np.ma.filled(np.ma.asarray(gz, dtype=float), np.nan)).sum()) == int(corner.sum())


def test_one_level_with_ticks_on_one_side():
    """Contouring the solution space of optimizations: one line (levels=[0]) with withTickedStroke on its lower side;
    matplotlib walks a level line with the higher side on its left, so "below" ticks to the right (angle < 0)."""
    g = np.linspace(-1, 1, 30)
    x, y = np.meshgrid(g, g)
    t = pd.DataFrame({"x": x.ravel(), "y": y.ravel(), "cost": (x + y).ravel()})
    chart = sdata.chart(t)
    chart.draw_contour(x="x", y="y", z="cost", filled=False, only_at=0, mark_side="below")
    ctx = draw(chart)
    lines = [c for c in ctx.ax.collections if hasattr(c, "levels")][0]
    assert list(lines.levels) == [0]
    effect = lines.get_path_effects()[0]
    assert effect._angle < 0
    path = lines.get_paths()[0].vertices
    step = path[-1] - path[0]
    left = np.array([-step[1], step[0]]) / np.hypot(*step)
    probe = path[len(path) // 2] + 0.1 * left
    assert probe.sum() > 0  # the left of the walked line is the higher side
    with pytest.raises(SimplydataError, match="mark_side"):
        sdata.chart(t).draw_contour(x="x", y="y", z="cost", filled=False, mark_side="left")


# ====================================================================== C: relief
def test_light_from_top_left(hill):
    """Shading example / Hillshading: LightSource(azdeg=315, altdeg=45).shade(..., blend_mode="overlay")."""
    from matplotlib.colors import LightSource

    chart = sdata.chart(hill)
    chart.draw_heatmap(x="east", y="north", value="height", light_from="top left")
    ctx = draw(chart)
    mesh = _mesh(ctx.ax)
    own = LightSource(azdeg=315, altdeg=45).shade(ctx.store["heatmap_table"].to_numpy(), cmap=mesh.cmap,
                                                  norm=mesh.norm, blend_mode="overlay")
    assert np.allclose(np.asarray(ctx.ax.images[0].get_array()), own)
    assert ctx.store["colour_bar"].mappable is mesh  # the colour bar still explains the colours
    with pytest.raises(SimplydataError, match="light_from"):
        sdata.chart(hill).draw_heatmap(x="east", y="north", value="height", light_from="up there")


def test_light_on_a_surface(hill):
    """Custom hillshading in a 3D surface plot: plot_surface(facecolors=the lit colours)."""
    chart = sdata.chart(hill)
    chart.draw_surface(x="east", y="north", z="height", light_from=True)
    ctx = draw(chart)
    assert ctx.ax.collections  # the lit surface
    assert ctx.store["colour_bar"] is not None
    with pytest.raises(SimplydataError, match="as_wires"):
        sdata.chart(hill).draw_surface(x="east", y="north", z="height", light_from=True, as_wires=True)


# ====================================================================== J: lines and bands
def test_own_dash_pattern(weather):
    """Dashed line style configuration: linestyle (0, (6, 2)), scaled by the line width as matplotlib does."""
    chart = sdata.chart(weather)
    chart.draw_lines(x="month_number", y="temperature", dashed=[6, 2])
    line = draw(chart).ax.lines[0]
    assert line._unscaled_dash_pattern == (0, (6.0, 2.0))
    with pytest.raises(SimplydataError, match="dash pattern"):
        sdata.chart(weather).draw_lines(x="month_number", y="temperature", dashed=[6, 2, 1])


def test_dots_on_every_nth_point():
    """Markevery Demo: plot(markevery=10)."""
    t = pd.DataFrame({"time": np.arange(50), "signal": np.sin(np.arange(50) / 5)})
    chart = sdata.chart(t)
    chart.draw_lines(x="time", y="signal", with_dots_every=10)
    line = draw(chart).ax.lines[0]
    assert line.get_markevery() == 10 and line.get_marker() == "o"


def test_line_that_changes_colour_along_it():
    """Multicolored lines: a LineCollection with array= the colour of each piece (the mean of its two ends)."""
    x = np.linspace(0, 10, 40)
    t = pd.DataFrame({"x": x, "y": np.sin(x), "speed": np.cos(x)})
    chart = sdata.chart(t)
    chart.draw_lines(x="x", y="y", colour_changes_with="speed")
    ctx = draw(chart)
    lines = [c for c in ctx.ax.collections if isinstance(c, LineCollection)][0]
    assert len(lines.get_segments()) == 39
    assert np.allclose(np.asarray(lines.get_array()), (np.cos(x)[:-1] + np.cos(x)[1:]) / 2)
    assert ctx.store["colour_bar"].mappable is lines
    with pytest.raises(SimplydataError, match="colour_changes_with"):
        sdata.chart(t.assign(g=["a", "b"] * 20)).draw_lines(x="x", y="y", colour="g", colour_changes_with="speed")


def test_numbers_drawn_read_the_colour_of_each_piece():
    """chart.get_numbers_drawn() reads the colour each piece of a colour_changes_with= line is drawn in (it read
    the collection's plain colour before, the same for every piece)."""
    x = np.linspace(0, 10, 40)
    t = pd.DataFrame({"x": x, "y": np.sin(x), "speed": np.cos(x)})
    chart = sdata.chart(t)
    chart.draw_lines(x="x", y="y", colour_changes_with="speed")
    drawn = chart.get_numbers_drawn().as_pandas()
    lines = [c for c in draw(chart).ax.collections if isinstance(c, LineCollection)][0]
    own = [mcolors.to_hex(c) for c in lines.cmap(lines.norm((np.cos(x)[:-1] + np.cos(x)[1:]) / 2))]
    assert list(drawn["colour"][::2]) == own  # two rows for each piece, its two ends


def test_line_coloured_by_threshold():
    """Color by y-value: colour_changes_with= the y column, with steps= at the thresholds (BoundaryNorm)."""
    x = np.linspace(0, 10, 40)
    t = pd.DataFrame({"day": x, "temperature": 20 * np.sin(x)})
    chart = sdata.chart(t)
    chart.draw_lines(x="day", y="temperature", colour_changes_with="temperature")
    chart.use_colour_scale("blue", "red", steps=[-40, 0, 40])
    lines = [c for c in draw(chart).ax.collections if isinstance(c, LineCollection)][0]
    assert isinstance(lines.norm, mcolors.BoundaryNorm) and list(lines.norm.boundaries) == [-40, 0, 40]


def test_filled_steps_down_to_a_level():
    """Stairs Demo: fill_between(step="post") down to down_to=, as stairs(fill=True, baseline=)."""
    t = pd.DataFrame({"bin": [0, 1, 2, 3, 4], "count": [3, 5, 2, 6, 4]})
    chart = sdata.chart(t)
    chart.draw_area(x="bin", y="count", joined_by="steps", down_to=1)
    ax = draw(chart).ax
    assert ax.lines[0].get_drawstyle() == "steps-post"
    fill = ax.collections[0]
    lows = fill.get_paths()[0].vertices[:, 1]
    assert lows.min() == pytest.approx(1)
    with pytest.raises(SimplydataError, match="down_to"):
        sdata.chart(t.assign(g=list("aabba"))).draw_area(x="bin", y="count", colour="g", stacked=True, down_to=1)


def test_band_lying_on_its_side():
    """Fill the area between two vertical lines: draw_band(y=...) is fill_betweenx."""
    t = pd.DataFrame({"depth": [0, 1, 2, 3], "lowest": [1, 2, 2, 3], "highest": [2, 4, 3, 5]})
    chart = sdata.chart(t)
    chart.draw_band(y="depth", between=["lowest", "highest"])
    ax = draw(chart).ax
    own = Figure().add_subplot().fill_betweenx([0, 1, 2, 3], [1, 2, 2, 3], [2, 4, 3, 5])
    assert np.allclose(ax.collections[0].get_paths()[0].vertices, own.get_paths()[0].vertices)
    assert ax.get_ylabel() == "depth"


def test_streamgraph_and_piles_around_the_middle():
    """Stackplots and streamgraphs: stackplot(baseline="sym") and baseline="weighted_wiggle"."""
    g = sdata.get_example("growth").as_pandas()
    for value, baseline in (("around the middle", "sym"), ("stream", "weighted_wiggle")):
        chart = sdata.chart(g)
        chart.draw_area(x="year", y="population", colour="country", stacked=value)
        ctx = draw(chart)
        wide = ctx.store["area_table"]
        own = Figure().add_subplot().stackplot(list(wide.index), *[wide[c].fillna(0) for c in wide.columns],
                                               baseline=baseline)
        assert np.allclose(ctx.ax.collections[0].get_paths()[0].vertices, own[0].get_paths()[0].vertices)
    with pytest.raises(SimplydataError, match="stream"):
        sdata.chart(g).draw_area(x="year", y="population", colour="country", stacked="wiggle")


def test_names_on_the_tips_of_sticks():
    """Timeline with lines dates and text: write_names_on_dots after draw_sticks (it stopped before)."""
    t = pd.DataFrame({"date": [1, 3, 5, 8], "height": [1, -2, 3, -1], "release": ["a", "b", "c", "d"]})
    chart = sdata.chart(t)
    chart.draw_sticks(x="date", y="height")
    chart.write_names_on_dots("release")
    ax = draw(chart).ax
    names = {t.get_text(): t.xy for t in ax.texts}
    assert set(names) == {"a", "b", "c", "d"}
    assert names["c"] == (5, 3)


def test_shade_where_a_condition_holds():
    """Shade regions defined by a logical mask using fill_between(where=, transform=get_xaxis_transform())."""
    t = pd.DataFrame({"day": range(10), "flow": range(10), "rain": [0, 6, 7, 0, 0, 9, 0, 0, 0, 8]})
    chart = sdata.chart(t)
    chart.draw_lines(x="day", y="flow")
    chart.shade_where("rain > 5")
    ctx = draw(chart)
    xs, holds, shape = ctx.store["shaded_where"]
    assert list(holds) == list(t["rain"] > 5)
    heights = np.unique(np.round(shape.get_paths()[0].vertices[:, 1], 9))
    assert set(heights) <= {0.0, 1.0}  # from the bottom to the top of the chart (axes coordinates)
    with pytest.raises(SimplydataError):
        sdata.chart(t).shade_where("no_such_column > 5")


def test_break_the_line_at_empty_values():
    """Plotting masked and NaN values: the line keeps NaN, so it breaks (seaborn joined across before)."""
    t = pd.DataFrame({"day": range(10), "oxygen": [1, 2, np.nan, np.nan, 5, 6, 7, np.nan, 9, 10]})
    chart = sdata.chart(t)
    chart.draw_lines(x="day", y="oxygen", empty_cells="break the line")
    line = draw(chart).ax.lines[0]
    assert int(np.isnan(np.asarray(line.get_ydata(), dtype=float)).sum()) == 3
    plain = sdata.chart(t)
    plain.draw_lines(x="day", y="oxygen")
    assert not np.isnan(np.asarray(draw(plain).ax.lines[0].get_ydata(), dtype=float)).any()  # "leave out" joins


def test_names_at_the_end_of_lines(weather):
    """Stock prices over 32 years: each name at the last point of its line, in its colour, and no legend."""
    chart = sdata.chart(weather)
    chart.draw_lines(x="month_number", y="temperature", colour="city")
    chart.write_names_at_end_of_lines()
    ax = draw(chart).ax
    assert ax.get_legend() is None
    texts = {t.get_text(): t for t in ax.texts}
    assert set(texts) == set(weather["city"].unique())
    for city, text in texts.items():
        last = weather[weather.city == city].groupby("month_number")["temperature"].mean()
        assert text.xy == (last.index[-1], pytest.approx(last.iloc[-1]))
    with pytest.raises(SimplydataError, match="colour="):
        plain = sdata.chart(weather)
        plain.draw_lines(x="month_number", y="temperature")
        plain.write_names_at_end_of_lines()


def test_shade_where_shades_halfway_to_the_neighbours():
    """Each x where the condition holds is shaded halfway to its neighbours, so a single day shows; before, the band
    ran only from the first to the last x of each stretch, and a single day (5, and 9 at the end) had no width."""
    t = pd.DataFrame({"day": range(10), "flow": range(10), "rain": [0, 6, 7, 0, 0, 9, 0, 0, 0, 8]})
    chart = sdata.chart(t)
    chart.draw_lines(x="day", y="flow")
    chart.shade_where("rain > 5")
    shape = draw(chart).store["shaded_where"][2]
    stretches = sorted((p.vertices[:, 0].min(), p.vertices[:, 0].max()) for p in shape.get_paths())
    assert stretches == [(0.5, 2.5), (4.5, 5.5), (8.5, 9.0)]
    dates = t.assign(day=pd.date_range("2026-01-01", periods=10))
    chart = sdata.chart(dates)
    chart.draw_lines(x="day", y="flow")
    chart.shade_where("rain > 5")
    shape = draw(chart).store["shaded_where"][2]
    widths = sorted(p.vertices[:, 0].max() - p.vertices[:, 0].min() for p in shape.get_paths())
    assert widths == pytest.approx([0.5, 1.0, 2.0])  # in days
    nothing = sdata.chart(t)
    nothing.draw_lines(x="day", y="flow")
    nothing.shade_where("rain > 50")
    assert not any(len(p.vertices) for p in draw(nothing).store["shaded_where"][2].get_paths())


# ====================================================================== K: the hat graph
def test_hat_graph():
    """Hat graph: bar(first) and bar(second - first, bottom=first, fill=False)."""
    t = pd.DataFrame({"question": list("abcabc"), "year": [2020] * 3 + [2021] * 3, "score": [3, 4, 5, 4, 3, 6]})
    chart = sdata.chart(t)
    chart.draw_bars(x="question", y="score", colour="year", drawn_as="hats")
    first, hats, _ = draw(chart).store["hat_bars"]
    assert [p.get_height() for p in first] == [3, 4, 5]
    assert [(p.get_y(), p.get_height()) for p in hats] == [(3, 1), (4, -1), (5, 1)]
    assert not hats[0].get_fill()
    with pytest.raises(SimplydataError, match="two groups"):
        sdata.chart(t.assign(year=[1, 2, 3] * 2)).draw_bars(x="question", y="score", colour="year", drawn_as="hats")


# ====================================================================== G: error bars
@pytest.fixture
def measured():
    return pd.DataFrame({"age": [1, 2, 3, 4, 5, 6], "height": [2, 3, 4, 3, 5, 6], "height error": [.3] * 6,
                         "age error": [.2] * 6, "below": [.1] * 6, "above": [.5] * 6,
                         "limit side": ["down", "", "up", "", "down", ""]})


def _bar_segments(ax):
    return [seg for c in ax.collections if isinstance(c, LineCollection) for seg in c.get_segments()]


def test_error_bars_along_x(measured):
    """Different ways of specifying error bars: xerr= from column_x=."""
    chart = sdata.chart(measured)
    chart.draw_dots(x="age", y="height")
    chart.draw_error_bars(column="height error", column_x="age error")
    segments = _bar_segments(draw(chart).ax)
    widths = sorted({round(abs(s[1][0] - s[0][0]), 6) for s in segments})
    assert 0.4 in widths  # 2 x 0.2 along x


def test_error_bars_of_two_sizes_from_two_columns(measured):
    """Different ways of specifying error bars: yerr=[below, above] (two column names were read as two sizes)."""
    chart = sdata.chart(measured)
    chart.draw_dots(x="age", y="height")
    chart.draw_error_bars(column=["below", "above"])
    seg = _bar_segments(draw(chart).ax)[0]
    assert sorted(seg[:, 1]) == pytest.approx([2 - 0.1, 2 + 0.5])


def test_error_bar_on_every_nth_point(measured):
    """Errorbar subsampling: errorevery=."""
    chart = sdata.chart(measured)
    chart.draw_dots(x="age", y="height")
    chart.draw_error_bars(column="height error", every=2)
    assert len(_bar_segments(draw(chart).ax)) == 3


def test_limit_arrows(measured):
    """Errorbar limit selection: uplims= for "down" (at most this), lolims= for "up", per row from a column."""
    chart = sdata.chart(measured)
    chart.draw_dots(x="age", y="height")
    chart.draw_error_bars(column="height error", with_arrow="limit side")
    bars = draw(chart).store["error_bars"][0]
    assert list(bars["down"]) == [True, False, False, False, True, False]
    assert list(bars["up"]) == [False, False, True, False, False, False]
    chart = sdata.chart(measured)
    chart.draw_dots(x="age", y="height")
    chart.draw_error_bars(column="height error", with_arrow="down")
    ax = draw(chart).ax
    own = Figure().add_subplot().errorbar(measured["age"], measured["height"], yerr=measured["height error"],
                                          uplims=True)
    assert [m.get_marker() for m in own.lines[1]] == [ln.get_marker() for ln in ax.lines if ln.get_marker()
                                                       not in ("None", None, "o")][:len(own.lines[1])]
    with pytest.raises(SimplydataError, match="with_arrow"):
        sdata.chart(measured).draw_error_bars(column="height error", with_arrow="sideways")


def test_error_rectangles(measured):
    """Create boxes from error bars using PatchCollection: Rectangle((x - xe, y - ye), 2 xe, 2 ye)."""
    chart = sdata.chart(measured)
    chart.draw_dots(x="age", y="height")
    chart.draw_error_bars(column="height error", column_x="age error", drawn_as="rectangles")
    boxes = [c for c in draw(chart).ax.collections if isinstance(c, PatchCollection)][0]
    first = boxes.get_paths()[0].vertices
    assert first[:, 0].min() == pytest.approx(0.8) and first[:, 1].max() == pytest.approx(2.3)
    with pytest.raises(SimplydataError, match="column_x"):
        sdata.chart(measured).draw_error_bars(column="height error", drawn_as="rectangles")


def test_error_bars_on_a_polar_chart():
    """Error bar rendering on polar axis: draw_error_bars after draw_polar (it stopped before)."""
    t = pd.DataFrame({"direction": [0, 90, 180, 270], "speed": [3, 4, 5, 2], "error": [.5, .3, .4, .2]})
    chart = sdata.chart(t)
    chart.draw_polar(angle="direction", distance="speed")
    chart.draw_error_bars(column="error")
    seg = _bar_segments(draw(chart).ax)[1]
    assert seg[0][0] == pytest.approx(np.pi / 2)  # 90 degrees, in matplotlib's radians
    assert sorted(seg[:, 1]) == pytest.approx([3.7, 4.3])


# ====================================================================== I: spectra
def test_angle_and_phase_spectrum(sensor):
    """Spectrum representations: matplotlib angle_spectrum / phase_spectrum (window_none), in degrees."""
    from matplotlib import mlab

    t = sdata.table(sensor)
    for show, func in (("angle", mlab.angle_spectrum), ("phase", mlab.phase_spectrum)):
        got = t.find_spectrum_of("signal", sorted_by="time", show=show).as_pandas()
        own, freqs = func(sensor.sort_values("time")["signal"].to_numpy(), Fs=200.0, window=mlab.window_none)
        assert np.allclose(got["frequency"], freqs)
        assert np.allclose(got[show], np.degrees(own))
    chart = sdata.chart(sensor)
    chart.draw_spectrum("signal", sorted_by="time", show="angle")
    ax = draw(chart).ax
    assert ax.get_yscale() == "linear" and ax.get_ylabel() == "angle"


def test_cross_power_and_coherence_of_two_columns(sensor):
    """Cross spectral density / Plotting the coherence of two signals: SciPy csd and coherence, as matplotlib's
    csd and cohere (Welch); the coherence is the same as numbers.find_coherence_with."""
    from scipy import signal

    ordered = sensor.sort_values("time")
    a, b = ordered["signal"].to_numpy(), ordered["vibration"].to_numpy()
    piece = 256 if a.size >= 256 * 4.5 else int(a.size // 4.5)
    chart = sdata.chart(sensor)
    chart.draw_spectrum("signal", "vibration", sorted_by="time", show="cross power")
    line = draw(chart).ax.lines[0]
    f, pxy = signal.csd(a, b, fs=200.0, nperseg=piece, noverlap=piece // 2)
    assert np.allclose(line.get_ydata(), np.abs(pxy)[f > 0])
    chart = sdata.chart(sensor)
    chart.draw_spectrum("signal", "vibration", sorted_by="time", show="follow each other")
    line = draw(chart).ax.lines[0]
    own = sdata.number_list(a).find_coherence_with(b, time_step=0.005).as_pandas()
    assert np.allclose(line.get_ydata(), own["coherence"][own["frequency"] > 0])
    with pytest.raises(SimplydataError, match="two columns"):
        sdata.chart(sensor).draw_spectrum("signal", sorted_by="time", show="coherence")
