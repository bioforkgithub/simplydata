"""sdata.get_example(name, from_r_package="survival"): a dataset shipped with an installed R package, as a simplydata
table. R itself loads it (utils::data(list = name, package =), the dataset as R users get it); simplydata only turns
R's columns into a table: factors become categories in the order of R's levels (as turn_into_categories makes them:
pandas Categorical, so explain() and the other words take R's first level as the baseline; fix batch "silent wrong
answers 2", before they became text in A to Z order), R's NA becomes an empty cell, dates stay dates, and row names
that carry information (such as mtcars's car names) become a first column "row name". Nothing is downloaded or installed:
the R package must already be installed (needs simplydata[r])."""

from __future__ import annotations

import re

import numpy as np

from .._errors import SimplydataError

ROW_NAME_COLUMN = "row name"
_PACKAGE_NAME = re.compile(r"^[A-Za-z][A-Za-z0-9.]*[A-Za-z0-9]$")  # an R package name (CRAN's rule)

# The columns of the data frame x as R gives them: shared by get_example(from_r_package=) and reading an .rds file
_R_COLUMNS = """
  one <- function(v) {
    if (!is.null(dim(v))) v <- apply(as.matrix(v), 1, paste, collapse = " ")
    kind <- if (inherits(v, "Date")) "date" else if (inherits(v, "POSIXt")) "datetime" else
      if (is.logical(v)) "logical" else if (is.factor(v)) "factor" else if (is.numeric(v)) "number" else "text"
    gone <- which(is.na(v))
    shown <- if (kind == "number") as.numeric(v) else if (kind == "date") format(v, "%Y-%m-%d") else
      if (kind == "datetime") format(v, "%Y-%m-%d %H:%M:%S") else as.character(v)
    if (kind != "number") shown[is.na(shown)] <- ""
    list(kind = kind, values = shown, gone = gone, levels = if (kind == "factor") levels(v) else character(0))
  }
  automatic <- is.integer(attr(x, "row.names")) ||
    identical(rownames(x), as.character(seq_len(nrow(x))))
  list(found = TRUE, table = TRUE, names = names(x), columns = unname(lapply(x, one)),
       rows = nrow(x), rownames = if (automatic) character(0) else rownames(x))
"""

_R_LOAD = """
if (!requireNamespace(pkg, quietly = TRUE)) stop("simplydata_no_package")
e <- new.env()
listed <- utils::data(package = pkg)$results
full <- if (length(listed)) listed[, "Item"] else character(0)
items <- sub(" .*", "", full)
# "lung (cancer)": the object lung is kept in the data file cancer
files <- ifelse(grepl("(", full, fixed = TRUE), sub(")", "", sub(".*[(]", "", full), fixed = TRUE), items)
if (!(name %in% items)) {
  list(found = FALSE, items = items)
} else {
  loaded <- suppressWarnings(utils::data(list = files[match(name, items)], package = pkg, envir = e))
  x <- if (exists(name, envir = e, inherits = FALSE)) base::get(name, envir = e, inherits = FALSE) else NULL
  if (stats::is.ts(x)) {
    m <- as.matrix(x)
    x <- data.frame(time = as.numeric(stats::time(x)), m, check.names = FALSE)
    if (ncol(m) == 1) names(x)[2] <- name
  } else if (is.table(x)) {
    x <- as.data.frame(x, stringsAsFactors = FALSE)
  } else if (is.matrix(x)) {
    x <- as.data.frame(x, stringsAsFactors = FALSE)
  }
  if (!is.data.frame(x)) {
    list(found = TRUE, table = FALSE, what = class(x)[1])
  } else {
SIMPLYDATA_COLUMNS  }
}
""".replace("SIMPLYDATA_COLUMNS", _R_COLUMNS)


def _listed(names):
    quoted = [f'"{n}"' for n in names]
    return quoted[0] if len(quoted) == 1 else ", ".join(quoted[:-1]) + " and " + quoted[-1]


def _frame(out, what):
    """R's columns (out, from _R_COLUMNS) as a pandas frame: factors as categories in the order of R's levels, R's
    NA as an empty cell, dates as dates, row names that carry information as a first column "row name". Also gives
    the kinds of the columns and whether row names were kept, for the note."""
    import pandas as pd

    names = [str(n) for n in np.atleast_1d(out["names"])]
    columns = {}
    kinds = []
    if len(set(names)) < len(names):
        twice = next(n for n in names if names.count(n) > 1)
        raise SimplydataError(f'{what} has two columns called "{twice}", so it cannot '
                              "become a simplydata table as it is.")
    for column_name, column in zip(names, out["columns"].values()):
        kind = str(np.atleast_1d(column["kind"])[0])
        kinds.append(kind)
        values = np.atleast_1d(column["values"])
        gone = np.atleast_1d(column["gone"]).astype(int) - 1 if column.get("gone") is not None else []
        if kind == "number":
            series = pd.Series(values.astype(float))
            whole = series.notna().all() and np.allclose(series, np.round(series)) and series.abs().max() < 2 ** 53
            if len(series) and whole:
                series = series.astype("int64")
        elif kind == "logical":
            series = pd.Series([v == "TRUE" for v in values.tolist()], dtype=object)
            series.iloc[list(gone)] = None
        elif kind in ("date", "datetime"):
            missing = set(int(i) for i in gone)
            series = pd.to_datetime(pd.Series([None if i in missing else v for i, v in enumerate(values.tolist())]))
        elif kind == "factor":  # R's levels, in R's order, as turn_into_categories makes categories
            levels = list(dict.fromkeys(str(v) for v in np.atleast_1d(
                column["levels"] if column.get("levels") is not None else []).tolist()))
            missing = set(int(i) for i in gone)
            series = pd.Series(pd.Categorical([None if i in missing else str(v) for i, v in enumerate(values.tolist())],
                                              categories=levels, ordered=True))
        else:
            series = pd.Series([str(v) for v in values.tolist()], dtype=object)
            series.iloc[list(gone)] = None
        columns[column_name] = series
    frame = pd.DataFrame(columns)
    row_names = out.get("rownames")
    has_names = row_names is not None and len(np.atleast_1d(row_names)) == len(frame) and len(frame)
    if has_names:
        frame.insert(0, ROW_NAME_COLUMN if ROW_NAME_COLUMN not in frame.columns else "R row name",
                     [str(v) for v in np.atleast_1d(row_names).tolist()])
    return frame, names, kinds, bool(has_names)


def _note(frame, names, kinds, has_names) -> str:
    """The end of the note said after reading: factors became categories, the empty cells, the row names."""
    factors = [n for n, k in zip(names, kinds) if k == "factor"]
    shuffled = [n for n in factors if list(frame[n].cat.categories) != sorted(frame[n].cat.categories)]
    empty = int(frame.isna().sum().sum())
    return ((" Groups (factors) became categories in the order of R's levels, so R's first level is the baseline"
             + (f" ({_listed(shuffled)} not in A to Z order)" if shuffled else "") + "." if factors else "")
            + (f" {empty:,} empty cell{'s' if empty != 1 else ''} (R's NA)." if empty else "")
            + (' Its row names are the first column, "row name".' if has_names else ""))


def from_r_package(name, package):
    """The dataset name of the installed R package as a simplydata table (see the module's docstring)."""
    from .._r import need_r, r_call

    if not isinstance(package, str) or not _PACKAGE_NAME.match(package.strip()):
        raise SimplydataError('from_r_package= is the name of an installed R package, in quotes, such as '
                              'sdata.get_example("lung", from_r_package="survival").')
    package = package.strip()
    if not isinstance(name, str) or not name.strip():
        raise SimplydataError(f'get_example() needs the name of a dataset of the R package {package}, such as '
                              'sdata.get_example("lung", from_r_package="survival").')
    name = name.strip()
    need_r((), f'Loading "{name}" from the R package {package}')
    try:
        out = r_call(_R_LOAD, what=f'Loading "{name}" from the R package {package}', source=f"utils::data",
                     _cite=False, name=name, pkg=package)
    except SimplydataError as error:
        if "simplydata_no_package" in str(error):
            raise SimplydataError(
                f'The R package {package} is not installed, so "{name}" cannot be loaded from it. simplydata never '
                f'installs anything itself; to install it, in R: install.packages("{package}")') from None
        raise
    if not bool(np.atleast_1d(out["found"])[0]):
        items = [str(i) for i in np.atleast_1d(out.get("items") if out.get("items") is not None else [])]
        from .._errors import suggest

        guess = suggest(name, items, n=1) if items else []
        lines = [f'The R package {package} has no dataset called "{name}".']
        if guess:
            lines.append(f'Did you mean sdata.get_example("{guess[0]}", from_r_package="{package}")?')
        if items:
            shown = ", ".join(items[:40]) + (f" ... ({len(items)} in all)" if len(items) > 40 else "")
            lines.append(f"Its datasets: {shown}")
        else:
            lines.append("It ships no datasets.")
        raise SimplydataError("\n".join(lines))
    if not bool(np.atleast_1d(out["table"])[0]):
        what = str(np.atleast_1d(out["what"])[0])
        raise SimplydataError(f'"{name}" in the R package {package} is not a table (R calls it a "{what}"), so it '
                              "cannot become a simplydata table.")
    frame, names, kinds, has_names = _frame(out, f'"{name}" in the R package {package}')
    from .._cite import record_r

    record_r((package,), "")
    from ..table.table import table

    made = table(frame)
    rows, columns = len(frame), frame.shape[1]
    print(f'Loaded "{name}" from the R package {package}: {rows:,} row{"" if rows == 1 else "s"}, '
          f'{columns} column{"" if columns == 1 else "s"} (R utils::data('
          f'{name}, package = "{package}")).' + _note(frame, names, kinds, has_names))
    return made


# ---------------------------------------------------------------- an .rds file: sdata.table("results.rds")
# R's own readRDS reads the file (gzip, bzip2, xz or not compressed: readRDS finds out by itself); only a data frame
# becomes a table, its columns turned as get_example(from_r_package=) turns them.
_R_READ_RDS = """
x <- readRDS(path)
if (!is.data.frame(x)) {
  list(found = TRUE, table = FALSE, what = class(x)[1])
} else {
SIMPLYDATA_COLUMNS}
""".replace("SIMPLYDATA_COLUMNS", _R_COLUMNS)

# R before 4.4.0 can run code hidden in an .rds file while reading it (CVE-2024-27322)
SAFE_R_FOR_RDS = (4, 4, 0)


def _r_version() -> tuple:
    """The version of R, as numbers: (4, 6, 2)."""
    from .._r import r_call

    text = str(np.atleast_1d(r_call("as.character(getRversion())", _cite=False))[0])
    return tuple(int(n) for n in re.findall(r"\d+", text))


def read_rds(path, label):
    """An .rds file of one R data frame (saved in R with saveRDS), read by R's own readRDS, as a pandas frame. Needs
    simplydata[r] and R 4.4.0 or later; R reads the file where it is, and nothing is copied or written."""
    from .. import _r

    _r.need_r((), "Reading an .rds file",
              python_note='or, in R, write the data frame to a CSV or Parquet file and read that with '
                          'sdata.table("results.csv")')
    version = _r_version()
    if version < SAFE_R_FOR_RDS:
        raise SimplydataError(
            f'Your R is version {".".join(map(str, version))}, which is too old to read .rds files safely: before '
            "R 4.4.0, reading an .rds file could run code hidden in it (CVE-2024-27322).\n"
            "Update R from https://cran.r-project.org, then restart Python and read the file again.")
    out = _r.r_call(_R_READ_RDS, what=f'Reading "{label}"', source="base::readRDS", path=str(path))
    if not bool(np.atleast_1d(out["table"])[0]):
        what = str(np.atleast_1d(out["what"])[0])
        raise SimplydataError(
            f'"{label}" holds an R "{what}", not a data frame, so it cannot become a table.\n'
            "In R, turn it into a data frame with as.data.frame and save that with saveRDS, then read the new file.")
    frame, names, kinds, has_names = _frame(out, f'"{label}"')
    rows, columns = len(frame), frame.shape[1]
    print(f'Read "{label}" with R\'s readRDS: {rows:,} row{"" if rows == 1 else "s"}, '
          f'{columns} column{"" if columns == 1 else "s"}.' + _note(frame, names, kinds, has_names))
    return frame
