"""Fixes from the simulated user study (2026-11-23): clear messages, the reshaping words spread_into_columns,
gather_into_rows and swap_rows_and_columns, and the old names, which stop with the new name."""

import re

import pandas as pd
import pytest

import simplydata as sdata
from simplydata import SimplydataError
from simplydata._errors import MissingWordError

NOTE_END = "The old name will stop working in a later version."


@pytest.fixture
def marks():
    return sdata.table(sdata.get_example("marks"))


# ---------------------------------------------------------------- table["marks"] after a step took it away
def test_brackets_say_which_step_took_the_column_away(marks):
    marks.spread_into_columns(names_from="subject", values_from="marks")
    with pytest.raises(SimplydataError) as error:
        marks["marks"]
    text = str(error.value)
    assert text.startswith('The table has no column "marks" now: the step "turn rows into columns (subject becomes '
                           'columns, filled from marks)" changed the table')
    assert "table.undo() takes the last step back" in text
    assert "Columns you have now: name, class, hours, height, Maths, Science, English" in text


def test_brackets_for_a_column_never_there_list_the_columns(marks):
    with pytest.raises(SimplydataError, match=r'There is no column "mraks"\. Did you mean table\.get_column\("marks"\)\?'
                                              r'\nColumns you have: name, class, subject, hours, marks, height'):
        marks["mraks"]


# ---------------------------------------------------------------- count_empty_cells_in("OD600")
@pytest.fixture
def plates():
    return sdata.table(pd.DataFrame({"well": ["A1", "A2", "A3", "A4"], "OD600": [0.31, None, 0.30, None],
                                     "notes": [None, "x", None, None]}))


def test_count_empty_cells_in_one_column(plates, capsys):
    # F1 (rule 10): the counts come back as a small table too
    assert plates.count_empty_cells_in("OD600").as_list() == [{"column": "OD600", "empty cells": 2}]
    out = capsys.readouterr().out
    assert out.startswith("Empty cells in 4 rows:\n  OD600  2\n")
    assert "notes" not in out and "well" not in out


def test_count_empty_cells_in_a_list_of_columns(plates, capsys):
    plates.count_empty_cells_in(["OD600", "notes"])
    out = capsys.readouterr().out
    assert "OD600  2" in out and "notes  3" in out and "well" not in out


def test_count_empty_cells_in_every_column_as_before(plates, capsys):
    plates.count_empty_cells_in()
    out = capsys.readouterr().out
    assert out.startswith("Empty cells in each column:") and "well   0" in out


def test_count_empty_cells_in_a_column_not_there(plates):
    with pytest.raises(SimplydataError, match="OD600"):
        plates.count_empty_cells_in("OD60")


def test_count_empty_cells_in_patterns_still_works(marks):
    assert marks.count_empty_cells_in(show="patterns") is not None


def test_count_empty_cells_in_patterns_of_the_columns_named(plates):
    found = plates.count_empty_cells_in(["OD600", "notes"], show="patterns")
    assert found.get_column_names() == ["rows with this pattern", "OD600", "notes", "empty cells"]


def test_count_empty_cells_in_show_with_a_column_name(plates):
    with pytest.raises(SimplydataError, match=r'table\.count_empty_cells_in\("OD600"\)'):
        plates.count_empty_cells_in(show="OD600")


# ---------------------------------------------------------------- remove_duplicate_rows() that removes nothing
def test_no_exact_duplicates_names_the_column_that_differs(capsys):
    table = sdata.table(pd.DataFrame({"sample": ["T1", "T2", "T5", "T5"], "od": [0.31, 0.35, 0.30, 0.30],
                                      "notes": [None, None, "dup", None]}))
    table.remove_duplicate_rows()
    out = capsys.readouterr().out
    assert "Removed 0 of 4 rows." in out
    assert ('Note: no row repeats an earlier row exactly, but some rows repeat an earlier row in every column except '
            'one: "notes" (1 row).') in out
    assert 'table.remove_duplicate_rows(columns=["sample", "od"])' in out


def test_no_duplicates_at_all_says_so(capsys):
    sdata.table(pd.DataFrame({"a": [1, 2], "b": [3, 4]})).remove_duplicate_rows()
    assert "No row repeats an earlier row exactly, so nothing was removed." in capsys.readouterr().out


def test_duplicates_removed_print_no_note(capsys):
    sdata.table(pd.DataFrame({"a": [1, 1], "b": [3, 3]})).remove_duplicate_rows()
    out = capsys.readouterr().out
    assert "Removed 1 of 2 rows." in out and "Note" not in out and "No row" not in out


# ---------------------------------------------------------------- spread_into_columns: the staircase note
def test_spread_with_a_column_that_differs_says_why_cells_are_empty(marks, capsys):
    marks.spread_into_columns(names_from="subject", values_from="marks")
    out = capsys.readouterr().out
    assert 'of the new columns are empty because "hours" differs between rows that are otherwise the same' in out
    assert 'table.keep_columns("name", "class", "height", "subject", "marks")' in out


def test_spread_of_the_needed_columns_gives_one_row_each_and_no_note(marks, capsys):
    marks.keep_columns("name", "class", "subject", "marks")
    marks.spread_into_columns(names_from="subject", values_from="marks")
    assert "Note" not in capsys.readouterr().out
    assert marks._frame.shape == (18, 5)


# ---------------------------------------------------------------- the old names of the renames stop with the new name
@pytest.mark.parametrize("old, new, call", [
    ("turn_rows_into_columns", "spread_into_columns",
     lambda t: t.turn_rows_into_columns(names_from="subject", values_from="marks")),
    ("turn_columns_into_rows", "gather_into_rows", lambda t: t.turn_columns_into_rows(["marks"])),
])
def test_old_reshaping_names_stop_with_the_new_name(old, new, call, capsys):
    a, c = (sdata.table(sdata.get_example("marks")) for _ in range(2))
    for t in (a, c):
        t.keep_columns("name", "subject", "marks")
    with pytest.raises(MissingWordError, match=re.escape(
            f".{old}() is now called .{new}() (the old name stopped working in version 0.3.0).")):
        call(a)
    notes = [line for line in capsys.readouterr().out.splitlines() if line.endswith(NOTE_END)]
    assert notes == []
    assert a._frame.to_pandas().equals(c._frame.to_pandas())  # the old name changed nothing
    if new == "spread_into_columns":
        c.spread_into_columns(names_from="subject", values_from="marks")
    else:
        c.gather_into_rows(["marks"])
    assert not a._frame.to_pandas().equals(c._frame.to_pandas())  # the new word does the job


@pytest.mark.parametrize("name, word", [
    ("pivot", "spread_into_columns"), ("pivot_wider", "spread_into_columns"), ("spread", "spread_into_columns"),
    ("melt", "gather_into_rows"), ("pivot_longer", "gather_into_rows"), ("gather", "gather_into_rows"),
    ("stack", "gather_into_rows"), ("unpivot", "gather_into_rows"),
    ("transpose", "swap_rows_and_columns"), ("T", "swap_rows_and_columns"), ("t", "swap_rows_and_columns"),
])
def test_other_tools_names_point_to_the_reshaping_words(marks, name, word):
    with pytest.raises(MissingWordError, match=f"table.{word}"):
        getattr(marks, name)


# ---------------------------------------------------------------- swap_rows_and_columns
@pytest.mark.parametrize("fast", [False, True])
def test_swap_uses_the_first_text_column_as_names(fast):
    if fast:
        pytest.importorskip("polars")
    table = sdata.table(pd.DataFrame({"name": ["Asha", "Ben"], "maths": [61, 73], "science": [66, 98]}), fast=fast)
    table.swap_rows_and_columns()
    got = table._frame.to_pandas()
    expected = (pd.DataFrame({"name": ["Asha", "Ben"], "maths": [61, 73], "science": [66, 98]})
                .set_index("name").T.rename_axis("column").reset_index().rename_axis(columns=None))
    assert list(got.columns) == ["column", "Asha", "Ben"]
    assert got["column"].tolist() == ["maths", "science"]
    assert got["Asha"].tolist() == expected["Asha"].tolist() and got["Ben"].tolist() == [73, 98]
    assert table._frame.implementation.is_polars() == fast
    table.undo()
    assert table._columns == ["name", "maths", "science"]


def test_swap_numbers_the_columns_when_the_first_column_cannot_name_them(capsys):
    table = sdata.table(pd.DataFrame({"x": [1, 2], "y": [3, 4]}))
    table.swap_rows_and_columns()
    assert 'Note: the first column "x" holds numbers' in capsys.readouterr().out
    got = table._frame.to_pandas()
    assert list(got.columns) == ["column", "1", "2"]
    assert got["1"].tolist() == [1, 3] and got["2"].tolist() == [2, 4]


def test_swap_with_a_repeated_name_numbers_the_columns(capsys):
    table = sdata.table(pd.DataFrame({"city": ["A", "A"], "rain": [1.5, 2.0]}))
    table.swap_rows_and_columns()
    assert 'has a value that repeats or an empty cell' in capsys.readouterr().out
    assert table._columns == ["column", "1", "2"]


def test_swap_of_an_empty_table_is_refused():
    with pytest.raises(SimplydataError, match="nothing to swap"):
        sdata.table(pd.DataFrame({"a": []})).swap_rows_and_columns()


def test_spread_and_swap_say_how_they_differ():
    from simplydata.table import Table

    for word in (Table.spread_into_columns, Table.swap_rows_and_columns):
        assert "swap flips the whole table; spread turns one column's values into new columns" in " ".join(
            word.__doc__.split())


# ---------------------------------------------------------------- compare_to_truth without R
def test_compare_to_truth_method_line_says_what_was_computed(capsys, monkeypatch):
    from simplydata import _r

    monkeypatch.setattr(_r, "_STATE", {"error": "no R here", "missing": "R"})
    result = sdata.compare_to_truth(found=40, missed=10, false_alarms=5, correct_negatives=45)
    out = capsys.readouterr().out
    method = next(line for line in out.splitlines() if line.startswith("Method:"))
    assert "epi.tests" not in method and "the likelihood ratios were not computed (they need R epiR)" in method
    rows = result._frame.to_pandas()
    assert set(rows.loc[rows["measure"].str.contains("likelihood|odds"), "method"]) == {
        "not computed: R epiR is not ready here"}


def test_help_for_swap_shows_the_table_and_the_grid_word(capsys):
    sdata.help("swap_rows_and_columns")
    out = capsys.readouterr().out
    assert out.startswith("table.swap_rows_and_columns()") and "\ngrid.swap_rows_and_columns()\n" in out
