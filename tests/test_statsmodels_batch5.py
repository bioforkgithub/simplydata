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


@pytest.mark.parametrize("value", ["M", "m"])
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


# ---------------------------------------------------------------- 5.3 kernel densities of several columns
@pytest.mark.parametrize("fast", ENGINES)
def test_5_3_a_list_of_columns_is_statsmodels_kdemultivariate(fast, capsys):
    from statsmodels.nonparametric.kernel_density import KDEMultivariate

    table, frame = _example("island", fast)
    density = table.fit_distribution_to(["east", "north"], "kernel density")
    parent = _quiet(lambda: KDEMultivariate(frame[["east", "north"]].to_numpy(float), var_type="cc",
                                            bw="normal_reference"))
    points = np.array([[4.0, 7.0], [10.0, 2.5]])
    got = density.find_density_at({"east": [4, 10], "north": [7, 2.5]})
    assert list(got) == pytest.approx(list(parent.pdf(points)), rel=1e-12)
    assert density.find_chance_that_value(is_at_most={"east": 4, "north": 7}) == pytest.approx(
        np.ravel(parent.cdf(points[:1]))[0], rel=1e-12)
    row = density.turn_into_table().as_pandas().iloc[0]
    assert [row["bandwidth of east"], row["bandwidth of north"]] == pytest.approx(list(parent.bw), rel=1e-12)
    assert "statsmodels KDEMultivariate" in capsys.readouterr().out


@pytest.mark.parametrize("fast", ENGINES)
def test_5_3_given_is_statsmodels_kdemultivariateconditional(fast, capsys):
    from statsmodels.nonparametric.kernel_density import KDEMultivariateConditional

    table, frame = _example("school", fast)
    density = table.fit_distribution_to("marks", "kernel density", given="hours")
    data = frame[["marks", "hours"]].dropna()
    parent = _quiet(lambda: KDEMultivariateConditional(endog=data[["marks"]].to_numpy(float),
                                                       exog=data[["hours"]].to_numpy(float), dep_type="c",
                                                       indep_type="c", bw="normal_reference"))
    got = density.find_density_at({"marks": 60, "hours": 5})
    assert got == pytest.approx(np.ravel(parent.pdf(np.array([[60.0]]), np.array([[5.0]])))[0], rel=1e-12)
    chance = density.find_chance_that_value(is_at_most={"marks": 60, "hours": 5})
    assert chance == pytest.approx(np.ravel(parent.cdf(np.array([[60.0]]), np.array([[5.0]])))[0], rel=1e-12)
    out = capsys.readouterr().out
    assert 'The chance of "marks" at most 60 when "hours" is 5' in out and "KDEMultivariateConditional" in out


def test_5_3_smoothness_sets_the_bandwidths():
    from statsmodels.nonparametric.kernel_density import KDEMultivariate

    table, frame = _example("island")
    density = table.fit_distribution_to(["east", "north"], "kernel density", smoothness=[1.0, 2.0])
    parent = _quiet(lambda: KDEMultivariate(frame[["east", "north"]].to_numpy(float), var_type="cc", bw=[1.0, 2.0]))
    assert density.find_density_at({"east": 4, "north": 7}) == pytest.approx(
        np.ravel(parent.pdf(np.array([[4.0, 7.0]])))[0], rel=1e-12)


@pytest.mark.parametrize("fast", ENGINES)
def test_5_3_smoothness_on_one_column_is_the_bandwidth_of_scipy_gaussian_kde(fast):
    from scipy import stats

    table, frame = _example("school", fast)
    density = table.fit_distribution_to("marks", "kernel density", smoothness=4)
    x = frame["marks"].dropna().to_numpy(float)
    parent = stats.gaussian_kde(x, bw_method=4 / np.std(x, ddof=1))
    assert density.find_density_at(50) == pytest.approx(float(parent.pdf(50.0)[0]), rel=1e-12)
    assert density.turn_into_table().as_pandas().loc[0, "bandwidth"] == 4


def test_5_3_smoothness_on_one_column_equals_r_density(needs_r):
    """R density() works on a grid of 512 points (by FFT) and interpolates; at a grid point it agrees closely."""
    from simplydata._r import r_call

    table, frame = _example("school")
    x = frame["marks"].dropna().to_numpy(float)
    r = r_call("d <- density(x, bw = 4, n = 512); list(at = d$x[200], y = d$y[200])", x=x)
    at = float(np.asarray(r["at"])[0])
    got = table.fit_distribution_to("marks", "kernel density", smoothness=4).find_density_at(at)
    assert got == pytest.approx(float(np.asarray(r["y"])[0]), rel=1e-3)


@pytest.mark.parametrize("call, said", [
    (lambda t: t.fit_distribution_to(["east", "north"], "gamma"), 'goes with "kernel density"'),
    (lambda t: t.fit_distribution_to("east", "normal", smoothness=2), 'goes with "kernel density"'),
    (lambda t: t.fit_distribution_to(["east", "north"], "kernel density", smoothness=2), "a list of 2 numbers"),
    (lambda t: t.fit_distribution_to(["east", "north"], "kernel density", window_shape="gamma"), "is for one column"),
    (lambda t: t.fit_distribution_to("east", "kernel density", given="east"), "Give each column once"),
    (lambda t: t.fit_distribution_to(["east"], "kernel density"), "One column gives the usual kernel density"),
    (lambda t: t.fit_distribution_to(["east", "north"], "kernel density", for_each_group_in="height"),
     "leave out for_each_group_in=, fixed= and censored_by=")])
def test_5_3_kernel_options_refuse_what_they_do_not_do(call, said):
    table, _ = _example("island")
    with pytest.raises(SimplydataError, match=said):
        call(table)


@pytest.mark.parametrize("word, args", [("find_percentile", (50,)), ("find_average", ()), ("draw_chart", ()),
                                        ("make_random_numbers", ())])
def test_5_3_a_density_of_several_columns_says_which_words_need_one_column(word, args):
    table, _ = _example("island")
    density = table.fit_distribution_to(["east", "north"], "kernel density")
    with pytest.raises(SimplydataError, match="needs a distribution of one column"):
        getattr(density, word)(*args)


def test_5_3_a_density_of_several_columns_needs_every_column_in_the_point():
    table, _ = _example("island")
    density = table.fit_distribution_to(["east", "north"], "kernel density")
    with pytest.raises(SimplydataError, match='a value for each of "east", "north"'):
        density.find_density_at({"east": 4})
    with pytest.raises(SimplydataError, match="use is_at_most="):
        density.find_chance_that_value(is_above={"east": 4, "north": 7})


# ---------------------------------------------------------------- 5.4 the gamma kernel
@pytest.mark.parametrize("fast", ENGINES)
def test_5_4_window_shape_gamma_is_statsmodels_kernel_asym(fast, capsys):
    from statsmodels.nonparametric.kernels_asymmetric import cdf_kernel_asym, pdf_kernel_asym

    table, frame = _example("trial", fast)
    density = table.fit_distribution_to("days", "kernel density", window_shape="gamma", smoothness=20)
    x = frame["days"].dropna().to_numpy(float)
    assert list(density.find_density_at([10, 300])) == pytest.approx(
        list(pdf_kernel_asym(np.array([10.0, 300.0]), x, 20.0, "gamma")), rel=1e-12)
    assert density.find_chance_that_value(is_at_most=300) == pytest.approx(
        np.ravel(cdf_kernel_asym(np.array([300.0]), x, 20.0, "gamma"))[0], rel=1e-10)
    assert density.find_chance_that_value(is_below=0) == 0
    median = density.find_percentile(50)
    assert np.ravel(cdf_kernel_asym(np.array([median]), x, 20.0, "gamma"))[0] == pytest.approx(0.5, abs=1e-8)
    assert density.turn_into_table().as_pandas().loc[0, "window shape"] == "gamma"
    assert 'kernel_type="gamma"' in capsys.readouterr().out


@pytest.mark.parametrize("kwargs, said", [
    (dict(window_shape="gamma"), "needs the bandwidth"), (dict(window_shape="box", smoothness=2), "window_shape= is"),
    (dict(window_shape="gamma", smoothness=-1), "a number above 0")])
def test_5_4_gamma_kernel_refusals(kwargs, said):
    table, _ = _example("trial")
    with pytest.raises(SimplydataError, match=said):
        table.fit_distribution_to("days", "kernel density", **kwargs)


def test_5_4_gamma_kernel_refuses_values_below_0():
    table = sdata.table({"x": [-1.0, 2.0, 3.0, 4.0]})
    with pytest.raises(SimplydataError, match="for values of 0 or more"):
        table.fit_distribution_to("x", "kernel density", window_shape="gamma", smoothness=1)


def test_5_4_window_shape_gaussian_is_the_usual_kernel():
    table, _ = _example("school")
    usual = table.fit_distribution_to("marks", "kernel density", smoothness=4)
    named = table.fit_distribution_to("marks", "kernel density", smoothness=4, window_shape="gaussian")
    assert named.find_density_at(50) == usual.find_density_at(50)


# ---------------------------------------------------------------- the pointers of 5.3 and 5.4
@pytest.mark.parametrize("name, shown", [("KDEMultivariate", '["east", "north"], "kernel density"'),
                                         ("npudens", '["east", "north"], "kernel density"'),
                                         ("KDEMultivariateConditional", 'given="hours"'), ("npcdens", 'given="hours"')])
def test_5_3_new_pointers_lead_to_the_word(name, shown, capsys):
    sdata.help(name)
    text = " ".join(capsys.readouterr().out.split())
    assert text.split("In simplydata this is ")[1].startswith("table.fit_distribution_to("), text
    assert shown in text, text


@pytest.mark.parametrize("name", ["pdf_kernel_asym", "cdf_kernel_asym"])
def test_5_4_the_asymmetric_kernel_hand_overs_name_the_word(name, capsys):
    sdata.help(name)
    text = " ".join(capsys.readouterr().out.split())
    assert "is a name from other tools" in text and f"sm.nonparametric.{name}(" in text
    assert 'window_shape="gamma", smoothness=20' in text, text


# ---------------------------------------------------------------- 5.5 kernel regression
def _kernel_parent(y, x):
    from statsmodels.nonparametric.kernel_regression import KernelReg

    model = _quiet(lambda: KernelReg(y, x, var_type="c"))
    return np.asarray(_quiet(lambda: model.fit(data_predict=x))[0]), float(np.atleast_1d(model.bw)[0])


@pytest.mark.parametrize("fast", ENGINES)
def test_5_5_kernel_is_statsmodels_kernelreg(fast, capsys):
    table, frame = _example("trial", fast)
    table.add_smoothed_column("days_smoothed", from_column="days", test_method="kernel", sorted_by="age")
    got = table.as_pandas()["days_smoothed"].to_numpy(float)
    want, bandwidth = _kernel_parent(frame["days"].to_numpy(float), frame["age"].to_numpy(float))
    assert got == pytest.approx(want, rel=1e-10)
    out = capsys.readouterr().out
    assert "statsmodels KernelReg" in out and f"{bandwidth:.4g}" in out


@pytest.mark.parametrize("fast", ENGINES)
def test_5_5_kernel_fits_each_group_on_its_own(fast):
    table, frame = _example("trial", fast)
    table.add_smoothed_column("days_smoothed", from_column="days", test_method="kernel", sorted_by="age",
                              for_each_group_in="treatment")
    got = table.as_pandas()
    for group in ("new medicine", "usual care"):
        part = frame[frame["treatment"] == group]
        want, _ = _kernel_parent(part["days"].to_numpy(float), part["age"].to_numpy(float))
        assert got.loc[part.index, "days_smoothed"].to_numpy(float) == pytest.approx(want, rel=1e-10)


def test_5_5_kernel_leaves_rows_without_a_value_empty():
    table, frame = _example("school")
    table.add_smoothed_column("sleep_smoothed", from_column="sleep", test_method="kernel", sorted_by="hours")
    got = table.as_pandas()["sleep_smoothed"]
    empty = frame["sleep"].isna()
    assert got[empty].isna().all() and got[~empty].notna().all()
    want, _ = _kernel_parent(frame.loc[~empty, "sleep"].to_numpy(float), frame.loc[~empty, "hours"].to_numpy(float))
    assert got[~empty].to_numpy(float) == pytest.approx(want, rel=1e-10)


@pytest.mark.parametrize("kwargs, said", [
    (dict(), "give sorted_by= a number column"), (dict(sorted_by="age", window=7), "leave out window="),
    (dict(sorted_by="age", smoothness=0), "smoothness= with test_method=\"kernel\" is the bandwidth"),
    (dict(sorted_by="age", smoothness="wide"), "a number above 0"),
    (dict(sorted_by="age", interval=95), "leave out interval="),
    (dict(sorted_by="treatment"), 'needs numbers in "treatment"')])
def test_5_5_kernel_refusals(kwargs, said):
    table, _ = _example("trial")
    with pytest.raises(SimplydataError, match=said):
        table.add_smoothed_column("z", from_column="days", test_method="kernel", **kwargs)


def test_5_5_a_wrong_method_lists_kernel_too():
    table, _ = _example("trial")
    with pytest.raises(SimplydataError, match='"kernel"'):
        table.add_smoothed_column("z", from_column="days", test_method="kernal", sorted_by="age")


@pytest.mark.parametrize("name", ["KernelReg", "npreg"])
def test_5_5_new_pointers_lead_to_the_word(name, capsys):
    sdata.help(name)
    text = " ".join(capsys.readouterr().out.split())
    assert text.split("In simplydata this is ")[1].startswith("table.add_smoothed_column("), text
    assert 'test_method="kernel", sorted_by="age"' in text, text


# ---------------------------------------------------------------- 5.6 tests on one covariance matrix, intervals
def _cov_parent(frame, columns):
    used = frame[columns].dropna().to_numpy(float)
    return np.cov(used, rowvar=False, ddof=1), len(used)


@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("against, parent", [("no links", "test_cov_diagonal"),
                                             ("same spread and no links", "test_cov_spherical")])
def test_5_6_against_words_are_statsmodels_covariance_tests(fast, against, parent, capsys):
    from statsmodels.stats import multivariate as mv

    table, frame = _example("ability_tests", fast)
    got = table.compare_spreads_of(["x1", "x2", "x3"], against=against).as_pandas()
    cov, n = _cov_parent(frame, ["x1", "x2", "x3"])
    want = getattr(mv, parent)(cov, n)
    assert list(got.columns) == ["term", "statistic name", "statistic", "degrees of freedom 1", "degrees of freedom 2",
                                 "p-value"]  # the shape of Box's M, its sibling
    assert got.loc[0, "statistic"] == pytest.approx(float(want.statistic), rel=1e-12)
    assert got.loc[0, "p-value"] == pytest.approx(float(want.pvalue), rel=1e-12, abs=0)
    assert got.loc[0, "degrees of freedom 1"] == want.df
    assert f"statsmodels {parent}()" in capsys.readouterr().out


@pytest.mark.parametrize("fast", ENGINES)
def test_5_6_against_blocks_is_statsmodels_test_cov_blockdiagonal(fast):
    from statsmodels.stats import multivariate as mv

    table, frame = _example("ability_tests", fast)
    got = table.compare_spreads_of(["x1", "x2", "x3", "x4"], against=[["x1", "x3"], ["x2", "x4"]]).as_pandas()
    cov, n = _cov_parent(frame, ["x1", "x3", "x2", "x4"])  # the columns in the order of the blocks
    want = mv.test_cov_blockdiagonal(cov, n, [2, 2])
    assert got.loc[0, "statistic"] == pytest.approx(float(want.statistic), rel=1e-12)
    assert got.loc[0, "p-value"] == pytest.approx(float(want.pvalue), rel=1e-12, abs=0)


@pytest.mark.parametrize("fast", ENGINES)
def test_5_6_against_a_grid_is_statsmodels_test_cov(fast):
    from statsmodels.stats import multivariate as mv

    table, frame = _example("ability_tests", fast)
    null = [[1.4, 0.4, 0.4], [0.4, 1.4, 0.3], [0.4, 0.3, 1.3]]
    got = table.compare_spreads_of(["x1", "x2", "x3"], against=sdata.number_grid(null)).as_pandas()
    cov, n = _cov_parent(frame, ["x1", "x2", "x3"])
    want = mv.test_cov(cov, n, np.asarray(null))
    assert got.loc[0, "statistic"] == pytest.approx(float(want.statistic), rel=1e-12)
    assert got.loc[0, "p-value"] == pytest.approx(float(want.pvalue), rel=1e-12)


def test_5_6_no_links_equals_r_psych_cortest_bartlett(needs_r):
    from simplydata._r import r_call

    table, frame = _example("ability_tests")
    got = table.compare_spreads_of(["x1", "x2", "x3"], against="no links").as_pandas()
    r = r_call("t <- psych::cortest.bartlett(cor(z), n = nrow(z)); list(chi = t$chisq, p = t$p.value, df = t$df)",
               packages=("psych",), z=frame[["x1", "x2", "x3"]].to_numpy(float))
    assert got.loc[0, "statistic"] == pytest.approx(float(np.asarray(r["chi"])[0]), rel=1e-10)
    assert got.loc[0, "p-value"] == pytest.approx(float(np.asarray(r["p"])[0]), rel=1e-8, abs=0)


def test_5_6_same_spread_matches_r_mauchly_test_statistic(needs_r):
    """R mauchly.test gives Mauchly's W; -(n - 1 - (2p^2 + p + 2) / (6p)) log W is statsmodels' chi-square. R's p-value
    adds Box's second-order term to the chi-square approximation, so the p-values differ a little (explained)."""
    from simplydata._r import r_call

    table, frame = _example("ability_tests")
    got = table.compare_spreads_of(["x1", "x2", "x3"], against="same spread and no links").as_pandas()
    z = frame[["x1", "x2", "x3"]].to_numpy(float)
    r = r_call("t <- mauchly.test(lm(z ~ 1), X = ~0); list(W = unname(t$statistic), p = t$p.value)", z=z)
    n, p = len(z), 3
    chi = -(n - 1 - (2 * p * p + p + 2) / (6 * p)) * np.log(float(np.asarray(r["W"])[0]))
    assert got.loc[0, "statistic"] == pytest.approx(chi, rel=1e-10)
    assert got.loc[0, "p-value"] == pytest.approx(float(np.asarray(r["p"])[0]), rel=0.05, abs=0)
    assert got.loc[0, "p-value"] != pytest.approx(float(np.asarray(r["p"])[0]), rel=1e-4, abs=0)


@pytest.mark.parametrize("kwargs, said", [
    (dict(), "or tests their covariance matrix"), (dict(against="diagonal"), "against= is what the covariance"),
    (dict(against="no links", for_each_group_in="school"), "leave out for_each_group_in="),
    (dict(against=[["x1"], ["x3"]]), "hold each listed column once"),
    (dict(against=sdata.number_grid([[1, 0], [0, 1]])), "3 rows and 3 columns")])
def test_5_6_covariance_tests_refuse_what_they_do_not_do(kwargs, said):
    table, _ = _example("ability_tests")
    with pytest.raises(SimplydataError, match=said):
        table.compare_spreads_of(["x1", "x2", "x3"], **kwargs)


def test_5_6_against_needs_a_list_of_columns():
    table, _ = _example("ability_tests")
    with pytest.raises(SimplydataError, match="against= goes with a list of columns"):
        table.compare_spreads_of("x1", for_each_group_in="school", against="no links")


@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("level", [95, 90])
def test_5_6_compare_average_to_a_list_gives_confint_mvmean(fast, level, capsys):
    from statsmodels.stats.multivariate import confint_mvmean

    table, frame = _example("school", fast)
    options = {} if level == 95 else {"interval": level}
    got = table.compare_average_to(["marks", "sleep"], [60, 8], **options).as_pandas()
    low, high, _ = confint_mvmean(frame[["marks", "sleep"]].dropna().to_numpy(float), alpha=1 - level / 100)
    for i, column in enumerate(["marks", "sleep"]):
        assert got.loc[0, f"average of {column} {level} % CI low"] == pytest.approx(float(low[i]), rel=1e-12)
        assert got.loc[0, f"average of {column} {level} % CI high"] == pytest.approx(float(high[i]), rel=1e-12)
    assert list(got.columns)[-1] == "rows"
    assert f"The {level} % interval of each average" in capsys.readouterr().out


def test_5_6_the_intervals_of_each_average_equal_r_t_test(needs_r):
    from simplydata._r import r_call

    table, frame = _example("school")
    got = table.compare_average_to(["marks", "sleep"], [60, 8]).as_pandas()
    used = frame[["marks", "sleep"]].dropna()
    for column in ("marks", "sleep"):
        r = r_call("list(ci = t.test(x)$conf.int)", x=used[column].to_numpy(float))
        ci = np.asarray(r["ci"])
        assert [got.loc[0, f"average of {column} 95 % CI low"], got.loc[0, f"average of {column} 95 % CI high"]] == \
            pytest.approx(list(ci), rel=1e-10)


@pytest.mark.parametrize("name", ["test_cov", "test_cov_diagonal", "test_cov_spherical", "test_cov_blockdiagonal",
                                  "cortest.bartlett", "confint_mvmean"])
def test_5_6_new_pointers_lead_to_the_word(name, capsys):
    sdata.help(name)
    text = " ".join(capsys.readouterr().out.split())
    word = "table.compare_average_to(" if name == "confint_mvmean" else "table.compare_spreads_of("
    assert text.split("In simplydata this is ")[1].startswith(word), text


def test_5_6_confint_mvmean_fromstats_stays_a_hand_over(capsys):
    """J14 (recommended): from summary statistics only, it stays statsmodels' job."""
    sdata.help("confint_mvmean_fromstats")
    text = " ".join(capsys.readouterr().out.split())
    assert "is a name from other tools" in text and "sm.stats.confint_mvmean_fromstats(" in text
    assert "compare_average_to([" in text, text


def test_5_2_huber_scale_works_in_find_interval_of_too():
    import statsmodels.api as sm

    table, frame = _example("school")
    got = table.find_interval_of("marks", summary="huber scale", resamples=199).as_pandas()
    want = float(sm.robust.scale.huber(frame["marks"].dropna().to_numpy(float))[1])
    assert got.loc[0, "marks"] == pytest.approx(want, rel=1e-12)
    assert got.loc[0, "marks 95 % CI low"] < want < got.loc[0, "marks 95 % CI high"]
