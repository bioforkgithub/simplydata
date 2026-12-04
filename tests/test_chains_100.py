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


# ---------------------------------------------------------------- 6. axis ends: a pair, a range, dates written as text
def test_set_range_takes_the_two_ends_as_one_pair_as_matplotlib_set_xlim_does():
    chart = sdata.chart().draw_dots(x=[1, 2, 3, 4], y=[1, 4, 9, 16])
    assert quiet(chart.set_range_x([0, 6]).as_matplotlib).axes[0].get_xlim() == (0.0, 6.0)  # before: a stop
    assert quiet(chart.set_range_y((0, 20)).as_matplotlib).axes[0].get_ylim() == (0.0, 20.0)


def test_set_range_takes_a_python_range_from_its_first_to_its_last_number_and_says_so(capsys):
    # owner's rule 2026-12-04: a Python reflex works; range(0, 7) holds 0 to 6, so the axis runs 0 to 6, said aloud
    chart = sdata.chart().draw_dots(x=[1, 2, 3, 4], y=[1, 4, 9, 16])
    capsys.readouterr()
    figure = chart.set_range_x(range(0, 7)).as_matplotlib()
    assert figure.axes[0].get_xlim() == (0.0, 6.0)
    said = capsys.readouterr().out
    assert "range(0, 7) holds the numbers 0 to 6" in said and "chart.set_range_x(0, 7)" in said
    assert quiet(chart.set_range_y(range(20, -1, -5)).as_matplotlib).axes[0].get_ylim() == (0.0, 20.0)
    with pytest.raises(SimplydataError, match="needs two ends"):  # one number is not an axis
        chart.set_range_x(range(3, 4))


@pytest.mark.parametrize("fast", ENGINES)
def test_dates_written_as_text_mark_a_chart_of_dates_as_the_dates_do(fast):
    import datetime as dt

    import matplotlib.dates as mdates

    days = [str(dt.date(2025, 1, 1) + dt.timedelta(days=i)) for i in range(0, 400, 7)]
    table = sdata.table({"day": days, "value": list(range(len(days)))}, fast=fast)
    quiet(table.turn_into_dates, "day")
    as_text = (sdata.chart(table).draw_lines(x="day", y="value").set_range_x("2025-03-01", "2025-06-30")
               .shade_between_x("2025-03-01", "2025-04-01").draw_line_at_x("2025-06-01", labelled="mid-year"))
    as_dates = (sdata.chart(table).draw_lines(x="day", y="value").set_range_x(dt.date(2025, 3, 1), dt.date(2025, 6, 30))
                .shade_between_x(dt.date(2025, 3, 1), dt.date(2025, 4, 1))
                .draw_line_at_x(dt.date(2025, 6, 1), labelled="mid-year"))
    text_axes, date_axes = quiet(as_text.as_matplotlib).axes[0], quiet(as_dates.as_matplotlib).axes[0]
    assert text_axes.get_xlim() == date_axes.get_xlim()
    assert [mdates.num2date(v).date() for v in text_axes.get_xlim()] == [dt.date(2025, 3, 1), dt.date(2025, 6, 30)]
    # a chart with no dates still says that it needs numbers
    with pytest.raises(SimplydataError, match="needs numbers"):
        sdata.chart(example(fast=fast)).draw_dots(x="hours", y="marks").set_range_x("2025-01-01", "2025-02-01")


# ---------------------------------------------------------------- 7. a table of one column given as x= (dates in a run)
def test_a_one_column_table_given_as_x_is_its_values():
    days = quiet(sdata.make_run_of_dates, "2025-01-01", how_many=6, every="month")  # a table of one column, "date"
    whole = quiet(sdata.chart().draw_lines, x=days, y=[1, 2, 3, 4, 5, 6])  # before: "x= should be a column name ..."
    column = quiet(sdata.chart().draw_lines, x=quiet(days.get_column, "date"), y=[1, 2, 3, 4, 5, 6])
    assert quiet(whole.get_numbers_drawn).as_pandas().equals(quiet(column.get_numbers_drawn).as_pandas())
    with pytest.raises(SimplydataError, match=r'x=table\.get_column\("name"\)'):  # several columns: which one
        sdata.chart().draw_lines(x=example(), y=[1])


# ---------------------------------------------------------------- 8. the old summary column name says where the values are
@pytest.mark.parametrize("fast", ENGINES)
def test_a_summary_column_written_with_its_old_name_says_the_values_kept_the_name(fast):
    averages = quiet(example(fast=fast).find_average_of, "marks", for_each_group_in="class")
    with pytest.raises(SimplydataError) as stop:  # before: only "Columns you have: class, marks"
        sdata.chart(averages).draw_bars(x="class", y="average of marks")
    said = str(stop.value)
    assert 'after find_average_of("marks", for_each_group_in=...) the values are in "marks"' in said
    assert 'Write "marks" instead of "average of marks"' in said
    with pytest.raises(SimplydataError, match=r'groupby\(\.\.\.\)\["marks"\]\.sum\(\)'):
        quiet(example(fast=fast).find_total_of, "marks", for_each_group_in="class").sort_by("total of marks")
    quiet(sdata.chart(averages).draw_bars(x="class", y="marks").as_matplotlib)  # the advised chain works


# ---------------------------------------------------------------- 9. log scales, a circle on 3D, more sure layer kinds
@pytest.mark.parametrize("fast", ENGINES)
def test_a_log_scale_that_cannot_work_stops_at_the_word(fast, tmp_path):
    marks, weather = example(fast=fast), example("weather", fast=fast)
    with pytest.raises(SimplydataError, match=r"put_ticks_y\(\) puts a tick at 0") as stop:  # before: raw ValueError
        sdata.chart(marks).put_ticks_y(0, 50, 100).use_log_scale_y()
    assert "chart.put_ticks_y(50, 100).use_log_scale_y()" in str(stop.value)
    with pytest.raises(SimplydataError, match="heatmap's y-axis holds its rows as groups"):  # before: raw error
        sdata.chart(weather).draw_heatmap(x="month", y="city", value="rain").use_log_scale_y()
    with pytest.raises(SimplydataError, match=r"use_colour_scale\(log_scale=True\)"):
        sdata.chart(weather).use_log_scale_y().draw_heatmap(x="month", y="city", value="rain")
    quiet(sdata.chart(marks).put_ticks_y(10, 50, 100).use_log_scale_y().draw_dots(x="hours", y="marks").save,
          tmp_path / "log.png")  # the advised kinds of chain still work


@pytest.mark.parametrize("fast", ENGINES)
def test_a_circle_on_a_3d_chart_and_a_line_fit_on_3d_bars_stop_at_the_word(fast):
    with pytest.raises(SimplydataError, match=r"^\.draw_circle\(\) works on flat charts"):  # before: raw AttributeError
        sdata.chart(example(fast=fast)).draw_circle(centre=[5, 70], radius=1).draw_dots_3d(
            x="hours", y="height", z="marks", colour="class")
    weather = example("weather", fast=fast)
    with pytest.raises(SimplydataError, match=r"^\.fit_line\(\) works on dots, but the last chart type is bars_3d"):
        sdata.chart(weather).fit_line().draw_bars_3d(x="month", y="city", z="rain")  # before: at save
    with pytest.raises(SimplydataError, match=r"the last chart type is draw_sticks"):
        sdata.chart(weather).fit_dose_response().draw_sticks(x="month_number", y="rain", colour="city")
    with pytest.raises(SimplydataError, match=r"^\.add_third_y\(\) works on flat charts"):  # before: at save
        sdata.chart(weather).draw_bars_3d(x="month", y="city", z="rain").add_third_y("wind_speed")
    with pytest.raises(SimplydataError, match=r"the last chart type is flow_arrows"):
        sdata.chart(example("island", fast=fast)).draw_smooth_line().draw_flow_arrows(x="east", y="north",
                                                                                    slope_of="height")


@pytest.mark.parametrize("fast", ENGINES)
def test_shade_where_on_a_round_chart_stops_at_the_word(fast):
    weather = example("weather", fast=fast)
    with pytest.raises(SimplydataError, match=r"^\.shade_where\(\) works on flat charts"):  # before: at save
        sdata.chart(weather).draw_polar(angle="wind_direction", distance="wind_speed", colour="city").shade_where(
            "rain > 5")
