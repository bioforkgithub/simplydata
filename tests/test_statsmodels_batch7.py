"""statsmodels batch 7 (approved by Manish 2026-12-03, "with your recommendations"): GEE working correlations and
ordinal GEE. Every number is compared with its parent package (statsmodels) directly, and with R where an R package
simplydata uses has the method (geepack, MASS polr with sandwich).

- 7.1 within_groups="each pair its own" ("unstructured"): statsmodels Unstructured, time= the position of each row in
  its group (rows in table order). R geepack corstr = "unstructured" scales every pair by one common variance;
  statsmodels by the variance of each position (shown below on geepack's ohio data).
- 7.2 within_groups="by gap in time" ("stationary") with rows_back= the longest gap (1 unless given): statsmodels
  Stationary(max_lag=rows_back, grid=True). No R package simplydata uses has it.
- 7.3 grouped_by=["school", "class"] with effects="for the whole population": statsmodels Nested.
- 7.4 outcome="ordered groups" with GEE: statsmodels OrdinalGEE with GlobalOddsRatio("ordinal") ("alike") or
  OrdinalIndependence ("independent"). With independence its estimates are R MASS::polr's; the standard errors differ
  from R sandwich::vcovCL(polr) only by the bread (statsmodels the expected information, sandwich polr's observed
  Hessian), shown on geepack's koch data. outcome="groups" with GEE stops: statsmodels NominalGEE solves with a
  derivative that leaves out the links between the groups (shown below), so its standard errors are wrong.
- 7.5 Equivalence stays a hand-over (J16).
"""
import contextlib
import io
import re

import numpy as np
import pandas as pd
import pytest

import simplydata as sdata
from simplydata import SimplydataError

ENGINES = [False, True]
POPULATION = dict(effects="for the whole population")
AGREE = ["strongly disagree", "disagree", "neutral", "agree", "strongly agree"]


def _said(capsys):
    return " ".join(capsys.readouterr().out.split())


def _quiet(call):
    with contextlib.redirect_stdout(io.StringIO()):
        return call()


def _panel():
    """60 made-up farms of 5 visits each (numpy seed 11): growth with a farm level, a level for each of its two pens
    and visit-to-visit carry-over, a yes/no and a count made from it; the visits of each farm in table order."""
    rng = np.random.default_rng(11)
    rows = []
    for g in range(60):
        level, carry = rng.normal(0, 2), 0.0
        pens = rng.normal(0, 1.5, 2)  # each farm's two pens differ too
        organic = "yes" if g % 2 else "no"
        for visit in range(5):
            feed = round(float(rng.uniform(0, 10)), 2)
            carry = 0.6 * carry + rng.normal(0, 1.5)
            growth = 20 + 1.5 * feed + (2 if organic == "yes" else 0) + level + carry + pens[visit % 2]
            rows.append({"farm": f"F{g:02d}", "pen": f"P{visit % 2}", "visit": visit + 1, "feed": feed,
                         "organic": organic, "growth": round(growth, 3),
                         "sick": "yes" if growth + rng.normal(0, 3) > 31 else "no",
                         "eggs": int(rng.poisson(np.exp(0.5 + 0.08 * feed + level / 8)))})
    return pd.DataFrame(rows)


PANEL = _panel()


def _gap_panel():
    """80 made-up farms of 6 visits (numpy seed 3) whose visits are alike only one or two visits apart (a moving
    average of the visit-to-visit noise), so a correlation for each gap up to 2 makes a valid matrix."""
    rng = np.random.default_rng(3)
    rows = []
    for g in range(80):
        noise = rng.normal(0, 1.5, 8)
        organic = "yes" if g % 2 else "no"
        for visit in range(6):
            feed = round(float(rng.uniform(0, 10)), 2)
            growth = 20 + 1.5 * feed + (2 if organic == "yes" else 0) + noise[visit + 2] + 0.5 * noise[visit + 1] \
                + 0.3 * noise[visit]
            rows.append({"farm": f"F{g:02d}", "feed": feed, "organic": organic, "growth": round(growth, 3),
                         "sick": "yes" if growth + rng.normal(0, 3) > 28 else "no",
                         "eggs": int(rng.poisson(np.exp(0.5 + 0.08 * feed + noise[visit + 2] / 8)))})
    return pd.DataFrame(rows)


GAP_PANEL = _gap_panel()


def _ordinal_panel():
    """50 made-up classes of 6 pupils (numpy seed 5): a mark in three ordered groups from hours and a class level."""
    rng = np.random.default_rng(5)
    rows = []
    for g in range(50):
        level = rng.normal(0, 1)
        for _ in range(6):
            hours = round(float(rng.uniform(0, 6)), 2)
            score = 0.6 * hours + level + rng.logistic()
            rows.append({"class": f"C{g:02d}", "hours": hours,
                         "grade": "low" if score < 1.2 else ("middle" if score < 3 else "high")})
    return pd.DataFrame(rows)


ORDINAL = _ordinal_panel()


def _x(frame, using):
    import statsmodels.api as sm

    X = pd.get_dummies(frame[using], drop_first=True, dtype=float)
    return sm.add_constant(X.to_numpy(float), has_constant="add")


def _family(outcome):
    import statsmodels.api as sm

    return {"numbers": sm.families.Gaussian(), "yes or no": sm.families.Binomial(),
            "counts": sm.families.Poisson()}[outcome]


def _endog(frame, column, outcome):
    return (frame[column] == "yes").to_numpy(float) if outcome == "yes or no" else frame[column].to_numpy(float)


def _parent(frame, column, outcome, structure, **extra):
    import statsmodels.api as sm

    result = sm.GEE(_endog(frame, column, outcome), _x(frame, ["feed", "organic"]), groups=frame["farm"].to_numpy(),
                    family=_family(outcome), cov_struct=structure, **extra).fit(maxiter=200, ctol=1e-10,
                                                                                   ddof_scale=0)
    return result, structure


CASES = [("numbers", "growth", "estimate"), ("yes or no", "sick", "log odds ratio"), ("counts", "eggs", "log rate ratio")]


# ================================================================ 7.1 each pair its own (Unstructured)
@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("outcome, column, effect", CASES)
def test_7_1_each_pair_its_own_is_statsmodels_unstructured(fast, outcome, column, effect, capsys):
    import statsmodels.api as sm

    got = sdata.table(PANEL, fast=fast).explain(column, using=["feed", "organic"], outcome=outcome, grouped_by="farm",
                                               within_groups="each pair its own", **POPULATION).as_pandas()
    time = PANEL.groupby("farm").cumcount().to_numpy()
    parent, structure = _parent(PANEL, column, outcome, sm.cov_struct.Unstructured(), time=time)
    assert list(got[effect]) == pytest.approx(list(parent.params), rel=1e-9)
    assert list(got["standard error"]) == pytest.approx(list(parent.bse), rel=1e-9)
    said = _said(capsys)
    pairs = np.asarray(structure.dep_params)
    assert f"1 and 2: {pairs[0, 1]:.3g}" in said and f"4 and 5: {pairs[3, 4]:.3g}" in said, said
    assert "statsmodels GEE(family=" in said and "cov_struct=Unstructured(), time= the position of each row" in said


@pytest.mark.parametrize("fast", ENGINES)
def test_7_1_unstructured_is_another_spelling_and_the_pairs_are_fit_measures(fast):
    table = sdata.table(PANEL, fast=fast)
    one = _quiet(lambda: table.explain("growth", using=["feed"], grouped_by="farm", within_groups="each pair its own",
                                       **POPULATION).as_pandas())
    other = _quiet(lambda: table.explain("growth", using=["feed"], grouped_by="farm", within_groups="unstructured",
                                         **POPULATION))
    assert list(other.as_pandas()["estimate"]) == list(one["estimate"])
    measures = _quiet(lambda: table.explain("growth", using=["feed"], grouped_by="farm", show="how well it fits",
                                            within_groups="each pair its own", **POPULATION)).as_pandas()
    names = list(measures["measure"])
    assert [n for n in names if n.startswith("working correlation")] == [
        f"working correlation, rows {a} and {b}" for a in range(1, 6) for b in range(a + 1, 6)]


def test_7_1_geepack_unstructured_differs_only_by_its_common_scale(needs_r):
    """R geepack::geeglm(corstr = "unstructured") gives each pair the moment sum(r_j r_k) / (n phi), phi one variance
    for all positions; statsmodels Unstructured divides by the variance of each position. From geepack's own Pearson
    residuals, the common-scale sum gives geepack's correlations exactly and the per-position one does not; that is
    the whole difference (and the estimates differ through it)."""
    from simplydata._r import r_call

    out = r_call('data(ohio, package = "geepack"); m <- geepack::geeglm(resp ~ age + smoke, id = id, data = ohio, '
                 'family = binomial, corstr = "unstructured"); list(r = as.numeric(residuals(m, type = "pearson")), '
                 "a = unname(summary(m)$corr[, 1]), phi = unname(summary(m)$dispersion[1, 1]), "
                 "resp = ohio$resp, age = ohio$age, smoke = ohio$smoke, id = ohio$id, b = unname(coef(m)))",
                 packages=("geepack",))
    residuals = np.asarray(out["r"], dtype=float).reshape(-1, 4)
    n, phi = residuals.shape[0], float(np.asarray(out["phi"])[0])
    pairs = [(a, b) for a in range(4) for b in range(a + 1, 4)]
    common = [float((residuals[:, a] * residuals[:, b]).sum()) / n / phi for a, b in pairs]
    own = [float((residuals[:, a] * residuals[:, b]).sum() / np.sqrt((residuals[:, a] ** 2).sum()
                                                                     * (residuals[:, b] ** 2).sum())) for a, b in pairs]
    assert np.asarray(out["a"], dtype=float) == pytest.approx(common, rel=1e-6)
    assert max(abs(x - y) for x, y in zip(np.asarray(out["a"], dtype=float), own)) > 0.02
    frame = pd.DataFrame({"wheeze": np.where(np.asarray(out["resp"]) == 1, "yes", "no"),
                          "age": np.asarray(out["age"], dtype=float), "smoke": np.asarray(out["smoke"], dtype=float),
                          "id": [str(i) for i in np.asarray(out["id"])]})
    got = _quiet(lambda: sdata.table(frame).explain("wheeze", using=["age", "smoke"], outcome="yes or no",
                                                    grouped_by="id", within_groups="each pair its own",
                                                    **POPULATION)).as_pandas()
    # statsmodels Unstructured on ohio (checked in the probe): -1.88624073 -0.11586852 0.2556815; geepack's differ
    assert list(got["log odds ratio"]) == pytest.approx([-1.88624073, -0.11586852, 0.2556815], abs=1e-7)
    assert list(np.asarray(out["b"], dtype=float)) == pytest.approx([-1.8885638, -0.1148972, 0.2534880], abs=1e-6)


# ================================================================ 7.2 by gap in time (Stationary)
@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("outcome, column, effect", CASES)
@pytest.mark.parametrize("rows_back", [None, 1, 3])
def test_7_2_by_gap_in_time_is_statsmodels_stationary(fast, outcome, column, effect, rows_back, capsys):
    import statsmodels.api as sm

    import warnings

    extra = {} if rows_back is None else {"rows_back": rows_back}
    got = sdata.table(GAP_PANEL, fast=fast).explain(column, using=["feed", "organic"], outcome=outcome,
                                                   grouped_by="farm", within_groups="by gap in time", **POPULATION,
                                                   **extra).as_pandas()
    lag = rows_back or 1  # statsmodels Stationary's own default, max_lag=1
    with warnings.catch_warnings():
        warnings.simplefilter("error")  # the parent settles on these rows
        parent, structure = _parent(GAP_PANEL, column, outcome, sm.cov_struct.Stationary(max_lag=lag, grid=True))
    assert list(got[effect]) == pytest.approx(list(parent.params), rel=1e-9)
    assert list(got["standard error"]) == pytest.approx(list(parent.bse), rel=1e-9)
    said = _said(capsys)
    assert f"Stationary(max_lag={lag}, grid=True)" in said and f"each gap up to {lag} row" in said
    gaps = np.asarray(structure.dep_params)[1:]
    assert f"1 row apart {gaps[0]:.3g}" in said and "further apart 0" in said, said
    assert "valid correlation matrix" not in said and "did not settle" not in said


def test_7_2_correlations_by_gap_that_make_no_valid_matrix_get_a_note(capsys):
    """On PANEL the visits stay alike over every gap (a farm level and carry-over): one correlation for gap 1 (about
    0.7) and 0 beyond make a matrix with a negative eigenvalue, and statsmodels' fit wanders (it says so)."""
    sdata.table(PANEL).explain("growth", using=["feed", "organic"], grouped_by="farm", within_groups="by gap in time",
                               **POPULATION)
    said = _said(capsys)
    assert "do not make a valid correlation matrix for the longest group (it has a negative eigenvalue)" in said
    assert "did not settle fully" in said


def test_7_2_stationary_is_another_spelling():
    table = sdata.table(GAP_PANEL)
    one = _quiet(lambda: table.explain("growth", using=["feed"], grouped_by="farm", within_groups="by gap in time",
                                       rows_back=2, **POPULATION).as_pandas())
    other = _quiet(lambda: table.explain("growth", using=["feed"], grouped_by="farm", within_groups="stationary",
                                         rows_back=2, **POPULATION).as_pandas())
    assert list(other["standard error"]) == list(one["standard error"])


@pytest.mark.parametrize("extra, said", [
    (dict(rows_back=0), 'is the longest gap, in rows, that has its own correlation: a whole number of 1 or more, not 0'),
    (dict(rows_back=5), "the longest group in \"farm\" has 5 rows, so the longest gap between two of its rows is 4"),
    (dict(rows_back=2.5), "not 2.5"),
])
def test_7_2_refusals_give_a_call(extra, said):
    with pytest.raises(SimplydataError, match=re.escape(said)) as stop:
        sdata.table(PANEL).explain("growth", using=["feed"], grouped_by="farm", within_groups="by gap in time",
                                   **POPULATION, **extra)
    assert 'For example, table.explain("growth", using=["feed"], grouped_by="farm", effects="for the whole ' \
           'population", within_groups="by gap in time", rows_back=1)' in str(stop.value)


def test_7_2_rows_back_without_by_gap_names_the_new_use():
    with pytest.raises(SimplydataError, match=re.escape('or with within_groups="by gap in time" (GEE')):
        sdata.table(PANEL).explain("growth", using=["feed"], grouped_by="farm", rows_back=2, **POPULATION)


# ================================================================ 7.3 groups inside groups (Nested)
@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("outcome, column, effect", CASES)
def test_7_3_groups_inside_groups_is_statsmodels_nested(fast, outcome, column, effect, capsys):
    import statsmodels.api as sm

    got = sdata.table(PANEL, fast=fast).explain(column, using=["feed", "organic"], outcome=outcome,
                                               grouped_by=["farm", "pen"], **POPULATION).as_pandas()
    parent, structure = _parent(PANEL, column, outcome, sm.cov_struct.Nested(), dep_data=PANEL["pen"].to_numpy())
    assert list(got[effect]) == pytest.approx(list(parent.params), rel=1e-9)
    assert list(got["standard error"]) == pytest.approx(list(parent.bse), rel=1e-9)
    parts = np.asarray(structure.vcomp_coeff)
    said = _said(capsys)
    assert '60 groups in "farm" and 120 groups of "pen" inside them' in said
    assert f"variance between them {parts[0]:.3g}" in said and f"inside them {parts[1]:.3g}" in said, said
    assert f"within {structure.scale - parts.sum():.3g}" in said and "cov_struct=Nested()" in said


def test_7_3_nested_variance_parts_are_fit_measures():
    import statsmodels.api as sm

    measures = _quiet(lambda: sdata.table(PANEL).explain("growth", using=["feed", "organic"],
                                                         grouped_by=["farm", "pen"], show="how well it fits",
                                                         **POPULATION)).as_pandas().set_index("measure")
    _, structure = _parent(PANEL, "growth", "numbers", sm.cov_struct.Nested(), dep_data=PANEL["pen"].to_numpy())
    parts = structure.summary()["Variance"]
    assert measures.loc["variance between groups", "value"] == pytest.approx(parts.iloc[0], rel=1e-9)
    assert measures.loc["variance between groups inside groups", "value"] == pytest.approx(parts.iloc[1], rel=1e-9)
    assert measures.loc["variance within groups", "value"] == pytest.approx(parts.iloc[2], rel=1e-9)


def test_7_3_nested_refusals_give_a_call():
    table = sdata.table(PANEL)
    with pytest.raises(SimplydataError, match="within_groups= has no other choice here") as stop:
        table.explain("growth", using=["feed"], grouped_by=["farm", "pen"], within_groups="independent", **POPULATION)
    assert 'For example, table.explain("growth", using=["feed"], grouped_by=["farm", "pen"], effects="for the whole ' \
           'population")' in str(stop.value)
    with pytest.raises(SimplydataError, match="plain mixed model and with GEE") as stop:
        table.explain("growth", using=["feed"], grouped_by=["farm", "pen"], own_slope_for="feed")
    assert 'For example, table.explain("growth", using=["feed"], grouped_by=["farm", "pen"])' in str(stop.value)


def test_7_3_out_of_is_refused_with_the_new_structures():
    frame = PANEL.assign(tries=5, hits=PANEL["eggs"].clip(upper=5))
    with pytest.raises(SimplydataError, match=re.escape('which has no within_groups="each pair its own"')) as stop:
        sdata.table(frame).explain("hits", using=["feed"], outcome="yes or no", out_of="tries", grouped_by="farm",
                                   within_groups="each pair its own", **POPULATION)
    assert "For example, table.explain(" in str(stop.value)


# ================================================================ 7.4 ordered groups with GEE (OrdinalGEE)
def _ordinal_parent(structure):
    import statsmodels.api as sm

    codes = ORDINAL["grade"].map({"low": 0.0, "middle": 1.0, "high": 2.0}).to_numpy()
    return sm.OrdinalGEE(codes, ORDINAL[["hours"]].to_numpy(float), groups=ORDINAL["class"].to_numpy(),
                         cov_struct=structure).fit(maxiter=200, ctol=1e-10)


@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("within", ["alike", "independent"])
def test_7_4_ordered_groups_with_gee_is_statsmodels_ordinal_gee(fast, within, capsys):
    import statsmodels.api as sm

    got = sdata.table(ORDINAL, fast=fast).explain("grade", using=["hours"], outcome="ordered groups",
                                                 in_order=["low", "middle", "high"], grouped_by="class",
                                                 within_groups=within, **POPULATION).as_pandas()
    structure = (sm.cov_struct.GlobalOddsRatio("ordinal") if within == "alike"
                 else sm.cov_struct.OrdinalIndependence())
    parent = _ordinal_parent(structure)
    params, bse = np.asarray(parent.params), np.asarray(parent.bse)
    assert got["log odds ratio"].iloc[0] == pytest.approx(params[2], rel=1e-9)
    assert got["standard error"].iloc[0] == pytest.approx(bse[2], rel=1e-9)
    assert got["odds ratio"].iloc[0] == pytest.approx(np.exp(params[2]), rel=1e-9)
    # the cut-points on polr's scale: statsmodels' intercepts of P(grade above the cut) with the other sign
    assert list(got["term"].iloc[1:]) == ["cut-point low | middle", "cut-point middle | high"]
    assert list(got["log odds ratio"].iloc[1:]) == pytest.approx(list(-params[:2]), rel=1e-9)
    said = _said(capsys)
    assert "statsmodels OrdinalGEE" in said and "with the other sign" in said
    if within == "alike":
        assert f"Global odds ratio between rows of the same \"class\" group: {float(structure.dep_params):.3g}" in said


def test_7_4_ordinal_gee_with_independence_equals_r_polr_and_its_errors_differ_only_by_the_bread(needs_r):
    """On geepack's koch data: with independence, statsmodels OrdinalGEE solves polr's own score equations (the same
    estimates as R MASS::polr). Its robust errors are R sandwich's meat (meatCL, HC0, no cluster adjustment) between
    statsmodels' bread, the expected information (cov_naive); R vcovCL uses polr's observed Hessian instead, which
    differs for the cumulative logit (not a canonical link): 0.3392 against R's 0.3392 for trt, 0.02509 against
    0.02472 for day."""
    import statsmodels.api as sm

    from simplydata._r import r_call

    out = r_call('data(koch, package = "geepack"); p <- MASS::polr(ordered(y) ~ trt + day, data = koch, Hess = TRUE, '
                 "control = list(reltol = 1e-14)); list(y = koch$y, trt = koch$trt, day = koch$day, id = koch$id, "
                 "b = unname(c(coef(p), p$zeta)), "
                 'meat = unname(sandwich::meatCL(p, cluster = ~id, type = "HC0", cadjust = FALSE)) * nobs(p), '
                 'v = unname(sandwich::vcovCL(p, cluster = ~id, type = "HC0", cadjust = FALSE)))',
                 packages=("MASS", "sandwich", "geepack"))
    frame = pd.DataFrame({"state": np.array(["poor", "fair", "good"])[np.asarray(out["y"], dtype=int) - 1],
                          "trt": np.asarray(out["trt"], dtype=float), "day": np.asarray(out["day"], dtype=float),
                          "id": [str(i) for i in np.asarray(out["id"])]})
    got = _quiet(lambda: sdata.table(frame).explain("state", using=["trt", "day"], outcome="ordered groups",
                                                    in_order=["poor", "fair", "good"], grouped_by="id",
                                                    within_groups="independent", **POPULATION)).as_pandas()
    b = np.asarray(out["b"], dtype=float)  # trt, day, zeta 1|2, zeta 2|3
    assert list(got["log odds ratio"]) == pytest.approx(list(b), rel=1e-6)
    model = sm.OrdinalGEE(np.asarray(out["y"], dtype=float), frame[["trt", "day"]].to_numpy(float),
                          groups=frame["id"].to_numpy(), cov_struct=sm.cov_struct.OrdinalIndependence())
    bread = np.asarray(model.fit(maxiter=200, ctol=1e-10).cov_naive)
    order = np.zeros((4, 4))  # R's order (trt, day, zeta 1, zeta 2) to statsmodels' (a1, a2, trt, day), a = -zeta
    order[0, 2], order[1, 3], order[2, 0], order[3, 1] = -1, -1, 1, 1
    meat = order @ np.asarray(out["meat"], dtype=float).reshape(4, 4) @ order.T
    ours = np.sqrt(np.diag(bread @ meat @ bread))
    assert list(got["standard error"].iloc[:2]) == pytest.approx(list(ours[2:]), rel=1e-6)
    r_se = np.sqrt(np.diag(np.asarray(out["v"], dtype=float).reshape(4, 4)))
    assert got["standard error"].iloc[1] == pytest.approx(0.025085, abs=1e-6)
    assert r_se[1] == pytest.approx(0.024725, abs=1e-6)


@pytest.mark.parametrize("grouped", [False, True])
def test_7_4_ordered_groups_give_the_same_table_on_the_fast_engine(grouped):
    """Found while testing batch 7: the cut-point rows have no statistic name, and the fast engine (Polars)
    stopped on a text column holding a NaN, also for the ordered groups without grouped_by= (statsmodels
    OrderedModel)."""
    options = dict(grouped_by="class", **POPULATION) if grouped else {}
    tables = [_quiet(lambda: sdata.table(ORDINAL, fast=fast).explain(
        "grade", using=["hours"], outcome="ordered groups", in_order=["low", "middle", "high"], **options).as_pandas())
              for fast in ENGINES]
    assert list(tables[1].columns) == list(tables[0].columns)
    for table in tables:
        assert table["statistic name"].iloc[0] == "z" and table["statistic name"].iloc[1:].isna().all()
    assert list(tables[1]["log odds ratio"]) == pytest.approx(list(tables[0]["log odds ratio"]), rel=1e-12)


def test_7_4_groups_with_gee_stops_and_names_the_parents_fault():
    with pytest.raises(SimplydataError, match="statsmodels NominalGEE, leaves the links between the groups out") as stop:
        sdata.table(ORDINAL).explain("grade", using=["hours"], outcome="groups", grouped_by="class", **POPULATION)
    assert ('For example, table.explain("grade", using=["hours"], outcome="ordered groups", in_order=["high", "low", '
            '"middle"], grouped_by="class", effects="for the whole population")') in str(stop.value)
    # and the reason, in statsmodels itself: NominalGEE's mean_deriv gives each group's chance a derivative in its own
    # coefficients only, while the chance of one group moves with every group's coefficients. When a statsmodels
    # release fixes it, this part fails, and outcome="groups" with GEE can be given.
    import statsmodels.api as sm

    codes = ORDINAL["grade"].map({"low": 0.0, "middle": 1.0, "high": 2.0}).to_numpy()
    X = np.column_stack([np.ones(len(ORDINAL)), ORDINAL["hours"].to_numpy(float)])
    model = sm.NominalGEE(codes, X, groups=ORDINAL["class"].to_numpy(), cov_struct=sm.cov_struct.NominalIndependence())
    params = np.array([0.5, -0.4, 0.2, -0.1])
    model.update_cached_means(params)
    expval, lpr = model.cached_means[0]
    analytic = model.mean_deriv(model.exog_li[0], lpr)
    numeric = np.zeros_like(analytic)
    for j in range(len(params)):
        step = params.copy()
        step[j] += 1e-7
        model.update_cached_means(step)
        numeric[:, j] = (model.cached_means[0][0] - expval) / 1e-7
    assert np.abs(analytic - numeric).max() > 0.01


@pytest.mark.parametrize("extra, said", [
    (dict(), 'add effects="for the whole population" (there is no mixed model for ordered groups yet)'),
    (dict(within_groups="by gap in time", **POPULATION), 'takes within_groups="alike" (the default: one odds ratio'),
    (dict(within_groups="in time order", **POPULATION), 'takes within_groups="alike" (the default: one odds ratio'),
])
def test_7_4_ordered_groups_refusals_give_a_call(extra, said):
    with pytest.raises(SimplydataError, match=re.escape(said)) as stop:
        sdata.table(ORDINAL).explain("grade", using=["hours"], outcome="ordered groups",
                                     in_order=["low", "middle", "high"], grouped_by="class", **extra)
    assert ('For example, table.explain("grade", using=["hours"], outcome="ordered groups", in_order=["low", "middle", '
            '"high"], grouped_by="class", effects="for the whole population")') in str(stop.value)


def test_7_4_ordered_groups_with_groups_inside_groups_is_refused():
    frame = ORDINAL.assign(row=np.tile(["a", "b"], len(ORDINAL) // 2))
    with pytest.raises(SimplydataError, match="statsmodels OrdinalGEE has no groups inside groups"):
        sdata.table(frame).explain("grade", using=["hours"], outcome="ordered groups", in_order=["low", "middle", "high"],
                                   grouped_by=["class", "row"], **POPULATION)


# ================================================================ the new values in the old refusal, and 7.5
def test_7_within_groups_refusal_lists_the_new_values():
    with pytest.raises(SimplydataError, match='"each pair its own" or "by gap in time", not \'free\'') as stop:
        sdata.table(PANEL).explain("growth", using=["feed"], grouped_by="farm", within_groups="free", **POPULATION)
    assert ('For example, table.explain("growth", using=["feed"], grouped_by="farm", effects="for the whole '
            'population", within_groups="each pair its own")') in str(stop.value)


@pytest.mark.parametrize("name, words", [
    ("Unstructured", 'within_groups="each pair its own"'), ("Stationary", 'within_groups="by gap in time", rows_back=2'),
    ("Nested", 'grouped_by=["school", "class"], effects="for the whole population"'),
    ("OrdinalGEE", 'outcome="ordered groups"'), ("ordinal_gee", 'outcome="ordered groups"'),
    ("GlobalOddsRatio", 'outcome="ordered groups"'), ("OrdinalIndependence", 'outcome="ordered groups"'),
    ("Equivalence", "sm.cov_struct.Equivalence(labels="), ("NominalGEE", "leaves the links between the groups out"),
])
def test_7_pointers_name_the_word(name, words, capsys):
    sdata.help(name)
    assert words in _said(capsys), name


@pytest.mark.parametrize("name, example", [("Unstructured", "school"), ("Stationary", "school"), ("Nested", "school"),
                                           ("OrdinalGEE", "course_feedback")])
def test_7_pointer_calls_run(name, example):
    from simplydata._other_names import OTHER_NAMES

    written = OTHER_NAMES["table"][name]
    call = written[:written.index(") ") + 1]
    with sdata.hide_answer_lines():
        table = sdata.get_example(example)
    got = _quiet(lambda: eval(call, {"table": table})).as_pandas()  # noqa: S307 - the pointer's own text
    assert len(got) >= 2


@pytest.mark.parametrize("name", ["Equivalence", "NominalGEE"])
def test_7_hand_over_calls_run_in_statsmodels(name):
    import statsmodels.api as sm

    from simplydata._other_names import OTHER_NAMES

    text = OTHER_NAMES["table"][name]
    start = text.index("sm.")
    call = text[start:text.index(".fit()", start) + len(".fit()")]
    with sdata.hide_answer_lines():
        df = sdata.get_example("school").as_pandas()
    found = eval(call, {"sm": sm, "df": df})  # noqa: S307 - the pointer's own text
    assert np.all(np.isfinite(np.asarray(found.params)))


def test_7_option_pointers_name_rows_back_and_the_new_structures():
    for name, words in (("max_lag", 'rows_back=2 with within_groups="by gap in time"'),
                        ("cov_struct", '"each pair its own" (Unstructured) or "by gap in time" (Stationary'),
                        ("corstr", '"each pair its own" (unstructured)')):
        with pytest.raises(SimplydataError) as stop:
            sdata.table(PANEL).explain("growth", using=["feed"], grouped_by="farm", **{name: 1})
        assert words in str(stop.value), (name, str(stop.value))
