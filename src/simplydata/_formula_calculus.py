"""Calculus checks, series, transforms and code on a formula (families for 100 %, batches 24-26, plan section 2.10,
approved by Manish 2026-11-28, G15): formula.take_transform("laplace"), find_area_along_path, check_if_always,
find_turning_points, find_where_undefined, find_period, find_fourier_series, find_residue_at, list_terms,
find_hessian, find_wronskian, show_as_code("r") and show_as_tree.

Every answer comes from SymPy, each call under simplydata's one time limit (_time_limit.py), with the SymPy function
named in what is printed:

* take_transform: SymPy's laplace_transform and its kin for the Fourier, Mellin, sine, cosine and Hankel
  transforms, and their inverses (Laplace with where it holds, Mellin with its strip, the others with
  noconds=True);
* find_area_along_path: line_integrate along SymPy's Curve; find_length_of_curve (book gaps, batch D, S7): line_integrate
  of 1 along the Curve (x, f(x)); check_if_always: is_increasing, is_decreasing,
  is_strictly_increasing, is_strictly_decreasing, is_monotonic, is_convex; find_turning_points: stationary_points;
  find_where_undefined: singularities; find_period: periodicity;
* find_fourier_series: fourier_series, then truncate; find_residue_at: residue; list_terms: sequence;
* find_hessian: hessian (an exact grid); find_wronskian: wronskian (casoratian with whole_numbers_only=True);
* show_as_code: SymPy's code printers (ccode, rcode, julia_code, mathml ...); show_as_tree: SymPy's tree printer
  (dotprint for Graphviz).

Own code is glue only: reading the options, naming the letters, and writing SymPy's answers back as formulas,
numbers and tables. The words are on the formula (Formula takes them from _CalculusWords).
"""

from __future__ import annotations

import math
import re

from ._errors import friendly
from ._time_limit import one_deadline

# ------------------------------------------------------------------------------------------------ take_transform
# plain name -> (SymPy function, letter it comes from, letter it goes to, what it is)
TRANSFORMS = {
    "laplace": ("laplace_transform", "t", "s", "the integral of f(t)*exp(-s*t) from 0 to infinity"),
    "inverse laplace": ("inverse_laplace_transform", "s", "t", "the f(t) whose Laplace transform is the formula"),
    "fourier": ("fourier_transform", "x", "k", "the integral of f(x)*exp(-2*pi*I*x*k) over all x (SymPy's "
                "convention, with 2*pi in the power)"),
    "inverse fourier": ("inverse_fourier_transform", "k", "x", "the integral of F(k)*exp(2*pi*I*x*k) over all k"),
    "mellin": ("mellin_transform", "x", "s", "the integral of x**(s - 1)*f(x) from 0 to infinity"),
    "inverse mellin": ("inverse_mellin_transform", "s", "x", "the f(x) whose Mellin transform is the formula, in the "
                       "strip of s given with between="),
    "sine": ("sine_transform", "x", "k", "sqrt(2/pi) times the integral of f(x)*sin(k*x) from 0 to infinity"),
    "inverse sine": ("inverse_sine_transform", "k", "x", "the sine transform back (it is its own inverse)"),
    "cosine": ("cosine_transform", "x", "k", "sqrt(2/pi) times the integral of f(x)*cos(k*x) from 0 to infinity"),
    "inverse cosine": ("inverse_cosine_transform", "k", "x", "the cosine transform back (it is its own inverse)"),
    "hankel": ("hankel_transform", "r", "k", "the integral of f(r)*besselj(order, k*r)*r from 0 to infinity"),
    "inverse hankel": ("inverse_hankel_transform", "k", "r", "the Hankel transform back (it is its own inverse)"),
}
TRANSFORM_SPELLINGS = {}
for _key, (_function, *_rest) in TRANSFORMS.items():
    _class = "".join(part.capitalize() for part in _function.split("_"))  # LaplaceTransform ...
    TRANSFORM_SPELLINGS.update({_function: _key, _function.replace("_", " "): _key, _class.lower(): _key,
                                f"{_key} transform": _key})
TRANSFORM_SPELLINGS.update({"inverse_laplace": "inverse laplace", "inverse_fourier": "inverse fourier",
                            "fourier sine": "sine", "fourier cosine": "cosine"})
del _key, _function, _rest, _class

# ------------------------------------------------------------------------------------------------ check_if_always
# plain kind -> (SymPy function, what it means)
ALWAYS = {
    "rising": ("is_increasing", "never goes down (it may stay level for a while)"),
    "falling": ("is_decreasing", "never goes up (it may stay level for a while)"),
    "strictly rising": ("is_strictly_increasing", "always goes up"),
    "strictly falling": ("is_strictly_decreasing", "always goes down"),
    "one way only": ("is_monotonic", "always goes up, or always goes down (strictly monotonic)"),
    "bending up": ("is_convex", "bends upwards everywhere (convex: a straight line between two points lies on or "
                   "above it)"),
}
ALWAYS_SPELLINGS = {"increasing": "rising", "is_increasing": "rising", "decreasing": "falling",
                    "is_decreasing": "falling", "strictly increasing": "strictly rising",
                    "is_strictly_increasing": "strictly rising", "strictly decreasing": "strictly falling",
                    "is_strictly_decreasing": "strictly falling", "monotonic": "one way only",
                    "is_monotonic": "one way only", "convex": "bending up", "is_convex": "bending up",
                    "going up": "rising", "going down": "falling"}

# ------------------------------------------------------------------------------------------------ show_as_code
# plain language -> (SymPy printer, what it writes)
LANGUAGES = {
    "c": ("ccode", "C (C99)"), "c++": ("cxxcode", "C++"), "fortran": ("fcode", "Fortran"),
    "glsl": ("glsl_code", "OpenGL Shading Language (GLSL)"), "javascript": ("jscode", "JavaScript"),
    "julia": ("julia_code", "Julia"), "maple": ("maple_code", "Maple"),
    "mathematica": ("mathematica_code", "Mathematica (Wolfram Language)"), "mathml": ("mathml", "MathML (content)"),
    "octave": ("octave_code", "Octave and MATLAB"), "python": ("pycode", "Python with its math module"),
    "r": ("rcode", "R"), "rust": ("rust_code", "Rust"), "smt-lib": ("smtlib_code", "SMT-LIB (for SMT solvers)"),
    "sympy": ("python", "SymPy code that makes the formula again"), "text": ("sstr", "plain text, as SymPy writes it"),
    "sympy tree": ("srepr", "SymPy's full form, every part named (srepr)"),
}
LANGUAGE_SPELLINGS = {"cpp": "c++", "cxx": "c++", "matlab": "octave", "js": "javascript", "smtlib": "smt-lib",
                      "smt": "smt-lib", "wolfram": "mathematica", "srepr": "sympy tree", "repr": "sympy tree",
                      "str": "text", "string": "text", "py": "python", "f90": "fortran", "f95": "fortran"}
for _language, (_printer, _) in LANGUAGES.items():
    if _printer not in LANGUAGES:  # "python" is a language here, and the name of the printer of "sympy"
        LANGUAGE_SPELLINGS.setdefault(_printer, _language)
del _language, _printer

MAX_TERMS = 10_000  # list_terms: at most this many terms
MAX_FOURIER_TERMS = 100  # find_fourier_series(how_many_terms=)
_PATH_PART = re.compile(r"^\s*([A-Za-z]\w*)\s*=\s*(.+?)\s*$", re.S)


def digits_of(expr) -> int:
    """The most digits of a whole number or of the top or bottom of a fraction in a SymPy answer, from the size of
    each number in bits (no number is written out)."""
    import sympy as sp

    most = 0
    for atom in getattr(expr, "atoms", lambda *_: ())(sp.Rational):
        for part in (atom.p, atom.q):
            most = max(most, math.floor(abs(int(part)).bit_length() * math.log10(2)) + 1)
    return most


def _value(table: dict, spellings: dict, value, step: str, option: str):
    from ._formula_algebra import _value as checked

    return checked(table, spellings, value, step, option)


def _end_value(sp, value, what: str):
    """An end of a range: a number, "infinity" or "-infinity", or a formula without letters ("pi", "2*pi")."""
    from ._errors import SimplydataError
    from ._formula import INFINITY, MINUS_INFINITY, _limit_value, parse

    if isinstance(value, str) and value.strip().lower() not in INFINITY + MINUS_INFINITY:
        found = parse(value, what)
        if found.free_symbols:
            raise SimplydataError(f'{what} takes numbers, "infinity", or a formula of numbers such as "2*pi"; '
                                  f'"{value}" has letters.')
        return found
    return _limit_value(sp, value, what)


def _range(sp, between, what: str, example: str, default=None):
    """between=[low, high] as SymPy numbers (low below high), or the default when between= is left out."""
    from ._errors import SimplydataError

    if between is None:
        return default
    if isinstance(between, (str, bytes)) or not isinstance(between, (list, tuple)) or len(between) != 2:
        raise SimplydataError(f"between= needs two values, the low end and the high end.\nFor example:  {example}")
    low, high = (_end_value(sp, v, "between=") for v in between)
    if (low - high).is_nonnegative:
        raise SimplydataError(f"between= must go from the low end to the high end; it was "
                              f"[{between[0]}, {between[1]}].")
    return low, high


def _domain(sp, ends):
    """The real numbers between two ends (SymPy Interval; an endless end is open), or all real numbers."""
    return sp.S.Reals if ends is None else sp.Interval(*ends)


MAX_KIND_ORDER = 10  # find_turning_points: the kind of a point is read from the slopes up to this order


def _turning_kind(sp, expr, x, point) -> str:
    """The kind of a point where the slope is 0, from the first slope after the first that is not 0 there (the
    higher-derivative test): an even one above 0 is a lowest point, below 0 a highest point; an odd one makes a flat
    step. Each slope and its value come from SymPy (diff, subs), under the time limit."""
    from ._formula import _guarded

    slope = expr
    for order in range(1, MAX_KIND_ORDER + 1):
        slope = _guarded(sp.diff, slope, x, what="SymPy diff")
        if order == 1:
            continue
        value = _guarded(sp.simplify, slope.subs(x, point), what="SymPy simplify")
        if value.is_zero:
            continue
        if value.is_zero is None or not value.is_real:
            return "cannot tell"
        if order % 2:
            return "flat step"
        return "lowest point" if value.is_positive else "highest point"
    return "cannot tell"


def _rules_of_roots(sp, expr, x) -> list:
    """What must hold for the roots and logs of a formula in one letter to be real: "6 - 2*x >= 0" for
    sqrt(6 - 2*x), "x - 2 > 0" for log(x - 2). An inside that SymPy knows to be never below 0 needs nothing."""
    from ._formula import formula_text

    if expr.free_symbols != {x}:
        return []
    inside = {(p.base, ">=" if p.exp.is_positive else ">") for p in expr.atoms(sp.Pow)
              if p.exp.is_Rational and p.exp.q % 2 == 0}
    inside |= {(f.args[0], ">") for f in expr.atoms(sp.log)}
    real = {x: sp.Dummy("x", real=True)}
    return sorted(f"{formula_text(part)} {sign} 0" for part, sign in inside if part.has(x)
                  and not (part.xreplace(real).is_positive or sign == ">=" and part.xreplace(real).is_nonnegative))


def _points_table(sp, points, what: str, fast: bool, value_of=None, kind_of=None):
    """A finite set of points as a table: at, at exactly (and the value there, and the kind of point)."""
    from ._formula import _result_rows, _show, float_of

    rows = []
    for point in sorted(points, key=lambda p: float_of(p) if p.is_real else math.inf):
        row = {"at": float_of(point), "at exactly": _show(point)}
        if value_of is not None:
            value = value_of(point)
            row["value"] = float_of(value) if not value.free_symbols else math.nan
            row["value exactly"] = _show(value)
        if kind_of is not None:
            row["kind"] = kind_of(point)
        rows.append(row)
    if not rows:
        import pandas as pd

        from .table import table

        columns = ["at", "at exactly"] + (["value", "value exactly"] if value_of is not None else [])
        columns += ["kind"] if kind_of is not None else []
        return table(pd.DataFrame(columns=columns), fast=fast)
    return _result_rows(rows, fast)


class _CalculusWords:
    """Calculus checks, series, transforms and code of a formula (Formula takes them from here)."""

    # ------------------------------------------------------------------------------------------- transforms
    @friendly
    @one_deadline
    def take_transform(self, name=None, from_letter=None, to_letter=None, order=0, between=None):
        """The Laplace, Fourier, Mellin, sine, cosine or Hankel transform. formula.take_transform("laplace")

        formula = sdata.formula("exp(-2*t)"), then formula.take_transform("laplace") gives 1/(s + 2) (SymPy
        laplace_transform). Names: "laplace", "fourier", "mellin", "sine", "cosine", "hankel", and each with
        "inverse " in front ("inverse laplace" gives exp(-2*t) back, with Heaviside(t): 0 before t = 0). from_letter=
        is the letter of the formula (t for Laplace, x for Fourier, s for an inverse Laplace, else the only letter);
        to_letter= the letter of the answer (s for Laplace, k for Fourier). The Fourier transform has SymPy's
        convention, with 2*pi in the power: the integral of f(x)*exp(-2*pi*I*x*k). order= is the order of the Bessel
        function of the Hankel transform (0 by itself); between= is the strip of s for "inverse mellin", such as
        between=[0, "infinity"]. The Laplace transform is printed with where it holds (for Re(s) > 2) and the Mellin
        transform with its strip; the others are given without SymPy's conditions. SymPy's names work too
        ("laplace_transform"). Gives a new formula; this one does not change. As SymPy laplace_transform; MATLAB
        laplace.
        """
        from ._errors import SimplydataError
        from ._formula import Formula, _guarded, _show, exact_number, need_sympy

        sp = need_sympy("formula.take_transform()")
        if name is None:
            raise SimplydataError('formula.take_transform() needs the name of a transform, such as '
                                  'formula.take_transform("laplace"). Names: '
                                  + ", ".join(f'"{n}"' for n in TRANSFORMS))
        key = _value(TRANSFORMS, TRANSFORM_SPELLINGS, name, "take_transform", "name")
        function_name, usual_from, usual_to, about = TRANSFORMS[key]
        letters = self._letters()
        if from_letter is None:
            from_letter = usual_from if usual_from in letters or len(letters) != 1 else letters[0]
        example = f'take_transform("{key}", from_letter="{usual_from}", to_letter="{usual_to}")'
        if from_letter is None or not isinstance(from_letter, str) or from_letter not in letters:
            raise SimplydataError(f"from_letter= needs one of the letters of the formula in quotes: "
                                  f"{', '.join(repr(n) for n in letters) or 'none'}.\nFor example:  formula.{example}")
        x = self._symbol(from_letter)
        if to_letter is None:
            to_letter = usual_to
        if not isinstance(to_letter, str) or not to_letter.isidentifier():
            raise SimplydataError(f'to_letter= is the letter of the answer in quotes, such as '
                                  f'to_letter="{usual_to}".')
        if to_letter == str(x) or to_letter in letters:
            new = usual_to if usual_to not in letters else "w"
            raise SimplydataError(f"to_letter= must be a new letter, not one of the formula's letters "
                                  f'({", ".join(letters)}): such as to_letter="{new}".')
        y = sp.Symbol(to_letter)
        values: list = [self._expr, x, y]
        named: dict = {}
        if key in ("hankel", "inverse hankel"):
            if isinstance(order, bool) or not isinstance(order, (int, float)) or not math.isfinite(order):
                raise SimplydataError("order= is the order of the Bessel function, a number such as order=0.")
            values.append(exact_number(sp, order))
        elif order != 0:
            raise SimplydataError(f'order= goes with "hankel" and "inverse hankel"; leave it out for "{key}".')
        if key == "inverse mellin":
            ends = _range(sp, between, "between=", f'take_transform("inverse mellin", between=[0, "infinity"])')
            if ends is None:
                raise SimplydataError('take_transform("inverse mellin") needs between=, the strip of s where the '
                                      'transform holds, such as between=[0, "infinity"].')
            values.append(ends)
        elif between is not None:
            raise SimplydataError(f'between= goes with "inverse mellin" (the strip of s); leave it out for "{key}".')
        elif key not in ("laplace", "mellin"):
            named["noconds"] = True
        found = _guarded(getattr(sp, function_name), *values, what=f"SymPy {function_name}", **named)
        from sympy.integrals.transforms import IntegralTransform

        where = ""
        if isinstance(found, tuple):  # (transform, where it holds, condition)
            if key == "laplace" and len(found) == 3 and found[1] != -sp.oo:
                where = f", for Re({y}) > {_show(found[1])}"
            elif key == "mellin" and len(found) == 3:
                low, high = found[1]
                where = f", for {_show(low)} < Re({y}) < {_show(high)}"
            found = found[0]
        if found.has(IntegralTransform):
            raise SimplydataError(f"SymPy found no formula for the {key} transform of {_show(self._expr)} (SymPy "
                                  f"{function_name} gave it back unworked). formula.as_sympy() hands the formula to "
                                  "SymPy itself.")
        print(f"The {key} transform of {_show(self._expr)} ({about}): {_show(found)}{where}   (SymPy {function_name})")
        return Formula(found)

    # ------------------------------------------------------------------------------------------- along a path
    @friendly
    @one_deadline
    def find_area_along_path(self, path=None, between=None):
        """The area under the formula along a path: the line integral.
        area = formula.find_area_along_path(path="x = cos(t), y = sin(t)", between=[0, "2*pi"])

        formula = sdata.formula("x**2 + y**2"), then formula.find_area_along_path(path="x = cos(t), y = sin(t)",
        between=[0, "2*pi"]) gives 2*pi: the formula added up along the circle, each bit of path times its length,
        like the area of a curtain hung from the path up to the formula (SymPy line_integrate). path= gives each
        letter of the formula as a formula of one new letter (t), as text "x = cos(t), y = sin(t)" or a dict
        {"x": "cos(t)", "y": "sin(t)"}; between= is where that letter starts and ends (numbers, or formulas of
        numbers such as "2*pi"). Gives a number, or a formula when letters are left. As SymPy line_integrate.
        """
        from ._errors import SimplydataError
        from ._formula import _guarded, _show, need_sympy, parse
        from ._formula_algebra import _back

        sp = need_sympy("formula.find_area_along_path()")
        example = 'formula.find_area_along_path(path="x = cos(t), y = sin(t)", between=[0, "2*pi"])'
        pieces = self._path_pieces(path, example)
        letters = self._letters()
        missing = [n for n in letters if n not in pieces]
        extra = [n for n in pieces if n not in letters]
        if missing or extra:
            raise SimplydataError(f"path= needs a formula for each letter of {_show(self._expr)} "
                                  f"({', '.join(letters) or 'none'})" + (f"; it has none for {', '.join(missing)}"
                                                                         if missing else "")
                                  + (f"; {', '.join(extra)} is not a letter of the formula" if extra else "")
                                  + f".\nFor example:  {example}")
        made = {n: parse(text, "path=") for n, text in pieces.items()}
        along = sorted({str(s) for e in made.values() for s in e.free_symbols})
        if len(along) != 1 or along[0] in letters:
            raise SimplydataError(f"path= needs every formula in one new letter that runs along the path, such as t; "
                                  f"these have {', '.join(along) or 'none'}.\nFor example:  {example}")
        ends = _range(sp, between, "between=", example)
        if ends is None:
            raise SimplydataError(f"find_area_along_path() needs between=, where {along[0]} starts and ends.\n"
                                  f"For example:  {example}")
        t = next(iter(next(e for e in made.values() if e.free_symbols).free_symbols))
        order = [self._symbol(n) for n in letters]
        curve = sp.Curve([made[n] for n in letters], (t, *ends))
        found = _guarded(sp.line_integrate, self._expr, curve, order, what="SymPy line_integrate")
        if found.has(sp.Integral):
            raise SimplydataError(f"SymPy found no exact area of {_show(self._expr)} along this path (SymPy "
                                  "line_integrate left an integral).")
        said = ", ".join(f"{n} = {_show(made[n])}" for n in letters)
        print(f"The area under {_show(self._expr)} along the path {said}, {t} from {_show(ends[0])} to "
              f"{_show(ends[1])}: {_show(found)}   (SymPy line_integrate)")
        return _back(sp, found)

    @friendly
    @one_deadline
    def find_length_of_curve(self, between=None):
        """The length of the curve y = formula between two values of its letter (the arc length).
        length = formula.find_length_of_curve(between=[0, 1])

        formula = sdata.formula("x**2"), then formula.find_length_of_curve(between=[0, 1]) gives 1.4789, exactly
        asinh(2)/4 + sqrt(5)/2: the length of the curve y = x**2 from x = 0 to x = 1, as a piece of string laid
        along it would measure (SymPy line_integrate of 1 along the Curve (x, x**2), which builds the length element
        sqrt(1 + slope**2) and adds it up). The formula has one letter; between= is where that letter starts and
        ends (numbers, or formulas of numbers such as "pi"). When SymPy finds no exact length, it stops and gives the
        sdata.find_area_under(...) call that adds up the same length element as a decimal (SciPy quad). Gives a
        number. Sibling: find_area_along_path. Other names: arc length, arclength, curve length.
        """
        from ._errors import SimplydataError
        from ._formula import _guarded, _show, need_sympy
        from ._formula_algebra import _back

        sp = need_sympy("formula.find_length_of_curve()")
        example = 'formula.find_length_of_curve(between=[0, 1])   (with formula = sdata.formula("x**2"))'
        letters = self._letters()
        if len(letters) > 1:
            raise SimplydataError(f"find_length_of_curve() measures the curve y = formula of one letter; "
                                  f"{_show(self._expr)} has {len(letters)} letters ({', '.join(letters)}). Give the "
                                  "others numbers first with formula.put_in(...).")
        ends = _range(sp, between, "between=", example)
        if ends is None:
            raise SimplydataError(f"find_length_of_curve() needs between=, where the letter starts and ends.\n"
                                  f"For example:  {example}")
        x = self._symbol(letters[0]) if letters else sp.Symbol("x")
        where = f"from {x} = {_show(ends[0])} to {x} = {_show(ends[1])}"
        # SymPy's integration tries random points (sympy.core.random), and in the helper process that kept for the
        # session their state is whatever earlier jobs left: the same length took 0.3 s or 2.8 s, and on a slow
        # computer ran past the time limit (PR #165 CI, windows 3.12). SymPy's own seed fixes its path; the length is
        # the same for every seed.
        from sympy.core import random as sympy_random

        _guarded(sympy_random.seed, 0, what="SymPy random seed")
        self._check_unbroken_curve(sp, x, ends, where)
        across, up = sp.Dummy("across"), sp.Dummy("up")  # the plane's two letters; the length element needs no field
        curve = sp.Curve([x, self._expr], (x, *ends))
        found = _guarded(sp.line_integrate, sp.Integer(1), curve, [across, up], what="SymPy line_integrate")
        if found == sp.oo:
            print(f"The curve y = {_show(self._expr)} {where} is endlessly long   (SymPy line_integrate)")
            return math.inf
        value = _guarded(found.evalf, what="SymPy evalf")
        if found.has(sp.Integral) or not value.is_number or value.has(sp.Subs, sp.Derivative):
            # the length element itself, sqrt(1 + slope**2) with the slope from SymPy diff: the integrand line_integrate
            # leaves can come back rewritten with the wrong sign (sqrt(...)/x for (x**2)**(1/3) on [-1, 0])
            element = _guarded(sp.sqrt, 1 + _guarded(sp.diff, self._expr, x, what="SymPy diff") ** 2, what="SymPy sqrt")
            low, high = (f'"{_show(e)}"' if not e.is_Number else _show(e) for e in ends)
            raise SimplydataError(f"SymPy found no exact length of the curve y = {_show(self._expr)} {where} (SymPy "
                                  f"line_integrate left the integral of {_show(element)}). As a decimal, add up that "
                                  f'length element: sdata.find_area_under("{_show(element)}", between=[{low}, '
                                  f"{high}])\n(SciPy quad).")
        if _guarded(sp.im, value, what="SymPy im") != 0:
            raise SimplydataError(f"SymPy gives a complex number for the length of the curve y = {_show(self._expr)} "
                                  f"{where} ({_show(found)}): SymPy reads the formula as a complex number for part of "
                                  "the range (for example x**(2/3) of a negative x). A length is a real number, so "
                                  "simplydata stops. Choose between= where the formula gives real numbers, or write "
                                  "it so that it does (for example real_root(x, 3)**2 for the real cube root squared).")
        shown = _show(found)
        decimal = _back(sp, found)
        about = "" if found.is_Integer or not isinstance(decimal, float) else f" (about {decimal:.6g})"
        print(f"The length of the curve y = {_show(self._expr)} {where}: {shown}{about}   (SymPy line_integrate of 1 "
              f"along Curve([{x}, {_show(self._expr)}]))")
        return decimal

    def _check_unbroken_curve(self, sp, x, ends, where: str) -> None:
        """find_length_of_curve: SymPy continuous_domain says where y = formula is real and unbroken, and where its slope
        is; a break or a corner inside the range stops with the pieces to measure (review fix round, PR #165)."""
        from sympy.calculus.util import continuous_domain

        from ._errors import SimplydataError
        from ._formula import _guarded, _show

        whole = sp.Interval(*ends)
        inside = sp.Interval.open(*ends)
        shown = _show(self._expr)
        cannot = (f"SymPy cannot check that y = {shown} is one unbroken, smooth curve {where} (calculus "
                  "continuous_domain), so simplydata does not measure it. For a formula with abs(), corners or pieces, "
                  "measure each smooth piece on its own, written without abs() or Piecewise, and add the lengths: for "
                  "abs(x) from -1 to 1, sdata.formula('-x') between=[-1, 0] and sdata.formula('x') between=[0, 1].")
        try:
            real = _guarded(continuous_domain, self._expr, x, whole, what="SymPy continuous_domain")
        except (NotImplementedError, TypeError, ValueError):
            raise SimplydataError(cannot) from None
        missing = whole - real
        gaps = missing & inside
        if missing != sp.S.EmptySet and not isinstance(missing, sp.FiniteSet):
            raise SimplydataError(f"y = {shown} has no real value for {x} in {_show(missing)} (for example the square "
                                  f"root or the log of a negative number), so there is no curve there to measure. "
                                  f"Choose between= where the formula gives real numbers (SymPy continuous_domain: "
                                  f"{_show(real)}).")
        if gaps != sp.S.EmptySet:
            points = ", ".join(f"{x} = {_show(p)}" for p in sorted(gaps, key=float))
            raise SimplydataError(f"y = {shown} is not defined at {points}, inside between=[{_show(ends[0])}, "
                                  f"{_show(ends[1])}], so the curve breaks there (SymPy continuous_domain): near such a "
                                  "break a curve can run off endlessly, and its length across the break has no "
                                  "meaning. Measure a piece on one side of the break, with between= ending before it.")
        try:
            slope = _guarded(sp.diff, self._expr, x, what="SymPy diff")
            smooth = _guarded(continuous_domain, slope, x, inside, what="SymPy continuous_domain")
        except (NotImplementedError, TypeError, ValueError):
            raise SimplydataError(cannot) from None
        corners = inside - smooth
        if corners == sp.S.EmptySet:
            return
        if not isinstance(corners, sp.FiniteSet):
            raise SimplydataError(cannot)
        cuts = [ends[0], *sorted(corners, key=float), ends[1]]
        pieces = " and ".join(f"between=[{_show(a)}, {_show(b)}]" for a, b in zip(cuts, cuts[1:]))
        points = ", ".join(f"{x} = {_show(p)}" for p in cuts[1:-1])
        raise SimplydataError(f"The slope of y = {shown} jumps or runs off at {points} (a corner or a sharp point; "
                              f"SymPy continuous_domain of the slope), inside the range, so simplydata does not measure "
                              f"across it in one go. Measure each smooth piece and add the lengths: {pieces}.")

    def _path_pieces(self, path, example: str) -> dict:
        from ._errors import SimplydataError

        if isinstance(path, dict) and path and all(isinstance(k, str) and isinstance(v, str) for k, v in path.items()):
            return dict(path)
        if not isinstance(path, str) or not path.strip():
            raise SimplydataError(f"find_area_along_path() needs path=, each letter as a formula of one new letter."
                                  f"\nFor example:  {example}")
        parts, depth, start = [], 0, 0
        for i, sign in enumerate(path):  # split at the commas outside brackets
            depth += {"(": 1, ")": -1, "[": 1, "]": -1}.get(sign, 0)
            if sign == "," and depth == 0:
                parts.append(path[start:i])
                start = i + 1
        parts.append(path[start:])
        out = {}
        for part in parts:
            found = _PATH_PART.match(part)
            if not found:
                raise SimplydataError(f'path= reads "letter = formula" parts with commas between; "{part.strip()}" is '
                                      f"not one.\nFor example:  {example}")
            out[found.group(1)] = found.group(2)
        return out

    # ------------------------------------------------------------------------------------------- calculus checks
    @friendly
    @one_deadline
    def check_if_always(self, kind=None, between=None, for_letter=None):
        """Whether the formula is always rising, falling or bending up.
        answer = formula.check_if_always("rising", between=[0, 5])

        formula = sdata.formula("x**3"), then formula.check_if_always("rising", between=[-1, 1]) gives True (SymPy
        is_increasing). Kinds: "rising" (never goes down), "falling" (never goes up), "strictly rising" (always goes
        up), "strictly falling" (always goes down), "one way only" (always up or always down: strictly monotonic,
        is_monotonic) and "bending up" (convex, is_convex). between= is the range of the letter (every real number
        when left out). The check is made where the formula has a value in that range (SymPy continuous_domain):
        sqrt(x) is always rising, from 0 on, and log(x) on [0, "infinity"] is rising where it is defined, above 0.
        When the formula has a gap inside the range (1/x at 0), the pieces cannot be compared, so the answer is None,
        said plainly; give between= one piece. Gives True or False; None when SymPy cannot tell. As SymPy
        is_increasing.
        """
        from ._errors import SimplydataError
        from ._formula import _guarded, _show, need_sympy

        sp = need_sympy("formula.check_if_always()")
        if kind is None:
            raise SimplydataError('formula.check_if_always() needs a kind, such as formula.check_if_always("rising"). '
                                  "Kinds: " + ", ".join(f'"{k}"' for k in ALWAYS))
        key = _value(ALWAYS, ALWAYS_SPELLINGS, kind, "check_if_always", "kind")
        function_name, meaning = ALWAYS[key]
        x = self._letter("check_if_always", for_letter, f'check_if_always("{key}", for_letter="x")')
        ends = _range(sp, between, "between=", f'formula.check_if_always("{key}", between=[0, 5])')
        wanted = sp.S.Reals if ends is None else sp.Interval.open(*ends)
        from sympy.calculus.util import continuous_domain

        defined = _guarded(continuous_domain, self._expr, x, wanted, what="SymPy continuous_domain")
        where = f"for {x} from {_show(ends[0])} to {_show(ends[1])}" if ends else f"for every real {x}"
        if defined == sp.S.EmptySet:
            raise SimplydataError(f"{_show(self._expr)} has no value {where}, so it is neither rising nor falling "
                                  "there (SymPy continuous_domain).")
        if not isinstance(defined, sp.Interval):
            print(f"{_show(self._expr)} has a gap {where}: it has a value only on {defined} (SymPy "
                  "continuous_domain), so the pieces cannot be checked as one. Give between= one piece, such as "
                  f"between=[{_show(defined.args[0].inf) if isinstance(defined, sp.Union) else 0}, "
                  f"{_show(defined.args[0].sup) if isinstance(defined, sp.Union) else 1}].")
            return None
        domain = sp.Interval.open(defined.inf, defined.sup)  # inside: the slope may have no value at an end
        if defined != wanted:
            where += (f", where it has a value (from {_show(defined.inf)} to {_show(defined.sup)}; SymPy "
                      "continuous_domain)")
        if function_name == "is_convex":
            found = _guarded(sp.is_convex, self._expr, x, what="SymPy is_convex", domain=domain)
        else:
            found = _guarded(getattr(sp, function_name), self._expr, domain, x, what=f"SymPy {function_name}")
        if found is None:
            print(f"SymPy cannot tell whether {_show(self._expr)} is always {key} {where}   (SymPy {function_name})")
            return None
        answer = bool(found)
        if answer:
            print(f"{_show(self._expr)} is always {key} {where}: it {meaning}   (SymPy {function_name})")
        else:
            print(f"{_show(self._expr)} is not always {key} {where} (always {key}: it {meaning})   (SymPy "
                  f"{function_name})")
        return answer

    @friendly
    @one_deadline
    def find_turning_points(self, between=None, for_letter=None, fast=False):
        """Where the slope of the formula is 0: its turning points. points = formula.find_turning_points()

        formula = sdata.formula("x**3 - 3*x"), then formula.find_turning_points() gives -1 and 1, with the value of the
        formula at each (SymPy stationary_points). The column kind says "highest point", "lowest point" or "flat
        step" (the slope is 0 but the formula goes on the same way, as x**3 at 0), from the first higher slope that is
        not 0 there; "cannot tell" when SymPy cannot. between= keeps the points in a range of the letter; a repeating
        formula (sin(x)) needs a range of finite length. A formula with no such point gives an empty table. Gives a
        table: at, at exactly, value, value exactly, kind. As SymPy stationary_points.
        """
        from ._formula import _guarded, need_sympy

        sp = need_sympy("formula.find_turning_points()")
        x = self._letter("find_turning_points", for_letter, 'find_turning_points(for_letter="x")')
        ends = _range(sp, between, "between=", "formula.find_turning_points(between=[0, 7])")
        found = _guarded(sp.stationary_points, self._expr, x, _domain(sp, ends), what="SymPy stationary_points")
        return self._point_set(sp, found, x, ends, "turning points", "stationary_points", fast, with_value=True)

    @friendly
    @one_deadline
    def find_where_undefined(self, between=None, for_letter=None, fast=False):
        """Where the formula has no value: its singularities. points = formula.find_where_undefined()

        formula = sdata.formula("1/(x**2 - 1)"), then formula.find_where_undefined() gives -1 and 1, where the formula
        divides by 0 (SymPy singularities). between= keeps the points in a range of the letter; a repeating formula
        (tan(x)) needs a range of finite length. Gives a table: at, at exactly. As SymPy singularities.
        """
        from ._formula import _guarded, need_sympy

        sp = need_sympy("formula.find_where_undefined()")
        x = self._letter("find_where_undefined", for_letter, 'find_where_undefined(for_letter="x")')
        ends = _range(sp, between, "between=", "formula.find_where_undefined(between=[0, 7])")
        found = _guarded(sp.singularities, self._expr, x, _domain(sp, ends), what="SymPy singularities")
        table = self._point_set(sp, found, x, ends, "points where it is undefined", "singularities", fast)
        for rule in _rules_of_roots(sp, self._expr, x):
            print(f'Note: these are single points only. The formula also needs {rule}: sdata.solve("{rule}", '
                  "exactly=True) says where that holds.")
        return table

    def _point_set(self, sp, found, x, ends, what: str, function_name: str, fast: bool, with_value: bool = False):
        from ._errors import SimplydataError
        from ._formula import _guarded, _show, float_of

        where = f" for {x} from {_show(ends[0])} to {_show(ends[1])}" if ends else ""
        empty = found == sp.S.EmptySet or getattr(found, "is_empty", None) is True  # none: an empty table
        if isinstance(found, sp.ConditionSet):
            raise SimplydataError(f"SymPy cannot tell where the {what} of {_show(self._expr)}{where} are: it can "
                                  f"only write them as the solutions of {_show(found.condition)} (SymPy "
                                  f"{function_name}). sdata.solve(\"...\", between=[...]) finds such points in "
                                  "numbers.")
        if not empty and not isinstance(found, sp.FiniteSet):
            raise SimplydataError(f"The {what} of {_show(self._expr)}{where} are endless: {found} (SymPy "
                                  f"{function_name}). Keep the letter to a range of finite length with between=, "
                                  "such as between=[0, 7].")

        def value_of(point):
            return _guarded(self._expr.subs, x, point, what="SymPy subs")

        points = [] if empty else list(found)
        # from small to big, as the rows of the table
        points.sort(key=lambda p: (float_of(p), "") if p.is_real else (math.inf, str(p)))
        kinds = {p: _turning_kind(sp, self._expr, x, p) for p in points} if with_value else {}
        said = ", ".join(_show(p) for p in points if kinds.get(p) not in ("flat step", "cannot tell")) or \
            ("none among the real numbers" if function_name == "singularities" and not ends else "none")
        # the slope is 0 at a flat step too, but the curve does not turn there (x**3 at 0)
        for kind, words in (("flat step", "flat steps, where the slope is 0 but the curve does not turn"),
                            ("cannot tell", "the slope is 0, but SymPy cannot tell if the curve turns")):
            some = [_show(p) for p in points if kinds.get(p) == kind]
            if some:
                said += f"; {words if len(some) > 1 else words.replace('flat steps', 'a flat step')}: {', '.join(some)}"
        print(f"The {what} of {_show(self._expr)}{where}: {said}   (SymPy {function_name})")
        return _points_table(sp, points, what, fast, value_of if with_value else None, kinds.get if with_value else None)

    @friendly
    def find_period(self, for_letter=None):
        """How often the formula repeats: its period. period = formula.find_period()

        formula = sdata.formula("sin(2*x)"), then formula.find_period() gives pi (about 3.14159): the formula is the
        same at x and at x + pi (SymPy periodicity). A formula that does not repeat gives None, which simplydata
        says. Gives a number, or a formula when other letters are in the period (sin(a*x)). As SymPy periodicity.
        """
        from ._formula import _guarded, _show, need_sympy
        from ._formula_algebra import _back

        sp = need_sympy("formula.find_period()")
        x = self._letter("find_period", for_letter, 'find_period(for_letter="x")')
        found = _guarded(sp.periodicity, self._expr, x, what="SymPy periodicity")
        if found is None:
            print(f"{_show(self._expr)} does not repeat as {x} changes (or SymPy cannot find how often)   "
                  "(SymPy periodicity)")
            return None
        print(f"{_show(self._expr)} repeats every {_show(found)} in {x}   (SymPy periodicity)")
        return _back(sp, found)

    # ------------------------------------------------------------------------------------------- series
    @friendly
    @one_deadline
    def find_fourier_series(self, between=None, how_many_terms=3, for_letter=None):
        """The formula as a sum of sines and cosines (its Fourier series).
        series = formula.find_fourier_series(between=["-pi", "pi"])

        formula = sdata.formula("x"), then formula.find_fourier_series(between=["-pi", "pi"]) gives 2*sin(x) -
        sin(2*x) + 2*sin(3*x)/3: the first how_many_terms= parts of the series that are not 0 (3 by itself, up to
        100), where the constant is one part and each frequency, its cosine and its sine together, is one part
        (SymPy fourier_series, then truncate). between= is the range that repeats, ["-pi", "pi"] by itself. Gives a
        new formula. As SymPy fourier_series.
        """
        from ._errors import SimplydataError
        from ._formula import Formula, _guarded, _show, _whole, need_sympy

        sp = need_sympy("formula.find_fourier_series()")
        x = self._letter("find_fourier_series", for_letter, 'find_fourier_series(for_letter="x")')
        count = _whole(how_many_terms, "how_many_terms=", 1, MAX_FOURIER_TERMS,
                       'formula.find_fourier_series(between=["-pi", "pi"], how_many_terms=5)')
        ends = _range(sp, between, "between=", 'formula.find_fourier_series(between=["-pi", "pi"])',
                      default=(-sp.pi, sp.pi))
        if not (ends[0].is_finite and ends[1].is_finite):
            raise SimplydataError("between= needs a range of finite length for a Fourier series, such as "
                                  'between=["-pi", "pi"].')
        series = _guarded(sp.fourier_series, self._expr, (x, *ends), what="SymPy fourier_series")
        found = _guarded(series.truncate, count, what="SymPy truncate")
        print(f"{_show(self._expr)} as a Fourier series over {x} from {_show(ends[0])} to {_show(ends[1])}, the "
              f"first {count} part{'s' if count != 1 else ''} that are not 0 (the constant, and each frequency "
              f"with its cosine and sine): {_show(found)}   (SymPy fourier_series)")
        return Formula(found)

    @friendly
    @one_deadline
    def find_residue_at(self, at=0, for_letter=None):
        """The residue of the formula at a point (complex analysis). residue = formula.find_residue_at(0)

        formula = sdata.formula("exp(x)/x**3"), then formula.find_residue_at(0) gives 1/2: the number in front of
        1/x in the series of the formula around x = 0 (SymPy residue). at= is the point: a number, a complex number
        (1j, or "I" in text: 1/(x**2 + 1) has the residue -I/2 at "I"), or a formula of numbers such as "pi" or
        "2*I". Gives a number, or a formula when letters are left. As SymPy residue.
        """
        from ._errors import SimplydataError
        from ._formula import _guarded, _show, exact_number, need_sympy, parse
        from ._formula_algebra import _back

        sp = need_sympy("formula.find_residue_at()")
        x = self._letter("find_residue_at", for_letter, 'find_residue_at(0, for_letter="x")')
        if isinstance(at, complex):
            point = exact_number(sp, at.real) + sp.I * exact_number(sp, at.imag)
        elif isinstance(at, str) and at.strip().lower() not in ("infinity", "inf", "oo", "-infinity", "-inf",
                                                               "-oo", "minus infinity", "+infinity"):
            point = parse(at, "at=")
            point = point.xreplace({s: sp.I for s in point.free_symbols if str(s) in ("I", "i")})
            if point.free_symbols:
                raise SimplydataError(f'at= takes a point: a number, or a formula of numbers such as "pi" or "2*I"; '
                                      f'"{at}" has letters.')
        else:
            point = _end_value(sp, at, "at=")
            if not point.is_finite:
                raise SimplydataError("at= takes a point at a finite place; the residue at infinity is not one of "
                                      "simplydata's words (formula.as_sympy() hands the formula to SymPy).")
        try:
            found = _guarded(sp.residue, self._expr, x, point, what="SymPy residue")
        except NotImplementedError as error:
            raise SimplydataError(f"SymPy cannot find the residue of {_show(self._expr)} at {x} = {_show(point)} "
                                  f"(SymPy residue: {error}); such a point (an essential singularity) needs the "
                                  "series by hand.") from None
        print(f"The residue of {_show(self._expr)} at {x} = {_show(point)}: {_show(found)}   (SymPy residue)")
        return _back(sp, found)

    @friendly
    @one_deadline
    def list_terms(self, between=None, for_letter=None, fast=False):
        """The terms of a sequence, one for each whole number in a range. terms = formula.list_terms(between=[1, 10])

        formula = sdata.formula("n**2"), then formula.list_terms(between=[1, 5]) gives 1, 4, 9, 16 and 25 (SymPy
        sequence). between= gives the first and the last whole number (up to 10,000 terms). Gives a table: the
        letter, term, term exactly. sdata.find_sum_of_series adds the terms up. As SymPy sequence; R seq.
        """
        from ._errors import SimplydataError
        from ._formula import _guarded, _result_rows, _show, need_sympy

        sp = need_sympy("formula.list_terms()")
        x = self._letter("list_terms", for_letter, 'list_terms(between=[1, 10], for_letter="n")')
        example = "formula.list_terms(between=[1, 10])"
        if isinstance(between, (str, bytes)) or not isinstance(between, (list, tuple)) or len(between) != 2 or any(
                isinstance(v, bool) or not isinstance(v, int) for v in between):
            raise SimplydataError(f"list_terms() needs between= the first and the last whole number.\n"
                                  f"For example:  {example}")
        low, high = int(between[0]), int(between[1])
        if high < low:
            raise SimplydataError(f"between= must go from the first to the last; it was [{low}, {high}].")
        if high - low + 1 > MAX_TERMS:
            raise SimplydataError(f"list_terms() lists up to {MAX_TERMS:,} terms; [{low}, {high}] has "
                                  f"{high - low + 1:,}. Use a shorter range.")
        from ._formula import MAX_DIGITS, float_of

        said = f"The terms of {_show(self._expr)} for {x} from {low} to {high}"
        from ._formula_gaps import is_gap, without_gap_numbers

        for end in sorted({low, (low + high) // 2, high}):  # the size of a term, from SymPy evalf, before any is made
            if is_gap(sp, self._expr, {x: sp.Integer(end)}):
                continue
            try:
                size = _guarded(self._expr.evalf, 15, subs={x: end}, what="SymPy evalf")
            except (ValueError, TypeError, ZeroDivisionError):
                continue
            if size.is_number and size.is_finite and size != 0 and size.is_real:
                digits = _guarded(sp.log, sp.Abs(size), 10, what="SymPy log")
                if digits.is_real and digits > MAX_DIGITS:
                    raise SimplydataError(f"{said}: the term at {x} = {end} has about {int(digits):,} digits; a term "
                                          f"may have up to {MAX_DIGITS} digits. Use a shorter range.")
        sequence = _guarded(sp.sequence, self._expr, (x, low, high), what="SymPy sequence")
        terms = _guarded(sequence.__getitem__, slice(None), what="SymPy sequence")
        too_long = [position for position, term in zip(range(low, high + 1), terms) if digits_of(term) > MAX_DIGITS]
        if too_long:
            raise SimplydataError(f"{said}: the term at {x} = {too_long[0]} has more than {MAX_DIGITS} digits "
                                  f"({len(too_long)} term{'s' if len(too_long) != 1 else ''} in all); a term may have "
                                  f"up to {MAX_DIGITS} digits. Use a shorter range.")
        rows = []
        name = str(x)
        decimals = [float_of(term) if not term.free_symbols and digits_of(term) <= 300 and term.is_real else math.nan
                    for term in terms]
        if self._expr.free_symbols == {x}:  # 1/(0.1*n - 0.3) at 3: a number only because 0.1 is not exact
            checked = without_gap_numbers(sp, self._expr, [x], [range(low, high + 1)], decimals)
            for at in [i for i, d in enumerate(decimals) if math.isfinite(d) and not math.isfinite(checked[i])]:
                decimals[at], terms[at] = math.nan, sp.nan if math.isnan(checked[at]) else sp.zoo
        for position, term, decimal in zip(range(low, high + 1), terms, decimals):
            rows.append({name: position, "term": decimal, "term exactly": _show(term)})
        shown = ", ".join(r["term exactly"] for r in rows[:10]) + (" ..." if len(rows) > 10 else "")
        print(f"The terms of {_show(self._expr)} for {name} from {low} to {high}: {shown}   (SymPy sequence)")
        return _result_rows(rows, fast)

    # ------------------------------------------------------------------------------------------- grids of slopes
    @friendly
    def find_hessian(self, for_letters=None):
        """The grid of every second slope of the formula (its Hessian), exactly. grid = formula.find_hessian()

        formula = sdata.formula("x**2*y + y**3"), then formula.find_hessian() gives the exact grid [[2*y, 2*x], [2*x,
        6*y]]: row i, column j is the slope for letter i of the slope for letter j (SymPy hessian). for_letters= gives
        the letters and their order (every letter, in alphabetical order, by itself). Gives an exact grid
        (sdata.number_grid(..., exactly=True)): grid.find_determinant() and grid.find_value_at(x=1, y=2) work on it.
        As SymPy hessian.
        """
        from ._errors import SimplydataError
        from ._exact_grid import ExactGrid
        from ._formula import _guarded, _show, need_sympy

        sp = need_sympy("formula.find_hessian()")
        letters = self._letters() if for_letters is None else for_letters
        if isinstance(letters, str):
            letters = [letters]
        if not isinstance(letters, (list, tuple)) or not letters:
            raise SimplydataError(f"{_show(self._expr)} has no letter, so it has no Hessian."
                                  if for_letters is None else 'for_letters= needs a list of letters, such as '
                                  'for_letters=["x", "y"].')
        symbols = [self._letter("find_hessian", n, 'find_hessian(for_letters=["x", "y"])') for n in letters]
        found = _guarded(sp.hessian, self._expr, symbols, what="SymPy hessian")
        print(f"The Hessian of {_show(self._expr)} for {', '.join(str(s) for s in symbols)}: "
              f"{_show(found.tolist())}   (SymPy hessian)")
        return ExactGrid(found)

    @friendly
    def find_wronskian(self, others=None, for_letter=None, whole_numbers_only=False):
        """The Wronskian of the formula and other formulas: 0 everywhere when they depend on each other.
        answer = formula.find_wronskian(["exp(2*x)"])

        formula = sdata.formula("exp(x)"), then formula.find_wronskian(["exp(2*x)"]) gives exp(3*x): the determinant
        of the grid of the formulas and their slopes (SymPy wronskian). Not 0 means the formulas are independent
        (the solutions of a differential equation form a basis). whole_numbers_only=True treats the letter as whole
        numbers and gives the Casoratian, the same for sequences, with steps of 1 in place of slopes (SymPy
        casoratian). SymPy's answer is not made simpler: formula.make_simpler() does that. As SymPy wronskian.
        """
        from ._errors import SimplydataError
        from ._formula import Formula, _guarded, _show, need_sympy

        sp = need_sympy("formula.find_wronskian()")
        if not isinstance(whole_numbers_only, bool):
            raise SimplydataError("whole_numbers_only= is True or False.")
        items = self._others(others, "find_wronskian", 'find_wronskian(["cos(x)"])')
        letters = sorted({str(s) for e in (self._expr, *items) for s in e.free_symbols})
        if for_letter is None:
            if len(letters) != 1:
                raise SimplydataError(f"find_wronskian() needs for_letter= when the formulas have "
                                      f"{len(letters) or 'no'} letters ({', '.join(letters) or 'none'}).")
            for_letter = letters[0]
        if for_letter not in letters:
            raise SimplydataError(f"for_letter= needs one of the letters {', '.join(letters)} in quotes.")
        x = next(s for e in (self._expr, *items) for s in e.free_symbols if str(s) == for_letter)
        functions = [self._expr, *items]
        name = "casoratian" if whole_numbers_only else "wronskian"
        named = {"zero": False} if whole_numbers_only else {}  # the Casoratian as a formula in n, not at n = 0
        found = _guarded(getattr(sp, name), functions, x, what=f"SymPy {name}", **named)
        said = ", ".join(_show(f) for f in functions)
        print(f"The {name.capitalize()} of {said} in {x}: {_show(found)}   (SymPy {name})")
        return Formula(found)

    # ------------------------------------------------------------------------------------------- showing
    @friendly
    def show_as_code(self, language=None):
        """The formula written as code of another language; also gives the text back. formula.show_as_code("r")

        formula = sdata.formula("sin(x)**2"), then formula.show_as_code("r") prints sin(x)^2
        (SymPy rcode). Languages: "c", "c++", "fortran", "glsl", "javascript", "julia", "maple", "mathematica",
        "mathml", "octave" (MATLAB too), "python", "r", "rust", "smt-lib", "sympy" (SymPy code that makes the
        formula again), "text" and "sympy tree" (SymPy's full form, srepr). SymPy's names work too ("rcode",
        "julia_code"). Nothing is written to a file. show_as_latex() writes LaTeX. As SymPy rcode, ccode ...
        """
        from ._errors import SimplydataError
        from ._formula import _guarded, need_sympy

        from ._formula import _show

        sp = need_sympy("formula.show_as_code()")
        if language is None:
            raise SimplydataError('formula.show_as_code() needs a language, such as formula.show_as_code("r"). '
                                  "Languages: " + ", ".join(f'"{n}"' for n in LANGUAGES))
        key = _value(LANGUAGES, LANGUAGE_SPELLINGS, language, "show_as_code", "language")
        printer = getattr(sp, LANGUAGES[key][0])
        from sympy.printing.codeprinter import PrintMethodNotImplementedError

        try:
            text = str(_guarded(printer, self._expr, what=f"SymPy {LANGUAGES[key][0]}"))
        except PrintMethodNotImplementedError as error:
            function = str(error).split(":")[-1].strip().split()[0] if ":" in str(error) else "a function"
            raise SimplydataError(f"{LANGUAGES[key][1]} has no {function} that SymPy can write: SymPy "
                                  f"{LANGUAGES[key][0]} cannot write {_show(self._expr)}. Try another language, such "
                                  'as show_as_code("python") or show_as_code("text").') from None
        print(text)
        return text

    @friendly
    def show_as_tree(self, as_graphviz=False):
        """The parts of the formula as a tree, one part on each line; also gives the text back. formula.show_as_tree()

        formula = sdata.formula("x**2 + 1"), then formula.show_as_tree() prints Add: x**2 + 1, then its parts One: 1 and
        Pow: x**2, and their parts below them (SymPy's tree printer, print_tree, without the assumptions).
        as_graphviz=True writes the tree in the Graphviz dot language instead (SymPy dotprint), to draw with
        Graphviz. Nothing is written to a file. As SymPy print_tree.
        """
        from ._errors import SimplydataError
        from ._formula import _guarded, need_sympy

        need_sympy("formula.show_as_tree()")
        if not isinstance(as_graphviz, bool):
            raise SimplydataError("as_graphviz= is True or False.")
        if as_graphviz:
            from sympy.printing.dot import dotprint

            text = _guarded(dotprint, self._expr, what="SymPy dotprint")
        else:
            from sympy.printing.tree import tree

            text = _guarded(tree, self._expr, what="SymPy print_tree", assumptions=False).rstrip("\n")
        print(text)
        return text
