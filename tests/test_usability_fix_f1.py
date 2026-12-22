"""Usability fix batch F1 (2026-11-30): the owner's decisions D1 to D3 and the safe fixes from the walk-throughs of the
pandas, Polars, matplotlib and seaborn user guides. Each test here fails on 2b04621 (the commit F1 starts from)."""

from __future__ import annotations

import dataclasses
import re
import sys
import datetime as dt
from collections import namedtuple

import pandas as pd
import pytest

import simplydata as sdata
from simplydata import SimplydataError


def marks_table():
    return sdata.table(sdata.get_example("marks"))


@pytest.fixture(params=["pandas", "polars"])
def engine(request):
    if request.param == "polars":
        pytest.importorskip("polars")
    return request.param


def on(engine, data):
    frame = pd.DataFrame(data)
    return sdata.table(frame, fast=engine == "polars")


# ---------------------------------------------------------------- D3: the condition as it was read, undo, why none
def test_keep_rows_where_repeats_a_written_condition_in_plain_words(capsys):
    table = marks_table()
    table.keep_rows_where("marks > 50 and class == 'A'")
    out = capsys.readouterr().out
    assert out == ('Kept 16 of 54 rows where marks is above 50 and class is "A" (both must be true). The table was '
                   "changed (table.undo() takes it back).\n")


def test_keep_rows_where_repeats_a_plain_condition_and_its_ends(capsys):
    table = marks_table()
    table.keep_rows_where("marks", is_between=[40, 60])
    assert capsys.readouterr().out == ("Kept 18 of 54 rows where marks is between 40 and 60 (both included). The table "
                                       "was changed (table.undo() takes it back).\n")
    table.remove_rows_where("subject", is_equal_to="English")
    assert capsys.readouterr().out == ('Removed 8 of 18 rows where subject is "English". 10 rows left. The table was '
                                       "changed (table.undo() takes it back).\n")


def test_or_and_not_and_two_sided_comparisons_are_read_back(capsys):
    marks_table().keep_rows_where("40 <= marks < 60 or not (hours > 3)")
    assert ("where marks is between 40 and 60 (40 included, 60 not) or not (hours is above 3) (either is enough)"
            in capsys.readouterr().out)


def test_two_values_of_one_column_joined_by_and_say_why_nothing_is_kept(capsys):
    marks_table().keep_rows_where("class == 'A' and class == 'B'")
    out = capsys.readouterr().out
    assert ('Kept 0 of 54 rows where class is "A" and class is "B" (both must be true). No row met the condition: '
            'class is "A" and class is "B" can never both be true in one row: for either, write '
            '"class in [\'A\', \'B\']" or keep_rows_where("class", is_one_of=["A", "B"]).') in out


def test_a_number_beyond_the_column_says_the_biggest(capsys):
    marks_table().keep_rows_where("marks", is_above=500)
    assert 'No row met the condition: no value in "marks" is above 500: the biggest is 98.' in capsys.readouterr().out


def test_text_in_other_capitals_is_named(capsys):
    marks_table().keep_rows_where("subject", is_equal_to="maths")
    assert ('no cell in "subject" is "maths" with these capitals, but "Maths" differs only in capitals: '
            "capitals_matter=False matches both.") in capsys.readouterr().out


def test_filtering_the_same_table_again_in_a_loop_mentions_make_copy(capsys):
    table = marks_table()
    for wanted in ["A", "B"]:
        table.keep_rows_where("class", is_equal_to=wanted)
    out = capsys.readouterr().out
    assert 'Kept 0 of 18 rows where class is "B". No row met the condition: no cell in "class" is "B". Its values: "A".' in out
    assert ('Note: this table had already lost rows to an earlier step (keep rows where class is "A"), and each step '
            "works on the table as it is now. To start from the whole table each time, keep a copy first:  "
            "part = table.make_copy().keep_rows_where(...)") in out


def test_keeping_every_row_does_not_say_the_table_changed(capsys):
    marks_table().keep_rows_where("marks", is_above=0)
    assert capsys.readouterr().out == "Kept 54 of 54 rows where marks is above 0.\n"


def test_other_keep_words_say_how_to_undo(capsys):
    marks_table().keep_rows_by_position(9, to=19)
    assert capsys.readouterr().out == ("Kept rows 9 to 19 (11 of 54 rows). The table was changed (table.undo() takes "
                                       "it back).\n")


# ---------------------------------------------------------------- D1: one note when the result gets a second name
def test_a_changed_table_stored_under_a_new_name_gets_one_note(capsys):
    table = marks_table()
    small = table.keep_rows_where("marks", is_above=50)
    out = capsys.readouterr().out
    assert small is table  # nothing changes in how the word works
    assert out.endswith("Note: small and table are now the same table: simplydata changes the table itself. For a "
                        "separate table, as in pandas: small = table.make_copy().keep_rows_where(...)\n")
    smaller = table.keep_rows_where("marks", is_above=60)
    assert "Note" not in capsys.readouterr().out  # once per session
    assert smaller is table


def test_no_note_in_a_chain_or_under_the_same_name(capsys):
    table = marks_table()
    part = table.make_copy().keep_rows_where("marks", is_above=50)  # a new table: nothing to say
    table = table.keep_rows_where("marks", is_above=40)
    table.keep_rows_where("marks", is_above=45)
    assert "Note" not in capsys.readouterr().out
    assert len(part) == 43


def test_the_note_works_at_the_top_of_a_script_as_in_a_notebook_cell(capsys):
    code = ('import simplydata as sdata\nscores = sdata.table(sdata.get_example("marks"))\n'
            'top = scores.remove_rows_where("marks", is_below=90)\n')
    exec(compile(code, "<cell>", "exec"), {})  # STORE_NAME, as a Jupyter or IPython cell stores
    assert ("Note: top and scores are now the same table: simplydata changes the table itself. For a separate table, "
            "as in pandas: top = scores.make_copy().remove_rows_where(...)") in capsys.readouterr().out


def test_two_other_names_of_the_table_print_nothing(capsys):
    table = marks_table()
    backup = table
    small = table.keep_rows_where("marks", is_above=50)
    assert "Note" not in capsys.readouterr().out
    assert small is backup


# ---------------------------------------------------------------- D2: options after the column are named
def test_a_second_value_by_place_stops_and_names_the_option(capsys):
    """simplydata 0.3.0 read find_average_of("marks", "class") as for_each_group_in="class", with a note; since
    0.4.0 it stops and says how to write it by name."""
    table = marks_table()
    with pytest.raises(SimplydataError) as found:
        table.find_average_of("marks", "class")
    assert str(found.value) == ('.find_average_of() takes the column first; the other options go by name: '
                                'table.find_average_of("marks", for_each_group_in="class") (a value given by place '
                                "stopped working in version 0.4.0).")
    assert "Note" not in capsys.readouterr().out
    assert len(table.find_average_of("marks", for_each_group_in="class").as_list()) == 3


def test_a_number_column_as_second_value_stops_with_both_readings():
    with pytest.raises(SimplydataError) as found:
        marks_table().find_average_of("marks", "hours")
    assert str(found.value) == (
        '.find_average_of("marks", "hours") can be read two ways, and "hours" is a number column, so simplydata does '
        "not choose:\n"
        '  the average of each column:  table.find_average_of(["marks", "hours"])\n'
        '  the average of "marks" for each value of "hours":  table.find_average_of("marks", for_each_group_in="hours")')


@pytest.mark.parametrize("word", ["find_median_of", "find_total_of", "find_smallest_of", "find_biggest_of",
                                  "find_standard_deviation_of", "find_most_common_of", "count_different_values_in"])
def test_every_summary_word_stops_on_the_second_value_the_same_way(word, capsys):
    table = marks_table()
    with pytest.raises(SimplydataError, match=re.escape(f'table.{word}("marks", for_each_group_in="class") (a value '
                                                        "given by place stopped working in version 0.4.0).")):
        getattr(table, word)("marks", "class")
    assert "Note" not in capsys.readouterr().out
    with pytest.raises(SimplydataError, match="can be read two ways"):
        getattr(table, word)("marks", "hours")


# ---------------------------------------------------------------- lists where one value is expected
def test_is_equal_to_a_list_is_read_as_is_one_of(capsys):
    table = marks_table()
    table.keep_rows_where("class", is_equal_to=["A", "B"])
    out = capsys.readouterr().out
    assert out.startswith('Note: is_equal_to= with a list is read as is_one_of=["A", "B"]: the rows whose class is any '
                          "of them.\n")
    assert len(table) == 36


def test_contains_a_list_means_any_of_them(capsys):
    table = marks_table()
    table.keep_rows_where("name", contains=["sh", "Ben"])
    assert 'where name contains "sh" or "Ben"' in capsys.readouterr().out
    assert sorted(set(table.get_column("name"))) == ["Asha", "Ben"]


def test_a_list_never_gets_a_suggestion_in_quotes():
    with pytest.raises(SimplydataError) as found:
        marks_table().keep_rows_where("marks", is_above=[40, 50])
    assert "\"[" not in str(found.value) and "is_between=[low, high]" in str(found.value)
    with pytest.raises(SimplydataError, match=r'remove_rows_where\("class", is_one_of=\["A", "B"\]\)'):
        marks_table().keep_rows_where("class", is_not_equal_to=["A", "B"])


# ---------------------------------------------------------------- one-column words take a list of columns
def test_fill_empty_cells_in_takes_a_list_with_one_undo_step(capsys):
    table = sdata.table(sdata.get_example("shop"))
    table.fill_empty_cells_in(["sales", "customers"], with_value=0)
    assert capsys.readouterr().out == "Filled 10 cells in sales.\nFilled 5 cells in customers.\n"
    assert table.count_empty_cells_in().as_list()[2:] == [{"column": "sales", "empty cells": 0},
                                                         {"column": "customers", "empty cells": 0}]
    table.show_steps()
    assert capsys.readouterr().out.splitlines()[-1] == '1. fill_empty_cells_in(["sales", "customers"])'
    table.undo()
    assert table.count_empty_cells_in().as_list()[2]["empty cells"] == 10


@pytest.mark.parametrize("word, columns, args", [("turn_into_text", ["hours", "marks"], {}),
                                                 ("turn_into_uppercase", ["name", "class"], {}),
                                                 ("replace_values_in", ["name", "class"], {"old": "A", "with_value": "a"})])
def test_more_one_column_words_take_a_list(word, columns, args):
    table = marks_table()
    getattr(table, word)(columns, **args)
    assert len(table._history) == 1


def test_change_column_with_a_list_sets_one_value_and_refuses_a_formula():
    table = sdata.table({"a": [1, 2], "b": [3, 4], "c": ["x", "y"]})
    table.change_column(["a", "b"], value=0)
    assert table.as_list() == [{"a": 0, "b": 0, "c": "x"}, {"a": 0, "b": 0, "c": "y"}]
    with pytest.raises(SimplydataError, match="sets each of them to one value="):
        table.change_column(["a", "b"], "a * 2")


# ---------------------------------------------------------------- reading files
def test_a_csv_with_a_comma_at_every_line_end_keeps_its_first_column(tmp_path, capsys):
    path = tmp_path / "ends.csv"
    path.write_text("a,b,c\napple,bat,5.7,\norange,cow,10,\n")
    table = sdata.table(str(path))
    assert 'Note: each line of "ends.csv" ends with "," after its last value' in capsys.readouterr().out
    assert table.as_list() == [{"a": "apple", "b": "bat", "c": 5.7}, {"a": "orange", "b": "cow", "c": 10.0}]


def test_a_csv_with_one_value_more_than_names_leaves_out_the_row_labels(tmp_path, capsys):
    # review of F1: read as R's write.table writes such files (the first value of each line is a row label), no
    # longer refused; every value stays under its own name, and the note says how to keep the labels
    path = tmp_path / "extra.csv"
    path.write_text("a,b,c\n4,apple,bat,5.7\n8,orange,cow,10\n")
    table = sdata.table(str(path))
    assert ('Note: each line of "extra.csv" has one value more than its line of column names (3 names, 4 values)'
            in capsys.readouterr().out)
    assert table.as_list() == [{"a": "apple", "b": "bat", "c": 5.7}, {"a": "orange", "b": "cow", "c": 10.0}]
    table = sdata.table(str(path), column_names=["row", "a", "b", "c"], skip_rows=1)
    assert table.get_row(0) == {"row": 4, "a": "apple", "b": "bat", "c": 5.7}


def test_spaces_after_commas_leave_the_column_names(tmp_path, capsys):
    path = tmp_path / "spaces.csv"
    path.write_text("a, b, c\n1, 2, 3\n")
    table = sdata.table(str(path))
    assert table.get_column_names() == ["a", "b", "c"]
    assert ('Note: some column names in "spaces.csv" had spaces at their start or end, which were taken off: '
            '" b" -> "b", " c" -> "c".') in capsys.readouterr().out


def test_column_names_on_a_file_with_names_says_so(tmp_path, capsys):
    path = tmp_path / "named.csv"
    path.write_text("x,y\n1,2\n3,4\n")
    table = sdata.table(str(path), column_names=["p", "q"])
    assert 'Note: the first row of "named.csv" looks like column names (x, y) and is kept as a row of data' in (
        capsys.readouterr().out)
    assert len(table) == 3  # told, not changed


def test_a_latin_1_file_is_read_with_its_encoding(tmp_path):
    path = tmp_path / "latin.csv"
    path.write_bytes("word,length\nTräumen,7\n".encode("latin-1"))
    assert sdata.table(str(path), encoding="latin-1").get_cell_at(row=0, column="word") == "Träumen"


def test_describe_columns_works_on_columns_named_b_and_c(capsys):
    table = sdata.table({"a": ["1", "2"], "b": ["2026-01-01", "2026-02-01"], "c": [1.5, 2.5]})
    table.turn_into_numbers("a")
    table.turn_into_dates("b")
    table.describe_columns()
    assert "2026-01-01" in capsys.readouterr().out


# ---------------------------------------------------------------- whole numbers with empty cells
def test_whole_numbers_with_empty_cells_stay_whole(capsys):
    table = sdata.table(sdata.get_example("shop"))
    row = table.get_row(0)
    assert row["customers"] == 56 and type(row["customers"]) is int
    assert type(table.get_cell_at(row=0, column="customers")) is int
    table.show_first_rows(1)
    assert "56.0" not in capsys.readouterr().out
    gaps = sdata.table({"a": [1, None, 3], "b": [1.5, 2.0, None]})
    assert gaps.get_row(0) == {"a": 1, "b": 1.5} and type(gaps.get_row(0)["a"]) is int
    gaps.show()
    out = capsys.readouterr().out
    assert "1.0" not in out.split("\n")[1] and "1.5" in out


# ---------------------------------------------------------------- dates
def test_a_year_or_a_month_means_the_whole_period(capsys):
    table = sdata.table(sdata.get_example("shop"))
    table.keep_rows_where("date", is_equal_to="2026-02")
    assert "Kept 56 of 180 rows where date is in 2026-02." in capsys.readouterr().out
    table.undo()
    table.keep_rows_where("date", is_between=["2026-01", "2026-02"])
    assert "Kept 118 of 180 rows where date is between 2026-01 and 2026-02" in capsys.readouterr().out


def test_times_with_a_utc_offset_are_read_as_utc(engine):
    table = on(engine, {"t": ["2024-03-01T10:00:00Z", "2024-03-01 12:00:00+02:00"]})
    table.turn_into_dates("t")
    first, second = table.get_cell_at(row=0, column="t"), table.get_cell_at(row=1, column="t")
    assert first == second == dt.datetime(2024, 3, 1, 10, tzinfo=dt.timezone.utc)


def test_dates_without_a_time_are_the_same_on_both_engines():
    pytest.importorskip("polars")
    read = []
    for engine in ("pandas", "polars"):
        table = on(engine, {"d": ["2024-03-01", "2024-03-05", None]})
        table.turn_into_dates("d")
        read.append(table.get_column("d"))
    assert read[0] == read[1] == [dt.datetime(2024, 3, 1), dt.datetime(2024, 3, 5), None]


# ---------------------------------------------------------------- putting values into a table
def test_add_column_takes_a_list_numbers_and_none(engine):
    table = on(engine, {"marks": [50, 60, 70]})
    table.add_column("id", value=[1, 2, 3])
    table.add_column("twice", value=table.get_column("marks") * 2)
    table.add_column("empty", value=None)
    assert table.get_row(1) == {"marks": 60, "id": 2, "twice": 120, "empty": None}
    with pytest.raises(SimplydataError, match="value= got 2 values, but the table has 3 rows"):
        table.add_column("short", value=[1, 2])


def test_sdata_table_makes_columns_from_records():
    point = namedtuple("point", "x y")
    assert sdata.table([point(0, 1), point(2, 3)]).as_list() == [{"x": 0, "y": 1}, {"x": 2, "y": 3}]

    @dataclasses.dataclass
    class Plot:
        name: str
        size: float

    assert sdata.table([Plot("a", 1.5)]).as_list() == [{"name": "a", "size": 1.5}]
    rows = sdata.table([{"a": 1, "b": 2}, {"a": 5, "c": 20}])
    assert rows.get_column_names() == ["a", "b", "c"] and rows.get_row(1)["b"] is None
    named = sdata.table([(1, "x"), (2, "y")], column_names=["n", "letter"])
    assert named.as_list() == [{"n": 1, "letter": "x"}, {"n": 2, "letter": "y"}]


# ---------------------------------------------------------------- counts come back (show words: see the review tests)
def test_count_empty_cells_in_gives_back_a_small_table():
    found = sdata.table(sdata.get_example("shop")).count_empty_cells_in()
    assert found.as_list() == [{"column": "date", "empty cells": 0}, {"column": "shop", "empty cells": 0},
                               {"column": "sales", "empty cells": 10}, {"column": "customers", "empty cells": 5}]


# ---------------------------------------------------------------- stacking tables
def test_add_rows_from_takes_a_list_and_fills_missing_columns(engine, capsys):
    table = on(engine, {"a": [1, 2], "b": ["x", "y"]})
    table.add_rows_from([sdata.table({"a": [3]}), sdata.table({"a": [4], "c": [9.5]})])
    out = capsys.readouterr().out
    assert 'Note: the column "b" is not in every other table, so the added rows have empty cells there.' in out
    assert 'Note: the column "c" is not in this table, so it was added, with empty cells in the rows already here.' in out
    assert table.get_column_names() == ["a", "b", "c"]
    assert table.get_row(3) == {"a": 4, "b": None, "c": 9.5}
    table.undo()
    assert len(table) == 2


# ================================================================ review of F1 (2026-11-30): each test below fails
# on 26b2084 (the F1 head the review read, with main merged) and passes after the fix
import builtins
import code
import contextlib
import functools
import io

from simplydata import _errors
from simplydata._errors import SimplydataTypeError
from simplydata.table import _row_sentences
from simplydata.table._row_sentences import why_no_row, written_reading

SAME_OBJECT = "same object under a second name"


def said_on_marks(condition, capsys):
    marks_table().keep_rows_where(condition)
    return capsys.readouterr().out


# ---------------------------------------------------------------- D3: a reason is said only when the table shows it
def test_and_parts_that_each_match_some_rows_say_so(capsys):
    out = said_on_marks("marks > 90 and class == 'C'", capsys)
    assert ("Kept 0 of 54 rows where marks is above 90 and class is \"C\" (both must be true). No row met the "
            "condition: each part matches some rows, but no row meets both.") in out
    assert "the biggest is" not in out  # 98 is above 90: that is not why


def test_a_part_that_no_row_matches_is_the_one_named(capsys):
    out = said_on_marks("subject == 'Maths' and name == 'Nobody'", capsys)
    assert 'No row met the condition: no cell in "name" is "Nobody". Its values:' in out
    assert 'no cell in "subject"' not in out  # Maths is there


def test_two_ranges_of_one_column_that_never_meet(capsys):
    out = said_on_marks("marks > 50 and marks < 40", capsys)
    assert "No row met the condition: each part matches some rows, but no row meets both." in out
    assert "the biggest is" not in out


def test_three_parts_that_each_match_some_rows(capsys):
    out = said_on_marks("marks > 90 and class == 'C' and hours > 1", capsys)
    assert "No row met the condition: each part matches some rows, but no row meets all of them." in out


def test_plain_reasons_are_checked_on_the_table():
    frame = marks_table()._frame  # marks go from 31 to 98
    for option, value in [("above", 90), ("below", 40), ("at_least", 98), ("at_most", 31), ("equal_to", 61),
                          ("between", [40, 60])]:
        assert why_no_row(frame, "marks", option, value) == "", (option, value)
    assert why_no_row(frame, "marks", "above", 98) == 'no value in "marks" is above 98: the biggest is 98.'
    assert why_no_row(frame, "marks", "at_least", 99) == 'no value in "marks" is 99 or more: the biggest is 98.'
    assert why_no_row(frame, "marks", "below", 31) == 'no value in "marks" is below 31: the smallest is 31.'
    assert why_no_row(frame, "marks", "at_most", 30) == 'no value in "marks" is 30 or less: the smallest is 31.'
    for option, value in [("equal_to", "Maths"), ("one_of", ["Maths", "Art"]), ("contains", "ath"),
                          ("starts_with", "Ma"), ("ends_with", "ths")]:
        assert why_no_row(frame, "subject", option, value) == "", (option, value)
    assert why_no_row(frame, "subject", "equal_to", "maths", any_case=True) == ""
    assert why_no_row(frame, "subject", "equal_to", "Art").startswith('no cell in "subject" is "Art".')


def test_plain_condition_after_an_earlier_filter_reads_the_table_as_it_is(capsys):
    table = marks_table()
    table.keep_rows_where("class", is_equal_to="C")
    capsys.readouterr()
    table.keep_rows_where("marks", is_above=90)
    assert 'No row met the condition: no value in "marks" is above 90: the biggest is 87.' in capsys.readouterr().out


# ---------------------------------------------------------------- a value more on each line of a CSV
def test_trailing_commas_are_found_in_the_lines_themselves(tmp_path, capsys):
    path = tmp_path / "ends.csv"
    path.write_text("made by a machine\n# a note\na,b,c\n1,2,3,\n# another note\n4,5,6,\n")
    table = sdata.table(str(path), skip_rows=1, skip_lines_starting_with="#")
    assert 'Note: each line of "ends.csv" ends with "," after its last value' in capsys.readouterr().out
    assert table.as_list() == [{"a": 1, "b": 2, "c": 3}, {"a": 4, "b": 5, "c": 6}]


def test_a_quoted_last_value_that_ends_with_a_comma_is_not_a_trailing_comma(tmp_path, capsys):
    path = tmp_path / "quoted.csv"
    path.write_text('a,b\nr1,1,"x,"\nr2,2,"y,"\n')
    table = sdata.table(str(path))
    assert table.as_list() == [{"a": 1, "b": "x,"}, {"a": 2, "b": "y,"}]
    assert "taken as row labels" in capsys.readouterr().out


R_NOTE = ('Note: each line of "{name}" has one value more than its line of column names (2 names, 3 values), '
          "as R's "
          "write.table writes its row names: the first value of each line was taken as row labels and left out, "
          "because simplydata tables keep no row labels (they number the rows 1, 2, 3 ...). To keep them as a "
          'column, give a name for every value:  sdata.table("{name}", column_names=["row", "a", "b"], skip_rows=1)')


@pytest.mark.parametrize("fast", [False, True])
def test_r_write_table_files_are_read_without_moving_a_column(tmp_path, capsys, fast):
    if fast:
        pytest.importorskip("polars")
    path = tmp_path / "rindex.csv"
    path.write_text("a,b\nr1,1,2\nr2,3,4\n")
    table = sdata.table(str(path), fast=fast)
    assert R_NOTE.format(name="rindex.csv") in capsys.readouterr().out
    assert table.as_list() == [{"a": 1, "b": 2}, {"a": 3, "b": 4}]


@pytest.mark.parametrize("fast", [False, True])
def test_r_write_table_files_with_an_empty_last_column_are_not_trailing_commas(tmp_path, capsys, fast):
    if fast:
        pytest.importorskip("polars")
    path = tmp_path / "rempty.csv"
    path.write_text("a,b\nr1,1,NA\nr2,3,NA\n")
    table = sdata.table(str(path), fast=fast)
    out = capsys.readouterr().out
    assert R_NOTE.format(name="rempty.csv") in out and "ends with" not in out
    assert [table.get_row(0), table.get_row(1)] == [{"a": 1, "b": None}, {"a": 3, "b": None}]


def test_trailing_commas_with_fast_give_no_raw_polars_error(tmp_path, capsys):
    pytest.importorskip("polars")
    path = tmp_path / "ends.csv"
    path.write_text("a,b,c\n1,2,3,\n4,5,6,\n")
    table = sdata.table(str(path), fast=True)
    assert 'ends with "," after its last value' in capsys.readouterr().out
    assert table.as_list() == [{"a": 1, "b": 2, "c": 3}, {"a": 4, "b": 5, "c": 6}]


# ---------------------------------------------------------------- show() gives back nothing, as print()
def test_show_words_give_back_nothing(monkeypatch):
    table = marks_table()
    assert table.show() is None
    assert table.show(rows=2) is None
    assert table.show(rows=range(0, 2)) is None
    # owner's decision D8 (2026-11-30): show_first_rows and show_last_rows give back the rows they show, as pandas
    # head() and tail(), and the table itself does not change
    assert len(table.show_first_rows(3)) == 3 and len(table.show_last_rows(3)) == 3 and len(table) == 54
    assert "<table" in table._repr_html_()
    shown = []  # Jupyter shows a table with _repr_html_, as before (now through _ipython_display_)
    fake = type(sys)("IPython")
    fake.get_ipython = lambda: None
    display = type(sys)("IPython.display")
    display.display = lambda data, raw=False: shown.append(data)
    monkeypatch.setitem(sys.modules, "IPython", fake)
    monkeypatch.setitem(sys.modules, "IPython.display", display)
    table._ipython_display_()
    assert "<table" in shown[0]["text/html"]


def test_a_show_word_in_the_python_prompt_shows_the_table_once():
    shell = code.InteractiveInterpreter({"sdata": sdata})
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        shell.runsource('t = sdata.get_example("marks")')
        shell.runsource("t.show_first_rows(2)", symbol="single")
    assert "simplydata table:" not in out.getvalue()  # the prompt prints a result that is not None a second time
    assert out.getvalue().count("Asha") == 2


def test_show_words_do_not_import_ipython(monkeypatch):
    table = marks_table()
    asked = []
    real = builtins.__import__

    def watch(name, *args, **kwargs):
        if name.split(".")[0] == "IPython":
            asked.append(name)
        return real(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", watch)
    with contextlib.redirect_stdout(io.StringIO()):
        table.show_first_rows(2)
        table.show_last_rows(2)
        table.show(rows=2)
    assert asked == []


@pytest.mark.parametrize("rows", [float("inf"), 2.7, float("nan"), -1])
def test_show_first_and_last_rows_need_a_whole_number(rows):
    for word in ("show_first_rows", "show_last_rows"):
        with pytest.raises(SimplydataError, match="a whole number such as 5"):
            getattr(marks_table(), word)(rows)


# ---------------------------------------------------------------- a list of columns is one step
def test_a_list_of_columns_changes_nothing_when_a_later_column_fails(capsys):
    table = sdata.table({"a": [1.0, None, 3.0], "b": [1.5, 2.0, None], "name": ["x", None, "z"]})
    before = table.as_pandas()
    with pytest.raises(SimplydataError) as found:
        table.fill_empty_cells_in(["a", "name"], with_the="average")
    assert 'with_the="average" needs numbers, but "name" is a text column' in str(found.value)
    assert ('Nothing was changed: the step stopped at "name", so the columns before it were put back as they were.'
            in str(found.value))
    pd.testing.assert_frame_equal(table.as_pandas(), before)
    capsys.readouterr()
    table.show_steps()
    assert capsys.readouterr().out == "No steps yet.\n"


# ---------------------------------------------------------------- is_not_equal_to= a list
def test_is_not_equal_to_a_list_points_to_what_was_meant():
    with pytest.raises(SimplydataError) as found:
        marks_table().remove_rows_where("class", is_not_equal_to=["A", "B"])
    assert ('is_not_equal_to= takes one value. To remove the rows whose class is none of ["A", "B"], write '
            'table.keep_rows_where("class", is_one_of=["A", "B"])') in str(found.value)
    with pytest.raises(SimplydataError) as found:
        marks_table().keep_rows_where("class", is_not_equal_to=["A", "B"])
    assert ('is_not_equal_to= takes one value. To keep the rows whose class is none of ["A", "B"], write '
            'table.remove_rows_where("class", is_one_of=["A", "B"])') in str(found.value)


# ---------------------------------------------------------------- D1: the note only for the word's own call
def test_no_same_table_note_when_the_word_is_called_by_another_function(capsys):
    table = marks_table()
    _errors._NOTED.discard(SAME_OBJECT)
    out1 = list(map(table.keep_rows_where, ["marks > 50"]))
    out2 = sorted(map(table.keep_rows_where, ["marks > 55"]), key=len)
    out3 = sum(map(len, map(table.keep_rows_where, ["marks > 60"])))
    out4 = functools.reduce(lambda part, condition: part.keep_rows_where(condition), ["marks > 65"], table)
    assert "Note: out" not in capsys.readouterr().out
    assert out1[0] is out2[0] is out4 is table and out3 > 0
    del out1, out2, out4  # one other name of the table, as the note needs
    small = table.keep_rows_where("marks", is_above=70)  # the word's own call still gets the note
    assert "Note: small and table are now the same table" in capsys.readouterr().out
    assert small is table


def test_no_same_table_note_for_undo(capsys):
    table = marks_table()
    table.keep_rows_where("marks", is_above=50)
    table.keep_rows_where("marks", is_above=60)
    _errors._NOTED.discard(SAME_OBJECT)
    earlier = table.undo()
    assert "Note" not in capsys.readouterr().out
    assert earlier is table


# ---------------------------------------------------------------- D2: the old places stopped working in version 0.4.0
def test_three_values_in_the_old_places_stop_and_name_each_option(capsys):
    shop = sdata.table(sdata.get_example("shop"))
    with pytest.raises(SimplydataError) as found:
        shop.find_average_of("sales", "date", "month")
    assert str(found.value) == ('.find_average_of() takes the column first; the other options go by name: '
                                'table.find_average_of("sales", for_each_group_in="date", every="month") (values given '
                                "by place stopped working in version 0.4.0).")
    assert "Note" not in capsys.readouterr().out
    assert len(shop.find_average_of("sales", for_each_group_in="date", every="month").as_list()) > 0
    with pytest.raises(SimplydataError, match="given twice"):
        shop.find_average_of("sales", "date", "month", every="week")


# ---------------------------------------------------------------- whole numbers with empty cells
def test_whole_number_reading_is_in_the_help():
    for word in ("get_cell_at", "get_row"):
        assert "whole numbers with empty cells" in " ".join(getattr(sdata.table({"a": [1]}), word).__doc__.split())


def test_empty_cells_look_the_same_in_every_number_column():
    table = sdata.table({"n": [1, None, 3], "x": [1.5, None, 2.0]})
    shown = repr(table)
    assert "<NA>" not in shown and shown.count("NaN") == 2
    assert "1.0" not in shown.splitlines()[2]  # whole numbers stay whole
    assert "<NA>" not in table._repr_html_()


# ---------------------------------------------------------------- written conditions: a year or a month; quotes
@pytest.mark.parametrize("period", ["2026", "2026-02"])
def test_a_written_year_or_month_means_the_whole_period(period, capsys):
    plain = sdata.table(sdata.get_example("shop")).keep_rows_where("date", is_equal_to=period)
    written = sdata.table(sdata.get_example("shop")).keep_rows_where(f"date == '{period}'")
    pd.testing.assert_frame_equal(written.as_pandas(), plain.as_pandas())
    others = sdata.table(sdata.get_example("shop")).keep_rows_where(f"date != '{period}'")
    assert len(others) == 180 - len(plain)


def test_text_with_double_quotes_is_shown_unambiguously(capsys):
    table = sdata.table({"name": ['He said "hi"', "Ben"]})
    table.keep_rows_where("name", is_equal_to='She said "no"')
    out = capsys.readouterr().out
    assert 'where name is "She said \\"no\\""' in out
    assert 'no cell in "name" is "She said \\"no\\"". Its values: "He said \\"hi\\"", "Ben".' in out
    table.undo()
    capsys.readouterr()
    table.keep_rows_where("name == 'She said \"no\"'")
    assert 'where name is "She said \\"no\\""' in capsys.readouterr().out


def test_the_names_kept_for_reading_back_do_not_grow():
    for i in range(600):
        written_reading(f"class == '{i}' and `my col` > {i}", ["class", "my col"])
    assert len(_row_sentences._NAMES) <= 256
