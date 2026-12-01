"""The faults of the cross-talk sweep (2026-12-01): chains across packages, each run on both engines.

Each test is the sweep's own minimal chain (or the smallest chain that shows the same fault), on the normal table
(pandas underneath) and the fast one (sdata.table(..., fast=True), Polars underneath) where a table is involved:

  C6  a chart word that does not fit the chart is told at the word, once a drawing word is on the chart
      (it was told only at save() or get_numbers_drawn());
  C5  draw_line_at_y(50) on a 0 to 1 axis made a chart 571 cm tall (pandas) or ran out of memory (Polars);
  C7  raw messages of the package underneath (R extRemes, matplotlib's boxplot) are said in plain words;
  C1  formula.find_roots(exactly=False) on a repeated root gave mpmath's NoConvergence;
  survey: words that only rename, reorder or write out columns, and the adjusting of p-values, work under a survey
      design (they were refused as if they described the rows);
  engines: keep_random_rows with a seed on the fast engine, and run_sql with GROUP BY but no ORDER BY, say in one
      line that their rows may differ (the owner's engine policy (c));
  the Polars block of clean_column_names' "underneath" entry turns "%" into "_percent_", as simplydata does.
"""

from __future__ import annotations

import matplotlib
import pandas as pd
import pytest

import simplydata as sdata
from simplydata._errors import SimplydataError

matplotlib.use("Agg")

ENGINES = ["normal", "fast"]


def _table(name, engine):
    table = sdata.get_example(name)
    return sdata.table(table, fast=True) if engine == "fast" else table


def _chart(name, engine):
    return sdata.chart(_table(name, engine))


# ====================================================================== C6: chart mistakes told at the word
@pytest.mark.parametrize("engine", ENGINES)
def test_fit_line_on_difference_dots_stops_at_the_word(engine, tmp_path):
    chart = _chart("clinic", engine).draw_difference_dots(first="device_a", second="device_b")
    with pytest.raises(SimplydataError, match=r"^\.fit_line\(\) works on dots, but the last chart type is "
                                              r"draw_difference_dots"):
        chart.fit_line(with_confidence_band=True, show_equation=True)
    chart.save(tmp_path / "x.png")  # the refused word left nothing behind


@pytest.mark.parametrize("engine", ENGINES)
def test_fit_curve_before_difference_dots_stops_at_the_drawing_word(engine, needs_r):  # the limits come from R
    chart = _chart("clinic", engine).fit_curve(of_degree=2)
    with pytest.raises(SimplydataError, match=r"^\.fit_curve\(\) works on dots, but the last chart type is "
                                              r"draw_difference_dots"):
        chart.draw_difference_dots(first="device_a", second="device_b")


@pytest.mark.parametrize("engine", ENGINES)
def test_fit_line_before_answer_bars_stops_at_the_drawing_word(engine):
    chart = _chart("course_feedback", engine).fit_line()
    with pytest.raises(SimplydataError, match=r"^\.fit_line\(\) works on dots, but the last chart type is "
                                              r"draw_answer_bars"):
        chart.draw_answer_bars(columns=["teaching", "materials", "pace"],
                               in_order=["strongly disagree", "disagree", "neutral", "agree", "strongly agree"])


@pytest.mark.parametrize("engine", ENGINES)
def test_colour_bar_word_on_difference_dots_stops_at_the_word(engine, tmp_path):
    chart = _chart("clinic", engine).draw_difference_dots(first="device_a", second="device_b")
    with pytest.raises(SimplydataError, match=r"^\.show_counts_on_colour_bar\(\) needs a chart with a colour bar"):
        chart.show_counts_on_colour_bar()
    chart.save(tmp_path / "x.png")


# each word, given after a flat chart of dots that it does not fit, and the start of the message it gives
FLAT_DOTS_MISTAKES = [
    ("put_colour_bar_at_bottom", (), {}, ".put_colour_bar_at_bottom() needs a chart with a colour bar"),
    ("put_colour_bar_at_top", (), {}, ".put_colour_bar_at_top() needs a chart with a colour bar"),
    ("put_colour_bar_at_left", (), {}, ".put_colour_bar_at_left() needs a chart with a colour bar"),
    ("put_colour_bar_inside", ("top right",), {}, ".put_colour_bar_inside() needs a chart with a colour bar"),
    ("label_colour_bar", ("Height (m)",), {}, ".label_colour_bar() needs a chart with a colour bar"),
    ("put_ticks_colour_bar", (0, 10, 20, 30), {}, ".put_ticks_colour_bar() needs a chart with a colour bar"),
    ("show_counts_on_colour_bar", (), {}, ".show_counts_on_colour_bar() needs a chart with a colour bar"),
    ("use_log_scale_z", (), {}, ".use_log_scale_z() works on 3D charts"),
    ("put_ticks_z", (-10, 0, 10, 20), {}, ".put_ticks_z() works on 3D charts"),
    ("set_range_z", (-10, 20), {}, ".set_range_z() works on 3D charts"),
    ("label_z", ("Height (m)",), {}, ".label_z() works on 3D charts"),
    ("look_from", (), {"height": 20, "around": 45}, ".look_from() works on 3D charts"),
    ("write_numbers_on_bars", (), {}, ".write_numbers_on_bars() writes the value on each bar, but this chart has no bars"),
    ("write_names_at_end_of_lines", (), {}, ".write_names_at_end_of_lines() names the lines of the groups"),
    ("use_colour_scale", ("magma",), {}, ".use_colour_scale() sets the colours for numbers"),
    ("label_legend", ("Class",), {}, ".label_legend() names the legend, but this chart has no legend"),
]


@pytest.mark.parametrize("word, args, kwargs, said", FLAT_DOTS_MISTAKES, ids=[m[0] for m in FLAT_DOTS_MISTAKES])
@pytest.mark.parametrize("engine", ENGINES)
def test_a_word_that_does_not_fit_a_dots_chart_stops_at_the_word(word, args, kwargs, said, engine, tmp_path, capsys):
    chart = _chart("marks", engine).draw_dots(x="hours", y="marks")
    capsys.readouterr()
    with pytest.raises(SimplydataError) as stop:
        getattr(chart, word)(*args, **kwargs)
    assert str(stop.value).startswith(said), str(stop.value)
    assert capsys.readouterr().out == ""  # the drawing at the word prints nothing of its own
    chart.save(tmp_path / "x.png")  # the refused word was taken back: the chart still saves


@pytest.mark.parametrize("engine", ENGINES)
def test_break_between_y_that_hides_values_stops_at_the_word(engine):
    chart = _chart("marks", engine).draw_dots(x="hours", y="marks")
    with pytest.raises(SimplydataError, match=r"^\.break_between_y\(60, 70\) would hide"):
        chart.break_between_y(60, 70)


@pytest.mark.parametrize("engine", ENGINES)
def test_order_x_on_numbers_stops_at_the_word(engine):
    chart = _chart("marks", engine).draw_dots(x="hours", y="marks")
    with pytest.raises(SimplydataError, match=r'^\.order_x\(\) puts groups \(words\) in order, but "hours" holds'):
        chart.order_x("C", "B", "A")


@pytest.mark.parametrize("engine", ENGINES)
def test_a_word_that_fits_is_not_refused_and_prints_nothing_more(engine, tmp_path, capsys):
    chart = _chart("marks", engine).draw_dots(x="hours", y="marks")
    capsys.readouterr()
    chart.fit_line()
    assert capsys.readouterr().out == ""  # the check at the word draws quietly
    chart.write_title_on_top("Marks").save(tmp_path / "x.png")
    heat = sdata.chart(_table("marks", engine)).draw_heatmap(x="class", y="subject", value="marks")
    heat.label_colour_bar("Marks").save(tmp_path / "y.png")


def test_a_word_before_any_drawing_word_is_still_checked_when_the_chart_is_drawn(tmp_path):
    chart = sdata.chart(sdata.get_example("marks")).fit_line()  # the dots may still come: no message yet
    with pytest.raises(SimplydataError, match=r"^\.fit_line\(\) works on dots, but your chart has none yet"):
        chart.save(tmp_path / "x.png")
    chart = sdata.chart(sdata.get_example("marks")).label_colour_bar("Marks").draw_dots(x="hours", y="marks")
    with pytest.raises(SimplydataError, match=r"^\.label_colour_bar\(\) needs a chart with a colour bar"):
        chart.save(tmp_path / "y.png")


# ====================================================================== C5: a line far outside the axis
@pytest.mark.parametrize("engine", ENGINES)
def test_line_at_50_on_a_survival_chart_stops_at_the_word(engine, tmp_path):
    chart = _chart("trial", engine).draw_survival_curves(time="days", event="died", colour="treatment",
                                                         with_confidence_band=True)
    with pytest.raises(SimplydataError) as stop:
        chart.draw_line_at_y(50, labelled="pass mark")
    said = str(stop.value)
    assert said.startswith(".draw_line_at_y(50) is far outside the y-axis, which runs from 0 to"), said
    assert "chart.draw_line_at_y(0.5)" in said and "stretch the saved chart" in said
    chart.save(tmp_path / "x.png")
    width, height = chart.get_size()
    assert height < 20, (width, height)  # the chart keeps its own size (it was 225 inches)
    chart.draw_line_at_y(0.5, labelled="half").save(tmp_path / "y.png")


@pytest.mark.parametrize("engine", ENGINES)
def test_line_at_x_far_outside_a_fixed_range_stops_at_the_word(engine):
    chart = _chart("marks", engine).draw_dots(x="hours", y="marks").set_range_x(0, 10)
    with pytest.raises(SimplydataError, match=r"^\.draw_line_at_x\(500\) is far outside the x-axis, which runs "
                                              r"from 0 to 10.*\nGive a value inside that range, or widen the axis "
                                              r"first: chart\.set_range_x\(0, 500\)"):
        chart.draw_line_at_x(500)


@pytest.mark.parametrize("engine", ENGINES)
def test_lines_beyond_the_data_are_drawn_as_before(engine, tmp_path):
    # the axis grows to show a line beyond the data; a line just past a fixed range is the user's choice
    chart = _chart("marks", engine).draw_dots(x="hours", y="marks").draw_line_at_y(500, labelled="far")
    chart.draw_line_at_x(-40).save(tmp_path / "x.png")
    fixed = _chart("marks", engine).draw_dots(x="hours", y="marks").set_range_y(0, 100)
    fixed.draw_line_at_y(150, labelled="just past").save(tmp_path / "y.png")
    # a range given after the line counts: the line is checked against the axis as drawn
    later = _chart("marks", engine).draw_dots(x="hours", y="marks").set_range_y(0, 10)
    later.set_range_y(0, 600).draw_line_at_y(500).save(tmp_path / "z.png")


def test_line_given_before_the_drawing_word_is_checked_when_drawn(tmp_path):
    chart = sdata.chart(sdata.get_example("marks")).draw_line_at_y(5000, labelled="far").set_range_y(0, 100)
    chart.draw_dots(x="hours", y="marks")
    with pytest.raises(SimplydataError, match=r"^\.draw_line_at_y\(5000\) is far outside the y-axis"):
        chart.save(tmp_path / "x.png")


# ====================================================================== C7: plain words for the package's errors
@pytest.mark.parametrize("engine", ENGINES)
def test_return_levels_from_too_few_years_say_why_in_plain_words(engine, needs_r):
    # 10 yearly maxima that differ only in the 9th decimal: the curve has (almost) no spread, so R extRemes cannot
    # estimate its covariance on any computer (the first 10 sea levels could on macOS, where its numerics differ)
    frame = sdata.get_example("sea_levels").as_pandas().head(10)
    frame["sea_level"] = [3.9 + i * 1e-9 for i in range(10)]
    table = sdata.table(frame, fast=engine == "fast")
    with pytest.raises(SimplydataError) as stop:
        table.find_return_levels_of("sea_level", once_in=[10, 100], sorted_by="year")
    said = str(stop.value)
    assert said.startswith("find_return_levels_of() cannot say how sure the return levels are: from 10 block "
                           "maxima, R extRemes could not estimate"), said
    assert "\nR extRemes said: Sorry, unable to calculate the parameter covariance matrix." in said
    assert "Error in get(paste" not in said and "R stopped with" not in said and "try a different method" not in said


@pytest.mark.parametrize("engine", ENGINES)
def test_boxes_of_an_empty_column_stop_at_the_word(engine):
    table = _table("trial", engine).find_best_power_of("days", test_method="yeo-johnson").keep_first_rows(10)
    chart = sdata.chart(table)
    with pytest.raises(SimplydataError, match=r'^\.draw_boxes\(\) needs numbers in y=, but every cell of '
                                              r'"95 % CI low" is empty'):
        chart.draw_boxes(x="column", y="95 % CI low")


@pytest.mark.parametrize("engine", ENGINES)
def test_boxes_with_one_empty_group_and_violins_of_nothing_still_draw(engine, tmp_path):
    frame = pd.DataFrame({"g": ["a", "b", "b"], "v": [float("nan"), 1.0, 2.0]})
    table = sdata.table(frame, fast=engine == "fast")
    sdata.chart(table).draw_boxes(x="g", y="v").save(tmp_path / "x.png")
    empty = sdata.table(pd.DataFrame({"g": ["a", "b"], "v": [float("nan")] * 2}), fast=engine == "fast")
    sdata.chart(empty).draw_violins(x="g", y="v").save(tmp_path / "y.png")


# ====================================================================== C1: decimal roots that do not settle
def test_decimal_roots_of_a_repeated_root_say_what_to_do():
    with pytest.raises(SimplydataError) as stop:
        sdata.formula("x**3").find_roots(exactly=False)
    said = str(stop.value)
    assert said.startswith("formula.find_roots(exactly=False) found no roots of x**3: SymPy nroots did not settle"), said
    assert 'formula.find_roots(show="intervals", between=[-10, 10])' in said
    assert said.endswith("\nSymPy said: convergence to root failed")


def test_exact_roots_of_the_repeated_root_still_work():
    roots = sdata.formula("x**3").find_roots()
    assert list(roots.get_column("times")) == [3]


# ====================================================================== survey design: words that describe nothing
SURVEY = dict(weights="weight", strata="school_type", population_sizes="schools_of_type")


@pytest.mark.parametrize("engine", ENGINES)
def test_renaming_columns_works_under_a_survey_design(engine, needs_r):
    table = _table("sampled_schools", engine).use_survey_design(**SURVEY)
    table.clean_column_names()
    table.rename_columns(add_in_front="my_")
    assert "my_weight" in table.get_column_names()
    table.move_columns("my_weight", to="start")
    assert table.get_column_names()[0] == "my_weight"


@pytest.mark.parametrize("engine", ENGINES)
def test_adjusting_p_values_works_under_a_survey_design(engine, needs_r):
    frame = pd.DataFrame({"test": ["a", "b", "c"], "p-value": [0.01, 0.02, 0.04], "weight": [1.0, 2.0, 3.0]})
    table = sdata.table(frame, fast=engine == "fast").use_survey_design(weights="weight")
    table.add_adjusted_p_value_column("p_adjusted", test_method="bonferroni")
    assert list(table.get_column("p_adjusted")) == pytest.approx([0.03, 0.06, 0.12])


@pytest.mark.parametrize("engine", ENGINES)
def test_words_that_estimate_still_refuse_under_a_survey_design(engine, needs_r):
    table = _table("sampled_schools", engine).use_survey_design(**SURVEY)
    with pytest.raises(SimplydataError, match="would describe only these rows, not the population"):
        table.find_standard_deviation_of("score")


def test_the_words_let_through_are_table_words():
    from simplydata.table.survey_words import _DATA_EXTRA

    table = sdata.get_example("marks")
    assert all(callable(getattr(table, word, None)) for word in _DATA_EXTRA)


# ====================================================================== the engines: one note where they differ
def test_random_rows_with_a_seed_on_the_fast_engine_say_the_engines_differ(capsys):
    sdata.table(sdata.get_example("marks"), fast=True).keep_random_rows(5, with_seed=1)
    lines = [line for line in capsys.readouterr().out.splitlines() if line.startswith("Note:")]
    assert lines == ["Note: the fast engine (Polars) picks random rows with its own generator, so this seed keeps "
                     "other rows than on the normal engine (pandas); fast=False gives pandas' rows."]


def test_random_rows_on_the_normal_engine_or_without_a_seed_need_no_note(capsys):
    sdata.get_example("marks").keep_random_rows(5, with_seed=1)
    sdata.table(sdata.get_example("marks"), fast=True).keep_random_rows(5)
    assert "Note:" not in capsys.readouterr().out


@pytest.mark.parametrize("engine", ENGINES)
def test_sql_with_group_by_but_no_order_by_says_the_order_is_not_fixed(engine, capsys):
    pytest.importorskip("duckdb")
    table = _table("river", engine)
    result = table.run_sql("SELECT station, avg(nitrate) AS nitrate FROM data GROUP BY station")
    out = capsys.readouterr().out
    assert ("Note: the query has GROUP BY but no ORDER BY, so the order of its rows is not fixed (it can change "
            "between runs and engines); add ORDER BY, such as ORDER BY station, to fix it.") in out
    assert sorted(result.get_column("station")) == ["Station A", "Station B"]  # rows left as DuckDB gave
    capsys.readouterr()
    table.run_sql("SELECT station, avg(nitrate) AS nitrate FROM data GROUP BY station ORDER BY station")
    table.run_sql("SELECT station FROM data WHERE station = 'GROUP BY'")
    assert "GROUP BY" not in capsys.readouterr().out


# ====================================================================== the underneath entry of clean_column_names
def test_the_polars_block_of_clean_column_names_turns_percent_into_words():
    pl = pytest.importorskip("polars")
    from simplydata._underneath import UNDERNEATH
    from simplydata._underneath.check import run_python

    # the entry's own Polars code, on a table whose names have "%" (its practice table, fjord_stations, has none)
    code = UNDERNEATH["table.clean_column_names"].code["Polars"]
    assert code.count('pl.read_csv("fjord_stations.csv")') == 1
    names = ["odds ratio 95 % CI low", "Café depth"]
    code = code.replace('pl.read_csv("fjord_stations.csv")', "given")
    value, _, _ = run_python(code, {"given": pl.DataFrame({n: [1.0] for n in names})})
    ours = sdata.table(pd.DataFrame({n: [1.0] for n in names})).clean_column_names().get_column_names()
    assert list(value.columns) == ours == ["odds_ratio_95_percent_ci_low", "cafe_depth"]
