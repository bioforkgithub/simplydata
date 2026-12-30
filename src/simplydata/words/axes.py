"""Axes: ranges, log scales, ticks, second y-axis."""

from __future__ import annotations

from .._typing import _Same

import datetime as _dt
import numbers

import matplotlib as mpl
import numpy as np
import pandas as pd
from matplotlib import ticker as mticker
from matplotlib.colors import is_color_like, to_hex

from .._data import is_listlike
from .._errors import SimplydataError, column_error, friendly
from .._style import palette
from ._helpers import check
from .charts import pie_log_error, set_order

SECOND_KINDS = ("lines", "bars", "dots")


# ---------------------------------------------------------------- shared helpers
def _is_value(v) -> bool:
    """A number or a date: something an axis can be set to."""
    if isinstance(v, bool):
        return False
    return isinstance(v, (numbers.Real, _dt.date, np.datetime64, pd.Timestamp))


def text_as_date(data, value):
    """A date written as text, "2025-03-01" (year-month-day, an hour may follow), as a date when the chart's table
    has a date column, as pandas reads it (pd.Timestamp); anything else is given back as it is (chains 100)."""
    import re

    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}([ T]\d{2}:\d{2}(:\d{2})?)?", value.strip()):
        return value
    dtypes = getattr(data, "dtypes", None)
    if dtypes is None or not any(pd.api.types.is_datetime64_any_dtype(t) for t in dtypes):
        return value
    try:
        return pd.Timestamp(value.strip())
    except ValueError:  # 2025-02-30: no such day, said by the word's own check
        return value


def _check_value(step, name, v, example):
    if v is not None and not _is_value(v):
        raise SimplydataError(f".{step}() needs numbers, but {name} is {v!r}.\nFor example: {example}")


def tick_position(ax, axis, value):
    """Where a value sits on an axis.

    Numbers stay numbers. A word such as "Ben" is looked up among the tick labels,
    because bar charts put their groups at 0, 1, 2 ... and write the names under them.
    """
    if not isinstance(value, str):
        return value
    get_ticks = ax.get_xticks if axis == "x" else ax.get_yticks
    get_labels = ax.get_xticklabels if axis == "x" else ax.get_yticklabels
    names = [t.get_text() for t in get_labels()]
    if value in names:
        return get_ticks()[names.index(value)]
    shown = [n for n in names if n]
    raise SimplydataError(
        f'"{value}" is not one of the names on the {axis}-axis.\n'
        + ("Names you have: " + ", ".join(shown) if shown else f"Use a number for {axis}= instead.")
    )


def polar_angle(ax, value):
    """An angle on a round chart, given in the chart's own turn (degrees, or the turn of draw_polar(full_turn=)),
    in the radians matplotlib's polar axes take; anything else is given back as it is (bugs B1 and B2)."""
    to_radians = getattr(ax, "simplydata_to_radians", None)
    if getattr(ax, "name", "") != "polar" or to_radians is None or isinstance(value, bool) \
            or not isinstance(value, numbers.Real):
        return value
    return float(value) * to_radians


# ---------------------------------------------------------------- ranges
def _space_around(ctx, space):
    """set_space_around_data(0.2): matplotlib ax.margins(0.2) on every chart of the figure, then the limits worked
    out again (an end fixed by set_range_x or set_range_y stays)."""
    for ax in ctx.axes if ctx.axes else [ctx.ax]:
        ax.margins(space)
        ax.autoscale_view()


def _range(ctx, axis, low, high):
    ax = ctx.ax
    if axis == "x" and ax.name == "polar":  # the angles of a round chart, in its own turn (bug B2)
        low, high = polar_angle(ax, low), polar_angle(ax, high)
    get_lim = ax.get_xlim if axis == "x" else ax.get_ylim
    set_lim = ax.set_xlim if axis == "x" else ax.set_ylim
    inverted = ax.xaxis_inverted() if axis == "x" else ax.yaxis_inverted()
    conv = ax.xaxis.convert_units if axis == "x" else ax.yaxis.convert_units
    cur_low, cur_high = sorted(get_lim())
    new_low = cur_low if low is None else conv(low)
    new_high = cur_high if high is None else conv(high)
    if new_low >= new_high:
        raise SimplydataError(
            f".range_{axis}(): the chart's {'top' if low is not None else 'bottom'} end is "
            f"{(new_high if low is not None else new_low):g}, so the range would be empty.\n"
            f"Give both ends, for example chart.range_{axis}(0, 100)."
        )
    if inverted:
        set_lim(new_high, new_low)
    else:
        set_lim(new_low, new_high)
    ctx.store[f"range_{axis}_set"] = True  # read by use_scale_x(sdata.formula(...)) for its advice


# ---------------------------------------------------------------- log scales
def _set_log(ctx, axis, through_zero=False):
    """use_log_scale_y(): matplotlib's log scale; through_zero=True its symmetric log scale ("symlog"), which is
    straight (linear) near 0, so 0 and numbers below it can be shown (charts phase, batch 3)."""
    (ctx.ax.set_xscale if axis == "x" else ctx.ax.set_yscale)("symlog" if through_zero else "log")
    if ctx.ax.name == "3d":  # plain numbers on a 3D log axis, not "2 x 10^0" (matplotlib gallery batches 5-6)
        from .gallery_3d_flow import plain_log_ticks

        plain_log_ticks(ctx.ax.xaxis if axis == "x" else ctx.ax.yaxis)


def _values_on(ctx, axis, step=None):
    """The values that sit on this axis, with a name for the message."""
    ax, last = ctx.ax, ctx.last
    bars = [c for c in ax.containers if isinstance(c, mpl.container.BarContainer)]
    if bars:
        value_axis = "x" if getattr(bars[0], "orientation", "vertical") == "horizontal" else "y"
        if axis == value_axis:
            vals = [v for c in bars for v in np.ravel(c.datavalues)]
            name = (last or {}).get("y") or "the bars"
            return np.asarray(vals, dtype=float), name
    if last is None:
        return None, None
    col = last.get(axis)
    if last.get("sideways"):
        col = last.get("y" if axis == "x" else "x")
    table = last.get("table")
    if col is None or table is None or col not in table.columns:
        return None, None
    values = table[col]
    if not pd.api.types.is_numeric_dtype(values) or pd.api.types.is_bool_dtype(values):
        raise SimplydataError(
            f'{step or f".log_scale_{axis}()"} needs numbers, but "{col}" on the {axis}-axis holds words or groups.\n'
            f"Use {'the log scale' if step is None else 'this scale'} on the axis that shows numbers."
        )
    return values.to_numpy(dtype=float), col


def _check_log(ctx, axis):
    values, name = _values_on(ctx, axis)
    if values is None:
        return
    values = values[~np.isnan(values)]
    bad = values[values <= 0]
    if len(bad):
        raise SimplydataError(
            f'.log_scale_{axis}() cannot show zero or negative numbers, and "{name}" has {len(bad)} '
            f"of them (smallest: {bad.min():g}).\n"
            "A log scale only works when every value is bigger than 0. You can:\n"
            "  * remove those rows from your table first, or\n"
            f"  * leave out .log_scale_{axis}() and use .range_{axis}(...) to zoom in instead."
        )


# ---------------------------------------------------------------- ticks
# where= of put_ticks_x / put_ticks_y (matplotlib gallery batch 3): the sides the ticks and their numbers go on
TICK_SIDES = {"x": ("bottom", "top", "both"), "y": ("left", "right", "both")}


def _second_scale_axes(ctx, axis):
    """The top scale (add_second_x) or the right scale (add_second_y) of the chart, if it has one."""
    for key in (f"second_{axis}_scale", f"second_{axis}"):
        found = ctx.store.get(key)
        if found is not None and hasattr(found, "set_xticks"):
            return found
    return None


def numbers_on_log(axis, places=None):
    """The ticks the user places on a log axis all get their number: matplotlib's LogFormatter leaves out those
    between 1, 10, 100 ... (its own ticks are at those). Written plainly (2, 40, 900); places that are all 0 or
    1, 10, 100 ... keep matplotlib's 10⁰, 10¹, and a format of write_ticks_x_as() stays."""
    from matplotlib import ticker

    formatter = axis.get_major_formatter()
    around = isinstance(formatter, _TextAround)  # starting_with= and ending_with= stay round the plain number
    if not isinstance(formatter.base if around else formatter, ticker.LogFormatter):
        return
    if places is not None and all(p == 0 or np.isclose(np.log10(abs(p)) % 1, (0, 1), atol=1e-9).any() for p in places):
        return
    plain = ticker.FuncFormatter(lambda v, pos: f"{v:.15g}".replace("-", "\N{MINUS SIGN}"))
    axis.set_major_formatter(_TextAround(plain, formatter.start, formatter.end) if around else plain)
    axis.set_minor_formatter(ticker.NullFormatter())  # else 3 × 10⁰ between the numbers asked for


def _ticks(ctx, axis, values, labels, where=None):
    ax = ctx.ax
    second = _second_scale_axes(ctx, axis) if where in ("top", "right") else None
    if second is not None:  # after add_second_x, where="top" sets the top scale's own ticks (in its own units)
        (second.set_xticks if axis == "x" else second.set_yticks)(values, labels=labels)
        if labels is None:
            numbers_on_log(second.xaxis if axis == "x" else second.yaxis, values)
        return
    names = [v if isinstance(v, str) else None for v in values]
    places = [tick_position(ax, axis, v) for v in values]
    if axis == "x" and ax.name == "polar" and getattr(ax, "simplydata_to_radians", None) is not None:
        # the angles of a round chart, in its own turn (bug B1): matplotlib's polar axes take radians and write
        # degrees; another turn (full_turn=24 hours, "radians") keeps the numbers given as the tick words
        if labels is None and not any(names) and not np.isclose(ax.simplydata_to_radians, np.pi / 180):
            labels = [f"{v:g}" for v in places]
        places = [polar_angle(ax, v) for v in places]
    if labels is None and any(names):
        # keep the names under the bars, not the numbers 0, 1, 2 behind them
        labels = [n if n is not None else f"{v:g}" for n, v in zip(names, places)]
    (ax.set_xticks if axis == "x" else ax.set_yticks)(places, labels=labels)
    if labels is None:
        numbers_on_log(ax.xaxis if axis == "x" else ax.yaxis, places)
    if where is not None:
        _ticks_side(ctx, axis, where)


def _ticks_side(ctx, axis, where):
    """put_ticks_x(where="top"): the ticks and their numbers on the top side (matplotlib tick_params top=,
    labeltop=), "both" on both sides; the frame line of that side shows, so the ticks sit on a line."""
    ax = ctx.ax
    if axis == "x":
        top, bottom = where in ("top", "both"), where in ("bottom", "both")
        ax.tick_params(axis="x", which="both", top=top, labeltop=top, bottom=bottom, labelbottom=bottom)
        if top:
            ax.spines["top"].set_visible(True)
    else:
        right, left = where in ("right", "both"), where in ("left", "both")
        ax.tick_params(axis="y", which="both", right=right, labelright=right, left=left, labelleft=left)
        if right:
            ax.spines["right"].set_visible(True)


def _ticks_on_side(ctx, axis, where):
    """where= alone: on a chart with a top (right) scale, "top" ("right") is where that scale's ticks already are;
    otherwise the chart's own ticks move there."""
    if where in ("top", "right") and _second_scale_axes(ctx, axis) is not None:
        return
    _ticks_side(ctx, axis, where)


def _labels_between(ctx, axis):
    """put_ticks_x(labels_between=True): each tick's name is written in the middle of the stretch up to the next
    tick (matplotlib gallery "Centered ticklabels": the main ticks keep their marks with no names, and small ticks
    with no marks carry the names at the middles)."""
    from matplotlib import ticker

    ax = ctx.ax
    axis_obj = ax.xaxis if axis == "x" else ax.yaxis
    low, high = sorted(ax.get_xlim() if axis == "x" else ax.get_ylim())
    places = np.asarray([p for p in axis_obj.get_majorticklocs() if low - 1e-9 <= p <= high + 1e-9], dtype=float)
    if len(places) < 2:
        raise SimplydataError(f".put_ticks_{axis}(labels_between=True) writes each name between two ticks, but the "
                              f"{axis}-axis has fewer than two ticks. Give more, for example "
                              f'chart.put_ticks_{axis}(every="month", labels_between=True).')
    names = axis_obj.get_major_formatter().format_ticks(list(places))
    steps = np.diff(places)
    middles = places + np.append(steps, steps[-1]) / 2
    keep = middles <= high + 1e-9
    axis_obj.set_major_formatter(ticker.NullFormatter())
    axis_obj.set_minor_locator(ticker.FixedLocator(middles[keep]))
    axis_obj.set_minor_formatter(ticker.FixedFormatter([n for n, k in zip(names, keep) if k]))
    ax.tick_params(axis=axis, which="minor", length=0)


def _tick_groups(ctx, axis, column):
    """put_ticks_x(grouped_by="year"): a second row of names under the axis for the larger groups, each in the
    middle of its own places, with long tick lines between the groups (matplotlib gallery "Multilevel (nested)
    ticks": two secondary_xaxis at the axis, one with the group names and no marks, one with the long lines). The
    places come from the axis: the names on it, or the numbers and dates of the rows."""
    ax, last = ctx.ax, ctx.last
    word = f"put_ticks_{axis}"
    if not last or last.get("table") is None:
        raise SimplydataError(f".{word}(grouped_by=...) groups the places along the axis, so it needs a chart to sit "
                              'on, for example chart.draw_bars(x="month", y="rain").')
    table = last["table"]
    on_axis = last.get(axis) if not last.get("sideways") else last.get("y" if axis == "x" else "x")
    if on_axis is None or on_axis not in table.columns:
        raise SimplydataError(f".{word}(grouped_by=...) needs a column on the {axis}-axis.")
    if column not in table.columns:
        raise column_error(column, table.columns)
    axis_obj = ax.xaxis if axis == "x" else ax.yaxis
    rows = table[[on_axis, column]].dropna()
    keys = rows[on_axis].astype(str)
    per_place = rows.groupby(keys, sort=False)[column].nunique()
    shared = per_place[per_place > 1]
    if len(shared):
        raise SimplydataError(f'.{word}(grouped_by="{column}"): "{shared.index[0]}" on the {axis}-axis falls in '
                              f'{int(shared.iloc[0])} groups of "{column}", so it cannot sit under one of them.\n'
                              f"Each place on the axis must belong to one group; make the {axis} column tell them "
                              'apart, for example "Jan 2025" and "Jan 2026".')
    group_of = rows.groupby(keys, sort=False)[column].first()
    if _has_group_names(axis_obj) and not _is_date_axis(axis_obj):
        ticks = list((ax.get_xticks if axis == "x" else ax.get_yticks)())
        names = [t.get_text() for t in (ax.get_xticklabels() if axis == "x" else ax.get_yticklabels())]
        pairs = [(float(p), group_of[n]) for p, n in zip(ticks, names) if n in group_of.index]
    else:
        values = rows.drop_duplicates(on_axis)
        places = np.asarray(axis_obj.convert_units(values[on_axis].to_numpy()), dtype=float)
        pairs = list(zip(places, values[column]))
    if not pairs:
        raise SimplydataError(f'.{word}(grouped_by="{column}") found none of the {axis} places of the chart in the '
                              "table.")
    pairs.sort(key=lambda p: p[0])
    places = np.array([p for p, _ in pairs])
    groups = [g for _, g in pairs]
    starts = [0] + [i for i in range(1, len(groups)) if groups[i] != groups[i - 1]]
    seen = [str(groups[i]) for i in starts]
    if len(set(seen)) != len(seen):
        again = next(g for g in seen if seen.count(g) > 1)
        raise SimplydataError(f'.{word}(grouped_by="{column}"): the places of "{again}" are not next to each other '
                              f"along the {axis}-axis, so one name cannot stand under them. Put the axis in order "
                              f"first (order_{axis}, or sort the table).")
    ends = starts[1:] + [len(groups)]
    middles = [(places[a] + places[b - 1]) / 2 for a, b in zip(starts, ends)]
    edges = [(places[b - 1] + places[b]) / 2 for b in ends[:-1]]
    size = mpl.font_manager.FontProperties(size=mpl.rcParams[f"{axis}tick.labelsize"]).get_size_in_points()
    gap = 2.2 * size  # the group names sit one line of tick names further out
    secondary = ax.secondary_xaxis if axis == "x" else ax.secondary_yaxis
    side = "bottom" if axis == "x" else "left"
    names = secondary(0)
    (names.set_xticks if axis == "x" else names.set_yticks)(middles, labels=seen)
    names.tick_params(axis=axis, length=0, pad=gap)
    names.spines[side].set_visible(False)
    lines = secondary(0)
    (lines.set_xticks if axis == "x" else lines.set_yticks)(edges, labels=[])
    lines.tick_params(axis=axis, length=gap + size, width=mpl.rcParams["axes.linewidth"])
    lines.spines[side].set_visible(False)
    ctx.store[f"ticks_{axis}_groups"] = (names, lines)


# ---------------------------------------------------------------- ticks every / how many
# put_ticks_x(every="month") and friends: the matplotlib date locator for each time unit
TIME_UNITS = {"year": "years", "month": "months", "week": "weeks", "day": "days", "hour": "hours",
              "minute": "minutes",
              # matplotlib gaps, batch 2: the time units of add_column(counted_in=) (SecondLocator, MicrosecondLocator)
              "second": "seconds", "millisecond": "milliseconds", "microsecond": "microseconds"}
_TOO_MANY_TICKS = 500


def parse_every(word, every):
    """every=5, every="month" or every="3 months" -> ("number", 5.0) or ("time", "month", 3)."""
    if isinstance(every, bool):
        raise SimplydataError(f"every= in .{word}() should be a number or a time such as \"month\", not {every!r}.")
    if isinstance(every, numbers.Real):
        if not np.isfinite(every) or every <= 0:
            raise SimplydataError(f"every= in .{word}() should be bigger than 0, not {every!r}.")
        return ("number", float(every))
    if isinstance(every, str):
        parts = every.lower().split()
        count = 1
        if len(parts) == 2 and parts[0].isdigit():
            count, unit = int(parts[0]), parts[1]
        elif len(parts) == 1:
            unit = parts[0]
        else:
            unit = None
        for single, plural in TIME_UNITS.items():
            if unit in (single, plural) and count >= 1:
                return ("time", single, count)
        known = list(TIME_UNITS)
        from .._errors import suggest

        guess = suggest(unit or every, known + list(TIME_UNITS.values()), n=1)
        lines = [f'.{word}() does not know every="{every}".']
        if guess:
            lines.append(f'Did you mean every="{guess[0]}"?')
        lines.append("Use a number (a tick every 5 units: every=5) or, for dates, "
                     + ", ".join(f'"{u}"' for u in known) + ' (or "3 months", "2 years" ...).')
        raise SimplydataError("\n".join(lines))
    raise SimplydataError(f"every= in .{word}() should be a number or a time such as \"month\", not {every!r}.")


def _is_date_axis(axis):
    from matplotlib import dates as mdates

    conv = axis.get_converter() if hasattr(axis, "get_converter") else axis.converter
    if conv is not None and (isinstance(conv, mdates.DateConverter) or type(conv).__module__ == mdates.__name__):
        return True
    return isinstance(axis.get_major_locator(), mdates.DateLocator)


def _has_group_names(axis):
    from matplotlib.category import StrCategoryConverter
    from matplotlib.ticker import FixedFormatter

    conv = axis.get_converter() if hasattr(axis, "get_converter") else axis.converter
    return isinstance(conv, StrCategoryConverter) or isinstance(axis.get_major_formatter(), FixedFormatter)


def _tick_spacing(ctx, axis_name, every, how_many, whole_numbers):
    from matplotlib import dates as mdates
    from matplotlib import ticker

    ax = ctx.ax
    axis = ax.xaxis if axis_name == "x" else ax.yaxis
    step = f"ticks_{axis_name}"
    dates = _is_date_axis(axis)
    if _has_group_names(axis) and not dates:
        raise SimplydataError(
            f".{step}(every= / how_many=) spaces out number ticks, but the {axis_name}-axis shows groups (names).\n"
            f'To choose which names show, give them: chart.{step}("A", "C").')
    if every is not None:
        if every[0] == "time":
            if not dates:
                raise SimplydataError(
                    f'.{step}(every="{every[1]}") needs dates on the {axis_name}-axis, but it shows numbers.\n'
                    f"Use a number instead, such as chart.{step}(every=5).")
            unit, count = every[1], every[2]
            locator = {
                "year": lambda: mdates.YearLocator(base=count),
                "month": lambda: mdates.MonthLocator(interval=count),
                "week": lambda: mdates.WeekdayLocator(byweekday=mdates.MO, interval=count),
                "day": lambda: mdates.DayLocator(interval=count),
                "hour": lambda: mdates.HourLocator(interval=count),
                "minute": lambda: mdates.MinuteLocator(interval=count),
                "second": lambda: mdates.SecondLocator(interval=count),
                "millisecond": lambda: mdates.MicrosecondLocator(interval=1000 * count),
                "microsecond": lambda: mdates.MicrosecondLocator(interval=count),
            }[unit]()
            low, high = sorted(axis.get_view_interval())
            per_unit = {"year": 365.25, "month": 30.4, "week": 7, "day": 1, "hour": 1 / 24, "minute": 1 / 1440,
                        "second": 1 / 86400, "millisecond": 1 / 86400e3, "microsecond": 1 / 86400e6}
            if (high - low) / (per_unit[unit] * count) > _TOO_MANY_TICKS:
                raise SimplydataError(
                    f'.{step}(every="{unit}") would put more than {_TOO_MANY_TICKS} ticks on the axis. '
                    "Choose a longer time, such as \"year\".")
        else:
            if dates:
                raise SimplydataError(
                    f".{step}(every={every[1]:g}) needs a time for a date axis, such as every=\"month\" or "
                    'every="2 weeks".')
            if axis.get_scale() == "log":
                raise SimplydataError(
                    f".{step}(every={every[1]:g}) spaces ticks evenly, which does not fit a log scale.\n"
                    f"Give the places instead, for example chart.{step}(1, 10, 100, 1000).")
            low, high = sorted(axis.get_view_interval())
            if (high - low) / every[1] > _TOO_MANY_TICKS:
                raise SimplydataError(
                    f".{step}(every={every[1]:g}) would put more than {_TOO_MANY_TICKS} ticks on the axis "
                    f"(it goes from {low:g} to {high:g}). Choose a bigger number.")
            locator = ticker.MultipleLocator(every[1])
    elif dates:
        locator = mdates.AutoDateLocator(minticks=max(2, how_many - 2) if how_many else 3,
                                         maxticks=how_many or 9)
    else:
        nbins = max(1, how_many - 1) if how_many else "auto"
        locator = ticker.MaxNLocator(nbins=nbins, integer=whole_numbers, min_n_ticks=1)
    axis.set_major_locator(locator)
    numbers_on_log(axis)
    if dates and isinstance(axis.get_major_formatter(), (mdates.AutoDateFormatter, mdates.ConciseDateFormatter)):
        axis.set_major_formatter(mdates.ConciseDateFormatter(locator))  # labels that follow the new ticks


# ---------------------------------------------------------------- tick labels
NUMBER_FORMATS = ("percent", "thousands", "scientific", "plain",
                  # matplotlib gallery batch 3 (approved by Manish 2026-11-29)
                  "short numbers", "multiples of pi")
# other names of a format: the field term "engineering" (matplotlib EngFormatter), and "pi"
FORMAT_OTHER_NAMES = {"engineering": "short numbers", "pi": "multiples of pi"}
SHORT_DATES = "short dates"  # write_ticks_x_as("short dates"): matplotlib ConciseDateFormatter
_DATE_EXAMPLE = "31 January 2026 13:45:59 (a Saturday)"
_DATE_TOKENS = [  # parts of an example date written for 31 January 2026, 13:45:59
    ("2026", "%Y"), ("January", "%B"), ("Saturday", "%A"), ("Jan", "%b"), ("Sat", "%a"),
    ("31", "%d"), ("01", "%m"), ("26", "%y"), ("13", "%H"), ("45", "%M"), ("59", "%S"),
]


def date_format(text):
    """A date written as an example ("Jan 2026", "31.01.2026") or a strftime code ("%d %b") -> code."""
    import re

    if "%" in text:
        return text
    out, i = "", 0
    while i < len(text):
        for token, code in _DATE_TOKENS:
            if text.startswith(token, i):
                out += code
                i += len(token)
                break
        else:
            ch = text[i]
            if ch.isalnum():
                return None
            out += ch
            i += 1
    return out if re.search(r"%[A-Za-z]", out) else None


class _TextAround(mticker.Formatter):
    """starting_with= and ending_with= of write_ticks_x_as: the same text before and after every tick's number,
    around the matplotlib formatter that writes the number (as StrMethodFormatter("${x:,.2f}") in the gallery's
    "Dollar ticks")."""

    def __init__(self, base, start, end):
        self.base, self.start, self.end = base, start, end

    def __call__(self, x, pos=None):
        return self.start + self.base(x, pos) + self.end

    def format_ticks(self, values):
        return [self.start + t + self.end for t in self.base.format_ticks(values)]

    def set_locs(self, locs):
        self.base.set_locs(locs)
        self.locs = locs

    def set_axis(self, axis):
        super().set_axis(axis)
        self.base.set_axis(axis)

    def get_offset(self):
        return self.base.get_offset()


def pi_text(value) -> str:
    """A number written as a multiple of pi: 0, π/2, π, 3π/2, -π ... (the nearest fraction with at most 12 below)."""
    from fractions import Fraction

    share = Fraction(float(value) / np.pi).limit_denominator(12)
    if share == 0:
        return "0"
    sign = "−" if share < 0 else ""
    top, bottom = abs(share.numerator), share.denominator
    front = "π" if top == 1 else f"{top}π"
    return sign + (front if bottom == 1 else f"{front}/{bottom}")


def _tick_format(ctx, axis_name, style, decimals, out_of, date_code, starting_with="", ending_with=""):
    from matplotlib import dates as mdates
    from matplotlib import ticker
    from matplotlib.dates import DateFormatter

    ax = ctx.ax
    axis = ax.xaxis if axis_name == "x" else ax.yaxis
    step = f"tick_format_{axis_name}"
    dates = _is_date_axis(axis)
    if style == SHORT_DATES:
        if not dates:
            raise SimplydataError(f'.{step}("short dates") writes dates, but the {axis_name}-axis shows numbers or '
                                  "groups, not dates.")
        locator = axis.get_major_locator()
        if not isinstance(locator, mdates.DateLocator) and not isinstance(locator, ticker.FixedLocator):
            locator = mdates.AutoDateLocator()
            axis.set_major_locator(locator)
        axis.set_major_formatter(mdates.ConciseDateFormatter(locator))
        return
    if date_code is not None:
        if not dates:
            raise SimplydataError(
                f'.{step}("{style}") writes dates, but the {axis_name}-axis shows numbers or groups, not dates.\n'
                f'Use .{step}("percent"), .{step}("thousands") or .{step}(with_decimals=1) for numbers.')
        axis.set_major_formatter(DateFormatter(date_code))
        return
    if dates:
        raise SimplydataError(
            f".{step}() got a number format, but the {axis_name}-axis shows dates.\n"
            f'Write how a date should look, for example .{step}("Jan 2026") or .{step}("31.01.2026").')
    if _has_group_names(axis):
        other = "y" if axis_name == "x" else "x"
        other_axis = ax.yaxis if axis_name == "x" else ax.xaxis
        example = ""
        if not _has_group_names(other_axis) and not _is_date_axis(other_axis) and isinstance(style, str):
            example = f'\nThe {other}-axis has the numbers here: chart.write_ticks_{other}_as("{style}")'
        raise SimplydataError(
            f".{step}() formats numbers, but the {axis_name}-axis shows groups (names).\n"
            "Use it on the axis with the numbers." + example)
    if style == "percent":
        formatter = ticker.PercentFormatter(xmax=out_of, decimals=decimals)
    elif style == "short numbers":  # 12 k, 3.4 M, 5 µ; ending_with= is the unit after k, M ... (10 kHz)
        formatter = ticker.EngFormatter(unit=ending_with.strip(), places=decimals)
        ending_with = ""
    elif style == "multiples of pi":  # π/2, π, 3π/2, at every half pi unless put_ticks_x placed the ticks
        if not isinstance(axis.get_major_locator(), ticker.FixedLocator):
            low, high = sorted(axis.get_view_interval())
            if (high - low) / (np.pi / 2) > _TOO_MANY_TICKS:
                raise SimplydataError(f'.{step}("multiples of pi") would put more than {_TOO_MANY_TICKS} ticks at '
                                      "every half pi; give the places with put_ticks_x(...).")
            axis.set_major_locator(ticker.MultipleLocator(np.pi / 2))
        formatter = ticker.FuncFormatter(lambda v, pos: pi_text(v))
    elif style is None and decimals is None:  # starting_with= / ending_with= alone: around matplotlib's numbers
        formatter = axis.get_major_formatter()
    elif style == "scientific":
        formatter = ticker.ScalarFormatter(useMathText=True)
        formatter.set_scientific(True)
        formatter.set_powerlimits((0, 0))
    elif style == "plain" and decimals is None:
        formatter = ticker.ScalarFormatter(useOffset=False)
        formatter.set_scientific(False)
    else:  # "thousands", "plain" with decimals, or with_decimals= alone
        comma = "," if style == "thousands" else ""
        places = decimals if decimals is not None else 0
        formatter = ticker.StrMethodFormatter("{x:" + comma + "." + str(places) + "f}")
    if starting_with or ending_with:
        formatter = _TextAround(formatter, starting_with, ending_with)
    axis.set_major_formatter(formatter)


# ---------------------------------------------------------------- rotate and flip
def _rotate(ctx, axis, angle):
    ax = ctx.ax
    turned = angle % 180 != 0
    if axis == "x":
        ha = "center" if not turned else ("right" if 0 < angle % 360 < 180 else "left")
        va = "center" if abs(angle) == 90 else "top"
        labels = ax.get_xticklabels()
    else:
        ha, va = "right", "center"
        labels = ax.get_yticklabels()
    for label in labels:
        label.set_rotation(angle)
        label.set_horizontalalignment(ha)
        label.set_verticalalignment(va)
        label.set_rotation_mode("anchor" if turned else "default")


def _flip(ctx, axis):
    ax = ctx.ax
    if axis == "x" and not ax.xaxis_inverted():
        ax.invert_xaxis()
    elif axis == "y" and not ax.yaxis_inverted():
        ax.invert_yaxis()


# ---------------------------------------------------------------- second y-axis
def _used_colours(ax):
    used = set()
    for line in ax.lines:
        used.add(to_hex(line.get_color()))
    for patch in ax.patches:
        used.add(to_hex(patch.get_facecolor()))
    for coll in ax.collections:
        for fc in np.atleast_2d(coll.get_facecolor()):
            if len(fc):
                used.add(to_hex(fc))
    return used


def _free_colour(ax, settings):
    """The first colour of the set that the main layer does not use."""
    used = _used_colours(ax)
    for c in list(settings.get("colours") or []) + palette(settings):
        if to_hex(c) not in used:
            return c
    return "black"


def _main_handle(ax, kind):
    """One artist that stands for the main layer in the legend."""
    pools = {"lines": ax.lines, "bars": ax.patches, "dots": ax.collections}
    for pool in (pools.get(kind), ax.lines, ax.patches, ax.collections):
        if pool:
            return pool[0]
    return None


THIRD_Y_APART = 1.2  # add_third_y: its axis line sits 0.2 of the chart's width right of the chart


def _draw_second_y(ctx, y, drawn_as, label, colour, third=False):
    last = ctx.last
    word = "add_third_y" if third else "add_second_y"
    if third and not hasattr(ctx.store.get("second_y"), "twinx"):
        raise SimplydataError(".add_third_y() adds a third y-axis beside the second one, so it needs "
                              'chart.add_second_y("a column") first, for example:\n'
                              '  chart.add_second_y("rain")\n  chart.add_third_y("wind_speed")')
    if third and drawn_as == "bars" and last is not None and last.get("kind") == "bars":
        raise SimplydataError('.add_third_y(drawn_as="bars") cannot share the places of the bars under it; draw the '
                              'third column as "lines" or "dots".')
    if last is None or last.get("x") is None:
        raise SimplydataError(
            f".{word}() adds a y-axis to a chart, so it needs a chart to sit on.\n"
            'Draw one first, for example:\n  chart.draw_lines(x="month", y="temperature")\n'
            '  chart.add_second_y("rain", drawn_as="bars", labelled="Rain (mm)")'
        )
    if last.get("sideways"):
        raise SimplydataError(
            f".{word}() cannot be used with sideways bars, because they have no y numbers to share.\n"
            "Remove sideways=True, or draw the second column as its own chart."
        )
    ax = ctx.ax
    table = last["table"].copy()
    x = last["x"]
    if is_listlike(y):
        values = list(y)
        if len(values) != len(table):
            raise SimplydataError(
                f".{word}() got {len(values)} values, but the chart under it has {len(table)}.\n"
                "Give one value for each row."
            )
        order = last.get("row_order")
        if order is not None and len(order) == len(values):
            values = [values[i] for i in order]  # the rows were put in order (order_x, months)
        table["__second_y"] = values
        ycol, yname = "__second_y", label or "second y"
    else:
        if y not in table.columns:
            raise column_error(y, table.columns)
        ycol, yname = y, y

    if third:  # the colours of the second axis are taken too
        used = ctx.store["second_y"]
        colour = colour or next((c for c in list(ctx.settings.get("colours") or []) + palette(ctx.settings)
                                 if to_hex(c) not in _used_colours(ax) | _used_colours(used)), "black")
    colour = colour or _free_colour(ax, ctx.settings)
    xs = table[x]
    main_is_bars = last.get("kind") == "bars"
    categorical = main_is_bars or not (
        pd.api.types.is_numeric_dtype(xs) or pd.api.types.is_datetime64_any_dtype(xs))
    if categorical:
        # bars sit at 0, 1, 2 ... with names under them: put each value above its own name
        names = [t.get_text() for t in ax.get_xticklabels()]
        ticks = list(ax.get_xticks())
        grouped = table.groupby(xs.astype(str), sort=False)[ycol].mean()
        if any(names):
            missing = [g for g in grouped.index if g not in names]
            if missing:
                raise SimplydataError(
                    f'.{word}() could not find "{missing[0]}" on the x-axis of the chart under it.')
            pos = np.array([ticks[names.index(g)] for g in grouped.index], dtype=float)
        else:
            pos = np.arange(len(grouped), dtype=float)
        order = np.argsort(pos)
        px, py = pos[order], grouped.to_numpy()[order]
        width = 0.8
    elif drawn_as == "dots":
        px, py = xs.to_numpy(), table[ycol].to_numpy()
        width = None
    else:
        grouped = table.groupby(x, sort=True)[ycol].mean()  # one value per x, like .draw_lines()
        px, py = grouped.index.to_numpy(), grouped.to_numpy()
        gaps = np.diff(np.unique(px)) if len(px) > 1 else np.array([])
        width = 0.8 * (gaps.min() if len(gaps) else 1)

    twin = ax.twinx()
    ctx.store["third_y" if third else "second_y"] = twin
    twin.grid(False)
    twin.spines["right"].set_visible(True)
    if third:  # the gallery's "Multiple y-axis with Spines": spines.right.set_position(("axes", 1.2))
        twin.spines["right"].set_position(("axes", THIRD_Y_APART))
    if drawn_as == "lines":
        handle = twin.plot(px, py, color=colour, marker="o" if categorical else None, label=yname)[0]
    elif drawn_as == "dots":
        handle = twin.scatter(px, py, color=colour, label=yname)
    else:
        if main_is_bars and not third:
            # make room: the main bars keep the left half of their place, the new bars take the right half
            for patch in ax.patches:
                patch.set_width(patch.get_width() / 2)
            for line in ax.lines:  # error bars move with their bars
                line.set_xdata(np.asarray(line.get_xdata(), dtype=float) - width / 4)
            handle = twin.bar(px, py, width=width / 2, align="edge", color=colour, label=yname)
        else:
            handle = twin.bar(px, py, width=width, color=colour, alpha=0.6, label=yname)
        # keep the main layer in front of the new bars
        ax.set_zorder(twin.get_zorder() + 1)
        ax.patch.set_visible(False)
    twin.set_ylabel(label or yname, color=colour)
    twin.tick_params(axis="y", colors=colour)
    twin.spines["right"].set_color(colour)

    # one legend for both axes, on whichever axes is drawn on top
    holders = [ax] + ([ctx.store["second_y"]] if third else [])
    old = next((h.get_legend() for h in holders if h.get_legend() is not None), None)
    if old is not None:
        handles = list(old.legend_handles)
        labels = [t.get_text() for t in old.texts]
        title = old.get_title().get_text() or None
        old.remove()
    else:
        main = _main_handle(ax, last.get("kind"))
        handles = [main] if main is not None else []
        labels = [str(last.get("y") or "")] if main is not None else []
        title = None
    handles.append(handle)
    labels.append(label or yname)
    twin.simplydata_names = {yname: label or yname}  # for a legend that is moved (_collect_entries)
    top = max(holders + [twin], key=lambda a: a.get_zorder())
    top.legend(handles, labels, title=title, loc=_emptiest_corner(holders + [twin]))


def _points_in_axes(ax):
    """Points (in 0-1 axes units) covered by what is drawn on ax: line points, dots, bar areas."""
    ax.get_xlim(), ax.get_ylim()  # make matplotlib finish its automatic limits first
    pts = []
    for line in ax.lines:
        xy = np.column_stack([np.asarray(line.get_xdata(), float), np.asarray(line.get_ydata(), float)])
        xy = xy[~np.isnan(xy).any(axis=1)]
        for a, b in zip(xy[:-1], xy[1:]):  # fill in between the points, too
            pts.extend(a + (b - a) * t for t in np.linspace(0, 1, 12))
        pts.extend(xy)
    for coll in ax.collections:
        offsets = np.asarray(coll.get_offsets(), float)
        if offsets.ndim == 2 and len(offsets) and coll.get_offset_transform() == ax.transData:
            pts.extend(offsets)
    for patch in ax.patches:
        x0, y0, w, h = patch.get_x(), patch.get_y(), patch.get_width(), patch.get_height()
        for fx in np.linspace(0, 1, 5):
            for fy in np.linspace(0, 1, 8):
                pts.append((x0 + fx * w, y0 + fy * h))
    if not pts:
        return np.empty((0, 2))
    data = np.asarray(pts, float)
    return ax.transAxes.inverted().transform(ax.transData.transform(data))


def _emptiest_corner(axes):
    """matplotlib's loc="best" only sees one axes; this looks at both sides of a add_second_y chart."""
    pts = np.concatenate([_points_in_axes(a) for a in axes])
    boxes = {
        "upper left": (0, 0.7, 0.4, 1), "upper right": (0.6, 0.7, 1, 1), "upper center": (0.3, 0.7, 0.7, 1),
        "lower left": (0, 0, 0.4, 0.3), "lower right": (0.6, 0, 1, 0.3), "lower center": (0.3, 0, 0.7, 0.3),
        "center left": (0, 0.35, 0.4, 0.65), "center right": (0.6, 0.35, 1, 0.65),
    }

    def crowd(box):
        x0, y0, x1, y1 = box
        return int(np.sum((pts[:, 0] >= x0) & (pts[:, 0] <= x1) & (pts[:, 1] >= y0) & (pts[:, 1] <= y1)))

    return min(boxes, key=lambda k: crowd(boxes[k]))  # ties: the first, "upper left"


class AxesWords:
    # -------------------------------------------------------------- ranges
    def _range_word(self, axis, low, high):
        step = f"range_{axis}"
        example = f"chart.{step}(0, 100), or chart.{step}(0, None) to fix only the low end"
        if isinstance(low, range) and high is None:  # range(0, 7): the axis from its first to its last number
            word = f"set_range_{axis}"
            if len(low) < 2:
                raise SimplydataError(
                    f".{word}() needs two ends, but {low!r} holds {len(low)} number{'' if len(low) == 1 else 's'}. "
                    f"Give the two ends, for example chart.{word}(0, 100).")
            given = low
            low, high = min(given), max(given)
            from ._helpers import _note_once

            _note_once((word, given), f"Note: {given!r} holds the numbers {low} to {high}, as Python counts, so the "
                                      f"axis runs from {low} to {high}. For {given.start} to {given.stop}, write "
                                      f"chart.{word}({given.start}, {given.stop}).")
        if high is None and isinstance(low, (list, tuple)) and len(low) == 2:  # matplotlib set_xlim([0, 6])
            low, high = low
        low, high = text_as_date(self._data, low), text_as_date(self._data, high)
        if low is None and high is None:
            raise SimplydataError(f".{step}() needs at least one end.\nFor example: {example}")
        _check_value(step, "low", low, example)
        _check_value(step, "high", high, example)
        if low is not None and high is not None:
            try:
                wrong = not (low < high)
            except TypeError:
                raise SimplydataError(
                    f".{step}() needs both ends of the same kind (two numbers or two dates).") from None
            if wrong:
                flip = f"flip_{axis}"
                raise SimplydataError(
                    f".{step}({low!r}, {high!r}): the low end must be smaller than the high end.\n"
                    f"Write chart.{step}({high!r}, {low!r}). To turn the axis around, use chart.{flip}()."
                )
        if (isinstance(low, numbers.Real) and low <= 0
                and any(s.name == f"log_scale_{axis}" and not s.kwargs.get("through_zero") for s in self._steps)):
            raise SimplydataError(
                f".{step}() starts at {low}, but this chart has .log_scale_{axis}(), "
                "which cannot show 0 or negative numbers.\n"
                f"Start above 0, for example chart.{step}(1, {high!r}), or use None for the low end."
            )
        self._replace(step, "axes", _range, axis=axis, low=low, high=high)
        from .mpl_gaps import range_before_formula_scale

        range_before_formula_scale(self._steps, axis)
        return self

    @friendly
    def set_space_around_data(self: _Same, amount=None) -> _Same:
        """Space between the data and the edge of the chart. chart.set_space_around_data(0)

        amount= is a share of the data's range on each side: 0 lets the data touch the edges, 0.2 leaves a fifth of
        the range on each side (matplotlib ax.margins(0.2); matplotlib's own is 0.05). set_range_x and set_range_y
        still fix the ends where they are used. Bars and histograms keep their foot on the axis, as in matplotlib.
        """
        if amount is None or isinstance(amount, bool) or not isinstance(amount, numbers.Real) \
                or not np.isfinite(amount) or amount < 0:
            raise SimplydataError("set_space_around_data() needs a share of the data's range, 0 or more: 0 lets the "
                                  "data touch the edges and 0.2 leaves a fifth of the range on each side, for "
                                  f"example chart.set_space_around_data(0.2) (you gave {amount!r}).")
        return self._replace("space_around_data", "axes", _space_around, space=float(amount))

    @friendly
    def set_range_x(self: _Same, low=None, high=None) -> _Same:
        """From where to where the x-axis goes. chart.set_range_x(0, 10)

        Use None to fix only one end: chart.set_range_x(0, None) starts at 0 and lets the right end choose itself.
        On a round chart (draw_polar) the ends are angles in the chart's own turn: chart.set_range_x(0, 180) shows
        half a circle (matplotlib set_thetalim).
        """
        return self._range_word("x", low, high)

    @friendly
    def set_range_y(self: _Same, low=None, high=None) -> _Same:
        """From where to where the y-axis goes. chart.set_range_y(0, 100)

        Use None to fix only one end: chart.set_range_y(None, 100) stops at 100.
        """
        return self._range_word("y", low, high)

    # -------------------------------------------------------------- log scales
    def _log_word(self, axis, through_zero=False):
        if not isinstance(through_zero, bool):
            raise SimplydataError(f".use_log_scale_{axis}() needs through_zero=True or through_zero=False, not "
                                  f"{through_zero!r}.")
        for s in self._steps:  # a heatmap's rows and columns are groups (chains 100: a raw error when drawn)
            if s.name == "heatmap" and not s.kwargs.get("true_spacing"):
                raise SimplydataError(
                    f".use_log_scale_{axis}() needs an axis of numbers, but a heatmap's {axis}-axis holds its "
                    f"{'columns' if axis == 'x' else 'rows'} as groups, one square each.\n"
                    f"Leave out .use_log_scale_{axis}(). For the colours on a log scale: "
                    "chart.use_colour_scale(log_scale=True)")
            if s.name == "pie":  # a pie has no axis of numbers (chains check 2026-12-05: a raw MemoryError)
                raise pie_log_error(axis)
        if through_zero:  # 0 and numbers below it can be shown: no check that every value is above 0
            self._remember_for_undo(f"use_log_scale_{axis}")
            self._steps = [s for s in self._steps if s.name not in (f"log_scale_{axis}_check", f"scale_{axis}")]
            return self._replace(f"log_scale_{axis}", "setup", _set_log, axis=axis, through_zero=True)
        for s in self._steps:
            low = s.kwargs.get("low")
            if s.name == f"range_{axis}" and isinstance(low, numbers.Real) and low <= 0:
                raise SimplydataError(
                    f".log_scale_{axis}() cannot show 0 or negative numbers, but .range_{axis}() starts at "
                    f"{low}.\nChange the range to start above 0, for example "
                    f"chart.range_{axis}(1, {s.kwargs['high']!r})."
                )
            if s.name == f"ticks_{axis}":  # put_ticks_y(0, 50, 100): matplotlib stopped with a raw error when drawn
                low_ticks = [v for v in (s.kwargs.get("values") or [])
                             if isinstance(v, numbers.Real) and not isinstance(v, bool) and v <= 0]
                if low_ticks:
                    kept = [v for v in s.kwargs["values"] if v not in low_ticks]
                    kept_text = ", ".join(repr(v) for v in kept) or "1, 10, 100"
                    raise SimplydataError(
                        f".use_log_scale_{axis}() cannot show 0 or negative numbers, but .put_ticks_{axis}() puts a "
                        f"tick at {low_ticks[0]!r}.\nPut the ticks above 0, for example "
                        f"chart.put_ticks_{axis}({kept_text}).use_log_scale_{axis}(), or use "
                        f"use_log_scale_{axis}(through_zero=True) to show 0 too.")
        # The scale is set before drawing (so seaborn works in log space and later ticks and
        # ranges are not reset by it); the data are checked after drawing.
        self._remember_for_undo(f"use_log_scale_{axis}")
        self._steps = [s for s in self._steps if s.name != f"scale_{axis}"]  # one scale for an axis (use_scale_y)
        self._replace(f"log_scale_{axis}", "setup", _set_log, axis=axis)
        return self._replace(f"log_scale_{axis}_check", "axes", _check_log, axis=axis)

    @friendly
    def use_log_scale_x(self: _Same, through_zero=False) -> _Same:
        """A log scale on the x-axis: 1, 10, 100, 1000 are evenly spaced. chart.use_log_scale_x()

        through_zero=True also shows 0 and numbers below it: the scale is straight close to 0 and a log
        scale further out, on both sides (pictures only; a web page cannot draw it).
        """
        return self._log_word("x", through_zero)

    @friendly
    def use_log_scale_y(self: _Same, through_zero=False) -> _Same:
        """A log scale on the y-axis: 1, 10, 100, 1000 are evenly spaced. chart.use_log_scale_y()

        through_zero=True also shows 0 and numbers below it: the scale is straight close to 0 and a log
        scale further out, on both sides (pictures only; a web page cannot draw it).
        """
        return self._log_word("y", through_zero)

    # -------------------------------------------------------------- ticks
    def _ticks_word(self, axis, values, labels, every=None, how_many=None, whole_numbers=False,
                    labels_between=False, where=None, grouped_by=None):
        step = f"ticks_{axis}"
        if len(values) == 1 and is_listlike(values[0]):
            values = tuple(values[0])
        if not isinstance(whole_numbers, bool):
            raise SimplydataError(f"whole_numbers= in .{step}() should be True or False, not {whole_numbers!r}.")
        if not isinstance(labels_between, bool):
            raise SimplydataError(f"labels_between= in .{step}() should be True or False, not {labels_between!r}.")
        if where is not None:
            plain = " ".join(where.strip().lower().split()) if isinstance(where, str) else where
            self._check_choice(f"put_ticks_{axis}", "where", plain, TICK_SIDES[axis])
            where = plain
        if grouped_by is not None:
            if not isinstance(grouped_by, str):
                raise SimplydataError(f'grouped_by= in .{step}() needs a column name, such as grouped_by="year", '
                                      f"not {grouped_by!r}.")
            check(self._data, grouped_by=grouped_by)
        places_given = bool(values) or labels is not None or every is not None or how_many is not None \
            or whole_numbers
        if not places_given and (labels_between or where is not None or grouped_by is not None):
            self._remember_for_undo(step)
            return self._tick_extras(axis, labels_between, where, grouped_by)
        if where is not None and not values:
            raise SimplydataError(f".{step}(where=...) moves the ticks you give, or the chart's own ticks when you "
                                  f'give none: chart.{step}(where="{where}"). It does not go with every= or '
                                  "how_many=; write those in a call of their own.")
        if every is not None or how_many is not None or whole_numbers:
            if values or labels is not None:
                raise SimplydataError(
                    f".{step}() takes the places of the ticks, or every= / how_many=, not both.\n"
                    f"For example chart.{step}(0, 10, 20) or chart.{step}(every=10).")
            if every is not None and how_many is not None:
                raise SimplydataError(f".{step}() takes every= or how_many=, not both. Choose one.")
            if every is not None and whole_numbers:
                raise SimplydataError(
                    f".{step}(every=...) already sets the ticks; whole_numbers=True goes with how_many= "
                    f"or alone: chart.{step}(whole_numbers=True).")
            if how_many is not None and (isinstance(how_many, bool) or not isinstance(how_many, (int, np.integer))
                                         or not 2 <= how_many <= 50):
                raise SimplydataError(
                    f"how_many= in .{step}() should be a whole number from 2 to 50, such as how_many=5, "
                    f"not {how_many!r}.")
            parsed = parse_every(step, every) if every is not None else None
            self._remember_for_undo(step)
            self._steps = [s for s in self._steps if s.name != step]  # replaces put_ticks_x(0, 10, 20)
            self._replace(f"{step}_spacing", "axes", _tick_spacing, axis_name=axis, every=parsed,
                          how_many=None if how_many is None else int(how_many), whole_numbers=whole_numbers)
            return self._tick_extras(axis, labels_between, None, grouped_by)
        if not values:
            raise SimplydataError(
                f".{step}() needs the places where ticks go.\nFor example: chart.{step}(0, 10, 20, 30), "
                f"chart.{step}(every=10) or chart.{step}(how_many=5)")
        for v in values:
            if not (_is_value(v) or isinstance(v, str)):
                raise SimplydataError(
                    f".{step}() needs numbers (or names on the axis), not {v!r}.\n"
                    f"For example: chart.{step}(0, 10, 20, 30)")
        if labels is not None:
            if isinstance(labels, str) or not is_listlike(labels):
                raise SimplydataError(
                    f'labels= should be a list, for example chart.{step}(0, 50, 100, labels=["low", "mid", "high"]).')
            labels = [str(t) for t in labels]
            if len(labels) != len(values):
                raise SimplydataError(
                    f".{step}() got {len(values)} ticks but {len(labels)} labels. "
                    "Give one label for each tick.\n"
                    f'For example: chart.{step}(0, 50, 100, labels=["low", "mid", "high"])')
        self._remember_for_undo(step)
        gone = (f"{step}_spacing", f"{step}_side") if where is not None else (f"{step}_spacing",)
        self._steps = [s for s in self._steps if s.name not in gone]
        if where in ("top", "right"):
            # "finish": after add_second_x (add_second_y) made its scale, whose ticks these then are
            self._replace(step, "finish", _ticks, axis=axis, values=list(values), labels=labels, where=where)
        else:
            self._replace(step, "axes", _ticks, axis=axis, values=list(values), labels=labels, where=where)
        return self._tick_extras(axis, labels_between, None, grouped_by)

    def _tick_extras(self, axis, labels_between, where, grouped_by):
        """labels_between=, where= alone and grouped_by= of put_ticks_x / put_ticks_y, each a step of its own, so
        they join the places given in another call (matplotlib gallery batch 3)."""
        step = f"ticks_{axis}"
        if labels_between:  # "text": after the ticks are placed and written (write_ticks_x_as)
            self._replace(f"{step}_between", "text", _labels_between, axis=axis)
        if where is not None:
            self._replace(f"{step}_side", "finish", _ticks_on_side, axis=axis, where=where)
        if grouped_by is not None:
            self._replace(f"{step}_groups", "text", _tick_groups, axis=axis, column=grouped_by)
        return self

    @friendly
    def put_ticks_x(self: _Same, *values, labels=None, every=None, how_many=None, whole_numbers=False,
                    labels_between=False, where=None, grouped_by=None) -> _Same:
        """Where the marks on the x-axis go. chart.put_ticks_x(1, 4, 7, 10)

        labels=["Jan", "Apr", "Jul", "Oct"] writes your own words at those places.
        every=5 puts a tick every 5 units; for dates every="month" (or "year", "week",
        "day", "hour", "minute", "second", "millisecond", "microsecond", "3 months", "10 seconds" ...). how_many=5 asks for about 5 ticks at round numbers;
        whole_numbers=True keeps them to whole numbers, for counts.
        labels_between=True writes each name in the middle between its tick and the next, such as month
        names centred in their month: chart.put_ticks_x(every="month", labels_between=True).
        where="top" puts the ticks and their numbers on the top side instead, "both" on both sides
        ("bottom" is normal); after add_second_x, where="top" sets the ticks of the top scale, in its units:
        chart.put_ticks_x(0, 3.1416, 6.2832, labels=["0", "π", "2π"], where="top").
        grouped_by="year" writes a second row of names under the axis for the larger groups, with long
        lines between them (months under their years): chart.put_ticks_x(grouped_by="year").
        On a round chart (draw_polar) the places are angles in the chart's own turn (degrees, or the turn of
        full_turn=): chart.put_ticks_x(0, 90, 180, 270, labels=["N", "E", "S", "W"]).
        """
        return self._ticks_word("x", values, labels, every, how_many, whole_numbers, labels_between, where,
                                grouped_by)

    @friendly
    def put_ticks_y(self: _Same, *values, labels=None, every=None, how_many=None, whole_numbers=False,
                    labels_between=False, where=None, grouped_by=None) -> _Same:
        """Where the marks on the y-axis go. chart.put_ticks_y(0, 50, 100)

        labels=["low", "mid", "high"] writes your own words at those places.
        every=10 puts a tick every 10 units (every="month" for dates); how_many=5 asks for
        about 5 ticks at round numbers; whole_numbers=True keeps them to whole numbers.
        labels_between=True writes each name in the middle between its tick and the next.
        where="right" puts the ticks and their numbers on the right side instead, "both" on both sides
        ("left" is normal); after add_second_y, where="right" sets the ticks of the right scale.
        grouped_by="region" writes a second row of names beside the axis for the larger groups.
        """
        return self._ticks_word("y", values, labels, every, how_many, whole_numbers, labels_between, where,
                                grouped_by)

    # -------------------------------------------------------------- tick labels
    def _tick_format_word(self, axis, style, decimals, out_of, starting_with=None, ending_with=None):
        step = f"tick_format_{axis}"
        if callable(style) and not isinstance(style, str):  # a Python function from number to text (J6)
            if decimals is not None or out_of != 100 or starting_with is not None or ending_with is not None:
                raise SimplydataError(f".write_ticks_{axis}_as(a function) writes each tick as the function gives "
                                      "it, so it takes no with_decimals=, out_of=, starting_with= or ending_with=; "
                                      "put them in the function.")
            from .mpl_gaps import tick_function

            return self._replace(step, "axes", tick_function, axis_name=axis, function=style)
        for name, value in (("starting_with", starting_with), ("ending_with", ending_with)):
            if value is not None and not isinstance(value, str):
                raise SimplydataError(f'{name}= in .{step}() is the text written with every number, such as '
                                      f'{name}="$", not {value!r}.')
        starting_with, ending_with = starting_with or "", ending_with or ""
        if style is None and decimals is None and (starting_with or ending_with):
            return self._replace(step, "axes", _tick_format, axis_name=axis, style=None, decimals=None,
                                 out_of=out_of, date_code=None, starting_with=starting_with,
                                 ending_with=ending_with)
        if style is None and decimals is None:
            raise SimplydataError(
                f'.{step}() needs a format, for example chart.{step}("percent"), chart.{step}(with_decimals=1)\n'
                f'or, for dates, how a date should look: chart.{step}("Jan 2026").')
        if decimals is not None and (isinstance(decimals, bool) or not isinstance(decimals, (int, np.integer))
                                     or not 0 <= decimals <= 10):
            raise SimplydataError(
                f"with_decimals= in .{step}() should be a whole number from 0 to 10, such as with_decimals=1, not {decimals!r}.")
        if isinstance(out_of, bool) or not isinstance(out_of, numbers.Real) or not out_of > 0:
            raise SimplydataError(
                f"out_of= in .{step}() should be the number that means 100 %, such as out_of=1 for shares, "
                f"not {out_of!r}.")
        if out_of != 100 and style != "percent":
            raise SimplydataError(f'out_of= in .{step}() goes with "percent": chart.{step}("percent", out_of=1).')
        date_code = None
        if style is not None:
            if not isinstance(style, str):
                raise SimplydataError(f'.{step}() needs a format in words, such as "percent", not {style!r}.')
            plain = " ".join(style.strip().lower().split())
            plain = FORMAT_OTHER_NAMES.get(plain, plain)
            if plain == SHORT_DATES:
                if decimals is not None or starting_with or ending_with:
                    raise SimplydataError(f'.{step}("short dates") writes dates as short as they can be; leave out '
                                          "with_decimals=, starting_with= and ending_with=.")
                return self._replace(step, "axes", _tick_format, axis_name=axis, style=SHORT_DATES, decimals=None,
                                     out_of=out_of, date_code=None)
            if plain in NUMBER_FORMATS:
                style = plain
            else:
                date_code = date_format(style)
                if date_code is None:
                    from .._errors import suggest

                    guess = suggest(style.lower(), NUMBER_FORMATS, n=1)
                    lines = [f'.{step}() does not know the format "{style}".']
                    if guess:
                        lines.append(f'Did you mean "{guess[0]}"?')
                    lines.append("For numbers: " + ", ".join(f'"{f}"' for f in NUMBER_FORMATS)
                                 + ", and with_decimals= for the number of decimals.")
                    lines.append(f"For dates: write how {_DATE_EXAMPLE} should look, such as \"Jan 2026\", "
                                 '"31.01.2026" or "2026-01-31".')
                    raise SimplydataError("\n".join(lines))
                if decimals is not None:
                    raise SimplydataError(f".{step}() got a date format, so with_decimals= has nothing to do. Leave it out.")
                if starting_with or ending_with:
                    raise SimplydataError(f".{step}() got a date format; starting_with= and ending_with= go with "
                                          "numbers. Write the text inside a date code instead, such as "
                                          '"%b %Y (UTC)".')
            if style == "scientific" and decimals is not None:
                raise SimplydataError(
                    f'.{step}("scientific") chooses its own decimals; leave out with_decimals=.')
            if style == "multiples of pi" and decimals is not None:
                raise SimplydataError(f'.{step}("multiples of pi") writes fractions of pi; leave out with_decimals=.')
        return self._replace(step, "axes", _tick_format, axis_name=axis, style=style, decimals=decimals,
                             out_of=out_of, date_code=date_code, starting_with=starting_with,
                             ending_with=ending_with)

    @friendly(renamed={"decimals": "with_decimals"})
    def write_ticks_x_as(self: _Same, style=None, with_decimals=None, out_of=100, starting_with=None,
                         ending_with=None) -> _Same:
        """How the numbers or dates under the x-axis are written. chart.write_ticks_x_as("thousands")

        "percent" adds a % sign (out_of=1 if your numbers are shares, so 0.25 shows as 25 %);
        "thousands" writes 12,500; "scientific" writes 1.2 × 10⁴; "plain" never uses 1e4;
        "short numbers" writes 12 k, 3.4 M, 5 µ (k, M, G for big numbers, m, µ for small ones; "engineering"
        means the same); "multiples of pi" writes π/2, π, 3π/2 at every half pi ("pi" means the same).
        with_decimals=1 sets the number of decimals.
        starting_with="$" writes a sign or unit before every number, ending_with=" km" after it:
        chart.write_ticks_x_as("thousands", starting_with="$"). With "short numbers", ending_with="Hz" is the
        unit after k, M ...: 10 kHz.
        For dates, write how 31 January 2026 should look: "Jan 2026", "31.01.2026",
        "2026-01-31", "31 Jan" or "13:45" (or a code such as "%d %b"); "short dates" writes each date as short
        as it can be, leaving out what the tick before already says (Jan, Feb ... with the year once).
        A Python function from a number to its text writes each tick your own way (matplotlib FuncFormatter):
        chart.write_ticks_x_as(lambda hours: f"{hours:g} h").
        """
        return self._tick_format_word("x", style, with_decimals, out_of, starting_with, ending_with)

    @friendly(renamed={"decimals": "with_decimals"})
    def write_ticks_y_as(self: _Same, style=None, with_decimals=None, out_of=100, starting_with=None,
                         ending_with=None) -> _Same:
        """How the numbers beside the y-axis are written. chart.write_ticks_y_as("percent")

        "percent" adds a % sign (out_of=1 if your numbers are shares, so 0.25 shows as 25 %);
        "thousands" writes 12,500; "scientific" writes 1.2 × 10⁴; "plain" never uses 1e4;
        "short numbers" writes 12 k, 3.4 M, 5 µ ("engineering" means the same); "multiples of pi" writes
        π/2, π, 3π/2. with_decimals=1 sets the number of decimals.
        starting_with="$" and ending_with=" kr" write a sign or unit before or after every number:
        chart.write_ticks_y_as("thousands", with_decimals=2, starting_with="$").
        Dates work as in write_ticks_x_as, and so does a Python function from a number to its text:
        chart.write_ticks_y_as(lambda marks: f"{marks:g} %").
        """
        return self._tick_format_word("y", style, with_decimals, out_of, starting_with, ending_with)

    # -------------------------------------------------------------- rotate
    def _rotate_word(self, axis, angle):
        if isinstance(angle, bool) or not isinstance(angle, numbers.Real):
            raise SimplydataError(
                f".rotate_labels_{axis}() needs an angle in degrees, for example chart.rotate_labels_{axis}(45).")
        if not -360 <= angle <= 360:
            raise SimplydataError(f"The angle should be between -360 and 360 degrees, not {angle}. Try 45 or 90.")
        # "text" phase: runs after put_ticks_x/put_ticks_y, so the new tick labels are turned as well
        return self._replace(f"rotate_labels_{axis}", "text", _rotate, axis=axis, angle=float(angle))

    @friendly
    def rotate_labels_x(self: _Same, angle=45) -> _Same:
        """Turn the names under the x-axis so long ones do not bump into each other.

        chart.rotate_labels_x() turns them 45 degrees; chart.rotate_labels_x(90) stands them up.
        """
        return self._rotate_word("x", angle)

    @friendly
    def rotate_labels_y(self: _Same, angle=45) -> _Same:
        """Turn the names beside the y-axis. chart.rotate_labels_y(30)"""
        return self._rotate_word("y", angle)

    # -------------------------------------------------------------- flip
    @friendly
    def flip_x(self: _Same) -> _Same:
        """Turn the x-axis around, so numbers grow from right to left. chart.flip_x()"""
        return self._replace("flip_x", "axes", _flip, axis="x")

    @friendly
    def flip_y(self: _Same) -> _Same:
        """Turn the y-axis upside down, for example for depth going down. chart.flip_y()"""
        return self._replace("flip_y", "axes", _flip, axis="y")

    # -------------------------------------------------------------- order of groups
    @friendly
    def order_x(self, *names, biggest_first=None):
        """Put the groups along the x-axis in your order. chart.order_x("C", "B", "A")
        (with chart.draw_bars(x="class", y="marks") on sdata.get_example("marks"))

        Groups you leave out come after the ones you name. biggest_first=True puts the
        biggest bar (or box, or line point) first, biggest_first=False the smallest; the size
        is what the chart shows (average, median, count ...).
        Month and weekday names ("Jan", "Monday") are put in calendar order without asking.
        """
        return set_order(self, "x", names, biggest_first)

    @friendly
    def order_y(self, *names, biggest_first=None):
        """Put the groups along the y-axis in your order, the first at the top.
        chart.order_y("C", "B", "A") (with chart.draw_bars(x="class", y="marks", sideways=True)
        on sdata.get_example("marks"))

        Works like order_x, for sideways bars, sideways boxes and heatmap rows.
        """
        return set_order(self, "y", names, biggest_first)

    # -------------------------------------------------------------- second y-axis
    @friendly(renamed={"chart": "drawn_as", "label": "labelled"})
    def add_second_y(self: _Same, y=None, drawn_as="lines", labelled=None, colour=None, formula=None) -> _Same:
        """A second y-axis on the right, for a column measured in other units.

        chart = sdata.chart(sdata.get_example("weather"))
        chart.draw_lines(x="month", y="temperature")
        chart.add_second_y("rain", drawn_as="bars", labelled="Rain (mm)")

        drawn_as= can be "lines", "bars" or "dots". It shares the x-axis with the chart before it.
        formula= writes the same values in other units on the right instead, with no new column:
        chart.add_second_y(formula="y * 9 / 5 + 32", labelled="Temperature (°F)"). The formula turns
        a number on the y-axis into the number on the right (any one name, such as y); it must only
        go up (or only down).
        """
        if formula is not None:  # charts phase, batch 2
            if y is not None:
                raise SimplydataError(".add_second_y() takes a column or formula=, not both.")
            return self._second_scale_step("y", formula, labelled)
        self._check_choice("add_second_y", "drawn_as", drawn_as, SECOND_KINDS)
        if y is None or not (isinstance(y, str) or is_listlike(y)):
            raise SimplydataError(
                f'.add_second_y() needs a column name, for example chart.add_second_y("rain"), not {y!r}.')
        if isinstance(y, str):
            check(self._data, y=y)
        if labelled is not None:
            labelled = str(labelled)
        if colour is not None and not (isinstance(colour, str) and is_color_like(colour)):
            raise SimplydataError(
                f'.add_second_y() needs one colour name for colour=, such as "red" or "green", not {colour!r}.')
        return self._replace("second_y", "extra", _draw_second_y, y=y, drawn_as=drawn_as, label=labelled,
                             colour=colour)

    @friendly
    def add_third_y(self: _Same, y=None, drawn_as="lines", labelled=None, colour=None) -> _Same:
        """A third y-axis, set a little apart on the right, for a third column in its own units.

        chart = sdata.chart(sdata.get_example("weather"))
        chart.draw_lines(x="month_number", y="temperature")
        chart.add_second_y("rain")
        chart.add_third_y("wind_speed", labelled="Wind (km/h)")

        It comes after add_second_y and takes the same options: drawn_as= "lines", "bars" or "dots", labelled=
        names its axis and colour= colours it (normal: a colour the other two do not use).
        """
        self._check_choice("add_third_y", "drawn_as", drawn_as, SECOND_KINDS)
        if y is None or not (isinstance(y, str) or is_listlike(y)):
            raise SimplydataError(
                f'.add_third_y() needs a column name, for example chart.add_third_y("wind_speed"), not {y!r}.')
        if isinstance(y, str):
            check(self._data, y=y)
        if colour is not None and not (isinstance(colour, str) and is_color_like(colour)):
            raise SimplydataError(
                f'.add_third_y() needs one colour name for colour=, such as "red" or "green", not {colour!r}.')
        # "axes": after add_second_y (whatever order they are written in), whose axis it sits beside
        return self._replace("third_y", "axes", _draw_second_y, y=y, drawn_as=drawn_as,
                             label=None if labelled is None else str(labelled), colour=colour, third=True)
