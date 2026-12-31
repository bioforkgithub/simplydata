"""The plan of the book "Understanding N Packages": its chapters, their programs, and the words of each program.

Approved by the owner on 2026-11-30 (the outline in the private design folder). docs/make_book.py reads this file;
docs/book/steps.py holds the text of every step. tests/test_book.py checks that every word of simplydata is in
exactly one program, in its home chapter (the rule in home_of below).

An item of a program is a word as learn.GROUPS names it ("table.keep_rows_where"), an option entry of the
UNDERNEATH registry ("table.explain crossed_with="), or "doc:<text>" for an R use that is listed in
docs/what_simplydata_handles.md but has no UNDERNEATH entry of its own yet.

"""

from __future__ import annotations

import collections
from typing import NamedTuple

# ------------------------------------------------------------------------------------------------ the Python chapters
# (key, title, what the package is for, [(program title, practice table, [words]), ...]); "-" = no practice table
START = ("START", "Before you start: simplydata's own words",
         "These words belong to simplydata itself. They do not hand work to another package. They help you find "
         "words, read lessons, follow the 30-day guide and see which packages did the work.", [
    ("Getting help and seeing the packages", "marks",
     ["sdata.show_all_words", "sdata.help", "sdata.show_lesson", "sdata.show_packages_used", "sdata.use_memory_up_to",
      "sdata.hide_answer_lines"]),
    ("The 30-day guide", "-",
     ["sdata.start_30_days", "sdata.show_today", "sdata.show_day", "sdata.show_answers", "sdata.go_to_next_day"]),
])

PANDAS = ("pandas", "simplydata and pandas",
          "pandas works with tables. A table has rows and columns, like a sheet in Excel. With pandas you can read a "
          "table from a file, look at it, choose rows and columns, clean it, sum it up, join it with another table "
          "and save it again.", [
    ("Reading a table and looking at it", "marks",
     ["sdata.get_example", "sdata.table", "table.show_first_rows", "table.show_last_rows", "table.show",
      "table.get_column_names", "table.describe_columns", "table.count_rows", "table.count_columns",
      "table.find_memory_used"]),
    ("Taking out one piece, and checking a table", "marks",
     ["table.get_column", "table.get_row", "table.get_cell_at", "table.get_cell_where", "table.check_if_all_values_in",
      "table.check_if_any_value_in", "table.check_if_sorted_by", "table.check_if_same_as", "table.show_differences_from"]),
    ("Choosing and naming columns", "fjord_stations",
     ["table.keep_columns", "table.remove_columns", "table.keep_columns_by_position", "table.remove_columns_by_position",
      "table.rename_column", "table.rename_columns", "table.clean_column_names", "table.move_columns"]),
    ("Choosing rows", "marks",
     ["table.keep_rows_where", "table.remove_rows_where", "table.keep_first_rows", "table.keep_last_rows",
      "table.keep_rows_by_position", "table.remove_rows_by_position", "table.reverse_rows", "table.keep_random_rows",
      "table.keep_biggest_rows", "table.keep_smallest_rows", "table.remove_biggest_rows",
      "table.remove_smallest_rows"]),
    ("Repeated rows, unusual rows and whole groups", "school",
     ["table.remove_duplicate_rows", "table.show_duplicate_rows", "table.repeat_each_row_by",
      "table.show_rows_with_outliers", "table.remove_rows_with_outliers", "table.keep_groups_where",
      "table.remove_groups_where"]),
    ("Empty cells", "shop",
     ["table.count_empty_cells_in", "table.show_rows_with_empty_cells_in", "draw_map_of_empty_cells",
      "table.remove_rows_with_empty_cells_in", "table.remove_rows_that_are_all_empty",
      "table.remove_columns_that_are_all_empty", "table.fill_empty_cells_in", "table.fill_empty_cells_from",
      "table.add_is_empty_column"]),
    ("Changing the kind of values in a column", "marks",
     ["table.turn_into_numbers", "table.turn_into_text", "table.turn_into_dates", "table.turn_into_lengths_of_time",
      "table.turn_into_categories", "table.turn_into_yes_or_no", "table.replace_values_in", "table.round_numbers_in",
      "table.change_column"]),
    ("Tidying text", "fruit",
     ["table.remove_extra_spaces_in", "table.turn_into_lowercase", "table.turn_into_uppercase",
      "table.turn_into_title_case", "table.turn_into_sentence_case", "table.turn_into_swapped_case",
      "table.turn_into_backwards_text", "table.turn_into_standard_characters"]),
    ("Sorting, ranks and new columns", "marks",
     ["table.sort_by", "table.add_rank_column", "table.add_group_column", "table.add_z_score_column",
      "table.add_row_summary_column", "table.add_row_number_column", "order_x", "order_y", "order_legend"]),
    ("Working inside text", "fjord_samples",
     ["table.add_column_with_part_of_text", "table.split_column", "table.replace_text_in", "table.split_into_rows",
      "table.add_zeros_in_front_of", "table.fill_text_to_length_in", "table.repeat_text_in",
      "table.break_text_into_lines_in"]),
    ("Dates and times", "river",
     ["sdata.make_run_of_dates", "table.add_missing_dates", "table.round_dates_in", "table.change_part_of_date_in",
      "table.change_time_zone_in", "table.add_time_and_event_columns"]),
    ("Row after row", "shop",
     ["table.add_previous_value_column", "table.add_change_column", "table.add_running_column",
      "table.add_rolling_column", "table.add_smoothed_column", "table.add_run_number_column"]),
    ("Summing up a table", "marks",
     ["table.count_each", "table.find_average_of", "table.find_total_of", "table.find_smallest_of",
      "table.find_biggest_of", "table.find_standard_deviation_of", "table.find_percent_of_rows_where",
      "table.count_different_values_in", "table.get_different_values_in", "table.find_most_common_of"]),
    ("Joining and reshaping tables", "weather",
     ["table.join_with", "table.add_rows_from", "table.add_columns_from", "table.keep_rows_found_in", "table.remove_rows_found_in",
      "table.gather_into_rows", "table.spread_into_columns", "table.swap_rows_and_columns",
      "table.add_missing_combinations_of", "table.spread_into_yes_no_columns"]),
    ("Group by group, going back, and saving", "marks",
     ["table.make_one_table_for_each_group_in", "table.run_on_each_group", "table.run", "table.undo", "table.redo",
      "table.show_steps",
      "table.start_again", "table.make_copy", "table.save", "table.as_list"]),
    ("From lists of numbers to tables", "weather",
     ["nums.fill_empty_numbers", "nums.count_each", "nums.turn_into_table", "nums.save", "dist.turn_into_table"]),
])

POLARS = ("Polars", "simplydata and Polars",
          "Polars also works with tables, like pandas, but it is built for speed and for very big tables. "
          "simplydata uses the same words for a Polars table, so you only need to say that you want the fast "
          "engine.", [
    ("The same table on a fast engine", "shop",
     ["table.as_polars", "table.as_pandas", "table.add_column", "table.add_column_with_part_of_date"]),
])

DUCKDB = ("DuckDB", "simplydata and DuckDB",
          "DuckDB answers questions about tables written in SQL, the language of databases. simplydata "
          "lets it read a table you have or files on this computer.", [
    ("Asking a table questions in SQL", "river", ["table.run_sql", "sdata.run_sql"]),
])

NUMPY = ("NumPy", "simplydata and NumPy",
         "NumPy works with numbers that are not in a table: a list of numbers, a grid of numbers (rows and columns) "
         "or a block of numbers with more directions. It does maths on all the numbers at once, very fast.", [
    ("Making a list of numbers and looking at it", "weather",
     ["sdata.number_list", "sdata.make_random_numbers", "nums.show", "nums.show_first_numbers",
      "nums.show_last_numbers", "nums.get_number_at", "nums.count", "nums.count_empty_numbers",
      "nums.find_kind_of_numbers", "nums.find_memory_used"]),
    ("Maths on a list, in words", "weather",
     ["nums.add", "nums.subtract", "nums.times", "nums.divide_by", "nums.raise_to_power", "nums.take_square_root",
      "nums.take_cube_root", "nums.take_absolute_value", "nums.round_to", "nums.take_log", "nums.take_exp"]),
    ("Running totals, changes and products", "weather",
     ["nums.turn_into_running_total", "nums.turn_into_changes", "nums.turn_into_slopes", "nums.convolve_with",
      "nums.find_product", "nums.find_dot_product_with", "nums.find_cross_product_with", "nums.find_size",
      "nums.work_on_bits"]),
    ("Rounding, angles and positions", "stations",
     ["nums.round_down", "nums.round_up", "nums.take_whole_part", "nums.turn_into_whole_numbers",
      "nums.turn_into_decimal_numbers", "nums.change_angles_to", "nums.take_sin", "nums.take_cos", "nums.take_tan",
      "draw_wind_rose", "nums.find_where_biggest", "nums.find_where_smallest", "nums.make_pair_table_with"]),
    ("Choosing numbers from a list", "weather",
     ["nums.keep_each_number_that", "nums.remove_each_number_that", "nums.keep_first_numbers",
      "nums.keep_last_numbers", "nums.keep_random_numbers", "nums.keep_numbers_by_position",
      "nums.remove_numbers_by_position", "nums.remove_duplicate_numbers", "nums.replace_each_number_that",
      "nums.remove_empty_numbers"]),
    ("Sorting, bins and two lists together", "weather",
     ["nums.sort", "nums.reverse", "nums.turn_into_ranks", "nums.count_in_bins", "nums.find_bin_of_each", "nums.find_positions_where",
      "nums.keep_numbers_also_in", "nums.remove_numbers_also_in", "nums.keep_numbers_in_only_one",
      "nums.join_numbers_with"]),
    ("Yes or no for each number", "weather",
     ["nums.turn_into_yes_or_no", "nums.keep_numbers_where", "nums.remove_numbers_where", "nums.replace_numbers_where",
      "nums.count_numbers_that", "nums.check_if_any_number", "nums.check_if_all_numbers", "nums.check_if_same_as"]),
    ("Summing up a list", "fruit",
     ["nums.find_average", "nums.find_median", "nums.find_total", "nums.find_smallest", "nums.find_biggest",
      "nums.find_standard_deviation", "nums.find_percentile", "nums.count_different_values",
      "nums.find_most_common", "nums.find_summary", "table.find_median_of", "table.find_percentile_of"]),
    ("Random picks, going back, and handing over", "weather",
     ["nums.make_random_picks", "nums.undo", "nums.redo", "nums.show_steps", "nums.start_again", "nums.make_copy",
      "nums.as_numpy"]),
    ("Making a grid of numbers and looking at it", "island",
     ["sdata.number_grid", "nums.make_number_grid", "grid.count_rows", "grid.count_columns", "grid.find_shape",
      "grid.show_first_rows", "grid.show_last_rows", "grid.get_number_at", "grid.get_row", "grid.get_column",
      "grid.get_all_numbers"]),
    ("Changing a grid", "island",
     ["grid.keep_rows_by_position", "grid.keep_columns_by_position", "grid.remove_rows_by_position",
      "grid.remove_columns_by_position", "grid.keep_rows_where", "grid.remove_rows_where",
      "grid.replace_each_number_that", "grid.find_positions_where", "grid.swap_rows_and_columns", "grid.add_border",
      "grid.get_part", "grid.replace_part", "sdata.make_coordinate_grids"]),
    ("Grid maths: matrices and pairs", "island",
     ["grid.multiply_as_matrix_by", "grid.find_determinant", "grid.find_rank", "grid.find_size",
      "grid.find_condition_number", "grid.find_summary", "grid.do_row_step", "grid.do_column_step", "grid.add_rows", "grid.add_columns",
      "grid.get_numbers_at_pairs", "grid.get_numbers_from_each_row_at"]),
    ("Blocks of numbers: making, choosing and saving", "island",
     ["sdata.number_block", "block.find_shape", "block.count_directions", "block.get_number_at",
      "block.keep_by_position_in", "block.remove_by_position_in", "block.change_shape_to", "block.add_direction",
      "block.remove_directions_of_size_one", "block.save"]),
    ("Blocks of numbers: turning, moving and joining", "island",
     ["block.swap_directions", "block.move_direction", "block.rotate", "block.reverse", "block.move_round_by",
      "block.insert_numbers", "block.repeat_each_number", "block.repeat_whole_block", "block.add_numbers_from",
      "block.split_into_pieces", "block.split_into_one_block_per", "sdata.stack_up"]),
    ("Stretching blocks to fit each other", "island",
     ["block.show_how_it_lines_up_with", "block.stretch_to", "sdata.stretch_to_same_shape",
      "sdata.hide_stretching_notes", "sdata.show_stretching_notes", "block.find_summary",
      "block.find_dot_product_with"]),
    ("Curves, spectra and joined systems", "weather",
     ["fit_curve", "table.find_spectrum_of", "system.find_steady_gain", "system.feed_into", "system.add",
      "system.add_feedback"]),
])

SCIPY = ("SciPy", "simplydata and SciPy",
         "SciPy is a toolbox for science. It has the statistical tests, the named distributions (like the normal "
         "curve), ways to fit lines and curves, to solve equations, to find areas, to filter signals and to work "
         "with grids as matrices or as pictures.", [
    ("Comparing averages and shapes", "clinic",
     ["table.compare_averages_of", "table.compare_before_and_after", "table.compare_average_to",
      "table.compare_shape_to", "table.compare_shapes_of"]),
    ("Comparing counts and rates", "clinic",
     ["table.compare_counts_of", "table.compare_counts_to", "sdata.compare_counts", "table.compare_rates"]),
    ("Summaries with intervals, correlation and z-scores", "marks",
     ["table.find_summary_of", "table.find_interval_of", "nums.find_interval", "table.find_correlation_between",
      "nums.find_correlation_with", "nums.turn_into_z_scores", "table.change_unit_in"]),
    ("Fitting lines and curves", "growth",
     ["table.fit_line", "fit_line", "table.fit_curve", "table.fit_formula", "fit_formula", "draw_curve",
      "table.find_best_power_of"]),
    ("Finding the lowest point, and solving", "-",
     ["sdata.find_where_smallest", "sdata.find_where_biggest", "sdata.solve", "sdata.find_zeros_of",
      "sdata.polynomial", "nums.take_function", "sdata.find_sensitivity_of", "sdata.find_best_pairing",
      "sdata.find_area_points"]),
    ("Areas, volumes and paths", "-",
     ["sdata.find_area_under", "sdata.find_volume_under", "nums.turn_into_running_area",
      "nums.turn_into_running_area test_method=", "sdata.find_path_between_ends"]),
    ("Values between known points", "island",
     ["table.find_values_at", 'table.find_values_at joined_by="smooth triangles"', "table.make_map_of",
      'table.find_values_at joined_by="rational curve"', 'table.find_values_at joined_by="polynomial"']),
    ("A smooth curve through points, and what it tells you", "growth",
     ["sdata.curve_through_points", "curve.find_value_at",
      "curve.find_slope_at", "curve.find_area_between", "curve.find_zeros", "curve.turn_into_slope_curve",
      "curve.turn_into_area_curve", "curve.show_pieces", "curve.show_knots", "curve.as_scipy"]),
    ("Distributions by their names", "-",
     ["sdata.distribution", "dist.show_parameters", "dist.show_summary", "dist.find_chance_that_value",
      "dist.find_density_at", "dist.find_percentile", "dist.find_cut_off", "dist.find_middle_range",
      "dist.find_average", "dist.find_median", "dist.find_standard_deviation", "dist.find_variance"]),
    ("Fitting a distribution, and random numbers from it", "marks",
     ["nums.fit_distribution", "fit_distribution", "draw_qq_dots",
      "table.compare_distributions_for", "dist.make_random_numbers", "dist.take_function",
      "sdata.find_parameter_that_gives"]),
    ("Distances between rows, and clusters", "meadow",
     ["table.find_distances_between_rows", "table.find_distances_to_rows_of", "table.add_clusters",
      "draw_cluster_tree"]),
    ("Places, directions and spread-out points", "stations",
     ["table.find_nearest_rows_to", "table.find_average_direction_of", "table.find_fence_around",
      "table.find_triangles_between_points", "table.find_regions_around_points", "sdata.make_spread_out_points"]),
    ("Peaks, dips and spectra", "sensor",
     ["table.find_each_peak_that", "nums.find_each_peak_that", "table.find_each_dip_that", "nums.find_each_dip_that",
      "nums.find_spectrum", "draw_spectrum", "nums.remove_trend", "nums.smooth"]),
    ("Filters and envelopes", "sensor",
     ["sdata.frequency_filter", "table.add_filtered_column", "nums.keep_each_frequency_that",
      "nums.remove_each_frequency_that", "nums.find_envelope", "table.add_envelope_column",
      "nums.find_coherence_with", "nums.find_phase_locking_to"]),
    ("Waves, windows and transforms", "sensor",
     ["sdata.make_wave", "sdata.make_window_shape", "nums.take_fourier_transform",
      "sdata.find_inverse_fourier_transform", "nums.take_cosine_transform", "grid.take_fourier_transform",
      "grid.take_cosine_transform", "nums.deconvolve_by", "nums.change_time_step"]),
    ("Systems: how they answer a push", "-",
     ["sdata.system", "system.find_step_response", "system.find_impulse_response", "system.find_response_to",
      "system.find_frequency_response", "system.find_poles", "system.find_zeros", "system.check_if_stable",
      "system.turn_into_steps", "system.turn_into_table", "system.move_poles_to"]),
    ("Solving with a grid of numbers (matrices, part 1)", "-",
     ["grid.solve_for", "grid.take_inverse", "grid.solve_for with_best_fit=", "sdata.solve_matrix_equation",
      "grid.find_eigenvalues"]),
    ("Breaking a matrix down, and matrix functions (matrices, part 2)", "-",
     ["grid.break_down", "grid.find_null_space", "grid.find_column_space", "grid.take_matrix_exp", "grid.take_matrix_function",
      "grid.find_best_rotation_to", "grid.find_angles_to"]),
    ("Grids as pictures: smoothing, edges and patches", "island",
     ["grid.smooth", "grid.find_edges", "grid.find_each_patch_that", "grid.split_touching_patches",
      "grid.change_patch_shapes"]),
    ("Grids as pictures: distances, resizing and moving", "island",
     [ "grid.find_distance_to_nearest", "grid.change_size_to", "grid.rotate",
      "grid.move_and_stretch_by", "grid.convolve_with", "grid.find_envelope"]),
    ("Blocks, chances and counting the ways", "island",
     ["block.find_values_at", "block.smooth", "block.change_size_to", "nums.turn_into_log_odds",
      "nums.turn_into_chances", "sdata.count_ways_to_choose", "sdata.count_ways_to_order"]),
])

SYMPY = ("SymPy", "simplydata and SymPy",
         "SymPy does exact maths with letters, the way you do it on paper. It keeps 1/3 as 1/3, not 0.333. It can "
         "make a formula simpler, find its slope and its area, solve it, and work with whole numbers and grids "
         "exactly.", [
    ("A formula and its parts", "-",
     ["sdata.formula", "f.find_value_at", "f.put_in", "f.show_as_decimal", "f.show_as_latex", "f.list_terms",
      "f.find_degree", "f.show_as_tree", "f.show_as_code", "f.as_sympy", "f.undo", "f.redo"]),
    ("Making a formula simpler", "-",
     ["f.make_simpler", "f.turn_into_sum", "f.turn_into_product", "f.group_by_powers_of",
      "f.turn_into_partial_fractions", "f.turn_into_one_fraction", "f.split_into_top_and_bottom",
      "f.find_repeated_parts", "f.divide_by", "f.find_common_factor_with", "f.find_common_multiple_with"]),
    ("Slopes, areas and limits", "-",
     ["f.find_slope_formula", "f.find_area_formula", "f.find_limit_as", "f.find_taylor_series",
      "f.find_turning_points", "f.find_where_undefined", "f.find_area_along_path", "f.find_hessian",
      "f.find_wronskian", "f.find_length_of_curve"]),
    ("Roots, facts and checks", "-",
     ["f.find_roots", "sdata.check_solution", "f.find_fact", "f.check_if_always", "f.find_period",
      "f.find_fourier_series", "f.find_residue_at", "f.take_transform"]),
    ("Exact sums, paths and counting", "-",
     ["sdata.find_sum_of_series", "sdata.find_product_of_series", "sdata.find_path_over_time",
      "sdata.list_ways_to_choose", "sdata.list_ways_to_order", 'sdata.list_ways_to_choose how_many="all sizes"',
      'sdata.count_ways_to_choose how_many="all sizes"']),
    ("Exact fractions and whole numbers", "-",
     ["nums.show_as_fraction", "nums.check_if_prime", "nums.find_prime_factors", "nums.find_prime_factors show=",
      "nums.find_number_fact", "nums.change_unit"]),
    ("Exact grids", "-",
     ["grid.check_if_grid_is", "grid.find_staircase_form", "grid.find_permanent", "grid.make_columns_orthogonal",
      "grid.find_fact"]),
])

MATPLOTLIB = ("matplotlib", "simplydata and matplotlib",
              "matplotlib draws charts. It gives every chart its canvas, its axes, its titles and its legend, and it "
              "draws the special charts: pie, polar, contour, 3D, arrows and shapes. You can save the chart as a "
              "picture or a PDF.", [
    ("Starting, showing, saving and reading back a chart", "marks",
     ["show", "save", "set_size", "use_style", "sdata.use_style", "get_size", "get_numbers_drawn",
      "get_text_drawn", "get_scales_drawn", "get_look_drawn", "say_what_it_shows", "as_matplotlib"]),
    ("Going back, copies and drawing onto a chart", "marks",
     ["undo", "redo", "make_copy", "start_again", "draw_border_round_page", "draw_onto"]),
    ("Words on a chart", "marks",
     ["write_title_on_top", "write_small_title_under_title", "hide_title", "write_caption_at_bottom", "label_x",
      "label_y", "write_note", "use_font_size", "use_font", "write_names_on_dots", "write_numbers_on_bars",
      "write_letter"]),
    ("Axes and their ranges", "weather",
     ["set_range_x", "set_range_y", "set_space_around_data", "flip_x", "flip_y", "use_log_scale_y",
      "use_log_scale_x", "use_scale_x", "use_scale_y", "add_second_y", "add_second_x",
      "put_axes_through_zero"]),
    ("Ticks, labels and the shape of the chart", "marks",
     ["put_ticks_y", "put_ticks_x", "write_ticks_x_as", "make_square", "use_true_shape", "rotate_labels_x",
      "rotate_labels_y", "use_frame_colour"]),
    ("Showing and hiding ticks and the frame", "marks",
     ["hide_ticks_x", "show_ticks_x", "hide_ticks_y", "show_ticks_y", "show_small_ticks_x", "show_small_ticks_y",
      "hide_small_ticks_x", "hide_small_ticks_y", "hide_frame", "show_frame"]),
    ("Grid lines, legend and background", "weather",
     ["show_grid", "hide_grid", "label_legend", "put_legend_at_top", "put_legend_at_bottom", "put_legend_on_left",
      "put_legend_on_right", "hide_legend", "use_background_colour"]),
    ("Lines, shading and error bars", "growth",
     ["draw_line_at_x", "draw_line_at_y", "shade_between_x", "shade_between_y", "shade_where", "draw_error_bars",
      "draw_line_with_slope", "draw_smooth_line", "draw_side_histograms", "draw_answer_bars"]),
    ("More kinds of chart, and shapes", "fruit",
     ["draw_pie", "draw_area", "draw_sticks", "draw_event_lines", "draw_band", "draw_polar", "draw_time_bars",
      "draw_rectangle", "draw_circle", "draw_oval", "draw_polygon", "draw_arrow", "draw_triangles_between_points",
      "draw_shared_circles"]),
    ("Maps of values and the colour bar", "island",
     ["draw_contour", "label_colour_bar", "put_colour_bar_inside", "show_counts_on_colour_bar",
      "hide_counts_on_colour_bar", "draw_flow_arrows", "draw_surface", "draw_hexagon_bins",
      "sdata.pick_colours_with_sliders", "draw_flow_bands"]),
    ("Several charts, moving charts and web pages", "weather",
     ["draw_one_chart_for_each_group_in", "sdata.put_side_by_side", "sdata.put_one_above_other",
      "sdata.put_in_rows_and_columns", "add_zoom_box", "animate", "show_when_pointing", "add_range_bar_x",
      "show_in_web_page"]),
    ("Charts in 3D", "island",
     ["draw_contour_3d", "label_z", "set_range_z", "put_ticks_z", "look_from", "flip_z", "draw_dots_3d",
      "use_log_scale_z", "use_scale_z", "draw_lines_3d", "draw_sticks_3d", "draw_bars_3d", "draw_cubes_3d",
      "draw_flow_arrows_3d"]),
    ("Charts for survival, studies, time and signals", "trial",
     ["draw_survival_curves", "draw_forest_plot", "dist.draw_chart", "draw_trend_and_season",
      "draw_autocorrelation_bars", "draw_lag_dots", "draw_cross_correlation_bars", "draw_peak_dots",
      "draw_spectrum_over_time", "system.draw_chart"]),
])

SEABORN = ("seaborn", "simplydata and seaborn",
           "seaborn draws the everyday charts of statistics: bars, lines, dots, histograms, boxes, violins and "
           "heatmaps. It reads the table for you, makes the groups, and chooses good colours.", [
    ("Your first charts: bars, lines and dots", "marks",
     ["sdata.chart", "table.start_chart", "nums.start_chart", "draw_bars", "draw_lines", "draw_dots"]),
    ("Charts of how values spread: histograms, boxes, violins and heatmaps", "weather",
     ["draw_histogram", "draw_boxes", "draw_violins", "draw_heatmap", "draw_dashes"]),
    ("Charts that sum up the data", "marks",
     ["show=", "error=", "draw_count_bars", "draw_density", "draw_cumulative_share", "draw_all_dots",
      "draw_rug_lines", "draw_interaction_lines", "draw_residual_dots", "sdata.draw_all_pairs"]),
    ("Colours, shapes and legends", "island",
     ["use_colour", "use_colours", "sdata.use_colours", "use_colour_scale", "use_shapes", "show_legend", "put_legend_inside",
      "add_to_legend", "sdata.show_colours", "sdata.change_colour"]),
    ("The colour bar, extra axes and a chart inside a chart", "weather",
     ["put_colour_bar_at_bottom", "put_colour_bar_at_top", "put_colour_bar_at_left", "hide_colour_bar", "show_colour_bar",
      "put_ticks_colour_bar", "write_ticks_y_as", "add_third_y", "write_names_at_end_of_lines",
      "break_between_y", "put_chart_inside"]),
])

STATSMODELS = ("statsmodels", "simplydata and statsmodels (with patsy)",
               "statsmodels fits statistical models: it explains one column by others and says how sure it is. It "
               "also has survival curves, risks and rates, time series and sample sizes. patsy, which comes with "
               "statsmodels, turns a short formula into the columns a model needs.", [
    ("Explaining one column by others", "school",
     ["table.explain", "table.add_predicted_column", "table.check_model_of", "table.show_rows_that_pull_model",
      "table.compare_models"]),
    ("Pairs of groups, spreads, percents and distributions", "school",
     ["table.compare_each_pair_of", "table.compare_spreads_of", "table.compare_percent_to",
      "table.fit_distribution_to", "table.find_likely_values_below_limit_of", "draw_share_tiles"]),
    ("Risks, rates, agreement and many p-values", "clinic",
     ["table.compare_risks", "sdata.compare_risks", "table.find_rate_of", "table.compare_to_truth",
      "table.find_agreement_between", "table.add_adjusted_p_value_column", "table.check_random_order"]),
    ("Survival: how long until something happens", "trial",
     ["table.find_survival_over_time", "table.find_survival_over_time at_time_points=", "table.compare_survival",
      "table.compare_survival allowing_for=", "table.explain_survival"]),
    ("Time series: trend, season and forecasts", "visitors",
     ["table.add_trend_and_season", "table.find_autocorrelation_of", "table.forecast",
      'table.forecast show="what helps predict"', "nums.find_autocorrelation"]),
    ("Principal components, and how many you need", "meadow",
     ["table.add_principal_components", "table.find_principal_components_of", "sdata.find_how_many_needed",
      "sdata.find_chance_of_finding"]),
])

XARRAY = ("xarray", "simplydata and xarray",
          "xarray works with blocks of numbers whose directions have names, such as time, depth and place. You can "
          "choose by a name or a date instead of a position, and read and save netCDF files.", [
    ("Blocks with named directions", "island",
     ["block.find_direction_names", "block.add_labels_to", "block.get_labels_of", "block.keep_where",
      "block.remove_where", "block.get_numbers_nearest_to", "block.find_average",
      "block.turn_into_change_from_average", "sdata.show_whats_inside"]),
])

# ------------------------------------------------------------------------------------------------ the R chapters
# (key, field title, what the packages are for, [R packages], [(program title, practice table, [items]), ...])
R = [
    ("R1", "Mixed models and model averages",
     "These R packages fit models for data in groups, such as pupils in classes in schools, or the same person "
     "measured many times, and give the average of each group after the other columns are allowed for.",
     ["lme4", "lmerTest", "pbkrtest", "performance", "emmeans", "afex", "nlme", "geepack", "Rmisc"], [
        ("Groups: pupils in schools, patients over time", "school",
         ["table.explain grouped_by=", "table.explain own_slope_for=", "table.explain grouped_by= a list",
          "table.explain crossed_with=", 'table.explain p_value_by="satterthwaite"', "table.compare_models grouped_by=",
          'table.explain grouped_by= with outcome="yes or no"', 'table.explain grouped_by= with outcome="counts"',
          "table.find_group_levels_of", "doc:show_rows_that_pull_model (groups that pull the model) - lme4",
          "table.compare_averages_of matched_by=", "table.compare_averages_of grouped_by=",
          'table.explain within_groups="in time order"', "draw_error_bars matched_by="]),
        ("Model averages, unequal spread and rows in time order", "school",
         ["table.find_model_averages_of", "table.find_model_averages_of comparing=\"each with the first\"",
          "table.find_model_averages_of within_each_group_in=", "table.find_model_averages_of over_range_of=",
          "table.explain spread_changes_with=", "table.explain neighbours_alike_in_order_of=",
          "table.explain neighbours_alike_in_order_of= with grouped_by=",
          # book gaps, batch E1: the siblings of p_value_by="satterthwaite" and matched_by= (the first program is full)
          'table.explain p_value_by="kenward-roger"', 'table.compare_averages_of test_method="huynh-feldt"']),
    ]),
    ("R2", "More kinds of models, lines and dose-response",
     "These R packages fit the models Python does not have, or does not fit the way R does: counts with many "
     "zeros, shares, percentiles, smooth curves, the lasso, lines for comparing two methods, lines that bend and "
     "dose-response curves.",
     ["stats", "car", "nnet", "betareg", "pscl", "mgcv", "sandwich", "quantreg", "mice", "miceadds", "glmnet",
      "boot", "drc", "segmented", "smatr", "mcr"], [
        ("Counts with many zeros, shares and percentiles", "meadow",
         ["table.explain outcome=\"counts with many zeros that vary a lot\"", "table.explain outcome=\"counts in two steps\"",
          "table.explain zero_part_using=", "doc:explain(robust_errors=True) - sandwich",
          "doc:multinomial and ordered models refitted in R - nnet, MASS", "table.explain outcome=\"shares\"",
          "table.explain for_percentile=", "doc:explain(curve_for=) - mgcv", "table.explain repeats_every="]),
        ("Choosing columns and checking a model", "school",
         ["table.find_columns_that_predict", 'table.find_columns_that_predict test_method="step by step"',
          "table.compare_models check_on_left_out_rows=True",
          "table.explain interval_by=\"profile\"", "doc:explain(table_of_tests=\"type 2\") - car",
          "doc:check_model_of variance inflation factors - car", "doc:find_best_power_of(using=) - car",
          "table.explain empty_cells=",
          "table.find_correlation_between empty_cells=\"multiple imputation\""]),
        ("Lines for two methods, lines that bend, and dose-response", "toxicity",
         ["table.fit_dose_response", "fit_dose_response", "table.fit_line with_bends=",
          "doc:fit_curve(of_kind=\"logistic growth\") self-starting curves - stats",
          "table.fit_line test_method=\"deming\", y_error_over_x_error=",
          "table.fit_line test_method=\"passing-bablok\"", "table.fit_line test_method=\"standardised major axis\""]),
    ]),
    ("R3", "Tests, pairs and effect sizes",
     "These R packages give the tests and measures that Python lacks: exact tests of small tables, pair tests after "
     "an ANOVA or Friedman's test, outlier tests, partial correlation, effect sizes and q-values for many tests.",
     ["effectsize", "Exact", "exact2x2", "BSDA", "nortest", "DescTools", "rstatix", "FSA", "PMCMRplus",
      "multcompView", "ppcor", "cocor", "outliers", "EnvStats", "qvalue", "WRS2", "polycor", "MVN"], [
        ("Comparing groups in pairs, and effect sizes", "clinic",
         ["doc:effect sizes with intervals (Hedges' g, omega-squared, Cramer's V) - effectsize",
          "table.compare_each_pair_of test_method=\"games-howell\"", "table.compare_each_pair_of test_method=\"scheffe\"",
          "table.compare_each_pair_of test_method=\"lsd\"", "table.compare_each_pair_of test_method=\"dunn\"",
          "table.compare_each_pair_of show=\"letters\"", "table.compare_spreads_of test_method=\"f\"",
          "table.compare_spreads_of test_method=\"ansari\"",
          "table.compare_averages_of based_on=\"trimmed averages\"",
          "table.compare_each_pair_of based_on=\"trimmed averages\"",
          "table.compare_before_and_after based_on=\"trimmed averages\"",
          "table.compare_matched_columns",
          "table.compare_each_pair_of matched_by=, test_method=\"nemenyi\"",
          "table.compare_each_pair_of matched_by=, test_method=\"conover\""]),
        ("Exact tests, shapes and outliers", "clinic",
         ["sdata.compare_averages", "table.compare_counts_of test_method=\"barnard\"",
          "table.compare_counts_of test_method=\"boschloo\"", "table.compare_counts_of test_method=\"trend\"",
          "doc:the exact interval of McNemar's test - exact2x2", "doc:compare_shape_to(test_method=\"lilliefors\") - nortest",
          "doc:show_rows_with_outliers(test_method=\"grubbs\") - outliers, EnvStats", "table.compare_shapes_of two groups",
          "table.compare_average_to test_method=\"z\"",
          "table.compare_counts_of for_each_group_in= with a list of columns",
          "table.compare_shape_to a list of columns"]),
        ("Correlations and many tests at once", "clinic",
         ["table.compare_correlations", "table.find_correlation_between allowing_for=, show=\"result table\"",
          "table.find_correlation_between allowing_for=, taken_out_of=",
          "table.find_correlation_between test_method=\"somers\"",
          "table.find_correlation_between test_method=\"gamma\"",
          "table.add_adjusted_p_value_column test_method=\"storey\"",
          "table.add_adjusted_p_value_column test_method=\"local fdr\"", "sdata.find_correlation_from"]),
        ("Trimmed averages in more designs, hidden scales and the spread ratio", "school",
         ['table.compare_averages_of based_on="trimmed averages", for_each_group_in= a list',
          "table.compare_averages_of allowing_for=", 'table.compare_averages_of p_value_by="bootstrap"',
          'table.compare_averages_of based_on="trimmed averages", matched_by=',
          'table.compare_each_pair_of based_on="trimmed averages", matched_by=',
          'table.compare_averages_of based_on="trimmed averages", matched_by=, for_each_group_in= a list',
          'table.find_correlation_between test_method="hidden bell curves"',
          'table.compare_spreads_of test_method="biggest over smallest spread"']),
    ]),
    ("R4", "Agreement, diagnostic tests and questionnaires",
     "These R packages answer: is a test right, do two raters or two methods agree, is a questionnaire reliable, "
     "and which hidden factors lie behind many questions.",
     ["pROC", "irr", "icr", "psych", "BlandAltmanLeh", "GPArotation", "lavaan"], [
        ("Is a test right?", "clinic",
         ["sdata.compare_to_truth", "table.compare_to_truth a column of numbers", "table.compare_accuracy",
          "draw_trade_off_curve", 'table.compare_to_truth show="how true the chances are"']),
        ("Do two raters or two methods agree?", "clinic",
         ["table.find_agreement_between columns of numbers", "doc:Krippendorff's alpha - icr",
          "doc:the ICC - psych", "table.find_limits_of_agreement", "draw_difference_dots",
          "table.find_reliability_of"]),
        ("Hidden factors behind many questions", "ability_tests",
         ["table.find_hidden_factors_behind", "table.find_hidden_factors_behind how_many=",
          "table.find_hidden_factors_behind rotation=", "table.find_hidden_factors_behind test_method=",
          "table.check_hidden_factors", "table.check_hidden_factors formula="]),
    ]),
    ("R5", "Risks, rates, cause and effect, and combining studies",
     "These R packages work on the numbers of epidemiology: attributable fractions, rates standardised by age, "
     "groups made alike before they are compared, and many studies combined into one answer (meta-analysis).",
     ["epiR", "WeightIt", "MatchIt", "cobalt", "lmtest", "metafor"], [
        ("Rates by age, attributable fractions, and groups made alike", "deaths_by_age",
         ["table.find_rate_of standard_population=", "table.compare_rates standard_rates=", "sdata.compare_rates",
          "table.compare_risks show=\"attributable fractions\"", "table.compare_balanced_groups_of"]),
        ("Combining studies into one answer", "bcg",
         ["table.combine_studies", "table.combine_studies test_method=\"mantel-haenszel\"",
          "table.combine_studies interval_by=", "table.combine_studies for_each_group_in=", "draw_funnel_plot",
          "doc:draw_forest_plot (home: matplotlib) - metafor"]),
    ]),
    ("R6", "Survival and competing risks",
     "These R packages follow people over time until something happens, compare groups, allow for other columns, "
     "and handle a second kind of event that stops the first (competing risks).",
     ["survival", "cmprsk", "adjustedCurves", "riskRegression", "KMsurv", "survRM2"], [
        ("Survival curves and models", "trial",
         ["table.find_survival_over_time allowing_for=",
          "draw_survival_curves allowing_for=", "table.find_survival_over_time test_method=\"life table\"",
          "table.find_survival_over_time average_time_up_to=", "table.compare_survival average_time_up_to=",
          "table.explain_survival distribution=", "doc:the Cox proportional-hazards check and Harrell's C - survival",
          "sdata.get_example from_r_package="]),
        ("Competing risks", "admissions",
         ["table.find_risk_over_time", "draw_risk_curves", "draw_risk_curves competing_with=", "table.compare_survival competing_with=",
          "table.explain_survival test_method=\"fine-gray\""]),
    ]),
    ("R7", "Ecology, communities and resistomes",
     "These R packages look at many species or many genes at once: how diverse a sample is, how samples differ in "
     "make-up, maps of samples, and log ratios for counts that are parts of a whole.",
     ["vegan", "zCompositions", "compositions", "cluster", "ca", "MASS"], [
        ("How diverse is each sample?", "resistome",
         ["table.add_diversity_columns", "draw_richness_curves", "table.add_log_ratio_columns",
          "table.find_distances_between_rows measure=\"aitchison\""]),
        ("Maps of samples", "resistome",
         ["table.add_principal_coordinates", "table.add_nmds", "table.add_correspondence_axes",
          "table.add_clusters how_many=\"automatic\"", "table.add_clusters measure=", "table.add_axes_that_separate_groups"]),
        ("Do the groups differ in make-up?", "resistome",
         ["table.compare_profiles_of", "table.compare_profiles_of test_method=\"anosim\"",
          "table.compare_profiles_of show=\"contributions\"", "table.compare_profiles_of measure=\"aitchison\"",
          "table.explain_profiles_of", "table.find_correlation_between_profiles"]),
    ]),
    ("R8", "Places, directions and extremes",
     "These R packages answer questions about where and how extreme: is there a preferred direction, are nearby "
     "places alike, how far apart are places still alike, and how high is the 100-year sea level.",
     ["circular", "spdep", "sf", "gstat", "extRemes"], [
        ("The 100-year sea level", "sea_levels",
         ["table.find_return_levels_of", "table.fit_distribution_to distribution=\"gev\"", "draw_threshold_check",
          "table.fit_distribution_to distribution=\"generalised pareto\""]),
        ("Directions and nearby places", "stations",
         ["table.compare_shape_to shape=\"even around the circle\"", "table.find_autocorrelation_of x=",
          "table.find_autocorrelation_of nearest=", "table.find_autocorrelation_of on_globe=", "table.find_variogram_of",
          "draw_variogram"]),
    ]),
    ("R9", "Time series and signals",
     "These R packages look at readings in time order: is there a trend, is the series steady, where does it "
     "change, what comes next, and which cycles are in readings taken at uneven times.",
     ["trend", "tseries", "urca", "forecast", "changepoint", "lomb"], [
        ("Trend, steadiness and change points", "visitors",
         ["table.find_trend_of", "table.check_steady_over_time", "table.find_change_points_in",
          "table.add_smoothed_column test_method=\"loess\", interval=",
          "draw_smooth_line test_method=\"loess\", with_confidence_band=", "draw_smooth_line test_method=\"spline\""]),
        ("Forecasts", "visitors",
         ["table.forecast order=\"automatic\"", "table.forecast trend=\"automatic\", season=\"automatic\"",
          "table.forecast test_method=\"season removed first\"", "draw_forecast", "table.compare_forecasts_for",
          "nums.forecast", "table.forecast using=",
          "doc:find_spectrum_of(test_method=\"lomb-scargle\") - lomb"]),
    ]),
    ("R10", "Planning studies, experiments and surveys",
     "These R packages help before and around the data: how many people a study needs, a design table for an "
     "experiment, a randomisation list, and answers from a survey with weights, strata and clusters.",
     ["pwr", "TOSTER", "presize", "gsDesign", "powerSurvEpi", "pwrss", "agricolae", "blockrand", "survey"], [
        ("How many do I need?", "-",
         ["doc:find_how_many_needed and find_chance_of_finding for ANOVA, chi-square, correlations - pwr",
          "doc:equivalence - TOSTER", "sdata.find_how_many_needed interval_width=", "sdata.find_how_many_needed for_test=",
          "sdata.find_how_many_needed test_method=", "sdata.find_how_many_needed outcome="]),
        ("Planning an experiment", "-",
         ["sdata.make_design_table", "sdata.make_design_table of_kind=\"randomised blocks\"",
          "sdata.make_design_table of_kind=\"latin square\"", "sdata.make_design_table of_kind=\"split plot\"",
          "sdata.make_random_assignments"]),
        ("Survey answers with weights", "sampled_schools",
         ["table.use_survey_design", "table.count_rows after use_survey_design()",
          "table.find_average_of after use_survey_design()", "table.find_total_of after use_survey_design()",
          "table.find_median_of after use_survey_design()", "table.find_percentile_of after use_survey_design()",
          "table.find_percent_of_rows_where after use_survey_design()",
          "table.compare_averages_of after use_survey_design()", "table.compare_counts_of after use_survey_design()",
          "table.explain after use_survey_design()"]),
    ]),
    ("R11", "Bayesian answers",
     "These R packages give Bayesian answers: instead of a p-value, how much more the data support one idea than "
     "another, and a range where the true value probably lies, with the prior written out.",
     ["BayesFactor", "rstanarm", "rstan", "posterior"], [
        ("Bayes factors for the everyday tests", "clinic",
         ["table.compare_averages_of test_method=\"bayesian\"", "table.compare_before_and_after test_method=\"bayesian\"",
          "table.compare_average_to test_method=\"bayesian\"", "table.compare_counts_of test_method=\"bayesian\"",
          "table.find_correlation_between test_method=\"bayesian\""]),
        ("Bayesian models", "school",
         ["table.explain test_method=\"bayesian\"", "table.explain test_method=\"bayesian\", grouped_by=",
          "table.check_model_of test_method=\"bayesian\"",
          "doc:check_model_of(test_method=\"bayesian\", show=\"prior check\") - rstanarm, posterior"]),
    ]),
]


# ------------------------------------------------------------------------------------------------ the book, in order
class Program(NamedTuple):
    title: str
    table: str          # the practice table the program reads ("-": numbers or formulas typed in)
    items: tuple        # words, option entries and "doc:" uses, in the order of the steps
    file: str           # programs/<folder>/<file>.py


class Chapter(NamedTuple):
    number: int
    key: str            # the home label of its words ("pandas", "SciPy", "R" ...)
    folder: str         # programs/<folder>/
    title: str
    what_for: str
    packages: tuple     # the packages the chapter teaches (they count in N)
    programs: tuple
    built: bool         # True when its programs and step texts are written; False = pending


# The chapters whose programs are written. The others are pending: the plan is in, the steps come later.
BUILT = {"simplydata", "pandas", "polars", "duckdb", "seaborn", "matplotlib", "numpy", "xarray", "scipy", "statsmodels", "sympy",
         "r_tests", "r_mixed_models", "r_more_models", "r_bayesian", "r_agreement",
         "r_epidemiology", "r_survival", "r_planning_surveys", "r_ecology", "r_places_extremes", "r_time_series"}

# File names of the programs, by hand where a short name reads better than the title (Q6 of the outline).
FILE_NAMES = {
    "pandas": ["01_reading_and_looking", "02_taking_out_and_checking", "03_choosing_and_naming_columns",
               "04_choosing_rows", "05_repeated_unusual_rows_and_groups", "06_empty_cells",
               "07_changing_kinds_of_values", "08_tidying_text", "09_sorting_ranks_new_columns",
               "10_working_inside_text", "11_dates_and_times", "12_row_after_row", "13_summing_up",
               "14_joining_and_reshaping", "15_groups_going_back_saving", "16_number_lists_to_tables"],
    "polars": ["01_same_table_fast_engine"],
    "seaborn": ["01_first_charts_bars_lines", "02_charts_how_values_spread", "03_charts_sum_up_data",
                "04_colours_shapes_legends", "05_colour_bar_extra_axes"],
}

_SMALL = {"a", "an", "the", "and", "of", "it", "to", "in", "for", "by", "with", "what", "how", "do", "is", "i"}


def _file_name(number: int, title: str) -> str:
    words = [w for w in "".join(c if c.isalnum() else " " for c in title.lower()).split() if w not in _SMALL]
    return f"{number:02d}_" + "_".join(words[:4])


# Python chapters: (chapter, folder, packages); R chapters: (key in R, folder), in book order (section 5 of the outline)
_PYTHON_ORDER = [(START, "simplydata", ()), (PANDAS, "pandas", ("pandas",)), (POLARS, "polars", ("Polars",)),
                 (DUCKDB, "duckdb", ("DuckDB",)), (SEABORN, "seaborn", ("seaborn",)),
                 (MATPLOTLIB, "matplotlib", ("matplotlib",)), (NUMPY, "numpy", ("NumPy",)),
                 (XARRAY, "xarray", ("xarray",)), (SCIPY, "scipy", ("SciPy",)),
                 (STATSMODELS, "statsmodels", ("statsmodels", "patsy")), (SYMPY, "sympy", ("SymPy",))]
_R_ORDER = [("R3", "r_tests"), ("R1", "r_mixed_models"), ("R2", "r_more_models"), ("R11", "r_bayesian"),
            ("R4", "r_agreement"), ("R5", "r_epidemiology"), ("R6", "r_survival"), ("R10", "r_planning_surveys"),
            ("R7", "r_ecology"), ("R8", "r_places_extremes"), ("R9", "r_time_series")]


def _programs(folder: str, rows) -> tuple:
    names = FILE_NAMES.get(folder)
    return tuple(Program(title, table, tuple(items), names[n - 1] if names else _file_name(n, title))
                 for n, (title, table, items) in enumerate(rows, start=1))


def _chapters() -> tuple:
    out = []
    for number, ((key, title, what, rows), folder, packages) in enumerate(_PYTHON_ORDER):
        out.append(Chapter(number, key, folder, title, what, packages, _programs(folder, rows), folder in BUILT))
    by_key = {c[0]: c for c in R}
    for key, folder in _R_ORDER:
        _, field, what, packages, rows = by_key[key]
        out.append(Chapter(len(out), "R", folder, "simplydata and R: " + field, what, tuple(packages),
                           _programs(folder, rows), folder in BUILT))
    return tuple(out)


CHAPTERS = _chapters()


def chapter(folder: str) -> Chapter:
    return next(c for c in CHAPTERS if c.folder == folder)


def packages_taught() -> tuple[list[str], list[str]]:
    """The packages the book teaches: (Python packages, R packages), each once, in book order. N is their number:
    a package counts when it has a chapter, a program or a named step (Q2 of the outline)."""
    python, r = [], []
    for c in CHAPTERS:
        for name in c.packages:
            if name not in python and name not in r:
                (r if c.key == "R" else python).append(name)
    return python, r


def package_count() -> int:
    python, r = packages_taught()
    return len(python) + len(r)


# ------------------------------------------------------------------------------------------------ the home rule
# Section 2 of the outline. Rule 3: words whose UNDERNEATH entries are only R options, so rule 2 cannot see their
# everyday library; and rule 5.
HOME_OVERRIDES = {
    # book gaps, batch B: the Venn diagram is drawn by matplotlib-venn on matplotlib's axes
    "draw_shared_circles": "matplotlib",
    "table.find_total_of": "pandas", "table.find_percent_of_rows_where": "pandas", "table.add_smoothed_column": "pandas",
    "table.compare_before_and_after": "SciPy", "table.compare_average_to": "SciPy", "table.compare_counts_of": "SciPy",
    "table.add_adjusted_p_value_column": "statsmodels", "table.compare_risks": "statsmodels",
    "table.find_rate_of": "statsmodels", "table.find_autocorrelation_of": "statsmodels", "table.forecast": "statsmodels",
    "table.find_model_averages_of": "R", "table.compare_profiles_of": "R",
    # draw_risk_curves runs R survival::survfit (Aalen-Johansen), so it lives with competing risks in the R chapter:
    # a matplotlib program that needs R would not run where R is missing (B2, 2026-12-09)
    "draw_risk_curves": "R",
    "table.as_polars": "Polars",
    # on main, draw_bars has one entry each for seaborn (the word), pandas (stacked=) and matplotlib (drawn_as=), so
    # the tie order would give pandas; the outline counted it on a newer branch, where seaborn wins
    "draw_bars": "seaborn",
    # the statistics book, chapter 5 added SciPy boxes for compare_each_pair_of (Tukey, Dunnett ...) and for
    # compare_spreads_of (Bartlett, Fligner-Killeen ...). compare_each_pair_of's own box is Welch's t-tests with
    # statsmodels' Holm correction. compare_spreads_of's own box is SciPy's Levene test, but on main the word had 4
    # statsmodels boxes to 1 SciPy box. So both words stay in the statsmodels chapter.
    "table.compare_each_pair_of": "statsmodels", "table.compare_spreads_of": "statsmodels",
    # Words added on main after 2026-11-30 that have no UNDERNEATH entry yet, so rule 2 cannot see their library.
    # Each goes to the library its code hands the work to (as its help text says), next to its sibling word.
    "table.find_memory_used": "pandas", "table.remove_biggest_rows": "pandas", "table.remove_smallest_rows": "pandas",
    "table.turn_into_yes_or_no": "pandas", "table.turn_into_lengths_of_time": "pandas",
    "table.add_columns_from": "pandas", "table.run": "pandas",
    "nums.count_different_values": "NumPy", "nums.find_most_common": "NumPy", "nums.turn_into_ranks": "NumPy",
    "nums.find_interval": "SciPy", "nums.find_correlation_with": "SciPy", "nums.turn_into_z_scores": "SciPy",
    "sdata.use_style": "matplotlib", "hide_title": "matplotlib", "write_small_title_under_title": "matplotlib",
    "set_space_around_data": "matplotlib", "show_frame": "matplotlib", "show_ticks_x": "matplotlib",
    "show_ticks_y": "matplotlib", "hide_small_ticks_x": "matplotlib", "hide_small_ticks_y": "matplotlib",
    "sdata.use_colours": "seaborn", "show_colour_bar": "seaborn",
}
# Rule 4: words that use no library (simplydata's own work), placed where a reader needs them.
OWN_WORDS = {
    "sdata.show_all_words": "START", "sdata.help": "START", "sdata.show_lesson": "START",
    "sdata.show_packages_used": "START", "sdata.use_memory_up_to": "START", "sdata.start_30_days": "START",
    "sdata.show_today": "START", "sdata.show_day": "START", "sdata.show_answers": "START",
    "sdata.go_to_next_day": "START", "sdata.hide_answer_lines": "START",
    "table.undo": "pandas", "table.redo": "pandas", "table.show_steps": "pandas", "table.start_again": "pandas",
    "nums.undo": "NumPy", "nums.redo": "NumPy", "nums.make_copy": "NumPy", "nums.show_steps": "NumPy",
    "nums.start_again": "NumPy",
    "sdata.show_stretching_notes": "NumPy", "sdata.hide_stretching_notes": "NumPy",
    "dist.show_parameters": "SciPy", "f.undo": "SymPy", "f.redo": "SymPy",
    "undo": "matplotlib", "redo": "matplotlib", "make_copy": "matplotlib", "say_what_it_shows": "matplotlib", "use_frame_colour": "matplotlib",
    "show_counts_on_colour_bar": "matplotlib", "hide_counts_on_colour_bar": "matplotlib",
    "sdata.pick_colours_with_sliders": "matplotlib",
    "show_in_web_page": "matplotlib", "show_when_pointing": "matplotlib", "add_range_bar_x": "matplotlib",
    "block.find_direction_names": "xarray", "sdata.show_whats_inside": "xarray",
}
_TIE_ORDER = ["pandas", "Polars", "NumPy", "SciPy", "SymPy", "matplotlib", "seaborn", "statsmodels", "xarray",
              "DuckDB", "patsy"]


def home_of(word: str) -> str | None:
    """The home chapter key of a word: from the two lists above, else from its UNDERNEATH entries (rules 1-2)."""
    from simplydata._underneath import UNDERNEATH

    if word in HOME_OVERRIDES:
        return HOME_OVERRIDES[word]
    if word in OWN_WORDS:
        return OWN_WORDS[word]
    entries = [e for e in UNDERNEATH.values() if e.word == word]
    own = [e for e in entries if not e.option]
    if own and "R" in own[0].code:
        return "R"
    libraries = collections.Counter(part.strip() for e in entries for label in e.code for part in label.split(" and ")
                                    if part.strip() not in ("R", "Python"))
    if not libraries:
        return None
    top = max(libraries.values())
    return next(name for name in _TIE_ORDER if libraries.get(name) == top)
