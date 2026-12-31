"""Friendly error messages.

simplydata never shows a beginner a confusing library error if it can help it.
Every message says what went wrong, guesses what was meant, and shows what is available.
"""

from __future__ import annotations

import contextlib
import decimal
import difflib
import functools
import inspect
import io
import os
import re
import sys
import threading
from collections.abc import ItemsView, Iterator, KeysView, ValuesView
from typing import Any, Callable, TypeVar, overload

ISSUES_URL = "https://github.com/bioforkgithub/simplydata/issues"

# Words people may type in either spelling. Left side is accepted, right side is used.
SPELLINGS = {
    "color": "colour",
    "colors": "colours",
    "gray": "grey",
    "labeled": "labelled",
}
# Words people may type in either spelling at the start of an option name (neighbors_alike_in_order_of=)
FIRST_WORD_SPELLINGS = {
    "neighbors": "neighbours",
}


class SimplydataError(Exception):
    """A problem explained in plain English."""

    def __str__(self) -> str:  # examples in the message are said as code that runs when copied (see below)
        # BaseException's own text: KeyError's str() would put the message in quotes (SimplydataKeyError below)
        return copyable_examples(BaseException.__str__(self))


class MissingWordError(SimplydataError, AttributeError):
    """Raised when someone asks for a step simplydata does not have.

    It is also an AttributeError so that Python tools such as hasattr() keep working.
    """


# Python merge (Manish, 2026-12-01: "If you know Python, you know simplydata"): each friendly stop is also the
# built-in exception a Python programmer would catch, as MissingWordError is an AttributeError. `except
# SimplydataError` keeps catching all of them.
class SimplydataKeyError(SimplydataError, KeyError):
    """A name that is not there, such as a missing column or example: also a KeyError, as dict["missing"]."""


class SimplydataFileNotFoundError(SimplydataError, FileNotFoundError):
    """A file that is not there, or a folder to save into that is not there: also a FileNotFoundError, as open()."""


class SimplydataPermissionError(SimplydataError, PermissionError):
    """A file or folder that may not be written now; also a PermissionError, so except PermissionError works too."""


class SimplydataIndexError(SimplydataError, IndexError):
    """A position that is not there (row 999 of 54 rows): also an IndexError, as a list's [999]."""


class SimplydataValueError(SimplydataError, ValueError):
    """A value of the right kind that does not fit (a bad formula, rows of different lengths, a name already
    used): also a ValueError, as float("abc")."""


class SimplydataTypeError(SimplydataError, TypeError):
    """A value of the wrong kind, or an option the word does not have: also a TypeError, as Python's own for a
    wrong argument."""


class SimplydataAttributeError(SimplydataError, AttributeError):
    """Setting a word with = (table.x = 5): also an AttributeError, as for an attribute that cannot be set."""


class PickingError(SimplydataTypeError):
    """table[...], numbers[...], grid[...] and loops that cannot be given: a friendly error that is still the
    TypeError Python tools expect (here, not in table/_base.py, so that numbers and grids give the same one)."""


def suggest(word: str, options, n: int = 3, cutoff: float = 0.6) -> list[str]:
    """Return the closest matches to `word` among `options`."""
    return difflib.get_close_matches(str(word), [str(o) for o in options], n=n, cutoff=cutoff)


# the measures a result column can be named after ("marks average" from find_summary_of(show=...))
_MEASURE_WORDS = ("average", "median", "total", "count", "smallest", "biggest", "standard deviation", "percentile",
                  "range", "variance", "share", "mean", "sum")


# ---------------------------------------------------------------- copyable examples in messages
# Approved by Manish 2026-11-30 (real-chains replay: 40 rows met examples that could not be copied): a message's
# example that names its practice table, 'table.word(...)   (with sdata.get_example("marks"))' or
# 'with sdata.get_example("marks"): table.word(...)', is said as two lines of code that run as they are:
#     table = sdata.get_example("marks")
#     table.word(...)
# (a chart example starts with chart = sdata.chart(sdata.get_example("marks"))). The help pages (docstrings) are
# written in that two-line form in the source (approved by Manish 2026-11-30); messages are changed when shown.
_CODE_START = re.compile(r"(?:\b\w+ = )?\b(?:table|chart)\.\w+\(")
_SUFFIX = re.compile(r'[ \t]*\((?:all )?with sdata\.get_example\("(\w+)"\)([^()]*)\)')
_PREFIX = re.compile(r'(?:(?P<lead>[Ff]or example|[Ee]xample)[,:]?[ \t]*)?with sdata\.get_example\("(?P<name>\w+)"\)'
                     r'[ \t]*[:;][ \t]*(?=(?:\w+ = )?(?:table|chart)\.)')


def _maker(name: str, code: str) -> str:
    """The line that makes the example's table (or chart)."""
    if re.match(r"(?:\w+ = )?chart\.", code):
        return f'chart = sdata.chart(sdata.get_example("{name}"))'
    return f'table = sdata.get_example("{name}")'


def raw_message(error) -> str:
    """A message as it was written (str() of a simplydata error makes its examples copyable), for code that looks
    for a known help text inside it."""
    return error.args[0] if error.args and isinstance(error.args[0], str) else str(error)


def copyable_examples(text: str) -> str:
    """A message with its examples written as code that runs when copied (see above)."""
    if "with sdata.get_example(" not in text:
        return text
    lines = text.split("\n")
    out: list[str] = []
    for line in lines:
        found = _PREFIX.search(line)
        while found is not None:  # 'For example, with sdata.get_example("marks"): table.word(...)'
            before, rest = line[:found.start()], line[found.end():]
            lead = found.group("lead")
            indent = re.match(r"[ \t]*", line).group(0)
            rest = re.sub(r"\)\.$", ")", rest)  # the sentence's full stop is not part of the code
            if lead or before.strip():
                head = (before + (lead + ":" if lead else "")).rstrip()
                out.append(head)
                indent = indent + "  "
            out.append(indent + _maker(found.group("name"), rest))
            line = indent + rest
            found = _PREFIX.search(line)
        found = _SUFFIX.search(line)
        if found is None:
            out.append(line)
            continue
        name, extra = found.group(1), found.group(2).strip(" ,;")
        comment = f"   # {extra}" if extra else ""
        plain = line[:found.start()] + comment + line[found.end():]
        start = _CODE_START.search(line[:found.start()])
        if start is not None:
            before, code = plain[:start.start()], re.sub(r"\)\.$", ")", plain[start.start():])
            if re.search(r"[Ee]xample$", before.rstrip()):
                before = before.rstrip() + ":"
            if before.strip():
                out += [before.rstrip(), "  " + _maker(name, code), "  " + code]
            else:
                out += [before + _maker(name, code), before + code]
            continue
        for back in range(len(out) - 1, max(-1, len(out) - 5), -1):  # the code began on a line above
            above = _CODE_START.search(out[back])
            if above is not None:
                before, code = out[back][:above.start()], out[back][above.start():]
                if before.strip():
                    out[back:back + 1] = [before.rstrip(), "  " + _maker(name, code), "  " + code]
                else:
                    out[back:back + 1] = [before + _maker(name, code), out[back]]
                out.append(plain)
                break
        else:
            out.append(line[:found.start()] + f' (each example starts from table = sdata.get_example("{name}"))'
                       + line[found.end():])
    return "\n".join(part.rstrip() if part.strip() else part for part in out)


def column_error(name, columns) -> SimplydataKeyError:
    cols = [str(c) for c in columns]
    lines = [f'Column "{name}" not found.']
    # a result table that names its columns after a measure ("average of marks 95 % CI low", "marks average"):
    # point to the columns that hold the values of "marks" (chain sweep 2026-11-30, cause 1)
    holding = [c for c in cols if isinstance(name, str) and name and c != name
               and (re.fullmatch(rf".+ of {re.escape(name)}( \d.*)?", c)
                    or (c.startswith(f"{name} ") and c[len(name) + 1:].startswith(_MEASURE_WORDS)))]
    # the same name written with other capitals, spaces or underscores ("nmds 1" for NMDS1) is the first guess
    plain = re.sub(r"[\s_]", "", str(name)).lower()
    guess = [c for c in cols if re.sub(r"[\s_]", "", c).lower() == plain][:1] or suggest(name, cols, n=1)
    measure = re.fullmatch(r"(average|median|total|biggest value|smallest value|standard deviation|percentile) of (.+)",
                           name) if isinstance(name, str) else None
    kept_name = measure.group(2) if measure and measure.group(2) in cols else None
    renamed = (name.replace("effect", "estimate", 1) if isinstance(name, str) and name.startswith("effect")
               and not name.startswith("effect size") else None)
    if renamed in cols:  # model results call the plain number "estimate" since 2026-12-02 (reflex names #1)
        lines.append(f'The column "{name}" is now called "{renamed}", the number for each term in every model '
                     "result.")
    elif holding:
        listed = ", ".join(f'"{c}"' for c in holding[:4])
        lines.append(f'The values of "{name}" are in {listed} (a summary names its result columns this way); '
                     f'table.rename_column("{holding[0]}", to="{name}") gives that column the name "{name}".')
    elif kept_name:  # "average of marks" after find_average_of("marks", for_each_group_in=...) (chains 100)
        word, pandas_name = {"average": ("find_average_of", "mean"), "median": ("find_median_of", "median"),
                             "total": ("find_total_of", "sum"), "biggest value": ("find_biggest_of", "max"),
                             "smallest value": ("find_smallest_of", "min"),
                             "standard deviation": ("find_standard_deviation_of", "std"),
                             "percentile": ("find_percentile_of", "quantile")}[measure.group(1)]
        lines.append(f'A group summary of one column keeps the column\'s name, as pandas '
                     f'df.groupby(...)["{kept_name}"].{pandas_name}() does: after {word}("{kept_name}", '
                     f'for_each_group_in=...) the values are in "{kept_name}". Write "{kept_name}" instead of '
                     f'"{name}".')
    elif guess:
        lines.append(f'Did you mean "{guess[0]}"?')
    if cols:
        lines.append("Columns you have: " + ", ".join(cols))
    else:
        lines.append("There are no columns yet. Start from a table with data, for example "
                     'sdata.table("your_file.xlsx") or sdata.chart("your_file.xlsx").')
    return SimplydataKeyError("\n".join(lines))


def missing_word_error(word: str, known) -> MissingWordError:
    lines = [f"simplydata has no step called .{word}()."]
    guesses = suggest(word, known)
    if guesses:
        lines.append("Did you mean " + " or ".join(f".{g}()" for g in guesses) + "?")
    lines.append("Type sdata.show_all_words() to see every step.")
    lines.append(f"Missing something? Ask for it at {ISSUES_URL}")
    return MissingWordError("\n".join(lines))


# ---------------------------------------------------------------- other names
# Names from other tools and everyday maths (minimize, curve_fit, groupby, hist ...) never run:
# they point to the simplydata word. The list is in _other_names.py.
_PREFIXES = ("sdata", "table", "chart", "numbers", "grid", "block", "distribution")
_TARGET = re.compile(r"(?:sdata|table|chart|numbers|nums|grid|block|distribution|dist|formula)\.(\w+)\(")


def other_name_target(written: str) -> str:
    """The word a pointer names: "sdata.find_where_smallest(...)" -> "find_where_smallest"."""
    found = _TARGET.search(written)
    return found.group(1) if found else written


def other_name_pointer(kind: str, name: str, known=None, prefix: str | None = None) -> str | None:
    """The line "In simplydata this is table.join_with(...)." for an other name, or None.

    kind is "sdata", "table", "chart" or "numbers". With known= (the words of the object) and
    prefix= (how the object is written, such as "grid"), a pointer to a word the object lacks
    is not given, and "numbers." is written as the prefix.
    """
    from ._other_names import OTHER_NAMES

    written = OTHER_NAMES.get(kind, {}).get(str(name))
    if written is None:
        return None
    if known is not None:
        own = f"{kind}."
        if written.startswith(own) and other_name_target(written) not in known:
            return None
        if prefix and written.startswith(own):
            written = prefix + "." + written[len(own):]
    return f"In simplydata this is {written}."


def other_name_error(kind: str, name: str, known=None, prefix: str | None = None) -> MissingWordError | None:
    """A friendly error for a name from another tool (it never runs), or None if it is not one."""
    pointer = other_name_pointer(kind, name, known, prefix)
    if pointer is None:
        return None
    shown = f"word called sdata.{name}()" if kind == "sdata" else f"step called .{name}()"
    word = other_name_target(pointer)
    return MissingWordError(f"simplydata has no {shown}.\n{pointer}\n"
                            f'Type sdata.help("{word}") to learn more.')


def missing_sdata_word(name: str, known) -> MissingWordError:
    """sdata.<name> for a name simplydata does not have: a pointer, or did-you-mean."""
    error = other_name_error("sdata", name)
    if error is not None:
        return error
    from ._other_names import NUMBER_SPACES

    # pointer sweep: a name sdata.help() knows from another list (sdata.fft, sdata.glm, sdata.zeros, sdata.cohens_d)
    # points to its word on sdata. too: the table's, chart's and numbers' lists first, then NumPy's, SciPy's ...
    # (not the str., dt. or groupby lists, where a name means something else). A name with more than one meaning
    # (vstack: Polars' tables and NumPy's grids) gives each.
    found = {}
    for kind in ("table", "chart", "numbers", "block", *NUMBER_SPACES):
        pointer = other_name_pointer(kind, name)
        if pointer is not None:
            found.setdefault(pointer, NUMBER_SPACES.get(kind, kind))
    if found:
        said = (next(iter(found)) if len(found) == 1
                else "\n".join(f"  {kind}.{name}: {pointer}" for pointer, kind in found.items()))
        words = " or ".join(dict.fromkeys(f'sdata.help("{other_name_target(p)}")' for p in found))
        return MissingWordError(f"simplydata has no word called sdata.{name}.\n{said}\nType {words} to learn more.")
    # sdata.draw_histogram(penguins, ...), as seaborn's sns.histplot(data, ...): a word of a chart or of a table
    from .chart import Chart
    from .table import Table

    for owner, start in ((Chart, 'chart = sdata.chart(table), then chart'), (Table, "table")):
        if not name.startswith("_") and callable(getattr(owner, name, None)):
            return MissingWordError(f"simplydata has no word called sdata.{name}.\n.{name}() is a word of a "
                                    f"{owner.__name__.lower()}: {start}.{name}(...).\n"
                                    f'Type sdata.help("{name}") to learn more.')
    lines = [f"simplydata has no word called sdata.{name}."]
    guesses = suggest(name, [k for k in known if not k[0].isupper() and not k.startswith("_")])
    if guesses:
        lines.append("Did you mean " + " or ".join(f"sdata.{g}()" for g in guesses) + "?")
    lines.append("Type sdata.show_all_words() to see every word.")
    lines.append(f"Missing something? Ask for it at {ISSUES_URL}")
    return MissingWordError("\n".join(lines))


def option_error(step: str, option: str, known) -> SimplydataTypeError:
    lines = [f".{step}() has no option called {option}=."]
    guesses = suggest(option, known)
    if guesses:
        lines.append("Did you mean " + " or ".join(f"{g}=" for g in guesses) + "?")
    if known:
        lines.append(f"Options for .{step}(): " + ", ".join(f"{k}=" for k in known))
    return SimplydataTypeError("\n".join(lines))


# Values from pandas, NumPy or R that mean one of simplydata's values: the suggestion goes by meaning, not by
# spelling ("mean" is "average", not the similar-looking "median"). Used only when the meant value is a choice.
SAME_MEANING_VALUES = {"mean": "average", "avg": "average", "ffill": "value above", "pad": "value above",
                       "bfill": "value below", "backfill": "value below", "linear": "line between neighbours",
                       "interpolate": "line between neighbours"}


def choice_error(step: str, option: str, value, choices, other_names=()) -> SimplydataValueError:
    """other_names: the other names that work too (short names, SymPy's own), listed after the choices."""
    lines = [f'.{step}() does not know {option}="{value}".']
    meant = SAME_MEANING_VALUES.get(str(value).strip().lower())
    guesses = [meant] if meant in [str(c) for c in choices] else suggest(value, choices, n=1)
    if guesses:
        lines.append(f'Did you mean {option}="{guesses[0]}"?')
    lines.append("You can use: " + ", ".join(f'"{c}"' for c in choices))
    if other_names:
        lines.append("Other names that work too: " + ", ".join(f'"{c}"' for c in other_names))
    return SimplydataValueError("\n".join(lines))


# ---------------------------------------------------------------- old names
# Old word names stopped working in version 0.3.0: they stop with the word to use now (old_word_error).
# Old option names and old option values stopped working in version 0.4.0: they stop with the option or value to
# use now (old_option_error).
_NOTED: set = set()


def _quoted(name: str) -> str:
    return name if '"' in name else f'"{name}"'


def old_option_error(old: str, new: str, called: bool = True) -> SimplydataTypeError:
    """The error for an old option name (it stopped working in version 0.4.0): it names the option to use now.

    old_option_error("method=", "test_method=") says "method= is now called test_method= (the old name stopped
    working in version 0.4.0)."; with called=False the new part is a description ("y= is now the first column").
    """
    many = " and " in old
    return SimplydataTypeError(f"{old} {'are' if many else 'is'} now {'called ' if called else ''}{new} "
                               f"(the old name{'s' if many else ''} stopped working in version 0.4.0).")


def old_word_error(name: str, old_words: dict, prefix: str = ".") -> MissingWordError | None:
    """The error for an old word name (it stopped working in version 0.3.0), or None if it is not an old name.

    old_words maps an old name to the new name, or to (new name to show, attribute) when the old word behaved
    a little differently from the new one; the message names the new name. prefix is how the word is written
    (".", or "sdata." for sdata.example).
    """
    new = old_words.get(name)
    if new is None:
        return None
    shown = new[0] if isinstance(new, tuple) else new
    error = MissingWordError(f"{prefix}{name}() is now called {prefix}{shown}() "
                             "(the old name stopped working in version 0.3.0).")
    # The message names the word to use, so Python adds no "Did you mean" of its own: Python fills in an
    # AttributeError's name and obj (and guesses from them) only when neither is set, and guesses only with a name.
    error.obj = None
    return error


_CHART_WORDS_NOW = None


def public_words(text: str) -> str:
    """A message with the chart words as they are written now: chart steps keep short inner names
    (bars, title_top ...), so ".bars(" in a message becomes ".draw_bars(". Old names that are still
    words of their own are left alone."""
    global _CHART_WORDS_NOW
    if _CHART_WORDS_NOW is None:
        from ._core import BaseChart

        words = set(BaseChart._word_names())
        from .chart import Chart

        words |= set(Chart._word_names())
        found = {old: new for old, new in Chart._OLD_WORDS.items()
                 if isinstance(new, str) and old not in words and new in words}
        pattern = re.compile(r"(?<![\w])(\.|chart\.|page\.)(%s)\(" % "|".join(sorted(found, key=len, reverse=True)))
        _CHART_WORDS_NOW = (pattern, found)
    pattern, found = _CHART_WORDS_NOW
    return pattern.sub(lambda m: f"{m.group(1)}{found[m.group(2)]}(", text)


def _own_words_object(obj) -> bool:
    """True for a table, numbers, a formula ... (an object with words of its own that is not a chart): its messages
    keep its own word names, so table.forecast() is not said as the chart's .draw_forecast() (cause A04)."""
    if obj is None or not hasattr(type(obj), "_word_names"):
        return False
    from ._core import BaseChart

    return not isinstance(obj, BaseChart)


def other_option_note(other: str, own: str) -> None:
    """Print, once per session, that an option name from another tool is written another way here."""
    key = f"other {other}={own}="
    if key in _NOTED:
        return
    _NOTED.add(key)
    print(f"Note: {other}= is {own}= in simplydata.")


def other_value_note(option: str, other, own) -> None:
    """Print, once per session, that a value from another tool is written another way here."""
    key = f"other {option}={other!r}"
    if key in _NOTED:
        return
    _NOTED.add(key)
    print(f'Note: {option}="{other}" is {option}="{own}" in simplydata.')


def _value_text(value) -> str:
    return f'"{value}"' if isinstance(value, str) else repr(value)


def _old_switch_error(old: str, new: tuple, value) -> SimplydataError:
    """The error for an old switch that is now one value of a new option (it stopped working in version 0.4.0):
    renamed={"bayesian": ("test_method", {True: "bayesian", False: None})} stops bayesian=True with
    test_method="bayesian". An old value that maps to None was the new option's default: bayesian=False stops with
    "bayesian= is now called test_method=" (leave it out)."""
    name, values = new
    # the old values are switches: True or False (NumPy's too), nothing else
    value_key = bool(value) if type(value).__name__ in ("bool", "bool_") else None
    if value_key not in values:
        shown = " or ".join(f"{old}={_value_text(v)}" for v in values)
        return SimplydataError(f"{old}= is now {name}= (it takes {shown}); it got {old}={value!r}.\n"
                               + "".join(f"Write {name}={_value_text(n)} for {old}={_value_text(o)}. "
                                         for o, n in values.items() if n is not None).rstrip())
    now = values[value_key]
    if now is None:  # bayesian=False: the new option's default, so leave it out
        return old_option_error(f"{old}=", f"{name}=")
    return old_option_error(f"{old}={_value_text(value_key)}", f"{name}={_value_text(now)}")


# Chart words whose colour= can be a column, so one colour per group (2026-11-23, new-user study): on them
# for_each_group_in= means the same as colour= a column, as on draw_qq_dots and the table words. Words whose
# colour= is only one colour (draw_line_at_x, draw_curve, fit_line ...) are not here.
GROUP_COLOUR_WORDS = frozenset({
    "draw_bars", "draw_lines", "draw_dots", "draw_area", "draw_histogram", "draw_boxes", "draw_violins",
    "draw_count_bars", "draw_all_dots", "draw_density", "draw_polar", "draw_band", "draw_cumulative_share",
    "draw_survival_curves", "draw_risk_curves", "draw_richness_curves", "draw_interaction_lines", "draw_sticks",
    "draw_trade_off_curve", "draw_all_pairs",
})
GROUP_COLOUR_WORDS = GROUP_COLOUR_WORDS | {"draw_rug_lines", "draw_lines_3d"}  # charts phase, batch 2

# The table words that read a statsmodels or R formula ("marks ~ hours + C(class)"), habits batch 2026-11-30: the
# same names as FORMULA_WORDS in _formula_reading.py (tests/test_habits.py checks that they agree).
_FORMULA_WORDS = frozenset({
    "explain", "compare_models", "add_predicted_column", "find_model_averages_of", "compare_averages_of",
    "explain_survival", "find_survival_over_time", "fit_dose_response", "compare_to_truth",
    "compare_balanced_groups_of", "combine_studies", "use_survey_design", "compare_profiles_of",
    "explain_profiles_of", "add_axes_that_separate_groups", "find_variogram_of",
})


# Option names from pandas, seaborn, dplyr and scikit-learn that mean exactly one simplydata option, on every
# word that has that option (2026-11-23, new-user study). Used only when the word has no option of that name.
COMMON_OTHERS = {"by": "for_each_group_in", "groupby": "for_each_group_in", "group_by": "for_each_group_in",
                 "random_state": "with_seed"}


def _columns_of(thing):
    """The column names of a chart's data or a table, or None when they cannot be seen."""
    for name in ("_data", "_frame"):
        found = getattr(thing, name, None)
        if found is not None and hasattr(found, "columns"):
            return [str(c) for c in found.columns]
    return [str(c) for c in thing.columns] if hasattr(thing, "columns") else None


def _group_colour(word: str, value, args, kwargs, note: bool = True) -> None:
    """Checks for for_each_group_in= on a chart word, where it means colour= a column; the note once."""
    example = f'chart.{word}(..., for_each_group_in="class")'
    names = [value] if isinstance(value, str) else list(value) if isinstance(value, (list, tuple)) else None
    if not names or not all(isinstance(n, str) for n in names):
        raise SimplydataError(f"for_each_group_in= takes a column name, for example {example}; it got {value!r}.")
    if "colour" in kwargs or "color" in kwargs:
        raise SimplydataError(f"Give for_each_group_in= or colour=, not both: on .{word}() they mean the same "
                              "(one colour for each group).")
    columns = _columns_of(args[0]) if args else None
    if columns is not None:
        missing = [n for n in names if n not in columns]
        if missing:
            raise column_error(missing[0], columns)
    key = "same for_each_group_in=colour="
    if note and key not in _NOTED:
        _NOTED.add(key)
        shown = f'"{names[0]}"' if isinstance(value, str) else repr(names)
        print(f"Note: on a chart, for_each_group_in={shown} is the same as colour={shown}: each group gets its "
              "own colour.")


# ---------------------------------------------------------------- answer lines hidden, notes shown
# with sdata.hide_answer_lines(): (and table.run_on_each_group while your function runs): the lines simplydata's
# words print are left out, except notes. One rule everywhere:
#   * a line printed by simplydata that starts with "Note:" goes through whole, and so does the rest of the same
#     print; the lines printed straight after it go through too while they are indented deeper than the note line
#     (a note's own details). A line indented as much as the note, or less, ends the note. Each word starts afresh
#     (a note at the end of one word never lets the next word's lines through), and so does anything printed from
#     outside simplydata in between;
#   * what is not printed by simplydata goes through: your own print(), other packages;
#   * words whose job is to show something (show, show_..., sdata.help) go through, with all they print;
#   * errors are raised and warnings.warn goes to the warnings, so neither passes here: both still show.
# The filter sits in sys.stdout while a block is open in any thread; each thread has its own state, so a block in
# one thread never hides another thread's lines (and threads started inside a block are not quiet). Blocks inside
# blocks work, and an error ends a block cleanly.
_PACKAGE_FOLDER = os.path.dirname(os.path.abspath(__file__)) + os.sep
_QUIET = threading.local()  # filters: the blocks open in this thread; line: where this thread's printing is
_QUIET_LOCK = threading.Lock()
_IN_PACKAGE: dict = {}  # file name -> True when it is simplydata's own (remembered: the frames repeat)
_SHOW_WORDS = ("help", "show")  # the words named show and show_..., and sdata.help, are never hidden


def _in_package(filename: str) -> bool:
    found = _IN_PACKAGE.get(filename)
    if found is None:
        found = _IN_PACKAGE[filename] = os.path.abspath(filename).startswith(_PACKAGE_FOLDER)
    return found


def _a_show_word_runs(frame) -> bool:
    """A word whose job is to show something (table.show_first_rows, sdata.help ...) is printing."""
    while frame is not None:
        name = frame.f_code.co_name
        if (name in _SHOW_WORDS or name.startswith("show_")) and _in_package(frame.f_code.co_filename):
            return True
        frame = frame.f_back
    return False


def _indent(piece: str) -> int:
    """How far a line is indented (a tab counts as 8 spaces)."""
    head = piece[: len(piece) - len(piece.lstrip(" \t"))]
    return len(head.expandtabs(8))


def _fresh_lines() -> None:
    """The next line simplydata prints starts afresh: no note is open (a new word starts, or others printed)."""
    _QUIET.line_start, _QUIET.passing, _QUIET.note_indent = True, False, None


class _AnswerLinesHidden(io.TextIOBase):
    """sys.stdout while answer lines are hidden: notes and what is not simplydata's go to the real output.

    Everything else a program may ask of sys.stdout (encoding, isatty(), fileno(), buffer, reconfigure() ...) is
    the real output's, so a package that looks at sys.stdout inside the block sees what it would see outside."""

    def __init__(self, real):
        self._real = real
        self._blocks = 0  # the blocks open with this filter, in all threads; 0: it only passes everything on

    def write(self, text):
        if not self._blocks:  # its last block ended while something else sat in sys.stdout: it hides nothing more
            _put_back(self)
            return self._real.write(text)
        if not getattr(_QUIET, "filters", None):
            return self._real.write(text)
        frame = sys._getframe(1)  # print() is C code: the frame above is the one that printed
        if not _in_package(frame.f_code.co_filename) or _a_show_word_runs(frame):
            _fresh_lines()  # your own print() (or a show_ word) in between: a note before it is over
            return self._real.write(text)
        kept = []
        note_in_this_print = False
        for piece in text.splitlines(keepends=True):
            if _QUIET.line_start:
                if piece.lstrip().startswith("Note:") or note_in_this_print:
                    if not note_in_this_print:
                        _QUIET.note_indent = _indent(piece)
                    _QUIET.passing = note_in_this_print = True
                elif (_QUIET.note_indent is not None and piece.strip() and piece[:1] in (" ", "\t")
                      and _indent(piece) > _QUIET.note_indent):
                    _QUIET.passing = True  # indented deeper than the note line, straight after it: its details
                else:
                    _QUIET.passing, _QUIET.note_indent = False, None
            if _QUIET.passing:
                kept.append(piece)
            _QUIET.line_start = piece.endswith("\n")
        if kept:
            self._real.write("".join(kept))
        return len(text)

    def flush(self):
        return self._real.flush()

    def writable(self):
        return True

    def isatty(self):
        return self._real.isatty()

    def fileno(self):
        return self._real.fileno()

    @property
    def encoding(self):
        return self._real.encoding

    @property
    def errors(self):
        return self._real.errors

    @property
    def newlines(self):
        return getattr(self._real, "newlines", None)

    @property
    def buffer(self):
        return self._real.buffer

    def close(self):
        """Closing the filter never closes the real output (a block never closes sys.stdout)."""

    @property
    def closed(self):
        return getattr(self._real, "closed", False)

    def __getattr__(self, name):  # line_buffering, reconfigure, mode, name ...: the real output's
        if name.startswith("__") or name in ("_real", "_blocks"):
            raise AttributeError(name)
        return getattr(self._real, name)


def _put_back(hiding) -> None:
    """A filter whose blocks have all ended leaves sys.stdout if it is still there (put back by something that had
    replaced it for a while, contextlib.redirect_stdout in another thread for example)."""
    if sys.stdout is hiding:
        with _QUIET_LOCK:
            if sys.stdout is hiding and not hiding._blocks:
                sys.stdout = hiding._real


def _open_hiding():
    """Start hiding answer lines in this thread; gives back what _close_hiding needs."""
    with _QUIET_LOCK:
        current = sys.stdout
        hiding = current if isinstance(current, _AnswerLinesHidden) else _AnswerLinesHidden(current)
        if hiding is not current:
            sys.stdout = hiding
        hiding._blocks += 1
    filters = getattr(_QUIET, "filters", None)
    if not filters:
        _QUIET.filters = filters = []
        _fresh_lines()
    filters.append(hiding)
    return hiding


def _close_hiding(hiding) -> None:
    """End one block: the lines come back when the last block of this thread ends (also after an error)."""
    filters = getattr(_QUIET, "filters", None) or []
    if hiding in filters:
        filters.remove(hiding)
    with _QUIET_LOCK:
        if hiding._blocks > 0:
            hiding._blocks -= 1
        if not hiding._blocks and sys.stdout is hiding:
            sys.stdout = hiding._real  # put back what was there
    # when something else has replaced sys.stdout since (another thread, for example), the filter stays inside it
    # but passes everything on, and it leaves sys.stdout by itself if it is ever put back there (_put_back)


@contextlib.contextmanager
def answer_lines_hidden():
    """The answer lines of simplydata's words are hidden inside; notes, errors and your own print() still show.
    Used by sdata.hide_answer_lines() and by table.run_on_each_group while your function runs."""
    hiding = _open_hiding()
    try:
        yield
    finally:
        _close_hiding(hiding)


HIDE_NOT_AS_BLOCK = ("Note: sdata.hide_answer_lines() works only as a block, so nothing is hidden now. Write it as\n"
                     "  with sdata.hide_answer_lines():\n"
                     "      counts = table.count_rows(for_each_group_in=\"class\")")


def _block_note() -> None:
    """sdata.hide_answer_lines() was called without with: the next word says so, once (a flag, never a guess)."""
    if getattr(_QUIET, "not_as_block", False):
        _QUIET.not_as_block = False
        if "hide_answer_lines not as a block" not in _NOTED:
            _NOTED.add("hide_answer_lines not as a block")
            print(HIDE_NOT_AS_BLOCK)


def _add_undo_reminder(exc, table) -> None:
    """Add to a word's error that an earlier step of the same statement had changed the table (table/_same_line.py);
    nothing for what is not a table, or when no earlier step of the statement changed it."""
    said = exc.args[0] if exc.args and isinstance(exc.args[0], str) else None
    remind = getattr(type(table), "_undo_reminder", None)
    if said is None or remind is None:
        return
    extra = remind(table)
    if extra and extra not in said:
        exc.args = (said + extra, *exc.args[1:])


def _removed_by_earlier_step(exc, table) -> None:
    """A column not found that an earlier step took out of this very table (real-chains replay, row 161:
    X = t.remove_columns("marks"), then t.get_column("marks")): the stop names that step, since simplydata words
    change the table itself."""
    said = exc.args[0] if exc.args and isinstance(exc.args[0], str) else ""
    found = re.match(r'Column "(.+?)" not found', said)
    history = getattr(table, "__dict__", {}).get("_history") if found else None
    frame = getattr(table, "__dict__", {}).get("_frame")
    if not history or frame is None:
        return
    name = found.group(1)
    after = list(frame.columns)
    for what, before in reversed(history):
        columns = list(before.columns)
        if name in columns and name not in after:
            exc.args = (said + f'\nThe earlier step "{what}" took "{name}" out of this table: simplydata words change '
                        "the table itself (as pandas inplace=True). table.undo() takes the step back; for a separate "
                        "table, start that step with table.make_copy().", *exc.args[1:])
            return
        after = columns


def _in_the_table_before(exc, table, word) -> None:
    """A column not found in a new table that a word gave back (table.explain("marks", ...).sort_by("hours")), when the
    table it came from has it: the stop says so, unless it has other advice already (chain sweep 2026-12-22)."""
    said = exc.args[0] if exc.args and isinstance(exc.args[0], str) else ""
    found = re.match(r'Column "(.+?)" not found\.\nColumns you have: [^\n]*$', said)
    if found and found.group(1) in getattr(table, "__dict__", {}).get("_columns_before", ()):
        exc.args = (said + f'\nThis is a new table that an earlier word gave back; "{found.group(1)}" is still in the '
                    f"table you started from. Start this step from that table:  table.{word}(...)", *exc.args[1:])


_CALLS = threading.local()  # how deep inside words a call is: only the outermost word is checked by the survey guard


_Word = TypeVar("_Word", bound=Callable[..., Any])


class CallError(SimplydataError, TypeError):
    """The values in brackets do not fit the word (a value missing, or one too many): a friendly message that is
    still the TypeError Python tools expect for a wrong call."""


def _say_given(value) -> str:
    text = repr(value)
    return text if len(text) <= 40 else text[:37] + "..."


def _example_of(func) -> str:
    """The first example call in a word's help text, such as table.find_average_of("marks"), or ""."""
    name = func.__name__
    for line in (func.__doc__ or "").splitlines():
        found = re.search(r"[A-Za-z_][\w.]*\." + re.escape(name) + r"\(.*", line)
        if found is None and line.strip().startswith(name + "("):
            found = re.search(re.escape(name) + r"\(.*", line)
        if found:
            return re.split(r"\s{3,}", found.group(0).strip())[0]
    return ""


_NEEDED = {"column": "a column name in quotes", "columns": "column names in quotes", "name": "a name in quotes",
           "file_name": "a file name in quotes", "other": "the other table"}


def _call_error(func, sig, args, given) -> CallError:
    """A plain message for values that do not fit the word: which value is missing, or how many it takes."""
    name = func.__name__
    places = [p for p in sig.parameters.values() if p.name != "self"
              and p.kind in (p.POSITIONAL_ONLY, p.POSITIONAL_OR_KEYWORD)]
    values = list(args[1:]) if args and "self" in sig.parameters else list(args)
    example = _example_of(func)
    example = f"\nFor example:  {example}" if example else ""
    missing = [p.name for p in places[len(values):] if p.default is p.empty and p.name not in given]
    missing += [p.name for p in sig.parameters.values() if p.kind is p.KEYWORD_ONLY and p.default is p.empty
                and p.name not in given]
    twice = [p.name for p in places[:len(values)] if p.name in given]
    takes_more = any(p.kind is p.VAR_POSITIONAL for p in sig.parameters.values())
    if twice:
        return CallError(f".{name}() got {twice[0]} twice: once in its place and once as {twice[0]}=. "
                         f"Give it once.{example}")
    if missing:
        what = " and ".join(_NEEDED.get(m, f"a value for {m}=") for m in missing)
        return CallError(f".{name}() needs {what}, and none was given.{example}")
    if not takes_more and len(values) > len(places):
        extra = ", ".join(_say_given(v) for v in values[len(places):])
        if not places:
            return CallError(f".{name}() takes nothing in its brackets (it got {extra}).{example}")
        named = ", ".join(p.name for p in places)
        extra_word = "one" if len(values) - len(places) == 1 else "ones"
        return CallError(f".{name}() takes {len(places)} value{'' if len(places) == 1 else 's'} in its brackets "
                         f"({named}), and it got {len(values)}; the extra {extra_word}: {extra}. Give the other "
                         f"options by name (option=value).{example}")
    return CallError(f"The values in the brackets of .{name}() do not fit it.{example}")


def plain_decimal(value: decimal.Decimal):
    """A Decimal as a Python number: a whole one is an int (its digits kept: Decimal(10**17 + 1) is 10**17 + 1),
    another a float; NaN or infinity is not a number to compare or count with, so it stops plainly."""
    if not value.is_finite():
        raise SimplydataValueError(f"{value!r} is not a number simplydata can use (a Decimal that is NaN or "
                                   "infinite). Leave the value out, or give it as None for an empty cell.")
    if value == value.to_integral_value():
        return int(value)
    return float(value)


def _endless(value) -> bool:
    """itertools.count(), cycle() and repeat() without times= never end: list() of them would fill the memory."""
    import itertools
    import operator

    if isinstance(value, (itertools.count, itertools.cycle)):
        return True
    return isinstance(value, itertools.repeat) and operator.length_hint(value, -1) == -1


def _python_value(value):
    """A value as simplydata reads it (Python merge, 2026-12-01: "If you know Python, you know simplydata"):
    a path (pathlib.Path, any os.PathLike) is its text, as open() reads it (os.fspath); a Decimal is a number
    (plain_decimal: whole ones keep every digit); a one-time series of values (a generator, map(), csv.DictReader)
    and a dict's keys(), values() or items() are a list, as list() makes them, but one that never ends
    (itertools.count) stops. Everything else is left as it is."""
    if isinstance(value, os.PathLike):
        return os.fspath(value)
    if isinstance(value, decimal.Decimal):
        return plain_decimal(value)
    if isinstance(value, (KeysView, ValuesView, ItemsView)) or (isinstance(value, Iterator)
                                                                and not isinstance(value, io.IOBase)):
        if _endless(value):
            raise SimplydataValueError(
                f"{type(value).__name__}() goes on for ever, so it cannot be turned into a list of values. Take as "
                "many as you need first, for example list(itertools.islice(itertools.count(), 10)).")
        return list(value)
    return value


def given_by_name() -> frozenset:
    """The options the word now running was given by name (option=value), for a word that reads its first value
    one way when it is given in its place and another way by name (get_cell_at)."""
    names = getattr(_CALLS, "named", None)
    return names[-1] if names else frozenset()


def _table_in(args, kwargs, method: bool) -> bool:
    """A table among the values a word was given (not the table the word belongs to)."""
    return any(getattr(v, "_is_simplydata_table", False) for v in (*args[int(method):], *kwargs.values()))


@overload
def friendly(func: _Word, *, renamed: dict | None = None, others: dict | None = None,
             pointers: dict | None = None) -> _Word: ...


@overload
def friendly(func: None = None, *, renamed: dict | None = None,
             others: dict | None = None, pointers: dict | None = None) -> Callable[[_Word], _Word]: ...


def friendly(func=None, *, renamed: dict | None = None, others: dict | None = None, pointers: dict | None = None):
    """Decorator for every public step.

    * accepts both spellings (color/colour, gray/grey) for option names
    * turns unknown options into a friendly message with a suggestion
    * renamed={"band": "confidence_band"}: an old option name stops with the new name (since version 0.4.0)
    * renamed={"bayesian": ("test_method", {True: "bayesian", False: None})}: an old switch is now one value of
      a new option; bayesian=True stops with test_method="bayesian" and bayesian=False with test_method= (the
      new option's default: leave it out)
    * others={"tp": "found"}: an option name from another tool or field works too, with a pointer
      once per session ("Note: tp= is found= in simplydata."), as alternative= is translated
    * pointers={"left_on": 'using={"name": "student"}'}: an option name from another tool that has no one-to-one
      simplydata option; it never runs, it stops with "In simplydata this is ..."

    Use it as @friendly, or as @friendly(renamed={...}, others={...}).
    """
    if func is None:
        def decorate(word):
            return friendly(word, renamed=renamed, others=others, pointers=pointers)

        return decorate
    renamed = renamed or {}
    others = others or {}
    pointers = pointers or {}
    sig = inspect.signature(func)
    # the options by name: not self, and not a *more or **extra catch-all (it is no option to list or give by name)
    params = [name for name, p in sig.parameters.items() if name != "self"
              and p.kind not in (p.VAR_POSITIONAL, p.VAR_KEYWORD)]
    takes_any = any(p.kind is p.VAR_KEYWORD for p in sig.parameters.values())

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        args = tuple(_python_value(a) for a in args)  # Path, Decimal, generators and dict views (Python merge)
        kwargs = {k: _python_value(v) for k, v in kwargs.items()}
        outer = not getattr(_CALLS, "depth", 0)
        fixed = {}
        try:
            for key, value in kwargs.items():
                for us, uk in SPELLINGS.items():
                    if key == us or key.endswith("_" + us):
                        candidate = key[: len(key) - len(us)] + uk
                        if candidate in params:
                            key = candidate
                        break
                if key not in params:  # color_below=, with_one_color_bar=: the American spelling as any part of a name
                    candidate = "_".join(SPELLINGS.get(part, part) for part in key.split("_"))
                    if candidate != key and candidate in params:
                        key = candidate
                for us, uk in FIRST_WORD_SPELLINGS.items():
                    if key.startswith(us + "_") and uk + key[len(us):] in params:
                        key = uk + key[len(us):]
                if key in ("for_each_group_in", "hue") and key not in params and func.__name__ in GROUP_COLOUR_WORDS:
                    _group_colour(func.__name__, value, args, kwargs, note=key == "for_each_group_in")
                    if key == "hue":
                        other_option_note("hue", "colour")  # seaborn's hue=
                    key = "colour"
                elif (key in COMMON_OTHERS and key not in params and key not in renamed and key not in others
                      and COMMON_OTHERS[key] in params):
                    new = COMMON_OTHERS[key]
                    other_option_note(key, new)
                    if new in kwargs or new in fixed:
                        raise SimplydataTypeError(f"Give {new}= only once ({key}= is another name for it).")
                    key = new
                if key in renamed and key not in params:  # an old option name: it stopped working in 0.4.0
                    new = renamed[key]
                    if isinstance(new, tuple):  # the old option was a switch that is now one value of the new one
                        raise _old_switch_error(key, new, value)
                    raise old_option_error(f"{key}=", f"{new}=")
                elif key in others and key not in params:
                    new = others[key]
                    other_option_note(key, new)
                    if new in kwargs or new in fixed:
                        raise SimplydataTypeError(f"Give {new}= only once ({key}= is another name for it).")
                    key = new
                if key in pointers and key not in params:
                    raise SimplydataTypeError(f".{func.__name__}() has no option called {key}= (a name from another "
                                              f"tool).\nIn simplydata this is {pointers[key]}.")
                if key not in params and not takes_any:
                    from ._option_pointers import SIBLING_OPTIONS, option_pointer  # pointer sweep: other tools' names

                    found = option_pointer(func.__name__, key, params)
                    if found is not None:
                        why = (f"it is an option of other simplydata words: {SIBLING_OPTIONS[key]}"
                               if key in SIBLING_OPTIONS else "a name from another tool")
                        raise SimplydataTypeError(f".{func.__name__}() has no option called {key}= ({why}).\n{found}")
                    raise option_error(func.__name__, key, params)
                fixed[key] = value
            if func.__name__ in _FORMULA_WORDS and args:  # habits batch: "marks ~ hours + C(class)" is read
                from ._formula_reading import read_formula_call

                read = read_formula_call(func.__name__, sig, args, fixed)
                if read is not None:
                    args, fixed = read
            try:  # the values in brackets fit the word: never a raw Python TypeError (rule 4)
                sig.bind(*args, **fixed)
            except TypeError:
                raise _call_error(func, sig, args, fixed) from None
        except SimplydataError as exc:  # a wrong option, after an earlier step of the statement changed the table
            if outer and args:
                _add_undo_reminder(exc, args[0])
            raise
        if getattr(_QUIET, "filters", None) and (outer or not _in_package(sys._getframe(1).f_code.co_filename)):
            _fresh_lines()  # each word you call starts afresh (also inside run_on_each_group): a note of the word
            # before never lets this word's lines by
        if outer:
            _block_note()
        note = ""
        if outer and args and "." in func.__qualname__:  # a table's word under a survey design (S3d-1)
            guard = getattr(type(args[0]), "_survey_guard", None)
            if guard is not None:
                guard(args[0], func.__name__)
            repeats = getattr(type(args[0]), "_repeated_rows_note", None)  # rows that repeat one person
            if repeats is not None:
                try:
                    note = repeats(args[0], func.__name__, params, args[1:], fixed)
                except Exception:  # noqa: BLE001 - a note never stops a word
                    note = ""
        history = args[0].__dict__.get("_history") if outer and args and hasattr(args[0], "__dict__") else None
        last_step = history[-1] if history else None
        if outer:  # each outer word call has its own number: the steps of one call belong to one line (undo)
            _CALLS.number = getattr(_CALLS, "number", 0) + 1
        _CALLS.depth = getattr(_CALLS, "depth", 0) + 1
        named = _CALLS.__dict__.setdefault("named", [])
        named.append(frozenset(fixed))
        try:
            result = func(*args, **fixed)
            fits = getattr(type(args[0]), "_check_fits_now", None) if outer and args else None
            if fits is not None:  # a chart word that does not fit the chart stops here, not at save() (C6)
                fits(args[0], func.__name__, last_step)
            if note:
                from .table._same_line import first_time_on_this_line

                said = re.match(r'Note: "(.+?)" repeats', note)  # once per column and line of your code
                if first_time_on_this_line(said.group(0) if said else note):
                    print(note)
            if history is not None and result is args[0] and history and history[-1] is not last_step:
                from ._same_object_note import same_object_note  # a changing word stored under a new name (D1)

                same_object_note(result, func.__name__)
            return result
        except SimplydataError as exc:
            said = exc.args[0] if exc.args and isinstance(exc.args[0], str) else None
            if said is not None and "." in said and not _own_words_object(args[0] if args else None):
                now = public_words(said)
                if now != said:
                    exc.args = (now, *exc.args[1:])
                    said = now
            if said is not None and outer and args:  # an earlier step of the same statement changed the table
                _add_undo_reminder(exc, args[0])
                _removed_by_earlier_step(exc, args[0])
                _in_the_table_before(exc, args[0], func.__name__)
            raise
        except (ValueError, TypeError, IndexError, ZeroDivisionError, ArithmeticError, KeyError, AttributeError) as exc:
            # a Python error from empty numbers (a list or grid left empty by an earlier step) or from yes/no values:
            # say so plainly (numbers/_base.py _crash_stop)
            stop = getattr(type(args[0]), "_crash_stop", None) if outer and args else None
            said = stop(args[0], func.__name__, exc) if stop is not None else None
            if said is not None:
                raise SimplydataError(said) from None
            if isinstance(exc, TypeError) and "unhashable type" in str(exc) and _table_in(args, fixed, "self" in sig.parameters):
                # a table where names or values go (tables are unhashable, as lists are): say so, never raw
                raise SimplydataTypeError(
                    f".{func.__name__}() was given a table where it needs names or values. For one column's values "
                    'give table.get_column("name"); for column names, give them in quotes, such as ["name", '
                    '"marks"].') from None
            raise
        finally:
            _CALLS.depth -= 1
            named.pop()

    wrapper._renamed_options = dict(renamed)
    wrapper._other_options = dict(others)
    wrapper._option_pointers = dict(pointers)
    return wrapper
