"""Reading one row keeps each column's own kind: whole numbers stay whole numbers next to decimals.

pandas df.iloc[2] puts a row into one kind (decimals) when every kept column holds numbers and one of them holds
decimals, so table.get_row(2) gave {"hours": 7.6, "marks": 77.0, "height": 144.0}. Each cell is now read from its
own column, as Polars df.row(2, named=True) does. Each test here fails on ff4326a for pandas tables."""

import re

import pandas as pd
import pytest

import simplydata as sdata
from simplydata.table import table as make_table


@pytest.fixture(params=["pandas", "polars"])
def engine(request):
    if request.param == "polars":
        pytest.importorskip("polars")
    return request.param


def _numbers_only(engine):
    table = sdata.get_example("marks")
    if engine == "polars":
        table = make_table(table.as_pandas(), fast=True)
    table.keep_columns("hours", to="height")
    return table


def test_get_row_keeps_whole_numbers_whole(engine):
    table = _numbers_only(engine)
    row = table.get_row(2)
    frame = table.as_pandas()
    assert row == {"hours": float(frame["hours"].iloc[2]), "marks": int(frame["marks"].iloc[2]),
                   "height": int(frame["height"].iloc[2])}
    assert type(row["marks"]) is int and type(row["height"]) is int and type(row["hours"]) is float
    assert row == table.as_list()[2]  # the same as pandas df.to_dict("records") and Polars df.to_dicts()
    last = table.get_row("last")
    assert type(last["marks"]) is int and type(last["height"]) is int


def test_get_row_big_whole_numbers_stay_exact(engine):
    big = 2**53 + 1  # a decimal cannot hold it: as a decimal it becomes 2**53
    data = pd.DataFrame({"id": [big, big + 2], "weight": [1.5, 2.5]})
    table = make_table(data, fast=engine == "polars")
    assert table.get_row(0) == {"id": big, "weight": 1.5}
    assert type(table.get_row(1)["id"]) is int
    assert table.get_cell_at(row=0, column="id") == big


def test_describe_columns_keeps_big_whole_numbers(engine, capsys):
    big = 10**15 + 1  # written in full as a whole number; as a decimal it was written 1000000000000001.0
    data = pd.DataFrame({"id": [big, big + 2], "weight": [1.5, 2.5]})
    table = make_table(data, fast=engine == "polars")
    capsys.readouterr()
    table.describe_columns()
    out = capsys.readouterr().out
    for value in (big, big + 2):  # the whole number, not 1000000000000001.0
        assert re.search(rf"(?<![.\d]){value}(?![.\d])", out), out


def test_total_of_several_columns_keeps_whole_numbers(engine, capsys):
    big = 2**53 + 1
    data = pd.DataFrame({"id": [big, 0], "weight": [1.5, 2.5]})
    table = make_table(data, fast=engine == "polars")
    capsys.readouterr()
    table.find_total_of(["id", "weight"])
    out = capsys.readouterr().out
    assert f'the total of "id" is {big}' in out.lower()


def test_web_page_pointing_box_keeps_whole_numbers(needs_plotly):
    import contextlib
    import io

    from simplydata import _web

    # every column holds numbers, one of them decimals: pandas df.iloc[i] made 1234567 the decimal 1.23457e+06
    data = pd.DataFrame({"x": [1.5, 2.5, 3.5], "y": [2.0, 1.0, 3.0], "count": [1234567, 7654321, 1000001]})
    chart = sdata.chart(data).draw_dots(x="x", y="y")
    chart.show_when_pointing("count")
    with contextlib.redirect_stdout(io.StringIO()):
        figure = _web.web_figure(chart)
    texts = [t for trace in figure.data if trace.type == "scatter" and trace.text for t in trace.text]
    assert sorted(re.search(r"count: ([^<]+)", t).group(1) for t in texts) == ["1000001", "1234567", "7654321"]
    import matplotlib.pyplot as plt

    plt.close("all")
