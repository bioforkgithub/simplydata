"""The long note on undo() and make_copy() teaches once and is not repeated (found in a course for beginners, 2026-12-24:
one program of 10 lines printed it twice, although every chain began with make_copy())."""
import pytest

import simplydata as sdata

LONG = "To keep the original, start the chain with table.make_copy()"
SHORT = "The table was changed (table.undo() takes it back)."


@pytest.fixture(params=[False, True], ids=["pandas", "fast"])
def table(request, capsys):
    made = sdata.table({"n": list(range(10))}, fast=request.param)
    capsys.readouterr()
    return made


def test_the_long_note_is_said_once_a_session_and_then_the_short_one(table, capsys):
    table.keep_rows_where("n", is_above=0).keep_first_rows(8)
    assert LONG in capsys.readouterr().out
    table.keep_rows_where("n", is_above=1).keep_first_rows(6)
    out = capsys.readouterr().out
    assert LONG not in out and out.count(SHORT) == 1


def test_a_chain_on_a_copy_is_not_told_to_make_a_copy(table, capsys):
    table.make_copy().keep_rows_where("n", is_above=3).keep_first_rows(2).show()
    out = capsys.readouterr().out
    assert "Kept 6 of 10 rows where n is above 3." in out  # what was done is still said
    assert "The table was changed" not in out
    assert table.count_rows() == 10  # and the original is whole


def test_a_later_line_on_the_copy_still_says_how_to_go_back(table, capsys):
    part = table.make_copy()
    part.keep_rows_where("n", is_above=3)
    assert SHORT in capsys.readouterr().out
    part.undo()
    assert part.count_rows() == 10


def test_undo_after_a_chain_on_a_copy_takes_back_that_line(table, capsys):
    part = table.make_copy().keep_rows_where("n", is_above=3).keep_first_rows(2)
    part.undo()
    assert part.count_rows() == 10
