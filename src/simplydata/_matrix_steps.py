"""Batch 29 (approved by Manish 2026-11-28, hand-over classes M1-M8): SymPy's matrix steps on grids.

grid.find_staircase_form (the row echelon form: SymPy echelon_form, rref, rref_rhs), grid.do_row_step and
grid.do_column_step (the elementary row and column operations: SymPy elementary_row_op, elementary_col_op,
permute_rows, permute_cols), grid.find_fact (adjugate, cofactors, minors, the characteristic polynomial, the row
space, left eigenvectors, the Jacobian and a list of length 1: SymPy adjugate, cofactor_matrix, cofactor, minor,
minor_submatrix, charpoly, rowspace, left_eigenvects, jacobian, normalized), the new kinds of grid.check_if_grid_is
(SymPy is_positive_definite ... is_symbolic), the new test_method= values of grid.break_down (SymPy diagonalize,
rank_decomposition, bidiagonal_decomposition), grid.take_inverse(modulo=) (SymPy inv_mod), grid.add_rows and
grid.add_columns (SymPy row_insert, col_insert), and the grid words that now work on an exact grid too (row_del,
col_del, extract, rot90, add, multiply, rmultiply, equals, pow, analytic_func, hstack, vstack).

This file holds the steps on a SymPy Matrix and the words of an exact grid (ExactGridSteps); the words of a grid of
numbers are in numbers/matrix_step_words.py. Every answer comes from SymPy (each heavy call under simplydata's one
time limit, _time_limit.py) or, on a grid of numbers, from NumPy and SciPy; own code is glue only: checking what the
user gives, reading cells, and writing the answers back.
"""

from __future__ import annotations

import math
import numbers as _nb
import operator

import numpy as np

from ._errors import SimplydataError, choice_error, friendly
from ._time_limit import one_deadline

# ---------------------------------------------------------------------------------------------- the step names
STEP_NAMES = ("swap", "multiply", "add", "reorder")
# the SymPy call of each step, for rows and for columns
STEP_CALLS = {("swap", 0): 'SymPy elementary_row_op "n<->m"', ("multiply", 0): 'SymPy elementary_row_op "n->kn"',
              ("add", 0): 'SymPy elementary_row_op "n->n+km"', ("reorder", 0): "SymPy permute_rows",
              ("swap", 1): 'SymPy elementary_col_op "n<->m"', ("multiply", 1): 'SymPy elementary_col_op "n->kn"',
              ("add", 1): 'SymPy elementary_col_op "n->n+km"', ("reorder", 1): "SymPy permute_cols"}
# find_fact(name): the SymPy Matrix method of each fact
FACTS = {"adjugate": "adjugate", "cofactors": "cofactor_matrix", "cofactor": "cofactor", "minor": "minor",
         "minor grid": "minor_submatrix", "characteristic polynomial": "charpoly", "row space": "rowspace",
         "left eigenvectors": "left_eigenvects", "jacobian": "jacobian", "unit length": "normalized"}
FACT_SPELLINGS = {"adjoint": "adjugate", "classical adjoint": "adjugate", "cofactor_matrix": "cofactors",
                  "cofactor matrix": "cofactors", "minor_submatrix": "minor grid", "minor submatrix": "minor grid",
                  "charpoly": "characteristic polynomial", "rowspace": "row space",
                  "left_eigenvects": "left eigenvectors", "normalized": "unit length", "normalised": "unit length"}
AT_A_CELL = ("cofactor", "minor", "minor grid")  # these need row= and column=
SQUARE_FACTS = ("adjugate", "cofactors", "cofactor", "minor", "characteristic polynomial", "left eigenvectors")
# the letter of the characteristic polynomial: x, unless the grid has an x (SymPy's own lambda is a Python keyword)
POLYNOMIAL_LETTERS = ("x", "t", "s", "u", "z")

# check_if_grid_is(kind): the SymPy Matrix property or method of each kind, and whether it is a method
EXACT_KINDS = {
    "symmetric": ("is_symmetric", True), "hermitian": ("is_hermitian", False), "diagonal": ("is_diagonal", True),
    "upper triangle": ("is_upper", False), "lower triangle": ("is_lower", False),
    # batch 29 (approved by Manish 2026-11-28, M4)
    "positive definite": ("is_positive_definite", False), "positive semidefinite": ("is_positive_semidefinite", False),
    "negative definite": ("is_negative_definite", False), "negative semidefinite": ("is_negative_semidefinite", False),
    "mixed signs": ("is_indefinite", False), "diagonalizable": ("is_diagonalizable", True),
    "power becomes zero": ("is_nilpotent", True), "anti-symmetric": ("is_anti_symmetric", True),
    "square": ("is_square", False),
    "all zeros": ("is_zero_matrix", False), "identity": ("is_Identity", False),
    "almost upper triangle": ("is_upper_hessenberg", False), "almost lower triangle": ("is_lower_hessenberg", False),
    "strongly diagonally dominant": ("is_strongly_diagonally_dominant", False),
    "weakly diagonally dominant": ("is_weakly_diagonally_dominant", False), "staircase form": ("is_echelon", False),
    "with letters": ("is_symbolic", True),
}
NEW_KINDS = tuple(list(EXACT_KINDS)[5:])
# the kinds a grid that is not square never is (said without asking SymPy, as for symmetric)
SQUARE_KINDS = ("positive definite", "positive semidefinite", "negative definite", "negative semidefinite",
                "mixed signs", "diagonalizable", "power becomes zero", "anti-symmetric", "identity",
                "strongly diagonally dominant", "weakly diagonally dominant")
KIND_WORDS = {
    "positive definite": "positive definite (x times grid times x is above 0 for every x that is not 0)",
    "positive semidefinite": "positive semidefinite (x times grid times x is 0 or more for every x)",
    "negative definite": "negative definite (x times grid times x is below 0 for every x that is not 0)",
    "negative semidefinite": "negative semidefinite (x times grid times x is 0 or less for every x)",
    "mixed signs": "of mixed signs, indefinite (x times grid times x is above 0 for some x and below 0 for "
                   "others)",
    "diagonalizable": "diagonalizable (grid = P D P^-1 with D diagonal)",
    "power becomes zero": "one whose power becomes zero, nilpotent (a power of it is all zeros)",
    "anti-symmetric": "anti-symmetric (swapping rows and columns changes every sign)",
    "square": "square (as many rows as columns)", "all zeros": "all zeros",
    "identity": "the identity (1 on the diagonal, 0 elsewhere)",
    "almost upper triangle": "almost an upper triangle, upper Hessenberg (zeros below the first diagonal under the "
                             "main one)",
    "almost lower triangle": "almost a lower triangle, lower Hessenberg (zeros above the first diagonal over the "
                             "main one)",
    "strongly diagonally dominant": "strongly diagonally dominant (in each row the diagonal number is bigger in size "
                                    "than the sizes of the others added up)",
    "weakly diagonally dominant": "weakly diagonally dominant (in each row the diagonal number is at least as big in "
                                  "size as the sizes of the others added up)",
    "staircase form": "in staircase form, row echelon form (each row starts further right than the one above, rows "
                      "of zeros at the bottom)",
    "with letters": "with letters (a cell holds a letter, such as a or x)",
    "symmetric": "symmetric", "hermitian": "hermitian", "diagonal": "diagonal (numbers on the main diagonal only)",
    "upper triangle": "an upper triangle (zeros below the diagonal)",
    "lower triangle": "a lower triangle (zeros above the diagonal)",
}
KIND_SPELLINGS = {"antisymmetric": "anti-symmetric", "anti symmetric": "anti-symmetric", "zero": "all zeros",
                  "is_zero_matrix": "all zeros", "echelon": "staircase form", "is_echelon": "staircase form",
                  "diagonalisable": "diagonalizable", "positive semi-definite": "positive semidefinite",
                  "negative semi-definite": "negative semidefinite", "symbolic": "with letters",
                  "is_symbolic": "with letters",
                  # the textbook names (approved by Manish 2026-11-28): other names of the plain kinds
                  "indefinite": "mixed signs", "is_indefinite": "mixed signs", "nilpotent": "power becomes zero",
                  "is_nilpotent": "power becomes zero", "upper hessenberg": "almost upper triangle",
                  "lower hessenberg": "almost lower triangle", "row echelon form": "staircase form",
                  "echelon form": "staircase form", "skew-symmetric": "anti-symmetric",
                  "skew symmetric": "anti-symmetric", "skewsymmetric": "anti-symmetric"}
# a name that means two kinds: say which
TWO_KINDS = {"hessenberg": ('"almost upper triangle" (upper Hessenberg: zeros below the first diagonal under the '
                            'main one) or "almost lower triangle" (lower Hessenberg)')}

# break_down(test_method=) on an exact grid: (SymPy call, what it is, how the parts multiply back, the part names)
EXACT_BREAK_DOWN = {
    "diagonal form": ("diagonalize", "the diagonal form", "grid = P times D times (P's inverse)", ("P", "D")),
    "rank": ("rank_decomposition", "the rank (full-rank) factorisation", "grid = C times F", ("C", "F")),
    "two diagonals": ("bidiagonal_decomposition", "the form with two diagonals (bidiagonal)",
                      "grid = U times B times Vt", ("U", "B", "Vt")),
    "jordan": ("jordan_form", "the Jordan form", "grid = P times J times (P's inverse)", ("P", "J")),
}
BREAK_DOWN_HINT = ("Exact decompositions grow fast with square roots (the bidiagonal form of a 3 x 3 grid already "
                   "has nested ones); on a grid of numbers break_down works in decimals.")


# ---------------------------------------------------------------------------------------------- small helpers
def _sympy(what: str):
    from ._formula import need_sympy

    return need_sympy(what)


def _run(call, *values, what: str, **named):
    """A SymPy call under simplydata's one time limit (as run_exactly, with SymPy's own options passed on)."""
    from ._formula import _guarded
    from ._time_limit import EXACTLY_HINT

    return _guarded(call, *values, what=what, hint=EXACTLY_HINT, **named)


def _rows_text(matrix) -> list[str]:
    from ._exact_grid import _rows_text as rows_text

    return rows_text(matrix)


def _print_rows(matrix, indent: str = "  ") -> None:
    for line in _rows_text(matrix):
        print(indent + line)


def _checked(found, step: str):
    from ._exact_grid import _checked as checked

    return checked(found, step)


def _whole(value) -> bool:
    return isinstance(value, _nb.Integral) and not isinstance(value, (bool, np.bool_))


def position(value, option: str, total: int, noun: str) -> int:
    """A row or column position counting from 0 as in Python (-1 the last), checked; given back from 0 (as SymPy)."""
    if not _whole(value) or not -total <= int(value) < total:
        raise SimplydataError(f"{option}= needs a {noun} position, a whole number from 0 to {total - 1} (counting from "
                              f"0, as in Python; -1 is the last), such as {option}=0; it is {value!r}.")
    return int(value) % total


def exact_value(value, option: str):
    """A number or formula text of an option (by=, times=, a cell) as an exact SymPy value."""
    from ._formula import Formula, exact_number, parse

    sp = _sympy(f"{option}=")
    if isinstance(value, Formula):
        return value._expr
    if isinstance(value, str):
        return parse(value, f"{option}=")
    if isinstance(value, (int, float, np.integer, np.floating)) and not isinstance(value, (bool, np.bool_)) and \
            math.isfinite(float(value)):
        return exact_number(sp, value)
    raise SimplydataError(f'{option}= needs a number or formula text in quotes, such as {option}="1/3"; it is '
                          f"{value!r}.")


def matrix_of(other, what: str, one_column: bool = True):
    """Another grid (exact or of numbers), rows of numbers or formula text, or one list (a column, or with
    one_column=False a row), as a SymPy Matrix of exact cells."""
    from ._exact_grid import ExactGrid, exact_grid
    from ._formula import exact_number

    sp = _sympy(what)
    if isinstance(other, ExactGrid):
        return other._matrix
    values = getattr(other, "_values", None)
    if values is not None:
        values = np.asarray(values)
        if values.dtype.kind not in "iuf" or not np.isfinite(values.astype(float)).all():
            raise SimplydataError(f"{what} needs a number in every cell (no empty ones).")
        cells = values.reshape(-1, 1) if values.ndim == 1 and one_column else np.atleast_2d(values)
        return sp.Matrix([[exact_number(sp, v) for v in row] for row in cells.tolist()])
    if isinstance(other, (list, tuple)) and other and not any(isinstance(v, (list, tuple)) for v in other):
        rows = [[v] for v in other] if one_column else [list(other)]
        return exact_grid(rows)._matrix
    if isinstance(other, (list, tuple)) and other:
        return exact_grid(other)._matrix
    raise SimplydataError(f"{what} needs a grid, or rows of numbers or formula text, such as [[1, 2], [3, 4]].")


# a grid of decimals read as exact fractions: a pivot or value this small next to the biggest cell may be rounding
ROUNDING_SIZE = 1e-12
LONG_DECIMALS = ("A grid of decimals becomes long exact fractions (each decimal is the fraction it stands for); round "
                 "the numbers first, such as grid.round_to(with_decimals=6), then try again.")


def exact_cells(values, step: str, most: int | None = None):
    """A grid of numbers as SymPy's exact fractions, with a size limit said in this word's own terms (the user gave no
    exactly=True)."""
    from ._formula import MAX_EXACT_GRID, exact_matrix

    most = MAX_EXACT_GRID if most is None else most
    values = np.asarray(values, dtype=float)
    rows, columns = values.shape
    if max(rows, columns) > most:
        raise SimplydataError(f"grid.{step}() works on the numbers as exact fractions (SymPy), on grids of up to "
                              f"{most} rows and {most} columns; this one is {rows} x {columns}.")
    if not np.isfinite(values).all():
        raise SimplydataError(f"grid.{step}() needs a number in every cell (no empty or infinite ones).")
    return exact_matrix(values, step, most)


class on_decimals:
    """Around SymPy work on a grid of decimals: the 1000-digit stop says that decimals become long fractions."""

    def __enter__(self):
        return self

    def __exit__(self, kind, error, trace):
        if isinstance(error, SimplydataError) and "exact answers may have up to" in str(error):
            text = str(error).replace(" Use smaller numbers.", "")
            raise SimplydataError(f"{text} {LONG_DECIMALS}") from None
        return False


def decimals(matrix, step: str):
    """An exact answer as decimals (SymPy evalf), for a grid of numbers."""
    found = _run(matrix.evalf, what="SymPy evalf")
    try:
        return np.array(found.tolist(), dtype=float).reshape(matrix.shape)
    except TypeError:
        raise SimplydataError(f"grid.{step}(): the answer has cells that are not ordinary (real) numbers, so a grid of "
                              "numbers cannot hold it; sdata.number_grid(..., exactly=True) keeps it exact.") from None


# ---------------------------------------------------------------------------------------------- M1: staircase
@one_deadline
def staircase(matrix, reduced, right, step: str = "find_staircase_form"):
    """(form, right side or None, pivot columns from 0, how) of SymPy echelon_form, rref or rref_rhs."""
    if not isinstance(reduced, bool):
        raise SimplydataError("reduced= should be True or False.")
    if right is not None:
        if not reduced:
            raise SimplydataError("together_with= goes with reduced=True: the right side is carried along by SymPy "
                                  "rref_rhs, which makes the reduced form. grid.find_staircase_form(reduced=True, "
                                  "together_with=[5, 10])")
        if right.rows != matrix.rows:
            raise SimplydataError(f"together_with= needs one row for each row of the grid ({matrix.rows}); it has "
                                  f"{right.rows}.")
        form, carried = _run(matrix.rref_rhs, right, what="SymPy rref_rhs")
        _, pivots = _run(matrix.rref, what="SymPy rref", pivots=True)
        return _checked(form, step), _checked(carried, step), pivots, "SymPy rref_rhs"
    if reduced:
        form, pivots = _run(matrix.rref, what="SymPy rref", pivots=True)
        return _checked(form, step), None, pivots, "SymPy rref"
    form, pivots = _run(matrix.echelon_form, what="SymPy echelon_form", with_pivots=True)
    return _checked(form, step), None, pivots, "SymPy echelon_form"


def say_staircase(form, carried, pivots, reduced: bool, how: str, exact: bool) -> None:
    rows, columns = form.shape
    kind = "reduced row echelon form" if reduced else "staircase form"
    steps = ": each step starts with 1, with 0 above and below it" if reduced else ""
    how_exact = "exactly" if exact else "as exact fractions"
    print(f"The {kind} of the {rows} x {columns} grid (a staircase{steps}), {how_exact} ({how}):")
    _print_rows(form)
    print("Pivot columns (where each step starts, counting from 0): " + (", ".join(str(p) for p in pivots) or "none")
          + f"; the rank is {len(pivots)}.")
    if carried is not None:
        print("The right side, carried along by the same row steps:")
        _print_rows(carried)


# ---------------------------------------------------------------------------------------------- M2: row steps
def read_step(name, axis: int, given: dict, total: int) -> dict:
    """The step and its options, checked: {"name", "first", "second", "by", "times", "order"} (positions from 0)."""
    noun = "row" if axis == 0 else "column"
    many, one, other = f"{noun}s", noun, f"of_{noun}"
    word = f"do_{noun}_step"
    if not isinstance(name, str) or name.strip().lower() not in STEP_NAMES:
        if not isinstance(name, str):
            raise SimplydataError(f'{word}() needs the step: "swap", "multiply", "add" or "reorder". For example:  '
                                  f'grid.{word}("swap", {many}=[1, 2])')
        raise choice_error(word, "name", name, list(STEP_NAMES))
    name = name.strip().lower()
    needs = {"swap": (many,), "multiply": (one, "by"), "add": (one, "times", other), "reorder": ("order",)}[name]
    examples = {"swap": f"{many}=[1, 2]", "multiply": f'{one}=2, by="1/3"', "add": f"{one}=2, times=-3, {other}=1",
                "reorder": "order=[3, 1, 2]"}
    for option, value in given.items():
        if value is not None and option not in needs:
            takes = ", ".join(n + "=" for n in needs)
            raise SimplydataError(f'{option}= does not go with "{name}"; "{name}" takes {takes}. For example:  '
                                  f'grid.{word}("{name}", {examples[name]})')
    missing = [option for option in needs if given.get(option) is None]
    if missing:
        raise SimplydataError(f'"{name}" needs {", ".join(m + "=" for m in missing)}. For example:  '
                              f'grid.{word}("{name}", {examples[name]})')
    step = {"name": name}
    if name == "swap":
        pair = given[many]
        if not isinstance(pair, (list, tuple)) or len(pair) != 2:
            raise SimplydataError(f'"swap" needs {many}= as two positions, such as {many}=[1, 2].')
        step["first"], step["second"] = (position(p, many, total, noun) for p in pair)
        if step["first"] == step["second"]:
            raise SimplydataError(f'"swap" needs two different {many}; both are {pair[0]}.')
    elif name == "multiply":
        step["first"] = position(given[one], one, total, noun)
        step["by"] = given["by"]
    elif name == "add":
        step["first"] = position(given[one], one, total, noun)
        step["second"] = position(given[other], other, total, noun)
        if step["first"] == step["second"]:
            raise SimplydataError(f'"add" adds a multiple of another {noun}: {other}= needs a {noun} other than '
                                  f"{one}={given[one]} (to scale one {noun}, use \"multiply\").")
        step["times"] = given["times"]
    else:
        order = given["order"]
        if not isinstance(order, (list, tuple)) or len(order) != total or not all(_whole(p) for p in order) or \
                sorted(int(p) for p in order) != list(range(total)):
            raise SimplydataError(f'"reorder" needs order= as every {noun} position from 0 to {total - 1} once (counting '
                                  f"from 0, as in Python), in the new order, such as order={list(range(total - 1, -1, -1))}.")
        step["order"] = [int(p) for p in order]
    return step


def step_words(step: dict, axis: int, shown_value: str = "") -> str:
    noun = "row" if axis == 0 else "column"
    name = step["name"]
    if name == "swap":
        return f"{noun.capitalize()}s {step['first']} and {step['second']} swapped"
    if name == "multiply":
        return f"{noun.capitalize()} {step['first']} multiplied by {shown_value}"
    if name == "add":
        return f"{shown_value} times {noun} {step['second']} added to {noun} {step['first']}"
    return f"{noun.capitalize()}s put in the order " + ", ".join(str(p) for p in step["order"])


def exact_step(matrix, step: dict, axis: int):
    """The step on a SymPy Matrix: (new matrix, the value shown in the sentence)."""
    from ._formula import _show

    name = step["name"]
    op = matrix.elementary_row_op if axis == 0 else matrix.elementary_col_op
    first, second = ("row", "row2") if axis == 0 else ("col", "col2")
    if name == "swap":
        named = {"row1": step["first"], "row2": step["second"]} if axis == 0 else {"col1": step["first"],
                                                                                  "col2": step["second"]}
        return _run(op, "n<->m", what=STEP_CALLS[(name, axis)], **named), ""
    if name == "multiply":
        k = exact_value(step["by"], "by")
        if k == 0:
            raise SimplydataError('"multiply" needs by= a number other than 0 (multiplying by 0 loses the row, so it '
                                  "is not a row step).")
        return _run(op, "n->kn", what=STEP_CALLS[(name, axis)], **{first: step["first"], "k": k}), _show(k)
    if name == "add":
        k = exact_value(step["times"], "times")
        return (_run(op, "n->n+km", what=STEP_CALLS[(name, axis)],
                     **{first: step["first"], "k": k, second: step["second"]}), _show(k))
    permute = matrix.permute_rows if axis == 0 else matrix.permute_cols
    return _run(permute, step["order"], what=STEP_CALLS[(name, axis)]), ""


# ---------------------------------------------------------------------------------------------- M3: facts
def read_fact(name) -> str:
    if not isinstance(name, str):
        raise SimplydataError('find_fact() needs the name of a fact, such as "adjugate" or "characteristic '
                              'polynomial". For example:  grid.find_fact("adjugate")')
    key = name.strip().lower()
    key = FACT_SPELLINGS.get(key, key)
    if key not in FACTS:
        raise choice_error("find_fact", "name", name, list(FACTS), [n for n in FACT_SPELLINGS if n not in FACTS])
    return key


@one_deadline
def exact_fact(matrix, name: str, row, column, letters, step: str = "find_fact"):
    """(kind, answer, how) of one fact of a SymPy Matrix: kind is "grid", "number", "polynomial" or "eigenvectors"."""
    from ._exact_grid import _check_size
    from ._formula import MAX_EXACT_EIGEN

    sp = _sympy("grid.find_fact()")
    rows, columns = matrix.shape
    if name in AT_A_CELL:
        if row is None or column is None:
            raise SimplydataError(f'"{name}" needs row= and column=: the cell whose row and column are left out. '
                                  f'For example:  grid.find_fact("{name}", row=0, column=1)')
    elif row is not None or column is not None:
        raise SimplydataError(f'row= and column= go with "cofactor", "minor" and "minor grid"; "{name}" takes '
                              "neither.")
    if letters is not None and name != "jacobian":
        raise SimplydataError(f'letters= goes with "jacobian"; "{name}" takes no letters.')
    if name in SQUARE_FACTS and rows != columns:
        raise SimplydataError(f'"{name}" needs a square grid (as many rows as columns); this one is {rows} x '
                              f"{columns}.")
    method = FACTS[name]
    how = f"SymPy {method}"
    if name in AT_A_CELL:
        if rows < 2 or columns < 2:
            raise SimplydataError(f'"{name}" leaves out a row and a column, so the grid needs at least 2 of each.')
        i, j = position(row, "row", rows, "row"), position(column, "column", columns, "column")
        if name == "minor grid":
            return "grid", _run(matrix.minor_submatrix, i, j, what=how), how
        _check_size(matrix, step)
        return "number", _checked(_run(getattr(matrix, method), i, j, what=how), step), how
    if name in ("adjugate", "cofactors"):
        _check_size(matrix, step)
        return "grid", _checked(_run(getattr(matrix, method), what=how), step), how
    if name == "characteristic polynomial":
        used = {str(s) for s in matrix.free_symbols}
        letter = sp.Symbol(next(n for n in POLYNOMIAL_LETTERS if n not in used))
        _check_size(matrix, step)
        found = _run(matrix.charpoly, letter, what=how)
        return "polynomial", _checked(found.as_expr(), step), how + f" (in the letter {letter})"
    if name == "row space":
        found = _run(matrix.rowspace, what=how)
        if not found:
            raise SimplydataError("The grid is all zeros, so its row space has no direction (only the zero row).")
        return "grid", _checked(sp.Matrix.vstack(*found), step), how
    if name == "left eigenvectors":
        if rows > MAX_EXACT_EIGEN:
            raise SimplydataError(f'"left eigenvectors" works exactly on grids up to {MAX_EXACT_EIGEN} x '
                                  f"{MAX_EXACT_EIGEN}; this one is {rows} x {rows}.")
        return "eigenvectors", _run(matrix.left_eigenvects, what=how), how
    if name == "unit length":
        if rows != 1 and columns != 1:
            raise SimplydataError(f'"unit length" scales a list (a grid of one row or one column) to length 1; this '
                                  f"grid is {rows} x {columns}.")
        if all(cell == 0 for cell in matrix):
            raise SimplydataError('"unit length": a list of zeros has length 0, so it cannot be scaled to length 1.')
        return "grid", _checked(_run(matrix.normalized, what=how), step), how
    # jacobian: a column (or row) of formulas, by the letters
    if rows != 1 and columns != 1:
        raise SimplydataError(f'"jacobian" works on a column of formulas (a grid of one column, or one row); this '
                              f"grid is {rows} x {columns}.")
    by_name = {str(s): s for s in matrix.free_symbols}
    if letters is None:
        if not by_name:
            raise SimplydataError('"jacobian" needs formulas with letters, such as sdata.number_grid([["x*y"], '
                                  '["x + y"]], exactly=True).')
        chosen = [by_name[n] for n in sorted(by_name)]
    else:
        if isinstance(letters, str):
            letters = [letters]
        if not isinstance(letters, (list, tuple)) or not letters or not all(
                isinstance(n, str) and n.isidentifier() for n in letters):
            raise SimplydataError('letters= needs the letters in quotes, in order, such as letters=["x", "y"].')
        chosen = [by_name.get(n, sp.Symbol(n)) for n in letters]
    column_of = matrix if columns == 1 else matrix.T
    found = _run(column_of.jacobian, chosen, what=how)
    return "grid", _checked(found, step), how + " (by " + ", ".join(str(s) for s in chosen) + ")"


def eigenvector_rows(found) -> list[dict]:
    """The rows of the table of left eigenvectors: eigenvalue, its exact text, how many times, the vector."""
    from ._formula import _show
    from ._formula_algebra import _back

    sp = _sympy("left eigenvectors")
    out = []
    for value, times, vectors in found:
        back = _back(sp, value)
        for vector in vectors:
            out.append({"eigenvalue": back if isinstance(back, float) else math.nan,
                        "eigenvalue exactly": _show(value), "times": int(times),
                        "left eigenvector": _rows_text(vector)[0]})
    return out


def say_fact(name: str, kind: str, answer, how: str, row, column) -> None:
    from ._formula import _show

    at = f" at row {row}, column {column}" if name in AT_A_CELL else ""
    if kind == "grid":
        print(f"The {name}{at} of the grid, exactly ({how}):")
        _print_rows(answer)
    elif kind == "eigenvectors":
        print(f"The left eigenvectors of the grid (rows v with v times grid = eigenvalue times v), exactly ({how}):")
        for value, _, vectors in answer:
            for vector in vectors:
                print(f"  eigenvalue {_show(value)}: {_rows_text(vector)[0]}")
    else:
        print(f"The {name}{at} of the grid, exactly: {_show(answer)}   ({how})")


# ---------------------------------------------------------------------------------------------- M4: kinds
def read_kind(kind, kinds) -> str:
    from .numbers.matrix_words import GRID_KIND_SPELLINGS

    if not isinstance(kind, str):
        raise SimplydataError("check_if_grid_is() needs a kind of grid, one of: " + ", ".join(f'"{k}"' for k in kinds)
                              + ".\nFor example:  grid.check_if_grid_is(\"symmetric\")")
    key = kind.strip().lower()
    if key in TWO_KINDS:
        raise SimplydataError(f'"{kind}" is two kinds of grid; say which: {TWO_KINDS[key]}.')
    key = KIND_SPELLINGS.get(key, GRID_KIND_SPELLINGS.get(key, key))
    if key not in kinds:
        if "skew" in key or "anti" in key:  # a near miss of skew-symmetric is anti-symmetric, never "symmetric"
            raise SimplydataError(f'.check_if_grid_is() does not know kind="{kind}".\nDid you mean '
                                  'kind="anti-symmetric"? (skew-symmetric is its other name)')
        raise choice_error("check_if_grid_is", "kind", kind, list(kinds))
    return key


def say_not_square(kind: str, rows: int, columns: int) -> bool:
    print(f"No: a grid that is {kind} is square, and this one is {rows} x {columns}.")
    return False


@one_deadline
def exact_kind(matrix, kind: str):
    """SymPy's answer (True, False or None) for one kind of a SymPy Matrix, and the call's name. A grid with letters
    may make SymPy unsure (None)."""
    name, is_method = EXACT_KINDS[kind]
    call = operator.methodcaller(name) if is_method else operator.attrgetter(name)
    found = _run(call, matrix, what=f"SymPy {name}")
    if kind == "mixed signs" and found is None:
        # SymPy's is_indefinite asks for the eigenvalues' signs, which it may not settle for big fractions; its own
        # definition: neither positive nor negative semidefinite (x times grid times x takes both signs)
        positive = _run(operator.attrgetter("is_positive_semidefinite"), matrix, what="SymPy is_positive_semidefinite")
        negative = _run(operator.attrgetter("is_negative_semidefinite"), matrix, what="SymPy is_negative_semidefinite")
        if positive is not None and negative is not None:
            return (not positive and not negative), "SymPy is_positive_semidefinite and is_negative_semidefinite"
    return (None if found is None else bool(found)), f"SymPy {name}"


def say_kind(kind: str, found: bool, how: str) -> bool:
    print(f"{'Yes' if found else 'No'}: the grid is {'' if found else 'not '}{KIND_WORDS[kind]}   ({how}).")
    return bool(found)


# ---------------------------------------------------------------------------------------------- M5, M6, M7, M8
def read_exact_method(test_method) -> str:
    from .numbers.solving_words import BREAK_DOWN_SPELLINGS

    if test_method is None:
        raise SimplydataError("break_down() on an exact grid needs test_method=: " + ", ".join(
            f'"{k}"' for k in EXACT_BREAK_DOWN) + '.\nFor example:  grid.break_down(test_method="diagonal form")')
    key = test_method.strip().lower() if isinstance(test_method, str) else test_method
    key = BREAK_DOWN_SPELLINGS.get(key, key)
    if key not in EXACT_BREAK_DOWN:
        raise SimplydataError(f'break_down() on an exact grid works with test_method= ' + ", ".join(
            f'"{k}"' for k in EXACT_BREAK_DOWN) + f'; "{test_method}" works in decimals: use a grid of numbers (leave '
            "out exactly=True).")
    return key


@one_deadline
def exact_parts(matrix, method: str) -> dict:
    """The parts of a SymPy decomposition, by name."""
    call, _, _, names = EXACT_BREAK_DOWN[method]
    if method in ("diagonal form", "jordan") and matrix.rows != matrix.cols:
        raise SimplydataError(f'test_method="{method}" needs a square grid; this one is {matrix.rows} x '
                              f"{matrix.cols}.")
    sp = _sympy("grid.break_down()")
    found = _guarded_parts(matrix, call)
    if method == "two diagonals":  # SymPy leaves its nested square roots unsimplified (a 0 below the band among them)
        found = [_run(sp.simplify, part, what="SymPy simplify") for part in found]
    return {name: _checked(part, "break_down") for name, part in zip(names, found)}


def _guarded_parts(matrix, call: str):
    from ._formula import _guarded

    sp = _sympy("grid.break_down()")
    try:
        return _guarded(getattr(matrix, call), what=f"SymPy {call}", hint=BREAK_DOWN_HINT)
    except sp.matrices.exceptions.MatrixError as error:
        if call == "diagonalize":
            raise SimplydataError("The grid is not diagonalizable: a repeated eigenvalue has too few eigenvectors "
                                  '(SymPy diagonalize). test_method="jordan" gives its Jordan form.') from None
        raise SimplydataError(f"SymPy {call} could not break this grid down: {error}") from None


def inverse_mod(matrix, modulo, step: str = "take_inverse"):
    """SymPy inv_mod: the inverse of a grid of whole numbers in arithmetic modulo a whole number."""
    sp = _sympy("take_inverse(modulo=)")
    if not _whole(modulo) or int(modulo) < 2:
        raise SimplydataError(f"modulo= needs a whole number of 2 or more, such as modulo=26; it is {modulo!r}.")
    if matrix.rows != matrix.cols:
        raise SimplydataError(f"take_inverse(modulo=) needs a square grid; this one is {matrix.rows} x {matrix.cols}.")
    if not all(getattr(cell, "is_Integer", False) for cell in matrix):
        raise SimplydataError("take_inverse(modulo=) needs whole numbers in every cell (as the numbers of letters in "
                              "the Hill cipher).")
    try:
        return _run(matrix.inv_mod, int(modulo), what="SymPy inv_mod")
    except ValueError:
        det = _run(matrix.det, what="SymPy det")
        raise SimplydataError(f"The grid has no inverse modulo {int(modulo)}: its determinant {det} has a factor in "
                              f"common with {int(modulo)} (SymPy inv_mod).") from None


def rows_to_insert(new, width: int, axis: int, step: str):
    """The rows (axis 0) or columns (axis 1) to add, as a SymPy Matrix shaped to go in."""
    noun = "row" if axis == 0 else "column"
    if hasattr(new, "_matrix") or hasattr(new, "_values"):
        block = matrix_of(new, f"{step}()", one_column=axis == 1)  # a list of numbers is one row (one column)
    else:
        if not isinstance(new, (list, tuple)) or not new:
            raise SimplydataError(f"{step}() needs the new {noun}s, each a list, such as {step}([[3, 4]]).")
        if not any(isinstance(v, (list, tuple)) for v in new):
            new = [new]  # one row (or column)
        block = matrix_of(new, f"{step}()")
        if axis == 1:
            block = block.T  # each inner list is one column, top to bottom
    size = block.cols if axis == 0 else block.rows
    if size != width:
        raise SimplydataError(f"Each new {noun} needs {width} cell{'s' if width != 1 else ''} (the grid has {width} "
                              f"{'columns' if axis == 0 else 'rows'}); it has {size}.")
    return block


def insert_place(before, total: int, option: str) -> int:
    """before_row= / before_column=: the position the new ones go before, counting from 0 as in Python (-1 the last);
    without it, at the end."""
    if before is None:
        return total
    noun = option.split("_")[1]
    if not _whole(before) or not -total <= int(before) < total:
        raise SimplydataError(f"{option}= needs a {noun} position from 0 to {total - 1} (counting from 0, as in Python); "
                              "leave it out to add at the end.")
    return int(before) % total


def blocks(of):
    """sdata.number_grid(kind="blocks", of=[[first, second], ...]) when a grid of of= is exact: SymPy hstack of each
    row of grids, then vstack."""
    from ._exact_grid import ExactGrid

    sp = _sympy('sdata.number_grid(kind="blocks")')
    if not isinstance(of, (list, tuple)) or not of or not all(isinstance(row, (list, tuple)) and row for row in of):
        raise SimplydataError('kind="blocks" needs of= as rows of grids: of=[[first, second], [third, fourth]].')
    try:
        rows = [sp.Matrix.hstack(*[matrix_of(g, "of=") for g in row]) for row in of]
        found = sp.Matrix.vstack(*rows)
    except sp.matrices.exceptions.ShapeError as error:
        raise SimplydataError(f"The grids of of= do not fit together ({error}).") from None
    print(f"An exact grid of {found.rows} rows and {found.cols} columns from blocks (SymPy Matrix.hstack of each row "
          "of grids, then vstack):")
    _print_rows(found)
    return ExactGrid(found)


def exact_function(function, power):
    """take_matrix_function on an exact grid: (SymPy function of x or None, the power or None, its name)."""
    from .numbers.matrix_words import MATRIX_FUNCTIONS, MATRIX_SPELLINGS

    sp = _sympy("take_matrix_function()")
    if not isinstance(function, str) or not function.strip():
        raise SimplydataError('take_matrix_function() needs the name of a function, such as "exp" or "power".\n'
                              'For example:  grid.take_matrix_function("power", power=3)')
    key = MATRIX_SPELLINGS.get(function.strip().lower(), function.strip().lower())
    if key != "power" and power is not None:
        raise SimplydataError('power= goes with "power": take_matrix_function("power", power=3).')
    if key == "power":
        if power is None:
            raise SimplydataError('"power" needs power=, such as take_matrix_function("power", power=3).')
        return None, exact_value(power, "power"), "power"
    named = {"log": sp.log, "square root": sp.sqrt, "exp": sp.exp, "cos": sp.cos, "sin": sp.sin, "tan": sp.tan,
             "cosh": sp.cosh, "sinh": sp.sinh, "tanh": sp.tanh}
    if key in named:
        return named[key], None, key
    if key in MATRIX_FUNCTIONS:  # "sign": not an analytic function
        raise SimplydataError(f'"{key}" works on a grid of numbers (SciPy); an exact grid takes the analytic '
                              'functions: "exp", "log", "square root", "cos", "sin", "tan", "cosh", "sinh", "tanh", '
                              '"power" or a formula of x.')
    from ._formula import parse

    expr = parse(function, "take_matrix_function()")
    if {str(s) for s in expr.free_symbols} != {"x"}:
        raise SimplydataError('take_matrix_function() takes a formula of x, such as "1 / (1 + x)".')
    return sp.Lambda(next(iter(expr.free_symbols)), expr), None, function.strip()


def _no_function_words(name: str, power) -> str:
    """Why a matrix function has no answer on this exact grid, in words."""
    if name == "power":
        return (f"take_matrix_function(\"power\", power={power}): this grid has no such power (a negative power needs "
                "an inverse, so the determinant must not be 0; a fractional power of a grid with an eigenvalue 0 and "
                "too few eigenvectors, such as [[0, 1], [0, 0]], does not exist)")
    return (f"take_matrix_function(\"{name}\"): the function has no value at an eigenvalue of this grid (log and "
            "square root at 0, for example), or the grid has too few eigenvectors for it")


# ---------------------------------------------------------------------------------------------- exact grid words
class ExactGridSteps:
    """The batch 29 words of an exact grid (and the grid words that now work on one): see the module docstring."""

    # ---------------------------------------------------------------- M1
    @friendly
    def find_staircase_form(self, reduced=False, together_with=None):
        """The row echelon form (a staircase) of the exact grid; reduced=True: reduced. grid.find_staircase_form()"""
        right = None if together_with is None else matrix_of(together_with, "together_with=")
        form, carried, pivots, how = staircase(self._matrix, reduced, right)
        say_staircase(form, carried, pivots, reduced, how, exact=True)
        if carried is None:
            return type(self)(form)
        return {"staircase form": type(self)(form), "right side": type(self)(carried)}

    # ---------------------------------------------------------------- M2
    def _step(self, axis: int, name, given: dict):
        total = self._matrix.rows if axis == 0 else self._matrix.cols
        step = read_step(name, axis, given, total)
        new, shown = exact_step(self._matrix, step, axis)
        new = _checked(new, f"do_{'row' if axis == 0 else 'column'}_step")
        said = step_words(step, axis, shown)
        print(f"{said}   ({STEP_CALLS[(step['name'], axis)]}):")
        _print_rows(new)
        return self._change(said[0].lower() + said[1:], new)

    @friendly
    def do_row_step(self, name=None, rows=None, row=None, by=None, times=None, of_row=None, order=None):
        """One row step on the exact grid: swap, multiply, add or reorder. grid.do_row_step("swap", rows=[0, 1])"""
        return self._step(0, name, {"rows": rows, "row": row, "by": by, "times": times, "of_row": of_row,
                                    "order": order})

    @friendly
    def do_column_step(self, name=None, columns=None, column=None, by=None, times=None, of_column=None, order=None):
        """One column step on the exact grid: swap, multiply, add, reorder. grid.do_column_step("swap", columns=[0, 1])
        """
        return self._step(1, name, {"columns": columns, "column": column, "by": by, "times": times,
                                    "of_column": of_column, "order": order})

    # ---------------------------------------------------------------- M3
    @friendly
    def find_fact(self, name=None, row=None, column=None, letters=None):
        """One fact of the exact grid: adjugate, cofactors, minor ... grid.find_fact("characteristic polynomial")"""
        from ._formula import Formula, _result_rows

        key = read_fact(name)
        kind, answer, how = exact_fact(self._matrix, key, row, column, letters)
        say_fact(key, kind, answer, how, row, column)
        if kind == "grid":
            return type(self)(answer)
        if kind == "eigenvectors":
            return _result_rows(eigenvector_rows(answer), False)
        return Formula(answer)

    # ---------------------------------------------------------------- M4
    @friendly
    def check_if_grid_is(self, kind=None, within=None):
        """Check whether the exact grid is of a kind, such as "positive definite". grid.check_if_grid_is("symmetric")"""
        chosen = read_kind(kind, list(EXACT_KINDS) + ["banded"])
        if within is not None:
            raise SimplydataError("within= goes with a grid of numbers; an exact grid is checked exactly.")
        if chosen == "banded":
            raise SimplydataError('"banded" works on a grid of numbers (SciPy linalg.bandwidth); give the letters '
                                  "numbers first with grid.find_value_at(...).")
        rows, columns = self._matrix.shape
        if chosen in SQUARE_KINDS and rows != columns:
            return say_not_square(chosen, rows, columns)
        found, how = exact_kind(self._matrix, chosen)
        if found is None:
            letters = ", ".join(sorted(str(s) for s in self._matrix.free_symbols))
            raise SimplydataError(f"SymPy cannot tell whether the grid is {chosen}: it depends on the letters "
                                  f"({letters}). Give them numbers first with grid.find_value_at(...), or letters with "
                                  "a known sign.")
        return say_kind(chosen, found, how)

    # ---------------------------------------------------------------- M5
    @friendly
    def break_down(self, test_method=None):
        """Break the exact grid down: diagonal form, rank, bidiagonal, jordan. grid.break_down(test_method="rank")"""
        method = read_exact_method(test_method)
        parts = exact_parts(self._matrix, method)
        call, name, back, _ = EXACT_BREAK_DOWN[method]
        rows, columns = self._matrix.shape
        print(f"The {rows} x {columns} grid broken down by {name}, exactly (SymPy {call}): {back}.")
        for part, value in parts.items():
            print(f"  {part}: " + "; ".join(_rows_text(value)))
        from .numbers.solving_words import _SHORT_NAMES, _Parts

        names = list(parts)
        print("Each part is in the dict this gives back, for example parts[\"" + names[0] + "\"]"
              + (f"; or unpack them in order: {', '.join(_SHORT_NAMES.get(n, n) for n in names)} = "
                 f'grid.break_down(test_method="{method}")' if len(names) > 1 else "") + ".")
        return _Parts({part: type(self)(value) for part, value in parts.items()})

    # ---------------------------------------------------------------- M7: the grid words on an exact grid
    def _picked(self, step: str, positions, to, step_size, axis: int):
        from ._positions import read_positions

        noun = "row" if axis == 0 else "column"
        total = self._matrix.rows if axis == 0 else self._matrix.cols
        return read_positions(step, positions, to, step_size, total, noun=noun, count_noun=f"{noun}s",
                              owner="The grid has", example=f"grid.{step}(1, to=2)", last_hint=f'grid.{step}("last")',
                              after_hint="for another order list them, like [3, 2, 1]", name="grid"), total

    def _by_position(self, step: str, positions, to, step_size, axis: int, keep: bool):
        picked, total = self._picked(step, positions, to, step_size, axis)
        noun = "row" if axis == 0 else "column"
        if keep:
            chosen = [int(p) for p in picked.array()]
            everything = list(range(self._matrix.cols if axis == 0 else self._matrix.rows))
            new = _run(self._matrix.extract, *((chosen, everything) if axis == 0 else (everything, chosen)),
                       what="SymPy extract")
            how = "SymPy extract"
        else:
            if len(picked) == total:
                raise SimplydataError(f"That would remove every {noun}. Keep at least one.")
            gone = sorted(set(range(total)) - {int(p) for p in picked.kept_positions(total)}, reverse=True)
            new = self._matrix.copy()
            for p in gone:
                (new.row_del if axis == 0 else new.col_del)(p)
            how = f"SymPy {'row_del' if axis == 0 else 'col_del'}"
        verb = "Kept" if keep else "Removed"
        print(f"{verb} {picked.words()} ({how}); the exact grid is now {new.rows} x {new.cols}.")
        return self._change(f"{verb.lower()} {picked.short_words()}", new)

    @friendly
    def keep_rows_by_position(self, positions=None, to=None, step=None):
        """Keep rows of the exact grid by their position, counting from 0. grid.keep_rows_by_position(0, to=1)"""
        return self._by_position("keep_rows_by_position", positions, to, step, 0, keep=True)

    @friendly
    def remove_rows_by_position(self, positions=None, to=None, step=None):
        """Remove rows of the exact grid by their position, counting from 0. grid.remove_rows_by_position(0)"""
        return self._by_position("remove_rows_by_position", positions, to, step, 0, keep=False)

    @friendly
    def keep_columns_by_position(self, positions=None, to=None, step=None):
        """Keep columns of the exact grid by their position, counting from 0. grid.keep_columns_by_position(1)"""
        return self._by_position("keep_columns_by_position", positions, to, step, 1, keep=True)

    @friendly
    def remove_columns_by_position(self, positions=None, to=None, step=None):
        """Remove columns of the exact grid by their position, counting from 0. grid.remove_columns_by_position(0)"""
        return self._by_position("remove_columns_by_position", positions, to, step, 1, keep=False)

    @friendly
    def replace_part(self, name=None, with_value=None, shifted_by=0):
        """Replace the diagonal or a triangle of the exact grid. grid.replace_part("diagonal", with_value="a")"""
        from .numbers.numpy_grid_words import PARTS, _shift, part_positions

        if name not in PARTS:
            raise choice_error("replace_part", "name", name, list(PARTS))
        where = part_positions(self._matrix.shape, name, _shift(shifted_by))
        size = len(where[0])
        if with_value is None:
            raise SimplydataError(f'replace_part() needs with_value=: a number, formula text, or one for each of the '
                                  f'{size} places. For example:  grid.replace_part("{name}", with_value=0)')
        if isinstance(with_value, (list, tuple)):
            if len(with_value) != size:
                raise SimplydataError(f"with_value= needs one value, or one for each of the {size} places; it has "
                                      f"{len(with_value)}.")
            values = [exact_value(v, "with_value") for v in with_value]
        else:
            values = [exact_value(with_value, "with_value")] * size
        new = self._matrix.copy()
        for i, j, value in zip(where[0], where[1], values):
            new[int(i), int(j)] = value
        print(f"The {name} ({size} cell{'s' if size != 1 else ''}) replaced, exactly (SymPy Matrix cells):")
        _print_rows(new)
        return self._change(f"replace {name}", new)

    @friendly
    def rotate(self, by_degrees=None):
        """Turn the exact grid a quarter turn (or more) anticlockwise. grid.rotate(by_degrees=90)"""
        if not isinstance(by_degrees, (int, float, np.integer, np.floating)) or isinstance(by_degrees, bool) or \
                not math.isfinite(float(by_degrees)) or float(by_degrees) % 90 != 0:
            raise SimplydataError("An exact grid turns by whole quarter turns: by_degrees= 90, 180, 270 (or -90 ...), "
                                  "anticlockwise. For example:  grid.rotate(by_degrees=90)")
        quarters = int(float(by_degrees) // 90) % 4
        new = _run(self._matrix.rot90, -quarters, what="SymPy rot90")  # SymPy turns clockwise for k above 0
        print(f"Turned by {quarters * 90} degrees anticlockwise (SymPy rot90, k={-quarters}):")
        _print_rows(new)
        return self._change(f"rotate by {quarters * 90} degrees", new)

    @friendly
    def add(self, number=None):
        """Add a number (or formula) to every cell, or another grid cell by cell. grid.add("a")"""
        sp = _sympy("grid.add()")
        if number is None:
            raise SimplydataError('add() needs a number, formula text or another grid. For example:  grid.add("1/2")')
        if isinstance(number, (list, tuple)) or hasattr(number, "_matrix") or hasattr(number, "_values"):
            other = matrix_of(number, "add()", one_column=False)
            if other.shape != self._matrix.shape:
                raise SimplydataError(f"add() needs a grid of the same size ({self._matrix.rows} x "
                                      f"{self._matrix.cols}); it is {other.rows} x {other.cols}.")
            said = "the other grid added cell by cell"
        else:
            value = exact_value(number, "add")
            other = sp.Matrix(self._matrix.rows, self._matrix.cols, [value] * len(self._matrix))
            said = f"{value} added to every cell"
        new = _checked(_run(self._matrix.add, other, what="SymPy add"), "add")
        print(f"{said[0].upper() + said[1:]}, exactly (SymPy add):")
        _print_rows(new)
        return self._change(said, new)

    @friendly(others={"from_the_left": "other_first"})
    def multiply_as_matrix_by(self, other=None, other_first=False):
        """Multiply the exact grid by another as matrices. answer = grid.multiply_as_matrix_by(other_grid)

        A list of numbers is a column (with other_first=True a row), and the answer is an exact grid of one column
        (or row); on a grid of numbers a list gives numbers back.
        """
        if not isinstance(other_first, bool):
            raise SimplydataError("other_first= needs True or False (no quotes).")
        if other is None:
            raise SimplydataError("multiply_as_matrix_by() needs another grid.\nFor example:  "
                                  "grid.multiply_as_matrix_by(other_grid)")
        theirs = matrix_of(other, "multiply_as_matrix_by()", one_column=not other_first)
        first, second = (theirs, self._matrix) if other_first else (self._matrix, theirs)
        if first.cols != second.rows:
            raise SimplydataError(f"The two do not fit as matrices: the first has {first.cols} columns and the second "
                                  f"{second.rows} rows; they need to be the same.")
        found = _checked(_run(self._matrix.rmultiply if other_first else self._matrix.multiply, theirs,
                              what="SymPy " + ("rmultiply" if other_first else "multiply")), "multiply_as_matrix_by")
        print(f"{'The other times the grid' if other_first else 'The grid times the other'}, as matrices, exactly "
              f"(SymPy {'rmultiply' if other_first else 'multiply'}):")
        _print_rows(found)
        return type(self)(found)

    @friendly
    def check_if_same_as(self, other=None, within=None) -> bool:
        """Check whether the exact grid and another are the same, cell by cell. grid.check_if_same_as(other_grid)"""
        if within is not None:
            raise SimplydataError("within= goes with grids of numbers; exact grids are compared exactly.")
        if other is None:
            raise SimplydataError("check_if_same_as() needs the other grid.\nFor example:  "
                                  "grid.check_if_same_as(other)")
        if isinstance(other, (list, tuple)) and other and not any(isinstance(v, (list, tuple)) for v in other) or \
                getattr(getattr(other, "_values", None), "ndim", 2) == 1:
            count = len(other) if isinstance(other, (list, tuple)) else other._values.size
            print(f"No: the shapes differ (a grid of {self._matrix.rows} x {self._matrix.cols} against a list of "
                  f"{count}), as on a grid of numbers.")
            return False
        theirs = matrix_of(other, "check_if_same_as()", one_column=False)
        if theirs.shape != self._matrix.shape:
            print(f"No: the shapes differ ({self._matrix.rows} x {self._matrix.cols} against {theirs.rows} x "
                  f"{theirs.cols}).")
            return False
        found = _run(self._matrix.equals, theirs, what="SymPy equals")
        if found is None:
            raise SimplydataError("SymPy cannot tell whether the two grids are the same (SymPy equals): their "
                                  "difference does not simplify to 0 or to a number other than 0.")
        print(f"{'Yes' if found else 'No'}: the grids are {'' if found else 'not '}the same, exactly (SymPy equals).")
        return bool(found)

    @friendly
    @one_deadline
    def take_matrix_function(self, function=None, power=None):
        """A function of the square exact grid as a matrix. grid.take_matrix_function("power", power=3)"""
        n = self._square("take_matrix_function")
        f, exact_power, name = exact_function(function, power)
        from ._exact_grid import _check_size

        _check_size(self._matrix, "take_matrix_function")
        sp = _sympy("take_matrix_function()")
        try:
            if f is None:
                new = _run(self._matrix.pow, exact_power, what="SymPy pow")
                how = "SymPy pow"
                said = f"the grid to the power {exact_power}"
            else:
                x = sp.Dummy("x")
                new = _run(self._matrix.analytic_func, f(x), x, what="SymPy analytic_func")
                how = "SymPy analytic_func"
                said = f"the matrix function {name} of the grid"
        except (ValueError, ZeroDivisionError, NotImplementedError, sp.matrices.exceptions.MatrixError) as error:
            raise SimplydataError(f"{_no_function_words(name, exact_power)} (SymPy: {error}).") from None
        if any(cell.has(sp.zoo, sp.nan, sp.oo, -sp.oo) for cell in new):
            raise SimplydataError(_no_function_words(name, exact_power) + " (SymPy's answer has an infinite or "
                                  "undefined cell).")
        new = _checked(new, "take_matrix_function")
        print(f"{said[0].upper() + said[1:]} ({n} x {n}), exactly ({how}); not the {name} of each cell:")
        _print_rows(new)
        return self._change(said, new)

    # ---------------------------------------------------------------- M6
    @friendly
    def take_inverse(self, modulo=None):
        """Turn a square exact grid into its inverse, exactly (or modulo= a number). grid.take_inverse()"""
        if modulo is None:
            return self._plain_inverse()
        new = inverse_mod(self._matrix, modulo)
        print(f"The inverse of the {new.rows} x {new.rows} grid modulo {int(modulo)}: grid times it is the identity "
              f"when each number is taken modulo {int(modulo)} (SymPy inv_mod):")
        _print_rows(new)
        return self._change(f"inverse modulo {int(modulo)}", new)

    # ---------------------------------------------------------------- M8
    def _insert(self, new, before, axis: int):
        from ._exact_grid import MAX_EXACT_CELLS

        step = "add_rows" if axis == 0 else "add_columns"
        width = self._matrix.cols if axis == 0 else self._matrix.rows
        block = rows_to_insert(new, width, axis, step)
        total = self._matrix.rows if axis == 0 else self._matrix.cols
        place = insert_place(before, total, "before_row" if axis == 0 else "before_column")
        found = _run(self._matrix.row_insert if axis == 0 else self._matrix.col_insert, place, block,
                     what="SymPy " + ("row_insert" if axis == 0 else "col_insert"))
        if max(found.shape) > MAX_EXACT_CELLS:
            raise SimplydataError(f"An exact grid has up to {MAX_EXACT_CELLS} rows and {MAX_EXACT_CELLS} columns; this "
                                  f"would be {found.rows} x {found.cols}.")
        noun = "row" if axis == 0 else "column"
        count = block.rows if axis == 0 else block.cols
        where = "at the end" if before is None else f"before {noun} {before}"
        call = "row_insert" if axis == 0 else "col_insert"
        print(f"Added {count} {noun}{'s' if count != 1 else ''} {where} (SymPy {call}); the exact grid is now "
              f"{found.rows} x {found.cols}:")
        _print_rows(found)
        return self._change(f"add {noun}s", found)

    @friendly
    def add_rows(self, rows=None, before_row=None):
        """Put new rows into the exact grid; at the end, or before_row=. grid.add_rows([[3, 4]], before_row=1)"""
        return self._insert(rows, before_row, 0)

    @friendly
    def add_columns(self, columns=None, before_column=None):
        """Put new columns (each list one column) into the exact grid. grid.add_columns([[9, 9]], before_column=1)"""
        return self._insert(columns, before_column, 1)
