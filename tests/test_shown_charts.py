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
