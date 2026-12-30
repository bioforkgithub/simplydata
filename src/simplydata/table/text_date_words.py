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
import re
from pathlib import Path

import narwhals as nw

from .._errors import SimplydataError, choice_error, friendly
from .._errors import SimplydataFileNotFoundError
from .._typing import _Same
from ._safe_save import _some, finished_file, why_not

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
    """More words of a table for text and dates."""

    # ================================================================== T1: text filled to a length
    @friendly(others={"width": "to_length", "fillchar": "with_character", "fill_char": "with_character",
                      "side": "at"})
    def fill_text_to_length_in(self: _Same, column=None, to_length=None, at="end", with_character=" ") -> _Same:
        """Fill the text in a column up to a length with a character. table.fill_text_to_length_in("name", to_length=8)

        table.fill_text_to_length_in("name", to_length=8, at="end", with_character="-")   (with
        sdata.get_example("marks")): "Asha" becomes "Asha----". at= "end" (the default: the text stays at the
        left, as in a printed list), "start" (the text moves to the right, as numbers line up) or "both ends"
        (the text in the middle; when the filling cannot be split evenly, the extra character goes where Python
        str.center places it).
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

        table = sdata.get_example("marks")
        table.turn_into_sentence_case("name")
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

        table = sdata.get_example("marks")
        table.turn_into_standard_characters("name")
        An "é" can be stored as one character or as "e" followed by an accent; they look the same but do not
        match in a join, a count or keep_rows_where. form= "NFC" (the default, the form most systems store: one
        character where Unicode has one), "NFD" (letters and accents apart), "NFKC" (as NFC, and look-alike
        characters made plain too: "ﬁ", the f and i joined in one character (U+FB01), becomes the two letters f and
        i, and "²" becomes "2") or "NFKD". As pandas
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
        """Set one part of each date and keep the rest. table.change_part_of_date_in("date", part="year", to=2027)

        table = sdata.get_example("shop")
        table.change_part_of_date_in("date", part="year", to=2027)
        part= "year", "month", "day", "hour", "minute", "second" or "microsecond"; to= a whole number. Every other
        part of each date stays as it was (2026-03-14 10:30 becomes 2027-03-14 10:30). A date the new part makes
        impossible (31 April, or 29 February in a year that is not a leap year) stops with a sentence that names
        it, before anything changes; an empty cell stays empty. A column with a time zone keeps its zone, and the
        clock time is set on that zone's clock. As Polars dt.replace(year=2027), on both engines (pandas has it
        only for one Timestamp at a time: Timestamp.replace(year=2027)).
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
        except pl.exceptions.PolarsError as error:
            bad = str(error).splitlines()[0]
            zone = getattr(values.dtype, "time_zone", None)
            if zone and ("non-existent" in bad or "ambiguous" in bad):
                raise SimplydataError(f'Setting the {part} of "{column}" to {to} would make a clock time that does '
                                      f"not exist, or happens twice, on the {zone} clock (the hour skipped or repeated "
                                      "when summer time starts or ends). Nothing was changed. Set the times on the "
                                      f'UTC clock first: table.change_time_zone_in("{column}", to="UTC").') from None
            if "date components" in bad.lower():
                raise SimplydataError(f'Setting the {part} of "{column}" to {to} would make a date that does not '
                                      "exist, such as 31 April or 29 February in a year that is not a leap year. "
                                      "Nothing was changed.") from None
            raise SimplydataError(f'The {part} of "{column}" could not be set to {to}. Nothing was changed.') from None
        if part == "microsecond" and isinstance(values.dtype, pl.Datetime) and values.dtype.time_unit == "ns":
            # Polars dt.replace(microsecond=) sets the nanoseconds below it to 0: they are kept, as for the other parts
            new = pl.DataFrame({"new": new, "old": values}).select(
                pl.col("new") + pl.duration(nanoseconds=pl.col("old").dt.nanosecond() % 1000))["new"]
        frame = self._frame.with_columns(_back(self._frame, new, column).alias(column))
        changed = sum(1 for old, now in zip(values.to_list(), new.to_list()) if old is not None and old != now)
        print(f'The {part} of each date in "{column}" is now {to}, the other parts kept: {changed} '
              f"{'date' if changed == 1 else 'dates'} changed.")
        return self._change(f'change the {part} of "{column}" to {to}', frame)

    # ================================================================== part C (owner's decision D2, 2026-11-28)
    def _text_by_pandas(self, step, column, change, what, said):
        """Change a text column with one pandas .str call on both engines (Polars has no word for these jobs, or
        one that differs); an empty cell stays empty."""
        self._need_text(step, column, f'table.{step}("name")')
        native = self._frame[column].to_native()
        plain = native.to_pandas() if self._frame.implementation.is_polars() else native
        values = change(plain.astype("string")).astype(object).where(plain.notna(), None).tolist()
        before = plain.astype(object).where(plain.notna(), None).tolist()
        count = sum(1 for old, new in zip(before, values) if old is not None and old != new)
        example = next((f': "{old}" became "{new}"' for old, new in zip(before, values)
                        if old is not None and old != new), "")
        changed = self._frame.with_columns(nw.new_series(column, values, nw.String,
                                                         backend=self._frame.implementation))
        print(f'{said}: {count} {"value" if count == 1 else "values"} changed{example}.')
        return self._change(what, changed)

    @friendly
    def turn_into_swapped_case(self: _Same, column=None) -> _Same:
        """Swap capital and small letters in a column: "aBc" becomes "AbC". table.turn_into_swapped_case("name")

        table = sdata.get_example("marks")
        table.turn_into_swapped_case("name")
        Each capital letter becomes small and each small letter a capital; anything that is not a letter stays. As
        pandas str.swapcase() (Python's str.swapcase), on both engines: Polars has no word for it.
        """
        step = "turn_into_swapped_case"
        # pandas Series.str.swapcase(), on both engines
        return self._text_by_pandas(step, column, lambda s: s.str.swapcase(), f"turn {column} into swapped case",
                                    f'Capital and small letters in "{column}" are swapped')

    @friendly
    def turn_into_backwards_text(self: _Same, column=None) -> _Same:
        """Write the text in a column backwards: "abc" becomes "cba". table.turn_into_backwards_text("name")

        table = sdata.get_example("marks")
        table.turn_into_backwards_text("name")
        Letter by letter from the end (a DNA sequence read from the other end, before its complement). An empty cell
        stays empty. As Polars str.reverse(), on both engines (pandas writes it as str[::-1]).
        """
        step = "turn_into_backwards_text"
        self._need_text(step, column, f'table.{step}("name")')
        values = _polars_of(self._frame, column)
        import polars as pl

        new = values.cast(pl.String).str.reverse()  # Polars Series.str.reverse()
        frame = self._frame.with_columns(_back(self._frame, new, column).alias(column))
        count = sum(1 for old, now in zip(values.to_list(), new.to_list()) if old is not None and old != now)
        print(f'The text in "{column}" is now written backwards: {count} {"value" if count == 1 else "values"} '
              "changed (Polars str.reverse).")
        return self._change(f"turn {column} into backwards text", frame)

    @friendly(others={"times": "how_many_times", "repeats": "how_many_times"})
    def repeat_text_in(self: _Same, column=None, how_many_times=None) -> _Same:
        """Repeat the text in each cell: "ab" 3 times becomes "ababab". table.repeat_text_in("name", how_many_times=3)

        table = sdata.get_example("marks")
        table.repeat_text_in("name", how_many_times=2)
        how_many_times= a whole number of 0 or more (0 gives empty text ""). As pandas str.repeat(2), on both
        engines: Polars has no word for it.
        """
        step = "repeat_text_in"
        if (isinstance(how_many_times, bool) or not isinstance(how_many_times, int) or how_many_times < 0):
            raise SimplydataError(f"how_many_times= is how often the text is written: a whole number of 0 or more, "
                                  f"such as 3 (not {how_many_times!r})." + _example(
                                      f'table.{step}("name", how_many_times=2)', "marks"))
        # pandas Series.str.repeat(n), on both engines
        return self._text_by_pandas(step, column, lambda s: s.str.repeat(how_many_times),
                                    f"repeat the text in {column} {how_many_times} times",
                                    f'The text in "{column}" is now written {how_many_times} '
                                    f'{"time" if how_many_times == 1 else "times"}')

    @friendly(others={"width": "line_length"})
    def break_text_into_lines_in(self: _Same, column=None, line_length=None) -> _Same:
        """Break text into lines of line_length= characters. table.break_text_into_lines_in("name", line_length=3)

        table = sdata.get_example("marks")
        table.break_text_into_lines_in("name", line_length=3)
        The text stays in its cell, with a line break ("\\n") put in between words so that no line is longer than
        line_length= characters; a word longer than that is cut, and spaces at a break are left out. As pandas
        str.wrap(40) (Python textwrap), on both engines: Polars has no word for it.
        """
        step = "break_text_into_lines_in"
        if isinstance(line_length, bool) or not isinstance(line_length, int) or line_length < 1:
            raise SimplydataError(f"line_length= is the most characters on one line: a whole number such as 40 (not "
                                  f"{line_length!r})." + _example(f'table.{step}("name", line_length=3)', "marks"))
        # pandas Series.str.wrap(line_length) (Python textwrap), on both engines
        return self._text_by_pandas(step, column, lambda s: s.str.wrap(line_length),
                                    f"break the text in {column} into lines of {line_length}",
                                    f'The text in "{column}" is broken into lines of at most {line_length} '
                                    "characters")


def yes_no_object_columns(frame, columns) -> list:
    """The columns of a pandas table held as objects whose filled cells are all True or False (pandas keeps True,
    False and empty cells that way; Polars keeps them as Boolean)."""
    out = []
    for column in columns:
        if frame.schema[column] != nw.Object:
            continue
        filled = [v for v in frame[column].to_list() if v is not None and v == v]
        if filled and all(isinstance(v, bool) or type(v).__name__ == "bool_" for v in filled):
            out.append(column)
    return out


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


_INT64 = (-(2 ** 63), 2 ** 63 - 1)  # the whole numbers a column can hold


def _strict_json(text, row, column):
    """One cell of JSON text, read by Python's json with three checks Polars does not make: a field named twice in
    one record, NaN or Infinity (not JSON), and a whole number too big for a column (beyond 64 bits)."""
    def pairs_once(pairs):
        names = [k for k, _ in pairs]
        twice = sorted({k for k in names if names.count(k) > 1})
        if twice:
            raise SimplydataError(f'Row {row} of "{column}" names the field "{twice[0]}" twice in one record, so it '
                                  "is not clear which value to keep. Fix the text first.")
        return dict(pairs)

    def no_constant(word):
        raise SimplydataError(f'Row {row} of "{column}" holds {word}, which is not JSON (JSON has no NaN or '
                              "Infinity); write null for an empty value.")

    def whole(text_number):
        number = int(text_number)
        if not _INT64[0] <= number <= _INT64[1]:
            raise SimplydataError(f'Row {row} of "{column}" holds the whole number {text_number}, too big for a '
                                  "column of whole numbers (64 bits). Write it in quotes to keep it as text.")
        return number

    try:
        return json.loads(text, object_pairs_hook=pairs_once, parse_constant=no_constant, parse_int=whole)
    except SimplydataError:
        raise
    except ValueError as error:
        raise SimplydataError(f'Row {row} of "{column}" is not JSON text simplydata can read ({error}): '
                              f"{text[:60]!r}.") from None


def _records_as_struct(values, column):
    """A pandas column of dicts as one Polars struct Series, the fields and their types read from every row (Polars
    from_dicts(infer_schema_length=None)), an empty cell kept empty."""
    import polars as pl

    filled = [v if isinstance(v, dict) else {} for v in values]
    kinds: dict = {}
    for record in filled:  # Polars would turn the numbers of a field that also holds text into text: refuse that
        for key, value in record.items():
            if value is not None and not isinstance(value, bool):
                kinds.setdefault(key, set()).add("text" if isinstance(value, str) else
                                                 "number" if isinstance(value, (int, float)) else "other")
    mixed = sorted(key for key, found in kinds.items() if {"text", "number"} <= found)
    if mixed:
        raise SimplydataError(f'The field "{mixed[0]}" of "{column}" holds numbers in some rows and text in others, '
                              "so it cannot be one column. Make them one kind first.")
    try:
        frame = pl.from_dicts(filled, infer_schema_length=None)
    except Exception as error:  # noqa: BLE001 - the parent's refusal (a field with two kinds of values), said in words
        raise SimplydataError(f'The records in "{column}" could not be read as one table: '
                              f"{str(error).splitlines()[0]}. A field that holds numbers in some rows and text in "
                              "others is the usual cause.") from None
    struct = frame.to_struct(column)
    both = pl.DataFrame({"record": struct, "empty": [not isinstance(v, dict) for v in values]})
    kept = pl.when(pl.col("empty")).then(None).otherwise(pl.col("record")).alias("record")
    return both.select(kept)["record"].rename(column)


def split_record_column(table, column, written_as, into, separator=None):
    """split_column(column, written_as="json"), or split_column(column) on a record column: one column per field.

    Polars Series.str.json_decode(infer_schema_length=None) reads every cell (on a pandas table too: pandas has no
    word that reads JSON in a column into columns with types; pandas json_normalize gives the same columns), then the
    struct's fields become columns (Polars unnest), a struct inside a struct as "parent.child" columns."""
    import polars as pl

    step = "split_column"
    frame = table._frame
    if written_as is not None and written_as != "json":
        raise choice_error(step, "written_as", written_as, ["json"])
    if into is not None or separator is not None:
        raise SimplydataError('into= and separator= are for a split at a separator; a JSON or record column gives '
                              'one column for each field, named after it (rename them after with '
                              'table.rename_columns).')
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
            found = _strict_json(text, row, column)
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
        struct = native if frame.implementation.is_polars() else _records_as_struct(native.tolist(), column)
        how = "Polars unnest"
        what = "records"
    if not isinstance(struct.dtype, pl.Struct) or not struct.struct.fields:
        raise SimplydataError(f'"{column}" holds no records with named fields to split (every record is empty, {{}}); '
                              "the column is kept as it is.")
    parts = _flatten(struct)
    names = [p.name for p in parts]
    twice = sorted({n for n in names if names.count(n) > 1})
    if twice:
        raise SimplydataError(f'Two fields of "{column}" would both give the column "{twice[0]}" (a field named with a '
                              "dot and a record inside a record). Rename one in the text first.")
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
    for row, text in enumerate(values.to_list(), 1):  # Polars gives an empty cell for text that is not JSON: say so
        if text is not None and text.strip():
            try:
                json.loads(text)
            except ValueError as error:
                raise SimplydataError(f'Row {row} of "{from_column}" is not JSON text simplydata can read ({error}): '
                                      f"{text[:60]!r}.") from None
    # Polars Series.str.json_path_match("$.site.name"): the first match as text, empty where there is none
    found = values.str.json_path_match(full).rename(name)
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
_XML_NAME = re.compile(r"^[A-Za-z_][A-Za-z0-9_.-]*$")  # an XML element name (and not starting with "xml")
_CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")  # characters XML 1.0 cannot hold


def _utc_without_zone(frame, file_kind):
    """Columns with a time zone, as UTC times without the zone name (the file kind has no place for it), with a note;
    Polars dt.convert_time_zone("UTC") then dt.replace_time_zone(None), on both engines."""
    import polars as pl

    native = frame.to_native() if frame.implementation.is_polars() else frame.to_polars()
    zoned = [name for name, kind in native.schema.items() if isinstance(kind, pl.Datetime) and kind.time_zone]
    if not zoned:
        return native
    names = ", ".join(f'"{name}"' for name in zoned)
    print(f"Note: {file_kind} keeps times on the UTC clock, so {names} {'is' if len(zoned) == 1 else 'are'} saved as "
          "UTC times without the zone name; sdata.table() reads them back on the UTC clock, and "
          f'table.change_time_zone_in("{zoned[0]}", to=...) puts them back on their own clock.')
    return native.with_columns([pl.col(name).dt.convert_time_zone("UTC").dt.replace_time_zone(None) for name in zoned])


def save_avro(frame, path):
    """table.save("out.avro"): Polars DataFrame.write_avro (a pandas table goes through pl.from_pandas); times with a
    time zone are saved as UTC times (Avro timestamps are UTC)."""
    native = _utc_without_zone(frame, "an Avro file")
    try:
        native.write_avro(str(path))  # Polars write_avro
    except Exception as error:  # noqa: BLE001 - the parent's refusal, said in words
        raise SimplydataError(f"The table could not be saved as Avro: {why_not(error, frame)}") from None


def save_orc(frame, path):
    """table.save("out.orc"): pandas DataFrame.to_orc (pyarrow's ORC writer). If pyarrow cannot write it (on Windows,
    pyarrow needs the IANA time zone text files for dates and times), a plain sentence says why."""
    try:
        import pyarrow.orc  # noqa: F401 - pandas to_orc needs it; pyarrow builds for a few systems leave it out
    except ImportError:
        raise SimplydataError("ORC files need the ORC part of pyarrow, which the pyarrow installed here does not "
                              "have. Save as .parquet instead, a file type that keeps the same columns and types."
                              ) from None
    try:
        frame.to_pandas().to_orc(path, index=False)  # pandas to_orc
    except Exception as error:  # noqa: BLE001 - pyarrow's refusal, said in words
        first = why_not(error, frame).rstrip(".")
        hint = (" pyarrow writes dates and times into ORC files with the IANA time zone database, which it cannot find "
                "on this computer (on Windows it needs those files in the Downloads folder; simplydata never "
                "downloads anything). Save as .parquet instead, which keeps dates and times."
                if "time zone" in first.lower() or "tzdata" in first.lower() or "timezone" in first.lower() else "")
        raise SimplydataError(f"The table could not be saved as ORC: {first}.{hint}") from None


def save_xml(frame, path):
    """table.save("out.xml"): pandas DataFrame.to_xml(index=False, parser="etree") (Python's own XML writer, as
    sdata.table reads .xml with parser="etree"). Column names must be XML element names and the text must hold no
    control characters; both are checked first, with a plain sentence."""
    bad = [str(name) for name in frame.columns
           if not _XML_NAME.match(str(name)) or str(name).lower().startswith("xml")]
    if bad:
        raise SimplydataError(f"XML needs column names that start with a letter or _ and hold only letters, digits, "
                              f"_ . and - (and do not start with \"xml\"): {', '.join(repr(b) for b in bad[:5])} "
                              "cannot be one. Rename them first, such as table.clean_column_names().")
    pandas_table = frame.to_pandas()
    for name in pandas_table.columns:
        column = pandas_table[name]
        if column.dtype == object or str(column.dtype).startswith(("string", "str")):
            text = column.dropna().astype(str)
            found = text[text.str.contains(_CONTROL)]
            if len(found):
                raise SimplydataError(f'"{name}" holds a control character that XML cannot store (in '
                                      f"{found.iloc[0]!r}). Remove it first with table.replace_text_in and "
                                      "matches_pattern=.")
    try:
        pandas_table.to_xml(path, index=False, parser="etree")  # pandas to_xml
    except Exception as error:  # noqa: BLE001 - the parent's refusal, said in words
        raise SimplydataError(f"The table could not be saved as XML: {why_not(error, frame)}") from None


def save_hdf5(frame, path, in_table):
    """table.save("store.h5", in_table="samples"): pandas DataFrame.to_hdf(key=, mode="a", format="table"), with
    PyTables; the other tables of the file are kept, a table of that name is replaced (said)."""
    try:
        import tables  # noqa: F401 - pandas to_hdf needs PyTables
    except ImportError:
        raise SimplydataError('HDF5 files need PyTables: pip install "simplydata[files]"') from None
    import pandas as pd

    name = "data" if in_table is None else in_table
    if not isinstance(name, str) or not name.strip():
        raise SimplydataError('in_table= is the name of the table inside the HDF5 file, in quotes, such as '
                              'in_table="samples".')
    target = Path(path)
    if target.parent and not target.parent.exists():
        raise SimplydataFileNotFoundError(f'The folder "{target.parent}" does not exist. Create it first.')
    there = []
    if target.exists():
        with pd.HDFStore(str(target), mode="r") as store:  # pandas HDFStore: the tables already inside
            there = [key.lstrip("/") for key in store.keys()]
    pandas_table = frame.to_pandas()
    text = [c for c in pandas_table.columns if str(pandas_table[c].dtype) in ("str", "string")]
    if text:  # PyTables stores text as Python objects
        pandas_table = pandas_table.astype({c: object for c in text})
    try:
        with finished_file(target, start_from_old=True) as new:  # HDF5 cannot take a write back: work on a copy
            pandas_table.to_hdf(str(new), key=name, mode="a", format="table")  # pandas to_hdf (PyTables)
    except (SimplydataError, OSError, MemoryError):
        raise
    except Exception as error:  # noqa: BLE001 - the parent's refusal, said in words
        raise SimplydataError(f"The table could not be saved in {target.name}: "
                              f"{why_not(error, frame)}") from None
    print(f'Saved the table as "{name}" in {target.name}' + (" (the table of that name before is replaced)."
                                                             if name in there else ".")
          + ("" if in_table is not None else ' Read it back with sdata.table("' + target.name + '").'))


def colour_scale_html(table, path, columns):
    """table.save("report.html", colour_scale_on=["marks"]): pandas Styler.background_gradient(subset=[...]) and
    Styler.to_html(), with the row numbers hidden (Styler.hide(axis="index")), one fixed name inside the page
    (Styler.set_uuid("simplydata")), every cell and column name written as text, never as HTML
    (Styler.format(escape="html"), format_index(escape="html", axis=1)), and empty cells left empty."""
    import warnings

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
    import numpy as np

    pandas_table = table._frame.to_pandas()
    endless = int(sum(np.isinf(pandas_table[c].astype(float)).sum() for c in columns))
    with warnings.catch_warnings():  # inf has no place on a colour scale: such a cell is left white, said below
        warnings.simplefilter("ignore", RuntimeWarning)
        # pandas Styler: the colours "PuBu"; cells and names as text (escape="html"), empty cells as ""
        styled = (pandas_table.style.background_gradient(subset=list(columns))
                  .format(escape="html", na_rep="").format_index(escape="html", axis=1))
        # one fixed name inside the page (pandas Styler.set_uuid), so the same table gives the same file
        html = styled.set_uuid("simplydata").hide(axis="index").to_html()
    Path(path).write_text(f'<meta charset="utf-8">\n{html}', encoding="utf-8")  # so Åse is read as Åse
    names = ", ".join(f'"{c}"' for c in columns)
    print(f"Saved {Path(path).name} as a web-page table; the cells of {names} are coloured by their value, light for "
          "small and dark for big, each column on its own scale (pandas Styler.background_gradient, the colours "
          '"PuBu").' + (f" {endless} infinite {'value has' if endless == 1 else 'values have'} no colour."
                        if endless else ""))


# Windows refuses these as a file or folder name, with or without an ending
_DEVICE_NAMES = {"con", "prn", "aux", "nul", *(f"com{i}" for i in range(10)), *(f"lpt{i}" for i in range(10))}


_PLAIN_NAME_CHARACTERS = frozenset("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_.~")


def _part_name(text: str) -> str:
    """One part of a group folder name, written so that every computer keeps it as it is: every character other than
    A-Z, a-z, 0-9 and - _ . ~ as its UTF-8 bytes in % codes (/ \\ : as %2F ...; the same as percent-encoding with
    nothing kept, without importing a web module), and a dot or space at the end, a name of only dots and a
    Windows device name (CON, NUL ...) written with % codes too."""
    part = "".join(ch if ch in _PLAIN_NAME_CHARACTERS else "".join(f"%{byte:02X}" for byte in ch.encode("utf-8"))
                   for ch in text)
    if part.endswith("."):  # a space is written as %20 already
        part = part[:-1] + "%2E"
    if part.strip(".") == "" and part:
        part = part.replace(".", "%2E")
    if part.split(".", 1)[0].lower() in _DEVICE_NAMES:
        part = "%" + format(ord(part[0]), "02X") + part[1:]
    return part


def save_one_file_for_each(table, path, keys):
    """table.save("by_site/", one_file_for_each="site"): one file for each group, in a folder for each value
    (site=N1/...), as Hive and Spark lay them out.

    Polars partition_by(as_dict=True) groups the rows, and each group is written by Polars write_parquet (as
    write_parquet(partition_by=) names it, 00000000.parquet) or, under a file name such as "by_site/sales.csv",
    by Polars write_csv / write_parquet under that name. Before anything is written: the folder must be new or empty,
    and the group folder names must all differ on every computer (Windows and macOS do not tell N1 from n1, and
    Windows drops a dot or space at the end), so no group can overwrite another. Each value is written with % codes
    for / \\ : and the other signs (urllib.parse.quote), so nothing is written outside the folder. If writing stops
    half way, every file and folder written is removed again."""
    import shutil

    import polars as pl

    if isinstance(keys, str):
        keys = [keys]
    if not isinstance(keys, (list, tuple)) or not keys or not all(isinstance(k, str) for k in keys):
        raise SimplydataError('one_file_for_each= is the column whose groups get a file each, such as '
                              'one_file_for_each="site".')
    table._need_columns(*keys)
    target = Path(path)
    ending = target.suffix.lower()
    if ending not in ("", ".parquet", ".csv"):
        raise SimplydataError(f'one_file_for_each= writes Parquet files (a folder name such as "by_site/") or CSV '
                              f'files (a file name such as "by_site/sales.csv"), not .{ending.lstrip(".")} files.')
    folder = target if ending == "" else target.parent
    if str(folder) in ("", "."):
        raise SimplydataError('one_file_for_each= needs a folder for the files, such as "by_site/" or '
                              '"by_site/sales.csv".')
    if folder.exists() and not folder.is_dir():
        raise SimplydataError(f'"{folder}" is a file, not a folder. Give a new folder name, such as "{folder.stem}_by_'
                              f'{keys[0]}/".')
    if folder.is_dir() and any(folder.iterdir()):
        raise SimplydataError(f'The folder "{folder}" is not empty. one_file_for_each= writes into a new or empty '
                              "folder only, so groups from an earlier save cannot mix with these: give a new folder "
                              "name, or empty that folder first.")
    native = table._frame.to_native() if table._frame.implementation.is_polars() else table._frame.to_polars()
    empty_keys = native.select(pl.any_horizontal([pl.col(k).is_null() for k in keys]).sum()).item()
    if empty_keys:
        raise SimplydataError(f"{empty_keys} {'row has' if empty_keys == 1 else 'rows have'} an empty cell in "
                              f"{', '.join(keys)}, so {'it belongs' if empty_keys == 1 else 'they belong'} to no "
                              "group. Fill or remove them first: table.fill_empty_cells_in(...) or "
                              "table.remove_rows_with_empty_cells_in(...).")
    # Polars DataFrame.partition_by(as_dict=True): the rows of each group, in the order of first appearance
    groups = native.partition_by(keys, as_dict=True, maintain_order=True)
    places = {}
    for values in groups:
        parts = tuple(f"{_part_name(k)}={_part_name(str(v))}" for k, v in zip(keys, values))
        same = tuple(part.casefold() for part in parts)
        if same in places:
            first = ", ".join(str(v) for v in places[same][1])
            raise SimplydataError(f"The groups {first!r} and {', '.join(str(v) for v in values)!r} of "
                                  f"{', '.join(keys)} would get folders that Windows and macOS count as the same "
                                  "name (capitals do not count there), so one would overwrite the other. Nothing was "
                                  "written. Make the values differ by more than capitals first, such as "
                                  f'table.turn_into_lowercase("{keys[0]}").')
        places[same] = (parts, values)
    name = "00000000.parquet" if ending == "" else target.name
    made_folder = not folder.exists()
    root = folder.resolve() if folder.exists() else None
    written = []
    try:
        folder.mkdir(parents=True, exist_ok=True)
        root = folder.resolve()
        for parts, values in places.values():
            place = root.joinpath(*parts)
            if root not in place.resolve().parents:
                raise SimplydataError(f"A value of {', '.join(keys)} would make a folder outside {folder}.")
            place.mkdir(parents=True, exist_ok=True)
            rows = groups[values]
            if ending == ".csv":
                rows.write_csv(place / name)  # Polars write_csv
            else:
                rows.write_parquet(place / name)  # Polars write_parquet
            written.append(place / name)
    except Exception as error:
        # every file and folder this save made is removed again, so no half-written folder is read back later
        if made_folder:
            shutil.rmtree(folder, ignore_errors=True)
        else:
            for child in list(folder.iterdir()):
                shutil.rmtree(child, ignore_errors=True) if child.is_dir() else child.unlink(missing_ok=True)
        if isinstance(error, SimplydataError):
            raise SimplydataError(f"{error} Nothing was kept: the files written before it were removed.") from None
        raise SimplydataError(f"Saving one file for each group stopped ({str(error).splitlines()[0]}); nothing was "
                              "kept: the files written before it were removed.") from None
    kind = "CSV" if ending == ".csv" else "Parquet"
    count = len(written)
    print(f"Saved {count} {kind} {'file' if count == 1 else 'files'} in {folder}, one for each group of "
          f"{', '.join(keys)}, each in a folder named after its group ({keys[0]}=...), as Polars and Hive lay them "
          f'out; each file keeps every column. sdata.table("{folder}/") reads them back as one table.')
    if ending == ".csv":
        codes = [c for c in native.columns if native[c].dtype == pl.String and native[c].drop_nulls().len()
                 and native[c].drop_nulls().str.contains(r"^0\d+$").any()]
        if codes:
            print(f'Note: a CSV file does not say that {_some(codes)} is text, so codes such as 007 may '
                  'come back as the number 7. Parquet files keep them: give the folder name alone, such as '
                  f'table.save("{folder}/", one_file_for_each="{keys[0]}").')
