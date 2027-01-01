"""Sorting, new columns, combining tables, reshaping.

Every word works on pandas and Polars tables alike, because the work is done with
narwhals. Only add_rows_from() uses each engine's own code (so that whole numbers and
decimal numbers can be stacked without fuss).

Calculator-style formulas, add_column("total", "maths + english"), are never run as
Python code. The text is read with Python's ast module and only these pieces are allowed:
column names, numbers, + - * / ** // %, brackets, a minus sign in front, the constant pi,
the functions round, abs, sqrt, log, exp, sin, cos and tan, the special functions erf,
erfc, gamma, lgamma, digamma, beta and besselJ (named and ordered as in R, worked out by
SciPy), sinc (sin(pi x) / (pi x), as NumPy), and the summary words average, median, total, smallest, biggest and count.
Everything else is refused with a friendly message. Rules in
add_group_column(rules=) are read by the shared condition reader in conditions.py (the
same one keep_rows_where() uses), with comparisons, and / or / not, in [...] and is empty added.

A few words need each engine's own code, because narwhals has no common word for them:
the ISO week number, splitting text into columns, pulling out part of a text with a
pattern, and rolling medians / smallest / biggest values. Both versions are tested
against plain pandas.
"""

from __future__ import annotations

from .._typing import _Same

import ast
import datetime as _dt
import keyword
import math
import numbers
import re
import warnings

import narwhals as nw

from .. import _zone_clock
from .._data import load_native
from .._errors import SimplydataError, choice_error, column_error, friendly, suggest
from .._errors import SimplydataTypeError

# ---------------------------------------------------------------------------- formulas

FORMULA_HELP = (
    "A formula can use:\n"
    "  column names               marks, hours  (names with spaces go in backticks: `max temp`)\n"
    "  numbers                    2, 100, 0.5\n"
    "  + - * /                    add, subtract, multiply, divide\n"
    "  **                         power: height ** 2\n"
    "  //  %                      whole-number division and remainder\n"
    "  ( )                        brackets\n"
    "  round(x)  round(x, 1)      round, or round to 1 decimal place\n"
    "  abs(x)  sqrt(x)            size without the minus sign, square root\n"
    "  log(x)  log(x, 10)         natural log, log to base 10\n"
    "  exp(x)                     e to the power x\n"
    "  sin(x)  cos(x)  tan(x)     sine, cosine, tangent (x in radians); pi is 3.14159...\n"
    "  erf(x)  erfc(x)            error function, and 1 - erf(x)\n"
    "  gamma(x)  lgamma(x)        gamma function, and the log of its size (as R)\n"
    "  digamma(x)  beta(a, b)     digamma function, beta function (as R)\n"
    "  besselJ(x, nu)             Bessel function of the first kind, order nu (as R)\n"
    "  sinc(x)                    sin(pi x) / (pi x), and 1 at x = 0 (as NumPy sinc)\n"
    "  log10(x)  log2(x)          log to base 10, and log to base 2 (as NumPy)\n"
    "  log1p(x)                   log(1 + x), exact also for x near 0 (as NumPy)\n"
    "  floor(x)  ceil(x)          round down, round up to a whole number\n"
    "  sign(x)  cbrt(x)           -1, 0 or 1 for the sign, and the cube root\n"
    "  arcsin(x)  arccos(x)       the angle (in radians) whose sine or cosine is x; arctan(x) too\n"
    "  arctan2(y, x)              the angle of the point (x, y), from -pi to pi\n"
    "  bessel_j(1, x)  erfinv(x)  most maths functions of numbers.take_function, by formula name (_ for spaces),\n"
    "                             SciPy name or SymPy name; sdata.help(\"take_function\") lists them\n"
    "  add_working_days(d, 10)    the date 10 working days (Monday to Friday) after a date column\n"
    "  count_working_days(a, b)   working days from date a up to (not counting) date b\n"
    "                             (both take skipping_dates=['2026-12-25'] to leave out holidays too)\n"
    "  make_date(y, m, d)         the date of a year, month and day (columns or whole numbers)\n"
    "  length(x)                  how many characters the text in a column has\n"
    "  count_text(x, \";\")         how many times a piece of text is in the text of a column\n"
    "  is_a_finite_number(x)      True for a number that is not inf, -inf or empty, False otherwise\n"
    "  a if yes_no else b         a where the yes or no column yes_no is True, b where it is False\n"
    "  average(x)  median(x)      summary words: one value for the whole column,\n"
    "  total(x)  count(x)         or for each group with for_each_group_in=\n"
    "  smallest(x)  biggest(x)    (count counts the cells that are not empty)\n"
    'Example: table.add_column("marks_per_hour", "marks / hours")   (with sdata.get_example("marks"))\n'
    'Example: table.add_column("share", "marks / total(marks) * 100", for_each_group_in="class")'
)

FUNCTIONS = {"round": (1, 2), "abs": (1, 1), "sqrt": (1, 1), "log": (1, 2), "exp": (1, 1),
             "sin": (1, 1), "cos": (1, 1), "tan": (1, 1), "erf": (1, 1), "erfc": (1, 1), "gamma": (1, 1),
             "lgamma": (1, 1), "digamma": (1, 1), "beta": (2, 2), "besselJ": (2, 2), "sinc": (1, 1),
             # families for 100 %, batches 1-2 (approved by Manish 2026-11-28): NumPy log10, log1p, sign, cbrt,
             # floor and ceil (Polars log10, log1p, sign, cbrt, floor, ceil)
             "log10": (1, 1), "log2": (1, 1),
             "log1p": (1, 1), "sign": (1, 1), "cbrt": (1, 1), "floor": (1, 1), "ceil": (1, 1),
             # the inverse trigonometric functions are NumPy's own (NIST Roszman1 needs arctan); R's names work too
             "arcsin": (1, 1), "arccos": (1, 1), "arctan": (1, 1), "arctan2": (2, 2)}
# functions worked out with SciPy / NumPy on the numbers themselves (narwhals has no word for them)
SPECIAL_FUNCTIONS = ("tan", "erf", "erfc", "gamma", "lgamma", "digamma", "beta", "besselJ", "sinc",
                     "log10", "log2", "log1p", "sign", "cbrt", "floor", "ceil", "arcsin", "arccos", "arctan", "arctan2")
# working days in formulas (families for 100 %, batches 1-2): add_working_days(sent, 10) is Polars
# dt.add_business_days(10, roll="forward") (NumPy busday_offset(roll="forward")); count_working_days(start, end) is
# Polars business_day_count (NumPy busday_count): Monday to Friday, the end date not counted
DATE_FUNCTIONS = {"add_working_days": 2, "count_working_days": 2}
# real-chains names (approved by Manish 2026-11-30): make_date(year, month, day) is Polars pl.date(y, m, d) (R lubridate
# make_date, pandas to_datetime(df[["year", "month", "day"]])), worked out by Polars on both engines
FUNCTION_SPELLINGS = {"besselj": "besselJ",  # both spellings work
                      "asin": "arcsin", "acos": "arccos", "atan": "arctan", "atan2": "arctan2"}
# families for 100 %, batches 7-9 (plan section 2.3, approved by Manish 2026-11-28): every maths function of
# numbers.take_function by its formula name, its library name or SymPy's name (bessel_j(1, x), erfinv(x), Ei(x)),
# from the one name table (_maths_functions.py), worked out by SciPy or NumPy on the numbers. Without brackets
# these names stay column names and values to find, as before (y0, k1, agm ...).
from .._maths_functions import FORMULA_SIZES as _TABLE_SIZES, formula_hint  # noqa: E402

TABLE_FUNCTIONS = tuple(name for name in _TABLE_SIZES if name not in FUNCTIONS)
FUNCTIONS.update({name: _TABLE_SIZES[name] for name in TABLE_FUNCTIONS})
SPECIAL_FUNCTIONS = SPECIAL_FUNCTIONS + TABLE_FUNCTIONS
CONSTANTS = {"pi": math.pi}
# text functions (tables phase, batch 3): how many things inside the brackets. length(name) is pandas str.len() and
# Polars str.len_chars(); count_text(notes, ";") is pandas str.count(re.escape(";")) and Polars
# str.count_matches(";", literal=True)
TEXT_FUNCTIONS = {"length": 1, "count_text": 2}
# summary words inside formulas -> the narwhals method that works them out
SUMMARY_WORDS = {"average": "mean", "median": "median", "total": "sum",
                 "smallest": "min", "biggest": "max", "count": "count"}
# names people bring from other tools -> the simplydata word
OTHER_TOOL_NAMES = {"mean": "average", "avg": "average", "sum": "total", "min": "smallest",
                    "max": "biggest", "n": "count", "len": "length", "nchar": "length", "str_length": "length",
                    "len_chars": "length", "str_len": "length", "str_count": "count_text",
                    "count_matches": "count_text", "busday_offset": "add_working_days",
                    "add_business_days": "add_working_days", "busday_count": "count_working_days",
                    "business_day_count": "count_working_days", "is_finite": "is_a_finite_number",
                    "date": "make_date", "make_datetime": "make_date", "ISOdate": "make_date",
                    "isfinite": "is_a_finite_number",
                    "gammaln": "lgamma", "loggamma": "lgamma", "psi": "digamma", "jv": "bessel_j",
                    "power": "**", "pow": "**"}
MAX_FORMULA_LENGTH = 500
MAX_SKIPPED_LETTERS = 15_000  # the dates of skipping_dates=[...] in a formula (batch 32 review)
_SKIPPING_LIST = re.compile(r"skipping_dates\s*=\s*\[[^\]]*\]")

KEEP_CHOICES = {
    "matching rows": "inner",
    "all rows from this table": "left",
    "all rows from the other table": "right",
    "all rows from both": "full",
    "every combination": "cross",  # tables phase, batch 3: a cross join (more_table_words_3.py)
}
JOIN_SUFFIX = "_other"
# pandas merge(how=) and Polars join(how=) values: how= runs as keep= with a note once
HOW_TO_KEEP = {"inner": "matching rows", "left": "all rows from this table", "right": "all rows from the other table",
               "outer": "all rows from both", "full": "all rows from both", "cross": "every combination"}
# join_with(check_that=): the pandas merge(validate=) and Polars join(validate=) value of each check
CHECK_THAT = {
    "each row has one match": ("many_to_one", "m:1"),
    "each key appears once in both": ("one_to_one", "1:1"),
    "each key appears once here": ("one_to_many", "1:m"),
}
MATCH_COLUMN = "found in"  # join_with(with_match_column=True)
_PAIRED = 'using={"name": "student"}: this table\'s column, then the other table\'s column'
_CHECKS = 'check_that="each row has one match" (or "each key appears once in both", "each key appears once here")'
JOIN_POINTERS = {"left_on": _PAIRED, "right_on": _PAIRED, "validate": _CHECKS, "relationship": _CHECKS,
                 "indicator": 'with_match_column=True, which adds a column "found in"',
                 # tables phase, batch 3: pandas merge_asof / Polars join_asof options
                 "direction": 'match="nearest before" (or "nearest after", "nearest")',
                 "strategy": 'match="nearest before" (or "nearest after", "nearest")',
                 "tolerance": 'within="2 days" (with match=)'}
# sort_by: pandas sort_values(ascending=) means the opposite of biggest_first=, so it points and never runs
SORT_POINTERS = {"ascending": "biggest_first= with the opposite value: ascending=False is biggest_first=True, and "
                              "ascending=[True, False] is biggest_first=[False, True]"}
# spread_into_columns(show=): the house measure names, and the narwhals pivot(aggregate_function=) of each
SPREAD_SHOWS = {"average": "mean", "total": "sum", "median": "median", "smallest": "min", "biggest": "max",
                "count": "len"}
# pandas aggfunc= and Polars aggregate_function= values, run as show= with a note once
SPREAD_OTHER_SHOWS = {"mean": "average", "sum": "total", "min": "smallest", "max": "biggest"}


# replace_text_in(capitals_matter=False): the signs that have a meaning in a pattern, in Python re and Rust regex
_PATTERN_SIGNS = re.compile(r"[\\.^$|?*+()\[\]{}]")


def _value_note(key: str, text: str) -> None:
    """One line, once per session, when a value from another tool runs as the simplydata value."""
    from .._errors import _NOTED

    if key in _NOTED:
        return
    _NOTED.add(key)
    print(text)


def _formula_error(problem: str) -> SimplydataError:
    return SimplydataError(f"{problem}\n\n{FORMULA_HELP}")


def _is_number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _divide(top, bottom, how="/"):
    """Divide, but give an empty cell when dividing by zero."""
    if how == "/":
        result = top / bottom
    elif how == "//":
        result = top // bottom
    else:
        result = top % bottom
    return nw.when(bottom != 0).then(result)


def special_function(name: str, *values):
    """erf(x), gamma(x), beta(a, b), besselJ(x, nu) ... on NumPy arrays, with SciPy.

    Names and the order of the inputs are those of R: lgamma is the log of the size of
    gamma (SciPy gammaln), besselJ(x, nu) is SciPy jv(nu, x).
    """
    import numpy as np
    from scipy import special

    values = [np.asarray(v, dtype=float) for v in values]
    with np.errstate(all="ignore"):
        if name == "tan":
            return np.tan(values[0])
        if name == "beta":
            return special.beta(values[0], values[1])
        if name == "besselJ":
            return special.jv(values[1], values[0])
        if name == "sinc":
            return np.sinc(values[0])
        if name in ("log10", "log2", "log1p", "sign", "cbrt", "floor", "ceil", "arcsin", "arccos", "arctan",
                    "arctan2"):
            return getattr(np, name)(*values)  # NumPy's functions of the same names
        if name in TABLE_FUNCTIONS:  # the maths family (families for 100 %, batches 7-9)
            from .._maths_functions import formula_value

            return formula_value(name, *values)
        found = {"erf": special.erf, "erfc": special.erfc, "gamma": special.gamma,
                 "lgamma": special.gammaln, "digamma": special.digamma}[name]
        return found(values[0])




def _names_said(names) -> str:
    """"marks" or the columns "marks", "hours": column names in a sentence."""
    quoted = ", ".join(f'"{n}"' for n in names)
    return f"the column {quoted}" if len(names) == 1 else f"the columns {quoted}"


class _NoValue:
    """value= not given (None is a value: an empty column)."""

    def __repr__(self):
        return "not given"


_NO_VALUE = _NoValue()

class _FormulaReader:
    """Turns formula text into a narwhals expression. The text is never run.

    After read():
      used         every column the formula names
      number_used  the columns that must hold numbers (count(name) may count text)
      summaries    (temporary column, expression inside, summary word) for each summary
                   word such as total(marks); _apply_summaries() works them out
    """

    def __init__(self, text, columns):
        self.text = text
        self.columns = list(columns)
        self.used: list = []
        self.number_used: list = []
        self.placeholders: dict = {}
        self.summaries: list = []
        self.specials: list = []  # (temporary column, expressions inside, function name)
        self.steps: list = []  # summaries and special functions, inner ones first
        self.text_used: list = []  # the columns length() and count_text() need to hold text
        self.yes_no_used: list = []  # the columns "a if took_resit else b" needs to hold True or False (batch 31)
        self.angles: list = []  # (sin, cos or tan; the expression in its brackets) for the note about degrees
        self._in_summary = False

    def _error(self, problem):
        return _formula_error(problem)

    def _no_column_error(self):
        return self._error(
            "The formula has no column in it. For the same value in every row use value=,\n"
            'for example table.add_column("school", value="Hill School").'
        )

    def _what(self):
        return "formula"

    def read(self):
        text = self.text
        what = self._what()
        if not isinstance(text, str) or not text.strip():
            raise self._error(f'The {what} should be some text, for example "marks / hours".')
        # review of batch 32: the dates of skipping_dates=[...] do not count towards the length, so a year of public
        # holidays fits (the lists themselves are at most MAX_SKIPPED_LETTERS letters)
        lists = _SKIPPING_LIST.findall(text)
        if len(_SKIPPING_LIST.sub("skipping_dates=[]", text)) > MAX_FORMULA_LENGTH:
            raise self._error(f"That {what} is very long. Keep it under {MAX_FORMULA_LENGTH} letters (the dates in "
                              "skipping_dates=[...] are not counted).")
        if sum(map(len, lists)) > MAX_SKIPPED_LETTERS:
            raise self._error(f"The skipping_dates= lists are very long. Keep them under {MAX_SKIPPED_LETTERS:,} "
                              "letters (about 1,000 dates).")

        def backtick(match):
            name = match.group(1)
            if name not in self.columns:
                raise column_error(name, self.columns)
            return self._placeholder(name)

        text = re.sub(r"`([^`]*)`", backtick, text)
        if "`" in text:
            raise self._error(
                "A backtick ` is missing. Put a column name with spaces between two backticks: `max temp`."
            )
        text = text.replace("×", "*").replace("÷", "/").replace("−", "-")
        # columns named like Python words (for example "class") still work without backticks;
        # text in quotes (in rules: class == "A") is left alone
        for name in self.columns:
            if isinstance(name, str) and keyword.iskeyword(name):
                pattern = rf"""('[^']*'|"[^"]*")|(?<![\w.]){re.escape(name)}(?!\w)"""
                text = re.sub(pattern, lambda m, n=name: m.group(1) or self._placeholder(n), text)
        try:
            tree = ast.parse(text.strip(), mode="eval")
        except SyntaxError:
            raise self._error(
                f'simplydata cannot read the {what} "{self.text}". Check the brackets and signs.'
            ) from None
        except (ValueError, RecursionError, MemoryError):
            raise self._error(f'simplydata cannot read the {what} "{self.text}".') from None
        expr = self._top(tree.body)
        if not self.used:
            raise self._no_column_error()
        return expr

    def _top(self, node):
        return self._node(node)

    def _placeholder(self, name):
        key = f"_simplydata_column_{len(self.placeholders)}_"
        self.placeholders[key] = name
        return key

    def _snippet(self, node):
        text = ast.unparse(node)
        for key, name in self.placeholders.items():
            text = text.replace(key, f"`{name}`")
        return text

    def _column_name(self, node):
        """The column a bare name stands for, or None."""
        if isinstance(node, ast.Name):
            if node.id in self.placeholders:
                return self.placeholders[node.id]
            if node.id in self.columns:
                return node.id
        return None

    def _column(self, name, needs_number=True):
        if name not in self.used:
            self.used.append(name)
        if needs_number and name not in self.number_used:
            self.number_used.append(name)
        return nw.col(name)

    def _node(self, node):
        if isinstance(node, ast.Constant):
            if not _is_number(node.value):
                raise self._error(
                    f"{node.value!r} is not allowed in a {self._what()}: only numbers and column names are."
                )
            return nw.lit(node.value)
        if isinstance(node, ast.Name):
            name = self._column_name(node)
            if name is not None:
                return self._column(name)
            if node.id in CONSTANTS:
                return nw.lit(CONSTANTS[node.id])
            if (node.id in FUNCTIONS and node.id not in TABLE_FUNCTIONS) or node.id in SUMMARY_WORDS:
                raise self._error(f"{node.id} needs brackets after it, for example {node.id}(marks).")
            raise column_error(node.id, self.columns)
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
            inner = self._node(node.operand)
            return -inner if isinstance(node.op, ast.USub) else inner
        if isinstance(node, ast.BinOp):
            op = node.op
            if isinstance(op, ast.BitXor):
                raise self._error("For a power use ** instead of ^, for example height ** 2.")
            kinds = (ast.Add, ast.Sub, ast.Mult, ast.Div, ast.FloorDiv, ast.Mod, ast.Pow)
            if not isinstance(op, kinds):
                raise self._error(f'The sign in "{self._snippet(node)}" is not allowed in a {self._what()}.')
            left, right = self._node(node.left), self._node(node.right)
            if isinstance(op, ast.Add):
                return left + right
            if isinstance(op, ast.Sub):
                return left - right
            if isinstance(op, ast.Mult):
                return left * right
            if isinstance(op, ast.Div):
                return _divide(left, right, "/")
            if isinstance(op, ast.FloorDiv):
                return _divide(left, right, "//")
            if isinstance(op, ast.Mod):
                return _divide(left, right, "%")
            return left.cast(nw.Float64) ** right.cast(nw.Float64)
        if isinstance(node, ast.Call):
            return self._call(node)
        if isinstance(node, ast.IfExp):  # families for 100 %, batch 31 (T15): Python's own "a if yes_no else b"
            return self._if_else(node)
        if isinstance(node, ast.Attribute):
            raise self._error(
                f'"{self._snippet(node)}" is not allowed: a {self._what()} cannot use a dot after a name.'
            )
        if isinstance(node, (ast.Compare, ast.BoolOp)) or (isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not)):
            raise self._error(
                f'"{self._snippet(node)}" is a condition (yes or no), which a formula cannot use.\n'
                'Conditions go in rules=, for example table.add_group_column("result", rules={"marks >= 60": "pass"}, '
                'otherwise="fail").'
            )
        raise self._error(f'"{self._snippet(node)}" is not allowed in a {self._what()}.')

    def _if_else(self, node):
        """ "resit if took_resit else marks": the first value where the yes or no column is True, the second where it
        is False, and an empty cell where it is empty (narwhals when/then/otherwise: pandas Series.where, Polars
        when/then/otherwise, as Polars Series.zip_with)."""
        test = node.test
        column = self._column_name(test)
        if column is not None:
            condition = self._column(column, needs_number=False)
            if column not in self.yes_no_used:
                self.yes_no_used.append(column)
        elif isinstance(test, ast.Call) and isinstance(test.func, ast.Name) and test.func.id == "is_a_finite_number":
            condition = self._call(test)
        else:
            raise self._error(f'After "if" comes a column of yes or no values (True or False), such as "resit if '
                              f'took_resit else marks", or is_a_finite_number(marks); "{self._snippet(test)}" is '
                              "neither. A written condition such as marks < 40 goes in rules=: "
                              'table.add_group_column("result", rules={"marks >= 60": "pass"}, otherwise="fail").')
        yes, no = self._node(node.body), self._node(node.orelse)
        return nw.when(~condition.is_null()).then(nw.when(condition).then(yes).otherwise(no))

    def _finite(self, node):
        """is_a_finite_number(marks): True for a number that is not inf, -inf or empty (narwhals is_finite: pandas
        and NumPy isfinite, Polars is_finite), False otherwise, never empty."""
        if node.keywords or len(node.args) != 1 or isinstance(node.args[0], ast.Starred):
            raise self._error("is_a_finite_number() takes one column, for example is_a_finite_number(marks).")
        inner = self._node(node.args[0])
        return inner.cast(nw.Float64).is_finite().fill_null(False)

    def _call(self, node):
        if isinstance(node.func, ast.Name) and node.func.id == "is_a_finite_number":  # batch 31 (T10)
            return self._finite(node)
        if isinstance(node.func, ast.Name) and node.func.id in SUMMARY_WORDS:
            return self._summary(node)
        if isinstance(node.func, ast.Name) and node.func.id in TEXT_FUNCTIONS:
            return self._text_function(node)
        if isinstance(node.func, ast.Name) and node.func.id in DATE_FUNCTIONS:
            return self._working_days(node)
        if isinstance(node.func, ast.Name) and node.func.id == "make_date":
            return self._make_date(node)
        if isinstance(node.func, ast.Name) and node.func.id in FUNCTION_SPELLINGS:
            node.func.id = FUNCTION_SPELLINGS[node.func.id]
        if not isinstance(node.func, ast.Name) or node.func.id not in FUNCTIONS:
            name = node.func.id if isinstance(node.func, ast.Name) else self._snippet(node.func)
            if OTHER_TOOL_NAMES.get(name) == "**":
                hint = " For a power write x ** 2."
            elif name in OTHER_TOOL_NAMES:
                hint = f" In simplydata it is called {OTHER_TOOL_NAMES[name]}()."
            else:
                guess = suggest(name, [*FUNCTIONS, *SUMMARY_WORDS], n=1)
                hint = formula_hint(name, FUNCTIONS) or (f" Did you mean {guess[0]}()?" if guess else "")
            raise self._error(f'"{name}()" is not allowed in a {self._what()}.{hint}')
        name = node.func.id
        if node.keywords or any(isinstance(a, ast.Starred) for a in node.args):
            raise self._error(f"Write {name}() simply, like {name}(marks).")
        low, high = FUNCTIONS[name]
        if not low <= len(node.args) <= high:
            needs = "one thing" if high == 1 else "two things" if low == 2 else "one or two things"
            given = f"{len(node.args)} thing" + ("" if len(node.args) == 1 else "s")
            raise self._error(f"{name}() was given {given} inside the brackets; it takes {needs}.")
        if name in SPECIAL_FUNCTIONS:
            inside = [self._node(a) for a in node.args]
            if name == "tan":
                self.angles.append((name, inside[0]))
            key = f"_simplydata_special_{len(self.steps)}_"
            self.specials.append((key, inside, name))
            self.steps.append(("special", key, inside, name))
            return nw.col(key)
        inner = self._node(node.args[0])
        if name == "abs":
            return inner.abs()
        if name == "sqrt":
            return inner.cast(nw.Float64).sqrt()
        if name == "exp":
            return inner.cast(nw.Float64).exp()
        if name in ("sin", "cos"):
            self.angles.append((name, inner))
        if name == "sin":
            return inner.cast(nw.Float64).sin()
        if name == "cos":
            return inner.cast(nw.Float64).cos()
        second = node.args[1] if len(node.args) == 2 else None
        if second is not None and not (isinstance(second, ast.Constant) and _is_number(second.value)):
            raise self._error(
                f"The second thing in {name}() must be a plain number, for example {name}(marks, 1)."
            )
        if name == "round":
            digits = 0 if second is None else second.value
            if not isinstance(digits, int) or digits < 0:
                raise self._error("round(x, 1) needs a whole number of decimal places, like 0, 1 or 2.")
            # Halves go to the even number (2.5 -> 2, 3.5 -> 4), like R, NumPy and the
            # IEEE standard. This avoids a small upward bias when many values are rounded.
            return inner.round(digits)
        if second is None:  # log
            return inner.cast(nw.Float64).log()
        if second.value <= 0 or second.value == 1:
            raise self._error("The base of log() must be a positive number other than 1, for example log(x, 10).")
        return inner.cast(nw.Float64).log(base=float(second.value))

    def _text_function(self, node):
        """length(name) and count_text(notes, ";"): a number for the text in each row (tables phase, batch 3)."""
        name = node.func.id
        example = 'length(name)' if name == "length" else 'count_text(genes, ";")'
        if node.keywords or any(isinstance(a, ast.Starred) for a in node.args) or len(node.args) != TEXT_FUNCTIONS[name]:
            what = "one column" if name == "length" else "a column and a piece of text in quotes"
            raise self._error(f"{name}() takes {what}, for example {example}.")
        column = self._column_name(node.args[0])
        if column is None:
            raise self._error(f"The first thing in {name}() is a column of text, for example {example}.")
        inner = self._column(column, needs_number=False)
        if column not in self.text_used:
            self.text_used.append(column)
        if name == "length":
            return inner.cast(nw.String).str.len_chars()  # pandas str.len(), Polars str.len_chars()
        piece = node.args[1]
        if not (isinstance(piece, ast.Constant) and isinstance(piece.value, str) and piece.value):
            raise self._error(f"The second thing in count_text() is the piece of text to count, in quotes, for "
                              f"example {example}.")
        key = f"_simplydata_special_{len(self.steps)}_"
        self.specials.append((key, [inner], name))
        self.steps.append(("count_text", key, inner, piece.value))
        return nw.col(key)

    def _working_days(self, node):
        """add_working_days(sent, 10) and count_working_days(start, end): dates and working days (Monday to
        Friday), worked out by Polars on both engines (families for 100 %, batches 1-2)."""
        name = node.func.id
        example = "add_working_days(sent, 10)" if name == "add_working_days" else "count_working_days(start, end)"
        if any(isinstance(a, ast.Starred) for a in node.args) or len(node.args) != 2 or any(
                k.arg != "skipping_dates" for k in node.keywords):
            what = "a date column and a number of days" if name == "add_working_days" else "two date columns"
            other = [k.arg for k in node.keywords if k.arg == "holidays"]
            hint = " holidays= is skipping_dates= in simplydata." if other else ""
            raise self._error(f"{name}() takes {what}, for example {example}; skipping_dates=[\"2026-12-25\"] leaves "
                              f"out dates too.{hint}")
        if len(node.keywords) > 1:  # review of batch 32: Python's own reader keeps both, so say it plainly
            raise self._error(f"skipping_dates= is given {len(node.keywords)} times in {name}(); give it once, with "
                              "all the dates in one list.")
        skipped = None
        if node.keywords:  # batch 32 (S5): skipping_dates=["2026-12-25", ...] inside the formula
            given = node.keywords[0].value
            if not (isinstance(given, (ast.List, ast.Tuple)) and given.elts and all(
                    isinstance(e, ast.Constant) and isinstance(e.value, str) for e in given.elts)):
                raise self._error(f'skipping_dates= in {name}() needs a list of dates in quotes, for example '
                                  f"{example[:-1]}, skipping_dates=['2026-12-25', '2026-12-26']).")
            from .._dates import read_skipping_dates

            skipped = read_skipping_dates([e.value for e in given.elts], name)
        first = self._column_name(node.args[0])
        if first is None:
            raise self._error(f"The first thing in {name}() is a column of dates, for example {example}.")
        inside = [first]
        second = node.args[1]
        if name == "count_working_days":
            other = self._column_name(second)
            if other is None:
                raise self._error(f"count_working_days() takes two date columns, for example {example}.")
            inside.append(other)
        elif isinstance(second, ast.Constant) and isinstance(second.value, int) and not isinstance(second.value,
                                                                                                     bool):
            inside.append(second.value)
        elif self._column_name(second) is not None:
            inside.append(self._column_name(second))
        else:
            raise self._error(f"The second thing in add_working_days() is a whole number of days or a column of "
                              f"them, for example {example}.")
        for item in inside:
            if isinstance(item, str):
                self._column(item, needs_number=False)
        if skipped is not None:
            inside.append(skipped)  # the third item: the days to leave out (NumPy datetime64[D])
        key = f"_simplydata_special_{len(self.steps)}_"
        self.specials.append((key, [], name))
        self.steps.append(("working_days", key, inside, name))
        return nw.col(key)

    def _make_date(self, node):
        """make_date(year, month, day): the date from three columns or whole numbers (Polars pl.date, as R lubridate
        make_date and pandas to_datetime(df[["year", "month", "day"]])); an empty part gives an empty date."""
        example = "make_date(year, month, day)"
        if node.keywords or any(isinstance(a, ast.Starred) for a in node.args) or len(node.args) != 3:
            raise self._error(f"make_date() takes the year, the month and the day, each a column or a whole number, "
                              f"for example {example} or make_date(year, month, 1).")
        inside = []
        for what, arg in zip(("year", "month", "day"), node.args):
            column = self._column_name(arg)
            if column is not None:
                self._column(column, needs_number=False)
                inside.append(column)
            elif isinstance(arg, ast.Constant) and isinstance(arg.value, int) and not isinstance(arg.value, bool):
                inside.append(arg.value)
            else:
                raise self._error(f"The {what} in make_date() is a column or a whole number, for example {example}.")
        if not any(isinstance(item, str) for item in inside):
            raise self._error(f"make_date() needs at least one column, for example {example}.")
        key = f"_simplydata_special_{len(self.steps)}_"
        self.specials.append((key, [], "make_date"))
        self.steps.append(("make_date", key, inside, "make_date"))
        return nw.col(key)

    def _summary(self, node):
        """average(marks), total(marks) ...: one value for the whole column (or each group)."""
        name = node.func.id
        if self._in_summary:
            raise self._error(f"{name}() cannot be inside another summary word. Use one at a time, like total(marks).")
        if node.keywords or len(node.args) != 1 or isinstance(node.args[0], ast.Starred):
            raise self._error(f"{name}() takes one column, for example {name}(marks).")
        arg = node.args[0]
        self._in_summary = True
        try:
            column = self._column_name(arg)
            if name == "count" and column is not None:
                inner = self._column(column, needs_number=False)  # count may count text cells
            else:
                inner = self._node(arg)
        finally:
            self._in_summary = False
        key = f"_simplydata_summary_{len(self.steps)}_"
        self.summaries.append((key, inner, name))
        self.steps.append(("summary", key, inner, name))
        return nw.col(key)


_IN_DEGREES = {"sin": "sine_of_degrees", "cos": "cosine_of_degrees", "tan": "tangent_of_degrees"}


def _degrees_note(frame, angles):
    """A note for each of sin, cos and tan in a formula whose numbers look like degrees (30, 45, 60, 90)."""
    from .._maths_functions import looks_like_degrees

    for name in _IN_DEGREES:
        if any(looks_like_degrees(frame.select(inner.cast(nw.Float64).alias("angle"))["angle"].to_numpy())
               for used, inner in angles if used == name):
            print(f"Note: {name}() reads its numbers as radians (a full turn is 2 * pi), and these look like degrees. "
                  f"For degrees write {_IN_DEGREES[name]}() instead.")


def _apply_summaries(frame, reader, keys):
    """Add the summary and special-function columns a formula asked for (summaries per group
    when keys are given), inner ones first, so gamma(total(x)) and total(gamma(x)) both work.

    Gives (frame, temporary column names to drop afterwards). Empty cells are left out of
    every summary, as in pandas and Polars: count() counts only the cells that are filled.
    A special function gives an empty cell where its answer is not a number.
    """
    import numpy as np

    temporary = []
    for kind, key, inner, word in reader.steps:
        if kind == "working_days":  # add_working_days(sent, 10), count_working_days(start, end)
            frame = _working_days(frame, key, inner, word)
            temporary.append(key)
            continue
        if kind == "make_date":  # make_date(year, month, day)
            frame = _make_date(frame, key, inner)
            temporary.append(key)
            continue
        if kind == "count_text":  # count_text(notes, ";"): word is the piece of text
            frame = _count_text(frame.with_columns(inner.cast(nw.String).alias(key + "in_")), key + "in_", key, word)
            temporary += [key + "in_", key]
            continue
        if kind == "summary":
            frame = frame.with_columns(inner.alias(key + "in_"))
            expr = getattr(nw.col(key + "in_"), SUMMARY_WORDS[word])()
            frame = frame.with_columns((expr.over(*keys) if keys else expr).alias(key))
            temporary += [key + "in_", key]
            continue
        frame = nw.maybe_reset_index(frame)
        names = [f"{key}in{i}_" for i in range(len(inner))]
        frame = frame.with_columns(e.cast(nw.Float64).alias(n) for e, n in zip(inner, names))
        arrays = [np.asarray(frame[n].to_numpy(), dtype=float) for n in names]
        values = special_function(word, *arrays)
        frame = frame.with_columns(nw.new_series(key, values, nw.Float64, backend=frame.implementation))
        frame = frame.with_columns(nw.col(key).fill_nan(None))
        temporary += names + [key]
    return frame, temporary


def _working_days(frame, key, inside, word):
    """add_working_days(sent, 10): Polars dt.add_business_days(10, roll="forward") (NumPy busday_offset with
    roll="forward": a date on a weekend first moves to the Monday); count_working_days(start, end): Polars
    business_day_count (NumPy busday_count). Polars works it out on a pandas table too, so both engines give one
    answer. An empty date gives an empty cell."""
    import polars as pl

    native = frame.to_native()
    polars = frame.implementation.is_polars()
    columns = [c for c in inside if isinstance(c, str)]
    data = native.select(columns) if polars else pl.from_pandas(native[columns])
    for c in columns:
        if word == "count_working_days" or c == inside[0]:
            if data.schema[c] not in (pl.Date,) and not isinstance(data.schema[c], pl.Datetime):
                raise SimplydataError(f'{word}() needs dates in "{c}". If it holds dates written as text, first '
                                      f'write table.turn_into_dates("{c}").')
    # batch 32 (S5): skipping_dates= gives Polars the days to leave out (holidays=, as NumPy busdaycalendar)
    holidays = [d.item() for d in inside[2]] if len(inside) > 2 else []
    if word == "add_working_days":
        days = pl.col(inside[1]) if isinstance(inside[1], str) else inside[1]
        expr = pl.col(inside[0]).dt.add_business_days(days, holidays=holidays, roll="forward")
    else:
        expr = pl.business_day_count(pl.col(inside[0]).cast(pl.Date), pl.col(inside[1]).cast(pl.Date),
                                     holidays=holidays).cast(pl.Int64)
    values = data.select(expr.alias(key))[key]
    if not polars:
        values = _zone_clock._back_to_pandas(values, native.index)
    return frame.with_columns(nw.from_native(values, series_only=True).alias(key))


def _whole_months(frame, name, end, start):
    """add_column(by_subtracting=[end, start], counted_in="months"): whole calendar months from start to end, counted
    as an age is (R lubridate interval(start, end) %/% months(1)): the months between the two dates, one less when
    the day and time of the end come before those of the start (31 January to 28 February is 0). Counted towards
    zero, so end before start gives minus the months from end to start. Worked out by Polars on both engines."""
    import polars as pl

    native = frame.to_native()
    polars = frame.implementation.is_polars()
    data = native.select([end, start]) if polars else pl.from_pandas(native[[end, start]])

    def parts(column):
        c = pl.col(column)
        if data.schema[column] == pl.Date:
            c = c.cast(pl.Datetime("us"))
        within = (c.dt.day().cast(pl.Int64) * 86_400_000_000 + c.dt.hour().cast(pl.Int64) * 3_600_000_000
                  + c.dt.minute().cast(pl.Int64) * 60_000_000 + c.dt.second().cast(pl.Int64) * 1_000_000
                  + c.dt.microsecond().cast(pl.Int64))
        return c.dt.year().cast(pl.Int64) * 12 + c.dt.month().cast(pl.Int64), within

    (e_month, e_rest), (s_month, s_rest) = parts(end), parts(start)
    raw = e_month - s_month
    forward = pl.col(end).cast(pl.Datetime("us")) >= pl.col(start).cast(pl.Datetime("us"))
    months = pl.when(forward).then(raw - (e_rest < s_rest).cast(pl.Int64)).otherwise(
        raw + (s_rest < e_rest).cast(pl.Int64))
    values = data.select(months.alias(name))[name]
    if not polars:
        values = _zone_clock._back_to_pandas(values, native.index)
    frame = frame.with_columns(nw.from_native(values, series_only=True).alias(name))
    if frame[name].null_count() == 0:
        frame = frame.with_columns(nw.col(name).cast(nw.Int64))
    return frame


def _make_date(frame, key, inside):
    """make_date(year, month, day): Polars pl.date(y, m, d) on both engines (a pandas table gets the dates back as
    pandas dates). A part that is empty gives an empty date; a day that does not exist (31 April) stops in words, as
    pandas to_datetime does."""
    import datetime as _dt

    import polars as pl

    native = frame.to_native()
    polars = frame.implementation.is_polars()
    columns = list(dict.fromkeys(c for c in inside if isinstance(c, str)))
    data = native.select(columns) if polars else pl.from_pandas(native[columns])
    parts = []
    for what, item in zip(("year", "month", "day"), inside):
        if not isinstance(item, str):
            parts.append(pl.lit(item, dtype=pl.Int64))
            continue
        kind = data.schema[item]
        if kind.is_float():
            values = data[item].drop_nulls().drop_nans()
            if len(values) and not (values == values.round(0)).all():
                raise SimplydataError(f'make_date() needs whole numbers for the {what}, but "{item}" has numbers with '
                                      "decimals.")
            parts.append(pl.col(item).fill_nan(None).cast(pl.Int64))
        elif kind.is_integer():
            parts.append(pl.col(item).cast(pl.Int64))
        else:
            raise SimplydataError(f'make_date() needs whole numbers for the {what}, but "{item}" holds '
                                  f'{"text" if kind == pl.String else kind}. If it holds numbers written as text, first '
                                  f'write table.turn_into_numbers("{item}").')
    whole = data.select([p.alias(n) for p, n in zip(parts, ("y", "m", "d"))])
    for i, row in enumerate(whole.iter_rows()):  # a date that does not exist stops in words (pandas to_datetime)
        if None in row:
            continue
        try:
            _dt.date(*row)
        except (ValueError, OverflowError):
            raise SimplydataError(f"make_date() was given a date that does not exist (row {i}: year {row[0]}, "
                                  f"month {row[1]}, day {row[2]}). The month is 1 to 12 and the day must be in that "
                                  "month.") from None
    values = data.select(pl.date(*parts).alias(key))[key]
    if not polars:
        values = _zone_clock._back_to_pandas(values, native.index)
    return frame.with_columns(nw.from_native(values, series_only=True).alias(key))


def _count_text(frame, source, key, piece):
    """How many times piece is in each text: pandas str.count(re.escape(piece)), Polars
    str.count_matches(piece, literal=True). An empty cell stays empty."""
    native = frame.to_native()
    if frame.implementation.is_polars():
        import polars as pl

        native = native.with_columns(pl.col(source).str.count_matches(piece, literal=True).cast(pl.Int64).alias(key))
    else:
        native = native.assign(**{key: native[source].str.count(re.escape(piece))})
    return nw.from_native(native, eager_only=True)


def _polars_part(d, part):
    """The date parts narwhals has no word for, as Polars expressions: dt.week() (ISO), dt.time(),
    dt.days_in_month(), dt.month_end() and dt.is_leap_year()."""
    import polars as pl

    return {"week": lambda: d.dt.week(), "time": lambda: d.dt.time(),
            "days in month": lambda: d.dt.days_in_month().cast(pl.Int64),
            "is month end": lambda: d.dt.month_end().dt.day() == d.dt.day(),
            "is leap year": lambda: d.dt.is_leap_year(),
            # families for 100 %, batches 1-2 (approved by Manish 2026-11-28): pandas dt.is_month_start,
            # is_quarter_start, is_quarter_end, is_year_start, is_year_end, Polars dt.month_end(),
            # dt.is_business_day() (NumPy is_busday: Monday to Friday) and dt.epoch("s") (seconds since 1970)
            "is month start": lambda: d.dt.day() == 1,
            "is quarter start": lambda: (d.dt.day() == 1) & d.dt.month().is_in([1, 4, 7, 10]),
            "is quarter end": lambda: (d.dt.month_end().dt.day() == d.dt.day()) & d.dt.month().is_in([3, 6, 9, 12]),
            "is year start": lambda: (d.dt.month() == 1) & (d.dt.day() == 1),
            "is year end": lambda: (d.dt.month() == 12) & (d.dt.day() == 31),
            "month end": lambda: d.dt.month_end(),
            "is working day": lambda: d.dt.is_business_day(),
            "unix time": lambda: d.dt.epoch("s")}[part]()


def _too_big_note(name, as_decimals, column):
    """A note when whole numbers ran over the biggest that pandas and Polars can hold (they then start again below 0)."""
    sizes = as_decimals.cast(nw.Float64).abs().drop_nulls()
    over = int((sizes >= 2.0**63).sum()) if len(sizes) else 0
    if over:
        print(f'Note: {over} value{"" if over == 1 else "s"} of "{name}" {"is" if over == 1 else "are"} wrong: the '
              f"result (about {float(sizes.max()):.3g}) is bigger than a whole number can be here "
              f"({2**63 - 1:,}), and pandas and Polars then start again below 0. Work with decimals instead: first "
              f'write table.change_column("{column}", "{column} * 1.0").')


def _lost_digits_note(before, after):
    """Whole numbers that pandas keeps as decimals after a step that left empty cells: above 2**53 they lose digits."""
    lost = []
    for frame in before:
        for name, dtype in frame.schema.items():
            if dtype.is_integer() and name in after.columns and after.schema[name].is_float() and name not in lost:
                values = frame[name].drop_nulls()
                if len(values) and max(abs(int(values.min())), abs(int(values.max()))) > 2**53:
                    lost.append(name)
    if lost:
        names = ", ".join(f'"{n}"' for n in lost)
        print(f"Note: {names} now {'has' if len(lost) == 1 else 'have'} empty cells, and pandas then keeps whole numbers "
              "to about 15 digits, so the last digits of longer ones may have changed. If they are IDs, take a step "
              f'back with table.undo() and first write turn_into_text("{lost[0]}") on the tables; or use '
              "sdata.table(..., fast=True), which keeps every digit.")


def _dtype_kind(dtype) -> str:
    """The kind of a column in plain words (as in rows.py)."""
    if dtype == nw.Boolean:
        return "true/false"
    if dtype.is_numeric():
        return "number"
    if dtype == nw.String or dtype == nw.Categorical or dtype == nw.Enum:
        return "text"
    if dtype == nw.Date or dtype == nw.Datetime:
        return "date"
    return "other"


# ---------------------------------------------------------------------------- helpers

def _as_list(columns):
    if isinstance(columns, (list, tuple)):
        out = []
        for c in columns:
            out.extend(_as_list(c))
        return out
    return [columns]


def _plain(value):
    return f'"{value}"' if isinstance(value, str) else repr(value)


NO_ANSWER_NOTE = ('Note: {cells} of "{name}" {has} no answer (such as a number divided by 0, or the log of 0), so {are} '
                  "empty.")


def _blank_to_empty(expr):
    """Text that is only spaces or nothing becomes an empty cell."""
    return nw.when(expr.str.strip_chars() != "").then(expr)


def _either(names):
    """a or b; a, b or c."""
    names = [str(n) for n in names]
    return ", ".join(names[:-1]) + " or " + names[-1]


_PIECES = re.compile(r"\\\\(?=[0-9]|g<)|\\([0-9])|\\g<([^<>]*)>")


def _with_pieces(with_value, pattern, polars):
    """The new text of replace_text_in(matches_pattern=), written for pandas or for Polars. \\1 (or \\g<1>, or \\g<name>)
    is the piece the first round brackets of the pattern found, \\0 everything found, as pandas str.replace reads them;
    \\\\1 is a backslash and a 1. Every other sign, also $, stands for itself, on both engines."""
    found = re.compile(pattern)

    def plain(text):
        return text.replace("$", "$$") if polars else text.replace("\\", "\\\\")

    parts, end = [], 0
    for m in _PIECES.finditer(with_value):
        parts.append(plain(with_value[end:m.start()]))
        end = m.end()
        number = m.group(1) if m.group(1) is not None else m.group(2)
        if number is None:
            parts.append(plain("\\"))
            continue
        piece = found.groupindex.get(number, int(number) if number.isdecimal() else None)
        if piece is None or piece > found.groups:
            pieces = ("has no round brackets" if not found.groups else "has 1 piece in round brackets" if found.groups == 1
                      else f"has {found.groups} pieces in round brackets")
            raise SimplydataError(
                f"with_value= asks for the piece {m.group(0)}, but the pattern {_plain(pattern)} {pieces}.\n"
                'For example: table.replace_text_in("name", matches_pattern=r"(\\w+) (\\w+)", with_value=r"\\2 \\1") turns '
                f'"Ann Lee" into "Lee Ann".\nTo write the signs {m.group(0)} themselves, put one more backslash in front.')
        parts.append(f"${{{piece}}}" if polars else f"\\g<{piece}>")
    parts.append(plain(with_value[end:]))
    return "".join(parts)


def _escape_mark(text):
    """Escape a plain piece of text for use inside a pattern (both pandas and Polars read it)."""
    return "".join("\\" + ch if ch in "\\.^$|?*+()[]{}" else ch for ch in text)


def _whole_number(value):
    return isinstance(value, numbers.Integral) and not isinstance(value, bool)


def _slope_example(name, from_column, with_column, window):
    """add_rolling_column(show="slope") written with the user's own columns, for its "leave out ..." refusal."""
    parts = [f'"{name}"' if isinstance(name, str) else '"slope"']
    if isinstance(from_column, (list, tuple)):
        parts.append("from_column=[" + ", ".join(f'"{c}"' for c in from_column) + "]")
    else:
        parts.append(f'from_column="{from_column}"')
        if isinstance(with_column, str):
            parts.append(f'with_column="{with_column}"')
    parts.append(f"window={window}" if _whole_number(window) and window >= 2 else "window=60")
    return "table.add_rolling_column(" + ", ".join(parts) + ', show="slope")'


def _rows_word(n):
    return f"{n} row" if n == 1 else f"{n} rows"


def _say_groups_in(frame, name, labels):
    """'Groups in "grade": D: 3 rows, C: 10 rows ...' for add_group_column (rules= and cut_at=)."""
    counts = []
    for label in dict.fromkeys(labels):
        n = int(frame.select((nw.col(name) == label).fill_null(False).cast(nw.Int64).sum()).item() or 0)
        counts.append(f"{_plain(label)}: {_rows_word(n)}")
    unmatched = frame[name].null_count()
    if unmatched:
        counts.append(f"no group (empty): {_rows_word(unmatched)}")
    print(f'Groups in "{name}": ' + ", ".join(counts) + ".")


def _ordinal(p) -> str:
    p = float(p)
    text = f"{p:g}"
    if not p.is_integer():
        return text
    n = int(p)
    end = "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return f"{n}{end}"


def _roll_with_pandas(frame, keys, columns, kind, window, offset, order, show, centre, percent, least=None,
                      function=None, shape=None, exponential=None):
    """Rolling values from pandas (rolling(n, center=), rolling("7D", on=), expanding()), the frame being in
    calculation order: one value per row, group by group.

    batch 30 (approved by Manish 2026-11-28): least= is min_periods (needs_at_least=); function= is rolling().apply(f,
    raw=True) or expanding().apply(f, raw=True) (by_running=); shape=(win_type, its options) is rolling(win_type=)
    (window_shape=); exponential= holds the options of ewm(...) (weights="exponential")."""
    import numpy as np
    import pandas as pd

    positions = list(frame.groupby(keys, sort=False, dropna=False).indices.values()) if keys else [np.arange(len(frame))]
    out = np.full(len(frame), np.nan)
    for rows in positions:
        part = frame.iloc[rows]
        data = part[columns].astype(float)
        if kind == "time":
            data.index = pd.DatetimeIndex(part[order[0]])
        if exponential is not None:
            rolled = data.ewm(**exponential)
        elif kind == "all":
            rolled = data.expanding(min_periods=1 if least is None else least)
        elif kind == "time":
            rolled = data.rolling(offset, min_periods=1 if least is None else least)
        elif shape is not None:
            rolled = data.rolling(window, center=centre, win_type=shape[0], min_periods=least)
        else:
            rolled = data.rolling(window, center=centre, min_periods=least)
        if function is not None:
            values = rolled[columns[0]].apply(function, raw=True)
        elif show in ("correlation", "covariance"):
            first = rolled[columns[0]]
            values = (first.corr if show == "correlation" else first.cov)(data[columns[1]])
        elif show == "percentile":
            values = rolled[columns[0]].quantile(percent / 100.0, interpolation="linear")
        elif shape is not None:
            values = getattr(rolled[columns[0]], ROLLING_PANDAS[show])(**shape[1])
        else:
            values = getattr(rolled[columns[0]], ROLLING_PANDAS[show])()
        out[rows] = np.asarray(values, dtype=float)
    return out


def _slope_with_statsmodels(frame, keys, columns, window, weights=None):
    """show="slope" (statsmodels batch 3, approved by Manish 2026-12-03, 3.7): the slope of columns[0] on columns[1]
    with a constant, group by group, the frame being in calculation order. window= a whole number: statsmodels
    RollingOLS(y, add_constant(x), window) (RollingWLS(weights=) with weight_of_each_row=) on each stretch of filled rows,
    so a window with an empty cell gives an empty cell, as the other rolling summaries; window=None (add_running_column): statsmodels
    RecursiveLS(y, add_constant(x)) on the filled rows so far, its recursive_coefficients.filtered, from the first row
    statsmodels itself reports (nobs_diffuse: before it the slope rests on its diffuse start)."""
    import numpy as np
    import statsmodels.api as sm
    from statsmodels.regression.rolling import RollingOLS, RollingWLS

    positions = list(frame.groupby(keys, sort=False, dropna=False).indices.values()) if keys else [np.arange(len(frame))]
    out = np.full(len(frame), np.nan)
    for rows in positions:
        part = frame.iloc[rows]
        y = part[columns[0]].to_numpy(dtype=float, na_value=np.nan)
        x = part[columns[1]].to_numpy(dtype=float, na_value=np.nan)
        filled = ~(np.isnan(y) | np.isnan(x))
        if window is not None:
            w = None if weights is None else part[weights].to_numpy(dtype=float, na_value=np.nan)
            if w is not None:
                filled &= ~np.isnan(w)
            # each stretch of filled rows on its own, so no window holds an empty cell (statsmodels' missing="skip"
            # leaves the oldest row of a window out of its check)
            edges = np.flatnonzero(np.diff(np.concatenate([[0], filled.astype(int), [0]])))
            for start, stop in zip(edges[::2], edges[1::2]):
                if stop - start < window:
                    continue
                X = sm.add_constant(x[start:stop], has_constant="add")
                if w is None:
                    fit = RollingOLS(y[start:stop], X, window=window).fit()
                else:
                    fit = RollingWLS(y[start:stop], X, window=window, weights=w[start:stop]).fit()
                out[np.asarray(rows)[start:stop]] = np.asarray(fit.params)[:, 1]
            continue
        if filled.sum() < 2:
            continue
        X = sm.add_constant(x[filled], has_constant="add")
        fit = sm.RecursiveLS(y[filled], X).fit()
        slopes = np.asarray(fit.recursive_coefficients.filtered[1], dtype=float)
        slopes[: int(fit.nobs_diffuse)] = np.nan
        where = np.asarray(rows)[filled]
        out[where] = slopes
    return out


def _cells_word(n):
    return f"{n} cell" if n == 1 else f"{n} cells"


def _value_kind(value):
    """The kind of one value given back by a function in by_running=."""
    if value is None:
        return None
    if isinstance(value, float) and value != value:  # NaN
        return None
    if isinstance(value, bool):
        return "true/false"
    if isinstance(value, numbers.Real):
        return "number"
    if isinstance(value, str):
        return "text"
    if isinstance(value, (_dt.date, _dt.datetime)):
        return "date"
    return "other"


def _plain_cell(value):
    """A cell as plain Python, the same on both engines: empty cells become None."""
    if value is None:
        return None
    try:
        if value != value:  # NaN, NaT, pandas NA
            return None
    except (TypeError, ValueError):
        if str(value) in ("<NA>", "NaT"):
            return None
    if hasattr(value, "to_pydatetime"):
        return value.to_pydatetime()
    if hasattr(value, "item") and not isinstance(value, (str, bytes)):
        try:
            return value.item()
        except (AttributeError, ValueError, TypeError):
            return value
    return value


ADD_COLUMN_WAYS = (
    '  a formula          table.add_column("marks_per_hour", "marks / hours")\n'
    '  by_adding=         table.add_column("study_and_marks", by_adding=["hours", "marks"])\n'
    "  by_subtracting=, by_multiplying=, by_dividing=   the same way\n"
    '  by_joining_text=   table.add_column("name_and_class", by_joining_text=["name", "class"], separator=" ")\n'
    '  from_column=       table.add_column("half", from_column="marks", divide_by=2)\n'
    '  value=             table.add_column("school", value="Hill School")\n'
    '  by_running=        table.add_column("per_hour", by_running=per_hour)   (a function you wrote)\n'
    '(all with sdata.get_example("marks"))'
)
FROM_COLUMN_EXAMPLE = (
    'For example: table.add_column("half", from_column="marks", divide_by=2)   (with sdata.get_example("marks"))'
)
DATE_PARTS = ("year", "quarter", "month", "month name", "week", "day", "weekday", "weekday name",
              "day of year", "hour", "minute",
              # tables phase, batch 2 (approved by Manish 2026-11-25)
              "date", "time", "second", "is weekend", "days in month", "is month end", "is leap year",
              "year and month",
              # families for 100 %, batches 1-2 (approved by Manish 2026-11-28)
              "is month start", "is quarter start", "is quarter end", "is year start", "is year end", "month end",
              "is working day", "unix time",
              # families for 100 %, batch 31 (T7): the parts of a second (Polars dt.millisecond ...)
              "millisecond", "microsecond", "nanosecond")
# the parts worked out by Polars on both engines (one rule on pandas and Polars tables)
_POLARS_PARTS = ("is month start", "is quarter start", "is quarter end", "is year start", "is year end", "month end",
                 "is working day", "unix time")
_NOT_WHOLE_NUMBER_PARTS = ("month name", "weekday name", "date", "time", "is weekend", "is month end", "is leap year",
                           "year and month", "is month start", "is quarter start", "is quarter end", "is year start",
                           "is year end", "month end", "is working day")
# the parts that need a time of day in the column
_TIME_PARTS = ("hour", "minute", "time", "second", "millisecond", "microsecond", "nanosecond")

# ---------------------------------------------------------------- tables phase, batch 2 (approved 2026-11-25)
# add_column(from_column=<a date>, plus="1 month"): the units, and the narwhals dt.offset_by code of one of each
# (pandas DateOffset / Timedelta, Polars dt.offset_by("1mo")); a week is 7 days
DURATION_UNITS = {"second": "s", "minute": "m", "hour": "h", "day": "d", "week": "d", "month": "mo", "year": "y"}
# add_column(by_subtracting=[end, start], counted_in=): the seconds in one of each unit
COUNTED_IN = {"days": 86400, "hours": 3600, "minutes": 60, "weeks": 604800}
# families for 100 %, batch 31 (T7): units below a second, counted by Polars dt.total_milliseconds() ...
COUNTED_IN_BELOW_A_SECOND = ("milliseconds", "microseconds", "nanoseconds")
# add_rank_column(when_tied=): the house words and the narwhals rank(method=) of each (pandas rank(method=),
# Polars rank(method=); narwhals "ordinal" is pandas "first")
WHEN_TIED = {"share the best place": "min", "share the average place": "average", "no gaps": "dense",
             "in table order": "ordinal"}


def _duration(option, value):
    """ "1 month" -> ("1mo", "1 month"); "2 weeks" -> ("14d", "2 weeks"). A number and a unit, nothing else."""
    example = 'For example: table.add_column("check_on", from_column="date", plus="1 month")   (with sdata.get_example("shop"))'
    words = value.strip().lower().split() if isinstance(value, str) else []
    if len(words) == 2 and words[0].isdigit() and words[1].rstrip("s") in DURATION_UNITS:
        count, unit = int(words[0]), words[1].rstrip("s")
        code = f"{count * 7}d" if unit == "week" else f"{count}{DURATION_UNITS[unit]}"
        return code, unit, f"{count} {unit}{'s' if count != 1 else ''}"
    raise SimplydataError(
        f'{option}= on a date column takes a number and a unit in quotes, such as {option}="1 month", "30 days", '
        '"2 weeks", "1 year" or "12 hours".\n' + example)
MONTH_NAMES = ("January", "February", "March", "April", "May", "June", "July", "August",
               "September", "October", "November", "December")
WEEKDAY_NAMES = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")
ROLLING_SHOWS = ("average", "total", "median", "smallest", "biggest", "standard deviation", "variance", "skewness",
                 "kurtosis", "percentile", "count", "correlation", "covariance",
                 # batch 30 (approved by Manish 2026-11-28): pandas rolling().sem(), nunique(), rank(), first(), last()
                 # (Polars rolling_rank, rolling_rank_by); one list for running and rolling (add_running_column)
                 "standard error", "count of different values", "rank", "first", "last",
                 # statsmodels batch 3 (approved by Manish 2026-12-03, 3.7): statsmodels RollingOLS / RecursiveLS
                 "slope")
ROLLING_PANDAS = {"average": "mean", "total": "sum", "median": "median", "smallest": "min", "biggest": "max",
                  "standard deviation": "std", "variance": "var", "skewness": "skew", "kurtosis": "kurt",
                  "count": "count", "standard error": "sem", "count of different values": "nunique", "rank": "rank",
                  "first": "first", "last": "last"}
ROLLING_LEAST = {"standard deviation": 2, "variance": 2, "skewness": 3, "kurtosis": 4, "correlation": 2,
                 "covariance": 2, "standard error": 2, "slope": 2}


class _DefaultText(str):
    """A default value that a word can tell from the same value typed by the user (show="average" typed with
    by_running= is refused; the default is not). It prints and compares as the plain text."""


class _DefaultWhole(int):
    """A default whole number that a word can tell from the same number typed by the user (window=3 typed with
    weights="exponential" is refused; the default is not)."""


ROLLING_SHOW_DEFAULT = _DefaultText("average")
ROLLING_WINDOW_DEFAULT = _DefaultWhole(3)
BY_RUNNING_WINDOW_EXAMPLE = ('For example:\n  def my_range(values):\n      return max(values) - min(values)\n'
                             '  table.add_rolling_column("range_3", from_column="sales", window=3, by_running=my_range)'
                             '   (with sdata.get_example("shop"))')
TEXT_PART_WAYS = (
    '  first_characters=3      the first 3 characters     table.add_column_with_part_of_text("initial", from_column="name", first_characters=1)\n'
    "  last_characters=3       the last 3 characters\n"
    "  characters=[1, 4]       characters 1, 2 and 3 (from 0, the end left out, as Python text[1:4])\n"
    '  before=" "              the text before the first " "\n'
    '  after=" "               the text after the first " "\n'
    r'  matches_pattern=r"\d+"          the first piece that fits a regular expression' "\n"
    '(with sdata.get_example("marks"))'
)


class ColumnWords:
    # ------------------------------------------------------------------ small helpers
    def _need_numbers(self, *names, step="add_column"):
        for name in names:
            dtype = self._frame.schema[name]
            if not dtype.is_numeric():
                from ..numbers._base import stop_if_too_big

                stop_if_too_big(name, self._frame[name].to_list())
                numbers = [c for c, d in self._frame.schema.items() if d.is_numeric()]
                kind = "text" if dtype == nw.String else "values that are not numbers"
                raise SimplydataError(
                    f'Column "{name}" holds {kind}, so .{step}() cannot do sums with it.\n'
                    "Columns with numbers: " + (", ".join(map(str, numbers)) if numbers else "none")
                )

    @staticmethod
    def _check_new_name(name, step):
        if not isinstance(name, str) or not name.strip():
            raise SimplydataError(
                f'.{step}() needs a name for the new column first, for example table.{step}("total", ...).'
            )

    def _put_column(self, name, expr, what):
        """Add (or replace) a column. Impossible answers (like 1/0 or sqrt(-1)) become empty cells."""
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            frame = self._frame.with_columns(expr.alias(name))
        return self._finish(name, frame, what)

    def _finish(self, name, frame, what):
        """Record a frame that has the new column. Impossible answers (1/0, sqrt(-1)) become empty cells."""
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            if frame.schema[name].is_float():
                frame = frame.with_columns(nw.when(nw.col(name).is_finite()).then(nw.col(name)).alias(name))
        return self._change(what, frame)

    def _kind(self, column):
        return _dtype_kind(self._frame.schema[column])

    def _text_of(self, step, column, example):
        """The column as text, or a friendly error if it does not hold text."""
        kind = self._kind(column)
        if kind == "text":
            return nw.col(column).cast(nw.String)
        hint = f' To use it as text, first write table.turn_into_text("{column}").' if kind in ("number", "date") else ""
        raise SimplydataError(f'.{step}() works on text, but "{column}" holds {kind} values.{hint}\n{example}')

    def _group_keys(self, for_each, example):
        """for_each_group_in= as a list of column names (empty when not given)."""
        if for_each is None:
            return []
        keys = _as_list(for_each)
        if not keys or not all(isinstance(k, str) for k in keys):
            raise SimplydataError(f"for_each_group_in= should be a column name or a list of column names.\n{example}")
        self._need_columns(*keys)
        return keys

    def _order_columns(self, sorted_by, example):
        if sorted_by is None:
            return []
        cols = _as_list(sorted_by)
        if not cols or not all(isinstance(c, str) for c in cols):
            raise SimplydataError(f"sorted_by= should be a column name, such as a date or a year.\n{example}")
        self._need_columns(*cols)
        return cols

    def _row_after_row(self, name, keys, order, make, what):
        """Work out a column row after row: inside each for_each group, in the order of sorted_by.

        The rows of the table keep their place; only the calculation follows sorted_by.
        make(frame, over) gets the frame in calculation order and adds the column `name`;
        over(expr) makes an expression work inside each group, in that order. (narwhals
        needs order_by= for this on pandas: without it, rolling values per group come out
        in the wrong rows.)
        """
        index, step = "_simplydata_row_", "_simplydata_step_"
        frame = self._frame.with_row_index(index)
        if order:
            from ._base import stable_sort  # tied rows keep their order: the parent's stable sort

            frame = nw.maybe_reset_index(stable_sort(frame, order))
        frame = frame.with_row_index(step)

        def over(expr):
            return expr.over(*keys, order_by=step) if keys else expr

        frame = make(frame, over)
        if order:
            frame = frame.sort(index)
        return self._finish(name, frame.drop([index, step]), what)

    def _order_words(self, keys, order):
        group = f" (separately for each {', '.join(map(str, keys))})" if keys else ""
        how = f"in order of {', '.join(map(str, order))}" if order else "in the order the rows are in now"
        return group, how

    def _number_or_column(self, value, option):
        if isinstance(value, str):
            self._need_columns(value)
            self._need_numbers(value)
            return nw.col(value)
        if not _is_number(value):
            raise SimplydataError(f"{option}= should be a number or a column name, not {value!r}.\n{FROM_COLUMN_EXAMPLE}")
        return nw.lit(value)

    def _other_frame(self, other, step):
        """Another table (simplydata, pandas, Polars or a file name), in this table's engine."""
        if other is None:
            raise SimplydataError(f'.{step}() needs another table, for example table.{step}("other_file.xlsx").')
        if getattr(other, "_is_simplydata_table", False):
            frame = other._frame
        else:
            frame = nw.from_native(load_native(other), eager_only=True)
        if frame.implementation == self._frame.implementation:
            return frame
        if self._frame.implementation.is_polars():
            import polars as pl

            return nw.from_native(pl.from_pandas(frame.to_pandas()), eager_only=True)
        return nw.from_native(frame.to_pandas(), eager_only=True)

    # ------------------------------------------------------------------ sorting
    @friendly(others={"descending": "biggest_first"}, pointers=SORT_POINTERS)
    def sort_by(self: _Same, *columns, biggest_first=False) -> _Same:
        """Put the rows in order of one or more columns; empty cells go last.

        Numbers go smallest first and text goes A to Z. biggest_first=True turns this round:
        biggest number first, and text Z to A. Rows that tie keep the order they came in (pandas
        sort_values(kind="stable"), Polars sort(maintain_order=True)); pandas' default sort does not promise an
        order for ties.
        table = sdata.get_example("marks")
        table.sort_by("marks", biggest_first=True)
        With several columns, a list gives each its own direction:
          table.sort_by("class", "marks", biggest_first=[False, True])
        puts the classes A to Z and, inside each class, the best marks first (pandas
        sort_values(ascending=[True, False]), Polars sort(descending=[False, True])).
        Polars' descending= works here too; pandas' ascending= means the opposite, so it points here.
        """
        names = _as_list(columns)
        if not names:
            raise SimplydataError(
                'sort_by() needs a column name, for example table.sort_by("marks")   (with sdata.get_example("marks"))'
            )
        if isinstance(biggest_first, (list, tuple)):  # tables phase, batch 3: one direction for each column
            if len(biggest_first) != len(names) or not all(isinstance(b, bool) for b in biggest_first):
                raise SimplydataError(
                    f"biggest_first= as a list needs one True or False for each column: {len(names)} here.\n"
                    'For example:  table.sort_by("class", "marks", biggest_first=[False, True])'
                    '   (with sdata.get_example("marks"))'
                )
            directions = list(biggest_first)
        elif isinstance(biggest_first, bool):
            directions = [biggest_first] * len(names)
        else:
            raise SimplydataError("biggest_first= should be True or False, or a list with one for each column.")
        self._need_columns(*names)
        from ._base import stable_sort  # the parent's own stable sort: pandas kind="stable", Polars maintain_order

        frame = stable_sort(self._frame, names, directions)
        texts = (nw.String, nw.Categorical, nw.Enum)

        def _order(n, d):  # an ordered column (weekday and month names) sorts in its own order, as the parents do
            dtype = self._frame.schema[n]
            if isinstance(dtype, nw.Enum) and len(dtype.categories) > 1:
                ends = [dtype.categories[0], dtype.categories[-1]]
                return " ({} to {}, the column's own order)".format(*(ends[::-1] if d else ends))
            return (" (Z to A)" if d else " (A to Z)") if dtype in texts else ""

        said = [f"{n}, {'biggest first' if d else 'smallest first'}" + _order(n, d) for n, d in zip(names, directions)]
        # reflex sweep (2026-12-02): the order said out loud, as stable_sort gives it
        print(f"Sorted by {'; then '.join(said)}. Empty cells go last; rows that tie keep their order.")
        if len(set(directions)) == 1:
            order = "biggest first" if directions[0] else "smallest first"
            return self._change(f"sort by {', '.join(map(str, names))} ({order})", frame)
        words = ", ".join(f"{n} ({'biggest first' if d else 'smallest first'})" for n, d in zip(names, directions))
        return self._change(f"sort by {words}", frame)

    # ------------------------------------------------------------------ new columns
    def _value_column(self, step: str, name: str, value):
        """value= of add_column / change_column: one value for every row, None for an empty column (pandas
        df["E"] = None), or one value for each row: a list, a range, numbers from simplydata or NumPy, as many as
        the table has rows (pandas df["id"] = [...], Polars with_columns(pl.Series(...)))."""
        rows = len(self._frame)
        example = (f'table.{step}("school", value="Hill School"), or one value for each row: value=[...] with '
                   f"{rows} values")
        if value is None:  # an empty column of numbers (pandas df["E"] = np.nan); turn_into_text() makes it text
            return self._frame.with_columns(nw.lit(None, dtype=nw.Float64).alias(name)), "empty in every row"
        if isinstance(value, (str, int, float, bool)) or hasattr(value, "isoformat"):
            return self._frame.with_columns(nw.lit(value).alias(name)), f"{_plain(value)} in every row"
        values = getattr(value, "_values", value)  # simplydata numbers
        if hasattr(values, "to_list") and not isinstance(values, (list, tuple)):  # a pandas or Polars column
            values = values.to_list()
        elif hasattr(values, "tolist"):  # NumPy
            values = values.tolist()
        if isinstance(values, (range, tuple, set)) and not isinstance(values, set):
            values = list(values)
        if not isinstance(values, list):
            raise SimplydataError(f"value= takes one value, or a list with one value for each row (not "
                                  f"{type(value).__name__}).\nFor example:  {example}")
        if values and isinstance(values[0], list):
            raise SimplydataError(f"value= takes a flat list, one value for each row; this one holds lists.\n"
                                  f"For example:  {example}")
        if len(values) != rows:
            raise SimplydataError(f"value= got {len(values)} value{'s' if len(values) != 1 else ''}, but the table "
                                  f"has {rows} row{'s' if rows != 1 else ''}: give one value for each row, in order.\n"
                                  f"For example:  {example}")
        values = [None if isinstance(v, float) and v != v else v for v in values]  # NaN is an empty cell
        column = nw.new_series(name, values, backend=self._frame.implementation)
        return self._frame.with_columns(column), f"the {rows} values given"

    def _work_out(self, step, name, formula=None, by_adding=None, by_subtracting=None, by_multiplying=None,
                  by_dividing=None, by_joining_text=None, separator=None, by_running=None, for_each=None,
                  from_column=None, plus=None, minus=None, times=None, divide_by=None, value=_NO_VALUE, counted_in=None,
                  every=None):
        """The new values for add_column() and change_column(): (frame with the column, words for show_steps())."""
        if counted_in is not None and (by_subtracting is None or not isinstance(by_subtracting, (list, tuple)) or not
                                       all(isinstance(n, str) and n in self._columns and self._kind(n) == "date"
                                           for n in by_subtracting)):
            raise SimplydataError(
                "counted_in= says the unit of the time between two dates, so it goes with by_subtracting= and two "
                'date columns, for example\ntable.add_column("hours", by_subtracting=["end", "start"], '
                'counted_in="hours")')
        lists = {"by_adding": by_adding, "by_subtracting": by_subtracting,
                 "by_multiplying": by_multiplying, "by_dividing": by_dividing}
        numbers_given = {"plus": plus, "minus": minus, "times": times, "divide_by": divide_by}
        given_numbers = [k for k, v in numbers_given.items() if v is not None]
        ways = (["a formula"] if formula is not None else []) + [f"{k}=" for k, v in lists.items() if v is not None]
        ways += (["from_column="] if from_column is not None else []) + (["value="] if value is not _NO_VALUE else [])
        ways += (["by_joining_text="] if by_joining_text is not None else [])
        ways += (["by_running="] if by_running is not None else [])
        if not ways and given_numbers:
            raise SimplydataError(
                f"{given_numbers[0]}= needs from_column= to say which column to start from.\n{FROM_COLUMN_EXAMPLE}"
            )
        if not ways:
            raise SimplydataError(f".{step}() needs to know how to work out the column. Choose one way:\n{ADD_COLUMN_WAYS}")
        if len(ways) > 1:
            raise SimplydataError(
                f".{step}() was given {len(ways)} ways at once ({', '.join(ways)}). Choose exactly one:\n{ADD_COLUMN_WAYS}"
            )
        way = ways[0]
        if way != "from_column=" and given_numbers:
            raise SimplydataError(f"{given_numbers[0]}= only works together with from_column=.\n{FROM_COLUMN_EXAMPLE}")
        if separator is not None and way != "by_joining_text=":
            raise SimplydataError(
                "separator= only works together with by_joining_text=, for example\n"
                'table.add_column("name_and_class", by_joining_text=["name", "class"], separator=" ")'
                '   (with sdata.get_example("marks"))'
            )
        if every is not None and way != "a formula":
            raise SimplydataError(
                "every= goes with a formula that has a summary word in it and a date column in for_each_group_in=, "
                'for example\ntable.add_column("share", "sales / total(sales) * 100", for_each_group_in="date", '
                'every="month")   (with sdata.get_example("shop"))')
        if for_each is not None and way != "a formula":
            raise SimplydataError(
                "for_each_group_in= only works with a formula that has a summary word in it, for example\n"
                'table.add_column("share", "marks / total(marks) * 100", for_each_group_in="class")   (with sdata.get_example("marks"))'
            )

        if way == "a formula":
            share_example = ('For example: table.add_column("share", "marks / total(marks) * 100", for_each_group_in="class")'
                             '   (with sdata.get_example("marks"))')
            reader = _FormulaReader(formula, self._columns)
            expr = reader.read()
            self._need_numbers(*reader.number_used, step=step)
            for column in reader.text_used:  # length() and count_text() work on text
                if self._kind(column) != "text":
                    raise SimplydataError(f'length() and count_text() work on text, but "{column}" holds '
                                          f'{self._kind(column)} values. Make it text first: '
                                          f'table.turn_into_text("{column}").')
            from .text_date_words import yes_no_object_columns

            # a pandas column of True, False and empty cells is held as objects; Polars holds it as Boolean: both are
            # yes or no columns, read as pandas "boolean" for the formula (one answer on both engines)
            mixed = yes_no_object_columns(self._frame, reader.yes_no_used)
            for column in reader.yes_no_used:  # "resit if took_resit else marks" (batch 31, T15)
                if self._kind(column) != "true/false" and column not in mixed:
                    raise SimplydataError(f'After "if" comes a column of yes or no values (True or False), but '
                                          f'"{column}" holds {self._kind(column)} values. Make one first, such as '
                                          'table.add_column("usable", "is_a_finite_number(marks)").')
            keys = self._group_keys(for_each, share_example)
            periods = {}
            if every is not None:  # batch 30: a value from each row's month (pandas resample().transform)
                if not any(self._frame.schema[k].is_temporal() for k in keys):
                    raise SimplydataError("every= groups dates by their month (or week, year ...), so it needs a "
                                          'column of dates in for_each_group_in=, such as for_each_group_in="date".\n'
                                          'For example: table.add_column("share", "sales / total(sales) * 100", '
                                          'for_each_group_in="date", every="month")   (with sdata.get_example("shop"))')
                copies = {k: f"_simplydata_period_{i}_" for i, k in enumerate(keys)}
                frame = nw.maybe_reset_index(self._frame).with_columns(nw.col(k).alias(c) for k, c in copies.items())
                frame, periods = self._periods("add_column", frame, list(copies.values()), every)
            if keys and not reader.summaries:
                raise SimplydataError(
                    "for_each_group_in= only matters when the formula has a summary word in it, such as total(marks) or "
                    f"average(marks): then the summary is worked out for each group.\n{share_example}"
                )
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", RuntimeWarning)
                start = frame if periods else self._frame
                if mixed:  # pandas "boolean" for the formula; the table keeps its own columns
                    start = start.with_columns([nw.from_native(start[c].to_native().astype("boolean"),
                                                               series_only=True).alias(c) for c in mixed])
                if periods:
                    frame, temporary = _apply_summaries(start, reader, list(copies.values()))
                    temporary = temporary + list(copies.values())
                else:
                    frame, temporary = _apply_summaries(start, reader, keys)
                _degrees_note(frame, reader.angles)
                frame = frame.with_columns(expr.alias(name))
                if frame.schema[name].is_integer():
                    wide = start.with_columns(nw.col(c).cast(nw.Float64) for c, d in start.schema.items()
                                              if d.is_integer())
                    wide = _apply_summaries(wide, reader, list(copies.values()) if periods else keys)[0]
                    _too_big_note(name, wide.select(expr.alias(name))[name], (reader.number_used or [name])[0])
                if mixed:
                    original = nw.maybe_reset_index(self._frame) if periods else self._frame
                    frame = frame.with_columns([original[c] for c in mixed])
            if temporary:
                frame = frame.drop(temporary)
            each = ", ".join(f"{k} (by {periods[copies[k]]})" if periods and copies[k] in periods else str(k)
                             for k in keys)
            words = formula + (f" (summaries for each {each})" if keys else "")
            self._no_answer_note(name, frame, [*reader.number_used, *reader.text_used, *reader.yes_no_used])
            return frame, words

        if way == "value=":
            return self._value_column(step, name, value)

        if way == "by_running=":
            return self._run_function(step, name, by_running)

        if way == "from_column=":
            if not isinstance(from_column, str):
                raise SimplydataError(f"from_column= should be one column name.\n{FROM_COLUMN_EXAMPLE}")
            self._need_columns(from_column)
            if self._kind(from_column) == "date" and len(given_numbers) == 1 and given_numbers[0] in ("plus", "minus"):
                return self._date_plus(name, from_column, given_numbers[0], numbers_given[given_numbers[0]])
            self._need_numbers(from_column, step=step)
            if len(given_numbers) != 1:
                raise SimplydataError(
                    f"from_column= needs exactly one of plus=, minus=, times= or divide_by=.\n{FROM_COLUMN_EXAMPLE}"
                )
            option = given_numbers[0]
            amount = numbers_given[option]
            other = self._number_or_column(amount, option)
            col = nw.col(from_column)
            if option == "plus":
                expr, sign = col + other, "+"
            elif option == "minus":
                expr, sign = col - other, "-"
            elif option == "times":
                expr, sign = col * other, "*"
            else:
                expr, sign = _divide(col, other), "/"
            frame = self._frame.with_columns(expr.alias(name))
            self._no_answer_note(name, frame, [from_column] + ([amount] if isinstance(amount, str) else []))
            return frame, f"{from_column} {sign} {amount}"

        # by_adding= / by_subtracting= / by_multiplying= / by_dividing= / by_joining_text=
        option = way.rstrip("=")
        cols = by_joining_text if option == "by_joining_text" else lists[option]
        if not isinstance(cols, (list, tuple)) or len(cols) < 2 or not all(isinstance(c, str) for c in cols):
            raise SimplydataError(
                f"{option}= needs a list of two or more column names, for example\n"
                f'table.add_column("new", {option}=["hours", "marks"])   (with sdata.get_example("marks"))'
            )
        self._need_columns(*cols)
        if option == "by_joining_text":
            return self._join_text(name, cols, separator)
        if any(self._kind(c) == "date" for c in cols):
            return self._days_between(name, option, cols, counted_in)
        self._need_numbers(*cols, step=step)
        expr = nw.col(cols[0])
        for c in cols[1:]:
            if option == "by_adding":
                expr = expr + nw.col(c)
            elif option == "by_subtracting":
                expr = expr - nw.col(c)
            elif option == "by_multiplying":
                expr = expr * nw.col(c)
            else:
                expr = _divide(expr, nw.col(c))
        sign = {"by_adding": " + ", "by_subtracting": " - ", "by_multiplying": " * ", "by_dividing": " / "}[option]
        frame = self._frame.with_columns(expr.alias(name))
        self._no_answer_note(name, frame, cols)
        return frame, sign.join(cols)

    def _no_answer_note(self, name, frame, used):
        """Say how many cells will be empty although the columns used were filled: 1/0, log(0), sqrt(-1). The same note
        numbers give (found 2027-01-01: pandas and Polars show inf or NaN here, and the table said nothing)."""
        if not frame.schema[name].is_float():
            return
        filled = True
        for column in dict.fromkeys(used):
            values = self._frame[column]
            here = ~values.is_null()
            if values.dtype.is_float():
                here = here & ~values.is_nan().fill_null(True)
            filled = filled & here.to_numpy().astype(bool)
        lost = int((filled & ~frame[name].is_finite().fill_null(False).to_numpy().astype(bool)).sum())
        if lost:
            print(NO_ANSWER_NOTE.format(cells=_cells_word(lost), has="has" if lost == 1 else "have", name=name,
                                        are="it is" if lost == 1 else "they are"))

    def _date_plus(self, name, column, option, amount):
        """from_column=<dates>, plus="1 month" / minus="30 days": narwhals dt.offset_by (pandas + pd.DateOffset(months=1),
        Polars dt.offset_by("1mo")). A month on from 31 January is the last day of February, on both."""
        code, unit, said = _duration(option, amount)
        if self._frame.schema[column] == nw.Date and unit in ("hour", "minute", "second"):
            raise SimplydataError(f'"{column}" holds dates without a time of day, so {said} cannot be added to it.')
        if option == "minus":
            code = "-" + code
        # a month or a day on is counted on the column's own clock: Polars' time zone rules on both engines
        frame = _zone_clock.with_columns(self._frame, [nw.col(column).dt.offset_by(code).alias(name)], [column])
        sign = "+" if option == "plus" else "-"
        if unit in ("month", "year"):
            print(f'"{name}" is {column} {sign} {said}; a day that the new month lacks (31 April) becomes its last day.')
        return frame, f"{column} {sign} {said}"

    def _days_between(self, name, option, cols, counted_in=None):
        """end - start for two date columns: the number of whole days (or hours, minutes, weeks with counted_in=)."""
        example = 'For example: table.add_column("days", by_subtracting=["end", "start"])'
        not_dates = [c for c in cols if self._kind(c) != "date"]
        if option != "by_subtracting" or len(cols) != 2 or not_dates:
            problem = (f"{', '.join(not_dates)} {'is' if len(not_dates) == 1 else 'are'} not dates"
                       if not_dates and option == "by_subtracting" and len(cols) == 2 else
                       f"{option}= with dates only works as by_subtracting= with two date columns")
            raise SimplydataError(f"For the days between two dates, give two date columns: the later one first.\n"
                                  f"Here {problem}.\n{example}")
        end, start = cols
        a, b = nw.col(end), nw.col(start)
        types = self._frame.schema[end], self._frame.schema[start]
        if types[0] == nw.Date and types[1] != nw.Date:
            a = a.cast(types[1])
        elif types[1] == nw.Date and types[0] != nw.Date:
            b = b.cast(types[0])
        unit = "days" if counted_in is None else counted_in
        if unit in COUNTED_IN_BELOW_A_SECOND:  # families for 100 %, batch 31 (T7)
            from .text_date_words import sub_second_difference

            return sub_second_difference(self, name, end, start, unit)
        if unit == "months":  # real-chains names (approved by Manish 2026-11-30, D6): whole calendar months
            frame = _whole_months(self._frame, name, end, start)
            print(f'"{name}" is the number of whole calendar months from {start} to {end}, counted as an age is '
                  f"(31 January to 28 February is 0 months; negative when {end} is earlier).")
            return frame, f"{end} - {start} (whole months)"
        if unit not in COUNTED_IN:
            raise choice_error("add_column", "counted_in", counted_in,
                               [*COUNTED_IN, "months", *COUNTED_IN_BELOW_A_SECOND])
        size = COUNTED_IN[unit]
        seconds = (a - b).dt.total_seconds()
        # whole units, counted towards zero: 1 day 23 hours is 1 day, and -1 day 23 hours is -1 day (as Polars
        # dt.total_days() / total_hours() / total_minutes(), and pandas (end - start) / pd.Timedelta(hours=1), truncated)
        days = nw.when(seconds >= 0).then(seconds // size).otherwise(-((-seconds) // size))
        try:
            frame = _zone_clock.with_columns(self._frame, [days.alias(name)], [end, start])
        except Exception as error:  # for example one column with a time zone and one without
            raise SimplydataError(f"The days between {end} and {start} could not be worked out: {error}") from None
        if frame[name].null_count() == 0:
            frame = frame.with_columns(nw.col(name).cast(nw.Int64))
        print(f'"{name}" is the number of whole {unit} from {start} to {end} (negative when {end} is earlier).')
        return frame, f"{end} - {start} (whole {unit})"

    def _join_text(self, name, cols, separator):
        sep = " " if separator is None else separator
        if not isinstance(sep, str):
            raise SimplydataError('separator= should be text in quotes, like separator=" " or separator=", ".')
        parts = []
        for c in cols:
            kind, col = self._kind(c), nw.col(c)
            if kind == "date":
                text = col.dt.to_string("%Y-%m-%d")
            elif kind == "true/false":
                text = nw.when(~col.is_null()).then(nw.when(col).then(nw.lit("True")).otherwise(nw.lit("False")))
            else:
                text = col.cast(nw.String)
            parts.append(_blank_to_empty(text))
        joined = _blank_to_empty(nw.concat_str(parts, separator=sep, ignore_nulls=True))
        frame = _zone_clock.with_columns(self._frame, [joined.alias(name)], cols)  # dates on Polars' clock
        # an empty cell is left out of the text (pandas str.cat and Polars concat_str make the whole text empty): say so
        empty = self._frame.select(part.is_null().alias(f"{i}") for i, part in enumerate(parts)).to_numpy().sum(axis=1)
        some = int(((empty > 0) & (empty < len(parts))).sum())
        if some:
            print(f"Note: {_rows_word(some)} {'has' if some == 1 else 'have'} an empty cell in {_either(cols)}; the text "
                  "there joins only the filled cells.")
        return frame, f"{', '.join(cols)} joined with {_plain(sep)}"

    def _run_function(self, step, name, function):
        """by_running=: call the user's own function once for each row."""
        example = ('For example:\n'
                   '  def per_hour(row):\n'
                   '      return row["marks"] / row["hours"]\n'
                   f'  table.{step}("{name}", by_running=per_hour)   (with sdata.get_example("marks"))')
        if isinstance(function, str) or not callable(function):
            raise SimplydataError(
                "by_running= needs the function itself: its name without quotes and without brackets.\n" + example
            )
        fname = getattr(function, "__name__", "your function")
        fname = "your function" if fname == "<lambda>" else f"{fname}()"
        values = []
        for i, row in enumerate(self._frame.iter_rows(named=True)):
            row = {k: _plain_cell(v) for k, v in row.items()}
            try:
                result = function(row)
            except Exception as error:
                shown = ", ".join(f"{k}={_plain(v)}" for k, v in list(row.items())[:8])
                raise SimplydataError(
                    f"{fname} stopped at row {i} ({shown}):\n  {type(error).__name__}: {error}\n"
                    "An empty cell reaches the function as None. A function can check for it:\n"
                    '  if row["hours"] is None: return None'
                ) from None
            values.append(_plain_cell(result))
        first = {}
        for i, v in enumerate(values):
            kind = _value_kind(v)
            if kind is not None:
                first.setdefault(kind, i)
        if "other" in first:
            i = first["other"]
            raise SimplydataError(
                f"{fname} should give back one number, text, True/False or date for each row, "
                f"but for row {i} it gave back a {type(values[i]).__name__}.\n{example}"
            )
        if len(first) > 1:
            mix = ", ".join(f"{kind} (row {i})" for kind, i in first.items())
            raise SimplydataError(f"{fname} gave back a mix of kinds: {mix}. A column holds one kind of value.")
        values = [None if _value_kind(v) is None else v for v in values]
        if "number" in first and any(isinstance(v, float) for v in values):
            values = [None if v is None else float(v) for v in values]
        try:
            series = nw.new_series(name, values, backend=self._frame.implementation)
            frame = self._frame.with_columns(series)
        except Exception as error:
            raise SimplydataError(f"The values from {fname} could not become a column: {error}") from None
        return frame, f"{fname.replace('()', '')}(row) for each row"

    @friendly(renamed={"for_each": "for_each_group_in"}, others={"units": "counted_in"})
    def add_column(
        self: _Same,
        name=None,
        formula=None,
        by_adding=None,
        by_subtracting=None,
        by_multiplying=None,
        by_dividing=None,
        by_joining_text=None,
        separator=None,
        by_running=None,
        for_each_group_in=None,
        from_column=None,
        plus=None,
        minus=None,
        times=None,
        divide_by=None,
        value=_NO_VALUE,
        counted_in=None,
        every=None,
    ) -> _Same:
        """Add a new column, worked out from other columns in plain words or with a formula.

        Choose one way:
          table = sdata.get_example("marks")
          table.add_column("study_and_marks", by_adding=["hours", "marks"])
          table.add_column("half", from_column="marks", divide_by=2)
          table.add_column("school", value="Hill School")         same value in every row
          table.add_column("id", value=range(1, 55))              one value for each row (a list, a range or numbers)
          table.add_column("notes", value=None)                   an empty column
          table.add_column("marks_per_hour", "marks / hours")     calculator style
          table.add_column("name_and_class", by_joining_text=["name", "class"], separator=" ")
        by_subtracting=["a", "b"] means a - b and
        by_dividing=["a", "b"] means a / b, in the order written. Dividing by zero, or the log of
        zero, has no answer: the cell is empty and a note says how many. by_joining_text= leaves an empty cell out
        of the joined text, and a note says in how many rows. In a formula, a column name with spaces goes in backticks: "`max temp` - 2".

        Days between two dates: by_subtracting=["end", "start"] with two date columns gives
        the number of whole days from start to end (a part of a day is not counted).
        counted_in="hours" (or "minutes", "weeks") counts whole hours instead, as Polars
        (end - start).dt.total_hours() and pandas (end - start) / pd.Timedelta(hours=1); counted_in="months" counts
        whole calendar months, as an age is counted (31 January to 28 February is 0; R lubridate
        interval(start, end) %/% months(1); for a decimal number of months, divide the days by 30.44); "milliseconds",
        "microseconds" and "nanoseconds" count the parts of a second (Polars dt.total_milliseconds() ..., on both
        engines, in whole numbers):
          table = sdata.table({"start": ["2026-03-01 08:00"], "end": ["2026-03-02 09:30"]})
          table.turn_into_dates(["start", "end"])
          table.add_column("hours", by_subtracting=["end", "start"], counted_in="hours")
        A date some time later or earlier: from_column= a date column with plus= or minus= a number
        and a unit, "30 days", "2 weeks", "1 month", "1 year" or "12 hours" (pandas + pd.DateOffset(months=1),
        Polars dt.offset_by("1mo")). A month after 31 January is 28 (or 29) February:
          table = sdata.get_example("shop")
          table.add_column("check_on", from_column="date", plus="1 month")
        Dates with a time zone are counted on their own clock by Polars, on both engines: local clock
        times before 1970 follow the main world time-zone data (IANA), the same on every computer.

        Summary words in a formula, average() median() total() smallest() biggest() count(),
        give one value for the whole column, or for each group with for_each_group_in=:
          table = sdata.get_example("marks")
          table.add_column("share", "marks / total(marks) * 100", for_each_group_in="class")
        gives each mark as a percent of its class total.
        every="month" (or "hour", "day", "week", "quarter", "year") groups a date column in for_each_group_in= by its
        month, as find_summary_of(every=) does, and gives each row a value from its own month (pandas
        resample("MS").transform, Polars over(dt.truncate("1mo"))):
          table = sdata.get_example("shop")
          table.add_column("share", "sales / total(sales) * 100", for_each_group_in="date", every="month")

        by_running= runs a function you wrote once for each row. This is ordinary Python:
        the function gets the row (row["marks"] is that row's mark; an empty cell is None)
        and gives back the new value.
          def per_hour(row):
              return row["marks"] / row["hours"]
          table = sdata.get_example("marks")
          table.add_column("per_hour", by_running=per_hour)
        """
        self._check_new_name(name, "add_column")
        had = name in self._columns
        frame, words = self._work_out(
            "add_column", name, formula, by_adding, by_subtracting, by_multiplying, by_dividing, by_joining_text,
            separator, by_running, for_each_group_in, from_column, plus, minus, times, divide_by, value,
            counted_in=counted_in, every=every)
        self._finish(name, frame, f'add column "{name}" = {words}')
        return self._say_new_column(name, had)

    def _say_new_column(self, name, had, detail=""):
        """The sentence of a word that adds a column: each step says what it did (exercise-book pilot, 2026-12-02)."""
        if had:
            print(f'Replaced the column "{name}"{detail}.')
        else:
            print(f'Added the column "{name}"{detail}; the table now has {len(self._columns)} columns.')
        return self

    @friendly(renamed={"for_each": "for_each_group_in"}, others={"units": "counted_in"})
    def change_column(
        self: _Same,
        column=None,
        formula=None,
        by_adding=None,
        by_subtracting=None,
        by_multiplying=None,
        by_dividing=None,
        by_joining_text=None,
        separator=None,
        by_running=None,
        for_each_group_in=None,
        from_column=None,
        plus=None,
        minus=None,
        times=None,
        divide_by=None,
        value=_NO_VALUE,
        in_rows_where=None,
        counted_in=None,
    ) -> _Same:
        """Change the values of a column in place, with the same ways as add_column().

        The column keeps its name and its place in the table; undo() brings the old values back.
          table = sdata.get_example("marks")
          table.change_column("marks", "marks / 10")
          table.change_column("marks", from_column="marks", plus=5)
          table.change_column("marks", "marks - average(marks)", for_each_group_in="class")
        in_rows_where= changes only the rows that meet a written condition (the keep_rows_where
        conditions); the other rows keep their value. As pandas df.loc[df["marks"] >= 50, "passed"] = "yes",
        the one safe way in pandas, and Polars pl.when(...).then(...).otherwise(pl.col("passed")):
          table = sdata.get_example("school")
          table.change_column("passed", value="yes", in_rows_where="marks >= 50")
        A row whose condition cannot be checked (an empty cell) keeps its value too, and a note says so.
        """
        if isinstance(column, (list, tuple)):  # several columns: one meaning only, the same value in each
            given = {k: v for k, v in locals().items() if k not in ("self", "column", "__class__")}
            ways = [k for k in ("formula", "by_adding", "by_subtracting", "by_multiplying", "by_dividing",
                                "by_joining_text", "by_running", "from_column", "plus", "minus", "times", "divide_by",
                                "for_each_group_in") if given[k] is not None]
            if ways:
                raise SimplydataError(
                    f"change_column() with a list of columns sets each of them to one value= (you gave {ways[0]}=, "
                    "which works out one column from others). Change the columns one at a time:  "
                    'table.change_column("marks", "marks / 10")')
            return self._each_column("change_column", column, given)
        example = 'For example: table.change_column("marks", "marks / 10")   (with sdata.get_example("marks"))'
        if not isinstance(column, str):
            raise SimplydataError(f".change_column() needs the name of the column to change first.\n{example}")
        self._need_columns(column)
        if in_rows_where is not None:
            return self._only_in_rows("change_column", column, in_rows_where, lambda: self.change_column(
                column, formula, by_adding=by_adding, by_subtracting=by_subtracting, by_multiplying=by_multiplying,
                by_dividing=by_dividing, by_joining_text=by_joining_text, separator=separator, by_running=by_running,
                for_each_group_in=for_each_group_in, from_column=from_column, plus=plus, minus=minus, times=times,
                divide_by=divide_by, value=value, counted_in=counted_in))
        frame, words = self._work_out(
            "change_column", column, formula, by_adding, by_subtracting, by_multiplying, by_dividing,
            by_joining_text, separator, by_running, for_each_group_in, from_column, plus, minus, times, divide_by, value,
            counted_in=counted_in)
        return self._finish(column, frame, f'change column "{column}" = {words}')

    @friendly(others={"q": "into_equal_groups"})
    def add_group_column(self: _Same, name=None, from_column=None, cut_at=None, names=None, rules=None, otherwise=None,
                         into_equal_groups=None, into_equal_steps=None, for_each_group_in=None) -> _Same:
        """Add a column that puts each row into a group, like turning marks into grades.

        Two ways. With numbers: cut_at= says where one group ends and the next begins; names=
        has one more name than cut_at= has numbers. A value exactly on a cut goes into the
        higher group: with cut_at=[40, 60, 80], a mark of 60 is a "B". Empty cells stay empty.
          table = sdata.get_example("marks")
          table.add_group_column("grade", from_column="marks", cut_at=[40, 60, 80], names=["D", "C", "B", "A"])
        With rules: each rule is a condition and the group name for rows that meet it. The
        first rule a row meets wins; rows that meet no rule get otherwise= (or stay empty).
        An empty cell never meets a rule.
          table = sdata.get_example("marks")
          table.add_group_column("result", rules={"marks >= 80": "top", "marks >= 50": "pass"}, otherwise="fail")
        Rules can also be a list of pairs:
        rules=[("marks >= 80", "top"), ("marks >= 50", "pass")].
        into_equal_groups=4 makes 4 groups with about the same number of rows each (quarters): the
        cut points are the 25th, 50th and 75th percentiles, printed in the sentence. The groups are
        0 (the smallest values) to 3, counted from 0 as pandas pd.qcut(marks, 4, labels=False) numbers them, or
        the names in names=. As pandas pd.qcut(marks, 4) and Polars
        qcut(4); a value on a cut point goes into the lower group, as both do.
          table.add_group_column("quarter", from_column="marks", into_equal_groups=4)
        into_equal_steps=4 cuts the range of the values into 4 steps of the same width instead (pandas
        pd.cut(marks, 4), Polars cut with those edges): the edges are printed, and a value on an edge goes into the
        lower group, as pandas does. The groups are 0 to 3 (pandas labels=False), or the names in names=:
          table.add_group_column("band", from_column="marks", into_equal_steps=4)
        for_each_group_in= makes the equal groups (or steps) inside each group, as the other add_ words do (pandas
        df.groupby("subject")["marks"].transform(lambda s: pd.qcut(s, 4, labels=False))):
          table.add_group_column("quarter", from_column="marks", into_equal_groups=4, for_each_group_in="subject")
        """
        step = "add_group_column"
        if for_each_group_in is not None and into_equal_groups is None and into_equal_steps is None:
            raise SimplydataError("for_each_group_in= goes with into_equal_groups= or into_equal_steps=, which cut each "
                                  "group on its own; cut_at= and rules= are the same in every group.\nFor example: "
                                  'table.add_group_column("quarter", from_column="marks", into_equal_groups=4, '
                                  'for_each_group_in="subject")   (with sdata.get_example("marks"))')
        if into_equal_steps is not None:
            if into_equal_groups is not None or rules is not None or cut_at is not None or otherwise is not None:
                raise SimplydataError("into_equal_steps= makes its own cut points, so leave out into_equal_groups=, "
                                      "cut_at=, rules= and otherwise=.\nFor example: table.add_group_column(\"band\", "
                                      "from_column=\"marks\", into_equal_steps=4)   (with sdata.get_example(\"marks\"))")
            return self._equal_groups(name, from_column, into_equal_steps, names, same_width=True,
                                      for_each_group_in=for_each_group_in)
        if into_equal_groups is not None:
            if rules is not None or cut_at is not None or otherwise is not None:
                raise SimplydataError("into_equal_groups= makes its own cut points, so leave out cut_at=, rules= and "
                                      "otherwise=.\nFor example: table.add_group_column(\"quarter\", from_column="
                                      "\"marks\", into_equal_groups=4)   (with sdata.get_example(\"marks\"))")
            return self._equal_groups(name, from_column, into_equal_groups, names,
                                      for_each_group_in=for_each_group_in)
        example = ('For example: table.add_group_column("grade", from_column="marks", '
                   'cut_at=[40, 60, 80], names=["D", "C", "B", "A"])   (with sdata.get_example("marks"))')
        self._check_new_name(name, step)
        if rules is not None:
            if from_column is not None or cut_at is not None or names is not None:
                raise SimplydataError(
                    "add_group_column() takes rules= or from_column= with cut_at= and names=, not both. Choose one way."
                )
            return self._group_by_rules(name, rules, otherwise)
        if otherwise is not None:
            raise SimplydataError(
                "otherwise= goes with rules=, for example\n"
                'table.add_group_column("result", rules={"marks >= 60": "pass"}, otherwise="fail")'
                '   (with sdata.get_example("marks"))'
            )
        if not isinstance(from_column, str):
            raise SimplydataError(f"add_group_column() needs from_column= with one column name (or rules=).\n{example}")
        self._need_columns(from_column)
        self._need_numbers(from_column, step=step)
        if _is_number(cut_at):
            cut_at = [cut_at]
        if not isinstance(cut_at, (list, tuple)) or not cut_at or not all(_is_number(c) for c in cut_at):
            raise SimplydataError(f"cut_at= should be a list of numbers.\n{example}")
        if list(cut_at) != sorted(cut_at) or len(set(cut_at)) != len(cut_at):
            raise SimplydataError(
                f"cut_at= numbers should go from small to big, with no number twice, like {sorted(set(cut_at))}."
            )
        if not isinstance(names, (list, tuple)) or len(names) != len(cut_at) + 1:
            got = len(names) if isinstance(names, (list, tuple)) else 0
            raise SimplydataError(
                f"names= needs one more name than cut_at= has numbers: {len(cut_at)} cuts make "
                f"{len(cut_at) + 1} groups, but there are {got} names.\n{example}"
            )
        col = nw.col(from_column)
        expr = nw.lit(names[-1])
        for cut, label in reversed(list(zip(cut_at, names[:-1]))):
            expr = nw.when(col < cut).then(nw.lit(label)).otherwise(expr)
        expr = nw.when(~col.is_null()).then(expr)
        _say_groups_in(self._frame.with_columns(expr.alias(name)), name, names)
        return self._put_column(name, expr, f'add group column "{name}" from {from_column} (cut at {list(cut_at)})')

    def _equal_groups(self, name, from_column, n, names, same_width=False, for_each_group_in=None):
        """add_group_column(into_equal_groups=n): pandas pd.qcut(x, n) / Polars qcut(n); groups 0..n-1 or names=.
        same_width=True: into_equal_steps=n, pandas pd.cut(x, n), steps of the same width.
        for_each_group_in= (reflex sweep, 2026-12-02): the same cut inside each group, as pandas
        df.groupby(keys)[column].transform(lambda s: pd.qcut(s, n, labels=False))."""
        step = "add_group_column"
        option = "into_equal_steps" if same_width else "into_equal_groups"
        example = (f'For example: table.add_group_column("{"band" if same_width else "quarter"}", from_column="marks", '
                   f'{option}=4)   (with sdata.get_example("marks"))')
        self._check_new_name(name, step)
        if not isinstance(from_column, str):
            raise SimplydataError(f"{option}= needs from_column= with one column name.\n{example}")
        self._need_columns(from_column)
        self._need_numbers(from_column, step=step)
        keys = self._group_keys(for_each_group_in, example)
        if from_column in keys:
            raise SimplydataError(f'"{from_column}" is the column to cut, so it cannot also make the groups.')
        if isinstance(n, bool) or not isinstance(n, int) or n < 2:
            raise SimplydataError(f"{option}= is how many groups to make: a whole number, 2 or more.\n{example}")
        if names is not None and (not isinstance(names, (list, tuple)) or len(names) != n
                                  or not all(isinstance(v, str) for v in names)):
            raise SimplydataError(f"names= needs {n} group names in quotes, one for each group, smallest values "
                                  f"first.\n{example}")
        labels = list(names) if names is not None else list(range(n))  # pandas labels=False: from 0
        # one parent for both engines: pandas qcut (Polars qcut makes empty groups where pandas refuses, and its
        # replacement bin_quantiles cuts at data values), so a Polars table gets the very same groups and cut points
        import pandas as pd

        series = self._frame[from_column].to_pandas().astype("float64")

        def cut(part, where=""):
            """pandas pd.cut / pd.qcut of one part of the column: (the group of each row, the cut points)."""
            filled = int(part.notna().sum())
            if filled < n:
                raise SimplydataError(f'"{from_column}"{where} has {filled} filled cells, too few for {n} groups.')
            if same_width:  # pandas pd.cut(marks, 4): 4 steps of the same width over the range
                if part.dropna().nunique() < 2:
                    raise SimplydataError(f'"{from_column}"{where} has one value only, so it has no range to cut into '
                                          "steps.")
                return pd.cut(part, n, labels=labels, retbins=True)
            try:
                return pd.qcut(part, n, labels=labels, retbins=True)  # pandas pd.qcut(marks, 4)
            except ValueError as error:  # duplicate edges: the parent's refusal, said in words below
                raise SimplydataError(
                    f'"{from_column}"{where} has too many equal values to cut it into {n} groups of about equal size '
                    f"(two cut points would be the same value). Make fewer groups, such as into_equal_groups="
                    f"{max(2, n - 1)}, or give cut_at= yourself.\n({str(error).splitlines()[0]})") from None

        if keys:
            found = pd.Series([None] * len(series), dtype=object)
            per_group = []
            parts = self._frame.select(*keys).to_pandas().reset_index(drop=True)
            for key, rows in parts.groupby(keys, sort=False, dropna=False).indices.items():
                key = key if isinstance(key, tuple) else (key,)
                said = ", ".join("(empty)" if pd.isna(k) else str(k) for k in key)
                got, edges = cut(series.iloc[rows].reset_index(drop=True), f" in the group {said}")
                found.iloc[rows] = got.astype(object).to_numpy()
                per_group.append((said, edges))
        else:
            found, edges = cut(series)
        values = [None if pd.isna(v) else (int(v) if names is None else str(v)) for v in found.astype(object)]
        if self._frame.implementation.is_polars():
            import polars as pl

            groups = pl.Series(name, values, dtype=pl.Int64 if names is None else pl.String)
        else:  # whole group numbers stay whole next to an empty cell (pandas Int64)
            groups = pd.Series(values, name=name, dtype="Int64" if names is None else object)
            if names is None and not groups.isna().any():
                groups = groups.astype("int64")
        frame = self._frame.with_columns(nw.from_native(groups, series_only=True).alias(name))
        what = f"{n} equal steps" if same_width else f"{n} equal groups"
        if keys:
            label = ", ".join(keys)
            kind = "steps of the same width" if same_width else "groups with about the same number of rows"
            parent = "pd.cut" if same_width else "pd.qcut"
            print(f'"{name}" puts each row into one of {n} {kind} by "{from_column}", within each group of {label} '
                  f"(pandas groupby().transform({parent}); a value on a cut point goes into the lower group). The cut "
                  "points:")
            for said, edges in per_group[:10]:
                print(f"  {said}: " + ", ".join(f"{float(c):g}" for c in edges[1:-1]))
            if len(per_group) > 10:
                print(f"  ... and {len(per_group) - 10} more groups")
            return self._finish(name, frame, f'add group column "{name}" from {from_column} ({what} in each {label})')
        shown = ", ".join(f"{float(c):g}" for c in edges[1:-1])
        if same_width:
            low, high = float(series.min()), float(series.max())
            print(f'"{name}" puts each row into one of {n} steps of the same width ({(high - low) / n:g}) from '
                  f'{low:g} to {high:g} of "{from_column}", cut at {shown} (a value on a cut point goes into the lower '
                  "group; pandas pd.cut, which also widens the range by 0.1 % so the smallest value is inside).")
        else:
            print(f'"{name}" puts each row into one of {n} groups with about the same number of rows, by '
                  f'"{from_column}", cut at {shown} (a value on a cut point goes into the lower group).')
        return self._finish(name, frame, f'add group column "{name}" from {from_column} ({what})')

    def _group_by_rules(self, name, rules, otherwise):
        example = ('For example: table.add_group_column("result", rules={"marks >= 80": "top", "marks >= 50": "pass"}, '
                   'otherwise="fail")   (with sdata.get_example("marks"))')
        if isinstance(rules, dict):
            pairs = list(rules.items())
        elif isinstance(rules, (list, tuple)) and all(isinstance(p, (list, tuple)) and len(p) == 2 for p in rules):
            pairs = [tuple(p) for p in rules]
        else:
            raise SimplydataError(
                "rules= should pair each condition with its group name, in curly brackets or as a list of pairs.\n"
                + example
            )
        if not pairs:
            raise SimplydataError("rules= needs at least one rule.\n" + example)
        labels = [label for _, label in pairs] + ([otherwise] if otherwise is not None else [])
        kinds = {"text" if isinstance(v, str) else "number" if _is_number(v) else "other" for v in labels}
        if "other" in kinds:
            raise SimplydataError("Each group name (and otherwise=) should be text or a number.\n" + example)
        if len(kinds) > 1:
            raise SimplydataError(
                "The group names (and otherwise=) should all be text or all be numbers, so the column holds one kind."
            )
        from .conditions import _ConditionReader, empty_cells_note  # conditions.py builds on this module

        conditions, used = [], []
        for condition, _ in pairs:
            if not isinstance(condition, str):
                raise SimplydataError(f"Each rule should be a condition in quotes, like \"marks >= 80\".\n{example}")
            reader = _ConditionReader(condition, self._frame, where="rules=")
            true, false = reader.read()
            conditions.append((true.fill_null(False), false.fill_null(False)))
            used += [c for c in reader.used if c not in used]
        result = nw.lit(otherwise) if otherwise is not None else None
        for (cond, _), (_, label) in reversed(list(zip(conditions, pairs))):
            result = (nw.when(cond).then(nw.lit(label)) if result is None
                      else nw.when(cond).then(nw.lit(label)).otherwise(result))
        frame = self._frame.with_columns(result.alias(name))
        _say_groups_in(frame, name, labels)
        # rows where a rule could not be checked (an empty cell) before an earlier rule matched
        met, unknown = nw.lit(False), nw.lit(False)
        for true, false in conditions:
            unknown = unknown | (~met & ~true & ~false)
            met = met | true
        _, note = empty_cells_note(self._frame, nw.lit(False), ~unknown, used, what="rule")
        if note:
            print(note)
        rule_words = "; ".join(f"{cond} -> {_plain(label)}" for cond, label in pairs)
        if otherwise is not None:
            rule_words += f"; otherwise {_plain(otherwise)}"
        return self._finish(name, frame, f'add group column "{name}" by rules ({rule_words})')

    @friendly(renamed={"for_each": "for_each_group_in"},
              pointers={"method": 'when_tied= ("share the best place", "share the average place", "no gaps" or '
                                  '"in table order")'})
    def add_rank_column(self: _Same, name=None, from_column=None, biggest_first=True, for_each_group_in=None,
                        when_tied="share the best place") -> _Same:
        """Add a column with each row's place: 1 for the biggest value, 2 for the next, and so on.

        The biggest value gets place 1 (biggest_first=False gives 1 to the smallest). Rows that
        tie share the best place and the next place is skipped, as in sports tables: 1, 2, 2, 4.
        Empty cells get no place.
        table = sdata.get_example("marks")
        table.add_rank_column("place", from_column="marks")
        for_each_group_in= starts the places again at 1 in each group. when_tied= says what rows
        that tie get: "share the best place" (1, 2, 2, 4), "share the average place" (1, 2.5, 2.5, 4),
        "no gaps" (1, 2, 2, 3) or "in table order" (1, 2, 3, 4). As pandas
        groupby("subject")["marks"].rank(method="min" / "average" / "dense" / "first") and Polars
        rank(method=...).over("subject"):
          table.add_rank_column("place", from_column="marks", for_each_group_in="subject", when_tied="share the average place")
        """
        self._check_new_name(name, "add_rank_column")
        if not isinstance(from_column, str):
            raise SimplydataError(
                "add_rank_column() needs from_column= with one column name, for example\n"
                'table.add_rank_column("place", from_column="marks")   (with sdata.get_example("marks"))'
            )
        if not isinstance(biggest_first, bool):
            raise SimplydataError("biggest_first= should be True or False.")
        self._need_columns(from_column)
        self._check_choice("add_rank_column", "when_tied", when_tied, tuple(WHEN_TIED))
        keys = self._group_keys(for_each_group_in, 'For example: table.add_rank_column("place", from_column="marks", '
                                                   'for_each_group_in="subject")   (with sdata.get_example("marks"))')
        method = WHEN_TIED[when_tied]
        expr = nw.col(from_column).rank(method, descending=biggest_first)  # pandas rank(method=), Polars rank(method=)
        if keys:
            expr = expr.over(*keys)  # pandas groupby(keys)[column].rank(...), Polars rank(...).over(keys)
        if self._frame[from_column].null_count() == 0 and method != "average":
            expr = expr.cast(nw.Int64)
        order = "biggest first" if biggest_first else "smallest first"
        more = ""
        if keys or when_tied != "share the best place":
            group = f" in each {', '.join(keys)}" if keys else ""
            print(f'"{name}" is each row\'s place by {from_column}{group} ({order}); rows that tie: {when_tied}.')
            more = (f", for each {', '.join(keys)}" if keys else "") + (
                f", {when_tied}" if when_tied != "share the best place" else "")
        else:  # reflex sweep (2026-12-02): the defaults said out loud, as pandas rank(method="min") gives them
            end = "biggest" if biggest_first else "smallest"
            print(f"\"{name}\" is each row's place by {from_column}: 1 is the {end}; "
                  "rows that tie share the best place (1, 2, 2, 4); empty cells get no place.")
        return self._put_column(name, expr, f'add rank column "{name}" from {from_column} ({order}{more})')

    @friendly(renamed={"for_each": "for_each_group_in"})
    def add_z_score_column(self: _Same, name=None, from_column=None, for_each_group_in=None) -> _Same:
        """Add a column with each value's z-score: how many standard deviations it lies above the average.

        A z-score of 2 is two standard deviations above the average, -1 one below. It puts
        columns measured in different units on one scale. SciPy stats.zscore(ddof=1), as R
        scale(). for_each_group_in= works it out within each group. Empty cells stay empty.
        table = sdata.get_example("marks")
        table.add_z_score_column("marks_z", from_column="marks", for_each_group_in="subject")
        """
        import numpy as np
        from scipy import stats

        step = "add_z_score_column"
        example = 'table.add_z_score_column("marks_z", from_column="marks")   (with sdata.get_example("marks"))'
        self._check_new_name(name, step)
        if not isinstance(from_column, str):
            raise SimplydataError(f"{step}() needs from_column= with one column name, for example\n{example}")
        self._need_columns(from_column)
        if not self._frame.schema[from_column].is_numeric():
            raise SimplydataTypeError(f'{step}() needs a column of numbers; "{from_column}" is not one.')
        keys = [for_each_group_in] if isinstance(for_each_group_in, str) else list(for_each_group_in or [])
        self._need_columns(*keys)
        values = self._frame[from_column].cast(nw.Float64).to_numpy().astype(float)
        groups = [tuple(r) for r in self._frame.select(keys).rows()] if keys else [()] * len(values)
        z = np.full(len(values), np.nan)
        for key in dict.fromkeys(groups):
            where = np.array([g == key for g in groups])
            kept = where & ~np.isnan(values)
            if kept.sum() >= 2:
                z[kept] = stats.zscore(values[kept], ddof=1)
        frame = self._frame.with_columns(nw.new_series(name, z, nw.Float64, backend=self._frame.implementation))
        where = " within each " + " and ".join(f'"{k}"' for k in keys) if keys else ""
        print(f'"{name}" is how many standard deviations each "{from_column}" lies above (or, below 0, under) the '
              f"average{where}: SciPy zscore(ddof=1), as R scale().")
        return self._finish(name, frame, f'add z-score column "{name}" from {from_column}')

    @friendly
    def add_is_empty_column(self: _Same, name=None, from_column=None) -> _Same:
        """Add a true/false column: True where a cell of from_column is empty.

        Add it before filling empty cells, to keep track of which values were filled in.
        table = sdata.get_example("shop")
        table.add_is_empty_column("sales_was_empty", from_column="sales")
        """
        from .conditions import _empty_in  # what counts as empty: missing, NaN or blank text

        self._check_new_name(name, "add_is_empty_column")
        if not isinstance(from_column, str):
            raise SimplydataError(
                "add_is_empty_column() needs from_column= with one column name, for example\n"
                'table.add_is_empty_column("sales_was_empty", from_column="sales")   (with sdata.get_example("shop"))'
            )
        self._need_columns(from_column)
        expr = _empty_in(self._frame, from_column).fill_null(True)
        n = int(self._frame.select(expr.cast(nw.Int64).sum()).item() or 0) if len(self._frame) else 0
        print(f'"{name}" is True in {_rows_word(n)} (where {from_column} is empty) and False in the other '
              f"{_rows_word(len(self._frame) - n)}.")
        return self._put_column(name, expr, f'add is-empty column "{name}" from {from_column}')

    # ------------------------------------------------------------------ dates
    @friendly
    def add_column_with_part_of_date(self: _Same, name=None, from_column=None, part=None) -> _Same:
        """Add a column with one part of each date, such as its year, month or weekday.

        part= can be "year", "quarter" (1 to 4), "month" (1 to 12), "month name" ("March"),
        "week" (the ISO week number, 1 to 53), "day" (day of the month), "weekday" (1 is
        Monday ... 7 is Sunday, as in the ISO 8601 standard), "weekday name" ("Monday"),
        "day of year" (1 to 366), "hour" or "minute". Empty dates give empty cells.
        Weekday and month names keep calendar order (pandas ordered Categorical, Polars Enum): sort_by, groups and
        charts go Monday to Sunday and January to December; table.turn_into_text("weekday") makes them plain text.
          table = sdata.get_example("shop")
          table.add_column_with_part_of_date("weekday", from_column="date", part="weekday name")  # which weekday was each day?
        More parts: "date" (the day, without the time), "time" (the time of day), "second",
        "is weekend" (True on Saturday and Sunday), "days in month" (28 to 31), "is month end" (True
        on the last day of a month), "is leap year", and "year and month" (text such as "2026-03", to
        group by month across years). And "is month start", "is quarter start", "is quarter end", "is year
        start", "is year end" (True or False, as pandas dt.is_month_start ...), "month end" (the date of the last
        day of the month, Polars dt.month_end()), "is working day" (Monday to Friday, as NumPy is_busday and
        Polars dt.is_business_day()) and "unix time" (seconds since 1 January 1970 UTC, Polars dt.epoch("s")).
        "millisecond" (0 to 999), "microsecond" and "nanosecond" are the part of each time within its second, for
        sensor and log data (Polars dt.millisecond(), dt.microsecond(), dt.nanosecond(), on both engines).
        As pandas dt.normalize(), dt.time, dt.second, dt.dayofweek >= 5,
        dt.days_in_month, dt.is_month_end, dt.is_leap_year and dt.strftime("%Y-%m"), and Polars
        dt.truncate("1d"), dt.time(), dt.second(), dt.weekday() >= 6, dt.days_in_month(),
        dt.month_end(), dt.is_leap_year() and dt.to_string("%Y-%m"):
          table.add_column_with_part_of_date("weekend", from_column="date", part="is weekend")
        A column with a time zone is read on its own clock by Polars, on a pandas table too: local
        clock times before 1970 follow the main world time-zone data (IANA), the same on every computer.
        """
        had = isinstance(name, str) and name in self._columns
        self._part_of_date(name, from_column, part)
        return self._say_new_column(name, had, f' (part="{part}" of "{from_column}")')

    def _part_of_date(self, name, from_column, part):
        step = "add_column_with_part_of_date"
        example = ('For example: table.add_column_with_part_of_date("weekday", from_column="date", part="weekday name")'
                   '   (with sdata.get_example("shop"))')
        self._check_new_name(name, step)
        if not isinstance(from_column, str):
            raise SimplydataError(f"add_column_with_part_of_date() needs from_column= with the date column.\n{example}")
        self._need_columns(from_column)
        if part is None:
            raise SimplydataError(
                "add_column_with_part_of_date() needs part= to say which part of the date, such as part=\"month\".\n"
                "You can use: " + ", ".join(f'"{p}"' for p in DATE_PARTS)
            )
        self._check_choice(step, "part", part, DATE_PARTS)
        kind = self._kind(from_column)
        if kind != "date":
            hint = (f' If it holds dates written as text or years, first write table.turn_into_dates("{from_column}").'
                    if kind in ("text", "number") else "")
            raise SimplydataError(f'"{from_column}" holds {kind} values, not dates.{hint}\n{example}')
        dtype = self._frame.schema[from_column]
        if part in _TIME_PARTS and dtype == nw.Date:
            raise SimplydataError(f'"{from_column}" holds dates without a time of day, so it has no {part}s.')
        if part in ("millisecond", "microsecond", "nanosecond"):  # families for 100 %, batch 31 (T7)
            from .text_date_words import sub_second_part

            return sub_second_part(self, name, from_column, part)
        col = nw.col(from_column)
        zoned = _zone_clock.on_pandas_with_zone(self._frame, [from_column])
        if part == "week" and not zoned:
            return self._finish(name, self._iso_week(name, from_column), f'add date part column "{name}" = week of {from_column}')
        if part in ("time", "days in month", "is month end", "is leap year", *_POLARS_PARTS) and not zoned:
            return self._finish(name, self._native_date_part(name, from_column, part),
                                f'add date part column "{name}" = {part} of {from_column}')
        expr = {
            "year": lambda: col.dt.year(),
            "quarter": lambda: (col.dt.month() - 1) // 3 + 1,
            "month": lambda: col.dt.month(),
            "month name": lambda: col.dt.month().replace_strict(
                dict(enumerate(MONTH_NAMES, 1)), return_dtype=nw.String),
            "day": lambda: col.dt.day(),
            "weekday": lambda: col.dt.weekday(),
            "weekday name": lambda: col.dt.weekday().replace_strict(
                dict(enumerate(WEEKDAY_NAMES, 1)), return_dtype=nw.String),
            "day of year": lambda: col.dt.ordinal_day(),
            "hour": lambda: col.dt.hour(),
            "minute": lambda: col.dt.minute(),
            "date": lambda: col.dt.truncate("1d"),  # pandas dt.normalize() (dt.floor("D")), Polars dt.truncate("1d")
            "second": lambda: col.dt.second(),
            "is weekend": lambda: nw.when(~col.is_null()).then(col.dt.weekday() >= 6),  # 6 and 7: Sat and Sun (ISO)
            "year and month": lambda: col.dt.to_string("%Y-%m"),  # pandas dt.strftime, Polars dt.to_string
        }.get(part, lambda: None)()
        # owner, 2026-12-03 (pilot finding 6): weekday and month names keep calendar order, in each parent's own
        # ordered type (pandas ordered Categorical, Polars Enum), so sorting, counting, groups and charts follow it
        calendar = {"month name": MONTH_NAMES, "weekday name": WEEKDAY_NAMES}.get(part)
        if zoned:  # the clock of a time zone: Polars' rules on both engines (simplydata._zone_clock)
            frame = self._frame.with_columns(self._zoned_date_part(name, from_column, part, expr))
            if frame[name].null_count() == 0 and part not in _NOT_WHOLE_NUMBER_PARTS:
                frame = frame.with_columns(nw.col(name).cast(nw.Int64))
            if calendar:
                frame = frame.with_columns(nw.col(name).cast(nw.Enum(list(calendar))))
            return self._finish(name, frame, f'add date part column "{name}" = {part} of {from_column}')
        if calendar:
            expr = expr.cast(nw.Enum(list(calendar)))
        if part not in ("month name", "weekday name", "date", "is weekend", "year and month") and \
                self._frame[from_column].null_count() == 0:
            expr = expr.cast(nw.Int64)
        return self._put_column(name, expr, f'add date part column "{name}" = {part} of {from_column}')

    def _zoned_date_part(self, name, column, part, expr):
        """A date part of a pandas column with a time zone, worked out by Polars on the column's own clock (the
        same rules as on a Polars table) and given back as a pandas column: the narwhals expression on a Polars
        frame, or Polars dt.week(), dt.time(), dt.days_in_month(), dt.month_end(), dt.is_leap_year()."""
        import polars as pl

        values = _zone_clock.as_polars(self._frame, column)
        if expr is not None:
            out = nw.from_native(pl.DataFrame({column: values}), eager_only=True).select(expr.alias(name))[name]
            out = out.to_native()
        else:
            out = pl.DataFrame({"d": values}).select(_polars_part(pl.col("d"), part).alias(name))[name]
        index = self._frame[column].to_native().index
        return nw.from_native(_zone_clock._back_to_pandas(out, index), series_only=True).alias(name)

    def _native_date_part(self, name, column, part):
        """The date parts narwhals has no word for, from each engine: pandas dt.time, dt.days_in_month,
        dt.is_month_end, dt.is_leap_year; Polars dt.time(), dt.days_in_month(), dt.month_end(), dt.is_leap_year().
        An empty date gives an empty cell (pandas gives False for NaT in the yes/no parts)."""
        native = self._frame[column].to_native()
        if self._frame.implementation.is_polars():
            import polars as pl

            frame = pl.DataFrame({"d": native})
            values = frame.select(_polars_part(pl.col("d"), part).alias(name))[name]
        elif part in _POLARS_PARTS:  # Polars on a pandas column too: one rule on both engines
            import polars as pl

            values = pl.DataFrame({"d": pl.from_pandas(native)}).select(_polars_part(pl.col("d"), part).alias(name))
            values = _zone_clock._back_to_pandas(values[name], native.index)
        else:
            empty = native.isna()
            values = {"time": lambda: native.dt.time, "days in month": lambda: native.dt.days_in_month,
                      "is month end": lambda: native.dt.is_month_end,
                      "is leap year": lambda: native.dt.is_leap_year}[part]()
            if empty.any():
                values = values.astype(object).where(~empty, None)
            elif part == "days in month":
                values = values.astype("int64")
            values = values.rename(name)
        return self._frame.with_columns(nw.from_native(values, series_only=True).alias(name))

    def _iso_week(self, name, column):
        """ISO week numbers (weeks start on Monday; week 1 holds the year's first Thursday)."""
        native = self._frame[column].to_native()
        if self._frame.implementation.is_polars():
            weeks = native.dt.week().rename(name)
        else:
            import numpy as np
            import pandas as pd

            week = native.dt.isocalendar().week
            values = week.to_numpy(dtype="float64", na_value=np.nan)
            weeks = pd.Series(values if week.isna().any() else values.astype("int64"), index=native.index, name=name)
        return self._frame.with_columns(nw.from_native(weeks, series_only=True).alias(name))

    # ------------------------------------------------------------------ text
    @friendly
    def split_column(self: _Same, column=None, separator=None, into=None, written_as=None,
                     from_the_end=False) -> _Same:
        """Split a text column into several columns at a separator, such as a comma or a space.

        separator= is a space unless you give another; into= names the new columns; they take the place of
        the old column. The last new
        column keeps the rest of the text when there are more pieces. Spaces at the ends of
        each piece are removed, and missing pieces give empty cells.
          table = sdata.get_example("fruit")
          table.split_column("shop", separator=" ", into=["shop_kind", "shop_word"])
        written_as="json" reads JSON text in each cell ({"site": "N1", "depth": 12}) into one column for each field,
        named after it; a record inside a record gives "site.name" columns (as sdata.table names them for a .json
        file), and a list its values joined with ";". A record (struct) column, as Parquet files and Polars keep
        them, splits the same way without written_as=. As Polars str.json_decode() and unnest() on both engines
        (pandas json_normalize gives the same columns):
          table = sdata.table({"raw": ['{"site": "N1", "depth": 5}', '{"site": "N2", "depth": 10}']})
          table.split_column("raw", written_as="json")
        from_the_end=True splits at the last separators instead, so the first new column keeps the rest of the
        text (pandas str.rsplit, on both engines; with two columns it is str.rpartition without the separator):
          table = sdata.table({"file": ["fjord.2026.csv", "rain.csv"]})
          table.split_column("file", separator=".", into=["name", "ending"], from_the_end=True)
        """
        step = "split_column"
        example = ('For example: table.split_column("shop", separator=" ", into=["shop_kind", "shop_word"])'
                   '   (with sdata.get_example("fruit"))')
        if not isinstance(column, str):
            raise SimplydataError(f".split_column() needs the column to split first.\n{example}")
        self._need_columns(column)
        from .text_date_words import is_record_column, split_record_column

        if written_as is not None or is_record_column(self._frame, column):  # families for 100 %, batch 31 (T4)
            if from_the_end is not False:
                raise SimplydataError("from_the_end=True splits text at a separator; a JSON or record column splits "
                                      "into its fields, so leave from_the_end= out there.")
            return split_record_column(self, column, written_as, into, separator)
        separator = " " if separator is None else separator
        self._text_of(step, column, example)
        if not isinstance(separator, str) or separator == "":
            raise SimplydataError(f'separator= should be the text to split at, like separator="," or separator=" ".\n{example}')
        if not isinstance(into, (list, tuple)) or len(into) < 2 or not all(isinstance(n, str) and n.strip() for n in into):
            raise SimplydataError(f"into= needs a list of two or more names for the new columns.\n{example}")
        if len(set(into)) != len(into):
            raise SimplydataError("into= needs different names for the new columns.")
        if not isinstance(from_the_end, bool):
            raise SimplydataError("from_the_end= needs True or False (no quotes).")
        taken = [n for n in into if n in self._columns and n != column]
        if taken:
            raise SimplydataError(
                f"The table already has a column called {', '.join(taken)}. Choose other names in into=, "
                "or remove that column first."
            )
        k = len(into)
        native = self._frame[column].to_native()
        if from_the_end:  # batch 32 (S6): pandas str.rsplit on both engines (Polars has no split from the end)
            import pandas as pd

            split = self._frame[column].to_pandas().astype(object).str.rsplit(separator, n=k - 1, expand=True)
            cells = [[None if pd.isna(v) else str(v) for v in split[i]] if i in split.columns else [None] * len(split)
                     for i in range(k)]
            frame = self._frame.with_columns([nw.new_series(n, c, nw.String, backend=self._frame.implementation)
                                              for n, c in zip(into, cells)])
        elif self._frame.implementation.is_polars():
            parts = native.str.splitn(separator, k)
            pieces = [parts.struct.field(f"field_{i}").rename(into[i]) for i in range(k)]
        else:
            import pandas as pd

            split = native.str.split(separator, n=k - 1, expand=True, regex=False)
            pieces = [split[i].rename(into[i]) if i in split.columns
                      else pd.Series(None, index=native.index, dtype=native.dtype, name=into[i]) for i in range(k)]
        if not from_the_end:
            frame = self._frame.with_columns([nw.from_native(p, series_only=True).cast(nw.String).alias(n)
                                              for p, n in zip(pieces, into)])
        frame = frame.with_columns([_blank_to_empty(nw.col(n).str.strip_chars()).alias(n) for n in into])
        position = self._columns.index(column)
        others = [c for c in self._columns if c != column]
        frame = frame.select([*others[:position], *into, *others[position:]])
        source = "_simplydata_source_"
        filled_frame = (frame.with_columns(self._frame[column].alias(source))
                        .filter(~_blank_to_empty(nw.col(source).cast(nw.String)).is_null()))
        rest = into[0] if from_the_end else into[-1]  # the column that keeps the rest of a longer text
        short = int(filled_frame.select(nw.col(into[-1]).is_null().cast(nw.Int64).sum()).item() or 0) if len(filled_frame) else 0
        longer = int(filled_frame.select(nw.col(rest).str.contains(separator, literal=True).fill_null(False)
                                         .cast(nw.Int64).sum()).item() or 0) if len(filled_frame) else 0
        gone = "" if column in into else f' The column "{column}" is replaced by them.'
        where = " from the end (pandas str.rsplit)" if from_the_end else ""
        print(f'Split "{column}" at {_plain(separator)}{where} into {", ".join(into)}.{gone}')
        if short:
            print(f"{_cells_word(short)} had fewer than {k} pieces, so {into[-1]} is empty there.")
        if longer:
            print(f"{_cells_word(longer)} had more than {k} pieces; the rest stays in {rest}.")
        return self._change(f"split {column} at {_plain(separator)}{where} into {', '.join(into)}", frame)

    @friendly(renamed={"pattern": "matches_pattern"},
              pointers={"case": "capitals_matter= (case=False is capitals_matter=False)",
                        "ignore_case": "capitals_matter=False", "regex": "matches_pattern="})
    def replace_text_in(self: _Same, column=None, old=None, with_value=None, matches_pattern=None,
                        capitals_matter=True) -> _Same:
        """Replace a piece of text inside the cells of a text column, wherever it appears.

        The old text is plain text and capitals matter. with_value="" removes it.
          table = sdata.get_example("fruit")
          table.replace_text_in("shop", " shop", with_value="")
        matches_pattern= takes a regular expression instead of plain text (a pattern language for
        text: \\d means a digit, \\s a space, + "one or more"):
          table.replace_text_in("shop", matches_pattern=r"\\s+", with_value="_")
        capitals_matter=False finds the old text in any capitals (" Shop", " SHOP"), as pandas
        str.replace(case=False) and Polars str.replace_all("(?i)..."):
          table.replace_text_in("shop", " SHOP", with_value="", capitals_matter=False)
        Round brackets in the pattern keep a piece of what was found: \\1 in with_value= is the first piece, \\2 the
        second, \\0 everything found, as in pandas str.replace (Polars writes $1, $2). "Ann Lee" becomes "Lee, Ann":
          table = sdata.table({"name": ["Ann Lee", "Bo Dahl"]})
          table.replace_text_in("name", matches_pattern=r"(\\w+) (\\w+)", with_value=r"\\2, \\1")
        """
        if isinstance(column, (list, tuple)):  # several columns, one after the other (one step for undo)
            given = {k: v for k, v in locals().items() if k not in ("self", "column", "__class__")}
            return self._each_column("replace_text_in", column, given)
        step = "replace_text_in"
        example = 'For example: table.replace_text_in("shop", " shop", with_value="")   (with sdata.get_example("fruit"))'
        if not isinstance(column, str):
            raise SimplydataError(f".replace_text_in() needs the column first.\n{example}")
        self._need_columns(column)
        text = self._text_of(step, column, example)
        if (old is None) == (matches_pattern is None):
            raise SimplydataError(
                ".replace_text_in() needs the old text, or matches_pattern= for a regular expression (one of the two).\n" + example
            )
        if with_value is None:
            raise SimplydataError(f'.replace_text_in() needs with_value= the new text (with_value="" removes it).\n{example}')
        if not isinstance(with_value, str):
            raise SimplydataError(f'with_value= should be text in quotes, like with_value="{with_value}".')
        if not isinstance(capitals_matter, bool):
            raise SimplydataError("capitals_matter= should be True or False.")
        if not capitals_matter and old is not None:
            if not isinstance(old, str) or old == "":
                raise SimplydataError("The old text should be some text in quotes.\n" + example)
            # the plain text as a pattern: each sign that means something in a pattern (in Python re and in Polars'
            # Rust regex alike) gets a backslash in front, so the text is found as written
            plain_old, matches_pattern, old = old, _PATTERN_SIGNS.sub(r"\\\g<0>", old), None
        else:
            plain_old = None
        if old is not None:
            if not isinstance(old, str) or old == "":
                raise SimplydataError(
                    "The old text should be some text in quotes. To change whole values (also numbers) use "
                    'table.replace_values_in().\n' + example
                )
            found = text.str.contains(old, literal=True)
            new = text.str.replace_all(old, with_value, literal=True)
            what = _plain(old)
        else:
            self._check_pattern(matches_pattern)
            # one rule on both engines: \\1 is a piece of the pattern, every other sign stands for itself
            polars = self._frame.implementation.is_polars() or not capitals_matter
            value = (with_value.replace("$", "$$") if plain_old is not None else
                     _with_pieces(with_value, matches_pattern, polars))
            if capitals_matter:
                found = text.str.contains(matches_pattern, literal=False)
                new = text.str.replace_all(matches_pattern, value, literal=False)
            else:  # capitals do not matter: Polars str.replace_all("(?i)...") for both engines, so it is one rule
                found, new = self._replace_any_capitals(column, matches_pattern, value)
            what = (_plain(plain_old) if plain_old is not None else f"the pattern {_plain(matches_pattern)}") + (
                "" if capitals_matter else " (capitals do not matter)")
        try:
            with warnings.catch_warnings():  # pandas warns about brackets ( ) in a pattern used for finding
                warnings.simplefilter("ignore", UserWarning)
                n = int(self._frame.select(found.fill_null(False).cast(nw.Int64).sum()).item() or 0) if len(self._frame) else 0
            frame = self._frame.with_columns(new.alias(column))
        except Exception as error:
            raise self._pattern_engine_error(matches_pattern, error) from None
        print(f"Replaced {what} in {_cells_word(n)} of {column}.")
        return self._change(f"replace {what} in {column} with {_plain(with_value)}", frame)

    def _replace_any_capitals(self, column, pattern, with_value):
        """replace_text_in(capitals_matter=False): each different value of the column is changed by Polars
        str.replace_all("(?i)" + pattern) (the Rust rules: Unicode simple case folding), on pandas tables too, and
        the column takes the new values (narwhals replace_strict). with_value is written for Polars ($$ is a $).
        Gives (found, new) as expressions."""
        from .rows import _found_among, _text_values

        import polars as pl

        values = _text_values(self._frame, column)
        try:
            changed = pl.Series(values, dtype=pl.String).str.replace_all("(?i)" + pattern, with_value).to_list()
        except Exception as error:  # noqa: BLE001 - the parent's refusal, said in words
            raise self._pattern_engine_error(pattern, error) from None
        mapping = dict(zip(values, changed))
        found = _found_among(column, values, [old != new for old, new in mapping.items()])
        text = nw.col(column).cast(nw.String)
        new = text.replace_strict(mapping, default=text, return_dtype=nw.String) if mapping else text
        return found, new

    @staticmethod
    def _check_pattern(pattern):
        if not isinstance(pattern, str) or pattern == "":
            raise SimplydataError('matches_pattern= should be a regular expression in quotes, like matches_pattern=r"\\d+".')
        try:
            re.compile(pattern)
        except re.error as error:
            raise SimplydataError(f'matches_pattern= "{pattern}" is not a regular expression simplydata can read: {error}.') from None

    def _pattern_engine_error(self, pattern, error):
        if pattern is not None and self._frame.implementation.is_polars():
            return SimplydataError(
                f'The fast engine (Polars) could not use the pattern "{pattern}". It does not know a few '
                "pattern pieces, such as look-ahead (?=...) and look-behind (?<=...).\n"
                f"Details: {str(error).splitlines()[0]}"
            )
        return SimplydataError(f"The text could not be changed: {str(error).splitlines()[0]}")

    @friendly(renamed={"pattern": "matches_pattern"})
    def add_column_with_part_of_text(self: _Same, name=None, from_column=None, first_characters=None, last_characters=None,
                                     characters=None, before=None, after=None, matches_pattern=None,
                                     every_match=False, separator=None, position_of=None,
                                     from_json_path=None, from_the_end=False) -> _Same:
        """Add a column with one part of each text, such as its first letters or the text before a mark.

        Choose one way:
          first_characters=3   the first 3 characters (letters, digits, spaces and signs)
          last_characters=3    the last 3 characters
          characters=[1, 4]    characters 1, 2 and 3: counting from 0 with the end left out, as Python text[1:4]
          before=" "           the text before the first " "
          after=" "            the text after the first " "
          matches_pattern=r"\\d+"       the first piece that fits a regular expression; with
                               brackets ( ) in it, only the part inside the first brackets
        Cells where the mark or pattern is not found give empty cells.
          table = sdata.get_example("marks")
          table.add_column_with_part_of_text("initial", from_column="name", first_characters=1)
        every_match=True with matches_pattern= keeps every piece that fits, not only the first, joined with ";"
        (separator= for another mark), as pandas str.findall and Polars str.extract_all; split_into_rows then
        gives one row for each piece:
          table = sdata.table({"note": ["blaTEM1 and blaCTX", "none"]})
          table.add_column_with_part_of_text("genes", from_column="note", matches_pattern=r"bla[A-Z]+\\d*",
                                             every_match=True)
        position_of="an" gives where a piece of text starts, counting from 0 as in Python, and an empty cell where
        it is not found (pandas str.find and Python str.find, which give -1 there; capital letters matter):
          table = sdata.get_example("marks")
          table.add_column_with_part_of_text("where_an", from_column="name", position_of="an")
        from_json_path="site.name" gives one value out of JSON text in each cell (the field names joined with dots),
        as text, and an empty cell where there is no such value (Polars str.json_path_match("$.site.name"), on both
        engines):
          table = sdata.table({"raw": ['{"site": {"name": "Inner fjord"}}']})
          table.add_column_with_part_of_text("site", from_column="raw", from_json_path="site.name")
        from_the_end=True with position_of= gives where the last one starts (pandas str.rfind):
          table = sdata.get_example("marks")
          table.add_column_with_part_of_text("last_an", from_column="name", position_of="an", from_the_end=True)
        """
        step = "add_column_with_part_of_text"
        example = ('For example: table.add_column_with_part_of_text("initial", from_column="name", first_characters=1)'
                   '   (with sdata.get_example("marks"))')
        self._check_new_name(name, step)
        if not isinstance(from_column, str):
            raise SimplydataError(f"add_column_with_part_of_text() needs from_column= with the text column.\n{example}")
        self._need_columns(from_column)
        text = self._text_of(step, from_column, example)
        if every_match is not False and (every_match is not True or matches_pattern is None):
            raise SimplydataError("every_match=True goes with matches_pattern=, such as matches_pattern=r\"bla\\w+\".")
        if separator is not None and every_match is not True:
            raise SimplydataError("separator= goes with every_match=True: it is what goes between the pieces.")
        options = {"first_characters": first_characters, "last_characters": last_characters,
                   "characters": characters, "before": before, "after": after, "pattern": matches_pattern,
                   "position_of": position_of, "from_json_path": from_json_path}
        given = [k for k, v in options.items() if v is not None]
        if len(given) != 1:
            start = "needs one way to say which part" if not given else f"was given {len(given)} ways at once"
            raise SimplydataError(f"add_column_with_part_of_text() {start}. Choose one:\n{TEXT_PART_WAYS}")
        option = given[0]
        value = options[option]
        if not isinstance(from_the_end, bool):
            raise SimplydataError("from_the_end= needs True or False (no quotes).")
        if from_the_end and option != "position_of":
            raise SimplydataError('from_the_end=True goes with position_of=: where the last one starts, such as '
                                  'position_of="an", from_the_end=True.')
        if option == "position_of":  # families for 100 %, batches 1-2
            return self._text_position(name, from_column, value, from_the_end)
        if option == "from_json_path":  # families for 100 %, batch 31 (T5)
            from .text_date_words import json_path_column

            return json_path_column(self, name, from_column, value)
        if every_match is True:
            return self._every_match(name, from_column, matches_pattern, ";" if separator is None else separator)
        if option in ("first_characters", "last_characters"):
            if not _whole_number(value) or value < 1:
                raise SimplydataError(f"{option}= should be a whole number of characters, like {option}=3.")
            part = text.str.head(int(value)) if option == "first_characters" else text.str.tail(int(value))
            words = f"{option.split('_')[0]} {value} character{'' if value == 1 else 's'} of {from_column}"
            frame = self._frame.with_columns(_blank_to_empty(part).alias(name))
            return self._finish(name, frame, f'add text part column "{name}" = {words}')
        if option == "characters":
            if (not isinstance(value, (list, tuple)) or len(value) != 2 or not all(_whole_number(v) for v in value)
                    or ((value[0] < 0) == (value[1] < 0) and value[1] <= value[0])):  # [2, 1] keeps nothing: a slip
                raise SimplydataError(
                    "characters= needs two whole numbers, as a Python slice text[start:stop]: the first character "
                    "to keep, counting from 0, and the one after the last. characters=[1, 4] keeps characters 1, 2 "
                    "and 3, as \"Ahmed\"[1:4] is \"hme\"; negative numbers count from the end, as [-3, ...] does "
                    "in Python."
                )
            start, stop = int(value[0]), int(value[1])
            if start >= 0 and stop >= 0:
                part = text.str.slice(start, max(stop - start, 0))
                frame = self._frame.with_columns(_blank_to_empty(part).alias(name))
            else:  # from the end of each text, as Python's own slice text[start:stop]
                cells = [None if c is None else str(c)[start:stop] for c in self._frame[from_column].to_list()]
                frame = self._frame.with_columns(nw.new_series(name, cells, nw.String,
                                                               backend=self._frame.implementation))
                frame = frame.with_columns(_blank_to_empty(nw.col(name)).alias(name))
            words = f"characters [{start}:{stop}] of {from_column} (as Python text[{start}:{stop}])"
            return self._finish(name, frame, f'add text part column "{name}" = {words}')
        if option in ("before", "after"):
            if not isinstance(value, str) or value == "":
                raise SimplydataError(f'{option}= should be the mark in quotes, like {option}="_" or {option}=" ".')
            mark = _escape_mark(value)
            regex = rf"(?s)^(.*?){mark}" if option == "before" else rf"(?s){mark}(.*)$"
            words = f"text {option} the first {_plain(value)} in {from_column}"
            missing = f"no {_plain(value)}"
        else:
            self._check_pattern(matches_pattern)
            regex = matches_pattern if re.compile(matches_pattern).groups else f"({matches_pattern})"
            words = f"the part of {from_column} that fits {_plain(matches_pattern)}"
            missing = "no match for the pattern"
        native = self._frame[from_column].to_native()
        try:
            if self._frame.implementation.is_polars():
                found = native.str.extract(regex, 1)
            else:
                found = native.str.extract(regex, expand=True)[0]
        except Exception as error:
            raise self._pattern_engine_error(matches_pattern, error) from None
        found = nw.from_native(found, series_only=True).cast(nw.String).alias(name)
        frame = self._frame.with_columns(found)
        cleaned = nw.col(name).str.strip_chars() if option in ("before", "after") else nw.col(name)
        frame = frame.with_columns(_blank_to_empty(cleaned).alias(name))
        had_text = ~_blank_to_empty(nw.col(from_column).cast(nw.String)).is_null()
        n = int(frame.select((had_text & nw.col(name).is_null()).cast(nw.Int64).sum()).item() or 0) if len(frame) else 0
        if n:
            print(f'{_cells_word(n)} of {from_column} had {missing}, so "{name}" is empty there.')
        return self._finish(name, frame, f'add text part column "{name}" = {words}')

    def _text_position(self, name, from_column, piece, from_the_end=False):
        """position_of="an": where the piece starts, counting from 0 as in Python, or empty (pandas str.find, on both
        engines: it counts characters, where Polars str.find counts bytes). from_the_end=True (batch 32, S6): the last
        one (pandas str.rfind)."""
        if not isinstance(piece, str) or piece == "":
            raise SimplydataError('position_of= is a piece of text in quotes, such as position_of="an".')
        native = self._frame[from_column].to_pandas()
        # pandas str.find / str.rfind: -1 where it is not there
        found = native.str.rfind(piece) if from_the_end else native.str.find(piece)
        values = found.where((found >= 0) & native.notna())
        cells = [None if v != v else float(v) for v in values.to_numpy(dtype=float)]  # empty, not NaN, on Polars
        column = nw.new_series(name, cells, nw.Float64, backend=self._frame.implementation)
        frame = self._frame.with_columns(column)
        if frame[name].null_count() == 0:
            frame = frame.with_columns(nw.col(name).cast(nw.Int64))
        n = int(((found < 0) & native.notna()).sum())
        if n:
            print(f'{_cells_word(n)} of {from_column} had no {_plain(piece)}, so "{name}" is empty there.')
        last = "the last " if from_the_end else ""
        return self._finish(name, frame, f'add text part column "{name}" = position of {last}{_plain(piece)} in '
                                         f"{from_column}")

    def _every_match(self, name, from_column, pattern, separator):
        """every_match=True: every piece that fits the pattern, joined (pandas str.findall, Polars str.extract_all)."""
        self._check_pattern(pattern)
        if re.compile(pattern).groups:
            raise SimplydataError("every_match=True keeps the whole piece that fits, so leave out the brackets ( ) in "
                                  "the pattern (or write (?: ) for brackets that only group).")
        if not isinstance(separator, str):
            raise SimplydataError('separator= is the mark between the pieces, such as separator=";".')
        native = self._frame[from_column].to_native()
        try:
            if self._frame.implementation.is_polars():
                import polars as pl

                pieces = native.str.extract_all(pattern)  # Polars str.extract_all; empty pieces left out, as below
                found = pieces.list.eval(pl.element().filter(pl.element() != "")).list.join(separator)
                found = found.replace("", None)
            else:
                lists = native.str.findall(pattern)  # pandas str.findall
                kept = lists.map(lambda v: [m for m in v if m] if isinstance(v, list) else v)  # no empty pieces
                found = kept.map(lambda v: separator.join(v) if isinstance(v, list) and v else None)
        except Exception as error:
            raise self._pattern_engine_error(pattern, error) from None
        frame = self._frame.with_columns(nw.from_native(found, series_only=True).cast(nw.String).alias(name))
        had_text = ~_blank_to_empty(nw.col(from_column).cast(nw.String)).is_null()
        n = int(frame.select((had_text & nw.col(name).is_null()).cast(nw.Int64).sum()).item() or 0) if len(frame) else 0
        if n:
            print(f'{_cells_word(n)} of {from_column} had no match for the pattern, so "{name}" is empty there.')
        print(f'Each "{name}" holds every piece of {from_column} that fits {_plain(pattern)}, with '
              f'"{separator}" between them: table.split_into_rows("{name}", separator="{separator}") gives a row '
              "for each.")
        return self._finish(name, frame, f'add text part column "{name}" = every match of {_plain(pattern)} in '
                                         f"{from_column}")

    # ------------------------------------------------------------------ rolling and previous rows
    def _sequence_checks(self, step, name, from_column, for_each, sorted_by, example, numbers_only=True):
        self._check_new_name(name, step)
        if not isinstance(from_column, str):
            raise SimplydataError(f"{step}() needs from_column= with one column name.\n{example}")
        self._need_columns(from_column)
        if numbers_only:
            self._need_numbers(from_column, step=step)
        return self._group_keys(for_each, example), self._order_columns(sorted_by, example)

    @staticmethod
    def _check_rows_back(rows_back, option="rows_back"):
        if not _whole_number(rows_back) or rows_back < 1:
            raise SimplydataError(f"{option}= should be a whole number of rows, like {option}=1.")
        return int(rows_back)

    @friendly(renamed={"for_each": "for_each_group_in"})
    def add_rolling_column(self: _Same, name=None, from_column=None, window=ROLLING_WINDOW_DEFAULT,
                           show=ROLLING_SHOW_DEFAULT, for_each_group_in=None, sorted_by=None,
                           centre=False, percent=None, center=None, with_column=None, by_running=None,
                           window_shape=None,
                           weights=None, half_life=None, span=None, alpha=None, needs_at_least=None,
                           start_from_first_value=True, empty_cells="keep", weight_of_each_row=None) -> _Same:
        """Add a rolling (moving) summary: for each row, the average, the total or another summary of this row and the
        rows just before it.

        window= is how many rows go into each summary (this row and the window - 1 rows
        before it). The first rows of each group are empty until there are enough rows, and a
        window with an empty cell in it gives an empty cell. show= can be "average", "total",
        "median", "smallest", "biggest", "standard deviation", "variance", "skewness", "kurtosis"
        (excess, both adjusted for small windows as pandas skew and kurt), "percentile" (with
        percent=90; as R quantile type 7), "count" (readings in the window), or "correlation" and
        "covariance" (from_column= and with_column=, or from_column= two columns: pandas rolling().corr() and
        rolling().cov(), Polars rolling_corr and rolling_cov). sorted_by= works it out in the order of a column such
        as a date (the rows themselves keep their place).
          table = sdata.get_example("weather")
          table.add_rolling_column("rain_3_months", from_column="rain", window=3, show="total",
                                   for_each_group_in="city", sorted_by="month_number")

        window="7 days" (or "12 hours", "2 weeks") is a window of time ending at this row's date: this
        day and the 6 days before, with whatever readings fall in it (sorted_by= a date column; empty
        cells are left out), as pandas rolling("7D"). centre=True
        puts the window's middle on the row (an odd window such
        as 7), as R stats::filter(x, rep(1/7, 7), sides = 2). center= is the same option in American spelling.

        show="first", "last", "count of different values", "rank" (the place of this row's value in its window, 1 for
        the smallest, ties sharing the average place) and "standard error" (pandas rolling().first(), last(),
        nunique(), rank(), sem(); Polars rolling_rank and, with window="7 days", rolling_rank_by). With the shop table:
          table = sdata.get_example("shop")
          table.add_rolling_column("rank_in_week", from_column="sales", window="7 days", show="rank", sorted_by="date")

        by_running= runs a function you wrote on each window: it gets the window's filled values as NumPy numbers
        (values.mean() works) and gives back one number (pandas rolling().apply(f, raw=True), Polars rolling_map):
          def my_range(values):
              return max(values) - min(values)
          table.add_rolling_column("range_3", from_column="sales", window=3, by_running=my_range)

        window_shape="hann" (or "triangle", "hamming", ("gaussian", 2) ...: the windows of sdata.make_window_shape)
        weighs the rows of each window, high in the middle (pandas rolling(win_type=) with SciPy's windows), with
        show="average", "total", "variance" or "standard deviation". Give centre=True too, so the high middle sits
        on the row itself (a trailing hann window of 3 rows weighs only the row before).

        weights="exponential" with half_life=, span= or alpha= (as on add_smoothed_column) gives the exponentially
        weighted "standard deviation", "variance", "total", "correlation" or "covariance" of all the rows so far
        (pandas ewm(), Polars ewm_std, ewm_var, ewm_sum); the weighted average itself is add_smoothed_column(
        test_method="exponential"). start_from_first_value=True (the default, as add_smoothed_column) starts the
        weights at the first value (pandas adjust=False); start_from_first_value=False gives the weights that start
        afresh at each row (pandas and Polars adjust=True, their default); show="total" always adds each value to
        the weighted total before it (pandas ewm().sum() and Polars ewm_sum, adjust=True). empty_cells="keep" (the
        default, as pandas and Polars) counts an empty cell as a step in the weights, "leave out" skips it; the row
        of an empty cell stays empty. half_life="2 days" with sorted_by= a date column weighs by time (show="total",
        Polars ewm_sum_by).
          table.add_rolling_column("spread", from_column="sales", weights="exponential", half_life=10,
                                   show="standard deviation", sorted_by="date")

        needs_at_least=3 gives an answer once a window holds 3 filled values (pandas min_periods, Polars min_samples);
        without it a window of rows must be full, and a window of time or exponential weights needs one value.

        show="slope" (with from_column= and with_column=) gives the slope of the straight line of from_column on
        with_column in each window of rows, how much from_column changes for one more of with_column, as fit_line
        (statsmodels RollingOLS with a constant; a window with an empty cell gives an empty cell); weight_of_each_row="w"
        lets each row count as much as its weight in the column "w" (statsmodels RollingWLS, precision weights):
          table.add_rolling_column("sales_per_customer", from_column="sales", with_column="customers", window=60,
                                   show="slope", for_each_group_in="shop")
        """
        from .windows_groups import (check_needs_at_least, check_time_half_life, read_exponential, read_window_shape,
                                     window_function)

        step = "add_rolling_column"
        example = ('For example: table.add_rolling_column("rain_3_months", from_column="rain", window=3, '
                   'for_each_group_in="city", sorted_by="month_number")   (with sdata.get_example("weather"))')
        if center is not None:
            centre = center
        if not isinstance(centre, bool):
            raise SimplydataError("centre= should be True or False.")
        exponential = weights is not None
        if weights is not None and (not isinstance(weights, str) or weights.strip().lower() != "exponential"):
            raise SimplydataError('weights= on add_rolling_column is "exponential" (with half_life=, span= or alpha=); '
                                  'a window weighted high in the middle is window_shape="hann".')
        if not exponential:
            for option, value in (("half_life", half_life), ("span", span), ("alpha", alpha)):
                if value is not None:
                    raise SimplydataError(f'{option}= goes with weights="exponential", such as weights="exponential", '
                                          f"{option}=10.")
            if start_from_first_value is not True:
                raise SimplydataError('start_from_first_value= goes with weights="exponential".')
            if empty_cells != "keep":
                raise SimplydataError('empty_cells= goes with weights="exponential"; in a window of rows an empty cell '
                                      "gives an empty answer unless needs_at_least= is smaller than the window.")
        function, fname = None, None
        if by_running is not None:
            if show is not ROLLING_SHOW_DEFAULT:
                raise SimplydataError(f'Give show= or by_running=, not both: by_running= is the summary of each window '
                                      f'(show="{show}" was given too).')
            if exponential or window_shape is not None:
                raise SimplydataError("by_running= goes with a window of rows or of time, not with weights= or "
                                      "window_shape=.")
            function, fname = window_function(by_running, step, BY_RUNNING_WINDOW_EXAMPLE)
        else:
            if callable(show):  # real-chains replay (row 12): pandas rolling(7).apply(f) is by_running=
                own = getattr(show, "__name__", "my_function")
                own = "my_function" if own == "<lambda>" else own
                raise SimplydataError(f"show= takes the name of a summary, such as \"average\"; your own function goes in "
                                      f"by_running=, which gets each window's filled values as NumPy numbers:\n"
                                      f'  table.add_rolling_column("{name}", from_column="{from_column}", window={window!r}, '
                                      f"by_running={own})")
            self._check_choice(step, "show", show, ROLLING_SHOWS)
        pair = show in ("correlation", "covariance", "slope")
        if weight_of_each_row is not None and show != "slope":
            raise SimplydataError('weight_of_each_row= goes with show="slope" (each row counts as much as its weight, statsmodels '
                                  'RollingWLS); a window weighted high in the middle is window_shape="hann", and '
                                  'weights="exponential" weighs the rows so far.')
        if show == "slope":  # statsmodels batch 3 (approved by Manish 2026-12-03, 3.7)
            given = [f"{o}=" for o, v in (("centre", centre), ("percent", percent), ("by_running", by_running),
                                          ("window_shape", window_shape), ("weights", weights),
                                          ("needs_at_least", needs_at_least)) if v not in (None, False)]
            if given:
                raise SimplydataError(f'show="slope" fits a straight line in each window of rows (statsmodels RollingOLS); '
                                      f"leave out {', '.join(given)}.\nFor example, "
                                      + _slope_example(name, from_column, with_column, window))
            if isinstance(window, str) or not _whole_number(window) or window < 2:
                raise SimplydataError('show="slope" needs window= a whole number of rows, at least 2, such as window=60.')
        if with_column is not None:  # families for 100 %, batches 1-2: from_column="temp", with_column="oxygen"
            if not pair:
                raise SimplydataError('with_column= goes with show="correlation", "covariance" or "slope".')
            if not isinstance(from_column, str) or not isinstance(with_column, str):
                raise SimplydataError('from_column= and with_column= are one column name each, such as '
                                      'from_column="temperature", with_column="rain".')
            from_column = [from_column, with_column]
        if pair:
            if not (isinstance(from_column, (list, tuple)) and len(from_column) == 2
                    and all(isinstance(c, str) for c in from_column)):
                raise SimplydataError(f'show="{show}" needs from_column= two column names, such as '
                                      'from_column=["temperature", "rain"].')
            self._need_columns(*from_column)
            self._need_numbers(*from_column, step=step)
            columns = list(from_column)
            keys, order = self._sequence_checks(step, name, columns[0], for_each_group_in, sorted_by, example)
        else:
            keys, order = self._sequence_checks(step, name, from_column, for_each_group_in, sorted_by, example)
            columns = [from_column]
        if show == "percentile":
            if isinstance(percent, bool) or not isinstance(percent, (int, float)) or not 0 <= percent <= 100:
                raise SimplydataError('show="percentile" needs percent= from 0 to 100, such as percent=90.')
        elif percent is not None:
            raise SimplydataError('percent= goes with show="percentile".')
        if exponential and window_shape is not None:
            raise SimplydataError('window_shape= and weights="exponential" are two ways to weigh the rows; give one.')
        kind, offset, size_words = "rows", None, None
        least = check_needs_at_least(needs_at_least)
        shape, ewm, polars_time, weight_words = None, None, None, ""
        if exponential:
            if window is not ROLLING_WINDOW_DEFAULT:
                raise SimplydataError('window= does not go with weights="exponential": every row so far counts, with '
                                      "a weight that halves every half_life= rows.")
            if centre:
                raise SimplydataError('centre=True does not go with weights="exponential".')
            if isinstance(half_life, str):
                polars_time = check_time_half_life(half_life, show, order, self._frame.schema, start_from_first_value,
                                                   needs_at_least, empty_cells, span, alpha)
                weight_words = f"a weight that halves every {polars_time[1]} of {order[0]}"
            else:
                ewm, weight_words, _ = read_exponential(show, half_life, span, alpha, start_from_first_value,
                                                        empty_cells, least, step)
            kind = "exponential"
        elif isinstance(window, str):
            text = window.strip().lower()
            if text == "all":
                # accepted, not taught: running values have their own word, add_running_column
                kind = "all"
                print('Note: window="all" (from the first row up to each row, as pandas expanding()) works, but '
                      "running values have their own word: add_running_column(name, from_column=, show=).")
            else:
                from .. import _dates

                count, unit = _dates.read_every(window, step)
                if unit in ("month", "quarter", "year"):
                    raise SimplydataError(f'window="{window}": months, quarters and years have different lengths, '
                                          'so give days instead (window="30 days"), or a number of rows.')
                if len(order) != 1 or not self._frame.schema[order[0]].is_temporal():
                    raise SimplydataError(f'window="{window}" needs sorted_by= one column of dates or times, such as '
                                          'sorted_by="date".')
                kind = "time"
                if not self._frame.filter(nw.col(order[0]).is_null()).is_empty():
                    raise SimplydataError(f'window="{window}" needs a date in every row of "{order[0]}", but some are '
                                          "empty. Remove those rows first: "
                                          f'table.remove_rows_with_empty_cells_in("{order[0]}").')
                offset = {"second": "s", "minute": "min", "hour": "h", "day": "D", "week": "W"}[unit]
                offset = f"{count * 7}D" if unit == "week" else f"{count}{offset}"
                size_words = _dates.every_words(count, unit) if count > 1 else f"1 {unit}"
            if centre:
                raise SimplydataError(f'centre=True goes with a window of rows, such as window=7, not window="{window}".')
            if window_shape is not None:
                read_window_shape(window_shape, show, window, step)
        else:
            if not _whole_number(window) or window < 1:
                raise SimplydataError(f"window= should be a whole number of rows, like window=3.\n{example}")
            window = int(window)
            if centre and window % 2 == 0:
                raise SimplydataError("A centred window needs an odd number of rows, like 7; for a 12-month season use "
                                      "add_trend_and_season.")
            least = check_needs_at_least(needs_at_least, window)
            need = ROLLING_LEAST.get(show, 1) if function is None else 1
            if window < need:
                raise SimplydataError(f"A {show} needs at least {need} values, so use window={need} or more.")
            if window_shape is not None:
                shape = read_window_shape(window_shape, show, window, step)

        simple = (kind == "rows" and not centre and least is None and function is None and shape is None
                  and show in ("average", "total", "median", "smallest", "biggest", "standard deviation"))

        if weight_of_each_row is not None:
            if not isinstance(weight_of_each_row, str):
                raise SimplydataError('weight_of_each_row= is the name of a column of weights, such as weight_of_each_row="volume".')
            self._need_columns(weight_of_each_row)
            self._need_numbers(weight_of_each_row, step=step)

        def make(frame, over):
            if show == "slope":
                values = _slope_with_statsmodels(frame.to_pandas(), keys, columns, window, weight_of_each_row)
                return frame.with_columns(nw.new_series(name, values, nw.Float64, backend=frame.implementation))
            if polars_time is not None:  # Polars ewm_sum_by on both engines: weights by time
                import polars as pl

                native = pl.from_pandas(frame.select(*columns, *order, *keys).to_pandas())
                expr = pl.col(columns[0]).cast(pl.Float64).ewm_sum_by(order[0], half_life=polars_time[0])
                values = native.select((expr.over(keys) if keys else expr).alias("v"))["v"].to_list()
                return frame.with_columns(nw.new_series(name, values, nw.Float64, backend=frame.implementation))
            if show == "rank" and centre and function is None:
                # pandas rolling(center=True).rank() ranks the last value of each window, not the middle one: Polars
                # rolling_rank(center=True) ranks this row's value, on both engines
                import polars as pl

                native = pl.from_pandas(frame.select(*columns, *keys).to_pandas())
                expr = pl.col(columns[0]).cast(pl.Float64).rolling_rank(window, min_samples=least, center=True)
                values = native.select((expr.over(keys) if keys else expr).alias("v"))["v"].to_list()
                return frame.with_columns(nw.new_series(name, values, nw.Float64, backend=frame.implementation))
            if not simple:
                values = _roll_with_pandas(frame.to_pandas(), keys, columns, kind, window, offset, order, show,
                                           centre, percent, least=least, function=function,
                                           shape=None if shape is None else shape[:2], exponential=ewm)
                frame = frame.with_columns(nw.new_series(name, values, nw.Float64, backend=frame.implementation))
                if kind == "exponential":  # the row of an empty cell stays empty (as Polars ewm_*; pandas carries on)
                    filled = ~nw.col(columns[0]).is_null()
                    for other in columns[1:]:
                        filled = filled & ~nw.col(other).is_null()
                    frame = frame.with_columns(nw.when(filled).then(nw.col(name)).alias(name))
                return frame
            col = nw.col(from_column)
            if show in ("average", "total", "standard deviation"):
                expr = {"average": col.rolling_mean, "total": col.rolling_sum,
                        "standard deviation": col.rolling_std}[show](window)
                return frame.with_columns(over(expr).alias(name))
            native = frame.to_native()
            if frame.implementation.is_polars():
                import polars as pl

                method = {"median": "rolling_median", "smallest": "rolling_min", "biggest": "rolling_max"}[show]
                expr = getattr(pl.col(from_column), method)(window_size=window)
                native = native.with_columns((expr.over(keys) if keys else expr).alias(name))
            else:
                method = {"median": "median", "smallest": "min", "biggest": "max"}[show]

                def roll(s):
                    return getattr(s.rolling(window), method)()

                if keys:
                    values = native.groupby(keys, dropna=False, sort=False)[from_column].transform(roll)
                else:
                    values = roll(native[from_column])
                native = native.assign(**{name: values})
            return nw.from_native(native, eager_only=True)

        group, how = self._order_words(keys, order)
        what = (f"{fname.replace('()', '')}(values) of {from_column}" if function is not None else
                f"slope of {columns[0]} on {columns[1]} (statsmodels Rolling{'WLS' if weight_of_each_row else 'OLS'}, with "
                f"a constant{', each row weighted by ' + weight_of_each_row if weight_of_each_row else ''})" if show == "slope" else
                f"{show} of {columns[0]} and {columns[1]}" if pair else
                f"{_ordinal(percent)} percentile of {from_column}" if show == "percentile" else
                f"number of readings of {from_column}" if show == "count" else
                f"place (rank) of {from_column}" if show == "rank" else f"{show} of {from_column}")
        if kind == "exponential":
            what = f"exponentially weighted {what}"
            start = (", each value plus the weighted total before it (the weights start afresh: pandas ewm().sum() "
                     "and Polars ewm_sum, adjust=True; start_from_first_value= does not change a total)"
                     if show == "total" else
                     ", starting from the first value (pandas adjust=False)" if start_from_first_value else
                     ", the weights starting afresh at each row (pandas adjust=True)")
            empties = ("" if polars_time is not None else
                       "; an empty cell counts as a step" if empty_cells == "keep" else "; empty cells are skipped")
            span_words = f"all the rows up to and including this row, with {weight_words}{start}{empties}"
        elif kind == "all":
            span_words = "all the rows from the first up to and including this row (empty cells left out)"
        elif kind == "time":
            span_words = f"the {size_words} up to and including this row, counted by {order[0]} (empty cells left out)"
        elif centre:
            span_words = f"the {window} rows centred on this row"
        else:
            span_words = "this row only" if window == 1 else f"this row and the {_rows_word(window - 1)} before it"
        if shape is not None:
            span_words += f", weighted by a {shape[2]} window (pandas rolling(win_type=))"
            import numpy as np
            from scipy.signal import windows as _windows  # the weights pandas gives the rows (SciPy, sym=True)

            weights = np.asarray(getattr(_windows, shape[0])(window, **shape[1]), dtype=float)
            zero = (int(np.argmax(weights != 0)) + int(np.argmax(weights[::-1] != 0))) if weights.any() else 0
            if 0 < zero < window:
                span_words += (f" whose {zero} end row{'s' if zero != 1 else ''} weigh{'' if zero != 1 else 's'} 0, "
                               f"so only the middle {window - zero} rows count")
        if least is not None:
            span_words += f", once it holds at least {least} filled value{'s' if least != 1 else ''}"
        print(f'Each "{name}" is the {what} in {span_words}{group}, {how}.')
        size = {"all": "all rows so far", "time": size_words, "exponential": "all rows so far"}.get(
            kind, _rows_word(window) if kind == "rows" else "")
        return self._row_after_row(name, keys, order, make,
                                   f'add rolling column "{name}" = {what} over {size}{group}')

    @friendly(renamed={"for_each": "for_each_group_in"}, others={"lead": "rows_ahead"})
    def add_previous_value_column(self: _Same, name=None, from_column=None, rows_back=1, for_each_group_in=None,
                                  sorted_by=None, rows_ahead=None) -> _Same:
        """Add a column with the value from the row before (or rows_back= rows before).

        The first row of each group has no row before it, so it gets an empty cell.
          table = sdata.get_example("weather")
          table.add_previous_value_column("last_month", from_column="temperature", for_each_group_in="city",
                                          sorted_by="month_number")
        rows_ahead=1 takes the value from the row after instead (the next value, a lead: pandas and Polars
        shift(-1), R dplyr lead()); the last row of each group then gets the empty cell:
          table.add_previous_value_column("next_month", from_column="temperature", rows_ahead=1,
                                          for_each_group_in="city", sorted_by="month_number")
        A list, rows_back=[1, 2, 3], adds one column for each number, named "last_month_1", "last_month_2" and
        "last_month_3" (the name, then _ and the number, as add_running_column(across=) names its columns): the
        values of statsmodels lagmat and add_lag, each column the same as one call with that number would give.
        rows_ahead=[1, 2] does the same with the values after ("next_1", "next_2").
        """
        step = "add_previous_value_column"
        example = ('For example: table.add_previous_value_column("last_month", from_column="temperature", '
                   'for_each_group_in="city", sorted_by="month_number")   (with sdata.get_example("weather"))')
        if isinstance(rows_back, (list, tuple)):  # statsmodels batch 1 (approved by Manish 2026-12-03, 1.9)
            return self._previous_values(step, name, from_column, rows_back, for_each_group_in, sorted_by,
                                         rows_ahead, example)
        if isinstance(rows_ahead, (list, tuple)):  # its opposite, rows_ahead=[1, 2] (pandas and Polars shift(-k))
            if rows_back != 1:
                raise SimplydataError("Give rows_back= for values before, or rows_ahead= for values after, not both.")
            return self._previous_values(step, name, from_column, rows_ahead, for_each_group_in, sorted_by, None,
                                         example, ahead=True)
        keys, order = self._sequence_checks(step, name, from_column, for_each_group_in, sorted_by, example, numbers_only=False)
        if rows_ahead is not None:  # families for 100 %, batches 1-2: the next value (pandas and Polars shift(-1))
            if rows_back != 1:
                raise SimplydataError("Give rows_back= for a value before, or rows_ahead= for a value after, not "
                                      "both.")
            ahead = self._check_rows_back(rows_ahead, option="rows_ahead")
            rows_back = -ahead
        else:
            rows_back = self._check_rows_back(rows_back)

        def make(frame, over):
            return frame.with_columns(over(nw.col(from_column).shift(rows_back)).alias(name))

        group, how = self._order_words(keys, order)
        if rows_back < 0:
            back = "the row after" if rows_back == -1 else f"{_rows_word(-rows_back)} after"
        else:
            back = "the row before" if rows_back == 1 else f"{_rows_word(rows_back)} before"
        print(f'Each "{name}" is {from_column} from {back}{group}, {how}.')
        return self._row_after_row(
            name, keys, order, make, f'add previous value column "{name}" = {from_column} from {back}{group}')

    def _previous_values(self, step, name, from_column, rows_back, for_each_group_in, sorted_by, rows_ahead, example,
                         ahead=False):
        """add_previous_value_column(rows_back=[1, 2, 3]): one column for each number of rows back, named
        "<name>_1", "<name>_2" ... as add_running_column(across=) names its columns; each is the shift of pandas or
        Polars, as with one number (the values of statsmodels lagmat and add_lag). Each column is the column one
        call with that number would add. ahead=True: the list was given as rows_ahead=, the values after (shift(-k))."""
        option = "rows_ahead" if ahead else "rows_back"
        if rows_ahead is not None:
            raise SimplydataError("Give rows_back= for values before, or rows_ahead= for a value after, not both.")
        lags = [self._check_rows_back(k, option=option) for k in rows_back]
        if not lags or len(set(lags)) < len(lags):
            raise SimplydataError(f"{option}= takes one whole number, or a list of different whole numbers such as "
                                  f"{option}=[1, 2, 3] (one column for each).\n" + example)
        if not isinstance(name, str):
            self._check_new_name(name, step)
        names = [f"{name}_{k}" for k in lags]
        keys, order = self._sequence_checks(step, names[0], from_column, for_each_group_in, sorted_by, example,
                                            numbers_only=False)
        for made in names[1:]:
            self._check_new_name(made, step)
        decimals = self._frame.schema[from_column].is_float()

        def make(frame, over):
            new = []
            for k, made in zip(lags, names):
                shifted = over(nw.col(from_column).shift(-k if ahead else k))
                if decimals:  # as one call does (_finish): an impossible value becomes an empty cell
                    shifted = nw.when(shifted.is_finite()).then(shifted)
                new.append(shifted.alias(made))
            return frame.with_columns(new)

        group, how = self._order_words(keys, order)
        listed = ", ".join(f'"{m}"' for m in names[:-1]) + f' and "{names[-1]}"' if len(names) > 1 else f'"{names[0]}"'
        backs = ", ".join(str(k) for k in lags[:-1]) + f" and {lags[-1]}" if len(lags) > 1 else str(lags[0])
        where = "after" if ahead else "before"
        print(f"{listed} are {from_column} from {backs} rows {where}{group}, {how} (one column for each number in "
              f"{option}=).")
        return self._row_after_row(names[-1], keys, order, make,
                                   f"add previous value columns {', '.join(names)} = {from_column} from {backs} rows "
                                   f"{where}{group}")

    @friendly(renamed={"for_each": "for_each_group_in"})
    def add_change_column(self: _Same, name=None, from_column=None, in_percent=False, rows_back=1, for_each_group_in=None,
                          sorted_by=None) -> _Same:
        """Add a column with the change from the row before: this value minus the previous one.

        A date column gives the whole days since the row before (as add_column(by_subtracting=[...]), pandas
        diff() of dates).
        in_percent=True gives the change as a percent of the previous value,
        (this - previous) / previous * 100; a previous value of 0 gives an empty cell.
        The first row of each group has nothing to compare with, so it is empty.
          table = sdata.get_example("growth")
          table.add_change_column("growth", from_column="population", in_percent=True,
                                  for_each_group_in="country", sorted_by="year")
        """
        step = "add_change_column"
        example = ('For example: table.add_change_column("growth", from_column="population", in_percent=True, '
                   'for_each_group_in="country", sorted_by="year")   (with sdata.get_example("growth"))')
        dates = isinstance(from_column, str) and from_column in self._columns and self._kind(from_column) == "date"
        keys, order = self._sequence_checks(step, name, from_column, for_each_group_in, sorted_by, example,
                                            numbers_only=not dates)
        if not isinstance(in_percent, bool):
            raise SimplydataError("in_percent= should be True or False.")
        rows_back = self._check_rows_back(rows_back)

        if dates and in_percent:
            raise SimplydataError("in_percent=True needs numbers; the change between dates is a number of days.")

        def make(frame, over):
            col = nw.col(from_column)
            previous = over(col.shift(rows_back))
            if dates:  # real-chains replay (row 120): whole days from the row before, as add_column(by_subtracting=)
                seconds = (col - previous).dt.total_seconds()
                days = nw.when(seconds >= 0).then(seconds // 86400).otherwise(-((-seconds) // 86400))
                return frame.with_columns(days.alias(name))
            change = col - previous
            expr = _divide(change, previous) * 100 if in_percent else change
            return frame.with_columns(expr.alias(name))

        group, how = self._order_words(keys, order)
        back = "the row before" if rows_back == 1 else f"{_rows_word(rows_back)} before"
        unit = " in percent" if in_percent else (" in whole days" if dates else "")
        print(f'Each "{name}" is the change in {from_column} from {back}{unit}{group}, {how}.')
        return self._row_after_row(
            name, keys, order, make, f'add change column "{name}" = change in {from_column} from {back}{unit}{group}')

    # ------------------------------------------------------------------ combining tables
    def _matched_other(self, other, using, step, example):
        """The other table in this table's engine, its key columns renamed to this table's names.

        using= is a column name, a list of them, or {this table's column: the other table's column} when the names
        differ (pandas merge(left_on=, right_on=)). Gives (other frame, this table's key names, the keys in words)."""
        right = self._other_frame(other, step)
        if using is None:
            shared = [str(c) for c in self._columns if c in right.columns]
            hint = (f"\nColumns in both tables: {', '.join(shared)}" if shared
                    else "\nThe two tables have no column with the same name.")
            raise SimplydataError(
                f"{step}() needs using= to say which column to match rows on, for example {example}.{hint}\n"
                'When the names differ, pair them: using={"name": "student"} (this table\'s column, then the '
                "other table's)."
            )
        if isinstance(using, dict):
            if not using or not all(isinstance(k, str) and isinstance(v, str) for k, v in using.items()):
                raise SimplydataError('using= pairs this table\'s column with the other table\'s, both in quotes: '
                                      'using={"name": "student"}.')
            keys, other_keys = list(using), list(using.values())
        else:
            keys = _as_list(using)
            if not keys or not all(isinstance(k, str) for k in keys):
                raise SimplydataError(f"using= should be a column name or a list of them, for example {example}.")
            other_keys = list(keys)
        self._need_columns(*keys)
        for k, o in zip(keys, other_keys):
            if o not in right.columns:
                lines = [f'The other table has no column "{o}".']
                guess = suggest(o, right.columns, n=1)
                if guess:
                    lines.append(f'Did you mean "{guess[0]}"?')
                lines.append("Its columns: " + ", ".join(map(str, right.columns)))
                if k == o:
                    lines.append('When the other table names it differently, pair the names: using={"' + k
                                 + '": "its name there"}.')
                raise SimplydataError("\n".join(lines))
            left_text, right_text = self._kind(k) == "text", _dtype_kind(right.schema[o]) == "text"
            if left_text and right_text and self._frame.schema[k] != right.schema[o]:
                right = self._other_text_key_alike(k, right, o)
            if left_text != right_text:
                there = "" if k == o else f' ("{o}" there)'
                if "date" in (self._kind(k), _dtype_kind(right.schema[o])):
                    raise SimplydataError(
                        f'Column "{k}" holds {"text" if left_text else "dates"} in this table but '
                        f'{"text" if right_text else "dates"} in the other table{there}, so no rows can match.\n'
                        f'Make them the same kind first: turn_into_dates("{k if left_text else o}") on the table that '
                        "holds text.")
                raise SimplydataError(
                    f'Column "{k}" holds {"text" if left_text else "numbers"} in this table but '
                    f'{"text" if right_text else "numbers"} in the other table{there}, so no rows can match.\n'
                    'Make them the same kind first: turn_into_numbers() on the table that holds text ("007" '
                    "becomes 7), or turn_into_text() on the one that holds numbers."
                )
            kinds = {self._kind(k), _dtype_kind(right.schema[o])}
            if len(kinds) > 1 and kinds <= {"true/false", "number", "date"} and (
                    right.implementation.is_polars() or "date" in kinds):
                words = {"true/false": "true/false values", "number": "numbers", "date": "dates"}
                there = "" if k == o else f' ("{o}" there)'
                raise SimplydataError(
                    f'Column "{k}" holds {words[self._kind(k)]} in this table but {words[_dtype_kind(right.schema[o])]} '
                    f"in the other table{there}, so they cannot be matched. Make them the same kind first"
                    + (f': table.turn_into_numbers("{k if self._kind(k) == "true/false" else o}") on the table that '
                       "holds true/false values." if "date" not in kinds else "."))
            here, there = self._frame.schema[k], right.schema[o]
            if right.implementation.is_polars() and here != there and here.is_numeric() and there.is_numeric():
                # Polars joins keys of one kind only (pandas merge matches 7 and 7.0 itself): whole numbers kept as
                # decimals (7.0, as turn_into_numbers leaves them next to an empty cell) are matched as whole numbers
                whole = right.filter(~nw.col(o).is_null() & (nw.col(o) != nw.col(o).round(0))).is_empty()
                if not (here.is_float() or whole):
                    raise SimplydataError(f'Column "{k}" holds whole numbers in this table, but the other table has '
                                          f'numbers with decimals in "{o}", so they cannot be matched.')
                right = right.with_columns(nw.col(o).cast(here))
        rename = {o: k for k, o in zip(keys, other_keys) if o != k}
        if rename:
            clash = [k for k in rename.values() if k in right.columns and k not in rename]
            if clash:
                raise SimplydataError(f'The other table already has a column "{clash[0]}" that is not the one to '
                                      "match on. Rename it there first (rename_column).")
            right = right.rename(rename)
        if right.implementation.is_polars():  # Polars matches NaN with NaN; an empty key never matches (as on pandas)
            right = right.with_columns(nw.col(k).fill_nan(None) for k in keys if right.schema[k].is_float())
        said = ", ".join(k if k == o else f"{k} = {o}" for k, o in zip(keys, other_keys))
        return right, keys, said

    def _other_text_key_alike(self, column, right, other_column):
        """Text in an ordered type (weekday and month names, owner 2026-12-03) on one side and plain text on the
        other: the other table's key takes this table's type, one type on both sides as Polars joins need (pandas
        merge matches them too). When this table holds the names in order and the other table has values that are
        not among them, it stops with the way out, on both engines."""
        dtype = self._frame.schema[column]
        if not isinstance(dtype, nw.Enum):
            return right.with_columns(nw.col(other_column).cast(dtype))
        values = right[other_column].drop_nulls().unique().to_list()
        if all(v in dtype.categories for v in values):
            return right.with_columns(nw.col(other_column).cast(dtype))
        names = ", ".join(f'"{v}"' for v in dtype.categories[:3])
        raise SimplydataError(
            f'"{column}" holds names in a fixed order here ({names} ...), and the other table has other values in '
            f'"{other_column}" too. To match them as text, turn it into plain text first: '
            f'table.turn_into_text("{column}")'
        )

    def _no_name_twice(self, right, keys=()):
        """A column in both tables comes in as name_other; stop with the way out if that name is taken."""
        for name in right.columns:
            copy = f"{name}{JOIN_SUFFIX}"
            if name in keys or name not in self._columns:
                continue
            if copy in self._columns or copy in right.columns:
                where = "this table" if copy in self._columns else "the other table"
                raise SimplydataError(f'Both tables have a column "{name}", so the copy from the other table would be '
                                      f'called "{copy}", but {where} already has a column with that name. Rename one '
                                      f'first, for example table.rename_column("{copy}", to="...")'
                                      + (" on the other table." if where == "the other table" else "."))

    def _check_join(self, right, keys, check_that, said):
        """check_that=: pandas merge(validate=) or Polars join(validate=) on the key columns; their refusal in words."""
        pandas_way, polars_way = CHECK_THAT[check_that]
        # an empty key never matches in join_with (on both engines), so its repeats cannot repeat rows
        filled = ~nw.any_horizontal(*[nw.col(k).is_null() for k in keys], ignore_nulls=True)
        here, there = self._frame.select(keys).filter(filled), right.select(keys).filter(filled)
        try:
            if here.implementation.is_polars():
                here.to_native().join(there.to_native(), on=keys, how="left", validate=polars_way)
            else:
                here.to_native().merge(there.to_native(), on=keys, how="left", validate=pandas_way)
        except Exception:  # noqa: BLE001 - the parent's refusal, said in words below
            sides = []
            if check_that in ("each row has one match", "each key appears once in both"):
                sides.append(("the other table", there))
            if check_that in ("each key appears once here", "each key appears once in both"):
                sides.append(("this table", here))
            for side, frame in sides:
                repeated = frame.filter(frame.is_duplicated()).unique(maintain_order=True)
                if len(repeated):
                    shown = "; ".join(", ".join(_plain(v) for v in row) for row in repeated.head(5).iter_rows())
                    more = " ..." if len(repeated) > 5 else ""
                    raise SimplydataError(
                        f'check_that="{check_that}" failed: {len(repeated)} value{"s" if len(repeated) != 1 else ""} '
                        f"of {said} {'appears' if len(repeated) == 1 else 'appear'} more than once in {side}: "
                        f"{shown}{more}.\n"
                        "Joining would repeat rows. Remove the repeats first (remove_duplicate_rows, or "
                        "show_duplicate_rows to look at them), or match on more columns."
                    ) from None
            raise

    @friendly(others={"on": "using", "by": "using", "how": "keep"}, pointers=JOIN_POINTERS)
    def join_with(self: _Same, other=None, using=None, keep="matching rows", check_that=None,
                  with_match_column=False, match=None, within=None, where=None) -> _Same:
        """Bring in the columns of another table, matching rows on a column such as a name.

        keep= says which rows stay:
          "matching rows"                  only rows found in both tables (the normal choice)
          "all rows from this table"       every row of this table; no match gives empty cells
          "all rows from the other table"  every row of the other table, in its order
          "all rows from both"             every row of both tables
        other can be a simplydata table, a pandas or Polars table, or a file name. A column
        found in both tables (other than using=) gets "_other" added to the other table's copy.
        The rows keep the order of this table, each followed by its matches in the order of the other
        table; with "all rows from both" the rows are sorted by using= instead. That is the order of pandas
        merge(), and Polars tables are joined in the same order (join(maintain_order="left_right")).
        table = sdata.get_example("marks")
        table.join_with({"name": ["Asha", "Ben"], "age": [12, 13]}, using="name")
        When the two tables name the column differently, pair the names, this table's first:
          table.join_with({"student": ["Asha"], "age": [12]}, using={"name": "student"})
        check_that= stops the join before rows are repeated by mistake (pandas merge(validate=)):
          "each row has one match"         a key appears at most once in the other table (validate="many_to_one")
          "each key appears once in both"  at most once in each table (validate="one_to_one")
          "each key appears once here"     at most once in this table (validate="one_to_many")
        with_match_column=True adds a column "found in" that says, for each row, "both", "this table
        only" or "other table only" (pandas merge(indicator=True)), so rows without a match are easy to find.
        on= (pandas merge) and by= (R merge, dplyr joins) work too, with a note once: they are using= here;
        how="left" (and inner, right, outer) runs as the keep= value with a note once.
        match="nearest before" joins each row to the row of the other table with the nearest earlier
        (or equal) date, "nearest after" the nearest later one and "nearest" the nearest either way;
        within="2 days" (or "12 hours", "1 week"; a number for a column of numbers) is the furthest
        it looks. The last using= column is matched to the nearest value and the others exactly
        (using=["station", "date"]); the other table's date comes in as "date_other". keep="matching
        rows" leaves out rows with nothing near enough; keep="all rows from this table" keeps them
        with empty cells. Both pandas and Polars tables run through Polars join_asof(strategy="backward",
        tolerance="2d"), so they give the same rows; both tables are sorted by the date first, keeping
        the order of rows with the same date. When the other table has several rows with the same
        date, "nearest before" takes the last of them and "nearest after" the first; with "nearest",
        a date as far before as after goes to the later one (Polars' rules). An empty value in an
        exact using= column never matches, as in every join; whole numbers and decimals match:
          river.join_with(rain, using="date", match="nearest before", within="2 days")
        keep="every combination" pairs every row with every row, without using= (a cross join:
        pandas merge(how="cross"), Polars join(how="cross")).
        where="time >= start and time < end" pairs each row with the rows of the other table that meet a written
        condition (the keep_rows_where kind) on the columns of both, without using= (Polars join_where; pandas
        merge(how="cross") then the condition). A column found in both tables is called name_other for the other
        table's copy in the condition. The rows keep this table's order, each followed by its partners:
          readings.join_with(periods, where="time >= start and time < end")
        """
        step = "join_with"
        if where is not None:  # families for 100 %, batches 1-2 (more_table_words_3.py)
            if using is not None or match is not None or within is not None or keep != "matching rows" or \
                    check_that is not None or with_match_column:
                raise SimplydataError("where= pairs the rows by its condition alone, so it takes no using=, keep=, "
                                      "match=, within=, check_that= or with_match_column=.")
            return self._join_where(other, where)
        if isinstance(keep, str) and keep not in KEEP_CHOICES and keep.strip().lower() in HOW_TO_KEEP:
            new = HOW_TO_KEEP[keep.strip().lower()]
            _value_note(f"join how={keep}", f'Note: how="{keep}" is keep="{new}" in simplydata.')
            keep = new
        self._check_choice(step, "keep", keep, list(KEEP_CHOICES))
        if keep == "every combination":  # tables phase, batch 3 (more_table_words_3.py)
            if match is not None or within is not None or check_that is not None or with_match_column:
                raise SimplydataError('keep="every combination" pairs every row with every row; it takes no match=, '
                                      "within=, check_that= or with_match_column=.")
            return self._join_every_combination(other, using)
        if within is not None and match is None:
            raise SimplydataError('within= goes with match=, for example join_with(rain, using="date", '
                                  'match="nearest before", within="2 days").')
        if match is not None:
            return self._join_nearest(other, using, keep, match, within, check_that, with_match_column)
        if check_that is not None:
            self._check_choice(step, "check_that", check_that, list(CHECK_THAT))
        if not isinstance(with_match_column, bool):
            raise SimplydataError("with_match_column= should be True or False.")
        right, keys, said = self._matched_other(other, using, step, 'table.join_with(other, using="name")')
        if with_match_column and MATCH_COLUMN in self._columns:
            raise SimplydataError(f'The table already has a column "{MATCH_COLUMN}". Rename it first (rename_column), '
                                  "then join with with_match_column=True.")
        self._no_name_twice(right, keys)
        if check_that is not None:
            self._check_join(right, keys, check_that, said)
        how = KEEP_CHOICES[keep]
        left = self._frame
        here, there = "_simplydata_here_", "_simplydata_there_"
        if with_match_column:  # a mark on each side; after the join an empty mark says the row had no partner
            left = left.with_columns(nw.lit(True).alias(here))
            right = right.with_columns(nw.lit(True).alias(there))
        right_keys = right.select(keys).unique()
        polars = left.implementation.is_polars() and right.implementation.is_polars()
        try:
            matched = len(left.join(right_keys, on=keys, how="semi"))
            if how == "right":  # pandas merge(how="right"); Polars join(how="right"), in pandas' column order
                if polars:
                    native = left.to_native().join(right.to_native(), on=keys, how="right", suffix=JOIN_SUFFIX,
                                                   maintain_order="right_left")
                else:  # pandas merge would match an empty key with an empty key, so those rows are left out here
                    filled = ~nw.any_horizontal(*[nw.col(k).is_null() for k in keys], ignore_nulls=True)
                    native = left.filter(filled).to_native().merge(right.to_native(), on=keys, how="right",
                                                                   suffixes=("", JOIN_SUFFIX))
                frame = nw.from_native(native, eager_only=True)
                frame = frame.select([*left.columns, *[c for c in frame.columns if c not in left.columns]])
            elif how == "full":  # the other table's keys under names of their own until they are put together below
                private = {k: f"_simplydata_key_{k}" for k in keys}
                there_keys = right.rename(private)
                if polars:
                    native = left.to_native().join(there_keys.to_native(), left_on=keys, right_on=list(private.values()),
                                                   how=how, suffix=JOIN_SUFFIX, maintain_order="left_right")
                    frame = nw.from_native(native, eager_only=True)
                else:
                    frame = left.join(there_keys, left_on=keys, right_on=list(private.values()), how=how,
                                      suffix=JOIN_SUFFIX)
            elif polars:
                # Polars keeps no row order in a join unless asked (maintain_order, Polars 1.17): asked for the
                # order pandas merge gives, this table's rows in order, each with its matches in the other's order
                native = left.to_native().join(right.to_native(), on=keys, how=how, suffix=JOIN_SUFFIX,
                                               maintain_order="left_right")
                frame = nw.from_native(native, eager_only=True)
            else:
                frame = left.join(right, on=keys, how=how, suffix=JOIN_SUFFIX)
        except Exception as e:  # for example whole numbers in one table and decimals in the other
            raise SimplydataError(f"The tables could not be joined on {said}: {e}") from None
        if how == "full":
            frame = frame.with_columns(
                [nw.coalesce(nw.col(k), nw.col(private[k])).alias(k) for k in keys]
            ).drop(list(private.values()))
            if polars:  # pandas merge(how="outer") sorts the rows by the keys; Polars sorts them the same way
                frame = nw.from_native(frame.to_native().sort(keys, nulls_last=True, maintain_order=True),
                                       eager_only=True)
        print(f"{matched} of {len(self._frame)} rows in this table found a match in the other table.")
        if how == "right":
            found = len(right.join(self._frame.select(keys).unique(), on=keys, how="semi"))
            print(f"{found} of {len(right)} rows in the other table found a match in this table.")
        filled_keys = right.select(keys).drop_nulls()  # an empty key never matches, so its repeats repeat no row
        if len(filled_keys.unique()) < len(filled_keys):
            print(f"Note: some {said} values appear more than once in the other table, "
                  "so some rows of this table now appear more than once.")
        what = f"join with another table using {said} (keep {keep})"
        if with_match_column:
            a, b = nw.col(here).is_null(), nw.col(there).is_null()
            found_in = (nw.when(~a & ~b).then(nw.lit("both"))
                        .otherwise(nw.when(~a).then(nw.lit("this table only")).otherwise(nw.lit("other table only"))))
            frame = frame.with_columns(found_in.alias(MATCH_COLUMN)).drop([here, there])
            counts = {v: int((frame[MATCH_COLUMN] == v).sum()) for v in ("both", "this table only", "other table only")}
            print(f'The column "{MATCH_COLUMN}" says where each row was found: '
                  + ", ".join(f"{v} {_rows_word(n)}" for v, n in counts.items() if n) + ".")
            what += ', with a column "found in"'
        if check_that is not None:
            what += f" (checked: {check_that})"
        _lost_digits_note([self._frame, right], frame)
        return self._change(what, frame)

    @friendly
    def add_rows_from(self: _Same, other=None) -> _Same:
        """Put the rows of another table under this one; columns are matched by their names.

        table = sdata.get_example("marks")
        table.add_rows_from(sdata.get_example("marks"))  # the class twice
        table.add_rows_from([first, second]) adds the rows of several tables, in order (pandas
        concat([table, first, second]), Polars concat). A column that only one of the tables has is kept,
        and the rows of the others get empty cells in it, with a note that names it (pandas concat and Polars
        concat(how="diagonal") do the same). One undo() takes all the added rows back.
        """
        others = list(other) if isinstance(other, (list, tuple)) and other and all(
            getattr(o, "_is_simplydata_table", False) or hasattr(o, "columns") for o in other) else [other]
        frames = [self._other_frame(o, "add_rows_from") for o in others]
        several = len(frames) > 1
        missing = [c for c in self._columns if any(c not in f.columns for f in frames)]
        new = []
        for f in frames:
            new += [c for c in f.columns if c not in self._columns and c not in new]
        other_tables = "every other table" if several else "the other table"
        if missing:
            print(f"Note: {_names_said(missing)} {'is' if len(missing) == 1 else 'are'} not in {other_tables}, so "
                  "the added rows have empty cells there.")
        if new:
            print(f"Note: {_names_said(new)} {'is' if len(new) == 1 else 'are'} not in this table, so "
                  f"{'it was' if len(new) == 1 else 'they were'} added, with empty cells in the rows already here.")
        frame, added = self._frame, 0
        for bottom in frames:
            frame = self._stack(frame, bottom)
            added += len(bottom)
        _lost_digits_note([self._frame, *frames], frame)
        which = "another table" if not several else f"{len(frames)} other tables"
        return self._change(f"add {added} rows from {which}", frame)

    @friendly
    def add_columns_from(self: _Same, other=None) -> _Same:
        """Put the columns of another table beside this one, row by row. table.add_columns_from(other_table)

        Row 1 goes with row 1, row 2 with row 2 ..., so both tables need the same number of rows (pandas
        pd.concat([table, other], axis=1) with both tables numbered from 0, Polars table.hstack(other)). With a table
        of names and one of marks: names.add_columns_from(marks). The other
        table's columns come after this table's; a name in both stops, so rename one first. To match rows by a
        column instead, table.join_with(other, using="name"). Undo with table.undo().
        """
        step = "add_columns_from"
        if other is None:
            raise SimplydataError("add_columns_from() needs the other table, for example names.add_columns_from(marks).")
        right = self._other_frame(other, step)
        if len(right) != len(self._frame):
            raise SimplydataError(f"add_columns_from() puts row 1 beside row 1 and so on, so the tables need the same "
                                  f"number of rows; this one has {len(self._frame)} and the other {len(right)}. To match "
                                  'rows by a column, use table.join_with(other, using="name").')
        both = [c for c in right.columns if c in self._columns]
        if both:
            raise SimplydataError(f"{_names_said(both)} {'is' if len(both) == 1 else 'are'} in both tables. Rename "
                                  f'first, for example other.rename_column("{both[0]}", to="{both[0]}_2").')
        new = nw.concat([nw.maybe_reset_index(self._frame), nw.maybe_reset_index(right)], how="horizontal")
        print(f"Added {len(right.columns)} column{'s' if len(right.columns) != 1 else ''} beside the "
              f"{len(self._columns)} here ({_names_said(list(right.columns))}), row by row.")
        added = len(right.columns)
        return self._change(f"add {added} column{'' if added == 1 else 's'} from another table", new)

    def _stack(self, top, bottom):
        """The rows of bottom under top; columns matched by name, a column of only one of them kept."""
        only_here = [c for c in top.columns if c not in bottom.columns]
        only_there = [c for c in bottom.columns if c not in top.columns]
        shared = [c for c in top.columns if c in bottom.columns]
        words = {"number": "numbers", "text": "text", "date": "dates", "true/false": "true/false values"}
        for c in shared:  # pandas would mix the two kinds in one column, Polars would turn the numbers into text
            here, there = words.get(_dtype_kind(top.schema[c])), words.get(_dtype_kind(bottom.schema[c]))
            if here and there and here != there and top[c].null_count() < len(top) \
                    and bottom[c].null_count() < len(bottom):
                raise SimplydataError(
                    f'"{c}" holds {here} in one table and {there} in the other, so the rows cannot go under each '
                    f'other. Make them the same kind first, such as turn_into_text("{c}") on both tables'
                    + (f', or turn_into_numbers("{c}") on the one that holds text.' if {here, there} ==
                       {"numbers", "text"} else "."))
        if top.implementation.is_polars():  # a column of only empty cells takes the other table's kind (as in pandas)
            empty = [c for c in shared if top.schema[c] != bottom.schema[c]]
            top = top.with_columns(nw.lit(None, dtype=bottom.schema[c]).alias(c) for c in empty
                                   if len(top) and top[c].null_count() == len(top))
            bottom = bottom.with_columns(nw.lit(None, dtype=top.schema[c]).alias(c) for c in empty
                                         if len(bottom) and bottom[c].null_count() == len(bottom))
        try:
            if top.implementation.is_polars():
                import polars as pl

                if only_here or only_there:
                    native = pl.concat([top.to_native(), bottom.to_native()], how="diagonal_relaxed")
                else:  # the same columns, in this table's order
                    native = pl.concat([top.to_native(), bottom.select(top.columns).to_native()],
                                       how="vertical_relaxed")
            else:
                import pandas as pd

                native = pd.concat([top.to_native(), bottom.select([*shared, *only_there]).to_native()],
                                   ignore_index=True)
        except Exception:
            different = [str(c) for c in shared if top.schema[c] != bottom.schema[c]]
            raise SimplydataError(
                "The rows could not be stacked because some columns hold different kinds of values "
                "(for example numbers in one table and text in the other): " + ", ".join(different)
            ) from None
        return nw.from_native(native, eager_only=True)

    # ------------------------------------------------------------------ reshaping
    @friendly(renamed={"pattern": "matches_pattern"})
    def gather_into_rows(self: _Same, columns=None, names_to="column", values_to="value", starts_with=None,
                         ends_with=None, matches_pattern=None) -> _Same:
        """Turn some columns into rows: each value gets its own row, with its old column name beside it.

        This makes a "long" table, which most charts like. The new column names_to= holds the
        old column names and values_to= holds the values.
        table = sdata.get_example("weather")
        table.gather_into_rows(["temperature", "rain"])
        Instead of a list, starts_with=, ends_with= or matches_pattern= (a regular expression) choose
        the columns by their names, as in keep_columns:
          table = sdata.get_example("clinic")
          table.gather_into_rows(starts_with="pain_week_", names_to="week", values_to="pain")
        (pandas melt(value_vars=[the columns whose names start so]), Polars unpivot(on=cs.starts_with(...))).
        """
        example = 'For example: table.gather_into_rows(["temperature", "rain"])   (with sdata.get_example("weather"))'
        by_name = {"starts_with": starts_with, "ends_with": ends_with, "matches_pattern": matches_pattern}
        given = [f"{k}=" for k, v in by_name.items() if v is not None]
        if given:  # tables phase, batch 3: the columns chosen by their names, as keep_columns chooses them
            if columns is not None or len(given) > 1:
                shown = " and ".join((["a list of columns"] if columns is not None else []) + given)
                raise SimplydataError(f"gather_into_rows() chooses the columns one way at a time, but you gave {shown}."
                                      '\nFor example: table.gather_into_rows(starts_with="pain_week_")'
                                      '   (with sdata.get_example("clinic"))')
            columns, _, _ = self._columns_chosen("gather_into_rows", (), None, None, starts_with, ends_with, None,
                                                 matches_pattern)
        cols = _as_list(columns) if columns is not None else []
        if not cols or not all(isinstance(c, str) for c in cols):
            raise SimplydataError(f"gather_into_rows() needs the columns to turn into rows.\n{example}")
        self._need_columns(*cols)
        for option, value, normal in (("names_to", names_to, "column"), ("values_to", values_to, "value")):
            if not isinstance(value, str) or not value:
                raise SimplydataError(f'{option}= should be a name for the new column, like {option}="{normal}".')
        if names_to == values_to:
            raise SimplydataError("names_to= and values_to= need different names.")
        index = [c for c in self._columns if c not in cols]
        for option, value in (("names_to", names_to), ("values_to", values_to)):
            if value in index:
                raise SimplydataError(
                    f'The table already has a column "{value}". Choose another name, '
                    f'for example {option}="{value}_2".'
                )
        text = [c for c in cols if self._frame.schema[c] == nw.String]
        if text and len(text) < len(cols):
            raise SimplydataError(
                "The columns should all hold numbers or all hold text. These hold text: " + ", ".join(text)
            )
        kinds = {c: "lengths of time" if self._frame.schema[c] == nw.Duration
                 else {"number": "numbers", "date": "dates", "true/false": "true/false values"}.get(self._kind_of(c))
                 for c in cols}  # a column of only empty cells, or of mixed cells, goes with every kind
        said = {kind: c for c, kind in reversed(kinds.items()) if kind}
        if len(said) > 1:  # Polars would turn dates into huge numbers, pandas would mix them in one column
            raise SimplydataError(
                "The columns should all hold one kind of value: " + ", ".join(f'"{c}" holds {k}'
                                                                             for k, c in reversed(said.items()))
                + ". Gather each kind on its own, or turn the columns into text first: table.turn_into_text(["
                + ", ".join(f'"{c}"' for c in cols[:5]) + (", ..." if len(cols) > 5 else "") + "]).")
        try:
            frame = self._frame.unpivot(on=cols, index=index or None, variable_name=names_to, value_name=values_to)
        except Exception as e:
            raise SimplydataError(f"Those columns could not be turned into rows: {e}") from None
        return self._change(f"turn columns {', '.join(cols)} into rows", frame)

    @friendly(others={"aggfunc": "show", "aggregate_function": "show", "values_fn": "show"})
    def spread_into_columns(self: _Same, names_from=None, values_from=None, show=None) -> _Same:
        """Turn rows into columns: each different value in names_from= becomes a new column, filled from values_from=.

        table = sdata.get_example("weather")
        table.spread_into_columns(names_from="city", values_from="temperature")
        This makes a "wide" table, the opposite of gather_into_rows(): one column for each city,
        filled with its temperatures. As pandas df.pivot() and Polars df.pivot().
        Every other column says which row is which: rows become one row only when all the other
        columns agree. So keep only the columns you need first. In the weather table,
        table.keep_columns("month", "city", "temperature") before spreading gives one row for each
        month; without it, rain and wind differ from city to city, the rows do not merge, and the
        new columns are mostly empty. A note says so whenever this leaves empty cells, and names the
        column that differs when one column is the cause (hours in the marks table).
        When several rows would fill the same cell (the fruit table sells apples on Monday in two
        shops), simplydata stops and names them, and nothing is averaged without your word. show=
        says how to combine them: "average", "total", "median", "smallest", "biggest" or "count" (the filled cells)
        (pandas pivot_table(aggfunc=), Polars pivot(aggregate_function=)):
          table = sdata.get_example("fruit")
          table.spread_into_columns(names_from="fruit", values_from="count", show="total")
        A pair that never appears stays an empty cell, for every show=. The values of rows with an
        empty cell in names_from go into a new column called "(empty)" (as in the cross tables of
        across=), and a note says how many rows that was.
        How it differs from swap_rows_and_columns: swap flips the whole table; spread turns one
        column's values into new columns. For a table of name, subject and marks:
          table = sdata.get_example("marks")
          table.keep_columns("name", "subject", "marks")
          table.spread_into_columns(names_from="subject", values_from="marks")   one row per name, a column per subject
          table.undo()
          table.swap_rows_and_columns()                                          a column per row, a row per column
        """
        example = ('For example: table.spread_into_columns(names_from="city", values_from="temperature")'
                   '   (with sdata.get_example("weather"))')
        if not isinstance(names_from, str) or not isinstance(values_from, str):
            raise SimplydataError(
                f"spread_into_columns() needs names_from= and values_from=, each one column name.\n{example}"
            )
        self._need_columns(names_from, values_from)
        if names_from == values_from:
            raise SimplydataError("names_from= and values_from= need two different columns.")
        if isinstance(show, str) and show not in SPREAD_SHOWS and show.strip().lower() in SPREAD_OTHER_SHOWS:
            new = SPREAD_OTHER_SHOWS[show.strip().lower()]
            _value_note(f"spread show={show}", f'Note: "{show}" is show="{new}" in simplydata.')
            show = new
        if show is not None:
            self._check_choice("spread_into_columns", "show", show, list(SPREAD_SHOWS))
            if show != "count":
                self._need_numbers(values_from, step="spread_into_columns")
        index = [c for c in self._columns if c not in (names_from, values_from)]
        if not index:
            raise SimplydataError("There is no other column left to say which row is which. Keep at least one more column.")
        repeated = self._frame.select([*index, names_from]).is_duplicated()
        if show is None and repeated.any():
            pairs = self._frame.select([*index, names_from]).filter(repeated).unique(maintain_order=True)
            first = ", ".join(f"{c} {_plain(v)}" for c, v in zip(pairs.columns, next(pairs.iter_rows())))
            raise SimplydataError(
                f"Some rows have the same {names_from} and the same {', '.join(map(str, index))}, so simplydata "
                f"does not know which {values_from} to put in the new column: {len(pairs)} "
                f"{'combination appears' if len(pairs) == 1 else 'combinations appear'} more than once, for example "
                f"{first}.\n"
                "Say how to combine them with show=, for example:\n"
                f'  table.spread_into_columns(names_from="{names_from}", values_from="{values_from}", show="average")\n'
                '(or "total", "median", "smallest", "biggest", "count"); or make one row for each of them first:\n'
                f'  table.find_average_of("{values_from}", for_each_group_in=["{index[0]}", "{names_from}"])\n'
                "or remove the columns you do not need first."
            )
        # an empty cell in names_from makes a column called "(empty)" on both engines (pandas would say "nan", Polars
        # "null"); a real value "(empty)" is refused rather than mixed with it
        source, empty_names = self._frame, int(self._frame[names_from].null_count())
        if empty_names:
            if self._frame.schema[names_from] == nw.String and (self._frame[names_from] == "(empty)").any():
                raise SimplydataError(
                    f'"{names_from}" has empty cells and also the value "(empty)", so the column made from the empty '
                    'cells cannot be called "(empty)". Fill the empty cells first, for example:\n'
                    f'  table.fill_empty_cells_in("{names_from}", with_value="no {names_from}")\n'
                    "then spread_into_columns again.")
            name = nw.col(names_from)
            from .rows import whole_as_whole

            text = (nw.when(name).then(nw.lit("True")).otherwise(nw.lit("False"))
                    if self._frame.schema[names_from] == nw.Boolean else
                    whole_as_whole(self._frame, names_from).cast(nw.String))
            source = source.with_columns(nw.when(name.is_null()).then(nw.lit("(empty)")).otherwise(text)
                                         .alias(names_from))
            print(f'{_rows_word(empty_names)} had an empty cell in "{names_from}"; '
                  f'{"its" if empty_names == 1 else "their"} values went into a column called "(empty)".')
        elif self._frame.schema[names_from] == nw.Boolean:  # True and False, as pandas names the columns
            source = source.with_columns(nw.when(nw.col(names_from)).then(nw.lit("True")).otherwise(nw.lit("False"))
                                         .alias(names_from))
        # keep the rows in the order they first appear (pandas would sort them otherwise)
        order = "_simplydata_order_"
        ordered = source.with_row_index(order).with_columns(nw.col(order).min().over(*index))
        if show is None:
            frame = ordered.pivot(on=names_from, index=[order, *index], values=values_from)
        elif ordered.implementation.is_pandas_like():
            # pandas groupby(dropna=False).agg().unstack(), the steps of pivot_table(aggfunc=): pivot_table itself
            # drops the rows and columns whose key is empty; "count" is the filled cells (aggfunc="count")
            pandas_way = {"average": "mean", "total": "sum", "median": "median", "smallest": "min",
                          "biggest": "max", "count": "count"}[show]
            wide = (ordered.to_native().groupby([order, *index, names_from], dropna=False, sort=False)[values_from]
                    .agg(pandas_way).unstack(names_from))
            wide.columns = [str(c) for c in wide.columns]
            frame = nw.from_native(wide.reset_index(), eager_only=True)
        else:  # Polars pivot(aggregate_function=); "count" is the filled cells, pl.element().count()
            if show == "count":
                import polars as pl

                frame = nw.from_native(ordered.to_native().pivot(
                    on=names_from, index=[order, *index], values=values_from,
                    aggregate_function=pl.element().count()), eager_only=True)
            else:
                frame = ordered.pivot(on=names_from, index=[order, *index], values=values_from,
                                      aggregate_function=SPREAD_SHOWS[show])
            if frame.implementation.is_polars():  # Polars gives 0 for a total or count of no rows; pandas an empty cell
                rows = ordered.pivot(on=names_from, index=[order, *index], values=values_from, aggregate_function="len")
                new = [c for c in frame.columns if c not in (order, *index)]
                rows = rows.select([order, *[nw.col(c).alias(f"{c}_simplydata_rows_") for c in new]])
                frame = frame.join(rows, on=order, how="left")
                frame = frame.with_columns([nw.when(nw.col(f"{c}_simplydata_rows_") > 0).then(nw.col(c)).alias(c)
                                            for c in new]).drop([f"{c}_simplydata_rows_" for c in new])
        frame = frame.sort(order).drop(order)
        frame = frame.rename({c: str(c) for c in frame.columns if not isinstance(c, str)})
        if frame.implementation.is_pandas_like():  # remove the leftover name pandas puts on the columns
            frame = nw.from_native(frame.to_native().rename_axis(columns=None), eager_only=True)
        made = len(frame.columns) - len(index)
        print(f'Spread "{names_from}" into {made} new column{"" if made == 1 else "s"}, filled from "{values_from}": '
              f"the table now has {_rows_word(len(frame))} and {len(frame.columns)} "
              f"column{'' if len(frame.columns) == 1 else 's'}.")
        if show is None:
            self._staircase_note(frame, index, names_from, values_from)
        else:
            shared = len(self._frame.select([*index, names_from]).filter(repeated).unique())
            same = ", ".join(f'"{c}"' for c in [names_from, *index][:-1]) + f' and "{[names_from, *index][-1]}"'
            print(f'Each new cell is the {show} of "{values_from}" over the rows with the same {same}'
                  + (f"; {shared} {'cell combines' if shared == 1 else 'cells combine'} more than one row."
                     if shared else "; no cell combines more than one row."))
        said = f", the {show} of each" if show is not None else ""
        return self._change(f"turn rows into columns ({names_from} becomes columns, filled from {values_from}{said})",
                            frame)

    def _staircase_note(self, wide, index, names_from, values_from):
        """spread_into_columns() left empty cells because another column differs between rows that would
        otherwise merge (hours in the marks table): say which column, and how to keep only the columns needed.
        Only counts: the empty cells of the new columns, and unique() with each column left out once."""
        new = [c for c in wide.columns if c not in index]
        empty = sum(int(wide[c].null_count()) for c in new)
        before = int(self._frame[values_from].null_count())
        if empty <= before or len(index) < 2:
            return
        whole = len(self._frame.select(index).unique())
        varying = [c for c in index if len(self._frame.select([o for o in index if o != c]).unique()) < whole]
        if not varying:  # more than one column differs (rain and wind in the weather table): say so in general,
            # but only when no row merged at all (each new row has one filled cell), not for pairs that never appear
            filled = wide.select(nw.sum_horizontal(*[(~nw.col(c).is_null()).cast(nw.Int64) for c in new]).alias("n"))
            if len(new) < 2 or int(filled["n"].max()) > 1:
                return
            others = ", ".join(f'"{c}"' for c in index)
            print(f"Note: {_cells_word(empty)} of the new columns are empty because the rows did not merge: rows "
                  f"merge only when all the other columns ({others}) agree, and here some of them differ. To get "
                  f"one row for each, keep only the columns that say which row is which, then "
                  f'"{names_from}" and "{values_from}": table.undo(), then table.keep_columns(...) with those '
                  f"columns, and spread_into_columns again.")
            return
        keep = ", ".join(f'"{c}"' for c in [*[c for c in index if c not in varying], names_from, values_from])
        named = ", ".join(f'"{c}"' for c in varying)
        print(f"Note: {_cells_word(empty)} of the new columns are empty because {named} "
              f"{'differs' if len(varying) == 1 else 'differ'} between rows that are otherwise the same, so those rows "
              f"did not merge into one. To get one row for each, keep only the columns you need first: table.undo(), "
              f"then table.keep_columns({keep}) and spread_into_columns again.")

    @friendly
    def swap_rows_and_columns(self: _Same) -> _Same:
        """Flip the whole table: each row becomes a column and each column a row (the transpose).

        table.swap_rows_and_columns()
        The first column names the rows, so its values become the new column names, and the old
        column names go into a new first column called "column". For example, a table of
            name  maths  science
            Asha     61       66
            Ben      73       98
        becomes
            column  Asha  Ben
            maths     61   73
            science   66   98
        If the first column holds numbers, or has a value that repeats or an empty cell, it cannot
        name the columns: then the new columns are numbered "1", "2", ... (as grid.turn_into_table())
        and the first column is flipped with the rest; a note says so. A new column that holds only
        numbers is a column of numbers (pandas infer_objects()); one that mixes text and numbers
        holds text. As pandas df.set_index(first).T (a Polars table goes through pandas and back).
        The same word flips a grid of numbers: grid.swap_rows_and_columns().
        How it differs from spread_into_columns: swap flips the whole table; spread turns one
        column's values into new columns. For a table of name, subject and marks:
          table = sdata.get_example("marks")
          table.keep_columns("name", "subject", "marks")
          table.swap_rows_and_columns()                                          a column per row, a row per column
          table.undo()
          table.spread_into_columns(names_from="subject", values_from="marks")   one row per name, a column per subject
        Undo with table.undo().
        """
        columns = self._columns
        if not columns or not len(self._frame):
            raise SimplydataError("The table has no rows or no columns, so there is nothing to swap.")
        native = self._frame.to_pandas()
        first = columns[0]
        names = native[first]
        named = (len(columns) > 1 and self._frame.schema[first] == nw.String and not names.isna().any()
                 and names.is_unique)
        if named:
            flipped = native.set_index(first).T
            flipped.columns = [str(c) for c in flipped.columns]
            label = "column"
            while label in flipped.columns:
                label = f"{label}_2"
            flipped = flipped.rename_axis(label).reset_index()
            what = f'swap rows and columns (the values of "{first}" became the column names)'
        else:
            flipped = native.T
            flipped.columns = [str(i) for i in range(1, len(flipped.columns) + 1)]
            flipped = flipped.rename_axis("column").reset_index()
            why = ("holds numbers" if self._frame.schema[first] != nw.String else
                   "has a value that repeats or an empty cell")
            print(f'Note: the first column "{first}" {why}, so it cannot name the new columns; they are numbered '
                  '"1", "2", ... instead, and the old column names are in the column "column".')
            what = "swap rows and columns"
        flipped = flipped.infer_objects()
        mixed = [c for c in flipped.columns[1:] if flipped[c].dtype == object
                 and len({type(v) for v in flipped[c] if not (v is None or v != v)}) > 1]
        for c in flipped.columns:  # a column that mixes text and numbers holds text, on both engines (chain sweep:
            if flipped[c].dtype == object:  # as_polars() of a mixed column was a raw ArrowTypeError)
                flipped[c] = [None if v is None or v != v else str(v) for v in flipped[c]]
        flipped = flipped.infer_objects()
        if mixed:
            print(f"Note: {len(mixed)} new column{'s mix' if len(mixed) != 1 else ' mixes'} text and numbers, so "
                  f"{'they hold' if len(mixed) != 1 else 'it holds'} text (the numbers written as text).")
        if self._frame.implementation.is_polars():
            import polars as pl

            flipped = pl.from_pandas(flipped)
        return self._change(what, nw.from_native(flipped, eager_only=True))
