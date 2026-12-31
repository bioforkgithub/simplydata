"""solve() tells "no solution" from "endless solutions" (found in a course for beginners, 2026-12-24: two parallel lines
gave the same error as one line written twice, and exactly=True blamed SymPy for an answer that does not exist)."""
import pytest

import simplydata as sdata
from simplydata import SimplydataError

PARALLEL = ["2*x - y = 5", "4*x - 2*y = 7"]
SAME_LINE = ["2*x + 3*y = 5", "4*x + 6*y = 10"]


def _stop(*args, **options):
    with pytest.raises(SimplydataError) as stop:
        sdata.solve(*args, **options)
    return str(stop.value)


def test_parallel_lines_and_one_line_twice_get_different_messages():
    none, endless = _stop(PARALLEL), _stop(SAME_LINE)
    assert "contradict each other" in none and "no solution" in none and "endless" not in none
    assert "say the same thing" in endless and "endless solutions" in endless and "contradict" not in endless


@pytest.mark.parametrize("scale", [1e-9, 1, 1e9])
def test_the_size_of_the_numbers_does_not_change_the_verdict(scale):
    assert "no solution" in _stop([f"x + y = {3 * scale}", f"x + y = {4 * scale}"])
    assert "endless solutions" in _stop([f"x + y = {3 * scale}", f"2*x + 2*y = {6 * scale}"])


def test_three_equations_two_of_them_against_each_other():
    assert "no solution" in _stop(["x + y + z = 1", "x + y + z = 2", "x - y = 0"])
    assert "endless solutions" in _stop(["x + y + z = 1", "2*x + 2*y + 2*z = 2", "x - y = 0"])


@pytest.mark.parametrize("equations", [PARALLEL, ["x**2 + y = 1", "x**2 + y = 3"]])
def test_exactly_says_there_is_no_solution(equations, capsys):
    pytest.importorskip("sympy")
    sdata.solve(equations, exactly=True)
    out = capsys.readouterr().out
    assert "there is no solution. The equations contradict each other" in out
    assert "looks for decimal solutions" not in out


def test_exactly_does_not_claim_what_is_not_proved(capsys):
    pytest.importorskip("sympy")
    sdata.solve(["x + y = 1", "x - y = 5"], exactly=True, letters_are={"x": "positive", "y": "positive"})
    out = capsys.readouterr().out
    assert "there is no solution" not in out  # x = 3, y = -2 fits the equations, only not letters_are=


def test_an_equation_sympy_cannot_solve_exactly_says_what_to_do():
    pytest.importorskip("sympy")
    said = _stop("cos(x) = x", exactly=True)
    assert "Leave out exactly=True" in said
