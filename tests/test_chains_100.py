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
