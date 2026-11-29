"""The reliability study for batch 30 (approved by Manish 2026-11-28): the pandas and Polars completion for windows and
groups, each run on real, published data (AirPassengers, Seatbelts and warpbreaks; validation/README.md).

cases_underneath.py loads this file and adds the cases. Each option is compared with pandas, and with Polars in a
second case where Polars has the same job (simplydata then gets a Polars table, so the Polars side of the word is
checked as well). The simplydata side reads its results only with simplydata words (get_column, find_total,
get_number_at, count_empty_numbers ...).
"""

from __future__ import annotations

import textwrap

MONTHS = 'data = data.assign(month=pd.to_datetime(data["month"]))'


def _code(*parts: str) -> str:
    return "\n".join(textwrap.dedent(p).strip("\n") for p in parts if p and p.strip())


def _both(Case, word, title, dataset, *, ours, pandas, pandas_label, polars="", polars_label="", setup="",
          tolerance=1e-9, option=""):
    """Simplydata on a pandas table against pandas, and (when Polars has the job) on a Polars table against Polars."""
    setup = _code("import pandas as pd", setup)
    found = [Case(word, title, dataset, "real data", ours=_code(setup, "source = data", ours),
                  parent=_code(setup, pandas), parent_label=pandas_label, parent_tolerance=tolerance, option=option)]
    if polars:
        found.append(Case(word, title + " (a Polars table)", dataset, "real data",
                          ours=_code(setup, "import polars as pl", "source = pl.from_pandas(data)", ours),
                          parent=_code(setup, "import polars as pl", "df = pl.from_pandas(data)", polars),
                          parent_label=polars_label, parent_tolerance=tolerance, option=option))
    return found


def _summary(name):
    """The simplydata side's reading of one new column: its total, its last value and its empty cells.

    Flush left (dedented here), because the cases add it straight after a one-line call: 'call' + _summary(...),
    where _code's dedent cannot take the indent off the lines after an unindented first line. The empty cells and
    the last value are read first: remove_empty_numbers() changes r itself."""
    return textwrap.dedent(f"""
        r = t.get_column("{name}")
        empty = r.count_empty_numbers()
        last = r.get_number_at(r.count())
        {{"total": r.remove_empty_numbers().find_total(), "last": last, "empty": empty}}
    """)


PANDAS_SUMMARY = textwrap.dedent("""
    {"total": r.sum(), "last": r.iloc[-1], "empty": int(r.isna().sum())}
""")
POLARS_SUMMARY = textwrap.dedent("""
    {"total": r.sum(), "last": r[-1], "empty": r.null_count() + int(r.is_nan().sum())}
""")


def cases(Case):
    out = []

    def both(*args, **kwargs):
        out.extend(_both(Case, *args, **kwargs))

    # ---- W1: the summaries of the rows so far
    both("table.add_running_column", "AirPassengers: the spread of the passengers so far", "AirPassengers",
         option='show="standard deviation"',
         ours='t = sdata.table(source).add_running_column("spread", from_column="passengers", '
              'show="standard deviation")' + _summary("spread"),
         pandas='r = data["passengers"].astype(float).expanding().std()' + PANDAS_SUMMARY,
         pandas_label="pandas expanding().std()",
         polars='r = df.select(pl.col("passengers").cast(pl.Float64).cumulative_eval(pl.element().std()))'
                '["passengers"]' + POLARS_SUMMARY, polars_label="Polars cumulative_eval(std)")
    both("table.add_running_column", "AirPassengers: the place of each month's passengers among the months so far",
         "AirPassengers", option='show="rank"',
         ours='t = sdata.table(source).add_running_column("place", from_column="passengers", show="rank")'
              + _summary("place"),
         pandas='r = data["passengers"].astype(float).expanding().rank()' + PANDAS_SUMMARY,
         pandas_label="pandas expanding().rank()")
    both("table.add_running_column", "Seatbelts: the correlation of drivers and drivers killed so far", "Seatbelts",
         option="with_column=",
         ours='t = sdata.table(source).add_running_column("link", from_column="drivers", with_column="DriversKilled", '
              'show="correlation")' + _summary("link"),
         pandas='r = data["drivers"].astype(float).expanding().corr(data["DriversKilled"].astype(float))'
                + PANDAS_SUMMARY, pandas_label="pandas expanding().corr()")
    both("table.add_running_column", "AirPassengers: the 90th percentile of the passengers so far", "AirPassengers",
         option="percent=",
         ours='t = sdata.table(source).add_running_column("high", from_column="passengers", show="percentile", '
              'percent=90)' + _summary("high"),
         pandas='r = data["passengers"].astype(float).expanding().quantile(0.9)' + PANDAS_SUMMARY,
         pandas_label="pandas expanding().quantile(0.9)",
         polars='r = df.select(pl.col("passengers").cast(pl.Float64).cumulative_eval(pl.element().quantile(0.9, '
                '"linear")))["passengers"]' + POLARS_SUMMARY, polars_label="Polars cumulative_eval(quantile)")
    # ---- W2: your own function
    both("table.add_running_column", "AirPassengers: the range of the passengers so far, by a function of your own",
         "AirPassengers", option="by_running=",
         ours='t = sdata.table(source).add_running_column("range", from_column="passengers", '
              'by_running=lambda v: max(v) - min(v))' + _summary("range"),
         pandas='r = data["passengers"].astype(float).expanding().apply(lambda a: a.max() - a.min(), raw=True)'
                + PANDAS_SUMMARY, pandas_label="pandas expanding().apply()",
         polars='r = df.select(pl.col("passengers").cast(pl.Float64).cumulative_eval(pl.element().max() - '
                'pl.element().min()))["passengers"]' + POLARS_SUMMARY, polars_label="Polars cumulative_eval")
    both("table.add_rolling_column", "AirPassengers: the range of each 12 months, by a function of your own",
         "AirPassengers", option="by_running=",
         ours='t = sdata.table(source).add_rolling_column("range", from_column="passengers", window=12, '
              'by_running=lambda v: max(v) - min(v))' + _summary("range"),
         pandas='r = data["passengers"].astype(float).rolling(12).apply(lambda a: a.max() - a.min(), raw=True)'
                + PANDAS_SUMMARY, pandas_label="pandas rolling(12).apply()",
         polars='r = df.select(pl.col("passengers").cast(pl.Float64).rolling_map(lambda s: s.max() - s.min(), '
                'window_size=12))["passengers"]' + POLARS_SUMMARY, polars_label="Polars rolling_map")
    # ---- W8: across columns
    both("table.add_running_column", "Seatbelts: front, then front and rear seat casualties, month by month",
         "Seatbelts", option="across=",
         ours='t = sdata.table(source).add_running_column("so_far", across=["front", "rear"], show="total")'
              + _summary("so_far_rear"),
         pandas='r = data[["front", "rear"]].astype(float).cumsum(axis=1)["rear"]' + PANDAS_SUMMARY,
         pandas_label="pandas cumsum(axis=1)",
         polars='r = df.select(pl.cum_sum_horizontal("front", "rear")).unnest("cum_sum")["rear"].cast(pl.Float64)'
                + POLARS_SUMMARY, polars_label="Polars cum_sum_horizontal")
    # ---- W3: rank and the other summaries of each window
    both("table.add_rolling_column", "AirPassengers: the place of each month among the last 12", "AirPassengers",
         option='show="rank"',
         ours='t = sdata.table(source).add_rolling_column("place", from_column="passengers", window=12, show="rank")'
              + _summary("place"),
         pandas='r = data["passengers"].astype(float).rolling(12).rank()' + PANDAS_SUMMARY,
         pandas_label="pandas rolling(12).rank()",
         polars='r = df["passengers"].cast(pl.Float64).rolling_rank(12)' + POLARS_SUMMARY,
         polars_label="Polars rolling_rank")
    both("table.add_rolling_column", "warpbreaks: the different break counts in each 6 looms", "warpbreaks",
         option='show="count of different values"',
         ours='t = sdata.table(source).add_rolling_column("kinds", from_column="breaks", window=6, '
              'show="count of different values")' + _summary("kinds"),
         pandas='r = data["breaks"].astype(float).rolling(6).nunique()' + PANDAS_SUMMARY,
         pandas_label="pandas rolling(6).nunique()",
         polars='r = df["breaks"].cast(pl.Float64).rolling_map(lambda s: s.n_unique(), window_size=6)'
                + POLARS_SUMMARY, polars_label="Polars rolling_map(n_unique)")
    # ---- W4: a weighted window
    both("table.add_rolling_column", "AirPassengers: a Hann-weighted average of each 13 months", "AirPassengers",
         option="window_shape=",
         ours='t = sdata.table(source).add_rolling_column("smooth", from_column="passengers", window=13, '
              'window_shape="hann")' + _summary("smooth"),
         pandas='r = data["passengers"].astype(float).rolling(13, win_type="hann").mean()' + PANDAS_SUMMARY,
         pandas_label="pandas rolling(win_type=\"hann\")",
         polars='from scipy.signal import get_window\n'
                'r = pl.Series(data["passengers"].astype(float).to_numpy()).rolling_mean(13, '
                'weights=list(get_window("hann", 13, fftbins=False)))' + POLARS_SUMMARY,
         polars_label="Polars rolling_mean(weights=)")
    # ---- W5: exponential weights
    both("table.add_rolling_column", "AirPassengers: the exponentially weighted spread, half-life 12 months",
         "AirPassengers", option='weights="exponential"',
         ours='t = sdata.table(source).add_rolling_column("spread", from_column="passengers", weights="exponential", '
              'half_life=12, show="standard deviation")' + _summary("spread"),
         pandas='r = data["passengers"].astype(float).ewm(halflife=12, adjust=False).std()' + PANDAS_SUMMARY,
         pandas_label="pandas ewm(adjust=False).std()",
         polars='r = df["passengers"].cast(pl.Float64).ewm_std(half_life=12, adjust=False)' + POLARS_SUMMARY,
         polars_label="Polars ewm_std(adjust=False)")
    both("table.add_rolling_column", "Seatbelts: the exponentially weighted variance of drivers, weights that start "
         "afresh", "Seatbelts", option="start_from_first_value=",
         ours='t = sdata.table(source).add_rolling_column("spread", from_column="drivers", weights="exponential", '
              'span=12, show="variance", start_from_first_value=False)' + _summary("spread"),
         pandas='r = data["drivers"].astype(float).ewm(span=12, adjust=True).var()' + PANDAS_SUMMARY,
         pandas_label="pandas ewm(adjust=True).var()",
         polars='r = df["drivers"].cast(pl.Float64).ewm_var(span=12, adjust=True)' + POLARS_SUMMARY,
         polars_label="Polars ewm_var(adjust=True)")
    out.append(Case("table.add_rolling_column", "AirPassengers: passengers weighted by a half-life of 60 days",
                    "AirPassengers", "real data", option="half_life=",
                    ours=_code("import pandas as pd", MONTHS, "source = data",
                               't = sdata.table(source).add_rolling_column("recent", from_column="passengers", '
                               'weights="exponential", half_life="60 days", show="total", sorted_by="month")',
                               _summary("recent")),
                    parent=_code("import pandas as pd", MONTHS, "import polars as pl", "df = pl.from_pandas(data)",
                                 'r = df.select(pl.col("passengers").cast(pl.Float64).ewm_sum_by("month", '
                                 'half_life="60d"))["passengers"]', POLARS_SUMMARY),
                    parent_label="Polars ewm_sum_by", parent_tolerance=1e-9))
    both("table.add_rolling_column", "Seatbelts: the average of each 12 months once 6 are there", "Seatbelts",
         option="needs_at_least=",
         ours='t = sdata.table(source).add_rolling_column("year", from_column="drivers", window=12, needs_at_least=6)'
              + _summary("year"),
         pandas='r = data["drivers"].astype(float).rolling(12, min_periods=6).mean()' + PANDAS_SUMMARY,
         pandas_label="pandas rolling(12, min_periods=6)",
         polars='r = df["drivers"].cast(pl.Float64).rolling_mean(12, min_samples=6)' + POLARS_SUMMARY,
         polars_label="Polars rolling_mean(min_samples=6)")
    # ---- W6: every= and with_the="nearest"
    both("table.add_column", "AirPassengers: each month's share of its year's passengers", "AirPassengers",
         option="every=", setup=MONTHS,
         ours='t = sdata.table(source).add_column("share", "passengers / total(passengers) * 100", '
              'for_each_group_in="month", every="year")' + _summary("share"),
         pandas='year = data.resample("YS", on="month")["passengers"].transform("sum").reindex(data.index)\n'
                'r = data["passengers"] / year * 100' + PANDAS_SUMMARY,
         pandas_label="pandas resample(\"YS\").transform(\"sum\")",
         polars='r = df.select(pl.col("passengers") / pl.col("passengers").sum().over(pl.col("month")'
                '.dt.truncate("1y")) * 100)["passengers"]' + POLARS_SUMMARY,
         polars_label="Polars over(dt.truncate(\"1y\"))")
    both("table.add_missing_dates", "AirPassengers with three months taken out: each put back with the nearest "
         "month's passengers", "AirPassengers", option='with_the="nearest"',
         setup=MONTHS + '\ndata = data.drop(index=[10, 11, 50]).reset_index(drop=True)',
         ours='t = sdata.table(source).add_missing_dates("month", every="month", with_the="nearest")'
              + _summary("passengers"),
         pandas='r = data.set_index("month")["passengers"].resample("MS").nearest()' + PANDAS_SUMMARY,
         pandas_label="pandas resample(\"MS\").nearest()")
    # ---- W7: your own function on each group
    both("table.run_on_each_group", "warpbreaks: the two looms with most breaks for each tension", "warpbreaks",
         ours='t = sdata.table(source).run_on_each_group(lambda rows: rows.keep_biggest_rows(2, by="breaks"), '
              'for_each_group_in="tension")\n'
              'r = t.get_column("breaks")\n{"total": r.find_total(), "rows": r.count()}',
         pandas='r = data.groupby("tension")[["breaks"]].apply(lambda g: g.nlargest(2, "breaks"))["breaks"]\n'
                '{"total": r.sum(), "rows": len(r)}', pandas_label="pandas groupby().apply()",
         polars='r = df.group_by("tension").map_groups(lambda g: g.top_k(2, by="breaks"))["breaks"]\n'
                '{"total": r.sum(), "rows": len(r)}', polars_label="Polars group_by().map_groups()")
    # ---- W9: the value above inside each group
    both("table.fill_empty_cells_in", "warpbreaks with every fifth count taken out: each filled from the loom "
         "above of the same wool", "warpbreaks", option='with_the="value above"',
         setup='data = data.assign(breaks=data["breaks"].astype(float).where(data.index % 5 != 4), '
               'loom=range(len(data)))',
         ours='t = sdata.table(source).fill_empty_cells_in("breaks", with_the="value above", sorted_by="loom", '
              'for_each_group_in="wool")' + _summary("breaks"),
         pandas='r = data.groupby("wool")["breaks"].ffill()' + PANDAS_SUMMARY,
         pandas_label="pandas groupby().ffill()",
         polars='r = df.select(pl.col("breaks").forward_fill().over("wool", order_by="loom"))["breaks"]'
                + POLARS_SUMMARY, polars_label="Polars forward_fill().over()")
    return out
