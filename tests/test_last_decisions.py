"""The owner's last decisions of 2026-11-30 (design_evidence_private/behaviour_choice_method.md, end of file):
D7 extended (a group summary of several columns keeps each column's name), group median fill, and copyable examples
in the help pages. Each test fails on 25cdc29 (names-25 with fix-names2 merged), before these changes."""

import inspect
import re

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pytest

import simplydata as sdata
from simplydata import learn


@pytest.fixture(autouse=True)
def _close():
    yield
    plt.close("all")


def _school(polars=False):
    df = pd.DataFrame({"class": list("AABBBCC"), "hours": [1.0, 2.5, 3.0, np.nan, 5.0, 6.0, 8.0],
                       "marks": [50.0, 55.0, np.nan, 62.0, 70.0, 72.0, 79.0]})
    table = sdata.table(df)
    return (sdata.table(table.as_polars()) if polars else table), df


# ---------------------------------------------------------------- 1. D7 extended
@pytest.mark.parametrize("polars", [False, True])
@pytest.mark.parametrize("word, pandas_way", [("find_average_of", "mean"), ("find_median_of", "median"),
                                              ("find_total_of", "sum"), ("find_smallest_of", "min"),
                                              ("find_biggest_of", "max"), ("find_standard_deviation_of", "std")])
def test_a_group_summary_of_several_columns_keeps_each_columns_name_as_pandas(polars, word, pandas_way, capsys):
    table, df = _school(polars)
    got = getattr(table, word)(["hours", "marks"], for_each_group_in="class").as_pandas()
    assert list(got.columns) == ["class", "hours", "marks"]
    want = getattr(df.groupby("class")[["hours", "marks"]], pandas_way)().reset_index()
    for column in ("hours", "marks"):
        assert got[column].tolist() == pytest.approx(want[column].tolist())
    out = capsys.readouterr().out
    assert re.search(r'The columns "hours" and "marks" now hold the \w', out), out


def test_several_columns_keep_their_names_so_the_next_word_finds_them(capsys):
    table, df = _school()
    result = table.find_average_of(["hours", "marks"], for_each_group_in="class").sort_by("marks", biggest_first=True)
    want = df.groupby("class")[["hours", "marks"]].mean().sort_values("marks", ascending=False)
    assert list(result.get_column("class")) == want.index.tolist()
    assert "The columns \"hours\" and \"marks\" now hold the averages." in capsys.readouterr().out


def test_words_with_several_measures_keep_their_measure_names():
    table, _ = _school()
    summary = table.find_summary_of(["hours", "marks"], for_each_group_in="class", show=["average", "count"])
    interval = table.find_average_of("marks", for_each_group_in="class", interval=95)
    assert "marks 95 % CI low" in interval.get_column_names()  # owner, 2026-12-02, rank 26
    assert summary.get_column_names() != ["class", "hours", "marks"]


# ---------------------------------------------------------------- 2. group median fill
@pytest.mark.parametrize("polars", [False, True])
def test_fill_with_the_median_of_each_group_is_pandas_groupby_transform_median(polars, capsys):
    table, df = _school(polars)
    table.fill_empty_cells_in("marks", with_the="median", for_each_group_in="class")
    want = df["marks"].fillna(df.groupby("class", dropna=False)["marks"].transform("median"))
    assert list(table.get_column("marks")) == pytest.approx(want.tolist())
    assert "with the median of each group of \"class\"" in capsys.readouterr().out


def test_group_median_fill_still_refuses_sorted_by():
    table, _ = _school()
    with pytest.raises(sdata.SimplydataError, match='with_the="average" or "median"'):
        table.fill_empty_cells_in("marks", with_the="median", for_each_group_in="class", sorted_by="hours")


# ---------------------------------------------------------------- 3. copyable examples in the help pages
WORDS = [k for k in learn._all_keys() if k not in learn.OPTIONS]


def test_no_help_page_uses_the_with_short_form():
    old = [k for k in WORDS if "with sdata.get_example(" in (inspect.getdoc(learn._function(k)) or "")]
    assert old == []


def test_help_shows_the_two_runnable_lines(capsys):
    sdata.help("find_average_of")
    out = capsys.readouterr().out
    assert 'table = sdata.get_example("marks")\ntable.find_average_of("marks", for_each_group_in="class")' in out
    sdata.help("draw_bars")
    out = capsys.readouterr().out
    assert 'chart = sdata.chart(sdata.get_example("marks"))\nchart.draw_bars(x="subject", y="marks", colour="class")' in out


def test_the_word_lists_still_read_the_summary_and_example():
    assert learn._summary("draw_bars") == "Bars that compare names or groups."
    assert learn._short_example("draw_bars") == 'chart.draw_bars(x="subject", y="marks", colour="class")'
    assert learn._summary("table.compare_correlations") == "Is one correlation stronger than another?"


@pytest.mark.parametrize("key", ["table.find_average_of", "draw_bars", "table.fit_line", "table.add_rows_from"])
def test_a_help_page_example_runs_as_copied(key, capsys):
    lines = (inspect.getdoc(learn._function(key)) or "").splitlines()
    start = next(i for i, line in enumerate(lines) if "= sdata" in line and "get_example(" in line)
    word = learn._word(key)
    end = next(i for i in range(start, len(lines)) if learn._find_call(lines[i], word, learn._prefixes(key)))
    code = "\n".join(line.strip() for line in lines[start:end + 1])
    exec(compile(code, f"<{key} help page>", "exec"), {"sdata": sdata})
