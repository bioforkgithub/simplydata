"""Fix batch "silent wrong answers": the chart cases (seaborn and matplotlib user-guide maps, 2026-11-30).

Each test here failed on 272d8ee, where simplydata drew a wrong or misleading chart without a word. Now it draws
what seaborn or matplotlib would draw, or stops with a plain message that shows the possible readings.
"""

from __future__ import annotations

import matplotlib

matplotlib.use("Agg")

import pytest  # noqa: E402
from matplotlib.colors import to_hex  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

import simplydata as sdata  # noqa: E402
from simplydata import SimplydataError  # noqa: E402


def _hex(colour):
    import numpy as np

    if isinstance(colour, str):
        return to_hex(colour)
    array = np.asarray(colour, dtype=float)
    if array.ndim == 2:
        array = array[0]
    return to_hex(array)


def _handle_colour(handle):
    if isinstance(handle, Patch):
        return _hex(handle.get_facecolor())
    if hasattr(handle, "get_color"):
        return _hex(handle.get_color())
    return _hex(handle.get_facecolor())


def _legend_colours(legend):
    return {text.get_text(): _handle_colour(h) for text, h in zip(legend.get_texts(), legend.legend_handles)}


def _small_table():
    # "Yes" turns up first at time D, "No" first at time L: each small chart used to colour in its own order
    return sdata.table({"day": ["a", "a", "b", "b", "a", "b"], "v": [1, 2, 3, 4, 5, 6],
                        "smoker": ["Yes", "No", "No", "Yes", "No", "Yes"], "time": ["D", "D", "L", "L", "D", "L"]})


# ---------------------------------------------------------------- 1. small charts: one colour per group
@pytest.mark.parametrize("word", ["draw_bars", "draw_all_dots", "draw_dots", "draw_lines", "draw_boxes"])
def test_small_charts_give_a_group_the_same_colour_in_every_chart(word):
    chart = getattr(sdata.chart(_small_table()), word)(x="day", y="v", colour="smoker")
    fig = chart.draw_one_chart_for_each_group_in("time")._render()
    first, second = (_legend_colours(ax.get_legend()) for ax in fig.axes)
    assert first == second
    assert list(first) == ["Yes", "No"]  # the order of the whole table


def test_small_charts_keep_colours_when_a_group_is_missing_from_one_chart():
    table = sdata.table({"day": ["a", "b", "a", "b", "a"], "v": [1, 2, 3, 4, 5],
                         "smoker": ["Yes", "No", "Maybe", "Yes", "No"], "time": ["D", "D", "L", "L", "L"]})
    fig = sdata.chart(table).draw_dots(x="day", y="v", colour="smoker") \
        .draw_one_chart_for_each_group_in("time")._render()
    first, second = (_legend_colours(ax.get_legend()) for ax in fig.axes)
    for name in set(first) & set(second):
        assert first[name] == second[name]
    assert first["Yes"] != second.get("Maybe")


def test_small_charts_with_one_legend():
    fig = sdata.chart(_small_table()).draw_bars(x="day", y="v", colour="smoker") \
        .draw_one_chart_for_each_group_in("time", with_one_legend=True)._render()
    assert all(ax.get_legend() is None for ax in fig.axes)
    assert len(fig.legends) == 1
    assert [t.get_text() for t in fig.legends[0].get_texts()] == ["Yes", "No"]
    assert fig.legends[0].get_title().get_text() == "smoker"
    with pytest.raises(SimplydataError, match="with_one_legend"):
        sdata.chart(_small_table()).draw_one_chart_for_each_group_in("time", with_one_legend="yes")


# ---------------------------------------------------------------- 2. a tuple of numbers is one colour
def test_a_tuple_of_three_numbers_is_one_colour(capsys):
    fig = sdata.chart().draw_lines(x=[0, 1, 2], y=[0, 1, 0], colour=(0.1, 0.2, 0.5))._render()
    lines = [line for line in fig.axes[0].lines if len(line.get_xdata())]
    assert len(lines) == 1
    assert _hex(lines[0].get_color()) == to_hex((0.1, 0.2, 0.5))
    assert fig.axes[0].get_legend() is None
    assert "one colour" in capsys.readouterr().out


def test_a_tuple_of_four_numbers_is_one_see_through_colour():
    fig = sdata.chart().draw_lines(x=[0, 1, 2], y=[0, 1, 0], colour=(0.1, 0.2, 0.5, 0.3))._render()
    lines = [line for line in fig.axes[0].lines if len(line.get_xdata())]
    assert len(lines) == 1
    assert _hex(lines[0].get_color()) == to_hex((0.1, 0.2, 0.5))


def test_a_tuple_of_numbers_from_0_to_255_stops_and_shows_both_readings():
    with pytest.raises(SimplydataError) as found:
        sdata.chart().draw_lines(x=[0, 1, 2], y=[0, 1, 0], colour=(25, 50, 128))
    message = str(found.value)
    assert "0 to 1" in message and "colour=[25, 50, 128]" in message


# ---------------------------------------------------------------- 3. colour names paint those colours
def test_a_colour_name_with_capitals_and_spaces_is_that_colour():
    fig = sdata.chart().draw_lines(x=[0, 1, 2], y=[0, 1, 0], colour="Sky Blue")._render()
    assert _hex(fig.axes[0].lines[0].get_color()) == to_hex("skyblue")


def test_a_list_of_colour_names_paints_those_colours():
    fig = sdata.chart().draw_bars(x=["a", "b", "c"], y=[1, 2, 3], colour=["red", "green", "blue"])._render()
    faces = [_hex(p.get_facecolor()) for p in fig.axes[0].patches if p.get_height() > 0]
    assert faces == [to_hex("red"), to_hex("green"), to_hex("blue")]
    assert fig.axes[0].get_legend() is None  # the colours are the meaning; a legend of their names says nothing


def test_a_column_of_colour_names_paints_those_colours():
    table = sdata.table({"k": ["a", "b", "c"], "v": [1, 2, 3], "c": ["red", "Dark Green", "#0000ff"]})
    fig = sdata.chart(table).draw_dots(x="k", y="v", colour="c")._render()
    faces = [_hex(f) for f in fig.axes[0].collections[0].get_facecolors()]
    assert faces == [to_hex("red"), to_hex("darkgreen"), to_hex("#0000ff")]


# ---------------------------------------------------------------- 4. a number column: a colour scale
@pytest.mark.parametrize("word", ["draw_dots", "draw_lines"])
def test_a_number_column_with_many_values_gives_a_colour_scale(word, capsys):
    table = sdata.table({"x": list(range(30)), "y": [v % 7 for v in range(30)], "m": [v * 1.5 for v in range(30)]})
    fig = getattr(sdata.chart(table), word)(x="x", y="y", colour="m")._render()
    assert len(fig.axes) == 2  # the chart and its colour bar
    assert fig.axes[1].get_ylabel() == "m"
    legend = fig.axes[0].get_legend()
    assert legend is None or len(legend.get_texts()) < 30
    out = capsys.readouterr().out
    assert "colour scale" in out and "30 different numbers" in out


def test_a_number_column_with_few_values_keeps_one_colour_per_group():
    table = sdata.table({"x": [1, 2, 3, 4], "y": [1, 2, 3, 4], "g": [1, 2, 1, 2]})
    fig = sdata.chart(table).draw_dots(x="x", y="y", colour="g")._render()
    assert len(fig.axes) == 1
    assert [t.get_text() for t in fig.axes[0].get_legend().get_texts()] == ["1", "2"]


# ---------------------------------------------------------------- 5. y= a list of columns: one line or box each
def test_lines_with_y_a_list_of_columns_draw_one_line_per_column():
    wide = sdata.table({"a": [1, 2, 3], "b": [3, 2, 1], "c": [2, 2, 2]})
    fig = sdata.chart(wide).draw_lines(x="a", y=["b", "c", "a"])._render()
    ax = fig.axes[0]
    drawn = [line for line in ax.lines if len(line.get_xdata()) == 3]
    assert len(drawn) == 3
    assert [list(line.get_ydata()) for line in drawn] == [[3, 2, 1], [2, 2, 2], [1, 2, 3]]
    assert [t.get_text() for t in ax.get_legend().get_texts()] == ["b", "c", "a"]


def test_boxes_with_y_a_list_of_columns_draw_one_box_per_column():
    wide = sdata.table({"n": list(range(12)), "Jan": list(range(12)), "Feb": list(range(10, 22)),
                        "Mar": list(range(20, 32))})
    fig = sdata.chart(wide).draw_boxes(y=["Jan", "Feb", "Mar"])._render()
    ax = fig.axes[0]
    assert [t.get_text() for t in ax.get_xticklabels()] == ["Jan", "Feb", "Mar"]
    assert len([p for p in ax.patches]) == 3


def test_y_a_list_of_columns_on_other_charts_stops_and_shows_both_readings():
    wide = sdata.table({"a": [1, 2, 3], "b": [3, 2, 1], "c": [2, 2, 2]})
    with pytest.raises(SimplydataError) as found:
        sdata.chart(wide).draw_bars(x="a", y=["b", "c", "a"])
    message = str(found.value)
    assert "column names" in message and "gather_into_rows" in message


# ---------------------------------------------------------------- 6. bars that average rows say so
def test_bars_that_average_rows_say_so(capsys):
    sdata.chart().draw_bars(x=[1, 2, 2, 3], y=[3, 1, 5, 2])._render()
    out = capsys.readouterr().out
    assert "average" in out and "1 to 2 rows" in out


def test_bars_with_one_row_each_or_a_chosen_show_print_no_note(capsys):
    sdata.chart().draw_bars(x=[1, 2, 3], y=[3, 1, 2])._render()
    sdata.chart().draw_bars(x=[1, 2, 2, 3], y=[3, 1, 5, 2], show="average")._render()
    assert "rows per bar" not in capsys.readouterr().out


# ---------------------------------------------------------------- 7. unknown values are refused
def test_with_dots_takes_only_true_or_false():
    with pytest.raises(SimplydataError) as found:
        sdata.chart(_small_table()).draw_lines(x="day", y="v", colour="smoker", with_dots="time")
    message = str(found.value)
    assert "with_dots=True" in message and "with_dots=False" in message


# ---------------------------------------------------------------- more of the same cases
def test_a_column_of_colour_names_keeps_its_legend_and_says_so(capsys):
    # a column may mean something else too ("orange", "lime"): its legend stays, and a note says how it is read
    table = sdata.table({"k": ["a", "b"], "v": [1, 2], "fruit": ["orange", "lime"]})
    fig = sdata.chart(table).draw_bars(x="k", y="v", colour="fruit")._render()
    assert [t.get_text() for t in fig.axes[0].get_legend().get_texts()] == ["orange", "lime"]
    assert "colour names" in capsys.readouterr().out


def test_small_charts_share_one_colour_scale_for_a_number_column():
    table = sdata.table({"x": list(range(40)), "y": list(range(40)), "m": list(range(40)),
                         "half": ["low"] * 20 + ["high"] * 20})
    fig = sdata.chart(table).draw_dots(x="x", y="y", colour="m").draw_one_chart_for_each_group_in("half")._render()
    bars = [ax for ax in fig.axes if ax.get_ylabel() == "m"]
    assert len(bars) == 2
    assert bars[0].get_ylim() == pytest.approx(bars[1].get_ylim())
    assert bars[0].get_ylim() == pytest.approx((0, 39))


def test_violins_with_y_a_list_of_columns_draw_one_violin_per_column(capsys):
    wide = sdata.table({"Jan": [1.0, 2, 3, 4], "Feb": [2.0, 3, 4, 6], "Mar": [5.0, 1, 2, 3]})
    fig = sdata.chart(wide).draw_violins(y=["Jan", "Feb", "Mar"])._render()
    assert [t.get_text() for t in fig.axes[0].get_xticklabels()] == ["Jan", "Feb", "Mar"]


def test_lines_with_as_many_column_names_as_rows_say_how_they_are_read(capsys):
    wide = sdata.table({"a": [1, 2, 3], "b": [3, 2, 1], "c": [2, 2, 2]})
    sdata.chart(wide).draw_lines(x="a", y=["b", "c", "a"])
    assert "draws each column as its own line" in capsys.readouterr().out
    with pytest.raises(SimplydataError, match="each column its own colour, so it takes no colour="):
        sdata.chart(wide).draw_lines(x="a", y=["b", "c"], colour="a")


def test_bars_averaged_in_small_charts_give_one_note(capsys):
    table = sdata.table({"k": ["a", "a", "b", "a", "b", "b"], "v": [1, 2, 3, 4, 5, 6],
                         "half": ["L", "L", "L", "R", "R", "R"]})
    sdata.chart(table).draw_bars(x="k", y="v").draw_one_chart_for_each_group_in("half")._render()
    out = capsys.readouterr().out
    assert out.count("Note: each bar is the average") == 1
    assert "1 to 2 rows per bar" in out


# ---------------------------------------------------------------- review of the batch (2026-11-30)
@pytest.mark.parametrize("draw", [
    lambda chart: chart.draw_lines(x="year", y=["Jan", "Feb"], colour="navy"),
    lambda chart: chart.draw_boxes(x="year", y=["Jan", "Feb"], colour="navy"),
    lambda chart: chart.draw_violins(x="year", y=["Jan", "Feb"], colour="navy"),
])
def test_one_colour_with_columns_that_get_their_own_colours_stops(draw):
    # colour="navy" was quietly left out: each column kept its own colour
    wide = sdata.table({"year": [2000, 2000, 2001, 2001], "Jan": [1.0, 2, 3, 4], "Feb": [2.0, 3, 4, 6]})
    with pytest.raises(SimplydataError) as found:
        draw(sdata.chart(wide))
    message = str(found.value)
    assert "gives each column its own colour, so it takes no colour=" in message
    assert "To colour by something else" in message and "gather_into_rows" in message


def test_one_colour_on_boxes_of_columns_without_x_still_paints_them():
    wide = sdata.table({"Jan": [1.0, 2, 3, 4], "Feb": [2.0, 3, 4, 6]})
    fig = sdata.chart(wide).draw_boxes(y=["Jan", "Feb"], colour="navy")._render()
    assert {_hex(p.get_facecolor()) for p in fig.axes[0].patches} == {to_hex("navy")}


def test_with_dots_takes_numpys_true_and_false():
    import numpy as np

    table = sdata.table({"x": [1, 2, 3], "y": [3, 1, 2]})
    with_dots = sdata.chart(table).draw_lines(x="x", y="y", with_dots=np.True_)._render()
    assert [line.get_marker() for line in with_dots.axes[0].lines if len(line.get_xdata()) == 3] != ["None"]
    plain = sdata.chart(table).draw_lines(x="x", y="y", with_dots=np.False_)._render()
    assert [line.get_marker() for line in plain.axes[0].lines if len(line.get_xdata()) == 3] == ["None"]
