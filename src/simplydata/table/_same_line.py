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
import itertools
import linecache
import sys
import weakref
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


# ---------------------------------------------------------------------------- one line of code = one run of steps
# Owner's refinement of D3 (2026-11-30, chain sweep): the undo reminder is said once per line of your code, and
# table.undo() takes back every step of the last line. A line run is the steps made by one statement of your code
# (the same running frame, the same code, the same statement; its line when the source cannot be read), while the
# calls go forward in it (a later call has a later instruction) or belong to the same word call. A loop that runs
# the line again starts at an earlier instruction, so each pass is a run of its own. Only plain values are kept.
_RUN_NUMBERS = itertools.count(1)


def _your_frame():
    frame = sys._getframe(2)
    while frame is not None and _in_package(frame.f_code.co_filename):
        frame = frame.f_back
    return frame


_CODE_NUMBERS: dict = {}  # id of a code object -> (a weak reference to it, its number)


def _code_number(code) -> int:
    """A number of its own for each piece of code. Each line typed at the Python prompt is compiled on its own, with the
    same file name and first line, and may get the place in memory (the id) of the line before it, frame and all: by the
    id alone two typed lines looked like one, and undo() took back both."""
    known = _CODE_NUMBERS.get(id(code))
    if known is not None and known[0]() is code:
        return known[1]
    number, place = next(_RUN_NUMBERS), id(code)

    def forget(gone):
        if _CODE_NUMBERS.get(place, (None,))[0] is gone:
            del _CODE_NUMBERS[place]

    _CODE_NUMBERS[place] = (weakref.ref(code, forget), number)
    return number


def _place(frame):
    """(id of the frame, which code, which statement) of the call running in your code, and its instruction."""
    code, lasti = frame.f_code, frame.f_lasti
    spans = _spans(code.co_filename)
    statement = _statement(code, lasti, spans) if spans else None
    where = ("statement", statement) if statement is not None else ("line", frame.f_lineno)
    return (id(frame), (code.co_filename, code.co_qualname, code.co_firstlineno, _code_number(code)), where), lasti


def line_run(obj) -> dict:
    """The run of the line now running on obj: {"number", "said", ...}; made at the first step of the line.

    Called by every step that changes obj (and by its sentence before the change); the calls of one word share one
    run."""
    from .._errors import _CALLS

    call = getattr(_CALLS, "number", 0)
    try:
        frame = _your_frame()
        key, lasti = _place(frame) if frame is not None else (None, -1)
        del frame
    except Exception:  # noqa: BLE001 - bookkeeping never stops a word
        key, lasti = None, -1
    last = obj.__dict__.get("_line_run")
    if last is not None and key is not None and last["key"] == key and (lasti > last["lasti"] or call == last["call"]):
        last["lasti"], last["call"] = max(lasti, last["lasti"]), call
        return last
    run = {"number": next(_RUN_NUMBERS), "key": key, "lasti": lasti, "call": call, "said": False}
    object.__setattr__(obj, "_line_run", run)
    return run


_TREES: OrderedDict = OrderedDict()  # file name -> (its source, its ast), newest last


def _tree_of(filename: str):
    lines = linecache.getlines(filename)
    if not lines:
        return None
    source = "".join(lines)
    known = _TREES.get(filename)
    if known is not None and known[0] == source:
        _TREES.move_to_end(filename)
        return known[1]
    try:
        tree = ast.parse(source)
    except (SyntaxError, ValueError):
        return None
    _TREES[filename] = (source, tree)
    while len(_TREES) > _STATEMENTS_KEPT:
        _TREES.popitem(last=False)
    return tree


def result_used_by_next_word() -> bool:
    """True when your code calls something on the result of the word now running: table.word(...).next(...)."""
    try:
        frame = _your_frame()
        if frame is None:
            return False
        code, lasti = frame.f_code, frame.f_lasti
        del frame
        line, end_line, col, end_col = list(code.co_positions())[lasti // 2]
        tree = _tree_of(code.co_filename)
    except Exception:  # noqa: BLE001
        return False
    if tree is None or line is None:
        return _next_instruction_reads_attribute(code, lasti)  # no source (exec, python -c): the bytecode tells
    return any(isinstance(node, ast.Attribute) and isinstance(node.value, ast.Call)
               and (node.value.lineno, node.value.end_lineno, node.value.col_offset, node.value.end_col_offset)
               == (line, end_line, col, end_col) for node in ast.walk(tree))


def _next_instruction_reads_attribute(code, lasti: int) -> bool:
    """True when the instruction after the running call reads an attribute of its result (table.word(...).next):
    Python's own bytecode (LOAD_ATTR, or LOAD_METHOD before Python 3.12), for code whose source cannot be read."""
    import dis

    for found in dis.get_instructions(code):
        if found.offset > lasti:
            return found.opname in ("LOAD_ATTR", "LOAD_METHOD")
    return False


_SAID_ON_LINE = {"key": None, "lasti": -1, "call": 0, "notes": set()}  # the notes said on the line now running


def first_time_on_this_line(note: str) -> bool:
    """True the first time a note is said on the line of your code now running (any object), False after that on
    the same line; a new line, or the same line run again (a loop), starts afresh. The "values repeat" note of
    every statistics word in a chain is said once (chain sweep 2026-11-30, cause 14)."""
    from .._errors import _CALLS

    call = getattr(_CALLS, "number", 0)
    try:
        frame = _your_frame()
        key, lasti = _place(frame) if frame is not None else (None, -1)
        del frame
    except Exception:  # noqa: BLE001 - a note is said when the line cannot be known
        return True
    said = _SAID_ON_LINE
    if key is None or said["key"] != key or not (lasti > said["lasti"] or call == said["call"]):
        said.update(key=key, notes=set())
    said["lasti"], said["call"] = lasti, call
    if note in said["notes"]:
        return False
    said["notes"].add(note)
    return True
