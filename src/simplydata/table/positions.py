"""Choosing rows and columns by position, one row or one cell, and turning the table upside down.

Positions count from 0, as in Python and as the printed row numbers do (table.show()); -1 is the last.
A run with to= includes both ends:

    table.keep_rows_by_position(10, to=20)       rows 10 to 20 (11 rows, as iloc[10:21])
    table.keep_rows_by_position(0, step=10)      every 10th row: 0, 10, 20 ...
    table.keep_rows_by_position([0, 4, 8])       these rows, in this order
    table.remove_rows_by_position([12, 40])      the rows show_rows_with_outliers() pointed to
    table.keep_columns_by_position(0, to=2)      the first three columns
    table.get_row(0)                                 the first row, as a dict (the table does not change)
    table.get_cell_at(row=0, column="marks")         one cell (the table does not change)
    table.reverse_rows()                         the last row first

Positions are of the table as it is now: after any step the rows are numbered again from 0.
Every step copies (narwhals slicing and gathering), so there are no views and no
SettingWithCopy surprises; undo() takes each step back.
"""

from __future__ import annotations

import numbers as _nb

import numpy as np

from ._row_sentences import changed_hint
from .._typing import _Same

import narwhals as nw

from .._errors import (SimplydataError, SimplydataTypeError, SimplydataValueError, friendly, given_by_name,
                       option_error)
from .._positions import read_positions
from ._base import whole_with_gaps
from .columns import _plain_cell
from .conditions import _rows
from .rows import COLUMN_OPTIONS, CONDITIONS



def _is(key: str) -> str:
    """The condition option as it is written now: above -> is_above (the old names stop with the new name)."""
    return key if key.startswith("is_") or key in ("contains", "starts_with", "ends_with") else f"is_{key}"

def _flat_positions(positions) -> list:
    """The positions given, as a flat list (a NumPy array, a range, a list or one position)."""
    if isinstance(positions, np.ndarray):
        return list(positions.ravel())
    if isinstance(positions, (list, tuple, range)):
        return list(positions)
    return [positions]


def _negative(value) -> bool:
    return isinstance(value, _nb.Integral) and not isinstance(value, (bool, np.bool_)) and value < 0


def _positions_in_group(given, positions, to, step, size: int) -> set:
    """The places (from 0) that the positions pick in a group of this size, negative ones from its end, as pandas
    groupby().nth() picks them: a position past either end picks nothing; a run is cut at the ends, as a slice."""
    if isinstance(positions, (list, tuple, range, np.ndarray)) or (to is None and step is None):
        found = set()
        for v in given:
            i = int(v) + size if int(v) < 0 else int(v)
            if 0 <= i < size:
                found.add(i)
        return found
    start = int(positions)
    start = max(start + size, 0) if start < 0 else start
    if to is None or (isinstance(to, str) and to.strip().lower() == "last"):
        end = size - 1
    else:
        end = int(to) + size if int(to) < 0 else int(to)
    return set(range(start, min(end, size - 1) + 1, int(step) if step else 1))


def _said_positions(positions, to, step) -> str:
    shown = list(positions) if isinstance(positions, (range, np.ndarray)) else positions
    if isinstance(shown, list):
        shown = [int(v) for v in shown]
    words = f"the rows at {shown}" if isinstance(shown, (list, tuple)) else f"row {int(positions)}"
    if to is not None:
        words = f"rows {int(positions)} to {to if isinstance(to, str) else int(to)}"
    return words + (f", every {int(step)}" if step else "")


def _columns_word(n: int) -> str:
    return f"{n} column" if n == 1 else f"{n} columns"


class PositionWords:
    # ================================================================== helpers
    def _no_conditions(self, step: str, positions, conditions: dict, what: str = "rows"):
        """keep_rows_by_position("marks", is_above=50) by mistake: point to the word that chooses by value."""
        if not conditions:
            return
        key = next(iter(conditions))
        verb = "keep" if step.startswith("keep") else "remove"
        if what == "rows" and (key in CONDITIONS or key[3:] in CONDITIONS):
            column = positions if isinstance(positions, str) else "marks"
            raise SimplydataError(
                f".{step}() chooses rows by their place in the table, not by their values.\n"
                f'For rows whose values meet a condition write table.{verb}_rows_where("{column}", {_is(key)}=...).\n'
                'For example:  table.keep_rows_where("marks", is_above=50)   (with sdata.get_example("marks"))'
            )
        if what == "columns" and (key in COLUMN_OPTIONS or key in ("of_kind", "matches_pattern")):
            raise SimplydataError(
                f".{step}() chooses columns by their place in the table. To choose them by name or kind "
                f"write table.{verb}_columns({key}=...).\n"
                'For example:  table.keep_columns(of_kind="number")   (with sdata.get_example("marks"))'
            )
        raise option_error(step, key, ["positions", "to", "step"])

    def _row_hint(self, value):
        """An extra line when a column name is given where a row position goes."""
        if isinstance(value, str) and value in self._columns:
            return (f'"{value}" is a column. For rows whose {value} meets a condition use '
                    f'table.keep_rows_where("{value}", is_above=50); for the column itself, table.keep_columns("{value}").')
        return None

    def _column_hint(self, value):
        if isinstance(value, str):
            if value in self._columns:
                return f'Columns can also be chosen by name: table.keep_columns("{value}").'
            return 'Columns can also be chosen by name: table.keep_columns("name", "marks").'
        return None

    def _rows_picked(self, step: str, positions, to, step_size, example: str):
        return read_positions(
            step, positions, to, step_size, len(self._frame), noun="row", count_noun="rows",
            owner="The table has", example=example, last_hint="table.keep_last_rows(3)",
            after_hint="to turn the table upside down use table.reverse_rows()", other_hint=self._row_hint,
        )

    def _keep_positions_in_groups(self, positions, to, step_size, for_each, remove=False):
        """keep_rows_by_position(..., for_each_group_in=): the positions counted inside each group. remove=True is
        remove_rows_by_position(..., for_each_group_in=) (reflex sweep, 2026-12-02): the other rows stay, as pandas
        df.drop(df.groupby(...).nth([...]).index)."""
        word = "remove_rows_by_position" if remove else "keep_rows_by_position"
        verb = "Removed" if remove else "Kept"
        example = f'table.{word}([0, 2], for_each_group_in="name")   (with sdata.get_example("marks"))'
        keys = self._for_each(word, for_each, None, f'table.{word}([0, 2], for_each_group_in="name")')
        given = _flat_positions(positions)
        if any(isinstance(p, str) and p.strip().lower() == "last" for p in given):
            raise SimplydataError('"last" differs from group to group. For the last row of each group write '
                                  f'table.{word}(-1, for_each_group_in="name")'
                                  + ("" if remove else ' or table.keep_last_rows(1, for_each_group_in="name")')
                                  + '; to="last" goes to the end of each group.\nFor example:  ' + example)
        place = self._place_in_group(keys)
        largest = int(place.max()) + 1 if len(place) else 0
        picked = read_positions(
            word, positions, to, step_size, largest, noun="row", count_noun="rows", owner="The biggest group has",
            example=example, last_hint='table.keep_last_rows(3, for_each_group_in="name")', other_hint=self._row_hint,
        )
        groups = len(self._frame.select(keys).unique())
        label = ", ".join(f'"{k}"' for k in keys)
        if any(_negative(p) for p in [*given, to]):
            # negative positions count from the end of EACH group, as pandas groupby().nth(-1) does (a NumPy whole
            # number, an array or a range too), never from the end of the biggest group
            back = self._place_in_group(keys, from_end=True).to_numpy()
            front = place.to_numpy()
            sizes = front + back + 1
            chosen = {int(s): _positions_in_group(given, positions, to, step_size, int(s)) for s in set(sizes.tolist())}
            keep = np.array([(int(p) in chosen[int(s)]) != remove for p, s in zip(front, sizes)], dtype=bool)
            new = self._frame.filter(nw.new_series("_keep_", keep, nw.Boolean, backend=self._frame.implementation))
            self._not_every_row(word, new, example)
            said = _said_positions(positions, to, step_size)
            print(f"{verb} {said} of each group of {label}, negative positions counted from the end of each group as "
                  f"pandas groupby().nth() does ({self._of_rows(new, remove)}; {groups} "
                  f"group{'s' if groups != 1 else ''})." + changed_hint(len(self._frame), len(new), self))
            return self._change(f"{'remove' if remove else 'keep'} {said} of each group of {', '.join(keys)}", new)
        wanted = [int(i) for i in (picked.indices if isinstance(picked.indices, range) else picked.array())]
        chosen = nw.col(place.name).is_in(wanted)
        new = self._frame.with_columns(place).filter(~chosen if remove else chosen).drop(place.name)
        self._not_every_row(word, new, example)
        print(f"{verb} {picked.words()} of each group of {label} ({self._of_rows(new, remove)}; "
              f"{groups} group{'s' if groups != 1 else ''})." + changed_hint(len(self._frame), len(new), self))
        return self._change(f"{'remove' if remove else 'keep'} {picked.short_words()} of each group of "
                            f"{', '.join(keys)}", new)

    def _not_every_row(self, word, new, example):
        if word.startswith("remove") and not len(new) and len(self._frame):
            raise SimplydataError("That would remove every row. Keep at least one.\nFor example:  " + example)

    def _of_rows(self, new, remove) -> str:
        """"5 of 54 rows" kept, or removed."""
        total = len(self._frame)
        return f"{total - len(new) if remove else len(new)} of {_rows(total)}"

    def _columns_picked(self, step: str, positions, to, step_size, example: str):
        return read_positions(
            step, positions, to, step_size, len(self._columns), noun="column", count_noun="columns",
            owner="The table has", example=example, last_hint='keep_columns_by_position("last")',
            after_hint="for another order list them, like [2, 1, 0]", other_hint=self._column_hint,
        )

    # ================================================================== rows by position
    @friendly
    def keep_rows_by_position(self: _Same, positions=None, to=None, step=None, for_each_group_in=None,
                              **conditions) -> _Same:
        """Keep rows by their position, counting from 0 as in Python: a run, every n-th row, or a list.

        table = sdata.get_example("marks")
        table.keep_rows_by_position(10, to=20)
        Both ends are included, so rows 10 to 20 are 11 rows (pandas df.iloc[10:21]). to="last" goes to the end;
        step=10 keeps every 10th row (0, 10, 20 ...); a list such as [0, 4, 8] keeps those rows in that order; -1
        is the last row. The numbers are the ones table.show() prints, as pandas and Python count.
        for_each_group_in= counts the positions inside each group instead, so [0, 2] keeps the first
        and third row of every group; the rows keep their order in the table (pandas
        groupby().nth([0, 2]), Polars filter(pl.int_range(pl.len()).over(...).is_in([0, 2]))):
          table.keep_rows_by_position([0, 2], for_each_group_in="name")
        """
        example = 'table.keep_rows_by_position(10, to=20)   (with sdata.get_example("marks"))'
        self._no_conditions("keep_rows_by_position", positions, conditions)
        if for_each_group_in is not None:
            return self._keep_positions_in_groups(positions, to, step, for_each_group_in)
        picked = self._rows_picked("keep_rows_by_position", positions, to, step, example)
        total = len(self._frame)
        if isinstance(picked.indices, range):
            r = picked.indices
            new = self._frame[r.start:r.stop:r.step]
        else:
            new = self._frame[picked.array().tolist()]
        print(f"Kept {picked.words()}{picked.in_order()} ({len(new)} of {_rows(total)})."
              + changed_hint(total, len(new), self))
        if picked.note:
            print(picked.note.format(verb="kept"))
        return self._change(f"keep {picked.short_words()}", new)

    @friendly
    def remove_rows_by_position(self: _Same, positions=None, to=None, step=None, for_each_group_in=None,
                                **conditions) -> _Same:
        """Remove rows by their position, counting from 0 as in Python: a run, every n-th row, or a list.

        table = sdata.get_example("marks")
        table.remove_rows_by_position([12, 40])
        The opposite of keep_rows_by_position, with the same positions: remove_rows_by_position(0)
        removes the first row (a second header read as data), (1, step=2) every 2nd row.
        for_each_group_in= counts the positions inside each group, as keep_rows_by_position does, and removes
        those rows (pandas df.drop(df.groupby("name").nth(0).index)):
          table.remove_rows_by_position(0, for_each_group_in="name")   each child's first row goes
        """
        example = 'table.remove_rows_by_position([12, 40])   (with sdata.get_example("marks"))'
        self._no_conditions("remove_rows_by_position", positions, conditions)
        if for_each_group_in is not None:
            return self._keep_positions_in_groups(positions, to, step, for_each_group_in, remove=True)
        picked = self._rows_picked("remove_rows_by_position", positions, to, step, example)
        total = len(self._frame)
        if len(picked) == total:
            raise SimplydataError("That would remove every row. Keep at least one.\nFor example:  " + example)
        new = self._frame[picked.kept_positions(total).tolist()]
        print(f"Removed {picked.words()} ({len(picked)} of {_rows(total)}). {_rows(len(new))} left."
              + changed_hint(total, len(new), self))
        if picked.note:
            print(picked.note.format(verb="removed"))
        return self._change(f"remove {picked.short_words()}", new)

    # ================================================================== columns by position
    @friendly
    def keep_columns_by_position(self: _Same, positions=None, to=None, step=None, **conditions) -> _Same:
        """Keep columns by their position, counting from 0 at the left, as in Python; it says which columns they were.

        table = sdata.get_example("marks")
        table.keep_columns_by_position(0, to=2)
        Both ends are included, so (0, to=2) is the first three columns, as pandas df.iloc[:, 0:3]. "last" and -1
        are the last column; step=2 keeps every 2nd column; a list such as [2, 0] keeps those columns in that order.
        """
        example = 'table.keep_columns_by_position(0, to=2)   (with sdata.get_example("marks"))'
        self._no_conditions("keep_columns_by_position", positions, conditions, what="columns")
        picked = self._columns_picked("keep_columns_by_position", positions, to, step, example)
        names = [self._columns[i] for i in picked.indices]
        print(f"Kept {picked.words()}: {', '.join(names)}.")
        if picked.note:
            print(picked.note.format(verb="kept"))
        return self._change(f"keep {picked.short_words()} ({', '.join(names)})", self._frame.select(names))

    @friendly
    def remove_columns_by_position(self: _Same, positions=None, to=None, step=None, **conditions) -> _Same:
        """Remove columns by their position, counting from 0 at the left, as in Python; it says which columns they were.

        table = sdata.get_example("marks")
        table.remove_columns_by_position(0)
        Handy for the "Unnamed: 0" column a CSV file often brings. Same positions as
        keep_columns_by_position.
        """
        example = 'table.remove_columns_by_position(0)   (with sdata.get_example("marks"))'
        self._no_conditions("remove_columns_by_position", positions, conditions, what="columns")
        picked = self._columns_picked("remove_columns_by_position", positions, to, step, example)
        if len(picked) == len(self._columns):
            raise SimplydataError("That would remove every column. Keep at least one.\nFor example:  " + example)
        names = [self._columns[i] for i in picked.indices]
        left = len(self._columns) - len(names)
        print(f"Removed {picked.words()}: {', '.join(names)}. {_columns_word(left)} left.")
        if picked.note:
            print(picked.note.format(verb="removed"))
        return self._change(f"remove {picked.short_words()} ({', '.join(names)})", self._frame.drop(names))

    # ================================================================== looking at one row or cell
    def _one_row(self, step: str, position, example: str) -> int:
        """A row position (from 0 as in Python, negative from the end, or "last"), checked; gives it counting from 0."""
        if isinstance(position, (list, tuple, range)):
            raise SimplydataError(
                f".{step}() looks at one row. For several rows use "
                f"table.keep_rows_by_position({list(position)!r}).\nFor example:  {example}"
            )
        picked = read_positions(step, position, None, None, len(self._frame), noun="row", count_noun="rows",
                                owner="The table has", example=example, last_hint='table.get_row("last")',
                                other_hint=self._row_hint)
        return picked.indices[0]

    @friendly
    def get_row(self, position=None):
        """One row as a plain dict of column: value, counting from 0 as in Python. table.get_row(0)

        table = sdata.get_example("marks")
        table.get_row(0)
        get_row(0) is the first row, get_row(-1) and table.get_row("last") the last. Empty cells become None. The
        table does not change. As pandas df.iloc[0].to_dict() and Polars df.row(0, named=True).
        A column of whole numbers with empty cells gives whole numbers (56, as Polars gives), although pandas keeps
        such a column as decimals (56.0); once its empty cells are filled, pandas may keep it as decimals.
        """
        example = 'table.get_row(0)   (with sdata.get_example("marks"))'
        if position is None:
            raise SimplydataTypeError('.get_row() needs which row, counting from 0 as in Python, like table.get_row(0) or table.get_row(-1).'
                                      f"\nFor example:  {example}")
        i = self._one_row("row", position, example)
        # each cell read from its own column, so a whole-number column stays whole numbers (pandas df.iloc[2] puts
        # a row of numbers into one kind, decimals, when one of them is a decimal), also when it has empty cells
        return {name: self._cell(i, name) for name in self._columns}

    def _cell(self, i: int, name):
        """One cell as a plain Python value; a whole number in a column of whole numbers with empty cells stays a
        whole number (pandas keeps such a column as decimals)."""
        value = _plain_cell(self._frame.item(i, name))
        if isinstance(value, float) and self._frame.implementation.is_pandas() and whole_with_gaps(
                self._frame.to_native()[name]):
            return int(value)
        return value

    @friendly
    def get_cell_at(self, row=None, column=None):
        """The value in one cell: a row counting from 0 and a column by name. table.get_cell_at(row=0, column="marks")

        table = sdata.get_example("marks")
        table.get_cell_at(row=0, column="marks")
        Rows count from 0, as in Python: row=0 is the first row, row=-1 and row="last" the last. An empty cell gives
        None, with a note. The table does not change. As pandas df.iloc[0]["marks"] and Polars df.item(0, "marks").
        A column of whole numbers with empty cells gives whole numbers (56, as Polars gives), although pandas keeps
        such a column as decimals (56.0); once its empty cells are filled, pandas may keep it as decimals.
        row=range(3, 6) gives the cells of rows 3, 4 and 5, and row=[3, 5, 9] those rows in that order (counting
        from 0): sdata.number_list for a column of numbers, else a plain list (as pandas df["marks"].iloc[3:6]).
        row= a name picks the row whose first column holds that name, as the terms of a result table:
        result.get_cell_at("hours", "estimate") on the result of table.explain(...), and fit.get_cell_at("R squared",
        "value") on table.explain(..., show="how well it fits") (pandas df.loc["hours", "estimate"] with the first
        column as the index).
        On a table of one row, such as the result of a test, the row may be left out: result.get_cell_at("p-value")
        or result.get_cell_at(column="p-value") reads the only row.
        """
        example = 'table.get_cell_at(row=0, column="marks")   (with sdata.get_example("marks"))'
        if (len(self._frame) == 1 and column is None and isinstance(row, str) and row in self._columns
                and "row" not in given_by_name()):  # only one value in its place is read as the column, never row=
            label = self._columns[0]
            if label != row and row in [_plain_cell(v) for v in self._frame[label].to_list()]:
                raise SimplydataValueError(  # "In the face of ambiguity, refuse the temptation to guess"
                    f'"{row}" is both a column and the row named in the first column "{label}", so it can be read '
                    "two ways:\n"
                    f'  table.get_cell_at(column="{row}")          the "{row}" column of the only row\n'
                    f'  table.get_cell_at("{row}", "<column>")     the row "{row}", in another column')
            row, column = None, row  # result.get_cell_at("p-value"): the column of a one-row table
        if len(self._frame) == 1 and row is None and column is not None:
            row = 0  # one row to read: row= may be left out (Manish, 2026-12-01, Python merge)
        if row is None or column is None:
            missing = " and ".join(o for o, v in (("row=", row), ("column=", column)) if v is None)
            raise SimplydataTypeError(f".get_cell_at() needs {missing}: a row counting from 0 (as in Python) and a column name.\n"
                                      f"For example:  {example}")
        if not isinstance(column, str):
            raise SimplydataError(
                f'column= takes the column\'s name, like column="marks" (you gave {column!r}). '
                "For a column by position use table.keep_columns_by_position(1).\n"
                f"For example:  {example}"
            )
        self._need_columns(column)
        if isinstance(row, (list, tuple, range)):  # several rows, counting from 0 (as keep_rows_by_position)
            return self._cells_at(row, column)
        if isinstance(row, str) and row.strip().lower() != "last" and not row.strip().lstrip("-").isdigit():
            i = self._row_named(row)
        else:
            i = self._one_row("get_cell_at", row, example)
        value = self._cell(i, column)
        if value is None:
            print(f'Note: row {i}, column "{column}" is empty.')
        return value

    @friendly
    def get_cell_where(self, condition=None, column=None):
        """The value in one cell: the one row that meets a written condition, the column by name.
        table.get_cell_where('city == "Frostby" and month == "Mar"', column="temperature")

        table = sdata.get_example("weather")
        table.get_cell_where('city == "Frostby" and month == "Mar"', column="temperature")
        The condition is written as in keep_rows_where (== != < <= > >=, and, or, not, in [...], is empty; text in
        quotes). Exactly one row must meet it: when no row or several rows do, it stops, says how many, and gives the
        code for all of them, keep_rows_where(...).get_column(...). An empty cell gives None, with a note. The table
        does not change. As pandas df.loc[(df["city"] == "Frostby") & (df["month"] == "Mar"), "temperature"].item()
        and Polars df.filter(...).item(0, "temperature"); get_cell_at picks the row by its position instead.
        """
        from ._row_sentences import why_no_row_written

        example = ("table.get_cell_where('city == \"Frostby\" and month == \"Mar\"', column=\"temperature\")   "
                   '(with sdata.get_example("weather"))')
        text = condition.strip() if isinstance(condition, str) else ""
        if not text or text.isidentifier():
            named = f' "{text}" is a column name: say what its cell should be.' if text in self._columns else ""
            raise SimplydataError(f".get_cell_where() needs a written condition that picks one row, in quotes.{named}"
                                  f"\nFor example:  {example}")
        if not isinstance(column, str):
            raise SimplydataError(".get_cell_where() needs column=, the name of the column to read the cell from."
                                  f"\nFor example:  {example}")
        self._need_columns(column)
        true, _ = self._read_condition("get_cell_where", text)
        index = "_simplydata_row_"
        rows = self._frame.with_row_index(index).filter(true)[index].to_list()  # pandas df.loc[mask], Polars filter
        if len(rows) != 1:
            quote = "'" if "'" not in text else '"'
            code = f'table.keep_rows_where({quote}{text}{quote}).get_column("{column}")'
            if rows:
                shown = ", ".join(map(str, rows[:5])) + (" ..." if len(rows) > 5 else "")
                found = f"{len(rows)} rows meet the condition {text} (rows {shown}, counting from 0)."
            else:
                reason = why_no_row_written(self._frame, text)
                found = f"No row meets the condition {text}" + (f": {reason}" if reason else ".")
            raise SimplydataError(f"{found} get_cell_where reads the cell of exactly one row: add to the condition "
                                  f"so that one row meets it, or, for the cells of every row that meets it:\n  {code}")
        value = self._cell(rows[0], column)
        if value is None:
            print(f'Note: row {rows[0]}, column "{column}" is empty.')
        return value

    def _row_named(self, name: str) -> int:
        """get_cell_at("hours", ...): the row whose first column holds the name (missing-pieces names, 2026-11-30)."""
        first = self._columns[0]
        values = [_plain_cell(v) for v in self._frame[first].to_list()]
        found = [i for i, v in enumerate(values) if isinstance(v, str) and v == name]
        if len(found) == 1:
            return found[0]
        if found:
            raise SimplydataError(f'"{name}" is in {len(found)} rows of the first column "{first}" (rows '
                                  f"{', '.join(str(i) for i in found)}); give the row by its position instead (counting from 0).")
        from .models_extra import FIT_MEASURES

        if first == "term" and name in FIT_MEASURES:  # D2a's fit rows (2026-11-30) are a table of their own now
            raise SimplydataError(f'"{name}" is a fit measure, and this table has one row per term. The fit measures '
                                  'come back as a table of their own, one row each:\n'
                                  f'  table.explain(..., show="how well it fits").get_cell_at("{name}", "value")')
        names = [v for v in values if isinstance(v, str)]
        shown = ", ".join(f'"{v}"' for v in names[:12]) + (" ..." if len(names) > 12 else "")
        raise SimplydataError(f'row="{name}" names a row by its first column, "{first}", but no row there is called '
                              f'"{name}"' + (f". The names there: {shown}." if names else ", which holds no names.")
                              + ' Rows by position count from 0, as in Python: table.get_cell_at(row=0, column="marks").')

    def _cells_at(self, rows, column):
        """get_cell_at(row=range(3, 6) or [3, 5, 9], column=...): the cells of those rows, in that order."""
        example = 'table.get_cell_at(row=range(3, 6), column="marks")   (with sdata.get_example("marks"))'
        picked = self._rows_picked("get_cell_at", rows, None, None, example)
        positions = [int(i) for i in picked.array()]
        cells = self._frame[positions][column]  # narwhals: the rows by position, then the column (its own kind)
        empty = [p for p, v in zip(positions, cells.to_list()) if _plain_cell(v) is None]
        if empty:
            print(f'Note: column "{column}" is empty in row{"s" if len(empty) != 1 else ""} '
                  f'{", ".join(str(p) for p in empty)}.')
        dtype = self._frame.schema[column]
        if dtype.is_numeric():
            from ..numbers import number_list

            whole = dtype.is_integer() and not cells.null_count()
            return number_list(cells.cast(nw.Int64 if whole else nw.Float64).to_numpy())
        return [_plain_cell(v) for v in cells.to_list()]

    # ================================================================== order
    @friendly
    def reverse_rows(self: _Same) -> _Same:
        """Turn the table upside down: the last row comes first. table.reverse_rows()

        table = sdata.get_example("marks")
        table.reverse_rows()
        For an order by the values in a column use table.sort_by("marks", biggest_first=True).
        """
        total = len(self._frame)
        print(f"Reversed the order of the {_rows(total)}: the last row is now first.")
        return self._change("reverse the order of the rows", self._frame[::-1])

