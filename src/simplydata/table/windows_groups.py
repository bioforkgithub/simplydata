"""Batch 30 (approved by Manish 2026-11-28): the pandas and Polars completion for windows and groups.

  add_running_column(show=...)              the rest of the summaries of the rows so far (pandas expanding())
  by_running= on the running and rolling words   your own function on the rows so far or on each window
                                            (pandas expanding().apply, rolling().apply; Polars cumulative_eval,
                                            rolling_map)
  add_rolling_column(show="rank", ...)      first, last, count of different values, rank and standard error of each
                                            window (pandas rolling(); Polars rolling_rank, rolling_rank_by)
  add_rolling_column(window_shape="hann")   a weighted window (pandas rolling(win_type=) with SciPy's windows)
  add_rolling_column(weights="exponential") exponentially weighted spread, variance, total, correlation and
                                            covariance (pandas ewm(); Polars ewm_std, ewm_var, ewm_sum, ewm_sum_by)
  needs_at_least=                           the fewest values before an answer (pandas min_periods, Polars
                                            min_samples)
  add_running_column(across=[...])          a running total from left to right across columns (pandas
                                            cumsum(axis=1); Polars cum_sum_horizontal, cum_fold, cum_reduce)
  run_on_each_group(my_function, ...)       your own function on each group's rows (pandas groupby().apply; Polars
                                            group_by().map_groups)

The parent library does every sum: these helpers check the input, hand it to pandas or Polars, and word the result.
"""

from __future__ import annotations

import math
import numbers

import narwhals as nw

from .._errors import SimplydataError, answer_lines_hidden, friendly
from .._errors import SimplydataValueError
from .._typing import _Same

# add_rolling_column(weights="exponential", show=): the summaries pandas ewm() and Polars ewm_* give
EXPONENTIAL_SHOWS = ("standard deviation", "variance", "total", "correlation", "covariance")
# empty_cells= with weights="exponential": pandas ewm(ignore_na=), Polars ewm_*(ignore_nulls=)
EXPONENTIAL_EMPTY = {"keep": False, "leave out": True}
# window_shape= on add_rolling_column: the summaries pandas rolling(win_type=) gives
SHAPED_SHOWS = ("average", "total", "variance", "standard deviation")
# add_running_column(across=, show=): pandas cumsum / cumprod / cummin / cummax along each row (axis=1)
ACROSS_SHOWS = {"total": "cumsum", "product": "cumprod", "smallest": "cummin", "biggest": "cummax"}


def function_name(function) -> str:
    name = getattr(function, "__name__", "your function")
    return "your function" if name == "<lambda>" else f"{name}()"


def check_function(function, option, example):
    if isinstance(function, str) or not callable(function):
        raise SimplydataError(f"{option}= needs the function itself: its name without quotes and without brackets.\n"
                              + example)


def window_function(function, step, example):
    """by_running= on the running and rolling words: the function pandas rolling().apply(raw=True) calls. It gets the
    window's filled values as NumPy numbers (empty cells left out; values.mean(), sum(values) and len(values) work,
    as pandas raw=True hands a NumPy array; real-chains replay, row 199) and must give back one number."""
    import numpy as np

    check_function(function, "by_running", example)
    fname = function_name(function)

    def call(window):
        window = np.asarray(window, dtype=float)
        values = window[~np.isnan(window)]
        try:
            result = function(values)
        except Exception as error:  # noqa: BLE001 - the user's own code, said in words
            raise SimplydataError(f"{fname} stopped on the values {values[:8].tolist()}"
                                  f"{' ...' if len(values) > 8 else ''}:\n"
                                  f"  {type(error).__name__}: {error}\n"
                                  "It gets the filled values of each window as NumPy numbers.") from None
        if result is None:
            return math.nan
        if isinstance(result, np.generic) and not isinstance(result, np.bool_):  # values.mean() gives NumPy's own
            result = result.item()
        if isinstance(result, bool) or not isinstance(result, numbers.Real):
            raise SimplydataError(f"{fname} should give back one number for each window, but it gave back a "
                                  f"{type(result).__name__}.\n{example}")
        return float(result)

    return call, fname


def check_needs_at_least(needs_at_least, window=None):
    """needs_at_least= (pandas min_periods, Polars min_samples): a whole number from 1, at most the window's rows."""
    if needs_at_least is None:
        return None
    if isinstance(needs_at_least, bool) or not isinstance(needs_at_least, numbers.Integral) or needs_at_least < 1:
        raise SimplydataError("needs_at_least= is the fewest filled values before an answer, a whole number such as "
                              "needs_at_least=3.")
    if window is not None and needs_at_least > window:
        raise SimplydataError(f"needs_at_least={needs_at_least} is more than the window of {window} rows can hold; "
                              f"give needs_at_least={window} or less.")
    return int(needs_at_least)


def read_window_shape(window_shape, show, window, step):
    """window_shape= on add_rolling_column: (pandas win_type, its options, words). A SciPy window name, as
    sdata.make_window_shape takes it: "hann", "triangle", or ("gaussian", 2) with the window's own number."""
    import inspect

    from scipy.signal import windows

    if show not in SHAPED_SHOWS:
        raise SimplydataError(f'window_shape= goes with show="average", "total", "variance" or "standard deviation" '
                              f'(pandas rolling(win_type=)), not show="{show}".')
    if isinstance(window, str):
        raise SimplydataError(f'window_shape= goes with a window of rows, such as window=5, not window="{window}".')
    given = window_shape if isinstance(window_shape, (tuple, list)) else (window_shape,)
    name = given[0]
    if not isinstance(name, str):
        raise SimplydataError('window_shape= is the name of a window in quotes, such as window_shape="hann", or a '
                              'name and its number, such as window_shape=("gaussian", 2).')
    plain = {"triangle": "triang", "triangular": "triang", "hanning": "hann", "gauss": "gaussian"}.get(
        name.strip().lower(), name.strip().lower())
    maker = getattr(windows, plain, None)
    if maker is None or plain.startswith("_") or not callable(maker) or plain in ("get_window", "dpss"):
        raise SimplydataError(f'window_shape= does not know the window "{name}". Try "hann", "hamming", "blackman", '
                              '"triangle", "bartlett" or ("gaussian", 2): the window names of SciPy.')
    wanted = [p for p in list(inspect.signature(maker).parameters)[1:] if p not in ("sym", "dtype", "xp", "device")]
    numbers_given = list(given[1:])
    needed = [p for p in wanted if inspect.signature(maker).parameters[p].default is inspect.Parameter.empty]
    if len(numbers_given) < len(needed) or len(numbers_given) > len(wanted):
        shown = ", ".join(wanted) if wanted else "none"
        raise SimplydataError(f'The window "{plain}" takes {len(needed)} number{"s" if len(needed) != 1 else ""} '
                              f"({shown}), such as window_shape=(\"{plain}\", 2)." if needed else
                              f'The window "{plain}" takes no number: window_shape="{plain}".')
    options = dict(zip(wanted, numbers_given))
    words = plain + ("" if not options else " (" + ", ".join(f"{k} = {v:g}" for k, v in options.items()) + ")")
    return plain, options, words


def read_exponential(show, half_life, span, alpha, start_from_first_value, empty_cells, needs_at_least, step):
    """weights="exponential" on add_rolling_column: the options of pandas ewm() and words for the sentence."""
    from .._smoothing import _newest_weight

    if show == "average":
        raise SimplydataError('The exponentially weighted average has its own word: table.add_smoothed_column('
                              '"smooth", from_column="sales", test_method="exponential", half_life=3, '
                              'sorted_by="date").'
                              '\nweights="exponential" on add_rolling_column gives show="standard deviation", '
                              '"variance", "total", "correlation" or "covariance".')
    if show not in EXPONENTIAL_SHOWS:
        raise SimplydataError(f'weights="exponential" goes with show="standard deviation", "variance", "total", '
                              f'"correlation" or "covariance" (pandas ewm(), Polars ewm_std ...), not show="{show}".')
    given = {k: v for k, v in (("half_life", half_life), ("span", span), ("alpha", alpha)) if v is not None}
    if len(given) != 1:
        raise SimplydataError('weights="exponential" needs one of half_life=, span= or alpha=, such as half_life=10 '
                              '(the weight halves every 10 rows).')
    if not isinstance(start_from_first_value, bool):
        raise SimplydataError("start_from_first_value= should be True or False.")
    if empty_cells not in EXPONENTIAL_EMPTY:
        raise SimplydataError('empty_cells= with weights="exponential" is "keep" (an empty cell still counts as a step '
                              'in the weights, as pandas and Polars do) or "leave out" (the weights skip it).')
    weight, words = _newest_weight(given, step)
    pandas_name = {"half_life": "halflife", "span": "span", "alpha": "alpha"}[next(iter(given))]
    # the total is each value plus the weighted total before it: pandas ewm().sum() exists only with adjust=True
    # and Polars ewm_sum has no adjust=, so start_from_first_value= does not change a total
    options = {pandas_name: next(iter(given.values())), "adjust": show == "total" or not start_from_first_value,
               "ignore_na": EXPONENTIAL_EMPTY[empty_cells], "min_periods": needs_at_least or 0}
    return options, words, weight


def check_time_half_life(half_life, show, order, schema, start_from_first_value, needs_at_least, empty_cells,
                         span, alpha):
    """half_life="2 days": Polars ewm_sum_by(by=the date column, half_life="2d") for uneven times. Gives the Polars
    duration and the words."""
    from .. import _dates

    if span is not None or alpha is not None:
        raise SimplydataError("Give one of half_life=, span= or alpha=.")
    if show != "total":
        raise SimplydataError(f'half_life="{half_life}" (a time) works with show="total" only (Polars ewm_sum_by); '
                              'pandas and Polars weigh the spread, variance and correlation by rows: give half_life= '
                              "a number of rows.")
    if len(order) != 1 or not schema[order[0]].is_temporal():
        raise SimplydataError(f'half_life="{half_life}" needs sorted_by= one column of dates or times, such as '
                              'sorted_by="date".')
    if not isinstance(start_from_first_value, bool):
        raise SimplydataError("start_from_first_value= should be True or False.")
    if needs_at_least is not None or empty_cells != "keep":
        raise SimplydataError(f'half_life="{half_life}" goes without needs_at_least= and empty_cells= (Polars '
                              "ewm_sum_by has neither).")
    try:
        count, unit = _dates.read_every(half_life, "add_rolling_column")
    except SimplydataError:
        raise SimplydataError(f'half_life="{half_life}" is not a time simplydata can read. Give a number and a unit, '
                              'such as half_life="2 days", "12 hours" or "1 week", or a number of rows, such as '
                              "half_life=10.") from None
    if unit in ("month", "quarter", "year"):
        raise SimplydataError(f'half_life="{half_life}": months and years have different lengths, so give days '
                              'instead, such as half_life="30 days".')
    code = {"second": "s", "minute": "m", "hour": "h", "day": "d", "week": "w"}[unit]
    return f"{count}{code}", _dates.every_words(count, unit) if count > 1 else f"1 {unit}"


def running_across(table, name, across, show, step):
    """add_running_column(across=[...]): a running summary from left to right along each row, one new column for each
    column (pandas cumsum(axis=1) and its cumprod / cummin / cummax; Polars cum_sum_horizontal, cum_fold). An empty
    cell is left out of the cells after it and stays empty itself (pandas skipna)."""
    example = (f'For example: table.{step}("so_far", across=["q1", "q2", "q3"], show="total")')
    table._check_new_name(name, step)
    if not isinstance(across, (list, tuple)) or len(across) < 2 or not all(isinstance(c, str) for c in across):
        raise SimplydataError(f"across= needs two or more column names, in the order to go from left to right.\n"
                              f"{example}")
    if show not in ACROSS_SHOWS:
        raise SimplydataError(f'across= goes with show="total", "product", "smallest" or "biggest", not show="{show}".')
    table._need_columns(*across)
    table._need_numbers(*across, step=step)
    made = [f"{name}_{c}" for c in across]
    taken = [m for m in made if m in table._frame.columns]
    if taken:
        raise SimplydataValueError(f'"{taken[0]}" is already a column; give another name.')
    import numpy as np

    native = table._frame.to_pandas()[list(across)]
    whole = all(table._frame.schema[c].is_integer() for c in across) and not native.isna().to_numpy().any()
    method = ACROSS_SHOWS[show]
    # pandas cumsum(axis=1) and the others along the row: the parent does the running sum; whole numbers stay
    # whole numbers (int64, exact), so the sizes are checked first in decimals
    rough = getattr(native.astype(float), method)(axis=1)
    if np.isinf(rough.to_numpy()).any() or (whole and (rough.abs() >= 2.0 ** 63).to_numpy().any()):
        raise SimplydataError(f'The running {show} across {", ".join(across)} gets too big for a number '
                              "(beyond about 9.2e18 for whole numbers, 1.8e308 for decimals).")
    values = getattr(native.astype("int64"), method)(axis=1) if whole else rough
    frame = table._frame
    for column, new in zip(across, made):
        got = values[column].to_numpy()
        series = (nw.new_series(new, [int(v) for v in got], nw.Int64, backend=frame.implementation) if whole else
                  nw.new_series(new, [None if v != v else float(v) for v in got], nw.Float64,
                                backend=frame.implementation))
        frame = frame.with_columns(series)
        if not whole:
            frame = frame.with_columns(nw.when(nw.col(new).is_finite()).then(nw.col(new)).alias(new))
    shown = ", ".join(f'"{m}"' for m in made)
    print(f'Added {shown}: each is the {show} of {", ".join(across)} from the first of them up to that column, row by '
          "row (an empty cell is left out of the cells after it and stays empty).")
    return table._change(f'add running columns {shown} = {show} across {", ".join(across)}', frame)


class WindowGroupWords:
    @friendly
    def run(self: _Same, function=None, *more, **options):
        """Run a function you wrote on the table, inside a chain.

        def keep_top(rows, how_many): return rows.keep_biggest_rows(how_many, by="marks")

        table = sdata.get_example("marks")
        table.run(keep_top, 3)
        or go on in the same chain:
        table.run(keep_top, 3).find_average_of("marks")
        The function gets the table itself (a simplydata table, so it uses simplydata words), and the other things
        you give run() go on to it: table.run(keep_top, 3) calls keep_top(table, 3), and table.run(f, limit=3)
        calls f(table, limit=3). You get back what the function gives back, so a function that gives back a table
        keeps the chain going. Steps inside the function change the table as they always do, and table.undo()
        takes them back. As pandas df.pipe(f, *args, **kwargs) and R's pipe (table %>% f()).
        """
        example = ('For example:\n  def keep_top(rows, how_many):\n      return rows.keep_biggest_rows(how_many, '
                   'by="marks")\n  table = sdata.get_example("marks")\n  table.run(keep_top, 3)')
        if function is None:
            raise SimplydataError(f"run() needs your function: its name without quotes and without brackets.\n{example}")
        check_function(function, "function", example)
        fname = function_name(function)
        try:
            result = function(self, *more, **options)
        except SimplydataError as error:
            raise SimplydataError(f"{fname} stopped:\n{error}") from None
        except Exception as error:  # noqa: BLE001 - the user's own code, said in words
            raise SimplydataError(f"{fname} stopped:\n  {type(error).__name__}: {error}\n"
                                  "It gets the table as a simplydata table (the other things given to run() come "
                                  "after it).") from None
        if getattr(result, "_is_simplydata_table", False):
            what = "this table" if result is self else "a table"
        elif result is None:
            what = "nothing (None), so a chain cannot go on after it; give back the table to keep the chain going"
        else:
            what = f"a {type(result).__name__}"
        print(f"Ran {fname} on the table; it gave back {what}.")
        return result

    @friendly
    def run_on_each_group(self: _Same, function=None, for_each_group_in=None):
        """Run a function you wrote on the rows of each group, and join the answers into one new table.

          def best_two(rows):
              return rows.keep_biggest_rows(2, by="marks")
          table = sdata.get_example("marks")
          best = table.run_on_each_group(best_two, for_each_group_in="class")
        The function gets each group's rows as a simplydata table (the group's columns too) and gives back a table,
        a dictionary (one row: {"best": ..., "spread": ...}) or one value (one row, in a column named after the
        function). The group columns come first in the new table, the groups in sorted order (an empty group last);
        the table itself does not change. The answer sentences of simplydata's words inside the function are not
        printed, so the output stays one sentence (as with sdata.hide_answer_lines(): notes, errors and what your own
        code prints are shown). For one summary per group,
        find_summary_of(show={"marks": my_measure}) takes a function too. As pandas groupby().apply(f) and Polars
        group_by().map_groups(f).
        """
        step = "run_on_each_group"
        example = ('For example:\n  def best_two(rows):\n      return rows.keep_biggest_rows(2, by="marks")\n'
                   '  table.run_on_each_group(best_two, for_each_group_in="class")   (with sdata.get_example("marks"))')
        check_function(function, "function", example)
        if for_each_group_in is None:
            raise SimplydataError(f"{step}() needs for_each_group_in= to say which column makes the groups.\n{example}")
        keys = self._group_keys(for_each_group_in, example)
        fname = function_name(function)
        frame = nw.maybe_reset_index(self._frame)
        from .summaries import _in_group_order

        groups = _in_group_order(frame.select(keys).unique(), keys)
        answers = []
        for key in groups.iter_rows(named=True):
            mask = None
            for k, v in key.items():
                one = nw.col(k).is_null() if v is None or (isinstance(v, float) and v != v) else nw.col(k) == v
                mask = one if mask is None else mask & one
            rows = self._new_table(frame.filter(mask))
            shown = ", ".join(f"{k} = {v}" for k, v in key.items())
            try:
                with answer_lines_hidden():  # the same rule as sdata.hide_answer_lines(): notes still show
                    result = function(rows)
            except SimplydataError as error:
                raise SimplydataError(f"{fname} stopped on the group {shown}:\n{error}") from None
            except Exception as error:  # noqa: BLE001 - the user's own code, said in words
                raise SimplydataError(f"{fname} stopped on the group {shown}:\n  {type(error).__name__}: {error}\n"
                                      "It gets the group's rows as a simplydata table.") from None
            answers.append((rows, self._group_answer(result, fname, shown, example)))
        joined = self._join_answers(answers, keys, frame, fname)
        result = self._new_table(nw.from_native(joined, eager_only=True))
        print(f"Ran {fname} on each of the {len(answers)} groups of {', '.join(keys)} and joined the answers: "
              f"{len(joined)} row{'s' if len(joined) != 1 else ''} in a new table (the table itself did not change).")
        return result

    def _group_answer(self, result, fname, shown, example):
        """One group's answer: a frame of the table's engine (from a table), or one row as a dict (from a dictionary
        or one value)."""
        import datetime as _dt

        import numpy as np

        from .columns import _plain_cell

        if getattr(result, "_is_simplydata_table", False):
            part = result._frame.to_native()
            if self._frame.implementation.is_polars() and not result._frame.implementation.is_polars():
                import polars as pl

                part = pl.from_pandas(part)
            elif not self._frame.implementation.is_polars() and result._frame.implementation.is_polars():
                part = part.to_pandas()
            return part
        if isinstance(result, np.generic):  # NumPy's own True, 2.5 ...: the plain Python value
            result = result.item()
        if isinstance(result, dict):
            if not all(isinstance(k, str) for k in result):
                raise SimplydataError(f"{fname} gave back a dictionary; its keys become column names, so they should "
                                      "be text.")
            return {k: _plain_cell(v) for k, v in result.items()}
        if result is None or isinstance(result, (bool, numbers.Real, str, _dt.date)):
            return {fname.replace("()", "") if fname != "your function" else "result": _plain_cell(result)}
        raise SimplydataError(f"{fname} should give back a simplydata table, a dictionary or one value, but for the "
                              f"group {shown} it gave back a {type(result).__name__}.\n{example}")

    def _join_answers(self, answers, keys, frame, fname):
        """The answers of all groups as one frame of the table's engine, the group columns first (taken from each
        group's own rows, so they keep their kind). Rows made of values get their column kinds once, from all the
        groups together, so pandas and Polars tables give the same kinds."""
        import pandas as pd

        polars = frame.implementation.is_polars()
        if polars:
            import polars as pl
        if not answers:
            return frame.select(keys).head(0).to_native()
        of_values = [isinstance(a, dict) for _, a in answers]
        if any(of_values) and not all(of_values):
            raise SimplydataError(f"{fname} gave back a table for some groups and a value or dictionary for others; "
                                  "give back one kind for every group.")
        if all(of_values):  # a dictionary or one value for each group: one row each, the kinds found once
            values = pd.DataFrame.from_records([a for _, a in answers])
            values = values.drop(columns=[k for k in keys if k in values.columns])
            key_rows = [rows._frame.select(keys).head(1).to_native() for rows, _ in answers]
            if polars:
                return pl.concat([pl.concat(key_rows, how="vertical_relaxed"), pl.from_pandas(values)],
                                 how="horizontal")
            return pd.concat([pd.concat(key_rows, ignore_index=True), values.reset_index(drop=True)], axis=1)
        parts = []
        for rows, part in answers:
            part = part.drop([k for k in keys if k in part.columns]) if polars else part.drop(
                columns=[k for k in keys if k in part.columns])
            key_row = rows._frame.select(keys).head(1).to_native()
            if polars:
                parts.append(pl.concat([key_row.select(pl.all().gather([0] * len(part))), part], how="horizontal"))
            else:
                parts.append(pd.concat([key_row.iloc[[0] * len(part)].reset_index(drop=True),
                                        part.reset_index(drop=True)], axis=1))
        return pl.concat(parts, how="diagonal_relaxed") if polars else pd.concat(parts, ignore_index=True)
