"""statsmodels batch 5 (approved by Manish 2026-12-03, 5.3 and 5.4): the kernel densities that table.fit_distribution_to
gives beyond SciPy's one-column Gaussian kernel.

* fit_distribution_to(["east", "north"], "kernel density"): the density of several columns together, statsmodels
  KDEMultivariate(var_type="c" for each column, bw="normal_reference", its default; Gaussian kernels);
* fit_distribution_to("marks", "kernel density", given="hours"): the density of "marks" for each value of "hours",
  statsmodels KDEMultivariateConditional with the same bandwidth rule (bw="normal_reference", the default of
  KDEMultivariate; the conditional class has no default of its own);
* smoothness= the bandwidths, one number for each column (the given columns last);
* window_shape="gamma": the one-column density with Chen's gamma kernel, for values of 0 or more, statsmodels
  pdf_kernel_asym and cdf_kernel_asym(kernel_type="gamma"), which take the bandwidth from smoothness=.

Every number comes from statsmodels; nothing here works a density out itself. The densities of several columns answer
find_density_at and find_chance_that_value(is_at_most=), each with a dictionary of column: value; the words that need
one column (percentiles, the average ...) stop and say so.
"""

from __future__ import annotations

import math
import warnings

import numpy as np

from ._errors import SimplydataError, friendly
from .distributions import Distribution, _answer, _is_number, _say, _shown_list, _st

WINDOW_SHAPES = ("gaussian", "gamma")  # window_shape= on fit_distribution_to: the default and Chen's gamma kernel


def read_bandwidths(smoothness, count, example):
    """smoothness=: one bandwidth above 0 for each column (a number for one column, a list for several)."""
    values = [smoothness] if count == 1 and _is_number(smoothness) else smoothness
    if (isinstance(values, (list, tuple)) and len(values) == count
            and all(_is_number(v) and math.isfinite(v) and v > 0 for v in values)):
        return [float(v) for v in values]
    what = "a number above 0" if count == 1 else f"a list of {count} numbers above 0, one for each column"
    raise SimplydataError(f"smoothness= is the bandwidth of the kernels (how far each value's small curve reaches): "
                          f"{what}, not {smoothness!r}.\nFor example:  {example}")


def read_window_shape(window_shape):
    """window_shape= on fit_distribution_to: None or "gaussian" (the usual kernel), or "gamma"."""
    if window_shape is None:
        return None
    shape = window_shape.strip().lower() if isinstance(window_shape, str) else window_shape
    if shape not in WINDOW_SHAPES:
        raise SimplydataError(f'window_shape= is the shape of the small curve on each value: "gaussian" (the usual '
                              f'bell curve, the default) or "gamma" (for values of 0 or more), not {window_shape!r}.')
    return None if shape == "gaussian" else shape


# ====================================================================== one column, the gamma kernel
class GammaKernelDensity(Distribution):
    """The kernel density of numbers of 0 or more with Chen's gamma kernel, which puts no density below 0 (statsmodels
    pdf_kernel_asym and cdf_kernel_asym, kernel_type="gamma"). table.fit_distribution_to("days", "kernel density",
    window_shape="gamma", smoothness=20)"""

    def __init__(self, values, bandwidth, column=None, backend=None):
        from statsmodels.nonparametric.kernels_asymmetric import cdf_kernel_asym, pdf_kernel_asym

        x = np.asarray(values, dtype=float)
        stats = _st()

        class _GammaKernel(stats.rv_continuous):
            def _pdf(self, at):
                flat = np.asarray(at, dtype=float).ravel()
                found = pdf_kernel_asym(flat, x, bandwidth, "gamma")
                return np.asarray(found, dtype=float).reshape(np.shape(at))

            def _cdf(self, at):
                flat = np.asarray(at, dtype=float).ravel()
                found = cdf_kernel_asym(flat, x, bandwidth, "gamma")
                return np.asarray(found, dtype=float).reshape(np.shape(at))

        object.__setattr__(self, "_family", "kernel density")
        object.__setattr__(self, "_params", {"bandwidth": float(bandwidth)})
        object.__setattr__(self, "_fit_info", None)
        object.__setattr__(self, "_backend", backend)
        object.__setattr__(self, "_kde_info", {"rows": len(x), "column": column})
        object.__setattr__(self, "_frozen", _GammaKernel(a=0.0, name="gamma kernel density")())

    @property
    def is_discrete(self) -> bool:
        return False

    @property
    def name(self) -> str:
        return "kernel density"

    @property
    def label(self) -> str:
        return f"kernel density, gamma kernel, bandwidth {_say(self._params['bandwidth'])}"

    @property
    def r_call(self) -> str:
        return ""

    def _describe(self) -> str:
        info = self._kde_info
        what = f'"{info["column"]}"' if info.get("column") else "the numbers"
        return (f"kernel density of {what} ({info['rows']} values; gamma kernel, bandwidth "
                f"{_say(self._params['bandwidth'])})")

    def _r(self, kind, x, upper=False):
        return None

    def __repr__(self):
        text = self._describe()
        return f"{text[0].upper()}{text[1:]} (statsmodels pdf_kernel_asym(kernel_type=\"gamma\"))."

    def _param_text(self) -> str:
        return f"gamma kernel, bandwidth {_say(self._params['bandwidth'])}"

    def _shown(self, name):
        return name

    @friendly
    def turn_into_table(self):
        """A one-row table: kernel density, the column, the window shape, the bandwidth and the number of values.
        distribution.turn_into_table()"""
        info = self._kde_info
        row = {"distribution": self.name}
        if info.get("column"):
            row["column"] = info["column"]
        row.update({"window shape": "gamma", "bandwidth": self._params["bandwidth"], "rows": info["rows"]})
        return self._table(row)


def fit_gamma_kernel(values, smoothness, window_shape, say=False, column=None, backend=None):
    """fit_distribution_to(column, "kernel density", window_shape="gamma", smoothness=20)."""
    shape = read_window_shape(window_shape)
    x = np.asarray(values, dtype=float).ravel()
    x = x[~np.isnan(x)]
    what = f'"{column}"' if column else "the numbers"
    name = f'"{column}"' if column else '"days"'
    example = f'table.fit_distribution_to({name}, "kernel density", window_shape="gamma", smoothness=20)'
    if shape is None:
        from .distributions import _fit_kernel

        return _fit_kernel(x, say=say, column=column, backend=backend, smoothness=smoothness)
    if smoothness is None:
        raise SimplydataError('window_shape="gamma" needs the bandwidth: statsmodels pdf_kernel_asym has no rule of '
                              "its own to choose it, so give smoothness= a number above 0 (in the units of the "
                              f"values; bigger is smoother).\nFor example:  {example}")
    bandwidth = read_bandwidths(smoothness, 1, example)[0]
    if len(x) < 2:
        raise SimplydataError(f"A kernel density needs at least 2 values; {what} has {len(x)}.")
    if not np.all(np.isfinite(x)):
        raise SimplydataError(f"{what[0].upper()}{what[1:]} has infinite values, which no density can follow.")
    if np.any(x < 0):
        raise SimplydataError(f'window_shape="gamma" is for values of 0 or more, but {what} has '
                              f"{int(np.sum(x < 0))} below 0; the usual kernel takes them: "
                              f'table.fit_distribution_to({name}, "kernel density").')
    dist = GammaKernelDensity(x, bandwidth, column=column, backend=backend)
    if say:
        print(f"The kernel density of {what} ({len(x)} values) with the gamma kernel: a smooth curve with a small "
              f"gamma curve on each value, so values below 0 get no density; bandwidth {_say(bandwidth)}. Ask it chances "
              "and percentiles like any distribution.")
        print(f"Method: statsmodels pdf_kernel_asym and cdf_kernel_asym(x, values, bw={_say(bandwidth)}, "
              'kernel_type="gamma"), Chen\'s (2000) gamma kernel; percentiles by SciPy root finding on that chance.')
    return dist


# ====================================================================== several columns
class ColumnsKernelDensity(Distribution):
    """The kernel density of several columns together (statsmodels KDEMultivariate), or of columns given others
    (KDEMultivariateConditional). density = table.fit_distribution_to(["east", "north"], "kernel density"), then
    density.find_density_at({"east": 4, "north": 7})."""

    def __init__(self, model, columns, given, bandwidths, rows, backend=None):
        object.__setattr__(self, "_family", "kernel density")
        object.__setattr__(self, "_params", {f"bandwidth of {c}": b for c, b in zip([*columns, *given], bandwidths)})
        object.__setattr__(self, "_fit_info", None)
        object.__setattr__(self, "_backend", backend)
        object.__setattr__(self, "_model", model)
        object.__setattr__(self, "_columns", list(columns))
        object.__setattr__(self, "_given", list(given))
        object.__setattr__(self, "_kde_info", {"rows": rows})
        object.__setattr__(self, "_frozen", None)

    @property
    def is_discrete(self) -> bool:
        return False

    @property
    def name(self) -> str:
        return "kernel density"

    @property
    def label(self) -> str:
        return f"kernel density of {self._what()}"

    @property
    def r_call(self) -> str:
        return ""

    def _what(self):
        named = " and ".join(f'"{c}"' for c in self._columns)
        if self._given:
            return f"{named} given " + " and ".join(f'"{c}"' for c in self._given)
        return f"{named} together"

    def _describe(self) -> str:
        bandwidths = ", ".join(f"{k.removeprefix('bandwidth of ')} {_say(v)}" for k, v in self._params.items())
        return f"kernel density of {self._what()} ({self._kde_info['rows']} rows; Gaussian kernels, bandwidths {bandwidths})"

    def _r(self, kind, x, upper=False):
        return None

    def __repr__(self):
        text = self._describe()
        parent = "KDEMultivariateConditional" if self._given else "KDEMultivariate"
        return f"{text[0].upper()}{text[1:]} (statsmodels {parent})."

    def _param_text(self) -> str:
        return self._describe()

    def _shown(self, name):
        return name

    # ------------------------------------------------------------------ reading a dictionary of values
    def _points(self, step, value, example):
        """{column: number or list} for every column (and every given column) -> (array rows x columns, many)."""
        names = [*self._columns, *self._given]
        if not isinstance(value, dict) or set(value) != set(names):
            listed = ", ".join(f'"{n}"' for n in names)
            raise SimplydataError(f"{step}() of a density of several columns needs a dictionary with a value for each "
                                  f"of {listed}.\nFor example:  {example}")
        many = any(isinstance(v, (list, tuple, np.ndarray)) for v in value.values())
        columns = []
        for n in names:
            v = value[n]
            vs = list(np.asarray(v, dtype=object).ravel()) if isinstance(v, (list, tuple, np.ndarray)) else [v]
            if not vs or not all(_is_number(x) and math.isfinite(x) for x in vs):
                raise SimplydataError(f'{step}() needs numbers for "{n}" (one, or a list).\nFor example:  {example}')
            columns.append([float(x) for x in vs])
        sizes = {len(c) for c in columns}
        if len(sizes - {1}) > 1:
            raise SimplydataError(f"{step}() needs lists of the same length for every column (or one number).")
        length = max(sizes)
        grid = np.column_stack([np.repeat(c, length) if len(c) == 1 else np.asarray(c) for c in columns])
        return grid, many

    def _shown_point(self, row):
        names = [*self._columns, *self._given]
        return ", ".join(f'"{n}" {_say(v)}' for n, v in zip(names, row))

    def _evaluate(self, kind, grid):
        k = len(self._columns)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            with np.errstate(all="ignore"):
                function = getattr(self._model, kind)
                if self._given:
                    found = function(endog_predict=grid[:, :k], exog_predict=grid[:, k:])
                else:
                    found = function(data_predict=grid)
        return np.atleast_1d(np.asarray(found, dtype=float))

    # ------------------------------------------------------------------ the words that work
    @friendly
    def find_density_at(self, value=None):
        """The height of the density at a point, given as a dictionary of column: value.

        density.find_density_at({"east": 4, "north": 7})   (lists give Numbers). For a density given other columns,
        the given columns are in the dictionary too: the density of "marks" at 60 when "hours" is 5. It is not a
        chance: a chance is an area under the density (find_chance_that_value(is_at_most={...})).
        """
        example = self._example("find_density_at")
        if value is None:
            raise SimplydataError(f"find_density_at() needs the point, a value for each column.\nFor example:  {example}")
        grid, many = self._points("find_density_at", value, example)
        heights = self._evaluate("pdf", grid)
        if many:
            print(f"The heights of the density of {self._what()} at {len(grid)} points are "
                  f"{_shown_list(_answer(h) for h in heights)}.")
        else:
            print(f"The height of the density of {self._what()} at {self._shown_point(grid[0])} is "
                  f"{_answer(heights[0])}; it is not a chance, a chance is an area under the density.")
        return self._give(heights, many)

    @friendly(renamed={"at_most": "is_at_most"})
    def find_chance_that_value(self, value=None, is_above=None, is_below=None, is_at_most=None, is_at_least=None,
                               is_between=None):
        """The chance that each column is at most a value, from 0 to 1: is_at_most={"east": 4, "north": 7}.

        For a density given other columns: the chance that the columns are at most their values when the given
        columns are at theirs (statsmodels KDEMultivariateConditional.cdf). The other ranges need one column.
        """
        example = self._example("find_chance_that_value", "is_at_most=")
        others = [n for n, v in (("value", value), ("is_above=", is_above), ("is_below=", is_below),
                                 ("is_at_least=", is_at_least), ("is_between=", is_between)) if v is not None]
        if others or is_at_most is None:
            raise SimplydataError("A density of several columns gives the chance that every column is at most its "
                                  "value (statsmodels' cumulative chance), so use is_at_most= with a value for each "
                                  f"column.\nFor example:  {example}")
        grid, many = self._points("find_chance_that_value", is_at_most, example)
        shares = self._evaluate("cdf", grid)
        if many:
            print(f"The chances are {_shown_list(f'{_answer(c * 100)} %' for c in shares)}.")
        else:
            k = len(self._columns)
            point = self._shown_point(grid[0])
            if self._given:
                at_most = ", ".join(f'"{n}" at most {_say(v)}' for n, v in zip(self._columns, grid[0][:k]))
                given = ", ".join(f'"{n}" is {_say(v)}' for n, v in zip(self._given, grid[0][k:]))
                print(f"The chance of {at_most} when {given} is {_answer(shares[0] * 100)} %.")
            else:
                print(f"The chance that every column is at most its value ({point}) is {_answer(shares[0] * 100)} %.")
        return self._give(shares, many)

    @friendly
    def turn_into_table(self):
        """A one-row table: kernel density, the columns, the given columns, the bandwidths and the rows.
        distribution.turn_into_table()"""
        row = {"distribution": self.name, "columns": ", ".join(self._columns)}
        if self._given:
            row["given"] = ", ".join(self._given)
        row.update(self._params)
        row["rows"] = self._kde_info["rows"]
        return self._table(row)

    def _example(self, step, option=""):
        names = [*self._columns, *self._given]
        inside = "{" + ", ".join(f'"{n}": 1' for n in names) + "}"
        return f"distribution.{step}({option}{inside})"

    # ------------------------------------------------------------------ the words that need one column
    def _one_column(self, step):
        raise SimplydataError(f"{step}() needs a distribution of one column; a density of {self._what()} gives "
                              "find_density_at({...}), find_chance_that_value(is_at_most={...}) and turn_into_table(). "
                              "Fit one column for the rest: table.fit_distribution_to(\"marks\", \"kernel density\").")

    @friendly
    def find_percentile(self, percent=None):
        """Needs one column (see find_density_at for a density of several)."""
        self._one_column("find_percentile")

    @friendly
    def find_cut_off(self, with_chance_above=None, with_chance_below=None):
        """Needs one column (see find_density_at for a density of several)."""
        self._one_column("find_cut_off")

    @friendly
    def find_middle_range(self, interval=95):
        """Needs one column (see find_density_at for a density of several)."""
        self._one_column("find_middle_range")

    @friendly
    def find_average(self):
        """Needs one column (see find_density_at for a density of several)."""
        self._one_column("find_average")

    @friendly
    def find_median(self):
        """Needs one column (see find_density_at for a density of several)."""
        self._one_column("find_median")

    @friendly
    def find_standard_deviation(self):
        """Needs one column (see find_density_at for a density of several)."""
        self._one_column("find_standard_deviation")

    @friendly
    def find_variance(self):
        """Needs one column (see find_density_at for a density of several)."""
        self._one_column("find_variance")

    @friendly
    def show_summary(self):
        """Needs one column (see find_density_at for a density of several)."""
        self._one_column("show_summary")

    @friendly
    def make_random_numbers(self, *given, how_many=None, with_seed=None, rows=None, columns=None):
        """Needs one column (see find_density_at for a density of several)."""
        self._one_column("make_random_numbers")

    @friendly
    def take_function(self, name=None, rank=None, out_of=None):
        """Needs one column (see find_density_at for a density of several)."""
        self._one_column("take_function")

    @friendly
    def draw_chart(self, show="density", between=None):
        """Needs one column (see find_density_at for a density of several)."""
        self._one_column("draw_chart")


def fit_columns(frame_values, columns, given, smoothness, say=False, backend=None, skipped=0):
    """fit_distribution_to([...], "kernel density") and fit_distribution_to(..., given=): statsmodels KDEMultivariate
    or KDEMultivariateConditional with bw="normal_reference" (or the bandwidths of smoothness=)."""
    from statsmodels.nonparametric.kernel_density import KDEMultivariate, KDEMultivariateConditional

    names = [*columns, *given]
    data = np.asarray(frame_values, dtype=float)
    shown = "[" + ", ".join(f'"{c}"' for c in columns) + "]" if len(columns) > 1 else f'"{columns[0]}"'
    with_given = (", given=" + ("[" + ", ".join(f'"{c}"' for c in given) + "]" if len(given) > 1 else f'"{given[0]}"')
                  if given else "")
    example = (f'table.fit_distribution_to({shown}, "kernel density"{with_given}, smoothness=['
               + ", ".join("1" for _ in names) + "])")
    bandwidth = "normal_reference" if smoothness is None else read_bandwidths(smoothness, len(names), example)
    if len(data) < 3:
        raise SimplydataError(f"A kernel density of several columns needs at least 3 rows with a number in every "
                              f"column; there are {len(data)}.")
    if np.any(np.ptp(data, axis=0) == 0):
        raise SimplydataError("Every column of a kernel density needs values that differ; at least one has the same "
                              "value in every row.")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        if given:
            k = len(columns)
            model = KDEMultivariateConditional(endog=data[:, :k], exog=data[:, k:], dep_type="c" * k,
                                               indep_type="c" * len(given), bw=bandwidth)
        else:
            model = KDEMultivariate(data, var_type="c" * len(columns), bw=bandwidth)
    bandwidths = [float(b) for b in np.atleast_1d(model.bw)]
    dist = ColumnsKernelDensity(model, columns, given, bandwidths, len(data), backend=backend)
    if say:
        listed = ", ".join(f'"{n}" {_say(b)}' for n, b in zip(names, bandwidths))
        print(f"The kernel density of {dist._what()} ({len(data)} rows): a smooth surface with a small bell curve "
              f"on each row (Gaussian kernels), bandwidths {listed}. Ask it densities and chances with a value for "
              "each column, such as " + dist._example("find_density_at") + ".")
        parent = "KDEMultivariateConditional" if given else "KDEMultivariate"
        rule = ("the bandwidths given (smoothness=)" if smoothness is not None else
                'bw="normal_reference", the rule of thumb 1.06 x standard deviation x n^(-1/(4 + columns)) for each '
                "column (the default of statsmodels KDEMultivariate)")
        print(f"Method: statsmodels {parent}, Gaussian kernels with {rule} (the job of R np::"
              + ("npcdens" if given else "npudens") + "()).")
        if skipped:
            print(f"Note: {skipped} row{'' if skipped == 1 else 's'} with an empty cell in one of these columns "
                  f"{'was' if skipped == 1 else 'were'} left out.")
    return dist
