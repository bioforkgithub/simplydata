"""find_correlation_between(test_method="hidden bell curves") (book gaps, batch C, F14 and F15; design
BOOK_GAPS_DESIGN_2026-12-17, approved by Manish 2026-12-17).

Each column of ordered groups (or of two values, such as yes or no) is read as a hidden bell-shaped scale cut into
groups; the kinds of the two columns decide the measure:

* two columns of groups: the polychoric correlation (tetrachoric for two yes/no columns), R polycor::polychor();
* a column of numbers and a column of groups: the polyserial correlation (biserial for a yes/no column), R
  polycor::polyserial().

Both by maximum likelihood with the standard error (ML = TRUE, std.err = TRUE), with polycor's chi-square test of the
bell-curve assumption (its p-value from R pchisq(), as polycor's own print() works it out). polycor (GPL >= 2) runs
in R, a separate program; nothing is worked out here.
"""

from __future__ import annotations

import math

import narwhals as nw
import numpy as np

from .._errors import SimplydataError

# polycor's warnings (read from the polychor and polyserial source, polycor 0.8): these mean the answer is not usable
# (the estimate was pushed past 1 and cut back to maxcor, or there is no table to work from), so they stop; the others
# ("... with zero marginals removed", "... levels of y have no cases", "initial correlation inadmissible ..." about
# the starting value only, or a note from R's optimiser on the way) leave a usable answer and are passed on as a note
UNUSABLE = ("inadmissible correlation set to", "fewer than 2")
CAP = 0.9999  # polycor's maxcor: an answer at it was cut back, so it is not an estimate

ALIASES = ("polychoric", "tetrachoric", "polyserial", "biserial", "polychor")
KINDS = {"groups": "ordered groups", "two": "two values", "numbers": "numbers"}


def _kind(table, name):
    """("numbers", None) for a number column with more than two values; ("groups", order) for an ordered column
    (turn_into_categories) or any column with exactly two values, the order low to high."""
    from .models import category_order
    from .stat_tests import _label

    order = category_order(table, name)
    values = [v for v in table._frame[name].to_list()
              if v is not None and not (isinstance(v, float) and math.isnan(v))]
    present = sorted(set(values), key=lambda v: (str(type(v)), v))
    if order is not None:
        used = [o for o in order if o in set(values)]
        return ("two" if len(used) == 2 else "groups"), used
    if len(present) == 2:
        return "two", present
    if table._frame.schema[name].is_numeric():
        if len(present) < 2:
            raise SimplydataError(f'"{name}" has {len(present)} different value{"s" if len(present) != 1 else ""}; a '
                                  "correlation needs at least 2.")
        return "numbers", None
    if len(present) < 2:
        raise SimplydataError(f'"{name}" has {len(present)} different value{"s" if len(present) != 1 else ""}; a '
                              "correlation needs at least 2.")
    shown = ", ".join(f'"{_label(v)}"' for v in present[:6]) + (" ..." if len(present) > 6 else "")
    raise SimplydataError(
        f'"{name}" holds {len(present)} groups ({shown}) with no order. test_method="hidden bell curves" reads ordered '
        "groups as a hidden scale, so it needs their order from lowest to highest. Give it first:\n"
        f'  table.turn_into_categories("{name}", in_order=[...])   (the groups from lowest to highest)')


def hidden_bell_curves(table, step, a, b, shown, level):
    """The polychoric or polyserial correlation of two columns (R polycor), r by default or a one-row table with
    show="result table"."""
    from .._r import r_call
    from .stat_tests import _no_interval, _num
    from .summaries import _p_sentence, _strength

    _no_interval(level, "R polycor gives r with its standard error, not an interval")
    table._need_columns(a, b)
    frame = table._frame.select(a, b)
    for name in (a, b):
        if frame.schema[name].is_float():
            frame = frame.with_columns(nw.col(name).fill_nan(None))
    kept = frame.drop_nulls()
    skipped = len(frame) - len(kept)
    if skipped:
        print(f"Note: {skipped} row{'' if skipped == 1 else 's'} with an empty cell in \"{a}\" or \"{b}\" "
              f"{'was' if skipped == 1 else 'were'} skipped.")
    kinds = {}
    for name in (a, b):
        kinds[name] = _kind(table._new_table(kept), name)
    (ka, oa), (kb, ob) = kinds[a], kinds[b]
    if ka == "numbers" and kb == "numbers":
        raise SimplydataError(
            f'"{a}" and "{b}" are both columns of numbers, so there is no hidden scale to read: Pearson\'s r (the '
            f'default) is the measure, table.{step}("{a}", "{b}"). If a column holds ordered groups written as numbers '
            f'(answers 1 to 5), make them groups first: table.turn_into_text("{a}"), then '
            f'table.turn_into_categories("{a}", in_order=[...]).')
    if ka == "numbers" or kb == "numbers":
        number, group = (a, b) if ka == "numbers" else (b, a)
        order = ob if ka == "numbers" else oa
        two = kinds[group][0] == "two"
        measure = "biserial" if two else "polyserial"
        x = kept[number].to_numpy().astype(float)
        codes = _codes(kept[group].to_list(), order)
        code = ("w <- character(0); tryCatch({ f <- withCallingHandlers(polycor::polyserial(x, y, ML = TRUE, "
                "std.err = TRUE), warning = function(v) { w <<- c(w, conditionMessage(v)); "
                "invokeRestart('muffleWarning') }); list(r = unname(f$rho), se = sqrt(f$var[1, 1]), chisq = f$chisq, "
                "df = f$df, p = stats::pchisq(f$chisq, f$df, lower.tail = FALSE), n = f$n, w = w) }, "
                "error = function(e) list(stopped = conditionMessage(e), w = w))")
        found = r_call(code, packages=("polycor",), source="polycor::polyserial",
                       what=f"The {measure} correlation (R polycor::polyserial())",
                       python_note="SciPy and statsmodels have no polyserial or biserial correlation",
                       x=x, y=codes)
        r_name = "polycor::polyserial(ML = TRUE, std.err = TRUE)"
        what = (f'"{number}" and the hidden bell-shaped scale behind the groups of "{group}"')
        together = f'"{number}" and the hidden scale'
        order_line = f'The groups of "{group}" are taken from low to high: ' + ", ".join(f'"{v}"' for v in order) + "."
    else:
        two = ka == "two" and kb == "two"
        measure = "tetrachoric" if two else "polychoric"
        x, y = _codes(kept[a].to_list(), oa), _codes(kept[b].to_list(), ob)
        code = ("w <- character(0); tryCatch({ f <- withCallingHandlers(polycor::polychor(x, y, ML = TRUE, "
                "std.err = TRUE), warning = function(v) { w <<- c(w, conditionMessage(v)); "
                "invokeRestart('muffleWarning') }); list(r = unname(f$rho), se = sqrt(f$var[1, 1]), chisq = f$chisq, "
                "df = f$df, p = if (f$df > 0) stats::pchisq(f$chisq, f$df, lower.tail = FALSE) else NA_real_, "
                "n = f$n, w = w) }, error = function(e) list(stopped = conditionMessage(e), w = w))")
        found = r_call(code, packages=("polycor",), source="polycor::polychor",
                       what=f"The {measure} correlation (R polycor::polychor())",
                       python_note="SciPy and statsmodels have no polychoric or tetrachoric correlation",
                       x=x, y=y)
        r_name = "polycor::polychor(ML = TRUE, std.err = TRUE)"
        what = f'the hidden bell-shaped scales behind the groups of "{a}" and of "{b}"'
        together = "the hidden scales"
        order_line = ("The groups are taken from low to high: " + "; ".join(
            f'"{n}" ' + ", ".join(f'"{v}"' for v in o) for n, o in ((a, oa), (b, ob))) + ".")
    from .models import category_order

    alphabetical = [n for n in (a, b) if kinds[n][0] != "numbers" and category_order(table, n) is None
                    and not kept.schema[n].is_numeric()]
    if alphabetical:
        order_line += (" Another order: " + ", ".join(f'table.turn_into_categories("{n}", in_order=[...])'
                                                      for n in alphabetical) + ".")
    warned = [str(v) for v in np.atleast_1d(found.get("w", []))] if isinstance(found, dict) else []
    stopped = found.get("stopped") if isinstance(found, dict) else None
    bad = [v for v in warned if any(word in v for word in UNUSABLE)]
    if stopped is not None or bad:
        said = str(np.atleast_1d(stopped)[0]) if stopped is not None else "; ".join(bad)
        raise SimplydataError(
            f"The {measure} correlation of \"{a}\" and \"{b}\" cannot be worked out here: R polycor "
            f"{'stopped' if stopped is not None else 'warned'} ({said.strip()}). This often comes from groups with very "
            "few rows, or a table of counts with empty corners. Joining small neighbouring groups can help, or a "
            f'rank correlation needs no hidden scale: table.{step}("{a}", "{b}", test_method="spearman").')
    r = float(np.atleast_1d(found["r"])[0])
    se = float(np.atleast_1d(found["se"])[0])
    chisq, df, p = (float(np.atleast_1d(found[k])[0]) for k in ("chisq", "df", "p"))
    n = int(np.atleast_1d(found["n"])[0])
    if not math.isfinite(r):
        raise SimplydataError(f"The {measure} correlation of \"{a}\" and \"{b}\" cannot be worked out here (R polycor "
                              "gave no value).")
    if abs(r) >= CAP:
        raise SimplydataError(
            f"The {measure} correlation of \"{a}\" and \"{b}\" cannot be worked out here: R polycor stopped at its "
            f"limit of {CAP} (the groups split the other column almost perfectly, so the search runs off towards 1). "
            f'A rank correlation needs no hidden scale: table.{step}("{a}", "{b}", test_method="spearman").')
    for v in warned:
        print(f"Note: R polycor warned: {v.strip()} (the answer is still usable).")
    se_words = f"standard error {_num(se)}" if math.isfinite(se) else "its standard error cannot be worked out here"
    print(f'The {measure} correlation between "{a}" and "{b}" is r = {r:.2f} ({se_words}; {n} rows): {_strength(r)}.')
    print(f"It is the correlation between {what}. {order_line}")
    if df > 0 and math.isfinite(p):
        print(f"Check of the bell curves (polycor's test that {together} are bell-shaped together, chi-square = "
              f"{_num(chisq)}, df = {df:g}): "
              + _p_sentence(p, f"{together} were truly bell-shaped together", "a misfit this big or bigger",
                            f"that {together} are bell-shaped together"))
        if p < 0.05:
            print(f"So {together} may not be bell-shaped together, and the correlation then means less; a rank "
                  'correlation needs no hidden scale: test_method="spearman".')
    else:
        chisq = p = math.nan  # a 2 x 2 table has no check (polycor's chi-square on 0 degrees of freedom means nothing)
        print("With two columns of two values each (a 2 x 2 table) there is no room for a check of the bell curves "
              "(0 degrees of freedom).")
    print(f"Method: R {r_name}, by maximum likelihood; polycor gives a standard error, not a p-value, for r. A "
          "correlation does not show that one thing causes the other.")
    if shown != "result table":
        return r
    data = {"column 1": [a], "column 2": [b], "method": [f"{measure} (hidden bell curves)"], "r": [r],
            "standard error": [se], "rows": [n], "bell shape check chi-square": [chisq],
            "bell shape check degrees of freedom": [df], "bell shape check p-value": [p], "strength": [_strength(r)]}
    print('Gives back the result as a one-row table (show="result table").')
    return table._new_table(nw.from_dict(data, backend=table._frame.implementation))


def _codes(values, order):
    """Each value as its place in the order, 1 for the lowest (the numbers polycor's table of counts is made from)."""
    place = {v: i + 1 for i, v in enumerate(order)}
    return np.array([place[v] for v in values], dtype=float)
