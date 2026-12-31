"""Tests for the statistical test words.

Every number is checked against SciPy and against R 4.6.2 (reference values hard-coded below,
with the R call that made them), on pandas and Polars tables. The R data is the practice
table example_frame("marks"), read in R with read.csv(".../data/marks.csv").
"""

import math

import numpy as np
import pandas as pd
import pytest
from scipy import stats
from scipy.stats.contingency import association

import simplydata as sdata
from simplydata import SimplydataError
from simplydata.table import table as make_table
from simplydata.table.stat_tests import _holm, _num, _welch_anova
from conftest import example_frame

ENGINES = ["pandas", "polars"]
REL = 1e-9  # SciPy and R agree to about this many digits for closed-form tests


@pytest.fixture(params=ENGINES)
def engine(request):
    return request.param


def make(data, engine):
    if engine == "polars":
        pl = pytest.importorskip("polars")
        return make_table(data, fast=True)
    return make_table(data)


@pytest.fixture
def marks():
    return example_frame("marks")


def group(df, name, column="marks", by="class"):
    return df.loc[df[by] == name, column].to_numpy(float)


def by_term(result):
    """A result with one row per term, as {term: row}."""
    return {r["term"]: r for r in result.as_pandas().to_dict("records")}


def row(result):
    """The one-row result table as a plain dict."""
    frame = result._frame.to_pandas()
    assert len(frame) == 1
    return frame.iloc[0].to_dict()


def unchanged(t, before):
    pd.testing.assert_frame_equal(t._frame.to_pandas(), before)
    assert t._history == []


def wide(marks):
    """One row per child, a column per subject (like R reshape(..., direction = "wide"))."""
    return marks.pivot(index="name", columns="subject", values="marks").reset_index()


# ---------------------------------------------------------------- compare_averages: 2 groups
def test_welch_t_test_matches_r_and_scipy(marks, engine, capsys):
    ab = marks[marks["class"].isin(["A", "B"])].reset_index(drop=True)
    t = make(ab, engine)
    before = t._frame.to_pandas().copy()
    got = row(t.compare_averages_of("marks", for_each_group_in="class"))
    # R: t.test(marks ~ class, data = subset(m, class %in% c("A", "B")))
    assert got["statistic"] == pytest.approx(1.583550500481361, rel=REL)
    assert got["degrees of freedom"] == pytest.approx(33.793073095025697, rel=REL)
    assert got["p-value"] == pytest.approx(0.122611215801451, rel=1e-8)
    assert got["difference 95 % CI low"] == pytest.approx(-2.143030164683023, rel=1e-8)
    assert got["difference 95 % CI high"] == pytest.approx(17.254141275794137, rel=1e-8)
    assert got["average in A"] == pytest.approx(71.833333333333329)
    assert got["average in B"] == pytest.approx(64.277777777777771)
    assert got["count in A"] == 18 and got["count in B"] == 18
    a, b = group(ab, "A"), group(ab, "B")
    scipy = stats.ttest_ind(a, b, equal_var=False)
    assert got["statistic"] == pytest.approx(scipy.statistic)
    assert got["p-value"] == pytest.approx(scipy.pvalue)
    assert got["test"] == "Welch's t-test"
    out = capsys.readouterr().out
    assert "Welch's t-test" in out and "does not assume both groups have the same spread" in out
    assert ("If there were truly no difference, a difference this big or bigger would turn up in about 12 of 100 "
            "studies like this one (p = 0.123). This does not show that there is no difference.") in out
    assert "significant" not in out and "prove" not in out
    unchanged(t, before)


def test_student_t_test_with_test_option_matches_r(marks, engine, capsys):
    ab = marks[marks["class"].isin(["A", "B"])].reset_index(drop=True)
    got = row(make(ab, engine).compare_averages_of("marks", for_each_group_in="class", test_method="student"))
    # R: t.test(marks ~ class, data = ab, var.equal = TRUE)
    assert got["statistic"] == pytest.approx(1.583550500481361, rel=REL)
    assert got["degrees of freedom"] == 34
    assert got["p-value"] == pytest.approx(0.122554793925191, rel=1e-8)
    assert got["difference 95 % CI low"] == pytest.approx(-2.140842688741232, rel=1e-8)
    assert "assumes both groups have the same spread" in capsys.readouterr().out


# ---------------------------------------------------------------- compare_averages: 3+ groups
def test_welch_anova_matches_r_oneway_test(marks, engine, capsys):
    got = row(make(marks, engine).compare_averages_of("marks", for_each_group_in="class"))
    # R: oneway.test(marks ~ class, data = m)          (var.equal = FALSE is the default)
    assert got["test"] == "Welch's one-way ANOVA"
    assert got["statistic"] == pytest.approx(3.9943188986448011, rel=REL)
    assert got["degrees of freedom 1"] == 2
    assert got["degrees of freedom 2"] == pytest.approx(33.9653259624436430, rel=REL)
    assert got["p-value"] == pytest.approx(0.0276731022463206, rel=1e-8)
    out = capsys.readouterr().out
    assert "Welch's one-way ANOVA (F = 3.99, df = 2 and 34.0)" in out
    assert 'table.compare_each_pair_of("marks", for_each_group_in="class")' in out
    assert ("If the groups were truly alike, differences this big or bigger between them would turn up in about 3 of "
            "100 studies like this one (p = 0.028).") in out


def test_welch_anova_formula_on_unequal_groups_matches_r_and_scipy():
    x = [10.1, 11.4, 9.8, 12.0, 10.7]
    y = [13.2, 12.9, 14.8, 11.9]
    z = [9.0, 8.7, 10.2, 9.9, 8.1, 9.4]
    f, df1, df2, p = _welch_anova([np.array(v) for v in (x, y, z)])
    # R: oneway.test(v ~ g, data = data.frame(v = c(x, y, z), g = rep(c("x", "y", "z"), c(5, 4, 6))))
    assert f == pytest.approx(16.5370012871309484, rel=REL)
    assert df2 == pytest.approx(6.6502681032443043, rel=REL)
    assert p == pytest.approx(0.0026240684447844, rel=1e-8)
    # SciPy only has Welch's ANOVA from version 1.16 (not available for Python 3.10);
    # the R values above are the main check.
    try:
        scipy = stats.f_oneway(x, y, z, equal_var=False)
    except TypeError:
        return
    assert f == pytest.approx(scipy.statistic) and p == pytest.approx(scipy.pvalue)


def test_welch_anova_on_two_groups_equals_welch_t_squared(marks):
    ab = marks[marks["class"].isin(["A", "B"])]
    got = row(make_table(ab).compare_averages_of("marks", for_each_group_in="class", test_method="welch anova"))
    # R: oneway.test(marks ~ class, data = ab)
    assert got["statistic"] == pytest.approx(2.507632187574768, rel=REL)
    assert got["statistic"] == pytest.approx(1.583550500481361 ** 2, rel=REL)
    assert got["p-value"] == pytest.approx(0.122611215801451, rel=1e-8)


def test_classic_anova_with_test_option_matches_r(marks, engine):
    got = row(make(marks, engine).compare_averages_of("marks", for_each_group_in="class", test_method="anova"))
    # R: oneway.test(marks ~ class, data = m, var.equal = TRUE)
    assert got["statistic"] == pytest.approx(3.8900486306902953, rel=REL)
    assert got["degrees of freedom 2"] == 51
    assert got["p-value"] == pytest.approx(0.0267711379274287, rel=1e-8)


# ---------------------------------------------------------------- compare_averages: ranks
def test_mann_whitney_matches_r(marks, engine, capsys, needs_r_4_6):
    ab = marks[marks["class"].isin(["A", "B"])].reset_index(drop=True)
    got = row(make(ab, engine).compare_averages_of("marks", for_each_group_in="class", based_on="ranks"))
    # The marks have ties: R 4.6 wilcox.test() gives the exact conditional p-value, from R itself.
    # R 4.6.2: wilcox.test(marks ~ class, data = ab)$p.value
    assert got["statistic"] == 213.5
    assert got["p-value"] == pytest.approx(0.10516768824372247, rel=1e-8)
    assert got["median in A"] == np.median(group(ab, "A"))
    out = capsys.readouterr().out
    assert "Mann-Whitney U test (U = 213.5, exact p-value given the tied values, from R wilcox.test())" in out


def _no_r(monkeypatch):
    from simplydata import _r

    def no_r(*args, **kwargs):
        raise _r.RMissing("no R here")

    monkeypatch.setattr(_r, "r_call", no_r)


def test_mann_whitney_with_ties_without_r(marks, monkeypatch, capsys):
    _no_r(monkeypatch)
    ab = marks[marks["class"].isin(["A", "B"])].reset_index(drop=True)
    got = make_table(ab).compare_averages_of("marks", for_each_group_in="class", based_on="ranks").get_row(0)
    # without R: the normal approximation, R: wilcox.test(marks ~ class, data = ab, exact = FALSE)
    assert got["statistic"] == 213.5
    assert got["p-value"] == pytest.approx(0.106305448775518, rel=1e-8)
    out = capsys.readouterr().out
    assert "Mann-Whitney U test (U = 213.5, normal approximation with continuity correction, because of tied" in out


def test_mann_whitney_exact_without_ties_matches_r():
    data = pd.DataFrame({"g": ["x"] * 5 + ["y"] * 6,
                         "v": [1.1, 2.3, 3.8, 4.0, 5.9, 2.0, 6.5, 7.1, 8.4, 9.9, 10.3]})
    got = row(make_table(data).compare_averages_of("v", for_each_group_in="g", based_on="ranks"))
    # R: wilcox.test(c(1.1, 2.3, 3.8, 4.0, 5.9), c(2.0, 6.5, 7.1, 8.4, 9.9, 10.3))
    assert got["statistic"] == 4
    assert got["p-value"] == pytest.approx(0.051948051948052, rel=1e-10)


def test_kruskal_wallis_matches_r(marks, engine, capsys):
    got = row(make(marks, engine).compare_averages_of("marks", for_each_group_in="class", based_on="ranks"))
    # R: kruskal.test(marks ~ class, data = m)
    assert got["test"] == "Kruskal-Wallis test"
    assert got["statistic"] == pytest.approx(7.5376653944020422, rel=REL)
    assert got["degrees of freedom"] == 2
    assert got["p-value"] == pytest.approx(0.0230789877366583, rel=1e-8)
    assert "based_on=\"ranks\")" in capsys.readouterr().out


def test_kruskal_wallis_small_groups_match_r():
    data = pd.DataFrame({"g": list("xxxxxyyyyzzzzzz"),
                         "v": [10.1, 11.4, 9.8, 12.0, 10.7, 13.2, 12.9, 14.8, 11.9,
                               9.0, 8.7, 10.2, 9.9, 8.1, 9.4]})
    got = row(make_table(data).compare_averages_of("v", for_each_group_in="g", test_method="kruskal-wallis"))
    # R: kruskal.test(list(x, y, z))
    assert got["statistic"] == pytest.approx(10.4025, rel=REL)
    assert got["p-value"] == pytest.approx(0.00550967302325559, rel=1e-8)


# ---------------------------------------------------------------- compare_each_pair
def test_holm_matches_r_p_adjust():
    # R: p.adjust(c(0.01, 0.04, 0.03, 0.2, 0.005), "holm")
    assert _holm([0.01, 0.04, 0.03, 0.2, 0.005]) == pytest.approx([0.040, 0.090, 0.090, 0.200, 0.025])


def test_each_pair_welch_holm_matches_r(marks, engine, capsys):
    result = make(marks, engine).compare_each_pair_of("marks", for_each_group_in="class")
    frame = result._frame.to_pandas()
    assert list(zip(frame["group 1"], frame["group 2"])) == [("A", "B"), ("A", "C"), ("B", "C")]
    # R: pairwise.t.test(m$marks, m$class, pool.sd = FALSE, p.adjust.method = "none")
    assert frame["p-value"].tolist() == pytest.approx([0.12261121580145126, 0.00755147193154552,
                                                       0.250021255346916], rel=1e-8)
    # R: pairwise.t.test(m$marks, m$class, pool.sd = FALSE, p.adjust.method = "holm")
    assert frame["p-value (Holm)"].tolist() == pytest.approx([0.2452224316029025, 0.0226544157946366,
                                                              0.250021255346916], rel=1e-8)
    out = capsys.readouterr().out
    assert "Holm's method" in out and "A vs C" in out and "Holm-adjusted p = 0.023" in out


def _holm_column(result):
    return [result.get_row(i)["p-value (Holm)"] for i in range(len(result))]


def test_each_pair_on_ranks_matches_r(marks, needs_r_4_6):
    result = make_table(marks).compare_each_pair_of("marks", for_each_group_in="class", based_on="ranks")
    # R 4.6.2: pairwise.wilcox.test(m$marks, m$class, p.adjust.method = "holm") (exact with ties since R 4.6.0)
    assert _holm_column(result) == pytest.approx([0.21033537648744477, 0.020661728316050558,
                                                              0.22898216889394477], rel=1e-8)


def test_each_pair_on_ranks_without_r(marks, monkeypatch):
    _no_r(monkeypatch)
    result = make_table(marks).compare_each_pair_of("marks", for_each_group_in="class", based_on="ranks")
    # without R: R pairwise.wilcox.test(m$marks, m$class, p.adjust.method = "holm", exact = FALSE)
    assert _holm_column(result) == pytest.approx([0.2126108975510370, 0.0246143303939027,
                                                              0.22893038037713], rel=1e-8)


def test_each_pair_unequal_groups_matches_r():
    data = pd.DataFrame({"g": list("xxxxxyyyyzzzzzz"),
                         "v": [10.1, 11.4, 9.8, 12.0, 10.7, 13.2, 12.9, 14.8, 11.9,
                               9.0, 8.7, 10.2, 9.9, 8.1, 9.4]})
    frame = make_table(data).compare_each_pair_of("v", for_each_group_in="g")._frame.to_pandas()
    # R: pairwise.t.test(v, g, pool.sd = FALSE, p.adjust.method = "holm")
    assert frame["p-value (Holm)"].tolist() == pytest.approx([0.0306973234457488, 0.0306973234457488,
                                                              0.00764108783563924], rel=1e-8)


# ---------------------------------------------------------------- compare_before_after
def test_paired_t_test_matches_r(marks, engine, capsys):
    w = wide(marks)
    t = make(w, engine)
    before = t._frame.to_pandas().copy()
    got = row(t.compare_before_and_after("Maths", "Science"))
    # R: t.test(w$marks.Science, w$marks.Maths, paired = TRUE)
    assert got["statistic"] == pytest.approx(1.455821935271032, rel=REL)
    assert got["degrees of freedom"] == 17
    assert got["p-value"] == pytest.approx(0.163661440714291, rel=1e-8)
    assert got["average change 95 % CI low"] == pytest.approx(-3.094670734448396, rel=1e-8)
    assert got["average change 95 % CI high"] == pytest.approx(16.872448512226175, rel=1e-8)
    assert got["average change"] == pytest.approx(6.888888888888889)
    scipy = stats.ttest_rel(w["Science"], w["Maths"])
    assert got["p-value"] == pytest.approx(scipy.pvalue)
    assert "paired t-test" in capsys.readouterr().out
    unchanged(t, before)


def _without_r(monkeypatch):
    from simplydata import _r

    def missing(*args, **kwargs):
        raise _r.RMissing("no R here")

    monkeypatch.setattr(_r, "r_call", missing)


def test_signed_rank_paired_matches_r(marks, engine, monkeypatch):
    _without_r(monkeypatch)  # without R: the normal approximation, R's answer before 4.6.0
    got = row(make(wide(marks), engine).compare_before_and_after("Maths", "Science", based_on="ranks"))
    # The changes have ties, so the normal approximation with continuity correction is used.
    # R: wilcox.test(w$marks.Science, w$marks.Maths, paired = TRUE, exact = FALSE)
    assert got["statistic"] == 121
    assert got["p-value"] == pytest.approx(0.12735292104833, rel=1e-8)


def test_signed_rank_paired_with_ties_matches_r_4_6(marks, engine, needs_r_4_6):
    got = row(make(wide(marks), engine).compare_before_and_after("Maths", "Science", based_on="ranks"))
    # 18 changes with ties: R 4.6's exact conditional p-value.
    # R: wilcox.test(w$marks.Science, w$marks.Maths, paired = TRUE): Wilcoxon signed rank exact test
    assert got["statistic"] == 121
    assert got["p-value"] == pytest.approx(0.126861572265625, rel=1e-9)


def test_before_after_skips_rows_with_an_empty_cell(engine, capsys):
    data = pd.DataFrame({"before": [5.0, 6.0, np.nan, 8.0, 7.5, 6.2],
                         "after": [6.1, 6.9, 7.0, np.nan, 8.8, 7.0]})
    got = row(make(data, engine).compare_before_and_after("before", "after"))
    kept = data.dropna()
    assert got["rows"] == 4
    assert got["p-value"] == pytest.approx(stats.ttest_rel(kept["after"], kept["before"]).pvalue)
    assert 'Note: 2 rows with an empty cell in "before" or "after" were skipped.' in capsys.readouterr().out


def test_signed_rank_leaves_out_zero_changes_like_r(capsys, monkeypatch):
    _without_r(monkeypatch)  # without R: zero changes left out, the normal approximation (R before 4.6.0)
    data = pd.DataFrame({"before": [1.0, 2.0, 3.0, 4.0, 5.0, 6.0], "after": [1.0, 3.5, 2.5, 6.0, 8.0, 9.5]})
    got = row(make_table(data).compare_before_and_after("before", "after", based_on="ranks"))
    d = (data["after"] - data["before"]).to_numpy()
    scipy = stats.wilcoxon(d, zero_method="wilcox", correction=True, method="approx")
    assert got["p-value"] == pytest.approx(scipy.pvalue)
    assert "1 rows with no change were left out" in capsys.readouterr().out


def test_signed_rank_with_a_zero_change_matches_r_4_6(capsys, needs_r_4_6):
    data = pd.DataFrame({"before": [1.0, 2.0, 3.0, 4.0, 5.0, 6.0], "after": [1.0, 3.5, 2.5, 6.0, 8.0, 9.5]})
    got = row(make_table(data).compare_before_and_after("before", "after", based_on="ranks"))
    # R: wilcox.test(after, before, paired = TRUE): Wilcoxon signed rank exact test, V = 18, p-value = 0.125
    assert (got["statistic"], got["p-value"]) == pytest.approx((18, 0.125), rel=1e-9)
    assert "1 rows with no change were ranked with the others and then left out" in capsys.readouterr().out


# ---------------------------------------------------------------- compare_average_to
def test_one_sample_t_test_matches_r(marks, engine, capsys):
    got = row(make(marks, engine).compare_average_to("marks", 60))
    # R: t.test(m$marks, mu = 60)
    assert got["statistic"] == pytest.approx(2.3997521795531536, rel=REL)
    assert got["degrees of freedom"] == 53
    assert got["p-value"] == pytest.approx(0.0199527762801669, rel=1e-8)
    assert got["average 95 % CI low"] == pytest.approx(60.8057285596217696, rel=1e-10)
    assert got["average 95 % CI high"] == pytest.approx(69.0090862551930400, rel=1e-10)
    out = capsys.readouterr().out
    assert "4.91 higher than 60 " in out and "If the average were truly 60, a difference this big or bigger would turn up in about 2 of 100 studies" in out


def test_one_sample_signed_rank_matches_r(marks, engine):
    got = row(make(marks, engine).compare_average_to("marks", 60, based_on="ranks"))
    # R: wilcox.test(m$marks, mu = 60)        (ties, so R uses the normal approximation too)
    assert got["statistic"] == 1009.5
    assert got["p-value"] == pytest.approx(2.17090135520022e-02, rel=1e-8)


def test_one_sample_signed_rank_exact_matches_r():
    data = pd.DataFrame({"x": [1.5, -0.3, 2.2, 0.8, 3.1, -1.4, 2.7]})
    got = row(make_table(data).compare_average_to("x", 0, based_on="ranks"))
    # R: wilcox.test(c(1.5, -0.3, 2.2, 0.8, 3.1, -1.4, 2.7), mu = 0)
    assert got["statistic"] == 24
    assert got["p-value"] == pytest.approx(0.109375, rel=1e-12)


# ---------------------------------------------------------------- compare_counts
def with_result(marks):
    out = marks.copy()
    out["result"] = np.where(out["marks"] >= 60, "60 or more", "below 60")
    return out


def test_chi_square_matches_r(marks, engine, capsys):
    t = make(with_result(marks), engine)
    got = row(t.compare_counts_of("result", for_each_group_in="class"))
    # R: chisq.test(table(m$result, m$class))
    assert got["statistic"] == pytest.approx(4.207792207792208, rel=REL)
    assert got["degrees of freedom"] == 2
    assert got["p-value"] == pytest.approx(0.121980253501261, rel=1e-8)
    observed = np.array([[14, 11, 8], [4, 7, 10]])
    assert got["effect size"] == pytest.approx(association(observed, method="cramer"))
    assert got["rows"] == 54
    out = capsys.readouterr().out
    assert "Yates" not in out and "below 5" not in out  # no small-count note


def test_chi_square_two_by_two_uses_yates_like_r(marks, engine, capsys):
    data = with_result(marks)
    data["class A"] = np.where(data["class"] == "A", "yes", "no")
    got = row(make(data, engine).compare_counts_of("result", for_each_group_in="class A"))
    # R: chisq.test(table(m$result, m$class == "A"))      (correct = TRUE is the default)
    assert got["statistic"] == pytest.approx(2.191558441558442, rel=REL)
    assert got["p-value"] == pytest.approx(0.138768846789353, rel=1e-8)
    assert "Yates' continuity correction" in capsys.readouterr().out
    # Cramer's V uses the chi-square without the correction
    observed = np.array([[19, 14], [17, 4]])
    assert got["effect size"] == pytest.approx(association(observed, method="cramer", correction=False))
    fisher = row(make(data, engine).compare_counts_of("result", for_each_group_in="class A", test_method="fisher"))
    # R: fisher.test(table(m$result, m$class == "A"))
    assert fisher["p-value"] == pytest.approx(0.137562740161948, rel=1e-8)
    assert fisher["test"] == "Fisher's exact test"


def test_small_counts_note_suggests_fisher_and_never_switches(engine, capsys):
    data = pd.DataFrame({"a": ["x"] * 4 + ["y"] * 5, "b": ["p", "p", "p", "q", "p", "q", "q", "q", "q"]})
    got = row(make(data, engine).compare_counts_of("a", for_each_group_in="b"))
    # R: chisq.test(matrix(c(3, 1, 1, 4), 2))
    assert got["test"] == "chi-square test of independence"
    assert got["statistic"] == pytest.approx(0.950625, rel=REL)
    assert got["p-value"] == pytest.approx(0.329560259960621, rel=1e-8)
    out = capsys.readouterr().out
    assert "expected counts are below 5" in out and 'test_method="fisher"' in out
    fisher = row(make(data, engine).compare_counts_of("a", for_each_group_in="b", test_method="fisher"))
    # R: fisher.test(matrix(c(3, 1, 1, 4), 2))
    assert fisher["p-value"] == pytest.approx(0.206349206349207, rel=1e-8)
    assert "below 5" not in capsys.readouterr().out


def test_fisher_on_a_bigger_table_uses_seeded_random_tables(marks, capsys):
    # S1: Fisher on tables bigger than 2 x 2 gives its p-value from 100,000 seeded random tables (SciPy);
    # its agreement with R fisher.test() is checked in test_s1_part_a2.py
    make_table(with_result(marks)).compare_counts_of("result", for_each_group_in="class", test_method="fisher")
    assert "100,000 random tables" in capsys.readouterr().out


# ---------------------------------------------------------------- fit_line (was fit_straight_line)
def test_straight_line_matches_r_lm(marks, engine, capsys):
    got = by_term(make(marks, engine).fit_line(x="hours", y="marks"))
    slope, intercept = got["hours"], got["(intercept)"]  # one row per term (reflex names #2)
    # R: fit <- lm(marks ~ hours, data = m); summary(fit)$coefficients; confint(fit)
    assert slope["estimate"] == pytest.approx(5.20319382959493, rel=1e-12)
    assert intercept["estimate"] == pytest.approx(37.16667586036332, rel=1e-12)
    assert slope["standard error"] == pytest.approx(0.482463745779896, rel=1e-10)
    assert intercept["standard error"] == pytest.approx(2.816614795937894, rel=1e-10)
    assert slope["statistic"] == pytest.approx(10.7846317471669, rel=1e-10)
    assert slope["p-value"] == pytest.approx(7.17654229238716e-15, rel=1e-6)
    assert slope["95 % CI low"] == pytest.approx(4.23505949556761, rel=1e-10)
    assert slope["95 % CI high"] == pytest.approx(6.17132816362226, rel=1e-10)
    assert intercept["95 % CI low"] == pytest.approx(31.51472477900506, rel=1e-10)
    assert slope["R squared"] == pytest.approx(0.691043129867498, rel=1e-10)
    assert slope["rows"] == 54
    out = capsys.readouterr().out
    assert '"marks" goes up by 5.20 for each 1 more "hours" (95 % CI 4.24 to 6.17)' in out
    assert ("If there were truly no slope, a slope this steep or steeper would turn up in fewer than 1 in 10,000 studies "
            "like this one (p < 0.0001).") in out and "about 69 %" in out


# ---------------------------------------------------------------- fit_formula
def growth_applia(engine):
    t = make(example_frame("growth"), engine)
    t.keep_rows_where("country", is_equal_to="Applia")
    return t


def test_fit_formula_matches_r_nls(engine, capsys):
    t = growth_applia(engine)
    got = by_term(t.fit_formula("population = a * exp(b * (year - 2000))", start={"a": 10, "b": 0.01}))
    # R: nls(population ~ a * exp(b * (year - 2000)), data = subset(g, country == "Applia"),
    #        start = list(a = 10, b = 0.01))
    assert got["a"]["estimate"] == pytest.approx(11.9771183381250896, rel=1e-6)
    assert got["b"]["estimate"] == pytest.approx(0.0297361849443211, rel=1e-6)
    assert got["a"]["standard error"] == pytest.approx(0.078701859505909202, rel=1e-4)
    assert got["b"]["standard error"] == pytest.approx(0.000391979899616625, rel=1e-4)
    assert got["a"]["rows"] == 13
    out = capsys.readouterr().out
    assert "Values found: a, b. Data: year." in out and "rough guide" in out


def test_fit_formula_default_start_works_on_the_example(engine):
    got = by_term(growth_applia(engine).fit_formula("population = a * exp(b * (year - 2000))"))
    assert got["a"]["estimate"] == pytest.approx(11.9771183381250896, rel=1e-6)


def test_fit_formula_straight_line_equals_fit_line(marks, engine, capsys):
    t = make(marks, engine)
    line = by_term(t.fit_line(x="hours", y="marks"))
    curve = by_term(t.fit_formula("marks = a * hours + b"))
    assert curve["a"]["estimate"] == pytest.approx(line["hours"]["estimate"], rel=1e-6)
    assert curve["b"]["estimate"] == pytest.approx(line["(intercept)"]["estimate"], rel=1e-6)
    assert curve["a"]["standard error"] == pytest.approx(line["hours"]["standard error"], rel=1e-5)
    assert curve["a"]["R squared"] == pytest.approx(line["hours"]["R squared"], rel=1e-8)


def test_fit_formula_matches_scipy_curve_fit(marks):
    from scipy.optimize import curve_fit

    got = by_term(make_table(marks).fit_formula("marks = top - k / hours", start={"top": 80, "k": 10}))
    x, y = marks["hours"].to_numpy(float), marks["marks"].to_numpy(float)
    found, cov = curve_fit(lambda x, top, k: top - k / x, x, y, p0=[80, 10])
    assert got["top"]["estimate"] == pytest.approx(found[0], rel=1e-6)
    assert got["k"]["standard error"] == pytest.approx(math.sqrt(cov[1, 1]), rel=1e-4)


@pytest.mark.parametrize("formula, message", [
    ("a * hours + b", "one = sign"),
    ("marks == a * hours", "one = sign"),
    ("marks = a * hourz + b", 'Did you mean the column "hours"'),
    ("marks = a * sine(hours)", "not allowed in a formula to fit"),
    ("marks = a + b", "no column in it"),
    ("marks = 2 * hours", "no value to find"),
    ("marks = a * hours ^ 2", "use \\*\\*"),
    ("marks = a * hours // 2", "not allowed in a formula to fit"),
    ("marks = __import__('os')", "not allowed"),
    ("nothing = a * hours", 'Column "nothing" not found'),
])
def test_fit_formula_friendly_errors(marks, formula, message):
    with pytest.raises(SimplydataError, match=message):
        make_table(marks).fit_formula(formula)


def test_fit_formula_failed_fit_is_explained(marks):
    t = make_table(sdata.get_example("growth"))
    with pytest.raises(SimplydataError, match="impossible numbers"):
        t.fit_formula("population = a * exp(b * year)")
    with pytest.raises(SimplydataError, match="not in the formula"):
        make_table(marks).fit_formula("marks = a * hours", start={"c": 1})


# ---------------------------------------------------------------- assumption notes
def test_skewed_small_group_gets_a_note_suggesting_ranks(capsys):
    data = pd.DataFrame({"g": ["a"] * 10 + ["b"] * 10,
                         "v": [1, 1, 1, 1, 1, 1, 1, 2, 2, 40] + list(range(10, 20))})
    p = stats.shapiro(data["v"][:10]).pvalue
    assert p < 0.05
    result = row(make_table(data).compare_averages_of("v", for_each_group_in="g"))
    out = capsys.readouterr().out
    assert f'the values in group "a" don\'t look bell-shaped (Shapiro-Wilk' in out
    assert 'a safer test here: based_on="ranks"' in out
    assert result["test"] == "Welch's t-test"  # never switched


def test_skewed_large_group_note_explains_central_limit_theorem(capsys):
    rng = np.random.default_rng(3)
    data = pd.DataFrame({"g": ["a"] * 200 + ["b"] * 200,
                         "v": np.concatenate([rng.exponential(1, 200), rng.exponential(1.3, 200)])})
    make_table(data).compare_averages_of("v", for_each_group_in="g")
    out = capsys.readouterr().out
    assert "central limit theorem" in out and "based_on=" not in out


def test_tiny_group_note_and_error(capsys):
    data = pd.DataFrame({"g": ["a", "a", "b", "b", "b"], "v": [1.0, 2.0, 3.0, 4.5, 5.0]})
    make_table(data).compare_averages_of("v", for_each_group_in="g")
    assert 'group "a" has only 2 values: too few to check' in capsys.readouterr().out
    single = pd.DataFrame({"g": ["a", "b", "b"], "v": [1.0, 3.0, 4.0]})
    with pytest.raises(SimplydataError, match="at least 2 values in each group"):
        make_table(single).compare_averages_of("v", for_each_group_in="g")


# Student's sleep data, R datasets::sleep: extra hours of sleep on drug 1 and drug 2, the same 10 patients
SLEEP_1 = [0.7, -1.6, -0.2, -1.2, -0.1, 3.4, 3.7, 0.8, 0.0, 2.0]
SLEEP_2 = [1.9, 0.8, 1.1, 0.1, -0.1, 4.4, 5.5, 1.6, 4.6, 3.4]


def test_bell_shape_note_names_each_word_once(capsys):
    # R: shapiro.test(sleep$extra[11:20] - sleep$extra[1:10])$p.value 0.03334406 (the reliability study found
    #    "the changes in the changes don't look bell-shaped")
    make_table(pd.DataFrame({"drug 1": SLEEP_1, "drug 2": SLEEP_2})).compare_before_and_after("drug 1", "drug 2")
    out = capsys.readouterr().out
    assert ("Note: the changes don't look bell-shaped (Shapiro-Wilk p = 0.033); a safer test here: "
            'based_on="ranks".') in out
    assert "the changes in the changes" not in out
    skewed = pd.DataFrame({"x": [1, 1, 1, 1, 1, 1, 1, 2, 9, 30.0]})
    make_table(skewed).compare_average_to("x", 0)
    out = capsys.readouterr().out
    assert ("Note: the values of \"x\" don't look bell-shaped (Shapiro-Wilk p < 0.0001); a safer test here: "
            'based_on="ranks".') in out
    curve = pd.DataFrame({"x": np.arange(12.0), "y": [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 30.0]})
    make_table(curve).fit_line("x", "y")
    out = capsys.readouterr().out
    assert "Note: the distances from the line don't look bell-shaped (Shapiro-Wilk" in out
    assert "in the line" not in out
    make_table(curve).explain("y", using="x")
    out = capsys.readouterr().out
    assert "Note: the residuals (distances from the model) don't look bell-shaped (Shapiro-Wilk" in out
    assert "in this model" not in out


def test_too_few_changes_note(capsys):
    make_table(pd.DataFrame({"a": [1.0, 2.0], "b": [2.0, 4.5]})).compare_before_and_after("a", "b")
    assert "Note: there are only 2 changes: too few to check whether they are bell-shaped." in capsys.readouterr().out


def test_ranks_give_no_bell_shape_note(capsys):
    data = pd.DataFrame({"g": ["a"] * 10 + ["b"] * 10,
                         "v": [1, 1, 1, 1, 1, 1, 1, 2, 2, 40] + list(range(10, 20))})
    make_table(data).compare_averages_of("v", for_each_group_in="g", based_on="ranks")
    assert "bell-shaped (Shapiro" not in capsys.readouterr().out


# ---------------------------------------------------------------- empty cells, engines, saving
def test_empty_cells_skipped_with_a_note(engine, capsys):
    data = pd.DataFrame({"g": ["a", "a", "a", None, "b", "b", "b"],
                         "v": [1.0, np.nan, 3.0, 4.0, 5.0, 6.5, 7.0]})
    got = row(make(data, engine).compare_averages_of("v", for_each_group_in="g"))
    assert got["count in a"] == 2 and got["count in b"] == 3
    assert got["p-value"] == pytest.approx(stats.ttest_ind([1.0, 3.0], [5.0, 6.5, 7.0], equal_var=False).pvalue)
    assert 'Note: 2 rows with an empty cell in "v" or "g" were skipped.' in capsys.readouterr().out


def test_result_is_a_table_on_the_same_engine_and_can_be_saved(marks, engine, tmp_path):
    result = make(marks, engine).compare_averages_of("marks", for_each_group_in="class")
    assert getattr(result, "_is_simplydata_table", False)
    assert result._engine == ("Polars" if engine == "polars" else "pandas")
    result.save(tmp_path / "test.csv")
    back = pd.read_csv(tmp_path / "test.csv")
    assert back["p-value"].iloc[0] == pytest.approx(0.0276731022463206, rel=1e-8)


def test_numbers_are_written_plainly():
    assert _num(0.0967) == "0.0967"
    assert _num(71.8333) == "71.8"
    assert _num(1234.5) == "1234"
    assert _num(-2.143) == "-2.14"
    assert _num(0.000392) == "0.000392"
    assert _num(0) == "0"


# ---------------------------------------------------------------- friendly errors
@pytest.mark.parametrize("call, message", [
    (lambda t: t.compare_averages_of("marks", for_each_group_in="class", based_on="median"), 'based_on="median"'),
    (lambda t: t.compare_averages_of("marks", for_each_group_in="class", test_method="welsh"), 'Did you mean test_method="welch"'),
    (lambda t: t.compare_averages_of("marks", for_each_group_in="class", test_method="welch"), "compares exactly 2 groups"),
    (lambda t: t.compare_averages_of("marks", for_each_group_in="class", based_on="ranks", test_method="welch"), "Use one of them"),
    (lambda t: t.compare_averages_of("name", for_each_group_in="class"), "needs a column of numbers"),
    (lambda t: t.compare_averages_of("marks", for_each_group_in="marks"), "cannot be both"),
    (lambda t: t.compare_averages_of("marks", for_each_group_in="klass"), 'Did you mean "class"'),
    (lambda t: t.compare_averages_of("marks"), "for_each_group_in= as a column name"),
    (lambda t: t.compare_averages_of("marks", grouping="class"), "has no option called grouping="),
    (lambda t: t.compare_average_to("marks", "60"), "needs a number"),
    (lambda t: t.compare_before_and_after("marks", "marks"), "two different columns"),
    (lambda t: t.compare_counts_of("subject", for_each_group_in="class", test_method="g-test"), 'test_method="g-test"'),
    (lambda t: t.fit_line(x="hours", y="hours"), "two different columns"),
])
def test_friendly_errors(marks, call, message):
    with pytest.raises(SimplydataError, match=message):
        call(make_table(marks))


def test_one_group_only_is_explained(marks):
    t = make_table(marks)
    t.keep_rows_where("class", is_equal_to="A")
    with pytest.raises(SimplydataError, match='at least 2 groups in "class"; it found only "A"'):
        t.compare_averages_of("marks", for_each_group_in="class")


def test_all_values_the_same_is_explained():
    data = pd.DataFrame({"g": ["a", "a", "b", "b"], "v": [1.0, 1.0, 2.0, 2.0]})
    with pytest.raises(SimplydataError, match="Every value is the same"):
        make_table(data).compare_averages_of("v", for_each_group_in="g")


# ---------------------------------------------------------------- final check, 2026-12-30: these fail on 365a97a
# (three guard what was right and must stay: small real spreads, no group named that is still there, the advice works)
def _groups_of(engine, **values):
    """A table with a column "g" (the names) and a column "v" (their values)."""
    return make(pd.DataFrame({"g": [name for name, v in values.items() for _ in v],
                              "v": [x for v in values.values() for x in v]}), engine)


@pytest.mark.parametrize("before", [["yes", "no", "yes", "no", "yes"], [True, False, True, False, True],
                                    [1, 0, 1, 0, 1]])
def test_mcnemar_stops_when_no_row_changed(before, engine):
    # R: mcnemar.test(matrix(c(3, 0, 0, 2), 2)) gives NaN for the statistic and the p-value (it was infinite, p = 0)
    table = make(pd.DataFrame({"before": before, "after": before}), engine)
    with pytest.raises(SimplydataError, match="no change to test"):
        table.compare_before_and_after("before", "after")


def test_mcnemar_makes_no_correction_when_the_changes_balance(engine):
    # R: mcnemar.test(matrix(c(8, 5, 5, 8), 2)): 0, p = 1; matrix(c(8, 5, 9, 8), 2): (|5 - 9| - 1)^2 / 14
    def changes(down, up):
        before = ["yes"] * (8 + down) + ["no"] * (8 + up)
        after = ["yes"] * 8 + ["no"] * down + ["no"] * 8 + ["yes"] * up
        return make(pd.DataFrame({"b": before, "a": after}), engine).compare_before_and_after("b", "a").as_pandas()

    got = changes(5, 5)
    assert (got["statistic"][0], got["p-value"][0]) == (0, 1)
    got = changes(5, 9)
    assert got["statistic"][0] == pytest.approx(9 / 14, rel=REL)
    assert got["p-value"][0] == pytest.approx(stats.chi2.sf(9 / 14, 1), rel=REL)


def test_values_that_are_all_the_same_decimal_stop(engine):
    # R t.test(rep(0.1, 3), rep(0.2, 3)) stops: "data are essentially constant"; oneway.test() gives NaN
    two = _groups_of(engine, a=[0.1] * 3, b=[0.2] * 3)
    three = _groups_of(engine, a=[0.1] * 3, b=[0.2] * 3, c=[0.7] * 3)
    for call in (lambda: two.compare_averages_of("v", for_each_group_in="g"),
                 lambda: two.compare_averages_of("v", for_each_group_in="g", test_method="student"),
                 lambda: two.compare_each_pair_of("v", for_each_group_in="g"),
                 lambda: two.compare_averages_of("v", for_each_group_in="g", test_method="yuen"),  # R WRS2::yuen: NaN
                 lambda: three.compare_averages_of("v", for_each_group_in="g"),
                 lambda: three.compare_averages_of("v", for_each_group_in="g", test_method="anova"),
                 lambda: three.compare_each_pair_of("v", for_each_group_in="g", test_method="tukey"),
                 lambda: three.compare_spreads_of("v", for_each_group_in="g"),
                 lambda: make(pd.DataFrame({"v": [0.1] * 3}), engine).compare_average_to("v", 0.2)):
        with pytest.raises(SimplydataError, match="(is|are all) the same"):
            call()


def test_changes_that_differ_only_by_rounding_stop_as_in_r(engine):
    # R: b <- c(1.1, 2.2, 3.3, 4.4, 5.7); t.test(b + 0.1, b, paired = TRUE) stops: "data are essentially constant"
    before = np.array([1.1, 2.2, 3.3, 4.4, 5.7])
    wide = make(pd.DataFrame({"b": before, "a": before + 0.1}), engine)
    with pytest.raises(SimplydataError, match="essentially constant"):
        wide.compare_before_and_after("b", "a")
    long = make(pd.DataFrame({"who": list(range(5)) * 2, "g": ["b"] * 5 + ["a"] * 5,
                              "v": np.r_[before, before + 0.1]}), engine)
    with pytest.raises(SimplydataError, match="essentially constant"):
        long.compare_each_pair_of("v", for_each_group_in="g", matched_by="who")
    whole = make(pd.DataFrame({"who": [1, 2, 3] * 2, "g": ["b"] * 3 + ["a"] * 3, "v": [1, 2, 3, 2, 3, 4]}), engine)
    with pytest.raises(SimplydataError, match="is the same"):  # R pairwise.t.test(paired = TRUE) stops too
        whole.compare_each_pair_of("v", for_each_group_in="g", matched_by="who")


def test_small_real_spreads_still_get_scipys_numbers(engine):
    a, b = [1000.0, 1000.0001, 1000.0002], [1000.0003, 1000.0004, 1000.0006]
    got = _groups_of(engine, a=a, b=b).compare_averages_of("v", for_each_group_in="g").as_pandas()
    want = stats.ttest_ind(a, b, equal_var=False)
    assert got["statistic"][0] == want.statistic and got["p-value"][0] == want.pvalue


@pytest.mark.parametrize("size, word", [(1e200, "too big"), (1e-170, "too close to 0")])
def test_numbers_whose_squares_do_not_fit_stop(size, word, engine):
    # R t.test(): t = 0, df = NaN, p = NA for the big ones; "data are essentially constant" for the small ones
    a, b = [v * size for v in (1.0, 2.0, 3.0, 4.0)], [v * size for v in (5.0, 6.0, 7.0, 9.0)]
    table = _groups_of(engine, a=a, b=b)
    for call in (lambda: table.compare_averages_of("v", for_each_group_in="g"),
                 lambda: table.compare_each_pair_of("v", for_each_group_in="g"),
                 lambda: make(pd.DataFrame({"v": a}), engine).compare_average_to("v", 0)):
        with pytest.raises(SimplydataError, match=word):
            call()


def test_a_category_with_no_rows_is_named_and_the_count_is_unchanged(engine, capsys):
    names = ["x", "y", "z"]
    if engine == "polars":
        pl = pytest.importorskip("polars")
        table = make_table(pl.DataFrame({"c": pl.Series(["x"] * 5 + ["y"] * 7, dtype=pl.Enum(names))}))
    else:
        table = make_table(pd.DataFrame({"c": pd.Categorical(["x"] * 5 + ["y"] * 7, categories=names)}))
    got = table.compare_counts_to("c").as_pandas()
    said = capsys.readouterr().out
    assert got["statistic"][0] == pytest.approx(1 / 3, rel=REL)  # as before: 5 and 7 against 6 and 6
    assert '"z" is among the categories of "c" but has 0 rows, so it is not counted here' in said
    # as the note says; R: chisq.test(table(factor(x, levels = c("x", "y", "z")))) gives 6.5, df = 2, p = 0.03877
    got = table.compare_counts_to("c", expected={n: 1 / 3 for n in names}).as_pandas()
    assert got["statistic"][0] == pytest.approx(6.5, rel=REL)
    assert "is among the categories" not in capsys.readouterr().out


@pytest.mark.parametrize("call", [
    lambda t: t.compare_averages_of("v", for_each_group_in="g"),
    lambda t: t.compare_each_pair_of("v", for_each_group_in="g"),
    lambda t: t.compare_each_pair_of("v", for_each_group_in="g", matched_by="who"),
    lambda t: t.compare_each_pair_of("yn", for_each_group_in="g", based_on="percents", value="yes"),
    lambda t: t.compare_spreads_of("v", for_each_group_in="g"),
    lambda t: t.compare_counts_of("yn", for_each_group_in="g"),
    lambda t: t.compare_risks("yn", for_each_group_in="g"),
    lambda t: t.compare_rates("events", time="days", for_each_group_in="g"),
    lambda t: t.compare_survival(time="days", event="event", for_each_group_in="g"),
    lambda t: t.compare_averages_of(["v", "w"], for_each_group_in="g"),
    lambda t: t.explain_survival(time="days", event="event", using=["g"]),
    lambda t: t.fit_line("v", "w", for_each_group_in="g"),
    lambda t: t.explain("v", using=["g"])], ids=["averages", "pairs", "matched pairs", "percents", "spreads", "counts",
                                                 "risks", "rates", "survival", "manova", "cox", "lines", "explain"])
def test_a_group_that_loses_every_row_is_named(call, engine, capsys):
    gone = [None] * 4
    table = make(pd.DataFrame({
        "g": ["A"] * 4 + ["B"] * 4 + ["C"] * 4, "who": list(range(4)) * 3, "v": [1, 2, 3, 4, 3, 4, 5, 7] + gone,
        "w": [2, 1, 4, 3, 7, 3, 5, 6, 1, 2, 3, 4], "yn": ["yes", "no", "yes", "no", "yes", "yes", "no", "yes"] + gone,
        "events": [1, 2, 0, 1, 3, 1, 0, 4] + gone, "event": [1, 1, 0, 1, 1, 1, 0, 1] + gone,
        "days": [float(d) for d in range(1, 13)]}), engine)
    call(table)
    assert 'every row of "C" in "g" has an empty cell, so that group is not in this answer' in capsys.readouterr().out


def test_a_note_about_skipped_rows_names_no_group_that_is_still_there(engine, capsys):
    _groups_of(engine, A=[1, 2, 3, None], B=[3, 4, 5, 7]).compare_averages_of("v", for_each_group_in="g")
    said = capsys.readouterr().out
    assert "1 row with an empty cell" in said and "not in this answer" not in said


def _one_as_number_and_text(extra=()):
    """Groups 1 (a number), "1" (text) and more, 6 rows each: only a pandas column can hold them."""
    rng = np.random.default_rng(1)
    names = [1, "1", *extra]
    return make_table(pd.DataFrame({"g": pd.Series([n for n in names for _ in range(6)], dtype=object),
                                    "v": np.concatenate([rng.normal(5 * i, 1, 6) for i in range(len(names))]),
                                    "w": rng.normal(size=6 * len(names)), "b": ["a", "b"] * (3 * len(names)),
                                    "days": np.arange(1.0, 6 * len(names) + 1), "event": [1, 1, 0] * (2 * len(names)),
                                    "who": list(range(6)) * len(names)}))


@pytest.mark.parametrize("call", [
    lambda t: t.compare_averages_of("v", for_each_group_in="g"),
    lambda t: t.compare_averages_of("v", for_each_group_in="g", based_on="ranks"),
    lambda t: t.compare_averages_of(["v", "w"], for_each_group_in="g"),
    lambda t: t.compare_spreads_of(["v", "w"], for_each_group_in="g"),
    lambda t: t.compare_counts_to("g"),
    lambda t: t.compare_survival(time="days", event="event", for_each_group_in="g"),
    lambda t: t.compare_survival(time="days", event="event", for_each_group_in="b", allowing_for="g"),
    lambda t: t.explain_survival(time="days", event="event", using=["g"]),
    lambda t: t.explain("v", using=["w"], grouped_by="g"),
    lambda t: t.explain("v", using=["w"], robust_errors="g"),
    lambda t: t.explain("v", using=["g", "b"], table_of_tests="type 2"),
    lambda t: t.compare_counts_of("b", for_each_group_in=["g", "event"]),
    lambda t: t.compare_counts_of("g", for_each_group_in="b"),
    lambda t: t.compare_counts_of("event", for_each_group_in="g", test_method="bayesian"),
    lambda t: t.compare_each_pair_of("v", for_each_group_in="g", matched_by="who", based_on="averages"),
    lambda t: t.explain("g", using=["w"], outcome="groups"),
    lambda t: t.keep_first_rows(12).explain("g", using=["w"], outcome="yes or no"),
    lambda t: t.explain("v", using=["w"], spread_changes_with="g"),
    lambda t: t.compare_balanced_groups_of("v", for_each_group_in="b", allowing_for=["g"])],
    ids=["averages", "ranks", "manova", "box m", "counts to", "survival", "strata", "cox", "mixed model", "robust errors",
         "table of tests", "loglinear",
         "counts", "counts bayesian", "matched pairs", "outcome groups", "outcome yes or no", "spread",
         "balanced groups"])
def test_groups_that_are_written_the_same_way_stop(call):
    with pytest.raises(SimplydataError, match="written the same way"):
        call(_one_as_number_and_text(extra=["x"]))


def test_the_advice_about_groups_written_the_same_way_works():
    table = _one_as_number_and_text(extra=["x"])
    table.turn_into_text("g")
    assert table.compare_averages_of("v", for_each_group_in="g").as_pandas()["count in 1"][0] == 12


def test_an_infinite_value_stops_with_advice(engine):
    # R: cor.test() and shapiro.test() give NaN, manova() stops ("NA/NaN/Inf in 'y'")
    rows = pd.DataFrame({"g": ["a"] * 5 + ["b"] * 5, "v": [1, 2, 3, 4, np.inf, 3, 5, 4, 7, 6.0],
                         "w": [3, 1, 4, 1, 5, 9, 2, 6, 5, 3.0], "z": [2, 7, 1, 8, 2, 8, 1, 8, 2, 8.0]})
    for call in (lambda t: t.find_correlation_between("v", "w"), lambda t: t.find_correlation_between("v", "w", "z"),
                 lambda t: t.compare_averages_of(["v", "w"], for_each_group_in="g"),
                 lambda t: t.compare_spreads_of(["v", "w"], for_each_group_in="g"),
                 lambda t: t.find_correlation_between(["v", "w"], ["z"]), lambda t: t.compare_shape_to("v"),
                 lambda t: t.compare_spreads_of("v", for_each_group_in="g")):
        with pytest.raises(SimplydataError, match="infinite value"):
            call(make(rows, engine))


def test_kruskal_wallis_on_equal_values_stops_with_advice(engine):
    # R: kruskal.test(rep(5, 12), rep(1:3, each = 4)) gives NaN
    table = _groups_of(engine, a=[5] * 4, b=[5] * 4, c=[5] * 4)
    with pytest.raises(SimplydataError, match='Every value of "v" is the same'):
        table.compare_averages_of("v", for_each_group_in="g", based_on="ranks")


def test_canonical_correlation_of_columns_that_repeat_stops_with_advice(engine):
    a, b = [3, 1, 4, 1, 5, 9, 2, 6], [2, 7, 1, 8, 2, 8, 1, 8]
    table = make(pd.DataFrame({"a": a, "twice": [2 * v for v in a], "same": [1] * 8, "b": b}), engine)
    with pytest.raises(SimplydataError, match='"a" and "twice", one column can be made exactly'):
        table.find_correlation_between(["a", "twice"], ["b"])
    with pytest.raises(SimplydataError, match='Every value of "same" is the same'):
        table.find_correlation_between(["a"], ["b", "same"])


def test_the_example_of_the_manova_message_runs():
    import re

    with pytest.raises(SimplydataError) as error:
        sdata.get_example("marks").compare_averages_of(["marks", "marks"], for_each_group_in="class")
    name, call = re.search(r'sdata.get_example\("(\w+)"\)\s+(table\.compare.+)', str(error.value)).groups()
    assert eval(call, {"table": sdata.get_example(name)}).as_pandas()["p-value"].notna().any()


def test_equal_averages_are_called_the_same(engine, capsys):
    table = _groups_of(engine, A=[1, 2, 3, 4], B=[4, 3, 2, 1])
    table.compare_averages_of("v", for_each_group_in="g")
    table.compare_each_pair_of("v", for_each_group_in="g")
    table.compare_each_pair_of("v", for_each_group_in="g", test_method="tukey")
    make(pd.DataFrame({"b": [1, 2, 3], "a": [2, 1, 3]}), engine).compare_before_and_after("b", "a")
    table.compare_average_to("v", 2.5)
    said = capsys.readouterr().out
    assert "is 0 lower" not in said and "is 0 higher" not in said
    assert "2.50 in A and 2.50 in B: the two averages are the same (95 % CI" in said
    assert said.count("A vs B: the averages are the same") == 2
    assert 'On average "a" and "b" are the same (95 % CI' in said
    assert 'The average "v" is 2.50, the same as 2.5 (95 % CI' in said


def test_a_value_written_another_way_is_pointed_out(engine, capsys):
    table = make(pd.DataFrame({"passed": ["yes"] * 5 + ["Yes"] * 5 + ["no"] * 5}), engine)
    got = table.compare_percent_to("passed", value="yes", percent=50).as_pandas()
    said = capsys.readouterr().out
    assert got["matching rows"][0] == 5  # the value asked for, as before
    assert "5 rows hold 'Yes', written another way than 'yes', and are not counted as 'yes'" in said
    assert 'table.turn_into_lowercase("passed")' in said


def test_an_interval_that_does_not_hold_the_effect_size_is_explained(engine, capsys, needs_r):
    # R 4.6.2, effectsize 1.0.3, two-sided intervals. omega_squared(aov(y ~ g)): 0.00305, CI 0 to 0, because the
    # interval is made from omega-squared itself; its F is below the 2.5 % point of F(3, 28), so ncp is set to 0.
    # rank_epsilon_squared(1:12, rep(1:3, each = 4)) after set.seed(1): 0.895105, CI 0.901408 to 0.941084 (bootstrap)
    y = [64, 64, 67, 82, 55, 73, 84, 71, 84, 88, 75, 74, 46, 46, 64, 66,
         69, 70, 52, 48, 52, 48, 49, 77, 41, 87, 78, 67, 85, 55, 76, 40]
    got = row(make({"y": y, "g": list(np.repeat(list("abcd"), 8))}, engine).compare_averages_of(
        "y", for_each_group_in="g", test_method="anova"))
    assert got["effect size"] == pytest.approx(0.00305, abs=5e-6)
    assert got["effect size 95 % CI low"] == got["effect size 95 % CI high"] == 0
    out = capsys.readouterr().out
    assert "does not hold the value of omega-squared" in out and "not a sign of precision" in out

    got = row(make({"y": list(range(1, 13)), "g": list(np.repeat(list("abc"), 4))}, engine).compare_averages_of(
        "y", for_each_group_in="g", based_on="ranks"))
    assert got["effect size"] == pytest.approx(0.895104895104895)
    assert got["effect size 95 % CI low"] > got["effect size"]
    out = capsys.readouterr().out
    assert "does not hold the value of epsilon-squared" in out and "not a sign of precision" in out

    # an interval that holds its value: no such note
    make({"y": list(range(12)), "g": ["a", "b", "c"] * 4}, engine).compare_averages_of(
        "y", for_each_group_in="g", based_on="ranks")
    assert "does not hold" not in capsys.readouterr().out


def test_groups_of_one_value_each_give_epsilon_squared_without_an_interval(engine, capsys, needs_r):
    # R effectsize::rank_epsilon_squared(y ~ factor(g), ci = 0.95) stops here: every bootstrap sample is the same.
    # With ci = NULL it gives 1. kruskal.test(): 11, df 2, p = exp(-5.5).
    t = make({"y": [1] * 4 + [2] * 4 + [3] * 4, "g": ["a"] * 4 + ["b"] * 4 + ["c"] * 4}, engine)
    got = row(t.compare_averages_of("y", for_each_group_in="g", based_on="ranks"))
    assert got["statistic"] == pytest.approx(11) and got["p-value"] == pytest.approx(np.exp(-5.5))
    assert got["effect size"] == pytest.approx(1) and np.isnan(got["effect size 95 % CI low"])
    out = capsys.readouterr().out
    assert "Epsilon-squared = 1" in out and "bootstrap CI" not in out
    assert "Note: no interval for epsilon-squared: inside every group all values are the same" in out


# ---------------------------------------------------------------- points of the closing audit (2026-12-31)
@pytest.mark.parametrize("rows", [2, 3])
def test_a_rank_interval_without_any_limit_is_said_in_words(engine, rows, needs_r, capsys):
    table = make({"y": np.arange(1.0, 2 * rows + 1), "g": ["a"] * rows + ["b"] * rows}, engine)
    result = table.compare_averages_of("y", for_each_group_in="g", test_method="mann-whitney")
    out = capsys.readouterr().out
    assert "infinite fit the data" not in out
    assert "values from minus infinity to infinity (with so few rows no limit can be given) fit the data" in out
    assert "grouping variable" not in out  # effectsize's note on a column of groups; the table gives it values
    row = result.get_row(0)
    assert (row["shift 95 % CI low"], row["shift 95 % CI high"]) == (-math.inf, math.inf)  # R's own answer


def test_a_note_from_r_does_not_end_in_a_stray_false(capsys):
    from simplydata._r import _say_warnings

    _say_warnings(["Lapack routine dgesv: system is exactly singular: U[3,3] = 0FALSE", "x is FALSE"], "survival")
    out = capsys.readouterr().out
    assert "U[3,3] = 0.\n" in out and "0FALSE" not in out
    assert "x is FALSE." in out
