"""matplotlib gaps (2026-12-05, design proposals.md, decisions J1-J16 under the owner's standing approval): the
drawing steps of options that existing words take with a sibling's name and meaning. Results come from matplotlib
itself: each step makes the matplotlib call named in its docstring and works nothing out of its own."""

from __future__ import annotations

import numpy as np


def polar_hole(ctx, hole):
    """draw_polar(hole=0.3): the middle of a round chart left empty, 0.3 of the radius (as draw_pie(hole=)), by
    matplotlib's PolarAxes.set_rorigin: the origin is put below the inner end of the distance axis so that the
    empty share of the drawn radius is hole. Run last, on the final distance range (set_range_y)."""
    ax = ctx.ax
    low, high = ax.get_rmin(), ax.get_rmax()
    ax.set_rorigin(low - hole / (1 - hole) * (high - low))


def tick_function(ctx, axis_name, function):
    """write_ticks_x_as(a function): each tick written as the function gives it (matplotlib FuncFormatter, which
    calls it with the tick's value). A function that fails, or gives no text, stops naming the tick value."""
    from matplotlib.ticker import FuncFormatter

    from .._errors import SimplydataError

    def write(value, _position):
        try:
            text = function(value)
        except Exception as problem:  # noqa: BLE001 - the user's own function: said with the tick value
            raise SimplydataError(f"write_ticks_{axis_name}_as(your function) stopped at the tick {value:g}: "
                                  f"{type(problem).__name__}: {problem}. The function gets one number and gives "
                                  'back its text, for example lambda hours: f"{hours:g} h".') from None
        if not isinstance(text, str):
            raise SimplydataError(f"write_ticks_{axis_name}_as(your function) gave {text!r} for the tick {value:g}; "
                                  'it should give text, for example lambda hours: f"{hours:g} h".')
        return text

    (ctx.ax.xaxis if axis_name == "x" else ctx.ax.yaxis).set_major_formatter(FuncFormatter(write))


def is_formula(value) -> bool:
    from .._formula import Formula

    return isinstance(value, Formula)


def formula_both_ways(word, formula, low, high):
    """A formula of one letter as (forward, back) NumPy functions for matplotlib's FuncNorm and "function" scale:
    forward from SymPy lambdify, the way back from SymPy solve. It must go one way only over low..high (the data),
    so exactly one of SymPy's answers takes every value back; otherwise it stops with advice (rule: every chain
    works or advises)."""
    import sympy as sp

    from .._errors import SimplydataError

    expr = formula._expr
    letters = sorted(expr.free_symbols, key=str)
    shown = str(expr)
    if len(letters) != 1:
        raise SimplydataError(f'.{word}(sdata.formula("{shown}")) needs a formula of one letter, the value, such as '
                              'sdata.formula("x**0.5").')
    x = sp.Dummy("x", real=True)
    expr = expr.subs(letters[0], x)
    y = sp.Dummy("y", real=True)
    forward = sp.lambdify(x, expr, "numpy")
    places = np.linspace(low, high, 41) if high > low else np.array([low])
    with np.errstate(all="ignore"):
        ahead = np.asarray(forward(places), dtype=float) * np.ones_like(places)
    steps = np.diff(ahead)
    if not np.all(np.isfinite(ahead)) or not (np.all(steps > 0) or np.all(steps < 0)):
        other = ('sdata.formula("x**3")' if shown != "x**3" else 'sdata.formula("x**0.5") for values above 0')
        raise SimplydataError(f'.{word}(sdata.formula("{shown}")) must go one way only (always up or always down) '
                              f"over the values, {low:g} to {high:g}, so that each colour or place stands for one "
                              f"value; it does not. Choose a formula that does, such as {other}.")
    found = []
    def odd_roots_real(answer):  # y**(1/3) is SymPy's principal (complex) root; SymPy real_root gives the real one
        return answer.replace(lambda e: e.is_Pow and e.exp.is_Rational and not e.exp.is_Integer and e.exp.q % 2 == 1,
                              lambda e: sp.real_root(e.base ** e.exp.p, e.exp.q))

    size = max(1.0, abs(low), abs(high))
    for answer in sp.solve(sp.Eq(y, expr), x):
        back = sp.lambdify(y, odd_roots_real(answer), "numpy")
        with np.errstate(all="ignore"):
            try:
                again = np.asarray(back(ahead), dtype=complex) * np.ones_like(places)
            except (TypeError, ValueError):
                continue
        if np.allclose(again.real, places, rtol=1e-7, atol=1e-9 * size) and np.allclose(again.imag, 0, atol=1e-9 * size):
            found.append(back)
    if len(found) != 1:
        raise SimplydataError(f'.{word}(sdata.formula("{shown}")) needs one way back from the formula to the value '
                              f"(SymPy solve found {len(found) or 'none that works'} over {low:g} to {high:g}). "
                              'Use a formula SymPy can turn round, such as sdata.formula("x**3") or '
                              'sdata.formula("log(x)").')
    back = found[0]

    def forward_numbers(v):
        with np.errstate(all="ignore"):
            return np.asarray(forward(np.asarray(v, dtype=float)), dtype=float) * np.ones(np.shape(v))

    def back_numbers(v):
        with np.errstate(all="ignore"):
            return np.real(np.asarray(back(np.asarray(v, dtype=float)), dtype=complex)) * np.ones(np.shape(v))

    return forward_numbers, back_numbers


def formula_scale(ctx, axis, formula):
    """use_scale_x(sdata.formula("x**0.5")): matplotlib's "function" scale with the formula and its way back
    (formula_both_ways), over the range the axis shows."""
    from .._errors import SimplydataError

    ax = ctx.ax
    low, high = sorted(getattr(ax, f"get_{axis}lim")())
    try:
        forward, back = formula_both_ways(f"use_scale_{axis}", formula, low, high)
    except SimplydataError as problem:  # the axis range (with its margin) may reach where the formula does not work
        if ctx.store.get(f"range_{axis}_set"):  # the chart's own set_range_x ran first (range_before_formula_scale)
            raise SimplydataError(f"{problem} The range is the one chart.set_range_{axis}() gives; change its ends "
                                  "to values where the formula works.") from None
        raise SimplydataError(f"{problem} The range is the one the {axis}-axis shows; to start it where the formula "
                              f"works, add chart.set_range_{axis}(0, None) (an axis of numbers is needed: groups "
                              "such as bar names sit at 0, 1, 2 ...).") from None
    getattr(ax, f"set_{axis}scale")("function", functions=(forward, back))
    getattr(ax, f"set_{axis}lim")(low, high)
    axis_obj = {"x": ax.xaxis, "y": ax.yaxis}.get(axis) or ax.zaxis
    axis_obj.simplydata_scale = f"formula {formula._expr}"  # read back by get_scales_drawn()


def range_before_formula_scale(steps, axis):
    """set_range_x written after use_scale_x(sdata.formula(...)): the range step runs first, as if written before
    it, because the formula's way back is found over the range the axis shows (formula_scale). As with
    use_log_scale_x, which is set in the "setup" phase before every range, the chain works in either order."""
    scale = next((s for s in steps if s.name == f"scale_{axis}" and s.func is formula_scale), None)
    wanted = next((s for s in steps if s.name == f"range_{axis}"), None)
    if scale is not None and wanted is not None and wanted.order > scale.order:
        wanted.order = scale.order - 0.5


def check_edges(word, edge_colour, thickness):
    """edge_colour= (the line round each mark) and thickness= (its width in points) of draw_dots and draw_bars
    (matplotlib gaps, batch 3): {} when neither is given."""
    from .._errors import SimplydataError
    from .look import check_colour

    found = {}
    if edge_colour is not None:
        check_colour(edge_colour, word)
        found["edge_colour"] = edge_colour
    if thickness is not None:
        if isinstance(thickness, bool) or not isinstance(thickness, (int, float)) or not np.isfinite(thickness) \
                or thickness < 0:
            raise SimplydataError(f".{word}() needs thickness= to be the width of the line round each mark in "
                                  f"points, 0 or more (such as thickness=0.5), not {thickness!r}.")
        found["edge_thickness"] = float(thickness)
    return found


def with_edges(ctx, draw, edge_colour=None, edge_thickness=None, **kwargs):
    """draw_dots / draw_bars with edge_colour= and thickness=: the drawing as it is, then the line round each new
    dot (matplotlib PathCollection.set_edgecolor / set_linewidth, as scatter(edgecolors=, linewidths=)) or bar
    (Rectangle.set_edgecolor / set_linewidth, as bar(edgecolor=, linewidth=))."""
    from matplotlib.collections import PathCollection
    from matplotlib.patches import Rectangle

    ax = ctx.ax
    before = {id(a) for a in list(ax.collections) + list(ax.patches)}
    draw(ctx, **kwargs)
    marks = [c for c in ax.collections if id(c) not in before and isinstance(c, PathCollection)]
    marks += [p for p in ax.patches if id(p) not in before and isinstance(p, Rectangle)]
    for mark in marks:
        if edge_colour is not None:
            mark.set_edgecolor(edge_colour)
        if edge_thickness is not None:
            mark.set_linewidth(edge_thickness)


def check_text_style(word, bold=None, italic=None, edge_colour=None):
    """bold=, italic= and edge_colour= of the words that write text (matplotlib gaps, batch 3): {} when none is
    given. bold= and italic= are True or False; edge_colour= is a colour name."""
    from .._errors import SimplydataError
    from .look import check_colour

    found = {}
    for name, value in (("bold", bold), ("italic", italic)):
        if value is None:
            continue
        if not isinstance(value, bool):
            raise SimplydataError(f".{word}() needs {name}=True or {name}=False, not {value!r}.")
        found[name] = value
    if edge_colour is not None:
        check_colour(edge_colour, word)
        found["edge_colour"] = edge_colour
    return found


EDGE_WIDTH = 3  # points: the line round the letters of edge_colour= (matplotlib's own example, withStroke(linewidth=3))


def style_text(text, bold=None, italic=None, edge_colour=None):
    """Bold or not (Text.set_fontweight), sloping letters or not (set_fontstyle "italic"), and a line round the
    letters (patheffects.withStroke(linewidth=3, foreground=edge_colour)) on a matplotlib Text."""
    if text is None:
        return
    if bold is not None:
        text.set_fontweight("bold" if bold else "normal")
    if italic is not None:
        text.set_fontstyle("italic" if italic else "normal")
    if edge_colour is not None:
        from matplotlib import patheffects

        text.set_path_effects([patheffects.withStroke(linewidth=EDGE_WIDTH, foreground=edge_colour)])


def _texts_of(ctx):
    from matplotlib.text import Text

    fig = ctx.fig
    found = list(fig.texts) + [a for a in fig.artists if isinstance(a, Text)]
    found += [t for t in (getattr(fig, "_suptitle", None), getattr(fig, "_supxlabel", None)) if t is not None]
    for ax in ctx.axes if getattr(ctx, "axes", None) else [ctx.ax]:
        found += list(ax.texts)
    return found


def styled(ctx, draw, part, style, **kwargs):
    """A text word with bold=, italic= or edge_colour=: the words written as they are, then styled (style_text) -
    the new text that is the word's own part ("note", "small title", "caption")."""
    before = {id(t) for t in _texts_of(ctx)}
    draw(ctx, **kwargs)
    for t in _texts_of(ctx):
        if id(t) not in before and getattr(t, "simplydata_part", "") == part:
            style_text(t, **style)


def marks_as_picture(fig):
    """save(marks_as_picture=True): the drawn marks of every chart (dots, lines, bars, shapes, cells) stored as a
    picture inside a .pdf, .svg or .eps file (matplotlib Artist.set_rasterized(True)); text, axes and legends stay
    as text and lines. Marks matplotlib cannot store so (the swarm of draw_all_dots, 3D dots, a line with a slope)
    stay marks, and a note says so in place of matplotlib's own warning for each."""
    figures, left = [fig], False
    while figures:
        current = figures.pop()
        figures.extend(getattr(current, "subfigs", []))
        for ax in current.axes:
            for artist in list(ax.collections) + list(ax.lines) + list(ax.patches) + list(ax.images):
                if getattr(artist.draw, "_supports_rasterization", False):  # as set_rasterized checks it
                    artist.set_rasterized(True)
                else:
                    left = True
    if left:
        print("Note: matplotlib cannot store some of these marks as a picture (a swarm of dots, 3D dots, a line with "
              "a slope), so they stay marks and the file may not get smaller. A .png file is a picture throughout: "
              'chart.save("chart.png").')


def page_border(fig, settings):
    """draw_border_round_page(colour=, thickness=): a line round the whole page, the figure's own edge (matplotlib
    Figure.patch set_edgecolor and set_linewidth; savefig draws it, also on a trimmed page)."""
    border = settings.get("page_border")
    if border:
        colour, thickness = border
        fig.patch.set_edgecolor(colour)
        fig.patch.set_linewidth(thickness)


# draw_onto (J2): the steps and settings that need a whole figure of the chart's own, with what to do instead
WHOLE_FIGURE_STEPS = {"side_histograms": "draw_side_histograms", "third_y": "add_third_y"}
WHOLE_FIGURE_SETTINGS = {"split": "draw_one_chart_for_each_group_in", "y_break": "break_between_y",
                         "animate": "animate", "size_set": "set_size", "page_border": "draw_border_round_page"}


def draw_onto(chart, ax):
    """chart.draw_onto(ax): the chart's steps drawn on a matplotlib Axes the user made (the opposite of
    as_matplotlib; as plt.sca(ax) and then drawing). The figure is the user's: its size, layout and saving are
    theirs, so words that need a whole figure of the chart's own stop with advice."""
    from matplotlib.axes import Axes

    from .. import _style
    from .._errors import SimplydataError

    if "_charts" in chart.__dict__:
        raise SimplydataError("A page of charts needs a figure of its own. Draw each chart onto an Axes of yours "
                              "(chart.draw_onto(ax)), or save the page: page.save(\"page.png\").")
    if not isinstance(ax, Axes):
        raise SimplydataError("chart.draw_onto() needs a matplotlib Axes to draw on, for example: figure, (left, right) "
                              "= matplotlib.pyplot.subplots(1, 2), then chart.draw_onto(left). (You gave "
                              f"{type(ax).__name__}.)")
    wanted = chart._settings.get("projection")
    if (wanted or "rectilinear") != ax.name:
        made = {"polar": 'a round chart (draw_polar)', "3d": "a 3D chart"}.get(wanted, "a flat chart")
        raise SimplydataError(f"This is {made}, and the Axes you gave is {ax.name!r}. Make the Axes with "
                              f"projection={wanted!r}: fig.add_subplot(projection={wanted!r}), then chart.draw_onto(ax)."
                              if wanted else
                              f"This is a flat chart, and the Axes you gave is {ax.name!r}. Give a flat Axes, such as "
                              "one from matplotlib.pyplot.subplots().")
    for name, word in WHOLE_FIGURE_SETTINGS.items():
        if chart._settings.get(name):
            raise SimplydataError(f"chart.{word}() needs a figure of the chart's own, so the chart cannot be drawn "
                                  "onto your Axes. Leave it out for draw_onto, or save the chart itself: "
                                  'chart.save("chart.png"), or take chart.as_matplotlib().')
    for step in chart._steps:
        if step.name in WHOLE_FIGURE_STEPS:
            raise SimplydataError(f"chart.{WHOLE_FIGURE_STEPS[step.name]}() adds panels round the chart, in a figure "
                                  "of its own, so the chart cannot be drawn onto your Axes. Leave it out for "
                                  'draw_onto, or save the chart itself: chart.save("chart.png").')
    fig = ax.figure
    with _style.context(chart._settings):
        ctx = chart._draw_panel(fig, ax)
        chart._draw_figure_steps(fig, [ax], ctx)
    return chart
