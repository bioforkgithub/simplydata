"""The commonest names of pandas, NumPy, SciPy, dplyr and base R lead to calls that do the same job.

sdata.help("rank") and the Dictionary turn a name from another tool into a simplydata call. Each line below takes the
call out of that pointer, runs it as it is written there, runs the original on the same data, and compares. The data
have ties, empty cells and 11 rows, where defaults differ: rank once led to a call that gives place 1 to the biggest
value, drop_nans to a word that only counts, and complete.cases to the rows that are not complete.

A line: where the name stands, the name, the call as its pointer writes it, what to read afterwards ("" = what the call
gave back, "@rank" = that column of the table, else Python with answer, table, numbers and grid), and the original (df
and x are the data of table and numbers). Where a default differs, the original is written with simplydata's default and
the pointer must say so: SAID holds the words it says it with.
"""

import contextlib
import datetime as dt
import io
import json
import math
import shutil
import subprocess

import numpy as np
import pandas as pd
import pytest
from scipy import stats

import simplydata as sdata
from simplydata._other_names import NAMESPACE_FALLBACK, OTHER_NAMES

NAN = float("nan")
DATA = {
    "name": ["Mr Asha Ali", "Dr Ben Berg", "Chen Li", "Dina An", "Mr Eli Oh", "Fay Ek", "Gus Mo", "Hana Bo", "Ivo Ng",
             "Jun Ito", "Amy Dahlan"],
    "class": ["B", "A", "A", "C", "B", "A", "C", "B", "A", "B", "C"],
    "marks": [61, 73, 73, NAN, 55, 81, 61, 90, 73, 48, 66],
    "hours": [6.3, 6.4, 7.9, 3.0, 2.5, 8.1, 4.5, 9.0, 7.0, 2.0, 5.5],
    "price": [1.54, NAN, 2.0, 2.5, NAN, 1.54, 3.26, 4.0, NAN, 2.0, 2.5],
    "sales": [10.0, 9.0, 12.0, 9.0, 14.0, 7.5, 8.0, 11.0, 12.0, 10.0, 7.0],
    "factor": [1.1, 1.2, 0.9, 1.0, 1.1, 1.3, 0.8, 1.0, 1.2, 1.1, 0.9],
    "population": [12.0, 12.6, 13.1, 13.1, 14.0, 13.5, 14.2, 15.0, 15.5, 15.5, 16.0],
    "pain_week_0": [7, 6, NAN, 5, 8, 7, 6, 4, 9, 5, 7], "pain_week_4": [4, 6, 3, NAN, 5, 2, 6, 1, 7, 5, 3],
    "sample_id": ["S001", "S012", "S007", "S070", "S005", "S006", "S081", "S009", "S033", "S010", "S011"],
    "genes": ["sul1;tetM", "sul1", "tetM;intI1", "sul1", "tetM", "sul1;sul2", "intI1", "sul1", "tetM", "sul2", "sul1"],
    "date": pd.to_datetime(["2026-03-15", "2026-01-31", "2026-03-15", "2025-12-01", "2026-07-20", "2026-02-28", None,
                            "2026-05-05", "2026-05-31", "2026-01-02", "2026-11-11"]),
    "time": pd.to_datetime(["2026-05-12 08:47", "2026-05-12 09:05", "2026-05-13 23:10", "2026-05-14 00:31",
                            "2026-05-14 12:29", "2026-05-15 07:00", "2026-05-16 18:59", "2026-05-17 03:15",
                            "2026-05-18 10:44", "2026-05-19 16:01", "2026-05-20 21:20"]),
    "when": ["03/15/2026", "04/01/2026", "12/31/2026", "01/02/2026", "02/13/2026", "05/30/2026", "06/16/2026",
             "07/04/2026", "08/21/2026", "09/09/2026", "10/25/2026"],
}
X = [12, 25, 9, 25, NAN, 14.5, -3.7, 9, 130, 2.5, 25]  # ties, an empty number, one below 0 and one above 100
K = [12, 25, 9, 25, 14, 3, 9, 130, 2, 25, 1]  # whole numbers with ties, none empty: for words NumPy gives nan for
OTHER = [25, 9, 4, 1, 77, 9, 8, 7, 6, 5, 3]
GRID = [[4, 2, 1], [2, 3, 0.5], [1, 0.5, 2]]
LEFT = {"name": ["Ben", "Asha", "Cai", "Ben", "Dan"], "marks": [55, 73, 61, 73, 40]}
RIGHT = {"name": ["Asha", "Ben", "Zoe"], "age": [12, 13, 14]}
MORE = {"name": ["Zoe", "Ben"], "marks": [90, 55]}
LONG = {"name": ["Asha", "Asha", "Ben", "Ben", "Cai", "Cai"], "subject": ["Maths", "Science"] * 3,
        "marks": [73, 81, 55, 60, 48, NAN]}

RANK = 'table.add_rank_column("rank", from_column="marks", biggest_first=False'
SHOWN = 'table.find_summary_of("marks", show=["'
EACH = ', for_each_group_in="class")'
PART = 'table.add_column_with_part_of_date("'
SHUFFLE = "numbers.make_random_picks(how_many=numbers.count(), putting_back=False, with_seed=1)"
MOMENTS = SHOWN + 'variance", "standard error", "skewness", "kurtosis"])'

PYTHON = [
    # pandas
    ("table", "rank", RANK + ', when_tied="share the average place")', "@rank", "df.marks.rank()"),
    ("groups", "rank", 'table.add_rank_column("place", from_column="marks", biggest_first=False, when_tied="share the '
     'average place"' + EACH, "@place", 'df.groupby("class").marks.rank()'),
    ("table", "head", "table.show_first_rows()", "names(answer)", "df.head().name"),
    ("table", "tail", "table.show_last_rows()", "names(answer)", "df.tail().name"),
    ("table", "sort_values", 'table.sort_by("marks")', "@marks", 'df.sort_values("marks").marks'),
    ("table", "drop_duplicates", "table.remove_duplicate_rows()", "@name", "df.drop_duplicates().name"),
    ("table", "duplicated", "table.remove_duplicate_rows()", "@name", "df[~df.duplicated()].name"),
    ("table", "dropna", "table.remove_rows_with_empty_cells_in()", "@name", "df.dropna().name"),
    ("table", "fillna", 'table.fill_empty_cells_in("price", with_value=0)', "@price", "df.price.fillna(0)"),
    ("table", "isna", 'table.add_is_empty_column("no_price", from_column="price")', "@no_price", "df.price.isna()"),
    ("table", "isnull", 'table.add_is_empty_column("no_price", from_column="price")', "@no_price", "df.price.isnull()"),
    ("table", "notna", 'table.keep_rows_where("price", is_empty=False)', "@name", "df[df.price.notna()].name"),
    ("table", "mean", 'table.find_average_of("marks")', "", "df.marks.mean()"),
    ("table", "sum", 'table.find_total_of("marks")', "", "df.marks.sum()"),
    ("table", "median", 'table.find_median_of("marks")', "", "df.marks.median()"),
    ("table", "min", 'table.find_smallest_of("marks")', "", "df.marks.min()"),
    ("table", "max", 'table.find_biggest_of("marks")', "", "df.marks.max()"),
    ("table", "std", 'table.find_standard_deviation_of("marks")', "", "df.marks.std()"),
    ("table", "var", MOMENTS, "last(answer, 4)[0]", "df.marks.var()"),
    ("table", "sem", MOMENTS, "last(answer, 4)[1]", "df.marks.sem()"),
    ("table", "skew", MOMENTS, "last(answer, 4)[2]", "df.marks.skew()"),
    ("table", "kurt", MOMENTS, "last(answer, 4)[3]", "df.marks.kurt()"),
    ("table", "quantile", 'table.find_percentile_of("marks", 90)', "", "df.marks.quantile(0.9)"),
    ("table", "mode", 'table.find_most_common_of("marks")', "", "df.marks.mode()[0]"),
    ("table", "nunique", 'table.count_different_values_in("name")', "", "df.name.nunique()"),
    ("table", "unique", 'table.get_different_values_in("class")', "sorted(answer)", 'sorted(df["class"].unique())'),
    ("table", "value_counts", 'table.count_each("class")', 'of(answer, "count")',
     'df["class"].value_counts(dropna=False)'),
    ("table", "cumsum", 'table.add_running_column("sales_so_far", from_column="sales", show="total")', "@sales_so_far",
     "df.sales.cumsum()"),
    ("table", "cumprod", 'table.add_running_column("growth_so_far", from_column="factor", show="product")',
     "@growth_so_far", "df.factor.cumprod()"),
    ("table", "cummax", 'table.add_running_column("best_so_far", from_column="sales", show="biggest")', "@best_so_far",
     "df.sales.cummax()"),
    ("table", "cummin", 'table.add_running_column("lowest_so_far", from_column="sales", show="smallest")',
     "@lowest_so_far", "df.sales.cummin()"),
    ("table", "diff", 'table.add_change_column("growth", from_column="population")', "@growth", "df.population.diff()"),
    ("table", "pct_change", 'table.add_change_column("growth", from_column="population", in_percent=True)', "@growth",
     "df.population.pct_change() * 100"),
    ("table", "shift", 'table.add_previous_value_column("last_year", from_column="population")', "@last_year",
     "df.population.shift()"),
    ("table", "clip", 'table.replace_values_in("marks", is_above=100, with_value=100), then '
     'table.replace_values_in("marks", is_below=0, with_value=0)', "@marks", "df.marks.clip(0, 100)"),
    ("table", "nlargest", 'table.keep_biggest_rows(3, by="marks")', "sorted(col('marks'))",
     'sorted(df.nlargest(3, "marks").marks)'),
    ("table", "nsmallest", 'table.keep_smallest_rows(3, by="marks")', "sorted(col('marks'))",
     'sorted(df.nsmallest(3, "marks").marks)'),
    ("table", "idxmax", 'table.keep_biggest_rows(1, by="marks")', "@name", "[df.name[df.marks.idxmax()]]"),
    ("table", "idxmin", 'table.keep_smallest_rows(1, by="marks")', "@name", "[df.name[df.marks.idxmin()]]"),
    ("table", "qcut", 'table.add_group_column("quarter", from_column="marks", into_equal_groups=4)', "@quarter",
     "pd.qcut(df.marks, 4, labels=False)"),
    ("table", "cut", 'table.add_group_column("band", from_column="marks", into_equal_steps=4)', "@band",
     "pd.cut(df.marks, bins=4, labels=False)"),
    ("table", "ffill", 'table.fill_empty_cells_in("price", with_the="value above")', "@price", "df.price.ffill()"),
    ("table", "bfill", 'table.fill_empty_cells_in("price", with_the="value below")', "@price", "df.price.bfill()"),
    ("table", "groupby", 'table.find_average_of("marks", for_each_group_in="class")', "last_column(answer)",
     'df.groupby("class").marks.mean()'),
    ("table", "agg", 'table.find_summary_of(show={"marks": ["average", "count"], "hours": ["total"]}' + EACH,
     "sorted(last_column(answer))", 'sorted(df.groupby("class").hours.sum())'),
    ("table", "rename", 'table.rename_column("marks", to="score")', "@score", 'df.rename(columns={"marks": "score"}).score'),
    ("table", "drop", 'table.remove_columns("height")', "table.get_column_names()",
     'df.assign(height=1).drop(columns="height").columns'),
    ("table", "isin", 'table.keep_rows_where("class", is_one_of=["A", "B"])', "@name",
     'df[df["class"].isin(["A", "B"])].name'),
    ("table", "between", 'table.keep_rows_where("marks", is_between=[50, 70])', "@name",
     "df[df.marks.between(50, 70)].name"),
    ("table", "query", 'table.keep_rows_where("marks", is_above=50)', "@name", 'df.query("marks > 50").name'),
    ("table", "loc", 'table.keep_rows_where("marks", is_above=50)', "@name", "df.loc[df.marks > 50].name"),
    ("table", "assign", 'table.add_column("marks_per_hour", "marks / hours")', "@marks_per_hour",
     "df.assign(x=df.marks / df.hours).x"),
    ("table", "columns", "table.get_column_names()", "", "df.columns"),
    ("table", "shape", "table.count_rows()", "", "df.shape[0]"),
    ("table", "to_list", 'table.get_column("marks")', "", "df.marks.to_list()"),
    ("table", "explode", 'table.split_into_rows("genes", separator=";")', "@genes",
     'df.assign(genes=df.genes.str.split(";")).explode("genes").genes'),
    ("table", "round", 'table.round_numbers_in("price", 1)', "@price", "df.price.round(1)"),
    ("table", "prod", SHOWN + 'product"])', "last_column(answer)", "[df.marks.prod()]"),
    ("table", "replace", 'table.replace_values_in("class", "A", with_value="Alpha")', "@class",
     'df["class"].replace("A", "Alpha")'),
    ("table", "mask", 'table.replace_values_in("marks", is_above=100, with_value=None)', "@marks",
     "df.marks.mask(df.marks > 100)"),
    ("table", "interpolate", 'table.fill_empty_cells_in("price", with_the="line between neighbours")', "@price",
     'df.price.interpolate(limit_area="inside")'),
    ("table", "sample", "table.keep_random_rows(5, with_seed=1)", "len(col('name'))", "len(df.sample(5))"),
    ("table", "to_datetime", 'table.turn_into_dates("date")', "@date", "pd.to_datetime(df.date)"),
    ("table", "strptime", 'table.turn_into_dates("when", written_like="03/15/2026")', "@when",
     'pd.to_datetime(df.when, format="%m/%d/%Y")'),
    ("table", "drop_nans", 'table.remove_rows_with_empty_cells_in("price")', "@name", 'df.dropna(subset="price").name'),
    ("table", "is_nan", 'table.add_is_empty_column("no_price", from_column="price")', "@no_price", "np.isnan(df.price)"),
    ("table", "is_not_nan", 'table.keep_rows_where("price", is_empty=False)', "@name", "df[~np.isnan(df.price)].name"),
    ("table", "arg_sort", 'table.get_column("marks"), then numbers.sort(show="positions")', "",
     'np.argsort(df.marks, kind="stable")'),
    ("table", "sum_horizontal", 'table.add_row_summary_column("total", columns=["pain_week_0", "pain_week_4"], '
     'show="total")', "@total", 'df[["pain_week_0", "pain_week_4"]].sum(axis=1)'),
    ("table", "max_horizontal", 'table.add_row_summary_column("biggest", columns=["pain_week_0", "pain_week_4"], '
     'show="biggest")', "@biggest", 'df[["pain_week_0", "pain_week_4"]].max(axis=1)'),
    ("table", "min_horizontal", 'table.add_row_summary_column("smallest", columns=["pain_week_0", "pain_week_4"], '
     'show="smallest")', "@smallest", 'df[["pain_week_0", "pain_week_4"]].min(axis=1)'),
    ("groups", "cumsum", 'table.add_running_column("so_far", from_column="marks", show="total"' + EACH, "@so_far",
     'df.groupby("class").marks.cumsum()'),
    ("groups", "size", 'table.count_rows(for_each_group_in="class")', "last_column(answer)", 'df.groupby("class").size()'),
    ("groups", "transform", 'table.add_column("share", "marks / total(marks) * 100"' + EACH, "@share",
     'df.marks / df.groupby("class").marks.transform("sum") * 100'),
    ("groups", "head", 'table.keep_first_rows(2, for_each_group_in="class")', "@name", 'df.groupby("class").head(2).name'),
    ("text", "replace", 'table.replace_text_in("name", "Mr ", with_value="")', "@name", 'df.name.str.replace("Mr ", "")'),
    ("text", "contains", 'table.keep_rows_where("name", contains="an")', "@name", 'df[df.name.str.contains("an")].name'),
    ("text", "startswith", 'table.keep_rows_where("name", starts_with="A")', "@name",
     'df[df.name.str.startswith("A")].name'),
    ("text", "endswith", 'table.keep_rows_where("name", ends_with="n")', "@name", 'df[df.name.str.endswith("n")].name'),
    ("text", "len", 'table.add_column("name_length", "length(name)")', "@name_length", "df.name.str.len()"),
    ("text", "extract", 'table.add_column_with_part_of_text("number", from_column="sample_id", '
     'matches_pattern="[0-9]+")', "@number", 'df.sample_id.str.extract("([0-9]+)")[0]'),
    ("text", "slice", 'table.add_column_with_part_of_text("code", from_column="sample_id", characters=[1, 4])', "@code",
     "df.sample_id.str.slice(1, 4)"),
    ("text", "lower", 'table.turn_into_lowercase("name")', "@name", "df.name.str.lower()"),
    ("text", "upper", 'table.turn_into_uppercase("name")', "@name", "df.name.str.upper()"),
    ("text", "title", 'table.turn_into_title_case("name")', "@name", "df.name.str.title()"),
    ("text", "count", 'table.add_column("semicolons", "count_text(genes, \';\')")', "@semicolons",
     'df.genes.str.count(";")'),
    ("dates", "year", PART + 'year", from_column="date", part="year")', "@year", "df.date.dt.year"),
    ("dates", "month", PART + 'month", from_column="date", part="month")', "@month", "df.date.dt.month"),
    ("dates", "day", PART + 'day", from_column="date", part="day")', "@day", "df.date.dt.day"),
    ("dates", "dayofweek", PART + 'weekday", from_column="date", part="weekday")', "@weekday",
     "df.date.dt.dayofweek + 1"),
    ("dates", "day_name", PART + 'weekday", from_column="date", part="weekday name")', "@weekday",
     "df.date.dt.day_name()"),
    ("dates", "quarter", PART + 'quarter", from_column="date", part="quarter")', "@quarter", "df.date.dt.quarter"),
    ("dates", "hour", PART + 'hour", from_column="time", part="hour")', "@hour", "df.time.dt.hour"),
    ("dates", "floor", 'table.round_dates_in("date", down_to="month")', "@date",
     'df.date.dt.to_period("M").dt.to_timestamp()'),
    ("dates", "round", 'table.round_dates_in("time", to_the="hour")', "@time", 'df.time.dt.round("h")'),
    # two tables
    ("table", "merge", 'table.join_with(other_table, using="name")', "", 'left.merge(right, on="name")'),
    ("table", "outer_join", 'table.join_with(other_table, using="name", keep="all rows from both")',
     "sorted_rows(answer)", 'sorted_rows(left.merge(right, on="name", how="outer"))'),
    ("table", "concat", "table.add_rows_from(other_table)", "", "pd.concat([left, more])"),
    ("table", "melt", 'table.gather_into_rows(["temperature", "rain"])', "sorted_rows(answer)",
     'sorted_rows(wide.melt(id_vars="day"))'),
    ("table", "pivot", 'table.spread_into_columns(names_from="subject", values_from="marks")', "sorted_rows(answer)",
     'sorted_rows(long.pivot(index="name", columns="subject", values="marks").reset_index())'),
    # NumPy
    ("numpy", "mean", "numbers.find_average()", "", "np.nanmean(x)"),
    ("numpy", "nanmean", "numbers.find_average()", "", "np.nanmean(x)"),
    ("numpy", "average", "numbers.find_average()", "", "np.average(x[~np.isnan(x)])"),
    ("numpy", "median", "numbers.find_median()", "", "np.nanmedian(x)"),
    ("numpy", "sum", "numbers.find_total()", "", "np.nansum(x)"),
    ("numpy", "min", "numbers.find_smallest()", "", "np.nanmin(x)"),
    ("numpy", "max", "numbers.find_biggest()", "", "np.nanmax(x)"),
    ("numpy", "ptp", "numbers.find_biggest() - numbers.find_smallest()", "", "np.nanmax(x) - np.nanmin(x)"),
    ("numpy", "prod", "numbers.find_product()", "", "np.nanprod(x)"),
    ("numpy", "std", "numbers.find_standard_deviation()", "", "np.nanstd(x, ddof=1)"),
    ("numpy", "nanstd", "numbers.find_standard_deviation()", "", "np.nanstd(x, ddof=1)"),
    ("numpy", "var", 'numbers.find_summary(show=["variance"])', "last_column(answer)", "[np.nanvar(x, ddof=1)]"),
    ("numpy", "percentile", "numbers.find_percentile(90)", "", "np.nanpercentile(x, 90)"),
    ("numpy", "quantile", "numbers.find_percentile(90)", "", "np.nanquantile(x, 0.9)"),
    ("numpy", "cumsum", "numbers.turn_into_running_total()", "", "k: np.cumsum(k)"),
    ("numpy", "cumprod", 'numbers.turn_into_running_total(show="product")', "", "k: np.cumprod(k)"),
    ("numpy", "diff", "numbers.turn_into_changes()", "", "k: np.diff(k)"),
    ("numpy", "abs", "numbers.take_absolute_value()", "", "np.abs(x)"),
    ("numpy", "sqrt", "numbers.take_square_root()", "", "k: np.sqrt(k)"),
    ("numpy", "square", "numbers.raise_to_power(2)", "", "np.square(x)"),
    ("numpy", "exp", "numbers.take_exp()", "", "np.exp(x)"),
    ("numpy", "log", "numbers.take_log()", "", "k: np.log(k)"),
    ("numpy", "log10", "numbers.take_log(base=10)", "", "k: np.log10(k)"),
    ("numpy", "sign", 'numbers.take_function("sign")', "", "np.sign(x)"),
    ("numpy", "round", "numbers.round_to(with_decimals=2)", "", "np.round(x, 2)"),
    ("numpy", "nan_to_num", "numbers.fill_empty_numbers(with_value=0)", "", "np.nan_to_num(x)"),
    ("numpy", "clip", "numbers.replace_each_number_that(is_above=100, with_value=100), then "
     "numbers.replace_each_number_that(is_below=0, with_value=0)", "", "np.clip(x, 0, 100)"),
    ("numpy", "unique", "numbers.remove_duplicate_numbers()", "sorted(flat(answer))", "k: np.unique(k)"),
    ("numpy", "bincount", "numbers.count_each()", 'sorted(of(answer, "count"))',
     "k: sorted(c for c in np.bincount(k) if c)"),
    ("numpy", "argsort", 'numbers.sort(show="positions")', "", 'np.argsort(x, kind="stable")'),
    ("numpy", "flip", "numbers.reverse()", "", "np.flip(x)"),
    ("numpy", "isin", "numbers.turn_into_yes_or_no(is_one_of=[1, 2])", "", "k: np.isin(k, [1, 2])"),
    ("numpy", "histogram", "numbers.count_in_bins(edges=[0, 10, 20, 50])", 'of(answer, "count")',
     "k: np.histogram(k, bins=[0, 10, 20, 50])[0]"),
    ("numpy", "dot", "numbers.find_dot_product_with(other_numbers)", "", "k: np.dot(k, other)"),
    ("numpy", "corrcoef", "numbers.find_correlation_with(other_numbers)", "", "k: np.corrcoef(k, other)[0, 1]"),
    ("numpy", "union1d", "numbers.join_numbers_with(other_numbers)", "", "k: np.union1d(k, other)"),
    ("numpy", "intersect1d", "numbers.keep_numbers_also_in(other_numbers)", "sorted(set(flat(answer)))",
     "k: np.intersect1d(k, other)"),
    ("numpy", "setdiff1d", "numbers.remove_numbers_also_in(other_numbers)", "sorted(set(flat(answer)))",
     "k: np.setdiff1d(k, other)"),
    ("numbers", "trunc", "numbers.take_whole_part()", "", "np.trunc(x)"),
    ("numbers", "sin", "numbers.take_sin()", "", "np.sin(x)"),
    ("numbers", "cos", "numbers.take_cos()", "", "np.cos(x)"),
    ("numbers", "tan", "numbers.take_tan()", "", "np.tan(x)"),
    ("numbers", "sind", "numbers.take_sin(full_turn=360)", "", "np.sin(np.deg2rad(x))"),
    ("numbers", "deg2rad", 'numbers.change_angles_to("radians")', "", "np.deg2rad(x)"),
    ("numbers", "radians", 'numbers.change_angles_to("radians")', "", "np.radians(x)"),
    ("numbers", "rad2deg", 'numbers.change_angles_to("degrees")', "", "np.rad2deg(x)"),
    ("numbers", "degrees", 'numbers.change_angles_to("degrees")', "", "np.degrees(x)"),
    ("numbers", "logical_and", "numbers.turn_into_yes_or_no(is_above=20)",
     "answer & numbers.turn_into_yes_or_no(is_below=100)", "np.logical_and(x > 20, x < 100)"),
    ("numbers", "logical_or", "numbers.turn_into_yes_or_no(is_above=20)",
     "answer | numbers.turn_into_yes_or_no(is_below=0)", "np.logical_or(x > 20, x < 0)"),
    ("numbers", "logical_not", "numbers.turn_into_yes_or_no(is_above=20)", "~answer", "np.logical_not(x > 20)"),
    ("random", "permutation", SHUFFLE, "sorted(flat(answer))", "k: sorted(k)"),
    ("random", "shuffle", SHUFFLE, "flat(answer) != flat(numbers)", "k: True"),
    ("random", "choice", "numbers.make_random_picks(how_many=40, with_seed=1)", "",
     "k: np.random.default_rng(1).choice(k, size=40)"),
    ("numpy", "transpose", "grid.swap_rows_and_columns()", "", "g.T"),
    ("linalg", "inv", "grid.take_inverse()", "", "np.linalg.inv(g)"),
    ("linalg", "det", "grid.find_determinant()", "", "np.linalg.det(g)"),
    ("linalg", "solve", "grid.solve_for([1, 2, 3])", "", "np.linalg.solve(g, [1, 2, 3])"),
    ("linalg", "eigvals", "grid.find_eigenvalues()", "sorted(of(answer, 'eigenvalue'))", "sorted(np.linalg.eigvals(g).real)"),
    ("linalg", "norm", "grid.find_size()", "", "np.linalg.norm(g)"),
    # SciPy
    ("stats", "rankdata", 'numbers.turn_into_ranks(biggest_first=False, when_tied="share the average place")', "",
     "k: stats.rankdata(k)"),
    ("table", "zscore", 'table.add_z_score_column("marks_z", from_column="marks")', "@marks_z",
     'stats.zscore(df.marks, ddof=1, nan_policy="omit")'),
    ("stats", "gzscore", "numbers.take_log(), then numbers.turn_into_z_scores()", "", "k: stats.gzscore(k, ddof=1)"),
    ("stats", "median_abs_deviation", SHOWN + 'median absolute deviation"])', "last_column(answer)",
     '[1.4826 * stats.median_abs_deviation(df.marks.dropna())]'),
    ("stats", "variation", SHOWN + 'coefficient of variation"])', "last_column(answer)",
     "[stats.variation(df.marks.dropna(), ddof=1)]"),
    ("stats", "percentileofscore", SHOWN + 'percent at or below 70"])', "last_column(answer)",
     '[stats.percentileofscore(df.marks.dropna(), 70, kind="weak")]'),
    ("stats", "iqr", SHOWN + 'interquartile range"])', "last_column(answer)", "[stats.iqr(df.marks.dropna())]"),
    ("stats", "gmean", SHOWN + 'geometric mean"])', "last_column(answer)", "[stats.gmean(df.marks.dropna())]"),
    ("stats", "hmean", SHOWN + 'harmonic mean"])', "last_column(answer)", "[stats.hmean(df.marks.dropna())]"),
    ("stats", "skew", SHOWN + 'skewness", "kurtosis"])', "last(answer, 2)[0]", "stats.skew(df.marks.dropna(), bias=False)"),
    ("stats", "kurtosis", SHOWN + 'skewness", "kurtosis"])', "last(answer, 2)[1]",
     "stats.kurtosis(df.marks.dropna(), bias=False)"),
    ("table", "ttest_ind", 'table.compare_averages_of("marks", for_each_group_in="class")', 'of(answer, "p-value")',
     'stats.ttest_ind(*(df[df["class"] == c].marks.dropna() for c in "BA"), equal_var=False).pvalue'),
    ("stats", "ttest_1samp", 'table.compare_average_to("marks", value=60)', 'of(answer, "p-value")',
     "[stats.ttest_1samp(df.marks.dropna(), 60).pvalue]"),
    ("table", "ttest_rel", 'table.compare_before_and_after("Maths", "Science")', 'of(answer, "p-value")',
     "[stats.ttest_rel(scores.Science, scores.Maths).pvalue]"),
    ("table", "wilcoxon", 'table.compare_before_and_after("Maths", "Science", based_on="ranks")',
     'of(answer, "p-value")', "[stats.wilcoxon(scores.Science, scores.Maths).pvalue]"),
    ("table", "sign_test", 'table.compare_before_and_after("Maths", "Science", test_method="sign")',
     'of(answer, "p-value")', "[stats.binomtest(int((scores.Science > scores.Maths).sum()), len(scores)).pvalue]"),
    ("table", "dunnett", 'table.compare_each_pair_of("marks", for_each_group_in="class", against="A")',
     'sorted(of(answer, "p-value (adjusted)"))', 'sorted(stats.dunnett(*(df[df["class"] == c].marks.dropna() for c in "BC"), '
     'control=df[df["class"] == "A"].marks, rng=np.random.default_rng(1)).pvalue)'),
]

# R: the original in base R or dplyr, tidyr, stringr and lubridate; d is the same table, x and k the numbers
R = [
    ("table", "min_rank", RANK + ")", "@rank", "dplyr::min_rank(d$marks)"),
    ("table", "dense_rank", RANK + ', when_tied="no gaps")', "@rank", "dplyr::dense_rank(d$marks)"),
    ("table", "arrange", 'table.sort_by("marks")', "@name", "dplyr::arrange(d, marks)$name"),
    ("table", "desc", 'table.sort_by("marks", biggest_first=True)', "@name", "dplyr::arrange(d, dplyr::desc(marks))$name"),
    ("table", "select", 'table.keep_columns("name", "marks")', "table.get_column_names()",
     "names(dplyr::select(d, name, marks))"),
    ("table", "filter", 'table.keep_rows_where("marks", is_above=50)', "@name", "dplyr::filter(d, marks > 50)$name"),
    ("table", "subset", 'table.keep_rows_where("marks", is_above=50)', "@name", "subset(d, marks > 50)$name"),
    ("table", "mutate", 'table.add_column("marks_per_hour", "marks / hours")', "@marks_per_hour",
     "dplyr::mutate(d, z = marks / hours)$z"),
    ("table", "with", 'table.add_column("marks_per_hour", "marks / hours")', "@marks_per_hour", "with(d, marks / hours)"),
    ("table", "group_by", 'table.find_average_of("marks", for_each_group_in="class")', "last_column(answer)",
     "dplyr::summarise(dplyr::group_by(d, class), a = mean(marks, na.rm = TRUE))$a"),
    ("table", "tapply", 'table.find_average_of("marks", for_each_group_in="class")', "last_column(answer)",
     "tapply(d$marks, d$class, mean, na.rm = TRUE)"),
    ("table", "distinct", "table.remove_duplicate_rows()", "@name", "dplyr::distinct(d)$name"),
    ("table", "n_distinct", 'table.count_different_values_in("name")', "", "dplyr::n_distinct(d$name)"),
    ("table", "count", 'table.count_each("class")', 'sorted(of(answer, "count"))', "sort(dplyr::count(d, class)$n)"),
    ("table", "tally", 'table.count_rows(for_each_group_in="class")', "last_column(answer)",
     "dplyr::tally(dplyr::group_by(d, class))$n"),
    ("table", "add_count", 'table.add_column("rows_in_class", "count(marks)"' + EACH, "@rows_in_class",
     "dplyr::add_count(dplyr::mutate(d, w = !is.na(marks)), class, wt = w)$n"),
    ("table", "slice_max", 'table.keep_biggest_rows(3, by="marks")', "sorted(col('marks'))",
     "sort(dplyr::slice_max(d, marks, n = 3, with_ties = FALSE)$marks)"),
    ("table", "slice_min", 'table.keep_smallest_rows(3, by="marks")', "sorted(col('marks'))",
     "sort(dplyr::slice_min(d, marks, n = 3, with_ties = FALSE)$marks)"),
    ("table", "slice_head", "table.keep_first_rows(2)", "@name", "dplyr::slice_head(d, n = 2)$name"),
    ("table", "slice_tail", "table.keep_last_rows(2)", "@name", "dplyr::slice_tail(d, n = 2)$name"),
    ("table", "pull", 'table.get_column("marks")', "", "dplyr::pull(d, marks)"),
    ("table", "lag", 'table.add_previous_value_column("last_year", from_column="population")', "@last_year",
     "dplyr::lag(d$population)"),
    ("table", "if_else", 'table.add_group_column("result", rules={"marks >= 80": "top", "marks >= 50": "pass"}, '
     'otherwise="fail")', "@result", 'dplyr::case_when(d$marks >= 80 ~ "top", d$marks >= 50 ~ "pass", .default = "fail")'),
    ("table", "na_if", 'table.replace_values_in("marks", 61, with_value=None)', "@marks", "dplyr::na_if(d$marks, 61)"),
    ("table", "across", 'table.find_average_of(["marks", "hours"])', "numbers_in(answer)",
     "unlist(dplyr::summarise(d, dplyr::across(c(marks, hours), ~ mean(.x, na.rm = TRUE))))"),
    ("table", "bind_rows", "table.add_rows_from(other_table)", "table.count_rows()",
     "nrow(dplyr::bind_rows(left, more))"),
    ("table", "inner_join", 'table.join_with(other_table, using="name")', "table.count_rows()",
     'nrow(dplyr::inner_join(left, right, by = "name"))'),
    ("table", "left_join", 'table.join_with(other_table, using="name", keep="all rows from this table")',
     "table.count_rows()", 'nrow(dplyr::left_join(left, right, by = "name"))'),
    ("table", "anti_join", 'table.remove_rows_found_in(other_table, using="name")', "@name",
     'dplyr::anti_join(left, right, by = "name")$name'),
    ("table", "semi_join", 'table.keep_rows_found_in(other_table, using="name")', "@name",
     'dplyr::semi_join(left, right, by = "name")$name'),
    ("table", "drop_na", "table.remove_rows_with_empty_cells_in()", "@name", "tidyr::drop_na(d)$name"),
    ("table", "replace_na", 'table.fill_empty_cells_in("price", with_value=0)', "@price", "tidyr::replace_na(d$price, 0)"),
    ("table", "separate", 'table.split_column("name", separator=" ", into=["first_name", "last_name"])', "@first_name",
     'tidyr::separate(d, name, c("a", "b"), sep = " ", extra = "merge")$a'),
    ("table", "str_detect", 'table.keep_rows_where("name", contains="an")', "@name",
     'd$name[stringr::str_detect(d$name, "an")]'),
    ("table", "str_replace_all", 'table.replace_text_in("name", "Mr ", with_value="")', "@name",
     'stringr::str_replace_all(d$name, "Mr ", "")'),
    ("table", "str_length", 'table.add_column("letters", "length(name)")', "@letters", "stringr::str_length(d$name)"),
    ("table", "str_sub", 'table.add_column_with_part_of_text("code", from_column="sample_id", characters=[1, 4])',
     "@code", "stringr::str_sub(d$sample_id, 2, 4)"),
    ("table", "str_extract", 'table.add_column_with_part_of_text("number", from_column="sample_id", '
     'matches_pattern="[0-9]+")', "@number", 'stringr::str_extract(d$sample_id, "[0-9]+")'),
    ("table", "str_to_upper", 'table.turn_into_uppercase("name")', "@name", "stringr::str_to_upper(d$name)"),
    ("table", "str_to_lower", 'table.turn_into_lowercase("name")', "@name", "stringr::str_to_lower(d$name)"),
    ("table", "str_to_title", 'table.turn_into_title_case("name")', "@name", "stringr::str_to_title(d$name)"),
    ("table", "mdy", 'table.turn_into_dates("when", order="month day year")', "@when", "as.character(lubridate::mdy(d$when))"),
    ("table", "floor_date", 'table.round_dates_in("date", down_to="month")', "@date",
     'as.character(lubridate::floor_date(as.Date(d$date), "month"))'),
    ("table", "ceiling_date", 'table.round_dates_in("date", up_to="month")', "@date",
     'as.character(lubridate::ceiling_date(as.Date(d$date), "month", change_on_boundary = FALSE))'),
    # base R
    ("table", "complete.cases", "table.remove_rows_with_empty_cells_in()", "@name", "d$name[complete.cases(d)]"),
    ("table", "na.omit", "table.remove_rows_with_empty_cells_in()", "@name", "na.omit(d)$name"),
    ("table", "is.na", 'table.add_is_empty_column("no_price", from_column="price")', "@no_price", "is.na(d$price)"),
    ("table", "sd", 'table.find_standard_deviation_of("marks")', "", "sd(d$marks, na.rm = TRUE)"),
    ("table", "IQR", SHOWN + 'interquartile range"])', "last_column(answer)", "IQR(d$marks, na.rm = TRUE)"),
    ("table", "colMeans", 'table.find_average_of(["marks", "hours"])', "numbers_in(answer)",
     'colMeans(d[c("marks", "hours")], na.rm = TRUE)'),
    ("table", "colSums", 'table.find_total_of(["marks", "hours"])', "numbers_in(answer)",
     'colSums(d[c("marks", "hours")], na.rm = TRUE)'),
    ("table", "rowMeans", 'table.add_row_summary_column("average", columns=["pain_week_0", "pain_week_4"], '
     'show="average")', "@average", 'rowMeans(d[c("pain_week_0", "pain_week_4")], na.rm = TRUE)'),
    ("table", "rowSums", 'table.add_row_summary_column("total", columns=["pain_week_0", "pain_week_4"], show="total")',
     "@total", 'rowSums(d[c("pain_week_0", "pain_week_4")], na.rm = TRUE)'),
    ("table", "cummean", 'table.add_running_column("average_so_far", from_column="sales", show="average")',
     "@average_so_far", "dplyr::cummean(d$sales)"),
    ("table", "nrow", "table.count_rows()", "", "nrow(d)"),
    ("table", "ncol", "table.count_columns()", "", "ncol(d)"),
    ("table", "names", "table.get_column_names()", "", "names(d)"),
    ("table", "table", 'table.count_each("class")', 'sorted(of(answer, "count"))', "sort(as.vector(table(d$class)))"),
    ("table", "prop.table", 'table.count_each("class", in_percent=True)', 'sorted(of(answer, "percent"))',
     "sort(round(as.vector(prop.table(table(d$class))) * 100, 1))"),
    ("table", "paste", 'table.add_column("name_and_class", by_joining_text=["name", "class"], separator=" ")',
     "@name_and_class", "paste(d$name, d$class)"),
    ("table", "toupper", 'table.turn_into_uppercase("name")', "@name", "toupper(d$name)"),
    ("table", "tolower", 'table.turn_into_lowercase("name")', "@name", "tolower(d$name)"),
    ("table", "trimws", 'table.remove_extra_spaces_in("name")', "@name", "trimws(d$name)"),
    ("table", "gsub", 'table.replace_text_in("name", "Mr ", with_value="")', "@name", 'gsub("Mr ", "", d$name)'),
    ("table", "grepl", 'table.keep_rows_where("name", contains="an")', "@name", 'd$name[grepl("an", d$name)]'),
    ("table", "nchar", 'table.add_column("letters", "length(name)")', "@letters", "nchar(d$name)"),
    ("table", "substr", 'table.add_column_with_part_of_text("code", from_column="sample_id", characters=[1, 4])',
     "@code", "substr(d$sample_id, 2, 4)"),
    ("table", "strsplit", 'table.split_into_rows("genes", separator=";")', "@genes",
     'unlist(strsplit(d$genes, ";", fixed = TRUE))'),
    ("table", "signif", 'table.round_numbers_in("marks", significant_figures=2)', "@marks", "signif(d$marks, 2)"),
    ("table", "rbind", "table.add_rows_from(other_table)", "@name", "rbind(left, more)$name"),
    ("table", "residuals", 'table.add_predicted_column("marks", using=["hours"], show="residuals")',
     "[v for v in last_column(table) if v == v]", "residuals(lm(marks ~ hours, d))"),
    ("numbers", "length", "numbers.count()", "", "length(x)"),
    ("numbers", "rev", "numbers.reverse()", "", "rev(x)"),
    ("numbers", "rep", "block.repeat_whole_block(3)", "", "rep(x, 3)"),
    ("numbers", "range", 'numbers.find_summary(show=["smallest", "biggest"])', "last(answer, 2)",
     "range(x, na.rm = TRUE)"),
    ("numbers", "which.max", "numbers.find_where_biggest()", "answer + 1", "which.max(x)"),
    ("numbers", "which.min", "numbers.find_where_smallest()", "answer + 1", "which.min(x)"),
    ("numbers", "which", "numbers.find_positions_where(is_above=30)", "[p + 1 for p in flat(answer)]", "which(x > 30)"),
    ("numbers", "order", 'numbers.sort(show="positions")', "[p + 1 for p in flat(answer)]", "order(x)"),
]

# the pointer's own words where simplydata's default is not the original's
SAID = {("table", "mode"): "the smallest", ("table", "value_counts"): "dropna=False", ("table", "pct_change"): "in percent",
        ("table", "zscore"): "n - 1", ("numpy", "std"): "n - 1", ("numpy", "nanstd"): "n - 1", ("numpy", "var"): "n - 1",
        ("numpy", "unique"): "numbers.sort()", ("numpy", "bincount"): "a 0 for each whole number that is missing",
        ("stats", "median_abs_deviation"): "1.4826", ("stats", "variation"): "ddof=1", ("stats", "gzscore"): "ddof=1",
        ("stats", "skew"): "bias=False", ("table", "ttest_ind"): 'test_method="student"',
        ("dates", "dayofweek"): "pandas has Monday 0", ("stats", "percentileofscore"): 'kind="weak"', ("table", "duplicated"): "keep=False",
        ("table", "substr"): "counted from 0", ("numbers", "which.max"): "R counts from 1",
        ("numbers", "which.min"): "R counts from 1"}


def pointer(space, name):
    """What sdata.help says for the name: from its own list, or from the lists that list falls back on."""
    for kind in (space, *NAMESPACE_FALLBACK.get(space, ())):
        if name in OTHER_NAMES[kind]:
            return OTHER_NAMES[kind][name]
    raise AssertionError(f"{space}.{name} is no other name")


def flat(value):
    """Any answer as one plain list, empty values as None, dates as text."""
    if isinstance(value, dict):
        value = list(value.values())
    for turn in ("as_pandas", "as_numpy"):
        if hasattr(value, turn):
            value = getattr(value, turn)()
    if isinstance(value, pd.DataFrame):
        value = [v for row in value.itertuples(index=False) for v in row]
    if isinstance(value, (pd.Series, pd.Index)):
        value = value.astype(object).tolist()
    if isinstance(value, (np.ndarray, np.generic)):
        value = value.tolist()
    if isinstance(value, (list, tuple)):
        return [v for item in value for v in flat(item)]
    if value is None or value is pd.NA or value is pd.NaT or (isinstance(value, float) and math.isnan(value)):
        return [None]
    if isinstance(value, (pd.Timestamp, dt.datetime, dt.date)):
        return [pd.Timestamp(value).isoformat()]
    return [value]


def same(ours, theirs):
    ours, theirs = flat(ours), flat(theirs)
    return len(ours) == len(theirs) and all(
        a == b or (all(isinstance(v, (int, float, complex)) for v in (a, b)) and bool(np.isclose(a, b, rtol=1e-9, atol=1e-12)))
        for a, b in zip(ours, theirs, strict=True))


def run_the_pointer(space, name, call, read, whole_numbers):
    """The call of the pointer, run as it is written, and what `read` finds afterwards."""
    written = pointer(space, name)
    for piece in call.split(", then "):
        assert piece in written, f"the pointer of {space}.{name} does not write {piece}: {written}"
    assert SAID.get((space, name), "") in written
    data = pd.DataFrame(DATA)
    if "other_table" in call:
        data = pd.DataFrame(LEFT)
    if '"height"' in call:
        data["height"] = 1
    if "gather_into_rows" in call:
        data = pd.DataFrame(WIDE)
    if "spread_into_columns" in call:
        data = pd.DataFrame(LONG)
    if '"Maths"' in call:
        data = pd.DataFrame(SCORES)
    if name == "ttest_ind":
        data = data[data["class"] != "C"]
    scope = {"sdata": sdata, "table": sdata.table(data), "numbers": sdata.number_list(K if whole_numbers else X),
             "grid": sdata.number_grid(GRID), "block": sdata.number_block(X), "other_numbers": sdata.number_list(OTHER), "flat": flat,
             "other_table": sdata.table(MORE if "add_rows_from" in call else RIGHT)}
    table = scope["table"]
    scope.update(
        col=lambda name: table.as_pandas()[name].tolist(), of=lambda answer, name: answer.as_pandas()[name].tolist(),
        names=lambda answer: answer.as_pandas()["name"].tolist(), sorted_rows=sorted_rows,
        last_column=lambda answer: answer.as_pandas().iloc[:, -1].tolist(),
        last=lambda answer, n: answer.as_pandas().iloc[0, -n:].tolist(),
        numbers_in=lambda answer: [v for v in flat(answer) if isinstance(v, (int, float))])
    with contextlib.redirect_stdout(io.StringIO()):
        for piece in call.split(", then "):
            scope["answer"] = eval(piece, scope)
            if piece.startswith("table.get_column("):
                scope["numbers"] = scope["answer"]
        return flat(scope["col"](read[1:]) if read.startswith("@") else eval(read or "answer", scope))


def sorted_rows(frame):
    frame = frame.as_pandas() if hasattr(frame, "as_pandas") else frame
    return sorted((tuple(flat(list(row))) for row in frame.itertuples(index=False)), key=str)


WIDE = {"day": [1, 2, 3], "temperature": [8.3, NAN, 11.0], "rain": [0.0, 4.5, 0.0]}
SCORES = {"Maths": [61, 73, 55, 80, 66, 90, 48, 73, 59, 70, 64], "Science": [66, 71, 63, 95, 77, 91, 60, 87, 70, 76, 79]}


@pytest.mark.parametrize("space, name, call, read, original", PYTHON, ids=[f"{c[0]}.{c[1]}" for c in PYTHON])
def test_the_word_does_what_the_python_name_does(space, name, call, read, original, request):
    if name == "wilcoxon":  # R gives the exact p-value with tied values; without R it is the normal approximation
        request.getfixturevalue("needs_r_4_6")
    whole_numbers = original.startswith("k: ")
    ours = run_the_pointer(space, name, call, read, whole_numbers)
    theirs = flat(eval(original.removeprefix("k: "), {
        "np": np, "pd": pd, "stats": stats, "df": pd.DataFrame(DATA), "x": np.array(X, float), "k": np.array(K),
        "other": np.array(OTHER), "g": np.array(GRID), "left": pd.DataFrame(LEFT), "right": pd.DataFrame(RIGHT),
        "more": pd.DataFrame(MORE), "wide": pd.DataFrame(WIDE), "long": pd.DataFrame(LONG),
        "scores": pd.DataFrame(SCORES), "sorted_rows": sorted_rows}))
    assert same(ours, theirs), f"{space}.{name}: {call} gives {ours}, {original} gives {theirs}"


@pytest.fixture(scope="module")
def r_answers(tmp_path_factory):
    """Every original of R, run in one go: {name: its answer, or None when its package is not installed}."""
    if shutil.which("Rscript") is None:
        pytest.skip("R is not installed")
    folder = tmp_path_factory.mktemp("r")
    for file, data in (("d", DATA), ("left", LEFT), ("right", RIGHT), ("more", MORE)):
        pd.DataFrame(data).to_csv(folder / f"{file}.csv", index=False)
    lines = [f'{file} <- read.csv("{file}.csv", na.strings = "", stringsAsFactors = FALSE)'
             for file in ("d", "left", "right", "more")]
    lines.append("x <- c(" + ", ".join("NA" if v != v else repr(v) for v in X) + "); out <- list()")
    for i, (*_, original) in enumerate(R, 1):
        needs = [f'requireNamespace("{p}", quietly = TRUE)' for p in ("dplyr", "tidyr", "stringr", "lubridate")
                 if f"{p}::" in original]
        lines.append(f"out[[{i}]] <- if ({' && '.join(needs) or 'TRUE'}) list(as.vector({original})) else list()")
    lines.append('writeLines(jsonlite::toJSON(out, digits = NA, na = "null"), "out.json")')
    (folder / "ask.R").write_text("\n".join(lines), encoding="utf-8")
    done = subprocess.run(["Rscript", "ask.R"], cwd=folder, capture_output=True, text=True, timeout=300)
    if "jsonlite" in done.stderr and "no package" in done.stderr:
        pytest.skip("R jsonlite is not installed")
    assert done.returncode == 0, done.stderr[-2000:]
    return json.loads((folder / "out.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("line", range(len(R)), ids=[f"{c[0]}.{c[1]}" for c in R])
def test_the_word_does_what_the_r_name_does(line, r_answers):
    space, name, call, read, original = R[line]
    if not r_answers[line]:
        pytest.skip(f"the R package of {original} is not installed")
    ours = [v[:10] if isinstance(v, str) and v.endswith("T00:00:00") else v
            for v in run_the_pointer(space, name, call, read, False)]
    assert same(ours, r_answers[line]), f"{name}: {call} gives {ours}, R {original} gives {flat(r_answers[line])}"


def test_two_hundred_names_are_compared():
    names = [(line[0], line[1]) for line in PYTHON + R]
    assert len(names) == len(set(names)) and len(names) >= 200, len(names)
