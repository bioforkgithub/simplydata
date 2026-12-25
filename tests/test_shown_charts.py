"""Small faults in how charts are drawn and shown (2026-12-25)."""
import numpy as np
import pandas as pd
import pytest

import simplydata as sdata
from simplydata import SimplydataError


def _names(chart):
    """The names written on the chart, each with the place it points at."""
    ax = chart._render().axes[0]
    return {t.get_text(): tuple(float(v) for v in t.xy) for t in ax.texts
            if getattr(t, "simplydata_part", None) == "name on dot"}


def _dots(chart):
    """The places of the dots matplotlib drew on the lines."""
    ax = chart._render().axes[0]
    found = [np.column_stack([ax.xaxis.convert_units(line.get_xdata()), line.get_ydata()]).astype(float)
             for line in ax.lines if line.get_marker() == "o" and len(line.get_xdata())]
    return {tuple(row) for row in np.round(np.concatenate(found), 9)}


# ------------------------------------------------- write_names_on_dots after draw_lines(with_dots=True)
TRIP = {"hour": [3, 1, 2, 4], "km": [30.0, 5.0, 40.0, 60.0], "place": ["Bridge", "Home", "Lake", "Town"]}


@pytest.mark.parametrize("polars", [False, True])
@pytest.mark.parametrize("options", [{}, {"joined_by": "steps"}, {"joined_by": "smooth curve"}, {"in_row_order": True},
                                     {"empty_cells": "break the line"}, {"dashed": True}, {"show": "median"}])
def test_names_are_written_at_the_dots_of_a_line(options, polars):
    table = sdata.table(TRIP)
    table = sdata.table(table.as_polars()) if polars else table
    chart = sdata.chart(table).draw_lines(x="hour", y="km", with_dots=True, **options).write_names_on_dots("place")
    found = _names(chart)
    assert found == {"Bridge": (3, 30), "Home": (1, 5), "Lake": (2, 40), "Town": (4, 60)}
    assert set(found.values()) == _dots(chart)


def test_names_on_a_line_as_a_list_and_with_groups_or_dates_on_x():
    chart = sdata.chart(sdata.table(TRIP)).draw_lines(x="hour", y="km", with_dots=True)
    assert _names(chart.write_names_on_dots(["c", "a", "b", "d"])) == {"c": (3, 30), "a": (1, 5), "b": (2, 40),
                                                                        "d": (4, 60)}
    days = pd.DataFrame({"day": pd.to_datetime(["2026-01-01", "2026-01-03"]), "km": [1.0, 2.0], "who": ["Ann", "Bo"]})
    chart = sdata.chart(days).draw_lines(x="day", y="km", with_dots=True).write_names_on_dots("who")
    assert set(_names(chart)) == {"Ann", "Bo"} and set(_names(chart).values()) == _dots(chart)
    chart = sdata.chart(days).draw_lines(x="who", y="km", with_dots=True).write_names_on_dots("who")
    assert _names(chart) == {"Ann": (0, 1), "Bo": (1, 2)}


def test_the_rows_of_one_dot_share_one_name_at_the_number_the_line_shows():
    table = sdata.table({"month": [1, 1, 2, 2], "city": ["Oslo", "Rome"] * 2, "rain": [10.0, 30.0, 20.0, 60.0],
                         "season": ["cold", "cold", "mild", "mild"]})
    for show, at in (("average", (20, 40)), ("total", (40, 80)), ("biggest", (30, 60))):
        chart = sdata.chart(table).draw_lines(x="month", y="rain", with_dots=True, show=show)
        assert _names(chart.write_names_on_dots("season")) == {"cold": (1, at[0]), "mild": (2, at[1])}
        assert _dots(chart) == {(1, at[0]), (2, at[1])}
    chart = sdata.chart(table).draw_lines(x="month", y="rain", with_dots=True).write_names_on_dots("city")
    with pytest.raises(SimplydataError, match="several rows with different names"):
        chart._render()
    # a line for each city: each row is a dot of its own
    for option in ({"colour": "city"}, {"dashed": "city"}, {"one_line_for_each": "city"}):
        chart = sdata.chart(table).draw_lines(x="month", y="rain", with_dots=True, **option)
        chart.write_names_on_dots(["a", "b", "c", "d"])
        assert _names(chart) == {"a": (1, 10), "b": (1, 30), "c": (2, 20), "d": (2, 60)}


def test_names_on_the_lines_of_several_columns_and_empty_cells():
    table = sdata.table({"day": [1, 2, 3], "north": [1.0, 5.0, 9.0], "south": [30.0, 20.0, 10.0]})
    chart = sdata.chart(table).draw_lines(x="day", y=["north", "south"], with_dots=True)
    texts = [(t.get_text(), tuple(t.xy)) for t in chart.write_names_on_dots("day")._render().axes[0].texts]
    assert sorted(texts) == [("1", (1, 1)), ("1", (1, 30)), ("2", (2, 5)), ("2", (2, 20)), ("3", (3, 9)), ("3", (3, 10))]
    gaps = sdata.table({"x": [1, 2, 3], "y": [1.0, None, 3.0], "who": ["Ann", "Bo", "Cy"]})
    chart = sdata.chart(gaps).draw_lines(x="x", y="y", with_dots=True).write_names_on_dots("who")
    assert _names(chart) == {"Ann": (1, 1), "Cy": (3, 3)}


@pytest.mark.parametrize("options, advice", [({}, "with_dots=True"), ({"with_dots_every": 2}, "with_dots_every="),
                                             ({"with_dots": True, "colour_changes_with": "km"}, "colour_changes_with=")])
def test_a_line_without_all_its_dots_still_stops_with_advice(options, advice):
    chart = sdata.chart(sdata.table(TRIP)).draw_lines(x="hour", y="km", **options)
    with pytest.raises(SimplydataError, match=advice):
        chart.write_names_on_dots("place")
    chart = sdata.chart(sdata.table(TRIP)).write_names_on_dots("place")  # the words in the other order
    with pytest.raises(SimplydataError, match="last chart type is lines"):
        chart.draw_lines(x="hour", y="km", **options)._render()


# ------------------------------------------------- charts that share an axis line up on the page
SIZES = {"x": [1, 2, 3], "small": [1.0, 2.0, 3.0], "big": [100000.0, 200000.0, 300000.0], "kind": ["a", "b", "c"]}


def _pair(second="draw_lines", **options):
    table = sdata.table(SIZES)
    return sdata.chart(table).draw_lines(x="x", y="small"), getattr(sdata.chart(table), second)(x="x", y="big", **options)


def _places(page, times=1):
    """Where the panels are on the finished picture, in points of the canvas."""
    from matplotlib.backends.backend_agg import FigureCanvasAgg

    fig = page._render()
    canvas = FigureCanvasAgg(fig)
    for _ in range(times):
        canvas.draw()
    return [ax.get_window_extent() for ax in fig.get_axes() if getattr(ax, "_colorbar", None) is None]


@pytest.mark.parametrize("options", [{}, {"with_no_gaps": True}, {"with_letters": True}, {"gap": 30}])
@pytest.mark.parametrize("times", [1, 3])
def test_charts_above_each_other_with_the_same_x_line_up(options, times):
    top, bottom = _places(sdata.put_one_above_other(*_pair(), same_x=True, **options), times)
    assert (top.x0, top.x1) == pytest.approx((bottom.x0, bottom.x1), abs=0.01)
    assert top.y0 >= bottom.y1 - 0.01 and top.width > 300


def test_charts_line_up_with_a_colour_bar_and_a_second_y_axis():
    page = sdata.put_one_above_other(*_pair("draw_dots", colour="big"), same_x=True)
    top, bottom = _places(page)
    assert (top.x0, top.x1) == pytest.approx((bottom.x0, bottom.x1), abs=0.01)
    first, second = _pair()
    places = _places(sdata.put_one_above_other(first.add_second_y("big"), second, same_x=True))
    assert len(places) == 3
    for box in places[1:]:
        assert (box.x0, box.x1) == pytest.approx((places[0].x0, places[0].x1), abs=0.01)


def test_charts_side_by_side_and_in_a_grid_line_up_on_the_axis_they_share():
    first, second = _pair()
    left, right = _places(sdata.put_side_by_side(first.label_x("one\ntwo\nthree"), second, same_y=True))
    assert (left.y0, left.y1) == pytest.approx((right.y0, right.y1), abs=0.01)
    a, b = _pair()
    c, d = _pair()
    page = sdata.put_in_rows_and_columns(a, b, d, c.label_x("one\ntwo"), per_row=2, same_x=True, same_y=True)
    a, b, d, c = _places(page)
    for one, other in ((a, d), (b, c)):
        assert (one.x0, one.x1) == pytest.approx((other.x0, other.x1), abs=0.01)
    for one, other in ((a, b), (d, c)):
        assert (one.y0, one.y1) == pytest.approx((other.y0, other.y1), abs=0.01)


def test_charts_that_do_not_share_an_axis_keep_their_own_room():
    top, bottom = _places(sdata.put_one_above_other(*_pair()))
    assert bottom.x0 > top.x0 + 5


# ------------------------------------------------- ticks placed on a log scale keep their numbers
def _tick_numbers(chart, axis="y"):
    """The tick numbers on the finished picture, by place, and what is written at the small ticks between them."""
    from matplotlib.backends.backend_agg import FigureCanvasAgg

    fig = chart._render()
    FigureCanvasAgg(fig).draw()
    axis = getattr(fig.axes[0], axis + "axis")
    big = {round(float(v), 6): t.get_text() for v, t in zip(axis.get_majorticklocs(), axis.get_majorticklabels())}
    return big, [t.get_text() for t in axis.get_minorticklabels() if t.get_text()]


def _log_chart(values, axis="y", **options):
    table = sdata.table({"a": [1, 2, 3, 4], "b": values})
    if axis == "x":
        return sdata.chart(table).draw_dots(x="b", y="a").use_log_scale_x(**options)
    return sdata.chart(table).draw_dots(x="a", y="b").use_log_scale_y(**options)


@pytest.mark.parametrize("axis", ["x", "y"])
@pytest.mark.parametrize("values, places, shown", [
    ([2.0, 40, 900, 5000], (2, 40, 900), ["2", "40", "900"]),
    ([2.0, 40, 900, 5000], (1, 10, 50, 1000), ["1", "10", "50", "1000"]),
    ([0.02, 1, 9, 2e6], (0.05, 1234567.5, 2000000), ["0.05", "1234567.5", "2000000"]),
    ([2.0, 3, 5, 8], (2, 5, 8), ["2", "5", "8"]),  # less than ten times: matplotlib numbers the small ticks too
])
def test_every_tick_placed_on_a_log_scale_has_its_number(values, places, shown, axis):
    chart = getattr(_log_chart(values, axis), f"put_ticks_{axis}")(*places)
    assert _tick_numbers(chart, axis) == (dict(zip(places, shown)), [])
    before = sdata.chart(sdata.table({"a": [1, 2, 3, 4], "b": values}))  # the words in the other order
    before = getattr(before, f"put_ticks_{axis}")(*places)
    before = getattr(before, f"use_log_scale_{axis}")().draw_dots(**{axis: "b", "x" if axis == "y" else "y": "a"})
    assert _tick_numbers(before, axis) == (dict(zip(places, shown)), [])


def test_ticks_on_a_scale_through_zero_and_a_number_of_ticks_have_numbers():
    chart = _log_chart([-50.0, 0, 5, 900], through_zero=True).put_ticks_y(-50, 0, 5, 50)
    assert _tick_numbers(chart)[0] == {-50: "\N{MINUS SIGN}50", 0: "0", 5: "5", 50: "50"}
    for options in ({"how_many": 4}, {"whole_numbers": True}):
        shown = _tick_numbers(_log_chart([2.0, 40, 900, 5000]).put_ticks_y(**options))[0]
        assert len(shown) > 2 and all(float(text) == place for place, text in shown.items())


def test_formats_words_and_powers_of_ten_stay_as_they_were_on_a_log_scale():
    data = [2.0, 40, 900, 5000]
    assert _tick_numbers(_log_chart(data).put_ticks_y(1, 100))[0] == {1: "$\\mathdefault{10^{0}}$",
                                                                       100: "$\\mathdefault{10^{2}}$"}
    assert _tick_numbers(_log_chart(data).put_ticks_y(2, 40, labels=["low", "high"]))[0] == {2: "low", 40: "high"}
    for chart in (_log_chart(data).put_ticks_y(2, 5000).write_ticks_y_as("thousands"),
                  _log_chart(data).write_ticks_y_as("thousands").put_ticks_y(2, 5000)):
        assert _tick_numbers(chart)[0] == {2: "2", 5000: "5,000"}
    for chart in (_log_chart(data).put_ticks_y(2, 40).write_ticks_y_as(ending_with=" kg"),
                  _log_chart(data).write_ticks_y_as(ending_with=" kg").put_ticks_y(2, 40)):
        assert _tick_numbers(chart)[0] == {2: "2 kg", 40: "40 kg"}


def test_ticks_on_a_log_scale_in_3d_have_numbers():
    table = sdata.table({"a": [1, 2, 3], "b": [1, 2, 3], "c": [2.0, 40, 900]})
    chart = sdata.chart(table).draw_dots_3d(x="a", y="b", z="c").use_log_scale_z().put_ticks_z(2, 40, 900)
    assert list(_tick_numbers(chart, "z")[0].values()) == ["2", "40", "900"]


# ------------------------------------------------- show() at the end of a notebook cell shows the chart once
@pytest.fixture
def notebook(monkeypatch):
    """A stand-in for a Jupyter kernel: what plt.show() shows and what the end of a cell shows, in one list."""
    import sys
    import types

    import matplotlib.pyplot as plt

    plt.close(plt.figure())  # matplotlib starts its backend before the stand-in is there
    shown, shell = [], types.SimpleNamespace(execution_count=3)
    fake, display = types.ModuleType("IPython"), types.ModuleType("IPython.display")
    fake.get_ipython = lambda: shell
    fake.version_info = (9, 0, 0)
    display.display = lambda data, raw=False: shown.append(data)

    def end_of_cell(result):  # IPython's DisplayFormatter: _ipython_display_ when there is one, else the _repr_ views
        own = getattr(result, "_ipython_display_", None)
        if own is not None:
            own()
        else:
            shown.append({"text/plain": repr(result), "image/png": result._repr_png_()})
        shell.execution_count += 1

    monkeypatch.setitem(sys.modules, "IPython", fake)
    monkeypatch.setitem(sys.modules, "IPython.display", display)
    monkeypatch.setattr(plt, "show", lambda *a, **k: shown.append("plt.show"))
    monkeypatch.setattr(plt, "get_backend", lambda: "module://matplotlib_inline.backend_inline")
    yield shown, end_of_cell
    plt.close("all")


@pytest.mark.parametrize("page", [False, True])
def test_a_chart_is_shown_once_when_show_ends_the_cell(page, notebook):
    import base64

    shown, end_of_cell = notebook
    chart = sdata.chart(sdata.table(TRIP)).draw_dots(x="hour", y="km")
    if page:
        chart = sdata.put_side_by_side(chart, chart.make_copy())
    end_of_cell(chart.show())
    assert shown == ["plt.show"]
    end_of_cell(chart)  # a later cell: shown as any chart is
    assert len(shown) == 2 and set(shown[-1]) == {"text/plain", "image/png"}
    assert base64.b64decode(shown[-1]["image/png"])[:4] == b"\x89PNG"


def test_a_chart_changed_after_show_is_shown_again(notebook):
    shown, end_of_cell = notebook
    chart = sdata.chart(sdata.table(TRIP)).draw_dots(x="hour", y="km")
    end_of_cell(chart.show().write_title_on_top("My trip"))
    assert len(shown) == 2 and "image/png" in shown[1]
    chart.show()
    end_of_cell(chart.undo())
    assert len(shown) == 4 and "image/png" in shown[3]
    chart.show()
    end_of_cell(chart.redo())
    assert len(shown) == 6 and "image/png" in shown[5]


def test_a_chart_still_appears_when_matplotlib_draws_no_window(notebook, monkeypatch):
    import matplotlib.pyplot as plt

    monkeypatch.setattr(plt, "get_backend", lambda: "agg")  # plt.show() shows nothing here
    shown, end_of_cell = notebook
    end_of_cell(sdata.chart(sdata.table(TRIP)).draw_dots(x="hour", y="km").show())
    assert len(shown) == 2 and "image/png" in shown[1]
