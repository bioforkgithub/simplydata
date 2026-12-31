"""Summaries: average, median, total ... They never change the numbers; they give back an answer.

Naming: the same words as tables, without "_of". A table needs to be told which column
(table.find_average_of("marks")); numbers are already one set, so there is nothing to name:
numbers.find_average(). Grids take in_each="row" or in_each="column" (tables take
for_each_group_in="class"), and then give back one answer per row or column as new numbers.
The old spelling for_each="row" stopped working in version 0.4.0: it stops and names in_each=.

Rules (the same as tables, see table/summaries.py):

* empty values are skipped, and a short note says how many were skipped
* every summary also prints its answer as one short sentence, like table summaries do
* standard deviation uses the sample formula (divide by n - 1), like pandas and R
* percentile uses NumPy's usual "linear" method, the same as pandas and R's default (type 7)
"""

from __future__ import annotations

import warnings

import numpy as np

from .._errors import SimplydataError, choice_error, friendly
from ..table.summaries import _say_number
from ._base import amount, is_number, plain, say

IN_SENTENCE = 8  # a sentence lists at most this many answers; the new numbers have them all

IN_EACH = ("row", "column")


def _standard_deviation(values, axis=None):
    return np.nanstd(values, ddof=1, axis=axis)


# word -> (NumPy calculation, what it means, example for a list, example for a grid)
SUMMARIES = {
    "average": (np.nanmean, "The average (mean) of the numbers; empty values are skipped."),
    "median": (np.nanmedian, "The middle number once the numbers are sorted; empty values are skipped."),
    "total": (np.nansum, "All the numbers added up; empty values are skipped."),
    "smallest": (np.nanmin, "The smallest number; empty values are skipped."),
    "biggest": (np.nanmax, "The biggest number; empty values are skipped."),
    "standard_deviation": (
        _standard_deviation,
        "How spread out the numbers are: the sample standard deviation (divide by n - 1).\n\n"
        "        It is the same as pandas .std() and R sd(). Empty values are skipped.",
    ),
}


def _default_note(step):
    """Reflex sweep (R10): the default the word uses, said out loud after its answer, as the table words say it."""
    from ..table.summaries import DEFAULT_NOTES

    note = DEFAULT_NOTES.get({"standard_deviation": "find_standard_deviation_of",
                              "percentile": "find_percentile_of"}.get(step))
    if note:
        print(note)


def _ordinal(q: float) -> str:
    """90 -> "90th", 1 -> "1st", 2.5 -> "2.5th"."""
    text = say(q)
    if not float(q).is_integer():
        return text + "th"
    n = int(q)
    end = "th" if n % 100 in (11, 12, 13) else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return f"{n}{end}"


def _quiet(func, *args, **kwargs):
    """Run a NumPy summary without its warnings: empty answers are explained by our own notes."""
    with warnings.catch_warnings(), np.errstate(all="ignore"):
        warnings.simplefilter("ignore", RuntimeWarning)
        return func(*args, **kwargs)


class SummaryCore:
    """The shared engine; the words themselves are made below for Numbers and for grids."""

    def _note_skipped(self):
        n = int(self._empty_mask().sum())
        if n:
            print(f"Note: {amount(n, 'empty value')} {'was' if n == 1 else 'were'} skipped.")

    def _summary(self, step: str, func, in_each=None, **more):
        values = self._values
        what = f"the {_ordinal(more['q'])} percentile" if step == "percentile" else f"the {step.replace('_', ' ')}"
        if in_each is not None:
            if in_each not in IN_EACH:
                raise choice_error(f"find_{step}", "in_each", in_each, IN_EACH)
            axis = 1 if in_each == "row" else 0
            if values.size == 0:
                result = np.full(values.shape[1 - axis], np.nan)
            else:
                result = _quiet(func, values, axis=axis, **more)
            self._note_skipped()
            answers = [_say_number(v) for v in np.asarray(result).ravel()]
            listed = ", ".join(answers[:IN_SENTENCE])
            if len(answers) > IN_SENTENCE:
                listed += f" ... and {len(answers) - IN_SENTENCE} more"
            print(f"{what[0].upper()}{what[1:]} of each {in_each}: {listed}.")
            _default_note(step)
            return self._wrap(np.asarray(result))
        filled = values[~self._empty_mask()]
        if filled.size == 0:
            if func is np.nansum:
                print(f"The total of the {self._noun} is 0 (there are no numbers).")
                return 0
            print(f"Note: there are no numbers here, so the {step.replace('_', ' ')} is empty (nan).")
            return float("nan")
        if func is _standard_deviation and filled.size < 2:
            print("Note: the standard deviation needs at least 2 numbers, so it is empty (nan).")
            return float("nan")
        self._note_skipped()
        answer = plain(_quiet(func, filled, **more))
        print(f"{what[0].upper()}{what[1:]} of the {self._noun} is {_say_number(answer)} ({amount(filled.size)}).")
        _default_note(step)
        return answer

    def _weighted_average(self, weights, in_each=None):
        """find_average(weights=) (NumPy gaps B2, 2026-12-06): NumPy np.average(x, weights=w), with the same meaning
        as table.find_average_of(weights=): each number counts as much as its weight. A number or a weight that is
        empty is left out (and said); a weight below 0, or weights that add up to 0, stop with advice."""
        from ._base import to_array

        name = self._name
        example = f"{name}.find_average(weights=[1, 2, 1])" if in_each is None else \
            f'{name}.find_average(weights=other_grid, in_each="row")'
        values = np.asarray(self._values, dtype=float)
        w = np.asarray(weights._values if hasattr(weights, "_values") else
                       to_array(weights, "find_average(weights=)", example), dtype=float)
        if w.shape != values.shape:
            raise SimplydataError(f"weights= needs one weight for each number, in the same shape: "
                                  f"{amount(values.size)} here in the shape {values.shape}, "
                                  f"{amount(w.size, 'weight')} given in the shape {w.shape}.\nFor example:  {example}")
        if np.any(w < 0):
            below = int(np.sum(w < 0))
            raise SimplydataError(f"weights= cannot be below 0, but {amount(below, 'weight')} "
                                  f"{'is' if below == 1 else 'are'}."
                                  f"\nFor example:  {example}")
        keep = ~(np.isnan(values) | np.isnan(w))
        left_out = int(values.size - np.count_nonzero(keep))
        if left_out:
            print(f"Note: {amount(left_out, 'number')} with an empty number or an empty weight "
                  f"{'was' if left_out == 1 else 'were'} left out.")
        if in_each is None:
            x, ww = values[keep], w[keep]
            if ww.sum() == 0:
                raise SimplydataError(f"The weights add up to 0, so there is no weighted average. Give at least one "
                                      f"weight above 0.\nFor example:  {example}")
            answer = plain(np.average(x, weights=ww))
            print(f"The weighted average of the {self._noun} is {_say_number(answer)} ({amount(x.size)}; each counts "
                  f"as much as its weight). NumPy: np.average({name}, weights=weights)")
            return answer
        if in_each not in IN_EACH:
            raise choice_error("find_average", "in_each", in_each, IN_EACH)
        axis = 1 if in_each == "row" else 0
        ww = np.where(keep, w, 0.0)
        totals = ww.sum(axis=axis)
        if np.any(totals == 0):
            raise SimplydataError(f"The weights of {int(np.sum(totals == 0))} {in_each}(s) add up to 0, so they have "
                                  f"no weighted average. Give each {in_each} at least one weight above 0."
                                  f"\nFor example:  {example}")
        result = np.average(np.where(keep, values, 0.0), weights=ww, axis=axis)
        answers = [_say_number(v) for v in np.asarray(result).ravel()]
        listed = ", ".join(answers[:IN_SENTENCE]) + (f" ... and {len(answers) - IN_SENTENCE} more"
                                                      if len(answers) > IN_SENTENCE else "")
        print(f"The weighted average of each {in_each}: {listed}. NumPy: np.average({name}, weights=weights, "
              f"axis={axis})")
        return self._wrap(np.asarray(result))

    def _check_percent(self, percent):
        if not is_number(percent) or not 0 <= percent <= 100:
            raise SimplydataError(
                ".find_percentile() needs a number from 0 to 100: find_percentile(90) is the number that 90 % "
                "of the numbers are below." + self._example("find_percentile(90)")
            )
        return float(percent)


def own_summary(obj, by_running, over=None, in_each=None, show=None):
    """find_summary(by_running=) (NumPy gaps B5, 2026-12-06; J3): your own function on each line of numbers along
    the directions over= names (in_each= the ones kept), one number per line. NumPy apply_along_axis, which also
    decides the kind of the answers (whole numbers in, whole numbers out, as NumPy gives); over several
    directions they are moved to the end and joined first (np.moveaxis, reshape), as np.apply_over_axes is used.
    Empty numbers go to the function as they are (NaN), and the sentence says so: it is never guessed which to drop."""
    from .._errors import SimplydataError

    name = obj._name
    if show is not None:
        raise SimplydataError(f"find_summary() takes show= (the usual measures) or by_running= (a function you wrote), "
                              f"one at a time.\nFor example:  {name}.find_summary(by_running=spread)")
    if not callable(by_running) or isinstance(by_running, type):
        raise SimplydataError(f"by_running= needs a function you wrote, without brackets, such as:\n"
                              f"def spread(x):\n    return x.max() - x.min()\n{name}.find_summary(by_running=spread)")
    values = np.asarray(obj._values)  # the numbers' own kind: NumPy decides the kind of the answers
    label = getattr(by_running, "__name__", "your function")
    advice = (f"find_summary keeps one number for each line. For more numbers, or text, use NumPy directly: "
              f"np.apply_along_axis({label}, axis, {name}.as_numpy())")

    def one_number(line):
        got = by_running(line)
        if isinstance(got, (bool, np.bool_)) or isinstance(got, (str, bytes)) or np.ndim(got) != 0:
            raise SimplydataError(f"{label} gave back {type(got).__name__} {got!r:.60}, not one number. {advice}")
        if np.asarray(got).dtype.kind not in "iuf":
            raise SimplydataError(f"{label} gave back {got!r:.60}, not a number. {advice}")
        return got

    axes = obj._reduce_axes("find_summary", over, in_each) if values.ndim > 1 else (
        None if over is None and in_each is None else obj._reduce_axes("find_summary", over, in_each))
    empty = int(np.isnan(values).sum()) if values.dtype.kind == "f" else 0
    said_empty = (f" {amount(empty, 'empty number')} went to the function as they are (NaN)." if empty else "")
    if axes is None or len(axes) == values.ndim:
        answer = plain(one_number(values.ravel()))
        print(f"{label} of all {amount(values.size)}: {_say_number(answer)}.{said_empty} "
              f"NumPy: {label}({name}.as_numpy().ravel())")
        return answer
    moved = np.moveaxis(values, axes, list(range(values.ndim - len(axes), values.ndim)))
    lines = moved.reshape(moved.shape[:values.ndim - len(axes)] + (-1,))
    result = np.apply_along_axis(one_number, -1, lines)
    names = obj._direction_names()
    along = " and ".join(names[a] for a in axes)
    lines_of = f"line along {along}"
    if values.ndim == 2:  # in a plain grid a line along the columns is one row
        lines_of = {"column": "row", "row": "column"}.get(along, lines_of)
    call = (f"np.apply_along_axis({label}, {axes[0]}, {name})" if len(axes) == 1 else
            f"np.apply_along_axis({label}, -1, np.moveaxis({name}, {tuple(axes)}, ...).reshape(..., -1))")
    print(f"{label} of each {lines_of}: {amount(result.size, 'number')}.{said_empty} NumPy: {call}")
    return obj._after_reducing(result, axes)


def _make(step: str, func, doc: str, grid: bool):
    if grid:
        def word(self, in_each=None):
            return self._summary(step, func, in_each)
        word.__doc__ = (f"{doc}\n\n        grid.find_{step}()   or one answer per row or column:   "
                        f'grid.find_{step}(in_each="row")\n        ')
    else:
        def word(self):
            return self._summary(step, func)
        word.__doc__ = f"{doc}\n\n        numbers.find_{step}()\n        "
    word.__name__ = word.__qualname__ = f"find_{step}"
    return friendly(word, renamed={"for_each": "in_each"}) if grid else friendly(word)


class SummaryWords(SummaryCore):
    """Summaries for a list of numbers."""

    @friendly
    def find_average(self, weights=None):
        """The average (mean) of the numbers; empty values are skipped.

        numbers.find_average()
        weights= gives the weighted average: each number counts as much as its weight, one weight for each number
        (NumPy np.average(numbers, weights=weights); the same meaning as table.find_average_of(weights=)).
        numbers.find_average(weights=[1, 2, 1, 2, 1])   (for five numbers)
        """
        if weights is not None:
            return self._weighted_average(weights)
        return self._summary("average", np.nanmean)
    find_median = _make("median", *SUMMARIES["median"], grid=False)
    find_total = _make("total", *SUMMARIES["total"], grid=False)
    find_smallest = _make("smallest", *SUMMARIES["smallest"], grid=False)
    find_biggest = _make("biggest", *SUMMARIES["biggest"], grid=False)
    find_standard_deviation = _make("standard_deviation", *SUMMARIES["standard_deviation"], grid=False)

    @friendly
    def find_percentile(self, percent=None):
        """The number that this percent of the numbers are below: find_percentile(50) is the median.

        numbers.find_percentile(90)
        Uses NumPy's usual "linear" method, the same as pandas and R. Empty values are skipped.
        percent= is a number from 0 to 100, the first thing in the brackets.
        """
        return self._summary("percentile", np.nanpercentile, q=self._check_percent(percent))

    @friendly
    def count_each(self):
        """Each different number, how many times it appears, and its percent, as a table.

        Biggest count first. Empty values count as a value of their own, so the percents are
        out of all numbers. Percents are rounded to 1 decimal place.
        numbers.count_each()
        """
        import pandas as pd

        from ..table import Table

        series = pd.Series(self._values, name="number")
        counts = series.value_counts(dropna=False).rename("count").reset_index()
        counts["count"] = counts["count"].astype("int64")
        counts["percent"] = (counts["count"] * 100.0 / max(len(series), 1)).round(1)
        items = [f"{'(empty)' if np.isnan(n) else say(n)} ({c} time{'' if c == 1 else 's'})" for n, c in
                 zip(counts["number"].astype(float), counts["count"])]
        listed = ", ".join(items[:IN_SENTENCE]) + (f" ... and {len(items) - IN_SENTENCE} more" if len(items) > IN_SENTENCE else "")
        print(f"How many times each number appears ({len(items)} different): {listed}.")
        return Table(counts)

    # reflex names #6 (approved by Manish 2026-12-02): the table words without "_of"/"_in", as find_average_of became
    # find_average. Each runs the table word on the numbers as one column called "numbers", so the answer comes from
    # the same parent (pandas value_counts, the summaries of find_summary_of, the bootstrap of find_interval_of).
    # Whole numbers stay whole (int64), as pandas keeps them, so find_most_common() gives 29 and not 29.0.
    def _as_column(self):
        import pandas as pd

        from ..table import Table

        values = np.asarray(self._values)
        return Table(pd.DataFrame({"numbers": values if values.dtype.kind in "iu" else values.astype(float)}))

    @friendly
    def find_most_common(self):
        """The number that turns up most often (the mode); empty values are skipped.

        numbers = sdata.number_list([3, 5, 5, 8])
        numbers.find_most_common()      gives 5
        When numbers are tied, the smallest is given and a note names the others, as
        table.find_most_common_of("marks") does (pandas value_counts).
        """
        return self._as_column().find_most_common_of("numbers")

    @friendly
    def find_summary(self, show=None, by_running=None):
        """Several measures of the numbers at once, as a table with one row.

        numbers = sdata.number_list([3, 5, 5, 8])
        numbers.find_summary()
        numbers.find_summary(show=["average", "range", "count"])
        show= takes the measures of table.find_summary_of(show=[...]) ("average", "median", "range", "standard
        deviation", "percentile 25" ...); without it the usual ones. by_running= runs a function you wrote on the
        numbers (a NumPy array) and gives its one number, as table.add_column(by_running=) runs yours on each row:
        def spread(x): return x.max() - x.min(), then numbers.find_summary(by_running=spread). Grids and blocks take it
        with in_each= or over=, one number for each line.
        """
        if by_running is not None:
            return own_summary(self, by_running, show=show)
        return self._as_column().find_summary_of("numbers", show=show)

    @friendly
    def count_different_values(self):
        """How many different numbers there are; empty values are not counted.

        numbers = sdata.number_list([3, 5, 5, 8])
        numbers.count_different_values()      gives 3
        As table.count_different_values_in("marks") (pandas nunique()).
        """
        return self._as_column().count_different_values_in("numbers")

    @friendly
    def find_correlation_with(self, other_numbers=None, test_method="pearson", show="r"):
        """How strongly these numbers and other numbers go up or down together, from -1 to 1.

        numbers = sdata.number_list([1, 2, 3, 4, 5])
        numbers.find_correlation_with(sdata.number_list([50, 55, 61, 70, 68]))
        The numbers version of table.find_correlation_between:
        the same test_method= ("pearson", "spearman", "kendall") and show= ("r", "result table"), and the same
        parents (SciPy pearsonr, spearmanr, kendalltau). The two lists are paired by position, so they need the same
        length; a pair with an empty value is left out.
        other_numbers= are the other numbers, the first thing in the brackets.
        """
        import pandas as pd

        from .._result_pointers import ResultNumber
        from ..table import Table
        from ._base import to_array

        if other_numbers is None:
            raise SimplydataError("find_correlation_with() needs the other numbers, paired by position."
                                  + self._example("find_correlation_with(sdata.number_list([50, 55, 61]))"))
        x = np.asarray(self._values, dtype=float).ravel()
        y = np.asarray(to_array(other_numbers, "find_correlation_with()",
                                "numbers.find_correlation_with([50, 55, 61])"), dtype=float).ravel()
        if x.size != y.size:
            raise SimplydataError(f"find_correlation_with() pairs the numbers by position, so both need the same "
                                  f"length; these have {x.size} and {y.size}.")
        pair = Table(pd.DataFrame({"numbers": x, "other numbers": y}))
        found = pair.find_correlation_between("numbers", "other numbers", test_method=test_method, show=show)
        if not isinstance(found, ResultNumber):
            return found
        method_part = "" if test_method == "pearson" else f', test_method="{test_method}"'
        return ResultNumber(found, f"numbers.find_correlation_with(other_numbers{method_part})")

    @friendly
    def find_interval(self, summary="average", interval=95, test_method="bootstrap", resamples=9999, with_seed=1):
        """A confidence interval for any summary of the numbers, from the bootstrap.

        numbers = sdata.number_list([61, 55, 70, 48, 66, 59, 72, 63])
        numbers.find_interval(summary="median", interval=95)
        The same as table.find_interval_of("marks", "median"): summary= is the measure ("average", "median",
        "standard deviation" ...), interval= the level, resamples= and with_seed= the bootstrap (SciPy
        stats.bootstrap, BCa).
        test_method="bootstrap" is the way the interval is found.
        """
        return self._as_column().find_interval_of("numbers", summary=summary, interval=interval,
                                                  test_method=test_method, resamples=resamples, with_seed=with_seed)


class GridSummaryWords(SummaryCore):
    """Summaries for a grid: one answer, or one per row or column with in_each=."""

    @friendly
    def find_summary(self, by_running=None, in_each=None, over=None, show=None):
        """Your own summary of each row or column: a function you wrote gives one number for each.

        def spread(x): return x.max() - x.min()

        grid.find_summary(by_running=spread, in_each="row")
        The numbers' word with the grid's in_each=: the function gets each line as a NumPy array
        (empty numbers as they are, NaN) and gives back one number (NumPy apply_along_axis). Without in_each= or over=,
        one number from all the numbers. For the usual measures: grid.get_all_numbers().find_summary(show=[...]).
        """
        if by_running is None:
            raise SimplydataError(f"grid.find_summary() needs by_running=, a function you wrote. For the usual measures "
                                  f"of every number:  {self._name}.get_all_numbers().find_summary()")
        return own_summary(self, by_running, over, in_each, show)

    @friendly(renamed={"for_each": "in_each"})
    def find_average(self, in_each=None, weights=None):
        """The average (mean) of the numbers; empty values are skipped.

        grid.find_average()   or one answer per row or column:   grid.find_average(in_each="row")
        weights= gives the weighted average: each number counts as much as its weight, a grid of weights of the same
        shape (NumPy np.average(grid, weights=weights, axis=)).
        grid.find_average(weights=weight_grid, in_each="row")
        """
        if weights is not None:
            return self._weighted_average(weights, in_each)
        return self._summary("average", np.nanmean, in_each)
    find_median = _make("median", *SUMMARIES["median"], grid=True)
    find_total = _make("total", *SUMMARIES["total"], grid=True)
    find_smallest = _make("smallest", *SUMMARIES["smallest"], grid=True)
    find_biggest = _make("biggest", *SUMMARIES["biggest"], grid=True)
    find_standard_deviation = _make("standard_deviation", *SUMMARIES["standard_deviation"], grid=True)

    @friendly(renamed={"for_each": "in_each"})
    def find_percentile(self, percent=None, in_each=None):
        """The number that this percent of the numbers are below: find_percentile(50) is the median.

        grid.find_percentile(90)   or   grid.find_percentile(90, in_each="column")
        Uses NumPy's usual "linear" method, the same as pandas and R. Empty values are skipped.
        percent= is a number from 0 to 100, the first thing in the brackets.
        """
        return self._summary("percentile", np.nanpercentile, in_each, q=self._check_percent(percent))
