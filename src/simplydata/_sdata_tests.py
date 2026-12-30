"""Tests from summary numbers: sdata.compare_averages(...) and sdata.compare_counts(...).

For when only the numbers of a paper or a report are at hand, not the rows. The same tests as
table.compare_averages_of and table.compare_counts_of, from SciPy and statsmodels:

* sdata.compare_averages(averages=[63.2, 68.9], standard_deviations=[8.1, 9.0], counts=[20, 22]):
  two groups: Welch's t-test from the summary numbers (SciPy ttest_ind_from_stats(equal_var=False),
  as R BSDA::tsum.test()); the 95 % interval of the difference comes from R BSDA::tsum.test()
  (SciPy gives none from summary numbers). Three or more groups: Welch's one-way ANOVA
  (statsmodels anova_generic(use_var="unequal"), the same numbers as R oneway.test() on the rows).
  test_method="student" / "anova" assume equal spreads.
* sdata.compare_counts([[20, 40], [30, 30]]): the chi-square test of independence on a table of
  counts, as table.compare_counts_of (R chisq.test()); test_method="fisher", "g", "barnard", "boschloo" as there.
"""

from __future__ import annotations

import math

import numpy as np

from ._errors import SimplydataError, choice_error, friendly

SUMMARY_TESTS_TWO = ("welch", "student")
SUMMARY_TESTS_MANY = ("welch anova", "anova")


def _numbers(step, option, values, example, whole=False):
    if isinstance(values, (str, bytes)) or not hasattr(values, "__len__"):
        raise SimplydataError(f"{step}() needs {option} as a list of numbers, one per group.\nFor example, {example}")
    out = []
    for v in values:
        if isinstance(v, bool) or not isinstance(v, (int, float, np.integer, np.floating)) or not math.isfinite(v):
            raise SimplydataError(f"{step}() needs {option} as numbers; {v!r} is not one.\nFor example, {example}")
        if whole and (v != int(v) or v < 2):
            raise SimplydataError(f"{option} are the number of values in each group: whole numbers of 2 or more "
                                  f"({v!r} is not).\nFor example, {example}")
        out.append(float(v))
    return out


def _table():
    """An empty table, so the results come back as a simplydata table like every test's."""
    from .table import table

    return table({"group": ["-"]})


@friendly(renamed={"test": "test_method", "groups": "names"})
def compare_averages(averages=None, standard_deviations=None, counts=None, names=None, test_method=None):
    """Are the averages of the groups different? From the summary numbers of each group.

    sdata.compare_averages(averages=[63.2, 68.9], standard_deviations=[8.1, 9.0], counts=[20, 22])
    For when only the summary numbers are given (a paper, a report), not the rows. Two groups:
    Welch's t-test (SciPy ttest_ind_from_stats, as R BSDA::tsum.test()), with the 95 % interval of
    the difference from R (BSDA::tsum.test(), simplydata[r]). Three or more groups: Welch's one-way
    ANOVA (statsmodels anova_generic, the same numbers as R oneway.test() on the rows).
    test_method="student" (two groups) or test_method="anova" (three or more) assume the groups have the same
    spread. names= names the groups (default "group 1", "group 2", ...). With the rows at hand use
    table.compare_averages_of(...), which also gives the effect size. Gives back a one-row table.
    """
    step = "compare_averages"
    example = "sdata.compare_averages(averages=[63.2, 68.9], standard_deviations=[8.1, 9.0], counts=[20, 22])"
    if averages is None or standard_deviations is None or counts is None:
        raise SimplydataError(f"sdata.{step}() needs averages=, standard_deviations= and counts= (one number per "
                              f"group).\nFor example, {example}\nWith a table of rows, use table.{step}_of(...).")
    means = _numbers(step, "averages=", averages, example)
    sds = _numbers(step, "standard_deviations=", standard_deviations, example)
    ns = _numbers(step, "counts=", counts, example, whole=True)
    k = len(means)
    if k < 2 or len(sds) != k or len(ns) != k:
        raise SimplydataError(f"sdata.{step}() needs the same number of averages, standard deviations and counts, "
                              f"for 2 or more groups (it got {len(means)}, {len(sds)} and {len(ns)}).\n"
                              f"For example, {example}")
    if any(s <= 0 for s in sds):
        raise SimplydataError("standard_deviations= must all be above 0.")
    if names is not None and (isinstance(names, (str, bytes)) or not hasattr(names, "__iter__")):
        raise SimplydataError(f"names= needs a list of {k} names, one per group, like names={['A', 'B', 'C'][:k] if k <= 3 else '[...]'}.")
    names = [f"group {i + 1}" for i in range(k)] if names is None else [str(g) for g in names]
    if len(names) != k or len(set(names)) != k:
        raise SimplydataError(f"names= needs {k} different names, one per group.")
    allowed = SUMMARY_TESTS_TWO if k == 2 else SUMMARY_TESTS_MANY
    test_method = test_method or allowed[0]
    if test_method not in allowed:
        raise choice_error(step, "test_method", test_method, list(allowed))
    from .table.stat_tests import ALIKE, _list_words, _num, _whole
    from .table.summaries import _p_sentence

    row = {"test": None, "what it compares": f"the averages of {_list_words(names)}, from summary numbers"}
    for n, m, s, c in zip(names, means, sds, ns):
        row.update({f"average in {n}": m, f"standard deviation in {n}": s, f"count in {n}": int(c)})
    if k == 2:
        from scipy import stats

        from ._r import RMissing, r_call

        equal = test_method == "student"
        result = stats.ttest_ind_from_stats(means[0], sds[0], ns[0], means[1], sds[1], ns[1], equal_var=equal)
        t, p = float(result.statistic), float(result.pvalue)
        name = "Student's t-test" if equal else "Welch's t-test"
        diff = means[0] - means[1]
        try:
            found = r_call("r <- BSDA::tsum.test(m1, s1, n1, m2, s2, n2, var.equal = equal); "
                           "list(ci = unname(r$conf.int), df = unname(r$parameter))", packages=("BSDA",),
                           what="the 95 % interval of the difference from summary numbers (R BSDA::tsum.test())",
                           m1=means[0], s1=sds[0], n1=ns[0], m2=means[1], s2=sds[1], n2=ns[1], equal=equal)
            low, high = (float(v) for v in np.asarray(found["ci"]))
            df = float(np.asarray(found["df"])[0])
            interval = f" (95 % CI of the difference {_num(low)} to {_num(high)})"
            note = ""
        except RMissing:
            low = high = df = math.nan
            interval = ""
            note = ('Note: the 95 % CI of the difference comes from the R package BSDA (tsum.test), which is not '
                    'ready here; to add it: pip install "simplydata[r]", install R, then in R install.packages("BSDA").')
        row.update({"test": name, "statistic name": "t", "statistic": t, "degrees of freedom": df, "p-value": p,
                    "difference": diff, "difference 95 % CI low": low, "difference 95 % CI high": high})
        print(f"The average is {_num(means[0])} in {names[0]} and {_num(means[1])} in {names[1]}: {names[0]} is "
              f"{_num(abs(diff))} {'higher' if diff > 0 else 'lower'}{interval}.")
        print(_p_sentence(p, "there were truly no difference"))
        why = ("it does not assume both groups have the same spread" if not equal else
               "chosen with test_method=; it assumes both groups have the same spread")
        print(f"Test: {name} from summary numbers (t = {_num(t)}" + ("" if math.isnan(df) else f", df = {_whole(df)}")
              + f"), as R BSDA::tsum.test(); {why}.")
        if note:
            print(note)
    else:
        from statsmodels.stats.oneway import anova_generic

        equal = test_method == "anova"
        result = anova_generic(np.array(means), np.array(sds) ** 2, np.array(ns),
                               use_var="equal" if equal else "unequal", welch_correction=True)
        f, p = float(result.statistic), float(result.pvalue)
        df1, df2 = (float(v) for v in result.df)
        name = "one-way ANOVA" if equal else "Welch's one-way ANOVA"
        row.update({"test": name, "statistic name": "F", "statistic": f, "degrees of freedom 1": df1,
                    "degrees of freedom 2": df2, "p-value": p})
        print(f"The average is {_list_words(f'{_num(m)} in {n}' for n, m in zip(names, means))}.")
        print(_p_sentence(p, *ALIKE))
        why = ("it does not assume the groups have the same spread" if not equal else
               "chosen with test_method=; it assumes the groups have the same spread")
        print(f"Test: {name} from summary numbers (F = {_num(f)}, df = {_whole(df1)} and {_whole(df2)}), the same "
              f"numbers as R oneway.test({'var.equal = TRUE' if equal else ''}) on the rows; {why}.")
    return _table()._result_table(row)


@friendly(renamed={"test": "test_method"})
def compare_counts(counts=None, test_method=None):
    """Are the rows and columns of a table of counts linked? From the counts alone.

    sdata.compare_counts([[20, 40], [30, 30]])
    A table of counts: one list per row (or a pandas DataFrame of counts, whose row and column
    names are used). The chi-square test of independence (as R chisq.test(), with Yates'
    continuity correction for 2 x 2 tables), with Cramer's V; test_method="fisher", "g", "barnard" or
    "boschloo" as in table.compare_counts_of() (Barnard's and Boschloo's tests take the two rows as the two
    samples). With a table of rows use table.compare_counts_of(column,
    for_each_group_in=). Gives back a one-row table.
    counts= is the table of counts, the first thing in the brackets.
    """
    step = "compare_counts"
    example = "sdata.compare_counts([[20, 40], [30, 30]])"
    if counts is None:
        raise SimplydataError(f"sdata.{step}() needs a table of counts, one list per row.\nFor example, {example}\n"
                              f"With a table of rows, use table.{step}_of(column, for_each_group_in=...).")
    try:
        observed = np.asarray(counts.to_numpy() if hasattr(counts, "to_numpy") else counts, dtype=float)
    except (TypeError, ValueError):
        raise SimplydataError(f"sdata.{step}() needs whole numbers in a table, one list per row.\n"
                              f"For example, {example}") from None
    if observed.ndim != 2 or min(observed.shape) < 2:
        raise SimplydataError(f"sdata.{step}() needs at least 2 rows and 2 columns of counts.\nFor example, {example}")
    if np.isnan(observed).any() or (observed < 0).any() or (observed != np.round(observed)).any():
        raise SimplydataError("The counts must be whole numbers of 0 or more.")
    from .table.stat_tests import COUNT_TESTS

    if test_method is not None and test_method not in COUNT_TESTS:
        raise choice_error(step, "test_method", test_method, list(COUNT_TESTS))
    shape = f"{observed.shape[0]} rows and {observed.shape[1]} columns"
    return _table()._counts_engine(observed.astype(np.int64), "row", "column", test_method,
                                   what=f"the counts in {shape}", unit="counted",
                                   unrelated="the rows and the columns were truly unrelated")


# ---------------------------------------------------------------- book gaps, batch B (F17): r from a reported statistic
def _given_number(option, value, example):
    if isinstance(value, bool) or not isinstance(value, (int, float, np.integer, np.floating)) or \
            not math.isfinite(value):
        raise SimplydataError(f"{option} needs a number, such as {example}; {value!r} is not a number.")
    return float(value)


@friendly(others={"df": "degrees_of_freedom", "df_error": "degrees_of_freedom", "n": "rows", "OR": "odds_ratio"})
def find_correlation_from(t=None, degrees_of_freedom=None, z=None, rows=None, d=None, odds_ratio=None):
    """The correlation r from a statistic a paper reports: t, z, Cohen's d or an odds ratio.

    sdata.find_correlation_from(t=2.31, degrees_of_freedom=28)
    sdata.find_correlation_from(z=2.1, rows=40)
    sdata.find_correlation_from(d=0.5)
    sdata.find_correlation_from(odds_ratio=2.0)
    For when a paper gives only its test statistic and the effect is wanted as r (to compare studies, or to combine
    them). t= with degrees_of_freedom= (the t-test's df): r = t / sqrt(t^2 + df), with its 95 % interval from the
    noncentral t distribution, R effectsize::t_to_r(). z= with rows= (the number of rows behind the z):
    r = z / sqrt(z^2 + rows), with its 95 % interval, R effectsize::z_to_r(); Rosenthal's (1991) z / sqrt(rows), in
    many textbooks (Field's among them), gives a slightly larger r (z = 2.1 on 40 rows: 0.332 against effectsize's
    0.315), and effectsize's form keeps r between -1 and 1. d= (Cohen's d of two groups): r = d / sqrt(d^2 + 4), which
    takes the two groups as the same size, R effectsize::d_to_r(). odds_ratio=: the log odds ratio is turned into d
    (times sqrt(3) / pi, which takes a logistic distribution in each group, Chinn 2000) and d into r, with the two
    groups as the same size, R effectsize::oddsratio_to_r(). r keeps the sign of
    the statistic. Give exactly one of t=, z=, d= and odds_ratio=; t, z and d are the symbols papers print. Needs R
    (effectsize). With the rows at hand, table.find_correlation_between(...) gives r itself. Gives back a one-row
    table. Other names: t_to_r, z_to_r, d_to_r, oddsratio_to_r, effect size conversion.
    """
    step = "find_correlation_from"
    examples = ("sdata.find_correlation_from(t=2.31, degrees_of_freedom=28)\n"
                "sdata.find_correlation_from(z=2.1, rows=40)\nsdata.find_correlation_from(d=0.5)\n"
                "sdata.find_correlation_from(odds_ratio=2.0)")
    given = [name for name, value in (("t=", t), ("z=", z), ("d=", d), ("odds_ratio=", odds_ratio))
             if value is not None]
    if len(given) != 1:
        what = "none" if not given else " and ".join(given)
        raise SimplydataError(f"sdata.{step}() needs exactly one of t=, z=, d= and odds_ratio= (it got {what}): "
                              f"the statistic the paper reports.\nFor example:\n{examples}")
    if degrees_of_freedom is not None and t is None:
        raise SimplydataError("degrees_of_freedom= goes with t= (the degrees of freedom of the t-test). Leave it out "
                              f"for {given[0]}")
    if rows is not None and z is None:
        raise SimplydataError(f"rows= goes with z= (the number of rows behind the z). Leave it out for {given[0]}")
    from ._r import r_call
    from .table.summaries import _strength
    from .table.stat_tests import _num

    row = {"method": None, "statistic name": None, "statistic": None}
    if t is not None:
        value = _given_number("t=", t, "t=2.31")
        if degrees_of_freedom is None:
            raise SimplydataError("t= needs degrees_of_freedom=, the degrees of freedom of the t-test (in papers the "
                                  "number in brackets: t(28) = 2.31).\nFor example: sdata.find_correlation_from(t=2.31, "
                                  "degrees_of_freedom=28)")
        df = _given_number("degrees_of_freedom=", degrees_of_freedom, "degrees_of_freedom=28")
        if df <= 0:
            raise SimplydataError(f"degrees_of_freedom= must be above 0 (you gave {degrees_of_freedom!r}).")
        call, code = "effectsize::t_to_r(t, df_error)", "x <- as.data.frame(effectsize::t_to_r(t, df))"
        values, formula, said = {"t": value, "df": df}, "r = t / sqrt(t^2 + df)", \
            f"t = {value:g} with {df:g} degrees of freedom"
        row.update({"method": "r from t (effectsize::t_to_r)", "statistic name": "t", "statistic": value,
                    "degrees of freedom": df})
        interval = "noncentral t distribution"
    elif z is not None:
        value = _given_number("z=", z, "z=2.1")
        if rows is None:
            raise SimplydataError("z= needs rows=, the number of rows (people, samples) behind the z.\nFor example: "
                                  "sdata.find_correlation_from(z=2.1, rows=40)")
        n = _given_number("rows=", rows, "rows=40")
        if n != int(n) or n < 1:
            raise SimplydataError(f"rows= is the number of rows behind the z: a whole number of 1 or more (you gave "
                                  f"{rows!r}).")
        call, code = "effectsize::z_to_r(z, n)", "x <- as.data.frame(effectsize::z_to_r(z, n))"
        values, formula, said = {"z": value, "n": n}, "r = z / sqrt(z^2 + rows)", f"z = {value:g} on {int(n)} rows"
        row.update({"method": "r from z (effectsize::z_to_r)", "statistic name": "z", "statistic": value,
                    "rows": int(n)})
        interval = "normal distribution of z"
    elif d is not None:
        value = _given_number("d=", d, "d=0.5")
        call, code = "effectsize::d_to_r(d)", "x <- data.frame(r = effectsize::d_to_r(d))"
        values, formula, said = {"d": value}, "r = d / sqrt(d^2 + 4)", f"d = {value:g}"
        row.update({"method": "r from d (effectsize::d_to_r)", "statistic name": "d", "statistic": value})
        interval = None
    else:
        value = _given_number("odds_ratio=", odds_ratio, "odds_ratio=2.0")
        if value <= 0:
            raise SimplydataError(f"odds_ratio= must be above 0 (you gave {odds_ratio!r}); an odds ratio of 1 means no "
                                  "link.")
        call, code = "effectsize::oddsratio_to_r(OR)", "x <- data.frame(r = effectsize::oddsratio_to_r(OR))"
        values, formula, said = {"OR": value}, "d = log(odds ratio) * sqrt(3) / pi, then r = d / sqrt(d^2 + 4)", \
            f"an odds ratio of {value:g}"
        row.update({"method": "r from an odds ratio (effectsize::oddsratio_to_r)", "statistic name": "odds ratio",
                    "statistic": value})
        interval = None
    found = r_call(code + "; list(r = x$r, low = if (is.null(x$CI_low)) NA_real_ else x$CI_low, "
                          "high = if (is.null(x$CI_high)) NA_real_ else x$CI_high)",
                   packages=("effectsize",), what=f"turning a statistic into r (R {call})",
                   python_note="SciPy and statsmodels have no conversions of reported statistics to r", **values)
    r_value = float(np.asarray(found["r"]).ravel()[0])
    row["r"] = r_value
    if interval is not None:
        low, high = (float(np.asarray(found[k]).ravel()[0]) for k in ("low", "high"))
        row.update({"95 % CI low": low, "95 % CI high": high})
        print(f"r = {_num(r_value)} (95 % CI {_num(low)} to {_num(high)}), from {said}: {_strength(r_value)}.")
    else:
        print(f"r = {_num(r_value)}, from {said}: {_strength(r_value)}. effectsize gives no interval here: an "
              "interval needs the number of rows, which d and the odds ratio do not carry.")
    row["strength"] = _strength(r_value)
    where = f"; the 95 % interval from the {interval}" if interval is not None else ""
    print(f"Conversion: {formula}, as R {call}{where}.")
    if z is not None:
        print("Note: this is effectsize's form, z / sqrt(z^2 + rows), which keeps r between -1 and 1. Rosenthal's "
              "(1991) z / sqrt(rows), used in many textbooks (Field's among them), gives a slightly larger r from "
              "the same z (for z = 2.1 on 40 rows, 0.332 against 0.315 here); the two agree closely when z is small "
              "beside the number of rows.")
    if d is not None:
        print("Note: this conversion takes the two groups as the same size (effectsize's default); with unequal "
              "groups r comes out different.")
    if odds_ratio is not None:
        print("Note: this conversion takes the outcome under each group as following a logistic distribution, so "
              "that the log odds ratio times sqrt(3) / pi is d (Chinn 2000), and the two groups as the same size; "
              "when either is far from true, r comes out different.")
    return _table()._result_table(row)
