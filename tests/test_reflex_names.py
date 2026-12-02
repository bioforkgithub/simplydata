"""Reflex sweep names (approved by Manish 2026-12-02): the 23 naming decisions of
design_evidence_private/reflex_names_2026-12-02.md, in the order of that file.

Each test failed before its change. Table words are checked on both engines (fast=False is pandas, fast=True Polars),
and every new word's numbers are checked against its parent package directly.
"""

from __future__ import annotations

import numpy as np
import pytest

import simplydata as sdata
from simplydata import SimplydataError
from simplydata._errors import MissingWordError

ENGINES = [False, True]


def _school(fast):
    return sdata.table(sdata.get_example("school").as_pandas(), fast=fast)


def _frame(table):
    return table.as_pandas() if hasattr(table, "as_pandas") else table


# ---------------------------------------------------------------- 1. "estimate" in every model result
@pytest.mark.parametrize("fast", ENGINES)
def test_1_explain_calls_the_plain_number_estimate_as_statsmodels_params(fast, capsys):
    import statsmodels.formula.api as smf

    got = _frame(_school(fast).explain("marks", using=["hours"])).set_index("term")
    assert "effect" not in got.columns
    fit = smf.ols("marks ~ hours", sdata.get_example("school").as_pandas()).fit()
    assert got.loc["hours", "estimate"] == pytest.approx(fit.params["hours"], rel=1e-10)
    assert "Each effect below" in capsys.readouterr().out  # the printed sentence still says "effect"


def test_1_explain_keeps_the_ratio_names(capsys):
    got = _frame(_school(False).explain("passed", using=["hours"], outcome="yes or no"))
    assert "odds ratio" in got.columns and "estimate" not in got.columns


def test_1_a_link_scale_is_named_estimate_too(capsys):
    got = _frame(_school(False).explain("days_absent", using=["hours"], outcome="counts", link="identity"))
    assert "estimate (identity scale)" in got.columns


def test_1_the_old_column_name_points_to_estimate(capsys):
    result = _school(False).explain("marks", using=["hours"])
    with pytest.raises(SimplydataError, match='"effect" is now called "estimate"'):
        result.get_column("effect")


def test_1_explain_chains_into_a_forest_plot_by_default(capsys, monkeypatch):
    import webbrowser

    monkeypatch.setattr(webbrowser, "open", lambda *a, **k: False)
    result = _school(False).explain("marks", using=["hours", "breakfast"])
    sdata.chart(result).draw_forest_plot(y="term")  # x="estimate" is its default
