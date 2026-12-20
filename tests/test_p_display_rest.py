"""Checks of the follow-up to PR #169: every place that prints a p-value prints it as _p_shown does, so a p-value
next to 0.05 shows which side of 0.05 it is on ("p = 0.04995", "p = 0.05004", never "p = 0.0500"), and the
siblings print an ordinary p-value the same way ("p = 0.011", "p = 0.0004", "p < 0.0001").

The p-values are put in by replacing the parent function's answer (statsmodels, SciPy or R) with a fixed one, so
each place is checked at exactly 0.04995 and 0.05004; the other numbers in the lines still come from the parents.
"""

import re

import numpy as np
import pandas as pd
import pytest

import simplydata as sdata

NEAR = [(0.04995, "p = 0.04995"), (0.05004, "p = 0.05004")]  # never "0.0500" (no digit after it) next to them


def _flat(text):
    return " ".join(text.split())


class _P:
    def __init__(self, p):
        self.pvalue = p


# ------------------------------------------------------------------------------ equivalence tests (TOST) say()
def _tost_lines(p_low, p_high):
    from simplydata.table.equivalence import say

    result = {"ci90": (-0.5, 0.8), "ci95": (-0.7, 1.0), "difference": 0.15, "p": max(p_low, p_high),
              "p_low": p_low, "p_high": p_high}
    lines, _ = say(result, -1.0, 1.0, "", "a and b", "Welch", "they truly differed by more than the margin")
    return lines[2]


@pytest.mark.parametrize("p, shown", NEAR)
def test_the_tost_method_line_shows_the_side_of_0_05(p, shown):
    line = _tost_lines(1e-9, p)
    assert f"the larger of the two p-values counts (p < 0.0001 against -1, {shown} against 1). " in line
    assert not re.search(r"0\.0500(?!\d)", line)


def test_the_tost_method_line_shows_ordinary_p_values_as_the_other_p_values():
    line = _tost_lines(6.62e-09, 0.011054)
    assert "the larger of the two p-values counts (p < 0.0001 against -1, p = 0.011 against 1). " in line
    assert _tost_lines(0.00037, 0.2).count("(p = 0.0004 against -1, p = 0.200 against 1)") == 1


# ------------------------------------------------------------------------------ compare_risks: Breslow-Day
@pytest.mark.parametrize("p, shown", NEAR)
def test_the_breslow_day_verdict_shows_the_side_of_0_05(p, shown, monkeypatch, capsys):
    from statsmodels.stats import contingency_tables as ct

    monkeypatch.setattr(ct.StratifiedTable, "test_equal_odds", lambda self, adjust=False: _P(p))
    sdata.get_example("clinic").compare_risks("infected", for_each_group_in="ward", allowing_for="age_group")
    out = _flat(capsys.readouterr().out)
    if p < 0.05:
        assert (f'The odds ratio is different between the groups of "age_group" (Breslow-Day test, {shown}): '
                "report each group's odds ratio.") in out, out
    else:
        assert (f'No clear sign that the odds ratio differs between the groups of "age_group" (Breslow-Day test, '
                f"{shown}). This does not show that it is the same.") in out, out
    assert not re.search(r"0\.0500(?!\d)", out)


# ------------------------------------------------------------------------------ compare_risks / compare_rates TOST
@pytest.mark.parametrize("p, shown", NEAR)
def test_the_risk_tost_method_line_shows_the_side_of_0_05(p, shown, monkeypatch, capsys):
    from statsmodels.stats import proportion

    class Found:
        results_larger, results_smaller = _P(0.00037), _P(p)

    monkeypatch.setattr(proportion, "tost_proportions_2indep", lambda *a, **k: Found())
    sdata.get_example("clinic").compare_risks("infected", for_each_group_in="ward", same_within=15)
    out = _flat(capsys.readouterr().out)
    assert f"the larger p counts (p = 0.0004 against -15, {shown} against 15)." in out, out
    assert not re.search(r"0\.0500(?!\d)", out)


@pytest.mark.parametrize("p, shown", NEAR)
def test_the_rate_tost_method_line_shows_the_side_of_0_05(p, shown, monkeypatch, capsys):
    from statsmodels.stats import rates

    class Found:
        results_larger, results_smaller = _P(7.861933280129e-06), _P(p)

    monkeypatch.setattr(rates, "tost_poisson_2indep", lambda *a, **k: Found())
    sdata.get_example("clinic").compare_rates("infections", time="patient_days", for_each_group_in="ward",
                                              against="ward A", same_within=2)
    out = _flat(capsys.readouterr().out)
    assert f"one-sided tests (p < 0.0001 against 0.500, {shown} against 2.00)" in out, out
    assert not re.search(r"0\.0500(?!\d)", out)


# ------------------------------------------------------------------------------ with_picture=True: the chart title
@pytest.mark.parametrize("p, shown", NEAR + [(0.0123, "p = 0.012"), (0.0, "p < 0.0001")])
def test_the_title_of_the_made_up_results_shows_p_as_the_sentences(p, shown):
    from simplydata.table.resampling import picture_of_made_up

    table = sdata.table(pd.DataFrame({"x": [1.0, 2.0]}))
    made_up = np.random.default_rng(1).normal(size=200)
    chart = picture_of_made_up(table, made_up, 1.5, 0.0, "two-sided", "difference", p)
    title = chart.as_matplotlib().axes[0].get_title()
    assert title == f"200 made-up results; {shown}"


# ------------------------------------------------------------------------------ Grubbs's and Dixon's outlier tests
@pytest.mark.parametrize("p, shown, verdict", [(0.04995, "p = 0.04995", "is an outlier"),
                                               (0.05004, "p = 0.05004", "is not shown to be an outlier"),
                                               (0.02053415795634, "p = 0.021", "is an outlier"),
                                               (0.00004, "p < 0.0001", "is an outlier")])
def test_the_outlier_test_line_shows_p_as_the_sentences(p, shown, verdict, monkeypatch, capsys):
    from simplydata import _r

    x = [12.1, 14.3, 11.8, 15.2, 13.9, 12.7, 14.8, 13.1, 12.4, 25.6, 3.0, 13.3]
    monkeypatch.setattr(_r, "r_call", lambda *a, **k: {"p": [p], "at": [10.0]})
    sdata.table(pd.DataFrame({"v": x})).show_rows_with_outliers("v", test_method="grubbs")
    out = capsys.readouterr().out
    assert f"the value farthest from the average, 25.6, {verdict} ({shown})" in out, out
    assert not re.search(r"0\.0500(?!\d)", out)


# ------------------------------------------------------------------------------ explain(show="changes in chance")
def _changes_in_chance(p, monkeypatch, capsys):
    from statsmodels.discrete.discrete_margins import DiscreteMargins

    real = DiscreteMargins.summary_frame

    def summary_frame(self, *args, **kwargs):
        frame = real(self, *args, **kwargs)
        frame.iloc[:, 3] = p
        return frame

    monkeypatch.setattr(DiscreteMargins, "summary_frame", summary_frame)
    sdata.get_example("school").explain("passed", using=["hours"], outcome="yes or no", show="changes in chance")
    return capsys.readouterr().out


@pytest.mark.parametrize("p, shown", NEAR + [(0.0004, "p = 0.0004"), (0.00004, "p < 0.0001")])
def test_the_changes_in_chance_show_p_as_the_sentences(p, shown, monkeypatch, capsys):
    out = _changes_in_chance(p, monkeypatch, capsys)
    line = next(line for line in out.splitlines() if line.startswith('  one more "hours":'))
    assert line.endswith(f"; {shown})"), line


def test_the_changes_in_chance_show_an_ordinary_p_value_as_before(monkeypatch, capsys):
    out = _changes_in_chance(0.031, monkeypatch, capsys)
    line = next(line for line in out.splitlines() if line.startswith('  one more "hours":'))
    assert line.endswith("; p = 0.031)"), line


# ------------------------------------------------------------------------------ combine_studies(p_values=)
@pytest.mark.parametrize("p, shown", NEAR + [(0.0092994, "p = 0.009"), (0.0017, "p = 0.002")])
def test_the_combined_p_value_shows_p_as_the_sentences(p, shown, monkeypatch, capsys):
    from scipy import stats

    real = stats.combine_pvalues

    class Found:
        def __init__(self, statistic):
            self.statistic, self.pvalue = statistic, p

    monkeypatch.setattr(stats, "combine_pvalues", lambda *a, **k: Found(real(*a, **k).statistic))
    df = pd.DataFrame({"study": ["a", "b", "c", "d"], "p": [0.04, 0.20, 0.11, 0.35]})
    sdata.table(df).combine_studies(names="study", p_values="p", test_method="fisher")
    out = capsys.readouterr().out
    assert f'Combined p-value of 4 studies ("p"): {shown} (chi-square = ' in out, out
    assert f"({shown})." in out  # the sentence after it shows the same p
    assert not re.search(r"0\.0500(?!\d)", out)

