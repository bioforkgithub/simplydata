"""The manual says what the program does (last check before the launch, manual pages 886 to 1238)."""

import inspect

import numpy as np
import pandas as pd
import polars as pl
import pytest

import simplydata as sdata
from simplydata import _underneath, learn


def _doc(key):
    return " ".join((inspect.getdoc(learn._function(key)) or "").split())


def _box(word, option=None):
    """The box of a word: every text it prints and its code, on one line."""
    found = [e for e in _underneath.UNDERNEATH.values() if e.word == word and (e.option or None) == option]
    assert len(found) == 1, (word, option, len(found))
    entry = found[0]
    return " ".join(" ".join([entry.also or "", *entry.choices, *entry.code.values()]).split())


def test_the_join_box_keeps_the_order_as_the_word_does():
    table = sdata.table(pl.DataFrame({"name": ["b", "a", "c", "a"], "n": [1, 2, 3, 4]}))
    table.join_with({"name": ["a", "b"], "age": [12, 13]}, using="name")
    assert table.as_list() == [{"name": "b", "n": 1, "age": 13}, {"name": "a", "n": 2, "age": 12},
                               {"name": "a", "n": 4, "age": 12}]
    box = _box("table.join_with")
    assert "no maintain_order" not in box and 'maintain_order="left_right"' in box


def test_the_box_of_removed_multiples_says_that_the_average_stays():
    time = np.arange(400) * 0.005
    numbers = sdata.number_list((7 + np.sin(2 * np.pi * 20 * time)).tolist())
    numbers.remove_each_frequency_that(is_equal_to=20, time_step=0.005, and_multiples=True)
    assert np.mean(numbers.as_numpy()) == pytest.approx(7, abs=0.05)
    box = _box("nums.remove_each_frequency_that")
    assert "iircomb with" not in box and "the average stays" in box


def test_the_box_of_added_rows_says_that_a_column_of_one_table_is_kept():
    table = sdata.table({"a": [1]})
    table.add_rows_from({"a": [2], "b": [3]})
    assert table.get_column_names() == ["a", "b"]
    box = _box("table.add_rows_from")
    assert "stops with a message that names the columns found in only one" not in box and "empty cells" in box


def test_the_censored_example_of_fit_distribution_to_runs_as_written(monkeypatch):
    lines = (inspect.getdoc(learn._function("table.fit_distribution_to")) or "").splitlines()
    at = next(i for i, line in enumerate(lines) if "censored_by=" in line and line.strip().startswith("fit = "))
    start = at
    while "get_example(" not in lines[start]:
        start -= 1
        assert at - start < 4, "the example does not say which practice table it uses"
    names = {"sdata": sdata}
    exec("\n".join(line.strip() for line in lines[start:at + 1]), names)
    trial = sdata.get_example("trial").as_pandas()
    assert int((trial["died"] == "no").sum()) == int((names["table"].as_pandas()["still_alive"] == "yes").sum())
    assert names["fit"].find_percentile(50) > 0


def test_the_number_list_box_names_an_arange_that_does_overshoot():
    box = _box("sdata.number_list")
    assert "np.arange(1, 1.4, 0.1)" not in box and "np.arange(1, 1.3, 0.1) has 1.3 in it" in box
    assert len(np.arange(1, 1.3, 0.1)) == 4 and np.isclose(np.arange(1, 1.3, 0.1)[-1], 1.3)


def test_clusters_are_never_called_real(monkeypatch, capsys):
    doc = _doc("table.add_clusters")
    assert "the width says whether they are real" not in doc and "does not prove" in doc
    assert "never say that there is only one group" in doc
    from simplydata import _r

    monkeypatch.setattr(_r, "r_ready", lambda *a, **k: False)
    points = np.random.default_rng(1).uniform(size=(40, 2))
    sdata.table(pd.DataFrame(points, columns=["x", "y"])).add_clusters(how_many=3, test_method="hierarchical")
    said = capsys.readouterr().out
    assert "are real" not in said and "how clearly the clusters are apart" in said


def test_the_granger_test_names_its_condition(capsys):
    steps = np.random.default_rng(1).normal(size=(80, 2))
    table = sdata.table(pd.DataFrame({"t": range(80), "a": steps[:, 0], "b": steps[:, 1]}))
    table.forecast(["a", "b"], sorted_by="t", rows_back=2, show="what helps predict")
    said = capsys.readouterr().out
    assert "steady" in said and "check_steady_over_time" in said
    doc = _doc("table.forecast")
    assert "check_steady_over_time" in doc


# ---------------------------------------------------------------- points of the closing audit (2026-12-31)
def test_the_likely_values_below_a_limit_are_not_said_to_be_for_tests(capsys):
    table = sdata.table({"dose": [1.0, 2.0, 3.0, 5.0, 8.0, 1.5], "low": [True, False, False, False, False, True]})
    table.find_likely_values_below_limit_of("dose", flagged_in="low")
    out = capsys.readouterr().out
    assert "for the average and the spread, not for tests" in out and "spreads and tests" not in out
    assert "not in a test" in " ".join(inspect.getdoc(sdata.Table.find_likely_values_below_limit_of).split())


def test_a_p_value_counts_differences_this_big_or_bigger():
    import re
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    texts = [*(root / "src" / "simplydata").rglob("*.py"), *(root / "docs").glob("*.py"), root / "README.md",
             *(root / "docs" / "book").glob("*.py"), *(root / "docs" / "stats_book").glob("*.py"),
             root / "docs" / "manual" / "ideas.tex"]
    bare = re.compile(r"this (big|strong|steep|large|far apart|small|close|clear|high|far from that|far inside the margin|"
                      r"far above chance|small together) would|, \"((?!at least)[^\"])*this (big|strong|steep|clear|high)\"[,)]")
    wrong = []
    for path in texts:
        text = re.sub(r"\"\s*\n\s*f?\"", "", path.read_text(encoding="utf-8"))
        wrong += [f"{path.name}: {' '.join(found.group(0).split())[-60:]}" for found in bare.finditer(" ".join(text.split()))]
    assert not wrong, wrong


def test_texts_that_contradicted_another_corrected_text():
    from pathlib import Path

    assert "as on flat charts" not in _doc("use_log_scale_z") + _box("use_log_scale_z")
    note = " ".join(next(e.note for e in _underneath.UNDERNEATH.values() if e.word == "table.turn_into_numbers"
                         and e.option == "show_problems=").split())
    assert "isnumeric" not in note and "also counts 1,200 and 12,5" in note
    readme = (Path(__file__).resolve().parents[1] / "README.md").read_text(encoding="utf-8")
    assert "every default can be changed" not in readme.replace("nearly every default can be changed", "")


def test_a_list_may_lose_digits_that_one_value_keeps():
    formula = sdata.formula("(1 - cos(x))/x**2")
    assert formula.find_value_at(x=1e-9) == pytest.approx(0.5)
    assert list(formula.find_value_at(x=[1e-9]).as_numpy()) == [0.0]
    assert "give such a place as one value" in " ".join(inspect.getdoc(type(formula).find_value_at).split())


def test_small_printed_sentences_of_the_closing_audit(capsys):
    marks = sdata.table({"marks": [98.0, 40.0, 60.0]})
    marks.check_if_same_as({"marks": [90.0, 40.0, 60.0]})
    marks.check_if_any_value_in("marks", is_above=90)
    marks.check_if_all_values_in("marks", is_above=50)
    out = capsys.readouterr().out
    assert "98 here, 90 in the other table" in out
    assert '1 of the 3 values in "marks" meets' in out and '1 of the 3 values in "marks" does not meet' in out
    grid = sdata.number_grid([[1.0, 2.0], [3.0, 5.0]])
    grid.find_size()

    def rise(line):
        return float(line[-1] - line[0])

    grid.find_summary(rise, in_each="row")
    grid.find_summary(rise, in_each="column")
    block = sdata.number_block(np.arange(24.0).reshape(2, 3, 4), directions_named=["day", "place", "hour"])
    block.find_summary(rise, over="hour")
    out = capsys.readouterr().out
    assert "The size of the grid, the Frobenius size: " in out
    assert "rise of each row: 2 numbers." in out and "rise of each column: 2 numbers." in out
    assert "rise of each line along hour: 6 numbers." in out  # a block with named directions keeps its words
    numbers = sdata.number_list([1.0, 2.0, 3.0, 6.0])
    first = float(numbers.take_cosine_transform().as_numpy()[0])
    assert first == pytest.approx(3.0 * 4**0.5)  # the average level is 3
    assert "the average level times the square root of how many numbers there are" in capsys.readouterr().out


def test_an_axis_is_said_with_the_same_digits_by_both_words(capsys):
    chart = sdata.chart(sdata.get_example("marks")).draw_dots(x="hours", y="marks")
    chart.set_range_y(27.65, 101.35)
    assert "from 27.65 to 101.35" in chart.say_what_it_shows()
    chart.get_scales_drawn()
    assert "y 27.65 to 101.35" in capsys.readouterr().out
