"""More chart words (charts phase, batch 3; approved by Manish on 2026-11-25).

A broken y-axis, other axis scales (square root, logit, asinh; a log scale through zero is an option of
use_log_scale_y), the colour behind the plot area, hexagon bins, time bars, rectangles and circles, residual dots,
event lines and 3D bars. The side histograms can be drawn as density curves (drawn_as="density").

Everything is passed through to matplotlib or seaborn (PLAN.md section 7): hexagons are matplotlib's hexbin,
residuals seaborn's residplot, a broken axis is the "broken axis" layout of the matplotlib gallery (two panels
sharing x), time bars are matplotlib's barh with left=. simplydata only chooses the starting values and checks the
input. A web page (chart.save("x.html")) cannot show a broken axis or the other scales: those are refused there
with one sentence (simplydata._web).
"""

from __future__ import annotations

from .._typing import _Same

import numbers

import matplotlib
import numpy as np
import pandas as pd
import seaborn as sns

from .._core import chart_note
from .._data import is_listlike
from .._errors import SimplydataError, friendly
from . import second_cues as cues
from ._helpers import check, check_thickness, check_transparency, colour_role, default_colour, opacity, palette_for

OTHER_SCALES = ("square root", "logit", "asinh")
# use_scale_x("leave out missing dates") (matplotlib gallery batch 3, approved by Manish 2026-11-29)
LEAVE_OUT_DATES = "leave out missing dates"
SIDE_KINDS = ("bars", "density")
HEXAGONS_ACROSS = 20  # draw_hexagon_bins(with_bins=20): about 20 hexagons across the x range
TIME_BAR_HEIGHT = 0.8  # the height of a time bar, as a share of the space for its row
EVENT_LINE_LENGTH = 0.8
BAR_3D_WIDTH = 0.8  # a 3D bar is this share of the smallest gap between two places
RECTANGLE_SEE_THROUGH = 0.75  # a rectangle or circle is filled see-through, so the marks under it still show


def _is_number(value) -> bool:
    return not isinstance(value, bool) and isinstance(value, numbers.Real) and np.isfinite(value)


def _is_place(value) -> bool:
    """A number or a date: a place on an axis."""
    return _is_number(value) or hasattr(value, "year") or isinstance(value, np.datetime64)


def _check_colour_name(word, colour):
    if colour is not None and not (isinstance(colour, str) and matplotlib.colors.is_color_like(colour)):
        raise SimplydataError(f'.{word}() needs one colour name for colour=, such as "red", not {colour!r}.')


# ====================================================================== broken y-axis
def render_broken(chart, fig):
    """break_between_y(low, high): the matplotlib gallery's "broken axis" layout. The chart is drawn twice, on two
    panels that share x: the lower one shows up to `low`, the upper one from `high`; the edges between them are
    hidden and marked with short slanted lines. Nothing is worked out: each panel is the same drawing, cut."""
    low, high = chart._settings["y_break"]
    top, bottom = fig.subplots(2, 1, sharex=True)
    for ax in (top, bottom):
        ctx = chart._draw_panel(fig, ax, axes=[top, bottom])
    below, above = bottom.get_ylim(), top.get_ylim()
    _check_break(bottom, low, high)
    bottom.set_ylim(min(below), low)
    top.set_ylim(high, max(above))
    top.spines["bottom"].set_visible(False)
    bottom.spines["top"].set_visible(False)
    top.tick_params(axis="x", which="both", bottom=False, labelbottom=False)
    top.set_xlabel("")
    bottom.set_title("")
    top.set_ylabel("")
    if top.get_legend() is not None and bottom.get_legend() is not None:
        bottom.get_legend().remove()
    slant = dict(marker=[(-1, -0.5), (1, 0.5)], markersize=12, linestyle="none",
                 color=matplotlib.rcParams["axes.edgecolor"], mec=matplotlib.rcParams["axes.edgecolor"], mew=1,
                 clip_on=False)
    bottom.simplydata_break, top.simplydata_break = ("lower", low, high), ("upper", low, high)
    for ax, y in ((top, 0), (bottom, 1)):
        (mark,) = ax.plot([0, 1], [y, y], transform=ax.transAxes, **slant)
        mark.simplydata_decoration = True  # not data: get_numbers_drawn() leaves it out
    line = ("Note: a broken y-axis makes values on the two sides look closer than they are; say in the caption that "
            f"the part from {low:g} to {high:g} is left out.")
    chart_note(line, lambda _count, line=line: line)
    return [top, bottom], ctx


def drawn_values(ax) -> np.ndarray:
    """The y values drawn on a panel, read back as get_numbers_drawn() reads them: the ends of bars, bands and
    error bars, and the y of every other point."""
    from .._numbers_drawn import numbers_of_panel

    values = []
    for row in numbers_of_panel(ax, 0)[0]:
        for key in (("low", "high") if row["kind"] in ("bar", "band", "error bar", "stem", "rectangle") else ("y",)):
            if np.isfinite(row[key]):
                values.append(row[key])
    return np.asarray(values, dtype=float)


def _check_break(ax, low, high):
    """break_between_y(low, high) leaves out the part of the y-axis from low to high, so it must leave out no
    data, and each part must show some."""
    values = drawn_values(ax)
    inside = values[(values > low) & (values < high)]
    if len(inside):
        raise SimplydataError(
            f".break_between_y({low:g}, {high:g}) would hide {len(inside)} drawn value{'s' if len(inside) != 1 else ''} "
            f"between {low:g} and {high:g} (from {inside.min():g} to {inside.max():g}). Choose a break that no value "
            "falls in, or leave the break out.")
    if not (values <= low).any():
        raise SimplydataError(f".break_between_y({low:g}, {high:g}): no drawn value is at or below {low:g}, so the "
                              "lower part would be empty. Choose a higher first number.")
    if not (values >= high).any():
        raise SimplydataError(f".break_between_y({low:g}, {high:g}): no drawn value is at or above {high:g}, so the "
                              "upper part would be empty. Choose a lower second number.")


# ====================================================================== other scales
def _leave_out_missing_dates(ctx, axis):
    """use_scale_x("leave out missing dates"): the dates of the rows are set one step apart, so dates with no rows
    (weekends, closed days) leave no empty stretch (the gallery's "Custom tick formatter for time series" draws
    against the row number and writes each row's date). Here the data stay dates: a matplotlib function scale
    takes each date to its place among the dates of the rows (NumPy interp), and the ticks go on dates of rows."""
    from matplotlib import dates as mdates
    from matplotlib import ticker

    from .axes import _is_date_axis

    ax, last = ctx.ax, ctx.last
    axis_obj = ax.xaxis if axis == "x" else ax.yaxis
    word = f'use_scale_{axis}("{LEAVE_OUT_DATES}")'
    column = None if not last else last.get(axis)
    if not _is_date_axis(axis_obj) or column is None or last.get("table") is None:
        raise SimplydataError(f".{word} needs dates on the {axis}-axis, for example "
                              'chart.draw_lines(x="date", y="price").')
    dates = np.unique(np.asarray(axis_obj.convert_units(last["table"][column].dropna().to_numpy()), dtype=float))
    if len(dates) < 2:
        raise SimplydataError(f".{word} needs at least two different dates.")
    steps = np.arange(len(dates), dtype=float)

    def forward(values):
        return _stretch(values, dates, steps)

    def inverse(values):
        return _stretch(values, steps, dates)

    kept = axis_obj.get_major_formatter()  # set_xscale gives the axis plain number labels; the dates come back below
    (ax.set_xscale if axis == "x" else ax.set_yscale)("function", functions=(forward, inverse))
    (ax.set_xlim if axis == "x" else ax.set_ylim)(dates[0] - 0.5 * (dates[1] - dates[0]),
                                                  dates[-1] + 0.5 * (dates[-1] - dates[-2]))
    picked = ticker.MaxNLocator(nbins=8, integer=True).tick_values(0, len(dates) - 1)
    picked = [int(i) for i in picked if 0 <= i <= len(dates) - 1]
    locator = ticker.FixedLocator(dates[picked])
    axis_obj.set_major_locator(locator)
    # the ticks are written as dates again: a date look given before (write_ticks_x_as("31 Jan"), a DateFormatter)
    # stays; otherwise the short dates simplydata writes on every date axis (matplotlib ConciseDateFormatter)
    axis_obj.set_major_formatter(kept if isinstance(kept, mdates.DateFormatter)
                                 else mdates.ConciseDateFormatter(locator))
    axis_obj.simplydata_scale = LEAVE_OUT_DATES


def _stretch(values, known, to):
    """Straight lines between known places (NumPy interp), going on in the same steps beyond both ends."""
    values = np.asarray(values, dtype=float)
    inside = np.interp(values, known, to)
    low = to[0] + (values - known[0]) * (to[1] - to[0]) / (known[1] - known[0])
    high = to[-1] + (values - known[-1]) * (to[-1] - to[-2]) / (known[-1] - known[-2])
    return np.where(values < known[0], low, np.where(values > known[-1], high, inside))


def _set_other_scale(ctx, axis, scale):
    """use_scale_y("square root" / "logit" / "asinh"): matplotlib's function, logit and asinh scales."""
    from .axes import _values_on

    if scale == LEAVE_OUT_DATES:
        return _leave_out_missing_dates(ctx, axis)
    if axis == "z":  # use_scale_z (pilot fixes, 2026-12-03): matplotlib Axes3D.set_zscale
        from .more_charts import _need_3d

        _need_3d(ctx, "use_scale_z")
    ax = ctx.ax
    axis_obj = {"x": ax.xaxis, "y": ax.yaxis}.get(axis) or ax.zaxis
    values, name = _values_on(ctx, axis, step=f'.use_scale_{axis}("{scale}")')
    if values is not None:
        values = values[~np.isnan(values)]
        if scale == "square root" and (values < 0).any():
            raise SimplydataError(f'.use_scale_{axis}("square root") cannot show numbers below 0, and "{name}" has '
                                  f"{int((values < 0).sum())} of them. Remove them first, or use "
                                  f"use_log_scale_{axis}(through_zero=True).")
        if scale == "logit" and ((values <= 0) | (values >= 1)).any():
            raise SimplydataError(f'.use_scale_{axis}("logit") shows shares between 0 and 1 (not 0 or 1 '
                                  f'themselves), and "{name}" has values outside that.')
    setter = getattr(ax, f"set_{axis}scale")
    if scale == "square root":
        low, high = sorted(getattr(ax, f"get_{axis}lim")())
        setter("function", functions=(lambda v: np.sqrt(np.clip(v, 0, None)), np.square))
        getattr(ax, f"set_{axis}lim")(max(low, 0), high)
    else:
        setter(scale)
    axis_obj.simplydata_scale = scale  # read back by get_scales_drawn() as "square root" rather than "function"


# ====================================================================== background
def _background(ctx, colour):
    ctx.ax.set_facecolor(colour)


# ====================================================================== hexagon bins
def _draw_hexagon_bins(ctx, x, y, bins, transparency=None):
    """matplotlib hexbin: the dots counted in hexagons; hexagons with no dots are not drawn (mincnt=1)."""
    from . import _colour_scale as scales
    from .charts import _colour_bar, _frame, _remember

    table, n = _frame(ctx, x=x, y=y)
    rows = table[[n["x"], n["y"]]].apply(pd.to_numeric, errors="coerce").dropna()
    if not len(rows):
        raise SimplydataError(".draw_hexagon_bins() found no rows with numbers in both columns.")
    cmap = ((ctx.settings["colour_scale"]["map"] if scales.wanted(ctx.settings) else None)
            or cues.colour_map(ctx))
    hexagons = ctx.ax.hexbin(rows[n["x"]].to_numpy(float), rows[n["y"]].to_numpy(float), gridsize=bins, mincnt=1,
                             cmap=cmap, linewidths=0.2, edgecolors="face", alpha=opacity(transparency))
    ctx.ax.set_xlabel(n["x"])
    ctx.ax.set_ylabel(n["y"])
    _colour_bar(ctx, hexagons, "count")
    _remember(ctx, "hexagon_bins", table, n)


# ====================================================================== side densities
def side_densities(ctx, top, right, groups, x, y, many):
    """draw_side_histograms(drawn_as="density"): seaborn kdeplot on the two edges, one curve per group."""
    for _, part, colour in groups:
        kw = (dict(color=colour, fill=False, linewidth=1.5) if many
              else dict(color=colour, fill=True, alpha=0.8, linewidth=0))
        values_x = part[x].dropna().to_numpy(dtype=float)
        values_y = part[y].dropna().to_numpy(dtype=float)
        if len(np.unique(values_x)) > 1:
            sns.kdeplot(x=values_x, ax=top, **kw)
        if len(np.unique(values_y)) > 1:
            sns.kdeplot(y=values_y, ax=right, **kw)
    for side in (top, right):
        side.set_xlabel("")
        side.set_ylabel("")


# ====================================================================== time bars
def _draw_time_bars(ctx, start, end, y, colour, transparency=None):
    """matplotlib barh with left=: one bar from start to end on the row of each name, the first row at the top."""
    from .charts import _frame, _hue, _remember

    group, fixed = colour_role(ctx.data, colour)
    table, n = _frame(ctx, on_x=None, on_y="y", start=start, end=end, y=y, colour=group)
    rows = table.dropna(subset=[n["start"], n["end"], n["y"]])
    if not len(rows):
        raise SimplydataError(".draw_time_bars() found no rows with a start, an end and a name.")
    ax = ctx.ax
    names = [str(v) for v in pd.unique(rows[n["y"]])]
    ax.yaxis.update_units(np.array(names, dtype=object))  # the rows in the order of the table
    groups = [(None, rows)] if not n["colour"] else [(g, rows[rows[n["colour"]] == g])
                                                     for g in _hue(rows, n).get("hue_order") or
                                                     pd.unique(rows[n["colour"]].dropna())]
    colours = (palette_for(rows, n["colour"], ctx.settings) if n["colour"]
               else [default_colour(ctx.settings, fixed)])
    bw = cues.in_black_and_white(ctx)
    for i, ((name, part), shade) in enumerate(zip(groups, colours)):
        bars = ax.barh(part[n["y"]].astype(str).to_numpy(dtype=object), part[n["end"]] - part[n["start"]],
                       left=part[n["start"]], height=TIME_BAR_HEIGHT, color=shade, alpha=opacity(transparency),
                       label=None if name is None else str(name),
                       edgecolor=matplotlib.rcParams["axes.edgecolor"] if bw else None,
                       linewidth=0.6 if bw else 0)
        if bw and n["colour"]:
            for patch in bars.patches:
                cues.hatch(patch, cues.HATCHES[i % len(cues.HATCHES)])
    if not ax.yaxis_inverted():
        ax.invert_yaxis()  # the first row of the table at the top, as in a plan
    if isinstance(y, str):  # columns name the axes; lists of values leave them for label_x / label_y
        ax.set_ylabel(n["y"])
    if isinstance(start, str) and isinstance(end, str):
        ax.set_xlabel(f"{n['start']} to {n['end']}")
    if n["colour"]:
        ax.legend(title=n["colour"])
    _remember(ctx, "time_bars", rows, n, start=n["start"], end=n["end"])


# ====================================================================== share tiles (mosaic plot)
SHARE_TILE_GAP = 0.01  # the white space between the tiles, as a share of the chart (statsmodels mosaic gap=)


def _draw_share_tiles(ctx, x, colour, transparency=None):
    """statsmodels graphics.mosaicplot.mosaic on the chart's own axes (book gaps, batch A, F11): one column of tiles
    for each x group, its width that group's share of the rows, the tiles inside it as tall as the share of each
    colour group there. statsmodels counts and places the tiles; simplydata gives the colours and the legend."""
    from matplotlib.patches import Patch
    from statsmodels.graphics.mosaicplot import mosaic

    from .charts import _frame, _hue, _remember

    table, n = _frame(ctx, x=x, colour=colour)
    rows = table.dropna(subset=[n["x"], n["colour"]])
    if not len(rows):
        raise SimplydataError(f'.draw_share_tiles() found no rows with a value in both "{n["x"]}" and '
                              f'"{n["colour"]}".')
    data = pd.DataFrame({n["x"]: rows[n["x"]].astype(str).to_numpy(), n["colour"]: rows[n["colour"]].astype(str)
                        .to_numpy()})
    order = [str(v) for v in (_hue(rows, n).get("hue_order") or pd.unique(rows[n["colour"]]))]
    shades = dict(zip(order, palette_for(rows, n["colour"], ctx.settings)))
    alpha = opacity(transparency)
    mosaic(data, index=[n["x"], n["colour"]], ax=ctx.ax, gap=SHARE_TILE_GAP, axes_label=False,
           labelizer=lambda key: "", properties=lambda key: {"color": shades[key[1]], "alpha": alpha})
    centres = {}  # each x group's name under its column of tiles (statsmodels' own labels need two more axes)
    for patch in ctx.ax.patches:
        centres.setdefault(round(patch.get_x(), 12), patch.get_x() + patch.get_width() / 2)
    ctx.ax.set_xticks(sorted(centres.values()), labels=list(pd.unique(data[n["x"]])))
    ctx.ax.set_yticks([])
    ctx.ax.set_xlabel(f"{n['x']} (width: share of the rows)")
    ctx.ax.set_ylabel(f"share of each {n['colour']} group")
    ctx.ax.legend(handles=[Patch(color=shades[v], alpha=alpha, label=v) for v in order], title=n["colour"],
                  loc="upper left", bbox_to_anchor=(1.01, 1))  # beside the tiles: on them a tile's colour hides its key
    _remember(ctx, "share_tiles", rows, n)


# ====================================================================== shared circles (Venn diagram)
INSTALL_VENN = 'pip install "simplydata[venn]"   (or: conda install -c conda-forge matplotlib-venn)'


def _need_venn():
    try:
        import matplotlib_venn
    except ImportError:
        raise SimplydataError(".draw_shared_circles() draws with the package matplotlib-venn, which is not installed: "
                              f"{INSTALL_VENN}") from None
    return matplotlib_venn


def _draw_shared_circles(ctx, column, colour, transparency=None):
    """matplotlib-venn venn2 / venn3 on the chart's own axes (book gaps, batch B, S2): one circle for each colour
    group, holding the different values of column in that group; the overlaps hold the values the groups share.
    pandas gives each group's different values (unique); matplotlib-venn counts the regions, sizes the circles by
    the counts and writes the counts in."""
    venn = _need_venn()
    from .charts import _frame, _hue, _remember

    table, n = _frame(ctx, x=column, colour=colour)
    rows = table.dropna(subset=[n["x"], n["colour"]])
    order = [v for v in (_hue(rows, n).get("hue_order") or pd.unique(rows[n["colour"]]))]
    groups = [set(rows.loc[rows[n["colour"]] == g, n["x"]].unique().tolist()) for g in order]
    shades = list(palette_for(rows, n["colour"], ctx.settings))[:len(order)]
    draw = venn.venn2 if len(order) == 2 else venn.venn3
    alpha = opacity(transparency, normal=0.4)  # matplotlib-venn's own alpha when none is given
    diagram = draw(groups, set_labels=[str(g) for g in order], set_colors=shades, alpha=alpha, ax=ctx.ax)
    ctx.store["shared_circles"] = diagram
    _remember(ctx, "shared_circles", rows, n)


# ====================================================================== rectangles and circles
def _shape_colours(ctx, colour, transparency, hollow):
    shade = colour or ("grey" if cues.in_black_and_white(ctx) else default_colour(ctx.settings))
    alpha = 1 - (RECTANGLE_SEE_THROUGH if transparency is None else transparency)
    face = "none" if hollow else matplotlib.colors.to_rgba(shade, alpha)
    return dict(facecolor=face, edgecolor=shade, linewidth=1.5, zorder=2.2)


def _axis_number(ax, axis, value):
    """A date given for a place on a date axis becomes matplotlib's number for it (the axis's own converter)."""
    axis_obj = ax.xaxis if axis == "x" else ax.yaxis
    if _is_number(value):
        return float(value)
    return float(axis_obj.convert_units(value))


def _draw_rectangle(ctx, x_between, y_between, colour, transparency, hollow):
    """matplotlib patches.Rectangle, added with add_patch."""
    from matplotlib.patches import Rectangle

    ax = ctx.ax
    x0, x1 = (_axis_number(ax, "x", v) for v in x_between)
    y0, y1 = (_axis_number(ax, "y", v) for v in y_between)
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, **_shape_colours(ctx, colour, transparency, hollow)))
    ax.autoscale_view()


def _draw_circle(ctx, centre, radius, colour, transparency, hollow, hole=None, between=None):
    """matplotlib patches.Circle, added with add_patch (the radius in the units of the axes). hole= gives a ring
    (patches.Annulus, or a Wedge of that width with between=); between=[low, high] gives part of the circle, angles
    in degrees going round from the right: a slice (patches.Wedge), or with hollow=True an arc (patches.Arc)."""
    from matplotlib.patches import Annulus, Arc, Circle, Wedge

    ax = ctx.ax
    xy = (float(centre[0]), float(centre[1]))
    look = _shape_colours(ctx, colour, transparency, hollow)
    if between is not None and hollow and hole is None:
        shape = Arc(xy, 2 * radius, 2 * radius, theta1=between[0], theta2=between[1], edgecolor=look["edgecolor"],
                    linewidth=look["linewidth"], zorder=look["zorder"])
    elif between is not None:
        width = None if hole is None else radius * (1 - hole)
        shape = Wedge(xy, radius, between[0], between[1], width=width, **look)
    elif hole is not None:
        shape = Annulus(xy, radius, radius * (1 - hole), **look)
    else:
        shape = Circle(xy, float(radius), **look)
    ax.add_patch(shape)
    ax.autoscale_view()


def _draw_oval(ctx, centre, width, height, angle, colour, transparency, hollow):
    """draw_oval (matplotlib gaps, batch 5): matplotlib patches.Ellipse(centre, width, height, angle=), added with
    add_patch (in the units of the axes; the angle in degrees, anticlockwise)."""
    from matplotlib.patches import Ellipse

    ax = ctx.ax
    ax.add_patch(Ellipse((float(centre[0]), float(centre[1])), float(width), float(height), angle=float(angle),
                         **_shape_colours(ctx, colour, transparency, hollow)))
    ax.autoscale_view()


def _draw_polygon(ctx, corners, sides, centre, radius, colour, transparency, hollow):
    """draw_polygon (matplotlib gaps, batch 5): patches.Polygon through the corners given (closed), or
    patches.RegularPolygon(centre, numVertices=sides, radius=) for a shape with sides of the same length."""
    from matplotlib.patches import Polygon, RegularPolygon

    ax = ctx.ax
    look = _shape_colours(ctx, colour, transparency, hollow)
    if corners is not None:
        shape = Polygon([[float(x), float(y)] for x, y in corners], closed=True, **look)
    else:
        shape = RegularPolygon((float(centre[0]), float(centre[1])), numVertices=int(sides), radius=float(radius),
                               **look)
    ax.add_patch(shape)
    ax.autoscale_view()


# ====================================================================== residual dots, event lines
def _draw_residual_dots(ctx, x, y, colour, transparency=None):
    """seaborn residplot: what is left of y after a straight line on x, as dots, with a line at 0."""
    from .charts import _frame, _remember

    _, fixed = colour_role(ctx.data, colour)
    table, n = _frame(ctx, x=x, y=y)
    kw = dict(data=table, x=n["x"], y=n["y"], ax=ctx.ax, color=default_colour(ctx.settings, fixed))
    if transparency is not None:
        kw["scatter_kws"] = {"alpha": opacity(transparency)}
    sns.residplot(**kw)
    ctx.ax.set_ylabel(f"residual of {n['y']}")
    _remember(ctx, "residual_dots", table, n)


def _draw_event_lines(ctx, x, y, colour, thickness=None, transparency=None):
    """matplotlib eventplot: a short upright line at each value; with y= one row of lines for each group."""
    from .charts import _frame, _remember

    group, fixed = colour_role(ctx.data, colour)
    table, n = _frame(ctx, on_y="y", x=x, y=y, colour=group)
    ax = ctx.ax
    if n["y"] is None:
        names = [None]
        positions = [table[n["x"]].dropna().to_numpy()]
    else:
        names = [g for g in pd.unique(table[n["y"]].dropna())]
        positions = [table.loc[table[n["y"]] == g, n["x"]].dropna().to_numpy() for g in names]
    if n["colour"] and n["colour"] != n["y"]:
        raise SimplydataError(".draw_event_lines() colours the rows of y=; give colour= the same column as y=, or "
                              "one colour name.")
    if n["colour"]:
        colours = palette_for(table, n["y"], ctx.settings)
    else:
        colours = [default_colour(ctx.settings, fixed)] * len(names)
    ax.eventplot(positions, lineoffsets=list(range(len(names))), linelengths=EVENT_LINE_LENGTH, colors=colours,
                 linewidths=1.5 if thickness is None else thickness, alpha=opacity(transparency))
    if n["y"] is not None:
        ax.set_yticks(range(len(names)), labels=[str(g) for g in names])
        ax.set_ylabel(n["y"])
    else:
        ax.set_yticks([])
    ax.set_xlabel(n["x"])
    _remember(ctx, "event_lines", table, n)


# ====================================================================== 3D bars
def _places(values):
    """The places of a column along a 3D axis: numbers as they are; names at 0, 1, 2 ... (with the names)."""
    if pd.api.types.is_numeric_dtype(values) and not pd.api.types.is_bool_dtype(values):
        return values.to_numpy(dtype=float), None
    names = [str(v) for v in pd.unique(values.dropna())]
    where = {name: i for i, name in enumerate(names)}
    return values.astype(str).map(where).to_numpy(dtype=float), names


def _gap(places):
    unique = np.unique(places[np.isfinite(places)])
    return float(np.min(np.diff(unique))) if len(unique) > 1 else 1.0


def _draw_bars_3d(ctx, x, y, z, colour, transparency=None):
    """matplotlib Axes3D.bar3d: one bar for each row, standing on 0 at its x and y."""
    from .charts import _frame, _remember

    _, fixed = colour_role(ctx.data, colour)
    table, n = _frame(ctx, x=x, y=y, z=z)
    rows = table.dropna(subset=[n["x"], n["y"], n["z"]])
    if rows.duplicated(subset=[n["x"], n["y"]]).any():
        raise SimplydataError(f'.draw_bars_3d() draws one bar for each place, but some places ({n["x"]} and '
                              f'{n["y"]}) have more than one row. Find one number for each first, for example with '
                              f'table.find_total_of("{n["z"]}", for_each_group_in=["{n["x"]}", "{n["y"]}"]).')
    xs, x_names = _places(rows[n["x"]])
    ys, y_names = _places(rows[n["y"]])
    heights = rows[n["z"]].to_numpy(dtype=float)
    width, depth = BAR_3D_WIDTH * _gap(xs), BAR_3D_WIDTH * _gap(ys)
    ax = ctx.ax
    shade = default_colour(ctx.settings, fixed)
    bars = ax.bar3d(xs - width / 2, ys - depth / 2, np.zeros(len(heights)), width, depth, heights, color=shade,
                    alpha=opacity(transparency), shade=True)
    bars.simplydata_bars_3d = len(heights)  # read back as bars by get_numbers_drawn(), six faces each
    for axis, names, label in ((ax.xaxis, x_names, n["x"]), (ax.yaxis, y_names, n["y"])):
        if names is not None:
            axis.set_ticks(range(len(names)), labels=names)
    ax.set_xlabel(n["x"])
    ax.set_ylabel(n["y"])
    ax.set_zlabel(n["z"])
    line = ("Note: 3D bars hide each other and their heights are hard to read from the side; a heat map "
            "(chart.draw_heatmap) shows the same numbers more plainly.")
    chart_note(line, lambda _count, line=line: line)
    _remember(ctx, "bars_3d", rows, n)


# ====================================================================== the words
class ExtraChartWords:
    """More chart words."""

    # -------------------------------------------------------------- axes
    @friendly
    def break_between_y(self: _Same, low, high) -> _Same:
        """Leave out the part of the y-axis between two values, with break marks.
        shops = sdata.table({"shop": ["North", "South", "Harbour"], "sales": [12, 18, 240]})
        chart = sdata.chart(shops)
        chart.draw_bars(x="shop", y="sales")
        chart.break_between_y(30, 200)

        The chart is drawn on two panels that share the x-axis: the lower one up to low, the upper one
        from high. Use it when one value is far above the others; say in the caption what is left out.
        Pictures only: a web page (.html) cannot break an axis.
        """
        example = "chart.break_between_y(50, 500)"
        for name, value in (("low", low), ("high", high)):
            if not _is_number(value):
                raise SimplydataError(f".break_between_y() needs two numbers, but {name} is {value!r}.\n"
                                      f"For example {example}")
        if not low < high:
            raise SimplydataError(f".break_between_y({low!r}, {high!r}): the low end comes first, and the two must "
                                  f"differ.\nWrite chart.break_between_y({high!r}, {low!r}).")
        if self._settings.get("projection") is not None or self._settings.get("split"):
            raise SimplydataError(".break_between_y() works on a flat chart with one panel, not on round or 3D charts "
                                  "or charts split into panels.")
        return self._set(y_break=(float(low), float(high)))

    def _scale_word(self, axis, scale):
        word = f"use_scale_{axis}"
        from .mpl_gaps import formula_scale, is_formula

        if is_formula(scale):  # use_scale_x(sdata.formula("x**0.5")): matplotlib's "function" scale
            if axis == "z":
                raise SimplydataError('use_scale_z takes "square root", "logit" or "asinh"; a formula scale is for '
                                      'x and y: chart.use_scale_y(sdata.formula("x**0.5")).')
            self._remember_for_undo(word)
            self._steps = [s for s in self._steps if s.name not in (f"log_scale_{axis}", f"log_scale_{axis}_check")]
            return self._replace(f"scale_{axis}", "axes", formula_scale, axis=axis, formula=scale)
        plain = " ".join(scale.strip().lower().split()) if isinstance(scale, str) else None
        if plain in ("even", "linear"):  # reflex names #8 (Manish 2026-12-02): the way back to an evenly spaced scale
            if plain == "linear":  # matplotlib's and ggplot's name
                from .._errors import other_value_note

                other_value_note("scale", "linear", "even")
            self._remember_for_undo(word)
            self._steps = [s for s in self._steps
                           if s.name not in (f"log_scale_{axis}", f"log_scale_{axis}_check", f"scale_{axis}")]
            self._cache = None
            return self
        if isinstance(scale, str) and " ".join(scale.strip().lower().split()) in OTHER_SCALES + (LEAVE_OUT_DATES,):
            scale = " ".join(scale.strip().lower().split())
        elif isinstance(scale, str) and scale.strip().lower() in ("log", "logarithmic"):
            raise SimplydataError(f"For a log scale, use chart.use_log_scale_{axis}() (and through_zero=True for "
                                  "a log scale that also shows 0 and numbers below it).")
        dates = (LEAVE_OUT_DATES,) if axis != "z" else ()  # a 3D height of dates is not drawn
        self._check_choice(word, "scale", scale, ("even",) + OTHER_SCALES + dates)
        self._remember_for_undo(word)
        # one scale for an axis: this one replaces a log scale
        self._steps = [s for s in self._steps if s.name not in (f"log_scale_{axis}", f"log_scale_{axis}_check")]
        return self._replace(f"scale_{axis}", "axes", _set_other_scale, axis=axis, scale=scale)

    @friendly
    def use_scale_x(self: _Same, scale) -> _Same:
        """Another scale on the x-axis: "square root", "logit" or "asinh". chart.use_scale_x("square root")
        (with chart.draw_dots(x="hours", y="marks") on sdata.get_example("marks"))

        "even" is the ordinary, evenly spaced scale: chart.use_scale_x("even") takes back a log scale or another
        scale ("linear", matplotlib's name, works too).

        "square root" spreads out small numbers (counts); "logit" spreads out shares near 0 and 1;
        "asinh" is like a log scale that also shows 0 and numbers below it (matplotlib asinh scale). Pictures only.
        A square root scale puts each number at its square root, a logit scale each share p at log(p / (1 - p)).
        A formula of one letter is a scale of your own: chart.use_scale_x(sdata.formula("x**0.5")) (matplotlib's
        "function" scale; the way back comes from SymPy solve, so the formula must go one way only over the data).
        "leave out missing dates" sets the dates of the rows one step apart, so days with no rows (weekends,
        closed days) leave no empty stretch: chart.use_scale_x("leave out missing dates") after
        chart.draw_lines(x="date", y="price").
        """
        return self._scale_word("x", scale)

    @friendly
    def use_scale_y(self: _Same, scale) -> _Same:
        """Another scale on the y-axis: "square root", "logit" or "asinh". chart.use_scale_y("square root")
        (with chart.draw_dots(x="hours", y="marks") on sdata.get_example("marks"))

        "even" is the ordinary, evenly spaced scale: chart.use_scale_y("even") takes back a log scale or another
        scale ("linear", matplotlib's name, works too).

        "square root" spreads out small numbers (counts); "logit" spreads out shares near 0 and 1;
        "asinh" is like a log scale that also shows 0 and numbers below it. Pictures only.
        A square root scale puts each number at its square root, a logit scale each share p at log(p / (1 - p)).
        A formula of one letter is a scale of your own, as on use_scale_x: chart.use_scale_y(sdata.formula("x**0.5")).
        "leave out missing dates" works on a y-axis of dates as on use_scale_x.
        """
        return self._scale_word("y", scale)

    @friendly
    def use_background_colour(self: _Same, colour) -> _Same:
        """The colour behind the plot area. chart.use_background_colour("ivory")
        (with chart.draw_dots(x="hours", y="marks") on sdata.get_example("marks"))

        Any colour name or code ("#f5f5f0"); the page around the chart stays white. A web page uses it too.
        """
        if not (isinstance(colour, str) and matplotlib.colors.is_color_like(colour)):
            raise SimplydataError(f'.use_background_colour() needs a colour name, such as "ivory" or "#f5f5f0", not '
                                  f"{colour!r}.")
        return self._replace("background_colour", "axes", _background, colour=colour)

    use_background_color = use_background_colour  # American spelling, same word

    # -------------------------------------------------------------- chart types
    @friendly(others={"gridsize": "with_bins"})
    def draw_hexagon_bins(self: _Same, x=None, y=None, with_bins=HEXAGONS_ACROSS, transparency=None) -> _Same:
        """Many dots counted in hexagons: the lighter (yellower), the more dots.
        chart = sdata.chart(sdata.get_example("marks"))
        chart.draw_hexagon_bins(x="hours", y="height")

        with_bins=20 makes about 20 hexagons across; hexagons with no dots are left out. A colour bar
        says how many dots each colour stands for. Use it when dots would cover each other.
        """
        transparency = check_transparency("draw_hexagon_bins", transparency)
        if x is None or y is None:
            raise SimplydataError('.draw_hexagon_bins() needs x= and y=, for example '
                                  'chart.draw_hexagon_bins(x="hours", y="height").')
        if isinstance(with_bins, bool) or not isinstance(with_bins, (int, np.integer)) or not 3 <= with_bins <= 200:
            raise SimplydataError(f"with_bins= in .draw_hexagon_bins() is how many hexagons go across, a whole number "
                                  f"from 3 to 200 such as with_bins=20, not {with_bins!r}.")
        check(self._data, x=x, y=y)
        from .charts import _check_numbers

        _check_numbers(self._data, "draw_hexagon_bins", x=x, y=y)
        self._need_axes("draw_hexagon_bins")
        return self._add("draw_hexagon_bins", "draw", _draw_hexagon_bins, x=x, y=y, bins=int(with_bins),
                         transparency=transparency)

    @friendly(others={"begin": "start", "finish": "end", "stop": "end"})
    def draw_time_bars(self: _Same, start=None, end=None, y=None, colour=None, transparency=None) -> _Same:
        """A bar from a start to an end on each row, as in a plan or a timeline.
        chart.draw_time_bars(start=[1, 3, 6], end=[4, 7, 9], y=["plan", "build", "test"])

        start= and end= are columns of dates (or numbers), or lists; y= names the row each bar goes on
        (the first row of the table at the top). Several bars can share a row. colour= a column of groups gives each
        group its own colour, or colour="teal" one colour.
        """
        transparency = check_transparency("draw_time_bars", transparency)
        if start is None or end is None or y is None:
            raise SimplydataError('.draw_time_bars() needs start=, end= and y=, for example '
                                  'chart.draw_time_bars(start="start", end="end", y="task").')
        group, _ = colour_role(self._data, colour)
        check(self._data, start=start, end=end, y=y, colour=group)
        data = self._data
        if isinstance(start, str) and isinstance(end, str):
            first, last = data[start], data[end]
            dates = [pd.api.types.is_datetime64_any_dtype(c) for c in (first, last)]
            numbers_ = [pd.api.types.is_numeric_dtype(c) and not pd.api.types.is_bool_dtype(c) for c in (first, last)]
            if not (all(dates) or all(numbers_)):
                raise SimplydataError(f'.draw_time_bars() needs start= and end= both dates or both numbers, but "{start}" '
                                      f'and "{end}" are not. Turn text into dates first with '
                                      f'table.turn_into_dates("{start}").')
            backwards = int((last < first).sum())
            if backwards:
                raise SimplydataError(f'.draw_time_bars(): {backwards} row{"s" if backwards != 1 else ""} end before '
                                      f'{"they start" if backwards != 1 else "it starts"} ("{end}" is before '
                                      f'"{start}"). Fix or remove those rows first.')
        self._need_axes("draw_time_bars")
        return self._add("draw_time_bars", "draw", _draw_time_bars, start=start, end=end, y=y, colour=colour,
                         transparency=transparency)

    def _between(self, word, name, between, example):
        if between is None or isinstance(between, (str, bytes)) or not is_listlike(between) or len(between) != 2:
            raise SimplydataError(f".{word}() needs {name}=[low, high], two numbers, not {between!r}.\n"
                                  f"For example chart.{example}")
        low, high = between
        if not (_is_place(low) and _is_place(high)):
            raise SimplydataError(f".{word}() needs numbers (or dates) in {name}=, not {between!r}.\n"
                                  f"For example chart.{example}")
        try:
            wrong = not low < high
        except TypeError:
            raise SimplydataError(f".{word}() needs both ends of {name}= of the same kind.") from None
        if wrong:
            raise SimplydataError(f".{word}({name}=[{low!r}, {high!r}]): the low end comes first, and the two must "
                                  "differ.")
        return [low, high]

    @friendly
    def draw_rectangle(self: _Same, x_between=None, y_between=None, colour=None, transparency=None,
                       hollow=False) -> _Same:
        """A rectangle on the chart, to mark an area. chart.draw_rectangle(x_between=[4, 6], y_between=[60, 80])
        (with chart.draw_dots(x="hours", y="marks") on sdata.get_example("marks"))

        It is filled see-through, so the marks under it still show; hollow=True draws only its outline.
        colour= one colour name; transparency= from 0 (solid) to 1.
        """
        example = "draw_rectangle(x_between=[4, 6], y_between=[60, 80])"
        x_between = self._between("draw_rectangle", "x_between", x_between, example)
        y_between = self._between("draw_rectangle", "y_between", y_between, example)
        _check_colour_name("draw_rectangle", colour)
        transparency = check_transparency("draw_rectangle", transparency)
        cues.check_switch("draw_rectangle", "hollow", hollow)
        return self._add("draw_rectangle", "extra", _draw_rectangle, x_between=x_between, y_between=y_between,
                         colour=colour, transparency=transparency, hollow=hollow)

    @friendly(others={"center": "centre", "r": "radius"})
    def draw_circle(self: _Same, centre=None, radius=None, colour=None, transparency=None, hollow=False, hole=None,
                    between=None) -> _Same:
        """A circle on the chart, to mark a place. chart.draw_circle(centre=[5, 70], radius=1)
        (with chart.draw_dots(x="hours", y="marks") on sdata.get_example("marks"))

        centre=[x, y] and radius= are in the units of the axes, so the circle looks round only when one
        unit is as long on both axes (chart.use_true_shape()). hollow=True draws only its outline.
        hole=0.5 leaves the middle empty (0.5 of the radius), a ring, as draw_pie(hole=) (matplotlib Annulus).
        between=[0, 90] draws only that part of the circle, the angles in degrees from low to high, going round
        from the right: a slice (matplotlib Wedge), or with hollow=True an arc (matplotlib Arc):
          chart.draw_circle(centre=[5, 70], radius=1, between=[0, 90], hollow=True)
        """
        example = "draw_circle(centre=[5, 70], radius=1)"
        if (centre is None or isinstance(centre, (str, bytes)) or not is_listlike(centre) or len(centre) != 2
                or not all(_is_number(v) for v in centre)):
            raise SimplydataError(f".draw_circle() needs centre=[x, y], two numbers, not {centre!r}.\n"
                                  f"For example chart.{example}")
        if not _is_number(radius) or radius <= 0:
            raise SimplydataError(f".draw_circle() needs radius=, a number bigger than 0, not {radius!r}.\n"
                                  f"For example chart.{example}")
        _check_colour_name("draw_circle", colour)
        transparency = check_transparency("draw_circle", transparency)
        cues.check_switch("draw_circle", "hollow", hollow)
        from .more_charts import check_hole

        hole = check_hole(hole, "draw_circle")
        more = {} if hole is None else {"hole": hole}
        if between is not None:
            if (isinstance(between, (str, bytes)) or not is_listlike(between) or len(between) != 2
                    or not all(_is_number(v) for v in between) or not between[0] < between[1]):
                raise SimplydataError(".draw_circle() needs between= as [low, high], two angles in degrees with low "
                                      f"below high, such as between=[0, 90], not {between!r}.\n"
                                      "For example chart.draw_circle(centre=[5, 70], radius=1, between=[0, 90])")
            if between[1] - between[0] > 360:
                raise SimplydataError(f"between={list(between)!r} in .draw_circle() goes round more than once (more "
                                      "than 360 degrees). Leave out between= for the whole circle.")
            more["between"] = [float(v) for v in between]
        return self._add("draw_circle", "extra", _draw_circle, centre=[float(v) for v in centre],
                         radius=float(radius), colour=colour, transparency=transparency, hollow=hollow, **more)

    @friendly
    def draw_oval(self: _Same, centre=None, width=None, height=None, angle=0, colour=None, transparency=None,
                  hollow=False) -> _Same:
        """An oval (an ellipse) on the chart, to mark a place. chart.draw_oval(centre=[5, 70], width=2, height=10)
        (with chart.draw_dots(x="hours", y="marks") on sdata.get_example("marks"))

        centre=[x, y], width= (across) and height= (up) are in the units of the axes; angle=30 turns it 30 degrees
        anticlockwise. colour=, transparency= and hollow=True as on draw_circle (matplotlib patches.Ellipse):
          chart.draw_oval(centre=[5, 70], width=2, height=10, angle=30)
        """
        example = "draw_oval(centre=[5, 70], width=2, height=10)"
        if (centre is None or isinstance(centre, (str, bytes)) or not is_listlike(centre) or len(centre) != 2
                or not all(_is_number(v) for v in centre)):
            raise SimplydataError(f".draw_oval() needs centre=[x, y], two numbers, not {centre!r}.\n"
                                  f"For example chart.{example}")
        for name, value in (("width", width), ("height", height)):
            if not _is_number(value) or value <= 0:
                raise SimplydataError(f".draw_oval() needs {name}=, a number bigger than 0, not {value!r}.\n"
                                      f"For example chart.{example}")
        if not _is_number(angle):
            raise SimplydataError(f".draw_oval() needs angle= in degrees, such as angle=30, not {angle!r}.")
        _check_colour_name("draw_oval", colour)
        transparency = check_transparency("draw_oval", transparency)
        cues.check_switch("draw_oval", "hollow", hollow)
        return self._add("draw_oval", "extra", _draw_oval, centre=[float(v) for v in centre], width=float(width),
                         height=float(height), angle=float(angle), colour=colour, transparency=transparency,
                         hollow=hollow)

    @friendly
    def draw_polygon(self: _Same, corners=None, sides=None, centre=None, radius=None, colour=None, transparency=None,
                     hollow=False) -> _Same:
        """A shape with straight sides (a polygon) on the chart. chart.draw_polygon(corners=[[1, 40], [3, 80], [5, 50]])
        (with chart.draw_dots(x="hours", y="marks") on sdata.get_example("marks"))

        corners=[[x, y], ...] are its corners in order, three or more, in the units of the axes; the last joins the
        first (matplotlib patches.Polygon). Or sides=6 with centre=[x, y] and radius= draws a shape whose sides are
        all the same length, its corners radius away from the centre (matplotlib patches.RegularPolygon):
          chart.draw_polygon(sides=6, centre=[5, 70], radius=1)
        colour=, transparency= and hollow=True as on draw_circle.
        """
        if corners is not None and (sides is not None or centre is not None or radius is not None):
            raise SimplydataError(".draw_polygon() takes corners=, or sides= with centre= and radius=, not both. "
                                  "For example chart.draw_polygon(corners=[[1, 40], [3, 80], [5, 50]]) or "
                                  "chart.draw_polygon(sides=6, centre=[5, 70], radius=1).")
        if corners is not None:
            if (isinstance(corners, (str, bytes)) or not is_listlike(corners) or len(corners) < 3
                    or not all(is_listlike(c) and not isinstance(c, (str, bytes)) and len(c) == 2
                               and all(_is_number(v) for v in c) for c in corners)):
                raise SimplydataError(".draw_polygon() needs corners= as a list of three or more [x, y] places, "
                                      "such as corners=[[1, 40], [3, 80], [5, 50]].")
            corners = [[float(x), float(y)] for x, y in corners]
        else:
            if sides is None:
                raise SimplydataError(".draw_polygon() needs corners=[[x, y], ...], or sides= with centre= and "
                                      "radius=, for example chart.draw_polygon(sides=6, centre=[5, 70], radius=1).")
            if isinstance(sides, bool) or not isinstance(sides, int) or sides < 3:
                raise SimplydataError(f".draw_polygon() needs sides= a whole number, 3 or more, not {sides!r}.")
            if (centre is None or isinstance(centre, (str, bytes)) or not is_listlike(centre) or len(centre) != 2
                    or not all(_is_number(v) for v in centre)):
                raise SimplydataError(".draw_polygon(sides=...) needs centre=[x, y], two numbers, such as "
                                      "chart.draw_polygon(sides=6, centre=[5, 70], radius=1).")
            if not _is_number(radius) or radius <= 0:
                raise SimplydataError(".draw_polygon(sides=...) needs radius=, a number bigger than 0, such as "
                                      "chart.draw_polygon(sides=6, centre=[5, 70], radius=1).")
            centre, radius = [float(v) for v in centre], float(radius)
        _check_colour_name("draw_polygon", colour)
        transparency = check_transparency("draw_polygon", transparency)
        cues.check_switch("draw_polygon", "hollow", hollow)
        return self._add("draw_polygon", "extra", _draw_polygon, corners=corners, sides=sides, centre=centre,
                         radius=radius, colour=colour, transparency=transparency, hollow=hollow)

    @friendly
    def draw_share_tiles(self: _Same, x=None, colour=None, transparency=None) -> _Same:
        """Tiles that show how the groups of one column split into the groups of another (a mosaic plot).
        chart = sdata.chart(sdata.get_example("clinic"))
        chart.draw_share_tiles(x="ward", colour="infected")

        Each group of x= is a column of tiles: its width is that group's share of the rows, and the
        tiles inside it are as tall as the share of each colour= group there. So a wide column is a big
        group, and tiles at different heights from column to column can be a sign that the two columns are linked
        (chance alone gives small differences too; compare_counts_of tests it). Drawn by statsmodels graphics.mosaicplot.mosaic on the chart (as R
        mosaicplot()); rows with an empty cell in either column are left out. colour= is a column of
        groups. For a third column, draw one chart for each of its groups:
        chart.draw_one_chart_for_each_group_in("age_group").
        Other names: mosaic plot, draw_mosaic, mosaicplot.
        """
        word = "draw_share_tiles"
        transparency = check_transparency(word, transparency)
        example = 'chart.draw_share_tiles(x="ward", colour="infected") (with sdata.get_example("clinic"))'
        if is_listlike(x) and not isinstance(x, str):
            raise SimplydataError(f".{word}() takes one column in x= and one in colour=. For a third column, draw "
                                  "one chart for each of its groups, for example "
                                  f'chart.{word}(x="ward", colour="infected").draw_one_chart_for_each_group_in('
                                  '"age_group").')
        if not isinstance(x, str):
            raise SimplydataError(f".{word}() needs x= as a column of groups in quotes.\nFor example {example}.")
        if colour is None:
            raise SimplydataError(f".{word}() needs colour= as a second column of groups: the tiles show how each x "
                                  f"group splits into them.\nFor example {example}.")
        group, _ = colour_role(self._data, colour)
        if not isinstance(group, str):
            raise SimplydataError(f".{word}() needs colour= as a group column, such as colour=\"infected\", not one "
                                  f"colour: each colour stands for one of its groups.\nFor example {example}.")
        if group == x:
            raise SimplydataError(f".{word}() needs two different columns in x= and colour=.\nFor example {example}.")
        check(self._data, x=x, colour=group)
        self._need_axes(word)
        return self._add(word, "draw", _draw_share_tiles, x=x, colour=colour, transparency=transparency)

    @friendly
    def draw_shared_circles(self: _Same, column=None, colour=None, transparency=None) -> _Same:
        """Circles that show which values two or three groups share (a Venn diagram).
        clubs = sdata.table({"pupil": ["Asha", "Ben", "Chen", "Dina", "Chen", "Dina", "Emil"],
                             "club": ["chess", "chess", "chess", "chess", "music", "music", "music"]})
        chart = sdata.chart(clubs)
        chart.draw_shared_circles("pupil", colour="club")

        Each group of colour= is a circle holding the different values of the column in that group (here the
        pupils in each club); where circles overlap are the values the groups share, and each part has its
        count written in. The sizes follow the counts (for three groups, as near as circles allow). Drawn by
        matplotlib-venn (venn2, venn3) on the chart, from the different values pandas or Polars find in each
        group; rows with an empty cell are left out. 2 or 3 groups; more stop with advice. Needs the extra
        simplydata[venn] (pip install "simplydata[venn]"). transparency= as the other draw_ words (0.6 by default,
        matplotlib-venn's own, so the overlaps show). Other names: Venn diagram, venn2, venn3, draw_venn.
        """
        word = "draw_shared_circles"
        transparency = check_transparency(word, transparency)
        example = 'chart.draw_shared_circles("fruit", colour="shop") (with sdata.get_example("fruit"))'
        if not isinstance(column, str):
            raise SimplydataError(f".{word}() needs the column of values in quotes first.\nFor example {example}.")
        if colour is None:
            raise SimplydataError(f".{word}() needs colour= as a column of groups: each group is one circle.\n"
                                  f"For example {example}.")
        group, _ = colour_role(self._data, colour)
        if not isinstance(group, str):
            raise SimplydataError(f".{word}() needs colour= as a group column, such as colour=\"shop\", not one "
                                  f"colour: each circle stands for one of its groups.\nFor example {example}.")
        if group == column:
            raise SimplydataError(f".{word}() needs two different columns: the values, and colour= for the groups.\n"
                                  f"For example {example}.")
        check(self._data, x=column, colour=group)
        _need_venn()
        groups = self._data[[column, group]].dropna()[group].unique()  # as drawn: rows with an empty cell left out
        if len(groups) not in (2, 3):
            raise SimplydataError(f'.{word}() draws 2 or 3 groups, and "{group}" has {len(groups)}. Keep two or three '
                                  f'of them first (table.keep_rows_where("{group}", is_one_of=[...])), or count the '
                                  f'different values of each group with table.count_different_values_in("{column}", '
                                  f'for_each_group_in="{group}").')
        print(f'Circles: the different values of "{column}" in each "{group}" group, the overlaps the values they '
              "share, with the counts written in (matplotlib-venn venn2 / venn3; sizes follow the counts).")
        self._need_axes(word)
        return self._add(word, "draw", _draw_shared_circles, column=column, colour=colour, transparency=transparency)

    @friendly
    def draw_residual_dots(self: _Same, x=None, y=None, colour=None, transparency=None) -> _Same:
        """What is left of y after a straight line on x, as dots round a line at 0.
        chart = sdata.chart(sdata.get_example("marks"))
        chart.draw_residual_dots(x="hours", y="marks")

        If the dots show a pattern (a curve, a fan), a straight line does not fit well. colour= one
        colour name.
        """
        transparency = check_transparency("draw_residual_dots", transparency)
        if x is None or y is None:
            raise SimplydataError('.draw_residual_dots() needs x= and y=, for example '
                                  'chart.draw_residual_dots(x="hours", y="marks").')
        _check_colour_name("draw_residual_dots", colour)
        check(self._data, x=x, y=y)
        from .charts import _check_numbers

        _check_numbers(self._data, "draw_residual_dots", x=x, y=y)
        self._need_axes("draw_residual_dots")
        return self._add("draw_residual_dots", "draw", _draw_residual_dots, x=x, y=y, colour=colour,
                         transparency=transparency)

    @friendly
    def draw_event_lines(self: _Same, x=None, y=None, colour=None, thickness=None, transparency=None) -> _Same:
        """A short upright line at each value, so every time something happened shows.
        chart = sdata.chart(sdata.get_example("marks"))
        chart.draw_event_lines(x="hours", y="class")

        y="class" draws one row of lines for each group; without y= all lines are on one row.
        colour= the same column as y= (each row its own colour) or one colour name.
        transparency=0.5 makes the lines half see-through (0 is solid), as the other draw_ words do.
        """
        thickness = check_thickness("draw_event_lines", thickness)
        transparency = check_transparency("draw_event_lines", transparency)
        if x is None:
            raise SimplydataError('.draw_event_lines() needs x=, for example chart.draw_event_lines(x="hours").')
        group, _ = colour_role(self._data, colour)
        check(self._data, x=x, y=y, colour=group)
        self._need_axes("draw_event_lines")
        return self._add("draw_event_lines", "draw", _draw_event_lines, x=x, y=y, colour=colour, thickness=thickness,
                         **({} if transparency is None else {"transparency": transparency}))

    @friendly
    def draw_bars_3d(self: _Same, x=None, y=None, z=None, colour=None, transparency=None, drawn_as="bars",
                     with_bins=None) -> _Same:
        """Bars standing in a 3D box: one bar for each row, as high as z.
        chart = sdata.chart(sdata.get_example("weather"))
        chart.draw_bars_3d(x="month", y="city", z="rain")

        x= and y= are where each bar stands (numbers, or names along the axis), z= its height. Each
        place needs one row. 3D bars hide each other: a heat map is often clearer.
        drawn_as="flat bars" draws one flat bar chart for each y, standing one behind the other, each in its own
        colour (matplotlib Axes3D.bar with zdir="y").
        with_bins=10, without z=, counts the rows in each square of 10 ranges of x and 10 of y and draws a bar as
        high as the count: a histogram of two columns (NumPy histogram2d, matplotlib Axes3D.bar3d).
        """
        transparency = check_transparency("draw_bars_3d", transparency)
        from .gallery_3d_flow import _draw_flat_bars_3d, _draw_histogram_3d, check_bars_3d  # gallery batches 5-6

        bins = check_bars_3d(z, drawn_as, with_bins)
        if bins is not None:
            if x is None or y is None:
                raise SimplydataError('.draw_bars_3d(with_bins=) needs x= and y=, for example '
                                      'chart.draw_bars_3d(x="hours", y="marks", with_bins=10).')
            _check_colour_name("draw_bars_3d", colour)
            check(self._data, x=x, y=y)
            from .charts import _check_numbers

            _check_numbers(self._data, "draw_bars_3d", x=x, y=y)
            self._need_axes("draw_bars_3d", "3d")
            return self._add("draw_bars_3d", "draw", _draw_histogram_3d, x=x, y=y, bins=bins, colour=colour,
                             transparency=transparency)
        if x is None or y is None or z is None:
            raise SimplydataError('.draw_bars_3d() needs x=, y= and z=, for example '
                                  'chart.draw_bars_3d(x="class", y="subject", z="marks").')
        _check_colour_name("draw_bars_3d", colour)
        check(self._data, x=x, y=y, z=z)
        from .charts import _check_numbers

        _check_numbers(self._data, "draw_bars_3d", z=z)
        self._need_axes("draw_bars_3d", "3d")
        draw = _draw_flat_bars_3d if drawn_as == "flat bars" else _draw_bars_3d
        return self._add("draw_bars_3d", "draw", draw, x=x, y=y, z=z, colour=colour,
                         transparency=transparency)
