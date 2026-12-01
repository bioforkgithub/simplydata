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
def test_fit_curve_before_difference_dots_stops_at_the_drawing_word(engine):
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
