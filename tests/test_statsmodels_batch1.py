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
    with pytest.raises(sdata.SimplydataError, match=r"gives the measure \(statsmodels\), without an interval"):
        table.find_correlation_between("hours", "sleep", test_method="normal scores", interval=90)
    with pytest.raises(sdata.SimplydataError, match="gives the measure of two columns on its own"):
        table.find_correlation_between("hours", "sleep", test_method="signs around median", sides=1, higher="positive")


# ---------------------------------------------------------------- 1.9 lag columns
@pytest.mark.parametrize("fast", ENGINES)
def test_1_9_rows_back_list_gives_one_column_per_lag_as_one_call_each(fast, capsys):
    from statsmodels.tsa.tsatools import lagmat

    with sdata.hide_answer_lines():
        weather = sdata.get_example("weather").as_pandas()
    table = sdata.table(weather, fast=fast)
    with sdata.hide_answer_lines():
        got = table.add_previous_value_column("back", from_column="temperature", rows_back=[1, 2, 3],
                                              for_each_group_in="city", sorted_by="month_number").as_pandas()
        one = table
        for k in (1, 2, 3):
            one = one.add_previous_value_column(f"back_{k}", from_column="temperature", rows_back=k,
                                                for_each_group_in="city", sorted_by="month_number")
    assert list(got.columns) == list(weather.columns) + ["back_1", "back_2", "back_3"]
    pd.testing.assert_frame_equal(got, one.as_pandas())
    # the values of statsmodels lagmat, city by city in month order
    for _, part in got.sort_values("month_number", kind="stable").groupby("city", sort=False):
        lags = lagmat(part["temperature"].to_numpy(float), maxlag=3, trim="forward", original="ex")
        filled = part[["back_1", "back_2", "back_3"]].to_numpy(float)
        assert np.allclose(np.nan_to_num(filled, nan=0.0), lags, rtol=0, atol=0)


@pytest.mark.parametrize("fast", ENGINES)
def test_1_9_rows_back_list_refuses_repeats_and_rows_ahead(fast):
    table = sdata.table({"sales": [1.0, 2.0, 3.0, 4.0]}, fast=fast)
    with pytest.raises(sdata.SimplydataError, match="different whole numbers"):
        table.add_previous_value_column("b", from_column="sales", rows_back=[1, 1])
    with pytest.raises(sdata.SimplydataError, match="not both"):
        table.add_previous_value_column("b", from_column="sales", rows_back=[1, 2], rows_ahead=1)


def test_1_9_add_lag_points_to_the_word(capsys):
    sdata.help("add_lag")
    assert "rows_back=[1, 2, 3]" in capsys.readouterr().out


# ---------------------------------------------------------------- 1.5 two-sample runs test
def _two_groups(fast=False):
    rng = np.random.default_rng(5)
    values = np.round(np.concatenate([rng.normal(10, 1, 14), rng.normal(10, 3, 16)]), 6)
    groups = ["calm"] * 14 + ["windy"] * 16
    return sdata.table({"value": values, "day": groups}, fast=fast), values[:14], values[14:]


@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("spelling", ["runs", "Wald-Wolfowitz"])
def test_1_5_compare_shapes_of_runs_is_statsmodels_runstest_2samp(fast, spelling, capsys):
    from statsmodels.sandbox.stats.runs import runstest_2samp

    table, a, b = _two_groups(fast)
    got = table.compare_shapes_of("value", for_each_group_in="day", test_method=spelling).as_pandas()
    want = runstest_2samp(a, b)
    assert got["test"][0] == "Wald-Wolfowitz runs test" and got["statistic name"][0] == "z"
    assert got["statistic"][0] == pytest.approx(want[0], rel=1e-13)
    assert got["p-value"][0] == pytest.approx(want[1], rel=1e-13)
    assert "ties detected" not in capsys.readouterr().out


@pytest.mark.parametrize("fast", ENGINES)
def test_1_5_runs_with_tied_values_is_statsmodels_too(fast, capsys):
    import contextlib
    import io

    from statsmodels.sandbox.stats.runs import runstest_2samp

    table, frame = _school(fast)
    got = table.compare_shapes_of("marks", for_each_group_in="breakfast", test_method="runs").as_pandas()
    used = frame.dropna(subset=["marks", "breakfast"])
    with contextlib.redirect_stdout(io.StringIO()):
        want = runstest_2samp(used.loc[used["breakfast"] == "no", "marks"].to_numpy(float),
                              used.loc[used["breakfast"] == "yes", "marks"].to_numpy(float))
    assert got["statistic"][0] == pytest.approx(want[0], rel=1e-13)
    assert got["p-value"][0] == pytest.approx(want[1], rel=1e-13)
    assert "keeps the larger p-value" in capsys.readouterr().out


def test_1_5_runs_without_ties_equals_r_desctools(needs_r):
    from simplydata._r import r_call

    table, a, b = _two_groups()
    with sdata.hide_answer_lines():
        got = table.compare_shapes_of("value", for_each_group_in="day", test_method="runs").as_pandas()
    r = np.asarray(r_call("r <- DescTools::RunsTest(a, b, exact = FALSE, correct = TRUE); c(r$statistic, r$p.value)",
                          packages=("DescTools",), a=a, b=b), dtype=float)
    assert got["statistic"][0] == pytest.approx(r[0], rel=1e-9)
    assert got["p-value"][0] == pytest.approx(r[1], rel=1e-9)


def test_1_5_runs_compares_two_groups():
    table, _ = _school()
    with pytest.raises(sdata.SimplydataError, match="compares 2 groups"):
        table.compare_shapes_of("marks", for_each_group_in="class", test_method="runs")


# ---------------------------------------------------------------- 1.11 each percent against one control group
@pytest.mark.parametrize("fast", ENGINES)
def test_1_11_percents_against_a_control_are_statsmodels_pairscontrol(fast, capsys):
    from statsmodels.stats.proportion import proportions_chisquare, proportions_chisquare_pairscontrol

    table, frame = _school(fast)
    got = table.compare_each_pair_of("passed", for_each_group_in="class", based_on="percents", value="yes",
                                      against="red").as_pandas()
    used = frame.dropna(subset=["passed", "class"])
    order = ["red"] + sorted(set(used["class"]) - {"red"})
    count = np.array([(used.loc[used["class"] == g, "passed"] == "yes").sum() for g in order])
    nobs = np.array([(used["class"] == g).sum() for g in order])
    want = proportions_chisquare_pairscontrol(count, nobs, multitest_method="holm")
    assert got["group 1"].tolist() == ["red"] * (len(order) - 1) and got["group 2"].tolist() == order[1:]
    assert got["p-value"].tolist() == pytest.approx(list(want.pvals_raw), rel=1e-12)
    assert got["p-value (Holm)"].tolist() == pytest.approx(list(want.pval_corrected()), rel=1e-12)
    chi = [proportions_chisquare(count[[0, k]], nobs[[0, k]])[0] for k in range(1, len(order))]
    assert got["statistic"].tolist() == pytest.approx(chi, rel=1e-12)
    same = table.compare_each_pair_of("passed", for_each_group_in="class", based_on="percents", value="yes")
    assert [c for c in got.columns] == [c for c in same.as_pandas().columns]  # the sibling's columns
    assert "proportions_chisquare_pairscontrol" in capsys.readouterr().out


def test_1_11_percents_against_a_control_equals_r_prop_test(needs_r):
    from simplydata._r import r_call

    table, frame = _school()
    with sdata.hide_answer_lines():
        got = table.compare_each_pair_of("passed", for_each_group_in="class", based_on="percents", value="yes",
                                          against="red").as_pandas()
    used = frame.dropna(subset=["passed", "class"])
    order = ["red"] + sorted(set(used["class"]) - {"red"})
    count = np.array([(used.loc[used["class"] == g, "passed"] == "yes").sum() for g in order], dtype=float)
    nobs = np.array([(used["class"] == g).sum() for g in order], dtype=float)
    r = np.asarray(r_call("p <- sapply(2:length(x), function(k) prop.test(x[c(1, k)], n[c(1, k)], correct = FALSE)$p.value);"
                          " c(p, p.adjust(p, 'holm'))", x=count, n=nobs), dtype=float)
    k = len(order) - 1
    assert got["p-value"].tolist() == pytest.approx(list(r[:k]), rel=1e-9)
    assert got["p-value (Holm)"].tolist() == pytest.approx(list(r[k:]), rel=1e-9)


def test_1_11_against_must_name_a_group():
    table, _ = _school()
    with pytest.raises(sdata.SimplydataError, match="no such group"):
        table.compare_each_pair_of("passed", for_each_group_in="class", based_on="percents", value="yes",
                                   against="purple")


# ---------------------------------------------------------------- 1.14 cointegration (Engle-Granger)
def _prices(fast=False):
    rng = np.random.default_rng(14)
    walk = np.cumsum(rng.normal(size=120))
    a = 10 + walk + rng.normal(scale=0.5, size=120)
    b = 4 + 0.8 * walk + rng.normal(scale=0.5, size=120)
    c = np.cumsum(rng.normal(size=120))
    day = np.arange(120)[::-1]  # rows in reverse time order: sorted_by= puts them right
    return sdata.table({"day": day, "price_a": a[::-1], "price_b": b[::-1], "other": c[::-1]}, fast=fast), a, b, c


@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("around, trend", [("level", "c"), ("straight line", "ct")])
def test_1_14_a_list_runs_statsmodels_coint(fast, around, trend, capsys):
    from statsmodels.tsa.stattools import coint

    table, a, b, _ = _prices(fast)
    got = table.check_steady_over_time(["price_a", "price_b"], sorted_by="day", around=around).as_pandas()
    want = coint(a, b.reshape(-1, 1), trend=trend)
    assert got["test"].tolist() == ["Engle-Granger"]
    assert got["statistic"][0] == pytest.approx(want[0], rel=1e-12)
    assert got["p-value"][0] == pytest.approx(want[1], rel=1e-12)
    assert list(got.columns) == ["test", "starting assumption", "question", "statistic", "rows back", "p-value",
                                 "p-value is", "reading"]
    said = capsys.readouterr().out
    if want[1] < 0.05:
        assert "wander together" in said and got["reading"][0] == "wander together"


@pytest.mark.parametrize("fast", ENGINES)
def test_1_14_three_columns_put_the_first_on_the_others(fast):
    from statsmodels.tsa.stattools import coint

    table, a, b, c = _prices(fast)
    with sdata.hide_answer_lines():
        got = table.check_steady_over_time(["price_a", "price_b", "other"], sorted_by="day").as_pandas()
    want = coint(a, np.column_stack([b, c]))
    assert got["statistic"][0] == pytest.approx(want[0], rel=1e-12)
    assert got["p-value"][0] == pytest.approx(want[1], rel=1e-12)


def test_1_14_a_list_refuses_the_one_column_options():
    table, *_ = _prices()
    with pytest.raises(sdata.SimplydataError, match="Engle-Granger"):
        table.check_steady_over_time(["price_a", "price_b"], sorted_by="day", test_method="adf")


# ---------------------------------------------------------------- 1.12 canonical correlation
@pytest.mark.parametrize("fast", ENGINES)
def test_1_12_two_lists_give_statsmodels_cancorr(fast, capsys):
    from statsmodels.multivariate.cancorr import CanCorr

    table, frame = _school(fast)
    got = table.find_correlation_between(["hours", "sleep"], ["marks", "days_absent"]).as_pandas()
    used = frame[["hours", "sleep", "marks", "days_absent"]].dropna().to_numpy(float)
    want = CanCorr(used[:, :2], used[:, 2:]).corr_test().stats
    assert list(got.columns) == ["pair of combinations", "correlation", "p-value"]
    assert got["pair of combinations"].tolist() == [1, 2]
    assert got["correlation"].tolist() == pytest.approx(want["Canonical Correlation"].astype(float).tolist(), rel=1e-12)
    assert got["p-value"].tolist() == pytest.approx(want["Pr > F"].astype(float).tolist(), rel=1e-12)
    said = capsys.readouterr().out
    assert "Canonical correlation" in said and "skipped" in said.lower() or "left out" in said.lower()


def test_1_12_canonical_correlations_equal_r_cancor(needs_r):
    from simplydata._r import r_call

    table, frame = _school()
    with sdata.hide_answer_lines():
        got = table.find_correlation_between(["hours", "sleep"], ["marks", "days_absent"]).as_pandas()
    used = frame[["hours", "sleep", "marks", "days_absent"]].dropna().to_numpy(float)
    r = np.asarray(r_call("cancor(x, y)$cor", x=used[:, :2], y=used[:, 2:]), dtype=float)
    assert got["correlation"].tolist() == pytest.approx(list(r), rel=1e-9)


def test_1_12_two_lists_refuse_the_pair_options():
    table, _ = _school()
    with pytest.raises(sdata.SimplydataError, match="canonical correlation"):
        table.find_correlation_between(["hours", "sleep"], ["marks", "days_absent"], test_method="spearman")


# ---------------------------------------------------------------- 1.13 multivariate linear model
@pytest.mark.parametrize("fast", ENGINES)
def test_1_13_a_list_to_explain_is_statsmodels_multivariate_ls(fast, capsys):
    from statsmodels.multivariate.multivariate_ols import MultivariateLS

    table, frame = _school(fast)
    got = table.explain(["marks", "hours"], using=["sleep", "class"]).as_pandas()
    used = frame.dropna(subset=["marks", "hours", "sleep", "class"]).rename(columns={"class": "cls"})
    want = MultivariateLS.from_formula("marks + hours ~ sleep + C(cls)", data=used).fit()
    effects = got[got["statistic name"] == "t"]
    assert effects["column"].tolist() == ["marks"] * 4 + ["hours"] * 4
    assert effects["term"].tolist()[:4] == ["(intercept)", "sleep", "class (green)", "class (red)"]
    # the formula puts the groups before sleep: compare by name
    order = ["Intercept", "sleep", "C(cls)[T.green]", "C(cls)[T.red]"]
    for i, c in enumerate(["marks", "hours"]):
        part = effects[effects["column"] == c]
        assert part["estimate"].tolist() == pytest.approx(want.params.loc[order].iloc[:, i].tolist(), rel=1e-10)
        assert part["standard error"].tolist() == pytest.approx(want.bse.loc[order].iloc[:, i].tolist(), rel=1e-10)
        assert part["p-value"].tolist() == pytest.approx(want.pvalues.loc[order].iloc[:, i].tolist(), rel=1e-9)
    tests = got[got["statistic name"] == "Pillai's trace"].set_index("term")
    formula_tests = want.mv_test().results
    for term, name in (("sleep (whole column)", "sleep"), ("class (whole column)", "C(cls)")):
        pillai = formula_tests[name]["stat"].loc["Pillai's trace"]
        assert tests.loc[term, "statistic"] == pytest.approx(float(pillai["Value"]), rel=1e-10)
        assert tests.loc[term, "p-value"] == pytest.approx(float(pillai["Pr > F"]), rel=1e-9)
    assert "Pillai's trace" in capsys.readouterr().out


def test_1_13_pillai_equals_r_anova_of_the_two_models(needs_r):
    from simplydata._r import r_call

    table, frame = _school()
    with sdata.hide_answer_lines():
        got = table.explain(["marks", "hours"], using=["sleep", "class"]).as_pandas().set_index("term")
    used = frame.dropna(subset=["marks", "hours", "sleep", "class"])
    r = np.asarray(r_call("m <- lm(cbind(marks, hours) ~ sleep + cl); "
                          "a1 <- anova(m, update(m, . ~ . - sleep), test = 'Pillai'); "
                          "a2 <- anova(m, update(m, . ~ . - cl), test = 'Pillai'); "
                          "c(a1$Pillai[2], a1$`Pr(>F)`[2], a2$Pillai[2], a2$`Pr(>F)`[2])",
                          marks=used["marks"].to_numpy(float), hours=used["hours"].to_numpy(float),
                          sleep=used["sleep"].to_numpy(float), cl=used["class"].to_numpy(str)), dtype=float)
    assert got.loc["sleep (whole column)", "statistic"] == pytest.approx(r[0], rel=1e-8)
    assert got.loc["sleep (whole column)", "p-value"] == pytest.approx(r[1], rel=1e-7)
    assert got.loc["class (whole column)", "statistic"] == pytest.approx(r[2], rel=1e-8)
    assert got.loc["class (whole column)", "p-value"] == pytest.approx(r[3], rel=1e-7)


def test_1_13_a_list_to_explain_takes_using_alone():
    table, _ = _school()
    with pytest.raises(sdata.SimplydataError, match="multivariate linear model"):
        table.explain(["marks", "hours"], using=["sleep"], robust_errors=True)


# ---------------------------------------------------------------- 1.2 Oaxaca-Blinder decomposition
@pytest.mark.parametrize("fast", ENGINES)
def test_1_2_split_gap_between_is_statsmodels_oaxaca_two_fold(fast, capsys):
    from statsmodels.stats.oaxaca import OaxacaBlinder

    table, frame = _school(fast)
    got = table.explain("marks", using=["hours", "sleep"], split_gap_between="breakfast").as_pandas()
    used = frame.dropna(subset=["marks", "hours", "sleep", "breakfast"])
    exog = pd.DataFrame({"yes": (used["breakfast"] == "yes").astype(float), "hours": used["hours"],
                         "sleep": used["sleep"]})
    want = OaxacaBlinder(used["marks"].to_numpy(float), exog, "yes", hasconst=False).two_fold().params
    assert got["term"].tolist() == ["gap", "explained part", "part not explained"]
    assert got["estimate"].tolist() == pytest.approx([want[2], want[1], want[0]], rel=1e-10)
    said = capsys.readouterr().out
    assert "higher in yes than in no" in said or "higher in no than in yes" in said


@pytest.mark.parametrize("fast", ENGINES)
def test_1_2_a_group_column_in_using_is_coded_as_explain_codes_it(fast):
    from statsmodels.stats.oaxaca import OaxacaBlinder

    table, frame = _school(fast)
    with sdata.hide_answer_lines():
        got = table.explain("marks", using=["hours", "class"], split_gap_between="breakfast").as_pandas()
    used = frame.dropna(subset=["marks", "hours", "class", "breakfast"])
    exog = pd.DataFrame({"yes": (used["breakfast"] == "yes").astype(float), "hours": used["hours"],
                         "green": (used["class"] == "green").astype(float),
                         "red": (used["class"] == "red").astype(float)})
    want = OaxacaBlinder(used["marks"].to_numpy(float), exog, "yes", hasconst=False).two_fold().params
    assert got["estimate"].tolist() == pytest.approx([want[2], want[1], want[0]], rel=1e-10)


def test_1_2_split_gap_between_needs_two_groups_and_no_other_option():
    table, _ = _school()
    with pytest.raises(sdata.SimplydataError, match="exactly two groups"):
        table.explain("marks", using=["hours"], split_gap_between="class")
    with pytest.raises(sdata.SimplydataError, match="OaxacaBlinder"):
        table.explain("marks", using=["hours"], split_gap_between="breakfast", robust_errors=True)


# ---------------------------------------------------------------- 1.10 Diebold-Mariano test (R forecast, J3)
@pytest.mark.parametrize("fast", ENGINES)
def test_1_10_two_methods_add_the_diebold_mariano_row_from_r_forecast(fast, needs_r, capsys):
    from simplydata._r import r_call

    with sdata.hide_answer_lines():
        visitors = sdata.get_example("visitors").as_pandas()
    harbour = visitors[visitors["museum"] == "Harbour Museum"].reset_index(drop=True)
    table = sdata.table(harbour, fast=fast)
    got = table.compare_forecasts_for("visitors", sorted_by="month", test_method=["average", "last value"]).as_pandas()
    y = harbour.sort_values("month")["visitors"].to_numpy(float)
    r = np.asarray(r_call("y1 <- ts(y[1:(length(y) - 12)]); h <- y[(length(y) - 11):length(y)]; "
                          "e1 <- h - forecast::meanf(y1, 12)$mean; e2 <- h - forecast::naive(y1, 12)$mean; "
                          "d <- forecast::dm.test(e1, e2); c(unname(d$statistic), d$p.value)",
                          packages=("forecast",), y=y), dtype=float)
    test_row = got[got["method"].str.contains("Diebold-Mariano")]
    assert len(got) == 3 and len(test_row) == 1
    assert test_row["method"].iloc[0] == "average against last value (Diebold-Mariano test)"
    assert test_row["statistic"].iloc[0] == pytest.approx(r[0], rel=1e-9)
    assert test_row["p-value"].iloc[0] == pytest.approx(r[1], rel=1e-9)
    assert "Diebold-Mariano test" in capsys.readouterr().out
    # three methods: no test row (the test compares two)
    with sdata.hide_answer_lines():
        three = table.compare_forecasts_for("visitors", sorted_by="month",
                                            test_method=["average", "last value", "straight on"]).as_pandas()
    assert len(three) == 3 and not three["method"].str.contains("Diebold").any()


# ---------------------------------------------------------------- 1.7 (the pointer part): powerdiscrepancy
def test_1_7_powerdiscrepancy_points_to_cressie_read_which_equals_it(capsys):
    from statsmodels.stats.gof import powerdiscrepancy

    sdata.help("powerdiscrepancy")
    assert 'test_method="cressie-read"' in capsys.readouterr().out
    table, frame = _school()
    with sdata.hide_answer_lines():
        got = table.compare_counts_to("breakfast", expected={"yes": 0.6, "no": 0.4}, test_method="cressie-read")
    counts = frame["breakfast"].dropna().value_counts().reindex(["no", "yes"]).to_numpy(float)
    want = powerdiscrepancy(counts, counts.sum() * np.array([0.4, 0.6]), lambd=2 / 3)
    assert got.as_pandas()["statistic"][0] == pytest.approx(float(np.ravel(want[0])[0]), rel=1e-12)
    assert got.as_pandas()["p-value"][0] == pytest.approx(float(np.ravel(want[1])[0]), rel=1e-12)


# ---------------------------------------------------------------- 1.1 values below a detection limit (ROS)
ARSENIC = [1.0, 1.0, 2.0, 3.1, 2.0, 5.2, 7.4, 1.0, 9.9, 4.3, 2.0, 6.1, 12.0, 3.3, 8.8]
BELOW = [True, True, True, False, True, False, False, True, False, False, False, False, False, False, False]


@pytest.mark.parametrize("fast", ENGINES)
def test_1_1_likely_values_below_limit_are_statsmodels_impute_ros_as_it_returns_them(fast, capsys):
    from statsmodels.imputation.ros import impute_ros

    table = sdata.table({"arsenic": ARSENIC, "below_limit": BELOW}, fast=fast)
    got = table.find_likely_values_below_limit_of("arsenic", flagged_in="below_limit").as_pandas()
    want = impute_ros(np.array(ARSENIC), np.array(BELOW))
    assert list(got.columns) == ["arsenic"]
    assert got["arsenic"].tolist() == pytest.approx(list(want), rel=1e-12)  # statsmodels' own order, not the rows'
    assert "not put back into rows" in capsys.readouterr().out


@pytest.mark.parametrize("fast", ENGINES)
def test_1_1_too_few_measured_values_use_half_the_limit_as_statsmodels(fast, capsys):
    from statsmodels.imputation.ros import impute_ros

    values, flags = [2.0, 2.0, 2.0, 5.0, 2.0], [True, True, True, False, True]
    table = sdata.table({"x": values, "f": flags}, fast=fast)
    got = table.find_likely_values_below_limit_of("x", flagged_in="f").as_pandas()
    assert got["x"].tolist() == pytest.approx(list(impute_ros(np.array(values), np.array(flags))), rel=1e-12)
    assert "half its limit" in capsys.readouterr().out


def test_1_1_the_values_equal_r_nada_ros_as_a_set():
    from simplydata._r import r_call, r_ready

    if not r_ready(("NADA",)):  # NADA is archived on CRAN and is not in the CI list of R packages
        pytest.skip("needs R with NADA (archived on CRAN)")
    table = sdata.table({"arsenic": ARSENIC, "below_limit": BELOW})
    with sdata.hide_answer_lines():
        got = table.find_likely_values_below_limit_of("arsenic", flagged_in="below_limit").as_pandas()
    r = np.asarray(r_call("as.data.frame(NADA::ros(x, c))$modeled", packages=("NADA",), x=np.array(ARSENIC),
                          c=np.array(BELOW)), dtype=float)
    # NADA orders the values below one limit differently; the set of values is the same
    assert sorted(got["arsenic"].tolist()) == pytest.approx(sorted(r), rel=1e-9)


def test_1_1_flagged_in_needs_a_true_false_column():
    table = sdata.table({"arsenic": ARSENIC, "below_limit": ["yes" if b else "no" for b in BELOW]})
    with pytest.raises(sdata.SimplydataError, match="needs a True/False column"):
        table.find_likely_values_below_limit_of("arsenic", flagged_in="below_limit")


# ---------------------------------------------------------------- 1.6 cyclic curve (R mgcv, J2)
@pytest.mark.parametrize("fast", ENGINES)
def test_1_6_repeats_every_gives_mgcv_cyclic_curve_with_ends_half_a_gap_before(fast, needs_r, capsys):
    from simplydata._r import r_call

    with sdata.hide_answer_lines():
        weather = sdata.get_example("weather").as_pandas()
    table = sdata.table(weather, fast=fast)
    got = table.explain("temperature", using=["month_number"], curve_for="month_number", repeats_every=12).as_pandas()
    used = weather.dropna(subset=["temperature", "month_number"])
    r = np.asarray(r_call("m <- mgcv::gam(y ~ s(x, bs = 'cc'), knots = list(x = c(0.5, 12.5)), method = 'REML'); "
                          "s <- summary(m); c(s$p.table[1, 1], s$s.table[1, 1], s$s.table[1, 3], s$s.table[1, 4])",
                          packages=("mgcv",), y=used["temperature"].to_numpy(float),
                          x=used["month_number"].to_numpy(float)), dtype=float)
    curve = got[got["term"] == "s(month_number)"].iloc[0]
    assert got.loc[got["term"] == "(intercept)", "estimate"].iloc[0] == pytest.approx(r[0], rel=1e-8)
    assert curve["effective degrees of freedom"] == pytest.approx(r[1], rel=1e-6)
    assert curve["statistic"] == pytest.approx(r[2], rel=1e-6)
    assert curve["p-value"] == pytest.approx(r[3], rel=1e-6, abs=1e-15)
    said = capsys.readouterr().out
    assert "its ends are 0.5 and 12.5" in said and 'bs = "cc"' in said


def test_1_6_repeats_every_needs_curve_for_and_a_cycle_longer_than_the_values():
    table, _ = _school()
    with pytest.raises(sdata.SimplydataError, match="give it with curve_for="):
        table.explain("marks", using=["hours"], repeats_every=12)
    with pytest.raises(sdata.SimplydataError, match="more than one cycle"):
        table.explain("marks", using=["hours"], curve_for="hours", repeats_every=2)


# ---------------------------------------------------------------- 1.7 counts against a fitted distribution
@pytest.mark.parametrize("fast", ENGINES)
def test_1_7_counts_against_a_fitted_poisson_drop_a_degree_of_freedom(fast, capsys):
    from scipy import stats

    table, frame = _school(fast)
    with sdata.hide_answer_lines():
        fit = table.fit_distribution_to("days_absent", "poisson")
    got = table.compare_counts_to("days_absent", expected=fit).as_pandas()
    x = frame["days_absent"].dropna().to_numpy(float)
    cells, observed = np.unique(x, return_counts=True)
    ends = np.concatenate([[0.0], stats.poisson.cdf(cells[:-1], x.mean()), [1.0]])
    want = stats.chisquare(observed, len(x) * np.diff(ends), ddof=1)
    assert got["statistic"][0] == pytest.approx(want.statistic, rel=1e-9)
    assert got["p-value"][0] == pytest.approx(want.pvalue, rel=1e-9)
    assert got["degrees of freedom"][0] == len(cells) - 2
    assert "1 fitted parameter" in capsys.readouterr().out


def test_1_7_counts_against_a_fitted_poisson_equal_r_fitdistrplus_gofstat():
    from simplydata._r import r_call, r_ready

    if not r_ready(("fitdistrplus",)):  # in the CI list of R packages (tests/conftest.py); skipped where not installed
        pytest.skip("needs R with fitdistrplus")
    table, frame = _school()
    with sdata.hide_answer_lines():
        fit = table.fit_distribution_to("days_absent", "poisson")
        got = table.compare_counts_to("days_absent", expected=fit).as_pandas()
    x = frame["days_absent"].dropna().to_numpy(float)
    r = np.asarray(r_call("f <- fitdistrplus::fitdist(x, 'pois'); v <- sort(unique(x)); "
                          "g <- fitdistrplus::gofstat(f, chisqbreaks = v[-length(v)]); "
                          "c(g$chisq, g$chisqdf, g$chisqpvalue)", packages=("fitdistrplus",), x=x), dtype=float)
    assert got["statistic"][0] == pytest.approx(r[0], rel=1e-6)
    assert got["degrees of freedom"][0] == r[1]
    assert got["p-value"][0] == pytest.approx(r[2], rel=1e-6)


def test_1_7_a_smooth_distribution_is_refused():
    table, _ = _school()
    with sdata.hide_answer_lines():
        fit = table.fit_distribution_to("hours", "normal")
    with pytest.raises(sdata.SimplydataError, match="distribution of counts"):
        table.compare_counts_to("days_absent", expected=fit)
