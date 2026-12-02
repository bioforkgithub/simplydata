"""Batch 29 (approved by Manish 2026-11-28, hand-over classes M1-M8): SymPy's matrix steps on a grid of numbers.

grid.find_staircase_form and grid.find_fact work on the numbers as exact fractions with SymPy (NumPy and SciPy
have no row echelon form, adjugate or minors), as find_permanent does, and give decimals back; the exact fractions
are printed. grid.do_row_step and grid.do_column_step are the elementary row and column operations with NumPy
(take, multiply, add), and grid.add_rows and grid.add_columns put rows and columns in with NumPy insert. The steps on
a SymPy Matrix and the same words of an exact grid are in _matrix_steps.py. Own code is glue only.
"""

from __future__ import annotations

import numpy as np

from .._errors import SimplydataError, friendly
from .._matrix_steps import (STEP_CALLS, eigenvector_rows, exact_fact, insert_place, matrix_of, read_fact, read_step,
                             say_fact, say_staircase, staircase, step_words)
from .._typing import _Same
from ._base import amount, is_number, say, to_array

# the NumPy call of each step on a grid of numbers
NUMPY_STEPS = {"swap": "NumPy take, with the two swapped", "multiply": "NumPy multiply",
               "add": "NumPy multiply and add", "reorder": "NumPy take"}


def _exact(values, step: str):
    """The grid's numbers as a SymPy Matrix of exact fractions (up to 12 x 12, as the exact determinant)."""
    from .._matrix_steps import exact_cells

    return exact_cells(values, step)


def _tiny_pivots(values, matrix) -> None:
    """Warn when a step of the staircase starts with a number about the size of rounding: on a grid of decimals the
    exact fractions keep it, but with measured or rounded numbers that column may not start a step."""
    from .._matrix_steps import ROUNDING_SIZE, on_decimals

    scale = float(np.max(np.abs(values))) if np.size(values) else 0.0
    with on_decimals():
        form, _, pivots, _ = staircase(matrix, False, None)
    for row, column in enumerate(pivots):
        size = abs(float(form[row, column]))
        if 0 < size < ROUNDING_SIZE * scale:
            print(f"Note: the step in column {column} starts with only {size:.3g}, about the size of rounding in "
                  "decimals (below 1e-12 times the biggest number). The fractions keep it, so it counts as a step; "
                  "if the numbers were measured or rounded, it may be 0, and the rank smaller. "
                  "grid.round_to(with_decimals=...) first shows the staircase of the rounded numbers.")


class GridWords29:
    """The batch 29 words of a grid of numbers."""

    @friendly
    def find_staircase_form(self, reduced=False, together_with=None):
        """The row echelon form of the grid: a staircase, zeros below each step. grid.find_staircase_form()

        sdata.number_grid([[1, 2, 3], [4, 5, 6]]).find_staircase_form() gives [[1, 2, 3], [0, -3, -6]]: row steps
        (Gaussian elimination) leave zeros below the first number of each row, and each row starts further right
        than the one above. reduced=True gives the reduced row echelon form, where each step starts with 1 and has
        zeros above and below it ([[1, 0, -1], [0, 1, 2]]); the pivot columns (where the steps start) are printed,
        and how many there are is the rank. together_with= a right side (a list, one number for each row, or rows)
        carries it along through the same row steps, which solves grid times x = right side by hand (with
        reduced=True). SymPy echelon_form, rref and rref_rhs on the numbers as exact fractions, exactly as they are
        typed (NumPy and SciPy have no row echelon form), for grids up to 12 x 12; a step that starts with a number
        below 1e-12 times the biggest number is said in a note, as it may be rounding; the fractions are printed
        and the answer is a new grid of decimals (with together_with=, a dict of the staircase form and the right
        side). Nothing changes in the grid. Also on an exact grid (sdata.number_grid(..., exactly=True)). As MATLAB
        rref, R pracma::rref.
        """
        from .._matrix_steps import on_decimals

        matrix = _exact(self._values, "find_staircase_form")
        right = None if together_with is None else matrix_of(together_with, "together_with=")
        with on_decimals():
            form, carried, pivots, how = staircase(matrix, reduced, right)
        say_staircase(form, carried, pivots, reduced, how, exact=False)
        _tiny_pivots(np.asarray(self._values, dtype=float), matrix)
        print("The answer is a new grid of these as decimals.")
        from .numbers import NumberGrid
        from .._matrix_steps import decimals

        found = NumberGrid(decimals(form, "find_staircase_form"))
        if carried is None:
            return found
        return {"staircase form": found, "right side": NumberGrid(decimals(carried, "find_staircase_form"))}

    def _number_step(self: _Same, axis: int, name, given: dict) -> _Same:
        values = np.asarray(self._values)
        word = f"do_{'row' if axis == 0 else 'column'}_step"
        if values.dtype.kind == "f" and np.isnan(values).any():
            raise SimplydataError(f"{word}() needs a number in every cell (no empty ones).")
        step = read_step(name, axis, given, values.shape[axis])
        kind = step["name"]
        shown = ""
        if kind in ("swap", "reorder"):
            order = list(range(values.shape[axis]))
            if kind == "swap":
                order[step["first"]], order[step["second"]] = order[step["second"]], order[step["first"]]
            else:
                order = step["order"]
            new = np.take(values, order, axis=axis)
        else:
            option = "by" if kind == "multiply" else "times"
            k = step[option]
            if not is_number(k) or not np.isfinite(k):
                raise SimplydataError(f"{option}= needs a number on a grid of numbers, such as {option}=0.5 (formula "
                                      f'text such as "1/3" works on an exact grid: sdata.number_grid(..., '
                                      "exactly=True)).")
            if kind == "multiply" and k == 0:
                raise SimplydataError('"multiply" needs by= a number other than 0 (multiplying by 0 loses the row, so '
                                      "it is not a row step).")
            new = values.astype(np.result_type(values, np.asarray(k)), copy=True)
            target = (step["first"], slice(None)) if axis == 0 else (slice(None), step["first"])
            if kind == "multiply":
                new[target] = np.multiply(new[target], k)
            else:
                source = (step["second"], slice(None)) if axis == 0 else (slice(None), step["second"])
                new[target] = np.add(new[target], np.multiply(k, new[source]))
            shown = say(k)
        said = step_words(step, axis, shown)
        print(f"{said}   ({NUMPY_STEPS[kind]}; on an exact grid {STEP_CALLS[(kind, axis)]}).")
        return self._change(said[0].lower() + said[1:], new)

    @friendly
    def do_row_step(self: _Same, name=None, rows=None, row=None, by=None, times=None, of_row=None, order=None) -> _Same:
        """One row step (a row operation): swap, multiply, add or reorder. grid.do_row_step("swap", rows=[0, 1])

        name= "swap" (rows=[0, 1]: the first two rows change places), "multiply" (row=1, by=0.5: every number of the
        row times a number other than 0), "add" (row=2, times=-2, of_row=0: row 2 becomes row 2 plus -2 times row 0)
        or "reorder" (order=[2, 0, 1]: the rows in a new order, every row once). Rows count from 0, as in Python. These are the steps of Gaussian
        elimination, done one at a time as on paper; find_staircase_form does them all. Rows count from 0. NumPy
        take, multiply and add; on an exact grid (sdata.number_grid(..., exactly=True)) SymPy elementary_row_op and
        permute_rows, where by= and times= may be fractions in quotes ("1/3"). The grid changes; undo with
        grid.undo(). As NumPy A[[0, 1]] = A[[1, 0]].
        """
        return self._number_step(0, name, {"rows": rows, "row": row, "by": by, "times": times, "of_row": of_row,
                                           "order": order})

    @friendly
    def do_column_step(self: _Same, name=None, columns=None, column=None, by=None, times=None, of_column=None,
                       order=None) -> _Same:
        """One column step: swap, multiply, add or reorder. grid.do_column_step("swap", columns=[0, 1])

        As do_row_step, on columns: name= "swap" (columns=[0, 1]), "multiply" (column=1, by=0.5), "add" (column=2,
        times=-2, of_column=0: column 2 becomes column 2 plus -2 times column 0) or "reorder" (order=[2, 0, 1]).
        Columns count from 0 at the left. NumPy take, multiply and add; on an exact grid SymPy elementary_col_op and
        permute_cols. The grid changes; undo with grid.undo().
        """
        return self._number_step(1, name, {"columns": columns, "column": column, "by": by, "times": times,
                                           "of_column": of_column, "order": order})

    @friendly
    def find_fact(self, name=None, row=None, column=None, letters=None):
        """One fact of a grid as a matrix: adjugate, cofactors, a minor ... grid.find_fact("adjugate")

        name= "adjugate" (the grid of cofactors turned round; grid times it is the determinant times the identity),
        "cofactors" (the grid of cofactors), "cofactor" and "minor" (row=, column=: the determinant left when that
        row and column are left out, with or without its sign), "minor grid" (row=, column=: the grid left),
        "characteristic polynomial" (det(x times identity - grid), whose roots are the eigenvalues; in the letter x,
        a formula), "row space" (rows that build every row of the grid), "left eigenvectors" (rows v with v times
        grid = eigenvalue times v; a table), "unit length" (a grid of one row or one column scaled to length 1) and,
        on an exact grid with letters, "jacobian" (letters=["x", "y"]: the slopes of a column of formulas by each
        letter, every letter in order of name without letters=). SymPy adjugate, cofactor_matrix, cofactor, minor,
        minor_submatrix, charpoly, rowspace, left_eigenvects, normalized and jacobian, on the numbers as exact
        fractions (NumPy and SciPy have none of them), for grids up to 12 x 12 (6 x 6 for left eigenvectors); the
        exact answer is printed, a grid or a number comes back in decimals. Nothing changes in the grid. Also on an
        exact grid, where every answer stays exact. As R pracma::adjoint, MATLAB adjoint, charpoly.
        """
        from .._formula import EXACTLY_HINT, Formula, _result_rows, float_of
        from .._matrix_steps import decimals
        from .numbers import NumberGrid

        key = read_fact(name)
        if key == "jacobian":
            raise SimplydataError('"jacobian" works on formulas with letters: sdata.number_grid([["x*y"], ["x + y"]], '
                                  'exactly=True).find_fact("jacobian", letters=["x", "y"]).')
        from .._matrix_steps import on_decimals

        matrix = _exact(self._values, "find_fact")
        with on_decimals():
            kind, answer, how = exact_fact(matrix, key, row, column, letters)
        say_fact(key, kind, answer, how + ", on the numbers as exact fractions", row, column)
        if kind == "grid":
            return NumberGrid(decimals(answer, "find_fact"))
        if kind == "eigenvectors":
            return _result_rows(eigenvector_rows(answer), False)
        if kind == "polynomial":
            return Formula(answer)
        return float_of(answer, "SymPy N", EXACTLY_HINT)

    # ---------------------------------------------------------------- M8
    def _insert_numbers(self: _Same, new, before, axis: int) -> _Same:
        step = "add_rows" if axis == 0 else "add_columns"
        noun = "row" if axis == 0 else "column"
        values = np.asarray(self._values)
        example = f"grid.{step}([[3, 4]])"
        if hasattr(new, "_matrix"):
            raise SimplydataError(f"{step}() on a grid of numbers needs numbers; to add exact cells, make this grid "
                                  "exact too: sdata.number_grid(..., exactly=True).")
        block = to_array(new, f"{step}()", example)
        if block.ndim == 1:  # one row (or one column)
            block = block.reshape(1, -1) if axis == 0 else block.reshape(-1, 1)
        elif block.ndim != 2:
            raise SimplydataError(f"{step}() needs the new {noun}s, each a list, such as {example}.")
        elif axis == 1 and not hasattr(new, "_values"):
            block = block.T  # each inner list is one column, top to bottom
        width = values.shape[1 - axis]
        size = block.shape[1 - axis]
        if size != width:
            raise SimplydataError(f"Each new {noun} needs {amount(width, 'cell')} (the grid has "
                                  f"{amount(width, 'column' if axis == 0 else 'row')}); it has {size}.")
        place = insert_place(before, values.shape[axis], "before_row" if axis == 0 else "before_column")
        room = values.astype(np.result_type(values, block), copy=False)
        found = np.insert(room, [place] * block.shape[axis], block, axis=axis)
        count = block.shape[axis]
        where = "at the end" if before is None else f"before {noun} {before}"
        print(f"Added {amount(count, noun)} {where} (NumPy insert); the grid is now {amount(found.shape[0], 'row')} by "
              f"{amount(found.shape[1], 'column')}.")
        return self._change(f"add {noun}s", found)

    @friendly
    def add_rows(self: _Same, rows=None, before_row=None) -> _Same:
        """Put new rows into the grid, at the end or before a row. grid.add_rows([[3, 4]], before_row=1)

        rows= the new rows, each a list with one number for each column (or another grid). Without before_row= they
        go at the end; before_row=1 puts them just before row 1, the second (rows count from 0, as NumPy insert). NumPy insert(axis=0); on an
        exact grid SymPy row_insert. The grid changes; undo with grid.undo(). As R rbind(), MATLAB [A(1, :); new;
        A(2:end, :)]. table.add_rows_from joins the rows of two tables.
        """
        return self._insert_numbers(rows, before_row, 0)

    @friendly
    def add_columns(self: _Same, columns=None, before_column=None) -> _Same:
        """Put new columns into the grid, at the right or before a column. grid.add_columns([[9, 9]], before_column=1)

        columns= the new columns, each a list with one number for each row, from the top down (or another grid,
        whose columns go in). Without before_column= they go at the right; before_column=1 puts them just before
        column 1, the second. NumPy insert(axis=1); on an exact grid SymPy col_insert. The grid changes; undo with grid.undo().
        As R cbind().
        """
        return self._insert_numbers(columns, before_column, 1)
