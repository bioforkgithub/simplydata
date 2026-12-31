"""Numbers and NumberGrid, and the words that make them: numbers(), number_grid(), make_random_numbers()."""

from __future__ import annotations

from .._typing import _Same

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..chart import Chart
    from ..table import Table

import math
import numbers as _nb
import sys

import numpy as np

from .._errors import SimplydataError, friendly, option_error
from .._errors import SimplydataFileNotFoundError, SimplydataIndexError, SimplydataTypeError
from .._positions import read_positions
from ._base import BaseNumbers, amount, check_seed, check_whole, is_number, plain, to_array, without_minus_zero
from .distribution_words import DistributionNumberWords
from .maths import MathsWords
from .picking import PickingWords, ReplacingWords
from .signal_words import SignalNumberWords, TimeSeriesNumberWords
from .smoothing_words import SmoothingNumberWords
from .filter_words import FilterNumberWords
from .fourier_words import FourierNumberWords
from .signal_words_2 import SignalNumberWords2  # families for 100 %, batches 17-18
from .peak_words import PeakNumberWords
from .summaries import GridSummaryWords, SummaryWords
from .more_number_words import MoreNumberWords, _short
from .numbers_2 import ChanceWords, RandomPickWords, SmoothOverWords  # NumPy + SciPy phase, batch 2
from ._base import NOT_GIVEN, Shape
from .numbers_3 import GridWords3, NumberWords3, SharedWords3
from .numbers_4 import GridWords4
from .solving_words import SolvingWords  # numbers finishing: solve_for and break_down (P41)
from .numpy_list_words import NumPyListWords, NumPySharedWords  # families for 100 %, batch 10 (plan section 2.4)
from .numpy_grid_words import NumPyGridWords  # families for 100 %, batches 11-12 (plan section 2.4)
from .image_words import ImageWords  # families for 100 %, batches 20-21: a grid as a picture (ndimage)
from .matrix_words import MatrixWords  # families for 100 %, batch 19: scipy.linalg on a grid
from .matrix_step_words import GridWords29  # batch 29 (approved by Manish 2026-11-28, M1-M8): SymPy's matrix steps
from .._exact_grid import GridWords26  # families for 100 %, batch 26: find_permanent, make_columns_orthogonal
from .number_theory_words import NumberTheoryWords  # families for 100 %, batch 26: number theory (G13)


class Numbers(RandomPickWords, ChanceWords, MoreNumberWords, PickingWords, MathsWords, SummaryWords, DistributionNumberWords, SignalNumberWords,
              TimeSeriesNumberWords, SmoothingNumberWords, FilterNumberWords, PeakNumberWords,
              FourierNumberWords, SignalNumberWords2, NumberWords3, NumberTheoryWords, SharedWords3, NumPyListWords,
              NumPySharedWords, BaseNumbers):
    """A list of numbers. Make one with sdata.number_list([3, 5, 2, 8]), then add steps: numbers.add(5)."""

    _is_simplydata_numbers = True
    _name = "numbers"
    _noun = "numbers"
    _OLD_WORDS = {**BaseNumbers._OLD_WORDS, "fill_empty": "fill_empty_numbers",
                  "show_first": "show_first_numbers", "show_last": "show_last_numbers",
                  "running_total": "turn_into_running_total", "keep_numbers": "keep_each_number_that",
                  "remove_numbers": "remove_each_number_that", "number_grid": "make_number_grid",
                  "spectrum_of": "find_spectrum", "autocorrelation_of": "find_autocorrelation",
                  "keep_frequencies": "keep_each_frequency_that",
                  "remove_frequencies": "remove_each_frequency_that", "find_peaks": "find_each_peak_that",
                  "find_dips": "find_each_dip_that", "fourier_transform": "take_fourier_transform",
                  "envelope": "find_envelope",}

    def _as_pandas(self, name="value", for_chart=False):
        import pandas as pd

        if not isinstance(name, str) or not name.strip():
            raise SimplydataError('name= needs a column name in quotes, like numbers.turn_into_table(name="marks").')
        return pd.DataFrame({name: self._values})

    @property
    def shape(self):
        """The size as NumPy gives it for a list of numbers, (how many,): numbers.shape (Python merge, 2026-12-02,
        as grid.shape); len(numbers) is the same number. numbers.shape() works too."""
        return Shape((int(self._values.size),))

    def _picking_help(self) -> str:
        return (
            "Numbers are picked as in Python, and positions count from 0 (0 is the first):\n"
            "    numbers[0]   or   numbers.get_number_at(0)     the first number\n"
            "    numbers[-1]  or   numbers.get_number_at(-1)    the last number\n"
            "    numbers[1:3]                          the numbers at positions 1 and 2, as a Python slice\n"
            "    numbers.keep_numbers_by_position(3, to=8)   the numbers at positions 3 to 8, both included\n"
            "    numbers[numbers > 5]                  the numbers where yes or no values say yes\n"
            "For a NumPy array, use numbers.as_numpy()."
        )

    def __repr__(self):
        from .._shown_once import echo_of_shown

        echo = echo_of_shown(self)  # the prompt's echo right after a show_ word showed it (decision D8)
        if echo is not None:
            return echo
        body = np.array2string(without_minus_zero(self._values), separator=", ", threshold=60)
        if self._values.dtype.kind == "b":
            return (f"simplydata yes or no values: {amount(self._values.size, 'value')}, "
                    f"{int(np.count_nonzero(self._values))} yes\n{body}")
        return f"simplydata numbers: {amount(self._values.size)}\n{body}"


_GRID_KEEP_NUMBERS = (
    "A grid keeps its rows and columns, so it cannot drop single numbers (the rows would end up with "
    "different lengths; that is why NumPy's g[g > 5] gives a flat list).\n"
    "For the numbers above 5 as a list:  grid.get_all_numbers().keep_each_number_that(is_above=5)\n"
    "To change them where they are:      grid.replace_each_number_that(is_above=5, with_value=0)\n"
    "To keep whole rows or columns:      grid.keep_rows_by_position(0, to=1)"
)


_ROWS_COMPARED = (
    "max(), min() and sorted() on a grid compare whole rows (Python looks at the first number of each row), so they "
    "would give a row, not a number. NumPy stops here too.\n"
    "The biggest number:          grid.find_biggest()\n"
    "The smallest number:         grid.find_smallest()\n"
    "The biggest in each column:  grid.find_biggest(in_each=\"column\")")
_ROWS_ADDED = (
    "sum() on a grid would join the rows end to end (Python adds lists that way), not add the numbers.\n"
    "The total of every number:   grid.find_total()\n"
    "The total of each column:    grid.find_total(in_each=\"column\")")


class _GridRow(list):
    """A row of a grid when looping (a plain list, as before), except that max(grid), min(grid), sorted(grid) and
    sum(grid) stop with a plain message instead of quietly giving a row or joined rows."""

    def _stop(self, other):
        if isinstance(other, list):
            raise SimplydataError(_ROWS_COMPARED)
        return NotImplemented

    __lt__ = __gt__ = __le__ = __ge__ = _stop

    # No __add__: row + [5] and row + row join lists as before. sum(grid) starts from 0, so __radd__ stops it.
    def __radd__(self, other):
        if is_number(other):
            raise SimplydataError(_ROWS_ADDED)
        return NotImplemented


class NumberGrid(ImageWords, MatrixWords, SmoothOverWords, ChanceWords, MoreNumberWords, ReplacingWords,
                 GridSummaryWords, MathsWords, GridWords3, GridWords4, SolvingWords, GridWords26, GridWords29,
                 SharedWords3,
                 NumPyGridWords, NumPySharedWords, BaseNumbers):
    """A grid of numbers in rows and columns. Make one with sdata.number_grid([[1, 2], [3, 4]])."""

    _is_simplydata_grid = True
    _name = "grid"
    _noun = "grid"
    _OLD_WORDS = {**BaseNumbers._OLD_WORDS, "show_first": "show_first_rows", "show_last": "show_last_rows",
                  "row": "get_row", "column": "get_column", "numbers": "get_all_numbers",}
    # grid.shape is no longer an old name: it gives the size like NumPy, Shape below (Manish, 2026-12-01)
    # Names people may try on a grid -> the grid word (they never run).
    _HINTS = {"keep_rows": "keep_rows_by_position", "remove_rows": "remove_rows_by_position",
              "keep_columns": "keep_columns_by_position", "remove_columns": "remove_columns_by_position",
              "where": "replace_each_number_that", "clip": "replace_each_number_that", "replace": "replace_each_number_that",
              "replace_values": "replace_each_number_that", "putmask": "replace_each_number_that", "delete": "remove_rows_by_position",
              "take": "keep_rows_by_position", "slice": "keep_rows_by_position",
              "keep_first_rows": "keep_rows_by_position", "keep_last_rows": "keep_rows_by_position",
              # numbers phase, batch 3: NumPy, SciPy, MATLAB and R names of the new grid words
              "take_along_axis": "get_numbers_from_each_row_at", "sub2ind": "get_numbers_at_pairs",
              "label": "find_each_patch_that", "sum_labels": "find_each_patch_that",
              "center_of_mass": "find_each_patch_that", "find_objects": "find_each_patch_that",
              "regionprops": "find_each_patch_that", "bwlabel": "find_each_patch_that",
              "bwconncomp": "find_each_patch_that", "clump": "find_each_patch_that", "zoom": "change_size_to",
              "resize": "change_size_to", "imresize": "change_size_to", "imrotate": "rotate",
              "expm": "take_matrix_exp", "matrix_exp": "take_matrix_exp", "null_space": "find_null_space",
              "null": "find_null_space",
              # numbers phase, batch 4: the matrix words
              "det": "find_determinant", "determinant": "find_determinant", "inv": "take_inverse",
              "inverse": "take_inverse", "eig": "find_eigenvalues",
              "eigvals": "find_eigenvalues", "eigvalsh": "find_eigenvalues", "eigenvals": "find_eigenvalues",
              "eigen": "find_eigenvalues", "eigenvalues": "find_eigenvalues", "nullspace": "find_null_space",
              # numbers finishing (P41): solving and breaking down
              "solve": "solve_for", "lstsq": "solve_for", "lsq_linear": "solve_for", "nnls": "solve_for",
              "lsqnonneg": "solve_for", "mldivide": "solve_for", "lu": "break_down", "qr": "break_down",
              "svd": "break_down", "cholesky": "break_down", "chol": "break_down", "schur": "break_down",
              "polar": "break_down", "ldl": "break_down", "hessenberg": "break_down", "hess": "break_down",
              "qz": "break_down", "decompose": "break_down", "decomposition": "break_down",
              "factorize": "break_down", "take_apart": "break_down",
              # families for 100 %, batches 11-12 (plan section 2.4): NumPy names of the new grid words
              "trace": "get_part", "diagonal": "get_part", "diag": "get_part", "triu": "get_part", "tril": "get_part",
              "fill_diagonal": "replace_part", "pad": "add_border", "matmul": "multiply_as_matrix_by",
              "dot": "multiply_as_matrix_by", "norm": "find_size", "rank": "find_rank", "matrix_rank": "find_rank",
              "cond": "find_condition_number", "orth": "find_column_space", "pinv": "take_inverse",
              "argwhere": "find_positions_where", "nonzero": "find_positions_where", "fft2": "take_fourier_transform",
              "dctn": "take_cosine_transform"}
    # Words that cannot work on a grid, with the reason and what to write instead.
    _POINTERS = {"keep_each_number_that": _GRID_KEEP_NUMBERS, "remove_each_number_that": _GRID_KEEP_NUMBERS,
                 "keep_numbers": _GRID_KEEP_NUMBERS, "remove_numbers": _GRID_KEEP_NUMBERS}

    def _as_pandas(self, name=None, for_chart=False):
        """A table with columns called "0", "1", ... (their positions, from 0 as in Python and pandas
        DataFrame(grid)); for charts the rows are numbered from 0 too."""
        import pandas as pd

        rows, columns = self._values.shape
        frame = pd.DataFrame(self._values, columns=[str(i) for i in range(columns)])
        if for_chart:
            frame.index = pd.RangeIndex(0, rows)
        return frame

    def _picking_help(self) -> str:
        return (
            "Numbers in a grid are picked as in Python and NumPy, and positions count from 0 (0 is the first):\n"
            "    grid[0, 1]   or   grid.get_number_at(row=0, column=1)   one number\n"
            "    grid[0]      or   grid.get_row(0)                       the first row, as numbers\n"
            "    grid[:, 1]   or   grid.get_column(1)                    the second column, as numbers\n"
            "    grid[1:5, 0:3]                        rows 1 to 4 and columns 0 to 2, as NumPy slices\n"
            "    grid.keep_rows_by_position(1, to=4).keep_columns_by_position(0, to=2)   the same, both ends included\n"
            "For a NumPy array, use grid.as_numpy()."
        )

    def __repr__(self):
        from .._shown_once import echo_of_shown

        echo = echo_of_shown(self)  # the prompt's echo right after a show_ word showed it (decision D8)
        if echo is not None:
            return echo
        rows, columns = self._values.shape
        body = np.array2string(without_minus_zero(self._values), separator=", ", threshold=200)
        if self._values.dtype.kind == "b":
            return (f"simplydata grid of yes or no values: {amount(rows, 'row')}, {amount(columns, 'column')}, "
                    f"{int(np.count_nonzero(self._values))} yes\n{body}")
        return f"simplydata number grid: {amount(rows, 'row')}, {amount(columns, 'column')}\n{body}"

    def __iter__(self):
        return iter(_GridRow(row) for row in self._values.tolist())  # one list per row

    # ------------------------------------------------------------------ looking
    @friendly
    def count_rows(self):
        """How many rows the grid has. grid.count_rows()"""
        return int(self._values.shape[0])

    @friendly
    def count_columns(self):
        """How many columns the grid has. grid.count_columns()"""
        return int(self._values.shape[1])

    @friendly
    def find_shape(self):
        """How many rows and columns, as (rows, columns). grid.find_shape()"""
        return tuple(int(n) for n in self._values.shape)

    @property
    def shape(self):
        """The size as NumPy gives it, (rows, columns): grid.shape (Python merge, 2026-12-01). grid.shape() works
        too."""
        return Shape(int(n) for n in self._values.shape)

    @friendly(renamed={"rows": "how_many", "n": "how_many"})  # reflex names #5 (Manish 2026-12-02): how_many= for every "how many"
    def show_first_rows(self, how_many=5):
        """Show the first rows and give them back as a new grid (as NumPy grid[:5]). grid.show_first_rows(5)

        how_many= is the number of rows, the first thing in the brackets (5 unless you say).
        """
        n = check_whole("show_first_rows", "show_first_rows()", how_many, "grid.show_first_rows(5)")
        from .._shown_once import SHOWN_ABOVE, mark_shown, repeat_of_shown  # D8: they give back what they show

        print(SHOWN_ABOVE if repeat_of_shown(self, n >= self._values.shape[0])
              else np.array2string(without_minus_zero(self._values[:n]), threshold=sys.maxsize, separator=", "))

        return mark_shown(self._like(np.array(self._values[:n])))

    @friendly(renamed={"rows": "how_many", "n": "how_many"})  # reflex names #5 (Manish 2026-12-02): how_many= for every "how many"
    def show_last_rows(self, how_many=5):
        """Show the last rows and give them back as a new grid (as NumPy grid[-5:]). grid.show_last_rows(5)

        how_many= is the number of rows, the first thing in the brackets (5 unless you say).
        """
        n = check_whole("show_last_rows", "show_last_rows()", how_many, "grid.show_last_rows(5)")
        size = self._values.shape[0]
        from .._shown_once import SHOWN_ABOVE, mark_shown, repeat_of_shown  # D8: they give back what they show

        print(SHOWN_ABOVE if repeat_of_shown(self, n >= size)
              else np.array2string(without_minus_zero(self._values[size - min(n, size):]), threshold=sys.maxsize, separator=", "))

        return mark_shown(self._like(np.array(self._values[size - min(n, size):])))

    def _position(self, step, value, option):
        n = self._values.shape[0 if option == "row" else 1]
        example = f"{step}(row=0, column=1)" if step == "get_number_at" else f"{step}(0)"
        if isinstance(value, str) and value.strip().lower() == "last" and n:
            return n - 1
        if not isinstance(value, (int, np.integer)) or isinstance(value, bool) or not -n <= value < n:
            # Python merge: a position of the wrong kind is a TypeError, one that is not there an IndexError
            whole = isinstance(value, (int, np.integer)) and not isinstance(value, bool)
            raise (SimplydataIndexError if whole else SimplydataTypeError)(
                f"{option}= needs a whole number from 0 to {n - 1} (or from -{n} to -1, from the end), or \"last\" "
                f"(this grid has {amount(n, option)}); "
                f"positions count from 0, as in Python, so 0 is the first and {n - 1} (or -1) the last."
                + self._example(example)
            )
        return int(value) % n

    @friendly
    def get_number_at(self, row=None, column=None):
        """The number at a row and column, counting from 0 as in Python. grid.get_number_at(row=0, column=1)

        As NumPy grid[0, 1]. -1 and "last" are the last row or column: grid.get_number_at(row=-1, column="last").
        """
        return plain(self._values[self._position("get_number_at", row, "row"),
                                  self._position("get_number_at", column, "column")])

    @friendly
    def get_row(self, position=None):
        """One row of the grid as new numbers, counting from 0: get_row(0) is the top row. grid.get_row(0)

        As NumPy grid[0]. grid.get_row(-1) and grid.get_row("last") are the bottom row.
        position= is the first thing in the brackets, from 0.
        """
        return Numbers(self._values[self._position("row", position, "row")].copy())

    @friendly
    def get_column(self, position=None):
        """One column of the grid as new numbers, counting from 0: get_column(0) is the left one. grid.get_column(0)

        As NumPy grid[:, 0]. grid.get_column(-1) and grid.get_column("last") are the right one.
        position= is the first thing in the brackets, from 0.
        """
        return Numbers(self._values[:, self._position("column", position, "column")].copy())

    @friendly
    def get_all_numbers(self):
        """All the numbers of the grid as a list, row by row (flatten). numbers = grid.get_all_numbers()"""
        return Numbers(self._values.ravel().copy())

    # ------------------------------------------------------------------ rows and columns by position
    def _grid_picked(self, step: str, positions, to, step_size, conditions: dict, axis: int):
        noun = "row" if axis == 0 else "column"
        example = f"grid.{step}(0, to=1)"
        if conditions:
            key = next(iter(conditions))
            if key in ("above", "below", "at_least", "at_most", "equal_to", "not_equal_to", "between",
                       "one_of", "is_empty"):
                raise SimplydataError(f".{step}() chooses {noun}s by their place, not by their values.\n"
                                      + _GRID_KEEP_NUMBERS)
            raise option_error(step, key, ["positions", "to", "step"])
        return read_positions(
            step, positions, to, step_size, self._values.shape[axis], noun=noun, count_noun=f"{noun}s",
            owner="The grid has", example=example, last_hint=f'grid.{step}("last")',
            after_hint=f"for another order list them, like [3, 2, 1]", name="grid",
        )

    def _grid_step(self, step: str, picked, axis: int, keep: bool):
        noun = "row" if axis == 0 else "column"
        total = self._values.shape[axis]
        if keep:
            chosen = picked.array()
        else:
            if len(picked) == total:
                raise SimplydataError(f"That would remove every {noun}. Keep at least one.\n"
                                      f"For example:  grid.{step}(1)")
            chosen = picked.kept_positions(total)
        new = np.take(self._values, chosen, axis=axis).copy()
        rows, columns = new.shape
        size = f"the grid is now {amount(rows, 'row')} by {amount(columns, 'column')}"
        if keep:
            said = f"Kept {picked.words()}{picked.in_order()} ({len(chosen)} of {amount(total, noun)}); {size}."
        else:
            said = f"Removed {picked.words()} ({len(picked)} of {amount(total, noun)}); {size}."
        print(said)
        if picked.note:
            print(picked.note.format(verb="kept" if keep else "removed"))
        if new.shape[axis] == 1:
            print(f"One {noun} is left, so this is still a grid; grid.get_{noun}(0) gives it as numbers.")
        verb = "keep" if keep else "remove"
        return self._change(f"{verb} {picked.short_words()}", new)

    @friendly
    def keep_rows_by_position(self: _Same, positions=None, to=None, step=None, **conditions) -> _Same:
        """Keep rows of the grid by their position, counting from 0 as in Python: a run, every n-th row, or a list.

        grid.keep_rows_by_position(0, to=1)
        Both ends are included; to="last" goes to the bottom; -1 is the bottom row; step=2 keeps every 2nd row; a
        list such as [1, 0] keeps those rows in that order. A block is two steps:
        grid.keep_rows_by_position(1, to=4).keep_columns_by_position(0, to=2), as NumPy g[1:5, 0:3].
        positions= is the first position of the run, or the list, the first thing in the brackets.
        """
        picked = self._grid_picked("keep_rows_by_position", positions, to, step, conditions, 0)
        return self._grid_step("keep_rows_by_position", picked, 0, keep=True)

    @friendly
    def remove_rows_by_position(self: _Same, positions=None, to=None, step=None, **conditions) -> _Same:
        """Remove rows of the grid by their position, counting from 0. grid.remove_rows_by_position(0)

        The same positions as keep_rows_by_position. As NumPy np.delete(g, 0, axis=0).
        positions= is the first position of the run, or a list, the first thing in the brackets. to= is the last
        position of the run (included), and step=2 removes every 2nd one of it.
        """
        picked = self._grid_picked("remove_rows_by_position", positions, to, step, conditions, 0)
        return self._grid_step("remove_rows_by_position", picked, 0, keep=False)

    @friendly
    def keep_columns_by_position(self: _Same, positions=None, to=None, step=None, **conditions) -> _Same:
        """Keep columns of the grid by their position, counting from 0 at the left. grid.keep_columns_by_position(1, to=2)

        The same positions as keep_rows_by_position: a run (to=, both ends included), every n-th (step=) or a list.
        As NumPy g[:, 1:3].
        positions= is the first position of the run, or the list, the first thing in the brackets.
        """
        picked = self._grid_picked("keep_columns_by_position", positions, to, step, conditions, 1)
        return self._grid_step("keep_columns_by_position", picked, 1, keep=True)

    @friendly
    def remove_columns_by_position(self: _Same, positions=None, to=None, step=None, **conditions) -> _Same:
        """Remove columns of the grid by their position, counting from 0 at the left. grid.remove_columns_by_position(0)

        The same positions as keep_columns_by_position. As NumPy np.delete(g, 0, axis=1).
        positions= is the first position of the run, or a list, the first thing in the brackets. to= is the last
        position of the run (included), and step=2 removes every 2nd one of it.
        """
        picked = self._grid_picked("remove_columns_by_position", positions, to, step, conditions, 1)
        return self._grid_step("remove_columns_by_position", picked, 1, keep=False)

    # ------------------------------------------------------------------ rows by a test on one column (P03)
    def _rows_where(self, step, column, given, keep):
        example = f"grid.{step}(column=2, is_above=0.5)"
        columns = self._values.shape[1]
        if not isinstance(column, (int, np.integer)) or isinstance(column, bool) or not -columns <= column < columns:
            raise SimplydataError(f"column= needs the position of the column, a whole number from 0 to {columns - 1} "
                                  f"(counting from 0, as in Python; grid columns have no names).\nFor example:  {example}")
        options = {_short(k): v for k, v in given.items()}
        test, words = Numbers(self._values[:, int(column) % columns])._condition(step, options, ())
        chosen = test if keep else np.logical_not(test)
        new = self._values[chosen]
        total = self._values.shape[0]
        verb = "Kept" if keep else "Removed"
        count = int(np.count_nonzero(test))
        print(f"{verb} {count} of {amount(total, 'row')} (column {column} {words}); the grid is now "
              f"{amount(new.shape[0], 'row')} by {amount(columns, 'column')}. "
              f"NumPy: grid[{'' if keep else '~'}(grid[:, {int(column) % columns}] test)]")
        return self._change(f"{'keep' if keep else 'remove'} rows where column {column} {words}", new)

    @friendly
    def keep_rows_where(self: _Same, column=None, *, is_above=NOT_GIVEN, is_below=NOT_GIVEN, is_at_least=NOT_GIVEN,
                        is_at_most=NOT_GIVEN, is_equal_to=NOT_GIVEN, is_not_equal_to=NOT_GIVEN, is_between=NOT_GIVEN,
                        is_one_of=NOT_GIVEN, is_empty=NOT_GIVEN) -> _Same:
        """Keep the rows whose number in one column passes a test. grid.keep_rows_where(column=2, is_above=0.5)

        column= is the position of the column, counting from 0 as in Python; the tests are those of table.keep_rows_where.
        NumPy: grid[grid[:, 2] > 0.5].
        The conditions, one at a time: is_above=, is_below=, is_at_least= and is_at_most= take a number (the last two
        include it), is_equal_to= and is_not_equal_to= one value, is_between=[low, high] a range with both ends,
        is_one_of=[...] a list, and is_empty=True finds the empty ones.
        """
        given = dict(is_above=is_above, is_below=is_below, is_at_least=is_at_least, is_at_most=is_at_most,
                     is_equal_to=is_equal_to, is_not_equal_to=is_not_equal_to, is_between=is_between,
                     is_one_of=is_one_of, is_empty=is_empty)
        return self._rows_where("keep_rows_where", column, given, keep=True)

    @friendly
    def remove_rows_where(self: _Same, column=None, *, is_above=NOT_GIVEN, is_below=NOT_GIVEN, is_at_least=NOT_GIVEN,
                          is_at_most=NOT_GIVEN, is_equal_to=NOT_GIVEN, is_not_equal_to=NOT_GIVEN, is_between=NOT_GIVEN,
                          is_one_of=NOT_GIVEN, is_empty=NOT_GIVEN) -> _Same:
        """Remove the rows whose number in one column passes a test. grid.remove_rows_where(column=0, is_empty=True)

        column= is the position of the column, counting from 0 as in Python. NumPy, for
        the rows with less than 4 in column 0: grid[~(grid[:, 0] < 4)].
        The conditions, one at a time: is_above=, is_below=, is_at_least= and is_at_most= take a number (the last two
        include it), is_equal_to= and is_not_equal_to= one value, is_between=[low, high] a range with both ends,
        is_one_of=[...] a list, and is_empty=True finds the empty ones.
        """
        given = dict(is_above=is_above, is_below=is_below, is_at_least=is_at_least, is_at_most=is_at_most,
                     is_equal_to=is_equal_to, is_not_equal_to=is_not_equal_to, is_between=is_between,
                     is_one_of=is_one_of, is_empty=is_empty)
        return self._rows_where("remove_rows_where", column, given, keep=False)

    # ------------------------------------------------------------------ changing the grid
    def replace_each_number_that(self, *args, **kwargs):
        """Replace a number, or every number that meets one condition; the grid keeps its rows and columns.

        grid.replace_each_number_that(is_below=4, with_value=0)
        with_value=None makes the numbers empty. As NumPy np.where(g < 4, 0, g) or g[g < 4] = 0.
        old= is the number to replace, the first thing in the brackets. The conditions, one at a time: is_above=,
        is_below=, is_at_least= and is_at_most= take a number (the last two include it), is_equal_to= and
        is_not_equal_to= one value, is_between=[low, high] a range with both ends, is_one_of=[...] a list, and
        is_empty=True finds the empty ones.
        """
        return ReplacingWords.replace_each_number_that(self, *args, **kwargs)

    replace_each_number_that.__wrapped__ = ReplacingWords.replace_each_number_that  # the same options in sdata.help()

    @friendly
    def swap_rows_and_columns(self: _Same) -> _Same:
        """Turn rows into columns and columns into rows (the transpose in maths).

        grid.swap_rows_and_columns()
        A grid of 2 rows and 3 columns becomes 3 rows and 2 columns.
        """
        return self._change("swap rows and columns", self._values.T.copy())

    @friendly
    def turn_into_table(self) -> Table:
        """Turn the grid into a simplydata table with columns "1", "2", ... grid.turn_into_table()"""
        from ..table import Table

        return Table(self._as_pandas())

    @friendly
    def start_chart(self) -> Chart:
        """Start a chart from this grid, for example a heatmap. grid.start_chart().draw_heatmap(with_numbers=True)"""
        from ..chart import chart

        return chart(self)


# ====================================================================== making numbers
_NUMBERS_EXAMPLE = "sdata.number_list([3, 5, 2, 8])   or   sdata.number_list(1, to=10)"


@friendly
def number_list(*values, to=None, step=None, how_many=None, channel=None, empty_values=None,
                spacing="even") -> Numbers:
    """Make a list of numbers.

    sdata.number_list([3, 5, 2, 8])              these numbers (or sdata.number_list(3, 5, 2, 8))
    sdata.number_list(1, to=10)                  1, 2, 3 ... 10 (the end is included)
    sdata.number_list(0, to=100, step=25)        0, 25, 50, 75, 100
    sdata.number_list(0, to=1, how_many=5)       5 numbers evenly spaced: 0, 0.25, 0.5, 0.75, 1
    sdata.number_list(10, to=1)                  counting down: 10, 9 ... 1
    sdata.number_list(1, to=1000, how_many=4, spacing="log")   1, 10, 100, 1000: each the one before times the same
                                                 factor (NumPy geomspace; NumPy logspace gives the same from powers)
    sdata.number_list("call.wav", channel=0)      the readings of a sound file, scaled to -1 to 1 (they remember their time step)
    sdata.number_list("readings.txt", empty_values=[-999])   one column of numbers from a text file (.txt, .csv, .tsv,
                                                 .dat); empty_values= are the markers that mean "no reading" (only
                                                 those: other text, "NA" too, is refused; pandas read_csv)
    sdata.number_list("readings.npy")             a NumPy file of one list of numbers (NumPy np.load, which never
                                                 reads Python objects); numbers.save("readings.npy") writes one
    None or NaN in a list is an empty (missing) value.
    """
    if len(values) == 1 and isinstance(values[0], str) and values[0].lower().endswith(".npy"):
        if to is not None or step is not None or how_many is not None or channel is not None or \
                empty_values is not None:
            raise SimplydataError("to=, step=, how_many=, channel= and empty_values= do not go with a .npy file.")
        return Numbers(_read_npy(values[0], "sdata.number_list()", 1))
    if len(values) == 1 and isinstance(values[0], str) and values[0].lower().endswith(_TEXT_ENDINGS):
        if to is not None or step is not None or how_many is not None or channel is not None:
            raise SimplydataError("to=, step=, how_many= and channel= do not go with a text file.")
        return _read_text_numbers(values[0], empty_values)
    if empty_values is not None:
        raise SimplydataError('empty_values= goes with a file, such as sdata.number_list("readings.txt", '
                              'empty_values=[-999]).')
    if len(values) == 1 and isinstance(values[0], str) and values[0].lower().endswith(".wav"):
        return _read_wav(values[0], channel)
    if channel is not None:
        raise SimplydataError('channel= goes with a .wav file, such as sdata.number_list("call.wav", channel=0).')
    if len(values) == 1 and not is_number(values[0]):
        if to is not None or step is not None or how_many is not None:
            raise SimplydataError(
                "to=, step= and how_many= go with a starting number, like sdata.number_list(1, to=10).\n"
                "For a list of your own numbers, write just the list: sdata.number_list([3, 5, 2, 8])"
            )
        arr = to_array(values[0], "sdata.number_list()", _NUMBERS_EXAMPLE)
        if arr.ndim != 1:
            raise SimplydataTypeError(
                "sdata.number_list() makes one list of numbers. For rows and columns, use "
                "sdata.number_grid([[1, 2], [3, 4]])."
            )
        return Numbers(arr)
    if not values:
        raise SimplydataError(f"sdata.number_list() needs some numbers.\nFor example:  {_NUMBERS_EXAMPLE}")
    if spacing not in ("even", "log"):
        from .._errors import choice_error

        raise choice_error("number_list", "spacing", spacing, ["even", "log"])
    if spacing == "log":
        if len(values) != 1 or to is None or step is not None:
            raise SimplydataError('spacing="log" goes with a start, to= and how_many=, such as '
                                  'sdata.number_list(1, to=1000, how_many=4, spacing="log").')
        from .numpy_list_words import log_spaced

        for name, value in (("the starting number", values[0]), ("to=", to)):
            if not is_number(value) or not math.isfinite(value):
                raise SimplydataError(f"{name} needs to be a number.")
        made = log_spaced(values[0], to, None if how_many is None else check_whole(
            "numbers", "how_many=", how_many, 'sdata.number_list(1, to=1000, how_many=4, spacing="log")'))
        print(f"{amount(made.size)} from {say_number(values[0])} to {say_number(to)}, each the one before times the "
              "same factor (NumPy geomspace).")
        return Numbers(made)
    if len(values) == 1 and to is not None:
        return Numbers(_counting(values[0], to, step, how_many))
    if to is not None or step is not None or how_many is not None:
        raise SimplydataError(
            "to=, step= and how_many= go with one starting number, like sdata.number_list(1, to=10)."
        )
    if len(values) == 1:
        n = say_number(values[0])
        raise SimplydataError(
            f"sdata.number_list({n}) is only one number. For a list with just that number write "
            f"sdata.number_list([{n}]);\nto count up to it write sdata.number_list(1, to={n})."
        )
    return Numbers(to_array(list(values), "sdata.number_list()", _NUMBERS_EXAMPLE))


_TEXT_ENDINGS = (".txt", ".csv", ".tsv", ".dat")


def _read_npy(file_name, step, ndim):
    """A .npy file for number_list (ndim 1) or number_grid (ndim 2): NumPy np.load(allow_pickle=False). A file of
    another shape stops with the word that reads it (J13: never flattened without a word)."""
    from .block_files import _numbers_only, load_npy

    from ._base import _bad_item

    array, name, path = load_npy(file_name, step)
    _numbers_only(array, path.name)
    if array.dtype.kind == "b":  # the rule for True/False given as a NumPy list: refused, with the same advice
        raise _bad_item(True, step, _NUMBERS_EXAMPLE if ndim == 1 else _GRID_EXAMPLE)
    if array.ndim != ndim:
        maker = {1: "sdata.number_list", 2: "sdata.number_grid"}
        better = maker.get(array.ndim, "sdata.number_block")
        raise SimplydataError(f'"{path.name}" holds {"a grid" if array.ndim == 2 else f"{array.ndim} directions" if array.ndim > 2 else "a list"} of '
                              f"numbers (shape {tuple(array.shape)}), and {step} makes "
                              f"{'one list' if ndim == 1 else 'a grid'}. Read it with {better}(\"{path.name}\")"
                              + (f', or sdata.number_block("{path.name}")' if better != "sdata.number_block" else "")
                              + ".")
    print(f"Read {array.size} numbers in the shape {tuple(array.shape)} from {path.name} (NumPy np.load, "
          "allow_pickle=False).")
    return np.array(array)


def _read_text_numbers(file_name, empty_values=None) -> Numbers:
    """One column of numbers from a local text file: pandas read_csv(header=None, na_values=empty_values).

    Separated by commas (.csv), tabs (.tsv) or spaces (.txt, .dat). A first line that is not a number is taken as the
    column's name. Web addresses are refused: simplydata opens only the file you name; it never downloads or sends anything.
    """
    import pandas as pd

    from .block_files import local_path

    path = local_path(file_name, "sdata.number_list()")
    if not path.is_file():
        from .._data import _missing_file_error

        raise _missing_file_error(path)
    markers = None
    if empty_values is not None:
        markers = [empty_values] if is_number(empty_values) or isinstance(empty_values, str) else empty_values
        if not isinstance(markers, (list, tuple, set)) or not markers or not all(
                is_number(v) or isinstance(v, str) for v in markers):
            raise SimplydataError('empty_values= is a list of the markers that mean "no value" in your file, such as '
                                  'empty_values=[-999] or ["NA", -999].')
        markers = list(markers)
    ending = path.suffix.lower()
    sep = {".csv": ",", ".tsv": "\t"}.get(ending, r"\s+")
    # keep_default_na=False: only the markers you give mean "no value" (pandas would also take "NA", "null", "n/a"
    # ... by itself), so other text among the numbers is refused with the line to write
    options = dict(sep=sep, header=None, na_values=markers, keep_default_na=False, skip_blank_lines=True)
    frame = pd.read_csv(path, **options)
    header = None
    if len(frame) and not _is_number_text(frame.iloc[0, 0]):
        frame = pd.read_csv(path, **{**options, "header": 0})
        header = str(frame.columns[0])
    if frame.shape[1] != 1:
        raise SimplydataError(f'"{path.name}" has {frame.shape[1]} columns; sdata.number_list() reads one. For several '
                              f'columns use sdata.table("{path.name}").')
    column = pd.to_numeric(frame.iloc[:, 0], errors="coerce")
    text = int(column.isna().sum() - frame.iloc[:, 0].isna().sum())
    if text:
        bad = frame.iloc[:, 0][column.isna() & frame.iloc[:, 0].notna()].iloc[0]
        raise SimplydataError(f'"{path.name}" has text among its numbers, such as "{bad}". Name the markers for '
                              f'"no value":  sdata.number_list("{path.name}", empty_values=["{bad}"])')
    arr = to_array(column.to_numpy(), "sdata.number_list()", _NUMBERS_EXAMPLE)
    empty = int(np.isnan(arr).sum()) if arr.dtype.kind == "f" else 0
    print(f"{amount(arr.size)} from {path.name}" + (f' (the first line, "{header}", is the name)' if header else "")
          + (f"; {empty} {'is' if empty == 1 else 'are'} empty" if empty else "")
          + (f" (the markers {', '.join(map(str, markers))} mean no value)" if markers else "")
          + f". pandas read_csv(header=None{', na_values=' + repr(markers) if markers else ''})")
    return Numbers(arr)


def _is_number_text(value) -> bool:
    if is_number(value):
        return True
    try:
        float(str(value))
        return True
    except ValueError:
        return value is None or (isinstance(value, float) and np.isnan(value))


def _wav_header(file_name):
    """(bits per sample, kind) from the file's header: Python's wave module reads whole-number (PCM) files;
    a file it cannot read is taken as floating point (SciPy reads those)."""
    import wave

    try:
        with wave.open(file_name, "rb") as w:
            return w.getsampwidth() * 8, "whole"
    except (wave.Error, EOFError):
        return None, "float"


def _read_wav(file_name, channel=None):
    """A .wav file as Numbers scaled to -1 to 1 (SciPy io.wavfile), remembering its time step.

    Whole-number (PCM) files are divided by 2^(bits - 1) (8-bit files, stored from 0 to 255, have 128
    taken off first), so every file comes back on the same -1 to 1 scale, as MATLAB audioread and
    Python soundfile give. R tuneR::readWave keeps the whole numbers; the same values in R:
    w <- tuneR::readWave(file); (w@left - (w@bit == 8) * 128) / 2^(w@bit - 1).
    Floating-point files are kept as they are. SciPy reads 24-bit files into 32-bit whole numbers
    (shifted up by 8 bits), so the header (Python's wave module) tells 24-bit from 32-bit.
    """
    from scipy.io import wavfile

    try:
        rate, data = wavfile.read(file_name)
    except FileNotFoundError:
        raise SimplydataFileNotFoundError(f'There is no file called "{file_name}".') from None
    except ValueError as error:
        raise SimplydataError(f'"{file_name}" could not be read as a .wav file ({error}).') from None
    channels = 1 if data.ndim == 1 else data.shape[1]
    chosen = 0 if channel is None else channel
    if isinstance(chosen, bool) or not isinstance(chosen, int) or not 0 <= chosen < channels:
        raise SimplydataError(f"channel= needs a whole number from 0 to {channels - 1}, counting from 0 as in Python "
                              f"(the file has {channels}).")
    values = data if data.ndim == 1 else data[:, chosen]
    bits, kind = _wav_header(file_name)
    x = np.asarray(values, dtype=float)
    if data.dtype.kind == "f":
        bits, scaling = data.dtype.itemsize * 8, "floating point, kept as they are"
    else:
        bits = bits or data.dtype.itemsize * 8
        stored = data.dtype.itemsize * 8  # SciPy's container: 24-bit samples sit in the top of 32 bits
        if data.dtype.kind == "u":
            x = x - 2.0 ** (stored - 1)
        x = x / 2.0 ** (stored - 1)
        scaling = (f"whole numbers, scaled to -1 to 1 (divided by 2^{bits - 1}"
                   + (", after taking off 128" if data.dtype.kind == "u" else "") + ")")
    nums = Numbers(x)
    nums._time_step = 1.0 / rate
    print(f"{rate:,} readings per second (time step {1 / rate:.3g} s), {len(values) / rate:.3g} seconds, "
          f"{bits}-bit {scaling}, channel {chosen} of {channels}.")
    return nums


def say_number(value) -> str:
    from ._base import say

    return say(value)


def _counting(start, to, step, how_many) -> np.ndarray:
    example = "sdata.number_list(1, to=10)   or   sdata.number_list(0, to=1, how_many=5)"
    for name, value in (("the starting number", start), ("to=", to)):
        if not is_number(value) or not math.isfinite(value):
            raise SimplydataError(f"{name} needs to be a number.\nFor example:  {example}")
    if step is not None and how_many is not None:
        raise SimplydataError(
            "Give step= (the gap between numbers) or how_many= (how many numbers), not both.\n"
            "For example:  sdata.number_list(0, to=100, step=25)   or   sdata.number_list(0, to=1, how_many=5)"
        )
    if how_many is not None:
        n = check_whole("numbers", "how_many=", how_many, "sdata.number_list(0, to=1, how_many=5)")
        return np.linspace(start, to, n)
    if step is None:
        step = 1 if to >= start else -1
    if not is_number(step) or step == 0 or not math.isfinite(step):
        raise SimplydataError(f"step= needs a number that is not 0, like step=2.\nFor example:  sdata.number_list(0, to=100, step=25)")
    if (to - start) * step < 0:
        raise SimplydataError(
            f"Going from {say_number(start)} to {say_number(to)} with step={say_number(step)} never gets there.\n"
            f"To count {'down' if to < start else 'up'}, use step={say_number(-step)}."
        )
    n = int(math.floor((to - start) / step + 1e-9)) + 1
    if all(isinstance(v, _nb.Integral) for v in (start, step)):
        return start + step * np.arange(n, dtype=np.int64)
    return start + step * np.arange(n, dtype=np.float64)


def _has_exact(of) -> bool:
    """Whether of= of kind="blocks" holds an exact grid (sdata.number_grid(..., exactly=True))."""
    from .._exact_grid import ExactGrid

    return isinstance(of, (list, tuple)) and any(
        isinstance(g, ExactGrid) for row in of if isinstance(row, (list, tuple)) for g in row)


_GRID_EXAMPLE = "sdata.number_grid([[1, 2], [3, 4]])   or   sdata.number_grid(rows=3, columns=4, filled_with=0)"
EXAMPLE_KIND = 'sdata.number_grid(kind="toeplitz", first_column=[1, 2, 3])'


@friendly
def number_grid(values=None, rows=None, columns=None, filled_with=0, kind=None, size=None, first_column=None,
                first_row=None, last_row=None, of=None, shifted_by=0, survival=None, axis=None, by_degrees=None,
                from_formula=None, exactly=False) -> NumberGrid:
    """Make a grid of numbers in rows and columns.

    sdata.number_grid([[1, 2, 3], [4, 5, 6]])            from rows of numbers (2 rows, 3 columns)
    sdata.number_grid(rows=3, columns=4, filled_with=0)  a grid of 0s (filled_with=1 for 1s, or any number)
    sdata.number_grid([1, 2, 3, 4, 5, 6], columns=3)     a list cut into rows of 3
    sdata.number_grid(kind="toeplitz", first_column=[1, 2, 3])   a special grid: kind= "identity" (size=, NumPy eye),
        "diagonal" (from the numbers, NumPy diag), "ones below diagonal" (NumPy tri), "vandermonde", "blocks" and
        "block diagonal" (of= grids), "toeplitz", "hankel", "circulant" (first_column=, first_row=, last_row=),
        "companion", "fiedler companion", "fiedler", "convolution", "hadamard", "hilbert", "inverse hilbert",
        "pascal", "lower pascal", "upper pascal", "inverse pascal", "leslie" (first_row= births, survival=),
        "helmert" (size=; SciPy linalg) and "rotation" (axis="x", by_degrees=30: a counterclockwise turn round the
        axis, SymPy rot_ccw_axis1-3). "blocks" with an exact grid among of= gives an exact grid (SymPy hstack and
        vstack).
        shifted_by=1 moves a diagonal one place up, -1 down.
    sdata.number_grid(from_formula="row * column", rows=3, columns=4)   each cell from a formula of its row and
        column, counting from 0 as in Python (NumPy fromfunction)
    sdata.number_grid([[1, "1/3"], ["a", 2]], exactly=True)   an exact grid (SymPy Matrix; needs
                                                 simplydata[exact]): fractions stay fractions and a cell may be a
                                                 formula with letters, up to 12 x 12
    sdata.number_grid(table)                     a table of numbers as a grid, one row for each row and one column
                                                 for each column (pandas DataFrame.to_numpy); then
                                                 grid.multiply_as_matrix_by does what pandas DataFrame.dot does
    values= is the first thing in the brackets: the rows of numbers, a list or a table.
    """
    if not isinstance(exactly, bool):
        raise SimplydataError("exactly= should be True or False.")
    if exactly:  # families for 100 %, batch 26 (plan section 2.10, approved by Manish 2026-11-28)
        if rows is not None or columns is not None:
            raise SimplydataError("exactly=True takes rows of cells, such as sdata.number_grid([[1, \"1/3\"], "
                                  "[\"a\", 2]], exactly=True); leave out rows= and columns=.")
        others = {"kind": kind, "from_formula": from_formula, "size": size, "first_column": first_column,
                  "first_row": first_row, "last_row": last_row, "of": of, "survival": survival, "axis": axis,
                  "by_degrees": by_degrees}
        given_too = [name + "=" for name, value in others.items() if value is not None] + (
            ["shifted_by="] if shifted_by else [])
        if isinstance(filled_with, bool) or not (isinstance(filled_with, (int, float)) and filled_with == 0):
            given_too.append("filled_with=")  # an exact grid is made from your cells only (review of numbers-int-2)
        if given_too:
            raise SimplydataError(f"exactly=True makes a grid from your rows of cells; leave out {', '.join(given_too)}"
                                  " (for a special grid, use kind= without exactly=).")
        from .._exact_grid import exact_grid

        return exact_grid(values)
    if kind == "blocks" and _has_exact(of):  # batch 29 (approved by Manish 2026-11-28, M7): exact blocks
        from .._matrix_steps import blocks

        given_too = [name + "=" for name, value in {"values": values, "rows": rows, "columns": columns, "size": size,
                                                    "from_formula": from_formula}.items() if value is not None]
        if given_too:
            raise SimplydataError(f'kind="blocks" takes of= only; leave out {", ".join(given_too)}.')
        return blocks(of)
    if kind is not None or from_formula is not None:
        from .special_grids import grid_from_formula, say_kind, special_grid

        if kind is not None and from_formula is not None:
            raise SimplydataError("Give kind= or from_formula=, not both.")
        if from_formula is not None:
            found = grid_from_formula(from_formula, rows, columns)
            print(f"A grid of {amount(found.shape[0], 'row')} and {amount(found.shape[1], 'column')} from "
                  f"{from_formula!r}, with row and column counting from 0 (NumPy fromfunction).")
            return NumberGrid(found)
        found, how = special_grid(kind, values, rows=rows, columns=columns, size=size, first_column=first_column,
                                  first_row=first_row, last_row=last_row, of=of, shifted_by=shifted_by,
                                  survival=survival, axis=axis, by_degrees=by_degrees)
        print(say_kind(kind, found, how))
        found = np.asarray(found)
        if found.dtype.kind in "iu":
            found = found.astype(np.int64)
        return NumberGrid(found)
    given = {"size": size, "first_column": first_column, "first_row": first_row, "last_row": last_row, "of": of,
             "survival": survival, "axis": axis, "by_degrees": by_degrees}
    extra = [name for name, value in given.items() if value is not None] + (["shifted_by"] if shifted_by else [])
    if extra:
        raise SimplydataError(f"{', '.join(n + '=' for n in extra)} go with kind=, such as {EXAMPLE_KIND}.")
    for option, value in (("rows=", rows), ("columns=", columns)):
        if value is not None:
            check_whole("make_number_grid", option, value, _GRID_EXAMPLE, smallest=1)
    if isinstance(values, str) and values.lower().endswith(".npy"):  # NumPy gaps B3: a NumPy file of a grid
        if rows is not None or columns is not None:
            raise SimplydataError("rows= and columns= do not go with a .npy file: it keeps its own shape.")
        return NumberGrid(_read_npy(values, "sdata.number_grid()", 2))
    if values is None:
        if rows is None or columns is None:
            raise SimplydataError(f"sdata.number_grid() needs your numbers, or rows= and columns=.\nFor example:  {_GRID_EXAMPLE}")
        if filled_with is not None and not is_number(filled_with):
            raise SimplydataError(
                "filled_with= needs a number, like filled_with=0 (or None for empty values).\n"
                f"For example:  {_GRID_EXAMPLE}"
            )
        fill = np.nan if filled_with is None else filled_with
        return NumberGrid(np.full((int(rows), int(columns)), fill))
    from_table = _grid_from_table(values, rows, columns)  # families for 100 %, batch 31 (T13)
    if from_table is not None:
        return NumberGrid(from_table)
    arr = to_array(values, "sdata.number_grid()", _GRID_EXAMPLE)
    if arr.ndim == 2:
        if rows is not None or columns is not None:
            raise SimplydataError(
                "Your numbers already have rows, so leave out rows= and columns=.\n"
                "For example:  sdata.number_grid([[1, 2, 3], [4, 5, 6]])"
            )
        return NumberGrid(arr)
    if arr.ndim != 1:
        raise SimplydataError(f"sdata.number_grid() needs rows of numbers.\nFor example:  {_GRID_EXAMPLE}")
    if rows is None and columns is None:
        raise SimplydataError(
            "To make a grid from one list, say how many columns (or rows) it should have.\n"
            "For example:  sdata.number_grid([1, 2, 3, 4, 5, 6], columns=3)"
        )
    size = arr.size
    rows = rows if rows is not None else (size // columns if size % columns == 0 else None)
    columns = columns if columns is not None else (size // rows if rows and size % rows == 0 else None)
    if rows is None or columns is None or rows * columns != size:
        raise SimplydataError(
            f"{amount(size)} cannot fill that grid exactly. "
            "The number of rows times the number of columns must equal how many numbers you have.\n"
            "For example, 6 numbers make 2 rows of 3:  sdata.number_grid([1, 2, 3, 4, 5, 6], columns=3)"
        )
    return NumberGrid(arr.reshape(int(rows), int(columns)))


def _grid_from_table(values, rows, columns):
    """sdata.number_grid(table): the numbers of a simplydata table (or a pandas or Polars table), or None for
    anything else. Every column must hold numbers (or True and False, as 1 and 0); an empty cell is an empty number.
    pandas DataFrame.to_numpy(dtype=float) on both engines."""
    import pandas as pd

    from ..table.table import Table

    if isinstance(values, Table):
        frame = values._frame
    else:
        try:
            import narwhals as nw

            if not isinstance(values, pd.DataFrame) and type(values).__module__.split(".")[0] != "polars":
                return None
            frame = nw.from_native(values, eager_only=True)
        except TypeError:
            return None
    if rows is not None or columns is not None:
        raise SimplydataError("A table already has rows and columns, so leave out rows= and columns=.\n"
                              "For example:  grid = sdata.number_grid(table)")
    import narwhals as nw

    from ..table.text_date_words import yes_no_object_columns

    # a pandas column of True, False and empty cells is held as objects (Polars: Boolean): 1, 0 and empty on both
    yes_no = yes_no_object_columns(frame, [name for name, kind in frame.schema.items() if kind == nw.Object])
    other = [name for name, kind in frame.schema.items()
             if not (kind.is_numeric() or kind == nw.Boolean) and name not in yes_no]
    if other:
        raise SimplydataError(f"A grid holds numbers only, and the table has columns that do not: "
                              f"{', '.join(map(str, other[:5]))}{' ...' if len(other) > 5 else ''}. Keep the number "
                              f'columns first: table.keep_columns(of_kind="number"), then sdata.number_grid(table).')
    if not frame.columns or not len(frame):
        raise SimplydataError("The table is empty, so there is nothing to make a grid of.")
    found = frame.to_pandas().to_numpy(dtype=float, na_value=np.nan)  # pandas DataFrame.to_numpy
    names = ", ".join(map(str, frame.columns[:6])) + (" ..." if len(frame.columns) > 6 else "")
    print(f"A grid of {amount(found.shape[0], 'row')} and {amount(found.shape[1], 'column')} from the table, one "
          f"grid column for each table column ({names}; pandas DataFrame.to_numpy).")
    return found


@friendly(renamed={"seed": "with_seed"})
def make_random_numbers(how_many=None, between=None, average=None, standard_deviation=None,
                        whole_numbers=False, with_seed=None, rows=None, columns=None, of_shape=None):
    """Make random numbers; give with_seed= to get the same numbers every time.

    sdata.make_random_numbers(how_many=10, between=[0, 1], with_seed=1)
        any number from 0 up to 1, each equally likely (a uniform distribution)
    sdata.make_random_numbers(how_many=10, between=[1, 6], whole_numbers=True, with_seed=1)
        whole numbers from 1 to 6, both ends included, like rolling a dice
    sdata.make_random_numbers(how_many=100, average=50, standard_deviation=10, with_seed=1)
        numbers that bunch around the average in a bell shape (a normal distribution);
        about 2 in 3 land within one standard deviation of the average
    rows= and columns= in place of how_many= give a grid; of_shape=(24, 8, 12) gives a block with any number of
    directions (named as sdata.number_block names them).
    """
    example = "sdata.make_random_numbers(how_many=10, between=[0, 1], with_seed=1)"
    with_seed = check_seed(with_seed, example)
    if not isinstance(whole_numbers, bool):
        raise SimplydataError(f"whole_numbers= needs True or False (no quotes).\nFor example:  {example}")
    if of_shape is not None:
        if how_many is not None or rows is not None or columns is not None:
            raise SimplydataError("Give of_shape= for a block, or how_many= for a list, or rows= and columns= for a "
                                  f"grid: one of them.\nFor example:  {example}")
        if isinstance(of_shape, _nb.Integral) and not isinstance(of_shape, bool):
            of_shape = (of_shape,)
        if (not isinstance(of_shape, (tuple, list)) or not of_shape
                or not all(isinstance(n, _nb.Integral) and not isinstance(n, bool) and n >= 1 for n in of_shape)):
            raise SimplydataError("of_shape= needs the size of each direction in brackets, such as (24, 8, 12).\n"
                                  "For example:  sdata.make_random_numbers(of_shape=(24, 8, 12), with_seed=1)")
        how_many = tuple(int(n) for n in of_shape)
    if how_many is not None and (rows is not None or columns is not None):
        raise SimplydataError(
            "Give how_many= for a list, or rows= and columns= for a grid, not both.\n"
            f"For example:  {example}"
        )
    if isinstance(how_many, tuple):
        size = how_many
    elif how_many is not None:
        size = check_whole("random_numbers", "how_many=", how_many, example)
    elif rows is not None and columns is not None:
        size = (check_whole("random_numbers", "rows=", rows, example, smallest=1),
                check_whole("random_numbers", "columns=", columns, example, smallest=1))
    else:
        raise SimplydataError(
            "sdata.make_random_numbers() needs how_many= (or rows= and columns= for a grid).\n"
            f"For example:  {example}"
        )
    bell = average is not None or standard_deviation is not None
    if bell and between is not None:
        raise SimplydataError(
            "Give between=[low, high] for numbers spread evenly, or average= and standard_deviation= for a "
            "bell shape (normal distribution), not both.\n"
            "For example:  sdata.make_random_numbers(how_many=100, average=50, standard_deviation=10, with_seed=1)"
        )
    rng = np.random.default_rng(with_seed)
    if bell:
        bell_example = "sdata.make_random_numbers(how_many=100, average=50, standard_deviation=10, with_seed=1)"
        if not is_number(average) or not is_number(standard_deviation) or standard_deviation < 0:
            raise SimplydataError(
                "A bell shape needs both average= and standard_deviation= as numbers "
                f"(the standard deviation cannot be below 0).\nFor example:  {bell_example}"
            )
        if whole_numbers:
            raise SimplydataError(
                "whole_numbers=True goes with between=[low, high]. For a bell shape, round afterwards: "
                "numbers.round_to(0)."
            )
        values = rng.normal(average, standard_deviation, size)
    else:
        low, high = _two_numbers(between if between is not None else [0, 1], example)
        if whole_numbers:
            if not all(float(v).is_integer() for v in (low, high)):
                raise SimplydataError(
                    "whole_numbers=True needs whole numbers in between=, like between=[1, 6]."
                )
            values = rng.integers(int(low), int(high), size, endpoint=True)
        else:
            values = rng.uniform(low, high, size)
    if of_shape is not None:
        from .blocks import NumberBlock

        block = NumberBlock(values)
        print(f"A block of {block._shape_words()} random numbers"
              + (f" (seed {with_seed})" if with_seed is not None else "; no seed: different each run, add with_seed=1 "
                 "to repeat it") + ". NumPy random.default_rng")
        return block
    return NumberGrid(values) if isinstance(size, tuple) else Numbers(values)


def _two_numbers(between, example):
    if (isinstance(between, (str, bytes)) or not isinstance(between, (list, tuple)) or len(between) != 2
            or not all(is_number(v) and math.isfinite(v) for v in between)):
        raise SimplydataError(f"between= needs two numbers in square brackets: the lowest and the highest.\nFor example:  {example}")
    return sorted(between)
