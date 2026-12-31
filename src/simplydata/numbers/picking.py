"""Words for a list of numbers: picking, keeping, ordering and filling.

The names follow tables, with "numbers" in place of "rows", so they can be guessed:

    table.keep_rows_where("marks", is_above=50)    ->  numbers.keep_each_number_that(is_above=50)
    table.keep_first_rows(10)             ->  numbers.keep_first_numbers(10)
    table.show_first_rows(5)              ->  numbers.show_first_numbers(5)
    table.remove_rows_with_empty_cells_in()  ->  numbers.remove_empty_numbers()
    table.count_empty_cells_in()             ->  numbers.count_empty_numbers()
    table.fill_empty_cells_in("marks", with_the="average")  ->  numbers.fill_empty_numbers(with_the="average")

Conditions are the same as keep_rows_where (without the text ones), and empty values never
match a condition except is_empty=True.

Positions count from 0, as in Python: numbers.get_number_at(0) is the first number, -1 the last.
"""

from __future__ import annotations

from .._typing import _Same

import sys

import numpy as np

from .._errors import (SimplydataError, SimplydataIndexError, SimplydataTypeError, choice_error, friendly,
                       option_error)
from .._positions import read_positions
from ._base import NOT_GIVEN, amount, check_seed, check_whole, is_number, plain, say, to_array, without_minus_zero

CONDITIONS = ("above", "below", "at_least", "at_most", "equal_to", "not_equal_to", "between", "one_of",
              "is_empty")
FILL_CHOICES = ("average", "median", "value above", "value below", "line between neighbours")



def _is(key: str) -> str:
    """The condition option as it is written now: above -> is_above (the old names stop with the new name)."""
    return key if key.startswith("is_") or key in ("contains", "starts_with", "ends_with") else f"is_{key}"

def _one_for_each(x, values, option, example):
    """Numbers given one for each number (a list, NumPy array or simplydata numbers of the same shape) as an array of
    decimals; None for anything else (one number, which the caller checks). NumPy gaps J5 (2026-12-06): the is_ options
    and with_value= take one number for each, compared place by place, as NumPy does (np.maximum(a, b) is
    a.replace_each_number_that(is_below=b, with_value=b))."""
    if isinstance(x, (str, bytes, bool)) or is_number(x) or x is None:
        return None
    if not isinstance(x, (list, tuple, np.ndarray)) and not hasattr(x, "_values"):
        return None
    found = to_array(x, f"{option}=", example)
    if found.shape != np.shape(values):
        has = (f"{found.size}" if found.size != np.size(values) else
               f"the shape {tuple(found.shape)} against your {tuple(np.shape(values))}")
        raise SimplydataError(f"{option}= takes one number, or one number for each of yours ({np.size(values)}); it has "
                              f"{has}." + example)
    return found.astype(float)


class ReplacingWords:
    """Shared by numbers and grids: one condition on the numbers, and replace_each_number_that()."""

    def _condition(self, step: str, options: dict, extra: tuple):
        """Which numbers match one condition. Gives (True/False for each number, words)."""
        example = f"{step}(is_above=50)"
        if extra:
            raise SimplydataError(
                f".{step}() needs one plain word saying which numbers, like is_above=50 or is_between=[40, 60]."
                + self._example(example)
            )
        given = {k: v for k, v in options.items() if v is not NOT_GIVEN}
        if not given:
            raise SimplydataError(
                f".{step}() needs one condition saying which numbers. You can use: "
                + ", ".join(f"{_is(c)}=" for c in CONDITIONS) + self._example(example)
            )
        if len(given) > 1:
            names = " and ".join(f"{c}=" for c in given)
            raise SimplydataError(
                f".{step}() takes one condition at a time, but you gave {names}. "
                "Write one step per condition, or use is_between=[low, high]."
                + self._example(f"{step}(is_at_least=40)   then   numbers.{step}(is_at_most=80)")
            )
        option, value = next(iter(given.items()))
        v = self._values
        empty = self._empty_mask()
        if option == "is_empty":
            if not isinstance(value, bool):
                raise SimplydataError("is_empty= needs True or False (no quotes)." + self._example(f"{step}(is_empty=True)"))
            return (empty if value else ~empty), ("are empty" if value else "are not empty")

        def number(x, example_code=example):
            if is_number(x):
                return x
            hint = ""
            if isinstance(x, str):
                try:
                    float(x)
                    hint = f" Write the number without quotes: {_is(option)}={x.strip()}."
                except ValueError:
                    pass
            raise SimplydataError(f"{_is(option)}= needs a number (you gave {x!r}).{hint}" + self._example(example_code))

        def number_or_each(x, example_code=example):
            """One number, or (NumPy gaps J5, 2026-12-06) numbers one for each, compared place by place."""
            each = _one_for_each(x, v, _is(option), self._example(example_code))
            return (number(x, example_code), None) if each is None else (each, "the other numbers (one for each)")

        with np.errstate(invalid="ignore"):
            if option in ("above", "below", "at_least", "at_most"):
                x, each_words = number_or_each(value)
                cond = {"above": v > x, "below": v < x, "at_least": v >= x, "at_most": v <= x}[option]
                words = f"{option.replace('_', ' ')} {each_words or say(x)}"
            elif option == "between":
                ex = f"{step}(is_between=[40, 60])"
                if isinstance(value, (str, bytes)) or not isinstance(value, (list, tuple)) or len(value) != 2:
                    raise SimplydataError(
                        "is_between= needs two numbers in square brackets: the lowest and the highest."
                        + self._example(ex)
                    )
                low, high = sorted(number(x, ex) for x in value)
                cond, words = (v >= low) & (v <= high), f"between {say(low)} and {say(high)}"
            elif option == "one_of":
                ex = f"{step}(is_one_of=[1, 2, 3])"
                if isinstance(value, (str, bytes)) or not isinstance(value, (list, tuple, set)) or not value:
                    raise SimplydataError(
                        "is_one_of= needs a list of numbers in square brackets. For a single number use is_equal_to="
                        + self._example(ex)
                    )
                values = [number(x, ex) for x in value]
                cond, words = np.isin(v, values), "one of " + ", ".join(say(x) for x in values)
            else:  # equal_to, not_equal_to
                x, each_words = number_or_each(value, f"{step}(is_equal_to=5)")
                if option == "equal_to":
                    cond, words = v == x, f"equal to {each_words or say(x)}"
                else:
                    cond, words = v != x, f"not equal to {each_words or say(x)}"
        return cond & ~empty, words

    @friendly(renamed={"above": "is_above", "below": "is_below", "at_least": "is_at_least", "at_most": "is_at_most",
                       "equal_to": "is_equal_to", "not_equal_to": "is_not_equal_to", "between": "is_between",
                       "one_of": "is_one_of"})
    def replace_each_number_that(self, old=NOT_GIVEN, with_value=NOT_GIVEN, *, is_above=NOT_GIVEN, is_below=NOT_GIVEN,
                                 is_at_least=NOT_GIVEN, is_at_most=NOT_GIVEN, is_equal_to=NOT_GIVEN, is_not_equal_to=NOT_GIVEN,
                                 is_between=NOT_GIVEN, is_one_of=NOT_GIVEN, is_empty=NOT_GIVEN):
        """Replace a number, or every number that meets one condition; with_value="empty" (or None) makes them empty.

        numbers.replace_each_number_that(-999, with_value=None)   a code for "missing" becomes empty
        numbers.replace_each_number_that(is_above=100, with_value=100)   every number above 100 becomes 100
        A grid keeps its rows and columns. As NumPy np.where(a > 100, 100, a) and pandas s.mask(s > 100, 100).
        old= is the number to replace, the first thing in the brackets. The conditions, one at a time: is_above=,
        is_below=, is_at_least= and is_at_most= take a number (the last two include it), is_equal_to= and
        is_not_equal_to= one value, is_between=[low, high] a range with both ends, is_one_of=[...] a list, and
        is_empty=True finds the empty ones.
        """
        name = self._name
        example = f"{name}.replace_each_number_that(is_above=100, with_value=100)"
        options = dict(above=is_above, below=is_below, at_least=is_at_least, at_most=is_at_most, equal_to=is_equal_to,
                       not_equal_to=is_not_equal_to, between=is_between, one_of=is_one_of, is_empty=is_empty)
        given = [k for k, v in options.items() if v is not NOT_GIVEN]
        if old is NOT_GIVEN and not given:
            raise SimplydataError(
                ".replace_each_number_that() needs the number to replace, or one condition saying which numbers ("
                + ", ".join(f"{_is(c)}=" for c in CONDITIONS) + "), and with_value= the new number."
                + f"\nFor example:  {name}.replace_each_number_that(-999, with_value=None)\nFor example:  {example}"
            )
        if old is not NOT_GIVEN and given:
            raise SimplydataError(
                f".replace_each_number_that() takes either the old number or one condition ({_is(given[0])}=), not both."
                + f"\nFor example:  {name}.replace_each_number_that(-999, with_value=None)\nFor example:  {example}"
            )
        if with_value is NOT_GIVEN:
            raise SimplydataError(
                ".replace_each_number_that() needs with_value=, the new number (None makes them empty)."
                + f"\nFor example:  {example}"
            )
        if isinstance(with_value, str) and with_value.strip().lower() == "empty":
            with_value = None  # P37: "empty" says the same as None
        each_value = None if with_value is None else _one_for_each(with_value, self._values, "with_value",
                                                                   f"\nFor example:  {example}")
        if with_value is not None and each_value is None and not is_number(with_value):
            raise SimplydataError(
                f"with_value= needs a number, or None to make the numbers empty, or one number for each of yours (you "
                f"gave {with_value!r})." + f"\nFor example:  {example}"
            )
        if old is not NOT_GIVEN:
            if old is None or (is_number(old) and old != old):
                raise SimplydataError(
                    f"For the empty numbers write {name}.replace_each_number_that(is_empty=True, with_value=0) "
                    f"or {name}.fill_empty_numbers(with_value=0)." if name == "numbers" else
                    f"For the empty numbers write {name}.replace_each_number_that(is_empty=True, with_value=0)."
                )
            olds = list(old) if isinstance(old, (list, tuple, set, np.ndarray)) else [old]
            for x in olds:
                if not is_number(x):
                    raise SimplydataError(f"The old value needs to be a number (you gave {x!r})."
                                          + f"\nFor example:  {name}.replace_each_number_that(-999, with_value=None)")
            options = {"one_of": olds} if len(olds) > 1 else {"equal_to": olds[0]}
        cond, words = self._condition("replace_each_number_that", options, ())
        n, total = int(cond.sum()), self._values.size
        if words.startswith("are "):
            words = "that were " + words[4:]
        values = self._values
        if with_value is None:
            new, said = np.where(cond, np.nan, values.astype(float)), "empty"
        elif each_value is not None:
            new, said = np.where(cond, each_value, values), "the other numbers at the same places"
        else:
            new, said = np.where(cond, with_value, values), say(with_value)
        if with_value is None:
            print(f"Made {n} of {amount(total)} empty: the numbers {words}.")
        else:
            print(f"Replaced {n} of {amount(total)} {words} with {said}.")
        return self._change(f"replace numbers {words} with {said}", new)


class PickingWords(ReplacingWords):
    # ================================================================== helpers
    def _keep(self, what: str, keep_mask, kept_word: bool = True):
        before = self._values.size
        new = self._values[keep_mask]
        if kept_word:
            print(f"Kept {new.size} of {amount(before)}.")
        else:
            print(f"Removed {before - new.size} of {amount(before)}. {new.size} left.")
        return self._change(what, new)

    def _check_position(self, step, position, option="position"):
        example = f"{step}(0)" if option == "position" else f"{step}(row=0, column=1)"
        n = self._values.size if option == "position" else self._values.shape[0 if option == "row" else 1]
        if isinstance(position, str) and position.strip().lower() == "last" and n:
            return n - 1
        if not isinstance(position, (int, np.integer)) or isinstance(position, bool) or not -n <= position < n:
            if n == 0:
                raise SimplydataIndexError(f"There are no {option}s to pick from: these {self._noun} are empty.")
            # Python merge: a position of the wrong kind is a TypeError, one that is not there an IndexError
            whole = isinstance(position, (int, np.integer)) and not isinstance(position, bool)
            raise (SimplydataIndexError if whole else SimplydataTypeError)(
                f"{option} needs a whole number from 0 to {n - 1} (or from -{n} to -1, from the end), or \"last\": "
                f"positions count from 0, as in Python (0 is the first), so {n - 1} is the last (or -1)." + self._example(example)
            )
        return int(position) % n

    # ================================================================== looking
    @friendly
    def get_number_at(self, position=None):
        """The number at a position, counting from 0 as in Python: get_number_at(0) is the first number.

        numbers.get_number_at(0)
        Positions count from 0, as in Python and NumPy a[0]; -1 is the last, as a[-1].
        get_number_at("last") is the last number too.
        position= is the first thing in the brackets, from 0.
        """
        return plain(self._values[self._check_position("get_number_at", position)])

    @friendly
    def show_first_numbers(self, how_many=5):
        """Show the first numbers and give them back as new numbers (as NumPy x[:5]). numbers.show_first_numbers(5)

        how_many= is how many numbers, the first thing in the brackets (5 unless you say).
        """
        n = check_whole("show_first_numbers", "show_first_numbers()", how_many, "numbers.show_first_numbers(5)")
        from .._shown_once import SHOWN_ABOVE, mark_shown, repeat_of_shown  # D8: they give back what they show

        print(SHOWN_ABOVE if repeat_of_shown(self, n >= self._values.size)
              else np.array2string(without_minus_zero(self._values[:n]), threshold=sys.maxsize, separator=", "))

        return mark_shown(self._like(np.array(self._values[:n])))

    @friendly
    def show_last_numbers(self, how_many=5):
        """Show the last numbers and give them back as new numbers (as NumPy x[-5:]). numbers.show_last_numbers(5)

        how_many= is how many numbers, the first thing in the brackets (5 unless you say).
        """
        n = check_whole("show_last_numbers", "show_last_numbers()", how_many, "numbers.show_last_numbers(5)")
        last = np.array(self._values[self._values.size - min(n, self._values.size):])
        from .._shown_once import SHOWN_ABOVE, mark_shown, repeat_of_shown  # D8: they give back what they show

        print(SHOWN_ABOVE if repeat_of_shown(self, n >= self._values.size)
              else np.array2string(without_minus_zero(last), threshold=sys.maxsize, separator=", "))

        return mark_shown(self._like(last))

    # ================================================================== by position
    def _positions_picked(self, step: str, positions, to, step_size, example: str):
        return read_positions(
            step, positions, to, step_size, self._values.size, noun="position", count_noun="numbers",
            owner="There are", example=example, last_hint="numbers.keep_last_numbers(3)",
            after_hint="to turn the order round use numbers.reverse()", name="numbers",
            other_hint=lambda v: ("To keep numbers by their values use numbers.keep_each_number_that(is_above=50)."
                                  if isinstance(v, str) else None),
        )

    def _no_value_conditions(self, step: str, conditions: dict):
        if not conditions:
            return
        key = next(iter(conditions))
        if key in CONDITIONS or key[3:] in CONDITIONS:
            verb = step.split("_")[0]
            raise SimplydataError(
                f".{step}() chooses numbers by their place in the list, not by their values.\n"
                f"For numbers whose values meet a condition write numbers.{verb}_each_number_that({_is(key)}=...).\n"
                "For example:  numbers.keep_each_number_that(is_above=50)"
            )
        raise option_error(step, key, ["positions", "to", "step"])

    @friendly
    def keep_numbers_by_position(self: _Same, positions=None, to=None, step=None, **conditions) -> _Same:
        """Keep numbers by their position, counting from 0 as in Python: a run, every n-th number, or a list.

        numbers.keep_numbers_by_position(1, to=3)
        Both ends are included, so (1, to=3) keeps 3 numbers, as NumPy a[1:4]. to="last" goes to the end;
        step=2 keeps every 2nd number; -1 is the last; a list such as [0, 3] keeps those numbers in that
        order (positions, not values:
        keep_each_number_that(is_between=[2, 4]) keeps the values from 2 to 4).
        positions= is the first position of the run, or the list, the first thing in the brackets.
        """
        example = "numbers.keep_numbers_by_position(3, to=8)"
        self._no_value_conditions("keep_numbers_by_position", conditions)
        picked = self._positions_picked("keep_numbers_by_position", positions, to, step, example)
        total = self._values.size
        new = self._values[picked.array()].copy()
        what = "the number at" if len(picked) == 1 else "the numbers at"
        print(f"Kept {what} {picked.words()}{picked.in_order()} ({new.size} of {amount(total)}).")
        if picked.note:
            print(picked.note.format(verb="kept"))
        return self._change(f"keep {what} {picked.short_words()}", new)

    @friendly
    def remove_numbers_by_position(self: _Same, positions=None, to=None, step=None, **conditions) -> _Same:
        """Remove numbers by their position, counting from 0 as in Python: a run, every n-th number, or a list.

        numbers.remove_numbers_by_position("last")
        The opposite of keep_numbers_by_position, with the same positions. As NumPy np.delete(a, -1).
        positions= is the first position of the run, or a list, the first thing in the brackets. to= is the last
        position of the run (included), and step=2 removes every 2nd one of it.
        """
        example = 'numbers.remove_numbers_by_position("last")'
        self._no_value_conditions("remove_numbers_by_position", conditions)
        picked = self._positions_picked("remove_numbers_by_position", positions, to, step, example)
        total = self._values.size
        if len(picked) == total:
            raise SimplydataError("That would remove every number. Keep at least one.\nFor example:  " + example)
        new = self._values[picked.kept_positions(total)].copy()
        what = "the number at" if len(picked) == 1 else "the numbers at"
        print(f"Removed {what} {picked.words()} ({len(picked)} of {amount(total)}). {new.size} left.")
        if picked.note:
            print(picked.note.format(verb="removed"))
        return self._change(f"remove {what} {picked.short_words()}", new)

    # ================================================================== keeping and removing
    @friendly(renamed={"above": "is_above", "below": "is_below", "at_least": "is_at_least", "at_most": "is_at_most",
                       "equal_to": "is_equal_to", "not_equal_to": "is_not_equal_to", "between": "is_between",
                       "one_of": "is_one_of"})
    def keep_each_number_that(self: _Same, *extra, is_above=NOT_GIVEN, is_below=NOT_GIVEN, is_at_least=NOT_GIVEN, is_at_most=NOT_GIVEN,
                              is_equal_to=NOT_GIVEN, is_not_equal_to=NOT_GIVEN, is_between=NOT_GIVEN, is_one_of=NOT_GIVEN,
                              is_empty=NOT_GIVEN) -> _Same:
        """Keep only the numbers that match one condition. numbers.keep_each_number_that(is_above=50)

        Conditions (the same as table.keep_rows_where): is_above, is_below, is_at_least, is_at_most, is_equal_to,
        is_not_equal_to, is_between=[low, high] (both ends included), is_one_of=[...], is_empty=True.
        Empty values only match is_empty.
        The conditions, one at a time: is_above=, is_below=, is_at_least= and is_at_most= take a number (the last two
        include it), is_equal_to= and is_not_equal_to= one value, is_between=[low, high] a range with both ends,
        is_one_of=[...] a list, and is_empty=True finds the empty ones.
        """
        options = dict(above=is_above, below=is_below, at_least=is_at_least, at_most=is_at_most, equal_to=is_equal_to,
                       not_equal_to=is_not_equal_to, between=is_between, one_of=is_one_of, is_empty=is_empty)
        cond, words = self._condition("keep_each_number_that", options, extra)
        return self._keep(f"keep numbers {words}", cond)

    @friendly(renamed={"above": "is_above", "below": "is_below", "at_least": "is_at_least", "at_most": "is_at_most",
                       "equal_to": "is_equal_to", "not_equal_to": "is_not_equal_to", "between": "is_between",
                       "one_of": "is_one_of"})
    def remove_each_number_that(self: _Same, *extra, is_above=NOT_GIVEN, is_below=NOT_GIVEN, is_at_least=NOT_GIVEN, is_at_most=NOT_GIVEN,
                                is_equal_to=NOT_GIVEN, is_not_equal_to=NOT_GIVEN, is_between=NOT_GIVEN, is_one_of=NOT_GIVEN,
                                is_empty=NOT_GIVEN) -> _Same:
        """Remove the numbers that match one condition (the opposite of keep_each_number_that).

        numbers.remove_each_number_that(is_below=0)
        Same conditions as keep_each_number_that; is_between=[low, high] includes both ends.
        The conditions, one at a time: is_above=, is_below=, is_at_least= and is_at_most= take a number (the last two
        include it), is_equal_to= and is_not_equal_to= one value, is_between=[low, high] a range with both ends,
        is_one_of=[...] a list, and is_empty=True finds the empty ones.
        """
        options = dict(above=is_above, below=is_below, at_least=is_at_least, at_most=is_at_most, equal_to=is_equal_to,
                       not_equal_to=is_not_equal_to, between=is_between, one_of=is_one_of, is_empty=is_empty)
        cond, words = self._condition("remove_each_number_that", options, extra)
        return self._keep(f"remove numbers {words}", ~cond, kept_word=False)

    @friendly
    def keep_first_numbers(self: _Same, how_many=5) -> _Same:
        """Keep only the first numbers. numbers.keep_first_numbers(10)

        how_many= is how many numbers, the first thing in the brackets (5 unless you say).
        """
        n = check_whole("keep_first_numbers", "keep_first_numbers()", how_many, "numbers.keep_first_numbers(10)")
        mask = np.arange(self._values.size) < n
        return self._keep(f"keep the first {amount(n)}", mask)

    @friendly
    def keep_last_numbers(self: _Same, how_many=5) -> _Same:
        """Keep only the last numbers. numbers.keep_last_numbers(10)

        how_many= is how many numbers, the first thing in the brackets (5 unless you say).
        """
        n = check_whole("keep_last_numbers", "keep_last_numbers()", how_many, "numbers.keep_last_numbers(10)")
        mask = np.arange(self._values.size) >= self._values.size - n
        return self._keep(f"keep the last {amount(n)}", mask)

    @friendly(renamed={"seed": "with_seed"})
    def keep_random_numbers(self: _Same, how_many=5, with_seed=None) -> _Same:
        """Keep some numbers picked at random (they keep their order); a seed gives the same pick every time.

        numbers.keep_random_numbers(10, with_seed=1)
        how_many= is how many numbers, the first thing in the brackets (5 unless you say).
        """
        example = "numbers.keep_random_numbers(10, with_seed=1)"
        n = check_whole("keep_random_numbers", "keep_random_numbers()", how_many, example)
        with_seed = check_seed(with_seed, example)
        size = self._values.size
        if n > size:
            print(f"There are only {amount(size)}, so all of them are kept.")
            n = size
        picked = np.random.default_rng(with_seed).choice(size, size=n, replace=False)
        mask = np.zeros(size, dtype=bool)
        mask[picked] = True
        what = f"keep {n} random numbers" + (f" (seed {with_seed})" if with_seed is not None else "")
        kept = self._keep(what, mask)
        if with_seed is None:  # reflex sweep (2026-12-02): without a seed the pick changes each run, said out loud
            print("Other numbers each run; with_seed=1 picks the same numbers every time.")
        return kept

    @friendly
    def remove_empty_numbers(self: _Same) -> _Same:
        """Remove the empty (missing) values. numbers.remove_empty_numbers()"""
        return self._keep("remove empty values", ~self._empty_mask(), kept_word=False)

    @friendly
    def remove_duplicate_numbers(self: _Same, show=None) -> _Same:
        """Remove numbers that repeat an earlier number, so each number is left once, in its first place.

        numbers.remove_duplicate_numbers()
        show="positions" changes nothing and gives a table instead: each different number (smallest first), the
        position where it first comes and how many times it comes (NumPy unique_all). show="which number" gives, for
        each number, which of those different numbers it is, counting from 0 (NumPy unique_inverse).
        """
        import pandas as pd

        if show is not None:
            from .numpy_list_words import DUPLICATE_SHOWS

            if show not in DUPLICATE_SHOWS:
                raise choice_error("remove_duplicate_numbers", "show", show, list(DUPLICATE_SHOWS))
            from ..table import Table

            values = self._values.ravel()
            # equal_nan=True: empty values count as one value, as in the plain word (NumPy unique_all would keep
            # each empty value apart)
            found, first, inverse, counts = np.unique(values, return_index=True, return_inverse=True,
                                                      return_counts=True, equal_nan=True)
            if show == "positions":
                print(f"{amount(found.size, 'different number')}, smallest first (empty last), with where each first "
                      "comes (from 0) and how many times (NumPy unique_all, empty values counted once); the numbers do "
                      "not change.")
                return Table(pd.DataFrame({"number": found, "first position": first,
                                           "count": counts.astype(np.int64)}))
            print(f"Which of the {amount(found.size, 'different number')} (smallest first, counting from 0) each "
                  "number is (NumPy unique_inverse, empty values counted once); the numbers do not change.")
            return self._wrap(inverse.ravel().astype(np.int64))
        mask = ~pd.Series(self._values).duplicated().to_numpy()
        return self._keep("remove duplicate numbers", mask, kept_word=False)

    @friendly
    def fill_empty_numbers(self: _Same, with_value=None, with_the=None) -> _Same:
        """Fill the empty values with a number, or with the average, median, value above or value below.

        numbers.fill_empty_numbers(with_value=0)   or   numbers.fill_empty_numbers(with_the="average")
        with_the="line between neighbours" fills each gap on the straight line between the
        values just before and just after it; empty values at the start or end stay empty.
        """
        if (with_value is None) == (with_the is None):
            raise SimplydataError(
                ".fill_empty_numbers() needs exactly one of with_value= or with_the=."
                + self._example("fill_empty_numbers(with_value=0)")
                + self._example('fill_empty_numbers(with_the="average")')
            )
        if with_value is not None and not is_number(with_value):
            raise SimplydataError("with_value= needs a number, like with_value=0." + self._example("fill_empty_numbers(with_value=0)"))
        choice = None if with_the is None else str(with_the).strip().lower().replace("_", " ")
        if choice is not None:
            choice = choice.replace("neighbors", "neighbours")
        if choice is not None and choice not in FILL_CHOICES:
            raise choice_error("fill_empty_numbers", "with_the", with_the, FILL_CHOICES)
        empty = self._empty_mask()
        if not empty.any():
            print("There are no empty values to fill.")
            return self
        v = self._values.astype(float)
        if choice is None:
            new, how = np.where(empty, float(with_value), v), say(with_value)
        else:
            if choice in ("average", "median"):
                if empty.all():
                    raise SimplydataError(f"There are no numbers at all, so there is no {choice} to fill with.")
                value = np.nanmean(v) if choice == "average" else np.nanmedian(v)
                new = np.where(empty, value, v)
            elif choice == "line between neighbours":
                from .._stats import line_between_neighbours

                new = line_between_neighbours(np.where(empty, np.nan, v))
            else:
                import pandas as pd

                series = pd.Series(v)
                new = (series.ffill() if choice == "value above" else series.bfill()).to_numpy()
            how = f"the {choice}"
        left = int(np.isnan(new).sum())
        filled = int(empty.sum()) - left
        why = ("at the start or end, with a neighbour on one side only" if choice == "line between neighbours"
               else "nothing to copy from")
        print(f"Filled {amount(filled, 'empty value')}."
              + (f" {amount(left, 'value')} stayed empty ({why})." if left else ""))
        return self._change(f"fill empty values with {how}", new)

    # ================================================================== order
    @friendly
    def sort(self: _Same, biggest_first=False, show="numbers", then_by=None) -> _Same:
        """Put the numbers in order, smallest first; empty values go last. numbers.sort(biggest_first=True)

        then_by= other numbers (one for each) puts numbers that are the same in the order of those (NumPy lexsort).
        show="positions" changes nothing and gives new numbers instead: which number comes first, second ... in the
        sorted order, by its position (from 0) in the list: the first is where the smallest number is (NumPy argsort,
        stable; R order(x)).
        """
        from .numpy_list_words import SORT_SHOWS, sort_positions

        if not isinstance(biggest_first, bool):
            raise SimplydataError("biggest_first= needs True or False (no quotes)." + self._example("sort(biggest_first=True)"))
        if show not in SORT_SHOWS:
            raise choice_error("sort", "show", show, list(SORT_SHOWS))
        second = None
        if then_by is not None:
            second = to_array(then_by, "then_by=", "numbers.sort(then_by=other_numbers)").ravel()
            if second.size != self._values.size:
                raise SimplydataError(f"then_by= needs one number for each of yours ({self._values.size}); it has "
                                      f"{second.size}.")
        if show == "positions" or second is not None:
            order = sort_positions(self._values, biggest_first, second)
            how = "NumPy lexsort, then_by= for the ties" if second is not None else "NumPy argsort, stable"
            if show == "positions":
                print(f"Which number comes first, second ... in {'biggest' if biggest_first else 'smallest'}-first "
                      f"order, by its position counting from 0 ({how}); the numbers do not change.")
                return self._wrap(order.astype(np.int64))
            print(f"Sorted, {'biggest' if biggest_first else 'smallest'} first, ties in the order of then_by= ({how}).")
            return self._change("sort, then by other numbers", self._values[order])
        empty = self._empty_mask()
        filled = np.sort(self._values[~empty], kind="stable")
        if biggest_first:
            filled = filled[::-1]
        new = np.concatenate([filled, self._values[empty]])
        return self._change("sort, biggest first" if biggest_first else "sort, smallest first", new)

    @friendly
    def reverse(self: _Same) -> _Same:
        """Turn the order round: the last number comes first. numbers.reverse()"""
        return self._change("reverse", self._values[::-1].copy())

    @friendly
    def turn_into_running_total(self: _Same, show="total") -> _Same:
        """Each number becomes the total so far (the cumulative sum): 1, 2, 3 becomes 1, 3, 6.

        numbers.turn_into_running_total()
        Empty values stay empty and are skipped in the total, like pandas cumsum(). show="product" gives the
        product so far instead: 1, 2, 3 becomes 1, 2, 6 (NumPy nancumprod, R cumprod).
        """
        from .numpy_list_words import RUNNING_SHOWS, running_product

        if show not in RUNNING_SHOWS:
            raise choice_error("turn_into_running_total", "show", show, list(RUNNING_SHOWS))
        if show == "product":
            out, how = running_product(self._values)
            print(f"Each of the {self._values.size} numbers is now the product so far ({how}; empty values stay "
                  "empty).")
            return self._change("running product", out)
        empty = self._empty_mask()
        totals = np.cumsum(np.where(empty, 0, self._values))
        if empty.any():
            totals = np.where(empty, np.nan, totals)
        return self._change("running total", totals)

    # ================================================================== into a grid
    @friendly
    def make_number_grid(self, rows=None, columns=None):
        """Make a NEW grid from these numbers, filled row by row. grid = numbers.make_number_grid(columns=3)

        Give rows= or columns= (or both); the numbers must fill the grid exactly.
        """
        from .numbers import number_grid

        return number_grid(self, rows=rows, columns=columns)
