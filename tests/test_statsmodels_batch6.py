"""statsmodels batch 6 (approved by Manish 2026-12-03, "with your recommendations"): equivalence, power and rates.
Every number is compared with its parent package (statsmodels) directly, and with R where R has the method.

Step 0 first: the coordinator's follow-ups from the check of batches 1-5 (2026-12-03).
- (a) the batch 4 links take robust_errors= (statsmodels GLM cov_type="HC0" or "cluster") and interval=
  (conf_int(alpha=)); interval_by="profile" stays refused and names the parent's limit;
- (b) split_gap_between= with interval= stays refused: statsmodels OaxacaBlinder.two_fold(std=True) gives only
  bootstrap standard errors, no interval at a level; the message names that limit.
"""
import re

import numpy as np
import pandas as pd
import pytest

import simplydata as sdata
from simplydata import SimplydataError

ENGINES = [False, True]


def _example(name, fast=False):
    with sdata.hide_answer_lines():
        frame = sdata.get_example(name).as_pandas()
    return sdata.table(frame, fast=fast), frame


def _x(frame, using):
    import statsmodels.api as sm

    return sm.add_constant(frame[using].to_numpy(float), has_constant="add")


def _said(capsys):
    return " ".join(capsys.readouterr().out.split())


# ================================================================ step 0 (a): the batch 4 links
def _no_minus():
    """Yes/no rows whose chance of no is exp(-0.3 - x) (as in test_statsmodels_batch4.py)."""
    rng = np.random.default_rng(4)
    x = rng.uniform(0, 1, 300)
    return pd.DataFrame({"x": x, "y": np.where(rng.uniform(size=300) < np.exp(-0.3 - x), "no", "yes")})


def _link_case(link, fast):
    if link == "log of one minus":
        frame = _no_minus()
        frame["school"] = np.repeat([f"s{i}" for i in range(15)], 20)
        return sdata.table(frame, fast=fast), frame, "y", ["x"]
    table, frame = _example("school", fast)
    return table, frame, "passed", ["hours"]


@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("link, statsmodels_link", [("cauchit", "Cauchy"), ("log-log", "LogLog"),
                                                    ("log of one minus", "LogC")])
def test_0a_batch4_links_take_robust_errors_hc0_and_interval(fast, link, statsmodels_link, capsys):
    import statsmodels.api as sm

    table, frame, column, using = _link_case(link, fast)
    got = table.explain(column, using=using, outcome="yes or no", link=link, robust_errors=True,
                        interval=90).as_pandas()
    y = (frame[column] == "yes").to_numpy(float)
    parent = sm.GLM(y, _x(frame, using), family=sm.families.Binomial(
        link=getattr(sm.families.links, statsmodels_link)())).fit(method="IRLS", tol=1e-10, maxiter=50,
                                                                  cov_type="HC0")
    assert list(got["standard error"]) == pytest.approx(list(parent.bse), rel=1e-7)
    ends = np.asarray(parent.conf_int(alpha=0.10))
    assert list(got["90 % CI low"]) == pytest.approx(list(ends[:, 0]), rel=1e-7)
    assert list(got["90 % CI high"]) == pytest.approx(list(ends[:, 1]), rel=1e-7)
    assert list(got["p-value"]) == pytest.approx(list(parent.pvalues), rel=1e-6)
    said = _said(capsys)
    assert 'statsmodels GLM fit(cov_type="HC0")' in said and "z-tests and 90 % intervals" in said


@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("link, statsmodels_link", [("cauchit", "Cauchy"), ("log-log", "LogLog"),
                                                    ("log of one minus", "LogC")])
def test_0a_batch4_links_take_a_cluster_column(fast, link, statsmodels_link, capsys):
    import statsmodels.api as sm

    table, frame, column, using = _link_case(link, fast)
    got = table.explain(column, using=using, outcome="yes or no", link=link, robust_errors="school").as_pandas()
    y = (frame[column] == "yes").to_numpy(float)
    codes = np.unique(frame["school"].astype(str), return_inverse=True)[1]
    parent = sm.GLM(y, _x(frame, using), family=sm.families.Binomial(
        link=getattr(sm.families.links, statsmodels_link)())).fit(method="IRLS", tol=1e-10, maxiter=50,
                                                                  cov_type="cluster", cov_kwds={"groups": codes})
    assert list(got["standard error"]) == pytest.approx(list(parent.bse), rel=1e-7)
    ends = np.asarray(parent.conf_int(alpha=0.05))
    assert list(got["95 % CI low"]) == pytest.approx(list(ends[:, 0]), rel=1e-7)
    assert 'statsmodels GLM fit(cov_type="cluster")' in _said(capsys)


@pytest.mark.parametrize("fast", ENGINES)
def test_0a_negative_binomial_link_takes_robust_errors(fast):
    import statsmodels.api as sm
    from statsmodels.discrete.discrete_model import NegativeBinomial

    table, frame = _example("school", fast)
    got = table.explain("days_absent", using=["hours"], outcome="counts that vary a lot", link="negative binomial",
                        robust_errors=True).as_pandas()
    y, X = frame["days_absent"].to_numpy(float), _x(frame, ["hours"])
    model = NegativeBinomial(y, X, loglike_method="nb2")
    first = model.fit(method="bfgs", maxiter=5000, gtol=1e-10, disp=0)
    alpha = model.fit(start_params=first.params, method="newton", maxiter=200, disp=0).params[-1]
    parent = sm.GLM(y, X, family=sm.families.NegativeBinomial(
        alpha=alpha, link=sm.families.links.NegativeBinomial(alpha=alpha))).fit(method="IRLS", tol=1e-10, maxiter=50,
                                                                                cov_type="HC0")
    assert list(got["standard error"]) == pytest.approx(list(parent.bse), rel=1e-5)


def test_0a_cauchit_robust_errors_equal_r_sandwich_meat_with_the_observed_bread(needs_r):
    """R sandwich::vcovHC and vcovCL build the bread from the expected information (glm's working weights);
    statsmodels GLM's robust covariance uses the observed Hessian. The two differ for a link that is not the
    canonical one (cauchit here: 0.718 against R's 0.696 for the intercept). R's meat (meat(), meatCL(type = "HC1"),
    which holds the cluster adjustment) put between statsmodels' observed bread gives simplydata's errors."""
    import statsmodels.api as sm

    from simplydata._r import r_call

    table, frame = _example("school")
    hc0 = table.explain("passed", using=["hours"], outcome="yes or no", link="cauchit",
                        robust_errors=True).as_pandas()
    cl = table.explain("passed", using=["hours"], outcome="yes or no", link="cauchit",
                       robust_errors="school").as_pandas()
    y, X = (frame["passed"] == "yes").to_numpy(float), _x(frame, ["hours"])
    r = r_call("m <- glm(y ~ x, family = binomial('cauchit'), control = glm.control(epsilon = 1e-14, maxit = 100)); "
               "list(a = unname(sandwich::meat(m)) * nobs(m), "
               "b = unname(sandwich::meatCL(m, cluster = ~g, type = 'HC1')) * nobs(m), "
               "c = unname(sqrt(diag(sandwich::vcovHC(m, type = 'HC0')))))", packages=("sandwich",),
               y=y, x=frame["hours"].to_numpy(float), g=frame["school"].astype(str).to_numpy())
    model = sm.GLM(y, X, family=sm.families.Binomial(link=sm.families.links.Cauchy()))
    fitted = model.fit(method="IRLS", tol=1e-10, maxiter=50)
    bread = np.linalg.inv(-model.hessian(fitted.params, observed=True))
    for got, meat in ((hc0, r["a"]), (cl, r["b"])):
        cov = bread @ np.asarray(meat, dtype=float).reshape(2, 2) @ bread
        assert list(got["standard error"]) == pytest.approx(list(np.sqrt(np.diag(cov))), rel=1e-6)
    # the cause of the difference from R's own vcovHC: the bread alone
    assert hc0["standard error"].iloc[0] == pytest.approx(0.7175, abs=1e-4)
    assert float(np.asarray(r["c"])[0]) == pytest.approx(0.6960, abs=1e-4)


@pytest.mark.parametrize("kind", ["HC1", "HC2", "HC3"])
def test_0a_other_sandwiches_name_the_parents_limit(kind):
    table, _ = _example("school")
    with pytest.raises(SimplydataError, match=re.escape(
            "statsmodels GLM, has only the HC0 sandwich for a GLM (asked for HC1, HC2 or HC3 it gives the HC0 numbers)")
            ) as error:
        table.explain("passed", using=["hours"], outcome="yes or no", link="cauchit", robust_errors=kind)
    assert 'For example, table.explain("passed", using=["hours"], outcome="yes or no", link="cauchit", ' \
           "robust_errors=True)" in str(error.value)


def test_0a_profile_intervals_stay_refused_and_name_the_parents_limit():
    table, _ = _example("school")
    with pytest.raises(SimplydataError, match=re.escape(
            'link="cauchit" cannot be used with interval_by="profile": the parent, statsmodels GLM, gives Wald '
            "intervals only (its conf_int() has no profile likelihood)")):
        table.explain("passed", using=["hours"], outcome="yes or no", link="cauchit", interval_by="profile")


# ================================================================ step 0 (b): the gap split and interval=
def test_0b_gap_split_with_interval_names_the_parents_limit():
    table, _ = _example("school")
    with pytest.raises(SimplydataError, match=re.escape(
            "statsmodels OaxacaBlinder.two_fold(std=True), gives only bootstrap standard errors")) as error:
        table.explain("marks", using=["hours", "sleep"], split_gap_between="breakfast", interval=90)
    assert 'For example, table.explain("marks", using=["hours", "sleep"], split_gap_between="breakfast")' in \
        str(error.value)


# ================================================================ batch 6 helpers
def _rows(result):
    return result.as_pandas()


def _quiet(make):
    import contextlib
    import io

    with contextlib.redirect_stdout(io.StringIO()):
        return make()


def _passed(frame):
    return int((frame["passed"] == "yes").sum()), len(frame)


# ================================================================ 6.1 one percent: equivalence and the z version
@pytest.mark.parametrize("fast", ENGINES)
def test_6_1_same_within_is_statsmodels_binom_tost(fast, capsys):
    from scipy import stats
    from statsmodels.stats.proportion import binom_tost

    table, frame = _example("school", fast)
    got = _rows(table.compare_percent_to("passed", value="yes", percent=50, same_within=10)).iloc[0]
    hits, n = _passed(frame)
    p, p_low, p_high = binom_tost(hits, n, 0.40, 0.60)
    assert got["p-value"] == pytest.approx(float(p), rel=1e-12)
    assert got["p-value against the low margin"] == pytest.approx(float(p_low), rel=1e-12)
    assert got["p-value against the high margin"] == pytest.approx(float(p_high), rel=1e-12)
    ci = stats.binomtest(hits, n).proportion_ci(confidence_level=0.90, method="exact")
    assert got["difference 90 % CI low"] == pytest.approx(ci.low * 100 - 50, rel=1e-12)
    assert got["difference 90 % CI high"] == pytest.approx(ci.high * 100 - 50, rel=1e-12)
    assert (got["margin low"], got["margin high"], got["answer"]) == (-10.0, 10.0, "the data cannot tell")
    assert "statsmodels binom_tost()" in _said(capsys)


@pytest.mark.parametrize("fast", ENGINES)
def test_6_1_lopsided_margin_and_formula_are_statsmodels_proportions_ztost(fast):
    from statsmodels.stats.proportion import proportion_confint, proportions_ztost

    table, frame = _example("school", fast)
    got = _rows(table.compare_percent_to("passed", value="yes", percent=45, same_within=[-5, 10],
                                         p_value_by="formula")).iloc[0]
    hits, n = _passed(frame)
    p, low, high = proportions_ztost(hits, n, 0.40, 0.55, prop_var="limits")
    assert got["p-value"] == pytest.approx(float(p), rel=1e-12)
    assert got["p-value against the low margin"] == pytest.approx(float(low[1]), rel=1e-12)
    assert got["p-value against the high margin"] == pytest.approx(float(high[1]), rel=1e-12)
    wilson = proportion_confint(hits, n, alpha=0.10, method="wilson")
    assert [got["difference 90 % CI low"], got["difference 90 % CI high"]] == pytest.approx(
        [wilson[0] * 100 - 45, wilson[1] * 100 - 45], rel=1e-12)
    assert got["test"] == "two one-sided tests (TOST, z)"


@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("sides, extra, alternative", [(2, {}, "two-sided"),
                                                       (1, {"higher": "percent"}, "larger")])
def test_6_1_p_value_by_formula_is_statsmodels_proportions_ztest(fast, sides, extra, alternative, capsys):
    from statsmodels.stats.proportion import proportions_ztest

    table, frame = _example("school", fast)
    got = _rows(table.compare_percent_to("passed", value="yes", percent=50, p_value_by="formula", sides=sides,
                                         **extra)).iloc[0]
    hits, n = _passed(frame)
    z, p = proportions_ztest(hits, n, value=0.5, prop_var=0.5, alternative=alternative)
    assert (got["statistic name"], got["test"]) == ("z", "z-test of one percent")
    assert got["statistic"] == pytest.approx(float(z), rel=1e-12)
    assert got["p-value"] == pytest.approx(float(p), rel=1e-12)
    assert "statsmodels proportions_ztest() with the variance at 50 %" in _said(capsys)


def test_6_1_equals_r_binom_test_and_prop_test(needs_r):
    from simplydata._r import r_call

    table, frame = _example("school")
    hits, n = _passed(frame)
    exact = _rows(table.compare_percent_to("passed", value="yes", percent=50, same_within=10)).iloc[0]
    z_tost = _rows(table.compare_percent_to("passed", value="yes", percent=50, same_within=10,
                                            p_value_by="formula")).iloc[0]
    z = _rows(table.compare_percent_to("passed", value="yes", percent=50, p_value_by="formula")).iloc[0]
    r = r_call("list(a = binom.test(x, n, 0.4, alternative = 'greater')$p.value, "
               "b = binom.test(x, n, 0.6, alternative = 'less')$p.value, "
               "c = prop.test(x, n, 0.4, alternative = 'greater', correct = FALSE)$p.value, "
               "d = prop.test(x, n, 0.6, alternative = 'less', correct = FALSE)$p.value, "
               "e = prop.test(x, n, 0.5, correct = FALSE)$p.value, "
               "f = unlist(prop.test(x, n, correct = FALSE, conf.level = 0.9)$conf.int))", x=hits, n=n)
    assert exact["p-value against the low margin"] == pytest.approx(float(np.asarray(r["a"])[0]), rel=1e-10)
    assert exact["p-value against the high margin"] == pytest.approx(float(np.asarray(r["b"])[0]), rel=1e-10)
    assert z_tost["p-value against the low margin"] == pytest.approx(float(np.asarray(r["c"])[0]), rel=1e-10)
    assert z_tost["p-value against the high margin"] == pytest.approx(float(np.asarray(r["d"])[0]), rel=1e-10)
    assert z["p-value"] == pytest.approx(float(np.asarray(r["e"])[0]), rel=1e-10)
    # R prop.test(correct = FALSE)'s interval is Wilson's, the one that goes with the score tests
    assert [z_tost["difference 90 % CI low"], z_tost["difference 90 % CI high"]] == pytest.approx(
        list(np.asarray(r["f"]) * 100 - 50), rel=1e-10)


@pytest.mark.parametrize("extra, said", [
    (dict(same_within=10, sides=1, higher="percent"), "leave out sides=, higher= and lower="),
    (dict(same_within=10, interval_by="wilson"), "so leave out interval_by="),
    (dict(same_within=55), "same_within= reaches outside 0 to 100 %"),
    (dict(p_value_by="shuffling"), 'does not know p_value_by="shuffling".\nYou can use: "exact", "formula"'),
])
def test_6_1_refusals_name_the_option(extra, said):
    table, _ = _example("school")
    with pytest.raises(SimplydataError, match=re.escape(said)) as error:
        table.compare_percent_to("passed", value="yes", percent=50, **extra)
    if "same_within" in extra and extra["same_within"] == 10:
        assert 'For example, table.compare_percent_to("passed", value=\'yes\', percent=50, same_within=10)' in \
            str(error.value)


def test_6_1_pointers_name_the_word(capsys):
    sdata.help("proportions_ztest")
    text = _said(capsys)
    assert 'compare_percent_to("passed", value="yes", percent=50, p_value_by="formula")' in text, text
    for name in ("binom_tost", "proportions_ztost"):
        sdata.help(name)
        assert 'same_within=10' in _said(capsys)
    sdata.help("binom_tost_reject_interval")
    text = _said(capsys)
    assert "sm.stats.binom_tost_reject_interval(0.4, 0.6, 180)" in text and "same_within=10" in text


def test_6_1_proportions_ztest_pointer_call_runs_and_is_statsmodels():
    from statsmodels.stats.proportion import proportions_ztest

    from simplydata._other_names import OTHER_NAMES

    written = OTHER_NAMES["table"]["proportions_ztest"]
    call = written[:written.index(")") + 1]
    got = _quiet(lambda: eval(call, {"table": sdata.get_example("school")})).as_pandas().iloc[0]  # noqa: S307
    assert got["p-value"] == pytest.approx(float(proportions_ztest(78, 180, value=0.5, prop_var=0.5)[1]), rel=1e-12)


# ================================================================ 6.2 power of the equivalence test of one percent
@pytest.mark.parametrize("test_method, function", [(None, "power_binom_tost"), ("z", "power_ztost_prop")])
def test_6_2_power_is_statsmodels_and_the_number_is_the_first_that_reaches_it(test_method, function):
    from statsmodels.stats import proportion

    extra = {} if test_method is None else {"test_method": test_method}
    got = _rows(_quiet(lambda: sdata.find_how_many_needed(for_test="compare_percent_to", percents=[50],
                                                          same_within=10, **extra))).iloc[0]

    def power(n):
        if function == "power_binom_tost":
            return float(proportion.power_binom_tost(0.4, 0.6, n, p_alt=0.5, alpha=0.05))
        return float(proportion.power_ztost_prop(0.4, 0.6, n, 0.5, alpha=0.05)[0])

    n = int(got["values per group"])
    assert power(n) >= 0.8 > max(power(m) for m in range(1, n))
    assert got["power with that many"] == pytest.approx(power(n), rel=1e-12)
    assert got["function"] == f"statsmodels {function}()"
    chance = _rows(_quiet(lambda: sdata.find_chance_of_finding(for_test="compare_percent_to", percents=[50],
                                                               same_within=10, values_per_group=150,
                                                               difference=3, **extra))).iloc[0]
    if function == "power_binom_tost":
        want = proportion.power_binom_tost(0.4, 0.6, 150, p_alt=0.53, alpha=0.05)
    else:
        want = proportion.power_ztost_prop(0.4, 0.6, 150, 0.53, alpha=0.05)[0]
    assert chance["power"] == pytest.approx(float(want), rel=1e-12)


@pytest.mark.parametrize("extra, said", [
    (dict(percents=[50]), "give same_within="),
    (dict(percents=[50, 60], same_within=10), "percents= as one percent"),
    (dict(percents=[50], same_within=10, difference=12), "must lie inside the margin"),
    (dict(percents=[50], same_within=10, test_method="cohen's h"), "test_method"),
])
def test_6_2_refusals(extra, said):
    with pytest.raises(SimplydataError, match=re.escape(said)):
        sdata.find_how_many_needed(for_test="compare_percent_to", **extra)


# ================================================================ 6.3 power for rates
def _rates():
    from statsmodels.stats import rates

    return rates


@pytest.mark.parametrize("options, call", [
    (dict(rates=[0.3, 0.2], time=2),
     lambda r, n: r.power_poisson_ratio_2indep(0.3, 0.2, n, exposure=2, value=1, alternative="two-sided",
                                               return_results=False)),
    (dict(rates=[0.3, 0.2], time=2, sides=1),
     lambda r, n: r.power_poisson_ratio_2indep(0.3, 0.2, n, exposure=2, value=1, alternative="larger",
                                               return_results=False)),
    (dict(rates=[0.3, 0.29], time=2, same_within=1.25),
     lambda r, n: r.power_equivalence_poisson_2indep(0.3, 0.29, n, 0.8, 1.25, exposure=2)),
    (dict(rates=[0.3, 0.2], outcome="counts that vary a lot", extra_spread=0.5),
     lambda r, n: r.power_negbin_ratio_2indep(0.3, 0.2, n, value=1, dispersion=0.5, alternative="two-sided",
                                              return_results=False)),
    (dict(rates=[0.3, 0.3], outcome="counts that vary a lot", extra_spread=0.5, same_within=[0.8, 1.3]),
     lambda r, n: r.power_equivalence_neginb_2indep(0.3, 0.3, n, 0.8, 1.3, dispersion=0.5)),
    (dict(rates=[0.3], difference=0.1),
     lambda r, n: r.power_poisson_diff_2indep(0.3, 0.2, n, alternative="two-sided", return_results=False)),
])
def test_6_3_power_for_rates_is_statsmodels(options, call):
    rates = _rates()
    got = _rows(_quiet(lambda: sdata.find_how_many_needed(for_test="compare_rates", **options))).iloc[0]
    n = int(got["values per group"])
    assert float(call(rates, n)) >= 0.8 > float(call(rates, n - 1))
    assert got["power with that many"] == pytest.approx(float(call(rates, n)), rel=1e-12)
    assert got["values in all"] == 2 * n
    chance = _rows(_quiet(lambda: sdata.find_chance_of_finding(for_test="compare_rates", values_per_group=120,
                                                               **options))).iloc[0]
    assert chance["power"] == pytest.approx(float(call(rates, 120)), rel=1e-12)


def test_6_3_rate_rows_name_the_rates_and_the_spread():
    got = _rows(_quiet(lambda: sdata.find_how_many_needed(for_test="compare_rates", rates=[0.3, 0.2],
                                                          outcome="counts that vary a lot", extra_spread=0.5))).iloc[0]
    assert (got["rate 1"], got["rate 2"], got["time"], got["extra spread"]) == (0.3, 0.2, 1.0, 0.5)
    assert got["outcome"] == "counts that vary a lot"
    assert got["function"] == "statsmodels power_negbin_ratio_2indep()"


@pytest.mark.parametrize("extra, said", [
    (dict(rates=[0.3, 0.2], extra_spread=0.5), 'give outcome="counts that vary a lot" too'),
    (dict(rates=[0.3, 0.2], outcome="counts that vary a lot"), "needs extra_spread="),
    (dict(rates=[0.3], difference=0.1, time=2), "leave out same_within=, time="),
    (dict(rates=[0.3, 0.2], difference=0.1), "for the test of the difference of the rates give one rate"),
    (dict(rates=[0.3, 0.2], same_within=1.25), "must lie inside the margin"),
    (dict(rates=[0.3, 0.2], outcome="numbers with a log link"),
     'does not know outcome="numbers with a log link".\nYou can use: "counts", "counts that vary a lot"'),
])
def test_6_3_refusals(extra, said):
    with pytest.raises(SimplydataError, match=re.escape(said)):
        sdata.find_how_many_needed(for_test="compare_rates", **extra)


def test_6_3_rates_options_go_with_compare_rates_only():
    with pytest.raises(SimplydataError, match=re.escape('rates= goes with for_test="compare_rates"')):
        sdata.find_how_many_needed(effect_size=0.5, rates=[0.3, 0.2])
    with pytest.raises(SimplydataError, match=re.escape('extra_spread= goes with for_test="compare_rates"')):
        sdata.find_how_many_needed(effect_size=0.5, extra_spread=0.5)


# ================================================================ 6.4 equivalence of several groups
@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("test_method, use_var", [(None, "unequal"), ("anova", "equal")])
def test_6_4_several_averages_is_statsmodels_wellek(fast, test_method, use_var, capsys):
    from statsmodels.stats.oneway import equivalence_oneway

    table, frame = _example("school", fast)
    extra = {} if test_method is None else {"test_method": test_method}
    got = _rows(table.compare_averages_of("marks", for_each_group_in="class", same_within=0.5, **extra)).iloc[0]
    used = frame.dropna(subset=["marks", "class"])
    groups = [used.loc[used["class"] == g, "marks"].to_numpy(float) for g in sorted(used["class"].unique())]
    want = equivalence_oneway(groups, 0.5, use_var=use_var, margin_type="wellek")
    assert got["p-value"] == pytest.approx(float(want.pvalue), rel=1e-12)
    assert got["statistic"] == pytest.approx(float(want.statistic), rel=1e-12)
    assert (got["degrees of freedom 1"], got["degrees of freedom 2"]) == pytest.approx(tuple(want.df), rel=1e-12)
    assert got["effect size name"] == "Wellek's psi squared"
    assert got["effect size"] == pytest.approx(float(want.effectsize), rel=1e-12)
    assert (got["margin"], got["answer"]) == (0.5, "the same within the margin")
    assert "Wellek's psi, in standard deviations" in _said(capsys)


@pytest.mark.parametrize("fast", ENGINES)
def test_6_4_several_spreads_is_statsmodels_equivalence_scale_oneway(fast):
    from statsmodels.stats.oneway import equivalence_scale_oneway, wellek_to_f2

    table, frame = _example("school", fast)
    got = _rows(table.compare_spreads_of("marks", for_each_group_in="class", same_within=0.5)).iloc[0]
    used = frame.dropna(subset=["marks", "class"])
    groups = [used.loc[used["class"] == g, "marks"].to_numpy(float) for g in sorted(used["class"].unique())]
    want = equivalence_scale_oneway(groups, wellek_to_f2(0.5, 3))
    assert got["p-value"] == pytest.approx(float(want.pvalue), rel=1e-12)
    assert got["statistic"] == pytest.approx(float(want.statistic), rel=1e-12)
    assert got["effect size"] == pytest.approx(float(want.effectsize), rel=1e-12)
    assert got["effect size name"] == "Cohen's f squared"


@pytest.mark.parametrize("effect_size", [None, 0.1])
def test_6_4_power_of_several_averages_is_statsmodels_power_equivalence_oneway(effect_size):
    from statsmodels.stats.oneway import f2_to_wellek, power_equivalence_oneway

    extra = {} if effect_size is None else {"effect_size": effect_size}
    got = _rows(_quiet(lambda: sdata.find_how_many_needed(for_test="compare_averages", groups=3, same_within=0.5,
                                                          **extra))).iloc[0]
    alt = float(f2_to_wellek((effect_size or 0) ** 2, 3))

    def power(n):
        return float(power_equivalence_oneway(alt, 0.5, 3 * n, n_groups=3, margin_type="wellek"))

    n = int(got["values per group"])
    assert power(n) >= 0.8 > power(n - 1)
    assert got["values in all"] == 3 * n
    chance = _rows(_quiet(lambda: sdata.find_chance_of_finding(for_test="compare_averages", groups=4,
                                                               same_within=0.4, values_per_group=50))).iloc[0]
    assert chance["power"] == pytest.approx(float(power_equivalence_oneway(0.0, 0.4, 200, n_groups=4,
                                                                           margin_type="wellek")), rel=1e-12)


@pytest.mark.parametrize("call, said", [
    (lambda t: t.compare_averages_of("marks", for_each_group_in="class", same_within=5),
     "the margin is Wellek's psi, in standard deviations (not in the data's units)"),
    (lambda t: t.compare_averages_of("marks", for_each_group_in="class", same_within=[-1, 1]), "is one number"),
    (lambda t: t.compare_averages_of("marks", for_each_group_in="class", same_within=0.5, interval=90),
     "interval=90 cannot be used here"),
    (lambda t: t.compare_averages_of("marks", for_each_group_in="class", same_within=0.5, based_on="ranks"),
     "leave out based_on= and p_value_by="),
    (lambda t: t.compare_spreads_of("marks", for_each_group_in="class", same_within=0.5, test_method="bartlett"),
     "leave out test_method="),
    (lambda t: t.compare_spreads_of("marks", for_each_group_in="class", same_within=2),
     "with compare_spreads_of the margin is Wellek's psi"),
])
def test_6_4_refusals_name_the_scale_and_give_a_call(call, said):
    table, _ = _example("school")
    with pytest.raises(SimplydataError, match=re.escape(said)):
        call(table)


def test_6_4_wellek_pointers_name_the_words(capsys):
    for name, words in (("equivalence_oneway", "compare_averages_of"), ("equivalence_scale_oneway",
                                                                         "compare_spreads_of"),
                        ("power_equivalence_oneway", "find_how_many_needed"), ("f2_to_wellek", "compare_averages_of"),
                        ("simulate_power_equivalence_oneway", "exactly four groups")):
        sdata.help(name)
        assert words in _said(capsys), name


def test_6_4_the_simulation_hand_over_call_runs_in_statsmodels():
    import statsmodels.api as sm

    from simplydata._other_names import OTHER_NAMES

    text = OTHER_NAMES["table"]["simulate_power_equivalence_oneway"]
    start = text.index("sm.stats.simulate_power_equivalence_oneway(")
    call = text[start:text.index(", 0.5)", start) + len(", 0.5)")]
    found = eval(call, {"sm": sm, "np": np})  # noqa: S307 - the pointer's own text
    assert np.asarray(found.pvalue).shape[0] == 1000


# ================================================================ 6.5 normal (z) power
def test_6_5_cohens_h_is_statsmodels_normal_ind_power():
    from statsmodels.stats.power import NormalIndPower
    from statsmodels.stats.proportion import proportion_effectsize

    got = _rows(_quiet(lambda: sdata.find_how_many_needed(for_test="compare_counts", percents=[30, 15],
                                                          test_method="cohen's h"))).iloc[0]
    h = proportion_effectsize(0.30, 0.15)
    exact = NormalIndPower().solve_power(effect_size=h, alpha=0.05, power=0.8)
    assert got["values per group (exact)"] == pytest.approx(float(exact), rel=1e-10)
    assert (got["values per group"], got["effect size name"]) == (119, "Cohen's h")
    chance = _rows(_quiet(lambda: sdata.find_chance_of_finding(for_test="compare_counts", percents=[30, 15],
                                                               test_method="Cohen's h", values_per_group=100))).iloc[0]
    assert chance["power"] == pytest.approx(float(NormalIndPower().power(h, 100, 0.05)), rel=1e-12)


@pytest.mark.parametrize("for_test, ratio", [("compare_averages", 1.0), ("compare_average_to", 0.0),
                                             ("compare_before_and_after", 0.0)])
def test_6_5_z_is_statsmodels_normal_ind_power(for_test, ratio):
    from statsmodels.stats.power import NormalIndPower, zt_ind_solve_power

    got = _rows(_quiet(lambda: sdata.find_how_many_needed(for_test=for_test, difference=5, spread=10,
                                                          test_method="z"))).iloc[0]
    exact = NormalIndPower().solve_power(effect_size=0.5, alpha=0.05, power=0.8, ratio=ratio)
    assert got["values per group (exact)"] == pytest.approx(float(exact), rel=1e-10)
    if ratio == 1.0:
        assert got["values per group (exact)"] == pytest.approx(float(zt_ind_solve_power(0.5, None, 0.05, 0.8)),
                                                                rel=1e-10)
    one = _rows(_quiet(lambda: sdata.find_chance_of_finding(for_test=for_test, effect_size=0.4, sides=1,
                                                            test_method="z", values_per_group=40))).iloc[0]
    want = NormalIndPower().power(0.4, 40, 0.05, ratio=ratio, alternative="larger")
    assert one["power"] == pytest.approx(float(want), rel=1e-12)


def test_6_5_equals_r_pwr(needs_r):
    from simplydata._r import r_call

    h = _rows(_quiet(lambda: sdata.find_how_many_needed(for_test="compare_counts", percents=[30, 15],
                                                        test_method="cohen's h"))).iloc[0]
    z = _rows(_quiet(lambda: sdata.find_how_many_needed(for_test="compare_average_to", effect_size=0.5,
                                                        test_method="z"))).iloc[0]
    zc = _rows(_quiet(lambda: sdata.find_chance_of_finding(for_test="compare_average_to", effect_size=0.5,
                                                           test_method="z", values_per_group=20))).iloc[0]
    r = r_call("list(a = pwr::pwr.2p.test(h = pwr::ES.h(0.30, 0.15), power = 0.8)$n, "
               "b = pwr::pwr.norm.test(d = 0.5, power = 0.8)$n, c = pwr::pwr.norm.test(d = 0.5, n = 20)$power)",
               packages=("pwr",))
    assert h["values per group (exact)"] == pytest.approx(float(np.asarray(r["a"])[0]), rel=1e-5)
    assert z["values per group (exact)"] == pytest.approx(float(np.asarray(r["b"])[0]), rel=1e-5)
    assert zc["power"] == pytest.approx(float(np.asarray(r["c"])[0]), rel=1e-10)


@pytest.mark.parametrize("for_test", ["compare_averages", "compare_average_to"])
def test_6_5_the_z_power_sentence_has_one_comma_before_using(for_test, capsys):
    """Book chapter 15 (2026-12-16): the sentence read "with the standard deviation known,, using"."""
    sdata.find_chance_of_finding(for_test=for_test, effect_size=0.4, sides=1, test_method="z", values_per_group=40)
    text = capsys.readouterr().out
    assert "with the standard deviation known, using a one-sided z-test" in text
    assert ",," not in text


def test_6_3_the_rates_sentence_names_the_time_and_the_extra_spread(capsys):
    """Book chapter 15 (2026-12-16): time=2 and extra_spread=0.5 change the answer, so the printout names them."""
    sdata.find_how_many_needed(for_test="compare_rates", rates=[0.3, 0.2], time=2)
    text = capsys.readouterr().out
    assert "each value is followed for time=2 units of time" in text
    sdata.find_how_many_needed(for_test="compare_rates", rates=[0.3, 0.2], outcome="counts that vary a lot",
                               extra_spread=0.5)
    text = capsys.readouterr().out
    assert "(negative binomial counts, extra spread 0.5)" in text
    assert "time=1 unit of time" in text


def test_6_3_rates_note_says_one_unit_and_what_extra_spread_is(capsys):
    """Book chapter 15 fix round (2026-12-17): time=1 read "1 units"; extra_spread= is alpha = 1/theta, not theta."""
    sdata.find_how_many_needed(for_test="compare_rates", rates=[0.3, 0.2], time=1)
    text = capsys.readouterr().out
    assert "Note: each value is followed for time=1 unit of time (the unit of the rates)." in text
    assert "units" not in text
    sdata.find_how_many_needed(for_test="compare_rates", rates=[0.3, 0.2], outcome="counts that vary a lot",
                               extra_spread=0.5, time=2)
    text = capsys.readouterr().out
    assert "time=2 units of time" in text
    assert ("Note: extra_spread= is the negative binomial's alpha (statsmodels' dispersion): 1 divided by the theta "
            "that R's MASS::glm.nb() gives. 0 would mean Poisson counts.") in text


@pytest.mark.parametrize("extra, said", [
    (dict(for_test="compare_counts", effect_size=0.3, test_method="z"), 'test_method="z" plans a z-test of averages'),
    (dict(effect_size=0.5, test_method="cohen's h"), "plans the comparison of two percents"),
    (dict(effect_size=0.5, test_method="z", same_within=5, spread=10), "leave out one of them"),
    (dict(effect_size=0.5, test_method="z", groups=3), "groups= does not go with this plan"),
])
def test_6_5_refusals(extra, said):
    with pytest.raises(SimplydataError, match=re.escape(said)):
        sdata.find_how_many_needed(**extra)


def test_6_5_normal_ind_power_pointer_names_the_new_value(capsys):
    for name in ("NormalIndPower", "zt_ind_solve_power", "pwr.norm.test"):
        sdata.help(name)
        text = _said(capsys)
        assert "test_method=\"cohen's h\"" in text and 'test_method="z"' in text, name
    for name in ("power_binom_tost", "power_poisson_ratio_2indep", "power_negbin_ratio_2indep"):
        sdata.help(name)
        assert "find_how_many_needed(for_test=" in _said(capsys), name
