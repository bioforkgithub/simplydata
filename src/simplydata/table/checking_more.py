"""Checking and comparing models (phase S3a-3): two new words and new options of known words.

New words (CheckingMoreWords):
* find_columns_that_predict("y", using=[...]): the lasso (or elastic net) with a cross-validated penalty, R
  glmnet::cv.glmnet() and the "one standard error" penalty; no p-values (the columns were chosen by the data).
* find_group_levels_of("y", using=[...], grouped_by="g"): each group's own starting level (and own slope) of a
  mixed model, R lme4::ranef(condVar = TRUE) and coef(), with the warning that they are not data for later tests.

New options of known words (each word calls the function here when the option is given):
* explain(spread_changes_with=, neighbours_alike_in_order_of=): generalised least squares, R nlme::gls().
* compare_models(using=[[...], [...], ...]): an AICc table with Akaike weights; check_on_left_out_rows=True: R
  boot::cv.glm(K = 10).
* check_model_of: the Breusch-Pagan and White tests as notes under the scale-location picture (statsmodels
  het_breuschpagan, het_white); for yes/no a calibration picture, the Hosmer-Lemeshow test (R performance) and the
  Brier score.
* find_model_averages_of(comparing=, within_each_group_in=, over_range_of=): R emmeans contrast(), joint_tests()
  and at=.
* compare_averages_of(grouped_by=): a nested ANOVA, R aov(y ~ group + Error(unit)); compare_averages_of([...]): a
  MANOVA, statsmodels MANOVA (Pillai's trace, as R summary.manova()).
"""

from __future__ import annotations

import math
import warnings

import narwhals as nw
import numpy as np

from .._errors import SimplydataError, friendly
from .rows import _NOT_GIVEN  # with_seed= of find_columns_that_predict: given or not
from .models import _design, _exp, _label, _list_words, _quoted, _r_name, _sort_key
from .stat_tests import _labels_apart, _lost_groups_note, _no_infinite, _num, _skipped_note, _spread, _whole
from .summaries import _p_clause, _p_shown

LEVELS_WARNING = ("these levels are shrunk towards the average and carry uncertainty; do not use them as data in a "
                  "later test (Houslay & Wilson 2017)")
NO_P_VALUES = ("No p-values or confidence intervals: the columns were chosen by the data, so ordinary p-values would "
               "be too small. To test effects, use explain() on rows that were not used to choose the columns.")
GELMAN_STERN = ("Compare the groups with the interaction test, not by which of the tests below have small p-values "
                "(Gelman & Stern 2006).")
LASSO_METHODS = {"lasso": 1.0, "elastic net": 0.5}
LASSO_SPELLINGS = {"elastic-net": "elastic net", "elasticnet": "elastic net", "elastic_net": "elastic net"}
LASSO_OUTCOMES = {"numbers": "gaussian", "yes or no": "binomial", "counts": "poisson"}
# book gaps, batch D (F22): find_columns_that_predict(test_method="step by step"), R stats::step()
STEP_BY_STEP = "step by step"
STEP_SPELLINGS = {"stepwise": STEP_BY_STEP, "step": STEP_BY_STEP, "stepaic": STEP_BY_STEP,
                  "step-by-step": STEP_BY_STEP, "step_by_step": STEP_BY_STEP}
STEP_WARNING = ("The p-values of the final model are too small, and its effects too far from 0, because the same data "
                "chose the columns (Whittingham et al. 2006; Harrell 2015). The lasso, the default (leave out "
                "test_method=), is the steadier choice.")
CV_OUTCOMES = ("numbers", "yes or no", "counts")
COMPARING = ("each pair", "each with the first", "each with the next", "each with the average of the ones before",
             "each with the average", "trend")
COMPARING_OTHERS = {"pairwise": "each pair", "trt.vs.ctrl": "each with the first", "dunnett": "each with the first",
                    "consec": "each with the next", "helmert": "each with the average of the ones before",
                    "eff": "each with the average", "poly": "trend", "polynomial": "trend"}
ADJUST_WORDS = {"tukey": "Tukey's adjustment", "dunnettx": "Dunnett's adjustment (emmeans' close form, dunnettx)",
                "mvt": "the multivariate t adjustment (mvt)", "fdr": "the false discovery rate adjustment (fdr)",
                "sidak": "Sidak's adjustment", "bonferroni": "Bonferroni's adjustment", "holm": "Holm's adjustment",
                "none": "no adjustment"}
TREND_WORDS = {"linear": "straight (linear)", "quadratic": "curved (quadratic)", "cubic": "S-shaped (cubic)",
               "quartic": "degree 4 (quartic)"}
TREND_NULLS = {"straight (linear)": "there were truly no straight trend", "curved (quadratic)": "there were truly no "
               "curve", "S-shaped (cubic)": "there were truly no S-shape", "degree 4 (quartic)": "there were truly no "
               "wavy part (degree 4)"}
# the p-value column of each emmeans adjustment (the R short name stays in the method line)
# the same pattern as find_model_averages_of's released "p-value (Tukey)", so one word gives one set of names
P_COLUMNS = {"tukey": "p-value (Tukey)", "dunnettx": "p-value (Dunnett)", "mvt": "p-value (multivariate t)",
             "fdr": "p-value (false discovery rate)", "sidak": "p-value (Sidak)", "bonferroni": "p-value (Bonferroni)",
             "holm": "p-value (Holm)", "none": "p-value"}
LEFT_OUT_PARTS = 10
LEAST_ROWS = 20
AICC_LIMIT = 40  # Burnham & Anderson (2002): AICc when rows per value estimated are fewer than 40
RANGE_POINTS = 50


def _default_given(step, others):
    """others: [(option name, value, default)]; refuse the ones given that do not go with this option yet."""
    given = [name for name, value, default in others if not (value is default or value == default)]
    if given:
        raise SimplydataError(f"{_list_words(given)} cannot be used with {step} yet.")


def _new_rows_table(words, rows):
    keys = list(dict.fromkeys(k for r in rows for k in r))
    data = {}
    for key in keys:
        given = [r[key] for r in rows if key in r]
        # a column of True/False or text has empty cells, not NaN, where a row has no value (Polars needs one kind)
        empty = None if all(v is None or isinstance(v, (bool, str, np.bool_)) for v in given) else math.nan
        data[key] = [r.get(key, empty) for r in rows]
    return words._new_table(nw.from_dict(data, backend=words._frame.implementation))


# ---------------------------------------------------------------- explain(spread_changes_with=, neighbours_...)
def _order_values(words, name):
    """The values of neighbours_alike_in_order_of= as numbers (dates as days), with their empty cells."""
    frame = words._frame
    dtype = frame.schema[name]
    if dtype.is_temporal():
        import pandas as pd

        values = pd.to_datetime(frame[name].to_pandas())
        empty = values.isna().to_numpy()
        days = ((values - values.min()) / pd.Timedelta(days=1)).to_numpy(dtype=float)
        return days, empty, "days"
    if not dtype.is_numeric():
        raise SimplydataError(f'neighbours_alike_in_order_of="{name}" needs numbers or dates (the order of the rows, '
                              "such as a year or a date); it holds text.")
    values = frame[name].cast(nw.Float64).to_numpy().astype(float)
    return values, np.isnan(values), None


def explain_gls(words, column, using, spread, order, others):
    """explain(..., spread_changes_with=, neighbours_alike_in_order_of=): R nlme::gls()."""
    from .checking_r import gls

    step = "explain(spread_changes_with=, neighbours_alike_in_order_of=)"
    outcome = dict((n, v) for n, v, _ in others).get("outcome=", "numbers")
    if outcome != "numbers":
        raise SimplydataError('spread_changes_with= and neighbours_alike_in_order_of= are for outcome="numbers" (a '
                              "linear model whose spread changes or whose neighbouring rows are alike).")
    grouped = dict((n, v) for n, v, _ in others).get("grouped_by=")
    if grouped is not None and spread is not None:
        raise SimplydataError("spread_changes_with= cannot be used with grouped_by= yet (that would be a mixed model "
                              "whose spread changes, R nlme::lme(weights =)). Leave out grouped_by=, or leave out "
                              "spread_changes_with= for the mixed model; neighbours_alike_in_order_of= works with "
                              "grouped_by=.")
    if grouped is not None:  # book gaps, batch B (F12): AR(1) inside a mixed model, R nlme::lme()
        return _explain_lme(words, column, using, order, grouped, others)
    given = [name for name, value, default in others if name not in ("outcome=", "grouped_by=")
             and not (value is default or value == default)]
    if given:
        raise SimplydataError(
            f"{_list_words(given)} cannot be used with spread_changes_with= or neighbours_alike_in_order_of= yet: "
            "R nlme::gls() fits these as one linear model of numbers by REML, without row weights, resistant fitting, "
            "crossed or nested groups, zero parts, percentile lines, change points, splines or other intervals. "
            f"Leave out {_list_words(given)}, or leave out the gls options.")
    terms, pieces, variables, raw, missing, kinds = words._model_parts("explain", column, using, "numbers", None,
                                                                       "leave out")
    names = [column] + variables
    spread_values = order_values = None
    spread_kind = order_kind = None
    for option, value in (("spread_changes_with=", spread), ("neighbours_alike_in_order_of=", order)):
        if value is None:
            continue
        if not isinstance(value, str):
            raise SimplydataError(f'{option} is one column name, for example {option}"site".')
        words._need_columns(value)
        if value == column:
            raise SimplydataError(f'"{value}" cannot be explained and also be {option}')
    if spread is not None:
        frame = words._frame
        if frame.schema[spread].is_numeric():
            spread_values = frame[spread].cast(nw.Float64).to_numpy().astype(float)
            spread_kind = "number"
            missing_spread = np.isnan(spread_values)
        else:
            spread_values = np.array(frame[spread].to_list(), dtype=object)
            spread_kind = "group"
            missing_spread = np.array([v is None or (isinstance(v, float) and math.isnan(v)) for v in spread_values])
        missing[f"spread:{spread}"] = missing_spread
        names.append(f"spread:{spread}")
    if order is not None:
        order_values, missing_order, unit = _order_values(words, order)
        missing[f"order:{order}"] = missing_order
        names.append(f"order:{order}")
    keep = ~np.any([missing[nm] for nm in names], axis=0)
    _skipped_note(int((~keep).sum()), [column] + variables + [v for v in (spread, order) if v is not None])
    model = words._fit_model("explain", column, "numbers", None, terms, variables, raw, kinds, keep)
    s = o = None
    if spread is not None:
        s = spread_values[keep]
        if spread_kind == "number" and np.any(s == 0):
            raise SimplydataError(f'spread_changes_with="{spread}" holds 0 in {int((s == 0).sum())} rows; a spread that '
                                  "grows as a power of a column needs values that are not 0 (R nlme::varPower()).")
        if spread_kind == "group":
            s = np.array(_labels_apart(spread, s), dtype=object)
            counts = {g: int(np.sum(s == g)) for g in set(s.tolist())}
            if len(counts) < 2:
                raise SimplydataError(f'spread_changes_with="{spread}" needs at least 2 groups.')
            if min(counts.values()) < 2:
                raise SimplydataError(f'Each group of "{spread}" needs at least 2 rows to have a spread of its own.')
    if order is not None:
        o = order_values[keep]
        if len(set(o.tolist())) < len(o):
            raise SimplydataError(f'neighbours_alike_in_order_of="{order}" has repeated values, so the rows have no '
                                  "single order (each row needs its own time). Use a column with one value per row.")
        steps = np.diff(np.sort(o))
        even = bool(len(steps) and np.allclose(steps, steps[0], rtol=1e-9, atol=0))
        if even:
            o = np.round((o - o.min()) / steps[0]) + 1
            order_kind = "even"
        else:
            order_kind = "uneven"
    out = gls(model, s, spread_kind, o, order_kind)
    coef = dict(beta=out["beta"], se=out["se"], stat=out["t"], p=out["p"], low=out["low"], high=out["high"],
                name="t", df=np.full(len(out["beta"]), float(out["df"][0])))
    parts = []
    if spread is not None:
        parts.append(f'the spread changing with "{spread}"')
    if order is not None:
        parts.append(f'neighbouring rows in "{order}" order alike')
    words._print_terms(model, coef, f"{model['n']} rows, with {' and '.join(parts)}")
    more = []
    if spread is not None and spread_kind == "group":
        names_v = [str(n) for n in out["spread_names"]]
        ratios = dict(zip(names_v, out["spread"].astype(float)))
        reference = next((n for n, r in ratios.items() if abs(r - 1) < 1e-12), names_v[0])
        ci = {str(n): (float(lo), float(hi)) for n, lo, hi in
              zip(out["spread_ci_names"], out["spread_low"], out["spread_high"])} if len(out["spread_ci_names"]) else {}
        pieces_text = []
        for name in sorted(ratios, key=lambda n: (n != reference, n)):
            if name == reference:
                continue
            lo, hi = ci.get(name, (math.nan, math.nan))
            pieces_text.append(f"{name} {_num(ratios[name])} times (95 % CI {_num(lo)} to {_num(hi)})")
            more.append({"term": f'spread of "{name}" against "{reference}"', "estimate": ratios[name],
                         "95 % CI low": lo, "95 % CI high": hi})
        print(f'Spread (standard deviation) of each "{spread}" group against "{reference}": '
              + "; ".join(pieces_text) + ".")
    elif spread is not None:
        power = float(out["spread"][0])
        lo, hi = (float(out["spread_low"][0]), float(out["spread_high"][0])) if len(out["spread_low"]) else (
            math.nan, math.nan)
        print(f'Spread: the standard deviation grows as "{spread}" to the power {_num(power)} (95 % CI {_num(lo)} to '
              f"{_num(hi)}); 0 would mean the same spread everywhere.")
        more.append({"term": f'spread grows as "{spread}" to the power', "estimate": power, "95 % CI low": lo,
                     "95 % CI high": hi})
    if order is not None:
        phi = float(out["phi"][0])
        lo, hi = float(out["phi_low"][0]), float(out["phi_high"][0])
        if order_kind == "even":
            print(f'Neighbours: rows next to each other in "{order}" order have a correlation of {_num(phi)} (95 % CI '
                  f"{_num(lo)} to {_num(hi)}); rows further apart are less alike (AR(1): the correlation to the "
                  "power of the number of steps).")
        else:
            unit = "day" if (order is not None and words._frame.schema[order].is_temporal()) else f'unit of "{order}"'
            print(f'Neighbours: rows 1 {unit} apart in "{order}" have a correlation of {_num(phi)} (95 % CI {_num(lo)} '
                  f"to {_num(hi)}); further apart it falls as that number to the power of the distance (continuous-"
                  "time AR(1), for rows that are not evenly spaced).")
        more.append({"term": f'correlation of neighbours in "{order}" order', "estimate": phi, "95 % CI low": lo,
                     "95 % CI high": hi})
        if phi > 0.99:
            print("Note: the correlation of neighbours is about 1, so the values wander rather than vary around the "
                  "line (a trend or a random walk). Explaining the trend itself (a column for time in using=) or the "
                  "changes from row to row may fit better.")
    aic, aic0 = float(out["aic"][0]), float(out["aic0"][0])
    lr, lr_df, lr_p = float(out["lr"][0]), float(out["lr_df"][0]), float(out["lr_p"][0])
    null = " and ".join((["the spread were truly the same everywhere"] if spread is not None else [])
                        + (["neighbouring rows were truly not alike"] if order is not None else []))
    print(f"Against the same model without {'these parts' if len(parts) > 1 else 'this part'}: AIC {_num(aic)} against "
          f"{_num(aic0)} (lower is better; a difference under 2 means little). Likelihood-ratio test (chi-square = "
          f"{_num(lr)}, df = {_whole(lr_df)}): {_p_clause(lr_p, null)}.")
    if lr_p >= 0.05:
        shown = " and ".join((["the spread is the same everywhere"] if spread is not None else [])
                             + (["neighbouring rows are not alike"] if order is not None else []))
        print(f"A large p-value here does not show that {shown}, only that the data cannot tell.")
    rhs = " + ".join(pieces)
    struct = []
    if spread is not None:
        struct.append(f"weights = varIdent(form = ~ 1 | {_r_name(spread)})" if spread_kind == "group" else
                      f"weights = varPower(form = ~ {_r_name(spread)})")
    if order is not None:
        struct.append(f"correlation = corAR1(form = ~ {_r_name(order)})" if order_kind == "even" else
                      f"correlation = corCAR1(form = ~ {_r_name(order)})")
    print(f"Method: generalised least squares, as R nlme::gls({_r_name(column)} ~ {rhs}, {', '.join(struct)}, method "
          '= "REML"); t-tests and 95 % intervals as R summary() and intervals(); the comparison as R anova(m0, m) of '
          "the two REML fits (they have the same effects, so their REML fits can be compared).")
    if order is not None and order_kind == "even":
        print(f'"{order}" is evenly spaced, so each step is one step of the AR(1) (corAR1); with uneven gaps simplydata '
              "would use corCAR1, which allows for the size of each gap.")
    more.append({"term": "AIC (REML) of this model", "estimate": aic})
    more.append({"term": "AIC (REML) without these parts", "estimate": aic0})
    more.append({"term": "test: with these parts against without", "statistic name": "chi-square", "statistic": lr,
                 "degrees of freedom": lr_df, "p-value": lr_p})
    words._closing(coef["p"][1:])
    for m in more:  # text columns get an empty cell, not NaN (a Polars column holds one kind of value)
        m.setdefault("statistic name", None)
    return words._term_table(model, coef, [], more_rows=more)


def _order_steps(o, groups):
    """("even", whole steps from 1) when every gap between neighbours inside a group is the same, else ("uneven", o).
    The steps count from each group's own first value: corAR1 uses only the differences inside a group, and a group
    that starts part of a step later would otherwise get repeated positions."""
    names = list(dict.fromkeys(groups.tolist()))
    steps = np.concatenate([np.diff(np.sort(o[groups == g])) for g in names])
    if len(steps) and np.allclose(steps, steps[0], rtol=1e-9, atol=0) and steps[0] > 0:
        position = np.empty(len(o), dtype=float)
        for g in names:
            inside = groups == g
            position[inside] = np.round((o[inside] - o[inside].min()) / steps[0]) + 1
        return "even", position
    return "uneven", o


def _explain_lme(words, column, using, order, grouped, others):
    """explain(..., grouped_by=, neighbours_alike_in_order_of=): R nlme::lme() with corAR1 / corCAR1 (form = ~ order |
    group); own_slope_for= is the random slope (book gaps, batch B, F12)."""
    from .checking_r import lme_ar1

    step = "explain(grouped_by=, neighbours_alike_in_order_of=)"
    given_options = dict((n, v) for n, v, _ in others)
    slopes = given_options.get("own_slope_for=")
    slopes = [] if slopes is None else [slopes] if isinstance(slopes, str) else list(slopes)
    if not isinstance(grouped, str):
        raise SimplydataError("neighbours_alike_in_order_of= with grouped_by= takes one column of groups, such as "
                              'grouped_by="flask"; groups inside groups are not offered with it yet.')
    given = [name for name, value, default in others if name not in ("outcome=", "grouped_by=", "own_slope_for=")
             and not (value is default or value == default)]
    if given:
        raise SimplydataError(
            f"{_list_words(given)} cannot be used with neighbours_alike_in_order_of= and grouped_by= yet: R "
            "nlme::lme() fits them as one mixed model of numbers by REML, with t-tests of each effect. "
            f"Leave out {_list_words(given)}.")
    if not isinstance(order, str):
        raise SimplydataError('neighbours_alike_in_order_of= is one column name, for example '
                              'neighbours_alike_in_order_of="hour".')
    words._need_columns(order, grouped)
    for name in (order, grouped):
        if name == column:
            raise SimplydataError(f'"{name}" cannot be explained and also be grouped_by= or '
                                  "neighbours_alike_in_order_of=.")
    terms, pieces, variables, raw, missing, kinds = words._model_parts("explain", column, using, "numbers", None,
                                                                       "leave out")
    for slope in slopes:
        if slope not in variables or kinds.get(slope) != "number":
            raise SimplydataError(f'own_slope_for="{slope}" needs a column of numbers that is also in using=, so '
                                  "each group can have its own slope for it.")
    order_values, missing_order, _ = _order_values(words, order)
    group_values = np.array([_label(v) if v is not None else None for v in words._frame[grouped].to_list()],
                            dtype=object)
    missing_group = np.array([v is None or (isinstance(v, float) and math.isnan(v)) for v in
                              words._frame[grouped].to_list()])
    keep = ~np.any([missing[nm] for nm in [column] + variables] + [missing_order, missing_group], axis=0)
    _skipped_note(int((~keep).sum()), [column] + variables + [order, grouped])
    model = words._fit_model("explain", column, "numbers", None, terms, variables, raw, kinds, keep)
    o, g = order_values[keep], group_values[keep]
    for name in dict.fromkeys(g.tolist()):
        inside = o[g == name]
        if len(set(inside.tolist())) < len(inside):
            raise SimplydataError(f'neighbours_alike_in_order_of="{order}" has repeated values inside the "{grouped}" '
                                  f'group "{name}", so its rows have no single order (each row needs its own time '
                                  "within its group).")
    groups_found = len(set(g.tolist()))
    if groups_found < 2:
        raise SimplydataError(f'grouped_by="{grouped}" needs at least 2 groups.')
    order_kind, o = _order_steps(o, g)
    safe = {v: f"v{i}" for i, v in enumerate(model["variables"])}
    out = lme_ar1(model, g, o, order_kind, [safe[s] for s in slopes])
    coef = dict(beta=out["beta"], se=out["se"], stat=out["t"], p=out["p"], low=out["low"], high=out["high"],
                name="t", df=np.asarray(out["df"], dtype=float))
    words._print_terms(model, coef, f'{int(out["n"][0])} rows in {int(out["groups"][0])} "{grouped}" groups, with '
                                    f'neighbouring rows in "{order}" order alike inside each group')
    sd_names = [str(n) for n in out["sd_names"]]
    sds = np.asarray(out["sd"], dtype=float)
    parts_sd = []
    for name, value in zip(sd_names, sds):
        if math.isnan(value):
            continue
        what = ("the starting level of each group" if name == "(Intercept)" else "what is left over (residual)"
                if name == "Residual" else f'each group\'s own slope for "{slopes[[safe[s] for s in slopes].index(name)]}"'
                if name in [safe[s] for s in slopes] else name)
        parts_sd.append(f"{what} {_num(value)}")
    print(f'Spread (standard deviation) between and within the "{grouped}" groups: {"; ".join(parts_sd)}.')
    residual = next((v for n, v in zip(sd_names, sds) if n == "Residual"), math.nan)
    if any(v < 1e-4 * residual for n, v in zip(sd_names, sds) if n != "Residual" and not math.isnan(v)):
        print(f'Note: a spread between the "{grouped}" groups is about 0, so the data cannot tell the groups apart once '
              "neighbouring rows are alike; the model then gives about the same effects as without grouped_by=.")
    phi, lo, hi = float(out["phi"][0]), float(out["phi_low"][0]), float(out["phi_high"][0])
    interval = (f"95 % CI {_num(lo)} to {_num(hi)}" if not (math.isnan(lo) or math.isnan(hi)) else
                "R intervals() could not give one: its approximate covariance matrix is not usable, often when a "
                "spread of the groups is about 0 or the correlation is near 1 or -1")
    if order_kind == "even":
        print(f'Neighbours: rows next to each other in "{order}" order inside a group have a correlation of '
              f"{_num(phi)} ({interval}); rows further apart are less alike (AR(1): the correlation to the power of "
              "the number of steps).")
    else:
        unit = "day" if words._frame.schema[order].is_temporal() else f'unit of "{order}"'
        print(f'Neighbours: rows 1 {unit} apart in "{order}" inside a group have a correlation of {_num(phi)} '
              f"({interval}); further apart it falls as that number to the power of the distance (continuous-time "
              "AR(1), for rows that are not evenly spaced).")
    aic, aic0 = float(out["aic"][0]), float(out["aic0"][0])
    lr, lr_df, lr_p = float(out["lr"][0]), float(out["lr_df"][0]), float(out["lr_p"][0])
    print(f"Against the same mixed model without this part: AIC {_num(aic)} against {_num(aic0)} (lower is better; a "
          f"difference under 2 means little). Likelihood-ratio test (chi-square = {_num(lr)}, df = {_whole(lr_df)}): "
          f"{_p_clause(lr_p, 'neighbouring rows were truly not alike')}.")
    if lr_p >= 0.05:
        print("A large p-value here does not show that neighbouring rows are not alike, only that the data cannot "
              "tell.")
    random = (" + ".join(_r_name(s) for s in slopes) if slopes else "1") + f" | {_r_name(grouped)}"
    structure = ("corAR1" if order_kind == "even" else "corCAR1") + f"(form = ~ {_r_name(order)} | {_r_name(grouped)})"
    print(f"Method: linear mixed model, as R nlme::lme({_r_name(column)} ~ {' + '.join(pieces)}, random = ~ {random}, "
          f'correlation = {structure}, method = "REML"); t-tests and 95 % intervals as R summary() and intervals(); '
          "the comparison as R anova(m0, m) of the two REML fits (they have the same effects).")
    if order_kind == "even":
        print(f'"{order}" is evenly spaced inside the groups, so each step is one step of the AR(1) (corAR1); with '
              "uneven gaps simplydata would use corCAR1, which allows for the size of each gap.")
    else:
        print(f'The gaps between neighbouring rows in "{order}" are not all the same inside the groups (one missing '
              "visit in one group is enough), so simplydata uses corCAR1, which allows for the size of each gap, for "
              "every group.")
    more = [{"term": f'correlation of neighbours in "{order}" order', "estimate": phi, "95 % CI low": lo,
             "95 % CI high": hi},
            {"term": "AIC (REML) of this model", "estimate": aic},
            {"term": "AIC (REML) without this part", "estimate": aic0},
            {"term": "test: with this part against without", "statistic name": "chi-square", "statistic": lr,
             "degrees of freedom": lr_df, "p-value": lr_p}]
    words._closing(coef["p"][1:])
    for m in more:
        m.setdefault("statistic name", None)
    return words._term_table(model, coef, [], more_rows=more)


# ---------------------------------------------------------------- compare_models: many models, left-out rows
def _model_lists(step, using, against, example):
    """using= as a list of models (each a list of columns), with against= added as one more."""
    if isinstance(using, (list, tuple)) and using and all(isinstance(u, (list, tuple)) for u in using):
        models = [list(u) for u in using]
    elif isinstance(using, (list, tuple, str)) and using:
        models = [[using] if isinstance(using, str) else list(using)]
    else:
        raise SimplydataError(f"{step}() needs using= with the columns of each model.\nFor example, {example}")
    if against is not None:
        models.append([against] if isinstance(against, str) else list(against))
    for m in models:
        if not m or not all(isinstance(c, str) for c in m):
            raise SimplydataError(f"Each model in using= is a list of column names.\nFor example, {example}")
    return models


def _fit_on_same_rows(words, step, column, models, outcome, grouped_by, in_order, inner=None):
    """Fit every model on the rows with a value in every column of all of them (as compare_models does)."""
    from .model_tools import MORE_OUTCOMES

    parts = [words._model_parts(step, column, m, outcome, grouped_by, "leave out") for m in models]
    seen = set()
    for p in parts:
        key = frozenset(frozenset(t) for t in p[0])
        if key in seen:
            raise SimplydataError("Two of the models in using= are the same; give each model other columns.")
        seen.add(key)
    names = list(dict.fromkeys([column] + [v for p in parts for v in p[2]] + ([grouped_by] if grouped_by else [])))
    missing, kinds, raw = {}, {}, {}
    for p in parts:
        missing.update(p[4])
        kinds.update(p[5])
        raw.update(p[3])
    if inner is not None:
        words._model_parts(step, column, models[0], outcome, inner, "leave out")
        raw[inner], missing[inner], kinds[inner] = words._inner_column(inner)
        names.append(inner)
    keep = ~np.any([missing[nm] for nm in names], axis=0)
    _skipped_note(int((~keep).sum()), names)
    if outcome not in MORE_OUTCOMES and in_order is not None:
        raise SimplydataError('in_order= gives the order of the groups for outcome="ordered groups".')
    fitted = []
    for terms, pieces, variables, *_ in parts:
        fit_more = None
        if outcome in MORE_OUTCOMES:
            from . import models_more

            model = words._more_model(step, column, outcome, terms, variables, raw, kinds, keep, in_order)
            fit_more = {"ordered": models_more.fit_ordered, "multinom": models_more.fit_groups,
                        "shares": models_more.fit_shares, "zeros": models_more.fit_zeros}[model["kind"]](
                model["X"], model["y"])
        else:
            model = words._fit_model(step, column, outcome, grouped_by, terms, variables, raw, kinds, keep,
                                     grouping={"inner": inner} if inner is not None else None)
        fitted.append((model, pieces, fit_more))
    return fitted


def _model_call(model, pieces, grouped_by):
    from .model_tools import model_call

    return model_call(model, pieces, grouped_by)


def compare_many(words, column, using, against, outcome, grouped_by, in_order, left_out, with_seed):
    """compare_models with a list of models (AICc table) or check_on_left_out_rows=True (R boot::cv.glm)."""
    import statsmodels.tools.eval_measures as measures

    step = "compare_models"
    example = ('with sdata.get_example("school"): table.compare_models("marks", using=[["hours"], ["hours", '
               '"breakfast"]])')
    if not isinstance(left_out, bool):
        raise SimplydataError("check_on_left_out_rows= is True or False.")
    models = _model_lists(step, using, against, example)
    grouped_by, inner = words._groups_inside(step, grouped_by)
    if left_out:
        return _left_out_check(words, column, models, outcome, grouped_by, with_seed)
    if len(models) < 2:
        raise SimplydataError(f"{step}() needs at least two models to compare: using=[[...], [...]].\n"
                              f"For example, {example}")
    if outcome == "counts (overdispersed)":
        raise SimplydataError('Quasi-Poisson (outcome="counts (overdispersed)") has no likelihood, so there is no AIC '
                              'to compare (as R). Compare two models with against= (an F test), or use outcome='
                              '"counts that vary a lot".')
    fitted = _fit_on_same_rows(words, step, column, models, outcome, grouped_by, in_order, inner)
    n = fitted[0][0]["n"]
    found = []
    for model, pieces, fit_more in fitted:
        llf, k = words._likelihood(model, fit_more)
        formula = f"{_r_name(column)} ~ " + " + ".join(pieces)
        found.append(dict(formula=formula, llf=llf, k=k, aic=float(measures.aic(llf, n, k)),
                          aicc=float(measures.aicc(llf, n, k)) if n - k - 1 > 0 else math.inf))
    if all(not math.isfinite(f["aicc"]) for f in found):
        raise SimplydataError(f"With {n} rows every model estimates too many values for AICc (it needs more rows than "
                              "values estimated plus 1). Use fewer columns, or more rows.")
    biggest = max(f["k"] for f in found)
    use_aicc = n / biggest < AICC_LIMIT
    key = "aicc" if use_aicc else "aic"
    best = min(f[key] for f in found)
    for f in found:  # [D] differences and Akaike weights from the AIC(c) values (Burnham & Anderson 2002)
        f["delta"] = f[key] - best
    total = sum(math.exp(-f["delta"] / 2) for f in found)
    for f in found:
        f["weight"] = math.exp(-f["delta"] / 2) / total
    found.sort(key=lambda f: f[key])
    where = f' in "{grouped_by}" groups' if grouped_by is not None else ""
    name = "AICc" if use_aicc else "AIC"
    why = (f"AIC corrected for few rows: {n} rows for up to {biggest} values estimated, fewer than {AICC_LIMIT} per "
           "value (Burnham & Anderson 2002)" if use_aicc else
           f"{n} rows for up to {biggest} values estimated, at least {AICC_LIMIT} per value, so AIC needs no small-"
           "sample correction (Burnham & Anderson 2002)")
    print(f'Comparing {len(found)} models of "{column}" on the same {n} rows{where}, by {name} ({why}):')
    for i, f in enumerate(found, start=1):
        print(f"  {i}. {f['formula']}: {name} {_num(f[key])}, difference {_num(f['delta'])}, weight {f['weight']:.2f} "
              f"({f['k']} values estimated)")
    print(f"A difference under 2 means the models fit about equally well. The weight (Akaike weight) is how strongly "
          "the data favour each model among these; it is not the chance that a model is true.")
    if grouped_by is not None:
        print("The mixed models are fitted by maximum likelihood for this, as R anova() refits them.")
    print(f"Method: each model fitted on the same rows as {_model_call(fitted[0][0], fitted[0][1], grouped_by)} "
          "and the others; AIC as R AIC() (every value estimated counts, the spread of a least-squares model too), "
          "AICc = AIC + 2k(k + 1) / (n - k - 1) (statsmodels eval_measures.aicc), Akaike weights exp(-difference / 2) "
          "scaled to add up to 1, as R AICcmodavg::aictab(" + ("" if use_aicc else "..., second.ord = FALSE") + ").")
    if len(found) == 2:
        print(f'For a test of two models where one holds every column of the other: table.compare_models("{column}", '
              "using=[...], against=[...]).")
    rows = [{"term": f["formula"], "AIC": f["aic"], "AICc": f["aicc"], f"difference in {name}": f["delta"],
             "Akaike weight": f["weight"], "values estimated": float(f["k"]), "log-likelihood": f["llf"]}
            for f in found]
    return _new_rows_table(words, rows)


def _cv_glm_parts(n, asked=LEFT_OUT_PARTS):
    """The number of parts R boot::cv.glm(K = asked) really uses for n rows: when n rows cannot be split into asked
    parts of about equal size, it takes the nearest of round(n / 1), round(n / 2), ... round(n / (n %/% 2)), the
    first of two that are as near (cv.glm's own rule; 32 rows and K = 10 give 11). Fix batch "silent wrong answers
    2": the sentence says the number R used, not the one asked for."""
    sizes = list(dict.fromkeys(round(n / j) for j in range(1, n // 2 + 1)))  # Python's round, as R's, takes a
    # half to the even number
    if asked in sizes:
        return asked
    nearest = min(abs(s - asked) for s in sizes)
    return next(s for s in sizes if abs(s - asked) == nearest)


def _left_out_check(words, column, models, outcome, grouped_by, with_seed):
    from .checking_r import left_out_rows

    step = "compare_models"
    if outcome not in CV_OUTCOMES:
        raise SimplydataError(f'check_on_left_out_rows=True works with outcome="numbers", "yes or no" or "counts", not '
                              f'"{outcome}".')
    if grouped_by is not None:
        raise SimplydataError("check_on_left_out_rows=True cannot be used with grouped_by= yet: the rows of a group "
                              "would have to be left out together. Leave out grouped_by=.")
    if isinstance(with_seed, bool) or not isinstance(with_seed, int):
        raise SimplydataError("with_seed= is a whole number that fixes the random split, for example with_seed=1.")
    fitted = _fit_on_same_rows(words, step, column, models, outcome, None, None)
    n = fitted[0][0]["n"]
    if n < LEAST_ROWS:
        raise SimplydataError(f"check_on_left_out_rows=True needs at least {LEAST_ROWS} rows (here {n}): each of the "
                              f"{LEFT_OUT_PARTS} parts must hold enough rows to predict.")
    if any(m[0].get("out_of") or m[0].get("time") for m in fitted):
        raise SimplydataError("check_on_left_out_rows=True cannot be used with time= or out_of= yet.")
    parts = _cv_glm_parts(n)
    out = left_out_rows([m[0] for m in fitted], with_seed, parts)
    error = {"numbers": "mean squared error", "yes or no": "Brier score", "counts": "mean squared error"}[outcome]
    what = {"numbers": "the average squared distance between the value and the prediction",
            "yes or no": "the average squared distance between the predicted chance and what happened (0 or 1)",
            "counts": "the average squared distance between the count and the prediction"}[outcome]
    how_many = f"{len(fitted)} models" if len(fitted) > 1 else "the model"
    print(f'Checking {how_many} of "{column}" on rows {"they" if len(fitted) > 1 else "it"} did not see ({n} rows): the '
          f"rows were split into {parts} parts at random (with_seed={with_seed}); each part was left out once "
          f"and predicted by a model fitted to the other {parts - 1}.")
    rows = []
    for i, (model, pieces, _) in enumerate(fitted):
        formula = f"{_r_name(column)} ~ " + " + ".join(pieces)
        d1, d2, inside = float(out["delta1"][i]), float(out["delta2"][i]), float(out["inside"][i])
        print(f"  {formula}: {error} {_num(d1)} on the left-out rows (bias-corrected {_num(d2)}), {_num(inside)} on "
              "the rows "
              "it was fitted to")
        rows.append({"term": formula, f"{error} on left-out rows": d1, f"{error} on left-out rows (bias-corrected)": d2,
                     f"{error} on the rows fitted": inside})
    print(f"{error.capitalize()}: {what}; lower is better. A model that does much better on its own rows than on the "
          "left-out rows follows chance details of these rows (overfitting).")
    if len(fitted) > 1:
        best = min(range(len(rows)), key=lambda i: float(out["delta1"][i]))
        print(f"Lowest error on the left-out rows: {rows[best]['term']}. The split is random, so small differences can "
              "change with another with_seed=.")
    family = {"numbers": "gaussian", "yes or no": "binomial", "counts": "poisson"}[outcome]
    print(f"Method: R boot::cv.glm(d, glm(..., family = {family}), K = {parts}) after set.seed({with_seed}) "
          "for each model (the same split for every model): delta[1] is the error on the left-out rows, delta[2] that "
          f"error adjusted for fitting to {parts - 1} parts of the rows instead of all (Davison & Hinkley "
          f"1997). cv.glm's own default leaves out one row at a time; simplydata sets K = {LEFT_OUT_PARTS}"
          + (f", and {n} rows cannot be split into {LEFT_OUT_PARTS} parts of about equal size, so cv.glm uses the "
             f"nearest number of parts that can, K = {parts} (R cv.glm(K = {LEFT_OUT_PARTS}) does the same, with a "
             "warning)." if parts != LEFT_OUT_PARTS else "."))
    return _new_rows_table(words, rows)


# ---------------------------------------------------------------- check_model_of: notes and the calibration picture
def spread_tests(model, numbers):
    """Breusch-Pagan (Koenker's studentised form) and White tests of equal spread: notes under picture 3."""
    from statsmodels.stats.diagnostic import het_breuschpagan, het_white

    residual = np.asarray(model["y"], dtype=float) - np.asarray(model["fit"]["fitted"], dtype=float)
    X = np.asarray(model["X"], dtype=float)
    if X.shape[1] < 2:
        return {}
    bp, bp_p, _, _ = het_breuschpagan(residual, X, robust=True)
    bp_df = X.shape[1] - 1
    found = {"breusch_pagan": (float(bp), float(bp_df), float(bp_p))}
    print("Under picture 3, two tests of equal spread (notes only: with many rows they flag even small, harmless "
          "differences, so judge by the picture):")
    print(f"  Breusch-Pagan test (Koenker's studentised form, as R lmtest::bptest()): chi-square = {_num(bp)}, df = "
          f"{_whole(bp_df)}; {_p_clause(float(bp_p), 'the spread were truly the same everywhere')}.")
    large = bp_p >= 0.05
    try:
        import warnings

        from statsmodels.regression.linear_model import OLS

        i0, i1 = np.triu_indices(X.shape[1])
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            white, white_p, _, _ = het_white(residual, X)
            # the degrees of freedom of White's test: those of the regression het_white runs (statsmodels counts the
            # columns that are not repeats, as R lm drops aliased ones)
            white_df = float(OLS(residual ** 2, X[:, i0] * X[:, i1]).fit().df_model)
        found["white"] = (float(white), white_df, float(white_p))
        print(f"  White's test (the columns, their squares and products, as R lmtest::bptest(m, ~ the same)): "
              f"chi-square = {_num(white)}, df = {_whole(white_df)}; "
              f"{_p_clause(float(white_p), 'the spread were truly the same everywhere')}.")
        large = large or white_p >= 0.05
    except (ValueError, np.linalg.LinAlgError, AssertionError):
        print("  Note: White's test is left out: there are too few rows for the squares and products of the columns.")
    if large:
        print("  A large p-value does not show that the spread is the same everywhere, only that the test cannot tell.")
    return found


def brier_scores(y, p):
    """The Brier score of the chances p against the 0/1 outcomes y, and the Brier score of always predicting the share
    of yes, both from R DescTools::BrierScore(y, p) (book gaps, batch E3: check_model_of and compare_to_truth(show="how
    true the chances are") share this one route, so they give the same number). Gives back (brier, reference, words):
    words names the route used. Without R, the same formula, mean((p - y)^2), is worked out here [D], and words says so."""
    from .._r import RMissing, r_call

    try:
        found = r_call("list(b = DescTools::BrierScore(y, p), r = DescTools::BrierScore(y, rep(mean(y), length(y))))",
                       packages=("DescTools",), what="the Brier score (R DescTools::BrierScore())",
                       y=np.asarray(y, dtype=float), p=np.asarray(p, dtype=float))
        return (float(np.atleast_1d(found["b"])[0]), float(np.atleast_1d(found["r"])[0]),
                "Brier scores from R DescTools::BrierScore()")
    except RMissing:
        y, p = np.asarray(y, dtype=float), np.asarray(p, dtype=float)
        share = float(np.mean(y))  # [D] the share of yes, the chance of the reference
        return (float(np.mean((p - y) ** 2)), float(np.mean((share - y) ** 2)),  # [D] mean((p - y)^2)
                "Brier scores worked out here as mean((chance - outcome)^2), the formula of R DescTools::BrierScore(), "
                "because R with DescTools is not ready here")


def calibration_picture(y, p, title="Calibration"):
    """The calibration picture: the share of yes in 10 groups of rows (the tenths of the predicted chances, pandas qcut,
    as R performance::performance_hosmer() cuts them) against their average predicted chance, with the diagonal.
    Shared by check_model_of and compare_to_truth(show="how true the chances are", with_picture=True), so the two look
    alike. Gives back (chart, table of predicted, observed, rows)."""
    import pandas as pd

    from ..chart import chart as make_chart

    groups = pd.qcut(np.asarray(p, dtype=float), 10, duplicates="drop")
    frame = pd.DataFrame({"chance": np.asarray(p, dtype=float), "yes": np.asarray(y, dtype=float), "group": groups})
    # [D] each group's average predicted chance and share of yes (pandas groupby), for the picture
    table = frame.groupby("group", observed=True).agg(predicted=("chance", "mean"), observed=("yes", "mean"),
                                                      rows=("yes", "size")).reset_index(drop=True)
    picture = pd.DataFrame({"predicted chance": table["predicted"], "share of yes": table["observed"]})
    chart = (make_chart(picture).draw_dots(x="predicted chance", y="share of yes").draw_line_with_slope(1, intercept=0)
             .set_range_x(0, 1).set_range_y(0, 1).write_title_on_top(title))
    return chart, table


def calibration(model):
    """The calibration picture of a yes/no model (the share of yes against the predicted chance in 10 groups of
    rows, with the diagonal), the Hosmer-Lemeshow test (R performance) and the Brier score (R DescTools)."""
    from .._r import RMissing
    from .checking_r import hosmer

    y = np.asarray(model["y"], dtype=float)
    p = np.asarray(model["fit"]["fitted"], dtype=float)
    chart, table = calibration_picture(y, p)
    brier, reference, brier_words = brier_scores(y, p)
    share = float(np.mean(y))  # [D] the share of yes, for the sentence
    found = {"calibration_predicted": table["predicted"].to_numpy(), "calibration_observed": table["observed"].to_numpy(),
             "calibration_rows": table["rows"].to_numpy(), "brier": brier}
    bins = len(table)
    print(f"  5. calibration: the share of yes in {bins} groups of rows (from the lowest predicted chances to the "
          "highest) against their average predicted chance; dots near the diagonal mean the chances can be trusted.")
    print(f"Brier score {_num(brier)}: the average squared distance between the predicted chance and what happened (0 "
          f"is perfect; always predicting the share of yes, {_num(share)}, would give {_num(reference)}).")
    try:
        out = hosmer(model["X"], y, 10)
        stopped = out.get("stopped")
        if stopped is not None and "breaks" in str(np.atleast_1d(stopped)[0]):
            # statistics book chapter 9 (fix round): R performance_hosmer() cannot cut tied chances into 10 groups
            distinct = len(np.unique(p))  # [D] the number of different predicted chances, for the note
            print("Note: the Hosmer-Lemeshow test cannot be worked out here: too many rows share the same predicted "
                  f"chance (the model gives {distinct} different ones) to cut the rows into 10 groups (R "
                  "performance::performance_hosmer() stops with \"'breaks' are not unique\"). The pictures and the "
                  "Brier score still hold.")
            out = None
        elif stopped is not None:
            raise SimplydataError(f"R stopped with: {str(np.atleast_1d(stopped)[0]).strip()}")
    except RMissing:
        out = None
        print('Note: the Hosmer-Lemeshow test comes from R performance::performance_hosmer() (needs R: pip install '
              '"simplydata[r]"); left out here.')
    if out is not None:
        chi, df, hp = float(out["chisq"][0]), float(out["df"][0]), float(out["p"][0])
        found["hosmer"] = (chi, df, hp)
        print(f"Hosmer-Lemeshow test with 10 groups (a note: its answer depends on the number of groups and it misses "
              f"much; the picture says more): chi-square = {_num(chi)}, df = {_whole(df)}; "
              f"{_p_clause(hp, 'the predicted chances truly matched what happened')}.")
        if hp >= 0.05:
            print("A large Hosmer-Lemeshow p-value does not show that the model fits well, only that this test found "
                  "no misfit it can see.")
    print("Calibration numbers: the groups are the tenths of the predicted chances (pandas qcut, as R "
          f"performance::performance_hosmer() cuts them); {brier_words}.")
    return chart, found


BOX_TIDWELL = "Box-Tidwell test of a straight log-odds link"


def box_tidwell(model):
    """check_model_of(outcome="yes or no"): the Box-Tidwell check (book gaps, batch A, F9). Each number column of
    using= whose values are all above 0 gets the term column * log(column) added, all in one refit of the same model
    (statsmodels GLM Binomial, as R glm(y ~ x + x:log(x), family = binomial)); the Wald z of each added term asks
    whether the column is straight on the log-odds scale. Columns with 0 or below are left out, with a note.
    Gives back [(column, z, p)]; [] with a note when the refit has no reliable answer (separation, no convergence)."""
    import statsmodels.api as sm
    from statsmodels.tools.sm_exceptions import ConvergenceWarning, PerfectSeparationWarning

    single = {term[0] for term in model["terms"] if len(term) == 1}
    numbers = [name for name in model["variables"] if model["kinds"].get(name) == "number" and name in single]
    if not numbers:
        return []
    usable, skipped = [], []
    for name in numbers:
        values = np.asarray(model["data"][name], dtype=float)
        (usable if np.all(values > 0) else skipped).append(name)
    if skipped:
        listed = ", ".join(f'"{n}"' for n in skipped)
        print(f"Note: the Box-Tidwell check takes the log of each number column, so {listed} (with values of 0 or "
              "below) {} left out of it. To check {}, add a constant that makes every value positive in a new column "
              "first (table.add_column(...)).".format("is" if len(skipped) == 1 else "are",
                                                      "it" if len(skipped) == 1 else "them"))
    if not usable:
        return []
    added = [np.asarray(model["data"][n], dtype=float) * np.log(np.asarray(model["data"][n], dtype=float))
             for n in usable]
    X = np.column_stack([np.asarray(model["X"], dtype=float)] + added)
    if np.linalg.matrix_rank(X) < X.shape[1]:
        print("Note: the Box-Tidwell check cannot be worked out here: a column times its log is the same as a mix of "
              "the model's own columns (too few different values).")
        return []
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        try:
            fit = sm.GLM(np.asarray(model["y"], dtype=float), X, family=sm.families.Binomial()).fit()
        except Exception as error:  # noqa: BLE001 older statsmodels stops on perfect separation
            print(f"Note: the Box-Tidwell check cannot be worked out here: statsmodels stopped with: {error}")
            return []
    k = model["X"].shape[1]
    trouble = [str(w.message) for w in caught if issubclass(w.category, (PerfectSeparationWarning, ConvergenceWarning))]
    if trouble or not fit.converged or not np.all(np.isfinite(np.asarray(fit.bse, dtype=float)[k:])):
        why = trouble[0].strip() if trouble else "the refit did not settle on an answer"
        print("Note: the Box-Tidwell check cannot be worked out here: once each column times its log is added, the "
              f"refit of the model has no reliable answer (statsmodels: {why}). This often means the added columns "
              "tell the two outcomes apart completely (separation).")
        return []
    found = [(n, float(fit.tvalues[k + i]), float(fit.pvalues[k + i])) for i, n in enumerate(usable)]
    bent = [(n, z, p) for n, z, p in found if p < 0.05]
    terms = " + ".join(f"{n}:log({n})" for n in usable)
    print(f"Box-Tidwell check of a straight log-odds link (statsmodels GLM Binomial with column x log(column) added, "
          f"as R glm(... + {terms}, family = binomial)):")
    if bent:
        for n, z, p in bent:
            print(f'  "{n}" bends on the log-odds scale (z = {_num(z)}): '
                  f"{_p_clause(p, 'the link were truly straight')}. A curve may fit better: "
                  f'explain(..., curve_for="{n}", with_knots=3).')
    else:
        print(f"  no clear sign that any column bends on the log-odds scale (each p-value is 0.05 or above; "
              f"{len(found)} column{'s' if len(found) != 1 else ''} checked). This does not show that the links "
              f"are straight, only that the data cannot tell.")
    return found


# ---------------------------------------------------------------- find_model_averages_of(comparing=, ...)
def _comparing_choice(comparing, levels):
    """comparing= checked: (name, emmeans method or None, weights dict or None)."""
    from .._errors import other_value_note
    from .checking_r import EMMEANS_METHODS

    if isinstance(comparing, dict):
        if not comparing:
            raise SimplydataError('comparing= as a dict needs at least one comparison, such as {"A against B and C": '
                                  "[1, -0.5, -0.5]}.")
        weights = {}
        for name, w in comparing.items():
            if not isinstance(name, str) or not isinstance(w, (list, tuple)) or len(w) != len(levels) or not all(
                    isinstance(v, (int, float)) and not isinstance(v, bool) for v in w):
                raise SimplydataError(f"Each comparison in comparing= is a name and one weight for each group, in the "
                                      f"order {_list_words(_quoted(g) for g in levels)}: for example "
                                      f'{{"{levels[0]} against the rest": [1'
                                      + ", " * (len(levels) > 1) + ", ".join(
                                          _num(-1 / (len(levels) - 1)) for _ in levels[1:]) + "]}.")
            weights[name] = [float(v) for v in w]
        return "own weights", None, weights
    text = comparing.strip().lower() if isinstance(comparing, str) else comparing
    if text in COMPARING_OTHERS:
        other_value_note("comparing", comparing, COMPARING_OTHERS[text])
        text = COMPARING_OTHERS[text]
    if text not in COMPARING:
        from .._errors import choice_error

        raise choice_error("find_model_averages_of", "comparing", comparing, list(COMPARING))
    if text == "each with the average of the ones before":
        if len(levels) < 2:
            raise SimplydataError("comparing= needs at least 2 groups.")
        weights = {}
        for k in range(1, len(levels)):
            before = levels[:k]
            name = (f"{levels[k]} against {before[0]}" if k == 1 else
                    f"{levels[k]} against the average of {_list_words(before)}")
            weights[name] = [-1 / k] * k + [1.0] + [0.0] * (len(levels) - k - 1)
        return text, None, weights
    if text == "trend" and len(levels) < 3:
        raise SimplydataError('comparing="trend" needs at least 3 groups in order (a straight trend and a curve).')
    return text, EMMEANS_METHODS[text], None


def averages_compared(words, column, for_each, using, outcome, grouped_by, in_order, comparing, within, over_range,
                      with_picture=False):
    """find_model_averages_of with comparing=, within_each_group_in= or over_range_of=: R emmeans."""
    from .checking_r import model_contrasts
    from .model_tools import AVERAGE_OUTCOMES, AVERAGE_WORDS, RATIO_PAIRS, model_call
    from .models_more import print_endless

    step = "find_model_averages_of"
    example = ('with sdata.get_example("school"): table.find_model_averages_of("marks", for_each_group_in="school", '
               'using=["hours", "breakfast"], comparing="each with the first")')
    grouped_by, inner = words._groups_inside(step, grouped_by)
    words._need_name(step, "the column to explain", column, example)
    if outcome not in AVERAGE_OUTCOMES:
        words._check_choice(step, "outcome", outcome, AVERAGE_OUTCOMES)
    if outcome in ("ordered groups", "groups"):
        raise SimplydataError(f'comparing=, within_each_group_in= and over_range_of= cannot be used with outcome='
                              f'"{outcome}" yet.')
    if over_range is not None and (within is not None or comparing != "each pair"):
        raise SimplydataError("over_range_of= gives the model's averages along a number column; leave out comparing= "
                              "and within_each_group_in= with it.")
    if over_range is None:
        words._need_name(step, "for_each_group_in=", for_each, example)
    if within is not None:
        words._need_name(step, "within_each_group_in=", within, example)
        if within == for_each:
            raise SimplydataError('within_each_group_in= is another group column than for_each_group_in=: '
                                  'for_each_group_in= names the groups that are compared, within_each_group_in= the groups '
                                  'inside which they are compared, for example for_each_group_in="diet", '
                                  'within_each_group_in="sex".')
    for name in (for_each, within, over_range):
        if name is not None:
            words._need_columns(name)
    words._need_columns(column)
    if using is None:
        using = [v for v in (for_each, within, over_range) if v is not None]
    using = [using] if isinstance(using, str) else list(using) if isinstance(using, (list, tuple)) else using
    if not isinstance(using, list):
        raise SimplydataError(f"{step}() needs using= as a list of column names.\nFor example, {example}")

    def mentioned(name):
        return any(name in [p.strip().strip("`") for p in item.replace("*", ":").split(":")]
                   for item in using if isinstance(item, str))

    added = [v for v in (for_each, within, over_range) if v is not None and not mentioned(v)]
    using = using + added
    model, pieces = words._one_model(step, column, using, outcome, grouped_by, None, inner=inner)
    held_out = {for_each, within, over_range}
    held = [v for v in model["variables"] if v not in held_out and model["kinds"][v] == "number"]
    others = [v for v in model["variables"] if v not in held_out and model["kinds"][v] == "group"]
    how = []
    if held:
        how.append(_list_words(f'"{v}" held at its average ({_num(float(np.mean(model["data"][v])))})' for v in held))
    if others:
        how.append(f"the groups of {_list_words(_quoted(v) for v in others)} counted equally")
    how_text = f", with {' and '.join(how)}" if how else ""
    call = model_call(model, pieces, grouped_by)
    what = AVERAGE_WORDS[outcome]
    for name in added:
        print(f'Note: "{name}" was not in using=, so it was added to the model.')
    if over_range is not None:
        return _averages_over_range(words, model, column, for_each, over_range, how_text, call, what, with_picture)
    for name, role in ((for_each, "for_each_group_in="), (within, "within_each_group_in=")):
        if name is not None and model["kinds"][name] != "group":
            raise SimplydataError(f'{role}"{name}" holds numbers; it needs a group (text) column. For a number column, '
                                  'over_range_of= gives the model averages along it.')
    levels = [str(v) for v in model["levels"][for_each]]
    if in_order is not None:
        given = [str(v) for v in in_order] if isinstance(in_order, (list, tuple)) else None
        if given is None or sorted(given) != sorted(levels):
            raise SimplydataError(f'in_order= gives the groups of "{for_each}" in the order to compare them, each once: '
                                  f"in_order={[*levels]}. (For outcome=\"ordered groups\" it gives the order of the "
                                  "outcome's groups instead.)")
        levels = given
    name, method, weights = _comparing_choice(comparing, levels)
    out = model_contrasts(model, for_each, levels, method, weights, by=within)
    ratio = bool(np.atleast_1d(out["ratio"])[0])
    pair_what = RATIO_PAIRS.get(outcome, "ratio") if ratio else "difference"
    if name in ("trend", "own weights"):  # weighted sums of averages, not differences of two groups
        pair_what = "contrast (ratio scale)" if ratio else "contrast"
    adjust_raw = str(np.atleast_1d(out["adjust"])[0])
    adjust_key = adjust_raw.split()[0].lower() if adjust_raw.strip() else "none"
    adjust = ADJUST_WORDS.get(adjust_key, adjust_raw)
    contrasts = [str(c) for c in out["contrast"]]
    n_contrasts = len(contrasts) // (len(set(out["contrast_by"])) if within is not None else 1)
    rows = []
    print(f'Model {_plural(what)} of "{column}" for each "{for_each}" ({model["n"]} rows){how_text}'
          + (f', within each "{within}"' if within is not None else "") + ":")
    if within is not None:
        _print_within(words, model, out, for_each, within, rows)
    else:
        for i, level in enumerate(out["level"]):
            print(f"  {level}: {what} {_num(out['average'][i])} (95 % CI {_num(out['low'][i])} to {_num(out['high'][i])})")
    heading = {"each pair": "Each pair of groups", "each with the first": f'Each group against the first, "{levels[0]}"',
               "each with the next": "Each group against the next one",
               "each with the average of the ones before": "Each group against the average of the groups before it "
                                                           "(Helmert contrasts)",
               "each with the average": "Each group against the average of all the groups",
               "trend": "The trend across the groups in order",
               "own weights": "Your comparisons"}[name]
    if n_contrasts == 1:  # as the default route: one comparison has nothing to adjust for
        adjust = "one pair, so nothing to adjust for" if name == "each pair" else "one comparison, so nothing to adjust for"
    print(f"{heading} ({pair_what}, {adjust}" + (f" for {n_contrasts} comparisons" if n_contrasts > 1 and
                                                 adjust_key != "none" else "") + "):")
    by_list = [str(b) for b in out["contrast_by"]] if within is not None else [None] * len(contrasts)
    for i, label in enumerate(contrasts):
        shown = _contrast_label(label, name)
        where = f"{by_list[i]}: " if within is not None else ""
        p = float(out["p"][i])
        if adjust_key != "none" and n_contrasts > 1:
            words_p = f"{ADJUST_WORDS.get(adjust_key, adjust_key).split(chr(39))[0].strip()}-adjusted {_p_shown(p)}" \
                if adjust_key in ("tukey", "sidak", "bonferroni", "holm") else f"adjusted {_p_shown(p)} ({adjust_key})"
        else:
            words_p = _p_clause(p, TREND_NULLS.get(shown, f"there were truly no wavier part ({shown})") if name == "trend"
                                else "the groups truly did not differ")
        print(f"  {where}{shown}: {pair_what} {_num(out['difference'][i])} (95 % CI {_num(out['plow'][i])} to "
              f"{_num(out['phigh'][i])}); {words_p}.")
        row = {"term": shown + (f" (within {by_list[i]})" if within is not None else ""), pair_what:
               float(out["difference"][i]), "95 % CI low": float(out["plow"][i]), "95 % CI high": float(out["phigh"][i]),
               "standard error": float(out["pse"][i]), "degrees of freedom": float(out["pdf"][i]),
               "statistic": float(out["stat"][i]), P_COLUMNS.get(adjust_key, f"p-value ({adjust_key})"): p}
        rows.append(row)
    if ratio:
        print_endless(model, f"the {RATIO_PAIRS.get(outcome, 'ratio')}")
    spec = f"~ {_r_name(for_each)}" + (f" | {_r_name(within)}" if within is not None else "")
    scale = "" if outcome == "numbers" else ', type = "response"'
    method_words = method if method else "list(...) of the weights"
    print(f"Method: the model {call}, then R emmeans::emmeans(m, {spec}{scale}) and contrast(e, method = "
          f'{chr(34) + method_words + chr(34) if method else method_words}), with emmeans\' own adjustment for this '
          f"method ({adjust_key})" + ("; joint_tests(m) and joint_tests(m, by = " + chr(34) + within + chr(34) +
                                       ") for the F tests" if within is not None else "") + ".")
    if name == "each with the first" and in_order is None:
        rest = [g for g in levels if g != levels[0]]
        print(f'The first group is "{levels[0]}" (in sorted order). To compare each group with another one, put it '
              f"first: in_order={[rest[0], levels[0], *rest[1:]]}.")
    if name == "trend" and in_order is None:
        print(f"The trend follows the groups in the order {_list_words(_quoted(g) for g in levels)}; give in_order=[...] "
              "when that is not their natural order.")
    if adjust_key == "mvt":
        print("The multivariate t adjustment uses random numbers in R (mvtnorm); simplydata fixes them with "
              "set.seed(1), so the p-values are the same every time.")
    if ratio:
        print(f"The comparisons are ratios: 1 means no difference ({pair_what}).")
    if adjust_key != "none" and n_contrasts > 1:
        print(f"Adjusted p-values allow for making {n_contrasts} comparisons: each says how often a difference this "
              "big or bigger would turn up among all of them if the groups truly did not differ.")
    if any(float(p) >= 0.05 for p in out["p"]):
        print("A large p-value does not show that there is no difference, only that the data cannot tell.")
    for i, level in enumerate(out["level"]):
        rows.insert(i, {"term": str(level) + (f" (within {out['level_by'][i]})" if within is not None else ""),
                        "model average": float(out["average"][i]), "95 % CI low": float(out["low"][i]),
                        "95 % CI high": float(out["high"][i]), "standard error": float(out["se"][i]),
                        "degrees of freedom": float(out["df"][i])})
    if with_picture:  # in_order= with the default comparing= (book gaps, batch E3, O18): the averages, in that order
        return averages_picture(words, rows[:len(out["level"])], for_each, column)
    return _new_rows_table(words, rows)


def _plural(what):
    """"average" -> "averages", "chance of yes" -> "chances of yes", "average count" -> "average counts"."""
    first, _, rest = what.partition(" of ")
    return f"{first}s of {rest}" if rest else f"{what}s"


def _contrast_label(label, name):
    if name == "trend":
        return TREND_WORDS.get(label, label.replace("degree ", "degree "))
    return label.replace(" - ", " minus ").replace(" / ", " against ")


def _print_within(words, model, out, for_each, within, rows):
    """The interaction test first, then the test of for_each= within each group of within= and its averages."""
    safe = out["safe"]
    back = {v: k for k, v in safe.items()}

    def name(term):
        return " : ".join(back.get(p, p) for p in str(term).split(":"))

    joint = {name(t): i for i, t in enumerate(out["joint_term"])}
    wanted = {f"{for_each} : {within}", f"{within} : {for_each}"}
    key = next((t for t in joint if t in wanted), None)
    if key is None:
        print(f'Note: the model has no interaction of "{for_each}" and "{within}", so the differences between the '
              f'"{for_each}" groups are the same in every "{within}" group. Add "{for_each} * {within}" to using= to let '
              "them differ.")
    else:
        i = joint[key]
        f, d1, d2, p = (float(out["joint_f"][i]), float(out["joint_df1"][i]), float(out["joint_df2"][i]),
                        float(out["joint_p"][i]))
        df2 = "infinite" if not math.isfinite(d2) else _whole(d2)
        print(f'Does the effect of "{for_each}" depend on "{within}"? The interaction {for_each} : {within}: F = '
              f"{_num(f)}, df = {_whole(d1)} and {df2}; "
              f"{_p_clause(p, 'the effect were truly the same in every group')}.")
        print(GELMAN_STERN)
        rows.append({"term": f"interaction {for_each} : {within}", "statistic name": "F", "statistic": f,
                     "degrees of freedom 1": d1, "degrees of freedom 2": d2, "p-value": p})
    levels_by = [str(b) for b in out["level_by"]]
    for b_index, b in enumerate(str(x) for x in out["within_by"]):
        f, d1, d2, p = (float(out["within_f"][b_index]), float(out["within_df1"][b_index]),
                        float(out["within_df2"][b_index]), float(out["within_p"][b_index]))
        df2 = "infinite" if not math.isfinite(d2) else _whole(d2)
        print(f'  within "{within}" {b}: "{for_each}" F = {_num(f)}, df = {_whole(d1)} and {df2}; '
              f"{_p_clause(p, 'the averages truly did not differ there')}.")
        shown = [f"{out['level'][i]} {_num(out['average'][i])} (95 % CI {_num(out['low'][i])} to {_num(out['high'][i])})"
                 for i in range(len(levels_by)) if levels_by[i] == b]
        print("    averages: " + ", ".join(shown))
        rows.append({"term": f"{for_each} within {within} {b}", "statistic name": "F", "statistic": f,
                     "degrees of freedom 1": d1, "degrees of freedom 2": d2, "p-value": p})


def _averages_over_range(words, model, column, for_each, over_range, how_text, call, what, with_picture=False):
    from .checking_r import model_contrasts
    from .model_tools import RATIO_PAIRS
    from .models_more import print_endless

    if model["kinds"][over_range] != "number":
        raise SimplydataError(f'over_range_of="{over_range}" holds groups; it needs a number column (the model averages '
                              "are given at evenly spaced values of it). For groups, use for_each_group_in=.")
    if for_each is not None and model["kinds"][for_each] != "group":
        raise SimplydataError(f'for_each_group_in="{for_each}" holds numbers; with over_range_of= it names a group '
                              "column, one line for each group.")
    values = np.asarray(model["data"][over_range], dtype=float)
    grid = np.linspace(float(values.min()), float(values.max()), RANGE_POINTS)
    out = model_contrasts(model, for_each, [str(v) for v in model["levels"][for_each]] if for_each else None,
                          at=(over_range, grid))
    x = np.asarray(out["x"], dtype=float)
    groups = [str(g) for g in out["group"]] if for_each is not None else [None] * len(x)
    lines = f', one line for each "{for_each}"' if for_each is not None else ""
    print(f'Model {_plural(what)} of "{column}" across "{over_range}" ({RANGE_POINTS} values from {_num(grid[0])} to '
          f'{_num(grid[-1])}; {model["n"]} rows){how_text}{lines}:')
    for g in dict.fromkeys(groups):
        idx = [i for i in range(len(x)) if groups[i] == g]
        if g is not None:
            print(f"  {g}:")
        for i in (idx[0], idx[len(idx) // 2], idx[-1]):
            print(f"{'    ' if g is not None else '  '}{over_range} {_num(x[i])}: {what} {_num(out['average'][i])} "
                  f"(95 % CI {_num(out['low'][i])} to {_num(out['high'][i])})")
    print(f"  (all {len(x)} rows are in the table that comes back)")
    if model["outcome"] in RATIO_PAIRS:
        print_endless(model, f"the {RATIO_PAIRS[model['outcome']]}")
    colour = f', colour="{for_each}"' if for_each is not None else ""
    if not with_picture:
        print(f'To draw them: chart = sdata.chart(result), then chart.draw_lines(x="{over_range}", y="model average"'
              f'{colour}) and chart.draw_band(x="{over_range}", between=["95 % CI low", "95 % CI high"]{colour}).')
    spec = f"~ {_r_name(over_range)}" + (f" | {_r_name(for_each)}" if for_each is not None else "")
    print(f"Method: the model {call}, then R emmeans::emmeans(m, {spec}, at = list({_r_name(over_range)} = "
          f"{RANGE_POINTS} evenly spaced values)" + ("" if model["outcome"] == "numbers" else ', type = "response"')
          + ").")
    rows = []
    for i in range(len(x)):
        row = {over_range: float(x[i])}
        if for_each is not None:
            row[for_each] = groups[i]
        row.update({"model average": float(out["average"][i]), "95 % CI low": float(out["low"][i]),
                    "95 % CI high": float(out["high"][i]), "standard error": float(out["se"][i]),
                    "degrees of freedom": float(out["df"][i])})
        rows.append(row)
    result = _new_rows_table(words, rows)
    if not with_picture:
        return result
    # book gaps, batch E3 (O18): the printed chain, drawn for the user, on the numbers emmeans gave
    chart = result.start_chart().draw_lines(x=over_range, y="model average", colour=for_each).draw_band(
        x=over_range, between=["95 % CI low", "95 % CI high"], colour=for_each)
    chart.write_title_on_top(f'Model {_plural(what)} of "{column}" across "{over_range}", with 95 % intervals')
    print(f'Gives back the chart (chart.draw_lines(x="{over_range}", y="model average"{colour}) and chart.draw_band(x='
          f'"{over_range}", between=["95 % CI low", "95 % CI high"]{colour}) on its {len(x)} rows of model averages); leave out '
          "with_picture= for the table.")
    return chart


def averages_picture(words, rows, for_each, column, colour=None):
    """find_model_averages_of(with_picture=True) without over_range_of= (book gaps, batch E3, O18): one dot for each
    group at its model average, with its interval as an error bar, from emmeans' numbers in rows (the group rows of
    the result). colour= the outcome-group column of ordered groups and groups. The bar sizes below and above are
    [D] display arithmetic (average - low, high - average), what draw_error_bars(column=[below, above]) takes."""
    import narwhals as nw

    taken = {for_each, colour}

    def free(name):  # the picture table's own columns never take the name of the user's group columns
        while name in taken:
            name += " (drawn)"
        taken.add(name)
        return name

    given = "model chance" if colour else "model average"
    y, below, above = free(given), free("below"), free("above")
    data = {for_each: [str(r["term"]) for r in rows], y: [float(r[given]) for r in rows],
            below: [float(r[given]) - float(r["95 % CI low"]) for r in rows],  # [D]
            above: [float(r["95 % CI high"]) - float(r[given]) for r in rows]}  # [D]
    if colour:
        data[colour] = [str(r[colour]) for r in rows]
    table = words._new_table(nw.from_dict(data, backend=words._frame.implementation))
    chart = table.start_chart().draw_dots(x=for_each, y=y, colour=colour).draw_error_bars(column=[below, above])
    chart.order_x(*dict.fromkeys(data[for_each]))  # emmeans' order (1, 2, 10 stay in that order), not sorted as text
    what = "chances" if colour else "averages"
    chart.write_title_on_top(f'Model {what} of "{column}" for each "{for_each}", with 95 % intervals')
    print(f"Gives back the chart: one dot for each group at its model {what[:-1]}, with its 95 % interval (the pairs "
          "are not drawn); leave out with_picture= for the table.")
    return chart


# ---------------------------------------------------------------- compare_averages_of(grouped_by=) and a list
def nested_averages(words, column, for_each, grouped_by):
    """compare_averages_of(..., grouped_by=): a nested ANOVA, R aov(y ~ group + Error(unit))."""
    from .checking_r import nested_anova

    step = "compare_averages_of"
    example = ('table.compare_averages_of("length", for_each_group_in="diet", grouped_by="tank") (several fish in each '
               "tank, each tank on one diet)")
    words._need_name(step, "the column", column, example)
    if not isinstance(for_each, str):
        raise SimplydataError(f"With grouped_by=, for_each_group_in= is one group column.\nFor example, {example}")
    words._need_name(step, "grouped_by=", grouped_by, example)
    words._need_columns(column, for_each, grouped_by)
    if len({column, for_each, grouped_by}) < 3:
        raise SimplydataError("The column, for_each_group_in= and grouped_by= must be different columns.")
    frame = words._frame
    if not frame.schema[column].is_numeric():
        raise SimplydataError(f'compare_averages_of() needs numbers in "{column}".')
    y = frame[column].cast(nw.Float64).to_numpy().astype(float)
    groups = frame[for_each].to_list()
    units = frame[grouped_by].to_list()
    empty = np.isnan(y) | np.array([g is None or (isinstance(g, float) and math.isnan(g)) for g in groups]) | \
        np.array([u is None or (isinstance(u, float) and math.isnan(u)) for u in units])
    _skipped_note(int(empty.sum()), [column, for_each, grouped_by])
    keep = ~empty
    y = y[keep]
    left = [g for g, k in zip(groups, keep) if k]
    _lost_groups_note(for_each, groups, left)
    groups = _labels_apart(for_each, left)
    units = _labels_apart(grouped_by, [u for u, k in zip(units, keep) if k])
    seen = {}
    for g, u in zip(groups, units):
        seen.setdefault(u, set()).add(g)
    shared = [u for u, gs in seen.items() if len(gs) > 1]
    if shared:
        raise SimplydataError(
            f'Some "{grouped_by}" groups hold more than one "{for_each}" group (for example "{shared[0]}"), so they are '
            f'not inside the "{for_each}" groups. If every "{grouped_by}" was measured in every "{for_each}" group '
            f'(crossed, not nested), use matched_by=: table.compare_averages_of("{column}", for_each_group_in='
            f'"{for_each}", matched_by="{grouped_by}"). If the "{grouped_by}" names start again in each "{for_each}" '
            f'group (tank 1, 2, 3 in each diet), make the names unique first, for example with table.add_column().')
    size = {u: units.count(u) for u in seen}
    if max(size.values()) < 2:
        raise SimplydataError(f'Each "{grouped_by}" has only one row, so there is nothing nested: compare the groups '
                              f'without grouped_by=: table.compare_averages_of("{column}", for_each_group_in="{for_each}").')
    order = sorted(set(groups), key=_sort_key)
    per_group = {g: sorted({u for u, gs in seen.items() if g in gs}) for g in order}
    if len(order) < 2:
        raise SimplydataError(f'"{for_each}" needs at least 2 groups.')
    if min(len(v) for v in per_group.values()) < 2:
        raise SimplydataError(f'Each "{for_each}" group needs at least 2 "{grouped_by}" groups, so the differences '
                              f'between "{grouped_by}" groups can be measured.')
    out = nested_anova(y, groups, units)
    f, d1, d2, p = (float(out["f"][0]), float(out["df1"][0]), float(out["df2"][0]), float(out["p"][0]))
    v_units, v_within = float(out["var_units"][0]), float(out["var_within"][0])
    balanced = len(set(size.values())) == 1 and len({len(v) for v in per_group.values()}) == 1
    averages = ", ".join(f"{g} {_num(float(np.mean(y[np.array(groups) == g])))}" for g in order)  # [D] raw averages
    print(f'Comparing the average "{column}" for each "{for_each}", with several rows from each "{grouped_by}" '
          f'({len(seen)} "{grouped_by}" groups inside {len(order)} "{for_each}" groups, {len(y)} rows): a nested ANOVA, '
          f'so "{for_each}" is tested against the differences between "{grouped_by}" groups, not between rows.')
    print(f"  averages: {averages}")
    print(f'  "{for_each}": F = {_num(f)}, df = {_whole(d1)} and {_whole(d2)}; '
          f"{_p_clause(p, 'the averages truly did not differ')}.")
    share = v_units / (v_units + v_within) if v_units + v_within > 0 else math.nan  # [D] share of lme4's variances
    print(f'  Variances (R lme4::lmer(), REML): between "{grouped_by}" groups {_num(v_units)}, between rows of a '
          f'"{grouped_by}" {_num(v_within)}: about {round(share * 100) if math.isfinite(share) else "?"} % of the '
          f'differences the groups do not explain lies between "{grouped_by}" groups.')
    print(f"Method: R aov({_r_name(column)} ~ {_r_name(for_each)} + Error({_r_name(grouped_by)})), the classical nested "
          f'table: "{for_each}" tested against the mean square between "{grouped_by}" groups ({_num(float(out["ms_units"][0]))} '
          f"on {_whole(d2)} df); the variances from R lme4::lmer({_r_name(column)} ~ {_r_name(for_each)} + (1 | "
          f"{_r_name(grouped_by)})).")
    if not balanced:
        print(f'Note: the "{grouped_by}" groups are not all the same size (an unbalanced design), so the classical table '
              f'is only approximate. A mixed model gives a safer test: table.explain("{column}", using=["{for_each}"], '
              f'grouped_by="{grouped_by}", p_value_by="satterthwaite").')
    if p >= 0.05:
        print("A large p-value does not show that there is no difference, only that the data cannot tell.")
    rows = [{"term": for_each, "statistic name": "F", "statistic": f, "degrees of freedom 1": d1,
             "degrees of freedom 2": d2, "p-value": p, "sum of squares": float(out["ss_group"][0]),
             "mean square": float(out["ms_group"][0])},
            {"term": f"between {grouped_by} groups", "degrees of freedom 1": d2,
             "sum of squares": float(out["ss_units"][0]), "mean square": float(out["ms_units"][0]),
             "variance": v_units},
            {"term": "within", "degrees of freedom 1": float(out["df_within"][0]),
             "sum of squares": float(out["ss_within"][0]), "mean square": float(out["ms_within"][0]),
             "variance": v_within}]
    return _new_rows_table(words, rows)


def manova(words, columns, for_each):
    """compare_averages_of(["a", "b"], for_each_group_in="g"): statsmodels MANOVA, Pillai's trace first."""
    import pandas as pd
    from statsmodels.multivariate.manova import MANOVA

    step = "compare_averages_of"
    example = ('with sdata.get_example("school"): table.compare_averages_of(["marks", "hours"], '
               'for_each_group_in="breakfast")')
    if len(columns) < 2 or not all(isinstance(c, str) for c in columns) or len(set(columns)) < len(columns):
        raise SimplydataError(f"A list in the first place compares two or more different number columns at once (a "
                              f"MANOVA).\nFor example, {example}")
    if isinstance(for_each, (list, tuple)):
        raise SimplydataError("A MANOVA with more than one group column is not in simplydata yet; give "
                              "for_each_group_in= one group column.")
    words._need_name(step, "for_each_group_in=", for_each, example)
    words._need_columns(*columns, for_each)
    if for_each in columns:
        raise SimplydataError(f'"{for_each}" cannot be compared and also be for_each_group_in=.')
    frame = words._frame
    for c in columns:
        if not frame.schema[c].is_numeric():
            raise SimplydataError(f'compare_averages_of() needs numbers in "{c}".')
    Y = np.column_stack([frame[c].cast(nw.Float64).to_numpy().astype(float) for c in columns])
    groups = frame[for_each].to_list()
    empty = np.isnan(Y).any(axis=1) | np.array([g is None or (isinstance(g, float) and math.isnan(g)) for g in groups])
    _skipped_note(int(empty.sum()), [*columns, for_each])
    Y = Y[~empty]
    left = [g for g, e in zip(groups, empty) if not e]
    _lost_groups_note(for_each, groups, left)
    groups = _labels_apart(for_each, left)
    for i, c in enumerate(columns):  # R manova() stops too ("NA/NaN/Inf in 'y'")
        _no_infinite(c, Y[:, i], "the averages cannot be compared")
    order = sorted(set(groups), key=_sort_key)
    if len(order) < 2:
        raise SimplydataError(f'"{for_each}" needs at least 2 groups.')
    counts = {g: groups.count(g) for g in order}
    small = [g for g in order if counts[g] <= len(columns)]
    if small:
        raise SimplydataError(f'The group "{small[0]}" has {counts[small[0]]} rows for {len(columns)} columns; a MANOVA '
                              "needs more rows than columns in every group.")
    centred = Y - np.array([Y[np.array(groups) == g].mean(axis=0) for g in groups])
    if np.linalg.matrix_rank(centred) < len(columns):
        raise SimplydataError("Some of the columns can be made exactly from the others (the same thing measured twice), "
                              "so they cannot be compared together. Leave one out.")
    safe = {c: f"y{i}" for i, c in enumerate(columns)}
    data = pd.DataFrame({safe[c]: Y[:, i] for i, c in enumerate(columns)})
    data["g"] = pd.Categorical(groups, categories=order)
    result = MANOVA.from_formula(" + ".join(safe.values()) + " ~ g", data=data).mv_test()
    table = result.results["g"]["stat"]
    stats_names = {"Pillai's trace": "Pillai's trace", "Wilks' lambda": "Wilks' lambda",
                   "Hotelling-Lawley trace": "Hotelling-Lawley trace", "Roy's greatest root": "Roy's greatest root"}
    pillai = table.loc["Pillai's trace"]
    value, f, d1, d2, p = (float(pillai["Value"]), float(pillai["F Value"]), float(pillai["Num DF"]),
                           float(pillai["Den DF"]), float(pillai["Pr > F"]))
    named = _list_words(_quoted(c) for c in columns)
    print(f'Comparing the averages of {named} together for each "{for_each}" ({len(Y)} rows, {len(order)} groups): a '
          "MANOVA, one test for all the columns at once.")
    for g in order:
        means = Y[np.array(groups) == g].mean(axis=0)  # [D] each group's averages, for the printout
        print(f"  {g}: " + ", ".join(f"{c} {_num(m)}" for c, m in zip(columns, means)))
    print(f"  Pillai's trace = {_num(value)}, approximate F = {_num(f)}, df = {_whole(d1)} and {_whole(d2)}; "
          f"{_p_clause(p, 'the averages truly did not differ in any of the columns')}.")
    formula = " + ".join(_r_name(c) for c in columns)
    print(f'Method: statsmodels MANOVA.from_formula("{formula} ~ {for_each}").mv_test(); Pillai\'s trace, the one R '
          f"summary(manova(cbind({', '.join(_r_name(c) for c in columns)}) ~ {_r_name(for_each)})) prints by default "
          "and the safest when groups differ in size or spread; Wilks, Hotelling-Lawley and Roy are in the table that "
          "comes back.")
    print(f"To see which columns differ: compare_averages_of() for each column, then "
          "table.add_adjusted_p_value_column() on the p-values.")
    if p >= 0.05:
        print("A large p-value does not show that there is no difference, only that the data cannot tell.")
    eta = _manova_eta(safe, Y, groups, order)
    if eta is None:
        print("Note: the effect size (partial eta-squared from Pillai's trace) needs R (pip install \"simplydata[r]\" "
              "and R with the effectsize package); the test above does not.")
    else:
        print(f"Effect size: partial eta-squared {_num(eta)} from Pillai's trace, the share of the differences in all "
              "the columns together that the groups explain (R effectsize::eta_squared() on the manova).")
    print('"approximate F" is the F that the p-value comes from (each statistic turned into an F, as R prints '
          '"approx F").')
    # the one-column test's columns (reflex names #3, approved by Manish 2026-12-02); four rows, Pillai first
    what = f'{named} together in each "{for_each}" ({", ".join(order)})'
    rows = [{"test": "MANOVA", "what it compares": what, "statistic name": name,
             "statistic": float(table.loc[name, "Value"]), "approximate F": float(table.loc[name, "F Value"]),
             "degrees of freedom 1": float(table.loc[name, "Num DF"]),
             "degrees of freedom 2": float(table.loc[name, "Den DF"]), "p-value": float(table.loc[name, "Pr > F"]),
             "effect size name": "share of the differences in all the columns explained by the groups (partial "
                                 "eta-squared from Pillai's trace)" if name == "Pillai's trace" else None,
             "effect size": (math.nan if eta is None else eta) if name == "Pillai's trace" else math.nan}
            for name in ("Pillai's trace", "Wilks' lambda", "Hotelling-Lawley trace", "Roy's greatest root")]
    return _new_rows_table(words, rows)


def _manova_eta(safe, Y, groups, order):
    """Partial eta-squared of a MANOVA from Pillai's trace: R effectsize::eta_squared() on stats::manova() itself;
    None without R."""
    from .._r import RMissing, r_call

    values = {name: Y[:, i] for i, name in enumerate(safe.values())}
    values["g"] = np.array(groups, dtype=object)
    values["lv"] = np.array(order, dtype=object)
    code = (f"d <- data.frame({', '.join(safe.values())}, g = factor(g, levels = lv)); "
            f"m <- stats::manova(cbind({', '.join(safe.values())}) ~ g, data = d); "
            "e <- effectsize::eta_squared(m, partial = TRUE, verbose = FALSE); list(eta = e$Eta2_partial)")
    try:
        out = r_call(code, packages=("effectsize",), what="Partial eta-squared (R effectsize::eta_squared())",
                     python_note="statsmodels has no eta-squared for a MANOVA", **values)
    except RMissing:
        return None
    return float(np.atleast_1d(out["eta"])[0])


def box_m(words, columns, for_each):
    """compare_spreads_of(["a", "b"], for_each_group_in="g"): Box's M test of equal covariance matrices, statsmodels
    test_cov_oneway (owner's decision 2026-12-02, rank 16): each group's covariance matrix (ddof=1, as it asks) and
    its number of rows go in; its chi-square and F results come back as they are."""
    from statsmodels.stats.multivariate import test_cov_oneway

    step = "compare_spreads_of"
    example = ('with sdata.get_example("school"): table.compare_spreads_of(["marks", "hours"], '
               'for_each_group_in="breakfast")')
    if len(columns) < 2 or not all(isinstance(c, str) for c in columns) or len(set(columns)) < len(columns):
        raise SimplydataError(f"A list in the first place compares the spreads of two or more different number columns "
                              f"at once (Box's M).\nFor example, {example}")
    if isinstance(for_each, (list, tuple)):
        raise SimplydataError("Box's M with more than one group column is not in simplydata; give for_each_group_in= "
                              "one group column.")
    words._need_name(step, "for_each_group_in=", for_each, example)
    words._need_columns(*columns, for_each)
    if for_each in columns:
        raise SimplydataError(f'"{for_each}" cannot be compared and also be for_each_group_in=.')
    frame = words._frame
    for c in columns:
        if not frame.schema[c].is_numeric():
            raise SimplydataError(f'compare_spreads_of() needs numbers in "{c}".')
    Y = np.column_stack([frame[c].cast(nw.Float64).to_numpy().astype(float) for c in columns])
    groups = frame[for_each].to_list()
    empty = np.isnan(Y).any(axis=1) | np.array([g is None or (isinstance(g, float) and math.isnan(g)) for g in groups])
    _skipped_note(int(empty.sum()), [*columns, for_each])
    Y = Y[~empty]
    left = [g for g, e in zip(groups, empty) if not e]
    _lost_groups_note(for_each, groups, left)
    groups = np.array(_labels_apart(for_each, left), dtype=object)
    for i, c in enumerate(columns):
        _no_infinite(c, Y[:, i], "the spreads cannot be compared")
    order = sorted(set(groups), key=_sort_key)
    if len(order) < 2:
        raise SimplydataError(f'"{for_each}" needs at least 2 groups.')
    parts = [Y[groups == g] for g in order]
    small = [g for g, part in zip(order, parts) if len(part) <= len(columns)]
    if small:
        raise SimplydataError(f'The group "{small[0]}" has {len(parts[order.index(small[0])])} rows for {len(columns)} '
                              "columns; Box's M needs more rows than columns in every group.")
    covariances = [np.cov(part, rowvar=False, ddof=1) for part in parts]
    if any(np.linalg.matrix_rank(c) < len(columns) for c in covariances):
        raise SimplydataError("In at least one group some of the columns can be made exactly from the others, so its "
                              "spread cannot be measured in every direction. Leave one column out.")
    result = test_cov_oneway(covariances, [len(part) for part in parts])
    named = _list_words(_quoted(c) for c in columns)
    print(f'Comparing the spreads of {named} together for each "{for_each}" ({len(Y)} rows, {len(order)} groups): Box\'s '
          "M test, one test of whether the groups have the same covariance matrix (the spreads and the links between "
          "the columns).")
    print(f"  Box's M = {_num(result.statistic_base)}; chi-square approximation {_num(result.statistic_chi2)}, df = "
          f"{_whole(result.df_chi2)}; F approximation {_num(result.statistic_f)}, df = {_whole(result.df_f[0])} and "
          f"{_num(result.df_f[1])}; {_p_clause(float(result.pvalue_f), 'the groups truly had the same covariance matrix')}"
          " (F approximation).")
    print("Method: statsmodels test_cov_oneway() on the covariance matrix of each group (Box 1949); both of its "
          "approximations are in the table that comes back (R heplots::boxM() reports the chi-square one).")
    print("Note: Box's M is very sensitive to data that are not normal, so a small p-value may come from the shape of "
          "the values rather than from the spreads.")
    rows = [{"term": f"{for_each} (Box's M, chi-square approximation)", "statistic name": "chi-square",
             "statistic": float(result.statistic_chi2), "degrees of freedom 1": float(result.df_chi2),
             "degrees of freedom 2": math.nan, "p-value": float(result.pvalue_chi2)},
            {"term": f"{for_each} (Box's M, F approximation)", "statistic name": "F",
             "statistic": float(result.statistic_f), "degrees of freedom 1": float(result.df_f[0]),
             "degrees of freedom 2": float(result.df_f[1]), "p-value": float(result.pvalue_f)}]
    return _new_rows_table(words, rows)


# statsmodels batch 5 (approved by Manish 2026-12-03, 5.6): compare_spreads_of(["a", "b", "c"], against=...) without
# groups, the one-sample tests of statsmodels.stats.multivariate on the covariance matrix of the columns
COVARIANCE_NULLS = {"no links": ("test_cov_diagonal", "no links between the columns (a diagonal covariance matrix)"),
                    "same spread and no links": ("test_cov_spherical", "the same spread in every column and no links "
                                                                       "between them (a spherical covariance matrix)")}


def covariance_test(words, columns, against):
    """compare_spreads_of(columns, against=): statsmodels test_cov_diagonal ("no links"), test_cov_spherical ("same
    spread and no links"), test_cov_blockdiagonal (a list of lists of columns: no links between the blocks) or test_cov
    (a grid: the covariance matrix given). The covariance matrix of the rows with a number in every column (ddof=1, as
    each test asks) and the number of rows go in; the chi-square result comes back as it is."""
    from statsmodels.stats import multivariate as mv

    from ..numbers.numbers import NumberGrid

    step = "compare_spreads_of"
    example = ('with sdata.get_example("ability_tests"): table.compare_spreads_of(["x1", "x2", "x3"], '
               'against="no links")')
    if len(columns) < 2 or not all(isinstance(c, str) for c in columns) or len(set(columns)) < len(columns):
        raise SimplydataError("A list in the first place compares the spreads of two or more different number columns "
                              f"at once.\nFor example, {example}")
    order = list(columns)
    if isinstance(against, str):
        chosen = against.strip().lower()
        if chosen not in COVARIANCE_NULLS:
            listed = "; ".join(f'"{k}" ({v[1]})' for k, v in COVARIANCE_NULLS.items())
            raise SimplydataError(f'against= is what the covariance matrix is compared with: {listed}; a list of lists '
                                  "of columns (no links between those blocks); or a grid of numbers (that covariance "
                                  f"matrix). Not {against!r}.\nFor example, {example}")
        parent, said = COVARIANCE_NULLS[chosen]
        blocks, null = None, None
    elif isinstance(against, NumberGrid):
        parent, said = "test_cov", "the covariance matrix given"
        null = np.asarray(against._values, dtype=float)
        if null.shape != (len(columns), len(columns)) or not np.all(np.isfinite(null)):
            raise SimplydataError(f"against= a grid gives the covariance matrix to compare with: {len(columns)} rows and "
                                  f"{len(columns)} columns of numbers, in the order of the columns listed (it has "
                                  f"{' x '.join(str(s) for s in null.shape)}).")
        blocks = None
    elif isinstance(against, (list, tuple)) and against and all(isinstance(b, (list, tuple)) for b in against):
        blocks = [list(b) for b in against]
        flat = [c for b in blocks for c in b]
        if sorted(flat, key=str) != sorted(columns, key=str) or len(blocks) < 2 or any(not b for b in blocks):
            raise SimplydataError("against= a list of lists splits the columns into blocks with no links between them: "
                                  "two or more blocks that hold each listed column once, for example "
                                  'compare_spreads_of(["x1", "x2", "x3"], against=[["x1", "x2"], ["x3"]]).')
        parent, said = "test_cov_blockdiagonal", "no links between the blocks " + " and ".join(
            "(" + ", ".join(f'"{c}"' for c in b) + ")" for b in blocks)
        order, null = flat, None
    else:
        raise SimplydataError('against= is "no links", "same spread and no links", a list of lists of columns or a grid '
                              f"of numbers, not {against!r}.\nFor example, {example}")
    words._need_columns(*order)
    frame = words._frame
    for c in order:
        if not frame.schema[c].is_numeric():
            raise SimplydataError(f'{step}() needs numbers in "{c}".')
    Y = np.column_stack([frame[c].cast(nw.Float64).to_numpy().astype(float) for c in order])
    empty = np.isnan(Y).any(axis=1)
    _skipped_note(int(empty.sum()), order)
    Y = Y[~empty]
    if len(Y) <= len(order):
        raise SimplydataError(f"A test of the covariance matrix of {len(order)} columns needs more rows than columns; "
                              f"there are {len(Y)} rows with a number in every column.")
    cov = np.cov(Y, rowvar=False, ddof=1)
    with np.errstate(all="ignore"):
        if parent == "test_cov":
            result = mv.test_cov(cov, len(Y), null)
        elif parent == "test_cov_blockdiagonal":
            result = mv.test_cov_blockdiagonal(cov, len(Y), [len(b) for b in blocks])
        else:
            result = getattr(mv, parent)(cov, len(Y))
    statistic, p = float(result.statistic), float(result.pvalue)
    if not (math.isfinite(statistic) and math.isfinite(p)):
        raise SimplydataError("statsmodels found no answer: some of the columns can be made exactly from the others "
                              "(the same thing measured twice), or the grid given cannot be a covariance matrix. Leave "
                              "one column out, or check the grid.")
    named = _list_words(_quoted(c) for c in order)
    print(f"Comparing the covariance matrix of {named} ({len(Y)} rows) with {said}: chi-square = {_num(statistic)}, "
          f"df = {_whole(result.df)}; {_p_clause(p, 'it truly was so')}.")
    print(f"Method: statsmodels {parent}() on the covariance matrix of the columns (n - 1), a chi-square "
          "approximation" + (" (the same test as R psych::cortest.bartlett(), Bartlett's test of sphericity of the "
                             "correlation matrix)" if parent == "test_cov_diagonal" else
                             " (R stats::mauchly.test() gives the same statistic as Mauchly's W, with a p-value that "
                             "adds Box's second-order term)" if parent == "test_cov_spherical" else "") + ".")
    print("Note: these tests assume bell-shaped values; a small p-value may come from the shape of the values too.")
    row = {"term": f"against {said}", "statistic name": "chi-square", "statistic": statistic,
           "degrees of freedom 1": float(result.df), "degrees of freedom 2": math.nan, "p-value": p}
    return _new_rows_table(words, [row])


def hotelling_one(words, columns, values, level=95):
    """compare_average_to(["a", "b"], [60, 5]): the one-sample Hotelling's T-squared test, statsmodels test_mvmean
    (owner's decision 2026-12-02): are the averages of the columns, together, the numbers given?"""
    from statsmodels.stats.multivariate import test_mvmean

    from .stat_tests import _is_number

    step = "compare_average_to"
    shown_columns = ", ".join(f'"{c}"' for c in columns) if all(isinstance(c, str) for c in columns) else "..."
    example = f"table.{step}([{shown_columns}], [" + ", ".join(["60"] * max(len(columns), 2)) + "])"
    if len(columns) < 2 or not all(isinstance(c, str) for c in columns) or len(set(columns)) < len(columns):
        raise SimplydataError("A list in the first place compares the averages of two or more different number columns "
                              "at once with a number for each (Hotelling's T-squared).\nFor example, "
                              'table.compare_average_to(["marks", "hours"], [60, 5])')
    if isinstance(values, (str, bytes)) or not hasattr(values, "__iter__"):
        raise SimplydataError(f"With a list of {len(columns)} columns, give a list of {len(columns)} numbers, one for each "
                              f"column, in the same order:\n  {example}")
    values = list(values)
    if len(values) != len(columns) or not all(_is_number(v) and math.isfinite(v) for v in values):
        raise SimplydataError(f"The list of numbers needs one number for each of the {len(columns)} columns, in the same "
                              f"order (it has {len(values)} values):\n  {example}")
    words._need_columns(*columns)
    frame = words._frame
    for c in columns:
        if not frame.schema[c].is_numeric():
            raise SimplydataError(f'compare_average_to() needs numbers in "{c}".')
    Y = np.column_stack([frame[c].cast(nw.Float64).to_numpy().astype(float) for c in columns])
    empty = np.isnan(Y).any(axis=1)
    _skipped_note(int(empty.sum()), list(columns))
    Y = Y[~empty]
    if len(Y) <= len(columns):
        raise SimplydataError(f"Hotelling's T-squared needs more rows than columns; there are {len(Y)} rows with a number "
                              f"in every one of the {len(columns)} columns.")
    if np.linalg.matrix_rank(Y - Y.mean(axis=0)) < len(columns):
        raise SimplydataError("Some of the columns can be made exactly from the others (the same thing measured twice), "
                              "so they cannot be compared together. Leave one out.")
    numbers = [float(v) for v in values]
    result = test_mvmean(Y, numbers)
    # statsmodels batch 5 (approved by Manish 2026-12-03, 5.6): the interval of each average, statsmodels
    # confint_mvmean (pointwise, its default; Johnson and Wichern (5-21), the t-interval of each average)
    from statsmodels.stats.multivariate import confint_mvmean

    lows, highs, _ = confint_mvmean(Y, alpha=1 - level / 100)
    t2, f, p = float(result.t2), float(result.statistic), float(result.pvalue)
    d1, d2 = (float(d) for d in result.df)
    named = _list_words(_quoted(c) for c in columns)
    against = _list_words(f'{_num(m)} in "{c}" (against {v:g})' for c, m, v in zip(columns, Y.mean(axis=0), numbers))
    print(f"Comparing the averages of {named} together with the numbers given ({len(Y)} rows): the averages are "
          f"{against}.")
    print(f"  Hotelling's T-squared = {_num(t2)}, F = {_num(f)}, df = {_whole(d1)} and {_whole(d2)}; "
          f"{_p_clause(p, 'the averages were truly the numbers given')}.")
    print("Hotelling's T-squared is the several-columns version of the t-test's t.")
    print("Method: the one-sample Hotelling's T-squared test, statsmodels test_mvmean(), one test for all the columns "
          "at once (as R DescTools::HotellingsT2Test()). It looks for a difference in any direction.")
    print(f"The {level:g} % interval of each average: "
          + _list_words(f'"{c}" {_num(lo)} to {_num(hi)}' for c, lo, hi in zip(columns, lows, highs))
          + " (statsmodels confint_mvmean(), each on its own, as R t.test(); not a joint region).")
    if p >= 0.05:
        print("A large p-value does not show that the averages are the numbers given, only that the data cannot tell.")
    row = {"test": "one-sample Hotelling's T-squared test",
           "what it compares": f"the averages of {named} against " + ", ".join(f"{v:g}" for v in numbers),
           "statistic name": "Hotelling's T-squared", "statistic": t2, "F": f, "degrees of freedom 1": d1,
           "degrees of freedom 2": d2, "p-value": p}
    for c, m, lo, hi in zip(columns, Y.mean(axis=0), lows, highs):
        row[f"average of {c}"] = float(m)  # [D] the averages compared, for the reader
        row[f"average of {c} {level:g} % CI low"] = float(lo)
        row[f"average of {c} {level:g} % CI high"] = float(hi)
    row["rows"] = len(Y)
    return _new_rows_table(words, [row])


def canonical_correlation(words, first, second):
    """find_correlation_between(["a", "b"], ["c", "d"]): canonical correlation, statsmodels CanCorr (statsmodels
    batch 1, approved by Manish 2026-12-03, 1.12): its correlations and the p-values of its corr_test() (Wilks'
    lambda, F approximation), one row for each pair of combinations."""
    from statsmodels.multivariate.cancorr import CanCorr

    step = "find_correlation_between"
    example = 'table.find_correlation_between(["height", "weight"], ["marks", "hours"])'
    columns = [*first, *second]
    if (len(first) < 1 or len(second) < 1 or not all(isinstance(c, str) for c in columns)
            or len(set(columns)) < len(columns)):
        raise SimplydataError("Two lists of columns ask for the canonical correlation between the two sets; give "
                              f"each column once, in one of the two lists.\nFor example, {example}")
    words._need_columns(*columns)
    frame = words._frame
    for c in columns:
        if not frame.schema[c].is_numeric():
            raise SimplydataError(f'{step}() needs numbers in "{c}".')
    data = np.column_stack([frame[c].cast(nw.Float64).to_numpy().astype(float) for c in columns])
    empty = np.isnan(data).any(axis=1)
    _skipped_note(int(empty.sum()), columns)
    data = data[~empty]
    if len(data) <= len(columns) + 1:
        raise SimplydataError(f"The canonical correlation of {len(columns)} columns needs more than {len(columns) + 1} "
                              f"rows with every value; there are {len(data)}.")
    for i, c in enumerate(columns):
        _no_infinite(c, data[:, i], "the correlation cannot be worked out")
        if _spread(data[:, i]) == 0:
            raise SimplydataError(f'Every value of "{c}" is the same, so it cannot go up or down with anything. Leave it '
                                  "out.")
    try:
        model = CanCorr(data[:, :len(first)], data[:, len(first):])
    except ValueError as problem:  # "endog is collinear." or "exog is collinear."
        if "collinear" not in str(problem):
            raise
        names = first if str(problem).startswith("endog") else second
        raise SimplydataError(f"In {_list_words(_quoted(c) for c in names)}, one column can be made exactly from the "
                              "others (the same thing measured twice), so statsmodels CanCorr cannot use them together. "
                              "Leave one out.") from None
    tests = model.corr_test().stats
    rows = [{"pair of combinations": i + 1, "correlation": float(tests["Canonical Correlation"].iloc[i]),
             "p-value": float(tests["Pr > F"].iloc[i])} for i in range(len(tests))]
    named = _list_words(_quoted(c) for c in first), _list_words(_quoted(c) for c in second)
    print(f"Canonical correlation between {named[0]} and {named[1]} ({len(data)} rows): each pair of combinations is "
          "one combination of each set of columns, chosen so that the two are as strongly correlated as they can be; "
          "the next pair is the best one left that is not correlated with the ones before.")
    for row in rows:
        print(f"  pair {row['pair of combinations']}: correlation {_num(row['correlation'])}, "
              f"{_p_shown(row['p-value'])} (this pair and the ones after it all 0?)")
    print("Method: statsmodels CanCorr (as R cancor()), with the p-values of its corr_test(): Wilks' lambda of this "
          "pair and the ones after it, with an F approximation. A correlation does not show that one thing causes "
          "the other.")
    return _new_rows_table(words, rows)


def explain_together(words, columns, using, level=95):
    """explain(["a", "b"], using=[...]): a multivariate linear model, statsmodels MultivariateLS (statsmodels batch 1,
    approved by Manish 2026-12-03, 1.13). The model columns are explain()'s own (R model.matrix() with treatment
    contrasts); the effects of each column explained come from MultivariateLS (the same numbers as one least-squares
    fit per column), and each term gets Pillai's trace from its mv_test(), with the hypothesis of each term built as
    statsmodels builds it for a formula (the rows of the identity grid that belong to the term)."""
    from statsmodels.multivariate.multivariate_ols import MultivariateLS

    from .models import _design

    step = "explain"
    example = 'table.explain(["marks", "hours"], using=["sleep", "class"])'
    if len(columns) < 2 or not all(isinstance(c, str) for c in columns) or len(set(columns)) < len(columns):
        raise SimplydataError(f"A list of columns to explain explains two or more different number columns together "
                              f"(a multivariate linear model).\nFor example, {example}")
    raw, missing, kinds = {}, {}, {}
    for c in columns:
        terms, _, variables, found_raw, found_missing, found_kinds = words._model_parts(
            step, c, using, "numbers", None, "leave out")
        raw.update(found_raw)
        missing.update(found_missing)
        kinds.update(found_kinds)
        if kinds[c] != "number":
            raise SimplydataError(f'explain() with a list explains number columns; "{c}" does not hold numbers.')
    clash = [c for c in columns if c in variables]
    if clash:
        raise SimplydataError(f'"{clash[0]}" cannot both be explained and be in using=.\nFor example, {example}')
    names = [*columns, *variables]
    keep = ~np.any([missing[nm] for nm in names], axis=0)
    _skipped_note(int((~keep).sum()), names)
    n = int(keep.sum())
    data = {name: raw[name][keep] for name in variables}
    levels = {name: words._group_levels(name, data[name]) for name in variables if kinds[name] == "group"}
    for name, found in levels.items():
        if len(found) < 2:
            raise SimplydataError(f'The group column "{name}" has only one group in the rows used, so it cannot '
                                  "explain anything. Leave it out of using=.")
    X, labels, owner, _ = _design(data, kinds, levels, terms)
    if n <= X.shape[1]:
        raise SimplydataError(f"{step}() needs more rows ({n}) than values to estimate ({X.shape[1]}).")
    Y = np.column_stack([raw[c][keep].astype(float) for c in columns])
    import pandas as pd

    fit = MultivariateLS(pd.DataFrame(Y, columns=list(columns)), pd.DataFrame(X, columns=labels)).fit()
    params, bse = np.asarray(fit.params), np.asarray(fit.bse)
    tvalues, pvalues = np.asarray(fit.tvalues), np.asarray(fit.pvalues)
    ends = np.asarray(fit.conf_int(alpha=1 - level / 100), dtype=float)  # per (column, term): lower and upper
    low, high = (ends[:, k].reshape(len(columns), X.shape[1]).T for k in (0, 1))
    identity = np.eye(X.shape[1])
    term_names = [" : ".join(term) for term in terms]
    tests = fit.mv_test(hypotheses=[[name, identity[owner == i, :], None] for i, name in enumerate(term_names)])
    rows = []
    for i, c in enumerate(columns):
        for j, label in enumerate(labels):
            rows.append({"column": c, "term": label, "estimate": float(params[j, i]),
                         f"{level:g} % CI low": float(low[j, i]), f"{level:g} % CI high": float(high[j, i]),
                         "standard error": float(bse[j, i]), "statistic name": "t", "statistic": float(tvalues[j, i]),
                         "degrees of freedom": float(fit.df_resid), "p-value": float(pvalues[j, i])})
    together = " and ".join(columns)
    named = _list_words(_quoted(c) for c in columns)
    print(f"Explaining {named} together from {_list_words(_quoted(v) for v in variables)} ({n} rows): a "
          "multivariate linear model. The effects on each column are those of a least-squares fit of that column "
          "alone; Pillai's trace tests each term on all the columns at once:")
    for name in term_names:
        stat = tests.results[name]["stat"].loc["Pillai's trace"]
        value, df1, df2, f, p = (float(stat[k]) for k in ("Value", "Num DF", "Den DF", "F Value", "Pr > F"))
        print(f"  {name}: Pillai's trace {_num(value)} (approximate F = {_num(f)}, df = {_whole(df1)} and "
              f"{_num(df2)}), {_p_shown(p)}")
        rows.append({"column": together, "term": f"{name} (whole column)", "statistic name": "Pillai's trace",
                     "statistic": value, "degrees of freedom": df1, "p-value": p})
    print("Method: statsmodels MultivariateLS, with Pillai's trace of each term from its mv_test(), each term tested "
          "with all the other terms in the model (as R car::Manova(lm(cbind(...) ~ ...)) when there is no "
          f"interaction); {level:g} % intervals (its conf_int(alpha={1 - level / 100:g})) and t-tests for each "
          "effect.")
    keys = list(dict.fromkeys(k for r in rows for k in r))
    data_out = {k: [r.get(k, math.nan) for r in rows] for k in keys}
    return words._new_table(nw.from_dict(data_out, backend=words._frame.implementation))


def explain_gap(words, column, using, split_by):
    """explain(column, using=[...], split_gap_between="sex"): the two-fold Oaxaca-Blinder decomposition, statsmodels
    OaxacaBlinder(...).two_fold() with its defaults (the pooled model, swap=True: the group with the higher average
    first), statsmodels batch 1 (approved by Manish 2026-12-03, 1.2). The model columns are explain()'s own."""
    from statsmodels.stats.oaxaca import OaxacaBlinder

    from .models import _design

    step = "explain"
    example = 'table.explain("marks", using=["hours", "sleep"], split_gap_between="breakfast")'
    words._need_name(step, "split_gap_between=", split_by, example)
    words._need_columns(split_by)
    terms, _, variables, raw, missing, kinds = words._model_parts(step, column, using, "numbers", None, "leave out")
    if kinds[column] != "number":
        raise SimplydataError(f'split_gap_between= splits the gap in the average of a number column; "{column}" does '
                              "not hold numbers.")
    if split_by == column or split_by in variables:
        raise SimplydataError(f'"{split_by}" splits the rows into two groups, so it cannot also be explained or be in '
                              f"using=.\nFor example, {example}")
    groups = words._frame[split_by].to_list()
    empty_group = np.array([g is None or (isinstance(g, float) and math.isnan(g)) for g in groups])
    keep = ~np.any([missing[nm] for nm in [column, *variables]], axis=0) & ~empty_group
    _skipped_note(int((~keep).sum()), [column, *variables, split_by])
    labels_of = _labels_apart(split_by, [g for g, k in zip(groups, keep) if k])
    order = sorted(set(labels_of), key=_sort_key)
    if len(order) != 2:
        raise SimplydataError(f'split_gap_between= needs a column with exactly two groups; "{split_by}" has '
                              f"{len(order)} in the rows used.\nFor example, {example}")
    data = {name: raw[name][keep] for name in variables}
    levels = {name: words._group_levels(name, data[name]) for name in variables if kinds[name] == "group"}
    X, labels, _, _ = _design(data, kinds, levels, terms)
    second = np.array([g == order[1] for g in labels_of], dtype=float)  # 0 for the first group, 1 for the second
    y = raw[column][keep].astype(float)
    model = OaxacaBlinder(y, np.column_stack([second, X]), 0, hasconst=True)
    unexplained, explained, gap = (float(v) for v in model.two_fold().params)
    high, low = (order[1], order[0]) if model.bi[0] == 1 else (order[0], order[1])
    print(f'The average "{column}" is {_num(gap)} higher in {high} than in {low} ({int(keep.sum())} rows). Of that '
          f"gap, {_num(explained)} is the explained part (the groups differ in "
          f"{_list_words(_quoted(v) for v in variables)}) and {_num(unexplained)} is the part not explained (the same "
          "values bring a different average in the two groups).")
    print("Method: two-fold Oaxaca-Blinder decomposition, statsmodels OaxacaBlinder(...).two_fold(): the pooled "
          f'model of both groups (with "{split_by}" in it) gives the yardstick; the group with the higher average '
          "comes first, as statsmodels does. The part not explained is not proof of unfair treatment: it holds "
          "everything the columns in using= leave out.")
    rows = [{"term": "gap", "estimate": gap}, {"term": "explained part", "estimate": explained},
            {"term": "part not explained", "estimate": unexplained}]
    return _new_rows_table(words, rows)


# ---------------------------------------------------------------- the two new words
class CheckingMoreWords:
    @friendly(renamed={"method": "test_method"})
    def find_columns_that_predict(self, column=None, using=None, test_method="lasso", outcome="numbers",
                                  with_seed=_NOT_GIVEN):
        """Choose the columns that predict a column, with the lasso and a penalty checked on left-out rows.

        table = sdata.get_example("school")
        table.find_columns_that_predict("marks", using=["hours", "sleep", "breakfast", "class"])
        The lasso shrinks every effect towards 0 and sets the weakest to exactly 0, so only some
        columns are kept. How strongly it shrinks (the penalty) is chosen by cross-validation: the
        rows are split into 10 parts at random (with_seed=1 fixes the split), each part is left out
        once and predicted by models fitted to the other nine, and simplydata takes the largest
        penalty within one standard error of the best (fewer columns, steadier). test_method="elastic
        net" is half lasso, half ridge (it keeps groups of linked columns together). outcome="yes or
        no" and "counts" work too. Text columns are turned into 0/1 columns. No p-values: the
        columns were chosen by the data. Done by R glmnet::cv.glmnet() (needs R: pip install
        "simplydata[r]"). Gives back a table with one row per column: its shrunk effect, and whether
        it was kept. Other names: lasso, glmnet, elastic net.

        test_method="step by step" is stepwise selection by AIC instead: starting from the model with every column of
        using=, each step takes out the column (or puts back one taken out before) that lowers the AIC most, until no
        step lowers it (R stats::step(direction = "both"), the same as MASS::stepAIC()). A text column goes in or out
        as one term, and so does an interaction (using=["hours*breakfast", "sleep"]). Each step is printed, and the
        table gives the start ("all columns") and each step with its AIC, then the effects of the model left at the
        end with their p-values (rows "model left"). Those p-values are too small, because the same data chose the columns; the lasso (the
        default) is the steadier choice. It has no random part, so it takes no with_seed=. Other names: stepwise,
        step, stepAIC.
        """
        from .checking_r import lasso

        step = "find_columns_that_predict"
        example = ('table.find_columns_that_predict("marks", using=["hours", "breakfast", "sleep"])   (with a table '
                   "of several columns)")
        self._need_name(step, "the column to predict", column, example)
        method_text = test_method.strip().lower() if isinstance(test_method, str) else test_method
        method_text = LASSO_SPELLINGS.get(method_text, method_text)
        if method_text == "ridge":
            raise SimplydataError('test_method="ridge" keeps every column (it shrinks effects but never sets one to 0), so it '
                                  'does not find columns. Use test_method="lasso" (the default) or test_method="elastic net".')
        method_text = STEP_SPELLINGS.get(method_text, method_text)
        if method_text not in LASSO_METHODS and method_text != STEP_BY_STEP:
            self._check_choice(step, "test_method", test_method, tuple(LASSO_METHODS) + (STEP_BY_STEP,))
        if outcome not in LASSO_OUTCOMES:
            self._check_choice(step, "outcome", outcome, tuple(LASSO_OUTCOMES))
        if method_text == STEP_BY_STEP:  # book gaps, batch D (F22): stepwise selection by AIC, R stats::step()
            if with_seed is not _NOT_GIVEN:
                raise SimplydataError('with_seed= fixes the random split of the lasso; test_method="step by step" has '
                                      "no random part (every run gives the same steps), so leave with_seed= out.")
            return self._step_by_step(step, column, using, outcome, example)
        with_seed = 1 if with_seed is _NOT_GIVEN else with_seed
        if isinstance(with_seed, bool) or not isinstance(with_seed, int):
            raise SimplydataError("with_seed= is a whole number that fixes the random split, for example with_seed=1.")
        terms, pieces, variables, raw, missing, kinds = self._model_parts(step, column, using, outcome, None,
                                                                          "leave out")
        if len(variables) < 2:
            raise SimplydataError(f"{step}() chooses among several columns: give using= at least two.\n"
                                  f"For example, {example}")
        names = [column] + variables
        keep = ~np.any([missing[nm] for nm in names], axis=0)
        _skipped_note(int((~keep).sum()), names)
        n = int(keep.sum())
        if n < LEAST_ROWS:
            raise SimplydataError(f"{step}() needs at least {LEAST_ROWS} rows with a value in every column (here {n}): "
                                  f"the penalty is checked on {LEFT_OUT_PARTS} parts of the rows.")
        y, yes_words = self._outcome_values(column, outcome, raw[column][keep], kinds[column])
        data = {v: raw[v][keep] for v in variables}
        levels = {}
        for v in variables:
            if kinds[v] == "group":
                found = sorted(set(data[v].tolist()), key=_sort_key)
                if len(found) < 2:
                    raise SimplydataError(f'The group column "{v}" has only one group in the rows used; leave it out.')
                levels[v] = found
        X, labels, owner, parts_of = _design(data, kinds, levels, terms)
        out = lasso(X[:, 1:], y, LASSO_OUTCOMES[outcome], LASSO_METHODS[method_text], with_seed)
        beta = np.asarray(out["beta"], dtype=float)
        kept = [j for j in range(1, len(labels)) if beta[j] != 0]
        dropped = [j for j in range(1, len(labels)) if beta[j] == 0]
        ratio = {"yes or no": "odds ratio", "counts": "rate ratio"}.get(outcome)
        what = "the lasso" if method_text == "lasso" else "the elastic net (half lasso, half ridge)"
        print(f'Choosing the columns that predict "{column}" with {what} ({n} rows, {len(labels) - 1} columns to choose '
              "from):")

        def effect_words(j):
            b = float(beta[j])
            return f'"{labels[j]}" {_num(_exp(b))}' if ratio else f'"{labels[j]}" {_num(b)}'

        if kept:
            unit = f" ({ratio}s, shrunk towards 1)" if ratio else " (effects shrunk towards 0)"
            print(f"  kept {len(kept)} of {len(labels) - 1}: {_list_words(effect_words(j) for j in kept)}{unit}")
        else:
            print(f"  kept none of the {len(labels) - 1} columns: at the penalty chosen, the average alone predicts "
                  "as well as any of them.")
        if dropped:
            print(f"  left out (effect 0): {_list_words(_quoted(labels[j]) for j in dropped)}")
        grouped = [v for v in variables if kinds[v] == "group"]
        if grouped:
            print(f"  text columns turned into 0/1 columns (each group against the first group, in sorted order; "
                  f"which of them are kept can depend on that choice): {_list_words(_quoted(v) for v in grouped)}")
        lam, lam_min = float(out["lambda"][0]), float(out["lambda_min"][0])
        measure = str(np.atleast_1d(out["measure"])[0])
        print(f"How: the rows were split into {LEFT_OUT_PARTS} parts at random (with_seed={with_seed}); each part was "
              f"left out once and predicted by models fitted to the other {LEFT_OUT_PARTS - 1}, for "
              f"{int(out['lambdas'][0])} penalties. The penalty chosen is the largest within one standard error of the "
              f"best (lambda = {_num(lam)}; the best was {_num(lam_min)}): it keeps fewer columns and is steadier.")
        print(f"Cross-validated {measure.lower()} at that penalty: {_num(float(out['cvm'][0]))} (at the best: "
              f"{_num(float(out['cvm_min'][0]))}).")
        print(NO_P_VALUES)
        family = LASSO_OUTCOMES[outcome]
        yes = f" ({yes_words})" if yes_words else ""
        print(f'Method: R glmnet::cv.glmnet(x, y, family = "{family}", alpha = {_num(LASSO_METHODS[method_text])}, '
              f"nfolds = {LEFT_OUT_PARTS}) after set.seed({with_seed}), effects from coef(fit, s = \"lambda.1se\"){yes}; "
              "glmnet puts every column on the same scale before shrinking (standardize = TRUE) and gives the effects "
              "in each column's own units.")
        rows = []
        for j, label in enumerate(labels):
            row = {"term": label, "estimate": float(beta[j])}
            if ratio:
                row[ratio] = _exp(float(beta[j]))
            row["kept"] = None if j == 0 else bool(beta[j] != 0)
            rows.append(row)
        rows.append({"term": "penalty chosen (lambda.1se)", "penalty": lam,
                     "error on left-out rows": float(out["cvm"][0])})
        return _new_rows_table(self, rows)

    def _step_by_step(self, step, column, using, outcome, example):
        """find_columns_that_predict(test_method="step by step"): R stats::step(direction = "both") from the model
        with every using= column (book gaps, batch D, F22). Each step and the final model's effects come from R."""
        from .checking_r import stepwise
        from .model_tools import model_call

        model, pieces = self._one_model(step, column, using, outcome)
        variables = model["variables"]
        if len(variables) < 2:
            raise SimplydataError(f"{step}() chooses among several columns: give using= at least two.\n"
                                  f"For example, {example}")
        out = stepwise(model)
        labels = list(model["labels"])
        full_names = [str(v) for v in np.atleast_1d(out["full_names"])]
        if len(full_names) != len(labels):
            raise SimplydataError("R and simplydata made different columns for this model, so the steps cannot be "
                                  "named; fit it with table.explain() first to see its terms.")
        label_of = dict(zip(full_names, labels))
        # an interaction is named as in the model's own rows ("hours : breakfast"), and said in words in the printout
        term_names = [" : ".join(term) for term in model["terms"]]
        said_as = {" : ".join(term): (f"the interaction of {_list_words(_quoted(v) for v in term)}" if len(term) > 1
                                     else f'"{term[0]}"') for term in model["terms"]}
        interactions = sum(len(term) > 1 for term in model["terms"])
        safe_terms = [str(v) for v in np.atleast_1d(out["start_terms"])]
        name_of = dict(zip(safe_terms, term_names))
        kept_terms = {str(v) for v in np.atleast_1d(out["kept"])} if out.get("kept") is not None else set()
        kept_terms &= set(safe_terms)
        steps = [str(v) for v in np.atleast_1d(out["steps"])]
        aics = [float(v) for v in np.atleast_1d(out["aic"])]
        ratio = {"yes or no": "odds ratio", "counts": "rate ratio"}.get(outcome)
        call = model_call(model, pieces)
        choose_from = (f"{len(variables)} columns to choose from" if not interactions else
                       f"{len(model['terms'])} terms to choose from ({len(variables)} columns and {interactions} "
                       f"interaction{'' if interactions == 1 else 's'})")
        print(f'Choosing the columns that predict "{column}" step by step, R stats::step(); {model["n"]} rows, '
              f"{choose_from}:")
        rows = []
        for i, (change, aic) in enumerate(zip(steps, aics)):
            if i == 0:
                print(f"  start: all columns, AIC = {aic:.2f}")
                rows.append({"step": "start", "term": "all columns", "what happened": None, "AIC": aic})
                continue
            sign, safe = change.strip()[0], change.strip()[1:].strip()
            name = name_of.get(safe, safe)
            happened = "taken out" if sign == "-" else "put back"
            said = said_as.get(name, '"' + name + '"')
            print(f"  step {i}: {'took out' if sign == '-' else 'put back'} {said}, AIC = {aic:.2f}")
            rows.append({"step": f"step {i}", "term": name, "what happened": happened, "AIC": aic})
        print("  no other step lowers the AIC, so the search stops here."
              if len(steps) > 1 else "  no step lowers the AIC, so the search stops at the start.")
        final_names = [str(v) for v in np.atleast_1d(out["names"])]
        estimate = dict(zip(final_names, (float(v) for v in np.atleast_1d(out["coef"]))))
        error = dict(zip(final_names, (float(v) for v in np.atleast_1d(out["se"]))))
        p_value = dict(zip(final_names, (float(v) for v in np.atleast_1d(out["p"]))))
        owner = list(model["owner"])
        kept_labels, dropped_labels = [], []
        for j, label in enumerate(labels):
            if j == 0:
                continue
            (kept_labels if safe_terms[owner[j]] in kept_terms else dropped_labels).append(label)
        kept_columns = [t for t, name in zip(safe_terms, term_names) if t in kept_terms]
        if dropped_labels:
            kept_words = _list_words(said_as[name_of[t]] for t in kept_columns) if kept_columns else "none"
            print(f"  kept {len(kept_columns)} of {len(safe_terms)}{' terms' if interactions else ''}: {kept_words}; "
                  "left out: " + _list_words(said_as[name_of[t]] for t in safe_terms if t not in kept_terms))
        else:
            print(f"  kept every {'term' if interactions else 'column'} ({len(safe_terms)}).")
        grouped = [v for v in variables if model["kinds"][v] == "group"]
        if grouped:
            print(f"  a text column goes in or out as one term, with all its groups: "
                  f"{_list_words(_quoted(v) for v in grouped)}")
        counted = ("AIC as R step() counts it for a straight-line model (extractAIC: n log(RSS / n) + 2 k, which "
                   "differs from AIC() by the same amount for every model of these rows, so the steps are the same)"
                   if model["kind"] == "lm" else "the usual AIC of the model (extractAIC, the same as AIC())")
        print("How: starting from the model with every column, each step takes out the column (or puts back one taken "
              f"out before) that lowers the AIC most, and the search stops when no step lowers it; {counted}.")
        print("Warning: " + STEP_WARNING)
        print(f'Method: R stats::step({call}, direction = "both") (k = 2, AIC), the same steps as MASS::stepAIC(); '
              "the effects and p-values are those of the final model (summary())"
              + (f"; {model['yes_words']}." if model.get("yes_words") else "."))
        for j, label in enumerate(labels):
            name = full_names[j]
            kept = None if j == 0 else label in kept_labels
            row = {"step": "model left", "term": label, "estimate": estimate.get(name, math.nan),
                   "standard error": error.get(name, math.nan), "p-value": p_value.get(name, math.nan)}
            if ratio:
                row[ratio] = _exp(row["estimate"]) if name in estimate else math.nan
            row["kept"] = kept
            rows.append(row)
        return _new_rows_table(self, rows)

    @friendly
    def find_group_levels_of(self, column=None, using=None, grouped_by=None, outcome="numbers", own_slope_for=None):
        """Each group's own starting level (and own slope) in a mixed model.

        table = sdata.get_example("school")
        table.find_group_levels_of("marks", using=["hours"], grouped_by="school")
        The mixed model of explain(..., grouped_by="school") gives each school its own
        starting level around the average one. This word shows each school's level (its
        distance from the average starting level, a BLUP: best linear unbiased prediction) with a
        95 % interval, and the school's own line. own_slope_for="hours" adds each school's own
        slope. The levels are shrunk towards the average and carry uncertainty: they are for
        pictures and reports, not data for a later test (Houslay & Wilson 2017); the table that
        comes back says so in its "note" column. Done by R lme4::ranef(condVar = TRUE) and
        coef() (needs R: pip install "simplydata[r]"). Other names: ranef, BLUP, random effects.
        """
        from .checking_r import group_levels
        from .model_tools import model_call

        step = "find_group_levels_of"
        example = 'with sdata.get_example("school"): table.find_group_levels_of("marks", using=["hours"], grouped_by="school")'
        self._need_name(step, "the column to explain", column, example)
        if grouped_by is None:
            raise SimplydataError(f"{step}() needs grouped_by= with the group column whose levels it shows.\n"
                                  f"For example, {example}")
        if isinstance(grouped_by, (list, tuple)):
            raise SimplydataError(f"{step}() takes one group column in grouped_by= for now (groups inside groups come "
                                  "later).")
        if outcome not in ("numbers", "yes or no", "counts"):
            self._check_choice(step, "outcome", outcome, ("numbers", "yes or no", "counts"))
        slopes = [own_slope_for] if isinstance(own_slope_for, str) else list(own_slope_for or [])
        model, pieces = self._one_model(step, column, using, outcome, grouped_by)
        for s in slopes:
            if s not in model["variables"] or model["kinds"][s] != "number":
                raise SimplydataError(f'own_slope_for="{s}" needs "{s}" in using= as a number column: each group then '
                                      "gets its own slope for it.")
        out = group_levels(model, slopes)
        groups = [str(g) for g in out["groups"]]
        names = out["names"]
        level, sd, own = out["level"], out["sd"], out["own"]
        scale = "" if outcome == "numbers" else (" (on the log-odds scale)" if outcome == "yes or no" else
                                                 " (on the log scale)")
        order = np.argsort(level[:, 0], kind="stable")
        what = 'own starting level' + (f" and own slope for {_list_words(_quoted(s) for s in slopes)}" if slopes else "")
        print(f'Each "{grouped_by}"\'s {what}, from the mixed model of "{column}" ({model["n"]} rows, {len(groups)} '
              f"groups){scale}:")
        fixed = np.asarray(out["fixed"], dtype=float)
        start = "the starting level is where every number column in using= is 0" + (
            " and every group column at its first group" if any(model["kinds"][v] == "group"
                                                                 for v in model["variables"]) else "")
        print(f"  ({start}; the average starting level is {_num(fixed[0])}. Each line: the group's distance from the "
              "average, with its 95 % interval, then the group's own value.)")
        for i in order:
            pieces_text = []
            for k, name in enumerate(names):
                lo, hi = out["low"][i, k], out["high"][i, k]
                label = "starting level" if name == "(Intercept)" else f'slope for "{name}"'
                pieces_text.append(f"{label} {level[i, k]:+.3g} (95 % interval {_num(lo)} to {_num(hi)}), own "
                                   f"{_num(own[i, k])}")
            print(f"  {groups[i]}: " + "; ".join(pieces_text))
        print(f"Note: {LEVELS_WARNING}. The table that comes back says this too, in its \"note\" column.")
        if bool(np.atleast_1d(out["singular"])[0]):
            print("Note: R calls this a singular fit (a variance of about 0, or a correlation of about 1 or -1 between "
                  "the starting levels and the slopes): the data cannot tell all these levels apart, so a simpler model "
                  "(without own_slope_for=) may be enough.")
        call = model_call(model, pieces, grouped_by)
        if slopes:
            call = call.replace("(1 | ", f"(1 + {' + '.join(_r_name(s) for s in slopes)} | ")
        print(f"Method: the mixed model R {call}, then lme4::ranef(m, condVar = TRUE) (each level with its conditional "
              "standard deviation; the 95 % interval is the level plus and minus 1.96 of them, as "
              "lattice::dotplot(ranef(m, condVar = TRUE)) draws it) and coef(m) (the group's own line).")
        rows = []
        for i in order:
            row = {"term": groups[i]}
            for k, name in enumerate(names):
                label = "starting level" if name == "(Intercept)" else f"slope for {name}"
                row.update({f"{label} (distance from the average)": float(level[i, k]),
                            f"{label} 95 % interval low": float(out["low"][i, k]),
                            f"{label} 95 % interval high": float(out["high"][i, k]),
                            f"{label} conditional standard deviation": float(sd[i, k]),
                            f"own {label}": float(own[i, k])})
            row["note"] = LEVELS_WARNING
            rows.append(row)
        return _new_rows_table(self, rows)


# statsmodels batch 2 (approved by Manish 2026-12-03, 2.0 to 2.7): the tests of a least-squares model that become
# rows of check_model_of(show="numbers"). Each row: (check, value, df, p-value, meaning). The tests that need time
# order run only with sorted_by=. Every number is the statsmodels function's own (statsmodels.stats.diagnostic).
def model_order(table, model, sorted_by):
    """The rows of the model in sorted_by= order (numbers or dates; no empty cell and no two rows alike, as the
    other sorted_by= words). Gives back (positions in the model's rows, the sorted values)."""
    if not isinstance(sorted_by, str):
        raise SimplydataError("check_model_of() needs sorted_by= as one column name in quotes, for example "
                              'table.check_model_of("sales", using=["price"], sorted_by="week").')
    table._need_columns(sorted_by)
    dtype = table._frame.schema[sorted_by]
    if not (dtype.is_numeric() or dtype.is_temporal()):
        raise SimplydataError(f'sorted_by="{sorted_by}" should hold numbers or dates (make dates first: '
                              f'table.turn_into_dates("{sorted_by}")).')
    missing = np.asarray(table._frame[sorted_by].is_null().to_numpy(), dtype=bool)[model["keep"]]
    if missing.any():
        raise SimplydataError(f'"{sorted_by}" has empty cells in the rows of the model, so the order of those rows is '
                              "not known. Fill or remove them first.")
    raw = table._frame[sorted_by].to_numpy()[model["keep"]]
    values = np.asarray(raw, dtype="datetime64[ns]" if dtype.is_temporal() else float)
    order = np.argsort(values, kind="stable")
    keys = values[order].astype("int64") if dtype.is_temporal() else values[order]
    if (np.diff(keys) == 0).any():
        raise SimplydataError(f'Some rows have the same "{sorted_by}", so the order is not clear. Summarise them '
                              "first, for example with table.find_average_of(..., for_each_group_in=...).")
    return order, raw[order]


def regression_checks(model, order=None, rows_back=None):
    """Durbin-Watson, Goldfeld-Quandt, White's specification test and the tests of a straight line, always; with an
    order (sorted_by=) also Breusch-Godfrey, the residuals' own lags, ARCH, the OLS-CUSUM and Hansen's tests, and
    the recursive CUSUM for the picture. Rows in table order unless order is given."""
    import warnings

    from statsmodels.regression.linear_model import OLS
    from statsmodels.stats import diagnostic
    from statsmodels.stats.stattools import durbin_watson

    timed = order is not None
    positions = order if timed else np.arange(model["n"])
    y = np.asarray(model["y"], dtype=float)[positions]
    X = np.asarray(model["X"], dtype=float)[positions]
    fit = OLS(y, X).fit()
    resid = np.asarray(fit.resid)
    rows, left_out, nan = [], [], math.nan
    sources = {}
    lag = rows_back

    def run(name, job):
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                rows.append((name,) + job())
        except (ValueError, IndexError, ZeroDivisionError, np.linalg.LinAlgError):
            left_out.append(name)

    run("Durbin-Watson statistic", lambda: (float(durbin_watson(resid)), nan, nan,
                                            "are next-door residuals alike? (2 means not at all, towards 0 alike, "
                                            "towards 4 opposite; no p-value)"))
    if timed:
        def breusch_godfrey():
            lm, p, _, _, store = diagnostic.acorr_breusch_godfrey(fit, nlags=lag, store=True)
            return float(lm), float(store.usedlag), float(p), (
                f"are residuals up to {store.usedlag} rows apart alike?")

        def own_lags():
            lm, p, _, _, store = diagnostic.acorr_lm(resid, nlags=lag, store=True)
            return float(lm), float(store.usedlag), float(p), (
                f"the same question from the residuals' own {store.usedlag} earlier values alone")

        run("Breusch-Godfrey test (chi-square)", breusch_godfrey)
        run("Lagrange multiplier test for autocorrelation (chi-square)", own_lags)

    def goldfeld_quandt():
        # statsmodels 0.15 het_goldfeldquandt(alternative="increasing") takes its p-value with the two degrees of
        # freedom the wrong way round (its own two-sided branch, its store.df_fval and R lmtest::gqtest() have them
        # right), which matters when the halves differ in size (an odd number of rows): F is statsmodels', the
        # p-value is F's with store.df_fval
        from scipy import stats

        f, _, _, store = diagnostic.het_goldfeldquandt(y, X, store=True)
        return float(f), float(store.df_fval[0]), float(stats.f.sf(f, *store.df_fval)), (
            "is the spread bigger in the second half of the rows?")

    run("Goldfeld-Quandt test (F)", goldfeld_quandt)
    if timed:
        def arch():
            lm, p, _, _, store = diagnostic.het_arch(resid, nlags=lag, store=True)
            return float(lm), float(store.usedlag), float(p), "does the spread come in bursts over time?"

        run("ARCH test (chi-square)", arch)

    def white():
        statistic, p, df = diagnostic.spec_white(resid, X)
        return float(statistic), float(df), float(p), "is the model's form or spread wrong?"

    def reset():
        found = diagnostic.linear_reset(fit, power=3, use_f=True)  # as R lmtest::resettest() (type = "fitted")
        return float(np.squeeze(found.fvalue)), float(found.df_num), float(found.pvalue), (
            "does a straight line fit? (adds the squares and cubes of the fitted values)")

    def harvey_collier():
        # statistics book chapter 9 (fix round): statsmodels 0.15 linear_harvey_collier() takes its t-test from index
        # 3 of the recursive residuals whatever the number of model values k, so it differs from Harvey & Collier
        # (1977) and R unless k = 3. R lmtest::harvtest() gives the test when R is there; without R, statsmodels'
        # recursive_olsresiduals() from index k on (all n - k of them) with scipy's one-sample t-test, which is
        # harvtest's own test, its size as R gives it
        from scipy import stats

        from .._r import RMissing
        from .checking_r import harvey_collier as harvtest

        meaning = "does a straight line fit? (the recursive residuals should average 0)"
        k = X.shape[1]
        try:
            out = harvtest(y, X)
            sources["Harvey-Collier"] = "R lmtest::harvtest()"
            return float(out["statistic"][0]), float(out["df"][0]), float(out["p"][0]), meaning
        except RMissing:
            pass
        except SimplydataError as error:  # R stops: too few rows for the test, as statsmodels' errors below
            raise ValueError(str(error)) from None
        recursive = np.asarray(diagnostic.recursive_olsresiduals(fit, skip=k)[3])[k:]
        found = stats.ttest_1samp(recursive, 0)
        sources["Harvey-Collier"] = ("statsmodels recursive_olsresiduals() from row k on, with scipy ttest_1samp(), as "
                                     "R lmtest::harvtest()")
        return abs(float(found.statistic)), float(len(recursive) - 1), float(found.pvalue), meaning

    def rainbow():
        f, p = diagnostic.linear_rainbow(fit)
        return float(f), nan, float(p), "does a straight line fit? (the middle half of the rows against all of them)"

    def linear_lm():
        lm, p, _ = diagnostic.linear_lm(resid, X)
        return float(lm), nan, float(p), "does a straight line fit? (adds the squares of the columns)"

    run("White's specification test (chi-square)", white)
    run("RESET test (F)", reset)
    run("Harvey-Collier test (t)", harvey_collier)
    run("Rainbow test (F)", rainbow)
    run("Lagrange multiplier test of linearity (chi-square)", linear_lm)
    cusum = None
    if timed:
        def ols_cusum():
            statistic, p, _ = diagnostic.breaks_cusumolsresid(resid, ddof=X.shape[1])
            return float(statistic), nan, float(p), "do the effects stay the same over time?"

        def hansen():
            statistic, _ = diagnostic.breaks_hansen(fit)
            return float(statistic), float(X.shape[1] + 1), nan, (
                "do the effects and the spread stay the same over time? (statsmodels gives no p-value; compare with "
                "Hansen's 1992 table for this many values)")

        run("OLS-CUSUM test (sup |B|)", ols_cusum)
        run("Hansen's test (L)", hansen)
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                found = diagnostic.recursive_olsresiduals(fit)
            # rcusum starts one row before rcusumci (at the first row the start fits exactly)
            cusum = dict(cusum=np.asarray(found[5])[1:], bounds=np.asarray(found[6]), skip=X.shape[1])
        except (ValueError, np.linalg.LinAlgError):
            left_out.append("recursive CUSUM")
    return dict(rows=rows, left_out=left_out, cusum=cusum, sources=sources)


ORDER_TESTS = ("Goldfeld-Quandt test (F)", "Harvey-Collier test (t)", "Rainbow test (F)")


def print_regression_checks(found, sorted_by):
    """Under the pictures: only the further checks that flag a problem (p below 0.05) are named."""
    rows = found["rows"]
    flagged = [r for r in rows if not math.isnan(r[3]) and r[3] < 0.05]
    order = f'rows in "{sorted_by}" order' if sorted_by else "rows in table order; sorted_by= adds the tests of time order"
    if flagged:
        print(f"Further checks ({order}) that flag a problem (p below 0.05); show=\"numbers\" gives all {len(rows)}:")
        for check, value, _, p, meaning in flagged:
            print(f"  {check}: {meaning} {_p_clause(p, 'all were fine')}.")
        # statistics book chapter 9: these three read the rows in table order, so a table sorted by group (the
        # schools of "school") can make them flag a problem that is not in the model's form
        in_order = [r[0].rsplit(" (", 1)[0] for r in flagged if r[0] in ORDER_TESTS]
        if in_order and not sorted_by:
            one = len(in_order) == 1
            print(f"Note: the {_list_words(in_order)} {'reads' if one else 'read'} the rows in table order, so "
                  f"{'its' if one else 'their'} answer can change when the table is sorted another way. If the "
                  "table is sorted by group or by time, a flag may come from that order, not from the model's form. "
                  "If the table is sorted by group, a flag can mean the rows of a group are alike: use grouped_by= "
                  "(or robust_errors=). The RESET test, White's tests and the Lagrange multiplier test of linearity do not depend on "
                  "the order of the rows.")
    else:
        print(f"None of the {len(rows)} further checks ({order}) flags a problem (p below 0.05); show=\"numbers\" "
              "gives them, with the Durbin-Watson statistic.")
    if found["left_out"]:
        print(f"Note: {_list_words(found['left_out'])} left out: too few rows for {'it' if len(found['left_out']) == 1 else 'them'}.")
    harvey = found.get("sources", {}).get("Harvey-Collier")
    print("Further checks: statsmodels.stats.diagnostic (durbin_watson, het_goldfeldquandt, spec_white, linear_reset, "
          "linear_rainbow, linear_lm" + (", acorr_breusch_godfrey, acorr_lm, het_arch, breaks_cusumolsresid, "
                                         "breaks_hansen and recursive_olsresiduals)" if sorted_by else ")")
          + "; R lmtest gives the same numbers for most of them."
          + (f" The Harvey-Collier test: {harvey} (linear_harvey_collier() of statsmodels 0.15 leaves out the "
             "first 3 residuals, which is the same test only when the model has 3 values)." if harvey else ""))


def cusum_chart(found, sorted_by, times):
    """The recursive CUSUM picture: the line should stay between the 95 % bounds (statsmodels
    recursive_olsresiduals)."""
    import pandas as pd

    from ..chart import chart as make_chart

    data = found["cusum"]
    x = list(times[data["skip"]:])
    count = len(data["cusum"])
    frame = pd.DataFrame({sorted_by: x * 3,
                          "recursive CUSUM": np.concatenate([data["cusum"], data["bounds"][0], data["bounds"][1]]),
                          "line": ["CUSUM"] * count + ["lower 95 % bound"] * count + ["upper 95 % bound"] * count})
    return (make_chart(frame).draw_lines(x=sorted_by, y="recursive CUSUM", colour="line")
            .write_title_on_top("Recursive CUSUM"))


def _ardl_search_limit(n):
    """statsmodels' own largest rows back when it chooses (VAR.fit, adfuller): round(12 (n / 100) ^ (1 / 4))."""
    return int(round(12 * (n / 100.0) ** 0.25))


def explain_over_time(words, column, using, sorted_by, rows_back, show):
    """explain(column, using=, sorted_by=, rows_back=): the autoregressive distributed lag model, statsmodels
    ARDL(column, rows_back, using, rows_back) with its defaults (a constant), the rows in sorted_by order
    (statsmodels batch 3, approved by Manish 2026-12-03, 3.6). rows_back="automatic": ardl_select_order(ic="aic"),
    up to statsmodels' own round(12 (n / 100) ^ (1 / 4)) rows back. show="long run": the error-correction form,
    statsmodels UECM of the same orders, its long-run relation (ci_params) and the bounds test (case 3: a constant,
    no trend)."""
    import pandas as pd
    from statsmodels.tsa.api import ARDL, UECM
    from statsmodels.tsa.ardl import ardl_select_order

    from .._time_axis import need_filled, need_regular, series_of

    example = 'table.explain("signal", using=["vibration"], sorted_by="time", rows_back=2)'
    if show not in (None, "long run"):
        raise SimplydataError('With sorted_by= and rows_back=, show= is "long run" (the error-correction form and the '
                              f'bounds test), or left out.\nFor example:  {example[:-1]}, show="long run")')
    using = [using] if isinstance(using, str) else list(using) if isinstance(using, (list, tuple)) else None
    if not using or not all(isinstance(c, str) for c in using) or column in using:
        raise SimplydataError(f"using= names the other columns whose past helps explain {column}.\nFor example:  "
                              f"{example}")
    if isinstance(rows_back, str) and rows_back.strip().lower() in ("automatic", "auto"):
        rows_back = "automatic"
    elif isinstance(rows_back, bool) or not isinstance(rows_back, (int, np.integer)) or rows_back < 1:
        raise SimplydataError('rows_back= is a whole number of rows (at least 1), or "automatic" (chosen by AIC).\n'
                              f"For example:  {example}")
    blocks = {}
    for name in [column, *using]:
        one = series_of(words, name, sorted_by, None, "explain", example)[0]
        need_filled(one, name, "explain", sorted_by)
        need_regular(one, "explain", sorted_by)
        blocks[name] = np.asarray(one.values, dtype=float)
    frame = pd.DataFrame(blocks)
    y, x = frame[column], frame[using]
    n = len(frame)
    if rows_back == "automatic":
        limit = _ardl_search_limit(n)
        found = ardl_select_order(y, limit, x, limit, ic="aic")
        model = found.model
        lags = max(found.ar_lags) if found.ar_lags else 0
        orders = {c: max(found.dl_lags[c]) if found.dl_lags.get(c) else None for c in using}
        print(f"AIC chose {lags} rows back of {_quoted(column)} and "
              + ", ".join(f"{o} of {_quoted(c)}" if o is not None else f"none of {_quoted(c)}"
                          for c, o in orders.items())
              + f" (statsmodels ardl_select_order(ic=\"aic\"), up to {limit} rows back)."
              + (f" {limit} is the most it searched, so the best may lie further back; give rows_back= yourself to "
                 "check more." if limit in (lags, *orders.values()) else ""))
    else:
        lags, orders = int(rows_back), {c: int(rows_back) for c in using}
        model = ARDL(y, lags, x, orders)
    if show == "long run":
        if lags < 1:
            raise SimplydataError(f'show="long run" needs at least 1 row back of {_quoted(column)}.')
        try:
            fit = UECM.from_ardl(model).fit()  # statsmodels' own error-correction form of the same ARDL model
        except ValueError as said:
            raise SimplydataError(f'show="long run" needs each column at least 1 row back; statsmodels UECM says: '
                                  f"{said}") from None
        params, bse, pvalues = fit.ci_params, fit.ci_bse, fit.ci_pvalues
        ends = fit.ci_conf_int()
        rows = []
        for term in params.index:
            rows.append({"term": f"{term} (long-run relation)", "estimate": float(params[term]),
                         "95 % CI low": float(ends.loc[term].iloc[0]), "95 % CI high": float(ends.loc[term].iloc[1]),
                         "standard error": float(bse[term]), "statistic name": None, "statistic": math.nan,
                         "degrees of freedom": math.nan, "p-value": float(pvalues[term])})
        bounds = fit.bounds_test(case=3)
        for which, p in (("if every column is steady", bounds.pvalue["lower"]),
                         ("if every column wanders", bounds.pvalue["upper"])):
            rows.append({"term": f"bounds test, {which}", "estimate": math.nan, "95 % CI low": math.nan,
                         "95 % CI high": math.nan, "standard error": math.nan, "statistic name": "F",
                         "statistic": float(bounds.statistic), "degrees of freedom": math.nan, "p-value": float(p)})
        effects = ", ".join(f"{_num(-float(params[c]))} for each 1 of {_quoted(c)}" for c in using)
        print(f"In the long run {_quoted(column)} moves by {effects} (statsmodels UECM ci_params: the relation "
              f"{column} + ({_num(float(params[using[0]]))}) {using[0]}{' + ...' if len(using) > 1 else ''} + "
              f"({_num(float(params['const']))}) stays steady, so each effect is minus its number in the table).")
        lower, upper = (float(bounds.pvalue[k]) for k in ("lower", "upper"))
        print(f"Bounds test of a long-run link (Pesaran, Shin and Smith): F = {_num(float(bounds.statistic))}, "
              f"{_p_shown(lower)} if every column is steady and {_p_shown(upper)} if every column wanders; "
              + ("a small p-value in both says there is a long-run link." if upper < 0.05 else
                 "no clear long-run link in both cases." if lower >= 0.05 else
                 "the answer depends on whether the columns wander."))
        print("Method: statsmodels UECM (the error-correction form of the ARDL model, the same rows back) with its "
              "long-run relation ci_params, ci_bse and ci_pvalues, and bounds_test(case=3) (a constant, no trend).")
    else:
        fit = model.fit()
        ends = fit.conf_int()
        rows = [{"term": str(term), "estimate": float(fit.params[term]), "95 % CI low": float(ends.loc[term, 0]),
                 "95 % CI high": float(ends.loc[term, 1]), "standard error": float(fit.bse[term]),
                 "statistic name": "t", "statistic": float(fit.tvalues[term]), "degrees of freedom": float(fit.df_resid),
                 "p-value": float(fit.pvalues[term])} for term in fit.params.index]
        print(f"Explaining {_quoted(column)} from its own last {lags} rows and "
              + ", ".join(f"{_quoted(c)} now and its last {o} rows" if o is not None else f"not {_quoted(c)}"
                          for c, o in orders.items())
              + f", in order of {sorted_by} ({int(fit.nobs)} rows used): an autoregressive distributed lag model. "
              "Each term is named as statsmodels names it: signal.L1 is signal one row back.".replace(
                  "signal.L1 is signal", f"{column}.L1 is {column}"))
        order_words = list(orders.values()) if len(orders) > 1 else orders[using[0]]
        print(f"Method: statsmodels ARDL({column}, {lags}, {', '.join(using)}, {order_words}) with a constant, least "
              "squares; 95 % intervals and t-tests for each effect. show=\"long run\" gives the long-run effects.")
    keys = list(dict.fromkeys(k for r in rows for k in r))
    return words._new_table(nw.from_dict({k: [r.get(k) for r in rows] for k in keys},
                                         backend=words._frame.implementation))
