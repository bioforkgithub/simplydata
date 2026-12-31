"""table.forecast([...]): several columns forecast together, each from the past of all of them (statsmodels batch 3,
approved by Manish 2026-12-03, 3.4). Every number comes from statsmodels, with its defaults:
* rows_back=p: VAR(columns).fit(p) and forecast_interval() (rows_back="automatic": fit(ic="aic"), statsmodels'
  own search up to round(12 (n / 100) ^ (1 / 4)) rows back);
* order=(p, 0, q): VARMAX(columns, order=(p, q)).fit(disp=False) and get_forecast();
* wander_together=True: VECM(columns, k_ar_diff=p - 1, coint_rank=r, deterministic="co").fit() and predict(), the
  number of links r from select_coint_rank(det_order=0, k_ar_diff=p - 1) (Johansen's trace test, 5 %), the
  constant outside the links as in the VAR the VECM rewrites (rows_back="automatic": vecm.select_order(AIC));
* show="what helps predict": grangercausalitytests(two columns, maxlag=[p]) for each ordered pair, its F test.
"""

from __future__ import annotations

import narwhals as nw
import numpy as np

from .. import _forecast as fc
from .._errors import SimplydataError, choice_error
from .._time_axis import future_times, need_filled, need_regular, series_of
from .stat_tests import _num, _p_shown

SHOWS = ("forecast", "model", "what helps predict")
EXAMPLE = 'table.forecast(["signal", "vibration"], sorted_by="time", rows_back=2)'


def _search_limit(n):
    """statsmodels VAR.fit()'s own largest rows back when it chooses: round(12 (n / 100) ^ (1 / 4))."""
    return int(round(12 * (n / 100.0) ** 0.25))


def _read_rows_back(rows_back, needed):
    if rows_back is None:
        if needed:
            raise SimplydataError("Forecasting columns together needs rows_back= : how many past rows of every column "
                                  'each forecast uses, such as rows_back=2, or rows_back="automatic" (chosen by AIC).\n'
                                  f"For example:  {EXAMPLE}")
        return None
    if isinstance(rows_back, str) and rows_back.strip().lower() in fc.AUTOMATIC:
        return "automatic"
    return fc.read_whole(rows_back, "rows_back", "forecast", example="2")


def _values(table, columns, sorted_by):
    """The columns as one block of numbers, rows in sorted_by order (filled and evenly spaced)."""
    if len(columns) < 2 or not all(isinstance(c, str) for c in columns) or len(set(columns)) < len(columns):
        raise SimplydataError("A list in the first place forecasts two or more different columns together.\n"
                              f"For example:  {EXAMPLE}")
    blocks, first = [], None
    for column in columns:
        one = series_of(table, column, sorted_by, None, "forecast", EXAMPLE)[0]
        need_filled(one, column, "forecast", sorted_by)
        if sorted_by is not None:
            need_regular(one, "forecast", sorted_by)
        blocks.append(np.asarray(one.values, dtype=float))
        first = first or one
    return np.column_stack(blocks), first


def _frame(columns, data):
    import pandas as pd

    return pd.DataFrame(data, columns=columns)


def _granger(columns, data, rows_back):
    """statsmodels grangercausalitytests for each ordered pair: does the past of `helper` help predict `column`?"""
    from statsmodels.tsa.stattools import grangercausalitytests

    rows = []
    for column in columns:
        for helper in columns:
            if helper == column:
                continue
            found = grangercausalitytests(_frame(columns, data)[[column, helper]], maxlag=[rows_back])
            statistic, p, _, _ = found[rows_back][0]["ssr_ftest"]
            helps = p < 0.05
            print(f'The past of "{helper}" {"helps" if helps else "shows no sign that it helps"} predict "{column}" '
                  f"beyond {column}'s own past (Granger F test, {rows_back} rows back, {_p_shown(p)}).")
            rows.append({"test": "Granger (F test)", "question": f'does "{helper}" help predict "{column}"?',
                         "statistic name": "F", "statistic": float(statistic), "rows back": float(rows_back),
                         "p-value": float(p), "reading": "helps predict" if helps else "no sign that it helps"})
    print("Method: Granger tests, statsmodels grangercausalitytests(the two columns, maxlag=[rows_back]), its F test "
          "(ssr_ftest): the column fitted on its own past, then on its own past and the other column's past. Helping "
          "to predict is not the same as causing. (run in statsmodels)")
    print("Note: this test needs columns that are steady over time (table.check_steady_over_time()). Two columns that "
          "wander can seem to help each other when they have nothing to do with each other.")
    return rows


def _model_rows(kind, columns, result):
    rows = []
    if kind == "VAR":
        for column in columns:
            for term in result.params.index:
                rows.append({"column": column, "term": str(term), "estimate": float(result.params.loc[term, column]),
                             "standard error": float(result.stderr.loc[term, column])})
    elif kind == "VARMAX":
        for term in result.params.index:
            parts = str(term).split(".")
            equation = parts[-1] if parts[0] == "intercept" or parts[0].startswith("L") else None
            rows.append({"column": equation, "term": str(term), "estimate": float(result.params[term]),
                         "standard error": float(result.bse[term])})
    else:  # VECM, in the names of its summary: ec1 (the loading on link 1), L1.<column>, const
        for j, column in enumerate(columns):
            for r in range(result.alpha.shape[1]):
                rows.append({"column": column, "term": f"ec{r + 1}", "estimate": float(result.alpha[j, r]),
                             "standard error": float(result.stderr_alpha[j, r])})
            for lag in range(result.k_ar - 1):
                for i, other in enumerate(columns):
                    k = lag * len(columns) + i
                    rows.append({"column": column, "term": f"L{lag + 1}.{other}", "estimate": float(result.gamma[j, k]),
                                 "standard error": float(result.stderr_gamma[j, k])})
            if result.det_coef is not None and result.det_coef.size:
                rows.append({"column": column, "term": "const", "estimate": float(result.det_coef[j, 0]),
                             "standard error": float(result.stderr_det_coef[j, 0])})
    return rows


def forecast_together(table, columns, sorted_by, steps_ahead, interval, show, order, rows_back, wander_together):
    """table.forecast([...]) (statsmodels batch 3, 3.4): VAR, VARMAX or VECM, or the Granger tests."""
    if show not in SHOWS:
        raise choice_error("forecast", "show", show, list(SHOWS))
    if not isinstance(wander_together, bool):
        raise SimplydataError("wander_together= is True or False.")
    steps = fc.read_whole(steps_ahead, "steps_ahead", "forecast")
    level = fc.read_interval(interval, "forecast")
    if order is not None:
        if wander_together:
            raise SimplydataError("order= (VARMAX) and wander_together=True (VECM) are two different models; give one.")
        if rows_back is not None:
            raise SimplydataError("order=(p, 0, q) already says how many past values (p); leave out rows_back=.")
        if not (isinstance(order, (list, tuple)) and len(order) == 3 and order[1] == 0 and
                all(isinstance(v, (int, np.integer)) and not isinstance(v, bool) and v >= 0 for v in order)
                and order[0] + order[2] > 0):
            raise SimplydataError("Columns forecast together take order=(past values, 0, past errors), such as "
                                  "order=(1, 0, 1): the middle number, the differences, must be 0 (forecast the "
                                  "changes with add_change_column first, or give wander_together=True).")
    if show == "what helps predict" and (order is not None or wander_together):
        raise SimplydataError('show="what helps predict" runs the Granger tests with rows_back=; leave out order= and '
                              "wander_together=.")
    back = _read_rows_back(rows_back, needed=order is None)
    if show == "what helps predict" and back == "automatic":
        raise SimplydataError('show="what helps predict" needs rows_back= as a number, such as rows_back=2.')
    data, first = _values(table, columns, sorted_by)
    n = len(data)
    if n < 10:
        raise SimplydataError(f"Forecasting columns together needs at least 10 readings; there are {n}.")
    if show == "what helps predict":
        rows = _granger(columns, data, back)
        return table._new_table(nw.from_dict({k: [r[k] for r in rows] for k in rows[0]},
                                             backend=table._frame.implementation))
    alpha = 1 - level / 100.0
    named = ", ".join(f'"{c}"' for c in columns[:-1]) + f' and "{columns[-1]}"'
    frame = _frame(columns, data)
    if order is not None:
        import warnings

        from statsmodels.tsa.statespace.varmax import VARMAX

        p, _, q = (int(v) for v in order)
        with warnings.catch_warnings(record=True) as said:
            warnings.simplefilter("always")
            result = VARMAX(frame, order=(p, q)).fit(disp=False)
        for warning in said:
            if "converge" in str(warning.message):
                print("Note: statsmodels says the fit did not converge (VARMAX's maximum likelihood); read the numbers "
                      "with care, or try fewer past errors.")
        kind, label = "VARMAX", f"VARMAX({p},{q})"
        call = f"statsmodels VARMAX(columns, order=({p}, {q})).fit(disp=False) and get_forecast({steps})"
        words = f"{p} past value{'s' * (p != 1)} and {q} past error{'s' * (q != 1)} of every column"
        if show == "forecast":
            found = result.get_forecast(steps)
            bounds = found.conf_int(alpha=alpha)
            mean = np.asarray(found.predicted_mean, dtype=float)
            low = np.column_stack([bounds[f"lower {c}"] for c in columns])
            high = np.column_stack([bounds[f"upper {c}"] for c in columns])
    elif wander_together:
        from statsmodels.tsa.vector_ar.vecm import VECM, select_coint_rank, select_order

        if back == "automatic":
            k_ar_diff = int(select_order(data, maxlags=_search_limit(n), deterministic="co").aic)
            chose = f"AIC chose {k_ar_diff + 1} rows back (statsmodels vecm.select_order, up to {_search_limit(n)})"
        else:
            k_ar_diff, chose = back - 1, None
        rank = int(select_coint_rank(data, det_order=0, k_ar_diff=k_ar_diff).rank)
        if rank == 0:
            raise SimplydataError(f"{named} do not wander together: Johansen's trace test (statsmodels "
                                  "select_coint_rank) finds no link that keeps them together, so there is no error "
                                  "correction to fit. Forecast their changes instead (add_change_column, then forecast "
                                  "without wander_together=).")
        if rank == len(columns):
            raise SimplydataError(f"Johansen's trace test (statsmodels select_coint_rank) finds {named} each steady on "
                                  "its own, so they do not wander; forecast them without wander_together=.")
        result = VECM(data, k_ar_diff=k_ar_diff, coint_rank=rank, deterministic="co").fit()
        if chose:
            print(f"For {named}, {chose}.")
        print(f"{named} wander together: Johansen's trace test finds {rank} link{'s' * (rank != 1)} that keep"
              f"{'s' * (rank == 1)} them together (statsmodels select_coint_rank, 5 %).")
        kind, label = "VECM", f"VECM ({k_ar_diff} past change{'s' * (k_ar_diff != 1)}, {rank} link{'s' * (rank != 1)})"
        call = (f'statsmodels VECM(columns, k_ar_diff={k_ar_diff}, coint_rank={rank}, deterministic="co").fit() and '
                f"predict({steps}), the links from select_coint_rank(det_order=0, k_ar_diff={k_ar_diff})")
        words = (f"the changes of every column from {k_ar_diff} past change{'s' * (k_ar_diff != 1)} and the pull back "
                 "towards the links")
        if show == "forecast":
            mean, low, high = result.predict(steps, alpha=alpha)
    else:
        from statsmodels.tsa.api import VAR

        if back == "automatic":
            result = VAR(frame).fit(ic="aic")
            if result.k_ar == 0:
                raise SimplydataError(f"AIC chose 0 rows back for {named}: their past does not help forecast them "
                                      "(statsmodels VAR.fit(ic=\"aic\")). Give rows_back= yourself to fit one anyway.")
            print(f"For {named}, AIC chose {result.k_ar} rows back (statsmodels VAR.fit(ic=\"aic\"), up to "
                  f"{_search_limit(n)}).")
        else:
            if back >= n // len(columns) - 1:
                raise SimplydataError(f"rows_back={back} is too many for {n} readings of {len(columns)} columns.")
            result = VAR(frame).fit(back)
        p = int(result.k_ar)
        kind, label = "VAR", f"VAR({p})"
        call = (f"statsmodels VAR(columns).fit({'ic=' + chr(34) + 'aic' + chr(34) if back == 'automatic' else p}) "
                f"and forecast_interval(last {p} rows, {steps})")
        words = f"{p} past value{'s' * (p != 1)} of every column"
        if show == "forecast":
            mean, low, high = result.forecast_interval(result.endog[-p:], steps, alpha=alpha)
    if show == "model":
        rows = _model_rows(kind, columns, result)
        print(f"Fitted {named} together by {label} ({words}).")
        print(f"Method: {call.split(' and ')[0]} (run in statsmodels).")
        return table._new_table(nw.from_dict({k: [r[k] for r in rows] for k in rows[0]},
                                             backend=table._frame.implementation))
    mean, low, high = (np.asarray(a, dtype=float) for a in (mean, low, high))
    times = future_times(table, first, sorted_by, steps) if sorted_by is not None else None
    rows = []
    for i, column in enumerate(columns):
        print(f'Forecast of "{column}" by {label} ({words}): next {_num(mean[0, i])} ({level:g} % prediction interval '
              f"{_num(low[0, i])} to {_num(high[0, i])})" + (f"; {steps} steps ahead {_num(mean[-1, i])} "
                                                            f"({_num(low[-1, i])} to {_num(high[-1, i])})"
                                                            if steps > 1 else "") + ".")
        for j in range(steps):
            row = {"column": column}
            if times is not None:
                row[sorted_by] = times[j]
            row.update({"steps ahead": j + 1, "forecast": float(mean[j, i]),
                        f"forecast {level:g} % prediction low": float(low[j, i]),
                        f"forecast {level:g} % prediction high": float(high[j, i]), "method": label})
            rows.append(row)
    print(f"Method: {label}, as {call}; {level:g} % intervals (run in statsmodels).")
    return table._new_table(nw.from_dict({k: [r[k] for r in rows] for k in rows[0]},
                                         backend=table._frame.implementation))
