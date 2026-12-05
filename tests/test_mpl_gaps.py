"""matplotlib gaps (design 2026-12-05, proposals.md; decisions J1-J16 under the owner's standing approval).

Each test checks the drawn matplotlib objects (data, not pixels), read from chart.as_matplotlib() or the drawn panel.
Every test of a fix, a new word, option or value fails on the code before this work (main ef5cf14): the job gave a
wrong answer, stopped with an error, or the word did not exist. Results come from matplotlib itself.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

import simplydata as sdata
from simplydata import SimplydataError


@pytest.fixture
def weather():
    return sdata.get_example("weather")


def polar_ax(chart):
    return chart.as_matplotlib().axes[0]


# ====================================================================== step 0: fixes
# B1. put_ticks_x on a round chart took the angles as radians: put_ticks_x(0, 90, 180, 270) put ticks at 5156.6,
# 10313.2 ... degrees (ef5cf14).
def test_b1_polar_ticks_x_are_in_degrees(weather):
    chart = sdata.chart(weather).draw_polar(angle="wind_direction", distance="wind_speed")
    ax = polar_ax(chart.put_ticks_x(0, 90, 180, 270, labels=["N", "E", "S", "W"]))
    assert np.allclose(np.rad2deg(ax.get_xticks()), [0, 90, 180, 270])
    assert [t.get_text() for t in ax.get_xticklabels()] == ["N", "E", "S", "W"]


def test_b1_polar_ticks_x_in_the_charts_own_turn():
    hours = pd.DataFrame({"hour": [0.0, 3, 6, 9, 12, 15, 18, 21], "count": [1.0, 2, 4, 8, 9, 7, 5, 2]})
    chart = sdata.chart(hours).draw_polar(angle="hour", distance="count", full_turn=24).put_ticks_x(0, 6, 12, 18)
    ax = polar_ax(chart)
    assert np.allclose(np.rad2deg(ax.get_xticks()), [0, 90, 180, 270])
    assert [t.get_text() for t in ax.get_xticklabels()] == ["0", "6", "12", "18"]  # the hours given, not degrees


# B2. set_range_x(0, 180) on a round chart set the angle limits to 0 to 180 radians: thetamax 10313 degrees.
def test_b2_polar_range_x_is_in_degrees(weather):
    ax = polar_ax(sdata.chart(weather).draw_polar(angle="wind_direction", distance="wind_speed").set_range_x(0, 180))
    assert ax.get_thetamin() == pytest.approx(0)
    assert ax.get_thetamax() == pytest.approx(180)


def test_b2_polar_range_y_still_sets_the_distance(weather):
    ax = polar_ax(sdata.chart(weather).draw_polar(angle="wind_direction", distance="wind_speed").set_range_y(0, 10))
    assert (ax.get_rmin(), ax.get_rmax()) == pytest.approx((0, 10))


# B3 (J7). get_scales_drawn() on a round chart gave the angle scale in radians (0 to 6.283), kind "numbers".
def test_b3_scales_drawn_reads_angles_in_the_charts_turn(weather):
    chart = sdata.chart(weather).draw_polar(angle="wind_direction", distance="wind_speed").set_range_x(0, 180)
    x = chart.get_scales_drawn().as_pandas().set_index("scale").loc["x"]
    ax = polar_ax(chart)
    assert x["kind"] == "angle"
    assert (x["low"], x["high"]) == pytest.approx((ax.get_thetamin(), ax.get_thetamax()))
    assert (x["low"], x["high"]) == pytest.approx((0, 180))


def test_b3_scales_drawn_angles_in_hours():
    hours = pd.DataFrame({"hour": [0.0, 6, 12, 18], "count": [1.0, 2, 4, 8]})
    chart = sdata.chart(hours).draw_polar(angle="hour", distance="count", full_turn=24)
    x = chart.get_scales_drawn().as_pandas().set_index("scale").loc["x"]
    assert (x["low"], x["high"]) == pytest.approx((0, 24))
    assert x["kind"] == "angle"


# ====================================================================== batch 1: pointers to words that already do it
BATCH_1_POINTERS = [
    ("ax.get_label", "get_text_drawn"), ("ax.get_shared_x_axes", "get_scales_drawn"),
    ("ax.get_shared_y_axes", "get_scales_drawn"), ("Axes3D.get_w_lims", "get_scales_drawn"),
    ("ax.get_rmin", "get_scales_drawn"), ("ax.get_rmax", "get_scales_drawn"), ("ax.get_thetamin", "get_scales_drawn"),
    ("ax.get_thetamax", "get_scales_drawn"), ("ax.set_sketch_params", "use_style"), ("plt.CirclePolygon", "draw_circle"),
    ("ax.label_outer", "draw_one_chart_for_each_group_in"), ("Axes3D.set_zmargin", "set_space_around_data"),
    ("ax.set_fc", "use_background_colour"), ("fig.set_frameon", "save"),
    ("plt.GridSpecFromSubplotSpec", "put_side_by_side"), ("plt.gci", "as_matplotlib"),
    ("ax.set_rgrids", "put_ticks_y"), ("ax.set_rticks", "put_ticks_y"), ("plt.rgrids", "put_ticks_y"),
    ("ax.set_rlim", "set_range_y"), ("ax.set_rmax", "set_range_y"), ("ax.set_rmin", "set_range_y"),
    ("ax.set_rscale", "use_log_scale_y"), ("ax.set_theta_offset", "draw_polar"), ("Axes3D.semilogz", "draw_dots_3d"),
    ("Axes3D.shareview", "draw_dots_3d"), ("plt.AsinhLocator", "use_scale_x"),
    ("plt.SymmetricalLogLocator", "use_log_scale_x"), ("plt.LogitFormatter", "use_scale_x"),
    ("plt.LogitLocator", "use_scale_x"), ("plt.HTMLWriter", "animate"), ("plt.ConnectionPatch", "put_one_above_other"),
    ("plt.FancyBboxPatch", "write_note"), ("plt.AnchoredText", "write_note"),
]


@pytest.mark.parametrize("typed, word", BATCH_1_POINTERS)
def test_batch_1_pointer_names_the_word(typed, word, capsys):
    sdata.help(typed)
    out = capsys.readouterr().out
    assert "it is a name from other tools" in out, (typed, out)
    assert f'sdata.help("{word}")' in out.splitlines()[-1], (typed, out)


def test_bare_asinh_still_gives_the_number_meanings(capsys):
    """The asinh scale is found through use_scale_x's help, not a bare pointer: a bare "asinh" keeps NumPy's and
    SymPy's meanings."""
    sdata.help("asinh")
    out = capsys.readouterr().out
    assert "take_function" in out and "use_scale_x" not in out


# behaviour behind the batch 1 pointers, read from matplotlib (these jobs already worked on ef5cf14)
def test_shared_with_is_filled_for_charts_with_the_same_y():
    marks = sdata.get_example("marks")
    a = sdata.chart(marks).draw_dots(x="hours", y="marks")
    b = sdata.chart(marks).draw_dots(x="height", y="marks")
    scales = sdata.put_side_by_side(a, b, same_y=True).get_scales_drawn().as_pandas()
    y = scales[scales["scale"] == "y"]
    assert all(y["shared with"] != "")


def test_scales_of_a_3d_chart_are_x_y_and_z():
    chart = sdata.chart(sdata.get_example("marks")).draw_dots_3d(x="hours", y="height", z="marks")
    scales = chart.get_scales_drawn().as_pandas()
    ax = chart.as_matplotlib().axes[0]
    assert list(scales["scale"]) == ["x", "y", "z"]
    assert tuple(scales.loc[2, ["low", "high"]]) == pytest.approx(ax.get_zlim())


def test_polar_rings_range_log_and_compass(weather):
    def polar(*steps):
        chart = sdata.chart(weather).draw_polar(angle="wind_direction", distance="wind_speed")
        for step in steps:
            chart = step(chart)
        return polar_ax(chart)

    assert list(polar(lambda c: c.put_ticks_y(2, 4, 6)).get_yticks()) == [2, 4, 6]
    assert polar(lambda c: c.use_log_scale_y()).get_yscale() == "log"
    assert polar().get_theta_offset() == pytest.approx(np.pi / 2)  # a compass: 0 at the top
    assert polar().get_theta_direction() == -1  # going round clockwise


def test_hand_drawn_style_sets_matplotlib_sketch():
    fig = sdata.chart(sdata.get_example("marks")).draw_lines(x="hours", y="marks").use_style("hand drawn") \
        .as_matplotlib()
    assert fig.axes[0].lines[0].get_sketch_params() is not None


def test_small_charts_write_tick_numbers_on_the_outer_ones_only():
    fig = sdata.chart(sdata.get_example("marks")).draw_dots(x="hours", y="marks") \
        .draw_one_chart_for_each_group_in("class", per_row=2).as_matplotlib()
    shown = [any(t.get_visible() and t.get_text() for t in a.get_yticklabels()) for a in fig.axes if a.get_visible()]
    assert shown[0] is True and shown[1] is False


def test_space_around_data_on_3d_sets_zmargin():
    fig = sdata.chart(sdata.get_example("marks")).draw_dots_3d(x="hours", y="height", z="marks") \
        .set_space_around_data(0.2).as_matplotlib()
    assert fig.axes[0].get_zmargin() == pytest.approx(0.2)


def test_3d_log_z_and_one_view_for_every_small_chart():
    chart = sdata.chart(sdata.get_example("marks")).draw_dots_3d(x="hours", y="height", z="marks")
    assert chart.use_log_scale_z().as_matplotlib().axes[0].get_zscale() == "log"
    fig = chart.look_from(height=10, around=20).draw_one_chart_for_each_group_in("class").as_matplotlib()
    views = {(a.elev, a.azim) for a in fig.axes if a.name == "3d" and a.get_visible()}
    assert views == {(10, 20)}


def test_a_page_inside_a_page():
    marks = sdata.get_example("marks")
    a, b, c = (sdata.chart(marks).draw_dots(x="hours", y=y) for y in ("marks", "height", "marks"))
    fig = sdata.put_side_by_side(sdata.put_one_above_other(a, b), c).as_matplotlib()
    assert len([ax for ax in fig.axes if ax.get_visible()]) == 3


@pytest.mark.parametrize("scale, locator", [("asinh", "AsinhLocator"), ("logit", "LogitLocator")])
def test_other_scales_use_matplotlibs_locators(scale, locator):
    shares = pd.DataFrame({"p": [0.01, 0.2, 0.5, 0.9, 0.99], "y": [1.0, 2, 3, 4, 5]})
    ax = sdata.chart(shares).draw_dots(x="p", y="y").use_scale_x(scale).as_matplotlib().axes[0]
    assert type(ax.xaxis.get_major_locator()).__name__ == locator


def test_log_through_zero_uses_the_symmetrical_log_locator():
    ax = sdata.chart(sdata.get_example("marks")).draw_dots(x="hours", y="marks") \
        .use_log_scale_x(through_zero=True).as_matplotlib().axes[0]
    assert type(ax.xaxis.get_major_locator()).__name__ == "SymmetricalLogLocator"


def test_note_with_a_box_is_a_fancy_box_and_a_curved_arrow_is_arc3():
    from matplotlib.patches import FancyBboxPatch

    fig = sdata.chart(sdata.get_example("marks")).draw_dots(x="hours", y="marks") \
        .write_note("n = 30", where="top left", with_box=True).as_matplotlib()
    note = [t for t in fig.axes[0].texts if t.get_text() == "n = 30"][0]
    assert isinstance(note.get_bbox_patch(), FancyBboxPatch)
    fig = sdata.chart(sdata.get_example("marks")).draw_dots(x="hours", y="marks") \
        .write_note("Peak", x=3, y=90, with_curved_arrow=True).as_matplotlib()
    arrow = [t for t in fig.axes[0].texts if t.get_text() == "Peak"][0].arrow_patch
    assert "Arc3" in type(arrow.get_connectionstyle()).__name__


def test_background_colour_and_see_through_save(tmp_path):
    from matplotlib.colors import to_rgba
    from matplotlib.image import imread

    chart = sdata.chart(sdata.get_example("marks")).draw_dots(x="hours", y="marks")
    assert chart.use_background_colour("ivory").as_matplotlib().axes[0].get_facecolor() == to_rgba("ivory")
    chart.save(tmp_path / "logo.png", see_through=True)
    assert imread(tmp_path / "logo.png")[0, 0, 3] == 0


# ====================================================================== batch 2: options a sibling already has, fixes
BATCH_2_POINTERS = [
    ("ax.set_thetagrids", "put_ticks_x"), ("plt.thetagrids", "put_ticks_x"), ("ax.set_thetalim", "set_range_x"),
    ("ax.set_thetamin", "set_range_x"), ("ax.set_thetamax", "set_range_x"), ("ax.set_rorigin", "draw_polar"),
    ("plt.Annulus", "draw_circle"), ("plt.Arc", "draw_circle"), ("ax.cla", "start_again"), ("plt.clf", "start_again"),
    ("fig.clf", "start_again"), ("ax.clear", "start_again"), ("plt.FuncFormatter", "write_ticks_x_as"),
    ("plt.SecondLocator", "put_ticks_x"), ("plt.MicrosecondLocator", "put_ticks_x"),
    ("plt.AsinhNorm", "use_colour_scale"), ("plt.FuncNorm", "use_colour_scale"), ("plt.function", "use_scale_x"),
    ("fig.align_labels", "draw_one_chart_for_each_group_in"), ("fig.align_titles", "draw_one_chart_for_each_group_in"),
    ("fig.set_constrained_layout_pads", "put_side_by_side"), ("plt.SubplotParams", "put_side_by_side"),
    ("plt.imsave", "save"), ("plt.FFMpegWriter", "animate"),
]


@pytest.mark.parametrize("typed, word", BATCH_2_POINTERS)
def test_batch_2_pointer_names_the_word(typed, word, capsys):
    sdata.help(typed)
    out = capsys.readouterr().out
    assert "it is a name from other tools" in out, (typed, out)
    assert f'sdata.help("{word}")' in out.splitlines()[-1], (typed, out)


def test_subplots_adjust_points_to_the_room_between_charts(capsys):
    sdata.help("plt.subplots_adjust")
    out = capsys.readouterr().out
    assert "gap=20" in out and "as_matplotlib" not in out


def marks_dots():
    return sdata.chart(sdata.get_example("marks")).draw_dots(x="hours", y="marks")


def test_write_note_takes_colour_as_label_x_does():
    ax = marks_dots().write_note("Peak", x=3, y=90, colour="teal").as_matplotlib().axes[0]
    note = [t for t in ax.texts if t.get_text() == "Peak"][0]
    from matplotlib.colors import to_hex

    assert to_hex(note.get_color()) == to_hex("teal")
    with pytest.raises(SimplydataError):
        marks_dots().write_note("Peak", x=3, y=90, colour="not a colour")


def test_start_again_takes_every_step_off_and_undo_brings_them_back():
    chart = marks_dots().write_title_on_top("Marks").use_log_scale_y()
    chart.start_again()
    assert chart._steps == []
    assert len(chart.get_numbers_drawn()) == 0
    chart.undo()
    assert chart.as_matplotlib().axes[0].get_title() == "Marks"
    with pytest.raises(SimplydataError, match="start_again"):
        sdata.put_side_by_side(marks_dots(), marks_dots()).start_again()


def test_draw_polar_hole_is_matplotlibs_rorigin(weather):
    ax = polar_ax(sdata.chart(weather).draw_polar(angle="wind_direction", distance="wind_speed", hole=0.3)
                  .set_range_y(0, 10))
    assert (ax.get_rmin() - ax.get_rorigin()) / (ax.get_rmax() - ax.get_rorigin()) == pytest.approx(0.3)
    for bad in (0, 1, 1.5, "big"):
        with pytest.raises(SimplydataError, match="hole="):
            sdata.chart(weather).draw_polar(angle="wind_direction", distance="wind_speed", hole=bad)


def test_draw_circle_hole_is_an_annulus_and_between_an_arc_or_a_wedge():
    from matplotlib.patches import Annulus, Arc, Wedge

    ring = marks_dots().draw_circle(centre=[5, 70], radius=1, hole=0.5).as_matplotlib().axes[0].patches[0]
    assert isinstance(ring, Annulus) and ring.width == pytest.approx(0.5)
    arc = marks_dots().draw_circle(centre=[5, 70], radius=1, between=[0, 90], hollow=True).as_matplotlib() \
        .axes[0].patches[0]
    assert isinstance(arc, Arc) and (arc.theta1, arc.theta2) == (0, 90)
    wedge = marks_dots().draw_circle(centre=[5, 70], radius=1, between=[0, 90]).as_matplotlib().axes[0].patches[0]
    assert isinstance(wedge, Wedge) and (wedge.theta1, wedge.theta2) == (0, 90)
    for bad in ([90, 0], [0], "half"):
        with pytest.raises(SimplydataError, match="between="):
            marks_dots().draw_circle(centre=[5, 70], radius=1, between=bad)


def test_write_ticks_as_a_python_function(tmp_path):
    from matplotlib.ticker import FuncFormatter

    fig = marks_dots().write_ticks_x_as(lambda hours: f"{hours:g} h").as_matplotlib()
    ax = fig.axes[0]
    assert isinstance(ax.xaxis.get_major_formatter(), FuncFormatter)
    assert ax.xaxis.get_major_formatter()(2.0, 0) == "2 h"
    with pytest.raises(SimplydataError, match="the tick"):
        marks_dots().write_ticks_x_as(lambda hours: 1 / 0).save(tmp_path / "x.png")
    with pytest.raises(SimplydataError, match="should give text"):
        marks_dots().write_ticks_x_as(lambda hours: hours).save(tmp_path / "x.png")
    with pytest.raises(SimplydataError, match="no with_decimals"):
        marks_dots().write_ticks_x_as(lambda hours: str(hours), with_decimals=1)


@pytest.mark.parametrize("every, freq, locator, apart", [
    ("10 seconds", "1s", "SecondLocator", 10.0), ("100 milliseconds", "20ms", "MicrosecondLocator", 0.1),
    ("200 microseconds", "20us", "MicrosecondLocator", 0.0002)])
def test_ticks_every_second_millisecond_and_microsecond(every, freq, locator, apart):
    times = pd.DataFrame({"t": pd.date_range("2026-01-01", periods=50, freq=freq), "v": np.arange(50.0)})
    ax = sdata.chart(times).draw_lines(x="t", y="v").put_ticks_x(every=every).as_matplotlib().axes[0]
    assert type(ax.xaxis.get_major_locator()).__name__ == locator
    assert np.diff(ax.get_xticks()) * 86400 == pytest.approx(apart, rel=1e-2)  # matplotlib's dates are days


def test_colour_scale_stretch_asinh_and_a_formula():
    island = sdata.get_example("island")

    def norm(stretch):
        ax = sdata.chart(island).draw_heatmap(x="east", y="north", value="height") \
            .use_colour_scale("viridis", stretch=stretch).as_matplotlib().axes[0]
        return [m.norm for m in ax.collections + ax.images if m.get_array() is not None][0]

    assert type(norm("asinh")).__name__ == "AsinhNorm"
    cubed = norm(sdata.formula("x**3"))
    assert type(cubed).__name__ == "FuncNorm"
    low, high = cubed.vmin, cubed.vmax
    middle = np.cbrt((low ** 3 + high ** 3) / 2)  # half way in x**3
    assert float(cubed(middle)) == pytest.approx(0.5)
    with pytest.raises(SimplydataError, match="log_scale="):
        sdata.chart(island).draw_heatmap(x="east", y="north", value="height") \
            .use_colour_scale("viridis", stretch="asinh", log_scale=True)


def test_own_axis_scale_from_a_formula():
    ax = marks_dots().use_scale_x(sdata.formula("x**0.5")).as_matplotlib().axes[0]
    assert ax.get_xscale() == "function"
    assert ax.xaxis.get_transform().transform(np.array([4.0]))[0] == pytest.approx(2.0)
    both_sides = pd.DataFrame({"a": [-2.0, -1, 1, 2], "b": [1.0, 2, 3, 4]})
    with pytest.raises(SimplydataError, match="one way only"):
        sdata.chart(both_sides).draw_dots(x="a", y="b").use_scale_x(sdata.formula("x**2")).as_matplotlib()


def test_small_charts_line_up_their_axis_names():
    from matplotlib.backends.backend_agg import FigureCanvasAgg

    rows = pd.DataFrame({"x": [1.0, 2, 3] * 2, "y": [0.1, 0.2, 0.3, 10000.0, 20000, 30000], "g": ["a"] * 3 + ["b"] * 3})
    fig = sdata.chart(rows).draw_dots(x="x", y="y").draw_one_chart_for_each_group_in("g", per_row=1, same_y=False) \
        .as_matplotlib()
    FigureCanvasAgg(fig).draw()
    renderer = fig.canvas.get_renderer()
    places = [ax.yaxis.label.get_window_extent(renderer).x0 for ax in fig.axes if ax.get_visible()]
    assert places[0] == pytest.approx(places[1])


def test_gap_between_charts_in_points():
    from matplotlib.backends.backend_agg import FigureCanvasAgg

    marks = sdata.get_example("marks")
    a = sdata.chart(marks).draw_dots(x="hours", y="marks")
    b = sdata.chart(marks).draw_dots(x="height", y="marks")
    fig = sdata.put_side_by_side(a, b, gap=20).as_matplotlib()
    FigureCanvasAgg(fig).draw()
    renderer = fig.canvas.get_renderer()
    left, right = (ax.get_tightbbox(renderer) for ax in fig.axes[:2])
    assert (right.x0 - left.x1) * 72 / fig.dpi == pytest.approx(20, abs=1)
    with pytest.raises(SimplydataError, match="Choose one"):
        sdata.put_side_by_side(a, b, same_y=True, with_no_gaps=True, gap=20)
    with pytest.raises(SimplydataError, match="gap="):
        sdata.put_side_by_side(a, b, gap=-1)
    with pytest.raises(SimplydataError, match="outer page"):
        sdata.put_side_by_side(sdata.put_one_above_other(a, b, gap=10), a).as_matplotlib()
    fig = sdata.chart(marks).draw_dots(x="hours", y="marks").draw_one_chart_for_each_group_in("class", gap=30) \
        .as_matplotlib()
    engine = fig.get_layout_engine().get()
    assert engine["w_pad"] == pytest.approx(30 / 72 / 2)


def test_a_grid_saved_as_a_picture(tmp_path):
    from matplotlib.image import imread

    grid = sdata.number_grid([[1, 2], [3, 4]])
    grid.save(tmp_path / "heights.png")
    picture = imread(tmp_path / "heights.png")
    assert picture.shape[:2] == (2, 2)
    import matplotlib

    viridis = matplotlib.colormaps["viridis"]
    assert np.allclose(picture[0, 0, :3], viridis(0.0)[:3], atol=1 / 255)
    assert np.allclose(picture[1, 1, :3], viridis(1.0)[:3], atol=1 / 255)
    with pytest.raises(SimplydataError, match="grid"):
        sdata.number_list([1, 2, 3]).save(tmp_path / "line.png")


def test_a_moving_chart_as_a_video(tmp_path, monkeypatch):
    from matplotlib import animation

    chart = sdata.chart(sdata.get_example("growth")).draw_lines(x="year", y="population", colour="country") \
        .animate(over="year")
    if animation.writers.is_available("ffmpeg"):
        chart.save(tmp_path / "growth.mp4")
        assert (tmp_path / "growth.mp4").read_bytes()[4:8] == b"ftyp"
    monkeypatch.setattr(animation.writers, "is_available", lambda name: False)
    with pytest.raises(SimplydataError, match="ffmpeg"):
        chart.save(tmp_path / "again.mp4")


# ====================================================================== batch 3: small new names (scored, accepted)
BATCH_3_POINTERS = [
    ("Axes3D.invert_zaxis", "draw_dots_3d"), ("Axes3D.set_zinverted", "draw_dots_3d"),
    ("Axes3D.sharez", "draw_one_chart_for_each_group_in"), ("plt.markeredgecolor", "draw_dots"),
    ("ax.set_path_effects", "write_note"), ("plt.withStroke", "write_note"), ("plt.fontweight", "write_title_on_top"),
    ("ax.set_rasterized", "save"), ("plt.Shadow", "draw_pie"), ("fig.set_edgecolor", "draw_border_round_page"),
    ("fig.set_linewidth", "draw_border_round_page"), ("plt.sca", "draw_onto"), ("fig.sca", "draw_onto"),
]


@pytest.mark.parametrize("typed, word", BATCH_3_POINTERS)
def test_batch_3_pointer_names_the_word(typed, word, capsys):
    sdata.help(typed)
    out = capsys.readouterr().out
    assert "it is a name from other tools" in out, (typed, out)
    assert f'sdata.help("{word}")' in out.splitlines()[-1], (typed, out)


def dots_3d():
    return sdata.chart(sdata.get_example("marks")).draw_dots_3d(x="hours", y="height", z="marks")


def test_flip_z_turns_the_height_upside_down():
    assert dots_3d().flip_z().as_matplotlib().axes[0].zaxis_inverted()
    assert dots_3d().flip_z().flip_z().as_matplotlib().axes[0].zaxis_inverted()  # as flip_x: stays flipped
    with pytest.raises(SimplydataError, match="3D charts"):
        marks_dots().flip_z()


def test_small_3d_charts_share_their_height_unless_same_z_false():
    fig = dots_3d().draw_one_chart_for_each_group_in("class").as_matplotlib()
    assert len({ax.get_zlim() for ax in fig.axes if ax.name == "3d"}) == 1
    fig = dots_3d().draw_one_chart_for_each_group_in("class", same_z=False).as_matplotlib()
    assert len({ax.get_zlim() for ax in fig.axes if ax.name == "3d"}) == 3
    with pytest.raises(SimplydataError, match="flat"):
        marks_dots().draw_one_chart_for_each_group_in("class", same_z=False).as_matplotlib()
    with pytest.raises(SimplydataError, match="same_z"):
        dots_3d().draw_one_chart_for_each_group_in("class", same_z="no")


def test_edge_colour_and_thickness_on_dots_and_bars():
    from matplotlib.colors import to_rgba

    dots = marks_dots().draw_dots(x="hours", y="marks", edge_colour="black", thickness=0.5).as_matplotlib() \
        .axes[0].collections[-1]
    assert tuple(dots.get_edgecolor()[0]) == to_rgba("black") and dots.get_linewidth()[0] == 0.5
    bars = sdata.chart(sdata.get_example("marks")).draw_bars(x="class", y="marks", edge_color="black", thickness=2) \
        .as_matplotlib().axes[0].patches[0]
    assert bars.get_edgecolor() == to_rgba("black") and bars.get_linewidth() == 2
    with pytest.raises(SimplydataError, match="thickness="):
        marks_dots().draw_dots(x="hours", y="marks", thickness=-1)
    with pytest.raises(SimplydataError):
        marks_dots().draw_dots(x="hours", y="marks", edge_colour="not a colour")


def test_bold_italic_and_a_line_round_the_letters():
    from matplotlib.patheffects import withStroke

    ax = marks_dots().write_title_on_top("Marks", bold=False, edge_colour="white").label_x("hours", italic=True) \
        .label_y("marks", bold=True).write_note("Peak", x=3, y=90, edge_colour="white", italic=True) \
        .write_caption_at_bottom("Data", bold=True).as_matplotlib().axes[0]
    assert ax.title.get_fontweight() == "normal"
    assert isinstance(ax.title.get_path_effects()[0], withStroke)
    assert ax.xaxis.label.get_fontstyle() == "italic" and ax.yaxis.label.get_fontweight() == "bold"
    note = [t for t in ax.texts if t.get_text() == "Peak"][0]
    assert note.get_fontstyle() == "italic" and isinstance(note.get_path_effects()[0], withStroke)
    caption = [t for t in ax.texts if t.get_text() == "Data"][0]
    assert caption.get_fontweight() == "bold"
    with pytest.raises(SimplydataError, match="bold=True or bold=False"):
        marks_dots().write_title_on_top("Marks", bold="yes")


def test_marks_as_picture_keeps_a_pdf_small_and_its_text_as_text(tmp_path):
    rng = np.random.default_rng(1)
    cloud = pd.DataFrame({"x": rng.normal(size=100000), "y": rng.normal(size=100000)})
    chart = sdata.chart(cloud).draw_dots(x="x", y="y").write_title_on_top("Cloud")
    chart.save(tmp_path / "plain.pdf")
    chart.save(tmp_path / "small.pdf", marks_as_picture=True)
    small = (tmp_path / "small.pdf").read_bytes()
    assert len(small) < (tmp_path / "plain.pdf").stat().st_size * 0.6
    assert b"/Image" in small and b"/Font" in small  # the dots a picture, the title still text
    chart.save(tmp_path / "again.pdf")  # the next save draws the dots as marks again
    assert (tmp_path / "again.pdf").stat().st_size == (tmp_path / "plain.pdf").stat().st_size
    with pytest.raises(SimplydataError, match="marks_as_picture"):
        chart.save(tmp_path / "x.pdf", marks_as_picture="yes")


@pytest.mark.parametrize("drawn_as, style", [("two heads", "CurveAB"), ("filled head", "CurveFilledB"),
                                             ("fat", "Simple")])
def test_arrow_drawn_as(drawn_as, style):
    ax = marks_dots().draw_arrow(start=[2, 40], end=[4, 60], drawn_as=drawn_as).as_matplotlib().axes[0]
    arrow = [t for t in ax.texts if t.arrow_patch is not None][0].arrow_patch
    assert type(arrow.get_arrowstyle()).__name__ == style
    with pytest.raises(SimplydataError, match="two heads"):
        marks_dots().draw_arrow(start=[2, 40], end=[4, 60], drawn_as="double")


def test_pie_with_a_shadow():
    from matplotlib.patches import Shadow

    pie = pd.DataFrame({"fruit": ["apple", "pear", "plum"], "count": [3.0, 2, 1]})
    ax = sdata.chart(pie).draw_pie(labels="fruit", values="count", with_shadow=True).as_matplotlib().axes[0]
    assert any(isinstance(p, Shadow) for p in ax.patches)
    ax = sdata.chart(pie).draw_pie(labels="fruit", values="count").as_matplotlib().axes[0]
    assert not any(isinstance(p, Shadow) for p in ax.patches)


def test_border_round_the_page(tmp_path):
    from matplotlib.colors import to_rgba
    from matplotlib.image import imread

    chart = marks_dots().draw_border_round_page(colour="red", thickness=3)
    fig = chart.as_matplotlib()
    assert fig.get_edgecolor() == to_rgba("red") and fig.get_linewidth() == 3
    for name, see_through in (("b.png", False), ("t.png", True)):
        chart.save(tmp_path / name, see_through=see_through)
        picture = imread(tmp_path / name)
        assert tuple(picture[0, picture.shape[1] // 2]) == pytest.approx(to_rgba("red"))
    page = sdata.put_side_by_side(marks_dots(), marks_dots()).draw_border_round_page()
    assert page.as_matplotlib().get_edgecolor() == to_rgba("grey")
    with pytest.raises(SimplydataError, match="thickness="):
        marks_dots().draw_border_round_page(thickness=0)


def test_draw_onto_a_matplotlib_axes():
    import matplotlib.pyplot as plt

    figure, (left, right) = plt.subplots(1, 2)
    marks_dots().write_title_on_top("Marks").draw_onto(left)
    assert len(left.collections) == 1 and left.get_title() == "Marks" and not right.collections
    plt.close(figure)
    figure, flat = plt.subplots()
    with pytest.raises(SimplydataError, match="projection='polar'"):
        sdata.chart(sdata.get_example("weather")).draw_polar(angle="wind_direction", distance="wind_speed") \
            .draw_onto(flat)
    with pytest.raises(SimplydataError, match="figure of the chart's own"):
        marks_dots().set_size(width=10, height=5).draw_onto(flat)
    with pytest.raises(SimplydataError, match="matplotlib Axes"):
        marks_dots().draw_onto("left")
    plt.close(figure)


# ====================================================================== batch 4: the look read back (J12 scored)
LOOK_GETTER_NAMES = ["get_facecolor", "get_fc", "get_frame_on", "get_frameon", "get_edgecolor", "get_linewidth",
                     "get_axisbelow", "get_aspect", "get_box_aspect", "get_xmargin", "get_ymargin", "get_zmargin",
                     "get_alpha", "get_zorder", "get_visible", "get_path_effects", "get_rasterized",
                     "get_sketch_params", "get_theta_offset", "get_theta_direction", "get_rorigin", "get_rsign",
                     "get_rlabel_position"]


@pytest.mark.parametrize("name", LOOK_GETTER_NAMES)
def test_batch_4_getters_point_to_get_look_drawn(name, capsys):
    sdata.help(f"ax.{name}")
    out = capsys.readouterr().out
    assert 'sdata.help("get_look_drawn")' in out.splitlines()[-1], (name, out)


def test_every_getter_has_its_look_row():
    from simplydata._read_back import LOOK_GETTERS

    named = {getter.split(".")[1] for getters in LOOK_GETTERS.values() for getter in getters}
    assert named == set(LOOK_GETTER_NAMES) - {"get_fc"}  # get_fc is matplotlib's short name of get_facecolor


def look_of(chart):
    frame = chart.get_look_drawn().as_pandas()
    return {(part, look): value for part, look, value in zip(frame["part"], frame["look"], frame["value"])}


def test_look_drawn_reads_matplotlib():
    from matplotlib.colors import to_hex

    chart = sdata.chart(sdata.get_example("marks")).draw_dots(x="hours", y="marks", transparency=0.5) \
        .use_background_colour("ivory").draw_border_round_page(colour="red", thickness=2)
    look = look_of(chart)
    ax = chart.as_matplotlib().axes[0]
    assert look[("chart", "background colour")] == to_hex("ivory") == to_hex(ax.get_facecolor())
    assert look[("layer 1 (dots)", "transparency")] == pytest.approx(0.5)
    assert look[("layer 1 (dots)", "drawing order")] == ax.collections[0].get_zorder()
    assert look[("page", "border round page colour")] == to_hex("red")
    assert look[("page", "border round page thickness")] == 2
    assert look[("x", "space around data")] == pytest.approx(ax.get_xmargin())


def test_look_drawn_of_3d_and_round_charts(weather):
    look = look_of(sdata.chart(sdata.get_example("marks")).draw_dots_3d(x="hours", y="height", z="marks")
                   .set_space_around_data(0.2))
    assert look[("z", "space around data")] == pytest.approx(0.2)
    look = look_of(sdata.chart(weather).draw_polar(angle="wind_direction", distance="wind_speed", hole=0.3))
    assert look[("chart", "angle starts at")] == pytest.approx(90)  # 0 at the top: a quarter turn from the right
    assert look[("chart", "angle goes")] == "clockwise"
    assert look[("chart", "hole")] == pytest.approx(0.3)
    assert not look[("chart", "distance flipped")]


# ====================================================================== batch 5: shapes
@pytest.mark.parametrize("typed, word", [("plt.Ellipse", "draw_oval"), ("draw_ellipse", "draw_oval"),
                                         ("plt.Polygon", "draw_polygon"), ("plt.RegularPolygon", "draw_polygon")])
def test_batch_5_pointer_names_the_word(typed, word, capsys):
    sdata.help(typed)
    out = capsys.readouterr().out
    assert f'sdata.help("{word}")' in out.splitlines()[-1], (typed, out)


def test_draw_oval_is_a_matplotlib_ellipse():
    from matplotlib.patches import Ellipse

    oval = marks_dots().draw_oval(centre=[5, 70], width=2, height=10, angle=30).as_matplotlib().axes[0].patches[0]
    assert isinstance(oval, Ellipse)
    assert (tuple(oval.center), oval.width, oval.height, oval.angle) == ((5, 70), 2, 10, 30)
    for bad in ({"width": 0, "height": 1}, {"width": 2, "height": -1}):
        with pytest.raises(SimplydataError):
            marks_dots().draw_oval(centre=[5, 70], **bad)
    with pytest.raises(SimplydataError, match="3D"):
        dots_3d().draw_oval(centre=[5, 70], width=2, height=10)


def test_draw_polygon_by_corners_or_by_sides():
    from matplotlib.patches import Polygon, RegularPolygon

    shape = marks_dots().draw_polygon(corners=[[1, 40], [3, 80], [5, 50]]).as_matplotlib().axes[0].patches[0]
    assert isinstance(shape, Polygon) and len(shape.get_xy()) == 4  # closed: the first corner again at the end
    hexagon = marks_dots().draw_polygon(sides=6, centre=[5, 70], radius=1).as_matplotlib().axes[0].patches[0]
    assert isinstance(hexagon, RegularPolygon) and hexagon.numvertices == 6
    with pytest.raises(SimplydataError, match="not both"):
        marks_dots().draw_polygon(corners=[[1, 40], [3, 80], [5, 50]], sides=6)
    with pytest.raises(SimplydataError, match="three or more"):
        marks_dots().draw_polygon(corners=[[1, 40], [3, 80]])
    with pytest.raises(SimplydataError, match="sides="):
        marks_dots().draw_polygon(sides=2, centre=[5, 70], radius=1)


# ====================================================================== follow-ups (FOLLOWUP_BRIEF)
# F1. draw_dots + draw_pie + use_log_scale_y ended in a raw MemoryError "bad allocation" when drawn (ef5cf14, both
# orders), and a pie with dots or a second pie was drawn over them in silence. A pie has no x or y axis: stop at the
# word, with the working chain (the pie on a chart of its own, side by side).
def _run_advice(message, table, chart):
    code = "\n".join(line[4:] for line in message.splitlines() if line.startswith("    "))
    space = {"sdata": sdata, "table": table, "chart": chart}
    exec(code, space)  # the advice is code that runs when copied
    return space


@pytest.mark.parametrize("steps", [
    lambda c: c.use_log_scale_y().draw_pie(labels="class", values="marks"),
    lambda c: c.draw_pie(labels="class", values="marks").use_log_scale_y(),
    lambda c: c.draw_lines(x="hours", y="marks").draw_pie(labels="class", values="marks"),
])
def test_f1_pie_after_dots_stops_at_the_pie_with_advice_that_runs(steps):
    marks = sdata.get_example("marks")
    with pytest.raises(SimplydataError, match=r"\.draw_pie\(\) draws a circle .* cannot share one chart") as stop:
        steps(sdata.chart(marks).draw_dots(x="hours", y="marks"))
    assert "on x and y axes" in str(stop.value)
    space = _run_advice(str(stop.value), marks, sdata.chart(marks).draw_dots(x="hours", y="marks"))
    fig = sdata.put_side_by_side(sdata.chart(marks).draw_dots(x="hours", y="marks"), space["pie"]).as_matplotlib()
    assert len([ax for ax in fig.axes if ax.get_visible()]) == 2


@pytest.mark.parametrize("second", [
    lambda c: c.draw_dots(x="hours", y="marks"),
    lambda c: c.draw_bars(x="class", y="marks"),
    lambda c: c.draw_pie(labels="class", values="marks"),
])
def test_f1_a_drawing_after_a_pie_stops_at_its_word(second):
    chart = sdata.chart(sdata.get_example("marks")).draw_pie(labels="class", values="marks")
    with pytest.raises(SimplydataError, match=r"\.draw_pie\(\) draws a circle of slices with no x or y axis"):
        second(chart)


@pytest.mark.parametrize("steps", [
    lambda c: c.draw_pie(labels="class", values="marks").use_log_scale_y(),
    lambda c: c.use_log_scale_y().draw_pie(labels="class", values="marks"),
    lambda c: c.use_log_scale_x(through_zero=True).draw_pie(labels="class", values="marks"),
])
def test_f1_a_log_scale_and_a_pie_stop_at_the_word(steps):
    with pytest.raises(SimplydataError, match="A pie has no axis of numbers"):
        steps(sdata.chart(sdata.get_example("marks")))


def test_f1_a_pie_with_words_that_do_not_draw_on_axes_still_works():  # keeps working (passes on ef5cf14 too)
    marks = sdata.get_example("marks")
    fig = (sdata.chart(marks).draw_pie(labels="subject", values="marks").write_title_on_top("Marks")
           .draw_one_chart_for_each_group_in("class").as_matplotlib())
    assert sum(len(ax.patches) > 0 for ax in fig.axes) == marks.as_pandas()["class"].nunique()
    undone = sdata.chart(marks).draw_dots(x="hours", y="marks").undo().draw_pie(labels="class", values="marks")
    assert len(undone.as_matplotlib().axes[0].patches) == marks.as_pandas()["class"].nunique()


# F2. use_colour_scale(stretch=) on draw_dots(colour=<number column>): the probe found no fault. seaborn colours the
# dots itself (hue_norm=), so the dots' PathCollection keeps a plain Normalize with no numbers in it, but the dots'
# colours and the colour bar follow matplotlib's own PowerNorm / AsinhNorm / LogNorm, in both orders of the two
# words. Keeps working (passes on ef5cf14 too).
@pytest.mark.parametrize("order", ["dots first", "scale first"])
@pytest.mark.parametrize("scale, norm_name, extra", [
    ({"stretch": 0.5}, "PowerNorm", {"gamma": 0.5}),
    ({"stretch": "asinh"}, "AsinhNorm", {}),
    ({"log_scale": True}, "LogNorm", {}),
])
def test_f2_stretch_reaches_the_dots_and_the_colour_bar(order, scale, norm_name, extra):
    import matplotlib
    import matplotlib.colors as mcolors

    marks = sdata.get_example("marks")
    chart = sdata.chart(marks)
    if order == "dots first":
        chart = chart.draw_dots(x="hours", y="marks", colour="height").use_colour_scale("viridis", **scale)
    else:
        chart = chart.use_colour_scale("viridis", **scale).draw_dots(x="hours", y="marks", colour="height")
    fig = chart.as_matplotlib()
    heights = marks.as_pandas()["height"].to_numpy(dtype=float)
    norm = getattr(mcolors, norm_name)(vmin=heights.min(), vmax=heights.max(), **extra)
    dots = fig.axes[0].collections[0].get_facecolors()[:, :3]
    wanted = matplotlib.colormaps["viridis"](norm(heights))[:, :3]
    assert np.allclose(np.sort(dots, axis=0), np.sort(wanted, axis=0), atol=1e-6)
    bar = next(ax._colorbar for ax in fig.axes if getattr(ax, "_colorbar", None) is not None)
    assert type(bar.norm) is type(norm)


# F3. get_look_drawn's layer kinds reuse get_numbers_drawn's kinds (naming follow-up): fill_between was "area" here
# but "band" there (draw_area, and seaborn's violins, which matplotlib 3.11 draws with fill_between); other polygons
# were "area" here but "shape" there.
@pytest.mark.parametrize("draw, look_kind, numbers_kind", [
    (lambda c: c.draw_area(x="hours", y="marks"), "band", "band"),
    (lambda c: c.draw_violins(x="class", y="marks"), "band", "band"),
    (lambda c: c.draw_dots(x="hours", y="marks"), "dots", "dot"),
])
def test_f3_look_layer_kinds_are_the_kinds_of_numbers_drawn(draw, look_kind, numbers_kind):
    chart = draw(sdata.chart(sdata.get_example("marks")))
    parts = set(chart.get_look_drawn().as_pandas()["part"])
    assert f"layer 1 ({look_kind})" in parts
    assert numbers_kind in set(chart.get_numbers_drawn().as_pandas()["kind"])


# ====================================================================== review of PR #112 (four findings)
# R1. draw_dots(edge_colour=) keeps its function in kwargs["draw"] (with_edges): the web page took the dots for
# summaries, so show_when_pointing() showed no row's columns on them.
def test_r1_dots_with_edges_still_show_their_rows_when_pointing(tmp_path, monkeypatch, capsys, needs_plotly):
    import webbrowser

    monkeypatch.setattr(webbrowser, "open", lambda *a, **k: pytest.fail("a browser was opened"))
    rows = pd.DataFrame({"month": [1, 1, 2], "y": [10.0, 20, 5], "patient": ["Ann", "Bob", "Cat"]})
    sdata.chart(rows).draw_dots(x="month", y="y", edge_colour="black", thickness=1) \
        .show_when_pointing("patient").save(tmp_path / "edges.html")
    assert "summaries of several rows" not in capsys.readouterr().out
    page = (tmp_path / "edges.html").read_text(encoding="utf-8")
    assert all(f"patient: {name}" in page for name in rows["patient"])
    sdata.chart(rows).draw_dots(x="month", y="y", show="average", edge_colour="black") \
        .show_when_pointing("patient").save(tmp_path / "averages.html")  # averages with edges stay summaries
    assert "summaries of several rows" in capsys.readouterr().out
    assert "patient: Bob" not in (tmp_path / "averages.html").read_text(encoding="utf-8")


# R2. save(with_more_pages=[...], marks_as_picture=True) left the marks as lines on every page.
def test_r2_marks_as_picture_on_every_page_of_a_pdf(tmp_path):
    first = marks_dots()
    second = sdata.chart(sdata.get_example("marks")).draw_dots(x="height", y="marks")
    first.save(tmp_path / "pages.pdf", with_more_pages=[second], marks_as_picture=True)
    assert (tmp_path / "pages.pdf").read_bytes().count(b"/Subtype /Image") >= 2  # one picture on each page
    first.save(tmp_path / "plain.pdf", with_more_pages=[second])  # the next save draws the marks as marks again
    assert b"/Subtype /Image" not in (tmp_path / "plain.pdf").read_bytes()


# R3. use_scale_x(sdata.formula(...)) found its way back over the range shown before a later set_range_x, so the
# chain stopped and advised the very set_range_x it had; the stop also offered the user's own formula as one that works.
@pytest.mark.parametrize("order", ["range first", "scale first"])
def test_r3_formula_scale_with_a_range_in_either_order(order):
    rows = pd.DataFrame({"a": [0.0, 1, 4, 9, 16], "b": [1.0, 2, 3, 4, 5]})
    chart = sdata.chart(rows).draw_dots(x="a", y="b")
    root = sdata.formula("x**0.5")
    chart = chart.set_range_x(0, None).use_scale_x(root) if order == "range first" \
        else chart.use_scale_x(root).set_range_x(0, None)
    ax = chart.as_matplotlib().axes[0]
    assert ax.get_xscale() == "function" and ax.get_xlim()[0] == 0
    assert ax.xaxis.get_transform().transform(np.array([4.0]))[0] == pytest.approx(2.0)


def test_r3_formula_scale_stop_gives_new_advice():
    rows = pd.DataFrame({"a": [0.0, 1, 4, 9, 16], "b": [1.0, 2, 3, 4, 5]})
    with pytest.raises(SimplydataError) as stop:  # no range: the margin reaches below 0
        sdata.chart(rows).draw_dots(x="a", y="b").use_scale_x(sdata.formula("x**0.5")).as_matplotlib()
    said = str(stop.value)
    assert "set_range_x(0, None)" in said and 'such as sdata.formula("x**0.5")' not in said
    with pytest.raises(SimplydataError) as stop:  # log(0) has no value: the range given does not suit the formula
        sdata.chart(rows).draw_dots(x="a", y="b").use_scale_x(sdata.formula("log(x)")).set_range_x(0, None) \
            .as_matplotlib()
    said = str(stop.value)
    assert "add chart.set_range_x(0, None)" not in said and "set_range_x" in said


# R4. draw_onto left out draw_border_round_page without a word.
def test_r4_draw_onto_stops_at_a_border_round_the_page():
    import matplotlib.pyplot as plt

    figure, ax = plt.subplots()
    with pytest.raises(SimplydataError, match=r"draw_border_round_page\(\) needs a figure of the chart's own"):
        marks_dots().draw_border_round_page(colour="red").draw_onto(ax)
    assert not ax.collections
    plt.close(figure)
