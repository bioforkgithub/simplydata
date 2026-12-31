"""Equivalence and non-inferiority (same_within=): two one-sided tests, from statsmodels.

simplydata only prepares the data and words the answer; every number comes from statsmodels or SciPy:

* two groups: statsmodels ttost_ind(usevar="unequal") (Welch, the R TOSTER::t_TOST() default;
  statsmodels' own default is the pooled test), with the 90 % interval from SciPy ttest_ind;
* matched rows: statsmodels ttost_paired, interval from SciPy ttest_rel;
* one column against a value: statsmodels DescrStatsW.ttost_mean, interval from ttest_1samp;
* non-inferiority (same_within= with not_lower= or not_higher=): one one-sided test against the margin,
  statsmodels CompareMeans.ttest_ind(value=-margin, alternative="larger"), as R
  t.test(mu = -margin, alternative = "greater"). It is one half of TOSTER::t_TOST() with its default
  hypothesis = "EQU"; hypothesis = "MET" asks the opposite, whether the difference lies beyond the margin.

The answer is always one of three: the same within the margin, different, or the data cannot tell
(the wording rule after a large p-value: never "no difference").
"""

from __future__ import annotations

import numpy as np

from .._errors import SimplydataError


def margin(step, same_within):
    """same_within=5 -> (-5, 5); same_within=[-3, 5] -> (-3, 5)."""
    example = f"table.{step}(..., same_within=5)   (or same_within=[-3, 5] for a lopsided margin)"
    if isinstance(same_within, bool):
        raise SimplydataError(f"same_within= needs a number in the data's units.\nFor example, {example}")
    if isinstance(same_within, (int, float, np.integer, np.floating)):
        if same_within <= 0:
            raise SimplydataError(f"same_within= needs a number above 0 (the biggest difference that does not "
                                  f"matter).\nFor example, {example}")
        return -float(same_within), float(same_within)
    if isinstance(same_within, (list, tuple)) and len(same_within) == 2 and all(
            isinstance(v, (int, float, np.integer, np.floating)) and not isinstance(v, bool) for v in same_within):
        low, high = (float(v) for v in same_within)
        if not low < 0 < high:
            raise SimplydataError(f"same_within=[low, high] needs low below 0 and high above 0, such as [-3, 5].\n"
                                  f"For example, {example}")
        return low, high
    raise SimplydataError(f"same_within= needs a number, or two numbers [low, high].\nFor example, {example}")


def tost(kind, data, low, high):
    """Two one-sided tests. kind "two groups" (data = (a, b), a minus b), "paired" (data = (after, before),
    after minus before) or "one sample" (data = (x,), x minus 0; shift x first for another value).
    Gives back {difference, p_low, p_high, p, ci90, ci95, df}."""
    from scipy import stats
    from statsmodels.stats.weightstats import DescrStatsW, ttost_ind, ttost_paired

    if kind == "two groups":
        a, b = data
        p, lower, upper = ttost_ind(a, b, low, high, usevar="unequal")
        usual = stats.ttest_ind(a, b, equal_var=False)
        difference = float(np.mean(a) - np.mean(b))
    elif kind == "paired":
        after, before = data
        p, lower, upper = ttost_paired(after, before, low, high)
        usual = stats.ttest_rel(after, before)
        difference = float(np.mean(np.asarray(after) - np.asarray(before)))
    else:
        (x,) = data
        p, lower, upper = DescrStatsW(x).ttost_mean(low, high)
        usual = stats.ttest_1samp(x, 0)
        difference = float(np.mean(x))
    ci90, ci95 = usual.confidence_interval(0.90), usual.confidence_interval(0.95)
    return {"difference": difference, "p_low": float(lower[1]), "p_high": float(upper[1]), "p": float(p),
            "ci90": (float(ci90.low), float(ci90.high)), "ci95": (float(ci95.low), float(ci95.high)),
            "p_usual": float(usual.pvalue), "df": float(lower[2])}


def non_inferior(kind, data, edge, toward):
    """One one-sided test that the difference is above edge (toward="higher") or below it ("lower").
    Same data conventions as tost(). Gives back {difference, p, ci (one-sided 95 %), df}."""
    from scipy import stats

    alternative = "greater" if toward == "higher" else "less"
    if kind == "two groups":
        from statsmodels.stats.weightstats import CompareMeans, DescrStatsW

        a, b = data
        compare = CompareMeans(DescrStatsW(np.asarray(a, dtype=float)), DescrStatsW(np.asarray(b, dtype=float)))
        side = "larger" if toward == "higher" else "smaller"
        _, p, df = compare.ttest_ind(alternative=side, usevar="unequal", value=edge)
        ci = compare.tconfint_diff(alpha=0.05, alternative=side, usevar="unequal")
        return {"difference": float(np.mean(a) - np.mean(b)), "p": float(p), "ci": (float(ci[0]), float(ci[1])),
                "df": float(df)}
    if kind == "paired":
        after, before = data
        result = stats.ttest_1samp(np.asarray(after) - np.asarray(before), edge, alternative=alternative)
        difference = float(np.mean(np.asarray(after) - np.asarray(before)))
    else:
        (x,) = data
        result = stats.ttest_1samp(x, edge, alternative=alternative)
        difference = float(np.mean(x))
    ci = result.confidence_interval(0.95)
    return {"difference": difference, "p": float(result.pvalue), "ci": (float(ci.low), float(ci.high)),
            "df": float(result.df)}


def say(result, low, high, unit_words, names, method, if_far):
    """The three-answer sentences for an equivalence test; returns (lines, verdict)."""
    from .stat_tests import _interval_words, _num
    from .summaries import _p_sentence, _p_shown

    lo90, hi90 = result["ci90"]
    lo95, hi95 = result["ci95"]
    span = f"{low:g} to {high:g}"
    within = f"{high:g}" if low == -high else span
    if np.isnan(result["p"]):  # statsmodels gives nan (every value in a group the same): never a verdict from it
        verdict = "the data cannot tell"
        answer = ("but the test cannot be worked out with these numbers (its p-value is NaN, for example when every "
                  "value in a group is the same), so it gives no answer about the margin")
    elif result["p"] < 0.05:
        verdict = "the same within the margin"
        answer = f"so {names} are the same within {within} {unit_words}".rstrip()
    elif lo95 > 0 or hi95 < 0:
        verdict = "different"
        answer = (f"and the 95 % interval, {_interval_words(lo95, hi95)}, leaves out 0, so {names} differ, "
                  "and by an amount the margin may not allow")
    else:
        verdict = "the data cannot tell"
        answer = (f"so the data cannot tell whether {names} are the same within {within}: values from "
                  f"{_num(lo95)} to {_num(hi95)} fit the data (95 % CI). More data would narrow the interval")
    inside = "lies inside" if low < lo90 and hi90 < high else "does not lie inside"
    first = (f"The difference is {_num(result['difference'])}; the 90 % confidence interval, {_num(lo90)} to "
             f"{_num(hi90)}, {inside} {span}, {answer}.")
    second = _p_sentence(result["p"], if_far, "a difference this far inside the margin or further",
                         "that they differ by more than the margin")
    third = (f"Method: two one-sided tests (TOST, {method}); the larger of the two p-values counts ("
             f"{_p_shown(result['p_low'])} against {low:g}, {_p_shown(result['p_high'])} against {high:g}). "
             "The 90 % interval goes with the two 5 % tests.")
    return [first, second, third], verdict


def percent_tost(hits, n, percent, low, high, by):
    """compare_percent_to(same_within=) (statsmodels batch 6, 6.1): is one percent the same as percent= within the
    margin, in percentage points? by="exact": statsmodels binom_tost (two one-sided exact binomial tests), with the
    exact Clopper-Pearson intervals that go with them (SciPy binomtest proportion_ci); by="formula": statsmodels
    proportions_ztost(prop_var="limits"), each one-sided z-test with the variance at its own margin (the score test, as
    R prop.test(correct = FALSE) at each margin), with the Wilson intervals that go with score tests (statsmodels
    proportion_confint(method="wilson")). Gives back the dict say() reads, in percentage points."""
    from scipy import stats
    from statsmodels.stats.proportion import binom_tost, proportion_confint, proportions_ztost

    lo, hi = (percent + low) / 100.0, (percent + high) / 100.0
    if by == "exact":
        p, p_low, p_high = (float(v) for v in binom_tost(hits, n, lo, hi))
        found = stats.binomtest(hits, n)
        ci90 = found.proportion_ci(confidence_level=0.90, method="exact")
        ci95 = found.proportion_ci(confidence_level=0.95, method="exact")
        ci90, ci95 = (ci90.low, ci90.high), (ci95.low, ci95.high)
    else:
        p, (_, p_low), (_, p_high) = proportions_ztost(hits, n, lo, hi, prop_var="limits")
        p, p_low, p_high = float(p), float(p_low), float(p_high)
        ci90 = proportion_confint(hits, n, alpha=0.10, method="wilson")
        ci95 = proportion_confint(hits, n, alpha=0.05, method="wilson")
    shift = [(float(a) * 100 - percent, float(b) * 100 - percent) for a, b in (ci90, ci95)]
    return {"difference": hits / n * 100 - percent, "p_low": p_low, "p_high": p_high, "p": p,
            "ci90": shift[0], "ci95": shift[1]}


def several(arrays, psi, use_var, spreads=False):
    """same_within= with 3 or more groups (statsmodels batch 6, 6.4): Wellek's equivalence test of several averages,
    statsmodels equivalence_oneway(margin_type="wellek") on the Welch ANOVA (use_var="unequal", the default of
    compare_averages_of) or the usual one (use_var="equal"); spreads=True: of several spreads, statsmodels
    equivalence_scale_oneway (its defaults: the absolute distances from each group's median, Brown-Forsythe's ANOVA),
    which takes its margin as Cohen's f squared, so Wellek's psi is turned into it by statsmodels wellek_to_f2.
    Gives back the statsmodels result."""
    import warnings

    from statsmodels.stats.oneway import equivalence_oneway, equivalence_scale_oneway, wellek_to_f2

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        if spreads:
            return equivalence_scale_oneway([np.asarray(a, dtype=float) for a in arrays],
                                            float(wellek_to_f2(psi, len(arrays))))
        return equivalence_oneway([np.asarray(a, dtype=float) for a in arrays], psi, use_var=use_var,
                                  margin_type="wellek")


def say_several(result, psi, what, method):
    """The sentences of Wellek's test of several groups: (lines, verdict). Never "no difference": a large p-value
    says the data cannot tell."""
    from .stat_tests import _num, _whole
    from .summaries import _p_sentence

    p = float(result.pvalue)
    df1, df2 = (float(v) for v in result.df)
    if np.isnan(p):
        verdict, answer = "the data cannot tell", "the test cannot be worked out with these numbers (its p-value is NaN)"
    elif p < 0.05:
        verdict, answer = "the same within the margin", f"so the {what} are the same within Wellek's psi = {psi:g}"
    else:
        verdict, answer = ("the data cannot tell", f"so the data cannot tell whether the {what} are the same within "
                                                  f"Wellek's psi = {psi:g}; more data would tell more")
    first = (f"{result.type_effectsize.replace('_', ' ')} is {_num(float(result.effectsize))} (it must be below "
             f"{_num(float(result.crit_es))} for the 5 % test to call them the same), {answer}.")
    second = _p_sentence(p, f"the {what} truly differed by Wellek's psi = {psi:g} or more",
                         f"{what} this close", f"that the {what} differ by more than the margin")
    third = (f"Method: Wellek's equivalence test ({method}): the F statistic, {_num(float(result.statistic))} with df = "
             f"{_whole(df1)} and {_num(df2)}, against the noncentral F at the margin.")
    return [first, second, third], verdict
