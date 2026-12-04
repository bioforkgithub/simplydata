"""Chains 100 % (owner's rule, 2026-12-04): every chain works, or stops at the word with advice.

From the chain sweep of 2026-12-04 on main 755b0f3 (both table engines). Each test below fails on 755b0f3 and passes
after its fix: a reasonable reflex now works with the parent package's result, and a combination that cannot make
sense stops at the word (not later at save() or show()) with a SimplydataError that gives the working code.
"""

from __future__ import annotations

import contextlib
import io

import pytest

import simplydata as sdata
from simplydata import SimplydataError

ENGINES = [False, True]  # pandas, then Polars (fast=True)


def example(name="marks", fast=False):
    return sdata.table(sdata.get_example(name), fast=fast)


def quiet(call, *args, **kwargs):
    with contextlib.redirect_stdout(io.StringIO()):
        return call(*args, **kwargs)


# ---------------------------------------------------------------- 1. tick formats on an axis of groups stop at the word
@pytest.mark.parametrize("fast", ENGINES)
def test_a_number_format_on_an_axis_of_groups_stops_at_the_word_with_the_other_axis_as_code(fast, tmp_path):
    chart = sdata.chart(example(fast=fast)).draw_all_dots(x="class", y="marks")
    with pytest.raises(SimplydataError) as stop:
        chart.write_ticks_x_as("thousands")  # before: no stop here, only at save()
    said = str(stop.value)
    assert "the x-axis shows groups (names)" in said
    assert 'chart.write_ticks_y_as("thousands")' in said
    quiet(chart.write_ticks_y_as("thousands").save, tmp_path / "ok.png")  # the advised chain works
    # with no layer yet the format waits for it, as before
    quiet(sdata.chart(example(fast=fast)).write_ticks_x_as("thousands").draw_dots(x="hours", y="marks").save,
          tmp_path / "later.png")


# ---------------------------------------------------------------- 2. a word given before a drawing word it does not fit
@pytest.mark.parametrize("fast", ENGINES)
def test_a_smooth_line_or_a_fitted_distribution_given_first_stops_at_the_drawing_word_it_does_not_fit(fast, tmp_path):
    weather = example("weather", fast=fast)
    with pytest.raises(SimplydataError, match=r"^\.draw_smooth_line\(\) works on dots, but the last chart type is lines"):
        sdata.chart(weather).draw_smooth_line().draw_lines(x="month", y="temperature", colour="city")
    with pytest.raises(SimplydataError, match=r"^\.fit_distribution\(\) works on histogram or density, but the last "
                                              r"chart type is dots"):
        sdata.chart(example(fast=fast)).fit_distribution("normal").draw_dots(x="hours", y="marks")
    # the chains that fit still work in either order, as before
    quiet(sdata.chart(example(fast=fast)).fit_line().draw_dots(x="hours", y="marks").save, tmp_path / "a.png")
    quiet(sdata.chart(example(fast=fast)).draw_smooth_line().draw_dots(x="hours", y="marks").save, tmp_path / "b.png")
    quiet(sdata.chart(example(fast=fast)).fit_distribution("normal").draw_histogram(x="marks", show="density").save,
          tmp_path / "c.png")
    one_city = quiet(weather.keep_rows_where, "city", is_equal_to="Frostby")
    quiet(sdata.chart(one_city).draw_smooth_line(test_method="moving average", window=3)
          .draw_lines(x="month_number", y="temperature").save, tmp_path / "d.png")


# ---------------------------------------------------------------- 3. use_colours given a dict of group: colour
@pytest.mark.parametrize("fast", ENGINES)
def test_colours_given_as_a_dict_stop_at_the_word_and_the_advised_chain_colours_each_group(fast):
    from matplotlib.colors import to_hex

    chart = sdata.chart(example("weather", fast=fast)).draw_lines(x="month_number", y="temperature", colour="city")
    with pytest.raises(SimplydataError) as stop:  # before: "does not know the colour {...}", with no way to do it
        chart.use_colours({"Sunnyvale": "gold", "Rainbridge": "grey", "Frostby": "navy"})
    advised = 'chart.order_legend("Sunnyvale", "Rainbridge", "Frostby").use_colours("gold", "grey", "navy")'
    assert advised in str(stop.value)
    quiet(eval, advised, {"chart": chart})
    axes = quiet(chart.as_matplotlib).axes[0]
    drawn = {line.get_label(): to_hex(line.get_color()) for line in axes.get_lines()}
    assert (drawn["Sunnyvale"], drawn["Rainbridge"], drawn["Frostby"]) == ("#ffd700", "#808080", "#000080")


# ---------------------------------------------------------------- 4. a chart of numbers: the one-column words need no x=
@pytest.mark.parametrize("word", ["draw_histogram", "draw_density", "draw_cumulative_share"])
def test_a_chart_of_numbers_draws_a_histogram_or_density_of_its_one_column(word):
    numbers = sdata.make_random_numbers(how_many=200, average=2, standard_deviation=0.5, with_seed=1)
    implicit = quiet(getattr(numbers.start_chart(), word))  # before: "needs x=, for example ...(x="marks")"
    explicit = quiet(getattr(numbers.start_chart(), word), x="value")
    assert quiet(implicit.get_numbers_drawn).as_pandas().equals(quiet(explicit.get_numbers_drawn).as_pandas())
    with pytest.raises(SimplydataError, match="needs x="):  # a table of several columns still says which one
        getattr(sdata.chart(example()), word)()


# ---------------------------------------------------------------- 5. one whole number with a list of positions (NumPy)
def test_get_numbers_at_pairs_takes_one_whole_number_with_a_list_as_numpy_does():
    grid = quiet(sdata.number_list(0, to=11).make_number_grid, rows=3)
    g = grid.as_numpy()
    # before: "needs as many rows as columns ... it got 2 rows and 1 columns"
    assert quiet(grid.get_numbers_at_pairs, rows=[1, 2], columns=3).as_numpy().tolist() == g[[1, 2], 3].tolist()
    assert quiet(grid.get_numbers_at_pairs, rows=0, columns=[0, 2, 3]).as_numpy().tolist() == g[0, [0, 2, 3]].tolist()
    with pytest.raises(SimplydataError, match="as many rows as columns"):  # two lists still pair one to one
        grid.get_numbers_at_pairs(rows=[1, 2], columns=[3, 1, 0])
