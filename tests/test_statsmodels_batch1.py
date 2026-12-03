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
