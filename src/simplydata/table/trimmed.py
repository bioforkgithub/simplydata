"""based_on="trimmed averages" (book gaps, batch A; design BOOK_GAPS_DESIGN_2026-12-17, approved by Manish 2026-12-17).

Tests on trimmed averages, where a share of the lowest and highest values of each group (20 % unless "trimmed
averages 10" asks for 10 %) is set aside, so a few extreme values matter less (Wilcox's robust methods):

* compare_averages_of(based_on="trimmed averages") with 3 or more groups: R WRS2::t1way (Wilcox's one-way ANOVA on
  trimmed averages, with the explanatory measure of effect size and its bootstrap interval). Two groups are Yuen's
  test (stat_tests, SciPy ttest_ind(trim=), as R WRS2::yuen).
* compare_each_pair_of(based_on="trimmed averages"): R WRS2::lincon (each pair by Yuen's test, intervals that hold for
  all pairs at once, p-values adjusted by Hochberg's method, WRS2's default).
* compare_before_and_after(based_on="trimmed averages"): R WRS2::yuend (Yuen's test for paired values).

Every number is WRS2's; nothing is worked out here. WRS2 (GPL-3) runs in R, a separate program.
"""

from __future__ import annotations

import math

import narwhals as nw
import numpy as np

from .._errors import SimplydataError

FLAT = ("the values of at least one group are all the same once the lowest and highest {pct} are set aside (a "
        "Winsorised spread of 0, often from tied values), so WRS2 cannot work out the standard error. Use a smaller "
        'trim, such as based_on="trimmed averages 10", or based_on="ranks"')
SIZE_WORDS = ("Wilcox and Tian's explanatory measure of effect size (0 means no difference; about 0.10, 0.30 and "
              "0.50 are small, medium and large)")


def trimmed_share(based_on):
    """The share cut from each end for based_on="trimmed averages" (0.2) or "trimmed averages 10" (0.1); None for any
    other value of based_on=."""
    if not isinstance(based_on, str):
        return None
    text = " ".join(based_on.strip().lower().split())
    if not text.startswith("trimmed average"):
        return None
    rest = text.removeprefix("trimmed averages").removeprefix("trimmed average").strip().rstrip("%").strip()
    if not rest:
        return 0.2
    try:
        percent = float(rest)
    except ValueError:
        percent = math.nan
    if not 0 < percent < 50:
        raise SimplydataError(f'based_on="{based_on}" cannot be used: based_on="trimmed averages" sets aside 20 % at '
                              'each end, and based_on="trimmed averages 10" another percent, above 0 and below 50.')
    if percent < 1:
        raise SimplydataError(f'based_on="{based_on}" would set aside only {percent:g} % at each end, which is hardly '
                              f'a trim: the number is a percent, not a share. Did you mean based_on="trimmed averages '
                              f'{percent * 100:g}" ({percent * 100:g} %)?')
    return percent / 100


def percent_words(trim) -> str:
    return f"{trim * 100:g} %"


def _flat(trim) -> str:
    """The FLAT stop as a sentence: its first letter upper-cased, the rest as written (WRS2 keeps its capitals)."""
    text = FLAT.format(pct=percent_words(trim))
    return text[:1].upper() + text[1:] + "."


def _kept(n, trim) -> int:
    """How many values of a group of n are left once the lowest and highest share trim are set aside (WRS2: n - 2 *
    floor(trim * n))."""
    return n - 2 * math.floor(trim * n)


def _too_few_left(groups, trim) -> str:
    """lincon stopped in smmcrit, "The degrees of freedom must be greater than or equal to 2": the true reason, with
    the groups that keep the fewest values."""
    kept = {name: _kept(len(v), trim) for name, v in groups}
    fewest = min(kept.values())
    small = [name for name, k in kept.items() if k == fewest]
    named = ", ".join(f'"{name}"' for name in small)
    advice = ['based_on="ranks"', f"leave out the small group{'s' if len(small) > 1 else ''}"]
    if any(_kept(len(v), 0.1) > kept[name] for name, v in groups if name in small) and trim > 0.1:
        advice.insert(0, 'a smaller trim, such as based_on="trimmed averages 10"')
    return ("R WRS2::lincon stopped: its intervals that hold for all the pairs at once (the studentized maximum "
            "modulus) need at least 2 degrees of freedom for each pair, and these come from the values left once the "
            f"lowest and highest {percent_words(trim)} of each group are set aside. Group {named} keep"
            f"{'s' if len(small) == 1 else ''} only {fewest} value{'s' if fewest != 1 else ''}, too few. Use "
            + ", ".join(advice[:-1]) + " or " + advice[-1] + ".")


def _stopped(found, trim, groups=None):
    stopped = found.get("stopped") if isinstance(found, dict) else None
    if stopped is None:
        return
    message = str(np.atleast_1d(stopped)[0])
    if "degrees of freedom" in message and groups is not None:
        raise SimplydataError(_too_few_left(groups, trim))
    if "Winsorized variance" in message or "degrees of freedom" in message or "missing value" in message:
        raise SimplydataError(_flat(trim))
    raise SimplydataError(f"R stopped with: {message.strip()}")


def several_groups(table, column, for_each, groups, trim, level, seed):
    """compare_averages_of(based_on="trimmed averages") with 3 or more groups: R WRS2::t1way."""
    from .._r import r_call
    from .stat_tests import ALIKE, _list_words, _num, _p_sentence, _whole
    from .effect_sizes import interval_text

    names = [g[0] for g in groups]
    y = np.concatenate([v for _, v in groups])
    g = np.repeat(np.array(names, dtype=object), [len(v) for _, v in groups]).astype(str)
    found = r_call(
        "d <- data.frame(y = y, g = factor(g, levels = lv)); set.seed(seed); "
        "tryCatch({ f <- WRS2::t1way(y ~ g, data = d, tr = tr, alpha = a, nboot = 100); "
        "list(F = f$test, df1 = f$df1, df2 = f$df2, p = f$p.value, es = f$effsize, lo = f$effsize_ci[1], "
        "hi = f$effsize_ci[2], m = unname(sapply(split(d$y, d$g), mean, trim = tr))) }, "
        "error = function(e) list(stopped = conditionMessage(e)))",
        packages=("WRS2",), source="WRS2::t1way", what="The one-way ANOVA on trimmed averages (R WRS2::t1way)",
        python_note="SciPy and statsmodels have no test of 3 or more trimmed averages; for 2 groups based_on="
                    "\"trimmed averages\" works without R (SciPy ttest_ind(trim=))",
        y=y, g=g, lv=np.array(names, dtype=str), tr=float(trim), a=(100 - level) / 100, seed=int(seed))
    _stopped(found, trim)
    f, df1, df2, p = (float(np.atleast_1d(found[k])[0]) for k in ("F", "df1", "df2", "p"))
    es, low, high = (float(np.atleast_1d(found[k])[0]) for k in ("es", "lo", "hi"))
    if not all(math.isfinite(v) for v in (f, df2, p)):
        raise SimplydataError(_flat(trim))
    means = [float(v) for v in np.atleast_1d(found["m"])]
    pct = percent_words(trim)
    ci = f"{level:g} % CI"
    row = {"test": f"one-way ANOVA on {pct} trimmed averages (Wilcox)",
           "what it compares": f'the {pct} trimmed average of "{column}" in each "{for_each}" ({", ".join(names)})',
           "statistic name": "F", "statistic": f, "degrees of freedom 1": df1, "degrees of freedom 2": df2,
           "p-value": p, "effect size name": "explanatory measure of effect size (Wilcox and Tian)",
           "effect size": es, f"effect size {ci} low": low, f"effect size {ci} high": high}
    for (name, v), m in zip(groups, means):
        row[f"count in {name}"] = len(v)
        row[f"trimmed average in {name}"] = m
    print(f'The {pct} trimmed average "{column}" is {_list_words(f"{_num(m)} in {n}" for n, m in zip(names, means))}.')
    print(_p_sentence(p, *ALIKE))
    boot = interval_text(low, high, level).replace(ci, f"{level:g} % bootstrap CI, 100 resamples, R seed {seed},")
    print(f"Test: one-way ANOVA on {pct} trimmed averages (F = {_num(f)}, df = {_whole(df1)} and {_num(df2)}), which "
          f"sets aside the lowest and highest {pct} of each group, so a few extreme values matter less, and does not "
          f"assume the groups have the same spread; R WRS2::t1way(tr = {trim:g}). Effect size {_num(es)}{boot}: "
          f"{SIZE_WORDS}" + ("" if len({len(v) for _, v in groups}) == 1 else
                             "; with groups of different sizes WRS2 averages it over random subsamples of the bigger "
                             "groups, so it moves a little with with_seed=") + ".")
    print(f'To see which groups differ: table.compare_each_pair_of("{column}", for_each_group_in="{for_each}", '
          f'based_on="trimmed averages{"" if trim == 0.2 else f" {trim * 100:g}"}").')
    return table._result_table(row)


def pairs(table, column, for_each, groups, trim, seed):
    """compare_each_pair_of(based_on="trimmed averages"): R WRS2::lincon, Hochberg's adjustment (its default)."""
    from .._r import r_call
    from .stat_tests import _interval_words, _num
    from .summaries import _p_shown

    names = [g[0] for g in groups]
    y = np.concatenate([v for _, v in groups])
    g = np.repeat(np.array(names, dtype=object), [len(v) for _, v in groups]).astype(str)
    found = r_call(
        "d <- data.frame(y = y, g = factor(g, levels = lv)); "
        "tryCatch({ set.seed(seed); h <- WRS2::lincon(y ~ g, data = d, tr = tr)$comp; "
        "set.seed(seed); n <- WRS2::lincon(y ~ g, data = d, tr = tr, method = 'none')$comp; "
        "list(i = h[, 1], j = h[, 2], d = h[, 3], lo = h[, 4], hi = h[, 5], p = n[, 6], ph = h[, 6]) }, "
        "error = function(e) list(stopped = conditionMessage(e)))",
        packages=("WRS2",), source="WRS2::lincon", what="The pairs of trimmed averages (R WRS2::lincon)",
        python_note="SciPy and statsmodels have no pairwise test of trimmed averages with intervals that hold for "
                    "all pairs at once",
        y=y, g=g, lv=np.array(names, dtype=str), tr=float(trim), seed=int(seed))
    _stopped(found, trim, groups)
    if not np.all(np.isfinite(np.atleast_1d(found["d"]))) or not np.all(np.isfinite(np.atleast_1d(found["p"]))):
        raise SimplydataError(_flat(trim))
    pct = percent_words(trim)
    sizes = dict((n, len(v)) for n, v in groups)
    rows = []
    for i, j, d, lo, hi, p, ph in zip(*(np.atleast_1d(found[k]) for k in ("i", "j", "d", "lo", "hi", "p", "ph"))):
        a, b = names[int(i) - 1], names[int(j) - 1]
        rows.append({"group 1": a, "group 2": b, "test": f"Yuen's test of {pct} trimmed averages (WRS2::lincon)",
                     "difference": float(d), "difference 95 % CI low": float(lo), "difference 95 % CI high": float(hi),
                     "p-value": float(p), "p-value (Hochberg)": float(ph), "count in group 1": sizes[a],
                     "count in group 2": sizes[b]})
    many = "pair" if len(rows) == 1 else "pairs"
    print(f'Each pair of "{for_each}" groups compared on the {pct} trimmed average of "{column}" with Yuen\'s test, '
          f"run in R as WRS2::lincon(tr = {trim:g}): {len(rows)} {many}. The p-values are adjusted with Hochberg's "
          "method, WRS2's own default (the default pair tests of compare_each_pair_of use Holm's method, which is a "
          "little more cautious); either keeps the chance of any false alarm at most 5 %, Hochberg's when the tests "
          "are independent or go up and down together. The 95 % intervals hold for all the pairs at once; they come "
          "from another method (the studentized maximum modulus), so an interval can leave out 0 while the "
          "adjusted p-value is 0.05 or above.")
    for row in rows:
        diff = row["difference"]
        print(f"  {row['group 1']} vs {row['group 2']}: the trimmed average of {row['group 1']} is {_num(abs(diff))} "
              f"{'higher' if diff > 0 else 'lower'} (95 % CI {_interval_words(row['difference 95 % CI low'], row['difference 95 % CI high'])}); "
              f"Hochberg-adjusted {_p_shown(row['p-value (Hochberg)'])}.")
    frame = nw.from_dict({key: [r[key] for r in rows] for key in rows[0]}, backend=table._frame.implementation)
    return table._new_table(frame)


def before_and_after(table, before, after, b, a, trim):
    """compare_before_and_after(based_on="trimmed averages"): R WRS2::yuend(after, before), Yuen's paired test."""
    from .._r import r_call
    from .stat_tests import _interval_words, _num, _p_sentence, _whole

    found = r_call(
        "tryCatch({ f <- WRS2::yuend(x, y, tr = tr); list(t = f$test, p = f$p.value, df = f$df, diff = f$diff, "
        "lo = f$conf.int[1], hi = f$conf.int[2], es = f$effsize, mx = mean(x, trim = tr), my = mean(y, trim = tr)) }, "
        "error = function(e) list(stopped = conditionMessage(e)))",
        packages=("WRS2",), source="WRS2::yuend", what="Yuen's paired test of trimmed averages (R WRS2::yuend)",
        python_note="SciPy and statsmodels have no paired test of trimmed averages",
        x=np.asarray(a, dtype=float), y=np.asarray(b, dtype=float), tr=float(trim))
    _stopped(found, trim)
    t, p, df, diff, low, high, es, m_after, m_before = (
        float(np.atleast_1d(found[k])[0]) for k in ("t", "p", "df", "diff", "lo", "hi", "es", "mx", "my"))
    if not all(math.isfinite(v) for v in (t, p, low, high)):
        raise SimplydataError(f'The changes from "{before}" to "{after}" cannot be tested on trimmed averages: '
                              + FLAT.format(pct=percent_words(trim)).replace("at least one group", "a column") + ".")
    pct = percent_words(trim)
    row = {"test": f"Yuen's paired test ({pct} trimmed averages)",
           "what it compares": f'the {pct} trimmed averages of "{before}" and "{after}", row by row',
           "statistic name": "t", "statistic": t, "degrees of freedom": df, "p-value": p,
           "effect size name": "explanatory measure of effect size (Wilcox and Tian)", "effect size": es,
           "difference in trimmed averages": diff, "difference in trimmed averages 95 % CI low": low,
           "difference in trimmed averages 95 % CI high": high, "rows": len(a),
           f"trimmed average of {before}": m_before, f"trimmed average of {after}": m_after}
    apart = f'{_num(abs(diff))} {"higher" if diff > 0 else "lower"} than' if diff else "the same as"
    print(f'The {pct} trimmed average of "{after}" is {apart} that of "{before}" ({_num(m_after)} against {_num(m_before)}; 95 % CI of the difference '
          f"{_interval_words(low, high)}).")
    print(_p_sentence(p))
    print(f"Test: Yuen's test for paired values (t = {_num(t)}, df = {_whole(df)}, {len(a)} rows), which sets aside "
          f"the lowest and highest {pct} of each column and allows for the pairing, so a few extreme values matter "
          f"less; R WRS2::yuend(tr = {trim:g}). Effect size {_num(es)}: {SIZE_WORDS}.")
    return table._result_table(row)
