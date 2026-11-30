"""with sdata.hide_answer_lines(): the answer lines of simplydata's words are hidden inside the block.

Approved by Manish 2026-11-30 (syntax register, "Quiet block word"). It works only as a with-block: a block always
ends, so a notebook never stays quiet by mistake. The filter itself is in _errors.py (answer_lines_hidden), shared
with table.run_on_each_group, so the same rule holds everywhere: notes ("Note: ..."), errors, warnings, your own
print(), show_ words and sdata.help still show; charts are still drawn; every word gives back the same value.
"""

from __future__ import annotations

from . import _errors
from ._errors import friendly


class HiddenAnswerLines:
    """What sdata.hide_answer_lines() gives back: write it as with sdata.hide_answer_lines(): and the words inside."""

    def __init__(self):
        self._open: list = []

    def __enter__(self):
        _errors._QUIET.not_as_block = False  # used as a block, so the next word says nothing about it
        self._open.append(_errors._open_hiding())
        return None

    def __exit__(self, kind, error, trace):
        _errors._close_hiding(self._open.pop())
        return False  # an error inside the block is shown, never swallowed

    def __repr__(self):
        return ("sdata.hide_answer_lines() works as a block:\n  with sdata.hide_answer_lines():\n"
                '      counts = table.count_rows(for_each_group_in="class")')


@friendly
def hide_answer_lines() -> HiddenAnswerLines:
    """Hide the answer lines inside a block, in a loop for example. with sdata.hide_answer_lines():

      table = sdata.get_example("marks")
      with sdata.hide_answer_lines():
          for name in table.get_column_names():
              counts = table.count_rows(for_each_group_in=name)
    Inside the block simplydata's words do not print their answer sentences, "Method:" lines or result tables.
    Every word still gives back the same value. Notes (the lines that start with "Note:"), errors, warnings, your
    own print(), the show_ words and sdata.help still show, and charts are still drawn. The sentences come back when
    the block ends, also when an error stops it. It works only as a block: without with, nothing is hidden, and
    the next word says so. Kept for later, h = sdata.hide_answer_lines(), a word called before with h: says so too.
    Only the thread that opened the block is quiet: threads started inside it print as usual.
    As Python contextlib.redirect_stdout and R suppressMessages(), except that the notes still show.
    """
    _errors._QUIET.not_as_block = True  # cleared by with; otherwise the next word says it works as a block
    return HiddenAnswerLines()
