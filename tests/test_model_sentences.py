"""What explain() says about a count model with 0 cut off, a curve that goes round and the cut-points of ordered groups
(final check of the statistics book, 2026-12-30). The R fits are replaced by made-up ones: only the words are tested
here; tests/test_s2_gam.py and tests/test_s3a_explain.py check the numbers against R."""

from __future__ import annotations

import re

import numpy as np
import pytest

import simplydata as sdata
from simplydata.table import models_more, models_r

AS_IF = "the expected count (as if 0 could happen)"


@pytest.fixture
def hurdle_fit(monkeypatch):
    def fit(X, y, Z=None, dist="poisson", hurdle=False):
        k = X.shape[1]
        return {"count": np.full(k, 0.5), "count_se": np.full(k, 0.1), "zero": np.full(k, 0.5),
                "zero_se": np.full(k, 0.1), "loglik": -80.0, "aic": 168.0, "bic": 176.0, "theta": float("nan"),
                "pseudo": 0.3}
    monkeypatch.setattr(models_more, "fit_zeros", fit)


@pytest.fixture
def curve_fit(monkeypatch):
    def fit(model, smooth):
        return {"beta": [9.35], "se": [0.5], "stat": [18.7], "p": [0.0001], "edf": [2.65], "sstat": [2.99],
                "sp": [0.0001], "sname": list(smooth), "rsq": [0.406], "dev": [0.451], "df_resid": [32.0],
                "aic": [250.0], "bic": [258.0]}
    monkeypatch.setattr(models_r, "gam_r", fit)


def test_both_models_with_0_cut_off_say_what_their_rate_ratio_is_about(hurdle_fit, capsys):
    """exp(b) multiplies the average before the zeros are cut off, not the average of the counts above 0: with true
    averages 0.5 and 0.1 the ratio is 0.2, but the counts above 0 average 1.27 and 1.05, a ratio of 0.83."""
    sdata.get_example("meadow").explain("thistle", using=["grazed", "nettle"], outcome="counts in two steps")
    second = capsys.readouterr().out.split("How many, when not zero", 1)[1].splitlines()
    assert "not the ratio of the averages of the counts above 0" in second[0]
    assert len(second) > 3 and all(AS_IF in line for line in second[1:3]), second[:3]
    sdata.get_example("fruit").explain("count", using=["price"], outcome="counts above zero")
    assert f"multiplies {AS_IF} by" in capsys.readouterr().out


def test_the_rate_of_a_model_with_0_cut_off_says_so_too(capsys):
    table = sdata.get_example("fruit").add_column("hours", formula="count * 0 + 2")
    table.explain("count", using=["price"], outcome="counts above zero", time="hours")
    assert re.search(r'the rate \(the count per 1 of "hours", as if 0 could happen\)', capsys.readouterr().out)


def test_a_curve_that_goes_round_is_not_compared_with_a_straight_line(curve_fit, capsys):
    """R mgcv 1.9 with a huge penalty: s(x, bs = "cc") goes to 0 effective degrees of freedom (flat), s(x) to 1."""
    weather = sdata.get_example("weather")
    weather.explain("temperature", using=["month_number"], curve_for="month_number", repeats_every=12)
    out = capsys.readouterr().out
    assert "2.65 effective degrees of freedom (0 would be flat)" in out and "straight line" not in out
    weather.explain("temperature", using=["month_number"], curve_for="month_number")
    out = capsys.readouterr().out
    assert "2.65 effective degrees of freedom (1 would be a straight line)" in out
    assert "gives a rough idea" in out and "not this model's curve" in out  # draw_smooth_line() is LOWESS on the dots


def test_the_cut_points_name_the_baseline_of_group_columns(capsys):
    sdata.get_example("course_feedback").explain(
        "would_recommend", using=["programme"], outcome="ordered groups",
        in_order=["strongly disagree", "disagree", "neutral", "agree", "strongly agree"])
    assert "when every number column is 0 and every group column is at its baseline): " in capsys.readouterr().out


@pytest.mark.parametrize("fast", [False, True], ids=["pandas", "polars"])
def test_the_note_on_counts_that_vary_more_looks_at_robust_errors(fast, monkeypatch, capsys):
    """Robust errors allow for counts that vary more than Poisson: the note after them said the intervals are too narrow."""
    monkeypatch.setattr(models_r, "robust_cov", lambda model, kind, groups=None: np.eye(model["X"].shape[1]) * 0.05)
    table = sdata.table(sdata.get_example("meadow"), fast=fast)
    vary = "Note: the counts vary more than a Poisson model allows (residual deviance / df = 7.54, above 1.5)"
    table.explain("clover", using=["grazed"], outcome="counts")
    out = capsys.readouterr().out
    assert f"{vary}, so the intervals are too narrow and the p-values too small. Safer: " in out
    for robust in (True, "field"):
        table.explain("clover", using=["grazed"], outcome="counts", robust_errors=robust)
        out = capsys.readouterr().out
        assert f"{vary}; the robust standard errors allow for that." in out and "too narrow" not in out
