"""Reflex sweep fixes (letter b): what a programmer expects from a sibling word, its opposite, or Python itself.

Each test failed before its fix. Table words are checked on both engines (fast=False is pandas, fast=True Polars).
"""

from __future__ import annotations

import pytest

import simplydata as sdata
from simplydata import SimplydataError
from simplydata._errors import MissingWordError

ENGINES = [False, True]


def _school(fast):
    return sdata.table(sdata.get_example("school").as_pandas(), fast=fast)


def _numbers():
    return sdata.number_list([3.0, 5, 8, 5, 2, 9, 12, 7])


# ---------------------------------------------------------------- pointers from a sibling or an opposite (R9, R3)
@pytest.mark.parametrize("typed, word", [
    ("add_cumulative_column", "add_running_column("), ("add_percent_column", 'add_column("share"'),
    ("add_percentile_column", "add_rank_column("), ("remove_first_rows", "remove_rows_by_position(0, to=1)"),
    ("remove_last_rows", "remove_rows_by_position(-2, to=-1)"), ("join_columns", "by_joining_text="),
])
def test_table_names_from_a_sibling_point_to_the_word(typed, word):
    with pytest.raises(MissingWordError, match="In simplydata this is") as found:
        getattr(_school(False), typed)
    assert word in str(found.value)


@pytest.mark.parametrize("typed, word", [("draw_scatter", "draw_dots("), ("set_limits_x", "set_range_x("),
                                         ("set_limits_y", "set_range_y(")])
def test_chart_names_from_a_sibling_point_to_the_word(typed, word):
    with pytest.raises(MissingWordError, match="In simplydata this is") as found:
        getattr(sdata.chart(sdata.get_example("school")), typed)
    assert word in str(found.value)


@pytest.mark.parametrize("typed, word", [("remove_first_numbers", "remove_numbers_by_position(0, to=1)"),
                                         ("remove_last_numbers", "remove_numbers_by_position(-2, to=-1)"),
                                         ("as_list", "list(numbers)")])
def test_number_names_from_a_sibling_point_to_the_word(typed, word):
    with pytest.raises(MissingWordError, match="In simplydata this is") as found:
        getattr(_numbers(), typed)
    assert word in str(found.value)


# ---------------------------------------------------------------- defaults said out loud (R10)
@pytest.mark.parametrize("fast", ENGINES)
def test_sort_by_says_the_order_and_where_empty_cells_go(fast, capsys):
    _school(fast).sort_by("marks")
    out = capsys.readouterr().out
    assert "smallest first" in out and "Empty cells go last" in out
    _school(fast).sort_by("class", "marks", biggest_first=[False, True])
    out = capsys.readouterr().out
    assert "class, smallest first (A to Z)" in out and "marks, biggest first" in out


@pytest.mark.parametrize("fast", ENGINES)
def test_add_rank_column_says_which_end_is_place_1(fast, capsys):
    _school(fast).add_rank_column("r", from_column="marks")
    out = capsys.readouterr().out
    assert "1 is the biggest" in out and "share the best place" in out


@pytest.mark.parametrize("fast", ENGINES)
def test_fill_with_the_average_says_the_value(fast, capsys):
    table = _school(fast)
    average = table.as_pandas()["sleep"].mean()  # pandas mean(), empty cells left out
    table.fill_empty_cells_in("sleep", with_the="average")
    assert f"Filled 19 cells in sleep. The average used: {average:.6g}." in capsys.readouterr().out


@pytest.mark.parametrize("fast", ENGINES)
def test_remove_duplicate_rows_says_the_first_copy_stays(fast, capsys):
    _school(fast).remove_duplicate_rows(columns=["class"])
    assert "The first copy of each stayed." in capsys.readouterr().out


@pytest.mark.parametrize("fast", ENGINES)
def test_keep_random_rows_says_the_rows_change_without_a_seed(fast, capsys):
    _school(fast).keep_random_rows(5)
    assert "with_seed=1 picks the same rows" in capsys.readouterr().out
    _school(fast).keep_random_rows(5, with_seed=1)
    assert "with_seed=1 picks the same rows" not in capsys.readouterr().out


def test_keep_random_numbers_says_the_numbers_change_without_a_seed(capsys):
    _numbers().keep_random_numbers(3)
    assert "with_seed=1 picks the same numbers" in capsys.readouterr().out


# ---------------------------------------------------------------- show_ words give back what they show (R1, D8)
def test_show_as_fraction_gives_back_the_numbers_unchanged():
    numbers = sdata.number_list([0.5, 0.25])
    shown = numbers.show_as_fraction()
    assert shown is not numbers and shown.as_numpy().tolist() == [0.5, 0.25]


# ---------------------------------------------------------------- an option is never silently left unused (R8)
def test_take_function_with_an_option_and_no_name_stops():
    with pytest.raises(SimplydataError, match="zzz_not_an_option=") as found:
        _numbers().take_function(zzz_not_an_option=1)
    assert 'numbers.take_function("bessel J", order=1)' in str(found.value)
