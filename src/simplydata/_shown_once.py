"""The show_ words give back what they show (owner's decision D8, 2026-11-30), as pandas head(), tail() and describe()
give back a table: table.show_first_rows(5).sort_by("marks") sorts those 5 rows.

A word that has just shown its result must not have it shown a second time when that result is the last line of a
Jupyter or IPython cell (the cell's own display), or the line typed at the Python prompt (>>>, which prints the result
of a line). So the result remembers where it was shown: its _ipython_display_ shows nothing in that same cell, and
its repr is one short line when the prompt echoes that very line (the running instruction is the prompt's print of
the result, in the same frame). Anywhere else (a later cell, display(result), print(result)) it is shown as any
table or number list is. IPython is looked up, never imported: in a plain script there is no echo at all.
"""

from __future__ import annotations

import base64
import dis
import sys

from ._errors import _in_package


def _shell():
    ipython = sys.modules.get("IPython")
    get = getattr(ipython, "get_ipython", None) if ipython is not None else None
    try:
        return get() if get is not None else None
    except Exception:  # noqa: BLE001 - no shell: nothing to remember
        return None


def _your_frame():
    frame = sys._getframe(2)
    while frame is not None and _in_package(frame.f_code.co_filename):
        frame = frame.f_back
    return frame


def mark_shown(result):
    """Remember that result was just shown (in this cell, or on this prompt line), and give it back."""
    shell = _shell()
    if shell is not None:
        object.__setattr__(result, "_shown_in_cell", getattr(shell, "execution_count", None))
    frame = _your_frame()
    if frame is not None:
        object.__setattr__(result, "_shown_on_line", _line_of(frame))
        object.__setattr__(result, "_shown_at", _place_of(frame))
    return result


def _line_of(frame):
    """The line typed at the prompt that runs in frame: its frame and a number of its own. The frame's id alone is not
    enough: a later line may get the same place in memory (found on a Mac, 2026-12-31)."""
    from .table._same_line import _code_number

    return id(frame), _code_number(frame.f_code)


def _place_of(frame):
    """(which statement of your code, the instruction) of the call running in frame, or None."""
    from .table._same_line import _place

    try:
        return _place(frame)
    except Exception:  # noqa: BLE001 - not known: the result is shown as usual
        return None


def repeat_of_shown(obj, whole: bool) -> bool:
    """True when a show word would show again, whole, what a show_ word showed earlier in the same line of your code:
    table.show_first_rows(5).show() (chain sweep 2026-12-01, cause F06). The word then says "(shown above)" instead.
    A later line, or the same line run again in a loop, shows it as usual."""
    shown = obj.__dict__.get("_shown_at")
    if not whole or shown is None:
        return False
    frame = _your_frame()
    now = _place_of(frame) if frame is not None else None
    del frame
    return now is not None and now[0] == shown[0] and now[1] > shown[1]


SHOWN_ABOVE = "(shown above)"


def _printing_the_result(frame) -> bool:
    """True when the running instruction of frame prints the value of an expression (the prompt's echo)."""
    for found in dis.get_instructions(frame.f_code):
        if found.offset == frame.f_lasti:
            return found.opname == "PRINT_EXPR" or (found.opname == "CALL_INTRINSIC_1" and found.arg == 1)
    return False


def echo_of_shown(obj) -> str | None:
    """The one short line the Python prompt prints right after a show_ word showed obj, or None (the full repr)."""
    shown = obj.__dict__.get("_shown_on_line")
    if shown is None:
        return None
    try:
        frame = _your_frame()
        echo = frame is not None and _line_of(frame) == shown and _printing_the_result(frame)
        del frame
    except Exception:  # noqa: BLE001 - the full view then
        return None
    if not echo:
        return None
    object.__setattr__(obj, "_shown_on_line", None)
    return "(shown above)"


def display_unless_just_shown(obj) -> None:
    """IPython's display of obj: nothing when a show_ word showed it in this very cell, else its usual view."""
    shell = _shell()
    shown_in = obj.__dict__.get("_shown_in_cell")
    if shell is not None and shown_in is not None and shown_in == getattr(shell, "execution_count", object()):
        return
    from IPython.display import display

    data = {"text/plain": repr(obj)}
    html = getattr(type(obj), "_repr_html_", None)
    if html is not None:
        found = html(obj)
        if found is not None:
            data["text/html"] = found
    png = getattr(type(obj), "_repr_png_", None)  # a chart: its picture, as text for the notebook's file (base64)
    if png is not None:
        data["image/png"] = base64.b64encode(png(obj)).decode("ascii")
    display(data, raw=True)
