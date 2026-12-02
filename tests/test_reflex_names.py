"""Reflex sweep names (approved by Manish 2026-12-02): the 23 naming decisions of
design_evidence_private/reflex_names_2026-12-02.md, in the order of that file.

Each test failed before its change. Table words are checked on both engines (fast=False is pandas, fast=True Polars),
and every new word's numbers are checked against its parent package directly.
"""

from __future__ import annotations

import numpy as np
import pytest

import simplydata as sdata
from simplydata import SimplydataError
from simplydata._errors import MissingWordError

ENGINES = [False, True]


def _school(fast):
    return sdata.table(sdata.get_example("school").as_pandas(), fast=fast)


def _frame(table):
    return table.as_pandas() if hasattr(table, "as_pandas") else table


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


def test_4_animate_keep_still_works_with_a_note(capsys):
    marks = sdata.get_example("marks")
    old = sdata.chart(marks).draw_dots(x="hours", y="marks").animate(over="subject", keep=True)
    new = sdata.chart(marks).draw_dots(x="hours", y="marks").animate(over="subject", build_up=True)
    assert [len(t) for _, t in old._frames()] == [len(t) for _, t in new._frames()]
    assert "build_up" in capsys.readouterr().out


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
    again = getattr(_school(fast), word)(**{old: 3}, **extra)  # the old name still works, with a note
    assert _frame(again).equals(_frame(got))
    assert "how_many" in capsys.readouterr().out


@pytest.mark.parametrize("word", ["show_first_rows", "show_last_rows"])
def test_5_how_many_on_a_grids_show_rows(word, capsys):
    grid = sdata.number_grid([[1, 2], [3, 4], [5, 6]])
    assert getattr(grid, word)(how_many=2).as_numpy().shape == (2, 2)


# ---------------------------------------------------------------- 6. numbers: the table find_ words without "_of"
def test_6_numbers_find_most_common_is_pandas_mode(capsys):
    import pandas as pd

    values = [3, 5, 5, 8, 8, 8, 2]
    assert sdata.number_list(values).find_most_common() == pd.Series(values).mode()[0]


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
