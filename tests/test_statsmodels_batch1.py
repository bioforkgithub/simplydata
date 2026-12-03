"""statsmodels batch 1 (approved by Manish 2026-12-03, "all seven with your recommendations"): the one-job tasks
1.1 to 1.14 of design_evidence_private/statsmodels_names_2026-12-02.md.

Each test compares the word with its parent package called directly (and R where the project checks R), on both
engines where a table is involved. Each test failed on reflex-names 57b1647 (the word refused the call or gave
another answer) and passes after its job."""
import numpy as np
import pandas as pd
import pytest

import simplydata as sdata

ENGINES = [False, True]


def _school(fast=False):
    with sdata.hide_answer_lines():
        frame = sdata.get_example("school").as_pandas()
    return sdata.table(frame, fast=fast), frame


# ---------------------------------------------------------------- 1.4 Anderson-Darling for the normal shape
@pytest.mark.parametrize("fast", ENGINES)
def test_1_4_compare_shape_to_normal_anderson_darling_is_statsmodels_normal_ad(fast, capsys):
    from statsmodels.stats.diagnostic import normal_ad

    table, frame = _school(fast)
    got = table.compare_shape_to("marks", "normal", test_method="anderson-darling").as_pandas()
    want = normal_ad(frame["marks"].dropna().to_numpy(float))
    assert got["test"].tolist() == ["Anderson-Darling test"] and got["statistic name"].tolist() == ["A2"]
    assert got["statistic"][0] == pytest.approx(want[0], rel=1e-12)
    assert got["p-value"][0] == pytest.approx(want[1], rel=1e-12)
    assert "nortest::ad.test()" in capsys.readouterr().out


@pytest.mark.parametrize("fast", ENGINES)
def test_1_4_anderson_darling_for_each_group_and_its_spellings(fast):
    from statsmodels.stats.diagnostic import normal_ad

    table, frame = _school(fast)
    with sdata.hide_answer_lines():
        got = table.compare_shape_to("marks", "normal", for_each_group_in="class", test_method="AD").as_pandas()
    for _, row in got.iterrows():
        want = normal_ad(frame.loc[frame["class"] == row["class"], "marks"].dropna().to_numpy(float))
        assert row["statistic"] == pytest.approx(want[0], rel=1e-12)
        assert row["p-value"] == pytest.approx(want[1], rel=1e-12)


def test_1_4_anderson_darling_equals_r_nortest(needs_r):
    from simplydata._r import r_call

    table, frame = _school()
    with sdata.hide_answer_lines():
        got = table.compare_shape_to("marks", "normal", test_method="anderson-darling").as_pandas()
    r = r_call("r <- nortest::ad.test(x); list(a = unname(r$statistic), p = r$p.value)", packages=("nortest",),
               x=frame["marks"].dropna().to_numpy(float))
    assert got["statistic"][0] == pytest.approx(float(np.asarray(r["a"])[0]), rel=1e-9)
    assert got["p-value"][0] == pytest.approx(float(np.asarray(r["p"])[0]), rel=1e-9)


def test_1_4_anderson_darling_needs_eight_values_as_r():
    table = sdata.table({"x": [1.0, 2.5, 3.1, 4.7, 5.2, 6.9, 7.3]})
    with pytest.raises(sdata.SimplydataError, match="at least 8"):
        table.compare_shape_to("x", "normal", test_method="anderson-darling")


# ---------------------------------------------------------------- 1.3 two-stage false discovery rate
P_VALUES = [0.0001, 0.0004, 0.0019, 0.0095, 0.0201, 0.0278, 0.0298, 0.0344, 0.0459, 0.3240, 0.4262, 0.5719, 0.6528,
            0.7590, 1.0, None]


@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("spelling", ["two-stage", "Two-stage Benjamini-Hochberg", "bky"])
def test_1_3_two_stage_adjusted_p_values_are_statsmodels_fdrcorrection_twostage(fast, spelling, capsys):
    from statsmodels.stats.multitest import fdrcorrection_twostage

    table = sdata.table({"p-value": P_VALUES}, fast=fast)
    got = table.add_adjusted_p_value_column(test_method=spelling).as_pandas()
    _, want, nulls, _ = fdrcorrection_twostage(np.array(P_VALUES[:-1], dtype=float), alpha=0.05, method="bky")
    assert list(got.columns) == ["p-value", "p-value (two-stage)"]
    assert got["p-value (two-stage)"][:-1].tolist() == pytest.approx(list(want), rel=1e-15)
    assert pd.isna(got["p-value (two-stage)"].iloc[-1])
    said = capsys.readouterr().out
    assert "Benjamini, Krieger and Yekutieli" in said and f"({nulls} of 15)" in said


# ---------------------------------------------------------------- 1.8 normal-scores and quadrant correlation
@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("value, spelling, parent", [
    ("normal scores", "van der Waerden", "corr_normal_scores"),
    ("signs around median", "quadrant", "corr_quadrant"),
])
def test_1_8_normal_scores_and_signs_around_median_are_statsmodels(fast, value, spelling, parent, capsys):
    from statsmodels.stats import covariance

    table, frame = _school(fast)
    used = frame[["hours", "sleep"]].dropna().to_numpy(float)
    want = getattr(covariance, parent)(used)[0, 1]
    assert table.find_correlation_between("hours", "sleep", test_method=value) == pytest.approx(want, rel=1e-15)
    said = capsys.readouterr().out
    assert f"statsmodels {parent}" in said and "skipped" in said
    assert table.find_correlation_between("hours", "sleep", test_method=spelling) == pytest.approx(want, rel=1e-15)


def test_1_8_corr_rank_points_to_spearman(capsys):
    sdata.help("corr_rank")
    said = capsys.readouterr().out
    assert 'test_method="spearman"' in said


def test_1_8_the_two_measures_have_no_interval_or_one_sided_test():
    table, _ = _school()
    with pytest.raises(sdata.SimplydataError):
        table.find_correlation_between("hours", "sleep", test_method="normal scores", interval=90)
    with pytest.raises(sdata.SimplydataError):
        table.find_correlation_between("hours", "sleep", test_method="signs around median", sides=1, higher="positive")
