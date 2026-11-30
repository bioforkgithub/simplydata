"""When a word stops with an error, say so if an earlier step of the same statement had already changed the table.

    table.keep_rows_by_position(3, to=5).get_columns("marks")

keep_rows_by_position changes the table, then get_columns (not a word) stops. Without a reminder you would not know
that the table now holds 3 rows. The signal is exact, never a guess: each change remembers where your code was when
it happened (the frame of your code, its code object and the place of the call in it, f_lasti). The error adds the
reminder only when

  * it happens in the same running frame of your code, at a later call,
  * both calls are in the same statement of your source (Python's ast; the statement is found from the positions
    Python keeps for each call, code.co_positions()), and
  * that change is still the table's last step (it was not undone).

Where the source cannot be read (code typed with python -c, for example) nothing is added.
"""

from __future__ import annotations

import ast
import linecache
import sys

from .._errors import _in_package

_STATEMENTS: dict = {}  # file name -> (its source, the spans of its statements)


def where_your_code_is():
    """(id of the frame, its code object, the place of the call) of the first frame outside simplydata, or None."""
    frame = sys._getframe(1)
    while frame is not None and _in_package(frame.f_code.co_filename):
        frame = frame.f_back
    if frame is None:
        return None
    return id(frame), frame.f_code, frame.f_lasti


def _spans(filename: str):
    lines = linecache.getlines(filename)
    if not lines:
        return None
    source = "".join(lines)
    known = _STATEMENTS.get(filename)
    if known is not None and known[0] == source:
        return known[1]
    try:
        tree = ast.parse(source)
    except (SyntaxError, ValueError):
        return None
    spans = [(n.lineno, n.col_offset, n.end_lineno, n.end_col_offset) for n in ast.walk(tree)
             if isinstance(n, ast.stmt) and n.end_lineno is not None]
    _STATEMENTS[filename] = (source, spans)
    return spans


def _statement(code, lasti: int, spans):
    """The smallest statement that holds the call at lasti (its span), or None."""
    try:
        line, _end_line, col, _end_col = list(code.co_positions())[lasti // 2]
    except (IndexError, ValueError):
        return None
    if line is None or col is None:
        return None
    holding = [s for s in spans if (s[0], s[1]) <= (line, col) and (line, col) < (s[2], s[3])]
    if not holding:
        return None
    return min(holding, key=lambda s: (s[2] - s[0], s[3] - s[1] if s[2] == s[0] else 0, -s[0], -s[1]))


def changed_earlier_in_this_statement(table) -> str | None:
    """The step an earlier call of this statement made on the table (still its last step), or None."""
    changed = table.__dict__.get("_changed_at")
    history = table.__dict__.get("_history")
    if not changed or not history or history[-1] is not changed[1]:
        return None
    then = changed[0]
    now = where_your_code_is()
    if then is None or now is None or then[0] != now[0] or then[1] is not now[1] or now[2] <= then[2]:
        return None
    spans = _spans(now[1].co_filename)
    if not spans:
        return None
    first, second = _statement(now[1], then[2], spans), _statement(now[1], now[2], spans)
    if first is None or first != second:
        return None
    return changed[1][0]


def reminder(table) -> str:
    """The line added to the error, or "" when no earlier step of this statement changed the table."""
    what = changed_earlier_in_this_statement(table)
    if what is None:
        return ""
    return (f"\nNote: an earlier step on this line had already changed the table ({what}); table.undo() takes it "
            "back.")
