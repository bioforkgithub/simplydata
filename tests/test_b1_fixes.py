"""Batch B1 of the road to 100 % (causes F02, F04, F05, F06, A04 of the 2026-12-01 re-measure, and the NIST StRD
replication): each test failed on the code before the fix (ccfeca1) and passes after it. Every number is checked
against the parent package (statsmodels, pandas, Polars, NumPy), never against simplydata itself."""

import math
import warnings

import numpy as np
import pandas as pd
import pytest

import simplydata as sdata
from simplydata import SimplydataError
from simplydata._errors import MissingWordError


def _quiet(word, *args, **kwargs):
    with sdata.hide_answer_lines():
        return word(*args, **kwargs)


# ---------------------------------------------------------------- 1a. explain() on an exact fit (NIST Wampler1)
def _wampler1():
    x = np.arange(21, dtype=float)
    data = {"x": x, "y": 1 + x + x ** 2 + x ** 3 + x ** 4 + x ** 5}  # NIST Wampler1: y = 1 + x + ... + x**5
    data.update({f"x{k}": x ** k for k in range(2, 6)})
    return data


def test_explain_on_an_exact_fit_gives_statsmodels_f_and_says_the_fit_is_exact(capsys):
    import statsmodels.api as sm

    data = _wampler1()
    using = ["x", "x2", "x3", "x4", "x5"]
    fit = sdata.table(data).explain("y", using=using, show="how well it fits")
    out = capsys.readouterr().out
    X = np.column_stack([np.ones(21)] + [data[c] for c in using])
    parent = sm.OLS(data["y"], X).fit(method="qr")
    assert fit.get_cell_at(row="model as a whole", column="value") == pytest.approx(parent.fvalue, rel=1e-9)
    assert fit.get_cell_at(row="model as a whole", column="p-value") == pytest.approx(parent.f_pvalue, rel=1e-6)
    assert "The fit is exact" in out


# ---------------------------------------------------------------- 1b. fit_formula without a constant (NIST NoInt1)
NOINT1 = {"x": [60.0, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70],
          "y": [130.0, 131, 132, 133, 134, 135, 136, 137, 138, 139, 140]}


def test_fit_formula_through_zero_gives_the_uncentred_r_squared_as_r_and_statsmodels(capsys):
    import statsmodels.api as sm

    got = sdata.table(NOINT1).fit_formula("y = B1*x").get_cell_at(row=0, column="R squared")
    parent = sm.OLS(NOINT1["y"], np.asarray(NOINT1["x"])[:, None]).fit().rsquared  # no constant: uncentred
    assert got == pytest.approx(parent, rel=1e-9)
    assert got == pytest.approx(0.999365492298663, rel=1e-12)  # NIST certified R squared
    assert "uncentred" in capsys.readouterr().out


def test_fit_formula_with_a_constant_keeps_the_centred_r_squared():
    import statsmodels.api as sm

    got = sdata.table(NOINT1).fit_formula("y = a + B1*x").get_cell_at(row=0, column="R squared")
    parent = sm.OLS(NOINT1["y"], sm.add_constant(np.asarray(NOINT1["x"]))).fit().rsquared
    assert got == pytest.approx(parent, rel=1e-9)


# ---------------------------------------------------------------- 1c. autocorrelation from 2 readings (NIST NumAcc1)
def test_find_autocorrelation_of_takes_three_readings_as_statsmodels_acf():
    from statsmodels.tsa.stattools import acf

    y = [10000001.0, 10000003.0, 10000002.0]  # NIST NumAcc1, certified r(1) = -0.5 exactly
    got = _quiet(sdata.table({"y": y}).find_autocorrelation_of, "y", rows_back=1).get_cell_at(row=0,
                                                                                                column="correlation")
    assert got == pytest.approx(acf(np.array(y), nlags=1, adjusted=False, fft=False)[1], rel=1e-12)
    assert got == pytest.approx(-0.5, rel=1e-12)


# ---------------------------------------------------------------- 1d. fit_curve gives the residual standard error
def test_fit_curve_gives_the_residual_standard_error_as_statsmodels(capsys):
    import statsmodels.api as sm

    table = sdata.get_example("marks")
    table.keep_rows_where("subject", is_equal_to="Maths")
    x, y = (np.asarray(table.get_column(c).as_numpy(), dtype=float) for c in ("hours", "marks"))
    capsys.readouterr()
    curve = table.fit_curve(x="hours", y="marks", of_degree=2)
    parent = sm.OLS(y, np.column_stack([np.ones_like(x), x, x ** 2])).fit()
    assert curve.get_cell_at(row=0, column="residual standard error") == pytest.approx(math.sqrt(parent.scale),
                                                                                       rel=1e-9)
    assert "Residual standard error" in capsys.readouterr().out


# ---------------------------------------------------------------- 2. D7: a group summary keeps the column's name
def _maths():
    table = sdata.get_example("marks")
    _quiet(table.keep_rows_where, "subject", is_equal_to="Maths")
    return table


def test_find_interval_of_for_each_group_keeps_the_column_name_so_a_chain_goes_on(capsys):
    table = _maths()
    interval = table.find_interval_of("marks", "median", for_each_group_in="class", resamples=999)
    assert interval.get_column_names() == ["class", "marks", "marks 95 % CI low", "marks 95 % CI high", "count"]
    expected = pd.DataFrame(_maths().as_pandas()).groupby("class")["marks"].median()
    assert interval.get_column("marks").as_numpy().tolist() == pytest.approx(expected.tolist())
    assert 'The new table\'s column "marks" holds the median of each group.' in capsys.readouterr().out
    interval.add_rank_column("place", from_column="marks")  # replay F04: this stopped with 'Column "marks" not found'


def test_find_interval_of_bayesian_for_each_group_keeps_the_column_name():
    interval = _quiet(_maths().find_interval_of, "marks", "average", for_each_group_in="class",
                      test_method="bayesian")
    assert interval.get_column_names()[:2] == ["class", "marks"]


def test_find_interval_of_without_groups_still_says_what_the_value_is():
    # the value column keeps the column's name without groups too (rank 26 extended, owner 2026-12-02)
    interval = _quiet(_maths().find_interval_of, "marks", "median", resamples=999)
    assert interval.get_column_names()[0] == "marks"


def test_find_average_of_every_number_column_keeps_each_column_name_as_pandas_mean():
    table = sdata.get_example("marks")
    found = _quiet(table.find_average_of)
    expected = table.as_pandas().mean(numeric_only=True)
    assert found.get_column_names() == list(expected.index)
    for name, value in expected.items():
        assert found.get_cell_at(row=0, column=name) == pytest.approx(value)


# ---------------------------------------------------------------- 2. find_summary_of on text and dates, as pandas agg
@pytest.mark.parametrize("engine", ["pandas", "polars"])
def test_find_summary_of_counts_and_ends_of_text_and_date_columns_as_pandas_agg(engine):
    frame = sdata.get_example("shop").as_pandas()
    native = frame if engine == "pandas" else pytest.importorskip("polars").from_pandas(frame)
    table = sdata.table(native)
    dates = _quiet(table.find_summary_of, "date", show=["count", "first", "last", "smallest", "biggest"])
    filled = frame["date"].dropna()  # pandas first() / last() skip empty cells, as groupby().first() does
    parent = {"count": frame["date"].count(), "first": filled.iloc[0], "last": filled.iloc[-1],
              "smallest": frame["date"].min(), "biggest": frame["date"].max()}
    assert dates.get_cell_at(row=0, column="count") == parent["count"]
    for name in ("first", "last", "smallest", "biggest"):
        assert pd.Timestamp(dates.get_cell_at(row=0, column=name)) == parent[name]
    shops = _quiet(table.find_summary_of, "shop", show=["count", "smallest", "biggest"], for_each_group_in="date")
    expected = frame.groupby("date")["shop"].agg(["count", "min", "max"])
    assert shops.get_column("count").as_numpy().tolist() == expected["count"].tolist()
    assert shops.get_column("smallest") == expected["min"].tolist()
    assert shops.get_column("biggest") == expected["max"].tolist()


def test_find_summary_of_counts_a_text_column_in_a_dict_of_measures():
    fruit = sdata.get_example("fruit")
    found = _quiet(fruit.find_summary_of, show={"day": ["count"], "price": ["total"]}, for_each_group_in="shop")
    expected = fruit.as_pandas().groupby("shop").agg(day=("day", "count"), price=("price", "sum"))
    assert found.get_column("day count").as_numpy().tolist() == expected["day"].tolist()
    assert found.get_column("price total").as_numpy().tolist() == pytest.approx(expected["price"].tolist())


def test_find_summary_of_still_refuses_an_average_of_text():
    with pytest.raises(SimplydataError, match="needs a column of numbers"):
        _quiet(sdata.get_example("shop").find_summary_of, "shop", show=["count", "average"])


# ---------------------------------------------------------------- 2. raw warnings become notes (cause F05)
def test_check_random_order_on_three_values_gives_no_raw_numpy_warning(capsys):
    table = _quiet(sdata.get_example("marks").find_average_of, "marks", for_each_group_in="class")
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        table.check_random_order("marks")
    assert not [w for w in caught if issubclass(w.category, RuntimeWarning)]
    assert "too few values" in capsys.readouterr().out


def test_a_log_scale_on_values_below_zero_gives_a_note_not_a_matplotlib_warning(tmp_path, capsys):
    chart = sdata.chart(sdata.get_example("marks")).draw_residual_dots(x="hours", y="marks").use_log_scale_y()
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        chart.save(tmp_path / "residuals.png")
    assert not [w for w in caught if "log-scaled" in str(w.message)]
    assert "Note: a log scale shows only numbers above 0" in capsys.readouterr().out


def test_a_log_x_axis_that_starts_at_zero_gives_a_note_not_a_matplotlib_warning(tmp_path, capsys):
    chart = (sdata.chart(sdata.get_example("trial"))
             .draw_survival_curves(time="days", event="died", colour="treatment").use_log_scale_x())
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        chart.save(tmp_path / "survival.png")
    assert not [w for w in caught if "log-scaled" in str(w.message)]
    assert "Note: the x axis reaches 0 or below" in capsys.readouterr().out


# ---------------------------------------------------------------- 3. D1: the chain reminder names both ways back
CHAIN_NOTE = ("(The table was changed: table.undo() takes back this line. To keep the original, start the chain with "
              "table.make_copy(); if you only want to step back, undo() is lighter, because it needs no second copy of "
              "the table.)")


def test_a_chain_that_changed_its_table_says_both_ways_to_keep_the_original(capsys):
    table = sdata.get_example("marks")
    table.keep_rows_where("marks", is_above=40).keep_first_rows(30)
    out = capsys.readouterr().out
    assert out.count("The table was changed") == 1
    assert CHAIN_NOTE in out


def test_a_chain_run_from_text_without_its_source_also_gets_the_chain_note(capsys):
    table = sdata.get_example("marks")
    exec('table.keep_rows_where("marks", is_above=40).keep_first_rows(30)', {"table": table})  # no source to read
    out = capsys.readouterr().out
    assert out.count("The table was changed") == 1
    assert CHAIN_NOTE in out


# ---------------------------------------------------------------- 2. show words: what was just shown is said once
def test_show_after_a_show_word_in_one_chain_does_not_show_the_rows_twice(capsys):
    table = sdata.get_example("marks")
    table.show_first_rows(5).show()
    out = capsys.readouterr().out
    assert out.count("Asha") == 3  # the 5 rows once: Asha's 3 rows and 2 of Ben's
    assert "(shown above)" in out
    table.show_last_rows(5).show_first_rows(5)
    out = capsys.readouterr().out
    assert out.count("Rosa") == 3 and "(shown above)" in out


def test_numbers_show_after_show_first_numbers_in_one_chain_shows_them_once(capsys):
    numbers = sdata.number_list([3, 1, 4, 1, 5, 9, 2, 6])
    numbers.show_first_numbers(5).show()
    out = capsys.readouterr().out
    assert out.count("[3, 1, 4, 1, 5]") == 1 and "(shown above)" in out


def test_a_later_line_shows_the_rows_again(capsys):
    table = sdata.get_example("marks")
    first = table.show_first_rows(5)
    first.show()
    out = capsys.readouterr().out
    assert out.count("Asha") == 6 and "(shown above)" not in out


# ---------------------------------------------------------------- 2. pointers that led to the wrong place (cause A04)
@pytest.mark.parametrize("typed, said", [
    ("np.average", 'table.find_average_of("marks", weights="people")'),
    ("plt.box", "chart.hide_frame()"),
    ("np.ones", "filled_with=1"),
    ("np.full", "filled_with=7"),
    ("np.arange", "sdata.number_list(0, to=9)"),
    ("np.column_stack", "swap_rows_and_columns()"),
])
def test_numpy_and_matplotlib_names_point_to_the_right_word(typed, said, capsys):
    sdata.help(typed)
    assert said in capsys.readouterr().out


def test_sdata_ones_points_to_a_grid_of_ones():
    with pytest.raises(MissingWordError, match=r"filled_with=1\)"):
        sdata.ones(2)


def test_numbers_find_variance_points_to_the_standard_deviation_squared():
    with pytest.raises(MissingWordError, match=r"find_standard_deviation\(\) \*\* 2"):
        sdata.number_list([3, 1, 4, 1, 5, 9, 2, 6]).find_variance()


def test_a_table_forecast_refusal_names_forecast_not_the_chart_word():
    table = sdata.get_example("sensor")
    with pytest.raises(SimplydataError) as stop:
        table.forecast("signal", sorted_by="time", test_method="ets")
    assert ".forecast()" in str(stop.value) and "draw_forecast" not in str(stop.value)


# ---------------------------------------------------------------- 2. check_steady_over_time on a constant column
def test_check_steady_over_time_refuses_a_column_that_never_changes_in_plain_words():
    table = sdata.table({"day": list(range(1, 21)), "level": [5.0] * 20})
    with pytest.raises(SimplydataError, match="needs readings that change"):
        table.check_steady_over_time("level", sorted_by="day")
