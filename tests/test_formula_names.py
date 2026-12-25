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


@pytest.mark.parametrize("engine", ["pandas", "polars"])
@pytest.mark.parametrize("formula", INVERSE)
def test_the_inverse_angles_work_in_a_column_with_numpys_results(formula, engine):
    """add_column refused arcsin and arctan, and suggested arcsinh and arctanh."""
    pandas = pytest.importorskip("pandas")
    polars = pytest.importorskip("polars")
    frame = {"a": VALUES, "b": [1.0, -1.0, 2.0, -3.0, 0.0, 4.0, -5.0]}
    table = sdata.table((pandas if engine == "pandas" else polars).DataFrame(frame))
    with np.errstate(invalid="ignore"):
        wanted = INVERSE[formula](*[np.array(frame[c]) for c in (("a", "b") if "2" in formula else ("a",))])
    np.testing.assert_array_equal(_column(table, formula), wanted)


def test_a_column_called_arctan_is_still_a_column():
    table = sdata.table({"arctan": [1.0, 2.0]})
    np.testing.assert_array_equal(_column(table, "arctan * 2"), [2.0, 4.0])


@pytest.mark.parametrize("formula, wanted", [("round(x)", lambda x: np.round(x)), ("round(x, 1)", lambda x: np.round(x, 1)),
                                             ("round(2*x, 2) + 1", lambda x: np.round(2 * x, 2) + 1)])
def test_a_curve_knows_round_as_a_column_does(formula, wanted):
    x = np.array([-2.5, -0.5, 0.25, 0.35, 1.5, 2.5, 3.14159])
    np.testing.assert_array_equal(read_formula(formula)(x), wanted(x))
    table = sdata.table({"x": list(x)})
    np.testing.assert_allclose(_column(table, formula), wanted(x), rtol=1e-15)


@pytest.mark.parametrize("formula", ["round(x, 1.5)", "round(x, -1)", "round(x, True)", "round(x, a)"])
def test_round_in_a_curve_needs_a_whole_number_of_decimals(formula):
    with pytest.raises(sdata.SimplydataError, match="whole number of decimal places"):
        read_formula(formula)


def test_draw_curve_draws_round():
    chart = sdata.table({"x": [0, 3], "y": [0, 3]}).start_chart()
    chart.draw_curve("round(x)", between=[0, 3])
    drawn = np.concatenate([line.get_ydata() for line in chart.as_matplotlib().axes[0].lines])
    assert set(np.unique(drawn)) == {0.0, 1.0, 2.0, 3.0}


def test_exact_maths_knows_log10_and_log1p():
    sympy = pytest.importorskip("sympy")
    x = sympy.Symbol("x")
    assert sdata.formula("log10(x)").as_sympy() == sympy.log(x, 10)
    assert sdata.formula("log1p(x)").as_sympy() == sympy.log(1 + x)
    assert sdata.formula("log10(1000)").as_sympy() == 3
    for value in (0.001, 0.5, 20.0):
        assert sdata.formula("log10(x)").find_value_at(x=value) == pytest.approx(np.log10(value), rel=1e-14)
        assert sdata.formula("log1p(x)").find_value_at(x=value) == pytest.approx(np.log1p(value), rel=1e-14)
    assert sdata.formula("log1p(x)").find_value_at(x=1e-20) == pytest.approx(1e-20, rel=1e-14)


def test_exact_maths_says_how_to_write_a_cube_root():
    """NumPy's cbrt(-8) is -2 and SymPy's is a complex number, so the name is not taken; both ways of the advice work."""
    pytest.importorskip("sympy")
    for name in ("cbrt", "cube_root"):
        with pytest.raises(sdata.SimplydataError, match=r"write x\*\*\(1/3\) .* or sign\(x\)\*abs\(x\)\*\*\(1/3\)"):
            sdata.formula(f"{name}(x)")
    assert sdata.formula("x**(1/3)").find_value_at(x=27) == pytest.approx(np.cbrt(27))
    assert sdata.formula("sign(x)*abs(x)**(1/3)").find_value_at(x=-8) == np.cbrt(-8) == -2


@pytest.mark.parametrize("name, short", [("inverse_sine", "arcsin"), ("inverse_tangent", "arctan"), ("cube_root", "cbrt"),
                                         ("angle_of_point", "arctan2"), ("log_of_1_plus", "log1p"),
                                         ("error_function", "erf"), ("log_of_gamma_size", "lgamma")])
def test_a_long_name_points_to_the_short_one(name, short):
    """inverse_sine was answered with "Did you mean inverse_hyperbolic_sine()?"."""
    for refused in (lambda: sdata.table({"x": [0.5]}).add_column("y", f"{name}(x)"), lambda: read_formula(f"{name}(x)")):
        with pytest.raises(sdata.SimplydataError, match=rf"In a formula it is written {short}\(\)\."):
            refused()


def test_every_name_a_formula_does_not_know_gets_the_right_advice():
    for entry in TABLE:
        if entry.formula or entry.formula_name in FUNCTIONS:
            continue
        with pytest.raises(sdata.SimplydataError) as stop:
            sdata.table({"x": [0.5]}).add_column("y", f"{entry.formula_name}(x)")
        said = raw_message(stop.value).splitlines()[0]
        assert "In a formula it is written" in said or f'numbers.take_function("{entry.plain}") gives it.' in said, said


def test_the_help_of_take_function_does_not_promise_every_name(capsys):
    sdata.help("take_function")
    said = " ".join(capsys.readouterr().out.split())
    assert "Most of these functions also work inside formula text" in said
    assert "the same names work inside formula text" not in said
    assert "The maths functions: a complete list" in said


def test_a_formula_without_letters_says_so(capsys):
    pytest.importorskip("sympy")
    for text, said in (("sqrt(2)", "The formula sqrt(2), with no letters."), ("x + 1", "The formula x + 1, with the letter x."),
                       ("x + y", "The formula x + y, with the letters x, y.")):
        sdata.formula(text)
        assert capsys.readouterr().out.strip() == said


def test_do_row_step_says_once_how_rows_count():
    assert learn._function("grid.do_row_step").__doc__.count("Rows count from 0") == 1
