"""Reflex sweep names (approved by Manish 2026-12-02): the 23 naming decisions of
design_evidence_private/reflex_names_2026-12-02.md, in the order of that file.

Each test failed before its change. Table words are checked on both engines (fast=False is pandas, fast=True Polars),
and every new word's numbers are checked against its parent package directly.
"""

from __future__ import annotations

import re

import numpy as np
import pytest

import simplydata as sdata
from simplydata import SimplydataError
from simplydata._errors import MissingWordError, SimplydataTypeError

ENGINES = [False, True]


def _school(fast):
    return sdata.table(sdata.get_example("school").as_pandas(), fast=fast)


def _frame(table):
    return table.as_pandas() if hasattr(table, "as_pandas") else table


def _option_stopped(old, new):
    """The message of an old option name (it stopped working in version 0.4.0), as a pattern for match=."""
    return re.escape(f"{old}= is now called {new}= (the old name stopped working in version 0.4.0).")


def _stopped(old, new):
    """The message of an old word name (it stopped working in version 0.3.0), as a pattern for match=."""
    return re.escape(f".{old}() is now called .{new}() (the old name stopped working in version 0.3.0).")


# ---------------------------------------------------------------- 1. "estimate" in every model result
@pytest.mark.parametrize("fast", ENGINES)
def test_1_explain_calls_the_plain_number_estimate_as_statsmodels_params(fast, capsys):
    import statsmodels.formula.api as smf

    got = _frame(_school(fast).explain("marks", using=["hours"])).set_index("term")
    assert "effect" not in got.columns
    fit = smf.ols("marks ~ hours", sdata.get_example("school").as_pandas()).fit()
    assert got.loc["hours", "estimate"] == pytest.approx(fit.params["hours"], rel=1e-10)
    assert "Each effect below" in capsys.readouterr().out  # the printed sentence still says "effect"


def test_1_explain_keeps_the_ratio_names(capsys):
    got = _frame(_school(False).explain("passed", using=["hours"], outcome="yes or no"))
    assert "odds ratio" in got.columns and "estimate" not in got.columns


def test_1_a_link_scale_is_named_estimate_too(capsys):
    got = _frame(_school(False).explain("days_absent", using=["hours"], outcome="counts", link="identity"))
    assert "estimate (identity scale)" in got.columns


def test_1_the_old_column_name_points_to_estimate(capsys):
    result = _school(False).explain("marks", using=["hours"])
    with pytest.raises(SimplydataError, match='"effect" is now called "estimate"'):
        result.get_column("effect")


def test_1_explain_chains_into_a_forest_plot_by_default(capsys, monkeypatch):
    import webbrowser

    monkeypatch.setattr(webbrowser, "open", lambda *a, **k: False)
    result = _school(False).explain("marks", using=["hours", "breakfast"])
    sdata.chart(result).draw_forest_plot(y="term")  # x="estimate" is its default


# ---------------------------------------------------------------- 2. fit_line: one row per term, as fit_curve
@pytest.mark.parametrize("fast", ENGINES)
def test_2_fit_line_gives_one_row_per_term_with_fit_curves_columns(fast, capsys):
    import statsmodels.formula.api as smf

    table = _school(fast)
    line = _frame(table.fit_line(x="hours", y="marks"))
    curve = _frame(table.fit_curve(x="hours", y="marks", of_degree=1))
    assert line["term"].tolist() == ["(intercept)", "hours"]
    assert set(line.columns) <= set(curve.columns) and "slope" not in line.columns
    fit = smf.ols("marks ~ hours", sdata.get_example("school").as_pandas()).fit()
    got = line.set_index("term")
    assert got["estimate"].tolist() == pytest.approx(fit.params.tolist(), rel=1e-10)
    assert got["standard error"].tolist() == pytest.approx(fit.bse.tolist(), rel=1e-9)
    assert got["p-value"].tolist() == pytest.approx(fit.pvalues.tolist(), rel=1e-6)
    assert got.loc["hours", "95 % CI low"] == pytest.approx(fit.conf_int().loc["hours", 0], rel=1e-9)
    assert "goes up by" in capsys.readouterr().out  # the printed sentence still says the slope


def test_2_other_lines_give_the_same_shape(capsys):
    from scipy import stats

    df = sdata.get_example("school").as_pandas()
    got = _frame(_school(False).fit_line(x="hours", y="marks", test_method="theil-sen")).set_index("term")
    ref = stats.theilslopes(df["marks"], df["hours"], alpha=0.95, method="separate")
    assert got.loc["hours", "estimate"] == pytest.approx(ref.slope, rel=1e-12)
    assert got.loc["(intercept)", "estimate"] == pytest.approx(ref.intercept, rel=1e-12)
    assert got.loc["hours", "95 % CI high"] == pytest.approx(ref.high_slope, rel=1e-12)


@pytest.mark.parametrize("fast", ENGINES)
def test_2_fit_line_for_each_group_gives_two_rows_per_group(fast, capsys):
    got = _frame(_school(fast).fit_line(x="hours", y="marks", for_each_group_in="breakfast"))
    assert got.columns[0] == "breakfast" and got["term"].tolist() == ["(intercept)", "hours"] * 2


# ---------------------------------------------------------------- 3. compare_averages_of with a list: the one-column columns
@pytest.mark.parametrize("fast", ENGINES)
def test_3_manova_gives_the_one_column_tests_columns(fast, capsys):
    from statsmodels.multivariate.manova import MANOVA

    df = sdata.get_example("ability_tests").as_pandas()
    table = sdata.table(df, fast=fast)
    got = _frame(table.compare_averages_of(["x1", "x2"], for_each_group_in="school"))
    one = _frame(table.compare_averages_of("x1", for_each_group_in="school"))
    for column in ("test", "what it compares", "statistic name", "statistic", "p-value", "effect size name",
                   "effect size"):
        assert column in got.columns and column in one.columns
    assert "approximate F" in got.columns and "F" not in got.columns and "term" not in got.columns
    assert got["test"].tolist() == ["MANOVA"] * 4 and got["statistic name"][0] == "Pillai's trace"
    ref = MANOVA.from_formula("x1 + x2 ~ school", data=df).mv_test().results["school"]["stat"]
    ref = ref.loc[got["statistic name"].tolist()]
    assert got["statistic"].tolist() == pytest.approx(ref["Value"].astype(float).tolist(), rel=1e-10)
    assert got["approximate F"].tolist() == pytest.approx(ref["F Value"].astype(float).tolist(), rel=1e-10)


def test_3_manova_effect_size_is_r_effectsize(needs_r, capsys):
    from simplydata._r import r_call as r

    df = sdata.get_example("ability_tests").as_pandas()
    got = _frame(sdata.table(df).compare_averages_of(["x1", "x2"], for_each_group_in="school"))
    found = r("m <- stats::manova(cbind(a, b) ~ g, data = data.frame(a = a, b = b, g = factor(g))); "
              "list(eta = effectsize::eta_squared(m, partial = TRUE, verbose = FALSE)$Eta2_partial)", ("effectsize",),
              a=df["x1"].to_numpy(float), b=df["x2"].to_numpy(float), g=df["school"].astype(str).to_numpy(object))
    assert got["effect size"][0] == pytest.approx(float(np.atleast_1d(found["eta"])[0]), rel=1e-10)


# ---------------------------------------------------------------- 4. animate: build_up= (keep= = "which ones stay")
def test_4_animate_build_up_keeps_the_earlier_frames():
    marks = sdata.get_example("marks")
    chart = sdata.chart(marks).draw_dots(x="hours", y="marks").animate(over="subject", build_up=True)
    sizes = [len(t) for _, t in chart._frames()]
    assert sizes == sorted(sizes) and sizes[-1] == len(marks.as_pandas())


def test_4_animate_keep_stops_with_the_new_name(capsys):
    marks = sdata.get_example("marks")
    with pytest.raises(SimplydataTypeError, match=_option_stopped("keep", "build_up")):
        sdata.chart(marks).draw_dots(x="hours", y="marks").animate(over="subject", keep=True)
    new = sdata.chart(marks).draw_dots(x="hours", y="marks").animate(over="subject", build_up=True)
    each = sdata.chart(marks).draw_dots(x="hours", y="marks").animate(over="subject")
    sizes = [len(t) for _, t in each._frames()]
    assert len(sizes) > 1  # build_up=True keeps the values before each picture, as keep=True did
    assert [len(t) for _, t in new._frames()] == [sum(sizes[:i + 1]) for i in range(len(sizes))]
    assert "Note:" not in capsys.readouterr().out


# ---------------------------------------------------------------- 5. how_many= for every "how many rows"
@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("word, extra", [("keep_first_rows", {}), ("keep_last_rows", {}),
                                         ("keep_random_rows", {"with_seed": 1}),
                                         ("keep_biggest_rows", {"by": "marks"}),
                                         ("keep_smallest_rows", {"by": "marks"}),
                                         ("show_first_rows", {}), ("show_last_rows", {})])
def test_5_how_many_on_every_rows_word(word, extra, fast, capsys):
    got = getattr(_school(fast), word)(how_many=3, **extra)
    assert len(_frame(got)) == 3
    capsys.readouterr()
    old = "rows" if word.startswith("show") else "n"
    with pytest.raises(SimplydataTypeError, match=_option_stopped(old, "how_many")):  # the old name stops (0.4.0)
        getattr(_school(fast), word)(**{old: 3}, **extra)


@pytest.mark.parametrize("word", ["show_first_rows", "show_last_rows"])
def test_5_how_many_on_a_grids_show_rows(word, capsys):
    grid = sdata.number_grid([[1, 2], [3, 4], [5, 6]])
    assert getattr(grid, word)(how_many=2).as_numpy().shape == (2, 2)


# ---------------------------------------------------------------- 6. numbers: the table find_ words without "_of"
def test_6_numbers_find_most_common_is_pandas_mode(capsys):
    import pandas as pd

    values = [3, 5, 5, 8, 8, 8, 2]
    assert sdata.number_list(values).find_most_common() == pd.Series(values).mode()[0]


@pytest.mark.parametrize("values", [[3, 5, 5, 8, 8, 8, 2], [3.5, 5.0, 5.0, 8.0]])
def test_6_numbers_find_most_common_keeps_the_kind_of_number(values, capsys):
    # book finding 2026-12-09: whole numbers came back as 29.0 and the sentence said "29.0"; pandas mode() keeps int64
    import pandas as pd

    expected = pd.Series(values).mode()[0].item()
    got = sdata.number_list(values).find_most_common()
    assert got == expected and type(got) is type(expected)
    assert f'is "{expected}"' in capsys.readouterr().out


def test_6_numbers_find_most_common_of_a_whole_number_column():
    import pandas as pd

    fruit = sdata.get_example("fruit")
    expected = pd.Series(fruit.as_pandas()["count"]).mode()[0].item()
    got = fruit.get_column("count").find_most_common()
    assert got == expected and type(got) is int


def test_6_numbers_count_different_values_is_pandas_nunique(capsys):
    import pandas as pd

    values = [3, 5, 5, 8, float("nan")]
    assert sdata.number_list(values).count_different_values() == pd.Series(values).nunique()


def test_6_numbers_find_summary_is_the_table_words(capsys):
    values = [3.0, 5, 5, 8, 12]
    got = _frame(sdata.number_list(values).find_summary(show=["average", "range"]))
    import pandas as pd

    s = pd.Series(values)
    assert float(got["average"][0]) == pytest.approx(s.mean())
    assert float(got["range"][0]) == pytest.approx(s.max() - s.min())


def test_6_numbers_find_interval_is_scipy_bootstrap(capsys):
    from scipy import stats

    values = [61.0, 55, 70, 48, 66, 59, 72, 63, 58, 67]
    got = _frame(sdata.number_list(values).find_interval(summary="average", interval=95))
    ref = stats.bootstrap((np.array(values),), np.mean, confidence_level=0.95, n_resamples=9999, method="BCa",
                          rng=np.random.default_rng(1))
    low = [c for c in got.columns if "CI low" in c][0]
    assert float(got[low][0]) == pytest.approx(ref.confidence_interval.low, rel=1e-9)


@pytest.mark.parametrize("typed, word", [("find_mode", "find_most_common()"), ("find_range", 'show=["range"]')])
def test_6_numbers_find_mode_and_find_range_point_to_the_words(typed, word):
    with pytest.raises(MissingWordError, match="In simplydata this is") as found:
        getattr(sdata.number_list([1, 2, 2]), typed)
    assert word in str(found.value)


# ---------------------------------------------------------------- 7. chart show_/hide_ pairs
def _dots_chart():
    return sdata.chart(sdata.get_example("school")).draw_dots(x="hours", y="marks")


def _heatmap():
    return sdata.chart(sdata.get_example("weather")).draw_heatmap(x="month", y="city", value="rain")


def _ax(chart):
    return chart._render().axes[0]


def test_7_show_frame_gives_the_frame_back():
    usual = _ax(_dots_chart())
    ax = _ax(_dots_chart().hide_frame().show_frame())
    assert ax.axison and ax.spines["left"].get_visible() == usual.spines["left"].get_visible()


def test_7_show_frame_with_sides_draws_those_lines():
    ax = _ax(_dots_chart().show_frame("top", "right"))
    assert ax.spines["top"].get_visible() and ax.spines["right"].get_visible()  # matplotlib spines
    ax = _ax(_dots_chart().hide_frame("top", "left").show_frame("left"))
    assert ax.spines["left"].get_visible() and not ax.spines["top"].get_visible()


@pytest.mark.parametrize("axis", ["x", "y"])
def test_7_show_ticks_after_hide_ticks(axis):
    ax = _ax(getattr(getattr(_dots_chart(), f"hide_ticks_{axis}")(), f"show_ticks_{axis}")())
    ticks = ax.get_xticklabels() if axis == "x" else ax.get_yticklabels()
    assert any(t.get_text() for t in ticks)


@pytest.mark.parametrize("axis", ["x", "y"])
def test_7_hide_small_ticks_after_show_small_ticks(axis):
    chart = getattr(getattr(_dots_chart(), f"show_small_ticks_{axis}")(), f"hide_small_ticks_{axis}")()
    ax = _ax(chart)
    part = ax.xaxis if axis == "x" else ax.yaxis
    assert len(part.get_minorticklocs()) == 0


def test_7_show_colour_bar_and_hide_counts_on_colour_bar():
    usual = len(_heatmap()._render().axes)
    assert len(_heatmap().hide_colour_bar().show_colour_bar()._render().axes) == usual
    assert len(_heatmap().show_counts_on_colour_bar().hide_counts_on_colour_bar()._render().axes) == usual


# ---------------------------------------------------------------- 8. use_scale_x("even"): back from a log scale
@pytest.mark.parametrize("axis", ["x", "y"])
@pytest.mark.parametrize("value", ["even", "linear"])
def test_8_use_scale_even_goes_back_from_a_log_scale(axis, value, capsys):
    chart = getattr(_dots_chart(), f"use_log_scale_{axis}")()
    ax = _ax(getattr(chart, f"use_scale_{axis}")(value))
    assert (ax.get_xscale() if axis == "x" else ax.get_yscale()) == "linear"  # matplotlib's name for it
    if value == "linear":
        assert '"even"' in capsys.readouterr().out


def test_8_use_scale_even_after_another_scale():
    ax = _ax(_dots_chart().use_scale_y("square root").use_scale_y("even"))
    assert ax.get_yscale() == "linear"


# ---------------------------------------------------------------- 9. remove_biggest_rows, remove_smallest_rows
@pytest.mark.parametrize("fast", ENGINES)
def test_9_remove_biggest_and_smallest_rows_leave_the_others_as_pandas(fast, capsys):
    df = sdata.get_example("school").as_pandas()
    got = _frame(_school(fast).remove_biggest_rows(5, by="marks")).reset_index(drop=True)
    want = df.drop(df.nlargest(5, "marks", keep="first").index).reset_index(drop=True)
    assert got.equals(want)
    got = _frame(_school(fast).remove_smallest_rows(2, by="marks", for_each_group_in="breakfast"))
    gone = df.groupby("breakfast", group_keys=False).apply(lambda g: g.nsmallest(2, "marks", keep="first")).index
    assert got.reset_index(drop=True).equals(df.drop(gone).reset_index(drop=True))


def test_9_remove_random_rows_points_to_keep_random_rows():
    with pytest.raises(MissingWordError, match="In simplydata this is") as found:
        _school(False).remove_random_rows
    assert "keep_random_rows(" in str(found.value)


# ---------------------------------------------------------------- 10. fit_formula: one row per letter
@pytest.mark.parametrize("fast", ENGINES)
def test_10_fit_formula_gives_one_row_per_letter_with_fit_curves_columns(fast, capsys):
    from scipy import optimize

    growth = sdata.get_example("growth").as_pandas()
    applia = growth[growth["country"] == "Applia"].reset_index(drop=True)
    got = _frame(sdata.table(applia, fast=fast).fit_formula("population = a * exp(b * (year - 2000))"))
    assert got["term"].tolist() == ["a", "b"] and "standard error of a" not in got.columns
    for column in ("estimate", "standard error", "statistic name", "statistic", "p-value", "95 % CI low",
                   "95 % CI high", "R squared", "AIC", "rows", "converged", "method", "note"):
        assert column in got.columns
    found, cov = optimize.curve_fit(lambda year, a, b: a * np.exp(b * (year - 2000)), applia["year"],
                                    applia["population"], p0=[1, 1], method="trf", max_nfev=20000, xtol=1e-15,
                                    ftol=1e-15, gtol=1e-15, jac="3-point", diff_step=np.finfo(float).eps ** (1 / 3))
    assert got["estimate"].tolist() == pytest.approx(list(found), rel=1e-7)
    assert got["standard error"].tolist() == pytest.approx(list(np.sqrt(np.diag(cov))), rel=1e-6)


def test_10_the_fit_still_chains_into_add_predicted_column_and_known(capsys):
    table = sdata.get_example("growth")
    fit = table.fit_formula("population = a * exp(b * (year - 2000))", for_each_group_in="country")
    table.add_predicted_column("population = a * exp(b * (year - 2000))", using=fit, for_each_group_in="country")
    assert "predicted population" in table.get_column_names()
    marks = sdata.get_example("marks")
    line = marks.fit_formula("marks = a * hours + b")
    found = sdata.find_where_biggest("a * x + b - x**2", known=line, between=[0, 50])
    a = line.get_cell_at("a", "estimate")
    assert found.get_cell_at(row=0, column="x") == pytest.approx(a / 2, abs=1e-7)


# ---------------------------------------------------------------- 11. write_small_title_under_title, hide_title
def _texts(fig):
    return [t.get_text() for t in fig.findobj(lambda a: hasattr(a, "get_text")) if t.get_text()]


def test_11_small_title_goes_between_the_title_and_the_chart():
    chart = _dots_chart().write_title_on_top("Marks").write_small_title_under_title("Class 2A, 2026")
    fig = chart._render()
    ax = fig.axes[0]
    from matplotlib.backends.backend_agg import FigureCanvasAgg

    FigureCanvasAgg(fig).draw()
    renderer = fig.canvas.get_renderer()
    small = [a for a in ax.texts if a.get_text() == "Class 2A, 2026"][0]
    title = ax.title.get_window_extent(renderer)
    line = small.get_window_extent(renderer)
    top_of_axes = ax.get_window_extent(renderer).y1
    assert title.y0 >= line.y1 - 1 and line.y0 >= top_of_axes - 1  # title above the line, the line above the chart


def test_11_hide_title_takes_the_title_away_and_write_title_brings_it_back():
    fig = _dots_chart().write_title_on_top("Marks").hide_title()._render()
    assert "Marks" not in _texts(fig)
    fig = _dots_chart().hide_title().write_title_on_top("Marks")._render()
    assert fig.axes[0].get_title() == "Marks"


def test_11_write_subtitle_points_to_the_word():
    with pytest.raises(MissingWordError, match="In simplydata this is") as found:
        _dots_chart().write_subtitle
    assert "write_small_title_under_title(" in str(found.value)


# ---------------------------------------------------------------- 12. numbers.find_correlation_with
@pytest.mark.parametrize("test_method, parent", [("pearson", "pearsonr"), ("spearman", "spearmanr"),
                                                 ("kendall", "kendalltau")])
def test_12_numbers_find_correlation_with_is_scipy(test_method, parent, capsys):
    from scipy import stats

    x, y = [1.0, 2, 3, 4, 5, 6], [50.0, 55, 61, 70, 68, 75]
    got = sdata.number_list(x).find_correlation_with(sdata.number_list(y), test_method=test_method)
    assert float(got) == pytest.approx(getattr(stats, parent)(x, y)[0], rel=1e-12)


def test_12_find_correlation_with_needs_the_same_length():
    with pytest.raises(SimplydataError, match="same length"):
        sdata.number_list([1, 2, 3]).find_correlation_with([1, 2])


# ---------------------------------------------------------------- 13. numbers.turn_into_z_scores, turn_into_ranks
def test_13_turn_into_z_scores_is_scipy_zscore(capsys):
    from scipy import stats

    values = [3.0, 5, 8, 5, 2, 9]
    got = sdata.number_list(values).turn_into_z_scores()
    assert got.as_numpy().tolist() == pytest.approx(stats.zscore(values, ddof=1).tolist(), rel=1e-12)
    assert got.undo().as_numpy().tolist() == values


@pytest.mark.parametrize("when_tied, method", [("share the best place", "min"), ("share the average place", "average"),
                                               ("no gaps", "dense"), ("in table order", "first")])
def test_13_turn_into_ranks_is_pandas_rank(when_tied, method, capsys):
    import pandas as pd

    values = [3.0, 5, 8, 5, 2, 9]
    got = sdata.number_list(values).turn_into_ranks(when_tied=when_tied)
    want = pd.Series(values).rank(method=method, ascending=False)
    assert got.as_numpy().tolist() == pytest.approx(want.tolist())


# ---------------------------------------------------------------- 14. find_middle_range(interval=)
def test_14_find_middle_range_takes_interval_and_old_percent_stops(capsys):
    from scipy import stats

    distribution = sdata.distribution("normal", average=50, standard_deviation=10)
    got = distribution.find_middle_range(interval=90).as_numpy()
    assert got.tolist() == pytest.approx([stats.norm.ppf(0.05, 50, 10), stats.norm.isf(0.05, 50, 10)], rel=1e-12)
    with pytest.raises(SimplydataTypeError, match=_option_stopped("percent", "interval")):
        distribution.find_middle_range(percent=90)


# ---------------------------------------------------------------- 15. system words start with a verb
def test_15_system_words_with_a_verb_give_scipys_numbers(capsys):
    from scipy import signal

    system = sdata.system("1 / (s**2 + 2*s + 5)")
    got = _frame(system.find_step_response(time_points=[0.0, 0.5, 1.0, 1.5]))
    _, want = signal.step(([1], [1, 2, 5]), T=[0.0, 0.5, 1.0, 1.5])
    assert got["output"].tolist() == pytest.approx(want.tolist(), rel=1e-9, abs=1e-12)
    assert system.check_if_stable() is True
    assert system.find_steady_gain() == pytest.approx(0.2)
    poles = _frame(system.find_poles())
    assert len(poles) == 2
    loop = system.feed_into(sdata.system("1 / s")).add_feedback()
    assert _frame(loop.turn_into_table())["denominator"].tolist() == pytest.approx([1, 2, 5, 1])
    assert system.turn_into_steps(time_step=0.1).draw_chart() is not None


@pytest.mark.parametrize("old, new", [("step_response", "find_step_response"), ("poles", "find_poles"),
                                      ("is_stable", "check_if_stable"), ("steady_gain", "find_steady_gain"),
                                      ("table", "turn_into_table")])
def test_15_old_system_names_stop_with_the_new_name(old, new, capsys):
    system = sdata.system("1 / (s**2 + 2*s + 5)")
    with pytest.raises(MissingWordError, match=_stopped(old, new)):
        getattr(system, old)()
    assert "Note:" not in capsys.readouterr().out
    assert getattr(system, new)() is not None  # the new word works


# ---------------------------------------------------------------- 16. check_random_order (check_if_ = True/False)
@pytest.mark.parametrize("fast", ENGINES)
def test_16_check_random_order_is_the_runs_test_and_the_old_name_stops(fast, capsys):
    from statsmodels.sandbox.stats.runs import runstest_1samp

    table = _school(fast)
    got = _frame(table.check_random_order("marks")).iloc[0]
    values = sdata.get_example("school").as_pandas()["marks"].to_numpy(float)
    left = values[values != np.median(values)]  # values at the median are left out, as R randtests::runs.test()
    z, p = runstest_1samp(left, cutoff=np.median(values), correction=False)
    assert got["p-value"] == pytest.approx(p, rel=1e-9)
    capsys.readouterr()
    with pytest.raises(MissingWordError, match=_stopped("check_if_random_order", "check_random_order")):
        table.check_if_random_order("marks")


# ---------------------------------------------------------------- 18. use_colour_scale(log_scale=)
def test_18_use_colour_scale_takes_log_scale_and_old_log_stops(capsys):
    from matplotlib.colors import LogNorm

    chart = _heatmap().use_colour_scale("viridis", log_scale=True)
    assert any(isinstance(getattr(a, "norm", None), LogNorm) for a in chart._render().axes[0].get_children())
    with pytest.raises(SimplydataTypeError, match=_option_stopped("log", "log_scale")):
        _heatmap().use_colour_scale("viridis", log=True)


# ---------------------------------------------------------------- 17. full_turn= for every angle option
@pytest.mark.parametrize("word, func", [("take_sin", np.sin), ("take_cos", np.cos), ("take_tan", np.tan)])
def test_17_take_trig_takes_full_turn_defaults_unchanged(word, func, capsys):
    values = [0.0, 30, 45, 60]
    got = getattr(sdata.number_list(values), word)(full_turn=360).as_numpy()
    assert got.tolist() == pytest.approx(func(np.deg2rad(values)).tolist(), rel=1e-12, abs=1e-12)
    assert getattr(sdata.number_list(values), word)(full_turn="degrees").as_numpy().tolist() == got.tolist()
    hours = getattr(sdata.number_list([0.0, 6, 12]), word)(full_turn=24).as_numpy()
    assert hours.tolist() == pytest.approx(func(np.array([0.0, 6, 12]) * 2 * np.pi / 24).tolist(), abs=1e-12)
    plain = getattr(sdata.number_list(values), word)().as_numpy()  # radians, as NumPy, as before
    assert plain.tolist() == pytest.approx(func(np.array(values)).tolist(), rel=1e-12)
    with pytest.raises(SimplydataTypeError, match=re.escape(
            'degrees=True is now called full_turn="degrees" (the old name stopped working in version 0.4.0).')):
        getattr(sdata.number_list(values), word)(degrees=True)


def test_17_find_angles_to_takes_full_turn(capsys):
    from scipy import linalg

    a = np.array([[1.0, 0], [0, 1], [0, 0]])
    c = np.array([[1.0], [1], [1]])
    want = linalg.subspace_angles(a, c)
    assert sdata.number_grid(a).find_angles_to(sdata.number_grid(c)).as_numpy().tolist() == pytest.approx(
        np.degrees(want).tolist())  # degrees, as before
    got = sdata.number_grid(a).find_angles_to(sdata.number_grid(c), full_turn="radians").as_numpy()
    assert got.tolist() == pytest.approx(want.tolist())
    with pytest.raises(SimplydataTypeError, match=re.escape(
            'in_radians=True is now called full_turn="radians" (the old name stopped working in version 0.4.0).')):
        sdata.number_grid(a).find_angles_to(sdata.number_grid(c), in_radians=True)


# ---------------------------------------------------------------- 19. the two ways back from a transform
def test_19_fourier_inverse_option_points_to_the_sdata_word():
    with pytest.raises(SimplydataError) as found:
        sdata.number_list([1.0, 2, 3, 4]).take_fourier_transform(inverse=True)
    said = str(found.value)
    assert "sdata.find_inverse_fourier_transform(table)" in said and "take_cosine_transform(inverse=True)" in said


def test_19_the_written_way_back_works(capsys):
    numbers = sdata.number_list([1.0, 2, 3, 4, 3, 2])
    back = sdata.find_inverse_fourier_transform(numbers.take_fourier_transform(show="all"))
    assert back.as_numpy().tolist() == pytest.approx([1.0, 2, 3, 4, 3, 2])


def test_19_find_inverse_cosine_transform_points_to_inverse_true():
    with pytest.raises(MissingWordError, match="In simplydata this is") as found:
        sdata.find_inverse_cosine_transform
    assert "take_cosine_transform(inverse=True)" in str(found.value)


# ---------------------------------------------------------------- 22. slope and area: a pointer from each spelling
@pytest.mark.parametrize("typed, word", [("find_slope_curve", "turn_into_slope_curve()"),
                                         ("find_area_curve", "turn_into_area_curve()")])
def test_22_curve_pointers(typed, word):
    curve = sdata.curve_through_points(x=[0, 5, 10, 20], y=[8.1, 7.9, 6.2, 5.0])
    with pytest.raises(MissingWordError, match="In simplydata this is") as found:
        getattr(curve, typed)
    assert f"curve.{word}" in str(found.value)


@pytest.mark.parametrize("typed, word", [("turn_into_slope_formula", "find_slope_formula()"),
                                         ("turn_into_area_formula", "find_area_formula()")])
def test_22_formula_pointers(typed, word):
    pytest.importorskip("sympy")
    with pytest.raises(MissingWordError, match="In simplydata this is") as found:
        getattr(sdata.formula("x**2 + 3*x"), typed)
    assert f"formula.{word}" in str(found.value)


# ---------------------------------------------------------------- 20. find_ in front of the noun words
@pytest.mark.parametrize("old, new", [("rate_of", "find_rate_of"), ("agreement_between", "find_agreement_between"),
                                      ("limits_of_agreement", "find_limits_of_agreement"),
                                      ("reliability_of", "find_reliability_of")])
def test_20_old_noun_words_stop_and_name_the_new_word(old, new, capsys):
    table = _school(False)
    assert callable(getattr(table, new))
    with pytest.raises(MissingWordError, match=_stopped(old, new)):
        getattr(table, old)
    assert "Note:" not in capsys.readouterr().out


@pytest.mark.parametrize("fast", ENGINES)
def test_20_find_limits_of_agreement_is_bland_altman(fast, capsys):
    import pandas as pd

    data = pd.DataFrame({"a": [10.0, 12, 9, 15, 11, 14, 13, 10], "b": [11.0, 12, 10, 14, 12, 15, 12, 11]})
    got = _frame(sdata.table(data, fast=fast).find_limits_of_agreement("a", "b"))
    difference = data["a"] - data["b"]
    assert got["average difference"][0] == pytest.approx(difference.mean(), rel=1e-12)


# ---------------------------------------------------------------- 21. redo, the opposite of undo
@pytest.mark.parametrize("fast", ENGINES)
def test_21_table_redo_puts_the_undone_step_back(fast, capsys):
    table = _school(fast)
    table.keep_rows_where("marks > 60")
    kept = _frame(table).copy()
    table.undo()
    assert len(_frame(table)) == len(sdata.get_example("school").as_pandas())
    table.redo()
    assert _frame(table).equals(kept)
    table.redo()
    assert "Nothing to redo" in capsys.readouterr().out


def test_21_a_new_step_after_undo_leaves_nothing_to_redo(capsys):
    table = _school(False)
    table.keep_rows_where("marks > 60")
    table.undo()
    table.sort_by("marks")
    capsys.readouterr()
    table.redo()
    assert "Nothing to redo" in capsys.readouterr().out


def test_21_redo_on_numbers_chart_and_formula(capsys):
    numbers = sdata.number_list([1.0, 2, 3])
    numbers.add(5)
    numbers.undo()
    assert numbers.redo().as_numpy().tolist() == [6.0, 7, 8]
    chart = _dots_chart().use_log_scale_y()
    chart.undo()
    assert _ax(chart.redo()).get_yscale() == "log"
    pytest.importorskip("sympy")
    formula = sdata.formula("(x + 1)**2")
    formula.turn_into_sum()
    expanded = str(formula)
    formula.undo()
    assert str(formula.redo()) == expanded


# ---------------------------------------------------------------- 23. turn_into_log_odds pairs with turn_into_chances
def test_23_turn_into_log_odds_is_scipy_logit_and_goes_back(capsys):
    from scipy import special

    values = [0.2, 0.5, 0.8]
    numbers = sdata.number_list(values).turn_into_log_odds()
    assert numbers.as_numpy().tolist() == pytest.approx(special.logit(values).tolist(), rel=1e-12)
    assert numbers.turn_into_chances().as_numpy().tolist() == pytest.approx(values, rel=1e-12)
    capsys.readouterr()
    with pytest.raises(MissingWordError, match=_stopped("take_log_odds", "turn_into_log_odds")):
        sdata.number_list(values).take_log_odds()


# ---------------------------------------------------------------- 2 (extended): with_bends= and changes_at=, one row per term
def test_2_changes_at_gives_one_row_per_term_with_statsmodels_numbers(capsys):
    import pandas as pd
    import statsmodels.formula.api as smf

    rng = np.random.default_rng(3)
    month = np.arange(1.0, 61.0)
    cases = 50 + 0.4 * month - 8 * (month >= 37) - 0.3 * np.clip(month - 37, 0, None) + rng.normal(0, 1, 60)
    df = pd.DataFrame({"month": month, "cases": cases})
    got = _frame(sdata.table(df).fit_line(x="month", y="cases", changes_at=37)).set_index("term")
    assert got.index.tolist() == ["(intercept)", "slope before", "level change", "slope change", "slope after"]
    df["after"] = (df["month"] >= 37).astype(float)
    df["since"] = df["after"] * (df["month"] - 37)
    ref = smf.ols("cases ~ month + after + since", df).fit()
    assert got["estimate"].tolist()[:4] == pytest.approx(ref.params.tolist(), rel=1e-9)
    assert got["statistic"].tolist()[:4] == pytest.approx(ref.tvalues.tolist(), rel=1e-9)
    assert got.loc["slope after", "estimate"] == pytest.approx(ref.params["month"] + ref.params["since"], rel=1e-9)


def test_2_with_bends_gives_one_row_per_term(needs_r, capsys):
    import pandas as pd

    x = np.arange(0.0, 40.0)
    y = np.where(x < 20, 1 + 0.5 * x, 11 - 0.2 * (x - 20)) + np.sin(x) * 0.05
    got = _frame(sdata.table(pd.DataFrame({"x": x, "y": y})).fit_line(x="x", y="y", with_bends=1))
    assert got["term"].tolist() == ["(intercept)", "bend 1", "slope 1", "slope 2"]
    assert "Davies p-value" in got.columns and "estimate" in got.columns
