"""Formulas from statsmodels and R typed where a word expects a column name: read, said back, run.

The habits batch (2026-11-30): the user-guide walk-throughs found that the first thing a statsmodels or R user types
is a formula, table.explain("marks ~ hours + C(class)") or table.explain("Reaction ~ Days + (Days | Subject)"), and
that simplydata read it as one column name. Owner decision: accept the formula, print the simplydata call it means
("In simplydata words: table.explain(...)") and run that call, so the numbers are the same as the call's. A part that
simplydata cannot run (no intercept, a log taken inside the formula, a term taken away ...) stops before anything
runs, says which part, and gives the closest simplydata call.

The translations (R map 11-14 item 3, statsmodels map item 1):
  y ~ x1 + x2                -> explain("y", using=["x1", "x2"]);  x1 * x2 and x1:x2 stay as they are
  C(x), factor(x)            -> x, a group column (a number column is turned into text first, a step of its own)
  (1 | g)                    -> grouped_by="g";  (1 | a/b) -> grouped_by=["a", "b"]
  (x | g), (1 + x | g)       -> grouped_by="g", own_slope_for="x"
  (1 | a) + (1 | b)          -> grouped_by="a", crossed_with="b"
  cbind(k, n - k) ~ ...      -> explain("k", ..., out_of="n", outcome="yes or no")
  ... + Error(id/w)          -> compare_averages_of(..., matched_by="id");  Error(tank) -> grouped_by="tank"
  s(x)                       -> x in using= and curve_for="x"
  y ~ x | z                  -> zero_part_using=["z"] (with a zero-inflated or two-step count outcome)
  .                          -> every other column
  Surv(time, event) ~ x      -> time=, event=, and using= or for_each_group_in=
  one-sided ~x               -> the column name
"""

from __future__ import annotations

import re

from ._errors import SimplydataError

# the words that read a formula, and the options that may hold the right-hand side of one ("hours + breakfast")
FORMULA_WORDS = {
    "explain": ("using", "allowing_for", "zero_part_using"),
    "compare_models": ("using", "against"),
    "add_predicted_column": ("using",),
    "find_model_averages_of": ("using",),
    "compare_averages_of": (),
    "explain_survival": ("using", "allowing_for"),
    "find_survival_over_time": (),
    "fit_dose_response": (),
    "compare_to_truth": (),
    "compare_balanced_groups_of": ("allowing_for",),
    "combine_studies": ("using",),
    "use_survey_design": ("weights", "strata", "clusters", "population_sizes"),
    "compare_profiles_of": (),
    "explain_profiles_of": ("using", "allowing_for"),
    "add_axes_that_separate_groups": (),
    "find_variogram_of": (),
}
# the words whose first option is written without its name in the examples
_POSITIONAL = ("column", "test_column")
_GROUP_FUNCTIONS = ("C", "factor", "as.factor", "ordered")
_TRANSFORMS = {"log": "log", "np.log": "log", "numpy.log": "log", "log10": "log10", "np.log10": "log10",
               "sqrt": "sqrt", "np.sqrt": "sqrt", "exp": "exp", "np.exp": "exp", "I": ""}
_CALL = re.compile(r"^([A-Za-z_][\w.]*)\s*\((.*)\)$", re.S)


class _Stop(Exception):
    """A part of the formula simplydata cannot run: (part, why, steps before the call)."""


# ---------------------------------------------------------------- splitting at the top level

def _split(text: str, seps: str) -> list[tuple[str, str]]:
    """Split text at the separators that are not inside brackets, quotes or backticks: [(sign, piece), ...]."""
    out, depth, quote, start, sign = [], 0, None, 0, ""
    for i, ch in enumerate(text):
        if quote:
            if ch == quote:
                quote = None
            continue
        if ch in "'\"`":
            quote = ch
        elif ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth -= 1
        elif depth == 0 and ch in seps:
            if ch == "*" and (text[i + 1:i + 2] == "*" or text[i - 1:i] == "*"):
                continue  # ** is a power, not an interaction
            out.append((sign, text[start:i].strip()))
            sign, start = ch, i + 1
    out.append((sign, text[start:].strip()))
    return out


def _bare(name: str) -> str:
    """`max temp` and Q("max temp") -> max temp."""
    name = name.strip()
    found = re.fullmatch(r"Q\(\s*(['\"])(.*)\1\s*\)", name)
    if found:
        return found.group(2)
    return name[1:-1] if len(name) > 1 and name[0] == name[-1] == "`" else name


def _is_simple(text: str) -> bool:
    """A plain column name, or plain names joined by * or : (which using= already reads)."""
    return all(re.fullmatch(r"[\w.]+|`[^`]+`", piece) for _, piece in _split(text, "*:"))


def looks_like_formula(value, columns) -> bool:
    """A text that is not a column and holds a formula: a ~, a +, a - 1, or a function such as C(class)."""
    if not isinstance(value, str) or value in columns or value.strip() in columns:
        return False
    text = value.strip()
    if "~" in text or text in ("0", "1", "-1", "- 1"):
        return True
    if _is_simple(text):
        return False
    return len(_split(text, "+-")) > 1 or bool(_CALL.match(text)) or text.startswith("(")


# ---------------------------------------------------------------- reading the terms

class _Read:
    """The right-hand side of a formula, read into simplydata's pieces."""

    def __init__(self, table, columns):
        self.table, self.columns = table, columns
        self.using: list[str] = []          # columns and interactions, in order
        self.groups: list = []              # (slopes, [group columns]) from (x | g)
        self.smooth: list[str] = []         # s(x)
        self.error: str | None = None       # Error(...)
        self.dot = False
        self.stops: list[tuple] = []        # (part, why, steps)
        self.steps: list[str] = []          # add_column / turn_into_text steps before the call

    def stop(self, part, why, steps=()):
        self.stops.append((part, why))
        self.steps.extend(s for s in steps if s not in self.steps)

    def column(self, text: str, part: str) -> str | None:
        """One name inside a term: a column, C(x) or factor(x); a log or I(x**2) becomes a column of its own."""
        text = text.strip()
        name = _bare(text)
        if name in self.columns:
            return name
        call = _CALL.match(text)
        if call is None:
            return name  # not a column: the word itself says "Column ... not found", with a did-you-mean
        function, inside = call.group(1), call.group(2)
        pieces = [p for _, p in _split(inside, ",")]
        if function in _GROUP_FUNCTIONS:
            name = _bare(pieces[0])
            if len(pieces) > 1:
                level = re.search(r"['\"]([^'\"]+)['\"]", pieces[1])
                order = self._levels(name, level.group(1)) if level else None
                step = (f'table.turn_into_categories("{name}", in_order={_show(order)})' if order else
                        f'table.turn_into_categories("{name}", in_order=[...])')
                self.stop(part, "the first group (the baseline) is chosen with turn_into_categories, a step of its "
                                "own: the first group in in_order= is the one the others are compared with", [step])
            elif name in self.columns and self._is_number(name):
                self.stop(part, f'"{name}" holds numbers; to read them as groups, turn the column into text first',
                          [f'table.turn_into_text("{name}")'])
            return name
        if function in _TRANSFORMS:
            maths = _TRANSFORMS[function]
            expression = inside if not maths else f"{maths}({inside.strip()})"
            new = _new_name(maths, inside)
            self.stop(part, "a column worked out from other columns is added to the table first, with add_column",
                      [f'table.add_column("{new}", formula="{expression.strip()}")'])
            return new
        if function == "Q":
            return name
        self.stop(part, f"{function}() inside a formula is not read by simplydata")
        return None

    def _is_number(self, name) -> bool:
        try:
            return self.table._frame.schema[name].is_numeric()
        except Exception:  # noqa: BLE001 - only decides the wording of a message
            return False

    def _levels(self, name, first):
        try:
            values = sorted({str(v) for v in self.table._frame[name].to_list() if v is not None})
        except Exception:  # noqa: BLE001
            return None
        return [first] + [v for v in values if v != first] if first in values else None

    def term(self, sign: str, text: str) -> None:
        part = (sign + " " + text).strip() if sign == "-" else text
        if not text:
            return
        if text in ("1", "+1"):
            if sign == "-":
                self.stop(part, "simplydata models always keep the intercept (the starting level)")
            return
        if text == "0":
            self.stop(part, "simplydata models always keep the intercept (the starting level)")
            return
        if sign == "-":
            self.stop(part, "taking a term out of the formula is not read; leave it out of the list instead")
            return
        if text == ".":
            self.dot = True
            return
        if text.startswith("(") and text.endswith(")"):
            inner = text[1:-1]
            bars = _split(inner, "|")
            if len(bars) == 2:
                self._random(bars[0][1], bars[1][1], part)
            else:
                self.stop(part, "brackets around a sum of terms are not read")
            return
        call = _CALL.match(text)
        if call and call.group(1) == "Error":
            self.error = call.group(2).strip()
            return
        if call and call.group(1) == "s":
            pieces = [p for _, p in _split(call.group(2), ",")]
            name = self.column(pieces[0], part)
            if len(pieces) > 1:
                self.stop(part, "the options inside s() are not read; curve_for= chooses the smoothness itself "
                                "(R mgcv's REML)")
            if name:
                self.using.append(name)
                self.smooth.append(name)
            return
        if call and call.group(1) in ("cbind", "Surv", "offset", "strata", "Condition"):
            self.stop(part, f"{call.group(1)}() is not read in this place of the formula")
            return
        pieces = _split(text, "*:")
        if len(pieces) > 1:
            if "^" in text or "**" in text:
                self.stop(part, "powers of terms are not read")
                return
            names = [self.column(p, part) for _, p in pieces]
            if None in names:
                return
            joiner = " * " if "*" in [s for s, _ in pieces] else ":"
            self.using.append(joiner.join(names))
            return
        name = self.column(text, part)
        if name:
            self.using.append(name)

    def _random(self, left: str, right: str, part: str) -> None:
        if right.startswith("|"):  # (x || g)
            self.stop(part, "slopes that do not go together (||) are not offered; own_slope_for= lets them go "
                            "together, as (x | g)")
            return
        slopes = []
        for sign, piece in _split(left, "+-"):
            if piece == "1" and sign != "-":
                continue
            if piece in ("0", "1"):
                self.stop(part, "a group without its own starting level is not offered; grouped_by= always gives "
                                "each group its own starting level")
                return
            name = self.column(piece, part)
            if name:
                slopes.append(name)
        groups = [_bare(g) for _, g in _split(right, "/")]
        if any(":" in g for g in groups):
            self.stop(part, "groups made of two columns (a:b) are not read; nest them with (1 | a/b)")
            return
        self.groups.append((slopes, groups))


def _new_name(maths: str, inside: str) -> str:
    """log(hours) -> log_hours; I(hours**2) -> hours_squared."""
    inside = inside.strip()
    square = re.fullmatch(r"([\w.]+)\s*\*\*\s*2", inside)
    if not maths and square:
        return f"{square.group(1)}_squared"
    words = re.sub(r"\W+", "_", inside).strip("_")
    return f"{maths}_{words}" if maths else words


# ---------------------------------------------------------------- one formula

def _read_side(read: _Read, text: str) -> None:
    for sign, piece in _split(text, "+-"):
        read.term(sign, piece)


def _left(read: _Read, text: str):
    """The left-hand side: ("column", name), ("columns", [names]), ("cbind", k, n), ("surv", time, event) or None."""
    text = text.strip()
    if not text:
        return None
    if _bare(text) in read.columns:
        return ("column", _bare(text))
    call = _CALL.match(text)
    if call and call.group(1) == "cbind":
        pieces = [p for _, p in _split(call.group(2), ",")]
        if len(pieces) == 2:
            k = _bare(pieces[0])
            total = re.fullmatch(r"(.+?)\s*-\s*(.+)", pieces[1])
            if total and _bare(total.group(2)) == k:
                return ("cbind", k, _bare(total.group(1)))
            read.stop(text, "out_of= takes the column with the number of tries; add it first",
                      [f'table.add_column("tries", formula="{k} + {_bare(pieces[1])}")'])
            return ("cbind", k, "tries")
        read.stop(text, "cbind() with more than two columns is not read")
        return None
    if call and call.group(1) == "Surv":
        pieces = [_bare(p) for _, p in _split(call.group(2), ",")]
        if len(pieces) == 2 and all(re.fullmatch(r"[^=<>!]+", p) for p in pieces):
            return ("surv", pieces[0], pieces[1])
        read.stop(text, "Surv() with more than a time and an event column is not read")
        return None
    pieces = _split(text, "+")
    if len(pieces) > 1:
        return ("columns", [read.column(p, text) for _, p in pieces])
    return ("column", read.column(text, text))


def _show(value) -> str:
    if isinstance(value, str):
        return '"' + value.replace('"', '\\"') + '"'
    if isinstance(value, (list, tuple)):
        return "[" + ", ".join(_show(v) for v in value) + "]"
    if isinstance(value, dict):
        return "{" + ", ".join(f"{_show(k)}: {_show(v)}" for k, v in value.items()) + "}"
    return repr(value)


def _one(names):
    """One name as text, several as a list (as the words' own examples write them)."""
    names = list(dict.fromkeys(names))
    return names[0] if len(names) == 1 else names


def _translate(word, formula, given, read: _Read, params) -> dict:
    """The simplydata options a formula means for this word (the right-hand side read into read)."""
    lhs_text, _, rhs_text = formula.partition("~")
    bars = _split(rhs_text, "|")
    _read_side(read, bars[0][1])
    bar = bars[1][1] if len(bars) > 1 else None
    left = _left(read, lhs_text)
    taken = []
    if left and left[0] in ("column", "cbind", "surv"):
        taken = [left[1]] + list(left[2:])
    elif left and left[0] == "columns":
        taken = list(left[1])
    using = read.using + ([c for c in read.columns if c not in taken and c not in read.using] if read.dot else [])
    out: dict = {}

    def needs_one_column(where):
        if left is None or left[0] != "column":
            read.stop(lhs_text.strip() or formula, f"{word}() takes one column {where}")
            return None
        return left[1]

    if word in ("explain", "compare_models", "add_predicted_column"):
        if left and left[0] == "cbind":
            out["column"], out["out_of"] = left[1], left[2]
            if "outcome" in params and given.get("outcome", "numbers") == "numbers":
                out["outcome"] = "yes or no"
        elif left and left[0] == "surv":
            read.stop(lhs_text.strip(), "a survival time is explained by its own word",
                      [f'table.explain_survival(time="{left[1]}", event="{left[2]}", using={_show(_one(using))})'])
        else:
            out["column"] = needs_one_column("to explain (on the left of ~)")
        if using:
            out["using"] = _one(using)
        elif not read.groups:
            read.stop(formula, f"{word}() needs at least one column on the right of ~")
        intercept_only = [g for slopes, g in read.groups if not slopes]
        if len(read.groups) == 1:
            slopes, groups = read.groups[0]
            out["grouped_by"] = groups[0] if len(groups) == 1 else groups
            if slopes:
                out["own_slope_for"] = _one(slopes)
        elif len(read.groups) == 2 and len(intercept_only) == 2 and all(len(g) == 1 for g in intercept_only):
            out["grouped_by"], out["crossed_with"] = intercept_only[0][0], intercept_only[1][0]
        elif read.groups:
            read.stop(" + ".join(f"({' + '.join(s) or '1'} | {'/'.join(g)})" for s, g in read.groups),
                      "this mix of groups is not offered: one grouping (with own_slope_for= if you like), groups "
                      "inside groups (1 | a/b), or two crossed groupings (1 | a) + (1 | b)")
        if read.smooth:
            out["curve_for"] = _one(read.smooth)
        if read.error is not None:
            read.stop(f"Error({read.error})", "Error() belongs to an ANOVA of repeated measures",
                      [f'table.compare_averages_of("{out.get("column")}", for_each_group_in=[...], '
                       f'matched_by="{_bare(_split(read.error, "/")[0][1])}")'])
        if bar is not None:
            from .table.models import OUTCOME_SPELLINGS
            from .table.models_more import ZERO_OUTCOMES

            outcome = given.get("outcome", "numbers")
            outcome = OUTCOME_SPELLINGS.get(str(outcome).strip().lower(), outcome)
            zero = _Read(read.table, read.columns)
            _read_side(zero, bar)
            read.stops.extend(zero.stops)
            if outcome not in ZERO_OUTCOMES or word != "explain":
                read.stop(f"| {bar.strip()}", 'the part after | is the zero part of a count model with many zeros: '
                          'add outcome="counts with many zeros" (or "counts in two steps"); a precision part (R '
                          "betareg) is not offered")
            elif not zero.using:
                read.stop(f"| {bar.strip()}", "a zero part with only a starting level is not offered; "
                                              "zero_part_using= takes the columns of the zero part")
            else:
                out["zero_part_using"] = _one(zero.using)
    elif word == "compare_averages_of":
        if left and left[0] == "columns":
            out["column"] = left[1]
        else:
            out["column"] = needs_one_column("(or several joined by +) on the left of ~")
        groups = []
        for item in using:
            groups.extend(_bare(p) for _, p in _split(item, "*:"))
        groups = list(dict.fromkeys(groups))
        matched = None
        if read.error is not None:
            parts = [_bare(p) for _, p in _split(read.error, "/")]
            if len(parts) == 1:
                out["grouped_by"] = parts[0]
            else:
                matched = parts[0]
                within = [_bare(p).strip("()") for _, p in _split(parts[1], "*:+")]
                groups += [w for w in within if w not in groups]
                out["matched_by"] = matched
        if read.groups:
            read.stop(" + ".join(f"(... | {'/'.join(g)})" for _, g in read.groups),
                      "groups in brackets belong to a mixed model",
                      [f'table.explain("{out.get("column")}", using={_show(_one(using))}, '
                       f'grouped_by="{read.groups[0][1][0]}")'])
        if not groups:
            read.stop(formula, "compare_averages_of() needs the group column on the right of ~")
        elif len(groups) > 1 and matched is None:
            read.stop(rhs_text.strip(), "two group columns without Error() are an ANOVA table of a model",
                      [f'table.explain("{out.get("column")}", using="{" * ".join(groups)}", '
                       f'table_of_tests="type 2")'])
        else:
            out["for_each_group_in"] = _one(groups)
    elif word == "find_model_averages_of":
        out["column"] = needs_one_column("on the left of ~")
        if len(using) != 1:
            read.stop(rhs_text.strip(), "find_model_averages_of() takes one group column on the right of ~ "
                                        "(the other columns of the model go in using=)")
        else:
            out["for_each_group_in"] = using[0]
        if bar is not None:
            out["within_each_group_in"] = _bare(bar)
    elif word in ("explain_survival", "find_survival_over_time"):
        if left and left[0] == "surv":
            out["time"], out["event"] = left[1], left[2]
        else:
            out["time"] = needs_one_column("of times on the left of ~ (or Surv(time, event))")
        if word == "explain_survival":
            if using:
                out["using"] = _one(using)
        elif using:
            out["for_each_group_in"] = _one(using)
    elif word == "fit_dose_response":
        out["y"] = needs_one_column("(the response) on the left of ~")
        if len(using) == 1:
            out["x"] = using[0]
        else:
            read.stop(rhs_text.strip(), "fit_dose_response() takes one dose column on the right of ~ "
                                        "(for_each_group_in= gives a curve for each group)")
    elif word == "compare_to_truth":
        out["truth"] = needs_one_column("(the truth) on the left of ~")
        if len(using) == 1:
            out["test_column"] = using[0]
        else:
            read.stop(rhs_text.strip(), "compare_to_truth() takes one test column on the right of ~ "
                                        "(compare_accuracy compares two tests)")
    elif word == "compare_balanced_groups_of":
        if len(using) == 1 and not read.dot:
            out["column"] = needs_one_column("to compare on the left of ~")
            out["for_each_group_in"] = using[0]
        else:
            group = left[1] if left and left[0] == "column" else "treat"
            read.stop(formula, "this is the formula for the groups (R MatchIt treat ~ age + ...): the column to "
                               "compare goes first, the group column in for_each_group_in= and the others in "
                               "allowing_for=",
                      [f'table.compare_balanced_groups_of("the column to compare", for_each_group_in="{group}", '
                       f"allowing_for={_show(using)})"])
    elif word in ("compare_profiles_of", "explain_profiles_of", "add_axes_that_separate_groups"):
        profile = (left[1] if left and left[0] == "columns" else
                   [left[1]] if left and left[0] == "column" and left[1] in read.columns else None)
        if word == "add_axes_that_separate_groups":
            out["for_each_group_in"] = needs_one_column("(the groups) on the left of ~")
            out["columns"] = using
        else:
            if profile is None:
                read.stop(lhs_text.strip(), "columns= takes the list of the columns that make up each row's "
                                            "profile (a name for a whole table is not read)")
                out["columns"] = [...]  # shown as [Ellipsis]; replaced below
            else:
                out["columns"] = profile
            if word == "compare_profiles_of":
                if len(using) == 1:
                    out["for_each_group_in"] = using[0]
                else:
                    read.stop(rhs_text.strip(), "compare_profiles_of() takes one group column on the right of ~",
                              ['table.explain_profiles_of(columns=[...], using=' + _show(using) + ")"])
            elif using:
                out["using"] = _one(using)
    elif word == "find_variogram_of":
        out["column"] = needs_one_column("on the left of ~")
        if using:
            read.stop(rhs_text.strip(), "a variogram with a trend (universal kriging) is not offered; the right of "
                                        "~ is 1")
    return {k: v for k, v in out.items() if v is not None}


def _one_sided(word, option, value, read: _Read):
    """using="hours + breakfast", using=["hours", "C(class)"], allowing_for="~ age + educ", strata="~stype"."""
    items = [value] if isinstance(value, str) else list(value)
    for item in items:
        if not isinstance(item, str):
            return value
        text = item.strip()
        if text.startswith("~"):
            text = text[1:]
        text = text.strip()
        if text in read.columns or (text not in ("0", "1") and _is_simple(text)):
            read.using.append(_bare(text))
        else:
            _read_side(read, text)
    if read.groups or read.error is not None:
        read.stop(str(value), f"groups in brackets and Error() go in the formula itself, not in {option}=")
    if read.smooth:
        read.stop(str(value), f's(x) in {option}= is curve_for="x" (with x in using=)')
    names = read.using
    if word == "use_survey_design" or (isinstance(value, str) and len(names) == 1):
        return _one(names) if names else None
    return names


# ---------------------------------------------------------------- the hook in @friendly

def read_formula_call(word: str, sig, args, kwargs):
    """For a word in FORMULA_WORDS: if a formula was given, the (args, kwargs) of the simplydata call it means,
    printed as "In simplydata words: ..."; otherwise None."""
    table = args[0] if args else None
    frame = getattr(table, "__dict__", {}).get("_frame")
    if frame is None:
        return None
    columns = [str(c) for c in frame.columns]
    try:
        bound = sig.bind_partial(*args, **kwargs)
    except TypeError:
        return None
    given = {k: v for k, v in bound.arguments.items() if k != "self"}
    names = [k for k in sig.parameters if k != "self"]
    holder = next((k for k, v in given.items() if isinstance(v, str) and "~" in v
                   and k not in FORMULA_WORDS[word] and v not in columns), None)
    texts = [k for k in FORMULA_WORDS[word] if k in given and k != holder and
             (looks_like_formula(given[k], columns) or isinstance(given[k], (list, tuple))
              and any(looks_like_formula(v, columns) for v in given[k]))]
    if holder is None and not texts:
        return None
    read = _Read(table, columns)
    new: dict = {}
    formula = None
    if holder is not None:
        formula = given[holder]
        out = _translate(word, formula, given, read, names)
        for key, value in out.items():
            if key in given and key != holder and given[key] != value:
                raise SimplydataError(f"The formula \"{formula}\" already gives {key}={_show(value)}; give it once, "
                                      f"either in the formula or as {key}=.")
            new[key] = value
    for key in texts:
        part = _Read(table, columns)
        value = _one_sided(word, key, given[key], part)
        read.stops.extend(part.stops)
        read.steps.extend(s for s in part.steps if s not in read.steps)
        new[key] = value
    for key, value in given.items():
        if key != holder and key not in new:
            new[key] = value
    for key in [k for k in new if k not in names]:
        read.stop(f"{key}=", f"{word}() has no {key}=, which this formula asks for")
        del new[key]
    new = {k: new[k] for k in names if k in new and new[k] is not None}
    call = _written(word, new, names)
    typed = f'"{formula}"' if formula is not None else ", ".join(f"{k}={_show(given[k])}" for k in texts)
    if read.stops:
        lines = [f"simplydata reads {typed} as a formula, but cannot run this part of it:"]
        lines += [f'  "{part}": {why}.' for part, why in read.stops]
        # a step that is another call of a word (not a column made first) takes the place of this call
        steps = read.steps + ([] if any(not s.startswith(("table.add_column(", "table.turn_into_"))
                                        for s in read.steps) else [call])
        lines.append("The closest simplydata call:" if len(steps) == 1 else "The closest simplydata steps:")
        lines += [f"  {step}" for step in steps]
        raise SimplydataError("\n".join(lines))
    print(f"In simplydata words: {call}")
    return (table,), new


def _written(word: str, options: dict, names) -> str:
    parts = []
    for key, value in options.items():
        shown = "[...]" if value == [...] else _show(value)
        if not parts and key == names[0] and key in _POSITIONAL:
            parts.append(shown)
        else:
            parts.append(f"{key}={shown}")
    return f"table.{word}({', '.join(parts)})"
