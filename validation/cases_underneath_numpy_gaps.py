"""NumPy gaps (2026-12-06): the options existing number words took with a sibling's name and meaning, NumPy's own
files and the words of the gaps batches, each run on real, published data (R's datasets package: AirPassengers,
mtcars and iris) and compared with NumPy or SciPy called directly and, where base R does the same in a few lines,
with R.

cases_underneath.py loads this file and adds the cases. The simplydata side reads its results only with simplydata
words; positions count from 1 in R.
"""

from __future__ import annotations

import textwrap

AIR = "numbers = sdata.number_list(np.asarray(data['passengers'], dtype=float).tolist())\n"
AIR_X = "x = np.asarray(data['passengers'], dtype=float)\n"


def _code(*parts: str) -> str:
    return "\n".join(textwrap.dedent(part).strip("\n") for part in parts if part and part.strip())


def cases(Case):
    return [
        # ---------------------------------------------------------------- B2: options a sibling already has
        Case("nums.find_average", "mtcars: the fuel use (mpg) of the cars, each weighted by its weight (wt)",
             "mtcars", "real data", option="weights=",
             ours="""
                 numbers = sdata.number_list(data["mpg"].tolist())
                 {"weighted average": numbers.find_average(weights=data["wt"].tolist())}
             """,
             parent="""
                 {"weighted average": np.average(data["mpg"].to_numpy(), weights=data["wt"].to_numpy())}
             """, parent_label="NumPy average(weights=)", parent_tolerance=1e-12,
             r="""
                 list(`weighted average` = weighted.mean(mpg, wt))
             """, r_tolerance=1e-12),
        Case("nums.convolve_with", "AirPassengers: the passengers slid against a three-month pattern without the "
             "flip (a correlation)", "AirPassengers", "real data", option="flip=",
             ours=_code(AIR, """
                 found = numbers.convolve_with([1, 0, -1], flip=False, keep="overlap")
                 {"count": found.count(), "total": found.find_total(), "first": found.get_number_at(0),
                  "last": found.get_number_at(-1)}
             """),
             parent=_code(AIR_X, """
                 c = np.correlate(x, [1, 0, -1], mode="valid")
                 {"count": c.size, "total": c.sum(), "first": c[0], "last": c[-1]}
             """), parent_label="NumPy correlate(mode=\"valid\")", parent_tolerance=1e-12,
             r="""
                 x <- as.numeric(passengers); n <- length(x)
                 c <- x[1:(n - 2)] * 1 + x[3:n] * -1
                 list(count = length(c), total = sum(c), first = c[1], last = c[length(c)])
             """, r_tolerance=1e-12),
        Case("nums.turn_into_yes_or_no", "AirPassengers: the months within 10 passengers of the same month a year "
             "before", "AirPassengers", "real data", option="within=",
             ours=_code(AIR, """
                 later = numbers.make_copy().keep_numbers_by_position(12, to=143)
                 before = numbers.make_copy().keep_numbers_by_position(0, to=131)
                 close = later.turn_into_yes_or_no(is_equal_to=before, within=10)
                 {"close": close.count_numbers_that()}
             """),
             parent=_code(AIR_X, """
                 {"close": int(np.isclose(x[12:], x[:-12], rtol=0, atol=10).sum())}
             """), parent_label="NumPy isclose(rtol=0, atol=)", parent_tolerance=0.0,
             r="""
                 x <- as.numeric(passengers); n <- length(x)
                 list(close = sum(abs(x[13:n] - x[1:(n - 12)]) <= 10))
             """, r_tolerance=0.0),
        Case("nums.replace_each_number_that", "AirPassengers: each month at least as busy as the same month a year "
             "before (the bigger of each pair)", "AirPassengers", "real data", option="with_value= (one for each)",
             ours=_code(AIR, """
                 later = numbers.make_copy().keep_numbers_by_position(12, to=143)
                 before = numbers.make_copy().keep_numbers_by_position(0, to=131)
                 bigger = later.replace_each_number_that(is_below=before, with_value=before)
                 {"total": bigger.find_total(), "smallest": bigger.find_smallest()}
             """),
             parent=_code(AIR_X, """
                 m = np.maximum(x[12:], x[:-12])
                 {"total": m.sum(), "smallest": m.min()}
             """), parent_label="NumPy maximum", parent_tolerance=1e-12,
             r="""
                 x <- as.numeric(passengers); n <- length(x)
                 m <- pmax(x[13:n], x[1:(n - 12)])
                 list(total = sum(m), smallest = min(m))
             """, r_tolerance=1e-12),
        Case("nums.check_if_all_numbers", "mtcars: every log of the horsepower over the fuel use is a finite number",
             "mtcars", "real data", option="is_=",
             ours="""
                 numbers = sdata.number_list(data["hp"].tolist()).divide_by(data["mpg"].tolist()).take_log()
                 {"finite": numbers.check_if_all_numbers(is_="finite")}
             """,
             parent="""
                 {"finite": bool(np.isfinite(np.log(data["hp"].to_numpy() / data["mpg"].to_numpy())).all())}
             """, parent_label="NumPy isfinite().all()", parent_tolerance=0.0,
             r="""
                 list(finite = all(is.finite(log(hp / mpg))))
             """, r_tolerance=0.0),
        Case("block.change_shape_to", "AirPassengers: the 144 months put in 13 rows of 12, the missing year filled "
             "with 0", "AirPassengers", "real data", option="fill=",
             ours=_code("block = sdata.number_block(np.asarray(data['passengers'], dtype=float).reshape(12, 12).tolist())",
                        """
                 block.change_shape_to(13, 12, fill=0)
                 last = block.as_numpy()
                 {"total": block.find_total(), "last row total": float(last[12].sum()), "shape rows": block.shape[0]}
             """),
             parent=_code(AIR_X, """
                 a = x.reshape(12, 12).copy()
                 a.resize((13, 12), refcheck=False)
                 {"total": a.sum(), "last row total": float(a[12].sum()), "shape rows": a.shape[0]}
             """), parent_label="NumPy ndarray.resize", parent_tolerance=1e-12),
        Case("nums.count_in_bins", "iris: the flowers counted by sepal length, petal length and petal width at once",
             "iris", "real data", option="together_with=",
             ours="""
                 numbers = sdata.number_list(data["Sepal.Length"].tolist())
                 counts = numbers.count_in_bins(edges=3, together_with=[data["Petal.Length"].tolist(),
                                                data["Petal.Width"].tolist()], other_edges=[3, 2])
                 {"total": counts.find_total(), "biggest": counts.find_biggest(), "first": counts.get_number_at(page=0, row=0, column=0)}
             """,
             parent="""
                 c, _ = np.histogramdd(data[["Sepal.Length", "Petal.Length", "Petal.Width"]].to_numpy(), bins=[3, 3, 2])
                 {"total": c.sum(), "biggest": c.max(), "first": c.ravel()[0]}
             """, parent_label="NumPy histogramdd", parent_tolerance=0.0),
    ]
