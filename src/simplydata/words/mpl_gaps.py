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
        raise SimplydataError(f'.{word}(sdata.formula("{shown}")) must go one way only (always up or always down) '
                              f"over the values, {low:g} to {high:g}, so that each colour or place stands for one "
                              'value; it does not. Choose a formula that does, such as sdata.formula("x**0.5") for '
                              "values above 0.")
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
    ax = ctx.ax
    low, high = sorted(getattr(ax, f"get_{axis}lim")())
    forward, back = formula_both_ways(f"use_scale_{axis}", formula, low, high)
    getattr(ax, f"set_{axis}scale")("function", functions=(forward, back))
    getattr(ax, f"set_{axis}lim")(low, high)
    axis_obj = {"x": ax.xaxis, "y": ax.yaxis}.get(axis) or ax.zaxis
    axis_obj.simplydata_scale = f"formula {formula._expr}"  # read back by get_scales_drawn()
