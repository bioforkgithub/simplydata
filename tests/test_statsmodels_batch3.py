"""statsmodels batch 3 (approved by Manish 2026-12-03, "all seven with your recommendations"): time-series models,
3.1 to 3.7 of design_evidence_private/statsmodels_names_2026-12-02.md.

Each test compares the word with its parent package called directly (statsmodels, or R forecast for the forecast jobs,
J6), and with R where R has the same method, on both engines where a table is involved. Each test failed on
statsmodels-batch2 0ee95e5 (the word refused the call or gave another answer) and passes after its job."""
import numpy as np
import pandas as pd
import pytest

import simplydata as sdata
from simplydata import SimplydataError

ENGINES = [False, True]


def _example(name, fast=False):
    with sdata.hide_answer_lines():
        frame = sdata.get_example(name).as_pandas()
    return sdata.table(frame, fast=fast), frame


def _shown(value):
    """A number as the printouts show it."""
    from simplydata.table.stat_tests import _num

    return _num(float(value))


def _walk(n=200, seed=1):
    """A random walk (it wanders) and a steady series beside it, one reading a day."""
    rng = np.random.default_rng(seed)
    return pd.DataFrame({"day": np.arange(n), "walk": np.cumsum(rng.normal(size=n)),
                         "steady": rng.normal(size=n)})


# ---------------------------------------------------------------- 3.5 unit roots with a break, range and Leybourne
@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("around, regression", [("level", "c"), ("straight line", "ct")])
@pytest.mark.parametrize("spelling", ["one break", "zivot-andrews"])
def test_3_5_one_break_is_statsmodels_zivot_andrews(fast, around, regression, spelling, capsys):
    from statsmodels.tsa.stattools import zivot_andrews

    table, frame = _example("sensor", fast)
    got = table.check_steady_over_time("signal", sorted_by="time", test_method=spelling, around=around).as_pandas()
    statistic, p, _, lags, place = zivot_andrews(frame["signal"].to_numpy(float), regression=regression)
    assert len(got) == 1
    row = got.iloc[0]
    assert row["test"] == "Zivot-Andrews (one break)"
    assert row["statistic"] == pytest.approx(statistic, rel=1e-12)
    assert row["p-value"] == pytest.approx(p, rel=1e-12)
    assert row["rows back"] == lags
    assert row["starting assumption"] == "it wanders (unit root)"
    out = capsys.readouterr().out
    assert f"The break is placed at time {frame['time'].iloc[int(place)]}" in out
    assert f'zivot_andrews(x, regression="{regression}")' in out


@pytest.mark.parametrize("fast", ENGINES)
def test_3_5_range_is_statsmodels_range_unit_root_test(fast, capsys):
    from statsmodels.tsa.stattools import range_unit_root_test

    frame = _walk()
    table = sdata.table(frame, fast=fast)
    for column in ("walk", "steady"):
        got = table.check_steady_over_time(column, sorted_by="day", test_method="range").as_pandas().iloc[0]
        statistic, p, _ = range_unit_root_test(frame[column].to_numpy(float), result_object=False)
        assert got["test"] == "range unit-root"
        assert got["statistic"] == pytest.approx(statistic, rel=1e-12)
        assert got["p-value"] == p
    assert "range_unit_root_test(x)" in capsys.readouterr().out


def test_3_5_range_reads_the_ends_of_its_table_as_below_and_above(capsys):
    frame = _walk()
    table = sdata.table(frame)
    steady = table.check_steady_over_time("steady", sorted_by="day", test_method="range").as_pandas().iloc[0]
    assert (steady["p-value"], steady["p-value is"], steady["reading"]) == (0.01, "below", "steady")
    assert "p below 0.01" in capsys.readouterr().out


@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("around, regression", [("level", "c"), ("straight line", "ct")])
def test_3_5_leybourne_is_statsmodels_leybourne(fast, around, regression):
    from statsmodels.tsa.stattools import leybourne

    frame = _walk()
    table = sdata.table(frame, fast=fast)
    got = table.check_steady_over_time("walk", sorted_by="day", test_method="leybourne", around=around).as_pandas()
    statistic, p, lags, _ = leybourne(frame["walk"].to_numpy(float), regression=regression)
    row = got.iloc[0]
    assert row["test"] == "Leybourne-McCabe"
    assert row["statistic"] == pytest.approx(statistic, rel=1e-12)
    assert row["p-value"] == pytest.approx(p, rel=1e-12)
    assert row["rows back"] == lags
    assert row["reading"] == ("wanders" if p < 0.05 else "could well be steady")


def test_3_5_for_each_group_gives_one_row_per_group():
    table, frame = _example("visitors")
    got = table.check_steady_over_time("visitors", sorted_by="month", test_method="one break",
                                       for_each_group_in="museum").as_pandas()
    assert got["museum"].tolist() == sorted(frame["museum"].unique())
    assert got["test"].tolist() == ["Zivot-Andrews (one break)"] * 2


def test_3_5_range_has_no_straight_line_form():
    table = sdata.table(_walk())
    with pytest.raises(SimplydataError, match='test_method="range" .* has no straight-line form'):
        table.check_steady_over_time("walk", sorted_by="day", test_method="range", around="straight line")


def test_3_5_one_break_equals_r_urca_ur_za_with_the_same_rows_back(needs_r):
    from statsmodels.tsa.stattools import zivot_andrews

    from simplydata._r import r_call

    x = np.asarray(r_call("as.numeric(datasets::Nile)"), dtype=float)
    table = sdata.table({"year": list(range(1871, 1971)), "flow": x.tolist()})
    with sdata.hide_answer_lines():
        got = table.check_steady_over_time("flow", sorted_by="year", test_method="one break").as_pandas().iloc[0]
    _, _, _, lags, place = zivot_andrews(x, regression="c")
    r = r_call("z <- urca::ur.za(x, model = 'intercept', lag = lag); list(s = z@teststat, b = z@bpoint)",
               packages=("urca",), x=x, lag=float(lags))
    assert got["statistic"] == pytest.approx(float(np.asarray(r["s"])[0]), rel=1e-9)
    assert int(place) + 1 == int(np.asarray(r["b"])[0])  # R counts from 1


def test_3_5_one_break_differs_from_r_only_by_where_the_break_is_searched(needs_r):
    """An explained difference: statsmodels zivot_andrews searches the middle 70 % of the readings (trim=0.15), R
    urca::ur.za every reading. Where R's smallest t-statistic lies outside that middle part the two differ; R's
    t-statistics over the middle part give statsmodels' number, which simplydata gives (its parent's)."""
    from statsmodels.tsa.stattools import zivot_andrews

    from simplydata._r import r_call

    x = np.asarray(r_call("as.numeric(datasets::Seatbelts[, 'drivers'])"), dtype=float)  # 192 months, 1969-1984
    table = sdata.table({"day": list(range(len(x))), "x": x.tolist()})
    with sdata.hide_answer_lines():
        got = table.check_steady_over_time("x", sorted_by="day", test_method="one break").as_pandas().iloc[0]
    statistic, _, _, lags, _ = zivot_andrews(x, regression="c")
    r = r_call("z <- urca::ur.za(x, model = 'intercept', lag = lag); n <- length(x); k <- floor(0.15 * n); "
               "list(all = z@teststat, b = z@bpoint, middle = min(z@tstats[(k + 1):(n - k - 1)], na.rm = TRUE))",
               packages=("urca",), x=x, lag=float(lags))
    assert got["statistic"] == pytest.approx(statistic, rel=1e-12)
    assert float(np.asarray(r["all"])[0]) < statistic - 1e-6  # R searched further out and found a smaller one
    assert int(np.asarray(r["b"])[0]) > 0.85 * len(x)  # outside the middle 70 %
    assert float(np.asarray(r["middle"])[0]) == pytest.approx(statistic, rel=1e-9)


# ---------------------------------------------------------------- 3.7 rolling and recursive slopes
def _window_slopes(y, x, window, weights=None):
    """statsmodels' least-squares slope in each window of rows (WLS with weights=), empty where the window holds an
    empty cell: what RollingOLS and RollingWLS give on filled rows."""
    import statsmodels.api as sm

    out = np.full(len(y), np.nan)
    for i in range(window - 1, len(y)):
        part = slice(i - window + 1, i + 1)
        w = None if weights is None else weights[part]
        if np.isnan(y[part]).any() or np.isnan(x[part]).any() or (w is not None and np.isnan(w).any()):
            continue
        X = sm.add_constant(x[part], has_constant="add")
        out[i] = (sm.OLS(y[part], X) if w is None else sm.WLS(y[part], X, weights=w)).fit().params[1]
    return out


@pytest.mark.parametrize("fast", ENGINES)
def test_3_7_rolling_slope_is_statsmodels_rolling_ols_in_each_group(fast, capsys):
    table, frame = _example("shop", fast)
    got = table.add_rolling_column("beta", from_column="sales", with_column="customers", window=7, show="slope",
                                   for_each_group_in="shop", sorted_by="date").as_pandas()
    for _, part in frame.groupby("shop", sort=False):
        part = part.sort_values("date", kind="stable")
        want = _window_slopes(part["sales"].to_numpy(float), part["customers"].to_numpy(float), 7)
        mine = got.loc[part.index, "beta"].to_numpy(float)
        assert np.isnan(mine).tolist() == np.isnan(want).tolist()
        assert mine == pytest.approx(want, rel=1e-9, nan_ok=True)
    assert "statsmodels RollingOLS" in capsys.readouterr().out


@pytest.mark.parametrize("fast", ENGINES)
def test_3_7_without_empty_cells_it_is_rolling_ols_itself(fast):
    import statsmodels.api as sm
    from statsmodels.regression.rolling import RollingOLS

    table, frame = _example("sensor", fast)
    got = table.add_rolling_column("b", from_column="signal", with_column="vibration", window=50,
                                   show="slope").as_pandas()["b"].to_numpy(float)
    want = RollingOLS(frame["signal"].to_numpy(float), sm.add_constant(frame["vibration"].to_numpy(float)),
                      window=50).fit().params[:, 1]
    assert got == pytest.approx(want, rel=1e-12, nan_ok=True)


@pytest.mark.parametrize("fast", ENGINES)
def test_3_7_weight_of_each_row_is_statsmodels_rolling_wls(fast):
    import statsmodels.api as sm
    from statsmodels.regression.rolling import RollingWLS

    table, frame = _example("sensor", fast)
    weights = frame["vibration"].abs().to_numpy(float) + 1
    table = sdata.table(frame.assign(w=weights), fast=fast)
    got = table.add_rolling_column("b", from_column="signal", with_column="vibration", window=50, show="slope",
                                   weight_of_each_row="w").as_pandas()["b"].to_numpy(float)
    want = RollingWLS(frame["signal"].to_numpy(float), sm.add_constant(frame["vibration"].to_numpy(float)),
                      window=50, weights=weights).fit().params[:, 1]
    assert got == pytest.approx(want, rel=1e-12, nan_ok=True)
    shop, raw = _example("shop", fast)
    mine = shop.add_rolling_column("b", from_column="sales", with_column="customers", window=10, show="slope",
                                   weight_of_each_row="customers").as_pandas()["b"].to_numpy(float)
    assert mine == pytest.approx(_window_slopes(raw["sales"].to_numpy(float), raw["customers"].to_numpy(float), 10,
                                                raw["customers"].to_numpy(float)), rel=1e-9, nan_ok=True)


@pytest.mark.parametrize("fast", ENGINES)
def test_3_7_a_window_with_an_empty_cell_gives_an_empty_cell(fast):
    frame = pd.DataFrame({"y": [1.0, 3.0, 2.0, None, 5.0, 7.0, 6.0, 9.0], "x": [1.0, 2, 3, 4, 5, 6, 7, 8]})
    got = sdata.table(frame, fast=fast).add_rolling_column("b", from_column="y", with_column="x", window=3,
                                                           show="slope").as_pandas()["b"]
    assert got.isna().tolist() == [True, True, False, True, True, True, False, False]  # windows 2-4, 3-5 hold row 3
    assert got[2] == pytest.approx(0.5) and got[6] == pytest.approx(0.5)


@pytest.mark.parametrize("fast", ENGINES)
def test_3_7_running_slope_is_statsmodels_recursive_ls(fast, capsys):
    import statsmodels.api as sm

    table, frame = _example("shop", fast)
    got = table.add_running_column("beta", from_column="sales", with_column="customers", show="slope",
                                   for_each_group_in="shop", sorted_by="date").as_pandas()
    assert frame["sales"].isna().any()  # an empty cell's row stays empty and is left out of the rows after it
    for _, part in frame.groupby("shop", sort=False):
        part = part.sort_values("date", kind="stable").dropna(subset=["sales", "customers"])
        fit = sm.RecursiveLS(part["sales"].to_numpy(float), sm.add_constant(part["customers"].to_numpy(float))).fit()
        want = np.asarray(fit.recursive_coefficients.filtered[1], dtype=float)
        mine = got.loc[part.index, "beta"].to_numpy(float)
        start = int(fit.nobs_diffuse)
        assert np.isnan(mine[:start]).all()
        assert mine[start:] == pytest.approx(want[start:], rel=1e-8)
        # the slope of the rows so far is the least-squares slope of those rows
        last = sm.OLS(part["sales"].to_numpy(float), sm.add_constant(part["customers"].to_numpy(float))).fit()
        assert mine[-1] == pytest.approx(last.params[1], rel=1e-8)
    assert got.loc[frame["sales"].isna(), "beta"].isna().all()
    assert "statsmodels RecursiveLS" in capsys.readouterr().out


def test_3_7_rolling_slope_equals_r_lm_in_each_window(needs_r):
    from simplydata._r import r_call

    table, frame = _example("sensor")
    with sdata.hide_answer_lines():
        got = table.add_rolling_column("b", from_column="signal", with_column="vibration", window=50,
                                       show="slope").as_pandas()["b"].to_numpy(float)
    r = r_call("sapply(50:length(y), function(i) coef(lm(y[(i - 49):i] ~ x[(i - 49):i]))[2])",
               y=frame["signal"].to_numpy(float), x=frame["vibration"].to_numpy(float))
    assert np.isnan(got[:49]).all()
    assert got[49:] == pytest.approx(np.asarray(r, dtype=float), rel=1e-9)


def test_3_7_slope_options_are_checked():
    table, _ = _example("shop")
    with pytest.raises(SimplydataError, match='weight_of_each_row= goes with show="slope"'):
        table.add_rolling_column("b", from_column="sales", window=3, weight_of_each_row="customers")
    with pytest.raises(SimplydataError, match="needs window= a whole number of rows, at least 2"):
        table.add_rolling_column("b", from_column="sales", with_column="customers", window="7 days", show="slope",
                                 sorted_by="date")
    with pytest.raises(SimplydataError, match="leave out centre="):
        table.add_rolling_column("b", from_column="sales", with_column="customers", window=5, show="slope",
                                 centre=True)
    with pytest.raises(SimplydataError, match='show="slope" needs from_column= two column names'):
        table.add_rolling_column("b", from_column="sales", window=5, show="slope")


# ---------------------------------------------------------------- 3.1 automatic ETS and 3.2 STL then forecast (R, J6)
def _museum(name="Harbour Museum"):
    table, frame = _example("visitors")
    one = frame[frame["museum"] == name].sort_values("month", kind="stable")
    return one, one["visitors"].to_numpy(float)


@pytest.mark.parametrize("fast", ENGINES)
def test_3_1_trend_and_season_automatic_is_r_forecast_ets(fast, needs_r, capsys):
    from simplydata._r import r_call

    table, frame = _example("visitors", fast)
    got = table.forecast("visitors", sorted_by="month", repeats_every="year", trend="automatic", season="automatic",
                         steps_ahead=6, for_each_group_in="museum").as_pandas()
    out = capsys.readouterr().out
    for museum in ("Harbour Museum", "Hill Gallery"):
        _, x = _museum(museum)
        r = r_call("f <- forecast::forecast(forecast::ets(stats::ts(x, frequency = 12), model = 'ZZZ'), h = 6, "
                   "level = 95); list(m = as.numeric(f$mean), lo = as.numeric(f$lower), hi = as.numeric(f$upper), "
                   "form = f$model$method)", packages=("forecast",), x=x)
        mine = got[got["museum"] == museum]
        assert mine["forecast"].tolist() == pytest.approx(np.asarray(r["m"], dtype=float).tolist(), rel=1e-10)
        assert mine["forecast 95 % prediction low"].tolist() == pytest.approx(np.asarray(r["lo"], float).tolist(),
                                                                              rel=1e-10)
        assert mine["forecast 95 % prediction high"].tolist() == pytest.approx(np.asarray(r["hi"], float).tolist(),
                                                                               rel=1e-10)
        form = str(np.atleast_1d(r["form"])[0])
        assert set(mine["method"]) == {form}
        assert f'For "visitors" for {museum}, ets chose {form}' in out
    assert 'forecast::ets(x, model = "ZZZ")' in out


def test_3_1_one_automatic_part_keeps_the_other_as_given(needs_r, capsys):
    from simplydata._r import r_call

    one, x = _museum()
    table = sdata.table(one)
    for trend, season, model in ((True, "automatic", "ZAZ"), ("automatic", "multiplied", "ZZM"),
                                 (False, "automatic", "ZNZ")):
        got = table.forecast("visitors", sorted_by="month", repeats_every=12, trend=trend, season=season,
                             steps_ahead=3).as_pandas()
        r = r_call("as.numeric(forecast::forecast(forecast::ets(stats::ts(x, frequency = 12), model = model), h = 3)"
                   "$mean)", packages=("forecast",), x=x, model=model)
        assert got["forecast"].tolist() == pytest.approx(np.asarray(r, dtype=float).tolist(), rel=1e-10)
        assert f'model = "{model}"' in capsys.readouterr().out


def test_3_1_show_model_gives_ets_parameters(needs_r):
    from simplydata._r import r_call

    one, x = _museum()
    got = sdata.table(one).forecast("visitors", sorted_by="month", repeats_every=12, trend="automatic",
                                    season="automatic", show="model").as_pandas()
    r = r_call("p <- forecast::ets(stats::ts(x, frequency = 12))$par; list(n = names(p), v = unname(p))",
               packages=("forecast",), x=x)
    assert got["term"].tolist() == [str(t) for t in np.atleast_1d(r["n"])]
    assert got["estimate"].tolist() == pytest.approx(np.asarray(r["v"], dtype=float).tolist(), rel=1e-10)


def test_3_1_and_3_2_numbers_forecast_takes_the_same_options(needs_r):
    one, x = _museum()
    with sdata.hide_answer_lines():
        numbers = sdata.number_list(x.tolist())
        for options in ({"trend": "automatic", "season": "automatic"}, {"test_method": "season removed first"}):
            got = numbers.forecast(steps_ahead=3, repeats_every=12, **options).as_pandas()
            want = sdata.table(one).forecast("visitors", steps_ahead=3, repeats_every=12, **options).as_pandas()
            assert got["forecast"].tolist() == pytest.approx(want["forecast"].tolist(), rel=1e-12)


def test_3_1_automatic_is_for_exponential_smoothing():
    table, _ = _example("visitors")
    with pytest.raises(SimplydataError, match='trend="automatic" and season="automatic" let R forecast::ets'):
        table.forecast("visitors", sorted_by="month", test_method="arima", order=(1, 0, 0), trend="automatic",
                       for_each_group_in="museum")
    with pytest.raises(SimplydataError, match='trend= is True'):
        table.forecast("visitors", sorted_by="month", trend="auto", for_each_group_in="museum")


@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("spelling", ["season removed first", "stlf"])
def test_3_2_season_removed_first_is_r_forecast_stlf(fast, spelling, needs_r, capsys):
    from simplydata._r import r_call

    table, _ = _example("visitors", fast)
    got = table.forecast("visitors", sorted_by="month", repeats_every="year", test_method=spelling, steps_ahead=6,
                         for_each_group_in="museum").as_pandas()
    out = capsys.readouterr().out
    for museum in ("Harbour Museum", "Hill Gallery"):
        _, x = _museum(museum)
        r = r_call("f <- forecast::stlf(stats::ts(x, frequency = 12), h = 6, level = 95, s.window = 7); "
                   "list(m = as.numeric(f$mean), lo = as.numeric(f$lower), form = f$model$method)",
                   packages=("forecast",), x=x)
        mine = got[got["museum"] == museum]
        assert mine["forecast"].tolist() == pytest.approx(np.asarray(r["m"], dtype=float).tolist(), rel=1e-10)
        assert mine["forecast 95 % prediction low"].tolist() == pytest.approx(np.asarray(r["lo"], float).tolist(),
                                                                              rel=1e-10)
        assert f"ets chose {str(np.atleast_1d(r['form'])[0])} for what is left" in out
    assert "forecast::stlf(x, h, s.window = 7)" in out


def test_3_2_season_removed_first_is_a_method_to_compare_too(needs_r):
    from simplydata._r import r_call

    one, x = _museum()
    with sdata.hide_answer_lines():
        got = sdata.table(one).compare_forecasts_for("visitors", sorted_by="month", repeats_every=12,
                                                     test_method=["season removed first", "last value"]).as_pandas()
    r = r_call("y <- stats::ts(x[1:(length(x) - 12)], frequency = 12); f <- forecast::stlf(y, h = 12, s.window = 7);"
               "unname(forecast::accuracy(f, stats::ts(x[(length(x) - 11):length(x)], frequency = 12, "
               "start = stats::tsp(f$mean)[1]))['Test set', 'MASE'])", packages=("forecast",), x=x)
    row = got[got["method"] == "season removed first"].iloc[0]
    assert row["MASE"] == pytest.approx(float(np.asarray(r)[0]), rel=1e-10)


def test_3_2_season_removed_first_needs_a_season_and_takes_no_trend():
    table, _ = _example("visitors")
    with pytest.raises(SimplydataError, match='needs repeats_every='):
        table.forecast("visitors", sorted_by="month", test_method="season removed first", for_each_group_in="museum")
    with pytest.raises(SimplydataError, match="takes no trend= or season="):
        table.forecast("visitors", sorted_by="month", repeats_every=12, test_method="season removed first",
                       trend=False, for_each_group_in="museum")


# ---------------------------------------------------------------- 3.3 ARIMA with outside columns (R Arima(xreg =), J6)
def _with_future(fast=False, rows=6):
    """The sensor table with "signal" left empty in the last rows: those are the steps to forecast."""
    table, frame = _example("sensor", fast)
    frame = frame.copy()
    frame.loc[frame.index[-rows:], "signal"] = np.nan
    return sdata.table(frame, fast=fast), frame


@pytest.mark.parametrize("fast", ENGINES)
def test_3_3_using_is_r_arima_with_xreg_on_the_rows_after(fast, needs_r, capsys):
    from simplydata._r import r_call

    table, frame = _with_future(fast)
    got = table.forecast("signal", sorted_by="time", test_method="arima", order=(1, 0, 1),
                         using=["vibration"]).as_pandas()
    fit, ahead = frame.iloc[:-6], frame.iloc[-6:]
    r = r_call("X <- matrix(xr, ncol = 1); colnames(X) <- 'vibration'; NX <- matrix(nx, ncol = 1); "
               "colnames(NX) <- 'vibration'; m <- forecast::Arima(y, order = c(1, 0, 1), xreg = X, method = 'ML'); "
               "f <- forecast::forecast(m, xreg = NX, level = 95); list(m = as.numeric(f$mean), "
               "hi = as.numeric(f$upper))", packages=("forecast",), y=fit["signal"].to_numpy(float),
               xr=fit["vibration"].to_numpy(float), nx=ahead["vibration"].to_numpy(float))
    assert got["time"].tolist() == pytest.approx(ahead["time"].tolist())
    assert got["forecast"].tolist() == pytest.approx(np.asarray(r["m"], dtype=float).tolist(), rel=1e-9)
    assert got["forecast 95 % prediction high"].tolist() == pytest.approx(np.asarray(r["hi"], float).tolist(),
                                                                         rel=1e-9)
    assert 'forecast::Arima(x, order = c(1, 0, 1), xreg = the using= columns, method = "ML")' in capsys.readouterr().out


def test_3_3_using_with_order_automatic_is_auto_arima_with_xreg(needs_r):
    from simplydata._r import r_call

    table, frame = _with_future()
    with sdata.hide_answer_lines():
        got = table.forecast("signal", sorted_by="time", test_method="arima", order="automatic",
                             using=["vibration"]).as_pandas()
    fit, ahead = frame.iloc[:-6], frame.iloc[-6:]
    r = r_call("X <- matrix(xr, ncol = 1); colnames(X) <- 'vibration'; NX <- matrix(nx, ncol = 1); "
               "colnames(NX) <- 'vibration'; m <- forecast::auto.arima(y, xreg = X, stepwise = FALSE, "
               "approximation = FALSE); as.numeric(forecast::forecast(m, xreg = NX)$mean)", packages=("forecast",),
               y=fit["signal"].to_numpy(float), xr=fit["vibration"].to_numpy(float),
               nx=ahead["vibration"].to_numpy(float))
    assert got["forecast"].tolist() == pytest.approx(np.asarray(r, dtype=float).tolist(), rel=1e-9)


def test_3_3_order_automatic_without_using_still_runs_auto_arima(needs_r):
    """The outside columns go to auto.arima only when there are some: given xreg = NULL, auto.arima stops in R when the
    order it chooses has differences (it fits again and looks for "X" where it is not), as for the air passengers."""
    from simplydata._r import r_call

    x = np.asarray(r_call("as.numeric(datasets::AirPassengers)"), dtype=float)
    with sdata.hide_answer_lines():
        got = sdata.table({"passengers": x.tolist()}).forecast("passengers", repeats_every=12, test_method="arima",
                                                               order="automatic", steps_ahead=3).as_pandas()
    r = r_call("as.numeric(forecast::forecast(forecast::auto.arima(stats::ts(x, frequency = 12), stepwise = FALSE, "
               "approximation = FALSE), h = 3)$mean)", packages=("forecast",), x=x)
    assert got["forecast"].tolist() == pytest.approx(np.asarray(r, dtype=float).tolist(), rel=1e-9)


def test_3_3_statsmodels_sarimax_exog_gives_nearly_the_same_forecast(needs_r):
    """R is the parent (J6); statsmodels SARIMAX(exog=), the Python model the proposal names, fits the same model by
    its own maximum likelihood (a state-space filter, its own starting values), so it agrees to about 1e-3."""
    import statsmodels.api as sm

    table, frame = _with_future()
    with sdata.hide_answer_lines():
        got = table.forecast("signal", sorted_by="time", test_method="arima", order=(1, 0, 0),
                             using=["vibration"]).as_pandas()
    fit, ahead = frame.iloc[:-6], frame.iloc[-6:]
    sm_fit = sm.tsa.SARIMAX(fit["signal"].to_numpy(float), exog=fit["vibration"].to_numpy(float), order=(1, 0, 0),
                            trend="c").fit(disp=False)
    want = sm_fit.forecast(6, exog=ahead["vibration"].to_numpy(float))
    assert got["forecast"].tolist() == pytest.approx(np.asarray(want).tolist(), abs=2e-3)


def test_3_3_check_on_last_checks_with_the_outside_values(needs_r):
    from simplydata._r import r_call

    table, frame = _example("sensor")
    with sdata.hide_answer_lines():
        got = table.forecast("signal", sorted_by="time", test_method="arima", order=(1, 0, 0), using=["vibration"],
                             check_on_last=12).as_pandas()
    y, x = frame["signal"].to_numpy(float), frame["vibration"].to_numpy(float)
    r = r_call("n <- length(y); X <- matrix(x, ncol = 1); colnames(X) <- 'vibration'; "
               "m <- forecast::Arima(y[1:(n - 12)], order = c(1, 0, 0), xreg = X[1:(n - 12), , drop = FALSE], "
               "method = 'ML'); as.numeric(forecast::forecast(m, xreg = X[(n - 11):n, , drop = FALSE])$mean)",
               packages=("forecast",), y=y, x=x)
    assert got["forecast"].tolist() == pytest.approx(np.asarray(r, dtype=float).tolist(), rel=1e-9)
    assert got["actual"].tolist() == pytest.approx(y[-12:].tolist())


def test_3_3_using_is_checked():
    table, _ = _example("sensor")
    with pytest.raises(SimplydataError, match='using= lets outside columns help an ARIMA forecast'):
        table.forecast("signal", sorted_by="time", using=["vibration"])
    with pytest.raises(SimplydataError, match="add rows at the end with vibration filled and signal empty"):
        table.forecast("signal", sorted_by="time", test_method="arima", order=(1, 0, 0), using=["vibration"])
    future, _ = _with_future()
    with pytest.raises(SimplydataError, match="steps_ahead=3 does not match"):
        future.forecast("signal", sorted_by="time", test_method="arima", order=(1, 0, 0), using=["vibration"],
                        steps_ahead=3)


# ---------------------------------------------------------------- 3.4 VAR, VARMAX, VECM and the Granger tests
def _sensor_block(frame):
    return frame[["signal", "vibration"]].reset_index(drop=True)


@pytest.mark.parametrize("fast", ENGINES)
def test_3_4_a_list_with_rows_back_is_statsmodels_var(fast, capsys):
    from statsmodels.tsa.api import VAR

    table, frame = _example("sensor", fast)
    got = table.forecast(["signal", "vibration"], sorted_by="time", rows_back=2, steps_ahead=4).as_pandas()
    fit = VAR(_sensor_block(frame)).fit(2)
    mean, low, high = fit.forecast_interval(fit.endog[-2:], 4, alpha=0.05)
    assert got["column"].tolist() == ["signal"] * 4 + ["vibration"] * 4
    assert got["forecast"].tolist() == pytest.approx(mean.T.ravel().tolist(), rel=1e-10)
    assert got["forecast 95 % prediction low"].tolist() == pytest.approx(low.T.ravel().tolist(), rel=1e-10)
    assert got["forecast 95 % prediction high"].tolist() == pytest.approx(high.T.ravel().tolist(), rel=1e-10)
    assert got["time"].tolist()[:2] == pytest.approx([5.0, 5.005])
    assert "statsmodels VAR(columns).fit(2)" in capsys.readouterr().out


def test_3_4_rows_back_automatic_is_var_fit_by_aic():
    from statsmodels.tsa.api import VAR

    table, frame = _example("sensor")
    with sdata.hide_answer_lines():
        got = table.forecast(["signal", "vibration"], sorted_by="time", rows_back="automatic",
                             steps_ahead=2).as_pandas()
    fit = VAR(_sensor_block(frame)).fit(ic="aic")
    assert set(got["method"]) == {f"VAR({fit.k_ar})"}
    assert got["forecast"].tolist() == pytest.approx(fit.forecast(fit.endog[-fit.k_ar:], 2).T.ravel().tolist(),
                                                     rel=1e-10)


def test_3_4_show_model_gives_the_var_estimates():
    from statsmodels.tsa.api import VAR

    table, frame = _example("sensor")
    with sdata.hide_answer_lines():
        got = table.forecast(["signal", "vibration"], sorted_by="time", rows_back=2, show="model").as_pandas()
    fit = VAR(_sensor_block(frame)).fit(2)
    assert got["estimate"].tolist() == pytest.approx(fit.params.T.to_numpy().ravel().tolist(), rel=1e-12)
    assert got["standard error"].tolist() == pytest.approx(fit.stderr.T.to_numpy().ravel().tolist(), rel=1e-12)
    assert got["term"].tolist()[:3] == ["const", "L1.signal", "L1.vibration"]


def test_3_4_order_is_statsmodels_varmax():
    from statsmodels.tsa.statespace.varmax import VARMAX

    table, frame = _example("sensor")
    with sdata.hide_answer_lines():
        got = table.forecast(["signal", "vibration"], sorted_by="time", order=(1, 0, 1), steps_ahead=3).as_pandas()
    with pytest.warns(Warning):
        fit = VARMAX(_sensor_block(frame), order=(1, 1)).fit(disp=False)
    found = fit.get_forecast(3)
    assert got["forecast"].tolist() == pytest.approx(np.asarray(found.predicted_mean).T.ravel().tolist(), rel=1e-8)
    assert got["forecast 95 % prediction low"].tolist() == pytest.approx(
        found.conf_int(alpha=0.05)[["lower signal", "lower vibration"]].to_numpy().T.ravel().tolist(), rel=1e-8)


def _wandering(n=300, seed=0):
    rng = np.random.default_rng(seed)
    walk = np.cumsum(rng.normal(size=n))
    return pd.DataFrame({"day": np.arange(n), "a": walk, "b": walk + rng.normal(size=n)})


@pytest.mark.parametrize("fast", ENGINES)
def test_3_4_wander_together_is_statsmodels_vecm_with_the_rank_of_select_coint_rank(fast, capsys):
    from statsmodels.tsa.vector_ar.vecm import VECM, select_coint_rank

    frame = _wandering()
    got = sdata.table(frame, fast=fast).forecast(["a", "b"], sorted_by="day", rows_back=2, wander_together=True,
                                                 steps_ahead=3).as_pandas()
    data = frame[["a", "b"]].to_numpy(float)
    rank = select_coint_rank(data, det_order=0, k_ar_diff=1).rank
    mean, low, high = VECM(data, k_ar_diff=1, coint_rank=rank, deterministic="co").fit().predict(3, alpha=0.05)
    assert got["forecast"].tolist() == pytest.approx(mean.T.ravel().tolist(), rel=1e-10)
    assert got["forecast 95 % prediction high"].tolist() == pytest.approx(high.T.ravel().tolist(), rel=1e-10)
    assert f"finds {rank} link" in capsys.readouterr().out


def test_3_4_wander_together_refuses_columns_that_do_not():
    rng = np.random.default_rng(3)
    frame = pd.DataFrame({"day": np.arange(300), "a": np.cumsum(rng.normal(size=300)),
                          "b": np.cumsum(rng.normal(size=300))})
    with pytest.raises(SimplydataError, match="do not wander together"):
        sdata.table(frame).forecast(["a", "b"], sorted_by="day", rows_back=2, wander_together=True)


@pytest.mark.parametrize("fast", ENGINES)
def test_3_4_what_helps_predict_is_statsmodels_grangercausalitytests(fast, capsys):
    from statsmodels.tsa.stattools import grangercausalitytests

    table, frame = _example("sensor", fast)
    got = table.forecast(["signal", "vibration"], sorted_by="time", rows_back=3,
                         show="what helps predict").as_pandas()
    want = [grangercausalitytests(frame[[a, b]], maxlag=[3])[3][0]["ssr_ftest"]
            for a, b in (("signal", "vibration"), ("vibration", "signal"))]
    assert got["question"].tolist() == ['does "vibration" help predict "signal"?',
                                        'does "signal" help predict "vibration"?']
    assert got["statistic"].tolist() == pytest.approx([w[0] for w in want], rel=1e-12)
    assert got["p-value"].tolist() == pytest.approx([w[1] for w in want], rel=1e-12)
    assert "Helping to predict is not the same as causing" in capsys.readouterr().out


def test_3_4_a_list_is_checked():
    table, _ = _example("sensor")
    with pytest.raises(SimplydataError, match="needs rows_back="):
        table.forecast(["signal", "vibration"], sorted_by="time")
    with pytest.raises(SimplydataError, match="leave out test_method="):
        table.forecast(["signal", "vibration"], sorted_by="time", rows_back=2, test_method="arima")
    with pytest.raises(SimplydataError, match="the middle number, the differences, must be 0"):
        table.forecast(["signal", "vibration"], sorted_by="time", order=(1, 1, 0))
    with pytest.raises(SimplydataError, match="rows_back= is for forecasting a list of columns together"):
        table.forecast("signal", sorted_by="time", rows_back=2)


# ---------------------------------------------------------------- 3.6 ARDL and the error-correction form
@pytest.mark.parametrize("fast", ENGINES)
def test_3_6_sorted_by_and_rows_back_is_statsmodels_ardl(fast, capsys):
    from statsmodels.tsa.api import ARDL

    table, frame = _example("sensor", fast)
    got = table.explain("signal", using=["vibration"], sorted_by="time", rows_back=2).as_pandas()
    fit = ARDL(frame["signal"].reset_index(drop=True), 2, frame[["vibration"]].reset_index(drop=True), 2).fit()
    assert got["term"].tolist() == ["const", "signal.L1", "signal.L2", "vibration.L0", "vibration.L1", "vibration.L2"]
    assert got["estimate"].tolist() == pytest.approx(fit.params.tolist(), rel=1e-12)
    assert got["standard error"].tolist() == pytest.approx(fit.bse.tolist(), rel=1e-12)
    assert got["p-value"].tolist() == pytest.approx(fit.pvalues.tolist(), rel=1e-10)
    assert set(got["degrees of freedom"]) == {float(fit.df_resid)}
    assert "statsmodels ARDL(signal, 2, vibration, 2)" in capsys.readouterr().out


def test_3_6_rows_back_automatic_is_ardl_select_order_by_aic(capsys):
    from statsmodels.tsa.ardl import ardl_select_order

    table, frame = _example("fjord_logger")
    with sdata.hide_answer_lines():
        got = table.explain("oxygen", using=["temperature"], sorted_by="time_utc", rows_back="automatic").as_pandas()
    limit = int(round(12 * (len(frame) / 100) ** 0.25))
    fit = ardl_select_order(frame["oxygen"], limit, frame[["temperature"]], limit, ic="aic").model.fit()
    assert got["estimate"].tolist() == pytest.approx(fit.params.tolist(), rel=1e-12)
    assert got["term"].tolist() == [str(t) for t in fit.params.index]


@pytest.mark.parametrize("fast", ENGINES)
def test_3_6_long_run_is_statsmodels_uecm_and_its_bounds_test(fast, capsys):
    from statsmodels.tsa.api import ARDL, UECM

    table, frame = _example("sensor", fast)
    got = table.explain("signal", using=["vibration"], sorted_by="time", rows_back=2, show="long run").as_pandas()
    fit = UECM.from_ardl(ARDL(frame["signal"].reset_index(drop=True), 2,
                              frame[["vibration"]].reset_index(drop=True), 2)).fit()
    relation = got.iloc[:3]
    assert relation["term"].tolist() == ["const (long-run relation)", "signal (long-run relation)",
                                         "vibration (long-run relation)"]
    assert relation["estimate"].tolist() == pytest.approx(fit.ci_params.tolist(), rel=1e-10)
    assert relation["p-value"].tolist() == pytest.approx(fit.ci_pvalues.tolist(), rel=1e-8, nan_ok=True)
    bounds = fit.bounds_test(case=3)
    assert got["statistic"].tolist()[3:] == pytest.approx([bounds.statistic] * 2, rel=1e-10)
    assert got["p-value"].tolist()[3:] == pytest.approx([bounds.pvalue["lower"], bounds.pvalue["upper"]], rel=1e-8)
    out = capsys.readouterr().out
    assert f'In the long run "signal" moves by {_shown(-fit.ci_params["vibration"])} for each 1 of "vibration"' in out


def test_3_6_ardl_equals_r_lm_on_the_lagged_columns(needs_r):
    from simplydata._r import r_call

    table, frame = _example("sensor")
    with sdata.hide_answer_lines():
        got = table.explain("signal", using=["vibration"], sorted_by="time", rows_back=2).as_pandas()
    r = r_call("n <- length(y); i <- 3:n; m <- lm(y[i] ~ y[i - 1] + y[i - 2] + x[i] + x[i - 1] + x[i - 2]); "
               "list(b = unname(coef(m)), se = unname(sqrt(diag(vcov(m)))))",
               y=frame["signal"].to_numpy(float), x=frame["vibration"].to_numpy(float))
    assert got["estimate"].tolist() == pytest.approx(np.asarray(r["b"], dtype=float).tolist(), rel=1e-9)
    assert got["standard error"].tolist() == pytest.approx(np.asarray(r["se"], dtype=float).tolist(), rel=1e-9)


def test_3_6_options_are_checked():
    table, _ = _example("sensor")
    with pytest.raises(SimplydataError, match="give both"):
        table.explain("signal", using=["vibration"], sorted_by="time")
    with pytest.raises(SimplydataError, match="leave out weights="):
        table.explain("signal", using=["vibration"], sorted_by="time", rows_back=2, weights="vibration")
    with pytest.raises(SimplydataError, match='show= is "long run"'):
        table.explain("signal", using=["vibration"], sorted_by="time", rows_back=2, show="how well it fits")
    with pytest.raises(SimplydataError, match='goes with robust_errors="in time order"'):
        table.explain("signal", using=["vibration"], rows_back=2)


def test_3_7_weight_of_each_row_and_convolve_row_weights_each_do_their_own_job():
    """weight_of_each_row= weighs table rows in the rolling slope; grid.convolve_with(row_weights=) is untouched."""
    import inspect

    from simplydata.numbers.numbers import NumberGrid
    from simplydata.table import Table

    assert "weight_of_each_row" in inspect.signature(Table.add_rolling_column).parameters
    assert "row_weights" not in inspect.signature(Table.add_rolling_column).parameters
    assert "row_weights" in inspect.signature(NumberGrid.convolve_with).parameters
    table, _ = _example("shop")
    with pytest.raises(SimplydataError, match='weight_of_each_row= goes with show="slope"'):
        table.add_rolling_column("b", from_column="sales", window=3, weight_of_each_row="customers")


def test_a_table_bound_p_value_is_written_as_a_plain_decimal():
    """Chapter 18 of the statistics book: the Zivot-Andrews printout read "p below 1e-05"."""
    from simplydata.table.time_series import _p_bounded

    assert _p_bounded(1e-05, "below") == "p below 0.00001"
    assert _p_bounded(0.01, "below") == "p below 0.01"
    assert _p_bounded(0.1, "above") == "p above 0.1"
    assert _p_bounded(0.99, "above") == "p above 0.99"


def test_3_6_rows_back_automatic_says_when_the_choice_is_the_largest_searched(capsys):
    """Chapter 18 review: on a slow 12.42-hour cycle AIC chose 17 rows back, the top of its search, and the printout
    did not say so. The table is the old made-up fjord logger (a line, a shared tide and noise), made here."""
    from statsmodels.tsa.ardl import ardl_select_order

    rng = np.random.default_rng(20261127)
    hours = np.arange(432) / 6
    tide = np.sin(2 * np.pi * hours / 12.42)
    temperature = np.round(8.4 + 0.02 * hours + 0.35 * tide + rng.normal(0, 0.05, 432), 2)
    oxygen = np.round(9.1 - 0.15 * tide - 0.003 * hours + rng.normal(0, 0.04, 432), 2)
    table = sdata.table({"t": list(range(432)), "temperature": temperature.tolist(), "oxygen": oxygen.tolist()})
    capsys.readouterr()
    table.explain("oxygen", using=["temperature"], sorted_by="t", rows_back="automatic")
    out = capsys.readouterr().out
    found = ardl_select_order(pd.Series(oxygen), 17, pd.DataFrame({"temperature": temperature}), 17, ic="aic")
    assert max(found.dl_lags["temperature"]) == 17  # statsmodels' own choice is the top of the range
    assert "of \"temperature\" (statsmodels ardl_select_order(ic=\"aic\"), up to 17 rows back)" in out
    assert ("17 is the most it searched, so the best may lie further back; give rows_back= yourself to check "
            "more.") in out
    table.explain("oxygen", using=["temperature"], sorted_by="t", rows_back=2)
    assert "the most it searched" not in capsys.readouterr().out
