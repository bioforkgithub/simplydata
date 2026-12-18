"""Changing units (book gaps, batch B, S3): table.change_unit_of and numbers.change_unit.

* Temperatures (they have an offset, so no single factor turns one into another): SciPy
  scipy.constants.convert_temperature, which is always installed.
* Lengths, masses, times, speeds, areas and volumes: SymPy sympy.physics.units.convert_to (the [exact] extra) gives the
  exact factor (1 km/h = 5/18 m/s); the values are multiplied by it.
Units of different kinds (kg to m) stop, listing the units of the same kind. pint was not used: its current release
needs Python 3.12 or newer, and simplydata supports 3.10. SymPy's nautical mile is 6076 feet (1851.9648 m), not the
international 1852 m, so nautical miles and knots are left out rather than given a wrong factor.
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
}
NAMED_SPEEDS = {"mph": "mile/hour", "kph": "km/hour", "kmh": "km/hour"}
KIND_EXAMPLES = {"speed": ["m/s", "km/h", "mph"], "area": ["m^2", "cm^2", "km^2"], "volume": ["m^3", "cm^3"]}
SYMPY_KINDS = {"length": "length", "mass": "mass", "time": "time", "length/time": "speed", "length**2": "area",
               "length**3": "volume"}
INSTALL_EXACT = 'pip install "simplydata[exact]"   (or: conda install -c conda-forge sympy)'


def _plain(unit):
    return " ".join(str(unit).strip().lower().replace("_", " ").split())


def _units_of(kind):
    return list(SIMPLE_UNITS.get(kind, {})) + KIND_EXAMPLES.get(kind, [])


def _unknown(option, unit):
    listed = list(TEMPERATURES) + [u for kind in ("length", "mass", "time", "speed", "area", "volume")
                                   for u in _units_of(kind)]
    return SimplydataError(f"{option}={unit!r} is not a unit simplydata knows. Units: {', '.join(listed)}; also a "
                           "length over a time (\"km/h\", \"m/s\") and a length squared or cubed (\"m^2\", \"cm^3\").")


def _temperature(unit):
    name = _plain(unit)
    name = TEMPERATURE_SPELLINGS.get(name, name)
    return name if name in TEMPERATURES else None


def _sympy_unit(option, unit):
    """The SymPy expression of a unit name ("km/h" -> kilometer/hour, "m^2" -> meter**2)."""
    try:
        import sympy.physics.units as u
    except ImportError:
        raise SimplydataError("Changing units of length, mass, time, speed, area and volume needs SymPy, which gives "
                              f"the exact factor: {INSTALL_EXACT}. Temperatures need only SciPy.") from None
    name = _plain(unit).replace(" per ", "/").replace("²", "^2").replace("³", "^3").replace("**", "^")
    name = NAMED_SPEEDS.get(name, name)
    known = {plain: sym for units in SIMPLE_UNITS.values() for plain, sym in units.items()}

    def one(part):
        part, power = part.strip(), "1"
        if "^" in part:
            part, _, power = (p.strip() for p in part.partition("^"))
        elif part[-1:] in ("2", "3") and SPELLINGS.get(part[:-1], part[:-1]) in known:
            part, power = part[:-1], part[-1]
        part = SPELLINGS.get(part, part)
        if part not in known or power not in ("1", "2", "3"):
            raise _unknown(option, unit)
        return getattr(u, known[part]) ** int(power)

    pieces = name.split("/")
    if len(pieces) > 2 or not all(p.strip() for p in pieces):
        raise _unknown(option, unit)
    expr = one(pieces[0])
    return expr / one(pieces[1]) if len(pieces) == 2 else expr


def _kind_of(expr):
    from sympy.physics.units.systems.si import SI

    dimension = str(SI.get_dimensional_expr(expr))
    return SYMPY_KINDS.get(dimension, dimension.replace("**", "^"))


def conversion(from_unit, to_unit):
    """(convert, how, words): convert(values) gives the new values, how names the parent call for the printout and
    words are the two unit names as the sentence says them."""
    for option, unit in (("from_unit", from_unit), ("to_unit", to_unit)):
        if not isinstance(unit, str) or not unit.strip():
            raise SimplydataError(f'{option}= needs a unit name in quotes, such as from_unit="celsius", '
                                  'to_unit="fahrenheit".')
    hot_from, hot_to = _temperature(from_unit), _temperature(to_unit)
    if hot_from and hot_to:
        from scipy.constants import convert_temperature

        a, b = TEMPERATURES[hot_from], TEMPERATURES[hot_to]
        return (lambda values: convert_temperature(np.asarray(values, dtype=float), a, b),
                f'SciPy scipy.constants.convert_temperature(values, "{a}", "{b}")', (hot_from, hot_to))
    if hot_from or hot_to:
        other_option, other = ("to_unit", to_unit) if hot_from else ("from_unit", from_unit)
        try:
            said = f'"{other}" is a unit of {_kind_of(_sympy_unit(other_option, other))}'
        except SimplydataError:
            said = f'"{other}" is not a unit of temperature'
        raise SimplydataError(f"A temperature can only change into another temperature, and {said}. Units of "
                              f"temperature: {', '.join(TEMPERATURES)}.")
    start, end = _sympy_unit("from_unit", from_unit), _sympy_unit("to_unit", to_unit)
    kind_from, kind_to = _kind_of(start), _kind_of(end)
    if kind_from != kind_to:
        same = _units_of(kind_from)
        listed = f" Units of {kind_from}: {', '.join(same)}." if same else ""
        raise SimplydataError(f'"{from_unit}" is a unit of {kind_from} and "{to_unit}" a unit of {kind_to}, so one '
                              f"cannot change into the other.{listed}")
    from sympy.physics.units import convert_to

    factor = convert_to(start, end) / end
    if not factor.is_number:
        raise SimplydataError(f'"{from_unit}" cannot be changed into "{to_unit}" (SymPy convert_to left {factor}).')
    number = float(factor)
    return (lambda values: np.asarray(values, dtype=float) * number,
            f"SymPy sympy.physics.units.convert_to({start}, {end}) gives the exact factor {factor}",
            (_plain(from_unit), _plain(to_unit)))


def example_sentence(old, new, words) -> str:
    """ " For example 8.3 celsius is 46.94 fahrenheit." for the first value with a number, to 6 significant
    digits (display only)."""
    old, new = np.asarray(old, dtype=float), np.asarray(new, dtype=float)
    filled = np.flatnonzero(~np.isnan(old))
    if not len(filled):
        return ""
    i = filled[0]
    return f" For example {old[i]:.6g} {words[0]} is {new[i]:.6g} {words[1]}."
