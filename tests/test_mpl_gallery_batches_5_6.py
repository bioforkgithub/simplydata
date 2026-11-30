"""matplotlib gallery, batches 5 and 6 (names approved by Manish 2026-11-29; design_evidence_private/
mpl_batches_5_6_names_2026-11-29.md): 3D charts, triangle meshes, vector fields (flow arrows) and specialty charts.

Each test draws one job of a gallery example with simplydata words and checks the drawn matplotlib objects (data,
not pixels) against what matplotlib itself gives for the same job. Every test of a new word, option or behaviour
fails on the code before these batches (68d935e: the word or option did not exist, the job stopped with an error,
or drew something else). Two jobs already worked and are tested here only so they keep working: log scales on x and
y of a 3D chart, and a surface through scattered points (said at their tests).
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest
from matplotlib.collections import LineCollection, PatchCollection, PolyCollection
from matplotlib.figure import Figure
from mpl_toolkits.mplot3d.art3d import Line3DCollection, Poly3DCollection

import simplydata as sdata
from simplydata import SimplydataError


def draw(chart):
    """Draw a chart's panel steps and return the drawing context (ax, store, last)."""
    fig = Figure()
    ax = fig.add_subplot(projection=chart._settings["projection"])
    return chart._draw_panel(fig, ax)


@pytest.fixture
def hill():
    g = np.linspace(-2, 2, 12)
    x, y = np.meshgrid(g, g)
    return pd.DataFrame({"x": x.ravel(), "y": y.ravel(), "z": (np.exp(-x ** 2 - y ** 2) * 3).ravel()})


@pytest.fixture
def scattered():
    rng = np.random.default_rng(1)
    t = pd.DataFrame({"x": rng.uniform(-2, 2, 40), "y": rng.uniform(-2, 2, 40)})
    t["z"] = np.exp(-t.x ** 2 - t.y ** 2)
    return t


@pytest.fixture
def field():
    gx, gy = np.meshgrid(np.arange(0, 2.2, 0.4), np.arange(0, 2.2, 0.4))
    t = pd.DataFrame({"east": gx.ravel(), "north": gy.ravel()})
    t["u"] = np.cos(t.east) * t.north
    t["v"] = np.sin(t.east) * t.north
    return t


def _levels(cs):
    return np.asarray(cs.levels, dtype=float)


# ====================================================================== R: 3D
def test_contour_3d_lines_at_their_height_as_matplotlib(hill):
    """Plot contour (level) curves in 3D: Axes3D.contour on the same grid gives the same levels and lines."""
    ctx = draw(sdata.chart(hill).draw_contour_3d(x="x", y="y", z="z", filled=False))
    ours = [c for c in ctx.ax.collections if hasattr(c, "levels")][0]
    fig = Figure()
    ax = fig.add_subplot(projection="3d")
    wide = hill.pivot(index="y", columns="x", values="z")
    gx, gy = np.meshgrid(wide.columns, wide.index)
    theirs = ax.contour(gx, gy, wide.to_numpy(), levels=10, cmap="viridis")
    assert np.allclose(_levels(ours), _levels(theirs))
    assert sum(len(p) for p in ours.get_paths()) == sum(len(p) for p in theirs.get_paths())
    assert ctx.ax.name == "3d" and ctx.store["colour_bar"] is not None


def test_contour_3d_filled_is_the_normal_and_scattered_points_use_triangles(hill, scattered):
    """Filled contours in 3D (R3) and Triangular 3D contour plot (D5): contourf on a grid, tricontour on points."""
    filled = draw(sdata.chart(hill).draw_contour_3d(x="x", y="y", z="z"))
    assert [c for c in filled.ax.collections if hasattr(c, "levels")][0].filled
    ctx = draw(sdata.chart(scattered).draw_contour_3d(x="x", y="y", z="z", filled=False))
    ours = [c for c in ctx.ax.collections if hasattr(c, "levels")][0]
    fig = Figure()
    theirs = fig.add_subplot(projection="3d").tricontour(scattered.x, scattered.y, scattered.z, levels=10)
    assert np.allclose(_levels(ours), _levels(theirs))


def test_contour_3d_ribbons_need_lines(hill):
    """Contours with extend3d=True: the ribbons are drawn as 3D faces (Poly3DCollection), lines are not."""
    ctx = draw(sdata.chart(hill).draw_contour_3d(x="x", y="y", z="z", filled=False, drawn_as="ribbons"))
    assert any(isinstance(c, Poly3DCollection) for c in ctx.ax.collections)
    with pytest.raises(SimplydataError, match="filled=False"):
        sdata.chart(hill).draw_contour_3d(x="x", y="y", z="z", drawn_as="ribbons")


def _wall_sets(ax):
    return [c for c in ax.collections if hasattr(c, "levels")]


def test_height_lines_on_the_floor_and_walls(hill):
    """Project contour profiles onto a graph: contour with zdir z (floor), x (smallest x) and y (largest y)."""
    ctx = draw(sdata.chart(hill).draw_surface(x="x", y="y", z="z", with_height_lines="floor and walls"))
    sets = _wall_sets(ctx.ax)
    assert len(sets) == 3 and not any(s.filled for s in sets)
    walls = draw(sdata.chart(hill).draw_surface(x="x", y="y", z="z", with_height_lines="walls"))
    assert len(_wall_sets(walls.ax)) == 2
    same = draw(sdata.chart(hill).draw_surface(x="x", y="y", z="z", with_height_lines="floor"))
    assert len(_wall_sets(same.ax)) == 1
    with pytest.raises(SimplydataError, match="floor and walls"):
        sdata.chart(hill).draw_surface(x="x", y="y", z="z", with_height_lines="ceiling")


def test_height_bands_on_the_floor_and_walls(hill):
    """Project filled contour onto a graph: contourf with the same places."""
    ctx = draw(sdata.chart(hill).draw_surface(x="x", y="y", z="z", as_wires=True, with_height_bands="floor and walls"))
    sets = _wall_sets(ctx.ax)
    assert len(sets) == 3 and all(s.filled for s in sets)


def test_a_number_puts_flat_data_on_a_wall():
    """Plot 2D data on 3D plot: plot(x, y, zs=0, zdir="z") draws every point at z = 0."""
    t = pd.DataFrame({"time": np.linspace(0, 10, 20), "signal": np.sin(np.linspace(0, 10, 20))})
    ctx = draw(sdata.chart(t).draw_lines_3d(x="time", y="signal", z=0))
    xs, ys, zs = ctx.ax.get_lines()[0].get_data_3d()
    assert np.allclose(zs, 0) and np.allclose(xs, t.time) and np.allclose(ys, t.signal)
    marks = sdata.get_example("marks").as_pandas()
    ctx = draw(sdata.chart(marks).draw_dots_3d(x="hours", y=0, z="marks"))
    assert np.allclose(np.asarray(ctx.ax.collections[0]._offsets3d[1], dtype=float), 0)
    with pytest.raises(SimplydataError, match="one number"):
        sdata.chart(t).draw_lines_3d(x="time", y=1, z=0)


def test_flat_bars_one_behind_the_other():
    """Create 2D bar graphs in different planes: ax.bar(xs, heights, zs=k, zdir="y") for each city."""
    weather = sdata.get_example("weather").as_pandas()
    ctx = draw(sdata.chart(weather).draw_bars_3d(x="month", y="city", z="rain", drawn_as="flat bars"))
    faces = [p for p in ctx.ax.patches]
    assert len(faces) == len(weather)
    heights = sorted(round(float(np.max(np.asarray(p._segment3d)[:, 2])), 9) for p in faces)
    assert heights == sorted(round(v, 9) for v in weather.rain)
    assert len({tuple(p.get_facecolor()) for p in faces}) == weather.city.nunique()


def test_histogram_of_two_columns_as_3d_bars():
    """Create 3D histogram of 2D data: np.histogram2d gives the bar heights."""
    marks = sdata.get_example("marks").as_pandas()
    ctx = draw(sdata.chart(marks).draw_bars_3d(x="hours", y="marks", with_bins=5))
    counts, _, _ = np.histogram2d(marks.hours, marks.marks, bins=5)
    assert np.array_equal(ctx.store["histogram_3d"][0], counts)
    assert ctx.ax.get_zlabel() == "count"
    with pytest.raises(SimplydataError, match="no z="):
        sdata.chart(marks).draw_bars_3d(x="hours", y="marks", z="height", with_bins=5)


def test_look_from_far_away_has_no_perspective(hill):
    """3D plot projection types: set_proj_type("ortho")."""
    chart = sdata.chart(hill).draw_surface(x="x", y="y", z="z").look_from(height=20, around=30, from_far_away=True)
    assert draw(chart).ax._focal_length == np.inf
    assert draw(sdata.chart(hill).draw_surface(x="x", y="y", z="z").look_from()).ax._focal_length == 1


def test_log_scale_z_with_plain_numbers(hill):
    """Scales on 3D: set_zscale("log"); the numbers are written plainly."""
    pos = hill.assign(z=hill.z * 100 + 1)
    chart = sdata.chart(pos).draw_dots_3d(x="x", y="y", z="z").use_log_scale_z()
    fig = chart.as_matplotlib()
    ax = fig.axes[0]
    assert ax.get_zscale() == "log"
    labels = [t.get_text() for t in ax.zaxis.get_ticklabels() if t.get_text()]
    assert labels and all("10^" not in s and "times" not in s and "×" not in s for s in labels)
    with pytest.raises(SimplydataError, match="zero or negative"):
        sdata.chart(hill.assign(z=hill.z - 1)).draw_dots_3d(x="x", y="y", z="z").use_log_scale_z().as_matplotlib()
    assert sdata.chart(hill).draw_dots_3d(x="x", y="y", z="z").use_log_scale_z(
        through_zero=True).as_matplotlib().axes[0].get_zscale() == "symlog"


def test_log_scale_x_on_3d_writes_plain_numbers(hill):
    """Bug fix: a 3D log axis read "2 x 10^0, 3 x 10^0"; now 2, 3 (the log scale itself already worked)."""
    pos = hill.assign(x=hill.x + 4, y=hill.y + 4, z=hill.z * 100 + 1)
    fig = sdata.chart(pos).draw_dots_3d(x="x", y="y", z="z").use_log_scale_x().as_matplotlib()
    fig.canvas.draw()
    ax = fig.axes[0]
    assert ax.get_xscale() == "log"
    shown = [t.get_text() for t in ax.xaxis.get_ticklabels(which="both") if t.get_text()]
    assert shown and all("times" not in s and "{" not in s and "^" not in s for s in shown), shown
    assert "2" in shown and "3" in shown


def test_log_scale_y_on_3d_still_works(hill):
    """Already worked before these batches (tested so it keeps working)."""
    pos = hill.assign(y=hill.y + 4)
    assert sdata.chart(pos).draw_surface(x="x", y="y", z="z").use_log_scale_y().as_matplotlib().axes[0] \
        .get_yscale() == "log"


def test_sticks_3d_as_matplotlib_stem():
    """3D stem: Axes3D.stem gives a stick from 0 to each value."""
    stations = sdata.get_example("stations").as_pandas()
    ctx = draw(sdata.chart(stations).draw_sticks_3d(x="east", y="north", z="zinc"))
    sticks = [c for c in ctx.ax.collections if isinstance(c, Line3DCollection)][0]
    tops = sorted(max(seg[0][2], seg[1][2]) for seg in sticks._segments3d)
    assert np.allclose(tops, sorted(stations.zinc))
    assert all(min(seg[0][2], seg[1][2]) == 0 for seg in sticks._segments3d)


def test_surface_in_one_colour(hill):
    """3D surface (solid color): plot_surface(color=) and no colour bar."""
    ctx = draw(sdata.chart(hill).draw_surface(x="x", y="y", z="z", colour="steelblue"))
    surf = [c for c in ctx.ax.collections if isinstance(c, Poly3DCollection)][0]
    assert surf.get_array() is None
    assert "colour_bar" not in ctx.store
    with pytest.raises(SimplydataError, match="one colour name"):
        sdata.chart(hill).draw_surface(x="x", y="y", z="z", colour="z")


def test_note_in_3d_goes_to_x_y_z(hill):
    """Text annotations in 3D: Axes3D.text(x, y, z). Bug fix: without z= the note was drawn at a wrong place."""
    ctx = draw(sdata.chart(hill).draw_surface(x="x", y="y", z="z").write_note("top", x=0, y=0, z=3))
    note = [t for t in ctx.ax.texts if t.get_text() == "top"][0]
    assert (note._x, note._y, note._z) == (0.0, 0.0, 3.0)
    with pytest.raises(SimplydataError, match="z="):
        sdata.chart(hill).draw_surface(x="x", y="y", z="z").write_note("top", x=0, y=0)
    with pytest.raises(SimplydataError, match="z="):
        sdata.chart(hill).write_note("top", x=0, y=0).draw_surface(x="x", y="y", z="z").as_matplotlib()
    with pytest.raises(SimplydataError, match="flat"):
        sdata.chart(hill).draw_dots(x="x", y="y").write_note("top", x=0, y=0, z=1).as_matplotlib()


def test_note_at_a_fixed_place_on_a_3d_chart(hill):
    """Bug fix: write_note(where=) on a 3D chart stopped with a library error (Axes3D.text needs x, y, z)."""
    ctx = draw(sdata.chart(hill).draw_surface(x="x", y="y", z="z").write_note("n = 144", where="top left"))
    assert [t for t in ctx.ax.texts if t.get_text() == "n = 144"]


def test_note_across_a_3d_chart(hill):
    """write_note(across_chart=True) of batches 3-4 on a 3D chart of batches 5-6: a 2D text over the 3D box."""
    ctx = draw(sdata.chart(hill).draw_surface(x="x", y="y", z="z").write_note("DRAFT", across_chart=True))
    note = [t for t in ctx.ax.texts if t.get_text() == "DRAFT"][0]
    assert note.get_rotation() == 30 and note.get_alpha() == 0.3
    with pytest.raises(SimplydataError, match="across_chart"):
        sdata.chart(hill).draw_surface(x="x", y="y", z="z").write_note("DRAFT", x=0, y=0, z=1, across_chart=True)


def test_cubes_in_a_grid_as_matplotlib_voxels():
    """3D voxel plot: Axes3D.voxels(filled): one cube per row, one colour per group."""
    t = pd.DataFrame({"i": [1, 2, 2, 3], "j": [1, 1, 2, 3], "k": [1, 1, 1, 2], "kind": ["a", "b", "b", "a"]})
    ctx = draw(sdata.chart(t).draw_cubes_3d(x="i", y="j", z="k", colour="kind"))
    filled, low = ctx.store["cubes"]
    assert filled.sum() == 4 and tuple(low) == (1, 1, 1)
    fig = Figure()
    shape = np.zeros((3, 3, 2), dtype=bool)
    shape[t.i - 1, t.j - 1, t.k - 1] = True
    theirs = fig.add_subplot(projection="3d").voxels(shape)
    assert len([c for c in ctx.ax.collections if isinstance(c, Poly3DCollection)]) == len(theirs)
    with pytest.raises(SimplydataError, match="whole numbers"):
        sdata.chart(t.assign(i=t.i + 0.5)).draw_cubes_3d(x="i", y="j", z="k")


def test_a_block_with_three_directions_draws_cubes():
    """3D voxel plot from a block: a cube for every cell that is not 0 (block.start_chart() refused three
    directions before)."""
    values = np.zeros((4, 4, 4))
    values[0, 0, 0] = values[1, 2, 3] = values[3, 3, 3] = 1
    block = sdata.number_block(values.tolist())
    ctx = draw(block.start_chart().draw_cubes_3d())
    assert ctx.store["cubes"][0].sum() == 3


def test_outside_faces_of_a_box():
    """3D box surface plot: contourf on the three faces seen (zdir z at the top, y at the front, x at the right)."""
    idx = np.indices((4, 4, 4)).reshape(3, -1)
    t = pd.DataFrame({"i": idx[0], "j": idx[1], "k": idx[2]})
    t["value"] = t.i + 2 * t.j + 3 * t.k
    ctx = draw(sdata.chart(t).draw_cubes_3d(x="i", y="j", z="k", colour="value", drawn_as="outside faces"))
    sets = [c for c in ctx.ax.collections if hasattr(c, "levels")]
    assert len(sets) == 3 and all(s.filled for s in sets)
    with pytest.raises(SimplydataError, match="colour="):
        sdata.chart(t).draw_cubes_3d(x="i", y="j", z="k", drawn_as="outside faces").as_matplotlib()


def test_band_between_two_3d_lines():
    """Fill between 3D lines: Axes3D.fill_between(x1, y1, z1, x2, y2, z2)."""
    a = np.linspace(0, 6, 20)
    t = pd.DataFrame({"x": np.r_[np.cos(a), 2 * np.cos(a)], "y": np.r_[np.sin(a), 2 * np.sin(a)],
                      "z": np.r_[a, a] / 6, "edge": ["in"] * 20 + ["out"] * 20})
    ctx = draw(sdata.chart(t).draw_lines_3d(x="x", y="y", z="z", colour="edge", with_band_between=True))
    band = [c for c in ctx.ax.collections if isinstance(c, Poly3DCollection)]
    assert len(band) == 1 and len(ctx.ax.get_lines()) == 2
    with pytest.raises(SimplydataError, match="two groups"):
        sdata.chart(t).draw_lines_3d(x="x", y="y", z="z", with_band_between=True)


def test_lines_filled_down_to_the_floor():
    """Fill under 3D line graphs: fill_between(x, y, z, x, y, 0) for each group (down_to= changes the level)."""
    t = pd.DataFrame({"w": np.tile(np.linspace(0, 1, 10), 3), "s": np.repeat([1, 2, 3], 10)})
    t["i"] = np.sin(t.w * 3) + t.s
    ctx = draw(sdata.chart(t).draw_lines_3d(x="w", y="s", z="i", colour="s", filled_down=True, down_to=0.5))
    fills = [c for c in ctx.ax.collections if isinstance(c, Poly3DCollection)]
    assert len(fills) == 3
    lowest = min(float(np.nanmin(np.asarray(f._faces, dtype=float)[..., 2])) for f in fills)
    assert np.isclose(lowest, 0.5)
    with pytest.raises(SimplydataError, match="filled_down=True"):
        sdata.chart(t).draw_lines_3d(x="w", y="s", z="i", down_to=0)


def test_wires_one_way_only(hill):
    """3D wireframe plots in one direction: plot_wireframe(ccount=0) draws only the lines along x."""
    both = draw(sdata.chart(hill).draw_surface(x="x", y="y", z="z", as_wires=True))
    one = draw(sdata.chart(hill).draw_surface(x="x", y="y", z="z", as_wires="along x"))
    n_both = len([c for c in both.ax.collections if isinstance(c, Line3DCollection)][0]._segments3d)
    lines = [c for c in one.ax.collections if isinstance(c, Line3DCollection)][0]._segments3d
    assert len(lines) == 12 and n_both == 24
    assert all(np.allclose(np.asarray(seg)[:, 1], np.asarray(seg)[0, 1]) for seg in lines)  # y stays: along x


def test_error_bars_in_3d():
    """3D errorbars: Axes3D.errorbar(zerr=) with the sizes from a column (approved in batch 1-2 as column_z=)."""
    t = pd.DataFrame({"x": [1.0, 2, 3], "y": [1.0, 2, 1], "depth": [5.0, 6, 7], "err": [0.5, 1.0, 0.25]})
    ctx = draw(sdata.chart(t).draw_dots_3d(x="x", y="y", z="depth").draw_error_bars(column_z="err"))
    bars = [c for c in ctx.ax.collections if isinstance(c, Line3DCollection)]
    spans = sorted(round(abs(s[1][2] - s[0][2]), 9) for b in bars for s in b._segments3d if s[0][2] != s[1][2])
    assert spans == [0.5, 1.0, 2.0]
    with pytest.raises(SimplydataError, match="column_z="):
        sdata.chart(t).draw_dots_3d(x="x", y="y", z="depth").draw_error_bars(column="err")


# ====================================================================== D: triangle meshes
def test_triangles_between_points_are_matplotlibs_delaunay():
    """Triplot Demo: Triangulation(x, y) and triplot; the same triangles as table.find_triangles_between_points."""
    from matplotlib.tri import Triangulation

    stations = sdata.get_example("stations").as_pandas()
    ctx = draw(sdata.chart(stations).draw_triangles_between_points(x="east", y="north"))
    edges = ctx.ax.get_lines()[0]
    theirs = Triangulation(stations.east, stations.north)
    fig = Figure()
    expect = fig.add_subplot().triplot(theirs)[0]
    assert np.allclose(np.nan_to_num(edges.get_xydata()), np.nan_to_num(expect.get_xydata()))


def test_triangles_from_the_table_word_and_coloured():
    """Tripcolor Demo: tripcolor(shading="flat") by a column, "gouraud" with smoothed=True."""
    from matplotlib.collections import TriMesh

    stations = sdata.get_example("stations")
    tris = stations.find_triangles_between_points(x="east", y="north")
    ctx = draw(sdata.chart(stations).draw_triangles_between_points(x="east", y="north", triangles_from=tris,
                                                                   colour="zinc"))
    mesh = [c for c in ctx.ax.collections if isinstance(c, PolyCollection)][0]
    assert len(mesh.get_paths()) == len(tris.as_pandas())
    smooth = draw(sdata.chart(stations).draw_triangles_between_points(x="east", y="north", colour="zinc",
                                                                      smoothed=True))
    assert any(isinstance(c, TriMesh) for c in smooth.ax.collections)
    with pytest.raises(SimplydataError, match="colour="):
        sdata.chart(stations).draw_triangles_between_points(x="east", y="north", smoothed=True)


def test_smoothed_contour_on_few_scattered_points(scattered):
    """Tricontour Smooth Delaunay: flat triangles masked, UniformTriRefiner(subdiv=3) with CubicTriInterpolator."""
    from matplotlib.tri import CubicTriInterpolator, TriAnalyzer, Triangulation, UniformTriRefiner

    ctx = draw(sdata.chart(scattered).draw_contour(x="x", y="y", z="z", smoothed=True, filled=False))
    tri = Triangulation(scattered.x, scattered.y)
    tri.set_mask(TriAnalyzer(tri).get_flat_tri_mask(min_circle_ratio=0.01))
    z = np.array(scattered.z, dtype=float)
    finer, values = UniformTriRefiner(tri).refine_field(z, subdiv=3, triinterpolator=CubicTriInterpolator(tri, z))
    assert np.allclose(np.sort(ctx.store["grid"][2].compressed()), np.sort(values))
    geom = draw(sdata.chart(scattered).draw_contour(x="x", y="y", z="z", smoothed="geom"))
    assert len(geom.store["grid"][2]) == len(values)
    with pytest.raises(SimplydataError, match="geom"):
        sdata.chart(scattered).draw_contour(x="x", y="y", z="z", smoothed="cubic")


def test_surface_through_scattered_points_still_works(scattered):
    """Triangular 3D surfaces (first example): already worked before these batches (tested so it keeps working)."""
    assert draw(sdata.chart(scattered).draw_surface(x="x", y="y", z="z")).ax.name == "3d"


def test_surface_triangles_from_two_other_columns():
    """More triangular 3D surfaces: Triangulation(u, v) then plot_trisurf(x, y, z, triangles=)."""
    from matplotlib.tri import Triangulation

    u, v = np.meshgrid(np.linspace(0, 2 * np.pi, 20), np.linspace(-0.5, 0.5, 5))
    t = pd.DataFrame({"angle": u.ravel(), "width": v.ravel()})
    t["x"] = (1 + 0.5 * t.width * np.cos(t.angle / 2)) * np.cos(t.angle)
    t["y"] = (1 + 0.5 * t.width * np.cos(t.angle / 2)) * np.sin(t.angle)
    t["z"] = 0.5 * t.width * np.sin(t.angle / 2)
    ctx = draw(sdata.chart(t).draw_surface(x="x", y="y", z="z", triangles_from=["angle", "width"]))
    surf = [c for c in ctx.ax.collections if isinstance(c, Poly3DCollection)][0]
    assert len(surf._faces) == len(Triangulation(t.angle, t.width).triangles)
    with pytest.raises(SimplydataError, match="two column names"):
        sdata.chart(t).draw_surface(x="x", y="y", z="z", triangles_from=["angle"])


# ====================================================================== A: vector fields
def _quiver(ax):
    from matplotlib.quiver import Quiver

    return [c for c in ax.collections if isinstance(c, Quiver)][0]


def test_flow_arrows_as_matplotlib_quiver(field):
    """Quiver Simple Demo: quiver(X, Y, U, V); x_part= and y_part= are other names."""
    ctx = draw(sdata.chart(field).draw_flow_arrows(x="east", y="north", part_x="u", part_y="v"))
    q = _quiver(ctx.ax)
    assert np.allclose(q.U, field.u) and np.allclose(q.V, field.v)
    assert np.allclose(q.get_offsets(), field[["east", "north"]].to_numpy())
    other = draw(sdata.chart(field).draw_flow_arrows(x="east", y="north", x_part="u", y_part="v"))
    assert np.allclose(_quiver(other.ax).U, field.u)


def test_flow_arrows_from_a_direction_and_speed():
    """Compass degrees, the way the flow goes: 90 is east (+x), 0 north (+y)."""
    t = pd.DataFrame({"x": [0.0, 1], "y": [0.0, 0], "dir": [90.0, 0], "speed": [2.0, 3]})
    q = _quiver(draw(sdata.chart(t).draw_flow_arrows(x="x", y="y", direction="dir", speed="speed")).ax)
    assert np.allclose(q.U, [2, 0], atol=1e-12) and np.allclose(q.V, [0, 3], atol=1e-12)


def test_legend_arrow_and_true_length(field):
    """Advanced quiver and quiverkey: quiverkey(Q, X, Y, U, label); quiver(angles="xy", scale_units="xy", scale=1)."""
    from matplotlib.quiver import QuiverKey

    ctx = draw(sdata.chart(field).draw_flow_arrows(x="east", y="north", part_x="u", part_y="v", legend_arrow=1,
                                                   unit="m/s", at_true_length=True))
    key = [a for a in ctx.ax.get_children() if isinstance(a, QuiverKey)][0]
    assert key.U == 1 and key.label == "1 m/s"
    q = _quiver(ctx.ax)
    assert q.scale == 1 and q.scale_units == "xy" and q.angles == "xy"
    with pytest.raises(SimplydataError, match="legend_arrow="):
        sdata.chart(field).draw_flow_arrows(x="east", y="north", part_x="u", part_y="v", unit="m/s")
    with pytest.raises(SimplydataError, match="no arrows"):
        sdata.chart(field).draw_flow_arrows(x="east", y="north", part_x="u", part_y="v", drawn_as="flow lines",
                                            legend_arrow=1)


def test_wind_barbs(field):
    """Wind barbs: barbs(X, Y, U, V); "barbs" is accepted too."""
    from matplotlib.quiver import Barbs

    for name in ("wind barbs", "barbs"):
        ctx = draw(sdata.chart(field).draw_flow_arrows(x="east", y="north", part_x="u", part_y="v", drawn_as=name))
        b = [c for c in ctx.ax.collections if isinstance(c, Barbs)][0]
        assert np.allclose(b.u, field.u) and np.allclose(b.v, field.v)


def test_flow_lines_coloured_by_speed(field):
    """Streamplot: streamplot(X, Y, U, V, color=speed) with a colour bar."""
    ctx = draw(sdata.chart(field).draw_flow_arrows(x="east", y="north", part_x="u", part_y="v",
                                                   drawn_as="flow lines", colour_changes_with="speed"))
    lines = [c for c in ctx.ax.collections if isinstance(c, LineCollection)]
    assert lines and lines[0].get_array() is not None
    assert ctx.store["colour_bar"].ax.get_ylabel() == "speed"


def test_arrows_up_the_slope_on_a_grid_and_on_scattered_points(scattered):
    """Trigradient Demo: the slope of the value, np.gradient on a grid, CubicTriInterpolator.gradient on points."""
    from matplotlib.tri import CubicTriInterpolator, Triangulation

    island = sdata.get_example("island").as_pandas()
    q = _quiver(draw(sdata.chart(island).draw_flow_arrows(x="east", y="north", slope_of="height")).ax)
    wide = island.pivot(index="north", columns="east", values="height")
    dy, dx = np.gradient(wide.to_numpy(float), wide.index.to_numpy(float), wide.columns.to_numpy(float))
    assert np.allclose(q.U, dx.ravel()) and np.allclose(q.V, dy.ravel())
    q2 = _quiver(draw(sdata.chart(scattered).draw_flow_arrows(x="x", y="y", slope_of="z")).ax)
    t = scattered.groupby(["x", "y"], as_index=False)["z"].mean()
    tri = Triangulation(t.x, t.y)
    gx, gy = CubicTriInterpolator(tri, np.array(t.z, dtype=float)).gradient(tri.x, tri.y)
    assert np.allclose(q2.U, gx) and np.allclose(q2.V, gy)


def test_flow_arrows_3d_as_matplotlib():
    """3D quiver plot: Axes3D.quiver(x, y, z, u, v, w) with arrows as long as their parts."""
    t = pd.DataFrame({"x": [0.0, 1], "y": [0.0, 1], "z": [0.0, 1], "u": [1.0, 0], "v": [0.0, 2], "w": [0.0, 0]})
    ctx = draw(sdata.chart(t).draw_flow_arrows_3d(x="x", y="y", z="z", part_x="u", part_y="v", part_z="w"))
    shafts = [c for c in ctx.ax.collections if isinstance(c, Line3DCollection)][0]._segments3d[:2]
    ends = [sorted(map(tuple, np.round(np.asarray(s, dtype=float), 9))) for s in shafts]
    assert ends == [[(0, 0, 0), (1, 0, 0)], [(1, 1, 1), (1, 3, 1)]]


def test_one_way_to_know_each_arrow(field):
    with pytest.raises(SimplydataError, match="one way"):
        sdata.chart(field).draw_flow_arrows(x="east", y="north", part_x="u", part_y="v", slope_of="u")
    with pytest.raises(SimplydataError, match="part_y="):
        sdata.chart(field).draw_flow_arrows(x="east", y="north", part_x="u")


# ====================================================================== S: specialty charts
def test_radar_chart_from_names_in_angle():
    """Radar chart: one spoke for each name, evenly spaced, a closed filled shape for each group."""
    t = pd.DataFrame({"skill": ["a", "b", "c", "d"] * 2, "score": [1, 2, 3, 4, 4, 3, 2, 1],
                      "player": ["P"] * 4 + ["Q"] * 4})
    ctx = draw(sdata.chart(t).draw_polar(angle="skill", distance="score", colour="player", drawn_as="area"))
    ax = ctx.ax
    assert [s.get_text() for s in ax.get_xticklabels()] == ["a", "b", "c", "d"]
    assert np.allclose(ax.get_xticks(), np.arange(4) * np.pi / 2)
    line = ax.get_lines()[0]
    assert np.allclose(line.get_xdata(), [0, np.pi / 2, np.pi, 3 * np.pi / 2, 0])
    assert np.allclose(line.get_ydata(), [1, 2, 3, 4, 1])
    assert len(ax.patches) == 2  # the filled shapes (Axes.fill)
    with pytest.raises(SimplydataError, match="names"):
        sdata.chart(t).draw_polar(angle="skill", distance="score", full_turn=360)


def test_radar_chart_drawn_as_lines_closes_the_loop_without_fill():
    """Radar chart (spec S1): with names in angle=, drawn_as="lines" closes each group's loop, with no fill."""
    t = pd.DataFrame({"skill": ["a", "b", "c", "d"] * 2, "score": [1, 2, 3, 4, 4, 3, 2, 1],
                      "player": ["P"] * 4 + ["Q"] * 4})
    ctx = draw(sdata.chart(t).draw_polar(angle="skill", distance="score", colour="player", drawn_as="lines"))
    ax = ctx.ax
    assert [s.get_text() for s in ax.get_xticklabels()] == ["a", "b", "c", "d"]
    lines = ax.get_lines()
    assert len(lines) == 2  # one closed line per group
    assert np.allclose(lines[0].get_xdata(), [0, np.pi / 2, np.pi, 3 * np.pi / 2, 0])
    assert np.allclose(lines[0].get_ydata(), [1, 2, 3, 4, 1])
    assert np.allclose(lines[1].get_ydata(), [4, 3, 2, 1, 4])
    assert len(ax.patches) == 0  # no filled shapes (that is drawn_as="area")
    assert [t.get_text() for t in ax.get_legend().get_texts()] == ["P", "Q"]


def test_radar_chart_drawn_as_bars_one_bar_per_spoke():
    """With names in angle=, drawn_as="bars" draws one bar per spoke; a name in two rows is refused plainly."""
    t = pd.DataFrame({"skill": ["a", "b", "c", "d"], "score": [1.0, 2, 3, 4]})
    ctx = draw(sdata.chart(t).draw_polar(angle="skill", distance="score", drawn_as="bars"))
    ax = ctx.ax
    bars = ax.patches
    assert len(bars) == 4
    assert np.allclose([b.get_height() for b in bars], [1, 2, 3, 4])
    assert np.allclose([b.get_width() for b in bars], 0.8 * np.pi / 2)  # 0.8 of the gap between spokes
    assert [s.get_text() for s in ax.get_xticklabels()] == ["a", "b", "c", "d"]
    two = pd.DataFrame({"skill": ["a", "b"] * 2, "score": [1, 2, 3, 4], "player": ["P", "P", "Q", "Q"]})
    with pytest.raises(SimplydataError, match="more than one row"):
        sdata.chart(two).draw_polar(angle="skill", distance="score", colour="player", drawn_as="bars")


def test_polar_drawn_as_values_are_one_tuple():
    """The values of draw_polar(drawn_as=) of batches 3-4 and 5-6 live in one place."""
    from simplydata.words import charts, gallery_3d_flow

    assert charts.POLAR_DRAWN_AS == ("dots", "lines", "bars", "area")
    assert not hasattr(gallery_3d_flow, "POLAR_DRAWN_AS")
    with pytest.raises(SimplydataError, match="drawn_as"):
        sdata.chart(pd.DataFrame({"a": [0.0, 90], "r": [1.0, 2]})).draw_polar(angle="a", distance="r",
                                                                                drawn_as="wedges")


def test_sankey_bands_as_matplotlib():
    """The Sankey class: one diagram for the place in the middle, the starts as bands in and the ends as bands out."""
    from matplotlib.sankey import Sankey

    flows = pd.DataFrame({"source": ["coal", "gas", "power", "power"], "use": ["power", "power", "homes", "lost"],
                          "kWh": [60.0, 40, 70, 30]})
    ctx = draw(sdata.chart(flows).draw_flow_bands(links_from="source", links_to="use", strength="kWh"))
    plan = ctx.store["flow_bands"]
    assert len(plan) == 1 and plan[0]["flows"] == [60.0, 40.0, -70.0, -30.0]
    fig = Figure()
    theirs = Sankey(ax=fig.add_subplot(), scale=1 / 100, unit="", format="%G", gap=0.25, offset=0.15).add(
        flows=[60, 40, -70, -30], labels=["coal", "gas", "homes", "lost"], orientations=[0, 1, 0, 1]).finish()
    ours_patch = [p for p in ctx.ax.patches][0]
    assert np.allclose(ours_patch.get_path().vertices, theirs[0].patch.get_path().vertices)
    texts = sorted(t.get_text() for t in ctx.ax.texts if t.get_text())
    assert "coal\n60" in texts and "lost\n30" in texts


def test_sankey_chain_and_a_flow_it_cannot_draw():
    """Long chain of connections: each place joined to the place it gets its flow from (prior=, connect=)."""
    chain = pd.DataFrame({"a": ["A", "A", "B", "B"], "b": ["B", "w", "C", "x"], "n": [10.0, 2, 7, 3]})
    ctx = draw(sdata.chart(chain).draw_flow_bands(links_from="a", links_to="b", strength="n"))
    plan = ctx.store["flow_bands"]
    assert [d["name"] for d in plan] == ["A", "B"] and plan[1]["prior"] == 0
    assert plan[0]["flows"] == [12.0, -10.0, -2.0] and plan[1]["flows"] == [10.0, -7.0, -3.0]
    alone = pd.DataFrame({"a": ["A", "B", "B"], "b": ["B", "C", "x"], "n": [10.0, 7, 3]})
    plan = draw(sdata.chart(alone).draw_flow_bands(links_from="a", links_to="b", strength="n")).store["flow_bands"]
    assert [d["name"] for d in plan] == ["B"] and plan[0]["labels"][0] == "A"  # a start with one band: a band in
    loop = pd.DataFrame({"a": ["A", "A", "B", "C"], "b": ["B", "C", "D", "D"], "n": [1.0, 1, 1, 1]})
    loop = pd.concat([loop, pd.DataFrame({"a": ["D", "D"], "b": ["E", "F"], "n": [1.0, 1]})])
    with pytest.raises(SimplydataError, match="as_matplotlib"):
        sdata.chart(loop).draw_flow_bands(links_from="a", links_to="b", strength="n")


def test_hinton_squares_by_size():
    """Hinton diagrams: a square for each value, side in proportion to sqrt(|w| / max |w|), colour by sign."""
    values = np.array([[1.0, -4.0], [0.25, -1.0]])
    grid = sdata.number_grid(values.tolist())
    ctx = draw(grid.start_chart().draw_heatmap(drawn_as="squares by size"))
    squares = [c for c in ctx.ax.collections if isinstance(c, PatchCollection)][0]
    sides = sorted(round(p.get_extents().width, 6) for p in squares.get_paths())
    assert np.allclose(sides, sorted(np.sqrt(np.abs(values.ravel()) / 4) * 0.95))
    assert len({tuple(c) for c in squares.get_facecolor()}) == 2
    with pytest.raises(SimplydataError, match="squares by size"):
        grid.start_chart().draw_heatmap(drawn_as="squares by size", with_numbers=True)


def test_bullseye_rings():
    """Left ventricle bullseye: on polar axes, ring k cut into as many equal segments as it has values."""
    t = pd.DataFrame({"seg": [1, 2, 3, 4, 1, 2, 1], "ring": ["in"] * 4 + ["mid"] * 2 + ["out"],
                      "v": [1.0, 2, 3, 4, 5, 6, 7]})
    ctx = draw(sdata.chart(t).draw_heatmap(x="seg", y="ring", value="v", in_rings=True))
    ax = ctx.ax
    assert ax.name == "polar"
    widths = sorted(round(p.get_width(), 9) for p in ax.patches)
    assert widths == sorted(round(w, 9) for w in [np.pi / 2] * 4 + [np.pi] * 2 + [2 * np.pi])
    bottoms = sorted(p.get_y() for p in ax.patches)
    assert bottoms == [0, 0, 0, 0, 1, 1, 2]
    with pytest.raises(SimplydataError, match="x="):
        sdata.chart(t).draw_heatmap(x="seg", value="v", in_rings=True)


def test_packed_bubbles():
    """Packed-bubble chart: circles as big as the values (area), not overlapping, names in the circles."""
    from matplotlib.patches import Circle

    t = pd.DataFrame({"name": list("abcdef"), "size": [10.0, 5, 3, 8, 1, 6]})
    chart = sdata.chart(t).draw_dots(size="size", packed_together=True).write_names_on_dots("name")
    ctx = draw(chart)
    circles = [p for p in ctx.ax.patches if isinstance(p, Circle)]
    radii = np.array([c.get_radius() for c in circles])
    assert np.allclose(np.pi * radii ** 2, t["size"])
    centres = np.array([c.center for c in circles])
    for i in range(len(circles)):
        for j in range(i + 1, len(circles)):
            assert np.hypot(*(centres[i] - centres[j])) >= radii[i] + radii[j] - 1e-9
    assert sorted(x.get_text() for x in ctx.ax.texts) == list("abcdef")
    with pytest.raises(SimplydataError, match="size="):
        sdata.chart(t).draw_dots(x="size", y="size", packed_together=True)


def test_table_under_bars():
    """Table Demo: ax.table(cellText=, rowLabels=, colLabels=, loc="bottom") with the numbers of the bars."""
    from matplotlib.table import Table

    t = pd.DataFrame({"year": ["2020", "2021"] * 2, "loss": [3.0, 4, 1, 2], "cause": ["fire"] * 2 + ["flood"] * 2})
    ctx = draw(sdata.chart(t).draw_bars(x="year", y="loss", colour="cause", stacked=True, with_table_under=True))
    tables = [a for a in ctx.ax.get_children() if isinstance(a, Table)]
    assert len(tables) == 1
    labels, names, rows = ctx.store["table_under"]
    assert labels == ["fire", "flood"] and names == ["2020", "2021"] and rows == [["3", "4"], ["1", "2"]]
    with pytest.raises(SimplydataError, match="upright"):
        sdata.chart(t).draw_bars(x="year", y="loss", sideways=True, with_table_under=True)


# ====================================================================== review fixes (each fails on 60cedbd)
def _drawn(ax):
    from matplotlib.backends.backend_agg import FigureCanvasAgg

    FigureCanvasAgg(ax.figure).draw()  # quiver works out its scale (and the key arrow its shape) when drawn
    return ax


def test_flow_arrows_of_all_groups_share_one_length_scale():
    """colour= a column of groups: one quiver for every arrow, so an arrow of 10 is drawn 10 times as long as an
    arrow of 1 in any group, and the key arrow (legend_arrow=1) is as long as the arrows of 1. One quiver per group
    scaled each group by itself (both groups' arrows drawn the same length) and keyed only the last group."""
    from matplotlib.quiver import Quiver, QuiverKey

    t = pd.DataFrame({"x": [0.0, 1, 2, 3], "y": [0.0, 0, 0, 0], "u": [1.0, 1, 10, 10], "v": [0.0, 0, 0, 0],
                      "g": ["a", "a", "b", "b"]})
    ax = _drawn(draw(sdata.chart(t).draw_flow_arrows(x="x", y="y", part_x="u", part_y="v", colour="g",
                                                     legend_arrow=1)).ax)
    arrows = [c for c in ax.collections if isinstance(c, Quiver)]
    lengths = {}
    for q in arrows:
        for u, path in zip(q.U, q.get_paths()):
            lengths.setdefault(float(u), []).append(float(np.ptp(path.vertices[:, 0])))
    assert np.allclose(lengths[10.0], 10 * np.array(lengths[1.0]), rtol=1e-6)
    key = [a for a in ax.get_children() if isinstance(a, QuiverKey)][0]
    assert key.Q.N == 4  # the key measures the quiver of every arrow
    key_length = float(np.ptp(key.vector.get_paths()[0].vertices[:, 0]))
    assert np.isclose(key_length, lengths[1.0][0], rtol=1e-6)
    faces = arrows[0].get_facecolor()
    assert len(arrows) == 1 and len({tuple(c) for c in faces[:2]}) == 1 and tuple(faces[0]) != tuple(faces[2])
    assert [x.get_text() for x in ax.get_legend().get_texts()] == ["a", "b"]


def test_flow_bands_one_band_and_two_starts_into_one_end():
    """A single band A -> B is one diagram from A; A -> B and C -> B is one diagram at B with two named bands in
    and one band out named B. Both were refused with "0 places to start from ()"."""
    one = pd.DataFrame({"a": ["A"], "b": ["B"], "n": [5.0]})
    plan = draw(sdata.chart(one).draw_flow_bands(links_from="a", links_to="b", strength="n")).store["flow_bands"]
    assert [(d["name"], d["flows"], d["labels"]) for d in plan] == [("A", [5.0, -5.0], ["A", "B"])]
    two = pd.DataFrame({"a": ["A", "C"], "b": ["B", "B"], "n": [5.0, 3]})
    plan = draw(sdata.chart(two).draw_flow_bands(links_from="a", links_to="b", strength="n")).store["flow_bands"]
    assert [(d["name"], d["flows"], d["labels"]) for d in plan] == [("B", [5.0, 3.0, -8.0], ["A", "C", "B"])]


def test_flow_bands_draw_every_band_or_refuse():
    """S -> M -> E with X -> E: X -> E was dropped without a word; now E is a diagram joined to M, with X as a named
    band in. A separate pair next to a diagram (P -> Q) was dropped too; now the table is refused as two parts."""
    from simplydata.words.gallery_3d_flow import flow_plan

    t = pd.DataFrame({"a": ["S", "M", "X"], "b": ["M", "E", "E"], "n": [10.0, 10, 5]})
    plan = flow_plan(t, "a", "b", "n")
    assert [d["name"] for d in plan] == ["M", "E"]
    assert plan[1]["flows"] == [10.0, 5.0, -15.0] and plan[1]["labels"] == [None, "X", "E"]
    assert plan[1]["prior"] == 0 and plan[1]["connect"] == (1, 0)
    draw(sdata.chart(t).draw_flow_bands(links_from="a", links_to="b", strength="n"))  # matplotlib joins them
    apart = pd.DataFrame({"a": ["S", "M", "M", "P"], "b": ["M", "E", "F", "Q"], "n": [10.0, 6, 4, 2]})
    with pytest.raises(SimplydataError, match="Draw each part on its own chart"):
        flow_plan(apart, "a", "b", "n")


def test_wind_examples_turn_where_it_came_from_into_the_way_it_goes():
    """The weather example's wind_direction is where the wind came from; direction= is the way the flow goes. Every
    example adds 180 first (a column wind_to), the help says so, and the key arrow is in km/h like wind_speed."""
    from simplydata._underneath import charts_gallery_5_6 as entries

    flows = [e for e in entries.ENTRIES if e.word == "draw_flow_arrows" and e.data == "weather"]
    assert flows
    for e in flows:
        assert 'direction="wind_direction"' not in e.ours
        assert '"(wind_direction + 180) % 360"' in e.ours and 'direction="wind_to"' in e.ours
        assert all('df["wind_direction"] + 180' in c for c in e.code.values())
    key = [e for e in flows if e.option == "legend_arrow="][0]
    assert 'unit="km/h"' in key.ours and "m/s" not in key.ours
    help_text = sdata.chart(pd.DataFrame({"a": [1]})).draw_flow_arrows.__doc__
    assert "came from" in help_text and "(wind_direction + 180) % 360" in help_text


def _pack_every_place(radii):
    """The packing as first written (60cedbd): every place round every circle tried, in order of nearness to the
    middle. The quick version must put every circle in exactly the same place."""
    radii = np.asarray(radii, dtype=float)
    order = np.argsort(-radii, kind="stable")
    centres = np.zeros((len(radii), 2))
    placed = []
    angles = np.linspace(0, 2 * np.pi, 36, endpoint=False)
    gap = 0.02 * radii.max()
    for k, i in enumerate(order):
        r = radii[i]
        if k == 0:
            placed.append(i)
            continue
        done = np.array(placed)
        reach = radii[done] + r + gap
        cand = (centres[done][:, None, :] + reach[:, None, None] *
                np.stack([np.cos(angles), np.sin(angles)], axis=1)[None, :, :]).reshape(-1, 2)
        middle = np.average(centres[done], axis=0, weights=radii[done] ** 2)
        for c in cand[np.argsort(np.hypot(*(cand - middle).T), kind="stable")]:
            if np.all(np.hypot(*(centres[done] - c).T) >= radii[done] + r + gap * 0.999):
                centres[i] = c
                break
        placed.append(i)
    return centres


def test_packed_circles_quick_and_in_the_same_places():
    """1,000 circles packed in well under the limit (the first version took more than 10 minutes), and on smaller
    tables every circle exactly where trying every place puts it (same result, same order every run)."""
    import time

    from simplydata.words.gallery_3d_flow import pack_circles

    rng = np.random.default_rng(7)
    for radii in (np.sqrt(rng.lognormal(size=70)), rng.uniform(0, 3, 60), np.ones(50),
                  np.sqrt(rng.integers(0, 4, 60).astype(float))):
        assert np.array_equal(pack_circles(radii), _pack_every_place(radii))
    radii = np.sqrt(np.random.default_rng(1).lognormal(size=1000) / np.pi)
    start = time.perf_counter()
    centres = pack_circles(radii)
    assert time.perf_counter() - start < 30  # a few seconds here; generous for a slow computer
    gaps = np.hypot(*(centres[:, None, :] - centres[None, :, :]).transpose(2, 0, 1)) - radii[:, None] - radii[None, :]
    np.fill_diagonal(gaps, np.inf)
    assert gaps.min() >= 0


def test_memory_check_of_the_cubes_grid_is_honest(monkeypatch):
    """The grid of draw_cubes_3d is checked at about 200 bytes or more for each place (measured: 152 bytes by
    tracemalloc and more at the peak of the process on a 60 x 60 x 60 grid); 80 was too low."""
    from simplydata.words import gallery_3d_flow as g

    asked = []
    monkeypatch.setattr(g, "need_memory", lambda word, size, what, instead: asked.append(size))
    t = pd.DataFrame({"x": [1, 40], "y": [1, 40], "z": [1, 40]})
    draw(sdata.chart(t).draw_cubes_3d(x="x", y="y", z="z"))
    assert asked and asked[0] >= 200 * 40 ** 3


def test_error_bars_in_3d_take_the_colours_of_their_dots():
    """draw_error_bars(column_z=) after draw_dots_3d: with a colour scale (a number column of more than 8 values)
    each bar in the colour of its dot, and with one colour name the bars in that colour. Both were drawn in the
    usual blue."""
    from matplotlib.colors import to_rgba
    from mpl_toolkits.mplot3d.art3d import Path3DCollection

    t = pd.DataFrame({"x": np.arange(10.0), "y": np.arange(10.0) % 3, "z": np.arange(10.0) ** 1.5,
                      "depth": np.arange(10.0) * 7, "err": np.full(10, 0.5)})
    ctx = draw(sdata.chart(t).draw_dots_3d(x="x", y="y", z="z", colour="depth").draw_error_bars(column_z="err"))
    dots = [c for c in ctx.ax.collections if isinstance(c, Path3DCollection)][0]
    want = {float(x): tuple(np.round(c, 6)) for x, c in zip(t.x, dots.to_rgba(t.depth.to_numpy()))}
    got = {}
    for bars in (c for c in ctx.ax.collections if isinstance(c, Line3DCollection)):
        colour = tuple(np.round(bars.get_color()[0], 6))
        for seg in bars._segments3d:
            got[float(seg[0][0])] = colour
    assert got == want
    red = draw(sdata.chart(t).draw_dots_3d(x="x", y="y", z="z", colour="red").draw_error_bars(column_z="err"))
    colours = {tuple(np.round(c.get_color()[0], 6)) for c in red.ax.collections if isinstance(c, Line3DCollection)}
    assert colours == {tuple(np.round(to_rgba("red"), 6))}


def test_table_under_bars_has_only_the_bars_that_asked_for_it():
    """with_table_under=True on one draw_bars: bars that a later draw_bars (without the option) puts on the same
    chart are not read into the table. They were added as another row."""
    t = pd.DataFrame({"year": ["2020", "2021"], "loss": [3.0, 4], "cost": [1.0, 2]})
    chart = sdata.chart(t).draw_bars(x="year", y="loss", with_table_under=True).draw_bars(x="year", y="cost")
    labels, names, rows = draw(chart).store["table_under"]
    assert rows == [["3", "4"]] and names == ["2020", "2021"]


def test_packed_dots_keep_their_places_out_of_the_table():
    """draw_dots(packed_together=True): the places of the circles are not columns the next words read or show
    ("packed x" and "packed y" were); a word that needs x and y says plainly that packed circles have none."""
    t = pd.DataFrame({"name": list("abc"), "size": [3.0, 2, 1]})
    ctx = draw(sdata.chart(t).draw_dots(size="size", packed_together=True))
    assert list(ctx.last["table"].columns) == ["name", "size"]
    assert ctx.last["x"] is None and ctx.last["y"] is None
    with pytest.raises(SimplydataError) as wrong:
        draw(sdata.chart(t).draw_dots(size="size", packed_together=True).write_names_on_dots("nmae"))
    assert "packed" not in str(wrong.value)
    with pytest.raises(SimplydataError, match="no x or y"):
        draw(sdata.chart(t).draw_dots(size="size", packed_together=True).fit_line())


# ====================================================================== batch 5-6 extras (approved 2026-11-29)
def test_transparency_and_thickness_on_the_3d_and_flow_words(hill, field):
    """transparency= (matplotlib alpha = 1 - transparency) and thickness= (line width in points), as on the other
    chart words, on draw_cubes_3d, draw_sticks_3d, draw_triangles_between_points, draw_flow_arrows,
    draw_flow_arrows_3d and draw_flow_bands. None of these options existed before."""
    from matplotlib.quiver import Quiver

    cubes = pd.DataFrame({"x": [1, 2], "y": [1, 2], "z": [1, 2]})
    ctx = draw(sdata.chart(cubes).draw_cubes_3d(x="x", y="y", z="z", transparency=0.6))
    faces = np.concatenate([c.get_facecolor() for c in ctx.ax.collections if isinstance(c, Poly3DCollection)])
    assert len(faces) and np.allclose(faces[:, 3], 0.4)
    sticks = pd.DataFrame({"x": [1.0, 2], "y": [1.0, 2], "z": [3.0, 4]})
    ctx = draw(sdata.chart(sticks).draw_sticks_3d(x="x", y="y", z="z", transparency=0.25, thickness=3))
    stems = [c for c in ctx.ax.collections if isinstance(c, Line3DCollection)][0]
    assert stems.get_alpha() == 0.75 and np.allclose(stems.get_linewidth(), 3)
    stations = sdata.get_example("stations").as_pandas()
    ctx = draw(sdata.chart(stations).draw_triangles_between_points(x="east", y="north", transparency=0.5,
                                                                   thickness=2.5))
    edges = ctx.ax.get_lines()[0]
    assert edges.get_alpha() == 0.5 and edges.get_linewidth() == 2.5
    ctx = draw(sdata.chart(field).draw_flow_arrows(x="east", y="north", part_x="u", part_y="v", transparency=0.3))
    assert [c for c in ctx.ax.collections if isinstance(c, Quiver)][0].get_alpha() == pytest.approx(0.7)
    ctx = draw(sdata.chart(field).draw_flow_arrows(x="east", y="north", part_x="u", part_y="v",
                                                   drawn_as="flow lines", transparency=0.3))
    assert [c for c in ctx.ax.collections if isinstance(c, LineCollection)][0].get_alpha() == pytest.approx(0.7)
    t3 = pd.DataFrame({"x": [0.0, 1], "y": [0.0, 1], "z": [0.0, 1], "u": [1.0, 0], "v": [0.0, 2], "w": [0.0, 0]})
    ctx = draw(sdata.chart(t3).draw_flow_arrows_3d(x="x", y="y", z="z", part_x="u", part_y="v", part_z="w",
                                                   transparency=0.4))
    assert [c for c in ctx.ax.collections if isinstance(c, Line3DCollection)][0].get_alpha() == pytest.approx(0.6)
    flows = pd.DataFrame({"a": ["coal", "gas", "power", "power"], "b": ["power", "power", "homes", "lost"],
                          "n": [60.0, 40, 70, 30]})
    ctx = draw(sdata.chart(flows).draw_flow_bands(links_from="a", links_to="b", strength="n", transparency=0.5))
    assert ctx.ax.patches[0].get_alpha() == 0.5
    with pytest.raises(SimplydataError, match="transparency="):
        sdata.chart(cubes).draw_cubes_3d(x="x", y="y", z="z", transparency=2)
    with pytest.raises(SimplydataError, match="thickness="):
        sdata.chart(sticks).draw_sticks_3d(x="x", y="y", z="z", thickness=0)


def test_colour_on_flow_arrows_3d():
    """colour= a column of groups: each group's arrows in its colour, with a legend; colour="red" one colour."""
    from matplotlib.colors import to_rgba

    t = pd.DataFrame({"x": [0.0, 1, 2], "y": [0.0, 1, 2], "z": [0.0, 1, 2], "u": [1.0, 0, 1], "v": [0.0, 2, 1],
                      "w": [0.0, 0, 1], "kind": ["a", "b", "a"]})
    ctx = draw(sdata.chart(t).draw_flow_arrows_3d(x="x", y="y", z="z", part_x="u", part_y="v", part_z="w",
                                                  colour="kind"))
    arrows = [c for c in ctx.ax.collections if isinstance(c, Line3DCollection)]
    assert len(arrows) == 2
    assert tuple(np.round(arrows[0].get_color()[0], 6)) != tuple(np.round(arrows[1].get_color()[0], 6))
    assert [x.get_text() for x in ctx.ax.get_legend().get_texts()] == ["a", "b"]
    red = draw(sdata.chart(t).draw_flow_arrows_3d(x="x", y="y", z="z", part_x="u", part_y="v", part_z="w",
                                                  colour="red"))
    one = [c for c in red.ax.collections if isinstance(c, Line3DCollection)][0]
    assert np.allclose(one.get_color()[0], to_rgba("red"))


def test_colour_on_flow_bands():
    """colour="red": every piece red; colour= a column: each piece in the colour of its place's group."""
    from matplotlib.colors import to_rgba

    chain = pd.DataFrame({"a": ["A", "A", "B", "B"], "b": ["B", "w", "C", "x"], "n": [10.0, 2, 7, 3],
                          "side": ["left", "left", "right", "right"]})
    ctx = draw(sdata.chart(chain).draw_flow_bands(links_from="a", links_to="b", strength="n", colour="red"))
    assert all(np.allclose(p.get_facecolor()[:3], to_rgba("red")[:3]) for p in ctx.ax.patches)
    ctx = draw(sdata.chart(chain).draw_flow_bands(links_from="a", links_to="b", strength="n", colour="side"))
    a, b = ctx.ax.patches[:2]
    assert tuple(a.get_facecolor()) != tuple(b.get_facecolor())
    assert [x.get_text() for x in ctx.ax.get_legend().get_texts()] == ["left", "right"]
    mixed = chain.assign(side=["left", "right", "right", "right"])
    with pytest.raises(SimplydataError, match="one value"):
        sdata.chart(mixed).draw_flow_bands(links_from="a", links_to="b", strength="n", colour="side")


def test_colour_changes_with_speed_is_the_length_of_the_arrows(field):
    """colour_changes_with="speed" colours by the length of the arrows when no column is called speed (the help
    says so); a column called speed is used as the column."""
    from matplotlib.quiver import Quiver

    ctx = draw(sdata.chart(field).draw_flow_arrows(x="east", y="north", part_x="u", part_y="v",
                                                   colour_changes_with="speed"))
    q = [c for c in ctx.ax.collections if isinstance(c, Quiver)][0]
    assert np.allclose(q.get_array(), np.hypot(field.u, field.v))
    own = field.assign(speed=np.arange(len(field), dtype=float))
    ctx = draw(sdata.chart(own).draw_flow_arrows(x="east", y="north", part_x="u", part_y="v",
                                                 colour_changes_with="speed"))
    q = [c for c in ctx.ax.collections if isinstance(c, Quiver)][0]
    assert np.allclose(q.get_array(), own.speed)
    help_text = sdata.chart(field).draw_flow_arrows.__doc__
    assert 'no column called "speed"' in help_text
