"""Small faults in simplydata's own messages and tables: what is said and shown, never what is worked out."""

from __future__ import annotations

import pytest

import simplydata as sdata


def said_by(capsys, call) -> str:
    capsys.readouterr()
    call()
    return capsys.readouterr().out


# ---- a rewriting that takes a gap away
@pytest.mark.parametrize("rewrite", ["make_simpler", "turn_into_product", "turn_into_partial_fractions"])
def test_a_rewriting_that_takes_a_gap_away_says_so(capsys, rewrite):
    formula = sdata.formula("(x**2 + x - 12)/(x - 3)")
    out = said_by(capsys, getattr(formula, rewrite))
    assert str(formula) == "x + 4"  # the answer stays SymPy's
    assert "Note: (x**2 + x - 12)/(x - 3) has no value at x = 3, but x + 4 has one there." in out


def test_a_gap_that_depends_on_another_letter_is_named(capsys):
    out = said_by(capsys, sdata.formula("(x**2 - y**2)/(x - y)").make_simpler)
    assert "has no value at x = y, but x + y has one there." in out


@pytest.mark.parametrize("text", ["(x**2 - 1)/(x - 2)", "sin(x)**2 + cos(x)**2", "2*x + 3*x", "1/x + 1/(x + 1)",
                                  "(x**2 - 1)/(x**2 + 1)", "log(x) + 1"])
def test_a_rewriting_that_keeps_its_gaps_says_nothing(capsys, text):
    assert "has no value at" not in said_by(capsys, sdata.formula(text).make_simpler)
    assert "has no value at" not in said_by(capsys, sdata.formula(text).turn_into_product)
