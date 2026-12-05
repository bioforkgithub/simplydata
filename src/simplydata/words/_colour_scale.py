"""The colour scale of heatmaps, contour maps, surfaces and dots coloured by a number column.

chart.use_colour_scale(...) only records what the user asked for (checked straight away);
scale_for() turns it into a matplotlib colour map and norm when a chart type is drawn:

* the map: a plain name ("blue to red"), any matplotlib/seaborn colour map name
  ("magma", "Blues", "rocket"), or two or more colours joined smoothly
  (LinearSegmentedColormap.from_list)
* between=[low, high]: Normalize(low, high); values outside get the end colours, and the
  colour bar shows arrows (extend=)
* log_scale=True: LogNorm
* steps=5 or steps=[0, 5, 10, 20]: BoundaryNorm (one colour per step)
* middle=0: the middle colour of a diverging map sits at that value. Without between=,
  the scale goes as far on both sides of the middle (as matplotlib's CenteredNorm), so
  one unit is the same change of colour on both sides; with between=, TwoSlopeNorm.
* log_scale="both signs" (matplotlib gallery batch 1): SymLogNorm(linthresh=log_from, base=10), a log scale on
  both sides of 0 that is straight between -log_from and log_from
* stretch="square root" or a number: PowerNorm(gamma=) (gallery batch 1)
* colour_for_empty_cells=, colour_below=, colour_above=: Colormap.with_extremes(bad=, under=, over=)
"""

from __future__ import annotations

import math
import numbers

import matplotlib
import numpy as np
from matplotlib import colors as mcolors

from .._errors import SimplydataError, suggest

# Plain names. Every one here is safe for colour-blind readers (ColorBrewer's colour-blind-safe
# diverging maps, the single-hue maps and the perceptually uniform maps of matplotlib).
PLAIN_NAMES = {
    "blue to red": "RdBu_r",
    "red to blue": "RdBu",
    "blue to yellow to red": "RdYlBu_r",
    "red to yellow to blue": "RdYlBu",
    "purple to orange": "PuOr_r",
    "orange to purple": "PuOr",
    "brown to green": "BrBG",
    "green to brown": "BrBG_r",
    "pink to green": "PiYG",
    "purple to green": "PRGn",
    "blues": "Blues",
    "greens": "Greens",
    "greys": "Greys",
    "grays": "Greys",
    "oranges": "Oranges",
    "reds": "Reds",
    "purples": "Purples",
    "viridis": "viridis",
    "cividis": "cividis",
    "magma": "magma",
    "inferno": "inferno",
    "plasma": "plasma",
}
SAFE_EXAMPLES = ["viridis", "cividis", "magma", "blue to red", "purple to orange", "blues", "greens"]
DEFAULT_MAP = "viridis"          # numbers going one way
DEFAULT_DIVERGING = "RdBu_r"     # numbers on both sides of a middle (blue below, red above)


def _registry():
    import seaborn  # noqa: F401  (registers rocket, mako, icefire, vlag ...)

    return {name.lower(): name for name in matplotlib.colormaps}


# rainbow colour maps: their lightness goes up and down, so they show edges that are not in the data and
# readers with colour blindness cannot read them (Liu & Heer 2018; Crameri et al. 2020)
RAINBOW_MAPS = ("jet", "turbo", "rainbow", "gist_rainbow", "hsv", "nipy_spectral", "gist_ncar", "gist_stern",
                "prism", "flag", "brg", "cmrmap", "terrain", "gist_earth", "ocean")


def rainbow_note(name):
    """Once per session: a rainbow colour map was chosen (CH-L4)."""
    from .._errors import _NOTED

    if "rainbow scale" in _NOTED:
        return
    _NOTED.add("rainbow scale")
    print(f'Note: "{name}" is a rainbow scale: its colours change unevenly, so it shows edges that are not in the '
          'data, and readers with colour blindness cannot read it. "viridis" or "cividis" show the same numbers '
          "evenly.")


def resolve_map(names, word="colour_scale"):
    """names (a tuple of strings) -> (Colormap or None, a short name to show)."""
    if not names:
        return None, None
    for n in names:
        if not isinstance(n, str):
            raise SimplydataError(
                f".{word}() needs the name of a colour scale or colour names, not {n!r}.\n"
                f'For example chart.{word}("magma") or chart.{word}("white", "navy").')
    if len(names) == 1:
        name = names[0]
        key = " ".join(name.lower().replace("-", " ").split())
        maps = _registry()
        if key in PLAIN_NAMES:
            return matplotlib.colormaps[PLAIN_NAMES[key]], name
        if name.lower() in maps:
            if maps[name.lower()].lower().removesuffix("_r") in RAINBOW_MAPS:
                rainbow_note(name)
            return matplotlib.colormaps[maps[name.lower()]], name
        if mcolors.is_color_like(name):
            raise SimplydataError(
                f'.{word}() needs at least two colours to go between, but got only "{name}".\n'
                f'For example chart.{word}("white", "{name}"), or a scale name such as "magma".')
        guess = suggest(key, list(PLAIN_NAMES) + sorted(maps), n=1)
        lines = [f'.{word}() does not know the colour scale "{name}".']
        if guess:
            shown = guess[0] if guess[0] in PLAIN_NAMES else maps[guess[0]]
            lines.append(f'Did you mean "{shown}"?')
        lines.append("Colour-blind-safe choices: " + ", ".join(f'"{n}"' for n in SAFE_EXAMPLES) + ".")
        lines.append("Any matplotlib colour map name works too (such as \"Blues\" or \"plasma\"), "
                     f'or give two or more colours: chart.{word}("white", "navy").')
        raise SimplydataError("\n".join(lines))
    bad = [n for n in names if not mcolors.is_color_like(n)]
    if bad:
        raise SimplydataError(
            f'.{word}() got several names, so it reads them as colours, but "{bad[0]}" is not a colour.\n'
            f'For example chart.{word}("white", "navy") or chart.{word}("blue", "white", "red").')
    return mcolors.LinearSegmentedColormap.from_list(" to ".join(names), list(names)), " to ".join(names)


def _number(v):
    return not isinstance(v, bool) and isinstance(v, numbers.Real) and np.isfinite(v)


LOG_BOTH_SIGNS = "both signs"  # log_scale="both signs": SymLogNorm (matplotlib gallery batch 1)
STRETCHES = {"square root": 0.5}  # stretch= in words: the power of PowerNorm(gamma=)
ASINH = "asinh"  # stretch="asinh": AsinhNorm (matplotlib gaps, batch 2, J8)


def check_stretch(stretch, log, middle, steps, word="colour_scale"):
    """stretch="square root" (or a number, the power): PowerNorm(gamma=). Gives back the power, or None."""
    from .mpl_gaps import is_formula

    if stretch is None:
        return None
    if is_formula(stretch):  # matplotlib gaps, batch 2: FuncNorm with the formula and its way back (SymPy solve)
        power = stretch
    elif isinstance(stretch, str):
        key = " ".join(stretch.strip().lower().split())
        if key == ASINH:  # matplotlib gaps, batch 2 (J8): AsinhNorm, as use_scale_x("asinh")
            power = ASINH
        elif key not in STRETCHES:
            raise SimplydataError(f'.{word}() does not know stretch="{stretch}". Use stretch="square root" (more '
                                  'colours for the small numbers), "asinh" (like a log scale that also shows 0 and '
                                  "numbers below it), a number, the power, such as stretch=0.5, or a formula, such "
                                  'as stretch=sdata.formula("x**3").')
        else:
            power = STRETCHES[key]
    elif _number(stretch) and stretch > 0:
        power = float(stretch)
    else:
        raise SimplydataError(f'stretch= in .{word}() should be "square root" or a number bigger than 0 (the power), '
                              f"not {stretch!r}.")
    if log or middle is not None or steps is not None:
        raise SimplydataError(f".{word}() cannot use stretch= with log_scale=, middle= or steps=: each one bends the scale "
                              "its own way. Choose one.")
    return power


def check_extremes(empty, below, above, word="colour_scale"):
    """colour_for_empty_cells=, colour_below=, colour_above=: colour names. Gives back with_extremes() keywords."""
    for name, value in (("colour_for_empty_cells", empty), ("colour_below", below), ("colour_above", above)):
        if value is not None and not (isinstance(value, str) and mcolors.is_color_like(value)):
            raise SimplydataError(f'{name}= in .{word}() should be a colour, such as {name}="grey", not {value!r}.')
    return {k: v for k, v in (("bad", empty), ("under", below), ("over", above)) if v is not None}


def check_options(middle, log, steps, between, word="colour_scale", log_from=None):
    """Check the options straight away. Returns (middle, log, steps, between) cleaned."""
    if middle is not None and not _number(middle):
        raise SimplydataError(f"middle= in .{word}() should be a number, such as middle=0, not {middle!r}.")
    if isinstance(log, str) and " ".join(log.strip().lower().split()) == LOG_BOTH_SIGNS:
        log = LOG_BOTH_SIGNS
    elif not isinstance(log, bool):
        raise SimplydataError(f'log_scale= in .{word}() should be True or False, or "both signs" (a log scale on both '
                              f"sides of 0), not {log!r}.")
    if log_from is not None:
        if log != LOG_BOTH_SIGNS:
            raise SimplydataError(f'log_from= in .{word}() goes with log_scale="both signs": it is the size where the log '
                                  "part starts.")
        if not (_number(log_from) and log_from > 0):
            raise SimplydataError(f"log_from= in .{word}() should be a number bigger than 0, such as log_from=1, not "
                                  f"{log_from!r}.")
    between = _check_between(between, word)
    if log == LOG_BOTH_SIGNS:
        if middle is not None or steps is not None:
            raise SimplydataError(f'.{word}() cannot use log_scale="both signs" with middle= or steps=. Choose one.')
        return middle, log, steps, between
    if steps is not None:
        if isinstance(steps, bool):
            ok = False
        elif isinstance(steps, (int, np.integer)):
            ok = 2 <= steps <= 50
        else:
            ok = (hasattr(steps, "__len__") and not isinstance(steps, str) and len(steps) >= 2
                  and all(_number(v) for v in steps)
                  and all(a < b for a, b in zip(list(steps)[:-1], list(steps)[1:])))
        if not ok:
            raise SimplydataError(
                f"steps= in .{word}() should be how many colours (a whole number from 2 to 50, such as steps=5)\n"
                f"or the edges where each colour starts, going up (such as steps=[0, 5, 10, 20]), not {steps!r}.")
        steps = int(steps) if isinstance(steps, (int, np.integer)) else [float(v) for v in steps]
    if log:
        if middle is not None:
            raise SimplydataError(f".{word}() cannot use log_scale=True and middle= together. Choose one.")
        if between is not None and between[0] <= 0:
            raise SimplydataError(
                f".{word}(log_scale=True) cannot show 0 or negative numbers, but between= starts at {between[0]:g}.\n"
                "Start above 0, for example between=[1, 1000].")
        if isinstance(steps, list) and steps[0] <= 0:
            raise SimplydataError(f".{word}(log_scale=True) cannot have steps at 0 or below; start the steps above 0.")
    if steps is not None and middle is not None:
        raise SimplydataError(
            f".{word}() cannot use steps= and middle= together: the steps already say where each colour goes.\n"
            "Put the middle among the steps instead, for example steps=[-10, -5, 0, 5, 10].")
    if middle is not None and between is not None and not between[0] < middle < between[1]:
        raise SimplydataError(
            f".{word}(): middle={middle:g} should lie between the two ends of between={between!r}.")
    return middle, log, steps, between


def _check_between(between, word):
    if between is not None:
        if isinstance(between, str) or not hasattr(between, "__len__") or len(between) != 2 \
                or not all(_number(v) for v in between):
            raise SimplydataError(
                f".{word}() needs two numbers in between=, the low end and the high end.\n"
                f"For example chart.{word}(between=[0, 30]).")
        between = [float(between[0]), float(between[1])]
        if not between[0] < between[1]:
            raise SimplydataError(
                f".{word}(between={between!r}): the low end must be smaller than the high end.")
    return between


def log_from_data(values):
    """log_scale="both signs" without log_from=: where the log part starts, found from the numbers.

    The smallest size above 0, rounded down to a power of 10, but never more than 6 powers of 10 below the biggest
    size, so the log part shows at most 6 powers of 10."""
    sizes = np.abs(np.asarray(values, dtype=float))
    sizes = sizes[np.isfinite(sizes) & (sizes > 0)]
    if not len(sizes):
        return 1.0
    start = 10.0 ** math.floor(math.log10(float(sizes.min())))
    return max(start, 10.0 ** (math.floor(math.log10(float(sizes.max()))) - 6))


def wanted(settings) -> bool:
    return bool(settings.get("colour_scale"))


def scale_for(ctx, values, word, diverge_at_zero=False):
    """(cmap, norm, extend, levels) for these values, from chart.use_colour_scale (or the defaults).

    diverge_at_zero: with no use_colour_scale, values on both sides of 0 get "blue to red" with
    white at 0 (the heatmap's usual look).
    levels: the edges for a filled contour map (None: let matplotlib choose 10).
    """
    spec = ctx.settings.get("colour_scale") or {}
    if spec:
        ctx.store["colour_scale_used"] = True
    values = np.asarray(values, dtype=float).ravel()
    values = values[np.isfinite(values)]
    if not len(values):
        raise SimplydataError(f".{word}() found no numbers to colour.")
    lo_data, hi_data = float(values.min()), float(values.max())
    cmap, middle, log = spec.get("map"), spec.get("middle"), spec.get("log", False)
    steps, between, power = spec.get("steps"), spec.get("between"), spec.get("stretch")
    if middle is None and cmap is None and diverge_at_zero and not log and steps is None:
        lo, hi = between or (lo_data, hi_data)
        if lo < 0 < hi:
            middle = 0.0
    if cmap is None:
        from .second_cues import in_black_and_white, no_middle_in_grey

        if in_black_and_white(ctx):  # chart.use_style("black and white"): greys (a map the user named is kept)
            if middle is not None:
                no_middle_in_grey(word)
            cmap = matplotlib.colormaps["Greys"]
        else:
            cmap = matplotlib.colormaps[DEFAULT_DIVERGING if middle is not None else DEFAULT_MAP]
    lo, hi = between or (lo_data, hi_data)
    levels = None
    if log == LOG_BOTH_SIGNS:  # SymLogNorm: log on both sides of 0, straight between -log_from and log_from
        start = spec.get("log_from") or log_from_data(values)
        if between is None and spec.get("map") is None:  # the two-sided map: 0 gets its middle colour
            half = max(abs(lo), abs(hi)) or 1.0
            lo, hi = -half, half
            cmap = matplotlib.colormaps[DEFAULT_DIVERGING] if not _grey(ctx) else cmap
        if not lo < hi:
            lo, hi = lo - 0.5, hi + 0.5
        norm = mcolors.SymLogNorm(linthresh=start, linscale=1.0, vmin=lo, vmax=hi, base=10)
        norm.simplydata_log_from = float(start)
    elif power is not None:  # stretch=: PowerNorm(gamma=power), AsinhNorm ("asinh") or FuncNorm (a formula)
        if not lo < hi:
            lo, hi = lo - 0.5, hi + 0.5
        from .mpl_gaps import formula_both_ways, is_formula

        if is_formula(power):
            norm = mcolors.FuncNorm(formula_both_ways("use_colour_scale", power, lo, hi), vmin=lo, vmax=hi)
        elif power == ASINH:
            norm = mcolors.AsinhNorm(vmin=lo, vmax=hi)
        else:
            norm = mcolors.PowerNorm(gamma=power, vmin=lo, vmax=hi)
    elif log:
        if lo_data <= 0:
            raise SimplydataError(
                f".use_colour_scale(log_scale=True) cannot colour zero or negative numbers, and .{word}() has some "
                f"(smallest: {lo_data:g}).\nA log scale only works when every value is bigger than 0. "
                "Leave out log_scale=True, or remove those values from the table first.")
        norm = mcolors.LogNorm(lo, hi)
        from matplotlib.ticker import LogLocator

        ticks = [t for t in LogLocator().tick_values(lo, hi) if lo <= t <= hi]
        levels = np.array(ticks) if len(ticks) >= 3 else np.geomspace(lo, hi, 11)
        if levels[0] > lo:
            levels = np.r_[lo, levels]
        if levels[-1] < hi:
            levels = np.r_[levels, hi]
    elif steps is not None:
        if isinstance(steps, int):
            if not lo < hi:
                lo, hi = lo - 0.5, hi + 0.5
            edges = np.linspace(lo, hi, steps + 1)
            # the top step holds the biggest value too (a step's top edge belongs to the next one)
            edges[-1] = np.nextafter(edges[-1], np.inf)
        else:
            edges = np.asarray(steps, dtype=float)
        levels = edges
        norm = mcolors.BoundaryNorm(edges, cmap.N, extend=_extend(lo_data, hi_data, edges[0], edges[-1]))
    elif middle is not None:
        if between is not None:
            norm = mcolors.TwoSlopeNorm(vcenter=middle, vmin=lo, vmax=hi)
        else:
            half = max(hi - middle, middle - lo) or 1.0
            norm = mcolors.Normalize(middle - half, middle + half)
    else:
        if not lo < hi:  # every value the same: one colour in the middle of the scale
            lo, hi = lo - 0.5, hi + 0.5
        norm = mcolors.Normalize(lo, hi)
        if between is not None:
            levels = np.linspace(lo, hi, 11)
    extend = _extend(lo_data, hi_data, norm.vmin, norm.vmax)
    if middle is not None:
        norm.simplydata_middle = float(middle)  # the middle asked for, read back by get_scales_drawn()
    extremes = spec.get("extremes") or {}
    if extremes:  # colour_for_empty_cells=, colour_below=, colour_above=: Colormap.with_extremes
        cmap = cmap.with_extremes(**extremes)
        # a colour asked for below or above the scale shows on the colour bar as an arrow of that colour
        below = "under" in extremes or extend in ("min", "both")
        above = "over" in extremes or extend in ("max", "both")
        extend = "both" if below and above else "min" if below else "max" if above else "neither"
    return cmap, norm, extend, levels


def _grey(ctx):
    from .second_cues import in_black_and_white

    return in_black_and_white(ctx)


def _extend(lo_data, hi_data, low, high):
    below, above = lo_data < low, hi_data > high
    return "both" if below and above else "min" if below else "max" if above else "neither"


def check_used(ctx):
    """A colour scale on a chart that has no colours for numbers is a mistake worth telling."""
    if ctx.settings.get("colour_scale") and not ctx.store.get("colour_scale_used"):
        raise SimplydataError(
            ".use_colour_scale() sets the colours for numbers, but this chart has nothing coloured by numbers.\n"
            "It works with chart.draw_heatmap(), chart.draw_contour(), chart.draw_surface(), and chart.draw_dots() or "
            'chart.draw_dots_3d() with colour= a number column, for example chart.draw_dots(x="hours", y="marks", '
            'colour="height").\nFor groups, use chart.use_colours("blue", "orange") instead.')
