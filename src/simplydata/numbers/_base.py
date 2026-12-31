"""The heart of simplydata numbers: a list of numbers, or a grid of them.

Numbers live in a NumPy array. Every step that changes them goes through self._change(...),
which remembers the numbers as they were before. That gives undo(), show_steps() and
start_again() for free, exactly like tables.

Two ways to do maths, on purpose:

* symbols make NEW numbers, like maths on paper:   bigger = numbers + 5
* words CHANGE the numbers you have (with undo):   numbers.add(5)

Both use the same calculation underneath, so they always give the same answer.

Rules shared by every word (the same as tables):

* an "empty" value is NaN (missing). Summaries skip empty values and say how many.
* a calculation with no answer (dividing by 0, the square root of a negative number,
  the log of 0) gives an empty value and a short note, never a crash or "inf".
* positions count from 0, as in Python: numbers[0] and numbers.get_number_at(0) are the first number,
  -1 the last, and chart.draw_lines([3, 5, 2]) puts the first number at x = 0 (as matplotlib plot(y)).
"""

from __future__ import annotations

from .._typing import _Same

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..chart import Chart
    from ..table import Table

import decimal
import io
import numbers as _nb
import sys
from collections.abc import ItemsView, Iterator, KeysView, ValuesView
from pathlib import Path

import numpy as np

from .._errors import MissingWordError, SimplydataError, friendly, old_word_error, other_name_error, suggest
from .._errors import PickingError, SimplydataAttributeError, SimplydataTypeError, SimplydataValueError
from .._errors import SimplydataIndexError
from .._errors import _endless, plain_decimal

HISTORY_LIMIT = 30  # how many steps undo() can take back

# Words people may know from NumPy, pandas or tables -> the simplydata word.
HINTS = {
    "mean": "find_average", "avg": "find_average", "sum": "find_total", "min": "find_smallest", "max": "find_biggest",
    "minimum": "find_smallest", "maximum": "find_biggest", "std": "find_standard_deviation", "sd": "find_standard_deviation",
    "sqrt": "take_square_root", "abs": "take_absolute_value", "round": "round_to", "cumsum": "turn_into_running_total",
    "multiply": "times", "divide": "divide_by", "plus": "add", "minus": "subtract", "pow": "raise_to_power",
    "quantile": "find_percentile", "size": "count", "len": "count", "count_rows": "count",
    "keep_rows": "keep_each_number_that", "remove_rows": "remove_each_number_that", "filter": "keep_each_number_that",
    "keep_first_rows": "keep_first_numbers", "keep_last_rows": "keep_last_numbers",
    "keep_random_rows": "keep_random_numbers", "remove_empty_rows": "remove_empty_numbers",
    "remove_rows_with_empty_cells": "remove_empty_numbers", "count_empty_cells": "count_empty_numbers",
    "fill_empty_cells": "fill_empty_numbers", "show_first_rows": "show_first_numbers",
    "show_last_rows": "show_last_numbers", "as_pandas": "as_numpy", "as_polars": "as_numpy",
    "remove_empty": "remove_empty_numbers", "dropna": "remove_empty_numbers",
    "remove_duplicate_rows": "remove_duplicate_numbers", "unique": "remove_duplicate_numbers",
    "sort_by": "sort", "sorted": "sort", "reversed": "reverse", "fillna": "fill_empty_numbers",
    "transpose": "swap_rows_and_columns", "T": "swap_rows_and_columns", "flatten": "get_all_numbers",
    "ravel": "get_all_numbers", "reshape": "make_number_grid", "grid": "make_number_grid", "to_numpy": "as_numpy",
    "numpy": "as_numpy", "array": "as_numpy", "get": "get_number_at", "at": "get_number_at", "item": "get_number_at",
    "column_names": "count_columns", "count_numbers": "count", "head": "show_first_numbers",
    "tail": "show_last_numbers",
    "print": "show", "sqrt_": "take_square_root", "log10": "take_log", "log2": "take_log", "ln": "take_log",
    "take": "keep_numbers_by_position", "slice": "keep_numbers_by_position",
    "keep_numbers_at": "keep_numbers_by_position", "keep_positions": "keep_numbers_by_position",
    "remove_positions": "remove_numbers_by_position", "delete": "remove_numbers_by_position",
    "replace": "replace_each_number_that", "replace_values": "replace_each_number_that", "where": "replace_each_number_that",
    "clip": "replace_each_number_that", "putmask": "replace_each_number_that", "place": "replace_each_number_that", "mask": "replace_each_number_that",
    "keep_rows_by_position": "keep_numbers_by_position", "remove_rows_by_position": "remove_numbers_by_position",
    # the table words as they are written now
    "keep_rows_where": "keep_each_number_that", "remove_rows_where": "remove_each_number_that",
    "remove_rows_with_empty_cells_in": "remove_empty_numbers", "count_empty_cells_in": "count_empty_numbers",
    "fill_empty_cells_in": "fill_empty_numbers", "get_column_names": "count_columns", "find_average_of": "find_average",
}


class _NotGiven:
    def __repr__(self):
        return "not given"


NOT_GIVEN = _NotGiven()


def is_number(value) -> bool:
    """A real number (int, float, NumPy number), but not True/False."""
    return isinstance(value, _nb.Real) and not isinstance(value, (bool, np.bool_))


def plain(value):
    """A plain Python number (not a NumPy one)."""
    if hasattr(value, "item"):
        return value.item()
    return value


def say(value) -> str:
    """A number written for people: 5, 2.5, 0.001."""
    value = plain(value)
    if isinstance(value, float) and value.is_integer() and abs(value) < 1e15:
        return str(int(value))
    return str(value)


def amount(n: int, word: str = "number") -> str:
    """1 number, 2 numbers."""
    return f"{n} {word}" if n == 1 else f"{n} {word}s"


def note_empty(n: int, why: str):
    """Print the note for values that became empty because a sum had no answer."""
    if n:
        print(f"Note: {why}, so {amount(n)} {'is' if n == 1 else 'are'} now empty.")


def without_minus_zero(values):
    """The numbers to show: -0.0 written as 0.0 (the stored numbers keep it)."""
    return values + 0.0 if values.dtype.kind == "f" else values


def _is_polars(obj) -> bool:
    return type(obj).__module__.split(".")[0] == "polars"


def _is_pandas(obj) -> bool:
    return type(obj).__module__.split(".")[0] == "pandas"


def _bad_item(item, step: str, example: str) -> SimplydataError:
    # Python merge: text that is not a number is a ValueError, as float("a"); another kind a TypeError
    if isinstance(item, (str, bytes, np.str_)):
        text = item.decode() if isinstance(item, bytes) else str(item)
        hint = ""
        try:
            float(text)
            hint = f" Write numbers without quotes: {text.strip()} not \"{text}\"."
        except ValueError:
            pass
        return SimplydataValueError(f'{step} needs numbers, but "{text}" is text.{hint}\nFor example:  {example}')
    if isinstance(item, (bool, np.bool_)):
        return SimplydataTypeError(
            f"{step} needs numbers, not True/False. Write 1 for True and 0 for False.\nFor example:  {example}"
        )
    return SimplydataTypeError(f"{step} needs numbers, but it was given a {type(item).__name__}.\nFor example:  {example}")


def _too_big(values, step: str) -> SimplydataError:
    """A whole number beyond NumPy's whole numbers (int64): a plain message, never a raw OverflowError."""
    big = next((v for v in (values if isinstance(values, (list, tuple)) else [values])
                if isinstance(v, int) and not -2**63 <= v < 2**63), None)
    shown = f" ({big:.3g})" if big is not None else ""
    return SimplydataValueError(
        f"{step} holds whole numbers from about -9.2e18 to 9.2e18 (NumPy's int64); one is beyond that{shown}. "
        f"Write it as a decimal number, such as {float(big) if big is not None else 1e30!r}, to keep it as a decimal "
        "(about 16 digits are kept).")


def _beyond_int64(values, depth: int = 0):
    """A Python whole number in a list (or a list of rows) that NumPy's whole numbers (int64) cannot hold, or None."""
    if isinstance(values, (list, tuple)) and depth < 3:
        for value in values:
            found = _beyond_int64(value, depth + 1)
            if found is not None:
                return found
    elif isinstance(values, int) and not isinstance(values, bool) and not -2**63 <= values < 2**63:
        return values
    return None


def stop_if_too_big(column: str, values, first: str = "") -> None:
    """A table column with a whole number that int64 cannot hold: pandas keeps it as Python's own whole numbers, which
    no word takes for numbers. Say that, and how to go on, in place of "holds no numbers". A column that also holds
    text or other things is left to the word's own message, since it cannot be turned into decimals. first= is what to
    do before the advice, when there is no table yet."""
    import pandas as pd

    values = list(values)
    big = _beyond_int64(values)
    if big is None or not all(v is None or v is pd.NA or isinstance(v, (int, float, np.number))
                              and not isinstance(v, bool) for v in values):
        return
    raise SimplydataTypeError(
        f'"{column}" holds a whole number too big for a column of whole numbers ({float(big):.4g}; they go up to about '
        f'9.2e18). {first}table.turn_into_numbers("{column}") makes the column decimals (about 16 digits are kept).')


def to_array(values, step: str, example: str) -> np.ndarray:
    """Turn what a user gives us into a NumPy array of numbers (whole numbers or decimals).

    None and NaN become empty values (NaN). Text, True/False and dates give a friendly error.
    """
    if isinstance(values, BaseNumbers):
        return values._values.copy()
    if isinstance(values, (range, set, frozenset, KeysView, ValuesView, ItemsView)) or (
            isinstance(values, Iterator) and not isinstance(values, io.IOBase)):
        if _endless(values):
            raise SimplydataValueError(f"{step} was given {type(values).__name__}(), which goes on for ever. Take as "
                                       "many as you need first, for example list(itertools.islice(values, 10)).")
        values = list(values)  # Python merge: any collection of numbers, as list() takes it
    if _is_polars(values) or _is_pandas(values):
        if hasattr(values, "collect"):  # Polars LazyFrame
            values = values.collect()
        values = values.to_numpy()
    if isinstance(values, (str, bytes)) or is_number(values) or isinstance(values, (bool, np.bool_, dict)):
        raise SimplydataTypeError(f"{step} needs a list of numbers in square brackets.\nFor example:  {example}")
    big = _beyond_int64(values)
    if big is not None:  # NumPy would make 2**63 an unsigned number and wrap it round when made whole: stop first
        raise _too_big([big], step)
    try:
        arr = np.asarray(values)
    except OverflowError:
        raise _too_big(values, step) from None
    except (ValueError, TypeError):
        raise SimplydataValueError(
            f"{step} needs rows of the same length (every row needs the same number of numbers).\n"
            f"For example:  {example}"
        ) from None
    kind = arr.dtype.kind
    if kind == "u" and arr.size and int(arr.max()) >= 2**63:  # NumPy unsigned whole numbers beyond int64
        raise _too_big([int(arr.max())], step)
    if kind in "iu":
        return arr.astype(np.int64)
    if kind == "f":
        return arr.astype(np.float64)
    if kind == "b":
        raise _bad_item(True, step, example)
    if kind in "US":
        raise _bad_item(arr.ravel()[0], step, example)
    if kind in "mM":
        raise SimplydataError(f"{step} needs numbers, not dates or times.\nFor example:  {example}")
    if kind == "c":
        raise SimplydataError(f"{step} works with ordinary numbers, not complex numbers.\nFor example:  {example}")
    if kind == "O":
        flat = []
        whole = True
        for item in arr.ravel():
            if isinstance(item, (str, bytes, bool, np.bool_, np.str_)):
                raise _bad_item(item, step, example)
            if isinstance(item, decimal.Decimal):  # Python merge: a Decimal is a number; a whole one keeps its digits
                item = plain_decimal(item)
            if is_number(item):
                whole = whole and isinstance(item, _nb.Integral)
                flat.append(item)
                continue
            if isinstance(item, (list, tuple, np.ndarray)):
                raise SimplydataValueError(
                    f"{step} needs rows of the same length (every row needs the same number of numbers).\n"
                    f"For example:  {example}"
                )
            try:
                import pandas as pd

                missing = item is None or bool(pd.isna(item))
            except (TypeError, ValueError):
                missing = False
            if not missing:
                raise _bad_item(item, step, example)
            whole = False
            flat.append(np.nan)
        dtype = np.int64 if whole and flat else np.float64
        try:
            return np.array(flat, dtype=dtype).reshape(arr.shape)
        except OverflowError:
            raise _too_big(flat, step) from None
    raise SimplydataError(f"{step} needs numbers.\nFor example:  {example}")


# ---------------------------------------------------------------------- the calculations
# Each gives back (result, number of values that became empty, why). Words and symbols both
# use these, so nums.add(5) and nums + 5 always agree.


def _filled(a, b, shape):
    return ~np.isnan(np.broadcast_to(np.asarray(a, dtype=float), shape)) & ~np.isnan(
        np.broadcast_to(np.asarray(b, dtype=float), shape)
    )


def calculate(op: str, a, b):
    a = np.asarray(a)
    b = np.asarray(b)
    with np.errstate(all="ignore"):
        if op in ("add", "subtract", "times"):
            return _whole_or_decimal(op, a, b), 0, ""
        if op in COMPARISONS:
            return _compare_values(op, a, b), 0, ""
        if op == "divide_by":
            result = np.true_divide(a, b)
            zero = np.broadcast_to(b == 0, result.shape)
            n = int((zero & _filled(a, b, result.shape)).sum())
            result = np.where(zero, np.nan, result)
            return result, n, "dividing by 0 has no answer"
        if op == "power":
            return _power(a, b)
        if op in ("remainder", "whole_divide"):  # numbers % 2 and numbers // 2 (missing-pieces D5, 2026-11-30)
            func = np.remainder if op == "remainder" else np.floor_divide
            result = func(a, b)
            zero = np.broadcast_to(b == 0, np.shape(result))
            if not zero.any():
                return result, 0, ""
            n = int((zero & _filled(a, b, np.shape(result))).sum())
            return np.where(zero, np.nan, result), n, "dividing by 0 has no answer"
    raise ValueError(op)  # pragma: no cover


WHOLE_LIMIT = "9,223,372,036,854,775,807"  # the biggest NumPy int64


def _whole_or_decimal(op, a, b):
    """a + b, a - b or a * b. Whole numbers that would go past what NumPy whole numbers hold (int64) do not wrap round
    to wrong ones (9223372036854775807 + 1 is not -9223372036854775808): the answer becomes decimal numbers, with a
    note, as raise_to_power does."""
    func = {"add": np.add, "subtract": np.subtract, "times": np.multiply}[op]
    result = func(a, b)
    if not (a.dtype.kind in "iu" and b.dtype.kind in "iu" and result.dtype.kind in "iu"):
        return result
    a_b, b_b = np.broadcast_to(a, result.shape), np.broadcast_to(b, result.shape)
    if op == "add":
        wrapped = ((b_b > 0) & (result < a_b)) | ((b_b < 0) & (result > a_b))
    elif op == "subtract":
        wrapped = ((b_b < 0) & (result < a_b)) | ((b_b > 0) & (result > a_b))
    else:
        safe_a = np.where(a_b == 0, 1, a_b)
        wrapped = (a_b != 0) & ((result // safe_a != b_b) | (result % safe_a != 0))
        smallest = np.iinfo(result.dtype).min
        wrapped |= ((a_b == -1) & (b_b == smallest)) | ((b_b == -1) & (a_b == smallest))
    if not wrapped.any():
        return result
    print(f"Note: {amount(int(np.count_nonzero(wrapped)))} would be too big for whole numbers (NumPy int64 holds up "
          f"to {WHOLE_LIMIT}), so the answer is in decimal numbers instead of wrapping round to wrong ones "
          "(decimal numbers this big keep about 16 digits).")
    return func(a.astype(float), b.astype(float))


# The comparison symbols: ==, !=, <, >, <= and >= give yes or no values, one for each number, as NumPy does and as
# turn_into_yes_or_no(is_equal_to=...) does. Empty numbers are no (as in turn_into_yes_or_no).
COMPARISONS = {"is_equal_to": ("==", np.equal), "is_not_equal_to": ("!=", np.not_equal),
               "is_below": ("<", np.less), "is_above": (">", np.greater), "is_at_most": ("<=", np.less_equal),
               "is_at_least": (">=", np.greater_equal)}


def _compare_values(op, a, b):
    result = COMPARISONS[op][1](a, b)
    if op == "is_not_equal_to":
        shape = np.shape(result)
        filled = ~np.isnan(np.broadcast_to(a.astype(float), shape)) & ~np.isnan(np.broadcast_to(b.astype(float), shape))
        result = result & filled
    return np.asarray(result, dtype=bool)


def _power(a, b):
    whole = a.dtype.kind in "iu" and b.dtype.kind in "iu"
    as_float = np.power(a.astype(float), b.astype(float))
    if whole and not (b < 0).any() and not (np.abs(as_float[np.isfinite(as_float)]) >= 2.0 ** 62).any():
        return np.power(a, b), 0, ""  # stays whole numbers when it safely can
    shape = as_float.shape
    a_b, b_b = np.broadcast_to(a, shape), np.broadcast_to(b, shape)
    zero_neg = (a_b == 0) & (b_b < 0)
    neg_frac = (a_b < 0) & (np.mod(b_b, 1) != 0)
    filled = _filled(a, b, shape)
    result = np.where(zero_neg | neg_frac, np.nan, as_float)
    n = int(((zero_neg | neg_frac) & filled).sum())
    whys = []
    if (zero_neg & filled).any():
        whys.append("0 to a minus power means dividing by 0, which has no answer")
    if (neg_frac & filled).any():
        whys.append("a negative number to a power with decimals (such as 0.5) has no answer")
    return result, n, " and ".join(whys)


SYMBOLS = {"add": "+", "subtract": "-", "times": "*", "divide_by": "/", "power": "**", "remainder": "%",
           "whole_divide": "//"}
UFUNCS = {np.add: "add", np.subtract: "subtract", np.multiply: "times", np.true_divide: "divide_by",
          np.power: "power", np.remainder: "remainder", np.floor_divide: "whole_divide"}


class Shape(tuple):
    """grid.shape and block.shape: the size as NumPy gives it, a tuple such as (3, 4) (Python merge, 2026-12-01).
    It can still be called, so grid.shape() from older code gives the same tuple."""

    def __call__(self, *args, **kwargs):
        if args or kwargs:
            raise SimplydataTypeError("shape is the size, such as (3, 4); it takes nothing in its brackets: write "
                                      "grid.shape, or grid.shape() as older code did.")
        return self


class BaseNumbers:
    """Shared by Numbers and NumberGrid."""

    _name = "numbers"  # the name used in examples
    _noun = "numbers"
    # Old names (they stopped working in version 0.3.0 and stop with the new name): old -> new.
    _OLD_WORDS = {"count_empty": "count_empty_numbers", "done": "as_numpy",
                  # reflex names #23 (Manish 2026-12-02): the pair turn_into_log_odds / turn_into_chances
                  "take_log_odds": "turn_into_log_odds",
                  "number_at": "get_number_at", "power": "raise_to_power", "square_root": "take_square_root",
                  "absolute_value": "take_absolute_value", "log": "take_log", "exp": "take_exp",
                  "replace_numbers": "replace_each_number_that", "average": "find_average",
                  "median": "find_median", "total": "find_total", "smallest": "find_smallest",
                  "biggest": "find_biggest", "standard_deviation": "find_standard_deviation",
                  "percentile": "find_percentile", "table": "turn_into_table", "chart": "start_chart",
                  "steps": "show_steps",}
    _HINTS: dict = {}  # extra names -> words for one kind (grids), looked at before HINTS
    _OTHER_KIND = "numbers"  # the list of other tools' names in _other_names.py (blocks have their own too)
    _POINTERS: dict = {}  # names that cannot work here -> the whole explanation

    def _ipython_display_(self):
        """In Jupyter and IPython: the usual view, except right after a show_ word showed it (_shown_once.py)."""
        from .._shown_once import display_unless_just_shown

        display_unless_just_shown(self)

    def __init__(self, values):
        object.__setattr__(self, "_values", values)
        object.__setattr__(self, "_original", values)
        object.__setattr__(self, "_history", [])  # list of (what was done, values before, time step before)

    # ------------------------------------------------------------------ helpers for words
    def _crash_stop(self, word: str, error) -> str | None:
        """The friendly stop for a word that broke with a Python error on empty numbers or on yes/no values (chain
        sweep 2026-11-30, causes 6 and 7), or None. Only used when the word itself failed (_errors.friendly)."""
        values = self.__dict__.get("_values")
        if values is None:
            return None
        values = np.asarray(values)
        if values.dtype == bool and isinstance(error, TypeError):
            return (f"The numbers are yes/no values (True and False), and .{word}() needs numbers; NumPy stops on "
                    f"yes/no values here too.\nThe share of yes: {self._name}.find_average() (yes counts as 1 and no "
                    f"as 0, as in NumPy mean); the original numbers: {self._name}.undo().")
        if values.size:
            return None
        shape = np.asarray(values).shape
        if len(shape) == 2:
            what = (f"The grid is empty ({shape[0]} row{'s' * (shape[0] != 1)} and {shape[1]} column"
                    f"{'s' * (shape[1] != 1)})")
        else:
            what = "There are no numbers"
        history = self.__dict__.get("_history") or []
        name = getattr(self, "_name", "numbers")
        after = f": the numbers are empty after the step \"{history[-1][0]}\"" if history else ""
        return (f"{what}{after}, so .{word}() has nothing to work on.\n"
                f"{name}.undo() takes the last step back; {name}.show_steps() lists the steps.")

    def _change(self, what: str, values):
        """Replace the numbers with changed ones and remember the old ones (and their time step) for undo()."""
        self._history.append((what, self._values, getattr(self, "_time_step", None)))
        if len(self._history) > HISTORY_LIMIT:
            self._history.pop(0)
        object.__setattr__(self, "_values", np.asarray(values))
        return self

    @staticmethod
    def _wrap(values):
        """New Numbers or NumberGrid, whichever fits the shape."""
        from .numbers import NumberGrid, Numbers

        values = np.asarray(values)
        return NumberGrid(values) if values.ndim == 2 else Numbers(values)

    def _empty_mask(self):
        if self._values.dtype.kind == "f":
            return np.isnan(self._values)
        return np.zeros(self._values.shape, dtype=bool)

    def _example(self, code: str) -> str:
        return f"\nFor example:  {self._name}.{code}"

    def _operand(self, other, step: str):
        """The other side of a sum, checked: one number, or numbers that line up with these."""
        example = f"{self._name}.{step}(5)"
        if is_number(other):
            return np.asarray(other)
        if other is None or isinstance(other, (str, bytes, bool, np.bool_)):
            if isinstance(other, str):
                try:
                    float(other)
                    raise SimplydataError(
                        f"Write numbers without quotes: {self._name}.{step}({other.strip()}), "
                        f'not {self._name}.{step}("{other}").'
                    )
                except ValueError:
                    pass
            raise SimplydataTypeError(f".{step}() needs a number, or a list of numbers." + self._example(f"{step}(5)"))
        values = to_array(other, f".{step}()", example)
        mine = self._values.shape
        if values.ndim == 0:
            return values
        if len(mine) == 1:
            if values.ndim == 1 and values.shape == mine:
                return values
            if values.ndim == 2 and values.shape[1] == mine[0]:
                return values  # numbers + grid: added to each row of the grid
            raise SimplydataValueError(
                f".{step}() needs one number, or {amount(mine[0])} (one for each of yours), "
                f"but it was given {_describe(values)}." + self._example(f"{step}(5)")
            )
        if values.shape == mine or (values.ndim == 1 and values.shape[0] == mine[1]):
            return values
        raise SimplydataError(
            f".{step}() needs one number, a grid of the same size ({mine[0]} rows, {mine[1]} columns), "
            f"or {amount(mine[1])} (one for each column), but it was given {_describe(values)}."
            + self._example(f"{step}(5)")
        )

    def _sum_word(self, op: str, other):
        """Do a sum with a word: changes these numbers, with undo."""
        b = self._operand(other, op)
        result, n, why = calculate(op, self._values, b)
        if result.shape != self._values.shape:
            raise SimplydataError(
                f"{self._name}.{op}() would change the shape of your {self._noun}. "
                f"Use the symbol instead to make new ones, for example:  new = {self._name} {SYMBOLS[op]} other"
            )
        note_empty(n, why)
        word = op.replace("_", " ")
        return self._change(f"{word} {_say_operand(other)}", result)

    def _sum_symbol(self, op: str, other, reverse: bool = False):
        """Do a sum with a symbol: makes new numbers, these stay as they are."""
        if not (is_number(other) or isinstance(other, (BaseNumbers, list, tuple, np.ndarray, range))
                or _is_pandas(other) or _is_polars(other)):
            return NotImplemented
        if getattr(other, "_is_simplydata_block", False):
            return NotImplemented  # the block lines the two up (block words, directions by name)
        b = self._operand(other, op)
        a = self._values
        result, n, why = calculate(op, b, a) if reverse else calculate(op, a, b)
        note_empty(n, why)
        return self._wrap(result)

    # ------------------------------------------------------------------ history words
    @friendly
    def undo(self: _Same) -> _Same:
        """Take the last step back; redo() puts it back again. numbers.undo()

        Undo takes back what the last line of code changed (see show_steps()); redo() is its opposite, as in
        every editor: numbers.redo(). A new step after undo() starts afresh, so then there is nothing to redo.
        """
        from .._redo import undo_with_redo

        return undo_with_redo(self, ('_values', '_time_step'), lambda: BaseNumbers._undo_now(self))

    @friendly
    def redo(self: _Same) -> _Same:
        """Put back the step the last undo() took back. numbers.redo()

        As in every editor: numbers.undo() then numbers.redo() gives the state before undo() again. After
        undo() a new step starts afresh: then redo() says there is nothing to redo.
        """
        from .._redo import redo

        return redo(self, ('_values', '_time_step'), "set of numbers")

    def _undo_now(self):  # the undo itself; undo() above remembers what redo() needs
        """Take the last step back. numbers.undo()"""
        if not self._history:
            print(f"Nothing to undo: these {self._noun} have no steps yet.")
            return self
        what, before, time_step = self._history.pop()
        object.__setattr__(self, "_values", before)
        if time_step is not None or getattr(self, "_time_step", None) is not None:
            object.__setattr__(self, "_time_step", time_step)  # change_time_step changes it
        print(f"Undone: {what}")
        return self

    @friendly
    def show_steps(self: _Same) -> _Same:
        """List every step you did, in order. numbers.show_steps()"""
        if not self._history:
            print("No steps yet.")
        else:
            for i, (what, *_) in enumerate(self._history, 1):
                print(f"{i}. {what}")
        return self

    @friendly
    def start_again(self: _Same) -> _Same:
        """Go back to the numbers as they were at the start. numbers.start_again()"""
        first_step = self._history[0][2] if self._history else getattr(self, "_time_step", None)
        self._change("start again", self._original)
        if first_step is not None:
            object.__setattr__(self, "_time_step", first_step)
        return self

    @friendly
    def make_copy(self: _Same) -> _Same:
        """Give back an independent copy of the numbers. backup = numbers.make_copy()

        Steps on one never change the other: after backup = numbers.make_copy(), numbers.add(5) leaves backup as it
        was. The copy keeps the steps so far (backup.show_steps(), backup.undo()). A plain backup = numbers gives the
        same numbers a second name, not a copy (NumPy a.copy(), copy.deepcopy(a)). The same word on grids and blocks
        (grid.make_copy(), block.make_copy()), and on tables and charts.
        """
        return self.__copy__()

    def __copy__(self):
        """copy.copy(numbers) and copy.deepcopy(numbers) give the same independent copy as numbers.make_copy()."""
        import copy

        new = object.__new__(type(self))
        for key, value in self.__dict__.items():
            try:
                value = copy.deepcopy(value)
            except Exception:  # an open file behind a block read from a file is shared, as it is only read
                pass
            object.__setattr__(new, key, value)
        return new

    def __deepcopy__(self, memo):
        return self.__copy__()

    # ------------------------------------------------------------------ looking words
    @friendly
    def show(self):
        """Show every number. numbers.show()"""
        from .._shown_once import SHOWN_ABOVE, repeat_of_shown

        if repeat_of_shown(self, True):  # numbers.show_first_numbers(5).show(): said once
            print(SHOWN_ABOVE)
            return None
        print(np.array2string(without_minus_zero(self._values), threshold=sys.maxsize, separator=", "))
        return None

    @friendly
    def count(self):
        """How many numbers there are (empty ones included). numbers.count()"""
        return int(self._values.size)

    @friendly
    def count_empty_numbers(self):
        """How many values are empty (missing). numbers.count_empty_numbers()"""
        return int(self._empty_mask().sum())

    # ------------------------------------------------------------------ finishing words
    @friendly
    def as_numpy(self):
        """Give back the numbers as a plain NumPy array, for other Python tools. array = numbers.as_numpy()"""
        return self._values.copy()

    @friendly
    def turn_into_table(self, name="value") -> Table:
        """Turn the numbers into a simplydata table. numbers.turn_into_table(name="marks")"""
        from ..table import Table

        return Table(self._as_pandas(name=name))

    @friendly
    def start_chart(self) -> Chart:
        """Start a chart from these numbers. chart = numbers.start_chart()"""
        from ..chart import chart

        return chart(self)

    @friendly
    def save(self: _Same, file_name, time_step=None, bits=32) -> _Same:
        """Save the numbers; the end of the file name decides the type. numbers.save("numbers.csv")

        File types: .csv, .tsv, .xlsx (Excel), .parquet and .json, the same as tables, and .wav (sound:
        time_step= the time between readings, or the one the numbers remember; bits=32 writes the numbers
        as they are (32-bit floating point), bits=16 writes 16-bit whole numbers: -1 to 1 times 32768,
        rounded, clipped to -32768 to 32767, so a 16-bit file read with sdata.number_list comes back the same;
        SciPy io.wavfile). A grid also saves as a .png picture, one pixel for each cell in matplotlib's normal
        colour scale: grid.save("heights.png") (matplotlib pyplot.imsave). .npy writes NumPy's own file (NumPy np.save;
        sdata.number_list("x.npy") reads it back) and .npz a compressed NumPy file of one array named after the numbers
        (np.savez_compressed).
        file_name= is the name of the file, the first thing in the brackets.
        """
        if not isinstance(file_name, (str, Path)):
            raise SimplydataError(f'.save() needs the file name in quotes, with its type at the end (you gave '
                                  f'{file_name!r}).\nFor example:  numbers.save("readings.csv")')
        if isinstance(file_name, str) and file_name.lower().endswith(".wav"):
            self._save_wav(file_name, time_step, bits)
            return self
        if time_step is not None or bits != 32:
            raise SimplydataError("time_step= and bits= go with a .wav file, such as numbers.save(\"tone.wav\", time_step=1/44100).")
        if str(file_name).lower().endswith((".npy", ".npz")):  # NumPy gaps B3 (2026-12-06): NumPy's own files
            from .block_files import save_npy

            save_npy(self._values, file_name, f"{self._name}.save()", self._name)
            return self
        if str(file_name).lower().endswith(".png"):  # matplotlib gaps, batch 2: a grid as a picture (imsave)
            self._save_picture(file_name)
            return self
        self.turn_into_table().save(file_name)
        return self

    def _save_picture(self, file_name):
        """grid.save("heights.png"): one pixel for each cell, coloured by matplotlib's normal colour scale from the
        smallest number to the biggest, the first row at the top (matplotlib.pyplot.imsave). Empty cells are left
        see-through."""
        from matplotlib import image

        values = np.asarray(self._values, dtype=float)
        if values.ndim != 2:
            raise SimplydataError("A .png picture is a grid of numbers, one pixel for each cell; these numbers are a "
                                  "list. Make a grid first (sdata.number_grid([[1, 2], [3, 4]])), or save the list as "
                                  ".csv, or draw it: numbers.start_chart().")
        if not np.isfinite(values).any():
            raise SimplydataError("The grid has no numbers to colour, so it cannot be saved as a picture.")
        image.imsave(file_name, np.ma.masked_invalid(values))
        print(f"Saved the grid as a picture of {values.shape[1]} x {values.shape[0]} pixels to {file_name} (one "
              "pixel for each cell, matplotlib's normal colour scale).")

    def _save_wav(self, file_name, time_step, bits):
        from scipy.io import wavfile

        step = time_step if time_step is not None else getattr(self, "_time_step", None)
        if step is None or isinstance(step, bool) or not isinstance(step, (int, float)) or step <= 0:
            raise SimplydataError('Saving a .wav file needs time_step= (the time between readings), such as '
                                  'numbers.save("tone.wav", time_step=1/44100).')
        rate = int(round(1 / step))
        x = np.asarray(self._values, dtype=float).ravel()
        if np.isnan(x).any():
            raise SimplydataError("A .wav file cannot hold empty values; fill them first.")
        if bits == 32:
            data = x.astype(np.float32)
        elif bits == 16:
            clipped = int((np.abs(x) > 1).sum())
            if clipped:
                print(f"Note: {clipped} values were beyond -1 to 1 and were clipped.")
            # the scale sdata.number_list("file.wav") reads with: divided by 2^15
            data = np.clip(np.round(x * 32768), -32768, 32767).astype(np.int16)
        else:
            raise SimplydataError("bits= is 32 (the numbers as they are) or 16.")
        wavfile.write(file_name, rate, data)
        print(f"Saved {len(x)} readings to {file_name}: {rate:,} readings per second, {bits}-bit.")

    # ------------------------------------------------------------------ symbols (new numbers)
    def __add__(self, other):
        return self._sum_symbol("add", other)

    def __radd__(self, other):
        return self._sum_symbol("add", other, reverse=True)

    def __sub__(self, other):
        return self._sum_symbol("subtract", other)

    def __rsub__(self, other):
        return self._sum_symbol("subtract", other, reverse=True)

    def __mul__(self, other):
        return self._sum_symbol("times", other)

    def __rmul__(self, other):
        return self._sum_symbol("times", other, reverse=True)

    def __truediv__(self, other):
        return self._sum_symbol("divide_by", other)

    def __rtruediv__(self, other):
        return self._sum_symbol("divide_by", other, reverse=True)

    def __pow__(self, other):
        return self._sum_symbol("power", other)

    def __rpow__(self, other):
        return self._sum_symbol("power", other, reverse=True)

    # numbers % 2 and numbers // 2 (missing-pieces names, D5, approved by Manish 2026-11-30): new numbers, as NumPy
    # a % 2 and a // 2 (np.remainder, np.floor_divide: the remainder has the sign of the number divided by, and //
    # rounds down, also for minus numbers); dividing by 0 gives an empty value with a note, as / does
    def __mod__(self, other):
        return self._symbol_only("remainder", other)

    def __rmod__(self, other):
        return self._symbol_only("remainder", other, reverse=True)

    def __floordiv__(self, other):
        return self._symbol_only("whole_divide", other)

    def __rfloordiv__(self, other):
        return self._symbol_only("whole_divide", other, reverse=True)

    def _symbol_only(self, op: str, other, reverse: bool = False):
        """% and //, which have no word of their own: a stop names the symbol, not a word."""
        symbol = SYMBOLS[op]
        if isinstance(other, str):
            raise SimplydataError(f"{self._name} {symbol} other needs a number without quotes, such as "
                                  f"{self._name} {symbol} 2.")
        try:
            return self._sum_symbol(op, other, reverse)
        except SimplydataError:
            if getattr(self, "_is_simplydata_block", False):
                raise  # a block says how the two would line up
            raise SimplydataValueError(
                f"{self._name} {symbol} other works with one number, or with numbers of the same shape (one for "
                f"each), as NumPy {self._name} {symbol} 2; the other side here does not line up.\n"
                f"For example:  even = {self._name}.keep_numbers_where({self._name} % 2 == 0)") from None

    def __neg__(self):
        if self._values.dtype == bool:  # NumPy's own stop is a raw TypeError: say it plainly (Python merge)
            raise SimplydataTypeError(
                f"-{self._name} has no meaning for yes/no values (True and False); NumPy stops here too.\n"
                f"The opposite yes/no values: {self._name} == False   (each yes becomes no and each no yes).")
        return self._wrap(-self._values)

    def __pos__(self):
        return self._wrap(self._values.copy())

    def __abs__(self):
        return self._wrap(np.abs(self._values))

    def __matmul__(self, other):
        raise SimplydataError(
            "The sign @ does not multiply here; a word does. For grids (each row times each column, totalled):  "
            "grid.multiply_as_matrix_by(other)\nFor two lists of numbers:  numbers.find_dot_product_with(other)\n"
            'For blocks:  block.find_dot_product_with(other, over=["row"])'
        )

    __rmatmul__ = __matmul__

    # ------------------------------------------------------------------ comparison symbols (yes or no values)
    def _compare(self, op: str, other):
        """numbers == 3, numbers < other ...: new yes or no values, one for each number (NumPy numbers == 3). Things
        that are not numbers (text, None) are left to Python, so they are simply not equal."""
        symbol = COMPARISONS[op][0]
        if isinstance(other, (bool, np.bool_)) and self._values.dtype.kind == "b":
            return self._wrap(_compare_values(op, self._values, np.asarray(other)))
        if not (is_number(other) or isinstance(other, (BaseNumbers, list, tuple, np.ndarray, range))
                or _is_pandas(other) or _is_polars(other)):
            return NotImplemented
        if getattr(other, "_is_simplydata_block", False):
            return NotImplemented  # the block lines the two up
        try:
            b = self._operand(other, op)
        except SimplydataError:
            raise SimplydataValueError(
                f"{self._name} {symbol} other compares each number with one number, or with numbers of the same "
                f"shape (one for each), and gives yes or no values; the other side here does not line up.\n"
                f"For example:  {self._name} {symbol} 3   or   {self._name}.turn_into_yes_or_no({op}=3)") from None
        result, _, _ = calculate(op, self._values, b)
        return self._wrap(result)

    def __eq__(self, other):
        return self._compare("is_equal_to", other)

    def __ne__(self, other):
        return self._compare("is_not_equal_to", other)

    def __lt__(self, other):
        return self._compare("is_below", other)

    def __gt__(self, other):
        return self._compare("is_above", other)

    def __le__(self, other):
        return self._compare("is_at_most", other)

    def __ge__(self, other):
        return self._compare("is_at_least", other)

    __hash__ = object.__hash__  # still usable in sets and as dict keys (by identity), as before

    def __bool__(self):
        """Several yes or no values cannot be read as one (NumPy says the same), so `if numbers == other:` stops
        instead of quietly being true or false."""
        values = self._values
        if values.dtype.kind != "b" or values.size == 0:
            return bool(values.shape[0]) if values.ndim else True  # as before: true when there are numbers
        if values.size == 1:
            return bool(values.reshape(-1)[0])
        raise SimplydataValueError(
            f"These are {amount(values.size, 'yes or no value')}, one for each number, so they cannot be read as one "
            "yes or no (in if, and, or, max() or sorted()).\n"
            f"Are two sets of numbers the same?   {self._name}.check_if_same_as(other)\n"
            f"Is every one yes?                   yes_no.check_if_all_numbers(is_equal_to=True)\n"
            f"Is at least one yes?                yes_no.check_if_any_number(is_equal_to=True)\n"
            f"The biggest number of a grid:       grid.find_biggest()")

    # ------------------------------------------------------------------ Python and NumPy details
    def __len__(self):
        return len(self._values)

    def __iter__(self):
        return iter(self._values.tolist())

    def __reversed__(self):
        """reversed(numbers): the numbers from the last to the first, as reversed() of a list (a grid's rows from
        the last row); the numbers themselves stay as they are."""
        return reversed(list(self))

    def __format__(self, spec):
        """f"{numbers}" is the numbers as print shows them. A list takes no format such as :.2f (Python stops with a
        TypeError), so numbers stop too, with the way to format each number."""
        if not spec:
            return str(self)
        raise SimplydataTypeError(
            f"{self._name} cannot take the format :{spec} as a whole (a Python list cannot either); one number can.\n"
            f"Each number formatted:  [f\"{{v:{spec}}}\" for v in {self._name}]\n"
            f"One number formatted:   f\"{{{self._name}.get_number_at(0):{spec}}}\"")

    def __array__(self, dtype=None, copy=None):
        return np.array(self._values, dtype=dtype, copy=True)

    def __array_ufunc__(self, ufunc, method, *inputs, **kwargs):
        """NumPy functions work too: np.sin(numbers) gives new numbers."""
        if method == "__call__" and not kwargs and len(inputs) == 2 and ufunc in UFUNCS:
            if inputs[0] is self:
                return self._sum_symbol(UFUNCS[ufunc], inputs[1])
            return self._sum_symbol(UFUNCS[ufunc], inputs[0], reverse=True)
        if "out" in kwargs:
            return NotImplemented
        args = [x._values if isinstance(x, BaseNumbers) else x for x in inputs]
        result = getattr(ufunc, method)(*args, **kwargs)
        if (method == "__call__" and isinstance(result, np.ndarray) and result.ndim in (1, 2)
                and result.dtype.kind in "iuf"):
            return self._wrap(result)
        return result

    def __getitem__(self, position):
        mask = _yes_no_key(position)
        if mask is None:
            from .numbers import NumberGrid, Numbers

            if isinstance(self, (Numbers, NumberGrid)) and _index_key(position, self._values.ndim):
                return self._python_index(position)  # numbers[0], numbers[-1], numbers[1:3], grid[0, 1]: as Python
            raise PickingError(self._picking_help())  # also a TypeError, as table[0]
        if mask.shape != self._values.shape:
            raise SimplydataValueError(
                f"{self._name}[yes_no] needs one yes or no value for each number ({self._values.size}), but there are "
                f"{mask.size}.\nFor example:  big = {self._name} > 5   then   {self._name}[big]")
        from .numbers import Numbers

        kept = self._values[mask]
        flat = "" if self._values.ndim == 1 else (", as a list (NumPy gives a flat list here: the rows would end up "
                                                   "with different lengths)")
        print(f"Kept {int(kept.size)} of {amount(self._values.size)} where the yes or no values say yes{flat}; "
              f"{self._name} itself is unchanged (NumPy {self._name}[yes_no]).")
        return Numbers(kept)

    def _python_index(self, key):
        """numbers[0], numbers[-1], numbers[1:3], grid[0], grid[0, 1], grid[:, 2]: positions count from 0, as in Python
        and NumPy. One number gives a plain Python number; a slice, a row or a column gives new numbers or a new grid
        (a copy, as a Python list slice is)."""
        try:
            found = self._values[key]
        except IndexError:
            shape = self._values.shape
            size = (f"{amount(shape[0])}" if len(shape) == 1 else
                    f"{amount(shape[0], 'row')} and {amount(shape[1], 'column')}")
            raise SimplydataIndexError(
                f"{self._name}[{_key_text(key)}] is out of range: there are {size}, and positions count from 0, as in "
                "Python (0 is the first, -1 the last).") from None
        if isinstance(found, np.ndarray):
            return self._wrap(found.copy())
        return plain(found)

    @classmethod
    def _word_names(cls) -> list[str]:
        return sorted(n for n in dir(cls) if not n.startswith("_") and callable(getattr(cls, n)))

    def __getattr__(self, name):
        if name.startswith("_"):
            raise AttributeError(name)
        if name in self._OLD_WORDS:
            raise old_word_error(name, self._OLD_WORDS)
        known = self._word_names()
        if name in self._POINTERS:
            raise MissingWordError(f"simplydata has no step called .{name}() for a {self._noun}.\n"
                                   + self._POINTERS[name])
        for kind in dict.fromkeys((self._OTHER_KIND, "numbers")):
            pointer = other_name_error(kind, name, known, prefix=self._name)
            if pointer is not None:
                raise pointer
        target = self._HINTS.get(name, HINTS.get(name))
        if target is None and name.endswith("_of") and name[:-3] in known:
            target = name[:-3]
            return_msg = (
                f"simplydata has no step called .{name}() for {self._noun}.\n"
                f"Tables write {name}(\"column\"), but {self._noun} have no columns to name, so write "
                f"{self._name}.{target}()."
            )
            raise MissingWordError(return_msg)
        if target in known:
            raise MissingWordError(
                f"simplydata has no step called .{name}() for {self._noun}.\n"
                f"Did you mean {self._name}.{target}()?\nEvery step for {self._noun}: " + ", ".join(known)
            )
        from .._errors import other_name_target
        from .._other_names import OTHER_NAMES

        for kind in ("ndarray", "numpy"):  # pointer sweep: NumPy's own names (grid.dtype, numbers.tolist, grid.T)
            written = OTHER_NAMES[kind].get(name)
            if written is None:
                continue
            word = other_name_target(written)
            if written.startswith(("numbers.", "grid.", "block.")) and word not in known:
                continue  # a word of another kind of numbers (grid.swap_rows_and_columns for numbers.T)
            if written.startswith("numbers."):
                written = self._name + written[len("numbers"):]
            raise MissingWordError(f"simplydata has no step called .{name}().\nIn simplydata this is {written}.\n"
                                   f'Type sdata.help("{word}") to learn more.')
        lines = [f"simplydata has no step called .{name}() for {self._noun}."]
        guesses = suggest(name, known)
        if guesses:
            lines.append("Did you mean " + " or ".join(f".{g}()" for g in guesses) + "?")
        lines.append(f"Every step for {self._noun}: " + ", ".join(known))
        raise MissingWordError("\n".join(lines))

    def __setattr__(self, name, value):
        if name.startswith("_"):
            object.__setattr__(self, name, value)
            return
        raise SimplydataAttributeError(
            f"Steps are written with brackets, not with =.\n"
            f"Instead of {self._name}.{name} = ..., write a step such as {self._name}.add(5)"
        )


def _key_text(key) -> str:
    """0, -1, 1:3 or 0, 2 as written between the brackets."""
    def one(k):
        if isinstance(k, slice):
            text = f"{'' if k.start is None else k.start}:{'' if k.stop is None else k.stop}"
            return text + (f":{k.step}" if k.step is not None else "")
        return str(k)

    return ", ".join(one(k) for k in key) if isinstance(key, tuple) else one(key)


def _index_key(key, ndim) -> bool:
    """True for Python's own indexing: a whole number or a slice (on a grid also a pair of them, as NumPy g[0, 1])."""
    def part(k):
        return isinstance(k, slice) or (isinstance(k, (int, np.integer)) and not isinstance(k, (bool, np.bool_)))

    return part(key) or (ndim == 2 and isinstance(key, tuple) and len(key) == 2 and all(part(k) for k in key))


def _yes_no_key(key):
    """numbers[yes_no]: the yes or no values as a NumPy bool array, or None for any other key."""
    if isinstance(key, BaseNumbers):
        values = key._values
    elif isinstance(key, np.ndarray) or (isinstance(key, list) and key and all(isinstance(k, (bool, np.bool_))
                                                                              for k in key)):
        values = np.asarray(key)
    else:
        return None
    return values if values.dtype.kind == "b" else None


def _describe(values: np.ndarray) -> str:
    if values.ndim == 1:
        return amount(values.shape[0])
    return f"a grid of {values.shape[0]} rows and {values.shape[1]} columns"


def _say_operand(other) -> str:
    if is_number(other):
        return say(other)
    if isinstance(other, BaseNumbers):
        return f"other {other._noun}"
    try:
        values = list(other)
    except TypeError:
        return "other numbers"
    if len(values) <= 6 and all(is_number(v) for v in values):
        return "[" + ", ".join(say(v) for v in values) + "]"
    return "other numbers"


def check_whole(step: str, option: str, value, example: str, smallest: int = 0) -> int:
    if not isinstance(value, _nb.Integral) or isinstance(value, (bool, np.bool_)) or value < smallest:
        raise SimplydataError(f"{option} needs a whole number{' from 1 up' if smallest == 1 else ''}, like 5."
                              f"\nFor example:  {example}")
    return int(value)


def check_seed(seed, example: str):
    if seed is not None and (not isinstance(seed, _nb.Integral) or isinstance(seed, (bool, np.bool_)) or seed < 0):
        raise SimplydataError(
            "with_seed= needs a whole number, like with_seed=1. The same seed gives the same random numbers again."
            f"\nFor example:  {example}"
        )
    return None if seed is None else int(seed)
