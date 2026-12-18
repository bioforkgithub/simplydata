"""compare_counts_of with a list of group columns: the hierarchical loglinear analysis (book gaps, batch B, F8).

R MASS::loglm() fits each model to the table of counts and R anova() of two nested fits gives the likelihood-ratio
chi-square of each interaction taken out. simplydata only chooses the order of the steps: it starts from the model
with every interaction (the saturated model), takes out the highest interaction, and goes down one level at a time
until an interaction matters (p-value below 0.05).
"""

from __future__ import annotations

from itertools import combinations

import narwhals as nw
import numpy as np

from .._errors import SimplydataError
from .stat_tests import _label, _list_words, _num, _skipped_note, _whole
from .summaries import _p_clause

KEPT_BELOW = 0.05  # an interaction that turns up in fewer than 5 studies of 100 by chance is kept
FIT_EPS = 1e-10  # loglm's eps: iterate until the fitted margins agree to this (MASS's own default, 0.1, stops early)
FIT_ITER = 1000


def _r_table(values, names, keys):
    """R code for the table of counts t of the columns as factors, in simplydata's order of the groups."""
    parts = []
    for i, (name, keys_of) in enumerate(zip(names, keys)):
        values[f"v{i}"] = np.array(keys_of[0], dtype=object)
        values[f"l{i}"] = np.array(keys_of[1], dtype=object)
        parts.append(f"v{i} = factor(v{i}, levels = l{i})")
    return f"d <- data.frame({', '.join(parts)}); t <- stats::xtabs(~ {' + '.join(f'v{i}' for i in range(len(names)))}, data = d); "


def loglinear(words, column, groups, others):
    """The rows tested, as a table with the columns of explain(table_of_tests=)."""
    from .._r import r_call

    step = "compare_counts_of"
    names = [column] + list(groups)
    if not all(isinstance(g, str) for g in groups):
        raise SimplydataError(f"for_each_group_in= takes column names in quotes, such as "
                              f'for_each_group_in=["ward", "age_group"].')
    if len(set(names)) != len(names):
        raise SimplydataError(f"{step}() with a list of group columns needs different columns: "
                              f"{_list_words(f'{chr(34)}{n}{chr(34)}' for n in names)} repeat one.")
    if words._survey_on():
        raise SimplydataError(f"A loglinear analysis of several columns is not offered under a survey design. Compare "
                              f'two columns at a time: table.{step}("{column}", for_each_group_in="{groups[0]}").')
    for option, value, default in others:
        if not (value is default or value == default):
            advice = (f'show="cells" gives the cells of two columns; with a list of group columns compare two columns '
                      f'at a time: table.{step}("{column}", for_each_group_in="{groups[0]}", show="cells")'
                      if option == "show=" else
                      f"{option} works on two columns; with a list of group columns {step}() runs the loglinear "
                      f"analysis (R MASS::loglm()), which takes no {option}. Leave it out, or compare two columns at "
                      f'a time: table.{step}("{column}", for_each_group_in="{groups[0]}", {option}...)')
            raise SimplydataError(advice)
    words._need_columns(*names)
    frame = words._frame
    floats = [c for c in names if frame.schema[c].is_float()]
    if floats:
        frame = frame.with_columns(nw.col(c).fill_nan(None) for c in floats)
    kept = frame.select(names).drop_nulls()
    _skipped_note(len(frame) - len(kept), names)
    order = lambda vals: sorted(set(vals), key=lambda k: (str(type(k)), k))  # noqa: E731
    keys = []
    for name in names:
        values_of = kept[name].to_list()
        levels = order(values_of)
        if len(levels) < 2:
            raise SimplydataError(f'{step}() needs at least 2 different values in "{name}".')
        keys.append(([_label(v) for v in values_of], [_label(v) for v in levels]))
    sizes = [len(k[1]) for k in keys]
    k_all = len(names)
    counts = np.zeros(sizes, dtype=np.int64)
    index = [{lv: j for j, lv in enumerate(k[1])} for k in keys]
    for cell in zip(*[k[0] for k in keys]):
        counts[tuple(index[i][v] for i, v in enumerate(cell))] += 1
    print(f"Loglinear analysis of {_list_words(f'{chr(34)}{n}{chr(34)}' for n in names)} ({len(kept)} rows, a "
          f"{' x '.join(str(s) for s in sizes)} table of counts). Each interaction is taken out in turn, from the "
          "highest down, and kept when its p-value is below 0.05:")
    rows, matters = [], []
    for level in range(k_all, 1, -1):
        terms = list(combinations(range(k_all), level))
        values = {"eps": FIT_EPS, "iter": float(FIT_ITER)}
        code = _r_table(values, names, keys)
        all_terms = " + ".join(f"v{i}" for i in range(k_all))
        code += (f"base <- MASS::loglm(~ ({all_terms})^{level}, data = t, eps = eps, iter = iter); "
                 "out <- list(chi = numeric(0), df = numeric(0), p = numeric(0)); ")
        for term in terms:
            label = ":".join(f"v{i}" for i in term)
            code += (f"m <- MASS::loglm(~ ({all_terms})^{level} - {label}, data = t, eps = eps, iter = iter); "
                     "a <- stats::anova(m, base); out$chi <- c(out$chi, a[2, 'Delta(Dev)']); "
                     "out$df <- c(out$df, a[2, 'Delta(df)']); out$p <- c(out$p, a[2, 'P(> Delta(Dev)']); ")
        found = r_call(code + "out", packages=("MASS",), source="MASS::loglm",
                       what="The loglinear analysis of several columns of groups (R MASS::loglm())",
                       python_note="statsmodels fits the same models as Poisson GLMs, but has no loglinear analysis "
                                   "that takes the interactions out step by step", **values)
        chi, df, p = (np.atleast_1d(np.asarray(found[k], dtype=float)) for k in ("chi", "df", "p"))
        for term, c, d, pv in zip(terms, chi, df, p):
            name = ":".join(names[i] for i in term)
            rows.append({"term": name, "statistic name": "chi-square", "statistic": float(c),
                         "degrees of freedom": float(d), "p-value": float(pv)})
            print(f"  {name}: chi-square = {_num(c)}, df = {_whole(d)}; "
                  f"{_p_clause(pv, 'this interaction were truly absent')}.")
            if pv < KEPT_BELOW:
                matters.append(name)
        if matters:
            break
    if matters:
        size = len(matters[0].split(":"))
        print(f"The {size}-way interaction{'s' if len(matters) > 1 else ''} {_list_words(matters)} "
              f"matter{'' if len(matters) > 1 else 's'}, so the analysis stops here: the simplest model that fits "
              f"keeps {_list_words(matters)} with every smaller part {'they are' if len(matters) > 1 else 'it is'} "
              "made of.")
    else:
        print("No interaction has a p-value below 0.05: the data cannot tell these columns from columns that are "
              "unrelated. This does not show that they are unrelated.")
    small = int((counts < 5).sum())
    if small:
        empty = int((counts == 0).sum())
        print(f"Note: {small} of the {counts.size} cells of the table {'holds' if small == 1 else 'hold'} fewer than 5 "
              f"rows{f' ({empty} empty)' if empty else ''}; with small counts the chi-square tests can be off.")
    print("Method: hierarchical loglinear analysis by backward elimination, as R MASS::loglm() on the table of counts "
          f"(fitted until the margins agree to {FIT_EPS:g}; MASS's own default stops at 0.1), each step a "
          "likelihood-ratio chi-square test from R anova() of the two nested fits.")
    data = {key: [r[key] for r in rows] for key in rows[0]}
    return words._new_table(nw.from_dict(data, backend=words._frame.implementation))
