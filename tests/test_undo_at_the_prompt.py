"""Lines typed one by one (the Python prompt, exec): Python keeps no source for them, and a new line can get the place
in memory of the line before it. Each is still a line of its own: undo() takes back the last one only."""

from __future__ import annotations

import os
import subprocess
import sys

import pytest

import simplydata as sdata

START = 't = sdata.table({"a": list(range(20)), "b": list(range(20))})'


def typed(*lines) -> tuple:
    """The numbers of rows that count(t) printed, and all that was printed: lines typed at the real
    Python prompt (python -i)."""
    begin = ["import simplydata as sdata", "count = lambda t: print('ROWS', len(t.as_pandas()))", START]
    done = subprocess.run([sys.executable, "-i", "-q"], input="\n".join([*begin, *lines, ""]), capture_output=True,
                          text=True, encoding="utf-8", timeout=120,
                          env={**os.environ, "PYTHONIOENCODING": "utf-8", "SIMPLYDATA_NO_CITE_LIST": "1"})
    assert "Error" not in done.stderr, done.stderr
    return [int(line.split("ROWS ")[1]) for line in done.stdout.splitlines() if "ROWS " in line], done.stdout


@pytest.mark.parametrize("second", ['t.keep_rows_where("b < 15")', 'x = 1; t.keep_rows_where("b < 15")',
                                    'x = 1; y = 2; z = x + y; t.keep_rows_where("b < 15")'])
def test_undo_takes_back_only_the_last_line_typed(second):
    rows, out = typed('t.keep_rows_where("a > 3")', second, "count(t)", "t.undo()", "count(t)", "t.undo()", "count(t)")
    assert rows == [11, 16, 20]
    assert out.count("The table was changed") == 2


def test_a_chain_typed_on_one_line_is_still_taken_back_whole():
    rows, _ = typed('t.keep_rows_where("a > 3").keep_rows_where("b < 15")', "count(t)", "t.undo()", "count(t)")
    assert rows == [11, 20]


def test_the_same_code_run_again_is_a_line_of_its_own():
    names = {"t": sdata.table({"a": list(range(20))})}
    line = compile("t.remove_rows_by_position(1)", "<typed>", "exec")
    exec(line, names)
    exec(line, names)
    names["t"].undo()
    assert len(names["t"].as_pandas()) == 19
