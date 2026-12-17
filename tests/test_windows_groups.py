"""Batch 30 (approved by Manish 2026-11-28): the pandas and Polars completion for windows and groups (W1-W9). Each
word, option and value is checked against pandas' and Polars' own answers, on both table engines."""

from __future__ import annotations

import numpy as np
import pandas as pd
import polars as pl
import pytest

import simplydata as sdata
from simplydata import SimplydataError

ENGINES = [False, True]  # pandas, then Polars (fast=True)


def _values(table, column):
    return np.array([np.nan if v is None else v for v in table.get_column(column).as_numpy().tolist()], dtype=float)


def _same(got, want, tol=1e-9):
    np.testing.assert_allclose(np.asarray(got, dtype=float), np.asarray(want, dtype=float), rtol=tol, atol=1e-12,
                               equal_nan=True)


def _series():
    return pd.DataFrame({"g": ["a", "a", "a", "a", "a", "b", "b", "b", "b", "b"],
                         "t": [5, 1, 3, 2, 4, 2, 1, 5, 3, 4],
                         "x": [4.0, 1.0, np.nan, 2.0, 7.0, 3.0, 3.0, 8.0, 1.0, 6.0],
                         "y": [1.0, 2.0, 5.0, 3.0, 2.0, 9.0, 4.0, 1.0, 6.0, 2.0]})


def _by_group(df, f):
    """f(one group's rows, in order of t) -> values; put back in the table's own row order."""
    out = pd.Series(np.nan, index=df.index)
    for _, part in df.groupby("g"):
        part = part.sort_values("t")
        out[part.index] = np.asarray(f(part), dtype=float)
    return out.to_numpy()


# ---------------------------------------------------------------- W1: the summaries of the rows so far
EXPANDING = {"median": "median", "standard deviation": "std", "variance": "var", "skewness": "skew",
             "kurtosis": "kurt", "standard error": "sem", "count of different values": "nunique", "rank": "rank",
             "first": "first", "last": "last"}


@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("show", list(EXPANDING))
def test_running_shows_are_pandas_expanding(fast, show, capsys):
    df = _series()
    table = sdata.table(df, fast=fast).add_running_column("so_far", from_column="x", show=show, for_each_group_in="g",
                                                         sorted_by="t")
    want = _by_group(df, lambda p: getattr(p["x"].expanding(), EXPANDING[show])().where(p["x"].notna()))
    _same(_values(table, "so_far"), want)
    assert "from the first row up to this one (separately for each g), in order of t." in capsys.readouterr().out


@pytest.mark.parametrize("fast", ENGINES)
def test_running_percentile_correlation_and_polars_cumulative_eval(fast):
    df = _series()
    table = sdata.table(df, fast=fast)
    table.add_running_column("p90", from_column="y", show="percentile", percent=90, sorted_by="t")
    order = df.sort_values("t", kind="stable")
    want = pd.Series(order["y"].expanding().quantile(0.9).to_numpy(), index=order.index).sort_index()
    _same(_values(table, "p90"), want)
    # Polars' own answer: cumulative_eval of the quantile on the rows so far
    polars = pl.from_pandas(order).select(pl.col("y").cumulative_eval(pl.element().quantile(0.9, "linear")))["y"]
    _same(np.sort(_values(table, "p90")), np.sort(polars.to_numpy()))
    table.add_running_column("link", from_column="x", with_column="y", show="correlation", for_each_group_in="g",
                             sorted_by="t")
    want = _by_group(df, lambda p: p["x"].expanding().corr(p["y"]).where(p["x"].notna()))
    _same(_values(table, "link"), want)
    table.add_running_column("spread", from_column="y", show="standard deviation")
    _same(_values(table, "spread"), pl.from_pandas(df).select(pl.col("y").cumulative_eval(pl.element().std()))["y"])


def test_running_new_shows_refuse_wrong_input(marks=None):
    table = sdata.table(_series())
    with pytest.raises(SimplydataError, match="percent= from 0 to 100"):
        table.add_running_column("p", from_column="x", show="percentile")
    with pytest.raises(SimplydataError, match="with_column= goes with"):
        table.add_running_column("p", from_column="x", show="median", with_column="y")
    with pytest.raises(SimplydataError, match="from_column= and with_column="):
        table.add_running_column("p", from_column="x", show="covariance")
    with pytest.raises(SimplydataError, match="show="):
        table.add_running_column("p", from_column="x", show="middle")


# ---------------------------------------------------------------- W2: your own function on the window
def _range(values):
    return max(values) - min(values)


@pytest.mark.parametrize("fast", ENGINES)
def test_by_running_on_rolling_and_running_matches_pandas_apply_and_polars_rolling_map(fast, capsys):
    df = _series().assign(x=[4.0, 1.0, 9.0, 2.0, 7.0, 3.0, 3.0, 8.0, 1.0, 6.0])
    table = sdata.table(df, fast=fast)
    table.add_rolling_column("range_3", from_column="x", window=3, by_running=_range)
    want = df["x"].rolling(3).apply(lambda a: a.max() - a.min(), raw=True)
    _same(_values(table, "range_3"), want)
    polars = pl.from_pandas(df).select(pl.col("x").rolling_map(lambda s: s.max() - s.min(), window_size=3))["x"]
    _same(_values(table, "range_3"), polars.to_numpy())
    assert 'Each "range_3" is the _range(values) of x in this row and the 2 rows before it' in capsys.readouterr().out
    table.add_running_column("range_so_far", from_column="x", by_running=_range, for_each_group_in="g", sorted_by="t")
    want = _by_group(df, lambda p: p["x"].expanding().apply(lambda a: a.max() - a.min(), raw=True))
    _same(_values(table, "range_so_far"), want)
    first = pl.from_pandas(df.sort_values("t")[df.sort_values("t")["g"] == "a"])
    polars = first.select(pl.col("x").cumulative_eval(pl.element().max() - pl.element().min()))["x"].to_numpy()
    got = [v for v, g, t in sorted(zip(_values(table, "range_so_far"), df["g"], df["t"]), key=lambda r: r[2])
           if g == "a"]
    _same(got, polars)


@pytest.mark.parametrize("fast", ENGINES)
def test_by_running_leaves_empty_cells_out_and_refuses_wrong_functions(fast):
    df = pd.DataFrame({"x": [1.0, np.nan, 5.0, 2.0]})
    table = sdata.table(df, fast=fast)
    seen = []
    table.add_running_column("n", from_column="x", by_running=lambda v: seen.append(list(v)) or len(v))
    assert [1.0, 5.0, 2.0] in seen and all(v == v for s in seen for v in s)  # no empty cell reaches the function
    _same(_values(table, "n"), [1, np.nan, 2, 3])  # the row of an empty cell stays empty
    table.add_rolling_column("m", from_column="x", window=2, needs_at_least=1, by_running=lambda v: max(v))
    _same(_values(table, "m"), df["x"].rolling(2, min_periods=1).max())
    with pytest.raises(SimplydataError, match="one number for each window"):
        table.add_rolling_column("w", from_column="x", window=2, by_running=lambda v: "high")
    with pytest.raises(SimplydataError, match="stopped on the values"):
        table.add_rolling_column("w", from_column="x", window=2, by_running=lambda v: 1 / 0)
    with pytest.raises(SimplydataError, match="the function itself"):
        table.add_running_column("w", from_column="x", by_running="max")
    with pytest.raises(SimplydataError, match="Give show= or by_running=, not both"):
        table.add_rolling_column("w", from_column="x", show="total", by_running=max)


# ---------------------------------------------------------------- W3: rank, first, last ... of each window
ROLLING = {"first": "first", "last": "last", "count of different values": "nunique", "rank": "rank",
           "standard error": "sem"}


@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("show", list(ROLLING))
def test_rolling_shows_are_pandas_rolling(fast, show):
    df = _series()
    table = sdata.table(df, fast=fast).add_rolling_column("w", from_column="y", window=3, show=show,
                                                         for_each_group_in="g", sorted_by="t")
    _same(_values(table, "w"), _by_group(df, lambda p: getattr(p["y"].rolling(3), ROLLING[show])()))


@pytest.mark.parametrize("fast", ENGINES)
def test_rolling_rank_matches_polars_rolling_rank_and_rank_by(fast, capsys):
    shop = sdata.get_example("shop").as_pandas()
    table = sdata.table(shop, fast=fast)
    table.add_rolling_column("rank_3", from_column="sales", window=3, show="rank", for_each_group_in="shop",
                             sorted_by="date")
    polars = pl.from_pandas(shop).with_columns(
        pl.col("sales").cast(pl.Float64).rolling_rank(3).over("shop", order_by="date").alias("r"))["r"]
    _same(_values(table, "rank_3"), polars.to_numpy())
    table.add_rolling_column("rank_in_week", from_column="sales", window="7 days", show="rank", sorted_by="date",
                             for_each_group_in="shop")
    by = pl.from_pandas(shop).with_columns(pl.col("date").cast(pl.Datetime("us"))).with_columns(
        pl.col("sales").cast(pl.Float64).rolling_rank_by("date", window_size="7d").over("shop").alias("r"))["r"]
    _same(_values(table, "rank_in_week"), by.to_numpy())
    assert 'is the place (rank) of sales in the 7 days up to and including' in capsys.readouterr().out


# ---------------------------------------------------------------- W4: a weighted window
@pytest.mark.parametrize("fast", ENGINES)
def test_window_shape_is_pandas_win_type_and_polars_weights(fast, capsys):
    from scipy.signal import get_window

    df = sdata.get_example("shop").as_pandas()
    table = sdata.table(df, fast=fast)
    table.add_rolling_column("smooth", from_column="sales", window=5, window_shape="hann")
    _same(_values(table, "smooth"), df["sales"].astype(float).rolling(5, win_type="hann").mean())
    weights = list(get_window("hann", 5, fftbins=False))
    polars = pl.Series(df["sales"].astype(float).to_numpy()).rolling_mean(5, weights=weights)
    _same(_values(table, "smooth"), polars.to_numpy())
    assert "weighted by a hann window (pandas rolling(win_type=))" in capsys.readouterr().out
    table.add_rolling_column("tri", from_column="sales", window=5, window_shape="triangle", show="total")
    _same(_values(table, "tri"), df["sales"].astype(float).rolling(5, win_type="triang").sum())
    table.add_rolling_column("g", from_column="sales", window=5, window_shape=("gaussian", 2),
                             show="standard deviation", centre=True)
    _same(_values(table, "g"), df["sales"].astype(float).rolling(5, win_type="gaussian", center=True).std(std=2))
    with pytest.raises(SimplydataError, match="takes 1 number"):
        table.add_rolling_column("bad", from_column="sales", window=5, window_shape="gaussian")
    with pytest.raises(SimplydataError, match="does not know the window"):
        table.add_rolling_column("bad", from_column="sales", window=5, window_shape="square-ish")
    with pytest.raises(SimplydataError, match='window_shape= goes with show="average"'):
        table.add_rolling_column("bad", from_column="sales", window=5, window_shape="hann", show="median")


# ---------------------------------------------------------------- W5: exponential weights
@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("start", [True, False])
@pytest.mark.parametrize("empty", ["keep", "leave out"])
def test_exponential_spread_is_pandas_ewm_and_polars_ewm_std_for_both_settings(fast, start, empty, capsys):
    df = pd.DataFrame({"x": [1.0, 2.0, np.nan, 4.0, 5.0, 3.0, 8.0]})
    table = sdata.table(df, fast=fast)
    table.add_rolling_column("sd", from_column="x", weights="exponential", alpha=0.3, show="standard deviation",
                             start_from_first_value=start, empty_cells=empty)
    pandas_way = df["x"].ewm(alpha=0.3, adjust=not start, ignore_na=empty == "leave out").std()
    polars_way = pl.from_pandas(df)["x"].ewm_std(alpha=0.3, adjust=not start, ignore_nulls=empty == "leave out")
    _same(_values(table, "sd"), polars_way.to_numpy())
    _same(_values(table, "sd"), pandas_way.where(df["x"].notna()))  # pandas carries a value into the empty row
    table.add_rolling_column("var", from_column="x", weights="exponential", half_life=2, show="variance",
                             start_from_first_value=start, empty_cells=empty)
    _same(_values(table, "var"), df["x"].ewm(halflife=2, adjust=not start, ignore_na=empty == "leave out").var()
          .where(df["x"].notna()))
    out = capsys.readouterr().out
    assert ("starting from the first value (pandas adjust=False)" if start else
            "the weights starting afresh at each row (pandas adjust=True)") in out


def test_the_default_starts_from_the_first_value_as_add_smoothed_column(capsys):
    import inspect

    table = sdata.get_example("shop")
    assert inspect.signature(type(table).add_rolling_column).parameters["start_from_first_value"].default is True
    df = table.as_pandas()
    table.add_rolling_column("sd", from_column="sales", weights="exponential", span=5, show="standard deviation")
    filled = df["sales"].notna()  # the row of an empty cell stays empty
    _same(_values(table, "sd"), df["sales"].astype(float).ewm(span=5, adjust=False).std().where(filled))
    # the smoothed average of the same weights is add_smoothed_column's (pandas ewm(adjust=False).mean())
    table.remove_rows_with_empty_cells_in("sales")
    table.add_smoothed_column("avg", from_column="sales", test_method="exponential", span=5)
    _same(_values(table, "avg"), df["sales"].dropna().astype(float).ewm(span=5, adjust=False).mean())


@pytest.mark.parametrize("fast", ENGINES)
def test_exponential_total_correlation_and_time_half_life(fast):
    df = sdata.get_example("shop").as_pandas()
    table = sdata.table(df, fast=fast)
    table.add_rolling_column("total", from_column="sales", weights="exponential", alpha=0.2, show="total",
                             start_from_first_value=False, for_each_group_in="shop", sorted_by="date")
    want = pl.from_pandas(df).with_columns(pl.col("sales").cast(pl.Float64).ewm_sum(alpha=0.2)
                                           .over("shop", order_by="date").alias("t"))["t"]
    _same(_values(table, "total"), want.to_numpy())
    table.add_rolling_column("link", from_column="sales", with_column="customers", weights="exponential", span=10,
                             show="correlation", needs_at_least=3)
    pandas_way = df["sales"].astype(float).ewm(span=10, adjust=False, min_periods=3).corr(df["customers"])
    _same(_values(table, "link"), pandas_way.where(df["customers"].notna() & df["sales"].notna()))
    table.add_rolling_column("by_time", from_column="sales", weights="exponential", half_life="2 days", show="total",
                             sorted_by="date", for_each_group_in="shop")
    want = pl.from_pandas(df).with_columns(pl.col("date").cast(pl.Datetime("us"))).sort("date").with_columns(
        pl.col("sales").cast(pl.Float64).ewm_sum_by("date", half_life="2d").over("shop").alias("t"))
    pandas_order = df.assign(row=range(len(df))).sort_values("date", kind="stable")["row"].to_numpy()
    got = _values(table, "by_time")[pandas_order]
    _same(got, want["t"].to_numpy())


def test_exponential_refuses_wrong_input():
    table = sdata.get_example("shop")
    with pytest.raises(SimplydataError, match="add_smoothed_column"):
        table.add_rolling_column("a", from_column="sales", weights="exponential", alpha=0.3)
    with pytest.raises(SimplydataError, match="one of half_life=, span= or alpha="):
        table.add_rolling_column("a", from_column="sales", weights="exponential", show="variance")
    # review of batch 30: the total has one rule (adjust=True), so the default no longer fails; a wrong value does
    with pytest.raises(SimplydataError, match="start_from_first_value= should be True or False"):
        table.add_rolling_column("a", from_column="sales", weights="exponential", alpha=0.3, show="total",
                                 start_from_first_value="yes")
    with pytest.raises(SimplydataError, match='goes with weights="exponential"'):
        table.add_rolling_column("a", from_column="sales", half_life=3)
    with pytest.raises(SimplydataError, match='empty_cells= with weights="exponential"'):
        table.add_rolling_column("a", from_column="sales", weights="exponential", alpha=0.3, show="variance",
                                 empty_cells="skip")
    with pytest.raises(SimplydataError, match='works with show="total" only'):
        table.add_rolling_column("a", from_column="sales", weights="exponential", half_life="2 days",
                                 show="variance", sorted_by="date")
    with pytest.raises(SimplydataError, match="window= does not go with"):
        table.add_rolling_column("a", from_column="sales", weights="exponential", alpha=0.3, show="variance", window=5)


# ---------------------------------------------------------------- needs_at_least=
@pytest.mark.parametrize("fast", ENGINES)
def test_needs_at_least_is_min_periods_and_min_samples(fast):
    df = pd.DataFrame({"x": [1.0, np.nan, 3.0, 4.0, np.nan, 6.0, 7.0]})
    table = sdata.table(df, fast=fast)
    table.add_rolling_column("avg", from_column="x", window=3, needs_at_least=2)
    _same(_values(table, "avg"), df["x"].rolling(3, min_periods=2).mean())
    _same(_values(table, "avg"), pl.from_pandas(df)["x"].rolling_mean(3, min_samples=2).to_numpy())
    table.add_rolling_column("med", from_column="x", window=3, needs_at_least=1, show="median")
    _same(_values(table, "med"), pl.from_pandas(df)["x"].rolling_median(3, min_samples=1).to_numpy())
    with pytest.raises(SimplydataError, match="more than the window"):
        table.add_rolling_column("bad", from_column="x", window=3, needs_at_least=4)
    with pytest.raises(SimplydataError, match="needs_at_least= is the fewest"):
        table.add_rolling_column("bad", from_column="x", window=3, needs_at_least=0)


# ---------------------------------------------------------------- W6: every= on add_column, with_the="nearest"
@pytest.mark.parametrize("fast", ENGINES)
def test_add_column_every_month_is_pandas_resample_transform(fast, capsys):
    df = sdata.get_example("shop").as_pandas()
    table = sdata.table(df, fast=fast)
    table.add_column("share", "sales / total(sales) * 100", for_each_group_in="date", every="month")
    month_total = df.resample("MS", on="date")["sales"].transform("sum").reindex(df.index)
    _same(_values(table, "share"), df["sales"] / month_total * 100)
    polars = pl.from_pandas(df).with_columns(
        (pl.col("sales") / pl.col("sales").sum().over(pl.col("date").dt.truncate("1mo")) * 100).alias("s"))["s"]
    _same(_values(table, "share"), polars.to_numpy())
    assert table.get_column_names() == ["date", "shop", "sales", "customers", "share"]
    table.add_column("vs_shop_week", "sales - average(sales)", for_each_group_in=["shop", "date"], every="week")
    want = df.groupby(["shop", pd.Grouper(key="date", freq="W")])["sales"].transform("mean").reindex(df.index)
    _same(_values(table, "vs_shop_week"), df["sales"] - want)
    with pytest.raises(SimplydataError, match="column of dates in for_each_group_in="):
        table.add_column("x", "sales - average(sales)", for_each_group_in="shop", every="month")
    with pytest.raises(SimplydataError, match="every= goes with a formula"):
        table.add_column("x", value=1, every="month")


@pytest.mark.parametrize("fast", ENGINES)
def test_add_missing_dates_with_the_nearest_is_pandas_resample_nearest(fast, capsys):
    df = pd.DataFrame({"date": pd.to_datetime(["2024-01-01", "2024-01-04", "2024-01-08", "2024-01-01",
                                               "2024-01-03"]),
                       "site": ["a", "a", "a", "b", "b"], "level": [1.0, 4.0, 8.0, 10.0, 30.0], "n": [1, 2, 3, 4, 5]})
    table = sdata.table(df, fast=fast)
    table.add_missing_dates("date", every="day", for_each_group_in="site", with_the="nearest")
    want = pd.concat([part.set_index("date")[["level", "n"]].resample("D").nearest().reset_index().assign(site=site)
                      for site, part in df.groupby("site")], ignore_index=True)
    got = table.as_pandas()
    assert list(got["site"]) == list(want["site"])
    _same(got["level"], want["level"])
    assert list(got["n"]) == list(want["n"])
    assert "the other cells of each new row are those of the nearest date of its group" in capsys.readouterr().out
    with pytest.raises(SimplydataError, match='with_the= on add_missing_dates is "nearest"'):
        sdata.table(df, fast=fast).add_missing_dates("date", every="day", with_the="line between neighbours")


# ---------------------------------------------------------------- W7: your own function on each group
def _best_two(rows):
    return rows.keep_biggest_rows(2, by="marks")


@pytest.mark.parametrize("fast", ENGINES)
def test_run_on_each_group_matches_pandas_apply_and_polars_map_groups(fast, capsys):
    df = sdata.get_example("marks").as_pandas()
    table = sdata.table(df, fast=fast)
    best = table.run_on_each_group(_best_two, for_each_group_in="class")
    pandas_way = (df.groupby("class")[[c for c in df.columns if c != "class"]]
                  .apply(lambda g: g.nlargest(2, "marks")).reset_index(level=0))
    got = best.as_pandas()
    assert list(got.columns) == ["class"] + [c for c in df.columns if c != "class"]
    assert list(got["class"]) == list(pandas_way["class"])
    assert sorted(got["marks"].tolist()) == sorted(pandas_way["marks"].tolist())
    polars_way = pl.from_pandas(df).group_by("class").map_groups(lambda g: g.top_k(2, by="marks")).sort("class")
    assert sorted(got["marks"].tolist()) == sorted(polars_way["marks"].to_list())
    out = capsys.readouterr().out
    assert table.count_rows() == len(df)  # the table itself does not change
    # one sentence: the words inside the function do not print once for each group
    assert out.strip().splitlines() == [f"Ran _best_two() on each of the {df['class'].nunique()} groups of class and "
                                        f"joined the answers: {len(got)} rows in a new table (the table itself did "
                                        "not change)."]


@pytest.mark.parametrize("fast", ENGINES)
def test_run_on_each_group_takes_a_value_or_a_dictionary(fast):
    df = sdata.get_example("marks").as_pandas()
    table = sdata.table(df, fast=fast)

    def spread(rows):
        return rows.find_biggest_of("marks") - rows.find_smallest_of("marks")

    one = table.run_on_each_group(spread, for_each_group_in="class").as_pandas()
    want = df.groupby("class")["marks"].apply(lambda m: m.max() - m.min())
    assert list(one["class"]) == list(want.index) and list(one["spread"]) == list(want)
    two = table.run_on_each_group(lambda rows: {"n": rows.count_rows(), "top": rows.find_biggest_of("marks")},
                                  for_each_group_in="class").as_pandas()
    assert list(two.columns) == ["class", "n", "top"]
    assert list(two["n"]) == list(df.groupby("class").size())
    with pytest.raises(SimplydataError, match="needs for_each_group_in="):
        table.run_on_each_group(spread)
    with pytest.raises(SimplydataError, match="a simplydata table, a dictionary or one value"):
        table.run_on_each_group(lambda rows: [1, 2], for_each_group_in="class")
    with pytest.raises(SimplydataError, match="stopped on the group"):
        table.run_on_each_group(lambda rows: 1 / 0, for_each_group_in="class")


# ---------------------------------------------------------------- W8: a running summary across columns
@pytest.mark.parametrize("fast", ENGINES)
def test_running_across_columns_is_pandas_cumsum_axis_1_and_polars_cum_sum_horizontal(fast, capsys):
    df = pd.DataFrame({"name": ["a", "b", "c"], "q1": [1, 8, 3], "q2": [4, 5, 2], "q3": [2, 1, 6]})
    table = sdata.table(df, fast=fast)
    table.add_running_column("so_far", across=["q1", "q2", "q3"], show="total")
    polars = pl.from_pandas(df).select(pl.cum_sum_horizontal("q1", "q2", "q3")).unnest("cum_sum")
    for q in ("q1", "q2", "q3"):
        assert table.get_column(f"so_far_{q}").as_numpy().tolist() == polars[q].to_list()
        assert table.get_column(f"so_far_{q}").as_numpy().tolist() == df[["q1", "q2", "q3"]].cumsum(axis=1)[q].tolist()
    assert 'Added "so_far_q1", "so_far_q2", "so_far_q3"' in capsys.readouterr().out
    table.add_running_column("top", across=["q1", "q2", "q3"], show="biggest")
    assert table.get_column("top_q3").as_numpy().tolist() == df[["q1", "q2", "q3"]].cummax(axis=1)["q3"].tolist()
    gaps = sdata.table(pd.DataFrame({"q1": [1.0, np.nan], "q2": [np.nan, 5.0], "q3": [1.0, 1.0]}), fast=fast)
    gaps.add_running_column("t", across=["q1", "q2", "q3"], show="product")
    want = pd.DataFrame({"q1": [1.0, np.nan], "q2": [np.nan, 5.0], "q3": [1.0, 1.0]}).cumprod(axis=1)
    _same(_values(gaps, "t_q3"), want["q3"])
    _same(_values(gaps, "t_q2"), want["q2"])
    with pytest.raises(SimplydataError, match="two or more column names"):
        table.add_running_column("x", across=["q1"])
    with pytest.raises(SimplydataError, match="leave out from_column="):
        table.add_running_column("x", from_column="q1", across=["q1", "q2"])
    with pytest.raises(SimplydataError, match="already a column"):
        table.add_running_column("so_far", across=["q1", "q2", "q3"])


# ---------------------------------------------------------------- W9: the value above inside each group
@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("choice, pandas_way, polars_way", [("value above", "ffill", "forward_fill"),
                                                            ("value below", "bfill", "backward_fill")])
def test_fill_value_above_in_each_group_is_pandas_groupby_ffill(fast, choice, pandas_way, polars_way, capsys):
    df = pd.DataFrame({"shop": ["n", "s", "n", "s", "n", "s", "n"], "day": [3, 1, 1, 2, 2, 3, 4],
                       "price": [np.nan, 5.0, 1.0, np.nan, np.nan, np.nan, 7.0]})
    table = sdata.table(df, fast=fast)
    table.fill_empty_cells_in("price", with_the=choice, sorted_by="day", for_each_group_in="shop")
    ordered = df.sort_values("day", kind="stable")
    want = getattr(ordered.groupby("shop")["price"], pandas_way)().sort_index()
    _same(_values(table, "price"), want)
    polars = (pl.from_pandas(df).with_row_index("row").sort("day")
              .with_columns(getattr(pl.col("price"), polars_way)().over("shop")).sort("row"))["price"]
    _same(_values(table, "price"), polars.to_numpy())
    assert list(table.get_column("day")) == list(df["day"])  # the rows keep their place
    assert f"with the {choice} in order of day, for each shop on its own." in capsys.readouterr().out


def test_fill_value_above_in_groups_is_new_and_other_choices_still_refuse_groups():
    table = sdata.get_example("shop")
    assert np.isnan(_values(table, "customers")).sum() == 5
    table.fill_empty_cells_in("customers", with_the="value above", sorted_by="date", for_each_group_in="shop")
    assert np.isnan(_values(table, "customers")).sum() == 0
    # group median fill approved by Manish 2026-11-30: each gap takes its group's median, as pandas
    # groupby().transform("median")
    fresh = sdata.get_example("shop")
    df = fresh.as_pandas()
    fresh.fill_empty_cells_in("customers", with_the="median", for_each_group_in="shop")
    want = df["customers"].fillna(df.groupby("shop", dropna=False)["customers"].transform("median"))
    _same(_values(fresh, "customers"), want.to_numpy())
    with pytest.raises(SimplydataError, match='and with with_the="value above" or "value below"'):
        table.fill_empty_cells_in("customers", with_the="median", sorted_by="date", for_each_group_in="shop")


def test_the_groupby_ffill_pointer_runs_and_matches_pandas(capsys):
    """help("groupby.ffill") pointed to the hand-over until batch 30; its pointer now names a call that runs."""
    import re

    sdata.help("groupby.ffill")
    out = " ".join(capsys.readouterr().out.split())
    call = re.search(r'(table\.fill_empty_cells_in\("price", with_the="value above", sorted_by="date", '
                     r'for_each_group_in="shop"\))', out).group(1)
    df = pd.DataFrame({"date": pd.to_datetime(["2026-01-03", "2026-01-01", "2026-01-02", "2026-01-01",
                                               "2026-01-02"]),
                       "shop": ["n", "n", "n", "s", "s"], "price": [np.nan, 2.0, np.nan, 5.0, np.nan]})
    for fast in ENGINES:
        table = sdata.table(df, fast=fast)
        eval(call, {"table": table})
        ordered = df.sort_values("date", kind="stable")
        _same(_values(table, "price"), ordered.groupby("shop")["price"].ffill().sort_index())


def test_add_missing_dates_refuses_a_table_without_rows():
    df = pd.DataFrame({"date": pd.to_datetime([]), "level": []})
    with pytest.raises(SimplydataError, match="has none"):
        sdata.table(df).add_missing_dates("date", every="day")


# ---------------------------------------------------------------- review of batch 30: regression tests
@pytest.mark.parametrize("fast", ENGINES)
def test_rank_with_centre_ranks_this_rows_value_as_polars_rolling_rank_center(fast):
    df = pd.DataFrame({"x": [5.0, 1.0, 9.0, 2.0, 8.0, 3.0, 7.0]})
    table = sdata.table(df, fast=fast).add_rolling_column("r", from_column="x", window=3, show="rank", centre=True)
    want = pl.Series([5.0, 1.0, 9.0, 2.0, 8.0, 3.0, 7.0]).rolling_rank(3, center=True)
    _same(_values(table, "r"), want.to_numpy())
    _same(_values(table, "r"), [np.nan, 1, 3, 1, 3, 1, np.nan])  # the middle value of each window, ranked


@pytest.mark.parametrize("fast", ENGINES)
def test_exponential_total_has_one_rule_and_the_default_works(fast, capsys):
    df = pd.DataFrame({"x": [1.0, 2.0, 4.0, 3.0, 5.0]})
    table = sdata.table(df, fast=fast)
    table.add_rolling_column("a", from_column="x", weights="exponential", alpha=0.5, show="total")
    table.add_rolling_column("b", from_column="x", weights="exponential", alpha=0.5, show="total",
                             start_from_first_value=False)
    want = df["x"].ewm(alpha=0.5, adjust=True).sum()
    _same(_values(table, "a"), want)
    _same(_values(table, "b"), want)
    _same(_values(table, "a"), pl.Series(df["x"].tolist()).ewm_sum(alpha=0.5).to_numpy())
    out = capsys.readouterr().out
    assert out.count("the weights start afresh: pandas ewm().sum() and Polars ewm_sum, adjust=True") == 2
    assert "starting from the first value" not in out


@pytest.mark.parametrize("fast", ENGINES)
def test_run_on_each_group_finds_the_kinds_once_on_both_engines(fast):
    df = pd.DataFrame({"g": ["a", "b", "c", "a", "b"], "x": [1.0, 2.0, 3.0, 4.0, 5.0]})

    def two_or_nothing(rows):
        return None if rows.count_rows() == 1 else 2.0

    got = sdata.table(df, fast=fast).run_on_each_group(two_or_nothing, for_each_group_in="g")
    assert got._frame.schema["two_or_nothing"].is_float()
    assert [None if v != v else v for v in got.get_column("two_or_nothing").as_numpy().tolist()] == [2.0, 2.0, None]


@pytest.mark.parametrize("fast", ENGINES)
def test_run_on_each_group_shows_your_own_prints_and_takes_numpy_values(fast, capsys):
    df = pd.DataFrame({"g": ["a", "b", "a"], "x": [1.0, 2.0, 3.0]})

    def noisy(rows):
        print("MY OWN LINE", rows.count_rows())
        return np.bool_(rows.count_rows() > 1)

    got = sdata.table(df, fast=fast).run_on_each_group(noisy, for_each_group_in="g")
    out = capsys.readouterr().out
    assert "MY OWN LINE 2" in out and "MY OWN LINE 1" in out
    assert "The table has" not in out  # count_rows' own sentence stays quiet
    assert got.get_column("noisy") == [True, False]


@pytest.mark.parametrize("fast", ENGINES)
def test_nearest_dates_with_an_empty_group(fast, capsys):
    df = pd.DataFrame({"st": [1.0, 1.0, np.nan, np.nan],
                       "date": pd.to_datetime(["2024-01-01", "2024-01-03", "2024-01-01", "2024-01-03"]),
                       "v": [1.0, 3.0, 10.0, 30.0]})
    table = sdata.table(df, fast=fast).add_missing_dates("date", every="day", for_each_group_in="st",
                                                         with_the="nearest")
    assert table.count_rows() == 6
    assert sorted(_values(table, "v").tolist()) == [1.0, 3.0, 3.0, 10.0, 30.0, 30.0]  # ties take the later date
    assert "Added 2 missing days" in capsys.readouterr().out


def test_window_shape_basis_says_the_variance_is_pandas_on_both_engines():
    from simplydata._method_basis import BASIS

    why = BASIS["table.add_rolling_column window_shape="].why
    assert "Polars weighs differently" in why and "pandas' weighted variance on both engines" in why
    df = pd.DataFrame({"x": [2.0, 4.0, 3.0, 9.0, 1.0, 7.0, 5.0]})
    for fast in ENGINES:
        table = sdata.table(df, fast=fast).add_rolling_column("v", from_column="x", window=3,
                                                             window_shape="triangle", show="variance")
        _same(_values(table, "v"), df["x"].rolling(3, win_type="triang").var())


@pytest.mark.parametrize("fast", ENGINES)
def test_running_across_keeps_whole_numbers_exact_and_refuses_overflow(fast):
    df = pd.DataFrame({"a": [9007199254740993], "b": [0], "c": [1]})
    table = sdata.table(df, fast=fast).add_running_column("t", across=["a", "b", "c"], show="total")
    assert table.get_column("t_c").as_numpy().tolist() == [9007199254740994]
    big = sdata.table(pd.DataFrame({"a": [10 ** 10], "b": [10 ** 10]}), fast=fast)
    with pytest.raises(SimplydataError, match="too big"):
        big.add_running_column("p", across=["a", "b"], show="product")


def test_review_plain_errors():
    table = sdata.get_example("shop")
    with pytest.raises(SimplydataError, match="half_life=.soon. is not a time"):
        table.add_rolling_column("a", from_column="sales", weights="exponential", half_life="soon", show="total",
                                 sorted_by="date")
    with pytest.raises(SimplydataError, match="Give show= or by_running=, not both"):
        table.add_running_column("a", from_column="sales", show="total", by_running=max)
    with pytest.raises(SimplydataError, match="Give show= or by_running=, not both"):
        table.add_rolling_column("a", from_column="sales", show="average", by_running=max)
    with pytest.raises(SimplydataError, match="window= does not go with"):
        table.add_rolling_column("a", from_column="sales", weights="exponential", alpha=0.3, show="variance", window=3)
    gappy = sdata.table(pd.DataFrame({"date": pd.to_datetime(["2024-01-01", None, "2024-01-03"]),
                                      "v": [1.0, 2.0, 3.0]}))
    with pytest.raises(SimplydataError, match="needs a date in every row"):
        gappy.add_rolling_column("w", from_column="v", window="2 days", sorted_by="date")


def test_a_window_shape_with_zero_ends_says_only_the_middle_rows_count(capsys):
    """Chapter 18 of the statistics book: a hann window of 5 gives its 2 end rows weight 0 (SciPy hann(5) = 0, 0.5,
    1, 0.5, 0), so it averages 3 rows; the printout said "the 5 rows"."""
    from scipy.signal import windows

    assert list(windows.hann(5)) == [0.0, 0.5, 1.0, 0.5, 0.0]
    table = sdata.get_example("weather")
    capsys.readouterr()
    table.add_rolling_column("smooth", from_column="temperature", window=5, window_shape="hann", centre=True)
    out = capsys.readouterr().out
    assert ("weighted by a hann window (pandas rolling(win_type=)) whose 2 end rows weigh 0, so only the middle 3 "
            "rows count") in out
    table.add_rolling_column("tri", from_column="temperature", window=5, window_shape="triangle", centre=True)
    assert "weigh 0" not in capsys.readouterr().out  # triang(5) has no zero weight
