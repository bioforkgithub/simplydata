"""Small faults in simplydata's own messages and tables: what is said and shown, never what is worked out."""

from __future__ import annotations

import pytest

import simplydata as sdata


def said_by(capsys, call) -> str:
    capsys.readouterr()
    call()
    return capsys.readouterr().out


# ---- a rewriting that takes a gap away
@pytest.mark.parametrize("rewrite", ["make_simpler", "turn_into_product", "turn_into_partial_fractions"])
def test_a_rewriting_that_takes_a_gap_away_says_so(capsys, rewrite):
    formula = sdata.formula("(x**2 + x - 12)/(x - 3)")
    out = said_by(capsys, getattr(formula, rewrite))
    assert str(formula) == "x + 4"  # the answer stays SymPy's
    assert "Note: (x**2 + x - 12)/(x - 3) has no value at x = 3, but x + 4 has one there." in out


def test_a_gap_that_depends_on_another_letter_is_named(capsys):
    out = said_by(capsys, sdata.formula("(x**2 - y**2)/(x - y)").make_simpler)
    assert "has no value at x = y, but x + y has one there." in out


@pytest.mark.parametrize("text", ["(x**2 - 1)/(x - 2)", "sin(x)**2 + cos(x)**2", "2*x + 3*x", "1/x + 1/(x + 1)",
                                  "(x**2 - 1)/(x**2 + 1)", "log(x) + 1"])
def test_a_rewriting_that_keeps_its_gaps_says_nothing(capsys, text):
    assert "has no value at" not in said_by(capsys, sdata.formula(text).make_simpler)
    assert "has no value at" not in said_by(capsys, sdata.formula(text).turn_into_product)


# ---- sentences that ran together
def test_a_group_named_by_a_number_does_not_run_into_its_value(capsys):
    table = sdata.table({"house": [1, 1, 2], "marks": [4, 6, 7]})
    out = said_by(capsys, lambda: table.find_average_of("marks", for_each_group_in="house"))
    assert "1: 5, 2: 7." in out
    assert "2: 3, 3: 1" in said_by(capsys, lambda: sdata.table({"n": [2, 2, 2, 3]}).count_each("n"))
    named = sdata.table({"house": ["a", "b"], "marks": [5, 7]})
    assert "a 5, b 7." in said_by(capsys, lambda: named.find_average_of("marks", for_each_group_in="house"))


def test_a_summary_name_that_ends_in_a_number_does_not_run_into_its_value(capsys):
    table = sdata.table({"marks": [1, 3, 5, 9]})
    out = said_by(capsys, lambda: table.find_summary_of("marks", show=["central moment 2", "average"]))
    assert "central moment 2 = 8.75, average 4.5" in out


def test_columns_named_by_a_number_are_told_from_numbers_in_a_condition(capsys):
    table = sdata.table({"1st": [1, 2, 3], "2nd": [1, 5, 3]})
    out = said_by(capsys, lambda: table.keep_rows_where("`1st` == `2nd`"))
    assert 'Kept 2 of 3 rows where column "1st" is column "2nd".' in out


@pytest.mark.parametrize("columns, words", [("a", 'The new table\'s column "a" holds the totals.'),
                                            (["a", "b"], 'Its columns "a" and "b" hold the totals.')])
def test_a_summary_of_groups_speaks_of_the_new_table(capsys, columns, words):
    table = sdata.table({"g": ["x", "x"], "a": [1, 2], "b": [3, 4]})
    out = said_by(capsys, lambda: table.find_total_of(columns, for_each_group_in="g"))
    assert words in out and "now hold" not in out
    assert table.count_rows() == 2  # the table itself is as it was


# ---- exact answers written plainly
def test_a_decimal_on_its_own_has_no_row_of_zeros(capsys):
    assert str(sdata.formula("4**0.5")) == "2.0"
    assert str(sdata.formula("0.1")) == "0.1"
    assert str(sdata.formula("x/3 + 0.5").put_in(x=3)) == "1.5"
    terms = sdata.formula("0.1*n").list_terms(between=[1, 3])
    assert list(terms.get_column("term exactly")) == ["0.1", "0.2", "0.3"]
    assert "00000" not in capsys.readouterr().out


def test_an_exact_answer_is_not_repeated_as_a_decimal(capsys):
    out = said_by(capsys, lambda: sdata.find_sum_of_series("2*k", between=[1, 3]))
    assert ": 12   (SymPy summation)" in out
    out = said_by(capsys, lambda: sdata.find_product_of_series("k", between=[1, 3]))
    assert ": 6   (SymPy product)" in out
    out = said_by(capsys, lambda: sdata.number_grid([[2, 1], [1, 2]]).find_determinant(exactly=True))
    assert "exactly: 3   (SymPy det" in out
    out = said_by(capsys, lambda: sdata.formula("12").find_value_at())
    assert "\nThe value of the formula: 12 " in out
    out = said_by(capsys, lambda: sdata.find_sum_of_series("1/k", between=[1, 3]))
    assert "11/6 (about 1.833333333)" in out  # a decimal that adds something is still said
    assert "sqrt(2) as a decimal: 1.414213562" in said_by(capsys, lambda: sdata.formula("sqrt(2)").find_value_at())


# ---- numbers too small for the decimal places asked for
@pytest.mark.parametrize("rows", [None, [0, 1, 2]])
@pytest.mark.parametrize("engine", ["pandas", "polars"])
def test_small_numbers_shown_as_zero_are_named(capsys, rows, engine):
    table = sdata.table({"mass": [9.1e-31, 0.0, 1.5, None], "n": [0, 1, 2, 3]}, fast=engine == "polars")
    out = said_by(capsys, lambda: table.show(rows=rows, with_decimals=2))
    assert "(1 number shown as 0 is not 0, only too small for 2 decimal places)" in out
    assert "shown as 0" not in said_by(capsys, lambda: table.show(rows=rows))
    whole = sdata.table({"mass": [0.0, 1.5]}, fast=engine == "polars")
    assert "shown as 0" not in said_by(capsys, lambda: whole.show(with_decimals=1))
