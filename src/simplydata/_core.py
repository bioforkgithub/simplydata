"""The heart of simplydata: a chart records steps and draws them when needed.

Why record instead of drawing straight away?
* the order of a user's lines does not matter (legend before bars still works)
* style and size can be changed at any time
* the same steps can be drawn again on many panels (draw_one_chart_for_each_group_in, put_side_by_side)

Every public step:
1. checks its input straight away, so mistakes are reported on the line that made them
2. records a Step (what to draw, in which phase)
3. returns the chart, so steps can also be chained on one line
"""

from __future__ import annotations

from ._typing import _Same

import io
import math
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

import pandas as pd
from matplotlib.figure import Figure

from . import _style
from ._data import load
from ._errors import (SimplydataError, choice_error, friendly, missing_word_error, old_word_error, other_name_error,
                      public_words, suggest)
from ._errors import SimplydataAttributeError, SimplydataFileNotFoundError
from ._units import check_number

# Phases decide drawing order, whatever order the user wrote the steps in.
PHASES = {
    "setup": 0,   # things that must exist before drawing
    "draw": 1,    # bars, lines, dots ... (kept in the user's order, so later layers sit on top)
    "extra": 2,   # fit lines, error bars, reference lines, shading, notes
    "axes": 3,    # ranges, log scales, ticks
    "text": 4,    # titles and labels
    "finish": 5,  # legend and other last touches
}

# Words whose steps matplotlib can only draw on flat axes: on 3D or round (polar) axes they failed while the chart
# was drawn, with a raw error at save() (chain sweep 2026-11-30, cause 8). The check is at the word instead.
FLAT_ONLY = {
    "3d": frozenset({"shade_between_x", "shade_between_y", "draw_rectangle", "add_second_y", "add_third_y",
                     "draw_line_at_x labelled", "draw_line_at_y labelled", "draw_circle", "shade_where",
                     "draw_oval", "draw_polygon"}),  # matplotlib gaps, batch 5: patches are flat
    "polar": frozenset({"draw_line_with_slope", "add_second_y", "add_third_y", "use_log_scale_x", "make_square",
                        "shade_where"}),
}
_NOT_FLAT = {"3d": "3D charts", "polar": "round (polar) charts"}

# The kind of layer each drawing step leaves for the words after it (ctx.last["kind"] in words/charts.py), only for
# steps that always leave that one kind; and the kinds each word that works on the last layer takes (its _layer check
# when the chart is drawn). Used to stop at the word (Chart._layer_check).
LAYER_KINDS = {name: name for name in ("all_dots", "area", "bars", "boxes", "contour", "cumulative_share", "dashes",
                                       "density", "dots_3d", "histogram", "lines", "polar", "qq_dots", "spectrum",
                                       "surface", "violins")}
LAYER_KINDS.update({"count_bars": "bars", "draw_event_lines": "event_lines", "draw_hexagon_bins": "hexagon_bins",
                    "draw_lines_3d": "lines_3d", "draw_residual_dots": "residual_dots", "draw_wind_rose": "wind_rose",
                    "draw_time_bars": "time_bars", "heatmap": "heatmap", "pie": "pie"})
# drawing words that always leave a layer of their own kind (cross-talk sweep 2026-12-01, C6): fit_line after them,
# or before them, is told at the word
LAYER_KINDS.update({name: name for name in ("draw_difference_dots", "draw_forest_plot", "draw_funnel_plot",
                                            "draw_trade_off_curve", "survival_curves")})
LAYER_KINDS.update({"answer_bars": "draw_answer_bars", "cluster_tree": "draw_cluster_tree",
                    "richness_curves": "draw_richness_curves", "threshold_check": "draw_threshold_check",
                    "variogram": "draw_variogram", "draw_sticks_3d": "sticks_3d"})
# more drawing steps that always leave one kind (chains 100, 2026-12-04)
LAYER_KINDS.update({"draw_bars_3d": "bars_3d", "draw_sticks": "draw_sticks", "draw_flow_arrows": "flow_arrows",
                    "draw_spectrum_over_time": "draw_spectrum_over_time"})
LAYER_KINDS["draw_share_tiles"] = "share_tiles"  # book gaps, batch A (F11): the mosaic plot
LAYER_KINDS["draw_shared_circles"] = "shared_circles"  # book gaps, batch B (S2): the Venn diagram
# drawings whose places on the page are not the numbers of a column, as a pie's are not (Chart._own_places_check)
OWN_PLACES = {"draw_share_tiles": "tiles placed by their share of the rows",
              "draw_shared_circles": "circles placed by the values they share"}
NEEDS_LAYER = {"fit_line": {"dots"}, "fit_curve": {"dots"}, "fit_formula": {"dots"}, "fit_dose_response": {"dots"},
               "side_histograms": {"dots"}, "smooth_line": {"dots", "lines"},
               "error_bars": {"dots", "lines", "polar", "dots_3d"}, "fit_distribution": {"histogram", "density"}}
# drawing steps whose layer kind depends on their options: every kind they can leave (chains 100, 2026-12-04).
# draw_dots leaves "dots", or "dots_average" with show="average"; neither is a histogram or a density.
UNSURE_LAYER_KINDS = {"dots": frozenset({"dots", "dots_average"})}


def _layer_kinds(name):
    """The kinds of layer a drawing step can leave, or None when it is not known before drawing."""
    if name in LAYER_KINDS:
        return frozenset({LAYER_KINDS[name]})
    return UNSURE_LAYER_KINDS.get(name)


def _needs_layer(step):
    """The layer kinds a step works on (NEEDS_LAYER), with the smooth line's own: only its window methods (moving
    average ...) work on lines; LOWESS, the spline and loess work on dots (words/stats.py draw_smooth_line)."""
    if step.name == "smooth_line" and "window" not in step.kwargs:
        return {"dots"}
    return NEEDS_LAYER.get(step.name)

# Words whose fit to the chart (a colour bar, a 3D axis, bars to write on, dots to fit a line to ...) can only be
# seen when the chart is drawn. Once a drawing word is on the chart, each of them draws the chart at once and stops
# with the same message the drawing gives at save() (cross-talk sweep 2026-12-01, C6). A chart with no drawing word
# yet is left to the drawing, since the drawing may still come (steps may be given in any order).
CHECKED_AT_WORD = frozenset({
    "fit_line", "fit_curve", "fit_formula", "fit_dose_response", "fit_distribution", "draw_smooth_line",
    "draw_error_bars", "draw_side_histograms",
    "show_counts_on_colour_bar", "put_colour_bar_at_bottom", "put_colour_bar_at_top", "put_colour_bar_at_left",
    "put_colour_bar_inside", "label_colour_bar", "put_ticks_colour_bar",
    "use_log_scale_z", "use_scale_z", "put_ticks_z", "set_range_z", "label_z", "look_from", "flip_z",
    "write_numbers_on_bars", "write_names_at_end_of_lines", "use_colour_scale", "break_between_y", "order_x",
    "order_y", "order_legend", "label_legend", "add_zoom_box", "add_second_y", "put_axes_through_zero",
    "draw_line_at_x", "draw_line_at_y", "write_ticks_x_as", "write_ticks_y_as"})


def _flat_only_error(word: str, projection: str, maker: str | None = None) -> SimplydataError:
    made = f" (.{maker}() makes one)" if maker else ""
    return SimplydataError(
        f".{word}() works on flat charts with an x and a y axis, not on {_NOT_FLAT[projection]}{made}.\n"
        f"Leave out .{word}(), or draw it on a flat chart of its own:  other = sdata.chart(table)")


@contextmanager
def _plain_library_warnings():
    """While a chart is drawn: seaborn's warning that a swarm has no room for every dot is said once in plain words
    (chain sweep 2026-11-30, cause 15); any other warning is passed on as it was."""
    import re
    import warnings

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        yield
    said = set()
    for found in caught:
        text = str(found.message)
        share = re.match(r"\s*([0-9.]+%) of the points cannot be placed", text)
        # matplotlib on a log axis (chain sweep 2026-12-01, cause F05): values the word works out itself, such as
        # residuals below 0, or a curve that starts at 0 (survival curves), cannot be shown on a log scale
        no_positive = text.startswith("Data has no positive values, and therefore cannot be log-scaled")
        limit = re.match(r"Attempt to set non-positive ([xy])lim on a log-scaled axis", text)
        if share:
            if "swarm" not in said:
                print(f"Note: {share.group(1)} of the dots could not be placed side by side, so they sit on top of "
                      "each other (seaborn's swarm has no room for them). A bigger chart gives them room: "
                      "chart.set_size(width=10, height=8).")
                said.add("swarm")
        elif no_positive:
            if "no positive" not in said:
                print("Note: a log scale shows only numbers above 0, and what is drawn on it here (such as residuals, "
                      "which go below 0) has none, so the log scale could not be used (matplotlib). Leave out the "
                      "log scale, or write use_log_scale_y(through_zero=True) (or _x) for a scale that also shows 0 "
                      "and numbers below it.")
                said.add("no positive")
        elif limit:
            axis = limit.group(1)
            if axis not in said:
                print(f"Note: the {axis} axis reaches 0 or below (such as a curve that starts at 0), which a log "
                      f"scale cannot show, so matplotlib kept its own range there. "
                      f"use_log_scale_{axis}(through_zero=True) shows 0 too.")
                said.add(axis)
        else:
            warnings.warn_explicit(found.message, found.category, found.filename, found.lineno)


def _tidy_dates(fig):
    """Dates on an axis get short labels that don't overlap ("Jan", "Feb" ... with the year once)."""
    from matplotlib.dates import AutoDateFormatter, ConciseDateFormatter

    for ax in fig.axes:
        for axis in (ax.xaxis, ax.yaxis):
            if isinstance(axis.get_major_formatter(), AutoDateFormatter):
                axis.set_major_formatter(ConciseDateFormatter(axis.get_major_locator()))


# ---------------------------------------------------------------- notes while drawing
# A chart can be drawn several times for one picture (each panel of draw_one_chart_for_each_group_in, each frame
# of an animation, the zoom box ...). Notes made while drawing are collected and printed once,
# when the whole picture is done, so the same note never shows up again and again.
_NOTES = {"depth": 0, "lines": {}}
# matplotlib backends that draw no window: after chart.show() on them, the figure pyplot opened is closed
_NO_WINDOW_BACKENDS = {"agg", "pdf", "ps", "svg", "pgf", "cairo", "template"}

# The options of a chart type that name the columns it draws (the rest are settings).
COLUMN_OPTIONS = ("x", "y", "z", "colour", "size", "shape", "value", "labels", "values", "angle", "distance",
                  "low", "high", "followed_from")
# The options of a chart type that name a list of columns it uses (draw_survival_curves(allowing_for=[...])).
COLUMN_LIST_OPTIONS = ("allowing",)
# Chart types that show empty cells on purpose, so they leave nothing out.
SHOWS_EMPTY_CELLS = {"empty_cells"}
# draw words that choose their rows of a combine_studies result by its "row kind" column (_left_out_rows)
KIND_DRAWN = {"draw_forest_plot", "draw_funnel_plot"}
# Chart types that leave out a row with an infinite x or y (seaborn and matplotlib do, without a word)
LEAVES_OUT_INFINITE = {"bars", "dots", "lines", "histogram", "density"}
# Chart types whose value= is a value of the event column (value="first_esbl"), not a column: a column of the same
# name, with its own empty cells, leaves no row out of them.
VALUE_IS_NOT_A_COLUMN = {"survival_curves", "risk_curves"}


@contextmanager
def chart_notes():
    """Collect notes while a picture is drawn; print each once at the end (also when nested)."""
    _NOTES["depth"] += 1
    try:
        yield
    except BaseException:
        if _NOTES["depth"] == 1:
            _NOTES["lines"] = {}
        raise
    finally:
        _NOTES["depth"] -= 1
    if _NOTES["depth"] == 0:
        lines, _NOTES["lines"] = _NOTES["lines"], {}
        for count, make in lines.values():
            print(make(count))


def chart_note(key, make, count=0):
    """Add a note: make(total count) gives its line. Notes with the same key are one note,
    and their counts add up (names left out on each panel ...)."""
    if _NOTES["depth"] == 0:
        print(make(count))
        return
    old = _NOTES["lines"].get(key)
    _NOTES["lines"][key] = ((old[0] if old else 0) + count, make)


def _drawn_artists(ctx) -> set:
    """The ids of everything drawn on the chart's panels so far (marks, lines, patches, collections)."""
    found = set()
    for ax in list(ctx.axes or []) + [ctx.ax]:
        for each in [ax] + list(getattr(ax, "child_axes", [])):
            found.update(id(a) for a in each.get_children())
    return found


def _move_new_artists(ctx, before, by):
    """move_layer_by=0.2: what a step drew moves 0.2 along x (a group on a group axis is 1 wide), as seaborn
    so.Shift(x=0.2): the dots, lines and error bars of the layer, so it sits beside another layer."""
    import numpy as np
    from matplotlib.collections import LineCollection, PathCollection, PolyCollection
    from matplotlib.lines import Line2D

    ax = ctx.ax
    for artist in ax.get_children():
        if id(artist) in before:
            continue
        if isinstance(artist, PathCollection):
            offsets = np.asarray(artist.get_offsets(), dtype=float)
            if offsets.size:
                artist.set_offsets(offsets + np.array([by, 0.0]))
        elif isinstance(artist, Line2D):
            xs = np.asarray(artist.get_xdata(), dtype=float)
            artist.set_xdata(xs + by)
        elif isinstance(artist, LineCollection):
            artist.set_segments([np.asarray(seg, dtype=float) + np.array([by, 0.0]) for seg in artist.get_segments()])
        elif isinstance(artist, PolyCollection):  # the shaded band of error= (matplotlib fill_between)
            for path in artist.get_paths():
                path.vertices = np.asarray(path.vertices, dtype=float) + np.array([by, 0.0])
            artist.stale = True
    ax.relim()
    ax.autoscale_view()


def _tag_new_artists(ctx, before, step):
    """Each artist a step drew remembers the step (simplydata_step): a web page then knows whether a mark is one
    row of the table or a summary of several (show_when_pointing, simplydata._web.raw_step)."""
    for ax in list(ctx.axes or []) + [ctx.ax]:
        for each in [ax] + list(getattr(ax, "child_axes", [])):
            for artist in each.get_children():
                if id(artist) not in before and getattr(artist, "simplydata_step", None) is None:
                    try:
                        artist.simplydata_step = step
                    except AttributeError:
                        pass


def _quoted(names):
    names = [f'"{n}"' for n in names]
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " or " + names[-1]


SAVE_FORMATS = ("png", "pdf", "svg", "eps", "jpg", "jpeg", "tif", "tiff", "gif", "mp4")
WEB_FORMATS = ("html",)  # a web page drawn by plotly from what matplotlib drew (simplydata._web; simplydata[web])

# The word that changes each setting, for the line chart.undo() prints (charts phase, batch 1)
_SETTING_WORDS = {"style": "use_style", "width": "set_size", "height": "set_size", "pixels": "set_size",
                  "size_set": "set_size", "colour": "use_colour", "colours": "use_colours",
                  "colour_scale": "use_colour_scale", "grid": "show_grid", "font_size": "use_font_size",
                  "font_name": "use_font", "legend_title": "label_legend", "split": "draw_one_chart_for_each_group_in",
                  "animate": "animate", "shapes": "use_shapes", "title": "write_title_on_top",
                  # charts phase, batch 3
                  "y_break": "break_between_y", "pointing": "show_when_pointing", "range_bar_x": "add_range_bar_x",
                  "page_border": "draw_border_round_page"}  # matplotlib gaps, batch 3


@dataclass
class Step:
    name: str
    phase: int
    func: Callable
    kwargs: dict
    scope: str = "axes"  # "axes": once per panel; "figure": once per figure
    order: int = 0


@dataclass
class Context:
    """Everything a step needs while drawing."""

    fig: Figure
    ax: object
    data: pd.DataFrame
    settings: dict
    axes: list = field(default_factory=list)  # all panels (figure-scope steps use this)
    panel_title: str | None = None
    last: dict | None = None  # the most recent data layer: kind, table, x, y, colour
    store: dict = field(default_factory=dict)  # free space for steps (e.g. second y-axis)


class BaseChart:
    """A chart. Make one with sdata.chart(...)."""

    # Old names (they stopped working in version 0.3.0 and stop with the new name): old -> new.
    _OLD_WORDS = {
        "bars": "draw_bars", "lines": "draw_lines", "dots": "draw_dots", "area": "draw_area",
        "histogram": "draw_histogram", "boxes": "draw_boxes", "violins": "draw_violins", "heatmap": "draw_heatmap",
        "pie": "draw_pie", "polar": "draw_polar", "contour": "draw_contour", "surface": "draw_surface",
        "dots_3d": "draw_dots_3d", "band": "draw_band", "empty_cells": "draw_map_of_empty_cells",
        "error_bars": "draw_error_bars", "curve": "draw_curve", "smooth_line": "draw_smooth_line",
        "density": "draw_density", "count_bars": "draw_count_bars", "all_dots": "draw_all_dots",
        "side_histograms": "draw_side_histograms", "qq_dots": "draw_qq_dots",
        "cumulative_share": "draw_cumulative_share", "title_top": "write_title_on_top",
        "caption_bottom": "write_caption_at_bottom", "note": "write_note",
        "numbers_on_bars": "write_numbers_on_bars", "names_on_dots": "write_names_on_dots",
        "font_size": "use_font_size", "font_name": "use_font", "range_x": "set_range_x", "range_y": "set_range_y",
        "log_scale_x": "use_log_scale_x", "log_scale_y": "use_log_scale_y", "ticks_x": "put_ticks_x",
        "ticks_y": "put_ticks_y", "tick_format_x": "write_ticks_x_as", "tick_format_y": "write_ticks_y_as",
        "second_y": "add_second_y", "colour": "use_colour", "colours": "use_colours",
        "colour_scale": "use_colour_scale", "style": "use_style", "size": "set_size",
        "legend_top": "put_legend_at_top", "legend_bottom": "put_legend_at_bottom",
        "legend_left": "put_legend_on_left", "legend_right": "put_legend_on_right",
        "one_chart_per": "draw_one_chart_for_each_group_in", "zoom_box": "add_zoom_box",
        "survival_curves": "draw_survival_curves", "line_at_x": "draw_line_at_x", "line_at_y": "draw_line_at_y",
        "line_with_slope": "draw_line_with_slope", "color": "use_color", "colors": "use_colors",
        "color_scale": "use_color_scale", "all_points": "draw_all_dots",
        "colour_bar_label": "label_colour_bar", "color_bar_label": "label_colour_bar",
        "one_per": "draw_one_chart_for_each_group_in",
        # charts phase, batch 1 (decision D11, approved by Manish 2026-11-25): every chart type starts with draw_
        "sticks": "draw_sticks", "spectrum": "draw_spectrum", "spectrum_over_time": "draw_spectrum_over_time",
        "lag_dots": "draw_lag_dots", "peak_dots": "draw_peak_dots", "difference_dots": "draw_difference_dots",
        "forecast": "draw_forecast", "trend_and_season": "draw_trend_and_season",
        "autocorrelation_bars": "draw_autocorrelation_bars", "cross_correlation_bars": "draw_cross_correlation_bars",
        "trade_off_curve": "draw_trade_off_curve", "forest_plot": "draw_forest_plot",
    }

    def __init__(self, data=None, sheet=None, fast: bool = False):
        self._data = load(data, sheet=sheet, fast=fast)
        self._steps: list[Step] = []
        self._settings = self._first_settings()
        self._cache: Figure | None = None
        self._history: list = []  # chart.undo(): the steps and settings before each word

    def _crash_stop(self, word: str, error=None) -> str | None:
        """The friendly stop for a chart word that broke with a Python error on a table with no rows, or None (the
        same as a table's own: table/_base.py, _errors.friendly)."""
        if self._data is None or len(self._data):
            return None
        return f"The table has no rows, so .{word}() has nothing to draw."

    @staticmethod
    def _first_settings() -> dict:
        """The settings of a new chart (and of chart.start_again())."""
        settings = {
            "style": "paper",
            "width": 8.0,
            "height": 6.0,
            "font_size": None,
            "grid": None,
            "split": None,  # set by draw_one_chart_for_each_group_in(): dict(by=, row=, column=, columns=)
            "projection": None,  # "polar" or "3d" for charts that need special axes
        }
        # sdata.use_style(...) and sdata.use_colours(...): the look of every chart made after them in this script
        settings.update(_style.script_settings())
        return settings

    @friendly
    def draw_border_round_page(self: _Same, colour="grey", thickness=1) -> _Same:
        """A line round the whole page of the chart (or of a page of charts). chart.draw_border_round_page()
        (with chart.draw_dots(x="hours", y="marks") on sdata.get_example("marks"))

        colour= the colour of the line ("grey" when left out) and thickness= its width in points (1), as on lines:
        chart.draw_border_round_page(colour="black", thickness=2) (matplotlib Figure set_edgecolor and
        set_linewidth). The line stays with save(see_through=True).
        """
        from .words._helpers import check_thickness
        from .words.look import check_colour

        check_colour(colour, "draw_border_round_page")
        thickness = check_thickness("draw_border_round_page", thickness)
        self._set(page_border=(colour, float(thickness)))
        object.__setattr__(self, "_cache", None)
        return self

    @friendly
    def start_again(self: _Same) -> _Same:
        """Go back to the chart as it was at the start: its table, with no steps. chart.start_again()

        The same word as table.start_again(): every step is taken off (what is drawn, the titles, the look, the
        size), as matplotlib ax.cla() and fig.clf() empty a chart; the table stays. chart.undo() brings the steps
        back. A page of charts is made of its charts: start each chart again, then put them on a new page.
        """
        if "_charts" in self.__dict__:
            raise SimplydataError("A page has no steps of its own to take off: it is made of its charts. Use "
                                  "chart.start_again() on each chart, then put them on a new page, for example "
                                  "sdata.put_side_by_side(chart_a, chart_b).")
        self._remember_for_undo("start_again")
        object.__setattr__(self, "_steps", [])
        object.__setattr__(self, "_settings", self._first_settings())
        object.__setattr__(self, "_cache", None)
        print("Started again: the chart has its table and no steps (chart.undo() brings them back).")
        return self

    # ------------------------------------------------------------------ copies
    @friendly
    def make_copy(self: _Same) -> _Same:
        """Give back an independent copy of the chart. backup = chart.make_copy()

        Steps on one never change the other: after backup = chart.make_copy(), chart.write_title_on_top("A") leaves
        backup as it was, so one chart can be the start of two (matplotlib copy.deepcopy(fig) and seaborn's habit of
        starting again). The copy keeps the steps so far (backup.undo()). A plain backup = chart gives the same chart
        a second name, not a copy. A page of charts (sdata.put_side_by_side(...)) copies its charts too.
        """
        return self.__copy__()

    def __copy__(self):
        """copy.copy(chart) and copy.deepcopy(chart) give the same independent copy as chart.make_copy()."""
        import copy
        import dataclasses

        new = object.__new__(type(self))
        for key, value in self.__dict__.items():
            if key == "_cache":
                value = None  # drawn again for the copy
            elif key == "_steps":
                value = [dataclasses.replace(s, kwargs=dict(s.kwargs)) for s in value]
            elif key == "_history":
                value = [(word, what, list(steps), dict(settings)) for word, what, steps, settings in value]
            elif key == "_data":
                value = value.copy()
            elif key in ("_charts", "_cells"):
                continue  # a page: its charts below
            else:
                try:
                    value = copy.deepcopy(value)
                except Exception:  # something that cannot be copied (an open file ...) is shared, as it is only read
                    pass
            object.__setattr__(new, key, value)
        if "_charts" in self.__dict__:  # a page of charts: each chart copied, and put in the same cells
            copies = {id(c): c.make_copy() for c in self._charts}
            object.__setattr__(new, "_charts", [copies[id(c)] for c in self._charts])
            object.__setattr__(new, "_cells", [(copies.get(id(cell[0]), cell[0]), *cell[1:])
                                               for cell in self.__dict__.get("_cells", [])])
        return new

    def __deepcopy__(self, memo):
        return self.__copy__()

    # ------------------------------------------------------------------ recording
    def _remember_for_undo(self, what: str):
        """Keep the steps and settings as they are before a word changes them, for chart.undo().

        A word that changes several things (a setting and a step) is one step back: everything changed while
        one word runs (the outermost word the user called) shares one memory."""
        from ._cite import _frames, outermost_word

        object.__setattr__(self, "_shown_in_cell", None)  # changed after show(): the end of the cell shows it again
        history = self.__dict__.get("_history")
        if history is None:  # a page of charts, or a chart made before undo existed
            history = []
            object.__setattr__(self, "_history", history)
        frames = _frames()
        word_running = frames[0] if frames else None
        if word_running is not None and history and history[-1][0] is word_running:
            return
        settings = {k: (dict(v) if isinstance(v, dict) else list(v) if isinstance(v, list) else v)
                    for k, v in self._settings.items()}
        what = outermost_word() or what  # the word the user called, not the step it adds ("legend")
        history.append((word_running, what, list(self._steps), settings))

    def _flat_only(self, name: str, kwargs: dict, projection) -> str | None:
        """The word, when a step of it cannot be drawn on 3D or round (polar) axes (FLAT_ONLY), else None."""
        word = "add_third_y" if name == "third_y" else self._public_name(name)  # its step has an inner name
        if word in ("draw_line_at_x", "draw_line_at_y") and kwargs.get("label") is not None:
            word_key = f"{word} labelled"
        else:
            word_key = word
        found = FLAT_ONLY.get(projection, ())
        return word if word_key in found or name in found else None

    def _layer_check(self, new: "Step"):
        """Stop at the word when a word that works on one kind of layer (fit_line on dots ...) will meet another kind
        when the chart is drawn: the same message the drawing gives at save(), as soon as the information is there
        (chain sweep 2026-11-30, cause 5). Only layers whose kind is sure (LAYER_KINDS) are judged; a chart with no
        layer yet is left to the drawing, since the layer may still come."""
        steps = sorted(self._steps + [new], key=lambda s: (s.phase, s.order))
        last = None
        for step in steps:
            if step.phase == PHASES["draw"] and step.scope == "axes" and step.name != "band":
                last = step.name
            needs = _needs_layer(step)
            kinds = _layer_kinds(last)
            if needs is None or kinds is None or kinds & needs:
                continue
            if step is not new and _layer_kinds(new.name) is None:
                continue  # an older mismatch is not this word's doing: it is said when the chart is drawn
            found = LAYER_KINDS.get(last, last)
            if step.name == "fit_distribution":
                from .words.curves import _histogram_layer_error

                raise _histogram_layer_error(found)
            from .words.stats import _wrong_layer

            raise _wrong_layer(self._public_name(step.name), needs - {"dots_3d"}, found)

    def _check_fits_now(self, word: str, before) -> None:
        """Called by the friendly decorator after a word of CHECKED_AT_WORD has run: when the chart already has a
        drawing word, draw it now (nothing is shown or saved, notes and warnings stay quiet) and stop with the
        drawing's own message about this word, so the mistake is told on the line that made it. The word's change
        is taken back first, as for any word that stops. before: the last undo memory before the word ran."""
        if word not in CHECKED_AT_WORD or "_steps" not in self.__dict__:
            return
        if not any(s.phase == PHASES["draw"] for s in self._steps):
            return
        import contextlib
        import copy
        import dataclasses
        import warnings

        from ._errors import _NOTED

        def fresh(kwargs):  # a step's own memory (a fit said once: said={}) stays as it was for the real drawing
            found = {}
            for key, value in kwargs.items():
                try:
                    found[key] = copy.deepcopy(value) if isinstance(value, (dict, list, set)) else value
                except Exception:  # noqa: BLE001 - something that cannot be copied is only read
                    found[key] = value
            return found

        trial = object.__new__(type(self))  # the same chart, drawn on its own: nothing of it is kept
        trial.__dict__.update(self.__dict__)
        trial.__dict__.update(_steps=[dataclasses.replace(s, kwargs=fresh(s.kwargs)) for s in self._steps],
                              _settings=copy.deepcopy(self._settings), _cache=None, _history=[])
        noted = set(_NOTED)  # the notes said once a session are still to be said when the chart is drawn
        try:
            with contextlib.redirect_stdout(io.StringIO()), warnings.catch_warnings():
                warnings.simplefilter("ignore")
                trial._render()
        except SimplydataError as exc:
            said = exc.args[0] if exc.args and isinstance(exc.args[0], str) else ""
            # only this word's own mistake; "none yet": the layer it needs may still come with a later word
            if not said.startswith(f".{word}(") or "none yet" in said.split("\n")[0]:
                return
            history = self.__dict__.get("_history") or []
            if history and history[-1] is not before:
                _, _, steps, settings = history.pop()
                self._steps = list(steps)
                self._settings = settings
            raise
        except Exception:  # noqa: BLE001 - any other trouble is told when the chart is drawn, as before
            return
        finally:
            _NOTED.clear()
            _NOTED.update(noted)

    def _add(self, name: str, phase: str, func: Callable, scope: str = "axes", **kwargs):
        projection = self._settings.get("projection")
        if self._flat_only(name, kwargs, projection):  # stop at the word, not at save() (chain sweep, cause 8)
            raise _flat_only_error(self._flat_only(name, kwargs, projection), projection)
        if name in NEEDS_LAYER or (PHASES[phase] == PHASES["draw"] and _layer_kinds(name) is not None):
            self._layer_check(Step(name, PHASES[phase], func, kwargs, scope, len(self._steps)))
        if PHASES[phase] == PHASES["draw"] and scope == "axes":
            self._pie_alone_check(name, kwargs)
        self._own_places_check(name, phase, kwargs, scope)
        self._remember_for_undo(self._public_name(name))
        self._steps.append(Step(name, PHASES[phase], func, kwargs, scope, len(self._steps)))
        self._cache = None
        return self

    def _pie_alone_check(self, name: str, kwargs: dict) -> None:
        """A pie has no x and y axes, so it cannot share a chart with a drawing on x and y axes, or with a second
        pie: they are drawn over each other (and with a log scale matplotlib ran out of memory). Stop at the word
        with the working chain (chains check 2026-12-05: draw_dots + draw_pie + use_log_scale_y)."""
        drawn = [s.name for s in self._steps if s.phase == PHASES["draw"] and s.scope == "axes"]
        if "pie" not in drawn + [name] or not drawn:
            return
        others = [d for d in drawn + [name] if d != "pie"]
        pie = kwargs if name == "pie" else next(s.kwargs for s in self._steps if s.name == "pie")
        if others:
            listed = ", ".join(f".{self._public_name(o)}()" for o in dict.fromkeys(others))
            verb = "draws" if len(set(others)) == 1 else "draw"
            clash = f"it cannot share one chart with {listed}, which {verb} on x and y axes"
        else:
            clash = "a second .draw_pie() on the same chart would be drawn over the first"
        given = ", ".join(f'{k}="{pie[k]}"' if isinstance(pie[k], str) else f"{k}={pie[k]!r}"
                          for k in ("labels", "values") if pie.get(k) is not None)
        raise SimplydataError(
            f".draw_pie() draws a circle of slices with no x or y axis, so {clash}.\n"
            "Draw the pie on a chart of its own, and put the two charts side by side to show them together:\n"
            f"    pie = sdata.chart(table).draw_pie({given})\n"
            "    sdata.put_side_by_side(chart, pie)")

    def _own_places_check(self, name: str, phase: str, kwargs: dict, scope: str) -> None:
        """Share tiles and shared circles are not placed by the numbers of a column, so another drawing on the same
        chart lands on them at places that mean nothing, and a log scale leaves tiles out or gives an empty page,
        both in silence (chain sweep 2026-12-22). Stop at the word, in either order, as a pie does."""
        steps = [(s.name, s.kwargs) for s in self._steps if s.phase == PHASES["draw"] and s.scope == "axes"]
        scales = [s.name for s in self._steps]
        if PHASES[phase] == PHASES["draw"] and scope == "axes":
            steps.append((name, kwargs))
        else:
            scales.append(name)
        own = next(((n, k) for n, k in steps if n in OWN_PLACES), None)
        if own is None:
            return
        word, given = own
        what = f".{word}() draws {OWN_PLACES[word]}, not by the numbers of a column"
        scale = next((n for n in scales if n in ("log_scale_x", "log_scale_y", "scale_x", "scale_y")), None)
        if scale is not None:
            scale = f"use_{scale}"
            raise SimplydataError(
                f"{what}, so .{scale}() cannot share one chart with it.\n"
                f"Leave out .{scale}() here, and draw the numbers on that scale on a chart of their own:\n"
                "    other = sdata.chart(table)\n"
                f"    other.draw_dots(...).{scale}(...)")
        if len(steps) == 1:
            return
        others = list(dict.fromkeys(f".{self._public_name(n)}()" for n, _ in steps if n != word))
        clash = (f"it cannot share one chart with {', '.join(others)}" if others
                 else f"a second .{word}() on the same chart would be drawn over the first")
        call = ", ".join(f'{k}="{given[k]}"' for k in ("x", "column", "colour") if isinstance(given.get(k), str))
        raise SimplydataError(
            f"{what}, so {clash}.\nDraw it on a chart of its own, and put the two charts side by side to show them "
            "together:\n"
            f"    other = sdata.chart(table).{word}({call})\n"
            "    sdata.put_side_by_side(chart, other)")

    def _replace(self, name: str, phase: str, func: Callable, scope: str = "axes", **kwargs):
        """Like _add, but a step with this name replaces an earlier one (e.g. write_title_on_top)."""
        projection = self._settings.get("projection")
        if self._flat_only(name, kwargs, projection):  # checked before the earlier step goes (as in _add)
            raise _flat_only_error(self._flat_only(name, kwargs, projection), projection)
        self._remember_for_undo(self._public_name(name))
        self._steps = [s for s in self._steps if s.name != name]
        return self._add(name, phase, func, scope, **kwargs)

    def _set(self, **settings):
        projection = settings.get("projection")
        if projection in FLAT_ONLY:  # a 3D or round chart after a word that only works on flat charts
            for step in self._steps:
                word = self._flat_only(step.name, step.kwargs, projection)
                if word:
                    from ._cite import outermost_word

                    raise _flat_only_error(word, projection, outermost_word())
        words = [_SETTING_WORDS[k] for k in settings if k in _SETTING_WORDS]
        self._remember_for_undo(words[0] if words else "a setting")
        self._settings.update(settings)
        self._cache = None
        return self

    @staticmethod
    def _check_choice(step: str, option: str, value, choices):
        if value not in choices:
            raise choice_error(step, option, value, list(choices))

    # ------------------------------------------------------------------ drawing
    def _run(self, steps, ctx: Context):
        for step in sorted(steps, key=lambda s: (s.phase, s.order)):
            before = _drawn_artists(ctx)
            try:
                kwargs = dict(step.kwargs)
                move = kwargs.pop("move_layer_by", None)  # families for 100 %, batches 1-2: seaborn so.Shift
                step.func(ctx, **kwargs)
                if move:
                    _move_new_artists(ctx, before, move)
                _tag_new_artists(ctx, before, step)
            except SimplydataError as exc:
                if exc.args and isinstance(exc.args[0], str):  # the words as they are written now
                    exc.args = (public_words(exc.args[0]), *exc.args[1:])
                raise
            except Exception as exc:  # turn library errors into a plain message
                no_rows = self._crash_stop(self._public_name(step.name), exc)
                if no_rows is not None:
                    raise SimplydataError(no_rows) from None
                raise SimplydataError(
                    f"Something went wrong while drawing .{self._public_name(step.name)}():\n{exc}"
                ) from exc

    def _draw_panel(self, fig, ax, data=None, panel_title=None, axes=None) -> Context:
        """Draw all panel steps on one set of axes. Used by layouts as well."""
        ctx = Context(
            fig=fig,
            ax=ax,
            data=self._data if data is None else data,
            settings=self._settings,
            axes=axes if axes is not None else [ax],
            panel_title=panel_title,
        )
        ctx.store["whole_table"] = self._data  # a panel shows part of it (draw_one_chart_for_each_group_in, animate)
        self._run([s for s in self._steps if s.scope == "axes"], ctx)
        for check in ctx.store.pop("after_panel", []):  # checks that need the panel's final ranges (draw_line_at_y)
            check()
        if panel_title is not None and not ax.get_title():
            ax.set_title(str(panel_title))
        self._hidden_names(ctx)
        return ctx

    @staticmethod
    def _hidden_names(ctx):
        """matplotlib leaves a name that starts with _ out of a legend: say which groups that are."""
        legend = ctx.ax.get_legend()
        name = legend.get_title().get_text() if legend is not None else ""
        if ctx.data is None or name not in ctx.data.columns:
            return
        shown = {t.get_text() for t in legend.get_texts()}
        hidden = [str(v) for v in ctx.data[name].dropna().unique() if str(v).startswith("_") and str(v) not in shown]
        if hidden:
            line = (f"Note: {_quoted(hidden)} {'is' if len(hidden) == 1 else 'are'} drawn but not in the legend: "
                    "matplotlib leaves names that start with _ out.")
            chart_note(line, lambda _count, line=line: line)

    def _draw_figure_steps(self, fig, axes, last_ctx: Context | None = None):
        ctx = Context(
            fig=fig,
            ax=axes[0],
            data=self._data,
            settings=self._settings,
            axes=list(axes),
            last=last_ctx.last if last_ctx else None,
            store=last_ctx.store if last_ctx else {},
        )
        self._run([s for s in self._steps if s.scope == "figure"], ctx)

    def _left_out_rows(self):
        """One note per chart type for the rows it leaves out because of empty cells.

        Counted on the whole table (not on each panel or frame). The columns that split the
        chart into panels or frames count too: a row with no group is in no panel.
        """
        data = self._data
        if data is None or len(data.columns) == 0:
            return
        if len(data) == 0:
            chart_note("no rows", lambda _count: "Note: the table has no rows, so this chart is empty.")
        split = self._settings.get("split") or {}
        animate = self._settings.get("animate") or {}
        splitting = [c for c in (split.get("by"), split.get("row"), split.get("column"), animate.get("over"))
                     if isinstance(c, str)]
        for step in self._steps:
            if step.phase != PHASES["draw"] or step.name in SHOWS_EMPTY_CELLS:
                continue
            used = [v for k, v in step.kwargs.items() if k in COLUMN_OPTIONS and isinstance(v, str)
                    and not (k == "value" and step.name in VALUE_IS_NOT_A_COLUMN)]
            used += [c for k in COLUMN_LIST_OPTIONS for c in (step.kwargs.get(k) or ()) if isinstance(c, str)]
            if step.name == "bars" and step.kwargs.get("show") == "count":  # the rows are counted, whatever y holds
                used = [step.kwargs.get("x"), step.kwargs.get("colour")]
            used = list(dict.fromkeys(c for c in used + splitting if isinstance(c, str) and c in data.columns))
            if not used:
                continue
            rows_of = data
            if step.name in KIND_DRAWN and "row kind" in data.columns:
                # on combine_studies' result these words choose their rows by "row kind" (the combined rows and the
                # prediction interval are drawn without a weight or a standard error; the rows of the tests are
                # not results to draw): only a study with an empty cell is left out because of it
                rows_of = data[data["row kind"] == "study"]
            empty = rows_of[used].isna()
            broken = step.kwargs.get("empty_cells") == "break the line" and step.kwargs.get("y") in used
            if broken:  # draw_lines(empty_cells="break the line"): an empty y breaks the line there, not left out
                y = step.kwargs["y"]
                others = [c for c in used if c != y]
                at = int((empty[y] & ~empty[others].any(axis=1)).sum()) if others else int(empty[y].sum())
                if at:
                    rows = "1 row" if at == 1 else f"{at} rows"
                    line = f"Note: the line is broken where {_quoted([y])} is empty ({rows})."
                    chart_note(line, lambda _count, line=line: line)
                used = others
                if not used:
                    continue
                empty = rows_of[used].isna()
            if step.name in LEAVES_OUT_INFINITE:
                self._infinite_rows(rows_of[~empty.any(axis=1)], [c for c in used if c not in splitting])
            n = int(empty.any(axis=1).sum())
            if not n:
                continue
            names = [c for c in used if empty[c].any()]
            rows = "1 row" if n == 1 else f"{n} rows"
            line = f"Note: {rows} with empty {_quoted(names)} {'was' if n == 1 else 'were'} left out of this chart."
            chart_note(line, lambda _count, line=line: line)

    @staticmethod
    def _infinite_rows(rows, columns):
        """The same note for infinite values, which no axis can show."""
        import numpy as np

        numbers = rows[columns].select_dtypes("number")
        infinite = pd.DataFrame({c: np.isinf(numbers[c].to_numpy(dtype=float, na_value=np.nan)) for c in numbers})
        n = int(infinite.any(axis=1).sum())
        if n:
            names = [c for c in infinite if infinite[c].any()]
            line = (f"Note: {'1 row' if n == 1 else f'{n} rows'} with an infinite value in {_quoted(names)} "
                    f"{'was' if n == 1 else 'were'} left out of this chart.")
            chart_note(line, lambda _count, line=line: line)

    def _render(self) -> Figure:
        if self._cache is not None:
            return self._cache
        with chart_notes(), _plain_library_warnings():  # the library's warnings while drawing, said plainly
            self._left_out_rows()
            if not self._settings.get("one_letter_colours"):
                return self._render_now()
            # use_style(one_letter_colours=): "b", "g" ... as seaborn's colours, on this chart only
            kept = self._settings
            self._settings = _style.letters_as_codes(kept)
            try:
                return self._render_now()
            finally:
                self._settings = kept

    def _render_now(self) -> Figure:
        s = self._settings
        with _style.context(s):
            fig = Figure(figsize=(s["width"], s["height"]), layout="constrained")
            split = s["split"]
            if s.get("y_break"):  # chart.break_between_y(...) (charts phase, batch 3)
                from .words.extra_charts import render_broken

                if split or s["projection"] is not None:
                    raise SimplydataError(".break_between_y() works on a flat chart with one panel, not on round or "
                                          "3D charts or charts split into panels.")
                axes, ctx = render_broken(self, fig)
                self._draw_figure_steps(fig, axes, ctx)
            elif not split:
                ax = fig.add_subplot(projection=s["projection"])
                ctx = self._draw_panel(fig, ax)
                self._draw_figure_steps(fig, [ax], ctx)
            else:
                axes, ctx = self._render_split(fig, split)
                self._draw_figure_steps(fig, axes, ctx)
            _tidy_dates(fig)
            from .words.mpl_gaps import page_border

            page_border(fig, s)  # draw_border_round_page (matplotlib gaps, batch 3)
            from .words.text import say_notes_out_of_sight

            say_notes_out_of_sight(fig)
        self._cache = fig
        return fig

    def _panel_groups(self, column, words="appearance"):
        """A column's groups in panel order: order_x / category / calendar order (see group_values)."""
        from .words.charts import group_values  # the chart words build on this module

        return group_values(self, column, words)

    def _render_split(self, fig, split):
        axes, ctx = self._render_split_panels(fig, split)
        # the small charts' axis names and titles line up across the rows and columns, whatever the width of their
        # tick numbers (matplotlib Figure.align_labels and align_titles; matplotlib gaps J9: always, as constrained
        # layout is)
        if split.get("gap") is not None:  # gap=20 (matplotlib gaps J10)
            from .words.layout import use_gap

            use_gap(fig, split["gap"])
        flat = [ax for ax in axes if ax.get_visible() and ax.name != "3d"]
        if flat:
            fig.align_labels(flat)
            fig.align_titles(flat)
        if split.get("one_legend") and not any(s.name == "legend" for s in self._steps):
            # with_one_legend=True; a legend word (put_legend_at_top, hide_legend ...) already decides it
            from .words.layout import one_legend_for_panels

            one_legend_for_panels(fig, axes, self._settings, self._data)
        if split.get("one_colour_bar"):  # with_one_colour_bar= (matplotlib gallery batch 1)
            from .words.layout import one_colour_bar_for_panels

            bars = one_colour_bar_for_panels(fig, axes, split["one_colour_bar"])
            if ctx is not None:
                ctx.store["colour_bar"] = bars[0] if len(bars) == 1 else bars
        return axes, ctx

    def _share_z(self, split, axes):
        """same_z= (matplotlib gaps, batch 3): the small 3D charts share their height, as same_x and same_y share x
        and y (matplotlib Axes3D.sharez); same_z=False on a flat chart has nothing to do, so it stops."""
        same_z = split.get("same_z", True)
        if self._settings["projection"] != "3d":
            if not same_z:
                raise SimplydataError("same_z=False lets each small 3D chart choose its own height range, but these "
                                      "charts are flat (no z). Leave out same_z=, or use same_y=False.")
            return
        if same_z:
            for ax in axes[1:]:
                ax.sharez(axes[0])

    def _render_split_panels(self, fig, split):
        from .words._helpers import WHOLE_TABLE, WholeTable

        data = self._data
        whole = WholeTable(data, self._settings)  # every small chart: the groups and colours of the whole table

        def part(mask):
            rows = data[mask]
            rows.attrs[WHOLE_TABLE] = whole
            return rows

        row, column, by = split.get("row"), split.get("column"), split.get("by")
        share = dict(sharex=split.get("same_x", True), sharey=split.get("same_y", True))
        ctx = None
        if by is not None:
            groups = self._panel_groups(by)
            if not groups and not len(data):
                raise SimplydataError(self._crash_stop("draw_one_chart_for_each_group_in"))
            ncols = split.get("columns") or min(len(groups), 3)
            nrows = math.ceil(len(groups) / ncols)
            grid = fig.subplots(nrows, ncols, squeeze=False, subplot_kw={"projection": self._settings["projection"]}, **share)
            flat = list(grid.flat)
            self._share_z(split, flat)
            for ax, g in zip(flat, groups):
                ctx = self._draw_panel(fig, ax, part(data[by] == g), panel_title=f"{by} = {g}", axes=flat)
            for ax in flat[len(groups):]:
                ax.set_visible(False)
            return flat[: len(groups)], ctx
        rows = self._panel_groups(row) if row else [None]
        cols = self._panel_groups(column) if column else [None]
        grid = fig.subplots(len(rows), len(cols), squeeze=False, subplot_kw={"projection": self._settings["projection"]}, **share)
        self._share_z(split, list(grid.flat))
        for i, r in enumerate(rows):
            for j, c in enumerate(cols):
                mask = pd.Series(True, index=data.index)
                parts = []
                if row:
                    mask &= data[row] == r
                    parts.append(f"{row} = {r}")
                if column:
                    mask &= data[column] == c
                    parts.append(f"{column} = {c}")
                ctx = self._draw_panel(fig, grid[i][j], part(mask), panel_title=", ".join(parts), axes=list(grid.flat))
        return list(grid.flat), ctx

    # ------------------------------------------------------------------ output
    @friendly
    def save(self, file_name, quality: str = "normal", resolution=None, dpi=None, see_through=False,
             with_more_pages=None, marks_as_picture=False):
        """Save the chart. chart.save("marks.png") or chart.save("marks.tif", resolution=600)

        The end of the file name decides the format: "marks.png", "marks.pdf", "marks.svg", "marks.eps", or
        "growth.gif" or "growth.mp4" (a video, with the ffmpeg program) for a moving chart (chart.animate), or
        "marks.html" for a web page in which you can point at marks, zoom and click the legend (it needs
        simplydata[web] and works with no internet; the numbers are the picture's own).
        resolution= is the sharpness in dots per inch (dpi); normally 300.
        see_through=True saves the page with no background (the marks keep their colours), for a logo or a slide
        of another colour. Text in a .pdf, .svg or .eps file stays real text that editors and journals can read.
        with_more_pages=[b, c] saves one .pdf file with this chart on the first page and charts b and c on the
        next pages, one chart (or page of charts) on each: a.save("report.pdf", with_more_pages=[b, c]).
        marks_as_picture=True keeps a .pdf, .svg or .eps file small when it holds many dots or lines: the marks are
        stored as a picture at the resolution, while the text and axes stay as text and lines (matplotlib
        Artist.set_rasterized): chart.save("cloud.pdf", marks_as_picture=True), on every page with with_more_pages=.
        """
        self._check_choice("save", "quality", quality, ("normal", "high"))
        if not isinstance(see_through, bool):
            raise SimplydataError(f".save() needs see_through=True or see_through=False, not {see_through!r}.")
        if not isinstance(marks_as_picture, bool):
            raise SimplydataError(f".save() needs marks_as_picture=True or marks_as_picture=False, not "
                                  f"{marks_as_picture!r}.")
        if not isinstance(file_name, (str, Path)):
            raise SimplydataError(f'.save() needs the file name in quotes, with its type at the end (you gave '
                                  f'{file_name!r}).\nFor example:  chart.save("marks.png")')
        path = Path(file_name)
        fmt = path.suffix.lower().lstrip(".")
        if not fmt:
            raise SimplydataError(
                f'Add a file type to the name, for example "{path.name}.png" or "{path.name}.pdf".'
            )
        if fmt not in SAVE_FORMATS + WEB_FORMATS:
            raise choice_error("save", "file type", fmt, SAVE_FORMATS + WEB_FORMATS)
        if path.parent and not path.parent.exists():
            raise SimplydataFileNotFoundError(f'The folder "{path.parent}" does not exist. Create it first.')
        if with_more_pages is not None:  # matplotlib gallery batch 3: one PDF with several pages
            more = self._more_pages(with_more_pages, fmt)
            if self.__dict__.get("_settings", {}).get("animate"):
                raise SimplydataError("Page 1 is an animation, which a .pdf page cannot hold; save it as .gif.")
            resolution = self._save_resolution(fmt, quality, resolution, dpi)
            return self._save_pages(path, [self] + more, resolution, see_through, marks_as_picture)
        if fmt in WEB_FORMATS:  # a web page (charts phase, batch 3)
            from ._web import need_plotly, save_page

            if resolution is not None or dpi is not None or quality != "normal":
                raise SimplydataError("A web page (.html) has no resolution: it is drawn sharp at any size. Leave "
                                      "out resolution=, dpi= and quality=, or save a picture (.png, .tif) instead.")
            need_plotly()
            return save_page(self, path, see_through=see_through)
        from ._web import picture_note

        picture_note(self)
        resolution = self._save_resolution(fmt, quality, resolution, dpi)
        if fmt == "eps" and self._draws_see_through():
            print("Note: an .eps file cannot hold see-through colours, so the see-through parts of this chart "
                  "(bands, shading, marks drawn with transparency=) are saved solid. Save as .pdf or .svg to keep "
                  "them see-through.")
        s = self._settings
        self._see_through = see_through
        self._marks_as_picture = marks_as_picture
        if marks_as_picture and fmt not in ("pdf", "svg", "eps"):
            print(f"Note: marks_as_picture=True keeps .pdf, .svg and .eps files small; a .{fmt} file is a picture "
                  "already, so it is saved as usual.")
        if not s.get("size_set"):
            return self._save_now(path, fmt, resolution)
        # chart.set_size() was used: the file is exactly that size (no trimming of the edges)
        before = (s["width"], s["height"])
        if s.get("pixels"):
            s["width"], s["height"] = s["pixels"][0] / resolution, s["pixels"][1] / resolution
            self._cache = None
        self._check_pixels(resolution)
        try:
            return self._save_now(path, fmt, resolution, exact=True)
        finally:
            if s.get("pixels"):
                s["width"], s["height"] = before
                self._cache = None

    def _more_pages(self, more, fmt):
        """with_more_pages=: a list of charts (or pages of charts) for the next pages of a .pdf file."""
        example = 'a.save("report.pdf", with_more_pages=[b, c])'
        if fmt != "pdf":
            raise SimplydataError(f"with_more_pages= saves one .pdf file with several pages; a .{fmt} file holds one "
                                  f"picture. Save as .pdf, for example {example}.")
        if isinstance(more, BaseChart):
            more = [more]
        if isinstance(more, (str, bytes)) or not hasattr(more, "__iter__"):
            raise SimplydataError(f"with_more_pages= needs a list of charts, for example {example}, not {more!r}.")
        more = list(more)
        if not more:
            raise SimplydataError(f"with_more_pages= needs at least one chart, for example {example}.")
        for number, chart in enumerate(more, start=2):
            if not isinstance(chart, BaseChart):
                raise SimplydataError(f"with_more_pages= needs charts made with sdata.chart(...) (or pages of charts), "
                                      f"but page {number} would be {type(chart).__name__}.")
            if chart.__dict__.get("_settings", {}).get("animate"):
                raise SimplydataError(f"Page {number} is an animation, which a .pdf page cannot hold; save it as .gif.")
        return more

    def _save_pages(self, path, charts, resolution, see_through=False, marks_as_picture=False):
        """One .pdf file, one chart on each page (matplotlib backend_pdf.PdfPages, savefig once for each figure, as
        the gallery's "Multipage PDF"); each chart keeps its own look and size. marks_as_picture=True: the marks of
        every page stored as a picture, as chart.save() does for one page."""
        from matplotlib.backends.backend_pdf import PdfPages

        from ._web import picture_note

        for chart in charts:
            picture_note(chart)
        for chart in charts:  # each page as big as chart.save() would make it, before anything is written
            with chart._size_in_pixels(resolution):
                chart._check_pixels(resolution)
        with PdfPages(path) as pdf:
            for chart in charts:
                # chart.set_size(unit="pixels"): the page is that many pixels at this resolution, as chart.save() does
                with chart._size_in_pixels(resolution):
                    fig = chart._render()
                    if marks_as_picture:
                        from .words.mpl_gaps import marks_as_picture as store_as_picture

                        store_as_picture(fig)
                        object.__setattr__(chart, "_cache", None)  # the next save draws the marks as lines again
                    extra = {"transparent": True} if see_through else {}
                    if chart._settings.get("size_set"):
                        extra["bbox_inches"] = fig.bbox_inches
                    with _style.context(chart._settings):
                        fig.savefig(pdf, format="pdf", dpi=resolution, **extra)
        return self

    @contextmanager
    def _size_in_pixels(self, resolution):
        """While saving at this resolution: a size set in pixels (chart.set_size(unit="pixels")) as inches."""
        s = self._settings
        if not (s.get("size_set") and s.get("pixels")):
            yield
            return
        before = (s["width"], s["height"])
        s["width"], s["height"] = s["pixels"][0] / resolution, s["pixels"][1] / resolution
        self._cache = None
        try:
            yield
        finally:
            s["width"], s["height"] = before
            self._cache = None

    def _save_resolution(self, fmt, quality, resolution, dpi):
        if dpi is not None:
            if resolution is not None:
                raise SimplydataError(".save() needs resolution= or dpi= (they mean the same), not both.")
            resolution = dpi
        if resolution is None:
            return 100 if fmt in ("gif", "mp4") else (600 if quality == "high" else 300)
        if quality != "normal":
            raise SimplydataError('.save() needs quality="high" or resolution=, not both. '
                                  'quality="high" is the same as resolution=600.')
        resolution = check_number(resolution, "resolution", "save")
        if resolution < 10:
            raise SimplydataError(f".save() needs resolution= to be at least 10 dots per inch, not {resolution:g}. "
                                  "Pictures for papers usually need 300 or 600.")
        self._check_pixels(resolution)
        return resolution

    def _check_pixels(self, resolution):
        # a page of charts works out its own size unless charts.set_size() was used
        width, height = self._page_size() if hasattr(self, "_page_size") else (
            self._settings["width"], self._settings["height"])
        w, h = width * resolution, height * resolution
        if max(w, h) >= 2**16:
            raise SimplydataError(
                f"This picture would be {round(w):,} x {round(h):,} pixels, too big to save. "
                "Choose a smaller chart.set_size() or a lower resolution=."
            )

    def _draws_see_through(self) -> bool:
        """Whether anything drawn on the chart's panels is partly see-through (a band, shading, a mark drawn with
        transparency=): read from the drawn artists' colours and alpha (grid lines and words left out)."""
        import numpy as np

        from ._numbers_drawn import _all_axes

        def partly(colours) -> bool:
            try:
                array = np.asarray(colours, dtype=float).reshape(-1, 4)
            except (TypeError, ValueError):
                return False
            return bool(((array[:, 3] > 0) & (array[:, 3] < 1)).any())

        for ax in _all_axes(self._render()):
            for artist in list(ax.collections) + list(ax.patches) + list(ax.lines) + list(ax.images):
                if not artist.get_visible():
                    continue
                alpha = artist.get_alpha()
                if alpha is not None and 0 < np.min(alpha) < 1:
                    return True
                for getter in ("get_facecolor", "get_edgecolor", "get_color"):
                    if hasattr(artist, getter) and partly(getattr(artist, getter)()):
                        return True
        return False

    def _saved_pixels(self, resolution=300) -> tuple[int, int]:
        """The width and height in pixels of the picture chart.save("x.png") writes at this resolution: the same
        drawing written to memory (without set_size, matplotlib trims the page to what is drawn)."""
        import struct

        buffer = io.BytesIO()
        s = self._settings
        before = (s.get("width"), s.get("height"))
        if s.get("size_set") and s.get("pixels"):
            s["width"], s["height"] = s["pixels"][0] / resolution, s["pixels"][1] / resolution
            self._cache = None
        try:
            self._save_now(buffer, "png", resolution, exact=bool(s.get("size_set")))
        finally:
            if s.get("size_set") and s.get("pixels"):
                s["width"], s["height"] = before
                self._cache = None
        width, height = struct.unpack(">II", buffer.getvalue()[16:24])  # the PNG header
        return width, height

    def _save_now(self, path, fmt, resolution, exact=False):
        if fmt in ("gif", "mp4"):  # a moving chart (.mp4: matplotlib gaps, batch 2)
            return self._save_animation(path, resolution)
        fig = self._render()
        # .tif files are compressed without losing anything (LZW), as journals ask
        extra = {"pil_kwargs": {"compression": "tiff_lzw"}} if fmt in ("tif", "tiff") else {}
        if self.__dict__.get("_see_through"):
            extra["transparent"] = True  # chart.save(..., see_through=True): no page or panel background
            if self._settings.get("page_border"):  # draw_border_round_page: its line stays
                extra["edgecolor"] = fig.get_edgecolor()
        if exact:
            extra["bbox_inches"] = fig.bbox_inches  # the whole page, exactly the size asked for
        rasterized = self.__dict__.get("_marks_as_picture") and fmt in ("pdf", "svg", "eps")
        if rasterized:
            from .words.mpl_gaps import marks_as_picture

            marks_as_picture(fig)
            object.__setattr__(self, "_cache", None)  # the next save draws the marks as lines again
        with _style.context(self._settings), _plain_library_warnings():
            fig.savefig(path, dpi=resolution, format={"jpg": "jpeg", "tif": "tiff"}.get(fmt, fmt), **extra)
        return self

    def _save_animation(self, path, resolution=100):
        raise SimplydataError(f'To save a .{Path(path).suffix.lower().lstrip(".") or "gif"} file, first make an '
                              'animation with chart.animate(over="year").')

    @friendly
    def show(self: _Same) -> _Same:
        """Show the chart in a window. chart.show()

        In Jupyter, VS Code and Spyder charts appear by themselves.
        """
        import matplotlib.pyplot as plt

        from ._web import picture_note

        picture_note(self)
        self._cache = None
        fig = self._render()
        holder = plt.figure()
        manager = holder.canvas.manager
        manager.canvas.figure = fig
        fig.set_canvas(manager.canvas)
        plt.show()
        no_window = str(plt.get_backend()).lower() in _NO_WINDOW_BACKENDS
        if not no_window:  # shown now, so not a second time when .show() is the last line of a notebook cell
            from ._shown_once import _shell

            object.__setattr__(self, "_shown_in_cell", getattr(_shell(), "execution_count", None))
        # pyplot keeps every figure it opened until it is closed. A window that stays open after plt.show()
        # returns (interactive mode: notebooks with %matplotlib widget, IPython with a window backend) belongs to
        # the user, who closes it; otherwise plt.show() has finished with it (it blocked until the window was
        # closed, or the backend draws no window, as in scripts and tests), so it is closed here, and the next
        # show() or save() draws on a new figure
        if not plt.isinteractive() or no_window:
            plt.close(manager.num)  # by number: the window now shows the chart's figure, not the holder
            self._cache = None
        return self

    @friendly
    def get_numbers_drawn(self):
        """A table of the numbers the chart drew. chart.get_numbers_drawn()

        One row per drawn point, in layers: each line, group of dots, set of bars, band, set of
        stems or error bars is one layer. The columns:
          panel   the chart number, counting from 0 as in Python (0 unless the chart is split into several)
          layer   the layer number on that chart, from 0
          kind    "line", "dot", "bar", "band", "stem", "error bar", "segment", "rectangle",
                  "cell" (a heat map square), "slice" (a pie slice) or "shape"
          series  the name of the layer in the legend (empty when it has none)
          x, y    where the point is (dates on a date axis, group names on an axis of groups); for a
                  bar, x is its middle and y its height (sideways bars: x is the length, y the middle)
          low, high  the two ends of a bar, a band, a stem or an error bar
          value   the number in a heat map square, a pie slice's share of the whole, or the
                  number written at a marked point (the best cut-off of trade_off_curve)
        The numbers are read back from what matplotlib drew (nothing is worked out again), so they
        are exactly what you see: the points of a fitted curve, a forecast band, the survival steps.
        """
        from ._numbers_drawn import numbers_drawn, summary
        from .table.table import table

        frame = numbers_drawn(self._render())
        print(summary(frame))
        return table(frame)

    def _ipython_display_(self):
        """In Jupyter and IPython: the usual view, except right after .show() showed the chart (_shown_once.py)."""
        from ._shown_once import display_unless_just_shown

        display_unless_just_shown(self)

    def _repr_png_(self):
        """Lets Jupyter, VS Code and Spyder show the chart automatically."""
        fig = self._render()
        buf = io.BytesIO()
        with _style.context(self._settings), _plain_library_warnings():
            fig.savefig(buf, format="png", dpi=100)
        return buf.getvalue()

    def __repr__(self):
        kinds = [self._public_name(s.name) for s in self._steps if s.phase == PHASES["draw"]]
        what = ", ".join(kinds) if kinds else "empty"
        return f"<simplydata chart: {what}>"

    # ------------------------------------------------------------------ help
    @classmethod
    def _public_name(cls, step_name: str) -> str:
        """The word a step is written with: steps keep their short inner names (bars, title_top ...)."""
        new = cls._OLD_WORDS.get(step_name)
        return new if isinstance(new, str) and hasattr(cls, new) else step_name

    @classmethod
    def _word_names(cls) -> list[str]:
        return sorted(n for n in dir(cls) if not n.startswith("_") and callable(getattr(cls, n)))

    def __getattr__(self, name):
        if name.startswith("_"):
            raise AttributeError(name)
        if self._OLD_WORDS.get(name) in self._word_names():
            raise old_word_error(name, self._OLD_WORDS)
        raise other_name_error("chart", name, self._word_names()) or missing_word_error(name, self._word_names())

    def __setattr__(self, name, value):
        # chart.title = "x" would silently do nothing; tell the user what to write instead.
        if not name.startswith("_"):
            words = self._word_names()
            guesses = [w for w in words if w.startswith(name) or f"_{name}_" in w]
            # the word that names it soonest first: chart.title = ... is write_title_on_top, not write_small_title_...
            guesses = sorted(guesses, key=lambda w: 0 if w.startswith(name) else w.index(f"_{name}_") + 1)
            guesses = guesses or suggest(name, words)
            hint = f'chart.{guesses[0]}({value!r})' if guesses else "a step such as chart.write_title_on_top(\"...\")"
            raise SimplydataAttributeError(
                f"Steps are written with brackets, not with =.\nInstead of chart.{name} = ..., write {hint}"
            )
        object.__setattr__(self, name, value)
