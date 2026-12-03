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
