"""Changing units (book gaps, batch B, S3): table.change_unit_in and numbers.change_unit.

* Temperatures (they have an offset, so no single factor turns one into another): SciPy
  scipy.constants.convert_temperature, which is always installed.
* Lengths, masses, times, speeds, areas and volumes: SymPy sympy.physics.units.convert_to (the [exact] extra) gives the
  exact factor (1 km/h = 5/18 m/s); the values are multiplied by it.
Units of different kinds (kg to m) stop, listing the units of the same kind. Unit symbols keep their letter case,
as in the SI ("Mm" is a megametre, not "mm"): a symbol is read only as written, and one that matches a known unit only
in another case stops with the choices. Unit words (miles, Celsius, Hours) may be in any case.
pint was not used: its current release needs Python 3.12 or newer, and simplydata supports 3.10. SymPy's nautical mile
is 6076 feet (1851.9648 m), not the international 1852 m, so nautical miles and knots are left out rather than given a
wrong factor.
"""

from __future__ import annotations

import numpy as np

from ._errors import SimplydataError

# plain name -> SciPy convert_temperature's name
TEMPERATURES = {"celsius": "Celsius", "fahrenheit": "Fahrenheit", "kelvin": "Kelvin", "rankine": "Rankine"}
TEMPERATURE_SPELLINGS = {"c": "celsius", "°c": "celsius", "degrees celsius": "celsius", "degc": "celsius",
                         "centigrade": "celsius", "f": "fahrenheit", "°f": "fahrenheit",
                         "degrees fahrenheit": "fahrenheit", "degf": "fahrenheit", "k": "kelvin", "kelvins": "kelvin"}

# kind -> {plain name: the SymPy unit (a sympy.physics.units name)}, in the order the advice lists them
SIMPLE_UNITS = {
    "length": {"mm": "mm", "cm": "cm", "m": "m", "km": "km", "inch": "inch", "foot": "foot", "yard": "yard",
               "mile": "mile"},
    "mass": {"mg": "mg", "g": "g", "kg": "kg", "tonne": "tonne", "pound": "pound"},
    "time": {"s": "s", "minute": "minute", "hour": "hour", "day": "day"},
    "volume": {"ml": "ml", "cl": "cl", "dl": "dl", "litre": "liter"},
    "area": {"hectare": "hectare"},
}
SPELLINGS = {
    "millimetre": "mm", "millimetres": "mm", "millimeter": "mm", "millimeters": "mm",
    "centimetre": "cm", "centimetres": "cm", "centimeter": "cm", "centimeters": "cm",
    "metre": "m", "metres": "m", "meter": "m", "meters": "m",
    "kilometre": "km", "kilometres": "km", "kilometer": "km", "kilometers": "km",
    "in": "inch", "inches": "inch", "ft": "foot", "feet": "foot", "yd": "yard", "yards": "yard", "mi": "mile",
    "miles": "mile",
    "milligram": "mg", "milligrams": "mg", "gram": "g", "grams": "g", "kilogram": "kg", "kilograms": "kg",
    "t": "tonne", "tonnes": "tonne", "lb": "pound", "lbs": "pound", "pounds": "pound",
    "sec": "s", "second": "s", "seconds": "s", "min": "minute", "minutes": "minute", "h": "hour", "hr": "hour",
    "hours": "hour", "days": "day",
    "millilitre": "ml", "millilitres": "ml", "milliliter": "ml", "milliliters": "ml", "centilitre": "cl",
    "centilitres": "cl", "decilitre": "dl", "decilitres": "dl", "l": "litre", "litres": "litre", "liter": "litre",
    "liters": "litre", "ha": "hectare", "hectares": "hectare",
    "L": "litre", "mL": "ml", "cL": "cl", "dL": "dl",
}
# abbreviations that are not SI symbols, so their letter case does not matter (MPH, Lbs, Sec)
CASE_FREE = {"mph", "kph", "kmh", "lb", "lbs", "ft", "yd", "mi", "in", "sec", "min", "hr"}
# how the sentences say a unit: (one, more than one)
SAID = {"inch": ("inch", "inches"), "foot": ("foot", "feet"), "yard": ("yard", "yards"), "mile": ("mile", "miles"),
        "tonne": ("tonne", "tonnes"), "pound": ("pound", "pounds"), "minute": ("minute", "minutes"),
        "hour": ("hour", "hours"), "day": ("day", "days"), "litre": ("litre", "litres"),
        "hectare": ("hectare", "hectares"), "celsius": ("degree Celsius", "degrees Celsius"),
        "fahrenheit": ("degree Fahrenheit", "degrees Fahrenheit"), "kelvin": ("kelvin", "kelvins"),
        "rankine": ("degree Rankine", "degrees Rankine")}
NAMED_SPEEDS = {"mph": "mile/hour", "kph": "km/hour", "kmh": "km/hour"}
KIND_EXAMPLES = {"speed": ["m/s", "km/h", "mph"], "area": ["m^2", "cm^2", "km^2"], "volume": ["m^3", "cm^3"]}
SYMPY_KINDS = {"length": "length", "mass": "mass", "time": "time", "length/time": "speed", "length**2": "area",
               "length**3": "volume"}
INSTALL_EXACT = 'pip install "simplydata[exact]"   (or: conda install -c conda-forge sympy)'


def _plain(unit):
    """The name with its letter case kept, spaces tidied (symbols are case-sensitive)."""
    return " ".join(str(unit).strip().replace("_", " ").split())


def _units_of(kind):
    return list(SIMPLE_UNITS.get(kind, {})) + KIND_EXAMPLES.get(kind, [])


def _unknown(option, unit):
    listed = list(TEMPERATURES) + [u for kind in ("length", "mass", "time", "speed", "area", "volume")
                                   for u in _units_of(kind)]
    return SimplydataError(f"{option}={unit!r} is not a unit simplydata knows. Units: {', '.join(listed)}; also a "
                           "length over a time (\"km/h\", \"m/s\") and a length squared or cubed (\"m^2\", \"cm^3\").")


def _temperature(unit):
    """Temperatures in any letter case (celsius, Celsius, C, degC): no SI prefix makes them ambiguous."""
    name = _plain(unit).lower()
    name = TEMPERATURE_SPELLINGS.get(name, name)
    return name if name in TEMPERATURES else None


def _known():
    return {plain: sym for units in SIMPLE_UNITS.values() for plain, sym in units.items()}


def _one_name(option, unit, part):
    """The plain name of one unit part: exactly as written first; a unit word (4 letters or more, such as Miles)
    or a CASE_FREE abbreviation in another letter case next; a symbol in another case stops with the choices."""
    known = _known()
    if part in known:
        return part
    if part in SPELLINGS:
        return SPELLINGS[part]
    low = part.lower()
    names = list(known) + list(SPELLINGS)
    written = sorted({n for n in names if n.lower() == low})
    meant = {SPELLINGS.get(n, n) for n in written}
    if not written:
        raise _unknown(option, unit)
    if len(meant) == 1 and ((len(low) >= 4 and low.isalpha()) or low in CASE_FREE):
        return meant.pop()
    choices = " or ".join(f'"{m}"' for m in written)
    raise SimplydataError(f'{option}={unit!r}: unit symbols keep their letter case, as in the SI ("Mm" is a '
                          f'megametre and "mm" a millimetre), and simplydata knows no "{part}". Did you mean '
                          f"{choices}? Write the symbol in its own case, or the unit's name in words.")


def _sympy_unit(option, unit):
    """The SymPy expression of a unit name ("km/h" -> kilometer/hour, "m^2" -> meter**2) and the plain name of each
    part (for the sentences)."""
    try:
        import sympy.physics.units as u
    except ImportError:
        raise SimplydataError("Changing units of length, mass, time, speed, area and volume needs SymPy, which gives "
                              f"the exact factor: {INSTALL_EXACT}. Temperatures need only SciPy.") from None
    name = _plain(unit)
    for per in (" per ", " Per ", " PER "):
        name = name.replace(per, "/")
    name = name.replace("²", "^2").replace("³", "^3").replace("**", "^")
    name = NAMED_SPEEDS.get(name.lower(), name) if name.lower() in NAMED_SPEEDS else name
    known = _known()

    def one(part):
        part, power = part.strip(), "1"
        if "^" in part:
            part, _, power = (p.strip() for p in part.partition("^"))
        elif part[-1:] in ("2", "3") and SPELLINGS.get(part[:-1], part[:-1]) in known:
            part, power = part[:-1], part[-1]
        if not part or power not in ("1", "2", "3"):
            raise _unknown(option, unit)
        plain = _one_name(option, unit, part)
        return getattr(u, known[plain]) ** int(power), (plain, power)

    pieces = name.split("/")
    if len(pieces) > 2 or not all(p.strip() for p in pieces):
        raise _unknown(option, unit)
    expr, top = one(pieces[0])
    if len(pieces) == 2:
        below, bottom = one(pieces[1])
        return expr / below, (top, bottom)
    return expr, (top,)


def _kind_of(expr):
    from sympy.physics.units.systems.si import SI

    dimension = str(SI.get_dimensional_expr(expr))
    return SYMPY_KINDS.get(dimension, dimension.replace("**", "^"))


def _said(parts, unit):
    """(one, more than one) of a unit: ("mile", "miles"); symbols and compound units as written ("km/h")."""
    if len(parts) == 1 and parts[0][1] == "1":
        plain = parts[0][0]
        return SAID.get(plain, (plain, plain))
    return (_plain(unit), _plain(unit))


def _exact_decimal(factor):
    """The factor as a decimal: exact when the fraction ends (25146/15625 = 1.609344), else "about" 10 digits."""
    from decimal import Decimal, localcontext
    from fractions import Fraction

    f = Fraction(int(factor.p), int(factor.q)) if hasattr(factor, "p") else Fraction(str(factor))
    q = f.denominator
    for prime in (2, 5):
        while q % prime == 0:
            q //= prime
    if q == 1:
        with localcontext() as ctx:
            ctx.prec = 60
            text = format((Decimal(f.numerator) / Decimal(f.denominator)).normalize(), "f")
        return text, True
    return f"{float(f):.10g}", False


def conversion(recorded_in, to):
    """(convert, how, said, note): convert(values) gives the new values, how names the parent call for the printout,
    said holds (one, more than one) of the two units as the sentences say them, and note is a sentence to add (for
    temperatures: how to change differences of temperature) or ""."""
    for option, unit in (("recorded_in", recorded_in), ("to", to)):
        if not isinstance(unit, str) or not unit.strip():
            raise SimplydataError(f'{option}= needs a unit name in quotes, such as to="fahrenheit", '
                                  'recorded_in="celsius".')
    hot_from, hot_to = _temperature(recorded_in), _temperature(to)
    if hot_from and hot_to:
        from scipy.constants import convert_temperature

        a, b = TEMPERATURES[hot_from], TEMPERATURES[hot_to]
        step = float(convert_temperature(1.0, a, b) - convert_temperature(0.0, a, b))  # SciPy's size of one degree
        note = ""
        if hot_from != hot_to:
            note = (f"Note: these are readings, so the zero point moves too ({SAID[hot_from][1]} into "
                    f"{SAID[hot_to][1]}). A column of temperature differences or changes, such as a rise of 2 "
                    f"{SAID[hot_from][1]}, must not move its zero point: multiply it by {step:.10g} instead "
                    f'(table.change_column("rise", by_multiplying={step:.10g}), or numbers.times({step:.10g})).')
        return (lambda values: convert_temperature(np.asarray(values, dtype=float), a, b),
                f'SciPy scipy.constants.convert_temperature(values, "{a}", "{b}")',
                (SAID[hot_from], SAID[hot_to]), note)
    if hot_from or hot_to:
        other_option, other = ("to", to) if hot_from else ("recorded_in", recorded_in)
        try:
            said = f'"{other}" is a unit of {_kind_of(_sympy_unit(other_option, other)[0])}'
        except SimplydataError:
            said = f'"{other}" is not a unit of temperature'
        raise SimplydataError(f"A temperature can only change into another temperature, and {said}. Units of "
                              f"temperature: {', '.join(TEMPERATURES)}.")
    (start, start_parts), (end, end_parts) = _sympy_unit("recorded_in", recorded_in), _sympy_unit("to", to)
    kind_from, kind_to = _kind_of(start), _kind_of(end)
    if kind_from != kind_to:
        same = _units_of(kind_from)
        listed = f" Units of {kind_from}: {', '.join(same)}." if same else ""
        raise SimplydataError(f'"{recorded_in}" is a unit of {kind_from} and "{to}" a unit of {kind_to}, so one '
                              f"cannot change into the other.{listed}")
    from sympy.physics.units import convert_to

    factor = convert_to(start, end) / end
    if not factor.is_number:
        raise SimplydataError(f'"{recorded_in}" cannot be changed into "{to}" (SymPy convert_to left {factor}).')
    number = float(factor)
    decimal, exact = _exact_decimal(factor)
    shown = decimal if str(factor) == decimal else f"{factor} ({'= ' if exact else 'about '}{decimal})"
    return (lambda values: np.asarray(values, dtype=float) * number,
            f"SymPy sympy.physics.units.convert_to({start}, {end}) gives the exact factor {shown}",
            (_said(start_parts, recorded_in), _said(end_parts, to)), "")


def example_sentence(old, new, said) -> str:
    """ " For example 1 mile is 1.609344 km." for the first value with a number, to 10 significant digits (display
    only), each unit in its form for one or for more than one."""
    old, new = np.asarray(old, dtype=float), np.asarray(new, dtype=float)
    filled = np.flatnonzero(~np.isnan(old))
    if not len(filled):
        return ""
    i = filled[0]

    def name(value, forms):
        return forms[0] if abs(value) == 1 else forms[1]

    return f" For example {old[i]:.10g} {name(old[i], said[0])} is {new[i]:.10g} {name(new[i], said[1])}."
