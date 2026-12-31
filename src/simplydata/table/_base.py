"""The heart of simplydata tables.

A table holds its data in a narwhals frame, so every word is written once and runs on
both pandas (normal files) and Polars (big files, Polars tables, fast=True).

Every step that changes the table goes through self._change(...), which remembers the
table as it was before. That gives undo(), show_steps() and start_again() for free.
Summaries never change the table; they return a new, small table.
"""

from __future__ import annotations

from .._typing import _Same

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..chart import Chart

import math
import sys
from pathlib import Path

import narwhals as nw

from .. import _zone_clock
from .._data import load_native
from ._safe_save import (_some, could_not_save, finished_file, mixed_columns, mixed_words, note_dates_as_text, note_formulas,
                         note_infinite_numbers, note_long_numbers, note_other_formulas, note_short_seconds, note_shortened_numbers, write_json)
from ._same_line import line_run, reminder, where_your_code_is
from .._errors import (MissingWordError, PickingError, SimplydataError, choice_error, column_error, friendly,
                       missing_word_error, old_word_error, other_name_error, suggest)
from .._errors import _NOTED, SimplydataAttributeError, SimplydataFileNotFoundError, SimplydataTypeError

HISTORY_LIMIT = 30  # how many steps undo() can take back
SHOW_LIMIT = 1000  # table.show() with no rows= shows at most this many rows
REPR_WHOLE_LIMIT = 10_000  # a Polars table up to this size is shown whole in notebooks
REPR_ENDS = 30  # a bigger one shows this many rows from the start and the end
SAVE_TYPES = ("csv", "tsv", "xlsx", "parquet", "json",
              # tables phase, batch 3 (P38): each written by pandas itself (DuckDB for .duckdb)
              "csv.gz", "tsv.gz", "feather", "jsonl", "dta", "html", "sqlite", "db", "duckdb",
              # families for 100 %, batches 1-2: a finished table for a paper (Polars Markdown, pandas to_latex,
              # python-docx)
              "md", "tex", "docx",
              # families for 100 %, batch 31 (T8): Polars write_avro, pandas to_orc and to_xml; HDF5 (owner's
              # decision D3: pandas to_hdf, PyTables)
              "avro", "orc", "xml", "h5", "hdf5")
PAPER_TYPES = ("md", "tex", "docx")
DATABASE_TYPES = ("sqlite", "db", "duckdb")  # these hold tables by name: save(..., in_table="river")
# Times with a time zone in files that have no place for the zone name (see Table._file_frame)
OFFSET_TEXT_TYPES = ("csv", "tsv", "csv.gz", "tsv.gz")  # written as text with the UTC offset, read back as UTC times
NO_ZONE_TYPES = {"xlsx": "Excel", "dta": "Stata"}  # written as the clock times of their zone, without the zone
TIME_WITH_OFFSET = "%Y-%m-%d %H:%M:%S%.f%:z"  # Polars dt.to_string: 2024-07-01 23:45:00-04:00 (pandas' own CSV text)
# Text files end each line with \n on every computer, as Polars writes them (pandas would write \r\n on Windows)
LINE_END = "\n"


def _plain_time_text(native):
    """The text pandas to_csv writes for a Polars column of times without a time zone, so a .csv file is the same on
    both engines: 2024-07-01 when every time is at midnight, else 2024-07-01 23:45:00 with as many decimals of a second
    as the values need (none, 3, 6 or 9). Polars write_csv would write 2024-07-01T23:45:00.000000."""
    filled = native.drop_nulls()
    parts = [filled.dt.hour(), filled.dt.minute(), filled.dt.second(), filled.dt.nanosecond()]
    if all((part == 0).all() for part in parts):
        return native.dt.to_string("%Y-%m-%d")
    fraction = parts[3]
    digits = next((d for d, step in ((0, 10**9), (3, 10**6), (6, 10**3)) if (fraction % step == 0).all()), 9)
    return native.dt.to_string("%Y-%m-%d %H:%M:%S" + (f"%.{digits}f" if digits else ""))


def _clock_text(native):
    """The text pandas to_csv writes for a Polars column of times of day: 01:02:03, or 04:05:06.500000 when the time
    has parts of a second (Python's own text of a time). Polars write_csv would write 01:02:03.000000000."""
    whole, fine = native.dt.to_string("%H:%M:%S"), native.dt.to_string("%H:%M:%S%.6f")
    return whole.zip_with(native.dt.nanosecond() == 0, fine)


def _duration_text(native):
    """The text pandas to_csv writes for a Polars column of durations (0 days 01:00:00); Polars write_csv cannot write
    durations at all. pandas to_csv itself writes the column, so the text is that of the pandas installed (pandas
    3.0 writes 0 days 01:00:00 where a later pandas writes 0 days 01:00:00.000000 next to a value with decimals)."""
    import polars as pl

    values = native.to_pandas()
    lines = values.to_frame().to_csv(index=False, header=False, lineterminator="\n").split("\n")[:len(values)]
    texts = [None if empty else text for text, empty in zip(lines, values.isna().tolist())]
    return pl.Series(native.name, texts, dtype=pl.String)


def _true_false_text(native):
    """True and False, as pandas to_csv writes them (Polars write_csv would write true and false)."""
    import polars as pl

    return native.replace_strict({True: "True", False: "False"}, return_dtype=pl.String)


def polars_text(column):
    """A Polars column as the text a reader expects: dates as 2026-03-01 (with the time, 2026-03-01 14:30:00, only
    when a cell has one; fractions of a second only when there are some), other values as Polars writes them."""
    import datetime

    import polars as pl

    kind = column.dtype
    if isinstance(kind, pl.Datetime):
        filled = column.drop_nulls()
        at_midnight = bool((filled.dt.time() == datetime.time(0)).all()) if len(filled) else True
        fractions = bool((filled.dt.microsecond() != 0).any()) if len(filled) else False
        layout = "%Y-%m-%d" if at_midnight else ("%Y-%m-%d %H:%M:%S%.f" if fractions else "%Y-%m-%d %H:%M:%S")
        return column.dt.to_string(layout)
    if kind == pl.Date:
        return column.dt.to_string("%Y-%m-%d")
    return column.cast(pl.String)


def _json_dates_note(pandas_table):
    dates = [c for c in pandas_table.columns if str(pandas_table[c].dtype).startswith("datetime")]
    if dates:  # real-chains replay (row 649): pandas warned with its file path
        print(f"Note: the dates in {', '.join(map(str, dates))} are written as milliseconds since 1970-01-01, pandas "
              "to_json's way; a .csv or .parquet file keeps them as dates.")


def counted(n: int, word: str) -> str:
    """1 column, 2 columns: a count with its word in the singular or the plural."""
    return f"{n} {word}" if n == 1 else f"{n} {word}s"


def _to_polars(native):
    """Polars from_pandas, with the order of ordered names (low < middle < high) kept, as pl.Enum: from_pandas makes
    them a Categorical, which sorts by the alphabet."""
    import pandas as pd
    import polars as pl

    made = pl.from_pandas(native)
    ordered = {name: native[name].cat.categories for name in native.columns
               if isinstance(native[name].dtype, pd.CategoricalDtype) and native[name].cat.ordered}
    return made.with_columns(pl.col(name).cast(pl.Enum(list(names))) for name, names in ordered.items()
                             if all(isinstance(v, str) for v in names))


def _names_given_twice(native) -> list:
    names = list(getattr(native, "columns", []))
    return [name for name in dict.fromkeys(names) if names.count(name) > 1] if len(set(names)) < len(names) else []


def stable_sort(frame, columns, descending=False):
    """Sort a narwhals frame with its own engine's stable sort, empty cells last: pandas sort_values(kind="stable",
    na_position="last") or Polars sort(maintain_order=True, nulls_last=True). Rows that tie keep the order they came
    in, from the parent package itself (no tiebreak of ours), and the frame stays in its own engine."""
    columns = [columns] if isinstance(columns, str) else list(columns)
    directions = [descending] * len(columns) if isinstance(descending, bool) else list(descending)
    native = frame.to_native()
    if frame.implementation.is_polars():
        native = native.sort(columns, descending=directions, nulls_last=True, maintain_order=True)
    else:
        try:
            native = native.sort_values(columns, ascending=[not d for d in directions], kind="stable",
                                        na_position="last")
        except TypeError:  # text and numbers in one column have no order
            mixed = mixed_columns(native, columns)
            if not mixed:
                raise
            raise SimplydataError(f"The rows cannot be put in order: {mixed_words(mixed[0])}") from None
    return nw.from_native(native, eager_only=True)


def show(native):
    """Show a table nicely: a real table in Jupyter/VS Code, text elsewhere.

    IPython is looked up, never imported: when Jupyter or IPython runs the code it is loaded already, and in a plain
    Python prompt or script there is no IPython to ask."""
    ipython = sys.modules.get("IPython")
    if ipython is not None and getattr(ipython, "get_ipython", lambda: None)() is not None:
        from IPython.display import display

        display(native)
        return
    print(native)


WHOLE_LIMIT = 2**53  # decimals above this are not all whole numbers that a decimal can hold exactly


def whole_with_gaps(native_column) -> bool:
    """A pandas column of decimals only because it has empty cells: every filled cell is a whole number and at least
    one cell is empty (pandas keeps 1, None, 3 as 1.0, NaN, 3.0; Polars keeps whole numbers whole). Such a column is
    shown and read as whole numbers (Polars and pandas' own nullable whole numbers, Int64, keep them so)."""
    import numpy as np

    kind = getattr(native_column, "dtype", None)
    if kind is None or getattr(kind, "kind", None) != "f":
        return False
    values = native_column.to_numpy(dtype=float, na_value=np.nan) if hasattr(native_column, "to_numpy") else None
    if values is None or not len(values):
        return False
    empty = np.isnan(values)
    if not empty.any() or empty.all():
        return False
    filled = values[~empty]
    return bool(np.isfinite(filled).all() and (np.abs(filled) < WHOLE_LIMIT).all()
                and (filled == np.round(filled)).all())


def _whole_shown(shown, whole_from=None):
    """A pandas table to show, with its whole-number columns that have empty cells shown as whole numbers, and -0.0
    shown as 0.0.
    whole_from= is the whole table the rows come from (a few rows may have no empty cell).

    Their empty cells are shown as NaN, as in every other number column (pandas Int64 would show <NA>, so one table
    would show empty cells two ways); a column of pandas' own Float64 keeps the <NA> pandas shows for it."""
    minus_zero = [name for name in shown.columns if _has_minus_zero(shown[name])]
    if minus_zero:  # -0.0 is 0: shown as 0.000000, not -0.000000; the table itself keeps it
        shown = shown.copy()
        for name in minus_zero:
            shown[name] = shown[name] + 0.0
    if whole_from is not None and whole_from.implementation.is_pandas():
        native = whole_from.to_native()
        names = [name for name in shown.columns if name in native.columns and whole_with_gaps(native[name])]
    else:
        names = [name for name in shown.columns if whole_with_gaps(shown[name])]
    if not names:
        return shown
    import pandas as pd

    shown = shown.copy()
    for name in names:  # pd.isna: an empty cell of pandas' own Float64 is pd.NA, which cannot be compared
        shown[name] = _as_they_are([value if pd.isna(value) else int(value) for value in shown[name].tolist()],
                                   shown.index)
    return shown


def _has_minus_zero(native_column) -> bool:
    """A pandas column of decimals with a -0.0 in it, such as cosine_of_degrees(90) (SciPy cosdg)."""
    import numpy as np

    if getattr(getattr(native_column, "dtype", None), "kind", None) != "f":
        return False
    values = native_column.to_numpy(dtype=float, na_value=np.nan)
    return bool(((values == 0) & np.signbit(values)).any())


def whole_numbers_shown(shown, columns):
    """A pandas table to show, with these columns of rounded decimals written as whole numbers: 429, not 429.0. Empty
    and endless cells stay as they are, and so does a column with a number too big for a decimal to hold every digit
    (1e+300)."""
    import numpy as np
    import pandas as pd

    shown = shown.copy()
    for name in columns:
        values = shown[name].tolist()
        finite = [not pd.isna(value) and bool(np.isfinite(value)) for value in values]
        if all(abs(value) < WHOLE_LIMIT for value, is_finite in zip(values, finite) if is_finite):
            shown[name] = _as_they_are([int(value) if is_finite else value for value, is_finite in zip(values, finite)],
                                       shown.index)
    return shown


def _as_they_are(values, index):
    """A pandas column of plain Python values as they are (dtype object), for showing only."""
    import pandas as pd

    return pd.Series(values, index=index, dtype=object)


def numbered(part, first: int = 0, whole_from=None):
    """Rows of a table ready to show, numbered with their positions from 0, as in Python and pandas (display only).

    part is a narwhals frame of rows taken from a table; first is the position (from 0) of its
    first row in the whole table, so the last 3 rows of a 54-row table are shown as 51, 52, 53,
    the positions get_row() and keep_rows_by_position() take.
    The stored table is never changed: pandas tables keep the index 0, 1, 2 ... (as_pandas() gives
    it, as pandas users expect), and Polars tables, which have no row labels, are shown
    through pandas with the same numbers.
    """
    import pandas as pd

    native = part.to_native()
    if type(native).__module__.split(".")[0] == "pandas":
        shown = native.copy(deep=False)
    else:
        shown = part.to_pandas()
    shown.index = pd.RangeIndex(first, first + len(shown))
    return _whole_shown(shown, whole_from)


def numbered_at(part, positions, whole_from=None):
    """Rows of a table ready to show, each numbered with its own position (from 0) in the whole table."""
    import pandas as pd

    shown = numbered(part, whole_from=whole_from)
    shown.index = pd.Index([int(p) for p in positions])
    return shown


def _show_whole(native):
    """Show a table without hiding any rows or columns behind "..."."""
    import pandas as pd

    with pd.option_context("display.max_rows", None, "display.max_columns", None, "display.width", None):
        show(native)


def _how_many_rows(word: str, rows) -> int:
    """rows= of show_first_rows / show_last_rows: a whole number of rows, 0 or more (5 or 5.0, never 2.7 or an
    endless number)."""
    import numbers

    whole = isinstance(rows, numbers.Integral) or (isinstance(rows, numbers.Real) and math.isfinite(rows)
                                                  and float(rows).is_integer())
    if isinstance(rows, bool) or not whole or rows < 0:
        raise SimplydataError(f"{word}() takes how many rows to show, a whole number such as 5 (you gave {rows!r}).\n"
                              f"For example:  table.{word}(5)")
    return int(rows)


def _slice_text(key: slice) -> str:
    return f"{'' if key.start is None else key.start}:{'' if key.stop is None else key.stop}"


LOOP_NOTE_ROWS = 100_000  # a loop over a bigger table gets a note once: words on whole columns are faster
def _unpacking(frame) -> bool:
    """True when the code running in frame is unpacking a value (a, b = table)."""
    import dis

    code = frame.f_code.co_code
    return 0 <= frame.f_lasti < len(code) and dis.opname[code[frame.f_lasti]] in ("UNPACK_SEQUENCE", "UNPACK_EX")


class BaseTable:
    """A table. Make one with sdata.table(...)."""

    _is_simplydata_table = True
    _same_object_kind = "table"  # the note when a changed table is stored under a second name (_same_object_note)

    # Old names (they stopped working in version 0.3.0 and stop with the new name): old -> new.
    _OLD_WORDS = {
        "done": ("as_pandas", "_done"),  # done() gave back Polars for Polars tables, so it still does
        # renamed 2026-11-15 (fit_straight_line, compare_to_random_order) and 2026-11-16 (talking rewrite)
        # NumPy + SciPy phase, batch 1 (decision 7, approved by Manish 2026-11-25): a verb, as find_value_at
        "values_at": "find_values_at",
        "show_first": "show_first_rows", "show_last": "show_last_rows", "count_empty": "count_empty_cells_in",
        "remove_empty_rows": "remove_rows_with_empty_cells_in", "fill_empty": "fill_empty_cells_in",
        "fit_straight_line": "fit_line", "compare_to_random_order": "check_random_order",
        "column_names": "get_column_names", "column": "get_column", "row": "get_row", "cell_at": "get_cell_at",
        "keep_rows": "keep_rows_where", "remove_rows": "remove_rows_where",
        "count_empty_cells": "count_empty_cells_in",
        "remove_rows_with_empty_cells": "remove_rows_with_empty_cells_in",
        "fill_empty_cells": "fill_empty_cells_in", "remove_extra_spaces": "remove_extra_spaces_in",
        "replace_values": "replace_values_in", "add_date_part_column": "add_column_with_part_of_date",
        "add_text_part_column": "add_column_with_part_of_text", "replace_text": "replace_text_in",
        "average_of": "find_average_of", "median_of": "find_median_of", "total_of": "find_total_of",
        "smallest_of": "find_smallest_of", "biggest_of": "find_biggest_of",
        "standard_deviation_of": "find_standard_deviation_of", "summary_of": "find_summary_of",
        "percent_of": "find_percent_of_rows_where", "count_different_values": "count_different_values_in",
        "percentile_of": "find_percentile_of", "most_common_of": "find_most_common_of",
        "correlation_between": "find_correlation_between", "interval_of": "find_interval_of",
        "chart": "start_chart", "compare_averages": "compare_averages_of",
        "compare_each_pair": "compare_each_pair_of", "compare_before_after": "compare_before_and_after",
        "compare_counts": "compare_counts_of", "compare_spreads": "compare_spreads_of",
        "compare_shapes": "compare_shapes_of",
        # reflex names #16 (Manish 2026-12-02): check_if_ words answer True or False; the runs test gives a table
        "check_if_random_order": "check_random_order",
        # reflex names #20 (Manish 2026-12-02): the noun words start with find_, as their siblings
        "rate_of": "find_rate_of", "agreement_between": "find_agreement_between",
        "limits_of_agreement": "find_limits_of_agreement", "reliability_of": "find_reliability_of",
        "compare_matched": "compare_matched_columns", "model_averages_of": "find_model_averages_of",
        "check_model": "check_model_of", "show_rows_that_pull": "show_rows_that_pull_model",
        "principal_components_of": "find_principal_components_of",
        "distances_between_rows": "find_distances_between_rows", "compare_profiles": "compare_profiles_of",
        "survival_over_time": "find_survival_over_time", "spectrum_of": "find_spectrum_of",
        "check_steady": "check_steady_over_time", "autocorrelation_of": "find_autocorrelation_of",
        "trend_of": "find_trend_of", "compare_forecasts": "compare_forecasts_for",
        "find_change_points": "find_change_points_in", "find_peaks": "find_each_peak_that",
        "find_dips": "find_each_dip_that", "map_of": "make_map_of", "fit_distribution": "fit_distribution_to",
        "compare_distributions": "compare_distributions_for", "make_numbers": "turn_into_numbers",
        "make_text": "turn_into_text", "make_dates": "turn_into_dates", "make_lowercase": "turn_into_lowercase",
        "make_uppercase": "turn_into_uppercase", "round_to": "round_numbers_in", "steps": "show_steps",
        # 2026-11-23 (Manish: "spread and gather would be nice")
        "turn_rows_into_columns": "spread_into_columns", "turn_columns_into_rows": "gather_into_rows",
    }

    def __init__(self, data=None, sheet=None, fast: bool = False, _frame=None, _reading=None):
        if _frame is None:
            native = load_native(data, sheet=sheet, fast=fast, options=_reading)
            if native is data and type(native).__module__.split(".")[0] == "pandas":
                _stop_at_repeated_names(native)
            if fast and type(native).__module__.split(".")[0] == "pandas":
                import polars as pl

                try:
                    native = _to_polars(native)
                except (OverflowError, ValueError, TypeError) as problem:  # pyarrow's words for a whole number int64
                    # cannot hold, or for a column of more than one kind
                    mixed = mixed_columns(native)
                    if mixed:
                        raise SimplydataError(f"{mixed_words(mixed[0])} Do that without fast=True; then "
                                              "sdata.table(table, fast=True) makes a fast table of it.") from None
                    if not isinstance(problem, (OverflowError, ValueError)):
                        raise
                    from ..numbers._base import stop_if_too_big

                    for name in native.columns:
                        stop_if_too_big(name, native[name], "Make the table without fast=True first (then "
                                                            "sdata.table(table, fast=True) makes a fast one of it). ")
                    raise
            if native is data:  # the user's own pandas or Polars table: later changes to it must not reach this one
                native = _independent_native(native)
            # simplydata tables keep no row index (G12, approved): a pandas index is dropped here, not kept as a
            # column, as after every step (_change), so every word works on the rows in the order they stand
            # (pandas df.reset_index(drop=True); the user's own table keeps its index)
            twice = _names_given_twice(native)
            if twice:
                raise SimplydataError(f'The table has more than one column called "{twice[0]}", so simplydata cannot '
                                      "tell them apart. Give each column a name of its own first (pandas: "
                                      "df.columns = [...]).")
            _frame = nw.maybe_reset_index(nw.from_native(native, eager_only=True))
        object.__setattr__(self, "_frame", _frame)
        object.__setattr__(self, "_original", _frame)
        object.__setattr__(self, "_history", [])  # list of (what was done, table before)

    # ------------------------------------------------------------------ helpers for words
    @property
    def _columns(self) -> list[str]:
        return list(self._frame.columns)

    def _need_columns(self, *names):
        """Friendly error at once if a column does not exist."""
        for name in names:
            if name not in self._frame.columns:
                raise column_error(name, self._frame.columns)

    @staticmethod
    def _check_choice(step: str, option: str, value, choices):
        if value not in choices:
            raise choice_error(step, option, value, list(choices))

    def _change(self, what: str, frame):
        """Replace the table with a changed one and remember the old one for undo().

        pandas tables are numbered again 0, 1, 2 ... after every step, so a filtered table
        never shows gaps such as 0, 3, 5. (Polars tables have no row numbers.) A new table is
        numbered so as it is made (__init__ drops the pandas index the user gave), and undo()
        gives back a table that was numbered the same way.
        """
        frame = nw.maybe_reset_index(frame)
        self._history.append(_Step((what, self._frame), line_run(self)["number"]))
        if len(self._history) > HISTORY_LIMIT:
            self._history.pop(0)
            object.__setattr__(self, "_steps_forgotten", True)
        object.__setattr__(self, "_frame", frame)
        # where your code was, so that an error later in the same statement can say the table was changed
        object.__setattr__(self, "_changed_at", (where_your_code_is(), self._history[-1]))
        return self

    def _crash_stop(self, word: str, error) -> str | None:
        """The friendly stop for a word that broke with a Python error on a table with no rows (left empty by an
        earlier step, such as show_rows_with_outliers that found none), or None (_errors.friendly)."""
        frame = self.__dict__.get("_frame")
        if frame is None or len(frame):
            return None
        history = self.__dict__.get("_history") or []
        after = f': the table is empty after the step "{history[-1][0]}"' if history else ""
        return f"The table has no rows{after}, so .{word}() has nothing to work on."

    def _undo_reminder(self) -> str:
        """A line for an error: an earlier step of the same statement changed the table (table/_same_line.py)."""
        try:
            return reminder(self)
        except Exception:  # noqa: BLE001 - a reminder never hides the error itself
            return ""

    def _new_table(self, frame):
        """A new table (for summaries), using the same engine. It remembers the names of the columns it came from, so
        that a later word asking for one of them can say where it is (_errors._in_the_table_before)."""
        new = type(self)(_frame=frame)
        object.__setattr__(new, "_columns_before", (*self._columns, *self.__dict__.get("_columns_before", ())))
        return new

    @property
    def _engine(self) -> str:
        return "Polars" if self._frame.implementation.is_polars() else "pandas"

    # ------------------------------------------------------------------ history words
    @friendly
    def undo(self: _Same) -> _Same:
        """Take the last step back; redo() puts it back again. table.undo()

        Undo takes back what the last line of code changed (see show_steps()); redo() is its opposite, as in
        every editor: table.redo(). A new step after undo() starts afresh, so then there is nothing to redo.
        """
        from .._redo import undo_with_redo

        return undo_with_redo(self, ('_frame', '_line_run'), lambda: BaseTable._undo_now(self))

    @friendly
    def redo(self: _Same) -> _Same:
        """Put back the step the last undo() took back. table.redo()

        As in every editor: table.undo() then table.redo() gives the state before undo() again. After
        undo() a new step starts afresh: then redo() says there is nothing to redo.
        """
        from .._redo import redo

        return redo(self, ('_frame', '_line_run'), "table")

    def _undo_now(self):  # the undo itself; undo() above remembers what redo() needs
        """Take back the last line of your code: every step it made on the table. table.undo()

        A chain such as table.keep_rows_where(...).sort_by(...) is one line, so one undo() takes back both steps
        (owner's refinement of D3, 2026-11-30); steps on separate lines are taken back one line at a time.
        table.show_steps() lists the steps, and table.start_again() goes back to the table as it was at the start."""
        if not self._history:
            if self.__dict__.get("_steps_forgotten"):
                print(f"Nothing more to undo: undo() remembers the last {HISTORY_LIMIT} steps, and the steps before "
                      "them stay. table.start_again() gives the table as it was at the start.")
            else:
                print("Nothing to undo: this table has no steps yet.")
            return self
        run = getattr(self._history[-1], "run", None)
        taken = [self._history.pop()]
        while run is not None and self._history and getattr(self._history[-1], "run", None) == run:
            taken.append(self._history.pop())
        object.__setattr__(self, "_frame", taken[-1][1])
        object.__setattr__(self, "_line_run", None)
        if len(taken) == 1:
            print(f"Undone: {taken[0][0]}")
        else:
            print(f"Undone, the {len(taken)} steps of the last line: " + "; ".join(w for w, _ in reversed(taken)))
        return self

    @friendly
    def show_steps(self: _Same) -> _Same:
        """List every step you did to this table, in order. table.show_steps()"""
        if not self._history:
            print("No steps yet.")
        else:
            for i, (what, _) in enumerate(self._history, 1):
                print(f"{i}. {what}")
        return self

    @friendly
    def start_again(self: _Same) -> _Same:
        """Go back to the table as it was at the start. table.start_again()"""
        return self._change("start again", self._original)

    @friendly
    def make_copy(self: _Same) -> _Same:
        """Give back an independent copy of the table. backup = table.make_copy()

        Steps on one table never change the other: after backup = table.make_copy(), table.keep_rows_where(...)
        leaves backup as it was. The copy keeps the steps so far (backup.show_steps(), backup.undo()).
        A plain backup = table gives the same table a second name, not a copy (pandas df.copy(), Polars
        df.clone(), R copies on change).
        """
        from ._same_line import line_run

        copied = self.__copy__()
        line_run(copied)["said"] = True  # the steps of this line change the copy only: no reminder how to keep the
        return copied  # original (_row_sentences.changed_hint); a later line on the copy gets it again

    def __copy__(self):
        """copy.copy(table) and copy.deepcopy(table) give the same independent copy as table.make_copy()."""
        copied = type(self)(_frame=_independent(self._frame))
        object.__setattr__(copied, "_original", self._original)
        object.__setattr__(copied, "_history", list(self._history))
        return copied

    def __deepcopy__(self, memo):
        return self.__copy__()

    # ------------------------------------------------------------------ finishing words
    @friendly
    def as_pandas(self):
        """Give back the table as a plain pandas table, for other Python tools. df = table.as_pandas()

        Only needed when another library wants pandas: simplydata words never need it. It is a copy: changing df
        does not change the table, and later steps on the table do not change df (as as_polars() and
        numbers.as_numpy()).
        """
        return _independent_native(self._frame.to_pandas())

    @friendly
    def as_polars(self):
        """Give back the table as a plain Polars table, for other Python tools. df = table.as_polars()

        It is a copy, as as_pandas().
        """
        return _independent_native(self._frame.to_polars())

    def _done(self):
        """The old done(): the table as it is stored (pandas, or Polars for Polars tables)."""
        return self._frame.to_native()

    @friendly(pointers={"interactive": 'chart.show_in_web_page(), or chart.save("marks.html") for a web page '
                                       "file: a chart becomes a web page where it goes"})
    def start_chart(self) -> Chart:
        """Start a chart from this table. chart = table.start_chart()"""
        from ..chart import chart

        return chart(self)

    @friendly(others={"sheet_name": "in_sheet", "sheetName": "in_sheet", "name": "in_table",
                      "partition_by": "one_file_for_each"},
              pointers={"if_exists": 'in_table="river", which replaces that table and keeps the others',
                        "background_gradient": 'colour_scale_on=["marks"] with a .html file'})
    def save(self: _Same, file_name, in_sheet=None, in_table=None, colour_scale_on=None,
             one_file_for_each=None) -> _Same:
        """Save the table; the end of the file name decides the type. table.save("clean.xlsx")

        File types: .xlsx (Excel), .csv, .tsv, .parquet and .json. Without in_sheet=, saving to an
        Excel file that already exists replaces the whole file, every sheet in it.

        in_sheet="2026" saves the table as one sheet of an Excel file and keeps the sheets already
        in it, so several tables go into one workbook:
            marks_2025.save("results.xlsx", in_sheet="2025")
            marks_2026.save("results.xlsx", in_sheet="2026")
        If the file does not exist yet, it is made with that sheet. If it already has a sheet of that
        name, that sheet is replaced (simplydata says so) and the other sheets are kept. Only .xlsx
        files have sheets. Sheet names follow Excel's rules: at most 31 characters, none of
        : \\ / ? * [ ], no apostrophe at the start or end, not "History" (Excel keeps it), and Excel
        counts "Cleaned" and "cleaned" as the same name.

        Mind the two names: sheet= reads a sheet, in_sheet= saves one. To read the workbook back:
            sdata.table("results.xlsx", sheet="2026")               one sheet
            everything = sdata.table("results.xlsx", sheet="all")   every sheet, stacked
        sheet="all" makes one table with a "sheet" column naming the sheet each row came from, so
        simplydata words work sheet by sheet:
            everything.count_rows(for_each_group_in="sheet")                how many rows came from each sheet
            everything.find_average_of("marks", for_each_group_in="sheet")  a summary per sheet
            everything.keep_rows_where("sheet", is_equal_to="2026")         just one sheet's rows
        (keep_rows_where changes everything; everything.undo() brings the other sheets back.)
        sheet="all" stacks the sheets only when they have the same columns. Sheets that hold different
        data are read by name, each on its own: simplydata says which columns differ and prints a line
        to copy for each sheet, such as  patients = sdata.table("study.xlsx", sheet="patients").

        A .csv file is written the way pandas writes it, on both engines: times without a time zone
        as 2024-07-01 23:45:00 (with decimals of a second only when the times have them, or just
        2024-07-01 when every time is at midnight), times of day as 01:02:03, durations as
        0 days 01:00:00, True and False with capitals, and an empty cell of a one-column table as ""
        (an empty line would be skipped when the file is read). One difference is left: an empty
        text ("") is "" on Polars and nothing on pandas. Text files (.csv, .tsv) end each line the
        same way on every computer (a line feed, as on Linux and macOS).

        Times with a time zone: .parquet and .feather keep the zone. A .csv or .tsv file has no place
        for it, so the times are written with their UTC offset (2024-07-01 23:45:00-04:00, on both
        engines) and sdata.table() reads them back as the same moments on the UTC clock; a note
        names the zone, to put back with table.change_time_zone_in("t", to="America/New_York").
        Excel and Stata have no time zones, so the clock times of the zone are saved (Polars
        dt.replace_time_zone(None), on both engines), with a note naming the zone. Polars reads the
        clock of a time zone for every date word, on both engines: local clock times before 1970 follow
        the main world time-zone data (IANA), the same on every computer.

        More file types: .csv.gz and .tsv.gz (compressed), .feather (Arrow), .jsonl
        (one JSON row per line), .dta (Stata) and .html (a web page table), each written by pandas.
        A database file (.sqlite, .db, .duckdb) holds tables by name, so it needs in_table=, the
        mirror of in_sheet=: table.save("results.sqlite", in_table="river") replaces that table
        and keeps the others (pandas to_sql(if_exists="replace"); DuckDB CREATE OR REPLACE TABLE).
        Read it back with sdata.table("results.sqlite", table_name="river").

        A finished table for a paper: .md (a Markdown table, as Polars writes one), .tex (a LaTeX
        tabular, pandas to_latex) and .docx (a Word table, python-docx: pip install "simplydata[files]").
        Each writes every row and column as it is; round the numbers first with round_numbers_in.
        table.save("clipboard") copies the table, to paste into Excel or a document (pandas
        to_clipboard; nothing leaves this computer).

        Three more file types: .avro (Polars write_avro), .orc (pandas to_orc, with pyarrow) and .xml (pandas
        to_xml, one element for each row). An HDF5 file (.h5, .hdf5) holds tables by name: in_table="samples"
        saves one and keeps the others (pandas to_hdf, PyTables; pip install "simplydata[files]").
        colour_scale_on=["marks", "hours"] with a .html file colours each cell of those number columns by its
        value, light for small and dark for big, each column on its own scale
        (pandas Styler.background_gradient; pip install "simplydata[files]" for jinja2):
            table.save("report.html", colour_scale_on=["marks", "hours"])
        one_file_for_each="class" writes one file for each group, each in a folder named after its group
        (by_class/class=A/...), as Polars and Hive lay them out: Parquet files for a folder name (Polars
        write_parquet(partition_by=)), or CSV or Parquet files under a file name such as "by_class/marks.csv":
            table.save("by_class/", one_file_for_each="class")
        Nothing is written outside that folder.
        """
        from .._data import CLIPBOARD, _file_suffix

        if isinstance(file_name, str) and file_name.strip().lower() == CLIPBOARD:
            if colour_scale_on is not None or one_file_for_each is not None:
                raise SimplydataError("colour_scale_on= and one_file_for_each= are for files, not the clipboard.")
            return self._save_to_clipboard()
        if one_file_for_each is not None:  # families for 100 %, batch 31 (T14)
            if in_sheet is not None or in_table is not None or colour_scale_on is not None:
                raise SimplydataError("one_file_for_each= writes a folder of files: leave out in_sheet=, in_table= and "
                                      "colour_scale_on=.")
            from .text_date_words import save_one_file_for_each

            save_one_file_for_each(self, file_name, one_file_for_each)
            return self
        if not isinstance(file_name, (str, Path)):
            raise SimplydataError(f'.save() needs the file name in quotes, with its type at the end (you gave '
                                  f'{file_name!r}).\nFor example:  table.save("clean.xlsx")')
        path = Path(file_name)
        kind = _file_suffix(path.name).lstrip(".")
        if not kind:
            raise SimplydataError(
                f'Add a file type to the name, for example "{path.name}.xlsx" or "{path.name}.csv".'
            )
        if kind not in SAVE_TYPES:
            raise choice_error("save", "file type", kind, SAVE_TYPES)
        if colour_scale_on is not None and kind != "html":  # families for 100 %, batch 31 (T11)
            raise SimplydataError(f'colour_scale_on= colours the cells of a web-page table: save it as .html, such as '
                                  f'table.save("{path.stem}.html", colour_scale_on={colour_scale_on!r}).')
        if kind in ("h5", "hdf5"):  # owner's decision D3
            if in_sheet is not None:
                raise SimplydataError("in_sheet= is for Excel files; an HDF5 file holds tables by name: in_table=.")
            from .text_date_words import save_hdf5

            save_hdf5(self._frame, path, in_table)
            return self
        if in_table is not None or kind in DATABASE_TYPES:  # tables phase, batch 3 (P38)
            if in_sheet is not None:
                raise SimplydataError("in_sheet= is for Excel files and in_table= for databases; give one of them.")
            self._save_in_table(path, kind, in_table)
            return self
        if in_sheet is not None and kind != "xlsx":
            raise SimplydataError(
                f"in_sheet= saves the table as one sheet of an Excel file. Only .xlsx files have sheets; "
                f"a .{kind} file holds one table.\n"
                f'For example:  table.save("{path.stem}.xlsx", in_sheet={in_sheet!r}), '
                f'or table.save("{path.name}") without in_sheet=.'
            )
        if path.parent and not path.parent.exists():
            raise SimplydataFileNotFoundError(f'The folder "{path.parent}" does not exist. Create it first.')
        frame = self._file_frame(kind, path.name)
        if in_sheet is not None:
            self._save_in_sheet(path, in_sheet, frame)
            return self
        try:
            with finished_file(path) as new:  # a save that fails leaves the file that was there as it was
                self._write_file(new, kind, frame, colour_scale_on)
        except (SimplydataError, OSError, ImportError, MemoryError):
            raise
        except Exception as problem:  # noqa: BLE001 - the parent's refusal, said in words
            raise could_not_save(path.name, problem, self) from None
        if kind == "xlsx":
            note_formulas(self._frame)
        if kind in NO_ZONE_TYPES:
            note_long_numbers(self._frame, "an Excel file" if kind == "xlsx" else "a Stata file")
            note_short_seconds(self._frame, NO_ZONE_TYPES[kind])
        if kind in ("xml", "html"):
            note_dates_as_text(self._frame, "an XML file" if kind == "xml" else "a web page")
        if kind in ("json", "jsonl"):
            note_infinite_numbers(self._frame)
        if kind == "html":
            note_shortened_numbers(self._frame, coloured=colour_scale_on is not None)
        if kind in PAPER_TYPES:
            print(f"Saved the table as {path.name}: {len(frame)} rows and {len(frame.columns)} columns (empty cells "
                  "left blank).")
        return self

    def _write_file(self, path, kind, frame, colour_scale_on):
        """The whole table written to a new file by the parent package of its kind (save() puts it in its place)."""
        if kind == "csv" and frame.implementation.is_polars():
            native = frame.to_native()
            if native.width == 1 and native.null_count().item():
                # one column: an empty cell would be an empty line, which a reader skips; pandas writes "" there
                native.write_csv(str(path), null_value='""')
            else:
                frame.write_csv(str(path))  # Polars write_csv (lines end in \n on every computer)
        elif kind == "csv":
            frame.to_native().to_csv(path, index=False, lineterminator=LINE_END)  # pandas to_csv
        elif kind == "parquet":
            frame.write_parquet(str(path))
        elif kind == "html" and colour_scale_on is not None:  # families for 100 %, batch 31 (T11)
            from .text_date_words import colour_scale_html

            colour_scale_html(self, path, colour_scale_on)
        elif kind in ("avro", "orc", "xml"):  # families for 100 %, batch 31 (T8)
            from . import text_date_words

            {"avro": text_date_words.save_avro, "orc": text_date_words.save_orc,
             "xml": text_date_words.save_xml}[kind](frame, path)
        elif kind in ("csv.gz", "tsv.gz", "feather", "jsonl", "dta", "html"):  # tables phase, batch 3 (P38)
            self._save_more(path, kind, frame)
        elif kind in PAPER_TYPES:  # families for 100 %, batches 1-2
            self._save_for_paper(path, kind, frame)
        else:
            pandas_table = frame.to_pandas()
            if kind == "tsv":
                pandas_table.to_csv(path, sep="\t", index=False, lineterminator=LINE_END)
            elif kind == "xlsx":
                pandas_table.to_excel(path, index=False)
            else:
                import warnings

                with warnings.catch_warnings():  # pandas' future-change warning, said in words below
                    warnings.simplefilter("ignore")
                    write_json(pandas_table, path)
                _json_dates_note(pandas_table)

    def _file_frame(self, kind, file_name):
        """The table as it goes into a file of this kind: columns with a time zone made to fit the file.

        A CSV or TSV file has no place for a zone name, so each such column is written as text with its UTC offset,
        in one layout on both engines (Polars dt.to_string("%Y-%m-%d %H:%M:%S%.f%:z"), the text pandas to_csv
        writes: 2024-07-01 23:45:00-04:00), and sdata.table() reads it back as the same moments on the UTC clock.
        Excel and Stata have no time zones at all (pandas refuses them), so the clock times of the zone are saved
        (pandas dt.tz_localize(None), Polars dt.replace_time_zone(None)). Either way a note names the zone.
        Times without a zone, times of day, durations and True/False go into a .csv file as the text pandas writes,
        on both engines (_plain_time_text, _clock_text, _duration_text, _true_false_text).
        """
        frame = self._frame
        if kind == "csv" and frame.implementation.is_polars():  # pandas' text on both engines
            texts = {nw.Time: _clock_text, nw.Duration: _duration_text, nw.Boolean: _true_false_text}
            changed = []
            for name, kind_ in frame.schema.items():
                if kind_ == nw.Datetime and not kind_.time_zone:
                    changed.append(_plain_time_text(frame[name].to_native()))
                elif any(kind_ == dtype for dtype in texts):
                    make = next(make for dtype, make in texts.items() if kind_ == dtype)
                    changed.append(make(frame[name].to_native()))
            if changed:
                frame = frame.with_columns(*(nw.from_native(text, series_only=True) for text in changed))
        zoned = {name: kind_.time_zone for name, kind_ in self._frame.schema.items()
                 if kind_ == nw.Datetime and kind_.time_zone}
        if not zoned or (kind not in OFFSET_TEXT_TYPES and kind not in NO_ZONE_TYPES):
            return frame
        names = ", ".join(f'"{name}"' for name in zoned)
        verb = "is" if len(zoned) == 1 else "are"
        zones = ", ".join(dict.fromkeys(zoned.values()))
        first, zone = next(iter(zoned.items()))
        if kind in NO_ZONE_TYPES:
            print(f"Note: {NO_ZONE_TYPES[kind]} has no time zones, so {names} {verb} saved in {file_name} as clock "
                  f"times on the {zones} clock, without the zone name. To save UTC times instead, first write "
                  f'table.change_time_zone_in("{first}", to="UTC").')
            # the clock times of the zone, read by Polars on both engines (simplydata._zone_clock)
            return _zone_clock.with_columns(self._frame, [nw.col(name).dt.replace_time_zone(None) for name in zoned],
                                            list(zoned))
        import polars as pl

        polars = frame.implementation.is_polars()
        for name in zoned:
            native = frame[name].to_native()
            text = (native if polars else pl.from_pandas(native)).dt.to_string(TIME_WITH_OFFSET)
            if not polars:
                text = text.to_pandas()
                text.index = native.index
            frame = frame.with_columns(nw.from_native(text, series_only=True).alias(name))
        example = frame.filter(~nw.col(first).is_null())[first]
        shown = f" ({example.item(0)})" if len(example) else ""
        print(f"Note: {names} {verb} saved in {file_name} as times with their UTC offset{shown}; the zone name "
              f"{zones} is not stored in a .{kind} file. sdata.table() reads them back as the same moments on the "
              f'UTC clock; table.change_time_zone_in("{first}", to="{zone}") puts them back on the {zone} clock.')
        return frame

    def _save_more(self, path, kind, frame):
        """The file types of the tables phase (P38), each written by pandas itself."""
        pandas_table = frame.to_pandas()
        try:
            if kind in ("csv.gz", "tsv.gz"):  # pandas to_csv: the .gz ending compresses it (gzip)
                pandas_table.to_csv(path, sep="\t" if kind == "tsv.gz" else ",", index=False, lineterminator=LINE_END)
            elif kind == "feather":
                pandas_table.to_feather(path)  # pandas to_feather
            elif kind == "jsonl":
                write_json(pandas_table, path, lines=True)
                _json_dates_note(pandas_table)
            elif kind == "dta":
                import warnings

                with warnings.catch_warnings(record=True) as said:
                    warnings.simplefilter("always")
                    pandas_table.to_stata(path, write_index=False)  # pandas to_stata
                renamed = [line.strip() for w in said for line in str(w.message).splitlines() if "->" in line]
                if renamed:  # pandas' InvalidColumnName warning, said plainly
                    print("Note: Stata does not allow some of the column names, so pandas changed them in the file: "
                          + "; ".join(" ".join(line.split()) for line in renamed) + ".")
            else:
                # pandas to_html, with its own number form, after a line that says how the page is saved:
                # without it a browser and pandas read_html take Åse for Ã…se
                page = pandas_table.to_html(index=False)
                path.write_text(f'<meta charset="utf-8">\n{page}\n', encoding="utf-8", newline="\n")
        except SimplydataError:
            raise
        except (ValueError, TypeError) as problem:  # Stata's rules on names and kinds, said plainly
            raise could_not_save(path.name, problem, self) from None

    def _save_for_paper(self, path, kind, frame):
        """.md (Polars' Markdown table), .tex (pandas to_latex) and .docx (python-docx): a finished table. Every cell
        is written as Polars writes it as text (30.5, 2026-03-01), and an empty cell is left blank."""
        import polars as pl

        native = frame.to_polars()
        numbers = [name for name, kind_ in native.schema.items() if kind_.is_numeric()]
        text = native.with_columns(polars_text(native[name]).fill_null("").alias(name) for name in native.columns)
        if kind in ("md", "tex"):  # a line break inside a cell would end the row: a space instead
            text = text.with_columns(pl.all().str.replace_all(r"\r\n|\n|\r", " "))
        if kind == "md":  # a bar would start a new cell: Markdown writes it \|
            text = text.with_columns(pl.all().str.replace_all("|", "\\|", literal=True))
            with pl.Config(tbl_formatting="MARKDOWN", tbl_hide_column_data_types=True, tbl_hide_dataframe_shape=True,
                           tbl_rows=-1, tbl_cols=-1, fmt_str_lengths=10_000, tbl_width_chars=-1):
                written = str(text)  # Polars writes the table in Markdown
            path.write_text(written + "\n", encoding="utf-8", newline="\n")
        elif kind == "tex":
            try:
                import jinja2  # noqa: F401 - pandas to_latex needs it
            except ImportError:
                raise SimplydataError('Saving a LaTeX table needs jinja2. Install it with:  pip install '
                                      '"simplydata[files]"') from None
            places = "".join("r" if name in numbers else "l" for name in native.columns)
            # pandas to_latex: a LaTeX tabular, numbers on the right, LaTeX's special signs escaped
            text.to_pandas().to_latex(path, index=False, column_format=places, escape=True)
        else:
            try:
                import docx
            except ImportError:
                raise SimplydataError('Saving a Word table needs python-docx. Install it with:  pip install '
                                      '"simplydata[files]"') from None
            document = docx.Document()
            table = document.add_table(rows=len(text) + 1, cols=len(text.columns))
            table.style = "Table Grid"
            for j, name in enumerate(text.columns):
                table.cell(0, j).text = str(name)
            for i, row in enumerate(text.iter_rows(), 1):
                for j, value in enumerate(row):
                    table.cell(i, j).text = value
            document.save(str(path))  # python-docx: one Word table, the column names in the first row

    def _save_to_clipboard(self):
        """table.save("clipboard"): pandas to_clipboard(excel=True), tabs between the values, to paste into Excel."""
        native = self._frame.to_pandas()
        broken = [str(c) for c in native.columns if native[c].dtype == object or str(native[c].dtype) == "str"
                  if native[c].astype("string").str.contains(r"[\r\n]", regex=True).fillna(False).any()]
        try:
            native.to_clipboard(index=False, excel=True)  # pandas to_clipboard (a cell with a line break is quoted)
        except Exception as problem:  # noqa: BLE001 - no clipboard program (a server, a Linux without xclip)
            raise SimplydataError("simplydata could not copy to the clipboard on this computer "
                                  f"({type(problem).__name__}). Save the table as a file instead, such as "
                                  'table.save("results.xlsx").') from None
        print(f"Copied the table to the clipboard: {len(self._frame)} rows and {len(self._frame.columns)} columns, "
              "ready to paste into Excel.")
        if broken:
            names = ", ".join(f'"{c}"' for c in broken)
            print(f"Note: some cells of {names} have a line break; they are copied in quotes, which Excel reads as one "
                  "cell, but other programs (and sdata.table(\"clipboard\")) may split them. A file keeps them whole: "
                  'table.save("results.xlsx").')
        return self

    def _save_in_table(self, path, kind, in_table):
        """table.save("x.sqlite", in_table="river"): one table of a database file; the other tables are kept.

        SQLite: Python's sqlite3 and pandas to_sql(if_exists="replace"). DuckDB: CREATE OR REPLACE TABLE from the
        table, in a connection with no extensions and no other files (simplydata._sql)."""
        example = f'table.save("{path.name}", in_table="river")'
        if kind not in DATABASE_TYPES:
            raise SimplydataError(f"in_table= saves the table as one table of a database file (.sqlite, .db or "
                                  f".duckdb); a .{kind} file holds one table.\nFor example:  "
                                  f'table.save("{path.stem}.sqlite", in_table={in_table!r}), or '
                                  f'table.save("{path.name}") without in_table=.')
        if in_table is None:
            raise SimplydataError(f'"{path.name}" is a database, which holds tables by name. Say which with '
                                  f"in_table=.\nFor example:  {example}")
        if not isinstance(in_table, str) or not in_table.strip():
            raise SimplydataError(f"in_table= is the name of a table, in quotes.\nFor example:  {example}")
        if path.parent and not path.parent.exists():
            raise SimplydataFileNotFoundError(f'The folder "{path.parent}" does not exist. Create it first.')
        pandas_table = self._frame.to_pandas()
        new_file = not path.exists()
        try:
            there = self._write_database(path, kind, in_table, pandas_table)
        except BaseException as problem:
            if new_file:  # nothing was there before: no empty database is left behind
                path.unlink(missing_ok=True)
            from pandas.errors import DatabaseError  # an OSError, but about the table

            if not isinstance(problem, DatabaseError) and (not isinstance(problem, Exception) or isinstance(
                    problem, (SimplydataError, OSError, ImportError, MemoryError))):
                raise
            raise could_not_save(path.name, problem, self) from None
        if in_table in there:
            print(f'Replaced the table "{in_table}" in {path.name}; the other tables are kept.')
        zoned = {n: k.time_zone for n, k in self._frame.schema.items() if k == nw.Datetime and k.time_zone}
        if kind != "duckdb":
            note_dates_as_text(self._frame, "an SQLite file")
        elif zoned:
            name, zone = next(iter(zoned.items()))
            print(f"Note: a DuckDB file keeps the moments of {_some(zoned)} but not the name of the time "
                  "zone, so they are read back on this computer's own clock; "
                  f'table.change_time_zone_in("{name}", to="{zone}") puts them back on the {zone} clock.')

    @staticmethod
    def _write_database(path, kind, in_table, pandas_table):
        """One table written into a database file, all of it or nothing; gives the names of the tables before."""
        if kind == "duckdb":
            from .. import _sql

            con = _sql.connect(f'Saving "{path.name}"', database=str(path))
            try:
                there = [row[0] for row in con.execute(
                    "SELECT table_name FROM information_schema.tables WHERE table_schema = 'main'").fetchall()]
                _same_but_capitals(path, in_table, there)
                con.register("_simplydata_table_", pandas_table)
                con.execute(f"CREATE OR REPLACE TABLE {_sql.quoted(in_table)} AS SELECT * FROM _simplydata_table_")
            finally:
                con.close()
        else:
            import sqlite3

            class OneStep(sqlite3.Connection):
                """pandas to_sql commits after each of its parts (old table out, new table in, rows in); here they
                count together, so a failure in one of them takes them all back."""

                def commit(self):
                    pass

            con = sqlite3.connect(path, factory=OneStep)
            try:
                try:
                    there = [row[0] for row in con.execute("SELECT name FROM sqlite_master WHERE type = 'table'")]
                except sqlite3.DatabaseError as problem:
                    raise SimplydataError(f'"{path.name}" exists but is not an SQLite database ({problem}), so '
                                          "simplydata cannot add a table to it. Save to a new file name.") from None
                _same_but_capitals(path, in_table, there)
                con.execute("BEGIN")
                pandas_table.to_sql(in_table, con, if_exists="replace", index=False)  # pandas to_sql
                super(OneStep, con).commit()  # a connection closed before this line goes back to the old table
            finally:
                con.close()
        return there

    def _save_in_sheet(self, path, in_sheet, frame):
        """table.save("x.xlsx", in_sheet=...): pandas ExcelWriter with openpyxl, adding to the file if it exists.

        The sheet name is checked first with Excel's rules as openpyxl states them (its INVALID_TITLE_REGEX, its
        31-character warning, a name of at least one character) and Excel's own two (the reserved name "History" in any
        capitals, no apostrophe at the start or end), so a bad name never leaves a half-written file.
        """
        import pandas as pd
        from openpyxl.workbook.child import INVALID_TITLE_REGEX

        example = f'table.save("{path.name}", in_sheet="cleaned")'
        if not isinstance(in_sheet, str):
            raise SimplydataError(f"in_sheet= is the name of a sheet, in quotes: in_sheet=\"{in_sheet}\", "
                                  f"not {in_sheet!r}.\nFor example:  {example}")
        if not in_sheet.strip():
            raise SimplydataError(f"in_sheet= needs a name with at least one letter or digit.\nFor example:  {example}")
        bad = INVALID_TITLE_REGEX.search(in_sheet)
        if bad:
            raise SimplydataError(f'Excel does not allow "{bad.group(0)}" in a sheet name, and none of : \\ / ? * [ ]. '
                                  f'Try in_sheet="{INVALID_TITLE_REGEX.sub(" ", in_sheet).strip()}".')
        if len(in_sheet) > 31:
            raise SimplydataError(f'Excel allows at most 31 characters in a sheet name; "{in_sheet}" has '
                                  f'{len(in_sheet)}. Try in_sheet="{in_sheet[:31].strip()}".')
        if in_sheet.startswith("'") or in_sheet.endswith("'"):
            raise SimplydataError(f"Excel does not allow an apostrophe (') at the start or the end of a sheet name. "
                                  f"Try in_sheet=\"{in_sheet.strip(chr(39)).strip() or 'cleaned'}\".")
        if in_sheet.lower() == "history":
            raise SimplydataError(f'Excel keeps the sheet name "History" for itself (in any capitals), so '
                                  f'in_sheet="{in_sheet}" cannot be used. Try in_sheet="history of changes".')
        if not path.exists():
            self._write_sheet(path, in_sheet, frame, mode="w")
            return
        try:
            with pd.ExcelFile(path, engine="openpyxl") as book:
                sheets = [str(name) for name in book.sheet_names]
        except Exception:
            raise SimplydataError(f'"{path.name}" exists but simplydata cannot open it as an Excel file, so it cannot '
                                  f"add a sheet to it.\nSave to a new file name, or without in_sheet= to replace "
                                  f'the file:  table.save("{path.name}")') from None
        same_but_case = [name for name in sheets if name.lower() == in_sheet.lower() and name != in_sheet]
        if same_but_case:
            raise SimplydataError(f'"{path.name}" already has a sheet "{same_but_case[0]}", and Excel counts '
                                  f'"{in_sheet}" as the same name.\nTo replace that sheet: '
                                  f'table.save("{path.name}", in_sheet="{same_but_case[0]}"); or choose another name.')
        book = self._write_sheet(path, in_sheet, frame, mode="a", if_sheet_exists="replace")
        if in_sheet in sheets:
            print(f'Replaced the sheet "{in_sheet}" in {path.name}; the other sheets are kept.')
        note_other_formulas(book, in_sheet)

    def _write_sheet(self, path, in_sheet, frame, **how):
        """pandas ExcelWriter on a copy of the workbook, which takes the place of the file when it is finished."""
        import pandas as pd

        try:
            with finished_file(path, start_from_old=True) as new:
                with pd.ExcelWriter(new, engine="openpyxl", **how) as writer:
                    frame.to_pandas().to_excel(writer, sheet_name=in_sheet, index=False)
                    book = writer.book
        except (SimplydataError, OSError, ImportError, MemoryError):
            raise
        except Exception as problem:  # noqa: BLE001 - the parent's refusal, said in words
            raise could_not_save(path.name, problem, self) from None
        note_formulas(self._frame)
        note_long_numbers(self._frame, "an Excel file")
        note_short_seconds(self._frame, "Excel")
        return book

    # ------------------------------------------------------------------ looking words
    @friendly
    def show(self, rows=None):
        """Show the whole table, every row and column. table.show()

        rows=10 shows only the first 10 rows. A table with more than 1000 rows shows its
        first 1000; give rows= to see more. Try it: sdata.table(sdata.get_example("marks")).show()
        """
        total = len(self._frame)
        if rows is not None and (isinstance(rows, bool) or not isinstance(rows, int) or rows < 0):
            raise SimplydataError(
                f"rows= is how many rows to show: a whole number, not {rows!r}.\n"
                'For example:  sdata.table(sdata.get_example("marks")).show(rows=10)'
            )
        if rows is None:
            rows = min(total, SHOW_LIMIT)
            if total > SHOW_LIMIT:
                print(f"This table has {total} rows; showing the first {SHOW_LIMIT}. "
                      f"table.show(rows={total}) shows them all.")
        rows = min(rows, total)
        _show_whole(numbered(self._frame.head(rows), whole_from=self._frame))
        if rows < total:
            print(f"Showing {rows} of {counted(total, 'row')}, {counted(len(self._columns), 'column')}.")
        else:
            print(f"{counted(total, 'row')}, {counted(len(self._columns), 'column')}.")
        return None

    def _show_rows_of_each_group(self, word, rows, for_each_group_in):
        """show_first_rows / show_last_rows(for_each_group_in=) (reflex sweep, 2026-12-02): the rows keep_first_rows
        and keep_last_rows keep in each group (pandas groupby().head() / tail()), each shown with its position in the
        whole table, and given back as a new table; the table itself does not change."""
        from .._shown_once import mark_shown

        n = _how_many_rows(word, rows)
        keep = "keep_first_rows" if word == "show_first_rows" else "keep_last_rows"
        keys = self._for_each(word, for_each_group_in, None, f'table.{word}(2, for_each_group_in="class")')
        place = self._place_in_group(keys, from_end=word == "show_last_rows")
        row = "_simplydata_row_"
        found = (self._frame.with_row_index(row).with_columns(place)
                 .filter(nw.col("_simplydata_place_") < n).drop("_simplydata_place_"))
        positions = found[row].to_list()
        part = found.drop(row)
        show(numbered_at(part, positions, whole_from=self._frame))
        groups = len(self._frame.select(keys).unique())
        print(f"The {'first' if keep == 'keep_first_rows' else 'last'} {counted(n, 'row')} of each of the "
              f"{counted(groups, 'group')} of {', '.join(keys)}: {counted(len(part), 'row')}, as table.{keep}() keeps "
              "them.")
        return mark_shown(self._new_table(nw.maybe_reset_index(_independent(part))))

    @friendly(renamed={"rows": "how_many", "n": "how_many"})  # reflex names #5 (Manish 2026-12-02): how_many= for every "how many"
    def show_first_rows(self, how_many=5, for_each_group_in=None):
        """Show the first rows, numbered from 0 as in Python, and give them back as a new table. table.show_first_rows(5)

        As pandas head(): table.show_first_rows(5).sort_by("marks") goes on with those rows. The table itself does
        not change, and in a notebook the rows are not shown a second time.
        for_each_group_in= shows the first rows of each group, the rows keep_first_rows(2, for_each_group_in="class")
        keeps (pandas groupby().head()): table.show_first_rows(2, for_each_group_in="class")
        """
        if for_each_group_in is not None:
            return self._show_rows_of_each_group("show_first_rows", how_many, for_each_group_in)
        part = self._frame.head(_how_many_rows("show_first_rows", how_many))
        from .._shown_once import SHOWN_ABOVE, mark_shown, repeat_of_shown

        if repeat_of_shown(self, len(part) == len(self._frame)):  # the same rows, shown earlier on this line
            print(SHOWN_ABOVE)
        else:
            show(numbered(part, whole_from=self._frame))
        return mark_shown(self._new_table(nw.maybe_reset_index(_independent(part))))

    @friendly(renamed={"rows": "how_many", "n": "how_many"})  # reflex names #5 (Manish 2026-12-02): how_many= for every "how many"
    def show_last_rows(self, how_many=5, for_each_group_in=None):
        """Show the last rows, with their row numbers in the whole table. table.show_last_rows(5)

        The last 3 rows of a table of 54 rows are numbered 51, 52 and 53 (counting from 0, as in Python), the
        positions that table.keep_rows_by_position(51, to=53) takes.
        for_each_group_in= shows the last rows of each group, the rows keep_last_rows(1, for_each_group_in="class")
        keeps (pandas groupby().tail()): table.show_last_rows(1, for_each_group_in="class")
        """
        if for_each_group_in is not None:
            return self._show_rows_of_each_group("show_last_rows", how_many, for_each_group_in)
        part = self._frame.tail(_how_many_rows("show_last_rows", how_many))
        from .._shown_once import SHOWN_ABOVE, mark_shown, repeat_of_shown  # as pandas tail(): a new table (D8)

        if repeat_of_shown(self, len(part) == len(self._frame)):  # the same rows, shown earlier on this line
            print(SHOWN_ABOVE)
        else:
            show(numbered(part, len(self._frame) - len(part), whole_from=self._frame))

        return mark_shown(self._new_table(nw.maybe_reset_index(_independent(part))))

    @friendly
    def get_column_names(self):
        """The names of all columns. table.get_column_names()"""
        return self._columns

    # ------------------------------------------------------------------ Python details
    def __len__(self):
        return len(self._frame)

    def __repr__(self):
        from .._shown_once import echo_of_shown

        echo = echo_of_shown(self)  # the prompt's echo right after a show_ word showed it (decision D8)
        if echo is not None:
            return echo
        rows, cols = self._frame.shape
        survey = self.__dict__.get("_survey")
        mode = f" (a survey: {survey['said']})" if survey else ""
        return (f"simplydata table: {counted(rows, 'row')}, {counted(cols, 'column')}{mode}\n"
                f"{numbered(self._frame.head(10), whole_from=self._frame)!r}")

    def _ipython_display_(self):
        """In Jupyter and IPython: the usual view, except right after a show_ word showed it (_shown_once.py)."""
        from .._shown_once import display_unless_just_shown

        display_unless_just_shown(self)

    def _repr_html_(self):
        """The table in Jupyter and VS Code, with rows numbered from 0 (as in Python, pandas and everywhere in simplydata)."""
        import pandas as pd

        total = len(self._frame)
        if self._frame.implementation.is_pandas() or total <= REPR_WHOLE_LIMIT:
            shown = numbered(self._frame)
        else:  # a big Polars table: only the rows a notebook shows are turned into pandas
            k = REPR_ENDS
            shown = pd.concat([numbered(self._frame.head(k), whole_from=self._frame),
                               numbered(self._frame.tail(k), total - k, whole_from=self._frame)])
        return shown._repr_html_()

    def __getitem__(self, key):
        raise PickingError(self._picking_help(key))

    # ------------------------------------------------------------------ comparison symbols
    # pandas compares every cell (table == 3 gives a table of True/False), but simplydata words ask about columns and
    # rows, and `if table == 3:` would then quietly be true. So the symbols stop with the words that answer the
    # question. table == other_table is one True or False, as list == list (check_if_same_as, Python merge); other
    # things (None, text) are left to Python: a table is simply not equal to them.
    def _compare(self, symbol, other):
        if getattr(other, "_is_simplydata_table", False) or isinstance(other, BaseTable):
            if symbol in ("==", "!="):  # Python merge (2026-12-01): one True or False, as list == list
                same = self._same_as(other)
                return same if symbol == "==" else not same
            raise SimplydataTypeError(f"table {symbol} other has no meaning for two tables: compare columns instead, "
                                      f'for example  table.get_column("marks") {symbol} other.get_column("marks")')
        from ..numbers._base import _is_pandas, _is_polars, is_number

        if (_is_pandas(other) or _is_polars(other)) and hasattr(other, "columns"):
            raise SimplydataTypeError(
                f"table {symbol} a pandas or Polars table does not compare them (pandas would compare every cell).\n"
                "Are the two tables the same?   table.check_if_same_as(other)   (it takes the pandas or Polars "
                "table as it is)\nOr make it a simplydata table first:   other = sdata.table(df)")
        if is_number(other) or (isinstance(other, str) and symbol in ("==", "!=")) or isinstance(other, (list, tuple)):
            schema = self._frame.schema
            wanted = [n for n in self._columns if schema[n].is_numeric() == (not isinstance(other, str))]
            column = next(iter(wanted or self._columns), "marks")
            word = {"==": "is_equal_to", "!=": "is_not_equal_to", "<": "is_below", ">": "is_above",
                    "<=": "is_at_most", ">=": "is_at_least"}[symbol]
            if isinstance(other, (list, tuple)) and symbol == "==":
                word, other = "is_one_of", list(other)
            value = repr(other) if not isinstance(other, str) else f'"{other}"'
            raise SimplydataError(
                f"table {symbol} {value} would compare every cell of every column (pandas gives a table of "
                "True/False). simplydata asks about one column:\n"
                f'The rows where it holds:        table.keep_rows_where("{column}", {word}={value})'
                + (f'\nYes or no for each row:         table.get_column("{column}") {symbol} {value}'
                   if is_number(other) and wanted else ""))
        return NotImplemented

    def __eq__(self, other):
        return self._compare("==", other)

    def __ne__(self, other):
        return self._compare("!=", other)

    def __lt__(self, other):
        return self._compare("<", other)

    def __gt__(self, other):
        return self._compare(">", other)

    def __le__(self, other):
        return self._compare("<=", other)

    def __ge__(self, other):
        return self._compare(">=", other)

    # == gives one True or False (check_if_same_as), so a table is unhashable, as a list or a dict (Python merge)
    __hash__ = None

    def _same_as(self, other) -> bool:
        """table == other: the answer check_if_same_as gives (pandas and Polars equals, and the same kinds of
        columns), worked out without its sentence."""
        there = self._other_frame(other, "check_if_same_as")
        return bool(self._frame.to_native().equals(there.to_native())) and self._frame.schema == there.schema

    # pandas compares a list-like with every cell; a table is not one: pandas leaves == and the other symbols to the
    # table (pandas' __pandas_priority__), which stops kindly (review 2026-12-02)
    __pandas_priority__ = 5000

    def _arithmetic_stop(self, symbol):
        """table + other, - * / ** and -table: never a raw TypeError (chain sweep 2026-11-30, Python merge
        2026-12-01); the words that do it. Also a TypeError, as Python's own for a symbol a type does not have."""
        frame = self.__dict__.get("_frame")
        numbers = [str(c) for c in frame.columns if frame.schema[c].is_numeric()] if frame is not None else []
        first, second = (numbers + ["marks", "hours"])[:2] if len(numbers) < 2 else numbers[:2]
        if symbol == "+":
            raise SimplydataTypeError(
                "Tables are not added with +. The words that do it:\n"
                "  table.add_rows_from(other)                     the rows of another table under these\n"
                '  table.join_with(other, using="name")           the columns of another table, matched by a column\n'
                f'  table.add_column("total", by_adding=["{first}", "{second}"])   a new column: two columns added row '
                "by row\n"
                "(pandas a + b adds two tables cell by cell; simplydata has no word for that.)")
        said, way = {"-": ("subtracted with -", f'by_subtracting=["{first}", "{second}"]'),
                     "*": ("multiplied with *", f'by_multiplying=["{first}", "{second}"]'),
                     "/": ("divided with /", f'by_dividing=["{first}", "{second}"]'),
                     "**": ("raised to a power with **", f'"{first} ** 2"'),
                     "-table": ("turned negative with -", f'"-{first}"')}[symbol]
        raise SimplydataTypeError(
            f"Tables are not {said}: simplydata words work on columns.\n"
            f'  table.add_column("new", {way})   a new column, worked out row by row\n'
            "(pandas works out every cell of a table this way; simplydata has no word for that.)")

    def __add__(self, other):
        self._arithmetic_stop("+")

    __radd__ = __add__

    def __sub__(self, other):
        self._arithmetic_stop("-")

    __rsub__ = __sub__

    def __mul__(self, other):
        self._arithmetic_stop("*")

    __rmul__ = __mul__

    def __truediv__(self, other):
        self._arithmetic_stop("/")

    __rtruediv__ = __truediv__

    def __pow__(self, other):
        self._arithmetic_stop("**")

    __rpow__ = __pow__

    def __neg__(self):
        self._arithmetic_stop("-table")

    # ------------------------------------------------------------------ a table in Python's own tools (Python merge)
    # "If you know Python, you know simplydata" (Manish, 2026-12-01): a table works as a list of rows and a dict of
    # columns do. "marks" in table asks about column names (dict keys); for row in table, list(table) and
    # reversed(table) give each row as a dict, as get_row gives it; dict(table) is {column: list of values}.
    def __contains__(self, name):
        return isinstance(name, str) and name in self._columns

    def _rows_as_dicts(self) -> list:
        """Every row as get_row gives it (each cell from its own column, empty cells None), read column by column."""
        from .columns import _plain_cell

        frame = self._frame
        pandas = frame.implementation.is_pandas()
        native = frame.to_native() if pandas else None
        names = list(self._columns)
        columns = []
        for name in names:
            values = [_plain_cell(v) for v in frame[name].to_list()]
            if pandas and whole_with_gaps(native[name]):
                values = [int(v) if isinstance(v, float) else v for v in values]
            columns.append(values)
        return [dict(zip(names, row)) for row in zip(*columns)] if names else [{} for _ in range(len(frame))]

    def _rows_for_python(self) -> list:
        """The rows for a loop, with a note once that words on whole columns are faster for a big table."""
        rows = len(self._frame)
        if rows > LOOP_NOTE_ROWS and "loop over a big table" not in _NOTED:
            _NOTED.add("loop over a big table")
            print(f"Note: a loop goes through the {rows:,} rows one at a time; words on whole columns "
                  "(keep_rows_where, add_column, find_average_of) do it at once and are much faster.")
        return self._rows_as_dicts()

    def __iter__(self):
        caller = sys._getframe(1)
        if _unpacking(caller):  # habits batch: a, b = <a word's result> (SciPy's val, err = quad(...); la, v = eig(A))
            frame = self.__dict__.get("_frame")
            columns = [str(c) for c in frame.columns] if frame is not None else []
            raise PickingError(
                "A word gives back one table, so a, b = ... does not split it into values: take each column with "
                f"table.get_column(...) (its columns: {', '.join(columns)}).\n"
                "For the rows, each as a dict:  first, second = list(table)   or   for row in table: ...\n"
                "To look at one row write table.get_row(3) (rows count from 0, as in Python).")
        return iter(self._rows_for_python())

    def _dict_of_a_table(self):
        """dict(table) and a_dict.update(table): a table has columns and rows, so a dict of it could mean either.
        In the face of ambiguity, refuse the temptation to guess (the Zen of Python): stop and show both."""
        from .._errors import SimplydataTypeError

        raise SimplydataTypeError(
            "dict(table) could mean the columns or the rows, so simplydata does not guess. Write which one:\n"
            "  the columns:  {name: list(table.get_column(name)) for name in table.get_column_names()}\n"
            "  the rows:    table.as_list()   (a list with one dict per row; for row in table: ... goes through them)")

    def __reversed__(self):
        return reversed(self._rows_for_python())

    def _picking_help(self, key) -> str:
        """Why table[...] does not work, and the words that do (with the user's own column or rows)."""
        columns = self._columns
        lines = []
        if isinstance(key, str) and key in columns:
            lines.append(f'For the column "{key}" on its own write table.get_column("{key}").')
        elif isinstance(key, str):
            lines.append(self._gone_column_help(key))
        elif isinstance(key, (list, tuple)) and key and all(isinstance(k, str) for k in key):
            lines.append("To keep these columns write table.keep_columns("
                         + ", ".join(f'"{k}"' for k in key) + ").")
        elif isinstance(key, int) and not isinstance(key, bool):
            lines.append(f"Row [{key}] is table.get_row({key}): positions count from 0, as in Python (0 is the first, "
                         "-1 the last).")
        elif isinstance(key, slice) and key.step in (None, 1) and all(
                v is None or (isinstance(v, int) and not isinstance(v, bool) and v >= 0) for v in (key.start, key.stop)):
            first = key.start or 0
            last = "last" if key.stop is None else key.stop - 1
            if last == "last" or last >= first:
                shown = '"last"' if last == "last" else last
                lines.append(f"Rows [{_slice_text(key)}] are rows {first} to {last}, both included: "
                             f"table.keep_rows_by_position({first}, to={shown}).")
        lines.append(
            'Parts of a table are chosen with words (table[...] is pandas syntax), and positions count from 0, as in '
            'Python (0 is the first):\n'
            '    table.get_row(0)                              the first row, as a dict\n'
            '    table.get_column("marks")                     one column, as numbers\n'
            '    table.keep_columns("name", "marks")       some columns\n'
            '    table.keep_rows_where("marks > 50")             rows that meet a condition\n'
            '    table.keep_rows_by_position(10, to=20)    rows 10 to 20, both included\n'
            '    table.get_cell_at(row=0, column="marks")      one cell\n'
            "For a pandas table, use table.as_pandas()."
        )
        return "\n".join(lines)

    def _gone_column_help(self, key: str) -> str:
        """table["marks"] for a column the table does not have now: which step took it away (each step changes the
        table itself), how to get it back, and the columns there are now."""
        columns = self._columns
        now = ", ".join(map(str, columns))
        later = list(columns)
        for what, before in reversed(self._history):
            if key in before.columns and key not in later:
                return (f'The table has no column "{key}" now: the step "{what}" changed the table and "{key}" is '
                        "not in it any more (each step changes the table itself).\n"
                        "table.undo() takes the last step back, and table.show_steps() lists the steps. "
                        f'Then the column on its own is table.get_column("{key}").\n'
                        f"Columns you have now: {now}")
            later = list(before.columns)
        guess = suggest(key, columns, n=1)
        return (f'There is no column "{key}".' + (f' Did you mean table.get_column("{guess[0]}")?' if guess else "")
                + f"\nColumns you have: {now}")

    def _repeated_rows_note(self, word, params, args, kwargs) -> str:
        """The note when an ID column repeats in a test that takes rows as independent (table/_independence.py)."""
        from ._independence import repeated_rows_note

        return repeated_rows_note(self._frame, word, params, args, kwargs)

    @classmethod
    def _word_names(cls) -> list[str]:
        return sorted(n for n in dir(cls) if not n.startswith("_") and callable(getattr(cls, n)))

    def __getattr__(self, name):
        if name.startswith("_"):
            raise AttributeError(name)
        if name == "keys":  # dict(table) and a_dict.update(table) call keys() first: stop there, never guess
            return self._dict_of_a_table
        if name in self._OLD_WORDS:
            raise old_word_error(name, self._OLD_WORDS)
        frame = self.__dict__.get("_frame")
        if frame is not None and name in frame.columns:
            if frame.schema[name].is_numeric():
                what, rows = "its numbers", f'table.keep_rows_where("{name} > 50")'
            else:
                what, rows = "its values", f'table.keep_rows_where("{name}", is_equal_to="...")'
            raise MissingWordError(
                f'{name} is a column. For {what} write table.get_column("{name}"); to choose rows write {rows}.\n'
                "Columns are named in quotes inside a word, never after a dot."
            )
        from .._result_pointers import result_attribute_error  # res.pvalue, res.params on a word's result (habits)

        error = (result_attribute_error(frame.columns if frame is not None else [], name)
                 or other_name_error("table", name, self._word_names()) or missing_word_error(name, self._word_names()))
        extra = self._undo_reminder()
        if extra:
            error.args = (error.args[0] + extra, *error.args[1:])
        raise error

    def __setattr__(self, name, value):
        if name.startswith("_"):
            object.__setattr__(self, name, value)
            return
        guesses = suggest(name, self._word_names())
        hint = f"table.{guesses[0]}(...)" if guesses else 'a step such as table.rename_column("old", to="new")'
        raise SimplydataAttributeError(f"Steps are written with brackets, not with =.\nInstead of table.{name} = ..., write {hint}")


class _Step(tuple):
    """One step of a table's history: (what was done, the table before), with the number of the line run that made it
    (table/_same_line.py line_run), so that undo() takes back the whole last line. It unpacks as the pair."""

    def __new__(cls, pair, run=None):
        step = super().__new__(cls, pair)
        step.run = run
        return step

    def __reduce__(self):
        return (_Step, (tuple(self), self.run))


def _same_but_capitals(path, in_table, there) -> None:
    """SQLite and DuckDB take "River" and "river" as the same table: replacing it under other capitals is refused,
    so that a table is never replaced without the note that says so."""
    found = [name for name in there if name.lower() == in_table.lower() and name != in_table]
    if found:
        raise SimplydataError(
            f'"{path.name}" already has a table "{found[0]}", and the database counts "{in_table}" as the same name '
            f"(capital letters do not matter in table names).\nTo replace that table:  "
            f'table.save("{path.name}", in_table="{found[0]}"); or choose another name.')


def _stop_at_repeated_names(frame) -> None:
    """A pandas table may hold two columns of one name; no word could tell them apart (narwhals refuses them)."""
    twice = list(dict.fromkeys(f'"{c}"' for c in frame.columns[frame.columns.duplicated()]))
    if twice:
        new = [f'"column {i + 1}"' for i in range(min(len(frame.columns), 3))]
        raise SimplydataError(
            f"The pandas table has more than one column called {', '.join(twice)}, so a name would not say which column is "
            "meant. Give each column a name of its own first, for example\n"
            f"  df.columns = [{', '.join(new)}{', ...' if len(frame.columns) > 3 else ''}]")


def _independent_native(native):
    """A pandas or Polars table that shares nothing a later change could reach (bookkeeping, no computation).

    pandas 3 copies on change (copy-on-write), so a shallow copy is independent and costs nothing; pandas 2
    needs a deep copy. Polars clone() shares the column data, which Polars never changes in place."""
    module = type(native).__module__.split(".")[0]
    if module == "pandas":
        import pandas as pd

        return native.copy(deep=int(pd.__version__.split(".")[0]) < 3)
    if module == "polars" and hasattr(native, "clone"):
        return native.clone()
    return native


def _independent(frame):
    """_independent_native() for a narwhals frame."""
    return nw.from_native(_independent_native(frame.to_native()), eager_only=True)
