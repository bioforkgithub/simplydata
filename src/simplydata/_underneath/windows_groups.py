"""Batch 30 (approved by Manish 2026-11-28): the pandas and Polars completion for windows and groups. The new show=
values of add_running_column and add_rolling_column, by_running=, window_shape=, weights="exponential",
needs_at_least=, across=, every= on add_column, with_the="nearest" on add_missing_dates, run_on_each_group, and
fill_empty_cells_in with the value above inside each group."""

from . import Entry

SAID = "simplydata also says in a sentence what changed, and keeps the table before the step (undo)."

ENTRIES = [
    # ---------------------------------------------------------------- W1: the summaries of the rows so far
    Entry(
        word="table.add_running_column",
        option='show="standard deviation"',
        data="shop",
        ours="""
            table = sdata.get_example("shop")
            table.add_running_column("spread_so_far", from_column="sales", show="standard deviation",
                                     for_each_group_in="shop", sorted_by="date")
        """,
        code={
            "pandas": """
                import pandas as pd
                df = pd.read_csv("shop.csv", parse_dates=["date"])
                # add_running_column("spread_so_far", from_column="sales", show="standard deviation", ...)
                ordered = df.sort_values("date", kind="stable")
                spread = ordered.groupby("shop", group_keys=False)["sales"].apply(
                    lambda s: s.expanding().std())                                    # (1)
                df.assign(spread_so_far=spread.sort_index().where(df["sales"].notna()))   # (2)
            """,
            "Polars": """
                import polars as pl
                df = pl.read_csv("shop.csv", try_parse_dates=True)
                # add_running_column("spread_so_far", from_column="sales", show="standard deviation", ...)
                spread = pl.col("sales").cumulative_eval(pl.element().std()).over("shop", order_by="date")   # (1)
                df.with_columns(pl.when(pl.col("sales").is_not_null()).then(spread).alias("spread_so_far"))   # (2)
            """,
        },
        compare="table",
        choices=("the standard deviation of the filled values from the first row up to this one (n - 1 below the "
                 "line, as pandas expanding().std() and Polars std()), in the order of sorted_by=;",
                 "the row of an empty cell stays empty, as for the other running values (pandas would carry the value "
                 "on)."),
        also="show= also gives \"median\", \"variance\", \"skewness\", \"kurtosis\", \"percentile\", \"standard "
             "error\", \"count of different values\", \"first\" and \"last\" of the rows so far (pandas expanding()). "
             + SAID,
    ),
    Entry(
        word="table.add_running_column",
        option='show="rank"',
        data="shop",
        ours="""
            table = sdata.get_example("shop")
            table.add_running_column("place_so_far", from_column="sales", show="rank", for_each_group_in="shop",
                                     sorted_by="date")
        """,
        code={
            "pandas": """
                import pandas as pd
                df = pd.read_csv("shop.csv", parse_dates=["date"])
                # add_running_column("place_so_far", from_column="sales", show="rank", ...)
                ordered = df.sort_values("date", kind="stable")
                place = ordered.groupby("shop", group_keys=False)["sales"].apply(
                    lambda s: s.expanding().rank())                                   # (1)
                df.assign(place_so_far=place.sort_index())
            """,
        },
        compare="table",
        choices=("the place of this row's value among the filled values so far, 1 for the smallest, ties sharing the "
                 "average place (pandas expanding().rank(method=\"average\")).",),
        also="add_rank_column ranks the whole column at once. " + SAID,
    ),
    Entry(
        word="table.add_running_column",
        option="with_column=",
        data="shop",
        ours="""
            table = sdata.get_example("shop")
            table.add_running_column("link_so_far", from_column="sales", with_column="customers",
                                     show="correlation", sorted_by="date")
        """,
        code={
            "pandas": """
                import pandas as pd
                df = pd.read_csv("shop.csv", parse_dates=["date"])
                # add_running_column("link_so_far", from_column="sales", with_column="customers", ...)
                ordered = df.sort_values("date", kind="stable")
                link = ordered["sales"].expanding().corr(ordered["customers"])        # (1)
                filled = df["sales"].notna() & df["customers"].notna()
                df.assign(link_so_far=link.sort_index().where(filled))               # (2)
            """,
        },
        compare="table",
        choices=("the correlation of the rows so far in which both columns are filled (pandas expanding().corr());",
                 "a row with an empty cell in either column stays empty."),
        also="show=\"covariance\" works the same way (pandas expanding().cov()). " + SAID,
    ),
    Entry(
        word="table.add_running_column",
        option="percent=",
        data="shop",
        ours="""
            table = sdata.get_example("shop")
            table.add_running_column("p90_so_far", from_column="sales", show="percentile", percent=90,
                                     for_each_group_in="shop", sorted_by="date")
        """,
        code={
            "pandas": """
                import pandas as pd
                df = pd.read_csv("shop.csv", parse_dates=["date"])
                # add_running_column("p90_so_far", from_column="sales", show="percentile", percent=90, ...)
                ordered = df.sort_values("date", kind="stable")
                high = ordered.groupby("shop", group_keys=False)["sales"].apply(
                    lambda s: s.expanding().quantile(0.9, interpolation="linear"))    # (1)
                df.assign(p90_so_far=high.sort_index().where(df["sales"].notna()))
            """,
            "Polars": """
                import polars as pl
                df = pl.read_csv("shop.csv", try_parse_dates=True)
                # add_running_column("p90_so_far", from_column="sales", show="percentile", percent=90, ...)
                high = pl.col("sales").cumulative_eval(pl.element().quantile(0.9, "linear"))   # (1)
                high = high.over("shop", order_by="date")
                df.with_columns(pl.when(pl.col("sales").is_not_null()).then(high).alias("p90_so_far"))
            """,
        },
        compare="table",
        choices=("the percentile drawn between the two nearest values (linear, as R quantile type 7), as on "
                 "add_rolling_column.",),
        also=SAID,
    ),
    # ---------------------------------------------------------------- W2: your own function on the window
    Entry(
        word="table.add_running_column",
        option="by_running=",
        data="shop",
        ours="""
            table = sdata.get_example("shop")
            def my_range(values):
                return max(values) - min(values)
            table.add_running_column("range_so_far", from_column="sales", by_running=my_range,
                                     for_each_group_in="shop", sorted_by="date")
        """,
        code={
            "pandas": """
                import pandas as pd
                import numpy as np
                df = pd.read_csv("shop.csv", parse_dates=["date"])
                # add_running_column("range_so_far", from_column="sales", by_running=my_range, ...)
                def my_range(a):
                    a = a[~np.isnan(a)]                                               # (1)
                    return a.max() - a.min()
                ordered = df.sort_values("date", kind="stable")
                spread = ordered.groupby("shop", group_keys=False)["sales"].apply(
                    lambda s: s.expanding().apply(my_range, raw=True))                # (2)
                df.assign(range_so_far=spread.sort_index().where(df["sales"].notna()))
            """,
            "Polars": """
                import polars as pl
                df = pl.read_csv("shop.csv", try_parse_dates=True)
                # add_running_column("range_so_far", from_column="sales", by_running=my_range, ...)
                spread = pl.col("sales").cumulative_eval(pl.element().max() - pl.element().min())   # (1) (2)
                spread = spread.over("shop", order_by="date")
                df.with_columns(pl.when(pl.col("sales").is_not_null()).then(spread).alias("range_so_far"))
            """,
        },
        compare="table",
        choices=("the function gets the filled values so far as a list of numbers (empty cells left out);",
                 "it runs once for each row, from the first row up to that one (pandas expanding().apply(raw=True))."),
        also="A function that stops or gives back something that is not a number is reported with the values it got. "
             + SAID,
    ),
    # ---------------------------------------------------------------- W8: across columns
    Entry(
        word="table.add_running_column",
        option="across=",
        ours="""
            table = sdata.table({"name": ["a", "b", "c"], "q1": [1, 8, 3], "q2": [4, 5, 2], "q3": [2, 1, 6]})
            table.add_running_column("so_far", across=["q1", "q2", "q3"], show="total")
        """,
        code={
            "pandas": """
                import pandas as pd
                df = pd.DataFrame({"name": ["a", "b", "c"], "q1": [1, 8, 3], "q2": [4, 5, 2], "q3": [2, 1, 6]})
                # add_running_column("so_far", across=["q1", "q2", "q3"], show="total")
                so_far = df[["q1", "q2", "q3"]].cumsum(axis=1).add_prefix("so_far_")      # (1)
                pd.concat([df, so_far], axis=1)
            """,
            "Polars": """
                import polars as pl
                df = pl.DataFrame({"name": ["a", "b", "c"], "q1": [1, 8, 3], "q2": [4, 5, 2], "q3": [2, 1, 6]})
                # add_running_column("so_far", across=["q1", "q2", "q3"], show="total")
                so_far = df.select(pl.cum_sum_horizontal("q1", "q2", "q3")).unnest("cum_sum")   # (1)
                pl.concat([df, so_far.select(pl.all().name.prefix("so_far_"))], how="horizontal")
            """,
        },
        compare="table",
        choices=("one new column for each column, named after it (so_far_q1 ...); an empty cell is left out of the "
                 "cells after it and stays empty itself (pandas skipna; Polars cum_sum_horizontal would empty the "
                 "rest of the row).",),
        also="show=\"product\", \"smallest\" and \"biggest\" work the same way (pandas cumprod, cummin, cummax along "
             "the row; Polars cum_fold and cum_reduce). " + SAID,
    ),
    # ---------------------------------------------------------------- W3: rank, first, last ... of each window
    Entry(
        word="table.add_rolling_column",
        option='show="rank"',
        data="shop",
        ours="""
            table = sdata.get_example("shop")
            table.add_rolling_column("rank_in_week", from_column="sales", window="7 days", show="rank",
                                     sorted_by="date", for_each_group_in="shop")
        """,
        code={
            "pandas": """
                import pandas as pd
                df = pd.read_csv("shop.csv", parse_dates=["date"])
                # add_rolling_column("rank_in_week", from_column="sales", window="7 days", show="rank", ...)
                ordered = df.sort_values("date", kind="stable")
                place = ordered.groupby("shop", group_keys=False).apply(
                    lambda g: g.rolling("7D", on="date", min_periods=1)["sales"].rank())   # (1)
                df.assign(rank_in_week=place.sort_index())
            """,
            "Polars": """
                import polars as pl
                df = pl.read_csv("shop.csv", try_parse_dates=True)
                # add_rolling_column("rank_in_week", from_column="sales", window="7 days", show="rank", ...)
                place = pl.col("sales").cast(pl.Float64).rolling_rank_by("date", window_size="7d")   # (1)
                df.with_columns(place.over("shop").alias("rank_in_week"))
            """,
        },
        compare="table",
        choices=("the place of this row's value among the readings of its window, 1 for the smallest, ties sharing "
                 "the average place (pandas rolling().rank(), Polars rolling_rank_by method=\"average\").",),
        also="window=3 gives the rank among the last 3 rows (Polars rolling_rank). " + SAID,
    ),
    Entry(
        word="table.add_rolling_column",
        option='show="count of different values"',
        data="weather",
        ours="""
            table = sdata.get_example("weather")
            table.add_rolling_column("kinds", from_column="rain", window=4, show="count of different values",
                                     for_each_group_in="city", sorted_by="month_number")
        """,
        code={
            "pandas": """
                import pandas as pd
                df = pd.read_csv("weather.csv")
                # add_rolling_column("kinds", from_column="rain", window=4, show="count of different values", ...)
                ordered = df.sort_values("month_number", kind="stable")
                kinds = ordered.groupby("city", group_keys=False)["rain"].apply(
                    lambda s: s.astype(float).rolling(4).nunique())                   # (1)
                df.assign(kinds=kinds.sort_index())
            """,
        },
        compare="table",
        choices=("the number of different values in each full window (pandas rolling().nunique()).",),
        also="show=\"first\", \"last\" and \"standard error\" work the same way (pandas rolling().first(), last(), "
             "sem()). " + SAID,
    ),
    Entry(
        word="table.add_rolling_column",
        option="by_running=",
        data="weather",
        ours="""
            table = sdata.get_example("weather")
            def my_range(values):
                return max(values) - min(values)
            table.add_rolling_column("range_3", from_column="temperature", window=3, by_running=my_range,
                                     for_each_group_in="city", sorted_by="month_number")
        """,
        code={
            "pandas": """
                import pandas as pd
                df = pd.read_csv("weather.csv")
                # add_rolling_column("range_3", from_column="temperature", window=3, by_running=my_range, ...)
                ordered = df.sort_values("month_number", kind="stable")
                spread = ordered.groupby("city", group_keys=False)["temperature"].apply(
                    lambda s: s.rolling(3).apply(lambda a: a.max() - a.min(), raw=True))   # (1)
                df.assign(range_3=spread.sort_index())
            """,
            "Polars": """
                import polars as pl
                df = pl.read_csv("weather.csv")
                # add_rolling_column("range_3", from_column="temperature", window=3, by_running=my_range, ...)
                spread = pl.col("temperature").rolling_map(lambda s: s.max() - s.min(), window_size=3)   # (1)
                df.with_columns(spread.over("city", order_by="month_number").alias("range_3"))
            """,
        },
        compare="table",
        choices=("the function gets the filled values of each full window as a list of numbers and runs once for "
                 "each row (pandas rolling().apply(raw=True), Polars rolling_map).",),
        also="A function that stops or gives back something that is not a number is reported with the values it got. "
             + SAID,
    ),
    # ---------------------------------------------------------------- W4: a weighted window
    Entry(
        word="table.add_rolling_column",
        option="window_shape=",
        data="weather",
        ours="""
            table = sdata.get_example("weather")
            table.add_rolling_column("smooth", from_column="temperature", window=5, window_shape="hann",
                                     for_each_group_in="city", sorted_by="month_number")
        """,
        code={
            "pandas": """
                import pandas as pd
                df = pd.read_csv("weather.csv")
                # add_rolling_column("smooth", from_column="temperature", window=5, window_shape="hann", ...)
                ordered = df.sort_values("month_number", kind="stable")
                smooth = ordered.groupby("city", group_keys=False)["temperature"].apply(
                    lambda s: s.rolling(5, win_type="hann").mean())                   # (1)
                df.assign(smooth=smooth.sort_index())
            """,
            "Polars": """
                import polars as pl
                from scipy.signal import get_window
                df = pl.read_csv("weather.csv")
                # add_rolling_column("smooth", from_column="temperature", window=5, window_shape="hann", ...)
                weights = list(get_window("hann", 5, fftbins=False))                  # (1)
                smooth = pl.col("temperature").rolling_mean(5, weights=weights)
                df.with_columns(smooth.over("city", order_by="month_number").alias("smooth"))
            """,
        },
        compare="table",
        choices=("the symmetric SciPy window (as sdata.make_window_shape and pandas win_type), its weights scaled to "
                 "add to 1 for the average.",),
        also="show=\"total\", \"variance\" and \"standard deviation\" are weighted the same way; (\"gaussian\", 2) "
             "gives a window with its own number. " + SAID,
    ),
    # ---------------------------------------------------------------- W5: exponential weights
    Entry(
        word="table.add_rolling_column",
        option='weights="exponential"',
        data="shop",
        ours="""
            table = sdata.get_example("shop")
            table.add_rolling_column("volatility", from_column="sales", weights="exponential", half_life=10,
                                     show="standard deviation", for_each_group_in="shop", sorted_by="date")
        """,
        code={
            "pandas": """
                import pandas as pd
                df = pd.read_csv("shop.csv", parse_dates=["date"])
                # add_rolling_column("volatility", from_column="sales", weights="exponential", half_life=10, ...)
                ordered = df.sort_values("date", kind="stable")
                spread = ordered.groupby("shop", group_keys=False)["sales"].apply(
                    lambda s: s.ewm(halflife=10, adjust=False).std())                 # (1)
                df.assign(volatility=spread.sort_index().where(df["sales"].notna()))   # (2)
            """,
            "Polars": """
                import polars as pl
                df = pl.read_csv("shop.csv", try_parse_dates=True)
                # add_rolling_column("volatility", from_column="sales", weights="exponential", half_life=10, ...)
                spread = pl.col("sales").ewm_std(half_life=10, adjust=False)          # (1) (2)
                df.with_columns(spread.over("shop", order_by="date").alias("volatility"))
            """,
        },
        compare="table",
        choices=("start_from_first_value=True: the weights start at the first value (pandas and Polars adjust=False), "
                 "the same weights as add_smoothed_column(test_method=\"exponential\"); the pandas and Polars default "
                 "is adjust=True (start_from_first_value=False);",
                 "the row of an empty cell stays empty (as Polars; pandas carries the value on), and the empty cell "
                 "still counts as a step in the weights (empty_cells=\"keep\", pandas ignore_na=False)."),
        also="show=\"variance\", \"total\", \"correlation\" and \"covariance\" work the same way (pandas ewm().var(), "
             "sum(), corr(), cov(); Polars ewm_var, ewm_sum). " + SAID,
    ),
    Entry(
        word="table.add_rolling_column",
        option="start_from_first_value=",
        data="shop",
        ours="""
            table = sdata.get_example("shop")
            table.add_rolling_column("spread", from_column="sales", weights="exponential", span=7, show="variance",
                                     start_from_first_value=False, empty_cells="leave out")
        """,
        code={
            "pandas": """
                import pandas as pd
                df = pd.read_csv("shop.csv", parse_dates=["date"])
                # add_rolling_column("spread", ..., start_from_first_value=False, empty_cells="leave out")
                spread = df["sales"].ewm(span=7, adjust=True, ignore_na=True).var()     # (1)
                df.assign(spread=spread.where(df["sales"].notna()))
            """,
            "Polars": """
                import polars as pl
                df = pl.read_csv("shop.csv", try_parse_dates=True)
                # add_rolling_column("spread", ..., start_from_first_value=False, empty_cells="leave out")
                spread = pl.col("sales").ewm_var(span=7, adjust=True, ignore_nulls=True)   # (1)
                df.with_columns(spread.alias("spread"))
            """,
        },
        compare="table",
        choices=("start_from_first_value=False is pandas and Polars adjust=True (the weights start afresh at each "
                 "row); empty_cells=\"leave out\" is ignore_na=True (the weights skip an empty cell).",),
        also=SAID,
    ),
    Entry(
        word="table.add_rolling_column",
        option="half_life=",
        data="shop",
        ours="""
            table = sdata.get_example("shop")
            table.add_rolling_column("recent_sales", from_column="sales", weights="exponential",
                                     half_life="2 days", show="total", sorted_by="date", for_each_group_in="shop")
        """,
        code={
            "Polars": """
                import polars as pl
                df = pl.read_csv("shop.csv", try_parse_dates=True)
                # add_rolling_column("recent_sales", ..., half_life="2 days", show="total", sorted_by="date")
                recent = pl.col("sales").cast(pl.Float64).ewm_sum_by("date", half_life="2d")   # (1)
                df.with_columns(recent.over("shop").alias("recent_sales"))
            """,
        },
        compare="table",
        choices=("a half-life in time weighs each value by the time since it (Polars ewm_sum_by, on both engines: "
                 "pandas ewm(times=) gives only the average).",),
        also="A half-life in rows (half_life=10) works for every show= value. " + SAID,
    ),
    Entry(
        word="table.add_rolling_column",
        option="needs_at_least=",
        data="shop",
        ours="""
            table = sdata.get_example("shop")
            table.add_rolling_column("week_average", from_column="sales", window=7, needs_at_least=5,
                                     for_each_group_in="shop", sorted_by="date")
        """,
        code={
            "pandas": """
                import pandas as pd
                df = pd.read_csv("shop.csv", parse_dates=["date"])
                # add_rolling_column("week_average", from_column="sales", window=7, needs_at_least=5, ...)
                ordered = df.sort_values("date", kind="stable")
                week = ordered.groupby("shop", group_keys=False)["sales"].apply(
                    lambda s: s.rolling(7, min_periods=5).mean())                     # (1)
                df.assign(week_average=week.sort_index())
            """,
            "Polars": """
                import polars as pl
                df = pl.read_csv("shop.csv", try_parse_dates=True)
                # add_rolling_column("week_average", from_column="sales", window=7, needs_at_least=5, ...)
                week = pl.col("sales").rolling_mean(7, min_samples=5)                 # (1)
                df.with_columns(week.over("shop", order_by="date").alias("week_average"))
            """,
        },
        compare="table",
        choices=("without needs_at_least= a window of rows must be full (pandas and Polars default), a window of "
                 "time or exponential weights needs one value; with it, an answer once the window holds that many "
                 "filled values.",),
        also=SAID,
    ),
    # ---------------------------------------------------------------- W6: every= and with_the="nearest"
    Entry(
        word="table.add_column",
        option="every=",
        data="shop",
        ours="""
            table = sdata.get_example("shop")
            table.add_column("share", "sales / total(sales) * 100", for_each_group_in="date", every="month")
        """,
        code={
            "pandas": """
                import pandas as pd
                df = pd.read_csv("shop.csv", parse_dates=["date"])
                # add_column("share", "sales / total(sales) * 100", for_each_group_in="date", every="month")
                month_total = df.resample("MS", on="date")["sales"].transform("sum")   # (1)
                df.assign(share=df["sales"] / month_total.reindex(df.index) * 100)
            """,
            "Polars": """
                import polars as pl
                df = pl.read_csv("shop.csv", try_parse_dates=True)
                # add_column("share", "sales / total(sales) * 100", for_each_group_in="date", every="month")
                month_total = pl.col("sales").sum().over(pl.col("date").dt.truncate("1mo"))   # (1)
                df.with_columns((pl.col("sales") / month_total * 100).alias("share"))
            """,
        },
        compare="table",
        choices=("the calendar month of each date, as find_summary_of(every=) groups it (a week starts on Monday); "
                 "empty cells are left out of each month's total.",),
        also="every= takes \"hour\", \"day\", \"week\", \"month\", \"quarter\" or \"year\", and other group columns "
             "can come with the date. " + SAID,
    ),
    Entry(
        word="table.add_missing_dates",
        option='with_the="nearest"',
        data="river",
        ours="""
            table = sdata.get_example("river")
            table.keep_rows_where("station", is_equal_to="Station A")
            table.keep_columns("date", "station", "nitrate")
            table.add_missing_dates("date", every="day", for_each_group_in="station", with_the="nearest")
        """,
        code={
            "pandas": """
                import pandas as pd
                df = pd.read_csv("river.csv", parse_dates=["date"])
                df = df[df["station"] == "Station A"][["date", "station", "nitrate"]]
                # add_missing_dates("date", every="day", for_each_group_in="station", with_the="nearest")
                daily = df.set_index("date")[["nitrate"]].resample("D").nearest()     # (1)
                daily.reset_index().assign(station="Station A")[["date", "station", "nitrate"]]
            """,
        },
        compare="table",
        choices=("the other cells of a new row come from the nearest date of its group, the later one when two are "
                 "as near (pandas reindex(method=\"nearest\"), what resample().nearest() does).",),
        also="Without with_the= the new rows have empty cells, to be filled next with fill_empty_cells_in. " + SAID,
    ),
    # ---------------------------------------------------------------- W7: your own function on each group
    Entry(
        word="table.run_on_each_group",
        data="marks",
        ours="""
            table = sdata.get_example("marks")
            def best_two(rows):
                return rows.keep_biggest_rows(2, by="marks")
            table.run_on_each_group(best_two, for_each_group_in="class")
        """,
        code={
            "pandas": """
                import pandas as pd
                df = pd.read_csv("marks.csv")
                # run_on_each_group(best_two, for_each_group_in="class")
                others = [c for c in df.columns if c != "class"]
                best = df.groupby("class")[others].apply(lambda g: g.nlargest(2, "marks"))   # (1)
                best.reset_index(level=0).reset_index(drop=True)                      # (2)
            """,
            "Polars": """
                import polars as pl
                df = pl.read_csv("marks.csv")
                # run_on_each_group(best_two, for_each_group_in="class")
                best = df.group_by("class").map_groups(lambda g: g.top_k(2, by="marks").sort("marks", descending=True))
                first = ["class"] + [c for c in df.columns if c != "class"]
                best.sort("class", maintain_order=True).select(first)                 # (1) (2)
            """,
        },
        compare="table",
        choices=("the groups in sorted order, an empty group last (pandas groupby() sorts them);",
                 "the group columns come first in the new table; the function gets each group's rows as a simplydata "
                 "table, with the group columns too."),
        also="The function can give back a table, a dictionary (one row) or one value; the sentences of the words "
             "inside it are not printed, and the table itself does not change.",
    ),
    # ---------------------------------------------------------------- W9: the value above inside each group
    Entry(
        word="table.fill_empty_cells_in",
        option='with_the="value above"',
        data="shop",
        ours="""
            table = sdata.get_example("shop")
            table.fill_empty_cells_in("customers", with_the="value above", sorted_by="date",
                                      for_each_group_in="shop")
        """,
        code={
            "pandas": """
                import pandas as pd
                df = pd.read_csv("shop.csv", parse_dates=["date"])
                # fill_empty_cells_in("customers", with_the="value above", sorted_by="date", for_each_group_in="shop")
                ordered = df.sort_values("date", kind="stable")
                filled = ordered.groupby("shop")["customers"].ffill()                 # (1)
                df.assign(customers=filled.sort_index())
            """,
            "Polars": """
                import polars as pl
                df = pl.read_csv("shop.csv", try_parse_dates=True)
                # fill_empty_cells_in("customers", with_the="value above", sorted_by="date", for_each_group_in="shop")
                filled = pl.col("customers").forward_fill().over("shop", order_by="date")   # (1)
                df.with_columns(filled)
            """,
        },
        compare="table",
        choices=("each gap takes the last filled value before it in its own group, in the order of sorted_by=; the "
                 "rows keep their place, and a gap at the start of a group stays empty.",),
        also="with_the=\"value below\" takes the next filled value (pandas groupby().bfill(), Polars "
             "backward_fill().over()). " + SAID,
    ),
]
