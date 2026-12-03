"""statsmodels batch 5 (approved by Manish 2026-12-03, "all seven with your recommendations"): robust, multivariate and
kernel methods, 5.1 to 5.6 of design_evidence_private/statsmodels_names_2026-12-02.md.

Each test compares the word with its parent package (statsmodels) called directly, and with R where R has the same
method (MASS, psych, stats; robustbase where it is installed, as it is not in the CI list), on both engines where a
table is involved. Each test failed on statsmodels-batch4 b5f3693 (the word refused the call or gave another answer)
and passes after its job."""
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


def _quiet(fit):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        with np.errstate(all="ignore"):
            return fit()


@pytest.fixture
def needs_robustbase(needs_r):
    from simplydata._r import r_ready

    if not r_ready(("robustbase",)):
        pytest.skip("needs the R package robustbase (not in the CI list; checked where it is installed)")


def _hbk():
    """The Hawkins-Bradu-Kass data with its 14 outliers (R robustbase::hbk), the data statsmodels tests CovDetMCD on."""
    from simplydata._r import r_call

    found = r_call("d <- robustbase::hbk; list(X1 = d$X1, X2 = d$X2, X3 = d$X3, Y = d$Y)", packages=("robustbase",))
    return pd.DataFrame({k: np.asarray(v, dtype=float) for k, v in found.items()})


# ---------------------------------------------------------------- 5.1 robust covariance
ROBUST_COV = [(True, "CovDetMCD"), ("MCD", "CovDetMCD"), ("S", "CovDetS"), ("mm", "CovDetMM"), ("M", "CovM")]


@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("value, parent", ROBUST_COV)
def test_5_1_robust_covariance_is_statsmodels_robust_covariance(fast, value, parent, capsys):
    from statsmodels.robust import covariance as robust

    table, frame = _example("ability_tests", fast)
    got = table.find_correlation_between("x1", "x2", "x3", show="covariance", giving_outliers_less_weight=value)
    got = got.as_pandas().set_index("column")
    model = getattr(robust, parent)(frame[["x1", "x2", "x3"]].to_numpy(float))
    want = _quiet(lambda: model.fit(None) if parent == "CovDetMCD" else model.fit())
    assert list(got.columns) == ["x1", "x2", "x3"] and list(got.index) == ["x1", "x2", "x3"]
    assert got.to_numpy() == pytest.approx(np.asarray(want.cov), rel=1e-12)
    out = capsys.readouterr().out
    assert f"statsmodels robust.covariance.{parent}()" in out and "The robust averages" in out


def test_5_1_mcd_has_the_shape_of_r_robustbase_covmcd(needs_robustbase):
    """statsmodels' own check of CovDetMCD: the same centre and the same shape (the covariance over its trace) as R
    covMcd(nsamp = "deterministic"); the size differs by one factor, the correction for the rows left out."""
    from simplydata._r import r_call

    frame = _hbk()[["X1", "X2", "X3"]]
    got = sdata.table(frame).find_correlation_between("X1", "X2", "X3", show="covariance",
                                                      giving_outliers_less_weight=True).as_pandas()
    cov = got.set_index("column").to_numpy()
    r = r_call('m <- robustbase::covMcd(x, nsamp = "deterministic"); list(v = m$cov)', packages=("robustbase",),
               x=frame.to_numpy(float))
    want = np.asarray(r["v"]).reshape(3, 3)
    assert cov / np.trace(cov) == pytest.approx(want / np.trace(want), rel=1e-5)
    assert np.trace(cov) != pytest.approx(np.trace(want), rel=1e-3)  # the explained difference: the scale factor


def test_5_1_robust_covariance_pulls_less_than_the_plain_one():
    table, frame = _example("ability_tests")
    frame = frame[["x1", "x2"]].copy()
    frame.loc[:9, "x1"] = 60.0  # ten wild values
    plain = sdata.table(frame).find_correlation_between("x1", "x2", show="covariance").as_pandas()
    robust = sdata.table(frame).find_correlation_between("x1", "x2", show="covariance",
                                                         giving_outliers_less_weight=True).as_pandas()
    assert robust.loc[0, "x1"] < plain.loc[0, "x1"] / 20


@pytest.mark.parametrize("kwargs, said", [
    (dict(), 'goes with show="covariance"'), (dict(show="r"), 'goes with show="covariance"'),
    (dict(show="covariance", for_each_group_in="school"), "keep one group's rows first"),
    (dict(show="covariance", giving_outliers_less_weight="tukey"), r'is True \(the same as "MCD"\)')])
def test_5_1_robust_covariance_refuses_what_it_does_not_do(kwargs, said):
    table, _ = _example("ability_tests")
    kwargs = dict(dict(giving_outliers_less_weight=True), **kwargs)
    with pytest.raises(SimplydataError, match=said):
        table.find_correlation_between("x1", "x2", "x3", **kwargs)


def test_5_1_the_m_estimator_that_does_not_settle_says_so():
    """statsmodels CovM starts at scale 1; on numbers in the tens it gives empty values, which are refused."""
    stack = pd.DataFrame({"air": [80, 80, 75, 62, 62, 62, 62, 62, 58, 58, 58, 58, 58, 58, 50, 50, 50, 50, 50, 56, 70],
                          "water": [27, 27, 25, 24, 22, 23, 24, 24, 23, 18, 18, 17, 18, 19, 18, 18, 19, 19, 20, 20, 20],
                          "acid": [89, 88, 90, 87, 87, 87, 93, 93, 87, 80, 89, 88, 82, 93, 89, 86, 72, 79, 80, 82, 91]})
    with pytest.raises(SimplydataError, match="did not settle"):
        sdata.table(stack).find_correlation_between("air", "water", "acid", show="covariance",
                                                    giving_outliers_less_weight="M")


# ---------------------------------------------------------------- 5.2 S and MM regression
def _robust_parent(kind, frame, column, using):
    import statsmodels.api as sm
    from statsmodels.robust import RLMDetS, RLMDetSMM

    data = frame[[column, *using]].dropna()
    y, X = data[column].to_numpy(float), sm.add_constant(data[using].to_numpy(float))
    if kind == "S":
        return _quiet(lambda: RLMDetS(y, X).fit(h=max(len(y) // 2 + 1, X.shape[1] + 1)))
    return _quiet(lambda: RLMDetSMM(y, X).fit())


@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("value, kind", [("S", "S"), ("MM", "MM"), ("mm", "MM")])
def test_5_2_s_and_mm_are_statsmodels_rlmdets_and_rlmdetsmm(fast, value, kind, capsys):
    table, frame = _example("school", fast)
    got = table.explain("marks", using=["hours", "sleep"], giving_outliers_less_weight=value)
    got = got.as_pandas().set_index("term")
    want = _robust_parent(kind, frame, "marks", ["hours", "sleep"])
    assert list(got["estimate"]) == pytest.approx(list(want.params), rel=1e-10)
    assert list(got["standard error"]) == pytest.approx(list(want.bse), rel=1e-10)
    assert list(got["p-value"]) == pytest.approx(list(want.pvalues), rel=1e-8, abs=1e-300)
    out = capsys.readouterr().out
    assert ("RLMDetS:" if kind == "S" else "RLMDetSMM:") in out
    assert f"the S-estimator's scale as statsmodels gives it): {float(want.scale):.3g}" in out


@pytest.mark.parametrize("value", [True, "M", "m"])
def test_5_2_m_is_the_huber_fit_of_before(value):
    table, _ = _example("school")
    before = table.explain("marks", using=["hours"], giving_outliers_less_weight=True).as_pandas()
    got = table.explain("marks", using=["hours"], giving_outliers_less_weight=value).as_pandas()
    assert list(got["estimate"]) == list(before["estimate"])


def test_5_2_mm_agrees_with_r_robustbase_lmrob(needs_robustbase):
    """R lmrob finds its S start from 500 random subsets, statsmodels from deterministic ones; the MM effects agree to
    about 3 digits (the explained difference), the standard errors come from another formula."""
    from simplydata._r import r_call

    table, frame = _example("school")
    got = table.explain("marks", using=["hours"], giving_outliers_less_weight="MM").as_pandas()
    data = frame[["marks", "hours"]].dropna()
    r = r_call("set.seed(1); m <- robustbase::lmrob(y ~ x); list(b = unname(coef(m)))", packages=("robustbase",),
               y=data["marks"].to_numpy(float), x=data["hours"].to_numpy(float))
    assert list(got["estimate"]) == pytest.approx(list(np.asarray(r["b"])), rel=2e-3)
    s = table.explain("marks", using=["hours"], giving_outliers_less_weight="S").as_pandas()
    r = r_call('set.seed(1); m <- robustbase::lmrob(y ~ x, method = "S"); list(b = unname(coef(m)))',
               packages=("robustbase",), y=data["marks"].to_numpy(float), x=data["hours"].to_numpy(float))
    assert list(s["estimate"]) == pytest.approx(list(np.asarray(r["b"])), rel=2e-3)


def test_5_2_mm_resists_an_outlier_in_a_using_column():
    table, frame = _example("school")
    frame = frame[["marks", "hours"]].dropna().reset_index(drop=True)
    frame.loc[:14, "hours"] = 40.0  # 15 rows with wild hours (leverage points), marks as they were
    plain = sdata.table(frame).explain("marks", using=["hours"]).as_pandas().set_index("term")
    mm = sdata.table(frame).explain("marks", using=["hours"], giving_outliers_less_weight="MM").as_pandas()
    clean = sdata.table(frame.iloc[15:]).explain("marks", using=["hours"]).as_pandas().set_index("term")
    assert abs(mm.set_index("term").loc["hours", "estimate"] - clean.loc["hours", "estimate"]) < \
        abs(plain.loc["hours", "estimate"] - clean.loc["hours", "estimate"]) / 5


@pytest.mark.parametrize("value, said", [("MCD", "robust covariance table"), ("biweight", r"one of the robust "
                                                                                           "estimators")])
def test_5_2_explain_refuses_values_that_are_not_regression_estimators(value, said):
    table, _ = _example("school")
    with pytest.raises(SimplydataError, match=said):
        table.explain("marks", using=["hours"], giving_outliers_less_weight=value)


def test_5_2_mm_bootstrap_refits_rlmdetsmm():
    table, frame = _example("school")
    got = table.explain("marks", using=["hours"], giving_outliers_less_weight="MM", interval_by="bootstrap",
                        resamples=99).as_pandas().set_index("term")
    want = _robust_parent("MM", frame, "marks", ["hours"])
    assert got.loc["hours", "estimate"] == pytest.approx(float(want.params[1]), rel=1e-10)
    low, high = got.loc["hours", "95 % CI low"], got.loc["hours", "95 % CI high"]
    assert low < float(want.params[1]) < high


@pytest.mark.parametrize("fast", ENGINES)
def test_5_2_huber_scale_is_statsmodels_huber(fast, capsys):
    import statsmodels.api as sm

    table, frame = _example("school", fast)
    got = table.find_summary_of(["marks", "hours"], show=["huber scale"]).as_pandas().set_index("column")
    for column in ("marks", "hours"):
        values = frame[column].dropna().to_numpy(float)
        assert got.loc[column, "huber scale"] == pytest.approx(float(sm.robust.scale.huber(values)[1]), rel=1e-12)
    assert 'Method of "huber scale"' in capsys.readouterr().out


def test_5_2_huber_scale_equals_r_mass_hubers(needs_r):
    from simplydata._r import r_call

    table, frame = _example("school")
    got = table.find_summary_of("marks", show=["huber scale"]).as_pandas()
    r = r_call("list(s = MASS::hubers(x)$s)", packages=("MASS",), x=frame["marks"].dropna().to_numpy(float))
    # statsmodels stops at a change below 1e-8, R hubers at tol = 1e-6 of the scale
    assert got.loc[0, "huber scale"] == pytest.approx(float(np.asarray(r["s"])[0]), rel=1e-5)


def test_5_2_huber_scale_of_values_that_do_not_differ_is_empty_with_a_reason(capsys):
    got = sdata.table({"x": [3.0, 3.0, 3.0, 3.0]}).find_summary_of("x", show=["huber scale"]).as_pandas()
    assert pd.isna(got.loc[0, "huber scale"])
    assert "needs at least 2 values that differ" in capsys.readouterr().out


# ---------------------------------------------------------------- the pointers of 5.1 and 5.2
@pytest.mark.parametrize("name, word, shown", [
    ("CovDetMCD", "table.find_correlation_between(", "giving_outliers_less_weight=True"),
    ("CovDetS", "table.find_correlation_between(", '"S"'), ("CovDetMM", "table.find_correlation_between(", '"MM"'),
    ("CovM", "table.find_correlation_between(", '"M"'), ("covMcd", "table.find_correlation_between(", "covMcd"),
    ("RLMDetSMM", "table.explain(", 'giving_outliers_less_weight="MM"'),
    ("RLMDetS", "table.explain(", 'giving_outliers_less_weight="S"'),
    ("lmrob", "table.explain(", 'giving_outliers_less_weight="MM"'),
    ("hubers", "table.find_summary_of(", 'show=["huber scale"]')])
def test_5_1_and_5_2_new_pointers_lead_to_the_word(name, word, shown, capsys):
    sdata.help(name)
    text = " ".join(capsys.readouterr().out.split())
    assert text.split("In simplydata this is ")[1].startswith(word), text
    assert shown in text, text


@pytest.mark.parametrize("name", ["HuberScale", "hubers_scale"])
def test_5_2_the_huber_scale_hand_overs_name_the_measure(name, capsys):
    sdata.help(name)
    text = " ".join(capsys.readouterr().out.split())
    assert "is a name from other tools" in text and "sm.robust.scale." in text
    assert 'find_summary_of(..., show=["huber scale"])' in text, text
