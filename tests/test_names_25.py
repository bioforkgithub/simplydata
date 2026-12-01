"""The 25 missing pieces from the user-guide walk-throughs (approved by Manish 2026-11-30): the new names and the
decisions D1-D6 of design_evidence_private/missing_pieces_names_2026-11-30.md, each checked against its parent
(NumPy, pandas, Polars, SciPy, statsmodels, matplotlib, seaborn). Each test fails on 3c1ae06, before the batch."""

import copy

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pytest
import seaborn as sns

import simplydata as sdata
from simplydata import learn


@pytest.fixture(autouse=True)
def _close():
    yield
    plt.close("all")


def _table(polars=False):
    t = sdata.table({"hours": [1, 2, 3, 4, 5, 6, 7, 8], "marks": [50, 55, 61, 62, 70, 72, 79, 85.5],
                     "class": list("aabbaabb"), "subject": list("ppqqrrss"),
                     "passed": ["yes", "no", "yes", "yes", "no", "yes", None, "yes"]})
    return sdata.table(t.as_polars()) if polars else t


def _ax(chart):
    return chart.as_matplotlib().axes[0]


# ---------------------------------------------------------------- 1 and D1: make_copy on numbers, grids, blocks,
# charts and pages
def test_make_copy_on_numbers_grids_and_blocks_is_independent_as_numpy_copy():
    numbers = sdata.number_list([3, 1, 4])
    backup = numbers.make_copy()
    numbers.add(5)
    assert backup.as_numpy().tolist() == [3, 1, 4] and numbers.as_numpy().tolist() == [8, 6, 9]
    grid = sdata.number_grid([[1, 2], [3, 4]])
    kept = grid.make_copy()
    grid.add(1)
    assert kept.as_numpy().tolist() == [[1, 2], [3, 4]]
    block = sdata.number_block(of_shape=(2, 2, 2), filled_with=5)
    other = block.make_copy()
    block.add(1)
    assert float(other.as_numpy().mean()) == 5.0
    assert copy.deepcopy(numbers).as_numpy().tolist() == [8, 6, 9]
    stepped = numbers.make_copy()  # the copy keeps the steps: its undo takes back the add, the original keeps it
    stepped.undo()
    assert stepped.as_numpy().tolist() == [3, 1, 4] and numbers.as_numpy().tolist() == [8, 6, 9]


def test_make_copy_on_charts_and_pages_keeps_the_original_as_it_was():
    chart = sdata.chart(_table()).draw_dots(x="hours", y="marks")
    backup = chart.make_copy()
    chart.write_title_on_top("A")
    assert _ax(backup).get_title() == "" and _ax(chart).get_title() == "A"
    page = sdata.put_side_by_side(sdata.chart(_table()).draw_dots(x="hours", y="marks"),
                                  sdata.chart(_table()).draw_bars(x="class", y="marks"))
    second = page.make_copy()
    second.write_title_on_top("copy")
    assert page.as_matplotlib()._suptitle is None
    assert second.as_matplotlib()._suptitle.get_text() == "copy"


# ---------------------------------------------------------------- 2 and D2a: fit measures, now their own table
# D2a (2026-11-30) put the fit measures as rows under the terms; reversed 2026-12-01: explain() has one row per term,
# and show="how well it fits" gives the fit measures as a table of their own, one row each (R broom::glance()).
# The same numbers are checked against statsmodels as before, read from "value" of that table.
def test_explain_result_carries_r_squared_aic_and_f_as_rows_like_statsmodels():
    import statsmodels.formula.api as smf

    table = _table()
    result = table.explain("marks", using=["hours"], show="how well it fits")
    fit = smf.ols("marks ~ hours", table.as_pandas()).fit()
    assert result.get_cell_at("R squared", "value") == pytest.approx(fit.rsquared, rel=1e-10)
    assert result.get_cell_at("adjusted R squared", "value") == pytest.approx(fit.rsquared_adj, rel=1e-10)
    assert result.get_cell_at("model as a whole", "statistic") == pytest.approx(fit.fvalue, rel=1e-9)
    assert result.get_cell_at("model as a whole", "p-value") == pytest.approx(fit.f_pvalue, rel=1e-6)
    assert result.get_cell_at("rows", "value") == fit.nobs
    # AIC and BIC as R AIC(), which counts the standard deviation too (statsmodels counts one value less)
    assert result.get_cell_at("AIC", "value") == pytest.approx(fit.aic + 2, rel=1e-9)
    assert result.get_cell_at("BIC", "value") == pytest.approx(fit.bic + np.log(fit.nobs), rel=1e-9)
    # the terms are the rows of the effects table, and only they
    effects = table.explain("marks", using=["hours"])
    assert effects.get_column("term") == ["(intercept)", "hours"]


def test_a_yes_no_model_gives_its_deviance_and_pseudo_r_squared_as_rows():
    import statsmodels.api as sm

    school = sdata.get_example("school")
    result = school.explain("passed", using=["hours"], outcome="yes or no", show="how well it fits")
    frame = school.as_pandas()
    fit = sm.GLM((frame["passed"] == "yes").astype(float), sm.add_constant(frame[["hours"]]),
                 family=sm.families.Binomial()).fit()
    assert result.get_cell_at("residual deviance", "value") == pytest.approx(fit.deviance, rel=1e-6)
    assert result.get_cell_at("AIC", "value") == pytest.approx(fit.aic, rel=1e-6)
    assert result.get_cell_at("pseudo R squared", "value") == pytest.approx(1 - fit.llf / fit.llnull, rel=1e-6)


def test_the_fit_measure_rows_work_on_a_polars_table_too():
    result = _table(polars=True).explain("marks", using=["hours"], show="how well it fits")
    pandas_result = _table().explain("marks", using=["hours"], show="how well it fits")
    assert result.get_cell_at("R squared", "value") == pytest.approx(pandas_result.get_cell_at("R squared", "value"))
    assert result.get_cell_at("model as a whole", "statistic name") == "F"


def test_a_row_name_that_is_not_there_says_the_names():
    result = _table().explain("marks", using=["hours"], show="how well it fits")
    with pytest.raises(sdata.SimplydataError, match="R squared"):
        result.get_cell_at("R-squared", "value")


# ---------------------------------------------------------------- 3 and D3: sdata.use_style, sdata.use_colours
def test_use_style_and_use_colours_on_sdata_set_every_later_chart_and_none_stops_it(tmp_path):
    import matplotlib.colors as mcolors

    sdata.use_style("presentation")
    sdata.use_colours("red", "blue")
    chart = sdata.chart(_table()).draw_dots(x="hours", y="marks", colour="class")
    assert chart._settings["style"] == "presentation"
    assert mcolors.to_hex(_ax(chart).collections[0].get_facecolors()[0]) == "#ff0000"
    sdata.use_style({"lines.linewidth": 3})
    assert _ax(sdata.chart(_table()).draw_lines(x="hours", y="marks")).lines[0].get_linewidth() == 3
    style_file = tmp_path / "look.mplstyle"
    style_file.write_text("axes.titlesize: 31\n", encoding="utf-8")
    sdata.use_style(str(style_file))
    titled = sdata.chart(_table()).draw_dots(x="hours", y="marks").write_title_on_top("T")
    assert _ax(titled).title.get_fontsize() == 31
    sdata.use_style(None)
    plain = sdata.chart(_table())
    assert plain._settings["style"] == "paper" and "colours" not in plain._settings
    with pytest.raises(sdata.SimplydataError):
        sdata.use_style({"no.such.setting": 1})


# ---------------------------------------------------------------- 4: error="middle range" and interval=
def test_middle_range_and_interval_are_seaborn_errorbar_pi_and_ci_level():
    frame = _table().as_pandas()
    ours = _ax(sdata.chart(_table()).draw_bars(x="class", y="marks", error="middle range", interval=50))
    fig, theirs = plt.subplots()
    sns.barplot(data=frame, x="class", y="marks", errorbar=("pi", 50), ax=theirs)
    assert np.allclose(sorted(np.nanmax(line.get_ydata()) for line in ours.lines if len(line.get_ydata())),
                       sorted(np.nanmax(line.get_ydata()) for line in theirs.lines))
    wide = _ax(sdata.chart(_table()).draw_bars(x="class", y="marks", error="confidence interval", interval=99))
    narrow = _ax(sdata.chart(_table()).draw_bars(x="class", y="marks", error="confidence interval"))

    def reach(ax):
        return max(np.nanmax(line.get_ydata()) for line in ax.lines if len(line.get_ydata()))

    assert reach(wide) > reach(narrow)
    with pytest.raises(sdata.SimplydataError, match="interval="):
        sdata.chart(_table()).draw_bars(x="class", y="marks", error="standard error", interval=50)


# ---------------------------------------------------------------- 5 and D5: % and //
def test_remainder_and_whole_division_symbols_are_numpy_mod_and_floor_divide():
    numbers = sdata.number_list([-7, -1, 0, 5, 12])
    assert (numbers % 3).as_numpy().tolist() == np.remainder([-7, -1, 0, 5, 12], 3).tolist()
    assert (numbers // 3).as_numpy().tolist() == np.floor_divide([-7, -1, 0, 5, 12], 3).tolist()
    assert (7 % sdata.number_list([2, 3])).as_numpy().tolist() == [1, 1]
    assert np.mod(numbers, 4).as_numpy().tolist() == np.mod([-7, -1, 0, 5, 12], 4).tolist()
    run = sdata.number_list(1, to=12)
    assert run.keep_numbers_where(run % 2 == 0).as_numpy().tolist() == [2, 4, 6, 8, 10, 12]
    assert np.isnan((sdata.number_list([5, 6]) % 0).as_numpy()).all()
    with pytest.raises(sdata.SimplydataError, match="without quotes"):
        numbers % "2"


# ---------------------------------------------------------------- 6: smoothness= on densities and violins
def test_smoothness_is_seaborn_bw_adjust():
    frame = _table().as_pandas()
    ours = _ax(sdata.chart(_table()).draw_density(x="marks", smoothness=0.25))
    fig, theirs = plt.subplots()
    sns.kdeplot(data=frame, x="marks", bw_adjust=0.25, ax=theirs)
    assert np.allclose(ours.lines[0].get_ydata(), theirs.lines[0].get_ydata())
    sdata.chart(_table()).draw_violins(x="class", y="marks", smoothness=0.5).as_matplotlib()
    with pytest.raises(sdata.SimplydataError, match="smoothness="):
        sdata.chart(_table()).draw_density(x="marks", smoothness=0)


# ---------------------------------------------------------------- 7: turn_into_yes_or_no on tables
@pytest.mark.parametrize("polars", [False, True])
def test_turn_into_yes_or_no_on_a_table_is_the_comparison_with_empty_as_no(polars):
    table = _table(polars)
    table.turn_into_yes_or_no("passed", is_equal_to="yes")
    expected = (pd.Series(["yes", "no", "yes", "yes", "no", "yes", None, "yes"]) == "yes").tolist()
    assert table.as_pandas()["passed"].tolist() == expected


# ---------------------------------------------------------------- 8: count_each of two columns
@pytest.mark.parametrize("polars", [False, True])
def test_count_each_of_two_columns_counts_the_combinations_as_value_counts(polars):
    result = _table(polars).count_each(["class", "subject"]).as_pandas()
    expected = _table().as_pandas().value_counts(["class", "subject"])
    found = {(r["class"], r["subject"]): r["count"] for _, r in result.iterrows()}
    assert found == {k: v for k, v in expected.items()}
    assert list(result["count"]) == sorted(result["count"], reverse=True)


# ---------------------------------------------------------------- 9: add_predicted_column(using=<explain result>)
def test_predicting_new_rows_from_an_explain_result_is_statsmodels_predict():
    import statsmodels.formula.api as smf

    table = _table()
    result = table.explain("marks", using=["hours", "class"])
    new = sdata.table({"hours": [2, 6, 10], "class": ["a", "b", "b"]})
    new.add_predicted_column("marks", using=result, interval=95)
    fit = smf.ols('marks ~ hours + C(Q("class"))', table.as_pandas()).fit()
    frame = fit.get_prediction(pd.DataFrame({"hours": [2, 6, 10], "class": ["a", "b", "b"]})).summary_frame()
    out = new.as_pandas()
    assert np.allclose(out["predicted marks"], frame["mean"])
    assert np.allclose(out["predicted marks 95 % CI low"], frame["mean_ci_lower"])
    with pytest.raises(sdata.SimplydataError, match="never saw"):
        sdata.table({"hours": [2], "class": ["z"]}).add_predicted_column("marks", using=result)


# ---------------------------------------------------------------- 10: x= for readings at uneven places
def test_running_area_and_area_under_readings_at_uneven_places_are_scipy():
    from scipy import integrate

    x = sdata.number_list([1, 3, 4])
    y = x ** 2
    y.turn_into_running_area(x=x)
    assert np.allclose(y.as_numpy(), integrate.cumulative_trapezoid([1, 9, 16], x=[1, 3, 4], initial=0))
    assert sdata.find_area_under(x ** 2, x=x) == pytest.approx(integrate.trapezoid([1, 9, 16], x=[1, 3, 4]))
    assert sdata.find_area_under(x ** 2, x=x, test_method="simpson") == pytest.approx(
        integrate.simpson([1, 9, 16], x=[1, 3, 4]))


# ---------------------------------------------------------------- 11: replace_part("row 2") and "column 3"
def test_replace_part_sets_a_whole_row_or_column_as_numpy_assignment():
    grid = sdata.number_grid([[1, 2, 3], [4, 5, 6]])
    grid.replace_part("row 2", with_value=0)
    grid.replace_part("column 3", with_value=[7, 8])
    expected = np.array([[1, 2, 3], [4, 5, 6]])
    expected[1] = 0
    expected[:, 2] = [7, 8]
    assert grid.as_numpy().tolist() == expected.tolist()
    with pytest.raises(sdata.SimplydataError, match="2 rows"):
        grid.replace_part("row 5", with_value=0)


# ---------------------------------------------------------------- 12: show(with_decimals=)
def test_show_with_decimals_rounds_only_what_is_shown(capsys):
    table = sdata.table({"x": [1.23456, 2.5]})
    table.show(with_decimals=1)
    out = capsys.readouterr().out
    assert "1.2" in out and "1.23456" not in out
    assert table.get_cell_at(1, "x") == 1.23456


# ---------------------------------------------------------------- 13: add_columns_from
@pytest.mark.parametrize("polars", [False, True])
def test_add_columns_from_puts_columns_beside_by_row_position_as_concat_axis_1(polars):
    names = sdata.table({"name": ["Asha", "Ben"]})
    marks = sdata.table({"marks": [71, 64]})
    if polars:
        names, marks = sdata.table(names.as_polars()), sdata.table(marks.as_polars())
    names.add_columns_from(marks)
    expected = pd.concat([pd.DataFrame({"name": ["Asha", "Ben"]}), pd.DataFrame({"marks": [71, 64]})], axis=1)
    assert names.as_pandas().to_dict("list") == expected.to_dict("list")
    with pytest.raises(sdata.SimplydataError, match="same"):
        names.add_columns_from(sdata.table({"z": [1, 2, 3]}))


# ---------------------------------------------------------------- 14: turn_into_lengths_of_time
@pytest.mark.parametrize("polars", [False, True])
def test_turn_into_lengths_of_time_reads_text_as_pandas_to_timedelta(polars):
    table = sdata.table({"wait": ["2 hours", "30 minutes", "1 day 3 hours", "not a time"]})
    if polars:
        table = sdata.table(table.as_polars())
    table.turn_into_lengths_of_time("wait")
    expected = pd.to_timedelta(["2 hours", "30 minutes", "1 day 3 hours", None])
    got = pd.Series(table.as_pandas()["wait"])
    assert got.iloc[:3].tolist() == list(expected[:3]) and pd.isna(got.iloc[3])
    seconds = sdata.table({"s": [10, 90]})
    seconds.turn_into_lengths_of_time("s", counted_in="seconds")
    assert list(seconds.as_pandas()["s"]) == list(pd.to_timedelta([10, 90], unit="s"))


# ---------------------------------------------------------------- 15: gap=, colour=, size= on names and titles
def test_gap_colour_and_size_of_axis_names_and_title_are_matplotlib_labelpad_pad_color_fontsize():
    chart = (sdata.chart(_table()).draw_dots(x="hours", y="marks")
             .label_x("hours", gap=20, colour="red", size=14).write_title_on_top("T", gap=20, colour="blue", size=16))
    ax = _ax(chart)
    assert ax.xaxis.labelpad == 20 and ax.xaxis.label.get_color() == "red" and ax.xaxis.label.get_fontsize() == 14
    assert ax.title.get_color() == "blue" and ax.title.get_fontsize() == 16
    fig, theirs = plt.subplots()
    theirs.set_title("T", pad=20)
    assert ax.titleOffsetTrans.get_matrix()[1, 2] == pytest.approx(theirs.titleOffsetTrans.get_matrix()[1, 2])


# ---------------------------------------------------------------- 16: one_line_for_each=
def test_one_line_for_each_is_seaborn_units_with_no_estimator():
    frame = _table().as_pandas()
    ax = _ax(sdata.chart(_table()).draw_lines(x="hours", y="marks", colour="class", one_line_for_each="subject"))
    fig, theirs = plt.subplots()
    sns.lineplot(data=frame, x="hours", y="marks", hue="class", units="subject", estimator=None, ax=theirs)
    ours_lines = sorted(tuple(line.get_ydata()) for line in ax.lines if len(line.get_ydata()))
    their_lines = sorted(tuple(line.get_ydata()) for line in theirs.lines if len(line.get_ydata()))
    assert ours_lines == their_lines and len(ours_lines) == 4
    assert [t.get_text() for t in ax.get_legend().get_texts()] == ["a", "b"]


# ---------------------------------------------------------------- 17 and D4: residuals as a column
def test_show_residuals_adds_what_is_left_over_as_statsmodels_resid():
    import statsmodels.formula.api as smf

    table = _table()
    table.add_predicted_column("marks", using=["hours"], show="residuals")
    fit = smf.ols("marks ~ hours", _table().as_pandas()).fit()
    assert np.allclose(table.as_pandas()["residual of marks"], fit.resid)
    other = _table()
    other.add_predicted_column("marks", using=["hours"], show="left over")
    assert np.allclose(other.as_pandas()["residual of marks"], fit.resid)


# ---------------------------------------------------------------- 18: into_equal_steps=
@pytest.mark.parametrize("polars", [False, True])
def test_into_equal_steps_is_pandas_cut_into_equal_widths(polars):
    table = _table(polars)
    table.add_group_column("band", from_column="marks", into_equal_steps=4)
    expected = pd.cut(_table().as_pandas()["marks"], 4, labels=False) + 1
    assert table.as_pandas()["band"].tolist() == expected.tolist()


# ---------------------------------------------------------------- 19: at_most_in_a_row=
@pytest.mark.parametrize("polars", [False, True])
def test_at_most_in_a_row_is_pandas_ffill_limit(polars):
    table = sdata.table({"s": [1.0, None, None, 4.0, None, None, None]})
    if polars:
        table = sdata.table(table.as_polars())
    table.fill_empty_cells_in("s", with_the="value above", at_most_in_a_row=1)
    expected = pd.Series([1.0, None, None, 4.0, None, None, None]).ffill(limit=1)
    assert pd.Series(table.as_pandas()["s"], dtype=float).equals(expected)


# ---------------------------------------------------------------- 21: side_by_side=
def test_side_by_side_histogram_is_seaborn_multiple_dodge():
    frame = _table().as_pandas()
    ax = _ax(sdata.chart(_table()).draw_histogram(x="marks", colour="class", side_by_side=True))
    fig, theirs = plt.subplots()
    sns.histplot(data=frame, x="marks", hue="class", multiple="dodge", bins=10, ax=theirs)
    assert sorted((round(p.get_x(), 9), round(p.get_width(), 9)) for p in ax.patches) == \
        sorted((round(p.get_x(), 9), round(p.get_width(), 9)) for p in theirs.patches)


# ---------------------------------------------------------------- 22: sizes_between=
def test_sizes_between_is_seaborn_sizes():
    ax = _ax(sdata.chart(_table()).draw_dots(x="hours", y="marks", size="marks", sizes_between=[15, 200]))
    sizes = ax.collections[0].get_sizes()
    assert sizes.min() == pytest.approx(15) and sizes.max() == pytest.approx(200)


# ---------------------------------------------------------------- 23: out_of="all rows"
def test_out_of_all_rows_is_seaborn_common_norm():
    frame = _table().as_pandas()
    ax = _ax(sdata.chart(_table()).draw_histogram(x="marks", colour="class", show="density", out_of="all rows"))
    fig, theirs = plt.subplots()
    sns.histplot(data=frame, x="marks", hue="class", stat="density", common_norm=True, bins=10, ax=theirs)
    assert sorted(round(p.get_height(), 9) for p in ax.patches) == \
        sorted(round(p.get_height(), 9) for p in theirs.patches)
    assert sum(p.get_height() * p.get_width() for p in ax.patches) == pytest.approx(1)
    curves = _ax(sdata.chart(_table()).draw_density(x="marks", colour="class", out_of="all rows"))
    fig, theirs = plt.subplots()
    sns.kdeplot(data=frame, x="marks", hue="class", common_norm=True, ax=theirs)
    assert sorted(round(float(line.get_ydata().max()), 9) for line in curves.lines) == \
        sorted(round(float(line.get_ydata().max()), 9) for line in theirs.lines)


# ---------------------------------------------------------------- 24: one_line_for_all=
def test_one_line_for_all_fits_every_dot_whatever_its_colour():
    frame = _table().as_pandas()
    ax = _ax(sdata.chart(_table()).draw_dots(x="hours", y="marks", colour="class").fit_line(one_line_for_all=True))
    fitted = [line for line in ax.lines if len(line.get_xdata()) > 2]
    assert len(fitted) == 1
    slope, intercept = np.polyfit(frame["hours"], frame["marks"], 1)
    xs, ys = fitted[0].get_xdata(), fitted[0].get_ydata()
    assert np.allclose(ys, intercept + slope * xs)


# ---------------------------------------------------------------- 25: set_space_around_data
def test_set_space_around_data_is_matplotlib_margins():
    ax = _ax(sdata.chart(_table()).draw_dots(x="hours", y="marks").set_space_around_data(0))
    assert ax.get_xlim() == pytest.approx((1, 8))
    wide = _ax(sdata.chart(_table()).draw_dots(x="hours", y="marks").set_space_around_data(0.2))
    assert wide.get_xlim() == pytest.approx((1 - 0.2 * 7, 8 + 0.2 * 7))


# ---------------------------------------------------------------- the new words are words
def test_the_new_words_are_in_the_groups_with_help_examples():
    for key in ("nums.make_copy", "make_copy", "set_space_around_data", "sdata.use_style", "sdata.use_colours",
                "table.turn_into_yes_or_no", "table.turn_into_lengths_of_time", "table.add_columns_from"):
        assert key in learn._all_keys() and key in learn.HELP_EXAMPLES, key
    assert learn._lookup("sdata.use_style") == "sdata.use_style" and learn._lookup("chart.use_style") == "use_style"
