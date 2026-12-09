"""statsmodels batch 4 (approved by Manish 2026-12-03, "all seven with your recommendations"): GLM families, links and
count models, 4.1 to 4.9 of design_evidence_private/statsmodels_names_2026-12-02.md.

Each test compares the word with its parent package (statsmodels) called directly, and with R where R has the same
model (glm, statmod::tweedie, VGAM; skipped where those R packages are not installed), on both engines where a table
is involved. Each test failed on statsmodels-batch3 523d320 (the word refused the call or gave another answer) and
passes after its job."""
import re
import warnings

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

    return sm.add_constant(frame[using].to_numpy(float))


def _rows(result):
    return result.as_pandas().set_index("term")


def _quiet(fit):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        with np.errstate(all="ignore"):
            return fit()


def _count_fit(model):
    """The parent fitted as explain() fits every count model: BFGS, then Newton from there."""
    first = _quiet(lambda: model.fit(method="bfgs", maxiter=5000, gtol=1e-10, disp=0))
    return _quiet(lambda: model.fit(start_params=first.params, method="newton", maxiter=200, disp=0))


@pytest.fixture
def needs_vgam(needs_r):
    from simplydata._r import r_ready

    if not r_ready(("VGAM",)):
        pytest.skip("needs the R package VGAM (in the CI list since the statsmodels batches; skipped where it is not installed)")


@pytest.fixture
def needs_statmod(needs_r):
    from simplydata._r import r_ready

    if not r_ready(("statmod",)):
        pytest.skip("needs the R package statmod (in the CI list since the statsmodels batches; skipped where it is not installed)")


def _check_ratio_rows(got, labels, params, bse, pvalues, effect, rel=1e-9):
    for label, b, s, p in zip(labels, params, bse, pvalues):
        assert got.loc[label, f"log {effect}"] == pytest.approx(b, rel=rel)
        assert got.loc[label, effect] == pytest.approx(np.exp(b), rel=rel)
        assert got.loc[label, "standard error"] == pytest.approx(s, rel=rel)
        assert got.loc[label, "p-value"] == pytest.approx(p, rel=1e-6, abs=1e-300)


# ---------------------------------------------------------------- 4.1 Tweedie
@pytest.mark.parametrize("fast", ENGINES)
def test_4_1_positive_numbers_or_zero_is_statsmodels_tweedie(fast, capsys):
    import statsmodels.api as sm

    table, frame = _example("job_training", fast)
    got = _rows(table.explain("re78", using=["treat", "age"], outcome="positive numbers or zero"))
    parent = sm.GLM(frame["re78"].to_numpy(float), _x(frame, ["treat", "age"]),
                    family=sm.families.Tweedie(var_power=1.5, link=sm.families.links.Log())).fit(
        method="IRLS", tol=1e-10, maxiter=100, scale="X2", use_t=True)
    _check_ratio_rows(got, ["(intercept)", "treat", "age"], parent.params, parent.bse, parent.pvalues,
                      "ratio of averages")
    assert set(got["statistic name"]) == {"t"} and set(got["degrees of freedom"]) == {len(frame) - 3}
    out = capsys.readouterr().out
    assert "statmod::tweedie(var.power = 1.5, link.power = 0)" in out and "spread_power=1.5, the default" in out
    assert "gives no AIC for it (NA)" in out


@pytest.mark.parametrize("fast", ENGINES)
def test_4_1_spread_power_and_a_number_link_are_statsmodels_tweedie_power(fast, capsys):
    import statsmodels.api as sm

    table, frame = _example("job_training", fast)
    got = _rows(table.explain("re78", using=["treat"], outcome="positive numbers or zero", spread_power=1.3,
                              link=1 / 3))
    parent = sm.GLM(frame["re78"].to_numpy(float), _x(frame, ["treat"]),
                    family=sm.families.Tweedie(var_power=1.3, link=sm.families.links.Power(1 / 3))).fit(
        method="IRLS", tol=1e-10, maxiter=100, scale="X2", use_t=True)
    effect = "estimate (power 0.333333 scale)"
    assert list(got[effect]) == pytest.approx(list(parent.params), rel=1e-9)
    assert list(got["standard error"]) == pytest.approx(list(parent.bse), rel=1e-9)
    assert "link.power = 0.333333" in capsys.readouterr().out


def test_4_1_tweedie_equals_r_statmod(needs_statmod):
    from simplydata._r import r_call

    table, frame = _example("job_training")
    got = _rows(table.explain("re78", using=["treat", "age"], outcome="positive numbers or zero"))
    r = r_call("s <- summary(glm(y ~ treat + age, family = statmod::tweedie(var.power = 1.5, link.power = 0), "
               "control = glm.control(epsilon = 1e-14, maxit = 100))); list(b = unname(s$coefficients[, 1]), "
               "se = unname(s$coefficients[, 2]), p = unname(s$coefficients[, 4]))", packages=("statmod",),
               y=frame["re78"].to_numpy(float), treat=frame["treat"].to_numpy(float), age=frame["age"].to_numpy(float))
    # statsmodels' IRLS stops when the deviance changes by less than 1e-10 (relative), R's when by less than epsilon
    assert list(got["log ratio of averages"]) == pytest.approx(list(np.asarray(r["b"])), rel=1e-6)
    assert list(got["standard error"]) == pytest.approx(list(np.asarray(r["se"])), rel=1e-6)
    assert list(got["p-value"]) == pytest.approx(list(np.asarray(r["p"])), rel=1e-5)


@pytest.mark.parametrize("power, said", [(1, "above 1 and below 2"), (2, "above 1 and below 2"),
                                         (2.5, "above 1 and below 2"), (True, "spread_power= is a number"),
                                         ("1.5", "spread_power= is a number")])
def test_4_1_spread_power_of_tweedie_is_above_1_and_below_2(power, said):
    table, _ = _example("job_training")
    with pytest.raises(SimplydataError, match=said):
        table.explain("re78", using=["treat"], outcome="positive numbers or zero", spread_power=power)


def test_4_1_tweedie_refuses_negative_numbers_and_other_options():
    table = sdata.table(pd.DataFrame({"y": [0.0, 1.0, -2.0, 3.0, 0.0, 5.0], "x": [1.0, 2, 3, 4, 5, 6]}))
    with pytest.raises(SimplydataError, match="numbers of 0 or more"):
        table.explain("y", using=["x"], outcome="positive numbers or zero")
    table, _ = _example("job_training")
    with pytest.raises(SimplydataError, match=r"takes using=, link=, spread_power=, interval= and robust_errors=; "
                                              r"leave out weights="):
        table.explain("re78", using=["treat"], outcome="positive numbers or zero", weights="age")


# ---------------------------------------------------------------- 4.2 inverse Gaussian
@pytest.mark.parametrize("fast", ENGINES)
def test_4_2_long_tail_is_statsmodels_inverse_gaussian_with_a_log_link(fast, capsys):
    import statsmodels.api as sm

    table, frame = _example("school", fast)
    got = _rows(table.explain("marks", using=["hours"], outcome="positive numbers with a long tail"))
    y, X = frame["marks"].to_numpy(float), _x(frame, ["hours"])
    parent = sm.GLM(y, X, family=sm.families.InverseGaussian(link=sm.families.links.Log())).fit(
        method="IRLS", tol=1e-10, maxiter=100, scale="X2", use_t=True)
    _check_ratio_rows(got, ["(intercept)", "hours"], parent.params, parent.bse, parent.pvalues, "ratio of averages")
    out = capsys.readouterr().out
    assert "a longer tail than Gamma" in out and 'inverse.gaussian(link = "log")' in out
    # AIC as R logLik(): the dispersion taken as deviance / n, one more value
    llf = parent.family.loglike(y, parent.fittedvalues, scale=parent.deviance / len(y))
    assert f"AIC {_shown(-2 * llf + 2 * 3)}," in out


def _shown(value):
    from simplydata.table.stat_tests import _num

    return _num(float(value))


@pytest.mark.parametrize("link, r_link, statsmodels_link", [("inverse squared", "1/mu^2", "InverseSquared"),
                                                            ("inverse", "inverse", "InversePower"),
                                                            ("identity", "identity", "Identity")])
def test_4_2_long_tail_links_are_statsmodels(link, r_link, statsmodels_link):
    import statsmodels.api as sm

    table, frame = _example("school")
    got = table.explain("marks", using=["hours"], outcome="positive numbers with a long tail", link=link).as_pandas()
    parent = sm.GLM(frame["marks"].to_numpy(float), _x(frame, ["hours"]),
                    family=sm.families.InverseGaussian(link=getattr(sm.families.links, statsmodels_link)())).fit(
        method="IRLS", tol=1e-10, maxiter=100, scale="X2", use_t=True)
    assert list(got[f"estimate ({link} scale)"]) == pytest.approx(list(parent.params), rel=1e-8)
    assert list(got["standard error"]) == pytest.approx(list(parent.bse), rel=1e-8)


def test_4_2_long_tail_equals_r_glm_inverse_gaussian(needs_r, capsys):
    from simplydata._r import r_call

    table, frame = _example("school")
    for link, r_link in (("log", "log"), ("inverse squared", "1/mu^2")):
        got = table.explain("marks", using=["hours"], outcome="positive numbers with a long tail",
                            link=link).as_pandas()
        out = capsys.readouterr().out
        r = r_call(f"m <- glm(y ~ x, family = inverse.gaussian(link = '{r_link}'), control = glm.control(epsilon = "
                   "1e-14, maxit = 100)); s <- summary(m); list(b = unname(s$coefficients[, 1]), se = "
                   "unname(s$coefficients[, 2]), aic = AIC(m), bic = BIC(m))", y=frame["marks"].to_numpy(float),
                   x=frame["hours"].to_numpy(float))
        column = "log ratio of averages" if link == "log" else f"estimate ({link} scale)"
        assert list(got[column]) == pytest.approx(list(np.asarray(r["b"])), rel=1e-7)
        assert list(got["standard error"]) == pytest.approx(list(np.asarray(r["se"])), rel=1e-6)
        assert f"AIC {_shown(np.asarray(r['aic'])[0])}, BIC {_shown(np.asarray(r['bic'])[0])}" in out


def test_4_2_long_tail_refuses_zeros_and_other_links():
    table, _ = _example("job_training")
    with pytest.raises(SimplydataError, match='outcome="positive numbers or zero"'):
        table.explain("re78", using=["treat"], outcome="positive numbers with a long tail")
    table, _ = _example("school")
    with pytest.raises(SimplydataError, match="'log', 'inverse squared', 'inverse' and 'identity'"):
        table.explain("marks", using=["hours"], outcome="positive numbers with a long tail", link="sqrt")


# ---------------------------------------------------------------- 4.3 links
def _no_minus():
    """Yes/no rows whose chance of no is exp(-0.3 - x), so the log of one minus the chance of yes stays below 0."""
    rng = np.random.default_rng(4)
    x = rng.uniform(0, 1, 300)
    return pd.DataFrame({"x": x, "y": np.where(rng.uniform(size=300) < np.exp(-0.3 - x), "no", "yes")})


@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("link, statsmodels_link", [("cauchit", "Cauchy"), ("log-log", "LogLog"),
                                                    ("log of one minus", "LogC")])
def test_4_3_yes_or_no_links_are_statsmodels(fast, link, statsmodels_link):
    import statsmodels.api as sm

    if link == "log of one minus":
        frame = _no_minus()
        table, column, using = sdata.table(frame, fast=fast), "y", ["x"]
    else:
        table, frame = _example("school", fast)
        column, using = "passed", ["hours"]
    got = table.explain(column, using=using, outcome="yes or no", link=link).as_pandas()
    y = (frame[column] == "yes").to_numpy(float)
    parent = sm.GLM(y, _x(frame, using),
                    family=sm.families.Binomial(link=getattr(sm.families.links, statsmodels_link)())).fit(
        method="IRLS", tol=1e-10, maxiter=50)
    assert list(got[f"estimate ({link} scale)"]) == pytest.approx(list(parent.params), rel=1e-8)
    assert list(got["standard error"]) == pytest.approx(list(parent.bse), rel=1e-8)


def test_4_3_yes_or_no_links_equal_r(needs_r):
    from simplydata._r import r_call

    table, frame = _example("school")
    y, x = (frame["passed"] == "yes").to_numpy(float), frame["hours"].to_numpy(float)
    cauchit = table.explain("passed", using=["hours"], outcome="yes or no", link="cauchit").as_pandas()
    loglog = table.explain("passed", using=["hours"], outcome="yes or no", link="log-log").as_pandas()
    frame2 = _no_minus()
    logc = sdata.table(frame2).explain("y", using=["x"], outcome="yes or no", link="log of one minus").as_pandas()
    ctl = "control = glm.control(epsilon = 1e-14, maxit = 100)"
    r = r_call(f"a <- coef(glm(y ~ x, family = binomial('cauchit'), {ctl})); "
               f"b <- coef(glm(I(1 - y) ~ x, family = binomial('cloglog'), {ctl})); "
               f"c <- coef(glm(I(1 - y2) ~ x2, family = binomial('log'), start = c(-0.3, -1), {ctl})); "
               "list(a = unname(a), b = unname(b), c = unname(c))", y=y, x=x,
               y2=(frame2["y"] == "yes").to_numpy(float), x2=frame2["x"].to_numpy(float))
    assert list(cauchit["estimate (cauchit scale)"]) == pytest.approx(list(np.asarray(r["a"])), rel=1e-7)
    # R's binomial() has no log-log link: log-log of yes is minus the complementary log-log of no
    assert list(loglog["estimate (log-log scale)"]) == pytest.approx(list(-np.asarray(r["b"])), rel=1e-7)
    # the log of one minus the chance of yes is R's log link on no
    assert list(logc["estimate (log of one minus scale)"]) == pytest.approx(list(np.asarray(r["c"])), rel=1e-7)


def test_4_3_a_link_that_leaves_its_range_is_refused_not_answered():
    table, _ = _example("school")
    with pytest.raises(SimplydataError, match='could not fit link="log of one minus"'):
        table.explain("passed", using=["hours"], outcome="yes or no", link="log of one minus")


@pytest.mark.parametrize("fast", ENGINES)
def test_4_3_negative_binomial_link_is_statsmodels_with_the_alpha_of_the_log_link(fast, capsys):
    import statsmodels.api as sm
    from statsmodels.discrete.discrete_model import NegativeBinomial

    table, frame = _example("school", fast)
    got = table.explain("days_absent", using=["hours"], outcome="counts that vary a lot",
                        link="negative binomial").as_pandas()
    y, X = frame["days_absent"].to_numpy(float), _x(frame, ["hours"])
    nb2 = _count_fit(NegativeBinomial(y, X, loglike_method="nb2"))
    alpha = nb2.params[-1]
    parent = _quiet(lambda: sm.GLM(y, X, family=sm.families.NegativeBinomial(
        alpha=alpha, link=sm.families.links.NegativeBinomial(alpha=alpha))).fit(method="IRLS", tol=1e-10, maxiter=50))
    assert list(got["estimate (negative binomial scale)"]) == pytest.approx(list(parent.params), rel=1e-6)
    assert list(got["standard error"]) == pytest.approx(list(parent.bse), rel=1e-5)
    out = capsys.readouterr().out
    assert "links.NegativeBinomial(alpha)" in out and f"alpha = {_shown(alpha)}" in out


def test_4_3_negative_binomial_link_equals_r_vgam(needs_vgam):
    from simplydata._r import r_call

    table, frame = _example("school")
    got = table.explain("days_absent", using=["hours"], outcome="counts that vary a lot",
                        link="negative binomial").as_pandas()
    theta = float(np.asarray(r_call("MASS::glm.nb(y ~ x)$theta", packages=("MASS",),
                                    y=frame["days_absent"].to_numpy(float), x=frame["hours"].to_numpy(float)))[0])
    r = r_call("f <- VGAM::vglm(y ~ x, VGAM::negbinomial.size(size = k, lmu = 'nbcanlink')); "
               "list(b = unname(coef(f)), se = unname(sqrt(diag(vcov(f)))))", packages=("VGAM",),
               y=frame["days_absent"].to_numpy(float), x=frame["hours"].to_numpy(float), k=theta)
    assert list(got["estimate (negative binomial scale)"]) == pytest.approx(list(np.asarray(r["b"])), rel=1e-4)
    assert list(got["standard error"]) == pytest.approx(list(np.asarray(r["se"])), rel=1e-4)


# coordinator's decision 2026-12-03: robust_errors= now works with these links (statsmodels GLM cov_type="HC0" or
# "cluster", checked against statsmodels in tests/test_statsmodels_batch6.py); grouped_by= and interval_by="profile"
# stay refused, each with its own reason
@pytest.mark.parametrize("extra, said", [
    (dict(grouped_by="school"), 'link="cauchit" cannot be used with grouped_by= yet'),
    (dict(interval_by="profile"), 'link="cauchit" cannot be used with interval_by="profile": the parent, statsmodels '
                                  "GLM, gives Wald intervals only")])
def test_4_3_new_links_say_what_they_cannot_be_used_with(extra, said):
    table, _ = _example("school")
    with pytest.raises(SimplydataError, match=re.escape(said)):
        table.explain("passed", using=["hours"], outcome="yes or no", link="cauchit", **extra)


def test_4_3_link_lists_the_new_values_and_gamma_keeps_its_own():
    table, _ = _example("school")
    with pytest.raises(SimplydataError, match="'cauchit', 'log-log' and 'log of one minus'"):
        table.explain("passed", using=["hours"], outcome="yes or no", link="cauchy")
    with pytest.raises(SimplydataError, match="'log' and 'negative binomial'"):
        table.explain("days_absent", using=["hours"], outcome="counts that vary a lot", link="sqrt")


# ---------------------------------------------------------------- 4.4 generalised Poisson
@pytest.mark.parametrize("fast", ENGINES)
def test_4_4_counts_with_any_spread_is_statsmodels_generalized_poisson(fast, capsys):
    from statsmodels.discrete.discrete_model import GeneralizedPoisson

    table, frame = _example("school", fast)
    got = _rows(table.explain("days_absent", using=["hours"], outcome="counts with any spread"))
    parent = _count_fit(GeneralizedPoisson(frame["days_absent"].to_numpy(float), _x(frame, ["hours"]), p=1))
    _check_ratio_rows(got, ["(intercept)", "hours"], parent.params[:2], parent.bse[:2], parent.pvalues[:2],
                      "rate ratio")
    out = capsys.readouterr().out
    assert f"Alpha {_shown(parent.params[-1])}" in out and "GeneralizedPoisson(p=1)" in out
    assert f"AIC {_shown(parent.aic)}, BIC {_shown(parent.bic)}" in out
    assert f"pseudo R squared {parent.prsquared:.3f}" in out


@pytest.mark.parametrize("fast", ENGINES)
def test_4_4_time_is_the_exposure_of_the_count_models(fast):
    from statsmodels.discrete.discrete_model import GeneralizedPoisson

    table, frame = _example("deaths_by_age", fast)
    got = _rows(table.explain("deaths", using=["age_band"], outcome="counts with any spread",
                              time="person_years"))
    X = pd.get_dummies(frame["age_band"], drop_first=True, dtype=float)
    parent = _count_fit(GeneralizedPoisson(frame["deaths"].to_numpy(float), np.column_stack([np.ones(len(X)), X]),
                                           p=1, exposure=frame["person_years"].to_numpy(float)))
    assert list(got["log rate ratio"]) == pytest.approx(list(parent.params[:-1]), rel=1e-6)


def test_4_4_generalised_poisson_equals_r_vgam_genpoisson1(needs_vgam):
    from simplydata._r import r_call

    table, frame = _example("school")
    got = table.explain("days_absent", using=["hours"], outcome="counts with any spread").as_pandas()
    r = r_call("f <- VGAM::vglm(y ~ x, VGAM::genpoisson1, control = VGAM::vglm.control(epsilon = 1e-12, maxit = 100)); "
               "list(b = unname(coef(f)[c(1, 3)]), ll = as.numeric(logLik(f)))", packages=("VGAM",),
               y=frame["days_absent"].to_numpy(float), x=frame["hours"].to_numpy(float))
    assert list(got["log rate ratio"]) == pytest.approx(list(np.asarray(r["b"])), rel=1e-5)


# ---------------------------------------------------------------- 4.5 NB1 / NB-P: spread_power=
@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("power", [1, 1.5])
def test_4_5_spread_power_is_statsmodels_negative_binomial_p(fast, power, capsys):
    from statsmodels.discrete.discrete_model import NegativeBinomialP

    table, frame = _example("meadow", fast)
    got = _rows(table.explain("thistle", using=["nettle"], outcome="counts that vary a lot", spread_power=power))
    parent = _count_fit(NegativeBinomialP(frame["thistle"].to_numpy(float), _x(frame, ["nettle"]), p=power))
    _check_ratio_rows(got, ["(intercept)", "nettle"], parent.params[:2], parent.bse[:2], parent.pvalues[:2],
                      "rate ratio", rel=1e-7)
    out = capsys.readouterr().out
    assert f"NegativeBinomialP(p={power:g})" in out and ("(NB1)" in out) == (power == 1)


def test_4_5_spread_power_2_is_the_usual_negative_binomial():
    table, _ = _example("school")
    usual = table.explain("days_absent", using=["hours"], outcome="counts that vary a lot").as_pandas()
    two = table.explain("days_absent", using=["hours"], outcome="counts that vary a lot", spread_power=2).as_pandas()
    pd.testing.assert_frame_equal(usual, two)


@pytest.mark.parametrize("outcome", ["counts", "counts with any spread", "positive numbers"])
def test_4_5_spread_power_says_which_outcomes_take_it(outcome):
    table, _ = _example("school")
    with pytest.raises(SimplydataError, match='spread_power= sets how fast the spread grows'):
        table.explain("days_absent", using=["hours"], outcome=outcome, spread_power=1)


def test_4_5_spread_power_takes_only_its_own_options():
    """robust_errors= now goes with spread_power= (coordinator's decision 2026-12-03): statsmodels
    NegativeBinomialP(p=1).fit(cov_type="HC0"); options it does not take still stop, named."""
    from statsmodels.discrete.discrete_model import NegativeBinomialP

    table, frame = _example("school")
    with pytest.raises(SimplydataError, match="with spread_power= takes using=, time=, spread_power=, interval= and "
                                              "robust_errors=; leave out weights="):
        table.explain("days_absent", using=["hours"], outcome="counts that vary a lot", spread_power=1,
                      weights="sleep")
    got = _rows(table.explain("days_absent", using=["hours"], outcome="counts that vary a lot", spread_power=1,
                              robust_errors=True))
    model = NegativeBinomialP(frame["days_absent"].to_numpy(float), _x(frame, ["hours"]), p=1)
    first = _quiet(lambda: model.fit(method="bfgs", maxiter=5000, gtol=1e-10, disp=0))
    parent = _quiet(lambda: model.fit(start_params=first.params, method="newton", maxiter=200, disp=0,
                                      cov_type="HC0"))
    assert list(got["standard error"]) == pytest.approx(list(parent.bse[:2]), rel=1e-6)


# ---------------------------------------------------------------- 4.6 zero-truncated counts
@pytest.mark.parametrize("fast", ENGINES)
def test_4_6_counts_above_zero_is_statsmodels_truncated_poisson(fast):
    from statsmodels.discrete.truncated_model import TruncatedLFPoisson

    table, frame = _example("fruit", fast)
    got = _rows(table.explain("count", using=["price"], outcome="counts above zero"))
    parent = _count_fit(TruncatedLFPoisson(frame["count"].to_numpy(float), _x(frame, ["price"]), truncation=0))
    _check_ratio_rows(got, ["(intercept)", "price"], parent.params, parent.bse, parent.pvalues, "rate ratio",
                      rel=1e-7)


@pytest.mark.parametrize("fast", ENGINES)
def test_4_6_counts_above_zero_that_vary_a_lot_is_statsmodels_truncated_nb(fast, capsys):
    from statsmodels.discrete.truncated_model import TruncatedLFNegativeBinomialP

    table, frame = _example("fruit", fast)
    got = _rows(table.explain("count", using=["price"], outcome="counts above zero that vary a lot"))
    parent = _count_fit(TruncatedLFNegativeBinomialP(frame["count"].to_numpy(float), _x(frame, ["price"]),
                                                     truncation=0, p=2))
    _check_ratio_rows(got, ["(intercept)", "price"], parent.params[:2], parent.bse[:2], parent.pvalues[:2],
                      "rate ratio", rel=1e-6)
    assert "TruncatedLFNegativeBinomialP(truncation=0, p=2)" in capsys.readouterr().out


def test_4_6_truncated_nb_takes_no_spread_power_because_statsmodels_gives_nan():
    from statsmodels.discrete.truncated_model import TruncatedLFNegativeBinomialP

    table, frame = _example("fruit")
    parent = _count_fit(TruncatedLFNegativeBinomialP(frame["count"].to_numpy(float), _x(frame, ["price"]),
                                                     truncation=0, p=1))
    assert np.isnan(parent.params).all()  # statsmodels 0.15 for any p but 2: no answer to pass on
    with pytest.raises(SimplydataError, match='with outcome="counts that vary a lot" .* and "positive numbers or zero"'):
        table.explain("count", using=["price"], outcome="counts above zero that vary a lot", spread_power=1)


def test_4_6_truncated_counts_equal_r_vgam(needs_vgam):
    from simplydata._r import r_call

    table, frame = _example("fruit")
    poisson = table.explain("count", using=["price"], outcome="counts above zero").as_pandas()
    nb = table.explain("count", using=["price"], outcome="counts above zero that vary a lot").as_pandas()
    r = r_call("ctl <- VGAM::vglm.control(epsilon = 1e-12, maxit = 100); "
               "p <- VGAM::vglm(y ~ x, VGAM::pospoisson, control = ctl); "
               "n <- VGAM::vglm(y ~ x, VGAM::posnegbinomial, control = ctl); "
               "list(p = unname(coef(p)), pse = unname(sqrt(diag(vcov(p)))), n = unname(coef(n)[c(1, 3)]))",
               packages=("VGAM",), y=frame["count"].to_numpy(float), x=frame["price"].to_numpy(float))
    assert list(poisson["log rate ratio"]) == pytest.approx(list(np.asarray(r["p"])), rel=1e-6)
    assert list(poisson["standard error"]) == pytest.approx(list(np.asarray(r["pse"])), rel=1e-5)
    assert list(nb["log rate ratio"]) == pytest.approx(list(np.asarray(r["n"])), rel=1e-4)


def test_4_6_counts_above_zero_refuses_zeros():
    table, _ = _example("school")
    with pytest.raises(SimplydataError, match='is for counts that cannot be 0.*use outcome="counts"'):
        table.explain("days_absent", using=["hours"], outcome="counts above zero")


# ---------------------------------------------------------------- 4.7 zero-inflated generalised Poisson
@pytest.mark.parametrize("fast", ENGINES)
def test_4_7_many_zeros_and_any_spread_is_statsmodels_zigp(fast, capsys):
    from statsmodels.discrete.count_model import ZeroInflatedGeneralizedPoisson

    table, frame = _example("meadow", fast)
    got = table.explain("thistle", using=["nettle"], outcome="counts with many zeros and any spread",
                        zero_part_using=["moss"]).as_pandas()
    X, Z = _x(frame, ["nettle"]), _x(frame, ["moss"])
    parent = _count_fit(ZeroInflatedGeneralizedPoisson(frame["thistle"].to_numpy(float), X, exog_infl=Z,
                                                       inflation="logit", p=1))
    count, zero = got[got["part"] == "count"], got[got["part"] == "extra zeros"]
    assert list(zero["log ratio"]) == pytest.approx(list(parent.params[:2]), rel=1e-6)
    assert list(count["log ratio"]) == pytest.approx(list(parent.params[2:4]), rel=1e-6)
    assert list(count["standard error"]) == pytest.approx(list(parent.bse[2:4]), rel=1e-5)
    out = capsys.readouterr().out
    assert "(thistle ~ nettle | moss)" in out and "statsmodels' own default is p=2" in out


# ---------------------------------------------------------------- 4.8 conditional Poisson and multinomial logit
@pytest.mark.parametrize("fast", ENGINES)
def test_4_8_matched_counts_are_statsmodels_conditional_poisson(fast, capsys):
    from statsmodels.discrete.conditional_models import ConditionalPoisson

    table, frame = _example("deaths_by_age", fast)
    got = _rows(table.explain("deaths", using=["age_band"], outcome="counts", matched_by="county"))
    X = pd.get_dummies(frame["age_band"], drop_first=True, dtype=float).to_numpy()
    parent = ConditionalPoisson(frame["deaths"].to_numpy(float), X, groups=frame["county"].to_numpy()).fit(
        method="newton", maxiter=200, disp=0)
    assert list(got["log rate ratio"]) == pytest.approx(list(parent.params), rel=1e-9)
    assert list(got["standard error"]) == pytest.approx(list(parent.bse), rel=1e-9)
    assert "conditional Poisson regression, statsmodels ConditionalPoisson" in capsys.readouterr().out


def test_4_8_matched_counts_equal_r_poisson_with_a_level_per_set(needs_r):
    from simplydata._r import r_call

    table, frame = _example("deaths_by_age")
    got = table.explain("deaths", using=["age_band"], outcome="counts", matched_by="county").as_pandas()
    r = r_call("s <- summary(glm(y ~ factor(a) + factor(g), family = poisson, control = glm.control(epsilon = 1e-14,"
               " maxit = 100)))$coefficients; k <- grep('factor\\\\(a\\\\)', rownames(s)); "
               "list(b = unname(s[k, 1]), se = unname(s[k, 2]))", y=frame["deaths"].to_numpy(float),
               a=frame["age_band"].to_numpy(str), g=frame["county"].to_numpy(str))
    assert list(got["log rate ratio"]) == pytest.approx(list(np.asarray(r["b"])), rel=1e-7)
    assert list(got["standard error"]) == pytest.approx(list(np.asarray(r["se"])), rel=1e-6)


def _choices(sets=60, size=5, seed=1):
    rng = np.random.default_rng(seed)
    n = sets * size
    g, x = np.repeat(np.arange(sets), size), rng.normal(size=n)
    eta = np.column_stack([np.zeros(n), 0.8 * x + rng.normal(size=sets)[g], -0.5 * x])
    p = np.exp(eta) / np.exp(eta).sum(1, keepdims=True)
    y = np.array([rng.choice(3, p=row) for row in p])
    return pd.DataFrame({"choice": np.array(["bus", "car", "walk"])[y], "price": x, "person": g})


@pytest.mark.parametrize("fast", ENGINES)
def test_4_8_matched_groups_are_statsmodels_conditional_mnlogit(fast, capsys):
    from statsmodels.discrete.conditional_models import ConditionalMNLogit

    frame = _choices()
    got = sdata.table(frame, fast=fast).explain("choice", using=["price"], outcome="groups",
                                                matched_by="person").as_pandas()
    codes = frame["choice"].map({"bus": 0, "car": 1, "walk": 2}).to_numpy()
    keep = frame.groupby("person")["choice"].transform("nunique").to_numpy() > 1  # statsmodels drops the others
    model = ConditionalMNLogit(codes[keep], frame[["price"]].to_numpy(float)[keep], groups=frame["person"][keep])
    parent = _quiet(lambda: model.fit(start_params=np.zeros(2), method="bfgs", maxiter=5000, disp=0))
    assert list(got["group"]) == ["car", "walk"]
    assert list(got["log odds ratio"]) == pytest.approx(list(np.asarray(parent.params)[0]), rel=1e-5)
    assert list(got["standard error"]) == pytest.approx(list(np.asarray(parent.bse)[0]), rel=1e-4)
    assert "statsmodels ConditionalMNLogit" in capsys.readouterr().out


def test_4_8_matched_groups_refuse_sets_too_large_for_statsmodels():
    table, _ = _example("fruit")
    with pytest.raises(SimplydataError, match=r"has 19 rows.*every ordering"):
        table.explain("fruit", using=["price"], outcome="groups", matched_by="shop")


def test_4_8_matched_by_names_its_three_outcomes():
    table, _ = _example("school")
    with pytest.raises(SimplydataError, match='"counts" \\(conditional Poisson\\) or "groups"'):
        table.explain("marks", using=["hours"], outcome="numbers", matched_by="school")


def test_the_family_route_leaves_show_how_well_it_fits_as_it_was():
    # the route of the outcomes above is chosen at the top of explain(); show="how well it fits" refits with the
    # options given, and must not take that route's own names for options
    table, _ = _example("school")
    got = table.explain("marks", using=["hours", "breakfast"], show="how well it fits").as_pandas()
    assert "R squared" in list(got["measure"])


# ---------------------------------------------------------------- 4.9 the pointers
@pytest.mark.parametrize("name, word", [
    ("Cauchy", 'link="cauchit"'), ("cauchy", 'link="cauchit"'), ("LogLog", 'link="log-log"'),
    ("loglog", 'link="log-log"'), ("LogC", 'link="log of one minus"'), ("logc", 'link="log of one minus"'),
    ("InverseSquared", 'link="inverse squared"'), ("inverse_squared", 'link="inverse squared"'),
    ("nbinom", 'link="negative binomial"'), ("ConditionalMNLogit", 'outcome="groups", matched_by=')])
def test_4_9_the_hand_overs_name_the_word_that_does_it_now(name, word, capsys):
    sdata.help(name)
    text = " ".join(capsys.readouterr().out.split())
    assert word in text, text
    assert 'offers "logit", "probit" and "cloglog")' not in text and 'offers "log", "inverse" and "identity")' not in text


@pytest.mark.parametrize("name, word", [
    ("Tweedie", 'outcome="positive numbers or zero"'), ("InverseGaussian", 'outcome="positive numbers with a long tail"'),
    ("GeneralizedPoisson", 'outcome="counts with any spread"'), ("NegativeBinomialP", "spread_power=1"),
    ("TruncatedLFPoisson", 'outcome="counts above zero"'),
    ("TruncatedLFNegativeBinomialP", 'outcome="counts above zero that vary a lot"'),
    ("ZeroInflatedGeneralizedPoisson", 'outcome="counts with many zeros and any spread"'),
    ("ConditionalPoisson", 'outcome="counts", matched_by="county"'), ("Power", "link=1/3")])
def test_4_9_new_pointers_lead_to_the_word(name, word, capsys):
    sdata.help(name)
    text = " ".join(capsys.readouterr().out.split())
    assert text.split("In simplydata this is ")[1].startswith("table.explain("), text
    assert word in text, text
