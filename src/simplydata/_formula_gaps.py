"""Where a formula has no value: 1/(x - 2) at 2, log(x - 2) at 2, (x**2 - 4)/(x - 2) at 2.

SymPy evalf(subs=) works with decimals of many digits, and what is left of x - 2 at 2 is not 0 but noise (1e-125), so
it gives a number where the formula has none; NumPy does the same when a decimal such as 0.1 is not exact (3*x - 0.3 at
0.1 is 5.6e-17). The formula with the exact numbers in it (SymPy) says whether there is a value. Nothing here works
out a value: a place without one is found, and the word that asked says so.
"""

from __future__ import annotations

from ._errors import SimplydataError

NEAR_ZERO = 1e-100  # a decimal this close to 0 is checked exactly (cancellation noise of evalf)
MAX_PLAIN_POWER = 1000  # a power bigger than this, or with a letter in it, is sized before SymPy writes its numbers out
MAX_CHECKED = 1000  # of many values, how many doubtful ones are looked at exactly
# SymPy functions with a finite value at every finite number
ALWAYS_FINITE = ("exp", "sin", "cos", "sinh", "cosh", "tanh", "atan", "asin", "acos", "asinh", "Abs", "sign", "erf", "erfc",
                 "floor", "ceiling", "Heaviside", "sinc", "Max", "Min")


def gap_pieces(sp, expr) -> list:
    """The parts of a formula that can have no value at a number: a power with a bottom (1/(x - 2)) or with a letter in
    it, a log, a function with poles (tan, gamma). A polynomial has none. The formula has no value only where one of
    these has none, so only these small parts are looked at, not the whole formula."""
    pieces = [p for p in expr.atoms(sp.Pow) if not p.exp.is_extended_nonnegative and (p.base.is_Add or not p.base.is_number)]
    pieces += [f for f in expr.atoms(sp.Function) if type(f).__name__ not in ALWAYS_FINITE]
    return pieces


def exact_at(sp, expr, swaps: dict):
    """The formula with exact numbers in place of its letters, or None when they would be too long to write out or
    SymPy has no value of a function there. All letters go in at once: SymPy subs puts in one after the other, and
    makes x*(x - 1)/(x + y - 1) 0 at x = 1 before it sees that y = 0 makes it 0/0."""
    from sympy.concrete.expr_with_limits import ExprWithLimits

    from ._formula import _check_put_in_digits, _formula_names, _guarded, _specials, exact_number

    try:
        floats = expr.atoms(sp.Float)  # a typed 0.3 is kept as a decimal: 3*x - 0.3 at 1/10 is 0 only with 3/10
        if floats:
            expr = expr.xreplace({f: exact_number(sp, float(f)) for f in floats})
        big = expr.atoms(*_specials(sp), *_formula_names.capped_classes()) | {
            p for p in expr.atoms(sp.Pow) if not p.exp.is_number or abs(p.exp) > MAX_PLAIN_POWER}
        for part in expr.args if isinstance(expr, sp.Tuple) else (expr,):
            if big and part.has(*big):
                for symbol, value in swaps.items():
                    _check_put_in_digits(sp, part, symbol, value, "")
                    part = _guarded(part.subs, symbol, value, what="SymPy subs")
        if expr.has(ExprWithLimits, sp.Derivative, sp.Subs):  # letters of their own: SymPy subs knows them
            return _guarded(expr.subs, swaps, what="SymPy subs")
        return _guarded(expr.xreplace, swaps, what="SymPy subs")
    except (SimplydataError, TypeError, ValueError, KeyError, ArithmeticError):
        return None


def no_value(sp, exact):
    """What SymPy gives (zoo, nan, oo) when an exact number has no value; None when it has one or SymPy cannot tell.
    A bottom, or the inside of a log, that is 0 but not written as 0 (sin(3)**2 + cos(3)**2 - 1) is found with SymPy
    equals."""
    from ._formula import _guarded

    if exact in (sp.oo, -sp.oo) or exact.has(sp.nan, sp.zoo):
        return exact
    if isinstance(exact, sp.AccumBounds):  # sin(1/x) at 0
        return sp.nan
    inside = [p.base for p in exact.atoms(sp.Pow) if p.exp.is_extended_negative]
    inside += [f.args[0] for f in exact.atoms(sp.log)]
    for part in inside:
        if part.has(sp.Add) and not part.free_symbols:
            try:
                about = _guarded(part.evalf, 15, what="SymPy evalf")
                if about.is_Float and (about._prec == 1 or abs(about) < NEAR_ZERO) and _guarded(
                        part.equals, 0, what="SymPy equals"):
                    return sp.nan
            except SimplydataError:  # out of time: SymPy cannot tell
                continue
    return None


def gap_at(sp, expr, swaps: dict, pieces=None):
    """None where the formula has a value as it is written; else what SymPy gives for it (zoo, nan, oo), or the exact
    number SymPy still gives (0 for 1/(1 + 1/x) at 0). A root of exactly 0 gives the exact number too: evalf makes
    sqrt(x - 2) at 2 3.7e-68. pieces: gap_pieces(sp, expr), when they are known."""
    if pieces is None:
        pieces = gap_pieces(sp, expr) + [p for p in expr.atoms(sp.Pow) if p.base.is_Add and p.exp.is_positive
                                         and not p.exp.is_integer]
    if not pieces and not expr.has(sp.zoo, sp.nan, sp.oo, -sp.oo):
        return None
    exact = exact_at(sp, sp.Tuple(*pieces), swaps)
    if exact is None:  # one of them is too long, or has no value: one by one
        exact = [exact_at(sp, piece, swaps) for piece in pieces]
    if pieces and all(value is None or no_value(sp, value) is None and not (
            value == 0 and piece.is_Pow and piece.exp.is_positive) for piece, value in zip(pieces, exact)):
        return None
    whole = exact_at(sp, expr, swaps)
    if whole is None:
        return sp.nan
    return no_value(sp, whole) or whole


def is_gap(sp, expr, swaps: dict) -> bool:
    """Whether the formula has no value at these exact numbers."""
    found = gap_at(sp, expr, swaps)
    return found is not None and no_value(sp, found) is not None


def lost_gap(sp, old, new) -> str:
    """"x = 3" when a rewriting took away places without a value ((x**2 + x - 12)/(x - 3) has none at 3, x + 4 has
    one there), else "". The places come from SymPy singularities; "" too when SymPy cannot list them."""
    from ._formula import _guarded, _show

    if new == old or not gap_pieces(sp, old):
        return ""
    for letter in sorted(old.free_symbols, key=str):
        try:
            found = _guarded(sp.singularities, old, letter, what="SymPy singularities")
            gone = [p for p in found if p.is_real is not False and is_gap(sp, old, {letter: p})
                    and not is_gap(sp, new, {letter: p})] if isinstance(found, sp.FiniteSet) else []
        except (SimplydataError, NotImplementedError, TypeError, ValueError):
            continue  # SymPy cannot tell for this letter
        if gone:
            return f"{letter} = " + " and ".join(_show(p) for p in sorted(gone, key=sp.default_sort_key))
    return ""


def case_near(sp, expr, x, target, side: str):
    """A formula with cases as it is just beside a place: Piecewise((8*x, x <= 20), (20*x, True)) is 20*x just above 20
    (side "+") and 8*x just below it ("-"). SymPy limit() takes the case that holds at the place itself, on both
    sides. Which conditions hold beside the place comes from SymPy (limit and as_set); far out for a place at infinity."""
    from sympy.core.relational import Relational

    from ._formula import _guarded, _show, exact_number

    holds = {}
    for rule in {r for p in expr.atoms(sp.Piecewise) for _, when in p.args for r in when.atoms(Relational)}:
        if x not in rule.free_symbols:
            continue
        others = sorted(str(s) for s in rule.free_symbols - {x})
        if others:
            raise SimplydataError(f"Whether {_show(rule)} holds near {x} = {_show(target)} depends on "
                                  f"{', '.join(others)}, so the limit does too. Put a number in first, such as "
                                  f"formula.put_in({others[0]}=1).")
        # 0.1*x <= 0.3 ends at 3 only with exact numbers
        exact = rule.xreplace({f: exact_number(sp, float(f)) for f in rule.atoms(sp.Float)})
        real = sp.Dummy("x", real=True)
        try:
            gap = _guarded(sp.limit, exact.lhs - exact.rhs, x, target, dir=side, what="SymPy limit")
            if gap.is_extended_real and gap.is_zero is False:  # not at an end of the case
                holds[rule] = rule.func(gap, 0)
                continue
            where = _guarded(exact.xreplace({x: real}).as_set, what="SymPy as_set")
            if target.is_finite:
                where = where.intersect(sp.Interval.open(target, sp.oo) if side == "+" else
                                        sp.Interval.open(-sp.oo, target))
            low_end = side == "+" if target.is_finite else target == -sp.oo
            near = not where.is_empty and (where.inf if low_end else where.sup) == target
        except (SimplydataError, NotImplementedError, TypeError, ValueError, AttributeError):
            raise SimplydataError(f"SymPy cannot tell whether {_show(rule)} holds near {x} = {_show(target)}, so "
                                  "simplydata gives no limit there.") from None
        holds[rule] = sp.true if near else sp.false
    return expr.xreplace(holds)


def without_gap_numbers(sp, expr, symbols: list, arrays: list, out, functions=None):
    """The values NumPy gave (out, real), with inf or NaN, as NumPy gives where a bottom is exactly 0, in place of a
    number at a place where the formula has no value. Only doubtful places are looked at: a function with poles that
    is very big, or a bottom (or the inside of a log) that is 0 but for the rounding of decimals. functions: as
    lambdify's extra names."""
    import numpy as np

    from ._formula import exact_number
    from ._maths_functions import lambdify

    out = np.array(out, dtype=float)
    pieces = gap_pieces(sp, expr)
    if not pieces:
        return out
    columns = [np.broadcast_to(np.asarray(a, dtype=float), out.shape) for a in arrays]
    inside = [p.base if p.is_Pow else p.args[0] for p in pieces if p.is_Pow or isinstance(p, sp.log)]
    # what can be 0 but for rounding: a sum anywhere in a bottom, and a function that is a factor of it (sin(pi*x))
    factors = {f.as_base_exp()[0] for i in inside for f in sp.Mul.make_args(i)}
    small = {p for i in inside for p in i.atoms(sp.Add)} | {
        f for f in factors if f.is_Symbol or f.is_Function and not isinstance(f, sp.exp)}
    poles = [p for p in pieces if p.is_Function and not isinstance(p, sp.log)]
    parts = [(p, p.args if p.is_Add else (p,)) for p in [*small, *poles] if p.free_symbols]
    doubtful = np.zeros(out.shape, dtype=bool)
    try:
        work = lambdify(symbols, [list(terms) for _, terms in parts], functions) if parts else None
        with np.errstate(all="ignore"):
            for (part, _), values in zip(parts, work(*columns) if parts else ()):
                total, size = sum(values), 1.0 if part.is_Function else sum(np.abs(v) for v in values)
                doubtful |= np.abs(total) <= 1e-12 * size
                if part in poles:
                    doubtful |= np.abs(total) > 1e10
    except (NameError, TypeError, ValueError):  # a function only SymPy has (fibonacci): every place is doubtful
        doubtful[...] = True
    places = np.argwhere(doubtful & np.isfinite(out))
    known: dict = {}
    for place in map(tuple, places):
        given = tuple(float(c[place]) for c in columns)
        if given not in known:
            if len(known) == MAX_CHECKED:
                print(f"Note: {len(places):,} values are at, or a hair from, a place where the formula may have no value; "
                      f"the first {MAX_CHECKED:,} were checked exactly.")
                break
            found = gap_at(sp, expr, {s: exact_number(sp, v) for s, v in zip(symbols, given)}, pieces)
            known[given] = None if found is None else no_value(sp, found)
        if known[given] is not None:
            out[place] = np.nan if known[given].has(sp.nan) else np.copysign(np.inf, out[place])
    return out
