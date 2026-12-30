"""Table words for time series: table.find_autocorrelation_of(...), table.check_steady_over_time(...),
table.add_trend_and_season(...), table.find_trend_of(...) and find_correlation_between(..., rows_back=).

find_autocorrelation_of: statsmodels acf / pacf / acovf and acorr_ljungbox with R's options (see
simplydata._time_series).

check_steady_over_time runs R's own tests through rpy2 (simplydata[r]), and both tests always ask the same
question:
* around="straight line" (steady around a straight line, possibly sloping): the augmented Dickey-Fuller
  test as R tseries::adf.test(x) (a constant and a straight-line trend in the test regression,
  trunc((n - 1)^(1/3)) rows back) and the KPSS test as R tseries::kpss.test(x, null = "Trend").
* around="level" (steady around one level, the default): tseries::adf.test always allows a trend, so a
  series that rises steadily would pass it as "steady"; the ADF test with a constant only runs instead, as
  R urca::ur.df(x, type = "drift", lags = trunc((n - 1)^(1/3))), with MacKinnon's (1996) p-value from
  urca::punitroot(); and the KPSS test as tseries::kpss.test(x, null = "Level").
tseries reads its p-values from the published tables (outside the tables it gives the edge value, 0.01 or
0.1, and says the true p-value is smaller or greater; simplydata prints "below 0.01" or "above 0.1").
"""

from __future__ import annotations

from .._typing import _Same

import math

import narwhals as nw
import numpy as np

from .._errors import SimplydataError, choice_error, friendly
from .._errors import SimplydataValueError
from .._memory_guard import need_memory
from .._time_axis import need_filled, need_regular, series_of
from .stat_tests import _no_infinite, _p_sentence, _p_shown
from .. import _time_series

EXAMPLE = 'table.check_steady_over_time("signal", sorted_by="time")'
AROUND = {"level": "Level", "straight line": "Trend"}
QUESTION = {"level": "one level", "straight line": "a straight line"}
GROUPS_NOTED = 5  # find_trend_of: notes on correlated readings for at most this many groups
TESTS = ("both", "adf", "kpss", "one break", "range", "leybourne")
TEST_ALIASES = {"augmented dickey-fuller": "adf", "dickey-fuller": "adf", "adf.test": "adf", "kpss.test": "kpss",
                # statsmodels batch 3 (approved by Manish 2026-12-03, 3.5): the field names are accepted, not taught
                "with one break": "one break", "zivot-andrews": "one break", "zivot andrews": "one break",
                "zivot_andrews": "one break", "range unit root": "range", "range_unit_root_test": "range",
                "rur": "range"}
STATSMODELS_TESTS = ("one break", "range", "leybourne")  # statsmodels batch 3: run in statsmodels, no R

_R_CODE = """
caught <- character(0)
catch <- function(expr) withCallingHandlers(expr, warning = function(c) {
  caught <<- c(caught, conditionMessage(c)); invokeRestart("muffleWarning") })
flag <- function(w) if (any(grepl("smaller", w))) "below" else if (any(grepl("greater", w))) "above" else "exact"
if (!RUN_ADF) {
  adf <- list(adf_stat = NA_real_, adf_lag = NA_real_, adf_p = NA_real_, adf_flag = "exact", adf_small = FALSE)
} else if (NULL_KIND == "Trend") {
  a <- catch(tseries::adf.test(x)); wa <- caught
  adf <- list(adf_stat = unname(a$statistic), adf_lag = unname(a$parameter), adf_p = a$p.value, adf_flag = flag(wa),
              adf_small = FALSE)
} else {
  lags <- trunc((length(x) - 1)^(1/3))
  u <- catch(urca::ur.df(x, type = "drift", lags = lags, selectlags = "Fixed")); wa <- caught
  stat <- unname(u@teststat[1])
  # punitroot prints (not warns) "Specified sample size may be too small" below 20 rows: caught as text
  said <- utils::capture.output(p <- urca::punitroot(stat, N = length(u@res), trend = "c", statistic = "t"))
  adf <- list(adf_stat = stat, adf_lag = lags, adf_p = p, adf_flag = "exact",
              adf_small = any(grepl("too small", said)))
}
caught <- character(0)
k <- catch(tseries::kpss.test(x, null = NULL_KIND)); wk <- caught
c(adf, list(kpss_stat = unname(k$statistic), kpss_lag = unname(k$parameter), kpss_p = k$p.value,
            kpss_flag = flag(wk)))
"""
ADF_SAYS = {"level": "with a constant only (steady around one level), as R urca::ur.df(x, type = \"drift\", lags = "
                     "trunc((n - 1)^(1/3))), with MacKinnon's p-value (urca::punitroot(), N = the rows of the test "
                     "regression)",
            "straight line": "with a constant and a straight-line trend (steady around a straight line), as R "
                             "tseries::adf.test(x)"}


def _list(names) -> str:
    shown = [f"{n}=" for n in names]
    return shown[0] if len(shown) == 1 else ", ".join(shown[:-1]) + " and " + shown[-1]


def _p_bounded(p, flag) -> str:
    """The p-value of a table-based test: "p below 0.01" when it lies past the end of the table."""
    plain = np.format_float_positional(p, trim="-")  # 0.00001, not 1e-05 (chapter 18 of the statistics book)
    if flag == "below":
        return f"p below {plain}"
    if flag == "above":
        return f"p above {plain}"
    return _p_shown(p)


ZA_REGRESSION = {"level": "c", "straight line": "ct"}
STATSMODELS_SAYS = {
    "one break": 'Zivot-Andrews test, statsmodels zivot_andrews(x, regression="{regression}") with its defaults (rows back '
                 "chosen by AIC, the break searched over the middle 70 % of the readings): an augmented Dickey-Fuller "
                 'test that allows one jump (regression="c": in the level; "ct": in the level and the slope) at the place '
                 "that speaks most for steadiness; p-value read from statsmodels' own simulated table (100,000 runs)",
    "range": "range unit-root test, statsmodels range_unit_root_test(x): it counts how often a reading is a new "
             "highest or lowest so far (Aparicio, Escribano and Sipols 2006), with no rows back; a column that wanders "
             "keeps setting new records. The p-value is read from their table, which only holds 0.01, 0.025, 0.05, "
             "0.10, 0.90 and 0.95",
    "leybourne": 'Leybourne-McCabe test, statsmodels leybourne(x, regression="{regression}") with its defaults (least '
                 "squares; the rows back of its ARIMA: as many as the partial autocorrelations outside the 95 % band "
                 "before the first one inside it, at most 10): a KPSS-type test that starts from \"steady\" and "
                 "allows the readings to depend on earlier ones; p-value read from statsmodels' own simulated table",
}
STATSMODELS_TEST_NAMES = {"one break": "Zivot-Andrews (one break)", "range": "range unit-root",
                          "leybourne": "Leybourne-McCabe"}


def _edge(p, percents):
    """'below' or 'above' when a p-value read from a table by np.interp sits at the end of that table (the true
    p-value lies past it), else 'exact'."""
    low, high = float(np.min(percents)) / 100.0, float(np.max(percents)) / 100.0
    return "below" if p <= low else "above" if p >= high else "exact"


def _statsmodels_steady(one, column, test, around, sorted_by, frame):
    """check_steady_over_time(test_method="one break" | "range" | "leybourne"): statsmodels zivot_andrews,
    range_unit_root_test and leybourne with their defaults (statsmodels batch 3, 3.5). One result row, in the columns
    of the ADF and KPSS rows."""
    import warnings

    x = np.asarray(one.values, dtype=float)
    regression = ZA_REGRESSION[around]
    where = ""
    if test == "one break":
        from statsmodels.tsa.stattools import zivot_andrews
        from statsmodels.tsa.stattools._stattools import ZivotAndrewsUnitRoot

        statistic, p, _, lags, place = zivot_andrews(x, regression=regression)
        flag = _edge(p, ZivotAndrewsUnitRoot()._za_critical_values[regression][:, 0])
        steady, starts = p < 0.05, "it wanders (unit root)"
        if sorted_by is not None:
            raw = frame[sorted_by].to_numpy()
            where = f" The break is placed at {sorted_by} {_shown_value(raw[one.rows[int(place)]])}."
        else:
            where = f" The break is placed at reading {int(place)} (counting from 0)."
    elif test == "range":
        from statsmodels.tsa.stattools import range_unit_root_test

        with warnings.catch_warnings():  # its table-edge warning is turned into "p-value is" below
            warnings.simplefilter("ignore")
            statistic, p, _ = range_unit_root_test(x, result_object=False)
        # the table holds the lower-tail chances 0.01 ... 0.95: at 0.01 the statistic lies below the 1 % value (p
        # smaller), at 0.95 above the 95 % value (p larger); statsmodels' own warning text names the two ends the other
        # way round
        flag = "below" if p <= 0.01 else "above" if p >= 0.95 else "exact"
        lags, steady, starts = math.nan, p < 0.05, "it wanders (unit root)"
    else:
        from statsmodels.tsa import _leybourne
        from statsmodels.tsa.stattools import leybourne

        statistic, p, lags, _ = leybourne(x, regression=regression)
        flag = _edge(p, getattr(_leybourne, regression)[:, 0])
        steady, starts = p >= 0.05, f"steady around {QUESTION[around]}"
    what = f'"{column}"' + (f" for {one.label}" if one.label else "")
    name = STATSMODELS_TEST_NAMES[test].replace(" (one break)", "")
    if test == "leybourne":
        reading = "wanders" if not steady else "could well be steady"
        # a large p-value is "the data cannot tell", never "is steady" (review of PR #167)
        said = f"{what} wanders" if not steady else f"There is no clear sign that {what} is not steady"
        print(f"{said} ({name}, {_p_bounded(p, flag)}).")
    else:
        reading = "steady" if steady else "could easily wander"
        said = "looks steady" if steady else f"may wander: the {name} test cannot show it is steady"
        print(f"{what} {said} ({name}, {_p_bounded(p, flag)}).{where if test == 'one break' else ''}")
    return {"test": STATSMODELS_TEST_NAMES[test], "starting assumption": starts, "question": f"steady around {QUESTION[around]}?",
            "statistic": float(statistic), "rows back": float(lags), "p-value": float(p), "p-value is": flag,
            "reading": reading}


def _shown_value(value):
    import pandas as pd

    if isinstance(value, (np.datetime64, pd.Timestamp)):
        stamp = pd.Timestamp(value)
        return stamp.strftime("%Y-%m-%d") if stamp == stamp.normalize() else str(stamp)
    return str(value.item() if hasattr(value, "item") else value)


class TimeSeriesWords:
    @friendly(renamed={"for_each": "for_each_group_in"})
    def find_autocorrelation_of(self, column=None, sorted_by=None, rows_back=None, show="correlation",
                                band="white noise", for_each_group_in=None, x=None, y=None, on_globe=False,
                                nearest=None, permutations=999, with_seed=1):
        """How much a column is like itself some rows back, or at nearby places (autocorrelation).

        table = sdata.get_example("sensor")
        table.find_autocorrelation_of("signal", sorted_by="time", rows_back=40)
        The correlation of the column with itself 1, 2, ... rows_back= rows back (default as R:
        10 x log10 of the number of readings). A pattern that repeats every 12 rows shows as a high
        correlation 12 rows back. show="correlation" (R acf), "partial" (R pacf: each rows back with
        the shorter ones held fixed) or "covariance". band="white noise" (+/- 1.96 / sqrt(n), the
        dashed lines of R plot.acf) or "bartlett" (wider further back, R ci.type = "ma"). The
        Ljung-Box test asks whether all these correlations together could be chance. The readings
        must be evenly spaced (sorted_by=) and filled in. Numbers come from statsmodels with R's
        options. Gives back one row per rows back.

        Nearby places (spatial autocorrelation, Moran's I):
        table = sdata.get_example("stations")
        table.find_autocorrelation_of("zinc", x="east", y="north")
        Are the values of nearby places more alike than those of distant ones? x= and y= say
        where each row is. Moran's I is near 0 when the values are scattered at random, above 0
        when nearby places are alike. Every pair of places counts, nearer pairs more (weights
        1 / distance, each row's weights summing to 1); nearest=8 uses each place's 8 nearest
        places instead. The weights change the answer, so they are printed. on_globe=True for
        longitude (x=) and latitude (y=): distances along the earth. The p-value comes from
        permutations=999 shuffles of the values over the places (with_seed=1). Numbers from R
        spdep (moran.mc). Needs R (spdep). Gives back one row.
        """
        step_name = "find_autocorrelation_of"
        if x is not None or y is not None or on_globe is not False or nearest is not None:
            given = [n for n, v, d in (("sorted_by", sorted_by, None), ("rows_back", rows_back, None),
                                       ("show", show, "correlation"), ("band", band, "white noise"),
                                       ("for_each_group_in", for_each_group_in, None)) if v != d]
            if given:
                raise SimplydataError(
                    f"{step_name}() looks either some rows back (sorted_by=, rows_back=) or at nearby places (x=, y=), "
                    f"not both; {_list(given)} belong{'s' if len(given) == 1 else ''} to the first. The two calls:\n"
                    '  table.find_autocorrelation_of("signal", sorted_by="time", rows_back=40)\n'
                    '  table.find_autocorrelation_of("zinc", x="east", y="north")')
            return self._spatial_autocorrelation(column, x, y, on_globe, nearest, permutations, with_seed)
        if permutations != 999 or with_seed != 1:
            raise SimplydataError(f"{step_name}() takes permutations= and with_seed= for nearby places (x=, y=); some "
                                  "rows back, the noise band needs no shuffles.")
        example = 'table.find_autocorrelation_of("signal", sorted_by="time")'
        self._need_name(step_name, "the column", column, example)
        series = series_of(self, column, sorted_by, for_each_group_in, step_name, example)
        groups = self._group_columns(step_name, for_each_group_in, [column]) if for_each_group_in is not None else []
        rows, method = [], None
        for one in series:
            need_filled(one, column, step_name, sorted_by)
            if sorted_by is not None:
                need_regular(one, step_name, sorted_by)
            got = _time_series.autocorrelation(one.values, rows_back, show, band, step_name)
            what = f'"{column}"' + (f" for {one.label}" if one.label else "")
            print(_time_series.sentence(got, what, show, band))
            method = _time_series.method_sentence(show, band, got["k"])
            for j in range(got["k"]):
                row = {", ".join(groups): one.label} if groups else {}
                row.update({"rows back": int(got["rows_back"][j]), got["column"]: float(got["values"][j]),
                            "band low": float(got["low"][j]), "band high": float(got["high"][j]),
                            "outside band": "yes" if got["outside"][j] else "no",
                            "Ljung-Box statistic": got["ljung_box"][0], "Ljung-Box p-value": got["ljung_box"][1]})
                rows.append(row)
        print(method)
        data = {key: [r[key] for r in rows] for key in rows[0]}
        return self._new_table(nw.from_dict(data, backend=self._frame.implementation))

    @friendly(renamed={"method": "test_method", "for_each": "for_each_group_in"})
    def check_steady_over_time(self: _Same, column=None, sorted_by=None, around="level", test_method="both", for_each_group_in=None) -> _Same:
        """Does a column stay steady over time, or does it wander? (ADF and KPSS tests, as R tseries)

        table = sdata.get_example("sensor")
        table.check_steady_over_time("signal", sorted_by="time")
        "Steady" (stationary) means the column keeps the same average and spread over time: it goes
        up and down around one level (around="level") or around one straight line (around="straight
        line"). Two tests that start from opposite assumptions run together (test_method="both"; "adf" or
        "kpss" for one), and both ask the question around= names: the augmented Dickey-Fuller test
        starts from "it wanders", so a small p-value says steady; the KPSS test starts from "steady",
        so a small p-value says it wanders. Both are R's own (around="level": urca::ur.df(type =
        "drift") and tseries::kpss.test(null = "Level"); around="straight line": tseries::adf.test and
        kpss.test(null = "Trend")), run through rpy2: needs simplydata[r] and R.
        The readings must be evenly spaced (sorted_by=) and filled in. Gives back one row per test.
        A list of columns, table.check_steady_over_time(["price_a", "price_b"], sorted_by="day"), asks whether
        columns that each wander, wander together (cointegration): the Engle-Granger test of statsmodels
        coint(first column, the others, trend="c"; around="straight line" gives trend="ct"), which starts from
        "they wander apart", so a small p-value says they wander together (MacKinnon's p-value). It needs no R.
        for_each_group_in= tests each group on its own rows, one row per group.
        Three more tests run in statsmodels, with no R: test_method="one break" (Zivot-Andrews, statsmodels
        zivot_andrews: an ADF test that allows one jump, in the level, or with around="straight line" in the level
        and the slope; the printout says where the jump is), "range" (the range unit-root test, statsmodels
        range_unit_root_test: a column that wanders keeps setting new highs and lows; around="level" only) and
        "leybourne" (Leybourne-McCabe, statsmodels leybourne: a KPSS-type test that starts from "steady" and allows
        the readings to depend on earlier ones). Each gives one row, in the same columns.
        """
        step_name = "check_steady_over_time"
        if isinstance(column, (list, tuple)):  # statsmodels batch 1 (approved by Manish 2026-12-03, 1.14)
            if test_method != "both":
                raise SimplydataError("A list of columns runs the Engle-Granger test of whether they wander together "
                                      "(statsmodels coint), one test for the whole table or for each group of "
                                      "for_each_group_in=; leave out test_method=.\nFor example, "
                                      'table.check_steady_over_time(["price_a", "price_b"], sorted_by="day")')
            return self._wander_together(step_name, list(column), sorted_by, around, for_each_group_in)
        self._need_name(step_name, "the column", column, EXAMPLE)
        if around not in AROUND:
            raise choice_error(step_name, "around", around, list(AROUND))
        test = TEST_ALIASES.get(test_method.strip().lower(), test_method.strip().lower()) if isinstance(test_method, str) else test_method
        if test not in TESTS:
            raise choice_error(step_name, "test_method", test_method, list(TESTS))
        if test == "range" and around != "level":
            raise SimplydataError('test_method="range" (the range unit-root test, statsmodels range_unit_root_test) has '
                                  "no straight-line form: it counts the new highs and lows. Leave out around=, or use "
                                  'test_method="one break" or "leybourne" with around="straight line".')
        series = series_of(self, column, sorted_by, for_each_group_in, step_name, EXAMPLE)
        groups = self._group_columns(step_name, for_each_group_in, [column]) if for_each_group_in is not None else []
        from .._r import r_call

        rows = []
        for one in series:
            need_filled(one, column, step_name, sorted_by)
            if sorted_by is not None:
                need_regular(one, step_name, sorted_by)
            if len(one.values) < 10:
                raise SimplydataError(f"{step_name}() needs at least 10 readings; there are {len(one.values)}.")
            if np.ptp(np.asarray(one.values, dtype=float)) == 0:  # R's tests stop with a raw message here
                where = f" for {one.label}" if one.label else ""
                raise SimplydataError(f'{step_name}() needs readings that change: every value of "{column}"{where} is '
                                      "the same, so there is no wandering to test (the column is as steady as it "
                                      "can be).")
            if test in STATSMODELS_TESTS:  # statsmodels batch 3 (approved by Manish 2026-12-03, 3.5)
                row = _statsmodels_steady(one, column, test, around, sorted_by, self._frame)
                rows.append({**({", ".join(groups): one.label} if groups else {}), **row})
                continue
            run_adf = test in ("both", "adf")
            out = r_call(_R_CODE.replace("NULL_KIND", f'"{AROUND[around]}"').replace("RUN_ADF",
                                                                                     "TRUE" if run_adf else "FALSE"),
                         packages=("tseries", "urca") if around == "level" and run_adf else ("tseries",),
                         what="The steady check (R urca::ur.df() or tseries::adf.test(), and tseries::kpss.test())",
                         python_note="statsmodels adfuller and kpss are similar, but their p-values come from other "
                                     "tables, so they differ", source="tseries", x=one.values)
            got = {k: (v.tolist()[0] if hasattr(v, "tolist") else v) for k, v in out.items()}
            adf_steady = got["adf_p"] < 0.05
            kpss_wanders = got["kpss_p"] < 0.05
            what = f'"{column}"' + (f" for {one.label}" if one.label else "")
            shape = "a steady level" if around == "level" else "a steady straight line"
            adf_text = f"ADF {_p_bounded(got['adf_p'], got['adf_flag'])}"
            kpss_text = f"KPSS {_p_bounded(got['kpss_p'], got['kpss_flag'])}"
            if test == "both":
                if adf_steady and not kpss_wanders:
                    reading = "steady"
                    print(f"{what} looks steady: it stays around {shape} (both tests agree: {adf_text}, {kpss_text}).")
                elif not adf_steady and kpss_wanders:
                    reading = "wanders"
                    print(f"{what} wanders: it does not stay around {shape} (both tests agree: {adf_text}, "
                          f"{kpss_text}). The changes from one reading to the next are often steady: "
                          "table.add_change_column(...), then check again"
                          + (', or, if it rises or falls steadily, check around="straight line".' if around == "level"
                             else "."))
                else:
                    reading = "the tests disagree"
                    print(f"The two tests disagree about {what} ({adf_text}, {kpss_text}), a common sign of a "
                          "series close to the edge; look at chart.draw_lines(...) before deciding.")
            elif test == "adf":
                reading = "steady" if adf_steady else "could easily wander"
                print(f"{what} {'looks steady' if adf_steady else 'may wander: the ADF test cannot show it is steady'}"
                      f" ({adf_text}).")
            else:
                reading = "wanders" if kpss_wanders else "could well be steady"
                print(f"{what} wanders ({kpss_text})." if kpss_wanders else
                      f"There is no clear sign that {what} is not steady ({kpss_text}).")
            if got.get("adf_small"):
                rows_used = len(one.values) - int(got["adf_lag"]) - 1
                print(f"Note: the ADF test of {what} has only {rows_used} rows in its test regression, and "
                      "urca::punitroot() warns that MacKinnon's p-values may be off below 20: read the ADF p-value "
                      "as a rough guide.")
            for kind in (("adf", "kpss") if test == "both" else (test,)):
                row = {}
                if groups:
                    row[", ".join(groups)] = one.label
                row.update({
                    "test": "augmented Dickey-Fuller" if kind == "adf" else "KPSS",
                    "starting assumption": ("it wanders (unit root)" if kind == "adf" else
                                            f"steady around {QUESTION[around]}"),
                    "question": f"steady around {QUESTION[around]}?",
                    "statistic": float(got[f"{kind}_stat"]), "rows back": float(got[f"{kind}_lag"]),
                    "p-value": float(got[f"{kind}_p"]), "p-value is": got[f"{kind}_flag"], "reading": reading})
                rows.append(row)
        if test in STATSMODELS_TESTS:
            print(f"Question: does it stay steady around {QUESTION[around]}?")
            print("Method: " + STATSMODELS_SAYS[test].format(regression=ZA_REGRESSION[around]) + " (run in statsmodels).")
            data = {key: [r[key] for r in rows] for key in rows[0]}
            return self._new_table(nw.from_dict(data, backend=self._frame.implementation))
        null = f'"{AROUND[around]}"'
        print(f"Question: does it stay steady around {QUESTION[around]}?" + (" Both tests ask it." if test == "both"
                                                                              else ""))
        parts = []
        if test in ("both", "adf"):
            parts.append("augmented Dickey-Fuller test " + ADF_SAYS[around])
        if test in ("both", "kpss"):
            parts.append(f"KPSS test, as R tseries::kpss.test(x, null = {null})")
        if test == "adf":
            tables = "" if around == "level" else "the p-value"
        elif test == "kpss" or around == "level":
            tables = "the KPSS p-value"
        else:
            tables = "p-values"
        print("Method: " + "; ".join(parts) + (f"; {tables} from the published tables, as tseries" if tables else "")
              + " (run in R).")
        data = {key: [r[key] for r in rows] for key in rows[0]}
        return self._new_table(nw.from_dict(data, backend=self._frame.implementation))

    def _wander_together(self, step_name, columns, sorted_by, around, for_each_group_in=None):
        """check_steady_over_time([a, b, ...]): the Engle-Granger cointegration test, statsmodels coint with its
        defaults (autolag="aic"), the first column on the others; trend="c" around a level, "ct" around a straight
        line (statsmodels batch 1, 1.14). for_each_group_in= runs it on each group's rows, as the one-column form
        does, one row per group with the group column first (coordinator's decision 2026-12-03)."""
        example = 'table.check_steady_over_time(["price_a", "price_b"], sorted_by="day")'
        if len(columns) < 2 or not all(isinstance(c, str) for c in columns) or len(set(columns)) < len(columns):
            raise SimplydataError("A list in the first place asks whether two or more different columns wander "
                                  f"together.\nFor example, {example}")
        if around not in AROUND:
            raise choice_error(step_name, "around", around, list(AROUND))
        groups = (self._group_columns(step_name, for_each_group_in, list(columns)) if for_each_group_in is not None
                  else [])
        each = [series_of(self, c, sorted_by, for_each_group_in, step_name, example) for c in columns]
        trend = {"level": "c", "straight line": "ct"}[around]
        named = ", ".join(f'"{c}"' for c in columns[:-1]) + f' and "{columns[-1]}"'
        line = "one level" if around == "level" else "a straight line"
        rows = []
        for parts in zip(*each):
            values = []
            for c, one in zip(columns, parts):
                need_filled(one, c, step_name, sorted_by)
                if sorted_by is not None:
                    need_regular(one, step_name, sorted_by)
                values.append(np.asarray(one.values, dtype=float))
            label = parts[0].label
            where = f" for {label}" if label else ""
            if len(values[0]) < 10:
                raise SimplydataError(f"{step_name}() needs at least 10 readings{where}; there are {len(values[0])}.")
            statistic, p = self._engle_granger(values, trend)
            together = p < 0.05
            if together:
                print(f"{named}{where} wander together: each may wander, but the gap between them (around {line}) "
                      f"stays steady (Engle-Granger, {_p_shown(p)}).")
            else:
                print(f"{named}{where} may wander apart: the test cannot show that they wander together "
                      f"(Engle-Granger, {_p_shown(p)}).")
            row = {", ".join(groups): label} if groups else {}
            row.update({"test": "Engle-Granger", "starting assumption": "they wander apart (no cointegration)",
                        "question": f"wander together around {QUESTION[around]}?", "statistic": statistic,
                        "rows back": math.nan, "p-value": p, "p-value is": "exact",
                        "reading": "wander together" if together else "may wander apart"})
            rows.append(row)
        print(f'Method: Engle-Granger test, statsmodels coint("{columns[0]}", the others, trend="{trend}"): the first '
              "column is fitted on the others, and the augmented Dickey-Fuller test (rows back chosen by AIC, not "
              "reported by coint) asks whether what is left wanders; the p-value is MacKinnon's (1994), as coint "
              "reads it (its critical values are MacKinnon's 2010). It starts "
              "from \"they wander apart\", so a small p-value says they wander together. Each column should wander "
              "on its own (check each one first)." + (f" Each {', '.join(groups)} is tested on its own rows."
                                                      if groups else ""))
        return self._new_table(nw.from_dict({k: [r[k] for r in rows] for k in rows[0]},
                                            backend=self._frame.implementation))

    @staticmethod
    def _engle_granger(values, trend):
        """statsmodels coint(first, the others, trend=): (statistic, p-value)."""
        import warnings

        from statsmodels.tools.sm_exceptions import CollinearityWarning
        from statsmodels.tsa.stattools import coint

        with warnings.catch_warnings():
            warnings.simplefilter("error", category=CollinearityWarning)
            try:
                found = coint(values[0], np.column_stack(values[1:]), trend=trend)
            except CollinearityWarning as said:  # statsmodels warns when a column is a straight-line copy of the others
                raise SimplydataError(f"statsmodels coint stopped: {said}. One column is (almost) an exact straight-"
                                      "line copy of the others, so there is nothing to test.") from None
        return float(found[0]), float(found[1])

    # ------------------------------------------------------------------ trend and season
    @friendly(renamed={"method": "test_method", "for_each": "for_each_group_in"})
    def add_trend_and_season(self: _Same, column=None, sorted_by=None, repeats_every=None, test_method="loess", season="added",
                             season_window=7, robust=False, for_each_group_in=None, names=None) -> _Same:
        """Split a column into a trend, a season that repeats, and the rest, as three new columns.

        table = sdata.get_example("visitors")
        table.add_trend_and_season("visitors", sorted_by="month", repeats_every="year", for_each_group_in="museum")
        Adds visitors_trend, visitors_season and visitors_rest (names=
        gives three other names); trend + season + rest = the column (season "added"). repeats_every= is
        the number of readings in one cycle (12, or "year" for monthly readings). test_method="loess" (the
        default, R stl(): statsmodels STL with R's settings; season_window= odd number of cycles, at least
        7, or "fixed" for the same season every cycle, which runs R stl(s.window = "periodic") itself and
        needs simplydata[r]; robust=True keeps outliers from pulling the trend), "moving averages" (R
        decompose(): statsmodels seasonal_decompose; season="multiplied" for a season that grows with the
        level) or "straight line" (R lm(): one statsmodels least-squares fit of a straight line over time and,
        with repeats_every=, an effect for each place in the cycle, the effects adding up to 0). One undo step.
        """
        from .. import _trend_season as ts

        step_name = "add_trend_and_season"
        example = 'table.add_trend_and_season("visitors", sorted_by="month", repeats_every="year")'
        self._need_name(step_name, "the column", column, example)
        chosen = ts.TREND_ALIASES.get(test_method.strip().lower(), test_method.strip().lower()) if isinstance(test_method, str) else test_method
        if chosen not in ts.TREND_METHODS:
            raise choice_error(step_name, "test_method", test_method, list(ts.TREND_METHODS))
        kind = ts.SEASON_ALIASES.get(season, season) if isinstance(season, str) else season
        if kind not in ts.SEASONS:
            raise choice_error(step_name, "season", season, list(ts.SEASONS))
        if names is None:
            names = [f"{column}_trend", f"{column}_season", f"{column}_rest"]
        elif not (isinstance(names, (list, tuple)) and len(names) == 3 and all(isinstance(n, str) for n in names)):
            raise SimplydataError(f"{step_name}() needs names= as a list of three new column names: trend, season, rest.")
        taken = [n for n in names if n in self._columns]  # run again: replaced, as pandas df[name] = ... (chain sweep)
        if column in names:
            raise SimplydataValueError(f'"{column}" is already a column, the one split into a trend and a season; give other '
                                       "names with names=[...].")
        series = series_of(self, column, sorted_by, for_each_group_in, step_name, example)
        if not series:
            raise SimplydataError(self._crash_stop(step_name, None))
        n_rows = len(self._frame)
        filled = {name: np.full(n_rows, np.nan) for name in names}
        how = call = None
        for one in series:
            need_filled(one, column, step_name, sorted_by)
            if sorted_by is not None:
                need_regular(one, step_name, sorted_by)
            period = ts.read_repeats_every(repeats_every, one, step_name, needed=chosen != "straight line")
            got = ts.trend_and_season(one.values, period, chosen, kind, season_window, bool(robust), step_name)
            for name, part in zip(names, (got["trend"], got["season"], got["rest"])):
                filled[name][one.rows] = part
            how, call = got["how"], got["call"]
            what = f'"{column}"' + (f" for {one.label}" if one.label else "")
            trend = got["trend"][~np.isnan(got["trend"])]
            cycle = f"a season that repeats every {period} readings, " if period else ""
            season_words = ""
            if period:
                low, high = float(np.nanmin(got["season"])), float(np.nanmax(got["season"]))
                if kind == "multiplied":
                    season_words = f" The season multiplies {column} by {_num(low)} to {_num(high)};"
                else:
                    season_words = f" The season moves {column} from {_num(low)} to +{_num(high)};"
            print(f"Split {what} into a trend, {cycle}and the rest.{season_words} the trend goes from "
                  f"{_num(trend[0])} to {_num(trend[-1])}; the rest has a standard deviation of "
                  f"{_num(float(np.nanstd(got['rest'], ddof=1)))}.")
        again = (f" (replaced the column{'s' * (len(taken) > 1)} {', '.join(chr(34) + n + chr(34) for n in taken)})"
                 if taken else "")
        print(f"Method: {how}, as R {call}. Added {', '.join(names)}{again}.")
        base = nw.maybe_reset_index(self._frame)
        new = [nw.new_series(name, [None if np.isnan(v) else float(v) for v in filled[name]], nw.Float64,
                             backend=base.implementation) for name in names]
        return self._change(f'add trend and season of "{column}"', base.with_columns(*new))

    # ------------------------------------------------------------------ find_trend_of
    @friendly(renamed={"for_each": "for_each_group_in"})
    def find_trend_of(self: _Same, column=None, sorted_by=None, repeats_every=None, for_each_group_in=None) -> _Same:
        """Does a column keep rising or falling over time, and by how much? (Mann-Kendall test, Sen's slope)

        table = sdata.get_example("visitors")
        table.find_trend_of("visitors", sorted_by="month", repeats_every="year", for_each_group_in="museum")
        Sen's slope is the middle (median) of the slopes between every pair of readings, so a few odd
        readings do not move it, with its 95 % interval (SciPy theilslopes, as R trend::sens.slope): the
        change per reading in table order, per month (quarter, year) for dates one calendar step apart,
        and per day (or second, or unit of sorted_by) otherwise, worked out on the times themselves so
        weekly readings and gaps count right; also per year. The Mann-Kendall test asks
        whether a rise or fall that keeps going one way could be chance; it runs in R itself
        (trend::mk.test, needs simplydata[r]). With repeats_every= (12, or "year") the seasonal test and
        seasonal slope compare each month only with the same month in other years (R trend::smk.test,
        trend::sea.sens.slope, both in R; the slope is per cycle, per year for 12 months; the readings
        must be evenly spaced). Without R the slope (not the seasonal one) is still given and
        a note says how to add the test. The p-value and the interval assume independent readings:
        the readings left after Sen's line are checked for lag-1 autocorrelation (statsmodels acf
        and the Ljung-Box test at lag 1), and a note says when they are positively correlated,
        since the Mann-Kendall p-value is then too small (simplydata has no modified Mann-Kendall
        test). Lag 1 is the reading before, whatever the gap in time.
        """
        from scipy import stats

        from .. import _trend_season as ts

        step_name = "find_trend_of"
        example = 'table.find_trend_of("visitors", sorted_by="month")'
        self._need_name(step_name, "the column", column, example)
        series = series_of(self, column, sorted_by, for_each_group_in, step_name, example)
        if not series:
            raise SimplydataError(self._crash_stop(step_name, None))
        groups = self._group_columns(step_name, for_each_group_in, [column]) if for_each_group_in is not None else []
        per_year = {"months": 12, "quarters": 4, "days": 365.25}
        rows, missing_note, period, correlated = [], None, None, []
        for one in series:
            need_filled(one, column, step_name, sorted_by)
            if len(one.values) < 4:
                raise SimplydataError(f"{step_name}() needs at least 4 readings; there are {len(one.values)}.")
            # memory batch 2: Sen's slope keeps the slope of every pair of readings; stop before it does not fit
            need_memory(step_name, *ts.theil_sen_need(len(one.values), "readings", ts.TREND_LIGHTER))
            period = ts.read_repeats_every(repeats_every, one, step_name, needed=False)
            if period is not None and sorted_by is not None:
                need_regular(one, step_name, sorted_by)  # the seasonal test compares readings a cycle apart
            test, missing = ts.mann_kendall(one.values, period)
            missing_note = missing_note or missing
            calendar = one.unit in ("months", "quarters", "years")  # one reading every calendar step, no gaps
            if one.times is None:
                unit = "reading"
            elif calendar or one.unit in ("days", "seconds"):
                unit = one.unit[:-1]
            else:
                unit = f'1 in "{one.unit}"'
            what = f'"{column}"' + (f" for {one.label}" if one.label else "")
            if period is None:
                if one.times is None or calendar:  # per reading = per row, or per calendar step
                    slope, low, high = ts.sen_slope(one.values)
                else:  # Sen's slope per unit of time (days, seconds, sorted_by), on the (time, value) pairs
                    fit = stats.theilslopes(one.values, one.times, alpha=0.95)
                    slope, low, high = float(fit.slope), float(fit.low_slope), float(fit.high_slope)
            else:
                slope = test["slope"] if test else math.nan
                low = high = math.nan
            # the change per year: Sen's slope is per unit (per reading for calendar steps); the seasonal slope
            # (R trend::sea.sens.slope) compares readings one cycle apart, so it is per cycle of `period` readings
            step = one.step if one.times is not None and not calendar else 1.0  # time units per reading
            per_unit = slope if period is None else slope / (period * step)
            yearly_value = per_unit * per_year[one.unit] if one.unit in per_year else math.nan
            if period is not None and per_year.get(one.unit) == period:
                cycle_words = "year"  # 12 months or 4 quarters: the cycle is a year
            elif period is not None:
                cycle_words = f"cycle of {period} readings"
            if math.isnan(slope):
                slope_words = "has its seasonal slope only with R"
            else:
                way = "rises" if slope > 0 else "falls" if slope < 0 else "stays level"
                interval = f"; 95 % CI {_num(low)} to {_num(high)}" if not math.isnan(low) else ""
                if period is None:
                    yearly = f" ({_num(abs(yearly_value))} a year)" if not math.isnan(yearly_value) else ""
                    slope_words = f"{way} by {_num(abs(slope))} per {unit}{yearly} (Sen's slope{interval})"
                else:
                    slope_words = f"{way} by {_num(abs(slope))} per {cycle_words} (seasonal Sen's slope{interval})"
            if test:
                test_name = "seasonal Mann-Kendall" if period else "Mann-Kendall"
                print(f"{what} {slope_words}. " + _p_sentence(
                    test["p"], "there were truly no trend", "a trend this steady or steadier",
                    "that there is no trend", shown=f"{test_name}, {_p_shown(test['p'])}"))
            else:
                print(f"{what} {slope_words}.")
            lag1 = None
            if period is None:
                lag1 = ts.lag1_after_sen_line(one.values, None if one.times is None or calendar else one.times)
                if lag1["r"] > 0 and lag1["p"] < 0.05:  # negative autocorrelation makes the p-value too big
                    correlated.append((what, lag1))
            row = {", ".join(groups): one.label} if groups else {}
            row.update({"slope": slope, "95 % CI low": low, "95 % CI high": high})
            if one.unit in per_year:
                row["slope per year"] = yearly_value
            row.update({"z": test["z"] if test else math.nan, "p-value": test["p"] if test else math.nan})
            if period is None:
                row.update({"S": test["S"] if test else math.nan, "Kendall's tau": test["tau"] if test else math.nan})
            if lag1 is not None:
                row.update({"lag-1 autocorrelation": lag1["r"], "Ljung-Box p-value (lag 1)": lag1["p"]})
            row["rows"] = int(len(one.values))
            rows.append(row)
        for what, lag1 in correlated[:GROUPS_NOTED]:
            print(f"Note: the readings of {what} left after Sen's line are correlated with the one before (lag-1 "
                  f"autocorrelation {_num(lag1['r'])}, Ljung-Box {_p_shown(lag1['p'])}). The Mann-Kendall test and "
                  "the interval of the slope assume independent readings; with positive autocorrelation the p-value "
                  "is too small and the interval too narrow. simplydata has no correction for this (the modified "
                  "Mann-Kendall test of Hamed & Rao 1998 is in the R package modifiedmk); read them with care.")
        if len(correlated) > GROUPS_NOTED:
            print(f"Note: ... and {len(correlated) - GROUPS_NOTED} more groups with correlated readings (the table "
                  "has the lag-1 autocorrelation of each).")
        if missing_note:
            print("Note: the Mann-Kendall test was left out. " + missing_note)
        if period is None:
            print("Method: Sen's slope with its 95 % interval, as R trend::sens.slope() (SciPy theilslopes); "
                  "Mann-Kendall test with continuity correction, as R trend::mk.test() (run in R). Both assume "
                  "independent readings; checked with the lag-1 autocorrelation of the readings left after Sen's "
                  "line (statsmodels acf, acorr_ljungbox(lags=[1])).")
        else:
            print(f"Method: seasonal Mann-Kendall test and seasonal Sen's slope over cycles of {period} readings, as R "
                  "trend::smk.test() and trend::sea.sens.slope() (run in R). The p-value assumes the readings are "
                  "independent, within a cycle and from one cycle to the next (not checked).")
        keys = list(dict.fromkeys(k for r in rows for k in r))
        data = {key: [r.get(key, math.nan) for r in rows] for key in keys}
        return self._new_table(nw.from_dict(data, backend=self._frame.implementation))

    # ------------------------------------------------------------------ find_correlation_between(rows_back=)
    def _cross_correlation(self, step, names, rows_back, sorted_by):
        """find_correlation_between(a, b, rows_back=k): the cross-correlation for shifts -k to k."""
        from .. import _trend_season as ts
        from .._time_series import read_rows_back

        if len(names) != 2:
            raise SimplydataError(f"{step}() with rows_back= needs exactly two columns.")
        a_name, b_name = names
        example = f'table.{step}("{a_name}", "{b_name}", rows_back=12, sorted_by="date")'
        first = series_of(self, a_name, sorted_by, None, step, example)[0]
        second = series_of(self, b_name, sorted_by, None, step, example)[0]
        need_filled(first, a_name, step, sorted_by)
        need_filled(second, b_name, step, sorted_by)
        if sorted_by is not None:
            need_regular(first, step, sorted_by)
        for name, series in ((a_name, first), (b_name, second)):  # R ccf() stops or gives NaN
            _no_infinite(name, np.asarray(series.values, dtype=float), "the correlations cannot be worked out")
        k = read_rows_back(rows_back, len(first.values), step)
        shifts, values, half = ts.cross_correlation(first.values, second.values, k)
        best = int(np.argmax(np.abs(values)))
        s, r = int(shifts[best]), float(values[best])
        rows_word = "rows" if abs(s) != 1 else "row"
        inside = abs(r) <= half  # the strongest shift may still be only noise, and then nothing follows anything
        if inside:
            where = (f'"{b_name}" {s} {rows_word} after "{a_name}"' if s > 0 else
                     f'"{a_name}" {-s} {rows_word} after "{b_name}"' if s < 0 else "both in the same row")
            lead = (f'No shift of "{a_name}" and "{b_name}" stands out: the strongest correlation (r = {_num(r)}, {where}) '
                    "is no bigger than random noise can give.")
        elif s > 0:
            lead = (f'"{b_name}" follows "{a_name}" by {s} {rows_word}: the strongest correlation (r = {_num(r)}) '
                    f"pairs {a_name} with {b_name} {s} {rows_word} later.")
        elif s < 0:
            lead = (f'"{a_name}" follows "{b_name}" by {-s} {rows_word}: the strongest correlation (r = {_num(r)}) '
                    f"pairs {b_name} with {a_name} {-s} {rows_word} later.")
        else:
            lead = f'"{a_name}" and "{b_name}" go together best in the same row (r = {_num(r)}).'
        outside = int((np.abs(values) > half).sum())
        print(f"{lead} {outside} of the {len(values)} shifts are outside the band expected from random noise "
              f"(+/- {_num(half)}).")
        if sorted_by is None:
            mixed = [c for c, kind in self._frame.schema.items() if isinstance(kind, (nw.Date, nw.Datetime))
                     and not self._frame[c].drop_nulls().is_sorted()]
            if mixed:
                print(f'Note: the rows were taken as they stand, and "{mixed[0]}" is not in order. To put them in the '
                      f'order of time first: sorted_by="{mixed[0]}".')
        print(f"Method: cross-correlation for shifts -{k} to {k}, as R ccf({a_name}, {b_name}, lag.max = {k}) with the "
              f"sign of the lag reversed (shift s pairs {a_name} at row t with {b_name} at row t + s); statsmodels "
              "ccf. A correlation does not show that one thing causes the other.")
        data = {"shift": [int(v) for v in shifts], "correlation": [float(v) for v in values],
                "band low": [-half] * len(values), "band high": [half] * len(values),
                "outside band": ["yes" if abs(v) > half else "no" for v in values]}
        return self._new_table(nw.from_dict(data, backend=self._frame.implementation))


def _num(x) -> str:
    from .stat_tests import _num as num

    return num(x)

