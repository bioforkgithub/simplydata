"""Learn basic Python, and simplydata takes you from your first table to sound statistics, in plain words, with its results checked against the field's standard tools.

    import simplydata as sdata

    table = sdata.table(sdata.get_example("marks"))   # or sdata.table("results.xlsx")
    table.keep_rows_where("marks", is_above=50)
    chart = table.start_chart()                     # or sdata.chart(table)
    chart.draw_bars(x="class", y="marks")
    chart.write_title_on_top("Good marks")
    chart.save("marks.png")

Numbers too: numbers = sdata.number_list([3, 5, 2, 8]), then numbers.find_average().

New here? Type sdata.show_lesson(1), or sdata.start_30_days() for an hour a day over 30 days.
Every word: sdata.show_all_words(). One word: sdata.help("draw_bars").
The packages that did the work, and how to cite them: sdata.show_packages_used().
"""

import sys as _sys

# The packages loaded before simplydata (for sdata.show_packages_used(): "You also loaded these yourself")
_BEFORE = {_name.split(".")[0] for _name in list(_sys.modules)}

from . import _narwhals_mend  # noqa: F401  pandas zone names such as America/New_York (see the module)
from ._errors import SimplydataError
from .chart import Chart, chart
from .data import get_example
from .table import Table, table
from .numbers import NumberGrid, Numbers, make_random_numbers, number_grid, number_list
from .numbers.blocks import (NumberBlock, hide_stretching_notes, number_block, show_stretching_notes, stack_up,
                             stretch_to_same_shape)  # NumPy + SciPy phase, batch 1
from .numbers.numbers_2 import count_ways_to_choose, count_ways_to_order  # NumPy + SciPy phase, batch 2
from .numbers.block_files import show_whats_inside  # NumPy + SciPy phase, batch 2
from .words.layout import put_in_rows_and_columns, put_one_above_other, put_side_by_side
from .words.stats import draw_all_pairs
from .power import find_chance_of_finding, find_how_many_needed
from .designs import make_design_table, make_random_assignments
from .finding import find_where_biggest, find_where_smallest, solve
from .distributions import distribution
from ._sdata_tests import compare_averages, compare_counts, find_correlation_from  # find_correlation_from: book gaps, batch B
from .risks import compare_rates, compare_risks, compare_to_truth
from ._dates import make_run_of_dates
from ._waves import find_inverse_fourier_transform, make_wave, make_window_shape
from .systems import System, frequency_filter, system
from ._sql import run_sql  # tables phase, batch 3: SQL on files, with DuckDB
from ._formula import formula  # numbers phase, batch 3: exact maths with SymPy (simplydata[exact])
from ._calculus import find_area_under, find_path_over_time, find_volume_under  # numbers phase, batch 3
from ._calculus import find_sum_of_series  # numbers phase, batch 4: sums of series with SymPy
from .colours import change_colour, pick_colours_with_sliders, show_colours  # seaborn's colour tools
from ._sensitivity import find_sensitivity_of  # families for 100 %, batches 3-4: SciPy sobol_indices
from ._parameter_finder import find_parameter_that_gives  # families for 100 %, batches 5-6: scipy.special inverses
from ._special_points import find_area_points, find_zeros_of  # families for 100 %, 2.3 (maths family)
from .numbers.special_grids import make_coordinate_grids  # families for 100 %, batch 11: NumPy meshgrid, indices
from ._polynomial import polynomial  # families for 100 %, batch 13 (G5): NumPy, scipy.special and SymPy polynomials
from ._pairing import find_best_pairing  # families for 100 %, batch 14: SciPy linear_sum_assignment
from ._boundary import find_path_between_ends  # families for 100 %, batch 15: SciPy solve_bvp
from ._curves import curve_through_points  # families for 100 %, batch 16: SciPy splines (G6)
from ._matrix_equations import solve_matrix_equation  # families for 100 %, batch 19: Lyapunov, Sylvester, Riccati
from ._solve_more import (check_solution, find_product_of_series, list_ways_to_choose,  # families for 100 %,
                          list_ways_to_order)  # batches 24-26: SymPy checksol, product, subsets, variations
from ._spread_points import make_spread_out_points  # batch 32 (S1): SciPy stats.qmc

# Last, on purpose: the old names sdata.words and sdata.numbers (defined below) must win over the subpackages
# simplydata.words and simplydata.numbers (sdata.table wins over its subpackage the same way, by being imported
# after it).
from .learn import help, show_all_words, show_lesson  # noqa: E402
from .learn_days import go_to_next_day, show_answers, show_day, show_today, start_30_days  # noqa: E402
from ._cite import show_packages_used  # noqa: E402
from ._memory_word import use_memory_up_to  # noqa: E402  memory batch 1: the memory guard's limit
from ._answer_lines import hide_answer_lines  # noqa: E402  approved by Manish 2026-11-30: answer lines hidden
from ._script_look import use_colours, use_style  # noqa: E402  missing-pieces names D3 (2026-11-30)

__version__ = "0.3.0"

# Old names (they stopped working in version 0.3.0 and stop with the new name): old -> new.
# They are never listed in __all__, sdata.show_all_words() or the lessons.
_OLD_WORDS = {
    "example": "get_example", "pairs": "draw_all_pairs", "side_by_side": "put_side_by_side",
    "one_above_other": "put_one_above_other", "grid": "put_in_rows_and_columns",
    "random_numbers": "make_random_numbers", "how_many_needed": "find_how_many_needed",
    "chance_to_find": "find_chance_of_finding", "dates": "make_run_of_dates",
    "inverse_fourier_transform": "find_inverse_fourier_transform", "wave": "make_wave",
    "window_shape": "make_window_shape", "find_smallest": "find_where_smallest", "find_biggest": "find_where_biggest",
    "words": "show_all_words", "lesson": "show_lesson", "today": "show_today", "day": "show_day",
    "answers": "show_answers", "next_day": "go_to_next_day",
    # 2026-11-27: number_list matches number_grid and number_block
    "numbers": "number_list",
}


# words and numbers are also the names of subpackages, so these two stand in front of them and stop like the
# other old names (they stopped working in version 0.3.0).
def words(*args, **kwargs):
    """Old name of sdata.show_all_words(): it stopped working in version 0.3.0."""
    from ._errors import old_word_error

    raise old_word_error("words", _OLD_WORDS, prefix="sdata.")


def numbers(*args, **kwargs):
    """Old name of sdata.number_list(): it stopped working in version 0.3.0."""
    from ._errors import old_word_error

    raise old_word_error("numbers", _OLD_WORDS, prefix="sdata.")


def __getattr__(name):
    """sdata.<name> that does not exist: an old name stops with the new name; names from other tools
    (sdata.minimize, sdata.curve_fit ...) point to the simplydata word and never run; other names get a
    did-you-mean."""
    if name.startswith("_"):
        raise AttributeError(f"module 'simplydata' has no attribute {name!r}")
    from ._errors import missing_sdata_word, old_word_error

    raise old_word_error(name, _OLD_WORDS, prefix="sdata.") or missing_sdata_word(name, __all__)


def __dir__():
    """dir(sdata) and tab completion: the words, without the modules they are written in (colours, data,
    learn ...), which Python lists among the names once imported (Python merge, 2026-12-01)."""
    import types

    return sorted(n for n, v in globals().items() if not isinstance(v, types.ModuleType))


__all__ = [
    "Chart", "NumberBlock", "NumberGrid", "Numbers", "SimplydataError", "System", "Table", "change_colour", "chart",
    "check_solution", "compare_averages",
    "compare_counts", "compare_rates", "compare_risks", "compare_to_truth", "count_ways_to_choose",
    "count_ways_to_order", "distribution", "draw_all_pairs", "find_area_points", "find_area_under",
    "find_chance_of_finding", "find_correlation_from",
    "find_how_many_needed", "find_inverse_fourier_transform", "find_parameter_that_gives", "find_path_over_time",
    "find_product_of_series",  # families for 100 %, batches 24-26
    "find_sensitivity_of", "find_sum_of_series", "make_coordinate_grids", "polynomial", "find_volume_under",
    "find_best_pairing",  # families for 100 %, batch 14
    "find_path_between_ends",  # families for 100 %, batch 15
    "curve_through_points",  # families for 100 %, batch 16
    "find_where_biggest", "find_where_smallest", "find_zeros_of", "formula", "frequency_filter", "get_example",
    "go_to_next_day",
    "help", "hide_answer_lines", "hide_stretching_notes", "list_ways_to_choose", "list_ways_to_order", "make_design_table",
    "make_random_assignments", "make_random_numbers",
    "make_run_of_dates", "make_spread_out_points", "make_wave", "make_window_shape", "number_block", "number_grid",
    "number_list",
    "pick_colours_with_sliders",
    "put_in_rows_and_columns",
    "put_one_above_other", "put_side_by_side", "run_sql", "show_all_words", "show_answers", "show_day", "show_lesson",
    "show_colours", "show_packages_used", "show_stretching_notes", "show_whats_inside", "show_today", "solve",
    "solve_matrix_equation",  # families for 100 %, batch 19
    "stack_up", "start_30_days",
    "stretch_to_same_shape", "system", "table", "use_colours", "use_memory_up_to", "use_style", "__version__",
]

# Remember the packages that do the work behind each word (sdata.show_packages_used()), and print the short list
# at the end of a script
from . import _cite  # noqa: E402

_cite.BEFORE_SIMPLYDATA.update(_BEFORE)
_cite.install(globals())
_cite.register_at_exit()
del _BEFORE
