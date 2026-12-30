"""matplotlib gallery, batches 5 and 6 (names approved by Manish on 2026-11-29): 3D charts, triangle meshes, vector
fields (flow arrows) and specialty charts.

The new words are in Gallery56Words (part of Chart). The options these batches add to words that already existed
(draw_surface, draw_contour, draw_lines_3d, draw_dots_3d, draw_bars_3d, draw_polar, draw_heatmap, draw_dots,
draw_bars, draw_error_bars, write_note, look_from) are checked and drawn by the functions here, so the words keep
only a line or two each.
"""

from __future__ import annotations

import math
import numbers

import matplotlib
import numpy as np
import pandas as pd

from .._data import frame_for, is_listlike
from .._errors import SimplydataError, column_error, friendly
from .._memory_guard import need_memory
from .._typing import _Same
from . import _colour_scale as scales
from . import second_cues as cues
from ._helpers import (check, check_thickness, check_transparency, colour_role, default_colour, opacity, palette_for,
                       whole_levels)

THREE_D = "3d"


def _is_number(v) -> bool:
    return isinstance(v, numbers.Real) and not isinstance(v, bool) and math.isfinite(float(v))


def _charts():
    from . import charts  # the chart words build on charts.py; imported when drawing, as more_charts.py does

    return charts


def _colour_bar(ctx, mappable, label=None, **kw):
    return _charts()._colour_bar(ctx, mappable, label, **kw)


def _label_axes(ax, n, z=True):
    ax.set_xlabel(n["x"])
    ax.set_ylabel(n["y"])
    if z:
        ax.set_zlabel(n["z"])


def _scale(ctx, values, word, normal="viridis"):
    """(cmap, norm, extend) for a colour scale over these values: chart.use_colour_scale(...) or the usual map."""
    from matplotlib import colors as mcolors

    if scales.wanted(ctx.settings):
        cmap, norm, extend, _ = scales.scale_for(ctx, values, word)
        return cmap, norm, extend
    finite = np.asarray(values, dtype=float)
    finite = finite[np.isfinite(finite)]
    low, high = (float(finite.min()), float(finite.max())) if len(finite) else (0.0, 1.0)
    cmap = matplotlib.colormaps[cues.colour_map(ctx, normal)]
    return cmap, mcolors.Normalize(low, high), "neither"


def _bar_extend(extend):
    return {"extend": extend} if extend != "neither" else {}


# ====================================================================== a full grid, or scattered points
def grid_or_points(table, x, y, z, word):
    """("grid", X, Y, Z) when every x meets every y (several values at one place are averaged), else
    ("points", xs, ys, zs) for points to be joined by triangles (matplotlib's Delaunay triangulation)."""
    t = table[[x, y, z]].dropna()
    t = t.groupby([x, y], as_index=False)[z].mean()
    xs, ys = np.sort(t[x].unique()), np.sort(t[y].unique())
    if len(t) < 3:
        raise SimplydataError(f".{word}() needs at least 3 points with x, y and z.")
    if len(xs) >= 2 and len(ys) >= 2 and len(xs) * len(ys) == len(t):
        wide = t.pivot(index=y, columns=x, values=z).loc[ys, xs]
        gx, gy = np.meshgrid(xs, ys)
        return "grid", gx, gy, wide.to_numpy(dtype=float)
    return "points", np.array(t[x], dtype=float), np.array(t[y], dtype=float), np.array(t[z], dtype=float)


def _triangulation(xs, ys, word):
    from matplotlib.tri import Triangulation

    try:
        return Triangulation(np.array(xs, dtype=float), np.array(ys, dtype=float))  # copies matplotlib may change
    except (RuntimeError, ValueError):
        raise SimplydataError(f".{word}() could not join your points into triangles.\nIt needs at least 3 points "
                              "that do not all lie on one straight line.") from None


# ====================================================================== draw_contour_3d
CONTOUR_3D_DRAWN_AS = ("lines", "ribbons")


def _draw_contour_3d(ctx, x, y, z, filled, transparency=None, thickness=None, drawn_as="lines"):
    """matplotlib Axes3D.contour / contourf (tricontour / tricontourf for scattered points): the level lines at
    their own height; drawn_as="ribbons" is contour(extend3d=True)."""
    table, n = frame_for(ctx.data, x=x, y=y, z=z)
    kind, a, b, c = grid_or_points(table, n["x"], n["y"], n["z"], "draw_contour_3d")
    ax = ctx.ax
    kw = dict(levels=10, cmap=cues.colour_map(ctx))
    if scales.wanted(ctx.settings):  # chart.use_colour_scale(...)
        cmap, norm, extend, levels = scales.scale_for(ctx, c, "draw_contour_3d")
        kw = dict(cmap=cmap, norm=norm, levels=10 if levels is None else levels)
        if levels is not None and filled:
            kw["extend"] = extend
    kw["alpha"] = opacity(transparency)
    if not filled:
        kw.update(linewidths=thickness, extend3d=drawn_as == "ribbons")
    if kind == "grid":
        shapes = (ax.contourf if filled else ax.contour)(a, b, c, **kw)
    else:  # scattered points joined by triangles (matplotlib tricontour / tricontourf)
        tri = _triangulation(a, b, "draw_contour_3d")
        shapes = (ax.tricontourf if filled else ax.tricontour)(tri, c, **kw)
    _label_axes(ax, n)
    _colour_bar(ctx, shapes, n["z"], shrink=0.6, pad=0.1)
    _charts()._remember(ctx, "contour_3d", table, n, z=n["z"])


# ====================================================================== draw_surface: walls, bands, one colour, wires
HEIGHT_LINE_PLACES = {True: ("floor",), "floor": ("floor",), "walls": ("walls",),
                      "floor and walls": ("floor", "walls")}
WIRE_WAYS = {True: (50, 50), "along x": (50, 0), "along y": (0, 50)}  # (rcount, ccount) of plot_wireframe


def check_height_places(word, option, value):
    """with_height_lines= / with_height_bands=: False, True ("floor"), "floor", "walls" or "floor and walls"."""
    if value is False or value is None:
        return False
    if value is True or (isinstance(value, str) and value in HEIGHT_LINE_PLACES):
        return value
    raise SimplydataError(f'{option}= in .{word}() is True (on the floor of the box), "floor", "walls" or "floor and '
                          f'walls", not {value!r}.')


def check_wires(value):
    if value is False or value is None:
        return False
    if value is True or value in ("along x", "along y"):
        return value
    raise SimplydataError('as_wires= in .draw_surface() is True (a net of lines both ways), "along x" or "along y" '
                          f'(lines one way only), not {value!r}.')


def check_one_colour(word, data, colour):
    """colour= on draw_surface: one colour name (the height then has no colour scale and no colour bar)."""
    if colour is None:
        return None
    from matplotlib.colors import is_color_like

    if isinstance(colour, str) and colour in data.columns:
        raise SimplydataError(f'colour= in .{word}() is one colour name, such as colour="steelblue"; the colours of '
                              f'a surface already follow its height, so a column ("{colour}") is not used here.')
    if not isinstance(colour, str) or not is_color_like(colour):
        raise SimplydataError(f'colour= in .{word}() is one colour name, such as colour="steelblue", not {colour!r}.')
    return colour


def draw_wires(ctx, gx, gy, gz, transparency=None, way=True, colour=None):
    """draw_surface(as_wires=...): matplotlib's wire frame; "along x" draws only the lines that run along x
    (plot_wireframe ccount=0), "along y" only those along y (rcount=0)."""
    rows, columns = WIRE_WAYS[way]
    ctx.ax.plot_wireframe(gx, gy, gz, color=colour or default_colour(ctx.settings), linewidth=0.8,
                          alpha=opacity(transparency), rcount=rows, ccount=columns)


def draw_on_walls(ctx, gx, gy, gz, colours, places, filled):
    """with_height_lines= / with_height_bands=: matplotlib contour (contourf for bands) thrown onto the floor
    (zdir="z", offset= the lowest height) and onto the two back walls seen from the usual angle: the wall at the
    smallest x (zdir="x") and at the largest y (zdir="y"), which show the surface's shape from the side."""
    ax = ctx.ax
    draw = ax.contourf if filled else ax.contour
    kw = dict(colours)
    kw.pop("vmin", None), kw.pop("vmax", None)
    if "norm" not in kw:
        kw.update(vmin=np.nanmin(gz), vmax=np.nanmax(gz))
    for place in HEIGHT_LINE_PLACES[places]:
        if place == "floor":
            draw(gx, gy, gz, zdir="z", offset=np.nanmin(gz), levels=10, **kw)
        else:
            low_x, high_y = np.nanmin(gx), np.nanmax(gy)
            draw(gx, gy, gz, zdir="x", offset=low_x, levels=10, **kw)
            draw(gx, gy, gz, zdir="y", offset=high_y, levels=10, **kw)
    if "walls" in HEIGHT_LINE_PLACES[places]:  # the walls the lines lie on, so they are not cut off
        ax.set_xlim(np.nanmin(gx), np.nanmax(gx))
        ax.set_ylim(np.nanmin(gy), np.nanmax(gy))


# ====================================================================== triangles_from=
def check_triangles_from(word, data, triangles_from):
    """triangles_from=["u", "v"]: join the points as they lie in those two columns; a table: these triangles (the
    table from table.find_triangles_between_points, or three columns of row positions from 0)."""
    if triangles_from is None:
        return None
    if is_listlike(triangles_from) and not hasattr(triangles_from, "columns") and not hasattr(triangles_from, "_frame"):
        names = list(triangles_from)
        if len(names) != 2 or not all(isinstance(c, str) for c in names):
            raise SimplydataError(f'triangles_from= in .{word}() is two column names, such as triangles_from=["angle", '
                                  f'"width"], or a table of triangles from table.find_triangles_between_points(...).')
        for c in names:
            if c not in data.columns:
                raise column_error(c, data.columns)
        _charts()._check_numbers(data, word, triangles_from=names[0])
        _charts()._check_numbers(data, word, triangles_from=names[1])
        return ("columns", tuple(names))
    frame = _as_pandas(triangles_from)
    if frame is None:
        raise SimplydataError(f'triangles_from= in .{word}() is two column names, such as triangles_from=["angle", '
                              f'"width"], or a table of triangles from table.find_triangles_between_points(...), not '
                              f'{type(triangles_from).__name__}.')
    corners = [c for c in ("corner 1", "corner 2", "corner 3") if c in frame.columns]
    if len(corners) != 3:
        corners = list(frame.columns) if len(frame.columns) == 3 else []
    if not corners:
        raise SimplydataError(f'triangles_from= in .{word}() takes a table with the columns "corner 1", "corner 2" and '
                              '"corner 3" (row positions from 0), as table.find_triangles_between_points(...) gives, or '
                              "a table of three such columns.")
    values = frame[corners].to_numpy(dtype=float)
    if not np.isfinite(values).all() or (values != np.round(values)).any():
        raise SimplydataError(f"triangles_from= in .{word}(): the corners of each triangle are row positions from 0, "
                              "whole numbers with no empty cells.")
    values = values.astype(int)
    if len(values) == 0:
        raise SimplydataError(f"triangles_from= in .{word}() has no triangles.")
    if values.min() < 0 or values.max() >= len(data):
        raise SimplydataError(f"triangles_from= in .{word}(): the corners are row positions from 0 to {len(data) - 1} "
                              f"(the rows of the chart's table, counting from 0), but they go from {values.min()} to "
                              f"{values.max()}.")
    return ("table", values)


def _as_pandas(thing):
    if isinstance(thing, pd.DataFrame):
        return thing
    for name in ("as_pandas", "to_pandas"):
        if callable(getattr(thing, name, None)):
            try:
                found = getattr(thing, name)()
            except Exception:
                continue
            if isinstance(found, pd.DataFrame):
                return found
    return None


def triangles_for(ctx, triangles_from, n, word):
    """(Triangulation, rows kept) for triangles_from= on the chart's table (the rows with x, y and z)."""
    from matplotlib.tri import Triangulation

    data = ctx.data.reset_index(drop=True)
    xs = pd.to_numeric(data[n["x"]], errors="coerce").to_numpy(float)
    ys = pd.to_numeric(data[n["y"]], errors="coerce").to_numpy(float)
    how, what = triangles_from
    if how == "columns":
        u = pd.to_numeric(data[what[0]], errors="coerce").to_numpy(float)
        v = pd.to_numeric(data[what[1]], errors="coerce").to_numpy(float)
        keep = np.isfinite(xs) & np.isfinite(ys) & np.isfinite(u) & np.isfinite(v)
        if n.get("z"):
            keep &= np.isfinite(pd.to_numeric(data[n["z"]], errors="coerce").to_numpy(float))
        shape = _triangulation(u[keep], v[keep], word)
        return Triangulation(xs[keep], ys[keep], triangles=shape.triangles), np.flatnonzero(keep)
    keep = np.arange(len(data))
    try:
        return Triangulation(xs, ys, triangles=what), keep
    except (RuntimeError, ValueError) as exc:
        raise SimplydataError(f"triangles_from= in .{word}(): these triangles cannot be drawn ({exc}).") from None


def draw_surface_from_triangles(ctx, n, triangles_from, transparency=None, colour=None):
    """draw_surface(triangles_from=): matplotlib plot_trisurf(x, y, z, triangles=) with the triangles worked out
    from two other columns (Triangulation(u, v)) or given as a table; returns the surface for the colour bar."""
    tri, rows = triangles_for(ctx, triangles_from, n, "draw_surface")
    zs = pd.to_numeric(ctx.data.reset_index(drop=True)[n["z"]], errors="coerce").to_numpy(float)[rows]
    if not np.isfinite(zs).all():
        raise SimplydataError("draw_surface(triangles_from=a table) needs a height in every row its triangles use.")
    kw = dict(alpha=opacity(transparency), linewidth=0.2, antialiased=True)
    if colour is not None:
        surf = ctx.ax.plot_trisurf(tri.x, tri.y, zs, triangles=tri.triangles, color=colour, **kw)
        return surf, zs
    cmap, norm, extend = _scale(ctx, zs, "draw_surface")
    surf = ctx.ax.plot_trisurf(tri.x, tri.y, zs, triangles=tri.triangles, cmap=cmap, norm=norm, **kw)
    surf.simplydata_extend = extend
    return surf, zs


def finish_surface(ctx, table, n, surf, colour, zs):
    """The axis names and the colour bar of a surface drawn from triangles (none for one colour)."""
    _label_axes(ctx.ax, n)
    if colour is None:
        _colour_bar(ctx, surf, n["z"], shrink=0.6, pad=0.1, **_bar_extend(getattr(surf, "simplydata_extend",
                                                                                   "neither")))
    ctx.store["grid"] = (None, None, zs)
    _charts()._remember(ctx, "surface", table, n, z=n["z"])


# ====================================================================== draw_triangles_between_points
def _draw_triangles(ctx, x, y, triangles_from=None, colour=None, smoothed=False, transparency=None, thickness=None):
    """matplotlib triplot (the edges of the triangles), or tripcolor (each triangle coloured by a column of numbers:
    shading="flat", or "gouraud" with smoothed=True)."""
    table, n = frame_for(ctx.data, x=x, y=y)
    ax = ctx.ax
    group, fixed = colour_role(ctx.data, colour)
    if triangles_from is not None:
        tri, rows = triangles_for(ctx, triangles_from, n, "draw_triangles_between_points")
    else:
        xs = pd.to_numeric(table[n["x"]], errors="coerce").to_numpy(float)
        ys = pd.to_numeric(table[n["y"]], errors="coerce").to_numpy(float)
        rows = np.flatnonzero(np.isfinite(xs) & np.isfinite(ys))
        tri = _triangulation(xs[rows], ys[rows], "draw_triangles_between_points")
    if group is not None:
        values = pd.to_numeric(ctx.data.reset_index(drop=True)[group], errors="coerce").to_numpy(float)[rows]
        if not np.isfinite(values).all():
            raise SimplydataError(f'.draw_triangles_between_points(colour="{group}") needs a number in every row of '
                                  f'"{group}" whose point is a corner.')
        cmap, norm, extend = _scale(ctx, values, "draw_triangles_between_points")
        mesh = ax.tripcolor(tri, values, shading="gouraud" if smoothed else "flat", cmap=cmap, norm=norm,
                            alpha=opacity(transparency))
        ax.triplot(tri, color=matplotlib.rcParams["axes.edgecolor"], linewidth=0.4 if thickness is None else thickness,
                   alpha=opacity(transparency, 0.5) * (1 if transparency is None else 0.5))
        _colour_bar(ctx, mesh, group, **_bar_extend(extend))
    else:
        ax.triplot(tri, color=default_colour(ctx.settings, fixed), linewidth=1.0 if thickness is None else thickness,
                   marker="o", markersize=3, alpha=opacity(transparency))
    ax.set_xlabel(n["x"])
    ax.set_ylabel(n["y"])
    _charts()._remember(ctx, "triangles", table, n)


# ====================================================================== draw_contour(smoothed=)
SMOOTH_KINDS = {True: "min_E", "geom": "geom"}
REFINE_STEPS = 3  # each triangle cut into 4 ** 3 = 64 (matplotlib UniformTriRefiner subdiv=3, as the gallery)
# memory: the refined mesh keeps about 64 triangles (3 corners, 8 bytes each, with its edges and neighbours) and 32
# points for each point given; a matplotlib contour set of it adds the paths (about 400 bytes a small triangle)
SMOOTH_BYTES_PER_POINT = 64 * 450


def check_smoothed_contour(smoothed):
    if smoothed is False or smoothed is None:
        return False
    if smoothed is True or smoothed == "geom":
        return smoothed
    raise SimplydataError('smoothed= in .draw_contour() is True (curved lines between the points, cut finer) or, for '
                          f'experts, "geom" (matplotlib CubicTriInterpolator kind="geom"), not {smoothed!r}.')


def smooth_points(table, x, y, z, smoothed):
    """draw_contour(smoothed=): the points joined by triangles (Delaunay), the thin triangles at the edge left out
    (TriAnalyzer.get_flat_tri_mask, min_circle_ratio=0.01), then each triangle cut finer with curved values in
    between (UniformTriRefiner.refine_field with CubicTriInterpolator, kind "min_E", or "geom")."""
    from matplotlib.tri import CubicTriInterpolator, TriAnalyzer, UniformTriRefiner

    t = table[[x, y, z]].dropna().groupby([x, y], as_index=False, sort=False)[z].mean()  # the table's order
    need_memory("draw_contour", SMOOTH_BYTES_PER_POINT * len(t),
                f"the {len(t):,} points cut into finer triangles (smoothed=)",
                "Leave out smoothed=, or keep fewer rows first, such as table.keep_random_rows(5000, with_seed=1).")
    tri = _triangulation(t[x].to_numpy(float), t[y].to_numpy(float), "draw_contour")
    tri.set_mask(TriAnalyzer(tri).get_flat_tri_mask(min_circle_ratio=0.01))
    values = np.array(t[z], dtype=float)
    finer, finer_values = UniformTriRefiner(tri).refine_field(
        values, subdiv=REFINE_STEPS, triinterpolator=CubicTriInterpolator(tri, values, kind=SMOOTH_KINDS[smoothed]))
    return finer, finer_values


def smooth_contours(ax, table, n, smoothed):
    """For _draw_contour: the points and heights of the finer triangles, and contourf / contour on them (matplotlib
    tricontourf / tricontour; the lines on the edges of filled bands take the bands' levels)."""
    tri, values = smooth_points(table, n["x"], n["y"], n["z"], smoothed)

    def contourf(_x, _y, _z, **kw):
        return ax.tricontourf(tri, values, **kw)

    def contour(*args, **kw):
        if len(args) == 1 and hasattr(args[0], "levels"):  # the lines on the edges of the filled bands
            return ax.tricontour(tri, values, levels=args[0].levels, **kw)
        return ax.tricontour(tri, values, **kw)  # (x, y, z) given as for contour: the triangles' own are used

    return tri.x, tri.y, values, contourf, contour


# ====================================================================== draw_dots_3d / draw_lines_3d: a number = a wall
def flat_places(word, data, x, y, z):
    """A number in x=, y= or z= puts every point at that place: the points lie flat on that wall of the 3D box
    (as matplotlib plot(..., zs=0, zdir="z")). Gives x, y, z with the number turned into a list of it."""
    found = [(role, v) for role, v in (("x", x), ("y", y), ("z", z)) if _is_number(v)]
    if not found:
        return x, y, z
    if len(found) > 1:
        raise SimplydataError(f".{word}() takes one number among x=, y= and z= (the wall the points lie on), and "
                              f"columns for the other two; it got {', '.join(f'{r}={v!r}' for r, v in found)}.")
    role, value = found[0]
    filled = [float(value)] * len(data)
    return tuple(filled if r == role else v for r, v in (("x", x), ("y", y), ("z", z)))


# ====================================================================== draw_lines_3d: a band, filled down
def check_lines_3d_fill(data, colour, band, filled_down, down_to):
    cues.check_switch("draw_lines_3d", "with_band_between", band)
    cues.check_switch("draw_lines_3d", "filled_down", filled_down)
    if band and filled_down:
        raise SimplydataError("with_band_between=True fills between two lines and filled_down=True fills each line "
                              "down to the floor: choose one.")
    if down_to is not None:
        if not filled_down:
            raise SimplydataError("down_to= is the height the lines are filled down to, so it needs filled_down=True.")
        if not _is_number(down_to):
            raise SimplydataError(f"down_to= in .draw_lines_3d() is a height, such as down_to=0, not {down_to!r}.")
    if band:
        group, _ = colour_role(data, colour)
        if not isinstance(group, str):
            raise SimplydataError('with_band_between=True fills between two lines, so it needs colour= a column with '
                                  'two groups (the two edges), for example colour="edge".')
        found = list(pd.unique(data[group].dropna()))
        if len(found) != 2:
            raise SimplydataError(f'with_band_between=True fills between two lines, so colour="{group}" needs exactly '
                                  f"two groups, but it has {len(found)}: {', '.join(map(str, found[:6]))}.")


def fill_lines_3d(ctx, groups, n, band, filled_down, down_to, transparency):
    """matplotlib Axes3D.fill_between: between the two lines (with_band_between=True), or from each line down to
    the level down_to= (filled_down=True: fill_between(x, y, z, x, y, level))."""
    ax = ctx.ax
    alpha = opacity(transparency, 0.4)
    if band:
        (_, one, c1), (_, two, _) = groups
        if len(one) != len(two):
            raise SimplydataError(f"with_band_between=True joins the two lines point by point, so both groups need "
                                  f"the same number of rows; they have {len(one)} and {len(two)}.")
        parts = [one[n[r]].to_numpy(dtype=float) for r in ("x", "y", "z")] + \
                [two[n[r]].to_numpy(dtype=float) for r in ("x", "y", "z")]
        ax.fill_between(*parts, color=c1, alpha=alpha)
        return
    level = 0.0 if down_to is None else float(down_to)
    for _, rows, c in groups:
        xs, ys, zs = (rows[n[r]].to_numpy(dtype=float) for r in ("x", "y", "z"))
        ax.fill_between(xs, ys, zs, xs, ys, np.full(len(zs), level), color=c, alpha=alpha)


# ====================================================================== draw_bars_3d: flat bars, a 2D histogram
BARS_3D_DRAWN_AS = ("bars", "flat bars")


def check_bars_3d(z, drawn_as, with_bins):
    if drawn_as not in BARS_3D_DRAWN_AS:
        from .._errors import choice_error

        raise choice_error("draw_bars_3d", "drawn_as", drawn_as, list(BARS_3D_DRAWN_AS))
    if with_bins is None:
        return None
    if isinstance(with_bins, bool) or not isinstance(with_bins, (int, np.integer)) or not 1 <= with_bins <= 200:
        raise SimplydataError(f"with_bins= in .draw_bars_3d() is how many ranges each of x and y is cut into, a whole "
                              f"number such as with_bins=10, not {with_bins!r}.")
    if z is not None:
        raise SimplydataError("with_bins= counts the rows that fall in each square, and the count is the height, so "
                              "it takes no z=: chart.draw_bars_3d(x=\"hours\", y=\"marks\", with_bins=10).")
    if drawn_as != "bars":
        raise SimplydataError('with_bins= draws a 3D bar for each square, so it cannot also be drawn_as="flat bars".')
    return int(with_bins)


def _draw_flat_bars_3d(ctx, x, y, z, colour=None, transparency=None):
    """draw_bars_3d(drawn_as="flat bars"): matplotlib Axes3D.bar(xs, heights, zs=k, zdir="y"), one flat bar chart
    for each y, standing one behind the other, each in its own colour."""
    from .extra_charts import _places

    ch = _charts()
    _, fixed = colour_role(ctx.data, colour)
    table, n = ch._frame(ctx, x=x, y=y, z=z)
    rows = table.dropna(subset=[n["x"], n["y"], n["z"]])
    if rows.duplicated(subset=[n["x"], n["y"]]).any():
        raise SimplydataError(f'.draw_bars_3d() draws one bar for each place, but some places ({n["x"]} and '
                              f'{n["y"]}) have more than one row. Find one number for each first, for example with '
                              f'table.find_total_of("{n["z"]}", for_each_group_in=["{n["x"]}", "{n["y"]}"]).')
    xs, x_names = _places(rows[n["x"]])
    ys, y_names = _places(rows[n["y"]])
    ax = ctx.ax
    rows = rows.assign(_x=xs, _y=ys)
    levels = list(dict.fromkeys(ys))
    colours = [fixed] * len(levels) if fixed else (palette_for(pd.DataFrame({"y": levels}), "y", ctx.settings))
    width = 0.8 * (np.min(np.diff(np.unique(xs))) if len(np.unique(xs)) > 1 else 1.0)
    for level, c in zip(levels, colours):
        part = rows[rows["_y"] == level]
        ax.bar(part["_x"].to_numpy(float), part[n["z"]].to_numpy(float), zs=level, zdir="y", width=width, color=c,
               alpha=opacity(transparency, 0.8))
    for axis, names in ((ax.xaxis, x_names), (ax.yaxis, y_names)):
        if names is not None:
            axis.set_ticks(range(len(names)), labels=names)
    _label_axes(ax, n)
    ch._remember(ctx, "bars_3d", rows, n)


def _draw_histogram_3d(ctx, x, y, bins, colour=None, transparency=None):
    """draw_bars_3d(with_bins=10): NumPy histogram2d (10 equal ranges of x and of y), then matplotlib Axes3D.bar3d,
    one bar for each square, as high as the number of rows in it."""
    ch = _charts()
    _, fixed = colour_role(ctx.data, colour)
    table, n = ch._frame(ctx, x=x, y=y)
    rows = table.dropna(subset=[n["x"], n["y"]])
    if not len(rows):
        raise SimplydataError(".draw_bars_3d() found no rows with both x and y.")
    counts, x_edges, y_edges = np.histogram2d(rows[n["x"]].to_numpy(float), rows[n["y"]].to_numpy(float), bins=bins)
    gx, gy = np.meshgrid(x_edges[:-1], y_edges[:-1], indexing="ij")
    width, depth = np.diff(x_edges)[0] * 0.8, np.diff(y_edges)[0] * 0.8
    ax = ctx.ax
    bars = ax.bar3d(gx.ravel() + width * 0.125, gy.ravel() + depth * 0.125, np.zeros(counts.size), width, depth,
                    counts.ravel(), color=default_colour(ctx.settings, fixed), alpha=opacity(transparency), shade=True)
    bars.simplydata_bars_3d = int(counts.size)
    ax.set_xlabel(n["x"])
    ax.set_ylabel(n["y"])
    ax.set_zlabel("count")
    ctx.store["histogram_3d"] = (counts, x_edges, y_edges)
    ch._remember(ctx, "bars_3d", rows, n)


# ====================================================================== draw_sticks_3d
def _draw_sticks_3d(ctx, x, y, z, colour=None, transparency=None, thickness=None):
    """matplotlib Axes3D.stem: a stick from the floor (0) up to each point, with a dot on top; one colour per group."""
    ch = _charts()
    group, fixed = colour_role(ctx.data, colour)
    table, n = ch._frame(ctx, on_x=None, on_y=None, x=x, y=y, z=z, colour=group)
    rows = table.dropna(subset=[n["x"], n["y"], n["z"]])
    ax = ctx.ax
    g = n.get("colour")
    levels = ch._level_order(rows, g) if g else [None]
    colours = palette_for(rows, g, ctx.settings) if g else [default_colour(ctx.settings, fixed)]
    for level, c in zip(levels, colours):
        part = rows if level is None else rows[rows[g] == level]
        if not len(part):
            continue
        stems = ax.stem(part[n["x"]].to_numpy(float), part[n["y"]].to_numpy(float), part[n["z"]].to_numpy(float),
                        linefmt="-", markerfmt="o", basefmt=" ", label=None if level is None else str(level))
        stems.markerline.set_color(c)
        stems.stemlines.set_color(c)
        if transparency is not None:  # matplotlib alpha = 1 - transparency, on the sticks and their dots
            stems.markerline.set_alpha(opacity(transparency))
            stems.stemlines.set_alpha(opacity(transparency))
        if thickness is not None:  # the width of the sticks in points
            stems.stemlines.set_linewidth(thickness)
    if g:
        ax.legend(title=g)
    _label_axes(ax, n)
    ch._remember(ctx, "sticks_3d", rows, n, z=n["z"])


# ====================================================================== draw_cubes_3d
CUBES_DRAWN_AS = ("cubes", "outside faces")
# memory: one cell of the grid holds its yes/no (1 byte), its face colour and edge colour (4 numbers each, 64 bytes)
# and the corners of the cells (3 numbers, 24 bytes), with NumPy's and matplotlib voxels' working copies.
# Measured 2026-11-29 (matplotlib 3.11, NumPy 2.5) on a nearly empty grid, after building the corners and edge
# colours in place: 124-127 bytes a cell by tracemalloc (152 before), and 127 bytes a cell at the peak of the whole
# process (Windows peak private bytes, 100 x 100 x 100 grid: 1,206 MB in use before drawing, a peak of 1,333 MB).
# 220 keeps a margin over both, for other versions of NumPy and matplotlib.
# Each cube drawn is up to 6 faces in a Poly3DCollection (about 1,500 bytes each when drawn; measured on a full
# 35 x 35 x 35 grid: about 3,100 bytes a cube by tracemalloc, 7,900 at the peak of the process, under 9,220)
CUBE_CELL_BYTES = 220
CUBE_FACE_BYTES = 6 * 1500


def _whole_places(values, word, role):
    v = pd.to_numeric(values, errors="coerce").to_numpy(float)
    if not np.isfinite(v).all() or (v != np.round(v)).any():
        raise SimplydataError(f".{word}() puts one cube at each whole-number place, so {role}= needs whole numbers "
                              "(1, 2, 3 ...) with no empty cells.")
    return v.astype(int)


def _cube_table(ctx, x, y, z, colour):
    """The rows to draw as cubes: (table, names, colour column or None, fixed colour or None, block values?)."""
    directions = ctx.settings.get("block_directions")
    if x is None and directions:  # block.start_chart(): the three directions, and a cube where the value is not 0
        x, y, z = directions
        data = ctx.data
        values = data["value"]
        if pd.api.types.is_bool_dtype(values):
            keep = values.fillna(False).astype(bool)
        else:
            numbers_ = pd.to_numeric(values, errors="coerce")
            keep = numbers_.notna() & (numbers_ != 0)
        table = data[keep.to_numpy()]
        by_value = (colour is None and not pd.api.types.is_bool_dtype(values)
                    and not set(pd.to_numeric(values, errors="coerce").dropna().unique()) <= {0, 1})
        if colour is None and by_value:
            colour = "value"
        return table.assign(_x=table[x].to_numpy(), _y=table[y].to_numpy(), _z=table[z].to_numpy()), \
            {"x": x, "y": y, "z": z}, colour
    table, n = frame_for(ctx.data, x=x, y=y, z=z)
    return table.assign(_x=table[n["x"]].to_numpy(), _y=table[n["y"]].to_numpy(), _z=table[n["z"]].to_numpy()), n, \
        colour


def _draw_cubes_3d(ctx, x=None, y=None, z=None, colour=None, drawn_as="cubes", transparency=None):
    """matplotlib Axes3D.voxels(filled, facecolors=): a cube at each whole-number place. drawn_as="outside faces"
    colours the three faces of the box seen from the usual angle by the values, smoothly (Axes3D.contourf with
    zdir= and offset=, as the gallery's 3D box)."""
    word = "draw_cubes_3d"
    table, n, colour = _cube_table(ctx, x, y, z, colour)
    if drawn_as == "outside faces":
        return _draw_outside_faces(ctx, table, n, colour, transparency)
    if not len(table):
        raise SimplydataError(f".{word}() found no cubes to draw (no rows, or every value is 0).")
    xs, ys, zs = (_whole_places(table[c], word, r) for c, r in (("_x", "x"), ("_y", "y"), ("_z", "z")))
    places = pd.DataFrame({"x": xs, "y": ys, "z": zs})
    if places.duplicated().any():
        raise SimplydataError(f".{word}() draws one cube at each place, but some places have more than one row. "
                              "Keep one row for each place first.")
    low = np.array([xs.min(), ys.min(), zs.min()])
    shape = np.array([xs.max(), ys.max(), zs.max()]) - low + 1
    cells = int(np.prod(shape.astype(float)))
    need_memory(word, CUBE_CELL_BYTES * cells + CUBE_FACE_BYTES * len(xs),
                f"a grid of {cells:,} places for {len(xs):,} cubes",
                "Keep fewer rows, or a smaller part of the grid, first.")
    filled = np.zeros(tuple(shape), dtype=bool)
    at = (xs - low[0], ys - low[1], zs - low[2])
    filled[at] = True
    faces = np.zeros(tuple(shape) + (4,))
    group, fixed = colour_role(table, colour)
    ax = ctx.ax
    ch = _charts()
    if group is not None and ch._is_number_column(table[group]) and (
            table[group].nunique() > 8 or scales.wanted(ctx.settings) or group == "value"):
        values = table[group].to_numpy(float)
        cmap, norm, extend = _scale(ctx, values, word)
        faces[at] = cmap(norm(values))
        mappable = matplotlib.cm.ScalarMappable(norm=norm, cmap=cmap)
        mappable.set_array(values)
        legend = None
    elif group is not None:
        levels = ch._level_order(table, group)
        colours = dict(zip(levels, palette_for(table, group, ctx.settings)))
        faces[at] = np.array([matplotlib.colors.to_rgba(colours[v]) for v in table[group]])
        mappable, legend = None, [(lv, colours[lv]) for lv in levels]
    else:
        faces[at] = matplotlib.colors.to_rgba(default_colour(ctx.settings, fixed))
        mappable, legend = None, None
    corners = np.indices(tuple(shape + 1), dtype=float)  # the corners of the cells, made as numbers and moved in place
    for k in range(3):
        corners[k] += low[k] - 0.5
    edge_colour = faces.copy()
    edge_colour[..., :3] *= 0.6  # the edges a darker shade of each face
    if transparency is not None:  # matplotlib alpha = 1 - transparency, on the faces and edges of the cubes
        alpha_of = (*at, np.full(len(xs), 3))  # the alpha of each cube drawn
        faces[alpha_of] = opacity(transparency)
        edge_colour[alpha_of] = opacity(transparency)
    cubes = ax.voxels(corners[0], corners[1], corners[2], filled, facecolors=faces, edgecolors=edge_colour,
                      linewidth=0.3)
    del corners, edge_colour
    for (i, j, k), drawn in cubes.items():  # each cube's corners, for get_numbers_drawn() and the web page
        drawn.simplydata_cube_3d = (low[0] + i - 0.5, low[1] + j - 0.5, low[2] + k - 0.5,
                                    low[0] + i + 0.5, low[1] + j + 0.5, low[2] + k + 0.5)
    if mappable is not None:
        _colour_bar(ctx, mappable, group, shrink=0.6, pad=0.1, **_bar_extend(extend))
    if legend:
        from matplotlib.patches import Patch

        ax.legend(handles=[Patch(facecolor=c, label=str(lv)) for lv, c in legend], title=group)
    _label_axes(ax, n)
    ctx.store["cubes"] = (filled, low)
    ch._remember(ctx, "cubes_3d", table, n, z=n["z"])


def _draw_outside_faces(ctx, table, n, colour, transparency=None):
    word = "draw_cubes_3d"
    if colour is None or not isinstance(colour, str) or colour not in table.columns:
        raise SimplydataError('drawn_as="outside faces" colours the faces by the values, so it needs colour= a column '
                              'of numbers, for example chart.draw_cubes_3d(x="i", y="j", z="k", colour="value", '
                              'drawn_as="outside faces").')
    t = table[["_x", "_y", "_z", colour]].dropna()
    t = t.groupby(["_x", "_y", "_z"], as_index=False)[colour].mean()
    xs, ys, zs = (np.sort(t[c].unique()) for c in ("_x", "_y", "_z"))
    if len(xs) < 2 or len(ys) < 2 or len(zs) < 2 or len(xs) * len(ys) * len(zs) != len(t):
        raise SimplydataError('drawn_as="outside faces" needs a value at every place of a full box (every x with '
                              "every y and every z), at least 2 places each way.")
    need_memory(word, CUBE_CELL_BYTES * len(t), f"a box of {len(t):,} values", "Keep a smaller part of the box first.")
    box = t.set_index(["_x", "_y", "_z"])[colour].unstack("_z").reindex(
        pd.MultiIndex.from_product([xs, ys])).to_numpy(float).reshape(len(xs), len(ys), len(zs))
    cmap, norm, extend = _scale(ctx, box, word)
    kw = dict(levels=np.linspace(norm.vmin, norm.vmax, 11) if norm.vmax > norm.vmin else 10, cmap=cmap, norm=norm,
              alpha=opacity(transparency))
    ax = ctx.ax
    gx, gy = np.meshgrid(xs, ys, indexing="ij")
    top = ax.contourf(gx, gy, box[:, :, -1], zdir="z", offset=zs.max(), **kw)
    gx, gz = np.meshgrid(xs, zs, indexing="ij")
    ax.contourf(gx, box[:, 0, :], gz, zdir="y", offset=ys.min(), **kw)
    gy, gz = np.meshgrid(ys, zs, indexing="ij")
    ax.contourf(box[-1, :, :], gy, gz, zdir="x", offset=xs.max(), **kw)
    ax.set(xlim=(xs.min(), xs.max()), ylim=(ys.min(), ys.max()), zlim=(zs.min(), zs.max()))
    _colour_bar(ctx, top, colour, shrink=0.6, pad=0.1, **_bar_extend(extend))
    _label_axes(ax, n)
    _charts()._remember(ctx, "cubes_3d", table, n, z=n["z"])


# ====================================================================== draw_flow_arrows
FLOW_DRAWN_AS = ("arrows", "wind barbs", "barbs", "flow lines")
LEGEND_ARROW_PLACE = (0.80, 0.04)  # the key arrow, inside the bottom right corner (quiverkey, axes coordinates)


def _parts(table, n, way):
    """The parts along x and y of each arrow: given, from a direction and speed, or the slope of a value."""
    if way == "parts":
        return table[n["part_x"]].to_numpy(float), table[n["part_y"]].to_numpy(float)
    if way == "direction":  # compass degrees, the way the flow goes: 0 north (up, +y), 90 east (right, +x)
        angle = np.deg2rad(table[n["direction"]].to_numpy(float))
        speed = table[n["speed"]].to_numpy(float)
        return speed * np.sin(angle), speed * np.cos(angle)
    raise AssertionError(way)


def slope_arrows(table, x, y, value, word="draw_flow_arrows"):
    """slope_of=: which way and how steeply the value rises at each point. On a full grid NumPy gradient (central
    differences, one-sided at the edges); on scattered points the slope of matplotlib's CubicTriInterpolator
    (kind "min_E") at each point, as the gallery's Trigradient demo. Gives (xs, ys, part_x, part_y)."""
    kind, a, b, c = grid_or_points(table, x, y, value, word)
    if kind == "grid":
        dz_dy, dz_dx = np.gradient(c, b[:, 0], a[0, :])
        return a.ravel(), b.ravel(), dz_dx.ravel(), dz_dy.ravel()
    from matplotlib.tri import CubicTriInterpolator

    tri = _triangulation(a, b, word)
    dz_dx, dz_dy = CubicTriInterpolator(tri, c).gradient(tri.x, tri.y)
    return a, b, np.ma.filled(dz_dx, np.nan), np.ma.filled(dz_dy, np.nan)


def _even_grid(xs, ys, us, vs, extra, word):
    """streamplot needs an evenly spaced grid: the points as they are when they make one, else joined into a
    50 x 50 grid with straight-line (linear) interpolation from SciPy griddata."""
    t = pd.DataFrame({"x": xs, "y": ys, "u": us, "v": vs, "e": extra}).dropna(subset=["x", "y", "u", "v"])
    t = t.groupby(["x", "y"], as_index=False).mean()
    gxs, gys = np.sort(t["x"].unique()), np.sort(t["y"].unique())
    even = (len(gxs) >= 2 and len(gys) >= 2 and np.allclose(np.diff(gxs), np.diff(gxs)[0])
            and np.allclose(np.diff(gys), np.diff(gys)[0]))
    if even and len(gxs) * len(gys) == len(t):
        wide = {k: t.pivot(index="y", columns="x", values=k).loc[gys, gxs].to_numpy(float) for k in ("u", "v", "e")}
        gx, gy = np.meshgrid(gxs, gys)
        return gx, gy, wide["u"], wide["v"], wide["e"]
    from scipy.interpolate import griddata

    if len(t) < 3:
        raise SimplydataError(f'.{word}(drawn_as="flow lines") needs at least 3 points.')
    gx, gy = np.meshgrid(np.linspace(gxs[0], gxs[-1], 50), np.linspace(gys[0], gys[-1], 50))
    points = (t["x"].to_numpy(float), t["y"].to_numpy(float))
    try:
        out = [griddata(points, t[k].to_numpy(float), (gx, gy), method="linear") for k in ("u", "v", "e")]
    except Exception:
        raise SimplydataError(f'.{word}(drawn_as="flow lines") could not join your points into a grid: it needs '
                              "points that do not all lie on one straight line.") from None
    return gx, gy, out[0], out[1], out[2]


def _draw_flow_arrows(ctx, x, y, way, part_x=None, part_y=None, direction=None, speed=None, slope_of=None,
                      colour=None, colour_changes_with=None, drawn_as="arrows", legend_arrow=None, unit=None,
                      true_length=False, transparency=None):
    """matplotlib quiver (arrows), barbs (wind barbs) or streamplot (flow lines); transparency= is alpha = 1 -
    transparency."""
    ch = _charts()
    group, fixed = colour_role(ctx.data, colour)
    roles = dict(x=x, y=y)
    if way == "parts":
        roles.update(part_x=part_x, part_y=part_y)
    elif way == "direction":
        roles.update(direction=direction, speed=speed)
    else:
        roles.update(slope_of=slope_of)
    changes = colour_changes_with if isinstance(colour_changes_with, str) and colour_changes_with in \
        ctx.data.columns else None
    if changes:
        roles["changes"] = changes
    if group is not None:
        roles["colour"] = group
    table, n = ch._frame(ctx, on_x=None, on_y=None, **roles)
    if way == "slope":
        xs, ys, us, vs = slope_arrows(table, n["x"], n["y"], n["slope_of"])
        extra = np.hypot(us, vs)
        groups = None
    else:
        need = [n["x"], n["y"]] + [n[r] for r in ("part_x", "part_y", "direction", "speed") if r in n]
        table = table.dropna(subset=need)
        xs, ys = table[n["x"]].to_numpy(float), table[n["y"]].to_numpy(float)
        us, vs = _parts(table, n, way)
        groups = table[n["colour"]] if n.get("colour") else None
        extra = table[changes].to_numpy(float) if changes else np.hypot(us, vs)
    ax = ctx.ax
    by_speed = colour_changes_with is not None  # "speed" (when no column has that name) is the length of the arrow
    label = changes or ("speed" if by_speed else None)
    number_colour = groups is not None and ch._is_number_column(groups)
    if number_colour:
        extra, label, by_speed = groups.to_numpy(float), n["colour"], True
    if drawn_as == "flow lines":
        gx, gy, gu, gv, ge = _even_grid(xs, ys, us, vs, extra, "draw_flow_arrows")
        kw = dict(density=1.2, linewidth=1.0)
        if by_speed:
            cmap, norm, extend = _scale(ctx, ge, "draw_flow_arrows")
            lines = ax.streamplot(gx, gy, gu, gv, color=ge, cmap=cmap, norm=norm, **kw)
            _colour_bar(ctx, lines.lines, label, **_bar_extend(extend))
        else:
            lines = ax.streamplot(gx, gy, gu, gv, color=default_colour(ctx.settings, fixed), **kw)
        if transparency is not None:  # the lines and their arrow heads
            lines.lines.set_alpha(opacity(transparency))
            lines.arrows.set_alpha(opacity(transparency))
    else:
        barbs = drawn_as in ("wind barbs", "barbs")
        draw = ax.barbs if barbs else ax.quiver
        kw = {} if transparency is None else {"alpha": opacity(transparency)}
        if not barbs and true_length:  # arrows as long as the parts, in the units of the axes
            kw.update(angles="xy", scale_units="xy", scale=1)
        if by_speed:
            cmap, norm, extend = _scale(ctx, extra, "draw_flow_arrows")
            drawn = draw(xs, ys, us, vs, extra, cmap=cmap, norm=norm, **kw)
            _colour_bar(ctx, drawn, label, **_bar_extend(extend))
        elif groups is not None:
            # one quiver (or barbs) for all the groups, each row in its group's colour: matplotlib then works out
            # one length scale for every arrow, so arrows of different groups can be compared, and the key arrow
            # (legend_arrow=) measures them all. One call per group would scale each group by itself.
            from matplotlib.patches import Patch

            levels = ch._level_order(table, n["colour"])
            colours = dict(zip(levels, palette_for(table, n["colour"], ctx.settings)))
            row_colours = [matplotlib.colors.to_rgba(colours[v]) for v in groups]
            drawn = draw(xs, ys, us, vs, color=row_colours, **kw)
            ax.legend(handles=[Patch(color=colours[lv], label=str(lv)) for lv in levels], title=n["colour"])
        else:
            drawn = draw(xs, ys, us, vs, color=default_colour(ctx.settings, fixed), **kw)
        if legend_arrow is not None and drawn is not None:
            text = f"{legend_arrow:g}" + (f" {unit}" if unit else "")
            key = ax.quiverkey(drawn, *LEGEND_ARROW_PLACE, legend_arrow, text, labelpos="E", coordinates="axes",
                               fontproperties={"size": "small"})
            key.simplydata_part = "legend arrow"
        ax.margins(0.08)  # room round the edge for the arrows that start there
    ax.set_xlabel(n["x"])
    ax.set_ylabel(n["y"])
    ctx.store["flow_arrows"] = (xs, ys, us, vs)
    ch._remember(ctx, "flow_arrows", table, n)


def _draw_flow_arrows_3d(ctx, x, y, z, part_x, part_y, part_z, colour=None, transparency=None):
    """matplotlib Axes3D.quiver(x, y, z, u, v, w): arrows as long as their parts, in the units of the axes.
    colour= a column: one quiver for each colour (the arrows are at their true length, so drawing them apart changes
    no length), groups in their own colours with a legend, or a colour scale with a colour bar for a column of more
    than 8 numbers (draw_dots_3d's rule); colour= a colour name: that colour."""
    from matplotlib.lines import Line2D

    ch = _charts()
    group, fixed = colour_role(ctx.data, colour)
    roles = dict(x=x, y=y, z=z, part_x=part_x, part_y=part_y, part_z=part_z)
    table, n = ch._frame(ctx, on_x=None, on_y=None, colour=group, **roles)
    table = table.dropna(subset=[n[r] for r in roles])
    g = n.get("colour")
    ax = ctx.ax
    kw = dict(arrow_length_ratio=0.3)
    if transparency is not None:
        kw["alpha"] = opacity(transparency)
    legend = mappable = None
    if g is not None and ch._is_number_column(table[g]) and (table[g].nunique() > 8 or scales.wanted(ctx.settings)):
        values = table[g].to_numpy(float)
        cmap, norm, extend = _scale(ctx, values, "draw_flow_arrows_3d")
        row_colours = [tuple(c) for c in cmap(norm(values))]
        parts = [(table[[rc == c for rc in row_colours]], c) for c in dict.fromkeys(row_colours)]
        mappable = matplotlib.cm.ScalarMappable(norm=norm, cmap=cmap)
        mappable.set_array(values)
    elif g is not None:
        levels = ch._level_order(table, g)
        colours = palette_for(table, g, ctx.settings)
        parts = [(table[table[g] == lv], c) for lv, c in zip(levels, colours)]
        legend = list(zip(levels, colours))
    else:
        parts = [(table, default_colour(ctx.settings, fixed))]
    for part, c in parts:
        if len(part):
            ax.quiver(*[part[n[r]].to_numpy(float) for r in roles], color=c, **kw)
    if mappable is not None:
        _colour_bar(ctx, mappable, g, shrink=0.6, pad=0.1, **_bar_extend(extend))
    if legend:
        ax.legend(handles=[Line2D([], [], color=c, label=str(lv)) for lv, c in legend], title=g)
    _label_axes(ax, n)
    ch._remember(ctx, "flow_arrows_3d", table, n, z=n["z"])


# ====================================================================== draw_flow_bands (Sankey)
def flow_plan(table, links_from, links_to, strength):
    """The places and bands of a flow table, laid out for matplotlib's Sankey class: one diagram for each place that
    sends flows on (a start with two or more bands out, or a place in the middle), joined to the diagram it gets
    its flow from. A start with one band out is drawn as a named band into its place; an end as a named band out.
    Returns the diagrams in drawing order: dicts of name, flows, labels, orientations, prior and connect."""
    word = "draw_flow_bands"
    links = table[[links_from, links_to]].copy()
    links["amount"] = 1.0 if strength is None else pd.to_numeric(table[strength], errors="coerce")
    links = links.dropna()
    if strength is not None and (links["amount"] < 0).any():
        raise SimplydataError(f'.{word}() draws bands as wide as strength="{strength}", so it needs amounts of 0 or '
                              "more.")
    links = links[links["amount"] > 0]
    links = links.groupby([links_from, links_to], as_index=False, sort=False)["amount"].sum()
    if not len(links):
        raise SimplydataError(f".{word}() found no flows to draw.")
    if (links[links_from] == links[links_to]).any():
        raise SimplydataError(f".{word}(): a band cannot go from a place to itself.")
    senders = set(links[links_from])
    receivers = set(links[links_to])
    outs = links.groupby(links_from, sort=False).size()
    target = dict(zip(links[links_from], links[links_to]))  # the one place a start with one band out sends to
    single = {p for p in senders - receivers if outs[p] == 1}
    # an end that gets bands from two or more places, one of them a start with one band out (A -> B and C -> B, or
    # X -> E next to M -> E), is a diagram of its own: its bands in, and one band out named by it
    bands_in = links.groupby(links_to, sort=False).size()
    gathered = [p for p in dict.fromkeys(links[links_to]) if p not in senders and bands_in[p] > 1
                and any(target[s] == p for s in single)]
    # a start with one band out is a named band into its place, when that place is a diagram; otherwise (a band
    # from it straight to an end) it is a diagram itself
    folded = {p for p in single if target[p] in senders or target[p] in gathered}
    hubs = [p for p in dict.fromkeys(links[links_from]) if p not in folded] + gathered
    feeds = {}
    for p in hubs:
        fed_by = [s for s in links.loc[links[links_to] == p, links_from] if s in hubs]
        if len(fed_by) > 1:
            raise SimplydataError(
                f'.{word}() joins each place to the one place it gets its flow from (matplotlib\'s Sankey '
                f'diagram), but "{p}" gets bands from {len(fed_by)} places that pass flows on '
                f'({", ".join(map(str, fed_by))}). A flow '
                "that splits and joins again, or goes round in a loop, is left to matplotlib: fig = "
                "chart.as_matplotlib(), then matplotlib.sankey.Sankey on fig.axes[0].")
        feeds[p] = fed_by[0] if fed_by else None
    roots = [p for p in hubs if feeds[p] is None]
    if not roots:
        raise SimplydataError(
            f".{word}() grows the diagram from a place that gets no flow, but in this flow table every place that "
            "passes flows on gets its flow from another: the flow goes round in a loop. A loop is left to "
            "matplotlib: fig = chart.as_matplotlib(), then matplotlib.sankey.Sankey on fig.axes[0].")
    if len(roots) != 1:
        raise SimplydataError(
            f".{word}() grows the diagram from one place, but this flow table has {len(roots)} places to start from "
            f"({', '.join(map(str, roots))}), which would be drawn on top of each other. Draw each part on its own "
            "chart, or join them through one place.")
    diagrams, order = [], []

    def add(place):
        order.append(place)
        for child in [q for q in hubs if feeds[q] == place]:
            add(child)

    add(roots[0])
    index = {}
    for place in order:
        flows, labels, ways = [], [], []
        incoming = links[links[links_to] == place]
        joined = None
        for _, row in incoming.iterrows():
            src = row[links_from]
            if src == feeds[place]:
                joined = len(flows)
                flows.append(row["amount"]), labels.append(None), ways.append(0)
            else:
                flows.append(row["amount"]), labels.append(str(src)), ways.append(0)
        if not len(incoming):  # a start with several bands out: one band in, as wide as all of them, named by it
            flows.append(float(links.loc[links[links_from] == place, "amount"].sum()))
            labels.append(str(place)), ways.append(0)
        ins = len(flows)
        outgoing = links[links[links_from] == place]
        for k, (_, row) in enumerate(outgoing.iterrows()):
            dst = row[links_to]
            flows.append(-row["amount"])
            labels.append(None if dst in hubs else str(dst))
            ways.append(0 if k == 0 else (1 if k % 2 else -1))
        ends_here = not len(outgoing)
        if ends_here:  # an end with several bands in: one band out, as wide as all of them, named by it
            flows.append(-float(incoming["amount"].sum()))
            labels.append(str(place)), ways.append(0)
        for k in range(ins):  # the bands in: the first straight, the others from above and below in turn
            ways[k] = 0 if k == 0 else (1 if k % 2 else -1)
        prior = connect = None
        if feeds[place] is not None:
            parent = diagrams[index[feeds[place]]]
            out_at = next(k for k, (lab, f, dst) in enumerate(zip(parent["labels"], parent["flows"], parent["to"]))
                          if f < 0 and dst == place)
            prior, connect = index[feeds[place]], (out_at, joined)
            if ways[joined] != parent["orientations"][out_at]:  # a joined band keeps its way
                ways[joined] = parent["orientations"][out_at]
        index[place] = len(diagrams)
        diagrams.append(dict(name=str(place), flows=flows, labels=labels, orientations=ways, prior=prior,
                             connect=connect, to=[None] * ins + list(outgoing[links_to]) + [None] * ends_here))
    # every band of the table must be in the drawing: a band out of a diagram, or a named band into one
    drawn = set()
    for place in order:
        drawn.update((place, dst) for dst in links.loc[links[links_from] == place, links_to])
        drawn.update((src, place) for src in links.loc[links[links_to] == place, links_from]
                     if src in folded or src == feeds[place])
    lost = [(a, b) for a, b in zip(links[links_from], links[links_to]) if (a, b) not in drawn]
    if lost:
        raise SimplydataError(
            f".{word}() grows one diagram from one place, but {len(lost)} band(s) of this flow table are not joined "
            f"to it ({', '.join(f'{a} -> {b}' for a, b in lost[:5])}{' ...' if len(lost) > 5 else ''}) and would "
            "be lost. Draw each part on its own chart, or join them through one place.")
    return diagrams


def flow_band_colours(table, plan, links_from, links_to, colour, settings, word="draw_flow_bands"):
    """colour= on draw_flow_bands: (one colour for each diagram of the plan, legend [(name, colour)] or None).
    A colour name colours every piece; a column gives each piece the colour of its group, the value of that column
    on the rows of its place (the rows it sends from, or for an end drawn as a piece, the rows into it), one value
    for each place; with no colour= each piece its own colour, named by its place."""
    group, fixed = colour_role(table, colour)
    if group is None:
        if colour is None:
            return palette_for(pd.DataFrame({"d": range(len(plan))}), "d", settings), None
        return [default_colour(settings, fixed)] * len(plan), None
    rows = table.dropna(subset=[group])
    of_place = {}
    for d in plan:
        own = rows[rows[links_from].astype(str) == d["name"]]
        if not len(own):
            own = rows[rows[links_to].astype(str) == d["name"]]
        found = list(pd.unique(own[group]))
        if len(found) != 1:
            has = f"{len(found)} ({', '.join(map(str, found[:5]))})" if found else "none"
            raise SimplydataError(
                f'.{word}(colour="{group}") gives each piece of the diagram the colour of its group, so every place '
                f'that is a piece needs one value of "{group}" in its rows; "{d["name"]}" has {has}.')
        of_place[d["name"]] = found[0]
    used = rows[rows[group].isin(list(of_place.values()))]
    ch = _charts()
    colours = dict(zip(ch._level_order(used, group), palette_for(used, group, settings)))
    return [colours[of_place[d["name"]]] for d in plan], [(lv, c) for lv, c in colours.items()]


def _draw_flow_bands(ctx, links_from, links_to, strength=None, colour=None, transparency=None):
    """matplotlib.sankey.Sankey: add(flows=, labels=, orientations=, prior=, connect=) for each diagram of
    flow_plan, then finish(); the bands are as wide as the amounts (scale= 1 / the largest total)."""
    from matplotlib.sankey import Sankey

    table, n = frame_for(ctx.data, links_from=links_from, links_to=links_to,
                         **({"strength": strength} if strength is not None else {}))
    plan = flow_plan(table, n["links_from"], n["links_to"], n.get("strength"))
    ax = ctx.ax
    biggest = max(sum(f for f in d["flows"] if f > 0) for d in plan)
    colours, legend = flow_band_colours(table, plan, n["links_from"], n["links_to"], colour, ctx.settings)
    sankey = Sankey(ax=ax, scale=1.0 / biggest, unit="", format="%G", gap=0.25, offset=0.15)
    for d, c in zip(plan, colours):
        kw = dict(flows=d["flows"], labels=d["labels"], orientations=d["orientations"], facecolor=c,
                  edgecolor=c, alpha=opacity(transparency, 0.8), label=d["name"] if colour is None else None)
        if d["prior"] is not None:
            kw.update(prior=d["prior"], connect=d["connect"])
        sankey.add(**kw)
    drawn = sankey.finish()
    for d, part in zip(plan, drawn):
        part.patch.simplydata_flows = d["flows"]
    ax.set_aspect("equal", adjustable="box")  # Sankey's own "datalim" fights the fixed limits of the layout
    ax.set_xticks([])
    ax.set_yticks([])
    for side in ax.spines.values():
        side.set_visible(False)
    group = colour_role(table, colour)[0]
    if colour is None and len(plan) > 1:  # each piece in its own colour, named by its place
        ax.legend(loc="best")
    elif group is not None:  # the groups of colour=
        from matplotlib.patches import Patch

        ax.legend(handles=[Patch(color=c, alpha=opacity(transparency, 0.8), label=str(lv)) for lv, c in legend],
                  title=group, loc="best")
    ctx.store["flow_bands"] = plan
    _charts()._remember(ctx, "flow_bands", table, {"x": None, "y": None, "colour": None})


# ====================================================================== draw_polar: names round the circle, area
# the values of drawn_as= are charts.POLAR_DRAWN_AS (one tuple for every way draw_polar draws)


def polar_spokes(table, angle):
    """Names in angle=: one spoke for each name, evenly spaced, in the order the names first appear."""
    names = list(pd.unique(table[angle].dropna()))
    step = 2 * np.pi / len(names)
    return {name: k * step for k, name in enumerate(names)}, names


def check_polar_names(data, angle, full_turn, degrees):
    """True when angle= is a column of names (one spoke each); those take no full_turn= or degrees=False."""
    if not isinstance(angle, str) or angle not in data.columns or _charts()._is_number_column(data[angle]):
        return False
    if full_turn is not None or degrees is False:
        raise SimplydataError(f'angle="{angle}" holds names, so each name gets its own spoke, evenly spaced round the '
                              "circle: full_turn= and degrees= (which say how big a turn of numbers is) are not used. "
                              "Leave them out.")
    return True


def draw_polar_more(ctx, table, n, fixed, degrees, full_turn, compass, transparency, drawn_as, names):
    """draw_polar with names in angle= (a radar chart: one spoke for each name, evenly spaced, starting at the top
    and going round clockwise, matplotlib set_xticks with the names) and/or drawn_as="area" (each group's points
    joined round in order of angle, closed and filled: matplotlib plot and fill on polar axes). With names,
    drawn_as="lines" closes the loop the same way without the fill, and drawn_as="bars" draws one bar per spoke."""
    ch = _charts()
    ax = ctx.ax
    spokes = None
    width = None
    if names:
        spokes, order = polar_spokes(table, n["angle"])
        compass = True
        if drawn_as == "bars":  # one bar per spoke, as wide as charts' polar bars (0.8 of the gap between spokes)
            width = ch._polar_bar_width(list(spokes.values()))
    if compass:
        ax.set_theta_zero_location("N")
        ax.set_theta_direction(-1)
    for (name, rows), c in zip(ch._groups(table, n["colour"]), ch._group_colours(table, n["colour"], ctx, fixed)):
        if spokes is not None:
            theta = rows[n["angle"]].map(spokes).to_numpy(dtype=float)
        else:
            theta = rows[n["angle"]].to_numpy(dtype=float)
            if full_turn is not None:
                theta = theta / full_turn * 2 * np.pi
            elif degrees:
                theta = np.deg2rad(theta)
        r = rows[n["distance"]].to_numpy(dtype=float)
        label = None if name is None else str(name)
        if drawn_as in ("area", "lines"):  # "lines" reaches here only with names: a closed loop, not filled
            keep = np.isfinite(theta) & np.isfinite(r)
            theta, r = theta[keep], r[keep]
            sort = np.argsort(np.mod(theta, 2 * np.pi), kind="stable")
            theta, r = theta[sort], r[sort]
            loop_t, loop_r = np.r_[theta, theta[:1]], np.r_[r, r[:1]]
            if drawn_as == "area":
                ax.plot(loop_t, loop_r, color=c, linewidth=1.5, label=label)
                ax.fill(loop_t, loop_r, color=c, alpha=opacity(transparency, 0.25))
            else:
                ax.plot(loop_t, loop_r, color=c, label=label, zorder=3, alpha=opacity(transparency))
        elif drawn_as == "bars":  # names: one bar per spoke (repeated names are refused by draw_polar)
            keep = np.isfinite(theta) & np.isfinite(r)
            ax.bar(theta[keep], r[keep], width=width, color=c, label=label, zorder=3, alpha=opacity(transparency))
        else:
            ax.scatter(theta, r, color=c, label=label, zorder=3, alpha=opacity(transparency))
    if spokes is not None:
        ax.set_xticks([spokes[s] for s in order], labels=[str(s) for s in order])
    if n["colour"]:
        ax.legend(title=n["colour"], loc="upper left", bbox_to_anchor=(1.05, 1))
    to_radians = None if names else (2 * np.pi / full_turn if full_turn is not None else
                                     np.pi / 180 if degrees else 1.0)
    if to_radians is not None:  # put_ticks_x, set_range_x and get_scales_drawn read angles in this turn
        ax.simplydata_to_radians = to_radians
    ch._remember(ctx, "polar", table, {"x": n["angle"], "y": n["distance"], "colour": n["colour"]},
                 to_radians=to_radians, spokes=spokes)


# ====================================================================== draw_heatmap: squares by size, rings
HEATMAP_DRAWN_AS = ("cells", "squares by size")


def check_heatmap_shapes(drawn_as, in_rings, named, others):
    if drawn_as not in HEATMAP_DRAWN_AS:
        from .._errors import choice_error

        raise choice_error("draw_heatmap", "drawn_as", drawn_as, list(HEATMAP_DRAWN_AS))
    cues.check_switch("draw_heatmap", "in_rings", in_rings)
    if drawn_as != "cells" and in_rings:
        raise SimplydataError('in_rings=True colours segments of rings, and drawn_as="squares by size" draws squares: '
                              "choose one.")
    used = [name for name, on in others.items() if on]
    if drawn_as != "cells" and used:
        raise SimplydataError(f'drawn_as="squares by size" draws a square for each number, as big as the number, so '
                              f"it takes no {', '.join(u + '=' for u in used)}.")
    if in_rings:
        if len(named) < 3:
            raise SimplydataError('in_rings=True needs x= (round each ring), y= (the rings, from the middle out) and '
                                  'value=, for example chart.draw_heatmap(x="segment", y="ring", value="strain", '
                                  'in_rings=True).')
        if used:
            raise SimplydataError(f"in_rings=True colours segments of rings, so it takes no "
                                  f"{', '.join(u + '=' for u in used)}.")


def _draw_squares_by_size(ctx, x, y, value, transparency=None):
    """draw_heatmap(drawn_as="squares by size"), a Hinton diagram: a square for each number, its side in proportion
    to the square root of the size of the number (so its area to the size), coloured by the end of the colour scale
    on the number's side of 0 (matplotlib Rectangle patches in a PatchCollection)."""
    from matplotlib.collections import PatchCollection
    from matplotlib.patches import Patch, Rectangle

    ch = _charts()
    wide, label = ch._heatmap_table(ctx, x, y, value)
    values = wide.to_numpy(dtype=float)
    if not np.isfinite(values).any():
        raise SimplydataError(".draw_heatmap() found no numbers to draw.")
    biggest = np.nanmax(np.abs(values)) or 1.0
    cmap = matplotlib.colormaps["RdBu_r"]  # the two ends of the usual two-sided scale (middle 0)
    if scales.wanted(ctx.settings):  # chart.use_colour_scale(...): the two ends of its colours
        cmap = scales.scale_for(ctx, values, "draw_heatmap", diverge_at_zero=True)[0]
    elif cues.in_black_and_white(ctx):
        cmap = matplotlib.colormaps["Greys_r"]
    above, below = cmap(1.0), cmap(0.0)
    squares, colours = [], []
    rows, cols = values.shape
    for i in range(rows):
        for j in range(cols):
            v = values[i, j]
            if not np.isfinite(v) or v == 0:
                continue
            side = math.sqrt(abs(v) / biggest) * 0.95
            squares.append(Rectangle((j + 0.5 - side / 2, i + 0.5 - side / 2), side, side))
            colours.append(above if v > 0 else below)
    ax = ctx.ax
    ax.add_collection(PatchCollection(squares, facecolors=colours, edgecolors="none", alpha=opacity(transparency)))
    ax.set_xlim(0, cols)
    ax.set_ylim(rows, 0)
    ax.set_aspect("equal", adjustable="box")
    ax.set_xticks(np.arange(cols) + 0.5, labels=[str(c) for c in wide.columns])
    ax.set_yticks(np.arange(rows) + 0.5, labels=[str(r) for r in wide.index])
    ax.set_xlabel(wide.columns.name or "")
    ax.set_ylabel(wide.index.name or "")
    ax.grid(False)
    ax.legend(handles=[Patch(color=above, label="above 0"), Patch(color=below, label="below 0")],
              loc="upper left", bbox_to_anchor=(1.02, 1), title=label)
    ctx.store["heatmap_table"] = wide
    ctx.last = dict(kind="heatmap", table=wide, x=None, y=None, colour=None)


def _draw_rings(ctx, x, y, value, transparency=None):
    """draw_heatmap(in_rings=True), a bullseye: on polar axes, one ring for each y (the first in the middle), cut
    into as many equal segments as that ring has x values, each coloured by its value (matplotlib Axes.bar with
    width= and bottom=, as the gallery's left ventricle bullseye)."""
    ch = _charts()
    table, n = ch._frame(ctx, on_x=None, on_y=None, x=x, y=y, value=value)
    cells = table.dropna(subset=[n["x"], n["y"], n["value"]])
    cells = cells.groupby([n["y"], n["x"]], sort=False, as_index=False)[n["value"]].mean()
    rings = list(pd.unique(cells[n["y"]]))
    if ch._ordered(cells[n["y"]]):
        rings = sorted(rings)
    if len(ctx.axes) > 1 and (ctx.settings.get("split") or {}).get("same_y", True):
        # small charts share one set of ring names: every chart gets the rings of the whole table, in its order
        rings = whole_levels(table, n["y"]) or rings
    cmap, norm, extend = _scale(ctx, cells[n["value"]].to_numpy(float), "draw_heatmap")
    ax = ctx.ax
    ax.set_theta_zero_location("N")
    ax.set_theta_direction(-1)
    for k, ring in enumerate(rings):
        part = cells[cells[n["y"]] == ring]
        if ch._ordered(part[n["x"]]):
            part = part.sort_values(n["x"])
        if part.empty:  # a ring that this small chart has no numbers for stays blank
            continue
        width = 2 * np.pi / len(part)
        theta = np.arange(len(part)) * width + width / 2
        ax.bar(theta, np.ones(len(part)), width=width, bottom=k, align="center",
               color=cmap(norm(part[n["value"]].to_numpy(float))), edgecolor=matplotlib.rcParams["axes.facecolor"],
               linewidth=1.0, alpha=opacity(transparency))
    ax.set_ylim(0, len(rings))
    ax.set_yticks(np.arange(len(rings)) + 0.5, labels=[str(r) for r in rings])
    ax.set_xticks([])
    ax.grid(False)
    mappable = matplotlib.cm.ScalarMappable(norm=norm, cmap=cmap)
    mappable.set_array(cells[n["value"]].to_numpy(float))
    _colour_bar(ctx, mappable, n["value"], shrink=0.8, pad=0.1, **_bar_extend(extend))
    ctx.store["rings"] = cells
    ctx.last = dict(kind="heatmap", table=cells, x=None, y=None, colour=None)


# ====================================================================== draw_dots(packed_together=True)
PACK_MOST = 3000  # dots: each new circle is tried at 36 places round each circle already placed
# (measured 2026-11-29 on the owner's laptop: 3,000 circles packed in 2 to 5 s, 4 to 10 s with drawing, by the
# size spread; 1,000 in under 1 s. The first version took 5.7 s for 200 and did not finish 1,000 in 10 minutes)
PACK_ANGLES = 36
# memory: 36 places round each circle (two numbers each, with working copies), and the places tried at one time
# against every circle placed (PACK_BATCH x circles numbers, three working copies)
PACK_BYTES_PER_CIRCLE = PACK_ANGLES * 2 * 8 * 3
PACK_BATCH = 64
SQUARES = 2 ** 32  # numbering the squares of pack_circles: column * SQUARES + row
PACK_FIRST = 256  # the places nearest the middle sorted first; the rest only when none of them is free


def pack_circles(radii):
    """Circles placed one by one, biggest first, each touching one placed already, at the free place nearest the
    middle (tried at 36 angles round every placed circle). Gives the centres in the order of radii.

    A place round circle j that is covered by another circle even for a circle of size 0 stays covered for every
    later circle (later circles are no bigger and more are placed: if |p - c_i| < r_i + gap, the place for a circle
    of radius r lies r further out, so at most |p - c_i| + r from c_i), so it is dropped for good. Only the places
    still open are sorted and tried, in the same order as trying all of them, so each circle ends where trying every
    place puts it, without trying the covered places again (3,000 circles in seconds instead of hours)."""
    radii = np.asarray(radii, dtype=float)
    count = len(radii)
    need_memory("draw_dots", PACK_BYTES_PER_CIRCLE * count + PACK_BATCH * count * 8 * 3,
                f"the places tried round {count:,} circles (packed_together=True)",
                "Keep fewer rows first, such as the biggest with table.keep_rows_where(...).")
    order = np.argsort(-radii, kind="stable")
    centres = np.zeros((count, 2))
    if not count:
        return centres
    ways = np.linspace(0, 2 * np.pi, PACK_ANGLES, endpoint=False)
    ways = np.stack([np.cos(ways), np.sin(ways)], axis=1)
    gap = 0.02 * radii.max()
    # the circles in the order placed, and the places round them still open, by number (circle k * 36 + angle: the
    # order in which every place would be tried when two are as near the middle)
    done_c = np.zeros((count, 2))
    done_r = radii[order]
    margin = 1e-9 * (1.0 + radii.max())  # so that rounding never drops a place that is still open
    is_open = np.zeros(count * PACK_ANGLES, dtype=bool)
    at_zero = np.zeros((count * PACK_ANGLES, 2))  # each place for a circle of size 0

    def cover(k):
        """Drop the places round circles 0..k-1 that circle k covers, and the places round circle k that circles
        0..k-1 cover. Only circles that nearly touch circle k (closer than their radii and two gaps) can do either."""
        near = np.flatnonzero(np.hypot(*(done_c[:k] - done_c[k]).T) < done_r[:k] + done_r[k] + 2 * gap + margin)
        live = (near[:, None] * PACK_ANGLES + np.arange(PACK_ANGLES)[None, :]).ravel()
        live = live[is_open[live]]
        if len(live):
            hit = np.hypot(*(at_zero[live] - done_c[k]).T) < done_r[k] + gap * 0.999 - margin
            is_open[live[hit]] = False
        own = slice(k * PACK_ANGLES, (k + 1) * PACK_ANGLES)
        at_zero[own] = done_c[k] + (done_r[k] + gap) * ways
        d = np.hypot(at_zero[own, 0][:, None] - done_c[near, 0][None, :],
                     at_zero[own, 1][:, None] - done_c[near, 1][None, :])
        is_open[own] = ~(d < done_r[near][None, :] + gap * 0.999 - margin).any(axis=1)

    # a place found covered for a circle of radius r, by a depth s (the most that a circle overlaps it), stays covered
    # for every smaller circle down to r - s/2 (the place moves in by r - r', and the circle shrinks by as much), so
    # it is not tried again until the circles get that small: still_covered_down_to holds r - s/2 (with the margin)
    still_covered_down_to = np.full(count * PACK_ANGLES, np.inf)
    # squares as wide as the reach of the biggest circle (its radius, the next circle's and the gap, twice over
    # with room), each circle numbered by the square its middle is in
    side = 2.5 * (done_r[0] + gap) + margin
    steps = np.array([(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1)], dtype=np.int64)
    square = np.zeros(count, dtype=np.int64)
    cover(0)
    for k in range(1, count):
        i, r = order[k], radii[order[k]]
        live = np.flatnonzero(is_open[:k * PACK_ANGLES] & (r <= still_covered_down_to[:k * PACK_ANGLES]))
        owner = live // PACK_ANGLES
        reach = done_r[owner] + r + gap
        cand = done_c[owner] + reach[:, None] * ways[live % PACK_ANGLES]
        middle = np.average(done_c[:k], axis=0, weights=done_r[:k] ** 2)
        nearness = np.hypot(*(cand - middle).T)
        # the nearest places first (np.partition), sorted, then the rest only when none of them is free: the same
        # order as sorting them all (stable: places as near as each other in the order of their numbers)
        if len(live) > PACK_FIRST:
            cut = np.partition(nearness, PACK_FIRST - 1)[PACK_FIRST - 1]
            parts = (np.flatnonzero(nearness <= cut), np.flatnonzero(nearness > cut))
        else:
            parts = (np.arange(len(live)),)
        least = done_r[:k] + r + gap * 0.999
        for part in parts:
            part = part[np.argsort(nearness[part], kind="stable")]
            for start in range(0, len(part), PACK_BATCH):
                rows = part[start:start + PACK_BATCH]
                batch = cand[rows]
                # only circles in the squares round these places can cover them (a square is wider than any
                # circle's reach): the others are farther than their radius, r and the gap
                around = (np.floor(batch / side).astype(np.int64)[:, None, :] + steps[None, :, :]).reshape(-1, 2)
                near = np.flatnonzero(np.isin(square[:k], around[:, 0] * SQUARES + around[:, 1]))
                d = np.hypot(done_c[near, 0][None, :] - batch[:, 0][:, None],
                             done_c[near, 1][None, :] - batch[:, 1][:, None])
                free = np.flatnonzero((d >= least[near][None, :]).all(axis=1))
                upto = free[0] if len(free) else len(batch)
                depth = (least[near][None, :] - d[:upto]).max(axis=1, initial=-np.inf)
                still_covered_down_to[live[rows[:upto]]] = r - depth / 2 + margin
                if len(free):
                    centres[i] = batch[free[0]]
                    break
            else:
                continue
            break
        done_c[k] = centres[i]
        column, row = np.floor(done_c[k] / side).astype(np.int64)
        square[k] = column * SQUARES + row
        cover(k)
    return centres


def _draw_packed_dots(ctx, size, colour=None, transparency=None):
    """draw_dots(packed_together=True), packed bubbles: a circle for each row, its area in proportion to size=, the
    circles packed together round the middle without axes (matplotlib Circle patches)."""
    from matplotlib.patches import Circle, Patch

    ch = _charts()
    group, fixed = colour_role(ctx.data, colour)
    table, n = ch._frame(ctx, on_x=None, on_y=None, size=size, colour=group)
    table = table.dropna(subset=[n["size"]]).reset_index(drop=True)
    values = table[n["size"]].to_numpy(float)
    if (values < 0).any():
        raise SimplydataError(f'draw_dots(packed_together=True) makes each circle as big as size="{n["size"]}", so it '
                              "needs sizes of 0 or more.")
    radii = np.sqrt(values / np.pi)
    centres = pack_circles(radii)
    ax = ctx.ax
    g = n.get("colour")
    if g:
        levels = ch._level_order(table, g)
        colour_of = dict(zip(levels, palette_for(table, g, ctx.settings)))
        faces = [colour_of[v] for v in table[g]]
    else:
        faces = [default_colour(ctx.settings, fixed)] * len(table)
    # add_artist, not add_patch: the same Circle in ax.patches, without add_patch working out the data limits of
    # each circle from its curves (seconds for 3,000 circles); the limits of all of them are set once below
    for (cx, cy), r, c in zip(centres, radii, faces):
        ax.add_artist(Circle((cx, cy), r, facecolor=c, edgecolor="none", alpha=opacity(transparency, 0.85)))
    if len(table):
        reach = np.max(np.abs(centres) + radii[:, None]) * 1.05
        ax.update_datalim([(-reach, -reach), (reach, reach)])
        ax.set_xlim(-reach, reach)
        ax.set_ylim(-reach, reach)
    ax.set_aspect("equal", adjustable="box")
    ax.set_axis_off()
    if g:
        ax.legend(handles=[Patch(color=colour_of[lv], label=str(lv)) for lv in levels], title=g,
                  loc="upper left", bbox_to_anchor=(1.0, 1.0))
    # the places of the circles stay inside (ctx.store), not as columns of the table the next words read: the
    # circles have no x or y, and only the user's own columns are shown (write_names_on_dots reads the places)
    ctx.store["packed"] = (centres, radii)
    ch._remember(ctx, "dots", table, {"x": None, "y": None, "colour": g}, packed=True)


def names_in_circles(ctx, names):
    """write_names_on_dots after draw_dots(packed_together=True): each name in the middle of its circle."""
    centres, _ = ctx.store["packed"]
    for (cx, cy), name in zip(centres, names):
        if name is None or (isinstance(name, float) and np.isnan(name)):
            continue
        note = ctx.ax.text(cx, cy, str(name), ha="center", va="center", fontsize="small")
        note.simplydata_part = "name on dot"


# ====================================================================== draw_bars(with_table_under=True)
def _table_under_bars(ctx, bars_step=None):
    """draw_bars(with_table_under=True): the numbers of the bars as a table under the chart (matplotlib Axes.table,
    loc="bottom"): one row for each colour group, one column for each x; the names along x move into the table.
    Only the bars of the draw_bars that asked for the table (bars_step: each drawn bar remembers the step that drew
    it), not bars another word or another draw_bars put on the same chart."""
    from matplotlib.container import BarContainer

    ax = ctx.ax
    bars = [c for c in ax.containers if isinstance(c, BarContainer) and len(c.patches)
            and getattr(c.patches[0], "simplydata_step", None) is bars_step]
    if not bars:
        raise SimplydataError("with_table_under=True writes the numbers of the bars, but no bars were drawn.")
    names = [t.get_text() for t in ax.get_xticklabels()]
    places = list(ax.get_xticks())
    rows, labels = [], []
    legend = ax.get_legend()
    names_in_legend = [t.get_text() for t in legend.get_texts()] if legend is not None else []
    nice = _charts()._nice_number
    for k, c in enumerate(bars):
        at = {round(p.get_x() + p.get_width() / 2, 6): v for p, v in zip(c.patches, c.datavalues)}
        row = []
        for place in places:
            near = [v for p, v in at.items() if abs(p - place) < 0.5]
            row.append(nice(near[0]) if near else "")
        rows.append(row)
    own = [str(c.get_label()) for c in bars]  # the colour group of each bar set, as matplotlib labelled it
    if all(lab and not lab.startswith("_") for lab in own):
        labels = own
    elif len(names_in_legend) == len(bars):  # one bar set for each colour group, in the legend's order
        labels = names_in_legend
    else:
        labels = [(ctx.last or {}).get("y") or ""] * len(bars)
    table = ax.table(cellText=rows, rowLabels=labels, colLabels=names, loc="bottom", cellLoc="center")
    table.simplydata_part = "table under"
    ax.set_xticks(places, labels=[""] * len(places))
    ax.tick_params(axis="x", length=0)
    ax.set_xlabel("")
    if ax.get_legend() is not None and len(bars) > 1:
        ax.get_legend().remove()  # the row names of the table say which colour is which
        for cell_row, c in zip(range(1, len(rows) + 1), bars):
            cell = table[cell_row, -1]
            cell.set_facecolor(c.patches[0].get_facecolor())
            cell.set_alpha(0.6)
    ctx.store["table_under"] = (labels, names, rows)


# ====================================================================== draw_error_bars(column_z=)
def draw_error_bars_3d(ctx, column):
    """draw_error_bars(column_z=) after draw_dots_3d: matplotlib Axes3D.errorbar(x, y, z, zerr=) with the sizes from
    a column (or the size below and above from two columns), one colour per group as the dots."""
    from .stats import _error_sizes

    last = ctx.last
    if not last or last.get("kind") != "dots_3d":
        raise SimplydataError("draw_error_bars(column_z=) draws error bars up and down a 3D chart, so it goes after "
                              'chart.draw_dots_3d(x=..., y=..., z=...).')
    table, x, y, z, group = last["table"], last["x"], last["y"], last["z"], last["colour"]
    below, above = _error_sizes(table, column, "column_z")
    data = table.assign(_lo=below.to_numpy(), _hi=above.to_numpy())
    ax = ctx.ax
    ch = _charts()
    if group and ch._is_number_column(table[group]) and (table[group].nunique() > 8 or scales.wanted(ctx.settings)):
        # the dots have a colour scale (draw_dots_3d's rule): each bar in the colour of its dot, from the same scale
        values = pd.to_numeric(data[group], errors="coerce").to_numpy(float)
        if scales.wanted(ctx.settings):
            cmap, norm, _, _ = scales.scale_for(ctx, data[group], "draw_dots_3d")
        else:
            from matplotlib import colors as mcolors

            cmap = matplotlib.colormaps[cues.colour_map(ctx)]
            finite = values[np.isfinite(values)]
            norm = mcolors.Normalize(*((finite.min(), finite.max()) if len(finite) else (0.0, 1.0)))
        row_colours = [tuple(c) for c in cmap(norm(values))]
        groups = [(data[[rc == c for rc in row_colours]], c) for c in dict.fromkeys(row_colours)]
    else:  # one colour for each group, or the dots' one colour, as draw_dots_3d gave them
        groups = [(rows, c) for (_, rows), c in zip(ch._groups(data, group),
                                                     ch._group_colours(data, group, ctx, last.get("fixed_colour")))]
    for part, c in groups:
        part = part.dropna(subset=[x, y, z, "_lo", "_hi"])
        ax.errorbar(part[x].to_numpy(float), part[y].to_numpy(float), part[z].to_numpy(float),
                    zerr=np.vstack([part["_lo"].to_numpy(float), part["_hi"].to_numpy(float)]), fmt="none",
                    ecolor=c, capsize=3, elinewidth=1.2)


# ====================================================================== write_note(z=), plain log ticks on 3D
def note_3d(ctx, text, x, y, z, box_style):
    """write_note on a 3D chart: matplotlib Axes3D.text(x, y, z, text) at that place in the box."""
    ax = ctx.ax
    if ax.name != THREE_D:
        raise SimplydataError('write_note(z=) places a note in a 3D chart; this chart is flat, so leave out z=.')
    if z is None:
        raise SimplydataError('write_note on a 3D chart needs the height too: x=, y= and z=, for example '
                              'chart.write_note("top", x=0, y=0, z=1); or where="top left" for a fixed place.')
    note = ax.text(float(x), float(y), float(z), text, ha="center", va="bottom", bbox=box_style, zorder=5)
    note.simplydata_part = "note"
    return note


def plain_log_ticks(axis):
    """The numbers on a log axis of a 3D chart written plainly (2, 3, 20 ...) instead of "2 × 10⁰": matplotlib's own
    choice of which ticks get a number is kept (LogFormatterSciNotation), only the way they are written changes."""
    from matplotlib import ticker

    class _Plain(ticker.LogFormatterSciNotation):
        def __call__(self, x, pos=None):
            shown = super().__call__(x, pos)
            return f"{x:g}" if shown else ""

    axis.set_major_formatter(_Plain())
    axis.set_minor_formatter(_Plain(labelOnlyBase=False))


def _set_log_z(ctx, through_zero=False):
    """use_log_scale_z(): matplotlib Axes3D.set_zscale("log") ("symlog" with through_zero=True), the numbers plain."""
    from .more_charts import _need_3d

    _need_3d(ctx, "use_log_scale_z")
    ctx.ax.set_zscale("symlog" if through_zero else "log")
    plain_log_ticks(ctx.ax.zaxis)


def _check_log_z(ctx):
    last = ctx.last or {}
    col, table = last.get("z"), last.get("table")
    if col is None or table is None or col not in getattr(table, "columns", []):
        return
    values = pd.to_numeric(table[col], errors="coerce").to_numpy(float)
    bad = values[np.isfinite(values) & (values <= 0)]
    if len(bad):
        raise SimplydataError(
            f'.use_log_scale_z() cannot show zero or negative numbers, and "{col}" has {len(bad)} of them (smallest: '
            f"{bad.min():g}).\nA log scale only works when every value is bigger than 0. You can:\n"
            "  * remove those rows from your table first, or\n"
            "  * use .use_log_scale_z(through_zero=True), which is straight close to 0.")


# ====================================================================== the words
def _xyz_or_none(word, x, y, z, example):
    if x is None or y is None or z is None:
        raise SimplydataError(f".{word}() needs x=, y= and z=, for example {example}.")


class Gallery56Words:
    """More chart words, for 3D charts and flows."""

    @friendly
    def draw_contour_3d(self: _Same, x=None, y=None, z=None, filled=True, transparency=None, thickness=None,
                        value=None, drawn_as="lines") -> _Same:
        """Lines of equal height drawn at their own height inside a 3D box (filled bands normally).
        chart = sdata.chart(sdata.get_example("island"))
        chart.draw_contour_3d(x="east", y="north", z="height")

        The same as draw_contour, standing in 3D: z= is the height. The points can be a full grid or scattered
        (scattered points are joined by triangles, matplotlib tricontour). filled=False draws only the lines;
        drawn_as="ribbons" (with filled=False) pulls each line out into a ribbon that reaches down (matplotlib
        contour extend3d=True). chart.use_colour_scale(...) chooses the colours. transparency=0.3 lets what is
        behind show through; thickness= sets the width of the lines. value= means the same as z=.
        """
        word = "draw_contour_3d"
        ch = _charts()
        z = ch._value_or_z(word, z, value, first="z", second="value")
        transparency = check_transparency(word, transparency)
        thickness = check_thickness(word, thickness)
        self._yes_no(word, filled=filled)
        self._check_choice(word, "drawn_as", drawn_as, CONTOUR_3D_DRAWN_AS)
        if drawn_as == "ribbons" and filled:
            raise SimplydataError('drawn_as="ribbons" pulls the level lines out into ribbons, so it needs '
                                  'filled=False: chart.draw_contour_3d(x="east", y="north", z="height", filled=False, '
                                  'drawn_as="ribbons").')
        self._xyz(word, x, y, z)
        self._need_axes(word, THREE_D)
        return self._add(word, "draw", _draw_contour_3d, x=x, y=y, z=z, filled=filled, transparency=transparency,
                         thickness=thickness, drawn_as=drawn_as)

    @friendly
    def draw_sticks_3d(self: _Same, x=None, y=None, z=None, colour=None, transparency=None, thickness=None) -> _Same:
        """A stick from the floor of a 3D box up to each point, with a dot on top (a 3D stem chart).
        chart = sdata.chart(sdata.get_example("stations"))
        chart.draw_sticks_3d(x="east", y="north", z="zinc")

        x= and y= are where each stick stands, z= how high it goes (sticks go down for numbers below 0).
        colour= a column of groups gives each group its own colour, or colour="red" one colour (matplotlib Axes3D.stem).
        transparency=0.3 lets what is behind show through; thickness= sets the width of the sticks.
        """
        word = "draw_sticks_3d"
        transparency = check_transparency(word, transparency)
        thickness = check_thickness(word, thickness)
        group, _ = colour_role(self._data, colour)
        _xyz_or_none(word, x, y, z, 'chart.draw_sticks_3d(x="east", y="north", z="zinc")')
        self._xyz(word, x, y, z, colour=group)
        self._need_axes(word, THREE_D)
        return self._add(word, "draw", _draw_sticks_3d, x=x, y=y, z=z, colour=colour, transparency=transparency,
                         thickness=thickness)

    @friendly
    def draw_cubes_3d(self: _Same, x=None, y=None, z=None, colour=None, drawn_as="cubes", transparency=None) -> _Same:
        """Small cubes filled in a 3D grid (voxels): one cube for each row, at whole-number places.
        table = sdata.get_example("island")
        table.add_column("level", "height // 30")
        chart = sdata.chart(table)
        chart.draw_cubes_3d(x="east", y="north", z="level")

        x=, y= and z= are whole numbers (1, 2, 3 ...): the place of each cube. colour= a column of groups gives each
        group its own colour, a column of many numbers a colour scale (with a colour bar), or colour="red" one colour.
        On a block of numbers with three directions, block.start_chart().draw_cubes_3d() draws a cube for every
        cell that is not 0 (or not False), coloured by its value when the values are more than yes or no.
        drawn_as="outside faces" colours only the outside of a full box of values, smoothly (a box of data seen
        from outside), with colour= the column of values (matplotlib Axes3D.voxels; contourf on the faces).
        transparency=0.5 lets the cubes behind show through.
        """
        word = "draw_cubes_3d"
        transparency = check_transparency(word, transparency)
        self._check_choice(word, "drawn_as", drawn_as, CUBES_DRAWN_AS)
        directions = self._settings.get("block_directions")
        if x is None and y is None and z is None and directions:
            if colour is not None:
                check(self._data, colour=colour_role(self._data, colour)[0])
        else:
            _xyz_or_none(word, x, y, z, 'chart.draw_cubes_3d(x="east", y="north", z="level")')
            group, _ = colour_role(self._data, colour)
            check(self._data, x=x, y=y, z=z, colour=group)
            _charts()._check_numbers(self._data, word, x=x, y=y, z=z)
            for role, col in (("x", x), ("y", y), ("z", z)):
                if isinstance(col, str):
                    _whole_places(self._data[col].dropna(), word, role)
        self._need_axes(word, THREE_D)
        return self._add(word, "draw", _draw_cubes_3d, x=x, y=y, z=z, colour=colour, drawn_as=drawn_as,
                         transparency=transparency)

    @friendly(others={"x_part": "part_x", "y_part": "part_y"})
    def draw_flow_arrows(self: _Same, x=None, y=None, part_x=None, part_y=None, colour=None, direction=None,
                         speed=None, drawn_as="arrows", legend_arrow=None, unit=None, at_true_length=False,
                         slope_of=None, colour_changes_with=None, transparency=None) -> _Same:
        """An arrow at each point that shows a direction and a strength (currents, wind, any field of directions).
        chart = sdata.chart(sdata.get_example("island"))
        chart.draw_flow_arrows(x="east", y="north", slope_of="height")

        Give the parts of each arrow along x and along y: part_x="u", part_y="v" (x_part= and y_part= work too);
        or direction="current_direction" (compass degrees, the way it goes: 0 north, 90 east) with speed=. Wind
        is often given as where it came from, as the "wind_direction" of sdata.get_example("weather") (draw_wind_rose
        reads it that way): add 180 first, table.add_column("wind_to", "(wind_direction + 180) % 360"), then
        direction="wind_to". Or slope_of="height": arrows that point uphill, longer where it is steeper (for the way down, add a column of
        minus the values first). colour="depth" colours the arrows by a column (a colour scale for numbers, one
        colour per group for words), colour="red" one colour; colour_changes_with="speed" colours them by their
        length, the speed of the flow (when the table has no column called "speed"; colour_changes_with= a column
        name colours them by that column, a column called "speed" too). transparency=0.3 lets what is behind show
        through.
        drawn_as="wind barbs" draws the weather-map marks instead ("barbs" works too: a long feather is 10, a
        short one 5, a flag 50); drawn_as="flow lines" draws lines that follow the flow (streamlines).
        legend_arrow=1 with unit="m/s" adds an arrow that shows how long 1 m/s is; at_true_length=True makes each
        arrow as long as its parts in the units of the axes (matplotlib quiver, quiverkey, barbs, streamplot).
        """
        word = "draw_flow_arrows"
        ch = _charts()
        transparency = check_transparency(word, transparency)
        ways = [w for w, on in (("parts", part_x is not None or part_y is not None),
                                ("direction", direction is not None or speed is not None),
                                ("slope", slope_of is not None)) if on]
        example = 'chart.draw_flow_arrows(x="east", y="north", part_x="u", part_y="v")'
        if x is None or y is None:
            raise SimplydataError(f".{word}() needs x= and y=, the places of the arrows, for example {example}.")
        if len(ways) != 1:
            raise SimplydataError(
                f".{word}() needs one way to know each arrow: part_x= and part_y= (the parts along x and y), or "
                "direction= and speed=, or slope_of= a column of values" + (", not more than one." if ways else
                                                                          f". For example {example}."))
        way = ways[0]
        if way == "parts" and (part_x is None or part_y is None):
            raise SimplydataError(f".{word}() needs both parts: part_x= and part_y=, for example {example}.")
        if way == "direction" and (direction is None or speed is None):
            raise SimplydataError(f'.{word}() needs both direction= and speed=, for example chart.{word}(x="lon", '
                                  'y="lat", direction="current_direction", speed="current_speed").')
        self._check_choice(word, "drawn_as", drawn_as, FLOW_DRAWN_AS)
        cues.check_switch(word, "at_true_length", at_true_length)
        arrows = drawn_as == "arrows"
        if legend_arrow is not None:
            if not _is_number(legend_arrow) or legend_arrow <= 0:
                raise SimplydataError(f"legend_arrow= in .{word}() is the length the key arrow shows, a number above "
                                      f"0 such as legend_arrow=1, not {legend_arrow!r}.")
            if not arrows:
                raise SimplydataError(f'legend_arrow= adds a key arrow to the arrows; drawn_as="{drawn_as}" draws no '
                                      "arrows to measure.")
        if unit is not None:
            if legend_arrow is None:
                raise SimplydataError('unit= is written after the number of the key arrow, so it needs legend_arrow=, '
                                      'for example legend_arrow=1, unit="m/s".')
            if not isinstance(unit, str):
                raise SimplydataError(f'unit= in .{word}() is a few words, such as unit="m/s", not {unit!r}.')
        if at_true_length and not arrows:
            raise SimplydataError(f'at_true_length=True sets the length of the arrows; drawn_as="{drawn_as}" draws no '
                                  "arrows.")
        group, fixed = colour_role(self._data, colour)
        if drawn_as == "flow lines" and group is not None:
            raise SimplydataError('drawn_as="flow lines" draws lines between the points, so colour= is one colour '
                                  'name; colour_changes_with= colours the lines by a column or by "speed".')
        if colour_changes_with is not None:
            ok = isinstance(colour_changes_with, str) and (colour_changes_with in self._data.columns
                                                           or colour_changes_with == "speed")
            if not ok:
                raise column_error(colour_changes_with, self._data.columns)
            if colour is not None:
                raise SimplydataError("colour= gives the arrows one colour or colours them by a column, and "
                                      "colour_changes_with= colours them by a column too: choose one.")
        if way == "slope" and (group is not None or (colour_changes_with is not None
                                                     and colour_changes_with in self._data.columns)):
            raise SimplydataError('slope_of= works the arrows out from the grid of values, so it takes no colour= '
                                  'column or colour_changes_with= column; colour_changes_with="speed" colours them by '
                                  "how steep.")
        roles = dict(x=x, y=y, part_x=part_x, part_y=part_y, direction=direction, speed=speed, slope_of=slope_of)
        check(self._data, colour=group, **{k: v for k, v in roles.items() if v is not None})
        ch._check_numbers(self._data, word, **{k: v for k, v in roles.items() if v is not None})
        self._need_axes(word)
        return self._add(word, "draw", _draw_flow_arrows, x=x, y=y, way=way, part_x=part_x, part_y=part_y,
                         direction=direction, speed=speed, slope_of=slope_of, colour=colour,
                         colour_changes_with=colour_changes_with, drawn_as=drawn_as, legend_arrow=legend_arrow,
                         unit=unit, true_length=at_true_length, transparency=transparency)

    @friendly(others={"x_part": "part_x", "y_part": "part_y"})
    def draw_flow_arrows_3d(self: _Same, x=None, y=None, z=None, part_x=None, part_y=None, part_z=None, colour=None,
                            transparency=None) -> _Same:
        """An arrow at each point of a 3D box, from its parts along x, y and z.
        table = sdata.get_example("island")
        table.add_column("u", "7 - north")
        table.add_column("v", "east - 7")
        table.add_column("w", "height / 50")
        chart = sdata.chart(table)
        chart.draw_flow_arrows_3d(x="east", y="north", z="height", part_x="u", part_y="v", part_z="w")

        Each arrow is as long as its parts in the units of the axes (matplotlib Axes3D.quiver).
        x_part= and y_part= work too. colour= a column of groups gives each group its own colour, a column of many numbers a
        colour scale (with a colour bar), colour="red" one colour; transparency=0.3 lets what is behind show through.
        """
        word = "draw_flow_arrows_3d"
        transparency = check_transparency(word, transparency)
        example = ('chart.draw_flow_arrows_3d(x="east", y="north", z="height", part_x="u", part_y="v", '
                   'part_z="w")')
        if any(v is None for v in (x, y, z, part_x, part_y, part_z)):
            raise SimplydataError(f".{word}() needs x=, y= and z= (the places) and part_x=, part_y= and part_z= (the "
                                  f"parts of each arrow), for example {example}.")
        roles = dict(x=x, y=y, z=z, part_x=part_x, part_y=part_y, part_z=part_z)
        group, _ = colour_role(self._data, colour)
        check(self._data, colour=group, **roles)
        _charts()._check_numbers(self._data, word, **roles)
        self._need_axes(word, THREE_D)
        return self._add(word, "draw", _draw_flow_arrows_3d, colour=colour, transparency=transparency, **roles)

    @friendly
    def use_log_scale_z(self: _Same, through_zero=False) -> _Same:
        """A log scale on the z-axis (the height) of a 3D chart: 1, 10, 100, 1000 are evenly spaced.
        chart.use_log_scale_z() (with chart.draw_dots_3d(x="hours", y="height", z="marks") on
        sdata.get_example("marks"))

        through_zero=True also shows 0 and numbers below it: the scale is straight close to 0 and a log scale
        further out, on both sides (matplotlib Axes3D.set_zscale "log", or "symlog"). The numbers are written
        plainly (2, 20, 200), as on flat charts.
        """
        if not isinstance(through_zero, bool):
            raise SimplydataError(f".use_log_scale_z() needs through_zero=True or through_zero=False, not "
                                  f"{through_zero!r}.")
        self._steps = [s for s in self._steps if s.name != "scale_z"]  # one scale for an axis (use_scale_z)
        self._replace("log_scale_z", "setup", _set_log_z, through_zero=through_zero)
        if through_zero:
            self._steps = [s for s in self._steps if s.name != "log_scale_z_check"]
            return self
        return self._replace("log_scale_z_check", "axes", _check_log_z)

    @friendly
    def use_scale_z(self: _Same, scale) -> _Same:
        """Another scale on the z-axis (the height) of a 3D chart: "even", "square root", "logit" or "asinh".
        chart.use_scale_z("asinh") (with chart.draw_dots_3d(x="hours", y="height", z="marks") on
        sdata.get_example("marks"))

        The z-axis sibling of use_scale_x and use_scale_y, with the same scales: "even" is the ordinary, evenly
        spaced scale and takes back use_log_scale_z() or another scale ("linear", matplotlib's name, works too);
        "square root" spreads out small numbers (counts); "logit" spreads out shares near 0 and 1; "asinh" is like a
        log scale that also shows 0 and numbers below it (matplotlib Axes3D.set_zscale). Pictures only.
        """
        return self._scale_word("z", scale)

    @friendly
    def draw_triangles_between_points(self: _Same, x=None, y=None, triangles_from=None, colour=None,
                                      smoothed=False, transparency=None, thickness=None) -> _Same:
        """The triangles that join scattered points (a triangle mesh), or triangles of your own.
        chart = sdata.chart(sdata.get_example("stations"))
        chart.draw_triangles_between_points(x="east", y="north")

        The points are joined into the triangles with no point inside any triangle's circle (Delaunay), the
        same triangles as table.find_triangles_between_points. triangles_from= takes that table, or a table of
        three columns of row numbers from 1 (the corners of your own triangles), or two column names
        (triangles_from=["u", "v"]: joined as the points lie in those columns).
        colour="zinc" colours each triangle by the column (a colour scale, with a colour bar), colour="red" draws
        the lines in one colour; smoothed=True blends the colours between the corners (matplotlib triplot,
        tripcolor shading "flat", or "gouraud"). transparency=0.3 lets what is behind show through; thickness= sets
        the width of the lines.
        """
        word = "draw_triangles_between_points"
        transparency = check_transparency(word, transparency)
        thickness = check_thickness(word, thickness)
        if x is None or y is None:
            raise SimplydataError(f'.{word}() needs x= and y=, for example chart.{word}(x="east", y="north").')
        cues.check_switch(word, "smoothed", smoothed)
        group, _ = colour_role(self._data, colour)
        check(self._data, x=x, y=y, colour=group)
        ch = _charts()
        ch._check_numbers(self._data, word, x=x, y=y)
        if group is not None:
            if not isinstance(group, str):
                raise SimplydataError(f'colour= in .{word}() is a column of numbers or one colour name.')
            if not ch._is_number_column(self._data[group]):
                raise SimplydataError(f'colour="{group}" in .{word}() colours the triangles by its numbers, but it '
                                      "holds words; give a column of numbers, or one colour name.")
        if smoothed and group is None:
            raise SimplydataError(f'smoothed=True blends the colours between the corners, so it needs colour= a column '
                                  f'of numbers, for example chart.{word}(x="east", y="north", colour="zinc", '
                                  "smoothed=True).")
        triangles = check_triangles_from(word, self._data, triangles_from)
        self._need_axes(word)
        return self._add(word, "draw", _draw_triangles, x=x, y=y, triangles_from=triangles, colour=colour,
                         smoothed=smoothed, transparency=transparency, thickness=thickness)

    @friendly(others={"source": "links_from", "target": "links_to", "size": "strength"})
    def draw_flow_bands(self: _Same, links_from=None, links_to=None, strength=None, colour=None,
                        transparency=None) -> _Same:
        """Bands from one place to the next, each as wide as its amount (a Sankey diagram).
        flows = sdata.table({"source": ["coal", "gas", "power", "power"],
                             "use": ["power", "power", "homes", "lost"], "kWh": [60, 40, 70, 30]})
        chart = sdata.chart(flows)
        chart.draw_flow_bands(links_from="source", links_to="use", strength="kWh")

        One row for each band: where it comes from (links_from=), where it goes (links_to=) and how much
        (strength=; without it each row counts 1). A place that gets bands and sends them on is drawn as one
        piece, joined to the place it gets its flow from (matplotlib.sankey.Sankey). source=, target= and size=
        work too. A flow that splits and joins again, or goes round in a loop, is left to matplotlib
        (chart.as_matplotlib()). Each piece has its own colour, named by its place; colour="red" colours every piece
        red, and colour= a column of groups gives each piece the colour of its group (one value of it for each place
        that is a piece). transparency=0.5 makes the bands more see-through (0.2 normally).
        """
        word = "draw_flow_bands"
        transparency = check_transparency(word, transparency)
        if links_from is None or links_to is None:
            raise SimplydataError(f'.{word}() needs links_from= and links_to=, for example chart.{word}('
                                  'links_from="source", links_to="use", strength="kWh").')
        group, _ = colour_role(self._data, colour)
        check(self._data, links_from=links_from, links_to=links_to, colour=group,
              **({"strength": strength} if strength is not None else {}))
        _charts()._check_numbers(self._data, word, strength=strength)
        if len(self._data.columns) and isinstance(links_from, str) and isinstance(links_to, str):
            table, _ = frame_for(self._data, links_from=links_from, links_to=links_to,
                                 **({"strength": strength} if strength is not None else {}))
            plan = flow_plan(table, links_from, links_to, strength)  # a table that cannot be drawn says so here
            if isinstance(group, str):
                flow_band_colours(self._data, plan, links_from, links_to, colour, {})
        self._need_axes(word)
        return self._add(word, "draw", _draw_flow_bands, links_from=links_from, links_to=links_to,
                         strength=strength, colour=colour, transparency=transparency)


# say_what_it_shows(): what each new word draws
def _what_is_drawn():
    from .more_charts import _WHAT_IS_DRAWN

    _WHAT_IS_DRAWN.update({
        "draw_contour_3d": "lines of equal height standing in a 3D box",
        "draw_sticks_3d": "sticks from the floor of a 3D box up to each point",
        "draw_cubes_3d": "small cubes in a 3D grid",
        "draw_flow_arrows": "an arrow at each point showing a direction and strength",
        "draw_flow_arrows_3d": "an arrow at each point of a 3D box",
        "draw_triangles_between_points": "the triangles that join the points",
        "draw_flow_bands": "bands from one place to the next, as wide as the amounts (a Sankey diagram)",
    })


_what_is_drawn()
