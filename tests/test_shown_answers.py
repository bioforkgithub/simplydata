"""Small faults in how answers are shown and worded (2026-12-25): the numbers themselves stay as the parent packages
give them."""
import numpy as np
import pandas as pd
import pytest

import simplydata as sdata


def _table(data, polars):
    table = sdata.table(data)
    return sdata.table(table.as_polars()) if polars else table


# ------------------------------------------------- show(with_decimals=0) writes whole numbers without a point
@pytest.mark.parametrize("polars", [False, True])
@pytest.mark.parametrize("rows", [None, 3, [0, 1, 2]])
def test_no_decimals_means_no_point(polars, rows, capsys):
    table = _table({"cost": [429.4, 599.6, 2.5], "how many": [1, 2, 3]}, polars)
    capsys.readouterr()
    table.show(rows=rows, with_decimals=0)
    lines = capsys.readouterr().out.splitlines()
    assert [line.split() for line in lines[1:4]] == [["0", "429", "1"], ["1", "600", "2"], ["2", "2", "3"]]
    assert table.as_pandas()["cost"].tolist() == [429.4, 599.6, 2.5]
    assert table.as_pandas()["cost"].dtype == np.float64


def test_no_decimals_leaves_empty_endless_and_very_big_cells(capsys):
    table = sdata.table(pd.DataFrame({"x": [1.2, np.nan, np.inf, -0.2], "big": [1.0, 2.0, 3.0, 1e300]}))
    table.show(with_decimals=0)
    lines = [line.split() for line in capsys.readouterr().out.splitlines()[1:5]]
    assert [line[1] for line in lines] == ["1", "NaN", "inf", "0"]
    assert lines[3][2] == "1.000000e+300"  # not 301 digits that no decimal number holds


def test_no_decimals_with_pandas_own_decimals_that_can_be_missing(capsys):
    table = sdata.table(pd.DataFrame({"x": pd.array([1.6, None], dtype="Float64")}))
    table.show(with_decimals=0)
    lines = capsys.readouterr().out.splitlines()
    assert [line.split()[1] for line in lines[1:3]] in (["2", "<NA>"], ["2", "NaN"])


def test_one_decimal_is_shown_as_pandas_rounds(capsys):
    table = sdata.table({"x": [600.0, 1.26]})
    table.show(with_decimals=1)
    out = capsys.readouterr().out
    assert pd.DataFrame({"x": [600.0, 1.26]}).round(1).to_string() in out
