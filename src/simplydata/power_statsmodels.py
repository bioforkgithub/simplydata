"""Power for statsmodels batch 6 (approved by Manish 2026-12-03): equivalence, power and rates.

Every number comes from a statsmodels power function; simplydata checks the inputs and words the answer:

* for_test="compare_percent_to", percents=[50], same_within=10 (6.2): the equivalence test of one percent, exact
  (statsmodels power_binom_tost) or, with test_method="z", by the normal approximation (power_ztost_prop);
* for_test="compare_rates", rates=[0.3, 0.2], time=1 (6.3): two rates, the ratio test (power_poisson_ratio_2indep),
  with same_within= its equivalence (power_equivalence_poisson_2indep), with outcome="counts that vary a lot",
  extra_spread= the negative binomial (power_negbin_ratio_2indep, power_equivalence_neginb_2indep); rates=[0.3],
  difference=0.1 the test of the difference of the rates (power_poisson_diff_2indep);
* for_test="compare_averages", groups=3, same_within=0.5 (6.4): Wellek's equivalence test of several averages
  (power_equivalence_oneway, margin_type="wellek");
* test_method="cohen's h" (two percents) and "z" (averages with a known spread) (6.5): statsmodels NormalIndPower,
  as R pwr.2p.test() and pwr.norm.test().

statsmodels has no solver for the first four (only power at a given number), so find_how_many_needed asks the
power function at each whole number of values per group in turn (STEP values at a time, up to STEP_LIMIT) and gives
the first that reaches the power wanted; NormalIndPower has its own solve_power.
"""

from __future__ import annotations

import math
import warnings

import numpy as np

from ._errors import SimplydataError, choice_error

STEP = 10000             # whole numbers of values per group asked of a power function at a time
STEP_LIMIT = 1_000_000   # size guard: the most values per group asked of a power function that has no solver
RATE_OUTCOMES = ("counts", "counts that vary a lot")


def _num(x):
    from .power import _num as num

    return num(x)


def _quiet(call):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")  # "no overlap, power is zero" for the smallest numbers
        with np.errstate(all="ignore"):
            return call()


def _significance(step, significance):
    from .power import _number

    alpha = _number(step, "significance", significance, "significance=0.05")
    if not 0 < alpha < 1:
        raise SimplydataError(f"{step}() needs significance= between 0 and 1, for example 0.05.")
    return alpha


def smallest_reaching(step, power_of, target, words):
    """The smallest whole number of values per group whose power reaches target: the parent's power function asked
    at 1, 2, 3 ... (STEP numbers at a time, up to STEP_LIMIT, the size guard)."""
    for first in range(1, STEP_LIMIT + 1, STEP):
        sizes = np.arange(first, min(first + STEP, STEP_LIMIT + 1), dtype=float)
        powers = np.asarray(_quiet(lambda: power_of(sizes)), dtype=float)
        hit = np.nonzero(powers >= target)[0]
        if hit.size:
            return int(sizes[hit[0]])
    raise SimplydataError(f"{words} needs more than {STEP_LIMIT:,} values in each group (the most simplydata asks "
                          "the power function about). Check the numbers, or plan with a wider margin or a bigger "
                          "difference.")


def _one(step, power_of, n):
    return float(np.asarray(_quiet(lambda: power_of(np.array([float(n)]))), dtype=float)[0])


# ---------------------------------------------------------------------------- 6.2 one percent, equivalence
def percent_plan(step, percents, same_within, difference, significance, test_method, sides):
    from statsmodels.stats.proportion import power_binom_tost, power_ztost_prop

    from .table.equivalence import margin

    example = 'sdata.find_how_many_needed(for_test="compare_percent_to", percents=[50], same_within=10)'
    if same_within is None:
        raise SimplydataError('for_test="compare_percent_to" plans the equivalence test of one percent here: give '
                              f"same_within= (the margin, in percentage points).\nFor example, {example}")
    if test_method not in (None, "z"):
        raise choice_error(step, "test_method", test_method, ["z"])
    if sides != 2:
        raise SimplydataError("same_within= asks whether the percent is the same within the margin, both ways (two "
                              f"one-sided tests); leave out sides=.\nFor example, {example}")
    if (not isinstance(percents, (list, tuple)) or len(percents) != 1 or isinstance(percents[0], bool)
            or not isinstance(percents[0], (int, float)) or not 0 < percents[0] < 100):
        raise SimplydataError(f"{step}() needs percents= as one percent between 0 and 100, the percent you compare "
                              f"with (percent= of compare_percent_to).\nFor example, {example}")
    percent = float(percents[0])
    low, high = margin(step, same_within)
    if not (0 < percent + low and percent + high < 100):
        raise SimplydataError(f"same_within= reaches outside 0 to 100 %: {percent:g} % {low:+g} to {high:+g} percentage "
                              f"points. Give a smaller margin.\nFor example, {example}")
    if difference is None:
        difference = 0.0
    elif isinstance(difference, bool) or not isinstance(difference, (int, float)) or not math.isfinite(difference):
        raise SimplydataError(f"difference= is the true difference you expect, in percentage points, for example "
                              f"difference=2.\nFor example, {example}")
    if not low < difference < high:
        raise SimplydataError("difference= (the true difference you expect) must lie inside the margin.")
    alpha = _significance(step, significance)
    lo, hi, p_alt = (percent + low) / 100, (percent + high) / 100, (percent + difference) / 100
    exact = test_method is None
    if exact:
        def power_of(n):
            return power_binom_tost(lo, hi, n, p_alt=p_alt, alpha=alpha)
        function, method = "statsmodels power_binom_tost()", "power of two one-sided exact binomial tests"
    else:
        def power_of(n):
            return power_ztost_prop(lo, hi, n, p_alt, alpha=alpha)[0]
        function, method = "statsmodels power_ztost_prop()", "power of two one-sided z-tests"
    words = (f"that the percent lies within {percent + low:g} % to {percent + high:g} % (when it is truly "
             f"{percent + difference:g} %)", f"two one-sided {'exact binomial tests' if exact else 'z-tests'} at {_num(alpha)}")
    notes = ["Note: the power of a test on counts goes up and down a little with the number of values (a saw-tooth), "
             "so a few more values can give a little less power; find_chance_of_finding() gives the power at any "
             "number."]
    row = {"test": "compare_percent_to", "method": method, "function": function, "percent": percent,
           "difference": difference, "margin low": low, "margin high": high, "significance": alpha}
    return {"power": power_of, "words": words, "row": row, "notes": notes, "method": f"{method}, {function}",
            "unit": "values", "k": 1}


# ---------------------------------------------------------------------------- 6.3 two rates
def rate_plan(step, rates, time, outcome, extra_spread, same_within, difference, significance, sides):
    from statsmodels.stats import rates as sm_rates

    example = 'sdata.find_how_many_needed(for_test="compare_rates", rates=[0.3, 0.2], time=1)'

    def number(value, what):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
            raise SimplydataError(f"{step}() needs {what} as a number above 0.\nFor example, {example}")
        return float(value)

    if not isinstance(rates, (list, tuple)) or len(rates) not in (1, 2):
        raise SimplydataError(f"{step}() needs rates= as the two rates you expect (events per unit of time), for "
                              f"example rates=[0.3, 0.2].\nFor example, {example}")
    first = number(rates[0], "each of rates=")
    if len(rates) == 2:
        if difference is not None:
            raise SimplydataError("rates= with two rates already gives the difference; for the test of the difference "
                                  "of the rates give one rate and difference=, for example rates=[0.3], "
                                  "difference=0.1 (the second rate is then 0.2).")
        second = number(rates[1], "each of rates=")
    else:
        if difference is None:
            raise SimplydataError(f"{step}() needs two rates, rates=[0.3, 0.2], or one rate and difference= (the test "
                                  "of the difference of the rates), rates=[0.3], difference=0.1.")
        if isinstance(difference, bool) or not isinstance(difference, (int, float)) or not math.isfinite(difference):
            raise SimplydataError("difference= is the first rate minus the second, for example difference=0.1.")
        second = first - float(difference)
        if second <= 0:
            raise SimplydataError(f"rates=[{first:g}], difference={difference:g} makes the second rate {second:g}; it "
                                  "must be above 0.")
    counts = "counts" if outcome in (None, "numbers") else outcome
    if counts not in RATE_OUTCOMES:
        raise choice_error(step, "outcome", outcome, list(RATE_OUTCOMES))
    if counts == "counts that vary a lot":
        if extra_spread is None:
            raise SimplydataError('outcome="counts that vary a lot" (negative binomial) needs extra_spread=, how much '
                                  "more the counts vary than Poisson counts (the dispersion: the variance is the "
                                  "average plus extra_spread times the average squared), for example extra_spread=0.5.")
        spread = number(extra_spread, "extra_spread=")
    elif extra_spread is not None:
        raise SimplydataError('extra_spread= is the extra spread of counts that vary a lot; give outcome="counts that '
                              'vary a lot" too, for example outcome="counts that vary a lot", extra_spread=0.5.\n'
                              f'For example, sdata.{step}(for_test="compare_rates", rates={list(rates)!r}, '
                              'outcome="counts that vary a lot", extra_spread=0.5)')
    else:
        spread = None
    exposure = 1.0 if time is None else number(time, "time= (the time each value is followed)")
    alpha = _significance(step, significance)
    alternative = "two-sided" if sides == 2 else ("larger" if first > second else "smaller")
    if first == second and same_within is None:
        raise SimplydataError("The two rates are the same, so there is no difference to find.")
    if difference is not None:
        if same_within is not None or spread is not None or time is not None:
            raise SimplydataError("The test of the difference of two rates (statsmodels power_poisson_diff_2indep) "
                                  "takes Poisson counts in one unit of time each: leave out same_within=, time= and "
                                  "outcome=\"counts that vary a lot\".")

        def power_of(n):
            return sm_rates.power_poisson_diff_2indep(first, second, n, alpha=alpha, alternative=alternative,
                                                      return_results=False)
        function, method = "statsmodels power_poisson_diff_2indep()", "power for the difference of two rates (score)"
        what = f"a difference of {_num(first - second)} between the rates {_num(first)} and {_num(second)}"
    elif same_within is not None:
        from .table.risk_words import ratio_margin

        if sides != 2:
            raise SimplydataError("same_within= asks whether the rates are the same within the margin, both ways; "
                                  "leave out sides=.")
        low, high = ratio_margin("compare_rates", same_within)
        if not low < first / second < high:
            raise SimplydataError("The rate ratio you expect (the first rate over the second) must lie inside the "
                                  "margin of same_within=.")
        if spread is None:
            def power_of(n):
                return sm_rates.power_equivalence_poisson_2indep(first, second, n, low, high, exposure=exposure,
                                                                 alpha=alpha)
            function = "statsmodels power_equivalence_poisson_2indep()"
        else:
            def power_of(n):
                return sm_rates.power_equivalence_neginb_2indep(first, second, n, low, high, exposure=exposure,
                                                                alpha=alpha, dispersion=spread)
            function = "statsmodels power_equivalence_neginb_2indep()"
        method = "power of two one-sided tests of a rate ratio"
        what = (f"that the rate ratio lies within {low:g} to {high:g} (when the rates are {_num(first)} and "
                f"{_num(second)})")
    else:
        if spread is None:
            def power_of(n):
                return sm_rates.power_poisson_ratio_2indep(first, second, n, exposure=exposure, value=1, alpha=alpha,
                                                           alternative=alternative, return_results=False)
            function = "statsmodels power_poisson_ratio_2indep()"
        else:
            def power_of(n):
                return sm_rates.power_negbin_ratio_2indep(first, second, n, exposure=exposure, value=1, alpha=alpha,
                                                          dispersion=spread, alternative=alternative,
                                                          return_results=False)
            function = "statsmodels power_negbin_ratio_2indep()"
        method = "power for the ratio of two rates"
        what = f"a rate ratio of {_num(first / second)} (the rates {_num(first)} and {_num(second)})"
    kind = f"negative binomial counts, extra spread {_num(spread)}" if spread is not None else "Poisson counts"
    test_words = ("two one-sided tests" if same_within is not None else
                  f"a {'two' if sides == 2 else 'one'}-sided test") + f" at {_num(alpha)} ({kind})"
    row = {"test": "compare_rates", "outcome": counts, "method": method, "function": function, "rate 1": first,
           "rate 2": second, "time": exposure}
    if spread is not None:
        row["extra spread"] = spread
    if same_within is not None:
        row.update({"margin low": low, "margin high": high})
    else:
        row["sides"] = sides
    row["significance"] = alpha
    if difference is not None:
        notes = []
    elif time is None:
        notes = ["Note: each value is followed for time=1 unit of time (the unit of the rates); give time= for another."]
    else:
        notes = [f"Note: each value is followed for time={_num(exposure)} "
                 f"{'unit' if exposure == 1 else 'units'} of time (the unit of the rates)."]
    if spread is not None:
        notes.append("Note: extra_spread= is the negative binomial's alpha (statsmodels' dispersion): 1 divided by the "
                     "theta that R's MASS::glm.nb() gives. 0 would mean Poisson counts.")
    return {"power": power_of, "words": (what, test_words), "row": row, "notes": notes,
            "method": f"{method}, {function}", "unit": "values", "k": 2}


# ---------------------------------------------------------------------------- 6.4 several averages, equivalence
def oneway_plan(step, groups, same_within, effect_size, significance, sides):
    from statsmodels.stats.oneway import f2_to_wellek, power_equivalence_oneway

    example = 'sdata.find_how_many_needed(for_test="compare_averages", groups=3, same_within=0.5)'
    psi = wellek_margin(step, same_within, example)
    if sides != 2:
        raise SimplydataError(f"same_within= asks whether the averages are the same within the margin; leave out "
                              f"sides=.\nFor example, {example}")
    if effect_size is None:
        f = 0.0
    elif isinstance(effect_size, bool) or not isinstance(effect_size, (int, float)) or not effect_size >= 0:
        raise SimplydataError("effect_size= is Cohen's f of the averages you expect (0 when they are truly the same, "
                              "the default), a number 0 or more.")
    else:
        f = float(effect_size)
    alpha = _significance(step, significance)
    psi_alt = float(f2_to_wellek(f ** 2, groups))  # statsmodels' own conversion of Cohen's f² to Wellek's psi
    if not psi_alt < psi:
        raise SimplydataError("effect_size= (Cohen's f of the averages you expect) must lie inside the margin: its "
                              f"Wellek psi is {_num(psi_alt)}, the margin {_num(psi)}.")

    def power_of(n):
        return power_equivalence_oneway(psi_alt, psi, n * groups, n_groups=groups, alpha=alpha, margin_type="wellek")
    what = (f"that the {groups} averages are the same within Wellek's psi = {_num(psi)} standard deviations (when "
            f"Cohen's f is truly {_num(f)})", f"Wellek's equivalence test at {_num(alpha)}")
    row = {"test": "compare_averages", "method": "power of the equivalence test of several averages (Wellek)",
           "function": 'statsmodels power_equivalence_oneway(margin_type="wellek")', "groups": groups,
           "effect size name": "Cohen's f", "effect size": f, "margin": psi, "significance": alpha}
    return {"power": power_of, "words": what, "row": row, "notes": [WELLEK_NOTE],
            "method": 'power of Wellek\'s equivalence test, statsmodels power_equivalence_oneway(margin_type="wellek")',
            "unit": "groups", "k": groups}


WELLEK_NOTE = ("Note: with 3 or more groups same_within= is Wellek's psi, in standard deviations: the square root of "
               "the sum of each group average's squared distance from their overall average, over the variance "
               "(Wellek 2010 calls 0.25 strict and 0.5 liberal).")


def wellek_margin(step, same_within, example, who="with 3 or more groups"):
    """same_within= for 3 or more groups: Wellek's psi, one number above 0 and at most 1 (a margin of a whole
    standard deviation already calls very different groups the same; a bigger number is most likely in the data's
    units, which Wellek's test does not take)."""
    if isinstance(same_within, bool) or not isinstance(same_within, (int, float, np.integer, np.floating)):
        raise SimplydataError(f"same_within= {who} is one number, Wellek's psi in standard deviations, such as 0.5.\n"
                              f"For example, {example}")
    psi = float(same_within)
    if not 0 < psi <= 1:
        raise SimplydataError(f"same_within={same_within:g}: {who} the margin is Wellek's psi, in "
                              "standard deviations (not in the data's units), above 0 and at most 1; Wellek (2010) "
                              f"calls 0.25 strict and 0.5 liberal.\nFor example, {example}")
    return psi


# ---------------------------------------------------------------------------- 6.5 normal (z) power
NORMAL_METHODS = ("cohen's h", "z")


def normal_plan(step, test, test_method, effect_size, difference, spread, percents, significance, sides):
    from statsmodels.stats.power import NormalIndPower
    from statsmodels.stats.proportion import proportion_effectsize

    alpha = _significance(step, significance)
    if test_method == "cohen's h":
        if test != "compare_counts":
            raise SimplydataError('test_method="cohen\'s h" plans the comparison of two percents: for_test='
                                  '"compare_counts", percents=[30, 15].')
        if difference is not None or spread is not None:
            raise SimplydataError('test_method="cohen\'s h" takes percents= (or effect_size= as Cohen\'s h); leave out '
                                  "difference= and spread=.")
        if percents is not None:
            from .power import _percents

            p1, p2, _ = _percents(step, test, percents, sides, alpha)
            if effect_size is not None:
                raise SimplydataError("percents= gives Cohen's h already; leave out effect_size=.")
            h = float(proportion_effectsize(p1, p2))
            given = {"percent 1": p1 * 100, "percent 2": p2 * 100}
            what = (f"{_num(p1 * 100)} % against {_num(p2 * 100)} % with the outcome (Cohen's h = {_num(abs(h))}, the "
                    "difference on the arcsine scale)")
        else:
            if effect_size is None:
                raise SimplydataError(f"{step}() with test_method=\"cohen's h\" needs percents=[30, 15] (or "
                                      "effect_size= as Cohen's h).")
            h = _effect(step, effect_size)
            given = {}
            what = f"a difference of Cohen's h = {_num(abs(h))} (the difference of two percents on the arcsine scale)"
        effect, ratio, name, r_function = h, 1.0, "Cohen's h", "pwr::pwr.2p.test()"
        unit, k = "values", 2
    else:
        if test not in ("compare_averages", "compare_average_to", "compare_before_after"):
            raise SimplydataError('test_method="z" plans a z-test of averages with a known spread: for_test='
                                  '"compare_averages", "compare_average_to" or "compare_before_and_after".')
        if effect_size is not None and (difference is not None or spread is not None):
            raise SimplydataError(f"{step}() needs effect_size= OR difference= and spread=, not both.")
        given = {}
        if effect_size is None:
            if difference is None or spread is None:
                raise SimplydataError(f"{step}() with test_method=\"z\" needs effect_size= (Cohen's d), or difference= "
                                      "and spread= (the known standard deviation), for example difference=5, spread=10.")
            from .power import _number

            difference = _number(step, "difference", difference, "difference=5")
            spread = _number(step, "spread", spread, "spread=10")
            if spread <= 0:
                raise SimplydataError("spread= (the standard deviation) must be more than 0.")
            d = difference / spread
            given = {"difference": difference, "spread": spread}
        else:
            d = _effect(step, effect_size)
        effect, name = d, "Cohen's d"
        two = test == "compare_averages"
        ratio, k = (1.0, 2) if two else (0.0, 1)
        r_function = "pwr::pwr.norm.test()" if not two else None
        unit = "values" if test != "compare_before_after" else "pairs"
        what = (f"a difference of {_num(abs(d))} standard deviations (Cohen's d), with the standard deviation known,"
                if two else f"{'an average change' if test == 'compare_before_after' else 'a difference from your value'}"
                f" of {_num(abs(d))} standard deviations (Cohen's d), with the standard deviation known,")
    if effect == 0:
        raise SimplydataError("A difference of 0 can never be found; give the smallest difference that matters.")
    alternative = "two-sided" if sides == 2 else "larger"
    engine = NormalIndPower()

    def power_of(n):
        return engine.power(effect_size=abs(effect), nobs1=n, alpha=alpha, ratio=ratio, alternative=alternative)

    def solve(target):
        return float(engine.solve_power(effect_size=abs(effect), nobs1=None, alpha=alpha, power=target, ratio=ratio,
                                        alternative=alternative))
    row = {"test": test, "method": f"normal (z) power with {name}", "function": "statsmodels NormalIndPower()"}
    if r_function:
        row["R function"] = r_function
    row.update({"effect size name": name, "effect size": abs(effect), **given, "groups": k, "sides": sides,
                "significance": alpha})
    test_words = f"a {'two' if sides == 2 else 'one'}-sided z-test at {_num(alpha)}"
    method = (f"normal (z) power, statsmodels NormalIndPower(){', as R ' + r_function if r_function else ''}"
              + ("; both tails count, as in R pwr" if sides == 2 else ""))
    return {"power": power_of, "solve": solve, "words": (what, test_words), "row": row, "notes": [], "method": method,
            "unit": unit, "k": k}


def _effect(step, effect_size):
    from .power import _number

    return _number(step, "effect_size", effect_size, "effect_size=0.5")


# ---------------------------------------------------------------------------- the answers
def _amount(plan, n):
    from .power import _whole_or_num

    unit = plan["unit"]
    if unit == "groups":
        groups = plan["row"]["groups"]
        return f"{_whole_or_num(n)} values in each group ({_whole_or_num(n * groups)} in all)"
    if unit == "pairs":
        return f"{_whole_or_num(n)} pairs (a before and an after value each)"
    if plan["k"] == 2:
        return f"{_whole_or_num(n)} values in each group ({_whole_or_num(2 * n)} in all)"
    return f"{_whole_or_num(n)} values"


def needed(step, plan, target):
    from .power import _a, _percent, _result

    alpha = plan["row"]["significance"]
    if target <= alpha:
        raise SimplydataError("power= must be more than significance=: even with no real difference, a test finds one "
                              "that often by chance.")
    row = dict(plan["row"])
    row["power wanted"] = target
    effect, test_words = plan["words"]
    show_or_find = "show" if "margin" in " ".join(row) else "find"
    if "solve" in plan:
        exact = plan["solve"](target)
        n = math.ceil(exact - 1e-9)
        row["values per group (exact)"] = exact
    else:
        n = smallest_reaching(step, plan["power"], target, f"To {show_or_find} {effect}")
    k = plan["k"]
    row.update({"values per group": n, "values in all": n * k, "power with that many": _one(step, plan["power"], n)})
    print(f"To {show_or_find} {effect} with {_a(_percent(target))} {_percent(target)} chance, using {test_words}, you "
          f"need {_amount(plan, n)}. Method: {plan['method']}"
          + ("" if "solve" in plan else ", asked at each whole number until it reaches the power wanted") + ".")
    for note in plan["notes"]:
        print(note)
    return _result(row)


def chance(step, plan, n):
    from .power import _a, _num as num, _percent, _result

    row = dict(plan["row"])
    effect, test_words = plan["words"]
    show_or_find = "show" if "margin" in " ".join(row) else "find"
    power = _one(step, plan["power"], n)
    shown = _percent(power)
    k = plan["k"]
    row.update({"values per group": n, "values in all": n * k, "power": power})
    print(f"With {_amount(plan, n)}, a study has {_a(shown)} {shown} chance (power = {num(power)}) to {show_or_find} "
          f"{effect.rstrip(',')}, using {test_words}. Method: {plan['method']}.")
    for note in plan["notes"]:
        print(note)
    return _result(row)
