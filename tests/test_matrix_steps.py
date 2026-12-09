"""Batch 29 (approved by Manish 2026-11-28, hand-over classes M1-M9): SymPy's matrix steps on grids.

find_staircase_form, do_row_step, do_column_step, find_fact, the new kinds of check_if_grid_is, the new test_method=
values of break_down, take_inverse(modulo=), add_rows and add_columns, on a grid of numbers and on an exact grid; the
grid words that now work on an exact grid; and the pointers of SymPy's matrix and distribution names. Every answer
is compared with SymPy (or NumPy and SciPy) doing the same directly; every word was missing before this batch, so
each test fails on the old code.
"""

from __future__ import annotations

import contextlib
import io

import numpy as np
import pytest
from scipy import linalg

import simplydata as sdata
from simplydata import _time_limit
from simplydata._errors import SimplydataError

pytestmark = pytest.mark.usefixtures("needs_sympy")


def _sp():
    import sympy as sp

    return sp


def _quiet(call, *args, **kwargs):
    with contextlib.redirect_stdout(io.StringIO()):
        return call(*args, **kwargs)


def _said(call, *args, **kwargs):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        found = call(*args, **kwargs)
    return found, out.getvalue()


def _exact(rows):
    return _quiet(sdata.number_grid, rows, exactly=True)


def _grid(rows):
    return sdata.number_grid(rows)


def _matrix(grid):
    return grid._matrix


A = [[1, 2, 3], [4, 5, 6], [7, 8, 10]]
IRIS = [[1.0, -0.11756978, 0.87175378, 0.81794113], [-0.11756978, 1.0, -0.4284401, -0.36612593],
        [0.87175378, -0.4284401, 1.0, 0.96286543], [0.81794113, -0.36612593, 0.96286543, 1.0]]


# ------------------------------------------------------------------------------------------------ M1 staircase
def test_staircase_form_is_sympy_echelon_form_and_rref():
    sp = _sp()
    rows = [[1, 2, 3], [4, 5, 6]]
    grid = _exact(rows)
    found, said = _said(grid.find_staircase_form)
    assert _matrix(found) == sp.Matrix(rows).echelon_form()
    assert "Pivot columns (where each step starts, counting from 0): 0, 1; the rank is 2" in said and "SymPy echelon_form" in said
    reduced = _quiet(grid.find_staircase_form, reduced=True)
    assert _matrix(reduced) == sp.Matrix(rows).rref()[0]
    assert _matrix(grid) == sp.Matrix(rows)  # nothing changes in the grid


def test_staircase_form_carries_a_right_side_as_rref_rhs():
    sp = _sp()
    found = _quiet(_exact(A).find_staircase_form, reduced=True, together_with=[1, "1/2", 0])
    form, right = sp.Matrix(A).rref_rhs(sp.Matrix([1, sp.Rational(1, 2), 0]))
    assert _matrix(found["staircase form"]) == form and _matrix(found["right side"]) == right
    with pytest.raises(SimplydataError, match="together_with= goes with reduced=True"):
        _quiet(_exact(A).find_staircase_form, together_with=[1, 2, 3])
    with pytest.raises(SimplydataError, match="one row for each row"):
        _quiet(_exact(A).find_staircase_form, reduced=True, together_with=[1, 2])


def test_staircase_form_on_numbers_uses_the_exact_fractions():
    sp = _sp()
    found = _quiet(_grid([[0.5, 1, 2], [1, 3, 1]]).find_staircase_form, reduced=True)
    expected = sp.Matrix([[sp.Rational(1, 2), 1, 2], [1, 3, 1]]).rref()[0]
    assert np.allclose(found.as_numpy(), np.array(expected.evalf().tolist(), dtype=float), rtol=0, atol=1e-15)
    with pytest.raises(SimplydataError, match="reduced= should be True or False"):
        _quiet(_grid(A).find_staircase_form, reduced="yes")


# ------------------------------------------------------------------------------------------------ M2 row steps
@pytest.mark.parametrize("step, options, sympy_call", [
    ("swap", {"rows": [0, 2]}, lambda m: m.elementary_row_op("n<->m", row1=0, row2=2)),
    ("multiply", {"row": 1, "by": "1/3"}, lambda m: m.elementary_row_op("n->kn", row=1, k=_sp().Rational(1, 3))),
    ("add", {"row": 2, "times": -2, "of_row": 0}, lambda m: m.elementary_row_op("n->n+km", row=2, k=-2, row2=0)),
    ("reorder", {"order": [1, 2, 0]}, lambda m: m.permute_rows([1, 2, 0])),
])
def test_row_steps_are_sympy_elementary_row_ops(step, options, sympy_call):
    sp = _sp()
    grid = _exact(A)
    _quiet(grid.do_row_step, step, **options)
    assert _matrix(grid) == sympy_call(sp.Matrix(A))
    _quiet(grid.undo)
    assert _matrix(grid) == sp.Matrix(A)


@pytest.mark.parametrize("step, options, sympy_call", [
    ("swap", {"columns": [0, 1]}, lambda m: m.elementary_col_op("n<->m", col1=0, col2=1)),
    ("multiply", {"column": 2, "by": 2}, lambda m: m.elementary_col_op("n->kn", col=2, k=2)),
    ("add", {"column": 0, "times": "1/2", "of_column": 2},
     lambda m: m.elementary_col_op("n->n+km", col=0, k=_sp().Rational(1, 2), col2=2)),
    ("reorder", {"order": [2, 0, 1]}, lambda m: m.permute_cols([2, 0, 1])),
])
def test_column_steps_are_sympy_elementary_col_ops(step, options, sympy_call):
    sp = _sp()
    grid = _exact(A)
    _quiet(grid.do_column_step, step, **options)
    assert _matrix(grid) == sympy_call(sp.Matrix(A))


@pytest.mark.parametrize("word, step, options, numpy_call", [
    ("do_row_step", "swap", {"rows": [0, 2]}, lambda g: g[[2, 1, 0]]),
    ("do_row_step", "multiply", {"row": 1, "by": 0.5}, lambda g: np.vstack([g[0], g[1] * 0.5, g[2]])),
    ("do_row_step", "add", {"row": 2, "times": -7, "of_row": 0}, lambda g: np.vstack([g[0], g[1], g[2] - 7 * g[0]])),
    ("do_row_step", "reorder", {"order": [2, 0, 1]}, lambda g: g[[2, 0, 1]]),
    ("do_column_step", "swap", {"columns": [1, 2]}, lambda g: g[:, [0, 2, 1]]),
    ("do_column_step", "add", {"column": 1, "times": 2, "of_column": 0},
     lambda g: np.column_stack([g[:, 0], g[:, 1] + 2 * g[:, 0], g[:, 2]])),
])
def test_steps_on_numbers_match_numpy(word, step, options, numpy_call):
    grid = _grid(A)
    _quiet(getattr(grid, word), step, **options)
    assert np.array_equal(grid.as_numpy(), numpy_call(np.array(A)))


@pytest.mark.parametrize("call, message", [
    (lambda g: g.do_row_step("swap", rows=[0, 0]), "two different rows"),
    (lambda g: g.do_row_step("swap", rows=[0, 3]), "row position, a whole number from 0 to 2"),
    (lambda g: g.do_row_step("swap", rows=[0, -4]), "row position, a whole number from 0 to 2"),
    (lambda g: g.do_row_step("multiply", row=0, by=0), "a number other than 0"),
    (lambda g: g.do_row_step("multiply", row=0), '"multiply" needs by='),
    (lambda g: g.do_row_step("add", row=0, times=2, of_row=0), "needs a row other than"),
    (lambda g: g.do_row_step("swap", rows=[0, 1], by=2), 'by= does not go with "swap"'),
    (lambda g: g.do_row_step("reorder", order=[0, 0, 1]), "every row position from 0 to 2 once"),
    (lambda g: g.do_row_step("flip"), 'does not know name="flip"'),
    (lambda g: g.do_column_step("add", column=0, times=2), '"add" needs of_column='),
])
def test_row_steps_give_plain_errors(call, message):
    for grid in (_exact(A), _grid(A)):
        with pytest.raises(SimplydataError, match=message):
            _quiet(call, grid)


# ------------------------------------------------------------------------------------------------ M3 facts
@pytest.mark.parametrize("name, options, sympy_call", [
    ("adjugate", {}, lambda m: m.adjugate()),
    ("cofactors", {}, lambda m: m.cofactor_matrix()),
    ("minor grid", {"row": 1, "column": 2}, lambda m: m.minor_submatrix(1, 2)),
    ("row space", {}, lambda m: _sp().Matrix.vstack(*m.rowspace())),
])
def test_grid_facts_are_sympy_matrix_methods(name, options, sympy_call):
    sp = _sp()
    found = _quiet(_exact(A).find_fact, name, **options)
    assert _matrix(found) == sympy_call(sp.Matrix(A))
    numbers = _quiet(_grid(A).find_fact, name, **options)
    assert np.allclose(numbers.as_numpy(), np.array(sympy_call(sp.Matrix(A)).tolist(), dtype=float))


def test_number_facts_and_the_characteristic_polynomial():
    sp = _sp()
    m = sp.Matrix(A)
    assert _quiet(_exact(A).find_fact, "cofactor", row=0, column=1).as_sympy() == m.cofactor(0, 1) == 2
    assert _quiet(_exact(A).find_fact, "minor", row=0, column=1).as_sympy() == m.minor(0, 1) == -2
    assert _quiet(_grid(A).find_fact, "minor", row=0, column=1) == -2.0
    x = sp.Symbol("x")
    assert _quiet(_exact(A).find_fact, "characteristic polynomial").as_sympy() == m.charpoly(x).as_expr()
    # a grid with an x of its own gets the next letter, t
    letters = _exact([["x", 1], [0, 2]])
    t = sp.Symbol("t")
    assert _quiet(letters.find_fact, "characteristic polynomial").as_sympy() == \
        sp.Matrix([[x, 1], [0, 2]]).charpoly(t).as_expr()


def test_left_eigenvectors_unit_length_and_jacobian():
    sp = _sp()
    rows = [[1, 2], [3, 4]]
    table = _quiet(_exact(rows).find_fact, "left eigenvectors")
    expected = sp.Matrix(rows).left_eigenvects()
    assert table.count_rows() == sum(len(v) for _, _, v in expected)
    assert sorted(table.get_column("eigenvalue").as_numpy().tolist()) == pytest.approx(
        sorted(float(value) for value, _, _ in expected))
    unit = _quiet(_exact([[3], [4]]).find_fact, "unit length")
    assert _matrix(unit) == sp.Matrix([3, 4]).normalized()
    x, y = sp.symbols("x y")
    jac = _quiet(_exact([["x*y"], ["x + y"]]).find_fact, "jacobian", letters=["y", "x"])
    assert _matrix(jac) == sp.Matrix([x * y, x + y]).jacobian([y, x])


@pytest.mark.parametrize("call, message", [
    (lambda: _exact(A).find_fact("minor"), '"minor" needs row= and column='),
    (lambda: _exact(A).find_fact("adjugate", row=0), "row= and column= go with"),
    (lambda: _exact([[1, 2, 3]]).find_fact("adjugate"), "needs a square grid"),
    (lambda: _exact(A).find_fact("unit length"), "scales a list"),
    (lambda: _exact([[0], [0]]).find_fact("unit length"), "length 0"),
    (lambda: _grid(A).find_fact("jacobian"), "works on formulas with letters"),
    (lambda: _exact(A).find_fact("jacobian"), "a column of formulas"),
    (lambda: _exact(A).find_fact("kernel"), 'does not know name="kernel"'),
    (lambda: _exact(A).find_fact("adjugate", letters=["x"]), 'letters= goes with "jacobian"'),
])
def test_grid_facts_give_plain_errors(call, message):
    with pytest.raises(SimplydataError, match=message):
        _quiet(call)


# ------------------------------------------------------------------------------------------------ M4 kinds
KIND_GRIDS = {
    "positive definite": [[2, 1], [1, 2]], "positive semidefinite": [[1, 1], [1, 1]],
    "negative definite": [[-2, 1], [1, -2]], "negative semidefinite": [[-1, -1], [-1, -1]],
    "mixed signs": [[1, 2], [2, 1]], "diagonalizable": [[2, 0], [1, 3]], "power becomes zero": [[0, 1], [0, 0]],
    "anti-symmetric": [[0, 2], [-2, 0]], "square": [[1, 2], [3, 4]], "all zeros": [[0, 0], [0, 0]],
    "identity": [[1, 0], [0, 1]], "almost upper triangle": [[1, 2, 3], [4, 5, 6], [0, 7, 8]],
    "almost lower triangle": [[1, 2, 0], [4, 5, 6], [7, 8, 9]], "strongly diagonally dominant": [[3, 1], [1, 3]],
    "weakly diagonally dominant": [[2, 2], [1, 3]], "staircase form": [[1, 2, 3], [0, 0, 4]],
}
NOT_GRIDS = {"positive definite": [[1, 2], [2, 1]], "power becomes zero": [[1, 1], [0, 1]],
             "diagonalizable": [[1, 1], [0, 1]],
             "strongly diagonally dominant": [[2, 2], [1, 3]], "staircase form": [[0, 1], [1, 0]],
             "identity": [[1, 0], [0, 2]], "almost upper triangle": [[1, 2, 3], [4, 5, 6], [7, 8, 9]]}
SYMPY_NAMES = {"positive definite": "is_positive_definite", "positive semidefinite": "is_positive_semidefinite",
               "negative definite": "is_negative_definite", "negative semidefinite": "is_negative_semidefinite",
               "mixed signs": "is_indefinite", "diagonalizable": "is_diagonalizable()",
               "power becomes zero": "is_nilpotent()",
               "anti-symmetric": "is_anti_symmetric()", "square": "is_square", "all zeros": "is_zero_matrix",
               "identity": "is_Identity", "almost upper triangle": "is_upper_hessenberg",
               "almost lower triangle": "is_lower_hessenberg",
               "strongly diagonally dominant": "is_strongly_diagonally_dominant",
               "weakly diagonally dominant": "is_weakly_diagonally_dominant", "staircase form": "is_echelon",
               "with letters": "is_symbolic()"}


def _sympy_answer(rows, kind):
    sp = _sp()
    name = SYMPY_NAMES[kind]
    value = getattr(sp.Matrix(rows), name.rstrip("()"))
    return bool(value() if name.endswith("()") else value)


@pytest.mark.parametrize("kind", list(KIND_GRIDS))
def test_each_new_kind_is_sympys_answer_on_an_exact_grid_and_on_numbers(kind):
    for rows in [KIND_GRIDS[kind]] + ([NOT_GRIDS[kind]] if kind in NOT_GRIDS else []):
        expected = _sympy_answer(rows, kind)
        assert _quiet(_exact(rows).check_if_grid_is, kind) is expected, (kind, rows)
        assert _quiet(_grid(rows).check_if_grid_is, kind) is expected, (kind, rows)
    assert _sympy_answer(KIND_GRIDS[kind], kind) is True


def test_with_letters_and_kinds_that_need_a_square_grid():
    assert _quiet(_exact([["a", 1], [0, 1]]).check_if_grid_is, "with letters") is True
    assert _quiet(_grid([[1, 2], [0, 1]]).check_if_grid_is, "with letters") is False
    found, said = _said(_grid([[1, 2, 3], [4, 5, 6]]).check_if_grid_is, "positive definite")
    assert found is False and "is square, and this one is 2 x 3" in said
    assert _sp().Matrix([[1, 2, 3], [4, 5, 6]]).is_positive_definite is False


def test_indefinite_on_real_data_where_sympy_alone_cannot_tell():
    sp = _sp()
    from simplydata._formula import exact_number

    matrix = sp.Matrix([[exact_number(sp, v) for v in row] for row in IRIS])
    assert matrix.is_indefinite is None  # SymPy's own call leaves it open; its definition settles it
    expected = not matrix.is_positive_semidefinite and not matrix.is_negative_semidefinite
    assert _quiet(_grid(IRIS).check_if_grid_is, "mixed signs") is expected is False
    assert _quiet(_grid(IRIS).check_if_grid_is, "positive definite") is True


def test_nonsymmetric_definite_kinds_use_the_symmetric_part_as_sympy():
    for rows in ([[1, 5], [-5, -1]], [[1, 4], [0, -1]], [[2, 3], [-3, 2]]):
        for kind in ("positive definite", "mixed signs", "positive semidefinite"):
            assert _quiet(_grid(rows).check_if_grid_is, kind) is _sympy_answer(rows, kind), (rows, kind)


def test_kind_errors_on_an_exact_grid():
    with pytest.raises(SimplydataError, match="depends on the letters"):
        _quiet(_exact([["a", 1], [1, "a"]]).check_if_grid_is, "positive definite")
    with pytest.raises(SimplydataError, match="an exact grid is checked exactly"):
        _quiet(_exact([[1, 0], [0, 1]]).check_if_grid_is, "identity", within=0.1)
    with pytest.raises(SimplydataError, match='within= goes with "symmetric", "hermitian" and the definite kinds'):
        _quiet(_grid([[1, 0], [0, 1]]).check_if_grid_is, "identity", within=0.1)  # within= of the definite kinds only
    with pytest.raises(SimplydataError, match="banded"):
        _quiet(_exact([[1, 0], [0, 1]]).check_if_grid_is, "banded")


def test_old_kinds_on_an_exact_grid_are_sympys():
    assert _quiet(_exact([[1, "a"], ["a", 2]]).check_if_grid_is, "symmetric") is True
    assert _quiet(_exact([[1, 2], [0, 3]]).check_if_grid_is, "upper triangle") is True
    assert _quiet(_exact([[1, 2], [0, 3]]).check_if_grid_is, "lower triangle") is False


# ------------------------------------------------------------------------------------------------ M5 break_down
def test_exact_break_down_is_sympys_decomposition():
    sp = _sp()
    rows = [[2, 0], [1, 3]]
    parts = _quiet(_exact(rows).break_down, test_method="diagonal form")
    p, d = sp.Matrix(rows).diagonalize()
    assert _matrix(parts["P"]) == p and _matrix(parts["D"]) == d
    parts = _quiet(_exact(A).break_down, test_method="rank")
    c, f = sp.Matrix(A).rank_decomposition()
    assert _matrix(parts["C"]) == c and _matrix(parts["F"]) == f
    parts = _quiet(_exact([[3, 1], [1, 4]]).break_down, test_method="two diagonals")
    u, b, vt = sp.Matrix([[3, 1], [1, 4]]).bidiagonal_decomposition()
    for mine, theirs in ((parts["U"], u), (parts["B"], b), (parts["Vt"], vt)):
        assert sp.simplify(_matrix(mine) - theirs) == sp.zeros(2, 2)
    assert _matrix(parts["B"])[1, 0] == 0  # simplified: the cell below the band is 0
    with pytest.raises(SimplydataError, match="not diagonalizable"):
        _quiet(_exact([[1, 1], [0, 1]]).break_down, test_method="diagonal form")
    with pytest.raises(SimplydataError, match="needs test_method="):
        _quiet(_exact(A).break_down)
    with pytest.raises(SimplydataError, match="works in decimals"):
        _quiet(_exact(A).break_down, test_method="svd")


def test_break_down_on_numbers_new_values():
    sp = _sp()
    values = np.array([[4, 1, 0], [1, 3, 1], [0, 1, 2]], dtype=float)
    parts = _quiet(_grid(values).break_down, test_method="diagonal form")
    w, v = linalg.eig(values)
    assert np.allclose(parts["D"].as_numpy(), np.diag(w.real)) and np.allclose(parts["P"].as_numpy(), v.real)
    p, d = parts["P"].as_numpy(), parts["D"].as_numpy()
    assert np.allclose(p @ d @ np.linalg.inv(p), values)
    parts = _quiet(_grid(A).break_down, test_method="rank")
    c, f = sp.Matrix(A).rank_decomposition()
    assert np.array_equal(parts["C"].as_numpy(), np.array(c.tolist(), dtype=float))
    parts = _quiet(_grid(IRIS).break_down, test_method="two diagonals")
    u, b, vt = (parts[k].as_numpy() for k in ("U", "B", "Vt"))
    assert np.allclose(u @ b @ vt, IRIS, rtol=0, atol=1e-14)
    assert np.array_equal(b, np.triu(np.tril(b, 1)))
    theirs = sp.Matrix(IRIS).bidiagonal_decomposition()[1]
    assert np.allclose(b, np.array(theirs.evalf().tolist(), dtype=float), rtol=0, atol=1e-14)
    with pytest.raises(SimplydataError, match="complex eigenvalues"):
        _quiet(_grid([[0, -1], [1, 0]]).break_down, test_method="diagonal form")
    with pytest.raises(SimplydataError, match="not diagonalizable"):
        _quiet(_grid([[1, 1], [0, 1]]).break_down, test_method="diagonal form")


# ------------------------------------------------------------------------------------------------ M6 inverse modulo
def test_inverse_modulo_is_sympy_inv_mod():
    sp = _sp()
    expected = sp.Matrix([[3, 3], [2, 5]]).inv_mod(26)
    exact = _exact([[3, 3], [2, 5]])
    _quiet(exact.take_inverse, modulo=26)
    assert _matrix(exact) == expected
    numbers = _grid([[3, 3], [2, 5]])
    _quiet(numbers.take_inverse, modulo=26)
    assert numbers.as_numpy().tolist() == expected.tolist()
    assert ((np.array([[3, 3], [2, 5]]) @ numbers.as_numpy()) % 26).tolist() == [[1, 0], [0, 1]]
    with pytest.raises(SimplydataError, match="no inverse modulo 26"):
        _quiet(_grid([[2, 0], [0, 1]]).take_inverse, modulo=26)
    with pytest.raises(SimplydataError, match="whole numbers in every cell"):
        _quiet(_grid([[0.5, 0], [0, 1]]).take_inverse, modulo=7)
    with pytest.raises(SimplydataError, match="whole number of 2 or more"):
        _quiet(_exact([[3, 3], [2, 5]]).take_inverse, modulo=1)
    with pytest.raises(SimplydataError, match="modulo= works on its own"):
        _quiet(_grid([[3, 3], [2, 5]]).take_inverse, modulo=26, exactly=True)
    plain = _exact([[2, 1], [1, 2]])
    _quiet(plain.take_inverse)
    assert _matrix(plain) == sp.Matrix([[2, 1], [1, 2]]).inv()


# ------------------------------------------------------------------------------------------------ M7 exact grid words
def test_grid_words_on_an_exact_grid_match_sympy():
    sp = _sp()
    m = sp.Matrix(A)
    grid = _exact(A)
    _quiet(grid.remove_rows_by_position, 1)
    expected = m.copy()
    expected.row_del(1)
    assert _matrix(grid) == expected
    _quiet(grid.undo)
    _quiet(grid.remove_columns_by_position, [0, 2])
    assert _matrix(grid) == m.extract([0, 1, 2], [1])
    _quiet(grid.undo)
    _quiet(grid.keep_rows_by_position, [2, 0])
    assert _matrix(grid) == m.extract([2, 0], [0, 1, 2])
    _quiet(grid.undo)
    _quiet(grid.keep_columns_by_position, 1, to=2)
    assert _matrix(grid) == m.extract([0, 1, 2], [1, 2])
    _quiet(grid.undo)
    _quiet(grid.rotate, by_degrees=90)
    assert _matrix(grid) == m.rot90(-1)
    assert np.array_equal(np.array(_matrix(grid).tolist(), dtype=int), np.rot90(np.array(A)))  # anticlockwise
    _quiet(grid.undo)
    _quiet(grid.replace_part, "diagonal", with_value="a")
    a = sp.Symbol("a")
    assert [_matrix(grid)[i, i] for i in range(3)] == [a, a, a] and _matrix(grid)[0, 1] == 2
    _quiet(grid.undo)
    _quiet(grid.add, "1/2")
    assert _matrix(grid) == m.add(sp.ones(3, 3) * sp.Rational(1, 2))
    _quiet(grid.undo)
    product = _quiet(grid.multiply_as_matrix_by, [[1, 0], [0, 1], [1, 1]])
    assert _matrix(product) == m.multiply(sp.Matrix([[1, 0], [0, 1], [1, 1]]))
    left = _quiet(grid.multiply_as_matrix_by, [[1, 1, 0]], from_the_left=True)
    assert _matrix(left) == m.rmultiply(sp.Matrix([[1, 1, 0]]))
    assert _quiet(grid.check_if_same_as, _grid(A)) is True
    assert _quiet(grid.check_if_same_as, [[1, 2, 3], [4, 5, 6], [7, 8, 9]]) is False


def test_matrix_functions_on_an_exact_grid():
    sp = _sp()
    a, x = sp.Symbol("a"), sp.Symbol("x")
    m = sp.Matrix([[1, a], [0, 1]])
    grid = _exact([[1, "a"], [0, 1]])
    _quiet(grid.take_matrix_function, "power", power=3)
    assert _matrix(grid) == m.pow(3)
    _quiet(grid.undo)
    _quiet(grid.take_matrix_function, "exp")
    assert sp.simplify(_matrix(grid) - m.analytic_func(sp.exp(x), x)) == sp.zeros(2, 2)
    assert sp.simplify(_matrix(grid) - m.exp()) == sp.zeros(2, 2)
    _quiet(grid.undo)
    _quiet(grid.take_matrix_function, "1 / (1 + x)")
    assert sp.simplify(_matrix(grid) - m.analytic_func(1 / (1 + x), x)) == sp.zeros(2, 2)
    with pytest.raises(SimplydataError, match="an exact grid takes the analytic functions"):
        _quiet(_exact([[1, 0], [0, 2]]).take_matrix_function, "sign")


def test_blocks_of_exact_grids_are_sympy_hstack_and_vstack():
    sp = _sp()
    first = _exact([[1, "a"], [0, 1]])
    found = _quiet(sdata.number_grid, kind="blocks", of=[[first, [[5], [6]]], [[[7, 8]], [[9]]]])
    a = sp.Symbol("a")
    left = sp.Matrix.hstack(sp.Matrix([[1, a], [0, 1]]), sp.Matrix([5, 6]))
    assert _matrix(found) == sp.Matrix.vstack(left, sp.Matrix([[7, 8, 9]]))
    with pytest.raises(SimplydataError, match="do not fit together"):
        _quiet(sdata.number_grid, kind="blocks", of=[[first, [[5]]]])


def test_exact_grid_words_refuse_what_they_cannot_do():
    with pytest.raises(SimplydataError, match="whole quarter turns"):
        _quiet(_exact(A).rotate, by_degrees=45)
    with pytest.raises(SimplydataError, match="compared exactly"):
        _quiet(_exact(A).check_if_same_as, _exact(A), within=0.1)
    with pytest.raises(SimplydataError, match="That would remove every row"):
        _quiet(_exact(A).remove_rows_by_position, 0, to=2)


# ------------------------------------------------------------------------------------------------ M8 add rows
def test_add_rows_and_columns_on_numbers_are_numpy_insert():
    grid = _grid([[1, 2], [5, 6]])
    _quiet(grid.add_rows, [[3, 4]], before_row=1)
    assert grid.as_numpy().tolist() == np.insert(np.array([[1, 2], [5, 6]]), 1, [3, 4], axis=0).tolist()
    _quiet(grid.add_columns, [[9, 9, 9]], before_column=0)
    assert grid.as_numpy().tolist() == [[9, 1, 2], [9, 3, 4], [9, 5, 6]]
    _quiet(grid.add_rows, [0.5, 0.25, 1])
    assert grid.as_numpy()[-1].tolist() == [0.5, 0.25, 1.0]  # whole numbers become decimals, never cut
    _quiet(grid.add_columns, [[1, 2, 3, 4], [5, 6, 7, 8]])
    assert grid.as_numpy()[:, -2:].tolist() == [[1, 5], [2, 6], [3, 7], [4, 8]]
    with pytest.raises(SimplydataError, match="Each new row needs 5 cells"):
        _quiet(grid.add_rows, [[1, 2]])
    with pytest.raises(SimplydataError, match="before_row= needs a row position from 0 to 3"):
        _quiet(grid.add_rows, [[1, 2, 3, 4, 5]], before_row=9)


def test_add_rows_and_columns_on_an_exact_grid_are_sympy_row_and_col_insert():
    sp = _sp()
    grid = _exact([[1, 2], [5, 6]])
    _quiet(grid.add_rows, [[3, "a"]], before_row=1)
    expected = sp.Matrix([[1, 2], [5, 6]]).row_insert(1, sp.Matrix([[3, sp.Symbol("a")]]))
    assert _matrix(grid) == expected
    _quiet(grid.add_columns, [[9, 9, 9]])
    assert _matrix(grid) == expected.col_insert(2, sp.Matrix([9, 9, 9]))


# ------------------------------------------------------------------------------------------------ the time limit
def test_the_new_exact_words_go_through_the_time_limit(monkeypatch):
    seen = []
    real = _time_limit.run_with_time_limit

    def watch(call, *values, **named):
        seen.append(getattr(call, "__name__", str(call)))
        return real(call, *values, **named)

    monkeypatch.setattr(_time_limit, "run_with_time_limit", watch)
    grid = _exact(A)
    _quiet(grid.find_staircase_form, reduced=True)
    _quiet(grid.find_fact, "adjugate")
    _quiet(grid.check_if_grid_is, "power becomes zero")
    _quiet(grid.do_row_step, "swap", rows=[0, 1])
    assert {"rref", "adjugate", "elementary_row_op"} <= set(seen) and len(seen) >= 4


# ------------------------------------------------------------------------------------------------ M9 and pointers
COVERS = {
    "find_staircase_form": "echelon_form rref rref_rhs",
    "do_row_step": "elementary_row_op permute permuteBkwd permuteFwd permute_rows row_add row_mult row_op row_swap "
                   "zip_row_op",
    "do_column_step": "col_op col_swap elementary_col_op permute_cols",
    "find_fact": "adjugate berkowitz berkowitz_charpoly berkowitz_minors charpoly cofactor cofactorMatrix "
                 "cofactor_matrix jacobian left_eigenvects minor minorEntry minorMatrix minor_submatrix normalized "
                 "rowspace",
    "check_if_grid_is": "is_Identity is_anti_symmetric is_diagonalizable is_echelon is_indefinite "
                        "is_lower_hessenberg is_negative_definite is_negative_semidefinite is_nilpotent "
                        "is_positive_definite is_positive_semidefinite is_square is_strongly_diagonally_dominant "
                        "is_symbolic is_upper_hessenberg is_weakly_diagonally_dominant is_zero is_zero_matrix",
    "break_down": "bidiagonal_decomposition bidiagonalize diagonalize rank_decomposition",
    "take_inverse": "inv_mod",
    "add_rows": "row_insert", "add_columns": "col_insert",
}
M7 = {"add": "add", "take_matrix_function": "analytic_func pow", "remove_columns_by_position": "col_del",
      "remove_rows_by_position": "row_del", "number_grid": "col_join row_join hstack vstack irregular",
      "replace_part": "copyin_list copyin_matrix", "check_if_same_as": "equals",
      "keep_rows_by_position": "extract", "rotate": "rot90", "multiply_as_matrix_by": "rmultiply"}


@pytest.mark.parametrize("word, names", list(COVERS.items()) + list(M7.items()))
def test_every_sympy_matrix_name_of_batch_29_points_to_its_word(word, names, capsys):
    from simplydata._other_names import OTHER_NAMES

    for name in names.split():
        text = OTHER_NAMES["matrix"][name]
        assert f".{word}(" in text, (name, text)
        assert "as_sympy() hands" not in text, (name, text)
        sdata.help(f"sympy.Matrix.{name}")
        assert f".{word}(" in capsys.readouterr().out, name


@pytest.mark.parametrize("name, word", [
    ("Wald", 'distribution("inverse gaussian"'), ("BoundedPareto", 'distribution("truncated pareto"'),
    ("MultivariateBeta", 'distribution("dirichlet"'), ("MatrixNormal", 'distribution("matrix normal"'),
    ("MatrixStudentT", 'distribution("matrix t"'), ("Coin", 'distribution("bernoulli"'),
    ("Die", 'distribution("whole number uniform"'),
])
def test_sympy_distributions_point_to_the_same_distribution(name, word, capsys):
    from simplydata._other_names import OTHER_NAMES

    assert word in OTHER_NAMES["sympystats"][name]
    sdata.help(f"sympy.stats.{name}")
    out = capsys.readouterr().out
    assert word in out and 'distribution("wald"' not in out, out


def test_the_pointed_distributions_mean_the_same_as_sympys():
    """The parameters the pointers name give the same density (or chances) as SymPy's distribution."""
    sp = _sp()
    from sympy import stats

    def density(name, x, **given):
        made = _quiet(sdata.distribution, name, **given)
        return _quiet(made.find_chance_that_value if made.is_discrete else made.find_density_at, x)

    assert density("inverse gaussian", 1.7, average=2, shape=3) == pytest.approx(
        float(stats.density(stats.Wald("W", 2, 3))(1.7)), rel=1e-12)
    assert density("truncated pareto", 3, shape=2.5, scale=1.5, upper_end=6) == pytest.approx(
        float(stats.density(stats.BoundedPareto("B", 2.5, 1.5, 6))(3)), rel=1e-12)
    for x in (1, 4, 6):
        assert density("whole number uniform", x, lowest=1, highest=6) == pytest.approx(
            float(stats.density(stats.Die("D", 6)).dict[x]), rel=1e-12)
    assert density("bernoulli", 1, chance=1 / 3) == pytest.approx(
        float(stats.density(stats.Coin("C", sp.Rational(1, 3))).dict[sp.Symbol("H")]), rel=1e-12)
    from scipy import stats as scipy_stats
    from sympy.stats.joint_rv_types import MultivariateBeta

    assert scipy_stats.dirichlet([2, 3, 5]).pdf([0.2, 0.3, 0.5]) == pytest.approx(
        float(stats.density(MultivariateBeta("M", [2, 3, 5]))(0.2, 0.3, 0.5)), rel=1e-12)
    point = sp.Matrix([[sp.Rational(1, 2), 1]])
    normal = stats.MatrixNormal("N", [[1, 2]], [[2]], [[1, 0], [0, 3]])
    assert scipy_stats.matrix_normal(mean=[[1, 2]], rowcov=[[2]], colcov=[[1, 0], [0, 3]]).pdf([[0.5, 1]]) == \
        pytest.approx(float(sp.N(stats.density(normal)(point).doit())), rel=1e-12)
    # SymPy's MatrixStudentT(nu, M, Omega, Sigma): Omega spreads the columns and Sigma the rows
    student = stats.MatrixStudentT("T", 5, [[0, 0], [0, 0]], [[2, 1], [1, 2]], [[1, 0.5], [0.5, 3]])
    y = sp.Matrix([[sp.Rational(1, 2), 1], [-1, sp.Rational(1, 3)]])
    theirs = scipy_stats.matrix_t(mean=np.zeros((2, 2)), row_spread=[[1, 0.5], [0.5, 3]],
                                  col_spread=[[2, 1], [1, 2]], df=5)
    assert theirs.pdf(np.array(y.tolist(), dtype=float)) == pytest.approx(
        float(sp.N(stats.density(student)(y).doit())), rel=1e-10)


def test_noncentral_chi_is_not_the_noncentral_chi_square():
    """SymPy's ChiNoncentral is the noncentral chi distribution (its square is the noncentral chi-square), so it keeps
    its hand-over instead of a pointer to "noncentral chi-square"."""
    from scipy import stats as scipy_stats
    from sympy import stats

    from simplydata._other_names import OTHER_NAMES

    chi = float(stats.density(stats.ChiNoncentral("C", 3, 2))(1.5).evalf())
    assert chi != pytest.approx(scipy_stats.ncx2(3, 4).pdf(1.5), rel=1e-3)
    assert chi == pytest.approx(scipy_stats.ncx2(3, 4).pdf(1.5 ** 2) * 2 * 1.5, rel=1e-12)
    assert 'distribution("noncentral chi-square"' not in OTHER_NAMES["sympystats"]["ChiNoncentral"]


# ------------------------------------------------------------------------------------------------ review of batch 29
# (independent review, 2026-11-28): plain names for the kinds, honest answers on decimals, plain errors
@pytest.mark.parametrize("old, new, rows", [
    ("indefinite", "mixed signs", [[1, 2], [2, 1]]), ("nilpotent", "power becomes zero", [[0, 1], [0, 0]]),
    ("upper hessenberg", "almost upper triangle", [[1, 2, 3], [4, 5, 6], [0, 7, 8]]),
    ("lower hessenberg", "almost lower triangle", [[1, 2, 0], [4, 5, 6], [7, 8, 9]]),
    ("row echelon form", "staircase form", [[1, 2, 3], [0, 0, 4]]),
    ("skew-symmetric", "anti-symmetric", [[0, 2], [-2, 0]]), ("skew symmetric", "anti-symmetric", [[0, 2], [-2, 0]]),
])
def test_the_textbook_names_of_the_kinds_still_work(old, new, rows):
    for grid in (_exact(rows), _grid(rows)):
        found, said = _said(grid.check_if_grid_is, old)
        assert found is True and found is _quiet(grid.check_if_grid_is, new)


def test_two_diagonals_is_the_bidiagonal_form_and_its_old_name_works():
    found = _quiet(_grid(IRIS).break_down, test_method="two diagonals")["B"].as_numpy()
    again = _quiet(_grid(IRIS).break_down, test_method="bidiagonal")["B"].as_numpy()
    assert np.array_equal(found, again)
    exact = _quiet(_exact([[3, 1], [1, 4]]).break_down, test_method="bidiagonal")
    assert set(exact.keys()) == {"U", "B", "Vt"}


def test_a_near_miss_of_skew_symmetric_never_suggests_symmetric():
    with pytest.raises(SimplydataError) as info:
        _quiet(_grid([[0, 1], [-1, 0]]).check_if_grid_is, "skew-symetric")
    assert 'kind="anti-symmetric"' in str(info.value) and 'kind="symmetric"' not in str(info.value)


def test_hessenberg_alone_asks_which():
    for grid in (_grid(A), _exact(A)):
        with pytest.raises(SimplydataError, match='say which: "almost upper triangle"'):
            _quiet(grid.check_if_grid_is, "hessenberg")


@pytest.mark.parametrize("seed", range(6))
def test_definite_kinds_on_decimals_count_rounding_eigenvalues_as_zero(seed):
    """Correlations of a, b and a + b: one eigenvalue is 0 in theory and about 1e-17 in decimals. The answer must not
    depend on the rounding (exact fractions of the decimals flipped it from seed to seed)."""
    rng = np.random.default_rng(seed)
    a, b = rng.normal(size=50), rng.normal(size=50)
    corr = np.corrcoef(np.vstack([a, b, a + b])).tolist()
    grid = _grid(corr)
    found, said = _said(grid.check_if_grid_is, "positive semidefinite")
    assert found is True and "counts as 0" in said and "SciPy linalg.eigvalsh" in said
    assert _quiet(grid.check_if_grid_is, "positive definite") is False
    assert _quiet(grid.check_if_grid_is, "mixed signs") is False
    smallest = min(abs(np.linalg.eigvalsh(np.array(corr))))
    assert smallest < 1e-14  # the eigenvalue really is rounding-sized
    assert _quiet(grid.check_if_grid_is, "positive definite", within=0) is (bool(np.all(np.linalg.eigvalsh(
        np.array(corr)) > 0)))  # within= sets the tolerance


def test_staircase_on_decimals_says_when_a_step_is_rounding_sized():
    """0.1 * 3 is 0.30000000000000004 in decimals, so the second row is not exactly 0.1 times the first: the exact
    fractions keep a step of 4.4e-17 in column 1 (counting from 0), and the note says it may be rounding."""
    found, said = _said(_grid([[1, 3], [0.1, 0.1 * 3]]).find_staircase_form)
    assert "Note: the step in column 1 starts with only 4.44e-17" in said
    assert 0 < found.as_numpy()[1, 1] < 1e-16  # kept by the exact fractions, said in the note
    clean, said = _said(_grid([[1, 3], [2, 7]]).find_staircase_form)
    assert "Note:" not in said


@pytest.mark.parametrize("rows, function, power", [
    ([[1, 1], [1, 1]], "power", -1), ([[0, 1], [0, 0]], "power", "1/2"), ([[0, 1], [0, 0]], "log", None),
    ([[0, 0], [0, 1]], "log", None),
])
def test_matrix_functions_without_an_answer_give_plain_errors(rows, function, power):
    with pytest.raises(SimplydataError, match="take_matrix_function"):
        _quiet(_exact(rows).take_matrix_function, function, power=power)


def test_size_limits_on_numbers_do_not_mention_exactly():
    big = _grid(np.arange(169.0).reshape(13, 13).tolist())
    for call in (lambda: big.find_staircase_form(), lambda: big.find_fact("adjugate"),
                 lambda: big.check_if_grid_is("diagonalizable"), lambda: big.break_down(test_method="rank")):
        with pytest.raises(SimplydataError) as info:
            _quiet(call)
        assert "exactly=True" not in str(info.value) and "up to 12 rows and 12 columns" in str(info.value)


def test_long_fractions_from_decimals_suggest_rounding():
    from simplydata._matrix_steps import on_decimals

    with pytest.raises(SimplydataError, match="round the numbers first"):
        with on_decimals():
            raise SimplydataError("grid.find_fact() gives a number of 1,200 digits; exact answers may have up to 1000 "
                                  "digits. Use smaller numbers.")


def test_inverse_modulo_too_big_for_a_grid_of_numbers_is_a_plain_error():
    with pytest.raises(SimplydataError, match="up to 2\*\*63 - 1"):
        _quiet(_grid([[3, 3], [2, 5]]).take_inverse, modulo=2**89 - 1)
    exact = _exact([[3, 3], [2, 5]])
    _quiet(exact.take_inverse, modulo=2**89 - 1)
    assert _matrix(exact) == _sp().Matrix([[3, 3], [2, 5]]).inv_mod(2**89 - 1)


def test_pointers_of_custom_row_functions_and_blocks_hand_over_the_rest():
    from simplydata._other_names import OTHER_NAMES

    for name in ("zip_row_op", "row_op", "copyin_list", "copyin_matrix"):
        text = OTHER_NAMES["matrix"][name]
        assert "left to SymPy" in text and "as_sympy()" in text, (name, text)


def test_exact_and_number_grids_agree_on_a_list():
    for grid in (_grid([[1, 2]]), _exact([[1, 2]])):
        assert _quiet(grid.check_if_same_as, [1, 2]) is False
        assert _quiet(grid.check_if_same_as, [[1, 2]]) is True
