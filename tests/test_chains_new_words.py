"""The words and options added after the chain sweep of 2026-12-04, joined to the words around them (sweep of 2026-12-22
on 0.4.0, both table engines).

The first part is the fault that sweep found: a word that gives back a new table (explain, show_rows_that_pull_model,
compare_percent_to ...) followed by a word that asks for a column of the table before it stopped with only the list of
columns; now it also says where that column is and what to write. The second part: a word written after a correlation,
which is one number, stopped with a plain AttributeError. Parts 3 and 4: share tiles and shared circles joined to
another drawing or a log scale drew a wrong picture in silence, and marks_as_picture=True passed on matplotlib's own
warnings. The tests of these faults fail on 0.4.0. Part 5 keeps chains of new words that need R, which the sweep on the
laptop left out.
"""

from __future__ import annotations

import contextlib
import copy
import io
import json
import pickle

import numpy as np
import pandas as pd
import pytest

import simplydata as sdata
from simplydata import SimplydataError

ENGINES = [False, True]  # pandas, then Polars (fast=True)


def example(name="school", fast=False):
    return sdata.table(sdata.get_example(name), fast=fast)


def quiet(call, *args, **kwargs):
    with contextlib.redirect_stdout(io.StringIO()):
        return call(*args, **kwargs)


# ---------------------------------------------------------------- 1. a column of the table before a new table
@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("first", [
    lambda t: t.show_rows_that_pull_model("marks", using=["hours", "sleep"], show="all measures"),
    lambda t: t.explain("marks", using=["hours", "sleep"], test_whether="hours = sleep"),
    lambda t: t.compare_percent_to("passed", value="yes", percent=50),
    lambda t: t.find_most_common_of("days_absent", for_each_group_in="school"),
], ids=["pull", "explain", "percent", "most common"])
def test_a_column_of_the_table_before_is_pointed_to(first, fast):
    table = example(fast=fast)
    result = quiet(first, table)
    with pytest.raises(SimplydataError) as stop:
        quiet(result.check_model_of, "marks", using=["hours", "sleep"], show="what each column adds")
    said = str(stop.value)
    assert said.startswith('Column "marks" not found.\nColumns you have: ')
    assert '"marks" is still in the table you started from' in said
    assert "table.check_model_of(...)" in said
    # the advised way works: the table you started from still has the column
    quiet(table.check_model_of, "marks", using=["hours", "sleep"], show="what each column adds")


def test_the_table_two_words_back_is_pointed_to_as_well():
    counts = quiet(quiet(example().count_rows, for_each_group_in="class").find_summary_of, "count")
    with pytest.raises(SimplydataError, match='"hours" is still in the table you started from'):
        quiet(counts.find_average_of, "hours")


def test_no_pointer_for_a_column_that_never_was_there_or_when_there_is_other_advice():
    table = example()
    result = quiet(table.explain, "marks", using=["hours", "sleep"])
    with pytest.raises(SimplydataError) as stop:
        quiet(result.find_average_of, "shoe size")
    assert "started from" not in str(stop.value)
    with pytest.raises(SimplydataError) as stop:
        quiet(table.find_average_of, "shoe size")
    assert "started from" not in str(stop.value)
    table.remove_columns("marks")  # a step on the table itself keeps its own advice (undo)
    with pytest.raises(SimplydataError) as stop:
        quiet(table.get_column, "marks")
    assert "table.undo()" in str(stop.value) and "started from" not in str(stop.value)


# ---------------------------------------------------------------- 2. a word after a number
def test_a_word_after_a_correlation_stops_with_the_order_that_works():
    table = example()
    r = quiet(table.find_correlation_between, "hours", "marks")
    with pytest.raises(SimplydataError) as stop:  # before: a plain "AttributeError: sort_by"
        r.sort_by("hours")
    said = str(stop.value)
    assert "gave back one number" in said and "the chain ends at a number" in said
    assert 'table.sort_by(...).find_correlation_between("hours", "marks")' in said
    assert 'table.find_correlation_between("hours", "marks", show="result table")' in said
    # both advised ways work
    assert quiet(quiet(table.make_copy().sort_by, "hours").find_correlation_between, "hours", "marks") == pytest.approx(r)
    row = quiet(quiet(table.find_correlation_between, "hours", "marks", show="result table").sort_by, "r")
    assert row.get_cell_at(row=0, column="r") == pytest.approx(r)


def test_a_word_that_gives_a_new_table_is_started_from_the_table_again():
    r = quiet(example().find_correlation_between, "hours", "marks", test_method="spearman")
    with pytest.raises(SimplydataError) as stop:
        r.find_average_of("marks")
    said = str(stop.value)
    assert "Start that step from the table again:\n  table.find_average_of(...)" in said
    assert 'table.find_correlation_between("hours", "marks", test_method="spearman", show="result table")' in said
    with pytest.raises(SimplydataError, match="the chain ends at a number"):
        r.no_such_word  # noqa: B018


def test_a_word_after_the_correlation_of_two_lists_names_the_numbers_words():
    numbers = sdata.number_list([1, 2, 3, 4, 5])
    r = quiet(numbers.find_correlation_with, sdata.number_list([50, 55, 61, 70, 68]))
    with pytest.raises(SimplydataError) as stop:
        r.round_to(1)
    assert "numbers.round_to(...).find_correlation_with(other_numbers)" in str(stop.value)
    with pytest.raises(AttributeError) as habit:  # before: named a table with columns the user never made
        r.pvalue  # noqa: B018
    assert 'numbers.find_correlation_with(other_numbers, show="result table")' in str(habit.value)


def test_a_word_after_the_parts_of_a_grid_says_to_take_one_part():
    grid = sdata.number_grid([[4, 2], [2, 3]])
    parts = quiet(grid.break_down, test_method="qr")
    with pytest.raises(SimplydataError) as stop:  # before: "'_Parts' object has no attribute 'find_determinant'"
        parts.find_determinant()
    first = next(iter(parts.keys()))
    assert f'parts["{first}"].find_determinant(...)' in str(stop.value)
    quiet(parts[first].find_determinant)
    assert not hasattr(parts, "find_determinant") and list(copy.deepcopy(parts).keys()) == list(parts.keys())
    assert list(pickle.loads(pickle.dumps(parts)).keys()) == list(parts.keys())


def test_the_number_still_behaves_as_a_python_number():
    r = quiet(example().find_correlation_between, "hours", "marks")
    assert not hasattr(r, "sort_by") and not hasattr(r, "shape") and getattr(r, "sort_by", 7) == 7
    assert isinstance(r, float) and round(r, 1) == round(float(r), 1) and f"{r:.3f}" == f"{float(r):.3f}"
    assert type(copy.copy(r)) is float and type(copy.deepcopy(r)) is float
    assert type(pickle.loads(pickle.dumps(r))) is float
    assert np.asarray(r).dtype == float and np.round(r, 2) == round(float(r), 2)
    assert pd.Series([r, r]).tolist() == [float(r), float(r)] and json.dumps(r) == json.dumps(float(r))


# ---------------------------------------------------------------- 3. tiles and circles keep a chart of their own
# Before: dots landed on the tiles at places that mean nothing, a log scale left out every tile at the bottom, and
# circles on a log scale gave an empty page, all without a word.
TILES = ("clinic", lambda c: c.draw_share_tiles(x="ward", colour="infected"), "draw_share_tiles")
CIRCLES = ("fruit", lambda c: c.draw_shared_circles("fruit", colour="shop"), "draw_shared_circles")


def own_places(which):
    if which is CIRCLES:
        pytest.importorskip("matplotlib_venn")
    return which


@pytest.mark.parametrize("which", [TILES, CIRCLES], ids=["tiles", "circles"])
@pytest.mark.parametrize("own_first", [True, False])
def test_another_drawing_with_tiles_or_circles_stops_at_the_word_with_advice_that_runs(which, own_first):
    name, own, word = own_places(which)
    table = example(name)
    x = "ward" if name == "clinic" else "fruit"
    steps = [own, lambda c: c.draw_count_bars(x=x)]
    chart = sdata.chart(table)
    first, second = steps if own_first else steps[::-1]
    quiet(first, chart)
    with pytest.raises(SimplydataError) as stop:
        quiet(second, chart)
    said = str(stop.value)
    assert said.startswith(f".{word}() draws") and "cannot share one chart with .draw_count_bars()" in said
    code = "\n".join(line[4:] for line in said.splitlines() if line.startswith("    "))
    quiet(exec, code, {"sdata": sdata, "table": table, "chart": sdata.chart(table).draw_count_bars(x=x)})
    chart.write_title_on_top("Still fine")._render()  # the word that stopped left the chart as it was


@pytest.mark.parametrize("which", [TILES, CIRCLES], ids=["tiles", "circles"])
@pytest.mark.parametrize("scale", [lambda c: c.use_log_scale_y(), lambda c: c.use_log_scale_x(through_zero=True),
                                   lambda c: c.use_scale_y("square root")], ids=["log y", "log x", "root y"])
@pytest.mark.parametrize("own_first", [True, False])
def test_a_scale_of_numbers_with_tiles_or_circles_stops_at_the_word(which, scale, own_first):
    name, own, word = own_places(which)
    chart = sdata.chart(example(name))
    first, second = (own, scale) if own_first else (scale, own)
    quiet(first, chart)
    with pytest.raises(SimplydataError, match=rf"\.{word}\(\) draws .* so \.use_(log_)?scale_[xy]\(\) cannot share"):
        quiet(second, chart)


@pytest.mark.parametrize("which", [TILES, CIRCLES], ids=["tiles", "circles"])
def test_a_second_picture_stops_and_words_that_only_decorate_still_work(which, tmp_path):
    name, own, word = own_places(which)
    chart = quiet(own, sdata.chart(example(name)))
    with pytest.raises(SimplydataError, match=rf"a second \.{word}\(\) on the same chart"):
        quiet(own, chart)
    quiet(chart.write_title_on_top("A", bold=True).draw_border_round_page().save, tmp_path / "a.png")
    undone = quiet(sdata.chart(example(name)).draw_count_bars(x="ward" if name == "clinic" else "fruit").undo)
    quiet(own, undone)._render()


# ---------------------------------------------------------------- 4. marks that cannot be stored as a picture
@pytest.mark.parametrize("draw", [
    lambda c: c.draw_all_dots(x="class", y="marks"),
    lambda c: c.draw_dots_3d(x="hours", y="height", z="marks"),
    lambda c: c.draw_dots(x="hours", y="marks").draw_line_with_slope(1),
], ids=["swarm", "3D", "slope"])
def test_marks_as_picture_says_plainly_what_it_cannot_store(draw, tmp_path, capsys, recwarn):
    chart = draw(sdata.chart(example("marks")))
    chart.save(tmp_path / "a.svg", marks_as_picture=True)
    assert "stay marks and the file may not get smaller" in capsys.readouterr().out
    assert not [w for w in recwarn if "asterization" in str(w.message)]  # before: matplotlib's own warning
    sdata.chart(example("marks")).draw_dots(x="hours", y="marks").save(tmp_path / "b.svg", marks_as_picture=True)
    assert "stay marks" not in capsys.readouterr().out  # nothing said when every mark is stored


# ---------------------------------------------------------------- 5. chains of new words that need R
@pytest.mark.parametrize("fast", ENGINES)
def test_filter_then_model_averages_picture_then_title_then_save(fast, needs_r, tmp_path):
    table = quiet(example(fast=fast).keep_rows_where, "sleep > 5")
    chart = quiet(table.find_model_averages_of, "marks", over_range_of="hours", using=["hours", "breakfast"],
                  with_picture=True)
    quiet(chart.write_title_on_top("Marks by hours", bold=True).draw_border_round_page().save, tmp_path / "a.png")
    assert (tmp_path / "a.png").stat().st_size > 1000


@pytest.mark.parametrize("fast", ENGINES)
def test_filter_then_change_points_by_ranks_then_columns(fast, needs_r):
    table = quiet(example("river", fast).keep_rows_where, "station", is_equal_to="Station A")
    found = quiet(table.find_change_points_in, "nitrate", sorted_by="date", based_on="ranks")
    direct = quiet(quiet(example("river").keep_rows_where, "station", is_equal_to="Station A").find_change_points_in,
                   "nitrate", sorted_by="date", based_on="ranks")
    assert len(found) == 2
    assert list(found.get_column("p-value")) == pytest.approx(list(direct.get_column("p-value")), rel=1e-12)


@pytest.mark.parametrize("fast", ENGINES)
def test_filter_then_exact_matching_then_a_column(fast, needs_r):
    options = dict(for_each_group_in="treat", allowing_for=["race", "married", "nodegree"], effect_for="1",
                   test_method="matching on same values")
    found = quiet(quiet(example("job_training", fast).keep_rows_where, "age < 40").compare_balanced_groups_of, "re78",
                  **options)
    direct = quiet(quiet(example("job_training").keep_rows_where, "age < 40").compare_balanced_groups_of, "re78",
                   **options)
    assert list(found.get_column("estimate")) == pytest.approx(list(direct.get_column("estimate")), rel=1e-12)


# ---------------------------------------------------------------- 6. a sorted_by= column that is not in the table
@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("based_on", ["averages", "ranks"])
@pytest.mark.parametrize("first, missing", [
    (lambda t: t.remove_columns("date"), "date"),
    (lambda t: t.find_average_of("nitrate", for_each_group_in="station"), "date"),
    (lambda t: t, "dates"),  # a slip of the keyboard, with no chain at all
], ids=["removed", "new table", "misspelt"])
def test_change_points_sorted_by_a_column_that_is_gone(first, missing, based_on, fast):
    # found by the chain sweep of 2026-12-23 on 0.4.1: a plain KeyError (pandas) or ColumnNotFoundError (Polars)
    table = quiet(first, example("river", fast))
    column = "nitrate" if "nitrate" in table.as_pandas().columns else table.as_pandas().columns[-1]
    with pytest.raises(SimplydataError) as stop:
        quiet(table.find_change_points_in, column, sorted_by=missing, for_each_group_in="station", based_on=based_on)
    assert str(stop.value).startswith(f'Column "{missing}" not found.\n')


# ---------------------------------------------------------------- 7. the same seed, the same number of factors
def test_hidden_factors_repeat_with_the_same_seed(needs_r):
    # found by the chain sweep of 2026-12-23 on 0.4.1: on Linux and Mac, psych's parallel analysis simulated in worker
    # processes that do not follow set.seed(), so ten rows gave 1 factor in one run and 2 in the next
    table = quiet(example("ability_tests").keep_rows_by_position, 10, to=20)
    columns = [f"x{i}" for i in range(1, 10)]
    runs = [quiet(table.find_hidden_factors_behind, columns, with_seed=1).as_pandas() for _ in range(12)]
    for again in runs[1:]:
        pd.testing.assert_frame_equal(again, runs[0], check_exact=True)


# ---------------------------------------------------------------- 8. a table with no rows left, or too few
def no_rows(name, fast):
    return sdata.table(sdata.get_example(name).as_pandas().iloc[:0], fast=fast)


@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("name, word, step", [
    ("sensor", "add_smoothed_column", lambda t: t.add_smoothed_column(
        "smooth", from_column="signal", test_method="savitzky-golay", window=11, sorted_by="time")),
    ("visitors", "compare_forecasts_for", lambda t: t.compare_forecasts_for(
        "visitors", sorted_by="month", repeats_every="year", for_each_group_in="museum")),
    ("visitors", "add_trend_and_season", lambda t: t.add_trend_and_season(
        "visitors", sorted_by="month", repeats_every="year", for_each_group_in="museum")),
    ("visitors", "find_trend_of", lambda t: t.find_trend_of(
        "visitors", sorted_by="month", for_each_group_in="museum")),
    ("clinic", "find_rate_of", lambda t: t.find_rate_of(
        "infections", time="patient_days", for_each_group_in="ward")),
    ("sensor", "draw_spectrum", lambda t: t.start_chart().draw_spectrum("signal", sorted_by="time")),
    ("sensor", "draw_spectrum", lambda t: t.start_chart().draw_spectrum(
        "signal", "vibration", sorted_by="time", show="coherence")),
    ("sensor", "draw_spectrum_over_time", lambda t: t.start_chart().draw_spectrum_over_time(
        "signal", sorted_by="time", window=100)),
    ("sensor", "draw_cross_correlation_bars", lambda t: t.start_chart().draw_cross_correlation_bars(
        "signal", "vibration", sorted_by="time", rows_back=20)),
])
def test_a_table_with_no_rows_stops_with_that_advice(name, word, step, fast):
    # found by the chain sweep of 2026-12-23 on 0.4.1: plain Python errors, an answer with no columns, or
    # "Method: None, as R None"
    table = no_rows(name, fast)
    assert len(table) == 0
    with pytest.raises(SimplydataError) as stop:
        quiet(step, table)
    assert str(stop.value).startswith("The table has no rows")
    assert f".{word}() has nothing to" in str(stop.value)


@pytest.mark.parametrize("fast", ENGINES)
def test_one_chart_for_each_group_of_no_rows(fast, tmp_path):
    chart = no_rows("marks", fast).start_chart()
    with pytest.raises(SimplydataError, match="The table has no rows"):
        quiet(lambda: chart.draw_one_chart_for_each_group_in("class", per_row=3).save(tmp_path / "a.png"))


@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("rows", [1, 3])
def test_two_correlations_need_four_rows(rows, fast):
    # one row: a plain ValueError of SciPy; three rows: "values from nan to nan fit the data"
    table = quiet(example("marks", fast).show_first_rows, rows)
    with pytest.raises(SimplydataError, match="at least 4 rows"):
        quiet(table.compare_correlations, ["hours", "marks"], ["height", "marks"])


@pytest.mark.parametrize("fast", ENGINES)
def test_no_none_in_what_is_said_about_few_rows(fast, capsys, tmp_path):
    assert no_rows("river", fast).make_one_table_for_each_group_in("station") == {}
    quiet(example("marks", fast).show_first_rows, 1).start_chart().draw_density(x="marks").save(tmp_path / "a.png")
    said = capsys.readouterr().out
    assert "None" not in said
    assert '0 tables: the table has no rows' in said and '"marks" has one value only' in said
