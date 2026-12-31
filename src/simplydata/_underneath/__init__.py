"""The same work in the packages underneath: tested entries for 742 of simplydata's 772 words.

There are 1623 entries: one for each of 742 words (the other 30 words have none yet: f.redo, hide_counts_on_colour_bar, hide_small_ticks_x,
hide_small_ticks_y, hide_title, make_copy, nums.count_different_values, nums.find_correlation_with, nums.find_interval,
nums.find_most_common, nums.make_copy, nums.redo, nums.turn_into_ranks, nums.turn_into_z_scores, redo,
sdata.use_colours, sdata.use_style, set_space_around_data, show_colour_bar, show_frame, show_ticks_x, show_ticks_y,
table.add_columns_from, table.redo, table.remove_biggest_rows, table.remove_smallest_rows, table.run,
table.turn_into_lengths_of_time, table.turn_into_yes_or_no, write_small_title_under_title), plus
one for each option of those words that changes what the word calls underneath (the two options listed as words, show= and error=, among them).
Each word is also checked by its own tests
(tests/) and, for many statistics words, by the cases of the reliability study (validation/). The counts are kept
true by tests/test_data_and_fixes.py. Each entry keeps, once, the code that does a word's job in the package simplydata uses: pandas and
Polars for tables, NumPy for numbers, matplotlib or seaborn for charts, SciPy or statsmodels for
statistics, and R where simplydata calls R. tests/test_underneath.py runs every entry next to the
simplydata word and checks that both give the same numbers, the same table, or a chart with the same
bars, dots, lines and labels (data, not pixels). The manual's grey box "The same underneath", the
dictionary's "Underneath:" line and the reliability report in validation/ are all made from here.

UNDERNEATH is keyed by the word's key in simplydata.learn ("draw_bars", "table.find_average_of",
"nums.find_median"). An option that changes what a word calls underneath gets an entry of its own,
keyed by the word and the option ("table.explain weights="): its box follows the word's in the manual.
The library code holds no simplydata names: it reads the practice table from its file with the library itself
(pd.read_csv("marks.csv"); check.py runs it in the folder of the practice files), so a rename only touches the
key and the ours= line; docs/rename_underneath_keys.py rewrites both.

The entries are split by area: charts.py, charts_more.py (the charts phase, batch 2), tables.py, numbers.py, statistics.py, models.py (the options of
explain()), lines.py (the lines-and-curves words and their options), checking.py (the checking-and-comparing
words and their options), survival.py (S3b-3: the survival and person-time words and options),
combining.py (S3b-1: combining studies), planning.py (S3b-2: the power words and their options) and
communities.py (S3c-1: communities and resistomes), hidden_factors.py (S3c-2: the hidden-factor words and
their options), places.py (S3c-3: directions, places and extremes) and small_additions.py (S3c-4: weighted
percentiles, covariance, the automatic ARIMA order, q-values, pair tests after Friedman and pairs of percents) and
planning_surveys.py (S3d-1: the design words, stratified random rows, patterns of empty cells, answers on a scale and
the survey words),
causal.py (S3d-2: balancing groups, attributable fractions, standardised rates, mediation, the 2 x 2 crossover and
multiple imputation for other words), bayesian.py (S3d-3: test_method="bayesian" on the tests, explain and check_model_of)
and more_words.py (2026-11-21: get_numbers_drawn, repeat_each_row_by, the table of show_rows_that_pull_model,
check_model_of show="numbers", get_example from_r_package= and find_correlation_between show="result table").
charts_batch1.py (charts phase, batch 1: the read-back words, undo, write_letter, put_legend_inside and
use_shapes).
charts_batch3.py (charts phase, batch 3: web pages, broken and other scales, hexagons, time bars, shapes, residual
dots, event lines and 3D bars).
numbers_batch1.py (NumPy + SciPy phase, batch 1: yes or no values, rounding, angles, positions, every pair, and blocks
of numbers with any number of directions).
numbers_2.py (NumPy + SciPy phase, batch 2: netCDF files, labels, dates and places on blocks, smoothing grids and blocks,
chances, random picks and counting).
numbers_3.py (numbers phase, batch 3: formulas with SymPy, areas, volumes and paths over time, and the new words on
numbers, grids and tables).
numbers_4.py (numbers phase, batch 4: the SymPy words, sums of series, exact volumes and paths, and the matrix words
of a grid in decimals and exactly).
numbers_5.py (numbers finishing: grid.solve_for and grid.break_down, P41 and the designed matrix words).
charts_gallery_1_2.py (matplotlib gallery, batches 1-2: the colour scale and the colour bar, contours, hill
shading, lines and bands, the hat graph, error bars and spectra).
charts_gallery_5_6.py (matplotlib gallery, batches 5-6: 3D charts, triangle meshes, flow arrows, Sankey bands and
specialty charts).
mpl_gaps.py (matplotlib gaps, 2026-12-05: options of existing chart words with a sibling's name and meaning, and the
new words and options of the matplotlib gaps batches).
numpy_gaps.py (NumPy gaps, 2026-12-06: options of existing number words with a sibling's name and meaning, NumPy's own
files, and the new words and options of the NumPy gaps batches).
charts_seaborn.py (seaborn's colour tools: show_colours, change_colour, the sliders, from_colour_list= and
one_letter_colours=).
full_tables.py (families for 100 %, batches 1-2: the table words and options for the pandas and Polars gaps, and the
seaborn.objects marks and moves), and full_options.py (their new options and values of existing words).
full_text_files.py (families for 100 %, batch 31: pandas and Polars text, dates, files and JSON, with their new
options and values).
full_stats.py (families for 100 %, batches 3-4: the scipy.stats tests, summaries, bins, best powers, distances,
sensitivity and censored fits), full_distributions.py (batches 5-6: the SciPy distributions by plain names, the
joint ones, mixtures, functions of a distribution and find_parameter_that_gives), full_numpy.py (batches 10-12: the
NumPy and SciPy words for lists and grids and their new options) and full_polynomial.py (batch 13: sdata.polynomial).
maths_functions.py (families for 100 %, batches 7-9: the maths family of NumPy and scipy.special, take_function,
work_on_bits, find_zeros_of and find_area_points).
full_optimize.py (batches 14-16: SciPy optimize, integrate and interpolate: the new test_method= values,
find_best_pairing, find_path_between_ends, the new joined_by= values and curve_through_points with the words on a
curve).
full_signals.py (batches 17-18: the scipy.signal filter designs, FIR filters, analog filters, system forms, pole
placement, spectra over time, waves and phase locking).
full_matrices.py (families for 100 %, batch 19: the matrices of scipy.linalg) and full_pictures.py (batches 20-21:
grids as pictures with SciPy ndimage, and points with SciPy spatial).
formula_algebra.py (batches 22-23: polynomial algebra on a formula, the family find_fact, the by= values of
make_simpler, turn_into_sum and turn_into_product).
formula_calculus.py (batches 24-26: calculus checks, series, transforms and code on a formula, check_solution,
products, ways, the new kinds of solve, number theory, exact grids, the permanent and orthogonal columns).
matrix_steps.py (batch 29: SymPy's matrix steps on grids: the staircase form, row and column steps, the facts of a
grid, the new kinds of check_if_grid_is and values of break_down, the inverse modulo a number, and rows and columns
put in).
points_distances_files.py (batch 32: spread-out points, more distances and the Hausdorff distance, three more
linkages, the tree fit and the best leaf order, MATLAB files, working days without given dates and text from the end).
signals.py (U3, batch 7): time series, cycles, waves and systems (spectra, filters, forecasts and sdata.system).
statsmodels_batches.py (statsmodels batches 1 to 7 and their follow-ups: each new word, option and option value
that changes what a word calls, keyed as the reliability study's cases of validation/cases_statsmodels_*.py).
windows_groups.py (batch 30: the new show= values, by_running=, window_shape=, weights="exponential",
needs_at_least= and across= of the running and rolling words, every= on add_column, with_the="nearest" on
add_missing_dates, run_on_each_group, and the value above inside each group).
book_gaps.py (book gaps, batch A, 2026-12-17: show="all measures", based_on="trimmed averages", taken_out_of=, the
Box-Tidwell check and draw_share_tiles), book_gaps_b.py (book gaps, batch B, 2026-12-18: the loglinear analysis of
compare_counts_of, matched_by= on draw_error_bars, AR(1) inside a mixed model, draw_shared_circles, change_unit_in,
nums.change_unit and sdata.find_correlation_from), book_gaps_c.py (book gaps, batch C, 2026-12-19: the rest of the
trimmed-average family, test_method="hidden bell curves" and test_method="biggest over smallest spread") and
book_gaps_d.py (book gaps, batch D, 2026-12-19: compare_shape_to with a list of columns, test_method="step by step" on
find_columns_that_predict, how_many="all sizes" and f.find_length_of_curve) and book_gaps_e.py (book gaps, batch E1,
2026-12-20: test_method="huynh-feldt" on compare_averages_of, p_value_by="kenward-roger" on explain and
based_on="ranks" on find_change_points_in; batch E2: test_whether= on explain and show="what each column adds" and
show="bends in each column" on check_model_of) and book_gaps_e3.py (book gaps, batch E3, 2026-12-20: with_picture= on
find_model_averages_of, show="how true the chances are" on compare_to_truth and test_method="matching on same values"
on compare_balanced_groups_of).
From phase U1 on, the words that were still without an entry join the file of their area (tables.py, numbers.py,
statistics.py, charts.py ...); starting.py holds the starting words (a table, a chart, numbers, a grid, a distribution,
random numbers, a run of dates) and the help and 30-day words, which run no library (compare="none", with a note).
"""

from __future__ import annotations

import ast
import builtins
import re
import sys
from dataclasses import dataclass, field

# How the test compares the two results
COMPARE_KINDS = {
    "value": "the number the word gives, against the library's number",
    "table": "the table the word gives, against the library's table (values and column order)",
    "result": "the numbers in simplydata's result table (statistic, degrees of freedom, p-value ...) against the "
              "library's result",
    "chart": "the chart's data (bars, dots, lines, labels, limits ...), not its pixels",
    "printed": "for words that show something and give nothing back: every line the library code prints appears, "
               "in the same order, in what the word prints (spaces at the ends of lines left out)",
    "none": "nothing to compare: simplydata's own work, explained in one line",
}

# The facts chart_facts() reads from a chart; an entry names the ones its test compares
CHART_FACTS = ("bars", "bar_colour_groups", "dots", "dot_size_shares", "dot_colour_groups", "lines", "labels",
               "ticks", "legend", "limits", "scales", "panels", "texts", "font_sizes", "size", "legend_place",
               "colours", "tick_angles", "shapes", "cells", "every_panel", "line_styles", "text_places",
               "shape_colours", "panel_styles", "grid", "fonts", "polar_start", "in_3d", "segments", "insets",
               "colour_bars", "ax_lines", "tick_places", "background", "hexagons", "faces_3d",
               "arrows", "lines_3d", "tables",  # matplotlib gallery batches 5-6
               "polar_origin", "colour_norms", "text_colours", "layout_pads",  # matplotlib gaps
               "text_styles", "page_edge", "arrow_styles", "z_range", "mark_edges")

R_LABEL = "R (simplydata runs this in R for you, through rpy2)"


@dataclass(frozen=True)
class Entry:
    """One word and the same work in the package underneath.

    word:     the key in simplydata.learn (a current name: a test checks it is not an old one)
    option:   for an entry of one option of the word: the option as written, "weights=" (its box shows the
              same job with that option); empty for the word's own entry
    ours:     the simplydata code the test runs; its last line gives the result
    code:     the library code shown in the manual, {library: code}, in the order shown. Python blocks
              are separate ways to do the same job (pandas, then Polars), each compared with ours.
              When there is an "R" block, the blocks are one program instead: the Python block before R
              is skipped by the run, R gets the values its code names from r_inputs, and the Python
              block after R carries on with what R gives back (a named list becomes variables).
    compare:  how the test compares (COMPARE_KINDS)
    data:     the practice table both versions use (sdata.get_example("marks") in ours, "marks.csv" in the code)
    choices:  "simplydata chooses" lines, one per mark (1), (2) ... written in the code as a comment
    also:     one line on what simplydata also does that the code leaves out
    tolerance: relative tolerance for numbers
    names:    for compare="table": simplydata's column name -> the library's
    fields:   for compare="result": the columns of simplydata's result table that are compared (the
              library code ends with a dict that has the same keys)
    row:      for compare="result": the row of the result table that is compared, by its "term" (the first
              row when empty)
    check:    for compare="chart": which CHART_FACTS are compared
    legend_pattern, legend_numbers: for R chart words, a regular expression that finds numbers in the first
              legend entry of simplydata's chart, and the names of the R results they must equal (to the
              digits printed)
    r_inputs: Python code that makes the values the R block uses (from the practice table)
    r_packages: R packages the R block loads
    ours_r:   R packages simplydata's own side needs (as Case.ours_r) when the R block needs none or others: the
              comparison is skipped without them too (S3a-3: the nested ANOVA's variances come from lme4)
    python_note: for R words, a line on what Python alone gives
    note:     for compare="none": what simplydata does on its own, and how you would do it yourself
    """

    word: str
    ours: str
    code: dict = field(default_factory=dict)
    option: str = ""
    compare: str = "value"
    data: str | None = None
    choices: tuple = ()
    also: str = ""
    tolerance: float = 1e-9
    names: dict = field(default_factory=dict)
    fields: tuple = ()
    row: str = ""
    check: tuple = ()
    legend_pattern: str = ""
    legend_numbers: tuple = ()
    r_inputs: str = ""
    r_packages: tuple = ()
    ours_r: tuple = ()
    needs: tuple = ()  # ("scipy 1.18",): skipped, with the reason, where an older version is installed
    python_note: str = ""
    note: str = ""

    @property
    def uses_r(self) -> bool:
        return "R" in self.code

    @property
    def key(self) -> str:
        """The key in UNDERNEATH: the word, or the word and the option ("table.explain weights=")."""
        return f"{self.word} {self.option}" if self.option else self.word

    def blocks(self) -> list[tuple[str, str, str]]:
        """(library, language, code) of each block, in the order shown; code without its outer indent."""
        import textwrap

        return [(lib, "r" if lib == "R" else "python", textwrap.dedent(src).strip("\n"))
                for lib, src in self.code.items()]

    def ours_code(self) -> str:
        import textwrap

        return textwrap.dedent(self.ours).strip("\n")


def _join() -> dict[str, Entry]:
    from . import (bayesian, book_gaps, book_gaps_b, book_gaps_c, book_gaps_d, book_gaps_e, book_gaps_e3, causal, charts, charts_batch1, charts_batch3, charts_gallery_1_2, charts_gallery_3_4,
                   charts_gallery_3_4_types, charts_gallery_5_6, charts_more, mpl_gaps, numpy_gaps,
                   charts_seaborn, checking,
                   combining, communities, formula_algebra, formula_calculus, full_distributions, full_matrices,
                   full_numpy, full_optimize, full_options, full_pictures, full_polynomial, full_signals, full_stats,
                   full_tables, full_text_files, maths_functions, hidden_factors, lines, matrix_steps, models,
                   more_words, numbers, numbers_2, numbers_3, numbers_4, numbers_5, numbers_batch1, places, planning,
                   planning_surveys, points_distances_files, signals, small_additions, starting, statistics,
                   statsmodels_batches, survival, tables, windows_groups)

    found: dict[str, Entry] = {}
    for module in (charts, charts_more, tables, numbers, statistics, models, lines, checking, survival, combining, planning,
                   communities, hidden_factors, places, small_additions, planning_surveys, causal, bayesian,
                   more_words, signals, starting, charts_batch1, charts_batch3, numbers_batch1, numbers_2, numbers_3,
                   numbers_4, numbers_5, charts_seaborn, full_tables, full_text_files, full_options, full_stats,
                   full_distributions, maths_functions, full_numpy, full_polynomial, full_optimize,
                   full_signals, full_matrices, full_pictures, formula_algebra, formula_calculus, matrix_steps,
                   windows_groups, points_distances_files, charts_gallery_1_2, charts_gallery_3_4,
                   charts_gallery_3_4_types, charts_gallery_5_6, statsmodels_batches, mpl_gaps, numpy_gaps, book_gaps,
                   book_gaps_b, book_gaps_c, book_gaps_d, book_gaps_e, book_gaps_e3):
        for entry in module.ENTRIES:
            if entry.key in found:
                raise ValueError(f"{entry.key} has two underneath entries")
            found[entry.key] = entry
    return found


def option_entries(word: str) -> list[Entry]:
    """The entries of a word's options, in the order they are written."""
    return [e for e in UNDERNEATH.values() if e.word == word and e.option]


UNDERNEATH: dict[str, Entry] = _join()


# ---------------------------------------------------------------- the one-line "Underneath" name
# Calls that only set the stage (the practice table read from its file, a figure, imports, the dict of results) are
# not named
_STAGE = {"get_example", "read_csv", "subplots", "from_pandas", "dict", "list", "len", "print", "float", "int", "array",
          "asarray", "lexsort"}


def _chain(node) -> tuple[str, list, str]:
    """A call chain as written after its first name: df.groupby(...)["marks"].mean() -> "groupby().mean()",
    with the calls inside the chain (they are part of it, not calls of their own) and the first name, "df" ("" when
    the chain starts with something else, as "; ".join(...) does)."""
    parts, inner = [], []
    while True:
        if isinstance(node, ast.Call):
            parts.append("()")
            inner.append(node)
            node = node.func
        elif isinstance(node, ast.Attribute):
            parts.append("." + node.attr)
            node = node.value
        elif isinstance(node, ast.Subscript):
            node = node.value
        else:
            if isinstance(node, ast.Name) and parts and parts[-1] == "()":
                parts.append(node.id)  # a function called by its own name: anova_oneway(...)
            break
    text = "".join(reversed(parts)).lstrip(".")
    return text, inner, node.id if isinstance(node, ast.Name) else ""


_PACKAGE_NAMES = {"polars": "Polars", "numpy": "NumPy", "scipy": "SciPy", "mpl_toolkits": "matplotlib", "sympy": "SymPy",
                  "matplotlib_venn": "matplotlib-venn"}
_OWN = "Python"  # Python's own functions and modules, and functions written in the block: no package's work


def _owners(tree) -> dict[str, str]:
    """{name: the package it comes from} for the names of a block: what is imported, and what a package gave back
    (df = pd.read_csv(...) is pandas', ax from plt.subplots() is matplotlib's, also when seaborn draws on it)."""
    owners = dict.fromkeys(dir(builtins), _OWN)
    for node in sorted((n for n in ast.walk(tree) if hasattr(n, "lineno")), key=lambda n: (n.lineno, n.col_offset)):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            for alias in node.names:
                module = (node.module if isinstance(node, ast.ImportFrom) else alias.name).split(".")[0]
                name = alias.asname or alias.name.split(".")[0]
                owners[name] = _OWN if module in sys.stdlib_module_names else _PACKAGE_NAMES.get(module, module)
        elif isinstance(node, ast.FunctionDef):
            owners.update({name: _OWN for name in [node.name, *(a.arg for a in node.args.args)]})
        elif isinstance(node, ast.Assign):
            if isinstance(node.value, ast.Lambda):
                owner = _OWN
            else:
                value = node.value
                while isinstance(value, (ast.Call, ast.Attribute, ast.Subscript)):
                    value = value.func if isinstance(value, ast.Call) else value.value
                owner = owners.get(value.id) if isinstance(value, ast.Name) else None
            owner = "matplotlib" if owner == "seaborn" else owner  # seaborn gives back matplotlib's Axes
            for target in node.targets:
                for name in target.elts if isinstance(target, ast.Tuple) else [target]:
                    if isinstance(name, ast.Name) and owner and owner != _OWN:
                        owners[name.id] = owner
    return owners


def _python_calls(source: str, library: str) -> dict[str, list[str]]:
    """{package: the calls a Python block makes to it, in the order written: "barplot()", "groupby().mean()"}, the
    package the block is about first. A boolean mask, df[df["marks"] > 50], counts as "boolean indexing"."""
    tree = ast.parse(source)
    owners = _owners(tree)
    by_package = {library: []}
    inner: set = set()
    chains = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and id(node) not in inner:
            text, calls, root = _chain(node)
            inner.update(id(c) for c in calls)
            owner = owners.get(root, library)
            if owner != _OWN or library == _OWN:
                chains.append((node.lineno, node.col_offset, text, owner))
        if isinstance(node, ast.Subscript) and isinstance(node.slice, (ast.Compare, ast.BoolOp)):
            chains.append((node.lineno, node.col_offset, "boolean indexing", library))
        elif isinstance(node, ast.Subscript) and isinstance(node.value, ast.Attribute) and node.value.attr in (
                "iloc", "loc"):
            chains.append((node.lineno, node.col_offset, node.value.attr + "[]", library))  # df.iloc[9:20]
    stage = []
    for _, _, text, owner in sorted(chains):
        first = text.split("(")[0].split(".")[0]
        found = by_package.setdefault(owner, [])
        if text and first not in _STAGE and text not in found:
            found.append(text)
        elif text and first in _STAGE and first not in _NEVER_THE_WORK and text not in stage:
            stage.append(text)
    # a block whose only call would otherwise set the stage (as_polars is pl.from_pandas(df), number_grid is
    # np.array(...).reshape(...)): that call is the work
    if not any(by_package.values()):
        by_package[library] = stage
    both = library.split(" and ")  # "SciPy and statsmodels": each one under its own name, or the two together
    if len(both) > 1:
        for name in [library] if all(by_package.get(p) for p in both) else both:
            by_package.pop(name, None)
        by_package = {name: by_package[name] for name in sorted(by_package, key=lambda n: n not in (library, *both))}
    return {package: calls for package, calls in by_package.items() if calls}


# stage calls that are never the work itself, even in a block with nothing else
_NEVER_THE_WORK = {"get_example", "subplots", "print", "dict", "list", "len"}


def _r_calls(source: str) -> list[str]:
    import re

    found = []
    for m in re.finditer(r"\b([A-Za-z][\w.]*::[\w.]+)\s*\(", source):
        if m.group(1) + "()" not in found:
            found.append(m.group(1) + "()")
    return found


def library_calls(entry: Entry) -> list[tuple[str, list[str]]]:
    """[(package, [calls])]: what the one-line "Underneath" name is made from. Each call stands under the package it
    comes from: the box of a matplotlib word that draws with seaborn's barplot() gives both."""
    out: dict = {}
    for library, language, source in entry.blocks():
        found = {library: _r_calls(source)} if language == "r" else _python_calls(source, library)
        for package, calls in found.items():
            out.setdefault(package, []).extend(c for c in calls if c not in out.get(package, []))
    return list(out.items())


def underneath_line(entry: Entry) -> str:
    """One line for the dictionary and the manual: "seaborn barplot · Polars filter" (read from the code)."""
    if entry.compare == "none":
        return entry.note
    parts = []
    for library, calls in library_calls(entry):
        if calls:
            parts.append(f"{library} " + ", ".join(calls))
    return " · ".join(parts)


def version_missing(needs: tuple) -> str:
    """"" when every "package least-version" of needs ("scipy 1.18") is installed, else what is missing, in words."""
    from importlib.metadata import PackageNotFoundError, version

    def numbers(text: str) -> tuple:
        return tuple(int(part) for part in re.findall(r"\d+", text)[:3])

    for need in needs:
        package, least = need.split()
        try:
            have = version(package)
        except PackageNotFoundError:
            return f"{package} {least} or newer (it is not installed)"
        if numbers(have) < numbers(least):
            return f"{package} {least} or newer (this computer has {have})"
    return ""
