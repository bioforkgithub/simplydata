"""The statsmodels deep check (2026-12-01): its fixes, each with a test that failed before them.

1. A p-value that is NaN never gives a verdict: compare_risks(allowing_for=) said "the odds ratio is different between
   the groups" when the Breslow-Day p-value was NaN (a group with an empty cell), and same_within= said "a and b
   differ" when the TOST p-value was NaN (every value in a group the same).
2. The pointers of sdata.help that led to a word doing another job: each pointer's own code is run here and checked
   against the statsmodels call it replaces (numbers equal where there are numbers).
3. The names the check judged fine to leave to statsmodels hand over with the exact statsmodels call; every call
   they name is checked to exist in statsmodels with the options it is given.

Evidence: F:/claude_work/scratch/simplydata/audit/statsmodels_deep_2026-12-01/ (wrong_pointers.csv,
correctness_checks.csv, coverage_statsmodels_deep.csv).
"""

from __future__ import annotations

import ast
import contextlib
import csv
import importlib
import inspect
import io
import math
import re
import warnings
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import numpy as np
import pandas as pd
import pytest
import statsmodels.api as sm
import statsmodels.formula.api as smf

import simplydata as sdata
from simplydata._other_names import OTHER_NAMES

REL = 1e-9


def quiet(make):
    with contextlib.redirect_stdout(io.StringIO()) as out:
        made = make()
    return made, out.getvalue()


def frame(result):
    return result._frame.to_pandas()


def said(name, capsys):
    sdata.help(name)
    return " ".join(capsys.readouterr().out.split())


def pointer(kind, name):
    return OTHER_NAMES[kind][name]


def calls(written, owner="table"):
    """The calls a pointer writes on one object, in order ("table.explain(...)"), as test_other_names reads them."""
    found = []
    for m in re.finditer(rf"(?<![\w.\"]){owner}\.(\w+)\(", written):
        depth, i = 1, m.end()
        while i < len(written) and depth:
            depth += {"(": 1, ")": -1}.get(written[i], 0)
            i += 1
        found.append(written[m.start():i])
    return found


def run(call, table):
    """The pointer's own call, run as written on the table; gives back (result, printed)."""
    return quiet(lambda: eval(call, {"sdata": sdata, "table": table}))  # noqa: S307 - the pointer's own text


def school_frame():
    return sdata.get_example("school").as_pandas()


# ---------------------------------------------------------------- 1. a NaN p-value never gives a verdict
def test_breslow_day_nan_says_the_test_could_not_be_done():
    school = sdata.get_example("school")
    result, out = quiet(lambda: school.compare_risks("passed", for_each_group_in="breakfast", against="no",
                                                     allowing_for="school"))
    text = " ".join(out.split())
    # School C has no "yes" at all: statsmodels test_equal_odds gives nan, R DescTools::BreslowDayTest() stops
    assert "different between the groups" not in text and "report each group's odds ratio" not in text, text
    assert "about the same in every" not in text, text
    assert ('Whether the odds ratio is the same in every group of "school" could not be tested (Breslow-Day test): '
            '"School C" has no events in either group') in text, text
    assert 'table.remove_rows_where("school", is_equal_to="School C")' in text, text
    assert "the Mantel-Haenszel numbers above still stand" in text, text
    # the Mantel-Haenszel numbers stay as they were: statsmodels StratifiedTable
    from statsmodels.stats.contingency_tables import StratifiedTable

    df = school_frame()
    tables = []
    for _, g in df.groupby("school"):
        yes, no = g[g.breakfast == "yes"], g[g.breakfast == "no"]
        if len(yes) and len(no):
            tables.append(np.array([[(yes.passed == "yes").sum(), (yes.passed == "no").sum()],
                                    [(no.passed == "yes").sum(), (no.passed == "no").sum()]], dtype=float))
    st = StratifiedTable(tables)
    rows = frame(result).set_index("measure")
    assert rows.loc["odds ratio allowing for school", "estimate"] == pytest.approx(float(st.oddsratio_pooled), rel=REL)
    assert rows.loc["odds ratio allowing for school", "p-value"] == pytest.approx(
        float(st.test_null_odds(correction=True).pvalue), rel=REL)
    assert math.isnan(rows.loc["same odds ratio in each school (Breslow-Day)", "p-value"])
    assert math.isnan(float(st.test_equal_odds(adjust=False).pvalue))


def test_breslow_day_with_a_p_value_still_gives_its_verdict():
    school = sdata.get_example("school").remove_rows_where("school", is_equal_to="School C")
    _, out = quiet(lambda: school.compare_risks("passed", for_each_group_in="breakfast", against="no",
                                                allowing_for="school"))
    text = " ".join(out.split())
    assert "could not be tested" not in text, text
    assert 'No clear sign that the odds ratio differs between the groups of "school" (Breslow-Day test, p = ' in text, \
        text
    assert "about the same in every" not in text, text


def test_same_within_nan_p_value_never_says_they_differ():
    # every value in each group the same: statsmodels ttost_ind gives nan; the difference, 0.2, lies inside the margin
    table = sdata.table({"g": ["a"] * 5 + ["b"] * 5, "v": [1.0] * 5 + [1.2] * 5})
    result, out = quiet(lambda: table.compare_averages_of("v", for_each_group_in="g", same_within=0.5))
    text = " ".join(out.split())
    assert "a and b differ" not in text and "leaves out 0" not in text, text
    assert "the test cannot be worked out with these numbers (its p-value is NaN" in text, text
    row = frame(result).iloc[0]
    assert math.isnan(row["p-value"]) and row["answer"] == "the data cannot tell"


# ---------------------------------------------------------------- 2. the 15 wrong pointers, each run and checked
def test_anova_lm_points_to_the_anova_table_of_one_model(capsys):
    text = said("anova_lm", capsys)
    assert 'table_of_tests="type 2"' in text and "anova_lm(model, typ=2)" in text, text
    df = school_frame()
    result, _ = run(calls(pointer("table", "anova_lm"))[0], sdata.get_example("school"))
    got = frame(result).set_index("term")
    ols = smf.ols("marks ~ C(Q('class')) + C(breakfast)", data=df).fit()
    expected = sm.stats.anova_lm(ols, typ=2)
    for term, row in (("class (test, type 2)", "C(Q('class'))"), ("breakfast (test, type 2)", "C(breakfast)")):
        assert got.loc[term, "statistic"] == pytest.approx(expected.loc[row, "F"], rel=1e-9)
        assert got.loc[term, "p-value"] == pytest.approx(expected.loc[row, "PR(>F)"], rel=1e-9)
    # the other two values the pointer names: typ=3 with sum-to-zero coding, and typ=1
    sums = sm.stats.anova_lm(smf.ols("marks ~ C(Q('class'), Sum) + C(breakfast, Sum)", data=df).fit(), typ=3)
    three, _ = quiet(lambda: sdata.get_example("school").explain("marks", using=["class", "breakfast"],
                                                                 table_of_tests="type 3"))
    assert frame(three).set_index("term").loc["class (test, type 3)", "statistic"] == pytest.approx(
        sums.loc["C(Q('class'), Sum)", "F"], rel=1e-9)
    first = sm.stats.anova_lm(ols, typ=1)
    ordered, _ = quiet(lambda: sdata.get_example("school").explain("marks", using=["class", "breakfast"],
                                                                   table_of_tests="in order"))
    assert frame(ordered).set_index("term").loc["class (test, in order)", "statistic"] == pytest.approx(
        first.loc["C(Q('class'))", "F"], rel=1e-9)


def test_negative_binomial_points_to_counts_that_vary_a_lot(capsys):
    text = said("NegativeBinomial", capsys)
    assert 'outcome="counts that vary a lot"' in text, text
    result, _ = run(calls(pointer("table", "NegativeBinomial"))[0], sdata.get_example("school"))
    got = frame(result).set_index("term")
    nb = smf.negativebinomial("days_absent ~ hours", data=school_frame()).fit(disp=0)  # NB2
    assert got.loc["hours", "log rate ratio"] == pytest.approx(nb.params["hours"], rel=1e-4)
    assert got.loc["(intercept)", "log rate ratio"] == pytest.approx(nb.params["Intercept"], rel=1e-4)
    assert got.loc["hours", "standard error"] == pytest.approx(nb.bse["hours"], rel=1e-3)


def test_poisson_points_to_the_poisson_model_not_the_distribution(capsys):
    text = said("poisson", capsys)
    assert text.index('outcome="counts"') < text.index('sdata.distribution("poisson"'), text
    result, _ = run(calls(pointer("table", "poisson"))[0], sdata.get_example("school"))
    got = frame(result).set_index("term")
    model = smf.poisson("days_absent ~ hours", data=school_frame()).fit(disp=0)
    assert got.loc["hours", "log rate ratio"] == pytest.approx(model.params["hours"], rel=1e-6)
    assert got.loc["hours", "standard error"] == pytest.approx(model.bse["hours"], rel=1e-5)


def test_binomial_points_to_the_binomial_model_not_the_distribution(capsys):
    text = said("Binomial", capsys)
    assert text.index('outcome="yes or no"') < text.index('sdata.distribution("binomial"'), text
    result, _ = run(calls(pointer("table", "Binomial"))[0], sdata.get_example("school"))
    got = frame(result).set_index("term")
    df = school_frame()
    glm = sm.GLM((df.passed == "yes").astype(float), sm.add_constant(df[["hours"]]),
                 family=sm.families.Binomial()).fit()
    assert got.loc["hours", "log odds ratio"] == pytest.approx(glm.params["hours"], rel=1e-6)
    assert got.loc["hours", "standard error"] == pytest.approx(glm.bse["hours"], rel=1e-5)


@pytest.mark.parametrize("name, link, column", [
    ("Identity", sm.families.links.Identity, "estimate (identity scale)"),
    ("identity", sm.families.links.Identity, "estimate (identity scale)"),
    ("Log", sm.families.links.Log, "log rate ratio"), ("log", sm.families.links.Log, "log rate ratio"),
    ("Sqrt", sm.families.links.Sqrt, "estimate (sqrt scale)"),
    ("sqrt", sm.families.links.Sqrt, "estimate (sqrt scale)"),
])
def test_glm_link_names_point_to_the_link_option(name, link, column, capsys):
    text = said(name, capsys)
    assert 'link="' in text and "sm.families.links." in text, text
    found = [c for c in calls(pointer("table", name)) if "link=" in c]
    result, _ = run(found[0], sdata.get_example("school"))
    got = frame(result).set_index("term")
    df = school_frame()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")  # statsmodels warns that identity and sqrt do not respect the Poisson domain
        glm = sm.GLM(df.days_absent, sm.add_constant(df[["hours"]]), family=sm.families.Poisson(link=link())).fit()
    assert got.loc["hours", column] == pytest.approx(glm.params["hours"], rel=1e-6)
    assert got.loc["(intercept)", column] == pytest.approx(glm.params["const"], rel=1e-6)


@pytest.mark.parametrize("name", ["GLSAR", "glsar", "corAR1", "corCAR1"])
def test_glsar_points_to_neighbours_alike_in_order(name, capsys):
    text = said(name, capsys)
    assert 'neighbours_alike_in_order_of="year"' in text and "spread_changes_with" not in text, text


def test_glsar_pointer_fits_regression_with_ar1_errors(needs_r):
    call = calls(pointer("table", "GLSAR"))[0]
    sea = sdata.get_example("sea_levels")
    result, _ = run(call, sea)
    assert "correlation of neighbours" in " ".join(frame(result)["term"])
    # clearly autocorrelated readings: R nlme::gls(REML, corAR1) against statsmodels GLSAR (iterated least squares)
    # and ARIMA(1, 0, 0) with the columns (maximum likelihood): the same model, fitted three ways
    rng = np.random.default_rng(7)
    e = np.zeros(150)
    for i in range(1, 150):
        e[i] = 0.6 * e[i - 1] + rng.normal()
    x = np.arange(1, 151.0)
    y = 2 + 0.05 * x + e
    result, _ = run(call.replace('"sea_level"', '"level"'), sdata.table({"year": x, "level": y}))
    got = frame(result).set_index("term")
    rho = got.loc[[t for t in got.index if t.startswith("correlation of neighbours")][0], "estimate"]
    glsar = sm.GLSAR(y, sm.add_constant(x), rho=1).iterative_fit(maxiter=100)
    from statsmodels.tsa.arima.model import ARIMA

    ml = ARIMA(y, exog=sm.add_constant(x), order=(1, 0, 0), trend="n").fit()
    assert got.loc["year", "estimate"] == pytest.approx(ml.params[1], rel=1e-3)
    assert got.loc["year", "estimate"] == pytest.approx(glsar.params[1], rel=0.02)
    assert rho == pytest.approx(ml.params[2], abs=0.05) and rho == pytest.approx(glsar.model.rho[0], abs=0.05)


def test_jarque_bera_points_to_the_jarque_bera_test(capsys):
    text = said("jarque_bera", capsys)
    assert 'test_method="jarque-bera"' in text, text
    result, _ = run(calls(pointer("stats", "jarque_bera"))[0], sdata.get_example("school"))
    row = frame(result).iloc[0]
    statistic, p = sm.stats.jarque_bera(school_frame().marks)[:2]
    assert row["test"] == "Jarque-Bera test"
    assert row["statistic"] == pytest.approx(statistic, rel=1e-9) and row["p-value"] == pytest.approx(p, rel=1e-9)


def test_ztest_points_to_the_test_with_the_sample_standard_deviation(capsys):
    text = said("ztest", capsys)
    assert "ztest(x1, value=60)" in text, text
    assert calls(pointer("table", "ztest"))[0] == 'table.compare_average_to("marks", 60)'
    import statsmodels
    import statsmodels.stats.weightstats
    from statsmodels.stats.weightstats import ztest

    result, _ = run(calls(pointer("table", "ztest"))[0], sdata.get_example("school"))
    df = school_frame()
    statistic, p = ztest(df["marks"], value=60)
    row = frame(result).iloc[0]
    assert row["statistic"] == pytest.approx(statistic, rel=1e-9)  # the same statistic, the sample's own SD
    assert row["p-value"] > p  # the t curve's p-value, a little larger than the normal curve's
    # the hand-over call, run as written
    handed = re.search(r"statsmodels\.stats\.weightstats\.ztest\([^)]*\)", pointer("table", "ztest")).group(0)
    assert eval(handed, {"statsmodels": statsmodels, "df": df}) == pytest.approx((statistic, p))  # noqa: S307


# statsmodels batch 6 (approved by Manish 2026-12-03, 6.1): the z-test is now a word, p_value_by="formula" (the
# variance at the percent tested, as R prop.test(correct = FALSE)); statsmodels' own default (the variance at the
# data's percent) stays a hand-over
def test_proportions_ztest_points_to_the_z_test_and_hands_statsmodels_default_over(capsys):
    text = said("proportions_ztest", capsys)
    assert 'p_value_by="formula"' in text and "exact binomial test" in text, text
    assert "proportions_ztest(count=78, nobs=180, value=0.5)" in text, text
    from statsmodels.stats.proportion import proportions_ztest

    df = school_frame()
    assert ((df.passed == "yes").sum(), len(df)) == (78, 180)  # the counts the hand-over writes
    result, _ = run(calls(pointer("table", "proportions_ztest"))[0], sdata.get_example("school"))
    assert frame(result).iloc[0]["p-value"] == pytest.approx(
        float(proportions_ztest(78, 180, value=0.5, prop_var=0.5)[1]), rel=1e-12)
    groups = df.groupby("breakfast").passed.agg(lambda s: ((s == "yes").sum(), len(s)))
    assert (groups["yes"], groups["no"]) == ((53, 115), (25, 65))  # the two groups the hand-over writes
    assert proportions_ztest(count=78, nobs=180, value=0.5)[1] == pytest.approx(0.0710792964, rel=1e-8)


@pytest.mark.parametrize("name", ["NormalIndPower", "pwr.2p.test", "ES.h"])
def test_normal_ind_power_points_to_the_power_for_two_percents(name, capsys):
    # statsmodels batch 6 (approved by Manish 2026-12-03, 6.5): NormalIndPower is test_method="cohen's h"
    text = said(name, capsys)
    assert 'for_test="compare_counts", percents=[30, 15], test_method="cohen' + "'" + 's h"' in text, text
    assert "119 in each group" in text and "power.prop.test() (121)" in text, text
    handed = re.search(r"sm\.stats\.NormalIndPower\(\)\.solve_power\(.*?power=0\.8\)", pointer("sdata", name)).group(0)
    assert math.ceil(eval(handed, {"sm": sm})) == 119  # noqa: S307


def test_normal_ind_power_pointer_gives_the_number_it_says(needs_r):
    # statsmodels batch 6, 6.5: the pointer's call is NormalIndPower with Cohen's h (119); without test_method= the
    # same call is R power.prop.test() (121), checked as before
    call = calls(pointer("sdata", "NormalIndPower"), "sdata")[0]
    result, _ = quiet(lambda: eval(call, {"sdata": sdata}))  # noqa: S307
    row = frame(result).iloc[0]
    assert row["values per group"] == 119
    assert row["values per group (exact)"] == pytest.approx(float(sm.stats.NormalIndPower().solve_power(
        effect_size=sm.stats.proportion_effectsize(0.30, 0.15), alpha=0.05, power=0.8)), rel=1e-12)
    plain = call.replace(', test_method="cohen' + "'" + 's h"', "")
    assert plain != call
    result, _ = quiet(lambda: eval(plain, {"sdata": sdata}))  # noqa: S307
    row = frame(result).iloc[0]
    from statsmodels.stats.proportion import power_proportions_2indep

    assert row["values per group"] == 121
    # R power.prop.test (strict = FALSE): one side at half the significance level, as statsmodels gives it
    exact = row["values per group (exact)"]
    assert power_proportions_2indep(0.15, 0.15, exact, alpha=0.025, alternative="larger").power == pytest.approx(
        0.8, rel=1e-6)


@pytest.mark.parametrize("name", ["fleiss_kappa", "kappam_fleiss", "kappam.fleiss"])
def test_fleiss_kappa_points_to_three_or_more_raters(name, capsys):
    text = said(name, capsys)
    call = calls(pointer("table", name))[0]
    assert call.count('"rater_') == 3, text
    data = sdata.get_example("clinic").as_pandas()
    data["crp_rating"] = np.where(data.crp > 3, "severe", np.where(data.crp > 1.5, "moderate", "mild"))
    raters = data[["nurse_rating", "doctor_rating", "crp_rating"]].set_axis(["rater_1", "rater_2", "rater_3"], axis=1)
    result, _ = run(call, sdata.table(raters))
    from statsmodels.stats.inter_rater import aggregate_raters, fleiss_kappa

    assert frame(result).iloc[0]["test"] == "Fleiss' kappa"
    assert frame(result).iloc[0]["estimate"] == pytest.approx(fleiss_kappa(aggregate_raters(raters.values)[0]), rel=1e-9)


def test_sarimax_points_to_forecast_with_outside_columns(capsys):
    # statsmodels batch 3 (approved by Manish 2026-12-03, 3.3): forecast takes outside columns now, using= (the exog=
    # of SARIMAX); before, the pointer said "forecast takes no outside columns" and handed over to sm.tsa.SARIMAX
    text = said("SARIMAX", capsys)
    assert "forecast takes no outside columns" not in text, text
    assert text.split("In simplydata this is ")[1].startswith("table.forecast("), text
    assert 'using=["vibration"]' in text and "SARIMAX(exog=)" in text, text


def test_sarimax_pointer_runs_the_arima_with_an_outside_column(needs_r):
    result, _ = run(calls(pointer("table", "SARIMAX"))[0], sdata.get_example("sensor"))
    got = frame(result)
    assert set(got["method"]) == {"arima"} and got["forecast"].notna().all() and len(got) == 12


def test_plot_regress_exog_hands_over_to_statsmodels(capsys):
    text = said("plot_regress_exog", capsys)
    assert "sm.graphics.plot_regress_exog(" in text and "simplydata has no word for it" in text, text
    assert not text.split("In simplydata this is ")[1].startswith("table.check_model_of"), text
    df = school_frame()
    figure = sm.graphics.plot_regress_exog(smf.ols("marks ~ hours + breakfast", data=df).fit(), "hours")
    assert len(figure.axes) == 4
    import matplotlib.pyplot as plt

    plt.close(figure)


def test_pacf_names_point_to_the_partial_autocorrelation(capsys):
    from statsmodels.tsa.stattools import pacf

    sea = sdata.get_example("sea_levels")
    values = sea.as_pandas().sort_values("year").sea_level.to_numpy()
    expected = pacf(values, nlags=5, method="ldb")[1:]
    for name in ("pacf", "partial_autocorrelation"):
        result, _ = run(calls(pointer("table", name))[0], sea)
        assert frame(result)["partial correlation"].to_numpy() == pytest.approx(expected, rel=1e-9)
    numbers = sdata.number_list(values)
    made, _ = quiet(lambda: eval(calls(pointer("numbers", "pacf"), "numbers")[0], {"numbers": numbers}))  # noqa: S307
    assert frame(made)["partial correlation"].to_numpy() == pytest.approx(expected, rel=1e-9)
    chart = sdata.chart(sea)
    drawn, _ = quiet(lambda: eval(calls(pointer("chart", "plot_pacf"), "chart")[0], {"chart": chart}))  # noqa: S307
    axes = drawn._render().axes[0]
    drawn_y = [float(v) for line in axes.lines for v in np.atleast_1d(line.get_ydata())]
    drawn_y += [float(point[1]) for c in axes.collections if hasattr(c, "get_segments")
                for segment in c.get_segments() for point in segment]
    for value in expected:  # each stick reaches its partial autocorrelation
        assert any(abs(value - y) < 1e-9 for y in drawn_y), (value, drawn_y)
    assert 'show="partial"' in said("plot_pacf", capsys)


@pytest.mark.parametrize("name", ["thetaf", "tbats"])
def test_r_forecast_names_never_claim_forecast_offers_them(name, capsys):
    text = said(name, capsys)
    assert "simplydata's forecast does not offer it" in text and "tbats() has no statsmodels version" in text, text
    assert not text.split("In simplydata this is ")[1].startswith("table.forecast("), text


@pytest.mark.parametrize("name, option", [("ets", 'trend="automatic", season="automatic"'),
                                          ("stlf", 'test_method="season removed first"')])
def test_ets_and_stlf_point_to_the_forecast_that_runs_them(name, option, capsys):
    # statsmodels batch 3 (approved by Manish 2026-12-03, 3.1 and 3.2): forecast runs R forecast::ets and stlf now;
    # before, their pointer handed over to statsmodels ETSModel and STLForecast
    text = said(name, capsys)
    assert text.split("In simplydata this is ")[1].startswith("table.forecast("), text
    assert option in text and f"forecast::{name}" in text, text


def test_r_forecast_hand_over_calls_run():
    df = sdata.get_example("visitors").as_pandas()
    df = df[df.museum == df.museum.iloc[0]].assign(month=lambda d: pd.to_datetime(d.month)).set_index("month")
    df.index.freq = "MS"
    written = pointer("table", "thetaf")
    found = re.findall(r"(statsmodels\.tsa\.[\w.]+\(.*?\)\.fit\(\)\.forecast\(12\))", written)
    assert len(found) == 1, found  # ThetaModel; ets() and stlf() are table.forecast now (statsmodels batch 3)
    scope = {"statsmodels": importlib.import_module("statsmodels"), "sm": sm, "df": df}
    for module in ("statsmodels.tsa.exponential_smoothing.ets", "statsmodels.tsa.forecasting.stl",
                   "statsmodels.tsa.forecasting.theta", "statsmodels.tsa.arima.model"):
        importlib.import_module(module)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for call in found:
            assert len(eval(call, scope)) == 12, call  # noqa: S307


def test_lowess_points_to_the_table_word_too(capsys):
    text = said("lowess", capsys)
    assert 'test_method="lowess"' in text and "chart.draw_smooth_line()" in text, text
    sea = sdata.get_example("sea_levels")
    result, _ = run(calls(pointer("table", "lowess"))[0], sea)
    got = frame(result).sort_values("year")
    from statsmodels.nonparametric.smoothers_lowess import lowess

    x, y = got["year"].to_numpy(dtype=float), got["sea_level"].to_numpy(dtype=float)
    expected = lowess(y, x, frac=0.3, it=3, delta=0.01 * np.ptp(x), return_sorted=False)
    assert got["smooth"].to_numpy() == pytest.approx(expected, rel=1e-9)


# ---------------------------------------------------------------- the runs test names the method it follows
def test_runs_test_says_it_follows_r_and_how_statsmodels_differs():
    from statsmodels.sandbox.stats.runs import runstest_1samp

    result, out = quiet(lambda: sdata.get_example("school").check_random_order("marks"))
    text = " ".join(out.split())
    assert "and statsmodels runstest_1samp()." not in text, text
    assert 'statsmodels runstest_1samp(x, cutoff="median") counts them as below the median' in text, text
    row = frame(result).iloc[0]
    x = school_frame().marks.to_numpy(dtype=float)
    median = np.median(x)
    left = x[x != median]
    assert (row["statistic"], row["p-value"]) == pytest.approx(runstest_1samp(left, cutoff=median, correction=False))
    assert row["p-value"] != pytest.approx(runstest_1samp(x, cutoff="median")[1], rel=1e-3)  # 7 ties: it differs
    doc = " ".join(sdata.get_example("school").check_random_order.__doc__.split())
    assert "runstest_1samp(x_left, cutoff=median, correction=False) gives R's" in doc, doc


# ---------------------------------------------------------------- 3. the hand-overs to statsmodels
COVERAGE = Path("F:/claude_work/scratch/simplydata/audit/statsmodels_deep_2026-12-01/coverage_statsmodels_deep.csv")
# the 60 names the deep check judged fine to leave to statsmodels (coverage_statsmodels_deep.csv, "hand-over fine")
HAND_OVER_FINE = (
    "QIF BayesGaussMI ConditionalMNLogit conditional_mnlogit yule_walker Cauchy InverseSquared LogC LogLog "
    "NegativeBinomial cauchy inverse_squared logc loglog nbinom cov_nearest NullDistribution RegressionFDR "
    "binom_test_reject_interval binom_tost_reject_interval confint_mvmean_fromstats corr_clipped corr_nearest "
    "corr_nearest_factor corr_normal_scores corr_quadrant corr_thresholded cov_nearest_factor_homog f2_to_wellek "
    "fstat_to_wellek local_fdr_correction pesaran_timmermann simulate_power_equivalence_oneway transform_corr_normal "
    "wellek_to_f2 ArmaProcess DynamicFactor DynamicFactorMQ LocalProjections MarkovAutoregression MarkovRegression "
    "UnobservedComponents add_trend arma_generate_sample bds breakvar_heteroskedasticity_test hamilton_filter lagmat "
    "lagmat2ds pacf_burg pacf_ols pccf x13_arima_analysis x13_arima_select_order HuberScale MScale hubers_scale "
    "KernelCensoredReg cdf_kernel_asym pdf_kernel_asym").split()


def test_the_hand_over_list_is_the_deep_checks_list():
    assert len(HAND_OVER_FINE) == 60
    if COVERAGE.exists():  # the audit's own file, on the laptop where it was made
        with COVERAGE.open(encoding="utf-8") as f:
            listed = [r["name"] for r in csv.DictReader(f) if r["deep_judgement"] == "hand-over fine"]
        assert sorted(listed) == sorted(HAND_OVER_FINE)


@pytest.mark.parametrize("name", HAND_OVER_FINE)
def test_names_left_to_statsmodels_hand_over_with_the_exact_call(name, capsys):
    text = said(name, capsys)
    assert "is a name from other tools" in text, text
    assert "table.as_pandas()" in text and _statsmodels_calls(pointer("table", name)), text


def _statsmodels_calls(written):
    """Each statsmodels call a pointer writes (sm.QIF(...), smf.glm(...), statsmodels.x.y(...)), as text."""
    found = []
    for m in re.finditer(r"(?<![\w.])(sm|smf|statsmodels)\.[\w.]+\(", written):
        depth, i = 1, m.end()
        while i < len(written) and depth:
            depth += {"(": 1, ")": -1}.get(written[i], 0)
            i += 1
        found.append(written[m.start():i])
    return found


def _resolve(node):
    """The statsmodels object a call's name stands for: sm.tsa.SARIMAX -> statsmodels.tsa.api.SARIMAX."""
    parts = []
    while isinstance(node, ast.Attribute):
        parts.append(node.attr)
        node = node.value
    roots = {"sm": "statsmodels.api", "smf": "statsmodels.formula.api", "statsmodels": "statsmodels"}
    obj, path = importlib.import_module(roots[node.id]), roots[node.id]
    for part in reversed(parts):
        if not hasattr(obj, part):
            path = f"{path}.{part}"
            obj = importlib.import_module(path)
        else:
            obj, path = getattr(obj, part), f"{path}.{part}"
    return obj


def _all_new_statsmodels_calls():
    from simplydata import _other_names as names

    lists = [getattr(names, n, None) for n in ("_STATSMODELS_TABLE", "_STATSMODELS_HAND_OVERS", "_STATSMODELS_SDATA")]
    assert all(lists), "the statsmodels pointer lists are missing"
    return sorted({c for found in lists for written, _ in found for c in _statsmodels_calls(written)})


def test_the_statsmodels_pointer_calls_are_checked():
    assert len(_all_new_statsmodels_calls()) > 60


def _calls_or_none():
    try:
        return _all_new_statsmodels_calls()
    except AssertionError:  # code without the lists: test_the_statsmodels_pointer_calls_are_checked fails instead
        return []


@pytest.mark.parametrize("call", _calls_or_none())
def test_every_statsmodels_call_a_pointer_names_exists_with_its_options(call):
    tree = ast.parse(call, mode="eval").body
    function = _resolve(tree.func)
    assert callable(function), call
    target = function.__init__ if inspect.isclass(function) else function
    parameters = inspect.signature(target).parameters
    if any(p.kind is p.VAR_KEYWORD for p in parameters.values()):
        return
    unknown = [k.arg for k in tree.keywords if k.arg not in parameters]
    assert not unknown, f"{call}: {unknown} are not options of it"
