"""The owner's four checks on the statsmodels words of batches 1-5 (2026-12-03): chain sweep, reflexes, the
statsmodels walk-through and the real-program replay. Each test here failed before its fix.

- the KernelCensoredReg hand-over writes a call that runs in statsmodels 0.15 (one x column stops there);
- rows_ahead= takes a list, as its opposite rows_back= does (one column for each number);
- R names a statsmodels user types (ad.test, glm.nb, ca.jo, mauchly.test) and the guesses a programmer makes from
  the job (fit_kernel_density_to, add_lagged_column ...) lead to the word;
- the "leave out ..." refusals of the new routes end with a call to copy, written with the user's own columns, that
  runs.
"""
import re

import numpy as np
import pytest

import simplydata as sdata
from simplydata import SimplydataError
from simplydata._other_names import OTHER_NAMES

ENGINES = [False, True]


def _example(name, fast=False):
    with sdata.hide_answer_lines():
        frame = sdata.get_example(name).as_pandas()
    return sdata.table(frame, fast=fast), frame


# ---------------------------------------------------------------- the KernelCensoredReg hand-over runs
def test_kernel_censored_reg_hand_over_call_runs_in_statsmodels():
    import statsmodels.api as sm

    text = OTHER_NAMES["table"]["KernelCensoredReg"]
    start = text.index("sm.nonparametric.KernelCensoredReg(")
    call = text[start:text.index(".fit()", start) + len(".fit()")]
    _, df = _example("trial")
    fitted = eval(call, {"sm": sm, "df": df})  # the call as the pointer writes it
    assert len(np.asarray(fitted[0])) == len(df)
    assert "add_smoothed_column(" in text and 'test_method="kernel"' in text


# ---------------------------------------------------------------- rows_ahead= takes a list, as rows_back= does
@pytest.mark.parametrize("fast", ENGINES)
def test_rows_ahead_list_gives_one_column_for_each_number(fast, capsys):
    table, frame = _example("visitors", fast)
    got = table.add_previous_value_column("next", from_column="visitors", rows_ahead=[1, 2],
                                          for_each_group_in="museum", sorted_by="month").as_pandas()
    want = frame.sort_values(["museum", "month"], kind="stable")
    for k in (1, 2):
        one = table.add_previous_value_column(f"one_{k}", from_column="visitors", rows_ahead=k,
                                              for_each_group_in="museum", sorted_by="month").as_pandas()
        assert got[f"next_{k}"].tolist() == pytest.approx(one[f"one_{k}"].tolist(), nan_ok=True)
        shifted = want.groupby("museum")["visitors"].shift(-k)
        assert got.loc[shifted.index, f"next_{k}"].astype(float).tolist() == pytest.approx(
            shifted.astype(float).tolist(), nan_ok=True)
    assert '"next_1" and "next_2" are visitors from 1 and 2 rows after' in " ".join(capsys.readouterr().out.split())


def test_rows_ahead_list_refusals_name_rows_ahead():
    table, _ = _example("weather")
    with pytest.raises(SimplydataError, match=r"rows_ahead= takes one whole number, or a list"):
        table.add_previous_value_column("n", from_column="temperature", rows_ahead=[1, 1])
    with pytest.raises(SimplydataError, match="not both"):
        table.add_previous_value_column("n", from_column="temperature", rows_ahead=[1, 2], rows_back=2)


# ---------------------------------------------------------------- names a statsmodels or R user types
@pytest.mark.parametrize("name, word", [
    ("ad.test", 'table.compare_shape_to("marks", "normal", test_method="anderson-darling")'),
    ("glm.nb", 'table.explain("days_absent", using=["hours"], outcome="counts that vary a lot")'),
    ("ca.jo", "table.forecast("),
    ("mauchly.test", "table.compare_spreads_of("),
])
def test_r_names_lead_to_the_word(name, word, capsys):
    sdata.help(name)
    text = " ".join(capsys.readouterr().out.split())
    assert text.split("In simplydata this is ")[1].startswith(word), text


@pytest.mark.parametrize("guess, word", [
    ("fit_kernel_density_to", "table.fit_distribution_to("),
    ("add_lagged_column", "table.add_previous_value_column("),
    ("add_lag_columns", "table.add_previous_value_column("),
    ("check_cointegration_of", "table.check_steady_over_time("),
    ("find_huber_scale_of", "table.find_summary_of("),
    ("find_robust_covariance_of", "table.find_correlation_between("),
    ("find_canonical_correlation_between", "table.find_correlation_between("),
])
def test_guessed_words_point_to_the_word(guess, word):
    table, _ = _example("school")
    with pytest.raises(AttributeError) as stop:
        getattr(table, guess)
    assert str(stop.value).split("In simplydata this is ")[1].startswith(word), str(stop.value)


# ---------------------------------------------------------------- refusals end with a call to copy that runs
def _copied(message):
    found = re.search(r"For example[,:]\s+(table\..+)$", message.strip(), re.S)
    assert found, message
    return found.group(1).strip()


CASES = [
    ("trial", lambda t: t.add_smoothed_column("s", from_column="days", test_method="kernel", sorted_by="age",
                                              window=3)),
    ("sensor", lambda t: t.explain("signal", using=["vibration"], sorted_by="time", rows_back=2, weights="vibration")),
    ("school", lambda t: t.explain(["marks", "hours"], using=["sleep"], weights="sleep")),
    ("school", lambda t: t.explain("marks", using=["hours"], split_gap_between="breakfast", robust_errors=True)),
    ("school", lambda t: t.explain("days_absent", using=["hours"], outcome="positive numbers or zero", weights="sleep")),
    ("school", lambda t: t.compare_average_to(["marks", "sleep"], [60, 8], with_seed=5)),
    ("school", lambda t: t.find_correlation_between(["hours", "sleep"], ["marks", "days_absent"],
                                                    test_method="spearman")),
    ("sensor", lambda t: t.forecast(["signal", "vibration"], sorted_by="time", rows_back=2, test_method="arima")),
    ("shop", lambda t: t.add_rolling_column("b", from_column="sales", with_column="customers", window=5,
                                            show="slope", centre=True)),
]


@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("name, call", CASES)
def test_leave_out_refusals_end_with_a_call_that_runs(fast, name, call):
    table, _ = _example(name, fast)
    with pytest.raises(SimplydataError) as stop:
        call(table)
    copy = _copied(str(stop.value))
    fresh, _ = _example(name, fast)
    with sdata.hide_answer_lines():
        result = eval(copy, {"table": fresh, "sdata": sdata})
    assert result is not None


# ================================================================ the coordinator's decisions (2026-12-03)
import warnings  # noqa: E402

import statsmodels.api as sm  # noqa: E402


def _quiet(fit):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        with np.errstate(all="ignore"):
            return fit()


def _x(frame, using):
    return sm.add_constant(frame[using].to_numpy(float))


def _count_fit(model, **cov):
    """The parent fitted as explain() fits the count models: BFGS, then Newton from there (with cov_type=)."""
    first = _quiet(lambda: model.fit(method="bfgs", maxiter=5000, gtol=1e-10, disp=0))
    return _quiet(lambda: model.fit(start_params=first.params, method="newton", maxiter=200, disp=0, **cov))


# ---------------------------------------------------------------- 1. kernel smoothing takes smoothness=
@pytest.mark.parametrize("fast", ENGINES)
def test_kernel_smoothness_is_the_kernelreg_bandwidth(fast, capsys):
    from statsmodels.nonparametric.kernel_regression import KernelReg

    table, frame = _example("trial", fast)
    got = table.add_smoothed_column("s", from_column="days", test_method="kernel", sorted_by="age",
                                    smoothness=5).as_pandas()["s"].to_numpy(float)
    x, y = frame["age"].to_numpy(float), frame["days"].to_numpy(float)
    model = _quiet(lambda: KernelReg(y, x, var_type="c", bw=[5.0]))
    want = _quiet(lambda: model.fit(data_predict=x))[0]
    assert got == pytest.approx(np.asarray(want), rel=1e-12)
    said = " ".join(capsys.readouterr().out.split())
    assert "the bandwidth given (smoothness=5, statsmodels bw=[5])" in said


# ---------------------------------------------------------------- 2. interval= and robust_errors= on the new routes
GLM_CASES = [  # (table, column, using, options of explain, parent GLM family)
    ("job_training", "re78", ["age"], dict(outcome="positive numbers or zero"),
     lambda: sm.families.Tweedie(var_power=1.5, link=sm.families.links.Log())),
    ("school", "marks", ["hours"], dict(outcome="positive numbers with a long tail"),
     lambda: sm.families.InverseGaussian(link=sm.families.links.Log())),
]


@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("name, column, using, options, family", GLM_CASES)
@pytest.mark.parametrize("extra, cov", [(dict(interval=90), {}), (dict(robust_errors=True), dict(cov_type="HC0"))])
def test_glm_families_take_interval_and_robust_errors_from_statsmodels(fast, name, column, using, options, family,
                                                                       extra, cov, capsys):
    table, frame = _example(name, fast)
    got = table.explain(column, using=using, **options, **extra).as_pandas()
    used = frame.dropna(subset=[column] + using)
    parent = _quiet(lambda: sm.GLM(used[column].to_numpy(float), _x(used, using), family=family()).fit(
        method="IRLS", tol=1e-10, maxiter=100, scale="X2", **cov))
    level = extra.get("interval", 95)
    ends = np.asarray(parent.conf_int(alpha=1 - level / 100))
    assert list(got["log ratio of averages"]) == pytest.approx(list(parent.params), rel=1e-8)
    assert list(got["standard error"]) == pytest.approx(list(parent.bse), rel=1e-8)
    assert list(got[f"{level} % CI low"]) == pytest.approx(list(np.exp(ends[:, 0])), rel=1e-8)
    assert list(got[f"{level} % CI high"]) == pytest.approx(list(np.exp(ends[:, 1])), rel=1e-8)
    if cov:
        assert 'cov_type="HC0"' in " ".join(capsys.readouterr().out.split())


def _models():
    from statsmodels.discrete import discrete_model, truncated_model

    return [  # (table, column, using, options of explain, parent model)
        ("school", "days_absent", ["hours"], dict(outcome="counts with any spread"),
         lambda y, X: discrete_model.GeneralizedPoisson(y, X, p=1)),
        ("school", "days_absent", ["hours"], dict(outcome="counts that vary a lot", spread_power=1),
         lambda y, X: discrete_model.NegativeBinomialP(y, X, p=1)),
        ("fruit", "count", ["price"], dict(outcome="counts above zero"),
         lambda y, X: truncated_model.TruncatedLFPoisson(y, X, truncation=0)),
        ("fruit", "count", ["price"], dict(outcome="counts above zero that vary a lot"),
         lambda y, X: truncated_model.TruncatedLFNegativeBinomialP(y, X, truncation=0, p=2)),
    ]


@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("case", range(4))
@pytest.mark.parametrize("extra", [dict(interval=90), dict(robust_errors=True), dict(robust_errors="cluster")])
def test_count_models_take_interval_and_robust_errors_from_statsmodels(fast, case, extra):
    name, column, using, options, make = _models()[case]
    table, frame = _example(name, fast)
    cluster = {"school": "school", "fruit": "shop"}[name]
    if extra.get("robust_errors") == "cluster":
        extra = dict(robust_errors=cluster)
    with sdata.hide_answer_lines():
        got = table.explain(column, using=using, **options, **extra).as_pandas()
    used = frame.dropna(subset=[column] + using + [cluster])
    cov = {}
    if extra.get("robust_errors") is True:
        cov = dict(cov_type="HC0")
    elif "robust_errors" in extra:
        cov = dict(cov_type="cluster", cov_kwds={"groups": np.unique(used[cluster].astype(str),
                                                                      return_inverse=True)[1]})
    parent = _count_fit(make(used[column].to_numpy(float), _x(used, using)), **cov)
    k = len(using) + 1
    level = extra.get("interval", 95)
    ends = np.asarray(parent.conf_int(alpha=1 - level / 100))[:k]
    assert list(got["log rate ratio"]) == pytest.approx(list(parent.params[:k]), rel=1e-6)
    assert list(got["standard error"]) == pytest.approx(list(parent.bse[:k]), rel=1e-5)
    assert list(got[f"{level} % CI low"]) == pytest.approx(list(np.exp(ends[:, 0])), rel=1e-5)


@pytest.mark.parametrize("fast", ENGINES)
def test_zero_inflated_generalised_poisson_takes_interval_and_robust_errors(fast):
    from statsmodels.discrete.count_model import ZeroInflatedGeneralizedPoisson

    table, frame = _example("meadow", fast)
    with sdata.hide_answer_lines():
        got = table.explain("thistle", using=["nettle"], outcome="counts with many zeros and any spread",
                            zero_part_using=["moss"], interval=90, robust_errors=True).as_pandas()
    parent = _count_fit(ZeroInflatedGeneralizedPoisson(frame["thistle"].to_numpy(float), _x(frame, ["nettle"]),
                                                       exog_infl=_x(frame, ["moss"]), inflation="logit", p=1),
                        cov_type="HC0")
    ends = np.asarray(parent.conf_int(alpha=0.1))
    count, zero = got[got["part"] == "count"], got[got["part"] == "extra zeros"]
    assert list(count["standard error"]) == pytest.approx(list(parent.bse[2:4]), rel=1e-5)
    assert list(zero["standard error"]) == pytest.approx(list(parent.bse[:2]), rel=1e-5)
    assert list(count["90 % CI low"]) == pytest.approx(list(np.exp(ends[2:4, 0])), rel=1e-5)


@pytest.mark.parametrize("robust, said", [
    ("HC3", "has only the HC0 sandwich"), ("in time order", "least-squares sandwich of outcome=\"numbers\""),
    (["school", "class"], "least-squares sandwich")])
def test_count_models_name_the_parents_limit_for_other_sandwiches(robust, said):
    table, _ = _example("school")
    with pytest.raises(SimplydataError, match=re.escape(said)):
        table.explain("days_absent", using=["hours"], outcome="counts with any spread", robust_errors=robust)


@pytest.mark.parametrize("fast", ENGINES)
def test_a_list_to_explain_takes_interval_from_multivariate_ls(fast):
    from statsmodels.multivariate.multivariate_ols import MultivariateLS

    table, frame = _example("school", fast)
    with sdata.hide_answer_lines():
        got = table.explain(["marks", "hours"], using=["sleep"], interval=90).as_pandas()
    used = frame.dropna(subset=["marks", "hours", "sleep"])
    fit = MultivariateLS(used[["marks", "hours"]].to_numpy(float), _x(used, ["sleep"])).fit()
    ends = np.asarray(fit.conf_int(alpha=0.1))  # (column explained, term, low and high)
    terms = got[got["term"].isin(["(intercept)", "sleep"])]  # each column's terms in turn
    assert list(terms["90 % CI low"]) == pytest.approx(list(ends[:, :, 0].reshape(-1)), rel=1e-10)
    assert list(terms["90 % CI high"]) == pytest.approx(list(ends[:, :, 1].reshape(-1)), rel=1e-10)


def test_a_list_to_explain_names_multivariate_ls_limit_for_robust_errors():
    table, _ = _example("school")
    with pytest.raises(SimplydataError, match=r"statsmodels MultivariateLS has no robust \(sandwich\) errors"):
        table.explain(["marks", "hours"], using=["sleep"], robust_errors=True)


# ---------------------------------------------------------------- 3. CovM says it works like the S-estimator
def test_robust_covariance_m_says_statsmodels_default_method_s(capsys):
    table, _ = _example("ability_tests")
    table.find_correlation_between("x1", "x2", "x3", show="covariance", giving_outliers_less_weight="M")
    said = " ".join(capsys.readouterr().out.split())
    assert 'statsmodels CovM() works with its own default method="S"' in said
    assert '"M" gives the same covariances as "S"' in said


# ---------------------------------------------------------------- 5. a log link on numbers
def test_numbers_with_a_log_link_points_to_the_gamma_log_link_not_inverse_gaussian():
    table, _ = _example("clinic")
    with pytest.raises(SimplydataError) as stop:
        table.explain("crp", using=["procalcitonin"], outcome="numbers with a log link")
    text = str(stop.value)
    assert "long tail" not in text and "inverse" not in text.lower()
    copy = re.search(r"^\s+(table\.explain\(.+\))$", text, re.M).group(1)
    assert 'outcome="positive numbers"' in copy
    fresh, _ = _example("clinic")
    with sdata.hide_answer_lines():
        assert eval(copy, {"table": fresh}) is not None
    assert "sm.families.Gaussian(sm.families.links.Log())" in text


# ---------------------------------------------------------------- 6. groups
@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("method, parent", [("normal scores", "corr_normal_scores"),
                                            ("signs around median", "corr_quadrant")])
def test_statsmodels_measures_take_groups(fast, method, parent):
    from statsmodels.stats import covariance

    table, frame = _example("school", fast)
    with sdata.hide_answer_lines():
        got = table.find_correlation_between("hours", "sleep", test_method=method,
                                             for_each_group_in="class").as_pandas()
    assert list(got.columns) == ["class", "column 1", "column 2", "method", "r", "rows"]
    for _, row in got.iterrows():
        part = frame[frame["class"] == row["class"]][["hours", "sleep"]].dropna().to_numpy(float)
        assert row["r"] == pytest.approx(float(getattr(covariance, parent)(part)[0, 1]), rel=1e-12)
        assert row["rows"] == len(part)


def _two_groups(fast):
    rng = np.random.default_rng(3)
    parts = []
    for name in ("north", "south"):
        walk = np.cumsum(rng.normal(size=80))
        parts.append(dict(region=[name] * 80, day=list(range(80)), a=list(10 + walk + rng.normal(scale=0.5, size=80)),
                          b=list(np.cumsum(rng.normal(size=80)))))
    data = {k: sum((p[k] for p in parts), []) for k in parts[0]}
    return sdata.table(data, fast=fast), data


@pytest.mark.parametrize("fast", ENGINES)
def test_wander_together_takes_groups(fast):
    from statsmodels.tsa.stattools import coint

    table, data = _two_groups(fast)
    with sdata.hide_answer_lines():
        got = table.check_steady_over_time(["a", "b"], sorted_by="day", for_each_group_in="region").as_pandas()
    assert list(got["region"]) == ["north", "south"]
    for i, name in enumerate(("north", "south")):
        rows = [j for j, r in enumerate(data["region"]) if r == name]
        a, b = np.asarray(data["a"])[rows], np.asarray(data["b"])[rows]
        statistic, p, _ = coint(a, b[:, None], trend="c")
        assert got.loc[i, "statistic"] == pytest.approx(statistic, rel=1e-12)
        assert got.loc[i, "p-value"] == pytest.approx(p, rel=1e-12)
