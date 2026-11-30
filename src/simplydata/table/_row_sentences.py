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


from .conditions import _CONTAINS, _empty_in, _is_number, _kind, _say

UNDO_HINT = "The table was changed (table.undo() takes it back)."

_OPS = {ast.Gt: "is above", ast.Lt: "is below", ast.GtE: "is at least", ast.LtE: "is at most", ast.Eq: "is",
        ast.NotEq: "is not", ast.In: "is one of", ast.NotIn: "is not one of"}
_OPTION_OF = {ast.Gt: "above", ast.Lt: "below", ast.GtE: "at_least", ast.LtE: "at_most", ast.Eq: "equal_to",
              ast.In: "one_of"}
_FLIP = {ast.Gt: ast.Lt, ast.Lt: ast.Gt, ast.GtE: ast.LtE, ast.LtE: ast.GtE, ast.Eq: ast.Eq, ast.NotEq: ast.NotEq}
_SHOWN_VALUES = 6  # at most this many values of a column are named when a value is not there


def changed_hint(before: int, after: int) -> str:
    """" The table was changed (...)." when rows went, "" when the table kept every row."""
    return f" {UNDO_HINT}" if before != after else ""


# ---------------------------------------------------------------------------- a written condition, read back
_NAMES: dict = {}  # stand-in -> column name, for columns named like Python words ("class") or in backticks


def _tree(text: str, columns=()):
    """The ast of a written condition, read as the condition reader reads it: column names in backticks and
    columns named like Python words (class) become stand-ins, and gene contains 'bla' becomes 'bla' in gene."""
    if not isinstance(text, str):
        return None

    def stand_in(name):
        key = f"_simplydata_name_{len(_NAMES)}_"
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
    return _NAMES.get(node.id, node.id)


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


def _why_no_row(frame, column, option, value, any_case):
    if column not in frame.columns:
        return ""
    if not len(_filled(frame, column)):
        return f'every cell in "{column}" is empty.' if option != "is_empty" else ""
    kind = _kind(frame.schema[column])
    if kind in ("number", "date") and option in ("above", "below", "at_least", "at_most", "between", "after",
                                                   "before", "equal_to"):
        low, high = _range(frame, column)
        if hasattr(low, "to_pydatetime"):
            low, high = low.to_pydatetime(), high.to_pydatetime()
        spread = f'the values in "{column}" go from {_number_text(low)} to {_number_text(high)}.'
        if option in ("above", "after"):
            return f'no value in "{column}" is {option} {_number_text(value)}: the biggest is {_number_text(high)}.'
        if option in ("below", "before"):
            return f'no value in "{column}" is {option} {_number_text(value)}: the smallest is {_number_text(low)}.'
        if option == "at_least":
            return f'no value in "{column}" is {_number_text(value)} or more: the biggest is {_number_text(high)}.'
        if option == "at_most":
            return f'no value in "{column}" is {_number_text(value)} or less: the smallest is {_number_text(low)}.'
        if option == "equal_to" and kind == "number" and isinstance(value, numbers.Real) and not math.isnan(value):
            return f'no cell in "{column}" is exactly {_number_text(value)}; {spread}'
        return spread
    if kind == "text" and option in ("equal_to", "one_of", "contains", "starts_with", "ends_with"):
        texts = list(value) if option == "one_of" and isinstance(value, (list, tuple, set)) else [value]
        texts = [t for t in texts if isinstance(t, str)]
        if not texts:
            return ""
        what = {"equal_to": "is", "one_of": "is one of", "contains": "contains", "starts_with": "starts with",
                "ends_with": "ends with"}[option]
        asked = ", ".join(_say(t) for t in texts)
        if not any_case:
            if option in ("equal_to", "one_of"):
                close = _same_but_capitals(frame, column, texts)
            else:
                test = {"contains": lambda v, t: t.casefold() in v.casefold(),
                        "starts_with": lambda v, t: v.casefold().startswith(t.casefold()),
                        "ends_with": lambda v, t: v.casefold().endswith(t.casefold())}[option]
                close = [v for v in _filled(frame, column).unique(maintain_order=True).to_list()
                         if isinstance(v, str) and any(test(v, t) for t in texts)][:3]
            if close:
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


def _why_no_row_written(frame, text):
    tree = _tree(text, frame.columns)
    if tree is None:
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
    if isinstance(tree, ast.BoolOp) and isinstance(tree.op, ast.Or):
        return ""
    for part in parts:  # one part that no row meets explains it
        found = _plain_part(part)
        if found is None or found[0] not in frame.columns:
            continue
        column, option, value = found
        value = [_date_value(frame, column, v) for v in value] if option == "one_of" else _date_value(frame, column,
                                                                                                    value)
        if option != "one_of" and value is None:
            continue
        reason = why_no_row(frame, column, option, value)
        if reason:
            return reason
    return ""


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


__all__ = ["UNDO_HINT", "changed_hint", "written_reading", "why_no_row", "why_no_row_written",
           "earlier_filter_note", "plain_condition_words"]
