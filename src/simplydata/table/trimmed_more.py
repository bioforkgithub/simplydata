"""based_on="trimmed averages", the rest of the family (book gaps, batch C; design BOOK_GAPS_DESIGN_2026-12-17, approved
by Manish 2026-12-17). Batch A's table/trimmed.py has one group column; this file has the designs around it:

* two or three group columns, compare_averages_of(for_each_group_in=["a", "b"], based_on="trimmed averages"): R
  WRS2::t2way and WRS2::t3way (F4);
* matched_by= with one column that changes within a person: R WRS2::rmanova, and its pairs on compare_each_pair_of, R
  WRS2::rmmcp (F5); two such columns (within-within) stop with advice, because WRS2 has no test for them;
* matched_by= with one column that changes within a person and one that does not: R WRS2::bwtrim (F19);
* allowing_for= (one number column): the robust ANCOVA of two groups, R WRS2::ancova, or WRS2::ancboot with
  p_value_by="bootstrap" (F7);
* p_value_by="bootstrap" with one group column: R WRS2::yuenbt (2 groups) or WRS2::t1waybt (3 or more) (F18).

Every number is WRS2's (or R's own p.adjust() for Hochberg's adjustment); nothing is worked out here. WRS2 (GPL-3) runs
in R, a separate program.
"""

from __future__ import annotations

import math

import narwhals as nw
import numpy as np

from .._errors import SimplydataError
from .trimmed import _flat, percent_words

STEP = "compare_averages_of"
BOOTSTRAP_RESAMPLES = 599  # WRS2's own default nboot of yuenbt, t1waybt and ancboot
FACTORIAL = {2: "t2way", 3: "t3way"}
GRID = ("WRS2 finds each p-value in steps of 0.001 (it tries 0.001, 0.002 ... until the test passes its critical "
        "value), so 0.001 stands for 0.001 or less")


def _quoted(name) -> str:
    return f'"{name}"'


def _trim_words(trim) -> str:
    """The based_on= value that gives this trim, for calls in advice."""
    return "trimmed averages" if trim == 0.2 else f"trimmed averages {trim * 100:g}"


def _values(found, key):
    return [float(v) for v in np.atleast_1d(found[key])]


def _stopped_message(found):
    stopped = found.get("stopped") if isinstance(found, dict) else None
    return None if stopped is None else str(np.atleast_1d(stopped)[0]).strip()


def _grid_clause(p, null):
    """The p-value clause of t2way and t3way, whose p-values come in steps of 0.001."""
    from .summaries import _p_clause

    if p <= 0.001:
        return f"at most 1 of 1000 studies would show this much if {null} (p = 0.001 or less, WRS2's smallest step)"
    if p >= 0.999:
        return f"almost all studies would show this much if {null} (p = 0.999 or more, WRS2's largest step)"
    return _p_clause(p, null)


# ---------------------------------------------------------------------------------------------- the options
def check_options(table, column, for_each, trim, based_on, *, test_method, sided, p_value_by, resamples, with_seed,
                  same_within, not_lower, not_higher, in_order, matched_by, grouped_by, allowing_for, level):
    """compare_averages_of with allowing_for=, p_value_by="bootstrap", resamples=, or trimmed averages with matched_by= or
    a list of group columns: the options checked, then the WRS2 function that fits."""
    from .stat_tests import _list_words, _no_sides

    if allowing_for is not None and trim is None:
        using = (f'["{for_each}", "{allowing_for}"]' if isinstance(for_each, str) and isinstance(allowing_for, str)
                 else '["breakfast", "hours"]')
        raise SimplydataError(
            f'allowing_for= on {STEP} is the robust ANCOVA of trimmed averages (R WRS2::ancova), so it goes with '
            'based_on="trimmed averages". The classic ANCOVA, on averages, is a model with one test for each column:\n'
            f'  table.explain("{column}", using={using}, table_of_tests="type 2")')
    bootstrap = p_value_by == "bootstrap"
    if bootstrap and trim is None:
        raise SimplydataError('p_value_by="bootstrap" goes with based_on="trimmed averages" (the bootstrap tests of '
                              'WRS2). For the averages, the p-value from shuffling the group labels is '
                              'p_value_by="shuffling".')
    if p_value_by not in ("formula", "bootstrap"):
        if p_value_by == "shuffling":
            raise SimplydataError('p_value_by="shuffling" shuffles the averages, not the trimmed averages; with '
                                  f'based_on="{based_on}" leave out p_value_by= or use p_value_by="bootstrap".')
        table._check_choice(STEP, "p_value_by", p_value_by, ("formula", "shuffling", "bootstrap"))
    if isinstance(resamples, bool) or not isinstance(resamples, (int, np.integer)) or resamples < 1:
        raise SimplydataError(f"resamples= needs a whole number above 0, such as resamples={BOOTSTRAP_RESAMPLES} "
                              "(WRS2's own default).")
    if resamples != BOOTSTRAP_RESAMPLES and not bootstrap:
        raise SimplydataError('resamples= is the number of bootstrap resamples, so it goes with p_value_by="bootstrap" '
                              f"(and based_on=\"trimmed averages\"); leave it out here.")
    if isinstance(with_seed, bool) or not isinstance(with_seed, (int, np.integer)):
        raise SimplydataError("with_seed= needs a whole number, such as with_seed=1.")
    given = [name for name, value in (("test_method=", None if test_method == "yuen" else test_method),
                                      ("same_within=", same_within), ("not_lower=", not_lower),
                                      ("not_higher=", not_higher), ("in_order=", in_order),
                                      ("grouped_by=", grouped_by)) if value is not None]
    if given:
        raise SimplydataError(f'{_list_words(given)} cannot be used with based_on="{based_on}" here: the tests on '
                              "trimmed averages ask whether the groups differ, and WRS2 chooses the test from the "
                              f"design. Leave out {_list_words(given)}.")
    _no_sides(sided, "the tests of WRS2 on trimmed averages look for a difference either way")
    if allowing_for is not None:
        if matched_by is not None or not isinstance(for_each, str):
            raise SimplydataError("allowing_for= compares two groups of one for_each_group_in= column at values of the "
                                  "allowing_for= column (R WRS2::ancova); leave out matched_by= and give one group "
                                  "column.")
        if level != 95:
            raise SimplydataError(f"interval={level:g} cannot be used here: R WRS2::ancova and ancboot fix their "
                                  "intervals at 95 %. Leave out interval=.")
        if bootstrap and with_seed != 1:
            raise SimplydataError(
                f"with_seed={with_seed} has no effect here: WRS2::ancboot always uses its own fixed seed (R "
                "set.seed(2), inside WRS2's linconb), so its numbers repeat exactly whatever seed is given. Leave out "
                "with_seed=. To see how much the numbers move, change resamples= instead.")
        return ancova(table, column, for_each, allowing_for, trim, bootstrap, int(resamples))
    if bootstrap and (matched_by is not None or not isinstance(for_each, str)):
        raise SimplydataError('p_value_by="bootstrap" works with one group column (R WRS2::yuenbt for 2 groups, '
                              "t1waybt for 3 or more) or with allowing_for= (WRS2::ancboot); WRS2's other bootstrap "
                              "tests are not offered here. Leave out p_value_by= for the test of this design.")
    if level != 95:
        raise SimplydataError(f"interval={level:g} cannot be used here: "
                              + ("R WRS2::yuenbt fixes its interval at 95 %" if bootstrap else
                                 "the ANOVAs of WRS2 on trimmed averages give p-values, not intervals")
                              + ". Leave out interval=.")
    if matched_by is not None:
        return matched(table, column, for_each, matched_by, trim)
    if isinstance(for_each, (list, tuple)):
        return factorial(table, column, list(for_each), trim)
    example = (f'table.{STEP}("clover", for_each_group_in="field", based_on="trimmed averages", '
               'p_value_by="bootstrap")   (with sdata.get_example("meadow"))')
    groups = table._groups(STEP, column, for_each, example)
    return bootstrap_groups(table, column, for_each, groups, trim, int(resamples), int(with_seed))


# ---------------------------------------------------------------------------------------------- F4: two or three columns
def factorial(table, column, columns, trim):
    """compare_averages_of(for_each_group_in=[2 or 3 columns], based_on="trimmed averages"): R WRS2::t2way / t3way."""
    from .._r import r_call
    from .model_tools import _group_order
    from .stat_tests import _label, _labels_apart, _list_words, _lost_groups_note, _num, _skipped_note

    example = (f'table.{STEP}("marks", for_each_group_in=["breakfast", "class"], based_on="trimmed averages")   '
               '(with sdata.get_example("school"))')
    if not isinstance(column, str) or not all(isinstance(c, str) for c in columns):
        raise SimplydataError(f"{STEP}() needs the column and the group columns as names in quotes.\nFor example, "
                              f"{example}")
    if len(columns) not in FACTORIAL:
        raise SimplydataError(f"based_on=\"trimmed averages\" compares 2 or 3 group columns at once (R WRS2::t2way and "
                              f"t3way); {len(columns)} were given. For one column, give it as a name in quotes.\n"
                              f"For example, {example}")
    if len(set(columns + [column])) < len(columns) + 1:
        raise SimplydataError("The column and the for_each_group_in= columns must all be different.")
    table._need_columns(column, *columns)
    frame = table._number_frame(STEP, [column])
    kept = frame.select(column, *columns).drop_nulls()
    if kept[column].dtype.is_float():
        kept = kept.filter(~nw.col(column).is_nan())
    _skipped_note(len(frame) - len(kept), [column, *columns])
    for c in columns:
        _labels_apart(c, set(kept[c].to_list()))
        _lost_groups_note(c, frame[c].to_list(), kept[c].to_list())
    y = kept[column].to_numpy().astype(float)
    labels = {c: [_label(v) for v in kept[c].to_list()] for c in columns}
    order = {c: _group_order(labels[c]) for c in columns}
    for c in columns:
        if len(order[c]) < 2:
            raise SimplydataError(f'"{c}" needs at least 2 groups; it has {len(order[c])}.')
    counts = {}
    for key in zip(*(labels[c] for c in columns)):
        counts[key] = counts.get(key, 0) + 1
    import itertools

    every = list(itertools.product(*(order[c] for c in columns)))
    missing = [k for k in every if counts.get(k, 0) == 0]
    if missing:
        named = " and ".join(f'{c} "{v}"' for c, v in zip(columns, missing[0]))
        raise SimplydataError(f"R WRS2::{FACTORIAL[len(columns)]} needs rows in every combination of the groups (a full "
                              f"design), but {named} has none"
                              + (f" ({len(missing)} combinations are empty)" if len(missing) > 1 else "")
                              + ". Leave out the groups with no rows (table.remove_rows_where(...)), or compare one "
                                "group column at a time.")
    small = [k for k in every if counts[k] < 2]
    if small:
        named = " and ".join(f'{c} "{v}"' for c, v in zip(columns, small[0]))
        raise SimplydataError(f"R WRS2::{FACTORIAL[len(columns)]} needs at least 2 values in every combination of the "
                              f"groups, to work out the spread of its trimmed average; {named} has 1. Leave out that "
                              "group, or compare one group column at a time.")
    names = ("a", "b", "c")[:len(columns)]
    frame_code = "d <- data.frame(y = y, " + ", ".join(f"{n} = factor({n}, levels = l{n})" for n in names) + "); "
    formula = "y ~ " + " * ".join(names)
    if len(columns) == 2:
        keys = ("Qa", "Qb", "Qab"), ("A.p.value", "B.p.value", "AB.p.value")
        terms = [columns[0], columns[1], f"{columns[0]} : {columns[1]}"]
    else:
        keys = (("Qa", "Qb", "Qc", "Qab", "Qac", "Qbc", "Qabc"),
                ("A.p.value", "B.p.value", "C.p.value", "AB.p.value", "AC.p.value", "BC.p.value", "ABC.p.value"))
        a, b, c = columns
        terms = [a, b, c, f"{a} : {b}", f"{a} : {c}", f"{b} : {c}", f"{a} : {b} : {c}"]
    q_code = "c(" + ", ".join(f"f${k}" for k in keys[0]) + ")"
    p_code = "c(" + ", ".join(f"f${k}" for k in keys[1]) + ")"
    function = FACTORIAL[len(columns)]
    # t2way and t3way turn the data into a text matrix (as.matrix), which rounds each number to R's digits option (7
    # by default), so it is set to 15 for the call and set back after
    found = r_call(
        frame_code + "old_digits <- options(digits = 15); tryCatch({ "
        f"f <- WRS2::{function}({formula}, data = d, tr = tr); "
        f"m <- stats::aggregate(y ~ {' + '.join(names)}, data = d, FUN = mean, trim = tr); "
        f"list(q = {q_code}, p = {p_code}, m = m$y, "
        + ", ".join(f"m{n} = as.character(m${n})" for n in names) + ") }, "
        "error = function(e) list(stopped = conditionMessage(e)), finally = options(old_digits))",
        packages=("WRS2",), source=f"WRS2::{function}",
        what=f"The {len(columns)}-way ANOVA on trimmed averages (R WRS2::{function})",
        python_note="SciPy and statsmodels have no ANOVA of two or more group columns on trimmed averages",
        y=y, tr=float(trim),
        **{n: np.array(labels[c], dtype=str) for n, c in zip(names, columns)},
        **{f"l{n}": np.array(order[c], dtype=str) for n, c in zip(names, columns)})
    message = _stopped_message(found)
    if message is not None:
        if "incomplete" in message.lower():
            raise SimplydataError(f"R WRS2::{function} needs rows in every combination of the groups (a full design); "
                                  "leave out the groups with no rows, or compare one group column at a time.")
        raise SimplydataError(_flat(trim) if ("singular" in message or "Winsorized" in message)
                              else f"R stopped with: {message}")
    q, p = _values(found, "q"), _values(found, "p")
    if not all(math.isfinite(v) for v in q + p):
        raise SimplydataError(_flat(trim))
    pct = percent_words(trim)
    kind = "two-way" if len(columns) == 2 else "three-way"
    test = f"{kind} ANOVA on {pct} trimmed averages (Wilcox)"
    cells = list(zip(*(np.atleast_1d(found[f"m{n}"]) for n in names)))
    means = _values(found, "m")
    print(f'Comparing the {pct} trimmed average "{column}" across {_list_words(_quoted(c) for c in columns)} '
          f"({len(y)} rows in {len(every)} groups), with a {kind} ANOVA on trimmed averages, run in R as "
          f"WRS2::{function}(tr = {trim:g}).")
    print("  trimmed average in each group: "
          + ", ".join(f"{' and '.join(str(v) for v in cell)} {_num(m)}" for cell, m in zip(cells, means)))
    rows = []
    for term, stat, pv in zip(terms, q, p):
        interaction = " : " in term
        null = ("the differences were truly the same in every group" if interaction
                else "the trimmed averages truly did not differ")
        what = "the interaction " + term if interaction else f'"{term}"'
        print(f"  {what}: Q = {_num(stat)}; {_grid_clause(pv, null)}.")
        rows.append({"term": term, "test": test, "statistic name": "Q", "statistic": stat, "p-value": pv})
    print(f"Method: Johansen's test of each term (Q), which sets aside the lowest and highest {pct} of each group, so "
          "a few extreme values matter less, and does not assume the groups have the same spread. "
          f"{GRID}.")
    if any(pv >= 0.05 for pv in p):
        print("A large p-value does not show that there is no difference, only that the data cannot tell.")
    return table._rows_table(rows)


# ---------------------------------------------------------------------------------------------- F5 and F19: matched_by=
def _matched_layout(table, column, for_each, matched_by, step):
    """The rows of a design with matched_by=, as WRS2 needs them: each name measured once in every group of the column
    that changes within a name; names with a group missing are left out (with a note), as afex does."""
    from .stat_tests import _list_words
    from .model_tools import _group_order

    y, ids, groups, within, between, columns = table._matched_rows(column, for_each, matched_by)
    if len(within) > 1:
        a, b = within[:2]
        raise SimplydataError(
            f'{_list_words(_quoted(c) for c in within)} both change within each "{matched_by}" (a within-within '
            "design). WRS2 on CRAN has no ANOVA on trimmed averages for two such columns (the functions are only in "
            "Wilcox's own WRS, which is not on CRAN). Instead:\n"
            f'  the one-column test inside each group of "{b}": table.keep_rows_where("{b}", is_equal_to=...), then '
            f'table.{step}("{column}", for_each_group_in="{a}", matched_by="{matched_by}", based_on="trimmed '
            'averages")\n'
            f'  or the usual repeated-measures ANOVA on averages (R afex): table.compare_averages_of("{column}", '
            f'for_each_group_in=["{a}", "{b}"], matched_by="{matched_by}")')
    if len(between) > 1:
        raise SimplydataError(f'R WRS2::bwtrim takes one column that changes within each "{matched_by}" and one that '
                              f"does not; {_list_words(_quoted(c) for c in between)} all stay the same within each "
                              f'"{matched_by}". Give one of them, or leave out based_on= for the mixed ANOVA on '
                              "averages (R afex).")
    w = within[0]
    levels = _group_order(groups[w])
    seen = {}
    for person, g in zip(ids, groups[w]):
        key = (person, g)
        if key in seen:
            raise SimplydataError(f'"{person}" has more than one row in group "{g}" of "{w}". matched_by= needs one '
                                  f'row for each "{matched_by}" in each group; join the rows first, for example with '
                                  f'table.find_average_of("{column}", for_each_group_in=["{matched_by}", "{w}"]).')
        seen[key] = True
    people = list(dict.fromkeys(ids))
    complete = [person for person in people if all((person, g) in seen for g in levels)]
    left_out = len(people) - len(complete)
    if left_out:
        print(f'Note: {left_out} "{matched_by}" left out (not measured in every group of "{w}"); WRS2 needs each '
              f'"{matched_by}" in every group.')
    keep = set(complete)
    rows = [(person, g, value, groups[between[0]][i] if between else None)
            for i, (person, g, value) in enumerate(zip(ids, groups[w], y)) if person in keep]
    return rows, w, levels, (between[0] if between else None), complete


def matched(table, column, for_each, matched_by, trim):
    """compare_averages_of(matched_by=, based_on="trimmed averages"): R WRS2::rmanova (one column that changes within a
    name) or WRS2::bwtrim (one that changes and one that does not)."""
    rows, w, levels, b, people = _matched_layout(table, column, for_each, matched_by, STEP)
    if len(people) < 2:
        raise SimplydataError(f'WRS2 needs at least 2 "{matched_by}" measured in every group of "{w}"; there '
                              f"{'is' if len(people) == 1 else 'are'} {len(people)}.")
    if b is None:
        return _rmanova(table, column, w, matched_by, levels, rows, people, trim)
    return _bwtrim(table, column, w, b, matched_by, levels, rows, people, trim)


def _rmanova(table, column, w, matched_by, levels, rows, people, trim):
    from .._r import r_call
    from .stat_tests import ALIKE, _list_words, _num, _p_sentence, _whole

    rows = sorted(rows, key=lambda r: (people.index(r[0]), levels.index(r[1])))
    y = np.array([r[2] for r in rows], dtype=float)
    g = np.array([r[1] for r in rows], dtype=str)
    blocks = np.array([r[0] for r in rows], dtype=str)
    found = r_call(
        "tryCatch({ f <- WRS2::rmanova(y, g, b, tr = tr); "
        "list(F = f$test, df1 = f$df1, df2 = f$df2, p = f$p.value, "
        "m = unname(sapply(lv, function(v) mean(y[g == v], trim = tr)))) }, "
        "error = function(e) list(stopped = conditionMessage(e)))",
        packages=("WRS2",), source="WRS2::rmanova",
        what="The repeated-measures ANOVA on trimmed averages (R WRS2::rmanova)",
        python_note="SciPy and statsmodels have no repeated-measures test of trimmed averages",
        y=y, g=g, b=blocks, lv=np.array(levels, dtype=str), tr=float(trim))
    message = _stopped_message(found)
    if message is not None:
        raise SimplydataError(f"R stopped with: {message}")
    f, df1, df2, p = (_values(found, k)[0] for k in ("F", "df1", "df2", "p"))
    if not all(math.isfinite(v) for v in (f, df1, df2, p)):
        raise SimplydataError(_flat(trim).replace("at least one group", f'at least one group of "{w}"'))
    means = _values(found, "m")
    pct = percent_words(trim)
    row = {"test": f"repeated-measures ANOVA on {pct} trimmed averages (Wilcox)",
           "what it compares": f'the {pct} trimmed average of "{column}" in each "{w}" ({", ".join(levels)}), '
                               f'the same "{matched_by}" in each',
           "statistic name": "F", "statistic": f, "degrees of freedom 1": df1, "degrees of freedom 2": df2,
           "p-value": p}
    for name, m in zip(levels, means):
        row[f"trimmed average in {name}"] = m
    print(f'The {pct} trimmed average "{column}" is {_list_words(f"{_num(m)} in {n}" for n, m in zip(levels, means))} '
          f'({len(people)} "{matched_by}" measured in every group).')
    print(_p_sentence(p, *ALIKE))
    print(f"Test: repeated-measures ANOVA on {pct} trimmed averages (F = {_num(f)}, df = {_num(df1)} and "
          f"{_num(df2)}), which sets aside the lowest and highest {pct} of each group, so a few extreme values matter "
          "less. Its degrees of freedom are adjusted by an estimate of Huynh and Feldt's epsilon from the Winsorised "
          f"values, so it does not assume the differences between the groups are equally spread (sphericity); R "
          f"WRS2::rmanova(tr = {trim:g}).")
    if len(levels) > 2:
        print(f'To see which groups differ: table.compare_each_pair_of("{column}", for_each_group_in="{w}", '
              f'matched_by="{matched_by}", based_on="{_trim_words(trim)}").')
    return table._result_table(row)


def _bwtrim(table, column, w, b, matched_by, levels, rows, people, trim):
    from .._r import r_call
    from .model_tools import _group_order
    from .stat_tests import _list_words, _num, _whole

    between_of = {}
    for person, _, _, group in rows:
        between_of[person] = group
    b_levels = _group_order(between_of.values())
    sizes = {g: sum(1 for v in between_of.values() if v == g) for g in b_levels}
    small = [g for g, n in sizes.items() if n < 2]
    if small:
        raise SimplydataError(f'R WRS2::bwtrim needs at least 2 "{matched_by}" in each group of "{b}" to work out the '
                              f"spread of its trimmed averages; {_list_words(_quoted(g) for g in small)} "
                              f"{'has' if len(small) == 1 else 'have'} fewer.")
    if len(set(sizes.values())) > 1:
        counts = ", ".join(f'{n} in "{g}"' for g, n in sizes.items())
        raise SimplydataError(
            f'The groups of "{b}" have different numbers of "{matched_by}" ({counts}). R WRS2::bwtrim (version 1.1.7) '
            "then uses the size of the first group for every group, so even the order of "
            "the group names changes its answer. simplydata does not change WRS2's maths, so it stops here. "
            f'With the same number of "{matched_by}" in each group of "{b}", bwtrim fits. Otherwise:\n'
            f'  the mixed ANOVA on averages (R afex): table.compare_averages_of("{column}", for_each_group_in=["{w}", '
            f'"{b}"], matched_by="{matched_by}")\n'
            f'  or the test on trimmed averages inside each group of "{b}": table.keep_rows_where("{b}", '
            f'is_equal_to=...), then table.compare_averages_of("{column}", for_each_group_in="{w}", '
            f'matched_by="{matched_by}", based_on="{_trim_words(trim)}")')
    # WRS2::bwtrim splits the values by group and then by time, so each person must come in the same place in every
    # group of the within column: the rows go in sorted by group, person and time
    rows = sorted(rows, key=lambda r: (b_levels.index(r[3]), people.index(r[0]), levels.index(r[1])))
    found = r_call(
        "d <- data.frame(y = y, b = factor(bg, levels = lb), w = factor(wg, levels = lw), id = factor(id)); "
        "tryCatch({ f <- WRS2::bwtrim(y ~ b * w, id = id, data = d, tr = tr); "
        "m <- stats::aggregate(y ~ b + w, data = d, FUN = mean, trim = tr); "
        "list(q = c(f$Qa, f$Qb, f$Qab), p = c(f$A.p.value, f$B.p.value, f$AB.p.value), "
        "df1 = c(f$A.df[1], f$B.df[1], f$AB.df[1]), df2 = c(f$A.df[2], f$B.df[2], f$AB.df[2]), "
        "within = f$varnames[3], m = m$y, mb = as.character(m$b), mw = as.character(m$w)) }, "
        "error = function(e) list(stopped = conditionMessage(e)))",
        packages=("WRS2",), source="WRS2::bwtrim",
        what="The mixed ANOVA on trimmed averages (R WRS2::bwtrim)",
        python_note="SciPy and statsmodels have no mixed design on trimmed averages",
        y=np.array([r[2] for r in rows], dtype=float), bg=np.array([r[3] for r in rows], dtype=str),
        wg=np.array([r[1] for r in rows], dtype=str), id=np.array([r[0] for r in rows], dtype=str),
        lb=np.array(b_levels, dtype=str), lw=np.array(levels, dtype=str), tr=float(trim))
    message = _stopped_message(found)
    if message is not None:
        raise SimplydataError(f"R stopped with: {message}")
    if str(np.atleast_1d(found["within"])[0]) != "w":
        raise SimplydataError(f'R WRS2::bwtrim did not read "{w}" as the column that changes within each '
                              f'"{matched_by}"; check that each "{matched_by}" has one row in each group of "{w}".')
    q, p, df1, df2 = (_values(found, k) for k in ("q", "p", "df1", "df2"))
    if not all(math.isfinite(v) for v in q + p + df2):
        raise SimplydataError(_flat(trim))
    pct = percent_words(trim)
    test = f"mixed ANOVA on {pct} trimmed averages (Wilcox)"
    terms = [b, w, f"{b} : {w}"]
    print(f'Comparing the {pct} trimmed average "{column}" with a mixed ANOVA on trimmed averages: {len(people)} '
          f'"{matched_by}" each measured in every group of "{w}", in groups of "{b}"; run in R as '
          f"WRS2::bwtrim(tr = {trim:g}).")
    print("  trimmed average in each group: "
          + ", ".join(f"{gb} and {gw} {_num(m)}" for gb, gw, m in zip(np.atleast_1d(found["mb"]),
                                                                       np.atleast_1d(found["mw"]), _values(found, "m"))))
    rows_out = []
    for term, stat, pv, d1, d2 in zip(terms, q, p, df1, df2):
        interaction = " : " in term
        null = ("the differences were truly the same in every group" if interaction
                else "the trimmed averages truly did not differ")
        what = "the interaction " + term if interaction else f'"{term}"'
        from .summaries import _p_clause

        print(f"  {what}: Q = {_num(stat)}, df = {_whole(d1)} and {_num(d2)}; {_p_clause(pv, null)}.")
        rows_out.append({"term": term, "test": test, "statistic name": "Q", "statistic": stat,
                         "degrees of freedom 1": d1, "degrees of freedom 2": d2, "p-value": pv})
    print(f"Method: Johansen's test of each term (Q, against the F distribution with these degrees of freedom), which "
          f"sets aside the lowest and highest {pct} of each group, so a few extreme values matter less, and does not "
          "assume the groups have the same spread. WRS2's follow-up tests of this design (sppba, sppbb, sppbi) "
          "compare M-estimators by default, not trimmed averages, so they are not offered; compare the pairs inside "
          f'each group of "{b}" instead: table.keep_rows_where("{b}", is_equal_to=...), then '
          f'table.compare_each_pair_of("{column}", for_each_group_in="{w}", matched_by="{matched_by}", '
          f'based_on="{_trim_words(trim)}").')
    if any(pv >= 0.05 for pv in p):
        print("A large p-value does not show that there is no difference, only that the data cannot tell.")
    return table._rows_table(rows_out)


def matched_pairs(table, column, for_each, matched_by, trim):
    """compare_each_pair_of(matched_by=, based_on="trimmed averages"): R WRS2::rmmcp, each pair on the trimmed average
    of the differences, p-values adjusted by Hochberg's method (R p.adjust)."""
    from .._r import r_call
    from .stat_tests import _interval_words, _num
    from .summaries import _p_shown

    step = "compare_each_pair_of"
    if isinstance(for_each, (list, tuple)):
        raise SimplydataError(
            f"{step}() with matched_by= compares the pairs of one column that changes within each "
            f'"{matched_by}". For a mixed design, compare the pairs inside each group of the other column: '
            f'table.keep_rows_where(...), then table.{step}("{column}", for_each_group_in=..., '
            f'matched_by="{matched_by}", based_on="{_trim_words(trim)}"). WRS2\'s own follow-up tests of mixed designs '
            "(sppba, sppbb, sppbi) compare M-estimators by default, not trimmed averages, so they are not offered.")
    rows, w, levels, b, people = _matched_layout(table, column, for_each, matched_by, step)
    if b is not None:  # one column only, so nothing can be between
        raise SimplydataError(f'"{w}" must change within each "{matched_by}".')
    if len(people) < 2:
        raise SimplydataError(f'WRS2 needs at least 2 "{matched_by}" measured in every group of "{w}".')
    rows = sorted(rows, key=lambda r: (people.index(r[0]), levels.index(r[1])))
    found = r_call(
        "tryCatch({ f <- WRS2::rmmcp(y, g, b, tr = tr); c1 <- f$comp; "
        "list(i = match(f$fnames[c1[, 1]], lv), j = match(f$fnames[c1[, 2]], lv), d = c1[, 'psihat'], "
        "lo = c1[, 'ci.lower'], hi = c1[, 'ci.upper'], p = c1[, 'p.value'], "
        "ph = stats::p.adjust(c1[, 'p.value'], method = 'hochberg')) }, "
        "error = function(e) list(stopped = conditionMessage(e)))",
        packages=("WRS2",), source="WRS2::rmmcp", what="The pairs of matched trimmed averages (R WRS2::rmmcp)",
        python_note="SciPy and statsmodels have no pairwise test of matched trimmed averages",
        y=np.array([r[2] for r in rows], dtype=float), g=np.array([r[1] for r in rows], dtype=str),
        b=np.array([r[0] for r in rows], dtype=str), lv=np.array(levels, dtype=str), tr=float(trim))
    message = _stopped_message(found)
    if message is not None:
        raise SimplydataError(f"R stopped with: {message}")
    d, p = _values(found, "d"), _values(found, "p")
    if not all(math.isfinite(v) for v in d + p):
        raise SimplydataError(_flat(trim).replace("the values of at least one group are",
                                                  "the differences of at least one pair are"))
    pct = percent_words(trim)
    out = []
    pairs = len(d)
    for i, j, dv, lo, hi, pv, ph in zip(*(np.atleast_1d(found[k]) for k in ("i", "j", "d", "lo", "hi", "p", "ph"))):
        a, c = levels[int(i) - 1], levels[int(j) - 1]
        out.append({"group 1": a, "group 2": c,
                    "test": f"test of the {pct} trimmed average of the differences (WRS2::rmmcp)",
                    "trimmed average of the differences": float(dv),
                    "difference 95 % CI low": float(lo), "difference 95 % CI high": float(hi),
                    "p-value": float(pv), "p-value (Hochberg)": float(ph)})
    print(f'Each pair of "{w}" groups compared on the {pct} trimmed average of the differences in "{column}", '
          f'"{matched_by}" by "{matched_by}" ({len(people)} measured in every group), run in R as WRS2::rmmcp(tr = '
          f"{trim:g}): {pairs} pair{'s' if pairs != 1 else ''}. The p-values are adjusted with Hochberg's method (R "
          "p.adjust(method = \"hochberg\"), as the pairs of independent groups on trimmed averages are; rmmcp's own "
          "critical values are not used, as the step of WRS2 1.1.7 that sets them reads the group numbers, not the "
          "p-values); it keeps the "
          "chance of any false alarm at most 5 % when the tests are independent or go up and down together. Each 95 % "
          f"interval is WRS2's, worked out at 1 - 0.05 / {pairs} (Bonferroni), so together they hold for all the "
          "pairs at once.")
    for row in out:
        diff = row["trimmed average of the differences"]
        print(f"  {row['group 1']} vs {row['group 2']}: {row['group 1']} is {_num(abs(diff))} "
              f"{'higher' if diff > 0 else 'lower'} (the trimmed average of the differences; 95 % CI "
              f"{_interval_words(row['difference 95 % CI low'], row['difference 95 % CI high'])}); Hochberg-adjusted "
              f"{_p_shown(row['p-value (Hochberg)'])}.")
    frame = nw.from_dict({key: [r[key] for r in out] for key in out[0]}, backend=table._frame.implementation)
    return table._new_table(frame)


# ---------------------------------------------------------------------------------------------- F7: ANCOVA
def ancova(table, column, for_each, allowing_for, trim, bootstrap, resamples):
    """compare_averages_of(allowing_for=, based_on="trimmed averages"): R WRS2::ancova, or WRS2::ancboot with
    p_value_by="bootstrap"."""
    from .._r import r_call
    from .stat_tests import _interval_words, _labels_apart, _lost_groups_note, _num, _skipped_note
    from .summaries import _p_shown

    example = (f'table.{STEP}("marks", for_each_group_in="breakfast", allowing_for="hours", '
               'based_on="trimmed averages")   (with sdata.get_example("school"))')
    for name, value in (("the column", column), ("for_each_group_in=", for_each), ("allowing_for=", allowing_for)):
        if not isinstance(value, str):
            raise SimplydataError(f"{STEP}() needs {name} as a column name in quotes.\nFor example, {example}")
    if len({column, for_each, allowing_for}) < 3:
        raise SimplydataError("The column, for_each_group_in= and allowing_for= must be three different columns.")
    frame = table._number_frame(STEP, [column, allowing_for])
    kept = frame.select(column, for_each, allowing_for).drop_nulls()
    for c in (column, allowing_for):
        if kept[c].dtype.is_float():
            kept = kept.filter(~nw.col(c).is_nan())
    _skipped_note(len(frame) - len(kept), [column, for_each, allowing_for])
    labels = _labels_apart(for_each, kept[for_each].to_list())
    _lost_groups_note(for_each, frame[for_each].to_list(), kept[for_each].to_list())
    from .model_tools import _group_order

    order = _group_order(labels)
    if len(order) != 2:
        raise SimplydataError(f'allowing_for= compares 2 groups (R WRS2::ancova takes two); "{for_each}" has '
                              f"{len(order)}. Keep two groups first (table.keep_rows_where(...)), or use the classic "
                              f'ANCOVA of any number of groups: table.explain("{column}", using=["{for_each}", '
                              f'"{allowing_for}"], table_of_tests="type 2").')
    function = "ancboot" if bootstrap else "ancova"
    found = r_call(
        "d <- data.frame(y = y, g = factor(g, levels = lv), x = x); w <- character(0); "
        "tryCatch({ "
        + ("f <- withCallingHandlers(WRS2::ancboot(y ~ g + x, data = d, tr = tr, nboot = nb), "
           if bootstrap else "f <- withCallingHandlers(WRS2::ancova(y ~ g + x, data = d, tr = tr), ")
        + "warning = function(v) { w <<- c(w, conditionMessage(v)); invokeRestart('muffleWarning') }); "
        "list(pt = f$evalpts, n1 = f$n1, n2 = f$n2, d = f$trDiff, lo = f$ci.low, hi = f$ci.hi, t = f$test, "
        "p = f$p.vals, lv = f$faclevels, w = w) }, "
        "error = function(e) list(stopped = conditionMessage(e), w = w))",
        packages=("WRS2",), source=f"WRS2::{function}",
        what=f"The ANCOVA on trimmed averages (R WRS2::{function})",
        python_note="SciPy and statsmodels have no ANCOVA on trimmed averages",
        y=kept[column].to_numpy().astype(float), g=np.array(labels, dtype=str),
        x=kept[allowing_for].to_numpy().astype(float), lv=np.array(order, dtype=str), tr=float(trim),
        nb=int(resamples))
    warned = [str(v) for v in np.atleast_1d(found.get("w", []))] if isinstance(found, dict) else []
    message = _stopped_message(found)
    if message is not None or any("no non-missing arguments to m" in v for v in warned):
        raise SimplydataError(
            f'R WRS2::{function} chooses up to 5 values of "{allowing_for}" where both groups have at least 12 rows '
            f'close by (within one R mad() of the value: the median absolute deviation of the group\'s own '
            f'"{allowing_for}", times 1.4826); here no value of "{allowing_for}" has that many rows of '
            f'both "{order[0]}" and "{order[1]}" close by, so it cannot compare them. It needs more rows, or groups '
            f'whose "{allowing_for}" values overlap more; the classic ANCOVA on averages is '
            f'table.explain("{column}", using=["{for_each}", "{allowing_for}"], table_of_tests="type 2").')
    points, n1, n2, d, lo, hi, t, p = (_values(found, k) for k in ("pt", "n1", "n2", "d", "lo", "hi", "t", "p"))
    first, second = (str(v) for v in np.atleast_1d(found["lv"]))
    if not all(math.isfinite(v) for v in d + p + t):
        raise SimplydataError(_flat(trim).replace("at least one group", "the rows close by one of the values"))
    pct = percent_words(trim)
    test = (f"Yuen's {'bootstrap ' if bootstrap else ''}test of {pct} trimmed averages at this value "
            f"(WRS2::{function})")
    rows = []
    for v, a, b, dv, low, high, tv, pv in zip(points, n1, n2, d, lo, hi, t, p):
        row = {allowing_for: v, "group 1": first, "group 2": second, "test": test, "difference": dv,
               "difference 95 % CI low": low, "difference 95 % CI high": high, "statistic name": "t",
               "statistic": tv, "p-value": pv, f"rows close by in {first}": int(a),
               f"rows close by in {second}": int(b)}
        if bootstrap:
            row["p-value by"] = f"bootstrap, {resamples} resamples, WRS2's own seed 2"
        rows.append(row)
    print(f'Comparing the {pct} trimmed average "{column}" of {first} and {second} at {len(points)} values of '
          f'"{allowing_for}" chosen by WRS2 (an ANCOVA on trimmed averages, R WRS2::{function}(tr = {trim:g}'
          + (f", nboot = {resamples}" if bootstrap else "") + ")). At each value, the rows whose "
          f'"{allowing_for}" lies close by are compared with Yuen\'s test, so the two groups need not follow straight '
          "or parallel lines.")
    print(f'WRS2 takes the values from the larger group\'s "{allowing_for}": the lowest and the highest at which both '
          "groups have at least 12 rows close by, and 3 more spread evenly by rank between them (fewer than 5 when a "
          f'value comes twice, as it is kept once). A row is close by when its "{allowing_for}" is within one R mad() '
          f'of the value: the median absolute deviation of its own group\'s "{allowing_for}", times 1.4826, so that '
          "for bell-shaped data it matches the standard deviation.")
    for row in rows:
        diff = row["difference"]
        print(f'  {allowing_for} = {_num(row[allowing_for])}: {first} is {_num(abs(diff))} '
              f"{'higher' if diff > 0 else 'lower'} (95 % CI {_interval_words(row['difference 95 % CI low'], row['difference 95 % CI high'])}); "
              f"{_p_shown(row['p-value'])} ({row[f'rows close by in {first}']} and "
              f"{row[f'rows close by in {second}']} rows close by).")
    if bootstrap:
        print(f"The p-values and intervals come from {resamples} bootstrap resamples. WRS2 always uses its own fixed "
              "seed here (R set.seed(2), inside WRS2's linconb), so the numbers repeat exactly and with_seed= has no "
              "effect; another number of resamples gives slightly different numbers. The intervals hold for all the "
              f"values at once; each p-value is for its own value of \"{allowing_for}\", not adjusted for the others.")
    else:
        print(f"Each p-value is for its own value of \"{allowing_for}\", not adjusted for the {len(points)} "
              "comparisons; the 95 % intervals hold for all of them at once (the studentized maximum modulus), so an "
              "interval can include 0 while its p-value is below 0.05.")
    frame = nw.from_dict({key: [r[key] for r in rows] for key in rows[0]}, backend=table._frame.implementation)
    return table._new_table(frame)


# ---------------------------------------------------------------------------------------------- F18: bootstrap
def bootstrap_groups(table, column, for_each, groups, trim, resamples, seed):
    """compare_averages_of(based_on="trimmed averages", p_value_by="bootstrap"): R WRS2::yuenbt (2 groups) or
    WRS2::t1waybt (3 or more)."""
    from .._r import r_call
    from .stat_tests import ALIKE, _interval_words, _list_words, _num, _p_sentence
    from .trimmed import SIZE_WORDS

    names = [g[0] for g in groups]
    y = np.concatenate([v for _, v in groups])
    g = np.repeat(np.array(names, dtype=object), [len(v) for _, v in groups]).astype(str)
    pct = percent_words(trim)
    seeded = f"{resamples} bootstrap resamples (R set.seed({seed}), with_seed=)"
    if len(groups) == 2:
        found = r_call(
            "d <- data.frame(y = y, g = factor(g, levels = lv)); "
            "tryCatch({ set.seed(seed); f <- WRS2::yuenbt(y ~ g, data = d, tr = tr, nboot = nb); "
            "list(t = f$test, p = f$p.value, diff = f$diff, lo = f$conf.int[1], hi = f$conf.int[2], "
            "m = unname(sapply(lv, function(v) mean(y[g == v], trim = tr)))) }, "
            "error = function(e) list(stopped = conditionMessage(e)))",
            packages=("WRS2",), source="WRS2::yuenbt", what="Yuen's bootstrap test of trimmed averages (R WRS2::yuenbt)",
            python_note="SciPy and statsmodels have no bootstrap-t test of trimmed averages; without p_value_by= Yuen's "
                        "test runs in SciPy",
            y=y, g=g, lv=np.array(names, dtype=str), tr=float(trim), nb=int(resamples), seed=int(seed))
        message = _stopped_message(found)
        if message is not None:
            raise SimplydataError(_flat(trim) if "Winsorized" in message else f"R stopped with: {message}")
        t, p, diff, low, high = (_values(found, k)[0] for k in ("t", "p", "diff", "lo", "hi"))
        if not all(math.isfinite(v) for v in (t, p, low, high)):
            raise SimplydataError(_flat(trim))
        means = _values(found, "m")
        row = {"test": f"Yuen's bootstrap test ({pct} trimmed averages)",
               "what it compares": f'the {pct} trimmed average of "{column}" in each "{for_each}" ({", ".join(names)})',
               "statistic name": "t", "statistic": t, "p-value": p,
               "p-value by": f"bootstrap, {resamples} resamples, R seed {seed}", "difference": diff,
               "difference 95 % CI low": low, "difference 95 % CI high": high}
        for (n, v), m in zip(groups, means):
            row[f"count in {n}"] = len(v)
            row[f"trimmed average in {n}"] = m
        apart = (f"{names[0]} is {_num(abs(diff))} {'higher' if diff > 0 else 'lower'}" if diff else
                 "the two trimmed averages are the same")
        print(f'The {pct} trimmed average "{column}" is {_num(means[0])} in {names[0]} and {_num(means[1])} in '
              f"{names[1]}: {apart} (95 % bootstrap CI of "
              f"the difference {_interval_words(low, high)}).")
        print(_p_sentence(p))
        print(f"Test: Yuen's test with a bootstrap-t p-value and interval (t = {_num(t)}), which sets aside the lowest "
              f"and highest {pct} of each group, so a few extreme values matter less, and does not assume the groups "
              f"have the same spread; R WRS2::yuenbt(tr = {trim:g}, nboot = {resamples}). The p-value and the "
              f"interval come from {seeded}, so they are random: another seed gives slightly different numbers.")
        return table._result_table(row)
    found = r_call(
        "d <- data.frame(y = y, g = factor(g, levels = lv)); "
        "tryCatch({ set.seed(seed); f <- WRS2::t1waybt(y ~ g, data = d, tr = tr, nboot = nb); "
        "list(F = f$test, p = f$p.value, es = f$Effect.Size, n = f$nboot.eff, "
        "m = unname(sapply(lv, function(v) mean(y[g == v], trim = tr)))) }, "
        "error = function(e) list(stopped = conditionMessage(e)))",
        packages=("WRS2",), source="WRS2::t1waybt",
        what="The bootstrap ANOVA on trimmed averages (R WRS2::t1waybt)",
        python_note="SciPy and statsmodels have no test of 3 or more trimmed averages",
        y=y, g=g, lv=np.array(names, dtype=str), tr=float(trim), nb=int(resamples), seed=int(seed))
    message = _stopped_message(found)
    if message is not None:
        raise SimplydataError(_flat(trim) if "Winsorized" in message else f"R stopped with: {message}")
    f, p, es = (_values(found, k)[0] for k in ("F", "p", "es"))
    used = int(_values(found, "n")[0])
    if not all(math.isfinite(v) for v in (f, p)):
        raise SimplydataError(_flat(trim))
    means = _values(found, "m")
    row = {"test": f"bootstrap ANOVA on {pct} trimmed averages (Wilcox)",
           "what it compares": f'the {pct} trimmed average of "{column}" in each "{for_each}" ({", ".join(names)})',
           "statistic name": "F", "statistic": f, "p-value": p,
           "p-value by": f"bootstrap, {used} resamples, R seed {seed}",
           "effect size name": "explanatory measure of effect size (Wilcox and Tian)", "effect size": es}
    for (n, v), m in zip(groups, means):
        row[f"count in {n}"] = len(v)
        row[f"trimmed average in {n}"] = m
    print(f'The {pct} trimmed average "{column}" is {_list_words(f"{_num(m)} in {n}" for n, m in zip(names, means))}.')
    print(_p_sentence(p, *ALIKE))
    print(f"Test: one-way ANOVA on {pct} trimmed averages with a bootstrap-t p-value (F = {_num(f)}), which sets aside "
          f"the lowest and highest {pct} of each group, so a few extreme values matter less, and does not assume the "
          f"groups have the same spread; R WRS2::t1waybt(tr = {trim:g}, nboot = {resamples}). The p-value comes from "
          f"{seeded}, so it is random: another seed gives a slightly different p-value. Effect size {_num(es)}: {SIZE_WORDS}.")
    if used < resamples:
        print(f"Note: WRS2 used {used} of the {resamples} resamples; in the others a group had no spread once the "
              f"lowest and highest {pct} were set aside.")
    return table._result_table(row)
