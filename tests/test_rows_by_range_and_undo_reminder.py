"""table.show(rows=range(2, 5)) and table.get_cell_at(row=range(2, 5), column=...) take several rows (approved by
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
    got = table.get_cell_at(row=range(2, 5), column="marks")
    assert list(got) == [77, 73, 98] == frame["marks"].iloc[2:5].tolist()
    assert all(type(v) is int for v in got)
    assert type(got) is type(sdata.number_list([1, 2]))  # simplydata numbers for a column of numbers
    assert list(table.get_cell_at(row=[2, 4, 8], column="marks")) == frame["marks"].iloc[[2, 4, 8]].tolist()
    assert list(table.get_cell_at(row=[8, 2], column="marks")) == frame["marks"].iloc[[8, 2]].tolist()
    assert list(table.get_cell_at(row=range(2, 5, 2), column="marks")) == frame["marks"].iloc[[2, 4]].tolist()
    assert table.get_cell_at(row=range(2, 5), column="name") == frame["name"].iloc[2:5].tolist()  # a plain list
    assert table.get_cell_at(row=2, column="marks") == 77  # one row is still one value
    assert table.count_rows() == 54  # the table does not change


def test_get_cell_at_names_a_row_that_does_not_exist(table):
    with pytest.raises(SimplydataError, match="There is no row 59: positions count from 0"):
        table.get_cell_at(row=[2, 59], column="marks")
    with pytest.raises(SimplydataError, match="There is no row -55: there are 54 rows"):
        table.get_cell_at(row=[-55, 2], column="marks")
    frame = table.as_pandas()  # 0 is the first row and range() starts at 0, as in Python
    assert list(table.get_cell_at(row=[0, 2], column="marks")) == frame["marks"].iloc[[0, 2]].tolist()
    assert list(table.get_cell_at(row=range(0, 2), column="marks")) == frame["marks"].iloc[0:2].tolist()
    with pytest.raises(SimplydataError, match="column="):
        table.get_cell_at(row=range(2, 5), column=["marks", "hours"])  # no column lists


def test_get_cell_at_notes_empty_cells_among_several_rows(capsys):
    t = sdata.table(pd.DataFrame({"x": [1.0, None, 3.0, None]}))
    capsys.readouterr()
    got = t.get_cell_at(row=range(0, 4), column="x")
    assert capsys.readouterr().out == 'Note: column "x" is empty in rows 1, 3.\n'
    values = list(got)
    assert values[0] == 1.0 and values[2] == 3.0 and len(values) == 4


def test_show_takes_a_range_or_a_list_of_rows(table, capsys):
    capsys.readouterr()
    table.show(rows=range(2, 5))
    out = capsys.readouterr().out
    lines = out.strip().splitlines()
    assert [line.split()[0] for line in lines[1:4]] == ["2", "3", "4"]  # each row with its own number
    assert "subject" in lines[0] and "height" in lines[0]  # every column
    assert lines[-1] == "(rows 2, 3, 4 of 54; the table did not change)"
    table.show(rows=[8, 2])
    lines = capsys.readouterr().out.strip().splitlines()
    assert [line.split()[0] for line in lines[1:3]] == ["8", "2"]
    assert lines[-1] == "(rows 8, 2 of 54; the table did not change)"
    table.show(rows=range(2, 5, 2))
    assert capsys.readouterr().out.strip().splitlines()[-1] == "(rows 2, 4 of 54; the table did not change)"
    table.show(rows=10)  # a number is still how many rows from the top
    out = capsys.readouterr().out
    assert "(the first 10 rows of 54" in out
    assert table.count_rows() == 54


def test_show_names_a_row_that_does_not_exist_and_wrong_values(table, capsys):
    with pytest.raises(SimplydataError, match="There is no row 54: positions count from 0"):
        table.show(rows=range(49, 60))  # the first row that does not exist is named
    with pytest.raises(SimplydataError, match="There is no row -55: there are 54 rows"):
        table.show(rows=[-55])
    capsys.readouterr()
    table.show(rows=[0])  # 0 is the first row, as in Python
    lines = capsys.readouterr().out.strip().splitlines()
    assert lines[1].split()[0] == "0" and lines[-1] == "(row 0 of 54; the table did not change)"
    with pytest.raises(SimplydataError, match="how many rows to show from the top, like rows=10, or which rows"):
        table.show(rows="3")
    with pytest.raises(SimplydataError, match="how many rows to show from the top"):
        table.show(rows=-1)


def test_an_error_says_when_an_earlier_step_of_the_line_changed_the_table():
    table = sdata.get_example("marks")
    with pytest.raises(SimplydataError) as stopped:
        table.keep_rows_by_position(2, to=4).get_columns("marks")
    said = str(stopped.value)
    assert "get_columns" in said
    assert "an earlier step on this line had already changed the table (keep rows 2 to 4); table.undo()" in said
    assert table.count_rows() == 3
    table.undo()
    assert table.count_rows() == 54
    with pytest.raises(SimplydataError) as stopped:  # a word's own error (friendly), after a change on the line
        table.keep_rows_by_position(2, to=4).keep_columns("nme")
    assert "table.undo() takes it back" in str(stopped.value)
    table.undo()
    with pytest.raises(SimplydataError) as stopped:  # one statement written over two lines
        (table.keep_rows_by_position(2, to=4)
              .get_columns("marks"))
    assert "already changed the table (keep rows 2 to 4)" in str(stopped.value)


def test_no_reminder_when_the_change_was_on_another_line_or_undone():
    table = sdata.get_example("marks")
    table.keep_rows_by_position(2, to=4)
    with pytest.raises(SimplydataError) as stopped:
        table.get_columns("marks")
    assert "undo" not in str(stopped.value)
    with pytest.raises(SimplydataError) as stopped:
        table.keep_rows_by_position(0, to=1).undo().get_columns("marks")
    assert "already changed" not in str(stopped.value)
    with pytest.raises(SimplydataError) as stopped:
        table.keep_columns("nme")  # nothing changed on this line
    assert "already changed" not in str(stopped.value)


# ---------------------------------------------------------------- review fixes (each fails on 6e1ea0a)
def test_a_changed_table_can_still_be_pickled_and_copied(table):
    """6e1ea0a kept the code object of your code in the table (for the reminder): pickle.dumps stopped with
    TypeError: cannot pickle code objects."""
    import copy
    import pickle

    table.keep_rows_by_position(0, to=4)
    back = pickle.loads(pickle.dumps(table))
    assert back.count_rows() == 5
    assert back.as_pandas().equals(table.as_pandas())
    back.undo()  # the history came along
    assert back.count_rows() == 54
    copied = copy.deepcopy(table)
    assert copied.count_rows() == 5
    copied.undo()
    assert copied.count_rows() == 54
    assert table.count_rows() == 5  # the copies are their own tables
    with pytest.raises(SimplydataError) as stopped:  # the reminder still works after the change of plain values
        table.keep_rows_by_position(0, to=2).keep_columns("nme")
    assert "already changed the table (keep rows 0 to 2)" in str(stopped.value)
    pickle.dumps(table)  # also right after an error


def test_a_wrong_option_after_a_change_on_the_line_gets_the_reminder(table):
    """An unknown option stops before the word runs; 6e1ea0a gave no reminder there."""
    with pytest.raises(SimplydataError) as stopped:
        table.keep_rows_by_position(0, to=2).get_row(rowz=1)
    said = str(stopped.value)
    assert "rowz" in said
    assert "an earlier step on this line had already changed the table (keep rows 0 to 2); table.undo()" in said
    table.undo()
    with pytest.raises(SimplydataError) as stopped:  # nothing changed on this line: no reminder
        table.get_row(rowz=1)
    assert "already changed" not in str(stopped.value)


def test_the_remembered_statements_stay_few():
    """6e1ea0a remembered the statements of every file it ever read, for the whole session."""
    import linecache

    from simplydata.table import _same_line

    names = [f"<a file for a test {i}>" for i in range(60)]
    try:
        for name in names:
            linecache.cache[name] = (8, None, ["x = 1\n"], name)
            assert _same_line._spans(name) == [(1, 0, 1, 5)]
        assert len(_same_line._STATEMENTS) <= 16
        assert names[-1] in _same_line._STATEMENTS  # the newest are kept
    finally:
        for name in names:
            linecache.cache.pop(name, None)
            _same_line._STATEMENTS.pop(name, None)


def test_show_says_a_row_can_be_listed_once(table):
    """The help of show(rows=) says what it does with a repeated row (6e1ea0a pointed to df.iloc[[...]], which
    repeats it)."""
    doc = type(table).show.__doc__
    assert "Each row can be listed once, as in keep_rows_by_position()" in doc
    assert "iloc[[" not in doc
    with pytest.raises(SimplydataError, match="Row 0 is listed twice"):
        table.show(rows=[3, 0, 0])
