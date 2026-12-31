"""Real-chains fixes (2026-11-30): the names and decisions approved in design_evidence_private/
real_chains_names_2026-11-30.md, the existing words that do the replay's jobs, and the small faults of the replay.

Each test fails on ab7975f (the commit this batch starts from). Numbers are checked against the parent package
(statsmodels, SciPy, pandas, seaborn's own drawing) on the same data.
"""

from __future__ import annotations

import contextlib
import io
import pickle
import warnings

import matplotlib
import numpy as np
import pandas as pd
import pytest

import simplydata as sdata
from simplydata import SimplydataError

matplotlib.use("Agg")


def table_of(name):
    return sdata.table(sdata.get_example(name))


def quiet(call, *args, **kwargs):
    with contextlib.redirect_stdout(io.StringIO()):
        return call(*args, **kwargs)


def column(table, name):
    return [None if v is None or (isinstance(v, float) and v != v) else v for v in table.as_pandas()[name].tolist()]


@pytest.fixture(autouse=True)
def _close_charts():
    yield
    import matplotlib.pyplot as plt

    plt.close("all")


# ================================================================== A. the 10 approved names
# ---------------------------------------------------------------- table.run (pandas pipe), D4
def test_run_hands_the_table_and_the_other_arguments_to_the_function(capsys):
    table = table_of("marks")
    seen = {}

    def keep_top(rows, how_many, by="marks"):
        seen["rows"], seen["how_many"], seen["by"] = rows, how_many, by
        return rows.keep_biggest_rows(how_many, by=by)

    result = table.run(keep_top, 3, by="hours")
    assert seen["rows"] is table and seen["how_many"] == 3 and seen["by"] == "hours"
    assert result is table and len(result.as_pandas()) == 3
    assert "Ran keep_top() on the table" in capsys.readouterr().out
    # the chain goes on, as pandas df.pipe(f).mean()
    average = quiet(lambda: table_of("marks").run(keep_top, 3).find_average_of("marks"))
    want = table_of("marks").as_pandas().nlargest(3, "marks", keep="first")["marks"].mean()
    assert average == pytest.approx(want)


def test_run_gives_back_what_the_function_gives_back_and_says_its_errors():
    table = table_of("marks")
    assert quiet(table.run, lambda rows: 42) == 42
    with pytest.raises(SimplydataError, match="needs the function itself"):
        table.run("keep_top")
    with pytest.raises(SimplydataError, match=r"broken\(\) stopped:\n  ZeroDivisionError"):
        def broken(rows):
            return 1 / 0
        quiet(table.run, broken)


def test_pipe_points_to_run():
    from simplydata._errors import MissingWordError

    with pytest.raises(MissingWordError, match=r"table\.run\(my_function"):
        table_of("marks").pipe  # noqa: B018 - the pointer is the point


# ---------------------------------------------------------------- make_date(year, month, day)
@pytest.mark.parametrize("fast", [False, True])
def test_make_date_builds_dates_as_pandas_to_datetime(fast):
    data = {"year": [2024, 2025, 2026], "month": [2, 12, 7], "day": [29, 31, 1]}
    table = sdata.table(pd.DataFrame(data))
    if fast:
        table = sdata.table(table.as_polars())
    quiet(table.add_column, "date", "make_date(year, month, day)")
    want = pd.to_datetime(pd.DataFrame(data)).dt.date.tolist()
    got = [pd.Timestamp(v).date() for v in table.as_pandas()["date"]]
    assert got == want
    quiet(table.add_column, "first", "make_date(year, month, 1)")
    assert [pd.Timestamp(v).day for v in table.as_pandas()["first"]] == [1, 1, 1]


def test_make_date_keeps_an_empty_part_empty_and_stops_on_a_date_that_does_not_exist():
    table = sdata.table({"year": [2024.0, None], "month": [1, 2], "day": [5, 3]})
    quiet(table.add_column, "date", "make_date(year, month, day)")
    assert pd.isna(table.as_pandas()["date"].iloc[1])
    with pytest.raises(SimplydataError, match=r"does not exist \(row 0: year 2026, month 4, day 31\)"):
        sdata.table({"year": [2026], "month": [4], "day": [31]}).add_column("d", "make_date(year, month, day)")


# ---------------------------------------------------------------- counted_in="months", D6
@pytest.mark.parametrize("fast", [False, True])
def test_counted_in_months_counts_whole_calendar_months_as_an_age(fast):
    """D6: as R lubridate interval(start, end) %/% months(1): 31 January to 28 February is 0 months (dateutil's
    relativedelta would say 1, since it moves 31 January to the month's last day)."""
    start = ["2026-01-31", "2020-01-15", "2020-03-31", "2026-05-10"]
    end = ["2026-02-28", "2021-01-14 10:00", "2020-02-29", "2026-05-10"]
    table = sdata.table({"start": start, "end": end})
    if fast:
        table = sdata.table(table.as_polars())
    quiet(lambda: table.turn_into_dates("start").turn_into_dates("end"))
    quiet(table.add_column, "months", by_subtracting=["end", "start"], counted_in="months")
    assert column(table, "months") == [0, 11, -1, 0]


# ---------------------------------------------------------------- drawn_as="boxes in boxes"
def test_boxes_in_boxes_draws_seaborn_boxenplot():
    import seaborn as sns
    from matplotlib.figure import Figure

    chart = sdata.chart(sdata.get_example("marks")).draw_boxes(x="class", y="marks", drawn_as="boxes in boxes")
    ax = chart.as_matplotlib().axes[0]
    own = Figure().subplots()
    sns.boxenplot(data=table_of("marks").as_pandas(), x="class", y="marks", ax=own)
    assert len(ax.collections) == len(own.collections) > 0
    with pytest.raises(SimplydataError, match="takes no notched="):
        sdata.chart(sdata.get_example("marks")).draw_boxes(x="class", y="marks", drawn_as="boxes in boxes",
                                                            notched=True)


# ---------------------------------------------------------------- with_fit_lines=True
def test_all_pairs_with_fit_lines_draws_the_least_squares_line_of_each_group():
    data = table_of("marks").as_pandas()
    pairs = sdata.draw_all_pairs(sdata.get_example("marks"), colour="class", with_fit_lines=True)
    fig = pairs.as_matplotlib()
    ax = fig.axes[1]  # row 0 (hours), column 1 (marks): x = marks, y = hours
    lines = [line for line in ax.get_lines() if len(line.get_xdata()) > 2]
    assert len(lines) == 3
    slopes = sorted(np.polyfit(np.asarray(l.get_xdata(), float), np.asarray(l.get_ydata(), float), 1)[0]
                    for l in lines)
    want = sorted(np.polyfit(g["marks"], g["hours"], 1)[0] for _, g in data.groupby("class"))
    assert slopes == pytest.approx(want, rel=1e-6)
    plain = sdata.draw_all_pairs(sdata.get_example("marks"), colour="class").as_matplotlib()
    assert not [line for line in plain.axes[1].get_lines() if len(line.get_xdata()) > 2]


# ---------------------------------------------------------------- is_one_of_most_common / is_not_one_of_most_common, D5
def test_keep_rows_of_the_most_common_values_keeps_ties_and_says_so(capsys):
    values = ["a", "a", "a", "b", "b", "c", "c", "d", "e", None]
    table = sdata.table({"c": values})
    table.keep_rows_where("c", is_one_of_most_common=2)
    out = capsys.readouterr().out
    assert column(table, "c") == ["a", "a", "a", "b", "b", "c", "c"]
    assert "3 values, because 2nd place is shared by 2 values" in out
    # no tie: the same rows as pandas df[df.c.isin(df.c.value_counts().index[:1])]
    df = pd.DataFrame({"c": values})
    table = sdata.table({"c": values})
    quiet(table.keep_rows_where, "c", is_one_of_most_common=1)
    assert column(table, "c") == df[df.c.isin(df.c.value_counts().index[:1])]["c"].tolist()
    table = sdata.table({"c": values})
    quiet(table.remove_rows_where, "c", is_one_of_most_common=1)
    assert column(table, "c") == ["b", "b", "c", "c", "d", "e", None]


def test_replace_values_not_among_the_most_common_lumps_them_as_forcats():
    values = ["a", "a", "a", "b", "b", "c", "d", None]
    table = sdata.table({"c": values})
    quiet(table.replace_values_in, "c", is_not_one_of_most_common=2, with_value="Other")
    assert column(table, "c") == ["a", "a", "a", "b", "b", "Other", "Other", None]
    with pytest.raises(SimplydataError, match="a whole number of 1 or more"):
        sdata.table({"c": values}).replace_values_in("c", is_not_one_of_most_common=0, with_value="Other")


# ---------------------------------------------------------------- robust_errors="school", D1
def test_robust_errors_by_a_column_are_statsmodels_cluster_robust_errors(capsys):
    import statsmodels.api as sm

    table = table_of("school")
    result = table.explain("marks", using=["hours"], robust_errors="school")
    out = capsys.readouterr().out
    assert 'errors that allow rows of the same "school" to be alike' in out and "12 groups" in out
    df = table.as_pandas()
    fit = sm.OLS(df["marks"], sm.add_constant(df["hours"])).fit(
        cov_type="cluster", cov_kwds={"groups": pd.factorize(df["school"])[0]})
    # one row per term (the fit measures are show="how well it fits" since 2026-12-01)
    assert result.as_pandas()["standard error"].tolist() == pytest.approx(fit.bse.tolist(), rel=1e-9)


def test_robust_errors_take_the_statsmodels_kinds_and_refuse_an_unknown_column():
    import statsmodels.api as sm

    table = table_of("school")
    result = quiet(table.explain, "marks", using=["hours"], robust_errors="HC1")
    df = table.as_pandas()
    fit = sm.OLS(df["marks"], sm.add_constant(df["hours"])).fit(cov_type="HC1")
    assert result.as_pandas()["standard error"].tolist() == pytest.approx(fit.bse.tolist(), rel=1e-9)
    with pytest.raises(SimplydataError, match='"nope" is not a column of the table'):
        table.explain("marks", using=["hours"], robust_errors="nope")


def test_cov_type_points_to_robust_errors():
    with pytest.raises(SimplydataError, match='robust_errors="school" for cov_type="cluster"'):
        table_of("school").explain("marks", using=["hours"], cov_type="cluster")


# ---------------------------------------------------------------- show="changes in chance", D2
def test_changes_in_chance_are_statsmodels_average_marginal_effects(capsys):
    import statsmodels.api as sm

    table = table_of("school")
    result = table.explain("passed", using=["hours", "breakfast"], outcome="yes or no", show="changes in chance")
    assert "average marginal effects" in capsys.readouterr().out
    df = table.as_pandas()
    X = sm.add_constant(pd.DataFrame({"hours": df["hours"], "breakfast": (df["breakfast"] == "yes").astype(float)}))
    margins = sm.Logit((df["passed"] == "yes").astype(float), X).fit(disp=0).get_margeff(at="overall", dummy=True)
    got = result.as_pandas()
    assert got["change in chance"].tolist() == pytest.approx(list(margins.margeff), rel=1e-6)
    assert got["standard error"].tolist() == pytest.approx(list(margins.margeff_se), rel=1e-5)
    with pytest.raises(SimplydataError, match='is for outcome="yes or no"'):
        table.explain("marks", using=["hours"], show="changes in chance")


# ---------------------------------------------------------------- with_picture=True, D3; shuffling 3 groups; bootstrap
def test_shuffling_three_groups_is_the_permutation_f_test_of_scipy():
    from scipy import stats

    table = table_of("school")
    result = quiet(table.compare_averages_of, "marks", for_each_group_in="class", p_value_by="shuffling",
                   shuffles=999)
    df = table.as_pandas()
    groups = [g["marks"].to_numpy(float) for _, g in sorted(df.groupby("class"), key=lambda kv: kv[0])]

    def welch_f(*samples, axis=-1):
        return stats.f_oneway(*samples, equal_var=False, axis=axis).statistic

    want = stats.permutation_test(groups, welch_f, permutation_type="independent", n_resamples=999,
                                  alternative="greater", vectorized=True, rng=np.random.default_rng(1)).pvalue
    assert result.as_pandas()["p-value"].iloc[0] == pytest.approx(want)


def test_with_picture_gives_back_the_chart_of_the_shuffled_results():
    table = table_of("school")
    chart = quiet(table.compare_averages_of, "marks", for_each_group_in="breakfast", p_value_by="shuffling",
                  with_picture=True, shuffles=999)
    assert getattr(chart, "_is_simplydata_chart", False) or type(chart).__name__ == "Chart"
    ax = chart.as_matplotlib().axes[0]
    assert sum(p.get_height() for p in ax.patches if hasattr(p, "get_height")) == pytest.approx(999)
    with pytest.raises(SimplydataError, match='goes with p_value_by="shuffling"'):
        table.compare_averages_of("marks", for_each_group_in="breakfast", with_picture=True)


def test_bootstrap_test_of_one_average_follows_infer_with_scipy_draws():
    from scipy import stats

    table = table_of("school")
    result = quiet(table.compare_average_to, "marks", 49, p_value_by="bootstrap", resamples=999)
    values = table.as_pandas()["marks"].to_numpy(float)
    moved = values - values.mean() + 49
    draws = stats.bootstrap((moved,), np.mean, n_resamples=999, method="percentile", vectorized=True,
                            rng=np.random.default_rng(1)).bootstrap_distribution
    want = min(1.0, 2 * min(np.mean(draws >= values.mean()), np.mean(draws <= values.mean())))
    got = result.as_pandas()
    assert got["p-value"].iloc[0] == pytest.approx(want)
    assert got["p-value by"].iloc[0] == "bootstrap, 999 resamples, seed 1"
    chart = quiet(table.compare_average_to, "marks", 49, p_value_by="bootstrap", resamples=999, with_picture=True)
    assert type(chart).__name__ == "Chart"


def test_a_bootstrap_test_with_no_draw_as_far_out_says_what_that_means(capsys):
    table_of("school").compare_average_to("marks", 0, p_value_by="bootstrap", resamples=99)
    said = capsys.readouterr().out
    assert "None of the 99 averages drawn as if" in said and "99 draws cannot say how small" in said
    table_of("school").compare_average_to("marks", 49, p_value_by="bootstrap", resamples=99)
    assert "None of the 99 averages" not in capsys.readouterr().out


# ---------------------------------------------------------------- D7: a plain number unpacked like SciPy
def test_a_plain_correlation_stays_a_number_and_unpacking_it_points_to_the_result_table():
    table = table_of("marks")
    r = quiet(table.find_correlation_between, "hours", "marks")
    want = table.as_pandas()[["hours", "marks"]].corr().iloc[0, 1]
    assert r == pytest.approx(want) and r + 1 == pytest.approx(want + 1) and isinstance(r, float)
    assert type(pickle.loads(pickle.dumps(r))) is float
    with pytest.raises(SimplydataError, match=r'show="result table"\)'):
        r, p = r  # noqa: F841 - the SciPy habit
    with pytest.raises(AttributeError, match=r"result\.get_column\(\"p-value\"\)"):
        r.pvalue  # noqa: B018


# ---------------------------------------------------------------- D9: no column = every number column
def test_no_column_means_every_number_column_as_pandas_numeric_only(capsys):
    table = table_of("school")
    df = table.as_pandas()
    numbers = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]
    result = table.find_average_of(for_each_group_in="class")
    assert f"every number column is used: {', '.join(numbers)}" in capsys.readouterr().out
    want = df.groupby("class")[numbers].mean()
    got = result.as_pandas().set_index("class")
    for c in numbers:
        assert got[c].tolist() == pytest.approx(want[c].tolist())  # D7 extended: each column keeps its name
    totals = quiet(table.find_total_of)
    assert totals.as_pandas().iloc[0].tolist() == pytest.approx(df[numbers].sum().tolist())
    summary = quiet(table.find_summary_of, show=["average"])
    assert summary.as_pandas()["average"].tolist() == pytest.approx(df[numbers].mean().tolist())
    corr = quiet(table.find_correlation_between)
    assert corr.as_pandas().set_index("column").loc[numbers, numbers].to_numpy() == pytest.approx(
        df[numbers].corr().to_numpy())
    filled = table_of("school")
    quiet(filled.fill_empty_cells_in, with_the="median")
    assert filled.as_pandas()["sleep"].tolist() == pytest.approx(df["sleep"].fillna(df["sleep"].median()).tolist())


def test_several_number_columns_one_after_the_other_with_groups_named():
    table = table_of("school")
    result = quiet(table.find_average_of, "marks", "hours", for_each_group_in="class")
    want = table.as_pandas().groupby("class")[["marks", "hours"]].mean()
    got = result.as_pandas().set_index("class")
    assert got["marks"].tolist() == pytest.approx(want["marks"].tolist())  # D7 extended: names kept
    assert got["hours"].tolist() == pytest.approx(want["hours"].tolist())


# ================================================================== B. existing words that do the replay's jobs
def test_count_bars_stacked_percent_make_each_stack_100():
    chart = sdata.chart(sdata.get_example("fruit")).draw_count_bars(x="fruit", colour="shop", stacked="percent")
    ax = chart.as_matplotlib().axes[0]
    totals = {}
    for patch in ax.patches:
        place = round(patch.get_x() + patch.get_width() / 2, 6)
        totals[place] = totals.get(place, 0) + patch.get_height()
    assert totals and all(v == pytest.approx(100) for v in totals.values())


def test_count_bars_ordered_by_count_with_order_x():
    data = table_of("fruit").as_pandas()
    chart = sdata.chart(sdata.get_example("fruit")).draw_count_bars(x="fruit").order_x(biggest_first=True)
    ax = chart.as_matplotlib().axes[0]
    names = [t.get_text() for t in ax.get_xticklabels()]
    assert names == [str(v) for v in data["fruit"].value_counts().index]


def test_density_filled_colours_the_area():
    from matplotlib.collections import PolyCollection

    chart = sdata.chart(sdata.get_example("marks")).draw_density(x="marks", colour="class", filled=True)
    ax = chart.as_matplotlib().axes[0]
    assert len([c for c in ax.collections if isinstance(c, PolyCollection)]) == 3
    with pytest.raises(SimplydataError, match="filled=True"):
        sdata.chart(sdata.get_example("marks")).draw_density(x="marks", fill=True)


def test_qq_dots_against_another_column_as_r_qqplot():
    data = pd.DataFrame({"a": [5.0, 1.0, 3.0, 2.0, 4.0, 9.0], "b": [2.0, 8.0, 4.0, None, 6.0, 10.0]})
    chart = sdata.chart(sdata.table(data)).draw_qq_dots("a", against="b")
    ax = chart.as_matplotlib().axes[0]
    dots = ax.collections[0].get_offsets()
    a = np.sort(data["a"].to_numpy())
    want_a = np.interp(np.linspace(1, 6, 5), np.arange(1, 7), a)  # R approx(1:6, sort(a), n = 5)
    assert np.asarray(dots[:, 0]) == pytest.approx(want_a)
    assert np.asarray(dots[:, 1]) == pytest.approx(np.sort(data["b"].dropna().to_numpy()))


def test_every_five_minutes_as_pandas_resample():
    times = pd.date_range("2026-01-01 08:00", periods=30, freq="1min")
    data = pd.DataFrame({"time": times, "count": np.arange(30)})
    table = sdata.table(data)
    result = quiet(table.find_total_of, "count", for_each_group_in="time", every="5 minutes")
    want = data.set_index("time")["count"].resample("5min").sum()
    assert result.as_pandas()["count"].tolist() == want.tolist()


def test_change_between_dates_in_days():
    table = sdata.table({"date": ["2026-01-01", "2026-01-04", "2026-02-01"]})
    quiet(table.turn_into_dates, "date")
    quiet(table.add_change_column, "gap", from_column="date")
    assert column(table, "gap") == [None, 3, 28]


def test_rolling_own_function_gets_numpy_numbers_and_show_points_to_by_running():
    table = sdata.table({"x": [1.0, 2.0, 3.0, 4.0]})
    quiet(table.add_rolling_column, "m", from_column="x", window=2, by_running=lambda v: v.mean())
    assert column(table, "m") == [None, 1.5, 2.5, 3.5]

    def spread(values):
        return values.max() - values.min()

    with pytest.raises(SimplydataError, match=r"by_running=spread"):
        table.add_rolling_column("s", from_column="x", window=2, show=spread)


def test_numbers_on_bars_written_as_the_ticks():
    data = pd.DataFrame({"fruit": ["apple", "pear"], "count": [12500.0, 3000.0]})
    chart = (sdata.chart(sdata.table(data)).draw_bars(x="fruit", y="count", show="total")
             .write_numbers_on_bars("thousands", ending_with=" kg"))
    texts = [t.get_text() for t in chart.as_matplotlib().axes[0].texts if t.get_text()]
    assert texts == ["12,500 kg", "3,000 kg"]


def test_correlation_table_draws_as_a_heatmap_with_its_names():
    correlations = quiet(table_of("marks").find_correlation_between, "hours", "marks", "height")
    chart = correlations.start_chart().draw_heatmap(with_numbers=True)
    ax = chart.as_matplotlib().axes[0]
    assert [t.get_text() for t in ax.get_yticklabels()] == ["hours", "marks", "height"]


@pytest.mark.parametrize("call, text", [
    (lambda: sdata.chart(sdata.get_example("marks")).draw_boxes(x="class", y="marks", kind="boxen"),
     'drawn_as="boxes in boxes"'),
    (lambda: sdata.chart(sdata.get_example("fruit")).draw_count_bars(x="fruit", colour="shop", position="fill"),
     'stacked="percent"'),
    (lambda: sdata.chart(sdata.get_example("marks")).draw_density(x="marks", fill=True), "filled=True"),
    (lambda: sdata.draw_all_pairs(sdata.get_example("marks"), kind="reg"), "with_fit_lines=True"),
])
def test_parent_options_point_to_the_simplydata_option(call, text):
    with pytest.raises(SimplydataError, match=text.replace("(", r"\(").replace(")", r"\)")):
        call()


@pytest.mark.parametrize("typed, text", [
    ("fct_lump", "is_not_one_of_most_common=10"), ("fct_infreq", "order_x(biggest_first=True)"),
    ("LogNorm", "log_scale=True"), ("qqplot_2samples", 'against="hours"'), ("get_margeff", 'show="changes in chance"'),
    ("vcovCL", 'robust_errors="school"'), ("difftime", "by_subtracting="), ("boxenplot", 'drawn_as="boxes in boxes"'),
    ("make_date", "make_date(year, month, day)"),
])
def test_parent_names_point_to_the_word(typed, text, capsys):
    sdata.help(typed)
    assert text in capsys.readouterr().out


# ================================================================== C. small faults of the replay
def test_several_lines_at_x_stop_and_show_one_step_each():
    with pytest.raises(SimplydataError, match=r"draw_line_at_x\(2\)\.draw_line_at_x\(4\)\.draw_line_at_x\(6\)"):
        sdata.chart(sdata.get_example("marks")).draw_dots(x="hours", y="marks").draw_line_at_x(2, 4, 6)


def test_label_legend_on_a_colour_scale_points_to_label_colour_bar():
    chart = sdata.chart(sdata.get_example("fruit")).draw_heatmap(x="shop", y="fruit", value="count")
    with pytest.raises(SimplydataError, match=r'chart\.label_colour_bar\("Count"\)'):  # at the word (C6)
        chart.label_legend("Count")


def test_replace_text_with_no_match_in_any_capitals_says_zero_cells(capsys):
    table = table_of("marks")
    table.replace_text_in("name", "^.a|dog", with_value="XX", capitals_matter=False)
    assert "in 0 cells of name" in capsys.readouterr().out


def test_no_raw_warnings_with_file_paths(tmp_path, capsys):
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        sdata.chart(sdata.table({"g": [1, 1, 2, 3, 3], "x": [1.0, 2.0, 3.0, 4.0, 5.5]})).draw_density(
            x="x", colour="g").save(tmp_path / "d.png")
        assert "one value only" in capsys.readouterr().out
        dates = sdata.table({"d": ["2026-01-01", "2026-02-01"], "x": [1, 2]})
        quiet(dates.turn_into_dates, "d")
        dates.save(tmp_path / "d.json")
        assert "milliseconds since 1970-01-01" in capsys.readouterr().out
        quiet(lambda: sdata.chart(sdata.get_example("marks")).draw_bars(
            x="marks", y="name", error="standard deviation", sideways=True).write_numbers_on_bars()
            .save(tmp_path / "b.png"))


def test_a_measure_empty_in_every_group_is_still_a_number_column():
    table = sdata.table({"g": ["a", "b", "c"], "x": [1.0, 2.0, 3.0]})
    result = quiet(table.find_summary_of, "x", show=["average", "standard deviation"], for_each_group_in="g")
    assert pd.api.types.is_float_dtype(result.as_pandas()["standard deviation"])
    quiet(result.round_numbers_in, ["average", "standard deviation"], 2)


@pytest.mark.parametrize("fast", [False, True])
def test_fill_with_the_average_of_each_group_as_pandas_transform(fast):
    data = pd.DataFrame({"g": ["a", "a", "b", "b", "c"], "x": [1.0, None, 5.0, None, None]})
    table = sdata.table(data)
    if fast:
        table = sdata.table(table.as_polars())
    quiet(table.fill_empty_cells_in, "x", with_the="average", for_each_group_in="g")
    want = data["x"].fillna(data.groupby("g")["x"].transform("mean"))
    assert column(table, "x") == [None if pd.isna(v) else v for v in want]


def test_a_column_taken_out_by_an_earlier_step_is_named_in_the_stop():
    table = table_of("marks")
    copy = quiet(table.remove_columns, "marks")  # noqa: F841 - the pandas habit: X = df.drop(columns=...)
    with pytest.raises(SimplydataError, match=r'The earlier step "remove .*marks.*" took "marks" out of this table'):
        table.get_column("marks")


# ================================================================== D. examples in messages are code that runs
def _example_lines(message):
    lines = message.split("\n")
    start = next(i for i, line in enumerate(lines) if line.strip().startswith(("table = sdata.get_example(",
                                                                                "chart = sdata.chart(")))
    return [line.strip() for line in lines[start:start + 2]]


@pytest.mark.parametrize("call, word", [
    (lambda t: t.sort_by(), "sort_by"),  # 'table.sort_by("marks")   (with sdata.get_example("marks"))'
    (lambda t: t.compare_average_to("marks", "sixty"), "compare_average_to"),  # 'with sdata.get_example(...): table...'
    (lambda t: t.compare_averages_of("marks"), "compare_averages_of"),
])
def test_examples_in_messages_can_be_copied_and_run(call, word, tmp_path, monkeypatch):
    with pytest.raises(SimplydataError) as found:
        call(table_of("marks"))
    message = str(found.value)
    assert "with sdata.get_example" not in message
    code = _example_lines(message)
    assert code[0].startswith("table = sdata.get_example(") and code[1].startswith(f"table.{word}(")
    monkeypatch.chdir(tmp_path)
    with contextlib.redirect_stdout(io.StringIO()):
        exec("\n".join(code), {"sdata": sdata})  # noqa: S102 - the message's own example, run as a user would
