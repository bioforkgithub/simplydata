"""sdata.solve() keeps every true solution and no jump: equations whose solutions are known beforehand."""

import math

import numpy as np
import pytest

import simplydata as sdata
from simplydata import SimplydataError

# equation, range, the solutions. The steep, flat and rounded ones are there because a rule about jumps could drop them.
SOLVED = [
    ("x**2 = 4", [-10, 10], [-2, 2]),
    ("x**3 - 2*x = 5", [0, 3], [2.0945514815423265]),
    ("exp(x) = 1e6", [0, 100], [math.log(1e6)]),  # up to 2.7e43 at the far end
    ("exp(20*x) = 5", [-5, 5], [math.log(5) / 20]),
    ("x**50 = 2", [0, 3], [2 ** (1 / 50)]),
    ("x**9 = 1e-30", [-10, 10], [10 ** (-30 / 9)]),
    ("1e12*(x - 1.2345) = 0", [0, 10], [1.2345]),
    ("1e-12*(x - 1.2345) = 0", [0, 10], [1.2345]),
    ("tanh(1e9*(x - 1.0005)) = 0", [0, 10], [1.0005]),  # nearly a switch, but a curve
    ("arctan(1e6*(x - 2.0003)) = 0", [0, 10], [2.0003]),
    ("tan(x) = 1", [0, 7], [math.pi / 4, 5 * math.pi / 4]),  # with two poles
    ("tan(x) = 100", [0, 3], [math.atan(100)]),  # close to a pole
    ("1/x = 100", [-1, 1.0005], [0.01]),
    ("log(x) = -5", [0.0001, 10], [math.exp(-5)]),
    ("(x - 1.23456)**3 = 0", [-10, 10], [1.23456]),  # flat where it crosses
    ("(x - 1.23456)**7 = 0", [-10, 10], [1.23456]),
    ("abs(x - 0.30001)**0.1 * (x - 0.30001) = 0", [-1, 1], [0.30001]),
    ("sqrt(abs(x - 0.30001) + x - 0.30001) - sqrt(abs(x - 0.30001) - x + 0.30001) = 0", [-1, 1],
     [0.30001]),  # upright where it crosses
    ("abs(x) = 0.70001", [-2, 2], [-0.70001, 0.70001]),
    ("x**5 - 5*x**4 + 10*x**3 - 10*x**2 + 5*x - 1.00001 = 0", [0, 3.0005], [1.1]),  # cancels to rounding
    ("sqrt(9e16 + x) - 3e8 = 1", [0, 1e9], [600000001]),  # rounding makes this curve a staircase
    ("1e9 + x - 1e9 - 5.0003 = 0", [0, 100], [5.0003]),
    ("sin(x) = 0", [1, 10], [math.pi, 2 * math.pi, 3 * math.pi]),
    ("sin(1/x) = 0", [0.1, 1], [1 / (3 * math.pi), 1 / (2 * math.pi), 1 / math.pi]),
    ("cos(x) = x", [0, 1], [0.7390851332151607]),
    ("erf(x) = 0.5", [-3, 3], [0.4769362762044699]),
    ("floor(x) + x = 4.5003", [0, 10], [2.5003]),  # a solution between two jumps
]
JUMPS = [  # equation, range, true solutions, jumps
    ("floor(x) - 4.5 + (x-5)**8 = 0", [-10, 10], [3.94800980, 4.08299596], 2),
    ("floor(x) - 4.5 = 0", [0, 10.003], [], 1),
    ("floor(x) - 4.5 + 1000000*(x-5)**3 = 0", [-10, 10], [], 1),
    ("1/(x - 1.0001) = 0", [-10, 10], [], 1),
    ("tan(x) + 1000*(x - 10) = 0", [1, 2], [], 1),
    ("abs(x - 1.0001)/(x - 1.0001) + (x - 1.0001)**9 = 0", [-10, 10], [], 1),
]


@pytest.mark.parametrize("equation, between, solutions", SOLVED, ids=[s[0] for s in SOLVED])
def test_true_solutions_stay(equation, between, solutions):
    found = sdata.solve(equation, between=between).as_pandas()["x"].to_numpy()
    assert len(found) == len(solutions)
    near = 1e-2 if "1.00001" in equation else 1e-6  # there rounding hides the place itself
    np.testing.assert_allclose(found, solutions, rtol=near)


@pytest.mark.parametrize("equation, between, solutions, jumps", JUMPS, ids=[j[0] for j in JUMPS])
def test_jumps_are_no_solutions(equation, between, solutions, jumps, capsys):
    if not solutions:
        with pytest.raises(SimplydataError, match="No crossing"):
            sdata.solve(equation, between=between)
        return
    found = sdata.solve(equation, between=between).as_pandas()
    np.testing.assert_allclose(found["x"], solutions, rtol=1e-6)
    assert found["left minus right"].abs().max() < 1e-9
    assert f"{jumps} sign changes were jumps" in capsys.readouterr().out


def test_the_words_claim_no_more_than_the_search(capsys):
    sdata.solve("(x-1)*(x-1.0001)*(x-5) = 0", between=[0, 10])
    out = capsys.readouterr().out
    assert "closer together than one step can be missed" in out and "all solutions" not in out
    assert "2 solutions of (x-1)*(x-1.0001)*(x-5) = 0 were found between 0 and 10" in out
    with pytest.raises(SimplydataError, match="No crossing .* found on 1000 steps") as stopped:
        sdata.solve("(x-1)*(x-1.0001) = 0", between=[0.0005, 3])
    assert "never" not in str(stopped.value)


@pytest.mark.parametrize("equation, answer", [("log(x)+log(x-3)=log(4)", 4), ("log(x)+log(x-2)=log(3)", 3),
                                              ("log(x)+log(x-5)=log(6)", 6)])
def test_the_whole_set_holds_no_false_solution(equation, answer, capsys):
    found = sdata.solve(equation, exactly=True).as_pandas()
    assert found["x"].tolist() == [answer]
    out = capsys.readouterr().out
    assert "These are all the solutions" in out and "-1" not in out


@pytest.mark.parametrize("equation, answers", [
    ("x**2 = 4", [-2, 2]), ("log(x**2) = 0", [-1, 1]), ("sqrt(x+2) = x", [2]), ("x**3 - 6*x**2 + 11*x = 6", [1, 2, 3]),
    ("(x**2-1)/(x-1) = 0", [-1]), ("x**4 = 16", None),
    ("sqrt(x) = 3", [9]), ("x**2 = 2", [-math.sqrt(2), math.sqrt(2)])])
def test_exact_solutions_stay(equation, answers, capsys):
    found = sdata.solve(equation, exactly=True).as_pandas()["x"]
    assert "These are all the solutions" in capsys.readouterr().out
    if answers is not None:
        np.testing.assert_allclose(sorted(found), answers, atol=1e-12)


def test_lists_of_different_lengths_give_advice():
    with pytest.raises(SimplydataError, match="x has 2, y has 3"):
        sdata.formula("x + y").find_value_at(x=[1, 2], y=[1, 2, 3])
    found = sdata.formula("x + y").find_value_at(x=[1, 2, 3], y=[1, 2, 3])
    assert list(found) == [2, 4, 6]


@pytest.mark.parametrize("formula, words", [("log(x)", "from above: on the other side"), ("sqrt(x)", "from above: on the"),
                                            ("sin(x)/x", "from both sides"), ("abs(x)", "from both sides")])
def test_a_limit_names_the_side_it_came_from(formula, words, capsys):
    sdata.formula(formula).find_limit_as("x", goes_to=0)
    assert words in capsys.readouterr().out
