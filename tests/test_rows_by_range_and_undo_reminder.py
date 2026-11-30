"""table.show(rows=range(3, 6)) and table.get_cell_at(row=range(3, 6), column=...) take several rows (approved by
Manish 2026-11-30, no new names), and an error says when an earlier step of the same statement changed the table.

Each test here fails on ff4326a: show(rows=) took only a count, get_cell_at only one row, and an error never said
that the table had already been changed."""

import pandas as pd
import pytest

import simplydata as sdata
from simplydata import SimplydataError
from simplydata.table import table as make_table


@pytest.fixture(params=["pandas", "polars"])
def table(request):
    marks = sdata.get_example("marks")
    if request.param == "polars":
        pytest.importorskip("polars")
        return make_table(marks.as_pandas(), fast=True)
    return marks


def test_get_cell_at_takes_a_range_or_a_list_of_rows(table, capsys):
    frame = table.as_pandas()
    got = table.get_cell_at(row=range(3, 6), column="marks")
    assert list(got) == [77, 73, 98] == frame["marks"].iloc[2:5].tolist()
    assert all(type(v) is int for v in got)
    assert type(got) is type(sdata.number_list([1, 2]))  # simplydata numbers for a column of numbers
    assert list(table.get_cell_at(row=[3, 5, 9], column="marks")) == frame["marks"].iloc[[2, 4, 8]].tolist()
    assert list(table.get_cell_at(row=[9, 3], column="marks")) == frame["marks"].iloc[[8, 2]].tolist()
    assert list(table.get_cell_at(row=range(3, 6, 2), column="marks")) == frame["marks"].iloc[[2, 4]].tolist()
    assert table.get_cell_at(row=range(3, 6), column="name") == frame["name"].iloc[2:5].tolist()  # a plain list
    assert table.get_cell_at(row=3, column="marks") == 77  # one row is still one value
    assert table.count_rows() == 54  # the table does not change


def test_get_cell_at_names_a_row_that_does_not_exist(table):
    with pytest.raises(SimplydataError, match="There is no row 60"):
        table.get_cell_at(row=[3, 60], column="marks")
    with pytest.raises(SimplydataError, match="count from 1"):
        table.get_cell_at(row=[0, 3], column="marks")
    with pytest.raises(SimplydataError, match="range\\(\\) starts at 0"):
        table.get_cell_at(row=range(0, 3), column="marks")
    with pytest.raises(SimplydataError, match="column="):
        table.get_cell_at(row=range(3, 6), column=["marks", "hours"])  # no column lists


def test_get_cell_at_notes_empty_cells_among_several_rows(capsys):
    t = sdata.table(pd.DataFrame({"x": [1.0, None, 3.0, None]}))
    capsys.readouterr()
    got = t.get_cell_at(row=range(1, 5), column="x")
    assert capsys.readouterr().out == 'Note: column "x" is empty in rows 2, 4.\n'
    values = list(got)
    assert values[0] == 1.0 and values[2] == 3.0 and len(values) == 4


def test_show_takes_a_range_or_a_list_of_rows(table, capsys):
    capsys.readouterr()
    table.show(rows=range(3, 6))
    out = capsys.readouterr().out
    lines = out.strip().splitlines()
    assert [line.split()[0] for line in lines[1:4]] == ["3", "4", "5"]  # each row with its own number
    assert "subject" in lines[0] and "height" in lines[0]  # every column
    assert lines[-1] == "(rows 3, 4, 5 of 54; the table did not change)"
    table.show(rows=[9, 3])
    lines = capsys.readouterr().out.strip().splitlines()
    assert [line.split()[0] for line in lines[1:3]] == ["9", "3"]
    assert lines[-1] == "(rows 9, 3 of 54; the table did not change)"
    table.show(rows=range(3, 6, 2))
    assert capsys.readouterr().out.strip().splitlines()[-1] == "(rows 3, 5 of 54; the table did not change)"
    table.show(rows=10)  # a number is still how many rows from the top
    out = capsys.readouterr().out
    assert "(the first 10 rows of 54" in out
    assert table.count_rows() == 54


def test_show_names_a_row_that_does_not_exist_and_wrong_values(table):
    with pytest.raises(SimplydataError, match="There is no row 55"):
        table.show(rows=range(50, 61))  # the first row that does not exist is named
    with pytest.raises(SimplydataError, match="count from 1"):
        table.show(rows=[0])
    with pytest.raises(SimplydataError, match="how many rows to show from the top, like rows=10, or which rows"):
        table.show(rows="3")
    with pytest.raises(SimplydataError, match="how many rows to show from the top"):
        table.show(rows=-1)


def test_an_error_says_when_an_earlier_step_of_the_line_changed_the_table():
    table = sdata.get_example("marks")
    with pytest.raises(SimplydataError) as stopped:
        table.keep_rows_by_position(3, to=5).get_columns("marks")
    said = str(stopped.value)
    assert "get_columns" in said
    assert "an earlier step on this line had already changed the table (keep rows 3 to 5); table.undo()" in said
    assert table.count_rows() == 3
    table.undo()
    assert table.count_rows() == 54
    with pytest.raises(SimplydataError) as stopped:  # a word's own error (friendly), after a change on the line
        table.keep_rows_by_position(3, to=5).keep_columns("nme")
    assert "table.undo() takes it back" in str(stopped.value)
    table.undo()
    with pytest.raises(SimplydataError) as stopped:  # one statement written over two lines
        (table.keep_rows_by_position(3, to=5)
              .get_columns("marks"))
    assert "already changed the table (keep rows 3 to 5)" in str(stopped.value)


def test_no_reminder_when_the_change_was_on_another_line_or_undone():
    table = sdata.get_example("marks")
    table.keep_rows_by_position(3, to=5)
    with pytest.raises(SimplydataError) as stopped:
        table.get_columns("marks")
    assert "undo" not in str(stopped.value)
    with pytest.raises(SimplydataError) as stopped:
        table.keep_rows_by_position(1, to=2).undo().get_columns("marks")
    assert "already changed" not in str(stopped.value)
    with pytest.raises(SimplydataError) as stopped:
        table.keep_columns("nme")  # nothing changed on this line
    assert "already changed" not in str(stopped.value)
