"""A list of columns with in_rows_where=: the condition means the same rows for every column (found 2027-01-01).

Before, the condition was checked again after each column, so a condition on a column of the list changed the
wrong cells of the columns after it, without a warning."""

import pandas as pd
import pytest

import simplydata as sdata

ENGINES = pytest.mark.parametrize("fast", [False, True])


def make(fast, **columns):
    return sdata.table(pd.DataFrame(columns), fast=fast)


def column(table, name):
    return [None if pd.isna(v) else v for v in table.as_pandas()[name]]


@ENGINES
@pytest.mark.parametrize("names", [["i", "a"], ["a", "i"]])
def test_change_column_is_pandas_loc(fast, names):
    table = make(fast, i=[1, 5, 9], a=[10, 20, 30])
    parent = table.as_pandas()
    parent.loc[parent["i"] > 4, names] = 0
    table.change_column(names, value=0, in_rows_where="i > 4")
    assert column(table, "i") == list(parent["i"]) == [1, 0, 0]
    assert column(table, "a") == list(parent["a"]) == [10, 0, 0]
    table.undo()  # one step
    assert column(table, "i") == [1, 5, 9] and column(table, "a") == [10, 20, 30]


@ENGINES
def test_no_row_is_added_by_the_first_change(fast):
    table = make(fast, i=[1, 5], a=[10, 20])
    table.change_column(["i", "a"], value=7, in_rows_where="i < 7")
    assert column(table, "a") == [7, 7]
    table = make(fast, i=[1, 5, 9], a=[1, 5, 9])
    table.change_column(["i", "a"], value=5, in_rows_where="i == 1")
    assert column(table, "i") == [5, 5, 9] and column(table, "a") == [5, 5, 9]


@ENGINES
def test_replace_values_in(fast):
    table = make(fast, i=[1, 5, 9], a=[9, 5, 9])
    table.replace_values_in(["i", "a"], {5: 0, 9: 0}, in_rows_where="i > 4")
    assert column(table, "i") == [1, 0, 0] and column(table, "a") == [9, 0, 0]


@ENGINES
def test_fill_empty_cells_in(fast):
    table = make(fast, a=[None, 2.0, None], i=[None, None, 9.0])
    table.fill_empty_cells_in(["a", "i"], with_value=7, in_rows_where="a is empty")
    assert column(table, "a") == [7, 2, 7] and column(table, "i") == [7, None, 9]


@ENGINES
def test_a_stop_at_a_later_column_puts_everything_back(fast):
    table = make(fast, i=[1, 5, 9], name=["x", "y", "z"])
    with pytest.raises(sdata.SimplydataError, match="Nothing was changed"):
        table.change_column(["i", "name"], value=0, in_rows_where="i > 4")
    assert column(table, "i") == [1, 5, 9] and column(table, "name") == ["x", "y", "z"]


@ENGINES
def test_the_line_in_the_help_of_turn_into_yes_or_no_runs(fast):
    table = make(fast, marks=[50, 70])
    table.add_column("good", "marks")
    table.turn_into_yes_or_no("good", is_above=60)
    assert column(table, "good") == [False, True] and column(table, "marks") == [50, 70]
