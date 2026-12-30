"""What the words say about their own answers: a doubt is said in the first sentence, and an ordinary answer gets none.
The numbers are the parent's in every case."""

from __future__ import annotations

import math

import numpy as np
import pytest

import simplydata as sdata


def said_by(capsys, call):
    capsys.readouterr()
    found = call()
    return found, capsys.readouterr().out


def refused(call) -> str:
    with pytest.raises(sdata.SimplydataError) as error:
        call()
    return " ".join(str(error.value).split())


# ---- areas: a narrow peak that was not seen
@pytest.mark.parametrize("formula, low, high, place", [
    ("exp(-10000*(x - 50)**2)", 0, 1000, "50"),
    ("exp(-30*(x - 600/7)**2)", 0, 1000, "85.7"),
    ("2 + exp(-10000*(x - 50)**2)", 0, 1000, "50"),
    ("heaviside(x - 50) - heaviside(x - 50.02)", 0, 1000, "50"),
])
def test_an_area_that_missed_a_narrow_peak_says_so_first(capsys, formula, low, high, place):
    from scipy import integrate

    from simplydata._maths_formula import read_formula

    read = read_formula(formula)
    found, out = said_by(capsys, lambda: sdata.find_area_under(formula, between=[low, high]))
    assert found == integrate.quad(lambda x: float(read({"x": x})), low, high)[0]  # the number stays the parent's
    first = out.splitlines()[0]
    assert "a narrow part of the curve was missed: at x = " + place in first
    assert "error below" not in out and "narrower between=" in first and "exactly=True" in first


def test_an_area_that_saw_one_value_only_says_what_it_does_not_know(capsys):
    found, out = said_by(capsys, lambda: sdata.find_area_under("exp(-10000000*(x - 100/7)**2)", between=[0, 1000]))
    assert found == 0
    first = out.splitlines()[0]
    assert "if the curve has no narrow peak: the formula gave 0 at every one of the 21 places" in first
    assert "error below" not in out


ORDINARY_AREAS = [
    ("x**2", 0, 3), ("x", -1, 1), ("0*x + 3", 0, 5), ("sin(x)", 0, math.pi), ("sin(x)", 0, 2 * math.pi),
    ("cos(x)**2 + sin(x)**2", 0, 5), ("exp(-x**2)", 0, "infinity"), ("exp(-x**2)", "-infinity", "infinity"),
    ("exp(x)", "-infinity", 0), ("1/x", 1, 10), ("1/x**2", 1, "infinity"), ("log(x)", 0, 1), ("1/sqrt(x)", 0, 1),
    ("sqrt(x)", 0, 4), ("abs(x)", -1, 2), ("exp(-1000*x)", 0, 1), ("x**20", 0, 1), ("exp(10*x)", 0, 1),
    ("1/(1 + x**2)", "-infinity", "infinity"), ("x*exp(-x)", 0, "infinity"), ("tan(x)", 0, 1),
    ("exp(-(x - 5)**2/2)", 0, 10), ("heaviside(x)", 1, 2), ("floor(x)", 0, 1), ("sign(x)", 0, 5),
    ("heaviside(x - 2)", 0, 5), ("x**3 - 3*x", -2, 2), ("1/(x**2 + 0.01)", -1, 1), ("sqrt(1 - x**2)", -1, 1),
    ("x**0.1", 0, 1), ("sinh(x)", -1, 1), ("log(x)**2", 0, 1), ("exp(-x)*cos(5*x)", 0, "infinity"),
    ("abs(x - 0.3)**(-0.2)", 0.3, 1), ("sin(10*x)", 0, 3), ("5000 + x", 0, 1),
    ("exp(-(x - 53)**2)", 0, 1000),
]


@pytest.mark.parametrize("formula, low, high", ORDINARY_AREAS)
def test_an_ordinary_area_gets_no_warning(capsys, formula, low, high):
    out = said_by(capsys, lambda: sdata.find_area_under(formula, between=[low, high]))[1]
    assert "(error below" in out.splitlines()[0]
    assert "missed" not in out and "not sure" not in out and "Note" not in out


@pytest.mark.parametrize("formula, low, high, by", [
    ("sin(x)", 0, 2 * math.pi, "tanh-sinh"), ("x", -1, 1, "cubature"), ("abs(x)", -1, 2, "tanh-sinh"),
    ("log(x)", 0, 1, "gauss"), ("x**20", 0, 1, "gauss"), ("1/sqrt(x)", 0, 1, "tanh-sinh"),
    ("exp(-x**2)", 0, 5, "quasi monte carlo"), ("x**3 - 3*x", -2, 2, "romberg on even steps"),
])
def test_an_ordinary_area_by_another_method_gets_no_doubt(capsys, formula, low, high, by):
    first = said_by(capsys, lambda: sdata.find_area_under(formula, between=[low, high],
                                                          test_method=by))[1].splitlines()[0]
    assert "missed" not in first and "not sure" not in first and first.endswith(").")


# ---- areas and volumes: SciPy's own doubt
@pytest.mark.parametrize("formula, low, high, words", [
    ("1/(x - 0.3)**2", 0, 1, "it may be infinite, or not settle on a number at all."),
    ("1/x", -1, 2, "it may be infinite, or not settle on a number at all."),
    ("1/x", 1, "infinity", "it ran out of steps before the error was small (its estimate of the error: 8.2)."),
])
def test_a_doubt_of_scipy_stands_in_the_first_sentence(capsys, formula, low, high, words):
    out = said_by(capsys, lambda: sdata.find_area_under(formula, between=[low, high]))[1]
    assert f"but SciPy is not sure of this number: {words}" in out.splitlines()[0]
    assert "error below" not in out
    assert "Note from SciPy: " in out


def test_equal_notes_of_a_volume_are_said_once_with_their_count(capsys):
    out = said_by(capsys, lambda: sdata.find_volume_under("1/y + x",
                                                          between={"x": [0, 1], "y": [0, 1]}))[1]
    notes = [line for line in out.splitlines() if line.startswith("Note from SciPy")]
    assert len(notes) == 1 and "Note from SciPy (given 21 times): " in out


def test_an_ordinary_volume_keeps_its_sentence(capsys):
    out = said_by(capsys, lambda: sdata.find_volume_under("x * y", between={"x": [0, 1], "y": [0, 2]}))[1]
    assert "y from 0 to 2: 1 (error below" in out and "Note" not in out
