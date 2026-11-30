"""One note per session when the result of a changing word is stored under a second name (owner's decision D1).

simplydata words change the table itself and give the same table back, so chains keep working. A pandas or Polars
user writes small = table.keep_rows_where(...) and expects table to stay whole; in simplydata small and table are
then two names of one table. Nothing changes in how the words work ("tell, don't guess"); the first time this
happens in a session, one note says so, with the real names and the real word:

    Note: small and table are now the same table: simplydata changes the table itself. For a separate table, as in
    pandas: small = table.make_copy().keep_rows_where(...)

How it is found, without guessing:

  * the word changed the object (its undo list has a new last step) and gave the same object back;
  * the call running in your code is the word's own call: the instruction that put the called thing on the stack is
    LOAD_ATTR (or LOAD_METHOD, Python 3.10 and 3.11) with the word's name, found by counting back over the values the
    call takes (dis.stack_effect). So list(map(table.keep_rows_where, ...)), sorted(...), sum(...) and
    functools.reduce(...), which call the word from inside another function, give no note;
  * your code stores the result at once: in the code of the frame that called the word, the instruction after the
    call (f_lasti, the instruction running) is STORE_NAME, STORE_FAST, STORE_GLOBAL or STORE_DEREF (Python's dis
    module; a script, a function, a closure and a Jupyter or IPython cell all store this way);
  * the name it is stored under is not already a name of this object, and exactly one other name of your code is:
    that is the name the word was called on. In a function its own names (locals) count first, and the global
    names only when none of its own is a name of the object. Names that start with _ are left out (the
    last results in IPython are called _, __, _1 ...).

Anything else (the result used in a chain, passed on, stored in a list, two other names of the same object, the
code not readable) prints nothing. Words for which "make_copy().word()" is no help never give the note (_NOT_FOR):
undo() takes back a step of this very table, and its result is that table by design.
"""

from __future__ import annotations

import bisect
import dis
import functools
import sys

from ._errors import _NOTED, _in_package

_STORES = ("STORE_NAME", "STORE_FAST", "STORE_GLOBAL", "STORE_DEREF", "STORE_FAST_LOAD_FAST", "STORE_FAST_STORE_FAST")
_KEY = "same object under a second name"
_NOT_FOR = frozenset({"undo"})  # words whose result is meant to be the same table: no note
_LOADS = ("LOAD_ATTR", "LOAD_METHOD")  # how a method is put on the stack (LOAD_METHOD up to Python 3.11)
_SKIPPED = ("PRECALL", "KW_NAMES", "CACHE", "EXTENDED_ARG", "NOP")  # no value of their own before a call
_JUMPS = frozenset(dis.hasjrel) | frozenset(dis.hasjabs)
# the words that make the note on each kind of object: (the same ..., changes ... itself, a separate ...)
_WORDS = {"table": ("the same table", "simplydata changes the table itself", "For a separate table")}


@functools.lru_cache(maxsize=256)
def _instructions(code) -> tuple:
    """(offsets, instructions) of one code object, without the cache entries that follow some instructions."""
    found = list(dis.get_instructions(code))
    return [i.offset for i in found], found


def _calls_the_word(found, place: int, word: str) -> bool:
    """True when the call at found[place] calls an attribute named word (table.word(...)).

    The values the call takes (its arguments, and for CALL_KW / CALL_FUNCTION_KW the tuple of names) are counted
    back with dis.stack_effect; the instruction before them put the called thing on the stack. Anything that cannot
    be counted for sure (a jump inside the arguments, *args) gives False, so no note."""
    call = found[place]
    if call.opname == "CALL_FUNCTION_EX" or call.arg is None:
        return False
    wanted = call.arg + (1 if call.opname in ("CALL_KW", "CALL_FUNCTION_KW") else 0)
    pushed, i = 0, place - 1
    while i >= 0 and pushed < wanted:
        step = found[i]
        if step.opcode in _JUMPS or getattr(step, "is_jump_target", False):
            return False
        if step.opname not in _SKIPPED or (step.opname == "PRECALL" and i != place - 1):
            try:
                if step.opcode >= dis.HAVE_ARGUMENT:
                    pushed += dis.stack_effect(step.opcode, step.arg, jump=False)
                else:
                    pushed += dis.stack_effect(step.opcode, jump=False)
            except ValueError:
                return False
        i -= 1
    while i >= 0 and found[i].opname in _SKIPPED:
        i -= 1
    return (pushed == wanted and i >= 0 and found[i].opname in _LOADS and found[i].argval == word
            and not getattr(found[i], "is_jump_target", False))


def _stored_under(frame, word: str | None = None) -> str | None:
    """The name the running call's result is stored under at once, or None.

    While a call runs, f_lasti is the call instruction or one of the cache entries after it (Python 3.12 gives the
    last one), so the running instruction is the last one that starts at or before f_lasti. With word, the running
    call must be a call of that word itself (not of a function that calls it, such as map or sorted)."""
    offsets, found = _instructions(frame.f_code)
    place = bisect.bisect_right(offsets, frame.f_lasti) - 1
    if place < 0 or place + 1 >= len(found) or not found[place].opname.startswith("CALL"):
        return None
    if word is not None and not _calls_the_word(found, place, word):
        return None
    after = found[place + 1]
    if after.opname not in _STORES:
        return None
    name = after.argval
    if isinstance(name, tuple):  # STORE_FAST_LOAD_FAST (Python 3.13): (stored, loaded)
        name = name[0]
    return name if isinstance(name, str) else None


def _names_in(obj, space) -> list:
    return [name for name, value in list(space.items())
            if value is obj and isinstance(name, str) and not name.startswith("_")]


def _names_of(obj, frame) -> tuple:
    """(the names of obj among the frame's own names, among its global names); one list for a script or cell."""
    own = _names_in(obj, frame.f_locals)
    return own, ([] if frame.f_globals is frame.f_locals else _names_in(obj, frame.f_globals))


def _your_frame():
    frame = sys._getframe(2)
    while frame is not None and _in_package(frame.f_code.co_filename):
        frame = frame.f_back
    return frame


def same_object_note(obj, word: str) -> None:
    """Print the note (once per session) when the changed object was just stored under a second name."""
    if _KEY in _NOTED or word in _NOT_FOR:
        return
    kind = getattr(type(obj), "_same_object_kind", None)
    if kind not in _WORDS:
        return
    try:
        frame = _your_frame()
        if frame is None:
            return
        target = _stored_under(frame, word)
        if target is None:
            return
        own, outer = _names_of(obj, frame)
        del frame
    except Exception:  # noqa: BLE001 - a note never stops a word
        return
    if target in own or target in outer:
        return
    others = own or outer  # in a function the name the word was called on is its own (a local) when it has one
    if len(others) != 1:
        return
    receiver = others[0]
    same, changes, separate = _WORDS[kind]
    _NOTED.add(_KEY)
    print(f"Note: {target} and {receiver} are now {same}: {changes}. {separate}, as in pandas: "
          f"{target} = {receiver}.make_copy().{word}(...)")
