"""Table words for forecasts and change points: table.forecast(...), table.compare_forecasts_for(...) and
table.find_change_points_in(...). Every number comes from R itself (simplydata[r]); see
simplydata._forecast for the R calls and why Python's packages are not used.
"""

from __future__ import annotations

from .._typing import _Same

import math

import narwhals as nw
import numpy as np

from .. import _forecast as fc
from .._errors import SimplydataError, choice_error, friendly
from .._time_axis import future_times, need_filled, need_regular, series_of
from .stat_tests import _list_words, _num, _p_shown

SHOWS = ("forecast", "model")
CALENDAR_WORDS = {"months": "month", "quarters": "quarter", "years": "year"}


def _time_value(value):
    """A sorted_by value as a plain Python value for a new table."""
    import pandas as pd

    if isinstance(value, (np.datetime64, pd.Timestamp)):
        return pd.Timestamp(value).to_pydatetime()
    return value.item() if hasattr(value, "item") else value


def _shown(value) -> str:
    import datetime

    if isinstance(value, datetime.datetime):
        return value.strftime("%Y-%m-%d") if (value.hour, value.minute, value.second) == (0, 0, 0) else str(value)
    return _num(value) if isinstance(value, float) else str(value)


def _unit(series):
    """'month', 'quarter', 'year', 'day' (one reading a day), or None."""
    unit = CALENDAR_WORDS.get(series.unit)
    if unit is None and series.unit == "days" and series.step == 1:
        unit = "day"
    return unit


def _ahead_words(series, k: int, first: bool) -> str:
    """'Next month' / 'in 12 months', or '1 step ahead' / '12 steps ahead'."""
    unit = _unit(series)
    if unit:
        return f"Next {unit}" if first else f"in {k} {unit}s"
    return f"{k} step{'s' if k != 1 else ''} ahead"


def _next_words(series, k: int) -> str:
    """'the next 12 months' or 'the next 12 steps'."""
    unit = _unit(series) or "step"
    return f"the next {unit}" if k == 1 else f"the next {k} {unit}s"


def _box_words(box, lag) -> str:
    """The Ljung-Box sentence, with its degrees of freedom: R takes off one for each fitted value as
    forecast::checkresiduals counts them (every ets value, the ARIMA estimates, none for HoltWinters), so the
    p-values of two methods can differ for the same pattern."""
    stat, p, df = box
    if math.isnan(p):
        return ""
    taken = int(round(lag - df))
    off = ("none taken off for the fitted values" if taken == 0 else
           f"{taken} taken off for the fitted value{'s' if taken != 1 else ''}")
    how = f"Ljung-Box up to {lag} rows back on {int(round(df))} degrees of freedom, {off}, {_p_shown(p)}"
    if p < 0.05:
        return f" The leftover one-step errors still hold a pattern ({how}): another method may do better."
    return f" The leftover one-step errors show no clear pattern ({how})."


def _model_words(method, got) -> str:
    if got.get("r method") in ("ets", "stlf"):
        weights = {"alpha": "level", "beta": "trend", "gamma": "season", "phi": "damping"}
        parts = [f"{weights[t]} {_num(e)}" for t, e in zip(got["terms"], got["estimates"]) if t in weights]
        return (": weights " + ", ".join(parts)) if parts else ""
    if method == "exponential smoothing":
        alpha, beta, gamma = got["estimates"][:3]
        parts = [f"weight on the newest level {_num(alpha)}"]
        if not math.isnan(beta):
            parts.append(f"on the newest trend {_num(beta)}")
        if not math.isnan(gamma):
            parts.append(f"on the newest season {_num(gamma)}")
        return ": " + ", ".join(parts)
    if method == "arima":
        coefs = [f"{t} {_num(e)}" for t, e in zip(got["terms"], got["estimates"])
                 if t not in ("sigma^2", "log-likelihood", "AIC")]
        return (": estimates " + ", ".join(coefs)) if coefs else ""
    return ""


def _accuracy_words(accuracy, scale_words) -> str:
    mae, rmse, mape, mase = accuracy
    mape_words = f", MAPE {_num(mape)} %" if math.isfinite(mape) else ""
    return (f"off by {_num(mae)} on average (MAE; RMSE {_num(rmse)}{mape_words}, MASE {_num(mase)}: "
            f"{_mase_words(scale_words)})")


def _mase_words(scale_words) -> str:
    """What MASE below 1 means (Hyndman & Koehler 2006): the errors on the held-back readings were smaller than the
    one-step errors of the simple forecast within the fitted readings, not smaller than its errors on the held-back
    readings (forecasting further ahead is harder, so the simple forecast itself often scores above 1)."""
    return (f"below 1 means smaller than the one-step errors of {scale_words} within the fitted readings, not its "
            "errors on the held-back readings")


def _diebold_mariano(results, held, what, groups, label):
    """compare_forecasts_for with exactly two methods: R forecast::dm.test(e1, e2) with its defaults (h = 1, power =
    2, two-sided) on the two methods' errors on the held-back readings (statsmodels batch 1, approved by Manish
    2026-12-03, 1.10; J3: R forecast, the package the word already runs). Gives back the test row."""
    from .._r import r_call

    (first, _, e1), (second, _, e2) = results
    found = r_call("d <- forecast::dm.test(e1, e2); list(s = unname(d$statistic), p = d$p.value)",
                   packages=("forecast",), what="the Diebold-Mariano test (R forecast::dm.test())", e1=e1, e2=e2)
    statistic, p = float(np.asarray(found["s"])[0]), float(np.asarray(found["p"])[0])
    print(f"Are the errors of {first} and {second} on the last {held} readings of {what} really different? "
          f"Diebold-Mariano test, DM = {_num(statistic)}, {_p_shown(p)} (R forecast::dm.test(), squared errors, "
          f"both directions, the errors treated as one-step errors: h = 1). The {held} errors come from one forecast "
          f"made at one time, 1 to {held} steps ahead, so they are linked, and this p-value is too small: read it as "
          "a rough guide.")
    row = {", ".join(groups): label} if groups else {}
    row.update({"method": f"{first} against {second} (Diebold-Mariano test)", "statistic name": "DM",
                "statistic": statistic, "p-value": p})
    return row


def _with_outside(one, column, outside, frame, held, steps_ahead, step_name):
    """forecast(using=): the readings to fit, the outside columns beside them, their values in the steps forecast, and
    the rows of those steps (statsmodels batch 3, 3.3). The steps are the last rows of the series whose column is
    empty and whose outside columns are filled; with check_on_last= there are none, and the last rows are checked."""
    x = frame[outside].to_numpy(dtype=float, na_value=np.nan)[one.rows]
    values = np.asarray(one.values, dtype=float)
    future = 0
    while future < len(values) and np.isnan(values[len(values) - 1 - future]):
        future += 1
    what = f'"{column}"' + (f" for {one.label}" if one.label else "")
    if held is not None:
        if future:
            raise SimplydataError(f"check_on_last= checks the forecast on the last filled rows of {what}; remove the "
                                  f"{future} rows at the end whose {column} is empty first.")
        if np.isnan(x).any():
            raise SimplydataError(f"using= needs every value of {', '.join(outside)} filled in.")
        return values, x[: len(values) - held], x[len(values) - held:], []
    if future == 0:
        raise SimplydataError(f"using= needs the values of {', '.join(outside)} in the steps to forecast: add rows at "
                              f"the end with {', '.join(outside)} filled and {column} empty, one for each step (or "
                              "give check_on_last= to check the forecast on the last rows).")
    if steps_ahead != 12 and steps_ahead != future:
        raise SimplydataError(f"With using=, the steps forecast are the {future} rows at the end of {what} whose "
                              f"{column} is empty; steps_ahead={steps_ahead} does not match. Leave out steps_ahead=.")
    if np.isnan(x).any():
        raise SimplydataError(f"using= needs every value of {', '.join(outside)} filled in, in the fitted rows and "
                              "in the rows to forecast.")
    n = len(values) - future
    return values[:n], x[:n], x[n:], list(one.rows[n:])


def _pettitt_rows(one, column, raw, groups):
    """find_change_points_in(based_on="ranks") for one series: R trend::pettitt.test, its two pieces as rows (with
    the statistic and the p-value), and the sentences (book gaps, batch E1, AA15)."""
    from .summaries import _p_sentence

    n = len(one.values)
    if np.all(one.values == one.values[0]):
        raise SimplydataError("find_change_points_in() needs readings that vary; here every reading is the same, "
                              "so there is no change to find.")
    got = fc.r_pettitt(one.values)
    k = got["k"][0]  # trend: the last reading before the change (R counts from 1)
    if raw is not None:
        at = [_time_value(raw[one.rows[i]]) for i in (0, k - 1, k, n - 1)]
        before, after, where = "up to", "from", ["after " + _shown(_time_value(raw[one.rows[j - 1]]))
                                                 for j in got["k"]]
    else:
        at = [0, k - 1, k, n - 1]
        before, after, where = "up to reading", "from reading", [f"after reading {j - 1}" for j in got["k"]]
    what = f'"{column}"' + (f" for {one.label}" if one.label else "")
    average = got["average"]
    p = got["p"]
    u = f"{got['statistic']:.0f}"  # twice a rank sum minus a whole number: always whole
    print(f"The most likely change in {what} is {where[0]}: the average is {_num(average[0])} {before} "
          f"{_shown(at[1])}, then {_num(average[1])} {after} {_shown(at[2])} on (Pettitt's test, U* = {u}).")
    if len(where) > 1:
        print(f"  Pettitt's statistic is as large {_list_words(where)}; the first is shown.")
    if p < 0.5:  # Pettitt's approximation is good up to 0.5 (Pettitt 1979)
        print("  " + _p_sentence(p, if_none="there were truly no change in level", this="a split this clear or clearer",
                                 not_shown=None))
    else:  # above 0.5 the approximation is rough, and trend stops it at 1: no number is given as if it were exact
        print("  Pettitt's p-value is 0.5 or more here. Above 0.5 his formula is only a rough guide, so the "
              "table's p-value is not exact" + (" (it shows 1, the most the formula allows)" if p >= 1 else "") + ".")
    if p >= 0.05:
        print("  So there is no clear sign of a change in level; the split shown is only the most likely place if "
              "there is one.")
    if got["tied"] > n / 2:
        print(f"  Note: {got['tied']} of the {n} readings share their value with another; many ties weaken a rank "
              "test such as Pettitt's.")
    rows = []
    for j, (first, last, count) in enumerate(((at[0], at[1], k), (at[2], at[3], n - k))):
        row = {", ".join(groups): one.label} if groups else {}
        row.update({"piece": j + 1, "from": first, "to": last, "readings": count, "average": float(average[j]),
                    "standard deviation": float(got["spread"][j]), "statistic": got["statistic"], "p-value": p})
        rows.append(row)
    return rows


class ForecastWords:
    def _forecast_series(self, step_name, column, sorted_by, for_each, method, example):
        """Each series, checked: filled (ARIMA may have empty cells) and evenly spaced."""
        series = series_of(self, column, sorted_by, for_each, step_name, example)
        for one in series:
            if method != "arima":
                need_filled(one, column, step_name, sorted_by)
            if sorted_by is not None:
                need_regular(one, step_name, sorted_by)
        return series

    @friendly(renamed={"method": "test_method", "for_each": "for_each_group_in"})
    def forecast(self: _Same, column=None, sorted_by=None, steps_ahead=12, test_method="exponential smoothing",
                 repeats_every=None, trend=True, season="added", order=None, seasonal_order=None, interval=95,
                 check_on_last=None, show="forecast", for_each_group_in=None, using=None, rows_back=None,
                 wander_together=False) -> _Same:
        """Forecast the next values of a column, with an interval for each.

        table = sdata.get_example("visitors")
        table.forecast("visitors", sorted_by="month", steps_ahead=12, repeats_every="year", for_each_group_in="museum")
        Gives back one row per future step: the sorted_by column carried
        on (months stay months), the forecast and its interval= (95 %) low and high. test_method=
        "exponential smoothing" (the default: Holt-Winters, a level, a trend unless trend=False, and a
        season with repeats_every=, season "added" or "multiplied"; R HoltWinters), "last value" (R
        forecast::naive), "same season last time" (R snaive), "average" (R meanf), "straight on" (the
        line from the first to the last reading carried on: R rwf(drift = TRUE)) or "arima" (R arima
        with order=(p, d, q): past values, differences, past errors; seasonal_order= the same for the
        season; empty cells allowed). order="automatic" lets R forecast::auto.arima choose both orders
        (the differences by a test, the rest by AICc), trying every order for series of up to 1,000
        readings (Hyndman & Khandakar 2008); the printout names the order it chose, and says the intervals
        are a little too narrow because the
        order was chosen from the same data. check_on_last=12 fits on all but the last 12 rows, forecasts them
        and says how far off it was (R forecast::accuracy: MAE, RMSE, MAPE, MASE); the table gains the
        actual values and the errors. show="model" gives the fitted weights or estimates instead. All in
        R itself: needs simplydata[r] and R with the forecast package.
        trend="automatic" and season="automatic" let R forecast::ets choose the form of exponential smoothing (added
        or multiplied errors, no trend, an added or a damped trend, no season, an added or a multiplied season) by
        AICc; the printout names the form it chose, such as ETS(M,Ad,M). test_method="season removed first" takes the
        season out first (STL, as add_trend_and_season), forecasts what is left by exponential smoothing whose form
        ets chooses, and puts the season back (R forecast::stlf(s.window = 7)); it needs repeats_every=.
        using=["temperature"] with test_method="arima" lets outside columns help (ARIMA with regressors, R
        forecast::Arima(xreg =) or auto.arima(xreg =), as statsmodels SARIMAX(exog=)): the steps forecast are the
        last rows, whose column is empty and whose using= columns are filled (or the last check_on_last= rows).
        A list of columns forecasts them together, each from the past of all of them (statsmodels):
          table = sdata.get_example("sensor")
          table.forecast(["signal", "vibration"], sorted_by="time", rows_back=2)
        fits a vector autoregression with rows_back= past values (statsmodels VAR; rows_back="automatic" chooses it
        by AIC); order=(1, 0, 1) fits VARMAX (past values and past errors; the middle number must be 0);
        wander_together=True fits the error-correction model (statsmodels VECM) for columns that wander together,
        with the number of links chosen by statsmodels select_coint_rank; show="what helps predict" gives the Granger
        tests (statsmodels grangercausalitytests): does the past of one column help predict another? They need columns
        that are steady over
        time (table.check_steady_over_time(...)): two columns that wander can seem to help each other when they have
        nothing to do with each other. One row per column and step, with "column" first.
        """
        step_name = "forecast"
        example = 'table.forecast("visitors", sorted_by="month", repeats_every="year")'
        if isinstance(column, (list, tuple)):  # statsmodels batch 3 (approved by Manish 2026-12-03, 3.4)
            import inspect

            from .forecasts_together import forecast_together

            options = dict(locals())
            allowed = ("self", "column", "sorted_by", "steps_ahead", "interval", "show", "order", "rows_back",
                       "wander_together")
            given = [f"{name}=" for name, p in inspect.signature(ForecastWords.forecast).parameters.items()
                     if name not in allowed and options[name] is not p.default and options[name] != p.default]
            if given:
                raise SimplydataError("A list of columns forecasts them together (statsmodels VAR, VARMAX or VECM) from "
                                      f"sorted_by=, rows_back=, order=, wander_together=, steps_ahead=, interval= and "
                                      f"show=; leave out {', '.join(given)}.\nFor example, table.forecast("
                                      f"{list(column)!r}, sorted_by={sorted_by!r}, rows_back=2)".replace("'", '"'))
            return forecast_together(self, list(column), sorted_by, steps_ahead, interval, show, order, rows_back,
                                     wander_together)
        for option, value in (("rows_back", rows_back), ("wander_together", wander_together)):
            if value not in (None, False):
                raise SimplydataError(f"{option}= is for forecasting a list of columns together, such as "
                                      'table.forecast(["signal", "vibration"], sorted_by="time", rows_back=2).')
        self._need_name(step_name, "the column", column, example)
        chosen = fc.read_method(test_method, step_name)
        if show not in SHOWS:
            raise choice_error(step_name, "show", show, list(SHOWS))
        if show == "model" and chosen not in ("exponential smoothing", "arima", "season removed first"):
            raise SimplydataError('show="model" is for test_method="exponential smoothing", "arima" or "season removed '
                                  'first" (the other methods have nothing fitted to show).')
        kind = {"additive": "added", "multiplicative": "multiplied"}.get(season, season)
        if kind not in ("added", "multiplied", "automatic"):
            raise choice_error(step_name, "season", season, ["added", "multiplied", "automatic"])
        if not (isinstance(trend, bool) or trend == "automatic"):
            raise SimplydataError('trend= is True (a trend, the default), False (none) or "automatic" (R forecast::ets '
                                  "chooses).")
        automatic_form = chosen == "exponential smoothing" and "automatic" in (trend, kind)
        outside = []
        if using is not None:  # statsmodels batch 3 (approved by Manish 2026-12-03, 3.3)
            outside = [using] if isinstance(using, str) else list(using) if isinstance(using, (list, tuple)) else None
            if not outside or not all(isinstance(c, str) for c in outside):
                raise SimplydataError('using= is a list of column names, such as using=["temperature"].')
            if chosen != "arima":
                raise SimplydataError('using= lets outside columns help an ARIMA forecast; give test_method="arima" '
                                      'with order= (or order="automatic").\nFor example:  table.forecast("visitors", '
                                      'sorted_by="month", test_method="arima", order="automatic", using=["temperature"])')
            if column in outside:
                raise SimplydataError(f'"{column}" is the column forecast; using= names the other columns that help.')
            self._need_columns(*outside)
            self._need_numbers(*outside, step=step_name)
        steps = fc.read_whole(steps_ahead, "steps_ahead", step_name)
        level = fc.read_interval(interval, step_name)
        order = fc.read_order(order, "order", step_name)
        seasonal_order = fc.read_order(seasonal_order, "seasonal_order", step_name)
        held = None if check_on_last is None else fc.read_whole(check_on_last, "check_on_last", step_name)
        groups = self._group_columns(step_name, for_each_group_in, [column]) if for_each_group_in is not None else []
        from .. import _trend_season as ts

        rows, how, chosen_orders, all_positive, period, forms = [], None, [], True, None, []
        outside_frame = None if not outside else self._frame.select(outside).to_pandas()
        for one in self._forecast_series(step_name, column, sorted_by, for_each_group_in, chosen, example):
            period = ts.read_repeats_every(repeats_every, one, step_name, needed=False)
            values = one.values
            xreg = new_xreg = None
            if outside:
                values, xreg, new_xreg, future = _with_outside(one, column, outside, outside_frame, held, steps_ahead,
                                                               step_name)
            n = len(values)
            if held is not None and held > n - 3:
                raise SimplydataError(f"check_on_last={held} leaves too few readings to fit ({n} in all).")
            fit_values = values if held is None else values[: n - held]
            fc.check_options(chosen, period, len(fit_values), kind, order, seasonal_order, step_name, trend)
            if chosen == "arima" and np.isnan(fit_values).any():
                print(f"Note: {int(np.isnan(fit_values).sum())} empty cells are left as gaps; ARIMA handles them, "
                      "as R arima.")
            ahead = (steps if not outside else len(future)) if held is None else held
            got = fc.r_forecast(fit_values, period, chosen, ahead, level, trend, kind, order, seasonal_order,
                                test=None if held is None else values[n - held:], xreg=xreg, new_xreg=new_xreg,
                                xnames=outside)
            what = f'"{column}"' + (f" for {one.label}" if one.label else "")
            if outside:
                print(f"For {what}, {', '.join(chr(34) + c + chr(34) for c in outside)} help"
                      f"{'s' if len(outside) == 1 else ''}: ARIMA with "
                      f"{'it as a regressor' if len(outside) == 1 else 'them as regressors'} (R forecast::"
                      f"{'auto.arima' if order == 'automatic' else 'Arima'}(xreg =)), and "
                      + (f"the {ahead} rows after the fitted ones give their values in the steps forecast."
                         if held is None else f"their values in the last {held} rows are used to check it."))
            if automatic_form or chosen == "season removed first":
                form = got["form"]
                forms.append(form)
                inner = form.split("+")[-1].strip()
                said = (f"ets chose {form}: {fc.ets_words(form)}" if automatic_form else
                        f"once the season was removed, ets chose {inner} for what is left: {fc.ets_words(inner)}")
                print(f"For {what}, {said} (the smallest AICc). The form was chosen from the data, so the intervals "
                      "are a little too narrow.")
            if order == "automatic":
                all_positive = all_positive and bool(np.nanmin(fit_values) > 0)
                name, words, call, choice = fc.chosen_words(got, period, got.get("terms", ()))
                print(f"For {what}, {choice[0].lower() + choice[1:]}")
                chosen_orders.append(name)
            else:
                name, words, call = fc.method_words(chosen, period, trend, kind, order, seasonal_order)
            if outside:
                call = (call.replace("auto.arima(x", "auto.arima(x, xreg = the using= columns") if order == "automatic"
                        else call.replace("arima(x, ", "forecast::Arima(x, ").replace(
                            'method = "ML")', 'xreg = the using= columns, method = "ML")'))
                call = call.replace("forecast::forecast(fit, h)", "forecast::forecast(fit, xreg = their values ahead)")
            how = (name, words, call)
            label = {", ".join(groups): one.label} if groups else {}
            if show == "model":
                for term, estimate, error in zip(got["terms"], got["estimates"], got["errors"]):
                    rows.append({**label, "term": term, "estimate": float(estimate), "standard error": float(error)})
                print(f"Fitted {what} by {name} ({words}){_model_words(chosen, got)}.")
                continue
            lag = fc.box_lag(int((~np.isnan(fit_values)).sum()), period)
            mean, low, high = got["mean"], got["low"], got["high"]
            if held is None and outside:
                raw = self._frame[sorted_by].to_numpy() if sorted_by is not None else None
                times = [_time_value(raw[r]) for r in future] if raw is not None else None
                print(f"Forecast of {what} for the {ahead} rows after the fitted ones by {name}"
                      f"{_model_words(chosen, got)}: first {_num(mean[0])} ({level:g} % prediction interval "
                      f"{_num(low[0])} to {_num(high[0])})" + (f"; last {_num(mean[-1])} ({_num(low[-1])} to "
                                                               f"{_num(high[-1])})" if ahead > 1 else "")
                      + "." + _box_words(got["box"], lag))
            elif held is None:
                times = future_times(self, one, sorted_by, ahead) if sorted_by is not None else None
                first, last = _ahead_words(one, 1, True), _ahead_words(one, ahead, False)
                text = (f"Forecast of {what} for {_next_words(one, ahead)} by {name} ({words})"
                        f"{_model_words(chosen, got)}. {first}: {_num(mean[0])} ({level:g} % prediction interval "
                        f"{_num(low[0])} to {_num(high[0])})")
                if ahead > 1:
                    text += f"; {last}: {_num(mean[-1])} ({_num(low[-1])} to {_num(high[-1])})"
                print(text + "." + _box_words(got["box"], lag))
            else:
                raw = self._frame[sorted_by].to_numpy() if sorted_by is not None else None
                times = [_time_value(raw[r]) for r in one.rows[n - held:]] if raw is not None else None
                scale = "the same season last time" if period and period > 1 else "the last value"
                print(f"Checked on the last {held} readings of {what}: {name} ({words}), fitted on the readings "
                      f"before{_model_words(chosen, got)}, was {_accuracy_words(got['accuracy'], scale)}.")
            for j in range(ahead):
                row = dict(label)
                if times is not None:
                    row[sorted_by] = times[j]
                row.update({"steps ahead": j + 1, "forecast": float(mean[j]),
                            f"forecast {level:g} % prediction low": float(low[j]),
                            f"forecast {level:g} % prediction high": float(high[j])})
                if held is not None:
                    actual = float(values[n - held + j])
                    row.update({"actual": actual, "error": actual - float(mean[j])})
                row["method"] = (name if order == "automatic" else got["form"] if automatic_form else chosen)
                rows.append(row)
        name, words, call = how
        extra = "; accuracy as R forecast::accuracy(f, held-back readings)" if held is not None else ""
        interval_words = f"; {level:g} % intervals" if show == "forecast" else ""
        if automatic_form and len(set(forms)) > 1:
            name = "exponential smoothing, each form chosen by ets"
        if order == "automatic":
            name = "ARIMA, each order chosen by auto.arima" if len(set(chosen_orders)) > 1 else name
            print(f"Method: {name}, as R {call}{interval_words}{extra} (run in R).")
            if "log" not in column.lower() and all_positive and period:
                print("Note: when the swings grow with the level, the log of the column often forecasts better: add "
                      f'it with table.add_column("log {column}", "log({column})") and forecast that column.')
        else:
            print(f"Method: {name} ({words}), as R {call}{interval_words}{extra} (run in R).")
        data = {key: [r[key] for r in rows] for key in rows[0]}
        return self._new_table(nw.from_dict(data, backend=self._frame.implementation))

    @friendly(renamed={"methods": "test_method", "for_each": "for_each_group_in"})
    def compare_forecasts_for(self: _Same, column=None, sorted_by=None, test_method=None, check_on_last=12, repeats_every=None,
                              order=None, seasonal_order=None, for_each_group_in=None) -> _Same:
        """Which forecast method would have done best on the last rows? (R forecast::accuracy)

        table = sdata.get_example("visitors")
        table.compare_forecasts_for("visitors", sorted_by="month", repeats_every="year", for_each_group_in="museum")
        Each method in test_method= is fitted on all but the last
        check_on_last= rows (12) and forecasts them; the methods are ranked by MASE, the average error
        divided by the average one-step error of the simplest forecast inside the fitted rows (the same
        season last time with repeats_every=, otherwise the last value): below 1 means smaller errors than
        that, not better than the simple forecast on the held-back rows. Also MAE
        (the average size of the errors), RMSE and MAPE (the average error in % of the actual values).
        test_method= defaults to "last value", "same season last time" (with repeats_every=; else "average"),
        "straight on" and "exponential smoothing"; "season removed first" (R forecast::stlf) can be given too;
        "arima" needs order= (three numbers, or "automatic":
        R forecast::auto.arima chooses the order on the fitted rows only). Runs in R itself (simplydata[r]).
        Gives back one row per method. With exactly two methods a last row asks whether their errors on the
        held-back rows really differ: the Diebold-Mariano test (R forecast::dm.test(), its defaults: squared errors,
        h = 1, two-sided), with "statistic name", "statistic" and "p-value". The held-back errors come from one
        forecast, 1 to check_on_last= steps ahead, so they are linked and its p-value is too small.
        """
        step_name = "compare_forecasts_for"
        example = 'table.compare_forecasts_for("visitors", sorted_by="month", repeats_every="year")'
        self._need_name(step_name, "the column", column, example)
        if test_method is None:
            chosen = None
        else:
            if isinstance(test_method, str):
                test_method = [test_method]
            chosen = list(dict.fromkeys(fc.read_method(m, step_name) for m in test_method))
            if len(chosen) < 2:
                raise SimplydataError(f"{step_name}() needs at least two methods to compare, such as "
                                      'test_method=["last value", "exponential smoothing"].')
        held = fc.read_whole(check_on_last, "check_on_last", step_name)
        order = fc.read_order(order, "order", step_name)
        seasonal_order = fc.read_order(seasonal_order, "seasonal_order", step_name)
        groups = self._group_columns(step_name, for_each_group_in, [column]) if for_each_group_in is not None else []
        from .. import _trend_season as ts

        any_arima = chosen is not None and "arima" in chosen
        rows, scale = [], None
        for one in self._forecast_series(step_name, column, sorted_by, for_each_group_in, "arima" if any_arima else "", example):
            period = ts.read_repeats_every(repeats_every, one, step_name, needed=False)
            seasonal = bool(period and period > 1)
            these = chosen or ["last value", "same season last time" if seasonal else "average", "straight on",
                               "exponential smoothing"]
            n = len(one.values)
            if held > n - 3:
                raise SimplydataError(f"check_on_last={held} leaves too few readings to fit ({n} in all).")
            train, test = one.values[: n - held], one.values[n - held:]
            if np.isnan(test).any() or (np.isnan(train).any() and these != ["arima"]):
                need_filled(one, column, step_name, sorted_by)
            scale = "the same season last time" if seasonal else "the last value"
            results = []
            for method in these:
                fc.check_options(method, period, len(train), "added", order if method == "arima" else None,
                                 seasonal_order if method == "arima" else None, step_name)
                got = fc.r_forecast(train, period, method, held, 95.0, True, "added",
                                    order if method == "arima" else None,
                                    seasonal_order if method == "arima" else None, test=test)
                if method == "arima" and order == "automatic":
                    label, _, _, _ = fc.chosen_words(got, period)
                    where = f'"{column}"' + (f" for {one.label}" if one.label else "")
                    print(f"For {where}, auto.arima chose {label} on the readings before the last {held} (the "
                          "differences by a test, then the smallest AICc among the orders it tried).")
                    method = f"arima ({label}, chosen by auto.arima)"
                results.append((method, got["accuracy"], np.asarray(test, dtype=float) - got["mean"]))
            ranked = sorted(results, key=lambda item: (math.isnan(item[1][3]), item[1][3]))
            what = f'"{column}"' + (f" for {one.label}" if one.label else "")
            best, *others = ranked
            then = ", ".join(f"{m} ({_num(a[3])})" for m, a, _ in others)
            print(f"Best on the last {held} readings of {what}: {best[0]} (MASE {_num(best[1][3])}), then {then}. "
                  f"{_mase_words(scale)[0].upper() + _mase_words(scale)[1:]}.")
            for rank, (method, accuracy, _) in enumerate(ranked, start=1):
                row = {", ".join(groups): one.label} if groups else {}
                row.update({"method": method, "MAE": float(accuracy[0]), "RMSE": float(accuracy[1]),
                            "MAPE": float(accuracy[2]), "MASE": float(accuracy[3]), "rank": rank})
                rows.append(row)
            if len(results) == 2:  # statsmodels batch 1 (approved by Manish 2026-12-03, 1.10, J3: R forecast)
                rows.append(_diebold_mariano(results, held, what, groups, one.label))
        print(f"Method: each method fitted on all but the last {held} readings and checked on them, as R "
              "forecast::accuracy(f, held-back readings) (MASE scaled by the in-sample error of "
              f"{'forecast::snaive' if scale.startswith('the same') else 'forecast::naive'}); run in R.")
        keys = list(dict.fromkeys(k for r in rows for k in r))
        data = {key: [r.get(key) for r in rows] for key in keys}  # an empty cell where a row has no value
        return self._new_table(nw.from_dict(data, backend=self._frame.implementation))

    @friendly(renamed={"for_each": "for_each_group_in"})
    def find_change_points_in(self: _Same, column=None, sorted_by=None, change="average", penalty="mbic", for_each_group_in=None,
                              based_on="averages") -> _Same:
        """Find the points where the average of a column jumps to a new level (R changepoint, PELT).

        table = sdata.get_example("river")
        table.find_change_points_in("nitrate", sorted_by="date", for_each_group_in="station")
        Splits the readings, in the order of sorted_by=, into pieces with their own average, and gives
        back one row per piece: where it starts and ends (positions from 0 without sorted_by=), how many readings, its average (and its
        standard deviation). change="average" (R changepoint::cpt.mean, after dividing the readings by
        mad(diff(x)) / sqrt(2): simplydata's choice of noise size, because cpt.mean assumes noise with
        standard deviation 1 and changepoint itself does not scale) or "average and spread"
        (R cpt.meanvar: the spread may jump too). The search is PELT; penalty= "mbic" (the default, as
        R), "bic", "aic" or "hannan-quinn" sets how big a jump must be to count (a smaller penalty, such
        as "aic", finds more points). The readings are taken in order, with no empty cells. The
        method takes them as independent of each other: when each reading is like the one before, it finds too many
        points. Runs in R itself (simplydata[r]).
        based_on="ranks" runs Pettitt's test instead (R trend::pettitt.test()): the one most likely change in level,
        found from the ranks of the readings (a Mann-Whitney statistic at every split), with a p-value. It finds one
        change only, and its p-value is an approximation, good below 0.5; the two pieces come back with the
        statistic (U*) and the p-value on each row. It takes no penalty= and looks for a change in the average only.
          table.find_change_points_in("nitrate", sorted_by="date", for_each_group_in="station", based_on="ranks")
        """
        step_name = "find_change_points_in"
        example = 'table.find_change_points_in("nitrate", sorted_by="date", for_each_group_in="station")'
        self._need_name(step_name, "the column", column, example)
        kind = fc.read_change(change, step_name)
        chosen_penalty = fc.read_penalty(penalty, step_name)
        if based_on not in ("averages", "ranks"):
            raise choice_error(step_name, "based_on", based_on, ["averages", "ranks"])
        ranks = based_on == "ranks"
        if ranks and chosen_penalty != "mbic":
            raise SimplydataError('Pettitt\'s test (based_on="ranks") has no penalty: it tests the one most '
                                  'likely change. Leave out penalty=, or leave out based_on= for the PELT search with '
                                  f'penalty="{penalty}".')
        if ranks and kind != "average":
            raise SimplydataError('Pettitt\'s test (based_on="ranks") looks for one shift in level, not in the spread: '
                                  'leave out change=, or leave out based_on= for change="average and spread" (PELT).')
        groups = self._group_columns(step_name, for_each_group_in, [column]) if for_each_group_in is not None else []
        series = series_of(self, column, sorted_by, for_each_group_in, step_name, example)  # checks sorted_by= too
        raw = self._frame[sorted_by].to_numpy() if sorted_by is not None else None
        rows = []
        for one in series:
            need_filled(one, column, step_name, sorted_by)
            if len(one.values) < 4:
                raise SimplydataError(f"{step_name}() needs at least 4 readings; there are {len(one.values)}.")
            if ranks:
                rows += _pettitt_rows(one, column, raw, groups)
                continue
            got = fc.r_change_points(one.values, kind, chosen_penalty)
            starts, ends = got["starts"], got["ends"]
            if raw is not None:
                first = [_time_value(raw[one.rows[s - 1]]) for s in starts]
                last = [_time_value(raw[one.rows[e - 1]]) for e in ends]
                before, after = "up to", "from"
            else:
                first, last = [int(s) - 1 for s in starts], [int(e) - 1 for e in ends]  # R counts from 1; Python from 0
                before, after = "up to reading", "from reading"
            what = f'"{column}"' + (f" for {one.label}" if one.label else "")
            count = len(starts) - 1
            if count == 0:
                print(f"{what} has no change point: its average stays near {_num(got['average'][0])}.")
            else:
                pieces = [f"{_num(got['average'][0])} {before} {_shown(last[0])}"]
                for j in range(1, count):
                    pieces.append(f"{_num(got['average'][j])} from {_shown(first[j])} to {_shown(last[j])}")
                pieces.append(f"{_num(got['average'][-1])} {after} {_shown(first[-1])} on")
                times = "once" if count == 1 else "twice" if count == 2 else f"{count} times"
                print(f"{what} changes {times}: the average is " + ", then ".join(pieces) + ".")
            for j in range(len(starts)):
                row = {", ".join(groups): one.label} if groups else {}
                row.update({"piece": j + 1, "from": first[j], "to": last[j],
                            "readings": int(ends[j] - starts[j] + 1), "average": float(got["average"][j]),
                            "standard deviation": float(got["spread"][j])})
                rows.append(row)
        if ranks:
            print("Method: Pettitt's rank test for one change in level, as R trend::pettitt.test(x) (run in R): U* is the "
                  "largest Mann-Whitney statistic over every split, the change is after the reading where it is "
                  "largest, and the averages and standard deviations of the two pieces are R mean() and sd(). "
                  "Pettitt's p-value is an approximation (Pettitt 1979), good when it is below 0.5. The test finds one "
                  "change only; for several, leave out based_on= (the PELT search).")
            data = {key: [r[key] for r in rows] for key in rows[0]}
            return self._new_table(nw.from_dict(data, backend=self._frame.implementation))
        call = ('changepoint::cpt.mean(x / s, method = "PELT", penalty = "{p}"), where s = mad(diff(x)) / sqrt(2). '
                "Dividing by s is simplydata's choice, not part of changepoint: cpt.mean assumes noise with "
                "standard deviation 1, and s is the noise size read from the differences between neighbours, "
                "so the jumps themselves do not inflate it" if kind == "average" else
                'changepoint::cpt.meanvar(x, method = "PELT", penalty = "{p}")').format(p=fc.PENALTIES[chosen_penalty])
        print(f"Method: PELT search for changes in the {kind} with the {fc.PENALTIES[chosen_penalty]} penalty, as R "
              f"{call} (run in R).")
        data = {key: [r[key] for r in rows] for key in rows[0]}
        return self._new_table(nw.from_dict(data, backend=self._frame.implementation))
