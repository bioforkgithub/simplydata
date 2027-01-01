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


# ------------------------------------------------- solve(exactly=True): "these are all" only where SymPy guarantees it
def _said(equations, capsys, **options):
    pytest.importorskip("sympy")
    sdata.solve(equations, exactly=True, **options)
    return capsys.readouterr().out


@pytest.mark.parametrize("equations, answer", [
    (["1/x + 1/y = 5", "1/x - 1/y = 1"], "x = 1/3, y = 1/2"),
    (["5/(x-1) + 1/(y-2) = 2", "6/(x-1) - 3/(y-2) = 1"], "x = 4, y = 5"),
    (["1/x + 1/y = 5/6", "x + y = 5"], "x = 2, y = 3 or x = 3, y = 2"),
    (["0.5/x + 1/y = 1", "1/x - 1/y = 0.5"], "x = 1.0"),
    (["6/(x + y) = 7/(x - y) + 3", "1/(2*(x + y)) = 1/(3*(x - y))"], "x = -5/4, y = -1/4"),
])
def test_a_pair_with_fractions_says_when_these_are_all_the_solutions(equations, answer, capsys):
    out = _said(equations, capsys)
    assert answer in out
    assert "These are all the solutions (with the fractions multiplied out the equations are polynomials" in out
    assert "there may be more" not in out


def test_all_the_solutions_with_letters_are(capsys):
    out = _said(["1/x + y = 5/2", "x*y = 1/4*x + x/4 + 1"], capsys, letters_are={"x": "positive"})
    assert "x = 1, y = 3/2" in out and "These are all the solutions" in out


@pytest.mark.parametrize("equations", [
    ["(x-1)*(x**5-x+1) + y = 0", "y = 0"],  # five more, which no formula with roots can write down
    ["(x-1)*(x**5-x-1) = 0", "y*x = 1"],
    ["(x-1)*(x**5-x-1) = 0", "1/y = x"],
])
def test_solutions_sympy_leaves_out_are_not_called_all(equations, capsys):
    out = _said(equations, capsys)
    assert "x = 1, y = " in out
    assert "there may be more that it cannot write down" in out and "These are all" not in out


@pytest.mark.parametrize("equations", [["sin(x) = 0", "x + y = 1"], ["sqrt(x) + y = 3", "x + y = 5"],
                                       ["2**x = 8", "x + y = 5"]])
def test_other_pairs_still_say_there_may_be_more(equations, capsys):
    out = _said(equations, capsys)
    assert "there may be more" in out and "These are all" not in out


@pytest.mark.parametrize("equations", [["a*x + y = 1", "x - y = 0"],  # none for a = -1
                                       ["x*y = a", "x + y = 2"], ["a/x + 1/y = 1", "x = y"]])
def test_answers_that_may_not_hold_for_every_value_of_a_letter_are_not_called_all(equations, capsys):
    out = _said(equations, capsys, for_letter=["x", "y"])
    assert "for some values of the other letters there may be others, or none" in out and "These are all" not in out


def test_lines_that_cross_whatever_the_other_letters_are_keep_the_sentence(capsys):
    out = _said(["x + y = a", "x - y = b"], capsys, for_letter=["x", "y"])
    assert "x = a/2 + b/2, y = a/2 - b/2" in out and "These are all the solutions" in out


def test_pairs_of_polynomials_are_called_all_as_before(capsys):
    for equations in (["x + y = 5", "x - y = 1"], ["x**2 + y**2 = 25", "x*y = 12"], ["(x-1)**2 = 0", "y - x = 0"],
                      ["x**2 = 4", "y = x"], ["sqrt(2)*x + sqrt(3)*y = 0", "sqrt(3)*x - sqrt(8)*y = 0"]):
        assert "These are all the solutions (the equations are polynomials" in _said(equations, capsys)


# ------------------------------------------------- a zero with a minus sign is shown as 0
@pytest.mark.parametrize("polars", [False, True])
def test_the_cosine_of_90_degrees_is_shown_as_zero(polars, capsys):
    table = _table({"angle": [0, 90, 30]}, polars)
    table.add_column("cos", "cosine_of_degrees(angle)")
    kept = table.as_pandas()["cos"]
    assert kept[1] == 0 and np.signbit(kept[1])  # SciPy cosdg gives -0.0, and the table keeps it
    capsys.readouterr()
    table.show()
    table.show(with_decimals=2)
    table.show(rows=[1])
    table.show_first_rows(2)
    table.show_last_rows(2)
    seen = capsys.readouterr().out + repr(table) + table._repr_html_()
    assert "-0.0" not in seen and "0.000000" in seen
    assert np.signbit(table.as_pandas()["cos"][1])


def test_a_small_minus_number_rounded_for_the_eye_has_no_minus(capsys):
    table = sdata.table({"x": [-0.001, -1.5, 2.0]})
    table.show(with_decimals=1)
    out = capsys.readouterr().out
    assert "-0.0" not in out and "-1.5" in out
    assert table.get_cell_at(0, "x") == -0.001


def test_real_minus_numbers_keep_their_minus_and_kind():
    frame = pd.DataFrame({"x": np.array([-0.5, -0.0], dtype="float32"), "y": pd.array([-0.0, 1.5], dtype="Float64")})
    table = sdata.table(frame)
    assert "-0.5" in repr(table) and "-0.0" not in repr(table)
    assert table.as_pandas()["x"].dtype == np.float32


def test_number_lists_grids_and_blocks_show_zero_without_a_minus(capsys):
    numbers, grid = sdata.number_list([-0.3, 2.0]), sdata.number_grid([[-0.3, 2.0], [1.0, -0.2]])
    block = sdata.number_block([[[-0.0, 1.0]], [[2.0, -3.0]]])
    numbers.round_to(0)
    grid.round_to(0)
    capsys.readouterr()
    for shown in (numbers, grid, block):
        shown.show()
        print(repr(shown))
    numbers.show_first_numbers(1)
    grid.show_first_rows(1)
    out = capsys.readouterr().out
    assert "-0" not in out and "-3" in out
    assert np.signbit(numbers.as_numpy()[0]) and np.signbit(grid.as_numpy()[0, 0])


# ------------------------------------------------- sin, cos and tan of numbers that look like degrees
@pytest.mark.parametrize("polars", [False, True])
@pytest.mark.parametrize("name, word", [("sin", "sine_of_degrees"), ("cos", "cosine_of_degrees"),
                                        ("tan", "tangent_of_degrees")])
def test_a_formula_says_so_when_its_angles_look_like_degrees(polars, name, word, capsys):
    table = _table({"angle": [0, 30, 45, 60, 90, None]}, polars)
    table.add_column("new", f"2 * {name}(angle) + 1")
    out = capsys.readouterr().out
    assert out.count("Note:") == 1 and "look like degrees" in out and f"write {word}() instead" in out
    angles = np.array([0, 30, 45, 60, 90.0])
    assert np.allclose(table.as_pandas()["new"][:5], 2 * getattr(np, name)(angles) + 1)  # radians, as before
    table.add_column("in_degrees", f"{word}(angle)")
    out = capsys.readouterr().out
    assert "look like degrees" not in out
    # the tangent of 90 degrees has no answer, and only that is told (1 cell; the empty angle is not counted)
    notes = [line for line in out.splitlines() if line.startswith("Note")]
    assert notes == (['Note: 1 cell of "in_degrees" has no answer (such as a number divided by 0, or the log of 0), so it is '
                      "empty."] if name == "tan" else [])


@pytest.mark.parametrize("name", ["sin", "cos", "tan"])
def test_a_number_list_says_so_when_its_angles_look_like_degrees(name, capsys):
    numbers = sdata.number_list([30, 45, 60])
    getattr(numbers, f"take_{name}")()
    out = capsys.readouterr().out
    assert "look like degrees" in out and f"numbers.take_{name}(full_turn=360)" in out
    assert np.allclose(numbers.as_numpy(), getattr(np, name)([30.0, 45, 60]))
    getattr(sdata.number_list([30, 45, 60]), f"take_{name}")(full_turn=360)
    assert "Note" not in capsys.readouterr().out


@pytest.mark.parametrize("values", [
    [0, 1, 2, 3, 4, 5, 6], list(range(100)), [0.0, 0.5236, 0.7854, 1.0472, 1.5708], [0.0, 0.0], [None, 0.5],
    list(np.linspace(0, 2 * np.pi, 9)), [-3.14, 3.14], [100.0, 200.0], [15000.0, 30000.0], [30.5, 45.0], [float("inf")]])
def test_ordinary_radians_get_no_hint(values, capsys):
    sdata.number_list(values).take_sin()
    table = sdata.table({"x": values, "one": [1] * len(values)})
    table.add_column("y", "sin(x) + cos(x) * tan(x)")
    assert "look like degrees" not in capsys.readouterr().out


def test_degrees_turned_into_radians_inside_the_formula_get_no_hint(capsys):
    table = sdata.table({"angle": [30, 45, 60, 90]})
    table.add_column("y", "sin(angle * pi / 180)")
    assert "Note" not in capsys.readouterr().out


# ------------------------------------------------- the method line of an equation with one solution
@pytest.mark.parametrize("equation, answer", [("2**2 - k*2 + 6 = 0", 5.0), ("2*x + 1 = 7", 3.0)])
def test_an_equation_with_one_solution_names_no_companion_matrix(equation, answer, capsys):
    found = sdata.solve(equation)
    out = capsys.readouterr().out
    assert "all 1 solutions" not in out and "companion" not in out
    assert "exactly one solution; NumPy polyroots divides to find it, as R polyroot()" in out
    assert found.as_pandas().iloc[0, 0] == answer


def test_a_quadratic_keeps_its_method_line(capsys):
    sdata.solve("x**2 - 5*x + 6 = 0")
    assert "all 2 solutions of a polynomial of degree 2, from the eigenvalues of its companion matrix" in \
        capsys.readouterr().out


# ------------------------------------------------- the line of fit_line() with a minus
@pytest.mark.parametrize("groups", [None, "g"])
@pytest.mark.parametrize("volts, line", [([5.0, 10.1, 15.2], "volts = 5.10 * amperes - 0.100"),
                                         ([5.2, 10.3, 15.4], "volts = 5.10 * amperes + 0.100"),
                                         ([-1.0, -2.0, -3.0], "volts = -1.00 * amperes + 0"),
                                         ([-2.0, -3.0, -4.0], "volts = -1.00 * amperes - 1.00")])
def test_a_line_with_a_minus_reads_as_a_line(groups, volts, line, capsys):
    table = sdata.table({"g": ["a"] * 3, "amperes": [1.0, 2.0, 3.0], "volts": volts})
    table.fit_line(x="amperes", y="volts", for_each_group_in=groups)
    out = capsys.readouterr().out
    assert line in out and "+ -" not in out


# ------------------------------------------------- pandas' own kinds of columns with empty cells
@pytest.mark.parametrize("kind, values, shown", [
    ("Float64", [1.0, None, 3.0], ["1", "<NA>", "3"]),
    ("Float32", [1.0, None, -0.0], ["1", "<NA>", "0"]),
    ("Float64", [1.5, None, 3.0], ["1.5", "<NA>", "3.0"]),
    ("Int64", [1, None, 3], ["1", "<NA>", "3"]),
    ("boolean", [True, None, False], ["True", "<NA>", "False"]),
])
def test_a_table_shows_pandas_own_kinds_with_empty_cells(kind, values, shown, capsys):
    data = pd.DataFrame({"y": pd.array(values, dtype=kind), "g": ["a", "b", "a"]})
    table = sdata.table(data)
    capsys.readouterr()
    table.show()
    lines = capsys.readouterr().out.splitlines()
    assert [line.split()[1] for line in lines[1:4]] == shown
    assert [line.split()[1] for line in str(table).splitlines()[-3:]] == shown
    for cell in shown:
        assert f"<td>{cell.replace('<', '&lt;').replace('>', '&gt;')}</td>" in table._repr_html_()
    pd.testing.assert_frame_equal(table.as_pandas(), data)  # the table itself is as it was


# ------------------------------------------------- a grid from a formula needs NumPy only
@pytest.mark.parametrize("text, func", [
    ("row * column", lambda r, c: r * c), ("(row + 2*column)**2 / 2", lambda r, c: (r + 2 * c) ** 2 / 2),
    ("1/(row + column + 1)", lambda r, c: 1 / (r + c + 1)), ("sin(pi*row) + abs(row - column)",
                                                             lambda r, c: np.sin(np.pi * r) + abs(r - c)),
    ("row", lambda r, c: r + 0 * c), ("5", lambda r, c: 5 + 0 * r * c)])
def test_a_grid_from_a_formula_works_without_sympy(text, func, monkeypatch):
    import sys

    monkeypatch.setitem(sys.modules, "sympy", None)
    grid = sdata.number_grid(from_formula=text, rows=4, columns=3)
    np.testing.assert_array_equal(grid.as_numpy(), np.fromfunction(func, (4, 3)))
    with pytest.raises(sdata.SimplydataError, match="row and column only; it has k"):
        sdata.number_grid(from_formula="row * k", rows=2, columns=2)
    with pytest.raises(sdata.SimplydataError, match=r"use \*\* instead of \^"):
        sdata.number_grid(from_formula="row^2", rows=2, columns=2)


def test_a_grid_from_text_only_sympy_reads_works_as_before():
    pytest.importorskip("sympy")
    grid = sdata.number_grid(from_formula="row^2 + ln(column + 1)", rows=3, columns=2)
    np.testing.assert_allclose(grid.as_numpy(), np.fromfunction(lambda r, c: r ** 2 + np.log(c + 1), (3, 2)))


# ------------------------------------------------- polynomial: a fraction written as text
def test_a_polynomial_takes_fractions_written_as_text(capsys):
    sp = pytest.importorskip("sympy")
    x, third = sp.Symbol("x"), sp.Rational(1, 3)
    made = sdata.polynomial("from roots", roots=[2, "1/3"])
    assert made._expr == sp.expand((x - 2) * (x - third))
    assert capsys.readouterr().out.startswith("The polynomial with the roots 2, 1/3: x**2 - 7*x/3 + 2/3 ")
    assert sdata.polynomial("from roots", roots="1/3")._expr == x - third
    assert sdata.polynomial("from roots", roots=["sqrt(2)", "-sqrt(2)", 0.5])._expr == sp.expand(
        (x ** 2 - 2) * (x - sp.Rational(1, 2)))
    assert sdata.polynomial("from numbers", numbers=("1/3", 0, "-2/7"))._expr == x ** 2 / 3 - sp.Rational(2, 7)
    points = sdata.polynomial("through points", x=[0, "1/3"], y=["1/2", 1])
    assert points._expr == 3 * x / 2 + sp.Rational(1, 2)
    np.testing.assert_allclose(sdata.polynomial("from roots", roots=[2, "1/3"]).find_value_at(x=[0.0, 1.0, 5.0]).as_numpy(),
                               np.polyval(np.poly([2, 1 / 3]), [0.0, 1.0, 5.0]))


@pytest.mark.parametrize("roots, says", [(["a", 2], '"a" is not one'), (["1/0"], '"1/0" is not one'),
                                         (["sqrt(-1)"], "is not one"), (["1/3", None], "empty|numbers"),
                                         (["1/3 +"], "cannot be read")])
def test_a_polynomial_says_which_text_is_no_number(roots, says):
    pytest.importorskip("sympy")
    with pytest.raises(sdata.SimplydataError, match=says):
        sdata.polynomial("from roots", roots=roots)


def test_the_same_x_twice_as_text_and_number_stops():
    pytest.importorskip("sympy")
    with pytest.raises(sdata.SimplydataError, match="must all differ"):
        sdata.polynomial("through points", x=[0.5, "1/2"], y=[1, 2])


# ------------------------------------------------- solve: the letter in the bottom of a fraction
@pytest.mark.parametrize("equation, answer", [
    ("4.5/7.5 = 5.4/ec", 9), ("5/x = 2", 2.5), ("6/(x + 1) = 2", 2), ("3/(2*x) = 4/(x + 1)", 0.6),
    ("1/x + 1/3 = 1/2", 6), ("x/(x + 1) = 2/3", 2), ("1/(1/x) = 4", 4), ("-2/(3 - x) = 1/x", -3), ("1/x + 2/x = 6", 0.5),
    ("(x + 1)**2/x = x + 3", 1), ("0.3/x = 0.1", 3), ("1/(x - 0.3) = 1/0.1", 0.4)])
def test_solve_finds_the_one_solution_with_the_letter_in_a_bottom(equation, answer, capsys):
    capsys.readouterr()
    found = sdata.solve(equation).as_pandas()
    said = capsys.readouterr().out
    letter = found.columns[0]
    assert len(found) == 1 and found[letter][0] == pytest.approx(answer, rel=1e-14)
    assert abs(found["left minus right"][0]) < 1e-12
    assert "exactly one solution, and no bottom is 0 there" in said
    sp = pytest.importorskip("sympy")
    left, right = equation.split("=")
    exact = sp.solveset(sp.nsimplify(sp.sympify(left), rational=True) - sp.nsimplify(sp.sympify(right), rational=True),
                        sp.Symbol(letter), sp.S.Complexes)
    assert [float(v) for v in exact] == pytest.approx([answer])


@pytest.mark.parametrize("equation", [
    "1/(x - 2) = 3/(x - 2)",  # the straight line has its zero where the bottom is 0: no solution
    "1/(x - 0.1) = 3/(x - 0.1)", "x**2/x = 0", "1/(1/x) = 0", "5/x = 0", "1/x = 1/x", "x/x = 1", "(x - 2)/(x - 2) = x - 1",
    "x/(x - x) = 1", "1/(x*0) = 2", "0.3/x - 0.1/x - 0.2/x = 1",
    "2/x = x", "1/x + 1/(2*x) = 3", "5/x**2 = 2", "pi/x = 1", "sin(x)/x = 0.5", "1/x**0.5 = 2"])  # not a straight line
def test_solve_still_asks_where_to_look_when_it_cannot_be_sure(equation):
    with pytest.raises(sdata.SimplydataError, match=r"needs between=\[low, high\] or start="):
        sdata.solve(equation)


def test_solve_with_a_known_letter_in_the_fraction():
    found = sdata.solve("a/x = b", known={"a": 5.4, "b": 0.6}).as_pandas()
    assert found["x"][0] == pytest.approx(9, rel=1e-14)


# ------------------------------------------------- the list of names shown for an unknown fact is complete
def test_the_list_of_facts_has_every_name_that_works():
    import re

    from simplydata import _formula_algebra, _matrix_steps
    from simplydata.numbers import number_theory_words

    pytest.importorskip("sympy")
    numbers = sdata.number_list([12, 18])
    formula = sdata.formula("x**2 - 1")
    cases = [(numbers.find_number_fact, number_theory_words, {"written in base"}, True),
             (formula.find_fact, _formula_algebra, set(), True),
             (sdata.number_grid([[1, 2], [3, 4]]).find_fact, _matrix_steps, set(), False),
             (sdata.number_grid([[1, 2], [3, 4]], exactly=True).find_fact, _matrix_steps, set(), False)]
    for word, module, more, without_a_name in cases:
        every = set(module.FACTS) | set(module.FACT_SPELLINGS) | more
        for given in [("zzz",)] + ([()] if without_a_name else []):
            with pytest.raises(sdata.SimplydataError) as stop:
                word(*given)
            listed = re.findall(r'"([^"]+)"', re.split("You can use: |Names: ", str(stop.value))[1])
            assert set(listed) == every and len(listed) == len(every)
    with pytest.raises(sdata.SimplydataError, match='"gcd", "lcm"'):
        numbers.find_number_fact("zzz")
    assert numbers.find_number_fact("gcd") == 6 and numbers.find_number_fact("lcm") == 36


@pytest.mark.parametrize("numbers, shown", [
    ([1.99, 2.0], "1.995"), ([-1.99, -2.0], "-1.995"), ([900.99, 1.005], "450.998"), ([123456.78, 123456.78], "123456.78"),
    ([99999.99, 99999.99], "99999.99"),
    ([1.0, 3.0], "2"), ([1.65, 1.67], "1.66"), ([0.1 + 0.2, 1.7 + 4e-16], "1"), ([2.0, 2.000000001], "2")])
def test_an_average_that_is_not_whole_is_not_written_as_a_whole_number(numbers, shown, capsys):
    numbers_list = sdata.number_list(numbers)
    capsys.readouterr()
    answer = numbers_list.find_average()
    assert f"The average of the numbers is {shown} (2 numbers)" in capsys.readouterr().out
    assert answer == np.mean(numbers)  # the result keeps every digit
    table = sdata.table({"class": ["A", "A"], "marks": numbers})
    capsys.readouterr()
    table.find_average_of("marks")
    assert f'The average of "marks" is {shown} (2 values)' in capsys.readouterr().out
    made = table.find_average_of("marks", for_each_group_in="class")
    assert f'for each "class": A {shown}. ' in capsys.readouterr().out
    assert made.get_column("marks") == [np.mean(numbers)]
