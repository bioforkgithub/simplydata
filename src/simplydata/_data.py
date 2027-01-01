"""Reading data and turning what the user gives us into a pandas table.

Charts always draw from pandas. Polars tables and big files are read with Polars
(fast mode) and handed over as pandas.

Files can be read one at a time, several at once (a folder, or a pattern such as
"data/*.csv", stacked with a "file" column), or from a web address.
"""

from __future__ import annotations

import codecs
import contextlib
import csv
import glob
import dataclasses
import datetime as _dt
import decimal
import io
import keyword
import math
import os
import re
import tempfile
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

from ._errors import SimplydataError, column_error, suggest
from ._errors import SimplydataFileNotFoundError, SimplydataTypeError, SimplydataValueError

BIG_FILE_BYTES = 100 * 1024 * 1024  # 100 MB: above this, fast mode is used automatically
WEB_TIMEOUT_SECONDS = 30

_READERS = {
    ".csv": "csv",
    ".txt": "csv",
    ".tsv": "tsv",
    ".xlsx": "excel",
    ".xlsm": "excel",
    ".xls": "excel",
    ".parquet": "parquet",
    ".json": "json",
    ".docx": "word",   # optional extra: python-docx
    ".sav": "spss",    # optional extra: pyreadstat
    ".zsav": "spss",
    ".dta": "stata",
    # tables phase, batch 3 (P38): more file types by name, each read by pandas itself
    ".csv.gz": "csv",   # pandas read_csv(compression="gzip")
    ".tsv.gz": "tsv",
    ".txt.gz": "csv",
    ".zip": "csv",      # one CSV file inside: pandas read_csv(compression="zip")
    ".feather": "feather",  # pandas read_feather (pyarrow)
    ".arrow": "feather",
    ".jsonl": "jsonl",  # pandas read_json(lines=True)
    ".ndjson": "jsonl",
    ".xml": "xml",      # pandas read_xml(parser="etree"), Python's own XML reader
    ".sas7bdat": "sas",  # pandas read_sas
    ".sqlite": "sqlite",  # Python's sqlite3 and pandas read_sql_query
    ".sqlite3": "sqlite",
    ".db": "sqlite",
    ".duckdb": "duckdb",  # DuckDB (simplydata[sql]), opened read-only, with no extensions and no files
    # families for 100 %, batches 1-2 (approved by Manish 2026-11-28): the tables of a web page saved on this
    # computer, read by pandas read_html (lxml, in simplydata[files])
    ".html": "html",
    ".htm": "html",
    # families for 100 %, batch 31 (T8): Apache Avro (Polars read_avro) and ORC (pandas read_orc, with pyarrow)
    ".avro": "avro",
    ".orc": "orc",
    # owner's decision D3 (2026-11-28): HDF5 (pandas read_hdf, PyTables) and OpenDocument spreadsheets (Polars
    # read_ods, fastexcel), both in simplydata[files]
    ".h5": "hdf5",
    ".hdf5": "hdf5",
    ".ods": "ods",
    # an R data frame saved with saveRDS: R's own readRDS reads it (simplydata[r] and R 4.4.0 or later)
    ".rds": "rds",
}
CLIPBOARD = "clipboard"  # sdata.table("clipboard") and table.save("clipboard"): pandas read_clipboard / to_clipboard
# file endings of two parts: the compressed text files
_TWO_PART_ENDINGS = (".csv.gz", ".tsv.gz", ".txt.gz")

_KIND_NAMES = {
    "csv": "CSV and text", "tsv": "TSV", "excel": "Excel", "parquet": "Parquet", "json": "JSON",
    "word": "Word", "spss": "SPSS", "stata": "Stata",
    "feather": "Feather (Arrow)", "jsonl": "JSON lines", "xml": "XML", "sas": "SAS", "sqlite": "SQLite",
    "duckdb": "DuckDB", "html": "web page (HTML)", "avro": "Avro", "orc": "ORC", "lines": "text read line by line",
    "hdf5": "HDF5", "ods": "OpenDocument spreadsheet", "rds": "R data (.rds)",
}

# Which reading options make sense for which kind of file.
_OPTIONS_FOR = {
    "separator": ("csv", "tsv"),
    "encoding": ("csv", "tsv", "html"),
    "decimal_mark": ("csv", "tsv", "excel", "word"),
    "thousands_mark": ("csv", "tsv", "excel", "word"),
    "empty_values": ("csv", "tsv", "excel", "word"),
    "skip_rows": ("csv", "tsv", "excel", "word"),
    "table_number": ("word", "html"),
    "read_as_text": ("csv", "tsv", "excel", "word"),
    # tables phase, batch 2 (approved by Manish 2026-11-25)
    "columns": ("csv", "tsv", "excel", "parquet"),
    "column_names": ("csv", "tsv", "excel"),
    "skip_lines_starting_with": ("csv", "tsv"),
    "table_name": ("sqlite", "duckdb"),  # tables phase, batch 3 (P38)
    "fixed_widths": ("csv",),  # families for 100 %, batches 1-2: pandas read_fwf
    "one_row_per_line": ("lines",),  # families for 100 %, batch 31 (T9): Polars read_lines, any text file
    "in_table": ("hdf5",),  # owner's decision D3: one table of an HDF5 file (the mirror of table.save(in_table=))
}

READING_OPTIONS = tuple(_OPTIONS_FOR)

# The words pandas read_csv reads as an empty cell (its na_values= help lists them); given to Polars too, so that a
# big file gives the same table
PANDAS_EMPTY = ("", "#N/A", "#N/A N/A", "#NA", "-1.#IND", "-1.#QNAN", "-NaN", "-nan", "1.#IND", "1.#QNAN", "<NA>", "N/A",
                "NA", "NULL", "NaN", "None", "n/a", "nan", "null")

_FILES_HINT = "Install it with:  pip install \"simplydata[files]\""


def _is_polars(obj) -> bool:
    return type(obj).__module__.split(".")[0] == "polars"


def _polars_to_pandas(obj) -> pd.DataFrame:
    if hasattr(obj, "collect"):  # LazyFrame
        obj = obj.collect()
    if hasattr(obj, "to_frame") and not hasattr(obj, "columns"):  # Series
        obj = obj.to_frame()
    return obj.to_pandas()


def _missing_file_error(path: Path) -> SimplydataFileNotFoundError:
    lines = [f'File "{path}" not found.']
    folder = path.parent if str(path.parent) not in ("", ".") else Path(".")
    try:
        nearby = [p.name for p in folder.iterdir() if p.is_file()]
    except OSError:
        nearby = []
    guess = suggest(path.name, nearby, n=1)
    if guess:
        lines.append(f'Did you mean "{folder / guess[0]}"?')
    lines.append(f"simplydata is looking in: {Path(folder).resolve()}")
    return SimplydataFileNotFoundError("\n".join(lines))


# ---------------------------------------------------------------- reading options
# read_as_text= also takes pandas' dtype={"sample": str} and Polars' schema_overrides={"sample": pl.String} when every
# type in it is a text type; these are the ways of writing "text" that are accepted
_TEXT_TYPES = ("str", "string", "text", "object", "utf8", "character")


def _is_text_type(value) -> bool:
    if value is str:
        return True
    name = getattr(value, "__name__", None) or str(value)
    return name.strip().lower().replace("pl.", "") in _TEXT_TYPES


def _read_as_text_names(value) -> list:
    """read_as_text= as a list of column names (one name, a list, or a {name: str} mapping from pandas or Polars)."""
    example = 'For example:  sdata.table("lab.csv", read_as_text=["sample_id"])'
    if isinstance(value, dict):
        not_text = [str(k) for k, v in value.items() if not _is_text_type(v)]
        if not_text:
            raise SimplydataError(
                "read_as_text= keeps columns as text, exactly as typed. Other kinds are set after reading: "
                "table.turn_into_numbers(...) or table.turn_into_dates(...).\n"
                f"Not text here: {', '.join(not_text)}.\n{example}"
            )
        value = list(value)
    if isinstance(value, str):
        value = [value]
    if (not isinstance(value, (list, tuple)) or not value
            or not all(isinstance(v, str) and v.strip() for v in value)):
        raise SimplydataError(
            "read_as_text= is a list of the column names to keep as text, so that 007 stays 007 and 3-12 "
            f"stays 3-12.\n{example}"
        )
    return list(dict.fromkeys(value))


def _names_option(option, value, example) -> list:
    """columns= / column_names=: one name or a list of names, each once."""
    if isinstance(value, str):
        value = [value]
    if (not isinstance(value, (list, tuple)) or not value
            or not all(isinstance(v, str) and v.strip() for v in value)):
        raise SimplydataError(f"{option}= is a list of column names in quotes.\nFor example:  {example}")
    twice = sorted({v for v in value if list(value).count(v) > 1})
    if twice:
        raise SimplydataError(f"{option}= has {', '.join(twice)} more than once; give each name once.\n"
                              f"For example:  {example}")
    return list(value)


def reading_options(separator=None, decimal_mark=None, thousands_mark=None, empty_values=None,
                    skip_rows=None, encoding=None, table_number=None, read_as_text=None, columns=None,
                    column_names=None, skip_lines_starting_with=None, table_name=None,
                    fixed_widths=None, one_row_per_line=None, in_table=None) -> dict:
    """Check the reading options at once and give back only the ones that were given.

    sdata.table(...) and sdata.chart(...) pass their options through here, so every
    reading word checks them the same way.
    """
    options = {}
    if separator is not None:
        if not isinstance(separator, str) or separator == "":
            raise SimplydataError(
                "separator= is the character between the values on each line.\n"
                'For example:  sdata.table("lab.csv", separator=";")   or   separator="tab"'
            )
        options["separator"] = {"tab": "\t", "space": " "}.get(separator.lower(), separator)
    if decimal_mark is not None:
        if decimal_mark not in (".", ","):
            raise SimplydataError(
                f'decimal_mark= should be "." or ",", not {decimal_mark!r}.\n'
                'For example, when 3,5 means three and a half:  sdata.table("lab.csv", decimal_mark=",")'
            )
        options["decimal_mark"] = decimal_mark
    if thousands_mark is not None:
        if not isinstance(thousands_mark, str) or len(thousands_mark) != 1:
            raise SimplydataError(
                "thousands_mark= is the one character that groups thousands, as in 1.000.000 or 1 000 000.\n"
                'For example:  sdata.table("lab.csv", decimal_mark=",", thousands_mark=".")'
            )
        if thousands_mark == (decimal_mark or "."):
            raise SimplydataError(
                f'thousands_mark="{thousands_mark}" is the same as the decimal mark, so simplydata cannot '
                "tell 1.500 (one and a half) from 1.500 (fifteen hundred).\n"
                'Give both, for example:  sdata.table("lab.csv", decimal_mark=",", thousands_mark=".")'
            )
        options["thousands_mark"] = thousands_mark
    if empty_values is not None:
        if isinstance(empty_values, (str, int, float)) and not isinstance(empty_values, bool):
            empty_values = [empty_values]
        if (not isinstance(empty_values, (list, tuple, set))
                or not all(isinstance(v, (str, int, float)) and not isinstance(v, bool) for v in empty_values)):
            raise SimplydataError(
                'empty_values= is a list of the markers that mean "no value" in your file.\n'
                'For example:  sdata.table("lab.csv", empty_values=["NA", "-", "n/a"])'
            )
        options["empty_values"] = [str(v) for v in empty_values]
    if skip_rows is not None:
        if isinstance(skip_rows, bool) or not isinstance(skip_rows, (int, np.integer)) or skip_rows < 0:
            raise SimplydataError(
                "skip_rows= is how many lines to skip at the top, before the column names: a whole number.\n"
                'For example:  sdata.table("lab.csv", skip_rows=2)'
            )
        options["skip_rows"] = int(skip_rows)
    if encoding is not None:
        try:
            codecs.lookup(str(encoding))
        except LookupError:
            raise SimplydataError(
                f'simplydata does not know the encoding "{encoding}".\n'
                'Common ones: "utf-8" (most files), "latin-1" or "cp1252" (older Excel on Windows), "utf-16".\n'
                'For example:  sdata.table("lab.csv", encoding="latin-1")'
            ) from None
        options["encoding"] = str(encoding)
    if table_number is not None:
        good = table_number == "all" or (
            isinstance(table_number, (int, np.integer)) and not isinstance(table_number, bool) and table_number >= 1)
        if not good:
            raise SimplydataError(
                "table_number= picks a table in a Word file: 1 for the first, 2 for the second, "
                'or "all" to stack them.\nFor example:  sdata.table("report.docx", table_number=2)'
            )
        options["table_number"] = table_number if table_number == "all" else int(table_number)
    if fixed_widths is not None:  # pandas read_fwf(widths=), or colspecs="infer" for fixed_widths=True
        good = fixed_widths is True or (isinstance(fixed_widths, (list, tuple)) and fixed_widths and all(
            isinstance(w, (int, np.integer)) and not isinstance(w, bool) and w >= 1 for w in fixed_widths))
        if not good:
            raise SimplydataError(
                "fixed_widths= reads a text file whose columns stand at fixed places: a list of how many characters "
                f"each column takes, or True to let pandas find the columns.\n"
                'For example:  sdata.table("station.txt", '
                "fixed_widths=[10, 6, 6])")
        options["fixed_widths"] = True if fixed_widths is True else [int(w) for w in fixed_widths]
    if read_as_text is not None:
        options["read_as_text"] = _read_as_text_names(read_as_text)
    if columns is not None:  # pandas read_csv(usecols=), Polars read_csv(columns=)
        options["columns"] = _names_option("columns", columns, 'sdata.table("weather.csv", columns=["month", "city", '
                                                               '"rain"])')
    if column_names is not None:  # pandas read_csv(header=None, names=), Polars read_csv(has_header=False, new_columns=)
        options["column_names"] = _names_option("column_names", column_names,
                                                'sdata.table("logger.csv", column_names=["time", "temperature"])')
    if skip_lines_starting_with is not None:  # pandas read_csv(comment=), Polars read_csv(comment_prefix=)
        mark = skip_lines_starting_with
        if not isinstance(mark, str) or len(mark) != 1 or mark.isalnum() or mark in ",;\t\"' \n":
            raise SimplydataError(
                "skip_lines_starting_with= is the one sign that starts a note line in the file, such as \"#\" "
                "(not a letter, a digit, a quote or a separator).\n"
                'For example:  sdata.table("logger.csv", skip_lines_starting_with="#")')
        options["skip_lines_starting_with"] = mark
    if "columns" in options and "column_names" in options:
        missing = [c for c in options["columns"] if c not in options["column_names"]]
        if missing:
            raise SimplydataError(f'columns= names "{missing[0]}", which is not in column_names=. With column_names= '
                                  "the names in columns= are the new names.")
    if table_name is not None:  # tables phase, batch 3 (P38): one table of a database file
        if not isinstance(table_name, str) or not table_name.strip():
            raise SimplydataError(
                "table_name= is the name of one table in a database file, in quotes.\n"
                'For example:  sdata.table("lab.sqlite", table_name="samples")'
            )
        options["table_name"] = table_name
    if in_table is not None:  # owner's decision D3: one table of an HDF5 file
        if not isinstance(in_table, str) or not in_table.strip():
            raise SimplydataError("in_table= is the name of one table in an HDF5 file, in quotes.\n"
                                  'For example:  sdata.table("store.h5", in_table="samples")')
        options["in_table"] = in_table
    if one_row_per_line is not None and one_row_per_line is not False:  # families for 100 %, batch 31 (T9)
        if one_row_per_line is not True:
            raise SimplydataError("one_row_per_line= should be True or False (no quotes).\n"
                                  'For example:  sdata.table("run.log", one_row_per_line=True)')
        if options:
            raise SimplydataError(f"one_row_per_line=True reads each line as it is, so it takes no other reading "
                                  f"options: leave out {', '.join(o + '=' for o in options)}.")
        options["one_row_per_line"] = True
    return options


def _check_options_fit(kind: str, options: dict, label: str) -> None:
    for option in options:
        kinds = _OPTIONS_FOR[option]
        if kind not in kinds:
            works = ", ".join(_KIND_NAMES[k] for k in kinds)
            raise SimplydataError(
                f'{option}= is for {works} files, so it cannot be used for "{label}" '
                f"({_KIND_NAMES[kind]}).\nLeave {option}= out for this file."
            )


def _is_records(source) -> bool:
    """A list of rows: dicts, named tuples, dataclasses or plain tuples (pandas DataFrame.from_records)."""
    if not isinstance(source, (list, tuple)) or not source:
        return False
    first = source[0]
    return (isinstance(first, dict) or (isinstance(first, tuple) and hasattr(first, "_fields"))
            or dataclasses.is_dataclass(first) and not isinstance(first, type) or isinstance(first, (tuple, list)))


def _records(source, column_names=None):
    """A table from a list of rows, one column for each field (pandas map, 2026-11-30): dicts (a key missing in a row
    is an empty cell), named tuples and dataclasses (their field names), or plain tuples and lists with
    column_names= (pandas DataFrame(rows, columns=names)); every row must be the same kind of thing."""
    first = source[0]
    if isinstance(first, dict):
        if not all(isinstance(row, dict) for row in source):
            raise SimplydataError("Every row of the list should be a dict of column: value, like the first one.")
        found = pd.DataFrame.from_records(source)
    elif dataclasses.is_dataclass(first):
        if not all(type(row) is type(first) for row in source):
            raise SimplydataError("Every row of the list should be the same kind of dataclass as the first one.")
        found = pd.DataFrame([dataclasses.asdict(row) for row in source])
    elif isinstance(first, tuple) and hasattr(first, "_fields"):
        if not all(isinstance(row, tuple) and getattr(row, "_fields", None) == first._fields for row in source):
            raise SimplydataError("Every row of the list should be the same kind of named tuple as the first one.")
        found = pd.DataFrame.from_records(source, columns=list(first._fields))
    else:
        if not all(isinstance(row, (tuple, list)) for row in source):
            raise SimplydataError("Every row of the list should be a list or tuple of values, like the first one.")
        widths = {len(row) for row in source}
        if len(widths) != 1:
            raise SimplydataError(f"The rows of the list hold different numbers of values ({sorted(widths)}); every "
                                  "row needs one value for each column.")
        width = widths.pop()
        if column_names is None:
            return None
        if len(column_names) != width:
            raise SimplydataError(f"Each row holds {width} value{'s' if width != 1 else ''}, but column_names= gives "
                                  f"{len(column_names)} name{'s' if len(column_names) != 1 else ''}. Give one name "
                                  "for each value, in order.")
        found = pd.DataFrame.from_records(source, columns=list(column_names))
    if column_names is not None:
        if len(column_names) != found.shape[1]:
            raise SimplydataError(f"The rows hold {found.shape[1]} columns, but column_names= gives "
                                  f"{len(column_names)} names. Give one name for each column, in order.")
        found.columns = list(column_names)
    return found


def _check_reading_source(source, options) -> None:
    if options and set(options) == {"column_names"} and _is_records(source):
        return  # sdata.table([(1, "a"), (2, "b")], column_names=["n", "letter"])
    if options and not isinstance(source, (str, os.PathLike)):
        names = ", ".join(f"{k}=" for k in options)
        raise SimplydataError(
            f"{names} {'is' if len(options) == 1 else 'are'} for reading files, "
            "and this data is already a table.\n"
            'Use it with a file name, for example:  sdata.table("lab.csv", decimal_mark=",")'
        )


def _file_suffix(name) -> str:
    """The file type by the end of the name: ".csv", or ".csv.gz" for the compressed text files."""
    lowered = str(name).lower()
    for ending in _TWO_PART_ENDINGS:
        if lowered.endswith(ending):
            return ending
    return Path(lowered).suffix


def _compression(label) -> str | None:
    """pandas read_csv(compression=) for a compressed text file, by its name."""
    lowered = str(label).lower()
    return "gzip" if lowered.endswith(".gz") else "zip" if lowered.endswith(".zip") else None


def _kind_of(suffix: str, label: str) -> str:
    kind = _READERS.get(suffix.lower())
    if kind is None and suffix.lower() in (".rdata", ".rda"):
        raise SimplydataError(
            f'"{label}" is an R workspace ({suffix}), which can hold many objects; simplydata reads one data frame '
            "from an .rds file.\nIn R, load the workspace and save the data frame you want with saveRDS, then read "
            "that .rds file.")
    if kind is None:
        raise SimplydataError(
            f'simplydata cannot read "{suffix or label}" files yet.\n'
            "It can read: " + ", ".join(sorted(_READERS))
        )
    return kind


SEPARATORS = ",;\t|"  # the only characters ever guessed as the separator: never a letter, digit or other sign
_SEPARATOR_WORDS = {",": '","', ";": '";"', "\t": "a tab", "|": '"|"'}
_SEPARATOR_OPTION = {",": '","', ";": '";"', "\t": '"tab"', "|": '"|"'}
_guesses: list | None = None  # while a folder is read, the guesses are collected and said once


def _guess_separator(source, encoding="utf-8", skip_rows=0, compression=None, sure=None) -> str:
    """The character between values in a text file: Python's csv.Sniffer, allowed to choose only a comma,
    semicolon, tab or bar. Anything else it might find (a letter such as the "e" of "species", a digit, a
    space or another sign) is refused. A file with one column has none of the four, so the sniffer fails and
    "," is used: the file is read as one column. sure= (a list) gets True when the sniffer found the separator and
    every line of the sample has the same number of values with it (the guess is then not in doubt)."""
    try:
        if compression is not None:  # a .csv.gz or .zip file: the guess reads the start of the text inside
            sample = _start_of_compressed(source, compression)
        elif isinstance(source, io.BytesIO):
            sample = source.getvalue()[:65536]
        else:
            with open(source, "rb") as fh:
                sample = fh.read(65536)
        lines = sample.decode(encoding, errors="ignore").splitlines()
    except (OSError, LookupError):
        return ","
    lines = lines[skip_rows or 0:]  # the lines above the column names (skip_rows=) are not part of the table
    if len(sample) == 65536 and len(lines) > 1:
        lines = lines[:-1]  # the sample ends in the middle of a line
    if not lines:
        return ","
    sniffed = True
    try:
        found = csv.Sniffer().sniff("\n".join(lines), delimiters=SEPARATORS).delimiter
    except csv.Error:
        sniffed = False
        # rows of different lengths, or very wide rows: the column names alone decide; the separator is the one
        # of the four that turns up most often in them (none of them: one column)
        header = lines[0]
        counts = {sep: header.count(sep) for sep in SEPARATORS}
        found = max(counts, key=counts.get) if max(counts.values()) else ","
    found = found if found in SEPARATORS else ","
    if sure is not None:
        sizes = {len(row) for row in csv.reader(lines, delimiter=found) if row}
        sure.append(sniffed and len(sizes) == 1 and sizes.pop() > 1)
    return found


def _start_of_compressed(source, compression) -> bytes:
    """The first 64 KB of the text in a .gz file (Python's gzip) or in the one file of a .zip (zipfile)."""
    import gzip
    import zipfile

    if isinstance(source, io.BytesIO):
        source = io.BytesIO(source.getvalue())
    if compression == "gzip":
        with gzip.open(source, "rb") as fh:
            return fh.read(65536)
    with zipfile.ZipFile(source) as archive:
        names = [n for n in archive.namelist() if not n.endswith("/")]
        if len(names) != 1:
            return b""
        with archive.open(names[0]) as fh:
            return fh.read(65536)


def _say_guess(label, sep) -> None:
    """One plain line when simplydata guessed the separator (none when separator= was given)."""
    if _guesses is not None:
        _guesses.append(sep)
        return
    print(f'Read "{label}" with {_SEPARATOR_WORDS[sep]} between the columns (guessed). '
          f"To be sure, give separator={_SEPARATOR_OPTION[sep]}.")


def _separator_for(source, kind, label, options) -> str:
    """separator= when given, a tab for .tsv files, otherwise the guess (said in one line)."""
    if options.get("separator"):
        return options["separator"]
    if kind == "tsv":
        return "\t"
    sure = []
    sep = _guess_separator(_rewind(source), options.get("encoding", "utf-8"), options.get("skip_rows", 0),
                           _compression(label), sure=sure)
    if sep == "," and sure and sure[0] and _is_csv_name(label):
        # a .csv file read with commas that fit every line: nothing was in doubt (pandas read_csv takes the comma
        # too), so only what was read is said (_read_one); the guess is said only when it could be wrong
        if _guesses is None:
            _SURE_COMMA.add(label)
    else:
        _say_guess(label, sep)
    return sep


_SURE_COMMA: set = set()  # files read with a comma that was not in doubt: _read_one says their size instead


def _is_csv_name(label) -> bool:
    return str(label).lower().endswith((".csv", ".csv.gz", ".csv.zip", ".csv.bz2", ".csv.xz"))


def _rewind(source):
    if isinstance(source, io.BytesIO):
        source.seek(0)
    return source


# ---------------------------------------------------------------- one file
def read_file(path, sheet=None, fast: bool = False, keep_fast: bool = False, options: dict | None = None):
    """Read a file, a folder of files, a file pattern such as "data/*.csv", or a web address.

    Big files use the fast engine; keep_fast=True keeps its Polars table.
    """
    options = options or {}
    text = str(path)
    if text.strip().lower() == CLIPBOARD and not Path(text).exists():  # what you copied, as pandas read_clipboard
        return _read_clipboard(options)
    if _is_web_address(text):
        return _read_web(text, sheet=sheet, fast=fast, keep_fast=keep_fast, options=options)
    path = Path(path)
    if path.is_dir() and _group_folders(path):  # batch 31: a folder of table.save(one_file_for_each=)
        return _read_group_folders(path, fast, keep_fast, options)
    if path.is_dir():
        return _read_many(_files_in_folder(path), sheet=sheet, fast=fast, keep_fast=keep_fast,
                          options=options, asked_for=text)
    if not path.exists() and _has_wildcards(text):
        return _read_many(_files_matching(text), sheet=sheet, fast=fast, keep_fast=keep_fast,
                          options=options, asked_for=text)
    if not path.exists():
        raise _missing_file_error(path)
    if options.get("one_row_per_line"):  # families for 100 %, batch 31 (T9): any text file, by lines
        return _read_lines(path, path.name, fast, keep_fast)
    kind = _kind_of(_file_suffix(path.name), path.name)
    return _read_one(path, kind, path.stat().st_size, path.name, sheet=sheet, fast=fast,
                     keep_fast=keep_fast, options=options)


def _read_one(source, kind, size, label, sheet=None, fast=False, keep_fast=False, options=None):
    """Read one file (a path, or the bytes of a downloaded file)."""
    options = options or {}
    if "column_names" in options and kind in ("csv", "tsv", "excel") and "fixed_widths" not in options:
        _check_column_names(source, kind, label, options)
    if "skip_lines_starting_with" in options and kind in ("csv", "tsv"):
        _check_note_mark(source, label, options)
    try:
        found = _read_one_file(source, kind, size, label, sheet, fast, keep_fast, options)
    except SimplydataError:
        raise
    except Exception:
        if "columns" in options:  # the parent's refusal of a missing column, said in words
            _check_columns_wanted(source, kind, label, options)
        raise
    if kind in ("csv", "tsv") and not _is_polars(found) and "fixed_widths" not in options:
        found = _one_value_more(found, source, kind, label, options)
    if kind in ("csv", "tsv"):
        found = _names_without_spaces(found, label)
        if "column_names" in options:
            _names_as_first_row_note(found, label)
        else:
            _number_names_note(found, label)
    if "read_as_text" in options:
        _check_read_as_text(found, options["read_as_text"], label)
    if "columns" in options:  # in the order given (pandas usecols= and Polars columns= keep the file's order)
        wanted = options["columns"]
        found = found.select(wanted) if _is_polars(found) else found[wanted]
    if label in _SURE_COMMA:
        _SURE_COMMA.discard(label)
        rows, columns = found.shape
        print(f'Read "{label}": {rows} row{"s" * (rows != 1)} and {columns} column{"s" * (columns != 1)}.')
    return found


def _one_value_more(found, source, kind, label, options):
    """A CSV whose lines have one value more than the line of names (pandas map, 2026-11-30). pandas reads the first
    value of each line as row labels, which simplydata tables do not keep, so a column would be lost or the values
    would move one column over without a word. Two cases are told apart from the lines of the file themselves
    (_ends_with_separator), never from the values pandas read:

    * every line of data ends with the separator (a comma after the last value): read again without row labels, as
      pandas read_csv(index_col=False) for such files, with a note;
    * otherwise the first value of each line is a row label, as R's write.table writes a table with its row names
      (the line of names is one name short): pandas reads them as row labels, and they are left out, with a note
      that says how to keep them as a column. The values stay under their own names."""
    if found.index.equals(pd.RangeIndex(len(found))) or "column_names" in options or "columns" in options:
        return found
    width = found.shape[1]
    names = [str(c) for c in found.columns]
    sep = options.get("separator") or ("\t" if kind == "tsv" else _guess_separator(
        _rewind(source), options.get("encoding", "utf-8"), options.get("skip_rows", 0), _compression(label)))
    if found.index.nlevels == 1 and _ends_with_separator(source, sep, label, options, width):
        extra = _pandas_text_options(options)
        if "encoding" in options:
            extra["encoding"] = options["encoding"]
        if _compression(label) is not None:
            extra["compression"] = _compression(label)
        engine = {} if len(sep) == 1 else {"engine": "python"}
        again = pd.read_csv(_rewind(source), sep=sep, index_col=False, **engine, **extra)
        print(f'Note: each line of "{label}" ends with "{sep}" after its last value, so the empty value at the end '
              "of each line was left out.")
        return again
    more = found.index.nlevels
    values = "one value" if more == 1 else f"{more} values"
    labels = "the first value" if more == 1 else f"the first {more} values"
    skip = options.get("skip_rows", 0) + 1
    every = [*(["row"] if more == 1 else [f"row{i}" for i in range(1, more + 1)]), *names]
    print(f'Note: each line of "{label}" has {values} more than its line of column names ({width} names, '
          f"{width + more} values), as R's write.table writes its row names: {labels} of each line "
          f"{'was' if more == 1 else 'were'} taken as row labels and left out, because simplydata tables keep no "
          "row labels (they number the rows 1, 2, 3 ...). To keep them as a column, give a name for every value:  "
          f'sdata.table("{label}", column_names=[{_quoted_names(every)}], skip_rows={skip})')
    return found.reset_index(drop=True)


def _raw_text(source, label, options) -> str | None:
    """The whole text of a CSV or TSV file (a path, the bytes of a download, a .gz or a .zip), or None."""
    data = _raw_bytes(source, label)
    try:
        return None if data is None else data.decode(options.get("encoding", "utf-8"))
    except (LookupError, UnicodeDecodeError, ValueError, TypeError):
        return None


def _raw_bytes(source, label) -> bytes | None:
    import gzip
    import zipfile

    try:
        compression = _compression(label)
        data = source.getvalue() if isinstance(source, io.BytesIO) else None
        if compression == "gzip":
            with gzip.open(io.BytesIO(data) if data is not None else source, "rb") as fh:
                data = fh.read()
        elif compression == "zip":
            with zipfile.ZipFile(io.BytesIO(data) if data is not None else source) as archive:
                inside = [n for n in archive.namelist() if not n.endswith("/")]
                if len(inside) != 1:
                    return None
                data = archive.read(inside[0])
        elif data is None:
            data = Path(source).read_bytes()
        return data
    except (OSError, LookupError, UnicodeDecodeError, ValueError, TypeError, zipfile.BadZipFile):
        return None


def _ends_with_separator(source, sep, label, options, width) -> bool:
    """True when every line of data of the file ends with the separator after its last value: the lines are read
    from the file itself as pandas reads them (skip_rows=, skip_lines_starting_with=, blank lines and values in
    double quotes, which may hold the separator or a line break), each holds one value more than the width names,
    and the last character of the line is the separator, outside quotes. Anything else, or a file that cannot be
    read here, gives False."""
    text = _raw_text(source, label, options)
    if text is None or len(sep) != 1:
        return False
    lines = text.splitlines()[options.get("skip_rows", 0) or 0:]
    mark = options.get("skip_lines_starting_with")
    last = [""]

    def kept():
        for line in lines:
            if not line.strip() or (mark and line.startswith(mark)):
                continue
            last[0] = line
            yield line

    rows = csv.reader(kept(), delimiter=sep, quotechar='"')
    try:
        next(rows)  # the line of names
        seen = 0
        for row in rows:
            if len(row) != width + 1 or row[-1] != "" or not last[0].endswith(sep):
                return False
            seen += 1
    except (csv.Error, StopIteration):
        return False
    return seen > 0


def _quoted_names(names) -> str:
    return ", ".join(f'"{name}"' for name in names)


def _number_names_note(found, label):
    """A file of numbers without a line of names (np.loadtxt's usual file): pandas, and so simplydata, takes the first
    line as the column names, so that line is not in the table. When every name is a number, say so and show how to
    keep it as a row (pandas read_csv(header=None, names=...)). Names that are all years (2020, 2021) are taken as
    names, with no note."""
    names = [str(c).strip() for c in found.columns]
    if not names:
        return
    if all(len(name) == 4 and name.isascii() and name.isdigit() and name[0] in "12" for name in names):
        return  # every name a year (2020, 2021): a wide table of years, names indeed
    for name in names:
        try:
            if not math.isfinite(float(name)):
                return
        except ValueError:
            return
    width = len(names)
    letters = [f'"{chr(97 + i)}"' for i in range(min(width, 3))]
    example = "[" + ", ".join(letters) + (", ..." if width > 3 else "") + "]"
    shown = ", ".join(names[:6]) + (" ..." if width > 6 else "")
    print(f'Note: every column name in "{label}" is a number ({shown}). If that first line is data, not names, it is '
          f"not in the table: read the file with column_names={example} (one name for each of the {width} columns) "
          "to keep it as the first row.")


def _names_without_spaces(found, label):
    """Column names with spaces at the start or end (a CSV written "a, b, c") lose them, with a note, so
    get_column("b") finds the column; nothing is changed when that would give two columns the same name."""
    names = [str(c) for c in found.columns]
    trimmed = [n.strip() for n in names]
    if trimmed == names or len(set(trimmed)) != len(trimmed) or not all(trimmed):
        return found
    changed = [f'"{n}" -> "{t}"' for n, t in zip(names, trimmed) if n != t]
    print(f'Note: some column names in "{label}" had spaces at their start or end, which were taken off: '
          + ", ".join(changed[:6]) + (" ..." if len(changed) > 6 else "") + ".")
    if _is_polars(found):
        return found.rename(dict(zip(found.columns, trimmed)))
    found = found.copy()
    found.columns = trimmed
    return found


def _looks_like_a_number(value) -> bool:
    try:
        float(str(value).strip().replace(",", "."))
        return True
    except ValueError:
        return False


def _names_as_first_row_note(found, label) -> None:
    """column_names= reads a file that has no line of names. When the file has one, its first row holds the old
    names as data: said (never changed) when the first row is all text and some column holds only numbers below."""
    if _is_polars(found) or len(found) < 2:
        return
    first = found.iloc[0].tolist()
    if not all(isinstance(v, str) and v.strip() and not _looks_like_a_number(v) for v in first):
        return
    rest = found.iloc[1:]
    if not any(rest[c].dropna().map(_looks_like_a_number).all() and rest[c].notna().any() for c in found.columns):
        return
    shown = ", ".join(str(v) for v in first[:6]) + (" ..." if len(first) > 6 else "")
    print(f'Note: the first row of "{label}" looks like column names ({shown}) and is kept as a row of data, '
          "because column_names= is for a file without a line of names. If the file has its own names, add "
          "skip_rows=1 to leave that line out, or leave out column_names= and rename the columns.")


def _header_of(source, kind, options, header="infer"):
    """The first lines of a file, read by pandas with the file's reading options (for the checks below)."""
    if kind == "excel":
        return pd.read_excel(_rewind(source), nrows=1, header=0 if header == "infer" else None,
                             skiprows=options.get("skip_rows"))
    if kind == "parquet":
        return pd.read_parquet(_rewind(source)).head(1)
    sep = options.get("separator") or ("\t" if kind == "tsv" else _guess_separator(
        _rewind(source), options.get("encoding", "utf-8"), options.get("skip_rows", 0)))
    return pd.read_csv(_rewind(source), sep=sep, nrows=1, header=header, skiprows=options.get("skip_rows"),
                       comment=options.get("skip_lines_starting_with"), encoding=options.get("encoding"),
                       engine=None if len(sep) == 1 else "python")


def _check_columns_wanted(source, kind, label, options) -> None:
    """Every column named in columns= must be in the file; the refusal names the file's columns."""
    try:
        names = (options["column_names"] if "column_names" in options
                 else [str(c) for c in _header_of(source, kind, options).columns])
    except Exception:  # noqa: BLE001 - the original error is raised instead
        return
    missing = [c for c in options["columns"] if c not in names]
    if missing:
        lines = [f'columns= names "{missing[0]}", but "{label}" has no column called that.']
        guess = suggest(missing[0], names, n=1)
        if guess:
            lines.append(f'Did you mean "{guess[0]}"?')
        lines.append("Its columns: " + ", ".join(names))
        raise SimplydataError("\n".join(lines))


def _check_column_names(source, kind, label, options) -> None:
    """column_names= gives one name for each column of the file (pandas would put extra columns in the row labels,
    Polars would keep the extra columns' own names)."""
    width = _header_of(source, kind, options, header=None).shape[1]
    given = len(options["column_names"])
    if given != width:
        raise SimplydataError(
            f'"{label}" has {width} column{"s" if width != 1 else ""}, but column_names= gives {given} '
            f'name{"s" if given != 1 else ""}. Give one name for each column, in order; to keep only some of them, '
            "add columns= with the ones you want.")


def _check_note_mark(source, label, options) -> None:
    """skip_lines_starting_with= skips whole lines. pandas comment= also cuts a line where the sign appears later in
    it, so a file in which it does is refused, with the line, rather than cut without a word."""
    mark = options["skip_lines_starting_with"]
    encoding = options.get("encoding", "utf-8")
    if isinstance(source, io.BytesIO):
        text = source.getvalue().decode(encoding, errors="ignore")
    else:
        with open(source, encoding=encoding, errors="ignore") as fh:
            text = fh.read()
    for number, line in enumerate(text.splitlines(), 1):
        if mark in line[1:] and not line.startswith(mark):
            raise SimplydataError(
                f'Line {number} of "{label}" has "{mark}" inside it, not at its start: {line.strip()[:60]!r}.\n'
                f'skip_lines_starting_with="{mark}" skips whole lines that start with it, and pandas would cut this '
                "line at the sign. Choose a sign that starts only the note lines.")
    _rewind(source)


def _check_read_as_text(found, names, label) -> None:
    """Every column named in read_as_text= must be in the file (pandas and Polars pass over a missing one)."""
    columns = [str(c) for c in found.columns]
    missing = [n for n in names if n not in columns]
    if not missing:
        return
    lines = [f'read_as_text= names "{missing[0]}", but "{label}" has no column called that.']
    guess = suggest(missing[0], columns, n=1)
    if guess:
        lines.append(f'Did you mean "{guess[0]}"?')
    lines.append("Its columns: " + ", ".join(columns))
    raise SimplydataError("\n".join(lines))


def _read_one_file(source, kind, size, label, sheet, fast, keep_fast, options):
    _check_options_fit(kind, options, label)
    if "fixed_widths" in options:  # columns at fixed places: pandas read_fwf (families for 100 %, batches 1-2)
        widths = options["fixed_widths"]
        if "separator" in options:
            raise SimplydataError("separator= reads values with a mark between them, and fixed_widths= reads columns "
                                  "that stand at fixed places: give one of them.")
        extra = {}
        if "column_names" in options:  # pandas read_fwf(header=None, names=)
            extra.update(header=None, names=options["column_names"])
        if "read_as_text" in options:  # pandas read_fwf(dtype={"sample_id": str})
            extra["dtype"] = {name: str for name in options["read_as_text"]}
        found = pd.read_fwf(_rewind(source), **({"colspecs": "infer"} if widths is True else {"widths": widths}),
                            skiprows=options.get("skip_rows"), encoding=options.get("encoding"),
                            na_values=options.get("empty_values"), decimal=options.get("decimal_mark", "."),
                            thousands=options.get("thousands_mark"), comment=options.get("skip_lines_starting_with"),
                            **extra)
        return pl_from(found) if keep_fast and fast else found

    asked = fast
    fast = asked or size > BIG_FILE_BYTES
    polars_can = ("thousands_mark" not in options and _compression(label) is None
                  and str(options.get("encoding", "utf-8")).lower().replace("_", "-") in ("utf-8", "utf8"))
    if fast and kind in ("csv", "tsv", "parquet") and polars_can:
        import polars as pl

        if not asked:
            print("This file is large, so simplydata is using its fast mode.")
        if kind == "parquet":  # Polars read_parquet(columns=[...])
            fast_table = pl.read_parquet(_rewind(source), columns=options.get("columns"))
        else:
            sep = _separator_for(source, kind, label, options)
            extra = {}
            if options.get("decimal_mark") == ",":
                extra["decimal_comma"] = True
            # a quoted "" is an empty cell, as pandas reads it (Polars would read it as empty text); pandas
            # na_values= adds the markers of empty_values= to that
            extra["null_values"] = [*options.get("empty_values", []), *PANDAS_EMPTY]
            if "skip_rows" in options:
                extra["skip_rows"] = options["skip_rows"]
            if "read_as_text" in options:  # Polars read_csv(schema_overrides={"sample_id": pl.String})
                extra["schema_overrides"] = {name: pl.String for name in options["read_as_text"]}
            if "column_names" in options:  # Polars read_csv(has_header=False, new_columns=[...])
                extra["has_header"] = False
                extra["new_columns"] = options["column_names"]
            elif "columns" in options:  # Polars read_csv(columns=[...])
                extra["columns"] = options["columns"]
            if "skip_lines_starting_with" in options:  # Polars read_csv(comment_prefix="#")
                extra["comment_prefix"] = options["skip_lines_starting_with"]
                if "skip_rows" in options:
                    # Polars skip_rows= counts the rows left after the note lines are taken out; pandas
                    # skiprows= counts the lines as they are in the file. Polars skip_lines= counts those too.
                    extra["skip_lines"] = extra.pop("skip_rows")
            try:
                try:
                    fast_table = pl.read_csv(_rewind(source), separator=sep, infer_schema_length=10000, **extra)
                except pl.exceptions.ComputeError as error:
                    if "infer_schema_length" not in str(error) or "more fields than defined" in str(error):
                        raise
                    # a decimal or a text after 10,000 whole numbers: the kinds are taken from the whole file
                    fast_table = pl.read_csv(_rewind(source), separator=sep, infer_schema_length=None, **extra)
            except Exception as error:  # noqa: BLE001 - pandas reads what Polars refuses, or says why not
                if "more fields than defined" not in str(error):
                    found = _offset_times_as_dates(_read_text(source, kind, label, {**options, "separator": sep}),
                                                   label, options)
                    return pl_from(found) if keep_fast else found
                # each line holds a value more than its line of names (a comma at every line end, or row labels as
                # R's write.table writes them): pandas reads the file, and _one_value_more tells the two apart
                found = _offset_times_as_dates(_read_text(source, kind, label, {**options, "separator": sep}),
                                               label, options)
                found = _one_value_more(found, source, kind, label, {**options, "separator": sep})
                return pl_from(found) if keep_fast else found
        # A blank line: pandas read_csv skips it (skip_blank_lines=True), Polars read_csv makes it a row of empty
        # cells, the same row as a line of empty fields (",,"), which both keep. Polars has no option to skip blank
        # lines and its result cannot tell the two apart, so a file with a row of only empty cells is read by
        # pandas instead (as for thousands_mark= above): one answer on both engines, nothing guessed.
        if kind == "parquet" or not fast_table.height or not fast_table.width or not fast_table.select(
                pl.all_horizontal(pl.all().is_null()).any()).item():
            if kind != "parquet":
                fast_table = _offset_times_as_dates(_pandas_names(fast_table), label, options)
                fast_table, too_big = _big_whole_numbers(fast_table)
                if too_big is not None and not keep_fast:  # pandas keeps such numbers as Python's own
                    return _offset_times_as_dates(_read_text(source, kind, label, {**options, "separator": sep}), label,
                                                  options)
                if too_big is not None:
                    raise SimplydataError(
                        f'"{too_big}" in {label} holds a whole number that a fast table cannot keep (they go up to about '
                        "1.8e19). Open the file without fast=True, or, when the numbers are names or IDs, keep them as "
                        f'text: sdata.table("{label}", fast=True, read_as_text=["{too_big}"]).')
                _spaced_numbers_note(fast_table, label, options)
            return fast_table if keep_fast else fast_table.to_pandas()
        options = {**options, "separator": sep}  # already guessed, and said

    if kind in ("csv", "tsv"):
        return _offset_times_as_dates(_read_text(source, kind, label, options), label, options)
    if kind == "excel":
        return _read_excel(source, label, sheet, options)
    if kind == "parquet":  # pandas read_parquet(columns=[...])
        return pd.read_parquet(_rewind(source), columns=options.get("columns"))
    if kind == "json":
        return _read_json(source, label)
    if kind == "html":
        return _read_html(source, label, options)
    if kind == "word":
        return _read_word(source, label, options)
    if kind == "spss":
        return _read_spss(source)
    if kind == "rds":  # R's own readRDS (simplydata[r])
        from .data.from_r import read_rds

        return read_rds(source, label)
    if kind in _MORE_KINDS:  # tables phase, batch 3 (P38)
        return _read_more(source, kind, label, options)
    return pd.read_stata(_rewind(source))


def _read_lines(source, label, fast, keep_fast):
    """sdata.table("run.log", one_row_per_line=True): each line of a text file is one row of one text column,
    "line", as written (Polars read_lines, on both engines; a pandas table gets it through to_pandas)."""
    import polars as pl

    try:
        found = pl.read_lines(_rewind(source) if not isinstance(source, Path) else str(source))  # Polars read_lines
    except Exception as error:  # noqa: BLE001 - the parent's refusal (a file that is not text), said in words
        raise SimplydataError(f'"{label}" could not be read one line at a time: {str(error).splitlines()[0]}. '
                              "one_row_per_line=True reads text files written as UTF-8.") from None
    print(f'Read {label} one line at a time: {found.height:,} rows in the column "line" (Polars read_lines).')
    return found if (fast and keep_fast) else found.to_pandas()


def _pandas_names(fast_table):
    """A repeated name (a, a) or no name in the first line, called as pandas read_csv calls it: a.1, Unnamed: 3."""
    names, taken = {}, set(fast_table.columns)
    for place, name in enumerate(fast_table.columns):
        repeated = re.fullmatch(r"(.*)_duplicated_(\d+)", name)
        if name == "" or (repeated and repeated[1] == ""):
            new = f"Unnamed: {place}"
        elif repeated and repeated[1] in taken:
            new = f"{repeated[1]}.{int(repeated[2]) + 1}"
        else:
            continue
        if new not in taken:
            names[name] = new
            taken.add(new)
    return fast_table.rename(names)


def pl_from(found):
    from .numbers._base import stop_if_too_big
    from .table._base import _to_polars

    try:
        return _to_polars(found)
    except OverflowError:  # pyarrow's words for a whole number that no fast column can hold
        for name in found.columns:
            stop_if_too_big(name, found[name], "Open the file without fast=True first. ")
        raise


def _big_whole_numbers(fast_table):
    """Polars reads whole numbers above 9.2e18 as Int128, which neither pandas, NumPy nor a file can take. Up to 1.8e19
    they become UInt64, the kind pandas read_csv gives them. Gives the table and the first column that stays too big."""
    import polars as pl

    for name in [c for c, kind in fast_table.schema.items() if kind == pl.Int128]:
        cells = fast_table[name]
        if cells.min() < 0 or cells.max() >= 2**64:
            return fast_table, name
        fast_table = fast_table.with_columns(cells.cast(pl.UInt64))
    return fast_table, None


def _spaced_numbers_note(fast_table, label, options) -> None:
    """Polars keeps " 12 " as text, where pandas read_csv reads a number: name such columns, and the word for them."""
    import polars as pl

    mark = re.escape(options.get("decimal_mark", "."))
    number = rf"^\s*[+-]?(\d+({mark}\d*)?|{mark}\d+)([eE][+-]?\d+)?\s*$"
    keep = options.get("read_as_text", ()) or ()
    found = [name for name, kind in fast_table.schema.items() if kind == pl.String and name not in keep
             and fast_table[name].null_count() < fast_table.height and fast_table[name].str.contains(number).all()]
    if found:
        names, ask = ", ".join(f'"{n}"' for n in found), f'"{found[0]}"' if len(found) == 1 else "[" + ", ".join(
            f'"{n}"' for n in found) + "]"
        print(f"Note: {names} in {label} {'holds' if len(found) == 1 else 'hold'} only numbers, but with spaces around them, so "
              f"the fast mode reads {'it' if len(found) == 1 else 'them'} as text. To make numbers of "
              f"{'it' if len(found) == 1 else 'them'}: table.turn_into_numbers({ask}).")


def _read_json(source, label, lines=False):
    """A .json file: pandas read_json, and pandas json_normalize when its rows hold objects inside objects
    ({"site": {"name": "N1", "depth": 30}} becomes the columns site.name and site.depth), so each cell holds one
    value (families for 100 %, batches 1-2)."""
    import json

    found = pd.read_json(_rewind(source), lines=lines, precise_float=True)  # every digit, as Python reads a number
    nested = [str(c) for c in found.columns if found[c].map(lambda v: isinstance(v, dict)).any()]
    if not nested:
        return found
    raw = _rewind(source)
    text = raw.getvalue().decode("utf-8") if isinstance(raw, io.BytesIO) else Path(raw).read_text(encoding="utf-8")
    rows = [json.loads(line) for line in text.splitlines() if line.strip()] if lines else json.loads(text)
    flat = pd.json_normalize(rows, sep=".")  # pandas json_normalize
    for name in flat.columns:  # dates, as pandas read_json finds them by the name (its keep_default_dates rule)
        last = str(name).split(".")[-1].lower()
        if (last.endswith(("_at", "_time")) or last.startswith("timestamp") or last in ("modified", "date",
                                                                                         "datetime")):
            try:
                flat[name] = pd.to_datetime(flat[name])
            except (ValueError, TypeError):
                pass
    names = ", ".join(f'"{c}"' for c in nested)
    print(f"Read {label}: {names} held values inside values, so each part became a column of its own "
          f"({', '.join(c for c in flat.columns if '.' in str(c))[:200]}), as pandas json_normalize does.")
    return flat


def _read_html(source, label, options):
    """The tables of a web page saved on this computer: pandas read_html (lxml); table_number= picks one."""
    try:
        import lxml  # noqa: F401 - pandas read_html needs it
    except ImportError:
        raise SimplydataError(f"Reading the tables of a web page needs lxml.\n{_FILES_HINT}") from None
    raw = _rewind(source)
    # the page's bytes, read here from this computer (or the bytes sdata.table already has): pandas read_html only
    # ever gets those bytes, never a web address, so it reaches nothing outside (tests/test_privacy.py); lxml reads
    # the page's own <meta charset>, and encoding= says it when the page does not
    data = raw.getvalue() if isinstance(raw, io.BytesIO) else Path(raw).read_bytes()
    try:
        tables = pd.read_html(io.BytesIO(data), flavor="lxml",  # pandas read_html, on the bytes themselves
                              encoding=options.get("encoding"))
    except ValueError:
        raise SimplydataError(f'"{label}" has no table in it (simplydata reads the <table> parts of a web page).'
                              ) from None
    number = options.get("table_number", 1)
    if number == "all":
        raise SimplydataError(f"The tables of a web page differ, so read them one at a time: "
                              f'sdata.table("{label}", table_number=2).')
    if number > len(tables):
        raise SimplydataError(f'"{label}" has {len(tables)} table{"" if len(tables) == 1 else "s"}, so '
                              f"table_number={number} is not there.\nFor example:  "
                              f'sdata.table("{label}", table_number={len(tables)})')
    if len(tables) > 1 and "table_number" not in options:
        print(f"{label} has {len(tables)} tables; this is the first. Use table_number=2 for the next one.")
    return tables[number - 1]


def _read_clipboard(options):
    """sdata.table("clipboard"): what you copied (from Excel, a web page or a text file), read by pandas
    read_clipboard. Nothing leaves this computer."""
    if options:
        names = ", ".join(f"{k}=" for k in options)
        raise SimplydataError(f'{names} are for files; sdata.table("clipboard") reads what you copied as it is.')
    try:
        found = pd.read_clipboard()  # pandas read_clipboard (tab or spaces between the values)
    except Exception as problem:  # noqa: BLE001 - no clipboard program (a server, a Linux without xclip)
        raise SimplydataError("simplydata could not read the clipboard on this computer "
                              f"({type(problem).__name__}). Paste what you copied into a file and read the "
                              "file.") from None
    print(f"Read the clipboard: {len(found)} rows and {len(found.columns)} columns.")
    texts = [c for c in found.columns if found[c].dtype == object or str(found[c].dtype) == "str"]
    if any(found[c].astype("string").str.startswith('"').fillna(False).any() for c in texts):
        print("Note: a cell starts with a quote mark, so a cell with a line break in it may have been split into two "
              "rows. Copy it without line breaks, or save it as a file and read the file.")
    return found


# ---------------------------------------------------------------- more file types (tables phase, batch 3, P38)
_MORE_KINDS = ("feather", "jsonl", "xml", "sas", "sqlite", "duckdb", "avro", "orc", "hdf5", "ods")

# A date and time written with its UTC offset, as table.save() writes a column with a time zone to CSV or TSV
# (2024-07-01 23:45:00-04:00; ISO 8601 with "T" and "Z" too)
_TIME_WITH_OFFSET = r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(\.\d{1,9})?(Z|[+-]\d{2}:\d{2})"


def _offset_times_as_dates(native, label, options):
    """Text columns whose every filled cell is a date and time with its UTC offset, read as times on the UTC clock.

    A CSV file has no place for a zone name, so table.save() writes such times with their offset, and one zone can
    have two offsets (summer time). pandas to_datetime(format="ISO8601", utc=True) reads them as the same moments on
    the UTC clock, on both engines (a Polars table gets that column from pandas). Columns named in read_as_text= stay
    text; other text, and dates written without an offset, are left as they are (turn_into_dates reads those).
    """
    polars = _is_polars(native)
    keep = set(options.get("read_as_text", ()) or ())
    found = []
    for name in native.columns:
        column = native[name]
        is_text = str(column.dtype) == "String" if polars else pd.api.types.is_string_dtype(column.dtype)
        if name in keep or not is_text:
            continue
        filled = column.drop_nulls() if polars else column.dropna()
        if not len(filled):
            continue
        if polars:
            every = filled.str.contains(f"^{_TIME_WITH_OFFSET}$").all()
        else:
            every = filled.astype(str).str.fullmatch(_TIME_WITH_OFFSET).all()
        if not every:
            continue
        times = pd.to_datetime(column.to_pandas() if polars else column, format="ISO8601", utc=True)
        times = times.dt.as_unit("us")
        if polars:
            import polars as pl

            native = native.with_columns(pl.from_pandas(times).alias(name))
        else:
            native = native.assign(**{name: times})
        found.append(name)
    if found:
        names = ", ".join(f'"{name}"' for name in found)
        print(f"Read {names} in {label} as times on the UTC clock: every cell is a date and time with its UTC "
              f'offset. To see them on another clock: table.change_time_zone_in("{found[0]}", to="Europe/Oslo").')
    return native


def _read_more(source, kind, label, options):
    """Feather, JSON lines, XML, SAS and database files, each read by pandas (or DuckDB) itself."""
    if kind == "feather":
        return pd.read_feather(_rewind(source))  # pandas read_feather
    if kind == "jsonl":  # pandas read_json(lines=True): one row per line (json_normalize for values inside values)
        return _read_json(source, label, lines=True)
    if kind == "xml":
        from xml.etree.ElementTree import ParseError

        try:
            return pd.read_xml(_rewind(source), parser="etree")  # pandas read_xml, with Python's own XML reader
        except ParseError as problem:
            raise SimplydataError(
                f'"{label}" is not a complete XML file ({problem}).\n'
                "Open it in a text editor and look at that line, or save it again from the program that made it.") from None
    if kind == "sas":
        return pd.read_sas(_rewind(source), format="sas7bdat", encoding="infer")  # pandas read_sas
    if kind == "avro":  # families for 100 %, batch 31 (T8)
        import polars as pl

        return pl.read_avro(_rewind(source)).to_pandas()  # Polars read_avro (pandas has no Avro reader)
    if kind == "orc":
        try:
            import pyarrow.orc  # noqa: F401 - pandas read_orc needs it; a few pyarrow builds leave it out
        except ImportError:
            raise SimplydataError(f'"{label}" is an ORC file, which needs the ORC part of pyarrow; the pyarrow '
                                  "installed here does not have it.") from None
        return pd.read_orc(_rewind(source))  # pandas read_orc
    if kind == "ods":  # owner's decision D3: Polars read_ods (fastexcel), on both engines
        try:
            import fastexcel  # noqa: F401 - Polars read_ods needs it
        except ImportError:
            raise SimplydataError(f'"{label}" is an OpenDocument spreadsheet, which needs fastexcel: '
                                  'pip install "simplydata[files]"') from None
        import polars as pl

        return pl.read_ods(_rewind(source)).to_pandas()  # Polars read_ods (the first sheet)
    if kind == "hdf5":
        return _read_hdf5(source, label, options.get("in_table"))
    if isinstance(source, io.BytesIO):
        raise SimplydataError(f'"{label}" is a database file. simplydata reads databases from this computer only: '
                              "download it, then read it by its file name.")
    if kind == "sqlite":
        return _read_sqlite(Path(source), label, options.get("table_name"))
    return _read_duckdb(Path(source), label, options.get("table_name"))


def _read_hdf5(source, label, wanted):
    """One table of an HDF5 file (pandas read_hdf, with PyTables): the one in_table= names, or the only one."""
    try:
        import tables  # noqa: F401 - pandas read_hdf needs PyTables
    except ImportError:
        raise SimplydataError(f'"{label}" is an HDF5 file, which needs PyTables: pip install "simplydata[files]"'
                              ) from None
    if isinstance(source, io.BytesIO):
        raise SimplydataError(f'"{label}" is an HDF5 file. simplydata reads HDF5 files from this computer only: '
                              "download it, then read it by its file name.")
    with pd.HDFStore(str(source), mode="r") as store:  # pandas HDFStore: the names of the tables inside
        names = [key.lstrip("/") for key in store.keys()]
    if not names:
        raise SimplydataError(f'"{label}" holds no table pandas can read.')
    if wanted is None and len(names) > 1:
        raise SimplydataError(f'"{label}" holds {len(names)} tables: {_list_some(names)}. Say which with in_table=.\n'
                              f'For example:  sdata.table("{label}", in_table="{names[0]}")')
    name = names[0] if wanted is None else wanted
    if name not in names:
        raise SimplydataError(f'"{label}" has no table called "{name}". It holds: {_list_some(names)}.')
    return pd.read_hdf(str(source), key=name)  # pandas read_hdf


def _which_table(names, wanted, label) -> str:
    """The database table to read: the one named by table_name=, or the only one there is."""
    example = f'sdata.table("{label}", table_name="{names[0] if names else "samples"}")'
    if not names:
        raise SimplydataError(f'"{label}" has no tables in it.')
    if wanted is None:
        if len(names) == 1:
            print(f'"{label}" holds one table, "{names[0]}"; reading it.')
            return names[0]
        raise SimplydataError(f'"{label}" holds {len(names)} tables: ' + ", ".join(f'"{n}"' for n in names)
                              + f".\nSay which one with table_name=, for example:  {example}")
    if wanted not in names:
        lines = [f'"{label}" has no table called "{wanted}".']
        guess = suggest(wanted, names, n=1)
        if guess:
            lines.append(f'Did you mean table_name="{guess[0]}"?')
        lines.append("Its tables: " + ", ".join(f'"{n}"' for n in names))
        raise SimplydataError("\n".join(lines))
    return wanted


def _read_sqlite(path, label, wanted):
    """One table of an SQLite file: Python's sqlite3 (read-only) and pandas read_sql_query."""
    import sqlite3

    from ._sql import quoted

    try:
        con = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    except sqlite3.Error as problem:
        raise SimplydataError(f'simplydata could not open "{label}" as an SQLite database ({problem}).') from None
    try:
        names = [row[0] for row in con.execute(
            "SELECT name FROM sqlite_master WHERE type IN ('table', 'view') AND name NOT LIKE 'sqlite_%' "
            "ORDER BY name")]
        name = _which_table(names, wanted, label)
        return pd.read_sql_query(f"SELECT * FROM {quoted(name)}", con)  # pandas read_sql_query
    except sqlite3.DatabaseError as problem:
        raise SimplydataError(f'"{label}" is not an SQLite database that simplydata can read ({problem}).') from None
    finally:
        con.close()


def _read_duckdb(path, label, wanted):
    """One table of a DuckDB file, opened read-only with no extensions and no other files (simplydata._sql)."""
    from . import _sql

    con = _sql.connect(f'Reading "{label}"', database=str(path), read_only=True)
    try:
        names = [row[0] for row in con.execute(
            "SELECT table_name FROM information_schema.tables WHERE table_schema = 'main' ORDER BY table_name"
        ).fetchall()]
        name = _which_table(names, wanted, label)
        return con.sql(f"SELECT * FROM {_sql.quoted(name)}").df()  # DuckDB con.sql(...).df()
    finally:
        con.close()


def _pandas_text_options(options: dict) -> dict:
    extra = {}
    if "decimal_mark" in options:
        extra["decimal"] = options["decimal_mark"]
    if "thousands_mark" in options:
        extra["thousands"] = options["thousands_mark"]
    if "empty_values" in options:
        extra["na_values"] = options["empty_values"]
    if "skip_rows" in options:
        extra["skiprows"] = options["skip_rows"]
    if "read_as_text" in options:  # pandas read_csv(dtype={"sample_id": str}); empty cells stay empty
        extra["dtype"] = {name: str for name in options["read_as_text"]}
    if "column_names" in options:  # pandas read_csv(header=None, names=[...])
        extra["header"] = None
        extra["names"] = options["column_names"]
    if "columns" in options:  # pandas read_csv(usecols=[...])
        extra["usecols"] = options["columns"]
    if "skip_lines_starting_with" in options:  # pandas read_csv(comment="#")
        extra["comment"] = options["skip_lines_starting_with"]
    return extra


def _long_numbers_note(found, label):
    """Whole numbers of 16 to 19 digits next to an empty cell: pandas keeps them as decimals and loses digits."""
    names = []
    for name in found.columns:
        column = found[name]
        if getattr(column.dtype, "kind", "") == "f" and column.isna().any():
            filled = column.dropna().to_numpy(dtype=float)
            size = np.abs(filled).max() if len(filled) else 0
            if 2**53 <= size < 2**64 and (filled == np.round(filled)).all():
                names.append(str(name))
    if names:
        listed = ", ".join(f'"{n}"' for n in names)
        print(f"Note: {listed} hold{'s' if len(names) == 1 else ''} whole numbers of more than 15 digits next to empty "
              "cells, and pandas then keeps only about 15 digits, so different IDs may have become the same. Read "
              f'them as text:  sdata.table("{label}", read_as_text=[{listed}])')


def _likely_encoding(source, label) -> str:
    """How a file that is not UTF-8 is probably saved: the two marks at the start of UTF-16; Windows' own cp1252 when
    it holds the bytes of the curly quotes and the euro sign, which latin-1 lacks; else latin-1, which reads any byte."""
    raw = _raw_bytes(source, label)
    if raw is None or raw[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return "latin-1" if raw is None else "utf-16"
    try:
        return "latin-1" if raw.decode("cp1252") == raw.decode("latin-1") else "cp1252"
    except UnicodeDecodeError:
        return "latin-1"


def _read_text(source, kind, label, options):
    extra = _pandas_text_options(options)
    if "encoding" in options:
        extra["encoding"] = options["encoding"]
    sep = _separator_for(source, kind, label, options)
    try:
        engine = {} if len(sep) == 1 else {"engine": "python"}
        if _compression(label) is not None:  # .csv.gz, .zip: pandas read_csv(compression=)
            extra["compression"] = _compression(label)
        found = pd.read_csv(_rewind(source), sep=sep, **engine, **extra)
        _long_numbers_note(found, label)
        return found
    except UnicodeDecodeError:
        raise SimplydataError(
            f'"{label}" is not saved as {options.get("encoding", "utf-8")} text.\n'
            "Tell simplydata how it is saved, for example:  "
            f'sdata.table("{label}", encoding="{_likely_encoding(source, label)}")\n'
            '"latin-1" or "cp1252" fits most files from older Excel on Windows, "utf-16" its "Unicode text" files. '
            "Look at the first rows afterwards: the letters should be right."
        ) from None
    except pd.errors.EmptyDataError:
        raise SimplydataError(f'"{label}" is empty: it has no column names and no rows.') from None
    except (pd.errors.ParserError, csv.Error) as problem:
        first_line = (str(problem).strip().splitlines() or [""])[0]
        raise SimplydataError(
            f'simplydata could not split "{label}" into columns ({first_line}).\n'
            "Tell it the character between the values, for example:  "
            f'sdata.table("{label}", separator=";")\n'
            "If there are notes above the column names, skip them:  "
            f'sdata.table("{label}", skip_rows=2)'
        ) from None
    except ValueError as problem:  # a .zip with more than one file in it
        if _compression(label) != "zip":
            raise
        raise SimplydataError(f'simplydata reads a .zip file that holds one CSV or TSV file; "{label}" could not be '
                              f"read that way ({str(problem).strip()}).\nUnzip it and read the files, for example "
                              'sdata.table("folder/*.csv").') from None


def _read_excel(source, label, sheet, options):
    """One sheet or all sheets; a file that is not an Excel file inside stops with advice (pandas: "you must specify an
    engine manually"; openpyxl: BadZipFile)."""
    from zipfile import BadZipFile

    try:
        return _read_sheets(source, label, sheet, options)
    except (ValueError, BadZipFile) as error:
        if isinstance(error, BadZipFile) or "Excel file format cannot be determined" in str(error):
            raise SimplydataError(
                f'"{label}" could not be opened as an Excel file. It may be damaged, locked with a password, or another '
                "kind of file whose name ends like an Excel file.\nOpen it in Excel and save it again as .xlsx without a "
                "password. If it is plain text, give its name the ending .csv.") from None
        raise


def _read_sheets(source, label, sheet, options):
    extra = _pandas_text_options(options)
    if sheet is None:
        return pd.read_excel(_rewind(source), **extra)
    if isinstance(sheet, str) and sheet.lower() == "all":
        sheets = pd.read_excel(_rewind(source), sheet_name=None, **extra)
        parts = []
        for name, frame in sheets.items():
            if len(frame.columns) == 0:
                print(f'Note: sheet "{name}" is empty, so it is left out.')
                continue
            parts.append((str(name), frame))
        if not parts:
            raise SimplydataError(f'Every sheet in "{label}" is empty.')
        return _stack(parts, column="sheet", what="sheet",
                      example=f'sdata.table("{label}", sheet="{parts[0][0]}")', keep_fast=False, file_label=label)
    try:
        return pd.read_excel(_rewind(source), sheet_name=sheet, **extra)
    except ValueError:
        with pd.ExcelFile(_rewind(source)) as book:  # closed at once: Windows keeps an open file locked
            sheets = book.sheet_names
        lines = [f'Sheet "{sheet}" not found in {label}.']
        guess = suggest(sheet, sheets, n=1)
        if guess:
            lines.append(f'Did you mean "{guess[0]}"?')
        lines.append("Sheets you have: " + ", ".join(sheets))
        lines.append('sheet="all" reads every sheet and stacks them.')
        raise SimplydataError("\n".join(lines)) from None


def _read_word(source, label, options):
    """The tables in a Word file (.docx). Needs python-docx (an optional extra)."""
    try:
        import docx
    except ImportError:
        raise SimplydataError(f"Reading Word files needs python-docx.\n{_FILES_HINT}") from None
    tables = docx.Document(_rewind(source)).tables
    if not tables:
        raise SimplydataError(f'"{label}" has no tables in it. simplydata reads the tables of a Word file.')
    number = options.get("table_number", 1)

    def as_frame(word_table):
        # The cells go through the CSV reader, so numbers, decimal marks and empty values
        # are understood exactly as in a CSV file.
        buffer = io.StringIO()
        writer = csv.writer(buffer, delimiter="\t")
        for row in word_table.rows:
            writer.writerow([cell.text.strip() for cell in row.cells])
        buffer.seek(0)
        return pd.read_csv(buffer, sep="\t", **_pandas_text_options(options))

    if number == "all":
        parts = [(i, as_frame(t)) for i, t in enumerate(tables, 1)]
        return _stack(parts, column="table", what="table",
                      example=f'sdata.table("{label}", table_number=1)', keep_fast=False)
    if number > len(tables):
        raise SimplydataError(
            f'"{label}" has {len(tables)} table{"s" if len(tables) != 1 else ""}, so there is no table {number}.\n'
            f'For example:  sdata.table("{label}", table_number={len(tables)})'
        )
    if len(tables) > 1 and "table_number" not in options:
        print(f'"{label}" has {len(tables)} tables; reading table 1. '
              'Use table_number=2 for the next one, or table_number="all" to stack them.')
    return as_frame(tables[number - 1])


def _read_spss(source):
    """An SPSS file (.sav). pandas reads it with pyreadstat (an optional extra)."""
    try:
        import pyreadstat  # noqa: F401
    except ImportError:
        raise SimplydataError(f"Reading SPSS files needs pyreadstat.\n{_FILES_HINT}") from None
    if isinstance(source, io.BytesIO):  # pyreadstat needs a real file
        with tempfile.TemporaryDirectory() as folder:
            temporary = Path(folder) / "download.sav"
            temporary.write_bytes(source.getvalue())
            return pd.read_spss(temporary)
    return pd.read_spss(source)


# ---------------------------------------------------------------- several files
def _has_wildcards(text: str) -> bool:
    return any(c in text for c in "*?[")


def _natural_key(path: Path):
    """Sort file2 before file10."""
    return [int(part) if part.isdigit() else part.lower() for part in re.split(r"(\d+)", str(path))]


def _readable(path: Path) -> bool:
    return path.is_file() and not path.name.startswith((".", "~$"))


def _list_some(names) -> str:
    names = sorted(names)
    return ", ".join(names[:15]) + (" ..." if len(names) > 15 else "")


# Read one at a time, never as part of a folder: an .rds file needs R, so a folder of CSV files with a stray .rds
# file does not suddenly need R too
_NOT_IN_FOLDERS = (".rds",)


def _in_a_folder(path: Path) -> bool:
    """A file that sdata.table("folder/") reads: readable, of a kind simplydata reads, and not an .rds file."""
    suffix = _file_suffix(path.name)
    return _readable(path) and suffix in _READERS and suffix not in _NOT_IN_FOLDERS


def _group_folders(folder: Path) -> list[Path]:
    """The files of a folder written by table.save(..., one_file_for_each="site"): no readable file at the top, and
    .parquet or .csv files inside folders named key=value (as Polars and Hive lay them out)."""
    if any(_in_a_folder(p) for p in folder.iterdir()):
        return []
    if not any(p.is_dir() and "=" in p.name for p in folder.iterdir()):
        return []
    found = [p for p in folder.rglob("*") if p.is_file() and p.suffix.lower() in (".parquet", ".csv")
             and all("=" in part for part in p.relative_to(folder).parts[:-1]) and len(p.relative_to(folder).parts) > 1]
    return sorted(found, key=lambda p: [_natural_key(Path(part)) for part in p.relative_to(folder).parts])


def _read_group_folders(folder: Path, fast, keep_fast, options):
    """sdata.table("by_site/") for a folder of group files: every file read by Polars (read_parquet / read_csv) and
    stacked in one table (Polars concat(how="diagonal_relaxed")); each file keeps every column, so nothing is taken
    from the folder names."""
    import polars as pl

    if options:
        raise SimplydataError(f"{', '.join(o + '=' for o in options)} cannot be used for a folder of group files.")
    files = _group_folders(folder)
    kinds = {p.suffix.lower() for p in files}
    if len(kinds) != 1:
        raise SimplydataError(f'The folder "{folder}" holds both Parquet and CSV group files; read each kind on its '
                              "own, such as sdata.table(\"by_site/site=N1/sales.csv\").")
    reader = pl.read_parquet if kinds == {".parquet"} else pl.read_csv  # Polars read_parquet / read_csv
    parts = [reader(p) for p in files]
    if reader is pl.read_csv:  # a CSV file does not say the kind of a column: every group's file is asked
        empty = [{c for c in part.columns if part[c].null_count() == part.height} for part in parts]
        text = {c for part, none in zip(parts, empty) for c in part.columns
                if part[c].dtype == pl.String and c not in none}
        parts = [pl.read_csv(p, schema_overrides={c: pl.String for c in part.columns if c in text})
                 .with_columns(pl.lit(None).alias(c) for c in none if c not in text)
                 for p, part, none in zip(files, parts, empty)]
    found = pl.concat(parts, how="diagonal_relaxed")
    print(f'Read {len(files)} group files of "{folder}" into one table ({found.height:,} rows), as '
          "table.save(one_file_for_each=) wrote them.")
    return found if (fast and keep_fast) else found.to_pandas()


def _files_in_folder(folder: Path) -> list[Path]:
    files = sorted((p for p in folder.iterdir() if _in_a_folder(p)), key=_natural_key)
    if not files:
        there = [p.name for p in folder.iterdir() if p.is_file()]
        lines = [f'The folder "{folder}" has no files simplydata can read.',
                 "It can read: " + ", ".join(sorted(_READERS))]
        lines.append("Files in the folder: " + _list_some(there) if there else "The folder is empty.")
        rds = sorted(name for name in there if _file_suffix(name) in _NOT_IN_FOLDERS)
        if rds:
            lines.append(f'An .rds file is read on its own, with R: sdata.table("{folder / rds[0]}")')
        raise SimplydataError("\n".join(lines))
    return files


def _files_matching(pattern: str) -> list[Path]:
    files = sorted((Path(p) for p in glob.glob(pattern, recursive=True) if _readable(Path(p))), key=_natural_key)
    if not files:
        folder = Path(pattern).parent
        while _has_wildcards(str(folder)):
            folder = folder.parent
        lines = [f'No files match "{pattern}".']
        if folder.is_dir():
            there = [p.name for p in folder.iterdir() if p.is_file()]
            lines.append(f'Files in "{folder}": ' + _list_some(there) if there else f'The folder "{folder}" is empty.')
        else:
            lines.append(f'The folder "{folder}" does not exist.')
            lines.append(f"simplydata is looking in: {Path('.').resolve()}")
        raise SimplydataError("\n".join(lines))
    return files


def _labels(files: list[Path]) -> list[str]:
    """Each file's name, with its folder only when needed to tell files apart."""
    full = [p.resolve() for p in files]
    common = Path(os.path.commonpath([p.parent for p in full]))
    return [p.relative_to(common).as_posix() for p in full]


def _read_many(files, sheet, fast, keep_fast, options, asked_for):
    global _guesses
    labels = _labels(files)
    parts = []
    _guesses = []
    try:
        for path, label in zip(files, labels):
            kind = _kind_of(_file_suffix(path.name), path.name)
            parts.append((label, _read_one(path, kind, path.stat().st_size, label, sheet=sheet, fast=fast,
                                           keep_fast=keep_fast, options=options)))
        mixed = _mixed_kinds(parts)
        if mixed:  # numbers in some files, text in others: read as text from the file, so 007 stays 007
            again = {**options, "read_as_text": [*options.get("read_as_text", []), *mixed]}
            for k, path in enumerate(files):
                kind = _kind_of(_file_suffix(path.name), path.name)
                if kind in ("csv", "tsv") and all(name in parts[k][1].columns for name in mixed):
                    with contextlib.redirect_stdout(io.StringIO()):  # what there is to say was said the first time
                        found = _read_one(path, kind, path.stat().st_size, labels[k], sheet=sheet, fast=fast,
                                          keep_fast=keep_fast, options=again)
                    parts[k] = (labels[k], found)
        guessed = sorted(set(_guesses), key=SEPARATORS.index)
    finally:
        _guesses = None
    if guessed:
        said = " or ".join(_SEPARATOR_WORDS[g] for g in guessed)
        print(f"Read the files with {said} between the columns (guessed). "
              f"To be sure, give separator={_SEPARATOR_OPTION[guessed[0]]}.")
    is_folder = Path(asked_for).is_dir()
    folder = Path(asked_for) if is_folder else files[0].parent
    example = f'sdata.table("{(files[0].parent / files[0].name).as_posix()}")'
    if is_folder:
        example += (", or pick files with a pattern, for example "
                    f'sdata.table("{folder.as_posix()}/*{files[0].suffix}")')
    return _stack(parts, column="file", what="file", example=example, keep_fast=keep_fast, said_mixed=mixed)


def _is_number_column(native, name):
    """True for numbers, False for text, None when the column is all empty."""
    column = native[name]
    if _is_polars(native):
        if column.null_count() == len(column):
            return None
        return column.dtype.is_numeric()
    if column.isna().all():
        return None
    return pd.api.types.is_numeric_dtype(column) and not pd.api.types.is_bool_dtype(column)


def _mixed_kinds(parts) -> list:
    """The columns with numbers in some parts and text in others."""
    names = [name for name in parts[0][1].columns if all(name in frame.columns for _, frame in parts)]
    return [name for name in names if len({_is_number_column(frame, name) for _, frame in parts} - {None}) > 1]


def _variable_name(sheet_name, taken):
    """A name to copy for a sheet: plain text cleaning only. Lowercase, anything but letters and digits becomes "_",
    and a name that starts with a digit (or is a Python keyword) gets "sheet_" in front; a repeat gets _2, _3 ..."""
    name = re.sub(r"_+", "_", re.sub(r"\W", "_", sheet_name.lower())).strip("_") or "sheet"
    if name[0].isdigit() or keyword.iskeyword(name):
        name = f"sheet_{name}"
    base, n = name, 2
    while name in taken:
        name, n = f"{base}_{n}", n + 1
    taken.add(name)
    return name


def _read_each_sheet(labels, file_label, shown=10):
    """Ready-to-copy lines that read each sheet on its own; past about ten sheets the rest are named only."""
    taken = set()
    names = [_variable_name(label, taken) for label in labels[:shown]]
    width = max(map(len, names))
    def quoted(text):  # Excel allows " in a sheet name; then the line uses Python's own quotes
        return repr(text) if '"' in text else f'"{text}"'

    lines = [f'  {name.ljust(width)} = sdata.table({quoted(file_label)}, sheet={quoted(label)})'
             for name, label in zip(names, labels)]
    if len(labels) > shown:
        lines.append("  and the same for the sheets " + ", ".join(f'"{label}"' for label in labels[shown:]))
    return lines


def _stack(parts, column, what, example, keep_fast, file_label=None, said_mixed=None):
    """Stack tables with the same columns, with a column saying where each row came from.

    parts is a list of (label, table); what is "file", "sheet" or "table". For sheets, file_label is the Excel file's
    name, and a refusal ends with a line to copy for each sheet.
    """
    def called(label):
        return {"file": f"{label}", "sheet": f'sheet "{label}"', "table": f"table {label}"}[what]

    first_label, first = parts[0]
    reference = list(first.columns)
    problems = []
    for label, frame in parts[1:]:
        names = list(frame.columns)
        problems += [f'  {called(label)} has no column "{n}"' for n in reference if n not in names]
        problems += [f'  {called(label)} has an extra column "{n}"' for n in names if n not in reference]
    if problems:
        shown = problems[:12] + ([f"  ... and {len(problems) - 12} more differences"] if len(problems) > 12 else [])
        if what == "sheet" and file_label is not None:
            raise SimplydataError(
                f'The sheets in "{file_label}" do not have the same columns, so they cannot be joined into one table:\n'
                + "\n".join(shown)
                + f"\nColumns in {called(first_label)}: " + ", ".join(map(str, reference))
                + "\nRead each sheet on its own:\n"
                + "\n".join(_read_each_sheet([label for label, _ in parts], file_label))
                + '\nOr make the columns match, and sheet="all" stacks them.'
            )
        raise SimplydataError(
            f"These {what}s do not all have the same columns, so simplydata cannot stack them:\n"
            + "\n".join(shown)
            + f"\nColumns in {called(first_label)}: " + ", ".join(map(str, reference))
            + f"\nMake the columns match, or read one {what} at a time, for example {example}."
        )

    from .table._base import whole_with_gaps

    name = column
    if name in reference:
        name = f"from_{column}"
        print(f'Your {what}s already have a column called "{column}", so the {what} names go in "{name}".')

    # A column with numbers in some parts and text in others becomes text everywhere.
    mixed = said_mixed if said_mixed is not None else _mixed_kinds(parts)

    if keep_fast and any(_is_polars(frame) for _, frame in parts):
        import polars as pl

        frames = []
        for label, frame in parts:
            if not _is_polars(frame):
                frame = pl.from_pandas(frame)
            if mixed:
                frame = frame.with_columns([pl.col(c).cast(pl.String) for c in mixed])
            frames.append(frame.select(reference).with_columns(pl.lit(label).alias(name)).select([name, *reference]))
        stacked = pl.concat(frames, how="vertical_relaxed")
    else:
        frames = []
        for label, frame in parts:
            frame = (frame.to_pandas() if _is_polars(frame) else frame)[reference].copy()
            for col in mixed:
                values = frame[col]
                if whole_with_gaps(values):  # 7, empty is 7.0 in pandas: the whole number again
                    values = values.astype("Int64")
                frame[col] = values.astype(object).where(values.isna(), values.astype(str)).where(values.notna(), None)
            frame.insert(0, name, label)
            frames.append(frame)
        stacked = pd.concat(frames, ignore_index=True)

    for col in mixed:
        print(f'Note: column "{col}" holds numbers in some {what}s and text in others, so it is kept as text.')
    print(f"Read {len(parts)} {what}{'s' if len(parts) != 1 else ''} and stacked them: {len(stacked)} rows. "
          f'The column "{name}" says which {what} each row came from.')
    return stacked


# ---------------------------------------------------------------- web addresses
def _is_web_address(text: str) -> bool:
    return text.lower().startswith(("http://", "https://"))


def _redirect_allowed(old_url: str, new_url: str) -> bool:
    """A web address may send you on to another http(s) address, never from https down to http (which would show
    the address, and any key in it, to everyone on the way) and never to ftp or a file."""
    old, new = urllib.parse.urlparse(old_url).scheme.lower(), urllib.parse.urlparse(new_url).scheme.lower()
    return new == "https" or (new == "http" and old == "http")


def _check_web_address(url: str) -> None:
    """Plain advice for a web address that Python could not open, before anything is asked for. An address with an @
    before the first / holds a user name or a password, which is never printed."""
    instead = 'Download the file yourself, then read it from your computer, for example sdata.table("data.csv").'
    try:
        parts = urllib.parse.urlparse(url)
        named = "@" in parts.netloc
        parts.port  # noqa: B018 - Python checks the number after the : only when it is asked for
    except ValueError:
        named = "@" in url
        if not named:
            raise SimplydataError(f"simplydata cannot read this web address:\n  {url}\nCheck the part between // and "
                                  f"the next / for a typing mistake.\n{instead}") from None
    if named:
        raise SimplydataError("This web address has a user name or a password in it (the part before the @), and "
                              f"simplydata does not log in to websites.\n{instead}")
    if any(sign.isspace() or ord(sign) < 32 or ord(sign) == 127 for sign in url):
        raise SimplydataError(f"This web address has a space in it:\n  {url}\nWrite %20 for each space, or copy the "
                              f"address again from your web browser.\n{instead}")


class _SafeRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        _check_web_address(newurl)  # first: the message below shows the address
        if not _redirect_allowed(req.full_url, newurl):
            raise SimplydataError(
                f"The web address sent simplydata on to another address that is not safe to follow:\n  {newurl}\n"
                "simplydata follows https addresses only (and http only from an http address). "
                "Download the file yourself and read it from your computer.")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def _download(url: str) -> bytes:
    """The file at a web address the user gave: one GET request with the address and the User-Agent
    "simplydata", nothing else of yours (privacy: README, SECURITY.md, tests/test_privacy.py)."""
    request = urllib.request.Request(url, headers={"User-Agent": "simplydata"})
    opener = urllib.request.build_opener(_SafeRedirect)
    try:
        with opener.open(request, timeout=WEB_TIMEOUT_SECONDS) as answer:
            return answer.read()
    except urllib.error.HTTPError as problem:
        meaning = {401: "a login is needed", 403: "not allowed", 404: "not found",
                   500: "the website had a problem"}.get(problem.code, "an error")
        raise SimplydataError(
            f"The web address answered {problem.code} ({meaning}):\n  {url}\n"
            "Check the address: open it in a web browser and see if the file downloads."
        ) from None
    except (urllib.error.URLError, OSError, ValueError) as problem:
        reason = getattr(problem, "reason", problem)
        raise SimplydataError(
            f"simplydata could not reach this web address ({reason}):\n  {url}\n"
            "Check that you are online and that the address is right.\n"
            'Or download the file and read it from your computer, for example sdata.table("data.csv").'
        ) from None


def _size_in_words(size: int) -> str:
    if size >= 1024 * 1024:
        return f"{size / (1024 * 1024):.1f} MB"
    if size >= 1024:
        return f"{size / 1024:.0f} KB"
    return f"{size} bytes"


def _read_web(url, sheet, fast, keep_fast, options):
    _check_web_address(url)
    parts = urllib.parse.urlparse(url)
    name = Path(urllib.parse.unquote(parts.path)).name or parts.netloc
    suffix = _file_suffix(name)
    if suffix not in _READERS:
        wanted = urllib.parse.parse_qs(parts.query).get("format", [""])[0].lower()  # such as ?format=csv
        suffix = "." + wanted if wanted and "." + wanted in _READERS else ""
    if not suffix:
        print("The web address does not say what kind of file it is, so simplydata reads it as CSV text.")
        suffix = ".csv"
    if _READERS[suffix] == "rds":  # R reads an .rds file where it is; it is never downloaded or copied
        raise SimplydataError(
            "simplydata reads .rds files only from your computer, not from a web address.\n"
            f'Download the file, then read it, for example sdata.table("{name}").')
    data = _download(url)
    print(f"Downloaded {name} ({_size_in_words(len(data))}).")
    return _read_one(io.BytesIO(data), _READERS[suffix], len(data), name, sheet=sheet, fast=fast,
                     keep_fast=keep_fast, options=options)


# ---------------------------------------------------------------- anything into a table
def _tables_as_columns(source: dict) -> dict:
    """{"date": a one-column table, ...}: the table's column is the column (a table loops as rows of dicts, so pandas
    would otherwise fill the cells with {'date': ...}). A table with several columns stops: it is not one column."""
    if not any(getattr(v, "_is_simplydata_table", False) for v in source.values()):
        return source
    out = {}
    for name, value in source.items():
        if getattr(value, "_is_simplydata_table", False):
            frame = load(value)
            if frame.shape[1] != 1:
                shown = ", ".join(f'"{c}"' for c in list(frame.columns)[:5])
                first = frame.columns[0] if frame.shape[1] else "column"
                raise SimplydataValueError(
                    f'The table given for column "{name}" has {frame.shape[1]} columns ({shown}), so it is not one '
                    f"column. Give one of its columns, for example:\n"
                    f'  sdata.table({{"{name}": that_table.get_column("{first}"), ...}})')
            value = frame.iloc[:, 0].reset_index(drop=True)
        out[name] = value
    return out


def load(source=None, sheet=None, fast: bool = False, options: dict | None = None) -> pd.DataFrame:
    """Turn anything a beginner might give us into a pandas table.

    options are the checked reading options from reading_options(...); they are for files only.
    """
    _check_reading_source(source, options)
    if source is None:
        return pd.DataFrame()
    if getattr(source, "_is_simplydata_table", False):
        frame = load(source._frame.to_native())
        # an ordered column holds every name of the calendar (weekday and month names, owner 2026-12-03): a chart
        # shows the names the table has, in that order (pandas remove_unused_categories, on a new frame)
        unused = {c: frame[c].cat.remove_unused_categories() for c in frame.columns
                  if isinstance(frame[c].dtype, pd.CategoricalDtype)
                  and len(frame[c].cat.categories) > frame[c].nunique(dropna=True)}
        return frame.assign(**unused) if unused else frame
    if _is_simplydata_numbers(source):
        return source._as_pandas(for_chart=True)
    if isinstance(source, (str, os.PathLike)):
        return read_file(source, sheet=sheet, fast=fast, options=options)
    if isinstance(source, pd.DataFrame):
        return source
    if isinstance(source, pd.Series):
        return source.to_frame()
    if _is_polars(source):
        return _polars_to_pandas(source)
    if isinstance(source, dict):
        source = _tables_as_columns(source)
        try:
            frame = pd.DataFrame(source)
        except ValueError:
            raise SimplydataValueError(
                "The lists in your table have different lengths.\n"
                + ", ".join(f"{k}: {len(v)}" for k, v in source.items() if hasattr(v, "__len__"))
            ) from None
        return _python_dates(frame)  # outside the try: only DataFrame's own ValueError means lengths
    if _is_records(source):
        found = _records(source, (options or {}).get("column_names"))
        if found is not None:
            return _python_dates(found)
    if isinstance(source, np.ndarray) and source.dtype.names:  # a NumPy record array: one column for each field
        return pd.DataFrame(source)
    if isinstance(source, (list, tuple, np.ndarray)):
        arr = np.asarray(source)
        if arr.ndim == 1:
            return pd.DataFrame({"value": arr})
        if arr.ndim == 2:
            return pd.DataFrame(arr)
    raise SimplydataTypeError(
        f"simplydata does not know how to use a {type(source).__name__}.\n"
        "Give it a file name, a table, or a list of numbers."
    )


def _python_dates(frame: pd.DataFrame) -> pd.DataFrame:
    """A column of Python dates (datetime.date) as pandas dates, as pandas reads dates from a file and as the
    fast engine (Polars) keeps them: otherwise pandas keeps them as a column of mixed things, and is_after= and
    is_before= could not compare them (Python merge, 2026-12-01)."""
    for name in frame.columns:
        column = frame[name]
        if column.dtype != object:
            continue
        present = column.dropna()
        if len(present) and all(isinstance(v, _dt.date) and not isinstance(v, _dt.datetime) for v in present):
            try:
                frame[name] = pd.to_datetime(column)
            except (ValueError, OverflowError):  # a date pandas cannot hold (year 1): the column stays as it is
                pass
        elif len(present) and all(isinstance(v, decimal.Decimal) for v in present):
            frame[name] = _decimal_column(column)
    return frame


def _decimal_column(column: pd.Series) -> pd.Series:
    """A column of Decimals (a database NUMERIC column) as numbers, so the number words work on it: whole numbers
    when every value is whole and fits NumPy's whole numbers, else decimals; NaN is an empty cell."""
    values = [None if v is None or (isinstance(v, decimal.Decimal) and not v.is_finite()) or v != v else v
              for v in column]
    present = [v for v in values if v is not None]
    if (len(present) == len(values) and all(v == v.to_integral_value() for v in present)
            and all(-2**63 <= int(v) < 2**63 for v in present)):
        return pd.Series([int(v) for v in present], index=column.index, dtype="int64")
    return pd.Series([float("nan") if v is None else float(v) for v in values], index=column.index, dtype="float64")


def _is_simplydata_numbers(obj) -> bool:
    """sdata.number_list(...) or sdata.number_grid(...)."""
    return bool(getattr(obj, "_is_simplydata_numbers", False) or getattr(obj, "_is_simplydata_grid", False))


def is_listlike(value) -> bool:
    return (isinstance(value, (list, tuple, np.ndarray, pd.Series, range)) or _is_polars(value)
            or bool(getattr(value, "_is_simplydata_numbers", False)))


def check_columns(data: pd.DataFrame, **roles) -> None:
    """Check at call time that every named column exists (friendly error if not)."""
    for value in roles.values():
        if isinstance(value, str) and len(data.columns) and value not in data.columns:
            raise column_error(value, data.columns)
        if isinstance(value, str) and not len(data.columns):
            raise column_error(value, data.columns)


def _no_list_of_column_names(data: pd.DataFrame, role, values):
    """y=["Jan", "Feb", "Mar"] where every value is a column name: never read as text values without a word
    (the silent wrong chart of the seaborn user guide map). draw_lines and draw_boxes take such a list as one line
    or box for each column before they get here; other chart types stop and say how."""
    if not isinstance(values, (list, tuple)) or not values or not len(data.columns):
        return
    if not all(isinstance(v, str) for v in values) or not all(v in data.columns for v in values):
        return
    shown = ", ".join(f'"{v}"' for v in values[:6]) + (" ..." if len(values) > 6 else "")
    first = ", ".join(f'"{v}"' for v in values[:3]) + (", ..." if len(values) > 3 else "")
    raise SimplydataError(
        f"{role}= lists column names ({shown}), not values.\n"
        "One line or box for each column: chart.draw_lines(x=..., y=[...]) or chart.draw_boxes(y=[...]).\n"
        "For this chart, first make one column of the values and one of the column names:\n"
        f'    long = table.gather_into_rows([{first}], names_to="column", values_to="value")\n'
        f'then draw from long with {role}="value" and colour="column".')


def _one_column_values(role, value):
    """A simplydata table of one column given as x=, y= ... (sdata.make_run_of_dates gives one) is the list of its
    values, as a pandas Series is to matplotlib (chains 100); a table of several columns says which to take."""
    if not getattr(value, "_is_simplydata_table", False):
        return value
    frame = value._frame
    columns = list(frame.columns)
    if len(columns) == 1:
        return frame[columns[0]].to_list()
    raise SimplydataError(
        f"{role}= got a table of {len(columns)} columns; give it one column's values, for example "
        f'{role}=table.get_column("{columns[0]}"), or the column\'s name when the chart is made from that table.')


def frame_for(data: pd.DataFrame, **roles):
    """Build the table a drawing step will use.

    Each role (x=, y=, colour=, ...) can be a column name, a list of values, or None.
    Lists become new columns named after the role. Returns (table, names) where
    names maps each role to the column to use (or None).
    """
    roles = {k: _one_column_values(k, v) for k, v in roles.items()}
    lists = {k: v for k, v in roles.items() if v is not None and is_listlike(v)}
    names = {}
    for role, values in lists.items():
        _no_list_of_column_names(data, role, values)
    if lists:
        lengths = {k: len(v) for k, v in lists.items()}
        if len(set(lengths.values())) > 1:
            raise SimplydataError(
                "Your lists have different lengths: "
                + ", ".join(f"{k} has {n}" for k, n in lengths.items())
            )
        n = next(iter(lengths.values()))
        if len(data.columns) and len(data) == n:
            table = data.copy()
        elif len(data.columns) and any(isinstance(v, str) for v in roles.values() if v is not None):
            raise SimplydataValueError(
                f"Your list has {n} values but your table has {len(data)} rows.\n"
                "Use column names, or lists of the same length as the table."
            )
        else:
            table = pd.DataFrame(index=range(n))
        for role, values in lists.items():
            if _is_polars(values):
                values = values.to_list()
            table[role] = list(values)
            names[role] = role
    else:
        table = data
    for role, value in roles.items():
        if role in names:
            continue
        if value is None:
            names[role] = None
        elif isinstance(value, str):
            if value not in table.columns:
                raise column_error(value, table.columns)
            names[role] = value
        else:
            raise SimplydataError(
                f"{role}= should be a column name or a list of values, not {value!r}."
            )
    return table, names


def load_native(source=None, sheet=None, fast: bool = False, options: dict | None = None):
    """Like load(), but Polars tables (and big files) stay in Polars. Used by tables."""
    _check_reading_source(source, options)
    if getattr(source, "_is_simplydata_table", False):
        return source._frame.to_native()
    if _is_simplydata_numbers(source):
        return source._as_pandas()
    if _is_polars(source):
        if hasattr(source, "collect"):  # LazyFrame
            source = source.collect()
        if not hasattr(source, "columns"):  # Series
            source = source.to_frame()
        return source
    if isinstance(source, (str, os.PathLike)):
        return read_file(source, sheet=sheet, fast=fast, keep_fast=True, options=options)
    return load(source, sheet=sheet, fast=fast, options=options)
