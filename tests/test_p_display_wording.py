"""Checks of PR #167 (follow-up): a p-value next to 0.05 is shown with enough digits to tell which side of 0.05 it
is on, and a large p-value of the fitted-shape test reads "there is no clear sign that ... do not follow ...", as the
other shape and steadiness tests already say it.

The p-values near 0.05 are the ones R gives: MVN::hz on iris setosa gives p = 0.04995 (web check of PR #167), and
R binom.test(59, 120, p = 0.4) gives p = 0.0499034630935699.
"""

import numpy as np
import pandas as pd
import pytest

import simplydata as sdata
from simplydata import learn
from simplydata.table.summaries import _p_shown


@pytest.mark.parametrize("p, shown", [
    (0.04995, "p = 0.04995"),  # MVN::hz, iris setosa: below 0.05, never "0.050"
    (0.05004, "p = 0.05004"),
    (0.0499034630935699, "p = 0.0499"),  # R binom.test(59, 120, p = 0.4)
    (0.04970214794310033, "p = 0.0497"),  # Scheffe, meadow North vs South (statistics book ch5 entry 9)
    (0.0499999, "p = 0.0499999"),
    (0.0500001, "p = 0.0500001"),
])
def test_a_p_value_next_to_0_05_shows_its_side_of_0_05(p, shown):
    assert _p_shown(p) == shown


@pytest.mark.parametrize("p, shown", [
    (0.05, "p = 0.050"), (0.0500, "p = 0.050"),  # exactly 0.05 stays as before
    (0.123, "p = 0.123"), (0.0512, "p = 0.051"), (0.0449, "p = 0.045"), (0.031, "p = 0.031"), (0.999, "p = 0.999"),
    (0.0026, "p = 0.003"), (0.0005, "p = 0.0005"), (0.00004, "p < 0.0001"),
    (float("nan"), "p cannot be worked out"), (None, "p cannot be worked out"),
])
def test_other_p_values_are_shown_as_before(p, shown):
    assert _p_shown(p) == shown


def test_the_shown_p_value_is_always_on_the_side_of_0_05_of_the_true_one():
    for p in np.linspace(0.0494, 0.0506, 2401):
        number = float(_p_shown(float(p)).removeprefix("p = "))
        assert (number < 0.05) == (p < 0.05), p
        assert number != 0.05 or p == 0.05, p


def test_the_shapiro_note_of_a_group_shows_its_side_of_0_05(monkeypatch):
    from scipy import stats

    from simplydata.table.stat_tests import _shape_notes

    class Found:
        pvalue = 0.04995

    monkeypatch.setattr(stats, "shapiro", lambda values: Found())
    notes = _shape_notes([('group "a"', np.array([1.0, 2.0, 4.0, 8.0, 16.0]))])
    assert notes == ['Note: the values in group "a" don\'t look bell-shaped (Shapiro-Wilk p = 0.04995); '
                     'a safer test here: based_on="ranks".']


def test_a_fitted_shape_with_a_large_p_value_says_there_is_no_clear_sign(capsys):
    table = sdata.get_example("shop")
    found = table.compare_shape_to("sales", "lognormal", samples=99).as_pandas().iloc[0]
    out = capsys.readouterr().out
    assert found["p-value"] >= 0.05
    assert ('There is no clear sign that the values of "sales" do not follow a lognormal distribution '
            "(Anderson-Darling A = 0.283, 170 values; fitted log average 6.08, log standard deviation 0.273). ") in out
    assert "could well" not in out


def test_a_fitted_shape_with_a_small_p_value_still_says_it_does_not_look_like_it(capsys):
    table = sdata.table(pd.DataFrame({"x": [1.0] * 10 + [2.0] * 10 + [50.0, 60.0, 70.0, 80.0, 90.0]}))
    found = table.compare_shape_to("x", "lognormal", samples=99).as_pandas().iloc[0]
    out = capsys.readouterr().out
    assert found["p-value"] < 0.05
    assert 'The values of "x" do not look like a lognormal distribution (Anderson-Darling A = ' in out
    assert "no clear sign" not in out


def test_the_lesson_answer_on_the_fitted_shape_says_there_is_no_clear_sign():
    _, answer = learn.lesson_solutions(20)[1]
    assert answer == ("Lognormal has the smallest AIC, and there is no clear sign that its shape does not fit "
                      "(p = 0.65).")
