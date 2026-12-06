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
        # ---------------------------------------------------------------- B3: NumPy's own files, and tensors
        Case("nums.save", "AirPassengers: the 144 months saved to a NumPy .npy file and read back", "AirPassengers",
             "real data", option='".npy"',
             ours=_code(AIR, """
                 import os, tempfile
                 path = os.path.join(tempfile.mkdtemp(), "passengers.npy")
                 numbers.save(path)
                 back = sdata.number_list(path)
                 {"total": back.find_total(), "count": back.count(), "last": back.get_number_at(-1)}
             """),
             parent=_code(AIR_X, """
                 import os, tempfile
                 path = os.path.join(tempfile.mkdtemp(), "passengers.npy")
                 np.save(path, x)
                 a = np.load(path, allow_pickle=False)
                 {"total": a.sum(), "count": a.size, "last": a[-1]}
             """), parent_label="NumPy save and load", parent_tolerance=0,
             r="""
                 list(total = sum(passengers), count = length(passengers), last = passengers[144])
             """, r_tolerance=0),
        Case("block.save", "iris: the four measures of the 150 flowers as a block, saved to a compressed NumPy .npz "
             "file and read back", "iris", "real data", option='".npz"',
             ours="""
                 import os, tempfile
                 path = os.path.join(tempfile.mkdtemp(), "iris.npz")
                 block = sdata.number_block(data[["Sepal.Length", "Sepal.Width", "Petal.Length", "Petal.Width"]]
                                            .to_numpy().reshape(3, 50, 4).tolist())
                 block.save(path)
                 back = sdata.number_block(path, values="values")
                 {"total": back.find_total(), "last": back.get_number_at(page=2, row=49, column=3)}
             """,
             parent="""
                 import os, tempfile
                 path = os.path.join(tempfile.mkdtemp(), "iris.npz")
                 a = data[["Sepal.Length", "Sepal.Width", "Petal.Length", "Petal.Width"]].to_numpy().reshape(3, 50, 4)
                 np.savez_compressed(path, values=a)
                 b = np.load(path, allow_pickle=False)["values"]
                 {"total": b.sum(), "last": b[2, 49, 3]}
             """, parent_label="NumPy savez_compressed and load", parent_tolerance=1e-12,
             r="""
                 m <- cbind(Sepal.Length, Sepal.Width, Petal.Length, Petal.Width)
                 list(total = sum(m), last = Petal.Width[150])
             """, r_tolerance=1e-12),
        Case("sdata.number_block", "AirPassengers: a .npy file of the 12 years x 12 months kept on disk until the "
             "yearly totals are needed", "AirPassengers", "real data", option="keep_on_disk= (a .npy file)",
             ours="""
                 import os, tempfile
                 path = os.path.join(tempfile.mkdtemp(), "passengers.npy")
                 np.save(path, np.asarray(data["passengers"], dtype=float).reshape(12, 12))
                 block = sdata.number_block(path, keep_on_disk=True, directions_named=["year", "month"])
                 totals = block.find_total(over="month")
                 {"1949": totals.get_number_at(0), "1960": totals.get_number_at(11), "all": totals.find_total()}
             """,
             parent=_code(AIR_X, """
                 import os, tempfile
                 path = os.path.join(tempfile.mkdtemp(), "passengers.npy")
                 np.save(path, x.reshape(12, 12))
                 t = np.load(path, mmap_mode="r").sum(axis=1)
                 {"1949": t[0], "1960": t[11], "all": t.sum()}
             """), parent_label="NumPy load(mmap_mode=\"r\")", parent_tolerance=1e-12,
             r="""
                 g <- matrix(as.numeric(passengers), nrow = 12, byrow = TRUE); t <- rowSums(g)
                 list(`1949` = t[1], `1960` = t[12], all = sum(t))
             """, r_tolerance=1e-12),
        Case("sdata.number_block", "mtcars: the fuel use and weight of the cars handed over as a tensor (DLPack)",
             "mtcars", "real data", option="a DLPack tensor",
             ours="""
                 class Tensor:  # stands in for a PyTorch, JAX or CuPy tensor in the computer's memory
                     def __init__(self, a): self.a = a
                     def __dlpack__(self, **how): return self.a.__dlpack__(**how)
                     def __dlpack_device__(self): return self.a.__dlpack_device__()
                 block = sdata.number_block(Tensor(data[["mpg", "wt"]].to_numpy()))
                 {"total": block.find_total(), "first car mpg": block.get_number_at(row=0, column=0)}
             """,
             parent="""
                 class Tensor:
                     def __init__(self, a): self.a = a
                     def __dlpack__(self, **how): return self.a.__dlpack__(**how)
                     def __dlpack_device__(self): return self.a.__dlpack_device__()
                 a = np.from_dlpack(Tensor(data[["mpg", "wt"]].to_numpy())).copy()
                 {"total": a.sum(), "first car mpg": a[0, 0]}
             """, parent_label="NumPy from_dlpack", parent_tolerance=1e-12,
             r="""
                 list(total = sum(mpg) + sum(wt), `first car mpg` = mpg[1])
             """, r_tolerance=1e-12),
        # ---------------------------------------------------------------- B4: multiply and total over directions
        Case("block.find_dot_product_with", "AirPassengers: the passengers of each year weighted by a month pattern "
             "(more weight to the summer months), totalled over the months", "AirPassengers", "real data",
             ours="""
                 block = sdata.number_block(np.asarray(data["passengers"], dtype=float).reshape(12, 12).tolist(),
                                            directions_named=["year", "month"])
                 summer = sdata.number_block([[1, 1, 1, 1, 1, 2, 2, 2, 1, 1, 1, 1]], directions_named=["one", "month"])
                 found = block.find_dot_product_with(summer, over="month")
                 {"1949": found.get_number_at(year=0, one=0), "1960": found.get_number_at(year=11, one=0),
                  "total": found.find_total()}
             """,
             parent=_code(AIR_X, """
                 w = np.array([1, 1, 1, 1, 1, 2, 2, 2, 1, 1, 1, 1.0])
                 t = np.tensordot(x.reshape(12, 12), w, axes=([1], [0]))
                 {"1949": t[0], "1960": t[11], "total": t.sum()}
             """), parent_label="NumPy tensordot", parent_tolerance=1e-12,
             r="""
                 g <- matrix(as.numeric(passengers), nrow = 12, byrow = TRUE)
                 t <- as.vector(g %*% c(1, 1, 1, 1, 1, 2, 2, 2, 1, 1, 1, 1))
                 list(`1949` = t[1], `1960` = t[12], total = sum(t))
             """, r_tolerance=1e-12),
        # ---------------------------------------------------------------- B5: your own summary along directions
        Case("nums.find_summary", "mtcars: the spread of the fuel use (biggest less smallest), by a function of "
             "your own", "mtcars", "real data", option="by_running=",
             ours="""
                 def spread(x):
                     return x.max() - x.min()
                 {"spread": sdata.number_list(data["mpg"].tolist()).find_summary(by_running=spread)}
             """,
             parent="""
                 {"spread": float(np.ptp(data["mpg"].to_numpy()))}
             """, parent_label="NumPy ptp", parent_tolerance=1e-12,
             r="""
                 list(spread = diff(range(mpg)))
             """, r_tolerance=1e-12),
        Case("block.find_summary", "AirPassengers: the spread of each month over the 12 years (12 years x 12 months "
             "block), by a function of your own", "AirPassengers", "real data", option="by_running=",
             ours="""
                 def spread(x):
                     return x.max() - x.min()
                 block = sdata.number_block(np.asarray(data["passengers"], dtype=float).reshape(12, 12).tolist(),
                                            directions_named=["year", "month"])
                 by_month = block.find_summary(by_running=spread, over="year")
                 {"January": by_month.get_number_at(0), "July": by_month.get_number_at(6),
                  "total": by_month.find_total()}
             """,
             parent=_code(AIR_X, """
                 r = np.apply_along_axis(lambda v: v.max() - v.min(), 0, x.reshape(12, 12))
                 {"January": r[0], "July": r[6], "total": r.sum()}
             """), parent_label="NumPy apply_along_axis", parent_tolerance=1e-12,
             r="""
                 g <- matrix(as.numeric(passengers), nrow = 12, byrow = TRUE)
                 r <- apply(g, 2, function(v) max(v) - min(v))
                 list(January = r[1], July = r[7], total = sum(r))
             """, r_tolerance=1e-12),
        Case("grid.find_summary", "AirPassengers: the range of each year (biggest month less smallest), by a function "
             "of your own", "AirPassengers", "real data", option="by_running=",
             ours="""
                 def spread(x):
                     return x.max() - x.min()
                 grid = sdata.number_grid(np.asarray(data["passengers"], dtype=float).reshape(12, 12).tolist())
                 ranges = grid.find_summary(by_running=spread, in_each="row")
                 {"1949": ranges.get_number_at(0), "1960": ranges.get_number_at(11), "total": ranges.find_total()}
             """,
             parent=_code(AIR_X, """
                 r = np.apply_along_axis(lambda v: v.max() - v.min(), 1, x.reshape(12, 12))
                 {"1949": r[0], "1960": r[11], "total": r.sum()}
             """), parent_label="NumPy apply_along_axis", parent_tolerance=1e-12,
             r="""
                 g <- matrix(as.numeric(passengers), nrow = 12, byrow = TRUE)
                 r <- apply(g, 1, function(v) max(v) - min(v))
                 list(`1949` = r[1], `1960` = r[12], total = sum(r))
             """, r_tolerance=1e-12),
        # ---------------------------------------------------------------- B6: kinds of numbers
        Case("nums.find_kind_of_numbers", "mtcars: the kind of the cylinder counts and of the fuel use", "mtcars",
             "real data",
             ours="""
                 cyl = sdata.number_list(data["cyl"].tolist()).find_kind_of_numbers()
                 mpg = sdata.number_list(data["mpg"].tolist()).find_kind_of_numbers()
                 {"cylinders whole": float(cyl == "whole numbers"), "mpg decimal": float(mpg == "decimal numbers")}
             """,
             parent="""
                 {"cylinders whole": float(data["cyl"].to_numpy().dtype.kind in "iu"),
                  "mpg decimal": float(data["mpg"].to_numpy().dtype.kind == "f")}
             """, parent_label="NumPy dtype", parent_tolerance=0),
        Case("nums.find_kind_of_numbers", "mtcars: the biggest and smallest number the kind of the fuel use can hold",
             "mtcars", "real data", option='show="biggest and smallest"',
             ours="""
                 limits = sdata.number_list(data["mpg"].tolist()).find_kind_of_numbers(show="biggest and smallest")
                 {"biggest": limits.get_column("biggest").get_number_at(0),
                  "smallest": limits.get_column("smallest").get_number_at(0)}
             """,
             parent="""
                 info = np.finfo(data["mpg"].to_numpy().dtype)
                 {"biggest": float(info.max), "smallest": float(info.min)}
             """, parent_label="NumPy finfo", parent_tolerance=0),
        Case("nums.turn_into_whole_numbers", "AirPassengers: the passengers rounded and turned into whole numbers",
             "AirPassengers", "real data",
             ours=_code(AIR, """
                 numbers.divide_by(7).round_to().turn_into_whole_numbers()
                 {"total": numbers.find_total(), "first": numbers.get_number_at(0),
                  "whole": float(numbers.find_kind_of_numbers() == "whole numbers")}
             """),
             parent=_code(AIR_X, """
                 w = np.round(x / 7).astype(np.int64)
                 {"total": w.sum(), "first": w[0], "whole": float(w.dtype.kind == "i")}
             """), parent_label="NumPy round, astype(np.int64)", parent_tolerance=0,
             r="""
                 w <- as.integer(round(as.numeric(passengers) / 7))
                 list(total = sum(w), first = w[1], whole = 1)
             """, r_tolerance=0),
        Case("nums.turn_into_decimal_numbers", "mtcars: the cylinder counts turned into decimal numbers and halved",
             "mtcars", "real data",
             ours="""
                 numbers = sdata.number_list(data["cyl"].tolist()).turn_into_decimal_numbers().divide_by(2)
                 {"total": numbers.find_total(), "decimal": float(numbers.find_kind_of_numbers() == "decimal numbers")}
             """,
             parent="""
                 d = data["cyl"].to_numpy().astype(np.float64) / 2
                 {"total": d.sum(), "decimal": float(d.dtype.kind == "f")}
             """, parent_label="NumPy astype(np.float64)", parent_tolerance=0,
             r="""
                 list(total = sum(as.numeric(cyl) / 2), decimal = 1)
             """, r_tolerance=0),
        # ---------------------------------------------------------------- B7: memory used
        Case("nums.find_memory_used", "AirPassengers: the memory the 144 months take as decimal numbers",
             "AirPassengers", "real data",
             ours=_code(AIR, """
                 {"bytes": numbers.find_memory_used()}
             """),
             parent=_code(AIR_X, """
                 {"bytes": x.nbytes}
             """), parent_label="NumPy nbytes", parent_tolerance=0,
             r="""
                 list(bytes = 8 * length(passengers))
             """, r_tolerance=0),
        Case("table.find_memory_used", "mtcars: the memory the table of 32 cars takes, as pandas counts it", "mtcars",
             "real data",
             ours="""
                 {"bytes": sdata.table(data).find_memory_used()}
             """,
             parent="""
                 {"bytes": int(data.memory_usage(deep=True).sum())}
             """, parent_label="pandas memory_usage(deep=True)", parent_tolerance=0),
        # ---------------------------------------------------------------- B8: written in another base
        Case("nums.find_number_fact", "mtcars: the horsepower of the cars written in base 2 and in base 16",
             "mtcars", "real data", option='name="written in base"',
             ours="""
                 numbers = sdata.number_list(data["hp"].tolist())
                 two = numbers.find_number_fact("written in base", base=2)
                 sixteen = numbers.find_number_fact("written in base", base=16)
                 {"digits in base 2": float(sum(len(t) for t in two.get_column("answer"))),
                  "first in base 16 is 6E": float(sixteen.get_column("answer")[0] == "6E")}
             """,
             parent="""
                 hp = data["hp"].to_numpy()
                 {"digits in base 2": float(sum(len(np.binary_repr(int(v))) for v in hp)),
                  "first in base 16 is 6E": float(np.base_repr(int(hp[0]), 16) == "6E")}
             """, parent_label="NumPy binary_repr and base_repr", parent_tolerance=0,
             r="""
                 b2 <- sapply(hp, function(v) nchar(paste(rev(as.integer(intToBits(v))[1:(floor(log2(v)) + 1)]), collapse = "")))
                 list(`digits in base 2` = sum(b2), `first in base 16 is 6E` = as.numeric(toupper(as.hexmode(hp[1])) == "6E"))
             """, r_tolerance=0),
    ]
