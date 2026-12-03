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
def test_3_7_row_weights_is_statsmodels_rolling_wls(fast):
    import statsmodels.api as sm
    from statsmodels.regression.rolling import RollingWLS

    table, frame = _example("sensor", fast)
    weights = frame["vibration"].abs().to_numpy(float) + 1
    table = sdata.table(frame.assign(w=weights), fast=fast)
    got = table.add_rolling_column("b", from_column="signal", with_column="vibration", window=50, show="slope",
                                   row_weights="w").as_pandas()["b"].to_numpy(float)
    want = RollingWLS(frame["signal"].to_numpy(float), sm.add_constant(frame["vibration"].to_numpy(float)),
                      window=50, weights=weights).fit().params[:, 1]
    assert got == pytest.approx(want, rel=1e-12, nan_ok=True)
    shop, raw = _example("shop", fast)
    mine = shop.add_rolling_column("b", from_column="sales", with_column="customers", window=10, show="slope",
                                   row_weights="customers").as_pandas()["b"].to_numpy(float)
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
    with pytest.raises(SimplydataError, match='row_weights= goes with show="slope"'):
        table.add_rolling_column("b", from_column="sales", window=3, row_weights="customers")
    with pytest.raises(SimplydataError, match="needs window= a whole number of rows, at least 2"):
        table.add_rolling_column("b", from_column="sales", with_column="customers", window="7 days", show="slope",
                                 sorted_by="date")
    with pytest.raises(SimplydataError, match="leave out centre="):
        table.add_rolling_column("b", from_column="sales", with_column="customers", window=5, show="slope",
                                 centre=True)
    with pytest.raises(SimplydataError, match='show="slope" needs from_column= two column names'):
        table.add_rolling_column("b", from_column="sales", window=5, show="slope")

