"""Reflex sweep fixes (letter b): what a programmer expects from a sibling word, its opposite, or Python itself.

Each test failed before its fix. Table words are checked on both engines (fast=False is pandas, fast=True Polars).
"""

from __future__ import annotations

import pytest

import simplydata as sdata
from simplydata import SimplydataError
from simplydata._errors import MissingWordError

ENGINES = [False, True]


def _school(fast):
    return sdata.table(sdata.get_example("school").as_pandas(), fast=fast)


def _numbers():
    return sdata.number_list([3.0, 5, 8, 5, 2, 9, 12, 7])


# ---------------------------------------------------------------- pointers from a sibling or an opposite (R9, R3)
@pytest.mark.parametrize("typed, word", [
    ("add_cumulative_column", "add_running_column("), ("add_percent_column", 'add_column("share"'),
    ("add_percentile_column", "add_rank_column("), ("remove_first_rows", "remove_rows_by_position(0, to=1)"),
    ("remove_last_rows", "remove_rows_by_position(-2, to=-1)"), ("join_columns", "by_joining_text="),
])
def test_table_names_from_a_sibling_point_to_the_word(typed, word):
    with pytest.raises(MissingWordError, match="In simplydata this is") as found:
        getattr(_school(False), typed)
    assert word in str(found.value)


@pytest.mark.parametrize("typed, word", [("draw_scatter", "draw_dots("), ("set_limits_x", "set_range_x("),
                                         ("set_limits_y", "set_range_y(")])
def test_chart_names_from_a_sibling_point_to_the_word(typed, word):
    with pytest.raises(MissingWordError, match="In simplydata this is") as found:
        getattr(sdata.chart(sdata.get_example("school")), typed)
    assert word in str(found.value)


@pytest.mark.parametrize("typed, word", [("remove_first_numbers", "remove_numbers_by_position(0, to=1)"),
                                         ("remove_last_numbers", "remove_numbers_by_position(-2, to=-1)"),
                                         ("as_list", "list(numbers)")])
def test_number_names_from_a_sibling_point_to_the_word(typed, word):
    with pytest.raises(MissingWordError, match="In simplydata this is") as found:
        getattr(_numbers(), typed)
    assert word in str(found.value)


# ---------------------------------------------------------------- defaults said out loud (R10)
@pytest.mark.parametrize("fast", ENGINES)
def test_sort_by_says_the_order_and_where_empty_cells_go(fast, capsys):
    _school(fast).sort_by("marks")
    out = capsys.readouterr().out
    assert "smallest first" in out and "Empty cells go last" in out
    _school(fast).sort_by("class", "marks", biggest_first=[False, True])
    out = capsys.readouterr().out
    assert "class, smallest first (A to Z)" in out and "marks, biggest first" in out


@pytest.mark.parametrize("fast", ENGINES)
def test_add_rank_column_says_which_end_is_place_1(fast, capsys):
    _school(fast).add_rank_column("r", from_column="marks")
    out = capsys.readouterr().out
    assert "1 is the biggest" in out and "share the best place" in out


@pytest.mark.parametrize("fast", ENGINES)
def test_fill_with_the_average_says_the_value(fast, capsys):
    table = _school(fast)
    average = table.as_pandas()["sleep"].mean()  # pandas mean(), empty cells left out
    table.fill_empty_cells_in("sleep", with_the="average")
    assert f"Filled 19 cells in sleep. The average used: {average:.6g}." in capsys.readouterr().out


@pytest.mark.parametrize("fast", ENGINES)
def test_remove_duplicate_rows_says_the_first_copy_stays(fast, capsys):
    _school(fast).remove_duplicate_rows(columns=["class"])
    assert "The first copy of each stayed." in capsys.readouterr().out


@pytest.mark.parametrize("fast", ENGINES)
def test_keep_random_rows_says_the_rows_change_without_a_seed(fast, capsys):
    _school(fast).keep_random_rows(5)
    assert "with_seed=1 picks the same rows" in capsys.readouterr().out
    _school(fast).keep_random_rows(5, with_seed=1)
    assert "with_seed=1 picks the same rows" not in capsys.readouterr().out


def test_keep_random_numbers_says_the_numbers_change_without_a_seed(capsys):
    _numbers().keep_random_numbers(3)
    assert "with_seed=1 picks the same numbers" in capsys.readouterr().out


# ---------------------------------------------------------------- show_ words give back what they show (R1, D8)
def test_show_as_fraction_gives_back_the_numbers_unchanged():
    numbers = sdata.number_list([0.5, 0.25])
    shown = numbers.show_as_fraction()
    assert shown is not numbers and shown.as_numpy().tolist() == [0.5, 0.25]


# ---------------------------------------------------------------- an option is never silently left unused (R8)
def test_take_function_with_an_option_and_no_name_stops():
    with pytest.raises(SimplydataError, match="zzz_not_an_option=") as found:
        _numbers().take_function(zzz_not_an_option=1)
    assert 'numbers.take_function("bessel J", order=1)' in str(found.value)


# ---------------------------------------------------------------- siblings alike: for_each_group_in= (R2)
@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("word, keep, parent", [("show_first_rows", "keep_first_rows", "head"),
                                                ("show_last_rows", "keep_last_rows", "tail")])
def test_show_first_and_last_rows_take_for_each_group_in(fast, word, keep, parent, capsys):
    table = _school(fast)
    shown = getattr(table, word)(2, for_each_group_in="class")
    df = table.as_pandas()
    expected = getattr(df.groupby("class", sort=False, dropna=False), parent)(2)  # pandas groupby().head(2)
    assert shown.as_pandas().reset_index(drop=True).equals(expected.reset_index(drop=True))
    assert str(expected.index[0]) in capsys.readouterr().out  # each row shown with its place in the whole table
    assert len(table) == 180  # the table itself does not change
    kept = getattr(_school(fast), keep)(2, for_each_group_in="class")
    assert kept.as_pandas().equals(shown.as_pandas())


@pytest.mark.parametrize("fast", ENGINES)
def test_remove_rows_by_position_takes_for_each_group_in(fast):
    table = _school(fast)
    df = table.as_pandas()
    expected = df.drop(df.groupby("class", sort=False, dropna=False).nth([0, -1]).index).reset_index(drop=True)
    table.remove_rows_by_position([0, -1], for_each_group_in="class")
    assert table.as_pandas().equals(expected)
    table = _school(fast)
    expected = df.drop(df.groupby("class", sort=False, dropna=False).nth([1, 2]).index).reset_index(drop=True)
    table.remove_rows_by_position(1, to=2, for_each_group_in="class")
    assert table.as_pandas().equals(expected)


@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("option, parent", [("into_equal_groups", "qcut"), ("into_equal_steps", "cut")])
def test_add_group_column_takes_for_each_group_in(fast, option, parent):
    import pandas as pd

    table = _school(fast)
    df = table.as_pandas()
    expected = df.groupby("class")["marks"].transform(lambda s: getattr(pd, parent)(s, 3, labels=False))
    table.add_group_column("g", from_column="marks", for_each_group_in="class", **{option: 3})
    assert table.as_pandas()["g"].tolist() == expected.astype(int).tolist()
    with pytest.raises(SimplydataError, match="into_equal_groups="):
        _school(fast).add_group_column("g", from_column="marks", cut_at=[50], names=["low", "high"],
                                       for_each_group_in="class")


# ---------------------------------------------------------------- one or many: a list where the siblings take one (R4)
@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("word, parent", [("keep_biggest_rows", "nlargest"), ("keep_smallest_rows", "nsmallest")])
def test_keep_biggest_and_smallest_rows_take_a_list_for_ties(fast, word, parent):
    import pandas as pd

    table = _school(fast)
    df = table.as_pandas()
    expected = getattr(df, parent)(7, columns=["marks", "hours"], keep="first").reset_index(drop=True)
    getattr(table, word)(7, by=["marks", "hours"])
    assert table.as_pandas().equals(expected)
    grouped = _school(fast)
    getattr(grouped, word)(2, by=["marks", "hours"], for_each_group_in="class")
    expected = pd.concat([getattr(part, parent)(2, columns=["marks", "hours"], keep="first")
                          for _, part in df.groupby("class")]).reset_index(drop=True)
    assert grouped.as_pandas().equals(expected)


@pytest.mark.parametrize("fast", ENGINES)
def test_rows_with_outliers_take_a_list_of_columns(fast):
    def outliers(values):  # Tukey's rule, quartiles as NumPy and pandas quantile() give them
        q1, q3 = values.quantile(0.25), values.quantile(0.75)
        return (values < q1 - 1.5 * (q3 - q1)) | (values > q3 + 1.5 * (q3 - q1))

    table = _school(fast)
    df = table.as_pandas()
    flagged = outliers(df["marks"]) | outliers(df["days_absent"])
    assert flagged.any() and not outliers(df["marks"]).equals(flagged)
    shown = table.show_rows_with_outliers(["marks", "days_absent"])
    assert shown.as_pandas().equals(df[flagged].reset_index(drop=True))
    table.remove_rows_with_outliers(["marks", "days_absent"])
    assert table.as_pandas().equals(df[~flagged].reset_index(drop=True))


# ---------------------------------------------------------------- a sibling's option points to this word's own (R2)
def test_grid_summaries_point_over_to_in_each():
    grid = sdata.number_grid([[1, 2], [3, 4]])
    with pytest.raises(SimplydataError, match='In simplydata this is in_each="column"'):
        grid.find_average(over="rows")


# ---------------------------------------------------------------- chart siblings alike: transparency= (R2)
def test_draw_sticks_takes_transparency():
    from matplotlib.figure import Figure

    chart = sdata.chart(sdata.get_example("school")).draw_sticks(x="hours", y="marks", transparency=0.25)
    fig = Figure()
    ax = fig.add_subplot()
    chart._draw_panel(fig, ax)
    assert ax.collections[0].get_alpha() == pytest.approx(0.75)  # the sticks: matplotlib alpha = 1 - transparency
    assert ax.lines[0].get_alpha() == pytest.approx(0.75)  # the dots on top


# ---------------------------------------------------------------- chart siblings alike: sideways= (R2)
def _panel(chart):
    from matplotlib.figure import Figure

    fig = Figure()
    ax = fig.add_subplot()
    chart._draw_panel(fig, ax)
    return ax


def _seaborn_panel(draw, **kw):
    from matplotlib.figure import Figure

    ax = Figure().add_subplot()
    draw(ax=ax, **kw)
    return ax


def _box_paths(ax):
    import numpy as np

    return [np.round(p.get_path().vertices, 9).tolist() for p in ax.patches] + [
        np.round(c.get_paths()[0].vertices, 9).tolist() for c in ax.collections if c.get_paths()]


@pytest.mark.parametrize("word, seaborn_word", [("draw_boxes", "boxplot"), ("draw_violins", "violinplot")])
def test_draw_boxes_and_violins_lie_down_with_sideways(word, seaborn_word):
    import seaborn as sns

    school = sdata.get_example("school")
    ax = _panel(getattr(sdata.chart(school), word)(x="class", y="marks", sideways=True))
    extra = {"cut": 0} if word == "draw_violins" else {}
    parent = _seaborn_panel(getattr(sns, seaborn_word), data=school.as_pandas(), x="marks", y="class", orient="h",
                            saturation=1, color=ax.patches[0].get_facecolor() if ax.patches else None, **extra)
    assert [t.get_text() for t in ax.get_yticklabels()] == [t.get_text() for t in parent.get_yticklabels()]
    assert _box_paths(ax) == _box_paths(parent)  # the same shapes seaborn draws laid down
    assert ax.get_xlabel() == "marks" and ax.get_ylabel() == "class"


def test_draw_histogram_lies_down_with_sideways():
    import seaborn as sns

    school = sdata.get_example("school")
    ax = _panel(sdata.chart(school).draw_histogram(x="marks", sideways=True))
    parent = _seaborn_panel(sns.histplot, data=school.as_pandas(), y="marks", bins=10)
    assert [p.get_width() for p in ax.patches] == [p.get_width() for p in parent.patches]  # counts along x
    assert [p.get_y() for p in ax.patches] == [p.get_y() for p in parent.patches]
    assert ax.get_xlabel() == "count" and ax.get_ylabel() == "marks"
    with pytest.raises(SimplydataError, match="sideways=True lays the bars of one column down"):
        sdata.chart(school).draw_histogram(x="marks", y="hours", sideways=True)


# ---------------------------------------------------------------- chart siblings alike: transparency= on the rest (R2)
def _dots():
    return sdata.chart(sdata.get_example("school")).draw_dots(x="hours", y="marks")


def _results():
    import pandas as pd

    return pd.DataFrame({"study": ["A", "B", "C", "all"], "estimate": [0.2, 0.5, -0.1, 0.25],
                         "estimate 95 % CI low": [-0.1, 0.1, -0.5, 0.05], "estimate 95 % CI high": [0.5, 0.9, 0.3, 0.45],
                         "standard error": [0.15, 0.2, 0.2, 0.1], "row kind": ["study", "study", "study", "combined"]})


@pytest.mark.parametrize("name, make", [
    ("fit_line", lambda: _dots().fit_line(transparency=0.25)),
    ("fit_curve", lambda: _dots().fit_curve(transparency=0.25)),
    ("fit_formula", lambda: _dots().fit_formula("marks = a + b * hours", transparency=0.25)),
    ("draw_smooth_line", lambda: _dots().draw_smooth_line(transparency=0.25)),
    ("draw_smooth_line spline", lambda: _dots().draw_smooth_line(test_method="spline", smoothness=0.5,
                                                                 transparency=0.25)),
    ("draw_curve", lambda: sdata.chart(sdata.get_example("school")).draw_curve("y = x ** 2", between=[0, 3],
                                                                               transparency=0.25)),
    ("fit_distribution", lambda: sdata.chart(sdata.get_example("school")).draw_histogram(x="marks", show="density")
     .fit_distribution("normal", transparency=0.25)),
])
def test_fitted_lines_and_curves_take_transparency(name, make):
    ax = _panel(make())
    assert ax.lines and ax.lines[-1].get_alpha() == pytest.approx(0.75)  # matplotlib alpha = 1 - transparency


def test_event_lines_forest_and_funnel_take_transparency():
    import pandas as pd

    ax = _panel(sdata.chart(sdata.get_example("school")).draw_event_lines(x="hours", transparency=0.25))
    assert ax.collections[0].get_alpha() == pytest.approx(0.75)
    plain = _results().drop(columns="row kind")
    ax = _panel(sdata.chart(plain).draw_forest_plot(x="estimate", y="study", transparency=0.25))
    assert ax.lines[0].get_alpha() == pytest.approx(0.75)  # the dots of the results
    assert all(c.get_alpha() == pytest.approx(0.75) for c in ax.collections)  # their interval lines
    ax = _panel(sdata.chart(pd.DataFrame(_results())).draw_funnel_plot(transparency=0.25))
    assert ax.collections[0].get_alpha() == pytest.approx(0.75)  # the studies


@pytest.mark.parametrize("word", ["fit_line", "fit_curve", "fit_formula", "fit_distribution", "fit_dose_response",
                                  "draw_smooth_line"])
def test_fit_words_check_transparency_as_the_draw_words(word):
    with pytest.raises(SimplydataError, match=r"transparency= in \.%s\(\) should be a number from 0" % word):
        getattr(_dots(), word)(transparency=2)


# ---------------------------------------------------------------- chart siblings alike: with_confidence_band= (R2)
def _band(ax):
    import numpy as np

    path = ax.collections[-1].get_paths()[0].vertices  # fill_between: along the top edge and back along the bottom
    return np.asarray(path)


def test_fit_curve_shades_the_band_statsmodels_gives():
    import numpy as np
    from statsmodels.regression.linear_model import OLS

    school = sdata.get_example("school").as_pandas()
    ax = _panel(_dots().fit_curve(of_degree=2, with_confidence_band=True))
    x, y = school["hours"].to_numpy(float), school["marks"].to_numpy(float)
    xs = np.linspace(x.min(), x.max(), 200)
    # the parent on the raw powers, as R predict(lm(marks ~ poly(hours, 2, raw = TRUE)), interval = "confidence")
    band = OLS(y, np.vander(x, 3, increasing=True)).fit().get_prediction(np.vander(xs, 3, increasing=True)).conf_int()
    drawn = _band(ax)
    for low, high in zip(band[::40, 0], band[::40, 1]):
        assert np.isclose(drawn[:, 1], low, rtol=1e-9).any() and np.isclose(drawn[:, 1], high, rtol=1e-9).any()
    assert drawn[:, 1].min() == pytest.approx(band[:, 0].min(), rel=1e-9)
    assert drawn[:, 1].max() == pytest.approx(band[:, 1].max(), rel=1e-9)


def test_fit_dose_response_shades_the_band_drc_gives(needs_r):
    import numpy as np
    import pandas as pd

    from simplydata._r import r_call

    d = r_call('e <- new.env(); utils::data("ryegrass", package = "drc", envir = e); '
               "list(conc = e$ryegrass$conc, rootl = e$ryegrass$rootl)", packages=("drc",))
    data = pd.DataFrame({"conc": np.asarray(d["conc"], dtype=float), "root_length": np.asarray(d["rootl"], dtype=float)})
    chart = sdata.chart(data).draw_dots(x="conc", y="root_length").fit_dose_response(with_confidence_band=True)
    drawn = _band(_panel(chart))
    at = np.array([0.0, 1.0, 3.0, 10.0, 30.0])
    parent = r_call("m <- drc::drm(y ~ x, data = data.frame(x = x, y = y), fct = drc::LL.4()); "
                    "b <- stats::predict(m, newdata = data.frame(x = at), interval = 'confidence'); "
                    "list(low = unname(b[, 2]), high = unname(b[, 3]))", packages=("drc",),
                    x=data["conc"].to_numpy(), y=data["root_length"].to_numpy(), at=at)
    assert np.isclose(drawn[0, 1], np.asarray(parent["low"])[0], rtol=1e-4) or \
        np.isclose(drawn[0, 1], np.asarray(parent["high"])[0], rtol=1e-4)  # at dose 0, the first x drawn
    assert drawn[:, 1].max() == pytest.approx(float(np.max(parent["high"])), rel=1e-4)


@pytest.mark.parametrize("make, said", [
    (lambda: _dots().fit_formula("marks = a + b * hours", with_confidence_band=True), "R predict() of nls() gives none"),
    (lambda: sdata.chart(sdata.get_example("school")).draw_histogram(x="marks", show="density")
     .fit_distribution("normal", with_confidence_band=True), "R MASS::fitdistr() gives none"),
])
def test_fits_without_a_band_in_the_parent_say_so(make, said):
    import re

    with pytest.raises(SimplydataError, match=re.escape(said)):
        make()


def test_a_sibling_option_is_said_to_be_a_simplydata_option():
    """with_confidence_band= is an option of fit_line, fit_curve and fit_dose_response, not a name from another tool:
    the error says so with the code to copy; a real other-tool name (ci= on fit_line) keeps its own wording."""
    import re

    for make in (lambda: _dots().fit_formula("marks = a + b * hours", with_confidence_band=True),
                 lambda: sdata.chart(sdata.get_example("school")).draw_histogram(x="marks", show="density")
                 .fit_distribution("normal", with_confidence_band=True)):
        with pytest.raises(SimplydataError) as error:
            make()
        said = str(error.value)
        assert "a name from another tool" not in said
        assert "an option of other simplydata words" in said
        for word in ("fit_line", "fit_curve", "fit_dose_response"):
            assert f"chart.{word}(with_confidence_band=True)" in said
    with pytest.raises(SimplydataError, match=re.escape("(a name from another tool)")):
        _dots().fit_line(ci=95)


# ---------------------------------------------------------------- chart siblings alike: colour= one colour (R2)
def _rgb(colour):
    from matplotlib.colors import to_rgb

    return to_rgb(colour)


def _face(collection):
    return tuple(collection.get_facecolor()[0][:3])


def test_draw_qq_dots_take_one_colour():
    ax = _panel(sdata.chart(sdata.get_example("school")).draw_qq_dots("marks", colour="red"))
    assert _face(ax.collections[0]) == _rgb("red") and _rgb(ax.lines[0].get_color()) == _rgb("red")
    ax = _panel(sdata.chart(sdata.get_example("school")).draw_qq_dots("marks", against="hours", colour="red"))
    assert _face(ax.collections[0]) == _rgb("red")
    with pytest.raises(SimplydataError, match='for_each_group_in="class"'):
        sdata.chart(sdata.get_example("school")).draw_qq_dots("marks", colour="class")


def test_draw_lag_and_peak_dots_take_one_colour():
    ax = _panel(sdata.chart(sdata.get_example("school")).draw_lag_dots("marks", colour="red"))
    assert _face(ax.collections[0]) == _rgb("red")
    with pytest.raises(SimplydataError, match="each its own colour"):
        sdata.chart(sdata.get_example("school")).draw_lag_dots("marks", rows_back=[1, 2], colour="red")
    chart = sdata.chart(sdata.get_example("sensor")).draw_lines(x="time", y="signal")
    ax = _panel(chart.draw_peak_dots(is_at_least=1, apart=0.05, colour="red"))
    assert _face(ax.collections[-1]) == _rgb("red")


def test_draw_forecast_takes_one_colour(needs_r, capsys):
    table = sdata.table(sdata.get_example("visitors"))
    table.keep_rows_where("museum", is_equal_to="Harbour Museum")
    chart = sdata.chart(table.as_pandas()).draw_lines(x="month", y="visitors")
    ax = _panel(chart.draw_forecast(steps_ahead=12, repeats_every="year", colour="red"))
    assert _rgb(ax.lines[-1].get_color()) == _rgb("red") and _face(ax.collections[-1]) == _rgb("red")
    capsys.readouterr()


def test_draw_difference_dots_take_one_colour(needs_r):
    chart = sdata.chart(sdata.get_example("clinic")).draw_difference_dots(first="device_a", second="device_b",
                                                                           colour="red")
    assert _face(_panel(chart).collections[0]) == _rgb("red")


def test_draw_hexagon_bins_point_to_the_colour_scale():
    import re

    with pytest.raises(SimplydataError, match=re.escape('chart.use_colour_scale("blues")')):
        sdata.chart(sdata.get_example("school")).draw_hexagon_bins(x="hours", y="marks", colour="red")


# ---------------------------------------------------------------- owner decision 2026-12-02 (rank 63)
@pytest.mark.parametrize("fast", ENGINES)
def test_show_differences_from_gives_back_the_differing_cells(fast, capsys):
    import pandas as pd

    school = sdata.get_example("school").as_pandas()
    changed = school.copy()
    changed.loc[changed["marks"] > 70, "marks"] = 70.0
    changed.loc[0, "class"] = "purple"
    table = sdata.table(changed, fast=fast)
    got = table.show_differences_from(school)
    printed = capsys.readouterr().out
    found = changed.compare(school, result_names=("this", "other"))  # the parent: pandas compare
    expected = [(int(row), column, found.at[row, (column, "this")], found.at[row, (column, "other")])
                for row in found.index for column in ("class", "marks")
                if (column, "this") in found.columns and pd.notna(found.at[row, (column, "this")])]
    assert got.get_column_names() == ["row", "column", "this", "other"]
    rows = got.as_pandas()
    assert list(rows.itertuples(index=False, name=None)) == expected
    assert f"{len(expected)} cells differ" in printed
    same = sdata.table(school, fast=fast).show_differences_from(school)
    assert same.get_column_names() == ["row", "column", "this", "other"] and len(same.as_pandas()) == 0
    assert sdata.table(school, fast=fast).show_differences_from(school.head(3)) is None  # cannot be compared


# ---------------------------------------------------------------- owner decision 2026-12-02 (rank 47)
def _bar_heights(ax, sideways=False):
    return [round(float(p.get_width() if sideways else p.get_height()), 9) for p in ax.patches]


@pytest.mark.parametrize("colour, sideways", [(None, False), ("shop", False), (None, True)])
def test_draw_count_bars_show_percent_is_seaborn_countplot_stat_percent(colour, sideways):
    import seaborn as sns
    from matplotlib.figure import Figure

    fruit = sdata.get_example("fruit").as_pandas()
    ax = _panel(sdata.chart(fruit).draw_count_bars(x="fruit", colour=colour, sideways=sideways, show="percent"))
    direct = Figure().add_subplot()
    sns.countplot(data=fruit, **{("y" if sideways else "x"): "fruit"}, hue=colour, stat="percent", ax=direct)
    assert _bar_heights(ax, sideways) == _bar_heights(direct, sideways)
    assert abs(sum(_bar_heights(ax, sideways)) - 100) < 1e-6  # percent of the whole table
    assert (ax.get_xlabel() if sideways else ax.get_ylabel()) == "percent"


def test_draw_count_bars_counts_by_default_and_checks_show():
    import seaborn as sns
    from matplotlib.figure import Figure

    fruit = sdata.get_example("fruit").as_pandas()
    direct = Figure().add_subplot()
    sns.countplot(data=fruit, x="fruit", ax=direct)
    assert _bar_heights(_panel(sdata.chart(fruit).draw_count_bars(x="fruit"))) == _bar_heights(direct)
    with pytest.raises(SimplydataError, match="show"):
        sdata.chart(fruit).draw_count_bars(x="fruit", show="share")
    with pytest.raises(SimplydataError, match="density"):
        sdata.chart(fruit).draw_count_bars(x="fruit", show="density")
    with pytest.raises(SimplydataError, match='stacked="percent"'):
        sdata.chart(fruit).draw_count_bars(x="fruit", colour="shop", stacked=True, show="percent")


# ---------------------------------------------------------------- owner decision 2026-12-02 (show="percent" whole table)
@pytest.mark.parametrize("side_by_side", [False, True])
def test_draw_histogram_percent_with_colour_is_of_the_whole_table(side_by_side):
    import seaborn as sns
    from matplotlib.figure import Figure

    school = sdata.get_example("school").as_pandas()
    ax = _panel(sdata.chart(school).draw_histogram(x="marks", colour="class", show="percent",
                                                   side_by_side=side_by_side))
    direct = Figure().add_subplot()
    sns.histplot(data=school, x="marks", hue="class", stat="percent", common_norm=True, bins=10,
                 multiple="dodge" if side_by_side else "layer", ax=direct)
    assert _bar_heights(ax) == _bar_heights(direct)
    assert abs(sum(_bar_heights(ax)) - 100) < 1e-6


def test_draw_histogram_back_to_back_percent_is_of_the_whole_table():
    school = sdata.get_example("school").as_pandas()
    two = school[school["class"].isin(school["class"].dropna().unique()[:2])]
    ax = _panel(sdata.chart(two).draw_histogram(x="marks", colour="class", back_to_back=True, show="percent"))
    assert abs(sum(abs(h) for h in _bar_heights(ax)) - 100) < 1e-6
