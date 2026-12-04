"""Chains 100 % (owner's rule, 2026-12-04): every chain works, or stops at the word with advice.

From the chain sweep of 2026-12-04 on main 755b0f3 (both table engines). Each test below fails on 755b0f3 and passes
after its fix: a reasonable reflex now works with the parent package's result, and a combination that cannot make
sense stops at the word (not later at save() or show()) with a SimplydataError that gives the working code.
"""

from __future__ import annotations

import contextlib
import io

import pytest

import simplydata as sdata
from simplydata import SimplydataError

ENGINES = [False, True]  # pandas, then Polars (fast=True)


def example(name="marks", fast=False):
    return sdata.table(sdata.get_example(name), fast=fast)


def quiet(call, *args, **kwargs):
    with contextlib.redirect_stdout(io.StringIO()):
        return call(*args, **kwargs)


# ---------------------------------------------------------------- 1. tick formats on an axis of groups stop at the word
@pytest.mark.parametrize("fast", ENGINES)
def test_a_number_format_on_an_axis_of_groups_stops_at_the_word_with_the_other_axis_as_code(fast, tmp_path):
    chart = sdata.chart(example(fast=fast)).draw_all_dots(x="class", y="marks")
    with pytest.raises(SimplydataError) as stop:
        chart.write_ticks_x_as("thousands")  # before: no stop here, only at save()
    said = str(stop.value)
    assert "the x-axis shows groups (names)" in said
    assert 'chart.write_ticks_y_as("thousands")' in said
    quiet(chart.write_ticks_y_as("thousands").save, tmp_path / "ok.png")  # the advised chain works
    # with no layer yet the format waits for it, as before
    quiet(sdata.chart(example(fast=fast)).write_ticks_x_as("thousands").draw_dots(x="hours", y="marks").save,
          tmp_path / "later.png")


# ---------------------------------------------------------------- 2. a word given before a drawing word it does not fit
@pytest.mark.parametrize("fast", ENGINES)
def test_a_smooth_line_or_a_fitted_distribution_given_first_stops_at_the_drawing_word_it_does_not_fit(fast, tmp_path):
    weather = example("weather", fast=fast)
    with pytest.raises(SimplydataError, match=r"^\.draw_smooth_line\(\) works on dots, but the last chart type is lines"):
        sdata.chart(weather).draw_smooth_line().draw_lines(x="month", y="temperature", colour="city")
    with pytest.raises(SimplydataError, match=r"^\.fit_distribution\(\) works on histogram or density, but the last "
                                              r"chart type is dots"):
        sdata.chart(example(fast=fast)).fit_distribution("normal").draw_dots(x="hours", y="marks")
    # the chains that fit still work in either order, as before
    quiet(sdata.chart(example(fast=fast)).fit_line().draw_dots(x="hours", y="marks").save, tmp_path / "a.png")
    quiet(sdata.chart(example(fast=fast)).draw_smooth_line().draw_dots(x="hours", y="marks").save, tmp_path / "b.png")
    quiet(sdata.chart(example(fast=fast)).fit_distribution("normal").draw_histogram(x="marks", show="density").save,
          tmp_path / "c.png")
    one_city = quiet(weather.keep_rows_where, "city", is_equal_to="Frostby")
    quiet(sdata.chart(one_city).draw_smooth_line(test_method="moving average", window=3)
          .draw_lines(x="month_number", y="temperature").save, tmp_path / "d.png")
