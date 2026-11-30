"""with sdata.hide_answer_lines(): the answer lines of simplydata's words are hidden inside the block (approved by
Manish 2026-11-30). Notes, errors, warnings, your own print(), the show_ words and sdata.help still show; every word
gives back the same value as outside; the sentences come back after the block, also after an error.

table.run_on_each_group uses the same rule while your function runs, so the notes of the words inside it now show
(test_run_on_each_group_now_shows_the_notes_inside_your_function fails on ff4326a, where they were dropped)."""

import os
import sys
import threading
import warnings

import pandas as pd
import pytest

import simplydata as sdata
from simplydata import SimplydataError, _errors

ENGINES = [False, True]


def _messy(fast):
    if fast:
        pytest.importorskip("polars")
    return sdata.table(pd.DataFrame({"name": ["Asha", "Ben", "Chen", "Dina"], "num": ["12.5", "7", "x", "3"],
                                     "class": ["A", "A", "B", "B"]}), fast=fast)


def _package_print(code: str):
    """Run print() calls as if simplydata's own code printed them (the file name is inside the package)."""
    folder = os.path.dirname(os.path.abspath(_errors.__file__))
    exec(compile(code, os.path.join(folder, "_printing_for_a_test.py"), "exec"), {})


@pytest.mark.parametrize("fast", ENGINES)
def test_notes_still_show_and_answer_sentences_do_not(fast, capsys):
    table = _messy(fast)
    capsys.readouterr()
    with sdata.hide_answer_lines():
        table.turn_into_numbers("num")
        rows = table.count_rows()
        table.find_average_of("num", for_each_group_in="class")
    out = capsys.readouterr().out
    assert out.startswith("Note: 1 cell could not become numbers and is now empty")
    assert "The table has" not in out and "average" not in out.lower()
    assert "Method:" not in out
    assert rows == 4


@pytest.mark.parametrize("fast", ENGINES)
def test_values_are_the_same_inside_and_outside(fast, capsys):
    table = sdata.get_example("marks")
    if fast:
        table = sdata.table(table.as_pandas(), fast=True)
    with sdata.hide_answer_lines():
        inside = (table.count_rows(for_each_group_in="class").as_pandas(),
                  table.find_average_of("marks", for_each_group_in="class").as_pandas(),
                  table.find_average_of("marks"), table.get_row(3), table.count_rows())
    outside = (table.count_rows(for_each_group_in="class").as_pandas(),
               table.find_average_of("marks", for_each_group_in="class").as_pandas(),
               table.find_average_of("marks"), table.get_row(3), table.count_rows())
    pd.testing.assert_frame_equal(inside[0], outside[0])
    pd.testing.assert_frame_equal(inside[1], outside[1])
    assert inside[2:] == outside[2:]


def test_your_own_print_show_words_help_and_warnings_still_show(capsys):
    table = sdata.get_example("marks")
    capsys.readouterr()
    with sdata.hide_answer_lines():
        print("MY OWN LINE")
        table.show_first_rows(2)
        sdata.help("get_row")
        with pytest.warns(UserWarning, match="my warning"):
            warnings.warn("my warning")
        table.count_rows()
    out = capsys.readouterr().out
    assert "MY OWN LINE" in out
    assert "Asha" in out  # the rows show_first_rows was asked to show
    assert "table.get_row(3)" in out  # sdata.help
    assert "The table has" not in out


def test_sentences_come_back_after_the_block_and_after_an_error(capsys):
    table = sdata.get_example("marks")
    before = sys.stdout
    with sdata.hide_answer_lines():
        table.count_rows()
    assert sys.stdout is before
    table.count_rows()
    assert capsys.readouterr().out.count("The table has 54 rows.") == 1
    with pytest.raises(SimplydataError, match="nme"):  # the error itself is shown, never swallowed
        with sdata.hide_answer_lines():
            table.keep_columns("nme")
    assert sys.stdout is before
    table.count_rows()
    assert "The table has 54 rows." in capsys.readouterr().out


def test_blocks_inside_blocks(capsys):
    table = sdata.get_example("marks")
    capsys.readouterr()
    hiding = sdata.hide_answer_lines()
    with hiding:
        with sdata.hide_answer_lines():
            table.count_rows()
        table.count_rows()  # the outer block is still open
        with hiding:  # the same object again, inside itself
            table.count_rows()
        table.count_rows()
    assert capsys.readouterr().out == ""
    table.count_rows()
    assert capsys.readouterr().out == "The table has 54 rows.\n"


def test_called_without_with_hides_nothing_and_says_so_once(capsys):
    table = sdata.get_example("marks")
    capsys.readouterr()
    sdata.hide_answer_lines()
    table.count_rows()
    table.count_rows()
    out = capsys.readouterr().out
    assert out.count("Note: sdata.hide_answer_lines() works only as a block") == 1
    assert out.count("The table has 54 rows.") == 2  # nothing hidden
    assert "with sdata.hide_answer_lines():" in out
    with sdata.hide_answer_lines():  # used as a block: no note
        table.count_rows()
    assert capsys.readouterr().out == ""
    assert "with sdata.hide_answer_lines():" in repr(sdata.hide_answer_lines())
    _errors._QUIET.not_as_block = False


def test_a_wrong_option_gets_the_friendly_sentence():
    with pytest.raises(SimplydataError, match="hide_answer_lines"):
        sdata.hide_answer_lines(quietly=True)


def test_the_line_rule_notes_with_their_indented_lines_pass(capsys):
    capsys.readouterr()
    with sdata.hide_answer_lines():
        _package_print(
            'print("The answer is 5.")\n'
            'print("Method: SciPy stats.ttest_ind")\n'
            'print("Note: 2 rows were left out.")\n'
            'print("  the rows 4 and 9")\n'
            'print("    and why")\n'
            'print("   column  value")\n'  # an indented table straight after a note line is taken as part of it
            'print("Back to the answer.")\n'
            'print("  indented, but not after a note")\n'
            'print("Note:", "two", "parts")\n'
            'print("The total is 3.\\nNote: one value was empty.\\nso it was left out")\n'
            'print("  Note: an indented note")\n')
    out = capsys.readouterr().out
    assert out == ("Note: 2 rows were left out.\n  the rows 4 and 9\n    and why\n   column  value\n"
                   "Note: two parts\nNote: one value was empty.\nso it was left out\n  Note: an indented note\n")


def test_a_block_in_one_thread_does_not_hide_another_threads_lines(capsys):
    table = sdata.get_example("marks")
    capsys.readouterr()
    inside, done = threading.Event(), threading.Event()

    def quiet():
        with sdata.hide_answer_lines():
            inside.set()
            table.count_rows()
            done.wait(10)
            table.count_rows()

    worker = threading.Thread(target=quiet)
    worker.start()
    assert inside.wait(10)
    table.find_average_of("marks")  # this thread is not in a block
    done.set()
    worker.join(10)
    out = capsys.readouterr().out
    assert "The average of" in out or "average" in out.lower()
    assert "The table has" not in out


@pytest.mark.parametrize("fast", ENGINES)
def test_run_on_each_group_now_shows_the_notes_inside_your_function(fast, capsys):
    table = _messy(fast)
    capsys.readouterr()

    def numbers(rows):
        rows.turn_into_numbers("num")  # group B holds "x": a note
        return rows.count_rows()

    got = table.run_on_each_group(numbers, for_each_group_in="class")
    out = capsys.readouterr().out
    assert "Note: 1 cell could not become numbers and is now empty" in out
    assert "The table has" not in out  # the answer sentences inside the function stay left out
    assert out.strip().splitlines()[-1].startswith("Ran numbers() on each of the 2 groups")
    assert [row["numbers"] for row in got.as_list()] == [2, 2]


def test_help_and_the_other_names_point_to_it(capsys):
    from simplydata import _cite, learn

    assert "sdata.hide_answer_lines" in dict(learn.GROUPS)["Help"]
    assert "sdata.hide_answer_lines" in _cite.OWN_WORDS
    assert "hide_answer_lines" in sdata.__all__
    for other in ("quiet", "quietly", "silent", "verbose", "suppressMessages", "invisible", "redirect_stdout",
                  "capture_output", "mute", "hush"):
        capsys.readouterr()
        sdata.help(other)
        assert "sdata.hide_answer_lines()" in capsys.readouterr().out, other
    with pytest.raises(AttributeError, match="hide_answer_lines"):
        sdata.quiet  # noqa: B018 - a name from another tool never runs, it points to the word
