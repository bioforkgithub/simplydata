"""Table words for regular time steps: table.add_missing_dates(...) and table.add_smoothed_column(...).

add_missing_dates is glue on pandas dates (simplydata._dates): it lists the dates a regular run
would have and adds a row for each one that is not there (as pandas reindex / Polars upsample).
add_smoothed_column hands each series to simplydata._smoothing (SciPy, statsmodels, pandas, or R
runmed for the running median).
"""

from __future__ import annotations

from .._typing import _Same

import narwhals as nw
import numpy as np

from .. import _dates, _zone_clock
from .._errors import SimplydataError, friendly

STEP_NAMES = ((1 / 86400, "second"), (1 / 1440, "minute"), (1 / 24, "hour"), (1, "day"), (7, "week"))


def _common_every(days: np.ndarray):
    """The most common step between dates, as (count, unit)."""
    steps = np.round(days, 9)
    values, counts = np.unique(steps[steps > 0], return_counts=True)
    if not len(values):
        raise SimplydataError("add_missing_dates() needs at least two different dates to see the step; give every=.")
    step = float(values[np.argmax(counts)])
    if 28 <= step <= 31:
        return 1, "month"
    if 89 <= step <= 92:
        return 1, "quarter"
    if 365 <= step <= 366:
        return 1, "year"
    for size, unit in reversed(STEP_NAMES):
        count = step / size
        if count >= 1 and abs(count - round(count)) < 1e-6:
            return int(round(count)), unit
    raise SimplydataError("The dates have no regular step that simplydata can name; give every=, such as "
                          'every="day".')


class TimeStepWords:
    @friendly(renamed={"for_each": "for_each_group_in"})
    def add_missing_dates(self: _Same, column=None, every=None, for_each_group_in=None, between=None,
                          with_the=None) -> _Same:
        """Add a row for every date that is missing from a regular run of dates (other cells empty).

        table = sdata.get_example("river")
        table.add_missing_dates("date", every="day", for_each_group_in="station")
        every= is the step ("day", "week", "month", "hour", "15 minutes" ...); without it, the most
        common step between the dates, printed. for_each_group_in= fills each group's own run (the group's
        value is copied into the new rows). between=["2024-01-01", "2025-12-31"] also adds rows before
        the first and after the last date. The new rows have empty cells: fill them next with
        table.fill_empty_cells_in(..., with_the="line between neighbours", sorted_by=..., for_each_group_in=...).
        The table comes back sorted by the groups and the dates. As pandas reindex / Polars upsample;
        R merge(data.frame(date = seq(...)), x, all.x = TRUE). A column with a time zone is stepped on
        its own clock as Polars reads it: local clock times before 1970 follow the main world time-zone
        data (IANA), the same on every computer. Undo with table.undo().
        with_the="nearest" fills the other cells of each new row from the nearest date of its group, the later
        date when two are as near (pandas resample().nearest(), reindex(method="nearest")):
          table.add_missing_dates("date", every="day", for_each_group_in="station", with_the="nearest")
        """
        import pandas as pd

        step_name = "add_missing_dates"
        example = 'table.add_missing_dates("date", every="day", for_each_group_in="station")'
        self._need_name(step_name, "the date column", column, example)
        self._need_columns(column)
        if not self._frame.schema[column].is_temporal():
            raise SimplydataError(f'"{column}" does not hold dates. Make dates first: table.turn_into_dates("{column}").')
        groups = self._group_columns(step_name, for_each_group_in, [column]) if for_each_group_in is not None else []
        if with_the is not None and (not isinstance(with_the, str) or with_the.strip().lower() != "nearest"):
            raise SimplydataError('with_the= on add_missing_dates is "nearest": the new rows take the values of the '
                                  'nearest date. Other ways to fill come next with table.fill_empty_cells_in(...).')
        native = self._frame.to_pandas()
        if not len(native):
            raise SimplydataError("add_missing_dates() needs a table with rows: this table has none.")
        if native[column].isna().any():
            raise SimplydataError(f'"{column}" has empty cells; remove those rows or fill them first.')
        given = None if every is None else _dates.read_every(every, step_name)
        if between is not None:
            if not (isinstance(between, (list, tuple)) and len(between) == 2):
                raise SimplydataError('between= needs the first and last date, such as between=["2024-01-01", '
                                      '"2025-12-31"].')
            between = [_dates.read_date(v, "between", step_name) for v in between]
        zone = _zone_clock.zone_of(self._frame, column)
        if zone is None:
            new_rows, counts, shown_every = self._missing_dates(native, column, groups, given, between)
        else:
            # A column with a time zone: Polars reads its clock on both engines (simplydata._zone_clock), so local
            # clock times before 1970 follow the main world time zone data (IANA), the same on every computer.
            # Days, weeks, months and years are stepped on the zone's clock times and placed back in the zone;
            # hours, minutes and seconds are stepped on the UTC clock, so a summer-time change neither adds an hour
            # that never happens nor repeats one.
            on_clock = native.assign(**{column: _zone_clock.wall_clock(self._frame, column).set_axis(native.index)})
            new_rows, counts, shown_every = self._missing_dates(
                on_clock, column, groups, given, _zone_clock.between_on_clock(between, zone, utc=False))
            if shown_every[1] in ("second", "minute", "hour"):
                in_utc = native.assign(**{column: native[column].dt.tz_convert("UTC")})
                new_rows, counts, shown_every = self._missing_dates(
                    in_utc, column, groups, given, _zone_clock.between_on_clock(between, zone, utc=True))
                for row in new_rows:
                    row[column] = row[column].tz_convert(zone)
            elif new_rows:
                placed = _zone_clock.place_on_clock(pd.Series([row[column] for row in new_rows]), zone,
                                                    ambiguous="earliest", non_existent="null")
                if placed.isna().any():
                    raise SimplydataError(f'A date to add to "{column}" never happens on the {zone} clock (the '
                                          f"summer-time change skips it). Give every= in hours instead.")
                for row, stamp in zip(new_rows, placed):
                    row[column] = stamp
        total = sum(n for _, n in counts)
        unit_words = _dates.every_words(*shown_every)
        plural = (unit_words if total == 1 else (_dates.UNITS[shown_every[1]] if shown_every[0] == 1 else
                                                    f"steps of {unit_words}"))
        each = ""
        if groups and total:
            each = " (" + ", ".join(f"{n} for {label}" for label, n in counts) + ")"
        source = "" if every is not None else f" (every {unit_words}: the most common step)"
        added = pd.DataFrame(new_rows, columns=[column, *groups]) if new_rows else None
        if added is not None and with_the is not None:
            added = self._nearest_values(native, added, column, groups)
        frame = self._frame
        if added is not None:
            if frame.implementation.is_polars():
                import polars as pl

                schema = frame.to_native().schema
                extra = pl.from_pandas(added).with_columns(pl.col(c).cast(schema[c]) for c in added.columns)
                native_new = pl.concat([frame.to_native(), extra], how="diagonal_relaxed")
                native_new = native_new.sort([*groups, column], maintain_order=True)
            else:
                native_new = pd.concat([frame.to_native(), added], ignore_index=True)
                native_new = native_new.sort_values([*groups, column], kind="stable").reset_index(drop=True)
            frame = nw.from_native(native_new, eager_only=True)
        if total and with_the is not None:
            print(f'Added {total} missing {plural} to "{column}"{each}{source}; the other cells of each new row are '
                  "those of the nearest date" + (" of its group" if groups else "") + " (the later one when two are "
                  "as near; pandas resample().nearest()).")
        elif total:
            print(f'Added {total} missing {plural} to "{column}"{each}{source}; the new rows have empty cells. '
                  f'Fill them next: table.fill_empty_cells_in("<column>", with_the="line between neighbours", '
                  f'sorted_by="{column}"' + (f', for_each_group_in="{groups[0]}"' if len(groups) == 1 else "") + ").")
        else:
            print(f'No dates were missing from "{column}"{source}.')
        return self._change(f'add {total} missing dates to "{column}"', frame)

    @staticmethod
    def _nearest_values(native, added, column, groups):
        """with_the="nearest": the other cells of each new row from the nearest date of its group (pandas
        reindex(method="nearest"), what resample().nearest() does; pandas takes the later date of a tie)."""
        import pandas as pd

        others = [c for c in native.columns if c not in (column, *groups)]
        if not others:
            return added
        parts = []
        new_parts = added.groupby(groups, sort=False, dropna=False) if groups else [((), added)]
        def same(key):  # an empty group (NaN, None) matches itself: NaN != NaN would lose it
            return tuple(None if pd.isna(v) else v for v in (key if isinstance(key, tuple) else (key,)))

        old = {same(k): part for k, part in native.groupby(groups, sort=False, dropna=False)} if groups else \
            {(): native}
        for key, new in new_parts:
            part = old[same(key)]
            source = part.set_index(column)[others].sort_index()
            filled = source.reindex(pd.DatetimeIndex(new[column]), method="nearest")
            parts.append(pd.concat([new.reset_index(drop=True), filled.reset_index(drop=True)], axis=1))
        return pd.concat(parts, ignore_index=True)

    @staticmethod
    def _missing_dates(native, column, groups, given, between):
        """The rows to add (one dict each), the count for each group and the step, worked out on a pandas copy of
        the table whose date column has no time zone (or is on the UTC clock)."""
        import pandas as pd

        if between is not None:
            low, high = between
            if high < low:
                raise SimplydataError("between= needs the earlier date first.")
        parts = native.groupby(groups, sort=True, dropna=False) if groups else [((), native)]
        new_rows, counts, shown_every = [], [], None
        for key, part in parts:
            key = key if isinstance(key, tuple) else (key,)
            when = pd.DatetimeIndex(part[column]).sort_values()
            label = " / ".join(map(str, key)) if groups else ""
            if when.duplicated().any():
                twice = when[when.duplicated()][0]
                where = f" for {label}" if label else ""
                raise SimplydataError(f'{int(when.duplicated().sum())} rows have the same date{where}, such as '
                                      f"{_dates._shown(twice)}. Remove the repeats (remove_duplicate_rows) or "
                                      "summarise them first.")
            count, unit = given or _common_every(np.asarray((when[1:] - when[:-1]).total_seconds(), dtype=float) / 86400)
            shown_every = (count, unit)
            # a run of month ends (2023-04-30, 2023-05-31, ...) stays on month ends
            ends = unit in ("month", "quarter", "year") and _dates.all_month_ends(when)
            first, last = (when[0], when[-1]) if between is None else (min(low, when[0]), max(high, when[-1]))
            if between is not None and low < when[0]:
                # step back from the first reading so the run keeps its rhythm
                k = 0
                while _dates.step_after(when[0], count, unit, k - 1, ends) >= low:
                    k -= 1
                first = _dates.step_after(when[0], count, unit, k, ends)
            run = pd.DatetimeIndex(_dates.date_steps(first, count, unit, to=last, month_end=ends))
            if between is not None:
                run = run[(run >= low) & (run <= high)].union(when)
            off_step = when.difference(run)
            if len(off_step):
                raise SimplydataError(f'"{column}" has dates that do not fall on the every="{_dates.every_words(count, unit)}" '
                                      f"steps, such as {_dates._shown(off_step[0])}. Give another every=.")
            missing = run.difference(when)
            counts.append((label, len(missing)))
            for stamp in missing:
                row = {column: stamp}
                row.update(dict(zip(groups, key)))
                new_rows.append(row)
        return new_rows, counts, shown_every

    def _kernel_smoothed_column(self, step_name, name, from_column, sorted_by, for_each_group_in, others,
                                smoothness=None):
        """add_smoothed_column(test_method="kernel", sorted_by="x"): statsmodels KernelReg (local linear, reg_type="ll",
        its default, and its default bandwidth by least-squares cross-validation, bw="cv_ls"). Each row gets the fitted
        value at its own "x"; each group of for_each_group_in= is fitted on its own (statsmodels batch 5, 5.5).
        smoothness= is the bandwidth itself, KernelReg(bw=[smoothness]), in the units of sorted_by=, as on the kernel
        density of fit_distribution_to (coordinator's decision 2026-12-03, the siblings' option)."""
        import warnings

        from statsmodels.nonparametric.kernel_regression import KernelReg

        example = ('table.add_smoothed_column("days_smoothed", from_column="days", test_method="kernel", '
                   'sorted_by="age")')
        given = [n for n, v in others if v]
        if given:
            mine = (f'table.add_smoothed_column("{name}", from_column="{from_column}", test_method="kernel", '
                    f'sorted_by="{sorted_by}")' if isinstance(sorted_by, str) else example)
            raise SimplydataError(f'test_method="kernel" takes from_column=, sorted_by=, smoothness= and '
                                  f'for_each_group_in=; leave '
                                  f"out {', '.join(given)}.\nFor example:  {mine}")
        if not isinstance(sorted_by, str):
            raise SimplydataError('test_method="kernel" smooths "from_column" against the numbers of sorted_by= (its x): '
                                  f"give sorted_by= a number column.\nFor example:  {example}")
        if sorted_by == from_column:
            raise SimplydataError(f'"{sorted_by}" cannot be both sorted_by= and the column to smooth.')
        if smoothness is not None and (isinstance(smoothness, bool) or not isinstance(smoothness, (int, float))
                                       or not np.isfinite(smoothness) or smoothness <= 0):
            raise SimplydataError(f'smoothness= with test_method="kernel" is the bandwidth (how far the weights of '
                                  f'each row reach, in the units of "{sorted_by}"; bigger is smoother): a number above '
                                  f"0, not {smoothness!r}.\nFor example:  table.add_smoothed_column(\"{name}\", "
                                  f'from_column="{from_column}", test_method="kernel", sorted_by="{sorted_by}", '
                                  "smoothness=5)")
        self._need_columns(from_column, sorted_by)
        frame = self._frame
        for column in (from_column, sorted_by):
            if not frame.schema[column].is_numeric():
                raise SimplydataError(f'test_method="kernel" needs numbers in "{column}".\nFor example:  {example}')
        y = frame[from_column].cast(nw.Float64).to_numpy().astype(float)
        x = frame[sorted_by].cast(nw.Float64).to_numpy().astype(float)
        if np.isnan(x).any():
            raise SimplydataError(f'"{sorted_by}" has empty cells, so those rows have no x. Fill or remove them first.')
        groups = (self._group_columns(step_name, for_each_group_in, [from_column, sorted_by])
                  if for_each_group_in is not None else [])
        keys = [tuple(r) for r in frame.select(groups).rows()] if groups else [()] * len(y)
        filled = np.full(len(y), np.nan)
        bandwidths = []
        for key in sorted(set(keys), key=lambda k: tuple((str(type(v)), v) for v in k)):
            rows = np.asarray([i for i, k in enumerate(keys) if k == key])
            rows = rows[~np.isnan(y[rows])]
            label = f" for {' / '.join(str(v) for v in key)}" if groups else ""
            if len(rows) < 3 or np.ptp(x[rows]) == 0:
                raise SimplydataError(f'test_method="kernel" needs at least 3 rows with a value and different values of '
                                      f'"{sorted_by}"{label}.')
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                with np.errstate(all="ignore"):
                    model = (KernelReg(y[rows], x[rows], var_type="c") if smoothness is None else
                             KernelReg(y[rows], x[rows], var_type="c", bw=[float(smoothness)]))
                    fitted = model.fit(data_predict=x[rows])[0]
            filled[rows] = np.asarray(fitted, dtype=float)
            bandwidths.append(float(np.atleast_1d(model.bw)[0]))
        each = f", for each {', '.join(groups)}" if groups else ""
        shown_bw = ", ".join(f"{b:.4g}" for b in bandwidths)
        replaced = f' (replaced the column "{name}")' if name in self._columns else ""
        print(f'Smoothed "{from_column}" against "{sorted_by}" by kernel regression (a weighted average of nearby '
              f'values, nearer counting more: a local straight line, statsmodels reg_type="ll"){each}. Added '
              f'"{name}"{replaced}.')
        if smoothness is not None:
            print(f"Method: statsmodels KernelReg, Gaussian kernel, the bandwidth given (smoothness={smoothness}, "
                  f'statsmodels bw=[{float(smoothness):g}]): {shown_bw} in the units of "{sorted_by}" (R np::npreg(bws =) '
                  "does the same job). Leave out smoothness= to let cross-validation choose it.")
        else:
            print(f"Method: statsmodels KernelReg, Gaussian kernel, the bandwidth chosen by least-squares cross-validation "
                  f'(bw="cv_ls", its default): {shown_bw} (in the units of "{sorted_by}"; R np::npreg() does the same '
                  "job). A very large bandwidth means the cross-validation preferred one straight line through all the "
                  "rows; smoothness= sets the bandwidth yourself.")
        if smoothness is None and any(b <= 0 for b in bandwidths):
            print("Note: statsmodels' cross-validation gave a bandwidth of 0 or below, which means it found no smoothing "
                  "better than following the values; the column is close to the values themselves.")
        base = nw.maybe_reset_index(self._frame)
        column = nw.new_series(name, [None if np.isnan(v) else float(v) for v in filled], nw.Float64,
                               backend=base.implementation)
        return self._change(f'add smoothed column "{name}"', base.with_columns(column))

    @friendly(renamed={"method": "test_method", "for_each": "for_each_group_in", "degree": "of_degree"})
    def add_smoothed_column(self: _Same, name=None, from_column=None, test_method="moving average", window=5, sorted_by=None,
                            for_each_group_in=None, ends=None, weights=None, of_degree=None, newest_weight=None, width=None,
                            smoothness=None, alpha=None, span=None, half_life=None, com=None, interval=None) -> _Same:
        """Add a smoothed copy of a column: each value becomes a summary of its neighbours in time.

        table = sdata.get_example("sensor")
        table.add_smoothed_column("signal_smoothed", from_column="signal", test_method="savitzky-golay", window=11, sorted_by="time")
        The methods and their options are those of
        numbers.smooth: "moving average" (weights=, ends=), "median" (R runmed, needs simplydata[r]),
        "savitzky-golay" (of_degree=), "exponential" (newest_weight=), "gaussian" (width=), "lowess" and
        "spline" (smoothness=; these two use the sorted_by values as x and allow uneven steps and empty
        cells), "whittaker" (smoothness=) or "wiener". The other methods need evenly spaced readings
        (sorted_by=) and no empty cells. for_each_group_in= smooths each group on its own. Undo with table.undo().
        test_method="loess" is R stats::loess() itself (needs R): a local curve of degree 2 through the
        nearest smoothness=0.75 of the readings (not lowess, which fits local straight lines with
        robustness steps); interval=95 adds two more columns, the ends of its 95 % confidence band.
        test_method="kernel" is kernel regression, a field term: a weighted average of nearby values, nearer counting
        more (statsmodels KernelReg: a local straight line with a Gaussian kernel, the bandwidth chosen by
        cross-validation, or smoothness= the bandwidth itself in the units of sorted_by=). sorted_by= is its x, any
        number column, with repeats allowed and uneven steps:
          table = sdata.get_example("trial")
          table.add_smoothed_column("days_smoothed", from_column="days", test_method="kernel", sorted_by="age")
        """
        from .. import _smoothing
        from .._time_axis import need_filled, need_regular, series_of

        step_name = "add_smoothed_column"
        example = 'table.add_smoothed_column("signal_smoothed", from_column="signal", window=11, sorted_by="time")'
        self._need_name(step_name, "the column to smooth (from_column=)", from_column, example)
        if isinstance(test_method, str) and test_method.strip().lower() == "kernel":  # statsmodels batch 5, 5.5
            if name is None:
                name = f"{from_column}_smoothed"
            if not isinstance(name, str) or not name.strip():
                raise SimplydataError(f"{step_name}() needs name= as the new column's name.\nFor example, {example}")
            if name == from_column:
                raise SimplydataError(f'"{name}" is the column to smooth; give the new column another name.')
            others = [("window=", window != 5), ("ends=", ends is not None), ("weights=", weights is not None),
                      ("of_degree=", of_degree is not None), ("newest_weight=", newest_weight is not None),
                      ("width=", width is not None),
                      ("alpha=", alpha is not None), ("span=", span is not None), ("half_life=", half_life is not None),
                      ("com=", com is not None), ("interval=", interval is not None)]
            return self._kernel_smoothed_column(step_name, name, from_column, sorted_by, for_each_group_in, others,
                                                smoothness)
        try:
            chosen = _smoothing.read_method(test_method, step_name)
        except SimplydataError:
            from .._errors import choice_error

            raise choice_error(step_name, "test_method", test_method, [*_smoothing.METHODS, "kernel"]) from None
        if name is None:
            name = f"{from_column}_smoothed"
        if not isinstance(name, str) or not name.strip():
            raise SimplydataError(f"{step_name}() needs name= as the new column's name.\nFor example, {example}")
        replaced = [name] if name in self._columns else []  # run again: replaced, as pandas df[name] = ...
        if name == from_column:
            raise SimplydataError(f'"{name}" is the column to smooth; give the new column another name (the step reads '
                                  "that column, so it is never replaced).")
        if interval is not None:
            if chosen != "loess":
                raise SimplydataError(f'interval= (a confidence band) goes with test_method="loess", not "{chosen}".\n'
                                      'For example table.add_smoothed_column("trend", from_column="signal", '
                                      'sorted_by="time", test_method="loess", interval=95)')
            if isinstance(interval, bool) or not isinstance(interval, (int, float)) or not 50 <= interval < 100:
                raise SimplydataError("interval= is the confidence level in percent, for example interval=95.")
            band = [f"{name} {interval:g} % CI low", f"{name} {interval:g} % CI high"]
            replaced += [c for c in band if c in self._columns]
        series = series_of(self, from_column, sorted_by, for_each_group_in, step_name, example)
        filled = np.full(len(self._frame), np.nan)
        lows, highs = np.full(len(self._frame), np.nan), np.full(len(self._frame), np.nan)
        got = None
        extra = {"interval": interval} if chosen == "loess" else {}
        for one in series:
            if chosen not in ("lowess", "loess", "spline"):
                need_filled(one, from_column, step_name, sorted_by)
                if sorted_by is not None:
                    need_regular(one, step_name, sorted_by)
            got = _smoothing.smooth(one.values, chosen, window, ends, times=one.times, step_name=step_name,
                                    weights=weights, of_degree=of_degree, newest_weight=newest_weight, width=width,
                                    smoothness=smoothness, alpha=alpha, span=span, half_life=half_life, com=com,
                                    **extra)
            filled[one.rows] = got.values
            if got.low is not None:
                lows[one.rows], highs[one.rows] = got.low, got.high
        groups = self._group_columns(step_name, for_each_group_in, [from_column]) if for_each_group_in is not None else []
        each = f", for each {', '.join(groups)}" if groups else ""
        order = f' in order of "{sorted_by}"' if sorted_by else ""
        band_text = "" if interval is None else f' with its {interval:g} % confidence band ("{band[0]}", "{band[1]}")'
        added = f'"{name}"{band_text}'
        again = (f' (replaced the column{"s" * (len(replaced) > 1)} {", ".join(chr(34) + c + chr(34) for c in replaced)})'
                 if replaced else "")
        print(f'Smoothed "{from_column}" with {got.sentence}{each}{order}. Added {added}{again}.')
        print(f"Method: as R {got.r_call}" + (f"; the band is predict(m, se = TRUE)$fit +/- t x se.fit, with t from "
                                               "loess's own degrees of freedom (as R's predict.loess intervals)."
                                               if interval is not None else "."))
        base = nw.maybe_reset_index(self._frame)
        columns = [nw.new_series(name, [None if np.isnan(v) else float(v) for v in filled], nw.Float64,
                                 backend=base.implementation)]
        if interval is not None:
            for label, values in zip(band, (lows, highs)):
                columns.append(nw.new_series(label, [None if np.isnan(v) else float(v) for v in values], nw.Float64,
                                             backend=base.implementation))
        return self._change(f'add smoothed column "{name}"', base.with_columns(*columns))
