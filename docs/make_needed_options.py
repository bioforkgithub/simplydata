"""Finds the options a word stops without, by calling each word without each option, and writes them to
src/simplydata/_needed_options.py, which sdata.help(), the manual and the dictionary read for "needed".

    python docs/make_needed_options.py

A word is called as in its example in sdata.help (simplydata.learn.HELP_EXAMPLES). An option is needed when the word
stops without it there and no example of the word leaves it out: not its help example, not its docstring and not its
grey boxes in the manual. When one of several options is enough, such as is_above= or is_below=, they are a group: the
word stops without all of them and does its work with each. tests/test_needed_options.py does the same and compares."""

from __future__ import annotations

import ast
import contextlib
import copy
import inspect
import io
import os
import re
import sys
import tempfile
import textwrap
import warnings
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from simplydata import SimplydataError, learn  # noqa: E402
from simplydata._r import RMissing  # noqa: E402
from simplydata._underneath import UNDERNEATH  # noqa: E402

TARGET = ROOT / "src" / "simplydata" / "_needed_options.py"


def _can_be_needed(key: str) -> list[str]:
    """The options printed without a value: their default is None or "not given"."""
    return [p.name for p in inspect.signature(learn._function(key)).parameters.values()
            if p.default is None or type(p.default).__name__ == "_NotGiven"]


def _is_the_word(node, word: str) -> bool:
    return isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == word


def _given(key: str, call: ast.Call) -> dict | None:
    """{option: its value} of a call as written, None when it cannot be read (...)."""
    if any(isinstance(n, ast.Constant) and n.value is Ellipsis for n in ast.walk(call)):
        return None
    sig = inspect.signature(learn._function(key))
    first = [None] if "self" in sig.parameters else []
    try:
        bound = sig.bind_partial(*first, *call.args, **{k.arg: k.value for k in call.keywords if k.arg})
    except TypeError:
        return None
    return {name: value for name, value in bound.arguments.items() if name != "self"}


def _calls_in_words(key: str, text: str):
    """The calls of a word written inside a text (its docstring)."""
    word = learn._word(key)
    for m in re.finditer(rf"\.{re.escape(word)}\(", text):
        depth = 0
        for i in range(m.end() - 1, len(text)):
            depth += {"(": 1, ")": -1}.get(text[i], 0)
            if depth == 0:
                with contextlib.suppress(SyntaxError):
                    yield ast.parse("x" + re.sub(r"\s*\n\s*", " ", text[m.start():i + 1]), mode="eval").body
                break


def _all_ways(key: str) -> tuple[list[dict], list[dict]]:
    """The options given in each example of a word that gives any: in whole programs, and in the calls inside the
    sentences of its text, which often show one option only."""
    word = learn._word(key)
    programs = [learn.HELP_EXAMPLES[key]] + [textwrap.dedent(e.ours) for e in UNDERNEATH.values() if e.word == key and e.ours]
    calls = [n for source in programs for n in ast.walk(ast.parse(source)) if _is_the_word(n, word)]
    in_words = _calls_in_words(key, inspect.getdoc(learn._function(key)) or "")
    return tuple([way for way in (_given(key, call) for call in found) if way] for found in (calls, in_words))


def _conditions() -> set[str]:
    """The names of the conditions, read from the code of the table and number words: is_above, contains, ..."""
    from simplydata.numbers.picking import CONDITIONS as OF_NUMBERS
    from simplydata.table.rows import CONDITIONS as OF_TABLES
    from simplydata.table.rows import _is

    return {_is(c) for c in (*OF_TABLES, *OF_NUMBERS)}


class _Probe:
    """Calls a word as in the first line of its help example that uses it, with options left out or put in."""

    def __init__(self, key: str):
        self.key, self.word = key, learn._word(key)
        program = ast.parse(learn.HELP_EXAMPLES[key]).body
        at, self.line = next((i, line) for i, line in enumerate(program)
                             if any(_is_the_word(n, self.word) for n in ast.walk(line)))
        self.after = compile(ast.Module(program[at + 1:], []), "<after>", "exec")
        self.before = compile(ast.Module(program[:at], []), "<before>", "exec")
        options = inspect.signature(learn._function(key)).parameters
        self.given = {name: v for name, v in (_given(key, self._call(self.line)) or {}).items()  # (0, None): one option
                      if not (isinstance(v, ast.Constant) and v.value is None and options[name].default is None)}
        self.space = None

    def _call(self, tree):
        return next(n for n in ast.walk(tree) if _is_the_word(n, self.word))

    def stops(self, without=(), other=None, value=None, to_the_end=False) -> str | None:
        """What the word says when it stops, None when it works. to_the_end: the lines after it must run too, because a
        chart reads some options only when it is drawn."""
        tree = copy.deepcopy(self.line)
        call = self._call(tree)
        keep = {name: v for name, v in _given(self.key, call).items() if name not in without and name != other}
        names = list(inspect.signature(learn._function(self.key)).parameters)
        by_name = {k.arg for k in call.keywords} | set(names[min((names.index(w) for w in without), default=len(names)):])
        call.args = [a for name, v in keep.items() if name not in by_name for a in (v if isinstance(v, tuple) else [v])]
        call.keywords = [ast.keyword(arg=name, value=v) for name, v in keep.items()
                         if name in by_name and isinstance(v, ast.AST)]
        if other:
            call.keywords.append(ast.keyword(arg=other, value=value))
        if self.space is None:
            self.space = {"__name__": "__main__"}
            exec(self.before, self.space)
        try:
            exec(compile(ast.fix_missing_locations(ast.Module([tree], [])), "<probe>", "exec"), self.space)
            if to_the_end:
                exec(self.after, self.space)
        except RMissing:
            raise
        except SimplydataError as stop:
            self.space = None if to_the_end else self.space
            return str(stop)
        self.space = None  # the word worked and may have changed the table: start again the next time
        return None

    def does_instead(self, other: str, without: tuple, in_words: list[dict]) -> bool:
        """Whether the word works with another option for the ones left out, given the same value, a list of it or a
        value from an example in the text of the word."""
        value = self.given[next(o for o in without if o in self.given)]
        for v in (value, ast.List([value], ast.Load()), *(way[other] for way in in_words if other in way)):
            try:
                if self.stops(without, other, v, to_the_end=True) is None:
                    return True
            except RMissing:
                raise
            except Exception:  # noqa: BLE001 - a value of the wrong kind for this option
                self.space = None
        return False

    def is_read_as_condition(self, other: str, without: tuple, advice: str) -> bool:
        """Whether the word takes this condition: it works, or stops for another reason than that none is given, such
        as a condition on text that got a number."""
        value = self.given[next(o for o in without if o in self.given)]
        for v in (value, ast.List([value], ast.Load())):
            try:
                if self.stops(without, other, v) != advice:
                    return True
            except RMissing:
                raise
            except Exception:  # noqa: BLE001 - a value of the wrong kind for this option
                self.space = None
        return False


def find_needed(key: str) -> tuple[tuple[str, ...], tuple[tuple[str, ...], ...]]:
    """(the options a word stops without whatever else is given, the groups of which one is enough), found by calling
    it. Runs in the current folder."""
    maybe = _can_be_needed(key)
    if not maybe:
        return (), ()
    programs, in_words = _all_ways(key)
    needed, groups = [], []
    with warnings.catch_warnings(), contextlib.redirect_stdout(io.StringIO()):
        warnings.simplefilter("ignore")
        probe = _Probe(key)
        conditions = tuple(name for name in maybe if name in _conditions())
        if any(name in probe.given for name in conditions):
            advice = probe.stops(without=conditions)
            if advice is not None:
                group = {name for name in conditions if probe.is_read_as_condition(name, conditions, advice)}
                for way in in_words:  # an example in its text gives another option alone
                    more = set(way) - set(probe.given)
                    if len(more) == 1 and not set(way) & set(conditions):
                        group |= more & set(maybe)
                groups.append(group)
        for option in maybe:
            if option in conditions or option not in probe.given:
                continue
            advice = probe.stops(without=(option,))
            if advice is None:
                continue
            others = [o for o in maybe if o not in probe.given]
            alone = [set(way) - set(probe.given) for way in in_words if option not in way]
            instead = {o for o in others if probe.does_instead(o, (option,), in_words)
                       or re.search(rf"\b{o}=", advice) and {o} in alone}
            if instead & set(conditions):  # one condition does: so does each other one the word takes
                instead |= {o for o in others if o in conditions and probe.is_read_as_condition(o, (option,), advice)}
            if instead:
                group = {option} | instead
                # an example that gives none of them shows one more way: then none is said to be needed
                if group & set(conditions) or all(group & set(way) for way in programs + in_words):
                    groups.append(group)
            elif all(option in way for way in programs + in_words):
                needed.append(option)
    needed += [option for group in groups if len(group) == 1 for option in group]
    in_order = [tuple(name for name in maybe if name in group) for group in groups if len(group) > 1]
    return tuple(name for name in maybe if name in needed), tuple(dict.fromkeys(in_order))


def text(found: dict) -> str:
    def block(name, which):
        lines = [textwrap.fill(f"    {key!r}: {value[which]!r},".replace("'", '"'), 118, subsequent_indent=" " * 8)
                 for key, value in found.items() if value[which]]
        return f"{name} = {{\n" + "\n".join(lines) + "\n}\n"

    return ('"""The options each word stops without. Made by docs/make_needed_options.py, which calls every word without '
            'each option;\ndo not change it by hand."""\n\n' + block("NEEDED", 0)
            + "\n# groups of options of which one is enough\n" + block("ONE_OF", 1))


def main() -> None:
    import matplotlib

    matplotlib.use("Agg")
    from matplotlib import pyplot

    found, here = {}, os.getcwd()
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        os.chdir(folder)
        try:
            for key in learn._all_keys():
                if learn._function(key) is not None:
                    found[key] = find_needed(key)
                    pyplot.close("all")
        finally:
            os.chdir(here)
    TARGET.write_text(text(found), encoding="utf-8", newline="\n")
    print(f"{TARGET.name}: {sum(len(n) for n, _ in found.values())} needed options, "
          f"{sum(len(g) for _, g in found.values())} groups of which one is enough")


if __name__ == "__main__":
    main()
