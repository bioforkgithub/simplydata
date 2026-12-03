"""Follow-ups to the statsmodels words of batches 1-7 (owner's standing approval of 2026-12-03). Every number is
compared with its parent package directly, and with R where the brief asks for it. Each test here failed before its
fix.

1. explain(interval=) on the ordered groups: statsmodels OrderedModel conf_int(alpha=) (R MASS::polr with
   confint.default(level =), the Wald intervals the word prints) and, with GEE, statsmodels OrdinalGEE
   GEEResults.conf_int(alpha=). The cut-points stay log-odds, as before.
2. compare_percent_to(interval=): SciPy binomtest proportion_ci(confidence_level=) and statsmodels
   proportion_confint(alpha=, method=), as R binom.test(conf.level =) and prop.test(correct = FALSE, conf.level =).
3. effects= on add_predicted_column, check_model_of and compare_models, with explain's values: "for the whole
   population" is GEE (within_groups="alike"): statsmodels GEE fittedvalues and resid_pearson (R geepack
   plot.geeglm() draws the Pearson residuals against the fitted values) and GEE.compare_score_test().
4. Messages: the weights= refusal with grouped_by= names the parent of the route; grouped_by= with three columns and
   the ordered groups without in_order= end with a call to copy, which runs.
5. outcome="groups" with GEE stays refused, and its message also gives the multinomial model without grouped_by=, a
   call that runs.
"""
import contextlib
import io
import warnings

import numpy as np
import pytest

import simplydata as sdata
from simplydata import SimplydataError

ENGINES = [False, True]
POP = dict(effects="for the whole population")
ORDER = ["low", "middle", "high"]


def _batch7():
    import importlib.util
    import pathlib

    path = pathlib.Path(__file__).resolve().parent / "test_statsmodels_batch7.py"
    spec = importlib.util.spec_from_file_location("simplydata_tests_batch7_followups", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


B7 = _batch7()
ORDINAL, PANEL = B7.ORDINAL, B7.PANEL


def _said(capsys):
    return " ".join(capsys.readouterr().out.split())


def _quiet(call):
    with contextlib.redirect_stdout(io.StringIO()):
        return call()


def _call_in(message):
    """The call to copy at the end of a refusal."""
    return str(message).rsplit("For example, ", 1)[1].strip()


def _runs(message, table):
    """The call at the end of a refusal runs on the same table."""
    return _quiet(lambda: eval(_call_in(message), {"table": table}))


def _codes(frame):
    return frame["grade"].map({"low": 0.0, "middle": 1.0, "high": 2.0}).to_numpy()


# ================================================================ 1. interval= on the ordered groups
def _ordered_parent():
    """statsmodels OrderedModel as explain() fits it (BFGS, then Newton from there)."""
    from statsmodels.miscmodels.ordinal_model import OrderedModel

    model = OrderedModel(_codes(ORDINAL), ORDINAL[["hours"]].to_numpy(float), distr="logit")
    with warnings.catch_warnings():  # BFGS gives the start only, as in explain()
        warnings.simplefilter("ignore")
        first = model.fit(method="bfgs", disp=0, maxiter=5000, gtol=1e-10)
    return model.fit(start_params=first.params, method="newton", disp=0, maxiter=100)


@pytest.mark.parametrize("fast", ENGINES)
def test_1_ordered_groups_take_interval_as_statsmodels_ordered_model(fast, capsys):
    got = sdata.table(ORDINAL, fast=fast).explain("grade", using=["hours"], outcome="ordered groups", in_order=ORDER,
                                                 interval=90).as_pandas()
    parent = _ordered_parent()
    low, high = np.asarray(parent.conf_int(alpha=0.10))[0]
    assert got["90 % CI low"].iloc[0] == pytest.approx(np.exp(low), rel=1e-9)
    assert got["90 % CI high"].iloc[0] == pytest.approx(np.exp(high), rel=1e-9)
    assert "95 % CI low" not in got.columns
    # the cut-points stay log-odds, on polr's scale, with no interval (as before)
    assert list(got["log odds ratio"].iloc[1:]) == pytest.approx(
        list(parent.model.transform_threshold_params(parent.params)[1:-1]), rel=1e-9)
    assert got["90 % CI low"].iloc[1:].isna().all()
    said = _said(capsys)
    assert "Wald 90 % intervals" in said and "(90 % CI " in said
    # the other outcomes of that route still say their level is fixed
    with pytest.raises(SimplydataError, match=r'interval=90 cannot be used here: .*outcome="groups"'):
        sdata.table(ORDINAL).explain("grade", using=["hours"], outcome="groups", interval=90)


def test_1_ordered_groups_interval_equals_r_polr_confint_default(needs_r):
    from simplydata._r import r_call

    got = _quiet(lambda: sdata.table(ORDINAL).explain("grade", using=["hours"], outcome="ordered groups",
                                                      in_order=ORDER, interval=90)).as_pandas()
    out = r_call("p <- MASS::polr(factor(g, levels = 0:2, ordered = TRUE) ~ h, Hess = TRUE, "
                 "control = list(reltol = 1e-14)); unname(confint.default(p, level = 0.9)[1, ])",
                 packages=("MASS",), g=_codes(ORDINAL), h=ORDINAL["hours"].to_numpy(float))
    low, high = np.asarray(out, dtype=float)
    assert got["90 % CI low"].iloc[0] == pytest.approx(np.exp(low), rel=1e-5)
    assert got["90 % CI high"].iloc[0] == pytest.approx(np.exp(high), rel=1e-5)


@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("within", ["alike", "independent"])
def test_1_ordinal_gee_takes_interval_as_statsmodels_conf_int(fast, within, capsys):
    import statsmodels.api as sm

    got = sdata.table(ORDINAL, fast=fast).explain("grade", using=["hours"], outcome="ordered groups", in_order=ORDER,
                                                 grouped_by="class", within_groups=within, interval=80,
                                                 **POP).as_pandas()
    structure = (sm.cov_struct.GlobalOddsRatio("ordinal") if within == "alike"
                 else sm.cov_struct.OrdinalIndependence())
    parent = B7._ordinal_parent(structure)
    low, high = np.asarray(parent.conf_int(alpha=0.20))[2]
    assert got["80 % CI low"].iloc[0] == pytest.approx(np.exp(low), rel=1e-9)
    assert got["80 % CI high"].iloc[0] == pytest.approx(np.exp(high), rel=1e-9)
    assert list(got["log odds ratio"].iloc[1:]) == pytest.approx(list(-np.asarray(parent.params)[:2]), rel=1e-9)
    assert "Wald 80 % intervals" in _said(capsys)


# ================================================================ 2. compare_percent_to(interval=)
@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("interval_by, parent", [("exact", "beta"), ("wilson", "wilson"),
                                                 ("agresti-coull", "agresti_coull")])
def test_2_compare_percent_to_takes_interval_as_proportion_confint(fast, interval_by, parent, capsys):
    from statsmodels.stats.proportion import proportion_confint

    table = sdata.table(sdata.get_example("school").as_pandas(), fast=fast)
    got = table.compare_percent_to("passed", value="yes", percent=50, interval_by=interval_by,
                                   interval=90).as_pandas().iloc[0]
    hits, n = int(got["matching rows"]), int(got["rows"])
    low, high = proportion_confint(hits, n, alpha=0.10, method=parent)
    assert got["percent 90 % CI low"] == pytest.approx(low * 100, rel=1e-9)
    assert got["percent 90 % CI high"] == pytest.approx(high * 100, rel=1e-9)
    assert "90 % CI" in _said(capsys)


def test_2_compare_percent_to_interval_equals_r(needs_r):
    from simplydata._r import r_call

    table = sdata.get_example("school")
    exact = _quiet(lambda: table.compare_percent_to("passed", value="yes", percent=50, interval=90)).as_pandas().iloc[0]
    wilson = _quiet(lambda: table.compare_percent_to("passed", value="yes", percent=50, interval_by="wilson",
                                                     interval=90)).as_pandas().iloc[0]
    x, n = int(exact["matching rows"]), int(exact["rows"])
    out = r_call("list(b = unname(binom.test(x, n, p = 0.5, conf.level = 0.9)$conf.int), "
                 "w = unname(prop.test(x, n, p = 0.5, correct = FALSE, conf.level = 0.9)$conf.int))", x=x, n=n)
    assert [exact["percent 90 % CI low"], exact["percent 90 % CI high"]] == pytest.approx(
        list(np.asarray(out["b"], dtype=float) * 100), rel=1e-9)
    assert [wilson["percent 90 % CI low"], wilson["percent 90 % CI high"]] == pytest.approx(
        list(np.asarray(out["w"], dtype=float) * 100), rel=1e-9)


def test_2_compare_percent_to_interval_with_same_within_says_why():
    with pytest.raises(SimplydataError, match="same_within= is judged by the interval that goes with its 5 % tests"):
        sdata.get_example("school").compare_percent_to("passed", value="yes", percent=50, same_within=10, interval=90)


# ================================================================ 3. effects= on the model words
def _gee_parent(column, outcome):
    """statsmodels GEE as explain() fits it (exchangeable), column ~ feed + organic in farms."""
    import statsmodels.api as sm

    return B7._parent(PANEL, column, outcome, sm.cov_struct.Exchangeable())[0]


@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("outcome, column", [("numbers", "growth"), ("yes or no", "sick"), ("counts", "eggs")])
def test_3_add_predicted_column_for_the_whole_population_is_statsmodels_gee(fast, outcome, column):
    table = sdata.table(PANEL, fast=fast)
    got = _quiet(lambda: table.add_predicted_column(column, using=["feed", "organic"], outcome=outcome,
                                                    grouped_by="farm", **POP)).as_pandas()
    parent = _gee_parent(column, outcome)
    assert got[f"predicted {column}"].tolist() == pytest.approx(np.asarray(parent.fittedvalues).tolist(), rel=1e-9)
    left = _quiet(lambda: table.add_predicted_column(column, using=["feed", "organic"], outcome=outcome,
                                                     grouped_by="farm", show="residuals", **POP)).as_pandas()
    assert left[f"residual of {column}"].tolist() == pytest.approx(np.asarray(parent.resid_response).tolist(),
                                                                   rel=1e-9, abs=1e-12)


def test_3_add_predicted_column_effects_refusals_are_explains():
    table = sdata.table(PANEL)
    with pytest.raises(SimplydataError, match="goes with grouped_by="):
        table.add_predicted_column("growth", using=["feed"], **POP)
    with pytest.raises(SimplydataError, match=r'effects= is "for the average group" \(the default, a mixed model\)'):
        table.add_predicted_column("growth", using=["feed"], grouped_by="farm", effects="everyone")


@pytest.mark.parametrize("fast", ENGINES)
def test_3_check_model_of_for_the_whole_population_is_geepacks_picture(fast, capsys):
    page = sdata.table(PANEL, fast=fast).check_model_of("sick", using=["feed", "organic"], outcome="yes or no",
                                                       grouped_by="farm", **POP)
    parent = _gee_parent("sick", "yes or no")
    assert page._check_numbers["fitted"].tolist() == pytest.approx(np.asarray(parent.fittedvalues).tolist(),
                                                                   rel=1e-9)
    assert page._check_numbers["residual"].tolist() == pytest.approx(np.asarray(parent.resid_pearson).tolist(),
                                                                     rel=1e-9)
    said = _said(capsys)
    assert "Pearson residuals against fitted values" in said and "R geepack plot.geeglm()" in said


@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("outcome, column", [("numbers", "growth"), ("counts", "eggs")])
def test_3_compare_models_for_the_whole_population_is_statsmodels_score_test(fast, outcome, column, capsys):
    import statsmodels.api as sm

    got = sdata.table(PANEL, fast=fast).compare_models(column, using=["feed"], against=["feed", "organic"],
                                                      outcome=outcome, grouped_by="farm", **POP).as_pandas()
    family = {"numbers": sm.families.Gaussian, "counts": sm.families.Poisson}[outcome]
    small = sm.GEE(B7._endog(PANEL, column, outcome), B7._x(PANEL, ["feed"]), groups=PANEL["farm"].to_numpy(),
                   family=family(), cov_struct=sm.cov_struct.Exchangeable()).fit(maxiter=200, ctol=1e-10,
                                                                                ddof_scale=0)
    big = sm.GEE(B7._endog(PANEL, column, outcome), B7._x(PANEL, ["feed", "organic"]),
                 groups=PANEL["farm"].to_numpy(), family=family(), cov_struct=sm.cov_struct.Exchangeable())
    want = big.compare_score_test(small)
    test = got.iloc[-1]
    assert test["statistic"] == pytest.approx(want["statistic"], rel=1e-9)
    assert test["degrees of freedom"] == want["df"]
    assert test["p-value"] == pytest.approx(want["p-value"], rel=1e-9)
    said = _said(capsys)
    assert "GEE has no likelihood, so there is no AIC or BIC" in said and "compare_score_test()" in said


def test_3_compare_models_for_the_whole_population_without_nesting_gives_a_call_that_runs():
    table = sdata.table(PANEL)
    with pytest.raises(SimplydataError, match="needs one model inside the other") as stop:
        table.compare_models("growth", using=["feed"], against=["organic"], grouped_by="farm", **POP)
    assert _call_in(stop.value) == ('table.compare_models("growth", using=["feed"], against=["feed", "organic"], '
                                    'grouped_by="farm", effects="for the whole population")')
    assert "test: the bigger model against the smaller" in _runs(stop.value, table).as_pandas()["term"].tolist()


# ================================================================ 4. messages
@pytest.mark.parametrize("extra, names, not_named", [
    (POP, "statsmodels GEE", "lme4"),
    (dict(outcome="yes or no"), "R lme4", "statsmodels"),  # its call runs in R lme4: run in the next test
    (dict(), "statsmodels MixedLM", "lme4"),
])
def test_4_weights_with_grouped_by_names_the_parent_of_the_route(extra, names, not_named):
    table = sdata.table(PANEL.assign(w=1.0))
    column = "sick" if extra.get("outcome") == "yes or no" else "growth"
    with pytest.raises(SimplydataError, match="weights= cannot be used with grouped_by=") as stop:
        table.explain(column, using=["feed"], grouped_by="farm", weights="w", **extra)
    assert "; fit without one of them.\nFor example, table.explain(" in str(stop.value)
    text = str(stop.value).split("For example, ")[0]
    assert names in text and not_named not in text
    if "lme4" not in names:
        _runs(stop.value, table)


def test_4_weights_refusal_call_runs_on_the_lme4_route(needs_r):
    table = sdata.table(PANEL.assign(w=1.0))
    with pytest.raises(SimplydataError, match="R lme4") as stop:
        table.explain("sick", using=["feed"], outcome="yes or no", grouped_by="farm", weights="w")
    assert _call_in(stop.value) == 'table.explain("sick", using=["feed"], outcome="yes or no", grouped_by="farm")'
    _runs(stop.value, table)


def test_4_three_grouped_by_columns_end_with_a_call_that_runs():
    frame = PANEL.assign(row=np.tile(["a", "b", "c"], len(PANEL) // 3))
    table = sdata.table(frame)
    with pytest.raises(SimplydataError, match="grouped_by= takes one column, or two") as stop:
        table.explain("growth", using=["feed"], grouped_by=["farm", "pen", "row"])
    assert _call_in(stop.value) == 'table.explain("growth", using=["feed"], grouped_by=["farm", "pen"])'
    _runs(stop.value, table)
    with pytest.raises(SimplydataError, match="grouped_by= takes one column, or two") as stop:
        table.explain("sick", using=["feed"], outcome="yes or no", grouped_by=["farm", "pen", "row"], **POP)
    assert _call_in(stop.value) == ('table.explain("sick", using=["feed"], outcome="yes or no", '
                                    'grouped_by=["farm", "pen"], effects="for the whole population")')
    _runs(stop.value, table)


@pytest.mark.parametrize("extra", [dict(), dict(grouped_by="class"), dict(grouped_by="class", **POP)])
def test_4_ordered_groups_without_in_order_end_with_a_call_that_runs(extra):
    table = sdata.table(ORDINAL)
    with pytest.raises(SimplydataError, match="needs the order of the groups") as stop:
        table.explain("grade", using=["hours"], outcome="ordered groups", **extra)
    grouped = ', grouped_by="class", effects="for the whole population"' if extra else ""
    assert _call_in(stop.value) == ('table.explain("grade", using=["hours"], outcome="ordered groups", '
                                    f'in_order=["high", "low", "middle"]{grouped})')
    _runs(stop.value, table)


# ================================================================ 5. nominal GEE stays refused, with what to use
def test_5_groups_with_gee_also_gives_the_multinomial_model_that_runs():
    table = sdata.table(ORDINAL)
    with pytest.raises(SimplydataError, match="statsmodels NominalGEE") as stop:
        table.explain("grade", using=["hours"], outcome="groups", grouped_by="class", **POP)
    assert _call_in(stop.value) == 'table.explain("grade", using=["hours"], outcome="groups")'
    assert 'robust_errors= does not go with outcome="groups"' in str(stop.value)
    got = _runs(stop.value, table).as_pandas()
    assert set(got["group"]) == {"low", "middle"}
    # the first call of the message (ordinal GEE) runs too
    first = str(stop.value).split("For example, ")[1].split("\n")[0]
    _quiet(lambda: eval(first, {"table": table}))
