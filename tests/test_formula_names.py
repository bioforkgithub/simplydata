"""One name, one answer: a function name means the same in a table's column, a curve and exact maths, and where a
formula does not know a name it says how the function is written there."""

import numpy as np
import pytest

import simplydata as sdata
from simplydata import learn
from simplydata._errors import raw_message
from simplydata._maths_formula import read_formula
from simplydata._maths_functions import TABLE
from simplydata.table.columns import FUNCTIONS

VALUES = [-2.0, -1.0, -0.3, 0.0, 0.7, 1.0, 5.0]
INVERSE = {"arcsin(a)": np.arcsin, "asin(a)": np.arcsin, "arccos(a)": np.arccos, "acos(a)": np.arccos,
           "arctan(a)": np.arctan, "atan(a)": np.arctan, "arctan2(a, b)": np.arctan2, "atan2(a, b)": np.arctan2}


def _column(table, formula):
    table.add_column("answer", formula)
    return np.array([np.nan if v is None else v for v in table.as_polars()["answer"].to_list()], dtype=float)


def test_a_formula_without_letters_says_so(capsys):
    pytest.importorskip("sympy")
    for text, said in (("sqrt(2)", "The formula sqrt(2), with no letters."), ("x + 1", "The formula x + 1, with the letter x."),
                       ("x + y", "The formula x + y, with the letters x, y.")):
        sdata.formula(text)
        assert capsys.readouterr().out.strip() == said


def test_do_row_step_says_once_how_rows_count():
    assert learn._function("grid.do_row_step").__doc__.count("Rows count from 0") == 1
