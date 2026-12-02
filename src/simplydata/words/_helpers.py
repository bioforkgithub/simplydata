"""Small helpers shared by the word files."""

from __future__ import annotations

import re

import pandas as pd
from matplotlib.colors import is_color_like

from .._data import frame_for, is_listlike
from .._errors import column_error
from .._style import palette


def colour_role(data: pd.DataFrame, colour):
    """colour= can be a column (one colour per group) or a colour name ("blue").

    Returns (group, fixed): group is a column name/list to split colours by,
    fixed is a single colour. A column with the same name as a colour wins.
    A tuple of 3 or 4 numbers from 0 to 1 is one colour (matplotlib's red, green, blue and see-through shares),
    and a colour name may have capitals and spaces ("Sky Blue"). A list or a column of colour names keeps its
    groups, and palette_for() paints each group in its own colour.
    """
    if colour is None:
        return None, None
    one = _colour_tuple(data, colour)
    if one is not None:
        return None, one
    if is_listlike(colour):
        _colour_names_note(colour, None)
        return colour, None
    if isinstance(colour, str) and colour in data.columns:
        _colour_names_note(data[colour], colour)
        return colour, None
    if is_color_like(colour):
        return None, colour
    named = colour_name(colour)
    if named is not None:
        return None, named
    raise column_error(colour, data.columns)


def _colour_tuple(data, colour):
    """(0.1, 0.2, 0.5) or (0.1, 0.2, 0.5, 0.3): one colour, as matplotlib reads it (None for anything else).

    Numbers from 0 to 255 stop with both readings: a colour needs shares from 0 to 1, and groups need a list."""
    import numbers

    from .._errors import SimplydataError

    if not isinstance(colour, tuple) or len(colour) not in (3, 4) or not all(
            isinstance(v, numbers.Real) and not isinstance(v, bool) for v in colour):
        return None
    shown = "(" + ", ".join(f"{v:g}" for v in colour) + ")"
    listed = "[" + ", ".join(f"{v:g}" for v in colour) + "]"
    if all(0 <= v <= 1 for v in colour):
        if not len(data.columns) or len(data) == len(colour):  # it could also be one group for each row
            _note_once(("colour tuple", tuple(colour)),
                       f"Note: colour={shown} is read as one colour: the shares of red, green and blue from 0 to 1"
                       f"{' (the fourth number: how solid it is)' if len(colour) == 4 else ''}, as in matplotlib. "
                       f"For one group for each value, give a list: colour={listed}.")
        return tuple(float(v) for v in colour)
    if all(float(v).is_integer() and 0 <= v <= 255 for v in colour):
        shares = "(" + ", ".join(f"{v / 255:.3g}" for v in colour) + ")"
        hex_code = "#" + "".join(f"{int(v):02x}" for v in colour[:3])
        raise SimplydataError(
            f"colour={shown} can be read two ways:\n"
            f"  - one colour from red, green and blue numbers 0 to 255: a colour takes shares from 0 to 1, so write "
            f'colour={shares} (or colour="{hex_code}")\n'
            f"  - one group for each value: write a list, colour={listed}")
    return None


def _note_once(key, line):
    from .._errors import _NOTED

    if key in _NOTED:
        return
    _NOTED.add(key)
    print(line)


_HEX_COLOUR = re.compile(r"#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})")


def colour_name(value):
    """The matplotlib colour for a colour name written as people write it ("Sky Blue", "dark green", "#0072B2",
    "tab:blue", "xkcd:sky blue"), or None. One-letter codes ("b"), "C0" and grey numbers ("0.5") are left out: as
    values in a column they are much more often group names than colours."""
    from matplotlib.colors import CSS4_COLORS, TABLEAU_COLORS, XKCD_COLORS

    if not isinstance(value, str):
        return None
    text = value.strip()
    if _HEX_COLOUR.fullmatch(text):
        return text
    lower = " ".join(text.lower().split())
    squeezed = lower.replace(" ", "").replace("_", "").replace("-", "")
    if squeezed in CSS4_COLORS:
        return squeezed
    if lower in TABLEAU_COLORS or lower in XKCD_COLORS:
        return lower
    return None


def holds_colour_names(values) -> bool:
    """True when every value (empty ones left out) is a colour name, so colour= paints those colours (D6)."""
    if isinstance(values, pd.Series):
        values = values.dropna().tolist()
    else:
        values = [v for v in list(values) if v is not None and not (isinstance(v, float) and v != v)]
    return bool(values) and all(colour_name(v) is not None for v in values)


def _colour_names_note(values, column):
    """Owner decision D6: colour names in colour= paint those colours, said in a sentence."""
    if isinstance(values, (str, bytes)) or not holds_colour_names(values):
        return
    where = f'"{column}"' if column else "the list in colour="
    shown = list(dict.fromkeys(str(v) for v in (values.dropna() if isinstance(values, pd.Series) else values)))
    names = ", ".join(shown[:4]) + (" ..." if len(shown) > 4 else "")
    _note_once(("colour names", column, tuple(shown[:20])),
               f"Note: {where} holds colour names ({names}), so each value is painted in that colour.")


# ---------------------------------------------------------------- small charts: groups of the whole table
WHOLE_TABLE = "simplydata_whole_table"


class WholeTable:
    """Put on each small chart's part of the table (DataFrame.attrs) by draw_one_chart_for_each_group_in, so every
    small chart gives the groups the order and colours of the whole table (seaborn's FacetGrid does the same: one
    hue order for the grid). pandas copies attrs with each new table; this object is shared, not copied."""

    def __init__(self, data: pd.DataFrame, settings: dict):
        self.data, self.settings, self._levels = data, settings, {}

    def __deepcopy__(self, memo):
        return self

    def levels(self, column):
        if column not in self._levels:
            self._levels[column] = self._order(column)
        return self._levels[column]

    def _order(self, column):
        from .charts import _is_words, calendar_order

        series = self.data[column].dropna()
        present = list(pd.unique(series))
        asked = (self.settings.get("order") or {}).get("colour") or {}
        wanted = None
        if "names" in asked:  # chart.order_legend(...)
            wanted = [v for v in asked["names"] if v in set(present)]
        elif isinstance(series.dtype, pd.CategoricalDtype):
            wanted = [v for v in series.cat.categories if v in set(present)]
        elif _is_words(series):
            wanted = calendar_order(series)
        elif pd.api.types.is_numeric_dtype(series) or pd.api.types.is_datetime64_any_dtype(series):
            return sorted(present)  # seaborn's order for numbers and dates
        wanted = list(wanted or [])
        return wanted + [v for v in present if v not in set(wanted)]


def whole_levels(table: pd.DataFrame, group):
    """The groups of a column in the whole table's order, when `table` is one small chart's part; else None."""
    whole = getattr(table, "attrs", {}).get(WHOLE_TABLE)
    if whole is None or not isinstance(group, str) or group not in whole.data.columns or group not in table.columns:
        return None
    return whole.levels(group)


def whole_column(table: pd.DataFrame, column):
    """The column of the whole table (one small chart's part shows only some rows), for a colour scale that means
    the same in every small chart."""
    whole = getattr(table, "attrs", {}).get(WHOLE_TABLE)
    if whole is not None and isinstance(column, str) and column in whole.data.columns:
        return whole.data[column]
    return table[column]


def present_levels(table: pd.DataFrame, group):
    """The groups found in this part of the table, in the whole table's order (None when it is not a part)."""
    levels = whole_levels(table, group)
    if levels is None:
        return None
    found = set(table[group].dropna())
    return [v for v in levels if v in found]


def palette_for(table: pd.DataFrame, group: str | None, settings: dict | None = None):
    """Colours for each group: chart.use_colours(...) if the user set them, else the default set.

    A column of colour names gives those colours (D6). In one small chart of draw_one_chart_for_each_group_in the
    list is for the groups found there, in the whole table's order (present_levels), each in the colour it has in
    the whole table, so a group has one colour in every small chart."""
    if group is None:
        return None
    levels = whole_levels(table, group)
    found = present_levels(table, group)
    if holds_colour_names(table[group]):
        values = found if found is not None else list(pd.unique(table[group].dropna()))
        return [colour_name(v) for v in values]
    base = list((settings or {}).get("colours") or palette(settings))
    n = len(levels) if levels is not None else table[group].nunique(dropna=True)
    distinct = len(dict.fromkeys(base))
    if n > distinct:
        repeat_note(n, distinct)
    colours = (base * (n // len(base) + 1))[:n]
    if levels is not None:  # one small chart: the groups found there (present_levels order), whole-table colours
        colour_of = dict(zip(levels, colours))
        return [colour_of[v] for v in found]
    return colours


def repeat_note(groups: int, distinct: int):
    """Once per session: more groups than distinct colours, so some groups share a colour (CH-L4: colour is
    never the only cue)."""
    from .._errors import _NOTED

    if "colours repeat" in _NOTED:
        return
    _NOTED.add("colours repeat")
    print(f"Note: there are {groups} groups but {distinct} different colours, so some groups share a colour. Show "
          "fewer groups, or label them on the chart; more than about 8 colours are hard to tell apart even when they "
          "differ. For a column of numbers, a colour scale shows it better.")


def default_colour(settings: dict | None = None, fixed=None):
    """The colour for a chart without groups: colour="red" > chart.use_colour("red") > first default."""
    if fixed is not None:
        return fixed
    settings = settings or {}
    if settings.get("colour"):
        return settings["colour"]
    if settings.get("colours"):
        return settings["colours"][0]
    return palette(settings)[0]


def single_list(x, y):
    """chart.draw_lines([3, 5, 2]) means: these are the y values, x is 0, 1, 2 ... (as matplotlib plot(y))"""
    if y is None and is_listlike(x):
        return list(range(len(x))), x
    return x, y


def check(data: pd.DataFrame, **roles):
    """Check columns/lists straight away so the error points at the user's line."""
    frame_for(data, **roles)


def check_transparency(word: str, value):
    """transparency= is how see-through marks are: 0 is solid, 0.5 half see-through.

    Returns the value as a float (or None). matplotlib's alpha is 1 - transparency.
    """
    import numbers

    from .._errors import SimplydataError

    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, numbers.Real) or not 0 <= value <= 1:
        raise SimplydataError(
            f"transparency= in .{word}() should be a number from 0 (solid) to 1 (see-through), not {value!r}.\n"
            f"For example transparency=0.5 makes the marks half see-through."
        )
    if value == 1:
        raise SimplydataError(
            f"transparency=1 in .{word}() would make the marks invisible. Try 0.5 or 0.7.")
    return float(value)


def opacity(transparency, normal=None):
    """The alpha matplotlib needs: 1 - transparency, or `normal` when none was given."""
    return normal if transparency is None else 1 - transparency


def check_thickness(word: str, value):
    """thickness= is the width of lines in points (normal lines are 2, thin ones 1)."""
    import numbers

    from .._errors import SimplydataError

    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, numbers.Real) or not value > 0:
        raise SimplydataError(
            f"thickness= in .{word}() should be a number bigger than 0 (the width of the line in points), "
            f"not {value!r}.\nFor example thickness=3 for a thick line, thickness=0.5 for a thin one."
        )
    if value > 20:
        raise SimplydataError(
            f"thickness={value} in .{word}() is very thick. Lines are usually 0.5 to 5 points wide.")
    return float(value)


def faces_see_through(artists, transparency):
    """Make the filled part of shapes see-through, keeping their outlines solid."""
    from matplotlib.colors import to_rgba_array

    if transparency is None:
        return
    alpha = 1 - transparency
    for artist in artists:
        faces = to_rgba_array(artist.get_facecolor())
        if not len(faces):
            continue
        faces[:, 3] = faces[:, 3] * alpha
        artist.set_facecolor(faces if len(faces) > 1 else faces[0])
