"""Areas, volumes and paths over time from a formula: sdata.find_area_under, find_volume_under, find_path_over_time.

Every number comes from SciPy (and SymPy for exactly=True):

* find_area_under: integrate.quad (QUADPACK, as R integrate()); test_method="gauss" is integrate.fixed_quad (5-point
  Gauss-Legendre); exactly=True: sympy.integrate;
* find_volume_under: integrate.dblquad (two letters), tplquad (three), nquad (more), the letters in the order of
  between= (the first is the outer one) and handed to SciPy in its own reversed order;
* find_path_over_time: integrate.solve_ivp (RK45 by default; LSODA, Radau, BDF, DOP853, RK23), with the relative and
  absolute tolerances of R deSolve (1e-6), t_eval from time_step= and a stopping event from stop_when=;
  exactly=True: sympy.dsolve;
* numbers phase, batch 4 (approved by Manish 2026-11-26): find_volume_under(exactly=True): sympy.integrate over each
  letter in turn; find_path_over_time(exactly=True) without at_start= gives the general solution (dsolve with its
  free constants C1, C2), and a second-order equation "d2x/dt2 = ..." is solved exactly (dsolve) or in numbers
  (solve_ivp, with dx/dt as a second changing value); find_sum_of_series: sympy.summation, with Sum.is_convergent
  and evalf when there is no closed form.

The formulas are read by the same safe reader as fit_formula and find_where_smallest (Python's ast; never run), so
the same text works everywhere, and a formula made with sdata.formula() is accepted too. Own code is glue only.
"""

from __future__ import annotations

import ast
import math
import re
import warnings

import numpy as np

from ._errors import SimplydataError, choice_error, friendly
from ._maths_formula import read_formula, split_equation
from ._time_limit import one_deadline

AREA_METHODS = {"quad": "SciPy integrate.quad (adaptive Gauss-Kronrod, QUADPACK), as R integrate()",
                "gauss": "SciPy integrate.fixed_quad (Gauss-Legendre with 5 points)",
                # families for 100 %, batch 15 (approved by Manish 2026-11-28): the other integrators of SciPy
                "tanh-sinh": "SciPy integrate.tanhsinh (tanh-sinh quadrature, double exponential), as R "
                             "pracma::quadinf()",
                "cubature": "SciPy integrate.cubature (adaptive Genz-Malik / Gauss-Kronrod cubature), as R "
                            "cubature::hcubature()",
                "quasi monte carlo": "SciPy integrate.qmc_quad (quasi-Monte Carlo: 8 scrambled Halton samples of "
                                     "1024 points, with_seed=1), as R cubature::vegas() for the idea",
                "romberg on even steps": "SciPy integrate.romb (Romberg's method on 1025 evenly spaced points), as R "
                                         "pracma::romberg()"}
AREA_SPELLINGS = {"adaptive": "quad", "quadpack": "quad", "fixed_quad": "gauss", "gauss-legendre": "gauss",
                  "gaussian": "gauss",
                  # families for 100 %, batch 15
                  "tanhsinh": "tanh-sinh", "tanh sinh": "tanh-sinh", "double exponential": "tanh-sinh",
                  "qmc": "quasi monte carlo", "qmc_quad": "quasi monte carlo", "quasi-monte carlo": "quasi monte carlo",
                  "quasi monte-carlo": "quasi monte carlo", "romb": "romberg on even steps"}
VOLUME_METHODS = ("quad", "cubature", "quasi monte carlo")  # families for 100 %, batch 15: find_volume_under
ROMBERG_POINTS = 2 ** 10 + 1  # integrate.romb needs 2**k + 1 evenly spaced points
QMC_SEED = 1
PATH_METHODS = {"RK45": "RK45 (Dormand-Prince, explicit Runge-Kutta 5(4))",
                "LSODA": "LSODA (switches between Adams and BDF when the problem turns stiff, as R deSolve's default)",
                "stiff": "Radau (implicit Runge-Kutta of order 5, for stiff problems)",
                "BDF": "BDF (backward differentiation, for stiff problems)",
                "DOP853": "DOP853 (explicit Runge-Kutta of order 8)",
                "RK23": "RK23 (Bogacki-Shampine, explicit Runge-Kutta 3(2))"}
PATH_SCIPY = {"RK45": "RK45", "LSODA": "LSODA", "stiff": "Radau", "BDF": "BDF", "DOP853": "DOP853", "RK23": "RK23"}
PATH_SPELLINGS = {"rk45": "RK45", "lsoda": "LSODA", "stiff": "stiff", "radau": "stiff", "bdf": "BDF",
                  "dop853": "DOP853", "rk23": "RK23", "ode45": "RK45", "ode23": "RK23", "ode15s": "BDF"}
RTOL = 1e-6  # as R deSolve::ode (rtol = 1e-6, atol = 1e-6)
ATOL = 1e-6
_DERIVATIVE = re.compile(r"^\s*d\s*([A-Za-z]\w*)\s*/\s*d\s*([A-Za-z]\w*)\s*$")
# "d2x/dt2" (also written d^2x/dt^2): the slope of the slope (numbers phase, batch 4)
_SECOND = re.compile(r"^\s*d\s*\^?\s*2\s*([A-Za-z]\w*)\s*/\s*d\s*([A-Za-z]\w*?)\s*\^?\s*2\s*$")
MAX_SUM_TERMS = 10_000  # a finite sum with no closed form is added term by term only up to this many terms
_INFINITY = {"infinity": math.inf, "inf": math.inf, "+infinity": math.inf, "-infinity": -math.inf,
             "-inf": -math.inf, "minus infinity": -math.inf}


def _show(x) -> str:
    x = float(x)
    if math.isinf(x):
        return "infinity" if x > 0 else "-infinity"
    return f"{x:.6g}"


def _text_of(formula, step: str) -> str:
    if hasattr(formula, "_formula_text"):
        return formula._formula_text()
    if not isinstance(formula, str):
        raise SimplydataError(f'{step}() needs a formula in quotes, for example '
                              f'sdata.{step}("exp(-x**2)", between=[0, "infinity"]).')
    return formula


def _end(value, step: str, name: str) -> float:
    """One end of a range: a number, "infinity" or "-infinity"."""
    if isinstance(value, str) and value.strip().lower() in _INFINITY:
        return _INFINITY[value.strip().lower()]
    if isinstance(value, bool) or not isinstance(value, (int, float, np.integer, np.floating)) or math.isnan(value):
        raise SimplydataError(f'{step}() needs between= numbers (or "infinity", "-infinity") for {name}; '
                              f"it got {value!r}.")
    return float(value)


def _span(pair, step: str, name: str, example: str) -> tuple[float, float]:
    if isinstance(pair, (str, bytes)) or not isinstance(pair, (list, tuple)) or len(pair) != 2:
        raise SimplydataError(f"{step}() needs between= two ends for {name}, the lowest and the highest.\n"
                              f"For example:  {example}")
    low, high = _end(pair[0], step, name), _end(pair[1], step, name)
    if not low < high:
        raise SimplydataError(f"between= for {name} must go from a lower value to a higher one; it was "
                              f"[{_show(low)}, {_show(high)}].")
    return low, high


def _quiet(call, *args, **kwargs):
    """Run a SciPy integrator; its warnings come back as notes."""
    from scipy.integrate import IntegrationWarning

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", IntegrationWarning)
        out = call(*args, **kwargs)
    notes = [str(w.message).strip().splitlines()[0] for w in caught if issubclass(w.category, IntegrationWarning)]
    return out, notes


# SciPy's own doubts about an integral (the first words of its warnings, and simplydata's two notes for tanhsinh and
# cubature), and what the first sentence says then. A note about roundoff alone is not a doubt about the whole number.
_NOT_REACHED = "it did not reach its tolerance"
_DOUBTS = (("The integral is probably divergent", "it may be infinite, or not settle on a number at all"),
           ("The algorithm does not converge", "its steps did not settle"),
           ("Extremely bad integrand behavior", "the formula jumps or shoots up too fast at some places"),
           ("The maximum number of subdivisions", "it ran out of steps before the error was small"),
           ("The maximum number of cycles", "it ran out of steps before the error was small"),
           ("tanh-sinh did not reach", _NOT_REACHED), ("cubature did not reach", _NOT_REACHED))
SMALL_ERROR = 1.49e-8  # the error SciPy quad allows itself (its epsabs)


def _say_area(what: str, value, said: str, notes, also: str = ""):
    """The first sentence of an area or volume. A doubt of SciPy is said in it, not only in the note below; the error
    SciPy states for an integral it calls divergent means nothing, so it is left out then."""
    doubt = next((words for start, words in _DOUBTS if any(note.startswith(start) for note in notes)), None)
    if doubt == _NOT_REACHED and float(said.split()[-1]) <= SMALL_ERROR:
        doubt = None  # an area of 0, such as sin(x) from 0 to 2*pi, never reaches a tolerance that is a part of itself
    if doubt:
        error = "" if doubt == _DOUBTS[0][1] else f" ({said.replace('error below', 'its estimate of the error:')})"
        print(f"{what}: {_show(value)}, but SciPy is not sure of this number: {doubt}{error}. exactly=True may give "
              "the exact answer, or say that there is none.")
    else:
        print(f"{what}: {_show(value)}{also or f' ({said})'}.")


def _say_notes(notes):
    """SciPy's notes, each one once: an integral inside another can give the same note a thousand times."""
    for note in dict.fromkeys(notes):
        times = notes.count(note)
        print(f"Note from SciPy{f' (given {times:,} times)' if times > 1 else ''}: {note}")


def _tree_of(text: str):
    try:
        return ast.parse(text.replace("^", "**").strip(), mode="eval")
    except SyntaxError:  # a formula with words Python cannot read: nothing more is said about it
        return ast.Constant(0)


def _own_numbers(text: str, known: dict, low: float, high: float) -> list:
    """The numbers written in a formula or given with known= that lie between low and high: a narrow peak or a switch
    is often at one of them (50 in exp(-10000*(x - 50)**2))."""
    found = {float(n.value) for n in ast.walk(_tree_of(text)) if type(n) is ast.Constant
             and type(n.value) in (int, float)} | {float(v) for v in known.values()}
    return sorted(v for v in found | {-v for v in found} if low < v < high)


CHECKED_PLACES = 10_001  # places where an area looks for a part of the curve that SciPy's points did not come near
_STEPS = {"heaviside", "sign", "floor", "ceil", "ceiling", "round", "abs"}


def _missed_part(read, name: str, low: float, high: float, seen: list, times: float):
    """Whether SciPy's points missed a part of the curve: (place, value) of the place checked whose value is farthest
    outside the values SciPy worked out, by more than times what all of these differ from each other; None if there is none.
    One lone value (sign(x)**2 at 0) or a curve that shoots up at a place (1/sqrt(abs(x))) is no such part: the
    formula must be as far outside a little beside it, too."""
    even = np.linspace(0, 1, CHECKED_PLACES)[1:-1]
    if math.isfinite(low) and math.isfinite(high):
        places = low + (high - low) * even
    else:  # as QUADPACK maps an endless range
        far = (1 - even) / even
        places = np.concatenate([low + far] if math.isfinite(low) else [high - far] if math.isfinite(high) else
                                [-far, far])
    places = np.concatenate([places, _own_numbers(read.text, read.known, low, high)])
    beside = np.full(places.shape, (high - low) * 1e-7) if math.isfinite(high - low) else \
        1e-7 * np.maximum(1.0, np.abs(places))

    def outside(xs):
        ys = np.asarray(read({name: xs}), dtype=float) * np.ones_like(xs)
        by = np.maximum(seen[0] - ys, ys - seen[1])
        return ys, np.where(np.isfinite(ys), by, -np.inf)

    least = max(times * (seen[1] - seen[0]), 1e-9 * max(abs(seen[0]), abs(seen[1])))
    try:
        ys, by = outside(places)
        if not np.any(by > least):
            return None
        far_out = np.flatnonzero(by > least)
        real = np.maximum(outside(places[far_out] - beside[far_out])[1], outside(places[far_out] + beside[far_out])[1])
        far_out = far_out[real > least]
    except (ArithmeticError, ValueError, TypeError):  # a formula that cannot take many places at once
        return None
    if not len(far_out):
        return None
    best = far_out[int(np.argmax(by[far_out]))]
    return float(places[best]), float(ys[best])


def _may_hide_a_peak(read) -> bool:
    """A formula that gave one and the same value everywhere: False when it is flat by its nature (a polynomial such
    as 0*x + 3, or steps such as floor(x)), True when a narrow peak could be hidden (exp(-10000*(x - 50)**2))."""
    if read.polynomial() is not None:
        return False
    calls = {n.func.id.lower() for n in ast.walk(_tree_of(read.text)) if isinstance(n, ast.Call)
             and isinstance(n.func, ast.Name)}
    return not calls or not calls <= _STEPS


def _area_of_readings(readings, x, test_method, between, exactly, known):
    """sdata.find_area_under(numbers, x=places) (missing-pieces names, item 10): SciPy integrate.trapezoid(y, x=x),
    or integrate.simpson(y, x=x) with test_method="simpson"."""
    from scipy import integrate

    from .numbers._base import to_array
    from .numbers.numbers_3 import reading_places

    if between is not None or exactly or known is not None:
        raise SimplydataError("find_area_under() of readings takes x= (their places) and test_method=; between=, "
                              "exactly= and known= are for a formula.")
    values = np.asarray(to_array(getattr(readings, "_values", readings), "the readings",
                                 "sdata.find_area_under(y, x=x)"), dtype=float).ravel()
    if values.size < 2 or np.isnan(values).any():
        raise SimplydataError("find_area_under() of readings needs at least 2 readings, none of them empty.")
    key = "trapezoid" if str(test_method).strip().lower() in ("quad", "trapezoid") else str(test_method).strip().lower()
    if key not in ("trapezoid", "simpson"):
        raise choice_error("find_area_under", "test_method", test_method, ["trapezoid", "simpson"])
    if x is None:
        places, where = np.arange(values.size, dtype=float), "1 apart (give x= for their places)"
    else:
        places, where = reading_places(x, values.size, "find_area_under"), "at the places in x="
    func = integrate.trapezoid if key == "trapezoid" else integrate.simpson
    value = float(func(values, x=places))
    print(f"The area under {values.size} readings {where}: {_show(value)}, by "
          + ("straight lines between the readings (SciPy integrate.trapezoid(y, x=x))." if key == "trapezoid" else
             "Simpson's rule (SciPy integrate.simpson(y, x=x))."))
    return value


@friendly(renamed={"method": "test_method"})
def find_area_under(formula=None, between=None, test_method="quad", exactly=False, known=None, x=None):
    """The area under a formula's curve between two values (the definite integral). sdata.find_area_under("x**2", between=[0, 3])

    sdata.find_area_under("exp(-x**2)", between=[0, "infinity"]) gives 0.886227 (half the square root of pi).
    The formula has one letter (known= fixes others, as in sdata.solve). The area below 0 counts as minus.
    test_method="quad" (the default: SciPy integrate.quad, adaptive, as R integrate()), "gauss" (fixed_quad,
    5 points; ends must be numbers), "tanh-sinh" (integrate.tanhsinh, good for ends where the curve shoots up),
    "cubature" (integrate.cubature), "quasi monte carlo" (integrate.qmc_quad, with an error estimate; ends must be
    numbers) or "romberg on even steps" (integrate.romb on 1025 points; ends must be numbers).
    exactly=True gives the exact answer from SymPy integrate (simplydata[exact]),
    as a formula. For a list of readings use numbers.turn_into_running_area().
    Readings instead of a formula give the whole area under them: x= the place of each reading, not evenly spaced
    (SciPy integrate.trapezoid(y, x=x); test_method="simpson" for integrate.simpson(y, x=x)):
      x = sdata.number_list([1, 3, 4]); sdata.find_area_under(x ** 2, x=x)
    formula= is the first thing in the brackets: the formula as text, or a list of readings with x=.
    """
    from scipy import integrate

    step = "find_area_under"
    example = 'sdata.find_area_under("x**2", between=[0, 3])'
    if formula is None:
        raise SimplydataError(f"find_area_under() needs a formula in quotes.\nFor example:  {example}")
    if not isinstance(formula, str) and (hasattr(formula, "_values") or isinstance(formula, (list, tuple, np.ndarray))):
        return _area_of_readings(formula, x, test_method, between, exactly, known)
    if x is not None:
        raise SimplydataError("x= gives the places of readings; a formula has its own letter, so give between=[low, "
                              f"high] instead.\nFor example:  {example}")
    if not isinstance(exactly, bool):
        raise SimplydataError("exactly= should be True or False.")
    text = _text_of(formula, step)
    read = read_formula(formula, known=known)
    if len(read.names) != 1:
        raise SimplydataError(f"find_area_under() needs a formula with one letter; {text} has {len(read.names)} "
                              f"({', '.join(read.names) or 'none'}). Fix the others with known={{...}}, or use "
                              "sdata.find_volume_under for two or more.")
    name = read.names[0]
    if between is None:
        raise SimplydataError(f"find_area_under() needs between=[low, high].\nFor example:  {example}")
    low, high = _span(between, step, name, example)
    from ._formula import check_range_fits

    check_range_fits(formula, name, low, high, step)
    if exactly:
        return _area_exactly(formula, text, name, low, high, known)
    key = AREA_SPELLINGS.get(str(test_method).strip().lower(), str(test_method).strip().lower())
    if key == "romberg":
        raise SimplydataError('test_method="romberg" is gone: SciPy removed integrate.romberg in version 1.15. Use '
                              'test_method="quad" (the default), "gauss", or "romberg on even steps" (Romberg\'s '
                              'method on 1025 evenly spaced points, SciPy integrate.romb).')
    if key not in AREA_METHODS:
        raise choice_error(step, "test_method", test_method, list(AREA_METHODS))

    seen = [math.inf, -math.inf, 0]  # the lowest and highest value SciPy worked out, and how many

    def watched(values):
        out = read(values)
        real = out[np.isfinite(out)]
        if real.size:
            seen[0], seen[1] = min(seen[0], float(real.min())), max(seen[1], float(real.max()))
        seen[2] += out.size
        return out

    def curve(x):
        return float(watched({name: x}))

    if key in ("tanh-sinh", "cubature", "quasi monte carlo", "romberg on even steps"):  # families for 100 %, batch 15
        value, said, notes = _other_integral(key, watched, [name], [(low, high)], step)
    elif key == "quad":
        try:
            (value, error), notes = _quiet(integrate.quad, curve, low, high)
        except (ZeroDivisionError, OverflowError):
            raise SimplydataError(
                f"{text} cannot be worked out at some {name} between {_show(low)} and {_show(high)} (such as a "
                f"division by 0), so the area there may not exist. Split the range at that point, for example "
                f"between=[{_show(low)}, 0] and between=[0, {_show(high)}], or check the formula.") from None
        said = f"error below {error:.2g}"
    else:
        if math.isinf(low) or math.isinf(high):
            raise SimplydataError('test_method="gauss" needs two numbers for between=; for "infinity" use '
                                  'test_method="quad".')

        def curve_many(xs):
            return np.asarray(watched({name: np.asarray(xs, dtype=float)}), dtype=float) * np.ones_like(xs)

        (value, _), notes = _quiet(integrate.fixed_quad, curve_many, low, high, n=5)
        said = "5 points; no error estimate"
    also = ""
    if seen[0] <= seen[1]:
        # a method on a few fixed places promises no error, so it is told only of a part it did not see at all
        missed = _missed_part(read, name, low, high, seen, 1e6 if "no error estimate" in said else 1)
        if missed:
            also = (f", but a narrow part of the curve was missed: at {name} = {missed[0]:.10g} the formula gives "
                    f"{_show(missed[1])}, and SciPy worked it out only at places where it is "
                    + (_show(seen[0]) if seen[0] == seen[1] else f"between {_show(seen[0])} and {_show(seen[1])}")
                    + f". Give a narrower between= around {name} = {missed[0]:.10g}, or exactly=True")
        elif seen[0] == seen[1] and seen[2] > 1 and _may_hide_a_peak(read):
            also = (f", if the curve has no narrow peak: the formula gave {_show(seen[0])} at every one of the "
                    f"{seen[2]:,} places SciPy worked out, and a narrow peak between them would be missed. If you "
                    "expect one, give a narrower between= around it, or exactly=True")
    _say_area(f"The area under {text} for {name} from {_show(low)} to {_show(high)}", value, said, notes, also)
    print(f"Method: {AREA_METHODS[key]}.")
    _say_notes(notes)
    return float(value)


def _other_integral(key, read, names, spans, step):
    """The area (one letter) or volume (several) by the integrators of families for 100 %, batch 15: (value, what
    the sentence says about the error, notes from SciPy). The formula is worked out on many points at once."""
    from scipy import integrate, stats

    finite = all(math.isfinite(lo) and math.isfinite(hi) for lo, hi in spans)
    if key in ("quasi monte carlo", "romberg on even steps") and not finite:
        raise SimplydataError(f'test_method="{key}" needs numbers for both ends of between=; for "infinity" use '
                              'test_method="quad", "tanh-sinh" or "cubature".')
    if key in ("tanh-sinh", "romberg on even steps") and len(names) > 1:
        raise SimplydataError(f'test_method="{key}" works for one letter (sdata.find_area_under); for a volume use '
                              f'test_method="quad", "cubature" or "quasi monte carlo".')

    def many(columns):  # columns: one array of places for each letter
        found = read(dict(zip(names, columns)))
        return np.asarray(found, dtype=float) * np.ones_like(np.asarray(columns[0], dtype=float))

    with np.errstate(all="ignore"):
        if key == "tanh-sinh":
            (low, high), = spans
            found, notes = _quiet(integrate.tanhsinh, lambda x: many([x]), low, high)
            if not found.success:
                notes = notes + ["tanh-sinh did not reach its tolerance; the answer may be rough"]
            return float(found.integral), f"error about {float(found.error):.2g}", notes
        if key == "cubature":
            found, notes = _quiet(integrate.cubature, lambda x: many([x[:, i] for i in range(len(names))]),
                                  [lo for lo, _ in spans], [hi for _, hi in spans])
            if found.status != "converged":
                notes = notes + ["cubature did not reach its tolerance; the answer may be rough"]
            return float(found.estimate), f"error about {float(found.error):.2g}", notes
        if key == "quasi monte carlo":
            engine = stats.qmc.Halton(len(names), rng=QMC_SEED)
            found, notes = _quiet(integrate.qmc_quad, lambda x: many(list(x)), [lo for lo, _ in spans],
                                  [hi for _, hi in spans], qrng=engine)
            return float(found.integral), f"standard error {float(found.standard_error):.2g}", notes
        (low, high), = spans
        xs = np.linspace(low, high, ROMBERG_POINTS)
        ys = many([xs])
        if not np.all(np.isfinite(ys)):
            raise SimplydataError(f"{step}() with test_method=\"romberg on even steps\" works the formula out at "
                                  f"{ROMBERG_POINTS} evenly spaced points, and it has no value at some of them (such "
                                  "as a division by 0 at an end). Use test_method=\"tanh-sinh\".")
        value = float(integrate.romb(ys, dx=(high - low) / (ROMBERG_POINTS - 1)))
        return value, f"{ROMBERG_POINTS} points; no error estimate", []


def _exact_end(sp, v):
    return sp.oo if v == math.inf else (-sp.oo if v == -math.inf else sp.nsimplify(v, rational=True))


def _exact_answer(sp, found, what: str):
    """Refuse an exact area or volume that does not settle on a number, or that SymPy could not work out."""
    if found in (sp.oo, -sp.oo):
        raise SimplydataError(f"{what} is {'infinite' if found == sp.oo else 'minus infinite'}: it does not settle "
                              "on a number (SymPy integrate).")
    if found is sp.nan or found.has(sp.nan) or found.has(sp.zoo):
        raise SimplydataError(f"{what} does not settle on a number (the integral does not converge; SymPy integrate "
                              "gives no value).")
    if found.has(sp.Integral):
        raise SimplydataError(f"SymPy found no exact answer for {what[0].lower() + what[1:]}; without exactly=True "
                              "simplydata gives it as a decimal.")


def _exact_values(sp, known) -> dict:
    """known= as exact numbers (exact_number: 0.3 is 3/10), the same rule as the typed numbers of a formula."""
    from ._formula import exact_number
    from ._maths_formula import _known_values

    return {k: exact_number(sp, v) for k, v in _known_values(known).items()}


def _exact_expr(sp, formula, text, what: str, known):
    """The SymPy expression of a formula for the exact words, with the known= values put in: a formula made with
    sdata.formula() as it is (its letters keep what letters_are= said, and a Piecewise keeps its conditions), text
    read by the formula reader."""
    from ._formula import _guarded, parse

    values = _exact_values(sp, known)
    if hasattr(formula, "_expr"):
        expr = formula._expr
        named = {str(s): s for s in expr.free_symbols}
        swaps = {named[k]: v for k, v in values.items() if k in named}
        if swaps:
            expr = _guarded(expr.subs, swaps, what="SymPy subs")
    else:
        expr = parse(text, what, values)
    return _exact_floats(sp, expr)


def _exact_floats(sp, expr):
    """Typed decimals of a formula (0.3) as the exact numbers they stand for (3/10), as known= values are."""
    from ._formula import exact_number

    floats = expr.atoms(sp.Float)
    return expr.xreplace({f: exact_number(sp, float(f)) for f in floats}) if floats else expr


def _about(sp, found) -> str:
    """" (about 1.234)" for an exact real number, worked out under the time limit; "" otherwise."""
    from ._formula import EXACTLY_HINT, about_words, float_of

    if found.free_symbols or not found.is_real:
        return ""
    return about_words(found, float_of(found, 'SymPy N', EXACTLY_HINT))


def _area_exactly(formula, text, name, low, high, known):
    from ._formula import EXACTLY_HINT, Formula, _guarded, _show as said, need_sympy

    sp = need_sympy("find_area_under(exactly=True)")
    expr = _exact_expr(sp, formula, text, "find_area_under()", known)
    x = next((s for s in expr.free_symbols if str(s) == name), sp.Symbol(name))
    found = _guarded(sp.integrate, expr, (x, _exact_end(sp, low), _exact_end(sp, high)), what="SymPy integrate",
                     hint=EXACTLY_HINT)
    _exact_answer(sp, found, f"The area under {text} for {name} from {_show(low)} to {_show(high)}")
    print(f"The area under {text} for {name} from {_show(low)} to {_show(high)}: {said(found)}{_about(sp, found)}.")
    print("Method: SymPy integrate, exact.")
    return Formula(found)


@friendly(renamed={"method": "test_method"})
def find_volume_under(formula=None, between=None, known=None, exactly=False, test_method="quad"):
    """The volume under a formula of two or more letters, over a range of each (a double or triple integral).

    sdata.find_volume_under("x * y", between={"x": [0, 1], "y": [0, 2]}) gives 1
    between= gives a range for each letter; the first letter is the outer one. Two letters: SciPy
    integrate.dblquad; three: tplquad; more: nquad (the total under the surface). Ends can be "infinity".
    exactly=True gives the exact answer from SymPy integrate (one letter after the other, the last letter of
    between= first), as a formula (simplydata[exact]). test_method="cubature" (SciPy integrate.cubature, all letters
    at once, as R cubature::hcubature()) or "quasi monte carlo" (integrate.qmc_quad, with_seed=1; ends must be
    numbers) instead of the letter-in-letter "quad" (the default).
    formula= is the first thing in the brackets: the formula as text. known= fixes other letters: known={"a": 2}.
    """
    from scipy import integrate

    step = "find_volume_under"
    example = 'sdata.find_volume_under("x * y", between={"x": [0, 1], "y": [0, 2]})'
    if formula is None:
        raise SimplydataError(f"find_volume_under() needs a formula in quotes.\nFor example:  {example}")
    if not isinstance(exactly, bool):
        raise SimplydataError("exactly= should be True or False.")
    text = _text_of(formula, step)
    read = read_formula(formula, known=known)
    if len(read.names) < 2:
        raise SimplydataError(f"find_volume_under() needs a formula with two or more letters; {text} has "
                              f"{len(read.names)}. For one letter use sdata.find_area_under.")
    if not isinstance(between, dict):
        raise SimplydataError(f"find_volume_under() needs between= with a range for each letter "
                              f"({', '.join(read.names)}).\nFor example:  {example}")
    missing = [n for n in read.names if n not in between]
    extra = [n for n in between if n not in read.names]
    if missing or extra:
        raise SimplydataError(f"between= needs a range for each letter of {text} ({', '.join(read.names)}) and no "
                              f"other; {'missing: ' + ', '.join(missing) if missing else 'not in the formula: ' + ', '.join(map(str, extra))}."
                              f"\nFor example:  {example}")
    order = list(between)
    spans = [_span(between[n], step, n, example) for n in order]
    from ._formula import check_range_fits

    for n, (lo, hi) in zip(order, spans):
        check_range_fits(formula, n, lo, hi, step)
    ranges = ", ".join(f"{n} from {_show(lo)} to {_show(hi)}" for n, (lo, hi) in zip(order, spans))
    key = AREA_SPELLINGS.get(str(test_method).strip().lower(), str(test_method).strip().lower())
    if key not in VOLUME_METHODS:
        raise choice_error(step, "test_method", test_method, list(VOLUME_METHODS))
    if exactly:
        if key != "quad":
            raise SimplydataError("exactly=True finds the exact volume with SymPy, so it takes no test_method=.")
        return _volume_exactly(formula, text, order, spans, ranges, known)
    if key != "quad":  # families for 100 %, batch 15
        value, said, notes = _other_integral(key, read, order, spans, step)
        _say_area(f"The volume under {text} for {ranges}", value, said, notes)
        print(f"Method: {AREA_METHODS[key]}, over every letter at once.")
        _say_notes(notes)
        return float(value)

    def value_at(*inner_first):
        values = dict(zip(reversed(order), inner_first))  # SciPy gives the innermost letter first
        return float(read(values))

    if len(order) == 2:
        (a, b), (c, d) = spans
        (value, error), notes = _quiet(integrate.dblquad, value_at, a, b, c, d)
        how = "SciPy integrate.dblquad (QUADPACK, one letter inside the other)"
    elif len(order) == 3:
        (a, b), (c, d), (e, f) = spans
        (value, error), notes = _quiet(integrate.tplquad, value_at, a, b, c, d, e, f)
        how = "SciPy integrate.tplquad (QUADPACK, one letter inside the other)"
    else:
        (value, error), notes = _quiet(integrate.nquad, value_at, list(reversed(spans)))
        how = f"SciPy integrate.nquad over {len(order)} letters (the total under the surface)"
    _say_area(f"The volume under {text} for {ranges}", value, f"error below {error:.2g}", notes)
    print(f"Method: {how}; {order[0]} is the outer letter.")
    _say_notes(notes)
    return float(value)


def _volume_exactly(formula, text, order, spans, ranges, known):
    from ._formula import EXACTLY_HINT, Formula, _guarded, _show as said, need_sympy

    sp = need_sympy("find_volume_under(exactly=True)")
    expr = _exact_expr(sp, formula, text, "find_volume_under()", known)
    # a letter SymPy cancelled while reading (x*y/y is x) is still integrated over: it multiplies by its range
    symbols = {n: next((s for s in expr.free_symbols if str(s) == n), sp.Symbol(n)) for n in order}
    # SymPy integrates over the first range it is given first: the inner letter (the last of between=) goes first
    limits = [(symbols[n], _exact_end(sp, lo), _exact_end(sp, hi)) for n, (lo, hi) in reversed(list(zip(order,
                                                                                                         spans)))]
    found = _guarded(sp.integrate, expr, *limits, what="SymPy integrate", hint=EXACTLY_HINT)
    _exact_answer(sp, found, f"The volume under {text} for {ranges}")
    print(f"The volume under {text} for {ranges}: {said(found)}{_about(sp, found)}.")
    print(f"Method: SymPy integrate, exact; {order[-1]} first (the inner letter), {order[0]} last.")
    return Formula(found)


# ---------------------------------------------------------------- paths over time
def _velocity_letter(name: str, time: str) -> str:
    """The letter that stands for dx/dt inside a second-order equation."""
    return f"d{name}_d{time}"


def _written_as_two(texts) -> str:
    """The equations of a list with each second-order one written as two, in the reader's own letters: the message of
    a list that holds a second-order equation shows it."""
    words = set(re.findall(r"[A-Za-z_]\w*", " ".join(texts)))
    speeds = {}
    for text in texts:
        found = _SECOND.match(split_equation(text)[0])
        if found:
            speed = f"v{found.group(1)}"
            while speed in words:
                speed += "v"
            words.add(speed)
            speeds[found.group(1)] = (speed, found.group(2))
    out = []
    for text in texts:
        left, sign, right = split_equation(text)
        for name, (speed, time) in speeds.items():
            right = re.sub(rf"\bd\s*{re.escape(name)}\s*/\s*d\s*{re.escape(time)}\b", speed, right)
        found = _SECOND.match(left)
        if found:
            name, time = found.groups()
            out.append(f"d{name}/d{time} = {speeds[name][0]}")
            left = f"d{speeds[name][0]}/d{time}"
        out.append(f"{left} {sign} {right}")
    letters = [speed for speed, _ in speeds.values()]
    return ("[" + ", ".join(f'"{e}"' for e in out) + f"]. {' and '.join(letters)} then change"
            f"{'s' if len(letters) == 1 else ''} too, so give {'it' if len(letters) == 1 else 'them'} a value as well.")


def _slopes_along_another_letter(right: str, time: str) -> list:
    """The slopes in the text of a right side that are not over time, such as d2u/dx2 or du/dx."""
    return [f"{top}/{below}" for top, below, letter in
            re.findall(r"\b(d\s*\^?\s*\d?\s*[A-Za-z]\w*)\s*/\s*(d\s*([A-Za-z][A-Za-z_]*)(?:\s*\^?\s*\d)?)\b", right)
            if letter != time]


def _read_changes(equations, known, example, other_letters_allowed=False):
    """(texts, names, letters, rights, formulas, time, order): names are what the table shows (x, dx/dt), letters
    what the formulas use (x, dx_dt); order is 2 for one equation "d2x/dt2 = ...", else 1."""
    if isinstance(equations, str):
        texts = [equations]
    elif isinstance(equations, (list, tuple)) and equations and all(isinstance(e, str) for e in equations):
        texts = list(equations)
    else:
        raise SimplydataError(f"find_path_over_time() needs an equation such as \"dN/dt = r * N\" in quotes, or a "
                              f"list of them.\nFor example:  {example}")
    names, rights, time, order = [], [], None, 1
    for text in texts:
        left, sign, right = split_equation(text)
        found = _DERIVATIVE.match(left)
        second = _SECOND.match(left) if not found else None
        if sign != "=" or not (found or second):
            raise SimplydataError(f'"{text}" should say how fast something changes, such as "dN/dt = r * N": the '
                                  f"left side is d, a letter, /d and the time letter (or d2x/dt2 for the slope of "
                                  f"the slope).\nFor example:  {example}")
        name, letter = (found or second).groups()
        if second:
            if len(texts) != 1:
                raise SimplydataError("A second-order equation (d2x/dt2 = ...) works on its own, not in a list with "
                                      "others. In a list, write it as two equations, with a letter of its own for "
                                      f"the slope: {_written_as_two(texts)}")
            order = 2
        if time is not None and letter != time:
            raise SimplydataError(f"Every equation needs the same time letter; one uses d{time} and one d{letter}.")
        if name == letter:
            raise SimplydataError(f'"{text}": what changes and the time letter cannot be the same letter.')
        if name in names:
            raise SimplydataError(f"{name} has two equations; give one for each letter that changes.")
        time = letter
        names.append(name)
        rights.append(right)
    letters = list(names)
    if order == 2:
        name = names[0]
        speed = _velocity_letter(name, time)
        if re.search(rf"\b{re.escape(speed)}\b", rights[0]):
            raise SimplydataError(f"{speed} is the name simplydata gives to d{name}/d{time}; use another letter.")
        # d x / d t on the right is the speed: written as one letter before the safe reader reads the text
        rights = [speed, re.sub(rf"\bd\s*{re.escape(name)}\s*/\s*d\s*{re.escape(time)}\b", speed, rights[0])]
        names = [name, f"d{name}/d{time}"]
        letters = [name, speed]
    formulas = [read_formula(r, known=known) for r in rights]
    allowed = set(letters) | {time}
    for text, f in zip(texts * len(formulas), formulas):
        other = [n for n in f.names if n not in allowed]
        if other and not other_letters_allowed:  # exactly=True keeps them as letters
            slopes = _slopes_along_another_letter(text.partition("=")[2], time)
            if slopes:
                raise SimplydataError(f"{text} has a slope along another letter than {time} ({', '.join(slopes)}): "
                                      "that is a partial differential equation, and this word does not solve it. It "
                                      f"follows values that change with {time} alone.")
            raise SimplydataError(f"{text} uses {', '.join(other)}, which {'is' if len(other) == 1 else 'are'} not "
                                  f"changing and has no value. Give {'it' if len(other) == 1 else 'them'} with "
                                  f"known=, for example known={{{', '.join(repr(n) + ': 0.3' for n in other)}}}.")
    return texts, names, letters, rights, formulas, time, order


@friendly(renamed={"method": "test_method"})
def find_path_over_time(equations=None, at_start=None, between=None, known=None, time_step=None, stop_when=None,
                        test_method="RK45", exactly=False):
    """The values over time from how fast they change (an ordinary differential equation). sdata.find_path_over_time("dN/dt = r * N * (1 - N / K)", at_start={"N": 10}, between=[0, 50], known={"r": 0.3, "K": 1000}, time_step=0.5)

    Gives back a table: time, then each value that changes. Write each equation as "dN/dt = ..."; several
    equations in a list change together (predator and prey). at_start= gives each value at the first time,
    between= the first and last time, known= the fixed values, time_step= the times in the table (else the
    solver's own steps). stop_when="N >= 900" stops when that comes true. SciPy integrate.solve_ivp,
    test_method="RK45" (the default), "LSODA", "stiff" (Radau), "BDF", "DOP853" or "RK23", with the tolerances
    of R deSolve (1e-6). One second-order equation, "d2x/dt2 = -k*x - c*dx/dt", needs at_start={"x": 1,
    "dx/dt": 0}; the table then has dx/dt too. exactly=True gives the formula from SymPy dsolve (one equation;
    simplydata[exact]); without at_start= it gives the general formula, with free constants C1 (and C2).
    equations= is the first thing in the brackets: one equation as text, or a list of them.
    """
    from scipy import integrate

    step = "find_path_over_time"
    example = ('sdata.find_path_over_time("dN/dt = r * N * (1 - N / K)", at_start={"N": 10}, between=[0, 50], '
               'known={"r": 0.3, "K": 1000}, time_step=0.5)')
    if not isinstance(exactly, bool):
        raise SimplydataError("exactly= should be True or False.")
    texts, names, letters, rights, formulas, time, order = _read_changes(equations, known, example,
                                                                         other_letters_allowed=exactly)
    if exactly and at_start is None:
        t0 = _span(between, step, time, example)[0] if between is not None else 0.0
        return _path_exactly(texts, names, letters, rights, time, None, t0, known, order)
    if not isinstance(at_start, dict):
        raise SimplydataError(f"find_path_over_time() needs at_start= with the first value of "
                              f"{', '.join(names)}.\nFor example:  {example}"
                              + ("\n(With exactly=True and no at_start=, SymPy gives the general formula.)"
                                 if not exactly else ""))
    missing = [n for n in names if n not in at_start]
    extra = [n for n in at_start if n not in names]
    if missing or extra:
        raise SimplydataError(f"at_start= needs a value for {', '.join(names)} and nothing else"
                              + (f"; missing: {', '.join(missing)}" if missing else
                                 f"; {', '.join(map(str, extra))} does not change") + f".\nFor example:  {example}")
    for n in names:
        v = at_start[n]
        if isinstance(v, bool) or not isinstance(v, (int, float, np.integer, np.floating)) or not math.isfinite(v):
            raise SimplydataError(f"at_start= needs a number for {n}; it got {v!r}.")
    if exactly:
        t0 = _span(between, step, time, example)[0] if between is not None else 0.0
        if math.isinf(t0):
            raise SimplydataError("between= needs two numbers for the times (not infinity).")
        return _path_exactly(texts, names, letters, rights, time, at_start, t0, known, order)
    if between is None:
        raise SimplydataError(f"find_path_over_time() needs between=[first time, last time].\nFor example:  {example}")
    t0, t1 = _span(between, step, time, example)
    if math.isinf(t0) or math.isinf(t1):
        raise SimplydataError("between= needs two numbers for the times (not infinity).")
    key = PATH_SPELLINGS.get(str(test_method).strip().lower())
    if key is None:
        raise choice_error(step, "test_method", test_method, list(PATH_METHODS))
    times = None
    if time_step is not None:
        if isinstance(time_step, bool) or not isinstance(time_step, (int, float, np.integer, np.floating)) or \
                not time_step > 0:
            raise SimplydataError("time_step= needs a number above 0, such as time_step=0.5.")
        steps = (t1 - t0) / time_step
        if abs(steps - round(steps)) <= 1e-9 * max(1.0, steps):
            # the step fits the span: evenly spaced times that end exactly at the last time (never past it)
            times = np.linspace(t0, t1, int(round(steps)) + 1)
        else:
            times = t0 + time_step * np.arange(int(math.floor(steps)) + 1)
            times = times[times <= t1]
            print(f"Note: time_step={_show(time_step)} does not fit {_show(t0)} to {_show(t1)} a whole number of "
                  f"times, so the last time in the table is {_show(times[-1])}.")

    def change(t, y):
        values = dict(zip(letters, y))
        values[time] = t
        return [float(f({k: values[k] for k in f.names})) for f in formulas]

    events, stop_text = None, None
    start = [float(at_start[n]) for n in names]
    if stop_when is not None:
        rule_text = stop_when
        if order == 2 and isinstance(stop_when, str):  # dx/dt in the rule is the speed, as on the right side
            rule_text = re.sub(rf"\bd\s*{re.escape(names[0])}\s*/\s*d\s*{re.escape(time)}\b", letters[1],
                               stop_when)
        events, stop_text, holds = _stop_event(rule_text, letters, time, known)
        stop_text = stop_when.strip() if isinstance(stop_when, str) else stop_text
        if holds(t0, start):
            import pandas as pd

            from .table import Table

            print(f"{stop_text} is already true at the start ({time} = {_show(t0)}, "
                  + ", ".join(f"{n} = {_show(at_start[n])}" for n in names) + "), so the path stops there at once.")
            return Table(pd.DataFrame({"time": [t0], **{n: [float(at_start[n])] for n in names}}))
    steps = []

    def each_step(t, y):  # SciPy shows an event every step it keeps; this one only remembers them and never happens
        steps.append((float(t), np.array(y, dtype=float)))
        return 1.0

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        found = integrate.solve_ivp(change, (t0, t1), start, method=PATH_SCIPY[key], t_eval=times,
                                    events=[*(events or []), each_step],
                                    rtol=RTOL, atol=ATOL)
    if found.status < 0:
        raise SimplydataError(_why_it_stopped(names, start, steps, time, found.message, key))
    import pandas as pd

    from .table import Table

    data = {"time": found.t}
    for i, n in enumerate(names):
        data[n] = found.y[i]
    print(f"{'; '.join(texts)}: from {time} = {_show(t0)} to {_show(t1)}, starting at "
          + ", ".join(f"{n} = {_show(at_start[n])}" for n in names) + f"; {len(found.t)} times in the table"
          + (f" (every {_show(time_step)})" if time_step is not None else " (the solver's own steps; time_step= "
                                                                          "gives even ones)") + ".")
    part, how_many = _part_stepped_over(rights, time, known, steps)
    if part:
        a, b = (f"{t:.10g}" for t in part)
        print(f"Note: the formula switches at {time} = {a} and at {time} = {b}, and the solver crossed the part "
              f"between them in one step, so what happens there may be missing from the table"
              + (f" (the same holds for {how_many - 1} more such part{'s' if how_many > 2 else ''})" if how_many > 1
                 else "") + f". Give one call for each piece, between=[{_show(t0)}, {a}], between=[{a}, {b}] and "
              f"between=[{b}, {_show(t1)}], and start each one (at_start=) from the last row of the one before.")
    if order == 2:
        print(f"The second-order equation was solved as two first-order ones, with the speed {names[1]} as a "
              "second changing value (it is in the table too).")
    if stop_text is not None:
        hit = found.t_events[0]
        if len(hit):
            print(f"Stopped when {stop_text}: at {time} = {_show(hit[0])}."
                  + (f" That moment is not in the table, whose last row is {time} = {_show(found.t[-1])}; without "
                     "time_step= the last row is that moment." if times is not None and len(found.t)
                     and found.t[-1] != hit[0] else ""))
        else:
            print(f"{stop_text} never came true before {time} = {_show(t1)}.")
    print(f"Method: SciPy integrate.solve_ivp, {PATH_METHODS[key]}, relative and absolute tolerance {RTOL:g} "
          "(as R deSolve::ode).")
    return Table(pd.DataFrame(data))


def _switches(text: str, time: str, known, low: float, high: float) -> set:
    """The times between low and high where a Heaviside() or sign() of the time alone switches, found as
    sdata.solve finds the solutions of one equation."""
    from .finding import _solve_one_range

    out, beside = set(), (high - low) * 1e-9
    for node in ast.walk(_tree_of(text)):
        if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.args
                and node.func.id.lower() in ("heaviside", "sign")):
            continue
        inside = ast.unparse(node.args[0])
        try:
            read = read_formula(inside, known=known)
        except SimplydataError:
            continue
        if read.names != [time]:  # a switch that depends on a changing value has no time of its own
            continue
        ends = [low, *_own_numbers(inside, read.known, low, high), high]
        for a, b in zip(ends, ends[1:]):
            found = _solve_one_range(inside, time, lambda t: float(read({time: t})), a, b, "brent")[0]
            # a switch is where the sign changes: not a stretch that stays at 0 (floor(t) - 2), nor a touch ((t - 3)**2)
            out.update(t for t in found if low < t < high
                       and np.sign(float(read({time: t - beside}))) != np.sign(float(read({time: t + beside}))))
    return out


def _part_stepped_over(rights, time, known, steps):
    """The first part of the path between two switches of the equations that the solver crossed in one step, as (from,
    to), and how many there are; (None, 0) if there is none. A step that shows its solver a jump is made smaller by it,
    so such a part was not seen, or seen only by a step that was then thrown away."""
    times = np.array([t for t, _ in steps])
    switches = sorted(set().union(*(_switches(r, time, known, times[0], times[-1]) for r in rights)))
    parts = []
    for low, high in zip(switches, switches[1:]):
        k = int(np.searchsorted(times, low, side="right")) - 1
        if k + 1 < len(times) and times[k + 1] >= high and (times[k], times[k + 1]) != (low, high):
            parts.append((low, high))
    return (parts[0] if parts else None), len(parts)


def _why_it_stopped(names, start, steps, time, message, key) -> str:
    """The message of a solver that stopped early. A value that shot up is not a tank that is empty, and "stiff" is no
    advice for a path that was solved with it."""
    t, last = steps[-1]
    text = f"The solver stopped early at {time} = {t:.6g}: {message} "
    grown = [i for i in range(len(names)) if not abs(last[i]) <= 1e6 * max(1.0, abs(start[i]))]
    if grown:
        i = grown[0]
        limit = 1000 * 10.0 ** math.ceil(math.log10(max(1.0, abs(start[i]))))
        rule = f"{names[i]} >= {limit:g}" if last[i] > 0 else f"{names[i]} <= {-limit:g}"
        how = "shoots up" if last[i] > 0 else "falls without end"
        return text + (f"{names[i]} {how} there (it was {last[i]:.3g} at the last step), so the path may not go "
                       f"on beyond that {time}. Stop before it: stop_when=\"{rule}\", or a shorter between=.")
    return text + ("If a quantity runs out there (a tank that is empty), stop a little above 0: "
                   f"stop_when=\"{names[0]} <= 0.001\". Or try "
                   + ("" if key == "stiff" else "test_method=\"stiff\", or ") + "a shorter between=.")


def _stop_event(stop_when, names, time, known):
    if not isinstance(stop_when, str):
        raise SimplydataError('stop_when= needs a rule in quotes, such as stop_when="N >= 900".')
    left, sign, right = split_equation(stop_when)
    rule = read_formula(f"({left}) - ({right})", known=known)
    other = [n for n in rule.names if n not in names and n != time]
    if other:
        raise SimplydataError(f"stop_when= uses {', '.join(other)}, which is not a changing value or the time.")

    def event(t, y):
        values = dict(zip(names, y))
        values[time] = t
        return float(rule({k: values[k] for k in rule.names}))

    event.terminal = True
    # >= and > come true when the difference rises through 0, <= and < when it falls through 0, = either way
    event.direction = {">=": 1, ">": 1, "<=": -1, "<": -1, "=": 0}[sign]

    def holds(t, y):
        gap = event(t, y)
        return {">=": gap >= 0, ">": gap > 0, "<=": gap <= 0, "<": gap < 0, "=": gap == 0}[sign]

    return [event], stop_when.strip(), holds


@one_deadline
def _path_exactly(texts, names, letters, rights, time, at_start, t0, known, order=1):
    from ._formula import EXACTLY_HINT, Formula, _guarded, exact_number, need_sympy, parse

    sp = need_sympy("find_path_over_time(exactly=True)")
    if len(texts) != 1:
        raise SimplydataError("exactly=True works with one equation; for several, leave it out and simplydata "
                              "finds the path in numbers.")
    values = _exact_values(sp, known)
    t = sp.Symbol(time)
    name = names[0]
    y = sp.Function(name)
    swaps = {sp.Symbol(name): y(t)}
    if order == 2:
        swaps[sp.Symbol(letters[1])] = y(t).diff(t)
    rhs = _exact_floats(sp, parse(rights[-1], "find_path_over_time()", values)).subs(swaps)
    start_time = exact_number(sp, t0)
    ics = None
    if at_start is not None:
        ics = {y(start_time): exact_number(sp, at_start[name])}
        if order == 2:
            ics[y(t).diff(t).subs(t, start_time)] = exact_number(sp, at_start[names[1]])
    equation = sp.Eq(y(t).diff(t, order), rhs)
    try:
        solved = _guarded(sp.dsolve, equation, y(t), ics=ics, what="SymPy dsolve", hint=EXACTLY_HINT)
    except (NotImplementedError, ValueError) as error:
        raise SimplydataError(f"SymPy found no formula for {texts[0]} ({error}). Leave out exactly=True for the "
                              "path in numbers.") from None
    if isinstance(solved, list):
        where = f"that starts at {name} = {at_start[name]}" if at_start is not None else "for it"
        raise SimplydataError(f"{texts[0]} has more than one formula {where}; leave out exactly=True for the path in "
                              "numbers.")
    if solved.lhs != y(t) or solved.rhs.has(y(t)):
        raise SimplydataError(f"SymPy dsolve gave the answer to {texts[0]} only as an equation, not solved for {name}: "
                              f"{solved.lhs} = {solved.rhs}. A formula for {name} may still exist; simplydata does not "
                              "work it out. Leave out exactly=True for the path in numbers.")
    answer = _guarded(sp.simplify, solved.rhs, what="SymPy simplify", hint=EXACTLY_HINT)
    if at_start is None:
        constants = sorted((str(s) for s in answer.free_symbols if str(s).startswith("C") and str(s)[1:].isdigit()))
        print(f"{texts[0]}: {name} = {answer}   (SymPy dsolve, the general formula)")
        if constants:
            print(f"{' and '.join(constants)} {'is a constant' if len(constants) == 1 else 'are constants'} that any "
                  f"number fits; at_start= fixes {'it' if len(constants) == 1 else 'them'}.")
        return Formula(answer)
    starts = ", ".join(f"{n} = {exact_number(sp, at_start[n])}" for n in names)
    print(f"{texts[0]} with {starts} at {time} = {_show(t0)}: {name} = {answer}   (SymPy dsolve)")
    return Formula(answer)


# ---------------------------------------------------------------- sums of series (numbers phase, batch 4)
SUM_HINT = ("For the decimal of a finite sum, put the terms in numbers and add them: sdata.number_list(...) then "
            "find_total(). For the formula of the sum up to a letter, use between=[1, \"n\"].")
MAX_SUM_DIGITS = 100_000  # a finite sum whose terms have more digits than this is refused before SymPy adds them


def _sum_end(sp, value, own: dict, example: str):
    """One end of a sum: a whole number, "infinity" / "-infinity", or a letter (a sum up to n). A letter that is
    also a letter of the formula is that same letter (the formula's own SymPy Symbol)."""
    from ._formula import INFINITY, MINUS_INFINITY, parse

    words = f'between= takes whole numbers, "infinity" or a letter such as "n" for the ends'
    if isinstance(value, str):
        key = value.strip().lower()
        if key in INFINITY:
            return sp.oo
        if key in MINUS_INFINITY:
            return -sp.oo
        end = parse(value, "find_sum_of_series()")
        if not isinstance(end, sp.Symbol):
            raise SimplydataError(f'{words}; it got "{value}".\nFor example:  {example}')
        return own.get(str(end), sp.Symbol(str(end), integer=True))
    if isinstance(value, (int, float, np.integer, np.floating)) and not isinstance(value, bool) and \
            math.isinf(float(value)):
        return sp.oo if value > 0 else -sp.oo
    if isinstance(value, bool) or not isinstance(value, (int, float, np.integer, np.floating)) or \
            not math.isfinite(float(value)) or float(value) != int(value):
        raise SimplydataError(f"{words}; it got {value!r}.\nFor example:  {example}")
    return sp.Integer(int(value))


SURE_DIGITS_SHOWN = 10  # a sum without an exact formula is printed with at most this many sure digits
TERMS_ONE_BY_ONE = (1_000, 10_000)  # terms added one by one before the rest is bounded (more when too few digits)


def _sign_is(sp, expr, sign: str):
    """Whether SymPy's assumptions show expr is <= 0 ("falls") or >= 0 ("bends up"), for every t >= 0 in it: True,
    or None when SymPy cannot show it. expr is written as one fraction (SymPy together, factor_terms) and, if that
    is not enough, with its top and bottom multiplied out (SymPy expand); every step under the time limit."""
    from ._formula import _guarded

    together = _guarded(sp.factor_terms, _guarded(sp.together, expr, what="SymPy together", hint=SUM_HINT),
                        what="SymPy factor_terms", hint=SUM_HINT)
    for form in (together, None):
        if form is None:
            top, bottom = sp.fraction(together)
            top = _guarded(sp.expand, top, what="SymPy expand", hint=SUM_HINT)
            bottom = _guarded(sp.expand, bottom, what="SymPy expand", hint=SUM_HINT)
            form = top / bottom
        if (form.is_nonpositive if sign == "falls" else form.is_nonnegative):
            return True
    return None


def _tail_integral(sp, f, x, start):
    """The integral of f from start to infinity as a 40-digit decimal: SymPy evalf of the Integral (numerical, with
    SymPy's own accuracy check), or SymPy integrate when the numerical one does not reach 30 digits."""
    from ._formula import _guarded

    found = _guarded(sp.Integral(f, (x, start, sp.oo)).evalf, 40, what="SymPy evalf", hint=SUM_HINT)
    if found.is_Float and found._prec >= 100:
        return found
    exact = _guarded(sp.integrate, f, (x, start, sp.oo), what="SymPy integrate", hint=SUM_HINT)
    if exact.has(sp.Integral) or not exact.is_number:
        return None
    found = _guarded(sp.N, exact, 40, what="SymPy N", hint=SUM_HINT)
    return found if found.is_Float and found._prec >= 100 else None


def _sum_between(sp, term, k, start, count: int, said: str):
    """Lower and upper bounds (40-digit decimals) of term summed from k = start to infinity: the first count terms
    added by SymPy evalf, the rest bounded by the integral test with SymPy's integrals. Needs terms that SymPy shows
    keep falling after them (f' <= 0; terms that keep rising, to 0, are bounded as minus their sum); when they also
    bend upwards (f'' >= 0), the closer bounds of the trapezoid and
    midpoint rules hold:
        integral from last to infinity - f(last)/2  <=  rest  <=  integral from last + 1/2 to infinity
    otherwise
        integral from last + 1 to infinity  <=  rest  <=  integral from last to infinity."""
    from ._formula import _guarded, _show

    last = start + count - 1
    x = sp.Dummy("x", real=True)
    t = sp.Dummy("t", nonnegative=True)
    f = term.subs(k, x)
    slope = sp.diff(f, x)
    if not _sign_is(sp, slope.subs(x, last + t), "falls"):
        if _sign_is(sp, -slope.subs(x, last + t), "falls"):  # terms that rise to 0 (-1/k**2): bound minus them
            low, high, bends_up = _sum_between(sp, -term, k, start, count, said)
            return -high, -low, bends_up
        raise SimplydataError(f"{said}: SymPy found no exact formula, and simplydata gives the decimal of such a sum "
                              "only when SymPy can show that its terms keep falling, so that the integral test bounds "
                              f"the error; SymPy cannot show that here.\n{SUM_HINT}")
    from ._formula_gaps import without_gap_numbers

    places = np.arange(int(start), int(start) + count)  # evalf would add 1/(k - 5)**2 at 5 as 1e287
    gaps = places[~np.isfinite(without_gap_numbers(sp, term, [k], [places], np.zeros(count)))]
    if len(gaps):
        raise SimplydataError(f"{said}: the term {_show(term)} has no value among the ordinary numbers at {k} = "
                              f"{gaps[0]}, so the sum has none.")
    bends_up = _sign_is(sp, sp.diff(slope, x).subs(x, last + t), "bends up")
    letters = [sp.Dummy(f"k{i}") for i in range(count)]
    terms = sp.Add(*[term.xreplace({k: letter}) for letter in letters])
    first = _guarded(terms.evalf, 40, subs={letter: start + i for i, letter in enumerate(letters)}, what="SymPy evalf",
                     hint=SUM_HINT)
    at_last = _guarded(term.evalf, 40, subs={k: last}, what="SymPy evalf", hint=SUM_HINT)
    from_last = _tail_integral(sp, f, x, last)
    if bends_up:
        after_half = _tail_integral(sp, f, x, sp.Rational(2 * last + 1, 2))
        low, high = (None if from_last is None else from_last - at_last / 2), after_half
    else:
        low, high = _tail_integral(sp, f, x, last + 1), from_last
    if low is None or high is None or not (first.is_Float and at_last.is_Float):
        raise SimplydataError(f"{said}: SymPy found no exact formula, and its integral of the terms, which bounds the "
                              f"error of the decimal, did not reach enough digits.\n{SUM_HINT}")
    # the integrals are sure to 100 bits (about 8e-31 of their size, _tail_integral), the terms to 40 digits: room
    # for both, ten times over
    room = sp.Float("1e-29", 40) * (abs(first) + abs(low) + abs(high) + abs(at_last) + 1)
    return first + low - room, first + high + room, bool(bends_up)


def _sure_digits(low, high) -> int:
    """How many significant digits every number between low and high has in common when rounded (to nearest, ties
    to even): the digits of the sum that are sure. Python's decimal module rounds the 40-digit texts."""
    from decimal import ROUND_HALF_EVEN, Context

    for digits in range(SURE_DIGITS_SHOWN, 0, -1):
        rounding = Context(prec=digits, rounding=ROUND_HALF_EVEN)
        if rounding.create_decimal(str(low)) == rounding.create_decimal(str(high)):
            return digits
    return 0


def _settled_decimal(sp, term, k, low, high, said: str):
    """The decimal of a series with no exact formula, with only the digits that are sure: the first terms added by
    SymPy evalf and the rest bounded by the integral test (_sum_between), so that the sum lies between two numbers;
    the digits printed are those both round to. A slowly settling series such as 1/(k log(k)**2) gets fewer digits.
    Gives back the middle of the two bounds."""
    if low.is_finite:
        sides = [(term, low)]
    elif high.is_finite:
        sides = [(term.subs(k, -k), -high)]
    else:
        sides = [(term, sp.Integer(0)), (term.subs(k, -k), sp.Integer(1))]
    done = None  # (count, bounds, below, above, digits) of the last round that finished
    for count in TERMS_ONE_BY_ONE:
        try:
            bounds = [_sum_between(sp, side, k, start, count, said) for side, start in sides]
        except (SimplydataError, NotImplementedError, ValueError, TypeError, ArithmeticError, RuntimeError):
            # SymPy's own errors come back from the helper as they are (NotImplementedError from an integral)
            if done is None:
                raise
            break  # more terms ran out of time or could not be bounded: the bounds of fewer terms still hold
        below, above = sum(b[0] for b in bounds), sum(b[1] for b in bounds)
        done = (count, bounds, below, above, _sure_digits(below, above))
        if done[4] >= SURE_DIGITS_SHOWN:
            break
    count, bounds, below, above, digits = done
    if digits < 2:
        raise SimplydataError(f"{said}: SymPy found no exact formula, and the sum is only known to lie between "
                              f"{float(below):.6g} and {float(above):.6g}, not even two sure digits. The series "
                              f"settles too slowly.\n{SUM_HINT}")
    from decimal import ROUND_HALF_EVEN, Context

    shown = Context(prec=digits, rounding=ROUND_HALF_EVEN).create_decimal(str(below))
    note = "" if digits >= SURE_DIGITS_SHOWN else (f"; only {digits} digits are sure: the sum lies between "
                                                   f"{float(below):.{digits + 2}g} and {float(above):.{digits + 2}g}")
    rule = "trapezoid and midpoint rules" if all(b[2] for b in bounds) else "integral test"
    print(f"{said}: SymPy found no exact formula; it settles at about {shown}{note}   (SymPy is_convergent; the first "
          f"{count:,} terms added by SymPy evalf, the rest bounded by the {rule} with SymPy's integral)")
    return float((below + above) / 2)


@friendly
@one_deadline
def find_sum_of_series(formula=None, between=None, for_letter=None, known=None):
    """The sum of a formula for every whole number from one end to the other (a series). sdata.find_sum_of_series("1/k**2", between=[1, "infinity"])

    sdata.find_sum_of_series("1/k**2", between=[1, "infinity"]) gives pi**2/6 (about 1.644934067). The ends are
    whole numbers, "infinity", or a letter: between=[1, "n"] gives the formula of the sum up to n. When the sum grows
    without end, or does not settle, simplydata says so. When SymPy finds no exact formula but the sum settles, the
    decimal is given, with only the digits SymPy is sure of. A sum that holds only under a condition (r**k, for
    |r| < 1) keeps the condition in its formula. for_letter= says which letter counts when there are several;
    known= fixes others. As SymPy summation(); MATLAB symsum. Gives a formula (or a number when only the decimal is
    known).
    formula= is the first thing in the brackets: the formula of one term, as text.
    """
    from ._formula import Formula, _guarded, _show as show, about_words, float_of, need_sympy, parse

    sp = need_sympy("sdata.find_sum_of_series()")
    example = 'sdata.find_sum_of_series("1/k**2", between=[1, "infinity"])'
    if formula is None:
        raise SimplydataError(f"find_sum_of_series() needs a formula in quotes.\nFor example:  {example}")
    expr = _exact_expr(sp, formula, formula, "find_sum_of_series()", known)
    letters = sorted(str(s) for s in expr.free_symbols)
    if for_letter is None:
        if len(letters) != 1:
            raise SimplydataError(f"{show(expr)} has {len(letters)} letters ({', '.join(letters) or 'none'}): say "
                                  "which one counts with for_letter=, and fix the others with known= if they are "
                                  f'numbers.\nFor example:  sdata.find_sum_of_series("r**k", between=[0, "infinity"], '
                                  'for_letter="k")')
        for_letter = letters[0]
    if not isinstance(for_letter, str) or for_letter not in letters:
        raise SimplydataError(f"for_letter= needs one of the letters of {show(expr)} in quotes: "
                              f"{', '.join(repr(n) for n in letters) or 'none'}.")
    if isinstance(between, (str, bytes)) or not isinstance(between, (list, tuple)) or len(between) != 2:
        raise SimplydataError(f"find_sum_of_series() needs between= the first and the last whole number.\n"
                              f"For example:  {example}")
    own = {str(s): s for s in expr.free_symbols}
    low, high = (_sum_end(sp, v, own, example) for v in between)
    if for_letter in (str(low), str(high)):
        raise SimplydataError(f"between= cannot end at {for_letter}: that is the letter that counts.")
    if low.is_number and high.is_number and low > high:
        raise SimplydataError(f"between= must go from the smaller end to the bigger one; it was "
                              f"[{show(low)}, {show(high)}].")
    k = sp.Symbol(for_letter, integer=True)
    term = expr.subs(own[for_letter], k)
    said = (f"The sum of {formula.strip() if isinstance(formula, str) else show(expr)} for {k} from {show(low)} to "
            f"{show(high)}")
    finite = low.is_Integer and high.is_Integer
    if finite:
        _check_term_sizes(sp, term, k, (low, high), said)
    if finite and int(high) - int(low) + 1 > MAX_SUM_TERMS:
        return _long_sum(sp, term, k, low, high, said)
    found = _guarded(sp.summation, term, (k, low, high), what="SymPy summation", hint=SUM_HINT)
    if found == sp.oo or found == -sp.oo:
        print(f"{said} grows without end: the series does not settle on a number   (SymPy summation)")
        return math.inf if found == sp.oo else -math.inf
    if found is sp.nan or found.has(sp.nan, sp.zoo):
        print(f"{said} does not settle on a number   (SymPy summation)")
        return math.nan
    if isinstance(found, sp.Piecewise):
        pieces = [(e, c) for e, c in found.args if not e.has(sp.Sum)]
        if pieces:
            words = "; ".join(f"{show(e)} when {show(c)}" if c is not sp.true else show(e) for e, c in pieces)
            print(f"{said}: {words}; otherwise it does not settle   (SymPy summation)")
            print("The formula keeps the condition: formula.find_value_at() gives no number where it does not hold.")
            # no "otherwise" piece: where no condition holds the formula has no value, and so has its slope (a nan
            # piece would be a number to SymPy, whose slope is 0)
            return Formula(sp.Piecewise(*pieces))
    if found.has(sp.Sum):
        series = sp.Sum(term, (k, low, high))
        if high.is_infinite or low.is_infinite:
            try:
                settles = _guarded(series.is_convergent, what="SymPy is_convergent", hint=SUM_HINT)
            except NotImplementedError:
                settles = None
            if settles is False or settles == sp.false:
                print(f"{said} does not settle on a number   (SymPy is_convergent)")
                return math.nan
            if settles is not True and settles != sp.true:
                raise SimplydataError(f"{said}: SymPy found no exact formula and cannot tell whether the series "
                                      "settles.")
        if series.free_symbols:
            raise SimplydataError(f"{said}: SymPy found no exact formula. Give the other letters numbers with known= "
                                  "for a decimal.")
        return _settled_decimal(sp, term, k, low, high, said)
    about = (about_words(found, float_of(found, 'SymPy N', SUM_HINT)) if not found.free_symbols and found.is_real
             else "")
    print(f"{said}: {show(found)}{about}   (SymPy summation)")
    return Formula(found)


def _check_term_sizes(sp, term, k, ends, said: str) -> None:
    """Refuse a finite sum whose terms at its ends have more than MAX_SUM_DIGITS digits (2**(2**k) up to 36), before
    SymPy adds them: worked out as decimals by SymPy evalf, which keeps only the size of such a number."""
    from ._formula import _guarded

    for end in ends:
        try:
            size = _guarded(term.evalf, 15, subs={k: end}, what="SymPy evalf", hint=SUM_HINT)
        except (ValueError, TypeError, ZeroDivisionError):
            continue
        if size.is_number and size.is_finite and size != 0:
            digits = _guarded(sp.log, sp.Abs(size), 10, what="SymPy log", hint=SUM_HINT)
            if digits.is_real and digits > MAX_SUM_DIGITS:
                raise SimplydataError(f"{said}: the term at {k} = {end} has about {int(digits):,} digits, too big to "
                                      f"add up exactly (simplydata takes terms of up to {MAX_SUM_DIGITS} digits).")


def _long_sum(sp, term, k, low, high, said: str):
    """A finite sum of more than MAX_SUM_TERMS terms: SymPy's formula of the sum up to a letter, never term by term.
    A polynomial formula is worked out exactly; any other (harmonic numbers, zeta) only as a decimal, with the end
    put in as a decimal number, since its exact fraction would have millions of digits."""
    from ._formula import Formula, _guarded, _show as show, about_words, float_of

    last = sp.Dummy("last", integer=True)
    general = _guarded(sp.summation, term, (k, low, last), what="SymPy summation", hint=SUM_HINT)
    if general.has(sp.Sum):
        raise SimplydataError(f"{said}: SymPy found no exact formula, and simplydata does not add more than "
                              f"{MAX_SUM_TERMS:,} terms one by one. Use a shorter range, or numbers words: "
                              "sdata.number_list(...) then find_total().")
    if general.is_polynomial(last):
        found = _guarded(general.subs, last, high, what="SymPy subs", hint=SUM_HINT)
        about = about_words(found, float_of(found, 'SymPy N', SUM_HINT)) if found.is_real else ""
        print(f"{said}: {show(found)}{about}   (SymPy summation, the formula of the sum up to {k} = {high})")
        return Formula(found)
    decimal = _guarded(general.subs, last, sp.Float(int(high), 30), what="SymPy subs", hint=SUM_HINT)
    value = float_of(decimal, "SymPy N", SUM_HINT)
    print(f"{said}: about {value:.10g}   (SymPy summation gives the formula {show(general.subs(last, sp.Symbol('n')))} "
          f"for the sum up to n; at n = {high} its exact fraction is too long to write, so the decimal is given)")
    return value
