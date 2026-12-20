"""check_model_of(..., show="what each column adds") and show="bends in each column": pictures of each column of a
least-squares model (book gaps, batch E2, O20).

* "what each column adds": the added-variable picture of each effect (R car::avPlots()): one per term of the
  "term" column, so a group column gets one for each group but the first, and an interaction one of its own.
  statsmodels plot_partregress(result_object=True) gives the dots, what is left of the outcome and of the effect's
  column once the other columns are taken out (two least-squares fits), and draws the line through them; its slope
  is the effect in the model (Frisch-Waugh-Lovell).
* "bends in each column": the component-plus-residual picture of each number column (R car::crPlots()); group
  columns cannot bend and are left out with a note. statsmodels plot_ccpr() gives the dots, the column's part of
  the prediction plus the residuals, and the straight line; simplydata adds the LOWESS line of draw_smooth_line()
  (statsmodels lowess). R crPlots() draws a loess line instead, so the smooth lines can differ a little.

simplydata draws the numbers statsmodels gives (read from the axes statsmodels drew on) on its own charts.
"""

from __future__ import annotations

import warnings

import numpy as np

from .._errors import SimplydataError
from .stat_tests import _list_words

ADDS = "what each column adds"
BENDS = "bends in each column"
PICTURES = (ADDS, BENDS)
MOST = 12  # pictures on one page
WHAT = 'show="what each column adds" and show="bends in each column" draw pictures of a least-squares model'
PARENT = ("statsmodels plot_partregress() and plot_ccpr(), which draw them here, take ordinary least squares only; R "
          "car avPlots() and crPlots() also draw generalised linear models, which simplydata does not draw yet")


def check_options(column, using, outcome, show, given):
    """The stops of the two pictures, before anything is fitted or printed (given: [(option, value, default)])."""
    example = (f'table.check_model_of("{column}", using={list(using) if isinstance(using, (list, tuple)) else using!r},'
               f' show="{show}")').replace("'", '"')
    if outcome != "numbers":
        raise SimplydataError(f'{WHAT} ({PARENT}), so they need outcome="numbers", not outcome="{outcome}". For '
                              "other outcomes, the pictures of check_model_of without show= check the model.")
    used = [option for option, value, default in given if value is not default and value != default]
    if used:
        raise SimplydataError(f"{WHAT} without groups, time order or a Bayesian model (statsmodels plot_partregress() "
                              f"and plot_ccpr() take one ordinary least-squares model of the rows as they are), so "
                              f"leave out {_list_words(used)}.\nFor example, {example}")


def _model_columns(model, show, column):
    """The (label, model column) pairs to draw, and the group columns left out (bends only)."""
    terms, owner, kinds = model["terms"], np.asarray(model["owner"]), model["kinds"]
    if show == BENDS and any(len(term) > 1 for term in terms):
        raise SimplydataError(f'show="{BENDS}" draws models without interactions ("a * b"): the part of a column in '
                              "an interaction depends on the other column, so one picture per column would mislead "
                              f'(R car crPlots() refuses them too). Leave the interaction out of using=, or use '
                              f'show="{ADDS}", which draws an interaction\'s own picture (as R car avPlots()).')
    drawn, left_out = [], []
    for index, term in enumerate(terms):
        columns = [int(c) for c in np.flatnonzero(owner == index)]
        if show == BENDS and kinds[term[0]] != "number":
            left_out.append(term[0])
            continue
        drawn += [(model["labels"][c], c) for c in columns]
    if not drawn:
        raise SimplydataError(f'show="{BENDS}" draws number columns only, and using= has none (only group columns: '
                              f'{_list_words(chr(34) + g + chr(34) for g in left_out)}). Use show="{ADDS}" for '
                              "group columns.")
    if len(drawn) > MOST:
        raise SimplydataError(f"That would be {len(drawn)} pictures, more than {MOST} on one page. Name fewer columns "
                              f"in using=, the ones you want to look at with the others that matter most.")
    return drawn, left_out


def draw(table, model, pieces, show):
    """The page of pictures; the numbers drawn travel with it as page._check_numbers[label]."""
    import matplotlib.pyplot as plt
    import pandas as pd

    from ..chart import chart as make_chart
    from ..words.layout import put_in_rows_and_columns
    from .model_tools import model_call

    column = model["column"]
    drawn, left_out = _model_columns(model, show, column)
    X, y = np.asarray(model["X"], dtype=float), np.asarray(model["y"], dtype=float)
    if X.shape[1] < 2:
        raise SimplydataError(f"{WHAT} of the columns in using=; give at least one.")
    charts, numbers = [], {}
    if show == ADDS:
        from statsmodels.graphics.regressionplots import plot_partregress
    else:
        import statsmodels.api as sm
        from statsmodels.graphics.regressionplots import plot_ccpr

        result = sm.OLS(y, X).fit()
    for label, j in drawn:
        figure, ax = plt.subplots()
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", FutureWarning)
                if show == ADDS:
                    others = [k for k in range(X.shape[1]) if k != j]
                    found = plot_partregress(y, X[:, j], X[:, others], ax=ax, obs_labels=False, result_object=True)
                    x_values, y_values = (np.asarray(v, dtype=float) for v in found.coords)
                    line = ax.lines[-1]
                else:
                    plot_ccpr(result, j, ax=ax)
                    x_values = np.asarray(ax.lines[0].get_xdata(), dtype=float)
                    y_values = np.asarray(ax.lines[0].get_ydata(), dtype=float)
                    line = ax.lines[-1]
            (x0, x1), (y0, y1) = (np.asarray(line.get_xdata(), dtype=float), np.asarray(line.get_ydata(), dtype=float))
        finally:
            plt.close(figure)
        slope = float((y1 - y0) / (x1 - x0))
        intercept = float(y0 - slope * x0)
        numbers[label] = dict(x=x_values, y=y_values, slope=slope, intercept=intercept)
        if show == ADDS:
            x_name, y_name = f"{label}, after the others", f"{column}, after the others"
            title = f'What "{label}" adds'
        else:
            x_name, y_name = label, f"part from {label} + residual"
            title = f'Bends in "{label}"'
        frame = pd.DataFrame({x_name: x_values, y_name: y_values})
        picture = make_chart(frame).draw_dots(x=x_name, y=y_name)
        # the line over the dots only (draw_line_with_slope would stretch the axes to x = 0)
        picture = picture.draw_curve(f"y = {intercept!r} + {slope!r} * x",
                                     between=[float(x_values.min()), float(x_values.max())], dashed=show == BENDS)
        if show == BENDS:
            picture = picture.draw_smooth_line()
        charts.append(picture.write_title_on_top(title))
    call = model_call(model, pieces)
    count = len(drawn)
    if show == ADDS:
        print(f'Checking what each column adds to the model of "{column}" ({model["n"]} rows), {count} added-variable '
              f"picture{'s' if count != 1 else ''}, one for each effect (a group column has one for each group but "
              f"the first), as R car::avPlots({call}):")
        print(f'  each puts what is left of "{column}" once the other columns are taken out against what is left of '
              "the column once the other columns are taken out; the slope of the line is the column's effect in the "
              "model, the same number explain() gives. A line with a clear slope means the column adds to the "
              "others; a dot far from the rest pulls the effect (show_rows_that_pull_model lists such rows).")
        print("Numbers from statsmodels plot_partregress (the leftovers of two least-squares fits, and its line).")
    else:
        print(f'Checking for bends in each number column of the model of "{column}" ({model["n"]} rows), {count} '
              f"component-plus-residual picture{'s' if count != 1 else ''}, one for each number column (group "
              f"columns cannot bend), as R car::crPlots({call}):")
        first = drawn[0][0]
        print("  each puts the column's part of the prediction plus the residuals against the column, with the "
              "model's straight line (dashed) and a LOWESS line. A LOWESS line that bends away from the straight "
              f'line says the column needs a curve, such as curve_for="{first}" on explain().')
        if left_out:
            print(f"Note: the group column{'s' if len(left_out) != 1 else ''} "
                  f"{_list_words(chr(34) + g + chr(34) for g in left_out)} {'are' if len(left_out) != 1 else 'is'} "
                  f'left out: a group column cannot bend. show="{ADDS}" draws group columns too.')
        print("Numbers from statsmodels plot_ccpr (the part is the column times its effect, not centred; R car centres "
              "it, so its dots sit higher or lower by a fixed amount, with the same shape and slope); the smooth line "
              "is LOWESS (statsmodels lowess); R crPlots() draws a loess line instead, so the smooth lines can differ "
              "a little.")
    page = put_in_rows_and_columns(*charts, per_row=min(count, 3))
    page._check_numbers = numbers
    return page
