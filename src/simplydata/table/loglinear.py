"""compare_counts_of with a list of group columns: the hierarchical loglinear analysis (book gaps, batch B, F8).

R MASS::loglm() fits each model to the table of counts, R anova() of two nested fits gives the likelihood-ratio
chi-square of each interaction taken out, and loglm() gives the fit of the final model against the saturated one.
simplydata only chooses the order of the steps, as backward elimination does (Bishop, Fienberg & Holland; SPSS
HILOGLINEAR as in Field's book): it starts from the model with every interaction (the saturated model); at each step
it tests every interaction that can be taken out without breaking the hierarchy (one that is not part of a larger
interaction still in the model), takes out the one with the largest p-value when that p-value is 0.05 or more, fits
the model again and repeats; it stops when every interaction it could take out has a p-value below 0.05. The single
columns stay in every model: their counts are fixed by how the rows were collected, not a link between columns.
"""

from __future__ import annotations

from itertools import combinations

import narwhals as nw
import numpy as np

from .._errors import SimplydataError
from .stat_tests import _label, _labels_apart, _list_words, _num, _skipped_note, _whole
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




def _formula(generators):
    """The R loglm formula of a hierarchical model, from its generating class: ((0, 1), (2,)) -> "~ v0*v1 + v2"."""
    return "~ " + " + ".join("*".join(f"v{i}" for i in g) for g in generators)


def _without(generators, term):
    """The generating class once term is taken out: the term's parts one size smaller come in, unless a larger
    term still in the model holds them (so the model stays hierarchical)."""
    rest = [g for g in generators if g != term]
    parts = [s for s in combinations(term, len(term) - 1) if not any(set(s) <= set(g) for g in rest)]
    return sorted(rest + parts, key=lambda g: (-len(g), g))


def _said(generators, names):
    """The model in words: "infected:ward + age_group" (every column named, a column alone has no link)."""
    return " + ".join(":".join(names[i] for i in g) for g in generators)


def _fit(code, values, what):
    from .._r import r_call

    return r_call(code, packages=("MASS",), source="MASS::loglm", what=what,
                  python_note="statsmodels fits the same models as Poisson GLMs, but has no loglinear analysis that "
                              "takes the interactions out step by step", **values)


def loglinear(words, column, groups, others):
    """The joint tests ("all at once"), the steps of the backward elimination and the model left at the end with its
    fit, as a table with the columns step, term, statistic name, statistic, degrees of freedom, p-value and what
    happened ("taken out", "kept")."""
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
        keys.append((_labels_apart(name, values_of), [_label(v) for v in levels]))
    sizes = [len(k[1]) for k in keys]
    k_all = len(names)
    counts = np.zeros(sizes, dtype=np.int64)
    index = [{lv: j for j, lv in enumerate(k[1])} for k in keys]
    for cell in zip(*[k[0] for k in keys]):
        counts[tuple(index[i][v] for i, v in enumerate(cell))] += 1
    print(f"Loglinear analysis of {_list_words(f'{chr(34)}{n}{chr(34)}' for n in names)} ({len(kept)} rows, a "
          f"{' x '.join(str(s) for s in sizes)} table of counts).")
    rows = []

    def row(stage, term, name, statistic, df, p, result=None):
        rows.append({"step": stage, "term": term, "statistic name": name, "statistic": statistic,
                     "degrees of freedom": df, "p-value": p, "what happened": result})

    def base_values():
        values = {"eps": FIT_EPS, "iter": float(FIT_ITER)}
        return values, _r_table(values, names, keys)

    fit = "data = t, eps = eps, iter = iter"
    # the joint tests: all interactions of K columns and more taken out at once ("K-way and higher order effects")
    values, code = base_values()
    code += (f"sat <- MASS::loglm({_formula([tuple(range(k_all))])}, {fit}); "
             "out <- list(chi = numeric(0), df = numeric(0), p = numeric(0)); ")
    for size in range(k_all, 1, -1):
        level = list(combinations(range(k_all), size - 1))
        code += (f"a <- stats::anova(MASS::loglm({_formula(level)}, {fit}), sat); "
                 "out$chi <- c(out$chi, a[2, 'Delta(Dev)']); out$df <- c(out$df, a[2, 'Delta(df)']); "
                 "out$p <- c(out$p, a[2, 'P(> Delta(Dev)']); ")
    found = _fit(code + "out", values, "The joint tests of the loglinear analysis (R MASS::loglm())")
    print("All at once (joint tests): every interaction of this many columns or more taken out at once:")
    for size, c, d, pv in zip(range(k_all, 1, -1), *(np.atleast_1d(np.asarray(found[k], dtype=float))
                                                       for k in ("chi", "df", "p"))):
        what = f"all {size}-way interactions" if size == k_all else f"all {size}-way and larger interactions"
        row("all at once", what, "likelihood-ratio chi-square", float(c), float(d), float(pv))
        print(f"  {what}: chi-square = {_num(c)}, df = {_whole(d)}; "
              f"{_p_clause(pv, 'there were truly none of them')}.")
    print("Backward elimination from the model with every interaction: at each step each interaction that is not part "
          "of a larger one still in the model is tested by taking it out; the one with the largest p-value is taken "
          "out when that p-value is 0.05 or more, and the model is fitted again.")
    generators = [tuple(range(k_all))]
    number = 0
    while True:
        candidates = [g for g in generators if len(g) > 1]
        if not candidates:
            print("  No interaction is left to take out.")
            break
        number += 1
        values, code = base_values()
        code += (f"now <- MASS::loglm({_formula(generators)}, {fit}); out <- list(chi = numeric(0), df = numeric(0), "
                 "p = numeric(0)); ")
        for term in candidates:
            code += (f"a <- stats::anova(MASS::loglm({_formula(_without(generators, term))}, {fit}), now); "
                     "out$chi <- c(out$chi, a[2, 'Delta(Dev)']); out$df <- c(out$df, a[2, 'Delta(df)']); "
                     "out$p <- c(out$p, a[2, 'P(> Delta(Dev)']); ")
        found = _fit(code + "out", values, "A step of the loglinear analysis (R MASS::loglm())")
        chi, df, p = (np.atleast_1d(np.asarray(found[k], dtype=float)) for k in ("chi", "df", "p"))
        out = int(np.argmax(p))  # the first of equal p-values, in the order the terms are listed
        drop = p[out] >= KEPT_BELOW
        print(f"  Step {number} (model {_said(generators, names)}):")
        for j, (term, c, d, pv) in enumerate(zip(candidates, chi, df, p)):
            result = "taken out" if drop and j == out else "kept" if not drop else None
            row(f"step {number}", ":".join(names[i] for i in term), "likelihood-ratio chi-square", float(c),
                float(d), float(pv), result)
            print(f"    {':'.join(names[i] for i in term)}: chi-square = {_num(c)}, df = {_whole(d)}; "
                  f"{_p_clause(pv, 'this interaction were truly absent')}"
                  + ("; taken out (the largest p-value, 0.05 or more)." if drop and j == out else "."))
        if not drop:
            print("    Every interaction here has a p-value below 0.05, so the elimination stops.")
            break
        generators = _without(generators, candidates[out])
    final = _said(generators, names)
    values, code = base_values()
    code += (f"m <- MASS::loglm({_formula(generators)}, {fit}); list(lrt = m$lrt, pearson = m$pearson, df = m$df, "
             "p_lrt = stats::pchisq(m$lrt, m$df, lower.tail = FALSE), "
             "p_pearson = stats::pchisq(m$pearson, m$df, lower.tail = FALSE))")
    found = _fit(code, values, "The fit of the final loglinear model (R MASS::loglm())")
    lrt, pearson, df_final, p_lrt, p_pearson = (float(np.atleast_1d(np.asarray(found[k], dtype=float))[0])
                                                for k in ("lrt", "pearson", "df", "p_lrt", "p_pearson"))
    if len(generators) == 1 and len(generators[0]) == k_all:
        row("model left", final, None, None, None, None)
        print(f"Model left (the final model): {final}, the model with every interaction (the saturated model), "
              "which fits the counts exactly: the interaction of all the columns matters, so every smaller part stays with it.")
    else:
        row("model left", final, "likelihood-ratio chi-square", lrt, df_final, p_lrt)
        row("model left", final, "Pearson chi-square", pearson, df_final, p_pearson)
        alone = [names[g[0]] for g in generators if len(g) == 1]
        links = [g for g in generators if len(g) > 1]
        if links:
            on_own = (f' {_list_words(f"{chr(34)}{a}{chr(34)}" for a in alone)} {"is" if len(alone) == 1 else "are"} '
                      "in it on " + ("its" if len(alone) == 1 else "their") + " own, with no link to the other "
                      "columns." if alone else "")
            print(f"Model left (the final model): {final}. Each interaction in it keeps every smaller part it is "
                  f"made of.{on_own}")
        else:
            print(f"Model left (the final model): {final}. No interaction was kept, so the final model takes the "
                  "columns as unrelated. "
                  "This does not show that they are unrelated, only that the data cannot tell.")
        print(f"Its fit against the saturated model: likelihood-ratio chi-square = {_num(lrt)}, df = "
              f"{_whole(df_final)}; {_p_clause(p_lrt, 'the final model were true')}. Pearson chi-square = "
              f"{_num(pearson)}, df = {_whole(df_final)}; {_p_clause(p_pearson, 'the final model were true')}. A large "
              "p-value means the final model fits the counts about as well as the model with every interaction.")
    small = int((counts < 5).sum())
    if small:
        empty = int((counts == 0).sum())
        print(f"Note: {small} of the {counts.size} cells of the table {'holds' if small == 1 else 'hold'} fewer than 5 "
              f"rows{f' ({empty} empty)' if empty else ''}; with small counts the chi-square tests can be off.")
    empty_pairs = [f"{names[i]} and {names[j]}" for i, j in combinations(range(k_all), 2)
                   if (counts.sum(axis=tuple(a for a in range(k_all) if a not in (i, j))) == 0).any()]
    if empty_pairs:
        print(f"Note: a whole combination of {_list_words(empty_pairs)} is empty, and R MASS::loglm() does not "
              "lower the degrees of freedom for it, so the degrees of freedom are too large and the p-values too "
              "large with them.")
    print("Method: hierarchical loglinear analysis by backward elimination, as R MASS::loglm() on the table of counts "
          f"(fitted until the margins agree to {FIT_EPS:g}; MASS's own default stops at 0.1), each step a "
          "likelihood-ratio chi-square test from R anova() of the two nested fits (differences of the "
          "likelihood-ratio chi-square of nested models follow the chi-square distribution, differences of "
          "Pearson's do not); the final model as R MASS::loglm(~ "
          + " + ".join("*".join(names[i] for i in g) for g in generators) + ").")
    data = {key: [r[key] for r in rows] for key in rows[0]}
    return words._new_table(nw.from_dict(data, backend=words._frame.implementation))
