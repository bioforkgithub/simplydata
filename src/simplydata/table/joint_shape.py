"""compare_shape_to([columns], "normal"): do several number columns together look bell-shaped (multivariate normal)?

Book gaps, batch D (F21; design BOOK_GAPS_DESIGN_2026-12-17, approved by Manish 2026-12-17). The tests come from R MVN
(6.0 or newer; MIT), the functions that MVN::mvn(mvn_test =) runs:

* "henze-zirkler" (the default, MVN's own): MVN::hz(), the distances between the rows compared with those of a
  multivariate normal (Henze & Zirkler 1990);
* "mardia": MVN::mardia(), Mardia's multivariate skewness and kurtosis, two rows (Mardia 1970); below 20 rows MVN uses
  the small-sample form of the skewness;
* "royston": MVN::royston(), the Shapiro-Wilk test of each column (Shapiro-Francia for a column whose kurtosis is above
  3) joined into one test that allows for the correlations (Royston 1992); 4 to 2000 rows.

The functions are called directly, with MVN's defaults, because MVN::mvn() with its default tidy = TRUE rounds the
statistics to 3 digits and writes small p-values as the text "<0.001". Nothing is calculated here: the rows with every
cell given are handed to R and R's numbers come back.
"""

from __future__ import annotations

import narwhals as nw
import numpy as np

from .._errors import SimplydataError, choice_error

JOINT_TESTS = {  # value -> (MVN function, name in sentences, statistic names, what it looks at)
    "henze-zirkler": ("hz", "Henze-Zirkler test", ("HZ",),
                      "it compares the distances between the rows with those a multivariate bell shape gives"),
    "mardia": ("mardia", "Mardia's test", ("chi-square", "z"),
               "it tests the skewness and the kurtosis of the columns together (two tests)"),
    "royston": ("royston", "Royston's test", ("H",),
                "it joins the Shapiro-Wilk test of each column into one test that allows for their correlations"),
}
JOINT_TEST_SPELLINGS = {"hz": "henze-zirkler", "henze zirkler": "henze-zirkler", "henze_zirkler": "henze-zirkler",
                        "henze-zirkler's": "henze-zirkler", "mardia's": "mardia", "royston's": "royston"}
ROYSTON_ROWS = (4, 2000)  # MVN::royston() stops outside this
MARDIA_SMALL = 20  # below this many rows MVN::mardia() uses the small-sample skewness
OLDEST_MVN = (6, 0)  # mvn_test= and the functions hz(), mardia(), royston() came with MVN 6.0


def _test_name(test_method) -> str:
    if test_method is None:
        return "henze-zirkler"
    if not isinstance(test_method, str):
        raise choice_error("compare_shape_to", "test_method", test_method, list(JOINT_TESTS))
    name = test_method.strip().lower()
    name = JOINT_TEST_SPELLINGS.get(name, name)
    if name not in JOINT_TESTS:
        raise choice_error("compare_shape_to", "test_method", test_method, list(JOINT_TESTS))
    return name


def _quoted(names) -> str:
    names = [f'"{n}"' for n in names]
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def joint_shape(table, columns, for_each_group_in, test_method, simulated):
    """The test of the columns together; table is the simplydata table (its checks are used)."""
    from .._r import need_r, r_call
    from .stat_tests import _skipped_note
    from .summaries import _p_sentence, _p_shown

    step = "compare_shape_to"
    columns = list(columns)
    example = 'table.compare_shape_to(["x1", "x2", "x3"], "normal")   (with sdata.get_example("ability_tests"))'
    if len(columns) < 2:
        raise SimplydataError(f"{step}() with a list tests two or more columns together; for one column give it "
                              f'by itself: table.{step}("{columns[0] if columns else "x1"}", "normal").')
    twice = sorted({c for c in columns if columns.count(c) > 1})
    if twice:
        raise SimplydataError(f"{_quoted(twice)} {'is' if len(twice) == 1 else 'are'} in the list twice; give each "
                              f"column once.\nFor example, {example}")
    if for_each_group_in is not None:
        group = for_each_group_in if isinstance(for_each_group_in, str) else "the group column"
        raise SimplydataError(f"{step}() with a list of columns tests the rows of one group at a time. Keep the rows of "
                              f'one group first, for example table.keep_rows_where("{group}", is_equal_to=...), then '
                              f"run it again without for_each_group_in= (one call for each group).")
    name = _test_name(test_method)
    function, title, stat_names, about = JOINT_TESTS[name]
    the = title if "'s " in title else f"the {title}"  # "Mardia's test", but "the Henze-Zirkler test"
    table._no_simulated_p(simulated, the)
    frame = table._number_frame(step, columns)
    values = np.column_stack([frame.select(nw.col(c).cast(nw.Float64))[c].to_numpy() for c in columns])
    keep = ~np.isnan(values).any(axis=1)
    _skipped_note(int((~keep).sum()), columns)
    x = values[keep]
    n, p = x.shape
    if n <= p:
        raise SimplydataError(f"{step}() needs more rows than columns to test {p} columns together (here {n} rows "
                              "with every cell given).")
    low, high = ROYSTON_ROWS
    if name == "royston" and not low <= n <= high:
        raise SimplydataError(f"Royston's test works for {low} to {high} rows (as R MVN::royston()); here there are "
                              f'{n}. Use test_method="henze-zirkler" (the default), which has no such limit.')
    same = [c for c, v in zip(columns, x.T) if np.ptp(v) == 0]
    if same:
        raise SimplydataError(f'"{same[0]}" has the same value ({x[0, columns.index(same[0])]:g}) in every row, so it has '
                              f"no shape to test. Leave it out.")
    if name != "royston" and np.linalg.matrix_rank((x - x.mean(axis=0)) / x.std(axis=0)) < p:
        # MVN inverts the spread of the columns with solve(tol = 1e-25), which lets a matrix with no inverse through
        # and gives numbers with no meaning (a negative Mardia skewness); NumPy's rank finds it first, on the columns
        # put on one scale so that a column in millions next to one in millionths is not mistaken for a mix (a guard)
        raise SimplydataError(f"{the[0].upper()}{the[1:]} cannot test these columns together: one of them is a straight-line mix of "
                              "the others (for example the same values twice, or one column the sum of two others), "
                              "so the spread of the columns has no inverse. Leave that column out.")
    need_r(("MVN",), f"{the[0].upper()}{the[1:]} of several columns together (R MVN)",
           "Python has no maintained multivariate normality test in SciPy or statsmodels, so it comes from R MVN")
    code = ("v <- as.character(utils::packageVersion('MVN')); "
            "if (utils::packageVersion('MVN') < '6.0') list(version = v) else { "
            f"a <- MVN::{function}(as.data.frame(x)); "
            "list(version = v, statistic = a$Statistic, p = a$p.value) }")
    try:
        out = r_call(code, source=f"MVN::{function}", what=f"The {title} (R MVN::{function}())", x=x)
    except SimplydataError as stop:
        if "singular" not in str(stop):
            raise
        raise SimplydataError(f"R MVN could not invert the spread of these columns (R said it is singular), though "
                              "none is a straight-line mix of the others: their sizes are too far apart (for example "
                              "one in millions and one in millionths). Change the units of a column so that the "
                              "columns have sizes closer together (the test's answer does not depend on units), then "
                              "run this again.") from None
    version = str(np.atleast_1d(out["version"])[0])
    if tuple(int(part) for part in version.replace("-", ".").split(".")[:2]) < OLDEST_MVN:
        raise SimplydataError(f"R MVN {version} is too old: simplydata needs MVN 6.0 or newer for this test. Update the R "
                              "package MVN, then run this again.")
    statistics = [float(v) for v in np.atleast_1d(out["statistic"])]
    p_values = [float(v) for v in np.atleast_1d(out["p"])]
    names = _quoted(columns)
    what = f"the joint shape of {names} with a multivariate normal (bell-shaped) distribution"
    tests = ["Mardia's skewness test", "Mardia's kurtosis test"] if name == "mardia" else [title]
    print(f"Do {names} together look bell-shaped (multivariate normal)? {title} (as R MVN::{function}(), which "
          f'MVN::mvn(mvn_test = "{"hz" if name == "henze-zirkler" else name}") runs; {n} rows): {about}.')
    null = "the rows truly came from a multivariate bell shape"
    far = "a shape this far from it or further"
    for test, stat_name, stat, pv in zip(tests, stat_names, statistics, p_values):
        print(f"  {test}: {stat_name} = {stat:.4g}, {_p_shown(pv)}.")
        print("  " + _p_sentence(pv, null, far, "that they are bell-shaped together"))
    if min(p_values) < 0.05:
        either = " (one of the two tests is enough)" if name == "mardia" else ""
        print(f"So the columns do not look bell-shaped together{either}.")
    else:  # a large p-value is "the data cannot tell", never "is bell-shaped" (review of PR #167)
        print("So there is no clear sign that the columns are not bell-shaped together.")
    if name == "mardia" and n < MARDIA_SMALL:
        print(f"With fewer than {MARDIA_SMALL} rows MVN uses the small-sample form of Mardia's skewness (Korkmaz et "
              "al. 2014, after Mardia 1974), as here.")
    if name == "royston":
        print("MVN tests each column with Shapiro-Wilk, or with Shapiro-Francia when the column's kurtosis is above 3 "
              "(heavier tails than a bell shape), before joining them (Royston 1992).")
    print("Each column can look bell-shaped on its own while the columns together do not. A large p-value does not "
          f"prove that they are bell-shaped together. Test: {title}, R MVN {version}.")
    rows = [{"test": test, "what it compares": what, "statistic name": stat_name, "statistic": stat, "p-value": pv,
             "rows": n} for test, stat_name, stat, pv in zip(tests, stat_names, statistics, p_values)]
    data = {k: [row[k] for row in rows] for k in rows[0]}
    return table._new_table(nw.from_dict(data, backend=table._frame.implementation))
