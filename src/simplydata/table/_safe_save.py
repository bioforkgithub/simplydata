"""table.save(): a save that fails never damages the file that was there before.

The new file is written whole in a folder of its own beside the target, under the target's own name, and takes the
target's place in one move (os.replace) only when it is finished. The folder is removed at once, also after an error.
"""

from __future__ import annotations

import datetime as _dt
import gc
import math
import os
import re
import secrets
import shutil
from contextlib import contextmanager
from pathlib import Path

from .._errors import SimplydataError, SimplydataPermissionError


_CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")  # characters .xlsx, .xml and .docx files cannot hold


def _first_line(problem) -> str:
    return (str(problem).strip().splitlines() or [type(problem).__name__])[0]


def _remove_folder(folder: Path):
    shutil.rmtree(folder, ignore_errors=True)
    if folder.exists():  # Windows keeps a file that a failed writer still holds open: let go of it, then remove it
        gc.collect()
        shutil.rmtree(folder, ignore_errors=True)
    if folder.exists():
        print(f'Note: the unfinished file could not be removed. Delete the folder "{folder}" yourself; it may hold '
              "rows of your table.")


def _kind_of_value(value) -> str:
    if isinstance(value, (bool, str, _dt.time, _dt.timedelta)):
        return type(value).__name__
    if isinstance(value, _dt.date):
        return "date"
    return "number" if hasattr(value, "__float__") else type(value).__name__


def mixed_words(name) -> str:
    return (f'"{name}" holds more than one kind of value (such as text and numbers). Make it one kind first: '
            f'table.turn_into_text("{name}"), or table.turn_into_numbers("{name}").')


def mixed_columns(native, columns=None) -> list:
    """The columns of a pandas table whose filled cells are of more than one kind (text and numbers)."""
    return [name for name in (native.columns if columns is None else columns) if native[name].dtype == object
            and len({_kind_of_value(v) for v in native[name].dropna()}) > 1]


def stop_if_mixed(frame) -> None:
    """Advice when a column of this frame holds text and numbers: Polars, which works out the answer, cannot hold it."""
    for name in [] if frame.implementation.is_polars() else mixed_columns(frame.to_native()):
        raise SimplydataError(mixed_words(name))


def _lists_in(name) -> str:
    return (f'"{name}" holds lists or groups of values, which this file type cannot store. Leave that column out first: '
            f'table.remove_columns("{name}").')


def could_not_save(name, problem, table) -> SimplydataError:
    """What the parent package said when it could not write the table, in words, with the way out if it is known."""
    return SimplydataError(f'The table could not be saved as "{name}": {why_not(problem, table._frame)}')


def why_not(problem, frame) -> str:
    said = _first_line(problem.__cause__ or problem)  # pandas wraps the words of a database in "Execution failed"
    named = [name for name in frame.columns if f"column {name}" in said]  # the column pyarrow names, if it does
    return (advice_on_cells(frame.select(named)) if named else "") or advice_on_cells(frame) or said


def advice_on_cells(frame) -> str:
    """The first column whose cells few file types can hold (a control character, lists, more than one kind of value,
    lengths of time), and what to do about it; "" when there is none."""
    import narwhals as nw

    for name, kind in frame.schema.items():
        if kind in (nw.List, nw.Array, nw.Struct):
            return _lists_in(name)
        if kind == nw.Duration:
            return (f'"{name}" holds lengths of time, which this file type cannot store. Turn it into text first: '
                    f'table.turn_into_text("{name}").')
        if kind not in (nw.Object, nw.String):
            continue
        cells = [v for v in frame[name].to_list() if v is not None and v == v]
        if any(isinstance(v, (list, tuple, dict, set)) or hasattr(v, "__array__") and getattr(v, "ndim", 0)
               for v in cells):
            return _lists_in(name)
        if len({_kind_of_value(v) for v in cells}) > 1:
            return mixed_words(name)
        if any(isinstance(v, str) and _CONTROL.search(v) for v in cells):
            return (f'"{name}" holds a control character (a sign that cannot be seen), which this file type cannot '
                    f'store. Remove it first: table.replace_text_in("{name}", matches_pattern=r"[\\x00-\\x08\\x0b\\x0c\\x0e-\\x1f]", '
                    'with_value="").')
    return ""


@contextmanager
def finished_file(path, start_from_old=False):
    """The place to write the new file; at the end it becomes `path`. start_from_old=True puts a copy of the old file
    there first, for a file that gets one more sheet or table."""
    shown = Path(path)
    target = Path(os.path.realpath(shown))  # a link stays a link; the file it leads to is replaced
    if target.exists() and not target.is_file():  # a folder of that name, or a device: nothing can take its place
        yield shown
        return
    folder = target.parent / f".simplydata-{secrets.token_hex(8)}"
    # mkdir never takes over a folder that is there. Only you may look into it (0o700); on Windows it has the rights
    # of the folder around it, which the finished file keeps when it moves
    try:
        if target.exists() and not os.access(target, os.W_OK):
            raise PermissionError
        folder.mkdir(mode=0o777 if os.name == "nt" else 0o700)
    except PermissionError:
        raise SimplydataPermissionError(f'You may not write "{shown.name}" in the folder "{target.parent}". Save under '
                                        "another name or in another folder.") from None
    try:
        new = folder / target.name
        if start_from_old and target.exists():
            shutil.copyfile(target, new)
        yield new
        if target.exists():
            shutil.copymode(target, new)
        try:
            os.replace(new, target)
        except PermissionError:
            raise SimplydataPermissionError(f'"{shown.name}" cannot be replaced: it may be open in another program. '
                                            "The file is as it was before. Close it there and save again, or save "
                                            "under another name.") from None
    finally:
        _remove_folder(folder)


# ---------------------------------------------------------------- what a file kind does not keep, said in one note
def _some(names) -> str:
    return ", ".join(f'"{n}"' for n in names)


def note_formulas(frame):
    """Text that begins with "=" goes into an Excel file as a formula (openpyxl, and so pandas to_excel)."""
    import narwhals as nw

    found = {}
    for name, kind in frame.schema.items():
        if kind in (nw.String, nw.Object, nw.Categorical, nw.Enum):
            cells = [v for v in frame[name].to_list() if isinstance(v, str) and v.startswith("=") and len(v) > 1]
            if cells:
                found[name] = cells
    if found:
        count = sum(map(len, found.values()))
        first = next(iter(found.values()))[0]
        print(f"Note: {count} text cell{'' if count == 1 else 's'} of {_some(found)} begin{'s' if count == 1 else ''} "
              f'with "=", such as "{first}", so Excel takes {"it" if count == 1 else "them"} as '
              f"{'a formula' if count == 1 else 'formulas'}, and sdata.table() reads an empty cell there. If the text "
              "came from someone else, look at it before you open the file in Excel; a .csv or .parquet file keeps it "
              "as text.")


def note_other_formulas(book, saved_sheet):
    """openpyxl writes the formulas of the other sheets without their results."""
    sheets = [ws.title for ws in book.worksheets if ws.title != saved_sheet
              and any(cell.data_type == "f" for row in ws.iter_rows() for cell in row)]
    if sheets:
        one = len(sheets) == 1
        print(f"Note: the sheet{'' if one else 's'} {_some(sheets)} hold{'s' if one else ''} formulas. The formulas are "
              "kept, but their results are worked out again only when you open the file in Excel and save it; until "
              "then sdata.table() reads those cells as empty.")


def note_long_numbers(frame, file_kind):
    """Excel and Stata keep every number as a decimal: a whole number above 2**53 may lose its last digits."""
    names = [n for n, kind in frame.schema.items() if kind.is_integer() and len(frame[n].drop_nulls())
             and max(abs(int(frame[n].min())), abs(int(frame[n].max()))) > 2**53]
    if names:
        print(f"Note: {_some(names)} hold{'s' if len(names) == 1 else ''} whole numbers of more than 15 digits, and "
              f'{file_kind} keeps about 15, so their last digits may change. Write table.turn_into_text("{names[0]}") '
              "before saving to keep every digit.")


def note_short_seconds(frame, file_kind):
    import narwhals as nw

    names = [n for n, kind in frame.schema.items() if kind == nw.Datetime
             and len(frame.filter(nw.col(n).dt.nanosecond() % 1_000_000 != 0))]
    if names:
        print(f"Note: {file_kind} keeps times to a thousandth of a second, so the digits after that in {_some(names)} "
              "are not in the file; a .csv or .parquet file keeps them.")


def note_infinite_numbers(frame):
    """JSON has no infinite numbers: pandas to_json writes null for them, as for an empty cell."""
    import narwhals as nw

    names = [n for n, kind in frame.schema.items() if (kind.is_float() or kind == nw.Object)
             and any(isinstance(v, float) and math.isinf(v) for v in frame[n].to_list())]
    if names:
        print(f"Note: {_some(names)} hold{'s' if len(names) == 1 else ''} infinite numbers, which a JSON file cannot "
              "hold, so those cells are empty in the file; a .csv or .parquet file keeps them.")


def note_shortened_numbers(frame, coloured=False):
    """A web page shows decimals in pandas' own form, about 6 digits after the point (a coloured table: always 6)."""
    import pandas as pd

    names = []
    for name, kind in frame.schema.items():
        if kind.is_float():
            cells = frame[name].drop_nulls().to_pandas().dropna()
            shown = (cells.map("{:.6f}".format) if coloured else
                     [line.strip() for line in cells.to_string(index=False, header=False).splitlines()]) if len(cells) else []
            if (pd.to_numeric(pd.Series(list(shown), dtype=object), errors="coerce").to_numpy(dtype=float)
                    != cells.to_numpy(dtype=float)).any():
                names.append(name)
    if names:
        print(f"Note: the web page shows the numbers in {_some(names)} shortened; a .csv or .parquet file keeps every "
              "digit.")


def note_dates_as_text(frame, file_kind):
    import narwhals as nw

    names = [n for n, kind in frame.schema.items() if kind in (nw.Date, nw.Datetime)]
    if names:
        print(f"Note: {file_kind} has no kind of its own for dates, so {_some(names)} "
              f"{'is' if len(names) == 1 else 'are'} read back as text; table.turn_into_dates(\"{names[0]}\") makes "
              "dates of it again.")


JSON_ROWS_AT_A_TIME = 50_000


def write_json(pandas_table, path, lines=False):
    import warnings

    with warnings.catch_warnings():  # pandas' future-change warning on dates, said in words by save()
        warnings.simplefilter("ignore")
        _write_json(pandas_table, path, lines)


def _write_json(pandas_table, path, lines):
    """pandas to_json(orient="records"), with every digit of the numbers.

    pandas writes at most 15 decimals of a number (10 if not asked), so 3.2e-15 becomes 0.0. Its own text is kept for
    everything else (dates, empty cells, text), and the decimals are put in as Python writes them, which come back
    exactly equal. A table without decimals is written by pandas alone."""
    import json

    how = {"lines": True} if lines else {"indent": 2}
    decimals = [c for c in pandas_table.columns
                if pandas_table[c].dtype.kind == "f" or (pandas_table[c].dtype == object
                                                         and pandas_table[c].map(_holds_decimals).any())]
    if not decimals:
        pandas_table.to_json(path, orient="records", **how)  # pandas to_json
        return
    marks = {"ensure_ascii": True, "separators": (",", ":")}
    with open(path, "w", encoding="utf-8", newline="\n") as file:
        for start in range(0, len(pandas_table), JSON_ROWS_AT_A_TIME):
            part = pandas_table.iloc[start:start + JSON_ROWS_AT_A_TIME]
            rows = json.loads(part.to_json(orient="records", double_precision=15))
            for name in decimals:
                for row, value in zip(rows, part[name].tolist()):
                    row[str(name)] = _every_digit(value, row[str(name)])
            if lines:
                file.writelines(json.dumps(row, **marks) + "\n" for row in rows)
            else:
                file.write(("[\n" if start == 0 else ",\n") + json.dumps(rows, indent=2, **marks)[2:-2])
        if not lines:
            file.write("\n]")


def _holds_decimals(value) -> bool:
    if isinstance(value, dict):
        value = list(value.values())
    return isinstance(value, float) or (hasattr(value, "__len__") and not isinstance(value, (str, bytes))
                                        and any(_holds_decimals(v) for v in value))


def _every_digit(value, written):
    """The JSON value pandas wrote, with a decimal number as it is in the table (an empty or endless one stays null)."""
    if isinstance(written, float) and isinstance(value, float):
        return float(value)
    if isinstance(written, list) and hasattr(value, "__len__") and len(value) == len(written):
        return [_every_digit(v, w) for v, w in zip(value, written)]
    if isinstance(written, dict) and isinstance(value, dict):
        return {k: _every_digit(value.get(k), w) for k, w in written.items()}
    return written
