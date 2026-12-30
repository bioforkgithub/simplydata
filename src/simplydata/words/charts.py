"""Chart types: what you draw.

Calling two chart types on the same chart puts them on top of each other.
"""

from __future__ import annotations

from .._typing import _Same

import contextlib
import dataclasses
import io
import math
import warnings
from contextlib import contextmanager

import matplotlib
import numpy as np
import pandas as pd
import seaborn as sns

from .._core import PHASES
from .._data import frame_for, is_listlike
from .._errors import SimplydataError, choice_error, column_error, friendly, suggest
from .._memory_guard import keep_fewer, need_memory, pair_bytes, pairs
from .._stats import SHOW, check_error, check_interval, check_show, error_code, say_error
from . import _colour_scale as scales
from . import second_cues as cues  # patterns, hollow dots, dashes and shapes (charts phase, batch 1)
from ._helpers import (WHOLE_TABLE, check, check_thickness, check_transparency, colour_role, default_colour,
                       faces_see_through, opacity, palette_for, present_levels, single_list, whole_column)

# draw_all_dots: up to this many points in one group, dots are packed side by side (a swarm);
# above it they are spread at random (a strip), because a swarm would not fit.
SWARM_LIMIT = 100
JITTER_SEED = 0  # the same "random" spread every time the chart is drawn


def _remember(ctx, kind, table, names, **more):
    # row_order: how _frame() sorted the rows, so values given as a list (add_second_y) still
    # meet their own row
    more.setdefault("row_order", ctx.store.get("row_order"))
    ctx.last = dict(kind=kind, table=table, x=names.get("x"), y=names.get("y"),
                    colour=names.get("colour"), **more)
    _no_legend_for_listed_colours(ctx, table, names.get("colour"))


def _no_legend_for_listed_colours(ctx, table, group):
    """colour=["red", "green", "blue"] paints those colours (D6), as matplotlib's color=[...] does: a legend of the
    colour names would say nothing, so it goes. A column of colour names keeps its legend (seaborn's hue= with a
    palette): its values may mean something else too ("orange", "lime")."""
    from ._helpers import holds_colour_names

    if group != "colour" or "colour" in ctx.data.columns or group not in table.columns:
        return  # not a list given in colour=
    if not holds_colour_names(table[group]):
        return
    legend = ctx.ax.get_legend()
    if legend is not None and legend.get_title().get_text() == "colour":
        legend.remove()


# ---------------------------------------------------------------- order of groups
# Groups (words) are drawn in the order they first appear in the table. To put them in
# another order, the rows are sorted (stably) so that the groups appear in that order: every
# chart type, colour group and statistics word then follows it, and no number changes.
# Month and weekday names are put in calendar order by themselves.
_MONTHS = ["january", "february", "march", "april", "may", "june", "july", "august",
           "september", "october", "november", "december"]
_WEEKDAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
_LONGER_SHORT = {"sept", "tues", "thur", "thurs"}


def _calendar_place(value):
    """(kind, place) of a month or weekday name: "Mar" -> ("month", 2); else None."""
    if not isinstance(value, str):
        return None
    word = value.strip().lower().rstrip(".")
    if len(word) < 3:
        return None
    for kind, names in (("month", _MONTHS), ("weekday", _WEEKDAYS)):
        for i, full in enumerate(names):
            if word == full or (full.startswith(word) and (len(word) == 3 or word in _LONGER_SHORT)):
                return kind, i
    return None


def calendar_order(values):
    """The values in calendar order if every one is a month name (or every one a weekday
    name), such as "Jan", "February", "mon"; otherwise None."""
    found = list(pd.unique(pd.Series(values).dropna()))
    if len(found) < 2:
        return None
    places = [_calendar_place(v) for v in found]
    if any(p is None for p in places) or len({p[0] for p in places}) != 1:
        return None
    return [v for _, v in sorted(zip([p[1] for p in places], found), key=lambda t: t[0])]


def _is_words(series) -> bool:
    return not (pd.api.types.is_numeric_dtype(series) or pd.api.types.is_datetime64_any_dtype(series)
                or pd.api.types.is_bool_dtype(series))


ORDER_WORDS = {"x": "order_x", "y": "order_y", "colour": "order_legend"}


def _numbers_cannot_be_ordered(word, col, where):
    return SimplydataError(
        f'.{word}() puts groups (words) in order, but "{col}" holds numbers or dates, '
        "which are always drawn in number order.\n"
        + (f"To turn the axis round, use chart.flip_{where}()." if where != "colour"
           else "A colour scale for numbers has no groups to put in order: leave out .order_legend().")
    )


def check_order_names(word, names, present, column):
    """Every name given to an order word must be in the column (friendly error if not)."""
    shown = [str(v) for v in present]
    for name in names:
        if str(name) not in shown:
            same = [s for s in shown if s.lower() == str(name).lower()]
            guess = same or suggest(str(name), shown, n=1)
            lines = [f'.{word}() got "{name}", but column "{column}" has no such value.']
            if guess:
                lines.append(f'Did you mean "{guess[0]}"?')
            lines.append("Values you have: " + ", ".join(shown))
            raise SimplydataError("\n".join(lines))


def _biggest_first_order(word, table, col, value, measure, biggest):
    if measure is None or (measure != "count" and value is None):
        raise SimplydataError(
            f".{word}(biggest_first=...) puts groups in order of their size, but this chart type has\n"
            "no size for a group. It works with bars, draw_count_bars, lines, boxes, violins, draw_all_dots\n"
            f'and heatmaps. Give the names in order instead: chart.{word}("Low", "Medium", "High").'
        )
    groups = table.groupby(col, sort=False, observed=True)
    sizes = groups.size() if measure == "count" else groups[value].agg(measure)
    sizes = sizes.dropna()
    return list(sizes.sort_values(ascending=not biggest, kind="stable").index)


def _apply_order(ctx, table, roles, measure=None):
    """Sort rows so the groups on the x-axis, the y-axis and in the legend appear in order.

    roles maps "x", "y", "colour" (and "value": the numbers biggest_first= sorts by) to the
    column names of this layer. Order: order_x/order_y/order_legend if given, else the
    order of a category column, else calendar order for month or weekday names.
    """
    keys, changed = [], {}
    asked_all = ctx.settings.get("order") or {}
    for where in ("x", "y", "colour"):
        col = roles.get(where)
        if col is None or col not in table.columns:
            continue
        asked, series = asked_all.get(where), table[col]
        is_category = isinstance(series.dtype, pd.CategoricalDtype)
        if asked is not None:
            word = ORDER_WORDS[where]
            if not (is_category or _is_words(series)):
                raise _numbers_cannot_be_ordered(word, col, where)
            if "names" in asked:
                known = list(pd.unique(series.dropna()))
                whole = ctx.store.get("whole_table")  # a panel may hold only some of the groups
                if whole is not None and col in whole.columns:
                    known += [v for v in pd.unique(whole[col].dropna()) if v not in set(known)]
                check_order_names(word, asked["names"], known, col)
                wanted = list(asked["names"])
            else:
                wanted = _biggest_first_order(word, table, col, roles.get("value"), measure,
                                              asked["biggest_first"])
        elif is_category:
            wanted = list(series.cat.categories)
        elif _is_words(series):
            wanted = calendar_order(series)
        else:
            wanted = None
        if not wanted:
            continue
        full = wanted + [v for v in pd.unique(series.dropna()) if v not in set(wanted)]
        place = {v: i for i, v in enumerate(full)}
        codes = series.astype(object).map(place)
        keys.append(pd.to_numeric(codes, errors="coerce").fillna(len(full)).to_numpy(dtype=float))
        if is_category:
            cats = list(series.cat.categories)
            changed[col] = [v for v in full if v in cats] + [v for v in cats if v not in place]
    if not keys:
        return table
    perm = np.lexsort(keys[::-1])  # the first key (x) matters most; the sort is stable
    table = table.iloc[perm].copy()
    for col, cats in changed.items():
        table[col] = table[col].cat.reorder_categories(cats)
    ctx.store["row_order"] = perm
    return table


_ORDER_EXAMPLE = {
    "x": 'chart.order_x("Low", "Medium", "High")',
    "y": 'chart.order_y("Low", "Medium", "High")',
    "colour": 'chart.order_legend("C", "B", "A")',
}


def _step_column(step, where):
    """The column a recorded chart step draws along the x-axis, the y-axis or as colours."""
    kw = step.kwargs
    if where == "colour":
        return kw.get("colour") if step.name != "pie" else kw.get("labels")
    if step.name in ("pie", "polar", "dots_3d", "surface", "contour"):
        return None
    if kw.get("sideways"):
        return kw.get("y" if where == "x" else "x")
    return kw.get(where)


def set_order(chart, where, names, biggest_first):
    """Shared by order_x, order_y and order_legend: check at once, then remember the order."""
    word, example = ORDER_WORDS[where], _ORDER_EXAMPLE[where]
    if len(names) == 1 and is_listlike(names[0]):
        names = tuple(names[0])
    if names and biggest_first is not None:
        raise SimplydataError(f".{word}() takes names or biggest_first=, not both.\nFor example {example}")
    if not names and biggest_first is None:
        raise SimplydataError(
            f".{word}() needs the names in the order you want them.\nFor example {example}"
            + ("" if where == "colour" else f", or chart.{word}(biggest_first=True)"))
    if biggest_first is not None and not isinstance(biggest_first, bool):
        raise SimplydataError(f"biggest_first= in .{word}() should be True or False, not {biggest_first!r}.")
    for name in names:
        if not isinstance(name, (str, int, float, np.integer, np.floating)) or isinstance(name, bool):
            raise SimplydataError(f".{word}() needs names (words), not {name!r}.\nFor example {example}")
    repeated = [n for i, n in enumerate(names) if n in names[:i]]
    if repeated:
        raise SimplydataError(f'.{word}() got "{repeated[0]}" twice. Give each name once.')
    # check against the chart types already added (others are checked when drawn)
    data = chart._data
    for step in chart._steps:
        if step.phase != PHASES["draw"]:
            continue
        col = _step_column(step, where)
        if not isinstance(col, str) or col not in data.columns:
            continue
        if not (_is_words(data[col]) or isinstance(data[col].dtype, pd.CategoricalDtype)):
            raise _numbers_cannot_be_ordered(word, col, where)
        if names:
            check_order_names(word, names, pd.unique(data[col].dropna()), col)
    order = dict(chart._settings.get("order") or {})
    order[where] = {"names": list(names)} if names else {"biggest_first": biggest_first}
    return chart._set(order=order)


def group_values(chart, column, words="appearance"):
    """The groups of a column in the order panels (draw_one_chart_for_each_group_in) and animation frames use.

    The names given to order_x / order_y / order_legend, when that axis or legend shows this
    column; else the order of a category column; else calendar order for month or weekday
    names; numbers and dates go from small to big. Other words keep the order they appear in
    the table (words="appearance") or go A to Z (words="sorted").
    """
    data = chart._data
    series = data[column]
    present = list(pd.unique(series.dropna()))
    asked_all = chart._settings.get("order") or {}
    wanted = None
    for where, asked in asked_all.items():
        if "names" not in asked:
            continue
        if any(_step_column(step, where) == column for step in chart._steps if step.phase == PHASES["draw"]):
            wanted = list(asked["names"])
            break
    if wanted is None and isinstance(series.dtype, pd.CategoricalDtype):
        wanted = list(series.cat.categories)
    if wanted is None and _is_words(series):
        wanted = calendar_order(series)
    if wanted is None and (not _is_words(series) or words == "sorted"):
        try:
            return sorted(present)
        except TypeError:  # a mix that cannot be sorted: keep the order in the table
            return present
    if wanted is None:
        return present
    shown = [v for v in wanted if v in set(present)]
    return shown + [v for v in present if v not in set(shown)]


def _hue(table, n):
    """hue= for seaborn, with the groups in the order they appear (seaborn may sort them)."""
    col = n.get("colour")
    kw = {"hue": col}
    found = present_levels(table, col)
    if found is not None:  # one small chart: its groups in the whole table's order, with their colours there
        kw["hue_order"] = found
    elif col is not None and (_is_words(table[col]) or isinstance(table[col].dtype, pd.CategoricalDtype)):
        kw["hue_order"] = list(pd.unique(table[col].dropna()))
    return kw


def _level_order(table, group):
    """The groups in the order seaborn gives them their colours: hue_order (_hue) for words, else seaborn's own
    order (numbers sorted). Lines drawn without seaborn use it too, so a group keeps its colour. In one small chart:
    the groups found there, in the whole table's order (their colours: _group_colours)."""
    from seaborn._base import categorical_order

    found = present_levels(table, group)
    if found is not None:
        return found
    return categorical_order(table[group], _hue(table, {"colour": group}).get("hue_order"))


def _number_role(data, x, y):
    """Which of x and y holds the numbers of a boxes/violins/all_dots chart (for biggest_first=)."""
    for role, col in (("y", y), ("x", x)):
        if is_listlike(col):
            values = pd.Series(list(col))
        elif isinstance(col, str) and col in data.columns:
            values = data[col]
        else:
            continue
        if pd.api.types.is_numeric_dtype(values) and not pd.api.types.is_bool_dtype(values):
            return role
    return None


def _frame(ctx, on_x="x", on_y="y", measure=None, size_role=None, **roles):
    """frame_for(), then the groups put in order (order_x, order_y, order_legend, calendar).

    on_x / on_y: the role drawn along each axis (sideways bars swap them).
    measure / size_role: what biggest_first= sorts the groups by ("mean" of the y role ...).
    """
    ctx.store.pop("row_order", None)
    table, n = frame_for(ctx.data, **roles)
    place = {"x": n.get(on_x) if on_x else None, "y": n.get(on_y) if on_y else None,
             "colour": n.get("colour"), "value": n.get(size_role) if size_role else None}
    return _apply_order(ctx, table, place, measure), n


# ---------------------------------------------------------------- where the empty cells are
EMPTY_COLOUR = "#D55E00"  # Okabe-Ito vermilion: stands out from the grey of filled cells
FILLED_COLOUR = "#E3E3E3"


def _empty_cell_grid(data, columns):
    """True for every empty cell: missing, NaN, or text that is only spaces (as in the table words)."""
    part = data[columns]
    empty = part.isna()
    for col in columns:
        if part[col].dtype == object or pd.api.types.is_string_dtype(part[col]):
            empty[col] = empty[col] | part[col].map(lambda v: isinstance(v, str) and not v.strip())
    return empty


def _draw_empty_cells(ctx, columns):
    from matplotlib.colors import ListedColormap
    from matplotlib.patches import Patch

    data, ax = ctx.data, ctx.ax
    columns = list(columns) if columns else list(data.columns)
    empty = _empty_cell_grid(data, columns)
    n_rows = len(data)
    marked = ctx.settings.get("colour") or EMPTY_COLOUR
    ax.imshow(empty.to_numpy(dtype=float).reshape(n_rows, len(columns)), aspect="auto", interpolation="nearest",
              cmap=ListedColormap([FILLED_COLOUR, marked]), vmin=0, vmax=1,
              extent=(-0.5, len(columns) - 0.5, n_rows + 0.5, 0.5))
    counts = empty.sum().astype(int)
    ax.set_xticks(range(len(columns)), labels=[f"{c}\n{counts[c]} empty" for c in columns])
    ax.tick_params(axis="x", length=0)
    ax.grid(False)
    for i in range(1, len(columns)):  # a thin gap between the columns
        ax.axvline(i - 0.5, color=matplotlib.rcParams["axes.facecolor"], linewidth=3)
    for side in ("left", "bottom"):
        ax.spines[side].set_visible(False)
    ax.set_ylabel("row (in table order)")
    total = int(counts.sum())
    ax.legend(handles=[Patch(color=marked, label=f"empty ({total} cells)"), Patch(color=FILLED_COLOUR, label="filled")],
              loc="upper left", bbox_to_anchor=(1.01, 1))


# ---------------------------------------------------------------- bars
def _draw_bars(ctx, x, y, colour, show, error, stacked, sideways, transparency=None, hatched=False,
               pattern_colour=None, say_average=False, interval=None, stat="count"):
    group, fixed = colour_role(ctx.data, colour)
    how = SHOW[show]
    table, n = _frame(ctx, on_x="y" if sideways else "x", on_y="x" if sideways else "y",
                      measure=how, size_role="y", x=x, y=y, colour=group)
    if say_average and how == "mean":
        _say_rows_averaged(table, n)
    if not stacked:
        _say_one_bar_for_two(table, n["x"])
    if error:
        say_no_error_bar(table, n)
    ax = ctx.ax
    before = list(ax.containers)
    drawn_before = set(ax.patches) | set(ax.collections)

    if stacked:
        cols = [n["x"], n["colour"]]
        if how == "count":
            wide = table.groupby(cols, sort=False).size().unstack(n["colour"])
        else:
            wide = table.groupby(cols, sort=False)[n["y"]].agg(how).unstack(n["colour"])
        # unstack sorts by name; keep the order the groups appear in (order_x, order_legend)
        wide = wide.reindex(index=[v for v in pd.unique(table[n["x"]].dropna()) if v in wide.index],
                            columns=[v for v, _ in _groups(table, n["colour"]) if v in wide.columns])
        if stacked == "percent":  # each stack makes 100 % (charts phase, batch 2)
            from .more_charts import as_percent_of_each_row

            wide = as_percent_of_each_row(wide, "draw_bars")
        if sideways:
            wide = wide.iloc[::-1]  # barh draws the first row at the bottom; put it at the top
        wide.plot(kind="barh" if sideways else "bar", stacked=True, ax=ax, rot=0, width=0.8,
                  color=palette_for(table, n["colour"], ctx.settings), alpha=opacity(transparency))
        ax.legend(title=n["colour"])
        name = n["y"] or "count"
        if stacked == "percent":  # whose shares they are: of totals (the normal), of averages ...
            what = {"sum": "total ", "mean": "average ", "count": "", "median": "median ", "min": "smallest ",
                    "max": "biggest ", "std": "standard deviation of "}[how]
            name = f"percent of {what}{name}"
        if sideways:
            ax.set_xlabel(name)
        else:
            ax.set_ylabel(name)
    else:
        kw = dict(data=table, **_hue(table, n), ax=ax, saturation=1)  # exact colours, as asked
        if transparency is not None:
            kw["alpha"] = opacity(transparency)
        if n["colour"]:
            kw["palette"] = palette_for(table, n["colour"], ctx.settings)
        else:
            kw["color"] = default_colour(ctx.settings, fixed)
        if how == "count":
            kw.update(y=n["x"]) if sideways else kw.update(x=n["x"])
            if stat != "count":  # show="percent": percent of the whole table, as seaborn countplot(stat="percent")
                kw["stat"] = stat
            sns.countplot(**kw)
        else:
            if sideways:
                kw.update(x=n["y"], y=n["x"], orient="h")
            else:
                kw.update(x=n["x"], y=n["y"])
            kw["estimator"] = how
            kw["errorbar"] = check_error("draw_bars", error, show, interval)
            if error:
                kw["capsize"] = 0.1
                kw["err_kws"] = {"linewidth": 1.3}
            sns.barplot(**kw)
    if hatched:  # a pattern for each group (charts phase, batch 1)
        cues.hatch_bars(ax, before)
        _colour_patterns(ax, drawn_before, pattern_colour)
    elif cues.in_black_and_white(ctx):
        cues.patterns_by_colour(ax, drawn_before)
    _remember(ctx, "bars", table, n, sideways=sideways)


def _say_one_bar_for_two(table, x):
    """seaborn names the bars by their text, so the number 1 and the text "1" share one bar."""
    from .._core import chart_note

    values = pd.unique(table[x].dropna())
    names = pd.Series([str(v) for v in values], dtype=object)
    twice = list(dict.fromkeys(names[names.duplicated()]))
    if twice:
        line = (f'Note: "{x}" holds different values that are written the same way ({", ".join(twice[:6])}), such as the '
                "number 1 and the text \"1\"; they share one bar here, as in seaborn. To see them apart, give them "
                "different names first.")
        chart_note(("one bar for two", x), lambda _count, line=line: line)


def say_no_error_bar(table, n):
    """error=: a group of one row has no spread, so it is drawn without an error bar."""
    from .._core import chart_note

    keys = [k for k in dict.fromkeys((n["x"], n["colour"])) if k is not None]
    drawn = ~table[n["y"]].isin([math.inf, -math.inf]) & table[n["y"]].notna()
    alone = int((table[drawn].groupby(keys, sort=False, observed=True).size() == 1).sum())
    if alone:
        chart_note("no error bar", lambda count: f"Note: {count} group{'s have' if count != 1 else ' has'} only one row, so "
                   f"{'they are' if count != 1 else 'it is'} drawn without an error bar.", alone)


def _say_rows_averaged(table, n, key=None, words=None):
    """draw_bars without show=: each bar is the average of its rows (as seaborn's barplot). When some bar stands
    for more than one row, a note says so and how many rows a bar holds (all small charts together).
    draw_area(stacked=) uses it too, with its own key and words(how many rows)."""
    from .._core import _NOTES, chart_note

    key = key or _AVERAGED
    keys = [k for k in (n["x"], n["colour"]) if k is not None]
    drawn = ~table[n["y"]].isin([math.inf, -math.inf]) & table[n["y"]].notna()  # seaborn leaves infinite values out too
    rows = table[drawn].groupby(keys, sort=False, dropna=True, observed=True).size()
    if not len(rows):
        return
    low, high = int(rows.min()), int(rows.max())
    old = _NOTES["lines"].get(key) if _NOTES["depth"] else None
    if old is not None:  # another small chart: the note covers them all
        low, high = min(low, old[1].low), max(high, old[1].high)
    if high < 2:
        return

    def line(_count):
        many = f"{low} to {high} rows" if low != high else f"{high} rows"
        if words:
            return words(many)
        return (f"Note: each bar is the average of its rows ({many} per bar), as in seaborn. show= says what a bar "
                'stands for instead ("median", "total", "count" ...); error= adds error bars.')

    line.low, line.high = low, high
    chart_note(key, line)


_AVERAGED = "bars averaged"


def _say_stacked_areas_averaged(table, n, stacked):
    """draw_area(stacked=): the areas are averages of the rows at the same x, so the pile is not the total. When some
    x has more than one row of a group, a note says so and how to draw totals."""
    def words(many):
        x, y, colour = n["x"], n["y"], n["colour"]
        so = {True: "the top edge is not the total", "percent": "these are not shares of the total"}.get(
            stacked, "the whole height is not the total")
        return (f'Note: each area is the average of its rows at each "{x}" ({many} each), so {so}. '
                f'To draw totals, add the rows up first: table.find_total_of("{y}", '
                f'for_each_group_in=["{x}", "{colour}"]) gives a table for the chart.')

    _say_rows_averaged(table, n, key="stacked areas averaged", words=words)


BARS_DRAWN_AS = ("bars", "hats")  # draw_bars(drawn_as=) (matplotlib gallery batch 2: the hat graph)
HAT_WIDTH = 0.6  # the width of a hat bar, as a share of the room for each x


def _draw_hat_bars(ctx, x, y, colour, show, transparency=None, **_same_as_bars):
    """A hat graph (Witt 2019): for each x the first group's bar, and on it an open box ("hat") from the top of
    that bar to the second group's value, so the change between the two shows (matplotlib Axes.bar twice, the
    second with bottom= the first values and fill=False)."""
    from matplotlib.patches import Patch

    group, _ = colour_role(ctx.data, colour)
    table, n = _frame(ctx, measure=SHOW[show], size_role="y", x=x, y=y, colour=group)
    # the groups and the x in the order (and colours) of draw_bars: numbers and dates sorted, words as they appear
    levels = _level_order(table, n["colour"])
    wide = table.groupby([n["x"], n["colour"]], sort=False)[n["y"]].agg(SHOW[show]).unstack(n["colour"])
    xs = pd.unique(table[n["x"]].dropna())
    places = [v for v in (sorted(xs) if _ordered(table[n["x"]]) else xs) if v in wide.index]
    wide = wide.reindex(index=places, columns=levels)
    base, top = wide[levels[0]].to_numpy(dtype=float), wide[levels[1]].to_numpy(dtype=float)
    colours = palette_for(table, n["colour"], ctx.settings)
    ax = ctx.ax
    where = np.arange(len(places), dtype=float)
    alpha = opacity(transparency)
    first = ax.bar(where, base, width=HAT_WIDTH, color=colours[0], alpha=alpha, label=str(levels[0]))
    hats = ax.bar(where, top - base, bottom=base, width=HAT_WIDTH, fill=False, edgecolor=colours[1],
                  linewidth=2, label=str(levels[1]))
    ax.set_xticks(where, [str(v) for v in places])
    ax.set_xlabel(n["x"])
    ax.set_ylabel(n["y"])
    ax.legend([Patch(color=colours[0], alpha=alpha), Patch(fill=False, edgecolor=colours[1], linewidth=2)],
              [str(levels[0]), str(levels[1])], title=n["colour"])
    ctx.store["hat_bars"] = (first, hats, wide)
    _remember(ctx, "bars", table, n)


# ---------------------------------------------------------------- lines
def check_move(word, by):
    """move_layer_by= (seaborn so.Shift): a number of x units, or None."""
    if by is None:
        return None
    import math

    if isinstance(by, bool) or not isinstance(by, (int, float)) or not math.isfinite(by):
        raise SimplydataError(f".{word}() needs move_layer_by= as a number, such as move_layer_by=0.2 (a group on a "
                              "group axis is 1 wide).")
    return float(by)


def _draw_dashes(ctx, x, y, colour, width=0.8, thickness=None, transparency=None):
    """seaborn so.Dash: a short flat line for each value, across its group's place on the x axis."""
    import numpy as np
    from matplotlib.collections import LineCollection

    group, fixed = colour_role(ctx.data, colour)
    table, n = _frame(ctx, x=x, y=y, colour=group)
    # seaborn stripplot(jitter=False) puts each value at its group's place (and colour) on the axis; each dot then
    # becomes a flat dash, as so.Dash does
    import pandas as pd

    column = table[n["x"]]
    native = pd.api.types.is_numeric_dtype(column) or pd.api.types.is_datetime64_any_dtype(column)
    # numbers and dates keep their own scale (seaborn native_scale=True); groups stand at 0, 1, 2 ...
    kw = dict(data=table, x=n["x"], y=n["y"], **_hue(table, n), ax=ctx.ax, jitter=False, dodge=False,
              native_scale=native)
    if n["colour"]:
        kw["palette"] = palette_for(table, n["colour"], ctx.settings)
    else:
        kw["color"] = default_colour(ctx.settings, fixed)
    before = list(ctx.ax.collections)
    sns.stripplot(**kw)
    dashes, colours = [], []
    new = [c for c in ctx.ax.collections if c not in before]
    places = np.unique(np.concatenate([np.asarray(c.get_offsets(), dtype=float)[:, 0] for c in new])) if new else []
    if native and len(places) > 1:  # as so.Dash: width= is a share of the smallest step between x values
        width = width * float(np.diff(places).min())
    for collection in new:
        offsets = np.asarray(collection.get_offsets(), dtype=float)
        faces = collection.get_facecolors()
        for i, (cx, cy) in enumerate(offsets):
            dashes.append([(cx - width / 2, cy), (cx + width / 2, cy)])
            colours.append(faces[i % len(faces)] if len(faces) else default_colour(ctx.settings, fixed))
        collection.remove()
    lines = LineCollection(dashes, colors=colours, linewidths=2 if thickness is None else thickness,
                           alpha=None if transparency is None else opacity(transparency))
    ctx.ax.add_collection(lines)
    ctx.ax.autoscale_view()
    _remember(ctx, "dashes", table, n)


# draw_lines(empty_cells=) (matplotlib gallery batch 2): "leave out" joins the points on both sides of an empty value
# (seaborn drops the row), "break the line" leaves a gap there (matplotlib draws no line to a NaN)
LINE_EMPTY_CELLS = ("leave out", "break the line")


def check_smoothness(word, smoothness):
    """smoothness= of draw_density and draw_violins (missing-pieces names, item 6, approved by Manish 2026-11-30): a
    number above 0 that multiplies the usual bandwidth (seaborn bw_adjust=): bigger is smoother, as on the curve
    words; 1 is the usual curve (Scott's rule, seaborn's own)."""
    if smoothness is None:
        return None
    if (isinstance(smoothness, bool) or not isinstance(smoothness, (int, float, np.integer, np.floating))
            or not math.isfinite(smoothness) or smoothness <= 0):
        raise SimplydataError(f"smoothness= in .{word}() is a number above 0: 1 is the usual curve, 0.5 follows the "
                              f"values more closely and 2 is smoother (seaborn bw_adjust=), not {smoothness!r}.")
    return float(smoothness)


def say_smoothness(smoothness):
    print(f"Smoothness {smoothness:g}: the usual bandwidth (Scott's rule) times {smoothness:g}, so the curve is "
          f"{'smoother' if smoothness > 1 else 'closer to the values' if smoothness < 1 else 'the usual one'} "
          f"(seaborn bw_adjust={smoothness:g}).")


def check_dash_pattern(dashed):
    """dashed=[6, 2] (your own dashes: on, off ... in points) -> a tuple; other values are left as they are."""
    if isinstance(dashed, (bool, str)) or dashed is None or not is_listlike(dashed):
        return dashed
    pattern = list(dashed)
    if (len(pattern) < 2 or len(pattern) % 2 or any(isinstance(v, bool) or not isinstance(v, (int, float, np.integer,
                                                    np.floating)) or not v > 0 for v in pattern)):
        raise SimplydataError("dashed=[6, 2] is your own dash pattern: pairs of numbers bigger than 0, the length of "
                              f"a dash and of the gap after it (in line widths), not {dashed!r}.")
    return tuple(float(v) for v in pattern)


def _draw_lines(ctx, x, y, colour, show, error, dots, dashed, transparency=None, thickness=None,
                joined_by="straight lines", dotted=False, in_row_order=False, dots_every=None, colour_along=None,
                empty_cells="leave out", interval=None, units=None):
    if colour_along is not None:
        return _draw_line_coloured_along(ctx, x, y, show, colour_along, transparency, thickness, joined_by,
                                         in_row_order, dots or dots_every is not None, dots_every)
    columns = wide_columns(ctx.data, y)
    if columns is not None:  # y=["Jan", "Feb", "Mar"]: one line for each column (seaborn's wide table)
        long, group, values = _long_from_wide(ctx, x, columns)
        _draw_lines(long, x, values, group, show, error, dots, dashed, transparency, thickness, joined_by, dotted,
                    in_row_order, dots_every, colour_along, empty_cells)
        _wide_names(ctx, long, group, values)
        return
    if empty_cells == "break the line":
        return _draw_broken_lines(ctx, x, y, colour, show, dots, dashed, transparency, thickness, joined_by,
                                  dotted, dots_every)
    group, fixed = colour_role(ctx.data, colour)
    dash_column = dashed if isinstance(dashed, str) else None  # dashed="city": a dash pattern for each city
    table, n = _frame(ctx, measure=SHOW[show], size_role="y", x=x, y=y, colour=group, dashed=dash_column,
                      units=units)
    if joined_by not in ("straight lines", "steps"):
        # curves through the points: table/between.py, the engine of table.find_values_at()
        from .curves import draw_joined_lines, lines_colours

        colours = lines_colours(ctx, table, n["colour"], fixed)
        draw_joined_lines(ctx, table, n, SHOW[show], joined_by, dots, dashed,
                          None if transparency is None else opacity(transparency), thickness, colours)
        _remember(ctx, "lines", table, n, show=show, all_dots=dots and dots_every is None,
                  lines_by=[n["colour"]])
        return
    kw = dict(data=table, x=n["x"], y=n["y"], **_hue(table, n), ax=ctx.ax,
              estimator=SHOW[show], errorbar=check_error("draw_lines", error, show, interval))
    if n["units"]:  # one_line_for_each="subject": seaborn units=, every line as it is
        kw.update(units=n["units"], estimator=None, errorbar=None)
    by_number = _colour_by_number(ctx, table, n["colour"], "draw_lines")
    if by_number:  # many numbers (or chart.use_colour_scale): a colour scale with a colour bar (seaborn hue_norm=)
        cmap, norm, extend, _ = scales.scale_for(ctx, whole_column(table, n["colour"]), "draw_lines")
        kw.update(palette=cmap, hue_norm=norm)
        kw.pop("hue_order", None)
        if not n["dashed"]:
            kw["legend"] = False
    elif n["colour"]:
        kw["palette"] = palette_for(table, n["colour"], ctx.settings)
    else:
        kw["color"] = default_colour(ctx.settings, fixed)
    if dots or dots_every is not None:
        kw["marker"] = "o"
    if dots_every is not None:  # with_dots_every=10: a dot on every 10th point only (matplotlib markevery=)
        kw["markevery"] = dots_every
    if n["dashed"]:
        kw["style"] = n["dashed"]  # seaborn's style= with dashes=True: one dash pattern for each group
        if n["dashed"] == n["colour"] and "hue_order" in kw:
            kw["style_order"] = kw["hue_order"]
    elif isinstance(dashed, tuple):  # dashed=[6, 2]: your own dashes
        kw["linestyle"] = (0, dashed)
    elif dashed is True:
        kw["linestyle"] = "--"
    elif dotted:
        kw["linestyle"] = ":"
    elif n["colour"] and not by_number and cues.in_black_and_white(ctx):  # black and white: each group its dashes
        kw["style"] = n["colour"]
        if "hue_order" in kw:
            kw["style_order"] = kw["hue_order"]
    if transparency is not None:
        kw["alpha"] = opacity(transparency)
    if thickness is not None:
        kw["linewidth"] = thickness
    if joined_by == "steps":
        kw["drawstyle"] = "steps-post"  # each value stays until the next point, as R approx(f = 0)
    if in_row_order:  # seaborn so.Path: every row, joined in the order of the rows
        kw.update(sort=False, estimator=None, errorbar=None)
    sns.lineplot(**kw)
    if by_number:
        from matplotlib.cm import ScalarMappable

        _colour_bar(ctx, ScalarMappable(norm=norm, cmap=cmap), n["colour"], extend=extend)
    # lines_by: the columns that part the rows into lines, or None when every row is a point of its own
    _remember(ctx, "lines", table, n, show=show, all_dots=dots and dots_every is None,
              lines_by=None if in_row_order or n["units"] else [n["colour"], n["dashed"]])


# ---------------------------------------------------------------- wide tables: y= a list of columns
def wide_columns(data, value):
    """y=["Jan", "Feb", "Mar"] where every name is a column of the table: the list of columns (seaborn's wide
    table: one line or box for each column), else None."""
    if isinstance(value, (str, bytes)) or not isinstance(value, (list, tuple)) or not value:
        return None
    if not len(data.columns) or not all(isinstance(v, str) for v in value):
        return None
    if not all(v in data.columns for v in value):
        return None
    return list(value)


def _long_from_wide(ctx, x, columns):
    """The columns stacked into one column of values, with the column names beside them (pandas melt), as a new
    drawing context with the same panel; seaborn does the same with a wide table."""
    import dataclasses

    data = ctx.data
    taken = {x} if isinstance(x, str) else set()
    group, values = "column", "value"
    while group in taken:
        group += " name"
    while values in taken or values == group:
        values += "s"
    parts = []
    for column in columns:
        part = {x: data[x].to_numpy()} if isinstance(x, str) else {}
        part.update({values: data[column].to_numpy(), group: column})
        parts.append(pd.DataFrame(part))
    long = pd.concat(parts, ignore_index=True)
    whole = data.attrs.get("simplydata_whole_table")
    if whole is not None:  # one small chart: the columns are the groups, in the same order everywhere
        long.attrs["simplydata_whole_table"] = whole
    return dataclasses.replace(ctx, data=long), group, values


def _wide_names(ctx, long, group, values):
    """After a wide table is drawn: the legend shows the column names with no name above it, and the value axis
    has no name of its own (seaborn's wide-table look); the last layer is the one just drawn."""
    ctx.last = long.last
    ax = ctx.ax
    legend = ax.get_legend()
    if legend is not None and legend.get_title().get_text() == group:
        legend.set_title(None)
    for label, setter in ((ax.get_xlabel(), ax.set_xlabel), (ax.get_ylabel(), ax.set_ylabel)):
        if label in (group, values):
            setter("")


def _line_points(table, x, y, estimator, keep_empty=False):
    """One point for each x (by show=, as seaborn lineplot does), sorted by x when x holds numbers or dates. With
    keep_empty, an x whose values are all empty keeps an empty point, so the line breaks there."""
    points = table.groupby(x, sort=False, dropna=True)[y].agg(estimator)
    if keep_empty:
        empty = table[y].isna().groupby(table[x], sort=False).all()
        points = points.reindex(empty.index)
        points[empty.reindex(points.index).fillna(False).to_numpy(dtype=bool)] = np.nan
    if _ordered(table[x]):
        points = points.sort_index()
    return points


def _draw_line_coloured_along(ctx, x, y, show, along, transparency, thickness, joined_by, in_row_order, dots,
                              dots_every):
    """colour_changes_with="speed": one line whose colour follows a number column (matplotlib LineCollection with
    array= the colour of each piece, and the colour scale's map and norm), with a colour bar."""
    from matplotlib.collections import LineCollection

    table, n = _frame(ctx, measure=SHOW[show], size_role="y", x=x, y=y, along=along)
    keep = table[list(dict.fromkeys([n["x"], n["y"], n["along"]]))].dropna()  # the colour may be y itself
    if in_row_order:
        xs, ys, cs = keep[n["x"]], keep[n["y"]], keep[n["along"]]
    else:
        grouped = keep.groupby(n["x"], sort=False).agg({c: SHOW[show] for c in dict.fromkeys([n["y"], n["along"]])})
        if _ordered(keep[n["x"]]):
            grouped = grouped.sort_index()
        xs, ys, cs = pd.Series(grouped.index), grouped[n["y"]], grouped[n["along"]]
    ax = ctx.ax
    column = keep[n["x"]]
    if pd.api.types.is_numeric_dtype(column) and not pd.api.types.is_bool_dtype(column):
        px = np.asarray(list(xs), dtype=float)
    elif pd.api.types.is_datetime64_any_dtype(column):  # dates: matplotlib's day numbers, with a date axis
        from matplotlib import dates as mdates

        px = np.asarray(mdates.date2num(pd.to_datetime(list(xs))), dtype=float)
        ax.xaxis_date()
    else:  # groups: one place each, named on the axis
        px = np.arange(len(xs), dtype=float)
        ax.set_xticks(px, [str(v) for v in xs])
    py, pc = np.asarray(ys, dtype=float), np.asarray(cs, dtype=float)
    if len(px) < 2:
        raise SimplydataError(".draw_lines(colour_changes_with=...) needs at least 2 points to draw a line.")
    if joined_by == "steps":  # each value stays until the next point
        px, py, pc = np.repeat(px, 2)[1:], np.repeat(py, 2)[:-1], np.repeat(pc, 2)[:-1]
    points = np.column_stack([px, py])
    pieces = np.stack([points[:-1], points[1:]], axis=1)
    # each piece takes the colour of the average of its two ends
    middle = (pc[:-1] + pc[1:]) / 2
    cmap, norm, extend, _ = scales.scale_for(ctx, pc, "draw_lines")
    lines = LineCollection(pieces, cmap=cmap, norm=norm, linewidths=2 if thickness is None else thickness,
                           alpha=None if transparency is None else opacity(transparency))
    lines.set_array(middle)
    ax.add_collection(lines)
    ax.autoscale_view()
    if dots:
        every = slice(None) if dots_every is None else slice(None, None, dots_every)
        ax.scatter(px[every], py[every], c=pc[every], cmap=cmap, norm=norm, zorder=3, s=20)
    ax.set_xlabel(n["x"])
    ax.set_ylabel(n["y"])
    _colour_bar(ctx, lines, n["along"], **({"extend": extend} if extend != "neither" else {}))
    ctx.store["line_colours"] = middle
    _remember(ctx, "lines", table, n, show=show)


def _draw_broken_lines(ctx, x, y, colour, show, dots, dashed, transparency, thickness, joined_by, dotted,
                       dots_every):
    """empty_cells="break the line": each group's points (one for each x, by show=) drawn by matplotlib with the
    empty ones kept as NaN, so the line stops at an empty value and starts again after it."""
    group, fixed = colour_role(ctx.data, colour)
    table, n = _frame(ctx, measure=SHOW[show], size_role="y", x=x, y=y, colour=group)
    ax = ctx.ax
    style = "--" if dashed is True else (0, dashed) if isinstance(dashed, tuple) else ":" if dotted else "-"
    # the groups in the colours of draw_lines without empty_cells= (seaborn's order: numbers sorted)
    parts = ([(None, table)] if n["colour"] is None
             else [(g, table[table[n["colour"]] == g]) for g in _level_order(table, n["colour"])])
    for (name, rows), c in zip(parts, _group_colours(table, n["colour"], ctx, fixed)):
        points = _line_points(rows, n["x"], n["y"], SHOW[show], keep_empty=True)
        kw = dict(color=c, linestyle=style, linewidth=2 if thickness is None else thickness,
                  label=None if name is None else str(name))
        if transparency is not None:
            kw["alpha"] = opacity(transparency)
        if dots or dots_every is not None:
            kw["marker"] = "o"
            if dots_every is not None:
                kw["markevery"] = dots_every
        if joined_by == "steps":
            kw["drawstyle"] = "steps-post"
        ax.plot(list(points.index), points.to_numpy(dtype=float), **kw)
    if n["colour"]:
        ax.legend(title=n["colour"])
    ax.set_xlabel(n["x"])
    ax.set_ylabel(n["y"])
    _remember(ctx, "lines", table, n, show=show, all_dots=dots and dots_every is None,
              lines_by=[n["colour"]])


# ---------------------------------------------------------------- dots
def _oval_numbers(xs, ys):
    """The centre, the spreads and the Pearson correlation behind with_oval= (np.cov, as the matplotlib gallery's
    confidence_ellipse), or a plain error when they cannot make an oval."""
    xs, ys = np.asarray(xs, dtype=float), np.asarray(ys, dtype=float)
    if len(xs) < 3:
        raise ValueError("too few dots")
    cov = np.cov(xs, ys)
    if not (cov[0, 0] > 0 and cov[1, 1] > 0):
        raise ValueError("no spread")
    return float(np.mean(xs)), float(np.mean(ys)), cov


def _draw_ovals(ctx, table, n, share, fixed):
    """with_oval= of draw_dots (matplotlib gallery batch 4, "Plot a confidence ellipse of a two-dimensional
    dataset"): for each colour group the gallery's confidence_ellipse: an oval of radii sqrt(1 + r) and
    sqrt(1 - r) (r: Pearson's correlation, from np.cov), turned 45 degrees and stretched by n standard deviations
    of x and of y, n = sqrt(chi2.ppf(share, 2)), so that the oval holds that share of the dots if the two columns
    are normal (2.45 standard deviations for 95 %). matplotlib's own Affine2D turns the gallery's Ellipse into its
    outline in the chart's numbers, drawn as a PathPatch, so chart.get_numbers_drawn() reads the oval where it is."""
    import matplotlib.transforms as transforms
    from matplotlib.patches import Ellipse, PathPatch
    from scipy.stats import chi2

    how_far = math.sqrt(chi2.ppf(share, 2))
    col = n["colour"]
    if col is None:
        groups, colours = [(None, table)], [default_colour(ctx.settings, fixed)]
    else:
        levels = _level_order(table, col)
        groups = [(g, table[table[col] == g]) for g in levels]
        colours = palette_for(table, col, ctx.settings)
    ax = ctx.ax
    ovals = []
    for (name, rows), colour in zip(groups, colours):
        rows = rows.dropna(subset=[n["x"], n["y"]])
        try:
            mean_x, mean_y, cov = _oval_numbers(rows[n["x"]], rows[n["y"]])
        except ValueError:
            where = "" if name is None else f' of group "{name}"'
            raise SimplydataError(f"with_oval= needs at least 3 dots that spread along x and along y, but the dots"
                                  f"{where} do not. Leave out with_oval=, or that group.") from None
        pearson = cov[0, 1] / math.sqrt(cov[0, 0] * cov[1, 1])
        circle = Ellipse((0, 0), width=2 * math.sqrt(1 + pearson), height=2 * math.sqrt(max(1 - pearson, 0.0)))
        place = (transforms.Affine2D().rotate_deg(45)
                 .scale(math.sqrt(cov[0, 0]) * how_far, math.sqrt(cov[1, 1]) * how_far).translate(mean_x, mean_y))
        outline = (circle.get_patch_transform() + place).transform_path(circle.get_path())
        oval = PathPatch(outline, facecolor="none", edgecolor=colour, linewidth=1.5, zorder=3)
        ax.add_patch(oval)
        ovals.append(oval)
    ax.autoscale_view()  # the axes take in the ovals too (add_patch widened the data limits), so none is cut off
    ctx.store["ovals"] = ovals


def _draw_dots(ctx, x, y, colour, size, shape, transparency=None, hollow=False, oval=None, sizes_between=None):
    group, fixed = colour_role(ctx.data, colour)
    size_col = size if not isinstance(size, (int, float)) else None
    table, n = _frame(ctx, x=x, y=y, colour=group, size=size_col, shape=shape)
    kw = dict(data=table, x=n["x"], y=n["y"], **_hue(table, n), size=n["size"], style=n["shape"], ax=ctx.ax)
    by_number = _colour_by_number(ctx, table, n["colour"], "draw_dots")
    if by_number:
        # chart.use_colour_scale(...), or many numbers: a smooth colour scale with a colour bar, not one colour per
        # value (the scale of the whole table, so it means the same in every small chart)
        cmap, norm, extend, _ = scales.scale_for(ctx, whole_column(table, n["colour"]), "draw_dots")
        kw.update(palette=cmap, hue_norm=norm)
        kw.pop("hue_order", None)
        if n["size"] is None and n["shape"] is None:
            kw["legend"] = False
    elif n["colour"]:
        kw["palette"] = palette_for(table, n["colour"], ctx.settings)
    else:
        kw["color"] = default_colour(ctx.settings, fixed)
    if isinstance(size, (int, float)):
        kw["s"] = size ** 2
    if sizes_between is not None and n["size"] is not None:  # seaborn scatterplot(sizes=(15, 200))
        kw["sizes"] = tuple(sizes_between)
    if transparency is not None:
        kw["alpha"] = opacity(transparency)
    # shapes: use_shapes() and the style "black and white" (charts phase, batch 1)
    shaped = n["shape"] or (n["colour"] if not by_number else None)
    if shaped and (n["shape"] or ctx.settings.get("shapes") or cues.in_black_and_white(ctx)):
        if not n["shape"]:
            kw["style"] = shaped
            if "hue_order" in kw:
                kw["style_order"] = kw["hue_order"]
        kw["markers"] = cues.markers_for(ctx.settings, table[shaped].nunique()) or True
    elif ctx.settings.get("shapes"):
        kw["marker"] = cues.shape_codes(ctx.settings["shapes"])[0]
    before = list(ctx.ax.collections)
    sns.scatterplot(**kw)
    if hollow:
        cues.make_hollow(ctx.ax, before)
    if oval is not None:
        _draw_ovals(ctx, table, n, oval, fixed)
    if by_number:
        from matplotlib.cm import ScalarMappable

        _colour_bar(ctx, ScalarMappable(norm=norm, cmap=cmap), n["colour"], extend=extend)
    _remember(ctx, "dots", table, n)


# ---------------------------------------------------------------- shared helpers
def _seaborn_colours(kw, table, n, ctx, fixed):
    """Add palette= (groups) or color= (one colour) to a seaborn call."""
    if n.get("colour"):
        kw["palette"] = palette_for(table, n["colour"], ctx.settings)
    else:
        kw["color"] = default_colour(ctx.settings, fixed)
    return kw


def _groups(table, group):
    """[(name, rows)] in the order the groups first appear; [(None, table)] without groups."""
    if group is None:
        return [(None, table)]
    found = present_levels(table, group)  # one small chart: the whole table's order
    return [(g, table[table[group] == g]) for g in (found if found is not None else pd.unique(table[group].dropna()))]


def _group_colours(table, group, ctx, fixed):
    """The colours of _groups() (and of _level_order()), one for each group found in the table."""
    if group is None:
        return [default_colour(ctx.settings, fixed)]
    return palette_for(table, group, ctx.settings)


def _ordered(values):
    """Numbers and dates are sorted; words keep the order they appear in."""
    return pd.api.types.is_numeric_dtype(values) or pd.api.types.is_datetime64_any_dtype(values)


def _colour_by_number(ctx, table, group, word):
    """colour= a number column: a colour scale with a colour bar when chart.use_colour_scale(...) asks for one, or
    when the column holds more different numbers than there are colours for groups (seaborn gives hue= a number
    column a colour scale); then one colour per number would repeat colours and fill the legend. A few numbers
    (1, 2, 3) stay groups, one colour each."""
    from ._helpers import _note_once

    if group is None or not _is_number_column(table[group]):
        return False
    if scales.wanted(ctx.settings):
        return True
    base = list(ctx.settings.get("colours") or _style_palette(ctx.settings))
    distinct = len(dict.fromkeys(base))
    found = int(whole_column(table, group).nunique(dropna=True))
    if found <= distinct:
        return False
    _note_once(("colour scale for numbers", group),
               f'Note: colour="{group}" holds {found} different numbers, more than the {distinct} colours for groups, '
               f"so .{word}() colours them along a colour scale, with a colour bar (as seaborn does). "
               "chart.use_colour_scale(...) chooses the colours.")
    return True


def _style_palette(settings):
    from .._style import palette

    return palette(settings)


def _is_number_column(col):
    return pd.api.types.is_numeric_dtype(col) and not pd.api.types.is_bool_dtype(col)


def _check_numbers(data, word, **roles):
    """Columns that must hold numbers: say so on the user's line, not while drawing."""
    for role, value in roles.items():
        if isinstance(value, str) and value in data.columns and not _is_number_column(data[value]):
            from ..numbers._base import stop_if_too_big

            stop_if_too_big(value, data[value])
            raise SimplydataError(
                f'.{word}() needs numbers for {role}=, but column "{value}" holds words or other things.\n'
                "Pick a column with numbers in it."
            )


def check_pattern_colour(word, pattern_colour, hatched):
    """pattern_colour= (matplotlib gallery batch 3): a colour name, and only with hatched=True."""
    if pattern_colour is None:
        return None
    from matplotlib.colors import is_color_like

    if isinstance(pattern_colour, bool) or not isinstance(pattern_colour, str) or not is_color_like(pattern_colour):
        raise SimplydataError(f'pattern_colour= in .{word}() is the colour of the patterns, a colour name such as '
                              f'"white" or "#333333", not {pattern_colour!r}.')
    if hatched is not True:
        raise SimplydataError(f"pattern_colour= colours the patterns that hatched=True draws, so .{word}() needs "
                              f'hatched=True too, for example chart.{word}(..., hatched=True, pattern_colour="white").')
    return pattern_colour


def _colour_patterns(ax, before, colour):
    """pattern_colour=: every pattern drawn since `before`, and the legend's boxes with a pattern, in that colour
    (matplotlib Patch/Collection.set_hatchcolor, matplotlib 3.10 and later; normally black or white, whichever shows
    on the fill)."""
    if colour is None:
        return
    found = [a for a in list(ax.patches) + list(ax.collections)
             if a not in before and hasattr(a, "get_hatch") and a.get_hatch()]
    legend = ax.get_legend()
    if legend is not None:
        found += [h for h in getattr(legend, "legend_handles", []) if h is not None and hasattr(h, "get_hatch")
                  and h.get_hatch()]
    for artist in found:
        artist.set_hatchcolor(colour)


def _nice_number(v) -> str:
    """Numbers written on a heatmap: no 1.2e+02, just 123 or 12.3 or 0.123."""
    if v is None or pd.isna(v):
        return ""
    v = float(v)
    if v.is_integer() and abs(v) < 1e7:
        return str(int(v))
    if abs(v) < 0.001:  # three decimals would write 0.0004 as 0
        return f"{v:.3g}"
    digits = max(0, min(3, 2 - math.floor(math.log10(abs(v)))))
    text = f"{v:.{digits}f}"
    return text.rstrip("0").rstrip(".") if "." in text else text


@contextmanager
def _quiet():
    """Hide library notes about their own future changes; beginners cannot act on them."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", DeprecationWarning)
        warnings.simplefilter("ignore", PendingDeprecationWarning)
        yield


def _colour_bar(ctx, mappable, label=None, **kw):
    if ctx.settings.get("colour_bar_place"):  # put_colour_bar_at_bottom() ... (charts phase, batch 2)
        kw["location"] = ctx.settings["colour_bar_place"]
    bar = ctx.fig.colorbar(mappable, ax=ctx.ax, **kw)
    if label:
        bar.set_label(str(label))
    bar.simplydata_axes = ctx.ax  # the panel it belongs to (put_colour_bar_inside, with_one_colour_bar)
    ctx.store["colour_bar"] = bar
    return bar


def _to_grid(table, x, y, z, word, keep_holes=False):
    """x, y, z columns -> 2-D grids X, Y, Z.

    A full grid (every x with every y) is used as it is. Scattered points are joined into
    a 100 x 100 grid with straight-line (linear) interpolation from SciPy.
    Several values at the same x and y are averaged.
    """
    # keep_holes (draw_contour): a full grid whose places are all in the table, some with an empty height, keeps
    # those cells empty, so the contour map leaves a hole there (matplotlib contourf on a masked grid,
    # corner_mask=True) instead of a made-up height joined across them (matplotlib gallery batch 1, "Contour corner
    # mask"). draw_surface keeps joining the points around an empty height, as before.
    places = table[[x, y, z]].dropna(subset=[x, y])
    every = places.groupby([x, y], as_index=False)[z].mean()
    xs_all, ys_all = np.sort(every[x].unique()), np.sort(every[y].unique())
    if (keep_holes and len(xs_all) >= 2 and len(ys_all) >= 2 and len(xs_all) * len(ys_all) == len(every)
            and every[z].notna().sum() >= 3):
        wide = every.pivot(index=y, columns=x, values=z).loc[ys_all, xs_all]
        gx, gy = np.meshgrid(xs_all, ys_all)
        return gx, gy, wide.to_numpy(dtype=float)
    t = table[[x, y, z]].dropna()
    t = t.groupby([x, y], as_index=False)[z].mean()
    xs, ys = np.sort(t[x].unique()), np.sort(t[y].unique())
    if len(xs) < 2 or len(ys) < 2:
        raise SimplydataError(f".{word}() needs at least 2 different x values and 2 different y values.")
    if len(xs) * len(ys) == len(t):
        wide = t.pivot(index=y, columns=x, values=z).loc[ys, xs]
        gx, gy = np.meshgrid(xs, ys)
        return gx, gy, wide.to_numpy(dtype=float)
    from scipy.interpolate import griddata

    gx, gy = np.meshgrid(np.linspace(xs[0], xs[-1], 100), np.linspace(ys[0], ys[-1], 100))
    try:
        gz = griddata((t[x].to_numpy(float), t[y].to_numpy(float)), t[z].to_numpy(float),
                      (gx, gy), method="linear")
    except Exception:
        raise SimplydataError(
            f".{word}() could not join your points into a surface.\n"
            "It needs at least 3 points that do not all lie on one straight line."
        ) from None
    return gx, gy, gz


# ---------------------------------------------------------------- area
# draw_area (matplotlib gallery batch 2): stacked= piles around a middle line (matplotlib stackplot baseline="sym")
# or flowing around a wavy one (baseline="weighted_wiggle", a streamgraph), and joined_by= straight lines or steps
AREA_STACKS = {"around the middle": "sym", "stream": "weighted_wiggle"}
AREA_JOINS = ("straight lines", "steps")


def _draw_area(ctx, x, y, colour, stacked, transparency=None, thickness=None, hatched=False,
               joined_by="straight lines", down_to=None, pattern_colour=None):
    group, fixed = colour_role(ctx.data, colour)
    table, n = _frame(ctx, measure="mean", size_role="y", x=x, y=y, colour=group)
    ax = ctx.ax
    before = list(ax.collections)
    keys = [n["x"]] + ([n["colour"]] if n["colour"] else [])
    # several values at the same x are averaged (like .draw_lines())
    if stacked:
        _say_stacked_areas_averaged(table, n, stacked)
    mean = table.groupby(keys, sort=False)[n["y"]].mean()
    colours = _group_colours(table, n["colour"], ctx, fixed)
    if n["colour"]:
        wide = mean.unstack(n["colour"])
        wide = wide[[g for g, _ in _groups(table, n["colour"]) if g in wide.columns]]
    else:
        wide = mean.to_frame(n["y"])
    if _ordered(table[n["x"]]):
        wide = wide.sort_index()
    if stacked == "percent":  # each x makes 100 % (charts phase, batch 2)
        from .more_charts import as_percent_of_each_row

        wide = as_percent_of_each_row(wide, "draw_area")
    xs = list(wide.index)
    steps = joined_by == "steps"
    if stacked:
        baseline = AREA_STACKS.get(stacked, "zero") if isinstance(stacked, str) else "zero"
        from .._core import chart_note

        empty = int(wide.isna().sum().sum())
        if empty:
            chart_note("area empty", lambda count: f"Note: .draw_area(stacked=...): {count} place{'s' if count != 1 else ''} "
                       "where a group has no value counted as 0 in the stack.", empty)
        ax.stackplot(xs, *[wide[c].fillna(0).to_numpy(dtype=float) for c in wide.columns],
                     labels=[str(c) for c in wide.columns], colors=colours,
                     alpha=opacity(transparency, 0.85), linewidth=thickness, baseline=baseline)
    else:
        floor = 0.0 if down_to is None else down_to
        for c, col in zip(colours, wide.columns):
            ys = wide[col].to_numpy(dtype=float)
            # steps: each value stays until the next x (matplotlib fill_between(step="post"), as draw_lines draws
            # its steps); down_to= is the level the area is filled down to (stairs(baseline=))
            ax.fill_between(xs, ys, floor, alpha=opacity(transparency, 0.35), color=c, linewidth=0,
                            step="post" if steps else None)
            ax.plot(xs, ys, color=c, label=str(col) if n["colour"] else None, linewidth=thickness,
                    drawstyle="steps-post" if steps else "default")
    if n["colour"]:
        ax.legend(title=n["colour"])
    if hatched or cues.in_black_and_white(ctx):  # a pattern for each area (charts phase, batch 1)
        patterns = cues.hatch_collections(ax, before)
        if n["colour"] and stacked:
            cues._legend_patterns(ax, patterns)
        elif n["colour"]:
            cues.area_legend_with_patterns(ax, patterns, n["colour"])
        if hatched:
            _colour_patterns(ax, set(before), pattern_colour)
    ax.set_xlabel(n["x"])
    ax.set_ylabel(f'percent of total {n["y"]}' if stacked == "percent" else n["y"])
    ctx.store["area_table"] = wide  # the heights drawn, one column per group
    _remember(ctx, "area", table, n)


class _Normal(str):
    """A default that help shows as itself ("average") but that a word can tell from the same text given by hand."""


AVERAGE_BY_DEFAULT = _Normal("average")  # draw_bars(show=): "total" instead on stacked="percent" when not given


# ---------------------------------------------------------------- histogram
HISTOGRAM_SHOW = ("count", "percent", "density")
HISTOGRAM_DRAWN_AS = ("bars", "outline")  # drawn_as="outline" was steps=True (charts phase, batch 2)
HISTOGRAM_OUT_OF = ("all rows",)  # out_of= of draw_histogram (missing-pieces names, item 23): seaborn common_norm=True


def _width_edges(values, bin_width):
    """Bars exactly bin_width wide, from the smallest value up (seaborn's binwidth= rounds to a whole number of bins
    over the data range, so its bars are not exactly that wide)."""
    values = pd.to_numeric(values, errors="coerce").dropna()
    start = float(values.min()) if len(values) else 0.0
    stop = float(values.max()) if len(values) else 1.0
    count = max(1, math.ceil((stop - start) / bin_width - 1e-9))
    edges = start + bin_width * np.arange(count + 1)
    return edges if edges[-1] >= stop else np.append(edges, edges[-1] + bin_width)


def _draw_back_to_back(ctx, table, n, bins, bin_width, show, transparency, thickness, hatched, pattern_colour):
    """draw_histogram(back_to_back=True), the matplotlib gallery's bihistogram: the two groups of colour= counted in
    the same bins (np.histogram), the first group's bars upwards and the second group's downwards (Axes.bar with
    the heights below 0), the numbers on the y axis written without their minus sign."""
    from matplotlib.ticker import FuncFormatter

    ax = ctx.ax
    used = [n["x"]] + ([n["weights"]] if n["weights"] else [])
    rows = table.dropna(subset=used)
    values = pd.to_numeric(rows[n["x"]], errors="coerce").to_numpy(dtype=float)
    if bin_width is not None:
        edges = _width_edges(values, bin_width)
    else:  # the same edges for both groups, worked out on all the values (as seaborn's common_bins=True)
        edges = np.histogram_bin_edges(values, bins=10 if bins is None else bins)
    widths = np.diff(edges)
    levels = _level_order(rows, n["colour"])
    if len(levels) != 2:  # a panel of draw_one_chart_for_each_group_in(...) can hold fewer groups than the table
        raise SimplydataError(f'back_to_back=True needs two groups in colour="{n["colour"]}" with values in '
                              f'x="{n["x"]}" (one up, one down), but this chart has {len(levels)}'
                              + (f": {', '.join(map(str, levels))}" if levels else "") + ".")
    colours = palette_for(rows, n["colour"], ctx.settings)
    before = list(ax.containers)
    drawn_before = set(ax.patches) | set(ax.collections)
    parts = {}
    for name in levels:
        part = rows[rows[n["colour"]] == name]
        weights = None if n["weights"] is None else part[n["weights"]].to_numpy(dtype=float)
        parts[name] = np.histogram(part[n["x"]].to_numpy(dtype=float), bins=edges, weights=weights)[0].astype(float)
    whole = sum(counts.sum() for counts in parts.values())
    for sign, name, colour in zip((1, -1), levels, colours):
        counts = parts[name]
        total = counts.sum()
        if show == "percent":  # percent of the whole table: both groups together make 100 % (owner decision 2026-12-02)
            counts = counts / whole * 100 if whole else counts
        elif show == "density":  # each group's bars have an area of 1
            counts = counts / total / widths if total else counts
        ax.bar(edges[:-1], sign * counts, width=widths, align="edge", color=colour, label=str(name),
               alpha=opacity(transparency), linewidth=thickness)
    ax.axhline(0, color=matplotlib.rcParams["text.color"], linewidth=0.8)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _pos: f"{abs(v):g}"))
    ax.legend(title=n["colour"])
    if hatched:
        cues.hatch_bars(ax, before)
        _colour_patterns(ax, drawn_before, pattern_colour)
    elif cues.in_black_and_white(ctx):
        cues.patterns_by_colour(ax, drawn_before)
    ax.set_xlabel(n["x"])
    ax.set_ylabel(f"{show} ({levels[0]} up, {levels[1]} down)")
    _remember(ctx, "histogram", table, n)


def _draw_histogram(ctx, x, bins, colour, show="count", stacked=False, steps=False, cumulative=False,
                    bin_width=None, transparency=None, thickness=None, hatched=False, y=None, weights=None,
                    back_to_back=False, pattern_colour=None, side_by_side=False, out_of=None, sideways=False):
    if y is not None:  # a two-way histogram (charts phase, batch 2)
        from .more_charts import draw_histogram_2d

        return draw_histogram_2d(ctx, x, y, bins, colour, show, transparency)
    group, fixed = colour_role(ctx.data, colour)
    table, n = _frame(ctx, on_x="y" if sideways else "x", on_y="x" if sideways else "y", x=x, colour=group,
                      weights=weights)
    if isinstance(bins, (list, tuple)):  # NumPy counts only what lies between the edges
        values = pd.to_numeric(table[n["x"]], errors="coerce")
        outside = int(((values < bins[0]) | (values > bins[-1])).sum())
        if outside:
            from .._core import chart_note

            shares = {"percent": "; the percents are of the rows inside", "density": "; the bars are made from the rows "
                      "inside"}.get(show, "")
            chart_note(("outside", n["x"], bins[0], bins[-1]), lambda count: (
                f'Note: {count} row{"s" if count != 1 else ""} with "{n["x"]}" outside the edges of with_bins= '
                f"({bins[0]:g} to {bins[-1]:g}) {'are' if count != 1 else 'is'} not in this chart{shares}."), outside)
    if back_to_back:  # matplotlib gallery batch 4: the bihistogram
        return _draw_back_to_back(ctx, table, n, bins, bin_width, show, transparency, thickness, hatched,
                                  pattern_colour)
    kw = dict(data=table, **{"y" if sideways else "x": n["x"]}, **_hue(table, n), ax=ctx.ax, stat=show,
              cumulative=cumulative)  # sideways=True: seaborn histplot(y=...) lays the bars down
    if n["weights"] is not None:  # each row counts as many times as its weight (seaborn histplot weights=)
        kw["weights"] = n["weights"]
    if bin_width is not None:
        kw["bins"] = _width_edges(table[n["x"]], bin_width)
    else:
        kw["bins"] = 10 if bins is None else bins
    if n["colour"]:
        # show="percent": percent of the whole table, all groups together make 100 % (seaborn's default
        # common_norm=True; owner decision 2026-12-02); stacked: the stack adds up to all rows; show="density"
        # side by side or on top of each other: each group's bars have an area of 1, so groups of different size compare
        kw["multiple"] = "stack" if stacked else "dodge" if side_by_side else "layer"
        kw["common_norm"] = bool(stacked) or out_of == "all rows" or show == "percent"
    if steps:
        kw.update(element="step", fill=False)
    if transparency is not None:
        kw["alpha"] = opacity(transparency)
    if thickness is not None:
        kw["linewidth"] = thickness
    before = list(ctx.ax.containers)
    drawn_before = set(ctx.ax.patches) | set(ctx.ax.collections)
    sns.histplot(**_seaborn_colours(kw, table, n, ctx, fixed))
    if hatched and not steps:  # a pattern for each group (charts phase, batch 1)
        cues.hatch_bars(ctx.ax, before)
        _colour_patterns(ctx.ax, drawn_before, pattern_colour)
    elif cues.in_black_and_white(ctx) and not steps:
        cues.patterns_by_colour(ctx.ax, drawn_before)
    elif cues.in_black_and_white(ctx):
        cues.dashes_by_colour(ctx.ax, [])
    (ctx.ax.set_xlabel if sideways else ctx.ax.set_ylabel)(("cumulative " if cumulative else "") + show)
    _remember(ctx, "histogram", table, n, sideways=sideways)


# ---------------------------------------------------------------- boxes and violins
# inside= of draw_violins (matplotlib gallery batch 4): what is drawn inside each violin -> seaborn violinplot(inner=)
VIOLIN_INSIDE = {"box": "box", "quartile lines": "quart", "dots": "point", None: None}
INSIDE_BY_DEFAULT = _Normal("box")  # inside= not given: seaborn's own inner="box"


def _draw_boxes(ctx, x, y, colour, violins, transparency=None, thickness=None, split=False, box_options=None,
                inside=INSIDE_BY_DEFAULT, boxes_in_boxes=False, smoothness=None, sideways=False):
    columns = wide_columns(ctx.data, y)
    if columns is not None:  # y=["Jan", "Feb", "Mar"]: one box for each column (seaborn's wide table)
        long, group, values = _long_from_wide(ctx, x, columns)
        if x is None:  # the columns along x
            _draw_boxes(long, group, values, colour, violins, transparency, thickness, split, box_options, inside,
                        boxes_in_boxes, smoothness, sideways)
        else:  # the columns as colour groups beside each other
            _draw_boxes(long, x, values, group, violins, transparency, thickness, split, box_options, inside,
                        boxes_in_boxes, smoothness, sideways)
        _wide_names(ctx, long, group, values)
        return
    group, fixed = colour_role(ctx.data, colour)
    table, n = _frame(ctx, on_x="y" if sideways else "x", on_y="x" if sideways else "y", measure="median",
                      size_role=_number_role(ctx.data, x, y), x=x, y=y, colour=group)
    kw = dict(data=table, x=n["x"], y=n["y"], **_hue(table, n), ax=ctx.ax, saturation=1)
    if sideways:  # sideways=True lays the boxes down, as draw_bars: the groups along y (seaborn orient="h")
        kw.update(x=n["y"], y=n["x"], orient="h")
    # notched=, with_average_mark=, whiskers_reach= (matplotlib gallery batch 4): seaborn boxplot(notch=,
    # showmeans=, whis=), which hands them to matplotlib's boxplot_stats and Axes.bxp
    kw.update(box_options or {})
    if inside is not INSIDE_BY_DEFAULT:  # inside= of draw_violins: seaborn violinplot(inner=)
        kw["inner"] = VIOLIN_INSIDE[inside]
    if smoothness is not None:  # smoothness= of draw_violins: seaborn violinplot(bw_adjust=)
        kw["bw_adjust"] = smoothness
    _seaborn_colours(kw, table, n, ctx, fixed)
    if n["colour"] and n["colour"] not in (n["x"], n["y"]):
        kw["gap"] = 0.1  # a little space between the boxes of one group
    if thickness is not None:
        kw["linewidth"] = thickness
    ax = ctx.ax
    before = set(ax.patches) | set(ax.collections)
    if cues.in_black_and_white(ctx) and not violins and not boxes_in_boxes:  # a white median with a black rim
        from matplotlib import patheffects

        kw["medianprops"] = dict(color="white", linewidth=1.8,
                                 path_effects=[patheffects.withStroke(linewidth=3.6, foreground="black")])
    if violins:
        # cut=0: a violin stops at the smallest and largest value, so it never shows
        # values that are impossible (such as marks below 0)
        sns.violinplot(cut=0, **({"split": True} if split else {}), **kw)
    elif boxes_in_boxes:  # drawn_as="boxes in boxes" (real-chains names, 2026-11-30): seaborn boxenplot, its own
        # letter values (Hofmann, Wickham and Kafadar 2017), seaborn's defaults for how many boxes
        with _quiet():
            sns.boxenplot(**kw)
    else:
        with _quiet():
            sns.boxplot(**kw)
    faces_see_through([a for a in list(ax.patches) + list(ax.collections) if a not in before], transparency)
    if cues.in_black_and_white(ctx):  # each group its own pattern (charts phase, batch 1)
        cues.patterns_by_colour(ax, before)
    ctx.store["boxes_drawn"] = True  # dots drawn on top then get a colour that stands out
    _remember(ctx, "violins" if violins else "boxes", table, n, sideways=sideways)


def _draw_summary_boxes(ctx, x, median, middle_half, whisker_ends, colour, transparency=None, thickness=None):
    """draw_boxes(median=, middle_half=, whisker_ends=) (matplotlib gallery batch 4, "Separate calculation and
    plotting of boxplots"): one box per row, drawn from numbers already worked out with matplotlib Axes.bxp, at the
    places 0, 1, 2 ... of the groups of x (as seaborn puts boxes), 0.8 wide."""
    group, fixed = colour_role(ctx.data, colour)
    (low, high), (q1, q3) = whisker_ends, middle_half
    table, n = _frame(ctx, x=x, median=median, q1=q1, q3=q3, low=low, high=high, colour=group)
    ax = ctx.ax
    levels = _level_order(table, n["x"]) if n["x"] else [None]
    rows = [table[table[n["x"]] == g].iloc[0] if g is not None else table.iloc[0] for g in levels]
    stats = [{"label": "" if g is None else str(g), "med": float(r[n["median"]]), "q1": float(r[n["q1"]]),
              "q3": float(r[n["q3"]]), "whislo": float(r[n["low"]]), "whishi": float(r[n["high"]]), "fliers": []}
             for g, r in zip(levels, rows)]
    if n["colour"] is not None:  # colour= the x column: each box its own colour
        faces = palette_for(table, n["colour"], ctx.settings)
    else:
        faces = [default_colour(ctx.settings, fixed)] * len(stats)
    lines = {} if thickness is None else {"linewidth": thickness}
    drawn = ax.bxp(stats, positions=list(range(len(stats))), widths=0.8, patch_artist=True, showfliers=False,
                   boxprops=lines, whiskerprops=lines, capprops=lines, medianprops=lines)
    for box, face in zip(drawn["boxes"], faces):
        box.set_facecolor(face)
    faces_see_through(drawn["boxes"], transparency)
    if n["x"] is None:
        ax.set_xticks([])
    ax.set_xlabel(n["x"] or "")
    ctx.store["boxes_drawn"] = True
    _remember(ctx, "boxes", table, {"x": n["x"], "y": n["median"], "colour": n["colour"]})


VIOLIN_BAR_WIDTH = 0.8  # drawn_as="bars": the widest bar of all, as a share of the room for each group
VIOLIN_BINS = 10  # drawn_as="bars": the bins over the range of all the values (as draw_histogram's normal)


def _draw_violin_bars(ctx, x, y, colour, transparency=None, thickness=None, drawn_as="bars"):
    """draw_violins(drawn_as="bars") (matplotlib gallery batch 4, "Multiple histograms side by side"): for each
    group one histogram laid on its side (Axes.barh) and centred on the group's place, in the same 10 bins over the
    range of all the values; one scale for every group, so the widest bar of all is 0.8 wide."""
    group, fixed = colour_role(ctx.data, colour)
    table, n = _frame(ctx, x=x, y=y, colour=group)
    rows = table.dropna(subset=[n["y"]])
    values = rows[n["y"]].to_numpy(dtype=float)
    edges = np.histogram_bin_edges(values, bins=VIOLIN_BINS)
    heights = np.diff(edges)
    centres = edges[:-1] + heights / 2
    levels = _level_order(rows, n["x"]) if n["x"] else [None]
    counts = [np.histogram(rows[rows[n["x"]] == g][n["y"]].to_numpy(dtype=float) if g is not None else values,
                           bins=edges)[0].astype(float) for g in levels]
    biggest = max((c.max() for c in counts if len(c)), default=0.0) or 1.0
    if n["colour"] is not None:  # colour= the x column: each group its own colour
        faces = palette_for(rows, n["colour"], ctx.settings)
    else:
        faces = [default_colour(ctx.settings, fixed)] * len(levels)
    ax = ctx.ax
    for place, (count, face) in enumerate(zip(counts, faces)):
        widths = count / biggest * VIOLIN_BAR_WIDTH
        ax.barh(centres, widths, height=heights, left=place - widths / 2, color=face, alpha=opacity(transparency),
                linewidth=thickness)
    if n["x"] is not None:
        ax.set_xticks(range(len(levels)), labels=[str(g) for g in levels])
        ax.set_xlabel(n["x"])
    else:
        ax.set_xticks([])
    ax.set_ylabel(n["y"])
    ctx.store["boxes_drawn"] = True
    _remember(ctx, "violins", table, n)


# Dots drawn over boxes or violins: in the boxes' own colour they would be invisible
DOTS_OVER_BOXES = "#333333"


# ---------------------------------------------------------------- all dots
def _draw_all_dots(ctx, x, y, colour, transparency=None):
    group, fixed = colour_role(ctx.data, colour)
    table, n = _frame(ctx, measure="median", size_role=_number_role(ctx.data, x, y), x=x, y=y, colour=group)
    dodge = bool(n["colour"]) and n["colour"] not in (n["x"], n["y"])
    kw = dict(data=table, x=n["x"], y=n["y"], **_hue(table, n), ax=ctx.ax, dodge=dodge)
    _seaborn_colours(kw, table, n, ctx, fixed)
    if ctx.store.get("boxes_drawn"):
        # only the default changes: a colour given with colour= is kept
        if not n["colour"] and fixed is None:
            kw["color"] = DOTS_OVER_BOXES
        elif n["colour"]:
            kw.update(edgecolor=DOTS_OVER_BOXES, linewidth=0.6)  # group colours, with a dark rim
    keys = [k for k in (n["x"], n["y"]) if k is not None and not _is_number_column(table[k])]
    if dodge:
        keys.append(n["colour"])
    biggest = table.groupby(keys).size().max() if keys else len(table)
    if transparency is not None:
        kw["alpha"] = opacity(transparency)
    if biggest <= SWARM_LIMIT:
        sns.swarmplot(**kw)
    else:
        # seaborn spreads strip points with NumPy's shared random numbers; fix them so
        # the chart is the same every time, and put the user's random state back after
        state = np.random.get_state()
        np.random.seed(JITTER_SEED)
        try:
            sns.stripplot(**{"alpha": 0.6, **kw})
        finally:
            np.random.set_state(state)
    _remember(ctx, "all_dots", table, n)


# ---------------------------------------------------------------- density
def _draw_density(ctx, x, colour, transparency=None, thickness=None, y=None, filled=False, smoothness=None,
                  out_of=None):
    group, fixed = colour_role(ctx.data, colour)
    table, n = _frame(ctx, x=x, y=y, colour=group)
    # common_norm=False: each group's curve has area 1, so small groups are not squashed; out_of="all rows": the
    # curves of all groups together have area 1 (seaborn common_norm=True)
    kw = dict(data=table, x=n["x"], **_hue(table, n), ax=ctx.ax, common_norm=out_of == "all rows")
    if smoothness is not None:  # smoothness=0.25: seaborn kdeplot(bw_adjust=0.25)
        kw["bw_adjust"] = smoothness
    if filled:  # filled=True: seaborn kdeplot(fill=True)
        kw["fill"] = True
    # real-chains replay (row 834): a group whose values are all the same has no curve; seaborn's warning (with
    # its file path) is said in words instead
    flat = [str(g) for g, rows in _groups(table, n["colour"])
            if pd.to_numeric(rows[n["x"]], errors="coerce").dropna().nunique() < 2]
    kw["warn_singular"] = False
    if flat and n["colour"] is None:
        print(f'Note: "{n["x"]}" has one value only (or the same value every time), so no density curve can be drawn.')
    elif flat:
        shown = ", ".join(flat[:6]) + (" ..." if len(flat) > 6 else "")
        print(f"Note: {len(flat)} group{'s have' if len(flat) != 1 else ' has'} one value only (or the same value "
              f"every time), so no density curve can be drawn for {'them' if len(flat) != 1 else 'it'}: {shown}.")
    if n["y"] is not None:  # two-way density contours (charts phase, batch 2)
        kw["y"] = n["y"]
    if transparency is not None:
        kw["alpha"] = opacity(transparency)
    if thickness is not None:
        kw["linewidths" if n["y"] is not None else "linewidth"] = thickness
    before = list(ctx.ax.get_lines())
    sns.kdeplot(**_seaborn_colours(kw, table, n, ctx, fixed))
    if cues.in_black_and_white(ctx):  # each group its own dashes (charts phase, batch 1)
        cues.dashes_by_colour(ctx.ax, before)
    _remember(ctx, "density", table, n)


# ---------------------------------------------------------------- heatmap
def _heatmap_table(ctx, x, y, value, same_names=True):
    """The grid a heatmap draws. In the small charts of draw_one_chart_for_each_group_in, which share one set of names,
    every chart gets the rows and columns of the whole table (same_names=False: only those found in its own part)."""
    wide, label = _own_heatmap_table(ctx, x, y, value)
    whole = getattr(ctx.data, "attrs", {}).get(WHOLE_TABLE)
    split = ctx.settings.get("split") or {}
    if not same_names or whole is None or len(ctx.axes) < 2:
        return wide, label
    same_x, same_y = split.get("same_x", True), split.get("same_y", True)
    if value is None:  # the rows are the rows of the table: each small chart has other ones
        if same_y and not _same_rows_in_every_part(whole.data, split):
            raise SimplydataError(
                "Each small chart of this heatmap has rows of its own, so they cannot share one set of names along y.\n"
                "Give each chart its own names: add same_y=False to .draw_one_chart_for_each_group_in()."
            )
        return wide, label
    with contextlib.redirect_stdout(io.StringIO()):  # its notes are about the whole table and were printed already
        full, _ = _own_heatmap_table(dataclasses.replace(ctx, data=whole.data, store=dict(ctx.store)), x, y, value)
    if same_y:
        wide = wide.reindex(index=full.index)
    if same_x:
        wide = wide.reindex(columns=full.columns)
    return wide, label


def _same_rows_in_every_part(data, split):
    """Whether a heatmap of all the columns has the same row names, in the same order, in every small chart."""
    by = [c for c in (split.get("by"), split.get("row"), split.get("column")) if isinstance(c, str)]
    words = [c for c in data.columns if not _is_number_column(data[c]) and not pd.api.types.is_bool_dtype(data[c])
             and not pd.api.types.is_datetime64_any_dtype(data[c])]
    names = data[words[0]].astype(str) if words else pd.Series(data.index.astype(str), index=data.index)
    parts = [list(names.loc[rows.index]) for _, rows in data.groupby(by, sort=False, observed=True)]
    return all(part == parts[0] for part in parts)


def _own_heatmap_table(ctx, x, y, value):
    data = ctx.data
    if value is not None and y is None:  # one strip (a barcode; matplotlib gallery batch 1): one row of cells
        table, n = _frame(ctx, measure="mean", size_role="value", x=x, value=value)
        strip = table.groupby(n["x"], sort=False)[n["value"]].mean()
        if _ordered(table[n["x"]]):
            strip = strip.sort_index()
        wide = strip.to_frame("").T
        wide.columns.name = n["x"]
        return wide, n["value"]
    if value is not None:
        table, n = _frame(ctx, measure="mean", size_role="value", x=x, y=y, value=value)
        wide = table.pivot_table(index=n["y"], columns=n["x"], values=n["value"],
                                 aggfunc="mean", sort=False)
        # the rows were put in the order of x first; an order of y's own (order_y, a category, the calendar) comes
        # from y alone, or empty squares would change it
        by_y = _apply_order(dataclasses.replace(ctx, store=dict(ctx.store)), table,
                            {"y": n["y"], "value": n["value"]}, "mean")
        if by_y is not table:
            found = set(wide.index)
            wide = wide.reindex(index=[v for v in pd.unique(by_y[n["y"]].dropna()) if v in found])
            wide.index.name = n["y"]
        if _ordered(table[n["y"]]):
            wide = wide.sort_index(axis=0)
        if _ordered(table[n["x"]]):
            wide = wide.sort_index(axis=1)
        return wide, n["value"]
    numbers = [c for c in data.columns if _is_number_column(data[c])]
    words = [c for c in data.columns
             if c not in numbers and not pd.api.types.is_bool_dtype(data[c])
             and not pd.api.types.is_datetime64_any_dtype(data[c])]
    wide = data[numbers]
    if words:
        wide = wide.set_axis(data[words[0]].astype(str), axis=0)
        wide.index.name = words[0]
    return wide, None


# memory batch 2: draw_heatmap(cluster=True) builds a tree of the rows and one of the columns (SciPy linkage: the
# distances and their working copy, 16.1 bytes a pair measured), and with_numbers=True makes one text for each square
# (about 9,000 to 11,000 bytes each when drawn, measured at 400 and 1,600 squares); both checked before they start
HEATMAP_TREE_BYTES_PER_PAIR = 24
HEATMAP_NUMBER_BYTES = 12_000


def _cluster_order(values, what="rows"):
    from scipy.cluster import hierarchy

    n = len(values)
    need_memory("draw_heatmap", pair_bytes(n, bytes_per_pair=HEATMAP_TREE_BYTES_PER_PAIR),
                f"the cluster tree of the {n:,} {what} (cluster=True; {pairs(n):,} pairs, SciPy linkage)",
                f"Use cluster=False, or {keep_fewer(HEATMAP_TREE_BYTES_PER_PAIR)}.")
    # the same choices as seaborn's clustermap: average linkage, straight-line distance
    tree = hierarchy.linkage(values, method="average", metric="euclidean")
    return tree, hierarchy.leaves_list(tree)


def _draw_tree(ax, tree, orientation, n_leaves):
    from scipy.cluster import hierarchy

    hierarchy.dendrogram(tree, ax=ax, orientation=orientation, no_labels=True,
                         link_color_func=lambda _: "#444444")
    if orientation == "left":
        ax.set_ylim(10 * n_leaves, 0)  # the first heatmap row is at the top
    else:
        ax.set_xlim(0, 10 * n_leaves)
    ax.set_axis_off()


def _second_grid(ctx, x, y, column, wide):
    """Another column (transparency="certainty") as a grid with the same rows and columns as the heatmap."""
    table, n = frame_for(ctx.data, x=x, y=y, other=column)
    if y is None:
        grid = table.groupby(n["x"], sort=False)[n["other"]].mean().to_frame("").T
    else:
        grid = table.pivot_table(index=n["y"], columns=n["x"], values=n["other"], aggfunc="mean", sort=False)
    return grid.reindex(index=wide.index, columns=wide.columns).to_numpy(dtype=float)


# light_from= (matplotlib gallery batch 1): where the light comes from, as a compass angle (matplotlib LightSource
# azdeg: clockwise from the top of the picture), and how high it stands (altdeg)
LIGHT_PLACES = {"top": 0.0, "top right": 45.0, "right": 90.0, "bottom right": 135.0, "bottom": 180.0,
                "bottom left": 225.0, "left": 270.0, "top left": 315.0}
LIGHT_HEIGHT = 45.0


def _scalar_mappable(norm, cmap):
    from matplotlib.cm import ScalarMappable

    return ScalarMappable(norm=norm, cmap=cmap)


def check_light(word, light_from):
    """light_from= -> the compass angle of the light (None when not asked)."""
    if light_from is None or light_from is False:
        return None
    if light_from is True:
        return LIGHT_PLACES["top left"]
    if isinstance(light_from, str):
        key = " ".join(light_from.strip().lower().split())
        if key in LIGHT_PLACES:
            return LIGHT_PLACES[key]
        raise choice_error(word, "light_from", light_from, list(LIGHT_PLACES))
    if isinstance(light_from, (int, float, np.integer, np.floating)) and math.isfinite(light_from):
        return float(light_from) % 360.0
    raise SimplydataError(f'light_from= in .{word}() is where the light comes from: "top left" (normal for maps), '
                          f'"top", "left" ..., or a compass angle in degrees, not {light_from!r}.')


def lit_colours(values, cmap, norm, angle, word, flip_rows=False):
    """Hill shading: the colours of the scale, made lighter on slopes facing the light and darker on the others
    (matplotlib LightSource(azdeg=angle, altdeg=45).shade(..., blend_mode="overlay"))."""
    from matplotlib.colors import LightSource

    values = np.asarray(values, dtype=float)
    if not np.isfinite(values).all():
        raise SimplydataError(f".{word}(light_from=...) needs every cell filled: light and shadow come from the slope "
                              "between neighbouring cells. Fill or remove the empty cells first.")
    light = LightSource(azdeg=angle, altdeg=LIGHT_HEIGHT)
    if flip_rows:  # LightSource takes the first row as the top of the picture
        return light.shade(values[::-1], cmap=cmap, norm=norm, blend_mode="overlay")[::-1]
    return light.shade(values, cmap=cmap, norm=norm, blend_mode="overlay")


SMOOTHINGS = ("bilinear", "bicubic", "spline16", "spline36", "hanning", "hamming", "hermite", "kaiser", "quadric",
              "catrom", "gaussian", "bessel", "mitchell", "sinc", "lanczos", "blackman")


def check_smoothed(smoothed):
    """smoothed=True (matplotlib's "bilinear") or the name of one of matplotlib's smoothings; None when not asked."""
    if smoothed is False or smoothed is None:
        return None
    if smoothed is True:
        return "bilinear"
    if isinstance(smoothed, str) and smoothed.strip().lower() in SMOOTHINGS:
        return smoothed.strip().lower()
    raise choice_error("draw_heatmap", "smoothed", smoothed, [True, False, *SMOOTHINGS])


def _draw_heatmap(ctx, x, y, value, numbers, cluster, transparency=None, smoothed=None, true_spacing=False,
                  non_zero=False, height_lines=False, light=None):
    split = ctx.settings.get("split") or {}
    if cluster and len(ctx.axes) > 1 and WHOLE_TABLE in getattr(ctx.data, "attrs", {}) \
            and (split.get("same_x", True) or split.get("same_y", True)):
        raise SimplydataError(
            "cluster=True puts the rows and columns of each small chart in an order of its own, so the charts cannot "
            "share one set of names.\n"
            "Give each chart its own names: add same_x=False, same_y=False to .draw_one_chart_for_each_group_in()."
        )
    wide, label = _heatmap_table(ctx, x, y, value, same_names=not true_spacing)
    if wide.empty:
        raise SimplydataError(".draw_heatmap() found no numbers to draw.")
    ax = ctx.ax
    see_through = None  # transparency="a column": how see-through each cell is (worked out once the order is known)
    see_through_column = transparency if isinstance(transparency, str) else None
    if see_through_column is not None:
        transparency = None
        see_through = _second_grid(ctx, x, y, see_through_column, wide)
    if numbers:  # before every way of drawing: with_true_spacing= writes one text for each square too
        cells = int(wide.shape[0]) * int(wide.shape[1])
        need_memory("draw_heatmap", HEATMAP_NUMBER_BYTES * cells,
                    f"a number in each of the {cells:,} squares (with_numbers=True; one text each)",
                    "Leave out with_numbers=True: the colours show the numbers, and the table itself has them.")
    if non_zero:
        return _draw_non_zero(ctx, wide)
    if true_spacing:
        return _draw_true_spacing(ctx, wide, label, x, y, numbers, transparency, see_through, height_lines, light)
    trees = None
    if cluster:
        if wide.isna().any().any():
            raise SimplydataError(
                "cluster=True cannot sort rows and columns that have empty cells.\n"
                "Fill or remove the empty cells first, or use cluster=False."
            )
        if wide.shape[0] < 2 or wide.shape[1] < 2:
            raise SimplydataError("cluster=True needs at least 2 rows and 2 columns.")
        values = wide.to_numpy(dtype=float)
        row_tree, row_order = _cluster_order(values, "rows")
        col_tree, col_order = _cluster_order(values.T, "columns")
        wide = wide.iloc[row_order, col_order]
        trees = (row_tree, col_tree)
        if see_through is not None:
            see_through = see_through[np.ix_(row_order, col_order)]
    lo, hi = np.nanmin(wide.to_numpy(dtype=float)), np.nanmax(wide.to_numpy(dtype=float))
    kw = dict(ax=ax, cbar=False, cmap=cues.colour_map(ctx))
    extend = "neither"
    if scales.wanted(ctx.settings):  # chart.use_colour_scale(...)
        cmap, norm, extend, _ = scales.scale_for(ctx, wide.to_numpy(dtype=float), "draw_heatmap",
                                                 diverge_at_zero=True)
        kw.update(cmap=cmap, norm=norm)
    elif lo < 0 < hi and cues.in_black_and_white(ctx):
        cues.no_middle_in_grey("draw_heatmap")
    elif lo < 0 < hi:  # values on both sides of 0: 0 is white, below is blue, above is red
        kw.update(cmap="RdBu_r", center=0)
    if transparency is not None:
        kw["alpha"] = opacity(transparency)
    if numbers:
        kw.update(annot=wide.map(_nice_number).to_numpy(), fmt="")
    before = list(ax.collections)
    with _quiet():
        sns.heatmap(wide, **kw)
    mesh = [c for c in ax.collections if c not in before][0]
    if kw.get("center") == 0:
        # seaborn's center=0 cuts its own piece of the two-sided map for this chart's range; with_one_colour_bar=
        # puts the whole map back, centred on 0, so one colour is one number on every chart (layout.share_one_scale)
        mesh.simplydata_centred_map = kw["cmap"]
    ax.grid(False)
    ax.tick_params(axis="y", rotation=0)
    if y is None and value is not None:  # one strip: no names along y
        ax.set_yticks([])
        ax.set_ylabel("")
    values = wide.to_numpy(dtype=float)
    n_rows, n_cols = wide.shape
    if see_through is not None:  # transparency="a column": 0 is solid, 1 is gone (matplotlib alpha = 1 - it)
        alpha = 1.0 - np.clip(np.nan_to_num(see_through, nan=0.0), 0.0, 1.0)
        mesh.set_alpha(alpha)
    if smoothed is not None or light is not None:
        # the cells as a picture: smoothed (imshow interpolation=) and/or lit from one side (LightSource.shade);
        # the cells of the mesh stay for the colour bar and the numbers, but are not shown
        picture = values
        if light is not None:
            picture = lit_colours(values, mesh.cmap, mesh.norm, light, "draw_heatmap")
        image = ax.imshow(picture, cmap=mesh.cmap, norm=mesh.norm if light is None else None,
                          interpolation=smoothed or "nearest", extent=(0, n_cols, n_rows, 0), aspect="auto",
                          zorder=mesh.get_zorder())
        if see_through is not None and light is None:
            image.set_alpha(alpha)
        elif transparency is not None:
            image.set_alpha(opacity(transparency))
        mesh.set_visible(False)
        if light is not None:  # the picture's colours are fixed: a shared colour bar could not change them
            mesh.simplydata_lit = True
        ax.set_xlim(0, n_cols)
        ax.set_ylim(n_rows, 0)
    if height_lines:  # lines of equal height over the cells (matplotlib contour on the cell centres)
        draw_height_lines_flat(ctx, np.arange(n_cols) + 0.5, np.arange(n_rows) + 0.5, values, mesh)
    if trees:
        ax.yaxis.tick_right()  # the row tree takes the left side
        ax.yaxis.set_label_position("right")
        _draw_tree(ax.inset_axes([-0.22, 0, 0.2, 1]), trees[0], "left", n_rows)
        _draw_tree(ax.inset_axes([0, 1.02, 1, 0.2]), trees[1], "top", n_cols)
    _colour_bar(ctx, mesh, label, **({"extend": extend} if extend != "neither" else {}))
    ctx.store["heatmap_table"] = wide  # the numbers drawn, in the order drawn
    ctx.last = dict(kind="heatmap", table=wide, x=None, y=None, colour=None)


def draw_height_lines_flat(ctx, xs, ys, values, mappable):
    """with_height_lines=True on draw_heatmap: lines of equal height over the cells, in the colour of the text,
    at the colour scale's steps when it has them (matplotlib contour)."""
    from matplotlib import rcParams

    norm = mappable.norm
    levels = getattr(norm, "boundaries", None)
    kw = dict(levels=levels) if levels is not None else dict(levels=8)
    grid = np.ma.masked_invalid(np.asarray(values, dtype=float))
    if grid.count() < 4 or grid.shape[0] < 2 or grid.shape[1] < 2:
        raise SimplydataError(".draw_heatmap(with_height_lines=True) needs at least 2 rows and 2 columns of numbers.")
    lines = ctx.ax.contour(xs, ys, grid, colors=rcParams["text.color"], linewidths=0.8, **kw)
    ctx.store["height_lines"] = lines
    return lines


def _draw_non_zero(ctx, wide):
    """only_non_zero=True: the cells that are not zero in one colour, the rest left blank (matplotlib Axes.spy
    with precision=0); empty cells count as zero. No colour bar: there are only two kinds of cell."""
    from matplotlib.colors import ListedColormap

    values = wide.to_numpy(dtype=float)
    filled = np.where(np.isfinite(values) & (values != 0), 1.0, 0.0)
    shown = pd.DataFrame(filled, index=wide.index, columns=wide.columns)
    colour = default_colour(ctx.settings, None)
    with _quiet():
        sns.heatmap(shown, ax=ctx.ax, cbar=False, vmin=0, vmax=1,
                    cmap=ListedColormap([matplotlib.rcParams["axes.facecolor"], colour]))
    ctx.ax.grid(False)
    ctx.ax.tick_params(axis="y", rotation=0)
    ctx.store["heatmap_table"] = wide
    ctx.store["non_zero_cells"] = int(filled.sum())
    ctx.last = dict(kind="heatmap", table=wide, x=None, y=None, colour=None)


def _draw_true_spacing(ctx, wide, label, x, y, numbers, transparency, see_through, height_lines, light):
    """with_true_spacing=True: each cell at its own x and y, so unevenly spaced numbers keep their distances
    (matplotlib pcolormesh(shading="nearest"): the cell edges lie halfway between neighbouring centres)."""
    ax = ctx.ax
    xs = np.asarray(wide.columns, dtype=float)
    ys = np.asarray(wide.index, dtype=float)
    values = wide.to_numpy(dtype=float)
    if len(xs) < 2 or len(ys) < 2:
        raise SimplydataError(".draw_heatmap(with_true_spacing=True) needs at least 2 different x values and 2 "
                              "different y values.")
    kw = dict(cmap=cues.colour_map(ctx))
    extend = "neither"
    lo, hi = np.nanmin(values), np.nanmax(values)
    if scales.wanted(ctx.settings):
        cmap, norm, extend, _ = scales.scale_for(ctx, values, "draw_heatmap", diverge_at_zero=True)
        kw = dict(cmap=cmap, norm=norm)
    elif lo < 0 < hi and not cues.in_black_and_white(ctx):
        half = max(-lo, hi)
        kw = dict(cmap="RdBu_r", vmin=-half, vmax=half)
    mesh = ax.pcolormesh(xs, ys, np.ma.masked_invalid(values), shading="nearest", **kw)
    if transparency is not None:
        mesh.set_alpha(opacity(transparency))
    if see_through is not None:
        mesh.set_alpha(1.0 - np.clip(np.nan_to_num(see_through, nan=0.0), 0.0, 1.0))
    if light is not None:
        rgb = lit_colours(values, mesh.cmap, mesh.norm, light, "draw_heatmap", flip_rows=True)
        mesh.set_facecolor(rgb.reshape(-1, rgb.shape[-1]))
        mesh.set_array(None)
        mappable = _scalar_mappable(norm=mesh.norm, cmap=mesh.cmap)
        mappable.simplydata_lit = True  # the faces' colours are fixed: a shared colour bar could not change them
    else:
        mappable = mesh
    if numbers:
        for i, yv in enumerate(ys):
            for j, xv in enumerate(xs):
                if np.isfinite(values[i, j]):
                    ax.text(xv, yv, _nice_number(values[i, j]), ha="center", va="center",
                            fontsize=matplotlib.rcParams["font.size"] * 0.8)
    if height_lines:
        draw_height_lines_flat(ctx, xs, ys, values, mappable)
    ax.grid(False)
    ax.set_xlabel(str(x))
    ax.set_ylabel(str(y))
    _colour_bar(ctx, mappable, label, **({"extend": extend} if extend != "neither" else {}))
    ctx.store["heatmap_table"] = wide
    ctx.last = dict(kind="heatmap", table=wide, x=None, y=None, colour=None)


# ---------------------------------------------------------------- pie
def _pie_sizes(table, labels, values, word="draw_pie"):
    """The size of each slice: the rows of each label counted, or its values added up; in the order the labels
    first appear."""
    if values is None:
        sizes = table[labels].value_counts(sort=False, dropna=True)
        sizes = sizes.reindex(pd.unique(table[labels].dropna()))
    else:
        sizes = table.groupby(labels, sort=False)[values].sum()
    if (sizes < 0).any():
        raise SimplydataError(f".{word}() cannot show values below 0. A slice cannot be smaller than nothing.")
    if sizes.sum() == 0:
        raise SimplydataError(f".{word}() needs at least one value bigger than 0.")
    return sizes


def _slice_looks(ctx, ax, before, transparency, hatched, pattern_colour):
    """See-through, patterns and black edges of the slices drawn since `before`."""
    new = [p for p in ax.patches if p not in before]
    faces_see_through(new, transparency)
    if hatched or cues.in_black_and_white(ctx):  # a pattern for each slice (charts phase, batch 1)
        cues.hatch_slices(new)
    if hatched:
        _colour_patterns(ax, before, pattern_colour)
    if cues.in_black_and_white(ctx):
        for p in new:
            p.set_edgecolor("black")


# the bar beside the pie of draw_pie(break_down=, by=), in the pie's own numbers (the pie: radius 1 round 0, 0)
BREAK_DOWN_BAR = (1.6, 0.3)  # where the bar's left side is, and how wide it is
BREAK_DOWN_EXPLODE = 0.1  # the slice that is broken down stands out by this share of the radius (as the gallery)


def _draw_break_down(ctx, table, n, sizes, wedges, colours, break_down):
    """draw_pie(break_down=, by=) (matplotlib gallery batch 4, "Bar of pie"): the slice is broken down into a bar
    beside the pie, one piece per group of by=, as shares of the slice, joined to the slice by two lines."""
    ax = ctx.ax
    names = [str(i) for i in sizes.index]
    k = names.index(str(break_down))
    rows = table[table[n["labels"]].astype(str) == str(break_down)].dropna(subset=[n["by"]])
    if n["values"] is None:
        parts = rows.groupby(n["by"], sort=False).size()
    else:
        parts = rows.groupby(n["by"], sort=False)[n["values"]].sum()
    parts = parts.reindex([g for g in _level_order(rows, n["by"]) if g in parts.index])
    shares = parts / parts.sum()
    left, width = BREAK_DOWN_BAR
    top, colour = 1.0, colours[k]
    many = len(shares)
    pieces = []
    for j, (name, share) in enumerate(shares.items()):
        height = 2 * float(share)  # the bar is 2 high (the pie's diameter): the whole slice
        top -= height
        see = 0.9 - 0.6 * j / (many - 1) if many > 1 else 0.9  # the first group darkest, the last lightest
        piece = ax.bar(left + width / 2, height, width, bottom=top, color=colour, alpha=see, label=str(name),
                       edgecolor="white", linewidth=1)
        ax.bar_label(piece, labels=[f"{share:.0%}"], label_type="center")
        pieces.append(piece.patches[0])
    by_name = n["by"]
    ax.text(left + width / 2, 1.08, f"{break_down}, by {by_name}", ha="center", va="bottom")
    wedge = wedges[k]
    (cx, cy), r = wedge.center, wedge.r
    ink = matplotlib.rcParams["text.color"]
    for theta, corner in ((wedge.theta2, 1.0), (wedge.theta1, -1.0)):
        edge = (cx + r * math.cos(math.radians(theta)), cy + r * math.sin(math.radians(theta)))
        ax.plot([edge[0], left], [edge[1], corner], color=ink, linewidth=1)
    ax.legend(pieces, [str(g) for g in shares.index], title=by_name, loc="center left", bbox_to_anchor=(1.0, 0.5))
    ax.set_xlim(-1.3, left + width + 0.4)
    ax.set_ylim(-1.3, 1.3)
    ax.set_aspect("equal")
    ctx.store["break_down"] = shares


def _names_with_lines(ax, wedges, names):
    """draw_pie(with_lines_to_names=True) (matplotlib gallery batch 4, "Labeling pie charts"): each name outside the
    pie, at 1.35 to the side and 1.4 times the height of its slice's middle, with a leader line to that middle
    (annotate, arrowstyle "-", connectionstyle "angle")."""
    ink = matplotlib.rcParams["text.color"]
    for wedge, name in zip(wedges, names):
        middle = (wedge.theta2 - wedge.theta1) / 2.0 + wedge.theta1
        x, y = math.cos(math.radians(middle)), math.sin(math.radians(middle))
        side = 1 if x >= 0 else -1
        (cx, cy), r = wedge.center, wedge.r
        ax.annotate(name, xy=(cx + r * x, cy + r * y), xytext=(1.35 * side, 1.4 * y),
                    ha="left" if side == 1 else "right", va="center",
                    arrowprops=dict(arrowstyle="-", color=ink, linewidth=0.8,
                                    connectionstyle=f"angle,angleA=0,angleB={middle}"))


NESTED_OUTER = 0.3  # grouped_by=: the outer ring is this wide; the inner ring reaches out to 1 - this


def _lighter(colour, share):
    """A colour mixed with white (share 0: the colour itself, 1: white)."""
    from matplotlib.colors import to_rgb

    return tuple((1 - share) * c + share for c in to_rgb(colour))


def _draw_nested_pie(ctx, labels, values, grouped_by, transparency, hatched, hole, pattern_colour, shadow=False):
    """draw_pie(grouped_by=) (matplotlib gallery batch 4, "Nested pie charts"): two pies of radius 0.7 and 1 with
    rings (wedgeprops width=): the inner one the totals of each larger group, the outer one each label of the group,
    beside its group, in lighter shades of the group's colour."""
    table, n = _frame(ctx, on_x=None, on_y=None, colour=grouped_by, labels=labels, values=values,
                      grouped=grouped_by)
    rows = table.dropna(subset=[n["labels"], n["grouped"]])
    levels = _level_order(rows, n["grouped"])
    group_colours = palette_for(rows, n["grouped"], ctx.settings)
    outer, outer_names, outer_colours, inner = [], [], [], []
    for g, colour in zip(levels, group_colours):
        mine = rows[rows[n["grouped"]] == g]
        part = (mine[n["labels"]].value_counts(sort=False).reindex(pd.unique(mine[n["labels"]]))
                if n["values"] is None else mine.groupby(n["labels"], sort=False)[n["values"]].sum())
        if (part < 0).any():
            raise SimplydataError(".draw_pie() cannot show values below 0. A slice cannot be smaller than nothing.")
        inner.append(float(part.sum()))
        many = len(part)
        for j, (name, size) in enumerate(part.items()):
            outer.append(float(size))
            outer_names.append(str(name))
            outer_colours.append(_lighter(colour, 0.2 + 0.5 * j / (many - 1) if many > 1 else 0.2))
    if sum(inner) == 0:
        raise SimplydataError(".draw_pie() needs at least one value bigger than 0.")
    ax = ctx.ax
    before = set(ax.patches)
    edge = dict(edgecolor="white", linewidth=1.5)
    middle = 1 - NESTED_OUTER
    inner_ring = {} if hole is None else {"width": middle - hole}
    inside = (middle + (0 if hole is None else hole)) / 2  # the group names sit in the middle of the inner ring
    _, group_texts = ax.pie(inner, radius=middle, labels=[str(g) for g in levels], colors=group_colours,
                            labeldistance=inside / middle, startangle=90, counterclock=False, shadow=shadow,
                            wedgeprops=dict(**edge, **inner_ring))
    for text in group_texts:
        text.set_horizontalalignment("center")
    ax.pie(outer, radius=1, labels=outer_names, colors=outer_colours, autopct="%1.0f%%",
           pctdistance=1 - NESTED_OUTER / 2, startangle=90, counterclock=False, shadow=shadow,
           wedgeprops=dict(width=NESTED_OUTER, **edge))
    _slice_looks(ctx, ax, before, transparency, hatched, pattern_colour)
    ax.grid(False)
    ctx.store["pie_sizes"] = pd.Series(outer, index=outer_names)
    ctx.last = dict(kind="pie", table=table, x=n["labels"], y=n["values"], colour=None)


def _draw_pie(ctx, labels, values, transparency=None, hatched=False, hole=None, pattern_colour=None,
              break_down=None, by=None, lines_to_names=False, grouped_by=None, shadow=False):
    if grouped_by is not None:  # rings of groups and their labels (matplotlib gallery batch 4)
        return _draw_nested_pie(ctx, labels, values, grouped_by, transparency, hatched, hole, pattern_colour,
                                shadow)
    table, n = _frame(ctx, on_x=None, on_y=None, colour=labels, labels=labels, values=values, by=by)
    sizes = _pie_sizes(table, n["labels"], n["values"])
    ax = ctx.ax
    before = set(ax.patches)
    from .more_charts import pie_hole  # hole= (charts phase, batch 2): a ring

    ring, places = pie_hole(hole)
    names = [str(i) for i in sizes.index]
    colours = palette_for(table, n["labels"], ctx.settings)
    start, explode = 90, None
    if break_down is not None:  # the slice broken down faces the bar on the right: its middle at 0 degrees
        shares = (sizes / sizes.sum()).to_numpy(dtype=float)
        k = names.index(str(break_down))
        start = (shares[:k].sum() + shares[k] / 2) * 360
        explode = [BREAK_DOWN_EXPLODE if i == k else 0 for i in range(len(names))]
    ax.pie(sizes.to_numpy(dtype=float), labels=None if lines_to_names else names, colors=colours, autopct="%1.0f%%",
           startangle=start, counterclock=False, explode=explode, shadow=shadow,
           wedgeprops=dict(edgecolor="white", linewidth=1.5, **ring), **places)
    wedges = [p for p in ax.patches if p not in before]
    _slice_looks(ctx, ax, before, transparency, hatched, pattern_colour)
    if lines_to_names:
        _names_with_lines(ax, wedges, names)
    if break_down is not None:
        _draw_break_down(ctx, table, n, sizes, wedges, colours, break_down)
    ax.grid(False)
    ctx.store["pie_sizes"] = sizes
    ctx.last = dict(kind="pie", table=table, x=n["labels"], y=n["values"], colour=None)


# ---------------------------------------------------------------- band
BAND_SHADE = 0.25  # how solid a band is: 0 is invisible, 1 is solid


def _rows_low_above_high(low, high):
    lo = pd.to_numeric(pd.Series(list(low)), errors="coerce").to_numpy(dtype=float)
    hi = pd.to_numeric(pd.Series(list(high)), errors="coerce").to_numpy(dtype=float)
    with np.errstate(invalid="ignore"):
        return int(np.sum(lo > hi))


def _band_swapped_error(count, low, high):
    low = low if isinstance(low, str) else "the first list"
    high = high if isinstance(high, str) else "the second list"
    return SimplydataError(
        f".draw_band() needs the low edge first: in {count} row{'s' if count != 1 else ''} "
        f'"{low}" is bigger than "{high}".\n'
        f"Did you swap them? Write between=[{high!r}, {low!r}] if so."
    )


def _draw_band(ctx, x, low, high, colour, label, transparency=None, sideways=False):
    group, fixed = colour_role(ctx.data, colour)
    if sideways:  # draw_band(y=...): along y, between a left and a right edge (matplotlib fill_betweenx)
        table, n = _frame(ctx, on_x=None, on_y="x", x=x, low=low, high=high, colour=group)
    else:
        table, n = _frame(ctx, on_y=None, x=x, low=low, high=high, colour=group)
    swapped = _rows_low_above_high(table[n["low"]], table[n["high"]])
    if swapped:
        raise _band_swapped_error(swapped, low, high)
    ax = ctx.ax
    entries = []
    for (name, rows), c in zip(_groups(table, n["colour"]), _group_colours(table, n["colour"], ctx, fixed)):
        rows = rows[rows[n["x"]].notna()]
        repeated = rows[n["x"]][rows[n["x"]].duplicated()]
        if len(repeated):
            where = f' in group "{name}"' if name is not None else ""
            raise SimplydataError(
                f'.draw_band() found more than one row with {n["x"]} = {repeated.iloc[0]}{where}.\n'
                "A band needs one low and one high value at each x"
                + (". Add colour= to draw one band per group." if name is None else ".")
            )
        if _ordered(rows[n["x"]]):
            rows = rows.sort_values(n["x"], kind="stable")
        # empty cells leave a gap in the band rather than a made-up edge
        fill = ax.fill_betweenx if sideways else ax.fill_between
        shape = fill(rows[n["x"]].to_numpy(),
                     rows[n["low"]].to_numpy(dtype=float),
                     rows[n["high"]].to_numpy(dtype=float),
                     color=c, alpha=opacity(transparency, BAND_SHADE), linewidth=0)
        text = label if name is None else str(name)
        if text:
            entries.append((shape, text))
    if sideways:
        if ax.get_ylabel() == "":
            ax.set_ylabel(n["x"])
    elif ax.get_xlabel() == "":
        ax.set_xlabel(n["x"])
    store = ctx.store.setdefault("band_entries", [])
    store.extend((h, t, n["colour"]) for h, t in entries)
    if ctx.last is None:  # a band alone is the chart; on top of lines it leaves them in charge
        roles = ({"x": n["high"], "y": n["x"], "colour": n["colour"]} if sideways
                 else {"x": n["x"], "y": n["high"], "colour": n["colour"]})
        _remember(ctx, "band", table, roles)


def _band_legend(ctx):
    """Add the bands to the legend (after every chart type, so lines cannot replace it)."""
    entries = ctx.store.pop("band_entries", [])
    if not entries:
        return
    ax = ctx.ax
    old = ax.get_legend()
    handles, labels, title = [], [], None
    if old is not None:
        handles = list(old.legend_handles)
        labels = [t.get_text() for t in old.get_texts()]
        title = old.get_title().get_text() or None
        old.remove()
    for handle, text, group in entries:
        if text not in labels:  # a group already in the legend (its line) keeps one entry
            handles.append(handle)
            labels.append(text)
        if title is None and group:
            title = group
    ax.legend(handles, labels, title=title)


# ---------------------------------------------------------------- polar
# draw_polar(drawn_as=): "lines" and "bars" (matplotlib gallery batch 4), "area" (radar, gallery batches 5-6)
POLAR_DRAWN_AS = ("dots", "lines", "bars", "area")
POLAR_BAR_SHARE = 0.8  # drawn_as="bars": a bar is this share of the smallest gap between two angles


def _polar_bar_width(thetas):
    """The width of every bar of drawn_as="bars" (radians): 0.8 of the smallest gap between two neighbouring angles
    round the circle, so bars never overlap, and at most a quarter turn."""
    found = np.unique(np.mod(np.asarray(thetas, dtype=float), 2 * np.pi))
    if len(found) < 2:
        return np.pi / 2
    gaps = np.append(np.diff(found), found[0] + 2 * np.pi - found[-1])
    return float(min(POLAR_BAR_SHARE * gaps.min(), np.pi / 2))


def _draw_polar(ctx, angle, distance, colour, degrees, transparency=None, full_turn=None, compass=False,
                drawn_as="dots", names=False):
    group, fixed = colour_role(ctx.data, colour)
    table, n = _frame(ctx, on_x=None, on_y=None, angle=angle, distance=distance, colour=group)
    if names or drawn_as == "area":  # names round the circle, drawn_as="area" (matplotlib gallery batches 5-6)
        from .gallery_3d_flow import draw_polar_more

        return draw_polar_more(ctx, table, n, fixed, degrees, full_turn, compass, transparency, drawn_as, names)
    ax = ctx.ax
    if compass:  # a compass or a clock: 0 at the top, going round clockwise
        ax.set_theta_zero_location("N")
        ax.set_theta_direction(-1)

    def radians(values):
        theta = np.asarray(values, dtype=float)
        if full_turn is not None:
            return theta / full_turn * 2 * np.pi  # where on the circle, for matplotlib (radians)
        return np.deg2rad(theta) if degrees else theta

    if drawn_as == "bars":
        used = table.dropna(subset=[n["angle"], n["distance"]])
        width = _polar_bar_width(radians(used[n["angle"]]))
    for (name, rows), c in zip(_groups(table, n["colour"]), _group_colours(table, n["colour"], ctx, fixed)):
        theta = radians(rows[n["angle"]])
        far = rows[n["distance"]].to_numpy(dtype=float)
        label = None if name is None else str(name)
        if drawn_as == "lines":  # joined in the order of the rows, as matplotlib's plot(theta, r)
            ax.plot(theta, far, color=c, label=label, zorder=3, alpha=opacity(transparency))
        elif drawn_as == "bars":  # one bar per row, from the centre out (matplotlib's bar on polar axes)
            ax.bar(theta, far, width=width, color=c, label=label, zorder=3, alpha=opacity(transparency))
        else:
            ax.scatter(theta, far, color=c, label=label, zorder=3, alpha=opacity(transparency))
    if n["colour"]:
        ax.legend(title=n["colour"], loc="upper left", bbox_to_anchor=(1.05, 1))
    # radians in one unit of the angle column, for error bars drawn on the same chart (matplotlib gallery batch 2)
    to_radians = 2 * np.pi / full_turn if full_turn is not None else np.pi / 180 if degrees else 1.0
    ax.simplydata_to_radians = to_radians  # put_ticks_x, set_range_x and get_scales_drawn read angles in this turn
    _remember(ctx, "polar", table, {"x": n["angle"], "y": n["distance"], "colour": n["colour"]},
              to_radians=to_radians)


# ---------------------------------------------------------------- contour and surface
# mark_side= of draw_contour (matplotlib gallery batch 1): the angle of the ticks along the line
# (patheffects.withTickedStroke(angle=)): positive angles put them on the left of the line as it is walked, and
# matplotlib's level lines are walked with the higher side on the left
MARK_SIDES = {"above": 135.0, "below": -135.0}


def _contour_format(decimals):
    return None if decimals is None else (lambda v: f"{v:.{decimals}f}")


def _draw_contour(ctx, x, y, z, filled, transparency=None, thickness=None, numbers=None, decimals=None,
                  hatched=False, only_at=None, mark_side=None, pattern_colour=None, smoothed=False):
    table, n = frame_for(ctx.data, x=x, y=y, z=z)
    ax = ctx.ax
    contourf, contour = ax.contourf, ax.contour
    if smoothed:  # smoothed=: on matplotlib's finer triangles (matplotlib gallery batches 5-6)
        from .gallery_3d_flow import smooth_contours

        gx, gy, gz, contourf, contour = smooth_contours(ax, table, n, smoothed)
    else:
        gx, gy, gz = _to_grid(table, n["x"], n["y"], n["z"], "draw_contour", keep_holes=True)
    gz = np.ma.masked_invalid(gz)  # empty cells leave a hole (corner_mask=True: only the empty corners go)
    kw = dict(levels=10, cmap=cues.colour_map(ctx))
    if scales.wanted(ctx.settings):  # chart.use_colour_scale(...)
        cmap, norm, extend, levels = scales.scale_for(ctx, gz.compressed(), "draw_contour")
        kw = dict(cmap=cmap, norm=norm, levels=10 if levels is None else levels)
        if levels is not None and filled:
            kw["extend"] = extend  # values beyond the steps get the end colours
    if only_at is not None:  # only_at=0: only that height (or those heights)
        kw["levels"] = only_at
    if numbers is None:  # numbers on the lines: normal on lines only, not on filled bands
        numbers = not filled
    labels = dict(fontsize="small")
    if decimals is not None:
        labels["fmt"] = _contour_format(decimals)
    if filled:
        if hatched:  # a pattern for each band (contourf hatches=)
            kw["hatches"] = cues.HATCHES
        shapes = contourf(gx, gy, gz, alpha=opacity(transparency), **kw)
        if hatched and pattern_colour is not None:  # pattern_colour= (matplotlib gallery batch 3)
            shapes.set_hatchcolor(pattern_colour)
        edges = contour(shapes, colors="white", linewidths=0.5 if thickness is None else thickness,
                           alpha=0.6, linestyles="solid")
        if numbers:
            ax.clabel(edges, colors=matplotlib.rcParams["text.color"], **labels)
    else:
        shapes = contour(gx, gy, gz, alpha=opacity(transparency), linewidths=thickness, **kw)
        if numbers:
            ax.clabel(shapes, **labels)
    if mark_side is not None:  # ticks on one side of the lines (patheffects.withTickedStroke)
        from matplotlib import patheffects

        marked = shapes if not filled else edges
        marked.set(path_effects=[patheffects.withTickedStroke(angle=MARK_SIDES[mark_side], length=1.0)])
    ax.grid(False)
    ax.set_xlabel(n["x"])
    ax.set_ylabel(n["y"])
    if len(shapes.levels) > 1:  # one line alone (only_at=0) needs no colour bar: its number is on it
        _colour_bar(ctx, shapes, n["z"])
    ctx.store["grid"] = (gx, gy, gz)
    _remember(ctx, "contour", table, n, z=n["z"])


def _draw_surface(ctx, x, y, z, transparency=None, as_wires=False, height_lines=False, light=None, colour=None,
                  height_bands=False, triangles=None):
    table, n = frame_for(ctx.data, x=x, y=y, z=z)
    from . import gallery_3d_flow as more_3d  # colour=, triangles_from=, walls and bands (gallery batches 5-6)

    if triangles is not None:
        surf, gz = more_3d.draw_surface_from_triangles(ctx, n, triangles, transparency, colour)
        more_3d.finish_surface(ctx, table, n, surf, colour, gz)
        return
    gx, gy, gz = _to_grid(table, n["x"], n["y"], n["z"], "draw_surface")
    ax = ctx.ax
    kw = dict(cmap=cues.colour_map(ctx), vmin=np.nanmin(gz), vmax=np.nanmax(gz))
    extend = "neither"
    if scales.wanted(ctx.settings):  # chart.use_colour_scale(...)
        cmap, norm, extend, _ = scales.scale_for(ctx, gz, "draw_surface")
        kw = dict(cmap=cmap, norm=norm)
    from . import more_charts  # as_wires= and with_height_lines= (charts phase, batch 2)

    if as_wires:
        more_3d.draw_wires(ctx, gx, gy, gz, transparency, way=as_wires, colour=colour)
    elif light is not None:  # light_from=: hill shading (LightSource.shade), north at the far end of y
        from matplotlib import colors as mcolors

        cmap = matplotlib.colormaps[kw["cmap"]] if isinstance(kw["cmap"], str) else kw["cmap"]
        norm = kw.get("norm") or mcolors.Normalize(kw["vmin"], kw["vmax"])
        rgb = lit_colours(gz, cmap, norm, light, "draw_surface", flip_rows=True)
        ax.plot_surface(gx, gy, gz, facecolors=rgb, linewidth=0, antialiased=False, shade=False,
                        rstride=1, cstride=1, alpha=opacity(transparency))
        surf = _scalar_mappable(norm=norm, cmap=cmap)
        surf.simplydata_lit = True  # the faces' colours are fixed: a shared colour bar could not change them
    elif colour is not None:  # colour="steelblue": one colour, no colour scale (matplotlib plot_surface(color=))
        surf = ax.plot_surface(gx, gy, np.ma.masked_invalid(gz), linewidth=0, antialiased=True, color=colour,
                               alpha=opacity(transparency))
    else:
        surf = ax.plot_surface(gx, gy, np.ma.masked_invalid(gz), linewidth=0, antialiased=True,
                               alpha=opacity(transparency), **kw)
    if height_lines in (True, "floor"):
        more_charts.draw_height_lines(ctx, gx, gy, gz, kw)
    elif height_lines:
        more_3d.draw_on_walls(ctx, gx, gy, gz, kw, height_lines, filled=False)
    if height_bands:
        more_3d.draw_on_walls(ctx, gx, gy, gz, kw, height_bands, filled=True)
    ax.set_xlabel(n["x"])
    ax.set_ylabel(n["y"])
    ax.set_zlabel(n["z"])
    if not as_wires and colour is None:
        _colour_bar(ctx, surf, n["z"], shrink=0.6, pad=0.1, **({"extend": extend} if extend != "neither" else {}))
    ctx.store["grid"] = (gx, gy, gz)
    _remember(ctx, "surface", table, n, z=n["z"])


def _draw_dots_3d(ctx, x, y, z, colour, transparency=None):
    group, fixed = colour_role(ctx.data, colour)
    table, n = _frame(ctx, on_x=None, on_y=None, x=x, y=y, z=z, colour=group)
    ax = ctx.ax
    g = n["colour"]
    alpha = opacity(transparency)
    if g is not None and _is_number_column(table[g]) and (
            table[g].nunique() > 8 or scales.wanted(ctx.settings)):
        # a number column with many values (or a use_colour_scale): a colour scale, not separate groups
        kw = dict(cmap=cues.colour_map(ctx))
        extend = "neither"
        if scales.wanted(ctx.settings):
            cmap, norm, extend, _ = scales.scale_for(ctx, table[g], "draw_dots_3d")
            kw = dict(cmap=cmap, norm=norm)
        pts = ax.scatter(table[n["x"]], table[n["y"]], table[n["z"]], c=table[g],
                         depthshade=False, alpha=alpha, **kw)
        _colour_bar(ctx, pts, g, shrink=0.6, pad=0.1, **({"extend": extend} if extend != "neither" else {}))
    else:
        for (name, rows), c in zip(_groups(table, g), _group_colours(table, g, ctx, fixed)):
            ax.scatter(rows[n["x"]], rows[n["y"]], rows[n["z"]], color=c, depthshade=False,
                       label=None if name is None else str(name), alpha=alpha)
        if g:
            ax.legend(title=g)
    ax.set_xlabel(n["x"])
    ax.set_ylabel(n["y"])
    ax.set_zlabel(n["z"])
    _remember(ctx, "dots_3d", table, n, z=n["z"], fixed_colour=fixed)  # fixed_colour: draw_error_bars(column_z=)


# ---------------------------------------------------------------- normal Q-Q dots
QQ_SMALLEST = 3  # fewer values than this cannot show a shape


def _draw_qq_two(ctx, x, y, transparency=None, thickness=None, fixed=None):
    """draw_qq_dots(column, against=): the two-sample Q-Q plot of R qqplot(x, y): both columns sorted (empty cells
    left out); when one has more values, it is read by straight lines (R approx(1:n, sorted, n = m)) at as many
    evenly spaced places as the other has. The dashed line y = x is where the dots lie when both follow the same
    distribution (R abline(0, 1))."""
    table, n = _frame(ctx, on_x=None, on_y=None, x=x, y=y)
    a = np.sort(pd.to_numeric(table[n["x"]], errors="coerce").dropna().to_numpy(dtype=float))
    b = np.sort(pd.to_numeric(table[n["y"]], errors="coerce").dropna().to_numpy(dtype=float))
    if min(len(a), len(b)) < 2:
        raise SimplydataError(f'draw_qq_dots(against=) needs at least 2 numbers in each column; "{x}" has {len(a)} '
                              f'and "{y}" has {len(b)}.')
    if len(a) > len(b):
        a = np.interp(np.linspace(1, len(a), len(b)), np.arange(1, len(a) + 1), a)
    elif len(b) > len(a):
        b = np.interp(np.linspace(1, len(b), len(a)), np.arange(1, len(b) + 1), b)
    ax = ctx.ax
    colour = default_colour(ctx.settings, fixed)
    dots = ax.scatter(a, b, color=colour, alpha=opacity(transparency) if transparency is not None else 1.0,
                      zorder=3)
    low, high = min(a.min(), b.min()), max(a.max(), b.max())
    ax.plot([low, high], [low, high], linestyle="--", color="grey",
            linewidth=thickness if thickness is not None else 1.5, zorder=2)
    ax.set_xlabel(str(x))
    ax.set_ylabel(str(y))
    del dots
    _remember(ctx, "qq_dots", table, {"x": n["x"], "y": n["y"], "colour": None})


def _draw_qq_dots(ctx, x, colour, transparency=None, thickness=None, distribution="normal", said=None, fixed=None):
    """scipy.stats.probplot: sorted values against normal quantiles at Filliben's positions,
    and the least-squares line through the dots. Another distribution= is fitted to each
    group first (maximum likelihood, see curves.qq_against) and its quantiles are used."""
    from matplotlib import rcParams
    from scipy import stats

    table, n = _frame(ctx, on_x=None, on_y=None, x=x, colour=colour)
    ax = ctx.ax
    found, too_few, fitted_labels = {}, [], []
    groups = list(_groups(table, n["colour"]))
    # colour="red": every group's dots and line in that one colour, as fit_line(colour="red")
    colours = _group_colours(table, n["colour"], ctx, None) if fixed is None else [fixed] * len(groups)
    for (name, rows), c in zip(groups, colours):
        values = pd.to_numeric(rows[n["x"]], errors="coerce").dropna().to_numpy(dtype=float)
        if len(values) < QQ_SMALLEST:
            too_few.append(name)
            continue
        if distribution == "normal":
            (theory, ordered), (slope, intercept, r) = stats.probplot(values, dist="norm")
        else:
            from .curves import _label_of, qq_against

            ((theory, ordered), (slope, intercept, r)), fitted, _ = qq_against(values, distribution)
            fitted_labels.append(_label_of(fitted) if name is None else f'"{name}": {_label_of(fitted)}')
        ax.scatter(theory, ordered, color=c, alpha=opacity(transparency), zorder=3,
                   label=None if name is None else str(name))
        ends = np.array([theory[0], theory[-1]])
        line_colour = rcParams["text.color"] if name is None and fixed is None else c
        ax.plot(ends, intercept + slope * ends, color=line_colour, zorder=2.5,
                linewidth=1.5 if thickness is None else thickness)
        found[name] = dict(theory=theory, ordered=ordered, slope=slope, intercept=intercept, r=r)
    if not found:
        where = f' in any group of "{n["colour"]}"' if n["colour"] else ""
        raise SimplydataError(f".draw_qq_dots() needs at least {QQ_SMALLEST} numbers{where} to draw.")
    if too_few and n["colour"]:
        names = ", ".join(f'"{g}"' for g in too_few)
        from .._core import chart_note

        line = f"Note: .draw_qq_dots() left out {names}: fewer than {QQ_SMALLEST} values."
        chart_note(line, lambda _count, line=line: line)
    if n["colour"]:
        ax.legend(title=n["colour"])
    ax.set_xlabel(f"{distribution} quantiles" + ("" if distribution == "normal" else " (fitted)"))
    ax.set_ylabel(n["x"])
    if fitted_labels and said is not None and not said.get("fit"):
        from .._core import chart_note

        said["fit"] = True
        line = (f"draw_qq_dots: each value against the {distribution} distribution fitted by maximum likelihood: "
                + "; ".join(fitted_labels) + ".")
        chart_note(("qq_fit", id(said)), lambda _count, line=line: line)
    ctx.store["qq"] = found
    _remember(ctx, "qq_dots", table, {"x": None, "y": n["x"], "colour": n["colour"]})


# ---------------------------------------------------------------- cumulative share
def _draw_cumulative_share(ctx, x, colour, transparency=None, thickness=None):
    group, fixed = colour_role(ctx.data, colour)
    table, n = _frame(ctx, x=x, colour=group)
    kw = dict(data=table, x=n["x"], **_hue(table, n), ax=ctx.ax, stat="proportion")
    if transparency is not None:
        kw["alpha"] = opacity(transparency)
    if thickness is not None:
        kw["linewidth"] = thickness
    sns.ecdfplot(**_seaborn_colours(kw, table, n, ctx, fixed))
    ctx.ax.set_ylabel("share at or below")
    ctx.ax.set_xlabel(n["x"])
    _remember(ctx, "cumulative_share", table, n)


_KINDS = {"polar": "a round (polar) chart", "3d": "a 3D chart", None: "a flat chart"}


def pie_log_error(axis):
    """A log scale and a pie on one chart (chains check 2026-12-05): matplotlib ran out of memory when drawn."""
    return SimplydataError(
        f"A pie has no axis of numbers, so .use_log_scale_{axis}() and .draw_pie() cannot share one chart.\n"
        f"Leave out .use_log_scale_{axis}() for the pie, and draw the numbers on a log scale on a chart of their own:\n"
        "    other = sdata.chart(table)\n"
        f"    other.draw_dots(...).use_log_scale_{axis}()")


def _same_option(word, name, value, other, other_value):
    """Two names for one option (draw_pie's labels= and x=): either one, not both (charts phase, batch 2)."""
    if other_value is None:
        return value
    if value is not None:
        raise SimplydataError(f".{word}() takes {name}= or {other}= (they mean the same), not both.")
    return other_value


def _value_or_z(word, value, z, first="value", second="z"):
    """value= (the colour of a heatmap) and z= (the height of a contour map or surface) are one option."""
    return _same_option(word, first, value, second, z)


class ChartWords:
    def _hat_bars(self, x, y, colour, show, error, stacked, sideways, transparency, hatched):
        """draw_bars(drawn_as="hats"): checked here, drawn by _draw_hat_bars."""
        show = "average" if show is AVERAGE_BY_DEFAULT or show is None else show
        show = check_show("draw_bars", show)
        transparency = check_transparency("draw_bars", transparency)
        if error is not None or stacked is not False or sideways is not False or hatched is not False:
            raise SimplydataError('drawn_as="hats" draws the first group as bars and the second as a hat on them, so '
                                  "it takes no error=, stacked=, sideways= or hatched=.")
        if SHOW[show] == "count":
            raise SimplydataError('drawn_as="hats" needs y=, the values of each group (show="count" counts rows).')
        x, y = single_list(x, y)
        if x is None or y is None:
            raise SimplydataError('.draw_bars(drawn_as="hats") needs x= and y=, for example chart.draw_bars('
                                  'x="question", y="score", colour="year", drawn_as="hats").')
        group, _ = colour_role(self._data, colour)
        if group is None or not isinstance(group, str):
            raise SimplydataError('drawn_as="hats" needs colour= a column with two groups: the first is the base, '
                                  'the second the hat, for example colour="year".')
        check(self._data, x=x, y=y, colour=group)
        _check_numbers(self._data, "draw_bars", y=y)
        found = list(pd.unique(self._data[group].dropna()))
        if len(found) != 2:
            raise SimplydataError(f'drawn_as="hats" needs exactly two groups in colour="{group}" (the base and the '
                                  f"hat), but it has {len(found)}: {', '.join(map(str, found[:6]))}.")
        self._need_axes("draw_bars")
        return self._add("bars", "draw", _draw_hat_bars, x=x, y=y, colour=colour, show=show, error=None,
                         stacked=False, sideways=False, transparency=transparency, hatched=False, drawn_as="hats")

    def _wide_y(self, word, y, group, colour=None, own_colours=True, **not_with):
        """y= a list of column names (a wide table): checked here; each column becomes its own line or box. Where
        the list could also be values (as many names as rows), the reading is said in a note. own_colours: the
        columns get their own colours (lines; boxes beside each other with x=), so no colour= at all is taken,
        not even one colour (it would be quietly left out)."""
        from ._helpers import _note_once

        columns = wide_columns(self._data, y)
        if columns is None:
            return None
        gather = ('make one column of the values first: table.gather_into_rows([...], names_to="column", '
                  'values_to="value").')
        if own_colours and colour is not None:
            raise SimplydataError(f".{word}(y=[...]) with several columns gives each column its own colour, so it "
                                  "takes no colour=. To colour by something else, " + gather)
        if group is not None:
            raise SimplydataError(f".{word}(y=[...]) with several columns and no x= puts the columns along x, so "
                                  'colour= can only be one colour here, such as colour="navy". To colour by '
                                  "groups, " + gather)
        used = [f"{k}=" for k, v in not_with.items() if v is not None and v is not False]
        if used:
            raise SimplydataError(f".{word}(y=[...]) with several columns takes no {', '.join(used)}. Make one column "
                                  'of the values first: table.gather_into_rows([...], names_to="column", '
                                  'values_to="value").')
        for column in columns:
            _check_numbers(self._data, word, y=column)
        if len(columns) == len(self._data):  # as many names as rows: they could have been values
            mark = {"draw_lines": "line", "draw_violins": "violin"}.get(word, "box")
            _note_once(("wide y", tuple(columns)),
                       f"Note: y= lists {len(columns)} column names, so .{word}() draws each column as its own "
                       f"{mark} (as seaborn does with a wide table), not {len(columns)} values.")
        return columns

    def _only_column(self):
        """The name of the chart's one column (a chart of numbers: numbers.start_chart()), else None (chains 100)."""
        columns = list(getattr(self._data, "columns", []))
        return columns[0] if len(columns) == 1 else None

    def _need_axes(self, word, kind=None):
        """Polar and 3D charts need their own kind of axes; flat chart types cannot share them."""
        current = self._settings.get("projection")
        if kind == current:
            return
        drawn = list(dict.fromkeys(self._public_name(s.name) for s in self._steps if s.phase == PHASES["draw"]))
        if drawn:
            others = ", ".join(f".{d}()" for d in drawn)
            raise SimplydataError(
                f".{word}() draws {_KINDS[kind]}, but this chart already has {others}, "
                f"which make{'s' if len(drawn) == 1 else ''} {_KINDS[current]}.\n"
                f"They cannot share one chart. Start a new chart for .{word}(), for example:\n"
                f"    other = sdata.chart(table)\n"
                f"    other.{word}(...)"
            )
        self._set(projection=kind)

    @friendly
    def draw_bars(self: _Same, x=None, y=None, colour=None, show=AVERAGE_BY_DEFAULT, error=None,
                  stacked=False, sideways=False, transparency=None, hatched=False, drawn_as="bars",
                  pattern_colour=None, with_table_under=False, interval=None, edge_colour=None,
                  thickness=None) -> _Same:
        """Bars that compare names or groups.
        chart = sdata.chart(sdata.get_example("marks"))
        chart.draw_bars(x="subject", y="marks", colour="class")

        colour="class" gives each group its own colour, or colour="blue" one colour (also "Sky Blue", or
        colour=(0.1, 0.2, 0.5): red, green and blue from 0 to 1, as in matplotlib). A list or a column of colour
        names, such as colour=["red", "green", "blue"], paints each bar in that colour.
        show= says what each bar stands for when a group has many rows: "average" (default),
        "median", "total", "count", "smallest", "biggest" or "standard deviation". Without show=, a note says when
        bars are averages of several rows, and how many rows a bar holds (seaborn's barplot averages too).
        error="standard deviation", "standard error" or "confidence interval" adds error
        bars (with show="average"); a line says which one was drawn. error="middle range" shows the middle 95 % of
        the values themselves (from percentiles); interval=50 makes it the middle 50 % (seaborn errorbar=("pi", 50)),
        and interval=99 makes error="confidence interval" a 99 % interval (seaborn errorbar=("ci", 99)):
        chart.draw_bars(x="class", y="marks", error="middle range", interval=50).
        stacked=True puts groups on top of each other; stacked="percent" makes each stack 100 %, so the
        bars show shares of the total (show="total" is then the normal); sideways=True lays bars down.
        transparency=0.5 makes them half see-through (0 is solid).
        hatched=True fills each group's bars with its own pattern (lines, crosses, dots ...), so the groups
        differ without colour too: for print in black and white and for readers who do not see some colours.
        pattern_colour="white" (with hatched=True) draws the patterns in that colour; normally they are black or
        white, whichever shows on the fill: chart.draw_bars(x="fruit", y="count", hatched=True, pattern_colour="white").
        drawn_as="hats" (with colour= a column of two groups) draws the first group as bars and the second as an
        open box from the top of the first bar to its own value, like a hat, so the change shows (a hat graph).
        The first group (the base) is the one draw_bars lists first: numbers and dates from small to big (2020
        before 2021), words in the order they first appear (chart.order_legend(...) changes it).
        with_table_under=True writes the numbers of the bars as a table under the chart: one row for each colour
        group, one column for each x (matplotlib Axes.table).
        edge_colour="black" draws a line of that colour round each bar, and thickness=0.5 sets its width in points
        (matplotlib bar(edgecolor=, linewidth=)): chart.draw_bars(x="class", y="marks", edge_colour="black").
        """
        from .more_charts import check_stacked

        self._check_choice("draw_bars", "drawn_as", drawn_as, BARS_DRAWN_AS)
        pattern_colour = check_pattern_colour("draw_bars", pattern_colour, hatched)
        cues.check_switch("draw_bars", "with_table_under", with_table_under)
        if with_table_under and (sideways is not False or drawn_as != "bars"):
            raise SimplydataError("with_table_under=True puts a column of the table under each bar, so it needs "
                                  'upright bars: no sideways=True or drawn_as="hats".')
        from .mpl_gaps import check_edges, with_edges

        edges = check_edges("draw_bars", edge_colour, thickness)
        if drawn_as == "hats":
            if edges:
                raise SimplydataError('drawn_as="hats" draws each bar as a hat of its own lines; edge_colour= and '
                                      "thickness= are for plain bars. Leave them out.")
            return self._hat_bars(x, y, colour, show, error, stacked, sideways, transparency, hatched)
        stacked = check_stacked("draw_bars", stacked)
        said_show = None if show is AVERAGE_BY_DEFAULT or show is None else show
        if said_show is None:  # stacks of shares are shares of the total; other bars show averages
            show = "total" if stacked == "percent" else "average"
        transparency = check_transparency("draw_bars", transparency)
        cues.check_switch("draw_bars", "hatched", hatched)
        show = check_show("draw_bars", show)
        check_error("draw_bars", error, show)
        error = error_code("draw_bars", error, allow_pi=True)
        interval = check_interval("draw_bars", interval, error)
        x, y = single_list(x, y)
        if x is None:
            raise SimplydataError('.draw_bars() needs x=, for example chart.draw_bars(x="name", y="marks").')
        if y is None and SHOW[show] != "count":
            raise SimplydataError(
                '.draw_bars() needs y=, for example chart.draw_bars(x="name", y="marks").\n'
                'To count rows instead, use chart.draw_bars(x="name", show="count").'
            )
        group, _ = colour_role(self._data, colour)
        if stacked and group is None:
            raise SimplydataError('stacked=True needs groups to stack: add colour="a column".')
        if stacked and error:
            raise SimplydataError("Error bars cannot be drawn on stacked bars. Remove error= or stacked=True.")
        if stacked == "percent":
            from .more_charts import check_no_negatives

            check_no_negatives(self._data, "draw_bars", y)
            if said_show is not None and SHOW[show] not in ("sum", "count"):
                print(f'Note: draw_bars(stacked="percent", show="{show}"): each stack shows shares of the '
                      f'{show}s of its groups, not of their totals. Leave out show= for shares of the total.')
        check(self._data, x=x, y=y, colour=group)
        self._need_axes("draw_bars")
        if error:
            say_error(error, interval=interval)
        extra = {} if pattern_colour is None else {"pattern_colour": pattern_colour}
        if interval is not None:
            extra["interval"] = interval
        if said_show is None and SHOW[show] == "mean":  # rows averaged without a word: say so when drawn
            extra["say_average"] = True
        if edges:  # edge_colour= and thickness= (matplotlib gaps, batch 3): bar(edgecolor=, linewidth=)
            self._add("bars", "draw", with_edges, draw=_draw_bars, **edges, x=x, y=y, colour=colour, show=show,
                      error=error, stacked=stacked, sideways=sideways, transparency=transparency, hatched=hatched,
                      **extra)
        else:
            self._add("bars", "draw", _draw_bars, x=x, y=y, colour=colour, show=show,
                      error=error, stacked=stacked, sideways=sideways, transparency=transparency, hatched=hatched,
                      **extra)
        if with_table_under:  # matplotlib gallery batches 5-6
            from .gallery_3d_flow import _table_under_bars

            # the table reads only the bars of this call (the step just added), not bars drawn by other words
            return self._replace("bars_table_under", "extra", _table_under_bars, bars_step=self._steps[-1])
        return self

    @friendly(renamed={"dots": "with_dots"})
    def draw_lines(self: _Same, x=None, y=None, colour=None, show="average", error=None, with_dots=False, dashed=False,
                   thickness=None, transparency=None, joined_by="straight lines", dotted=False, in_row_order=False,
                   move_layer_by=None, with_dots_every=None, colour_changes_with=None,
                   empty_cells="leave out", interval=None, one_line_for_each=None) -> _Same:
        """Lines that show how something changes.
        chart = sdata.chart(sdata.get_example("weather"))
        chart.draw_lines(x="month", y="temperature", colour="city", with_dots=True)

        colour="city" draws one line per group; colour= a number column with more different numbers than there
        are colours for groups gives a colour scale with a colour bar instead (as seaborn does), and
        chart.use_colour_scale(...) chooses it. with_dots=True marks each point (True or False).
        y=["Jan", "Feb", "Mar"], names of columns of a wide table, draws one line for each column, named in the
        legend (as seaborn does with a wide table): chart.draw_lines(x="year", y=["Jan", "Feb", "Mar"]).
        dashed=True draws a dashed line; dashed="city" gives each city its own dash pattern (with
        colour="city" too, the lines differ in colour and dashes). dotted=True draws a dotted line.
        show= works as in bars (not "count").
        error="standard deviation", "standard error" or "confidence interval" adds a shaded
        band; a line says which one was drawn.
        thickness=3 draws thicker lines (normal is 2, in points); transparency=0.5 makes
        them half see-through (0 is solid).
        joined_by= says how the points are joined, as in table.find_values_at(): "straight lines"
        (normal), "smooth curve" (natural cubic spline), "curve without overshoot" (PCHIP),
        "steps" (each value stays until the next point), "nearest"; experts: "akima",
        "makima", "not-a-knot", "periodic". Curves need numbers on x and y.
        in_row_order=True joins the points in the order of the rows, not from the smallest x, and draws every row
        (no average): a path, such as a ship's track in a table of your own with the columns longitude and latitude
        (seaborn so.Path, lineplot(sort=False, estimator=None)):
          chart.draw_lines(x="longitude", y="latitude", in_row_order=True)
        move_layer_by=0.2 moves the lines 0.2 along x (a group on a group axis is 1 wide), so two layers sit
        side by side (seaborn so.Shift).
        dashed=[6, 2] draws your own dashes: a dash 6 long, then a gap 2 long (more pairs for longer patterns);
        as in matplotlib, the lengths are in line widths, so the dashes grow with thickness=.
        with_dots_every=10 marks only every 10th point with a dot (with_dots=True marks each one).
        colour_changes_with="speed" colours one line along its length by a number column, with a colour bar
        (chart.use_colour_scale(...) chooses the colours; steps=[...] colours it by bands, such as below and above 0).
        empty_cells="break the line" leaves a gap where a value is empty; normally ("leave out") the line joins
        the points on both sides of it.
        error="middle range" shades the middle 95 % of the values themselves (from percentiles); interval=50 makes it
        the middle 50 %, and interval=99 makes error="confidence interval" a 99 % interval (seaborn
        errorbar=("pi", 50) and ("ci", 99)).
        one_line_for_each="subject" draws one line for each subject, as it is (no average), coloured by colour= and
        with no legend entry for each subject (seaborn lineplot(units="subject", estimator=None)); on the "marks" table,
        one line for each pupil:
          chart = sdata.chart(sdata.get_example("marks"))
          chart.draw_lines(x="subject", y="marks", colour="class", one_line_for_each="name")
        """
        from ..table.between import join_choice

        joined_by = join_choice("draw_lines", joined_by)
        thickness = check_thickness("draw_lines", thickness)
        transparency = check_transparency("draw_lines", transparency)
        show = check_show("draw_lines", show)
        if SHOW[show] == "count":
            raise SimplydataError('.draw_lines() cannot use show="count". Use "average", "median" or "total".')
        check_error("draw_lines", error, show)
        error = error_code("draw_lines", error, allow_pi=True)
        interval = check_interval("draw_lines", interval, error)
        x, y = single_list(x, y)
        if x is None or y is None:
            raise SimplydataError('.draw_lines() needs x= and y=, for example chart.draw_lines(x="month", y="temperature").')
        if one_line_for_each is not None:
            if not isinstance(one_line_for_each, str):
                raise SimplydataError('one_line_for_each= is the column that names each line, such as '
                                      f'one_line_for_each="subject", not {one_line_for_each!r}.')
            check(self._data, one_line_for_each=one_line_for_each)
            if (error or show != "average" or in_row_order or joined_by not in ("straight lines", "steps")
                    or colour_changes_with is not None or empty_cells != "leave out"):
                raise SimplydataError("one_line_for_each= draws every line as it is (no average), so it takes no "
                                      "show=, error=, in_row_order=, colour_changes_with=, empty_cells= or curves "
                                      "(joined_by= straight lines or steps).")
        group, _ = colour_role(self._data, colour)
        if isinstance(with_dots, np.bool_):  # NumPy's True and False (np.True_) are True and False
            with_dots = bool(with_dots)
        if not isinstance(with_dots, bool):  # with_dots="event" was taken and did nothing different (silent)
            hint = (f'\nwith_dots= puts the same dot on every point; to tell the groups of "{with_dots}" apart, use '
                    f'dashed="{with_dots}" (a dash pattern for each group).'
                    if isinstance(with_dots, str) and with_dots in self._data.columns else "")
            raise SimplydataError(f".draw_lines() needs with_dots=True or with_dots=False, not {with_dots!r}.{hint}")
        cues.check_switch("draw_lines", "dotted", dotted)
        dashed = check_dash_pattern(dashed)
        self._check_choice("draw_lines", "empty_cells", empty_cells, LINE_EMPTY_CELLS)
        straight = joined_by in ("straight lines", "steps")
        if with_dots_every is not None:
            if isinstance(with_dots_every, bool) or not isinstance(with_dots_every, (int, np.integer)) \
                    or with_dots_every < 1:
                raise SimplydataError("with_dots_every= in .draw_lines() is how often a point gets a dot, a whole "
                                      f"number such as with_dots_every=10, not {with_dots_every!r}.")
            if not straight:
                raise SimplydataError(f'with_dots_every= marks every n-th point of straight lines or steps; with '
                                      f'joined_by="{joined_by}" use with_dots=True.')
            with_dots_every = int(with_dots_every)
        if colour_changes_with is not None:
            if not isinstance(colour_changes_with, str):
                raise SimplydataError("colour_changes_with= is a column of numbers, such as "
                                      f'colour_changes_with="speed", not {colour_changes_with!r}.')
            check(self._data, colour_changes_with=colour_changes_with)
            _check_numbers(self._data, "draw_lines", colour_changes_with=colour_changes_with)
            if group is not None or error or not straight or dashed is not False or dotted:
                raise SimplydataError("colour_changes_with= colours one line along its length, so it takes no "
                                      "colour= groups, error=, dashed=, dotted= or curves (joined_by= straight lines "
                                      "or steps).")
        if empty_cells == "break the line" and (error or not straight or in_row_order):
            raise SimplydataError('empty_cells="break the line" leaves gaps in straight lines or steps; it takes no '
                                  "error=, curves (joined_by=) or in_row_order=.")
        if not isinstance(dashed, (bool, str, tuple)):
            raise SimplydataError(
                f'dashed= in .draw_lines() should be True, False or a column, such as dashed="city", not {dashed!r}.')
        if dotted and dashed is not False:
            raise SimplydataError(".draw_lines() draws a line dashed or dotted, not both. Choose dashed= or dotted=.")
        if isinstance(dashed, str) and joined_by not in ("straight lines", "steps"):
            raise SimplydataError(f'dashed="{dashed}" gives each group its own dashes on straight lines; with '
                                  f'joined_by="{joined_by}" use dashed=True instead.')
        columns = self._wide_y("draw_lines", y, group, colour=colour, dashed=dashed if isinstance(dashed, str) else None,
                               colour_changes_with=colour_changes_with)
        check(self._data, x=x, y=None if columns else y, colour=group,
              dashed=dashed if isinstance(dashed, str) else None)
        self._need_axes("draw_lines")
        if error and joined_by not in ("straight lines", "steps"):
            raise SimplydataError(f'error= draws a band around straight lines; with joined_by="{joined_by}" leave '
                                  'out error= (or use joined_by="straight lines").')
        cues.check_switch("draw_lines", "in_row_order", in_row_order)
        if in_row_order and (error or show != "average" or joined_by != "straight lines"):
            raise SimplydataError("in_row_order=True draws every row as it is, joined in row order, so it takes no "
                                  "show=, error= or joined_by=.")
        move_layer_by = check_move("draw_lines", move_layer_by)
        if error:
            say_error(error, "Shaded band", interval)
        extra = {"in_row_order": True} if in_row_order else {}
        if interval is not None:
            extra["interval"] = interval
        if one_line_for_each is not None:
            lines = self._data[one_line_for_each].nunique()
            print(f'One line for each "{one_line_for_each}" ({lines} lines), each drawn as it is, not averaged; '
                  "colour= gives their colours (seaborn lineplot(units=..., estimator=None)).")
            extra["units"] = one_line_for_each
        if move_layer_by:
            extra["move_layer_by"] = move_layer_by
        if with_dots_every is not None:
            extra["dots_every"] = with_dots_every
        if colour_changes_with is not None:
            extra["colour_along"] = colour_changes_with
        if empty_cells != "leave out":
            extra["empty_cells"] = empty_cells
        return self._add("lines", "draw", _draw_lines, x=x, y=y, colour=colour, show=show,
                         error=error, dots=with_dots, dashed=dashed, transparency=transparency,
                         thickness=thickness, joined_by=joined_by, dotted=dotted, **extra)

    @friendly(others={"with_ellipse": "with_oval"})
    def draw_dots(self: _Same, x=None, y=None, colour=None, size=None, shape=None, transparency=None,
                  hollow=False, show=None, error=None, move_layer_by=None, with_oval=None,
                  packed_together=False, sizes_between=None, edge_colour=None, thickness=None) -> _Same:
        """Dots (a scatter chart).
        chart = sdata.chart(sdata.get_example("marks"))
        chart.draw_dots(x="hours", y="marks")

        colour="class" colours dots by group. size="height" makes dots bigger for bigger
        values, or size=10 makes all dots that big. shape="subject" gives each group a shape.
        transparency=0.5 makes dots half see-through, so dots on top of each other show.
        hollow=True draws only the outline of each dot, in its colour, so dots on top of each other show
        and groups differ in print. chart.use_shapes("circle", "square") chooses the shapes.
        With colour= a number column, dots get a smooth colour scale and a colour bar (as seaborn does) when the
        column holds more different numbers than there are colours for groups, or with chart.use_colour_scale(...),
        which also chooses the colours; a few numbers (1, 2, 3) stay groups, one colour each.
        show="average" draws one dot per group of x instead (or "median", "total" ..., as on bars), and
        error="standard error" (or "standard deviation", "confidence interval") adds error bars to it.
        move_layer_by=0.2 moves the dots (and their error bars) 0.2 along x, so a second layer of dots sits
        beside the first (seaborn so.Shift(x=0.2)); a group on a group axis is 1 wide:
          chart.draw_dots(x="class", y="marks", show="average", error="standard error", move_layer_by=0.2)
        with_oval=True draws an oval round the dots of each colour group that holds about 95 % of them if the two
        columns are normal (a confidence ellipse; with_ellipse= means the same); with_oval=0.68 holds about 68 %.
        It is the matplotlib gallery's confidence ellipse, from the averages, the spreads and the correlation of
        x and y, stretched to sqrt(chi2.ppf(0.95, 2)) = 2.45 standard deviations for 95 %:
          chart.draw_dots(x="hours", y="marks", colour="class", with_oval=True)
        packed_together=True (with size= a column, and no x= or y=) draws a circle for each row, as big as its
        size, packed together without axes (packed bubbles); chart.write_names_on_dots("country") writes the names
        in the circles.
        sizes_between=[15, 200] (with size= a column) makes the smallest value the smallest dot and the biggest
        value the biggest, in seaborn's units: the area of a dot in square points (seaborn scatterplot(sizes=(15,
        200)); size=10 on its own is a dot 10 points wide, an area of 100):
          chart.draw_dots(x="hours", y="marks", size="height", sizes_between=[15, 200])
        edge_colour="black" draws a line of that colour round each dot, and thickness=0.5 sets its width in points
        (matplotlib scatter(edgecolors=, linewidths=)): chart.draw_dots(x="hours", y="marks", edge_colour="black",
        thickness=0.5).
        """
        from .mpl_gaps import check_edges, with_edges

        edges = check_edges("draw_dots", edge_colour, thickness)
        oval = self._oval_share(with_oval)
        if sizes_between is not None:
            sizes_between = self._sizes_between(sizes_between, size)
        transparency = check_transparency("draw_dots", transparency)
        move = check_move("draw_dots", move_layer_by)
        extra = {"move_layer_by": move} if move else {}
        cues.check_switch("draw_dots", "hollow", hollow)
        cues.check_switch("draw_dots", "packed_together", packed_together)
        if packed_together:  # matplotlib gallery batches 5-6
            from .gallery_3d_flow import PACK_MOST, _draw_packed_dots

            if x is not None or y is not None or shape is not None or show is not None or error is not None \
                    or hollow or move or oval is not None:
                raise SimplydataError("packed_together=True packs the circles round the middle, with no axes, so it "
                                      "takes size= and colour= only (no x=, y=, shape=, show=, error=, hollow=, "
                                      "move_layer_by= or with_oval=).")
            if not isinstance(size, str):
                raise SimplydataError('packed_together=True makes each circle as big as its size, so it needs size= '
                                      'a column, for example chart.draw_dots(size="emissions", colour="continent", '
                                      "packed_together=True).")
            group, _ = colour_role(self._data, colour)
            check(self._data, size=size, colour=group)
            _check_numbers(self._data, "draw_dots", size=size)
            if len(self._data) > PACK_MOST:
                raise SimplydataError(f"packed_together=True packs up to {PACK_MOST:,} circles, and this table has "
                                      f"{len(self._data):,} rows. Keep the biggest first, for example with "
                                      "table.keep_rows_where(...).")
            self._need_axes("draw_dots")
            if edges:
                return self._add("dots", "draw", with_edges, draw=_draw_packed_dots, **edges, size=size,
                                 colour=colour, transparency=transparency)
            return self._add("dots", "draw", _draw_packed_dots, size=size, colour=colour, transparency=transparency)
        x, y = single_list(x, y)
        if x is None or y is None:
            raise SimplydataError('.draw_dots() needs x= and y=, for example chart.draw_dots(x="hours", y="marks").')
        if oval is not None and (show is not None or error is not None or move_layer_by is not None):
            raise SimplydataError("with_oval= draws an oval round the dots where they are, so it takes no show=, "
                                  "error= (one dot per group) or move_layer_by=. Leave them out.")
        if show is not None or error is not None:  # one dot per group (charts phase, batch 2)
            show = check_show("draw_dots", "average" if show is None else show)
            if SHOW[show] == "count":
                raise SimplydataError('.draw_dots() cannot use show="count". Use chart.draw_count_bars(x=...) to count.')
            check_error("draw_dots", error, show)
            error = error_code("draw_dots", error)
            if size is not None or shape is not None:
                raise SimplydataError(".draw_dots(show=...) draws one dot per group, so size= and shape= have no "
                                      "dots of their own to change. Leave them out.")
            group, _ = colour_role(self._data, colour)
            check(self._data, x=x, y=y, colour=group)
            self._need_axes("draw_dots")
            if error:
                say_error(error)
            from .more_charts import draw_average_dots

            if edges:
                return self._add("dots", "draw", with_edges, draw=draw_average_dots, **edges, x=x, y=y,
                                 colour=colour, show=show, error=error, transparency=transparency, **extra)
            return self._add("dots", "draw", draw_average_dots, x=x, y=y, colour=colour, show=show, error=error,
                             transparency=transparency, **extra)
        group, _ = colour_role(self._data, colour)
        size_col = size if not isinstance(size, (int, float)) else None
        check(self._data, x=x, y=y, colour=group, size=size_col, shape=shape)
        if oval is not None:
            self._check_ovals(x, y, group)
            extra["oval"] = oval
        if sizes_between is not None:
            low, high = sizes_between
            print(f'Dot sizes from {low:g} (the smallest "{size}") to {high:g} (the biggest), as areas in square points '
                  f"(seaborn scatterplot(sizes=({low:g}, {high:g})))."
            )
            extra["sizes_between"] = sizes_between
        self._need_axes("draw_dots")
        if edges:  # edge_colour= and thickness= (matplotlib gaps, batch 3): scatter(edgecolors=, linewidths=)
            return self._add("dots", "draw", with_edges, draw=_draw_dots, **edges, x=x, y=y, colour=colour,
                             size=size, shape=shape, transparency=transparency, hollow=hollow, **extra)
        return self._add("dots", "draw", _draw_dots, x=x, y=y, colour=colour, size=size, shape=shape,
                         transparency=transparency, hollow=hollow, **extra)

    @staticmethod
    def _sizes_between(sizes_between, size):
        """sizes_between=[15, 200] of draw_dots (missing-pieces names, item 22, approved by Manish 2026-11-30)."""
        if not isinstance(size, str):
            raise SimplydataError("sizes_between= sets the smallest and the biggest dot when size= is a column, for "
                                  'example chart.draw_dots(x="total_bill", y="tip", size="size", sizes_between=[15, '
                                  "200]).")
        pair = list(sizes_between) if is_listlike(sizes_between) and not isinstance(sizes_between, str) else None
        if (pair is None or len(pair) != 2
                or any(isinstance(v, bool) or not isinstance(v, (int, float, np.integer, np.floating)) for v in pair)
                or not 0 <= pair[0] < pair[1]):
            raise SimplydataError("sizes_between= is two numbers, the smallest dot first, such as sizes_between=[15, "
                                  f"200] (areas in square points, as seaborn sizes=), not {sizes_between!r}.")
        return [float(pair[0]), float(pair[1])]

    @staticmethod
    def _oval_share(with_oval):
        """with_oval= of draw_dots: True (95 %), a share between 0 and 1, or None/False (no oval)."""
        if with_oval is None or with_oval is False:
            return None
        if with_oval is True:
            return 0.95
        if isinstance(with_oval, (int, float, np.integer, np.floating)) and 0 < with_oval < 1:
            return float(with_oval)
        raise SimplydataError("with_oval= in .draw_dots() is True (an oval holding about 95 % of the dots) or the "
                              f"share it holds, a number between 0 and 1 such as 0.68, not {with_oval!r}.")

    def _check_ovals(self, x, y, group):
        """with_oval=: each group needs dots that spread along x and y, and the groups must be groups."""
        data = self._data
        if isinstance(group, str) and group in data.columns:
            if _is_number_column(data[group]) and scales.wanted(self._settings):
                raise SimplydataError("with_oval= draws one oval for each colour group, but with a colour scale the "
                                      f'colours of "{group}" stand for numbers, not groups. Leave out with_oval= or '
                                      "chart.use_colour_scale(...).")
        if not (isinstance(x, str) and isinstance(y, str)) or not isinstance(group, (str, type(None))):
            return  # lists of values: checked when drawn
        parts = [(None, data)] if group is None else [(g, data[data[group] == g])
                                                     for g in pd.unique(data[group].dropna())]
        for name, rows in parts:
            rows = rows[[x, y]].apply(pd.to_numeric, errors="coerce").dropna()
            try:
                _oval_numbers(rows[x], rows[y])
            except ValueError:
                where = "" if name is None else f' of group "{name}"'
                raise SimplydataError(f"with_oval= needs at least 3 dots that spread along x and along y, but the dots"
                                      f"{where} do not. Leave out with_oval=, or that group.") from None


    @staticmethod
    def _yes_no(word, **options):
        for option, value in options.items():
            if not isinstance(value, bool):
                raise SimplydataError(f"{option}= in .{word}() should be True or False, not {value!r}.")

    @friendly
    def draw_area(self: _Same, x=None, y=None, colour=None, stacked=False, transparency=None, thickness=None,
                  hatched=False, joined_by="straight lines", down_to=None, pattern_colour=None) -> _Same:
        """A line with the space under it coloured in.
        chart = sdata.chart(sdata.get_example("growth"))
        chart.draw_area(x="year", y="population", colour="country")

        colour="country" gives each group its own area; stacked=True piles the groups on top
        of each other, so with one row for each x and group the top edge shows the total. Several rows at the same
        x are averaged first, as in draw_lines(), and then the top edge is not the total: add the rows up first,
        for example with table.find_total_of("count", for_each_group_in=["day", "fruit"]).
        stacked="percent" makes each x 100 %, so the areas show shares. stacked="around the middle" piles them on both
        sides of a middle line, and stacked="stream" lets the piles flow around a wavy middle line (a streamgraph,
        matplotlib stackplot baseline="weighted_wiggle").
        joined_by="steps" draws each value as a flat step until the next x (as draw_lines does), and down_to=10
        fills down to 10 instead of 0 (matplotlib stairs(fill=True, baseline=)).
        transparency=0.3 sets how see-through the coloured space is (0 is solid);
        thickness=3 makes its top line thicker. hatched=True fills each area with its own pattern, and
        pattern_colour="white" draws those patterns in that colour (normally black or white, whichever shows).
        """
        from .more_charts import check_stacked

        transparency = check_transparency("draw_area", transparency)
        thickness = check_thickness("draw_area", thickness)
        self._yes_no("draw_area", hatched=hatched)
        pattern_colour = check_pattern_colour("draw_area", pattern_colour, hatched)
        stacked = check_stacked("draw_area", stacked, more=AREA_STACKS)
        self._check_choice("draw_area", "joined_by", joined_by, AREA_JOINS)
        if down_to is not None:
            if isinstance(down_to, bool) or not isinstance(down_to, (int, float, np.integer, np.floating)) \
                    or not math.isfinite(down_to):
                raise SimplydataError(f"down_to= in .draw_area() is the level the area is filled down to, a number "
                                      f"such as down_to=0, not {down_to!r}.")
            if stacked:
                raise SimplydataError("down_to= fills each area down to a level; stacked areas sit on each other, so "
                                      "leave out down_to= or stacked=.")
            down_to = float(down_to)
        if joined_by == "steps" and stacked:
            raise SimplydataError('joined_by="steps" draws each area as steps; stacked areas are joined by straight '
                                  'lines. Leave out joined_by= or stacked=.')
        if stacked == "percent":
            from .more_charts import check_no_negatives

            check_no_negatives(self._data, "draw_area", y)
        x, y = single_list(x, y)
        if x is None or y is None:
            raise SimplydataError('.draw_area() needs x= and y=, for example chart.draw_area(x="year", y="population").')
        group, _ = colour_role(self._data, colour)
        if stacked and group is None:
            raise SimplydataError('stacked=True needs groups to stack: add colour="a column".')
        check(self._data, x=x, y=y, colour=group)
        _check_numbers(self._data, "draw_area", y=y)
        self._need_axes("draw_area")
        extra = {}
        if joined_by != "straight lines":
            extra["joined_by"] = joined_by
        if down_to is not None:
            extra["down_to"] = down_to
        if pattern_colour is not None:
            extra["pattern_colour"] = pattern_colour
        return self._add("area", "draw", _draw_area, x=x, y=y, colour=colour, stacked=stacked,
                         transparency=transparency, thickness=thickness, hatched=hatched, **extra)

    @friendly(renamed={"bins": "with_bins", "steps": ("drawn_as", {True: "outline", False: None})})
    def draw_histogram(self: _Same, x=None, with_bins=None, colour=None, show="count", stacked=False,
                       drawn_as="bars", cumulative=False, bin_width=None, transparency=None, thickness=None,
                       y=None, hatched=False, weights=None, back_to_back=False, pattern_colour=None,
                       side_by_side=False, out_of=None, sideways=False) -> _Same:
        """Bars that count how many values fall in each range.
        chart = sdata.chart(sdata.get_example("marks"))
        chart.draw_histogram(x="marks", with_bins=10)

        with_bins= is how many bars (normally 10), or a list of where each bar starts and ends;
        bin_width=5 makes every bar 5 wide instead.
        show= is what the height of a bar means: "count" (normal), "percent" (of the whole table)
        or "density" (the bars have an area of 1, to compare with a density curve).
        colour="class" draws one see-through histogram per group; with show="percent" the percents are of the
        whole table, so all the groups' bars together make 100 % (seaborn's default); with show="density" each
        group is worked out on its own. stacked=True piles the groups on top
        of each other instead (then the whole stack makes 100 %).
        drawn_as="outline" draws only the outline, as steps; cumulative=True adds up from the left,
        so each bar counts the values up to its right edge.
        transparency=0.5 makes the bars half see-through; thickness= sets the outline width.
        hatched=True fills each group's bars with its own pattern; pattern_colour="white" draws the patterns
        in that colour (normally black or white, whichever shows on the fill).
        y="hours" counts pairs of values instead: a grid of squares coloured by how many rows fall in
        each, with a colour bar (a two-way histogram).
        weights="how_many" counts each row as many times as the number in that column (seaborn histplot weights=),
        for a table of your own that already holds counts: chart.draw_histogram(x="length", weights="how_many").
        back_to_back=True with colour= a column of two groups draws the first group's bars upwards and the second
        group's downwards from one line, in the same bins (a back-to-back histogram, or population pyramid; the
        numbers on the y axis have no minus sign); on the "school" table:
          chart = sdata.chart(sdata.get_example("school"))
          chart.draw_histogram(x="marks", colour="breakfast", back_to_back=True)
        The first group is the one listed first: numbers from small to big, words in the order they first appear.
        side_by_side=True with colour= puts the bars of the groups next to each other in each bin, instead of over
        each other (seaborn histplot(multiple="dodge")):
          chart.draw_histogram(x="marks", colour="class", side_by_side=True)
        out_of="all rows" with colour= and show="density" works out every group out of all the rows,
        so the groups' bars together have an area of 1 and a small group stays small (seaborn
        common_norm=True); normally each group is worked out on its own (show="percent" is always of all the rows):
          chart.draw_histogram(x="marks", colour="class", show="density", out_of="all rows")
        sideways=True lays the bars down, as draw_bars does: the values go up the y-axis and the counts along the
        x-axis (seaborn histplot(y=...)): chart.draw_histogram(x="marks", sideways=True)
        """
        transparency = check_transparency("draw_histogram", transparency)
        self._yes_no("draw_histogram", sideways=sideways)
        if sideways and (y is not None or back_to_back):
            raise SimplydataError("sideways=True lays the bars of one column down; "
                                  + ("y= draws a grid of squares" if y is not None
                                     else "back_to_back=True draws one group upwards and the other downwards")
                                  + ", which does not lie down. Leave out one of them.")
        thickness = check_thickness("draw_histogram", thickness)
        self._check_choice("draw_histogram", "show", show, HISTOGRAM_SHOW)
        self._check_choice("draw_histogram", "drawn_as", drawn_as, HISTOGRAM_DRAWN_AS)
        self._yes_no("draw_histogram", stacked=stacked, cumulative=cumulative, hatched=hatched,
                     back_to_back=back_to_back, side_by_side=side_by_side)
        if out_of is not None:
            self._check_choice("draw_histogram", "out_of", out_of, HISTOGRAM_OUT_OF)
        pattern_colour = check_pattern_colour("draw_histogram", pattern_colour, hatched)
        if hatched and drawn_as == "outline":
            raise SimplydataError('.draw_histogram() fills the bars with patterns with hatched=True, but '
                                  'drawn_as="outline" draws only their outline. Choose one.')
        if x is None:
            x = self._only_column()  # numbers.start_chart(): one column, nothing to choose (as plt.hist(numbers))
        if x is None:
            raise SimplydataError('.draw_histogram() needs x=, for example chart.draw_histogram(x="marks").')
        if y is not None:  # a two-way histogram (charts phase, batch 2)
            if stacked or cumulative or hatched or bin_width is not None or drawn_as != "bars":
                raise SimplydataError(".draw_histogram(x=, y=) draws a grid of squares, so stacked=, cumulative=, "
                                      "hatched=, bin_width= and drawn_as= do not go with it. Leave them out.")
            if with_bins is not None and (isinstance(with_bins, bool) or not isinstance(with_bins, (int, np.integer))):
                raise SimplydataError(".draw_histogram(x=, y=) takes with_bins= as one whole number (the bins along "
                                      "each axis), such as with_bins=10.")
        if with_bins is not None and bin_width is not None:
            raise SimplydataError(
                ".draw_histogram() takes with_bins= or bin_width=, not both: bin_width= already says where the bars go.")
        if bin_width is not None and (isinstance(bin_width, bool) or not isinstance(bin_width, (int, float, np.number))
                                      or not np.isfinite(bin_width) or bin_width <= 0):
            raise SimplydataError(
                f"bin_width= should be a number bigger than 0, such as bin_width=5, not {bin_width!r}.")
        if with_bins is not None and (isinstance(with_bins, bool) or not (
            (isinstance(with_bins, (int, np.integer)) and with_bins >= 1)
            or (isinstance(with_bins, (list, tuple, np.ndarray)) and len(with_bins) >= 2
                and all(isinstance(b, (int, float, np.number)) for b in with_bins)
                and all(a < b for a, b in zip(with_bins[:-1], with_bins[1:])))
        )):
            raise SimplydataError(
                f"with_bins= should be a whole number of bars (such as with_bins=10) or a list of edges\n"
                f"going up (such as with_bins=[0, 50, 70, 100]), not {with_bins!r}."
            )
        if with_bins is not None and not isinstance(with_bins, (int, np.integer)):
            with_bins = [float(b) for b in with_bins]
        group, _ = colour_role(self._data, colour)
        if stacked and group is None:
            raise SimplydataError('stacked=True needs groups to stack: add colour="a column".')
        if weights is not None:  # matplotlib gallery batch 4
            if not isinstance(weights, str):
                raise SimplydataError("weights= in .draw_histogram() is the column that says how many times each row "
                                      f'counts, such as weights="how_many", not {weights!r}.')
            if y is not None:
                raise SimplydataError(".draw_histogram(x=, y=) counts pairs of values in squares; weights= is for "
                                      "one column of values. Leave out weights= or y=.")
            check(self._data, weights=weights)
            _check_numbers(self._data, "draw_histogram", weights=weights)
            if (pd.to_numeric(self._data[weights], errors="coerce") < 0).any():
                raise SimplydataError(f'weights="{weights}" says how many times each row counts, so it cannot hold '
                                      "numbers below 0.")
        if side_by_side:
            if stacked or back_to_back or y is not None:
                raise SimplydataError("side_by_side=True puts the groups' bars next to each other, so stacked=, "
                                      "back_to_back= and y= do not go with it. Choose one.")
            if group is None or not isinstance(group, str):
                raise SimplydataError("side_by_side=True puts the bars of the groups next to each other, so it needs "
                                      'colour= a column, for example chart.draw_histogram(x="marks", colour="class", '
                                      "side_by_side=True).")
        if out_of is not None:
            if group is None or not isinstance(group, str) or show == "count" or y is not None or back_to_back:
                raise SimplydataError('out_of="all rows" works out the groups of colour= out of all the rows, so it '
                                      'needs colour= a column and show="density" or "percent" (counts are counts '
                                      'either way), for example chart.draw_histogram(x="marks", colour="class", '
                                      'show="density", out_of="all rows").')
        if back_to_back:
            if stacked or cumulative or y is not None or drawn_as != "bars":
                raise SimplydataError("back_to_back=True draws one group upwards and the other downwards, so "
                                      "stacked=, cumulative=, drawn_as= and y= do not go with it. Leave them out.")
            if group is None or not isinstance(group, str):
                raise SimplydataError("back_to_back=True draws one group upwards and the other downwards, so it needs "
                                      'colour= a column with two groups, for example chart.draw_histogram(x="marks", '
                                      'colour="sex", back_to_back=True).')
            check(self._data, x=x, colour=group)
            # the groups are counted on the rows that are drawn: a row with no x (or no weight) is left out
            usable = self._data.dropna(subset=[x] + ([weights] if weights is not None else []))
            usable = usable[pd.to_numeric(usable[x], errors="coerce").notna()]
            found = list(pd.unique(usable[group].dropna()))
            if len(found) != 2:
                empty = [g for g in pd.unique(self._data[group].dropna()) if g not in found]
                raise SimplydataError(
                    f'back_to_back=True needs exactly two groups in colour="{group}" (one up, one down), but the rows '
                    f'with a value in x="{x}" have {len(found)}'
                    + (f": {', '.join(map(str, found[:6]))}" if found else "") + "."
                    + (f"\nNo value in x=\"{x}\" for: {', '.join(map(str, empty[:6]))}." if empty else "")
                    + "\nKeep two groups that have values (table.keep_rows_where(...)), or leave out "
                      "back_to_back=True.")
        check(self._data, x=x, y=y, colour=group)
        _check_numbers(self._data, "draw_histogram", x=x, y=y)
        if bin_width is not None and isinstance(x, str) and x in self._data.columns:
            spread = pd.to_numeric(self._data[x], errors="coerce").agg(["min", "max"])
            if spread.notna().all() and (spread["max"] - spread["min"]) / bin_width > 1000:
                raise SimplydataError(
                    f".draw_histogram(bin_width={bin_width:g}) would make more than 1000 bars for \"{x}\".\n"
                    "Choose a wider bin_width=.")
        self._need_axes("draw_histogram")
        if out_of is not None:
            print(f'Every group of "{group}" is worked out out of all the rows, so the bars of all the groups together '
                  + ("have an area of 1" if show == "density" else "make 100 %")
                  + " and a small group stays small (seaborn common_norm=True).")
        return self._add("histogram", "draw", _draw_histogram, x=x, bins=with_bins, colour=colour, show=show,
                         stacked=stacked, steps=drawn_as == "outline", cumulative=cumulative,
                         bin_width=None if bin_width is None else float(bin_width),
                         transparency=transparency, thickness=thickness, hatched=hatched, y=y,
                         **{k: v for k, v in (("weights", weights), ("back_to_back", back_to_back),
                                              ("pattern_colour", pattern_colour), ("side_by_side", side_by_side),
                                              ("out_of", out_of), ("sideways", sideways))
                            if v is not None and v is not False})

    def _boxes_or_violins(self, word, x, y, colour, transparency=None, thickness=None, in_halves=False,
                          more=None, sideways=False):
        said = self._public_name(word)  # the step keeps its inner name; messages use the word as written
        transparency = check_transparency(said, transparency)
        thickness = check_thickness(said, thickness)
        self._yes_no(said, sideways=sideways)
        if sideways:
            more = {**(more or {}), "sideways": True}
        if x is None and y is None:
            raise SimplydataError(
                f'.{said}() needs y= (and usually x=), for example chart.{said}(x="class", y="marks").'
            )
        group, _ = colour_role(self._data, colour)
        columns = self._wide_y(said, y, group, colour=colour, own_colours=x is not None, in_halves=in_halves)
        check(self._data, x=x, y=None if columns else y, colour=group)
        self._need_axes(said)
        role, values = ("y", y) if y is not None else ("x", x)
        empty = (word == "boxes" and not columns and isinstance(values, str) and values in self._data.columns
                 and not self._data[values].notna().any())
        if empty:  # matplotlib's boxplot fails on a column with no values at all (cross-talk sweep 2026-12-01, C7)
            raise SimplydataError(f'.{said}() needs numbers in {role}=, but every cell of "{values}" is empty, so '
                                  "there is no box to draw.\nPick a column that has values, or fill its empty cells "
                                  "first if you know them.")
        if in_halves:  # charts phase, batch 2
            self._yes_no(said, in_halves=in_halves)
            if group is None:
                raise SimplydataError(f".{said}(in_halves=True) shows two groups as the two halves of each violin, so "
                                      "it needs colour= a column with two groups, for example\n"
                                      f'    chart.{said}(x="class", y="marks", colour="breakfast", in_halves=True) '
                                      '(with sdata.get_example("school"))')
            if isinstance(group, str) and group in self._data.columns:
                found = [str(g) for g in pd.unique(self._data[group].dropna())]
                if len(found) != 2:
                    raise SimplydataError(
                        f'.{said}(in_halves=True) puts one group in each half of a violin, so colour= needs a column '
                        f'with exactly two groups, but "{group}" has {len(found)}: ' + ", ".join(found) + ".\n"
                        "Keep two of them first (table.keep_rows_where(...)), or leave out in_halves=True.")
        return self._add(word, "draw", _draw_boxes, x=x, y=y, colour=colour, violins=word == "violins",
                         transparency=transparency, thickness=thickness, split=bool(in_halves), **(more or {}))

    @staticmethod
    def _whiskers_reach(whiskers_reach):
        """whiskers_reach= of draw_boxes -> matplotlib's whis=: a number (times the box height), [low, high]
        percents, or "all values" (0 to 100 percent)."""
        if whiskers_reach is None:
            return None
        if whiskers_reach == "all values":
            return (0.0, 100.0)
        if isinstance(whiskers_reach, (int, float, np.integer, np.floating)) and not isinstance(whiskers_reach, bool):
            if math.isfinite(whiskers_reach) and whiskers_reach > 0:
                return float(whiskers_reach)
        elif is_listlike(whiskers_reach) and not isinstance(whiskers_reach, str) and len(whiskers_reach) == 2:
            low, high = whiskers_reach
            plain = all(isinstance(v, (int, float, np.integer, np.floating)) and not isinstance(v, bool)
                        for v in (low, high))
            if plain and 0 <= low < high <= 100:
                return (float(low), float(high))
        raise SimplydataError(
            "whiskers_reach= in .draw_boxes() says how far the whiskers reach: a number of box heights such as 1.5 "
            '(the normal), two percents such as [5, 95], or "all values" (from the smallest to the largest), not '
            f"{whiskers_reach!r}.")

    def _summary_boxes(self, x, y, colour, transparency, thickness, median, middle_half, whisker_ends, options):
        """draw_boxes(median=, middle_half=, whisker_ends=): checked here, drawn by _draw_summary_boxes."""
        given = {"median": median, "middle_half": middle_half, "whisker_ends": whisker_ends}
        missing = [k for k, v in given.items() if v is None]
        if missing:
            raise SimplydataError(
                "draw_boxes() draws boxes from numbers already worked out with median=, middle_half= and whisker_ends= "
                "together; " + " and ".join(f"{k}=" for k in missing) + " missing. For example\n"
                '    chart.draw_boxes(x="site", median="med", middle_half=["q1", "q3"], whisker_ends=["low", "high"])')
        if y is not None or any(v is not None and v is not False for v in options.values()):
            raise SimplydataError(
                "draw_boxes(median=, middle_half=, whisker_ends=) draws each box from those numbers, so it takes no y= "
                "(the values), notched=, with_average_mark= or whiskers_reach=, which need the values themselves.")
        if not isinstance(median, str):
            raise SimplydataError(f'median= in .draw_boxes() is a column name such as median="med", not {median!r}.')
        for name, pair in (("middle_half", middle_half), ("whisker_ends", whisker_ends)):
            if isinstance(pair, str) or not is_listlike(pair) or len(pair) != 2 or not all(isinstance(c, str)
                                                                                          for c in pair):
                raise SimplydataError(f"{name}= in .draw_boxes() is two column names, the low end first, such as "
                                      f'{name}=["low", "high"], not {pair!r}.')
        transparency = check_transparency("draw_boxes", transparency)
        thickness = check_thickness("draw_boxes", thickness)
        group, fixed = colour_role(self._data, colour)
        if group is not None and group != x:
            raise SimplydataError("draw_boxes(median=, ...) draws one box for each group of x, so colour= is a colour "
                                  "name, or the x column itself (each box its own colour).")
        (q1, q3), (low, high) = middle_half, whisker_ends
        columns = {"median": median, "middle_half": q1, "middle half": q3, "whisker_ends": low, "whisker ends": high}
        check(self._data, x=x, **{k.replace(" ", "_") + ("_high" if " " in k else ""): v for k, v in columns.items()})
        _check_numbers(self._data, "draw_boxes", median=median, middle_half=q1, whisker_ends=low)
        _check_numbers(self._data, "draw_boxes", middle_half=q3, whisker_ends=high)
        data = self._data
        if x is not None and data[x].dropna().duplicated().any():
            twice = data[x][data[x].duplicated()].iloc[0]
            raise SimplydataError(f'draw_boxes(median=, ...) draws one box per row, but {x} = {twice} is in more than '
                                  "one row. Give each group one row of numbers.")
        if x is None and len(data) != 1:
            raise SimplydataError("draw_boxes(median=, ...) without x= draws one box, so the table needs one row; "
                                  'give x= the column that names each box, such as x="site".')
        order = [low, q1, median, q3, high]
        numbers = data[order].apply(pd.to_numeric, errors="coerce")
        if numbers.isna().any().any():
            raise SimplydataError("draw_boxes(median=, ...) needs all five numbers in every row (whisker end, box "
                                  "edge, median, box edge, whisker end); some are empty.")
        wrong = (numbers.diff(axis=1).iloc[:, 1:] < 0).any(axis=1)
        if wrong.any():
            at = data.index[wrong.to_numpy()][0]
            name = f" ({x} = {data.loc[at, x]})" if x is not None else ""
            raise SimplydataError(f"draw_boxes(median=, ...) needs the numbers of each row in order: {low} <= {q1} <= "
                                  f"{median} <= {q3} <= {high}, but row {at}{name} is not.")
        self._need_axes("draw_boxes")
        return self._add("boxes", "draw", _draw_summary_boxes, x=x, median=median, middle_half=[q1, q3],
                         whisker_ends=[low, high], colour=colour, transparency=transparency, thickness=thickness)

    @friendly
    def draw_boxes(self: _Same, x=None, y=None, colour=None, transparency=None, thickness=None, notched=False,
                   with_average_mark=False, whiskers_reach=None, median=None, middle_half=None,
                   whisker_ends=None, drawn_as=None, sideways=False) -> _Same:
        """Boxes that show the middle half of the values and the median.
        chart = sdata.chart(sdata.get_example("marks"))
        chart.draw_boxes(x="class", y="marks")

        The line in the box is the median, the box holds the middle half of the values,
        the whiskers reach the rest, and lone dots are values far away from the others.
        y=["Jan", "Feb", "Mar"], names of columns of a wide table, draws one box for each column (as seaborn does
        with a wide table); with x= too, the columns are colour groups beside each other.
        transparency=0.5 makes the boxes half see-through; thickness= sets the width of their lines.
        notched=True cuts a notch round the median that shows how sure it is (McGill, Tukey and Larsen 1978):
        when the notches of two boxes do not overlap, that is evidence that their medians differ (roughly at the 5 %
        level, for two boxes; it is no proof, and not a test of many boxes at once).
        with_average_mark=True also marks the average of each box.
        whiskers_reach= says how far the whiskers may reach: 1.5 times the box height (the normal), two percents
        such as [5, 95], or "all values" (from the smallest to the largest, so no lone dots); each whisker ends at
        the furthest value inside that reach, as in matplotlib:
          chart.draw_boxes(x="class", y="marks", notched=True, with_average_mark=True, whiskers_reach=[5, 95])
        median=, middle_half= and whisker_ends= draw the boxes from numbers already worked out (one row per box,
        no values), with matplotlib Axes.bxp: the median, the two edges of the box and the two ends of the whiskers;
        with a table of your own that has these columns:
          chart.draw_boxes(x="site", median="med", middle_half=["q1", "q3"], whisker_ends=["low", "high"])
        drawn_as="boxes in boxes" draws a box inside a box, each one smaller: the middle half, then the middle
        three quarters, and so on outwards (letter values, Hofmann, Wickham and Kafadar 2017; seaborn boxenplot,
        R lvplot). They show the ends of big groups better than whiskers do:
          chart.draw_boxes(x="class", y="marks", drawn_as="boxes in boxes")
        sideways=True lays the boxes down, as draw_bars does: the groups of x go up the y-axis and the values along
        the x-axis (seaborn boxplot(orient="h")): chart.draw_boxes(x="class", y="marks", sideways=True)
        """
        if drawn_as is not None:
            self._check_choice("draw_boxes", "drawn_as", drawn_as, ["boxes in boxes"])
            given = [f"{k}=" for k, v in (("notched", notched), ("with_average_mark", with_average_mark),
                                          ("whiskers_reach", whiskers_reach), ("median", median),
                                          ("middle_half", middle_half), ("whisker_ends", whisker_ends))
                     if v is not None and v is not False]
            if given:
                raise SimplydataError(f'drawn_as="boxes in boxes" has no whiskers, notches or average marks, so it '
                                      f"takes no {', '.join(given)}. Leave {'it' if len(given) == 1 else 'them'} out.")
            return self._boxes_or_violins("boxes", x, y, colour, transparency, thickness,
                                          more={"boxes_in_boxes": True}, sideways=sideways)
        options = {"notched": notched, "with_average_mark": with_average_mark, "whiskers_reach": whiskers_reach}
        if median is not None or middle_half is not None or whisker_ends is not None:
            if sideways is not False:
                raise SimplydataError("sideways=True lays down boxes drawn from the values; boxes drawn from numbers "
                                      "already worked out (median=, middle_half=, whisker_ends=) stand upright.\n"
                                      'Leave out sideways=, or draw from the values: chart.draw_boxes(x="class", '
                                      'y="marks", sideways=True).')
            return self._summary_boxes(x, y, colour, transparency, thickness, median, middle_half, whisker_ends,
                                       options)
        self._yes_no("draw_boxes", notched=notched, with_average_mark=with_average_mark)
        whis = self._whiskers_reach(whiskers_reach)
        box = {k: v for k, v in (("notch", notched), ("showmeans", with_average_mark), ("whis", whis))
               if v is not None and v is not False}
        return self._boxes_or_violins("boxes", x, y, colour, transparency, thickness,
                                      more={"box_options": box} if box else None, sideways=sideways)

    def _violin_bars(self, x, y, colour, transparency, thickness, in_halves, inside):
        """draw_violins(drawn_as="bars"): checked here, drawn by _draw_violin_bars."""
        if in_halves is not False or inside is not INSIDE_BY_DEFAULT:
            raise SimplydataError('drawn_as="bars" draws each group as a histogram on its side, so it takes no '
                                  "in_halves= or inside=. Leave them out.")
        transparency = check_transparency("draw_violins", transparency)
        thickness = check_thickness("draw_violins", thickness)
        if y is None:
            raise SimplydataError('.draw_violins(drawn_as="bars") needs y= (the values) and usually x= (the groups), '
                                  'for example chart.draw_violins(x="class", y="marks", drawn_as="bars").')
        group, _ = colour_role(self._data, colour)
        if group is not None and group != x:
            raise SimplydataError('drawn_as="bars" draws one histogram for each group of x, so colour= is a colour '
                                  "name, or the x column itself (each group its own colour).")
        check(self._data, x=x, y=y, colour=group)
        _check_numbers(self._data, "draw_violins", y=y)
        self._need_axes("draw_violins")
        return self._add("violins", "draw", _draw_violin_bars, x=x, y=y, colour=colour, transparency=transparency,
                         thickness=thickness, drawn_as="bars")

    @friendly(others={"split": "in_halves"})
    def draw_violins(self: _Same, x=None, y=None, colour=None, transparency=None, thickness=None,
                     in_halves=False, inside=INSIDE_BY_DEFAULT, drawn_as=None, smoothness=None,
                     sideways=False) -> _Same:
        """Shapes that are wide where many values are.
        chart = sdata.chart(sdata.get_example("marks"))
        chart.draw_violins(x="class", y="marks")

        Each violin stops at the smallest and the largest value; the small box inside
        shows the middle half of the values.
        y=["Jan", "Feb", "Mar"], names of columns of a wide table, draws one violin for each column.
        transparency=0.5 makes the violins half see-through; thickness= sets the width of their lines.
        in_halves=True with colour= a column of two groups draws one group as the left half of each
        violin and the other as the right half, so the two shapes meet in the middle.
        inside= says what is drawn inside each violin: "box" (the small box, normal), "quartile lines" (lines at
        the quarter points: the median and the two edges of the middle half), "dots" (each value) or None
        (nothing): chart.draw_violins(x="class", y="marks", inside="quartile lines").
        drawn_as="bars" draws each group as a histogram laid on its side and centred on its place, like a violin
        made of bars: 10 bins over the range of all the values, and the widest bar of all 0.8 of the room for a
        group, so the counts of the groups compare: chart.draw_violins(x="class", y="marks", drawn_as="bars").
        smoothness= says how smooth the shapes are: 1 is usual, 0.5 follows the values more closely and 2 is
        smoother (seaborn violinplot(bw_adjust=0.5)): chart.draw_violins(x="class", y="marks", smoothness=0.5)
        sideways=True lays the violins down, as draw_bars does: the groups of x go up the y-axis and the values along
        the x-axis (seaborn violinplot(orient="h")): chart.draw_violins(x="class", y="marks", sideways=True)
        """
        if inside is not INSIDE_BY_DEFAULT:
            self._check_choice("draw_violins", "inside", inside, list(VIOLIN_INSIDE))
        smoothness = check_smoothness("draw_violins", smoothness)
        if drawn_as is not None:
            self._check_choice("draw_violins", "drawn_as", drawn_as, ["bars"])
            if smoothness is not None:
                raise SimplydataError('smoothness= smooths the violin shapes; drawn_as="bars" draws histograms, '
                                      "which have no smoothing. Leave out one of them.")
            if sideways is not False:
                raise SimplydataError('drawn_as="bars" already lays a histogram on its side in each group, so it '
                                      "takes no sideways=. Leave out one of them.")
            return self._violin_bars(x, y, colour, transparency, thickness, in_halves, inside)
        more = {"inside": inside} if inside is not INSIDE_BY_DEFAULT else None
        if smoothness is not None:
            say_smoothness(smoothness)
            more = {**(more or {}), "smoothness": smoothness}
        return self._boxes_or_violins("violins", x, y, colour, transparency, thickness, in_halves, more=more,
                                      sideways=sideways)


    @friendly
    def draw_count_bars(self: _Same, x=None, colour=None, sideways=False, transparency=None, stacked=False,
                        show="count") -> _Same:
        """Bars that count how many rows each group has.
        chart = sdata.chart(sdata.get_example("fruit"))
        chart.draw_count_bars(x="fruit", colour="shop")

        colour="shop" splits each bar by group; sideways=True lays the bars down.
        transparency=0.5 makes them half see-through (0 is solid).
        stacked=True puts the groups of colour= on top of each other; stacked="percent" makes each stack 100 %, so
        the bars show shares (as draw_bars; ggplot2 position = "fill", seaborn histplot(multiple="fill")):
          chart.draw_count_bars(x="fruit", colour="shop", stacked="percent")
        show="percent" draws percents instead of counts, of the whole table: all the bars together make 100 %, also
        with colour= (seaborn countplot(stat="percent")): chart.draw_count_bars(x="fruit", show="percent")
        In the order of the table, as seaborn countplot; .order_x(biggest_first=True) puts the commonest first.
        """
        transparency = check_transparency("draw_count_bars", transparency)
        self._yes_no("draw_count_bars", sideways=sideways)
        if show == "density":
            raise SimplydataError('.draw_count_bars() counts groups, which have no width, so show="density" does not go '
                                  'with it (seaborn countplot has no density). Use show="count" or show="percent", '
                                  'for example chart.draw_count_bars(x="fruit", show="percent").')
        self._check_choice("draw_count_bars", "show", show, ("count", "percent"))
        if show == "percent" and stacked is not False:
            raise SimplydataError('.draw_count_bars() takes show="percent" (percent of the whole table) or stacked=, not '
                                  'both. For each stack to make 100 %, write chart.draw_count_bars(x="fruit", '
                                  'colour="shop", stacked="percent").')
        if stacked not in (True, False, "percent") or (stacked is not False and colour is None):
            raise SimplydataError('stacked= is True, False or "percent", and it stacks the groups of colour=, for example '
                                  'chart.draw_count_bars(x="fruit", colour="shop", stacked="percent").')
        if x is None:
            raise SimplydataError('.draw_count_bars() needs x=, for example chart.draw_count_bars(x="fruit").')
        group, _ = colour_role(self._data, colour)
        check(self._data, x=x, colour=group)
        self._need_axes("draw_count_bars")
        extra = {"stat": "percent"} if show == "percent" else {}
        return self._add("count_bars", "draw", _draw_bars, x=x, y=None, colour=colour, show="count",
                         error=None, stacked=stacked, sideways=sideways, transparency=transparency, **extra)

    @friendly
    def draw_all_dots(self: _Same, x=None, y=None, colour=None, transparency=None, move_layer_by=None) -> _Same:
        """Every value as a dot, spread out so no dot hides another.
        chart = sdata.chart(sdata.get_example("marks"))
        chart.draw_all_dots(x="class", y="marks")

        Good on top of .draw_boxes() or .draw_violins(), to show each value as well; there the dots are dark
        grey, so they stand out (colour= still chooses your own).
        transparency=0.5 makes them half see-through (0 is solid).
        move_layer_by=0.3 moves the dots 0.3 along x, beside the boxes instead of on them (seaborn so.Shift).
        """
        transparency = check_transparency("draw_all_dots", transparency)
        move = check_move("draw_all_dots", move_layer_by)
        if x is None and y is None:
            raise SimplydataError(
                '.draw_all_dots() needs y= (and usually x=), for example chart.draw_all_dots(x="class", y="marks").'
            )
        group, _ = colour_role(self._data, colour)
        check(self._data, x=x, y=y, colour=group)
        self._need_axes("draw_all_dots")
        return self._add("all_dots", "draw", _draw_all_dots, x=x, y=y, colour=colour, transparency=transparency,
                         **({"move_layer_by": move} if move else {}))

    @friendly
    def draw_dashes(self: _Same, x=None, y=None, colour=None, width=0.8, thickness=None, transparency=None,
                    move_layer_by=None) -> _Same:
        """A short flat line for each value.
        chart = sdata.chart(sdata.get_example("marks"))
        chart.draw_dashes(x="class", y="marks")

        Each value is a dash across its group's place on the x axis, so values that are the same lie on top of
        each other and the spread of each group shows at a glance (seaborn so.Dash; a strip of dots without the
        sideways spread). width=0.8 is how wide each dash is (a group on a group axis is 1 wide);
        colour="subject" colours the dashes by group; thickness=3 draws thicker dashes (normal is 2, in
        points); transparency=0.5 makes them half see-through, so a pile of the same values looks darker.
        move_layer_by=0.2 moves them along x (seaborn so.Shift), beside another layer.
        """
        transparency = check_transparency("draw_dashes", transparency)
        thickness = check_thickness("draw_dashes", thickness)
        if isinstance(width, bool) or not isinstance(width, (int, float)) or not 0 < width <= 1:
            raise SimplydataError(".draw_dashes() needs width= as a number above 0 and at most 1, such as width=0.8.")
        x, y = single_list(x, y)
        if x is None or y is None:
            raise SimplydataError('.draw_dashes() needs x= and y=, for example chart.draw_dashes(x="class", '
                                  'y="marks").')
        group, _ = colour_role(self._data, colour)
        check(self._data, x=x, y=y, colour=group)
        _check_numbers(self._data, "draw_dashes", y=y)
        self._need_axes("draw_dashes")
        move = check_move("draw_dashes", move_layer_by)
        return self._add("dashes", "draw", _draw_dashes, x=x, y=y, colour=colour, width=float(width),
                         thickness=thickness, transparency=transparency, **({"move_layer_by": move} if move else {}))

    @friendly
    def draw_density(self: _Same, x=None, colour=None, transparency=None, thickness=None, y=None,
                     filled=False, smoothness=None, out_of=None) -> _Same:
        """A smooth curve that is high where many values are.
        chart = sdata.chart(sdata.get_example("marks"))
        chart.draw_density(x="marks", colour="class")

        colour="class" draws one curve per group; each curve has an area of 1.
        thickness=3 draws thicker curves; transparency=0.5 makes them half see-through.
        y="hours" draws where pairs of values are common instead: rings of equal height, like a map
        (two-way density contours).
        filled=True colours the area under each curve (or between the rings), as on draw_contour (seaborn
        kdeplot(fill=True), ggplot2 geom_density(fill=)): chart.draw_density(x="marks", colour="class", filled=True)
        smoothness= says how smooth the curve is: 1 is the usual curve, smoothness=0.25 follows the values closely
        and smoothness=2 is smoother (it multiplies the bandwidth: seaborn kdeplot(bw_adjust=0.25)), as on the
        curve words, where bigger is smoother too: chart.draw_density(x="marks", smoothness=0.5)
        out_of="all rows" with colour= works out every group out of all the rows, so the curves of all the groups
        together have an area of 1 and a small group stays small (seaborn kdeplot(common_norm=True)):
          chart.draw_density(x="marks", colour="class", out_of="all rows")
        """
        self._yes_no("draw_density", filled=filled)
        smoothness = check_smoothness("draw_density", smoothness)
        if out_of is not None:
            self._check_choice("draw_density", "out_of", out_of, HISTOGRAM_OUT_OF)
            if colour is None or not isinstance(colour_role(self._data, colour)[0], str):
                raise SimplydataError('out_of="all rows" works out the groups of colour= out of all the rows, so it '
                                      'needs colour= a column, for example chart.draw_density(x="marks", '
                                      'colour="class", out_of="all rows").')
        transparency = check_transparency("draw_density", transparency)
        thickness = check_thickness("draw_density", thickness)
        if x is None:
            x = self._only_column()  # numbers.start_chart(): one column, nothing to choose (as plt.hist(numbers))
        if x is None:
            raise SimplydataError('.draw_density() needs x=, for example chart.draw_density(x="marks").')
        group, _ = colour_role(self._data, colour)
        check(self._data, x=x, y=y, colour=group)
        _check_numbers(self._data, "draw_density", x=x, y=y)
        self._need_axes("draw_density")
        extra = {"filled": True} if filled else {}
        if smoothness is not None:
            say_smoothness(smoothness)
            extra["smoothness"] = smoothness
        if out_of is not None:
            print(f'Every group of "{colour}" is worked out out of all the rows, so the curves of all the groups '
                  "together have an area of 1 and a small group stays small (seaborn common_norm=True).")
            extra["out_of"] = out_of
        return self._add("density", "draw", _draw_density, x=x, colour=colour, transparency=transparency,
                         thickness=thickness, y=y, **extra)

    @friendly(renamed={"numbers": "with_numbers"})
    def draw_heatmap(self: _Same, x=None, y=None, value=None, with_numbers=False, cluster=False, transparency=None,
                     z=None, smoothed=False, with_true_spacing=False, only_non_zero=False, with_height_lines=False,
                     light_from=None, drawn_as="cells", in_rings=False) -> _Same:
        """A grid of coloured squares, one colour for each number.
        chart = sdata.chart(sdata.get_example("weather"))
        chart.draw_heatmap(x="month", y="city", value="temperature", with_numbers=True)

        With no columns named, every number column of the table is used (rows are the
        table's rows): chart.draw_heatmap(with_numbers=True). x= and value= without y= draw one strip of
        squares (a barcode): chart.draw_heatmap(x="month", value="rain").
        with_numbers=True writes the number in each square. cluster=True puts similar rows
        and columns next to each other and draws a tree of how alike they are.
        chart.use_colour_scale(...) chooses the colours. transparency=0.3 lets grid lines show through;
        transparency="uncertainty" takes how see-through each square is from that column (0 solid, 1 gone).
        z= means the same as value=, as on draw_contour and draw_surface.
        smoothed=True blends the squares into each other (matplotlib imshow interpolation="bilinear"; experts can
        name another of matplotlib's smoothings, such as smoothed="bicubic" or "lanczos").
        with_true_spacing=True puts each square at its own x and y numbers, so unevenly spaced numbers keep their
        distances (pcolormesh; not the same as use_true_shape(), which keeps one unit of x as long as one of y).
        only_non_zero=True colours only the squares that are not zero (a map of a sparse grid, as matplotlib spy).
        with_height_lines=True draws lines of equal height (contour lines) over the squares, as draw_surface does.
        light_from="top left" lights the map from that side, so slopes show as light and shadow (hill shading,
        matplotlib LightSource): "top", "top right", "right", "bottom right", "bottom", "bottom left", "left",
        "top left", or a compass angle in degrees.
        drawn_as="squares by size" draws a square for each number instead, as big as the number, in the colour of
        the end of the scale on its side of 0 (a Hinton diagram; normal "cells").
        in_rings=True draws the squares as segments of rings (a bullseye): x= goes round, y= goes out from the
        middle, each ring cut into as many segments as it has x values.
        """
        value = _value_or_z("draw_heatmap", value, z)
        from .gallery_3d_flow import _draw_rings, _draw_squares_by_size, check_heatmap_shapes  # gallery 5-6

        named_now = [r for r, v in (("x", x), ("y", y), ("value", value)) if v is not None]
        check_heatmap_shapes(drawn_as, in_rings, named_now, {
            "with_numbers": with_numbers, "cluster": cluster, "smoothed": smoothed not in (False, None),
            "with_true_spacing": with_true_spacing, "only_non_zero": only_non_zero,
            "with_height_lines": with_height_lines, "light_from": light_from is not None,
            "transparency (a column)": isinstance(transparency, str)})
        if drawn_as != "cells" or in_rings:
            transparency = check_transparency("draw_heatmap", transparency)
            if named_now and len(named_now) < 3 and named_now != ["x", "value"]:
                raise SimplydataError('.draw_heatmap() needs all three of x=, y= and value=, for example\n'
                                      '    chart.draw_heatmap(x="month", y="city", value="rain")')
            if named_now:
                check(self._data, x=x, y=y, value=value)
                _check_numbers(self._data, "draw_heatmap", value=value)
            if in_rings:
                self._need_axes("draw_heatmap", "polar")
                return self._add("heatmap", "draw", _draw_rings, x=x, y=y, value=value, transparency=transparency)
            self._need_axes("draw_heatmap")
            return self._add("heatmap", "draw", _draw_squares_by_size, x=x, y=y, value=value,
                             transparency=transparency)
        see_through = isinstance(transparency, str)
        if not see_through:
            transparency = check_transparency("draw_heatmap", transparency)
        self._yes_no("draw_heatmap", with_numbers=with_numbers, cluster=cluster, with_true_spacing=with_true_spacing,
                     only_non_zero=only_non_zero, with_height_lines=with_height_lines)
        smoothed = check_smoothed(smoothed)
        light = check_light("draw_heatmap", light_from)
        named = [r for r, v in (("x", x), ("y", y), ("value", value)) if v is not None]
        strip = named == ["x", "value"]
        if named and len(named) < 3 and not strip:
            raise SimplydataError(
                '.draw_heatmap() needs all three of x=, y= and value=, for example\n'
                '    chart.draw_heatmap(x="month", y="city", value="rain")\n'
                'or x= and value= for one strip, or none of them, to use every number column of the table.'
            )
        if named:
            check(self._data, x=x, y=y, value=value)
            _check_numbers(self._data, "draw_heatmap", value=value)
        elif not any(_is_number_column(self._data[c]) for c in self._data.columns):
            raise SimplydataError(
                ".draw_heatmap() found no number columns in your table.\n"
                'Name the columns to use: chart.draw_heatmap(x="month", y="city", value="rain").'
            )
        if see_through:
            if not named:
                raise SimplydataError('transparency="a column" needs the columns named, for example chart.draw_heatmap('
                                      'x="east", y="north", value="height", transparency="uncertainty").')
            check(self._data, transparency=transparency)
            _check_numbers(self._data, "draw_heatmap", transparency=transparency)
            shares = pd.to_numeric(self._data[transparency], errors="coerce")
            if ((shares < 0) | (shares > 1)).any():
                raise SimplydataError(f'transparency="{transparency}" takes how see-through each square is from that '
                                      "column, so it needs numbers from 0 (solid) to 1 (gone).")
        if with_true_spacing:
            if len(named) < 3:
                raise SimplydataError('with_true_spacing=True needs x=, y= and value=, for example chart.draw_heatmap('
                                      'x="depth", y="day", value="oxygen", with_true_spacing=True).')
            _check_numbers(self._data, "draw_heatmap", x=x, y=y)
            if cluster or smoothed:
                raise SimplydataError("with_true_spacing=True keeps each square at its own x and y, so it cannot also "
                                      "move them (cluster=True) or smooth them into a picture (smoothed=).")
        if only_non_zero and (with_numbers or smoothed or light is not None or with_height_lines or see_through
                              or cluster or with_true_spacing or transparency is not None):
            raise SimplydataError("only_non_zero=True shows only where the squares are not zero, in one colour, so it "
                                  "takes no with_numbers=, smoothed=, light_from=, with_height_lines=, cluster=, "
                                  "with_true_spacing= or transparency=.")
        if see_through and light is not None:
            raise SimplydataError(f'light_from= colours each square by its light and shadow, so it cannot also take '
                                  f'how see-through each square is from a column (transparency="{transparency}"). '
                                  "Leave out one of them, or give one number, such as transparency=0.3.")
        if cluster and (with_height_lines or light is not None):
            raise SimplydataError("cluster=True moves rows and columns, so neighbouring squares are no longer "
                                  "neighbours: it cannot go with with_height_lines= or light_from=.")
        self._need_axes("draw_heatmap")
        logged = [a for a in ("x", "y") if any(s.name == f"log_scale_{a}" and not s.kwargs.get("through_zero")
                                               for s in self._steps)]
        if logged and not with_true_spacing:  # its rows and columns are groups (chains 100: a raw error when drawn)
            raise SimplydataError(
                f".draw_heatmap() draws its rows and columns as groups, one square each, so the log scale of "
                f".use_log_scale_{logged[0]}() has no numbers to work on.\nLeave out .use_log_scale_{logged[0]}(). "
                "For the colours on a log scale: chart.use_colour_scale(log_scale=True)")
        extra = {k: v for k, v in (("smoothed", smoothed), ("true_spacing", with_true_spacing),
                                   ("non_zero", only_non_zero), ("height_lines", with_height_lines),
                                   ("light", light))
                 if v is not None and v is not False}  # "is": light_from="top" is the angle 0 (0 == False)
        return self._add("heatmap", "draw", _draw_heatmap, x=x, y=y, value=value,
                         numbers=with_numbers, cluster=cluster, transparency=transparency, **extra)

    @friendly
    def draw_map_of_empty_cells(self: _Same, columns=None) -> _Same:
        """A map of the empty cells: one row of the chart for each row of the table, one strip
        for each column, with empty cells coloured.
          chart = sdata.chart(sdata.get_example("shop"))
          chart.draw_map_of_empty_cells()

        Under each column it says how many of its cells are empty. columns=["sales", "customers"]
        shows only those columns. A cell is empty when it is missing or holds only spaces.
        """
        data = self._data
        if data is None or len(data.columns) == 0:
            raise SimplydataError(
                '.draw_map_of_empty_cells() needs a table, for example sdata.chart(sdata.get_example("shop")).draw_map_of_empty_cells().')
        if columns is not None:
            if isinstance(columns, str):
                columns = [columns]
            if not is_listlike(columns) or not list(columns):
                raise SimplydataError('columns= should be a list of column names, like columns=["sales", "customers"].')
            columns = list(columns)
            for name in columns:
                if name not in data.columns:
                    raise column_error(name, data.columns)
        self._need_axes("draw_map_of_empty_cells")
        return self._add("empty_cells", "draw", _draw_empty_cells, columns=columns)

    @friendly
    def draw_pie(self: _Same, labels=None, values=None, transparency=None, hatched=False, x=None, y=None,
                 hole=None, pattern_colour=None, break_down=None, by=None, with_lines_to_names=False,
                 grouped_by=None, with_shadow=False) -> _Same:
        """A circle cut into slices, one slice per group.
        chart = sdata.chart(sdata.get_example("fruit"))
        chart.draw_pie(labels="fruit", values="count")

        Without values= each slice shows how many rows have that label.
        transparency=0.3 makes the slices a little see-through (0 is solid).
        hatched=True fills each slice with its own pattern.
        x= (the groups) and y= (the sizes) mean the same as labels= and values=, as on bars.
        hole=0.4 leaves the middle empty (0.4 of the circle), so the pie becomes a ring (a donut chart).
        pattern_colour="white" (with hatched=True) draws the patterns in that colour (normally black or white).
        break_down="Approve" with by="age group" breaks that slice down into a bar beside the pie, one piece for
        each age group, as shares of the slice, joined to the slice by two lines (a bar of pie); with a table
        of your own that has these columns:
          chart.draw_pie(labels="answer", values="count", break_down="Approve", by="age group")
        with_lines_to_names=True writes each name outside the pie with a line to its slice (leader lines), so
        small slices can be read: chart.draw_pie(labels="fruit", values="count", with_lines_to_names=True).
        grouped_by="continent" draws two rings (a nested pie): inside, one slice for each continent; outside, each
        label beside its continent, in lighter shades of the continent's colour; with a table of your own that has these
        columns:
          chart.draw_pie(labels="country", values="people", grouped_by="continent", hole=0.3)
        with_shadow=True draws a shadow under the pie (matplotlib pie(shadow=True)).
        A pie has no x or y axis, so it goes on a chart of its own (not with dots, bars, lines or a log scale); put
        it beside another chart with sdata.put_side_by_side(chart, pie).
        """
        from .more_charts import check_hole

        cues.check_switch("draw_pie", "with_shadow", with_shadow)
        labels = _same_option("draw_pie", "labels", labels, "x", x)
        values = _same_option("draw_pie", "values", values, "y", y)
        hole = check_hole(hole)
        transparency = check_transparency("draw_pie", transparency)
        cues.check_switch("draw_pie", "hatched", hatched)
        if labels is None:
            raise SimplydataError('.draw_pie() needs labels=, for example chart.draw_pie(labels="fruit", values="count").')
        check(self._data, labels=labels, values=values)
        _check_numbers(self._data, "draw_pie", values=values)
        pattern_colour = check_pattern_colour("draw_pie", pattern_colour, hatched)
        cues.check_switch("draw_pie", "with_lines_to_names", with_lines_to_names)
        extra = self._pie_extras(labels, break_down, by, with_lines_to_names, grouped_by, hole)
        if pattern_colour is not None:
            extra["pattern_colour"] = pattern_colour
        if with_shadow:  # matplotlib gaps, batch 3 (J3)
            extra["shadow"] = True
        self._pie_alone_check("pie", dict(labels=labels, values=values))  # before the log scale: the main clash
        for s in self._steps:  # a log scale has no meaning on a pie (chains check 2026-12-05: a raw MemoryError)
            if s.name in ("log_scale_x", "log_scale_y"):
                raise pie_log_error(s.name[-1])
        self._need_axes("draw_pie")
        return self._add("pie", "draw", _draw_pie, labels=labels, values=values, transparency=transparency,
                         hatched=hatched, hole=hole, **extra)

    def _pie_extras(self, labels, break_down, by, with_lines_to_names, grouped_by, hole):
        """break_down= with by=, with_lines_to_names= and grouped_by= of draw_pie (matplotlib gallery batch 4)."""
        extra = {}
        if (break_down is None) != (by is None):
            raise SimplydataError("break_down= and by= go together: break_down= names the slice, by= the column that "
                                  'breaks it down, for example chart.draw_pie(labels="answer", values="count", '
                                  'break_down="Approve", by="age group").')
        chosen = [name for name, on in (("break_down=", break_down is not None),
                                        ("with_lines_to_names=", with_lines_to_names is True),
                                        ("grouped_by=", grouped_by is not None)) if on]
        if len(chosen) > 1:
            raise SimplydataError(f".draw_pie() takes one of break_down=, with_lines_to_names= and grouped_by=, not "
                                  f"{' and '.join(chosen)}: each one uses the room round the pie. Choose one.")
        if break_down is not None:
            if not isinstance(by, str):
                raise SimplydataError(f'by= in .draw_pie() is a column name, such as by="age group", not {by!r}.')
            check(self._data, by=by)
            if isinstance(labels, str) and labels in self._data.columns:
                check_order_names("draw_pie", [break_down], pd.unique(self._data[labels].dropna()), labels)
            if by == labels:
                raise SimplydataError("by= breaks the slice down by another column than labels=; with the same "
                                      "column the bar would be the slice itself.")
            extra.update(break_down=break_down, by=by)
        if with_lines_to_names:
            extra["lines_to_names"] = True
        if grouped_by is not None:
            if not isinstance(grouped_by, str):
                raise SimplydataError("grouped_by= in .draw_pie() is the column of the larger groups, such as "
                                      f'grouped_by="continent", not {grouped_by!r}.')
            check(self._data, grouped_by=grouped_by)
            if grouped_by == labels:
                raise SimplydataError("grouped_by= is the column of the larger groups the labels belong to, so it is "
                                      "another column than labels=.")
            if hole is not None and hole >= 1 - NESTED_OUTER:
                raise SimplydataError(f"hole={hole} with grouped_by= leaves no inner ring: the outer ring is "
                                      f"{NESTED_OUTER} wide, so the hole must be smaller than {1 - NESTED_OUTER:g}.")
            extra["grouped_by"] = grouped_by
        return extra

    @friendly
    def draw_polar(self: _Same, angle=None, distance=None, colour=None, degrees=True, transparency=None, full_turn=None,
                   drawn_as="dots", hole=None) -> _Same:
        """Dots on a round chart: how far round, and how far out.
        chart = sdata.chart(sdata.get_example("weather"))
        chart.draw_polar(angle="wind_direction", distance="wind_speed", colour="city")

        full_turn= says how big a full turn of the angles is: 360 (degrees), 24 (hours of the
        day), 12 (months) or "radians". With full_turn=, or when the angle column is named like a
        direction (wind_direction, bearing, heading), the chart is a compass: 0 at the top (north,
        or midnight), going round clockwise. Otherwise angles go round from the right, the way
        maths measures angles, in degrees (degrees=False for radians; full_turn="radians" says
        the same and is the new way). transparency=0.5 makes them half see-through (0 is solid).
        drawn_as= says how the points are drawn: "dots" (normal), "lines" (joined in the order of the rows, as
        matplotlib's plot; table.sort_by(...) first to join them in another order; with colour= one line per group
        and a legend) or "bars" (one bar per row from the centre out, each 0.8 of the smallest gap between two
        angles wide, at most a quarter turn):
          chart.draw_polar(angle="wind_direction", distance="wind_speed", drawn_as="bars")
        A column of names in angle= gives each name its own spoke, evenly spaced from the top, going round
        clockwise: chart.draw_polar(angle="skill", distance="score", colour="player", drawn_as="area"), with a table
        of your own that has these columns, is a radar (spider, star) chart. drawn_as="area" joins each group's
        points round the circle into a closed shape and
        fills it; with names, drawn_as="lines" closes the loop the same way without the fill, and drawn_as="bars"
        draws one bar per spoke.
        hole=0.3 leaves the middle empty (0.3 of the radius), as draw_pie(hole=) does (matplotlib set_rorigin).
        """
        self._check_choice("draw_polar", "drawn_as", drawn_as, POLAR_DRAWN_AS)
        from .more_charts import check_hole

        hole = check_hole(hole, "draw_polar")
        transparency = check_transparency("draw_polar", transparency)
        from .gallery_3d_flow import check_polar_names  # matplotlib gallery batches 5-6

        names = check_polar_names(self._data, angle, full_turn, degrees)
        self._yes_no("draw_polar", degrees=degrees)
        turn = None
        if full_turn is not None:
            from ..table.places import full_turn_of

            turn = full_turn_of("draw_polar", full_turn,
                                'chart.draw_polar(angle="current_direction", distance="depth", full_turn=360)')
        from ..table.places import looks_like_direction

        compass = turn is not None or (not names and looks_like_direction(angle))
        if degrees is False and turn is not None:
            print("Note: full_turn= says how big a turn is, so degrees=False is not used.")
        if degrees is False and turn is None:
            print('Note: degrees=False still works for this release; the new way is full_turn="radians".')
        if angle is None or distance is None:
            raise SimplydataError(
                '.draw_polar() needs angle= and distance=, for example chart.draw_polar(angle="wind_direction", distance="wind_speed").'
            )
        group, _ = colour_role(self._data, colour)
        check(self._data, angle=angle, distance=distance, colour=group)
        _check_numbers(self._data, "draw_polar", angle=None if names else angle, distance=distance)
        if drawn_as == "bars" and isinstance(angle, str) and isinstance(distance, str):
            used = self._data.dropna(subset=[angle, distance])[angle]
            if used.duplicated().any():
                twice = used[used.duplicated()].iloc[0]
                raise SimplydataError(f'drawn_as="bars" draws one bar per row, but {angle} = {twice} '
                                      "is in more than one row, so their bars would hide each other. Keep one row for "
                                      "each angle (table.find_total_of(...) or find_average_of(...)), or draw dots.")
        self._need_axes("draw_polar", "polar")
        extra = {k: v for k, v in (("drawn_as", drawn_as), ("names", names)) if v not in ("dots", False)}
        if hole is not None:  # the empty middle, on the final distance range (matplotlib gaps, batch 2)
            from .mpl_gaps import polar_hole

            self._replace("polar_hole", "finish", polar_hole, hole=hole)
        return self._add("polar", "draw", _draw_polar, angle=angle, distance=distance,
                         colour=colour, degrees=degrees, transparency=transparency, full_turn=turn, compass=compass,
                         **extra)

    def _xyz(self, word, x, y, z, **more):
        if x is None or y is None or z is None:
            raise SimplydataError(
                f'.{word}() needs x=, y= and z=, for example chart.{word}(x="east", y="north", z="height").'
            )
        check(self._data, x=x, y=y, z=z, **more)
        _check_numbers(self._data, word, x=x, y=y, z=z)

    @friendly
    def draw_contour(self: _Same, x=None, y=None, z=None, filled=True, transparency=None, thickness=None,
                     value=None, with_numbers=None, with_decimals=None, hatched=False, only_at=None,
                     mark_side=None, pattern_colour=None, smoothed=False) -> _Same:
        """A map where each colour band joins places with the same height.
        chart = sdata.chart(sdata.get_example("island"))
        chart.draw_contour(x="east", y="north", z="height")

        z= is the height (or depth, or temperature). The points can be a full grid or
        scattered; scattered points are joined up with straight lines in between. On a full grid, empty
        cells leave a hole.
        filled=False draws only the lines, with their numbers written on them.
        with_numbers=True writes the numbers on the lines of a filled map too (with_numbers=False leaves them
        off the lines); with_decimals=1 writes them with 1 decimal.
        chart.use_colour_scale(...) chooses the colours (and steps= the bands).
        hatched=True fills each band with its own pattern as well; pattern_colour="white" draws the patterns in
        that colour (normally black).
        only_at=0 draws only the line at that height (or a list of heights); mark_side="below" (or "above")
        draws short ticks on that side of the lines, for example the side where a limit is kept.
        transparency=0.3 lets what is under it show through; thickness= sets the width of the lines.
        value= means the same as z=, as on draw_heatmap.
        smoothed=True joins the points with curves instead of straight lines: they are joined by triangles, the
        thin triangles at the edge are left out and each triangle is cut finer (smooth lines from few scattered
        points; matplotlib TriAnalyzer, UniformTriRefiner and CubicTriInterpolator; experts: smoothed="geom").
        """
        z = _value_or_z("draw_contour", z, value, first="z", second="value")
        from .gallery_3d_flow import check_smoothed_contour  # matplotlib gallery batches 5-6

        smoothed = check_smoothed_contour(smoothed)
        transparency = check_transparency("draw_contour", transparency)
        thickness = check_thickness("draw_contour", thickness)
        self._yes_no("draw_contour", filled=filled, hatched=hatched)
        if with_numbers is not None:
            self._yes_no("draw_contour", with_numbers=with_numbers)
        if with_decimals is not None:
            if isinstance(with_decimals, bool) or not isinstance(with_decimals, (int, np.integer)) \
                    or not 0 <= with_decimals <= 6:
                raise SimplydataError("with_decimals= in .draw_contour() should be a whole number from 0 to 6, such "
                                      f"as with_decimals=1, not {with_decimals!r}.")
            if with_numbers is False:
                raise SimplydataError("with_decimals= says how the numbers on the lines are written, but "
                                      "with_numbers=False leaves them out.")
            with_decimals = int(with_decimals)
        if hatched and not filled:
            raise SimplydataError("hatched=True fills the bands with patterns, so it needs filled=True (the normal).")
        pattern_colour = check_pattern_colour("draw_contour", pattern_colour, hatched)
        if only_at is not None:
            heights = list(only_at) if is_listlike(only_at) else [only_at]
            if not heights or any(isinstance(h, bool) or not isinstance(h, (int, float, np.integer, np.floating))
                                  or not math.isfinite(h) for h in heights):
                raise SimplydataError("only_at= in .draw_contour() is a height or a list of heights, such as "
                                      f"only_at=0 or only_at=[0, 10], not {only_at!r}.")
            only_at = sorted(float(h) for h in heights)
            if filled and len(only_at) < 2:
                raise SimplydataError("only_at= with one height draws one line, so it needs filled=False, for "
                                      'example chart.draw_contour(x="x", y="y", z="cost", filled=False, only_at=0).')
        if mark_side is not None:
            self._check_choice("draw_contour", "mark_side", mark_side, list(MARK_SIDES))
        self._xyz("draw_contour", x, y, z)
        self._need_axes("draw_contour")
        extra = {k: v for k, v in (("numbers", with_numbers), ("decimals", with_decimals), ("hatched", hatched),
                                   ("only_at", only_at), ("mark_side", mark_side), ("smoothed", smoothed))
                 if v is not None and v is not False}  # "is": with_decimals=0 is kept (0 == False)
        if pattern_colour is not None:
            extra["pattern_colour"] = pattern_colour
        if with_numbers is False:
            extra["numbers"] = False
        return self._add("contour", "draw", _draw_contour, x=x, y=y, z=z, filled=filled,
                         transparency=transparency, thickness=thickness, **extra)

    @friendly
    def draw_surface(self: _Same, x=None, y=None, z=None, transparency=None, as_wires=False,
                     with_height_lines=False, value=None, light_from=None, colour=None, with_height_bands=False,
                     triangles_from=None) -> _Same:
        """A 3D landscape: z= is how high the ground is.
        chart = sdata.chart(sdata.get_example("island"))
        chart.draw_surface(x="east", y="north", z="height")

        The points can be a full grid or scattered; scattered points are joined up.
        chart.use_colour_scale(...) chooses the colours. transparency=0.3 makes it a little see-through.
        as_wires=True draws the landscape as a net of lines (a wire frame) you can see through;
        with_height_lines=True adds lines of equal height (contour lines) on the floor of the box.
        light_from="top left" lights the landscape from that side (hill shading, matplotlib LightSource; "top" is
        the far end of y): "top", "top right", "right", ... or a compass angle in degrees.
        value= means the same as z=.
        as_wires="along x" (or "along y") draws the lines one way only. with_height_lines="walls" throws the lines
        of equal height onto the two back walls of the box, where they show the shape of the surface seen from the
        side ("floor and walls": both; "floor" is the same as True); with_height_bands= takes the same places and
        fills the bands between the lines instead (matplotlib contour and contourf with zdir= and offset=).
        colour="steelblue" draws the surface in one colour, with no colour scale.
        triangles_from=["angle", "width"] joins the points as they lie in those two columns, for shapes that bend
        back over themselves (a strip, a ring); a table of triangles from table.find_triangles_between_points works
        too (matplotlib plot_trisurf with triangles=).
        """
        z = _value_or_z("draw_surface", z, value, first="z", second="value")
        transparency = check_transparency("draw_surface", transparency)
        from . import gallery_3d_flow as more_3d  # matplotlib gallery batches 5-6

        as_wires = more_3d.check_wires(as_wires)
        with_height_lines = more_3d.check_height_places("draw_surface", "with_height_lines", with_height_lines)
        with_height_bands = more_3d.check_height_places("draw_surface", "with_height_bands", with_height_bands)
        colour = more_3d.check_one_colour("draw_surface", self._data, colour)
        light = check_light("draw_surface", light_from)
        if light is not None and as_wires:
            raise SimplydataError("light_from= lights the faces of the landscape, and as_wires=True draws no faces. "
                                  "Choose one.")
        if light is not None and colour is not None:
            raise SimplydataError("light_from= colours the landscape by its height, lit from one side, and colour= "
                                  "gives it one colour. Choose one.")
        triangles = more_3d.check_triangles_from("draw_surface", self._data, triangles_from)
        if triangles is not None and (as_wires or light is not None or with_height_lines or with_height_bands):
            raise SimplydataError("triangles_from= draws the surface from triangles, so it takes no as_wires=, "
                                  "light_from=, with_height_lines= or with_height_bands= (they need a grid).")
        self._xyz("draw_surface", x, y, z)
        self._need_axes("draw_surface", "3d")
        extra = {k: v for k, v in (("light", light), ("colour", colour), ("height_bands", with_height_bands),
                                   ("triangles", triangles)) if v is not None and v is not False}
        return self._add("surface", "draw", _draw_surface, x=x, y=y, z=z, transparency=transparency,
                         as_wires=as_wires, height_lines=with_height_lines, **extra)

    @friendly
    def draw_dots_3d(self: _Same, x=None, y=None, z=None, colour=None, transparency=None) -> _Same:
        """Dots floating in a 3D box.
        chart = sdata.chart(sdata.get_example("marks"))
        chart.draw_dots_3d(x="hours", y="height", z="marks", colour="class")

        colour="class" gives each group its own colour; a number column with many values
        gets a colour scale (chart.use_colour_scale(...) chooses it).
        transparency=0.5 makes dots half see-through (0 is solid).
        A number instead of a column puts every dot at that place, flat on that wall of the box:
        chart.draw_dots_3d(x="hours", y=0, z="marks") draws the dots on the wall where y is 0.
        """
        transparency = check_transparency("draw_dots_3d", transparency)
        group, _ = colour_role(self._data, colour)
        from .gallery_3d_flow import flat_places  # a number = a wall (matplotlib gallery batches 5-6)

        x, y, z = flat_places("draw_dots_3d", self._data, x, y, z)
        self._xyz("draw_dots_3d", x, y, z, colour=group)
        self._need_axes("draw_dots_3d", "3d")
        return self._add("dots_3d", "draw", _draw_dots_3d, x=x, y=y, z=z, colour=colour,
                         transparency=transparency)

    @friendly(renamed={"label": "labelled"})
    def draw_band(self: _Same, x=None, between=None, colour=None, labelled=None, transparency=None,
                  y=None) -> _Same:
        """A shaded band between a low and a high column, along x.
        table = sdata.get_example("weather")
        table.add_column("lowest", "temperature - 4")
        table.add_column("highest", "temperature + 4")
        chart = table.start_chart()
        chart.draw_band(x="month", between=["lowest", "highest"], colour="city")

        between=["low column", "high column"] gives the bottom and the top edge at each x:
        a range of temperatures, a confidence band you worked out, or a smallest-to-biggest
        band around a line. Draw .draw_lines() as well to show the middle.
        y="depth" instead of x= turns the band on its side: it runs up the chart along that column, between the left
        and the right edge (matplotlib fill_betweenx): chart.draw_band(y="depth", between=["lowest", "highest"]).
        colour="city" draws one band per group (in the group's colour), or colour="blue" one
        colour. labelled="Range" names the band in the legend. Empty cells leave a gap.
        transparency= is how see-through the band is (normally 0.75; 0 is solid).
        """
        transparency = check_transparency("draw_band", transparency)
        example = 'chart.draw_band(x="month", between=["lowest", "highest"])'
        if x is not None and y is not None:
            raise SimplydataError('.draw_band() runs along x= or, on its side, along y=, not both. For example '
                                  f'{example} or chart.draw_band(y="depth", between=["lowest", "highest"]).')
        sideways = y is not None
        if sideways:
            x = y
        if x is None or between is None:
            raise SimplydataError(f".draw_band() needs x= and between=, for example {example}.")
        if isinstance(between, str) or not is_listlike(between) or len(between) != 2:
            raise SimplydataError(
                f".draw_band() needs two columns in between=: the low edge and the high edge.\nFor example {example}.")
        low, high = between
        if isinstance(low, str) and low == high:
            raise SimplydataError(f'.draw_band() needs two different columns in between=, not "{low}" twice.')
        if labelled is not None and not isinstance(labelled, str):
            raise SimplydataError(f'labelled= should be words, for example labelled="Range", not {labelled!r}.')
        group, _ = colour_role(self._data, colour)
        check(self._data, x=x, low=low, high=high, colour=group)
        for edge in (low, high):
            if isinstance(edge, str) and not _is_number_column(self._data[edge]):
                raise SimplydataError(
                    f'.draw_band() needs numbers for its edges, but column "{edge}" holds words or other things.\n'
                    "Pick two columns with numbers in them.")
        if isinstance(low, str) and isinstance(high, str):
            swapped = _rows_low_above_high(self._data[low], self._data[high])
            if swapped:
                raise _band_swapped_error(swapped, low, high)
        self._need_axes("draw_band")
        self._add("band", "draw", _draw_band, x=x, low=low, high=high, colour=colour, label=labelled,
                  transparency=transparency, **({"sideways": True} if sideways else {}))
        return self._replace("band_legend", "extra", _band_legend)

    @friendly(renamed={"for_each": "for_each_group_in"})
    def draw_qq_dots(self: _Same, column=None, for_each_group_in=None, transparency=None, thickness=None, distribution="normal",
                     against=None, colour=None) -> _Same:
        """Dots that lie on a straight line when the values follow a normal (bell) curve.
        chart = sdata.chart(sdata.get_example("marks"))
        chart.draw_qq_dots("marks")

        Each value, smallest to biggest, is drawn against where it would be if the values
        were normal (a normal Q-Q plot, scipy.stats.probplot), with the straight line that
        fits the dots best. Dots that bend away from the line at the ends mean long or short
        tails; a curve means the values lean to one side. Good for checking residuals.
        for_each_group_in="class" draws each group in its own colour, with its own line.
        SciPy places the dots at Filliben's positions; R's qqnorm() uses slightly different
        ones, and R's qqline() draws its line through the quartiles instead.
        distribution="gamma" (any name of sdata.distribution) compares with that distribution
        instead, its parameters fitted to each group by maximum likelihood (printed once).
        against="hours" compares the values of one column with those of another (a two-sample Q-Q plot, as R
        qqplot(x, y) and statsmodels qqplot_2samples): both sorted, the longer one read at as many evenly spaced
        places as the shorter has (R approx()), with the line y = x where the two would lie if they followed the
        same distribution: chart.draw_qq_dots("marks", against="hours")
        colour="red" draws the dots and their line in that colour (one colour; for_each_group_in= gives each group
        its own): chart.draw_qq_dots("marks", colour="red")
        """
        transparency = check_transparency("draw_qq_dots", transparency)
        group, fixed = colour_role(self._data, colour)
        if group is not None:
            raise SimplydataError('colour= in .draw_qq_dots() is one colour, such as colour="red". To give each group '
                                  f'its own colour: chart.draw_qq_dots("{column}", for_each_group_in="{group}").')
        more = {} if fixed is None else {"fixed": fixed}
        thickness = check_thickness("draw_qq_dots", thickness)
        if column is None:
            raise SimplydataError('.draw_qq_dots() needs a column of numbers, for example chart.draw_qq_dots("marks").')
        if against is not None:  # real-chains replay (2026-11-30): two columns, as R qqplot(x, y)
            if for_each_group_in is not None or distribution != "normal":
                raise SimplydataError("against= compares two columns with each other, so it takes no "
                                      "for_each_group_in= or distribution=.")
            if not isinstance(against, str):
                raise SimplydataError('against= is the other column, in quotes, for example '
                                      'chart.draw_qq_dots("marks", against="hours").')
            check(self._data, x=column, y=against)
            _check_numbers(self._data, "draw_qq_dots", column=column, against=against)
            self._need_axes("draw_qq_dots")
            return self._add("qq_dots", "draw", _draw_qq_two, x=column, y=against, transparency=transparency,
                             thickness=thickness, **more)
        if for_each_group_in is not None and not (isinstance(for_each_group_in, str) or is_listlike(for_each_group_in)):
            raise SimplydataError(f'for_each_group_in= should be a column name, such as for_each_group_in="class", not {for_each_group_in!r}.')
        check(self._data, x=column, colour=for_each_group_in)
        _check_numbers(self._data, "draw_qq_dots", column=column)
        self._need_axes("draw_qq_dots")
        if not isinstance(distribution, str):
            raise SimplydataError('distribution= should be the name of a distribution, such as "normal" or "gamma".')
        distribution = distribution.strip().lower()
        return self._add("qq_dots", "draw", _draw_qq_dots, x=column, colour=for_each_group_in,
                         transparency=transparency, thickness=thickness, distribution=distribution, said={}, **more)

    @friendly
    def draw_cumulative_share(self: _Same, x=None, colour=None, transparency=None, thickness=None) -> _Same:
        """A line that climbs from 0 to 1: the share of values at or below each x.
        chart = sdata.chart(sdata.get_example("marks"))
        chart.draw_cumulative_share(x="marks", colour="class")

        Also called the empirical cumulative distribution (ECDF; seaborn's ecdfplot). It shows
        every value, needs no bins, and groups of any size compare directly: at marks = 50 a
        line at 0.3 means 30 % of that group scored 50 or less.
        colour="class" draws one line per group. thickness=3 draws thicker lines.
        """
        transparency = check_transparency("draw_cumulative_share", transparency)
        thickness = check_thickness("draw_cumulative_share", thickness)
        if x is None:
            x = self._only_column()  # numbers.start_chart(): one column, nothing to choose (as plt.hist(numbers))
        if x is None:
            raise SimplydataError('.draw_cumulative_share() needs x=, for example chart.draw_cumulative_share(x="marks").')
        group, _ = colour_role(self._data, colour)
        check(self._data, x=x, colour=group)
        _check_numbers(self._data, "draw_cumulative_share", x=x)
        self._need_axes("draw_cumulative_share")
        return self._add("cumulative_share", "draw", _draw_cumulative_share, x=x, colour=colour,
                         transparency=transparency, thickness=thickness)

    # standard names, same words
