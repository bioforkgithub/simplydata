"""The chapter "The maths functions: a complete list" of the manual (docs/make_manual.py): every function of the name
table is in it, under its group, with its own sentence; and each name works, or does not, where the chapter says."""

import contextlib
import importlib.util
import io
import re
import warnings
from pathlib import Path

import numpy as np
import pytest

import simplydata as sdata
from simplydata import _formula_names, learn
from simplydata._maths_formula import read_formula
from simplydata._maths_functions import FORMULA_NAMES, GROUP_ORDER, NAMES, TABLE, normal, work_out

ROOT = Path(__file__).resolve().parents[1]
_SPEC = importlib.util.spec_from_file_location("make_manual", ROOT / "docs" / "make_manual.py")
manual = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(manual)
CHAPTER = manual._maths_functions_list()


def _groups() -> dict:
    """group -> its entries in the chapter, as LaTeX lines."""
    found = {}
    for number, group in enumerate(GROUP_ORDER, start=1):
        text = CHAPTER.split(f"{{maths:{number}}}", 1)[1].split(r"\unsection", 1)[0]
        found[group] = [line for line in text.splitlines() if line.startswith(r"\mathsfunction{")]
    return found


GROUPS = _groups()


def test_the_groups_hold_every_function_once():
    assert {group: len(lines) for group, lines in GROUPS.items()} == {
        group: sum(e.group == group for e in TABLE) for group in GROUP_ORDER}
    assert sum(len(lines) for lines in GROUPS.values()) == len(TABLE)
    assert f"simplydata knows {len(TABLE)} maths functions by name" in CHAPTER


@pytest.mark.parametrize("entry", TABLE, ids=lambda e: e.plain)
def test_every_function_is_in_the_list(entry):
    """Its name as typed, its options, its sentence, and every name that finds it."""
    title = r"\mathsfunction{" + manual.esc(f'"{entry.plain}"')
    lines = [line for line in GROUPS[entry.group] if line.startswith((title + "}", title + r"\normalfont"))]
    assert len(lines) == 1, entry.plain
    line = lines[0]
    for option in entry.options:
        assert manual.esc(f"{option}=") in line
    assert manual.rich(entry.about.rstrip(".")) in line
    listed = {normal(re.sub(r"\(.*", "", code)) for code in re.findall(
        r"\\code\{((?:[^{}]|\{[^{}]*\})*)\}", line.replace(r"\allowbreak{}", "").replace(r"\_", "_"))}
    listed.add(normal(entry.plain))
    names = {name for name, plain in NAMES.items() if plain == entry.plain}
    names |= {normal(name) for name, spec in FORMULA_NAMES.items() if spec.entry.plain == entry.plain}
    if not entry.formula:  # its underscore form is no formula name, and take_function reads it as the plain name
        names.discard(normal(entry.formula_name))
    assert names <= listed, names - listed


def test_every_exact_name_and_constant_is_in_the_list():
    text = CHAPTER.split("{maths:exact}", 1)[1]
    for entry in _formula_names.NAMES:
        assert f"\\mathsfunction{{{manual.esc(entry.name)}}}{{{manual.rich(entry.about)}.}}" in text, entry.name
    for name in _formula_names.CONSTANTS:
        assert f"\\mathsfunction{{{name}}}" in text


# ---------------------------------------------------------------- the places
def _quiet(function):
    with contextlib.redirect_stdout(io.StringIO()), warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return function()


def _in_a_column(call, values):
    table = sdata.table({"x": list(values)})
    table.add_column("answer", call)
    return np.array(table.as_pandas()["answer"], dtype=float)


def _in_a_curve(call, values):
    return np.asarray(read_formula(call)({"x": np.asarray(values, dtype=float)}, {}), dtype=float)


def _in_exact_maths(call, values):
    formula = sdata.formula(call)
    return np.array([float(formula.find_value_at(x=v)) for v in values])


PLACES = {"T": _in_a_column, "C": _in_a_curve, "E": _in_exact_maths}
# The names of the table that formula text had before it (tests/test_maths_family.py checks the other names)
OLDER = [(entry, name) for entry in TABLE if not entry.formula for name, _, _ in manual.maths_formula_names(entry)]


def _call(entry, name):
    return f"{name}({', '.join('x' if i == 'x' else repr(entry.sample.get(i, 1)) for i in entry.inputs)})"


@pytest.mark.parametrize("place", PLACES)
@pytest.mark.parametrize("entry, name", OLDER, ids=lambda v: v if isinstance(v, str) else v.plain)
def test_a_name_works_only_where_the_list_says(entry, name, place):
    """Where the list says a name works, it gives the function's own values; anywhere else it stops."""
    if place == "E":
        pytest.importorskip("sympy")
    values = (0.25, 0.5, 0.75)
    call = _call(entry, name)
    if place not in manual.maths_places(name):
        with pytest.raises(sdata.SimplydataError):
            _quiet(lambda: PLACES[place](call, values))
        return
    inputs = [np.array(values) if i == "x" else entry.sample.get(i, 1) for i in entry.inputs]
    expected = work_out(entry, inputs)
    if np.iscomplexobj(expected):  # hankel1 and hankel2: SymPy's exact value is a complex number
        formula = _quiet(lambda: sdata.formula(call))
        found = [complex(formula.as_sympy().subs("x", v).evalf()) for v in values]
        np.testing.assert_allclose(found, expected, rtol=1e-9)
        return
    np.testing.assert_allclose(_quiet(lambda: PLACES[place](call, values)), expected, rtol=1e-9)


def test_the_other_names_of_the_table_are_known_in_every_formula():
    assert {name for name in FORMULA_NAMES if manual.maths_places(name) != "TCE"} == set()


def test_every_other_name_of_the_table_works_for_curves_and_searches():
    """tests/test_maths_family.py checks them in add_column and sdata.formula."""
    for name, spec in FORMULA_NAMES.items():
        entry = spec.entry
        call = f"{name}({', '.join('x' if i == 'x' else repr(entry.sample.get(i, 1)) for i in spec.order)})"
        inputs = [np.array(entry.numbers) if i == "x" else entry.sample.get(i, 1) for i in entry.inputs]
        expected = work_out(entry, inputs)
        if np.iscomplexobj(expected):  # a formula keeps to real numbers
            expected = np.where(np.abs(expected.imag) <= 1e-15 * np.maximum(1.0, np.abs(expected.real)),
                                expected.real, np.nan)
        np.testing.assert_allclose(_in_a_curve(call, entry.numbers), expected, rtol=1e-12, err_msg=call)


BASIC = {"sqrt(x)": np.sqrt, "abs(x)": np.abs, "exp(x)": np.exp, "log(x)": np.log, "log(x, 10)": np.log10,
         "log10(x)": np.log10, "sin(x)": np.sin, "cos(x)": np.cos, "tan(x)": np.tan,
         "round(x, 2)": lambda v: np.round(v, 2), "floor(x)": np.floor, "ceil(x)": np.ceil}


def test_the_basic_functions_are_listed_with_words_that_exist():
    assert [call for call, _, _ in manual.FORMULA_BASICS] == list(BASIC)
    for call, about, word in manual.FORMULA_BASICS:
        assert manual.code(call) + " & " + manual.rich(about) in CHAPTER
        assert learn._lookup("nums." + word) == "nums." + word


@pytest.mark.parametrize("place", PLACES)
@pytest.mark.parametrize("call", BASIC)
def test_a_basic_function_works_only_where_the_list_says(call, place):
    if place == "E":
        pytest.importorskip("sympy")
    values = (0.3, 1.234, 2.7)
    if place in manual.maths_places(call.partition("(")[0]):
        np.testing.assert_allclose(_quiet(lambda: PLACES[place](call, values)), BASIC[call](np.array(values)), rtol=1e-9)
    else:
        with pytest.raises(sdata.SimplydataError):
            _quiet(lambda: PLACES[place](call, values))


def test_conditions_do_not_take_the_names():
    """The chapter says: add a column first."""
    table = _quiet(lambda: sdata.table({"angle": [0, 30, 60], "kind": ["a", "a", "b"]}))
    for step in (lambda: table.keep_rows_where("sine_of_degrees(angle) > 0.4"),
                 lambda: table.remove_rows_where("sine_of_degrees(angle) > 0.4"),
                 lambda: table.keep_groups_where("sine_of_degrees(average(angle)) > 0.4", for_each_group_in="kind")):
        with pytest.raises(sdata.SimplydataError, match="Add it as a column first"):
            _quiet(step)


def test_the_example_of_the_chapter_runs(tmp_path, monkeypatch):
    pytest.importorskip("sympy")
    monkeypatch.chdir(tmp_path)
    _quiet(lambda: exec(compile(manual.MATHS_EXAMPLE, "<maths example>", "exec"), {"__name__": "__main__"}))
    assert (tmp_path / "four_places.png").stat().st_size > 0
    assert ("maths_example1", manual.MATHS_EXAMPLE) in manual.jobs()


# ---------------------------------------------------------------- the ways to it
def test_the_manual_and_the_help_point_to_the_list(capsys):
    tex = manual.make()
    assert CHAPTER in tex
    assert tex.index(r"\part{Dictionary of words}") < tex.index(CHAPTER) < tex.index(r"\part{Data science ideas}")
    for key in manual.MATHS_WORDS:
        entry = manual._word_entry(key, learn._aliases())
        assert r"\hyperref[" + manual.MATHS_LABEL + "]" in entry, key
    assert manual.MATHS_LABEL in manual._index(learn._aliases())
    for word in ("sdata.formula", "numbers.take_function"):
        sdata.help(word)
        assert manual.MATHS_TITLE in " ".join(capsys.readouterr().out.split()), word


def test_the_notes_name_the_exact_maths_lesson():
    number = learn.lesson_number(learn.EXACT_MATHS_LESSON)
    for key in ("sdata.solve", "sdata.formula"):
        assert re.findall(r"show_lesson\((\d+)\)", learn.EXTRA_NOTES[key]) == [str(number)]
