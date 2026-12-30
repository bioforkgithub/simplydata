"""Spread-out (quasi-random) points: sdata.make_spread_out_points (batch 32, S1; approved by Manish 2026-11-28).

    points = sdata.make_spread_out_points("sobol", how_many=64, dimensions=2, between=[0, 1], with_seed=1)

Random numbers clump and leave gaps by chance; spread-out points (low-discrepancy or quasi-random points) fill the
space evenly, which is what a computer experiment, a sampling plan or an integral over many inputs needs. Every point
is SciPy's: stats.qmc.Sobol, Halton, LatinHypercube and PoissonDisk make points in the unit square (or cube), scale
moves them between= the ends, discrepancy (centred L2) and geometric_discrepancy (the smallest distance between two
points) say how even they are; MultivariateNormalQMC and MultinomialQMC turn spread-out points into a normal
distribution (averages=, covariance=) or into counts of tries= shared out by chances= (the parameter names of
sdata.distribution("multivariate normal") and ("multinomial")). with_seed= makes the points the same every time.
simplydata computes nothing itself: it checks the options, calls SciPy and words the result.
"""

from __future__ import annotations

import math
import warnings

import numpy as np

from ._errors import SimplydataError, choice_error, friendly

EXAMPLE = 'sdata.make_spread_out_points("sobol", how_many=64, dimensions=2, with_seed=1)'
# the kind -> (SciPy's class, the words the sentence uses)
KINDS = {"sobol": ("Sobol", "Sobol' points (scrambled)"),
         "halton": ("Halton", "Halton points (scrambled)"),
         "latin hypercube": ("LatinHypercube", "Latin hypercube points (one point in each row and column of a "
                                               "how_many x how_many chequerboard, for every pair of directions)"),
         "poisson disk": ("PoissonDisk", "Poisson disk points (no two closer than SciPy's radius 0.05, {unit})"),
         "normal": ("MultivariateNormalQMC", "spread-out points of a normal distribution (Sobol' points turned by "
                                             "the inverse of the normal distribution)"),
         "multinomial": ("MultinomialQMC", "spread-out counts of a multinomial distribution")}
SPELLINGS = {"latin_hypercube": "latin hypercube", "latinhypercube": "latin hypercube", "lhs": "latin hypercube",
             "latin hypercube sample": "latin hypercube", "poisson_disk": "poisson disk", "poissondisk": "poisson disk",
             "poisson disc": "poisson disk", "multivariate normal": "normal", "gaussian": "normal",
             "sobol'": "sobol"}
UNIT_CUBE = ("sobol", "halton", "latin hypercube", "poisson disk")
POISSON_RADIUS = 0.05  # SciPy PoissonDisk's own default radius (in the unit square or cube)
UNIT_WORDS = {1: "from 0 to 1", 2: "in the unit square"}  # where the evenness is measured (more: the unit cube)
# laptop crash guard (review of batch 32): the points themselves stay small, and the evenness is measured only where
# it is cheap. The closest pair comes from SciPy spatial.KDTree (memory grows with the points, not their pairs); the
# centred L2 discrepancy takes time that grows with the square of the points, so above DISCREPANCY_UP_TO it is left
# out with a sentence
MOST_POINTS = 1_000_000
MOST_NUMBERS = 10_000_000  # how_many x dimensions (80 MB of decimals)
DISCREPANCY_UP_TO = 10_000


def _kind(kind) -> str:
    if not isinstance(kind, str):
        raise SimplydataError(f"sdata.make_spread_out_points() needs the kind of points first, in quotes, such as "
                              f'"sobol".\nFor example:  {EXAMPLE}')
    key = kind.strip().lower()
    key = SPELLINGS.get(key, key)
    if key not in KINDS:
        raise choice_error("make_spread_out_points", "kind", kind, list(KINDS))
    return key


def _whole(option, value, smallest=1, sample=64, example=EXAMPLE) -> int:
    if isinstance(value, bool) or not isinstance(value, (int, np.integer)) or value < smallest:
        raise SimplydataError(f"{option} needs a whole number from {smallest} up, such as {option}{sample}.\n"
                              f"For example:  {example}")
    return int(value)


def _unit(d) -> str:
    return UNIT_WORDS.get(d, "in the unit cube")


def _plain_list(value):
    """A NumPy array (or a simplydata list or grid) as a plain list, so between= and covariance= take them too."""
    if hasattr(value, "_values"):
        value = value._values
    return value.tolist() if isinstance(value, np.ndarray) else value


def _real(value) -> bool:
    return isinstance(value, (int, float, np.integer, np.floating)) and not isinstance(value, (bool, np.bool_)) \
        and math.isfinite(value)


def _ends(between, dimensions):
    """(lowest, highest) for each direction from between=[low, high] or [[low, high], [low, high], ...]."""
    said = f"between= needs [low, high] for every direction, or one [low, high] for each of the {dimensions}"
    if between is None:
        return [0.0] * dimensions, [1.0] * dimensions
    between = _plain_list(between)
    if (isinstance(between, (list, tuple)) and len(between) == 2 and all(_real(v) for v in between)):
        pairs = [list(between)] * dimensions
    elif (isinstance(between, (list, tuple)) and len(between) == dimensions
          and all(isinstance(p, (list, tuple)) and len(p) == 2 and all(_real(v) for v in p) for p in between)):
        pairs = [list(p) for p in between]
    else:
        raise SimplydataError(f"{said} directions, such as between=[0, 10] or between=[[0, 10], [5, 6]].\n"
                              f"For example:  {EXAMPLE}")
    low, high = [float(p[0]) for p in pairs], [float(p[1]) for p in pairs]
    if any(lo >= hi for lo, hi in zip(low, high)):
        raise SimplydataError("between= needs the lowest value first and a highest value above it, such as "
                              "between=[0, 10].")
    return low, high


def _say_ends(low, high) -> str:
    if len(set(low)) == 1 and len(set(high)) == 1:
        return f"between {low[0]:g} and {high[0]:g}"
    return "between " + ", ".join(f"{lo:g} and {hi:g}" for lo, hi in zip(low, high))


def _normal_parameters(averages, covariance, dimensions):
    if averages is None:
        raise SimplydataError('make_spread_out_points("normal") needs averages=, one average for each direction, as '
                              'sdata.distribution("multivariate normal") does.\nFor example:  '
                              'sdata.make_spread_out_points("normal", how_many=64, averages=[0, 0], with_seed=1)')
    mean = [averages] if _real(averages) else _plain_list(averages)
    if not isinstance(mean, (list, tuple)) or not mean or not all(_real(v) for v in mean):
        raise SimplydataError("averages= needs a list of numbers, one for each direction, such as averages=[0, 0].")
    if dimensions is not None:
        _whole("dimensions=", dimensions, sample=len(mean))
    if dimensions is not None and int(dimensions) != len(mean):
        raise SimplydataError(f"dimensions={dimensions} and averages= with {len(mean)} numbers disagree; leave out "
                              "dimensions= (the averages say how many directions).")
    cov = None
    if covariance is not None:
        given = _plain_list(covariance)
        try:
            cov = np.asarray(given, dtype=float) if isinstance(given, (list, tuple)) else None
        except (TypeError, ValueError):
            cov = None
        if cov is None or cov.shape != (len(mean), len(mean)) or not np.isfinite(cov).all():
            raise SimplydataError(f"covariance= needs a grid of {len(mean)} rows and {len(mean)} columns of numbers "
                                  "(the variances on the diagonal), such as covariance=[[1, 0.5], [0.5, 2]].")
    return [float(v) for v in mean], cov


def _multinomial_parameters(tries, chances, dimensions):
    example = ('sdata.make_spread_out_points("multinomial", how_many=8, tries=10, chances=[0.2, 0.3, 0.5], '
               'with_seed=1)')
    if dimensions is not None:
        raise SimplydataError('make_spread_out_points("multinomial") takes no dimensions=: chances= says how many '
                              f"kinds there are.\nFor example:  {example}")
    if tries is None or chances is None:
        raise SimplydataError('make_spread_out_points("multinomial") needs tries= (how many tries in each point) and '
                              "chances= (the chance of each kind), as sdata.distribution(\"multinomial\") does.\n"
                              f"For example:  {example}")
    tries = _whole("tries=", tries, sample=10, example=example)
    if (not isinstance(chances, (list, tuple)) or len(chances) < 2
            or not all(_real(v) and v >= 0 for v in chances)):
        raise SimplydataError(f"chances= needs a list of two or more chances, none below 0.\nFor example:  {example}")
    if not math.isclose(sum(chances), 1.0, abs_tol=1e-9):
        raise SimplydataError(f"chances= needs chances that add up to 1; these add up to {sum(chances):g}.")
    return tries, [float(v) for v in chances]


@friendly(renamed={"seed": "with_seed"})
def make_spread_out_points(kind="sobol", how_many=None, dimensions=None, between=None, with_seed=None,
                           averages=None, covariance=None, tries=None, chances=None):
    """Points that spread out evenly, with no clumps and no big gaps (quasi-random points).

    sdata.make_spread_out_points("sobol", how_many=64, dimensions=2, between=[0, 1], with_seed=1)
    Random numbers clump and leave gaps by chance; spread-out points fill the space evenly, as a computer
    experiment, a sampling plan or an average over many inputs needs. The kinds (SciPy stats.qmc):
      "sobol"            Sobol' points (scrambled); how_many= a power of 2 (16, 32, 64 ...) keeps them balanced
      "halton"           Halton points (scrambled); any how_many=
      "latin hypercube"  one point in each row and column of a how_many x how_many chequerboard
      "poisson disk"     no two points closer than 0.05 in the unit square (SciPy's radius); there may be fewer
                         points than how_many= when the space is full
      "normal"           spread-out points of a normal distribution: averages=[0, 0] and covariance=[[1, 0.5],
                         [0.5, 2]] (as sdata.distribution("multivariate normal"); without covariance= each
                         direction has standard deviation 1)
      "multinomial"      spread-out counts: tries=10 shared out among kinds with chances=[0.2, 0.3, 0.5] (as
                         sdata.distribution("multinomial"))
    dimensions= is how many directions each point has (2 for points on a square); between=[0, 10] puts the points
    between those ends in every direction, between=[[0, 10], [5, 6]] gives each direction its own (SciPy
    qmc.scale). The sentence says how even the points are: the discrepancy (centred L2, SciPy qmc.discrepancy:
    smaller is more even; up to 10,000 points) and the smallest distance between two points (as
    qmc.geometric_discrepancy, from spatial.KDTree), both in the unit square or cube. with_seed=1 gives the same points
    every time. At most 1,000,000 points, and at most 10,000,000 numbers in all. Gives back a grid with one row per
    point and one column per direction (a list of numbers for dimensions=1).
    kind= is the first thing in the brackets ("sobol" unless you say).
    """
    from scipy.stats import qmc

    from .numbers import NumberGrid, Numbers
    from .numbers._base import check_seed

    key = _kind(kind)
    with_seed = check_seed(with_seed, EXAMPLE)
    if how_many is None:
        raise SimplydataError(f"sdata.make_spread_out_points() needs how_many=, the number of points.\n"
                              f"For example:  {EXAMPLE}")
    n = _whole("how_many=", how_many)
    if n > MOST_POINTS:
        raise SimplydataError(f"how_many= can be at most {MOST_POINTS:,} points (it was {n:,}), so the points fit in "
                              "memory. Make them in parts, with a different with_seed= for each part.")
    if key not in ("normal",) and (averages is not None or covariance is not None):
        raise SimplydataError('averages= and covariance= go with make_spread_out_points("normal").')
    if key != "multinomial" and (tries is not None or chances is not None):
        raise SimplydataError('tries= and chances= go with make_spread_out_points("multinomial").')
    if key in ("normal", "multinomial") and between is not None:
        raise SimplydataError(f'between= goes with points in a square or box; "{key}" points follow their '
                              "distribution instead (averages= and covariance=, or tries= and chances=).")
    seed_words = (f"seed {with_seed}" if with_seed is not None
                  else "no seed: different each run, add with_seed=1 to repeat them")
    if key == "normal":
        mean, cov = _normal_parameters(averages, covariance, dimensions)
        _fits(n, len(mean), "directions")
        try:
            engine = qmc.MultivariateNormalQMC(mean, cov, rng=with_seed)
        except ValueError as error:
            raise SimplydataError(f"covariance= cannot be used: {str(error).splitlines()[0]} (it must be symmetric, "
                                  "with no negative variances).") from None
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            values = engine.random(n)
        _sobol_note(caught, n)
        print(f"{n} {KINDS[key][1]} in {len(mean)} direction{'s' if len(mean) != 1 else ''}, averages "
              f"{', '.join(f'{v:g}' for v in mean)} ({seed_words}). SciPy stats.qmc.MultivariateNormalQMC(mean, "
              f"cov{'' if cov is not None else '=None'}, rng={with_seed}).random({n})")
        return Numbers(values[:, 0]) if len(mean) == 1 else NumberGrid(values)
    if key == "multinomial":
        trials, pvals = _multinomial_parameters(tries, chances, dimensions)
        _fits(n, trials, "tries (SciPy draws a spread-out number for each try)")
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            values = qmc.MultinomialQMC(pvals, trials, rng=with_seed).random(n)
        _sobol_note(caught, n, say=False)
        print(f"{n} {KINDS[key][1]}: {trials} tries each, shared out among {len(pvals)} kinds with chances "
              f"{', '.join(f'{v:g}' for v in pvals)} ({seed_words}); one row per point, one column per kind. "
              f"SciPy stats.qmc.MultinomialQMC(pvals, n_trials={trials}, rng={with_seed}).random({n})")
        return NumberGrid(np.asarray(values, dtype=float))
    if dimensions is None:
        raise SimplydataError(f"sdata.make_spread_out_points() needs dimensions=, how many directions each point has "
                              f"(2 for points on a square).\nFor example:  {EXAMPLE}")
    d = _whole("dimensions=", dimensions, sample=2)
    _fits(n, d, "directions")
    low, high = _ends(between, d)
    name = KINDS[key][0]
    engine = getattr(qmc, name)(d, rng=with_seed)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        unit = engine.random(n)
    _sobol_note(caught, n)
    found = len(unit)
    points = qmc.scale(unit, low, high) if (low != [0.0] * d or high != [1.0] * d) else unit
    even = _evenness(unit, d) if found >= 2 else ""
    words = KINDS[key][1].format(unit=_unit(d))
    print(f"{found} {words} in {d} direction{'s' if d != 1 else ''}, {_say_ends(low, high)} ({seed_words})."
          f"{even} SciPy stats.qmc.{name}(d={d}, rng={with_seed}).random({n})"
          + ("" if points is unit else ", then qmc.scale"))
    if found < n:
        print(f"Note: only {found} of the {n} points fit with no two closer than the radius {POISSON_RADIUS:g} "
              "(SciPy PoissonDisk stops when the space is full); ask for fewer, or use \"sobol\" for more points.")
    return Numbers(points[:, 0]) if d == 1 else NumberGrid(points)


def _fits(n, width, what) -> None:
    """The laptop crash guard: how_many x width numbers at most MOST_NUMBERS."""
    if n * width > MOST_NUMBERS:
        raise SimplydataError(f"{n:,} points with {width:,} {what} each would be {n * width:,} numbers; "
                              f"simplydata makes at most {MOST_NUMBERS:,} at once, so they fit in memory. Ask for "
                              "fewer points, or make them in parts with a different with_seed= for each part.")


def _evenness(unit, d) -> str:
    """How even the points are: the smallest distance between two points from SciPy spatial.KDTree (each point's
    nearest other point; the same number as qmc.geometric_discrepancy, without its table of every pair, which grows
    with the square of the points), and the centred L2 discrepancy (qmc.discrepancy) up to DISCREPANCY_UP_TO points."""
    from scipy.spatial import KDTree

    from scipy.stats import qmc

    gaps, _ = KDTree(unit).query(unit, k=2)
    closest = float(gaps[:, 1].min())
    where = _unit(d)
    if len(unit) <= DISCREPANCY_UP_TO:
        spread = qmc.discrepancy(unit)
        return (f" Discrepancy {spread:.3g} (centred L2: smaller is more even) and smallest distance between two "
                f"points {closest:.3g}, {where} (SciPy qmc.discrepancy; spatial.KDTree for the closest pair, as "
                "qmc.geometric_discrepancy).")
    return (f" Smallest distance between two points {closest:.3g}, {where} (SciPy spatial.KDTree, as "
            f"qmc.geometric_discrepancy); the discrepancy is worked out up to {DISCREPANCY_UP_TO:,} points only (its "
            "time grows with the square of the points).")


def _sobol_note(caught, n, say=True) -> None:
    """SciPy's warning that Sobol' points lose their balance when how_many is not a power of 2, said in words
    (say=False: the multinomial engine draws its own number of Sobol' points, so the warning is SciPy's inside
    matter and how_many= cannot fix it)."""
    if say and any("balance properties" in str(w.message) for w in caught):
        better = 2 ** max(1, round(math.log2(n)))
        print(f"Note: Sobol' points are best balanced when how_many= is a power of 2 (16, 32, 64 ...); {n} is not, "
              f"so they are a little less even (SciPy's warning). how_many={better} would be.")
    for w in caught:
        if "balance properties" not in str(w.message):
            warnings.warn_explicit(w.message, w.category, w.filename, w.lineno)
