"""Several charts together, small multiples, zoom boxes and animation.

How the hard tricks work underneath (users never see this):
* draw_one_chart_for_each_group_in  sets settings["split"]; BaseChart._render_split draws one panel per group.
* put_side_by_side,  a Page gives every chart its own matplotlib SubFigure, so each chart keeps
  put_one_above_other, its own title, labels and legend, and figure-wide steps of one chart
  grid             (labels, legends) cannot land on another chart.
* add_zoom_box       draws the chart's data steps again into an inset axes.
* animate        draws the chart once per value of a column and saves the frames as a GIF.
"""

from __future__ import annotations

from .._typing import _Same

import math
import numbers

import matplotlib
import pandas as pd
from matplotlib.figure import Figure
from matplotlib.gridspec import GridSpec
from matplotlib.layout_engine import ConstrainedLayoutEngine
from matplotlib.transforms import Bbox

from .. import _style
from .._core import PHASES, BaseChart, Context, chart_notes
from .._data import is_listlike
from .._errors import SimplydataError, column_error, friendly, old_option_error, option_error
from .look import LookWords
from .read_back import ReadBackWords
from .web_words import WebWords

# Inset positions inside the main plot: [left, bottom, width, height] as parts of the plot.
_ZOOM_PLACES = {
    "top right": [0.58, 0.56, 0.39, 0.4],
    "top left": [0.03, 0.56, 0.39, 0.4],
    "bottom right": [0.58, 0.05, 0.39, 0.4],
    "bottom left": [0.03, 0.05, 0.39, 0.4],
}
# Old place names (matplotlib's words): they stopped working in version 0.4.0 and stop with the new name.
_OLD_PLACES = {"upper right": "top right", "upper left": "top left",
               "lower right": "bottom right", "lower left": "bottom left"}
# Steps that must not be drawn again inside a zoom box.
_NOT_IN_ZOOM = {"zoom_box", "second_y", "third_y"}


def _draw_chart(chart, fig):
    """Draw every step of `chart` into `fig` (a Figure or a SubFigure). Returns the panels. A page inside a page
    (matplotlib gallery batch 4: Figure.subfigures inside a sub-figure) draws all its charts there."""
    if isinstance(chart, Page):
        return chart._draw_into(fig)
    split = chart._settings["split"]
    if not split:
        ax = fig.add_subplot(projection=chart._settings["projection"])
        axes, ctx = [ax], chart._draw_panel(fig, ax)
    else:
        axes, ctx = chart._render_split(fig, split)
    chart._draw_figure_steps(fig, axes, ctx)
    return axes


class _LinedUpLayout(ConstrainedLayoutEngine):
    """matplotlib's constrained layout, and then the charts that share an axis lined up: each chart is its own
    sub-figure, so constrained layout gives each its own room for its numbers (matplotlib subplots(sharex=True) has one
    grid, where they line up by themselves). lined_up holds ("x" or "y", the panels of one column or row)."""

    def __init__(self):
        super().__init__()
        self.lined_up = []

    def execute(self, fig):
        super().execute(fig)
        for which, panels in self.lined_up:
            boxes = [ax.get_position(original=True).transformed(ax.figure.transSubfigure) for ax in panels]
            low = max(box.x0 if which == "x" else box.y0 for box in boxes)
            high = min(box.x1 if which == "x" else box.y1 for box in boxes)
            if not low < high:  # no room left in common: each chart stays as constrained layout put it
                continue
            for ax, box in zip(panels, boxes):
                ends = (low, box.y0, high, box.y1) if which == "x" else (box.x0, low, box.x1, high)
                ax._set_position(Bbox.from_extents(*ends).transformed(ax.figure.transSubfigure.inverted()),
                                 which="original")  # as constrained layout sets it, so the next drawing starts afresh


def _check_bool(step, name, value):
    if not isinstance(value, bool):
        raise SimplydataError(f".{step}() needs {name}=True or {name}=False, not {value!r}.")


# ---------------------------------------------------------------- one colour bar (matplotlib gallery batch 1)
ONE_COLOUR_BAR_SPLITS = ("each row", "each column")


def check_one_colour_bar(step, value):
    """with_one_colour_bar=: True (one bar for every chart), "each row", "each column", or False."""
    if value is False or value is None:
        return False
    if value is True:
        return True
    if isinstance(value, str) and " ".join(value.strip().lower().split()) in ONE_COLOUR_BAR_SPLITS:
        return " ".join(value.strip().lower().split())
    raise SimplydataError(f'with_one_colour_bar= in {step}() should be True, False, "each row" or "each column", '
                          f"not {value!r}.")


def colour_bars_in(fig) -> list:
    """Every colour bar drawn on a figure or a page, in the order of the panels."""
    from .._numbers_drawn import _all_axes

    return [ax._colorbar for ax in _all_axes(fig) if getattr(ax, "_colorbar", None) is not None]


def share_one_scale(bars, step):
    """Give every colour bar's map the same ends (the widest of them), so one colour means one number on every chart.
    The norms are changed in place, so everything that takes its colours from them when the figure is drawn (cells,
    pictures, bands) follows. Charts with other colour scales, other steps, another log_from= or stretch=, or colours
    fixed when they were drawn (light_from=) cannot share one bar: it stops and says so."""
    import numpy as np
    from matplotlib import colors as mcolors

    if not bars:
        raise SimplydataError(f"{step}(with_one_colour_bar=...) found no colour bar to share: it is for charts with a "
                              "colour scale, such as draw_heatmap() or draw_contour().")
    for bar in bars:
        centred = getattr(bar.mappable, "simplydata_centred_map", None)
        if centred is not None:  # a heat map centred on 0 by seaborn: its map was cut to its own range, so the
            bar.mappable.set_cmap(matplotlib.colormaps[centred])  # whole map goes back, centred on 0 for all
            bar.mappable.norm.simplydata_middle = 0.0
    maps = list(dict.fromkeys(b.mappable.cmap.name for b in bars))
    norms = [b.mappable.norm for b in bars]
    kinds = list(dict.fromkeys(type(n).__name__ for n in norms))
    if len(maps) > 1 or len(kinds) > 1:
        used = " and ".join(maps if len(maps) > 1 else kinds)
        raise SimplydataError(f"{step}(with_one_colour_bar=...) needs the same colour scale on every chart, but the "
                              f"charts use {used}.\nGive every chart the same chart.use_colour_scale(...), or leave "
                              "out with_one_colour_bar=.")
    if any(getattr(b.mappable, "simplydata_lit", False) for b in bars):
        raise SimplydataError(f"{step}(with_one_colour_bar=...) cannot share one colour bar with a chart lit by "
                              "light_from=: its colours were mixed with light and shadow when it was drawn, so they "
                              "cannot follow a shared scale.\nLeave out light_from=, or leave out with_one_colour_bar= "
                              "and give each chart its own bar.")
    if isinstance(norms[0], mcolors.SymLogNorm):  # log_scale="both signs": the log must start at the same number
        starts = list(dict.fromkeys(float(n.linthresh) for n in norms))
        if len(starts) > 1:
            shown = " and ".join(f"{s:g}" for s in starts[:3])
            raise SimplydataError(f'{step}(with_one_colour_bar=...) needs the same log_scale="both signs" scale on '
                                  f"every chart, but the log starts at {shown} (chosen from each chart's own numbers when "
                                  "log_from= is not given), so one colour would mean other numbers on each chart.\n"
                                  'Give every chart the same chart.use_colour_scale(log_scale="both signs", log_from=...).')
    if isinstance(norms[0], mcolors.PowerNorm):  # stretch=: the same power on every chart
        powers = list(dict.fromkeys(float(n.gamma) for n in norms))
        if len(powers) > 1:
            shown = " and ".join(f"{p:g}" for p in powers[:3])
            raise SimplydataError(f"{step}(with_one_colour_bar=...) needs the same stretch= on every chart, but the "
                                  f"charts use the powers {shown}, so one colour would mean other numbers on each "
                                  "chart.\nGive every chart the same chart.use_colour_scale(stretch=...).")
    if isinstance(norms[0], mcolors.BoundaryNorm):
        if any(not np.array_equal(n.boundaries, norms[0].boundaries) for n in norms):
            raise SimplydataError(f"{step}(with_one_colour_bar=...) needs the same steps on every chart. Give each "
                                  "chart the same use_colour_scale(steps=[...]).")
        return
    low, high = min(float(n.vmin) for n in norms), max(float(n.vmax) for n in norms)
    middles = {getattr(n, "simplydata_middle", None) for n in norms}
    middle = middles.pop() if len(middles) == 1 else None
    if middle is None and all(np.isclose(float(n.vmin), -float(n.vmax)) for n in norms):
        middle = 0.0  # every chart was centred on 0 (seaborn's center=0 for numbers on both sides): keep it so
    if middle is not None and not isinstance(norms[0], mcolors.TwoSlopeNorm):
        half = max(high - middle, middle - low)
        low, high = middle - half, middle + half
    for norm in norms:
        norm.vmin, norm.vmax = low, high


def _bar_label(bar):
    return bar.ax.get_ylabel() if bar.orientation == "vertical" else bar.ax.get_xlabel()


def _joined_extend(bars):
    below = any(b.extend in ("min", "both") for b in bars)
    above = any(b.extend in ("max", "both") for b in bars)
    return "both" if below and above else "min" if below else "max" if above else "neither"


def one_colour_bar_for_panels(fig, axes, how, step="draw_one_chart_for_each_group_in"):
    """with_one_colour_bar= on a chart split into panels: one shared bar beside all of them, or one for each row
    (beside it) or each column (under it) (matplotlib Figure.colorbar(ax=[the panels]))."""
    bars = [b for b in colour_bars_in(fig) if getattr(b, "simplydata_axes", None) in axes]
    if not bars:
        share_one_scale(bars, step)  # says that there is no colour bar to share
    groups = {"all": list(axes)} if how is True else {}
    if how in ONE_COLOUR_BAR_SPLITS:
        for ax in axes:
            spec = ax.get_subplotspec()
            where = spec.rowspan.start if how == "each row" else spec.colspan.start
            groups.setdefault(where, []).append(ax)
    made = []
    for group in groups.values():
        own = [b for b in bars if b.simplydata_axes in group]  # the charts of this row (or column, or all)
        if not own:
            continue
        share_one_scale(own, step)
        mappable, label, extend = own[0].mappable, _bar_label(own[0]), _joined_extend(own)
        for bar in own:
            bar.remove()
        kw = {"location": "bottom"} if how == "each column" else {}
        bar = fig.colorbar(mappable, ax=group, extend=extend, **kw)
        if label:
            bar.set_label(label)
        bar.simplydata_axes = group[0]
        made.append(bar)
    return made


# ---------------------------------------------------------------- zoom box
def _zoom_box(ctx, chart, x_between, y_between, where):
    ax = ctx.ax
    if ax.name != "rectilinear":
        raise SimplydataError(".add_zoom_box() works on flat charts with an x and a y axis, not on polar or 3D charts.")
    inset = ax.inset_axes(_ZOOM_PLACES[where])
    sub = Context(fig=ctx.fig, ax=inset, data=ctx.data, settings=ctx.settings, axes=[inset])
    again = [s for s in chart._steps
             if s.scope == "axes" and s.phase in (PHASES["draw"], PHASES["extra"], PHASES["axes"])
             and s.name not in _NOT_IN_ZOOM]
    chart._run(again, sub)
    if inset.get_legend() is not None:
        inset.get_legend().remove()
    inset.set_xlim(*x_between)
    inset.set_ylim(*y_between)
    inset.set_xlabel("")
    inset.set_ylabel("")
    inset.set_title("")
    inset.tick_params(labelsize="small")
    inset.set_facecolor(matplotlib.rcParams["axes.facecolor"])
    inset.set_zorder(5)  # above the main plot's lines and legend
    # a box wholly off the chart would be marked far outside it, and the saved picture would grow to thousands of
    # inches (MemoryError at save: chain sweep 2026-11-30, cause 9); say so at once instead
    (x0, x1), (y0, y1) = sorted(ax.get_xlim()), sorted(ax.get_ylim())
    try:  # in the axes' own numbers (dates become numbers as matplotlib draws them)
        xs = [float(ax.convert_xunits(v)) for v in x_between]
        ys = [float(ax.convert_yunits(v)) for v in y_between]
        off = min(xs) > x1 or max(xs) < x0 or min(ys) > y1 or max(ys) < y0
    except (TypeError, ValueError):
        off = False
    if off:
        raise SimplydataError(
            f".add_zoom_box(x_between={list(x_between)}, y_between={list(y_between)}) zooms in on a part that is not "
            f"on this chart: its x-axis runs from {x0:.4g} to {x1:.4g} and its y-axis from {y0:.4g} to {y1:.4g}.\n"
            "Choose x_between= and y_between= inside them.")
    ax.indicate_inset_zoom(inset, edgecolor=matplotlib.rcParams["axes.edgecolor"])


# ---------------------------------------------------------------- animation helpers
def _label_frame(fig, axes, over, value):
    text = f"{over}: {value}"
    sup = getattr(fig, "_suptitle", None)
    if len(axes) == 1:
        title = axes[0].get_title()
        axes[0].set_title(f"{title}  ({text})" if title else text)
    elif sup is not None and sup.get_visible() and sup.get_text():
        sup.set_text(f"{sup.get_text()}  ({text})")
    else:
        fig.suptitle(text, fontweight="bold")


class LayoutWords:
    # ------------------------------------------------------------ small multiples
    @friendly(renamed={"row": "down", "column": "across", "columns": "per_row"})
    def draw_one_chart_for_each_group_in(self: _Same, by=None, down=None, across=None, per_row=None, same_x=True,
                                         same_y=True, with_one_colour_bar=False, with_one_legend=False,
                                         gap=None, same_z=True) -> _Same:
        """One small chart for each group.
        chart = sdata.chart(sdata.get_example("marks"))
        chart.draw_dots(x="hours", y="marks")
        chart.draw_one_chart_for_each_group_in("class", per_row=3)

        per_row=3 puts 3 small charts in each row.
        down="class", across="subject" makes a table of charts: the classes go down (one
        row of charts each) and the subjects go across (one column of charts each).
        same_x=False / same_y=False lets each small chart choose its own axis range; on 3D charts same_z=False
        does the same for the height (normally the small 3D charts share it, matplotlib Axes3D.sharez).
        A colour group keeps one colour in every small chart, in the order of the whole table (as seaborn's
        small charts do), also when a small chart has only some of the groups.
        with_one_legend=True shows one legend for all the small charts, at the right of the page.
        with_one_colour_bar=True gives the small heatmaps (or contour maps ...) one colour scale and one colour bar
        beside them all, so one colour is one number in every chart; "each row" gives each row of charts its own
        bar, "each column" each column (under it).
        gap=20 leaves 20 points between the small charts (with their names and numbers), as on
        sdata.put_side_by_side (matplotlib's constrained layout pads).
        """
        gap = check_gap(".draw_one_chart_for_each_group_in", gap)
        one_bar = check_one_colour_bar(".draw_one_chart_for_each_group_in", with_one_colour_bar)
        _check_bool("draw_one_chart_for_each_group_in", "with_one_legend", with_one_legend)
        row, column, columns = down, across, per_row
        if by is None and row is None and column is None:
            raise SimplydataError(
                '.draw_one_chart_for_each_group_in() needs a column to split by, for example chart.draw_one_chart_for_each_group_in("class")\n'
                'or chart.draw_one_chart_for_each_group_in(down="class", across="subject").'
            )
        if by is not None and (row is not None or column is not None):
            raise SimplydataError(
                '.draw_one_chart_for_each_group_in() takes either one column (chart.draw_one_chart_for_each_group_in("class"))\n'
                'or down= and across= (chart.draw_one_chart_for_each_group_in(down="class", across="subject")), not both.'
            )
        if columns is not None:
            if by is None:
                raise SimplydataError(
                    'per_row= only works with one column, for example chart.draw_one_chart_for_each_group_in("class", per_row=3).')
            if isinstance(columns, bool) or not isinstance(columns, int) or columns < 1:
                raise SimplydataError(f"per_row= should be a whole number such as 2 or 3, not {columns!r}.")
        _check_bool("draw_one_chart_for_each_group_in", "same_x", same_x)
        _check_bool("draw_one_chart_for_each_group_in", "same_y", same_y)
        _check_bool("draw_one_chart_for_each_group_in", "same_z", same_z)
        data = self._data
        if data is None or len(data.columns) == 0:
            raise SimplydataError(
                '.draw_one_chart_for_each_group_in() needs a table, for example sdata.chart(sdata.get_example("marks")).draw_one_chart_for_each_group_in("class").')
        for name in (by, row, column):
            if name is not None and not isinstance(name, str):
                raise SimplydataError(f"draw_one_chart_for_each_group_in() takes one column name in quotes (you gave "
                                      f'{name!r}), for example chart.draw_one_chart_for_each_group_in("class").')
            if name is not None and name not in data.columns:
                raise column_error(name, data.columns)

        if by is not None:
            n = data[by].nunique(dropna=True)
            ncols = min(columns or min(n, 3), max(n, 1))
            nrows = math.ceil(n / ncols) if n else 1
        else:
            nrows = data[row].nunique(dropna=True) if row else 1
            ncols = data[column].nunique(dropna=True) if column else 1
        self._set(split=dict(by=by, row=row, column=column, columns=columns, same_x=same_x, same_y=same_y,
                             **({"one_colour_bar": one_bar} if one_bar else {}),
                             **({"one_legend": True} if with_one_legend else {}),
                             **({"gap": gap} if gap is not None else {}),
                             **({} if same_z else {"same_z": False})))
        if not self._settings.get("size_set"):  # about 4 x 3.3 inches for each small chart
            self._set(width=max(6.0, 4.0 * ncols + 1.0), height=max(4.5, 3.3 * nrows + 1.2))
        return self

    # ------------------------------------------------------------ zoom box
    @friendly
    def add_zoom_box(self: _Same, x_between=None, y_between=None, where="top right", **old) -> _Same:
        """A small box showing part of the chart close up.

        chart = sdata.chart(sdata.get_example("marks"))
        chart.draw_dots(x="hours", y="marks")
        chart.add_zoom_box(x_between=[2, 4], y_between=[40, 60])
        x_between= and y_between= are the part to show: [low, high] on each axis.
        where="top right" (default), "top left", "bottom right" or "bottom left".
        """
        example = "chart.add_zoom_box(x_between=[2, 4], y_between=[40, 60])"
        spans = {"x": x_between, "y": y_between}
        for key in old:  # x_from=, x_to=, y_from=, y_to= are the old way of writing the spans
            if key not in ("x_from", "x_to", "y_from", "y_to"):
                raise option_error("add_zoom_box", key, ["x_between", "y_between", "where"])
        for axis in "xy":
            low, high = old.get(f"{axis}_from"), old.get(f"{axis}_to")
            if low is None and high is None:
                continue
            raise old_option_error(f"{axis}_from= and {axis}_to=", f"{axis}_between=")
        if isinstance(where, str) and where.strip().lower() in _OLD_PLACES:
            raise old_option_error(f'where="{where}"', f'where="{_OLD_PLACES[where.strip().lower()]}"')
        self._check_choice("add_zoom_box", "where", where, list(_ZOOM_PLACES))
        for axis, span in spans.items():
            name = f"{axis}_between"
            if span is None:
                raise SimplydataError(f".add_zoom_box() needs {name}=[low, high].\nFor example {example}")
            if isinstance(span, (str, bytes)) or not is_listlike(span) or len(span) != 2:
                raise SimplydataError(f".add_zoom_box() needs two numbers in {name}=[low, high], not {span!r}.\n"
                                      f"For example {example}")
            for value in span:
                if isinstance(value, bool) or not isinstance(value, numbers.Real):
                    raise SimplydataError(f".add_zoom_box() needs numbers in {name}=, not {value!r}.\n"
                                          f"For example {example}")
            low, high = sorted(float(v) for v in span)
            if low == high:
                raise SimplydataError(f".add_zoom_box() needs two different numbers in {name}=.\nFor example {example}")
            spans[axis] = (low, high)
        return self._replace("zoom_box", "finish", _zoom_box, chart=self, x_between=spans["x"],
                             y_between=spans["y"], where=where)

    # ------------------------------------------------------------ animation
    @friendly(renamed={"keep": "build_up"})  # reflex names #4 (Manish 2026-12-02): keep= means "which ones stay"
    def animate(self: _Same, over, seconds_per_frame=0.8, build_up=False) -> _Same:
        """A moving chart with one picture for each value of a column.

        chart = sdata.chart(sdata.get_example("growth"))
        chart.draw_bars(x="country", y="population")
        chart.animate(over="year")
        chart.save("growth.gif")
        build_up=True builds the chart up: each picture also keeps the values before it (its old name keep= stopped
        working in version 0.4.0).
        chart.save("growth.mp4") saves a video instead (matplotlib FFMpegWriter; it needs the ffmpeg program, for
        example conda install ffmpeg), and chart.save("growth.html") a web page with a play button.
        """
        data = self._data
        if data is None or len(data.columns) == 0:
            raise SimplydataError('.animate() needs a table, for example sdata.chart(sdata.get_example("growth")).animate(over="year").')
        if is_listlike(over) or over not in data.columns:
            raise column_error(over, data.columns)
        if isinstance(seconds_per_frame, bool) or not isinstance(seconds_per_frame, numbers.Real) \
                or seconds_per_frame <= 0:
            raise SimplydataError(f"seconds_per_frame= should be a number bigger than 0, such as 0.8, not {seconds_per_frame!r}.")
        _check_bool("animate", "build_up", build_up)
        if data[over].nunique(dropna=True) < 2:
            raise SimplydataError(f'Column "{over}" has fewer than 2 different values, so there is nothing to animate.')
        return self._set(animate=dict(over=over, seconds=float(seconds_per_frame), keep=build_up))

    def _frames(self):
        anim = self._settings["animate"]
        data, over = self._data, anim["over"]
        values = self._panel_groups(over, words="sorted")  # calendar months, order_x ... else small to big
        for i, value in enumerate(values):
            shown = values[: i + 1] if anim["keep"] else [value]
            yield value, data[data[over].isin(shown)]

    def _fixed_limits(self):
        """Axis ranges of the chart with all the data, so frames do not jump about."""
        fig = Figure(figsize=(self._settings["width"], self._settings["height"]), layout="constrained")
        return [(ax.get_xlim(), ax.get_ylim()) for ax in _draw_chart(self, fig)]

    def _draw_frame(self, fig, value, table, limits):
        fig.clear()
        full = self._data
        self._data = table
        try:
            axes = _draw_chart(self, fig)
        finally:
            self._data = full
        for ax, (xlim, ylim) in zip(axes, limits):
            if ax.name == "rectilinear":
                ax.set_xlim(xlim)
                ax.set_ylim(ylim)
        _label_frame(fig, axes, self._settings["animate"]["over"], value)

    def _render(self):
        """An animated chart shown as a still picture (in Jupyter or as .png) shows its last frame."""
        if not self._settings.get("animate"):
            return super()._render()
        if self._cache is not None:
            return self._cache
        s = self._settings
        with chart_notes(), _style.context(s):
            self._left_out_rows()
            limits = self._fixed_limits()
            fig = Figure(figsize=(s["width"], s["height"]), layout="constrained")
            *_, (value, table) = self._frames()
            self._draw_frame(fig, value, table, limits)
        self._cache = fig
        return fig

    def _save_animation(self, path, resolution=100):
        if not self._settings.get("animate"):
            return super()._save_animation(path, resolution)
        from matplotlib.animation import PillowWriter

        s = self._settings
        seconds = s["animate"]["seconds"]
        if str(path).lower().endswith(".mp4"):  # a video (matplotlib gaps, batch 2; J11): matplotlib FFMpegWriter
            writer = _video_writer(1.0 / seconds)
        else:
            writer = PillowWriter(fps=1.0 / seconds)
        with chart_notes(), _style.context(s), matplotlib.rc_context({"savefig.bbox": None}):  # same size frames
            self._left_out_rows()
            limits = self._fixed_limits()
            fig = Figure(figsize=(s["width"], s["height"]), layout="constrained")
            with writer.saving(fig, str(path), dpi=resolution):
                for value, table in self._frames():
                    self._draw_frame(fig, value, table, limits)
                    writer.grab_frame()
        return self


def _video_writer(fps):
    """chart.save("growth.mp4"): matplotlib's FFMpegWriter, which needs the ffmpeg program (pip does not install
    it with matplotlib). Without it, the save stops with how to get it (J11)."""
    from matplotlib import animation

    if not animation.writers.is_available("ffmpeg"):
        raise SimplydataError("A .mp4 video is written by the ffmpeg program, which is not on this computer "
                              "(matplotlib uses it; pip does not install it). Install it with conda install ffmpeg "
                              "(or from ffmpeg.org), or save the moving chart as a .gif: chart.save(\"growth.gif\").")
    return animation.FFMpegWriter(fps=fps)


# ---------------------------------------------------------------- pages of several charts
class Page(ReadBackWords, WebWords, BaseChart):
    """Several charts on one page. Make one with sdata.put_side_by_side, sdata.put_one_above_other or sdata.put_in_rows_and_columns."""

    def __init__(self, charts, rows, columns, same_x=False, same_y=False, how="grid", letters=False, cells=None,
                 widths=None, heights=None, one_legend=False, one_colour_bar=False, no_gaps=False,
                 close_up_lines=False):
        self._one_colour_bar = one_colour_bar  # with_one_colour_bar= (matplotlib gallery batch 1)
        # with_no_gaps= and with_close_up_lines= (matplotlib gallery batch 4)
        self._no_gaps, self._close_up_lines = no_gaps, close_up_lines
        self._charts = list(charts)
        self._letters = letters
        self._rows, self._columns, self._how = rows, columns, how
        self._same_x, self._same_y = same_x, same_y
        # charts phase, batch 1: where each chart goes, [(chart, first row, last row + 1, first column, last
        # column + 1)] (a chart can span cells), the relative widths of the columns and heights of the rows, and
        # one legend for the whole page
        if cells is None:
            cells = [(chart, i // columns, i // columns + 1, i % columns, i % columns + 1)
                     for i, chart in enumerate(self._charts)]
        self._cells = cells
        self._widths, self._heights, self._one_legend = widths, heights, one_legend
        self._data = pd.DataFrame()
        self._steps = []
        styles = {c._settings["style"] for c in self._charts}
        self._settings = {
            "style": styles.pop() if len(styles) == 1 else "paper",
            "style_set": False,  # True after charts.use_style(...): then every chart uses it
            "font_size": None,
            "grid": None,
            "title": None,
            "title_where": "middle",
            "label_x": None,
            "label_y": None,
            "size_set": False,
            "width": None,
            "height": None,
        }
        self._cache = None

    set_size = LookWords.set_size

    def _left_out_rows(self):
        for chart in self._charts:  # a page inside a page: its own charts
            chart._left_out_rows()

    @friendly(others={"colour_letters": "one_letter_colours"})
    def use_style(self: _Same, name, one_letter_colours=None) -> _Same:
        """One look for every chart on the page: "paper", "school", "presentation" or "dark"."""
        LookWords.use_style(self, name, one_letter_colours)
        return self._set(style_set=True)

    @friendly
    def write_title_on_top(self: _Same, text, where="middle") -> _Same:
        """A title above the whole page. charts.write_title_on_top("Marks in both classes")

        where="left" or "right" puts it at that end. A page put inside another page keeps its title above its
        own charts. A title longer than the page goes onto more lines by itself.
        """
        from .text import TITLE_PLACES, place_choice

        return self._set(title=str(text), title_where=place_choice("write_title_on_top", where, TITLE_PLACES))

    @friendly
    def label_x(self: _Same, text, where="middle") -> _Same:
        """One name under the x-axes of the whole page. charts.label_x("Day")

        The charts' own x names give way to it. where="left" or "right" puts it at that end.
        """
        from .text import LABEL_X_PLACES, place_choice

        return self._set(label_x=(str(text), place_choice("label_x", where, LABEL_X_PLACES)))

    @friendly
    def label_y(self: _Same, text, where="middle") -> _Same:
        """One name beside the y-axes of the whole page. charts.label_y("Rain (mm)")

        The charts' own y names give way to it. where="bottom" or "top" puts it at that end.
        """
        from .text import LABEL_Y_PLACES, place_choice

        return self._set(label_y=(str(text), place_choice("label_y", where, LABEL_Y_PLACES)))

    @friendly
    def say_what_it_shows(self) -> str:
        """Say in words what each chart on the page shows. charts.say_what_it_shows()

        The page title, how the charts are placed, then each chart (by its letter with with_letters=True) as
        chart.say_what_it_shows() says it. Read from the steps and from the charts as drawn: nothing is worked out.
        """
        text = self._description()
        print(text)
        return text

    def _description(self) -> str:
        """What say_what_it_shows() says, without printing it (a page inside a page is described in it)."""
        from .more_charts import describe_chart

        s = self._settings
        with chart_notes():
            lines = [f'Title: "{s["title"]}".'] if s["title"] else []
            lines.append(f"A page of {len(self._cells)} charts, {self._how}"
                         + (", with one legend for the whole page." if self._one_legend else "."))
            if s["style_set"] and s["style"] == "black and white":
                lines.append('Style "black and white": greys; the groups also differ by pattern, dashes or dot shape.')
            for number, (chart, r0, r1, c0, c1) in enumerate(self._cells):
                rows = f"row {r0 + 1}" if r1 - r0 == 1 else f"rows {r0 + 1} to {r1}"
                columns = f"column {c0 + 1}" if c1 - c0 == 1 else f"columns {c0 + 1} to {c1}"
                name = f"Chart {_letter(number)}" if self._letters else f"Chart {number + 1}"
                lines.append(f"{name} ({rows}, {columns}):")
                inner = chart._description() if isinstance(chart, Page) else describe_chart(chart)
                lines += ["  " + line for line in inner.splitlines()]
        return "\n".join(lines)

    def _page_size(self):
        s = self._settings
        if s["size_set"]:
            return s["width"], s["height"]
        # each cell gets about 3/4 of its chart's own size (8 x 6 -> 6 x 4.5); a page inside it its own page size
        sizes = [c._page_size() if isinstance(c, Page) else (c._settings["width"] * 0.75,
                                                             c._settings["height"] * 0.75) for c in self._charts]
        w, h = max(z[0] for z in sizes), max(z[1] for z in sizes)
        return min(w * self._columns, 20.0), min(h * self._rows + (0.5 if s["title"] else 0), 20.0)

    def _render(self):
        s = self._settings
        with chart_notes(), _style.context(s):
            self._left_out_rows()
            fig = Figure(figsize=self._page_size(), layout=_LinedUpLayout())
            if self._no_gaps:  # with_no_gaps=True: no room between the charts (constrained layout pads of 0)
                fig.get_layout_engine().set(w_pad=0, h_pad=0, wspace=0, hspace=0)
            if self.__dict__.get("_gap") is not None:  # gap=20 (matplotlib gaps J10)
                use_gap(fig, self._gap)
            self._draw_into(fig, top=True)
            from .mpl_gaps import page_border

            page_border(fig, s)  # draw_border_round_page (matplotlib gaps, batch 3)
            from .text import say_notes_out_of_sight

            say_notes_out_of_sight(fig)
        return fig  # not cached: the charts on the page may still change

    def _draw_into(self, fig, top=False):
        """Draw the page into `fig`, a Figure or a sub-figure of a bigger page; returns its flat panels."""
        s = self._settings
        if not top and self.__dict__.get("_gap") is not None:
            raise SimplydataError("gap= sets the room between the charts of the whole page, so a page inside a page "
                                  "cannot have its own: give gap= to the outer page, for example "
                                  "sdata.put_side_by_side(sdata.put_one_above_other(a, b), c, gap=20).")
        # each chart gets its own sub-figure on a grid (Figure.subfigures does the same for equal cells); a
        # chart in several cells spans them (GridSpec slices), widths= and heights= are the grid's ratios
        rows, columns, widths, heights = self._rows, self._columns, self._widths, self._heights
        if self._one_colour_bar in (True, "each row"):  # a narrow column on the right for the colour bars
            widths = list(widths or [1.0] * columns) + [BAR_TRACK * sum(widths or [1.0] * columns) / columns]
            columns += 1
        elif self._one_colour_bar == "each column":  # a low row at the bottom for them
            heights = list(heights or [1.0] * rows) + [BAR_TRACK * sum(heights or [1.0] * rows) / rows]
            rows += 1
        spacing = {}
        if self._no_gaps:
            # with_no_gaps=True: no room between this page's cells (the grid's own wspace and hspace of 0, which
            # constrained layout takes over the figure's), and no padding around the charts. The padding is one
            # setting for the whole figure, so on a page inside another page the outer page loses it too; its cells
            # keep their room from the figure's wspace and hspace.
            spacing = {"wspace": 0, "hspace": 0}
            engine = fig.get_figure(root=True).get_layout_engine()
            if isinstance(engine, ConstrainedLayoutEngine):
                engine.set(w_pad=0, h_pad=0)
        grid = GridSpec(rows, columns, figure=fig, width_ratios=widths,
                        height_ratios=heights, left=0, right=1, bottom=0, top=1, **spacing)
        panels, drawn_cells, cell_panels, all_panels = [], [], [], []
        for number, (chart, r0, r1, c0, c1) in enumerate(self._cells):
            cell = fig.add_subfigure(grid[r0:r1, c0:c1])
            drawn_cells.append((cell, r0, c0))
            look = dict(chart._settings)
            if s["style_set"]:
                look["style"] = s["style"]
            own_style = chart._settings.get("style")
            chart._settings["style"] = look["style"]  # the page's style is drawn as the chart's own (patterns)
            try:
                with _style.context(look):
                    cell.set_facecolor(matplotlib.rcParams["figure.facecolor"])
                    drawn = _draw_chart(chart, cell)
            finally:
                chart._settings["style"] = own_style
            with _style.context(look):
                if self._letters and drawn:  # A, B, C ... at the top left, as in papers
                    _put_letter(cell, drawn, _letter(number))
                panels.extend(ax for ax in drawn if ax.name == "rectilinear")
                cell_panels.append(drawn)
                all_panels.extend(drawn)
        if self._same_x:
            _share(panels, "x")
            _line_up(fig, "x", [cell[3:5] for cell in self._cells], cell_panels)
        if self._same_y:
            _share(panels, "y")
            _line_up(fig, "y", [cell[1:3] for cell in self._cells], cell_panels)
        if self._one_legend:
            _one_legend(fig, [cell[0] for cell in self._cells])
        if self._one_colour_bar:
            _page_colour_bars(fig, grid, drawn_cells, self._one_colour_bar, self._rows, self._columns,
                              getattr(self, "_word", "sdata.put_in_rows_and_columns"))
        if self._no_gaps:
            _no_gaps(self._cells, cell_panels, self._rows, self._columns)
        if self._close_up_lines:
            _close_up_lines(cell_panels, self._how, getattr(self, "_word", "sdata.put_one_above_other"))
        if s["label_x"]:
            text, where = s["label_x"]
            for ax in all_panels:
                ax.set_xlabel("")
            x, ha = {"left": (0.02, "left"), "middle": (0.5, "center"), "right": (0.98, "right")}[where]
            fig.supxlabel(text, fontweight="bold", x=x, ha=ha)
        if s["label_y"]:
            text, where = s["label_y"]
            for ax in all_panels:
                ax.set_ylabel("")
            y, va = {"bottom": (0.02, "bottom"), "middle": (0.5, "center"), "top": (0.98, "top")}[where]
            fig.supylabel(text, fontweight="bold", y=y, va=va)
        if s["title"]:
            from .text import wrapped

            size = matplotlib.rcParams["axes.titlesize"]
            if isinstance(size, str):
                size = matplotlib.font_manager.FontProperties(size=size).get_size_in_points()
            size *= 1.15
            x, ha = {"left": (0.02, "left"), "middle": (0.5, "center"),
                     "right": (0.98, "right")}[s.get("title_where", "middle")]
            room = fig.bbox.width * 72.0 / fig.get_figure(root=True).dpi * 0.95
            fig.suptitle(wrapped(s["title"], room, size, "bold"), fontweight="bold", fontsize=size, x=x, ha=ha)
        return all_panels

    def _save_animation(self, path, resolution=100):
        raise SimplydataError("A page of charts cannot be saved as .gif or .mp4. Save it as .png or .pdf instead.")

    def __repr__(self):
        return f"<simplydata page: {len(self._charts)} charts, {self._how}>"


def _handle_look(handle) -> tuple:
    """What a legend entry shows: the kind of mark, its colours, line style, dot shape and pattern."""
    from matplotlib.colors import to_hex

    def hexed(colour):
        try:
            import numpy as np

            array = np.asarray(colour, dtype=float)
            if array.ndim == 2:
                array = array[0] if len(array) else None
            return "" if array is None else to_hex(array, keep_alpha=True)
        except (TypeError, ValueError):
            return str(colour)

    if handle is None:
        return ("none",)
    if hasattr(handle, "get_marker") and hasattr(handle, "get_linestyle"):  # a line, or a dot drawn as a line
        return ("line", hexed(handle.get_color()), str(handle.get_linestyle()), str(handle.get_marker()),
                hexed(handle.get_markerfacecolor()), hexed(handle.get_markeredgecolor()))
    if hasattr(handle, "get_paths") and hasattr(handle, "get_offsets"):  # a dot (scatter)
        paths = handle.get_paths()
        shape = tuple(map(tuple, paths[0].vertices.round(3))) if len(paths) else ()
        return ("dot", hexed(handle.get_facecolors()), hexed(handle.get_edgecolors()), shape,
                str(handle.get_hatch()))
    return ("box", hexed(handle.get_facecolor()), str(getattr(handle, "get_hatch", lambda: None)()),
            str(getattr(handle, "get_linestyle", lambda: None)()))


BAR_TRACK = 0.18  # with_one_colour_bar= on a page: the colour bars' column (or row) is 0.18 of a chart's


def _page_colour_bars(fig, grid, cells, how, rows, columns, word="sdata.put_in_rows_and_columns"):
    """with_one_colour_bar= on a page: the charts that share a bar (all of them, or those of one row or one column)
    get the same ends on their colour scale, their own bars go, and one bar is drawn in the narrow column on the
    right (True: for all; "each row": one for each row) or in the low row at the bottom ("each column"). Each chart
    is a sub-figure, so the bars get their own sub-figures there."""
    groups = {}
    for cell, r0, c0 in cells:
        key = "all" if how is True else r0 if how == "each row" else c0
        groups.setdefault(key, []).extend(colour_bars_in(cell))
    if not any(groups.values()):
        share_one_scale([], word)  # says that there is no colour bar to share
    for key, bars in groups.items():
        if not bars:
            continue
        share_one_scale(bars, word)
        mappable, label, extend = bars[0].mappable, _bar_label(bars[0]), _joined_extend(bars)
        for bar in bars:
            bar.remove()
        place = (grid[:rows, columns] if how is True else grid[key, columns] if how == "each row"
                 else grid[rows, key])
        holder = fig.add_subfigure(place)
        holder.set_facecolor(matplotlib.rcParams["figure.facecolor"])
        lying = "horizontal" if how == "each column" else "vertical"
        # a slim bar in its track, with room for its numbers and name (left, bottom, width, height of the track)
        place_in_track = [0.08, 0.62, 0.84, 0.2] if lying == "horizontal" else [0.08, 0.06, 0.2, 0.88]
        bar = holder.colorbar(mappable, cax=holder.add_axes(place_in_track), orientation=lying, extend=extend)
        if label:
            bar.set_label(label)


def _one_legend(fig, charts):
    """with_one_legend=True: one legend for the page (matplotlib Figure.legend) at its right; the charts' own
    legends are taken away. Only when every chart with a legend shows the same one: the same name, the same
    groups in the same order, drawn the same way (colour, shape, dashes, pattern). Otherwise it stops and says
    which chart differs, so a shared legend can never be wrong for one of the charts."""
    from .._numbers_drawn import _all_axes

    found = []
    for number, sub in enumerate(fig.subfigs, start=1):
        legends = list(sub.legends) + [ax.get_legend() for ax in _all_axes(sub) if ax.get_legend() is not None]
        handles, labels, title = [], [], ""
        for legend in legends:
            title = title or legend.get_title().get_text()
            for h, text in zip(legend.legend_handles, legend.get_texts()):
                label = text.get_text()
                if label.endswith(":") and not title:  # "class:" in front of a one-row legend is its name
                    title = label[:-1]
                elif label and not label.startswith("_") and label not in labels:
                    handles.append(h)
                    labels.append(label)
        if labels:
            found.append((number, title, labels, [_handle_look(h) for h in handles], handles, legends))
    if not found:
        return
    first = found[0]
    for number, title, labels, looks, _, _ in found[1:]:
        if title != first[1]:
            what = f'another legend name ("{title}" against "{first[1]}")'
        elif labels != first[2]:
            what = f"other groups ({', '.join(labels)} against {', '.join(first[2])})"
        elif looks != first[3]:
            what = "its groups drawn another way (colour, kind of mark, shape, dashes or pattern)"
        else:
            continue
        raise SimplydataError(
            f"with_one_legend=True needs the same legend on every chart, but chart {number} shows {what} "
            f"than chart {first[0]}.\nLeave out with_one_legend=True to keep each chart's own legend.")
    for *_, legends in found:
        for legend in legends:
            legend.remove()
    fig.legend(first[4], first[2], loc="outside center right", title=first[1] or None)


def one_legend_for_panels(fig, axes, settings, data):
    """draw_one_chart_for_each_group_in(with_one_legend=True): the small charts' legends become one legend at the
    right of the page (matplotlib Figure.legend). Every group of any small chart is in it once, in the order of the
    whole table; a group drawn another way in two small charts, or another legend name, stops with a message, so
    the one legend can never be wrong for one of the charts."""
    found = []
    for number, ax in enumerate(axes, start=1):
        legend = ax.get_legend()
        if legend is None:
            continue
        entries = [(text.get_text(), handle) for text, handle in zip(legend.get_texts(), legend.legend_handles)
                   if text.get_text() and not text.get_text().startswith("_")]
        found.append((number, legend.get_title().get_text(), entries, legend))
    if not found:
        return
    title = found[0][1]
    labels, handles, looks = [], [], {}
    for number, name, entries, _ in found:
        if name != title:
            raise SimplydataError(
                f'with_one_legend=True needs the same legend in every small chart, but chart {number} has another '
                f'legend name ("{name}" against "{title}").\nLeave out with_one_legend=True to keep each chart\'s own '
                "legend.")
        for label, handle in entries:
            look = _handle_look(handle)
            if label in looks and looks[label] != look:
                raise SimplydataError(
                    f'with_one_legend=True needs each group drawn the same way in every small chart, but "{label}" '
                    f"is drawn another way in chart {number}.\nLeave out with_one_legend=True to keep each chart's "
                    "own legend.")
            if label not in looks:
                looks[label] = look
                labels.append(label)
                handles.append(handle)
    if title and data is not None and title in data.columns:  # the order of the whole table
        from ._helpers import WholeTable

        place = {str(v): i for i, v in enumerate(WholeTable(data, settings).levels(title))}
        pairs = sorted(zip(labels, handles), key=lambda pair: place.get(pair[0], len(place)))
        labels, handles = [p[0] for p in pairs], [p[1] for p in pairs]
    for *_, legend in found:
        legend.remove()
    named = settings.get("legend_title")
    fig.legend(handles, labels, loc="outside center right", title=(named if named is not None else title) or None)


def _no_gaps(cells, cell_panels, rows, columns):
    """with_no_gaps=True: the charts touch (the gallery's "Adjacent subplots": hspace=0 with a shared x). Only the
    charts of the bottom row keep the numbers and name of their x-axis, and only those of the left column the numbers
    and name of their y-axis (the others' tick marks point inwards); the room between the charts is set to 0 when the
    page is laid out."""
    for (_, r0, r1, c0, c1), panels in zip(cells, cell_panels):
        for ax in panels:
            if r1 < rows:  # the tick marks point inwards, so they take no room between the charts
                ax.tick_params(axis="x", which="both", labelbottom=False, direction="in")
                ax.set_xlabel("")
            if c0 > 0:
                ax.tick_params(axis="y", which="both", labelleft=False, direction="in")
                ax.set_ylabel("")


CLOSE_UP_SHADE = 0.2  # with_close_up_lines=: how dark the stretch of the first chart is shaded (alpha)


def _close_up_lines(cell_panels, how, word):
    """with_close_up_lines=True: each chart after the first shows part of the chart before it close up; that part
    is shaded on the chart before, and two lines join its ends to the corners of the close-up (the gallery's "Axes
    zoom effect": mpl_toolkits.axes_grid1.inset_locator BboxPatch and BboxConnector on a TransformedBbox of the
    x range, so they follow the page as it is laid out)."""
    from matplotlib.transforms import TransformedBbox
    from mpl_toolkits.axes_grid1.inset_locator import BboxConnector, BboxPatch

    from .axes import _has_group_names

    flat = []
    for number, panels in enumerate(cell_panels, start=1):
        if len(panels) != 1 or panels[0].name != "rectilinear":
            raise SimplydataError(f"{word}(with_close_up_lines=True) joins flat charts with one panel each, but "
                                  f"chart {number} is round, 3D, split into panels or a page.")
        if _has_group_names(panels[0].xaxis):
            raise SimplydataError(f"{word}(with_close_up_lines=True) needs numbers or dates on the x-axes, but chart "
                                  f"{number} shows groups (names).")
        flat.append(panels[0])
    # one above the other: from the bottom corners of the stretch to the top corners of the close-up;
    # side by side: from its right corners to the left corners of the close-up (corner codes: 1 upper right,
    # 2 upper left, 3 lower left, 4 lower right)
    corners = ((3, 2), (4, 1)) if how == "one above the other" else ((1, 2), (4, 3))
    for number, (whole, close) in enumerate(zip(flat, flat[1:]), start=1):
        low, high = sorted(close.get_xlim())
        all_low, all_high = sorted(whole.get_xlim())
        if low < all_low - 1e-9 * abs(all_high - all_low) or high > all_high + 1e-9 * abs(all_high - all_low):
            raise SimplydataError(f"{word}(with_close_up_lines=True): chart {number + 1} shows x from {low:g} to "
                                  f"{high:g}, which is not inside chart {number} ({all_low:g} to {all_high:g}), so it "
                                  "is not a close-up of it. Give the close-up a smaller x range "
                                  "(chart.set_range_x(...)).")
        stretch = TransformedBbox(Bbox.from_extents(low, 0, high, 1), whole.get_xaxis_transform())
        colour = matplotlib.rcParams["text.color"]
        shade = BboxPatch(stretch, fc=colour, ec="none", alpha=CLOSE_UP_SHADE)
        shade.simplydata_part = "close-up stretch"
        whole.add_patch(shade)
        for (start, end) in corners:
            line = BboxConnector(stretch, close.bbox, loc1=start, loc2=end, clip_on=False, color=colour, lw=0.8)
            line.simplydata_part = "close-up line"
            close.add_patch(line)


def _share(axes, which):
    """Give all panels the same x or y range, wide enough for every panel's data."""
    if len(axes) < 2:
        return
    lims = [a.get_xlim() if which == "x" else a.get_ylim() for a in axes]
    low, high = min(min(lim) for lim in lims), max(max(lim) for lim in lims)
    for ax, lim in zip(axes, lims):  # a flipped axis stays flipped
        (ax.set_xlim if which == "x" else ax.set_ylim)(*((low, high) if lim[0] <= lim[1] else (high, low)))


def _line_up(fig, which, places, cell_panels):
    """The charts in the same columns (which="x") or rows ("y") of the page start and end at the same place, so equal
    numbers stand under (beside) each other. Charts of several panels, round and 3D charts keep their own room."""
    groups = {}
    for place, panels in zip(places, cell_panels):
        if len(panels) == 1 and panels[0].name == "rectilinear":
            groups.setdefault(place, []).append(panels[0])
    engine = fig.get_figure(root=True).get_layout_engine()
    if isinstance(engine, _LinedUpLayout):
        engine.lined_up += [(which, panels) for panels in groups.values() if len(panels) > 1]


def _put_letter(cell, panels, letter):
    """Write the panel letter at the top left of one chart on a page.

    A chart with one panel gets it as the panel's left title. A chart split into panels
    (draw_one_chart_for_each_group_in) already has a title centred on each panel, so the letter goes on its own
    line above the panels, at the left of the chart, where it cannot cover a panel title.
    """
    size = matplotlib.rcParams["axes.titlesize"] * 1.2
    if len(panels) == 1:
        panels[0].set_title(letter, loc="left", fontweight="bold", fontsize=size).simplydata_part = "panel letter"
        return
    sup = getattr(cell, "_suptitle", None)
    if sup is not None and sup.get_visible() and sup.get_text():  # write_title_on_top of the chart: same line
        x, y = sup.get_position()
        written = cell.text(0.01, y, letter, ha="left", va=sup.get_va(), fontweight="bold", fontsize=size,
                            transform=cell.transSubfigure)
    else:
        written = cell.suptitle(letter, x=0.01, ha="left", fontweight="bold", fontsize=size)
    written.simplydata_part = "panel letter"


def _letter(number):
    """A, B, C ... Z, then AA, AB ... for very big pages."""
    letters = ""
    number += 1
    while number:
        number, rest = divmod(number - 1, 26)
        letters = chr(ord("A") + rest) + letters
    return letters


def _page_charts(step, charts):
    if len(charts) == 1 and isinstance(charts[0], (list, tuple)):
        charts = tuple(charts[0])
    if not charts:
        raise SimplydataError(f"sdata.{step}() needs some charts, for example sdata.{step}(chart_a, chart_b).")
    for i, c in enumerate(charts, start=1):
        # a page is welcome too: it is drawn as one part of this page, with its own title (matplotlib gallery
        # batch 4, "Figure subfigures")
        if not isinstance(c, BaseChart):
            raise SimplydataError(
                f"sdata.{step}() needs charts made with sdata.chart(...), but number {i} is {type(c).__name__}."
            )
    return charts


def _check_page_options(step, same_x, same_y, letters=False, one_legend=False, no_gaps=False):
    _check_bool(step, "same_x", same_x)
    _check_bool(step, "same_y", same_y)
    _check_bool(step, "letters", letters)
    _check_bool(step, "with_one_legend", one_legend)
    _check_bool(step, "with_no_gaps", no_gaps)
    if no_gaps:  # the charts touch, so only the outer ones keep their numbers: they must be the same for all
        needs = {"put_side_by_side": ("same_y", same_y), "put_one_above_other": ("same_x", same_x)}
        wanted = [needs[step]] if step in needs else [("same_x", same_x), ("same_y", same_y)]
        missing = [name for name, value in wanted if not value]
        if missing:
            given = ", ".join(f"{m}=True" for m in missing)
            raise SimplydataError(f"sdata.{step}(with_no_gaps=True) lets the charts touch, so only the outer charts "
                                  f"keep the numbers of their axes; those numbers must hold for every chart, so add "
                                  f"{given}.")


def _check_close_up(step, value, charts):
    _check_bool(step, "with_close_up_lines", value)
    if value and len(charts) < 2:
        raise SimplydataError(f"sdata.{step}(with_close_up_lines=True) joins a chart to the close-up after it, so it "
                              "needs at least two charts.")


def _named(page, word):
    page._word = f"sdata.{word}"
    return page


def check_gap(step, gap, no_gaps=False):
    """gap=20: the room between the charts, in points, as gap= on label_x / label_y / write_title_on_top (matplotlib
    gaps J10). with_no_gaps=True also takes the inner numbers away, so the two together stop with "choose one"."""
    if gap is None:
        return None
    if isinstance(gap, bool) or not isinstance(gap, numbers.Real) or not math.isfinite(gap) or gap < 0:
        raise SimplydataError(f"gap= in {step}() is the room between the charts in points, 0 or more (such as gap=20), "
                              f"not {gap!r}.")
    if no_gaps:
        raise SimplydataError(f"{step}() got gap= and with_no_gaps=True: with_no_gaps=True lets the charts touch and "
                              "keeps the numbers on the outer ones only, gap= sets the room between them. Choose one.")
    return float(gap)


def use_gap(fig, gap):
    """The room between the charts (with their names and numbers): matplotlib's constrained layout pads, half of it
    round each chart, and no extra share of the chart size (w_pad, h_pad in inches; wspace, hspace 0)."""
    fig.get_layout_engine().set(w_pad=gap / 72 / 2, h_pad=gap / 72 / 2, wspace=0, hspace=0)


def _with_gap(page, gap):
    page._gap = gap
    return page


@friendly(renamed={"letters": "with_letters"})
def put_side_by_side(*charts, same_x=False, same_y=False, with_letters=False, with_one_legend=False,
                     with_one_colour_bar=False, with_no_gaps=False, with_close_up_lines=False, gap=None):
    """Charts next to each other. sdata.put_side_by_side(a, b).save("both.png")

    same_y=True gives them all the same y range, so heights can be compared.
    with_letters=True writes A, B, C ... at the top left of each chart, as in papers.
    with_one_legend=True shows one legend for the whole page, when the charts have the same groups.
    with_one_colour_bar=True gives the heatmaps (or contour maps ...) one colour scale and one colour bar for the
    whole page, so one colour is one number in every chart.
    with_no_gaps=True lets the charts touch, with no room between them (with same_y=True; only the left chart
    keeps its y numbers).
    with_close_up_lines=True: each chart shows part of the chart before it close up; that part is shaded and two
    lines join it to the close-up (its x range must sit inside the chart before; add_zoom_box does the same inside
    one chart).
    gap=20 leaves 20 points between the charts (with their names and numbers); normally constrained layout chooses
    (matplotlib's constrained layout pads). It cannot be used together with with_no_gaps=True.
    A page can itself be one of the charts, for a page inside a page: each keeps its own title.
    same_x=True gives them all the same x range.
    """
    charts = _page_charts("put_side_by_side", charts)
    _check_page_options("put_side_by_side", same_x, same_y, with_letters, with_one_legend, with_no_gaps)
    gap = check_gap("sdata.put_side_by_side", gap, with_no_gaps)
    _check_close_up("put_side_by_side", with_close_up_lines, charts)
    one_bar = check_one_colour_bar("sdata.put_side_by_side", with_one_colour_bar)
    return _with_gap(_named(Page(charts, 1, len(charts), same_x, same_y, how="side by side", letters=with_letters,
                       one_legend=with_one_legend, one_colour_bar=one_bar, no_gaps=with_no_gaps,
                       close_up_lines=with_close_up_lines), "put_side_by_side"), gap)


@friendly(renamed={"letters": "with_letters"})
def put_one_above_other(*charts, same_x=False, same_y=False, with_letters=False, with_one_legend=False,
                        with_one_colour_bar=False, with_no_gaps=False, with_close_up_lines=False, gap=None):
    """Charts on top of each other. sdata.put_one_above_other(a, b).save("both.png")

    same_x=True gives them all the same x range, which suits time series.
    with_letters=True writes A, B, C ... at the top left of each chart, as in papers.
    with_one_legend=True shows one legend for the whole page, when the charts have the same groups.
    with_one_colour_bar=True gives the heatmaps (or contour maps ...) one colour scale and one colour bar for the
    whole page, so one colour is one number in every chart.
    with_no_gaps=True lets the charts touch, with no room between them (with same_x=True; only the bottom chart
    keeps its x numbers): sdata.put_one_above_other(a, b, c, same_x=True, with_no_gaps=True).
    with_close_up_lines=True: each chart shows part of the chart above it close up; that part is shaded and two
    lines join it to the close-up: sdata.put_one_above_other(year, january, with_close_up_lines=True) (its x range
    must sit inside the chart above; add_zoom_box does the same inside one chart).
    gap=20 leaves 20 points between the charts (with their names and numbers); normally constrained layout chooses
    (matplotlib's constrained layout pads). It cannot be used together with with_no_gaps=True.
    A page can itself be one of the charts, for a page inside a page: each keeps its own title.
    same_y=True gives them all the same y range.
    """
    charts = _page_charts("put_one_above_other", charts)
    _check_page_options("put_one_above_other", same_x, same_y, with_letters, with_one_legend, with_no_gaps)
    gap = check_gap("sdata.put_one_above_other", gap, with_no_gaps)
    _check_close_up("put_one_above_other", with_close_up_lines, charts)
    one_bar = check_one_colour_bar("sdata.put_one_above_other", with_one_colour_bar)
    return _with_gap(_named(Page(charts, len(charts), 1, same_x, same_y, how="one above the other", letters=with_letters,
                       one_legend=with_one_legend, one_colour_bar=one_bar, no_gaps=with_no_gaps,
                       close_up_lines=with_close_up_lines), "put_one_above_other"), gap)


def _is_layout(charts) -> bool:
    """put_in_rows_and_columns([[a, a], [b, c]]): a list of rows, each a list of charts."""
    rows = charts[0] if len(charts) == 1 and isinstance(charts[0], (list, tuple)) else charts
    return bool(rows) and all(isinstance(row, (list, tuple)) for row in rows)


def _cells_of(rows):
    """The cells of each chart in a list of rows: [(chart, first row, last row + 1, first column, last column + 1)]
    in the order the charts first appear. A chart in several cells spans them; None leaves a cell empty."""
    example = "for example sdata.put_in_rows_and_columns([[a, a], [b, c]])"
    rows = [list(row) for row in rows]
    columns = len(rows[0])
    if not columns or any(len(row) != columns for row in rows):
        raise SimplydataError(f"Each row needs the same number of places (use None for an empty place), {example}.")
    places = {}
    for r, row in enumerate(rows):
        for c, chart in enumerate(row):
            if chart is None:
                continue
            _page_charts("put_in_rows_and_columns", (chart,))
            places.setdefault(id(chart), (chart, []))[1].append((r, c))
    if not places:
        raise SimplydataError(f"sdata.put_in_rows_and_columns() needs some charts in the rows, {example}.")
    cells = []
    for chart, spots in places.values():
        found_rows = sorted({r for r, _ in spots})
        found_columns = sorted({c for _, c in spots})
        r0, r1, c0, c1 = found_rows[0], found_rows[-1] + 1, found_columns[0], found_columns[-1] + 1
        if len(spots) != (r1 - r0) * (c1 - c0):
            raise SimplydataError(
                "A chart that spans several places needs a full rectangle of them (side by side, or one under "
                f"the other, or both), {example}: chart a fills the whole first row.")
        cells.append((chart, r0, r1, c0, c1))
    return cells, len(rows), columns


def _check_ratios(name, values, count, what):
    if values is None:
        return None
    if isinstance(values, (str, bytes)) or not is_listlike(values) or len(values) != count:
        raise SimplydataError(f"{name}= needs one number for each {what} ({count}), for example "
                              f"{name}=[{', '.join(['2'] + ['1'] * (count - 1))}].")
    for v in values:
        if isinstance(v, bool) or not isinstance(v, numbers.Real) or not v > 0:
            raise SimplydataError(f"{name}= needs numbers bigger than 0, not {v!r}.")
    return [float(v) for v in values]


@friendly(renamed={"columns": "per_row", "letters": "with_letters"})
def put_in_rows_and_columns(*charts, per_row=None, same_x=False, same_y=False, with_letters=False, widths=None,
                            heights=None, with_one_legend=False, with_one_colour_bar=False, with_no_gaps=False,
                            gap=None):
    """Charts in rows and columns. sdata.put_in_rows_and_columns(a, b, c, d, per_row=2)

    per_row=2 (normal) puts 2 charts in each row.
    Or give the rows as lists: sdata.put_in_rows_and_columns([[a, a], [b, c]]) puts chart a across the
    whole first row and b and c under it; a chart named in several places spans them, and None leaves a
    place empty.
    widths=[2, 1] makes the first column twice as wide as the second; heights=[2, 1] does the same for rows.
    with_letters=True writes A, B, C ... at the top left of each chart, as figures in papers do.
    with_one_legend=True shows one legend for the whole page, when the charts have the same groups.
    with_one_colour_bar=True gives the heatmaps (or contour maps ...) one colour scale and one colour bar for the
    whole page, so one colour is one number in every chart; "each row" gives each row its own bar, "each column"
    each column (under it).
    with_no_gaps=True lets the charts touch, with no room between them (with same_x=True and same_y=True; only the
    charts at the bottom and on the left keep their numbers).
    gap=20 leaves 20 points between the charts (with their names and numbers); normally constrained layout chooses
    (matplotlib's constrained layout pads). It cannot be used together with with_no_gaps=True.
    A page can itself be one of the charts, for a page inside a page: each keeps its own title.
    """
    _check_page_options("put_in_rows_and_columns", same_x, same_y, with_letters, with_one_legend, with_no_gaps)
    gap = check_gap("sdata.put_in_rows_and_columns", gap, with_no_gaps)
    one_bar = check_one_colour_bar("sdata.put_in_rows_and_columns", with_one_colour_bar)
    if _is_layout(charts):
        if per_row is not None:
            raise SimplydataError("The rows you give already say how many charts go in each row; leave out "
                                  "per_row=, for example sdata.put_in_rows_and_columns([[a, a], [b, c]]).")
        rows = charts[0] if len(charts) == 1 and isinstance(charts[0], (list, tuple)) and \
            all(isinstance(r, (list, tuple)) for r in charts[0]) else charts
        cells, n_rows, n_columns = _cells_of(rows)
        return _with_gap(_named(Page([cell[0] for cell in cells], n_rows, n_columns, same_x, same_y,
                           how=f"{n_rows} rows and {n_columns} columns", letters=with_letters, cells=cells,
                           widths=_check_ratios("widths", widths, n_columns, "column"),
                           heights=_check_ratios("heights", heights, n_rows, "row"), one_legend=with_one_legend,
                           one_colour_bar=one_bar, no_gaps=with_no_gaps), "put_in_rows_and_columns"), gap)
    charts = _page_charts("grid", charts)
    per_row = 2 if per_row is None else per_row
    if isinstance(per_row, bool) or not isinstance(per_row, int) or per_row < 1:
        raise SimplydataError(f"per_row= should be a whole number such as 2 or 3, not {per_row!r}.")
    columns = min(per_row, len(charts))
    rows = math.ceil(len(charts) / columns)
    return _with_gap(_named(Page(charts, rows, columns, same_x, same_y,
                       how=f"grid of {columns} columns", letters=with_letters,
                       widths=_check_ratios("widths", widths, columns, "column"),
                       heights=_check_ratios("heights", heights, rows, "row"), one_legend=with_one_legend,
                       one_colour_bar=one_bar, no_gaps=with_no_gaps), "put_in_rows_and_columns"), gap)
