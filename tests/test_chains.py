"""Chain fixes (2026-11-30): chains of words work as freely as pandas and matplotlib chains.

From the chaining sweep of 42,516 chains (2026-11-30). The tests of each fix fail on e99964d (the commit this batch
starts from), and test_previously_failing_sweep_chains runs a representative set of the chains that failed in the
sweep.
"""

from __future__ import annotations

import contextlib
import copy
import io
import pickle
import re
import warnings

import numpy as np
import pytest

import simplydata as sdata
from simplydata import SimplydataError


def marks():
    return sdata.table(sdata.get_example("marks"))


def quiet(call, *args, **kwargs):
    with contextlib.redirect_stdout(io.StringIO()):
        return call(*args, **kwargs)


# ---------------------------------------------------------------- 1. D7: a group summary keeps the column's name
@pytest.mark.parametrize("word, plural", [("find_average_of", "averages"), ("find_median_of", "medians"),
                                          ("find_total_of", "totals"), ("find_biggest_of", "biggest values"),
                                          ("find_smallest_of", "smallest values"),
                                          ("find_standard_deviation_of", "standard deviations")])
def test_a_group_summary_keeps_the_column_name_and_the_next_word_finds_it(word, plural, capsys):
    result = getattr(marks(), word)("marks", for_each_group_in="class")
    assert result.get_column_names() == ["class", "marks"]  # as pandas df.groupby("class")["marks"].mean()
    assert f'The new table\'s column "marks" holds the {plural}.' in capsys.readouterr().out
    quiet(result.sort_by, "marks", biggest_first=True)  # the next word finds the column


def test_the_sweep_chain_of_cause_1_works():
    table = marks()
    result = quiet(lambda: table.keep_rows_where("subject", is_equal_to="Maths")
                   .find_average_of("marks", for_each_group_in="class").sort_by("marks", biggest_first=True))
    assert result.get_column("marks").as_numpy().tolist() == pytest.approx([68.3333333, 65.6666667, 54.3333333])


def test_percentiles_and_weighted_summaries_keep_the_name_too(capsys):
    assert marks().find_percentile_of("marks", 90, for_each_group_in="class").get_column_names() == ["class", "marks"]
    assert marks().find_percentile_of("marks", 90, for_each_group_in="class", test_method="hazen").get_column_names() \
        == ["class", "marks"]
    weighted = sdata.table({"g": ["a", "a", "b"], "x": [1.0, 3.0, 5.0], "w": [1, 3, 1]})
    assert weighted.find_average_of("x", weights="w", for_each_group_in="g").get_column_names() == ["g", "x"]
    assert weighted.find_median_of("x", weights="w", for_each_group_in="g").get_column_names() == ["g", "x"]
    capsys.readouterr()


def test_a_summary_with_several_measures_points_to_the_column_that_holds_the_values():
    # find_average_of(interval=) and find_interval_of now keep "marks" (owner, 2026-12-02, rank 26 and its extension),
    # so the chain goes on; the pointer is checked on the share of the total, which names its column "total of marks"
    interval = quiet(marks().find_average_of, "marks", for_each_group_in="class", interval=95)
    quiet(interval.sort_by, "marks")
    quiet(quiet(marks().find_interval_of, "marks", "average", resamples=99).sort_by, "marks")
    shares = quiet(marks().find_percent_of_rows_where, "marks", for_each_group_in="class")
    with pytest.raises(SimplydataError) as stop:
        shares.sort_by("marks")
    said = str(stop.value)
    assert 'The values of "marks" are in "total of marks"' in said
    assert 'rename_column("total of marks", to="marks")' in said


# ---------------------------------------------------------------- 2. undo: once per line, and undo takes the line back
def test_the_undo_reminder_is_said_once_per_line_and_names_both_ways_back(capsys):
    table = marks()
    table.keep_rows_where("marks", is_above=40).keep_first_rows(30).keep_last_rows(20)
    out = capsys.readouterr().out
    assert out.count("The table was changed") == 1
    assert ("(The table was changed: table.undo() takes back this line. To keep the original, start the chain with "
            "table.make_copy(); if you only want to step back, undo() is lighter, because it needs no second copy of "
            "the table.)") in out.splitlines()[0]
    table.keep_rows_where("marks", is_above=50)  # a single step on its own line keeps the short reminder
    assert capsys.readouterr().out.endswith("The table was changed (table.undo() takes it back).\n")


def test_undo_takes_back_the_whole_last_line(capsys):
    table = marks()
    table.keep_rows_where("marks", is_above=40).keep_first_rows(30).sort_by("marks")
    table.keep_rows_where("marks", is_above=60)
    assert len(table) < 30
    table.undo()  # the last line: one step
    assert len(table) == 30
    table.undo()  # the line before: all three steps of the chain
    assert len(table) == 54
    assert "the 3 steps of the last line" in capsys.readouterr().out
    table.undo()
    assert "Nothing to undo" in capsys.readouterr().out


def test_a_chain_over_several_lines_is_one_line_and_each_pass_of_a_loop_is_its_own(capsys):
    table = marks()
    (table.keep_rows_where("subject", is_equal_to="Maths")
          .keep_first_rows(10))
    for size in (8, 6, 4):
        table.keep_first_rows(size)
    out = capsys.readouterr().out
    assert out.count("The table was changed") == 4  # the chain once, each pass of the loop once
    table.undo()
    assert len(table) == 6  # one pass of the loop
    table.undo().undo()
    assert len(table) == 10  # the other two passes
    table.undo()
    assert len(table) == 54  # both steps of the chain over two lines
    assert "the 2 steps of the last line" in capsys.readouterr().out


def test_a_table_with_line_steps_can_still_be_copied_and_pickled(capsys):
    table = marks()
    table.keep_rows_where("marks", is_above=40).keep_first_rows(30)
    again = pickle.loads(pickle.dumps(table))
    again.undo()
    assert len(again) == 54
    other = copy.copy(table)
    other.undo()
    assert len(other) == 54 and len(table) == 30
    capsys.readouterr()


# ---------------------------------------------------------------- 3. find_ words only look; make_ words make anew
def test_find_envelope_and_find_edges_leave_the_numbers_as_they_are(capsys):
    numbers = sdata.number_list(4, 8, 15, 16, 23, 42, 8, 3, 9, 12)
    envelope = numbers.find_envelope()
    assert envelope is not numbers and numbers.as_numpy().tolist() == [4, 8, 15, 16, 23, 42, 8, 3, 9, 12]
    grid = sdata.number_grid([[4, 1, 2], [1, 3, 0], [2, 0, 5]])
    for found in (grid.find_envelope(), grid.find_edges(test_method="sobel")):
        assert found is not grid
    assert grid.as_numpy().tolist() == [[4, 1, 2], [1, 3, 0], [2, 0, 5]]
    capsys.readouterr()


def test_make_columns_orthogonal_gives_a_new_grid_as_the_other_make_words(capsys):
    pytest.importorskip("sympy")
    grid = sdata.number_grid([[1, 1], [1, 0]])
    columns = grid.make_columns_orthogonal()
    assert columns is not grid and grid.as_numpy().tolist() == [[1, 1], [1, 0]]
    assert columns.as_numpy().tolist() == [[1, 0.5], [1, -0.5]]
    capsys.readouterr()


# ---------------------------------------------------------------- 4. chart mistakes are said at the word
def test_a_chart_word_that_needs_dots_stops_at_the_word():
    with pytest.raises(SimplydataError, match="fit_line.. works on dots, but the last chart type is bars"):
        sdata.chart(sdata.get_example("marks")).draw_bars(x="name", y="marks").fit_line()
    chart = sdata.chart(sdata.get_example("marks")).fit_line()  # nothing drawn yet: dots may still come
    with pytest.raises(SimplydataError, match="fit_line.. works on dots, but the last chart type is bars"):
        chart.draw_bars(x="name", y="marks")
    with pytest.raises(SimplydataError, match="fit_distribution.. works on histogram or density"):
        sdata.chart(sdata.get_example("marks")).fit_distribution("normal").draw_all_dots(x="class", y="marks")


def test_a_chart_word_in_a_working_order_still_works(tmp_path):
    chart = sdata.chart(sdata.get_example("marks")).fit_line().draw_dots(x="hours", y="marks")
    quiet(chart.save, tmp_path / "fit.png")
    assert (tmp_path / "fit.png").exists()


# ---------------------------------------------------------------- 5. no raw crashes
@pytest.mark.parametrize("chain, said", [
    (lambda n, g: n.keep_each_number_that(is_above=50).take_fourier_transform(time_step=0.005),
     'There are no numbers: the numbers are empty after the step'),
    (lambda n, g: n.keep_each_number_that(is_above=50).convolve_with([1, 2, 1]), "so .convolve_with() has nothing"),
    (lambda n, g: g.find_null_space().find_condition_number(), "The grid is empty (3 rows and 0 columns)"),
    (lambda n, g: g.find_null_space().change_size_to(rows=4, columns=6), "The grid is empty"),
    (lambda n, g: g.find_null_space().get_numbers_at_pairs(rows=[0], columns=[0]), "The grid has no columns"),
    (lambda n, g: n.check_if_prime().find_percentile(90), "yes/no values"),
    (lambda n, g: g.turn_into_yes_or_no(is_above=20).round_to(2), "yes/no values"),
])
def test_empty_numbers_and_yes_no_values_stop_with_words(chain, said, capsys):
    numbers = sdata.number_list(4, 8, 15, 16, 23, 42, 8, 3, 9, 12)
    grid = sdata.number_grid([[4, 1, 2], [1, 3, 0], [2, 0, 5]])
    with pytest.raises(SimplydataError) as stop:
        chain(numbers, grid)
    assert said in str(stop.value)
    capsys.readouterr()


def test_a_position_message_has_no_doubled_letters():
    grid = sdata.number_grid([[4, 1, 2], [1, 3, 0]])
    with pytest.raises(SimplydataError) as stop:
        grid.get_numbers_at_pairs(rows=[0], columns=[6])
    said = str(stop.value)
    assert said.startswith("columns= needs whole numbers from 0 to 2 (positions count from 0, as in Python") and \
        "3 columns)" in said
    assert "columns==" not in said and "columnss" not in said


def test_one_reading_has_a_fourier_transform_without_a_raw_error(capsys):
    table = sdata.number_list([5]).take_fourier_transform(time_step=0.1)
    assert "with one reading there is only frequency 0" in capsys.readouterr().out
    assert len(table) == 1


@pytest.mark.parametrize("flat, three_d", [
    (lambda c: c.shade_between_y(40, 60), lambda c: c.draw_dots_3d(x="hours", y="height", z="marks")),
    (lambda c: c.draw_rectangle(x_between=[4, 6], y_between=[60, 80]),
     lambda c: c.draw_dots_3d(x="hours", y="height", z="marks")),
])
def test_flat_chart_words_stop_at_the_word_on_3d_charts(flat, three_d):
    with pytest.raises(SimplydataError, match="works on flat charts with an x and a y axis, not on 3D charts"):
        flat(three_d(sdata.chart(sdata.get_example("marks"))))
    with pytest.raises(SimplydataError, match=r"not on 3D charts \(.draw_dots_3d\(\) makes one\)"):
        three_d(flat(sdata.chart(sdata.get_example("marks"))))


def test_flat_chart_words_stop_at_the_word_on_polar_charts():
    with pytest.raises(SimplydataError, match="not on round .polar. charts"):
        (sdata.chart(sdata.get_example("weather")).draw_line_with_slope(1, through=(0, 0))
         .draw_polar(angle="wind_direction", distance="wind_speed", colour="city"))


def test_a_zoom_box_off_the_chart_stops_instead_of_a_memory_error(tmp_path):
    chart = sdata.chart(sdata.get_example("marks")).add_zoom_box(x_between=[2, 4], y_between=[40, 60])
    chart.draw_line_at_x(2010, labelled="2010")
    with pytest.raises(SimplydataError, match="zooms in on a part that is not on this chart"):
        quiet(chart.save, tmp_path / "zoom.png")


def test_an_entry_added_to_an_outside_legend_keeps_the_picture_its_size(tmp_path):
    chart = sdata.chart(sdata.get_example("marks")).add_to_legend("Flood level", colour="red")
    chart.draw_map_of_empty_cells()
    fig = quiet(chart._render)
    from matplotlib.backends.backend_agg import FigureCanvasAgg

    box = fig.get_tightbbox(FigureCanvasAgg(fig).get_renderer())
    assert box.width < 20 and box.height < 20  # inches; it was about 4500 x 2400 (MemoryError at save)


def test_sorted_by_on_a_result_table_says_which_column_is_missing(capsys):
    spectrum = sdata.get_example("sensor").find_spectrum_of("signal", sorted_by="time")
    with pytest.raises(SimplydataError, match='Column "signal" not found'):
        spectrum.find_each_peak_that("signal", sorted_by="time", is_at_least=1, apart=0.05)
    with pytest.raises(SimplydataError, match='Column "time" not found'):
        spectrum.find_each_peak_that("power", sorted_by="time", is_at_least=1)
    capsys.readouterr()


def test_a_flipped_table_with_mixed_columns_goes_to_polars(capsys):
    pytest.importorskip("polars")
    flipped = marks().swap_rows_and_columns()
    assert "mix text and numbers, so they hold text" in capsys.readouterr().out
    assert flipped.as_polars().shape == (6, 55)


def test_adding_two_tables_says_which_word_does_it():
    with pytest.raises(SimplydataError) as stop:
        marks() + marks()
    said = str(stop.value)
    assert said.startswith("Tables are not added with +.") and "add_rows_from(other)" in said
    with pytest.raises(SimplydataError):
        sum([marks(), marks()])


# ---------------------------------------------------------------- 6. an add_ word run again replaces its column
@pytest.mark.parametrize("example, word, kwargs, said", [
    ("sensor", "add_filtered_column", dict(name="slow", from_column="signal", keep_below=10, sorted_by="time"),
     'Replaced the column "slow"'),
    ("sensor", "add_envelope_column", dict(name="e", from_column="signal", sorted_by="time"), 'Replaced the column "e"'),
    ("sensor", "add_smoothed_column", dict(name="sm", from_column="signal", window=11, sorted_by="time"),
     'replaced the column "sm"'),
    ("marks", "add_predicted_column", dict(column="marks", using=["hours"]), 'replaced the column "predicted marks"'),
    ("fruit", "spread_into_yes_no_columns", dict(column="fruit"), 'replaced the columns "fruit: apple"'),
    ("visitors", "add_trend_and_season", dict(column="visitors", sorted_by="month", repeats_every="year",
                                              for_each_group_in="museum"), 'replaced the columns "visitors_trend"'),
])
def test_an_add_word_run_again_replaces_its_column_as_pandas_assignment(example, word, kwargs, said, capsys):
    table = sdata.get_example(example)
    getattr(table, word)(**kwargs)
    columns = table.get_column_names()
    capsys.readouterr()
    getattr(table, word)(**kwargs)
    assert said in capsys.readouterr().out
    assert table.get_column_names() == columns  # the same columns: replaced, none added


# ---------------------------------------------------------------- 7. less noise
def test_the_values_repeat_note_is_said_once_per_line(capsys):
    table = marks()
    table.find_correlation_between("hours", "marks") and table.compare_averages_of("marks", for_each_group_in="class")
    assert capsys.readouterr().out.count('Note: "name" repeats') == 1
    table.find_correlation_between("hours", "marks")
    assert capsys.readouterr().out.count('Note: "name" repeats') == 1  # a new line says it again


def test_a_csv_file_read_with_commas_is_not_called_a_guess(tmp_path, capsys):
    quiet(marks().save, tmp_path / "m.csv")
    sdata.table(tmp_path / "m.csv")
    out = capsys.readouterr().out
    assert "guessed" not in out and 'Read "m.csv": 54 rows and 6 columns.' in out
    (tmp_path / "semi.txt").write_text("a;b\n1;2\n3;4\n", encoding="utf-8")
    sdata.table(tmp_path / "semi.txt")
    assert "(guessed)" in capsys.readouterr().out  # a guess that could be wrong is still said


def test_seaborn_swarm_warning_is_said_in_plain_words(tmp_path, capsys):
    rows = {"g": ["a"] * 90, "y": [float(i % 7) for i in range(90)]}
    chart = sdata.chart(rows).draw_all_dots(x="g", y="y").set_size(width=1.2, height=1.2)
    with warnings.catch_warnings():
        warnings.simplefilter("error")  # nothing raw from seaborn reaches you
        quiet(chart.save, tmp_path / "dots.png")
        chart.save(tmp_path / "dots2.png")
    assert "could not be placed side by side" in capsys.readouterr().out


# ---------------------------------------------------------------- D8: the show_ words give back what they show
@pytest.mark.parametrize("word, call, size", [
    ("show_first_rows", lambda t: t.show_first_rows(5), 5),
    ("show_last_rows", lambda t: t.show_last_rows(3), 3),
    ("describe_columns", lambda t: t.describe_columns(), 6),
    ("show_duplicate_rows", lambda t: t.show_duplicate_rows(columns=["name"]), 54),
    ("show_rows_with_outliers", lambda t: t.show_rows_with_outliers("marks", for_each_group_in="subject"), 0),
])
def test_show_words_give_back_what_they_show_as_a_new_table(word, call, size, capsys):
    table = marks()
    shown = call(table)
    assert type(shown) is type(table) and shown is not table and len(shown) == size
    assert len(table) == 54  # the table itself does not change
    capsys.readouterr()


def test_a_chain_goes_on_after_show_first_rows(capsys):
    table = marks()
    result = table.show_first_rows(5).sort_by("marks", biggest_first=True)  # as df.head(5).sort_values(...)
    assert result.get_column("marks").as_numpy().tolist() == [98, 77, 73, 66, 61]
    assert len(table) == 54
    empty = sdata.get_example("shop").show_rows_with_empty_cells_in()
    assert len(empty) == 15
    capsys.readouterr()


def test_show_words_on_numbers_and_grids_give_back_what_they_show(capsys):
    numbers = sdata.number_list(4, 8, 15, 16, 23)
    assert numbers.show_first_numbers(2).as_numpy().tolist() == [4, 8]
    assert numbers.show_last_numbers(2).find_average() == 19.5
    grid = sdata.number_grid([[1, 2], [3, 4], [5, 6]])
    assert grid.show_first_rows(2).as_numpy().tolist() == [[1, 2], [3, 4]]
    assert grid.show_last_rows(1).as_numpy().tolist() == [[5, 6]]
    assert numbers.as_numpy().tolist() == [4, 8, 15, 16, 23]
    capsys.readouterr()


def test_the_python_prompt_does_not_show_the_rows_a_second_time():
    import code

    shell = code.InteractiveInterpreter({"sdata": sdata})
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        shell.runsource('t = sdata.get_example("marks")')
        shell.runsource("t.show_first_rows(2)", symbol="single")
        shell.runsource("first = t.show_first_rows(2)", symbol="single")
        shell.runsource("first", symbol="single")  # asked for later: shown in full
    said = out.getvalue()
    assert said.count("(shown above)") == 1
    assert said.count("simplydata table: 2 rows") == 1
    assert said.count("Asha") == 6  # twice shown by the words, once by the later line (2 rows each)


def test_a_notebook_does_not_show_the_rows_a_second_time_in_the_same_cell(monkeypatch, capsys):
    import sys
    import types

    shown, shell = [], types.SimpleNamespace(execution_count=7)
    fake = types.ModuleType("IPython")
    fake.get_ipython = lambda: shell
    display = types.ModuleType("IPython.display")
    display.display = lambda data, raw=False: shown.append(data)
    monkeypatch.setitem(sys.modules, "IPython", fake)
    monkeypatch.setitem(sys.modules, "IPython.display", display)
    result = marks().show_first_rows(2)
    words_own = len(shown)  # the word shows the rows itself
    result._ipython_display_()  # the cell's own display, in the same cell: nothing more
    assert len(shown) == words_own
    shell.execution_count = 8  # the same table in a later cell: shown as any table
    result._ipython_display_()
    assert len(shown) == words_own + 1 and "<table" in shown[-1]["text/html"]
    capsys.readouterr()


def test_rows_given_back_by_show_last_rows_are_numbered_afresh(capsys):
    last = marks().show_last_rows(3)
    assert last.as_pandas().index.tolist() == [0, 1, 2]  # as every table: no gaps or offsets underneath (D4)
    capsys.readouterr()


def test_a_word_on_a_table_left_without_rows_stops_with_words(capsys):
    none = marks().show_rows_with_outliers("marks", for_each_group_in="subject")  # no outliers: 0 rows
    with pytest.raises(SimplydataError, match="The table has no rows, so .compare_shape_to.. has nothing"):
        none.compare_shape_to("marks", "normal", for_each_group_in="class")
    capsys.readouterr()


# ---------------------------------------------------------------- the sweep's own chains, run again
# (id in chain_sweep_results.csv, kind, practice table, setup lines, steps, what must hold now)
SWEEP_CHAINS = [('L1t2552',
      'table',
      'sensor',
      ["def best_two(rows):\n    return rows.keep_biggest_rows(2, by='marks')"],
      ['find_autocorrelation_of("signal", sorted_by="time", rows_back=40)',
       'find_each_dip_that("signal", sorted_by="time", is_at_most=-1, apart=0.05)'],
      'no raw error'),
     ('L1t2553',
      'table',
      'sensor',
      ["def best_two(rows):\n    return rows.keep_biggest_rows(2, by='marks')"],
      ['find_autocorrelation_of("signal", sorted_by="time", rows_back=40)',
       'find_each_peak_that("signal", sorted_by="time", is_at_least=1, apart=0.05)'],
      'no raw error'),
     ('L1t3160',
      'table',
      'sensor',
      ["def best_two(rows):\n    return rows.keep_biggest_rows(2, by='marks')"],
      ['find_spectrum_of("signal", sorted_by="time")',
       'find_each_dip_that("signal", sorted_by="time", is_at_most=-1, apart=0.05)'],
      'no raw error'),
     ('L1t3161',
      'table',
      'sensor',
      ["def best_two(rows):\n    return rows.keep_biggest_rows(2, by='marks')"],
      ['find_spectrum_of("signal", sorted_by="time")',
       'find_each_peak_that("signal", sorted_by="time", is_at_least=1, apart=0.05)'],
      'no raw error'),
     ('L1t7388',
      'table',
      'marks',
      ["def best_two(rows):\n    return rows.keep_biggest_rows(2, by='marks')"],
      ['swap_rows_and_columns()', 'as_polars()'],
      'no raw error'),
     ('L1n378',
      'numbers',
      'marks',
      [],
      ['change_time_step(to=0.01, time_step=0.001)', 'take_fourier_transform(time_step=0.005)'],
      'no raw error'),
     ('L1n620', 'numbers', 'marks', [], ['check_if_prime()', 'find_percentile(90)'], 'no raw error'),
     ('L1n658', 'numbers', 'marks', [], ['check_if_prime()', 'round_to(2)'], 'no raw error'),
     ('L1n2853',
      'numbers',
      'marks',
      [],
      ['find_positions_where(is_above=30)', 'take_fourier_transform(time_step=0.005)'],
      'no raw error'),
     ('L1n4067',
      'numbers',
      'marks',
      [],
      ['keep_each_number_that(is_above=50)', 'convolve_with([1, 2, 1])'],
      'no raw error'),
     ('L1n4082', 'numbers', 'marks', [], ['keep_each_number_that(is_above=50)', 'find_envelope()'], 'no raw error'),
     ('L1n4137',
      'numbers',
      'marks',
      [],
      ['keep_each_number_that(is_above=50)', 'take_cosine_transform()'],
      'no raw error'),
     ('L1n4140',
      'numbers',
      'marks',
      [],
      ['keep_each_number_that(is_above=50)', 'take_fourier_transform(time_step=0.005)'],
      'no raw error'),
     ('L1n9530', 'numbers', 'marks', [], ['turn_into_yes_or_no(is_above=20)', 'find_percentile(90)'], 'no raw error'),
     ('L1n9568', 'numbers', 'marks', [], ['turn_into_yes_or_no(is_above=20)', 'round_to(2)'], 'no raw error'),
     ('L1g3643', 'grid', 'marks', [], ['find_null_space()', 'change_patch_shapes("grow", by=1)'], 'no raw error'),
     ('L1g3644', 'grid', 'marks', [], ['find_null_space()', 'change_size_to(rows=4, columns=6)'], 'no raw error'),
     ('L1g3663', 'grid', 'marks', [], ['find_null_space()', 'find_condition_number()'], 'no raw error'),
     ('L1g3669', 'grid', 'marks', [], ['find_null_space()', 'find_envelope()'], 'no raw error'),
     ('L1g3718',
      'grid',
      'marks',
      [],
      ['find_null_space()', 'split_touching_patches(starting_points=[[1, 1], [2, 3]])'],
      'no raw error'),
     ('L1g3725', 'grid', 'marks', [], ['find_null_space()', 'take_cosine_transform()'], 'no raw error'),
     ('L1g3728',
      'grid',
      'marks',
      [],
      ['find_null_space()', 'take_fourier_transform(over="rows and columns")'],
      'no raw error'),
     ('L1g11163', 'grid', 'marks', [], ['turn_into_yes_or_no(is_above=20)', 'find_percentile(90)'], 'no raw error'),
     ('L1g11199', 'grid', 'marks', [], ['turn_into_yes_or_no(is_above=20)', 'round_to(2)'], 'no raw error'),
     ('L1c3152',
      'chart',
      'island',
      [],
      ['draw_contour_3d(x="east", y="north", z="height", filled=False)', 'shade_between_x(6, 8)'],
      'no raw error'),
     ('L1c3582',
      'chart',
      'marks',
      [],
      ['draw_dots_3d(x="hours", y="height", z="marks", colour="class")', 'shade_between_y(40, 60)'],
      'no raw error'),
     ('L1c3619',
      'chart',
      'marks',
      [],
      ['draw_rectangle(x_between=[4, 6], y_between=[60, 80])',
       'draw_dots_3d(x="hours", y="height", z="marks", colour="class")'],
      'no raw error'),
     ('L1c3800',
      'chart',
      'marks',
      [],
      ['shade_between_y(40, 60)', 'draw_dots_3d(x="hours", y="height", z="marks", colour="class")'],
      'no raw error'),
     ('L1c3801',
      'chart',
      'island',
      [],
      ['shade_between_y(40, 60)', 'draw_surface(x="east", y="north", z="height")'],
      'no raw error'),
     ('L1c3858',
      'chart',
      'weather',
      [],
      ['draw_line_with_slope(1, through=(0, 0))',
       'draw_polar(angle="wind_direction", distance="wind_speed", colour="city")'],
      'no raw error'),
     ('L1c4536',
      'chart',
      'island',
      [],
      ['shade_between_x(6, 8)', 'draw_surface(x="east", y="north", z="height")'],
      'no raw error'),
     ('L1c4761',
      'chart',
      'island',
      [],
      ['draw_lines_3d(x="east", y="north", z="height")', 'shade_between_y(40, 60)'],
      'no raw error'),
     ('L1c4915',
      'chart',
      'weather',
      [],
      ['draw_bars_3d(x="month", y="city", z="rain")', 'shade_between_y(40, 60)'],
      'no raw error'),
     ('L1c3252',
      'chart',
      'shop',
      [],
      ['add_to_legend("Flood level", colour="red")', 'draw_map_of_empty_cells()'],
      'no raw error'),
     ('L1c4000',
      'chart',
      'marks',
      [],
      ['add_zoom_box(x_between=[2, 4], y_between=[40, 60])', 'draw_line_at_x(2010, labelled="2010")'],
      'no raw error'),
     ('L2n4270',
      'numbers',
      'marks',
      ['deep = numbers.as_numpy() > 10'],
      ['keep_numbers_where(deep)', 'turn_into_yes_or_no(is_above=20)', 'find_percentile(90)'],
      'no raw error'),
     ('L2n4902',
      'numbers',
      'marks',
      [],
      ['find_positions_where(is_above=30)',
       'turn_into_yes_or_no(is_above=20)',
       'take_fourier_transform(time_step=0.005)'],
      'no raw error'),
     ('L1t2562',
      'table',
      'marks',
      ["def best_two(rows):\n    return rows.keep_biggest_rows(2, by='marks')"],
      ['find_average_of("marks", for_each_group_in="class")',
       'add_group_column("grade", from_column="marks", cut_at=[40, 60, 80], names=["D", "C", "B", "A"])'],
      'works'),
     ('L1t2563',
      'table',
      'marks',
      ["def best_two(rows):\n    return rows.keep_biggest_rows(2, by='marks')"],
      ['find_average_of("marks", for_each_group_in="class")', 'add_rank_column("place", from_column="marks")'],
      'works'),
     ('L1t2653',
      'table',
      'weather',
      ["def best_two(rows):\n    return rows.keep_biggest_rows(2, by='marks')"],
      ['find_biggest_of("temperature", for_each_group_in="city")',
       'add_previous_value_column("last_month", from_column="temperature", for_each_group_in="city", '
       'sorted_by="month_number")'],
      'finds the column'),
     ('L1t2656',
      'table',
      'weather',
      ["def best_two(rows):\n    return rows.keep_biggest_rows(2, by='marks')"],
      ['find_biggest_of("temperature", for_each_group_in="city")',
       'find_biggest_of("temperature", for_each_group_in="city")'],
      'works'),
     ('L1t2862',
      'table',
      'marks',
      ["def best_two(rows):\n    return rows.keep_biggest_rows(2, by='marks')"],
      ['find_median_of("marks", for_each_group_in="class")',
       'add_group_column("grade", from_column="marks", cut_at=[40, 60, 80], names=["D", "C", "B", "A"])'],
      'works'),
     ('L1t2863',
      'table',
      'marks',
      ["def best_two(rows):\n    return rows.keep_biggest_rows(2, by='marks')"],
      ['find_median_of("marks", for_each_group_in="class")', 'add_rank_column("place", from_column="marks")'],
      'works'),
     ('L1t3053',
      'table',
      'marks',
      ["def best_two(rows):\n    return rows.keep_biggest_rows(2, by='marks')"],
      ['find_percentile_of("marks", 90, for_each_group_in="class")',
       'add_group_column("grade", from_column="marks", cut_at=[40, 60, 80], names=["D", "C", "B", "A"])'],
      'works'),
     ('L1t3054',
      'table',
      'marks',
      ["def best_two(rows):\n    return rows.keep_biggest_rows(2, by='marks')"],
      ['find_percentile_of("marks", 90, for_each_group_in="class")', 'add_rank_column("place", from_column="marks")'],
      'works'),
     ('L1t3147',
      'table',
      'weather',
      ["def best_two(rows):\n    return rows.keep_biggest_rows(2, by='marks')"],
      ['find_smallest_of("temperature", for_each_group_in="city")',
       'add_previous_value_column("last_month", from_column="temperature", for_each_group_in="city", '
       'sorted_by="month_number")'],
      'finds the column'),
     ('L1t3150',
      'table',
      'weather',
      ["def best_two(rows):\n    return rows.keep_biggest_rows(2, by='marks')"],
      ['find_smallest_of("temperature", for_each_group_in="city")',
       'find_biggest_of("temperature", for_each_group_in="city")'],
      'works'),
     ('L1t3165',
      'table',
      'marks',
      ["def best_two(rows):\n    return rows.keep_biggest_rows(2, by='marks')"],
      ['find_standard_deviation_of("marks", for_each_group_in="class")',
       'add_group_column("grade", from_column="marks", cut_at=[40, 60, 80], names=["D", "C", "B", "A"])'],
      'works'),
     ('L1t3166',
      'table',
      'marks',
      ["def best_two(rows):\n    return rows.keep_biggest_rows(2, by='marks')"],
      ['find_standard_deviation_of("marks", for_each_group_in="class")', 'add_rank_column("place", from_column="marks")'],
      'works'),
     ('L1t3345',
      'table',
      'fruit',
      ["def best_two(rows):\n    return rows.keep_biggest_rows(2, by='marks')"],
      ['find_total_of("count", for_each_group_in="shop")', 'find_total_of("count", for_each_group_in="shop")'],
      'works'),
     ('L2i4',
      'table',
      'marks',
      [],
      ['find_total_of("marks", for_each_group_in="class")', 'sort_by("marks")', 'keep_first_rows(1)'],
      'works'),
     ('L1t191',
      'table',
      'sensor',
      ["def best_two(rows):\n    return rows.keep_biggest_rows(2, by='marks')"],
      ['add_envelope_column("signal_envelope", from_column="signal", sorted_by="time")',
       'add_envelope_column("signal_envelope", from_column="signal", sorted_by="time")'],
      'works'),
     ('L1t199',
      'table',
      'sensor',
      ["def best_two(rows):\n    return rows.keep_biggest_rows(2, by='marks')"],
      ['add_filtered_column("slow", from_column="signal", keep_below=10, sorted_by="time")',
       'add_filtered_column("slow", from_column="signal", keep_below=10, sorted_by="time")'],
      'works'),
     ('L1t312',
      'table',
      'school',
      ["def best_two(rows):\n    return rows.keep_biggest_rows(2, by='marks')"],
      ['add_predicted_column("marks", using=["hours", "breakfast"])',
       'add_predicted_column("marks", using=["hours", "breakfast"])'],
      'works'),
     ('L1t542',
      'table',
      'sensor',
      ["def best_two(rows):\n    return rows.keep_biggest_rows(2, by='marks')"],
      ['add_smoothed_column("signal_smoothed", from_column="signal", test_method="savitzky-golay", window=11, '
       'sorted_by="time")',
       'add_smoothed_column("signal_smoothed", from_column="signal", test_method="savitzky-golay", window=11, '
       'sorted_by="time")'],
      'works'),
     ('L1t547',
      'table',
      'admissions',
      ["def best_two(rows):\n    return rows.keep_biggest_rows(2, by='marks')"],
      ['add_time_and_event_columns(from_date="admitted", to_date="discharged", event_date="first_esbl")',
       'add_time_and_event_columns(from_date="admitted", to_date="discharged", event_date="first_esbl")'],
      'works'),
     ('L1t548',
      'table',
      'visitors',
      ["def best_two(rows):\n    return rows.keep_biggest_rows(2, by='marks')"],
      ['add_trend_and_season("visitors", sorted_by="month", repeats_every="year", for_each_group_in="museum")',
       'add_trend_and_season("visitors", sorted_by="month", repeats_every="year", for_each_group_in="museum")'],
      'works'),
     ('L1t7203',
      'table',
      'fruit',
      ["def best_two(rows):\n    return rows.keep_biggest_rows(2, by='marks')"],
      ['spread_into_yes_no_columns("fruit")', 'spread_into_yes_no_columns("fruit")'],
      'works'),
     ('L1n23', 'numbers', 'marks', [], ['add(5)', 'find_envelope()'], 'start unchanged'),
     ('L1n122', 'numbers', 'marks', [], ['as_numpy()', 'find_envelope()'], 'start unchanged'),
     ('L1n221', 'numbers', 'marks', [], ['change_angles_to("degrees")', 'find_envelope()'], 'start unchanged'),
     ('L1g29', 'grid', 'marks', [], ['add(5)', 'find_edges(test_method="sobel")'], 'start unchanged'),
     ('L1g31', 'grid', 'marks', [], ['add(5)', 'find_envelope()'], 'start unchanged'),
     ('L1g57', 'grid', 'marks', [], ['add(5)', 'make_columns_orthogonal()'], 'start unchanged'),
     ('L1g136',
      'grid',
      'marks',
      [],
      ['add_border(width=2, with_value=0)', 'find_edges(test_method="sobel")'],
      'start unchanged'),
     ('L1g138', 'grid', 'marks', [], ['add_border(width=2, with_value=0)', 'find_envelope()'], 'start unchanged'),
     ('L1g243', 'grid', 'marks', [], ['as_numpy()', 'find_edges(test_method="sobel")'], 'start unchanged'),
     ('L1g245', 'grid', 'marks', [], ['as_numpy()', 'find_envelope()'], 'start unchanged'),
     ('L1g271', 'grid', 'marks', [], ['as_numpy()', 'make_columns_orthogonal()'], 'start unchanged'),
     ('L1g378', 'grid', 'marks', [], ['break_down(test_method="qr")', 'make_columns_orthogonal()'], 'start unchanged'),
     ('L1c775',
      'chart',
      'marks',
      [],
      ['draw_side_histograms()', 'draw_all_dots(x="class", y="marks")'],
      'stops at the word'),
     ('L1c776',
      'chart',
      'growth',
      [],
      ['draw_side_histograms()', 'draw_area(x="year", y="population", colour="country")'],
      'stops at the word'),
     ('L1c778', 'chart', 'marks', [], ['draw_side_histograms()', 'draw_bars(x="name", y="marks")'], 'stops at the word'),
     ('L1c779',
      'chart',
      'marks',
      [],
      ['draw_side_histograms()', 'draw_boxes(x="class", y="marks")'],
      'stops at the word'),
     ('L1c780',
      'chart',
      'fruit',
      [],
      ['draw_side_histograms()', 'draw_count_bars(x="fruit", colour="shop")'],
      'stops at the word'),
     ('L1c781',
      'chart',
      'marks',
      [],
      ['draw_side_histograms()', 'draw_cumulative_share(x="marks", colour="class")'],
      'stops at the word'),
     ('L1c782',
      'chart',
      'marks',
      [],
      ['draw_side_histograms()', 'draw_density(x="marks", colour="class")'],
      'stops at the word'),
     ('L1c784',
      'chart',
      'weather',
      [],
      ['draw_side_histograms()', 'draw_heatmap(x="month", y="city", value="rain", with_numbers=True)'],
      'stops at the word')]

NUMBERS_START = "sdata.number_list(4, 8, 15, 16, 23, 42, 8, 3, 9, 12)"
GRID_START = "sdata.number_grid([[4, 1, 2], [1, 3, 0], [2, 0, 5]])"


def _start(kind, name, setup):
    """The start of a sweep chain, made as the sweep's harness made it."""
    space = {"sdata": sdata, "np": np}
    with contextlib.redirect_stdout(io.StringIO()):
        if kind in ("table", "chart"):
            space["table"] = sdata.get_example(name)
        if kind == "chart":
            space["chart"] = sdata.chart(space["table"])
        if kind in ("numbers", "grid"):
            space["numbers"] = eval(NUMBERS_START, space)
            space["grid"] = eval(GRID_START, space)
            if kind == "grid":
                space["numbers"] = space["grid"]
        for line in setup:
            exec(line, space)
    return space


def _fingerprint(thing):
    if hasattr(thing, "as_numpy"):
        return np.asarray(thing.as_numpy()).tolist()
    return quiet(thing.as_pandas).to_dict("list")


@pytest.mark.parametrize("case", SWEEP_CHAINS, ids=[c[0] for c in SWEEP_CHAINS])
def test_previously_failing_sweep_chains(case, tmp_path, monkeypatch):
    import webbrowser

    monkeypatch.setattr(webbrowser, "open", lambda *a, **k: None)  # never a browser window
    monkeypatch.chdir(tmp_path)
    ident, kind, name, setup, steps, expect = case
    space = _start(kind, name, setup)
    start = space[kind]
    steps = list(steps) + (["save('chain_render.png')"] if kind == "chart" else [])
    current, stopped_at, said, looked = start, None, "", []
    with contextlib.redirect_stdout(io.StringIO()), warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for i, step in enumerate(steps):
            space["_current"] = current
            looking = step.startswith(("find_envelope", "find_edges", "make_columns_orthogonal"))
            before = _fingerprint(current) if looking else None
            try:
                result = eval("_current." + step, space)
            except SimplydataError as stop:
                stopped_at, said = i, str(stop)
                break
            if looking:  # a find_ (or make_) word leaves what it was called on as it was
                looked.append(_fingerprint(current) == before)
            # a word that gives back nothing of its own kind ends the chain, as in the sweep
            current = result if type(result) is type(start) else start
    if expect == "no raw error":
        return  # a raw Python error would have failed the test above
    if expect == "works":
        assert stopped_at is None, f"{ident} stopped at {steps[stopped_at]}"
    elif expect == "finds the column":  # D7: a later word may stop for its own reason (pandas too), never this one
        measured = re.match(r'\w+\("([^"]+)"', steps[0]).group(1)
        assert f'Column "{measured}" not found' not in said, f"{ident}: {said}"
    elif expect == "start unchanged":
        assert stopped_at is None and looked and all(looked)
    elif expect == "stops at the word":
        assert stopped_at is not None and not steps[stopped_at].startswith("save("), f"{ident} stopped at save()"
