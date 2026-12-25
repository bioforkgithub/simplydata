"""The sentences of keep_rows_where() and remove_rows_where(): the condition as it was read, and why no row matched.

Owner's decision D3 (2026-11-30, behaviour method steps 6 and 7): every sentence that keeps or removes rows repeats
the condition in plain words ("Kept 34 of 54 rows where marks is above 50 and class is "A""), says that the table
was changed and how to take it back, and when no row matched says why, where that can be known from the table
(the biggest value is below the one asked for, a text differs only in capitals, two values of one column joined by
"and"). Nothing here is guessed: each reason is checked on the table before it is said.

A written condition is read back from Python's ast, as the condition reader reads it (conditions.py); the text is
never run. Where it cannot be read back word by word (names in backticks, sums), the condition is shown as written.
"""

from __future__ import annotations

import ast
import datetime as _dt
import keyword
import math
import numbers
import re


from .conditions import _CONTAINS, _ConditionReader, _count_in, _empty_in, _is_number, _kind, _say

UNDO_HINT = "The table was changed (table.undo() takes it back)."
# said once per line of code when a chain changed the table it started from (owner's refinement of D3, 2026-11-30,
# and decision D1, 2026-12-01: words keep changing the table in place, and the note names both ways to keep the
# original, with code to copy)
# owner, 2026-12-03: the chain note also says undo() is the lighter way (it keeps the frames from before each step, up
# to HISTORY_LIMIT; make_copy() makes a whole second copy of the table)
UNDO_HINT_LINE = ("(The table was changed: table.undo() takes back this line. To keep the original, start the chain "
                  "with table.make_copy(); if you only want to step back, undo() is lighter, because it needs no "
                  "second copy of the table.)")

_OPS = {ast.Gt: "is above", ast.Lt: "is below", ast.GtE: "is at least", ast.LtE: "is at most", ast.Eq: "is",
        ast.NotEq: "is not", ast.In: "is one of", ast.NotIn: "is not one of"}
_OPTION_OF = {ast.Gt: "above", ast.Lt: "below", ast.GtE: "at_least", ast.LtE: "at_most", ast.Eq: "equal_to",
              ast.In: "one_of"}
_FLIP = {ast.Gt: ast.Lt, ast.Lt: ast.Gt, ast.GtE: ast.LtE, ast.LtE: ast.GtE, ast.Eq: ast.Eq, ast.NotEq: ast.NotEq}
_SHOWN_VALUES = 6  # at most this many values of a column are named when a value is not there


def changed_hint(before: int, after: int, table=None) -> str:
    """" The table was changed (...)." when rows went, "" when the table kept every row.

    With the table, the reminder is said once per line of your code: "" when an earlier step of the same line already
    said it or the line began with make_copy() (the original is kept), and the longer form, which names both ways
    back, for the first line of a session that runs several words (a chain)."""
    if before == after:
        return ""
    from .._errors import _CALLS, _NOTED

    if table is None or getattr(_CALLS, "depth", 0) > 1:  # a word run inside another word: that word speaks
        return f" {UNDO_HINT}"
    from ._same_line import line_run, result_used_by_next_word

    run = line_run(table)
    if run["said"]:
        return ""
    run["said"] = True
    history = table.__dict__.get("_history") or [None]
    earlier = getattr(history[-1], "run", None) == run["number"]  # an earlier step of this line changed the table
    if not (earlier or result_used_by_next_word()):
        return f" {UNDO_HINT}"
    if "undo hint line" in _NOTED:  # the long form teaches both ways once a session; then the short one is enough
        return f" {UNDO_HINT}"
    _NOTED.add("undo hint line")
    return f" {UNDO_HINT_LINE}"


# ---------------------------------------------------------------------------- a written condition, read back
_NAMES: dict = {}  # stand-in -> column name, for columns named like Python words ("class") or in backticks
_NAMES_KEPT = 256  # the stand-ins are made from the names themselves, and forgotten when there are more than this


def _tree(text: str, columns=()):
    """The ast of a written condition, read as the condition reader reads it: column names in backticks and
    columns named like Python words (class) become stand-ins, and gene contains 'bla' becomes 'bla' in gene."""
    if not isinstance(text, str):
        return None
    if len(_NAMES) > _NAMES_KEPT:
        _NAMES.clear()

    def stand_in(name):
        key = f"_simplydata_name_{name.encode('utf-8').hex()}_"  # the same name always gets the same stand-in
        _NAMES[key] = name
        return key

    text = re.sub(r"`([^`]*)`", lambda m: stand_in(m.group(1)), text.strip())
    if "`" in text:
        return None
    for name in columns:
        if isinstance(name, str) and keyword.iskeyword(name):
            pattern = rf"""('[^']*'|"[^"]*")|(?<![\w.]){re.escape(name)}(?!\w)"""
            text = re.sub(pattern, lambda m, n=name: m.group(1) or stand_in(n), text)
    text = _CONTAINS.sub(lambda m: m.group(1) or f"{m.group(3)} in {m.group(2)}", text)
    try:
        return ast.parse(text, mode="eval").body
    except (SyntaxError, ValueError, RecursionError):
        return None


def _name(node) -> str:
    name = _NAMES.get(node.id, node.id)
    return f'column "{name}"' if name[:1].isdigit() else name  # column "1st" is column "2nd", not "1st is 2nd"


def _value_words(node) -> str | None:
    if isinstance(node, ast.Constant) and not isinstance(node.value, bytes):
        return _say(node.value)
    if (isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub) and isinstance(node.operand, ast.Constant)
            and _is_number(node.operand.value)):
        return _say(-node.operand.value)
    if isinstance(node, (ast.List, ast.Tuple, ast.Set)):
        parts = [_value_words(e) for e in node.elts]
        return None if None in parts else ", ".join(parts)
    return None


def _side_words(node) -> str | None:
    if isinstance(node, ast.Name):
        return _name(node)
    found = _value_words(node)
    if found is not None:
        return found
    try:
        text = ast.unparse(node)  # a sum such as marks / hours, shown as written
        for key, name in _NAMES.items():
            text = text.replace(key, name)
        return text
    except Exception:  # noqa: BLE001 - the condition is then shown as written
        return None


def _compare_words(node: ast.Compare) -> str | None:
    if len(node.ops) == 2 and all(isinstance(o, (ast.Lt, ast.LtE)) for o in node.ops) and isinstance(
            node.comparators[0], ast.Name):  # 40 <= marks <= 60
        low, column, high = _side_words(node.left), _name(node.comparators[0]), _side_words(node.comparators[1])
        if low is None or high is None:
            return None
        ends = {(ast.LtE, ast.LtE): "both included", (ast.Lt, ast.Lt): "neither included",
                (ast.LtE, ast.Lt): f"{low} included, {high} not", (ast.Lt, ast.LtE): f"{low} not, {high} included"}
        return f"{column} is between {low} and {high} ({ends[(type(node.ops[0]), type(node.ops[1]))]})"
    parts, left = [], node.left
    for op, right in zip(node.ops, node.comparators):
        if isinstance(op, (ast.Is, ast.IsNot)):
            words = _side_words(left)
            if words is None:
                return None
            parts.append(f"{words} is {'not ' if isinstance(op, ast.IsNot) else ''}empty")
        elif isinstance(op, (ast.In, ast.NotIn)) and not isinstance(right, (ast.List, ast.Tuple, ast.Set)):
            piece, column = _value_words(left), _side_words(right)  # 'bla' in gene: gene contains 'bla'
            if piece is None or column is None:
                return None
            parts.append(f"{column} {'does not contain' if isinstance(op, ast.NotIn) else 'contains'} {piece}")
        else:
            a, b, kind = left, right, type(op)
            if _value_words(a) is not None and _value_words(b) is None and kind in _FLIP:  # 50 < marks
                a, b, kind = b, a, _FLIP[kind]
            first, second = _side_words(a), _side_words(b)
            if first is None or second is None or kind not in _OPS:
                return None
            parts.append(f"{first} {_OPS[kind]} {second}")
        left = right
    return " and ".join(parts)


def _words(node, top: bool = False) -> str | None:
    if isinstance(node, ast.BoolOp):
        parts = [_words(v) for v in node.values]
        if None in parts:
            return None
        parts = [f"({p})" if isinstance(v, ast.BoolOp) else p for p, v in zip(parts, node.values)]
        joined = (" and " if isinstance(node.op, ast.And) else " or ").join(parts)
        if top:
            if isinstance(node.op, ast.And):
                joined += " (both must be true)" if len(parts) == 2 else " (all must be true)"
            else:
                joined += " (either is enough)" if len(parts) == 2 else " (any one is enough)"
        return joined
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
        inner = _words(node.operand)
        return None if inner is None else f"not ({inner})"
    if isinstance(node, ast.Compare):
        return _compare_words(node)
    if isinstance(node, ast.Name):  # a yes/no column on its own
        return f"{_name(node)} is True"
    return None


def written_reading(text: str, columns=()) -> str:
    """A written condition in plain words: "marks > 50 and class == 'A'" -> marks is above 50 and class is "A"
    (both must be true). Where it cannot be read back word by word, the condition in quotes as written."""
    tree = _tree(text, columns)
    words = _words(tree, top=True) if tree is not None else None
    return words if words else f'"{text.strip()}"'


# ---------------------------------------------------------------------------- why no row matched
def _number_text(value) -> str:
    if isinstance(value, float) and value.is_integer() and abs(value) < 1e15:
        return str(int(value))
    if isinstance(value, float):
        return f"{value:.6g}"
    return _say(value)


def _filled(frame, column):
    return frame.filter(~_empty_in(frame, column))[column]


def _range(frame, column):
    values = _filled(frame, column)
    if not len(values):
        return None
    return values.min(), values.max()


def _some_values(frame, column) -> str:
    values = _filled(frame, column).unique(maintain_order=True)
    shown = [_say(v) for v in values.head(_SHOWN_VALUES).to_list()]
    more = " ..." if len(values) > _SHOWN_VALUES else ""
    return ", ".join(shown) + more


def _same_but_capitals(frame, column, texts) -> list:
    """Values of the column that are one of texts in other capitals (not the same text)."""
    wanted = {t.casefold(): t for t in texts if isinstance(t, str)}
    found = []
    for value in _filled(frame, column).unique(maintain_order=True).to_list():
        if isinstance(value, str) and value.casefold() in wanted and value not in texts and value not in found:
            found.append(value)
    return found


def why_no_row(frame, column, option, value, any_case: bool = False) -> str:
    """Why no row meets one plain condition, when the table shows it; else ""."""
    try:
        return _why_no_row(frame, column, option, value, any_case)
    except Exception:  # noqa: BLE001 - a reason is a help; it never stops the step
        return ""


def _comparable(found, wanted):
    """found (a value of the column) and wanted (the value asked for) as values Python can compare: a pandas
    Timestamp as a datetime, and a date as midnight of that day when the other side has a time."""
    if hasattr(found, "to_pydatetime"):
        found = found.to_pydatetime()
    if hasattr(wanted, "to_pydatetime"):
        wanted = wanted.to_pydatetime()

    def day_only(v):
        return isinstance(v, _dt.date) and not isinstance(v, _dt.datetime)

    if day_only(found) and isinstance(wanted, _dt.datetime):
        found = _dt.datetime.combine(found, _dt.time(), tzinfo=wanted.tzinfo)
    elif day_only(wanted) and isinstance(found, _dt.datetime):
        wanted = _dt.datetime.combine(wanted, _dt.time(), tzinfo=found.tzinfo)
    return found, wanted


def _said(value) -> str:
    """A number or a date as the sentence says it."""
    return _number_text(value) if isinstance(value, numbers.Real) and not isinstance(value, bool) else _say(value)


def _why_no_row(frame, column, option, value, any_case):
    """Each reason is checked on the table before it is said (D3): "the biggest is 98" only when 98 is not above the
    value asked for, "no cell is "Art"" only when no cell is. When the check does not hold, or cannot be made, the
    answer is "" (nothing is said)."""
    if column not in frame.columns:
        return ""
    if not len(_filled(frame, column)):
        return f'every cell in "{column}" is empty.' if option != "is_empty" else ""
    kind = _kind(frame.schema[column])
    if kind in ("number", "date") and option in ("above", "below", "at_least", "at_most", "between", "after",
                                                   "before", "equal_to"):
        low, high = _range(frame, column)
        low, high = _comparable(low, high)
        spread = f'the values in "{column}" go from {_said(low)} to {_said(high)}.'
        values = _filled(frame, column).unique().to_list()
        if option == "between":
            if not isinstance(value, (list, tuple)) or len(value) != 2 or any(isinstance(v, str) for v in value):
                return ""  # a year or a month ("2024-01"): not checked here, so not said
            first, second = sorted(value)
            if any(_comparable(v, first)[0] >= _comparable(v, first)[1]
                   and _comparable(v, second)[0] <= _comparable(v, second)[1] for v in values):
                return ""
            return f'no value in "{column}" is between {_said(first)} and {_said(second)}; {spread}'
        if isinstance(value, str) or value is None or (isinstance(value, float) and math.isnan(value)):
            return ""  # a year or a month ("2024"), or nothing to compare: not checked, so not said
        high_c, wanted = _comparable(high, value)
        low_c, _ = _comparable(low, value)
        if option in ("above", "after"):
            return (f'no value in "{column}" is {option} {_said(value)}: the biggest is {_said(high)}.'
                    if high_c <= wanted else "")
        if option in ("below", "before"):
            return (f'no value in "{column}" is {option} {_said(value)}: the smallest is {_said(low)}.'
                    if low_c >= wanted else "")
        if option == "at_least":
            return (f'no value in "{column}" is {_said(value)} or more: the biggest is {_said(high)}.'
                    if high_c < wanted else "")
        if option == "at_most":
            return (f'no value in "{column}" is {_said(value)} or less: the smallest is {_said(low)}.'
                    if low_c > wanted else "")
        if any(_comparable(v, value)[0] == wanted for v in values):
            return ""
        return f'no cell in "{column}" is exactly {_said(value)}; {spread}'
    if kind == "text" and option in ("equal_to", "one_of", "contains", "starts_with", "ends_with"):
        texts = list(value) if option == "one_of" and isinstance(value, (list, tuple, set)) else [value]
        texts = [t for t in texts if isinstance(t, str)]
        if not texts:
            return ""
        what = {"equal_to": "is", "one_of": "is one of", "contains": "contains", "starts_with": "starts with",
                "ends_with": "ends with"}[option]
        asked = ", ".join(_say(t) for t in texts)
        test = {"equal_to": lambda v, t: v == t, "one_of": lambda v, t: v == t,
                "contains": lambda v, t: t in v, "starts_with": lambda v, t: v.startswith(t),
                "ends_with": lambda v, t: v.endswith(t)}[option]
        present = [v for v in _filled(frame, column).unique(maintain_order=True).to_list() if isinstance(v, str)]
        if any(test(v, t) for v in present for t in texts):
            return ""  # a cell does match: that is not why
        if any(test(v.casefold(), t.casefold()) for v in present for t in texts):
            if any_case:
                return ""
            close = [v for v in present if any(test(v.casefold(), t.casefold()) for t in texts)][:3]
            shown = ", ".join(_say(c) for c in close)
            return (f'no cell in "{column}" {what} {asked} with these capitals, but {shown} '
                    f"{'differs' if len(close) == 1 else 'differ'} only in capitals: capitals_matter=False "
                    "matches both.")
        if option in ("equal_to", "one_of"):
            return f'no cell in "{column}" {what} {asked}. Its values: {_some_values(frame, column)}.'
        return f'no cell in "{column}" {what} {asked}.'
    return ""


def _plain_part(node):
    """(column, option, value) for one simple comparison of a written condition, or None."""
    if not isinstance(node, ast.Compare) or len(node.ops) != 1:
        return None
    op, left, right = node.ops[0], node.left, node.comparators[0]
    if isinstance(op, ast.In) and isinstance(right, (ast.List, ast.Tuple, ast.Set)) and isinstance(left, ast.Name):
        values = [e.value for e in right.elts if isinstance(e, ast.Constant)]
        return (_name(left), "one_of", values) if len(values) == len(right.elts) else None
    kind = type(op)
    if isinstance(right, ast.Name) and not isinstance(left, ast.Name) and kind in _FLIP:
        left, right, kind = right, left, _FLIP[kind]
    if not isinstance(left, ast.Name) or kind not in _OPTION_OF:
        return None
    if isinstance(right, ast.Constant):
        value = right.value
    elif (isinstance(right, ast.UnaryOp) and isinstance(right.op, ast.USub) and isinstance(right.operand, ast.Constant)
          and _is_number(right.operand.value)):
        value = -right.operand.value
    else:
        return None
    return _name(left), _OPTION_OF[kind], value


def _date_value(frame, column, value):
    if isinstance(value, str) and _kind(frame.schema[column]) == "date":
        try:
            return _dt.datetime.fromisoformat(value.strip())
        except ValueError:
            return None
    return value


def why_no_row_written(frame, text: str) -> str:
    """Why no row meets a written condition, when the table shows it; else ""."""
    try:
        return _why_no_row_written(frame, text)
    except Exception:  # noqa: BLE001 - a reason is a help; it never stops the step
        return ""


def _part_text(node) -> str | None:
    """One part of a written condition as text the condition reader reads, with column names in backticks."""
    try:
        text = ast.unparse(node)
    except Exception:  # noqa: BLE001 - then the part is not counted
        return None
    for key, name in _NAMES.items():
        text = text.replace(key, f"`{name}`")
    return text


def _rows_meeting(frame, node) -> int | None:
    """How many rows meet one part of a written condition on its own (read as keep_rows_where reads it), or None
    when it cannot be counted."""
    text = _part_text(node)
    if text is None:
        return None
    try:
        true, _ = _ConditionReader(text, frame).read()
        return _count_in(frame, true)
    except Exception:  # noqa: BLE001 - a reason is a help; not counted, nothing said
        return None


def _part_reason(frame, part) -> str:
    """The reason one part that no row meets gives, checked on the table; "" when there is none to say."""
    found = _plain_part(part)
    if found is None or found[0] not in frame.columns:
        return ""
    column, option, value = found
    value = [_date_value(frame, column, v) for v in value] if option == "one_of" else _date_value(frame, column,
                                                                                                value)
    if option != "one_of" and value is None:
        return ""
    return why_no_row(frame, column, option, value)


def _why_no_row_written(frame, text):
    """Why no row meets a written condition. For parts joined by "and", each part is counted on its own: the reason
    of a part is given only when that part alone matches no row; when every part matches some rows, the sentence
    says so (only all of them together match none)."""
    tree = _tree(text, frame.columns)
    if tree is None:
        return ""
    if isinstance(tree, ast.BoolOp) and isinstance(tree.op, ast.Or):
        return ""
    parts = tree.values if isinstance(tree, ast.BoolOp) and isinstance(tree.op, ast.And) else [tree]
    equal: dict = {}
    for part in parts:  # class == 'A' and class == 'B'
        found = _plain_part(part)
        if found and found[1] == "equal_to":
            equal.setdefault(found[0], [])
            if found[2] not in equal[found[0]]:
                equal[found[0]].append(found[2])
    for column, values in equal.items():
        if len(values) > 1:
            said = " and ".join(f"{column} is {_say(v)}" for v in values)
            listed = ", ".join(repr(v) for v in values)
            shown = ", ".join(_say(v) for v in values)
            both = "both" if len(values) == 2 else "all"
            return (f"{said} can never {both} be true in one row: for either, write \"{column} in [{listed}]\" "
                    f'or keep_rows_where("{column}", is_one_of=[{shown}]).')
    if len(parts) == 1:
        return _part_reason(frame, tree)
    counts = [_rows_meeting(frame, part) for part in parts]
    if None in counts:
        return ""
    for part, count in zip(parts, counts):  # the first part that no row meets on its own explains it
        if count == 0:
            reason = _part_reason(frame, part)
            if reason:
                return reason
            words = _words(part)
            return f"no row meets this part on its own: {words}." if words else ""
    return f"each part matches some rows, but no row meets {'both' if len(parts) == 2 else 'all of them'}."


def earlier_filter_note(history, step: str) -> str:
    """The note when this table had already lost rows to an earlier keep_/remove_rows_where step (a loop that
    filters the same table again, or a script run twice): each step works on the table as it is now."""
    earlier = [what for what, _ in history[:-1] if what.startswith(("keep rows where", "remove rows where"))]
    if not earlier:
        return ""
    return (f"Note: this table had already lost rows to an earlier step ({earlier[-1]}), and each step works on the "
            f"table as it is now. To start from the whole table each time, keep a copy first:  "
            f"part = table.make_copy().{step}(...)  (or table.undo() takes the earlier step back).")


def plain_condition_words(column, option, words) -> str:
    """The sentence words of one plain condition: those of show_steps, with the ends of is_between said."""
    if option == "between":
        return f"{column} {words} (both included)"
    return f"{column} {words}"


__all__ = ["UNDO_HINT", "UNDO_HINT_LINE", "changed_hint", "written_reading", "why_no_row", "why_no_row_written",
           "earlier_filter_note", "plain_condition_words"]
