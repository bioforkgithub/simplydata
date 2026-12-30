"""Every option of a word is named in the word's own text (docstring), so that a reader of sdata.help() and of the
manual finds what it is for. The words here are those on numbers, grids, blocks and systems, and the words of sdata
itself."""

import inspect
import re

import pytest

import simplydata as sdata

# words whose texts are being changed elsewhere at the same time (30 December 2026); take a name out once its text
# names every option
WAITING = {
    "sdata.find_where_smallest": "finding.py: changed by the corrections of the manual (check-manual)",
    "sdata.find_where_biggest": "finding.py: changed by the corrections of the manual (check-manual)",
    "sdata.solve": "finding.py: changed by the corrections of the manual (check-manual)",
    "sdata.help": "learn.py: changed by the corrections of the manual (check-manual)",
    "sdata.show_lesson": "learn.py: changed by the corrections of the manual (check-manual)",
}


def _words():
    owners = {"numbers": sdata.Numbers, "grid": sdata.NumberGrid, "block": sdata.NumberBlock,
              "system": type(sdata.system("1 / (s + 1)"))}
    for prefix, owner in owners.items():
        for name in sorted(dir(owner)):
            if not name.startswith("_") and callable(getattr(owner, name)):
                yield f"{prefix}.{name}", getattr(owner, name)
    for name in sorted(sdata.__all__):
        word = getattr(sdata, name)
        if callable(word) and not inspect.isclass(word):
            yield f"sdata.{name}", word


WORDS = dict(_words())


def _not_named(word):
    text = inspect.getdoc(word) or ""
    return [p.name for p in inspect.signature(word).parameters.values()
            if p.name != "self" and p.kind not in (p.VAR_POSITIONAL, p.VAR_KEYWORD)
            and not re.search(rf"\b{re.escape(p.name)}\s*=", text)]


def test_the_check_sees_many_words():
    assert len(WORDS) > 300


@pytest.mark.parametrize("name", [n for n in WORDS if n not in WAITING])
def test_every_option_is_named_in_the_text_of_its_word(name):
    missing = _not_named(WORDS[name])
    assert not missing, f"{name}: say in its docstring what {', '.join(m + '=' for m in missing)} is for"


@pytest.mark.parametrize("name", WAITING)
def test_a_waiting_word_still_waits(name):
    assert _not_named(WORDS[name]), f"{name} names every option now: take it out of WAITING"


def test_an_option_that_is_not_named_is_found():
    def word(self, hours, time_step=None):
        """A word. numbers.word(hours=3)"""

    assert _not_named(word) == ["time_step"]
    assert not _not_named(WORDS["numbers.change_time_step"])
