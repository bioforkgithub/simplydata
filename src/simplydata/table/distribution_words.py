"""Table words for distributions: fit_distribution_to, compare_distributions_for, and the shape_test engine.

The numbers come from simplydata.distributions (maximum likelihood, as R MASS::fitdistr and
fitdistrplus); see that module for every choice.
"""

from __future__ import annotations

from .._typing import _Same

import math

import narwhals as nw
import numpy as np

from .. import distributions as _d
from .._errors import SimplydataError, friendly
from .._memory_guard import need_memory
from .stat_tests import _same_label_note
from .summaries import GROUPS_IN_SENTENCE, _key, _order, _say_label

DEFAULT_COMPARED = ("normal", "lognormal", "gamma", "weibull")
# compare_distributions_for(show=): families for 100 %, batches 3-4 (approved by Manish 2026-11-28); the distance
# between the values of each pair of groups (SciPy wasserstein_distance, wasserstein_distance_nd, energy_distance)
DISTANCE_SHOWS = ("wasserstein distance", "energy distance")
# memory batch 2: wasserstein_distance_nd solves one linear programme over every pair of values of the two groups
# (SciPy milp, HiGHS): about 1,800 bytes per pair measured (100 x 100 and 200 x 200 values)
WASSERSTEIN_ND_BYTES_PER_PAIR = 2_500
# review of memory batch 2: its time grows faster than the pairs (18 seconds at 500 x 500 values on a laptop, minutes
# for each pair of groups near the memory limit): from this many pairs of values the method sentence says so
WASSERSTEIN_ND_SLOW_PAIRS = 250_000
DISTANCE_SPELLINGS = {"wasserstein": "wasserstein distance", "earth mover's distance": "wasserstein distance",
                      "earth movers distance": "wasserstein distance", "wasserstein_distance": "wasserstein distance",
                      "wasserstein_distance_nd": "wasserstein distance", "energy": "energy distance",
                      "energy_distance": "energy distance"}


def shape_test(values, name, seed=_d.SEED, samples=_d.SHAPE_TEST_SAMPLES, column=None) -> dict:
    """compare_shape_to(column, shape) for any shape but "normal": see distributions.shape_test."""
    return _d.shape_test(values, name, seed=seed, samples=samples, column=column)


class DistributionTableWords:
    # ------------------------------------------------------------------ helpers
    def _distribution_groups(self, step, column, for_each, example):
        """(group column names, [(key, label, values)]) with empty cells skipped (with a note)."""
        if not isinstance(column, str):
            raise SimplydataError(f"{step}() needs the column as a name in quotes.\nFor example, {example}")
        groups = self._group_columns(step, for_each, [column]) if for_each is not None else []
        frame = self._number_frame(step, [column])
        values = frame.select(nw.col(column).cast(nw.Float64))[column].to_numpy().astype(float)
        keys = [_key(r) for r in frame.select(groups).rows()] if groups else [()] * len(values)
        by_group: dict = {}
        for key, v in zip(keys, values):
            by_group.setdefault(key, [])
            if not math.isnan(v):
                by_group[key].append(v)
        skipped = int(np.isnan(values).sum())
        if skipped:
            rows = "row" if skipped == 1 else "rows"
            verb = "was" if skipped == 1 else "were"
            print(f'Note: {skipped} {rows} with an empty cell in "{column}" {verb} skipped.')
        order = sorted(by_group, key=lambda k: tuple(_order(v) for v in k))
        _same_label_note(frame, groups)
        out = [(key, " / ".join(_say_label(x) for x in key), np.asarray(by_group[key], dtype=float)) for key in order]
        return groups, out

    def _distribution_rows_table(self, rows):
        columns = list(rows[0])
        data = {c: [r.get(c) for r in rows] for c in columns}
        return self._new_table(nw.from_dict(data, backend=self._frame.implementation))

    # ------------------------------------------------------------------ fit_distribution_to
    @friendly(renamed={"for_each": "for_each_group_in"}, others={"censored": "censored_by",
                                                                 "right_censored": "censored_by"})
    def fit_distribution_to(self, column=None, distribution="normal", for_each_group_in=None, fixed=None,
                            censored_by=None, given=None, smoothness=None, window_shape=None):
        """Fit a distribution to a column by maximum likelihood; gives back the fitted distribution.

        table = sdata.get_example("shop")
        fit = table.fit_distribution_to("sales", "lognormal")
        then fit.find_chance_that_value(is_above=600), fit.find_percentile(90), fit.draw_chart(), and fit.turn_into_table() for the
        result table (values, standard errors, log-likelihood, AIC, BIC, rows). As R
        MASS::fitdistr(x, "gamma") (fitdistrplus::fitdist for beta and others); standard
        errors from the observed information. Families without a location in R (gamma,
        weibull, lognormal, exponential, beta) keep it at 0, as R. fixed={"shape": 2} holds a
        parameter. With for_each_group_in= it gives back a result table, one row per group.
        Empty cells are skipped.
        "kernel density" gives a smooth curve that follows the values, with no family chosen:
        SciPy gaussian_kde with Silverman's bandwidth (statsmodels bw_silverman), as R density(x).
        censored_by="still_alive" names a yes/no column that is yes for the rows whose value
        is only a lower limit (followed until then, the event not seen yet): the fit allows for them (SciPy
        CensoredData, as R fitdistrplus::fitdistcens(); a Weibull as R survival::survreg()).
          table = sdata.get_example("trial")
          table.add_group_column("still_alive", rules={'died == "no"': "yes"}, otherwise="no")
          fit = table.fit_distribution_to("days", "weibull", censored_by="still_alive")
        With "kernel density": smoothness=4 sets the bandwidth, how far each value's small bell
        curve reaches (bigger is smoother; R density(x, bw = 4)). A list of columns gives their density together:
          table = sdata.get_example("island")
          density = table.fit_distribution_to(["east", "north"], "kernel density")
          density.find_density_at({"east": 4, "north": 7})
        (statsmodels KDEMultivariate, the normal-reference bandwidths; find_chance_that_value(is_at_most={...}) gives
        the chance that every column is at most its value). given="hours" (the marks table) gives the density of the
        column for each
        value of "hours" (statsmodels KDEMultivariateConditional): density.find_density_at({"marks": 60, "hours": 5})
        is the density of marks at 60 when hours is 5. smoothness= then takes one number per column, the given ones
        last. window_shape="gamma" puts a small gamma curve on each value instead of a bell curve, so values below 0
        get no density (Chen's gamma kernel, statsmodels pdf_kernel_asym); it needs smoothness=, as statsmodels has no rule
        for it: table.fit_distribution_to("days", "kernel density", window_shape="gamma", smoothness=20).
        """
        step = "fit_distribution_to"
        example = 'with sdata.get_example("trial"): table.fit_distribution_to("days", "gamma")'
        kernel_options = [n for n, v in (("given=", given), ("smoothness=", smoothness),
                                         ("window_shape=", window_shape)) if v is not None]
        if (kernel_options or isinstance(column, (list, tuple))) and not _d._is_kernel(distribution):
            what = "A list of columns" if isinstance(column, (list, tuple)) else ", ".join(kernel_options)
            raise SimplydataError(f'{what} goes with "kernel density": a named distribution '
                                  'such as "gamma" is fitted to one column.\nFor example:  '
                                  'table.fit_distribution_to(["east", "north"], "kernel density")   (with '
                                  'sdata.get_example("island"))')
        if kernel_options or isinstance(column, (list, tuple)):
            if censored_by is not None or fixed is not None or for_each_group_in is not None:
                raise SimplydataError("A kernel density is made for one group at a time, with no fixed parameter and "
                                      "no censored values; leave out for_each_group_in=, fixed= and censored_by=.")
            from .._kernel_densities import read_window_shape

            shape = read_window_shape(window_shape)
            if isinstance(column, (list, tuple)) or given is not None:
                if shape is not None:
                    raise SimplydataError('window_shape="gamma" is for one column (statsmodels pdf_kernel_asym); a '
                                          "density of several columns has Gaussian kernels.")
                return self._kernel_of_columns(step, column, given, smoothness)
            groups, parts = self._distribution_groups(step, column, None, example)
            values = parts[0][2] if parts else np.asarray([])
            return _d.fit(values, distribution, say=True, column=column, backend=self._frame.implementation,
                          smoothness=smoothness, window_shape=shape)
        if censored_by is not None:
            return self._fit_censored(step, column, distribution, for_each_group_in, fixed, censored_by)
        if for_each_group_in is not None and _d._is_kernel(distribution):
            raise SimplydataError('A kernel density is made for one group at a time: keep its rows first, then '
                                  'table.fit_distribution_to("marks", "kernel density").')
        groups, parts = self._distribution_groups(step, column, for_each_group_in, example)
        backend = self._frame.implementation
        if not groups:
            values = parts[0][2] if parts else np.asarray([])
            return _d.fit(values, distribution, fixed=fixed, say=True, column=column, backend=backend)
        rows, lines, fits = [], [], []
        for key, label, values in parts:
            dist = _d.fit(values, distribution, fixed=fixed, column=column, backend=backend)
            fits.append(dist)
            info = dist._fit_info
            row = {g: k for g, k in zip(groups, key)}
            row.update({"distribution": dist.name, "column": column, **info["row"]})
            rows.append(row)
            lines.append(f"  {label} ({info['rows']} values): {_d._fit_parts(dist)}; log-likelihood "
                         f"{info['log-likelihood']:.1f}, AIC {info['AIC']:.1f}")
        names = " and ".join(f'"{g}"' for g in groups)
        family = fits[0]._family
        title = (family.title if isinstance(family, _d.Family) else f"{family.plain} (SciPy {family})"
                 if getattr(family, "plain", None) else f"SciPy {fits[0].name}")
        article = "an" if title[0].lower() in "aeiou" else "a"
        print(f'Fitted {article} {title} distribution to "{column}" for each {names}:')
        for line in lines[:GROUPS_IN_SENTENCE]:
            print(line)
        if len(lines) > GROUPS_IN_SENTENCE:
            print(f"  ... and {len(lines) - GROUPS_IN_SENTENCE} more (the result table has them all)")
        print(f"Method: maximum likelihood, as {_d._r_fit_text(fits[0])}, for each group. For one group's "
              "distribution (to ask chances), keep its rows first and fit again.")
        if fits[0].name == "normal" and not fits[0]._fit_info["held"].get("standard_deviation"):
            print("Note: the maximum-likelihood standard deviation divides by n, so it is a little smaller than R sd().")
        return self._distribution_rows_table(rows)

    def _kernel_of_columns(self, step, column, given, smoothness):
        """fit_distribution_to(["east", "north"], "kernel density") and fit_distribution_to("y", "kernel density",
        given="x"): statsmodels KDEMultivariate or KDEMultivariateConditional (statsmodels batch 5, 5.3)."""
        from .._kernel_densities import fit_columns

        example = 'table.fit_distribution_to(["east", "north"], "kernel density")'
        columns = [column] if isinstance(column, str) else list(column) if isinstance(column, (list, tuple)) else None
        given_list = [] if given is None else [given] if isinstance(given, str) else (
            list(given) if isinstance(given, (list, tuple)) else None)
        if not columns or given_list is None or not all(isinstance(c, str) for c in [*columns, *given_list]):
            raise SimplydataError(f"{step}() needs the columns (and given=) as names in quotes.\nFor example:  "
                                  f"{example}")
        names = [*columns, *given_list]
        if len(set(names)) < len(names):
            raise SimplydataError("Give each column once: a column cannot be both a column of the density and given=.")
        if not given_list and len(columns) < 2:
            raise SimplydataError(f'One column gives the usual kernel density: table.{step}("{columns[0]}", '
                                  '"kernel density").')
        frame = self._number_frame(step, names).drop_nulls(subset=names)
        values = np.column_stack([frame[c].cast(nw.Float64).to_numpy().astype(float) for c in names])
        keep = ~np.isnan(values).any(axis=1)
        skipped = len(self._frame) - int(keep.sum())
        return fit_columns(values[keep], columns, given_list, smoothness, say=True,
                           backend=self._frame.implementation, skipped=skipped)

    def _fit_censored(self, step, column, distribution, for_each, fixed, censored_by):
        from .more_tests import _yes_no

        example = 'table.fit_distribution_to("days", "weibull", censored_by="still_alive")'
        if for_each is not None:
            raise SimplydataError("censored_by= fits one group; keep its rows first, then fit.\n"
                                  f"For example:  {example}")
        for name, what in ((column, "the column"), (censored_by, "censored_by=")):
            if not isinstance(name, str):
                raise SimplydataError(f"{step}() needs {what} as a name in quotes.\nFor example:  {example}")
        if column == censored_by:
            raise SimplydataError("censored_by= is another column: the yes/no column that says which values are "
                                  "censored.")
        self._need_columns(column, censored_by)
        frame = self._number_frame(step, [column]).drop_nulls(subset=[column, censored_by])
        skipped = len(self._frame) - len(frame)
        if skipped:
            print(f"Note: {skipped} row{'' if skipped == 1 else 's'} with an empty cell in \"{column}\" or "
                  f"\"{censored_by}\" {'was' if skipped == 1 else 'were'} skipped.")
        values = frame[column].cast(nw.Float64).to_numpy().astype(float)
        flags = frame[censored_by].to_list()
        distinct = set(flags)
        if distinct <= {True, False}:
            censored = np.asarray(flags, dtype=bool)
        elif distinct <= {0, 1}:
            censored = np.asarray(flags, dtype=float) == 1
        elif len(distinct) == 2:
            yes, marks, words = _yes_no(censored_by, flags)
            censored = marks == 1
            print(f'Censored rows: those where "{censored_by}" is {words}.')
        else:
            raise SimplydataError(f'censored_by= needs a yes/no column (True/False, 1/0 or two values such as "yes" '
                                  f'and "no"); "{censored_by}" has {len(distinct)} different values.')
        return _d.fit_censored(values, censored, distribution, fixed=fixed, say=True, column=column,
                               backend=self._frame.implementation, censored_by=censored_by)

    # ------------------------------------------------------------------ compare_distributions_for(show=)
    def _distances_between_groups(self, step, column, for_each, show, distributions):
        from scipy import stats

        example = 'table.compare_distributions_for("marks", for_each_group_in="class", show="wasserstein distance")'
        shown = show.strip().lower() if isinstance(show, str) else show
        shown = DISTANCE_SPELLINGS.get(shown, shown)
        self._check_choice(step, "show", shown, DISTANCE_SHOWS)
        if distributions is not DEFAULT_COMPARED and tuple(distributions) != DEFAULT_COMPARED:
            raise SimplydataError(f'show="{shown}" compares the groups\' own values, with no distribution fitted; '
                                  "leave out distributions=.")
        if for_each is None:
            raise SimplydataError(f'show="{shown}" compares groups, so it needs for_each_group_in=.\n'
                                  f"For example:  {example}")
        columns = [column] if isinstance(column, str) else list(column) if isinstance(column, (list, tuple)) else None
        if not columns or not all(isinstance(c, str) for c in columns):
            raise SimplydataError(f"{step}() needs the column (or a list of columns) in quotes.\nFor example:  "
                                  f"{example}")
        if len(columns) > 1 and shown == "energy distance":
            raise SimplydataError('show="energy distance" compares one column; "wasserstein distance" takes a list.')
        groups = self._group_columns(step, for_each, columns)
        frame = self._number_frame(step, columns).drop_nulls(subset=columns)
        skipped = len(self._frame) - len(frame)
        if skipped:
            print(f"Note: {skipped} row{'' if skipped == 1 else 's'} with an empty cell "
                  f"{'was' if skipped == 1 else 'were'} skipped.")
        values = np.column_stack([frame[c].cast(nw.Float64).to_numpy().astype(float) for c in columns])
        keys = [_key(r) for r in frame.select(groups).rows()]
        order = sorted(set(keys), key=lambda k: tuple(_order(v) for v in k))
        _same_label_note(frame, groups)
        if len(order) < 2:
            raise SimplydataError(f'{step}() needs at least 2 groups in {", ".join(groups)}.')
        parts = {k: values[[i for i, key in enumerate(keys) if key == k]] for k in order}
        most = 0
        if shown == "wasserstein distance" and len(columns) > 1:  # memory batch 2: the largest pair of groups first
            sizes = sorted((len(p) for p in parts.values()), reverse=True)
            most = sizes[0] * sizes[1]
            need_memory(step, WASSERSTEIN_ND_BYTES_PER_PAIR * most,
                        f"the n-dimensional Wasserstein distance between the two largest groups ({sizes[0]:,} x "
                        f"{sizes[1]:,} = {most:,} pairs of values, SciPy wasserstein_distance_nd)",
                        "To go on, keep fewer rows in each group first (table.keep_random_rows(..., with_seed=1, "
                        "for_each_group_in=...)), or compare one column at a time, which needs no pairs.")
        rows, lines = [], []
        for i, first in enumerate(order):
            for second in order[i + 1:]:
                a, b = parts[first], parts[second]
                if shown == "energy distance":
                    distance = float(stats.energy_distance(a[:, 0], b[:, 0]))
                elif len(columns) == 1:
                    distance = float(stats.wasserstein_distance(a[:, 0], b[:, 0]))
                else:
                    distance = float(stats.wasserstein_distance_nd(a, b))
                label_a = " / ".join(_say_label(x) for x in first)
                label_b = " / ".join(_say_label(x) for x in second)
                rows.append({"first group": label_a, "second group": label_b, shown: distance,
                             "count in first": len(a), "count in second": len(b)})
                lines.append(f"  {label_a} and {label_b}: {distance:.4g}")
        names = " and ".join(f'"{c}"' for c in columns)
        print(f"The {shown} between the values of {names} of each pair of {', '.join(groups)}:")
        for line in lines[:GROUPS_IN_SENTENCE * 2]:
            print(line)
        if len(lines) > GROUPS_IN_SENTENCE * 2:
            print("  ... (the result table has every pair)")
        how = {"energy distance": ("SciPy energy_distance (Szekely's energy distance: the square root of "
                                   "2E|X - Y| - E|X - X'| - E|Y - Y'|)"),
               "wasserstein distance": ("SciPy wasserstein_distance, the area between the groups' cumulative shares, "
                                        "as R transport::wasserstein1d()") if len(columns) == 1 else
               "SciPy wasserstein_distance_nd, the cheapest way to move one group's points onto the other's"}[shown]
        units = ("in the square root of the values' units" if shown == "energy distance" else
                 "in the units of the values")
        slow = ""
        if shown == "wasserstein distance" and len(columns) > 1 and most >= WASSERSTEIN_ND_SLOW_PAIRS:
            slow = (f" With {most:,} pairs of values in the largest pair of groups, each pair of groups takes a minute "
                    "or more (one linear programme each).")
        print(f"Method: {how}. 0 means the same values; bigger means further apart, {units}.{slow}")
        return self._distribution_rows_table(rows)

    # ------------------------------------------------------------------ compare_distributions_for
    @friendly(renamed={"for_each": "for_each_group_in", "between": "for_each_group_in"})
    def compare_distributions_for(self: _Same, column=None, distributions=DEFAULT_COMPARED, for_each_group_in=None,
                                  show=None) -> _Same:
        """Fit several distributions to a column and rank them by AIC (smaller is better).

        table = sdata.get_example("shop")
        table.compare_distributions_for("sales")
        distributions=("normal", "lognormal", "gamma", "weibull") by default. Each is fitted by
        maximum likelihood (as fit_distribution_to); the result table has one row per
        distribution with its values, log-likelihood, AIC, BIC, the AIC difference from the
        best, and the Anderson-Darling, Kolmogorov-Smirnov and Cramer-von Mises statistics, as
        R fitdistrplus::gofstat(). An AIC difference below 2 is too small to choose between them.
        show="wasserstein distance" compares the groups' own values instead, with no
        distribution fitted: the distance between the values of each pair of for_each_group_in= groups, how much
        of the values must move how far to turn one group into the other (in the column's units; SciPy
        wasserstein_distance, or wasserstein_distance_nd for a list of columns). show="energy distance" gives the
        energy distance (SciPy energy_distance). One row per pair of groups.
          table = sdata.get_example("marks")
          table.keep_rows_where("subject", is_equal_to="Maths")
          table.compare_distributions_for("marks", for_each_group_in="class", show="wasserstein distance")
        """
        step = "compare_distributions_for"
        if show is not None:
            return self._distances_between_groups(step, column, for_each_group_in, show, distributions)
        example = 'with sdata.get_example("trial"): table.compare_distributions_for("days")'
        if isinstance(distributions, str):
            distributions = [distributions]
        groups, parts = self._distribution_groups(step, column, for_each_group_in, example)
        rows, sentences = [], []
        for key, label, values in parts:
            ranked, notes = _d.compare_fits(values, distributions, column=column)
            for note in notes:
                sentences.append(note if not groups else f"  {label}: {note}")
            sentence = _d._ranking_sentence(ranked)
            sentences.append(sentence if not groups else f"  {label} ({len(values)} values): {sentence}")
            for r in ranked:
                row = {g: k for g, k in zip(groups, key)}
                row.update({c: r[c] for c in _d.COMPARE_COLUMNS})
                rows.append(row)
        if groups:
            names = " and ".join(f'"{g}"' for g in groups)
            print(f'Distributions of "{column}" ranked by AIC for each {names} (smaller is better):')
            shown = [s for s in sentences]
            for line in shown[:GROUPS_IN_SENTENCE * 2]:
                print(line)
            if len(parts) > GROUPS_IN_SENTENCE:
                print("  ... (the result table has every group)")
        else:
            for line in sentences:
                print(line)
        print("A difference below 2 is too small to choose between them. Method: maximum likelihood for each, "
              "ranked by AIC, as R fitdistrplus::gofstat().")
        return self._distribution_rows_table(rows)

    # ------------------------------------------------------------------ values below a detection limit
    @friendly
    def find_likely_values_below_limit_of(self: _Same, column=None, flagged_in=None) -> _Same:
        """Likely values for the readings reported only as "below the limit" (regression on order statistics, ROS).

        table = sdata.table({"arsenic": [1.0, 1.0, 2.0, 3.1, 2.0, 5.2, 7.4, 1.0, 9.9, 4.3],
                             "below_limit": [True, True, True, False, True, False, False, True, False, False]})
        table.find_likely_values_below_limit_of("arsenic", flagged_in="below_limit")
        Values reported as below a detection limit (<LOD, n.d.) hold the limit itself in the column, and
        flagged_in= is a True/False column that is True for them. The measured values are fitted on a normal
        probability plot of their logs, and each value below a limit gets a likely value from that line
        (Helsel 2005): statsmodels impute_ros with its defaults, as R NADA::ros(). With fewer than 2 measured
        values or more than 80 % below a limit, statsmodels uses half the limit instead, and the printout says
        so. A value below a limit that is higher than every measured value is left out by statsmodels.
        Gives back statsmodels' own result: a new table with one column of the values, in the order statsmodels
        gives them (the values below a limit first, then the measured ones, each part from small to large; in
        the order of the rows when it uses half the limit). The values are not put back into the rows of the table, because ROS gives likely values for
        the set, not for each row. Use them for the average and the spread of the whole set, not in a test: the values
        below the limit were not
        measured but read off a line, and a test would take them as measured and be too sure of its answer.
          likely = table.find_likely_values_below_limit_of("arsenic", flagged_in="below_limit")
          average = likely.find_average_of("arsenic")
        """
        import pandas as pd
        from statsmodels.imputation.ros import impute_ros

        step = "find_likely_values_below_limit_of"
        example = 'table.find_likely_values_below_limit_of("arsenic", flagged_in="below_limit")'
        for name, what in ((column, "the column"), (flagged_in, "flagged_in=")):
            if not isinstance(name, str):
                raise SimplydataError(f"{step}() needs {what} as a name in quotes.\nFor example:  {example}")
        if column == flagged_in:
            raise SimplydataError("flagged_in= is another column: the True/False column that is True for the values "
                                  f"below the limit.\nFor example:  {example}")
        self._need_columns(column, flagged_in)
        frame = self._number_frame(step, [column]).drop_nulls(subset=[column, flagged_in])
        skipped = len(self._frame) - len(frame)
        if skipped:
            print(f"Note: {skipped} row{'' if skipped == 1 else 's'} with an empty cell in \"{column}\" or "
                  f"\"{flagged_in}\" {'was' if skipped == 1 else 'were'} skipped.")
        flags = frame[flagged_in].to_list()
        if not all(isinstance(f, (bool, np.bool_)) for f in flags):
            raise SimplydataError(f'flagged_in= needs a True/False column; "{flagged_in}" holds other values. Make '
                                  f'one first, for example table.add_column("{flagged_in}_flag", ...) with True for '
                                  "the values below the limit.")
        values = frame[column].cast(nw.Float64).to_numpy().astype(float)
        below = np.asarray(flags, dtype=bool)
        if (values <= 0).any():
            raise SimplydataError(f'"{column}" needs values above 0: ROS works on their logs (a limit of 0 or a '
                                  "negative reading cannot be logged).")
        n, k = len(values), int(below.sum())
        if k == 0:
            raise SimplydataError(f'No value of "{column}" is flagged as below the limit in "{flagged_in}", so there '
                                  "is nothing to estimate.")
        found = impute_ros(pd.Series(values), pd.Series(below), as_array=False)
        dropped = n - len(found)
        substitution = (n - k) < 2 or k / n > 0.8  # statsmodels' own rule (min_uncensored=2, max_fraction_censored)
        print(f'Likely values for the {k} of {n} values of "{column}" flagged as below the limit in "{flagged_in}".')
        if substitution:
            print(f"With {n - k} measured value{'' if n - k == 1 else 's'} ({round(100 * k / n)} % below a limit), statsmodels "
                  "does not fit a line: each value below a limit becomes half its limit (its "
                  "substitution_fraction=0.5).")
        else:
            print("Method: regression on order statistics (Helsel 2005), statsmodels impute_ros with its defaults: "
                  "the logs of the measured values fitted against their normal plotting positions (Hirsch-Stedinger), "
                  "and each value below a limit read from that line, as R NADA::ros().")
        if dropped:
            print(f"Note: statsmodels left out {dropped} value{'' if dropped == 1 else 's'} below a limit that is "
                  "higher than every measured value.")
        order = ("in the order of the rows" if substitution else
                 "the values below a limit first, then the measured ones, each part from small to large")
        print(f"The values come back as statsmodels gives them ({order}), not put back into rows: ROS gives likely "
              "values for the set, for the average and the spread, not for tests.")
        out = nw.from_dict({column: np.asarray(found["final"], dtype=float)}, backend=self._frame.implementation)
        return self._new_table(out)
