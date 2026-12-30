"""Other names: the words people bring from other tools and from everyday maths.

People choose the same name for a thing surprisingly rarely (Furnas et al. 1987, "The vocabulary
problem in human-system communication"), so a system that knows only one name fails most
first tries. simplydata keeps one word for each idea, but it knows the other names too: typing
one of them never runs anything, it gives a friendly pointer, "In simplydata this is ...".

Each list below is (how the simplydata word is written, the other names that point to it).
The tests check that every target is a real word and that no other name is a word itself.

Some names mean one thing on a table and another inside pandas' and Polars' namespaces: str.replace changes part of
a text, but replace changes whole values; dt.round rounds dates, round rounds numbers; groupby().filter keeps
groups, filter keeps rows. Those names have their own lists (_TEXT for .str, _DATES for .dt, _GROUPS for groupby),
and sdata.help("str.replace") or sdata.help("Series.str.contains") looks there first (other_name_parts below).
"""

from __future__ import annotations

import re

from ._hand_over_decisions import decide as decide_hand_overs

# sdata.<name>: top-level words, and words people expect on sdata that live on a table or a chart.
_SDATA = [
    ('sdata.get_example("lung", from_r_package="survival")', "get_rdataset rdata load_dataset"),
    ('sdata.get_example() lists the practice tables, and sdata.get_example("marks") gives one', "get_dataset_names"),
    ('sdata.compare_averages(averages=[63.2, 68.9], standard_deviations=[8.1, 9.0], counts=[20, 22])',
     "ttest_ind_from_stats tsum_test"),
    # book gaps, batch B (2026-12-18)
    ('sdata.find_correlation_from(t=2.31, degrees_of_freedom=28), or z= with rows=, d= or odds_ratio=',
     "t_to_r z_to_r d_to_r oddsratio_to_r convert_effect_size r_from_t"),
    ('sdata.make_run_of_dates("2026-01-01", to="2026-12-31", every="day")', "date_range seq.Date datetime_range daterange"),
    ('sdata.make_wave("sine", frequency=5, time_step=0.01, how_many=100)', "chirp square sawtooth gausspulse unit_impulse"),
    ('sdata.make_window_shape("hann", how_many=64)', "hann hanning hamming blackman get_window"),
    ("sdata.find_inverse_fourier_transform(table)", "ifft irfft"),
    ('sdata.number_list("call.wav")', "readWave wavread read_wav"),
    ('sdata.system("1 / (s**2 + 2*s + 5)")',
     "lti dlti tf ss zpk TransferFunction StateSpace ZerosPolesGain transfer_function state_space"),
    ("sdata.frequency_filter(keep_below=10, time_step=0.005)", "freqz sosfreqz iirfilter iirdesign"),
    ('sdata.find_where_smallest("x**2 - 4*x + 1", between=[0, 5])',
     "minimize minimise optimize optimise optim minimize_scalar fmin fminbound argmin nlm "
     "nlminb fminsearch"),
    ('sdata.find_where_biggest("x * (10 - x)", between=[0, 10])', "maximize maximise argmax fmax"),
    ('sdata.find_where_smallest("2*x + 3*y", rules=["x + y >= 4", "x >= 0", "y >= 0"])',
     "linprog lp milp linear_programming"),
    ('sdata.solve("x**3 - 2*x = 5", between=[0, 3])',
     "root roots fsolve brentq brenth bisect newton root_scalar uniroot polyroot nleqslv fzero zeros_of"),
    ('table.fit_formula("population = a * exp(b * (year - 2000))"), on a table',
     "curve_fit nls nlsLM least_squares leastsq"),
    ('table.fit_curve(x="hours", y="marks", of_degree=2), on one subject (one row per child), on a table', "polyfit"),
    ('table.fit_line(x="hours", y="marks"), on one subject (one row per child), on a table', "linregress lm ols"),
    ('table.find_values_at("population", at={"year": [2001, 2003]}), on a table',
     "interpolate interp interp1d approx approxfun splinefun CubicSpline pchip PchipInterpolator "
     "make_interp_spline"),
    # families for 100 %, batch 16 (G6): "spline" is the other name of curve_through_points
    ("sdata.curve_through_points(x=[0, 5, 10, 20], y=[8.1, 7.9, 6.2, 5.0]), then curve.find_value_at(12): a smooth "
     'curve to read anywhere; table.find_values_at("population", at={"year": [2001, 2003]}) gives values in a table',
     "spline"),
    ('table.make_map_of("height", across=["east", "north"]), on a table', "griddata interp2d RBFInterpolator"),
    ('sdata.distribution("normal", average=50, standard_deviation=10).find_density_at(60)', "pdf dnorm pmf dbinom"),
    ('sdata.distribution("normal", average=50, standard_deviation=10).find_chance_that_value(is_below=60)',
     "cdf pnorm pbinom sf"),
    ('sdata.distribution("normal", average=50, standard_deviation=10).find_percentile(95), or '
     '.find_cut_off(with_chance_above=0.025) for a critical value', "ppf qnorm isf"),
    ("numbers.find_percentile(90) for numbers, table.find_percentile_of(\"marks\", 90) for a column, or "
     "sdata.distribution(\"normal\").find_percentile(90)", "quantile percentile"),
    ('sdata.make_random_numbers(how_many=100, average=50, standard_deviation=10, with_seed=1), or '
     'sdata.distribution("gamma", shape=2).make_random_numbers(how_many=100)', "rvs rnorm runif rand randn random"),
    ('sdata.distribution("normal", average=50, standard_deviation=10)', "norm rv_continuous"),
    ('table.fit_distribution_to("days", "gamma"), on a table', "fit fitdistr fitdist fit_distribution"),
    ('sdata.table("my_file.csv")', "read_csv read_excel read_table read_parquet read_json DataFrame data_frame "
     "tibble read"),
    ('sdata.table("survey.sav") for SPSS, or sdata.table("survey.dta") for Stata', "read_spss read_stata"),
    # families for 100 %, batches 1-2 (approved by Manish 2026-11-28): readers and makers of plan section 2.1
    ('sdata.table("stations.html", table_number=1), a web page saved on this computer', "read_html"),
    ('sdata.table("station.txt", fixed_widths=[10, 6, 6])', "read_fwf"),
    ('sdata.table("clipboard"), what you copied', "read_clipboard"),
    ('sdata.table("samples.json"): values inside values become columns of their own (site.name)', "json_normalize"),
    ('sdata.make_run_of_dates("2026-12-01", to="2026-12-31", every="working day")', "bdate_range"),
    ('table.turn_into_dates("seconds", from_unix_seconds=True), on a table of seconds since 1970', "from_epoch"),
    ('table.add_column("days", "count_working_days(start, end)"), on a table', "business_day_count"),
    ('sdata.table("big.csv", fast=True): Polars reads it at once (simplydata runs no lazy plans; they are left to '
     "Polars: table.as_polars())",
     "scan_csv scan_parquet scan_ipc scan_ndjson scan_delta scan_iceberg scan_lines scan_lance "
     "scan_pyarrow_dataset scan_arrow_c_stream scan_external_reader collect_all collect_all_async defer "
     "explain_all"),
    ("table.as_polars(), then pl.align_frames(...) in Polars: simplydata tables have no row index to line up",
     "align_frames"),
    ('table.run_on_each_group(my_function, for_each_group_in="class") runs your own function on the rows of each '
     "group and joins the answers", "map_groups"),
    # Tables finishing PR (API audit 2026-11-25): a table from data already in Python
    ('sdata.table({"name": ["Asha", "Ben"], "marks": [61, 73]}) for a dict of columns, a list of rows (dicts), '
     "or a pandas or Polars table", "from_dict from_dicts from_records from_arrow from_numpy from_pandas "
                                    "from_dataframe"),
    # Tables phase, batch 3 (approved by Manish 2026-11-25)
    ('sdata.run_sql("SELECT station, avg(nitrate) AS nitrate FROM \'river.csv\' GROUP BY station")',
     'sql sqldf duckdb query'),
    ('sdata.run_sql("SELECT station, avg(nitrate) AS nitrate FROM \'river.csv\' GROUP BY station") runs SQL on files '
     'and tables, and sdata.table("lab.sqlite", table_name="samples") reads a table of an SQLite file; '
     'simplydata has no word that connects to a database server',
     'read_sql read_sql_query dbGetQuery'),
    ('sdata.table("lab.sqlite", table_name="samples")',
     "read_sql_table dbReadTable read_database read_feather read_ipc read_ndjson read_xml read_sas"),
    # Numbers phase, batch 3 (approved by Manish 2026-11-25): exact maths (SymPy), areas and paths over time
    ('sdata.formula("(x + 2)**2 - 4")', "symbols Symbol sympify parse_expr syms sym"),
    ('sdata.formula("(x + 2)**2 - 4"), then formula.make_simpler(), formula.turn_into_sum() or '
     'formula.turn_into_product()',
     "simplify expand factor factorise factorize"),
    ('sdata.formula("x**3 - 2*x"), then formula.find_slope_formula() or formula.find_area_formula()',
     "diff Derivative Integral deriv derivative"),
    ('sdata.formula("x**3 - 2*x"), then formula.find_value_at(x=2) or formula.put_in(x="y + 1")',
     "subs evalf lambdify matlabFunction substitute"),
    ('sdata.formula("x**3 - 2*x"), then formula.show_as_latex()', "latex pprint pretty"),
    ('sdata.formula("sin(x) / x"), then formula.find_limit_as("x", goes_to=0) or formula.find_taylor_series(around=0)',
     "limit series taylor"),
    ('sdata.solve("x**2 = 2", exactly=True)', "solveset linsolve"),
    ('sdata.find_area_under("exp(-x**2)", between=[0, "infinity"])',
     "quad integrate integral quad_vec fixed_quad romberg"),
    ('sdata.find_volume_under("x * y", between={"x": [0, 1], "y": [0, 2]})', "dblquad tplquad nquad integral2 integral3"),
    ('sdata.find_path_over_time("dN/dt = r * N", at_start={"N": 10}, between=[0, 50], known={"r": 0.3})',
     "solve_ivp odeint ode dsolve lsoda ode45 ode15s ode23"),
    # Numbers phase, batch 4 (approved by Manish 2026-11-26): the SymPy words
    ('sdata.formula("(3*x + 5) / ((x + 1)*(x + 2))"), then formula.turn_into_partial_fractions()',
     "apart partial_fractions partfrac"),
    ('sdata.formula("a*x**2 + b*x**2 + a*x - x"), then formula.group_by_powers_of("x")', "collect coeffs"),
    ('sdata.formula("sqrt(2)"), then formula.find_value_at() for a number, or '
     'formula.show_as_decimal(how_many_digits=50) for many digits', "N vpa"),
    ('sdata.formula("sqrt(k**2)", letters_are={"k": "positive"})', "assumptions refine assume Q"),
    ('sdata.find_sum_of_series("1/k**2", between=[1, "infinity"])', "summation Sum nsum symsum is_convergent"),
    ('sdata.solve("x**2 - 4 > 0", exactly=True)',
     "reduce_inequalities solve_univariate_inequality solve_poly_inequality"),
    ("sdata.number_grid([[2, 1], [1, 2]]), then grid.find_determinant()", "det"),
    ("sdata.number_grid([[2, 1], [1, 2]]), then grid.take_inverse()", "inv"),
    ("sdata.number_grid([[2, 1], [1, 2]]), then grid.find_eigenvalues()", "eig eigvals eigvalsh eigen eigenvals"),
    ("sdata.number_list(0, to=10, how_many=50)", "linspace seq seq_len array"),
    # B1 fixes (cause A04): NumPy's arange counts in steps and leaves its end out; number_list includes to=
    ("sdata.number_list(0, to=9): 0, 1 ... 9, as NumPy arange(10) (to= is included, so it is one less than "
     "arange's end); sdata.number_list(0, to=8, step=2) counts in steps", "arange"),
    # NumPy + SciPy phase, batch 2 (approved by Manish 2026-11-25)
    ('sdata.number_block("sst.nc", values="sst")',
     "open_dataset open_mfdataset open_dataarray Dataset nc_open ncvar_get rast read_stars ncread"),
    ('sdata.show_whats_inside("sst.nc")', "ncdump ncinfo ncdisp"),
    ('sdata.number_list("readings.txt", empty_values=[-999])', "genfromtxt loadtxt"),
    ("sdata.count_ways_to_choose(3, out_of=10)", "comb binom nchoosek choose"),
    # book gaps, batch D (2026-12-19): the power set
    ('sdata.list_ways_to_choose("all sizes", out_of=["A", "B", "C"]), or sdata.count_ways_to_choose("all sizes", '
     'out_of=3) to count them', "powerset power_set all_subsets"),
    ("sdata.count_ways_to_order(3, out_of=10)", "perm perms"),
    # NumPy + SciPy phase, batch 1 (approved by Manish 2026-11-25)
    ("sdata.number_block(of_shape=(24, 8, 12), filled_with=0)",
     "ndarray tensor full_like empty DataArray"),
    ("sdata.number_block(like=block, filled_with=0) makes a block of the same shape", "zeros_like ones_like empty_like"),
    ('sdata.stack_up([a, b, c], as_new_direction="image")', "stack dstack"),
    # B1 fixes (cause A04): column_stack puts lists side by side as the columns of a grid
    ("sdata.number_grid([a, b]).swap_rows_and_columns(): each list becomes a column, as NumPy column_stack((a, b))",
     "column_stack"),
    ("sdata.stretch_to_same_shape(a, b)", "broadcast_arrays"),
    ("sdata.number_grid(rows=2, columns=3, filled_with=0)", "zeros matrix"),
    # B1 fixes (cause A04): ones and full were pointed to a grid of 0s
    ("sdata.number_grid(rows=2, columns=3, filled_with=1)", "ones"),
    ("sdata.number_grid(rows=2, columns=3, filled_with=7), as NumPy full((2, 3), 7)", "full"),
    ('sdata.chart(table), then chart.draw_lines(x="year", y="population")', "plot figure subplots ggplot"),
    ('table.compare_averages_of("marks", for_each_group_in="class"), on one subject (one row per child), on a table',
     'ttest t_test anova aov f_oneway'),
    ('table.compare_averages_of("marks", for_each_group_in="class"), on one subject (one row per child), on a '
     "table: Welch's test for two groups; SciPy ttest_ind(a, b) takes the spreads as equal, which is "
     'test_method="student"', 'ttest_ind'),
    ('table.compare_averages_of("marks", for_each_group_in="class", based_on="ranks"), on one subject (one row per child), on a table',
     "mannwhitneyu wilcox_test kruskal kruskal_test"),
    ('table.compare_counts_of("result", for_each_group_in="class"), on a table', "chi2_contingency chisq_test fisher_exact"),
    ('table.find_correlation_between("hours", "marks"), on one subject (one row per child), on a table', "pearsonr spearmanr kendalltau cor cor_test"),
    ('table.compare_shape_to("marks", "normal"), on one subject (one row per child), on a table', "shapiro shapiro_test normaltest anderson"),
    ("sdata.find_how_many_needed(effect_size=0.5, power=0.8)", "power_t_test solve_power pwr"),
    # S3b-2: planning a study (the field's names for the new options)
    ('sdata.find_how_many_needed(for_test="compare_survival", effect_size=0.7, percents=[30, 40])',
     "nEvents schoenfeld freedman ssizeCT ssizeEpi power_logrank logrank_power survival_power hazard_ratio"),
    ("sdata.find_how_many_needed(effect_size=0.5, in_clusters_of=20, alike_within_clusters=0.05)",
     "design_effect cluster_size cluster_randomised cluster_randomized n4means intracluster_correlation"),
    ('sdata.find_how_many_needed(for_test="explain", effect_size=0.15, using=["temperature", "salinity", "depth"])',
     "pwr_f2_test f2 FTestPowerF2 regression_power"),
    ('sdata.find_how_many_needed(for_test="explain", outcome="yes or no", using=["dose"], percents=[20], effect_size=1.5)',
     "power_z_logistic wp_logistic logistic_power"),
    ("sdata.find_how_many_needed(interval_width=10, percents=[30])", "prec_prop precision_proportion"),
    ("sdata.find_chance_of_finding(by_running=one_study, tries=1000)",
     "simulate_power power_simulation simulated_power monte_carlo_power simr"),
    ('sdata.start_30_days(track="python") once, then sdata.show_today() each day', "course tutorial"),
    ('sdata.show_packages_used(), or sdata.show_packages_used(save_as="references.bib") for BibTeX',
     "cite citation citations references cite_packages sessionInfo session_info bibtex"),
    # approved by Manish 2026-11-30: the answer lines hidden inside a block (notes still show)
    ("sdata.hide_answer_lines(), as a block: with sdata.hide_answer_lines(): and the words inside it (notes, errors "
     "and your own print() still show)",
     "quiet quietly silent verbose suppressMessages suppress_messages invisible redirect_stdout capture_output mute "
     "hush"),
]

# table.<name>
_TABLE = [
    ('table.repeat_each_row_by("count")', "uncount expand_counts repeat_rows"),
    ('table.find_average_of("marks", for_each_group_in="class")', "groupby group_by"),
    # families for 100 %, batches 1-2: different measures for different columns, one row per group
    ('table.find_summary_of(show={"marks": ["average", "count"], "hours": ["total"]}, for_each_group_in="class")',
     "aggregate agg"),
    ('table.join_with(other_table, using="name")', "merge inner_join"),
    ('table.join_with(other_table, using="name", keep="all rows from this table")', "left_join"),
    ('table.join_with(other_table, using="name") keeps the rows found in both tables (Polars join); keep="all rows from '
     'this table" keeps every row of this one (pandas join)', "join"),
    # Tables phase, batch 1 (approved by Manish 2026-11-25)
    ('table.join_with(other_table, using="name", keep="all rows from the other table")', "right_join"),
    ('table.join_with(other_table, using="name", keep="all rows from both")', "full_join outer_join"),
    ('table.keep_rows_found_in(other_table, using="name")', "semi_join intersect"),
    # Tables finishing PR: isin with a list is keep_rows_where(is_one_of=); with another table, keep_rows_found_in
    ('table.keep_rows_where("class", is_one_of=["A", "B"]) for a list of values, or '
     'table.keep_rows_found_in(other_table, using="name") for the values of another table', "isin is_in"),
    ('table.remove_rows_found_in(other_table, using="name")', "anti_join setdiff except"),
    ("table.clean_column_names()", "clean_names make_clean_names snake_case"),
    ("table.remove_rows_that_are_all_empty()", "remove_empty drop_empty_rows"),
    ("table.remove_columns_that_are_all_empty()", "remove_empty_columns drop_empty_columns"),
    ('table.show_duplicate_rows(columns=["name", "subject"])', 'get_dupes find_duplicates'),
    ('table.show_duplicate_rows(columns=["name", "subject"]) shows every copy, the first one too (Polars '
     'is_duplicated; pandas duplicated(keep=False)); table.remove_duplicate_rows() keeps the first of each',
     'duplicated is_duplicated'),
    ('table.add_row_summary_column("average", columns=["pain_week_0", "pain_week_4"], show="average")',
     'rowMeans rowwise c_across mean_horizontal'),
    ('table.add_row_summary_column("total", columns=["pain_week_0", "pain_week_4"], show="total")',
     'rowSums sum_horizontal'),
    ('table.add_row_summary_column("biggest", columns=["pain_week_0", "pain_week_4"], show="biggest")',
     'max_horizontal'),
    ('table.add_row_summary_column("smallest", columns=["pain_week_0", "pain_week_4"], show="smallest")',
     'min_horizontal'),
    ('table.turn_into_categories("nurse_rating", in_order=["mild", "moderate", "severe"])',
     "factor as_factor Categorical CategoricalDtype Enum fct_relevel reorder_categories set_categories"),
    ('table.split_into_rows("genes", separator=";")', "explode separate_rows separate_longer_delim unnest_longer"),
    ('table.add_running_column("sales_so_far", from_column="sales", show="total")', 'cumsum cum_sum expanding'),
    ('table.add_running_column("average_so_far", from_column="sales", show="average")', 'cummean'),
    ('table.add_running_column("so_far", from_column="sales", show="smallest"), on a column of 0 and 1, gives 1 '
     'while all are 1 (show="biggest": 1 from the first 1 on); simplydata has no word for a running all or any '
     'of yes or no values', 'cumall cumany'),
    # Tables finishing PR: the running biggest, smallest, product and count have their own show=
    ('table.add_running_column("best_so_far", from_column="sales", show="biggest")', "cummax cum_max"),
    ('table.add_running_column("lowest_so_far", from_column="sales", show="smallest")', "cummin cum_min"),
    ('table.add_running_column("growth_so_far", from_column="factor", show="product")', "cumprod cum_prod"),
    ('table.add_running_column("filled_so_far", from_column="sales", show="count")', "cum_count"),
    ('table.add_row_number_column("number", for_each_group_in="station")',
     "cumcount row_number with_row_index with_row_count row_index seq_along rowid"),
    ('table.keep_groups_where("average(marks) >= 50", for_each_group_in="school")',
     "filter_groups groupby_filter having"),
    # Tables phase, batch 2 (approved by Manish 2026-11-25)
    ('table.count_rows() for the rows, or table.count_columns() for the columns', "shape"),
    ("table.count_columns()", "width ncol"),
    ('table.rename_columns({"temperature": "temp", "rain": "rain_mm"})', "add_prefix add_suffix rename_with setnames"),
    ('table.add_missing_combinations_of("year", "country"), or table.add_missing_dates("date") for a run of dates',
     "complete"),
    ('table.add_missing_combinations_of("year", "country")', "crossing"),
    ('table.round_dates_in("date", down_to="month")', 'floor_date'),
    ('table.round_dates_in("date", up_to="month")', 'ceiling_date'),
    ('table.round_dates_in("time", to_the="hour")', 'round_date'),
    ('table.change_time_zone_in("time", to="UTC", recorded_in="Europe/Oslo")',
     "tz_convert tz_localize with_tz force_tz convert_time_zone replace_time_zone"),
    ('table.spread_into_yes_no_columns("fruit")', "get_dummies to_dummies one_hot dummy_cols OneHotEncoder"),
    ('table.fill_empty_cells_from(other_table, using="id")', "combine_first rows_patch"),
    ('table.fill_empty_cells_in("phone", from_column="mobile") from another column, or '
     'table.fill_empty_cells_from(other_table, using="id") from another table', "coalesce"),
    ('table.add_rank_column("rank", from_column="marks", biggest_first=False, when_tied="no gaps"): 1 for the '
     'smallest value, and values that tie share a place with no gap after it', 'dense_rank'),
    ('table.add_rank_column("rank", from_column="marks", biggest_first=False): 1 for the smallest value, and '
     'values that tie share the best place', 'min_rank'),
    ('table.add_group_column("quarter", from_column="marks", into_equal_groups=4)', 'qcut cut_number'),
    ('table.add_group_column("quarter", from_column="marks", into_equal_groups=4) cuts at the percentiles and '
     'numbers the groups from 0; rows that tie stay together, where dplyr ntile() may split them', 'ntile'),
    ('table.count_rows(for_each_group_in="shop", across="fruit") for a count table, or '
     'table.compare_counts_of("result", for_each_group_in="class") to test it', "crosstab"),
    ('table.count_rows(for_each_group_in="shop", across="fruit", with_totals=True)', "addmargins adorn_totals"),
    ('table.turn_into_text("date", written_like="31.12.2026")', "strftime"),
    ('table.turn_into_dates("when", written_like="03/15/2026")', "strptime"),
    ('table.add_column("check_on", from_column="date", plus="1 month")', "offset_by"),
    ('table.add_column_with_part_of_date("weekend", from_column="date", part="is weekend")',
     "is_weekend days_in_month is_leap_year is_month_end"),
    # Tables phase, batch 3 (approved by Manish 2026-11-25)
    ('table.add_zeros_in_front_of("sample_id", to_length=3)', "zfill str_pad pad_start rjust formatC"),
    ('table.find_summary_of("level", show=["first", "biggest", "smallest", "last"], for_each_group_in="date", '
     'every="month")', "ohlc"),
    ('table.gather_into_rows(starts_with="pain_week_", names_to="week", values_to="pain")', "wide_to_long"),
    ('table.move_columns("marks", to="start")', "relocate reorder_columns move_column"),
    ('table.show_rows_with_empty_cells_in()', 'incomplete_cases show_missing'),
    ('table.remove_rows_with_empty_cells_in() keeps the rows with no empty cell (R data[complete.cases(data), ])',
     'complete.cases'),
    ("table.show_differences_from(other_table)", "compare diffdf compare_df"),
    ("table.check_if_same_as(other_table)", "equals identical all_equal all.equal frame_equal assert_frame_equal"),
    ('table.join_with(rain, using="date", match="nearest before", within="2 days")',
     "merge_asof join_asof rolling_join"),
    ('table.join_with(other_table, keep="every combination")', "cross_join"),
    ('table.run_sql("SELECT station, avg(nitrate) AS nitrate FROM data GROUP BY station")',
     "sql sqldf duckdb"),
    ('table.make_one_table_for_each_group_in("station")', "partition_by group_split split"),
    ("table.as_list()", "to_dict to_dicts to_records iterrows itertuples iter_rows"),
    ('table.save("results.sqlite", in_table="river")', "to_sql dbWriteTable write_database"),
    ("table.add_rows_from(other_table)", "concat append rbind vstack bind_rows"),
    ('table.spread_into_columns(names_from="subject", values_from="marks")',
     "pivot pivot_wider pivot_table spread unstack"),
    ('table.gather_into_rows(["temperature", "rain"])', "melt pivot_longer gather stack unpivot"),
    ("table.swap_rows_and_columns()", "transpose T t"),
    ("table.make_copy(), as in backup = table.make_copy()", "copy clone deepcopy duplicate"),
    ("table.show_first_rows()", "head"),
    ("table.show_last_rows()", "tail"),
    ('table.keep_rows_where("marks", is_above=50)', "loc query subset"),
    # Tables finishing PR: pandas DataFrame.filter picks columns by name; Polars, dplyr and R filter keep rows
    ('table.keep_rows_where("marks", is_above=50) to keep rows (Polars and dplyr filter), or '
     'table.keep_columns(contains="week") to keep columns by their names (pandas DataFrame.filter)', "filter"),
    # pandas where() and mask() replace values; SQL WHERE keeps rows
    ('table.replace_values_in("marks", is_above=100, with_value=100) or table.change_column("marks", value=0, '
     'in_rows_where="marks < 0") to replace values (pandas where and mask), or table.keep_rows_where("marks", '
     "is_above=50) to keep rows (SQL WHERE)", "where"),
    ("table.keep_rows_by_position(10, to=20)", "iloc slice take gather_every nth"),
    ("table.remove_rows_by_position([11, 39])", "drop_index"),
    ('table.get_cell_at(row=2, column="marks")', "at iat item get_value"),
    ('table.keep_columns(of_kind="number")', "select_dtypes"),
    ('table.reverse_rows() to turn the table upside down, or table.sort_by("marks", biggest_first=True) for an '
     "order by a column", "reverse flip flipud"),
    ('table.replace_values_in("marks", is_above=100, with_value=100), then table.replace_values_in("marks", '
     'is_below=0, with_value=0): the upper limit, then the lower one', 'clip'),
    ('table.replace_values_in("marks", is_above=100, with_value=None) empties the cells that meet a test '
     '(pandas mask)', 'mask'),
    ('table.keep_columns("name", "marks")', "select"),
    ('table.remove_columns("height")', "drop"),
    ('table.rename_column("marks", to="score")', "rename"),
    ('table.sort_by("marks")', "sort_values arrange order sort"),
    ("table.remove_rows_with_empty_cells_in()", "dropna drop_nulls na_omit drop_na na.omit"),
    ('table.fill_empty_cells_in("price", with_value=0), or with_the="median", "average", "value above" or '
     '"value below"', 'fillna fill_null fill_nan replace_na'),
    ('table.find_values_at("population", at={"year": [2001, 2003]}) for values between the known points, or '
     'table.fill_empty_cells_in("price", with_the="line between neighbours") to fill gaps',
     "interpolate interp interp1d approx approxfun spline splinefun CubicSpline pchip"),
    ('table.make_map_of("height", across=["east", "north"])', "griddata interp2d"),
    ("table.remove_duplicate_rows()", "drop_duplicates distinct"),
    # families for 100 %, batches 1-2 (G18): pandas Series.unique() and pd.unique are the different values of one column
    ('table.get_different_values_in("class") for the different values of one column (pandas Series.unique, Polars '
     'unique); table.remove_duplicate_rows() for whole rows', "unique"),
    ("table.describe_columns()", "describe info glimpse dtypes"),
    # R str() describes a table; pandas .str holds the text steps (sdata.help("str.replace") names each one)
    ('table.describe_columns() for R str(); the text steps of pandas and Polars .str are table words that take '
     'the column name (str.replace is replace_text_in), and help on a name such as "str.replace" gives the word',
     "str"),
    ('table.add_column_with_part_of_date("year", from_column="date", part="year"): the date steps of pandas and '
     'Polars .dt are table words that take the column name, and help on a name such as "dt.year" gives the word',
     "dt"),
    ('table.find_summary_of("marks", for_each_group_in="class")', "summary summarise summarize"),
    ('table.find_average_of("marks")', "mean"),
    ('table.find_total_of("marks")', "sum"),
    ('table.find_smallest_of("marks")', "min minimum"),
    ('table.find_biggest_of("marks")', "max maximum"),
    ('table.find_standard_deviation_of("marks")', "std sd"),
    ('table.find_median_of("marks")', "median"),
    ('table.find_percentile_of("marks", 90)', "quantile percentile"),
    ('table.add_z_score_column("marks_z", from_column="marks"): divides by the standard deviation with n - 1, '
     'as R scale(); SciPy zscore divides by the one with n unless you give ddof=1',
     'zscore z_score standardize standardise'),
    ('table.find_interval_of("marks", "median"), on one subject (one row per child)', "bootstrap boot"),
    ('table.count_each("class")', 'table tabulate'),
    ('table.count_each("class"): empty cells are counted too (pandas value_counts(dropna=False))', 'value_counts'),
    ('table.count_different_values_in("name")', "nunique n_distinct n_unique"),
    ('table.find_most_common_of("marks"): one value; when several tie, the smallest, and a note names the '
     'others (pandas mode() gives them all)', 'mode'),
    ("table.count_rows()", "len nrow height"),
    # Tables finishing PR: pandas and Polars count() count the filled cells of each column; dplyr count() the rows
    # of each group
    ('table.count_rows() for the rows, table.count_each("class") for the rows of each group (dplyr count), or '
     "table.describe_columns() for the filled and empty cells of each column (pandas and Polars count)", "count"),
    ("table.get_column_names()", "columns names colnames"),
    ('table.turn_into_numbers("price")', "as_numeric to_numeric"),
    ('table.turn_into_numbers("price"), or turn_into_text, turn_into_dates or turn_into_categories for the other '
     "kinds", "astype cast"),
    ('table.turn_into_dates("date")', "to_datetime as_date as.Date"),
    ('table.turn_into_lowercase("name")', "lower tolower"),
    ('table.turn_into_uppercase("name")', "upper toupper"),
    ('table.remove_extra_spaces_in("name")', "strip trimws str_trim"),
    ('table.round_numbers_in("price", 1)', "round"),
    ('table.save("results.csv")', "to_csv write_csv to_parquet write_parquet"),
    ('table.save("results.xlsx")', "to_excel write_xlsx"),
    ('table.save("results.xlsx", in_sheet="cleaned"), which keeps the other sheets of the file',
     "ExcelWriter addWorksheet writeData saveWorkbook create_sheet add_sheet write_excel"),
    ("table.start_chart()", "plot ggplot"),
    ('table.add_column("marks_per_hour", "marks / hours")', "assign mutate with_columns transform"),
    ('table.replace_values_in("class", "A", with_value="Alpha")', "replace recode"),
    ('table.add_previous_value_column("last_year", from_column="population"), or rows_ahead=1 for the next value '
     "(shift(-1), lead)", "shift lag lead"),
    ('table.add_change_column("growth", from_column="population")', 'diff'),
    ('table.add_change_column("growth", from_column="population", in_percent=True): in percent, so 5 where '
     'pandas pct_change says 0.05', 'pct_change'),
    ('table.add_rolling_column("smooth", from_column="temperature")', "rolling rollmean"),
    ('table.add_rank_column("rank", from_column="marks", biggest_first=False, when_tied="share the average '
     'place"): 1 for the smallest value and the average place for values that tie, as pandas, Polars and R do; '
     'without the two options the biggest value gets place 1', 'rank'),
    ('table.add_group_column("result", from_column="marks", cut_at=[60], names=["below 60", "60 or more"]): a '
     'value on a cut goes into the higher group (pandas right=False); pd.cut(marks, bins=4) is '
     'table.add_group_column("band", from_column="marks", into_equal_steps=4)', 'cut'),
    ('table.add_is_empty_column("no_price", from_column="price")', "isna isnull is_na is_null is.na"),
    ("table.keep_random_rows(5, with_seed=1)", "sample sample_n slice_sample"),
    ('table.keep_biggest_rows(3, by="marks")', "nlargest top_n slice_max"),
    ('table.keep_smallest_rows(3, by="marks")', "nsmallest slice_min"),
    ('table.find_correlation_between("hours", "marks"), on one subject (one row per child)', "corr cor pearsonr spearmanr"),
    ('table.fit_formula("population = a * exp(b * (year - 2000))")', "curve_fit nls nlsLM least_squares"),
    ('table.fit_curve(x="hours", y="marks", of_degree=2), on one subject (one row per child)', "polyfit"),
    ('table.fit_line(x="hours", y="marks") for one column (on one subject: one row per child), or table.explain("marks", using=["hours", '
     '"breakfast"]) for several', "linregress lm ols"),
    ('table.explain("passed", using=["hours"], outcome="yes or no")', "glm logit lmer glmer"),
    ('table.explain("marks", using=["hours", "breakfast"]), which prints R squared (or a pseudo R squared), AIC '
     'and BIC; table.explain("marks", using=["hours", "breakfast"], show="how well it fits") gives them back as a '
     'table, one row each: fit.get_cell_at("R squared", "value"); table.compare_models(...) compares two models',
     "r2 r_squared rsquared pseudo_r2 r2_nakagawa aic bic glance"),
    ('table.explain("marks", using=["hours"], grouped_by="school", effects="for the whole population")',
     "gee geeglm"),
    ('table.explain("marks", using=["hours", "breakfast"], curve_for="hours")',
     "gam mgcv GLMGam smooth_terms"),
    ('table.check_model_of("marks", using=["hours", "breakfast"]), which prints the variance inflation factors',
     "vif variance_inflation_factor collinearity multicollinearity"),
    ('table.find_model_averages_of("marks", for_each_group_in="school", using=["hours"])',
     "marginal_means_of adjusted_averages_of emmeans lsmeans marginal_means estimated_marginal_means"),
    ('table.check_model_of("marks", using=["hours", "breakfast"])',
     "diagnostics model_diagnostics residual_plots"),
    ('table.show_rows_that_pull_model("marks", using=["hours", "breakfast"])',
     "show_influential_rows influence influence_measures cooks_distance outlier_test"),
    ('table.compare_models("marks", using=["hours"], against=["hours", "breakfast"])',
     "lrtest compare_lr_test compare_f_test"),
    ('table.explain("marks", using=["hours", "breakfast"], robust_errors=True)',
     "vcovHC sandwich coeftest robust_standard_errors heteroskedasticity_robust"),
    ('table.explain("price", using=["shop"], weights="count")', "wls weighted_least_squares var_weights"),
    ('table.explain("passed", using=["hours"], outcome="yes or no", show="risk ratios")',
     "modified_poisson log_binomial logbin relative_risk_regression"),
    ('table.explain("passed", using=["hours"], outcome="yes or no"), which prints Nagelkerke\'s and Tjur\'s pseudo R '
     'squared too', "r2_nagelkerke r2_tjur nagelkerke tjur"),
    ('table.explain("case", using=["smoker"], outcome="yes or no", matched_by="pair")',
     "clogit conditional_logit ConditionalLogit"),
    ('table.explain("marks", using=["hours"], giving_outliers_less_weight=True)',
     "rlm RLM huber robust_regression"),
    ('table.explain("marks", using=["hours", "breakfast"], show="standardised effects")',
     "standardize_parameters standardise_parameters lm_beta standardized_coefficients"),
    ('table.explain("marks", using=["hours", "breakfast"], curve_for="hours", with_knots=3)',
     "ns natural_spline natural_cubic_spline"),
    ('table.explain("passed", using=["hours"], outcome="yes or no", interval_by="profile")',
     "profile_likelihood confint_profile"),
    ('table.explain("passed", using=["hours"], outcome="yes or no", p_value_by="likelihood ratio")',
     "drop1 likelihood_ratio_test"),
    ('table.explain("marks", using=["hours"], grouped_by="school", crossed_with="class")',
     "crossed_random_effects"),
    ('table.explain("germinated", using=["extract"], outcome="yes or no (overdispersed)", out_of="seeds")',
     "quasibinomial quasi_binomial"),
    ('table.explain("thistle", using=["grazed"], outcome="counts with many zeros that vary a lot")',
     "zeroinfl zinb ZeroInflatedNegativeBinomialP"),
    ('table.explain("thistle", using=["grazed"], outcome="counts in two steps")', "hurdle HurdleCountModel"),
    ('table.add_predicted_column("marks", using=["hours"], interval=95, for_new_rows=True); for new rows from an '
     'explain() result: new.add_predicted_column("marks", using=result)',
     "predict get_prediction prediction_interval confidence_band"),
    ('table.fit_distribution_to("days", "gamma")', "fit fitdistr fitdist"),
    ('table.compare_averages_of("marks", for_each_group_in="class"), on one subject (one row per child)',
     'ttest t_test anova aov f_oneway'),
    ('table.compare_averages_of("marks", for_each_group_in="class"), on one subject (one row per child): '
     'Welch\'s test for two groups; SciPy ttest_ind(a, b) takes the spreads as equal, which is test_method="student"',
     'ttest_ind'),
    ('table.compare_before_and_after("Maths", "Science")', 'ttest_rel paired_t_test'),
    ('table.compare_before_and_after("Maths", "Science", based_on="ranks")', 'wilcoxon'),
    ('table.compare_before_and_after("Maths", "Science", test_method="sign")', 'sign_test'),
    ('table.compare_before_and_after("Maths", "Science") on two columns of yes or no answers gives the McNemar test',
     'mcnemar mcnemar_test'),
    ('table.compare_matched_columns("week_0", "week_4", "week_8")', "friedman friedman_test friedmanchisquare cochrans_q "
                                                           "quade_test"),
    ('table.compare_shapes_of("marks", for_each_group_in="class"), on one subject (one row per child)', "ks_2samp anderson_ksamp"),
    ('table.check_random_order("marks")', "runs_test runstest_1samp"),
    ('table.find_average_of("marks", weights="people"), or find_standard_deviation_of(..., weights=)',
     "weighted_mean wtd_mean wtd_var DescrStatsW"),
    ('table.fit_distribution_to("marks", "kernel density")', "gaussian_kde KDEUnivariate"),
    ('table.compare_correlations("hours", "marks", for_each_group_in="class"), on one subject (one row per child)', "cocor cocor_indep_groups compare_correlation"),
    ('table.find_correlation_between("hours", "marks", allowing_for="height"), on one subject (one row per child)', "pcor pcor_test partial_corr partial_cor"),
    # book gaps, batch E2 (2026-12-20)
    ('table.check_model_of("marks", using=["hours", "sleep"], show="what each column adds"), one added-variable '
     "picture for each effect", "avPlots avPlot plot_partregress plot_partregress_grid added_variable_plot "
     "partial_regression_plot"),
    ('table.check_model_of("marks", using=["hours", "sleep"], show="bends in each column"), one component-plus-residual '
     "picture for each number column", "crPlots crPlot plot_ccpr plot_ccpr_grid partial_residual_plot "
     "component_residual_plot"),
    # book gaps, batch E3 (2026-12-20)
    ('table.find_model_averages_of("marks", over_range_of="hours", using=["hours", "breakfast"], with_picture=True): '
     "a chart of the model averages with their intervals",
     "emmip plot_predictions ggpredict ggemmeans predict_response plot_model effect_plot"),
    ('table.add_predicted_column("died", using=["age"], outcome="yes or no", name="risk") then '
     'table.compare_to_truth("risk", truth="died", show="how true the chances are"): the Brier score and calibration '
     "of chances, also chances made elsewhere (with_picture=True for the calibration picture)",
     "val.prob calibration_curve brier_score_loss BrierScore calibration_plot calibration_slope"),
    ('table.compare_balanced_groups_of("re78", for_each_group_in="treat", allowing_for=["race", "married"], '
     'test_method="matching on same values", effect_for="1"): exact matching (match_exactly_on= with '
     'test_method="matching" for a few columns)', "exact_matching matchit_exact"),
    # book gaps, batch E1 (2026-12-20)
    ('table.compare_averages_of("density", for_each_group_in="hour", matched_by="flask", test_method="huynh-feldt")',
     "huynh_feldt huynhfeldt hf_correction hf_epsilon"),
    ('table.explain("marks", using=["hours"], grouped_by="school", p_value_by="kenward-roger")',
     "kenward_roger kenwardroger KRmodcomp vcovAdj get_Lb_ddf"),
    # book gaps, batch D (2026-12-19)
    ('table.compare_shape_to(["x1", "x2", "x3"], "normal") (with sdata.get_example("ability_tests")), the columns '
     'together', "mvn mvn_test multivariate_normality mardia royston henze_zirkler hz_test"),
    ('table.find_columns_that_predict("marks", using=["hours", "sleep", "days_absent"], test_method="step by step")',
     "stepAIC stepwise step_aic stepwise_selection"),
    # book gaps, batch A (2026-12-17)
    ('table.compare_counts_of("infected", for_each_group_in=["ward", "age_group"]), the loglinear analysis',
     "loglm loglin loglinear log_linear hiloglin"),
    ('table.change_unit_in("temperature", to="fahrenheit", recorded_in="celsius")',
     "convert_units set_units change_units"),
    ('table.explain("density", using=["hour"], grouped_by="flask", neighbours_alike_in_order_of="hour"), AR(1) inside '
     'a mixed model (R nlme::lme with corAR1)', "lme_corAR1 ar1_mixed_model"),
    ('table.find_correlation_between("hours", "marks", allowing_for="height", taken_out_of="marks"), on one subject '
     '(one row per child)', "spcor spcor_test semi_partial semipartial part_correlation"),
    ('table.show_rows_that_pull_model("marks", using=["hours", "breakfast"], show="all measures")',
     "dfbetas dfbeta dffits dffit covratio cov_ratio"),
    ('table.compare_averages_of("clover", for_each_group_in="field", based_on="trimmed averages")',
     "t1way trimmed_means robust_anova trimmed_anova"),
    ('table.compare_each_pair_of("clover", for_each_group_in="field", based_on="trimmed averages")',
     "lincon trimmed_pairs"),
    ('table.compare_before_and_after("pain_week_0", "pain_week_4", based_on="trimmed averages")', "yuend paired_yuen"),
    ('table.check_model_of("passed", using=["hours", "sleep"], outcome="yes or no"), which runs the Box-Tidwell check',
     "boxTidwell box_tidwell linearity_of_the_logit"),
    # book gaps, batch C (2026-12-19)
    ('table.compare_averages_of("marks", for_each_group_in=["breakfast", "class"], based_on="trimmed averages")',
     "t2way t3way robust_two_way_anova trimmed_factorial_anova"),
    ('table.compare_averages_of("marks", for_each_group_in="subject", matched_by="name", based_on="trimmed '
     'averages")', "rmanova robust_repeated_measures_anova"),
    ('table.compare_each_pair_of("marks", for_each_group_in="subject", matched_by="name", based_on="trimmed '
     'averages")', "rmmcp"),
    ('table.compare_averages_of("marks", for_each_group_in=["subject", "class"], matched_by="name", based_on="trimmed '
     'averages")', "bwtrim robust_mixed_anova"),
    ('table.compare_averages_of("marks", for_each_group_in="breakfast", allowing_for="hours", based_on="trimmed '
     'averages")', "ancova_wrs2 robust_ancova ancboot"),
    ('table.compare_averages_of("marks", for_each_group_in="breakfast", based_on="trimmed averages", '
     'p_value_by="bootstrap")', "yuenbt t1waybt bootstrap_trimmed_test"),
    ('table.find_correlation_between("crp", "infected", test_method="hidden bell curves")',
     "polychor polychoric tetrachoric polyserial biserial"),
    ('table.compare_spreads_of("marks", for_each_group_in="class", test_method="biggest over smallest spread"), on '
     'one subject', "hartleyTest hartley fmax f_max"),
    ('table.find_correlation_between("hours", "marks", test_method="somers") or test_method="gamma", on one subject (one row per child)',
     "somersd SomersDelta GoodmanKruskalGamma goodman_kruskal_gamma"),
    ('table.compare_average_to("marks", 60, test_method="z", standard_deviation=10), on one subject (one row per child)', "z_test"),
    ('table.compare_counts_of("passed", for_each_group_in="age_group", test_method="trend", in_order=[...])',
     "prop_trend_test cochran_armitage"),
    ('table.compare_averages_of("marks", for_each_group_in="class", test_method="jonckheere", in_order=["A", "B", "C"]), on one subject (one row per child)',
     "jonckheere_test jonckheere_terpstra"),
    ('table.compare_matched_columns("week_0", "week_4", "week_8", test_method="page")', "page_trend_test page_test"),
    ('table.compare_each_pair_of("pain", for_each_group_in="week", matched_by="patient", based_on="ranks")',
     "pairwise_wilcox_test pairwise_t_test"),
    ('table.count_each("fruit", in_percent=True, interval=95)', "MultinomCI multinomial_proportions_confint"),
    ('table.show_rows_with_outliers("marks", test_method="grubbs"), on one subject (one row per child)', "grubbs_test dixon_test rosnerTest rosner_test"),
    ('table.compare_counts_of("result", for_each_group_in="class")', "chi2_contingency chisq_test fisher_exact"),
    ('table.compare_shape_to("marks", "normal"), on one subject (one row per child)', "shapiro shapiro_test normaltest"),
    ('table.compare_risks("died", for_each_group_in="treatment", against="usual care")',
     'relative_risk riskratio risk_ratio oddsratio odds_ratio epi_2by2 mantelhaen_test mantel_haenszel nnt'),
    ('table.compare_percent_to("passed", value="yes", percent=50) for one percent against a number, or '
     'table.compare_risks("died", for_each_group_in="treatment", against="usual care") for the percents of two '
     'groups', 'prop_test'),
    ('table.compare_rates("infections", time="patient_days", for_each_group_in="ward")',
     "poisson_test rateratio rate_ratio test_poisson_2indep"),
    ('table.find_rate_of("infections", time="patient_days")', "incidence_rate person_time"),
    ('table.compare_to_truth("rapid_test", truth="infected"), or with a score column the ROC analysis',
     "epi_tests sensitivity specificity ppv npv likelihood_ratio roc roc_auc_score auc youden diagnostic"),
    ('table.compare_accuracy("crp", "procalcitonin", truth="infected")', "roc_test delong"),
    ('table.find_agreement_between("nurse_rating", "doctor_rating")',
     "cohen_kappa cohens_kappa kappa kappa2 intraclass kripp_alpha krippendorff ccc concordance"),
    ('table.find_limits_of_agreement("device_a", "device_b")', "bland_altman_stats limits_agreement"),
    ('table.find_reliability_of(["item_1", "item_2", "item_3"])', "cronbach_alpha cronbach alpha internal_consistency"),
    ('table.add_adjusted_p_value_column("p_adjusted", test_method="benjamini-hochberg")', "p_adjust multipletests fdr"),
    ('table.find_survival_over_time(time="days", event="died")', "survfit kaplan_meier"),
    ('table.compare_survival(time="days", event="died", for_each_group_in="treatment")', "survdiff logrank_test"),
    ('table.explain_survival(time="days", event="died", using=["age"])', "coxph cox"),
    # S3b-3: survival and person-time (the words, and the field's names for the new options)
    ('table.find_risk_over_time(time="time", event="event", value="first_esbl", competing_with="discharged")',
     "cuminc cumulative_incidence competing_risks aalen_johansen cif CumIncidenceRight"),
    ('table.add_time_and_event_columns(from_date="admitted", to_date="discharged", event_date="first_esbl")',
     "stset lexis Lexis person_years follow_up survSplit"),
    ('table.find_survival_over_time(time="days", event="died", average_time_up_to=365)', "rmst rmst2 rmean restricted_mean"),
    ('table.explain_survival(time="days", event="died", using=["age"], allowing_for="treatment") for a stratified '
     'Cox model; table.use_survey_design(weights="weight", strata="school_type") for a survey; '
     'sdata.make_random_assignments(how_many=40, for_each_of=["Bergen", "Oslo"]) for a list for each centre',
     "strata stratified_cox"),
    ('table.explain_survival(time="months", event="outcome", value="relapse", competing_with="death", using=["age"], '
     'test_method="fine-gray")', "fine_gray finegray crr subdistribution"),
    ('table.explain_survival(time="days", event="died", using=["age"]) (with R it prints Harrell\'s C)',
     "c_index harrell harrells_c concordance_index"),
    ('table.explain_survival(time="days", event="died", using=["age"], distribution="weibull")',
     "aft survreg weibull_aft accelerated_failure_time"),
    ('table.find_survival_over_time(time="days", event="died", test_method="life table", at_time_points=[0, 365, 730])',
     "lifetab life_table actuarial"),
    ('table.find_survival_over_time(time="days", event="died", followed_from="entry_day")',
     "delayed_entry left_truncation counting_process"),
    ('table.find_principal_components_of() shows how each column takes part; '
     'table.add_principal_components(how_many=2) adds the new columns PC1 and PC2 to each row', 'pca prcomp'),
    ('table.add_clusters(how_many=3)', "kmeans hclust"),
    ('table.find_distances_between_rows(columns=[...], measure="bray-curtis")', "pdist vegdist"),
    ('table.add_nmds(columns=[...])', "metaMDS nmds"),
    ('table.compare_profiles_of(columns=[...], for_each_group_in="grazed")', "adonis adonis2 permanova"),
    ('table.find_spectrum_of("signal", sorted_by="time")',
     "periodogram welch psd spec_pgram lombscargle lsp power_spectrum frequencies_of cycles_of"),
    ('table.check_steady_over_time("signal", sorted_by="time")',
     "adfuller adf_test kpss kpss_test unit_root stationarity is_stationary compare_to_steady"),
    ('table.find_autocorrelation_of("signal", sorted_by="time")',
     "acf acovf autocorrelation autocorr ljung_box Box.test"),
    ('table.add_trend_and_season("visitors", sorted_by="month", repeats_every="year")',
     "stl STL decompose seasonal_decompose decomposition split_trend_and_season deseasonalise"),
    ('table.find_trend_of("visitors", sorted_by="month")',
     "mk.test mann_kendall mannkendall sens.slope sen_slope theilslopes smk.test sea.sens.slope"),
    ('table.find_correlation_between("signal", "vibration", rows_back=12, sorted_by="time")',
     "ccf cross_correlation xcorr"),
    ('table.add_missing_dates("date", every="day")', "asfreq upsample fill_missing_dates"),
    ('table.add_smoothed_column("signal_smoothed", from_column="signal", window=11, sorted_by="time")',
     "rolling_smooth savgol smooth_column add_smooth_column"),
    ('table.forecast("visitors", sorted_by="month", repeats_every="year")',
     "predict_future naive snaive meanf rwf HoltWinters holt_winters ExponentialSmoothing exponential_smoothing "
     "arima ARIMA"),
    ('table.compare_forecasts_for("visitors", sorted_by="month", repeats_every="year")',
     'forecast_accuracy mase backtest'),
    ('table.compare_forecasts_for("visitors", sorted_by="month", repeats_every="year") for forecasts (R '
     'forecast accuracy()); table.compare_to_truth("rapid_test", truth="infected") for yes or no answers',
     'accuracy'),
    ('table.find_change_points_in("nitrate", sorted_by="date")',
     "cpt.mean cpt.meanvar changepoint change_points changepoints pelt breakpoints detect_changes"),
    # S3a-2: lines and curves
    ('table.fit_dose_response(x="concentration", y="root_length")', "drm drc dose_response ec50 ed50 ld50 lc50"),
    ('table.find_best_power_of("days")', "boxcox box_cox powerTransform yeojohnson yeo_johnson"),
    ('table.fit_line(x="hours", y="marks", test_method="standardised major axis"), on one subject (one row per '
     'child)', 'sma lmodel2 model_ii'),
    ('table.fit_line(x="hours", y="marks", test_method="siegel"), on one subject (one row per child)',
     'siegelslopes'),
    ('table.fit_line(x="hours", y="marks", with_bends=1), on one subject (one row per child)', "segmented piecewise_regression davies.test"),
    ('table.explain("marks", using=["hours"], for_percentile=90), on one subject (one row per child)', "quantreg rq quantile_regression QuantReg"),
    ('table.fit_curve(x="hour", y="density", of_kind="logistic growth")',
     "SSlogis SSgompertz SSmicmen SSweibull getInitial selfStart"),
    # S3a-3: checking and comparing
    ('table.find_columns_that_predict("marks", using=["hours", "sleep", "breakfast"])',
     "lasso glmnet cv.glmnet cv_glmnet elastic_net elasticnet LassoCV ElasticNetCV"),
    ('table.find_group_levels_of("marks", using=["hours"], grouped_by="school")', "ranef blup blups random_effects levels group_levels"),
    ('table.explain("marks", using=["hours"], spread_changes_with="school")', "gls varIdent varPower"),
    ('table.compare_models("marks", using=[["hours"], ["hours", "breakfast"]])', "aictab model.sel AICc aicc akaike_weights"),
    ('table.compare_models("marks", using=["hours"], check_on_left_out_rows=True)',
     "cv.glm cross_validation cross_validate k_fold kfold cross_val_score KFold"),
    ('table.check_model_of("marks", using=["hours", "breakfast"])',
     "bptest het_breuschpagan het_white breusch_pagan hosmer_lemeshow hoslem.test performance_hosmer brier"),
    ('table.find_model_averages_of("marks", for_each_group_in="class", using=["class"], comparing="each with '
     'the first")', 'contrast trt.vs.ctrl joint_tests simple_effects helmert'),
    ('table.compare_each_pair_of("marks", for_each_group_in="class", against="A"), on one subject (one row per '
     'child): every group against one (Dunnett)', 'dunnett'),
    ('table.compare_averages_of(["marks", "hours"], for_each_group_in="class")', "manova MANOVA summary.manova"),
    # S3b-1: combining studies
    ('table.combine_studies(names="trial", events=["tb_vaccinated", "tb_unvaccinated"], out_of=["vaccinated", '
     '"unvaccinated"])',
     "meta_analysis metaanalysis meta_analyse meta_analyze rma rma_uni metagen metabin metacont metacor metainc "
     "escalc pool_studies pooled_effect combine_effects heterogeneity random_effects_meta tau2 i2 i_squared "
     "publication_bias small_study small_study_effects egger regtest peters trimfill "
     "trim_and_fill metafor"),
    ('table.combine_studies(..., interval_by="Hartung-Knapp")', "hksj knha hartung_knapp knapp_hartung"),
    ('table.combine_studies(..., test_method="mantel-haenszel")', "rma_mh mantel_haenszel_meta peto rma_peto"),
    # S3c-1: communities and resistomes
    ('table.add_diversity_columns(columns=["blaTEM", "sul1"])',
     "diversity shannon simpson invsimpson chao1 estimateR specnumber alpha_diversity hill hill_numbers renyi "
     "richness species_richness"),
    ('table.add_diversity_columns(columns=[...], at_total_count=1000)',
     "rarefy rrarefy rarefaction_depth subsample rarefied_richness"),
    ('table.add_log_ratio_columns(columns=["blaTEM", "sul1"])',
     "clr ilr alr cmultRepl multiplicative_replacement log_ratio centred_log_ratio centered_log_ratio "
     "compositional"),
    ('table.add_log_ratio_columns(columns=[...], zeros_replaced_by="adding 1")', "pseudocount pseudo_count"),
    ('table.add_principal_coordinates(columns=["blaTEM", "sul1"])',
     "pcoa cmdscale wcmdscale principal_coordinates mds ordination beta_diversity"),
    ('table.explain_profiles_of(["blaTEM", "sul1"], using=["temperature", "salinity"])',
     "rda cca dbrda capscale constrained_ordination redundancy_analysis envfit varpart"),
    ('table.explain_profiles_of(..., measure="hellinger")', "hellinger decostand"),
    ('table.find_correlation_between_profiles(first=["blaTEM", "sul1"], second=["temperature", "salinity"])',
     "mantel protest procrustes mantel_test"),
    ('table.compare_profiles_of(..., test_method="anosim")', "anosim betadisper"),
    ('table.compare_profiles_of(..., show="contributions")', "simper"),
    ('table.add_clusters(how_many="automatic")', "silhouette elbow optimal_clusters"),
    ('table.add_axes_that_separate_groups(columns=["temperature", "salinity"], for_each_group_in="site")',
     "lda discriminant linear_discriminant discriminant_analysis"),
    ('table.add_correspondence_axes(columns=["blaTEM", "sul1"])', "ca mca mjca correspondence_analysis decorana"),
    # S3c-2: hidden factors ("sem" is left out: scipy.stats.sem is the standard error of the mean)
    ('table.find_hidden_factors_behind(["q1", "q2", "q3", "q4", "q5", "q6"])',
     "fa efa factanal factor_analysis factor_analyse factor_analyze exploratory_factor_analysis fa_parallel "
     "parallel_analysis scree scree_plot oblimin varimax promax kmo latent_factors"),
    ('table.check_hidden_factors(measured_by={"visual": ["x1", "x2", "x3"], "speed": ["x7", "x8", "x9"]})',
     "cfa lavaan confirmatory_factor_analysis structural_equation_model structural_equation_modelling sem_model "
     "path_model measurement_model latent_variables fit_measures fitmeasures cfi rmsea srmr modindices "
     "modification_indices"),
    # S3c-3: directions, places and extremes
    ('table.find_average_direction_of("current_direction", full_turn=360)',
     "circmean mean_direction circular_mean mean_circular average_angle find_mean_direction_of circular_average"),
    ('table.compare_shape_to("current_direction", shape="even around the circle", full_turn=360)',
     "rayleigh rayleigh_test circular_uniformity"),
    ('table.find_autocorrelation_of("zinc", x="east", y="north")',
     "moran morans_i moran_i moran_test spatial_autocorrelation"),
    ('table.find_variogram_of("zinc", x="east", y="north")', "variogram semivariogram fit_variogram"),
    ('table.find_return_levels_of("sea_level", once_in=[10, 100])',
     "fevd return_level return_levels return_period gev_fit extremes block_maxima"),
    ('table.find_return_levels_of("rain", once_in=[10, 100], values_above=30, sorted_by="date")',
     "pot peaks_over_threshold gpd_fit"),
    ('table.find_variogram_of("zinc", x="east", y="north") gives the variogram that kriging starts from; '
     'simplydata has no word for kriging itself', 'kriging krige'),
    # S3c-4: small additions to known words
    ('table.find_percentile_of("price", 90, weights="count"), or find_median_of("price", weights="count")',
     "weighted_quantile wtd_quantile weighted_percentile weighted_median svyquantile"),
    ('table.find_correlation_between("hours", "marks", "height", show="covariance"), on one subject (one row per child)',
     "cov covariance covariance_matrix"),
    ('table.forecast("visitors", sorted_by="month", test_method="arima", order="automatic", repeats_every="year")',
     "auto_arima autoarima"),
    ('table.add_adjusted_p_value_column(test_method="storey"), or test_method="local fdr"',
     "qvalue q_values qvalues storey lfdr local_fdr"),
    ('table.compare_each_pair_of("time", for_each_group_in="method", matched_by="player", test_method="nemenyi"), or '
     'test_method="conover"', "nemenyi posthoc_nemenyi_friedman frdAllPairsNemenyiTest posthoc_conover_friedman "
                       "frdAllPairsConoverTest"),
    ('table.compare_each_pair_of("infected", for_each_group_in="age_group", based_on="percents", value="yes")',
     "pairwise_prop_test pairwise_fisher_test"),
    # S3d-1: planning an experiment and survey answers
    ('sdata.make_random_assignments(how_many=60, groups=["A", "B"], in_blocks_of=[4, 6], with_seed=1)',
     "blockrand randomization randomisation randomization_list randomisation_list allocation allocation_list "
     "block_randomization block_randomisation permuted_blocks"),
    ('sdata.make_design_table({"temperature": [10, 20], "salinity": [30, 35]}, repeats=3, with_seed=1)',
     "expand.grid expand_grid factorial full_factorial design.ab design.crd design.rcbd design.lsd design.split "
     "gen.factorial latin_square split_plot experimental_design design_of_experiments doe"),
    ('table.use_survey_design(weights="weight", strata="school_type", population_sizes="schools_of_type"), then '
     'table.find_average_of("score_2000")',
     "svydesign survey_design survey_weights svymean svytotal svyglm svyciprop svyby svyttest "
     "svychisq complex_survey design_effect"),
    ('table.keep_random_rows(5, for_each_group_in="school_type", with_seed=1)',
     "stratified_sample stratified_sampling sample_frac strata_sample"),
    ('table.count_empty_cells_in(show="patterns")', "md.pattern md_pattern missing_pattern missingness_pattern "
                                                     "missing_data_pattern"),
    ('table.count_each(columns=["teaching", "pace"], in_order=["strongly disagree", "disagree", "neutral", "agree", '
     '"strongly agree"])', "likert likert_scale likert_summary top_two_box"),
    # S3d-2: epidemiology and cause and effect
    ('table.compare_balanced_groups_of("re78", for_each_group_in="treat", allowing_for=["age", "educ"])',
     "propensity propensity_score propensity_scores matchit match_it weightit ipw iptw inverse_probability_weighting "
     "ate att cobalt bal_tab balance_table psm"),
    ('table.explain("depress2", using="treat", through="job_seek")',
     "mediation mediate mediation_analysis acme indirect_effect"),
    ('table.compare_risks("infected", for_each_group_in="ward", against="ward A", show="attributable fractions")',
     "attributable_fraction attributable_fractions paf population_attributable_fraction preventable_fraction"),
    ('table.find_rate_of("deaths", time="person_years", for_each_group_in="county", allowing_for="age_band", '
     'standard_population="whole table")',
     "ageadjust ageadjust_direct age_adjust age_standardise age_standardize direct_standardisation "
     "direct_standardization epi_directadj standardised_rate standardized_rate"),
    ('table.compare_rates("deaths", time="person_years", allowing_for="age_band", standard_rates=national)',
     "smr standardised_mortality_ratio standardized_mortality_ratio sir ageadjust_indirect epi_indirectadj "
     "indirect_standardisation indirect_standardization"),
    ('table.compare_averages_of("auc", for_each_group_in="formulation", matched_by="subject", period="period", '
     "same_within=[0.8, 1.25])", "bioequivalence crossover be_2x2 abe average_bioequivalence"),
    ('table.find_correlation_between("bmi", "chl", empty_cells="multiple imputation")', "micombine_cor"),
    # S3d-3: Bayesian answers (R BayesFactor and rstanarm; brms and PyMC users land on the same option)
    ('table.compare_averages_of("crp", for_each_group_in="ward", test_method="bayesian") (also on compare_before_and_after, '
     'compare_average_to, find_correlation_between and compare_counts_of)',
     "ttestBF ttest_bf bayes_factor bayesfactor bayesian_t_test bf10 jzs correlationBF contingencyTableBF "
     "bayesian_correlation bayes_factor_ttest bayesfactor_ttest credible_interval"),
    ('table.explain("marks", using=["hours", "breakfast"], test_method="bayesian")',
     "stan_glm stan_glmer stan_lmer rstanarm brm brms pymc bambi bayesian_regression bayesian_model "
     "posterior_interval prior_summary bayesian_mixed_model"),
    ('table.check_model_of("marks", using=["hours"], test_method="bayesian") (show="prior check" for the prior)',
     "pp_check ppc posterior_predictive_check prior_predictive_check ppc_dens_overlay rhat r_hat ess "
     "effective_sample_size"),
    # Numbers phase, batch 3 (approved by Manish 2026-11-25): nearest rows, distances to another table, the fence
    # Tables finishing PR (API audit of pandas 3.1.1 and Polars 2.1.0, 2026-11-25): names with a word but no pointer
    ('table.add_column("label", by_running=make_label) runs your own Python function on each row; a function for '
     'each group is table.run_on_each_group(my_function, for_each_group_in="class"), and one for each window '
     'add_rolling_column(..., by_running=my_function)', "apply map_rows map_elements map_columns map_batches "
     "sapply lapply vapply mapply"),
    ('table.fill_empty_cells_in("price", with_the="value above")', "ffill forward_fill pad"),
    ('table.fill_empty_cells_in("price", with_the="value below")', "bfill backward_fill backfill"),
    ('table.fill_empty_cells_in("sales", with_the="line between neighbours", sorted_by="date")', "interpolate_by"),
    ('table.keep_biggest_rows(1, by="marks") for the row with the biggest value (add for_each_group_in="class" '
     "for each group)", "idxmax arg_max max_by"),
    ('table.keep_smallest_rows(1, by="marks") for the row with the smallest value (add for_each_group_in="class" '
     "for each group)", "idxmin arg_min min_by"),
    ('table.keep_biggest_rows(3, by="marks")', "top_k top_k_by"),
    ('table.keep_smallest_rows(3, by="marks")', "bottom_k bottom_k_by"),
    ('table.add_column("bmi", "weight / height ** 2"), then table.move_columns("bmi", after="name")',
     "insert insert_column"),
    ('table.find_summary_of("marks", show=["variance", "standard error", "skewness", "kurtosis"])',
     "var sem skew kurt kurtosis"),
    ('table.replace_values_in("class", {"A": "Class A", "B": "Class B"})', "map replace_strict"),
    ('table.count_empty_cells_in() to count the empty cells, or table.add_is_empty_column("no_price", '
     'from_column="price") for a True or False column (True where the cell is empty)',
     "has_nulls hasnans null_count"),
    ('table.keep_rows_where("price", is_empty=False) to keep the rows with a value, or '
     'table.remove_rows_with_empty_cells_in("price")', "notna notnull is_not_null"),
    ('table.add_missing_combinations_of("year", "country"), or table.add_missing_dates("date") for a run of dates',
     "reindex"),
    ('table.save("results.json"): the end of the file name chooses the type, also .jsonl, .feather, .dta and .html',
     "to_json to_feather to_stata to_html write_json write_ndjson write_ipc"),
    ('table.round_dates_in("date", down_to="month") for dates (Polars dt.truncate), or table.keep_rows_where('
     '"date", is_before="2026-01-01") for the rows up to a point (pandas truncate)', "truncate"),
    ('table.fill_empty_cells_from(other_table, using="id"), which fills only the empty cells (pandas and Polars '
     "update also overwrite filled ones)", "update"),
    ('table.get_column("marks")', "values to_list tolist to_series pull"),
    ('table.keep_rows_where("marks", is_between=[50, 70])', "between is_between"),
    ('table.add_group_column("result", rules={"marks >= 80": "top", "marks >= 50": "pass"}, otherwise="fail")',
     "case_when when if_else ifelse"),
    ('table.find_average_of("sales", for_each_group_in="date", every="month") (every= works in every find_..._of '
     "word)", "group_by_dynamic"),
    ('table.add_smoothed_column("smooth", from_column="signal", test_method="exponential", sorted_by="time")',
     "ewm_mean ewm_mean_by"),
    ('table.add_rolling_column("smooth", from_column="temperature", show="average")',
     "rolling_mean rolling_mean_by"),
    ('table.add_rolling_column("week_total", from_column="sales", window=7, show="total")',
     "rolling_sum rolling_sum_by"),
    ('table.add_rolling_column("median", from_column="temperature", show="median")',
     "rolling_median rolling_median_by"),
    ('table.add_rolling_column("lowest", from_column="temperature", show="smallest")',
     "rolling_min rolling_min_by"),
    ('table.add_rolling_column("highest", from_column="temperature", show="biggest")',
     "rolling_max rolling_max_by"),
    ('table.add_rolling_column("spread", from_column="temperature", show="standard deviation")',
     "rolling_std rolling_std_by"),
    ('table.add_rolling_column("variance", from_column="temperature", show="variance")',
     "rolling_var rolling_var_by"),
    ('table.add_rolling_column("high", from_column="temperature", show="percentile", percent=90)',
     "rolling_quantile rolling_quantile_by"),
    ('table.add_column("name_and_class", by_joining_text=["name", "class"], separator=" ")',
     "concat_str format paste paste0 str_c unite"),
    ('table.add_column("when", "make_date(year, month, day)"): the date of a year, month and day column (R '
     "lubridate make_date, Polars pl.date)", "date make_date make_datetime"),
    ('table.find_nearest_rows_to({"east": 4000, "north": 1000}, how_many=3)',
     "KDTree cKDTree query_ball_point NearestNeighbors knnsearch rangesearch nn2 get.knnx nearest_neighbours"),
    ('table.find_distances_to_rows_of(other, using=["east", "north"])', "cdist pdist2"),
    ('table.find_fence_around(x="east", y="north")', "ConvexHull convex_hull chull convhull"),

    # ---------------------------------------------------------------- families for 100 %, batches 1-2 (approved by
    # Manish 2026-11-28): the pandas and Polars names of plan section 2.1, their words, and the hand-over for the rest
    ('table.check_if_all_values_in("marks", is_above=0), or a list of columns: '
     'table.check_if_all_values_in(["hours", "marks"], is_above=0)', "all all_horizontal"),
    ('table.check_if_any_value_in("marks", is_above=90), or a list of columns: '
     'table.check_if_any_value_in(["hours", "marks"], is_above=90)', "any any_horizontal"),
    ('table.check_if_sorted_by("marks"), or table.check_if_sorted_by("marks", biggest_first=True)',
     "is_monotonic_increasing is_monotonic_decreasing is_sorted is_monotonic"),
    ('table.add_run_number_column("run", from_column="class")', "rle_id consecutive_id"),
    ('table.add_run_number_column("run", from_column="class"), then table.count_rows(for_each_group_in="run") for '
     "the length of each run", "rle"),
    ('table.find_summary_of("marks", show=["product"])', "prod product"),
    ('table.find_summary_of("marks", show=["entropy"])', "entropy"),
    ('table.find_summary_of("marks", show=["first", "last"], for_each_group_in="class") for the first and last value '
     "of each group, or table.keep_first_rows(1) and table.keep_last_rows(1) for whole rows", "first last"),
    ('table.find_summary_of("name", show=["joined text"], separator="; ", for_each_group_in="class")', "implode"),
    ('table.save("table_1.md"), a Markdown table', "to_markdown"),
    ('table.save("table_1.tex"), a LaTeX table (also .docx for Word)', "to_latex"),
    ('table.save("clipboard"), to paste into Excel', "to_clipboard write_clipboard"),
    ('table.keep_rows_where("time", time_of_day_between=["08:00", "17:00"]), or ["08:00", "08:00"] for one clock '
     "time", "between_time at_time"),
    ('table.round_numbers_in("marks", significant_figures=2)', "round_sig_figs signif"),
    ('table.add_column("level", "log10(marks)"): log10, log1p, sign, cbrt, floor and ceil work in a formula',
     "log10 log1p sign cbrt ceil ceiling"),
    ('table.add_column("tens", "floor(marks / 10)")', "floor"),
    ('table.add_rolling_column("link", from_column="hours", with_column="marks", show="correlation", window=3)',
     "rolling_corr"),
    ('table.add_rolling_column("joint", from_column="hours", with_column="marks", show="covariance", window=3)',
     "rolling_cov"),
    ('table.find_correlation_between("hours", "marks"), or table.add_rolling_column("link", from_column="hours", '
     'with_column="marks", show="correlation") for a moving one', "corrwith"),
    ('table.join_with(other_table, where="marks >= marks_other")', "join_where"),
    ('table.join_with(other_table, using="name", keep="all rows from both"): every row of both tables, sorted by '
     "using=", "merge_ordered"),
    ('table.add_rows_from(other_table), then table.sort_by("marks")', "merge_sorted"),
    ('table.join_with(other_table, using="date", match="nearest before")', "asof"),
    ('table.add_column("best", "marks + hours"): a formula works on two columns, cell by cell', "combine"),
    ('table.turn_into_categories("class")', "cat"),
    ('table.add_rank_column("group_number", from_column="class", biggest_first=False, when_tied="no gaps"): a number '
     "for each group, in sorted order (pandas factorize numbers them in the order they first turn up, from 0)",
     "factorize"),
    ('table.find_average_of("marks", for_each_group_in="date", every="month"): every= groups dates by "week", '
     '"month", "quarter" or "year"', "to_period period_range"),
    ('table.describe_columns() shows the kind of each column; turn_into_numbers, turn_into_text, turn_into_dates '
     "and turn_into_categories change them (memory and types are left to pandas: " + "table.as_pandas())",
     "convert_dtypes infer_objects"),
    ("table.count_rows() and table.count_columns(); the memory a table takes: table.find_memory_used(); the "
     "storage is left to pandas and Polars: table.as_pandas() or table.as_polars()", "shrink_to_fit shrink_dtype"),
    # NumPy gaps B7 (J11): each engine's own count
    ("table.find_memory_used() gives the bytes the table takes, as its own library counts them (pandas "
     "memory_usage(deep=True).sum(), Polars estimated_size())", "memory_usage estimated_size"),
    ("table.save(\"table_1.html\") for a web page table; table.save(\"report.html\", colour_scale_on=[\"marks\"]) "
     "colours the cells by their value (other formats of the cells are left to pandas: table.as_pandas(), then "
     "df.style)", "style"),
    ("table.get_column(\"marks\") gives numbers (sdata.number_list); a whole table goes to NumPy by table.as_pandas(), "
     "then df.to_numpy()", "to_numpy to_xarray to_jax to_torch"),
    ("sdata.number_grid(table) makes a grid of the table's numbers, then grid.multiply_as_matrix_by(other)", "dot"),
    # G12 (approved): simplydata tables have no row index, keep one value in each cell, run no lazy plans and chain
    # words without pipe; these jobs are left to pandas and Polars
    ("table.as_pandas(), then pandas: simplydata tables have no row index (rows are counted from 0, as "
     "in Python: table.get_row(2), table.keep_rows_by_position(...)); give the result to sdata.table to come back",
     "set_index reset_index sort_index reindex_like rename_axis reorder_levels swaplevel droplevel xs index "
     "first_valid_index last_valid_index align rownames row.names"),
    ('table.split_into_rows("genes", separator=";"): simplydata keeps one value in each cell; list columns are left '
     "to Polars: table.as_polars()", "list arr explode_list"),
    ("table.as_polars(), then Polars: every word already runs at once (fast=True runs Polars underneath), so "
     "simplydata has no lazy plans", "lazy collect"),
    # real-chains names (approved by Manish 2026-11-30): pandas df.pipe(my_function) is table.run(my_function)
    ("table.run(my_function): your own function gets the table and the chain goes on with what it gives back (as "
     "pandas df.pipe(my_function); table.run(my_function, 3) gives it 3 too)", "pipe"),
    ("table.as_pandas(), then Polars or pandas: Polars pipe_with_dtype is left to them", "pipe_with_dtype"),
]

# chart.<name>
_CHART = [
    ("chart.get_numbers_drawn()", "get_xydata get_offsets layer_data ggplot_build plot_data"),
    # charts phase, batch 1 (approved by Manish 2026-11-25)
    ("chart.get_text_drawn()", "get_title get_xlabel get_ylabel get_legend get_texts get_xticklabels get_labs"),
    ("chart.get_scales_drawn()", "get_xlim get_ylim get_xscale get_yscale get_xticks get_yticks get_clim layer_scales"),
    ('chart.get_size(unit="cm")', "get_size_inches get_figwidth get_figheight"),
    ('chart.write_letter("B")', "tag_levels plot_annotation panel_letter"),
    ('chart.put_legend_inside("top left")', "move_legend legend_loc"),
    ('chart.use_shapes("circle", "square", "triangle")', "scale_shape_manual symbol_sequence markers"),
    ('chart.draw_answer_bars(columns=["teaching", "pace"], in_order=["strongly disagree", "disagree", "neutral", '
     '"agree", "strongly agree"])', "draw_likert_bars plot_likert likert_plot diverging_bars diverging_stacked_bars"),
    ('chart.draw_lines(x="year", y="population")', "plot geom_line line"),
    ('chart.draw_trade_off_curve(score="crp", truth="infected")', "roc_curve roc plot_roc ggroc roc_plot"),
    ('chart.draw_difference_dots(first="device_a", second="device_b")', "bland_altman mean_diff_plot bland_altman_plot"),
    ('chart.draw_forest_plot(x="estimate", y="measure")', "forestplot interval_dots coefplot"),
    ('chart.draw_dots(x="hours", y="marks")', "geom_point scatterplot scatter"),
    ('chart.draw_bars(x="class", y="marks")', 'barplot geom_col bar'),
    ('chart.draw_count_bars(x="class") counts the rows, as geom_bar() does; chart.draw_bars(x="class", '
     'y="marks") for heights you have (geom_col, or stat = "identity")', 'geom_bar'),
    ('chart.draw_bars(x="class", y="marks", sideways=True)', "barh"),
    ('chart.draw_histogram(x="marks")', "hist geom_histogram histplot"),
    ('chart.draw_boxes(x="class", y="marks")', "boxplot geom_boxplot"),
    # B1 fixes (cause A04): matplotlib's plt.box(False) takes the frame away; plotly's px.box draws boxes
    ('chart.draw_boxes(x="class", y="marks") draws boxes of values (plotly px.box); matplotlib plt.box(False), '
     "which takes the frame around the chart away, is chart.hide_frame()", "box"),
    ('chart.draw_violins(x="class", y="marks")', "violinplot geom_violin violin"),
    ('chart.draw_density(x="marks")', "kdeplot geom_density kde"),
    ('chart.draw_cumulative_share(x="marks")', "ecdfplot ecdf stat_ecdf"),
    ('chart.draw_share_tiles(x="ward", colour="infected")', "mosaicplot mosaic_plot draw_mosaic geom_mosaic"),
    ('chart.draw_shared_circles("fruit", colour="shop")', "venn venn2 venn3 draw_venn venn_diagram"),
    ('chart.draw_dots(x="subject", y="marks") then chart.draw_error_bars("confidence interval", matched_by="name")',
     "summarySEwithin within_subject_error_bars normDataWithin"),
    ("chart.fit_line()", "regplot lmplot geom_smooth"),
    ("chart.fit_curve(of_degree=2)", "polyfit"),
    ('chart.fit_formula("marks = a * hours ** b")', "curve_fit nls"),
    ('chart.fit_distribution("normal")', "fitdistr fitdist"),
    ('chart.draw_curve("y = 100 * exp(-0.3 * x)", between=[0, 10])', "stat_function geom_function fplot"),
    ("chart.draw_smooth_line()", "lowess"),
    ('chart.draw_smooth_line(test_method="loess")', "loess loess.smooth"),
    ('chart.draw_qq_dots("marks")', "probplot qqplot qqnorm"),
    ("chart.draw_line_with_slope(1, through=(0, 0))", "abline axline geom_abline"),
    ("chart.draw_line_at_y(50)", "axhline geom_hline hline"),
    ("chart.draw_line_at_x(2010)", "axvline geom_vline vline"),
    ("chart.shade_between_y(40, 60)", "axhspan"),
    ("chart.shade_between_x(6, 8)", "axvspan"),
    ('chart.draw_band(x="month", between=["lowest", "highest"])', "fill_between geom_ribbon"),
    ('chart.draw_error_bars("standard error")', "errorbar geom_errorbar"),
    ('chart.write_note("Cherria grows fastest", x=2020, y=12)', "text annotate"),
    ('chart.write_title_on_top("Marks in each class")', "title suptitle set_title ggtitle"),
    ('chart.label_x("Hours of study")', "xlabel set_xlabel xlab"),
    ('chart.label_y("Marks")', "ylabel set_ylabel ylab"),
    ("chart.set_range_x(0, 10)", "xlim set_xlim"),
    ("chart.set_range_y(0, 100)", "ylim set_ylim"),
    ("chart.use_log_scale_x()", "semilogx xscale scale_x_log10"),
    ("chart.use_log_scale_y()", "semilogy yscale scale_y_log10"),
    ("chart.put_ticks_x(1, 4, 7, 10)", "xticks set_xticks"),
    ("chart.put_ticks_y(0, 25, 50, 75)", "yticks set_yticks"),
    ("chart.put_legend_on_right()", "legend"),
    ("chart.show_grid()", "grid"),
    ('chart.save("chart.png")', "savefig ggsave"),
    ('chart.draw_heatmap(x="month", y="city", value="rain")', "imshow pcolormesh geom_tile"),
    ('chart.draw_contour(x="east", y="north", z="height")', "contourf"),
    ('chart.draw_surface(x="east", y="north", z="height")', "plot_surface"),
    ('chart.add_second_y("rain")', "twinx"),
    ('chart.draw_one_chart_for_each_group_in("class")', "facet_wrap facet_grid FacetGrid"),
    # charts finishing PR: plt.subplots(2, 2) also makes a page of different charts
    ('chart.draw_one_chart_for_each_group_in("class") for one chart per group, or '
     "sdata.put_in_rows_and_columns([chart_a, chart_b, chart_c], per_row=2) for different charts on one page",
     "subplots"),
    ("chart.draw_side_histograms()", "jointplot"),
    ('chart.draw_all_dots(x="class", y="marks")', "stripplot swarmplot geom_jitter"),
    ('chart.draw_count_bars(x="fruit")', "countplot"),
    ('chart.use_colour_scale("magma")', "cmap colormap scale_fill_viridis_c"),
    ('chart.set_size(width=17, height=8, unit="cm")', "figsize set_size_inches"),
    ('chart.draw_sticks(x="rows back", y="correlation")', "stem stems stemplot lollipop"),
    ('chart.draw_autocorrelation_bars("visitors", sorted_by="month")', "plot_acf acorr"),
    ('chart.draw_cross_correlation_bars("signal", "vibration", sorted_by="time")', "plot_ccf xcorr"),
    ('chart.draw_lag_dots("visitors", sorted_by="month", rows_back=1)', "lag_plot lagplot"),
    ('chart.draw_trend_and_season(x="month", y="visitors", repeats_every="year")', "plot_stl plot_decompose"),
    ("chart.draw_forecast(steps_ahead=12)", "plot_predict plot_forecast autoplot"),
    ('chart.draw_spectrum("signal", sorted_by="time")', "psd magnitude_spectrum plot_spectrum periodogram"),
    ('chart.draw_spectrum_over_time("signal", sorted_by="time")', "spectrogram specgram stft"),
    ("chart.draw_peak_dots(is_at_least=1)", "mark_peaks plot_peaks"),
    # S3a-3
    ('chart.draw_interaction_lines(x="class", y="marks", colour="breakfast")', "interaction.plot interaction_plot pointplot"),
    # S3b-3
    ('chart.draw_risk_curves(time="time", event="event", value="first_esbl", competing_with="discharged")',
     "ggcuminc cumulative_incidence_plot plot_cuminc"),
    # S3b-1
    ('chart.draw_funnel_plot(x="estimate", y="standard error")', "funnel funnel_plot draw_funnel"),
    # S3c-1
    ('chart.draw_richness_curves(columns=["blaTEM", "sul1"])',
     "rarecurve rarefaction rarefaction_curves draw_rarefaction_curves iNEXT accumulation species_accumulation "
     "draw_species_curves"),
    ('chart.draw_cluster_tree(columns=["blaTEM", "sul1"])', "dendrogram plot_dendrogram draw_dendrogram draw_tree"),
    # S3c-3
    ('chart.draw_variogram("zinc", x="east", y="north")', "plot_variogram variogram_plot"),
    ('chart.draw_threshold_check(x="rain", between=[20, 40])',
     "mrlplot mrl_plot mean_residual_life threshrange threshrange_plot mean_excess_plot"),
    ('chart.draw_polar(angle="current_direction", distance="depth", full_turn=360)', "rose rose_diagram"),
]

# chart.<name>, charts phase batch 2 (approved by Manish 2026-11-25)
_CHART_2 = [
    ('chart.draw_wind_rose(direction="wind_direction", speed="wind_speed")', "windrose wind_rose bar_polar barpolar"),
    ('chart.draw_rug_lines(x="marks")', "rugplot geom_rug rug"),
    ("chart.draw_arrow(start=[2, 40], end=[4, 60])", "arrow FancyArrow geom_segment"),
    ('chart.put_chart_inside(detail, where="top right")', "inset_axes add_axes inset_element annotation_custom"),
    ('chart.add_second_x(formula="x * 9 / 5 + 32")', "twiny secondary_xaxis sec_axis dup_axis"),
    ('chart.add_second_y(formula="y * 9 / 5 + 32")', "secondary_yaxis"),
    ("chart.hide_frame()", "set_axis_off axis_off theme_void"),
    ("chart.show_small_ticks_x()", "minorticks_on minor_ticks AutoMinorLocator"),
    ("chart.use_true_shape()", "set_aspect coord_equal coord_fixed"),
    ("chart.make_square()", "set_box_aspect"),
    ("chart.say_what_it_shows()", "describe alt_text get_alt_text"),
    ('chart.draw_lines_3d(x="east", y="north", z="height")', "plot3D plot3d line_3d"),
    ('chart.label_z("Height (m)")', "zlabel set_zlabel zlab"),
    ("chart.set_range_z(-10, 20)", "zlim set_zlim"),
    ("chart.put_ticks_z(-10, 0, 10, 20)", "zticks set_zticks"),
    ("chart.look_from(height=20, around=45)", "view_init camera persp"),
    ('chart.draw_histogram(x="hours", y="marks")', "hist2d histogram2d geom_bin_2d"),
    ('chart.draw_density(x="hours", y="marks")', "kde2d geom_density_2d"),
    ('chart.draw_pie(labels="fruit", values="count", hole=0.4)', "donut doughnut"),
    ("chart.draw_line_at_y(50, between=[2, 6])", "hlines"),
    ("chart.draw_line_at_x(4, between=[20, 60])", "vlines"),
]

# chart.<name>, charts phase batch 3 (approved by Manish 2026-11-25): web pages and the priority-3 words
_CHART_3 = [
    ('chart.save("marks.html")', "write_html to_html write_json saveWidget"),
    ("chart.show_in_web_page()", "iplot ggplotly mpld3 show_in_browser show_interactive"),
    ('chart.show_when_pointing("name", "marks")',
     "hovertemplate hover_data hover_name hover tooltip tooltips mplcursors on_hover show_on_hover"),
    ("chart.add_range_bar_x()", "rangeslider range_slider add_range_slider_x dyRangeSelector"),
    ("chart.break_between_y(50, 500)", "brokenaxes broken_axis scale_y_break gap_plot break_y"),
    ('chart.use_scale_y("square root")', "set_yscale scale_y_sqrt scale_y_continuous"),
    ('chart.use_scale_x("square root")', "set_xscale scale_x_sqrt scale_x_continuous"),
    ("chart.use_log_scale_y(through_zero=True)", "symlog pseudo_log_trans"),
    ('chart.use_background_colour("ivory")', "set_facecolor plot_bgcolor panel_background"),
    ('chart.draw_hexagon_bins(x="hours", y="height")', "hexbin geom_hex density_heatmap"),
    ('chart.draw_time_bars(start=[1, 3, 6], end=[4, 7, 9], y=["plan", "build", "test"])',
     "broken_barh timeline gantt gantt_chart"),
    ("chart.draw_rectangle(x_between=[4, 6], y_between=[60, 80])", "Rectangle add_patch geom_rect rect"),
    ("chart.draw_circle(centre=[5, 70], radius=1)", "Circle add_circle"),
    ('chart.draw_residual_dots(x="hours", y="marks")', "residplot resid_plot residuals_plot"),
    ('chart.draw_event_lines(x="hours", y="class")', "eventplot event_plot raster_plot"),
    ('chart.draw_bars_3d(x="month", y="city", z="rain")', "bar3d bar_3d"),
]

# chart.<name>, charts finishing PR (API audit of matplotlib 3.11.2 and seaborn 0.13.2, 2026-11-27): names with a
# chart word but no pointer. matplotlib's and seaborn's names typed with plt., ax., fig. or sns. in front look here
# first (NAMESPACES below), so plt.title is the title and not pandas' str.title.
_CHART_4 = [
    ("chart.as_matplotlib(), which gives the chart's matplotlib Figure: fig = chart.as_matplotlib(), then "
     "ax = fig.axes[0] is its Axes, and any matplotlib code works on them",
     "gcf gca get_figure get_axes Figure Axes fig ax axes figure plt pyplot matplotlib mpl"),
    ('chart.draw_polygon(corners=[[1, 40], [3, 80], [5, 50]]) fills a shape; chart.draw_area(x="year", '
     'y="population") fills the space under a line', 'fill'),
    # matplotlib gallery batches 3-4 (approved by Manish 2026-11-29): jobs that now have a word or an option
    ('chart.draw_lines(x="month_number", y="temperature"), then chart.put_axes_through_zero(with_arrows=True)',
     "SubplotZero axisartist"),
    ('chart.hide_frame("top", "right") hides those lines of the frame; move_out=10 sets the others apart',
     "spines Spine"),
    ('chart.put_ticks_x(where="top") or chart.put_ticks_y(where="right")', "tick_top tick_right"),
    ('chart.draw_lines(x="month_number", y="rain"), then chart.write_ticks_y_as("short numbers", ending_with="mm")',
     "EngFormatter"),
    ('chart.draw_lines(x="date", y="level"), then chart.write_ticks_x_as("short dates")', "ConciseDateFormatter"),
    ('chart.use_style("hand drawn")', "xkcd"),
    ('chart.save("report.pdf", with_more_pages=[chart_b, chart_c])', "PdfPages"),
    ('chart.label_x("Month") and chart.label_y("Rain") also name the axes of a whole page of charts '
     'made with sdata.put_side_by_side(chart_a, chart_b)', "supxlabel supylabel"),
    ('chart.use_font("fonts/MyFont.ttf") reads the font from its file', "addfont"),
    ('chart.use_font("LaTeX")', "usetex"),
    ('chart.use_colours(how_many=10, from_colour_list="petroff10")', "color_sequences"),
    ("sdata.put_one_above_other(chart_a, chart_b, with_close_up_lines=True)", "BboxConnector BboxPatch"),
    ("sdata.put_one_above_other(chart_a, chart_b, same_x=True, with_no_gaps=True)", "hspace wspace"),
    ('chart.draw_lines(x="month_number", y="temperature"), then chart.add_second_y("rain") and '
     'chart.add_third_y("wind_speed")', "parasite_axes host_subplot"),
    ('chart.draw_boxes(x="class", y="marks", notched=True)', "notch shownotches"),
    ('chart.draw_boxes(x="class", y="marks", with_average_mark=True)', "showmeans meanline"),
    ('chart.draw_boxes(x="class", y="marks", whiskers_reach=[5, 95]) (or 1.5, or "all values")', "whis"),
    ('chart.draw_boxes(x="site", median="med", middle_half=["q1", "q3"], whisker_ends=["low", "high"]) draws boxes '
     "from numbers already worked out", "bxp boxplot_stats"),
    ('chart.draw_histogram(x="marks", colour="breakfast", back_to_back=True)', "bihistogram"),
    ('chart.draw_violins(x="class", y="marks", inside="quartile lines")', "inner quart showmedians"),
    ('chart.draw_dots(x="hours", y="marks", colour="class", with_oval=True)', "confidence_ellipse"),
    ('chart.draw_pie(labels="fruit", values="count", break_down="apple", by="shop")', "bar_of_pie"),
    ('chart.draw_pie(labels="fruit", values="count", grouped_by="shop")', "nested_pie"),
    ('chart.draw_bars(x="fruit", y="count", hatched=True, pattern_colour="white")', "hatchcolor"),
    # matplotlib gallery batches 1-2 (approved by Manish 2026-11-29): jobs that now have a word or an option
    ('chart.draw_band(y=..., between=[..., ...]): give y= instead of x=, and the band lies on its side',
     "fill_betweenx"),
    ('chart.draw_area(x="month_number", y="rain", joined_by="steps", down_to=0)', "stairs"),
    ('chart.draw_heatmap(x="east", y="north", value="height", only_non_zero=True)', "spy"),
    ('chart.draw_contour(x="east", y="north", z="height", with_numbers=True)', "clabel"),
    ('chart.draw_heatmap(x="east", y="north", value="height", light_from="top left")', "LightSource hillshade"),
    ('chart.draw_spectrum("signal", sorted_by="time", show="angle")', "angle_spectrum"),
    ('chart.draw_spectrum("signal", sorted_by="time", show="phase")', "phase_spectrum"),
    ('chart.draw_spectrum("signal", "vibration", sorted_by="time", show="cross power")', "csd"),
    ('chart.draw_spectrum("signal", "vibration", sorted_by="time", show="coherence")', "cohere"),
    ('chart.draw_lines(x="month_number", y="temperature", colour_changes_with="rain")', "LineCollection"),
    ('chart.draw_heatmap(x="east", y="north", value="height"), then chart.use_colour_scale(log_scale="both signs", '
     "log_from=1)", "SymLogNorm"),
    ('chart.draw_heatmap(x="east", y="north", value="height"), then chart.use_colour_scale(stretch="square root")',
     "PowerNorm"),
    ('chart.draw_lines(x="month", y="temperature", colour="city")', "lineplot"),
    ('chart.draw_dots(x="hours", y="marks"), then chart.draw_one_chart_for_each_group_in("class") for one chart per '
     "group (draw_lines for lines)", "relplot"),
    ('chart.draw_histogram(x="marks"), then chart.draw_one_chart_for_each_group_in("class") for one chart per group '
     "(draw_density or draw_cumulative_share for the other kinds)", "displot distplot"),
    ('chart.draw_bars(x="class", y="marks") (or draw_boxes, draw_violins, draw_all_dots, draw_count_bars), then '
     'chart.draw_one_chart_for_each_group_in("subject") for one chart per group', "catplot"),
    ('sdata.draw_all_pairs(sdata.get_example("marks"), colour="class")', "pairplot PairGrid"),
    ('chart.draw_dots(x="hours", y="marks"), then chart.draw_side_histograms()', "JointGrid"),
    ('chart.draw_heatmap(x="month", y="city", value="rain", cluster=True)', "clustermap"),
    ('chart.draw_bars(x="subject", y="marks", colour="class")', "grouped_bar"),
    ('chart.draw_area(x="month", y="rain", colour="city", stacked=True)', "stackplot"),
    ('chart.draw_lines(x="month_number", y="temperature", joined_by="steps")', "step"),
    ('chart.draw_heatmap(x="month", y="city", value="rain")', "matshow pcolor pcolorfast"),
    ('chart.draw_contour(x="east", y="north", z="height"), which joins scattered points up as tricontour does',
     "tricontour tricontourf"),
    ('chart.draw_surface(x="east", y="north", z="height")', "plot_trisurf"),
    ('chart.draw_surface(x="east", y="north", z="height", as_wires=True)', "plot_wireframe"),
    ('chart.draw_dots_3d(x="east", y="north", z="height")', "scatter3D"),
    ("chart.look_from(height=90)", "set_top_view"),
    ('chart.write_note("tallest", x=8, y=95)', "text2D text3D Annotation Text"),
    ("chart.draw_arrow(start=[2, 40], end=[4, 60])", "Arrow FancyArrowPatch"),
    ("chart.draw_line_with_slope(1, through=(0, 0))", "AxLine"),
    ('chart.draw_pie(labels="fruit", values="count")', "pie_label"),
    ('chart.draw_bars(x="class", y="marks"), then chart.write_numbers_on_bars()', "bar_label"),
    ("chart.use_log_scale_x(), then chart.use_log_scale_y()", "loglog"),
    ("chart.flip_x()", "invert_xaxis set_xinverted"),
    ("chart.flip_y()", "invert_yaxis set_yinverted"),
    ("chart.set_range_x(0, 10)", "set_xbound set_xlim3d"),
    ("chart.set_range_y(0, 100)", "set_ybound set_ylim3d"),
    ("chart.set_range_z(-10, 20)", "set_zbound set_zlim3d"),
    ('chart.put_ticks_x(1, 4, 7, 10, labels=["one", "four", "seven", "ten"])',
     "set_xticklabels FixedLocator FixedFormatter"),
    ('chart.put_ticks_y(0, 50, 100, labels=["none", "half", "all"])', "set_yticklabels"),
    ('chart.put_ticks_z(-10, 0, 10, 20, labels=["deep", "sea level", "hill", "top"])', "set_zticklabels"),
    ("chart.put_ticks_x(how_many=5)", "locator_params MaxNLocator LinearLocator"),
    ("chart.put_ticks_x(every=5)", "MultipleLocator"),
    ("chart.hide_ticks_x()", "NullLocator NullFormatter"),
    ('chart.write_ticks_y_as("thousands"), or "percent", "scientific" or "plain"',
     "ticklabel_format FormatStrFormatter StrMethodFormatter PercentFormatter"),
    ("chart.rotate_labels_x(45)", "autofmt_xdate"),
    ("chart.rotate_labels_x(45) to turn the tick labels, chart.hide_ticks_x() to hide the ticks, or "
     "chart.use_font_size(ticks=10) for their size", "tick_params"),
    ('chart.hide_frame() for axis("off"), chart.use_true_shape() for axis("equal"), or chart.set_range_x(0, 10) '
     "and chart.set_range_y(0, 100) for the ranges", "axis"),
    ("chart.hide_frame() takes the whole frame away (the paper look already leaves out the top and right lines); "
     'chart.hide_frame("top", "right", move_out=10) hides those sides and sets the others apart, as despine(offset=10)',
     "despine set_frame_on"),
    ('chart.label_colour_bar("Rain (mm)"): a colour scale gets its colour bar by itself, and chart.hide_colour_bar() '
     "takes it away", "colorbar"),
    ('chart.use_colour_scale("magma", between=[0, 30])', "clim Normalize"),
    ('chart.use_colour_scale("magma")', "get_cmap set_cmap colormaps Colormap viridis magma inferno plasma jet"),
    ('chart.use_colours("Set2")', "color_palette set_palette set_prop_cycle cycler mpl_palette husl_palette "
                                   "hls_palette"),
    ('chart.use_colour_scale("white", "navy")', "light_palette dark_palette blend_palette cubehelix_palette"),
    ('chart.use_colour_scale("blue to red", middle=0)', "diverging_palette TwoSlopeNorm CenteredNorm"),
    ('chart.use_style("school"), or "paper", "presentation", "dark" or "black and white"; matplotlib\'s style sheets '
     'by their names too, such as chart.use_style("ggplot")', "set_theme set_style axes_style use"),
    # sns.set is the old name of set_theme; matplotlib's ax.set(xlabel=..., title=...) sets several things at once
    ('chart.use_style("school") for seaborn\'s set (the old name of set_theme); matplotlib\'s ax.set(xlabel=..., '
     "title=...) is label_x, label_y, write_title_on_top and the other words, one for each", "set"),
    # the spacing between parts needs nothing: simplydata always draws with matplotlib's constrained layout
    ('chart.set_size(width=17, height=12, unit="cm") gives more room; the spacing itself needs nothing, as '
     "simplydata always uses matplotlib's constrained layout, so labels do not overlap; the room between charts: "
     "sdata.put_side_by_side(chart_a, chart_b, gap=20)", "tight_layout subplots_adjust set_tight_layout "
                                                         "set_constrained_layout set_layout_engine"),
    ("chart.use_style(\"presentation\") for bigger text and lines (seaborn's \"talk\"), or chart.use_font_size(14)",
     "set_context plotting_context"),
    ('chart.use_style("school"), chart.use_font("DejaVu Serif") or chart.use_font_size(14) set the look; any other '
     "matplotlib setting is left to matplotlib: chart.as_matplotlib()", "rc rc_context rcParams rcdefaults"),
    ('chart.write_caption_at_bottom("Data from 2026")', "figtext"),
    ('chart.set_size(width=17, height=8, unit="cm")', "set_figwidth set_figheight figaspect"),
    ('chart.save("chart.png", resolution=300)', "set_dpi get_dpi"),
    ("chart.add_zoom_box(x_between=[2, 4], y_between=[40, 60])", "indicate_inset indicate_inset_zoom"),
    ('chart.draw_one_chart_for_each_group_in("class", same_y=True)', "sharex sharey"),
    ("sdata.put_in_rows_and_columns([chart_a, chart_b, chart_c], per_row=2)",
     "subplot subplot2grid subplot_mosaic subfigures add_subfigure add_subplot add_gridspec GridSpec SubplotSpec"),
    ("sdata.put_side_by_side([chart_a, chart_b], with_one_legend=True)", "figlegend"),
    ("chart.get_text_drawn()", "get_yticklabels get_xmajorticklabels get_ymajorticklabels get_xminorticklabels "
                               "get_yminorticklabels get_suptitle get_supxlabel get_supylabel "
                               "get_legend_handles_labels get_zlabel get_zticklabels get_zmajorticklabels "
                               "get_zminorticklabels"),
    ("chart.get_numbers_drawn()", "get_lines get_images"),
    ("chart.get_scales_drawn()", "get_xbound get_ybound get_xinverted get_yinverted xaxis_inverted yaxis_inverted "
                                 "get_zlim get_zscale get_zticks get_zbound get_zinverted zaxis_inverted get_xlim3d "
                                 "get_ylim3d get_zlim3d"),
]

# nums.<name> (numbers). Older ones (mean, sum, min ...) are in numbers/_base.py HINTS.
_NUMBERS = [
    ('numbers.fit_distribution("gamma")', "fit fitdistr fitdist"),
    ('numbers.change_unit(to="km", recorded_in="miles")', "convert_unit unit_conversion"),
    # B1 fixes (cause A04): find_variance got "Did you mean .find_median()?"
    ("numbers.find_standard_deviation() ** 2 for the variance (sample, n - 1, as R var())", "find_variance variance"),
    ("numbers.find_spectrum(time_step=0.01)", "fft_power spectral_density"),
    ("numbers.find_autocorrelation(rows_back=10)", "acf"),
    ('numbers.find_autocorrelation(rows_back=5, show="partial")', "pacf"),
    ('numbers.smooth(test_method="median", window=5)',
     "runmed medfilt median_filter savgol_filter sgolayfilt ewm ewma gaussian_filter1d whittaker_henderson wiener "
     "moving_average convolve1d"),
    ("numbers.remove_trend()", "detrend"),
    ("numbers.keep_each_frequency_that(is_below=5, time_step=0.01)",
     "butter cheby1 cheby2 ellip bessel lowpass low_pass highpass high_pass bandpass band_pass filtfilt sosfiltfilt "
     "sosfilt lfilter iirpeak"),
    ("numbers.remove_each_frequency_that(is_equal_to=50, time_step=0.005)",
     "notch iirnotch iircomb bandstop band_stop"),
    ("numbers.find_each_peak_that(is_at_least=1)", "findpeaks argrelmax peak_prominences peak_widths"),
    ("numbers.find_each_dip_that(is_at_most=-1)", "argrelmin find_valleys find_troughs"),
    ("numbers.take_fourier_transform()", "fft rfft dft fft2"),
    ("numbers.find_envelope()", "hilbert analytic_signal"),
    ("numbers.convolve_with([1, 2, 1])", "convolve"),
    # NumPy gaps B2 (2026-12-06): flip=False, as grid.convolve_with
    ('numbers.convolve_with([1, 2, 1], flip=False, keep="overlap") slides the other numbers without turning them round '
     '(NumPy np.correlate; keep="overlap" is its "valid", keep="all" its "full")', "correlate"),
    ("numbers.deconvolve_by([1, 2, 3])", "deconvolve deconv"),
    ("numbers.change_time_step(to=0.01, time_step=0.005)", "resample resample_poly decimate downsample"),
    ("numbers.start_chart()", "plot hist"),
    ("numbers.keep_random_numbers(3, with_seed=1)", "sample"),
    # NumPy + SciPy phase, batch 2: NumPy's choice puts back by default, as make_random_picks does
    ("numbers.make_random_picks(how_many=40, with_seed=1)", "choice choices randsample datasample"),
    ("numbers.turn_into_log_odds()", "logit qlogis"),
    ("numbers.turn_into_chances()", "expit sigmoid plogis logsig logistic"),
    ("numbers.count_each()", "value_counts tabulate"),
    # NumPy + SciPy phase, batch 1 (approved by Manish 2026-11-25): words on numbers, grids and blocks alike
    ('numbers.turn_into_yes_or_no(is_above=20)', 'mask greater logical'),
    ('numbers.turn_into_yes_or_no(is_above=20) makes yes or no values; join them with & (both), | (either) and '
     '~ (not)', 'logical_and logical_or logical_not'),
    ("numbers.turn_into_yes_or_no(is_below=20)", "less"),  # second review of numbers-int-2: less is below
    ("numbers.keep_numbers_where(yes_no)", "compress extract"),
    ('numbers.replace_numbers_where(yes_no, with_value="empty")', "ifelse"),
    ("numbers.count_numbers_that(is_above=25)", "count_nonzero nnz"),
    ("numbers.check_if_any_number(is_above=30)", "any sometrue"),
    ("numbers.check_if_all_numbers(is_at_least=0)", "all alltrue"),
    ("numbers.check_if_same_as(other, within=0.001)", "allclose array_equal array_equiv is_same_as"),
    # NumPy gaps B2: one yes or no for each number
    ("numbers.turn_into_yes_or_no(is_equal_to=other, within=0.001) gives one yes or no for each number (NumPy "
     "np.isclose(numbers, other, rtol=0, atol=0.001)); numbers.check_if_same_as(other, within=0.001) one answer for all",
     "isclose"),
    ("numbers.find_where_biggest()", "argmax nanargmax"),
    ("numbers.find_where_smallest()", "argmin nanargmin"),
    ("numbers.make_pair_table_with(other, by_subtracting=True)", "outer kron times_table_with bsxfun"),
    ("numbers.round_down()", "floor"),
    ("numbers.round_up()", "ceil ceiling"),
    ("numbers.take_whole_part()", "trunc fix modf"),
    ('numbers.take_sin(), with the angles in radians', 'sin'),
    ('numbers.take_sin(full_turn=360), with the angles in degrees', 'sind'),
    ('numbers.take_cos(), with the angles in radians', 'cos'),
    ('numbers.take_cos(full_turn=360), with the angles in degrees', 'cosd'),
    ('numbers.take_tan(), with the angles in radians', 'tan'),
    ('numbers.take_tan(full_turn=360), with the angles in degrees', 'tand'),
    ('numbers.change_angles_to("degrees")', 'rad2deg degrees'),
    ('numbers.change_angles_to("radians")', 'deg2rad radians'),
    ("numbers.divide_by(7, rounding_down=True)", "floor_divide floordiv"),
    ("numbers.take_fourier_transform(with_zero_in_middle=True)", "fftshift ifftshift"),
    # Numbers phase, batch 3 (approved by Manish 2026-11-25); the grid words' other names are in NumberGrid._HINTS
    ("numbers.turn_into_running_area(time_step=60)", "cumulative_trapezoid cumtrapz cumulative_simpson"),
    ("numbers.take_cube_root()", "cbrt nthroot"),
    ("numbers.find_coherence_with(other, time_step=0.01)", "coherence csd mscohere cohere"),
    ("numbers.take_cosine_transform()", "dct"),
    ('numbers.take_cosine_transform(kind="sine")', "dst"),
    ("numbers.show_as_fraction()", "nsimplify Rational rat as_fraction"),
    # families for 100 %, batches 10-12 (approved by Manish 2026-11-28, plan section 2.4): NumPy and R names
    ("numbers.find_product()", "prod product nanprod"),
    ('numbers.turn_into_running_total(show="product")', "cumprod nancumprod cumulative_prod"),
    ("numbers.turn_into_changes()", "diff ediff1d differences"),
    ("numbers.turn_into_slopes(time_step=1)", "gradient slopes"),
    ("numbers.count_in_bins(edges=[0, 10, 20, 50])", "histogram histogram_bin_edges histc hist_counts"),
    ("numbers.find_bin_of_each(edges=[0, 10, 20, 50])", "digitize findInterval discretize bin_of"),
    ('numbers.sort(show="positions")', "argsort order"),
    ("numbers.sort(then_by=other_numbers)", "lexsort"),
    ("numbers.keep_numbers_also_in(other_numbers)", "intersect intersect1d intersection"),
    ("numbers.remove_numbers_also_in(other_numbers)", "setdiff setdiff1d difference"),
    ("numbers.keep_numbers_in_only_one(other_numbers)", "setxor setxor1d symmetric_difference"),
    ("numbers.join_numbers_with(other_numbers)", "union union1d"),
    ('numbers.remove_duplicate_numbers(show="positions")', "unique_all"),
    ('numbers.remove_duplicate_numbers(show="which number")', "unique_inverse"),
    ("numbers.find_dot_product_with(other_numbers)", "dot vdot inner vecdot dot_product"),
    ("numbers.find_cross_product_with(other_numbers)", "cross cross_product"),
    ("numbers.find_positions_where(is_above=30)", "flatnonzero nonzero argwhere which find"),
    ("numbers.find_size()", "norm vector_norm magnitude"),
    ('numbers.change_angles_to("radians", remove_jumps=True)', "unwrap"),
]

# block.<name> (blocks of numbers, NumPy + SciPy phase batch 1). The words of numbers above work on blocks too.
_BLOCKS = [
    ('block.change_shape_to(8, "rest")', "reshape flatten_to"),
    # NumPy gaps B2: ndarray.resize fills with zeros, np.resize repeats
    ('block.change_shape_to(4, 2, fill=0) gives a new shape of any size, filled with 0 after the numbers run out '
     '(NumPy ndarray.resize); fill="repeat" repeats the numbers (np.resize)', "resize"),
    ('block.add_direction("image", at_position=0)', "expand_dims newaxis atleast_1d atleast_2d atleast_3d unsqueeze"),
    ("block.remove_directions_of_size_one()", "squeeze"),
    ('block.swap_directions("row", "column")', "swapaxes permute_dims permute"),
    ('block.move_direction("colour", to_position=0)', "moveaxis movedim rollaxis"),
    ('block.reverse(over="row")', "flip flipud"),
    ('block.reverse(over="column") turns the order of the columns round', "fliplr"),
    ("block.rotate(by_quarter_turns=1)", "rot90"),
    ('block.move_round_by(3, over="hour")', "roll circshift"),
    ('block.insert_numbers(0, at_position=1, over="row")', "insert"),
    ('block.repeat_each_number(3, over="hour")', "repeat repeat_interleave"),
    ('block.repeat_whole_block(24, over="hour")', "tile repmat"),
    ('block.add_numbers_from(other, over="row")', "concatenate hstack vstack append cat"),
    ('block.split_into_pieces(3, over="row")', "array_split split hsplit vsplit dsplit"),
    ('block.split_into_one_block_per("image")', "unstack unbind"),
    ("block.stretch_to((24, 8, 12))", "broadcast_to expand expand_as"),
    ("block.show_how_it_lines_up_with(other)", "broadcast_shapes broadcast"),
    ('block.keep_where("latitude", is_between=[60, 80])', "sel crop"),
    ('block.keep_by_position_in("image", [0, 2])', "isel take take_along"),
    ('block.remove_by_position_in("image", 39)', "delete drop_isel"),
    ("block.count_directions()", "ndim dim"),
    ("block.find_direction_names()", "dims dim_names"),
    ("block.find_shape()", "size_of"),  # block.shape is the size itself, as NumPy (2026-12-01)
    # NumPy + SciPy phase, batch 2 (approved by Manish 2026-11-25)
    ('block.save("out.nc")', "to_netcdf"),
    ('block.find_average(in_each="month") for all Januaries together, or block.find_average(every="month") for each '
     'calendar month', "groupby resample climatology retime groupsummary"),
    ('block.find_average(in_groups_of={"latitude": 4, "longitude": 4})', "coarsen block_reduce blockproc aggregate"),
    ("block.find_values_at(latitude=60.5, longitude=5.25)",
     "interp interpn map_coordinates RegularGridInterpolator interp2 interp3 extract"),
    ("block.get_numbers_nearest_to(latitude=60.4, longitude=5.3)", "nearest knnsearch"),
    ('block.turn_into_change_from_average(in_each="month")', "anomalies anomaly"),
    ('block.smooth(over=["latitude", "longitude"], test_method="gaussian", width=2)',
     "gaussian_filter uniform_filter median_filter convolve2d rolling focal imgaussfilt medfilt2 conv2"),
    ("block.change_size_to(latitude=90, longitude=180)", "zoom imresize"),
    ("block.rotate(by_degrees=15)", "imrotate"),
    ('block.get_labels_of("time")', "coords indexes"),
    ('block.add_labels_to("time", dates)', "assign_coords set_index"),
]


# Tables finishing PR: names inside pandas' and Polars' namespaces, which mean something else on a table.
# str.<name>: pandas Series.str and Polars Expr.str (the text steps)
_TEXT = [
    ('table.keep_rows_where("name", contains="an") to keep the rows; for a yes or no column, a written condition: '
     "table.add_group_column(\"has_an\", rules={\"name contains 'an'\": \"yes\"}, otherwise=\"no\")",
     "contains contains_any"),
    ('table.keep_rows_where("name", starts_with="A")', "startswith starts_with"),
    ('table.keep_rows_where("name", ends_with="n")', "endswith ends_with"),
    ('table.keep_rows_where("sample_id", matches_pattern="^S[0-9]+$")', "match fullmatch"),
    ('table.turn_into_numbers("sample_id", show_problems=True) shows the cells that are not numbers; '
     'table.keep_rows_where("sample_id", matches_pattern="^[0-9]+$") keeps text made of digits (letters: '
     '"^[A-Za-z]+$")', "isdigit isnumeric isdecimal isalpha isalnum"),
    ("table.add_column(\"semicolons\", \"count_text(genes, ';')\")", "count count_matches"),
    ('table.add_column("name_length", "length(name)")', "len len_chars"),
    ('table.replace_text_in("name", "Mr ", with_value="")', "replace replace_all replace_many"),
    ('table.replace_text_in("name", matches_pattern="^Dr ", with_value="")',
     "removeprefix removesuffix strip_prefix strip_suffix"),
    ('table.add_column_with_part_of_text("code", from_column="sample_id", characters=[1, 4])', "slice get"),
    ('table.add_column_with_part_of_text("initial", from_column="name", first_characters=1)', "head"),
    ('table.add_column_with_part_of_text("last_two", from_column="name", last_characters=2)', "tail"),
    ('table.add_column_with_part_of_text("number", from_column="sample_id", matches_pattern="[0-9]+")',
     "extract extract_groups"),
    ('table.split_column("name", separator=" ", into=["first_name", "last_name"]) for new columns, or '
     'table.split_into_rows("genes", separator=";") for new rows', "split split_exact splitn"),
    # batch 32 (S6, approved by Manish 2026-11-28): splitting and finding from the end
    ('table.split_column("name", separator=" ", into=["first_names", "last_name"], from_the_end=True) splits at '
     "the last separators", "rsplit rpartition"),
    ('table.add_column("name_and_class", by_joining_text=["name", "class"], separator=" ") joins columns side by '
     'side; table.find_summary_of("name", show=["joined text"], for_each_group_in="class") joins the text of many '
     "rows into one cell", "join cat concat"),
    ('table.add_column_with_part_of_text("found", from_column="genes", matches_pattern="[a-z]+[A-Z0-9]", '
     'every_match=True)',
     "extractall findall extract_all extract_many find_many"),
    ('table.add_column_with_part_of_text("where_an", from_column="name", position_of="an")',
     "find index"),
    ('table.add_column_with_part_of_text("last_an", from_column="name", position_of="an", from_the_end=True)',
     "rfind rindex"),
    ('table.turn_into_lowercase("name")', "lower to_lowercase casefold"),
    ('table.turn_into_uppercase("name")', "upper to_uppercase"),
    ('table.turn_into_title_case("name")', "title to_titlecase"),
    ('table.turn_into_sentence_case("name") (a capital for the first letter of the whole text only; '
     'table.turn_into_title_case("name") gives every word one)', "capitalize"),
    ('table.turn_into_swapped_case("name") swaps capital and small letters', "swapcase"),
    ('table.remove_extra_spaces_in("name")', "strip lstrip rstrip strip_chars strip_chars_start strip_chars_end"),
    ('table.add_zeros_in_front_of("sample_id", to_length=3) (zeros at the start, a minus sign kept in front)', "zfill"),
    ('table.fill_text_to_length_in("code", to_length=8, at="end", with_character="-") (at="start" or "both ends" '
     "too)", "pad rjust ljust center pad_start pad_end"),
    ('table.spread_into_yes_no_columns("fruit", separator="|")', "get_dummies"),
    ('table.turn_into_dates("when", written_like="03/15/2026")', "to_datetime strptime to_date to_time"),
    ('table.turn_into_numbers("price")', "to_integer to_decimal"),
    ('table.turn_into_standard_characters("name") (form="NFC", or "NFD", "NFKC", "NFKD"; the manual chapter "From '
     'pandas (and Polars) to simplydata" says when you need it)', "normalize"),
    ('table.turn_into_backwards_text("name") writes each text backwards', "reverse"),
]

# dt.<name>: pandas Series.dt and Polars Expr.dt (the date steps)
_DATES = [
    ('table.add_column_with_part_of_date("year", from_column="date", part="year")', "year iso_year"),
    ('table.add_column_with_part_of_date("month", from_column="date", part="month")', "month"),
    ('table.add_column_with_part_of_date("day", from_column="date", part="day")', "day"),
    ('table.add_column_with_part_of_date("hour", from_column="time", part="hour")', "hour"),
    ('table.add_column_with_part_of_date("minute", from_column="time", part="minute")', "minute"),
    ('table.add_column_with_part_of_date("second", from_column="time", part="second")', "second"),
    ('table.add_column_with_part_of_date("quarter", from_column="date", part="quarter")', "quarter"),
    ('table.add_column_with_part_of_date("week", from_column="date", part="week")', "week isocalendar"),
    ('table.add_column_with_part_of_date("weekday", from_column="date", part="weekday"): Monday is 1 and Sunday '
     '7, as Polars (pandas has Monday 0)', 'weekday day_of_week dayofweek'),
    ('table.add_column_with_part_of_date("weekday", from_column="date", part="weekday name")', "day_name"),
    ('table.add_column_with_part_of_date("month", from_column="date", part="month name")', "month_name"),
    ('table.add_column_with_part_of_date("day_number", from_column="date", part="day of year")',
     "day_of_year dayofyear ordinal_day"),
    ('table.add_column_with_part_of_date("day", from_column="time", part="date")', "date normalize"),
    ('table.add_column_with_part_of_date("clock", from_column="time", part="time")', "time"),
    ('table.add_column_with_part_of_date("days", from_column="date", part="days in month")',
     "days_in_month daysinmonth"),
    ('table.add_column_with_part_of_date("leap", from_column="date", part="is leap year")', "is_leap_year"),
    ('table.add_column_with_part_of_date("month_end", from_column="date", part="is month end")', "is_month_end"),
    ('table.add_column_with_part_of_date("first_day", from_column="date", part="is month start")', "is_month_start"),
    ('table.add_column_with_part_of_date("quarter_start", from_column="date", part="is quarter start")',
     "is_quarter_start"),
    ('table.add_column_with_part_of_date("quarter_end", from_column="date", part="is quarter end")', "is_quarter_end"),
    ('table.add_column_with_part_of_date("year_start", from_column="date", part="is year start")', "is_year_start"),
    ('table.add_column_with_part_of_date("year_end", from_column="date", part="is year end")', "is_year_end"),
    ('table.add_column_with_part_of_date("last_day", from_column="date", part="month end")', "month_end"),
    ('table.add_column_with_part_of_date("working", from_column="date", part="is working day")',
     "is_business_day is_busday"),
    ('table.add_column("due", "add_working_days(date, 10)")', "add_business_days"),
    ('table.add_column_with_part_of_date("seconds", from_column="date", part="unix time")', "epoch timestamp"),
    ('table.turn_into_text("date", written_like="2026-12-31"), then table.add_column("when", by_joining_text=["date", '
     '"clock"], separator=" "), then table.turn_into_dates("when")', "combine"),
    ('table.find_average_of("sales", for_each_group_in="date", every="month")', "to_period"),
    ('table.round_dates_in("date", down_to="month")', "floor truncate month_start"),
    ('table.round_dates_in("date", up_to="month")', "ceil"),
    ('table.round_dates_in("time", to_the="hour")', "round"),
    ('table.turn_into_text("date", written_like="31.12.2026")', "strftime to_string"),
    ('table.change_time_zone_in("time", to="UTC", recorded_in="Europe/Oslo")',
     "tz_convert tz_localize convert_time_zone replace_time_zone"),
    ('table.add_column("check_on", from_column="date", plus="1 month")', "offset_by"),
    ('table.add_column("days", by_subtracting=["end", "start"], counted_in="days")',
     "days total_days total_hours total_minutes total_seconds"),
    ('table.change_part_of_date_in("date", part="year", to=2026) sets one part of each date', "replace"),
]

# groupby.<name>: pandas DataFrame.groupby() and Polars group_by(); the names not here mean the same as on a table
_GROUPS = [
    ('table.keep_groups_where("average(marks) >= 50", for_each_group_in="school")', "filter"),
    ('table.keep_rows_where("class", is_equal_to="A")', "get_group"),
    ('table.keep_first_rows(2, for_each_group_in="class")', "head"),
    ('table.keep_last_rows(2, for_each_group_in="class")', "tail"),
    ('table.count_rows(for_each_group_in="class")', "size len"),
    # pandas groupby().count() counts the filled cells of each column in each group
    ('table.find_summary_of(["marks", "hours"], show=["count"], for_each_group_in="class") counts the filled cells '
     "of each column (table.count_rows(for_each_group_in=\"class\") counts the rows)", "count"),
    ('table.find_summary_of(show={"marks": ["average", "count"], "hours": ["total"]}, for_each_group_in="class"): '
     "different measures for different columns, one row for each group", "agg aggregate"),
    ('table.check_if_all_values_in("marks", is_above=40, for_each_group_in="class")', "all"),
    ('table.check_if_any_value_in("marks", is_above=90, for_each_group_in="class")', "any"),
    ('table.find_summary_of("marks", show=["product"], for_each_group_in="class")', "prod product"),
    ('table.find_summary_of("name", show=["joined text"], for_each_group_in="class")', "implode"),
    ('table.find_correlation_between("hours", "marks") on the rows of one group (table.keep_rows_where first)',
     "corrwith"),
    ('table.add_column("share", "marks / total(marks) * 100", for_each_group_in="class")', "transform"),
    ('table.run_on_each_group(my_function, for_each_group_in="class") runs your own function on the rows of each '
     "group and joins the answers into one table", "apply map_groups"),
    ("table.as_pandas() hands the table to pandas, where pipe works (simplydata words chain one after the other)",
     "pipe"),
    ('table.keep_biggest_rows(1, by="marks", for_each_group_in="class")', "idxmax arg_max"),
    ('table.keep_smallest_rows(1, by="marks", for_each_group_in="class")', "idxmin arg_min"),
    ('table.add_row_number_column("number", for_each_group_in="class")', "cumcount"),
    ('table.add_rank_column("group_number", from_column="class", biggest_first=False, when_tied="no gaps")',
     "ngroup"),
    ('table.add_running_column("so_far", from_column="marks", show="total", for_each_group_in="class")',
     "cumsum cum_sum"),
    ('table.add_running_column("best_so_far", from_column="marks", show="biggest", for_each_group_in="class")',
     "cummax cum_max"),
    ('table.add_running_column("lowest_so_far", from_column="marks", show="smallest", for_each_group_in="class")',
     "cummin cum_min"),
    ('table.fill_empty_cells_in("price", with_the="value above", sorted_by="date", for_each_group_in="shop") '
     "fills each gap from the row above in its own group", "ffill forward_fill"),
    ('table.fill_empty_cells_in("price", with_the="value below", sorted_by="date", for_each_group_in="shop") '
     "fills each gap from the row below in its own group", "bfill backward_fill"),
    ('table.find_summary_of("marks", show=["variance", "standard error", "skewness", "kurtosis"], '
     'for_each_group_in="class")', "var sem skew kurt kurtosis"),
    ('table.find_summary_of("marks", show=["count", "average", "standard deviation", "smallest", "percentile 25", '
     '"median", "percentile 75", "biggest"], for_each_group_in="class")', "describe"),
    ('table.add_previous_value_column("last_year", from_column="population", for_each_group_in="country"), or '
     "rows_ahead=1 for the next value", "shift"),
    ('table.add_rank_column("place", from_column="marks", biggest_first=False, when_tied="share the average '
     'place", for_each_group_in="class"): 1 for the smallest value of each group, as pandas', 'rank'),
    ('table.add_rolling_column("smooth", from_column="sales", for_each_group_in="shop")', "rolling"),
]


def _build(groups):
    table = {}
    for written, names in groups:
        for name in names.split():
            assert name not in table, f"other name {name} is listed twice"
            table[name] = written
    return table


# list.<name> and arr.<name>: Polars list (and array) columns. simplydata keeps one value in each cell (G12, approved
# by Manish 2026-11-28), so every list job points to split_into_rows and the hand-over to Polars.
_LIST_POINTER = ('table.split_into_rows("genes", separator=";") gives each value a row of its own, where table words '
                 "work on it; list columns themselves are left to Polars: table.as_polars(), then pl.col(...).list")
_LISTS = [(_LIST_POINTER, "agg all any arg_max arg_min concat contains count_matches diff drop_nulls eval explode "
                          "filter first gather gather_every get head item join last len max mean median min "
                          "n_unique reverse sample set_difference set_intersection set_symmetric_difference "
                          "set_union shift slice sort std sum tail to_array to_map to_struct unique var")]


# Axes3D.<name>: the 3D Axes of mpl_toolkits.mplot3d, where scatter, plot and bar mean the 3D words
_CHART_3D = [
    ('chart.draw_dots_3d(x="east", y="north", z="height")', "scatter scatter3D"),
    ('chart.draw_lines_3d(x="east", y="north", z="height")', "plot plot3D"),
    ('chart.draw_bars_3d(x="month", y="city", z="rain")', "bar bar3d"),
    ('chart.draw_surface(x="east", y="north", z="height")', "plot_surface plot_trisurf"),
    ('chart.draw_surface(x="east", y="north", z="height", as_wires=True)', "plot_wireframe"),
    ('chart.label_z("Height (m)")', "set_zlabel"),
    ("chart.set_range_z(-10, 20)", "set_zlim set_zlim3d"),
    ("chart.put_ticks_z(-10, 0, 10, 20)", "set_zticks"),
    ("chart.look_from(height=20, around=45)", "view_init"),
]


# matplotlib gallery batches 5-6 (approved by Manish 2026-11-29): jobs that now have a word or an option
_CHART_5_6 = [
    ('chart.draw_flow_arrows(x="east", y="north", part_x=..., part_y=...), or chart.draw_flow_arrows(x="east", '
     'y="north", slope_of="height")', "quiver"),
    ('chart.draw_flow_arrows(x=..., y=..., part_x=..., part_y=..., legend_arrow=1, unit="m/s")', "quiverkey"),
    ('chart.draw_flow_arrows(x=..., y=..., part_x=..., part_y=..., drawn_as="wind barbs")', "barbs"),
    ('chart.draw_flow_arrows(x="east", y="north", slope_of="height", drawn_as="flow lines")',
     "streamplot streamlines"),
    ("chart.draw_cubes_3d(x=..., y=..., z=...), or block.start_chart().draw_cubes_3d()", "voxels voxel"),
    ('chart.draw_triangles_between_points(x="east", y="north")', "triplot Triangulation"),
    ('chart.draw_triangles_between_points(x="east", y="north", colour="zinc")', "tripcolor"),
    ("chart.draw_flow_bands(links_from=..., links_to=..., strength=...)", "Sankey sankey"),
    ('chart.draw_bars(x="class", y="marks", colour="subject", with_table_under=True)',
     "table add_table table_bottom"),
    ('chart.draw_contour_3d(x="east", y="north", z="height")', "contour3D contourf3D"),
    ('chart.draw_contour_3d(x="east", y="north", z="height", filled=False, drawn_as="ribbons")', "extend3d"),
    ('chart.draw_surface(x="east", y="north", z="height")', "trisurf"),
    ('chart.draw_sticks_3d(x="east", y="north", z="zinc")', "stem3d"),
    ("chart.draw_flow_arrows_3d(x=..., y=..., z=..., part_x=..., part_y=..., part_z=...)", "quiver3d"),
    ('chart.draw_polar(angle="subject", distance="marks", colour="class", drawn_as="area"): names in angle= give '
     "one spoke each", "radar spider star_chart"),
    ('chart.draw_heatmap(x="east", y="north", value="height", drawn_as="squares by size")', "hinton"),
    ('chart.draw_heatmap(x="month", y="city", value="rain", in_rings=True)', "bullseye"),
    ('chart.draw_dots(size="marks", colour="class", packed_together=True)', "packed_bubbles"),
    ('chart.draw_surface(x="east", y="north", z="height"), then chart.look_from(from_far_away=True)',
     "proj_type ortho orthographic"),
    ('chart.draw_dots_3d(x="hours", y="height", z="marks"), then chart.use_log_scale_z()', "zscale"),
]
_CHART_3D_5_6 = [
    ('chart.draw_contour_3d(x="east", y="north", z="height")', "contour contourf tricontour tricontourf"),
    ('chart.draw_sticks_3d(x="east", y="north", z="zinc")', "stem"),
    ("chart.draw_cubes_3d(x=..., y=..., z=...)", "voxels"),
    ("chart.draw_flow_arrows_3d(x=..., y=..., z=..., part_x=..., part_y=..., part_z=...)", "quiver quiver3D"),
    ('chart.draw_dots_3d(x="hours", y="height", z="marks"), then chart.use_log_scale_z()', "set_zscale"),
    ("chart.look_from(from_far_away=True)", "set_proj_type"),
    ("chart.draw_error_bars(column_z=...)", "errorbar"),
    ('chart.write_note("top", x=..., y=..., z=...)', "text text3D"),
    ("chart.draw_lines_3d(x=..., y=..., z=..., colour=..., with_band_between=True)", "fill_between"),
]


# Numbers finishing PR (API audit of NumPy, SciPy and SymPy, 2026-11-27): names typed with np., numpy., np.linalg.,
# np.random., rng., np.fft., scipy., stats., optimize., integrate., interpolate., signal., ndimage., spatial.,
# special., sp. or sympy. in front. Inside NumPy, mean is the average of numbers (not of a table column), diff is the
# differences of numbers (not a slope formula), zeros makes a grid (not the zeros of a system) and norm is the length
# of a vector (not the normal distribution). A name a list does not hold falls back to the lists in
# NAMESPACE_FALLBACK below. A job left to the library points to the hand-over (numbers.as_numpy(),
# formula.as_sympy()).
_NUMPY_HAND_OVER = ("numbers.as_numpy() hands the numbers to NumPy (a grid too: grid.as_numpy()), where the NumPy "
                    "call works")
# np.<name>: NumPy's top level
_NUMPY = [
    # families for 100 %, batches 1-2: working days (np.busday_count, busday_offset, is_busday, busdaycalendar)
    ('table.add_column("days", "count_working_days(start, end)"), on a table', "busday_count"),
    ('table.add_column("due", "add_working_days(date, 10)"), on a table', "busday_offset"),
    ('table.add_column_with_part_of_date("working", from_column="date", part="is working day"), on a table',
     "is_busday"),
    # batch 32 (S5, approved by Manish 2026-11-28): holidays are skipping_dates=
    ('sdata.make_run_of_dates("2026-12-01", to="2026-12-31", every="working day", skipping_dates=["2026-12-25", '
     '"2026-12-26"]): Monday to Friday without those dates (count_working_days and add_working_days take '
     "skipping_dates= too)", "busdaycalendar"),
    ("numbers.find_average()", "mean nanmean"),
    # NumPy gaps B2 (2026-12-06): find_average takes weights=, as table.find_average_of
    ("numbers.find_average(), as np.average(x); with weights, numbers.find_average(weights=other) (one weight for "
     'each number), as np.average(x, weights=w) (in a table: table.find_average_of("marks", weights="people"))', "average"),
    ("numbers.find_median()", "median nanmedian"),
    ("numbers.find_total()", "sum nansum"),
    ("numbers.find_smallest()", "min amin nanmin"),
    ("numbers.find_biggest()", "max amax nanmax"),
    ("numbers.find_biggest() - numbers.find_smallest()", "ptp"),
    ('numbers.find_standard_deviation() divides by n - 1, as pandas and R do (NumPy np.std(x, ddof=1); '
     'np.std(x) alone divides by n); empty numbers are left out, as np.nanstd', 'std nanstd'),
    # NumPy gaps step 0 (2026-12-06): the variance has its own word; n - 1 as pandas and R (J4)
    ('numbers.find_summary(show=["variance"]) gives the variance, dividing by n - 1 as pandas and R do (the same as '
     "NumPy np.var(x, ddof=1); empty numbers are left out, as np.nanvar)", "var nanvar"),
    ("numbers.find_percentile(90)", "percentile nanpercentile quantile nanquantile"),
    ("numbers.turn_into_running_total()", "cumsum nancumsum cumulative_sum"),
    ("numbers.take_square_root()", "sqrt"),
    ("numbers.take_absolute_value()", "abs absolute fabs"),
    ("numbers.take_exp()", "exp"),
    ('numbers.take_log() for the natural log, or numbers.take_log(base=10)', "log log10"),
    ("numbers.take_log(base=2)", "log2"),
    ("numbers.raise_to_power(2)", "power pow float_power square"),
    ("numbers.times(3)", "multiply"),
    ("numbers.times(-1)", "negative"),
    ("numbers.divide_by(2)", "divide true_divide"),
    ("numbers.round_to(with_decimals=2)", "round around"),
    ("numbers.round_to(with_decimals=0) rounds to whole numbers", "rint"),
    ("numbers.reverse() for numbers, or block.reverse(over=\"row\") for a block", "flip"),
    ('numbers.remove_duplicate_numbers() keeps the first of each number in its place; numbers.sort() after it '
     "gives np.unique's order", 'unique unique_values'),
    ('numbers.count_each()', 'unique_counts'),
    ('numbers.count_each() counts the numbers that are there, the most common first; np.bincount also gives a 0 '
     'for each whole number that is missing', 'bincount'),
    ("numbers.count()", "size"),
    ("numbers.turn_into_yes_or_no(is_empty=True)", "isnan"),
    ("numbers.fill_empty_numbers(with_value=0)", "nan_to_num"),
    ('numbers.replace_each_number_that(is_above=100, with_value=100), then '
     'numbers.replace_each_number_that(is_below=0, with_value=0): the upper limit, then the lower one', 'clip'),
    # NumPy gaps B2 (J5): is_below= and with_value= take other numbers too, one for each
    ("numbers.replace_each_number_that(is_below=other, with_value=other) keeps the bigger of each pair (NumPy "
     "np.maximum(numbers, other)); with one number, is_below=0, with_value=0 keeps every number at 0 or above",
     "maximum fmax"),
    ("numbers.replace_each_number_that(is_above=other, with_value=other) keeps the smaller of each pair (NumPy "
     "np.minimum(numbers, other)); with one number, is_above=100, with_value=100 keeps every number at 100 or below",
     "minimum fmin"),
    ('numbers.replace_each_number_that(is_above=100, with_value=100), or numbers.replace_numbers_where(yes_no, '
     'with_value=0) with a yes or no list', "where"),
    ("numbers.turn_into_yes_or_no(is_one_of=[1, 2])", "isin"),
    ("numbers.turn_into_yes_or_no(is_at_least=20)", "greater_equal"),
    ("numbers.turn_into_yes_or_no(is_at_most=20)", "less_equal"),
    ("numbers.turn_into_yes_or_no(is_equal_to=20)", "equal"),
    ("numbers.turn_into_yes_or_no(is_not_equal_to=20)", "not_equal"),
    (_NUMPY_HAND_OVER + ": np.logical_xor(first_yes_no.as_numpy(), second_yes_no.as_numpy())", "logical_xor"),
    ("grid.swap_rows_and_columns()", "transpose matrix_transpose"),
    ("grid.get_all_numbers()", "ravel"),
    ("grid.get_numbers_from_each_row_at(columns=[1, 0, 2])", "take_along_axis"),
    ("numbers.turn_into_running_area(time_step=1), whose last number is the whole area", "trapezoid trapz"),
    ('table.find_correlation_between("hours", "marks", "height", show="covariance") on the columns of a table',
     "cov"),
    ('numbers.find_correlation_with(other_numbers), or table.find_correlation_between("hours", "marks") on the '
     "columns of a table", "corrcoef"),
    ('numbers.save("numbers.csv")', "savetxt tofile"),
    ('sdata.number_list("readings.txt")', "fromfile"),
    # NumPy gaps B3 (2026-12-06): NumPy's own files
    ('numbers.save("readings.npy") writes NumPy\'s own file (np.save); grid.save and block.save too; '
     'numbers.save("numbers.csv") writes a table file', "save"),
    ('block.save("plate.npz") writes a compressed NumPy file of one array (np.savez_compressed, read back with '
     'sdata.number_block("plate.npz", values="values"))', "savez savez_compressed"),
    ('sdata.number_list("readings.npy") reads a NumPy file of one list (np.load, never Python objects); '
     'sdata.number_grid("grid.npy") a grid, sdata.number_block("plate.npz", values="a") one array of a .npz file',
     "load"),
    ("sdata.number_block(tensor) takes a PyTorch, JAX or CuPy tensor in the computer's memory (NumPy np.from_dlpack, "
     "then a copy)", "from_dlpack"),
    # NumPy gaps step 0 (2026-12-06): np.fromstring reads numbers written in a text, not a file
    ('sdata.number_list([float(x) for x in "3 5 2 8".split()]) for numbers written in a text (NumPy '
     'np.fromstring("3 5 2 8", sep=" ")); numbers in a file: sdata.number_list("readings.txt")', "fromstring"),
    (_NUMPY_HAND_OVER + ': sdata.number_list(np.fromregex("log.txt", r"value=([0-9.]+)", [("v", float)])["v"]) '
     "pulls numbers out of a text file with a pattern", "fromregex"),
    # NumPy gaps step 0: np.choose picks, position by position, from one of several lists (not combinations)
    ("sdata.number_grid([first, second, third]).swap_rows_and_columns().get_numbers_from_each_row_at(columns=picks) "
     "picks, for each position, the number from the list that picks names (NumPy np.choose(picks, [first, second, "
     "third]))", "choose"),
    # NumPy gaps step 0: np.roots gives every root of a polynomial's numbers
    ('sdata.polynomial("from numbers", numbers=[1, 0, -2]).find_roots() gives every root of the polynomial with '
     "these numbers, highest power first (as NumPy np.roots([1, 0, -2]))", "roots"),
    # families for 100 %, batches 10-13 (approved by Manish 2026-11-28, plan section 2.4): lists and grids
    ("numbers.turn_into_changes() (rows_back=12 for a lag, how_many_times=2 for the changes of the changes)",
     "diff ediff1d"),
    ("numbers.turn_into_slopes(time_step=1)", "gradient"),
    ('numbers.count_in_bins(edges=[0, 10, 20, 50]), or numbers.count_in_bins(edges="sturges") for the edges by a rule',
     "histogram histogram_bin_edges"),
    # NumPy gaps B2: several other lists give a block of counts
    ("numbers.count_in_bins(edges=5, together_with=[second, third], other_edges=[5, 5]) counts the sets in a block of "
     "bins, one direction for each list (NumPy np.histogramdd)", "histogramdd"),
    # NumPy gaps B1: count_in_bins(together_with=) is np.histogram2d
    ("numbers.count_in_bins(edges=5, together_with=other_numbers) counts the pairs in a grid of bins (NumPy "
     "np.histogram2d)", "histogram2d"),
    ("numbers.find_bin_of_each(edges=[0, 10, 20, 50])", "digitize"),
    ('numbers.find_bin_of_each(edges=sorted_numbers, bins_include="right edge"): NumPy searchsorted(a, v) is the bin '
     "of each v among the edges a", "searchsorted"),
    ("numbers.find_product()", "prod nanprod"),
    ('numbers.turn_into_running_total(show="product")', "cumprod nancumprod cumulative_prod"),
    ("numbers.find_dot_product_with(other_numbers)", "dot vdot inner vecdot"),
    ("grid.multiply_as_matrix_by(other_grid) (other numbers: NumPy matvec; other_first=True: vecmat; a list of "
     "grids: multi_dot)", "matmul matvec vecmat"),
    # NumPy gaps B4 (2026-12-06): blocks multiply and total over named directions
    ('block.find_dot_product_with(other_block, over=["row", "column"]) multiplies where the directions match by name '
     "and totals over those named (NumPy np.tensordot; without over=, every direction both have)", "tensordot"),
    ("numbers.find_cross_product_with(other_numbers)", "cross"),
    (_NUMPY_HAND_OVER + ": np.einsum_path(...) plans the order of an einsum (block.find_dot_product_with runs one)",
     "einsum_path"),
    # NumPy gaps B4: einsum by direction names
    ('block.find_dot_product_with(other_block, over="depth") multiplies where the directions match by name and totals '
     'over "depth" (NumPy np.einsum, one letter for each direction name; the sentence shows the letters); '
     "grid.multiply_as_matrix_by(other_grid) is matmul, numbers.make_pair_table_with(other, by_multiplying=True) the "
     'outer product, grid.get_part("diagonal") the diagonal', "einsum"),
    ('grid.get_part("diagonal").find_total()', "trace"),
    ('grid.get_part("diagonal")', "diagonal diag"),
    ('sdata.number_grid([1, 2, 3], kind="diagonal")', "diagflat"),
    ('grid.get_part("upper triangle")', "triu"),
    ('grid.get_part("lower triangle")', "tril"),
    ('grid.get_part("upper triangle", as_list=True)', "triu_indices triu_indices_from mask_indices"),
    ('grid.get_part("lower triangle", as_list=True)', "tril_indices tril_indices_from"),
    ('grid.replace_part("diagonal", with_value=1)', "fill_diagonal diag_indices diag_indices_from"),
    ('sdata.number_grid(kind="identity", size=3)', "eye identity"),
    ('sdata.number_grid(kind="ones below diagonal", rows=3)', "tri"),
    ('sdata.number_grid([1, 2, 3], kind="vandermonde")', "vander"),
    ('sdata.number_grid(kind="blocks", of=[[first, second], [third, fourth]])', "block bmat"),
    ('numbers.sort(show="positions")', "argsort"),
    ("numbers.sort(then_by=other_numbers)", "lexsort"),
    ("numbers.sort(): NumPy partition puts only some numbers in their place, a faster part of a sort; "
     'numbers.sort(show="positions") gives the positions', "partition argpartition"),
    ("sdata.make_coordinate_grids(x=[0, 1, 2], y=[10, 20]) gives the x grid and the y grid", "meshgrid mgrid ogrid"),
    ("sdata.make_coordinate_grids(rows=2, columns=3) gives the row and column numbers (from 0)", "indices"),
    ('sdata.polynomial("from numbers", numbers=[1, 0, -2]), then formula.find_value_at(x=numbers)', "polyval poly1d"),
    ('sdata.polynomial("from numbers", numbers=[1, 0, -2]), then formula.find_slope_formula()', "polyder"),
    ('sdata.polynomial("from numbers", numbers=[1, 0, -2]), then formula.find_area_formula()', "polyint"),
    ('sdata.polynomial("from roots", roots=[1, 2, 3])', "poly"),
    ('sdata.formula(f"({first}) + ({second})") for two formulas (minus for polysub, times for polymul)',
     "polyadd polysub polymul"),
    ("formula.as_sympy() hands the formula to SymPy, where sp.div(first, second) divides one polynomial by another",
     "polydiv"),
    ("grid.find_positions_where(is_above=30)", "argwhere nonzero"),
    ("numbers.find_positions_where(is_above=30), or grid.find_positions_where(is_above=30, show=\"position in list\")",
     "flatnonzero"),
    # NumPy gaps step 0: these turn given positions into one another (find_positions_where finds positions)
    (_NUMPY_HAND_OVER + ": np.unravel_index(position, grid.shape) turns a position in the list into (row, column)",
     "unravel_index"),
    (_NUMPY_HAND_OVER + ": np.ravel_multi_index((rows, columns), grid.shape) turns (row, column) pairs into "
     'positions in the list (grid.find_positions_where(is_above=30, show="position in list") gives those directly)',
     "ravel_multi_index"),
    ("grid.keep_rows_by_position(0, to=1).keep_columns_by_position(1, to=2) for a block of rows and columns, or "
     "grid.get_numbers_at_pairs(rows=[0, 1], columns=[2, 2])", "ix_"),
    ("grid.add_border(width=2, with_value=0)", "pad"),
    ("numbers.replace_numbers_where(at_positions=[0, 2], with_value=0)", "put put_along_axis"),
    ("numbers.replace_numbers_where(yes_no, with_value=other_numbers): each from its own place",
     "copyto putmask place"),
    ("numbers.replace_numbers_where(rules=[(cold, -1), (warm, 1)])", "select piecewise"),
    ("numbers.keep_numbers_also_in(other_numbers)", "intersect1d"),
    ("numbers.remove_numbers_also_in(other_numbers)", "setdiff1d"),
    ("numbers.keep_numbers_in_only_one(other_numbers)", "setxor1d"),
    ("numbers.join_numbers_with(other_numbers)", "union1d"),
    ('numbers.remove_duplicate_numbers(show="positions")', "unique_all"),
    ('numbers.remove_duplicate_numbers(show="which number")', "unique_inverse"),
    ('sdata.number_list(1, to=1000, how_many=4, spacing="log") (NumPy logspace(0, 3, 4) gives the same from the powers '
     "of 10)", "geomspace logspace"),
    ('sdata.number_grid(from_formula="row * column", rows=3, columns=4)', "fromfunction"),
    ('numbers.change_angles_to("radians", remove_jumps=True)', "unwrap"),
    ('sdata.make_window_shape("bartlett", how_many=64)', "bartlett"),
    ('sdata.make_window_shape(("kaiser", 5), how_many=64)', "kaiser"),
    ("sdata.number_list([3, 5, 2]) for a list, sdata.number_grid([[1, 2], [3, 4]]) for a grid (a copy of numbers: "
     "sdata.number_list(numbers))", "asarray asanyarray asmatrix copy fromiter frombuffer"),
    # NumPy gaps B2: the check of asarray_chkfinite
    ('numbers.check_if_all_numbers(is_="finite") says whether every number is finite (none empty or infinite), the '
     "check NumPy asarray_chkfinite makes", "asarray_chkfinite"),
    # NumPy gaps B6 (2026-12-06): kinds of numbers
    ("numbers.turn_into_whole_numbers() (NumPy astype(int), that is astype(np.int64)) or "
     "numbers.turn_into_decimal_numbers() (astype("
     'np.float64)); numbers.turn_into_yes_or_no(is_above=0) for yes or no; numbers.find_kind_of_numbers() says the kind',
     "astype"),
    ("numbers.turn_into_whole_numbers() makes 64-bit whole numbers (NumPy int64, simplydata's whole numbers); round "
     "first: numbers.round_to().turn_into_whole_numbers()", "int64 intp longlong"),
    ("numbers.turn_into_decimal_numbers() makes 64-bit decimal numbers (NumPy float64, simplydata's decimal numbers)",
     "float64 double"),
    ('numbers.find_kind_of_numbers(show="biggest and smallest") gives the smallest and biggest number of their kind '
     "(NumPy np.iinfo for whole numbers, np.finfo for decimal numbers)", "finfo iinfo"),
    ('numbers.find_kind_of_numbers(show="biggest and smallest") gives step_at_one, the step from 1 to the next '
     "decimal number (NumPy np.finfo eps), and digits_it_keeps (finfo precision)", "machine_epsilon"),
    # NumPy gaps B1 (2026-12-06): pointers to words that do the job
    ("numbers.find_positions_where(is_not_equal_to=0) gives inside, the positions of the numbers that are not 0; then "
     "numbers.keep_numbers_by_position(inside[0], to=inside[-1]) removes the zeros at both ends (NumPy np.trim_zeros)",
     "trim_zeros"),
    ("sdata.table(record_array): each field of a NumPy record array becomes a column", "recarray record"),
    ("numbers.turn_into_yes_or_no(is_above=20) gives yes or no values (NumPy bool); Python's True and False are "
     "yes and no", "bool bool_ True_ False_"),
    ('block.change_shape_to(4, 2, fill="repeat") gives a new shape of any size, repeating the numbers (NumPy '
     "np.resize); fill=0 fills with 0 instead (ndarray.resize)", "resize"),
    ("block.find_shape() says the shape in words; numbers.shape, grid.shape or block.shape gives NumPy's shape (a "
     "tuple)",
     "shape"),
    # numpy.polynomial (np.polynomial.Legendre ...): the same polynomials as sdata.polynomial
    ('sdata.polynomial("legendre", degree=3)', "Legendre legval legfromroots"),
    ('sdata.polynomial("chebyshev", degree=3)', "Chebyshev chebval chebfromroots"),
    ('sdata.polynomial("hermite", degree=3)', "Hermite hermval hermfromroots"),
    ('sdata.polynomial("probabilists hermite", degree=3)', "HermiteE hermeval hermefromroots"),
    ('sdata.polynomial("laguerre", degree=3)', "Laguerre lagval lagfromroots"),
    ('sdata.polynomial("from numbers", numbers=[1, 0, -2])', "Polynomial"),
    ('sdata.polynomial("from roots", roots=[1, 2, 3])', "polyfromroots"),
]  # sign, arcsin ... gcd, lcm: the maths family below (families for 100 %, batches 7-9)

# linalg.<name>: np.linalg and scipy.linalg
_GRID = "sdata.number_grid([[4, 2, 1], [2, 3, 0.5], [1, 0.5, 2]])"
_LINALG = [
    (f"grid.solve_for([1, 2, 3]), on a grid made with {_GRID}",
     "solve solve_triangular solve_banded solveh_banded solve_toeplitz solve_circulant lu_solve cho_solve "
     "mldivide"),
    # NumPy gaps step 0: solve_for is 2-D; an n-D block is left to NumPy
    (_NUMPY_HAND_OVER + ": np.linalg.tensorsolve(block.as_numpy(), b) solves with a block of more than two "
     "directions (a grid: grid.solve_for([1, 2, 3]))", "tensorsolve"),
    ("grid.solve_for([6, 5, 7, 10]), on a grid that is not square (least squares)", "lstsq"),
    ('grid.break_down(test_method="svd")', "svd svdvals diagsvd"),
    ('grid.break_down(test_method="qr")', "qr"),
    ('grid.break_down(test_method="lu")', "lu lu_factor"),
    ('grid.break_down(test_method="cholesky")', "cholesky cho_factor"),
    ('grid.break_down(test_method="schur")', "schur rsf2csf"),
    ('grid.break_down(test_method="polar")', "polar"),
    ('grid.break_down(test_method="ldl")', "ldl"),
    ('grid.break_down(test_method="hessenberg")', "hessenberg"),
    (f'grid.break_down(test_method="qz", together_with={_GRID})', "qz ordqz"),
    ("grid.find_determinant()", "det"),
    ("grid.take_inverse()", "inv"),
    ("grid.find_eigenvalues()", "eigvals eigvalsh"),
    # NumPy gaps step 0: eig and eigh give the eigenvectors too
    ('grid.find_eigenvalues() for the eigenvalues; grid.break_down(test_method="diagonal form") for the '
     "eigenvectors (P, as columns) and the eigenvalues (D)", "eig eigh"),
    ("grid.find_null_space()", "null_space"),
    ("grid.take_matrix_exp()", "expm"),
    # families for 100 %, batches 11-12 (approved by Manish 2026-11-28, plan section 2.4)
    ("numbers.find_size() for numbers, grid.find_size() for a grid", "norm"),
    ("numbers.find_size()", "vector_norm"),
    ("grid.find_size()", "matrix_norm"),
    ("grid.find_rank()", "matrix_rank"),
    ("grid.find_condition_number()", "cond"),
    ("grid.take_inverse(closest_possible=True)", "pinv pinvh"),
    ("grid.find_determinant(as_log=True)", "slogdet"),
    ("grid.multiply_as_matrix_by([second_grid, third_grid])", "multi_dot"),
    ("grid.multiply_as_matrix_by(other_grid)", "matmul"),
    ('block.find_dot_product_with(other_block, over=["row", "column"]) totals over the named directions (NumPy '
     "linalg.tensordot; without over=, every direction both blocks have)", "tensordot"),
    ("numbers.find_dot_product_with(other_numbers)", "vecdot"),
    ("numbers.find_cross_product_with(other_numbers)", "cross"),
    ('grid.get_part("diagonal")', "diagonal"),
    ('grid.get_part("diagonal").find_total()', "trace"),
    ("grid.find_column_space()", "orth"),
    ('sdata.number_grid(kind="toeplitz", first_column=[1, 2, 3])', "toeplitz"),
    ('sdata.number_grid(kind="hankel", first_column=[1, 2, 3], last_row=[3, 4, 5])', "hankel"),
    ('sdata.number_grid(kind="circulant", first_column=[1, 2, 3])', "circulant"),
    ('sdata.number_grid([1, -6, 11, -6], kind="companion")', "companion"),
    ('sdata.number_grid([1, -6, 11, -6], kind="fiedler companion")', "fiedler_companion"),
    ('sdata.number_grid([1, 4, 6], kind="fiedler")', "fiedler"),
    ('sdata.number_grid([1, 2], kind="convolution", size=3)', "convolution_matrix"),
    ('sdata.number_grid(kind="hadamard", size=4)', "hadamard"),
    ('sdata.number_grid(kind="hilbert", size=3)', "hilbert"),
    ('sdata.number_grid(kind="inverse hilbert", size=3)', "invhilbert"),
    ('sdata.number_grid(kind="pascal", size=3) ("lower pascal", "upper pascal" for the triangles)', "pascal"),
    ('sdata.number_grid(kind="inverse pascal", size=3)', "invpascal"),
    ('sdata.number_grid(kind="leslie", first_row=[0.1, 2, 1], survival=[0.2, 0.8])', "leslie"),
    ('sdata.number_grid(kind="helmert", size=4)', "helmert"),
    ('sdata.number_grid(kind="block diagonal", of=[first, second])', "block_diag"),
    ('sdata.number_grid(kind="toeplitz", first_column=[1, 2, 3]).multiply_as_matrix_by(other_numbers)',
     "matmul_toeplitz"),
    ("numbers.take_fourier_transform(show=\"all\"): the Fourier transform without the grid of complex numbers (NumPy "
     "and SciPy dft makes that grid)", "dft"),
    (_NUMPY_HAND_OVER + ": np.linalg.tensorinv(grid.as_numpy(), ind=1)", "tensorinv"),
]

# families for 100 %, batch 19 (approved by Manish 2026-11-28, plan section 2.8, G7): the names of scipy.linalg
_LINALG += [
    ('grid.take_matrix_function("log")', "logm"),
    ('grid.take_matrix_function("square root")', "sqrtm"),
    ('grid.take_matrix_function("cos")', "cosm"),
    ('grid.take_matrix_function("sin")', "sinm"),
    ('grid.take_matrix_function("tan")', "tanm"),
    ('grid.take_matrix_function("cosh")', "coshm"),
    ('grid.take_matrix_function("sinh")', "sinhm"),
    ('grid.take_matrix_function("tanh")', "tanhm"),
    ('grid.take_matrix_function("sign")', "signm"),
    ('grid.take_matrix_function("power", power=0.5) (a whole power uses NumPy matrix_power)',
     "fractional_matrix_power matrix_power"),
    ('grid.take_matrix_function("1 / (1 + x)"): any formula of x', "funm"),
    ('grid.check_if_grid_is("symmetric")', "issymmetric"),
    ('grid.check_if_grid_is("hermitian")', "ishermitian"),
    ('grid.check_if_grid_is("banded"), which prints how many diagonals below and above hold numbers', "bandwidth"),
    ("grid.find_best_rotation_to(other_grid)", "orthogonal_procrustes"),
    ("grid.find_angles_to(other_grid)", "subspace_angles"),
    ('sdata.solve_matrix_equation("lyapunov", a=grid, q=other_grid)', "solve_lyapunov solve_continuous_lyapunov"),
    ('sdata.solve_matrix_equation("discrete lyapunov", a=grid, q=other_grid)', "solve_discrete_lyapunov"),
    ('sdata.solve_matrix_equation("sylvester", a=grid, b=other_grid, q=third_grid)', "solve_sylvester"),
    ('sdata.solve_matrix_equation("riccati", a=grid, b=other_grid, q=third_grid, r=fourth_grid)',
     "solve_continuous_are"),
    ('sdata.solve_matrix_equation("discrete riccati", a=grid, b=other_grid, q=third_grid, r=fourth_grid)',
     "solve_discrete_are"),
    ('grid.solve_for([1, 2, 3], structure="banded"), on a symmetric banded grid (Cholesky on the band)',
     "cho_solve_banded cholesky_banded"),
    ('grid.find_eigenvalues(structure="banded")', "eig_banded eigvals_banded"),
    ('grid.find_eigenvalues(structure="tridiagonal")', "eigh_tridiagonal eigvalsh_tridiagonal"),
    ('grid.break_down(test_method="rq")', "rq"),
    ('grid.break_down(test_method="cs"), on a grid with columns of length 1 at right angles, such as '
     "sdata.number_grid([[0, 1], [1, 0]])", "cossin"),
    ('grid.break_down(test_method="real eigen blocks")', "cdf2rdf"),
    ("grid.make_pair_table_with(other_grid, as_blocks=True, column_by_column=True)", "khatri_rao"),
    # not user jobs (d): steps inside the solvers, updates of a decomposition and a random sketch
    (_NUMPY_HAND_OVER + ": scipy.linalg.expm_frechet(grid.as_numpy(), other.as_numpy()); grid.take_matrix_exp() "
     "gives the matrix exponential itself", "expm_cond expm_frechet"),
    (_NUMPY_HAND_OVER + ': scipy.linalg.qr_update on the parts of grid.break_down(test_method="qr"); a new '
     "break_down gives the same parts", "qr_delete qr_insert qr_update qr_multiply"),
    (_NUMPY_HAND_OVER + ": scipy.linalg.matrix_balance(grid.as_numpy()); SciPy balances the grid inside "
     "find_eigenvalues already", "matrix_balance"),
    (_NUMPY_HAND_OVER + ": scipy.linalg.clarkson_woodruff_transform(grid.as_numpy(), 100), a random sketch of a "
     "tall grid", "clarkson_woodruff_transform"),
]

# random.<name>: np.random, a NumPy Generator (rng = np.random.default_rng()) and Python's random
_RANDOM = [
    ("sdata.make_random_numbers(how_many=100, average=50, standard_deviation=10, with_seed=1)",
     "normal standard_normal randn gauss normalvariate"),
    ("sdata.make_random_numbers(how_many=100, between=[0, 1], with_seed=1)", "uniform random rand random_sample"),
    ("sdata.make_random_numbers(how_many=10, between=[1, 6], whole_numbers=True, with_seed=1)",
     "integers randint random_integers randrange"),
    ("sdata.make_random_numbers(how_many=10, with_seed=1): with_seed= makes the same numbers each time",
     "seed default_rng Generator RandomState SeedSequence"),
    ("numbers.make_random_picks(how_many=40, with_seed=1)", "choice choices"),
    ('numbers.make_random_picks(how_many=numbers.count(), putting_back=False, with_seed=1) puts every number in '
     'a random order', 'permutation shuffle permuted'),
    ("numbers.keep_random_numbers(5, with_seed=1) keeps 5 numbers at random, each once", "sample"),
    ('sdata.distribution("binomial", tries=10, chance=0.3).make_random_numbers(how_many=100)', "binomial"),
    ('sdata.distribution("poisson", average=3).make_random_numbers(how_many=100)', "poisson"),
    ('sdata.distribution("gamma", shape=2).make_random_numbers(how_many=100)',
     "gamma standard_gamma gammavariate"),
    ('sdata.distribution("beta", shape1=2, shape2=5).make_random_numbers(how_many=100)', "beta betavariate"),
    ('sdata.distribution("exponential", rate=2).make_random_numbers(how_many=100)',
     "exponential standard_exponential expovariate"),
    ('sdata.distribution("lognormal", log_average=0, log_standard_deviation=1).make_random_numbers(how_many=100)',
     "lognormal lognormvariate"),
    ('sdata.distribution("chi-square", degrees_of_freedom=3).make_random_numbers(how_many=100)', "chisquare"),
    ('sdata.distribution("F", degrees_of_freedom_1=3, degrees_of_freedom_2=20).make_random_numbers(how_many=100)',
     "f"),
    ('sdata.distribution("t", degrees_of_freedom=5).make_random_numbers(how_many=100)', "standard_t"),
    ('sdata.distribution("weibull", shape=1.5).make_random_numbers(how_many=100)', "weibull weibullvariate"),
    ('sdata.distribution("gumbel", location=0, scale=1).make_random_numbers(how_many=100)', "gumbel"),
    ('sdata.distribution("laplace", location=0, scale=1).make_random_numbers(how_many=100)', "laplace"),
    ('sdata.distribution("logistic", location=0, scale=1).make_random_numbers(how_many=100)', "logistic"),
    ('sdata.distribution("cauchy", location=0, scale=1).make_random_numbers(how_many=100)', "standard_cauchy"),
    ('sdata.distribution("pareto", shape=3).make_random_numbers(how_many=100) (NumPy\'s pareto gives these numbers '
     "minus 1, the Lomax distribution)", "pareto paretovariate"),
    ('sdata.distribution("triangular", lowest=0, highest=10, peak=3).make_random_numbers(how_many=100)',
     "triangular"),
    ('sdata.distribution("von mises", average=0, concentration=2).make_random_numbers(how_many=100)',
     "vonmises vonmisesvariate"),
    ('sdata.distribution("inverse gaussian", average=1, shape=2).make_random_numbers(how_many=100)', "wald"),
    ('sdata.distribution("geometric", chance=0.2).make_random_numbers(how_many=100)', "geometric"),
    ('sdata.distribution("hypergeometric", marked=10, unmarked=40, drawn=5).make_random_numbers(how_many=100)',
     "hypergeometric"),
    # families for 100 %, batches 5-6: the joint distributions of a NumPy Generator (G4)
    ('sdata.distribution("dirichlet", concentrations=[2, 3, 5]).make_random_numbers(how_many=100)', "dirichlet"),
    ('sdata.distribution("multinomial", tries=10, chances=[0.2, 0.3, 0.5]).make_random_numbers(how_many=100)',
     "multinomial"),
    ('sdata.distribution("multivariate normal", averages=[0, 0], covariance=[[1, 0.5], [0.5, 2]])'
     ".make_random_numbers(how_many=100)", "multivariate_normal"),
    ('sdata.distribution("multivariate hypergeometric", counts=[5, 3, 2], drawn=4).make_random_numbers(how_many=100)',
     "multivariate_hypergeometric"),
    ('sdata.distribution("negative binomial", size=3, chance=0.4).make_random_numbers(how_many=100)',
     "negative_binomial"),
]

# fft.<name>: np.fft and scipy.fft
_FFT = [
    ("numbers.take_fourier_transform(time_step=0.01)", "fft rfft dft fftfreq rfftfreq"),
    ("sdata.find_inverse_fourier_transform(table), on the table take_fourier_transform gives", "ifft irfft"),
    ("numbers.take_fourier_transform(with_zero_in_middle=True)", "fftshift ifftshift"),
    ("numbers.take_cosine_transform()", "dct"),
    ('numbers.take_cosine_transform(kind="sine")', "dst"),
    # families for 100 %, batch 11 (approved by Manish 2026-11-28, plan section 2.4)
    ('grid.take_fourier_transform(over="rows and columns") (show="all" for fft2; one direction: over="rows")',
     "fft2 rfft2 fftn rfftn"),
    ("sdata.find_inverse_fourier_transform(table), on the table grid.take_fourier_transform gives",
     "ifft2 irfft2 ifftn irfftn"),
    # NumPy gaps step 0: the Hermitian transforms are left to NumPy with the exact call
    (_NUMPY_HAND_OVER + ": np.fft.hfft(half_spectrum) gives the real signal of a signal given by its half spectrum, "
     "np.fft.ihfft(numbers.as_numpy()) the half spectrum (numbers.take_fourier_transform() and "
     "sdata.find_inverse_fourier_transform cover the usual uses)", "hfft ihfft hfft2 hfftn ihfft2 ihfftn"),
    ('numbers.take_cosine_transform(inverse=True) (kind="sine" for idst)', "idct idst"),
    ("grid.take_cosine_transform() (kind=\"sine\" for dstn, inverse=True for idctn and idstn)",
     "dctn dstn idctn idstn"),
    ('numbers.take_cosine_transform(kind="hankel", log_step=0.1, order=0) (inverse=True for ifht; SciPy fhtoffset '
     "gives a good offset for it)", "fht ifht fhtoffset"),
]

# stats.<name>: scipy.stats (the distributions; its tests fall back to the sdata and table words)
_STATS = [
    ('table.find_summary_of("marks", show=["skewness", "kurtosis"]): corrected for small samples, as pandas '
     '(SciPy skew(x, bias=False) and kurtosis(x, bias=False))', 'skew kurtosis'),
    ('sdata.distribution("normal", average=50, standard_deviation=10)', "norm"),
    ('sdata.distribution("lognormal", log_average=0, log_standard_deviation=1)', "lognorm"),
    ('sdata.distribution("exponential", rate=2)', "expon"),
    ('sdata.distribution("gamma", shape=2, rate=1)', "gamma"),
    ('sdata.distribution("beta", shape1=2, shape2=5)', "beta"),
    ('sdata.distribution("uniform", lowest=0, highest=1)', "uniform"),
    ('sdata.distribution("t", degrees_of_freedom=5)', "t"),
    ('sdata.distribution("chi-square", degrees_of_freedom=3)', "chi2"),
    ('sdata.distribution("F", degrees_of_freedom_1=3, degrees_of_freedom_2=20)', "f"),
    ('sdata.distribution("weibull", shape=1.5)', "weibull_min"),
    ('sdata.distribution("cauchy", location=0, scale=1)', "cauchy"),
    ('sdata.distribution("logistic", location=0, scale=1)', "logistic"),
    ('sdata.distribution("laplace", location=0, scale=1)', "laplace"),
    ('sdata.distribution("gumbel", location=0, scale=1)', "gumbel_r"),
    ('sdata.distribution("pareto", shape=3)', "pareto"),
    ('sdata.distribution("gev", location=0, scale=1, shape=0.1)', "genextreme"),
    ('sdata.distribution("generalised pareto", scale=1, shape=0.1)', "genpareto"),
    ('sdata.distribution("triangular", lowest=0, highest=10, peak=3)', "triang"),
    ('sdata.distribution("half-normal", standard_deviation=1)', "halfnorm"),
    ('sdata.distribution("inverse gaussian", average=1, shape=2)', "invgauss"),
    ('sdata.distribution("von mises", average=0, concentration=2)', "vonmises"),
    ('sdata.distribution("binomial", tries=10, chance=0.3)', "binom"),
    ('sdata.distribution("bernoulli", chance=0.3)', "bernoulli"),
    ('sdata.distribution("poisson", average=3)', "poisson"),
    ('sdata.distribution("negative binomial", size=3, chance=0.4)', "nbinom"),
    ('sdata.distribution("geometric", chance=0.2)', "geom"),
    ('sdata.distribution("hypergeometric", marked=10, unmarked=40, drawn=5)', "hypergeom"),
    ('sdata.distribution("whole number uniform", lowest=1, highest=6)', "randint"),
    ('sdata.distribution("normal", average=50, standard_deviation=10).find_middle_range(95)', "interval"),
    ('table.compare_survival(time="days", event="died", for_each_group_in="treatment")', "logrank"),
    ('table.add_adjusted_p_value_column("p_adjusted", test_method="benjamini-hochberg")', "false_discovery_control"),
    ('numbers.turn_into_ranks(biggest_first=False, when_tied="share the average place") for numbers, or '
     'table.add_rank_column("rank", from_column="marks", biggest_first=False, when_tied="share the average '
     'place") for a column (simplydata leaves empty values without a place)', 'rankdata'),
    ('table.compare_shape_to("marks", "normal"), on one subject (one row per child)', "kstest ks_1samp"),
    ('chart.draw_cumulative_share(x="marks")', "ecdf"),
    # families for 100 %, batches 3-4 (approved by Manish 2026-11-28): the scipy.stats tests and summaries of plan
    # section 2.2, each to the word and the option value that runs it
    ('table.compare_averages_of("marks", for_each_group_in="class", test_method="alexander-govern"), on one subject',
     "alexandergovern"),
    ('table.compare_averages_of("days", for_each_group_in="treatment", test_method="brunner-munzel"), on two groups',
     "brunnermunzel"),
    ('table.compare_averages_of("days", for_each_group_in="treatment", test_method="wilcoxon rank sum")',
     "ranksums"),
    ('table.compare_averages_of("days", for_each_group_in="treatment", test_method="baumgartner-weiss-schindler")',
     "bws_test"),
    ('table.compare_averages_of("marks", for_each_group_in="class", test_method="median") (Mood\'s median test)',
     "median_test"),
    ('table.compare_averages_of("days", for_each_group_in="treatment", test_method="mann-whitney"), which allows '
     "for ties itself", "tiecorrect"),
    ('table.compare_average_to("marks", value=60), on one subject', "ttest_1samp"),
    ('table.compare_each_pair_of("marks", for_each_group_in="class", test_method="tukey")', "tukey_hsd"),
    ('table.compare_spreads_of("marks", for_each_group_in="class", test_method="levene"), on one subject', "levene"),
    ('table.compare_spreads_of("marks", for_each_group_in="class", test_method="bartlett")', "bartlett"),
    ('table.compare_spreads_of("marks", for_each_group_in="class", test_method="fligner")', "fligner"),
    ('table.compare_spreads_of("days", for_each_group_in="treatment", test_method="ansari")', "ansari"),
    ('table.compare_spreads_of("days", for_each_group_in="treatment", test_method="mood")', "mood"),
    ('table.compare_spreads_of("marks", for_each_group_in="class", test_method="o\'brien")', "obrientransform"),
    ('table.compare_shapes_of("days", for_each_group_in="treatment", test_method="cramer-von mises")',
     "cramervonmises_2samp"),
    ('table.compare_shapes_of("days", for_each_group_in="treatment", test_method="epps-singleton")',
     "epps_singleton_2samp"),
    ('table.compare_shape_to("marks", sdata.distribution("normal", average=60, standard_deviation=15), '
     'test_method="cramer-von-mises")', "cramervonmises"),
    ('table.compare_shape_to("days", "gamma"), Anderson-Darling with a fitted distribution', "goodness_of_fit"),
    ('table.compare_shape_to("marks", "normal", test_method="skewness")', "skewtest"),
    ('table.compare_shape_to("marks", "normal", test_method="kurtosis")', "kurtosistest"),
    ('table.compare_counts_of("died", for_each_group_in="treatment", test_method="barnard"), on a 2 x 2 table',
     "barnard_exact"),
    ('table.compare_counts_of("died", for_each_group_in="treatment", test_method="boschloo"), on a 2 x 2 table',
     "boschloo_exact"),
    ('table.compare_counts_to("breakfast", expected={"yes": 0.6, "no": 0.4})', "chisquare"),
    ('table.compare_counts_to("breakfast", expected={"yes": 0.6, "no": 0.4}, test_method="g") (also "freeman-tukey", '
     '"neyman", "modified g", "cressie-read")', "power_divergence"),
    ('table.compare_percent_to("breakfast", value="yes", percent=50)', "binomtest"),
    ('table.find_median_of("marks", interval=95), or table.find_percentile_of("marks", 90, interval=95): the exact '
     "interval from the order of the values", "quantile_test"),
    ('table.compare_rates("infections", time="patient_days", for_each_group_in="ward", test_method="e-test")',
     "poisson_means_test"),
    ('table.compare_averages_of("days", for_each_group_in="treatment", p_value_by="shuffling"), and p_value_by= on '
     "the other tests", "permutation_test monte_carlo_test PermutationMethod MonteCarloMethod"),
    ('table.find_interval_of("marks", "median", test_method="bootstrap")', "BootstrapMethod"),
    ('table.find_interval_of("marks", "average", test_method="bayesian") (also "variance", "standard deviation")',
     "bayes_mvs mvsdist"),
    ('table.find_correlation_between("hours", "marks", test_method="chatterjee xi"), on one subject', "chatterjeexi"),
    ('table.find_correlation_between("hours", "marks", test_method="weighted kendall")', "weightedtau"),
    ('table.find_correlation_between("hours", "marks", test_method="multiscale graph")', "multiscale_graphcorr"),
    ('table.find_correlation_between("hours", "marks", test_method="spearman")', "spearmanrho"),
    ('table.find_correlation_between("hours", "marks"): Pearson\'s r, the point-biserial one with a 0/1 column',
     "pointbiserialr"),
    ('table.combine_studies(names="gene", p_values="p-value", test_method="fisher") (also "stouffer", "pearson", '
     '"tippett", "mudholkar-george")', "combine_pvalues"),
    ('table.find_summary_of("marks", show=["geometric standard deviation"])', "gstd"),
    ('table.find_summary_of("marks", show=["geometric mean"])', "gmean"),
    ('table.find_summary_of("marks", show=["harmonic mean"])', "hmean"),
    ('table.find_summary_of("marks", show=["power mean 3"])', "pmean"),
    ('table.find_summary_of("marks", show=["interquartile range"])', "iqr"),
    ('table.find_summary_of("marks", show=["median absolute deviation"]): multiplied by 1.4826, as R mad() '
     '(SciPy median_abs_deviation(x, scale="normal"); without scale= SciPy does not multiply)',
     'median_abs_deviation'),
    ('table.find_summary_of("marks", show=["coefficient of variation"]): the standard deviation with n - 1 '
     'divided by the average (SciPy variation(x, ddof=1))', 'variation'),
    ('table.find_summary_of("marks", show=["trimmed average 10"]), or table.keep_rows_where(...) to cut the ends',
     "trim_mean trim1 trimboth"),
    ('table.find_summary_of("marks", show=["cumulant 2"]) (1 to 4)', "kstat"),
    ('table.find_summary_of("marks", show=["cumulant variance 2"]) (1 or 2)', "kstatvar"),
    ('table.find_summary_of("marks", show=["l-moment 2"])', "lmoment"),
    ('table.find_summary_of("marks", show=["central moment 3"])', "moment"),
    ('table.find_summary_of("marks", show=["expectile 90"])', "expectile"),
    ('table.find_summary_of("marks", show=["average between 40 and 80"])', "tmean"),
    ('table.find_summary_of("marks", show=["standard deviation between 40 and 80"])', "tstd"),
    ('table.find_summary_of("marks", show=["variance between 40 and 80"])', "tvar"),
    ('table.find_summary_of("marks", show=["standard error between 40 and 80"])', "tsem"),
    ('table.find_summary_of("marks", show=["smallest from 40"])', "tmin"),
    ('table.find_summary_of("marks", show=["biggest up to 80"])', "tmax"),
    ('table.find_summary_of("wind_direction", show=["circular standard deviation in degrees"]), or '
     'table.find_average_direction_of("wind_direction", full_turn=360)', "circstd"),
    ('table.find_summary_of("wind_direction", show=["circular variance in degrees"]), or '
     'table.find_average_direction_of("wind_direction", full_turn=360)', "circvar"),
    ('table.find_average_direction_of("wind_direction", full_turn=360) (the average direction and its spread)',
     "directional_stats"),
    ('table.find_summary_of("marks", show=["differential entropy"])', "differential_entropy"),
    ('table.find_summary_of("count", show=["entropy"])', "entropy"),
    ('table.find_summary_of("marks", show=["percentile rank 70"]) (the inverse of "percentile 90")', "estimated_cdf"),
    ('table.find_summary_of("marks", show=["percent at or below 70"]), as SciPy percentileofscore(x, 70, '
     'kind="weak"); SciPy alone counts half of the values equal to 70', 'percentileofscore'),
    ('table.find_summary_of("marks", show=["percentile 90"]), or table.find_percentile_of("marks", 90)',
     "scoreatpercentile"),
    ('table.find_summary_of("marks", show=["sigma-clipped average"])', "sigmaclip"),
    ('table.find_summary_of("marks", show=["average"], in_bins_of={"hours": 2}); two columns or more in in_bins_of= '
     "for 2D bins", "binned_statistic binned_statistic_2d binned_statistic_dd"),
    ('table.find_summary_of("hours", show=["running count"], in_bins_of={"hours": 2})', "cumfreq"),
    ('table.find_summary_of("hours", show=["share of values"], in_bins_of={"hours": 2})', "relfreq"),
    ('table.add_z_score_column("marks_z", from_column="marks") gives the z-scores of a column by its own '
     'average; simplydata has no word for scores by the average and standard deviation of other numbers: '
     'numbers.as_numpy(), then SciPy stats.zmap(...)', 'zmap'),
    ('numbers.take_log(), then numbers.turn_into_z_scores(): the z-scores of the logs, dividing by the standard '
     'deviation with n - 1 (SciPy gzscore(x, ddof=1))', 'gzscore'),
    ('table.find_best_power_of("days", show="best by normal plot") (SciPy boxcox_normmax\'s default, the '
     "straightest normal plot); show=\"power\" gives the power by maximum likelihood", "boxcox_normmax"),
    ('table.find_best_power_of("days", test_method="yeo-johnson")', "yeojohnson_normmax"),
    ('table.find_best_power_of("days", show="log-likelihood")', "boxcox_llf yeojohnson_llf"),
    ('table.find_best_power_of("days", show="normal plot correlation")', "boxcox_normplot yeojohnson_normplot"),
    ('table.find_best_power_of("days", test_method="tukey lambda") (show="normal plot correlation" for the table)',
     "ppcc_max ppcc_plot"),
    ('chart.draw_qq_dots("marks") (the normal probability plot)', "probplot"),
    ('table.compare_distributions_for("marks", for_each_group_in="class", show="wasserstein distance"); a list of '
     "columns for points", "wasserstein_distance wasserstein_distance_nd"),
    ('table.compare_distributions_for("marks", for_each_group_in="class", show="energy distance")', "energy_distance"),
    ('sdata.find_sensitivity_of("a * x**2 + b", ranges={"a": [0, 1], "b": [0, 5], "x": [0, 2]})', "sobol_indices"),
    ('table.add_group_column("still_alive", rules={\'died == "no"\': "yes"}, otherwise="no"), then '
     'table.fit_distribution_to("days", "weibull", censored_by="still_alive")', "CensoredData"),
    ('sdata.find_chance_of_finding(for_test="compare_averages", effect_size=0.5, values_per_group=30) (the power of a '
     "test)", "power"),
]



def _plain_distribution_pointers():
    """Families for 100 %, batches 5-6 (G3): each SciPy distribution without a family of its own points to its plain
    name, made from the one name table (simplydata._distribution_names.PLAIN)."""
    from ._distribution_names import PLAIN

    out = []
    for scipy_name, (plain, _, shapes) in PLAIN.items():
        names = list(shapes.values())
        counts = scipy_name in ("betabinom", "betanbinom", "boltzmann", "dlaplace", "logser", "nchypergeom_fisher",
                                "nchypergeom_wallenius", "nhypergeom", "planck", "poisson_binom", "skellam",
                                "yulesimon", "zipf", "zipfian")
        names += [] if counts else ["location", "scale"]
        given = ", ".join(f"{n}=..." for n in names)
        out.append((f'sdata.distribution("{plain}"' + (f", {given}" if given else "") + ")", scipy_name))
    return out


_STATS += _plain_distribution_pointers() + [
    # families for 100 %, batches 5-6: joint distributions (G4), made distributions and functions of a distribution
    ('sdata.distribution("multivariate normal", averages=[0, 0], covariance=[[1, 0.5], [0.5, 2]])',
     "multivariate_normal"),
    ('sdata.distribution("multivariate t", location=[0, 0], spread=[[1, 0], [0, 1]], degrees_of_freedom=5)',
     "multivariate_t"),
    ('sdata.distribution("dirichlet", concentrations=[2, 3, 5])', "dirichlet"),
    ('sdata.distribution("multinomial", tries=10, chances=[0.2, 0.3, 0.5])', "multinomial"),
    ('sdata.distribution("multivariate hypergeometric", counts=[5, 3, 2], drawn=4)', "multivariate_hypergeom"),
    ('sdata.distribution("dirichlet multinomial", concentrations=[2, 3, 5], tries=10)', "dirichlet_multinomial"),
    ('sdata.distribution("wishart", degrees_of_freedom=5, scale=[[1, 0], [0, 1]])', "wishart"),
    ('sdata.distribution("inverse wishart", degrees_of_freedom=5, scale=[[1, 0], [0, 1]])', "invwishart"),
    ('sdata.distribution("matrix normal", averages=[[0, 0], [0, 0]], row_covariance=..., column_covariance=...)',
     "matrix_normal"),
    ('sdata.distribution("matrix t", averages=[[0, 0], [0, 0]], row_spread=..., column_spread=..., '
     "degrees_of_freedom=5)", "matrix_t"),
    ('sdata.distribution("von mises-fisher", direction=[0, 0, 1], concentration=10)', "vonmises_fisher"),
    ('sdata.distribution("uniform direction", dimensions=3)', "uniform_direction"),
    ('sdata.distribution("random correlation", eigenvalues=[0.5, 1.5, 1.0])', "random_correlation"),
    ('sdata.distribution("random orthogonal", dimensions=3)', "ortho_group"),
    ('sdata.distribution("random rotation", dimensions=3)', "special_ortho_group"),
    ('sdata.distribution("random unitary", dimensions=3)', "unitary_group"),
    ('sdata.distribution("random table", row_totals=[3, 5], column_totals=[4, 4])', "random_table"),
    ('sdata.distribution("normal inverse gamma", average=0, precision=1, shape=2, scale=1)', "normal_inverse_gamma"),
    ('sdata.distribution("mixture", of=[first, second], shares=[0.3, 0.7])', "Mixture"),
    ('sdata.distribution("from values", values=[1, 2, 5], chances=[0.2, 0.5, 0.3])', "rv_discrete"),
    ('sdata.distribution("histogram", counts=[3, 9, 4], bin_edges=[0, 1, 2, 3])', "rv_histogram"),
    ('sdata.distribution("skew normal", shape=4): every SciPy distribution by its plain name or its SciPy name',
     "make_distribution"),
    ('sdata.distribution("normal", average=50, standard_deviation=10)', "Normal"),
    ('sdata.distribution("binomial", tries=10, chance=0.3)', "Binomial"),
    ('sdata.distribution("lognormal", log_average=0).take_function("log") (also "exp", "absolute value")',
     "log exp abs"),
    ('sdata.distribution("normal").take_function("order statistic", rank=2, out_of=5)', "order_statistic"),
]

# special.<name>: scipy.special (the functions; a formula can use gamma, lgamma, digamma, beta, erf, erfc, besselJ)
_SPECIAL = [
    ("sdata.count_ways_to_choose(3, out_of=10)", "comb binom"),
    ("sdata.count_ways_to_order(3, out_of=10)", "perm"),
    ("sdata.count_ways_to_order(5, out_of=5) for 5! (every order of 5 things)", "factorial"),
    ("numbers.turn_into_log_odds()", "logit"),
    ("numbers.turn_into_chances()", "expit"),
    ('sdata.formula("gamma(x)"), then formula.find_value_at(x=4.5): a formula can use gamma, lgamma, digamma, beta, '
     "erf, erfc and besselJ", "gamma gammaln loggamma digamma psi beta erf erfc"),
    ('sdata.distribution("normal").find_chance_that_value(is_below=1.96)', "ndtr log_ndtr"),
    ('sdata.distribution("normal").find_percentile(97.5)', "ndtri"),
    # families for 100 %, batches 5-6 (approved by Manish 2026-11-28): the distribution functions of scipy.special
    ('sdata.distribution("binomial", tries=10, chance=0.3).find_chance_that_value(is_at_most=3) (is_above= for the '
     "upper tail)", "bdtr bdtrc"),
    ('sdata.distribution("chi-square", degrees_of_freedom=3).find_chance_that_value(is_below=7.8)', "chdtr chdtrc"),
    ('sdata.distribution("F", degrees_of_freedom=[3, 20]).find_chance_that_value(is_below=3.1)', "fdtr fdtrc"),
    ('sdata.distribution("gamma", shape=2, rate=1).find_chance_that_value(is_below=3)', "gdtr gdtrc"),
    ('sdata.distribution("negative binomial", size=3, chance=0.4).find_chance_that_value(is_at_most=2)',
     "nbdtr nbdtrc"),
    ('sdata.distribution("poisson", average=3).find_chance_that_value(is_at_most=2)', "pdtr pdtrc"),
    ('sdata.distribution("t", degrees_of_freedom=5).find_chance_that_value(is_below=2.0)', "stdtr"),
    ('sdata.distribution("noncentral chi-square", degrees_of_freedom=3, noncentrality=2).find_chance_that_value('
     "is_below=5)", "chndtr"),
    ('sdata.distribution("noncentral F", degrees_of_freedom_1=3, degrees_of_freedom_2=20, noncentrality=2)'
     ".find_chance_that_value(is_below=3)", "ncfdtr"),
    ('sdata.distribution("noncentral t", degrees_of_freedom=5, noncentrality=1).find_chance_that_value(is_below=2)',
     "nctdtr"),
    ('sdata.distribution("chi-square", degrees_of_freedom=3).find_percentile(95)', "chdtri"),
    ('sdata.distribution("F", degrees_of_freedom=[3, 20]).find_percentile(95)', "fdtri"),
    ('sdata.distribution("gamma", shape=2, rate=1).find_percentile(95)', "gdtrix"),
    ('sdata.distribution("t", degrees_of_freedom=5).find_percentile(97.5)', "stdtrit"),
    ('sdata.distribution("noncentral chi-square", degrees_of_freedom=3, noncentrality=2).find_percentile(95)',
     "chndtrix"),
    ('sdata.distribution("noncentral F", degrees_of_freedom_1=3, degrees_of_freedom_2=20, noncentrality=2)'
     ".find_percentile(95)", "ncfdtri"),
    ('sdata.distribution("noncentral t", degrees_of_freedom=5, noncentrality=1).find_percentile(95)', "nctdtrit"),
    ('sdata.distribution("binomial", tries=10, chance=0.3).find_percentile(50), the whole count (as R qbinom)',
     "bdtrik"),
    ('sdata.distribution("negative binomial", size=3, chance=0.4).find_percentile(50), the whole count',
     "nbdtrik"),
    ('sdata.distribution("poisson", average=3).find_percentile(50), the whole count (as R qpois)', "pdtrik"),
    ('sdata.distribution("normal").find_percentile(97.5), for a chance given as its log: the percentile of '
     "exp(log chance)", "ndtri_exp"),
    ('sdata.distribution("kolmogorov-smirnov limit").find_chance_that_value(is_above=1.36)', "kolmogorov"),
    ('sdata.distribution("kolmogorov-smirnov limit").find_cut_off(with_chance_above=0.05)', "kolmogi"),
    ('sdata.distribution("kolmogorov-smirnov one-sided", sample_size=20).find_chance_that_value(is_above=0.25)',
     "smirnov"),
    ('sdata.distribution("kolmogorov-smirnov one-sided", sample_size=20).find_cut_off(with_chance_above=0.05)',
     "smirnovi"),
    ('sdata.distribution("skew normal", shape=2).find_chance_that_value(is_below=1): its chance below is the normal\'s '
     "minus 2 x Owen's T", "owens_t"),
    ('sdata.distribution("tukey lambda", shape=0.14).find_chance_that_value(is_below=1)', "tklmbda"),
    ('sdata.find_parameter_that_gives("t", chance_below=0.975, at_value=2.1) (the missing parameter of t, '
     "chi-square, F, gamma, beta, binomial, negative binomial, poisson, normal and the noncentral ones)",
     "stdtridf chdtriv fdtridfd gdtria gdtrib btdtria btdtrib bdtri bdtrin nbdtri nbdtrin pdtri nrdtrimn nrdtrisd "
     "chndtridf chndtrinc ncfdtridfd ncfdtridfn ncfdtrinc nctdtridf nctdtrinc"),
    # families for 100 %, batch 13 (G5, approved by Manish 2026-11-28): the polynomials, as formulas
    ('sdata.polynomial("legendre", degree=3)', "legendre"),
    ('sdata.polynomial("shifted legendre", degree=3)', "sh_legendre"),
    ('sdata.polynomial("chebyshev", degree=3)', "chebyt"),
    ('sdata.polynomial("chebyshev second kind", degree=3)', "chebyu"),
    ('sdata.polynomial("shifted chebyshev", degree=3) ("shifted chebyshev second kind" for sh_chebyu)',
     "sh_chebyt sh_chebyu"),
    ('sdata.polynomial("chebyshev c", degree=3) ("chebyshev s" for chebys)', "chebyc chebys"),
    ('sdata.polynomial("hermite", degree=3)', "hermite"),
    ('sdata.polynomial("probabilists hermite", degree=3)', "hermitenorm"),
    ('sdata.polynomial("laguerre", degree=3)', "laguerre"),
    ('sdata.polynomial("generalized laguerre", degree=3, alpha=1)', "genlaguerre"),
    ('sdata.polynomial("jacobi", degree=3, alpha=1, beta=2)', "jacobi"),
    ('sdata.polynomial("gegenbauer", degree=3, alpha=1)', "gegenbauer"),
    ('sdata.polynomial("jacobi", degree=3, alpha=..., beta=...) (SciPy sh_jacobi is a shifted and scaled Jacobi '
     "polynomial; formula.put_in(x=\"2*x - 1\") shifts it)", "sh_jacobi"),
]

# scipy.<name>, optimize., integrate., interpolate., signal., ndimage. and spatial.: names whose word the sdata,
# numbers, table and block lists do not already give
# families for 100 %, batches 17-18: the signal jobs left to SciPy (2-D filters belong to grids as images, plan 2.9;
# the others are SciPy's helpers and checks)
_SIGNAL_HAND_OVER = ("numbers.as_numpy() hands the numbers to NumPy (a grid too: grid.as_numpy()), where the SciPy "
                     "signal call works")
_SCIPY = [
    ("numbers.find_envelope()", "envelope"),
    ('sdata.system("1 / (s**2 + 2*s + 5)"), then system.find_step_response() (find_impulse_response, find_response_to and '
     "find_frequency_response for the others)", "step impulse lsim bode freqresp dstep dimpulse dlsim dbode"),
    ("grid.solve_for([4, 1, 2, 5], between=[0, None]) for answers of 0 or above, on a grid of 4 rows",
     "nnls lsqnonneg"),
    ("grid.solve_for([4, 1, 2, 5], between=[0, 1]) for answers between limits, on a grid of 4 rows", "lsq_linear"),
    ("numbers.find_each_peak_that(is_at_least=1)", "find_peaks find_peaks_cwt argrelextrema"),
    ("numbers.find_spectrum(time_step=0.01)", "periodogram welch spectrogram"),
    ("numbers.convolve_with([1, 2, 1])", "fftconvolve oaconvolve"),
    ('numbers.turn_into_running_area(time_step=60, test_method="simpson"), whose last number is the whole area',
     "simpson trapezoid"),
    ("grid.find_each_patch_that(is_above=0.5)", "label sum_labels center_of_mass find_objects"),
    ("grid.rotate(by_degrees=15)", "rotate"),
    ("grid.change_size_to(rows=10, columns=10)", "zoom"),
    ('table.find_distances_to_rows_of(other, using=["east", "north"])', "distance_matrix"),
    ("grid.take_matrix_exp()", "expm"),
    ("grid.find_null_space()", "null_space"),
    # families for 100 %, batches 17-18 (plan 2.7, approved by Manish 2026-11-28): scipy.signal's filter design,
    # system forms, spectra over time, FIR filters and the other signal tools
    ('sdata.frequency_filter(keep_below=10, time_step=0.005, find_steepness_for={"loss_at": 20}): the smallest '
     "steepness for the losses asked (SciPy buttord, cheb1ord, cheb2ord or ellipord, by test_method=; band_stop_obj "
     "is their helper for a band removed)", "buttord cheb1ord cheb2ord ellipord band_stop_obj"),
    ('sdata.frequency_filter(keep_below=10, time_step=0.005, test_method="fir", find_steepness_for={"loss_at": 20}): '
     "the number of weights and the Kaiser window (SciPy kaiserord, which uses kaiser_beta)", "kaiserord kaiser_beta"),
    ('sdata.frequency_filter(keep_below=10, time_step=0.005, test_method="fir", how_many_weights=31), then '
     "system.find_frequency_response() shows how much the filter removes at each frequency", "kaiser_atten"),
    ("sdata.frequency_filter(keep_between=[1, 5], continuous_time=True): the analog (continuous) filter, which SciPy "
     "makes from its prototype (buttap, cheb1ap, cheb2ap, ellipap, besselap) moved to the cutoff (lp2lp, lp2hp, "
     "lp2bp, lp2bs)",
     "buttap cheb1ap cheb2ap ellipap besselap lp2lp lp2hp lp2bp lp2bs lp2lp_zpk lp2hp_zpk lp2bp_zpk lp2bs_zpk"),
    ('sdata.system("1 / (s + 1)"), then system.turn_into_steps(time_step=0.1, test_method="bilinear") (SciPy cont2discrete '
     "with the bilinear transform)", "bilinear bilinear_zpk"),
    ('sdata.system("1 / (s + 1)"), then system.turn_into_steps(time_step=0.1) (SciPy cont2discrete; zero order hold unless '
     "test_method= says otherwise)", "cont2discrete"),
    ('sdata.system("1 / (s**2 + 2*s + 5)"), then system.turn_into_table(form="state space") (SciPy tf2ss)', "tf2ss"),
    ("sdata.system(a=[[0, 1], [-5, -2]], b=[[0], [1]], c=[[1, 0]]) (SciPy ss2tf; d= is 0 when left out, and the "
     "matrices are checked to fit)", "ss2tf abcd_normalize"),
    ('sdata.system(a=[[0, 1], [-5, -2]], b=[[0], [1]], c=[[1, 0]]), then system.turn_into_table(form="poles and zeros")',
     "ss2zpk"),
    ('sdata.system("1 / (s**2 + 2*s + 5)"), then system.turn_into_table(form="poles and zeros") (SciPy tf2zpk)', "tf2zpk"),
    ("sdata.system(poles=[-1, -2], zeros=[0], gain=2) (SciPy zpk2tf)", "zpk2tf"),
    ('sdata.system(poles=[-1, -2], zeros=[0], gain=2), then system.turn_into_table(form="state space")', "zpk2ss"),
    ('sdata.frequency_filter(keep_below=10, time_step=0.005), then system.turn_into_table(form="sections") (for any system: '
     "SciPy tf2sos)", "tf2sos zpk2sos"),
    ("sdata.system(sections=[[1, 2, 1, 1, -0.5, 0.1]], time_step=0.01) (SciPy sos2tf), then "
     'system.turn_into_table(form="poles and zeros") for the poles and zeros', "sos2tf sos2zpk"),
    ("sdata.system(numerator=[2, 4], denominator=[2, 4, 10]): the formula is written with the first number of the "
     "bottom 1 (SciPy normalize)", "normalize"),
    ('sdata.system("(s + 1) / (s**2 + 3*s + 2)"), then system.turn_into_table(form="partial fractions") (SciPy residue; '
     "residuez for a system in steps)", "residue residuez"),
    ("sdata.system(residues=[0, 1], poles=[-1, -2]) (SciPy invres; invresz with time_step=)", "invres invresz"),
    ('sdata.system("1 / (s**2 + 2*s + 5)"), then system.move_poles_to([-2, -3]) (SciPy place_poles)', "place_poles"),
    ('sdata.system("1 / (s**2 + 2*s + 5)"), then system.find_frequency_response() (SciPy freqresp; freqz or sosfreqz in '
     "steps; findfreqs picks the frequencies when between= is left out)",
     "freqs freqs_zpk freqz_zpk freqz_sos dfreqresp findfreqs"),
    ("sdata.frequency_filter(keep_below=10, time_step=0.005), then system.find_frequency_response(with_delay=True) (SciPy "
     "group_delay)", "group_delay"),
    ("numbers.take_fourier_transform(time_step=0.01, over_time=True) (SciPy ShortTimeFFT.stft; "
     "sdata.find_inverse_fourier_transform(table) gives the numbers back with ShortTimeFFT.istft)",
     "stft ShortTimeFFT"),
    ("sdata.find_inverse_fourier_transform(table) on the table of numbers.take_fourier_transform(time_step=0.01, "
     "over_time=True) (SciPy ShortTimeFFT.istft, which checks the pieces overlap enough to come back: check_NOLA)",
     "istft check_NOLA"),
    ("numbers.take_fourier_transform(time_step=0.01, between=[2, 6], how_many=50) (SciPy zoom_fft: the chirp "
     "z-transform on the unit circle; other spirals are left to SciPy czt after numbers.as_numpy())",
     "zoom_fft ZoomFFT czt CZT czt_points"),
    ('numbers.keep_each_frequency_that(is_below=2, time_step=0.05, test_method="fir", both_ways=False) (SciPy '
     "firwin)", "firwin"),
    ('numbers.keep_each_frequency_that(is_below=2, time_step=0.05, test_method="fir least squares", '
     "transition_width=2, both_ways=False) (SciPy firls)", "firls"),
    ('numbers.keep_each_frequency_that(is_below=2, time_step=0.05, test_method="fir equiripple", '
     "transition_width=2, both_ways=False) (SciPy remez)", "remez"),
    ('numbers.keep_each_frequency_that(is_below=2, time_step=0.05, test_method="fir frequency sampling", '
     "both_ways=False) (SciPy firwin2)", "firwin2"),
    ('numbers.keep_each_frequency_that(is_below=2, time_step=0.05, test_method="fir", both_ways=False, '
     "with_least_delay=True) (SciPy minimum_phase)", "minimum_phase"),
    ('numbers.keep_each_frequency_that(is_equal_to=2, time_step=0.05, test_method="gammatone", both_ways=False) '
     "(SciPy gammatone)", "gammatone"),
    ('numbers.smooth(test_method="savitzky-golay", window=11, of_degree=2) (SciPy savgol_filter, which uses '
     "savgol_coeffs)", "savgol_coeffs"),
    ('numbers.keep_each_frequency_that(is_below=0.2, time_step=1, both_ways=False, start_from="first value") (SciPy '
     "sosfilt_zi; lfilter_zi for FIR filters): the filter starts in its steady state", "lfilter_zi sosfilt_zi"),
    ('numbers.keep_each_frequency_that(is_below=0.2, time_step=1, both_ways=False, start_from="first value") is '
     "related, not the same: it starts the filter in its steady state for the first reading, while SciPy lfiltic "
     "builds the start from earlier inputs and outputs you give (left to SciPy after numbers.as_numpy())", "lfiltic"),
    ('sdata.make_wave("maximum length sequence", time_step=0.01, how_many=127) (SciPy max_len_seq)', "max_len_seq"),
    ('sdata.make_wave("chirp", sweep="polynomial", frequency=[2, 1], time_step=0.01, how_many=500) (SciPy sweep_poly)',
     "sweep_poly"),
    ('numbers.change_time_step(to=0.5, time_step=1, test_method="polyphase") (SciPy resample_poly, which runs '
     "upfirdn)", "upfirdn"),
    ('numbers.change_time_step(to=0.5, time_step=1, test_method="cubic spline") (SciPy cspline1d and '
     'cspline1d_eval; test_method="quadratic spline" for qspline1d)',
     "cspline1d cspline1d_eval qspline1d qspline1d_eval"),
    ("numbers.find_phase_locking_to(period=0.1), the numbers being the times of the events (SciPy vectorstrength)",
     "vectorstrength"),
    ("numbers.convolve_with([1, 2, 1]) (SciPy convolve chooses the fastest way itself: choose_conv_method)",
     "choose_conv_method"),
    ('grid.smooth(test_method="median", window=3) (SciPy ndimage.median_filter; signal.medfilt2d pads the edges with '
     "zeros instead)", "medfilt2d"),
    # cspline2d, qspline2d, spline_filter, sepfir2d, order_filter, hilbert2, correlate2d and firwin_2d: grid words
    # since batches 20-21 (below)
    (_SIGNAL_HAND_OVER, "BadCoefficients check_COLA closest_STFT_dual_window gauss_spline symiirorder1 symiirorder2 "
                        "unique_roots"),
    # batch 32 (S7, approved by Manish 2026-11-28): the lags of a cross-correlation are its "shift" column
    ('table.find_correlation_between("signal", "vibration", rows_back=12, sorted_by="time") gives the '
     'cross-correlation at each shift from -12 to 12 rows (the lags, in the column "shift")', "correlation_lags"),
]

# families for 100 %, batches 14-16 (approved by Manish 2026-11-28): the names of scipy.optimize, integrate and
# interpolate (plan section 2.6); newton_cotes and lebedev_rule are sdata.find_area_points (batch 9)
_SCIPY += [
    ('sdata.find_where_smallest("(x - 2)**2 + sin(5*x)", between=[0, 5], search="whole range", test_method="basin '
     'hopping")',
     'basinhopping'),
    ('sdata.find_where_smallest("(x - 2)**2 + sin(5*x)", between=[0, 5], search="whole range", '
     'test_method="differential evolution")',
     'differential_evolution'),
    ('sdata.find_where_smallest("(x - 2)**2 + sin(5*x)", between=[0, 5], search="whole range", '
     'test_method="direct")',
     'direct'),
    ('sdata.find_where_smallest("(x - 2)**2 + sin(5*x)", between=[0, 5], search="whole range", test_method="dual '
     'annealing")',
     'dual_annealing'),
    ('sdata.find_where_smallest("(x - 2)**2 + sin(5*x)", between=[0, 5], search="whole range", test_method="shgo")',
     'shgo'),
    ('sdata.find_where_smallest("(x - 2)**2 + sin(5*x)", between=[0, 5], search="whole range", test_method="grid '
     'search")',
     'brute'),
    ('sdata.find_where_smallest("(x - 2)**2 + sin(5*x)", between=[0, 5], test_method="golden section")',
     'golden'),
    ('sdata.find_where_smallest("(x - 2)**2 + sin(5*x)", between=[0, 5], test_method="brent")',
     'brent'),
    ('sdata.find_where_smallest("(x - 2)**2", start=0): from a start, the search first finds a bracket around the '
     'dip, then searches along it (SciPy bracket, and the line searches inside minimize)',
     'bracket line_search'),
    ('sdata.find_where_smallest("(1 - x)**2 + 100*(y - x**2)**2", start={"x": -1.2, "y": 1}, '
     'test_method="nelder-mead")',
     'fmin'),
    ('sdata.find_where_smallest("(1 - x)**2 + 100*(y - x**2)**2", start={"x": -1.2, "y": 1}, test_method="bfgs"): '
     "BFGS and SR1 are the updates of the slopes inside SciPy's quasi-Newton and trust-region methods "
     '(test_method="trust region")',
     'fmin_bfgs BFGS SR1 LbfgsInvHessProduct'),
    ('sdata.find_where_smallest("(1 - x)**2 + 100*(y - x**2)**2", start={"x": -1.2, "y": 1}, test_method="conjugate '
     'gradient")',
     'fmin_cg'),
    ('sdata.find_where_smallest("(1 - x)**2 + 100*(y - x**2)**2", start={"x": -1.2, "y": 1}, test_method="cobyla")',
     'fmin_cobyla'),
    ('sdata.find_where_smallest("(1 - x)**2 + 100*(y - x**2)**2", start={"x": -1.2, "y": 1}, '
     'test_method="l-bfgs-b")',
     'fmin_l_bfgs_b'),
    ('sdata.find_where_smallest("(1 - x)**2 + 100*(y - x**2)**2", start={"x": -1.2, "y": 1}, test_method="newton '
     'conjugate gradient")',
     'fmin_ncg'),
    ('sdata.find_where_smallest("(1 - x)**2 + 100*(y - x**2)**2", start={"x": -1.2, "y": 1}, test_method="powell")',
     'fmin_powell'),
    ('sdata.find_where_smallest("(1 - x)**2 + 100*(y - x**2)**2", start={"x": -1.2, "y": 1}, test_method="slsqp")',
     'fmin_slsqp'),
    ('sdata.find_where_smallest("(1 - x)**2 + 100*(y - x**2)**2", start={"x": -1.2, "y": 1}, test_method="truncated '
     'newton")',
     'fmin_tnc'),
    ('sdata.find_where_smallest("x**2 + y**2", start={"x": 1, "y": 1}, between={"x": [0.5, 2], "y": [-1, 1]}): '
     'between= gives the limits of each name (SciPy Bounds)',
     'Bounds'),
    ('sdata.find_where_smallest("2*x + 3*y", rules=["x + y >= 4", "x >= 0", "y >= 0"]): rules= are the constraints, '
     'straight-line or not (SciPy LinearConstraint, NonlinearConstraint)',
     'LinearConstraint NonlinearConstraint'),
    ('sdata.find_where_smallest("(1 - x)**2 + 100*(y - x**2)**2", start={"x": -1.2, "y": 1}): the Rosenbrock test '
     'function written as a formula; formula.find_slope_formula() gives its slopes',
     'rosen rosen_der rosen_hess rosen_hess_prod'),
    ('sdata.formula("x**3 - 2*x"), then formula.find_slope_formula().find_value_at(x=2): the exact slope, which '
     'approx_fprime estimates by differences and check_grad compares with yours',
     'approx_fprime check_grad'),
    ('sdata.solve("x**3 - 2*x = 5", between=[0, 3]): the sentence says whether the search settled (converged) and '
     'how many times the equations were worked out',
     'NoConvergence RootResults'),
    ('sdata.solve("x**3 - 2*x = 5", between=[0, 3], test_method="ridder")',
     'ridder'),
    ('sdata.solve("x**3 - 2*x = 5", between=[0, 3], test_method="toms748")',
     'toms748'),
    ('sdata.solve("x = cos(x)", start=1, test_method="fixed point")',
     'fixed_point'),
    ('sdata.solve(["x = 0.5*cos(y)", "y = 0.5*sin(x)"], start={"x": 0, "y": 0}, test_method="broyden") '
     '(BroydenFirst and InverseJacobian are its parts inside SciPy)',
     'broyden1 BroydenFirst InverseJacobian'),
    ('sdata.solve(["x = 0.5*cos(y)", "y = 0.5*sin(x)"], start={"x": 0, "y": 0}, test_method="broyden second")',
     'broyden2'),
    ('sdata.solve(["x = 0.5*cos(y)", "y = 0.5*sin(x)"], start={"x": 0, "y": 0}, test_method="diagonal broyden")',
     'diagbroyden'),
    ('sdata.solve(["x = 0.5*cos(y)", "y = 0.5*sin(x)"], start={"x": 0, "y": 0}, test_method="linear mixing")',
     'linearmixing'),
    ('sdata.solve(["x = 0.5*cos(y)", "y = 0.5*sin(x)"], start={"x": 0, "y": 0}, test_method="exciting mixing")',
     'excitingmixing'),
    ('sdata.solve(["x = 0.5*cos(y)", "y = 0.5*sin(x)"], start={"x": 0, "y": 0}, test_method="newton-krylov") '
     '(KrylovJacobian is its part inside SciPy)',
     'newton_krylov KrylovJacobian'),
    ('table.fit_curve(x="hours", y="marks", always="rising"), on a table',
     'isotonic_regression'),
    ('sdata.find_best_pairing(sdata.number_grid([[4, 1, 3], [2, 0, 5], [3, 2, 2]]))',
     'linear_sum_assignment'),
    ('sdata.find_best_pairing(flows, with_distances=distances), with two square grids',
     'quadratic_assignment'),
    ('sdata.find_path_over_time("dN/dt = r * N", at_start={"N": 10}, between=[0, 50], known={"r": 0.3}, '
     'test_method="RK45")',
     'RK45'),
    ('sdata.find_path_over_time("dN/dt = r * N", at_start={"N": 10}, between=[0, 50], known={"r": 0.3}, '
     'test_method="RK23")',
     'RK23'),
    ('sdata.find_path_over_time("dN/dt = r * N", at_start={"N": 10}, between=[0, 50], known={"r": 0.3}, '
     'test_method="DOP853")',
     'DOP853'),
    ('sdata.find_path_over_time("dN/dt = r * N", at_start={"N": 10}, between=[0, 50], known={"r": 0.3}, '
     'test_method="stiff") (Radau)',
     'Radau'),
    ('sdata.find_path_over_time("dN/dt = r * N", at_start={"N": 10}, between=[0, 50], known={"r": 0.3}, '
     'test_method="BDF")',
     'BDF'),
    ('sdata.find_path_over_time("dN/dt = r * N", at_start={"N": 10}, between=[0, 50], known={"r": 0.3}, '
     "time_step=0.5): the table holds the path at even times, from the solver's own dense output",
     'DenseOutput OdeSolution OdeSolver'),
    ('sdata.find_path_over_time(["du/dt = -v", "dv/dt = u"], at_start={"u": 1, "v": 0}, between=[0, 5]): the real '
     'and imaginary parts of a complex equation as two equations',
     'complex_ode'),
    ('sdata.find_area_under("exp(-x**2)", between=[0, "infinity"], test_method="tanh-sinh")',
     'tanhsinh'),
    ('sdata.find_area_under("exp(-x**2)", between=[0, "infinity"], test_method="cubature"), or '
     'sdata.find_volume_under("x * y", between={"x": [0, 1], "y": [0, 2]}, test_method="cubature")',
     'cubature'),
    ('sdata.find_area_under("exp(-x**2)", between=[0, 2], test_method="quasi monte carlo")',
     'qmc_quad'),
    ('sdata.find_area_under("exp(-x**2)", between=[0, 2], test_method="romberg on even steps")',
     'romb'),
    ('sdata.find_path_between_ends("d2y/dx2 = -y", at_ends={"y": [0, 1]}, between=[0, 1.5])',
     'solve_bvp'),
    ('table.find_values_at("population", at={"year": [2001, 2003]}, joined_by="aaa"), on a table',
     'AAA'),
    ('table.find_values_at("population", at={"year": [2001, 2003]}, joined_by="akima"), on a table',
     'Akima1DInterpolator'),
    ('table.find_values_at("population", at={"year": [2001, 2003]}, joined_by="polynomial"), on a table',
     'BarycentricInterpolator barycentric_interpolate KroghInterpolator krogh_interpolate lagrange'),
    ('table.find_values_at("population", at={"year": [2001, 2003]}, joined_by="rational curve"), on a table',
     'FloaterHormannInterpolator'),
    ('table.find_values_at("population", at={"year": [2001, 2003]}, joined_by="curve without overshoot"), on a '
     'table',
     'pchip_interpolate'),
    ('table.find_values_at("population", at={"year": [2001, 2003]}, smoothness=0.001), on a table',
     'make_smoothing_spline'),
    ('table.find_values_at("height", at={"east": [1.5, 2.5], "north": [3, 4.5]}, joined_by="smooth triangles"), on '
     'a table',
     'CloughTocher2DInterpolator'),
    ('table.find_values_at("height", at={"east": [1.5, 2.5], "north": [3, 4.5]}), on a table (flat triangles '
     'between scattered points)',
     'LinearNDInterpolator'),
    ('table.find_values_at("height", at={"east": [1.5, 2.5], "north": [3, 4.5]}, joined_by="nearest"), on a table',
     'NearestNDInterpolator'),
    ('table.find_values_at("height", at={"east": [1.5, 2.5], "north": [3, 4.5]}, joined_by="smooth surface"), on a '
     "table (SciPy's newer RBFInterpolator)",
     'Rbf'),
    ('sdata.formula("exp(x)"), then formula.find_taylor_series(around=0, up_to_power=4): the Taylor polynomial, '
     'exact (approximate_taylor_polynomial estimates it; pade turns it into a fraction, with formula.as_sympy())',
     'approximate_taylor_polynomial pade'),
    ('sdata.curve_through_points(x=[0, 5, 10, 20], y=[8.1, 7.9, 6.2, 5.0]), the cubic spline through every point (a '
     'BSpline; curve.as_scipy() hands it over)',
     'BSpline InterpolatedUnivariateSpline'),
    ('sdata.curve_through_points(x=[0, 5, 10, 20], y=[8.1, 7.9, 6.2, 5.0]), then curve.show_pieces(): its '
     'polynomial pieces (PPoly), or show_pieces(written_as="bernstein") (BPoly)',
     'PPoly BPoly'),
    ('sdata.curve_through_points(x=[0, 5, 10, 20], y=[8.1, 7.9, 6.2, 5.0]), then curve.show_knots(): its knots and '
     'coefficients',
     'splrep'),
    ('sdata.curve_through_points(x=[0, 5, 10, 20], y=[8.1, 7.9, 6.2, 5.0]), then curve.find_value_at(12)',
     'splev'),
    ('sdata.curve_through_points(x=[0, 5, 10, 20], y=[8.1, 7.9, 6.2, 5.0]), then curve.find_slope_at(12) '
     '(order="all" gives every slope at one place)',
     'spalde'),
    ('sdata.curve_through_points(x=[0, 5, 10, 20], y=[8.1, 7.9, 6.2, 5.0]), then curve.turn_into_slope_curve()',
     'splder'),
    ('sdata.curve_through_points(x=[0, 5, 10, 20], y=[8.1, 7.9, 6.2, 5.0]), then curve.turn_into_area_curve()',
     'splantider'),
    ('sdata.curve_through_points(x=[0, 5, 10, 20], y=[8.1, 7.9, 6.2, 5.0]), then curve.find_area_between(0, 20)',
     'splint'),
    ('sdata.curve_through_points(x=[0, 5, 10, 20], y=[8.1, 7.9, 6.2, 5.0]), then curve.find_zeros()',
     'sproot'),
    ('sdata.curve_through_points(x=[0, 5, 10, 20, 30], y=[8.1, 7.9, 6.2, 5.0, 4.4], allowed_error=0.5): the fewest '
     'knots that keep the sum of squared distances at most 0.5 (FITPACK s)',
     'UnivariateSpline make_splrep generate_knots'),
    ('sdata.curve_through_points(x=[0, 5, 10, 20, 30], y=[8.1, 7.9, 6.2, 5.0, 4.4], knots=[15]): least squares with '
     'those inner knots',
     'LSQUnivariateSpline make_lsq_spline'),
    ('sdata.curve_through_points(x=[0, 5, 10], y=[8.1, 7.9, 6.2], slopes=[0, -0.2, -0.3])',
     'CubicHermiteSpline'),
    ('sdata.curve_through_points(x=[0, 1, 2, 1], y=[0, 1, 0, -1], in_order=True): a path through the points in '
     'their order',
     'splprep make_splprep'),
    ('sdata.curve_through_points(x=east, y=north, z=height): a surface (RectBivariateSpline on a full grid, '
     'SmoothBivariateSpline for scattered points, LSQBivariateSpline with knots=)',
     'BivariateSpline RectBivariateSpline SmoothBivariateSpline LSQBivariateSpline bisplrep bisplev'),
    ('sdata.curve_through_points(x=latitude, y=longitude, z=values, on_sphere=True): a surface on a sphere',
     'RectSphereBivariateSpline SmoothSphereBivariateSpline LSQSphereBivariateSpline'),
    ('sdata.curve_through_points(x=east, y=north, z=height) for two directions; for three or more, grid.as_numpy() '
     'hands the numbers to SciPy NdBSpline',
     'NdBSpline NdPPoly'),
]

# families for 100 %, batches 20-21 (approved by Manish 2026-11-28, plan section 2.9, G9): the names of
# scipy.ndimage and scipy.spatial, and scipy.signal's 2-D names
_SCIPY += [
    ('grid.smooth(test_method="biggest", window=3) (along one direction with over="row": maximum_filter1d)',
     "maximum_filter maximum_filter1d"),
    ('grid.smooth(test_method="smallest", window=3) (along one direction with over="row": minimum_filter1d)',
     "minimum_filter minimum_filter1d"),
    ('grid.smooth(test_method="percentile", percentile=90, window=3)', "percentile_filter"),
    ('grid.smooth(test_method="rank", rank=1, window=3)', "rank_filter"),
    ('grid.smooth(test_method="rank", rank=1, window=3, ends="zeros"): the cells outside count as 0',
     "order_filter"),
    ('grid.smooth(test_method="summary", summary="range", window=3): any NumPy summary of each window',
     "generic_filter generic_filter1d vectorized_filter"),
    ('grid.smooth(over="row", window=3): the moving average along one direction', "uniform_filter1d"),
    ('grid.smooth(test_method="fourier gaussian", width=2)', "fourier_gaussian"),
    ('grid.smooth(test_method="fourier uniform", window=3)', "fourier_uniform"),
    ('grid.smooth(test_method="fourier ellipsoid", window=3)', "fourier_ellipsoid"),
    ('grid.smooth(test_method="spline", smoothness=5) for signal.spline_filter, on a big grid such as '
     "sdata.number_grid(rows=30, columns=30, filled_with=1); ndimage.spline_filter is the prefilter inside "
     'grid.change_size_to(rows=6, columns=6, test_method="cubic")', "spline_filter spline_filter1d"),
    ('grid.smooth(test_method="spline", smoothness=5), on a big grid such as sdata.number_grid(rows=30, columns=30, '
     "filled_with=1): the cubic spline coefficients (cspline2d; qspline2d for quadratic ones) are worked out inside "
     "it", "cspline2d qspline2d"),
    ("numbers.convolve_with(other.reverse()): a correlation is a convolution with the weights turned round (on a "
     "grid, grid.convolve_with(kernel, flip=False))", "correlate1d"),
    ("grid.convolve_with([[0, 1, 0], [1, 4, 1], [0, 1, 0]])", "convolve2d"),
    ("grid.convolve_with([[1, 2], [0, -1]], flip=False): the weights slide without turning round", "correlate2d"),
    ("grid.convolve_with(row_weights=[1, 2, 1], column_weights=[1, 2, 1])", "sepfir2d"),
    ("grid.convolve_with(other), with the kernel other designed by SciPy signal.firwin_2d and made a grid with "
     "sdata.number_grid", "firwin_2d"),
    ("grid.find_envelope()", "hilbert2"),
    ('grid.move_and_stretch_by(shift=[0.5, 1], test_method="fourier")', "fourier_shift"),
    ('grid.find_edges(test_method="sobel")', "sobel generic_gradient_magnitude"),
    ('grid.find_edges(test_method="prewitt")', "prewitt"),
    ('grid.find_edges(test_method="laplace")', "laplace generic_laplace"),
    ('grid.find_edges(test_method="gaussian laplace")', "gaussian_laplace"),
    ('grid.find_edges(test_method="gaussian gradient")', "gaussian_gradient_magnitude"),
    ('grid.change_patch_shapes("grow", by=1) (patches: binary_dilation; numbers: grey_dilation)',
     "binary_dilation grey_dilation"),
    ('grid.change_patch_shapes("shrink", by=1)', "binary_erosion grey_erosion"),
    ('grid.change_patch_shapes("open", by=1)', "binary_opening grey_opening"),
    ('grid.change_patch_shapes("close", by=1)', "binary_closing grey_closing"),
    ('grid.change_patch_shapes("fill holes", is_above=0)', "binary_fill_holes"),
    ('grid.change_patch_shapes("top hat", by=1)', "white_tophat"),
    ('grid.change_patch_shapes("dark top hat", by=1)', "black_tophat"),
    ('grid.change_patch_shapes("outline", by=1)', "morphological_gradient"),
    ('grid.change_patch_shapes("laplace", by=1)', "morphological_laplace"),
    ('grid.change_patch_shapes("match pattern", is_above=0, pattern=[[1, 1], [1, 0]])', "binary_hit_or_miss"),
    ('grid.change_patch_shapes("keep patches with points", is_above=0, starting_points=[[0, 0]])',
     "binary_propagation"),
    ('grid.change_patch_shapes("grow", by=2): by= grows the neighbourhood (iterate_structure)', "iterate_structure"),
    ('grid.find_each_patch_that(is_above=0.5, touching="corners"): touching= gives the neighbours '
     "(generate_binary_structure)", "generate_binary_structure"),
    ('grid.find_each_patch_that(is_above=0.5, show=["biggest", "smallest", "where biggest", "where smallest"])',
     "extrema"),
    ('grid.find_each_patch_that(is_above=0.5, show="where biggest")', "maximum_position"),
    ('grid.find_each_patch_that(is_above=0.5, show="where smallest")', "minimum_position"),
    ('grid.find_each_patch_that(is_above=0.5, show="variance")', "variance"),
    ('grid.find_each_patch_that(is_above=0.5, show="standard deviation")', "standard_deviation"),
    ('grid.find_each_patch_that(is_above=0.5, show="counts in bins", bins=4)', "histogram"),
    ('grid.find_each_patch_that(is_above=0.5, show="positions")', "value_indices"),
    ('grid.find_each_patch_that(is_above=0.5, show="range"): any summary of each patch',
     "labeled_comprehension"),
    ("grid.find_distance_to_nearest(is_above=0.5)", "distance_transform_edt"),
    ('grid.find_distance_to_nearest(is_above=0.5, test_method="city block") ("chessboard" too)',
     "distance_transform_cdt"),
    ('grid.find_distance_to_nearest(is_above=0.5, test_method="brute force")', "distance_transform_bf"),
    ("grid.split_touching_patches(starting_points=[[0, 0], [1, 1]])", "watershed_ift"),
    ("grid.move_and_stretch_by(matrix=[[1, 0.5], [0, 1]])", "affine_transform"),
    ('grid.move_and_stretch_by(formulas={"row": "row", "column": "column + 0.5*row"})', "geometric_transform"),
    ('table.find_triangles_between_points(x="east", y="north"), on a table', "Delaunay"),
    ('table.find_triangles_between_points(x="east", y="north", containing={"east": [4000], "north": [1000]}), on a '
     "table", "tsearch"),
    ('table.find_regions_around_points(x="east", y="north"), on a table', "Voronoi"),
    ("table.find_regions_around_points(longitude=longitude_column, latitude=latitude_column), on a table of places "
     "spread over the earth", "SphericalVoronoi"),
    ('table.find_distances_between_rows(columns=["east", "north"], measure="minkowski", power=3), on a table '
     "(minkowski_distance_p is the same before the last root)", "minkowski_distance minkowski_distance_p"),
    ('table.find_fence_around(x="east", y="north") gives the corners to draw (matplotlib, as convex_hull_plot_2d)',
     "convex_hull_plot_2d"),
    ('table.find_triangles_between_points(x="east", y="north") gives the triangles to draw (matplotlib, as '
     "delaunay_plot_2d)", "delaunay_plot_2d"),
    ('table.find_regions_around_points(x="east", y="north") gives the regions to draw (matplotlib, as '
     "voronoi_plot_2d)", "voronoi_plot_2d"),
    # not user jobs (d): KDTree's boxes, and a path on a sphere
    ('table.find_nearest_rows_to({"east": 4000, "north": 1000}, how_many=3): the boxes of the tree (Rectangle) '
     "stay inside SciPy", "Rectangle"),
    (_NUMPY_HAND_OVER + ": scipy.spatial.geometric_slerp(start, end, numbers.as_numpy()), the points along a great "
     "circle", "geometric_slerp"),
]

# sp.<name> and sympy.<name>: SymPy's top level (and Matrix methods such as Matrix.det)
_SYMPY = [
    ('grid.break_down(test_method="jordan")', "jordan_form"),
    ('sdata.solve("x**2 = 2", exactly=True)', "solve solveset linsolve nonlinsolve roots"),
    ('sdata.solve("x**3 - 2*x = 5", between=[0, 3]) (in decimals, as SymPy nsolve)', "nsolve"),
    ('sdata.formula("(x + 2)**2 - 4")', "symbols Symbol sympify parse_expr S Eq Function"),
    ('sdata.formula("sqrt(2) * sin(x) + exp(-x)"): SymPy functions are written inside the formula text '
     "(exp, log, sqrt, abs, sin, cos, tan, arcsin, arccos, arctan, erf, erfc, gamma, beta, besselJ, sinc)",
     "sqrt sin cos tan exp log asin acos atan atan2 erf erfc Abs sinc besselj loggamma pi E oo"),
    ('sdata.formula("x**3 - 2*x"), then formula.find_slope_formula()', "diff Derivative idiff"),
    ('sdata.formula("x**3 - 2*x"), then formula.find_area_formula()', "integrate Integral"),
    ('sdata.find_area_under("exp(-x**2)", between=[0, "infinity"], exactly=True)', "quad"),
    ('sdata.formula("x**3 - 2*x"), then formula.find_value_at(x=2)', "subs evalf N lambdify"),
    ('sdata.formula("(x + 2)**2 - 4"), then formula.make_simpler()', "simplify"),
    ('sdata.formula("(x + 2)**2 - 4"), then formula.turn_into_sum()', "expand"),
    ('sdata.formula("x**2 - 4"), then formula.turn_into_product()', "factor"),
    ('sdata.formula("(3*x + 5) / ((x + 1)*(x + 2))"), then formula.turn_into_partial_fractions()', "apart"),
    ('sdata.formula("a*x**2 + b*x**2 + a*x - x"), then formula.group_by_powers_of("x")', "collect"),
    ('sdata.formula("sin(x) / x"), then formula.find_limit_as("x", goes_to=0)', "limit Limit"),
    ('sdata.formula("sin(x)"), then formula.find_taylor_series(around=0)', "series taylor"),
    ('sdata.formula("x**3 - 2*x"), then formula.show_as_latex()', "latex pprint pretty"),
    ('sdata.find_sum_of_series("1/k**2", between=[1, "infinity"])', "summation Sum"),
    ('sdata.find_path_over_time("dN/dt = r * N", at_start={"N": 10}, between=[0, 50], known={"r": 0.3}, '
     "exactly=True)", "dsolve"),
    ('sdata.find_where_smallest("x**2 - 4*x + 1", between=[0, 5])', "minimum"),
    ('sdata.find_where_biggest("x * (10 - x)", between=[0, 10])', "maximum"),
    ("sdata.number_grid([[2, 1], [1, 2]])", "Matrix ImmutableMatrix"),
    ("grid.find_determinant(exactly=True)", "det"),
    ("grid.take_inverse(exactly=True)", "inv"),
    ("grid.find_eigenvalues(exactly=True)", "eigenvals"),
    ("grid.find_null_space(exactly=True)", "nullspace"),
    ("grid.solve_for([5, 10], exactly=True), on a grid of 2 rows", "LUsolve solve_least_squares"),
    ("numbers.show_as_fraction()", "Rational"),
    ('sdata.formula("sqrt(k**2)", letters_are={"k": "positive"})', "assumptions refine Q"),
    ("numbers.find_prime_factors() (on numbers = sdata.number_list([12, 35]))", "factorint"),
    ('sdata.formula("x**2 + 1"), then formula.show_as_code("sympy tree")', "srepr"),
    # families for 100 %, batches 11 and 13 (approved by Manish 2026-11-28, plan section 2.4)
    ('sdata.polynomial("legendre", degree=3)', "legendre_poly legendre"),
    ('sdata.polynomial("chebyshev", degree=3)', "chebyshevt_poly chebyshevt"),
    ('sdata.polynomial("chebyshev second kind", degree=3)', "chebyshevu_poly chebyshevu"),
    ('sdata.polynomial("hermite", degree=3)', "hermite_poly hermite"),
    ('sdata.polynomial("probabilists hermite", degree=3)', "hermite_prob_poly hermite_prob"),
    ('sdata.polynomial("laguerre", degree=3) (alpha= for the generalized one)',
     "laguerre_poly laguerre assoc_laguerre"),
    ('sdata.polynomial("jacobi", degree=3, alpha=1, beta=2)', "jacobi_poly jacobi"),
    ('sdata.polynomial("gegenbauer", degree=3, alpha=1)', "gegenbauer_poly gegenbauer"),
    ('sdata.polynomial("cyclotomic", degree=6)', "cyclotomic_poly"),
    ('sdata.polynomial("swinnerton-dyer", degree=2)', "swinnerton_dyer_poly"),
    ('sdata.polynomial("symmetric", degree=2, letters=["x", "y", "z"])', "symmetric_poly"),
    ('sdata.polynomial("through points", x=[0, 1, 2], y=[1, 3, 7])', "interpolating_poly"),
    ('sdata.polynomial("bernoulli", degree=3)', "bernoulli"),
    ('sdata.polynomial("euler", degree=3)', "euler"),
    ('sdata.polynomial("from numbers", numbers=[1, 0, -2]): a polynomial as a formula; on a formula, '
     'formula.find_fact("coefficients") gives its coefficients', "Poly PurePoly poly"),
    ('sdata.polynomial("from numbers", numbers=sdata.make_random_numbers(how_many=4, between=[-5, 5], '
     "whole_numbers=True, with_seed=1))", "random_poly"),
    ('sdata.number_grid(kind="rotation", axis="x", by_degrees=30) (a counterclockwise turn; axis="y", "z" for '
     "rot_ccw_axis2, rot_ccw_axis3)", "rot_ccw_axis1 rot_ccw_axis2 rot_ccw_axis3"),
    ('sdata.number_grid(kind="rotation", axis="x", by_degrees=-30): SymPy rot_axis1 turns the frame, the other way '
     "round from a point (axis=\"y\", \"z\" for rot_axis2, rot_axis3)", "rot_axis1 rot_axis2 rot_axis3"),
    ('sdata.number_grid(kind="identity", size=3)', "eye"),
    ('sdata.number_grid([1, 2, 3], kind="diagonal")', "diag"),
]


# families for 100 %, batches 22-23 (plan section 2.10, approved by Manish 2026-11-28, G11 and G14): SymPy's
# polynomial algebra, simplifiers and expand steps, each to the formula word and option value that runs it; SymPy's
# names in formula text (made from _formula_names.py); and the SymPy areas left to SymPy (sets, logic, geometry,
# tensors, number transforms), which point to the hand-over.
_HAND_OVER = "formula.as_sympy() hands the formula to SymPy, where SymPy's"
_SYMPY_POLYNOMIALS = [
    ('sdata.formula("x**3 - 2*x**2 - x + 2"), then formula.find_roots(): every root exactly, with how many times it '
     "repeats (SymPy's CRootOf for a root without a formula in roots)",
     "all_roots rootof RootOf CRootOf ComplexRootOf"),
    ('sdata.formula("x**5 - x + 1"), then formula.find_roots(real_only=True)', "real_roots"),
    ('sdata.formula("2*x**3 - 3*x**2 - 2*x + 3"), then formula.find_roots(fractions_only=True)', "ground_roots"),
    ('sdata.formula("x**3 - 2"), then formula.find_roots(exactly=False) (decimals)', "nroots"),
    ('sdata.formula("x**3 - 2*x**2 - x + 2"), then formula.find_roots(show="count") (between=[0, 3] for a range)',
     "count_roots"),
    ('sdata.formula("x**2 - 2"), then formula.find_roots(show="intervals", within=0.001)',
     "intervals isolate refine_root"),
    ('sdata.formula("x**3*y + x*y**2 + 1"), then formula.find_degree() (the total degree with several letters)',
     "degree total_degree"),
    ('sdata.formula("x**3*y + x*y**2 + 1"), then formula.find_degree(for_letter=["x", "y"])', "degree_list"),
    ('sdata.formula("x**3 - 2*x + 5"), then formula.divide_by("x - 1")', "div"),
    ('sdata.formula("x**3 - 2*x + 5"), then formula.divide_by("x - 1", show="quotient")', "quo"),
    ('sdata.formula("x**3 - 2*x + 5"), then formula.divide_by("x - 1", show="remainder")', "rem"),
    ('sdata.formula("x**3 - 2*x + 5"), then formula.divide_by("2*x - 1", without_fractions=True) (show= for one '
     "part)", "pdiv pquo prem"),
    ('sdata.formula("x**3 - 1"), then formula.divide_by("x - 1", with_no_remainder=True)', "exquo pexquo"),
    ('sdata.formula("x**2 + 2*x + 1"), then formula.find_common_factor_with("x**2 - 1")', "gcd"),
    ('sdata.formula("x**2 + 2*x + 1"), then formula.find_common_factor_with(["x**2 - 1", "x**3 + 1"])', "gcd_list"),
    ('sdata.formula("x**2 + 2*x + 1"), then formula.find_common_factor_with("x**2 - 1", show="common factor and the '
     'rest")', "cofactors"),
    ('sdata.formula("x**2 - 1"), then formula.find_common_factor_with("x**2 + 3*x + 2", show="combination")',
     "gcdex"),
    ('sdata.formula("x**2 - 1"), then formula.find_common_factor_with("x**2 + 3*x + 2", show="half combination")',
     "half_gcdex"),
    ('sdata.formula("x**2 + 2*x + 1"), then formula.find_common_multiple_with("x**2 - 1") (a list for several)',
     "lcm lcm_list"),
    ('sdata.formula("1/x + 1/(x + 1)"), then formula.turn_into_one_fraction()', "together"),
    ('sdata.formula("(x + 1)/(x - 2)"), then top, bottom = formula.split_into_top_and_bottom()',
     "fraction numer denom"),
    ('sdata.formula("(x + 1)**2 + sin(x + 1)"), then formula.find_repeated_parts()', "cse"),
    ('sdata.formula("(3*x + 5) / ((x + 1)*(x + 2))"), then formula.turn_into_partial_fractions()',
     "apart_list assemble_partfrac_list"),
    ('sdata.formula("x**2 - 3*x + 1"), then formula.find_fact("discriminant")', "discriminant"),
    ('sdata.formula("x**2 - 3*x + 1"), then formula.find_fact("resultant", other="x - 1")', "resultant"),
    ('sdata.formula("x**2 - 3*x + 1"), then formula.find_fact("subresultants", other="x - 1")', "subresultants"),
    ('sdata.formula("x**2*y - 1"), then formula.find_fact("groebner basis", other=["x*y - 1"])',
     "groebner GroebnerBasis"),
    ('sdata.formula("sqrt(2) + sqrt(3)"), then formula.find_fact("minimal polynomial")', "minimal_polynomial minpoly"),
    ('sdata.formula("x**2 - 3*x + 1"), then formula.find_fact("galois group")', "galois_group"),
    ('sdata.formula("x**2 - 3*x + 1"), then formula.find_fact("sturm sequence")', "sturm"),
    ('sdata.formula("x**2 - 3*x + 1"), then formula.find_fact("viete formulas")', "viete"),
    ('sdata.formula("3*x**2 - 3*x + 1"), then formula.find_fact("leading coefficient")', "LC"),
    ('sdata.formula("x**2 - 3*x + 1"), then formula.find_fact("leading term")', "LT"),
    ('sdata.formula("x**2 + y**2"), then formula.find_fact("symmetric form")', "symmetrize"),
    ('sdata.formula("6*x**2 + 4"), then formula.find_fact("number factor")', "content"),
    ('sdata.formula("6*x**2 + 4"), then formula.find_fact("without number factor")', "primitive"),
    ('sdata.formula("2*x**2 - 2"), then formula.find_fact("factors")', "factor_list"),
    ('sdata.formula("(x - 1)**2*(x + 1)"), then formula.find_fact("repeated factors")', "sqf_list"),
    ('sdata.formula("x**4 - 1"), then formula.find_fact("square-free part")', "sqf_part"),
    ('sdata.formula("x**3 - x"), then formula.find_fact("factorial factors") (SymPy gff itself is not written for '
     "letters)", "gff_list gff"),
    ('sdata.formula("2*x**2 + 4"), then formula.find_fact("divided by leading coefficient")', "monic"),
    ('sdata.formula("x**4 + 2*x**2 + 1"), then formula.find_fact("parts it is made of")', "decompose"),
    ('sdata.formula("x**2 - 3*x + 1"), then formula.find_fact("put into", other="x + 1")', "compose"),
    ('sdata.formula("x"), then formula.find_fact("inverse modulo", other="x**2 + 1")', "invert"),
    ('sdata.formula("5*x + 7"), then formula.find_fact("coefficients modulo", other=3)', "trunc"),
    ('sdata.formula("x**2 - 3*x + 1"), then formula.find_fact("powers of roots", power=2)', "nth_power_roots_poly"),
    ('sdata.formula("factorial(k)"), then formula.find_fact("term ratio")', "hypersimp"),
    ('sdata.formula("x**2 + 1"), then formula.find_fact("remainder by several", other=["x - 1"])', "reduced"),
    ('sdata.formula("x**2 - 3*x + 1") is the polynomial itself; formula.find_fact("coefficients") gives its '
     "coefficients", "poly_from_expr"),
    # make_simpler(by=), turn_into_sum(by=), turn_into_product(by=)
    ('sdata.formula("sin(x)**2 + cos(x)**2"), then formula.make_simpler(by="trig functions")', "trigsimp"),
    ('sdata.formula("exp(x) + exp(-x)"), then formula.make_simpler(by="exponentials and trig")', "exptrigsimp"),
    ('sdata.formula("sin(x)**4 - cos(x)**4"), then formula.make_simpler(by="trig rules")', "fu FU"),
    ('sdata.formula("x**a * x**b"), then formula.make_simpler(by="powers")', "powsimp"),
    ('sdata.formula("(x**a)**b"), then formula.make_simpler(by="powers of powers")', "powdenest"),
    ('sdata.formula("log(x) + log(y)", letters_are={"x": "positive", "y": "positive"}), then '
     'formula.make_simpler(by="logs")', "logcombine"),
    ('sdata.formula("(x**2 - 1)/(x - 1) + 1/x"), then formula.make_simpler(by="fractions")', "ratsimp"),
    ('sdata.formula("(x**2 - 1)/(x - 1)"), then formula.make_simpler(by="common factors")', "cancel"),
    ('sdata.formula("1/(1 + sqrt(2))"), then formula.make_simpler(by="roots in the bottom")', "radsimp"),
    ('sdata.formula("sqrt(5 + 2*sqrt(6))"), then formula.make_simpler(by="nested roots")', "sqrtdenest"),
    ('sdata.formula("gamma(x + 1)/gamma(x)"), then formula.make_simpler(by="gamma functions")', "gammasimp"),
    ('sdata.formula("factorial(n + 1)/factorial(n)"), then formula.make_simpler(by="factorials")', "combsimp"),
    ('sdata.formula("besselJ(x, 1) + besselJ(x, 3)"), then formula.make_simpler(by="bessel functions")',
     "besselsimp"),
    ('sdata.formula("hyper((1, 1), (2,), x)"), then formula.make_simpler(by="hypergeometric functions")',
     "hyperexpand"),
    ('sdata.formula("KroneckerDelta(a, b)**2"), then formula.make_simpler(by="kronecker deltas")', "kroneckersimp"),
    ('sdata.formula("-(x - 1)"), then formula.make_simpler(by="signs")', "signsimp"),
    (_HAND_OVER + " collect_const works (SymPy writes its answer unevaluated, so simplydata leaves it to SymPy; "
     'formula.group_by_powers_of("x") gathers terms by a letter)', "collect_const"),
    ('sdata.formula("x*y + x"), then formula.make_simpler(by="letters apart")', "separatevars"),
    ('sdata.formula("Piecewise((x, x > 0), (0, True)) + 1"), then formula.make_simpler(by="conditions")',
     "piecewise_fold"),
    (_HAND_OVER + " piecewise_exclusive works (it rewrites the conditions of a Piecewise so they never overlap)",
     "piecewise_exclusive"),
    ('sdata.formula("0.5*x + 0.25"), then formula.make_simpler(by="decimals as fractions")', "nsimplify"),
    ('sdata.formula("a*x**2 + b*x**2 + a*x - x"), then formula.group_by_powers_of("x")', "rcollect"),
    ('sdata.formula("sqrt(x**2)", letters_are={"x": "positive"}) says what a letter is', "posify"),
    ('sdata.formula("log(x*y)", letters_are={"x": "positive", "y": "positive"}), then '
     'formula.turn_into_sum(by="logs")', "expand_log"),
    ('sdata.formula("sin(a + b)"), then formula.turn_into_sum(by="trig functions")', "expand_trig"),
    ('sdata.formula("x**(a + b)"), then formula.turn_into_sum(by="powers")', "expand_power_exp"),
    ('sdata.formula("(x*y)**a", letters_are={"x": "positive", "y": "positive"}), then '
     'formula.turn_into_sum(by="power of a product")', "expand_power_base"),
    ('sdata.formula("x*(y + 1)*(x + 1)"), then formula.turn_into_sum(by="products")', "expand_mul"),
    ('sdata.formula("(x + y)**3"), then formula.turn_into_sum(by="powers of sums")', "expand_multinomial"),
    ('sdata.formula("exp(x)"), then formula.turn_into_sum(by="real and imaginary parts")', "expand_complex"),
    ('sdata.formula("gamma(x + 1)"), then formula.turn_into_sum(by="special functions")', "expand_func"),
    ('sdata.formula("2*x + 4*x*y"), then formula.turn_into_product(by="common factors")', "factor_terms"),
    ('sdata.formula("x/2 + x**2/4"), then formula.turn_into_product(by="common factors over one fraction")',
     "gcd_terms"),
    ('sdata.formula("x**3 + x**2"), then formula.turn_into_product(by="common power of letters")', "terms_gcd"),
    ('sdata.formula("x**3 - x**2 - x + 1"), then formula.turn_into_product(by="repeated factors")', "sqf"),
    ('sdata.formula("x**3 + 2*x + 1"), then formula.turn_into_product(by="nested") (Horner form)', "horner"),
    # SymPy's own names that formula text writes another way
    ('sdata.formula("x**(1/3)"): the cbrt of SymPy is the principal cube root x**(1/3); numbers.take_cube_root() gives '
     "the real cube root of numbers, also below 0", "cbrt"),
    ("numbers.take_cube_root() gives the real cube root of numbers, also below 0; other real roots: " + _HAND_OVER
     + " real_root works", "real_root"),
    ('sdata.formula("x"): a formula of a letter is the letter itself (the Id of SymPy is the identity function)', "Id"),
    ("sdata.number_grid([[1, 2], [3, 4]]), then grid.swap_rows_and_columns(); for formulas of matrices, "
     + _HAND_OVER + " transpose and adjoint work", "transpose adjoint"),
    ('table.find_values_at("population", at={"year": [2001, 2003]}, joined_by="smooth curve"), on a table; '
     "spline formulas themselves: " + _HAND_OVER + " bspline_basis works",
     "bspline_basis bspline_basis_set interpolating_spline"),
    # the polynomial makers (legendre_poly, chebyshevt_poly ...) point to sdata.polynomial in the list above, and
    # formula text writes legendre(3, x) with the maths family (_maths_functions.py)
    ('sdata.find_zeros_of("bessel J", how_many=5) gives the zeros of the ordinary Bessel functions; for the zeros of '
     "the spherical ones, " + _HAND_OVER + " jn_zeros works", "jn_zeros"),
    ('sdata.polynomial("jacobi", degree=3, alpha=1, beta=2) gives the Jacobi polynomial; the normalized one: '
     + _HAND_OVER + " jacobi_normalized works", "jacobi_normalized"),
    ('sdata.polynomial("symmetric", degree=2, letters=["x", "y", "z"]) makes one kind of polynomial in several '
     "letters; the list of all monomials up to a degree: " + _HAND_OVER + " itermonomials works", "itermonomials"),
    ('sdata.polynomial("through points", x=[0, 1, 2], y=[1, 3, 7]) gives the polynomial through points; a fraction '
     "of two polynomials through points: " + _HAND_OVER + " rational_interpolate works", "rational_interpolate"),
    (_HAND_OVER + " carmichael works (SymPy's old class for Carmichael numbers; its is_carmichael tests a number)",
     "carmichael"),
    (_HAND_OVER + " Riemann-surface tools work (simplydata keeps formulas on the ordinary complex numbers)",
     "exp_polar periodic_argument polar_lift polarify principal_branch unbranched_argument unpolarify"),
    (_HAND_OVER + " polynomial machinery works (domains, rings, fields, monomial orders and their errors): "
     "simplydata's polynomial words choose them by themselves",
     "AlgebraicField CC ComplexField Domain EX EXRAW ExpressionDomain FF FF_gmpy FF_python FiniteField FractionField "
     "GF GMPYFiniteField GMPYIntegerRing GMPYRationalField IntegerRing PolynomialRing PythonFiniteField "
     "PythonIntegerRing QQ QQ_I QQ_gmpy QQ_python RR RationalField RealField ZZ ZZ_I ZZ_gmpy ZZ_python Monomial "
     "Options construct_domain field ring sfield sring vfield vring xfield xring grevlex grlex igrevlex igrlex ilex "
     "lex "
     "parallel_poly_from_expr RootSum is_zero_dimensional sqf_norm field_isomorphism prime_decomp prime_valuation "
     "primitive_element to_number_field round_two hypersimilar ratsimpmodprime EPath epath CoercionFailed "
     "ComputationFailed EvaluationFailed ExactQuotientFailed ExtraneousFactors GeneratorsNeeded HeuristicGCDFailed "
     "HomomorphismFailed IsomorphismFailed NotAlgebraic NotInvertible NotReversible OperationNotSupported "
     "PolificationFailed PolynomialDivisionFailed RefinementFailed UnificationFailed"),
    # G11 (approved by Manish 2026-11-28): areas left to SymPy
    (_HAND_OVER + " sets work (simplydata leaves sets to SymPy; sdata.solve(..., exactly=True) writes the answers "
     "of rules as ranges)",
     "Complement ComplexRegion Complexes ConditionSet Contains DisjointUnion EmptySet FiniteSet ImageSet Integers "
     "Intersection Interval Naturals Naturals0 OmegaPower Ordinal PowerSet ProductSet Range Rationals Reals Set "
     "SymmetricDifference Union UniversalSet imageset ord0"),
    (_HAND_OVER + " logic works (simplydata leaves logic formulas to SymPy; numbers.turn_into_yes_or_no(...) makes "
     "yes or no values of numbers)",
     "And Equivalent ITE Implies Nand Nor Not Or POSform SOPform Xor bool_map false satisfiable simplify_logic "
     "to_cnf to_dnf to_nnf true"),
    (_HAND_OVER + " geometry works (simplydata leaves points, lines and shapes to SymPy; "
     'table.find_fence_around(x="east", y="north") finds the fence around points of a table)',
     "Circle Curve Ellipse Line Line2D Line3D Parabola Plane Point Point2D Point3D Polygon Ray Ray2D Ray3D "
     "RegularPolygon Segment Segment2D Segment3D Triangle are_similar centroid closest_points convex_hull "
     "farthest_points intersection"),
    (_HAND_OVER + " tensors and indexed arrays work (simplydata leaves them to SymPy; sdata.number_block(...) holds "
     "numbers in three directions)",
     "DenseNDimArray Idx ImmutableDenseNDimArray ImmutableSparseNDimArray Indexed IndexedBase MutableDenseNDimArray "
     "MutableSparseNDimArray NDimArray SparseNDimArray derive_by_array get_contraction_structure get_indices "
     "permutedims tensorcontraction tensordiagonal tensorproduct shape"),
    (_HAND_OVER + " number transforms and quaternions work (simplydata leaves them to SymPy; "
     "numbers.take_fourier_transform() is the Fourier transform of numbers)",
     "Quaternion fft ntt intt fwht ifwht mobius_transform inverse_mobius_transform covering_product "
     "intersecting_product"),
    ("numbers.convolve_with([1, 2, 1])", "convolution"),
]


def _sympy_formula_names() -> list:
    from ._formula_names import pointer_groups

    return pointer_groups()


# families for 100 %, batches 24-26 (plan section 2.10, approved by Manish 2026-11-28, G11, G13 and G15): SymPy's
# calculus checks, series, solvers, transforms, printers, number theory, ways and matrices, each to the simplydata
# word and option that runs it; the matrix expressions and other machinery point to the hand-over.
_GRID_HAND_OVER = ("formula.as_sympy() hands the formula to SymPy (and as_sympy on an exact grid, "
                   "sdata.number_grid(..., exactly=True), hands its SymPy Matrix), where SymPy's")
_SYMPY_CALCULUS = [
    # transforms (F40)
    ('sdata.formula("exp(-2*t)"), then formula.take_transform("laplace")', "laplace_transform LaplaceTransform"),
    ('sdata.formula("1/(s + 2)"), then formula.take_transform("inverse laplace")',
     "inverse_laplace_transform InverseLaplaceTransform"),
    ('sdata.formula("exp(-x**2)"), then formula.take_transform("fourier")', "fourier_transform FourierTransform"),
    ('sdata.formula("exp(-k**2)"), then formula.take_transform("inverse fourier")',
     "inverse_fourier_transform InverseFourierTransform"),
    ('sdata.formula("exp(-x)"), then formula.take_transform("mellin")', "mellin_transform MellinTransform"),
    ('sdata.formula("gamma(s)"), then formula.take_transform("inverse mellin", between=[0, "infinity"])',
     "inverse_mellin_transform InverseMellinTransform"),
    ('sdata.formula("exp(-x)"), then formula.take_transform("sine")', "sine_transform SineTransform"),
    ('sdata.formula("exp(-k)"), then formula.take_transform("inverse sine")',
     "inverse_sine_transform InverseSineTransform"),
    ('sdata.formula("exp(-x)"), then formula.take_transform("cosine")', "cosine_transform CosineTransform"),
    ('sdata.formula("exp(-k)"), then formula.take_transform("inverse cosine")',
     "inverse_cosine_transform InverseCosineTransform"),
    ('sdata.formula("exp(-r)"), then formula.take_transform("hankel", order=0)', "hankel_transform HankelTransform"),
    ('sdata.formula("exp(-k)"), then formula.take_transform("inverse hankel", order=0)',
     "inverse_hankel_transform InverseHankelTransform"),
    ('sdata.find_path_over_time("d2y/dt2 = -y", at_start={"y": 1, "dy/dt": 0}, between=[0, 10], exactly=True) '
     "solves the equation with its starting values (SymPy dsolve); formula.take_transform(\"laplace\") gives each "
     "transform", "laplace_correspondence laplace_initial_conds"),
    ('sdata.formula("x**2 + y**2"), then formula.find_area_along_path(path="x = cos(t), y = sin(t)", '
     'between=[0, "2*pi"])', "line_integrate"),
    # book gaps, batch D (2026-12-19)
    ('sdata.formula("x**2"), then formula.find_length_of_curve(between=[0, 1])', "arclength arc_length curve_length"),
    (_HAND_OVER + " singularityintegrate works (simplydata's formulas have no singularity functions; "
     "formula.find_area_formula() integrates the others)", "singularityintegrate"),
    # calculus checks (F45)
    ('sdata.formula("x**3"), then formula.check_if_always("rising", between=[-1, 1])', "is_increasing"),
    ('sdata.formula("-x**3"), then formula.check_if_always("falling")', "is_decreasing"),
    ('sdata.formula("exp(x)"), then formula.check_if_always("strictly rising")', "is_strictly_increasing"),
    ('sdata.formula("exp(-x)"), then formula.check_if_always("strictly falling")', "is_strictly_decreasing"),
    ('sdata.formula("x**3 + x"), then formula.check_if_always("one way only")', "is_monotonic"),
    ('sdata.formula("x**2"), then formula.check_if_always("bending up")', "is_convex"),
    ('sdata.formula("x**3 - 3*x"), then formula.find_turning_points()', "stationary_points"),
    ('sdata.formula("1/(x**2 - 1)"), then formula.find_where_undefined()', "singularities"),
    ('sdata.formula("sin(2*x)"), then formula.find_period()', "periodicity"),
    ('sdata.formula("x**2"), then formula.find_slope_formula(step="h") (a forward difference)',
     "differentiate_finite"),
    ('sdata.formula("n**2"), then formula.find_slope_formula(step=1): the step between neighbouring terms',
     "difference_delta"),
    (_HAND_OVER + " finite_diff_weights and apply_finite_diff work (the weights of finite-difference formulas)",
     "finite_diff_weights apply_finite_diff"),
    (_HAND_OVER + " euler_equations works (the Euler-Lagrange equations of a Lagrangian; "
     "formula.find_slope_formula() takes each slope)", "euler_equations"),
    ('formula.find_limit_as("x", goes_to=...) says when the formula keeps swinging and has no limit, as '
     "sdata.formula(\"sin(1/x)\") does at 0 (SymPy's AccumBounds)", "AccumBounds"),
    (_HAND_OVER + " not_empty_in works (sdata.solve(\"...\", exactly=True) with rules gives where a formula is "
     "defined and true)", "not_empty_in"),
    # series (F37)
    ('sdata.formula("x"), then formula.find_fourier_series(between=["-pi", "pi"])', "fourier_series"),
    ('sdata.formula("exp(x)/x**3"), then formula.find_residue_at(0)', "residue"),
    ('sdata.formula("n**2"), then formula.list_terms(between=[1, 10])',
     "sequence SeqFormula SeqPer SeqAdd SeqMul EmptySequence"),
    ('sdata.find_product_of_series("k/(k + 1)", between=[1, "n"])', "product Product"),
    ('sdata.formula("exp(x)"), then formula.find_taylor_series(all_terms=True)', "fps"),
    ('sdata.formula("(-1)**n/n"), then formula.find_limit_as("n", goes_to="infinity", whole_numbers_only=True)',
     "limit_seq"),
    ('sdata.formula("sin(x) / x"), then formula.find_limit_as("x", goes_to="infinity") (SymPy limit uses the '
     "Gruntz algorithm)", "gruntz"),
    ('sdata.formula("sin(x)"), then formula.find_taylor_series(around=0, up_to_power=4) leaves out the rest, '
     "which SymPy writes O(x**5)", "O Order"),
    (_HAND_OVER + " approximants works (rational approximants of a list of numbers; "
     "formula.find_taylor_series() gives a series)", "approximants"),
    # solving (F39)
    ('sdata.check_solution("x**2 = 4", "x = 2")', "checksol"),
    ('sdata.check_solution("dy/dx = y", "y = 3*exp(x)")', "checkodesol"),
    ('sdata.check_solution("du/dx + du/dy = 0", "u = (x - y)**2")', "checkpdesol"),
    ('sdata.solve("x**2 + y**2 = 25", exactly=True, whole_numbers_only=True)', "diophantine"),
    ('sdata.solve("a(n + 2) = a(n + 1) + a(n)", exactly=True, at_start={0: 0, 1: 1})',
     "rsolve rsolve_hyper rsolve_poly rsolve_ratio"),
    ('sdata.solve("du/dx + 2*du/dy = 0", exactly=True)', "pdsolve"),
    ('sdata.solve(["x + y = 3", "x - y = 1"], exactly=True) (SymPy solve chooses its own method)',
     "solve_linear solve_linear_system solve_linear_system_LU solve_poly_system solve_triangulated "
     "solve_undetermined_coeffs substitution factor_system linear_eq_to_matrix"),
    ('sdata.solve("abs(x - 1) < 2", exactly=True) (rules give ranges, SymPy solveset and reduce_inequalities)',
     "reduce_abs_inequalities reduce_abs_inequality solve_rational_inequalities"),
    ("grid.find_determinant(exactly=True) and grid.take_inverse(exactly=True)", "det_quick inv_quick"),
    (_HAND_OVER + " ODE and PDE tools work (classify_ode lists the methods dsolve could use; "
     "sdata.find_path_over_time(..., exactly=True) and sdata.solve(..., exactly=True) choose one by themselves)",
     "classify_ode classify_pde ode_order homogeneous_order pde_separate pde_separate_add pde_separate_mul"),
    ('sdata.formula("sin(x**2)"), then formula.find_repeated_parts(); the functions a formula is made of: '
     + _HAND_OVER + " decompogen works", "decompogen"),
    # printers (F41)
    ('sdata.formula("sin(x)**2"), then formula.show_as_code("c")', "ccode print_ccode"),
    ('sdata.formula("sin(x)**2"), then formula.show_as_code("c++")', "cxxcode"),
    ('sdata.formula("sin(x)**2"), then formula.show_as_code("fortran")', "fcode print_fcode"),
    ('sdata.formula("sin(x)**2"), then formula.show_as_code("glsl")', "glsl_code print_glsl"),
    ('sdata.formula("sin(x)**2"), then formula.show_as_code("javascript")', "jscode print_jscode"),
    ('sdata.formula("sin(x)**2"), then formula.show_as_code("julia")', "julia_code"),
    ('sdata.formula("sin(x)**2"), then formula.show_as_code("maple")', "maple_code print_maple_code"),
    ('sdata.formula("sin(x)**2"), then formula.show_as_code("mathematica")', "mathematica_code"),
    ('sdata.formula("sin(x)**2"), then formula.show_as_code("mathml")', "mathml print_mathml"),
    ('sdata.formula("sin(x)**2"), then formula.show_as_code("octave") (MATLAB too)', "octave_code"),
    ('sdata.formula("sin(x)**2"), then formula.show_as_code("python")', "pycode"),
    ('sdata.formula("sin(x)**2"), then formula.show_as_code("r")', "rcode print_rcode"),
    ('sdata.formula("sin(x)**2"), then formula.show_as_code("rust")', "rust_code"),
    ('sdata.formula("sin(x)**2"), then formula.show_as_code("smt-lib")', "smtlib_code"),
    ('sdata.formula("sin(x)**2"), then formula.show_as_code("sympy")', "python print_python"),
    ('sdata.formula("sin(x)**2"), then formula.show_as_code("text")', "sstr sstrrepr StrPrinter"),
    ('sdata.formula("x**2 + 1"), then formula.show_as_tree()', "print_tree"),
    ('sdata.formula("x**2 + 1"), then formula.show_as_tree(as_graphviz=True)', "dotprint"),
    ('sdata.formula("x**2 + 2*x + 1"), then formula.show_as_latex(one_term_per_line=True)', "multiline_latex"),
    ('sdata.formula("x**2"), then formula.show_as_latex()', "print_latex"),
    ('sdata.formula("x**2 + 1"), then print(formula) shows it (in Jupyter a formula is typeset by itself)',
     "pretty_print pprint_use_unicode pprint_try_use_unicode pager_print"),
    (_HAND_OVER + " preview and print_gtk work (they open a window with the typeset formula; "
     "formula.show_as_latex() gives the LaTeX)", "preview print_gtk"),
    ("sdata.table({...}) shows rows and columns; then table.show()", "TableForm"),
    ("formula.find_value_at(x=[0, 1, 2]) gives the values, and chart.draw_curve(formula) draws them; a text plot: "
     + _HAND_OVER + " textplot works", "textplot"),
    # plots (F48): chart words
    ('sdata.formula("x**3 - 3*x"), then chart.draw_curve(formula, between=[-2, 2]); an implicit curve: '
     'sdata.solve("x**2 + y**2 = 1", for_letter="y", exactly=True) gives each branch to draw',
     "plot_implicit"),
    ("sdata.number_list(0, to=6.28, how_many=200), then a table of x(t) and y(t) with table.add_column, then "
     "chart.draw_lines(x=..., y=..., in_row_order=True) (a curve given by t)", "plot_parametric"),
    # number theory (F36 and the whole-number tools of F46)
    ("numbers.check_if_prime() (on numbers = sdata.number_list([2, 9, 11]))", "isprime"),
    ("numbers.find_prime_factors(show=\"different primes\")", "primefactors"),
    ("numbers.find_prime_factors() on a number with a decimal part (0.75 is 3/4)", "factorrat"),
    ("numbers.find_prime_factors() (SymPy factorint uses Pollard's rho and p - 1 methods by itself)",
     "pollard_rho pollard_pm1 factor_cache"),
    ('numbers.find_number_fact("primes up to") (SymPy\'s sieve)', "Sieve sieve primerange"),
    ('numbers.find_number_fact("divisors")', "divisors"),
    ('numbers.find_number_fact("number of divisors")', "divisor_count"),
    ('numbers.find_number_fact("proper divisors")', "proper_divisors"),
    ('numbers.find_number_fact("number of proper divisors")', "proper_divisor_count"),
    ('numbers.find_number_fact("abundance")', "abundance"),
    ('numbers.find_number_fact("perfect")', "is_perfect"),
    ('numbers.find_number_fact("abundant")', "is_abundant"),
    ('numbers.find_number_fact("deficient")', "is_deficient"),
    ('numbers.find_number_fact("amicable with", other=284)', "is_amicable"),
    ('numbers.find_number_fact("carmichael")', "is_carmichael"),
    ('numbers.find_number_fact("mersenne prime")', "is_mersenne_prime"),
    ('numbers.find_number_fact("nth mersenne exponent")', "mersenne_prime_exponent"),
    ('numbers.find_number_fact("perfect power")', "perfect_power"),
    ('numbers.find_number_fact("next prime")', "nextprime"),
    ('numbers.find_number_fact("previous prime") (on numbers = sdata.number_list([10, 20]))', "prevprime"),
    ('numbers.find_number_fact("nth prime")', "prime"),
    ('numbers.find_number_fact("nth composite")', "composite"),
    ('numbers.find_number_fact("number of composites up to")', "compositepi"),
    ('numbers.find_number_fact("primorial")', "primorial"),
    ('numbers.find_number_fact("partitions")', "npartitions"),
    ('numbers.find_number_fact("binomial coefficients")', "binomial_coefficients binomial_coefficients_list"),
    ('numbers.find_number_fact("multinomial coefficients", other=3)', "multinomial_coefficients"),
    ('numbers.find_number_fact("times divisible by", other=2)', "multiplicity"),
    ('numbers.find_number_fact("primitive root") (on numbers = sdata.number_list([7, 11]))', "primitive_root"),
    ('numbers.find_number_fact("primitive root modulo", modulo=7) (on numbers = sdata.number_list([3, 5]))',
     "is_primitive_root"),
    ('numbers.find_number_fact("quadratic residue modulo", modulo=7)', "is_quad_residue"),
    ('numbers.find_number_fact("power residue modulo", modulo=7, power=3)', "is_nthpow_residue"),
    ('numbers.find_number_fact("order modulo", modulo=7) (on numbers = sdata.number_list([2, 3]))', "n_order"),
    ('numbers.find_number_fact("discrete log", modulo=41, base=7)', "discrete_log"),
    ('numbers.find_number_fact("square roots modulo", modulo=13)', "sqrt_mod sqrt_mod_iter"),
    ('numbers.find_number_fact("nth roots modulo", modulo=7, power=3)', "nthroot_mod"),
    ('numbers.find_number_fact("quadratic residues")', "quadratic_residues"),
    ('numbers.find_number_fact("quadratic congruence", modulo=8) on the list [a, b, c] (numbers = '
     "sdata.number_list([1, 0, -1]) for x**2 - 1)", "quadratic_congruence"),
    ('numbers.find_number_fact("inverse modulo", modulo=7) (on numbers = sdata.number_list([2, 3]))', "mod_inverse"),
    ('numbers.find_number_fact("whole nth root", power=2)', "integer_nthroot"),
    ('numbers.find_number_fact("whole log", base=2)', "integer_log"),
    ('numbers.find_number_fact("number of digits")', "num_digits"),
    ('numbers.find_number_fact("trailing zero bits")', "trailing"),
    ('numbers.find_number_fact("greatest common divisor") of the whole list', "igcd"),
    ('numbers.find_number_fact("least common multiple") of the whole list', "ilcm"),
    ('numbers.find_number_fact("continued fraction")', "continued_fraction continued_fraction_iterator"),
    ('numbers.find_number_fact("continued fraction convergents")', "continued_fraction_convergents"),
    ('numbers.find_number_fact("number from continued fraction") of the whole list', "continued_fraction_reduce"),
    ('numbers.find_number_fact("periodic continued fraction") of the list [p, q, d] (numbers = '
     "sdata.number_list([0, 1, 2]) for sqrt(2))", "continued_fraction_periodic"),
    ('numbers.find_number_fact("egyptian fraction") (on numbers = sdata.number_list([0.75, 0.4]))',
     "egyptian_fraction"),
    (_HAND_OVER + " cycle_length and randprime work (simplydata's random numbers come from NumPy with a seed: "
     "sdata.make_random_numbers(how_many=10, with_seed=1))", "cycle_length randprime"),
    # ways (F49)
    ('sdata.list_ways_to_choose(2, out_of=["A", "B", "C", "D"])', "subsets"),
    ('sdata.list_ways_to_order(2, out_of=["A", "B", "C"])', "variations"),
    ('sdata.list_ways_to_choose(one_from_each=[["red", "blue"], ["S", "M"]])', "cartes"),
    ('sdata.formula("sqrt(x**2)", letters_are={"x": "positive"}) says what a letter is', "ask assuming"),
    # matrices (F33)
    ('sdata.number_grid([[1, "1/3"], ["a", 2]], exactly=True): an exact grid, with letters',
     "MutableDenseMatrix MutableMatrix ImmutableDenseMatrix MatrixBase"),
    ('sdata.number_grid([[1, "1/3"], ["a", 2]], exactly=True), then grid.find_determinant()', "Determinant"),
    ('sdata.number_grid([[2, 1], [1, 2]], exactly=True), then grid.take_inverse()', "Inverse"),
    ('sdata.number_grid([[1, 2], [3, 4]], exactly=True), then grid.swap_rows_and_columns()', "Transpose"),
    ("grid.find_permanent()", "Permanent per"),
    ("grid.make_columns_orthogonal()", "GramSchmidt"),
    ('sdata.formula("x**2*y + y**3"), then formula.find_hessian()', "hessian"),
    ('sdata.formula("exp(x)"), then formula.find_wronskian(["exp(2*x)"])', "wronskian"),
    ('sdata.formula("2**n"), then formula.find_wronskian(["3**n"], whole_numbers_only=True)', "casoratian"),
    ("grid.as_numpy() gives the grid's numbers to NumPy (an exact grid gives a grid of decimals first with its "
     "find_value_at)", "matrix2numpy list2numpy"),
    ("sdata.number_grid([[1, 2], [3, 4]]), then grid.times(grid) multiplies two grids cell by cell",
     "HadamardProduct hadamard_product matrix_multiply_elementwise"),
    ("grid.raise_to_power(2) raises each cell", "HadamardPower"),
    # the matrix makers that have simplydata words (eye, diag and the rotations point to number_grid(kind=...) in
    # _SYMPY above); the matrix expressions and the rest point to the hand-over
    ('sdata.number_grid(kind="identity", size=3) (a grid of numbers; SymPy Identity is a symbol for one)',
     "Identity"),
    ('sdata.number_grid([1, 2, 3], kind="diagonal") (a grid of numbers)', "DiagMatrix DiagonalMatrix"),
    ('sdata.number_grid(kind="blocks", of=[[first, second], [third, fourth]])', "BlockMatrix"),
    ('sdata.number_grid(kind="block diagonal", of=[first, second])', "BlockDiagMatrix"),
    ('grid.get_part("diagonal") gives the numbers on a diagonal; grid.get_part("diagonal").find_total() is the trace',
     "Trace trace DiagonalOf"),
    ('sdata.number_grid([4, 1, 0], kind="diagonal") + sdata.number_grid([1, 1], kind="diagonal", shifted_by=1): a '
     'banded grid from its diagonals; grid.check_if_grid_is("banded") checks one', "banded"),
    ("sdata.make_random_numbers(rows=3, columns=3, between=[0, 9], whole_numbers=True, with_seed=1): a random grid",
     "randMatrix"),
    ("numbers.make_pair_table_with(other) gives the products of two lists; for grids, "
     + _GRID_HAND_OVER + " kronecker_product works", "kronecker_product KroneckerProduct"),
    (_GRID_HAND_OVER + " matrix expressions work (symbols for whole grids and their sums, products and slices); "
     "simplydata's exact grid holds the cells themselves",
     "DeferredVector DotProduct FunctionMatrix ImmutableSparseMatrix MatAdd MatMul MatPow MatrixExpr MatrixPermute "
     "MatrixSlice MatrixSymbol MutableSparseMatrix OneMatrix PermutationMatrix SparseMatrix ZeroMatrix "
     "block_collapse blockcut diagonalize_vector jordan_cell matrix_symbols rot_givens symarray"),
]
_SYMPY += _SYMPY_POLYNOMIALS + _sympy_formula_names() + _SYMPY_CALCULUS


# so.<name> and seaborn.objects.<name>: seaborn's objects interface (so.Plot with marks, stats, moves and scales), the
# audit of seaborn 0.13.2 (2026-11-28). A Plot method or a name that is a chart word itself (save, show) explains the
# chart word.
_SEABORN_OBJECTS = [
    ("sdata.chart(table): a chart of a table; every step comes after it, as the Plot methods do", "Plot"),
    ('chart.draw_dots(x="hours", y="marks")', "Dot Dots"),
    ('chart.draw_dots(x="hours", y="marks"), then chart.fit_line(): each draw word adds one more layer', "add"),
    ('chart.draw_lines(x="month", y="temperature", colour="city")', "Line Lines"),
    ('chart.draw_lines(x="hours", y="marks", in_row_order=True): the points joined in the order of the rows',
     "Path Paths"),
    ('chart.draw_dots(x="class", y="marks", show="average", move_layer_by=0.2)', "Shift"),
    ('chart.draw_dashes(x="class", y="marks")', "Dash"),
    ('chart.draw_bars(x="class", y="marks")', "Bar Bars Agg"),
    ('chart.draw_area(x="month", y="rain", colour="city")', "Area"),
    ('chart.draw_band(x="month", between=["lowest", "highest"])', "Band"),
    ('chart.draw_error_bars(of_kind="standard deviation") after a draw word', "Range"),
    ('chart.draw_bars(x="class", y="marks", error="confidence interval")', "Est"),
    ('chart.draw_count_bars(x="class")', "Count"),
    ('chart.draw_histogram(x="marks")', "Hist"),
    ('chart.draw_histogram(x="marks", show="percent") for shares of the whole', "Norm"),
    ('chart.draw_density(x="marks")', "KDE"),
    ('chart.draw_boxes(x="class", y="marks") shows the quartiles of each group', "Perc"),
    ('chart.draw_dots(x="hours", y="marks"), then chart.fit_curve(of_degree=2)', "PolyFit"),
    ('chart.draw_all_dots(x="class", y="marks") spreads the dots of each group a little sideways', "Jitter"),
    ('chart.draw_bars(x="subject", y="marks", colour="class"): the groups stand side by side by themselves', "Dodge"),
    ('chart.draw_bars(x="subject", y="marks", colour="class", stacked=True)', "Stack"),
    ('chart.write_names_on_dots("name") after chart.draw_dots(...)', "Text"),
    ('chart.use_log_scale_x() or chart.use_scale_x("square root") for a number axis', "Continuous"),
    ('chart.order_x("C", "B", "A") for groups on an axis', "Nominal"),
    ('chart.draw_lines(x="time", y="signal"): a column of dates gets a date axis by itself', "Temporal"),
    ('chart.draw_one_chart_for_each_group_in(by="class")', "facet"),
    ('chart.draw_one_chart_for_each_group_in(by="class", same_y=False)', "share"),
    ('sdata.draw_all_pairs(sdata.get_example("marks"), colour="class")', "pair"),
    ('chart.set_size(width=17, height=12, unit="cm")', "layout"),
    ('chart.label_x("Hours"), chart.label_y("Marks") or chart.write_title_on_top("Marks")', "label"),
    ("chart.set_range_x(0, 10) and chart.set_range_y(0, 100)", "limit"),
    ('chart.use_colours("Set2") for the colours, or chart.use_log_scale_y() for an axis', "scale"),
    ('chart.use_style("school")', "theme config"),
    ("chart.as_matplotlib() gives the chart as a matplotlib Figure, for code that needs one", "on plot"),
]

# seaborn's colour helpers and setup functions (owner's decision 2026-11-28: cover all of seaborn), typed with sns.
_SEABORN_MORE = [
    ('sdata.show_colours("deep")', "palplot"),
    ('sdata.pick_colours_with_sliders(kind="brewer")', "choose_colorbrewer_palette"),
    ('sdata.pick_colours_with_sliders(kind="cubehelix")', "choose_cubehelix_palette"),
    ('sdata.pick_colours_with_sliders(kind="dark")', "choose_dark_palette"),
    ('sdata.pick_colours_with_sliders(kind="light")', "choose_light_palette"),
    ('sdata.pick_colours_with_sliders(kind="diverging")', "choose_diverging_palette"),
    ('chart.use_colours("windows blue", "amber", from_colour_list="xkcd")', "xkcd_palette xkcd_rgb"),
    ('chart.use_colours("Mahogany", "Denim", from_colour_list="crayon")', "crayon_palette crayons"),
    ('sdata.change_colour("red", colour_strength_times=0.5)', "desaturate"),
    ('sdata.change_colour("#7a8f99", full_colour_strength=True)', "saturate"),
    ('sdata.change_colour("navy", lightness=0.6)', "set_hls_values"),
    ('chart.use_style("paper", one_letter_colours="seaborn")', "set_color_codes"),
    ('chart.use_style("paper"): each chart starts from simplydata\'s own look, so there is nothing to reset',
     "reset_defaults reset_orig"),
    ('sdata.get_example("marks"): the practice tables are inside simplydata, so nothing is downloaded and there is no '
     "data folder", "get_data_home"),
    ("sdata.help(): seaborn's dogplot is a joke that downloads a photo of a dog from the internet; simplydata "
     "downloads nothing, so it has no such word", "dogplot"),
]


# families for 100 %, batches 27-28 (plan section 4, G21, approved by Manish 2026-11-28): the pointers in bulk for
# every public name the final audit of pandas, Polars, NumPy, SciPy, SymPy and seaborn found without one. Plumbing
# (SymPy's core classes, Polars' memory layout, pandas' options) points to the hand-over with a one-line note.
_PANDAS_HAND_OVER = "table.as_pandas() hands the table to pandas, where"
_POLARS_HAND_OVER = "table.as_polars() hands the table to Polars, where"
_TABLE_FINAL = [
    # arithmetic and comparisons of whole columns
    ('table.add_column("marks_per_hour", "marks / hours"): a formula with + - * / ** // and % works on whole columns',
     "sub subtract mul truediv truncdiv radd rsub rmul rdiv rtruediv rfloordiv rmod rpow rdivmod neg"),
    ('table.keep_rows_where("marks", is_above=50) keeps rows by a comparison (is_below=, is_equal_to=, '
     "is_at_least=, is_at_most=, is_not_equal_to=); a written condition such as \"marks > 50\" works in rules=",
     "eq ne lt le gt ge eq_missing ne_missing is_close"),
    ('table.keep_rows_where("class", is_one_of=["A", "B"]) and the other options join conditions; a written '
     'condition joins them with and, or and not: table.add_group_column("good", rules={"marks > 60 and hours > 6": '
     '"yes"}, otherwise="no")', "and_ or_ xor not_"),
    ('table.add_column("marks_per_hour", "marks / hours"): the formula is written as text', "eval"),
    # empty and special values
    ('table.remove_rows_with_empty_cells_in("price"): simplydata keeps one kind of empty value, so NaN and null '
     'are the same', 'drop_nans'),
    ('table.add_is_empty_column("no_price", from_column="price"): True where the cell is empty; simplydata '
     'keeps one kind of empty value, so NaN and null are the same', 'is_nan'),
    ('table.keep_rows_where("price", is_empty=False) keeps the rows with a value; simplydata keeps one kind of '
     'empty value, so NaN and null are the same', 'is_not_nan'),
    ('table.find_biggest_of("marks") skips empty cells (as nan_max does)', "nan_max"),
    ('table.find_smallest_of("marks") skips empty cells (as nan_min does)', "nan_min"),
    ('table.add_column("usable", "is_a_finite_number(marks)") gives True for a number that is not inf, -inf or '
     "empty (\"not is_infinite\" is the same column with True and False swapped)", "is_finite is_infinite"),
    # the same value again, first and last
    ('table.show_duplicate_rows(columns=["name", "subject"]) shows the rows whose values come again',
     "is_unique is_first_distinct is_last_distinct arg_unique"),
    ('table.count_different_values_in("name") (Polars approx_n_unique counts them roughly; simplydata counts '
     "exactly)", "approx_n_unique"),
    ('table.find_percentile_of("marks", 90) (exactly; Polars approx_quantile estimates it)', "approx_quantile"),
    # positions and order
    ('table.get_column("marks"), then numbers.sort(show="positions"): the positions, from 0, that put the '
     'values in order', 'arg_sort'),
    ('table.add_rolling_column("rank_3", from_column="marks", window=3, show="rank") gives the rank inside each '
     'moving window (window="7 days" with sorted_by= a date for a window of time); table.add_rank_column ranks the '
     "whole column", "rolling_rank rolling_rank_by"),
    ('table.add_row_number_column("number", for_each_group_in="station"), then table.keep_rows_where(...) gives '
     "the row numbers where a condition holds", "arg_true index_of search_sorted lower_bound upper_bound"),
    ('table.sort_by("marks"): Polars set_sorted only marks a column as sorted, which simplydata does not need',
     "set_sorted"),
    # bins
    ('table.add_group_column("result", from_column="marks", cut_at=[60], names=["below 60", "60 or more"]) puts '
     'values into bins (into_equal_groups=4 for bins of the same size)',
     "bin bin_intervals bin_quantiles bin_ranks"),
    # running, rolling and smoothed values
    ('table.add_rolling_column("spread", from_column="signal", weights="exponential", half_life=10, '
     'show="standard deviation", sorted_by="time") (show="variance", "total"; half_life="2 days" weighs by time); the '
     'weighted average itself is table.add_smoothed_column("smooth", from_column="signal", test_method="exponential", '
     'sorted_by="time")', "ewm_std ewm_sum ewm_sum_by ewm_var"),
    ('table.add_rolling_column("skew", from_column="temperature", show="skewness") (show="kurtosis" for the '
     "kurtosis of each window)", "rolling_skew rolling_kurtosis"),
    ('table.add_rolling_column("range_3", from_column="temperature", window=3, by_running=my_range) runs your own '
     "function on each window", "rolling_map"),
    ('table.add_running_column("range_so_far", from_column="sales", by_running=my_range) runs your own function '
     "on the rows so far", "cumulative_eval"),
    ('table.add_running_column("so_far", across=["hours", "marks"], show="total") goes from left to right along '
     'each row, one new column for each (show="product", "smallest", "biggest")',
     "cum_fold cum_reduce cum_sum_horizontal"),
    (_POLARS_HAND_OVER + " folds of your own work; a total across columns is table.add_column(\"both\", \"marks + "
     "hours\")", "fold reduce"),
    ('table.find_each_peak_that("temperature", is_at_least=10) finds the peaks of a column (find_each_dip_that the '
     "dips)", "peak_max peak_min"),
    # bits
    ('table.get_column("marks"), then numbers.work_on_bits("count ones") counts the 1 bits of each whole number',
     "bitwise_count_ones"),
    ('numbers.work_on_bits("count trailing zeros") (or "count zeros", "count leading zeros", "count leading ones", '
     '"count trailing ones"), with numbers = table.get_column("level")', "bitwise_count_zeros bitwise_leading_ones "
     "bitwise_leading_zeros bitwise_trailing_ones bitwise_trailing_zeros"),
    # building and joining columns
    ('table.add_column("year_2", "year") adds a column, the same as pandas assign and Polars with_columns; the order '
     "of steps is the order you write them", "with_columns_seq select_seq replace_column isetitem"),
    ('table.split_column("raw", written_as="json") gives one column for each field of the JSON text in a column; a '
     'record (struct) column splits the same way without written_as=, as Polars unnest', "struct unnest"),
    (_POLARS_HAND_OVER + " packing columns into one record (struct) column works; simplydata keeps one value in each "
     'cell, and joining columns into one text is table.add_column("kind", by_joining_text=["class", "name"], '
     'separator=" ")', "to_struct"),
    ('table.add_column("final", "resit if took_resit else marks") takes a value from one of two columns, row by row, '
     "by a yes or no column", "zip_with"),
    ('table.keep_columns("name", "marks") keeps columns (table.remove_columns(...) leaves some out); Polars '
     "expressions such as col(\"marks\").alias(...) are written as words", "exclude alias name meta inspect"),
    ('table.add_column("share", "marks / total(marks) * 100", for_each_group_in="class") works out a formula within '
     "each group (Polars over)", "over"),
    ('table.add_rows_from(other_table) adds the rows of another table below', "extend extend_constant"),
    ('table.split_into_rows("genes", separator=";") gives each value a row of its own', "repeat repeat_by"),
    ('table.remove_columns("marks")', "drop_in_place pop remove"),
    ('table.get_column_names() lists the columns; table.describe_columns() gives the kind of each',
     "keys schema collect_schema get_column_index"),
    ('table.get_column("marks") gives the values of one column; table.as_list() gives every row',
     "items get_columns iter_columns iter_slices to_frame"),
    ("table.get_row(2) gives one row (counting from 0, as in Python); table.as_list() gives every row",
     "rows rows_by_key new_from_index"),
    ('table.count_rows() for the rows, or table.count_columns() for the columns', "ndim is_empty"),
    ("table.count_rows() is how many values a column has (empty ones too); table.count_empty_cells_in() counts the "
     "empty ones", "size"),
    ("table.keep_first_rows(0) gives an empty table with the same columns (table.make_copy() first keeps the full "
     "table too)", "clear"),
    ("table.swap_rows_and_columns() turns rows into columns; other shapes are left to pandas: table.as_pandas()",
     "reshape squeeze"),
    # second review of numbers-int-2: pandas and Polars classes whose names SymPy uses too
    ('table.add_group_column("result", from_column="marks", cut_at=[60], names=["below 60", "60 or more"]) puts '
     "values into intervals (a pandas Interval is one of them)", "Interval"),
    ('table.add_column("marks_per_hour", "marks / hours"): a Polars expression is written as a word and a formula',
     "Expr"),
    (_POLARS_HAND_OVER + " field works (one field of a struct column; simplydata keeps one value in each cell)",
     "field"),
    ('table.turn_into_dates("date") turns text or numbers into dates', "to_timestamp"),
    # saving and handing over
    ('table.save("results.orc"): the end of the file name chooses the type (also .avro and .xml)',
     "to_orc to_xml write_avro"),
    ('table.as_pandas() or table.as_polars() hands the table to the package that saves it; simplydata has no '
     'word that saves these files (table.save("results.csv") saves .csv, .xlsx, .parquet, .json, .feather, '
     '.dta, .html, .avro, .orc, .xml and .h5)',
     'to_pickle to_iceberg write_delta write_iceberg write_ipc_stream serialize deserialize'),
    ('table.save("store.h5", in_table="samples") saves the table in an HDF5 file under a name and keeps the other '
     'tables there (pandas to_hdf with PyTables; pip install "simplydata[files]")', "to_hdf"),
    ("table.as_pandas() gives the table as pandas, table.as_polars() as Polars (and Arrow from there)",
     "to_pandas to_arrow to_init_repr"),
    # plumbing: Polars' memory layout and pandas' flags and attributes
    (_POLARS_HAND_OVER + " its memory layout and types work (simplydata chooses them by itself)",
     "rechunk n_chunks chunk_lengths get_chunks reinterpret to_physical ext match_to_schema"),
    (_PANDAS_HAND_OVER + " its flags, attributes and sparse values work (simplydata keeps plain columns)",
     "attrs flags set_flags set_axis sparse nbytes"),
    (_POLARS_HAND_OVER + " hashing works (table.show_duplicate_rows() finds rows that come again)",
     "hash hash_rows"),
]
_TEXT_FINAL = [
    ('table.keep_rows_where("name", matches_pattern="^[A-Z]+$") keeps text that matches a pattern (letters in '
     "capitals, small letters or spaces)", "isupper islower istitle isspace isascii"),
    ('table.split_column("name", separator=" ", into=["first_name", "last_name"]) splits text at the separator',
     "partition"),
    ('table.replace_text_in("name", "Mr ", with_value="") replaces part of a text', "slice_replace translate"),
    ('table.repeat_text_in("code", how_many_times=3) writes the text in each cell several times', "repeat"),
    ('table.break_text_into_lines_in("name", line_length=40) breaks long text into lines', "wrap"),
    ('table.add_column("name_length", "length(name)") counts the characters; bytes and codes are left to '
     "pandas and Polars: table.as_pandas()", "len_bytes encode decode"),
    ('table.keep_rows_where("name", contains="an") reads the text as it is; a pattern goes in matches_pattern=, where '
     "\\. matches a dot", "escape_regex"),
    ('table.split_column("raw", written_as="json") gives one column for each field of the JSON text in a column',
     "json_decode"),
    ('table.add_column_with_part_of_text("site", from_column="raw", from_json_path="site.name") gives one value out '
     "of the JSON text in each cell", "json_path_match"),
]
_DATES_FINAL = [
    ('table.add_column_with_part_of_date("ms", from_column="time", part="millisecond") (or "microsecond", '
     '"nanosecond") gives the part within each second', "microsecond millisecond nanosecond"),
    ('table.add_column("gap", by_subtracting=["end", "start"], counted_in="milliseconds") (or "microseconds", '
     '"nanoseconds") counts the time between two times', "total_microseconds total_milliseconds total_nanoseconds"),
    ('table.add_column_with_part_of_date("year", from_column="date", part="year") (the century and millennium follow '
     "from the year)", "century millennium"),
    ('table.change_time_zone_in("time", to="UTC", recorded_in="Europe/Oslo") changes and names time zones',
     "tz base_utc_offset dst_offset timetz"),
    ('table.turn_into_dates("date"): simplydata keeps dates and times in one unit; units and Python objects are left '
     "to pandas: table.as_pandas()", "as_unit unit cast_time_unit to_pydatetime"),
    ('table.add_missing_dates("date", every="day") fills a run of dates; the step of a column (freq) is left to '
     "pandas: table.as_pandas()", "freq"),
]
_GROUPS_FINAL = [
    ('chart.draw_boxes(x="class", y="marks") draws one box for each group', "boxplot"),
    ('chart.draw_histogram(x="marks", colour="class") draws the groups together', "hist"),
    ('table.add_smoothed_column("smooth", from_column="signal", test_method="exponential", sorted_by="time")',
     "ewm"),
    ('table.make_one_table_for_each_group_in("class") gives a table for each group; table.count_rows('
     'for_each_group_in="class") counts the rows of each', "groups indices keys predicates df by named_by level"),
    ('table.count_different_values_in("class") counts the groups', "ngroups ndim"),
    ('table.find_average_of("sales", for_each_group_in="date", every="month") (every= works in every find_..._of '
     "word)", "resample"),
    ('table.find_summary_of("marks", show=["average"], for_each_group_in="class") keeps the groups in the order they '
     "first come", "maintain_order"),
]
_SDATA_FINAL = [
    ('sdata.table("my_file.orc") reads ORC and Avro files by the end of the name (.orc, .avro)', "read_orc read_avro"),
    ('sdata.table("run.log", one_row_per_line=True) reads a text file as one column, one row for each line',
     "read_lines"),
    ('sdata.table(data) takes the pandas or Polars table that they read; simplydata has no word that reads '
     'these files or databases itself (it reads CSV, Excel, Parquet, JSON, Stata, SPSS, ORC, Avro and more)',
     'read_pickle read_delta read_iceberg read_ipc_stream read_ipc_schema read_parquet_metadata '
     'read_parquet_schema read_database_uri from_torch from_repr'),
    ('sdata.table("store.h5", in_table="samples") reads one table of an HDF5 file by its name (pandas read_hdf with '
     'PyTables; pip install "simplydata[files]")', "read_hdf"),
    ('sdata.table("sheet.ods") reads an OpenDocument sheet by the end of the name (Polars read_ods with fastexcel; '
     'pip install "simplydata[files]")', "read_ods"),
    ('sdata.table("results.rds") reads an R data frame saved with saveRDS (R\'s own readRDS; pip install '
     '"simplydata[r]" and R 4.4.0 or later)', "readRDS"),
    ('sdata.make_run_of_dates("2026-01-01", to="2026-12-31", every="day") makes a run of dates or times',
     "date_ranges datetime_ranges time_range time_ranges timedelta_range interval_range datetime infer_freq"),
    ("sdata.number_list(0, to=1, how_many=11) makes a run of numbers", "linear_space linear_spaces int_range "
     "int_ranges"),
    ('sdata.table({"name": ["Asha", "Ben"], "marks": [61, 73]}) makes a table; Polars expressions (col, lit, '
     "element, struct) are written as words with column names", "col lit element struct_with_fields wrap_df "
     "wrap_s concat_arr concat_list arg_where arg_sort_by sql_expr dtype_of self_dtype"),
    ('sdata.table(data) takes a Polars table; simplydata has no word for Iceberg tables, so delete their rows '
     'in Polars (pl.delete_iceberg)', 'delete_iceberg'),
    ("sdata.make_random_numbers(how_many=10, with_seed=1): with_seed= in each word sets the seed", "set_random_seed "
     "set.seed"),
    ('table.spread_into_yes_no_columns("class") makes yes/no columns; back from them: table.gather_into_rows(...)',
     "from_dummies lreshape"),
    ("sdata.show_packages_used() lists the packages and versions simplydata uses; options, caches and threads of "
     "pandas and Polars are left to them (simplydata sets what it needs)",
     "show_versions build_info get_option set_option reset_option describe_option option_context "
     "set_eng_float_format thread_pool_size enable_string_cache disable_string_cache using_string_cache "
     "get_index_type get_extension_type register_extension_type unregister_extension_type "
     "CredentialProviderFunction CredentialProviderFunctionReturn"),
]
_NUMPY_FINAL = [
    ('block.add_numbers_from(other, over="row") joins numbers in their order (the r_ and c_ shorthands of NumPy)',
     "r_ c_"),
    # NumPy gaps B1 (2026-12-06): dates and time spans have words
    ('sdata.make_run_of_dates("2026-01-01", how_many=1) makes a date (sdata.make_run_of_dates("2026-01-01", '
     'to="2026-12-31", every="day") a run of them); dates on a block: sdata.number_block(..., '
     'directions_named=["time", "place"], with_labels={"time": dates})', "datetime64"),
    ('table.add_column("days", by_subtracting=["end", "start"], counted_in="days") gives time spans in days, or '
     'table.turn_into_lengths_of_time("seconds", counted_in="seconds") turns a column into lengths of time', "timedelta64"),
    ("numbers.round_to(with_decimals=2), then numbers.show() shows the numbers as you want them written",
     "array2string array_str array_repr format_float_positional format_float_scientific"),
    ('sdata.help("find_average") explains a word, with an example you can run', "info"),
    # NumPy gaps B3: a .npy file kept on disk is a memory map
    ('sdata.number_block("big.npy", keep_on_disk=True) maps the file and reads it only when a word needs the numbers '
     '(NumPy np.load(mmap_mode="r"), a memory map); a netCDF file too: sdata.number_block("big_file.nc", values="sst", '
     "keep_on_disk=True)", "memmap"),
    ('numbers.take_function("hyperbolic sine") takes a function of every number; a formula of your own: '
     'sdata.formula("x**2 + 1"), then formula.find_value_at(x=[0, 1, 2])', "frompyfunc"),
    ('sdata.formula("pi * r**2"): pi is written in a formula',
     "pi"),
    ('sdata.formula("exp(1)") is e; the Euler-Mascheroni constant is EulerGamma in a formula',
     "e euler_gamma"),
    ('sdata.find_area_under("exp(-x**2)", between=[0, "infinity"]): infinity is written "infinity"', "inf"),
    ("numbers.count_empty_numbers(): an empty number is written None or float(\"nan\")", "nan"),
    ('block.add_numbers_from(other, over="row") joins numbers in their order, as concatenate does', "concat"),
    # NumPy gaps B5 (2026-12-06): your own function along a direction
    ('block.find_summary(by_running=spread, over="hour") runs a function you wrote on each line along "hour" and '
     "keeps one number for each (NumPy np.apply_along_axis); over=[\"hour\", \"row\"] joins several directions first "
     '(as np.apply_over_axes is used); grid.find_summary(by_running=spread, in_each="row") for a grid',
     "apply_along_axis apply_over_axes"),
    ('numbers.take_function("hyperbolic sine") takes a function of every number; a formula of your own: '
     'sdata.formula("x**2 + 1"), then formula.find_value_at(x=[0, 1, 2])', "vectorize"),
    # NumPy gaps B8 (2026-12-06): whole numbers written in another base
    ('numbers.find_number_fact("written in base", base=2) writes each whole number as text in that base (NumPy '
     "np.base_repr; base=2 is np.binary_repr without width=, whose two's complement of a fixed width is left to "
     "NumPy); numbers.work_on_bits works on the bits", "base_repr binary_repr"),
    ('sdata.make_run_of_dates("2026-01-01", to="2026-12-31", every="day") makes dates; dates in arrays are left to '
     "NumPy: " + _NUMPY_HAND_OVER, "datetime_data"),
    # NumPy gaps B1: dates written as text
    ('block.get_labels_of("time").turn_into_text("time", written_like="31.12.2026") writes the dates along a direction '
     'of a block as text (NumPy np.datetime_as_string)', "datetime_as_string"),
    ('numbers.turn_into_yes_or_no(is_="complex") checks every number; simplydata numbers are real numbers, so '
     "complex arrays are left to NumPy: " + _NUMPY_HAND_OVER, "real_if_close"),
    # NumPy gaps B1: simplydata numbers are always real numbers
    ('numbers.turn_into_yes_or_no(is_="complex") checks each number; simplydata numbers are always real numbers, so '
     "NumPy iscomplexobj is always False and isrealobj always True", "iscomplexobj isrealobj"),
    ("numbers.sort() (simplydata numbers are real numbers, so the order is the same as NumPy sort_complex)",
     "sort_complex"),
    ("numbers.turn_into_whole_numbers() makes 64-bit whole numbers (NumPy int64, what np.int_ is); round first: "
     "numbers.round_to().turn_into_whole_numbers()", "int_"),
]
_RANDOM_FINAL = [
    ('sdata.distribution("rayleigh").make_random_numbers(how_many=100)', "rayleigh"),
    ('sdata.distribution("zipf", shape=2).make_random_numbers(how_many=100)', "zipf"),
    ('sdata.distribution("logarithmic", chance=0.5).make_random_numbers(how_many=100)', "logseries"),
    ('sdata.distribution("noncentral chi-square", degrees_of_freedom=3, noncentrality=2).make_random_numbers('
     "how_many=100)", "noncentral_chisquare"),
    ('sdata.distribution("noncentral F", degrees_of_freedom_1=3, degrees_of_freedom_2=10, noncentrality=2)'
     ".make_random_numbers(how_many=100)", "noncentral_f"),
    ('sdata.distribution("power function", shape=2).make_random_numbers(how_many=100)', "power"),
    ("sdata.make_random_numbers(how_many=10, between=[0, 255], whole_numbers=True, with_seed=1); random bytes are "
     "left to NumPy: numbers.as_numpy()", "bytes"),
]
_SCIPY_FINAL = [
    ('sdata.find_where_smallest("x**2 - 4*x + 1", between=[0, 5]) prints what it found (SciPy keeps it in an '
     "OptimizeResult; its updating strategies are chosen by test_method=)", "OptimizeResult HessianUpdateStrategy"),
    ('table.find_fence_around(x="east", y="north") finds the fence around points; the intersection of half-spaces '
     "is left to SciPy (expert geometry with no data job): numbers.as_numpy(), then "
     "spatial.HalfspaceIntersection", "HalfspaceIntersection"),
]
_FFT_FINAL = [
    ("numbers.take_fourier_transform(time_step=0.01) chooses the length by itself; a fast length is left to SciPy: "
     "numbers.as_numpy()", "next_fast_len prev_fast_len"),
]
_SEABORN_OBJECTS_FINAL = [
    ('chart.draw_dots(x="hours", y="marks"): every mark is a draw word (draw_dots, draw_lines, draw_bars ...)',
     "Mark"),
    ('chart.draw_bars(x="class", y="marks"): the summary is chosen by show= ("average", "total" ...)', "Stat"),
    ('chart.draw_bars(x="subject", y="marks", colour="class"): the groups stand side by side by themselves; '
     "move_layer_by= moves a layer", "Move"),
    ('chart.draw_dots(x="hours", y="marks", colour="class"): a yes or no column colours the dots in two colours',
     "Boolean"),
]
_SYMPY_FINAL = [
    ('sdata.formula("x**2 + 2*x + 1"), then formula.show_as_tree() shows every part of a formula, in order',
     "preorder_traversal postorder_traversal"),
    ('sdata.formula("x**2 + 1") is shown as typeset maths in Jupyter by itself; formula.show_as_latex() gives the '
     "LaTeX", "init_printing"),
    # functions written in formula text
    ('sdata.formula("gamma(x)"): the gamma function inside formula text', "gamma"),
    ('sdata.formula("digamma(x)"): the digamma function inside formula text', "digamma"),
    ('sdata.formula("beta(x, 2)"): the beta function inside formula text', "beta"),
    ('numbers.take_function("double factorial") (as SciPy: 0 for a whole number below 0)', "factorial2"),
    ('numbers.take_function("exponential integral E1"), or expint(1, x) in formula text', "E1"),
    ('numbers.take_function("regularized incomplete beta", a=2, b=3) gives the share of beta(a, b) up to x; SymPy\'s '
     "betainc is the incomplete beta itself: " + _HAND_OVER + " betainc works", "betainc"),
    ("numbers.find_product() multiplies the numbers together", "prod"),
    ('sdata.formula("x**2 + 1"), then formula.find_value_at(x=[0, 1, 2]) works it out at many values', "vectorize"),
    ('sdata.formula("x**2 + 1") is a function of x; a formula is the function (SymPy Lambda)', "Lambda"),
    ('sdata.formula("x + y"): the letters of the text are the symbols', "var"),
    ('sdata.formula("1/3"), then formula.show_as_decimal(how_many_digits=10) writes it in decimals',
     "Float RealNumber nfloat"),
    ("numbers.show_as_fraction() writes numbers as fractions; whole numbers are numbers", "Integer PythonRational"),
    ("numbers.count_empty_numbers(): an empty number is None; SymPy's nan and zoo (no number, complex infinity) are "
     "said in words when a formula has no value", "nan zoo"),
    ('sdata.solve("x**2 - 4 > 0", exactly=True): equations and rules are written as text with =, <, >, <= and >=',
     "Equality Unequality Rel Ge Gt Le Lt Ne GreaterThan LessThan StrictGreaterThan StrictLessThan"),
    ('sdata.formula("sqrt(k**2)", letters_are={"k": "positive"}) says what a letter is; the assumption system '
     "itself: " + _HAND_OVER + " predicates work",
     "AppliedPredicate AssumptionsContext Predicate check_assumptions failing_assumptions register_handler "
     "remove_handler"),
    ("grid.get_all_numbers() gives the numbers of a grid in one list; numbers.make_number_grid(rows=4, columns=5) "
     "makes a grid of a list", "flatten unflatten reshape"),
    ("numbers.keep_first_numbers(3) keeps the first numbers", "take"),
    ('sdata.formula("x**2 + 2*x + 1"), then formula.show_as_tree() shows the parts a formula is built of; '
     "building one by hand: " + _HAND_OVER + " Add, Mul, Pow and the other classes work",
     "Add Mul Pow Atom AtomicExpr Basic Expr Number NumberSymbol AlgebraicNumber Tuple Dict FunctionClass "
     "UnevaluatedExpr count_ops"),
    # F46 core plumbing and F49 utilities: the hand-over
    (_HAND_OVER + " Dummy, Wild and pattern matching work (simplydata words find their own letters)",
     "Dummy Wild WildFunction numbered_symbols"),
    (_HAND_OVER + " its tree-walking and expression tools work (simplydata words choose them by themselves)",
     "bottom_up postfixes prefixes capture comp evaluate factor_nc threaded xthreaded arity"),
    (_HAND_OVER + " its list tools work (sorting, grouping and sifting lists: simplydata's numbers words do it for "
     "numbers: numbers.sort(), numbers.count_each())",
     "sift group has_dups has_variety rotations topological_sort dict_merge"),
    (_HAND_OVER + " its development tools work (doctests, timing, debugging and settings: not a data job)",
     "doctest timed public filldedent memoize_property lazy_function use SYMPY_DEBUG PrecisionExhausted"),
    ('sdata.formula("x**3 - 3*x"), then chart.draw_curve(formula, between=[-2, 2]) draws a formula; SymPy\'s plot '
     "backends are left to SymPy", "plot_backends"),
    (_HAND_OVER + " the imaginary unit I works (simplydata formulas stay on the real numbers)", "I"),
    ('numbers.change_angles_to("degrees") (or "radians") turns angles from one unit into the other; in a formula, '
     'sdata.formula("x * pi / 180")', "deg rad"),
]


# review of numbers-int-2 (2026-11-28): the namespaces the first final audit skipped. Classes at the pandas and Polars
# top level, NumPy ndarray methods, np.random, np.polynomial, np.ma and np.strings, SciPy sparse, cluster, io,
# constants, stats.qmc, spatial.distance and spatial.transform, SymPy Matrix methods and sympy.stats, and pandas'
# rolling, expanding, ewm and resample objects (df.rolling(3).mean). Made from the audit's list of names help did not
# know: each points to the word or option that does the job, or to the hand-over with a one-line note.
_SCIPY_HAND_OVER = ("numbers.as_numpy() hands the numbers to NumPy (a grid too: grid.as_numpy()), where SciPy's call "
                    "works")

_TABLE_REVIEW = [
    ('table.get_column("marks") gives one column (a pandas Series is one column)',
     'Series'),
    ('table.as_pandas(), then pandas: simplydata tables have no row index (rows are counted from 0: '
     'table.get_row(2)); give the result to sdata.table to come back',
     'Index RangeIndex MultiIndex CategoricalIndex DatetimeIndex IntervalIndex PeriodIndex TimedeltaIndex'),
    ('table.describe_columns() shows the kind of each column, and table.turn_into_numbers("price") '
     '(or turn_into_text, turn_into_dates, turn_into_categories) changes it; simplydata chooses the '
     'storage types',
     'ArrowDtype BooleanDtype DatetimeTZDtype Float32Dtype Float64Dtype Int8Dtype Int16Dtype Int32Dtype '
     'Int64Dtype UInt8Dtype UInt16Dtype UInt32Dtype UInt64Dtype IntervalDtype PeriodDtype SparseDtype '
     'StringDtype'),
    ('table.turn_into_dates("date") turns a column into dates (a pandas Timestamp is one date and ' 'time)',
     'Timestamp Period'),
    ('table.add_column("days", by_subtracting=["end", "start"], counted_in="days") gives the time '
     'between two dates',
     'Timedelta'),
    ('sdata.make_run_of_dates("2026-01-01", to="2026-12-31", every="day") steps by a day, "week", '
     '"month" or "working day"',
     'DateOffset'),
    ('table.find_average_of("sales", for_each_group_in="date", every="month") groups by a column and'
     ' a step of time',
     'Grouper'),
    ('table.find_summary_of(show={"marks": ["average", "count"], "hours": ["total"]}, '
     'for_each_group_in="class") names each summary',
     'NamedAgg NamedFunc'),
    ('sdata.table("my_file.csv") reads Excel files too, by the end of the name',
     'ExcelFile'),
    (_PANDAS_HAND_OVER + ' its flags work',
     'Flags'),
    ('sdata.table("store.h5", in_table="samples") reads a table of an HDF5 store and table.save("store.h5", '
     'in_table="samples") adds one (pandas HDFStore with PyTables; pip install "simplydata[files]")', 'HDFStore'),
    ('table.as_polars(), then Polars: every word already runs at once (fast=True runs Polars '
     'underneath), so simplydata has no lazy plans',
     'LazyFrame'),
    ('table.split_into_rows("genes", separator=";"): simplydata keeps one value in each cell; list '
     'columns are left to Polars: table.as_polars()',
     'List Array'),
    ('table.describe_columns() shows the kind of each column, and table.turn_into_numbers("price") '
     '(or turn_into_text, turn_into_dates, turn_into_categories) changes it; simplydata chooses the '
     'storage types',
     'Any Binary Categories DataType DataTypeExpr Date Datetime Decimal Duration Float16 Float32 Float64 '
     'Int8 Int16 Int32 Int64 Int128 UInt8 UInt16 UInt32 UInt64 UInt128 Null Object String Time Unknown '
     'Utf8 Field Schema'),
    ('sdata.run_sql("SELECT station, avg(nitrate) AS nitrate FROM \'river.csv\' GROUP BY station") '
     'runs SQL',
     'SQLContext'),
    (_POLARS_HAND_OVER
     + ' its engines, settings, catalogs, credentials, struct and extension types work (simplydata '
     'chooses how Polars runs)',
     'BaseExtension Catalog CompatLevel Config CredentialProvider CredentialProviderAWS '
     'CredentialProviderAzure CredentialProviderGCP Engine Extension FileProviderArgs GPUEngine '
     'InMemoryEngine Map ParquetDecryptionProperties ParquetEncryptionProperties QueryOptFlags '
     'RemoteEngine ScanCastOptions StreamingEngine StringCache Struct'),
]
_SDATA_FINAL.append(('table.save("by_site/", one_file_for_each="site") writes one file for each group',
                     "PartitionBy"))
_NDARRAY = [
    ('grid.swap_rows_and_columns()',
     'T mT'),
    ('grid.get_all_numbers() gives every number of a grid in one list',
     'flatten flat'),
    ('numbers.get_number_at(0) or numbers[0] gives one number (counting from 0)',
     'item'),
    # NumPy gaps B1 (2026-12-06): a Python list is list(numbers)
    ('sdata.number_list([1.5, 2.0]) works as a Python list already: list(numbers) gives a Python list of its '
     'numbers (list(grid) a list of rows), the same as NumPy numbers.as_numpy().tolist()',
     'tolist'),
    ('numbers.save("numbers.csv") writes the numbers to a file',
     'dump dumps tobytes'),
    ('sdata.number_grid(rows=2, columns=3, filled_with=0) makes a grid of one number',
     'fill'),
    # NumPy gaps B2: ndarray.resize fills with zeros (np.resize repeats)
    ('block.change_shape_to(4, 2, fill=0) gives a new shape of any size, filled with 0 after the numbers run out, as '
     'NumPy a.resize((4, 2)); fill="repeat" repeats them (np.resize)', 'resize'),
    # NumPy gaps B1: choose picks, position by position, from one of several lists
    ("sdata.number_grid([first, second, third]).swap_rows_and_columns().get_numbers_from_each_row_at(columns=picks) "
     "picks, for each position, the number from the list that picks names (NumPy choose works the same: "
     "picks.choose([first, second, third])); a yes or no list picks from two: numbers.replace_numbers_where(yes_no, "
     "with_value=0)",
     'choose'),
    (_NUMPY_HAND_OVER + ': its memory, types and devices (simplydata keeps plain decimals)',
     'base byteswap ctypes data device flags getfield setfield setflags strides to_device view'),
    # NumPy gaps B6-B7: the kind and the memory have words
    ('numbers.find_kind_of_numbers() says "whole numbers", "decimal numbers" or "yes or no" (NumPy dtype; the '
     'name NumPy gives: numbers.as_numpy().dtype, a grid too: grid.as_numpy().dtype)', 'dtype'),
    ("numbers.find_memory_used() gives the bytes the numbers take (NumPy nbytes) and says the bytes for each number "
     "(itemsize)", 'nbytes itemsize'),
]
_RANDOM_REVIEW = [
    ('sdata.make_random_numbers(how_many=100, between=[0, 1], with_seed=1)',
     'ranf'),
    (_NUMPY_HAND_OVER
     + ' the bit generators and their states work; with_seed= in sdata.make_random_numbers gives the '
     'same numbers again',
     'BitGenerator MT19937 PCG64 PCG64DXSM Philox SFC64 get_bit_generator get_state set_bit_generator '
     'set_state'),
]
_NUMPY_REVIEW = [
    ('sdata.polynomial("legendre", degree=3), then formula.show_as_latex() writes it as you want it',
     'set_default_printstyle'),
]
_NPMA = [
    ('numbers.remove_empty_numbers() leaves out the empty numbers (a masked value is an empty number'
     ' in simplydata)',
     'compressed compress_cols compress_nd compress_rowcols compress_rows'),
    ('numbers.fill_empty_numbers(with_value=0) fills the empty numbers',
     'filled fix_invalid'),
    ('numbers.count_empty_numbers() counts the empty numbers (a masked value is an empty number in '
     'simplydata)',
     'count_masked is_masked'),
    ('numbers.replace_each_number_that(is_above=100, with_value=None) makes the numbers that pass a '
     'test empty (what NumPy masks), and every word leaves empty numbers out',
     'masked_where masked_greater masked_greater_equal masked_less masked_less_equal masked_equal '
     'masked_not_equal masked_inside masked_outside masked_invalid masked_values masked_object '
     'masked_array'),
    (_NUMPY_HAND_OVER
     + ': its masked arrays, masks and fill values (simplydata keeps an empty number, None, where '
     'NumPy masks one)',
     'MAError MaskError MaskType MaskedArray allequal anom anomalies append atleast_1d atleast_2d '
     'atleast_3d bool_ clump_masked clump_unmasked common_fill_value concatenate default_fill_value '
     'expand_dims flatnotmasked_contiguous flatnotmasked_edges flatten_mask flatten_structured_array '
     'fromflex getdata getmask getmaskarray harden_mask hsplit hstack ids in1d innerproduct isMA '
     'isMaskedArray is_mask isarray make_mask make_mask_descr make_mask_none mask_cols mask_or '
     'mask_rowcols mask_rows masked masked_all masked_all_like masked_print_option masked_singleton '
     'maximum_fill_value minimum_fill_value mr_ mvoid ndenumerate ndim nomask notmasked_contiguous '
     'notmasked_edges outerproduct repeat reshape resize round_ row_stack set_fill_value shape soften_mask '
     'squeeze swapaxes take vstack'),
]
_NPSTRINGS = [
    ('table.turn_into_uppercase("name")',
     'upper'),
    ('table.turn_into_lowercase("name")',
     'lower'),
    ('table.turn_into_title_case("name")',
     'title'),
    ('table.turn_into_sentence_case("name")',
     'capitalize'),
    ('table.remove_extra_spaces_in("name")',
     'strip lstrip rstrip'),
    ('table.replace_text_in("name", "Mr ", with_value="")',
     'replace'),
    ('table.keep_rows_where("name", starts_with="Dr") (ends_with= for the end)',
     'startswith endswith'),
    ('table.add_zeros_in_front_of("sample_id", to_length=3), which pads with zeros at the start',
     'zfill'),
    ('table.fill_text_to_length_in("code", to_length=8, at="end") (at="start" or "both ends" too)',
     'rjust ljust center'),
    ('table.add_column("name_length", "length(name)")',
     'str_len'),
    ('table.add_column_with_part_of_text("code", from_column="sample_id", characters=[1, 4])',
     'slice'),
    ('table.add_column_with_part_of_text("where_an", from_column="name", position_of="an") (the '
     'first match)',
     'find index'),
    ('table.add_column("semicolons", "count_text(genes, \';\')") counts a text inside each cell',
     'count'),
    ('table.add_column("name_and_class", by_joining_text=["name", "class"], separator=" ") joins ' 'text',
     'add'),
    ('table.split_column("name", separator=" ", into=["first_name", "last_name"]) splits text at the'
     ' separator',
     'partition'),
    # batch 32 (S6, approved by Manish 2026-11-28): from the end
    ('table.split_column("name", separator=" ", into=["first_names", "last_name"], from_the_end=True) splits text '
     'at the last separator',
     'rpartition'),
    ('table.add_column_with_part_of_text("last_an", from_column="name", position_of="an", from_the_end=True) '
     '(the last match)',
     'rfind rindex'),
    ('table.keep_rows_where("name", is_equal_to="Chen Li") compares text (is_not_equal_to= for the '
     'opposite)',
     'equal not_equal'),
    ('table.keep_rows_where("sample_id", matches_pattern="^[0-9]+$") keeps text made of digits '
     '(letters: "^[A-Za-z]+$")',
     'isalnum isalpha isdecimal isdigit isnumeric islower isupper isspace istitle'),
    (_PANDAS_HAND_OVER
     + ' the other text steps on arrays work (formatting, comparing text by order, codes); text in simplydata '
     'lives in table ' 'columns',
     'decode encode expandtabs greater greater_equal less less_equal mod translate'),
    ('table.repeat_text_in("code", how_many_times=3) writes the text in each cell several times',
     'multiply'),
    ('table.turn_into_swapped_case("name") swaps capital and small letters',
     'swapcase'),
]
_SPARSE = [
    ('sdata.number_grid(kind="identity", size=3)',
     'eye eye_array identity'),
    ('sdata.number_grid([1, 2, 3], kind="diagonal")',
     'diags diags_array spdiags'),
    ('sdata.number_grid(kind="block diagonal", of=[first, second])',
     'block_diag'),
    ('sdata.number_grid(kind="blocks", of=[[first, second], [third, fourth]])',
     'bmat block_array'),
    ('grid.get_part("upper triangle") (or "lower triangle")',
     'triu tril'),
    ('sdata.make_random_numbers(rows=3, columns=3, between=[0, 9], whole_numbers=True, with_seed=1)',
     'random_array'),
    ('grid.swap_rows_and_columns()',
     'matrix_transpose'),
    (_SCIPY_HAND_OVER + ' kron works (the Kronecker product of two sparse grids); for two lists of numbers, '
     'numbers.make_pair_table_with(other) gives every product',
     'kron'),
    (_SCIPY_HAND_OVER
     + ' (simplydata keeps every grid as a full grid of numbers; sparse storage, sparse solvers and '
     'graph routines are left to SciPy; networks come in a later phase)',
     'SparseEfficiencyWarning SparseWarning bsr_array bsr_matrix coo_array coo_matrix csc_array csc_matrix '
     'csr_array csr_matrix dia_array dia_matrix dok_array dok_matrix expand_dims find get_index_dtype '
     'hstack issparse isspmatrix isspmatrix_bsr isspmatrix_coo isspmatrix_csc isspmatrix_csr '
     'isspmatrix_dia isspmatrix_dok isspmatrix_lil kronsum lil_array lil_matrix load_npz permute_dims rand '
     'random safely_cast_index_arrays save_npz sparray spmatrix swapaxes vstack'),
    ('grid.solve_for([1, 2, 3]) solves the equations grid times x = b (a full grid; sparse solvers '
     'are left to SciPy: grid.as_numpy())',
     'spsolve spsolve_triangular bicg bicgstab cg cgs gcrotmk gmres lgmres minres qmr tfqmr lsqr lsmr'),
    ('grid.find_eigenvalues() (a full grid; the sparse eigenvalue solvers are left to SciPy: '
     'grid.as_numpy())',
     'eigs eigsh lobpcg'),
    ('grid.break_down(test_method="svd")',
     'svds'),
    ('grid.break_down(test_method="lu")',
     'splu spilu factorized SuperLU'),
    ('grid.take_matrix_exp()',
     'expm_multiply'),
    ('grid.find_size(kind="biggest column total") (onenormest estimates it for a big sparse grid)',
     'onenormest'),
    ('grid.check_if_grid_is("banded"), which prints how many diagonals below and above hold numbers',
     'spbandwidth'),
    ('grid.check_if_grid_is("upper triangle") (or "lower triangle")',
     'is_sptriangular'),
    (_SCIPY_HAND_OVER
     + ' (simplydata keeps every grid as a full grid of numbers; sparse storage, sparse solvers and '
     'graph routines are left to SciPy; networks come in a later phase)',
     'ArpackError ArpackNoConvergence LaplacianNd LinearOperator MatrixRankWarning aslinearoperator expm '
     'funm_multiply_krylov inv matrix_power norm use_solver'),
    ('sdata.find_best_pairing(costs=grid) pairs each row with one column',
     'maximum_bipartite_matching min_weight_full_bipartite_matching'),
    (_SCIPY_HAND_OVER
     + ' (simplydata keeps every grid as a full grid of numbers; sparse storage, sparse solvers and '
     'graph routines are left to SciPy; networks come in a later phase)',
     'NegativeCycleError bellman_ford breadth_first_order breadth_first_tree connected_components '
     'construct_dist_matrix csgraph_from_dense csgraph_from_masked csgraph_masked_from_dense '
     'csgraph_to_dense csgraph_to_masked depth_first_order depth_first_tree dijkstra floyd_warshall '
     'johnson laplacian maximum_flow minimum_spanning_tree reconstruct_path reverse_cuthill_mckee '
     'shortest_path structural_rank yen'),
]
_SCIPY_REVIEW = [
    ('table.add_clusters(how_many=3)',
     'kmeans2 vq py_vq'),
    ('table.add_clusters(how_many=3) puts each column on the same scale first (same_scale=True)',
     'whiten'),
    ('table.add_clusters(how_many=3)',
     'ClusterError'),
    ('sdata.number_block("file.nc") reads a netCDF file',
     'netcdf_file netcdf_variable'),
    # batch 32 (S4, approved by Manish 2026-11-28): MATLAB files are read and written by number blocks
    ('sdata.number_block("experiment.mat", values="signals") reads one variable of a MATLAB file (SciPy '
     'io.loadmat)',
     'loadmat'),
    ('block.save("out.mat") writes a MATLAB file (SciPy io.savemat)',
     'savemat'),
    ('sdata.show_whats_inside("experiment.mat") lists the variables of a MATLAB file (SciPy io.whosmat); '
     'sdata.number_block("experiment.mat") without values= lists them too',
     'whosmat'),
    (_SCIPY_HAND_OVER
     + ' IDL, Matrix Market, Harwell-Boeing and Fortran files work (then give the numbers to '
     'sdata.number_list or sdata.table)',
     'FortranEOFError FortranFile FortranFormattingError hb_read hb_write mminfo mmread mmwrite '
     'readsav'),
    (_SCIPY_HAND_OVER
     + ' its physical constants and units work (simplydata has no constants of its own; a constant goes into a'
     ' formula with formula.put_in; to change numbers from one unit into another use numbers.change_unit or'
     ' table.change_unit_in)',
     'Avogadro Boltzmann Btu Btu_IT Btu_th ConstantWarning G Julian_year N_A Planck R Rydberg '
     'Stefan_Boltzmann Wien acre angstrom arcmin arcminute arcsec arcsecond astronomical_unit atm '
     'atmosphere atomic_mass atto au bar barrel bbl blob c calorie calorie_IT calorie_th carat centi '
     'convert_temperature day deci degree degree_Fahrenheit deka dyn dyne e eV electron_mass electron_volt '
     'elementary_charge epsilon_0 erg exa exbi femto fermi fine_structure fluid_ounce fluid_ounce_US '
     'fluid_ounce_imp foot g gallon gallon_US gallon_imp gas_constant gibi giga golden_ratio grain gram '
     'gravitational_constant h hbar hectare hecto horsepower hour hp inch k kgf kibi kilo kilogram_force '
     'kmh knot lambda2nu lb lbf light_year liter litre long_ton m_e m_n m_p m_u mach mebi mega metric_ton '
     'micro micron mil mile milli minute mmHg mph mu_0 nano nautical_mile neutron_mass nu2lambda ounce oz '
     'parsec pebi peta physical_constants pi pico point pound pound_force precision proton_mass psi pt '
     'quecto quetta ronna ronto short_ton sigma slinch slug speed_of_light speed_of_sound stone '
     'survey_foot survey_mile tebi tera ton_TNT torr troy_ounce troy_pound u unit value week yard year '
     'yobi yocto yotta zebi zepto zero_Celsius zetta'),
    ('table.find_distances_between_rows(columns=["clover", "daisy", "moss"], measure="bray-curtis") (also "euclidean", "manhattan", '
     '"jaccard", "minkowski" with power=, "hellinger", "aitchison")',
     'braycurtis euclidean cityblock jaccard minkowski squareform'),
    ('table.find_distances_to_rows_of(other, using=["east", "north"]) (measure= "chebyshev", '
     '"canberra" or "cosine" too)',
     'chebyshev canberra cosine'),
    # batch 32 (S2, approved by Manish 2026-11-28): the other distances are measures of find_distances_between_rows
    ('table.find_distances_between_rows(columns=["clover", "daisy", "moss"], measure="correlation") (1 minus the correlation of two rows)',
     'correlation'),
    ('table.find_distances_between_rows(columns=["clover", "daisy", "moss"], measure="dice") (on present / absent)',
     'dice'),
    ('table.find_distances_between_rows(columns=["clover", "daisy", "moss"], measure="jensen-shannon")',
     'jensenshannon'),
    ('table.find_distances_between_rows(columns=["clover", "daisy", "moss"], measure="mahalanobis")',
     'mahalanobis'),
    ('table.find_distances_between_rows(columns=["clover", "daisy", "moss"], measure="rogers-tanimoto") (on present / absent)',
     'rogerstanimoto'),
    ('table.find_distances_between_rows(columns=["clover", "daisy", "moss"], measure="russell-rao") (on present / absent)',
     'russellrao'),
    ('table.find_distances_between_rows(columns=["clover", "daisy", "moss"], measure="standardized euclidean")',
     'seuclidean'),
    ('table.find_distances_between_rows(columns=["clover", "daisy", "moss"], measure="sokal-sneath") (on present / absent)',
     'sokalsneath'),
    ('table.find_distances_between_rows(columns=["clover", "daisy", "moss"], measure="squared euclidean")',
     'sqeuclidean'),
    ('table.find_distances_between_rows(columns=["clover", "daisy", "moss"], measure="yule") (on present / absent)',
     'yule'),
    ('table.find_distances_to_rows_of(other, using=["east", "north"], test_method="hausdorff") (the Hausdorff '
     'distance between two sets of points, each way)',
     'directed_hausdorff'),
    (_SCIPY_HAND_OVER
     + " the distance functions' own helpers work (wrappers, checks, relative entropy)",
     'CDistMetricWrapper Callable MetricInfo PDistMetricWrapper '
     'is_valid_dm is_valid_y num_obs_dm num_obs_y partial rel_entr'),
    ('sdata.number_grid(kind="rotation", axis="x", by_degrees=30) makes a rotation; '
     'grid.find_best_rotation_to(...) finds the best one between two sets of points',
     'Rotation'),
    (_SCIPY_HAND_OVER + ' rotations in time and rigid moves work',
     'RigidTransform RotationSpline Slerp'),
]
_HIERARCHY = [
    ('table.add_clusters(how_many=3, test_method="hierarchical") (linkage="ward" by default for '
     'straight-line distances)',
     'linkage ward fcluster fclusterdata cut_tree leaders'),
    ('table.add_clusters(how_many=3, test_method="hierarchical", linkage="average")',
     'average'),
    ('table.add_clusters(how_many=3, test_method="hierarchical", linkage="single")',
     'single'),
    ('table.add_clusters(how_many=3, test_method="hierarchical", linkage="complete")',
     'complete'),
    ('chart.draw_cluster_tree(columns=["blaTEM", "sul1"])',
     'dendrogram set_link_color_palette'),
    # batch 32 (S3, approved by Manish 2026-11-28): three more linkages, the tree fit and the best leaf order
    ('table.add_clusters(how_many=3, test_method="hierarchical", linkage="centroid")',
     'centroid'),
    ('table.add_clusters(how_many=3, test_method="hierarchical", linkage="median")',
     'median'),
    ('table.add_clusters(how_many=3, test_method="hierarchical", linkage="weighted")',
     'weighted'),
    ('table.add_clusters(how_many=3, test_method="hierarchical", show="tree fit") gives the height at which the '
     'tree joins each pair of rows and the cophenetic correlation',
     'cophenet'),
    ('chart.draw_cluster_tree(columns=["blaTEM", "sul1"], order_leaves_best=True)',
     'optimal_leaf_ordering'),
    (_SCIPY_HAND_OVER
     + " the cluster tree's other tools work (checks and conversions); the clusters are "
     'table.add_clusters(how_many=3, test_method="hierarchical")',
     'ClusterNode ClusterWarning DisjointSet correspond from_mlab_linkage inconsistent '
     'is_isomorphic is_monotonic is_valid_im is_valid_linkage leaves_list maxRstat maxdists maxinconsts '
     'num_obs_linkage to_mlab_linkage to_tree'),
]
_STATS_REVIEW = [
    # batch 32 (S1, approved by Manish 2026-11-28): spread-out (quasi-random) points
    ('sdata.make_spread_out_points("sobol", how_many=64, dimensions=2, with_seed=1)',
     'Sobol'),
    ('sdata.make_spread_out_points("halton", how_many=50, dimensions=2, with_seed=1)',
     'Halton'),
    ('sdata.make_spread_out_points("latin hypercube", how_many=20, dimensions=3, with_seed=1)',
     'LatinHypercube'),
    ('sdata.make_spread_out_points("poisson disk", how_many=100, dimensions=2, with_seed=1)',
     'PoissonDisk'),
    ('sdata.make_spread_out_points("normal", how_many=64, averages=[0, 0], covariance=[[1, 0.5], [0.5, 2]], '
     'with_seed=1)',
     'MultivariateNormalQMC'),
    ('sdata.make_spread_out_points("multinomial", how_many=8, tries=10, chances=[0.2, 0.3, 0.5], with_seed=1)',
     'MultinomialQMC'),
    ('sdata.make_spread_out_points("sobol", how_many=64, dimensions=2, with_seed=1) prints the discrepancy and the '
     'smallest distance between two points',
     'discrepancy geometric_discrepancy'),
    ('sdata.make_spread_out_points("sobol", how_many=64, dimensions=2, between=[[0, 10], [5, 6]], with_seed=1) '
     'puts the points between those ends',
     'scale'),
    (_SCIPY_HAND_OVER
     + ' the quasi-random engines\' base class and inner steps work; the points are '
     'sdata.make_spread_out_points("sobol", how_many=64, dimensions=2, with_seed=1)',
     'QMCEngine update_discrepancy'),
]
_MATRIX = [
    ('grid.find_determinant(exactly=True)',
     'det_LU_decomposition det_bareis berkowitz_det'),
    ('grid.take_inverse(exactly=True)',
     'inverse_ADJ inverse_BLOCK inverse_CH inverse_GE inverse_LDL inverse_LU inverse_QR'),
    ('grid.find_eigenvalues(exactly=True)',
     'eigenvects berkowitz_eigenvals'),
    ('grid.solve_for([5, 10], exactly=True), on a grid of 2 rows',
     'solve LDLsolve QRsolve cholesky_solve cramer_solve diagonal_solve gauss_jordan_solve '
     'lower_triangular_solve upper_triangular_solve pinv_solve'),
    ('grid.break_down(test_method="lu")',
     'LUdecomposition LUdecompositionFF LUdecomposition_Simple'),
    ('grid.break_down(test_method="qr")',
     'QRdecomposition'),
    ('grid.break_down(test_method="cholesky")',
     'cholesky'),
    ('grid.break_down(test_method="ldl")',
     'LDLdecomposition'),
    ('grid.break_down(test_method="svd")',
     'singular_value_decomposition singular_values'),
    ('grid.break_down(test_method="hessenberg")',
     'upper_hessenberg_decomposition'),
    ('grid.break_down(test_method="jordan")',
     'jordan_cells'),
    ('grid.swap_rows_and_columns()',
     'T'),
    ('grid.find_rank()',
     'rank'),
    ('grid.find_column_space()',
     'columnspace'),
    ('grid.find_condition_number()',
     'condition_number'),
    ('grid.take_inverse(closest_possible=True)',
     'pinv'),
    ('grid.find_size() (kind= for the other matrix norms)',
     'norm'),
    ('grid.take_matrix_exp()',
     'exp'),
    ('grid.take_matrix_function("log")',
     'log'),
    ('grid.check_if_grid_is("symmetric")',
     'is_symmetric'),
    ('grid.check_if_grid_is("hermitian")',
     'is_hermitian'),
    ('grid.check_if_grid_is("diagonal")',
     'is_diagonal'),
    ('grid.check_if_grid_is("upper triangle")',
     'is_upper'),
    ('grid.check_if_grid_is("lower triangle")',
     'is_lower'),
    ('numbers.find_dot_product_with(other_numbers)',
     'dot'),
    ('numbers.find_cross_product_with(other_numbers)',
     'cross'),
    ('grid.multiply_as_matrix_by(grid)',
     'multiply'),
    ('grid.times(grid) multiplies two grids cell by cell',
     'multiply_elementwise'),
    ('grid.make_columns_orthogonal()',
     'orthogonalize'),
    ('grid.get_part("diagonal")',
     'diagonal'),
    ('grid.get_row(0)',
     'row'),
    ('grid.get_column(0)',
     'col'),
    ('grid.find_shape() gives the rows and columns',
     'shape'),
    ('sdata.number_grid(rows=2, columns=3, filled_with=1) makes a grid of ones',
     'ones'),
    ('sdata.number_grid(rows=2, columns=3, filled_with=0) makes a grid of zeros',
     'zeros'),
    ('sdata.number_grid(kind="identity", size=3)',
     'eye'),
    ('grid.get_all_numbers()',
     'flat tolist'),
    ('grid.get_part("upper triangle") (or "lower triangle")',
     'upper_triangular lower_triangular'),
    ('numbers.take_function("hyperbolic sine") takes a function of every number',
     'applyfunc'),
    # batch 29 (approved by Manish 2026-11-28, M1-M8): SymPy's matrix steps have words
    ('grid.find_staircase_form() (reduced=True for the reduced row echelon form, with the pivot columns printed)',
     'echelon_form rref'),
    ('grid.find_staircase_form(reduced=True, together_with=[5, 10]) carries a right side through the same row steps',
     'rref_rhs'),
    ('grid.do_row_step("swap", rows=[0, 1]) (and "multiply" with row= and by=, "add" with row=, times= and of_row=, '
     '"reorder" with order=)',
     'elementary_row_op row_swap'),
    ('grid.do_row_step("add", row=1, times=-2, of_row=0) does the elementary row steps; a row made by a function of '
     'your own (of its cells, or of two rows) is left to SymPy: as_sympy() of an exact grid gives the Matrix',
     'row_op zip_row_op'),
    ('grid.do_row_step("multiply", row=1, by=3)',
     'row_mult'),
    ('grid.do_row_step("add", row=1, times=-2, of_row=0)',
     'row_add'),
    ('grid.do_row_step("reorder", order=[1, 0]) puts the rows in a new order',
     'permute permuteBkwd permuteFwd permute_rows'),
    ('grid.do_column_step("swap", columns=[0, 1]) (and "multiply", "add" with of_column=, "reorder")',
     'col_op col_swap elementary_col_op'),
    ('grid.do_column_step("reorder", order=[1, 0]) puts the columns in a new order',
     'permute_cols'),
    ('grid.find_fact("adjugate")',
     'adjugate'),
    ('grid.find_fact("cofactors")',
     'cofactor_matrix cofactorMatrix'),
    ('grid.find_fact("cofactor", row=0, column=1)',
     'cofactor'),
    ('grid.find_fact("minor", row=0, column=1)',
     'minor minorEntry'),
    ('grid.find_fact("minor grid", row=0, column=1)',
     'minor_submatrix minorMatrix'),
    ('grid.find_fact("characteristic polynomial") (SymPy works it out by the Berkowitz method)',
     'charpoly berkowitz berkowitz_charpoly berkowitz_minors'),
    ('grid.find_fact("row space")',
     'rowspace'),
    ('grid.find_fact("left eigenvectors")',
     'left_eigenvects'),
    ('sdata.number_grid([[3], [4]]).find_fact("unit length") scales a grid of one row or one column to length 1',
     'normalized'),
    ('sdata.number_grid([["x*y"], ["x + y"]], exactly=True).find_fact("jacobian", letters=["x", "y"])',
     'jacobian'),
    ('grid.check_if_grid_is("positive definite")',
     'is_positive_definite'),
    ('grid.check_if_grid_is("positive semidefinite")',
     'is_positive_semidefinite'),
    ('grid.check_if_grid_is("negative definite")',
     'is_negative_definite'),
    ('grid.check_if_grid_is("negative semidefinite")',
     'is_negative_semidefinite'),
    ('grid.check_if_grid_is("mixed signs")',
     'is_indefinite'),
    ('grid.check_if_grid_is("diagonalizable")',
     'is_diagonalizable'),
    ('grid.check_if_grid_is("power becomes zero")',
     'is_nilpotent'),
    ('grid.check_if_grid_is("anti-symmetric")',
     'is_anti_symmetric'),
    ('grid.check_if_grid_is("square")',
     'is_square'),
    ('grid.check_if_grid_is("all zeros")',
     'is_zero is_zero_matrix'),
    ('grid.check_if_grid_is("identity")',
     'is_Identity'),
    ('grid.check_if_grid_is("almost upper triangle")',
     'is_upper_hessenberg'),
    ('grid.check_if_grid_is("almost lower triangle")',
     'is_lower_hessenberg'),
    ('grid.check_if_grid_is("strongly diagonally dominant")',
     'is_strongly_diagonally_dominant'),
    ('grid.check_if_grid_is("weakly diagonally dominant")',
     'is_weakly_diagonally_dominant'),
    ('grid.check_if_grid_is("staircase form")',
     'is_echelon'),
    ('grid.check_if_grid_is("with letters") (an exact grid may hold letters)',
     'is_symbolic'),
    ('grid.break_down(test_method="diagonal form")',
     'diagonalize'),
    ('grid.break_down(test_method="rank")',
     'rank_decomposition'),
    ('grid.break_down(test_method="two diagonals")',
     'bidiagonal_decomposition bidiagonalize'),
    ('grid.take_inverse(modulo=26) on a grid of whole numbers',
     'inv_mod'),
    ('grid.add_rows([[3, 4]], before_row=1)',
     'row_insert'),
    ('grid.add_columns([[9, 9]], before_column=1)',
     'col_insert'),
    ('grid.remove_rows_by_position(0) (also on an exact grid)',
     'row_del'),
    ('grid.remove_columns_by_position(0) (also on an exact grid)',
     'col_del'),
    ('grid.keep_rows_by_position(0, to=1), then keep_columns_by_position (also on an exact grid)',
     'extract'),
    ('grid.replace_part("diagonal", with_value=0) replaces the diagonal or a triangle (also on an exact grid); a '
     'block copied into any other place is left to SymPy: as_sympy() of an exact grid gives the Matrix',
     'copyin_list copyin_matrix'),
    ('grid.rotate(by_degrees=90) (on an exact grid: whole quarter turns, anticlockwise)',
     'rot90'),
    ('grid.add(1) (on an exact grid: a number, formula text or another grid)',
     'add'),
    ('grid.multiply_as_matrix_by(grid, other_first=True)',
     'rmultiply'),
    ('grid.check_if_same_as(grid) (on an exact grid: SymPy equals)',
     'equals'),
    ('grid.take_matrix_function("power", power=3) (also on an exact grid)',
     'pow'),
    ('grid.take_matrix_function("exp") (on an exact grid any analytic function, or a formula of x)',
     'analytic_func'),
    ('sdata.number_grid(kind="blocks", of=[[grid, grid]]) puts grids side by side and one under another (exact '
     'grids too)',
     'hstack vstack row_join col_join irregular'),
    (_GRID_HAND_OVER
     + ' Matrix methods work (the non-zero values, stacking into a vector and the other matrix '
     'tools)',
     'C D H as_immutable as_mutable as_real_imag atoms companion connected_components '
     'connected_components_decomposition copy doit dual fill free_symbols from_dok get_diag_blocks has '
     'hat is_Matrix is_MatrixExpr iter_items iter_values jordan_block key2bounds key2ij kind lll '
     'lll_transform n one print_nonzero project replace strongly_connected_components '
     'strongly_connected_components_decomposition table to_DM todod todok values vec vech vee wilkinson '
     'xreplace zero'),
]
_SYMPYSTATS = [
    ('sdata.distribution("arcsine", ...) (worked out by SciPy; SymPy\'s exact one: ' 'formula.as_sympy())',
     'Arcsin'),
    ('sdata.distribution("bernoulli", ...) (worked out by SciPy; SymPy\'s exact one: ' 'formula.as_sympy())',
     'Bernoulli'),
    ('sdata.distribution("beta", ...) (worked out by SciPy; SymPy\'s exact one: formula.as_sympy())',
     'Beta'),
    ('sdata.distribution("beta binomial", ...) (worked out by SciPy; SymPy\'s exact one: '
     'formula.as_sympy())',
     'BetaBinomial'),
    ('sdata.distribution("beta prime", ...) (worked out by SciPy; SymPy\'s exact one: ' 'formula.as_sympy())',
     'BetaPrime'),
    ('sdata.distribution("binomial", ...) (worked out by SciPy; SymPy\'s exact one: ' 'formula.as_sympy())',
     'Binomial'),
    ('sdata.distribution("cauchy", ...) (worked out by SciPy; SymPy\'s exact one: ' 'formula.as_sympy())',
     'Cauchy'),
    ('sdata.distribution("chi", ...) (worked out by SciPy; SymPy\'s exact one: formula.as_sympy())',
     'Chi'),
    ('sdata.distribution("chi-square", ...) (worked out by SciPy; SymPy\'s exact one: ' 'formula.as_sympy())',
     'ChiSquared'),
    ('sdata.distribution("burr type iii", ...) (worked out by SciPy; SymPy\'s exact one: '
     'formula.as_sympy())',
     'Dagum'),
    ('sdata.distribution("dirichlet", ...) (worked out by SciPy; SymPy\'s exact one: ' 'formula.as_sympy())',
     'Dirichlet'),
    ('sdata.distribution("whole number uniform", ...) (worked out by SciPy; SymPy\'s exact one: '
     'formula.as_sympy())',
     'DiscreteUniform'),
    ('sdata.distribution("erlang", ...) (worked out by SciPy; SymPy\'s exact one: ' 'formula.as_sympy())',
     'Erlang'),
    ('sdata.distribution("exponentially modified normal", ...) (worked out by SciPy; SymPy\'s exact '
     'one: formula.as_sympy())',
     'ExGaussian'),
    ('sdata.distribution("exponential", ...) (worked out by SciPy; SymPy\'s exact one: '
     'formula.as_sympy())',
     'Exponential'),
    ('sdata.distribution("exponential power", ...) (worked out by SciPy; SymPy\'s exact one: '
     'formula.as_sympy())',
     'ExponentialPower'),
    ('sdata.distribution("F", ...) (worked out by SciPy; SymPy\'s exact one: formula.as_sympy())',
     'FDistribution'),
    ('sdata.distribution("inverse weibull", ...) (worked out by SciPy; SymPy\'s exact one: '
     'formula.as_sympy())',
     'Frechet'),
    ('sdata.distribution("gamma", ...) (worked out by SciPy; SymPy\'s exact one: formula.as_sympy())',
     'Gamma'),
    ('sdata.distribution("inverse gamma", ...) (worked out by SciPy; SymPy\'s exact one: '
     'formula.as_sympy())',
     'GammaInverse'),
    ('sdata.distribution("inverse gaussian", ...) (worked out by SciPy; SymPy\'s exact one: '
     'formula.as_sympy())',
     'GaussianInverse'),
    ('sdata.distribution("geometric", ...) (worked out by SciPy; SymPy\'s exact one: ' 'formula.as_sympy())',
     'Geometric'),
    ('sdata.distribution("gompertz", ...) (worked out by SciPy; SymPy\'s exact one: ' 'formula.as_sympy())',
     'Gompertz'),
    ('sdata.distribution("gumbel", ...) (worked out by SciPy; SymPy\'s exact one: ' 'formula.as_sympy())',
     'Gumbel'),
    ('sdata.distribution("hypergeometric", ...) (worked out by SciPy; SymPy\'s exact one: '
     'formula.as_sympy())',
     'Hypergeometric'),
    ('sdata.distribution("laplace", ...) (worked out by SciPy; SymPy\'s exact one: ' 'formula.as_sympy())',
     'Laplace'),
    ('sdata.distribution("levy", ...) (worked out by SciPy; SymPy\'s exact one: formula.as_sympy())',
     'Levy'),
    ('sdata.distribution("log-logistic", ...) (worked out by SciPy; SymPy\'s exact one: '
     'formula.as_sympy())',
     'LogLogistic'),
    ('sdata.distribution("lognormal", ...) (worked out by SciPy; SymPy\'s exact one: ' 'formula.as_sympy())',
     'LogNormal'),
    ('sdata.distribution("logarithmic", ...) (worked out by SciPy; SymPy\'s exact one: '
     'formula.as_sympy())',
     'Logarithmic'),
    ('sdata.distribution("logistic", ...) (worked out by SciPy; SymPy\'s exact one: ' 'formula.as_sympy())',
     'Logistic'),
    ('sdata.distribution("lomax", ...) (worked out by SciPy; SymPy\'s exact one: formula.as_sympy())',
     'Lomax'),
    ('sdata.distribution("maxwell", ...) (worked out by SciPy; SymPy\'s exact one: ' 'formula.as_sympy())',
     'Maxwell'),
    ('sdata.distribution("moyal", ...) (worked out by SciPy; SymPy\'s exact one: formula.as_sympy())',
     'Moyal'),
    ('sdata.distribution("multinomial", ...) (worked out by SciPy; SymPy\'s exact one: '
     'formula.as_sympy())',
     'Multinomial'),
    ('sdata.distribution("multivariate normal", ...) (worked out by SciPy; SymPy\'s exact one: '
     'formula.as_sympy())',
     'MultivariateNormal'),
    ('sdata.distribution("multivariate t", ...) (worked out by SciPy; SymPy\'s exact one: '
     'formula.as_sympy())',
     'MultivariateT'),
    ('sdata.distribution("nakagami", ...) (worked out by SciPy; SymPy\'s exact one: ' 'formula.as_sympy())',
     'Nakagami'),
    ('sdata.distribution("negative binomial", ...) (worked out by SciPy; SymPy\'s exact one: '
     'formula.as_sympy())',
     'NegativeBinomial'),
    ('sdata.distribution("normal", ...) (worked out by SciPy; SymPy\'s exact one: ' 'formula.as_sympy())',
     'Normal'),
    ('sdata.distribution("pareto", ...) (worked out by SciPy; SymPy\'s exact one: ' 'formula.as_sympy())',
     'Pareto'),
    ('sdata.distribution("poisson", ...) (worked out by SciPy; SymPy\'s exact one: ' 'formula.as_sympy())',
     'Poisson'),
    ('sdata.distribution("power function", ...) (worked out by SciPy; SymPy\'s exact one: '
     'formula.as_sympy())',
     'PowerFunction'),
    ('sdata.distribution("cosine", ...) (worked out by SciPy; SymPy\'s exact one: ' 'formula.as_sympy())',
     'RaisedCosine'),
    ('sdata.distribution("rayleigh", ...) (worked out by SciPy; SymPy\'s exact one: ' 'formula.as_sympy())',
     'Rayleigh'),
    ('sdata.distribution("reciprocal", ...) (worked out by SciPy; SymPy\'s exact one: ' 'formula.as_sympy())',
     'Reciprocal'),
    ('sdata.distribution("skellam", ...) (worked out by SciPy; SymPy\'s exact one: ' 'formula.as_sympy())',
     'Skellam'),
    ('sdata.distribution("t", ...) (worked out by SciPy; SymPy\'s exact one: formula.as_sympy())',
     'StudentT'),
    ('sdata.distribution("trapezoidal", ...) (worked out by SciPy; SymPy\'s exact one: '
     'formula.as_sympy())',
     'Trapezoidal'),
    ('sdata.distribution("triangular", ...) (worked out by SciPy; SymPy\'s exact one: ' 'formula.as_sympy())',
     'Triangular'),
    ('sdata.distribution("uniform", ...) (worked out by SciPy; SymPy\'s exact one: ' 'formula.as_sympy())',
     'Uniform'),
    ('sdata.distribution("irwin-hall", ...) (worked out by SciPy; SymPy\'s exact one: ' 'formula.as_sympy())',
     'UniformSum'),
    ('sdata.distribution("von mises", ...) (worked out by SciPy; SymPy\'s exact one: ' 'formula.as_sympy())',
     'VonMises'),
    ('sdata.distribution("weibull", ...) (worked out by SciPy; SymPy\'s exact one: ' 'formula.as_sympy())',
     'Weibull'),
    ('sdata.distribution("semicircular", ...) (worked out by SciPy; SymPy\'s exact one: '
     'formula.as_sympy())',
     'WignerSemicircle'),
    ('sdata.distribution("wishart", ...) (worked out by SciPy; SymPy\'s exact one: ' 'formula.as_sympy())',
     'Wishart'),
    ('sdata.distribution("yule-simon", ...) (worked out by SciPy; SymPy\'s exact one: ' 'formula.as_sympy())',
     'YuleSimon'),
    ('sdata.distribution("zipf", ...) (worked out by SciPy; SymPy\'s exact one: formula.as_sympy())',
     'Zeta'),
    ('sdata.distribution("normal", average=50, ' 'standard_deviation=10).find_chance_that_value(is_below=60)',
     'P Probability cdf'),
    ('sdata.distribution("normal", average=50, standard_deviation=10).find_average()',
     'E Expectation'),
    ('sdata.distribution("normal", average=50, standard_deviation=10).find_variance()',
     'Variance variance'),
    ('sdata.distribution("normal", average=50, standard_deviation=10).find_standard_deviation()',
     'std'),
    ('sdata.distribution("normal", average=50, standard_deviation=10).find_median()',
     'median'),
    ('sdata.distribution("normal", average=50, standard_deviation=10).find_density_at(60)',
     'density'),
    ('sdata.distribution("normal", average=50, standard_deviation=10).find_percentile(95)',
     'quantile'),
    ('sdata.distribution("normal", average=50, ' 'standard_deviation=10).make_random_numbers(how_many=10)',
     'sample sample_iter'),
    ('sdata.distribution("normal", average=50, standard_deviation=10).show_summary() (with the '
     'skewness, excess kurtosis and entropy)',
     'skewness kurtosis entropy'),
    # batch 29 (approved by Manish 2026-11-28, M9): SymPy distributions simplydata has under another name, with the
    # parameters checked to mean the same (tests/test_matrix_steps.py)
    ('sdata.distribution("inverse gaussian", average=2, shape=3) (SymPy Wald(mean, shape) is the inverse Gaussian)',
     'Wald'),
    ('sdata.distribution("truncated pareto", shape=2.5, scale=1.5, upper_end=6) (SymPy BoundedPareto(alpha, left, '
     'right): shape=alpha, scale=left, upper_end=right)',
     'BoundedPareto'),
    ('sdata.distribution("dirichlet", concentrations=[2, 3, 5]) (SymPy MultivariateBeta is the Dirichlet '
     'distribution)',
     'MultivariateBeta'),
    ('sdata.distribution("matrix normal", averages=[[0, 0]], row_covariance=[[1]], column_covariance=[[1, 0], '
     '[0, 1]]) (SymPy MatrixNormal(M, U, V): averages=M, row_covariance=U, column_covariance=V)',
     'MatrixNormal'),
    ('sdata.distribution("matrix t", averages=[[0, 0]], row_spread=[[1]], column_spread=[[1, 0], [0, 1]], '
     'degrees_of_freedom=5) (SymPy MatrixStudentT(nu, M, Omega, Sigma): degrees_of_freedom=nu, column_spread=Omega, '
     'row_spread=Sigma)',
     'MatrixStudentT'),
    ('sdata.distribution("bernoulli", chance=0.5) (SymPy Coin(p): heads is 1, with chance p)',
     'Coin'),
    ('sdata.distribution("whole number uniform", lowest=1, highest=6) (SymPy Die(6))',
     'Die'),
    (_HAND_OVER
     + ' its other probability tools work (moments, covariance and correlation of random letters, '
     'conditions, processes, random matrices and the distributions simplydata does not have); every '
     'distribution simplydata has: sdata.distribution("normal", average=50, standard_deviation=10)',
     'Benini BernoulliProcess BetaNoncentral CentralMoment ChiNoncentral CircularEnsemble '
     'CircularOrthogonalEnsemble CircularSymplecticEnsemble CircularUnitaryEnsemble '
     'ContinuousDistributionHandmade ContinuousMarkovChain ContinuousRV Covariance CrossCovarianceMatrix '
     'Davis DiscreteDistributionHandmade DiscreteMarkovChain DiscreteRV DiscreteTimeStochasticProcess '
     'ExpectationMatrix FiniteDistributionHandmade FiniteRV FisherZ FlorySchulz GammaProcess '
     'GaussianEnsemble GaussianOrthogonalEnsemble GaussianSymplecticEnsemble GaussianUnitaryEnsemble '
     'GeneralizedMultivariateLogGamma GeneralizedMultivariateLogGammaOmega GeneratorMatrixOf H Hermite '
     'IdealSoliton JointEigenDistribution JointRV Kumaraswamy LogCauchy LogitNormal MatrixGamma Moment '
     'MultivariateEwens MultivariateLaplace NegativeMultinomial NormalGamma PoissonProcess QuadraticU '
     'Rademacher RobustSoliton ShiftedGompertz StochasticProcess StochasticStateSpaceOf '
     'TransitionMatrixOf VarianceMatrix WienerProcess characteristic_function cmoment correlation '
     'coskewness covariance dependent factorial_moment given independent joint_eigen_distribution '
     'level_spacing_distribution marginal_distribution moment moment_generating_function pspace '
     'random_symbols sample_stochastic_process sampling_density smoment where'),
]
_ROLLING = [
    ('table.add_rolling_column("smooth", from_column="temperature", show="average")',
     'mean'),
    ('table.add_rolling_column("smooth", from_column="temperature", show="total")',
     'sum'),
    ('table.add_rolling_column("smooth", from_column="temperature", show="median")',
     'median'),
    ('table.add_rolling_column("smooth", from_column="temperature", show="smallest")',
     'min'),
    ('table.add_rolling_column("smooth", from_column="temperature", show="biggest")',
     'max'),
    ('table.add_rolling_column("smooth", from_column="temperature", show="standard deviation")',
     'std'),
    ('table.add_rolling_column("smooth", from_column="temperature", show="variance")',
     'var'),
    ('table.add_rolling_column("smooth", from_column="temperature", show="skewness")',
     'skew'),
    ('table.add_rolling_column("smooth", from_column="temperature", show="kurtosis", window=4)',
     'kurt'),
    ('table.add_rolling_column("smooth", from_column="temperature", show="count")',
     'count'),
    ('table.add_rolling_column("high", from_column="temperature", show="percentile", percent=90)',
     'quantile'),
    ('table.add_rolling_column("link", from_column="hours", with_column="marks", show="correlation",'
     ' window=3)',
     'corr'),
    ('table.add_rolling_column("joint", from_column="hours", with_column="marks", show="covariance",'
     ' window=3)',
     'cov'),
    ('table.add_rolling_column("smooth", from_column="temperature", window=3, show="average"): show='
     ' the summary, window= the size, sorted_by= the order',
     'agg aggregate window center closed min_periods on step'),
    ('table.add_rolling_column("smooth", from_column="temperature", show="first")', 'first'),
    ('table.add_rolling_column("smooth", from_column="temperature", show="last")', 'last'),
    ('table.add_rolling_column("kinds", from_column="temperature", show="count of different values")', 'nunique'),
    ('table.add_rolling_column("place", from_column="temperature", show="rank")', 'rank'),
    ('table.add_rolling_column("error", from_column="temperature", show="standard error")', 'sem'),
    ('table.add_rolling_column("range_3", from_column="temperature", window=3, by_running=my_range)', 'apply'),
    ('table.add_rolling_column("smooth", from_column="temperature", window=5, window_shape="hann")', 'win_type'),
    (_PANDAS_HAND_OVER + ' the settings of its window object work', 'exclusions method ndim obj pipe'),
]
_EXPANDING = [
    ('table.add_running_column("so_far", from_column="sales", show="average")',
     'mean'),
    ('table.add_running_column("so_far", from_column="sales", show="total")',
     'sum'),
    ('table.add_running_column("so_far", from_column="sales", show="smallest")',
     'min'),
    ('table.add_running_column("so_far", from_column="sales", show="biggest")',
     'max'),
    ('table.add_running_column("so_far", from_column="sales", show="count")',
     'count'),
    ('table.add_running_column("so_far", from_column="sales", show="total"): show= the running '
     'summary, sorted_by= the order',
     'agg aggregate min_periods'),
    ('table.add_running_column("so_far", from_column="sales", show="median")', 'median'),
    ('table.add_running_column("so_far", from_column="sales", show="standard deviation")', 'std'),
    ('table.add_running_column("so_far", from_column="sales", show="variance")', 'var'),
    ('table.add_running_column("so_far", from_column="sales", show="skewness")', 'skew'),
    ('table.add_running_column("so_far", from_column="sales", show="kurtosis")', 'kurt'),
    ('table.add_running_column("so_far", from_column="sales", show="percentile", percent=90)', 'quantile'),
    ('table.add_running_column("so_far", from_column="sales", show="standard error")', 'sem'),
    ('table.add_running_column("so_far", from_column="sales", show="count of different values")', 'nunique'),
    ('table.add_running_column("so_far", from_column="sales", show="rank")', 'rank'),
    ('table.add_running_column("so_far", from_column="sales", show="first")', 'first'),
    ('table.add_running_column("so_far", from_column="sales", show="last")', 'last'),
    ('table.add_running_column("so_far", from_column="sales", with_column="customers", show="correlation")',
     'corr'),
    ('table.add_running_column("so_far", from_column="sales", with_column="customers", show="covariance")',
     'cov'),
    ('table.add_running_column("range_so_far", from_column="sales", by_running=my_range)', 'apply'),
    (_PANDAS_HAND_OVER + ' the settings of its growing window work',
     'center closed exclusions method ndim obj on pipe step win_type window'),
]
_EWM = [
    ('table.add_smoothed_column("smooth", from_column="signal", test_method="exponential", '
     'sorted_by="time") (as ewm(span=3, adjust=False).mean(): each value is weighted from the start)',
     'mean agg aggregate'),
    ('table.add_rolling_column("spread", from_column="sales", weights="exponential", half_life=10, '
     'show="standard deviation", start_from_first_value=False) gives ewm(adjust=True), the weights that start afresh '
     "(the pandas default); start_from_first_value=True, the default, is adjust=False, as simplydata's smoothing",
     'adjust'),
    ('table.add_smoothed_column("smooth", from_column="signal", test_method="exponential", span=3, '
     'sorted_by="time") (alpha=, span=, half_life= or com= sets the weights)',
     'alpha span halflife com'),
    ('table.add_rolling_column("spread", from_column="sales", weights="exponential", half_life=10, '
     'show="standard deviation") (show="variance", "total", "correlation", "covariance")', 'std var sum corr cov'),
    ('table.add_rolling_column("spread", from_column="sales", weights="exponential", half_life=10, '
     'show="variance", empty_cells="leave out") (ewm(ignore_na=True))', 'ignore_na'),
    ('table.add_rolling_column("spread", from_column="sales", weights="exponential", half_life=10, '
     'show="variance", needs_at_least=5)', 'min_periods'),
    ('table.add_rolling_column("recent", from_column="sales", weights="exponential", half_life="2 days", '
     'show="total", sorted_by="date") weighs by time (pandas ewm(times=) gives only the average)', 'times'),
    (_PANDAS_HAND_OVER + ' the settings of its window object work',
     'center closed exclusions method ndim obj on online step win_type window'),
]
_RESAMPLE = [
    ('table.find_average_of("sales", for_each_group_in="date", every="month")',
     'mean agg aggregate'),
    ('table.find_summary_of("sales", show=["total", "smallest", "biggest", "median", "count"], '
     'for_each_group_in="date", every="month")',
     'sum min max median count size first last prod std var sem nunique quantile ohlc'),
    ('table.add_missing_dates("date", every="day")',
     'asfreq'),
    ('table.fill_empty_cells_in("price", with_the="value above")',
     'ffill'),
    ('table.fill_empty_cells_in("price", with_the="value below")',
     'bfill'),
    ('table.fill_empty_cells_in("price", with_the="line between neighbours")',
     'interpolate'),
    ('table.add_missing_dates("date", every="day", with_the="nearest")', 'nearest'),
    ('table.add_column("share", "sales / total(sales) * 100", for_each_group_in="date", every="month")',
     'transform'),
    ('table.find_summary_of("sales", show=[my_measure], for_each_group_in="date", every="month") runs your own '
     'function on each month (table.run_on_each_group runs one on the rows of each group)', 'apply'),
    (_PANDAS_HAND_OVER + ' the other resampling steps work (the groups themselves)',
     'a ax binner get_group groups indices ndim ngroups pipe'),
]

# pointer sweep (2026-11-30): the R function names, statsmodels classes and other tools' names that the replication
# of their user guides typed first and found no pointer for (or a wrong one). R names with a dot (t.test,
# kappam.fleiss) are looked up whole: sdata.help("t.test") never reads the part after the dot.
_SWEEP_TABLE = [
    # R tests and effect sizes
    ('table.compare_averages_of("marks", for_each_group_in="breakfast") for two groups, '
     'table.compare_average_to("marks", 60) for one group, or table.compare_before_and_after("Maths", "Science") for '
     "pairs", "t.test"),
    ('table.compare_averages_of("marks", for_each_group_in="breakfast"), which prints Hedges\' g (the difference in '
     "standard deviations) next to the test", "cohens_d cohen.d hedges_g hedges glass_delta"),
    ('table.explain("marks", using=["class", "breakfast"], table_of_tests="type 2"), which prints partial '
     'eta-squared; table.compare_averages_of("marks", for_each_group_in="class") prints omega-squared',
     "eta_squared etaSquared omega_squared epsilon_squared"),
    ('table.compare_each_pair_of("marks", for_each_group_in="class", based_on="ranks", test_method="dunn")',
     "DunnTest dunnTest dunn_test dunn.test kwAllPairsDunnTest"),
    ('table.compare_each_pair_of("marks", for_each_group_in="class", test_method="games-howell")',
     "games_howell_test GamesHowellTest gamesHowellTest"),
    ('table.compare_each_pair_of("marks", for_each_group_in="class", test_method="scheffe")',
     "ScheffeTest scheffe_test scheffe.test"),
    ('table.compare_each_pair_of("marks", for_each_group_in="class", test_method="tukey")',
     "TukeyHSD tukey_hsd HSD.test pairwise_tukeyhsd"),
    ('table.compare_each_pair_of("marks", for_each_group_in="class")', "pairwise.t.test"),
    ('table.compare_each_pair_of("marks", for_each_group_in="class", based_on="ranks")', "pairwise.wilcox.test"),
    ('table.compare_each_pair_of("marks", for_each_group_in="class", show="letters")',
     "multcompLetters cld multcompView"),
    ('table.compare_shape_to("marks", "normal", test_method="lilliefors")', "lillie.test lilliefors"),
    ('table.compare_shape_to("marks", "normal", test_method="jarque-bera")', "jarque.bera.test"),
    ('table.compare_shape_to("marks", "normal")', "shapiro.test"),
    ('table.show_rows_with_outliers("marks", test_method="grubbs")', "grubbs.test"),
    ('table.compare_before_and_after("Maths", "Science")', "exact2x2 mcnemar.test SIGN.test"),
    ('table.compare_averages_of("marks", for_each_group_in="class", based_on="ranks")', "kruskal.test wilcox.test"),
    ('table.compare_averages_of("marks", for_each_group_in="breakfast", same_within=[-5, 5])',
     "t_TOST tsum_TOST TOSTtwo tost"),
    ('table.compare_matched_columns("week_0", "week_4", "week_8")', "friedman.test"),
    ('table.compare_counts_of("passed", for_each_group_in="breakfast")', "chisq.test fisher.test"),
    ('table.find_correlation_between("hours", "marks")', "cor.test"),
    ('table.compare_spreads_of("marks", for_each_group_in="class")', "leveneTest var.test bartlett.test fligner.test"),
    ('table.find_correlation_between("device_a", "device_b"), or table.find_agreement_between("device_a", "device_b", '
     'test_method="lin") for agreement', "CCC lin.test"),
    # mixed models, other models, imputation (R lme4, nlme, afex, nnet, MASS, mice)
    ('table.explain("marks", using=["hours"], grouped_by="school")', "lme mixedlm MixedLM lmer4"),
    ('table.compare_averages_of("density", for_each_group_in="hour", matched_by="flask")',
     "aov_car aov_ez aov_4 AnovaRM ezANOVA anova_test"),
    ('table.explain("class", using=["hours"], outcome="groups")', "multinom MNLogit mlogit"),
    ('table.explain("class", using=["hours"], outcome="ordered groups", in_order=["A", "B", "C"])',
     "polr clm OrderedModel ologit"),
    ('table.explain("marks", using=["hours", "sleep"], empty_cells="multiple imputation")',
     "mice pool MICE MICEData"),
    ('table.find_agreement_between("nurse_rating", "doctor_rating") for raters, or table.explain("marks", using=["hours"], '
     'grouped_by="school"), which prints the intraclass correlation (ICC) of a mixed model', "ICC icc icc_mixed"),
    ('table.fit_line(x="device_a", y="device_b", test_method="deming"), or test_method="passing-bablok"',
     "deming mcreg passing_bablok PaBa"),
    # statsmodels classes and formula names
    ('table.explain("marks", using=["hours", "breakfast"])', "OLS GLM dmatrices add_constant"),
    ('table.explain("passed", using=["hours"], outcome="yes or no")', 'Logit'),
    ('table.explain("passed", using=["hours"], outcome="yes or no", link="probit")', 'Probit'),
    ('table.explain("days_absent", using=["hours"], outcome="counts")', "Poisson"),
    ('table.explain("marks", using=["hours"], grouped_by="school", effects="for the whole population")',
     "GEE fit_gee explain_with_gee"),
    ('table.explain("price", using=["shop"], weights="count")', "WLS"),
    ('table.explain("marks", using=["hours"], spread_changes_with="school")', "GLS"),
    ('table.add_predicted_column("marks", using=["hours"])', "fittedvalues"),
    ('table.add_predicted_column("marks", using=["hours"], show="residuals"): what is left over after the '
     "prediction (statsmodels res.resid); Pearson and deviance residuals: table.check_model_of(...)",
     "resid resid_pearson resid_deviance resid_response residuals"),
    ('table.show_rows_that_pull_model("marks", using=["hours", "breakfast"])', "influence_plot"),
    ('table.compare_to_truth("rapid_test", truth="infected")', "pred_table"),
    ('table.find_columns_that_predict("marks", using=["hours", "sleep", "breakfast"])', "fit_regularized"),
    ('table.find_survival_over_time(time="days", event="died")', "SurvfuncRight survfunc"),
    ('table.explain_survival(time="days", event="died", using=["age"])', "PHReg phreg cox.zph"),
    ('table.compare_percent_to("passed", value="yes", percent=50)', 'proportion_confint binom.test'),
    ('table.compare_percent_to("passed", value="yes", percent=50) for one percent against a number, or '
     'table.compare_risks("died", for_each_group_in="treatment", against="usual care") for the percents of two '
     'groups', 'prop.test'),
    ('table.compare_risks("died", for_each_group_in="treatment", against="usual care")',
     "Table2x2 epi.2by2 riskratio.wald"),
    ('table.compare_balanced_groups_of("re78", for_each_group_in="treat", allowing_for=["age", "educ"])',
     "TreatmentEffect bal.tab love.plot"),
    ('table.find_principal_components_of() shows how each column takes part; '
     'table.add_principal_components(how_many=2) adds the new columns PC1 and PC2 to each row',
     'PCA principal princomp'),
    ('table.find_hidden_factors_behind(["q1", "q2", "q3", "q4", "q5", "q6"])',
     "Factor fa.parallel KMO omega"),
    ('table.find_hidden_factors_behind(["q1", "q2", "q3", "q4", "q5", "q6"], rotation="varimax")',
     "Varimax GPForth"),
    ('table.find_hidden_factors_behind(["q1", "q2", "q3", "q4", "q5", "q6"], rotation="oblimin")',
     "GPFoblq quartimin"),
    ('table.check_hidden_factors(measured_by={"visual": ["x1", "x2", "x3"], "speed": ["x7", "x8", "x9"]})',
     "fitMeasures parameterEstimates"),
    ('table.find_reliability_of(["item_1", "item_2", "item_3"])', "scoreItems"),
    # R agreement, diagnostic tests, survival and planning names
    ('table.find_agreement_between("nurse_rating", "doctor_rating")', "kappam.light"),
    ('table.find_agreement_between("nurse_rating", "doctor_rating", test_method="krippendorff")', "kripp.alpha krippalpha"),
    ('table.find_limits_of_agreement("device_a", "device_b")', "bland.altman.stats"),
    ('table.compare_to_truth("rapid_test", truth="infected")', "epi.tests"),
    ('table.compare_accuracy("crp", "procalcitonin", truth="infected")', "roc.test"),
    ('table.find_survival_over_time(time="days", event="died", for_each_group_in="treatment", allowing_for=["age"])',
     "adjustedsurv"),
    ('table.explain_survival(time="months", event="outcome", value="relapse", competing_with="death", using=["age"], '
     'test_method="fine-gray")', "FGR"),
    ('table.combine_studies(names="trial", events=["tb_vaccinated", "tb_unvaccinated"], out_of=["vaccinated", '
     '"unvaccinated"])', "rma.uni rma.mh"),
    # R vegan, clusters, places, extremes and time series
    ('table.add_nmds(columns=[...])', "isoMDS stressplot"),
    ('table.add_diversity_columns(columns=["blaTEM", "sul1"])', "fisher.alpha"),
    ('table.add_clusters(how_many=3)', "pam agnes diana clara fanny cutree"),
    ('table.add_clusters(how_many="automatic")', "clusGap"),
    ('table.find_distances_between_rows(columns=[...], measure="bray-curtis")', "daisy"),
    ('table.find_autocorrelation_of("zinc", x="east", y="north")', "moran.plot moran.test lm.morantest"),
    ('table.find_average_direction_of("current_direction", full_turn=360)', "mean.circular"),
    ('table.compare_shape_to("current_direction", shape="even around the circle", full_turn=360)', "rayleigh.test"),
    ('table.find_return_levels_of("sea_level", once_in=[10, 100])', "return.level gev gpd"),
    ('table.check_steady_over_time("signal", sorted_by="time")', "adf.test kpss.test PP.test ur.df ndiffs nsdiffs"),
    ('table.forecast("visitors", sorted_by="month", repeats_every="year")',
     "Arima auto.arima ses holt get_forecast"),
    ('table.compare_forecasts_for("visitors", sorted_by="month", repeats_every="year")', "tsCV"),
    ('table.find_best_power_of("days")', "BoxCox.lambda"),
    ('table.find_change_points_in("nitrate", sorted_by="date")', "cpt.var cpt.np"),
    # book gaps, batch E1 (2026-12-20): Pettitt's test is based_on="ranks"
    ('table.find_change_points_in("nitrate", sorted_by="date", based_on="ranks"), Pettitt\'s test of one change',
     "pettitt.test pettitt pettitt_test"),
    ('table.find_spectrum_of("signal", sorted_by="time")', "spectrum randlsp"),
    # statsmodels result attributes on the table a model word gives back
    ("table.show(): the table a model word gives back has one row for each term, with its estimate, interval and "
     "p-value", "params pvalues bse conf_int tvalues"),
    ("table.count_rows()", "nobs"),
    # pandas and Polars names a beginner guesses
    ('table.keep_rows_where("marks", is_above=60)', "filter_rows select_rows show_rows_where"),
    ('table.keep_columns("name", "marks")', "select_columns"),
    ('table.remove_columns("height")', "delete_columns drop_columns"),
    ('table.remove_rows_where("marks", is_below=50)', "delete_rows drop_rows remove_row"),
    ('table.sort_by("marks")', "sort_rows"),
    ('table.rename_column("marks", "score")', "rename_col"),
    ('table.find_average_of("marks")', "find_mean_of"),
    ('table.find_total_of("marks")', "find_sum_of"),
    ('table.find_biggest_of("marks")', "find_max_of"),
    ('table.find_smallest_of("marks")', "find_min_of"),
    ('table.find_most_common_of("class")', "find_mode_of"),
    ('table.find_summary_of("marks", show=["variance", "standard error", "skewness", "kurtosis"])',
     "find_variance_of"),
    ('table.find_percent_of_rows_where("marks", is_above=60), which gives the matching rows too',
     "count_rows_where"),
    ('table.fill_empty_cells_in("price", with_the="value above")', "fill_missing"),
    ('table.remove_rows_with_empty_cells_in("price")', "drop_missing"),
    ('table.count_empty_cells_in()', "count_missing"),
    ('table.show_duplicate_rows()', "count_duplicate_rows add_is_duplicate_column"),
    ('table.add_rows_from(other_table)', "add_row add_rows"),
    ('table.save("results.csv")', "export write to_file"),
    ('sdata.table("my_file.csv")', "load"),
    ('table.get_column_names()', "show_columns"),
    ('table.show_first_rows(5)', "show_rows"),
    ('table.get_row(0)', "show_row get_rows"),
    ('table.get_column("marks")', "show_column"),
    ('table.count_rows(), which is 0 for an empty table', "check_if_empty empty"),
    ('table.count_different_values_in("name"), the same as table.count_rows() when every value is different',
     "check_if_unique"),
    ('table.show_rows_with_empty_cells_in("price")', "keep_rows_with_empty_cells_in"),
    ('table.turn_into_numbers("marks")', "turn_into_whole_numbers"),
    ('table.keep_biggest_rows(1, by="marks")', "find_row_with_biggest"),
    ('table.start_chart().draw_bars(x="class", y="marks")', "plot_bar"),
]

# habits batch (2026-11-30): the pandas names a beginner guesses that the pointer sweep left without a pointer, each
# target checked against the word's options; and R's pairs(), which means two jobs (emmeans pairs() and graphics
# pairs())
_HABITS_TABLE = [
    ('table.change_column("marks", by_running=my_function): your own function, given each row (row["marks"] is its '
     "value), one column at a time", "applymap"),
    ('table.find_total_of("visitors", for_each_group_in="month", every="year") (or find_average_of ... the same way): '
     "dates grouped into months, weeks or years", "resample"),
    ('table.add_smoothed_column("smooth", from_column="visitors", test_method="exponential", half_life=3, '
     'sorted_by="month", for_each_group_in="museum"), or table.add_rolling_column(..., weights="exponential", '
     'show="standard deviation")', "ewm"),
    ('table.add_column("total", "marks + hours"), one column at a time', "add_columns"),
    ('table.count_rows(for_each_group_in="class"), or table.count_each("class")', "find_count_of"),
    ('table.find_summary_of("marks", show=["range"])', "find_range_of"),
    ('table.change_column("marks", value=75, in_rows_where="name == \'Asha\'"): a value in the rows that meet a '
     "condition (pandas df.loc[...] = 75)", "set_cell set_cell_at set_value change_cell_at change_value"),
    ('table.move_columns("marks", "hours", to="start") puts columns in the order you list them; in name order: '
     "table.keep_columns(*sorted(table.get_column_names()))", "sort_columns"),
    ('table.compare_each_pair_of("marks", for_each_group_in="class") compares each pair of groups (R emmeans '
     "pairs()); sdata.draw_all_pairs(table) draws every pair of number columns (R pairs())", "pairs"),
    # reflex sweep (2026-12-02): the names a programmer guesses by analogy with the find_ words
    ('table.find_smallest_of("marks", for_each_group_in="class")', "find_minimum_of"),
    ('table.find_biggest_of("marks", for_each_group_in="class")', "find_maximum_of"),
    ('table.find_summary_of("marks", show=["first"], for_each_group_in="class") gives the first value in each group; '
     'table.keep_first_rows(1, for_each_group_in="class") keeps the whole first row of each group', "find_first_of"),
    ('table.find_summary_of("marks", show=["last"], for_each_group_in="class") gives the last value in each group; '
     'table.keep_last_rows(1, for_each_group_in="class") keeps the whole last row of each group', "find_last_of"),
    ('table.find_summary_of("marks", show=["skewness"])', "find_skewness_of"),
    ('table.find_summary_of("marks", show=["kurtosis"])', "find_kurtosis_of"),
    ('table.find_summary_of("marks", show=["standard error"])', "find_standard_error_of"),
    ('table.find_summary_of("marks", show=["percentile 25", "median", "percentile 75"])', "find_quartiles_of"),
    ('table.find_summary_of("marks", show=["interquartile range"])', "find_interquartile_range_of"),
    ('table.find_summary_of("marks", show=["coefficient of variation"])', "find_coefficient_of_variation_of"),
]

# real-chains names (approved by Manish 2026-11-30): the parent names of the jobs the real-chains replay found, each
# pointing to the new or existing word and option that does the job
_REAL_CHAINS_TABLE = [
    ('table.replace_values_in("country", is_not_one_of_most_common=10, with_value="Other") puts every value that is '
     'not one of the 10 most common under "Other"; table.keep_rows_where("country", is_one_of_most_common=5) keeps '
     "the rows of the 5 most common", "fct_lump fct_lump_n fct_other"),
    ('chart.draw_count_bars(x="name").order_x(biggest_first=True): the bars in order of how often each value occurs',
     "fct_infreq"),
    ('table.add_column("days", by_subtracting=["end", "start"]): the whole days between two date columns '
     '(counted_in="hours", "weeks" or "months" for other units)', "difftime timedelta relativedelta"),
    ('table.explain("passed", using=["hours"], outcome="yes or no", show="changes in chance"): how much the chance '
     "of yes changes for one more of each column (average marginal effects)",
     "get_margeff margeff avg_slopes marginaleffects"),
    ('table.explain("marks", using=["hours"], robust_errors="school"): errors that allow rows of the same school to '
     "be alike (cluster-robust)", "vcovCL"),
    # book gaps, batch E2 (2026-12-20): car::linearHypothesis is explain(test_whether=), not compare_models
    ('table.explain("marks", using=["hours", "sleep"], test_whether="hours = sleep"): a test of an equation of the '
     'effects (several together: test_whether=["hours = 0", "sleep = 0"])',
     "linearHypothesis linear_hypothesis"),
    # R multcomp::glht() is not the same job: it gives each equation its own test, adjusted for testing several
    ('table.explain("marks", using=["hours", "sleep"], test_whether="hours = sleep") tests one equation, or a list '
     "as one joint test; R multcomp::glht() instead gives each equation its own test, adjusted for testing several "
     "at once, which simplydata does not do (compare_each_pair_of adjusts the tests of pairs of groups)", "glht"),
    ('table.find_correlation_between("hours", "marks", "height") gives the square table of correlations, then '
     ".start_chart().draw_heatmap(with_numbers=True) draws it", "corrplot ggcorrplot"),
]
_REAL_CHAINS_CHART = [
    ('chart.draw_boxes(x="class", y="marks", drawn_as="boxes in boxes")', "boxenplot lvplot geom_lv"),
    ('chart.draw_heatmap(x="shop", y="fruit", value="count").use_colour_scale("viridis", log_scale=True)',
     "LogNorm scale_fill_log10 scale_colour_log10 use_log_scale_colour log_colour"),
    ('chart.draw_qq_dots("marks", against="hours"): the values of one column against those of another',
     "qqplot_2samples"),
]

# missing-pieces names (approved by Manish 2026-11-30, design_evidence_private/missing_pieces_names_2026-11-30.md):
# the parent names of the 25 jobs, each pointing to the new or existing word and option that does it
_MISSING_PIECES_SDATA = [
    ('sdata.use_style("presentation"): one look for every chart from now on in this script (matplotlib '
     "plt.style.use, seaborn set_theme); a dict of matplotlib settings or a .mplstyle file works too",
     "set_theme set_style rcParams rc style use_style_everywhere use_style_for_every_chart"),
    ('sdata.use_colours("Set2"): the colours of every chart from now on in this script (seaborn set_palette)',
     "set_palette"),
    ('table.turn_into_lengths_of_time("seconds", counted_in="seconds") turns a column of numbers, or of text such '
     'as "2 hours", into lengths of time, on a table', "to_timedelta duration"),
]
_MISSING_PIECES_TABLE = [
    ("table.add_columns_from(marks): the columns of another table beside these, row by row (pandas "
     "pd.concat([names, marks], axis=1), Polars hstack)", "hstack add_columns_side_by_side put_columns_beside "
     "cbind bind_cols"),
    ('table.turn_into_lengths_of_time("seconds", counted_in="seconds"): numbers, or text such as "2 hours", '
     "become lengths of time", "to_timedelta duration turn_into_durations turn_into_time_spans"),
    ('table.add_predicted_column("marks", using=["hours"], show="residuals")', "add_residual_column"),
    ('table.get_different_values_in("class"): the different values of a column, to loop over the groups (for c in '
     "...)", "find_unique_values_in split_into_groups"),
]
_MISSING_PIECES_CHART = [
    ("chart.make_copy(), as in backup = chart.make_copy(): one chart as the start of two", "copy deepcopy clone"),
    ("chart.set_space_around_data(0.2): a fifth of the data's range on each side; 0 lets the data touch the edges "
     "(matplotlib ax.margins)", "margins set_xmargin set_ymargin set_margins add_space_around hide_margins"),
]
_MISSING_PIECES_NUMBERS = [
    ("numbers.make_copy(), as in backup = numbers.make_copy() (grid.make_copy() and block.make_copy() the same)",
     "copy deepcopy clone"),
    ("numbers.keep_numbers_where(numbers % 2 == 0) keeps the even ones: numbers % 2 gives the remainders and "
     "numbers // 2 the whole parts, rounded down, as new numbers (NumPy a % 2, a // 2)", "mod remainder"),
]

_HABITS_SDATA = [
    ("table.show(rows=50) shows 50 rows; table.show() shows them all (up to 1000)", "options"),
]

_SWEEP_SDATA = [
    ('sdata.find_how_many_needed(effect_size=0.5, power=0.8)',
     "pwr.t.test power.t.test pwr.anova.test pwr.r.test pwr.chisq.test cohen.ES TTestIndPower "
     "TTestPower FTestAnovaPower GofChisquarePower pwrss.t.2means"),
    ("sdata.find_how_many_needed(effect_size=0.5, power=0.8, same_within=[-0.5, 0.5])", "power_t_TOST"),
    ('sdata.compare_counts(counts=[[20, 5], [12, 30]], test_method="barnard")', "exact.test"),
    ('sdata.make_design_table({"temperature": [10, 20], "salinity": [30, 35]}, repeats=3, with_seed=1)',
     "agricolae design.bib"),
]

_SWEEP_CHART = [
    ('chart.fit_dose_response()', "draw_dose_response plot_dose_response"),
    ("chart.fit_line()", "draw_regression draw_fitted_line draw_trend_line draw_regression_line abline_plot"),
    ('chart.draw_cumulative_share(x="marks")', "draw_ecdf"),
    ('chart.draw_dots(x="hours", y="marks")', "draw_points"),
    ('chart.label_x("Hours") and chart.label_y("Marks")', "set_axis_labels"),
    ('chart.hide_frame("top", "right")', "hide_spines"),
    ("chart.set_range_x(0, 6) and chart.set_range_y(0, 20)", "set_range"),
    ('chart.draw_forest_plot(x="estimate", y="measure")', "forest"),
]

# statsmodels deep check (2026-12-01): the pointers that led to a word doing another job, each now to the word and
# option that does the parent's job (checked by running it: tests/test_statsmodels_fixes.py), or to an honest
# hand-over where simplydata has no word for it
_SM = "statsmodels (sm = statsmodels.api, smf = statsmodels.formula.api)"
_SM_HAND_OVER = f"table.as_pandas() hands the table to pandas (df below), where {_SM} does it:"
_STATSMODELS_TABLE = [
    ('table.explain("marks", using=["class", "breakfast"], table_of_tests="type 2") prints the ANOVA table of one '
     'model, as statsmodels anova_lm(model, typ=2) (table_of_tests="type 3" as typ=3 with sum-to-zero coding, '
     '"in order" as typ=1); two models compared, anova_lm(small, big), is table.compare_models("marks", '
     'using=["hours"], against=["hours", "breakfast"])', "anova_lm"),
    ('table.explain("days_absent", using=["hours"], outcome="counts that vary a lot") fits negative binomial '
     "regression, as statsmodels sm.NegativeBinomial and smf.negativebinomial (NB2); outcome=\"counts\" is Poisson "
     "regression. The negative binomial GLM family and link with a fixed alpha are left to statsmodels: "
     'table.as_pandas(), then smf.glm("days_absent ~ hours", data=df, '
     "family=sm.families.NegativeBinomial(alpha=1.0)).fit()", "NegativeBinomial negativebinomial glm.nb"),
    ('table.explain("days_absent", using=["hours"], outcome="counts") fits Poisson regression, as statsmodels '
     'smf.poisson and sm.Poisson; the Poisson distribution itself is sdata.distribution("poisson", average=3)',
     "poisson"),
    ('table.explain("passed", using=["hours"], outcome="yes or no") fits the binomial model, logistic regression, as '
     "statsmodels sm.GLM(y, X, family=sm.families.Binomial()); the binomial distribution itself is "
     'sdata.distribution("binomial", tries=10, chance=0.3)', "Binomial"),
    ('table.explain("sea_level", using=["year"], neighbours_alike_in_order_of="year") fits a regression whose errors '
     "are alike in time order, AR(1) (R nlme::gls() with corAR1, or corCAR1 when the gaps are uneven). statsmodels "
     "sm.GLSAR(y, X, rho=1).iterative_fit() fits the same model by iterated least squares instead of REML, so its "
     "numbers differ a little", "GLSAR glsar corAR1 corCAR1"),
    ('table.compare_average_to("marks", 60) gives the statistic of statsmodels ztest(x1, value=60), made with the '
     "sample's own standard deviation, and takes its p-value from the t curve (the one-sample t-test), the right "
     "curve when the standard deviation is estimated; ztest takes it from the normal curve, so its p-value is a "
     'little smaller. test_method="z" with standard_deviation=10 is the z-test with a known standard deviation. '
     "For ztest's own p-value: table.as_pandas(), then "
     'statsmodels.stats.weightstats.ztest(df["marks"], value=60)', "ztest"),
    # statsmodels batch 6 (approved by Manish 2026-12-03, 6.1): the z-test is a value of p_value_by=
    ('table.compare_percent_to("passed", value="yes", percent=50, p_value_by="formula") gives the z-test of one '
     "percent (statsmodels proportions_ztest with prop_var=0.5, the variance at the percent tested, as R "
     "prop.test(correct = FALSE)); without p_value_by= it is the exact binomial test (statsmodels binom_test), the "
     "safer test for small counts. statsmodels' own default prop_var=False takes the variance at the data's percent "
     "instead: table.as_pandas(), then statsmodels.stats.proportion.proportions_ztest(count=78, nobs=180, value=0.5) "
     "(two groups: count=[53, 25], nobs=[115, 65]; the word is compare_risks)", "proportions_ztest"),
    ('table.explain("days_absent", using=["hours"], outcome="counts", link="identity") uses the identity link '
     "(statsmodels sm.families.links.Identity()); a grid with 1 on the diagonal is "
     'sdata.number_grid(kind="identity", size=3) (NumPy identity, SymPy Identity)', "Identity identity"),
    ('table.explain("days_absent", using=["hours"], outcome="counts", link="log") uses the log link, the default '
     "for counts (statsmodels sm.families.links.Log()); the log of numbers is numbers.take_log()", "Log log"),
    ('table.explain("days_absent", using=["hours"], outcome="counts", link="sqrt") uses the square-root link '
     "(statsmodels sm.families.links.Sqrt())", "Sqrt"),
    ("numbers.take_square_root() takes the square root of numbers (NumPy sqrt; in a formula, sqrt(x)); the "
     "square-root link of a model (statsmodels sm.families.links.Sqrt()) is "
     'table.explain("days_absent", using=["hours"], outcome="counts", link="sqrt")', "sqrt"),
    ('table.find_agreement_between("rater_1", "rater_2", "rater_3"): three or more columns of ratings, one for each '
     "rater, give Fleiss' kappa (statsmodels fleiss_kappa); two columns give Cohen's kappa",
     "fleiss_kappa kappam_fleiss kappam.fleiss"),
    (f'{_SM_HAND_OVER} sm.graphics.plot_regress_exog(smf.ols("marks ~ hours + breakfast", data=df).fit(), '
     '"hours") draws the four pictures of one column in a fitted model; simplydata has no word for it. '
     'table.check_model_of("marks", using=["hours", "breakfast"]) draws the checking pictures of the whole model',
     "plot_regress_exog"),
    ('table.find_autocorrelation_of("sea_level", sorted_by="year", rows_back=5, show="partial") gives the partial '
     'autocorrelation, as statsmodels pacf(x, nlags=5, method="ldb") and R pacf()',
     "pacf partial_autocorrelation"),
    (f"{_SM_HAND_OVER} R forecast's thetaf() has its nearest statsmodels model, and simplydata's forecast does not "
     "offer it (its ets() and stlf() are table.forecast(..., trend=\"automatic\", season=\"automatic\") and "
     'test_method="season removed first"). thetaf(): '
     'statsmodels.tsa.forecasting.theta.ThetaModel(df["visitors"], period=12).fit().forecast(12) (one museum, with '
     "the month as the index); tbats() has no statsmodels version (R forecast::tbats())", "thetaf tbats"),
    ('table.add_smoothed_column("smooth", from_column="sea_level", sorted_by="year", test_method="lowess", '
     "smoothness=0.3) adds the LOWESS line as a column, as statsmodels lowess(y, x, frac=0.3, it=3, delta=0.01 * "
     "the range of x) and R lowess(); chart.draw_smooth_line() draws it", "lowess"),
]
# statsmodels batch 1 (approved by Manish 2026-12-03): the one-job tasks now done by a word
_STATSMODELS_BATCH_1_TABLE = [
    ('table.compare_shape_to("marks", "normal", test_method="anderson-darling") runs statsmodels normal_ad (as R '
     "nortest::ad.test())", "normal_ad ad.test"),
    ('table.add_adjusted_p_value_column(test_method="two-stage") runs statsmodels fdrcorrection_twostage(method='
     '"bky"), the two-stage false discovery rate', "fdrcorrection_twostage"),
    ('table.add_previous_value_column("sales_back", from_column="sales", rows_back=[1, 2, 3]) adds the values 1, 2 '
     'and 3 rows back as "sales_back_1", "sales_back_2" and "sales_back_3" (the values of statsmodels add_lag)',
     "add_lag add_lag_column add_lag_columns add_lagged_column add_lagged_columns"),
    ('table.find_correlation_between("marks", "hours", test_method="spearman") is the rank correlation of '
     "statsmodels corr_rank (SciPy spearmanr)", "corr_rank"),
    ('table.compare_shapes_of("marks", for_each_group_in="breakfast", test_method="runs") runs statsmodels '
     "runstest_2samp, the Wald-Wolfowitz runs test of two groups", "runstest_2samp"),
    ('table.compare_each_pair_of("passed", for_each_group_in="class", based_on="percents", value="yes", '
     'against="red") runs statsmodels proportions_chisquare_pairscontrol (each percent against the control group, '
     "Holm's correction)", "proportions_chisquare_pairscontrol"),
    ('table.check_steady_over_time(["signal", "vibration"], sorted_by="time") runs statsmodels coint, the '
     "Engle-Granger test of whether columns wander together", "coint check_cointegration_of"),
    ('table.find_correlation_between(["hours", "sleep"], ["marks", "days_absent"]) gives the canonical correlation '
     "of the two sets of columns (statsmodels CanCorr, as R cancor())", "CanCorr cancor find_canonical_correlation_between"),
    ('table.explain(["marks", "hours"], using=["sleep", "class"]) explains the columns together (statsmodels '
     "MultivariateLS, with Pillai's trace of each term)", "MultivariateLS"),
    ('table.explain("marks", using=["hours", "sleep"], split_gap_between="breakfast") splits the gap between two '
     "groups (statsmodels OaxacaBlinder(...).two_fold())", "OaxacaBlinder oaxaca"),
    ('table.compare_forecasts_for("visitors", sorted_by="month", test_method=["average", "last value"]) with two '
     "methods adds the Diebold-Mariano test of their errors (R forecast::dm.test(); statsmodels "
     "diebold_mariano_test is the same test)", "diebold_mariano_test dm.test"),
    ('table.compare_counts_to("breakfast", expected={"yes": 0.6, "no": 0.4}, test_method="cressie-read") is the '
     "Cressie-Read power divergence of statsmodels powerdiscrepancy (SciPy power_divergence, lambda 2/3)",
     "powerdiscrepancy"),
    ('table.find_likely_values_below_limit_of("arsenic", flagged_in=flag_column) runs statsmodels impute_ros '
     "(regression on order statistics, as R NADA::ros()); flag_column is the name of the True/False column that is "
     "True for the values below the limit", "impute_ros ros"),
    ('table.compare_counts_to("days_absent", expected=table.fit_distribution_to("days_absent", "poisson")) compares '
     "the counts with a fitted distribution, the degrees of freedom reduced by the fitted parameters (as statsmodels "
     "gof_chisquare_discrete, R fitdistrplus::gofstat())", "gof_chisquare_discrete gofstat"),
]

# statsmodels batch 2 (approved by Manish 2026-12-03): regression checks, robust errors, non-nested models
_STATSMODELS_BATCH_2_TABLE = [
    ('table.explain("sales", using=["customers"], robust_errors="in time order") gives Newey-West errors that allow '
     "rows near each other in table order to be alike (statsmodels cov_type=\"HAC\", R sandwich::NeweyWest); "
     "rows_back= sets the lag", "cov_hac NeweyWest newey_west hac"),
    ('table.explain("sales", using=["customers"], robust_errors=["shop", "in time order"]) gives Newey-West errors '
     'within each shop (statsmodels cov_type="hac-panel")', "cov_nw_panel"),
    ('table.explain("forest", using=["population"], robust_errors=["country", "year"]) gives two-way cluster-robust '
     "errors (statsmodels cov_type=\"cluster\" with two columns, R sandwich::vcovCL(cluster = ~country + year))",
     "cov_cluster_2groups"),
    ('table.compare_models("marks", using=["hours"], against=["sleep"], test_method="j") runs the J test of two '
     "non-nested models both ways (statsmodels compare_j, R lmtest::jtest())", "compare_j jtest"),
    ('table.compare_models("marks", using=["hours"], against=["sleep"], test_method="cox") runs the Cox test of two '
     "non-nested models both ways (statsmodels compare_cox, R lmtest::coxtest())", "compare_cox coxtest"),
    ('table.compare_models("marks", using=["hours"], against=["sleep"], test_method="combined model") tests each '
     "model against one with the columns of both (statsmodels compare_encompassing, R lmtest::encomptest())",
     "compare_encompassing encomptest"),
    ('table.check_model_of("marks", using=["hours", "sleep"], show="numbers") gives the Durbin-Watson statistic, the '
     "Goldfeld-Quandt test, White's specification test and the RESET, Harvey-Collier, Rainbow and Lagrange "
     "multiplier tests of a straight line as rows (statsmodels.stats.diagnostic, as R lmtest)",
     "durbin_watson dwtest het_goldfeldquandt gqtest spec_white linear_reset resettest linear_harvey_collier "
     "harvtest linear_rainbow raintest linear_lm"),
    ('table.check_model_of("signal", using=["vibration"], sorted_by="time", rows_back=4, show="numbers") adds the '
     "tests of time order: Breusch-Godfrey, ARCH, the OLS-CUSUM and Hansen's tests, and a recursive CUSUM picture",
     "acorr_breusch_godfrey bgtest acorr_lm het_arch ArchTest breaks_cusumolsresid breaks_hansen "
     "recursive_olsresiduals"),
]

# statsmodels batch 6 (approved by Manish 2026-12-03): equivalence, power and rates
_STATSMODELS_BATCH_6_TABLE = [
    ('table.compare_percent_to("passed", value="yes", percent=50, same_within=10) asks whether one percent is the same '
     "as 50 % within 10 percentage points: two one-sided exact binomial tests (statsmodels binom_tost); "
     'p_value_by="formula" gives the z-tests (statsmodels proportions_ztost)', "binom_tost proportions_ztost check_percent_is_within"),
    ('table.compare_averages_of("marks", for_each_group_in="class", same_within=0.5) with 3 or more groups runs '
     "Wellek's equivalence test of the averages, the margin in standard deviations (statsmodels "
     'equivalence_oneway(margin_type="wellek")); the effect size is Wellek' "'s psi squared",
     "equivalence_oneway equivalence_oneway_generic"),
    ('table.compare_spreads_of("marks", for_each_group_in="class", same_within=0.5) runs Wellek' "'s equivalence test "
     "of the spreads (statsmodels equivalence_scale_oneway)", "equivalence_scale_oneway"),
]

# statsmodels batch 7 (approved by Manish 2026-12-03): GEE working correlations and ordinal GEE
_GEE = 'grouped_by="school", effects="for the whole population"'
_AGREE = '["strongly disagree", "disagree", "neutral", "agree", "strongly agree"]'
_STATSMODELS_BATCH_7_TABLE = [
    (f'table.explain("marks", using=["hours"], {_GEE}, within_groups="each pair its own") gives each pair of '
     "positions in a group its own correlation, the rows of each group in table order (statsmodels GEE with "
     'cov_struct=Unstructured() and time= the position of each row in its group); "unstructured" works too',
     "Unstructured"),
    (f'table.explain("marks", using=["hours"], {_GEE}, within_groups="by gap in time", rows_back=2) gives one '
     "correlation for each gap between rows of a group, up to 2 rows apart (statsmodels GEE with "
     'cov_struct=Stationary(max_lag=2, grid=True)); "stationary" works too', "Stationary"),
    ('table.explain("marks", using=["hours"], grouped_by=["school", "class"], effects="for the whole population") '
     "is GEE with classes inside schools (statsmodels GEE with cov_struct=Nested() and dep_data= the class)",
     "Nested"),
    (f'table.explain("teaching", using=["workload"], outcome="ordered groups", in_order={_AGREE}, '
     'grouped_by="programme", effects="for the whole population") is ordinal GEE (statsmodels OrdinalGEE): '
     'within_groups="alike" (the default) one odds ratio for every pair of rows in a group (GlobalOddsRatio), '
     '"independent" OrdinalIndependence',
     "OrdinalGEE ordinal_gee GlobalOddsRatio OrdinalIndependence CategoricalCovStruct ordgee ordLORgee "
     "explain_ordered"),
    # the statsmodels checks of batches 6 and 7: the names of the other working correlations, and TOSTER's one-sample test
    (f'table.explain("marks", using=["hours"], {_GEE}) has rows of a group alike (statsmodels Exchangeable, the '
     'default); within_groups="in time order" statsmodels Autoregressive (run in R geepack), "independent" '
     "Independence", "Exchangeable Autoregressive Independence"),
    ('table.compare_average_to("marks", 60, same_within=5) asks whether the average is 60 within 5 marks either way '
     "(two one-sided t-tests, as R TOSTER TOSTone and tsum_TOST with one sample)", "TOSTone"),
]

# statsmodels batch 5 (approved by Manish 2026-12-03): robust, multivariate and kernel methods
_STATSMODELS_BATCH_5_TABLE = [
    ('table.find_correlation_between("x1", "x2", "x3", show="covariance", giving_outliers_less_weight=True) gives a '
     "robust covariance table, the minimum covariance determinant (statsmodels CovDetMCD, as R "
     'robustbase::covMcd()); giving_outliers_less_weight="S", "MM" or "M" gives statsmodels CovDetS, CovDetMM or CovM',
     "CovDetMCD CovDetS CovDetMM CovM covMcd CovMcd CovSest CovMMest MinCovDet find_robust_covariance_of"),
    ('table.explain("marks", using=["hours"], giving_outliers_less_weight="MM") fits the MM-estimator, robust '
     'regression that also resists unusual values in the using= columns (statsmodels RLMDetSMM, as R '
     'robustbase::lmrob()); giving_outliers_less_weight="S" fits the S-estimator (statsmodels RLMDetS)',
     "RLMDetS RLMDetSMM lmrob"),
    ('table.find_summary_of("marks", show=["huber scale"]) gives Huber' "'s proposal 2 scale, a spread that gives "
     "values far out less weight (statsmodels robust.scale.huber(), as R MASS::hubers())", "hubers find_huber_scale_of"),
    ('table.fit_distribution_to(["east", "north"], "kernel density") gives the kernel density of the columns together '
     "(statsmodels KDEMultivariate); smoothness= sets the bandwidths", "KDEMultivariate npudens fit_kernel_density_to"),
    ('table.fit_distribution_to("marks", "kernel density", given="hours") gives the density of "marks" for each value '
     'of "hours" (statsmodels KDEMultivariateConditional)', "KDEMultivariateConditional npcdens"),
    ('table.add_smoothed_column("days_smoothed", from_column="days", test_method="kernel", sorted_by="age") adds the '
     "kernel regression of days on age, a weighted average of nearby values, nearer counting more (statsmodels "
     "KernelReg, local linear, the bandwidth by cross-validation)", "KernelReg npreg"),
    ('table.compare_spreads_of(["x1", "x2", "x3"], against="no links") tests whether the columns have no links (a '
     'diagonal covariance matrix, statsmodels test_cov_diagonal, as R psych::cortest.bartlett()); against="same spread '
     'and no links" (test_cov_spherical), against=[["x1", "x2"], ["x3"]] (test_cov_blockdiagonal) or against= a grid '
     "(test_cov)", "test_cov test_cov_diagonal test_cov_spherical test_cov_blockdiagonal cortest.bartlett mauchly.test"),
    ('table.compare_average_to(["marks", "hours"], [60, 5]) gives the interval of each average with Hotelling' "'s "
     "test (statsmodels confint_mvmean, as R t.test() for each column)", "confint_mvmean"),
]

# statsmodels batch 4 (approved by Manish 2026-12-03): GLM families, links and count models
_STATSMODELS_BATCH_4_TABLE = [
    ('table.explain("re78", using=["treat"], outcome="positive numbers or zero") fits Tweedie regression for amounts '
     "that are often exactly 0, otherwise positive (statsmodels GLM family Tweedie(var_power=1.5), as R "
     "statmod::tweedie); spread_power=1.3 sets the power", "Tweedie tweedie"),
    ('table.explain("marks", using=["hours"], outcome="positive numbers with a long tail") fits inverse Gaussian '
     'regression with a log link (statsmodels GLM family InverseGaussian, as R glm(family = inverse.gaussian(link = '
     '"log"))); link="inverse squared" is the default link of statsmodels and R for this family', "InverseGaussian inverse.gaussian"),
    ('table.explain("days_absent", using=["hours"], outcome="counts with any spread") fits generalised Poisson '
     "regression, for counts that vary less or more than Poisson allows (statsmodels GeneralizedPoisson(p=1))",
     "GeneralizedPoisson genpoisson1"),
    ('table.explain("days_absent", using=["hours"], outcome="counts that vary a lot", spread_power=1) fits NB1 '
     "(statsmodels NegativeBinomialP(p=1)); spread_power= is the p of NegativeBinomialP, 2 (NB2) by default",
     "NegativeBinomialP"),
    ('table.explain("count", using=["price"], outcome="counts above zero") fits zero-truncated Poisson regression, for '
     "counts that cannot be 0 (statsmodels TruncatedLFPoisson, as R VGAM pospoisson)", "TruncatedLFPoisson pospoisson"),
    ('table.explain("count", using=["price"], outcome="counts above zero that vary a lot") fits zero-truncated '
     "negative binomial regression (statsmodels TruncatedLFNegativeBinomialP, as R VGAM posnegbinomial)",
     "TruncatedLFNegativeBinomialP posnegbinomial"),
    ('table.explain("thistle", using=["grazed"], outcome="counts with many zeros and any spread") fits zero-inflated '
     "generalised Poisson regression (statsmodels ZeroInflatedGeneralizedPoisson); zero_part_using= gives the "
     "extra-zeros part its own columns", "ZeroInflatedGeneralizedPoisson"),
    ('table.explain("deaths", using=["age_band"], outcome="counts", matched_by="county") fits conditional Poisson '
     "regression, each set compared only with itself (statsmodels ConditionalPoisson; the same effects as R "
     "glm(family = poisson) with one level per set)", "ConditionalPoisson conditional_poisson"),
    ('table.explain("re78", using=["treat"], outcome="positive numbers or zero", link=1/3) uses a power link, the '
     "expected value to the power 1/3 (statsmodels links.Power(power=1/3), as R statmod::tweedie(link.power = 1/3))",
     "Power"),
]

# statsmodels batch 3 (approved by Manish 2026-12-03): time-series models
_STATSMODELS_BATCH_3_TABLE = [
    ('table.check_steady_over_time("signal", sorted_by="time", test_method="one break") runs the Zivot-Andrews test, '
     "an ADF test that allows one jump (statsmodels zivot_andrews, as R urca::ur.za())", "zivot_andrews ur.za"),
    ('table.check_steady_over_time("signal", sorted_by="time", test_method="range") runs the range unit-root test '
     "(statsmodels range_unit_root_test)", "range_unit_root_test"),
    ('table.check_steady_over_time("signal", sorted_by="time", test_method="leybourne") runs the Leybourne-McCabe '
     "test (statsmodels leybourne)", "leybourne"),
    ('table.add_rolling_column("beta", from_column="signal", with_column="vibration", window=50, show="slope") gives '
     'the slope in each window of rows (statsmodels RollingOLS); weight_of_each_row="w" weighs the rows (RollingWLS)',
     "RollingOLS RollingWLS"),
    ('table.add_running_column("beta", from_column="signal", with_column="vibration", show="slope") gives the slope '
     "of the rows so far (statsmodels RecursiveLS)", "RecursiveLS"),
    ('table.forecast("visitors", sorted_by="month", repeats_every="year", trend="automatic", season="automatic", '
     'for_each_group_in="museum") lets R forecast::ets choose the form of exponential smoothing by AICc (the job of '
     "statsmodels ETSModel)", "ets ETSModel"),
    ('table.forecast("visitors", sorted_by="month", repeats_every="year", test_method="season removed first", '
     'for_each_group_in="museum") takes the season out first, forecasts the rest and puts the season back (R '
     "forecast::stlf(), the job of statsmodels STLForecast)", "stlf STLForecast"),
    ('table.forecast("signal", sorted_by="time", test_method="arima", order=(1, 0, 0), using=["vibration"], '
     "check_on_last=12) lets outside columns help an ARIMA forecast (R forecast::Arima(xreg =), the model of "
     "statsmodels SARIMAX(exog=)); without check_on_last= the steps forecast are the last rows, whose column is "
     "empty and whose using= columns are filled", "SARIMAX"),
    ('table.forecast(["signal", "vibration"], sorted_by="time", rows_back=2) forecasts the columns together, a vector '
     "autoregression (statsmodels VAR)", "VAR"),
    ('table.forecast(["signal", "vibration"], sorted_by="time", order=(1, 0, 1)) forecasts the columns together with '
     "past values and past errors (statsmodels VARMAX)", "VARMAX"),
    ('table.forecast(["temperature", "oxygen"], sorted_by="time_utc", rows_back=2, wander_together=True) fits the '
     "error-correction model of columns that wander together (statsmodels VECM, the links counted by "
     "select_coint_rank)", "VECM select_coint_rank coint_johansen ca.jo"),
    ('table.forecast(["signal", "vibration"], sorted_by="time", rows_back=2, show="what helps predict") runs the '
     "Granger tests: does the past of one column help predict another? (statsmodels grangercausalitytests, as R "
     "lmtest::grangertest())", "grangercausalitytests grangertest"),
    ('table.explain("signal", using=["vibration"], sorted_by="time", rows_back=2) explains a column from its own '
     "past and the past of the using= columns, an autoregressive distributed lag model (statsmodels ARDL); "
     'rows_back="automatic" chooses the rows back by AIC (statsmodels ardl_select_order)', "ARDL ardl_select_order"),
    ('table.explain("signal", using=["vibration"], sorted_by="time", rows_back=2, show="long run") gives the '
     "error-correction form: the long-run relation and the bounds test (statsmodels UECM)", "UECM bounds_test"),
    (f'{_SM_HAND_OVER} sm.tsa.SVAR(df[["signal", "vibration"]], svar_type="A", A=A).fit(maxlags=2) fits a structural '
     "VAR, whose restrictions (the grid A of which links are fixed at 0 or estimated) are an expert's choice; "
     'simplydata has no word for it. table.forecast(["signal", "vibration"], sorted_by="time", rows_back=2) fits the '
     "VAR itself", "SVAR"),
]

_STATSMODELS_STATS = [
    ('table.compare_shape_to("marks", "normal", test_method="jarque-bera")', "jarque_bera"),
]

_STATSMODELS_SDATA = [
    # statsmodels batch 6 (approved by Manish 2026-12-03, 6.5): NormalIndPower is test_method="cohen's h" and "z"
    ('sdata.find_how_many_needed(for_test="compare_counts", percents=[30, 15], test_method="cohen' "'" 's h") plans a '
     "study that compares two percents with Cohen's h, the normal (z) power of statsmodels NormalIndPower (as R "
     "pwr.2p.test()): 119 in each group for 30 % against 15 %, the same as "
     "sm.stats.NormalIndPower().solve_power(effect_size=sm.stats.proportion_effectsize(0.30, 0.15), alpha=0.05, "
     'power=0.8). Without test_method= it is R power.prop.test() (121). test_method="z" gives NormalIndPower for '
     "averages with a known spread (as R pwr.norm.test()): "
     'sdata.find_how_many_needed(effect_size=0.5, test_method="z")',
     "NormalIndPower pwr.2p.test ES.h zt_ind_solve_power pwr.norm.test power.prop.test"),
    # statsmodels batch 6, 6.2 to 6.4: the power functions are values of find_how_many_needed's options
    ('sdata.find_how_many_needed(for_test="compare_percent_to", percents=[50], same_within=10) plans the equivalence '
     "test of one percent, two one-sided exact binomial tests (statsmodels power_binom_tost); test_method=\"z\" the "
     "z-tests (power_ztost_prop); find_chance_of_finding(..., values_per_group=300) gives the power",
     "power_binom_tost power_ztost_prop find_power_of"),
    ('sdata.find_how_many_needed(for_test="compare_rates", rates=[0.3, 0.2], time=1) plans the comparison of two rates '
     "(statsmodels power_poisson_ratio_2indep); same_within=1.25 their equivalence (power_equivalence_poisson_2indep); "
     'outcome="counts that vary a lot", extra_spread=0.5 negative binomial counts (power_negbin_ratio_2indep, '
     "power_equivalence_neginb_2indep); rates=[0.3], difference=0.1 the difference of the rates "
     "(power_poisson_diff_2indep)",
     "power_poisson_ratio_2indep power_equivalence_poisson_2indep power_negbin_ratio_2indep "
     "power_equivalence_neginb_2indep power_poisson_diff_2indep"),
    ('sdata.find_how_many_needed(for_test="compare_averages", groups=3, same_within=0.5) plans Wellek' "'s "
     "equivalence test of 3 or more averages, the margin in standard deviations (statsmodels "
     'power_equivalence_oneway(margin_type="wellek"))', "power_equivalence_oneway"),
]

_STATSMODELS_CHART = [
    ('chart.draw_autocorrelation_bars("sea_level", sorted_by="year", rows_back=5, show="partial")', "plot_pacf"),
]

# statsmodels deep check (2026-12-01): the names it judged fine to leave to statsmodels. No word: each hands over
# with the exact statsmodels call
_YES = 'I(passed == "yes") ~ hours'
_STATSMODELS_HAND_OVERS = [(f"{_SM_HAND_OVER} {call}: {what}", names) for names, call, what in [
    ("QIF", 'sm.QIF(df["marks"], sm.add_constant(df[["hours"]]), groups=df["school"]).fit()',
     "quadratic inference functions for grouped rows (the nearest simplydata model is GEE: explain(..., "
     'grouped_by=, effects="for the whole population"))'),
    ("BayesGaussMI", 'sm.BayesGaussMI(df[["marks", "hours", "sleep"]])',
     "fills empty cells by Bayesian draws from a normal model (combine the fits with sm.MI(imp, sm.OLS, "
     'model_args_fn=lambda d: [d], formula="marks ~ hours + sleep").fit()); simplydata\'s explain(..., empty_cells="multiple imputation") uses '
     "chained equations instead, as R mice"),
    ("yule_walker", 'sm.regression.yule_walker(df["sea_level"], order=1)',
     "the AR coefficients and the noise standard deviation by Yule-Walker"),
    ("cov_nearest", 'sm.stats.cov_nearest(df[["marks", "hours", "sleep"]].cov().values)',
     "the nearest covariance grid that is positive semi-definite"),
    ("cov_nearest_factor_homog", 'sm.stats.cov_nearest_factor_homog(df[["marks", "hours", "sleep"]].cov().values, '
                                 "rank=1)", "the nearest covariance grid made of one factor and an equal spread"),
    ("corr_nearest", 'sm.stats.corr_nearest(df[["marks", "hours", "sleep"]].corr().values)',
     "the nearest correlation grid that is positive semi-definite"),
    ("corr_clipped", 'sm.stats.corr_clipped(df[["marks", "hours", "sleep"]].corr().values)',
     "a correlation grid made positive semi-definite by clipping its eigenvalues"),
    ("corr_nearest_factor", 'sm.stats.corr_nearest_factor(df[["marks", "hours", "sleep"]].corr().values, rank=1)',
     "the nearest correlation grid made of one factor"),
    ("corr_thresholded", 'sm.stats.corr_thresholded(df[["marks", "hours", "sleep"]].values, minabs=0.1)',
     "the correlations of size 0.1 or more, as a sparse grid"),
    ("transform_corr_normal",
     'sm.stats.transform_corr_normal(df[["marks", "hours"]].corr(method="spearman").values, method="spearman")',
     "turns a Spearman, Kendall or quadrant correlation into the matching Pearson correlation of a normal shape"),
    ("NullDistribution", 'sm.stats.NullDistribution(df["z"])',
     "the null distribution of many z-scores, for local false discovery rates"),
    ("local_fdr_correction", 'sm.stats.local_fdr_correction(df["p"].values)',
     "local and tail false discovery rates of many p-values (add_adjusted_p_value_column adjusts p-values)"),
    ("RegressionFDR", 'sm.stats.RegressionFDR(df["marks"], df[["hours", "sleep"]], '
                      "statsmodels.stats.knockoff_regeffects.CorrelationEffects())",
     "chooses columns with the knockoff filter, keeping the false discovery rate low"),
    ("binom_test_reject_interval", "sm.stats.binom_test_reject_interval(0.5, 180)",
     "the counts at which the binomial test of 50 % rejects, for planning (compare_percent_to tests one percent)"),
    ("binom_tost_reject_interval", "sm.stats.binom_tost_reject_interval(0.4, 0.6, 180)",
     "the counts at which the equivalence test of a percent between 40 % and 60 % rejects; the word "
     'table.compare_percent_to("passed", value="yes", percent=50, same_within=10) runs that test itself (statsmodels '
     "binom_tost)"),
    ("confint_mvmean_fromstats", 'sm.stats.confint_mvmean_fromstats(df[["marks", "hours"]].mean().values, '
                                 'df[["marks", "hours"]].cov().values, len(df))',
     "intervals for several averages at once, from the averages and covariances alone; from the rows, the word "
     'table.compare_average_to(["marks", "hours"], [60, 5]) gives them'),
    ("f2_to_wellek", "sm.stats.f2_to_wellek(0.05, 3)",
     "turns Cohen's f squared into Wellek's effect size, for the equivalence test of several groups; the word "
     'table.compare_averages_of("marks", for_each_group_in="class", same_within=0.5) runs that test and gives '
     "Wellek's psi squared"),
    ("wellek_to_f2", "sm.stats.wellek_to_f2(0.3, 3)",
     "turns Wellek's effect size into Cohen's f squared; the word table.compare_spreads_of(\"marks\", "
     'for_each_group_in="class", same_within=0.5) uses it for its margin'),
    ("simulate_power_equivalence_oneway",
     "sm.stats.simulate_power_equivalence_oneway(np.array([60, 61, 62, 60]), np.array([60, 60, 60, 60]), 0.5)",
     "the power of the equivalence test of several groups, by simulation (statsmodels draws exactly four groups); "
     'by formula, for any number of groups, the word sdata.find_how_many_needed(for_test="compare_averages", '
     "groups=3, same_within=0.5) gives it (statsmodels power_equivalence_oneway)"),
    ("pesaran_timmermann", 'sm.stats.pesaran_timmermann(df["actual"], df["predicted"])',
     "tests whether forecasts get the direction of change right"),
    ("ArmaProcess", "sm.tsa.ArmaProcess(ar=[1, -0.5], ma=[1]).generate_sample(nsample=100)",
     "an ARMA process, its properties and simulated values"),
    # statsmodels batch 7 (J16, approved by Manish 2026-12-03): the Equivalence structure needs classes of pairs the
    # user makes, so it stays with statsmodels
    ("Equivalence", 'sm.GEE(df["marks"], sm.add_constant(df[["hours"]]), groups=df["school"], '
                    'cov_struct=sm.cov_struct.Equivalence(labels=df["class"].values)).fit()',
     "GEE whose rows share a correlation by classes of pairs you define (here, by the classes of the two pupils); "
     'the word table.explain("marks", using=["hours"], grouped_by="school", effects="for the whole population") has '
     'the ready-made structures, within_groups="alike", "in time order", "independent", "each pair its own" and "by '
     'gap in time"'),
    # statsmodels batch 7, 7.4 (coordinator's check 2026-12-03): NominalGEE is not given; its standard errors are wrong
    ("NominalGEE nominal_gee NominalIndependence nomLORgee",
     'sm.NominalGEE(df["class"].astype("category").cat.codes, sm.add_constant(df[["hours"]]), '
     'groups=df["school"]).fit()',
     "GEE for groups without an order. simplydata does not give it: statsmodels 0.15 NominalGEE leaves the links "
     "between the groups out of the derivative it solves (mean_deriv), so its estimates are not the multinomial ones "
     "even with NominalIndependence, and its robust standard errors come out too small (on R geepack's koch data "
     "less than half the right size). For groups with an order, the word is table.explain(..., outcome=\"ordered "
     'groups", grouped_by=, effects="for the whole population") (statsmodels OrdinalGEE); without grouped_by=, '
     'outcome="groups" (statsmodels MNLogit)'),
    ("arma_generate_sample", "sm.tsa.arma_generate_sample(ar=[1, -0.5], ma=[1], nsample=100)",
     "simulated values of an ARMA process"),
    ("DynamicFactor", 'sm.tsa.DynamicFactor(df[["a", "b", "c"]], k_factors=1, factor_order=1).fit()',
     "one hidden factor behind several series in time order (find_hidden_factors_behind is for rows that are "
     "not in time order)"),
    ("DynamicFactorMQ", 'sm.tsa.DynamicFactorMQ(df[["a", "b", "c"]], factors=1).fit()',
     "hidden factors behind monthly and quarterly series"),
    ("LocalProjections", 'sm.tsa.LocalProjections(df[["a", "b"]], lags=1, horizons=12).fit()',
     "impulse responses by local projections"),
    ("MarkovRegression", 'sm.tsa.MarkovRegression(df["visitors"], k_regimes=2).fit()',
     "regime switching: the average jumps between two hidden states"),
    ("MarkovAutoregression", 'sm.tsa.MarkovAutoregression(df["visitors"], k_regimes=2, order=1).fit()',
     "regime switching with an AR(1) part"),
    ("UnobservedComponents",
     'sm.tsa.UnobservedComponents(df["visitors"], level="local linear trend", seasonal=12).fit()',
     "a structural time-series model (add_trend_and_season splits trend and season with STL)"),
    ("bds", 'sm.tsa.bds(df["visitors"], max_dim=2)', "the BDS test of independence, for nonlinear structure"),
    ("breakvar_heteroskedasticity_test", 'sm.tsa.breakvar_heteroskedasticity_test(df["residual"])',
     "tests whether the spread differs between the first and the last third of the residuals"),
    ("hamilton_filter", 'sm.tsa.filters.hamilton_filter(df["visitors"], h=8, p=4)', "Hamilton's trend and cycle"),
    ("pacf_burg", 'sm.tsa.pacf_burg(df["sea_level"], nlags=5)',
     'the partial autocorrelation by Burg\'s method (find_autocorrelation_of(..., show="partial") gives R\'s)'),
    ("pacf_ols", 'sm.tsa.pacf_ols(df["sea_level"], nlags=5)',
     'the partial autocorrelation by least squares (find_autocorrelation_of(..., show="partial") gives R\'s)'),
    ("pccf", 'sm.tsa.pccf(df["signal"], df["vibration"], nlags=5)',
     "the partial cross-correlation (find_correlation_between(..., rows_back=) gives the cross-correlation)"),
    ("x13_arima_analysis", 'sm.tsa.x13_arima_analysis(df["visitors"])',
     "seasonal adjustment by X-13ARIMA-SEATS, which needs the X-13 program of the US Census Bureau"),
    ("x13_arima_select_order", 'sm.tsa.x13_arima_select_order(df["visitors"])',
     "the ARIMA order X-13ARIMA-SEATS chooses, which needs the X-13 program of the US Census Bureau"),
    ("HuberScale", 'sm.robust.scale.HuberScale()(df_resid, nobs, df["residual"])',
     "Huber's scale of the residuals of a robust fit (explain(..., giving_outliers_less_weight=True) fits robust "
     'regression); for a column of numbers the word find_summary_of(..., show=["huber scale"]) gives Huber' "'s "
     "scale"),
    ("hubers_scale", 'sm.robust.scale.hubers_scale(df_resid, nobs, df["residual"])',
     "Huber's scale of the residuals of a robust fit; for a column of numbers the word find_summary_of(..., "
     'show=["huber scale"]) gives it'),
    ("MScale", 'sm.robust.scale.MScale(sm.robust.norms.TukeyBiweight(c=1.547).rho, 0.199)(df["residual"])',
     "an M-estimate of scale"),
    # statsmodels close-out (2026-12-05): the names left out on purpose that had no pointer (proposal 2026-12-02,
    # "partly covered and not proposed"); each hands over with the exact statsmodels call
    ("MI", 'sm.MI(sm.BayesGaussMI(df[["marks", "hours", "sleep"]]), sm.OLS, model_args_fn=lambda d: [d], '
           'formula="marks ~ hours + sleep").fit()',
     "fits a model on many filled-in copies of the table and combines the fits by Rubin's rules, here with "
     "Bayesian draws from a normal model; the word table.explain(\"marks\", using=[\"hours\", \"sleep\"], "
     'empty_cells="multiple imputation") does multiple imputation by chained equations instead, as R mice'),
    ("block_jackknife", 'sm.tsa.block_jackknife(df["sea_level"].values, np.mean, n_blocks=10)',
     "the jackknife estimate and standard error, leaving out one block of rows in time order at a time; for an "
     'interval of a summary the word is table.find_interval_of("sea_level", "average") (the bootstrap, which '
     "draws single rows)"),
    ("confint_quantile_poisson", 'sm.stats.confint_quantile_poisson(df["infections"].sum(), '
                                 'df["patient_days"].sum(), 0.95, method="exact-c")',
     "an interval for a percentile of Poisson counts; the word table.find_rate_of(\"infections\", "
     'time="patient_days") gives the rate with its exact interval'),
    ("tolerance_int_poisson", 'sm.stats.tolerance_int_poisson(df["infections"].sum(), df["patient_days"].sum(), '
                              'prob=0.95, method="exact-c")',
     "the range that holds 95 % of new Poisson counts; the word table.find_rate_of(\"infections\", "
     'time="patient_days") gives the rate with its exact interval'),
    ("nonequivalence_poisson_2indep", "sm.stats.nonequivalence_poisson_2indep(30, 1000, 20, 1000, 0.8, 1.25)",
     "tests whether two rates differ by more than a ratio of 0.8 to 1.25 (the reverse of the equivalence test); "
     'the word table.compare_rates("infections", time="patient_days", for_each_group_in="ward", against="ward A", '
     "same_within=1.25) runs the equivalence test itself"),
    ("KernelCensoredReg", 'sm.nonparametric.KernelCensoredReg(df["days"], df[["age"]].assign(died=df["died"] == '
                          '"yes").astype(float), var_type="cu", reg_type="ll", censor_val=0).fit()',
     "kernel regression of a censored outcome; statsmodels 0.15 needs two or more x columns here (with one it stops), "
     'so the call gives it "age" and "died" (for one x column without censoring, the word '
     'table.add_smoothed_column("days_smoothed", from_column="days", test_method="kernel", sorted_by="age") runs '
     "statsmodels KernelReg)"),
]]

# statsmodels finishing (2026-12-03): the names the re-audit found handing over although a word now does the job. The
# word comes first; the statsmodels call stays after it, so a statsmodels user still finds the exact call
_WORD_FIRST = 'table.as_pandas() hands the table to pandas (df below) for the same job in statsmodels:'
_STATSMODELS_WORD_FIRST = [(f"{word} {what}. Or {_WORD_FIRST} {call}", names) for names, word, what, call in [
    ("ConditionalMNLogit conditional_mnlogit",
     'table.explain(..., outcome="groups", matched_by="person")',
     "fits a matched logit with more than two outcomes, each set of rows compared only with itself (statsmodels "
     'ConditionalMNLogit; two outcomes: outcome="yes or no")',
     'sm.ConditionalMNLogit(df["choice"], df[["price"]], groups=df["person"]).fit(), or '
     'smf.conditional_mnlogit("choice ~ 0 + price", groups="person", data=df).fit()'),
    ("Cauchy",
     'table.explain("passed", using=["hours"], outcome="yes or no", link="cauchit")',
     "uses the Cauchy link (statsmodels links.Cauchy())",
     f"smf.glm('{_YES}', data=df, family=sm.families.Binomial(link=sm.families.links.Cauchy())).fit()"),
    ("cauchy",
     'table.explain("passed", using=["hours"], outcome="yes or no", link="cauchit")',
     "uses the Cauchy link (statsmodels links.Cauchy()); the Cauchy distribution itself is "
     'sdata.distribution("cauchy", location=0, scale=1)',
     f"smf.glm('{_YES}', data=df, family=sm.families.Binomial(link=sm.families.links.Cauchy())).fit()"),
    ("LogLog loglog",
     'table.explain("passed", using=["hours"], outcome="yes or no", link="log-log")',
     "uses the log-log link (statsmodels links.LogLog())",
     f"smf.glm('{_YES}', data=df, family=sm.families.Binomial(link=sm.families.links.LogLog())).fit()"),
    ("LogC logc",
     'table.explain("died", using=["age"], outcome="yes or no", link="log of one minus")',
     "uses the log-complement link, log(1 - p) (statsmodels links.LogC()); on many tables it cannot be fitted, and "
     "the word then says so",
     'smf.glm(\'I(died == "yes") ~ age\', data=df, family=sm.families.Binomial(link=sm.families.links.LogC())).fit()'),
    ("InverseSquared inverse_squared",
     'table.explain("marks", using=["hours"], outcome="positive numbers with a long tail", link="inverse squared")',
     "uses the inverse-squared link with the inverse Gaussian family (statsmodels links.InverseSquared(); the Gamma "
     "family of statsmodels takes no inverse-squared link)",
     'smf.glm("marks ~ hours", data=df, family=sm.families.InverseGaussian(link=sm.families.links.InverseSquared()))'
     ".fit()"),
    ("nbinom",
     'table.explain("days_absent", using=["hours"], outcome="counts that vary a lot", link="negative binomial")',
     "uses the negative binomial link, with the alpha of the log-link fit (statsmodels links.NegativeBinomial(alpha)); "
     'the negative binomial distribution itself is sdata.distribution("negative binomial", size=3, chance=0.4)',
     'smf.glm("days_absent ~ hours", data=df, family=sm.families.NegativeBinomial(alpha=1.0, '
     "link=sm.families.links.NegativeBinomial(alpha=1.0))).fit()"),
    ("corr_normal_scores",
     'table.find_correlation_between("marks", "hours", test_method="normal scores")',
     "gives the correlation of normal scores (statsmodels corr_normal_scores)",
     'sm.stats.corr_normal_scores(df[["marks", "hours"]].values)'),
    ("corr_quadrant",
     'table.find_correlation_between("marks", "hours", test_method="signs around median")',
     "gives the quadrant correlation (statsmodels corr_quadrant)",
     'sm.stats.corr_quadrant(df[["marks", "hours"]].values)'),
    ("lagmat",
     'table.add_previous_value_column("visitors_back", from_column="visitors", rows_back=[1, 2, 3])',
     "adds the values 1 to 3 rows back as columns (the grid of statsmodels lagmat)",
     'sm.tsa.lagmat(df["visitors"].values, maxlag=3)'),
    ("lagmat2ds",
     'table.add_previous_value_column("visitors_back", from_column="visitors", rows_back=[1, 2, 3])',
     "adds the values 1 to 3 rows back as columns, one call for each column (the grid of statsmodels lagmat2ds)",
     'sm.tsa.lagmat2ds(df[["visitors", "price"]].values, maxlag0=3)'),
    ("pdf_kernel_asym",
     'table.fit_distribution_to("days", "kernel density", window_shape="gamma", smoothness=20)',
     "gives the density with the gamma kernel, for values above 0 (statsmodels pdf_kernel_asym)",
     'sm.nonparametric.pdf_kernel_asym(points, df["days"].values, bw=0.1, kernel_type="gamma")'),
    ("cdf_kernel_asym",
     'table.fit_distribution_to("days", "kernel density", window_shape="gamma", smoothness=20)',
     "gives the density with the gamma kernel, whose find_chance_that_value gives the cumulative share (statsmodels "
     "cdf_kernel_asym)",
     'sm.nonparametric.cdf_kernel_asym(points, df["days"].values, bw=0.1, kernel_type="gamma")'),
    # statsmodels close-out (2026-12-05): the Wellek effect size and add_trend, which words already give
    ("fstat_to_wellek",
     'table.compare_averages_of("marks", for_each_group_in="class", same_within=0.5)',
     "with 3 or more groups gives Wellek's effect size, psi squared, from the F statistic of the groups' averages "
     "(the \"effect size\" of its result, worked out in statsmodels equivalence_oneway as fstat_to_wellek works "
     "it out: F times the number of groups minus 1, over the average group size)",
     "sm.stats.fstat_to_wellek(2.5, 3, 60)"),
    ("add_trend",
     'table.add_row_number_column("trend", for_each_group_in="museum", sorted_by="month").change_column("trend", '
     '"trend + 1")',
     "adds the time trend 1, 2, 3 ... of each museum, the trend column of statsmodels add_trend(trend=\"t\") "
     "(row numbers start at 0, so the formula adds 1); explain() adds the constant column itself; "
     'then table.add_column("trend_squared", "trend ** 2") adds the squared trend of trend="ctt"',
     'sm.tsa.add_trend(df[["visitors"]], trend="ct")'),
]]

# they stay in the list of hand-overs (their statsmodels calls are checked with the others), the word first
_STATSMODELS_HAND_OVERS += _STATSMODELS_WORD_FIRST

# statsmodels finishing (2026-12-03): statsmodels names that had no pointer although a word does the job (the re-audit's
# judged list); each names the parent the word runs, and says where statsmodels' own default differs
_STATSMODELS_FINISH_TABLE = [
    ('table.explain("passed", using=["hours"], outcome="yes or no", grouped_by="school", test_method="bayesian") fits '
     "a Bayesian mixed logistic model (R rstanarm stan_glmer, by MCMC); outcome=\"counts\" a Poisson one. statsmodels "
     "BinomialBayesMixedGLM and PoissonBayesMixedGLM fit the same models by a variational approximation, so their "
     "numbers differ a little", "BinomialBayesMixedGLM PoissonBayesMixedGLM"),
    ('table.explain("thistle", using=["grazed"], outcome="counts with many zeros") fits zero-inflated Poisson '
     "regression with the same columns in both parts (R pscl::zeroinfl(); statsmodels ZeroInflatedPoisson takes "
     "them for the zero part with exog_infl=)", "ZeroInflatedPoisson"),
    ('table.explain("class", using=["hours"], outcome="groups") fits multinomial logistic regression (statsmodels '
     "MNLogit, as R nnet::multinom())", "mnlogit"),
    ('table.explain("passed", using=["hours"], outcome="yes or no", link="probit") fits probit regression (as '
     'statsmodels smf.probit and R glm(family = binomial(link = "probit")))', "probit"),
    ('table.explain("passed", using=["hours"], outcome="yes or no", link="cloglog") uses the complementary log-log '
     "link (statsmodels links.CLogLog())", "CLogLog cloglog"),
    ('table.explain("days", using=["age"], outcome="positive numbers", link="inverse") uses the inverse link with '
     "the Gamma family (statsmodels links.InversePower())", "InversePower inverse_power"),
    ('table.explain("days", using=["age"], outcome="positive numbers") fits Gamma regression with a log link (R '
     'glm(family = Gamma(link = "log"))); statsmodels\' Gamma family has the inverse link by default, which is '
     'link="inverse"', "Gamma"),
    ('table.explain("marks", using=["hours"]) fits the linear model by least squares, the Gaussian family with the '
     "identity link (statsmodels OLS, as GLM with family Gaussian)", "Gaussian"),
    ('table.explain("marks", using=["hours", "breakfast"], curve_for="hours") lets "hours" follow a smooth curve (R '
     "mgcv's penalised spline, the job of statsmodels glmgam/GLMGam); with_knots=3 gives a natural cubic spline "
     "instead. statsmodels BSplines is another basis for that curve, so its numbers differ a little",
     "glmgam BSplines"),
    ('table.explain("temperature", using=["month_number"], curve_for="month_number", repeats_every=12) makes the curve '
     'cyclic, its end joined to its start (R mgcv s(bs = "cc"), the job of statsmodels CyclicCubicSplines)',
     "CyclicCubicSplines"),
    ('table.add_column("share", "forest / 100"), then table.explain("share", using=["population"], outcome="shares") '
     "fits beta regression for shares between 0 and 1 (R betareg, the model of statsmodels BetaModel: logit link, "
     "one precision)", "BetaModel"),
    ('table.explain("marks", using=["hours"], giving_outliers_less_weight=True) fits robust regression with Huber\'s '
     "weights (statsmodels RLM with norms.HuberT(), as R MASS::rlm())", "Huber"),
    ('table.explain("depress2", using="treat", through="job_seek", allowing_for=["econ_hard", "sex", "age"]) splits '
     "the effect of treat into the part that goes through job_seek and the rest (statsmodels Mediation)",
     "Mediation"),
] + [(f'table.explain("marks", using=["hours"], robust_errors="{kind}") gives the {kind} sandwich errors (statsmodels '
       f'cov_type="{kind}", the matrix of cov_{kind.lower()}, as R sandwich::vcovHC(type = "{kind}"))', f"cov_{kind.lower()}")
      for kind in ("HC0", "HC1", "HC2", "HC3")] + [
    ('table.explain("marks", using=["hours"], robust_errors="HC1") gives White\'s errors with the n / (n - k) '
     "correction, the matrix of statsmodels cov_white_simple() with its default use_correction=True (False is "
     'robust_errors="HC0")', "cov_white_simple"),
    ('table.explain("marks", using=["hours"], robust_errors="school") gives cluster-robust errors, rows of the same '
     'school alike (statsmodels cov_type="cluster", the matrix of cov_cluster)', "cov_cluster"),
    ('table.find_summary_of("marks", show=["median absolute deviation"]) gives the median absolute deviation scaled '
     "to the standard deviation of a bell shape (statsmodels robust.scale.mad, as R mad())", "mad"),
    ('table.compare_averages_of("marks", for_each_group_in="breakfast") runs Welch\'s t-test (statsmodels '
     'CompareMeans.ttest_ind(usevar="unequal"), as R t.test()); weights are not taken here', "CompareMeans"),
    ('table.compare_averages_of("marks", for_each_group_in="class") with 3 or more groups runs Welch\'s one-way ANOVA, '
     'the default of statsmodels anova_oneway (use_var="unequal"), as R oneway.test(), from the rows themselves; its '
     "effect size is omega-squared with its interval", "anova_oneway anova_generic"),
    ('table.compare_averages_of("marks", for_each_group_in="breakfast") gives Hedges\' g, the difference in standard '
     "deviations, with its interval from the noncentral t (the jobs of statsmodels effectsize_smd and "
     "confint_noncentrality)", "effectsize_smd confint_noncentrality"),
    ('table.compare_averages_of("marks", for_each_group_in="breakfast", same_within=5) asks whether two averages are '
     "the same within 5 (two one-sided Welch tests, statsmodels ttost_ind, as R TOSTER::t_TOST())", "ttost_ind"),
    ('table.compare_before_and_after("pain_week_0", "pain_week_4", same_within=1) asks whether the changes are 0 '
     "within 1 (two one-sided paired tests, the job of statsmodels ttost_paired, as R TOSTER::t_TOST(paired = TRUE))",
     "ttost_paired"),
    ('table.compare_before_and_after("nurse_rating", "doctor_rating") on columns of 3 or more categories runs '
     "Bowker's test of symmetry (statsmodels SquareTable.symmetry(), as R mcnemar.test())", "SquareTable"),
    ('table.compare_risks("passed", for_each_group_in="breakfast", allowing_for="class") gives the Mantel-Haenszel '
     "odds ratio and risk ratio, which allow for a third column (statsmodels StratifiedTable)", "StratifiedTable"),
    ('table.compare_risks("died", for_each_group_in="treatment", against="usual care") gives the risk difference with '
     "Newcombe's interval (statsmodels confint_proportions_2indep), the risk ratio and the odds ratio (the measures "
     "of effectsize_2proportions) and the chi-square test of the two percents (as R prop.test(); statsmodels "
     "test_proportions_2indep has other tests)",
     "confint_proportions_2indep effectsize_2proportions test_proportions_2indep"),
    ('table.compare_risks("died", for_each_group_in="treatment", against="usual care", same_within=10) asks whether two '
     "risks are the same within 10 percentage points (statsmodels tost_proportions_2indep)", "tost_proportions_2indep"),
    ('table.compare_counts_of("passed", for_each_group_in="class") compares the percent of "passed" in the groups '
     "with the chi-square test, the job of statsmodels proportions_chisquare (R chisq.test(): with 2 groups it adds "
     "Yates' correction, which proportions_chisquare does not)", "proportions_chisquare"),
    ('table.compare_each_pair_of("passed", for_each_group_in="class", based_on="percents", value="yes") compares the '
     "percents of each pair of groups (the job of statsmodels proportions_chisquare_allpairs, as R "
     "pairwise.prop.test())", "proportions_chisquare_allpairs"),
    ('table.compare_counts_to("breakfast", expected={"yes": 0.6, "no": 0.4}) gives Cohen\'s w with the test (statsmodels '
     "chisquare_effectsize)", "chisquare_effectsize"),
    ('table.find_rate_of("infections", time="patient_days", for_each_group_in="ward") gives each rate with its exact '
     'interval (statsmodels confint_poisson(method="exact-c"), as R poisson.test())', "confint_poisson"),
    ('table.compare_rates("infections", time="patient_days", for_each_group_in="ward", against="ward A") gives the '
     "rate ratio with R poisson.test()'s exact interval and the exact conditional test (statsmodels "
     "test_poisson_2indep); statsmodels confint_poisson_2indep has other intervals", "confint_poisson_2indep"),
    ('table.compare_rates("infections", time="patient_days", for_each_group_in="ward", against="ward A", '
     'test_method="e-test") runs the E-test (SciPy poisson_means_test, equal to statsmodels '
     'etest_poisson_2indep(method="wald"); its default method="score" differs a little)', "etest_poisson_2indep"),
    ('table.compare_rates("infections", time="patient_days", for_each_group_in="ward", against="ward A", '
     'same_within=1.25) asks whether two rates are the same within a ratio of 0.8 to 1.25 (statsmodels '
     'tost_poisson_2indep(method="exact-cond"))', "tost_poisson_2indep"),
    ('table.compare_spreads_of(["x1", "x2", "x3"], for_each_group_in="school") runs Box\'s M test of the covariance '
     "matrices of the groups (statsmodels test_cov_oneway)", "test_cov_oneway"),
    ('table.compare_average_to(["x1", "x2"], [5, 6]) runs Hotelling\'s test of several averages at once (statsmodels '
     "test_mvmean)", "test_mvmean"),
    ('table.compare_averages_of(["x1", "x2"], for_each_group_in="school") runs a MANOVA; with two groups its F test is '
     "Hotelling's two-sample test (the same F and p-value as statsmodels test_mvmean_2indep)", "test_mvmean_2indep"),
    ('table.compare_spreads_of("marks", for_each_group_in="class") runs Levene\'s test around the median '
     '(Brown-Forsythe, equal to statsmodels test_scale_oneway(method="equal", trim_frac_mean=0); its defaults differ '
     "a little)", "test_scale_oneway"),
    ('table.compare_shape_to("marks", "normal", test_method="d\'agostino") runs the D\'Agostino-Pearson test (statsmodels '
     "omni_normtest, SciPy normaltest)", "omni_normtest"),
    ('table.compare_each_pair_of("marks", for_each_group_in="class", test_method="tukey") runs Tukey\'s HSD '
     "(statsmodels pairwise_tukeyhsd and tukeyhsd, as R TukeyHSD())", "tukeyhsd"),
    ('table.add_adjusted_p_value_column("p_adjusted", test_method="benjamini-hochberg") adjusts p-values for the false '
     'discovery rate (statsmodels fdrcorrection, as R p.adjust(method = "BH"))', "fdrcorrection"),
    ('table.find_autocorrelation_of("signal", sorted_by="time") gives the autocorrelations with the Ljung-Box test '
     '(statsmodels acorr_ljungbox and q_stat, as R Box.test(type = "Ljung-Box"))', "acorr_ljungbox q_stat"),
    ('table.find_autocorrelation_of("sea_level", sorted_by="year", rows_back=5, show="partial") gives the partial '
     'autocorrelation, equal to statsmodels pacf_yw(x, nlags=5, method="mle") (its default method="adjusted" differs '
     "a little)", "pacf_yw"),
    ('table.forecast("sea_level", sorted_by="year") forecasts by exponential smoothing with a level and a trend (R '
     "HoltWinters(gamma = FALSE), the model of statsmodels Holt); trend=False keeps only the level (simple exponential "
     "smoothing, statsmodels SimpleExpSmoothing). statsmodels starts and fits them its own way, so the weights differ "
     "a little", "Holt SimpleExpSmoothing"),
    ('table.forecast("visitors", sorted_by="month", repeats_every="year", test_method="arima", order="automatic", '
     'for_each_group_in="museum") chooses the ARIMA order itself (R forecast::auto.arima by AICc; statsmodels '
     "arma_order_select_ic compares a grid of ARMA orders by AIC or BIC)", "arma_order_select_ic"),
]

_STATSMODELS_FINISH_SDATA = [
    ('sdata.find_how_many_needed(effect_size=0.5) gives the size of each group for the two-sample t-test (as R '
     'power.t.test() and statsmodels tt_ind_solve_power); for_test="compare_average_to" for one sample '
     "(tt_solve_power)", "tt_ind_solve_power tt_solve_power"),
    ('sdata.find_how_many_needed(for_test="explain", effect_size=0.15, using=["temperature", "salinity", "depth"]) '
     "plans a regression with Cohen's f squared (statsmodels FTestPowerF2; FTestPower takes f, its square root)",
     "FTestPower"),
    ('sdata.find_chance_of_finding(for_test="compare_counts", percents=[30, 15], values_per_group=100) gives the power '
     "for two percents (statsmodels power_proportions_2indep); find_how_many_needed(..., sides=1) the number for a "
     "one-sided test (the job of samplesize_proportions_2indep_onetail, as R power.prop.test())",
     "power_proportions_2indep samplesize_proportions_2indep_onetail"),
    ('sdata.find_how_many_needed(for_test="compare_counts", percents=[30, 15], test_method="cohen\'s h") plans with '
     "Cohen's h, the difference of two percents on the arcsine scale (statsmodels proportion_effectsize)",
     "proportion_effectsize"),
    ('sdata.find_how_many_needed(interval_width=10, percents=[30]) gives the number of values for an interval of a '
     "percent 10 points wide (R presize::prec_prop(), Wilson's interval; statsmodels samplesize_confint_proportion "
     "uses the plain normal interval)", "samplesize_confint_proportion"),
]

_STATSMODELS_FINISH_CHART = [
    ('chart.draw_qq_dots("marks") draws the normal Q-Q dots with the straight line that fits them best (SciPy '
     'probplot; statsmodels ProbPlot, and qqline(ax, line="r") for that line; line="q" is the line through the '
     "quartiles, as R qqline())", "ProbPlot qqline"),
]


# families for 100 %, batches 7-9 (plan section 2.3, approved by Manish 2026-11-28): the pointers of the maths family,
# made from its one name table (_maths_functions.py): numbers.take_function, work_on_bits, turn_into_yes_or_no(is_=),
# sdata.find_zeros_of and sdata.find_area_points. A name a list above already points keeps that pointer.
def _maths_family() -> dict:
    from ._maths_functions import pointer_groups

    # the names a namespace's own list, or the lists it falls back on (NAMESPACE_FALLBACK), already point
    lists = {"special": _SPECIAL + _NUMBERS + _SDATA, "numpy": _NUMPY + _NUMBERS + _BLOCKS + _SDATA,
             "sympy": _SYMPY + _SDATA, "scipy": _SCIPY + _SDATA + _NUMBERS + _BLOCKS}
    return pointer_groups({kind: {n for _, names in found for n in names.split()} for kind, found in lists.items()})


_MATHS = _maths_family()

# reflex sweep (2026-12-02): names a programmer guesses from a sibling word, or from the opposite of a word,
# point to the word that does the job
_REFLEX_TABLE = [
    ('table.add_running_column("so_far", from_column="marks", show="total") gives the running total (also '
     'show="biggest", "smallest", "product" or "count")', "add_cumulative_column add_cumulative_sum_column"),
    ('table.add_column("share", "marks / total(marks) * 100") gives each value as a percent of the column total',
     "add_percent_column add_share_column"),
    ('table.add_rank_column("place", from_column="marks", biggest_first=False) gives each row its place (1 is the '
     'smallest), and table.add_group_column("quarter", from_column="marks", into_equal_groups=4) puts the rows '
     "into equal groups by their value", "add_percentile_column add_quantile_column"),
    ('table.remove_rows_by_position(0, to=1) removes the first 2 rows; table.keep_last_rows(3) keeps the rest '
     "from the other end", "remove_first_rows"),
    ('table.remove_rows_by_position(-2, to=-1) removes the last 2 rows; table.keep_first_rows(3) keeps the rest '
     "from the other end", "remove_last_rows"),
    ('table.add_column("name_and_class", by_joining_text=["name", "class"], separator=" ") joins the text of '
     "columns into a new column", "join_columns combine_columns"),
]
_REFLEX_NAMES_SDATA = [  # reflex names #19 (Manish 2026-12-02): the cosine transform goes back with inverse=True
    ("numbers.take_cosine_transform(inverse=True), on the numbers the cosine transform gave (as SciPy idct)",
     "find_inverse_cosine_transform"),
]
_REFLEX_NAMES_TABLE = [  # reflex names #9 (Manish 2026-12-02): removing a random part is keeping a random part
    ('table.keep_random_rows(10, with_seed=1) keeps 10 rows picked at random and removes the others; to remove '
     '10 rows, keep the number of rows minus 10: table.keep_random_rows(table.count_rows() - 10, with_seed=1)',
     'remove_random_rows'),
]
_REFLEX_NAMES_CHART = [  # reflex names #11 (Manish 2026-12-02)
    ('chart.write_small_title_under_title("Class 2A, 2026"), under chart.write_title_on_top("Marks")',
     "write_subtitle subtitle add_subtitle set_subtitle"),
]
# matplotlib gaps, batch 1 (2026-12-05): matplotlib names an existing word already does (pointers only)
_MPL_GAPS_CHART = [
    ('chart.get_text_drawn(): the rows with part "legend entry" are the labels', "get_label"),
    ('chart.get_scales_drawn(), its column "shared with" (the other charts with the same scale)',
     "get_shared_x_axes get_shared_y_axes"),
    ('chart.get_scales_drawn() on a round chart: x is the angle (in degrees, or the turn of full_turn=), y the '
     'distance; chart.draw_polar(angle="wind_direction", distance="wind_speed"), then chart.get_scales_drawn()',
     "get_rmin get_rmax get_thetamin get_thetamax"),
    ('chart.use_style("hand drawn")', "set_sketch_params"),
    ("chart.draw_circle(centre=[5, 70], radius=1)", "CirclePolygon"),
    ('chart.draw_one_chart_for_each_group_in("class", per_row=2): the small charts share their axes (same_x=True, '
     "same_y=True), so only the outer ones write tick numbers", "label_outer"),
    ('chart.use_background_colour("ivory")', "set_fc"),
    ('chart.save("logo.png", see_through=True): the page has no background', "set_frameon"),
    ("sdata.put_side_by_side(sdata.put_one_above_other(chart_a, chart_b), chart_c): a page can be one cell of "
     "another page", "GridSpecFromSubplotSpec"),
    ("chart.as_matplotlib() gives the chart's matplotlib Figure: a picture coloured through a colour map (a heat map) "
     "is fig.axes[0].images[0]", "gci"),
    ('chart.put_ticks_y(2, 4, 6) on a round chart puts the rings: chart.draw_polar(angle="wind_direction", '
     'distance="wind_speed"), then chart.put_ticks_y(2, 4, 6)', "set_rgrids set_rticks rgrids"),
    ('chart.set_range_y(0, 10) on a round chart says how far out it goes: chart.draw_polar(angle="wind_direction", '
     'distance="wind_speed"), then chart.set_range_y(0, 10)', "set_rlim set_rmax set_rmin"),
    ('chart.use_log_scale_y() on a round chart puts the distance on a log scale: chart.draw_polar('
     'angle="wind_direction", distance="wind_speed"), then chart.use_log_scale_y()', "set_rscale"),
    ('chart.draw_polar(angle="wind_direction", distance="wind_speed", full_turn=360): a compass, 0 at the top and '
     "going round clockwise", "set_theta_offset"),
    ('chart.use_scale_x("asinh"): like a log scale that also shows 0 and numbers below it', "AsinhLocator"),
    ("chart.use_log_scale_x(through_zero=True)", "SymmetricalLogLocator"),
    ('chart.use_scale_x("logit"), for shares between 0 and 1', "LogitFormatter LogitLocator"),
    ('chart.animate(over="year"), then chart.draw_lines(x="year", y="population", colour="country"), then '
     'chart.save("growth.html"): a moving chart as a web page', "HTMLWriter"),
    ("sdata.put_one_above_other(chart_a, chart_b, with_close_up_lines=True), or "
     "chart.add_zoom_box(x_between=[2, 4], y_between=[40, 60])", "ConnectionPatch"),
    ('chart.write_note("n = 30", where="top left", with_box=True)', "FancyBboxPatch AnchoredText"),
]
# matplotlib gaps, batch 2 (2026-12-05): fixes and options a sibling already has (no new name)
_MPL_GAPS_CHART_2 = [
    ('chart.put_ticks_x(0, 90, 180, 270, labels=["N", "E", "S", "W"]) on a round chart: the angles in its own turn '
     '(degrees, or full_turn=); chart.draw_polar(angle="wind_direction", distance="wind_speed"), then '
     'chart.put_ticks_x(0, 90, 180, 270, labels=["N", "E", "S", "W"])', "set_thetagrids thetagrids"),
    ("chart.set_range_x(0, 180) on a round chart shows half a circle (the angles in its own turn): "
     'chart.draw_polar(angle="wind_direction", distance="wind_speed"), then chart.set_range_x(0, 180)',
     "set_thetalim set_thetamin set_thetamax"),
    ('chart.draw_polar(angle="wind_direction", distance="wind_speed", hole=0.3): the middle left empty',
     "set_rorigin"),
    ("chart.draw_circle(centre=[5, 70], radius=1, hole=0.5): a ring", "Annulus"),
    ("chart.draw_circle(centre=[5, 70], radius=1, between=[0, 90], hollow=True): an arc (filled: a slice)",
     "Arc"),
    ("chart.start_again(): the chart's table with no steps (chart.undo() brings them back)", "cla clf clear"),
    ('chart.write_ticks_x_as(lambda hours: f"{hours:g} h"): your own Python function writes each tick',
     "FuncFormatter"),
    ('chart.put_ticks_x(every=) with "10 seconds", "100 milliseconds" or "100 microseconds", on an axis of dates '
     "and times", "SecondLocator MicrosecondLocator"),
    ('chart.use_colour_scale("viridis", stretch="asinh"): like a log scale that also shows 0 and numbers below it',
     "AsinhNorm"),
    ('chart.use_colour_scale("viridis", stretch=sdata.formula("x**3")): the colours stretched by a formula',
     "FuncNorm"),
    ('chart.use_scale_x(sdata.formula("x**0.5")): a scale of your own from a formula', "function"),
    ('chart.draw_one_chart_for_each_group_in("class"): the small charts line up their axis names and titles by '
     "themselves", "align_labels align_titles align_xlabels align_ylabels"),
    ("sdata.put_side_by_side(chart_a, chart_b, gap=20): 20 points between the charts (also on "
     "put_one_above_other, put_in_rows_and_columns and draw_one_chart_for_each_group_in)",
     "set_constrained_layout_pads SubplotParams"),
    ('grid.save("heights.png"): one pixel for each cell, in the normal colour scale of matplotlib', "imsave"),
    ('chart.animate(over="year"), then chart.draw_lines(x="year", y="population", colour="country"), then '
     'chart.save("growth.mp4"): a video (it needs the ffmpeg program)', "FFMpegWriter FFMpegFileWriter"),
]
# matplotlib gaps, batch 3 (2026-12-05): the small new names (scored with the naming block, accepted)
_MPL_GAPS_CHART_3 = [
    ('chart.draw_one_chart_for_each_group_in("class"): the small 3D charts share their height (same_z=True; '
     "same_z=False lets each choose its own)", "sharez"),
    ('chart.draw_dots(x="hours", y="marks", edge_colour="black", thickness=0.5): the line round each dot (on '
     "draw_bars too)", "markeredgecolor markeredgewidth mec mew"),
    ('chart.write_note("Peak", x=3, y=90, edge_colour="white"): a line round the letters (also on '
     "write_title_on_top, label_x and label_y)", "set_path_effects withStroke patheffects"),
    ('chart.write_title_on_top("Marks", bold=True, italic=True): bold or sloping letters (also on label_x, '
     "label_y, write_note and the other words that write text)", "fontweight fontstyle set_fontweight "
                                                               "set_fontstyle"),
    ('chart.save("cloud.pdf", marks_as_picture=True): the dots and lines stored as a picture, the text as text',
     "set_rasterized rasterized"),
    ('chart.draw_pie(labels="fruit", values="count", with_shadow=True)', "Shadow"),
    ('chart.draw_border_round_page(colour="grey", thickness=1): the line round the whole page; the line round '
     'dots or bars: chart.draw_dots(x="hours", y="marks", edge_colour="black")', "set_edgecolor set_linewidth"),
    ("chart.draw_onto(ax): the chart drawn on a matplotlib Axes you made (figure, (left, right) = "
     "matplotlib.pyplot.subplots(1, 2), then chart.draw_onto(left))", "sca"),
]
# matplotlib gaps, batch 4 (2026-12-05): the look read back from matplotlib's own getters
_MPL_GAPS_CHART_4 = [
    ('chart.get_look_drawn(): the look the chart drew, one row for each look (look.keep_rows_where("look", '
     'is_equal_to="background colour"))',
     "get_facecolor get_fc get_frame_on get_frameon get_edgecolor get_linewidth get_axisbelow get_aspect "
     "get_box_aspect get_xmargin get_ymargin get_zmargin get_alpha get_zorder get_visible get_path_effects "
     "get_rasterized get_sketch_params get_theta_offset get_theta_direction get_rorigin get_rsign "
     "get_rlabel_position"),
]
# matplotlib gaps, batch 5 (2026-12-05): shapes
_MPL_GAPS_CHART_5 = [
    ("chart.draw_oval(centre=[5, 70], width=2, height=10, angle=30): an oval (an ellipse)", "Ellipse ellipse draw_ellipse"),
    ("chart.draw_polygon(corners=[[1, 40], [3, 80], [5, 50]]): a shape with straight sides", "Polygon polygon"),
    ("chart.draw_polygon(sides=6, centre=[5, 70], radius=1): a shape whose sides are all the same length",
     "RegularPolygon"),
]
_MPL_GAPS_CHART_3D = [
    ('chart.draw_dots_3d(x="hours", y="height", z="marks"), then chart.flip_z(): the height upside down',
     "invert_zaxis set_zinverted"),
    ('chart.get_scales_drawn() on a 3D chart gives the low and high ends of x, y and z: chart.draw_dots_3d('
     'x="hours", y="height", z="marks"), then chart.get_scales_drawn()', "get_w_lims"),
    ('chart.set_space_around_data(0.2) works on a 3D chart too: chart.draw_dots_3d(x="hours", y="height", '
     'z="marks"), then chart.set_space_around_data(0.2)', "set_zmargin"),
    ('chart.draw_dots_3d(x="hours", y="height", z="marks"), then chart.use_log_scale_z(): a log scale on z',
     "semilogz"),
    ('chart.draw_dots_3d(x="hours", y="height", z="marks"), then chart.look_from(height=10, around=20), then '
     'chart.draw_one_chart_for_each_group_in("class"): look_from turns every small chart', "shareview"),
]
_REFLEX_CHART = [
    ('chart.draw_dots(x="hours", y="marks")', "draw_scatter draw_scatter_plot"),
    ("chart.set_range_x(0, 10)", "set_limits_x set_limit_x"),
    ("chart.set_range_y(0, 100)", "set_limits_y set_limit_y"),
]
_REFLEX_NUMBERS = [
    ("numbers.remove_numbers_by_position(0, to=1) removes the first 2 numbers", "remove_first_numbers"),
    ("numbers.remove_numbers_by_position(-2, to=-1) removes the last 2 numbers", "remove_last_numbers"),
    ("numbers.as_numpy() hands the numbers to NumPy, where .tolist() makes a Python list; list(numbers) "
     "makes one too", "as_list to_list"),
    # reflex names #6 (Manish 2026-12-02): as the table's find_mode_of and find_range_of point
    ("numbers.find_most_common()", "find_mode"),
    ('numbers.find_summary(show=["range"])', "find_range"),
]

# The commonest names of base R, tidyverse, ggplot2 and scikit-learn that led nowhere (final check, 2026-12-30)
_COMMON_SDATA = [
    ('sdata.distribution("binomial", tries=10, chance=0.3).make_random_numbers(how_many=100)', 'rbinom'),
    ('sdata.distribution("poisson", average=3).make_random_numbers(how_many=100)', 'rpois'),
    ('sdata.distribution("exponential", rate=2).make_random_numbers(how_many=100)', 'rexp'),
    ('sdata.number_grid([[2, 1], [1, 2]]), then grid.multiply_as_matrix_by(grid): crossprod(x) is the grid with '
     'its rows and columns swapped times the grid itself', 'crossprod'),
]
_COMMON_TABLE = [
    ('table.find_average_of("marks", for_each_group_in="class"), or another find_..._of word; your own function '
     'for each group: table.run_on_each_group(my_function, for_each_group_in="class")', 'tapply'),
    ('table.replace_text_in("name", "Mr ", with_value="") replaces the text wherever it appears; for an R '
     'pattern (a regular expression) use matches_pattern=', 'gsub str_replace_all str_remove_all'),
    ('table.replace_text_in("name", "Mr ", with_value="") replaces the text wherever it appears in a cell; R '
     'stops after the first one, and simplydata has no word for that', 'str_replace str_remove'),
    ('table.keep_rows_where("name", contains="an") keeps the rows; for a yes or no column: '
     'table.add_group_column("has_an", rules={"name contains \'an\'": "yes"}, otherwise="no")',
     'grepl grep str_detect'),
    ('table.add_column("letters", "length(name)")', 'nchar str_length'),
    ('table.add_column_with_part_of_text("code", from_column="sample_id", characters=[1, 4]): counted from 0 '
     'with the end left out, so R substr(x, 2, 4) is characters=[1, 4]', 'substr substring str_sub'),
    ('table.split_column("name", separator=" ", into=["first_name", "last_name"]) for new columns, or '
     'table.split_into_rows("genes", separator=";") for new rows', 'strsplit str_split separate'),
    ('table.add_column_with_part_of_text("number", from_column="sample_id", matches_pattern="[0-9]+")',
     'str_extract'),
    ('table.turn_into_lowercase("name")', 'str_to_lower'),
    ('table.turn_into_uppercase("name")', 'str_to_upper'),
    ('table.turn_into_title_case("name")', 'str_to_title'),
    ('table.add_column("name_and_class", by_joining_text=["name", "class"], separator=" ") joins texts; '
     'simplydata has no word for a pattern such as "%05.2f"', 'sprintf'),
    ('table.turn_into_dates("when", order="month day year") for 03/15/2026; order="day month year" for 15/03/2026',
     'mdy dmy'),
    ('table.turn_into_dates("date") reads 2026-03-15 by itself', 'ymd'),
    ('table.find_average_of(["marks", "hours"]): the words that work on columns take a list of them',
     'across colMeans'),
    ('table.find_total_of(["marks", "hours"])', 'colSums'),
    ('table.count_rows(for_each_group_in="class")', 'tally'),
    ('table.add_column("rows_in_class", "count(marks)", for_each_group_in="class"): the filled cells of each '
     'group, beside each row', 'add_count'),
    ('table.count_each("class", in_percent=True)', 'prop.table proportions'),
    ('table.find_summary_of("marks", show=["interquartile range"])', 'IQR'),
    ('table.find_distances_between_rows(columns=["marks", "hours"], measure="euclidean")', 'dist'),
    ('table.add_column("marks_per_hour", "marks / hours"): inside a formula the column names stand alone',
     'with within'),
    ('table.sort_by("marks", biggest_first=True)', 'desc'),
    ('table.keep_first_rows(2)', 'slice_head'),
    ('table.keep_last_rows(2)', 'slice_tail'),
    ('table.replace_values_in("marks", 61, with_value=None)', 'na_if'),
    ('table.turn_into_numbers("price")', 'as.numeric'),
    ('table.turn_into_text("code")', 'as.character'),
    ('table.turn_into_categories("class")', 'as.factor'),
    ('table.find_average_of("marks", for_each_group_in="class"): for_each_group_in= belongs to one word, so no '
     'group stays behind and there is nothing to undo', 'ungroup'),
    ('table.explain("marks", using=["hours", "breakfast"]) prints each effect with its 95 % interval and p-value',
     'coef confint tidy'),
    ('table.add_predicted_column("marks", using=["hours"])', 'augment'),
    ('table.forecast("visitors", sorted_by="month", repeats_every="year"): a time series is a column; '
     'sorted_by= says the order and repeats_every= the season', 'ts'),
    ('table.explain("marks", using=["hours", "breakfast"])', 'LinearRegression'),
    ('table.explain("passed", using=["hours"], outcome="yes or no"): with no penalty (scikit-learn '
     'LogisticRegression shrinks the effects unless you give penalty=None)', 'LogisticRegression'),
    ('table.compare_models("marks", using=["hours"], check_on_left_out_rows=True) tests a model on rows it has '
     'not seen; simplydata has no word that cuts a table into training and test rows', 'train_test_split'),
    ('table.compare_to_truth("rapid_test", truth="infected")',
     'confusion_matrix classification_report accuracy_score'),
    ('table.add_clusters(how_many=3) puts the columns on one scale first (same_scale=False leaves them, as '
     'KMeans does)', 'KMeans'),
    ('table.add_z_score_column("marks_z", from_column="marks"): divides by the standard deviation with n - 1 '
     '(StandardScaler: with n)', 'StandardScaler'),
    ('table.fill_empty_cells_in("price", with_the="average"), or with_the="median"', 'SimpleImputer'),
    ('table.as_pandas() hands the table to scikit-learn; simplydata has no word for a random forest',
     'RandomForestClassifier RandomForestRegressor randomForest'),
    ('table.explain("days_absent", using=["hours"], outcome="counts that vary a lot") fits one negative '
     'binomial model; simplydata has no word for the thousands of genes DESeq2 and edgeR test together',
     'DESeq2 edgeR'),
]
_COMMON_CHART = [
    ('chart.draw_dots(x="hours", y="marks", colour="class"): the columns are named in the word that draws', 'aes'),
    ('chart.write_title_on_top("Marks in each class"), chart.label_x("Hours of study") and chart.label_y("Marks")',
     'labs'),
    ('chart.use_style("school"): one look for the whole chart, also "paper", "presentation", "dark" and "black '
     'and white"', 'theme theme_bw theme_minimal theme_classic theme_set'),
    ('chart.draw_dots(x="hours", y="marks"), then chart.write_names_on_dots("name")',
     'geom_text geom_label geom_text_repel'),
    ('chart.draw_area(x="year", y="population")', 'geom_area'),
    ('chart.draw_bars(x="class", y="marks", sideways=True)', 'coord_flip'),
    ('chart.set_range_x(0, 10) and chart.set_range_y(0, 100)', 'coord_cartesian'),
    ('chart.use_colours("blue", "orange", "green")', 'scale_colour_manual scale_color_manual scale_fill_manual'),
    ('chart.draw_dots(x="class", y="marks", show="average", error="standard error")', 'stat_summary'),
    ('chart.draw_bars(x="class", y="marks", colour="subject") puts the bars side by side; stacked=True puts '
     'them on each other', 'position_dodge position_stack'),
]
_COMMON_NUMBERS = [
    ('numbers.count()', 'length'),
    ('numbers.reverse()', 'rev'),
    ('block.repeat_whole_block(3) for 1, 2, 1, 2, or block.repeat_each_number(3) for 1, 1, 2, 2, on a block: '
     'sdata.number_block([1, 2])', 'rep'),
    ('numbers.find_summary(show=["smallest", "biggest"]) for the ends (R range); numbers in a row are '
     'sdata.number_list(1, to=10) (Python range)', 'range'),
    ('numbers.find_where_biggest(): the position counted from 0; R counts from 1', 'which.max'),
    ('numbers.find_where_smallest(): the position counted from 0; R counts from 1', 'which.min'),
]

OTHER_NAMES = {"sdata": _build(_COMMON_SDATA + _SDATA + _SDATA_FINAL + _SWEEP_SDATA + _HABITS_SDATA + _MISSING_PIECES_SDATA
                               + _STATSMODELS_SDATA + _REFLEX_NAMES_SDATA + _STATSMODELS_FINISH_SDATA),
               "table": _build(_COMMON_TABLE + _TABLE + _TABLE_FINAL + _TABLE_REVIEW + _SWEEP_TABLE + _HABITS_TABLE
                               + _REAL_CHAINS_TABLE + _MISSING_PIECES_TABLE + _STATSMODELS_TABLE
                               + _STATSMODELS_HAND_OVERS + _REFLEX_TABLE + _REFLEX_NAMES_TABLE
                               + _STATSMODELS_BATCH_1_TABLE + _STATSMODELS_BATCH_2_TABLE
                               + _STATSMODELS_BATCH_3_TABLE + _STATSMODELS_BATCH_4_TABLE
                               + _STATSMODELS_BATCH_5_TABLE + _STATSMODELS_BATCH_6_TABLE
                               + _STATSMODELS_BATCH_7_TABLE + _STATSMODELS_FINISH_TABLE),
               "chart": _build(_COMMON_CHART + _CHART + _CHART_2 + _CHART_3 + _CHART_4 + _SEABORN_MORE + _CHART_5_6 + _SWEEP_CHART
                               + _REAL_CHAINS_CHART + _MISSING_PIECES_CHART + _STATSMODELS_CHART + _REFLEX_CHART
                               + _REFLEX_NAMES_CHART + _STATSMODELS_FINISH_CHART + _MPL_GAPS_CHART + _MPL_GAPS_CHART_2 + _MPL_GAPS_CHART_3
                               + _MPL_GAPS_CHART_4 + _MPL_GAPS_CHART_5),
               "chart3d": _build(_CHART_3D + _CHART_3D_5_6 + _MPL_GAPS_CHART_3D),
               "numbers": _build(_COMMON_NUMBERS + _NUMBERS + _MISSING_PIECES_NUMBERS + _REFLEX_NUMBERS), "block": _build(_BLOCKS),
               "text": _build(_TEXT + _TEXT_FINAL), "dates": _build(_DATES + _DATES_FINAL),
               "groups": _build(_GROUPS + _GROUPS_FINAL),
               # numbers finishing PR: NumPy's, SciPy's and SymPy's names
               "numpy": _build(_NUMPY + _NUMPY_FINAL + _NUMPY_REVIEW + _MATHS["numpy"]),
               "linalg": _build(_LINALG),
               "random": _build(_RANDOM + _RANDOM_FINAL + _RANDOM_REVIEW),
               "fft": _build(_FFT + _FFT_FINAL),
               "stats": _build(_STATS + _STATS_REVIEW + _STATSMODELS_STATS),"special": _build(_SPECIAL + _MATHS["special"]),
               "scipy": _build(_SCIPY + _SCIPY_FINAL + _SCIPY_REVIEW + _MATHS["scipy"]),
               "sympy": _build(_SYMPY + _SYMPY_FINAL + _MATHS["sympy"]),
               "so": _build(_SEABORN_OBJECTS + _SEABORN_OBJECTS_FINAL),
               "lists": _build(_LISTS),  # families for 100 %, batches 1-2 (G12)
               # review of numbers-int-2: pandas' window and resample objects, df.rolling(3).mean
               "rolling": _build(_ROLLING), "expanding": _build(_EXPANDING), "ewm": _build(_EWM),
               "resample": _build(_RESAMPLE),
               # second review of numbers-int-2: each probed part of a library has its own list
               "ndarray": _build(_NDARRAY), "npma": _build(_NPMA), "npstrings": _build(_NPSTRINGS),
               "matrix": _build(_MATRIX), "sympystats": _build(_SYMPYSTATS), "hierarchy": _build(_HIERARCHY),
               "sparse": _build(_SPARSE)}
# hand-over decisions (approved by Manish 2026-11-28, "Yes go ahead"): each hand-over that stays one says why
# (left on purpose, coming with the networks phase, or coming later), and the names an existing word already
# does point to it (_hand_over_decisions.py)
OTHER_NAMES = decide_hand_overs(OTHER_NAMES)

# The namespaces: how each is typed in pandas and Polars, and how simplydata writes it ("str.replace")
NAMESPACES = {"str": "text", "dt": "dates", "groupby": "groups", "group_by": "groups", "GroupBy": "groups",
              "DataFrameGroupBy": "groups", "SeriesGroupBy": "groups",
              # charts finishing PR: matplotlib's and seaborn's names (plt.title, ax.set_xlabel, fig.savefig,
              # sns.lineplot, fig.axes[0].set_title, matplotlib.pyplot.hist) and pandas' df.plot.bar mean the chart
              # word: plt.title is write_title_on_top, not pandas' str.title
              "plt": "chart", "pyplot": "chart", "matplotlib": "chart", "mpl": "chart", "ax": "chart", "axs": "chart",
              "axes": "chart", "fig": "chart", "figure": "chart", "sns": "chart", "seaborn": "chart", "plot": "chart",
              "style": "chart", "Axes3D": "chart3d",
              # numbers finishing PR: NumPy's, SciPy's and SymPy's names (np.mean, np.linalg.solve, rng.normal,
              # scipy.stats.gamma, optimize.nnls, sp.Matrix.det): np.mean is numbers.find_average, not a table word
              "np": "numpy", "numpy": "numpy", "linalg": "linalg", "random": "random", "rng": "random",
              "Generator": "random", "RandomState": "random", "fft": "fft", "stats": "stats", "special": "special",
              "scipy": "scipy", "optimize": "scipy", "integrate": "scipy", "interpolate": "scipy",
              "signal": "scipy", "ndimage": "scipy", "spatial": "scipy", "sp": "sympy", "sympy": "sympy",
              "Matrix": "matrix",
              # seaborn's objects interface: so.Dot, so.Plot.facet, seaborn.objects.Hist
              "so": "so", "objects": "so",
              # Polars list and array columns (G12): pl.col("genes").list.sum, Series.arr.max
              "list": "lists", "arr": "lists",
              # review of numbers-int-2: pandas' window and resample objects (df.rolling(3).mean, df.resample("M").sum)
              "rolling": "rolling", "expanding": "expanding", "ewm": "ewm", "resample": "resample",
              # second review of numbers-int-2: each probed part of a library has its own list, so a name keeps its
              # own meaning (np.strings.add joins text, np.add adds numbers)
              "strings": "npstrings", "ma": "npma", "ndarray": "ndarray", "hierarchy": "hierarchy",
              "sparse": "sparse", "csgraph": "sparse"}
NAMESPACE_SHOWN = {"text": "str", "dates": "dt", "groups": "groupby", "chart3d": "Axes3D"}
# list. and arr. names (Polars list columns) are looked up only with list. or arr. in front: a bare sum, first or
# unique means the table's word, so the list namespace is not among the ones a bare name lists
# A name that a namespace does not list means the same as on a table (groupby().mean() is find_average_of); a
# text or date name never falls back, because there the table meaning is the wrong one (str.count is not count_rows).
# A matplotlib or seaborn name a chart does not list may be an sdata word (sns.load_dataset) or a numbers word
# (plt.cohere).
NAMESPACE_FALLBACK = {"groups": ("table",), "chart": ("sdata", "numbers"), "chart3d": ("chart", "sdata", "numbers"),
                      # numbers finishing PR: a NumPy, SciPy or SymPy name its own list does not hold
                      "numpy": ("numbers", "block", "sdata"), "linalg": ("numpy", "numbers", "sdata"),
                      "random": ("numbers", "sdata"), "fft": ("numbers", "sdata"),
                      "stats": ("sdata", "numbers", "table"), "special": ("numbers", "sdata"),
                      "scipy": ("sdata", "numbers", "block", "table"), "sympy": ("sdata",),
                      "so": ("chart", "sdata"),
                      # second review of numbers-int-2: the probed parts fall back only on lists that mean the same
                      "ndarray": ("numpy", "numbers", "block", "sdata"), "npma": ("numpy", "numbers", "sdata"),
                      "npstrings": (), "matrix": ("sympy", "sdata"), "sympystats": (), "hierarchy": (),
                      "sparse": ()}
# The probed parts that are not searched for a bare name (np.strings.add must not answer a bare "add"), and how each
# is shown; ndarray and np.ma names may be words of numbers (np.ndarray.sort is numbers.sort)
PROBED_SPACES = {"ndarray": "ndarray", "npma": "np.ma", "npstrings": "np.strings", "matrix": "Matrix",
                 "sympystats": "sympy.stats", "hierarchy": "hierarchy", "sparse": "sparse"}
WORD_SPACES = ("ndarray", "npma")
# The NumPy, SciPy and SymPy namespaces (numbers finishing PR) and seaborn.objects, and how a bare name shows each
NUMBER_SPACES = {"numpy": "np", "linalg": "linalg", "random": "rng", "fft": "fft", "stats": "stats",
                 "special": "special", "scipy": "scipy", "sympy": "sympy",
                 "so": "so"}  # seaborn.objects has its own list too, and a name it lacks is looked up the same way
# What can stand in front of a name and changes nothing: pd.read_csv, pl.DataFrame.join, df.merge, Series.replace
QUALIFIERS = {"pd", "pl", "pandas", "polars", "df", "DataFrame", "Series", "Expr", "LazyFrame", "frame", "s", "col",
              "data", "dplyr", "tidyr", "base"}
# How simplydata's own objects are written: chart.draw_bars is a simplydata word, not a name from another tool
SIMPLYDATA_OBJECTS = {"simplydata", "sd", "sdata", "table", "chart", "charts", "page", "numbers", "nums", "grid",
                      "block", "distribution", "dist", "formula", "f", "system", "curve"}


def other_name_parts(typed: str) -> tuple[str | None, str] | None:
    """("text", "replace") for str.replace, Series.str.replace or df["name"].str.replace("a", "b"); (None, "merge")
    for pd.merge, DataFrame.merge or marks.merge (qualifiers, or one name of your own, in front); None for a bare
    name, a simplydata word (chart.draw_bars) or anything else.

    What is inside brackets is left out first, so pl.col("name").str.contains("a") is str.contains; a bracket left
    open at the end (df.str.replace( or df.str.replace("a") is dropped. Namespace names are read in any capitals
    (Str.Replace, groupBy.filter). ("chart", "set_title") for ax.set_title, plt.title, sns.lineplot or
    fig.axes[0].set_xlabel: matplotlib's and seaborn's names."""
    found = _name_parts(typed)
    return None if found is None else found[1:]


def other_name_space(typed: str) -> str | None:
    """The namespace as typed in front of a name: "ax" for ax.set_title, "plt" for plt.hist, "str" for
    Series.str.replace; None when there is none."""
    found = _name_parts(typed)
    return None if found is None else found[0]


def _name_parts(typed: str) -> tuple[str | None, str | None, str] | None:
    """(namespace as typed, its kind, name), as other_name_parts reads them."""
    text = str(typed).strip()
    while text.count("(") > text.count(")"):  # a bracket left open: drop it and what follows
        text = text[:text.rindex("(")]
    while True:  # drop what is inside ( ) and [ ], innermost first
        shorter = re.sub(r"\([^()]*\)|\[[^\[\]]*\]", "", text)
        if shorter == text:
            break
        text = shorter
    parts = [part for part in text.split(".") if part]
    if len(parts) < 2 or not all(part.isidentifier() for part in parts):
        return None
    name, before = parts[-1], parts[:-1]
    spaces = {key.lower(): kind for key, kind in NAMESPACES.items()}
    for part in before:  # so.Plot.facet: seaborn.objects' Plot, not pandas' df.plot
        if part in ("so", "objects"):
            return part, "so", name
    for part in reversed(before):
        if part.lower() in spaces:
            kind = spaces[part.lower()]
            if kind == "stats" and any(p in ("sp", "sympy") for p in before):  # sympy.stats.Normal is not SciPy's
                return part, "sympystats", name
            if kind == "linalg" and "sparse" in before:  # scipy.sparse.linalg.spsolve
                return "sparse", "sparse", name
            return part, kind, name
    if before[0] in SIMPLYDATA_OBJECTS:
        return None
    if all(part in QUALIFIERS for part in before) or len(before) == 1:
        return None, None, name
    return None
