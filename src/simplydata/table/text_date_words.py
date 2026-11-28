"""Families for 100 %, batch 31 (approved by Manish 2026-11-28, T1-T15): pandas and Polars text, dates, files and JSON.

  fill_text_to_length_in         "7" becomes "7-------": text filled to a length at the start, the end or both ends
                                 (pandas str.pad, Polars str.pad_start / str.pad_end)
  turn_into_sentence_case        "the BIG fjord" becomes "The big fjord" (pandas str.capitalize)
  turn_into_standard_characters  one way of writing accented letters (pandas str.normalize, Polars str.normalize)
  change_part_of_date_in         sets one part of each date: the year, the month ... (Polars dt.replace)

and the helpers other words hand to this file: split_column(written_as="json") and record (struct) columns (Polars
str.json_decode and unnest), add_column_with_part_of_text(from_json_path=) (Polars str.json_path_match), parts of a
second and time differences counted in them (Polars dt.millisecond ..., dt.total_milliseconds ...), and the files of
table.save (.avro, .orc, .xml, colour_scale_on=, one_file_for_each=).

Every word passes straight through to pandas or Polars; the comment at each call names it. Where pandas and Polars
would give different answers, ONE parent library works on both engines (named at the call), so a pandas table and a
Polars table give one answer.
"""

from __future__ import annotations

import json
from pathlib import Path

import narwhals as nw

from .._errors import SimplydataError, choice_error, friendly
from .._typing import _Same

# fill_text_to_length_in(at=): the place of the filling, and the pandas str.pad(side=) of each
FILL_AT = {"start": "left", "end": "right", "both ends": "both"}
# turn_into_standard_characters(form=): the four Unicode normal forms (pandas str.normalize, Python unicodedata)
FORMS = {"NFC": "letters and accents joined where Unicode has one character for them (\"e\" + accent becomes \"é\")",
         "NFD": "letters and accents written apart (\"é\" becomes \"e\" + accent)",
         "NFKC": "as NFC, and look-alike characters made plain too (the ligature \"ﬁ\" becomes \"fi\", \"²\" "
                 "becomes \"2\")",
         "NFKD": "as NFD, and look-alike characters made plain too"}
# change_part_of_date_in(part=): the parts Polars dt.replace() sets, and their Polars keyword
DATE_PARTS_TO_SET = {"year": "year", "month": "month", "day": "day", "hour": "hour", "minute": "minute",
                     "second": "second", "microsecond": "microsecond"}
_TIME_PARTS_TO_SET = ("hour", "minute", "second", "microsecond")
# the smallest and largest value of each part (a value outside stops with a plain sentence)
_PART_RANGE = {"year": (1, 9999), "month": (1, 12), "day": (1, 31), "hour": (0, 23), "minute": (0, 59),
               "second": (0, 59), "microsecond": (0, 999_999)}
# add_column(by_subtracting=[end, start], counted_in=) below a second: the Polars dt.total_* of each unit
SUB_SECOND_UNITS = {"milliseconds": "total_milliseconds", "microseconds": "total_microseconds",
                    "nanoseconds": "total_nanoseconds"}
# add_column_with_part_of_date(part=) below a second: the Polars dt.* of each (the part within its second)
SUB_SECOND_PARTS = {"millisecond": ("millisecond", "0 to 999"), "microsecond": ("microsecond", "0 to 999,999"),
                    "nanosecond": ("nanosecond", "0 to 999,999,999")}
LIST_SEPARATOR = ";"  # a list inside JSON becomes text joined with this, as every_match=True joins its pieces


def _polars_of(frame, column):
    """The column as a Polars Series (Polars itself for a Polars table; pl.from_pandas for a pandas table)."""
    from .. import _zone_clock

    return _zone_clock.as_polars(frame, column)


def _back(frame, series, name=None):
    """A Polars Series as a column of this table's engine (the pandas row index kept), named name."""
    from .. import _zone_clock

    series = series.rename(name or series.name)
    if frame.implementation.is_polars():
        return nw.from_native(series, series_only=True)
    native = frame[frame.columns[0]].to_native() if frame.columns else None
    index = native.index if native is not None else None
    return nw.from_native(_zone_clock._back_to_pandas(series, index), series_only=True)


def _example(code: str, practice: str) -> str:
    return f'\nFor example:  {code}   (with sdata.get_example("{practice}"))'


class TextDateWords:
    """The table words of batch 31 (T1, T2, T3, T6)."""

    # ================================================================== T1: text filled to a length
    @friendly(others={"width": "to_length", "fillchar": "with_character", "fill_char": "with_character",
                      "side": "at"})
    def fill_text_to_length_in(self: _Same, column=None, to_length=None, at="end", with_character=" ") -> _Same:
        """Fill the text in a column up to a length with a character. table.fill_text_to_length_in("name", to_length=8)

        table.fill_text_to_length_in("name", to_length=8, at="end", with_character="-")   (with
        sdata.get_example("marks")): "Asha" becomes "Asha----". at= "end" (the default: the text stays at the
        left, as in a printed list), "start" (the text moves to the right, as numbers line up) or "both ends"
        (the text in the middle; when the filling cannot be split evenly, the extra character goes at the start).
        with_character= is one character (a space without it). A longer text is never cut, and an empty cell
        stays empty. As pandas str.pad(8, side="right", fillchar="-") and Polars str.pad_end(8, "-") (str.pad_start
        for at="start"); "both ends" is pandas str.pad(side="both") on both engines (Polars has no word for it).
        Zeros in front of numbers written as text: add_zeros_in_front_of keeps a minus sign in front.
        """
        step = "fill_text_to_length_in"
        example = _example(f'table.{step}("name", to_length=8, at="end", with_character="-")', "marks")
        if not isinstance(column, str):
            raise SimplydataError(f".{step}() needs the column name in quotes first." + example)
        self._need_columns(column)
        if isinstance(to_length, bool) or not isinstance(to_length, int) or to_length < 1:
            raise SimplydataError(f"to_length= is how many characters each value should have at least: a whole "
                                  f"number such as 8 (not {to_length!r})." + example)
        if at not in FILL_AT:
            raise choice_error(step, "at", at, list(FILL_AT))
        if not isinstance(with_character, str) or len(with_character) != 1:
            raise SimplydataError(f"with_character= is the one character that fills the text, such as \"-\" or "
                                  f"\"0\" (not {with_character!r})." + example)
        kind = self._kind_of(column)
        if kind != "text":
            hint = (f' Make it text first: table.turn_into_text("{column}"), then fill it.'
                    if kind in ("number", "date") else "")
            raise SimplydataError(f'.{step}() works on text, but "{column}" holds {kind} values.{hint}' + example)
        text = nw.col(column).cast(nw.String)
        length = text.str.len_chars()
        shorter = self._count(length < to_length)
        native = self._frame[column].to_native()
        if self._frame.implementation.is_polars() and at != "both ends":
            # Polars Expr.str.pad_end(8, "-") / str.pad_start(8, "-")
            import polars as pl

            pad = pl.col(column).cast(pl.String)
            pad = pad.str.pad_end(to_length, with_character) if at == "end" else pad.str.pad_start(to_length,
                                                                                                   with_character)
            filled = nw.from_native(pl.DataFrame({column: native}).select(pad)[column], series_only=True)
        else:
            # pandas Series.str.pad(8, side="right" | "left" | "both", fillchar="-"); on a Polars table for "both
            # ends" too (Polars has no centring word), so both engines give one answer
            plain = native.to_pandas() if self._frame.implementation.is_polars() else native
            padded = plain.astype("string").str.pad(to_length, side=FILL_AT[at], fillchar=with_character)
            values = padded.astype(object).where(plain.notna(), None).tolist()
            filled = nw.new_series(column, values, nw.String, backend=self._frame.implementation)
        frame = self._frame.with_columns(filled.alias(column))
        where = {"end": "at the end", "start": "at the start", "both ends": "at both ends"}[at]
        said = "a space" if with_character == " " else f'"{with_character}"'
        print(f'Filled "{column}" {where} with {said} so that each value has at least {to_length} characters: '
              f"{shorter} {'value' if shorter == 1 else 'values'} changed (longer text is never cut).")
        return self._change(f'fill "{column}" to length {to_length} ({where}, with {said})', frame)

    # ================================================================== T2: Sentence case
    @friendly
    def turn_into_sentence_case(self: _Same, column=None) -> _Same:
        """A capital for the first letter of each text only, the rest small. table.turn_into_sentence_case("name")

        table.turn_into_sentence_case("name")   (with sdata.get_example("marks"))
        "the BIG fjord" becomes "The big fjord": only the very first character of the whole text can become a
        capital (turn_into_title_case gives every word one). A text that starts with a space, a digit or a sign keeps
        it, and its letters all become small ("2nd TRY" becomes "2nd try"). As pandas str.capitalize() (Python's
        str.capitalize), on both engines: Polars has no word for it.
        """
        step = "turn_into_sentence_case"
        self._need_text(step, column, f'table.{step}("name")')
        native = self._frame[column].to_native()
        plain = native.to_pandas() if self._frame.implementation.is_polars() else native
        # pandas Series.str.capitalize(), on both engines (Polars has no capitalize)
        values = plain.astype("string").str.capitalize().astype(object).where(plain.notna(), None).tolist()
        changed = self._frame.with_columns(nw.new_series(column, values, nw.String,
                                                         backend=self._frame.implementation))
        example = next((f': "{old}" became "{new}"' for old, new in zip(plain.tolist(), values)
                        if old is not None and new is not None and old == old and old != new), "")
        print(f'Each text in "{column}" now starts with a capital letter, and the rest is in small letters{example}.')
        return self._change(f"turn {column} into sentence case", changed)

    # ================================================================== T3: one way of writing each character
    @friendly(others={"unicode_form": "form"})
    def turn_into_standard_characters(self: _Same, column=None, form="NFC") -> _Same:
        """Write accented letters one way, so "é" typed two ways matches. table.turn_into_standard_characters("name")

        table.turn_into_standard_characters("name")   (with sdata.get_example("marks"))
        An "é" can be stored as one character or as "e" followed by an accent; they look the same but do not
        match in a join, a count or keep_rows_where. form= "NFC" (the default, the form most systems store: one
        character where Unicode has one), "NFD" (letters and accents apart), "NFKC" (as NFC, and look-alike
        characters made plain too: the ligature "ﬁ" becomes "fi", "²" becomes "2") or "NFKD". As pandas
        str.normalize("NFC") (Python unicodedata), on both engines, so both give one answer (Polars
        str.normalize("NFC") gives the same for the characters of its own Unicode version).
        """
        step = "turn_into_standard_characters"
        self._need_text(step, column, f'table.{step}("name")')
        if form not in FORMS:
            raise choice_error(step, "form", form, list(FORMS))
        native = self._frame[column].to_native()
        plain = native.to_pandas() if self._frame.implementation.is_polars() else native
        # pandas Series.str.normalize(form) (Python unicodedata.normalize), on both engines
        values = plain.astype("string").str.normalize(form).astype(object).where(plain.notna(), None).tolist()
        before = plain.astype(object).where(plain.notna(), None).tolist()
        changed_count = sum(1 for old, new in zip(before, values) if old is not None and old != new)
        changed = self._frame.with_columns(nw.new_series(column, values, nw.String,
                                                         backend=self._frame.implementation))
        print(f'Each text in "{column}" is now written in the Unicode form {form} ({FORMS[form]}): '
              f"{changed_count} {'value' if changed_count == 1 else 'values'} changed.")
        return self._change(f"turn {column} into standard characters ({form})", changed)

    # ================================================================== T6: set one part of each date
    @friendly(others={"replace": "to"})
    def change_part_of_date_in(self: _Same, column=None, part=None, to=None) -> _Same:
        """Set one part of each date and keep the rest. table.change_part_of_date_in("date", part="year", to=2026)

        table.change_part_of_date_in("date", part="year", to=2026)   (with sdata.get_example("shop"))
        part= "year", "month", "day", "hour", "minute", "second" or "microsecond"; to= a whole number. Every other
        part of each date stays as it was (2025-03-14 10:30 becomes 2026-03-14 10:30). A date the new part makes
        impossible (31 April, or 29 February in a year that is not a leap year) stops with a sentence that names
        it, before anything changes; an empty cell stays empty. A column with a time zone keeps its zone, and the
        clock time is set on that zone's clock. As Polars dt.replace(year=2026), on both engines (pandas has it
        only for one Timestamp at a time: Timestamp.replace(year=2026)).
        """
        step = "change_part_of_date_in"
        example = _example(f'table.{step}("date", part="year", to=2026)', "shop")
        if not isinstance(column, str):
            raise SimplydataError(f".{step}() needs the date column in quotes first." + example)
        self._need_columns(column)
        if part is None:
            raise SimplydataError(f'.{step}() needs part=, the part of the date to set, such as part="year".'
                                  + example)
        if part not in DATE_PARTS_TO_SET:
            raise choice_error(step, "part", part, list(DATE_PARTS_TO_SET))
        low, high = _PART_RANGE[part]
        if isinstance(to, bool) or not isinstance(to, int) or not low <= to <= high:
            raise SimplydataError(f"to= is the new {part}: a whole number from {low:,} to {high:,} (not {to!r})."
                                  + example)
        kind = self._kind_of(column)
        if kind != "date":
            hint = (f' If it holds dates written as text, first write table.turn_into_dates("{column}").'
                    if kind in ("text", "number") else "")
            raise SimplydataError(f'"{column}" holds {kind} values, not dates.{hint}' + example)
        if part in _TIME_PARTS_TO_SET and self._frame.schema[column] == nw.Date:
            raise SimplydataError(f'"{column}" holds dates without a time of day, so it has no {part}s to set.')
        import polars as pl

        values = _polars_of(self._frame, column)
        try:
            # Polars Expr.dt.replace(year=2026): the other parts kept, on the column's own clock
            new = pl.DataFrame({column: values}).select(
                pl.col(column).dt.replace(**{DATE_PARTS_TO_SET[part]: to}))[column]
        except pl.exceptions.ComputeError as error:
            bad = str(error).splitlines()[0]
            raise SimplydataError(f"Setting the {part} of \"{column}\" to {to} would make a date that does not "
                                  f"exist ({bad.split('(', 1)[-1].rstrip(') supplied').strip() or bad}), such as 31 "
                                  "April or 29 February in a year that is not a leap year. Nothing was changed."
                                  ) from None
        frame = self._frame.with_columns(_back(self._frame, new, column).alias(column))
        changed = sum(1 for old, now in zip(values.to_list(), new.to_list()) if old is not None and old != now)
        print(f'The {part} of each date in "{column}" is now {to}, the other parts kept: {changed} '
              f"{'date' if changed == 1 else 'dates'} changed.")
        return self._change(f'change the {part} of "{column}" to {to}', frame)


# ====================================================================== T4: JSON text and record (struct) columns
def is_record_column(frame, column) -> bool:
    """A record (struct) column: a Polars Struct column, or a pandas column of dicts (as pandas reads a Parquet
    struct column)."""
    dtype = frame.schema[column]
    if dtype == nw.Struct:
        return True
    if dtype != nw.Object:
        return False
    filled = [v for v in frame[column].to_list() if v is not None]
    return bool(filled) and all(isinstance(v, dict) for v in filled)


def _flatten(struct, prefix=""):
    """The fields of a Polars struct Series, each as its own Series named "parent.child" for a struct inside a
    struct (as pandas json_normalize names them), a list as its values joined with ";" (Polars list.join)."""
    import polars as pl

    out = []
    for field in struct.struct.fields:
        values = struct.struct.field(field)
        name = f"{prefix}{field}"
        if isinstance(values.dtype, pl.Struct):
            out.extend(_flatten(values, prefix=name + "."))
        elif isinstance(values.dtype, (pl.List, pl.Array)):
            inner = values.dtype.inner
            if isinstance(inner, (pl.Struct, pl.List, pl.Array)):
                raise SimplydataError(f'The field "{name}" holds lists of records or lists of lists, which do not fit '
                                      "in one cell. Hand the column to Polars: table.as_polars(), then its "
                                      "struct and list words.")
            # Polars list.eval(cast to text) then list.join(";"): every value, joined as every_match=True joins them
            joined = values.list.eval(pl.element().cast(pl.String)).list.join(LIST_SEPARATOR)
            out.append(joined.rename(name))
        else:
            out.append(values.rename(name))
    return out


def split_record_column(table, column, written_as, into):
    """split_column(column, written_as="json"), or split_column(column) on a record column: one column per field.

    Polars Series.str.json_decode(infer_schema_length=None) reads every cell (on a pandas table too: pandas has no
    word that reads JSON in a column into columns with types; pandas json_normalize gives the same columns), then the
    struct's fields become columns (Polars unnest), a struct inside a struct as "parent.child" columns."""
    import polars as pl

    step = "split_column"
    frame = table._frame
    if written_as is not None and written_as != "json":
        raise choice_error(step, "written_as", written_as, ["json"])
    if into is not None:
        raise SimplydataError('into= names the columns of a split at a separator; a JSON or record column gives one '
                              'column for each field, named after it (rename them after with table.rename_columns).')
    native = frame[column].to_native()
    if written_as == "json":
        kind = table._kind(column)
        if kind != "text":
            raise SimplydataError(f'written_as="json" reads JSON text, but "{column}" holds {kind} values.')
        values = native if frame.implementation.is_polars() else pl.Series(column, native.astype(object).where(
            native.notna(), None).tolist(), dtype=pl.String)
        values = values.str.strip_chars()
        values = pl.Series(column, [None if v is None or v == "" else v for v in values.to_list()], dtype=pl.String)
        for row, text in enumerate(values.to_list(), 1):
            if text is None:
                continue
            try:
                found = json.loads(text)
            except ValueError as error:
                raise SimplydataError(f'Row {row} of "{column}" is not JSON text simplydata can read ({error}): '
                                      f"{text[:60]!r}.") from None
            if not isinstance(found, dict):
                raise SimplydataError(f'Row {row} of "{column}" is JSON, but not a record in {{ }} with named fields: '
                                      f"{text[:60]!r}. Each cell needs fields such as {{\"site\": \"N1\"}}.")
        if values.null_count() == len(values):
            raise SimplydataError(f'"{column}" has no JSON text to read: every cell is empty.')
        # Polars Series.str.json_decode(infer_schema_length=None): the types from every row
        struct = values.str.json_decode(infer_schema_length=None)
        how = "Polars str.json_decode, then unnest"
        what = "JSON text"
    else:
        struct = native if frame.implementation.is_polars() else pl.Series(column, native.tolist())
        how = "Polars unnest"
        what = "records"
    if not isinstance(struct.dtype, pl.Struct):
        raise SimplydataError(f'"{column}" holds no records with named fields to split.')
    parts = _flatten(struct)
    names = [p.name for p in parts]
    taken = [n for n in names if n in table._columns and n != column]
    if taken:
        raise SimplydataError(f"The table already has a column called {', '.join(taken)}, the name of a field in "
                              f'"{column}". Rename that column first: table.rename_column("{taken[0]}", '
                              f'"{taken[0]}_before").')
    frame = frame.with_columns([_back(frame, p).alias(p.name) for p in parts])
    position = table._columns.index(column)
    others = [c for c in table._columns if c != column]
    frame = frame.select([*others[:position], *names, *others[position:]])
    shown = ", ".join(names[:10]) + (f" ... ({len(names) - 10} more)" if len(names) > 10 else "")
    print(f'Split the {what} in "{column}" into one column for each field: {shown} ({how}). The column "{column}" '
          "is replaced by them; a field a row does not have is an empty cell"
          + (f', and a list is its values joined with "{LIST_SEPARATOR}".' if any(
              isinstance(struct.struct.field(f).dtype, pl.List) for f in struct.struct.fields) else "."))
    return table._change(f"split {column} ({what}) into {', '.join(names)}", frame)


# ====================================================================== T5: one value from JSON text
def json_path_column(table, name, from_column, path):
    """add_column_with_part_of_text(name, from_column=, from_json_path="site.name"): Polars str.json_path_match,
    on both engines (pandas has no JSON-path word)."""
    import polars as pl

    if not isinstance(path, str) or not path.strip() or path.strip() in ("$", "$."):
        raise SimplydataError('from_json_path= is the path to one value inside the JSON text, its field names joined '
                              'with dots, such as from_json_path="site.name" (or "$.site.name").')
    path = path.strip()
    full = path if path.startswith("$") else "$." + path
    values = _polars_of(table._frame, from_column).cast(pl.String)
    try:
        # Polars Series.str.json_path_match("$.site.name"): the first match as text, empty where there is none
        found = values.str.json_path_match(full).rename(name)
    except pl.exceptions.ComputeError as error:
        raise SimplydataError(f'A cell of "{from_column}" is not JSON text simplydata can read: '
                              f"{str(error).splitlines()[0]}") from None
    frame = table._frame.with_columns(_back(table._frame, found, name).alias(name))
    missing = int(found.null_count() - values.null_count())
    print(f'"{name}" is the value at {full} in the JSON text of "{from_column}", as text (turn_into_numbers("{name}") '
          f"makes numbers of it)" + (f"; {missing} {'cell has' if missing == 1 else 'cells have'} no such value and "
                                     f"{'is' if missing == 1 else 'are'} empty." if missing else "."))
    return table._finish(name, frame, f'add text part column "{name}" = {full} of {from_column}')


# ====================================================================== T7: parts of a second
def sub_second_part(table, name, from_column, part):
    """add_column_with_part_of_date(part="millisecond" | "microsecond" | "nanosecond"): Polars dt.millisecond() ...,
    the part within its second, on both engines (pandas dt.microsecond and dt.nanosecond count other things: pandas
    nanosecond is only the nanoseconds left after the microseconds)."""
    import polars as pl

    method, span = SUB_SECOND_PARTS[part]
    values = _polars_of(table._frame, from_column)
    # Polars Series.dt.millisecond() / dt.microsecond() / dt.nanosecond(), each the part within its second
    found = getattr(values.dt, method)().cast(pl.Int64).rename(name)
    frame = table._frame.with_columns(_back(table._frame, found, name).alias(name))
    print(f'"{name}" is the {part} of each time in "{from_column}", within its second ({span}; Polars '
          f"dt.{method}()).")
    return table._finish(name, frame, f'add date part column "{name}" = {part} of {from_column}')


def sub_second_difference(table, name, end, start, unit):
    """add_column(name, by_subtracting=[end, start], counted_in="milliseconds" ...): Polars (end -
    start).dt.total_milliseconds() ..., whole units counted towards zero, on both engines (whole numbers, with no
    rounding through decimal seconds)."""
    import polars as pl

    a, b = _polars_of(table._frame, end), _polars_of(table._frame, start)
    if a.dtype == pl.Date:
        a = a.cast(b.dtype if b.dtype != pl.Date else pl.Datetime("us"))
    if b.dtype == pl.Date:
        b = b.cast(a.dtype)
    try:
        # Polars Series.dt.total_milliseconds() / total_microseconds() / total_nanoseconds() of end - start
        found = getattr((a - b).dt, SUB_SECOND_UNITS[unit])().cast(pl.Int64).rename(name)
    except Exception as error:  # noqa: BLE001 - for example one column with a time zone and one without
        raise SimplydataError(f"The time between {end} and {start} could not be worked out: "
                              f"{str(error).splitlines()[0]}") from None
    frame = table._frame.with_columns(_back(table._frame, found, name).alias(name))
    print(f'"{name}" is the number of whole {unit} from {start} to {end} (negative when {end} is earlier).')
    return frame, f"{end} - {start} (whole {unit})"


# ====================================================================== T8, T11, T14: more files for table.save
def save_avro(frame, path):
    """table.save("out.avro"): Polars DataFrame.write_avro (a pandas table goes through pl.from_pandas)."""
    native = frame.to_native() if frame.implementation.is_polars() else frame.to_polars()
    native.write_avro(str(path))  # Polars write_avro


def save_orc(frame, path):
    """table.save("out.orc"): pandas DataFrame.to_orc (pyarrow's ORC writer)."""
    try:
        import pyarrow.orc  # noqa: F401 - pandas to_orc needs it; pyarrow builds for a few systems leave it out
    except ImportError:
        raise SimplydataError("ORC files need the ORC part of pyarrow, which the pyarrow installed here does not "
                              "have. Save as .parquet instead, a file type that keeps the same columns and types."
                              ) from None
    frame.to_pandas().to_orc(path, index=False)  # pandas to_orc


def save_xml(frame, path):
    """table.save("out.xml"): pandas DataFrame.to_xml(index=False, parser="etree") (Python's own XML writer, as
    sdata.table reads .xml with parser="etree")."""
    frame.to_pandas().to_xml(path, index=False, parser="etree")  # pandas to_xml


def colour_scale_html(table, path, columns):
    """table.save("report.html", colour_scale_on=["marks"]): pandas Styler.background_gradient(subset=[...]) and
    Styler.to_html(), with the row numbers hidden (Styler.hide(axis="index")) and one fixed name inside the page
    (Styler.set_uuid("simplydata"))."""
    if isinstance(columns, str):
        columns = [columns]
    if not isinstance(columns, (list, tuple)) or not columns or not all(isinstance(c, str) for c in columns):
        raise SimplydataError('colour_scale_on= is a list of the number columns to colour, such as '
                              'colour_scale_on=["marks", "hours"].')
    table._need_columns(*columns)
    not_numbers = [c for c in columns if table._kind_of(c) != "number"]
    if not_numbers:
        raise SimplydataError(f'colour_scale_on= colours cells by their numbers, but "{not_numbers[0]}" does not '
                              "hold numbers.")
    try:
        import jinja2  # noqa: F401 - pandas Styler needs it
    except ImportError:
        raise SimplydataError('A web-page table with coloured cells needs jinja2: pip install "simplydata[files]"'
                              ) from None
    styled = table._frame.to_pandas().style.background_gradient(subset=list(columns))  # pandas Styler, cmap "PuBu"
    # one fixed name inside the page (pandas Styler.set_uuid), so the same table gives the same file
    html = styled.set_uuid("simplydata").hide(axis="index").to_html()
    Path(path).write_text(html, encoding="utf-8")
    names = ", ".join(f'"{c}"' for c in columns)
    print(f"Saved {Path(path).name} as a web-page table; the cells of {names} are coloured by their value, light for "
          "small and dark for big, each column on its own scale (pandas Styler.background_gradient, the colours "
          '"PuBu").')


def save_one_file_for_each(table, path, keys):
    """table.save("by_site/", one_file_for_each="site"): one file for each group, in a folder for each value
    (site=N1/...), as Hive and Spark lay them out.

    Parquet in a folder ("by_site/"): Polars write_parquet(partition_by=). A file name ("by_site/sales.csv" or
    "by_site/sales.parquet"): Polars partition_by(as_dict=True), each group written with Polars write_csv or
    write_parquet under that name. Nothing is written outside the folder: each value is part of a folder name, with
    / and other signs written as %2F (urllib.parse.quote), as Polars writes them."""
    import polars as pl
    from urllib.parse import quote

    if isinstance(keys, str):
        keys = [keys]
    if not isinstance(keys, (list, tuple)) or not keys or not all(isinstance(k, str) for k in keys):
        raise SimplydataError('one_file_for_each= is the column whose groups get a file each, such as '
                              'one_file_for_each="site".')
    table._need_columns(*keys)
    text = str(path)
    target = Path(path)
    ending = target.suffix.lower()
    if ending not in ("", ".parquet", ".csv"):
        raise SimplydataError(f'one_file_for_each= writes Parquet files (a folder name such as "by_site/") or CSV '
                              f'files (a file name such as "by_site/sales.csv"), not .{ending.lstrip(".")} files.')
    folder = target if ending == "" else target.parent
    if str(folder) in ("", "."):
        raise SimplydataError('one_file_for_each= needs a folder for the files, such as "by_site/" or '
                              '"by_site/sales.csv".')
    native = table._frame.to_native() if table._frame.implementation.is_polars() else table._frame.to_polars()
    empty_keys = native.select(pl.any_horizontal([pl.col(k).is_null() for k in keys]).sum()).item()
    if empty_keys:
        raise SimplydataError(f"{empty_keys} {'row has' if empty_keys == 1 else 'rows have'} an empty cell in "
                              f"{', '.join(keys)}, so {'it belongs' if empty_keys == 1 else 'they belong'} to no "
                              "group. Fill or remove them first: table.fill_empty_cells_in(...) or "
                              "table.remove_rows_with_empty_cells_in(...).")
    folder.mkdir(parents=True, exist_ok=True)
    if ending == "":
        # Polars write_parquet(partition_by=[...]): a folder for each group (site=N1/00000000.parquet)
        native.write_parquet(str(folder), partition_by=list(keys))
        written = native.select(keys).unique().height
    else:
        root = folder.resolve()
        written = 0
        # Polars partition_by(as_dict=True) groups the rows; each group goes to Polars write_csv (write_parquet) in
        # a folder named as Polars names them
        for values, rows in native.partition_by(keys, as_dict=True, maintain_order=True).items():
            place = root.joinpath(*(f"{quote(k, safe='')}={quote(str(v), safe='')}" for k, v in zip(keys, values)))
            if root not in place.resolve().parents:
                raise SimplydataError(f"A value of {', '.join(keys)} would make a folder outside {text}; nothing "
                                      "more was written.")
            place.mkdir(parents=True, exist_ok=True)
            if ending == ".csv":
                rows.write_csv(place / target.name)  # Polars write_csv
            else:
                rows.write_parquet(place / target.name)  # Polars write_parquet
            written += 1
    kind = "CSV" if ending == ".csv" else "Parquet"
    print(f"Saved {written} {kind} {'file' if written == 1 else 'files'} in {folder}, one for each group of "
          f"{', '.join(keys)}, each in a folder named after its group ({keys[0]}=...), as Polars and Hive lay them "
          "out; each file keeps every column.")
