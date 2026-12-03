"""The exercise-pilot changes the owner decided on 2026-12-03 (RESUME.md); each test failed on reflex-names 0b8d850."""
import webbrowser

import pandas as pd
import polars as pl
import pytest

import simplydata as sdata
from simplydata._errors import SimplydataError

webbrowser.open = lambda *a, **k: False

ENGINES = pytest.mark.parametrize("fast", [False, True], ids=["pandas", "fast"])


def _on(name, fast):
    return sdata.table(sdata.get_example(name).as_pandas(), fast=fast)


# ---------------------------------------------------------------- 1. keep_columns / remove_columns say what they did
@ENGINES
@pytest.mark.parametrize("step, said, left", [
    (lambda t: t.keep_columns("month", "city", "temperature"), "Kept 3 columns: month, city, temperature.\n",
     ["month", "city", "temperature"]),
    (lambda t: t.keep_columns(["temperature", "month"]), "Kept 2 columns: temperature, month.\n",
     ["temperature", "month"]),
    (lambda t: t.remove_columns("rain", "wind_speed"), "Removed 2 columns: rain, wind_speed. 5 columns left.\n",
     ["month", "month_number", "city", "temperature", "wind_direction"]),
    (lambda t: t.remove_columns("rain"), "Removed 1 column: rain. 6 columns left.\n",
     ["month", "month_number", "city", "temperature", "wind_direction", "wind_speed"]),
])
def test_keep_and_remove_columns_by_name_say_what_they_did(fast, step, said, left, capsys):
    table = _on("weather", fast)
    capsys.readouterr()
    step(table)
    assert capsys.readouterr().out == said
    assert table.get_column_names() == left
    with sdata.hide_answer_lines():  # the quiet block hides the sentence
        step(_on("weather", fast))
    assert capsys.readouterr().out == ""


# ---------------------------------------------------------------- 2. the chain note says undo() is the lighter way
@ENGINES
def test_the_chain_note_says_undo_is_lighter_than_a_copy(fast, capsys):
    table = _on("marks", fast)
    capsys.readouterr()
    table.keep_rows_where("marks", is_above=40).keep_first_rows(30)
    out = capsys.readouterr().out
    assert ("(The table was changed: table.undo() takes back this line. To keep the original, start the chain with "
            "table.make_copy(); if you only want to step back, undo() is lighter, because it needs no second copy of "
            "the table.)") in out
    assert out.count("The table was changed") == 1


# ---------------------------------------------------------------- 3. get_different_values_in has its own sentence
@ENGINES
def test_get_different_values_in_says_the_values_in_first_appearance_order(fast, capsys):
    df = pd.DataFrame({"city": ["Oslo", "Bergen", "Oslo", "Tromso", None]})
    table = sdata.table(df, fast=fast)
    capsys.readouterr()
    values = table.get_different_values_in("city")
    out = capsys.readouterr().out
    assert values == list(df["city"].dropna().unique())  # pandas Series.unique(): order of first appearance
    assert 'The 3 different values in "city", in the order they first appear: "Oslo", "Bergen", "Tromso".' in out
    assert "has 3 different values" not in out  # not count_different_values_in's sentence again
