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
