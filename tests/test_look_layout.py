"""Tests for colours, legends, the grid and the several-charts words."""

import numpy as np
import pytest
from matplotlib.colors import to_hex
from PIL import Image

import simplydata as sdata
from simplydata import SimplydataError


def _axes(fig):
    """All plotting panels of a figure or sub-figure (the root figure also lists its sub-figures' panels)."""
    return list(fig.axes)


def _bbox(artist, fig):
    return artist.get_window_extent(fig.canvas.get_renderer())


def _draw(fig):
    from matplotlib.backends.backend_agg import FigureCanvasAgg

    FigureCanvasAgg(fig).draw()


# ---------------------------------------------------------------- colours
def test_colour_applies(marks):
    fig = sdata.chart(marks).draw_dots(x="height", y="marks").use_colour("red")._render()
    face = fig.axes[0].collections[0].get_facecolor()[0]
    assert to_hex(face) == "#ff0000"


def test_color_spelling_and_option(marks):
    chart = sdata.chart(marks).use_color("green")
    assert chart._settings["colour"] == "green"


def test_colours_apply_to_groups(marks):
    fig = sdata.chart(marks).draw_bars(x="name", y="marks", colour="class").use_colours("crimson", "teal")._render()
    faces = {to_hex(p.get_facecolor()) for p in fig.axes[0].patches if p.get_height() > 0}
    assert faces == {to_hex("crimson"), to_hex("teal")}


def test_colours_accepts_a_list(marks):
    assert sdata.chart(marks).use_colors(["red", "#00ff00"])._settings["colours"] == ["red", "#00ff00"]


def test_misspelt_colour_suggests(marks):
    with pytest.raises(SimplydataError, match='Did you mean "blue"'):
        sdata.chart(marks).use_colour("bleu")
    with pytest.raises(SimplydataError, match="purple"):
        sdata.chart(marks).use_colours("red", "purpel")


def test_colours_needs_one(marks):
    with pytest.raises(SimplydataError, match="at least one"):
        sdata.chart(marks).use_colours()


# ---------------------------------------------------------------- grid
def test_show_and_hide_grid(marks):
    shown = sdata.chart(marks).draw_lines(x="test", y="marks").show_grid()._render().axes[0]
    assert any(line.get_visible() for line in shown.xaxis.get_gridlines())
    hidden = sdata.chart(marks).draw_lines(x="test", y="marks").hide_grid()._render().axes[0]
    assert not any(line.get_visible() for line in hidden.yaxis.get_gridlines())


# ---------------------------------------------------------------- legends
LEGEND = {"top": "put_legend_at_top", "bottom": "put_legend_at_bottom", "left": "put_legend_on_left",
          "right": "put_legend_on_right"}


@pytest.mark.parametrize("where", ["top", "bottom", "left", "right"])
def test_legend_outside_plot(marks, where):
    chart = sdata.chart(marks).draw_lines(x="test", y="marks", colour="name").write_title_on_top("T").label_x("Test")
    getattr(chart, LEGEND[where])()
    fig = chart._render()
    _draw(fig)
    ax = fig.axes[0]
    assert ax.get_legend() is None
    assert len(fig.legends) == 1
    leg, plot = _bbox(fig.legends[0], fig), _bbox(ax, fig)
    assert not leg.overlaps(plot)
    side = {"top": leg.y0 >= plot.y1, "bottom": leg.y1 <= plot.y0,
            "left": leg.x1 <= plot.x0, "right": leg.x0 >= plot.x1}
    assert side[where]
    labels = [t.get_text() for t in fig.legends[0].get_texts()]
    assert {"Asha", "Ben", "Chen", "Dina"} <= set(labels)


def test_legend_bottom_is_below_x_label_and_one_row(marks):
    fig = sdata.chart(marks).draw_lines(x="test", y="marks", colour="name").label_x("Test").put_legend_at_bottom()._render()
    _draw(fig)
    leg = fig.legends[0]
    assert _bbox(leg, fig).y1 <= _bbox(fig.axes[0].xaxis.label, fig).y0
    ys = {round(t.get_window_extent().y0) for t in leg.get_texts()}
    assert len(ys) == 1


def test_legend_top_keeps_title_above(marks):
    fig = sdata.chart(marks).draw_lines(x="test", y="marks", colour="name").write_title_on_top("Marks").put_legend_at_top()._render()
    assert fig.legends[0].get_title().get_text() == "Marks"


def test_one_legend_for_all_panels_without_overlap(marks):
    chart = (sdata.chart(marks).draw_bars(x="name", y="marks", colour="class").draw_one_chart_for_each_group_in("test")
             .write_title_on_top("Big title").label_x("Student").label_y("Marks"))
    for where in ("top", "bottom", "left", "right"):
        getattr(chart, LEGEND[where])()
        fig = chart._render()
        _draw(fig)
        assert all(ax.get_legend() is None for ax in fig.axes)
        assert len(fig.legends) == 1
        leg = _bbox(fig.legends[0], fig)
        for ax in fig.axes:
            assert not leg.overlaps(_bbox(ax, fig))
        texts = [t for t in (fig._suptitle, fig._supxlabel, fig._supylabel) if t is not None and t.get_visible()]
        for t in texts:
            assert not leg.overlaps(_bbox(t, fig)), where


def test_hide_legend(marks):
    fig = sdata.chart(marks).draw_lines(x="test", y="marks", colour="name").hide_legend()._render()
    assert fig.axes[0].get_legend() is None and not fig.legends


def test_default_legend_kept(marks):
    fig = sdata.chart(marks).draw_lines(x="test", y="marks", colour="name")._render()
    assert fig.axes[0].get_legend() is not None and not fig.legends


def test_last_legend_word_wins(marks):
    fig = sdata.chart(marks).draw_lines(x="test", y="marks", colour="name").put_legend_at_top().hide_legend()._render()
    assert not fig.legends


def test_legend_takes_twin_axis_entries(marks):
    from simplydata._core import PHASES

    def add_twin(ctx):
        twin = ctx.ax.twinx()
        twin.plot([1, 2, 3], [5, 6, 7], label="rain")
        twin.legend()
        ctx.store["second_y"] = twin

    chart = sdata.chart(marks).draw_lines(x="test", y="marks", colour="class").put_legend_on_right()
    chart._add("second_y", "extra", add_twin)
    fig = chart._render()
    labels = [t.get_text() for t in fig.legends[0].get_texts()]
    assert "rain" in labels and "A" in labels
    assert PHASES["finish"] > PHASES["extra"]


# ---------------------------------------------------------------- colour bar label
def test_label_colour_bar(marks):
    def fake_heatmap(ctx):
        image = ctx.ax.imshow(np.arange(9).reshape(3, 3))
        ctx.store["colour_bar"] = ctx.fig.colorbar(image, ax=ctx.ax)

    chart = sdata.chart(marks).label_colour_bar("Depth (m)")
    chart._add("heatmap", "draw", fake_heatmap)
    fig = chart._render()
    assert any(ax.get_ylabel() == "Depth (m)" for ax in fig.axes)


def test_label_colour_bar_without_bar(marks):
    with pytest.raises(SimplydataError, match="colour bar"):
        sdata.chart(marks).draw_bars(x="name", y="marks").label_colour_bar("x")._render()


# ---------------------------------------------------------------- one_per
def test_one_chart_per_panels_and_titles(marks):
    fig = sdata.chart(marks).draw_bars(x="name", y="marks").draw_one_chart_for_each_group_in("test")._render()
    visible = [ax for ax in fig.axes if ax.get_visible()]
    assert len(visible) == 3
    assert [ax.get_title() for ax in visible] == ["test = 1", "test = 2", "test = 3"]


def test_one_chart_per_columns_and_size(marks):
    chart = sdata.chart(marks).draw_bars(x="name", y="marks").draw_one_chart_for_each_group_in("name", per_row=2)
    fig = chart._render()
    assert len([ax for ax in fig.axes if ax.get_visible()]) == 4
    assert chart._settings["height"] > 6  # two rows: grew taller


def test_one_chart_per_keeps_user_size(marks):
    chart = sdata.chart(marks).set_size(5, 4).draw_bars(x="name", y="marks").draw_one_chart_for_each_group_in("test")
    assert (chart._settings["width"], chart._settings["height"]) == (5.0, 4.0)


def test_one_chart_per_row_column(marks):
    fig = sdata.chart(marks).draw_dots(x="height", y="marks").draw_one_chart_for_each_group_in(down="class", across="test")._render()
    assert len(fig.axes) == 6
    assert fig.axes[0].get_title() == "class = A, test = 1"


def test_one_chart_per_errors(marks):
    chart = sdata.chart(marks)
    with pytest.raises(SimplydataError, match="needs a column"):
        chart.draw_one_chart_for_each_group_in()
    with pytest.raises(SimplydataError, match='Did you mean "class"'):
        chart.draw_one_chart_for_each_group_in("clas")
    with pytest.raises(SimplydataError, match="whole number"):
        chart.draw_one_chart_for_each_group_in("class", per_row=0)
    with pytest.raises(SimplydataError, match="not both"):
        chart.draw_one_chart_for_each_group_in("class", down="test")
    with pytest.raises(SimplydataError, match="True or"):
        chart.draw_one_chart_for_each_group_in("class", same_y="yes")


# ---------------------------------------------------------------- pages
def test_side_by_side(marks, tmp_path):
    a = sdata.chart(marks).draw_bars(x="name", y="marks").write_title_on_top("Bars")
    b = sdata.chart(marks).draw_lines(x="test", y="marks").write_title_on_top("Lines").label_y("Marks")
    page = sdata.put_side_by_side(a, b).write_title_on_top("Both")
    fig = page._render()
    axes = _axes(fig)
    assert [ax.get_title() for ax in axes] == ["Bars", "Lines"]
    assert axes[1].get_ylabel() == "Marks"
    assert fig.get_suptitle() == "Both"
    _draw(fig)
    left, right = (_bbox(ax, fig) for ax in axes)
    assert left.x1 < right.x0
    page.save(tmp_path / "both.png")
    assert (tmp_path / "both.png").stat().st_size > 0
    assert page._repr_png_()[:4] == b"\x89PNG"


def test_one_above_other_and_same_x(marks):
    a = sdata.chart(marks).draw_lines(x="test", y="marks")
    b = sdata.chart(marks[marks["test"] < 3]).draw_lines(x="test", y="height")
    fig = sdata.put_one_above_other(a, b, same_x=True)._render()
    top, bottom = _axes(fig)
    _draw(fig)
    assert _bbox(top, fig).y0 > _bbox(bottom, fig).y1
    assert top.get_xlim() == bottom.get_xlim()


def test_grid_same_y_and_legends_stay_with_their_chart(marks):
    charts = [sdata.chart(marks).draw_bars(x="name", y="marks", colour="class").put_legend_at_bottom(),
              sdata.chart(marks).draw_bars(x="class", y="height"),
              sdata.chart(marks).draw_dots(x="height", y="marks"),
              sdata.chart(marks).draw_bars(x="name", y="marks").draw_one_chart_for_each_group_in("test")]
    page = sdata.put_in_rows_and_columns(*charts, per_row=2, same_y=True)
    fig = page._render()
    assert len(fig.subfigs) == 4
    assert len(fig.subfigs[0].legends) == 1 and not fig.subfigs[1].legends
    assert len({ax.get_ylim() for ax in _axes(fig)}) == 1
    assert len(_axes(fig.subfigs[3])) == 3


def test_page_style_and_size(marks):
    a = sdata.chart(marks).draw_bars(x="name", y="marks")
    page = sdata.put_side_by_side(a, a).set_size(10, 4).use_style("dark")
    fig = page._render()
    assert tuple(fig.get_size_inches()) == (10, 4)
    assert to_hex(_axes(fig)[0].get_facecolor()) == "#1e1e1e"


def test_page_errors(marks):
    a = sdata.chart(marks).draw_bars(x="name", y="marks")
    with pytest.raises(SimplydataError, match="needs some charts"):
        sdata.put_side_by_side()
    with pytest.raises(SimplydataError, match="sdata.chart"):
        sdata.put_in_rows_and_columns(a, "b")
    # a page inside a page is drawn as one part since matplotlib gallery batch 4 (approved by Manish 2026-11-29;
    # it was refused before): its two charts and the third make three panels in two parts
    nested = sdata.put_in_rows_and_columns(sdata.put_side_by_side(a, a), a)._render()
    assert len(_axes(nested)) == 3 and len(nested.subfigs) == 2 and len(nested.subfigs[0].subfigs) == 2
    with pytest.raises(SimplydataError, match="whole number"):
        sdata.put_in_rows_and_columns(a, a, per_row=0)
    with pytest.raises(SimplydataError, match="title_top"):
        sdata.put_side_by_side(a, a).title_topp("x")


def test_page_accepts_a_list(marks):
    a = sdata.chart(marks).draw_bars(x="name", y="marks")
    assert len(_axes(sdata.put_side_by_side([a, a])._render())) == 2


# ---------------------------------------------------------------- zoom box
def test_zoom_box(marks):
    fig = sdata.chart(marks).draw_lines(x="height", y="marks").add_zoom_box(x_between=[145, 155], y_between=[40, 80])._render()
    ax = fig.axes[0]
    inset = ax.child_axes[0]
    assert inset.get_xlim() == (145, 155) and inset.get_ylim() == (40, 80)
    assert len(inset.lines) == 1  # the chart's line, drawn again
    assert inset.get_legend() is None


def test_zoom_box_errors(marks):
    chart = sdata.chart(marks)
    with pytest.raises(SimplydataError, match="two different numbers"):
        chart.add_zoom_box(x_between=[2, 2], y_between=[0, 1])
    with pytest.raises(SimplydataError, match='where="top left"'):
        chart.add_zoom_box(x_between=[1, 2], y_between=[0, 1], where="top lft")
    with pytest.raises(SimplydataError, match="numbers in x_between"):
        chart.add_zoom_box(x_between=["a", 2], y_between=[0, 1])
    with pytest.raises(SimplydataError, match="two numbers"):
        chart.add_zoom_box(x_between=2, y_between=[0, 1])
    with pytest.raises(SimplydataError, match=r"needs y_between=\[low, high\]"):
        chart.add_zoom_box(x_between=[1, 2])
    with pytest.raises(SimplydataError, match="has no option called x_too"):
        chart.add_zoom_box(x_between=[1, 2], x_too=3)


def test_zoom_box_span_order_does_not_matter(marks):
    fig = sdata.chart(marks).draw_lines(x="height", y="marks").add_zoom_box(x_between=(155, 145), y_between=[80, 40])._render()
    assert fig.axes[0].child_axes[0].get_xlim() == (145, 155)


# ---------------------------------------------------------------- animation
def _frames(path):
    with Image.open(path) as im:
        return im.n_frames, im.info.get("duration")


def test_animate_gif_frames(marks, tmp_path):
    chart = sdata.chart(marks).draw_dots(x="height", y="marks", colour="class").animate(over="test", seconds_per_frame=0.5)
    path = tmp_path / "growth.gif"
    chart.save(path)
    n, duration = _frames(path)
    assert n == 3
    assert duration == 500


def test_animate_build_up_builds_up(marks):
    chart = sdata.chart(marks).draw_dots(x="height", y="marks").animate(over="test", build_up=True)
    frames = list(chart._frames())
    assert [len(t) for _, t in frames] == [8, 16, 24]
    chart2 = sdata.chart(marks).draw_dots(x="height", y="marks").animate(over="test")
    assert [len(t) for _, t in chart2._frames()] == [8, 8, 8]


def test_animate_fixed_ranges_and_last_frame(marks):
    still = sdata.chart(marks).draw_dots(x="height", y="marks")._render().axes[0]
    chart = sdata.chart(marks).draw_dots(x="height", y="marks").animate(over="test").write_title_on_top("Growth")
    ax = chart._render().axes[0]
    assert np.allclose(ax.get_xlim(), still.get_xlim()) and np.allclose(ax.get_ylim(), still.get_ylim())
    assert ax.get_title() == "Growth  (test: 3)"
    assert len(ax.collections[0].get_offsets()) == 8


def test_animate_with_one_chart_per(marks, tmp_path):
    chart = sdata.chart(marks).draw_bars(x="name", y="marks").draw_one_chart_for_each_group_in("class").animate(over="test")
    chart.save(tmp_path / "a.gif")
    assert _frames(tmp_path / "a.gif")[0] == 3


def test_gif_without_animate(marks, tmp_path):
    with pytest.raises(SimplydataError, match="animate"):
        sdata.chart(marks).draw_bars(x="name", y="marks").save(tmp_path / "x.gif")


def test_animate_errors(marks):
    chart = sdata.chart(marks)
    with pytest.raises(SimplydataError, match='Did you mean "test"'):
        chart.animate(over="tset")
    with pytest.raises(SimplydataError, match="bigger than 0"):
        chart.animate(over="test", seconds_per_frame=0)
    with pytest.raises(SimplydataError, match="nothing to animate"):
        sdata.chart(marks[marks["test"] == 1]).animate(over="test")


def test_dark_style_uses_dark_colours():
    import simplydata as sdata
    from simplydata._style import palette
    chart = sdata.chart().draw_bars(x=["a", "b"], y=[1, 2]).use_style("dark")
    face = chart._render().axes[0].patches[0].get_facecolor()
    from matplotlib.colors import to_rgba
    assert np.allclose(face, to_rgba(palette({"style": "dark"})[0]))
