"""What a chart says about rows it cannot show: infinite values, values outside the edges, empty places in a stack. The
marks are read back from the drawing; they are the same as before (seaborn's and matplotlib's own)."""

import warnings

import matplotlib
import numpy as np
import pytest

import simplydata as sdata
from simplydata import SimplydataError

matplotlib.use("Agg")
ENGINES = ["pandas", "polars"]


@pytest.fixture(params=ENGINES)
def make(request):
    def build(data):
        if request.param == "polars":
            pytest.importorskip("polars")
            return sdata.table(data, fast=True)
        return sdata.table(data)
    return build


def drawn(chart, capsys):
    """The axes and what was said while drawing."""
    with warnings.catch_warnings():
        warnings.simplefilter("error", RuntimeWarning)
        figure = chart.as_matplotlib()
    figure = figure[0] if isinstance(figure, tuple) else figure
    return figure.axes[0], capsys.readouterr().out


def heights(ax):
    return [round(float(p.get_height()), 6) for p in ax.patches if p.get_height() == p.get_height()]


LEFT_OUT = 'Note: 1 row with an infinite value in "v" was left out of this chart.'


@pytest.mark.parametrize("draw", [
    lambda c: c.draw_bars(x="g", y="v"), lambda c: c.draw_dots(x="n", y="v"), lambda c: c.draw_lines(x="n", y="v"),
    lambda c: c.draw_histogram(x="v"), lambda c: c.draw_density(x="v")], ids=["bars", "dots", "lines", "histogram", "density"])
def test_infinite_values_are_named(make, draw, capsys):
    table = make({"g": list("aabb"), "n": [1, 2, 3, 4], "v": [1, np.inf, 2, 4]})
    ax, out = drawn(draw(table.start_chart()), capsys)
    assert LEFT_OUT in out
    if "each bar" in out:
        assert heights(ax) == [1, 3]
        assert "(1 to 2 rows per bar)" in out


def test_no_note_without_infinite_values(make, capsys):
    ax, out = drawn(make({"g": list("aabb"), "v": [1, 3, 2, 4.0]}).start_chart().draw_bars(x="g", y="v"), capsys)
    assert heights(ax) == [2, 3] and "infinite" not in out and "left out" not in out


def test_values_outside_the_edges_are_counted(make, capsys):
    table = make({"v": [1, 1, 2, 2.5, 3, 9]})
    ax, out = drawn(table.start_chart().draw_histogram(x="v", with_bins=[0, 2, 4], show="percent"), capsys)
    assert heights(ax) == [40, 60]
    assert 'Note: 1 row with "v" outside the edges of with_bins= (0 to 4) is not in this chart; the percents' in out
    _, out = drawn(table.start_chart().draw_histogram(x="v", with_bins=[0, 5, 10]), capsys)
    assert "outside" not in out


def test_count_bars_count_the_rows_with_an_empty_y(make, capsys):
    table = make({"g": ["a", "a", "a", "b", "b", "c", "c", None], "v": [1, None, 3, 4, 5, None, None, 6]})
    ax, out = drawn(table.start_chart().draw_bars(x="g", y="v", show="count"), capsys)
    assert heights(ax) == [3, 2, 2]
    assert 'Note: 1 row with empty "g" was left out of this chart.' in out


def test_two_values_with_one_name_share_a_bar(capsys):
    ax, out = drawn(sdata.table({"g": [1, "1", "z"], "v": [5, 50, 7]}).start_chart().draw_bars(x="g", y="v"), capsys)
    assert heights(ax) == [27.5, 7]
    assert "they share one bar here, as in seaborn" in out


def test_empty_place_in_a_stacked_area_is_said(make, capsys):
    table = make({"n": [1, 2, 3, 1, 2, 3], "g": list("aaabbb"), "v": [5, None, 5, 1, 1, 1]})
    _, out = drawn(table.start_chart().draw_area(x="n", y="v", colour="g", stacked=True), capsys)
    assert "1 place where a group has no value counted as 0 in the stack" in out


def test_small_numbers_on_a_heatmap_are_not_zero():
    from simplydata.words.charts import _nice_number

    assert [_nice_number(v) for v in (0.0004, 0.00004, -0.0004567, 1.5e-12)] == ["0.0004", "4e-05", "-0.000457", "1.5e-12"]
    assert [_nice_number(v) for v in (0, 0.001, 0.0014, 0.1234, 12.34, 123.4, 5, None)] == [
        "0", "0.001", "0.001", "0.123", "12.3", "123", "5", ""]


def test_a_line_through_an_infinite_value_gives_advice(make):
    chart = make({"x": [1, 2, 3, 4], "y": [1, 2, np.inf, 4]}).start_chart().draw_dots(x="x", y="y").fit_line(show_equation=True)
    with pytest.raises(SimplydataError, match='"y" holds 1 infinite value'):
        chart.as_matplotlib()


def test_a_bar_of_one_row_has_no_error_bar_and_says_so(make, capsys):
    table = make({"g": list("aaab"), "v": [1, 2, 3, 4.0]})
    _, out = drawn(table.start_chart().draw_bars(x="g", y="v", error="confidence interval"), capsys)
    assert "1 group has only one row, so it is drawn without an error bar" in out


def test_a_chart_without_rows_says_so(make, capsys):
    table = make({"g": list("ab"), "v": [1, 2.0]})
    table.keep_rows_where("v", is_above=5)
    _, out = drawn(table.start_chart().draw_dots(x="g", y="v"), capsys)
    assert "the table has no rows, so this chart is empty" in out


def test_a_group_missing_from_the_legend_is_named(make, capsys):
    table = make({"g": ["_a", "_a", "b", "b"], "x": [1, 2, 1, 2], "v": [1, 2, 3, 4.0]})
    ax, out = drawn(table.start_chart().draw_lines(x="x", y="v", colour="g"), capsys)
    shown = [t.get_text() for t in ax.get_legend().get_texts()]
    assert ("_a" in shown) or 'Note: "_a" is drawn but not in the legend' in out
