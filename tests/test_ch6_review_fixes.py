"""Regression tests for the review round of chapter 6 of the statistics book (PR #145).

P1  compare_risks(show="attributable fractions"): the population attributable fraction keeps epiR's estimate, but not
    epiR's interval, which pairs the ends of two separate exact intervals (it is not a valid 95 % interval).
P2  compare_risks(allowing_for=): a Breslow-Day p of 0.05 or more never says the odds ratio is the same; each group's
    odds ratio is printed, as statsmodels Table2x2 gives it.
P3  compare_counts_of(test_method="barnard" / "boschloo"): no note that the chi-square p-value may be off.

The tests of P1 and P3 stand in for R with a fixed answer, so they run without R; the R answers themselves are tested in
test_data_and_fixes.py, test_s1_risks.py and test_s1_more_tests.py.
"""

import math

import pandas as pd
import pytest

import simplydata as sdata


# ---------------------------------------------------------------- P1
def test_population_attributable_fraction_has_no_interval(monkeypatch, capsys):
    from simplydata.table import epi_r

    # epiR::epi.2by2(as.table(matrix(c(30, 70, 20, 80), 2, byrow = TRUE)), method = "cohort.count") for the clinic's
    # wards (rounded): AF 0.333 (-0.0830 to 0.593), PAF 0.200 (0.0760 to 0.339), RR 1.50
    fake = {"af": (1 / 3, -0.0830, 0.593), "paf": (0.2, 0.0760, 0.339), "rr": (1.5, 0.916, 2.46)}
    monkeypatch.setattr(epi_r, "attributable", lambda exposed, unexposed, level: fake)
    got = sdata.get_example("clinic").compare_risks("infected", for_each_group_in="ward", against="ward A",
                                                    show="attributable fractions")
    out = " ".join(capsys.readouterr().out.split())
    paf = got.get_row(1)
    assert paf["measure"] == "attributable fraction in the population"
    assert paf["estimate"] == pytest.approx(0.2, rel=1e-12)  # epiR's estimate is kept
    ends = (paf["estimate 95 % CI low"], paf["estimate 95 % CI high"])
    assert all(end is None or math.isnan(end) for end in ends), ends
    assert "7.60 %" not in out and "33.9 %" not in out, out
    assert "epiR gives no valid 95 % interval for the population attributable fraction" in out, out
    af = got.get_row(0)  # the fraction among the exposed keeps epiR's interval
    assert (af["estimate 95 % CI low"], af["estimate 95 % CI high"]) == pytest.approx((-0.0830, 0.593), rel=1e-12)
    assert "(95 % CI -8.30 % to 59.3 %)" in out, out


# ---------------------------------------------------------------- P2
def test_breslow_day_large_p_never_says_the_same_and_gives_each_odds_ratio(capsys):
    from statsmodels.stats.contingency_tables import Table2x2

    sdata.get_example("clinic").compare_risks("infected", for_each_group_in="ward", allowing_for="age_group")
    out = " ".join(capsys.readouterr().out.split())
    assert "about the same in every" not in out, out
    assert ('No clear sign that the odds ratio differs between the groups of "age_group" (Breslow-Day test, '
            "p = 0.107). This does not show that it is the same.") in out, out
    # the reference: statsmodels Table2x2 on each age group's 2 x 2 table (ward B over ward A)
    df = sdata.get_example("clinic").as_pandas()
    shown = {"70 or over": "0.818", "50 to 69": "2.14", "under 50": "8.33"}
    for age, g in df.groupby("age_group"):
        cells = pd.crosstab(g["ward"], g["infected"]).loc[["ward B", "ward A"], ["yes", "no"]].to_numpy()
        assert f"{Table2x2(cells, shift_zeros=False).oddsratio:.3g}" == shown[age]
        assert f'{shown[age]} in "{age}"' in out, out
    assert 'The odds ratio in each group of "age_group" (statsmodels Table2x2): ' in out, out


# ---------------------------------------------------------------- P3
@pytest.mark.parametrize("test_method", ["barnard", "boschloo"])
def test_exact_unconditional_tests_get_no_chi_square_note(monkeypatch, capsys, test_method):
    from simplydata import _r

    def fake_r(code, *args, **kwargs):  # R Exact::exact.test()$p.value, rounded; any other R call: R is not there
        if code.startswith("Exact::exact.test("):
            return [0.146]
        raise _r.RMissing("R is not there in this test")

    monkeypatch.setattr(_r, "r_call", fake_r)
    table = sdata.get_example("marks")
    table.keep_rows_where("subject", is_equal_to="Maths")
    table.add_group_column("result", from_column="marks", cut_at=[60], names=["below 60", "60 or more"])
    table.keep_rows_where("class", is_one_of=["A", "C"])
    capsys.readouterr()
    table.compare_counts_of("result", for_each_group_in="class", test_method=test_method)
    out = " ".join(capsys.readouterr().out.split())
    assert "an unconditional exact test" in out, out
    assert "chi-square p-value may be off" not in out and "Fisher's exact test is safer" not in out, out
    # the chi-square test on the same table still gets the note: all 4 expected counts are below 5
    table.compare_counts_of("result", for_each_group_in="class")
    out = " ".join(capsys.readouterr().out.split())
    assert ("Note: 4 of the 4 expected counts are below 5, so the chi-square p-value may be off. Fisher's exact test "
            'is safer here: test_method="fisher".') in out, out
