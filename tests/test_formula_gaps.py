"""Places where a formula has no value (1/(x - 2) at 2): every word that works out a formula says so, or gives inf or
NaN among many values, and never a number."""

import math

import numpy as np
import pytest

import simplydata as sdata

pytest.importorskip("sympy")
NO_VALUE = "the formula has no value among the ordinary numbers"


@pytest.mark.parametrize("text, values", [
    ("1/(x-2)", {"x": 2}), ("(x**2-4)/(x-2)", {"x": 2}), ("1/(x-1)", {"x": 1}), ("(x**2-9)/(x-3)", {"x": 3}),
    ("1/(x-2)**2", {"x": 2}), ("1/(x-0.3)", {"x": 0.3}), ("1/(3*x-0.3)", {"x": 0.1}), ("(9*x**2-0.09)/(3*x-0.3)", {"x": 0.1}),
    ("1/(x*(x+0.1)-0.02)", {"x": 0.1}), ("tan(pi*x)", {"x": 0.5}), ("1/sin(pi*x)", {"x": 1}), ("sin(x-2)/(x-2)", {"x": 2}),
    ("1/(exp(x)-1)", {"x": 0}), ("log(x-2)", {"x": 2}), ("log(3*x-0.3)", {"x": 0.1}), ("1/sqrt(x-2)", {"x": 2}),
    ("sqrt((x**2-4)/(x-2))", {"x": 2}), ("abs(x-2)/(x-2)", {"x": 2}), ("(x-2)**y", {"x": 2, "y": -1}),
    ("x/(x+y)", {"x": 1, "y": -1}), ("(x-y)/(x**2-y**2)", {"x": 2, "y": 2}), ("x*(x-1)/(x+y-1)", {"x": 1, "y": 0}),
    ("1/(x*y-z)", {"x": 2, "y": 3, "z": 6}), ("1/(sin(x)**2+cos(x)**2-1)", {"x": 0.3}), ("gamma(x-2)", {"x": 2}),
    ("fibonacci(x)/(x-2)", {"x": 2}), ("1/(2**x-4)", {"x": 2})])
def test_one_value_at_a_gap_stops(text, values):
    with pytest.raises(sdata.SimplydataError, match=NO_VALUE):
        sdata.formula(text).find_value_at(**values)


@pytest.mark.parametrize("text, x, value", [
    ("1/(x-2)", 2.5, 2.0), ("1/(x-2)", 2 + 1e-15, 1125899906842624.0), ("tan(x)", math.pi / 2, 1.633123935319537e16),
    ("1/cos(x)", math.pi / 2, 1.633123935319537e16), ("(x**3-8)/(x-2)", 2.5, 15.25), ("1/(x-1e-120)", 0, -1e120),
    ("2**x/(2**x-1)", 1e9, 1.0), ("Piecewise((1, x > 1), (1/(x - 2), True))", 2, 1.0), ("floor(x-2)", 2, 0.0)])
def test_a_value_near_a_gap_stays(text, x, value):
    assert sdata.formula(text).find_value_at(x=x) == value


@pytest.mark.parametrize("text, value", [("sqrt(x-2)", 0.0), ("5+(x-2)**0.1", 5.0), ("Max(x-2, 0)", 0.0)])
def test_what_is_0_there_is_0_and_not_the_rest_of_a_subtraction(text, value):
    assert sdata.formula(text).find_value_at(x=2) == value


@pytest.mark.parametrize("text, x, values", [
    ("1/(3*x-0.3)", [0.1, 2.1], [math.inf, 1 / 6]), ("(9*x**2-0.09)/(3*x-0.3)", [0.1, 1], [math.nan, 3.3]),
    ("tan(pi*x)", [0.5, 0], [math.inf, 0]), ("(x-1)/sin(pi*x)", [1, 0.5], [math.nan, -0.5]),
    ("log(3*x-0.3)", [0.1, 1.1], [-math.inf, math.log(3)]), ("fibonacci(x)/(x-2)", [2, 3], [math.inf, 2]),
    ("1/(fibonacci(x)-1)", [1, 4], [math.inf, 0.5]), ("1/(x*(x+0.1)-0.02)", [0.1, 0.4], [math.inf, 1 / 0.18])])
def test_among_many_values_a_gap_is_never_a_number(text, x, values):
    found = sdata.formula(text).find_value_at(x=x).as_numpy()
    np.testing.assert_allclose(found, values, rtol=1e-12)


def test_many_values_of_several_letters():
    found = sdata.formula("(x-y)/(3*x-y)").find_value_at(x=[0.1, 1], y=[0.3, 1]).as_numpy()
    assert not np.isfinite(found[0]) and found[1] == 0


def test_many_values_without_a_gap_are_those_of_numpy():
    x = np.linspace(0.1, 5, 500)
    found = sdata.formula("1/(x-2) + tan(x)*log(x)").find_value_at(x=x.tolist()).as_numpy()
    np.testing.assert_allclose(found, 1 / (x - 2) + np.tan(x) * np.log(x), rtol=1e-13)


def test_put_in_and_show_as_decimal():
    for text, values in (("1/(x*(x+0.1)-0.02)", {"x": 0.1}), ("x*(x-1)/(x+y-1)", {"x": 1, "y": 0})):
        with pytest.raises(sdata.SimplydataError, match="no value among the ordinary numbers"):
            sdata.formula(text).put_in(**values).show_as_decimal()
    with pytest.raises(sdata.SimplydataError, match="no value among the ordinary numbers"):
        sdata.formula("1/(sin(3)**2+cos(3)**2-1)").show_as_decimal()
    assert sdata.formula("1/sqrt(2)").show_as_decimal(30) == "0.707106781186547524400844362105"


def test_list_terms_has_an_empty_cell_at_a_gap():
    terms = sdata.formula("1/(0.1*n-0.3)").list_terms(between=[2, 4]).as_pandas()
    assert np.isnan(terms["term"][1]) and terms["term exactly"][1] == "zoo"
    terms = sdata.formula("1/(n-2)**9").list_terms(between=[2, 3]).as_pandas()
    assert np.isnan(terms["term"][0]) and terms["term"][1] == 1


@pytest.mark.parametrize("cell, values", [("1/(sin(x)**2+cos(x)**2-1)", {"x": 1}), ("x*(x-1)/(x+y-1)", {"x": 1, "y": 0})])
def test_an_exact_grid_has_no_decimals_at_a_gap(cell, values):
    with pytest.raises(sdata.SimplydataError, match="not ordinary"):
        sdata.number_grid([[cell]], exactly=True).find_value_at(**values)


@pytest.mark.parametrize("equation, solution", [
    ("x*(x-1)/(x+y-1) = 0", {"x": 1, "y": 0}), ("1/(x-2) > 0", "x = 2"), ("(x**2-4)/(x-2) < 9", "x = 2")])
def test_a_solution_at_a_gap_does_not_hold(equation, solution, capsys):
    assert sdata.check_solution(equation, solution) is False
    assert "has no value there" in capsys.readouterr().out


def test_a_series_with_a_term_at_a_gap_has_no_sum():
    with pytest.raises(sdata.SimplydataError, match="has no value among the ordinary numbers at n = 5"):
        sdata.find_sum_of_series("1/((n-5)**2)", between=[1, "infinity"])


@pytest.mark.parametrize("text, x, said", [("log(x)", 0, "has no value among"), ("sqrt(x)", -1, "has no value among"),
                                           ("10**x", 400, "is about 1.00000E+400")])
def test_a_formula_without_letters_is_not_said_to_be_at_a_place(text, x, said):
    formula = sdata.formula(text).put_in(x=x)
    with pytest.raises(sdata.SimplydataError) as stopped:
        formula.find_value_at()
    assert str(stopped.value).startswith(f"The formula {said}")


@pytest.mark.parametrize("name", ["i", "I"])
def test_i_and_capital_i_are_said_to_be_letters(name, capsys):
    sdata.formula(f"{name}**2 + 1")
    assert f'Note: "{name}" is read as a letter (a number you give), not as the square root of -1.' in capsys.readouterr().out


@pytest.mark.parametrize("text, parent", [("exp_minus_1(x)", np.expm1), ("log1p(x)", np.log1p), ("log(1 + x)", np.log1p),
                                          ("y*(exp(x*y) - 1) + 2", lambda x: 3 * np.expm1(3 * x) + 2)])
def test_many_values_near_0_are_those_of_expm1_and_log1p(text, parent):
    try:
        formula = sdata.formula(text)
    except sdata.SimplydataError:
        assert text == "log1p(x)"
        pytest.skip("this version has no log1p in formulas")
    x = [1e-20, -1e-20, 1e-3, 0.5, 2.0]
    more = {"y": 3} if "y" in text else {}
    found = formula.find_value_at(x=x, **more).as_numpy()
    np.testing.assert_allclose(found, parent(np.array(x)), rtol=1e-15)
    if not more:
        assert found[0] == 1e-20 and found[0] == formula.find_value_at(x=1e-20)
