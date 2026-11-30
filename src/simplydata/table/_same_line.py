"""When a word stops with an error, say so if an earlier step of the same statement had already changed the table.

    table.keep_rows_by_position(3, to=5).get_columns("marks")

keep_rows_by_position changes the table, then get_columns (not a word) stops. Without a reminder you would not know
that the table now holds 3 rows. The signal is exact, never a guess: each change remembers where your code was when
it happened (the frame of your code, which code it runs and the place of the call in it, f_lasti). Only plain
values are kept (numbers and names, never the frame or its code object), so a changed table can still be pickled and
copied. The error adds the reminder only when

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
from collections import OrderedDict

from .._errors import _in_package

_STATEMENTS: OrderedDict = OrderedDict()  # file name -> (its source, the spans of its statements), newest last
_STATEMENTS_KEPT = 16  # the files remembered at most: a long session never keeps every file it ran


def where_your_code_is():
    """(id of the frame, (file, name, first line) of its code, the place of the call) of the first frame outside
    simplydata, or None. Plain values only, so that a table that keeps them can be pickled."""
    frame = sys._getframe(1)
    while frame is not None and _in_package(frame.f_code.co_filename):
        frame = frame.f_back
    if frame is None:
        return None
    code = frame.f_code
    return id(frame), (code.co_filename, code.co_qualname, code.co_firstlineno), frame.f_lasti


def _running_code():
    """The code object of the first frame outside simplydata (to read the positions of its calls), or None."""
    frame = sys._getframe(1)
    while frame is not None and _in_package(frame.f_code.co_filename):
        frame = frame.f_back
    return None if frame is None else frame.f_code


def _spans(filename: str):
    lines = linecache.getlines(filename)
    if not lines:
        return None
    source = "".join(lines)
    known = _STATEMENTS.get(filename)
    if known is not None and known[0] == source:
        _STATEMENTS.move_to_end(filename)
        return known[1]
    try:
        tree = ast.parse(source)
    except (SyntaxError, ValueError):
        return None
    spans = [(n.lineno, n.col_offset, n.end_lineno, n.end_col_offset) for n in ast.walk(tree)
             if isinstance(n, ast.stmt) and n.end_lineno is not None]
    _STATEMENTS[filename] = (source, spans)
    _STATEMENTS.move_to_end(filename)
    while len(_STATEMENTS) > _STATEMENTS_KEPT:
        _STATEMENTS.popitem(last=False)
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
    if then is None or now is None or then[0] != now[0] or then[1] != now[1] or now[2] <= then[2]:
        return None
    code = _running_code()
    if code is None:
        return None
    spans = _spans(code.co_filename)
    if not spans:
        return None
    first, second = _statement(code, then[2], spans), _statement(code, now[2], spans)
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
