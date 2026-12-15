"""Tied values in three rank tests: each result comes from its parent package, or the printout says what it does.

1. Wilcoxon signed-rank with ties or zero changes, fewer than 50 values: R 4.6 wilcox.test()'s exact conditional
   p-value (and its V), as compare_averages_of(based_on="ranks") already does for Mann-Whitney; without R the
   normal approximation, and the words say so.
2. Ansari-Bradley with ties: R ansari.test() (SciPy keeps the untied average of AB, R PR#19013); without R
   SciPy's p-value, and the printout no longer says "as R ansari.test()".
3. The runs tests with tied values give plain advice, and check_random_order never reads a pattern into a
   large p-value.

R numbers: R 4.6.2, in the comments. The simplydata side reads its answers with simplydata words only.
"""

import numpy as np
import pandas as pd
import pytest

import simplydata as sdata

# R datasets::sleep, extra hours of sleep; patients 1 to 10 on drug 1, then the same patients on drug 2
SLEEP_1 = [0.7, -1.6, -0.2, -1.2, -0.1, 3.4, 3.7, 0.8, 0.0, 2.0]
SLEEP_2 = [1.9, 0.8, 1.1, 0.1, -0.1, 4.4, 5.5, 1.6, 4.6, 3.4]
# R datasets::iris, Sepal.Width of versicolor and of virginica
VERSICOLOR = [3.2, 3.2, 3.1, 2.3, 2.8, 2.8, 3.3, 2.4, 2.9, 2.7, 2, 3, 2.2, 2.9, 2.9, 3.1, 3, 2.7, 2.2, 2.5, 3.2, 2.8,
              2.5, 2.8, 2.9, 3, 2.8, 3, 2.9, 2.6, 2.4, 2.4, 2.7, 2.7, 3, 3.4, 3.1, 2.3, 3, 2.5, 2.6, 3, 2.6, 2.3, 2.7,
              3, 2.9, 2.9, 2.5, 2.8]
VIRGINICA = [3.3, 2.7, 3, 2.9, 3, 3, 2.5, 2.9, 2.5, 3.6, 3.2, 2.7, 3, 2.5, 2.8, 3.2, 3, 3.8, 2.6, 2.2, 3.2, 2.8, 2.8,
             2.7, 3.3, 3.2, 2.8, 3, 2.8, 3, 2.8, 3.8, 2.8, 2.8, 2.6, 3, 3.4, 3.1, 3, 3.1, 3.1, 3.1, 2.7, 3.2, 3.3, 3,
             2.5, 3, 3.4, 3]


def sleep_table():
    return sdata.table(pd.DataFrame({"drug 1": SLEEP_1, "drug 2": SLEEP_2}))


def iris_table():
    return sdata.table(pd.DataFrame({"Species": ["versicolor"] * 50 + ["virginica"] * 50,
                                     "Sepal.Width": VERSICOLOR + VIRGINICA}))


def no_r(monkeypatch):
    from simplydata import _r

    def missing(*args, **kwargs):
        raise _r.RMissing("no R here")

    monkeypatch.setattr(_r, "r_call", missing)


# ------------------------------------------------------------------------------------------- 1. signed-rank
def test_signed_rank_with_ties_and_a_zero_is_r_4_6_exact(needs_r_4_6, capsys):
    got = sleep_table().compare_before_and_after("drug 1", "drug 2", based_on="ranks").get_row(0)
    # R: wilcox.test(drug2, drug1, paired = TRUE): Wilcoxon signed rank exact test, V = 54, p-value = 0.00390625
    # (the zero change is ranked with the others, then left out; R before 4.6 gave V = 45, p = 0.009091)
    assert got["p-value"] == pytest.approx(0.00390625, rel=1e-9)
    assert got["statistic"] == 54
    out = " ".join(capsys.readouterr().out.split())
    assert "exact p-value given the tied values and zero changes, from R wilcox.test()" in out, out
    assert "rows with no change were ranked with the others and then left out of the test, as R 4.6 does" in out


def test_signed_rank_one_sided_and_against_a_number_is_r_4_6_exact(needs_r_4_6, capsys):
    got = sleep_table().compare_before_and_after("drug 1", "drug 2", based_on="ranks", sides=1,
                                                 higher="after").get_row(0)
    # R: wilcox.test(drug2, drug1, paired = TRUE, alternative = "greater"): V = 54, p-value = 0.001953125
    assert (got["statistic"], got["p-value"]) == pytest.approx((54, 0.001953125), rel=1e-9)
    got = sdata.table(pd.DataFrame({"x": SLEEP_1})).compare_average_to("x", 1, based_on="ranks").get_row(0)
    # R: wilcox.test(drug1, mu = 1): V = 21.5, p-value = 0.57421875 (tied distances from 1)
    assert (got["statistic"], got["p-value"]) == pytest.approx((21.5, 0.57421875), rel=1e-9)
    assert "exact p-value given the tied values, from R wilcox.test()" in capsys.readouterr().out


def test_signed_rank_with_ties_without_r_says_it_is_the_approximation(monkeypatch, capsys):
    from scipy import stats

    no_r(monkeypatch)
    got = sleep_table().compare_before_and_after("drug 1", "drug 2", based_on="ranks").get_row(0)
    change = np.array(SLEEP_2) - np.array(SLEEP_1)
    want = stats.wilcoxon(change[change != 0], zero_method="wilcox", correction=True, method="approx")
    assert got["p-value"] == pytest.approx(want.pvalue, rel=1e-12)  # 0.00909, R wilcox.test(exact = FALSE)
    out = " ".join(capsys.readouterr().out.split())
    assert ("normal approximation with continuity correction, because of tied values and zero changes; R 4.6 or "
            "later gives the exact p-value then") in out, out
    assert "rows with no change were left out, as R does." in out


# ------------------------------------------------------------------------------------------- 2. Ansari-Bradley
def test_ansari_with_ties_is_r_ansari_test(needs_r, capsys):
    table = iris_table()
    got = table.compare_spreads_of("Sepal.Width", for_each_group_in="Species", test_method="ansari").get_row(0)
    # R: ansari.test(versicolor, virginica): AB = 1307, p-value = 0.738549921574581 (SciPy ansari: 0.6626)
    assert got["statistic"] == 1307
    assert got["p-value"] == pytest.approx(0.738549921574581, rel=1e-9)
    assert "run in R (ansari.test())" in " ".join(capsys.readouterr().out.split())
    got = table.compare_spreads_of("Sepal.Width", for_each_group_in="Species", test_method="ansari", sides=1,
                                   higher="versicolor").get_row(0)
    # R: ansari.test(versicolor, virginica, alternative = "greater")$p.value
    assert got["p-value"] == pytest.approx(0.63072503921271, rel=1e-9)


def test_ansari_with_ties_without_r_does_not_claim_r(monkeypatch, capsys):
    from scipy import stats

    no_r(monkeypatch)
    got = iris_table().compare_spreads_of("Sepal.Width", for_each_group_in="Species",
                                          test_method="ansari").get_row(0)
    assert got["p-value"] == pytest.approx(stats.ansari(VERSICOLOR, VIRGINICA).pvalue, rel=1e-12)
    out = " ".join(capsys.readouterr().out.split())
    assert "as R ansari.test()" not in out, out
    assert "SciPy ansari" in out and 'pip install "simplydata[r]"' in out, out


def test_ansari_without_ties_stays_scipy_as_r(capsys):
    from scipy import stats

    a, b = [1.1, 2.3, 0.4, 5.6, 3.2], [2.2, 2.9, 3.1, 2.5, 9.9, 7.0]
    table = sdata.table(pd.DataFrame({"g": ["a"] * 5 + ["b"] * 6, "x": a + b}))
    got = table.compare_spreads_of("x", for_each_group_in="g", test_method="ansari").get_row(0)
    assert got["p-value"] == pytest.approx(stats.ansari(a, b).pvalue, rel=1e-12)
    assert "as R ansari.test()" in " ".join(capsys.readouterr().out.split())


# 52 and 30 values without ties (numpy default_rng(7), normal, rounded to 4 decimals): SciPy ansari is exact below
# 55 values per group, R ansari.test() only below 50, so with 50 to 54 values R's normal approximation is R's answer
SPREAD_52 = [10.0037, 10.8962, 9.1776, 7.3282, 8.636, 7.0251, 10.1804, 14.0206, 8.5234, 8.1386, 11.4695, 11.0707,
             10.3162, 7.2086, 9.9122, 12.0859, 5.9674, 8.6272, 4.2963, 6.1314, 4.4748, 9.2947, 6.1977,
             10.8138, 10.4703, 9.4392, 2.4497, 8.3839, 9.8545, 10.3399, 5.4096, 8.5667, 7.0644, 7.5735,
             13.1827, 7.5774, 9.9024, 12.6532, 8.2492, 9.6649, 10.3314, 10.1913, 6.3248, 10.2284,
             14.0765, 5.3586, 12.5781, 10.3581, 8.0756, 16.0012, 12.2868, 6.4021]
NARROW_30 = [10.1341, 11.038, 9.6602, 11.2292, 9.8803, 11.201, 12.5893, 8.7838, 10.3656, 9.166, 10.2291, 7.863,
             8.9573, 9.6468, 11.6178, 12.0614, 7.6176, 8.5696, 11.1644, 6.4136, 9.1663, 9.8249, 12.2626,
             11.2409, 9.411, 9.3366, 9.5496, 12.7424, 9.2296, 9.4534]


def spread_52_30():
    return sdata.table(pd.DataFrame({"g": ["a"] * 52 + ["b"] * 30, "x": SPREAD_52 + NARROW_30}))


def test_ansari_with_50_to_54_values_is_r_ansari_test(needs_r, capsys):
    got = spread_52_30().compare_spreads_of("x", for_each_group_in="g", test_method="ansari").get_row(0)
    # R: ansari.test(a, b): AB = 963, p-value = 0.0129802515191579 (normal approximation; SciPy exact: 0.012733)
    assert got["statistic"] == 963
    assert got["p-value"] == pytest.approx(0.0129802515191579, rel=1e-9)
    assert "run in R (ansari.test())" in " ".join(capsys.readouterr().out.split())


def test_ansari_with_50_to_54_values_without_r_does_not_claim_r(monkeypatch, capsys):
    from scipy import stats

    no_r(monkeypatch)
    got = spread_52_30().compare_spreads_of("x", for_each_group_in="g", test_method="ansari").get_row(0)
    assert got["p-value"] == pytest.approx(stats.ansari(SPREAD_52, NARROW_30).pvalue, rel=1e-12)
    out = " ".join(capsys.readouterr().out.split())
    assert "as R ansari.test()" not in out, out
    assert "SciPy ansari" in out and "50 to 54 values" in out, out

# ------------------------------------------------------------------------------------------- 3. the runs tests
def test_two_sample_runs_with_tied_values_gives_advice(capsys):
    table = sdata.get_example("school")
    table.compare_shapes_of("marks", for_each_group_in="breakfast", test_method="runs")
    out = " ".join(capsys.readouterr().out.split())
    assert "the runs test is unreliable here" in out, out
    assert 'test_method="epps-singleton"' in out, out


def test_random_order_with_values_tied_at_the_median_gives_advice(capsys):
    x = [1, 5, 3, 3, 3, 7, 2, 3, 8, 3, 9, 0]
    sdata.table(pd.DataFrame({"x": x})).check_random_order("x")
    out = " ".join(capsys.readouterr().out.split())
    assert "5 values were equal to the median and left out, as R does" in out, out
    assert "table.find_trend_of" in out, out


def test_random_order_large_p_reads_no_pattern(capsys):
    # above/below the median 5.5: below below above below above above below below above above, 6 runs as expected
    x = [5, 1, 7, 2, 8, 9, 3, 4, 10, 6]
    got = sdata.table(pd.DataFrame({"x": x})).check_random_order("x").get_row(0)
    assert got["p-value"] > 0.05
    out = " ".join(capsys.readouterr().out.split())
    assert "no clear sign of a pattern" in out, out
    assert "more runs than a random order usually gives: values tend to flip" not in out, out
