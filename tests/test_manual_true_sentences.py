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
