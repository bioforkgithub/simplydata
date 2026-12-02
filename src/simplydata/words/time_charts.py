"""Chart words for time series and signals: sticks, autocorrelation_bars, cross_correlation_bars, lag_dots,
trend_and_season, forecast, spectrum, spectrum_over_time, peak_dots.

The numbers come from the table words (find_autocorrelation_of, find_correlation_between, add_trend_and_season,
forecast, find_spectrum_of, find_each_peak_that), worked out when the word is called, so the chart shows exactly what
the table word gives back and prints the same sentences. The drawing is matplotlib.
"""

from __future__ import annotations

from .._typing import _Same

import numpy as np
from matplotlib import rcParams

from .._errors import SimplydataError, friendly, option_error, renamed_note
from .._signals import ANGLE_SHOWS
from ._helpers import check, check_thickness, check_transparency, colour_role, default_colour, palette_for, single_list


def _table_of(chart, columns=None):
    from ..table import Table

    if chart._data is None or not len(chart._data.columns):
        raise SimplydataError("This chart word needs a table: start with sdata.chart(table) or table.start_chart().")
    return Table((chart._data if columns is None else chart._data[columns]).copy())


def _frame(table):
    native = table._frame.to_native()
    return native.to_pandas() if hasattr(native, "to_pandas") else native


def _one_colour(word, data, colour, groups_come_from):
    """colour= of a word whose groups are set another way: one colour name (or None); a column stops."""
    group, fixed = colour_role(data, colour)
    if group is not None:
        raise SimplydataError(f'colour= in .{word}() is one colour, such as colour="red": {groups_come_from}.')
    return fixed


def _colours(ctx, frame, group, fixed=None):
    """[(name, part, colour)] for each group of the result table (one item without groups)."""
    if group is None or group not in frame.columns:
        return [(None, frame, default_colour(ctx.settings, fixed))]
    levels = list(dict.fromkeys(frame[group].tolist()))
    colours = palette_for(frame, group, ctx.settings)
    return [(level, frame[frame[group] == level], fixed or colour) for level, colour in zip(levels, colours)]


def _sticks_on(ax, xs, ys, colour, thickness, label=None, alpha=None):
    ax.vlines(xs, 0, ys, color=colour, linewidth=1.5 if thickness is None else thickness, zorder=2, alpha=alpha)
    ax.plot(xs, ys, "o", color=colour, markersize=5, zorder=3, label=label, alpha=alpha)


def _remember(ctx, kind, table, x, y, colour=None):
    ctx.last = dict(kind=kind, table=table, x=x, y=y, colour=colour, row_order=None)


def _draw_sticks(ctx, x, y, colour, thickness=None, transparency=None):
    from .charts import _frame as frame_for_chart

    group, fixed = colour_role(ctx.data, colour)
    table, n = frame_for_chart(ctx, x=x, y=y, colour=group)
    ax = ctx.ax
    parts = _colours(ctx, table, n["colour"], fixed)
    for name, part, col in parts:
        _sticks_on(ax, part[n["x"]].to_numpy(), part[n["y"]].to_numpy(dtype=float), col, thickness,
                   None if name is None else str(name), alpha=None if transparency is None else 1 - transparency)
    ax.axhline(0, color=rcParams["text.color"], linewidth=0.8, zorder=1)
    ax.set_xlabel(n["x"])
    ax.set_ylabel(n["y"])
    if len(parts) > 1:
        ax.legend(title=n["colour"])
    _remember(ctx, "draw_sticks", table, n["x"], n["y"], n["colour"])


def _draw_result_sticks(ctx, frame, x, y, group, low=None, high=None, label_x=None, label_y=None, word="draw_sticks"):
    ax = ctx.ax
    parts = _colours(ctx, frame, group)
    width = 0.6 / max(len(parts), 1)
    for i, (name, part, col) in enumerate(parts):
        shift = (i - (len(parts) - 1) / 2) * width if len(parts) > 1 else 0.0
        _sticks_on(ax, part[x].to_numpy(dtype=float) + shift, part[y].to_numpy(dtype=float), col, None,
                   None if name is None else str(name))
        if low is not None:
            xs = part[x].to_numpy(dtype=float)
            order = np.argsort(xs)
            for edge in (low, high):
                ax.step(xs[order], part[edge].to_numpy(dtype=float)[order], where="mid", linestyle="--", color=col,
                        linewidth=1, zorder=1.5)
    ax.axhline(0, color=rcParams["text.color"], linewidth=0.8, zorder=1)
    ax.set_xlabel(label_x or x)
    ax.set_ylabel(label_y or y)
    if len(parts) > 1:
        ax.legend(title=group)
    _remember(ctx, word, frame, x, y, group)


def _draw_lag_dots(ctx, x, y, rows_back, transparency=None, fixed=None):
    import pandas as pd

    data = ctx.data
    values = data.sort_values(x, kind="stable")[y] if x is not None else data[y]
    values = pd.to_numeric(values, errors="coerce").reset_index(drop=True)
    ax = ctx.ax
    colours = rcParams["axes.prop_cycle"].by_key()["color"] if fixed is None else [fixed]
    shown = []
    for i, k in enumerate(rows_back):
        earlier = values.shift(k)
        keep = earlier.notna() & values.notna()
        ax.scatter(earlier[keep], values[keep], s=18, color=colours[i % len(colours)], alpha=1 - (transparency or 0),
                   label=f"{k} row{'s' if k != 1 else ''} back", zorder=2)
        shown.append(np.concatenate([earlier[keep].to_numpy(dtype=float), values[keep].to_numpy(dtype=float)]))
    allv = np.concatenate(shown) if shown else np.array([0.0, 1.0])
    low, high = float(np.nanmin(allv)), float(np.nanmax(allv))
    ax.plot([low, high], [low, high], linestyle="--", color="grey", linewidth=1, zorder=1)
    ax.set_xlabel(f"{y}, rows back")
    ax.set_ylabel(y)
    if len(rows_back) > 1:
        ax.legend()
    table = pd.DataFrame({"earlier": values.shift(rows_back[0]), y: values})
    _remember(ctx, "draw_lag_dots", table, "earlier", y)


def _draw_trend_and_season(ctx, frame, x, y):
    ax = ctx.ax
    ax.set_axis_off()
    colour = default_colour(ctx.settings)
    names = [(y, y), (f"{y}_trend", "trend"), (f"{y}_season", "season"), (f"{y}_rest", "rest")]
    panels = []
    for i, (column, title) in enumerate(names):
        inner = ax.inset_axes([0, 1 - (i + 1) * 0.25 + 0.02, 1, 0.21], sharex=panels[0] if panels else None)
        xs = frame[x] if x is not None else np.arange(len(frame))
        if i == 3:
            inner.vlines(xs, 0, frame[column].to_numpy(dtype=float), color=colour, linewidth=1)
            inner.axhline(0, color="grey", linewidth=0.8)
        else:
            inner.plot(xs, frame[column].to_numpy(dtype=float), color=colour, linewidth=1.5)
        inner.set_ylabel(title)
        if i < 3:
            inner.tick_params(labelbottom=False)
        panels.append(inner)
    panels[-1].set_xlabel(x or "row")
    _remember(ctx, "draw_trend_and_season", frame, x, y)


def _draw_forecast(ctx, frame, x, group, interval, fixed=None):
    ax = ctx.ax
    for name, part, col in _colours(ctx, frame, group, fixed):
        xs = part[x]
        ax.plot(xs, part["forecast"].to_numpy(dtype=float), linestyle="--", color=col, linewidth=2, zorder=3,
                label=None)
        low = [c for c in part.columns if c.endswith("% prediction low")][0]
        high = [c for c in part.columns if c.endswith("% prediction high")][0]
        ax.fill_between(xs, part[low].to_numpy(dtype=float), part[high].to_numpy(dtype=float), color=col,
                        alpha=0.2, linewidth=0, zorder=2.5)


def _draw_spectrum(ctx, frame, column, group, log_scale, peaks):
    ax = ctx.ax
    parts = _colours(ctx, frame, group)
    for name, part, col in parts:
        part = part[part["frequency"] > 0]
        ax.plot(part["frequency"].to_numpy(dtype=float), part[column].to_numpy(dtype=float), color=col,
                linewidth=1.5, label=None if name is None else str(name))
    for f, value, period, col in peaks:
        ax.annotate(f"repeats every {period:.3g}", (f, value), textcoords="offset points", xytext=(4, 4),
                    fontsize=rcParams["legend.fontsize"], color=col)
    if log_scale:
        ax.set_yscale("log")
    if column == "coherence":  # 0 to 1 at every frequency
        ax.set_ylim(0, 1.02)
    ax.set_xlabel("frequency")
    ax.set_ylabel(column)
    if len(parts) > 1:
        ax.legend(title=group)
    _remember(ctx, "spectrum", frame, "frequency", column, group)


# draw_spectrum with two columns (matplotlib gallery batch 2): show="cross power" (SciPy signal.csd; matplotlib csd
# does the same job with other defaults) or "coherence" (SciPy signal.coherence; likewise matplotlib cohere), with
# the everyday other name "follow each other"
TWO_COLUMN_SHOWS = {"cross power": "cross power", "coherence": "coherence", "follow each other": "coherence"}


def two_column_spectrum(chart, first, second, sorted_by, show, window, step_name="draw_spectrum"):
    """The cross power (the size of the cross spectral density) or the coherence of two columns at each frequency,
    by Welch's method (Hann window, pieces overlapping by half, the mean of each piece taken away), with the pieces
    of numbers.find_coherence_with: 256 readings for 1152 readings or more, else n / 4.5 (window= sets them)."""
    import pandas as pd
    from scipy import signal

    from .._time_axis import need_filled, need_regular, series_of
    from ..numbers.numbers_3 import COHERENCE_PIECES, COHERENCE_SEGMENT

    example = f'chart.{step_name}("signal", "vibration", sorted_by="time", show="{show}")'
    table = _table_of(chart, [c for c in dict.fromkeys([sorted_by, first, second]) if c is not None])
    one = series_of(table, first, sorted_by, None, step_name, example)[0]
    two = series_of(table, second, sorted_by, None, step_name, example)[0]
    for series, column in ((one, first), (two, second)):
        need_filled(series, column, step_name, sorted_by)
        need_regular(series, step_name, sorted_by)
    a, b = one.values, two.values
    if a.size < 16:
        raise SimplydataError(f'.{step_name}(show="{show}") needs at least 16 readings in each column.')
    if window is None:
        piece = COHERENCE_SEGMENT if a.size >= COHERENCE_SEGMENT * COHERENCE_PIECES else int(a.size // COHERENCE_PIECES)
    elif isinstance(window, bool) or not isinstance(window, (int, np.integer)) or not 4 <= window <= a.size:
        raise SimplydataError(f"window= is the number of readings in each piece: a whole number from 4 to {a.size}.")
    else:
        piece = int(window)
    fs = 1.0 / one.step
    kind = TWO_COLUMN_SHOWS[show]
    if kind == "cross power":
        freq, cross = signal.csd(a, b, fs=fs, window="hann", nperseg=piece, noverlap=piece // 2, detrend="constant",
                                 scaling="density")
        values = np.abs(cross)
        sentence = (f'The cross power of "{first}" and "{second}": how much power the two share at each frequency '
                    "(the size of their cross spectral density).")
        call = "SciPy signal.csd (matplotlib csd uses other defaults: no overlap, nothing taken away)"
    else:
        freq, values = signal.coherence(a, b, fs=fs, window="hann", nperseg=piece, noverlap=piece // 2,
                                        detrend="constant")
        sentence = (f'The coherence of "{first}" and "{second}": how closely they follow each other at each frequency, '
                    "from 0 (unrelated) to 1 (always moving together).")
        call = ("SciPy signal.coherence, as numbers.find_coherence_with (matplotlib cohere uses other defaults: no "
                "overlap, nothing taken away)")
    print(sentence)
    print(f"Method: Welch's method, {call}: Hann window, pieces of {piece} readings overlapping by half."
          + (f" Readings: {one.describe()}." if hasattr(one, "describe") else ""))
    with np.errstate(divide="ignore"):
        repeats = np.where(freq > 0, 1.0 / np.where(freq > 0, freq, 1.0), np.inf)
    return pd.DataFrame({"frequency": freq, "repeats every": repeats, kind: values}), kind


def _draw_spectrum_over_time(ctx, times, frequencies, decibels):
    ax = ctx.ax
    from .second_cues import colour_map

    mesh = ax.pcolormesh(times, frequencies, decibels, shading="nearest", cmap=colour_map(ctx))
    bar = ctx.fig.colorbar(mesh, ax=ax)
    bar.set_label("power (decibels)")
    ax.set_xlabel("time")
    ax.set_ylabel("frequency")
    import pandas as pd

    _remember(ctx, "draw_spectrum_over_time", pd.DataFrame(), None, None)


def _draw_peak_dots(ctx, frame, x, y, group, dips, fixed=None):
    ax = ctx.ax
    for name, part, col in _colours(ctx, frame, group, fixed):
        ax.scatter(part[x], part["value"].to_numpy(dtype=float), marker="v" if dips else "^", s=60, color=col,
                   edgecolors=rcParams["axes.facecolor"], zorder=4)


class TimeChartWords:
    """Chart words for time series and signals (mixed into Chart)."""

    def _last_layer(self, word, kinds=("lines", "dots", "area", "draw_sticks")):
        from .._core import PHASES

        draws = [s for s in self._steps if s.phase == PHASES["draw"] and s.name in kinds]
        return draws[-1].kwargs if draws else {}

    def _xy(self, word, x, y, example):
        last = self._last_layer(word)
        x = last.get("x") if x is None else x
        y = last.get("y") if y is None else y
        if y is None:
            raise SimplydataError(f".{word}() needs y= (the column), for example {example}.")
        check(self._data, x=x, y=y)
        return x, y, last.get("colour")

    def _column_first(self, word, column, sorted_by, example):
        """(column, sorted_by) of a chart word that takes the column first, as its table word does; a lines
        layer before it gives them when left out."""
        last = self._last_layer(word)
        column = last.get("y") if column is None else column
        sorted_by = last.get("x") if sorted_by is None else sorted_by
        if column is None:
            raise SimplydataError(f".{word}() needs the column first, for example {example}.")
        check(self._data, x=sorted_by, y=column)
        return column, sorted_by

    @friendly
    def draw_sticks(self: _Same, x=None, y=None, colour=None, thickness=None, transparency=None) -> _Same:
        """A thin line from 0 up (or down) to each value, with a dot on top (a stem chart).

        chart = sdata.chart(sdata.get_example("weather"))
        chart.draw_sticks(x="month_number", y="rain", colour="city")
        Good for values at separate places, such as correlations for each number of rows back.
        colour="group" draws each group in its own colour. thickness=3 draws thicker sticks (normal is 1.5).
        transparency=0.5 makes the sticks and dots half see-through (0 is solid), as the other draw_ words do.
        """
        thickness = check_thickness("draw_sticks", thickness)
        transparency = check_transparency("draw_sticks", transparency)
        x, y = single_list(x, y)
        if x is None or y is None:
            raise SimplydataError('.draw_sticks() needs x= and y=, for example chart.draw_sticks(x="rows back", y="correlation").')
        group, _ = colour_role(self._data, colour)
        check(self._data, x=x, y=y, colour=group)
        self._need_axes("draw_sticks")
        return self._add("draw_sticks", "draw", _draw_sticks, x=x, y=y, colour=colour, thickness=thickness,
                         transparency=transparency)

    @friendly(renamed={"y": "column", "x": "sorted_by"})
    def draw_autocorrelation_bars(self: _Same, column=None, sorted_by=None, rows_back=None, show="correlation",
                             band="white noise") -> _Same:
        """Sticks for the correlation of a column with itself 1, 2, ... rows back, with the noise band.

        chart.draw_autocorrelation_bars("visitors", sorted_by="month")   (with one museum of sdata.get_example("visitors"))
        The column first, sorted_by= the time column (the order), as table.find_autocorrelation_of: the heights
        are its numbers (rows_back=, show="correlation" or "partial", band="white noise" or "bartlett"); the
        dashed lines are the band, as R plot(acf(x)). colour= groups are not used: keep one series first.
        """
        y, x = self._column_first("draw_autocorrelation_bars", column, sorted_by,
                                  'chart.draw_autocorrelation_bars("visitors", sorted_by="month")')
        got = _frame(_table_of(self).find_autocorrelation_of(y, sorted_by=x, rows_back=rows_back, show=show, band=band))
        value = [c for c in got.columns if c not in ("rows back", "band low", "band high", "outside band",
                                                     "Ljung-Box statistic", "Ljung-Box p-value")][-1]
        self._need_axes("draw_autocorrelation_bars")
        return self._add("draw_autocorrelation_bars", "draw", _draw_result_sticks, frame=got, x="rows back", y=value,
                         group=None, low="band low", high="band high", word="draw_autocorrelation_bars")

    @friendly(renamed={"x": "sorted_by"})
    def draw_cross_correlation_bars(self: _Same, *columns, sorted_by=None, rows_back=None, **other_names) -> _Same:
        """Sticks for the correlation of two columns when the second is shifted by -k to k rows.

        chart = sdata.chart(sdata.get_example("sensor"))
        chart.draw_cross_correlation_bars("signal", "vibration", sorted_by="time", rows_back=20)
        The two columns first, sorted_by= the time column, as table.find_correlation_between: the heights are
        its numbers. A high stick at shift 6 means the second column follows the first 6 rows later.
        """
        example = 'chart.draw_cross_correlation_bars("signal", "vibration", sorted_by="time")'
        columns = list(columns)
        for old, place in (("y", 0), ("against", 1)):  # the spellings before 0.6 was released
            if old in other_names:
                renamed_note(f"{old}=", "the first column" if place == 0 else "the second column")
                value = other_names.pop(old)
                if len(columns) > place:
                    raise SimplydataError(f"Give the {'first' if place == 0 else 'second'} column once ({old}= is "
                                          f"its old name). For example, {example}.")
                columns.insert(place, value)
        if other_names:
            raise option_error("draw_cross_correlation_bars", next(iter(other_names)), ["sorted_by", "rows_back"])
        if len(columns) != 2:
            raise SimplydataError(f".draw_cross_correlation_bars() needs two columns, for example {example}.")
        y, against = columns
        x = sorted_by if sorted_by is not None else self._last_layer("draw_cross_correlation_bars").get("x")
        check(self._data, x=x, y=y)
        check(self._data, y=against)
        rows_back = 10 if rows_back is None else rows_back
        got = _frame(_table_of(self).find_correlation_between(y, against, rows_back=rows_back, sorted_by=x))
        shift = [c for c in got.columns if c.startswith("shift")][0]
        value = [c for c in got.columns if c not in (shift,) and got[c].dtype.kind == "f"][0]
        low = high = None
        if "band low" in got.columns:
            low, high = "band low", "band high"
        self._need_axes("draw_cross_correlation_bars")
        return self._add("draw_cross_correlation_bars", "draw", _draw_result_sticks, frame=got, x=shift, y=value,
                         group=None, low=low, high=high, word="draw_cross_correlation_bars")

    @friendly(renamed={"y": "column", "x": "sorted_by"})
    def draw_lag_dots(self: _Same, column=None, sorted_by=None, rows_back=1, transparency=None, colour=None) -> _Same:
        """Dots of each value against the value some rows back, with the 1:1 line (as R lag.plot).

        chart.draw_lag_dots("visitors", sorted_by="month", rows_back=[1, 12])   (with one museum of sdata.get_example("visitors"))
        The column first, sorted_by= the time column (the order; table order without it). rows_back= one
        number or a list: each gets its own colour. Dots near the dashed 1:1 line mean the value is like
        the one rows_back earlier. transparency=0.5 makes the dots half see-through where many overlap.
        colour="red" draws the dots in that colour (with one rows_back; several each get their own colour).
        """
        if column is None:
            raise SimplydataError('.draw_lag_dots() needs the column first, for example chart.draw_lag_dots("visitors", '
                                  'sorted_by="month").')
        y, x = column, sorted_by
        check(self._data, x=x, y=y)
        transparency = check_transparency("draw_lag_dots", transparency)
        ks = rows_back if isinstance(rows_back, (list, tuple)) else [rows_back]
        if not ks or any(isinstance(k, bool) or not isinstance(k, int) or k < 1 for k in ks):
            raise SimplydataError("rows_back= needs whole numbers of 1 or more, such as rows_back=[1, 12].")
        fixed = _one_colour("draw_lag_dots", self._data, colour, "the dots of each rows_back= get their own colour")
        if fixed is not None and len(ks) > 1:
            raise SimplydataError(f"colour= paints the dots of one rows_back= in one colour, but rows_back={list(ks)} "
                                  "gives each its own colour, told apart in the legend. Leave out colour=, or give "
                                  f'one rows_back=: chart.draw_lag_dots("{y}", rows_back={ks[0]}, colour="{colour}").')
        self._need_axes("draw_lag_dots")
        return self._add("draw_lag_dots", "draw", _draw_lag_dots, x=x, y=y, rows_back=list(ks), transparency=transparency,
                         **({} if fixed is None else {"fixed": fixed}))

    @friendly(renamed={"method": "test_method"})
    def draw_trend_and_season(self: _Same, x=None, y=None, repeats_every=None, test_method="loess") -> _Same:
        """Four panels sharing x: the column itself, its trend, its season and the rest (as R plot(stl(...)),
        which labels the first panel "data").

        chart.draw_trend_and_season(x="month", y="visitors", repeats_every="year")   (with one museum of sdata.get_example("visitors"))
        The parts are those of table.add_trend_and_season (repeats_every=, test_method="loess", "moving
        averages" or "straight line"); the first panel is named after the column.
        """
        if y is None:
            raise SimplydataError('.draw_trend_and_season() needs y=, for example chart.draw_trend_and_season(x="month", '
                                  'y="visitors", repeats_every="year").')
        check(self._data, x=x, y=y)
        table = _table_of(self, [c for c in (x, y) if c is not None])
        table.add_trend_and_season(y, sorted_by=x, repeats_every=repeats_every, test_method=test_method)
        print("Drawn by matplotlib: four panels sharing x (the column, its trend, its season and the rest), as inset "
              "axes in one chart.")
        got = _frame(table)
        if x is not None:
            got = got.sort_values(x, kind="stable")
        self._need_axes("draw_trend_and_season")
        return self._add("draw_trend_and_season", "draw", _draw_trend_and_season, frame=got, x=x, y=y)

    @friendly(renamed={"method": "test_method"})
    def draw_forecast(self: _Same, x=None, y=None, steps_ahead=12, test_method="exponential smoothing", repeats_every=None, trend=True,
                 season="added", order=None, seasonal_order=None, interval=95, colour=None) -> _Same:
        """The forecast after the data: a dashed line and its interval band, per colour group.

        chart = sdata.chart(sdata.get_example("visitors"))
        chart.draw_lines(x="month", y="visitors", colour="museum")
        chart.draw_forecast(steps_ahead=12, repeats_every="year")
        x= and y= come from the lines before it (or give them). The numbers and the printed sentence are
        those of table.forecast (test_method=, repeats_every=, interval= ...); the colour groups of the lines
        are forecast one by one.
        colour="red" draws every forecast and its band in that colour; normally each colour group of the lines has its
        own.
        """
        fixed = _one_colour("draw_forecast", self._data, colour, "the colour groups come from the lines before it")
        x, y, colour = self._xy("draw_forecast", x, y, 'chart.draw_lines(x="month", y="visitors").draw_forecast(steps_ahead=12)')
        group = colour if isinstance(colour, str) and colour in self._data.columns else None
        got = _frame(_table_of(self).forecast(y, sorted_by=x, steps_ahead=steps_ahead, test_method=test_method,
                                               repeats_every=repeats_every, trend=trend, season=season, order=order,
                                               seasonal_order=seasonal_order, interval=interval, for_each_group_in=group))
        return self._add("forecast", "extra", _draw_forecast, frame=got, x=x, group=group, interval=interval,
                         **({} if fixed is None else {"fixed": fixed}))

    @friendly(renamed={"method": "test_method", "y": "column", "x": "sorted_by"})
    def draw_spectrum(self: _Same, *columns, column=None, sorted_by=None, test_method="periodogram", show="power",
                      window=None, log_scale=True) -> _Same:
        """Power against frequency: which cycles a column holds, the 3 strongest peaks labelled with their period.

        chart = sdata.chart(sdata.get_example("sensor"))
        chart.draw_spectrum("signal", sorted_by="time")
        The column first, sorted_by= the time column, as table.find_spectrum_of: the numbers are its numbers
        (test_method="periodogram", "welch" or "lomb-scargle"; show="power", "decibels" or "amplitude").
        show="angle" draws where in its cycle each frequency starts (-180 to 180 degrees) and show="phase" the
        same without the jumps at 180 (unwrapped).
        log_scale=True puts the power on a log scale (not for decibels). With one column, the colour= groups of the
        lines before it each get a line.
        Two columns, as draw_cross_correlation_bars takes them, compare them at each frequency over the whole table
        (not for colour groups): show="cross power" is how much power they share (SciPy signal.csd),
        show="coherence" (or "follow each other") how closely they follow each other, from 0 to 1 (SciPy
        signal.coherence, as numbers.find_coherence_with). matplotlib csd and cohere draw the same kind of curve
        with other defaults (no overlap, nothing taken away), so their numbers differ:
          chart.draw_spectrum("signal", "vibration", sorted_by="time", show="coherence")
        """
        columns = list(columns)
        if column is not None:
            if columns:
                raise SimplydataError("Give the column once: first in the brackets, or as column=.")
            columns = [column]
        if len(columns) > 2:
            raise SimplydataError(".draw_spectrum() takes one column, or two to compare, for example "
                                  'chart.draw_spectrum("signal", "vibration", sorted_by="time", show="coherence").')
        column = columns[0] if columns else None
        if column is None:
            raise SimplydataError('.draw_spectrum() needs the column first, for example chart.draw_spectrum("signal", '
                                  'sorted_by="time").')
        if len(columns) == 2 or show in TWO_COLUMN_SHOWS:
            return self._two_column_spectrum(columns, sorted_by, test_method, show, window, log_scale)
        y, x = column, sorted_by
        check(self._data, x=x, y=y)
        last = self._last_layer("draw_spectrum")
        colour = last.get("colour") if last.get("y") == y else None
        group = colour if isinstance(colour, str) and colour in self._data.columns else None
        got = _frame(_table_of(self).find_spectrum_of(y, sorted_by=x, test_method=test_method, show=show, window=window,
                                                 for_each_group_in=group))
        column = [c for c in got.columns if c not in ("frequency", "repeats every", "share of variance (%)")
                  and c != group][-1]
        from .._signals import strongest_cycles

        angles = show in ANGLE_SHOWS  # an angle has no strongest cycle and no log scale
        peaks = []
        for name, part in ([] if angles else [(None, got)] if group is None else list(got.groupby(group, sort=False))):
            # the same cycles as the printed sentence: the strongest local peaks, not the 3 biggest values (which
            # can sit side by side on one broad peak)
            at = strongest_cycles(part["frequency"].to_numpy(dtype=float), part[column].to_numpy(dtype=float))
            for _, row in part.iloc[at].iterrows():
                peaks.append((row["frequency"], row[column], row["repeats every"], rcParams["text.color"]))
        if self._steps and any(s.name == "spectrum" for s in self._steps):
            raise SimplydataError(".draw_spectrum() is already on this chart.")
        self._need_axes("draw_spectrum")
        return self._add("spectrum", "draw", _draw_spectrum, frame=got, column=column, group=group,
                         log_scale=bool(log_scale) and show != "decibels" and not angles, peaks=peaks)

    def _two_column_spectrum(self, columns, sorted_by, test_method, show, window, log_scale=True):
        """draw_spectrum with two columns: the cross power or the coherence (checked, worked out, drawn)."""
        example = 'chart.draw_spectrum("signal", "vibration", sorted_by="time", show="coherence")'
        if len(columns) != 2:
            raise SimplydataError(f'show="{show}" compares two columns, so it needs both, for example {example}.')
        if show not in TWO_COLUMN_SHOWS:
            if sorted_by is None:  # draw_spectrum("signal", "time") in the old way, with the time column second
                first, second = columns
                raise SimplydataError(
                    f'.draw_spectrum("{first}", "{second}") reads "{second}" as a second column to compare with '
                    f'"{first}": the second place in the brackets is now for a second column. To sort the readings '
                    f'by "{second}", give it as sorted_by=: chart.draw_spectrum("{first}", sorted_by="{second}").')
            raise SimplydataError(f'.draw_spectrum() with two columns compares them: show="cross power" or '
                                  f'show="coherence" (or "follow each other"), not show="{show}". For example '
                                  f"{example}.")
        if test_method not in ("periodogram", "welch"):
            raise SimplydataError(f'show="{show}" is worked out by Welch\'s method; leave out test_method=.')
        first, second = columns
        if first == second:
            raise SimplydataError(f'.draw_spectrum() needs two different columns to compare, not "{first}" twice.')
        check(self._data, x=sorted_by, y=first)
        check(self._data, y=second)
        last = self._last_layer("draw_spectrum")
        colour = last.get("colour") if last.get("y") in (first, second) else None
        if isinstance(colour, str) and colour in self._data.columns:
            raise SimplydataError(
                f'.draw_spectrum() with two columns compares them over the whole table, so it cannot draw a line for '
                f'each "{colour}" group of the lines before it. Draw it on a chart of its own, '
                f'for example {example}; or keep the rows of one group first with table.keep_rows_where(...).')
        got, column = two_column_spectrum(self, first, second, sorted_by, show, window)
        if self._steps and any(s.name == "spectrum" for s in self._steps):
            raise SimplydataError(".draw_spectrum() is already on this chart.")
        self._need_axes("draw_spectrum")
        return self._add("spectrum", "draw", _draw_spectrum, frame=got, column=column, group=None,
                         log_scale=bool(log_scale) and column == "cross power", peaks=[])

    @friendly(renamed={"y": "column", "x": "sorted_by"})
    def draw_spectrum_over_time(self: _Same, column=None, sorted_by=None, window=256, window_shape="hann") -> _Same:
        """How the cycles in a column change over time: a heat map of time, frequency and power (decibels).

        chart = sdata.chart(sdata.get_example("sensor"))
        chart.draw_spectrum_over_time("signal", sorted_by="time", window=100)
        The column first, sorted_by= the time column. The column is cut into pieces of window= readings
        that overlap by half; each piece gets its periodogram (window_shape= weights, the mean of each piece
        removed), as SciPy signal.spectrogram; the time of each piece is its middle. The readings must be
        evenly spaced (sorted_by=) and filled in.
        """
        from .._time_axis import need_filled, need_regular, series_of

        example = 'chart.draw_spectrum_over_time("signal", sorted_by="time")'
        if column is None:
            raise SimplydataError(f".draw_spectrum_over_time() needs the column first, for example {example}.")
        y, x = column, sorted_by
        check(self._data, x=x, y=y)
        table = _table_of(self)
        one = series_of(table, y, x, None, "draw_spectrum_over_time", example)[0]
        need_filled(one, y, "draw_spectrum_over_time", x)
        if x is not None:
            need_regular(one, "draw_spectrum_over_time", x)
        if isinstance(window, bool) or not isinstance(window, int) or not 4 <= window <= len(one.values):
            raise SimplydataError(f"window= needs a whole number of readings from 4 to {len(one.values)}.")
        frequencies, times, power = spectrum_over_time(one.values, one.step, window, window_shape)
        start = one.times[0] if one.times is not None else 0.0
        with np.errstate(divide="ignore"):
            decibels = 10 * np.log10(power)
        print(f'Spectrum over time of "{y}": {len(times)} pieces of {window} readings (half overlap, {window_shape} '
              f"weights), frequencies 0 to {frequencies[-1]:.4g}. Method: SciPy signal.spectrogram.")
        self._need_axes("draw_spectrum_over_time")
        return self._add("draw_spectrum_over_time", "draw", _draw_spectrum_over_time, times=times + start,
                         frequencies=frequencies, decibels=decibels)

    @friendly(renamed={"at_least": "is_at_least", "at_most": "is_at_most"})
    def draw_peak_dots(self: _Same, x=None, y=None, is_at_least=None, apart=None, stands_out_by=None, dips=False, is_at_most=None,
                       colour=None) -> _Same:
        """Dots on the peaks of the line (and on the dips with dips=True).

        chart = sdata.chart(sdata.get_example("sensor"))
        chart.draw_lines(x="time", y="signal")
        chart.draw_peak_dots(is_at_least=1, apart=0.05)
        The peaks are those of table.find_each_peak_that (is_at_least=, apart=, stands_out_by=); dips=True marks the
        dips of table.find_each_dip_that instead (is_at_most=). x= and y= come from the lines before it.
        colour="red" draws every peak dot in that colour; normally each colour group of the lines has its own.
        """
        fixed = _one_colour("draw_peak_dots", self._data, colour, "the colour groups come from the lines before it")
        x, y, colour = self._xy("draw_peak_dots", x, y, 'chart.draw_lines(x="time", y="signal").draw_peak_dots(is_at_least=1)')
        group = colour if isinstance(colour, str) and colour in self._data.columns else None
        table = _table_of(self)
        if dips:
            got = table.find_each_dip_that(y, sorted_by=x, is_at_most=is_at_most, apart=apart, stands_out_by=stands_out_by,
                                  for_each_group_in=group)
        else:
            if is_at_most is not None:
                raise SimplydataError("is_at_most= goes with dips=True.")
            got = table.find_each_peak_that(y, sorted_by=x, is_at_least=is_at_least, apart=apart, stands_out_by=stands_out_by,
                                   for_each_group_in=group)
        frame = _frame(got)
        where = x if x is not None else "position"
        return self._add("draw_peak_dots", "extra", _draw_peak_dots, frame=frame, x=where,
                         y=y, group=group if group in frame.columns else None, dips=bool(dips),
                         **({} if fixed is None else {"fixed": fixed}))


def spectrum_over_time(values, step, window, window_shape="hann"):
    """(frequencies, times, power) from SciPy signal.spectrogram: pieces of window readings, half overlap,
    window_shape= weights (periodic), each piece's mean removed, one-sided density."""
    from scipy import signal

    return signal.spectrogram(np.asarray(values, dtype=float), fs=1 / step, window=window_shape, nperseg=int(window),
                              noverlap=int(window) // 2, detrend="constant", scaling="density", mode="psd")
