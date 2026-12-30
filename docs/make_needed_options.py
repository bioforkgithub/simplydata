"""Finds the options a word stops without, by calling each word without each option, and writes them to
src/simplydata/_needed_options.py, which sdata.help(), the manual and the dictionary read for "needed".

    python docs/make_needed_options.py

A word is called as in its example in sdata.help (simplydata.learn.HELP_EXAMPLES). An option is needed when the word
stops without it there and no example of the word leaves it out: not its help example, not its docstring and not its
grey boxes in the manual. When one of several options is enough, such as is_above= or is_below=, none is marked: the
advice of the word names them, and it works with another one. tests/test_needed_options.py does the same and compares."""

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


def _all_ways(key: str) -> tuple[list[set], list[set]]:
    """The options given in each example of a word that gives any: in whole programs, and in the calls inside the
    sentences of its text, which often show one option only."""
    word = learn._word(key)
    programs = [learn.HELP_EXAMPLES[key]] + [textwrap.dedent(e.ours) for e in UNDERNEATH.values() if e.word == key and e.ours]
    calls = [n for source in programs for n in ast.walk(ast.parse(source)) if _is_the_word(n, word)]
    in_words = _calls_in_words(key, inspect.getdoc(learn._function(key)) or "")
    return tuple([set(way) for way in (_given(key, call) for call in found) if way] for found in (calls, in_words))


class _Without(ast.NodeTransformer):
    """The program with one call written without one option (the options after it by name)."""

    def __init__(self, call, key, option):
        self.call, self.key, self.option = call, key, option

    def visit_Call(self, node):
        if node is not self.call:
            return self.generic_visit(node)
        given = _given(self.key, node)
        names = list(inspect.signature(learn._function(self.key)).parameters)
        at = names.index(self.option)
        args = [a for name, value in given.items() if names.index(name) < at and name not in self._by_name(node)
                for a in (value if isinstance(value, tuple) else [value])]
        used = [name for name in given if names.index(name) < at and name not in self._by_name(node)]
        keywords = [ast.keyword(arg=name, value=value) for name, value in given.items()
                    if name not in used and name != self.option and isinstance(value, ast.AST)]
        return ast.Call(func=node.func, args=args, keywords=keywords)

    @staticmethod
    def _by_name(node):
        return {k.arg for k in node.keywords}


def _another_does(line, word, key, option, advice, before, in_words) -> bool:
    """Whether another option that the advice names does instead: is_below= for is_above= (tried), start= for between=
    (an example in the text of the word gives it alone)."""
    for other in _can_be_needed(key):
        if other == option or not re.search(rf"\b{other}=", advice):
            continue
        if any(other in way and option not in way for way in in_words):
            return True
        for in_a_list in (False, True):
            tree = copy.deepcopy(line)
            call = next(n for n in ast.walk(tree) if _is_the_word(n, word))
            given = _given(key, call)
            if other in given or option not in given:
                continue
            value = ast.List([given[option]], ast.Load()) if in_a_list else given[option]
            tree = _Without(call, key, option).visit(tree)
            call = next(n for n in ast.walk(tree) if _is_the_word(n, word))
            call.keywords.append(ast.keyword(arg=other, value=value))
            space = {"__name__": "__main__"}
            exec(before, space)
            with contextlib.suppress(Exception):
                exec(compile(ast.Module([ast.fix_missing_locations(tree)], []), "<instead>", "exec"), space)
                return True
    return False


def needed(key: str) -> tuple[str, ...]:
    """The options a word stops without, found by calling it. Runs in the current folder."""
    maybe = _can_be_needed(key)
    if not maybe:
        return ()
    ways, in_words = _all_ways(key)
    maybe = [option for option in maybe if ways and all(option in way for way in ways)]
    if not maybe:
        return ()
    program = ast.parse(learn.HELP_EXAMPLES[key])
    word = learn._word(key)
    found = []
    with warnings.catch_warnings(), contextlib.redirect_stdout(io.StringIO()):
        warnings.simplefilter("ignore")
        for at, line in enumerate(program.body):
            call = next((n for n in ast.walk(line) if _is_the_word(n, word)), None)
            if call is not None:
                break
        before = compile(ast.Module(program.body[:at], []), "<before>", "exec")
        space = None
        for option in maybe:
            if space is None:
                space = {"__name__": "__main__"}
                exec(before, space)
            tree = copy.deepcopy(line)
            same = next(n for n in ast.walk(tree) if _is_the_word(n, word))
            left_out = ast.fix_missing_locations(_Without(same, key, option).visit(tree))
            try:
                exec(compile(ast.Module([left_out], []), "<without>", "exec"), space)
            except RMissing:
                raise
            except SimplydataError as stop:
                if not _another_does(line, word, key, option, str(stop), before, in_words):
                    found.append(option)
            else:
                space = None  # the word worked and may have changed the table: start again for the next option
    return tuple(found)


def text(found: dict) -> str:
    lines = [f"    {key!r}: {options!r},".replace("'", '"') for key, options in found.items() if options]
    return ('"""The options each word stops without. Made by docs/make_needed_options.py, which calls every word without '
            'each option;\ndo not change it by hand."""\n\nNEEDED = {\n' + "\n".join(lines) + "\n}\n")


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
                    found[key] = needed(key)
                    pyplot.close("all")
        finally:
            os.chdir(here)
    TARGET.write_text(text(found), encoding="utf-8", newline="\n")
    print(f"{TARGET.name}: {sum(map(len, found.values()))} options of {sum(map(bool, found.values()))} words")


if __name__ == "__main__":
    main()
