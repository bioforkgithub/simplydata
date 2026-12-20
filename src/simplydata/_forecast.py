"""Forecasts, their accuracy, and change points: all run in R itself (simplydata[r]).

Python has no package that gives R's numbers here, so every number comes from R through
simplydata._r.r_call:
* "last value", "same season last time", "average", "straight on": R forecast::naive, snaive, meanf,
  rwf(drift = TRUE), with their own interval formulas;
* "exponential smoothing": R stats::HoltWinters (statsmodels ExponentialSmoothing updates the season
  in another order and gives other numbers), forecast with intervals by forecast::forecast(), which
  uses R's predict(fit, prediction.interval = TRUE);
* "arima": R stats::arima(method = "ML") (statsmodels SARIMAX matches the estimates only to about
  2e-5), forecast by forecast::forecast() (the forecast +/- the normal quantile times predict()'s
  standard error); with order="automatic", R forecast::auto.arima() chooses the differences by a test
  (KPSS; the seasonal one by the strength of the season) and the other orders by AICc (Hyndman &
  Khandakar 2008), searching every order (stepwise = FALSE, approximation =
  FALSE) for series of up to FULL_SEARCH_LIMIT readings and with its own quicker defaults above that;
* check_on_last= / compare_forecasts_for: R forecast::accuracy() on the held-back readings (MASE scaled
  by the in-sample error of the seasonal naive forecast);
* the leftover errors: R Box.test(residuals, lag, type = "Ljung-Box", fitdf = the fitted values as
  forecast::checkresiduals counts them: the ARIMA estimates, every ets value, none for HoltWinters),
  lag as forecast::checkresiduals (2 cycles, or 10, at most a fifth of the readings); the printout
  names the degrees of freedom;
* find_change_points_in: R changepoint::cpt.mean (PELT) on the readings divided by
  mad(diff(x)) / sqrt(2) (cpt.mean assumes noise with standard deviation 1), or cpt.meanvar. The
  scaling is simplydata's own choice of preprocessing (listed in tests/test_no_own_methods.py): the
  changepoint help and Killick and Eckley (2014, J. Stat. Softw. 58(3)) do not prescribe one.
"""

from __future__ import annotations

import math

import numpy as np

from ._errors import SimplydataError, choice_error

METHODS = ("last value", "same season last time", "average", "straight on", "exponential smoothing", "arima",
           "season removed first")
METHOD_ALIASES = {
    "naive": "last value", "seasonal naive": "same season last time", "snaive": "same season last time",
    "mean": "average", "meanf": "average", "drift": "straight on", "rwf": "straight on",
    "line from first to last": "straight on",
    "holt-winters": "exponential smoothing", "holt winters": "exponential smoothing",
    "holtwinters": "exponential smoothing", "hw": "exponential smoothing", "sarima": "arima",
    "stlf": "season removed first",  # statsmodels batch 3 (approved by Manish 2026-12-03, 3.2): accepted, not taught
}
R_NAME = {"last value": "naive", "same season last time": "snaive", "average": "meanf", "straight on": "drift",
          "exponential smoothing": "hw", "arima": "arima", "season removed first": "stlf"}
SEASONAL = ("same season last time", "season removed first")
STL_SEASON_WINDOW = 7  # stlf(s.window = 7): add_trend_and_season's season_window= default, R stl's smallest
ETS_PARTS = {"error": {"A": "added errors", "M": "multiplied errors"},
             "trend": {"N": "no trend", "A": "an added trend", "Ad": "an added trend that dies down (damped)",
                       "M": "a multiplied trend", "Md": "a multiplied trend that dies down (damped)"},
             "season": {"N": "no season", "A": "an added season", "M": "a multiplied season"}}
CHANGES = ("average", "average and spread")
CHANGE_ALIASES = {"mean": "average", "mean and variance": "average and spread", "meanvar": "average and spread"}
PENALTIES = {"mbic": "MBIC", "bic": "BIC", "aic": "AIC", "hannan-quinn": "Hannan-Quinn"}
PENALTY_ALIASES = {"sic": "bic", "hq": "hannan-quinn"}
AUTOMATIC = ("automatic", "auto", "auto.arima", "auto arima")  # order= spellings that ask auto.arima to choose
FULL_SEARCH_LIMIT = 1000  # auto.arima searches every order (stepwise = FALSE) up to this many readings

_R_FORECAST = """
y <- stats::ts(x, frequency = m)
fit <- NULL
f <- switch(method,
  naive = forecast::naive(y, h = h, level = level),
  snaive = forecast::snaive(y, h = h, level = level),
  meanf = forecast::meanf(y, h = h, level = level),
  drift = forecast::rwf(y, h = h, drift = TRUE, level = level),
  hw = { fit <- stats::HoltWinters(y, beta = if (with_trend) NULL else FALSE,
                                   gamma = if (m > 1) NULL else FALSE, seasonal = seasonal)
         forecast::forecast(fit, h = h, level = level) },
  ets = { fit <- forecast::ets(y, model = ets_model)
          forecast::forecast(fit, h = h, level = level) },
  stlf = { s <- forecast::stlf(y, h = h, level = level, s.window = s_window); fit <- s$model; s },
  arima = { X <- NULL; NX <- NULL
            if (nx > 0) { X <- matrix(xr, ncol = nx); colnames(X) <- xnames
                          NX <- matrix(newx, ncol = nx); colnames(NX) <- xnames }
            fit <- if (auto && nx > 0) forecast::auto.arima(y, xreg = X, stepwise = !full, approximation = !full)
                   else if (auto) forecast::auto.arima(y, stepwise = !full, approximation = !full)
                   else if (nx > 0) forecast::Arima(y, order = order, seasonal = list(order = sorder, period = m),
                                                    xreg = X, method = "ML")
                   else stats::arima(y, order = order, seasonal = list(order = sorder, period = m), method = "ML")
            forecast::forecast(fit, h = h, level = level, xreg = NX) })
if (auto) fitdf <- sum(fit$arma[1:4])
if (method %in% c("ets", "stlf")) fitdf <- length(fit$par)  # forecast::checkresiduals' modeldf()
b <- stats::Box.test(stats::residuals(f), lag = box_lag, type = "Ljung-Box", fitdf = fitdf)
out <- list(mean = as.numeric(f$mean), low = as.numeric(f$lower), high = as.numeric(f$upper),
            box = c(unname(b$statistic), b$p.value, unname(b$parameter)))
if (auto) out$arma <- fit$arma
if (method %in% c("ets", "stlf")) {
  out$form <- fit$method
  out$terms <- names(fit$par)
  out$estimates <- unname(fit$par)
  out$errors <- rep(NA_real_, length(fit$par))
}
if (method == "hw") {
  out$terms <- c("alpha", "beta", "gamma", "sum of squared errors")
  out$estimates <- c(fit$alpha, if (isFALSE(fit$beta)) NA else fit$beta,
                     if (isFALSE(fit$gamma)) NA else fit$gamma, fit$SSE)
  out$errors <- rep(NA_real_, 4)
}
if (method == "arima") {
  se <- if (length(fit$coef)) sqrt(diag(fit$var.coef)) else numeric(0)
  out$terms <- c(names(fit$coef), "sigma^2", "log-likelihood", "AIC")
  out$estimates <- c(unname(fit$coef), fit$sigma2, fit$loglik, fit$aic)
  out$errors <- c(unname(se), NA, NA, NA)
}
if (!is.null(test)) {
  # the held-out readings as a ts of the same frequency, starting where the forecast starts, so accuracy()
  # scales MASE by the in-sample error of the same season last time (frequency m), as it says
  a <- forecast::accuracy(f, stats::ts(test, frequency = m, start = stats::tsp(f$mean)[1]))
  out$accuracy <- unname(a["Test set", c("MAE", "RMSE", "MAPE", "MASE")])
}
out
"""

_R_CHANGES = """
if (change == "average") {
  s <- stats::mad(diff(x)) / sqrt(2)
  if (!is.finite(s) || s == 0) stop("no_noise")
  found <- changepoint::cpt.mean(x / s, method = "PELT", penalty = penalty)
} else {
  s <- NA_real_
  found <- changepoint::cpt.meanvar(x, method = "PELT", penalty = penalty)
}
ends <- changepoint::cpts(found)
starts <- c(1, ends + 1); ends <- c(ends, length(x))
list(scale = s, starts = starts, ends = ends,
     average = sapply(seq_along(starts), function(i) mean(x[starts[i]:ends[i]])),
     spread = sapply(seq_along(starts), function(i) if (ends[i] > starts[i]) stats::sd(x[starts[i]:ends[i]]) else NA_real_))
"""


def read_method(method, step_name):
    chosen = METHOD_ALIASES.get(method.strip().lower(), method.strip().lower()) if isinstance(method, str) else method
    if chosen not in METHODS:
        raise choice_error(step_name, "test_method", method, list(METHODS))
    return chosen


def read_whole(value, name, step_name, lowest=1, example="12"):
    if isinstance(value, bool) or not isinstance(value, (int, np.integer)) or value < lowest:
        raise SimplydataError(f"{step_name}() needs {name}= as a whole number of at least {lowest}, such as "
                              f"{name}={example}.")
    return int(value)


def read_interval(interval, step_name):
    if isinstance(interval, bool) or not isinstance(interval, (int, float, np.integer, np.floating)) or \
            not 50 <= interval < 100:
        raise SimplydataError(f"{step_name}() needs interval= as a percent from 50 to below 100, such as interval=95.")
    return float(interval)


def read_order(order, name, step_name):
    if order is None:
        return None
    if name == "order" and isinstance(order, str) and order.strip().lower() in AUTOMATIC:
        return "automatic"
    if name == "seasonal_order" and isinstance(order, str) and order.strip().lower() in AUTOMATIC:
        raise SimplydataError(f'{step_name}() chooses the seasonal order too with order="automatic"; leave out '
                              "seasonal_order=.\nFor example:  table.forecast(\"visitors\", sorted_by=\"month\", "
                              'test_method="arima", order="automatic", repeats_every=12)')
    if isinstance(order, str):
        extra = ' or order="automatic" (R forecast::auto.arima chooses it)' if name == "order" else ""
        raise SimplydataError(f"{step_name}() needs {name}= as three whole numbers (past values, differences, past "
                              f"errors), such as {name}=(0, 1, 1){extra}.")
    if not (isinstance(order, (list, tuple)) and len(order) == 3 and
            all(isinstance(v, (int, np.integer)) and not isinstance(v, bool) and v >= 0 for v in order)):
        raise SimplydataError(f"{step_name}() needs {name}= as three whole numbers (past values, differences, past "
                              f"errors), such as {name}=(0, 1, 1).")
    return tuple(int(v) for v in order)


def check_options(method, period, n, season, order, seasonal_order, step_name, trend=True):
    """Friendly errors before R is asked."""
    if method in SEASONAL and period is None:
        raise SimplydataError(f'test_method="{method}" needs repeats_every= (how many readings make one cycle, such as 12).')
    if season == "multiplied" and method != "exponential smoothing":
        raise SimplydataError('season="multiplied" is for test_method="exponential smoothing".')
    if (trend == "automatic" or season == "automatic") and method != "exponential smoothing":
        raise SimplydataError('trend="automatic" and season="automatic" let R forecast::ets choose the form of '
                              'test_method="exponential smoothing" (the default); leave out test_method=.')
    if method == "season removed first":
        if period is not None and period < 2:
            raise SimplydataError('test_method="season removed first" needs a season of at least 2 readings.')
        if trend is not True or season != "added":
            raise SimplydataError('test_method="season removed first" lets R forecast::ets choose the form of what is '
                                  "left once the season is removed, so it takes no trend= or season=.")
        if n < 2 * period:
            raise SimplydataError(f"Removing the season needs at least two full cycles ({2 * period} readings); there "
                                  f"are {n}.")
    if method == "arima":
        if order is None:
            raise SimplydataError('test_method="arima" needs order= : how many past values, differences and past errors, '
                                  'such as order=(0, 1, 1), or order="automatic" to let R forecast::auto.arima '
                                  "choose it from the data (the printout names the order it chose).")
        if order == "automatic" and seasonal_order is not None:
            raise SimplydataError('order="automatic" lets auto.arima choose the seasonal order too, so leave out '
                                  "seasonal_order= (or give both orders yourself).\n"
                                  'For example:  table.forecast("visitors", sorted_by="month", test_method="arima", '
                                  'order="automatic", repeats_every=12)')
        if seasonal_order is not None and period is None:
            raise SimplydataError("seasonal_order= needs repeats_every= (how many readings make one cycle).")
    elif order is not None or seasonal_order is not None:
        raise SimplydataError('order= and seasonal_order= are for test_method="arima".')
    if method == "exponential smoothing" and period is not None and n < 2 * period:
        raise SimplydataError(f"Exponential smoothing with a season needs at least two full cycles ({2 * period} "
                              f"readings); there are {n}.")
    if n < 3:
        raise SimplydataError(f"{step_name}() needs at least 3 readings; there are {n}.")


def box_lag(n, period):
    """forecast::checkresiduals: 2 cycles (or 10 without a season), at most a fifth of the readings."""
    return int(max(1, min(2 * period if period and period > 1 else 10, n // 5)))


def ets_model(trend, season, period):
    """The model= of R forecast::ets: Z (ets chooses) for the error, and for trend= and season= when "automatic"."""
    t = "Z" if trend == "automatic" else "A" if trend else "N"
    s = "N" if not period or period < 2 else {"automatic": "Z", "multiplied": "M"}.get(season, "A")
    return "Z" + t + s


def ets_words(form):
    """"ETS(M,Ad,M)" in words."""
    error, trend, season = form[form.index("(") + 1: form.rindex(")")].split(",")
    return (f"{ETS_PARTS['error'][error]}, {ETS_PARTS['trend'][trend]} and {ETS_PARTS['season'][season]}")


def r_forecast(values, period, method, steps, interval, trend=True, season="added", order=None,
               seasonal_order=None, test=None, xreg=None, new_xreg=None, xnames=()):
    """R's forecast (and its accuracy on test=): dict(mean, low, high, box, terms, estimates, errors, accuracy).
    trend= or season= "automatic" (exponential smoothing) runs R forecast::ets(model = "Z.."); xreg= the outside
    columns of ARIMA, new_xreg= their values in the steps forecast (forecast::Arima(xreg =), statsmodels batch 3)."""
    from ._r import r_call

    x = np.asarray(values, dtype=float)
    m = int(period) if period else 1
    auto = order == "automatic"
    r_method = R_NAME[method]
    if method == "exponential smoothing" and "automatic" in (trend, season):
        r_method = "ets"
    if auto:
        order, fitdf = None, 0  # auto.arima chooses; R counts the fitted terms of the order it chose
    else:
        fitdf = sum(order or (0, 0, 0)) - (order[1] if order else 0)
    if seasonal_order:
        fitdf += seasonal_order[0] + seasonal_order[2]
    nx = 0 if xreg is None else int(np.asarray(xreg).shape[1])
    out = r_call(_R_FORECAST, packages=("forecast",), what=f'The forecast by "{method}" (R forecast and stats)',
                 python_note=("statsmodels SARIMAX and ExponentialSmoothing are the Python alternatives; they give "
                              "slightly different numbers" if method in ("arima", "exponential smoothing") else None),
                 source="forecast", x=x, m=float(m), h=float(steps), level=float(interval), method=r_method,
                 ets_model=ets_model(trend, season, period), s_window=float(STL_SEASON_WINDOW), nx=float(nx),
                 xr=np.zeros(1) if nx == 0 else np.asarray(xreg, dtype=float).ravel(order="F"),
                 newx=np.zeros(1) if nx == 0 else np.asarray(new_xreg, dtype=float).ravel(order="F"),
                 xnames=list(xnames) if nx else ["none"],
                 with_trend=bool(trend), seasonal="multiplicative" if season == "multiplied" else "additive",
                 order=[float(v) for v in (order or (0, 0, 0))],
                 sorder=[float(v) for v in (seasonal_order or (0, 0, 0))],
                 box_lag=float(box_lag(int((~np.isnan(x)).sum()), period)), fitdf=float(fitdf), auto=auto,
                 full=bool(int((~np.isnan(x)).sum()) <= FULL_SEARCH_LIMIT),
                 test=None if test is None else np.asarray(test, dtype=float))
    got = {key: np.asarray(out[key], dtype=float) for key in ("mean", "low", "high", "box")}
    if auto:
        p, q, sp, sq, period_used, d, sd = (int(v) for v in np.asarray(out["arma"], dtype=float))
        got["order"] = (p, d, q)
        got["seasonal_order"] = (sp, sd, sq) if period_used > 1 else None
        got["full search"] = bool(int((~np.isnan(x)).sum()) <= FULL_SEARCH_LIMIT)
    for key in ("estimates", "errors", "accuracy"):
        if out.get(key) is not None:
            got[key] = np.asarray(out[key], dtype=float)
    if out.get("terms") is not None:
        got["terms"] = [str(t) for t in np.atleast_1d(out["terms"])]
    if out.get("form") is not None:
        got["form"] = str(np.atleast_1d(out["form"])[0])
    got["r method"] = r_method
    return got


def method_words(method, period, trend, season, order, seasonal_order):
    """(name, what it does, R call) for the sentences."""
    if method == "last value":
        return "the last value", "every future step is the last reading", "forecast::naive(x, h)"
    if method == "same season last time":
        return ("the same season last time", f"each future step is the reading one cycle ({period} readings) earlier",
                "forecast::snaive(x, h)")
    if method == "average":
        return "the average", "every future step is the average of all readings", "forecast::meanf(x, h)"
    if method == "straight on":
        return ("straight on", "the straight line from the first to the last reading, carried on",
                "forecast::rwf(x, h, drift = TRUE)")
    if method == "season removed first":
        return ("the season removed first", f"the season every {period} readings taken out by STL (s.window = "
                f"{STL_SEASON_WINDOW}), what is left forecast by exponential smoothing whose form R forecast::ets "
                "chooses, and the season of the last cycle put back",
                f"forecast::stlf(x, h, s.window = {STL_SEASON_WINDOW})")
    if method == "exponential smoothing" and "automatic" in (trend, season):
        model = ets_model(trend, season, period)
        return ("exponential smoothing with its form chosen by ets", "the form with the smallest AICc",
                f'forecast::ets(x, model = "{model}") and forecast::forecast(fit, h)')
    if method == "exponential smoothing":
        parts = ["a level"] + (["a trend"] if trend else []) + (
            [f"a season every {period} readings ({'multiplied' if season == 'multiplied' else 'added'})"] if period else [])
        options = ([] if trend else ["beta = FALSE"]) + ([] if period else ["gamma = FALSE"]) + (
            ['seasonal = "multiplicative"'] if season == "multiplied" else [])
        call = "HoltWinters(x" + "".join(", " + o for o in options) + ")"
        return ("exponential smoothing", "Holt-Winters, with " + ", ".join(parts[:-1]) +
                (" and " if len(parts) > 1 else "") + parts[-1],
                f"{call} and forecast::forecast(fit, h), which uses predict(fit, h, prediction.interval = TRUE)")
    if order == "automatic":
        return ("ARIMA with the order chosen by auto.arima", "the differences chosen by a test, the other orders "
                "by AICc",
                "forecast::auto.arima(x, stepwise = FALSE, approximation = FALSE) and forecast::forecast(fit, h)")
    p, d, q = order
    seasonal = f", seasonal = list(order = c({', '.join(map(str, seasonal_order))}), period = {period})"         if seasonal_order else ""
    return (f"ARIMA{arima_label(order, seasonal_order, period)}", arima_words(order, seasonal_order, period),
            f'arima(x, order = c({p}, {d}, {q}){seasonal}, method = "ML") and forecast::forecast(fit, h)')


def chosen_words(got, period, terms=()):
    """(name, words, R call, the sentence about the choice) for an order chosen by auto.arima."""
    order, seasonal = got["order"], got["seasonal_order"]
    label = arima_label(order, seasonal, period)
    constant = [t for t in terms if t in ("drift", "intercept")]
    extra = " with drift" if "drift" in constant else " with an average" if "intercept" in constant else ""
    search = ("stepwise = FALSE, approximation = FALSE" if got["full search"]
              else "its quicker stepwise search, as the series is long")
    call = (f"forecast::auto.arima(x{', stepwise = FALSE, approximation = FALSE' if got['full search'] else ''}) "
            "and forecast::forecast(fit, h)")
    sentence = (f"auto.arima chose ARIMA{label}{extra}: the differences by a test (KPSS; for the season, the "
                f"strength of the season), then the smallest AICc among the orders it tried ({search}). "
                "The order was chosen from the data, so the intervals are a little too narrow.")
    if not got["full search"]:
        sentence += (f" With more than {FULL_SEARCH_LIMIT} readings auto.arima does not try every order; give order= "
                     "yourself to check another.")
    return f"ARIMA{label}{extra}", arima_words(order, seasonal, period), call, sentence


def arima_label(order, seasonal_order, period):
    label = "(" + ",".join(map(str, order)) + ")"
    if seasonal_order:
        label += "(" + ",".join(map(str, seasonal_order)) + f")[{period}]"
    return label


def _count(n, one, many):
    return f"{n} {one if n == 1 else many}"


def arima_words(order, seasonal_order, period):
    """ARIMA(0,1,1)(0,1,1)[12] in words. A seasonal order of 2 past values uses the values 12 and 24 rows back."""
    def part(o, period=None):
        p, d, q = o
        bits = []
        if d:
            bits.append(_count(d, "difference", "differences") + (f" {period} rows back" if period else ""))
        for k, one, many in ((p, "past value", "past values"), (q, "past error", "past errors")):
            if k and period:
                backs = [str(period * j) for j in range(1, k + 1)]
                rows = backs[0] if k == 1 else ", ".join(backs[:-1]) + " and " + backs[-1]
                bits.append(f"{_count(k, one, many)}, {rows} rows back")
            elif k:
                bits.append(_count(k, one, many))
        return " and ".join(bits) if bits else "no differences, past values or past errors"
    text = part(order)
    if order[1] == 0 and not (seasonal_order and seasonal_order[1]):
        text += ", with an average"
    if seasonal_order:
        text += f"; for the season, {part(seasonal_order, period)}"
    return text


def r_change_points(values, change, penalty):
    """R changepoint: dict(scale, starts, ends (positions from 1), average, spread)."""
    from ._r import r_call

    try:
        out = r_call(_R_CHANGES, packages=("changepoint",), what="The search for change points (R changepoint)",
                     source="changepoint", x=np.asarray(values, dtype=float), change=change,
                     penalty=PENALTIES[penalty])
    except SimplydataError as error:
        if "no_noise" in str(error):
            raise SimplydataError("find_change_points_in() needs readings that vary from one to the next; here the "
                                  "differences are mostly 0.") from None
        raise
    return {"scale": float(np.asarray(out["scale"]).ravel()[0]),
            "starts": np.asarray(out["starts"], dtype=float).astype(int),
            "ends": np.asarray(out["ends"], dtype=float).astype(int),
            "average": np.asarray(out["average"], dtype=float), "spread": np.asarray(out["spread"], dtype=float)}


# find_change_points_in(based_on="ranks") (book gaps, batch E1, AA15): Pettitt's test, R trend::pettitt.test(); K is the
# last reading before the change (trend gives every K where |U| is largest); the pieces' averages and standard
# deviations from R mean() and sd(); tied: how many readings share their value with another (for a note)
_R_PETTITT = """
found <- trend::pettitt.test(x)
k <- as.integer(unname(found$estimate)); n <- length(x); first <- k[1]
list(u = unname(found$statistic), p = found$p.value, k = k,
     average = c(mean(x[1:first]), mean(x[(first + 1):n])), spread = c(stats::sd(x[1:first]), stats::sd(x[(first + 1):n])),
     tied = sum(duplicated(x) | duplicated(x, fromLast = TRUE)))
"""


def r_pettitt(values):
    """R trend::pettitt.test: dict(statistic (U*), p, k (positions from 1, one or more), average, spread, tied)."""
    from ._r import r_call

    out = r_call(_R_PETTITT, packages=("trend",), what="Pettitt's test for one change (R trend)",
                 source="trend::pettitt.test", x=np.asarray(values, dtype=float))
    return {"statistic": float(np.asarray(out["u"]).ravel()[0]), "p": float(np.asarray(out["p"]).ravel()[0]),
            "k": [int(v) for v in np.atleast_1d(np.asarray(out["k"], dtype=float))],
            "average": np.asarray(out["average"], dtype=float), "spread": np.asarray(out["spread"], dtype=float),
            "tied": int(np.asarray(out["tied"]).ravel()[0])}


def read_change(change, step_name):
    chosen = CHANGE_ALIASES.get(change.strip().lower(), change.strip().lower()) if isinstance(change, str) else change
    if chosen not in CHANGES:
        raise choice_error(step_name, "change", change, list(CHANGES))
    return chosen


def read_penalty(penalty, step_name):
    chosen = penalty.strip().lower() if isinstance(penalty, str) else penalty
    chosen = PENALTY_ALIASES.get(chosen, chosen)
    if chosen not in PENALTIES:
        raise choice_error(step_name, "penalty", penalty, list(PENALTIES))
    return chosen


def is_nan(x) -> bool:
    return isinstance(x, float) and math.isnan(x)
