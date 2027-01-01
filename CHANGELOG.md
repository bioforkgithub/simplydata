# Changes

Each release lists what was added, changed or fixed. A renamed word, option or option value keeps working for one
release and prints a one-line note with its new name; then it stops with a message that names the new one. Old word
names stopped in 0.3.0; old option names, old option values and options given by place stopped in 0.4.0.

## 0.4.4 (2027-01-01)

### Fixed

- A list of columns with `in_rows_where=` now changes the same rows in every column. When the column of the condition was in the
  list, the columns after it could be left unchanged or changed in the wrong rows, in `change_column()`, `replace_values_in()` and
  `fill_empty_cells_in()`.
- `replace_text_in(matches_pattern=)` puts the pieces of the pattern in the new text: `with_value=r"\2 \1"` turns "Ann Lee" into
  "Lee Ann", as pandas does, on both engines. Before, it wrote the signs `\2 \1` into the cells. A piece that the pattern does not
  have stops with advice; `\\1` writes the signs themselves.
- A new column, or a changed one, with cells that have no answer (a number divided by 0, the log of 0) now says how many; they were
  empty without a word.
- `by_joining_text=` says in how many rows an empty cell was left out of the joined text.
- The sentence of `add_rolling_column()` over a time window is now also true when two rows have the same date.
- An Excel file is closed at once when the sheet asked for is not in it; on Windows it could stay locked for a while. A file that is
  not an Excel file inside stops with advice, not with a message about an "engine".
- At the Python prompt, a table asked for on a later line is always shown in full, never as "(shown above)" by chance.
- The help of `turn_into_yes_or_no()` and `turn_into_lengths_of_time()` no longer shows a line that stops.
- The notebook of the chaining book no longer shows an error under its install line.

## 0.4.3 (2026-12-31)

### Fixed: points of the closing audit (2026-12-31)

- The sentence under `find_likely_values_below_limit_of()` no longer says that the values are for tests.
- The note on rows that repeat one person names only the options that the outcome of the model takes.
- A p-value is said to count results this big *or bigger* in every printed sentence, lesson and book text.
- A rank test with too few rows for an interval says that no limit can be given, not "from at least infinite"; two notes of R that
  said nothing about the table are left out or repaired.
- Survival: "not known" instead of nan in a life table where nobody is left; an infinite `at_time_points=` stops with advice; a
  model with `distribution=` and no more events than numbers to work out says that its p-value means nothing.
- `say_what_it_shows()` gives the ends of an axis with as many digits as `get_scales_drawn()`.
- A fast table from a CSV file with a whole number above 9.2e18 can be shown, saved and drawn, up to 1.8e19 as in a normal table;
  above that it stops with advice at opening.
- `simplydata[exact]` asks for SymPy below 1.15: its trial version loses an exact curve length that 1.14 gives.
- A fast table says which text columns of a CSV file hold only numbers with spaces around them, and how to make numbers of them.

### Fixed: last small points of the checks (2026-12-30)

- Groups that are written the same way (the number 1 and the text "1" in one pandas column) are said once, in the same words,
  by `fit_line()`, `fit_curve()`, `fit_formula()`, `fit_distribution_to()`, `compare_distributions_for()`, `compare_shape_to()`,
  the words over time, `count_each()`, `find_most_common_of()` and the averages with `interval=`, `weights=`, `across=` or two
  group columns. `compare_profiles_of()` gave them to R as one group; it now stops with advice.
- `find_total_of()` says once, not twice, that a total is too big for whole numbers.
- `fit_line()` and `fit_curve()` stop with the advice of `explain()` when the numbers are too big or too close to 0 for their
  squares. They answered with a slope of 0, "infinite" or p = 1.
- Gray's test in `compare_survival()` says that it has no answer where R `cuminc()` marks this with a chi-square of -1; the
  statistic and the p-value are then empty.
- `find_model_averages_of()` with `comparing=`, `within_each_group_in=` or `over_range_of=` names a group whose ratio has no end,
  as it did without them. `outcome="groups"` names a group that has no row in one of the groups of the outcome. An interval of
  a chance that runs from below 0 to above 1 is said to say nothing.
- The pooled Cox model (`empty_cells="multiple imputation"`) names a group without events.
- Own slopes with `crossed_with=`: the note about a variance of about 0 names the crossed groups when it is theirs.
- A survey without degrees of freedom left says that it gives no interval and no p-value. The difference of two averages in a
  survey is said as "higher" or "lower".
- The survival words say when a time is infinite, and when a group is empty at a time because everybody had had the event.
  Ids that differ only after 16 digits are no longer called "the same value in every row".
- `make_design_table()` refuses 1 beside 1.0, and an empty number, as levels.
- Advice instead of a Python error: a list as `time=` or `event=` in `compare_survival()` and `explain_survival()`, and a number
  as the second thing in `compare_distributions_for()`, `find_each_peak_that()` and `find_each_dip_that()`.

### Fixed: sentences of the manual that were not true (2026-12-30)

- Three "The same underneath" boxes now say what the program does: `join_with()` keeps the order of the rows on Polars too,
  `remove_each_frequency_that(and_multiples=True)` leaves the average alone, and `add_rows_from()` keeps a column that only
  one table has.
- The box of `sdata.number_list()` names an example where `np.arange` really goes past the end: `np.arange(1, 1.3, 0.1)`.
- The example with `censored_by=` in `fit_distribution_to()` can be typed as it stands; it makes the column it uses.
- `add_clusters()` no longer says that the silhouette width shows whether clusters are real. It says how clearly they are
  apart; and `how_many="automatic"` can never answer "one group".
- `forecast(show="what helps predict")` says, in the help and in the printout, that the columns must be steady over time.
- Conditions that were missing are said: the survival words (people whose follow-up ended early), `find_return_levels_of()`
  (no trend over the years), `combine_studies(p_values=)` (the direction of the effects), `find_change_points_in()`,
  `compare_profiles_of()` and `add_axes_that_separate_groups()`.
- Values filled in by `find_likely_values_below_limit_of()` are for averages and spreads, not for tests.
- The help of `explain()` starts with the everyday part and what the answer rests on; the rest follows in short parts, with
  the part for experts at the end.
- The help of the words for samples and genes shows `measure="aitchison"` for reads whose totals differ much.

### Fixed: the dictionary of words and `sdata.help()`, from the last check before the launch (2026-12-30)

Texts only; every number is the same as before.

- `sdata.help()`, the manual and the dictionary say "needed" for each option a word stops without. It stood only beside a
  few; now it is found by calling every word without each option. Where one of several is enough, such as `is_above=` or
  `is_below=`, they say "one of these is needed".
- Words that take a value for each letter (`formula.find_value_at(x=2)`, `formula.put_in(x=2)`) say so, not "none: just write
  the empty brackets".
- Examples in the entries of the manual can be typed as they stand. Code over several lines is set whole as code, and a
  sentence that only starts like code is set as a sentence. A new test runs every line of code in the texts of all words.
- The non-inferiority test (`same_within=` with `not_lower=` or `not_higher=`) names the right R line, `t.test()`. It named
  TOSTER with `hypothesis = "MET"`, which answers the opposite question.
- `sdata.solve()` and `sdata.find_where_smallest()` say what they do not see: a pair of solutions close together, and a
  narrow dip.
- Clearer warnings: filling empty cells and later p-values, small samples and ranks, a cut-off judged on its own rows,
  "about 95 %" limits, columns that were not measured.
- The boxes "The same with the packages underneath" say when their picture belongs to the code below it, and name R
  psych for the intraclass correlation, as the word itself does.

### Fixed: tables and files, from the last check before the launch (2026-12-30)

- A save that fails no longer damages the file that was there before. The new file is written whole beside the old one
  and takes its place only when it is finished; a sheet, an HDF5 table and a database table are replaced whole or not at
  all. Every file type is tested. Cells a file type cannot hold are said in plain words, with what to do.
- `turn_into_numbers()` reads "0,125" as 0.125, not 125. When one column uses the comma both as a thousands mark and as a
  decimal comma, a note gives an example of each. True and False next to an empty cell become 1 and 0 on pandas too, and a
  number with more digits than a decimal can keep is said.
- `turn_into_dates()` no longer reads "15/03/26" as the year 26 or 15 on the fast engine: such cells become empty there
  too, and are counted. A note says when some dates of a column were read day first and others month first.
- `join_with()`: an empty key never matches an empty key, also with `keep="all rows from the other table"` and with NaN in a
  Polars table; `keep="all rows from both"` keeps a column of yours called `id_other`. A date against a text date, and a new
  name that is already taken, stop with the right advice.
- `gather_into_rows()` and `add_rows_from()` stop when one column would mix numbers, text, dates or true/false values; the
  fast engine turned dates into huge numbers.
- `.json` and `.jsonl` files keep every digit of a number (3.2e-15 was written as 0.0) and are read back exactly equal.
- A big CSV file (fast mode) gives the same table as a small one: "NA" is an empty cell, and a decimal or a text after 10,000
  whole numbers is read. Repeated and missing column names are called the same on both engines.
- Whole numbers with an empty cell become the text "1" and "3", not "1.0" and "3.0". A folder of files keeps 007 in a column
  that is text in one of the files, and group files saved as CSV come back with their kinds.
- `.html` files say that they are UTF-8, so "Åse" is read as "Åse". A note says when the page shows numbers shortened.
- With `fast=True`, ordered names (low, middle, high) keep their order.
- `sdata.find_where_smallest()` and `find_where_biggest()` say that a narrow dip or peak would be missed when the formula
  gave one value everywhere.
- New notes, for what pandas, Polars, Excel or Stata do: a total or formula past the biggest whole number; long IDs that lose
  digits next to an empty cell, in Excel and in Stata; text that begins with "=" and becomes a formula in Excel; infinite
  numbers, which are empty cells in .json and .jsonl files; the results
  of formulas on the other sheets of a workbook; dates read back as text; parts of a second; time zones in DuckDB.
- Plain advice instead of an error of the parent package: an empty file, a file in another encoding (the encoding is looked
  up in the file), text and numbers in one column, two columns of one name. `undo()` says when its 30 steps are used up.

### Fixed: the statistics book says where its data are made up (2026-12-30)

- Every entry that uses a made-up practice table now says so right under its question ("The data."), as entries are looked
  up one by one. Findings about a vaccine, passive smoking, two tablets and schools say it in the sentence, too: no real
  vaccine is meant by "cut the risk by about 15 %". No result changes. Test: tests/test_stats_book.py.

### Fixed: short texts of the cheat sheet, the help and the Colab notebook (2026-12-30)

- The cheat sheet names the practice table under each command that needs another one than "marks", and says when steps come
  first. Short texts now fit their words: `add_rolling_column` (average, total or another summary), `add_rank_column` and
  `turn_into_ranks` (1 for the biggest), `check_model_of`, `find_path_between_ends`, `find_parameter_that_gives`,
  `system.turn_into_table`, `system.draw_chart`. A 95 % confidence interval at `error=` is explained as in the statistics
  book. No public note names a test file. The Colab notebook says that step 6 averages only the rows kept.

### Fixed: how simplydata chooses methods, second half (2026-12-30)

No default and no number changes; only what is said. Tests: tests/test_method_basis_claims.py, tests/test_s3c2_factors.py.

- The memory limit is 2 GB for one word, or less when under 4 GB is free; it was said to be the same on every computer.
- R is named beside SciPy only where the reliability study compares the two; MATLAB, which it does not run, no longer is.
- `grid.smooth()` names its default, the moving average of 5 cells with empty edges. `grid.show_first_rows()` and
  `show_last_rows()` name `how_many=`, not the old `rows=`; `table.make_map_of()` names `smoothness=`, not `outside=`.
- `table.add_rows_from()`: a column of one table only is kept, with a note, and kinds that would mix stop with advice.
- `table.find_hidden_factors_behind()` no longer calls 0.6 "Kaiser's guide" for the KMO: Kaiser & Rice (1974) call only
  values below 0.50 unacceptable. The note and the entry now say the same.
- Sources say no more than they found: Milligan & Cooper 1985, Demidenko 2007, Veroniki 2016, Peters 2007, IntHout 2014,
  Hosmer 1997, Anderson & Walsh 2013, Noether 1987. MATLAB and scikit-image count corners when they label patches.
- 17 references have their pages, and 8 lose a doubled full stop. New: Kaiser & Rice 1974, Moritz 2000.

### Fixed: the texts of the chart words (2026-12-30)

No word, option or result changes. Tests: tests/test_chart_texts.py, tests/test_underneath.py.

- The help example of a chart word now draws the chart that its manual entry shows. Before, about 55 examples drew another
  one. The examples in the docstrings that make their own chart run as they are printed.
- The reasons for draw_boxes, draw_violins and draw_density said that options were missing which exist (whiskers_reach=,
  smoothness=). The entries of fit_formula and animate named options those words do not have.
- Notches that do not overlap are evidence that two medians differ, not proof; tiles at different heights can come from
  chance.
- The box of draw_threshold_check now draws the curves with their intervals, and the tests compare the curves, the
  letter, the shape of the plot and the hidden frame.
- The wind of the weather table is in km/h; the example of add_third_y called it m/s.

### Fixed: names from other tools, the Dictionary and what the reliability study says (2026-12-30)

- `sdata.help()` with a name from another tool: `rank`, `rankdata`, `min_rank` and `dense_rank` now lead to a call that
  gives place 1 to the smallest value, as those tools do. Also corrected: `drop_nans`, `arg_sort`, `complete.cases`,
  `left_join`, `clip`, `pct_change`, `rowSums`, `cummean`, `sin` (radians), `deg2rad`, `Probit`, `dunnett`, `siegelslopes`,
  `np.std` (says n - 1), `shuffle`, `geom_bar`, `read_sql` and more. The commonest names of base R, tidyverse, ggplot2 and
  scikit-learn that led nowhere now lead to a word, or say that there is none. More than 200 names are compared with the
  original on data with ties and empty cells: tests/test_names_do_the_same_job.py.
- The Dictionary prints the whole pointer, so options and warnings stay; says "no simplydata word" where there is none and
  counts those names apart; files R names such as `chisq.test` under their first letter; explains blocks, formulas, systems
  and curves; and marks with a star each example that needs a line before it.
- The reliability study leads with cases and words, not with the number of checks. Its report marks each comparison with
  the same package called directly, names every kind of explained difference, and leaves out of the count the boxes with
  nothing to compare. An explained NIST number that agrees to fewer than 7 digits now fails. Tighter tolerances for the
  Bayes factors, GEE and multiple imputation. New section "What this study does not show" in validation/README.md.

### Fixed: fewer false patterns in random noise (2026-12-30)

- `table.find_autocorrelation_of()` and `numbers.find_autocorrelation()` name "a pattern that repeats about every N rows"
  only when the Ljung-Box test they print is below 0.05 too. When it is not, they say that one correlation outside the
  band can come from chance alone when many are looked at. No number changes. Tests: tests/test_time_series.py.

### Fixed: "How simplydata chooses methods" (2026-12-30)

No default, word, option or number changes. Tests: tests/test_method_basis_says_what_is_true.py.

- 74 entries gave one fixed sentence instead of a reason. Each now says what the choice is good for, when to take it and
  when not, or that it is simplydata's own choice.
- "Convention" now only means that the package named does this. 88 defaults of simplydata's own (Holm's method for
  percents against one group, day before month in `table.turn_into_dates()`, the look of the charts ...) are labelled as its own
  choice, and tests known only from the paper of their inventor no longer count as a published comparison.
- The text no longer promises an option for every default; it says "we know of no study" instead of "no study fixes this".
- Corrected: a normality pre-test (Rochon et al. 2012), epsilon squared (Okada 2013), Conover after Friedman, "missing at
  random", the window of 3 rows of `table.add_rolling_column()`, `spread_power=2`, tolerances of the solvers, and R
  `splinefun(...)(x)`.
- Modified Poisson regression "rarely fails to converge"; the text and the message of `show="risk ratios"` said "always".
- What simplydata does differently from WRS2, epiR, irr, BayesFactor and statsmodels was run again with the versions
  named; the entries and the printed lines say what differs, not that a package is wrong.
- Every work named in a reason is in its references, and the other way round; Yates 1934a and 1934b are told apart.

### Fixed: a repeating pattern in random noise; the statistics book, pages 599 to 797 (2026-12-30)

Only what is said changes; every number is the same as before. Tests: tests/test_time_series.py, tests/test_stats_book.py.

- `table.find_autocorrelation_of()` said "a pattern that repeats about every N rows" of 39 out of 40 columns of random
  numbers. It now says so only when that correlation is outside the noise band it prints; when none is, it says that no
  repeating pattern stands out from random noise.
- `table.find_trend_of(repeats_every=)` says that its p-value assumes independent readings within a cycle too, not only
  from one cycle to the next.
- The book: why a MASE is above 1 (18.21), what the seasonal Mann-Kendall test does not allow for (18.5), which entry of
  chapter 20 teaches mediation, a report sentence without a p-value that ignores the four sites (17.17), and chance as a
  reason for the gap between two effects (20.2). The glossary is in one alphabet, "Underneath" no longer credits SciPy
  or statsmodels with the pandas and NumPy steps before the test, and the advice for planning topics no longer saves
  a table that does not exist yet.

### Fixed: the exercise book, the chaining book and the "Underneath" line (2026-12-30)

- Exercise 2.6 now takes back one step and counts 18 Maths rows (it counted all 54 rows); a shop keeps its colour in both
  charts of 2.10; seven answers also say in words what the numbers mean. The chaining book fills empty sales shop by shop,
  says that its island picture is turned against a real map, and takes its version from the library.
- The "Underneath" line of the manual, the dictionary and the cheat sheet names packages only; it gave "matplotlib barplot()",
  which is seaborn's.

### Fixed: the statistics book, pages 401 to 600 (2026-12-30)

No result, default or word changes. Tests: tests/test_stats_book.py.

- A p-value is no longer called "how likely chance is" (15.14): it says how often chance alone would give such a gap.
- Six pointers in chapter 12 named chapter 9 for models of yes or no, counts and ordered groups; they are in chapter 10.
- The non-inferiority example (14.11) says that shares of deaths may be compared only when everyone was followed equally
  long, which is not so in the "trial" table, and points to `table.explain_survival`. "The data even favour the new
  medicine" is taken out.
- The rat liver example (12.20) uses the treatments of the published study: a control, compound 217, and compound 217 with
  sugar, not "glucose" and "glucose and fructose". The numbers were right.
- The intraclass correlation names the function that runs, R `psych::ICC(lmer = FALSE)`, not `irr::icc()`.

### Fixed: "Understanding 103 Packages", chapters 0 to 7 (2026-12-30)

A check of every page. No result, default or word changes. Tests: tests/test_book.py, tests/test_charts.py,
tests/test_s3a3_checking.py.

- `draw_area(stacked=...)` prints a note when it averaged several rows at one x: its top edge is then not the total. The
  help text says so too. The book's example adds the rows up first, so its top edge is the total of each day.
- A legend that is moved (`put_legend_at_bottom()` and its family) names the line of `add_second_y()` and `add_third_y()`
  once, by its `labelled=` name; it stood there a second time by its column. Test: tests/test_mpl_gallery_batches_3_4.py.
- The sentence of `draw_interaction_lines()` says that crossing lines are a possible sign, which a test must check.
- The job lines name the package that does the job: pandas reads the tables in every chapter, undo() is simplydata's own.
- Wind is in km/h; the arrow is inside its chart; the forest plot shows studies; the yearly cycle comes from 12 years of data.
- Steps that asked for a table now show it, and charts drawn over their own data or legend have room.
- Here too, every made-up practice table is called made-up at its first use.

### Fixed: "Understanding 103 Packages", chapters 8 to 21 (2026-12-30)

- `explain()` with `robust_errors=` no longer says, for counts that vary more than a Poisson model allows, that the
  intervals are too narrow: robust errors allow for that, and the note now says so.
- `formula.find_turning_points()` calls a point such as 0 of `x**3` a flat step in its sentence, not a turning point.
  The table it gives back is the same.
- Every made-up practice table is called made-up at its first use, also the vaccine trials, the sea levels, the job
  course, the ability tests and the sampled schools.
- Every step that draws saves its picture, and the book shows it: 18 pictures more, among them two maps of samples.
- The gene counts are turned into shares before samples are compared, so the maps no longer follow the number of reads.
- Methods are shown on data that suit them: change points on a river, a forecast test without the shared season,
  chances checked on new patients, tests of spread and outliers on bell-shaped values, neighbours on months.
- The text says what a p-value is, when groups made alike are still not alike, that the default priors allow impossible
  marks, and what the numbers of a step do not show. Answers that were only described are now printed.

### Fixed: the statistics book, pages 1 to 400 (2026-12-30)

A check of every page. No result, default or word changes. Tests: tests/test_stats_book.py, tests/test_model_sentences.py.

- The "school" table has 180 pupils of 12 schools. The examples that test its pupils as separate rows (chapters 3 to 7)
  now say so, and point to `table.explain(..., grouped_by="school")`, which gives an interval that allows for it.
- An adjusted p-value is explained for all the pairs together, not for one pair.
- Every work named in an entry has its full reference in that entry's Sources (it was missing about 160 times).
- Signposts for paired rows name a word for paired rows; the reading of 8.10 quotes 21 of 100, as printed, not 22.
- A number no longer breaks at its decimal point at the end of a line; pictures with panels side by side are larger.
- `explain(..., outcome="counts in two steps")` says that its rate ratios are about the expected count as if 0 could
  happen, not the average of the counts above 0; `outcome="counts above zero"` uses the same words.
- A curve with `repeats_every=` is compared with a flat line (0 effective degrees of freedom), not with a straight line,
  and the note says that `chart.draw_smooth_line()` is another smoother than the model's curve.
- The cut-points of ordered groups say that group columns are at their baseline.

### Fixed: models, equations and charts of unusual data (2026-12-30)

Tests: tests/test_unusual_models.py, tests/test_unusual_r_models.py,
tests/test_unusual_equations.py and tests/test_unusual_charts.py.

- `grouped_by=`, `matched_by=` and `crossed_with=` read whole-number ids as they are. Ids above 2**53 that lie close
  together (10**18 + 50, 10**18 + 100) became one group, which gave other effects; ordinary ids give the same numbers.
- `explain()`: risk ratios with a group without a single yes, and rate ratios with a group whose counts are all 0, have
  no end (1.16e+14 times as high, p < 0.0001). A note now says that they cannot be trusted, as for odds ratios.
- `p_value_by="shuffling"` and `"bootstrap"` give no p-value when a column holds an infinite value (p < 0.0001 before).
- `sdata.solve(between=)` says what was searched: no longer "all solutions that cross were found" or "never cross", as
  solutions closer together than one of the 1000 steps can be missed.
- `sdata.solve(between=)` no longer lists a jump as a solution when the sides are far apart elsewhere in the range
  (`floor(x) - 4.5 + (x-5)**8 = 0` had 4 and 5 beside its two true solutions). Steep and flat curves keep theirs.
- `sdata.solve(exactly=True)` no longer names a number that does not make the equation true (`log(x)+log(x-3)=log(4)`
  is true at 4 only, not at -1).
- An infinite value stops the model words, `explain_survival()`, `fit_line()` and `fit_curve()` (also on a chart) with
  advice that names the column, not with a raw LinAlgError or a curve of nan. `fit_formula()` says how many such rows
  it skips.
- `find_columns_that_predict()` left out a column that holds one infinite value without a word, also the column that
  predicts best. It stops now, as the other model words.
- `explain()` with `curve_for=` or counts in two parts, and `explain_survival()` with `distribution=` or Fine-Gray, say
  when a ratio has no end because a group has no yes, no count or no event (1.6e30 times as high, without a word).
- `explain()`, `fit_line()` and `fit_curve()` stop when every number to explain is the same (R squared was -14.833), and
  the count models when every count is 0. `fit_formula()` says that there is no R squared then.
- `explain()` stops when a group column holds 1 and "1", and names numbers that are too big or too close together,
  instead of "can be made exactly from the others". `find_average_of()` for the groups of a column with numbers and text
  gives advice, not a raw TypeError.
- Charts say what they do not show; what is drawn is the same: rows with an infinite value, values outside the edges of
  `with_bins=[...]`, an empty place that a stacked area counts as 0, 1 and "1" that share a bar, a group of one row
  without an error bar, a name that matplotlib keeps out of the legend, a table with no rows. `show="count"` bars no
  longer call rows with an empty `y=` left out: they are counted.
- The model words that need R give advice before R stops: an outcome that never varies, counts that are all 0, a column
  with no value to fill in from, no event, a seed too big for R. What R cannot fit for another reason has a plain
  sentence before R's own text.
- The Cox model stands when only its proportional-hazards check fails (one event, or all times equal). "95 % CI infinite
  to infinite" was written where R gives no interval; it now says that it cannot be worked out, and the cells are empty.
- `outcome="shares"` calls numbers percents only when one is above 1: a share of exactly 1 no longer gets the advice to
  divide by 100. `crossed_with=` says when the two columns are not crossed.
- Mixed models with two groupings (`grouped_by=` with two columns, or `crossed_with=`): the note about a variance of
  about 0 names the grouping it is true of. It said for either one that the model is the same as without `grouped_by=`,
  also when the other grouping has a variance. The numbers are the same.
- `outcome="ordered groups"`: a note names a group whose rows are all in the lowest or all in the highest group of the
  outcome. It got a chance of 1.000 (95 % CI 1.000 to 1.000) without a word. Mixed models of counts and of yes or no have
  the note about a ratio without an end too.
- Two groupings that are one and the same (each group of one goes with one group of the other) no longer get a share
  each: the printout says that only the sum of the two variances is known.
- Numbers that differ only by rounding in the last digit (0.1 + 0.2 beside 0.3) count as the same in `explain()`,
  `fit_line()` and `fit_curve()`, which stop with advice (an R squared of -2.000 was printed). `explain()` also says when the
  numbers are too big or too close to 0 for their squares.
- Groups inside groups with too few rows, a count that is the same in every row and `crossed_with=` with one group give
  advice, where Python or R text was shown.
- Numbers below 0.001 on a heatmap are written with 3 digits (0.0004), not as 0.
- `formula.find_value_at()` with lists of different lengths names the lengths. A limit such as that of log(x) at 0 says
  that it comes from above. A normal distribution fitted to numbers near 1e200 stops with the reason; a t distribution
  with very many degrees of freedom is called as good as a normal one; `find_middle_range(0.95)` says that it reads
  0.95 %.

### Fixed: statistics on unusual data (2026-12-30)

Each repaired case was checked beside R 4.6.2, SciPy or pandas; results that were right are the same as before. Tests:
tests/test_table_stat_tests.py, test_s1_risks.py, test_s1_equivalence.py, test_table_summaries.py, test_time_series.py
and test_power.py.

- `compare_before_and_after()` on two yes/no columns in which no row changed said p < 0.0001 (chi-square = infinite). It
  stops now: there is no change to test (R `mcnemar.test()` gives NaN). With as many changes one way as the other it
  makes no continuity correction, as R: 5 and 5 changes give chi-square 0 and p = 1, not 0.1 and 0.752.
- Groups that are written the same way in one pandas column (the number 1 and the text "1") took each other's place, so
  `compare_risks()`, `compare_rates()`, `find_rate_of()`, the MANOVA, the size of an effect, mixed models, robust errors
  and strata lost rows or a group. They stop now and say how to make the column one kind.
- Values that are all the same decimal (0.1, 0.1, 0.1), and changes that differ only by rounding, gave t = -4.56e+15 and
  "fewer than 1 in 10,000 studies". The t-tests, and `same_within=` on averages, stop where R `t.test()` stops ("data are
  essentially constant"), and Welch's ANOVA, the one-way ANOVA, Tukey's and Levene's tests stop as they did for whole
  numbers; Yuen's test stops where R `WRS2::yuen()` gives NaN. Numbers whose squares
  do not fit a computer number (around 1e200 or 1e-170) stop with that reason.
- A group that skipping empty cells takes away whole is named in a note ("every row of "C" ...").
- `compare_counts_to()` names the declared categories that have 0 rows and are not counted; the number is unchanged.
- `find_rate_of()` and `compare_rates()` stop with advice when the time of a group adds up to 0 (a raw ZeroDivisionError
  before). An infinite value in a Pearson correlation (also with `rows_back=`), a canonical correlation, a MANOVA, Box's
  M or a test of a bell shape, columns that repeat each other in a canonical correlation, and a Kruskal-Wallis test on
  equal values stop with advice too.
- The correlation with `rows_back=` says that one column "follows" the other only when that shift is outside the band
  of random noise, and says so when a date column is not in order and `sorted_by=` is not given.
- `find_total_of()` and `find_percent_of_rows_where()` (shares of a total) say when a total of whole
  numbers does not fit and pandas or Polars therefore gives a wrong number.
- `sdata.table()` on a pandas table with two columns of one name gives advice, not a raw DuplicateError.
- `check_model_of()`: the p-value of the Goldfeld-Quandt test is R `lmtest::gqtest()`'s. statsmodels takes its two
  degrees of freedom the wrong way round, which changed the p-value when the number of rows is odd (stackloss, 21 rows:
  0.920 before, 0.931 now). Test: tests/test_statsmodels_batch2.py; the explained difference in validation/ is gone.
- `compare_matched_columns()` when every row puts the columns in the same order, and `compare_averages_of(based_on="ranks")`
  when all values inside every group are the same: the test runs with its effect size, and a note says why there is no
  interval (before, a raw R error from effectsize's bootstrap). Tests: tests/test_s1_part_a.py, test_table_stat_tests.py.
- `compare_averages_of()` with three or more groups: a note when R effectsize's interval does not hold the value of
  omega-squared or epsilon-squared itself (for example 0.00305 with 0 to 0). The numbers are R's and have not changed.
- `find_risk_over_time()` and `chart.draw_risk_curves()` with `competing_with=` and a column that holds only one group:
  the chances of that group, the same as without groups. Before, an empty table with "no events of any kind", and a
  flat curve at 0. Test: tests/test_s3b3_survival.py.
- Survey answers (`use_survey_design()`): the average, total, median, percentile or percent of a group without a filled
  value stays empty, with a note (before: 0 with 0 to 0); `compare_averages_of()` and `explain()` stop when the values
  are constant (before: a difference of rounding size with p < 0.0001); in `explain()`, text columns whose values are
  digits keep their own names, with 11 or more columns no estimate stands under the name of another column, and empty
  text cells are no longer a group called "nan" (pandas). Tests: tests/test_s3d1_planning_surveys.py.
- Survey answers: groups such as 1 and "1" stop with advice (they were merged); `explain()` names a column that adds
  nothing (R leaves it out without a word); a note where no row or every row of a group is a yes, because R's interval
  then has next to no width; plain advice instead of R's raw text for infinite values, one group, one cluster and
  population sizes smaller than the sample. Tests: tests/test_s3d1_planning_surveys.py.
- `find_survival_over_time(allowing_for=)`, `compare_survival(competing_with=)` and `find_risk_over_time()`: plain advice
  instead of R's raw text for infinite values, a column with one value and a single group. Test:
  tests/test_s3b3_survival.py.
- Smaller things: equal averages are called the same (not "0 lower"); `compare_percent_to(value="yes")` points out rows
  that hold "Yes"; `compare_risks()` and `compare_rates()` with 3 or more groups say that the p-values are not adjusted;
  `find_average_of(interval=95)` no longer calls an infinite value "too few values"; `groups=` of
  `sdata.find_how_many_needed()` takes a NumPy whole number; the example in a MANOVA message uses a table that exists.
- A pandas column that holds both the number 1 and the text "1" gets advice instead of a raw error as the groups of
  `count_each()`, `show_rows_with_outliers()`, `remove_rows_with_outliers()`, `run_on_each_group()`,
  `check_if_any_value_in()`, `check_if_all_values_in()`, `add_run_number_column()` and `find_summary_of(show=["joined text"])`;
  `compare_counts_of()`, `compare_each_pair_of(matched_by=)` and `explain()` with such an outcome stop with advice, because
  both groups were printed as "1"; so do `compare_balanced_groups_of(allowing_for=)` and `explain(spread_changes_with=)`,
  which merged them. Tests: tests/test_table_summaries.py, tests/test_table_stat_tests.py.
- The note on totals too big for whole numbers now also comes with `add_running_column()`, `find_summary_of()`,
  `keep_groups_where()`, `remove_groups_where()` and the total row of a cross table. Test: tests/test_table_summaries.py.

### Fixed: the example sentence in "Writing it up" (2026-12-30)

- The manual's example of a results sentence counted each child three times ("n = 18 per class", p = 0.023; there are 6
  children in a class). It is now a sentence in which each pupil counts once, with its interval, test, p-value and n.

### Fixed: the manual on numbers, grids, systems and data science ideas (2026-12-30)

- `grid.solve_for()` says rightly whether its answer fits. For a grid that is not square it always said that no x fits every
  equation, also when one does. The answers themselves are the same as before.
- The error of `grid @ other` names the words that exist, not a word planned for later.
- Every option of the words on numbers, grids, blocks and systems, and of the words of `sdata`, now has its line in
  `sdata.help()` and the manual (a few words follow with other corrections).
- `sdata.solve_matrix_equation()` says which sign q has in SciPy, MATLAB and R; the stability test for a feedback loop, the
  rules of `sdata.find_area_points()` and the special functions say exactly what they hold for.
- "Data science ideas" and the chapters for users of pandas, NumPy and SymPy: row steps, reshaping, paired tests, p-values,
  confidence intervals and rank tests are exact, and the example results sentence gives the average and SD of each group.
- R functions that do not exist are no longer named. Tests: tests/test_words_the_manual_names.py and
  tests/test_options_explained.py.

### Fixed: sentences that promised too much (2026-12-30)

Only what is said changes; every number is the same as before. Tests: tests/test_clear_sentences.py.

- `sdata.find_area_under()` gave "0 (error below 0)" for `exp(-10000*(x - 50)**2)` between 0 and 1000. The first
  sentence now says that a narrow part of the curve was missed, where it is, and to give a narrower `between=` or
  `exactly=True`; a formula that gave one value everywhere says that a narrow peak would be missed.
- When SciPy doubts an area or volume (it may be infinite, or the steps ran out), the first sentence says so instead of
  a small error. The same note of SciPy is said once, with how many times it came.
- `sdata.find_path_over_time()` says when it crossed the part between two switches (`heaviside(t - 50)`) in one step,
  and gives the `between=` of each piece. With `time_step=` it says that the moment of `stop_when=` is not in the table.
- A path that stops because a value shoots up is no longer called an empty tank, the time it names is the solver's own
  last one, and `test_method="stiff"` is not advised after itself. A slope along another letter (`d2u/dx2`) is answered
  honestly, not with `known={'d2u': 0.3}`. A second-order equation in a list is shown written as two, in your own
  letters. An answer that SymPy leaves as an equation no longer sounds as if no formula exists.
- `sdata.find_where_biggest()` and `find_where_smallest()` say "a peak" or "a dip", and where a better value stands,
  when one of the points checked first is better. "After 1 steps" is now "after 1 step".
- The strongest cycles of a spectrum no longer name one that is only rounding (below NumPy's limit, n * eps).
- `grid.solve_for()` no longer says "exactly" when LAPACK's own limit for the error reaches the digits shown.
- `grid.break_down(test_method="diagonal form")` says when its order is not that of `grid.find_eigenvalues()`;
  `grid.find_null_space(exactly=True)` says "whole-number" only of whole numbers; `grid.find_angles_to()` says that the
  columns are the directions when they look like rows.
- `formula.find_where_undefined()` says "none among the real numbers", and an endless set of solutions is said in words:
  b = 2*pi*n or b = 2*pi*n + pi, for every whole number n.

### Fixed: undo() at the Python prompt (2026-12-30)

- Two lines typed one after the other at the Python prompt could be taken for one line, so that `table.undo()` took back
  both steps. Each typed line is now a line of its own; a chain on one line is still taken back whole. Programs in a file
  were right before. Tests: tests/test_undo_at_the_prompt.py.

### Fixed: the 30-day course (2026-12-30)

Only the texts, tasks and worked answers of the days and lessons change; every word works as before. Tests:
tests/test_learn_days.py and tests/test_learn.py.

- The worked answers now give the answer itself, so you can check your own: 90 rows for each shop, V = 0.074, b = -0.819.
- The note on the forest chart names Cherria, which loses the most. A sudden drop in the river's nitrate is no longer
  taught as a steady trend, and seasons are no longer taken for one.
- The cities of the weather table share their 12 months, so they are compared within each month. The project (days 25 to
  29) allows for the 12 schools with `grouped_by="school"`, and the small project keeps all 180 marks.
- "The data cannot tell" replaces "No" and "close enough" where the p-value is large.
- The hexagon chart was described the wrong way round ("the darker, the more dots"): with the usual colours, dark means few
  and yellow means many. Corrected in `chart.draw_hexagon_bins()`, lesson 8 and the book of packages.
- A day says which example needs R or an extra (`simplydata[web]`, `simplydata[xarray]`). The tasks of lesson 14 are
  shared between its two days.
- The "Needs R" boxes are whole sentences and name the right packages; lesson 18 says that its survival plan needs R
  (gsDesign, powerSurvEpi).
- Lesson 24 gives the MASE numbers of its own printout and says that smaller is better. Lesson 31 gives the real reason
  why Chao1 adds almost nothing, and lesson 32 names the two samples that sit elsewhere on the map (HB4 and HE4).
- `system.draw_chart(show="poles and zeros")`: the legend stands beside the picture. Inside it, its x looked like one more
  pole.
- Charts of the lessons are easier to read: bars around their own number (lesson 20), a plain 1 on the ratio axis (lesson
  22), the raw and the filtered signal in two colours (lesson 25). Many sentences of the lessons are more exact.

### Fixed: a number where a formula has no value (2026-12-25)

- `formula.find_value_at(x=2)` of 1/(x - 2) gave 7.27e+134, and of (x**2 - 4)/(x - 2) 5.8e-11: what SymPy evalf leaves of
  x - 2 at 2 is not 0. It stops now and says that the formula has no value there, for every formula with a bottom, a log
  or a function with poles, also with several letters and with decimals (1/(3*x - 0.3) at 0.1). `sqrt(x - 2)` at 2 is 0,
  not 3.7e-68. Many values at once give inf or an empty value there, also where rounding made it a number. Every value
  that exists is the same as before.
- The same in `put_in()`, `show_as_decimal()`, `list_terms()` and `find_value_at()` of an exact grid.
- `sdata.check_solution()` says False, and why, when a side has no value at the solution; a rule such as 1/(x - 2) > 0
  stopped with SymPy's own error there.
- `sdata.find_sum_of_series("1/((n-5)**2)", between=[1, "infinity"])` gave 1.5e+287; it stops and names the term without a
  value.

### Added: the manual explains the maths (2026-12-25)

- A new chapter of the manual, "The maths functions: a complete list", names every maths function a formula and
  `numbers.take_function()` know: what it gives, its options, how a formula writes it, its other names and where it
  works. The everyday ones come first. It is made from the table in the code, so it cannot go out of date. Tests:
  tests/test_manual_maths_list.py.
- Lesson 38, "Exact maths, step by step": formulas with letters, equations, exact answers against decimals, angles in
  degrees, and what a slope and an area under a curve tell you (`sdata.show_lesson(38)`; needs `simplydata[exact]`).
- The help of `sdata.formula()`, `sdata.solve()`, `numbers.take_function()` and 13 other maths words says in plain words
  what the idea means, such as a slope, a limit, a prime number or an inverse. 12 more got such a note: `grid.find_rank()`,
  `grid.find_null_space()`, `grid.find_column_space()`, `grid.break_down()`, `grid.find_condition_number()`,
  `grid.take_matrix_exp()`, `sdata.solve_matrix_equation()`, `formula.find_fact()`, `formula.find_repeated_parts()`,
  `formula.make_simpler()`, `formula.find_fourier_series()` and `formula.take_transform()`.

### Fixed: function names in formulas, and the help (2026-12-25)

- `arcsin`, `arccos`, `arctan` and `arctan2` (also `asin`, `acos`, `atan`, `atan2`) now work in `table.add_column()`,
  as they already did in curves and exact formulas (NumPy). Before, they were refused with the wrong advice.
- `round(x)` and `round(x, 1)` work in the formulas of curves, fits and searches (NumPy round, as in `add_column`), and
  `log10(x)` and `log1p(x)` in `sdata.formula()` (SymPy log). `sdata.formula("cbrt(x)")` stays refused, because NumPy
  and SymPy give different cube roots below 0; the message now says how to write each.
- A long name that a formula does not know, such as `inverse_sine(x)`, is answered with the name to write (`arcsin`).
  The help of `numbers.take_function()` no longer promises that every name works in a formula.
- A formula without letters says "with no letters". Notes meant for the makers of simplydata are gone from the help, the
  messages and the documents. Tests: tests/test_formula_names.py and tests/test_no_makers_notes.py.

### Fixed: how some answers are shown and worded (2026-12-25)

- `table.show(with_decimals=0)` still wrote a point: 429.0. It now shows whole numbers, 429; the table keeps every
  digit, as before. Tests: tests/test_shown_answers.py.
- `sdata.solve(..., exactly=True)` with several equations now says "These are all the solutions" exactly where SymPy
  guarantees it. Equations with fractions, such as `1/x + 1/y = 5` with `1/x - 1/y = 1`, now get that sentence. Two
  kinds had it wrongly and lost it: polynomials with more solutions than SymPy can write down, and answers in which
  other letters stay (`a*x + y = 1`), which may not hold for every value of those letters.
- A table or a number list showed `-0.000000` for a zero with a minus sign, such as `cosine_of_degrees(90)`. It now
  shows 0.000000; the stored number is not touched.
- `sin()`, `cos()` and `tan()` in the formula of `table.add_column()`, and `numbers.take_sin()`, `take_cos()` and
  `take_tan()`, now say so when their numbers look like degrees (all multiples of 15, such as 30, 45, 60, 90) and name
  the way to write degrees. The answers are the same as before.
- `sdata.solve("2*x + 1 = 7")` said "all 1 solutions of a polynomial of degree 1, from the eigenvalues of its companion
  matrix". An equation with one solution now gets its own sentence, which names what NumPy does there: it divides.
- `table.fit_line()` wrote a line with a minus as `5.07 * amperes + -0.0433`, with and without
  `for_each_group_in=`. It now writes `5.07 * amperes - 0.0433`.
- A table with a column of pandas' own decimals (`Float64`) that holds whole numbers and an empty cell can be shown
  again; it stopped with "boolean value of NA is ambiguous". Its empty cells are written `<NA>`, as pandas writes them.
- `chart.write_names_on_dots()` works after `chart.draw_lines(with_dots=True)`; it stopped with "the last chart type
  is lines". Several rows that share one dot need one name, otherwise it stops with advice.
- `sdata.put_one_above_other(same_x=True)` lines the charts up: they shared the x range, but a chart with wider
  numbers on its y-axis started further to the right. The same for `same_y=True` side by side and in rows and columns.
- `chart.put_ticks_x()`, `put_ticks_y()` and `put_ticks_z()` on a log scale write the number of every tick you place:
  2, 40 and 900 had marks without numbers. `how_many=` and `whole_numbers=True` lost numbers the same way.
- A chart is shown once when `chart.show()` ends a notebook cell; it was shown twice. In a later cell, or when a word
  changed it after `show()`, the end of the cell shows it as before.
- `sdata.number_grid(from_formula="row * column", rows=3, columns=4)` works without SymPy, with NumPy alone, as its
  help says; it stopped with "sdata.formula() needs SymPy".
- `sdata.polynomial()` takes numbers written as text, such as `roots=[2, "1/3"]`, as exact numbers, also in
  `numbers=`, `x=` and `y=`; it stopped with "roots= needs numbers, but "1/3" is text".
- `sdata.solve("4.5/7.5 = 5.4/ec")` finds ec = 9 instead of asking for `between=`: an equation with the letter in the
  bottom of a fraction is solved when it is a straight-line equation once the bottoms are multiplied out, and no bottom
  is 0 at the solution. Any other one still asks for `between=` or `start=`.
- `find_number_fact()` and `find_fact()` list every name they know when a name is unknown: also the other names that
  work, such as "gcd" and "lcm", which were missing.
- A formula without letters that has no value says "The formula has no value ..."; it said "At  the formula ...".
- `sdata.formula("I*x")` says that I is read as a letter, as it says for i.
- Many values of a formula with exp(x) - 1 or log(1 + x) are worked out by NumPy expm1 and log1p, so they are right near
  0 too: `sdata.formula("exp_minus_1(x)")` at 1e-20 gives 1e-20 in a list, as for one value, where it gave 0.
- A formula made from another one (a slope, an area formula, a simpler form, `put_in()` ...) still takes a value for a
  letter that dropped out: the slope of 0.6*t is 0.6 at t = 5. It stopped, as "t" was not one of its letters.
- A sentence with an average or another result no longer writes a number that is not whole as a whole one: the average
  of 1.99 and 2 is written 1.995, where it was 2 (450.9975 is written 450.998, where it was 451). The result itself was
  always right.
- When `make_simpler()` or another rewriting of a formula takes away a place without a value, a note names it.
- Sentences no longer run together: `2: 7` for a group named 2, `central moment 2 = 8.75`, `column "1st" is column
  "2nd"`.
- Exact answers read plainly: 0.1 and 2.0, where 0.100000000000000 and 2.00000000000000 were written, and no
  "12 (about 12)" or "12 as a decimal: 12".
- `table.show(with_decimals=2)` says so when a number that is not 0 is too small and is shown as 0.
- Advice where it was missing: `solve()` of two equations without a start names `exactly=True`;
  `find_path_over_time()` says where it stopped and how to stop before a tank is empty; `find_where_undefined()` says
  what a root or a log needs; `change_unit_in()` says that a whole number is too big for the column.
- `chart.write_note()` at a place outside the axes says that the note cannot be seen.
- `sdata.list_ways_to_choose()` and `sdata.list_ways_to_order()` take a `range(...)` wherever they take a list.
- A column with a whole number too big for it says so, and how to go on, in every summary, `add_column()`, the charts of
  numbers and `keep_rows_where()` too, where they said that the column has no numbers.
- **A wrong limit**: `formula.find_limit_as()` of a formula with cases (Piecewise) took, at the place where one case ends,
  the case of the place itself for both sides. Each side now has its own case, and different sides are said. A limit at
  infinity of such a formula, which stopped with a SymPy error, now works.
- `sdata.table(..., fast=True)` with a whole number too big for it gives the same advice, where it stopped with a raw error.
- `formula.find_turning_points()` and `formula.find_where_undefined()` name the points in the order of the table.
- Two formulas with `+ - * /` or `**` between them stop with advice: write one formula text.
- `sdata.solve(exactly=True)` says that there is no solution also when equations with decimals contradict each other.
- `atn(x)` and `arctg(x)` in a formula lead to `arctan()`, no longer to `atanh()` or `arg()`.
- `log2(x)` works in every formula text, as `log10(x)` does (NumPy `log2`).

### Fixed: what the documents promise, and bad web addresses (2026-12-30)

- SECURITY.md and the README name every job that puts a file with your data in a temporary place, and say that the page
  of `chart.show_in_web_page()` stays there until you delete it. Nothing changed in what the words do.
- `sdata.table()` answers a web address with a mistake, a space or a password in it, and a damaged .xml file, with plain
  advice instead of a raw Python error. It never prints a password from an address.
- The README says which Python versions are tested, and names the author as CITATION.cff does. DATA_LICENSES.md lists
  every stored file, and LICENSE is the plain MIT text. The website has a first page.
- A release stops when its tag is not the version of the package. Tests: tests/test_front_pages.py.

### Fixed: packages named that did no work (2026-12-24)

- `sdata.show_packages_used()` and the short list at the end of a script named packages that the words had not called:
  a plain total asked its reader to cite statsmodels (only `weights=` uses it there), a plain median SciPy, and
  `table.undo()` python-docx and openpyxl. The lists of 33 words are now shorter. An option that does call a package
  still names it. `distribution.turn_into_table()` now names SciPy, which it left out.
  Tests: tests/test_cite.py.

### Fixed: `sdata.solve()` tells "no solution" from "endless solutions" (2026-12-24)

- Two equations that contradict each other (parallel lines) and two that say the same thing gave one and the same error.
  Each now has its own sentence.
- `exactly=True` said "no solution SymPy can write down exactly" where there is no solution at all; it now says so, and
  only where it is proved (SymPy groebner). An equation SymPy cannot solve exactly, such as `cos(x) = x`, stops with
  advice, not with SymPy's own error. Tests: tests/test_no_solution_messages.py.

### Changed: the long note on undo() and make_copy() is said once (2026-12-24)

- When a chain drops rows, the long note on how to go back is said the first time in a session; later chains get the
  short one: "The table was changed (table.undo() takes it back)."
- A chain that begins with `make_copy()` gets no such note: the original is kept already. Tests:
  tests/test_undo_note_once.py.

### Fixed: small heatmaps could show another row's name (2026-12-24)

- `chart.draw_heatmap()` with `.draw_one_chart_for_each_group_in()`: when the groups listed their names in a different
  order, or some names were missing, the numbers and colours of one small chart stood beside the names of another, with
  no warning. **Please draw such charts again.** Every small chart now has the rows and columns of the whole table, in
  the same order; a square with no number stays empty. `drawn_as="squares by size"` and `in_rings=True` too.
- Small heatmaps that cannot share one set of names (`cluster=True`, or a heatmap of all columns whose charts have
  different rows) now stop and say to add `same_x=False` or `same_y=False`.
- `chart.order_y()` was ignored on a heatmap with empty squares when the x-axis had an order of its own, such as days.
  Tests: tests/test_heatmap_names.py.

### Fixed: ready for SciPy 2.0 (2026-12-24)

- `table.compare_shapes_of()` with three or more groups used an option of SciPy that SciPy 2.0 takes away. It now uses
  the option that replaced it; the results are the same. simplydata still asks for a SciPy below 2.0 until all tests
  pass on it (issue #177). Tests: tests/test_full_stats.py.

## 0.4.2 (2026-12-24)

### Fixed: found by joining the words on GitHub (chain sweep, 2026-12-23)

No new word, option, value or result-column name. Tests: tests/test_chains_new_words.py, parts 6 to 8.

- `find_hidden_factors_behind(...)` could give another number of factors from one run to the next on Linux and Mac, in
  spite of `with_seed=`: psych's parallel analysis simulated its random data in worker processes that do not follow R's
  `set.seed()`. It now runs on one core, as it always did on Windows, so the same seed gives the same answer.
- `find_change_points_in(...)` with a `sorted_by=` column that is not in the table stopped with a plain `KeyError`. It
  now says which column is missing and which there are.
- A table with no rows left: `compare_forecasts_for`, `add_smoothed_column`, `draw_spectrum`, `draw_spectrum_over_time`,
  `draw_cross_correlation_bars` and `draw_one_chart_for_each_group_in` stopped with a plain Python error;
  `find_trend_of` and `find_rate_of` gave back a table with no columns, and `add_trend_and_season` printed
  "Method: None". They now say that the table has no rows.
- `compare_correlations(...)` of two pairs of columns needs at least 4 rows, and says so. One row gave a plain
  `ValueError`, three rows "values from nan to nan".
- `draw_density` of one value only, and `make_one_table_for_each_group_in` of no rows, no longer print "None".

## 0.4.1 (2026-12-23)

### Fixed: a column of the table before, asked for in a new table (chain sweep, 2026-12-22)

- `table.explain(...)`, `show_rows_that_pull_model(...)`, `compare_percent_to(...)` and the other words that give back a
  new table, followed by a word that asks for a column of the table before, stopped with only "Column "marks" not
  found" and the columns there are. The stop now also says that the column is still in the table you started from, and
  to start the step from there: `table.check_model_of(...)`.

### Fixed: chains of the words added since 4 December (chain sweep, 2026-12-22)

No new word, option, value or result-column name. Tests: tests/test_chains_new_words.py.

- `draw_share_tiles` and `draw_shared_circles` drew a wrong picture without a word when joined to another drawing or a
  scale of numbers: dots landed on the tiles at places that mean nothing, `use_log_scale_y()` left out the tiles at the
  bottom, and circles on a log scale gave an empty page. They now stop at the word, in either order, as a pie does,
  with the chain that puts the two charts side by side. Titles, borders and one chart for each group still go with them.
- A word straight after `find_correlation_between(...)` or `numbers.find_correlation_with(...)`, which give back one
  number, stopped with a plain `AttributeError: sort_by`. It now says that the chain ends at a number and shows the order
  that works: `table.sort_by(...).find_correlation_between("hours", "marks")`, or show="result table" to go on from a
  table. The number itself behaves as before. After `numbers.find_correlation_with(...)` the advice for `.pvalue` names
  that word (it named a table the user never made).
- A word straight after `grid.break_down(...)`, which gives several parts, says to take one part first.
- `chart.save("small.svg", marks_as_picture=True)` with marks matplotlib cannot store as a picture (the swarm of
  `draw_all_dots`, 3D dots, a line with a slope) says so in one note instead of matplotlib's own warning for each mark.

## 0.4.0 (2026-12-22)

### Removed: old option names (2026-12-22)

- The old option names stopped working. They were renamed in the talking-syntax, test_method= and reflex-names
  rounds, and this file promised that a renamed option keeps working for one release; that release was 0.3.0.
  They are the 443 renamed options that sdata.help() lists (80 different old names in 92 old -> new pairs, on 225
  words: tables 107, charts 32, grids 27, sdata 24, numbers 21, systems 8, distributions 5, blocks 1), and the 8
  that three words read themselves: first= and second= of compare_correlations, x_from=, x_to=, y_from= and y_to=
  of add_zoom_box, and y= and against= of draw_cross_correlation_bars. None was renamed after 0.3.0.
- An old option name now stops before the word runs, with a SimplydataTypeError that names the option to use, for
  example: `method= is now called test_method= (the old name stopped working in version 0.4.0).` An old switch
  names the new value: `bayesian=True is now called test_method="bayesian"`; bayesian=False names test_method=
  (leave it out). The stop is the same when the new name is given too, and sdata.help("method=") still says what
  each old option is called now.
- Still working, on purpose: color= on draw_funnel_plot and draw_interaction_lines (color= is colour= on every word,
  a spelling, not an old name).
- The other old ways that had a note since 0.3.0 stop too, each naming what to write instead:
  - old values of add_zoom_box's where=: "upper right", "upper left", "lower right" and "lower left" stop with
    `where="upper left" is now called where="top left" (the old name stopped working in version 0.4.0).`;
  - old values of find_interval_of's test_method=: "basic bootstrap" and "basic" stop with
    test_method="reverse percentile bootstrap";
  - options of the summary words given by place (D2): `find_average_of("marks", "class")` stops with
    `table.find_average_of("marks", for_each_group_in="class")`, and a third value (every=, across= ...) is named
    the same way; a number column second still stops with both readings;
  - `sides=1, higher="B"` (or `lower=`) with `same_within=` stops with `not_lower="B"` (or `not_higher=`).
  Tests (each fails on the code before this change): test_old_zoom_box_options, test_reverse_percentile_bootstrap,
  test_old_sides_higher_with_same_within_stops_with_the_new_spelling, test_risk_not_lower_and_not_higher,
  test_a_second_value_by_place_stops_and_names_the_option,
  test_every_summary_word_stops_on_the_second_value_the_same_way and
  test_three_values_in_the_old_places_stop_and_name_each_option.
- tests/test_old_names.py::test_every_old_option_name_stops_with_the_new_name calls every word with each of its old
  options and expects the stop with the new name; it fails on the code before this change (each call ran with a
  note). The tests that expected the note now expect the stop with the new name, and use the new name for the
  result.

- The GitHub page and the statistics book's first page say what is true today. README: the statistics book has 21
  chapters and is free under CC BY 4.0; the exercise book is being written (chapters 1 to 4, tables, so far); the
  quick start shows its real printout (rows numbered from 0, and the longer "Kept ... rows where ..." lines), and a new
  test, tests/test_readme_quick_start.py, runs the quick start and fails when its printout and the README differ.
  One list of what comes next on the README, docs/what_simplydata_handles.md and PLAN.md: an exercise book (being
  written), then circular (Circos-style) plots, geographic maps, networks and images, and a conda-forge
  package. The book's first page says "All 21 chapters are written. New methods are added to their chapters as
  simplydata gains them." instead of "New chapters are added one at a time." (tests/test_stats_book.py pins it).

- Statistics book, entries for book gaps E3: chapter 8 gains "Drawing what the model expects" (the line and band of
  model averages of birth weight by the mother's weight, one for smokers and one for non-smokers, R MASS birthwt, and
  the forest plot of the average change in the chance of a low birth weight, explain(show="changes in chance") then
  draw_forest_plot), chapter 13 gains "Are chances made elsewhere right" (the Brier score and the calibration
  intercept and slope of chances for the 332 Pima women of MASS Pima.te from a model of the 200 women of Pima.tr, with
  the calibration picture) and chapter 20 gains "Partners with the same values" (exact matching of the Titanic's first
  and third class on sex and age, R datasets Titanic, with match_exactly_on= and the "rows that found a match (ATM)"
  label explained). The pointers left by batch E3 in chapters 8, 13 and 20 now name these entries. Three new
  reliability-study cases are the book's examples, each checked against R (emmeans and the average change in chance
  worked out from the glm fit by its definition; DescTools and glm; MatchIt, sandwich and lmtest); new datasets
  Pima.te and Titanic. New references Arel-Bundock et al. (2024) and the MatchIt guide "Estimating Effects After
  Matching" (Greifer 2026); six glossary terms (change in chance, calibration intercept, calibration slope, exact
  matching, coarsened exact matching, effect in the rows that found a match). Fixed: the balance table printed a
  standardised difference of about -1e-17 as -0.000; it is now 0.000 (a regression test fails on the old code).
  After the three checks: chapter 8's reading says what the 14.3 points are (each mother's chance if she smoked minus
  if not, averaged over the 189 mothers; the plain gap is 15.3), that low means under 2500 g and comes from its own
  yes-or-no model, and the line now keeps the non-smokers' range (85 to 241 lb), so no quoted point lies outside the
  data; chapter 13 says Pima.te is a random split of one study, cites Vergouwe's 100 and 100 as a minimum to find
  chances that are clearly off, and the few-events note of compare_to_truth now says every number is unsteady, the
  Brier score too (a test fails on the old note); chapter 20 names effect_for=, says what a balance of 0.000 means
  after coarse groups, and advises fewer or coarser columns when rows find no partner. Pointers to keep_rows_where
  and repeat_each_row_by now name a chapter that has them; Searle et al. (1980) gains its issue, and emmeans is the
  2.0.5 that CI installs.
- Statistics book, entries for book gaps E2: chapter 9 gains "One column at a time" (the added-variable and
  component-plus-residual pictures of `check_model_of(show=)` on Prestige, R carData, where income bends, with
  `curve_for="income"` as the fix) and "Are two effects the same size" (`explain(test_whether=)` on Duncan, Fox's own
  example, with and without the minister and the conductor, the two rows that pull the model, and the
  cluster-robust test on the practice table school, where R's linearHypothesis() uses the residual df). Three new
  reliability-study cases check every number the entries quote against NumPy and SciPy worked from the definitions
  and against R car; validation's Duncan table keeps its occupation names. Four glossary terms (added-variable
  picture, component-plus-residual picture, linear hypothesis, Wald chi-square test); the issue number of
  Cleveland (1979) and the place of Fox & Weisberg (2019).
- Book gaps, batch E3 (the statistics book's topic checklist): `find_model_averages_of(..., with_picture=True)` gives
  the chart of the model averages, a line with its 95 % band over `over_range_of=` (one for each group of
  `for_each_group_in=`) or a dot with its interval for each group, drawn from R emmeans' own numbers in emmeans'
  order. `compare_to_truth("risk", truth=..., show="how true the chances are")` checks chances made outside
  simplydata: the Brier score with that of always predicting the share of yes (R DescTools::BrierScore), and the
  calibration intercept and slope with Wald intervals (statsmodels GLM, as R glm() and confint.default()), with notes on
  chances of exactly 0 or 1, separation and few events; `with_picture=True` gives the calibration picture.
  `compare_balanced_groups_of(..., test_method="matching on same values")` matches on the same values of every
  `allowing_for=` column (R MatchIt method = "exact", HC3 errors as the MatchIt vignette advises), and
  `match_exactly_on=` with `test_method="matching"` matches on the propensity score only among rows with the same
  values (MatchIt exact =); the printout counts the rows that found no partner. `check_model_of` now takes its Brier
  score from the same route (R DescTools, or the same formula with a plain note when R is not ready), so both words give
  the same number. `draw_forest_plot` also finds one bare "95 % CI low/high" pair. Tests first (all 47 new tests fail
  on the old code), 9 reliability-study cases (lalonde, birthwt), method basis, other names, underneath entries,
  statistics-book plan and checklist (O18, R07, AD02 covered), counts. After the independent review: exact matching
  that leaves out rows of the target population says the effect is for the "rows that found a match (ATM)" and
  counts them; a column of one value in `allowing_for=` stops in plain words; `draw_forest_plot` takes the bare pair
  only for the one column inside it on every row; the group picture's own columns never clash with a group named
  "below" or "above".
- Book gaps, batch E2 (the statistics book's topic checklist): `explain(..., test_whether="hours = sleep")` tests an
  equation of the effects after the model, or a list of them together (`test_whether=["hours = 0", "sleep = 0"]`):
  statsmodels `f_test()` for least squares (an F test) and `wald_test(scalar=True)` for yes or no, counts and
  positive numbers (a Wald chi-square test), as R `car::linearHypothesis()`, with the robust errors of
  `robust_errors=` and with `weights=`; the test is printed after the model and added to the result as one row,
  "hours = sleep (test)". It stops, with advice, for mixed models, curves, Bayesian models and the other model kinds,
  for a name that is not a term (listing the terms), and for repeated or redundant equations.
  `check_model_of(..., show="what each column adds")` draws one added-variable picture for each effect (statsmodels
  `plot_partregress`, as R `car::avPlots()`), and `show="bends in each column"` one component-plus-residual picture
  for each number column with a LOWESS line (statsmodels `plot_ccpr`, as R `car::crPlots()`, which centres the part:
  the dots are shifted, with the same shape). `result.f_test` now also points to `test_whether=`. Tests first (all 40
  new code tests fail on the old code, and the 2 new book tests on the old checklist), 7 reliability-study cases (Duncan, Prestige,
  birthwt), method basis (new references Fox & Weisberg 2019, Larsen & McCleary 1972, Velleman & Welsch 1981), other
  names, option pointers, underneath entries, statistics-book plan and checklist (O20, O21 covered), counts.
  Fixes of the independent review: a number in `test_whether=` always means the number (a column named like one
  stops, with advice to rename it), two terms with one name stop and are both named, the rank stops give their true
  reason (equations that repeat or contradict, or cluster errors from G groups testing more than G - 1 equations),
  the Method line shows an R call only in R's own names and forms (checked by running it in R), says how cluster
  errors differ from R (groups - 1 against the residual degrees of freedom) and names `cov_type="cluster"` for two-way
  clusters; the test row has "degrees of freedom 1" and "degrees of freedom 2"; `show="what each column adds"` draws
  interactions (as `car::avPlots()`); clearer stops for "(Intercept)", "wt:hp" and two "=" signs; `glht` now says
  how it differs. 22 new tests fail on the code before the fixes; new checks against R for robust GLMs, Gamma,
  negative binomial, two-way clusters and Newey-West errors.
- Statistics book, entries for book gaps E1: chapter 12 gains "A less strict correction" (the Huynh-Feldt correction
  on Potthoff and Roy's growth data, R nlme Orthodont, where Greenhouse-Geisser's epsilon is 0.87, a mild lack of
  sphericity; the 0.75 rule of thumb of Girden (1992) and a "Do not use" line for low epsilon; Lecoutre's form in mixed
  designs, and SPSS's 1976 formula as Dalgaard (2007) reported it) and "Tests that allow for unsure variances"
  (Kenward-Roger on ChickWeight, beside the Satterthwaite entry, with the caution that the model has one growth rate),
  and chapter 18 gains "Did the level change once, beyond chance" (Pettitt's test on the Nile, with the PELT search and
  the autocorrelation of each piece in the code). Two new reliability-study cases are the book's examples, each
  checked against every quoted number worked out in NumPy and SciPy, and against R (car, mauchly.test, trend,
  changepoint, acf). New references Girden (1992), Dalgaard (2007), Halekoh & Højsgaard (2014) and Cobb (1978); the
  article number of Haverkamp & Beauducel (2017) and the version of emmeans; four glossary terms (epsilon, Lecoutre's
  form, Kenward-Roger method, Pettitt's test); "a number called epsilon" instead of "a factor". The help of
  compare_averages_of and the method basis now say SPSS used the 1976 formula "at least up to 2007" and give the 0.75
  rule of thumb.
- Book gaps, batch E1 (the statistics book's topic checklist): `compare_averages_of(..., matched_by=,
  test_method="huynh-feldt")` gives the repeated-measures ANOVA with the Huynh-Feldt correction (R afex
  `correction = "HF"`; also "less strict"); an epsilon above 1 is used as 1, as afex and car do, and the printout says
  so. Both epsilons are now in the result table ("Huynh-Feldt epsilon" is new). `explain(..., grouped_by=,
  p_value_by="kenward-roger")` gives t-tests with Kenward-Roger degrees of freedom and adjusted standard errors (R
  lmerTest with pbkrtest; also "few groups, adjusted errors"), from the REML fit, with a note above 3000 rows that
  points to "satterthwaite". `find_change_points_in(..., based_on="ranks")` runs Pettitt's test of one change in level
  (R trend::pettitt.test), with U* and the approximate p-value on each piece. Tests first (46 of the 47 fail on the old code),
  7 reliability-study cases (CO2, Blackmore, sleepstudy, the Nile, Page's series), method basis, other names,
  underneath entries, statistics-book plan and checklist (N05, M06, AA15 covered), counts.
  After review: the statistics book no longer says these three are missing; a Pettitt p-value of 0.5 or more is
  said to be rough (and 1 to be the cap) instead of printed as exact; the Huynh-Feldt help and method basis say
  that in mixed designs car and afex use Lecoutre's (1991) corrected epsilon, which SPSS does not; the
  Kenward-Roger stop without grouped_by= is true for every outcome, and its P-values line names only what runs.
- A p-value that three decimals would show as 0.050 is now shown with enough digits to tell which side of 0.05 it
  is on ("p = 0.04995", "p = 0.05004"), so it no longer reads as not below 0.05 beside a sentence that says the
  0.05 line was crossed. p = 0.05 exactly and every other p-value are shown as before. The Shapiro-Wilk note of
  the group tests now uses the same display.
- Every other line that prints a p-value now prints it the same way: the method lines of the equivalence tests
  (TOST in compare_averages_of, compare_percent_to, compare_risks and compare_rates), the Breslow-Day verdict of
  compare_risks(allowing_for=), Grubbs's and Dixon's outlier tests, explain(show="changes in chance"),
  combine_studies(p_values=) and the title of the with_picture=True chart. So a p-value next to 0.05 shows its
  side of 0.05 there too, and an ordinary p-value reads "p = 0.011", "p = 0.0004" or "p < 0.0001" as in the
  sentences, instead of 3 significant digits ("p = 0.0110", "p = 0.000373").
- A large p-value in the test of a fitted shape (compare_shape_to(column, "lognormal") and the other families) now
  prints "There is no clear sign that the values of ... do not follow a ... distribution" instead of "could well
  follow", as the other shape and steadiness tests say it. The lesson 20 answer says it the same way.
- Statistics book, "Not in simplydata yet": each of the 86 topics now gives "Learn it", the official page of the
  function that does it, and "How to do it today", one line on carrying the table over with table.as_pandas() or
  table.save() and going on in that package. A test checks every link is there and the line uses only simplydata words.
- Statistics book, entries for book gaps D: chapter 17 gains "Several columns bell-shaped together" (Henze-Zirkler on the
  practice table ability_tests, and Mardia's test on the real Holzinger & Swineford scores read from R lavaan),
  chapter 9 gains "Choosing columns one step at a time" (stepwise selection by AIC on R's swiss; the lasso entry
  no longer says simplydata lacks it), and chapter 2 gains "Every group you could pick" (the power set) and "How
  long a curved line is" (the length of a curve). Three new reliability-study cases are the book's own examples
  (each checked against NumPy/SciPy, statsmodels or SymPy, and R); new references Austin & Tu (2004), Kirk (2023)
  and Strang & Herman (2016), with method-basis entries for the power set and the length of a curve; issue and
  publisher details for Whittingham et al. (2006) and Harrell (2015); six glossary terms.
- A large p-value in a shape or steadiness test now prints "there is no clear sign that ... is not bell-shaped" (or
  "... not steady") instead of "could well be ...", so the joint and the one-column shape tests and the steadiness
  tests say it the same way: the data cannot tell, which is not a sign of a bell shape. The "reading" cell of
  check_steady_over_time is unchanged.
- Book gaps, batch D (the statistics book's topic checklist): `compare_shape_to([list of columns], "normal")` tests
  whether several columns are bell-shaped together, by Henze-Zirkler (the default), `test_method="mardia"` (skewness
  and kurtosis) or `"royston"` (R MVN `hz()`, `mardia()`, `royston()`, called directly because `mvn()`'s default
  rounds to 3 digits; rows with an empty cell are left out with a note; a column that is a straight-line mix of the
  others stops); `find_columns_that_predict(test_method="step by step")` does stepwise selection by AIC (R stats
  `step(direction = "both")` from the model with every `using=` column, the same steps as MASS `stepAIC()`, lm or glm
  for `outcome="yes or no"` and `"counts"`), prints every step and warns that the final p-values are too small;
  `list_ways_to_choose("all sizes", out_of=[...])` lists the power set (SymPy `subsets` for each size, the 100,000-way
  limit applies) and `count_ways_to_choose("all sizes", out_of=n)` counts it (2**n, exact); and the new word
  `formula.find_length_of_curve(between=[a, b])` gives the exact length of a curve (SymPy `line_integrate` of 1 along
  the curve), or stops with the `sdata.find_area_under(...)` call that gives the number. MVN (MIT, a separate R
  program) joins the R packages CI installs and environment-full.yml. Nine new reliability-study cases
  (validation/cases_book_gaps_d.py), on Anderson's irises, Holzinger & Swineford's ability tests, swiss, MASS
  birthwt and closed forms, checked against NumPy/SciPy formulas, statsmodels, SymPy, MVN, MASS and pracma; checklist
  rows L11 and Y18 are now covered, with new rows AE04 (power sets) and AE07 (length of a curve). With a list of
  columns and "normal", `compare_shape_to` used to stop with one call per column; it now tests them together
  (with another shape it still stops with one call per column). Review fix round: `find_length_of_curve` checks with
  SymPy `continuous_domain` that the curve is real, unbroken and smooth on the range, and stops with the pieces to
  measure (it used to add up across the break of 1/x at 0, give a complex "length" for sqrt(x) on [-1, 0], and stop
  with a raw TypeError for abs(x)); its decimal advice is the length element sqrt(1 + slope**2); a column with the
  same value in every row now stops with that reason in all three joint tests, the joint tests' rank guard works on
  the columns put on one scale, and an R "singular" stop gives advice on units; `"gaussian"`, `"bell"` and the other
  names of `"normal"` now do exactly what `"normal"` does in `compare_shape_to` (one column: Shapiro-Wilk, not the
  simulated Anderson-Darling test of another shape; a list: the joint test); the step-by-step rows say "start" /
  "all columns" and "model left" (was "final model"), and an interaction in `using=` is named once ("hours :
  breakfast"; the interaction of "hours" and "breakfast" in the printout) and counted as a term; counts of more than
  4,000 digits print how many digits they have instead of stopping with Python's ValueError (the exact whole number
  still comes back).
- Statistics book, book gaps A, B and C: new or extended entries for every item of the three batches. These are
  trimmed averages (chapters 4, 5, 8, 12 and 14), the mosaic plot and log-linear analysis (chapter 6), hidden bell
  curves and the semi-partial correlation (chapter 7), Box-Tidwell and the influence measures (chapter 9),
  within-subject error bars, centring and AR(1) inside a mixed model (chapter 12), Hartley's Fmax (chapter 5), r
  from a reported test (chapter 4) and units (chapter 1). Chapter 2 gains a first entry on chances from a list of
  every outcome, with Venn diagrams. Chapters 5 and 9 point to PERMANOVA and cross-validation for robust MANOVA
  and Stein's shrunken R squared, left out. New checklist rows AE01, M17, O32 and Y21; seven new validation cases
  (two dice, centring within groups, and the book's examples on warpbreaks, birthwt, sleepstudy, sleep and two
  fields of meadow, each a table that suits its method). Box-Tidwell has its own entry in chapter 9.
- check_model_of(outcome="yes or no"): when no column bends clearly, the Box-Tidwell line now says "no clear sign
  that any column bends", and that the data cannot tell, instead of "no column bends".
- The statistics book keeps the heading "In simplydata" with the first lines of its code on one page.
- Book gaps, batch C (the statistics book's topic checklist): the rest of the trimmed-average family on
  `compare_averages_of(based_on="trimmed averages")`, all from R WRS2: two or three group columns
  (`for_each_group_in=[...]`, `t2way` and `t3way`, whose p-values come in WRS2's steps of 0.001, said in the
  printout), the same people in every group (`matched_by=`, `rmanova`; names not in every group are left out with a
  note), a mixed design of one matched and one between column (`bwtrim`, rows sorted first; between groups of different
  sizes stop with advice, as WRS2 1.1.7 bwtrim takes every group's size from the first group then), another column
  allowed for (`allowing_for=`, `ancova` at up to 5 of WRS2's own points, with the rows close by in each group and
  how WRS2 picks the points) and bootstrap tests (`p_value_by="bootstrap"`, `resamples=599`, `with_seed=1`:
  `yuenbt`, `t1waybt`, `ancboot`; the printout says the result is random and gives the seed; `ancboot` always uses
  WRS2's own seed 2, so `with_seed=` stops there). `t2way` and `t3way` run with R `options(digits = 15)`, as they
  otherwise round each value to 7 digits. `compare_each_pair_of(matched_by=, based_on="trimmed averages")` gives
  `rmmcp`'s pairs on the trimmed average of each person's differences, Hochberg-adjusted with R `p.adjust` (rmmcp's own critical values, meant
  as Rom's method, are worked out from the wrong column in WRS2 1.1.7, so they are not used). Two
  matched columns, the pairs of two group columns and the pairs of a mixed design stop with advice, and so do
  `allowing_for=` and `p_value_by="bootstrap"` without trimmed averages. `find_correlation_between(test_method="hidden
  bell curves")` gives the polychoric, tetrachoric, polyserial or biserial correlation, by the kinds of the two
  columns (polycor warnings that leave a usable answer print as a note; an answer at polycor's limit 0.9999 stops),
  with its standard error and polycor's check that the hidden scales are bell-shaped together (R polycor,
  GPL >= 2, a separate R program, joins the R packages CI installs and environment-full.yml);
  `compare_spreads_of(test_method="biggest over smallest spread")` gives Hartley's Fmax (R PMCMRplus `hartleyTest`;
  groups of different sizes stop with advice to use Levene's test). Ten new reliability-study cases
  (validation/cases_book_gaps_c.py) on warpbreaks, npk, PlantGrowth, WRS2's hangover, birthwt and MASS's survey;
  checklist row E10 is now covered, with new rows C21, E14, H08, M15, M18, N16 and N17.
- Book gaps, batch B (the statistics book's topic checklist): `compare_counts_of(column, for_each_group_in=[two or
  more columns])` does the hierarchical loglinear analysis by backward elimination, one interaction at a time
  with the likelihood-ratio test of nested R MASS `loglm()` fits (fitted to 1e-10, the same deviances as a Poisson
  GLM; `show="cells"` with a list stops with advice); `draw_error_bars(matched_by=)` draws within-subject bars
  (Cousineau 2005 with Morey's 2008 correction, R Rmisc `summarySEwithin`; "standard deviation" stops with advice);
  `explain(grouped_by=, neighbours_alike_in_order_of=)` fits AR(1) inside a mixed model (R nlme `lme` with `corAR1`,
  or `corCAR1` for uneven gaps; `own_slope_for=` gives the random slope), compared with the same model without it;
  the new chart word `draw_shared_circles` draws a Venn diagram of 2 or 3 groups (matplotlib-venn, MIT, in the new
  optional extra `simplydata[venn]`; the light install is unchanged); the new words `table.change_unit_in` and
  `numbers.change_unit` change units, temperatures by SciPy `convert_temperature` and the others by SymPy's exact
  `convert_to` factor (simplydata[exact]), with undo, and units of different kinds stop with the units of the same
  kind; and the new word `sdata.find_correlation_from(t= | z= | d= | odds_ratio=)` turns a reported statistic into r
  (R effectsize `t_to_r`, `z_to_r`, `d_to_r`, `oddsratio_to_r`). Rmisc (GPL-3, a separate R program) joins the R
  packages CI installs and environment-full.yml. Eleven new reliability-study cases (validation/cases_book_gaps_b.py),
  on HairEyeColor, UCBAdmissions, Student's sleep data, nlme's BodyWeight, mtcars, Lake Huron, nottem and the exact
  factors of NIST SP 811; checklist rows D15, M13 are now covered, F10 partly (conversions into r), with new rows
  M16, AE02 and AE03.
  Review fixes: the loglinear analysis is now true backward elimination (from the saturated model, the interaction
  with the largest p-value of 0.05 or more taken out one at a time, the model fitted again, the hierarchy kept),
  with the joint tests of all interactions of K columns and more, every step's tests, and the final model, every
  column named, with its likelihood-ratio and Pearson chi-square against the saturated model; a note when a whole
  combination of two columns is empty; the result table has the columns step, term, statistic name, statistic,
  degrees of freedom, p-value and "what happened" ("all at once", "step 1" ... "model left"; "taken out", "kept"). The AR(1) inside a mixed model counts its steps from each group's own
  start (groups evenly spaced but starting part of a step later made R stop), says why R `intervals()` gave no
  interval, and says when uneven gaps switch every group to `corCAR1`. The units words are now
  `table.change_unit_in(column, to=, recorded_in=)` and `numbers.change_unit(to=, recorded_in=)`, as
  `change_time_zone_in` (renamed before release by the naming method; `from_unit=` and `to_unit=` are other
  names); unit symbols keep their letter case ("Mm" stops instead of becoming "mm"), the sentences say "1 mile",
  "degrees Celsius", the exact factor is printed as a decimal too, and temperatures say how to change a column of
  differences (multiplied, without the offset). `find_correlation_from(z=)` says that Rosenthal's z / sqrt(N) of many
  textbooks gives a slightly larger r than effectsize's z / sqrt(z^2 + N); the odds-ratio note names the logistic
  distribution it assumes (Chinn 2000). `draw_error_bars(matched_by=)` says when colour= is a between-subjects column
  (the bars are not for comparing those groups), stops when a whole x-by-colour combination is missing (Morey's
  correction would be wrong), and says the bars come from the chart's own table. `draw_shared_circles` counts the
  groups after leaving out rows with an empty cell. One more reliability-study case (HairEyeColor: the final model
  and its fit).

- Statistics book chapter 21, "Bayesian answers", the last chapter: 8 entries from tested examples (credible intervals, Bayes factors for two averages, before and after, one average, counts and a correlation, Bayesian
  regression and mixed models, and posterior and prior predictive checks), 23 glossary terms and the references Kass & Raftery 1995,
  Lee & Wagenmakers 2013, Morey et al. 2016 and Gelman et al. 2013. Examples made to suit their methods: the Bayesian
  interval of an average now uses the Maths rows of "marks" (one row per child); the Bayes factor examples of two averages and of
  one average use blood pressure (`device_a`), which is close to bell-shaped, instead of the lopsided CRP; the correlation
  example takes the log of both blood tests first. The steps that check a Bayesian model now save their pictures. Issue
  numbers added to the references of the Bayesian methods. A new gap row: Bayes factors for three or more groups.
  Fixes from the chapter's three checks: the R-hat guide is now "below 1.01" (Vehtari et al. 2021), so an R-hat of
  1.01 itself gets the warning, and R-hat is printed with 3 decimals; the Bayes factor t-tests say that Rouder et
  al. 2009 used width 1 (0.707 is BayesFactor's default); `compare_average_to(test_method="bayesian")` says plainly
  that the number is taken away from each value first; `compare_counts_of(test_method="bayesian")` says "each value
  of" the column; `find_interval_of(test_method="bayesian")` says that its posterior has a formula, so it needs no
  resampling. The Bayesian mixed-model example now has breakfast too, like the model without schools. New gap rows:
  a Bayes factor t-test for unequal spreads, and Bayes factors for counts under other sampling plans.

- Statistics book chapter 20, "Cause and effect from observational data": 3 entries from tested examples
  (weighting on the propensity score, matching on it, and mediation), 19 glossary terms and the references
  Cole & Hernán 2008, Schisterman et al. 2009, Cole et al. 2010 and Abadie & Spiess 2022 (cited in the basis of
  `compare_balanced_groups_of` and `explain(through=)`); issue numbers and page ranges of the chapter's references
  checked in Crossref. Printouts fixed: the overlap line of `compare_balanced_groups_of` printed a propensity score
  of 1.2e-10 as "0" (now "below 0.001", also for a score of exactly 0 or 1), and said rows outside the overlap had
  "their effect guessed from the model", which neither weighting nor matching does; it now says what those rows do
  for each method, with and without `match_within=` (with it, such a row is left out unless a partner still free
  lies within the caliper), and no longer says they have "no row like them". The matching method line now says the
  MatchIt vignette also adjusts for the matched columns, which simplydata does not. `explain(through=)` left out
  two of its assumptions (nothing unmeasured behind both the exposure and the mediator; nothing the exposure
  changes behind both the mediator and the outcome), now says plainly that randomising the exposure does not make
  the two about the mediator and the outcome true, and when no simulation crossed 0 said "fewer than 1 in 10,000"
  next to "p < 0.001", which 1000 simulations cannot show (now: the p-value is too small for 1000 simulations to
  measure). The job_training description now says the 1800 dollars built in become about 1630 among the trained
  men and 1680 for everyone, as earnings cannot go below 0. The "weights above 20" note is now called
  simplydata's own level, not a published one. Difference-in-differences, exact matching, trimming of weights and
  sensitivity analysis for mediation are listed as not in simplydata yet. No new word or option.

- Book gaps, batch A (the statistics book's topic checklist): `show_rows_that_pull_model(show="all measures")`
  gives every row with DFBETAS ("pull on <effect>"), DFFITS ("pull on own prediction") and the covariance ratio
  ("pull on errors"), from statsmodels OLSInfluence (R `influence.measures()` for the other outcomes), and counts
  the rows beyond the usual cut-offs; `based_on="trimmed averages"` (20 %, or "trimmed averages 10") on
  `compare_averages_of` (2 groups: Yuen's test, SciPy; 3 or more: Wilcox's one-way ANOVA, R WRS2 `t1way`),
  `compare_each_pair_of` (R WRS2 `lincon`, with Hochberg's adjustment, which the printout says differs from the
  Holm adjustment of the default pair tests) and `compare_before_and_after` (Yuen's paired test, R WRS2 `yuend`);
  `find_correlation_between(allowing_for=, taken_out_of=)` gives the semi-partial correlation (R ppcor
  `spcor.test`); `check_model_of(outcome="yes or no")` adds the Box-Tidwell check of a straight log-odds link for
  each number column (statsmodels GLM, checked against R `glm()`); and the new chart word `draw_share_tiles` draws
  a mosaic plot (statsmodels `mosaic`). WRS2 (GPL-3, a separate R program) joins the R packages CI installs and
  environment-full.yml. Nine new reliability-study cases (validation/cases_book_gaps.py), on LifeCycleSavings,
  WRS2's eurosoccer, spider and hangover, swiss, birthwt and mtcars; checklist rows O29 and L12 are now covered,
  with new rows O31, E13, G14, B15 and D16.
  Fixes from the independent review: the effect size's bootstrap interval of `t1way` now uses exactly WRS2's
  alpha (1 - 95 / 100 picked another percentile), the "values all the same" stop keeps its capitals, a group too
  small for lincon's intervals gets the true reason, the semi-partial "Squared, ..." sentence is said only for
  Pearson's r, `based_on="trimmed averages 0.1"` stops and asks whether 10 % was meant, a misspelled `based_on=`
  lists "trimmed averages", and the Box-Tidwell check says it cannot be worked out when the refit separates the
  outcomes instead of reporting no bend.

- Statistics book chapter 15, "Power, sample size, study designs and surveys": 21 entries from tested examples,
  35 glossary terms and the reference McKay et al. 1979 for Latin hypercube samples. Printouts fixed: the z-test
  power sentence had two commas before "using"; the rates plan now names the follow-up time and the extra spread;
  `sdata.make_random_assignments(for_each_of=)` now says the count is for all the lists together. Reference texts
  of chapter 15 checked in Crossref (issue numbers and places added). After three checks of the chapter, more
  printouts were fixed: Freedman's formula is said to work out the events first, then people (as R powerSurvEpi
  does); the few-clusters note no longer quotes an unsourced "add one cluster" rule and advises a simulation
  instead; `make_random_assignments` says random block sizes make the end of a block hard (not impossible) to
  guess, advises larger blocks in an open trial, and names R 3.6.0 (not the running R) as the oldest R that gives
  the same list; the rates plan says "1 unit" and that `extra_spread=` is the negative binomial's alpha, 1 divided
  by R's theta. The book's examples now have 10 clusters per group, the same follow-up time in both rate plans,
  a one-row-per-patient table for stratified rows, larger random blocks, and a split plot in 3 blocks.

- Reading R's .rds files: `sdata.table("results.rds")` opens an R data frame saved with saveRDS. R's own readRDS
  reads it (through rpy2, so it needs `pip install "simplydata[r]"` and R), compressed with gzip, bzip2 or xz or
  not at all. Factors become categories in the order of R's levels, NA becomes an empty cell and dates stay dates,
  as `sdata.get_example(from_r_package=)` makes them (the same code). R older than 4.4.0 is refused before
  anything is read, because it could run code hidden in an .rds file (CVE-2024-27322). A file that holds something
  else (a model, a list, a vector) stops and says what it holds; .RData and .rda workspaces stop with the advice
  to save one data frame with saveRDS; an .rds web address is not downloaded. No new word or option.
  Open only .rds files you trust. R 4.4.0 or newer closes the known hole, and simplydata refuses older R. Date-times keep their time zone (R's tzone), and durations (difftime, hms) become time spans; a column of
  lists or of 64-bit whole numbers (bit64 integer64) stops with advice, naming the column only. This also holds for
  `sdata.get_example(from_r_package=)`, which used to turn a column of lists into text and time zones into plain
  times. `sdata.table("folder/")` leaves .rds files out, so a folder of CSV files with one .rds file does not need R.
  R's version is asked once a session.
- The public pages say what simplydata is and does today (README, its links on PyPI, docs, validation/README.md, PLAN.md, CONTRIBUTING.md, SECURITY.md, GOVERNANCE.md): the test repository's sixth pass with 0.3.0, the words compared counted from the report, no old word names, and what is coming soon.
- Tied values in three rank tests now follow the parent package or say what they do: the Wilcoxon signed-rank test (compare_before_and_after and compare_average_to with based_on="ranks", compare_each_pair_of with matched_by=) below 50 values with ties or zero changes gives R 4.6 wilcox.test()'s exact p-value and V, run in R (Student's sleep data: p = 0.003906, was 0.00909), and without R says it is the normal approximation; compare_spreads_of(test_method="ansari") with ties, or with 50 to 54 values in a group (SciPy exact, R not), runs R ansari.test() (iris sepal widths: p = 0.7385, SciPy 0.6626), and without R names SciPy and no longer says "as R"; the runs tests (compare_shapes_of(test_method="runs"), check_random_order) give a note with advice when values are tied, and check_random_order reads a large p-value as "no clear sign of a pattern".
- Colab first steps: says that red or yellow messages from Colab's own older packages are harmless, that Colab *may* ask for a restart, and step 5 now shows only the first 5 kept rows instead of all 43.

### Added: the statistics book, chapter 17: Patterns across many columns (2026-12-17)

- `docs/stats_book/ch17_many_columns.py`: 20 entries (principal components; Bartlett's test of sphericity and
  other covariance-matrix tests; exploratory and confirmatory factor analysis; canonical correlation; k-means and
  hierarchical clustering with silhouettes and the cophenetic correlation; distances between rows and between two
  tables, with the Hausdorff distance; NMDS; principal coordinates with Aitchison distances; correspondence
  analysis; PERMANOVA with the spread check; ANOSIM and SIMPER; linear discriminant analysis; redundancy and
  canonical correspondence analysis; Mantel and Procrustes; richness, Shannon, Simpson and Hill numbers;
  rarefaction and Chao1; log-ratio columns), with the chapter's opening, 70 glossary terms and a "Further
  explanation" box for each entry. Partial least squares (Y17), tests of multivariate normality (Y18), Gaussian
  mixture clustering (Y19) and indicator species (Y20) stay missing parts, and the Mahalanobis distance of each row
  to the centre (Y15) a partly covered one, said plainly in the text.
- Printouts: an average silhouette width is shown with enough decimals to stay in the band its label names
  (0.253 printed as "0.25" read as "no real structure" next to "weak structure"); a cluster tree cut with
  how_many= now says fcluster(t=N) gives at most N clusters, instead of "cut into N" when it made fewer.
  Regression tests fail on the old code.
- The help example of chart.draw_cluster_tree uses the meadow plots (Bray-Curtis suits their counts) instead of
  the resistome, whose read totals differ up to 55-fold.
- Fix round after three checks of the chapter. Printouts: the silhouette guide now uses the cut-offs of its labels
  ("above 0.25 to 0.50 weak", not "0.26 to 0.50", so 0.253 lies in the band it is called), and a width just above
  a cut-off keeps the decimals that show it (0.25001, not 0.2500); ANOSIM says its R runs from -1 to 1; the note
  on very different row totals says raw counts are right when the totals are real amounts (plants in a plot), and
  shares or Aitchison distances when they come from sampling effort (sequencing depth); Chao1 is called an
  estimate of the kinds in all and a lower bound, not "the number there would be if sampling went on"; the SIMPER
  ratio line says the ratio is a column of the table given back. Regression tests fail on the old code. No new
  word or option.
- Examples (the same underneath boxes): canonical correlation on ability_tests (visual against speed tests, 301
  independent pupils) instead of the school table, whose pupils are clustered in schools; ANOSIM and SIMPER on the
  meadow plots instead of raw reads; Mantel and Procrustes with measure="aitchison"; rarefaction at the smallest
  total, 1,285 reads, so no sample is left out. The book prints a source without a second full stop after a
  title's own "." or "?". Reliability study: two cases on the published Holzinger and Swineford scores
  (compare_spreads_of against="no links" against R psych::cortest.bartlett, and find_correlation_between with two
  lists against R cancor and the Wilks test).
### Added: the statistics book, chapter 16: Combining studies (2026-12-17)

- `docs/stats_book/ch16_combining_studies.py`: 10 entries (random-effects meta-analysis with REML, Hartung-Knapp
  intervals, the prediction interval, tau, I-squared and the Q test; the forest plot; effect sizes from published
  estimates and the show= measures; the common-effect model; DerSimonian-Laird and Paule-Mandel; Hartung-Knapp
  against the normal interval; Mantel-Haenszel and Peto pooling of 2 x 2 tables; subgroups and the test of subgroup
  difference; meta-regression; the funnel plot with Egger's and Peters' tests and trim and fill), with the
  chapter's opening, 21 glossary terms and a "Further explanation" box for each entry. Leave-one-out and influence
  (T09) and multilevel and network meta-analysis (T10) stay gaps, said plainly. Every pooled number was checked
  against R metafor (rma, rma.mh, rma.peto, regtest, trimfill, confint) and R meta (metabias).
- A new "same underneath" entry, combine_studies(test_method="common effect") (metafor rma(method = "EE")), on the
  homogeneous passive_smoking studies, with its entry in "How simplydata chooses methods" (1077 in all after chapter 15); its
  real-data case is the BCG common-effect case of the reliability study, now labelled with this option. Examples
  that suit their method: the Mantel-Haenszel and Peto entries keep the three trials nearest the equator (rare
  events, groups of like size, a small effect, trials that agree) instead of all 13 heterogeneous trials. The
  manual's example of draw_forest_plot is now a forest plot of combine_studies' result (squares by weight, the
  diamond and the prediction interval) instead of Tukey's differences. Two new references (Rücker et al. 2008 on
  I-squared, Bender et al. 2018 on very few studies); issue numbers and full page ranges added to 27 references of
  combining studies.

### Fixed: printouts read in chapter 16 (2026-12-17)

- combine_studies: when metafor's confint() cannot reach an end of the interval of tau-squared and I-squared
  within its search (tau-squared up to 100, as with two studies in a subgroup), the line says "0.0293 to above 100"
  and "31 to above 99 %", as metafor prints ">100"; it said "0.0293 to 100" and "31 to 100 %", as if those were the
  ends.
- draw_forest_plot and draw_funnel_plot on combine_studies' result no longer say "Note: 3 rows with empty ... were
  left out of this chart": the forest plot draws the prediction interval (which has no weight), and both leave out
  the rows of the tests by their row kind, not for an empty cell. Only a study with an empty cell is now counted.
- combine_studies: when the studies differ less than chance alone would make them, metafor's confint() finds both
  ends of the interval of tau-squared below 0 and calls it the empty set; the lines said "tau-squared = 0, 95 % CI
  below 0 to 0" and "I-squared = 0 % (95 % CI below 0 to 0 %)", which no variance or share can be. They now say
  "95 % CI empty, as the studies differ less than chance alone would make them". When both ends lie above
  metafor's search, the line says "95 % CI above 100" once instead of "100 to above 100".
- The manual's example of draw_funnel_plot uses the 37 passive_smoking studies (they hardly differ, so a funnel
  can be read) instead of the BCG trials, whose spread latitude explains.
- References: the Cochrane Handbook chapter 10 with its version (6.5.1, 2026), editors and current address; issue
  numbers for Rücker et al. 2008, IntHout et al. 2014, Sweeting et al. 2004 and Hedges et al. 1999.

### Added: the statistics book, chapter 19: Directions, places and extremes (2026-12-17)

- `docs/stats_book/ch19_directions_places_extremes.py`: 12 entries (the average direction with the resultant length,
  the circular standard deviation and a rose diagram; the Rayleigh test and the von Mises shape; Moran's I with two
  kinds of weights; great-circle distances on the globe; the variogram; filling in between points; nearest rows,
  the convex hull, Delaunay triangles and Voronoi regions; block maxima, the GEV curve and return levels with
  profile-likelihood intervals; choosing a threshold; peaks over a threshold with the generalised Pareto curve and
  the extremal index), with the chapter's opening, 36 glossary terms and a "Further explanation" box for each
  entry. The gaps are said plainly in the text: comparing directions between groups, kriging, point-pattern tests,
  great-circle distances as a result of their own, declustering and extremes with a trend.
- Five new references, each cited in the basis of the word it supports: Legendre 1993 (find_autocorrelation_of),
  Banerjee 2005 (on_globe=), Journel & Huijbregts 1978 (find_variogram_of), Okabe et al. 2000 (Delaunay triangles
  and Voronoi regions) and Bentley 1975 (find_nearest_rows_to). The references of the chapter give issue numbers,
  page ranges and the place of the publisher. No new word or option.
- Fixed: `table.find_autocorrelation_of(on_globe=True)` with every pair as neighbours (the default weights) gave
  straight-line distances on the degrees, not great-circle distances, because spdep's nb2listwdist() does not read
  the crs of an sf table; it is now given longlat = TRUE. Moran's I of the practice table "stations" moves from
  0.1995 to 0.1741 (the value with east and north in metres is 0.1739). Results from 0.3.0 and earlier with
  `on_globe=True` and no `nearest=` should be worked out again; `nearest=` was right.
- Printouts fixed after three checks of the chapter: on_globe=True says its great-circle distances are in metres
  (spdep measures them in metres, not km); `find_nearest_rows_to` counts the rows from 0, as every other word does
  (it counted from 1); `find_variogram_of` says "the variogram range" and calls the nugget a semivariance;
  `find_return_levels_of` reads a shape interval that holds 0 as "the data cannot tell this tail from" a Gumbel or
  exponential tail (it said "close to"), and speaks of bursts, not runs, for the extremal index; the Rayleigh test
  with a large p-value says the data cannot tell the directions from an even spread (it said "could well be
  spread evenly"); `find_values_at(joined_by="smooth triangles")` no longer says "as R interp(linear = FALSE)",
  which uses Akima's splines; `sdata.get_example()` says every practice table is made up (it called four of them
  real published data). The method basis of the Rayleigh test says "most powerful invariant test".

### Added: the statistics book, chapter 18: Time series and forecasts (2026-12-17)

- `docs/stats_book/ch18_time_series.py`: 23 entries (rolling summaries; lags, changes and totals per month;
  smoothers; loess and kernel regression; the Mann-Kendall test and Sen's slope; detrending; STL; autocorrelation
  and the Ljung-Box test; autocorrelation bars and lag dots; cross-correlation; the periodogram; the ADF, KPSS,
  Zivot-Andrews, range and Leybourne-McCabe tests; change points by PELT; interrupted time series; Holt-Winters,
  auto.arima, ETS and STL forecasts; forecasts checked on held-back readings with MASE and the Diebold-Mariano
  test; VAR and Granger tests; ARDL and ARIMA with an outside column; the Engle-Granger test and the long-run
  effect), with the chapter's opening, 60 glossary terms and a "Further explanation" box for each entry.
  Pettitt's test (AA15) is now a missing part, said plainly in the text.
- Examples that suit their method: the help example of table.find_trend_of uses repeats_every="year" (monthly
  visitors have a season); the "same underneath" examples of explain(sorted_by=, rows_back=), explain(show="long
  run"), check_steady_over_time with a list of columns and forecast(using=) use the fjord logger (the sensor
  columns are steady). The made-up fjord_logger table is drawn again (docs/make_fjord_tables.py): a shared, slowly
  wandering water mass now moves oxygen and temperature, so each column wanders and the two wander together (before,
  both were a straight line plus the tide, steady around a line). Its seed is one whose three days the checks read
  as made (with the first seed, Johansen's trace test found both columns steady, and the table.VECM pointer
  example stopped). The examples show the one-column checks first,
  forecast(using=) is shown next to the same ARIMA without the outside column, and the Diebold-Mariano example
  compares exponential smoothing with the same season last time; fit_line and explain with changes_at= use river Station B,
  where a treatment works opened on 2025-04-01 (the culture flask had no event).
- Fixed printouts: nums.find_autocorrelation said "The numbers is most like itself" (now "The numbers are most
  like themselves"); an ARIMA order with no plain part said "nothing" (now "no differences, past values or past
  errors"); a KPSS or Zivot-Andrews p-value past the end of its table said "p below 1e-05" (now "p below
  0.00001"); forecast checks said the leftover errors "look like noise" (now "show no clear pattern").
- Fixed printouts (chapter 18 checks): the Ljung-Box sentence of forecast names its degrees of freedom and how many
  were taken off for the fitted values (ets takes off all 16, HoltWinters none, as forecast::checkresiduals), so two
  methods' p-values are no longer read as if on one footing; MASE "below 1 means better than the last value" now
  says it means smaller errors than the simple forecast's one-step errors within the fitted readings, not its errors
  on the held-back readings; the Diebold-Mariano sentence says the held-back errors come from one forecast, 1 to 12
  steps ahead, so its p-value is too small (it said "one step ahead"); a seasonal ARIMA order names every row back it
  uses ("2 past values, 12 and 24 rows back"); auto.arima's sentences say it chooses the differences by a test and
  only the other orders by AICc; the Leybourne-McCabe Method line says statsmodels chooses its rows back from the
  partial autocorrelations (it said "by AIC"), and both it and Zivot-Andrews read statsmodels' own simulated tables;
  the Engle-Granger Method line names MacKinnon (1994) for the p-value (it said 2010); explain(rows_back="automatic")
  says when AIC chose the largest order it searched; a window_shape= with zero-weight ends (hann) says that only the
  middle rows count; a table-end p-value below 0.0000005 no longer reads "p below 0"; the autocovariance sentence of
  nums.find_autocorrelation says "themselves"; the interrupted time series notes cite Lopez Bernal et al. 2017.
- "Why simplydata chose this" for table.forecast no longer says simplydata offers neither AICc choice nor damped
  trends (trend="automatic" and season="automatic" give both through R ets) and lists order="automatic"; the
  statistics book starts each of these lines with a capital letter. 5 new references (MacKinnon 1994, Said and
  Dickey 1984, Murray 1994, Li and Racine 2004, Tukey 1977).
- References cited by the chapter now give issue numbers and full page ranges; 4 new references (Shumway and
  Stoffer 2017, Lomb 1976, Scargle 1982, Chatfield 1993).

### Added: the statistics book, chapter 14: Resampling, many tests at once, and equivalence (2026-12-16)

- `docs/stats_book/ch14_resampling_and_many_tests.py`: 11 entries (adjusted p-values: Bonferroni, Holm, Hochberg,
  Hommel, Benjamini-Hochberg and Benjamini-Yekutieli; Storey's q-values, the local false discovery rate and the
  two-stage method; combining p-values by Fisher's and Stouffer's methods; percentile and BCa bootstrap intervals and
  the bootstrap of a model; shuffling tests for matched rows and for a correlation; Monte Carlo p-values of a shape
  and of a cross table; two one-sided tests of averages; Wellek's test for three groups or more and for spreads;
  equivalence of a percent; non-inferiority of risks; average bioequivalence of a 2 x 2 crossover), with the
  chapter's opening, 25 glossary terms and a "Further explanation" box for each entry. The jackknife (H06) stays a
  missing part, said plainly in the text.
- 10 new "same underneath" entries: add_adjusted_p_value_column (statsmodels multipletests, six methods),
  find_interval_of(test_method="percentile bootstrap") (SciPy bootstrap), compare_before_and_after and
  find_correlation_between with p_value_by="shuffling" (SciPy permutation_test), compare_averages_of and
  compare_before_and_after with same_within= (statsmodels ttost_ind, ttost_paired), compare_risks(same_within=,
  not_higher=) (statsmodels test_proportions_2indep), combine_studies(p_values=, test_method="stouffer") (SciPy
  combine_pvalues), a lognormal Monte Carlo test of a blood test and a Monte Carlo cross table with small expected
  counts (SciPy). Examples that suit their method: explain(interval_by="bootstrap") uses the 614 rows of
  job_training instead of 18 marks; combine_studies(p_values=) combines six separate trials instead of genes of one
  experiment; the equivalence entries of compare_averages_of, compare_spreads_of and compare_percent_to use the
  clinic's patients instead of pupils clustered in schools. Six new entries in "How simplydata chooses methods"
  (1075 in all), the Benjamini-Yekutieli, Hochberg and Hommel methods named in the entry of
  add_adjusted_p_value_column, and eight new references; issue numbers and editions added to twelve references.
- Reliability study (`validation/cases_resampling.py`): a case on real data for each of the ten new underneath
  entries (Hedenfalk's gene p-values, birthwt, Student's sleep data, mtcars), each compared with statsmodels or SciPy
  called directly, and with R where R gives the same number without random draws (p.adjust, t.test, the 1,024 sign
  swaps of the sleep data); 1785 cases in all.

### Fixed: printouts read in chapter 14 (review, 2026-12-16)

- Below p = 0.0001 the p-value sentence says "fewer than 1 in 10,000 studies", as the p-value is shown (p < 0.0001);
  it said "fewer than 1 in 1000". "fewer than 1 in 1000" stays for 0.0001 to 0.001. The readings of chapters 5, 7 and
  9 that quoted the old line say the same now.
- add_adjusted_p_value_column: a false discovery rate is a ceiling, so Benjamini-Hochberg, Benjamini-Yekutieli and
  the two-stage method now say "at most 5 % of the findings below 0.05 are expected to be false alarms, on average"
  (it said "about 5 %", far off for Benjamini-Yekutieli with many tests); Hochberg's and Hommel's methods say they
  hold "when the tests are independent or linked in the same direction"; a Storey q-value line says "on average".
- Non-inferiority tests (compare_averages_of, compare_risks, compare_rates with not_lower= or not_higher=) say
  "one-sided, which must be chosen before seeing the data" instead of "as you asked before seeing the data", which
  simplydata cannot know.

### Added: the statistics book, chapter 13: Agreement, reliability and diagnostic accuracy (2026-12-16)

- `docs/stats_book/ch13_agreement_and_diagnosis.py`: 10 entries (Cohen's, weighted and Fleiss' kappa and
  Krippendorff's alpha, with the prevalence paradox; the intraclass correlation and its forms; Bland-Altman limits of
  agreement with Lin's concordance correlation; the Bland-Altman plot; Cronbach's alpha; sensitivity, specificity and
  predictive values with exact intervals; likelihood ratios and the diagnostic odds ratio from four counts; the ROC
  curve, the AUC and Youden's cut-off; the drawn ROC curve; DeLong's test of two AUCs), with the chapter's opening,
  34 glossary terms and a "Further explanation" box for each entry. The measurement error of one reading and the
  smallest detectable change (Q10), item response theory (Q13), precision-recall curves (R06), decision curves (R08)
  and McDonald's omega (Q09) stay in the appendix "Not in simplydata yet"; so do the Brier score and calibration plot
  of a column of predicted chances made outside simplydata's models (R07 is now "partly": those of a yes-or-no model
  are in chapter 9).
- References: Altman & Bland 1994 (predictive values), Deeks & Altman 2004 (likelihood ratios), Glas et al. 2003
  (the diagnostic odds ratio) and Hanley & McNeil 1982 (the meaning of the AUC) added, and cited in the basis of
  `sdata.compare_to_truth` and of `table.compare_to_truth` on a column of numbers; issue numbers and full page
  ranges added to the agreement and diagnostic references (Lin 1989, DeLong et al. 1988 and Carkeet 2015 had only
  their first page or none), and BMJ's volume to Bossuyt et al. 2015. Review round: Bland & Altman 1995 (why the
  difference is plotted against the average) and Feldt, Woodruff & Salih 1987 (the interval of alpha psych works out)
  added, in the basis of `chart.draw_difference_dots` and `table.find_reliability_of`.

### Fixed (found by the chapter 13 review)

- The predictive values "where N % have it" (`sdata.compare_to_truth(sensitivity=, specificity=, prevalence=)` and
  `prevalence=` on `compare_to_truth`) were printed as shares of the counts of 1000 rounded to whole people, so the
  words disagreed with the table given back: 15.3 % for a true 15.4 % (sensitivity 90, specificity 95, 1 %), 9.09 %
  for 8.26 % (90, 99, 0.1 %), and at 0.04 % "0 have it ... 0 (0 %) really have it" for a true 3.48 %. The percents
  now come from Bayes' rule, as the table does, and a rare condition is counted out of 10,000 people or more, so at
  least one person has it.
- Krippendorff's alpha (`find_agreement_between(..., test_method="krippendorff")`) left out every row with an empty
  cell before calling R icr::krippalpha(), which uses every value that can be paired. Krippendorff's own example with
  gaps gave 0.653 instead of the published 0.743. Rows with an empty cell are now kept for Krippendorff's alpha (the
  printout says how many); kappa, the ICC and Lin's concordance still use complete rows.

### Added: the statistics book, chapter 12: Repeated measures and mixed models (2026-12-16)

- `docs/stats_book/ch12_repeated_measures.py`: 14 entries (a mixed model with a random intercept, the ICC and the
  marginal and conditional R squared; repeated-measures and mixed ANOVA with Mauchly's test and the
  Greenhouse-Geisser correction; the Friedman, Quade and Page tests with Kendall's W; Cochran's Q test; group-level
  predictions; random slopes; nested and crossed groups; Satterthwaite degrees of freedom and likelihood-ratio tests
  of mixed models; logistic and Poisson mixed models; GEE and its working correlations; ordinal GEE; crossover trials;
  nested ANOVA), with the chapter's opening, 43 glossary terms and a "Further explanation" box for each entry. The
  Huynh-Feldt correction (N05) and Kenward-Roger degrees of freedom in explain() (M06) are now listed as missing
  parts, next to negative binomial and zero-inflated mixed models (M09), nonlinear mixed models (M14) and QIF (SM03).
- 13 new "same underneath" entries (1567 in all): explain() with grouped_by=, own_slope_for=, grouped_by= a list,
  p_value_by="satterthwaite", the yes/no and count outcomes with grouped_by= (R lme4, lmerTest, performance) and
  effects= (statsmodels GEE); compare_models(grouped_by=) (R anova()); compare_matched_columns with the Quade test
  (R stats), Page's test (SciPy) and yes/no columns (statsmodels Cochran's Q); compare_averages_of(matched_by=) (R
  afex), each with a case on real data in the reliability study (validation/cases_repeated_measures.py: sleepstudy,
  Oats, ohio, grouseticks and the rounding first base times, against R lme4, lmerTest, afex, geepack and stats,
  statsmodels and SciPy) and, where it makes a choice, an entry in "How simplydata chooses methods". The R
  mixed-models chapter of "Understanding N Packages" now teaches these options by their own steps.
- Fixed: explain(grouped_by=) fitted in R lme4 read lme4's "boundary (singular) fit" message as a failure to
  converge, so a singular fit (own_slope_for= on "school", the count model of days absent) also printed "the fit
  did not settle fully", and for linear models the note named statsmodels. A singular fit now gets only its own note,
  and a real convergence note names R lme4.
- Fixed: explain(outcome="ordered groups", grouped_by=, effects="for the whole population") dropped statsmodels'
  warning that the working covariance had to be projected. On "course_feedback" the odds ratios came out far from
  those with within_groups="independent" (0.0869 against 0.765) with no note. The printout now says so.
- Fixed: explain(grouped_by=["school", "class"]) stopped short of the REML optimum (hours 2.778933 against R lme4's
  2.779100). A finer BFGS step now reaches lme4's answer. Its own warnings no longer count when its answer is not
  kept, so a fit that settled is no longer called unsettled.
- Fixed (review of the chapter): the R lme4 check left out every message with "singular" in it, so it also hid lme4's
  real failure "Hessian is numerically singular"; only lme4's own "boundary (singular) fit" is now left out.
  explain(effects="for the whole population") now says when statsmodels GEE had to project a working covariance (as
  ordinal GEE does). A singular fit's note now says the data cannot tell the groups apart, not that they "differ no
  more than chance", and the AIC of a REML fit is said to compare only models with the same rows and the same
  columns.
- Chapter 12 review: examples that suit their method. crossed_with= on lme4's VerbAgg (people and questions),
  p_value_by="satterthwaite" on ChickWeight (a diet per chick), effects= on passing, and the working correlations,
  with a new entry for within_groups="in time order" (R geepack, AR-1), on the clinic's pain scores in time order.
  The Oats validation case uses tight lme4 tolerances (1e-6), and two tolerances go from 1e-5 to 1e-6.
- References: Laird & Ware 1982, Nakagawa & Schielzeth 2013, Robinson 1991, Breslow & Clayton 1993, Zeger, Liang &
  Albert 1988, Olejnik & Algina 2003, Quade 1979, Page 1963, Kendall & Babington Smith 1939, Senn 2002, Pepe &
  Anderson 1994, Schielzeth & Forstmeier 2009, Belenky et al. 2003 and Sokal & Rohlf 1995 added;
  issue numbers and full page ranges added to 19 references of the chapter.

### Added: the statistics book, chapter 10: Other outcomes: yes or no, counts, shares and ordered groups (2026-12-15)

- `docs/stats_book/ch10_other_outcomes.py`: 17 entries (logistic regression with the checks for few events and
  separation; risk ratios by modified Poisson and log-binomial models; the probit, complementary log-log, cauchit and
  log-log links; conditional logistic regression for matched case-control sets; yes counts out of tries, binomial and
  quasi-binomial; Poisson regression with person-time and log-linear models; quasi-Poisson and negative binomial
  models; generalised Poisson, also with extra zeros; zero-inflated and hurdle models; zero-truncated models;
  conditional Poisson regression; beta regression; multinomial logistic regression; the proportional-odds model;
  gamma, inverse Gaussian and Tweedie models), with the chapter's opening, 45 glossary terms and a "Further
  explanation" box for each entry. Firth's penalised logistic regression (K17) stays in the appendix "Not in
  simplydata yet"; the entry on separation says so.
- The same underneath: eight new entries for the outcome= values of `explain()` that had none (yes or no, counts,
  counts (overdispersed), counts that vary a lot, ordered groups, groups, positive numbers, shares), each run next
  to statsmodels or R betareg. The entry of outcome="yes or no (overdispersed)" now uses the practice table
  "toxicity" (dead seedlings out of seedlings, first the binomial model and its note) instead of a table made with
  pandas, and the entry of matched_by= types its small table with `sdata.table`, so the simplydata side of both uses
  only simplydata words.
- Fixed: `explain(outcome="counts")` counted rows for its note on too few rows per effect. A Poisson model's
  information grows with the counts, not the rows: deaths in 24 cells of age band and county (about 2,700 deaths)
  got "only 24 rows for 8 effects ... the results are unstable", although every interval is narrow. The note now
  counts the events (the counts added up) for a Poisson model, as it counts the rarer answer for yes or no.
- Fixed: `explain(outcome="counts with any spread")` (and with many zeros) said "the counts vary more than Poisson
  allows" from the sign of alpha alone, also for alpha 0.00445 (days absent from hours, as good as Poisson). Alpha
  now comes with its 95 % interval, and the printout says more or less spread only when the interval leaves 0 out.
- The notes on too few events say "for 1 effect", not "for 1 effects".
- The reliability study gains eight cases on real data for these outcome= values, each compared with R (glm, MASS glm.nb
  and polr, nnet multinom, betareg) and, where it has the model, statsmodels: low birth weight (birthwt), warp breaks
  (Poisson, quasi-Poisson, negative binomial), koch's ordered states, the iris species, Box and Cox's poisons (gamma) and
  Engel's food shares (beta). The R book's chapter on counts with many zeros and shares now teaches outcome="shares" as
  an option entry.
- References cited by chapter 10 now give the issue and the full page range (Lambert 1992, Hausman et al. 1984 and
  others), checked in Crossref; three new references (Heinze & Schemper 2002, Cribari-Neto & Zeileis 2010,
  Smithson & Verkuilen 2006).
- Chapter 10 also teaches the two options that chapter 8 moved to it: robust_errors= with link="cauchit" and
  spread_power= (NB1).
- Chapter 10 review round: the alpha of outcome="counts with any spread" now takes its interval from interval=
  (it was always 95 %) and gives no interval or verdict when its standard error cannot be worked out (it would have
  printed "nan"); show="risk ratios" and test_method="log-binomial" count the rarer answer for the note on too few
  rows, as outcome="yes or no" does (200 rows with 5 yes got no note); robust_errors= with link="cauchit" says that R
  sandwich, on the expected information, gives slightly different errors; and the quasi-Poisson, quasi-binomial and
  gamma tests of a whole column say they are R drop1()'s F test, with the dispersion as deviance / df. The example of
  outcome="shares" is now a true measured share (forest cover in the practice table "growth"), and the example of
  link="cauchit" also fits the logistic model for its AIC. Four new references (Koenker & Yoon 2009, Consul & Famoye
  1992, Armstrong et al. 2014, Kosmidis & Zeileis 2026); Hosmer et al. 2013, Venables & Ripley 2002 and McCullagh &
  Nelder 1989 now give publisher, place and edition.

### Added: the statistics book, chapter 11: Survival (2026-12-16)

- `docs/stats_book/ch11_survival.py`: 14 entries (time and event columns from dates, with person-time; Kaplan-Meier
  curves with the median survival time; drawn curves with bands and the number at risk; survival at chosen times and
  the actuarial life table; the log-rank test; the stratified log-rank test; the Cox model with Efron's ties, the
  proportional-hazards check and Harrell's C; the stratified Cox model; adjusted curves by direct adjustment; the
  restricted mean survival time; delayed entry with age as the clock; accelerated failure time models; cumulative
  incidence with Gray's test; cause-specific and Fine-Gray models), with the chapter's opening, 40 glossary terms and
  a "Further explanation" box for each entry. Nelson-Aalen curves (P17), frailty and clustered survival (P18) and
  interval-censored times (P19) stay in the appendix "Not in simplydata yet".
- The manual's example of `draw_survival_curves` adds `with_at_risk_table=True`, as reporting guides ask (Morris et
  al. 2019). The "same underneath" examples of `followed_from=` on `find_survival_over_time` and `explain_survival`
  now use age as the clock (entry at the age of joining), instead of a start made from each patient's own time.
- Fixed: `find_survival_over_time(allowing_for=, at_time_points=)` read the adjusted median from the curve at the
  asked times only. In the manual's own example (trial, adjusted for age, at 365 days) both medians came out "not
  reached", and at 365 and 730 days both came out 730. The median now comes from the whole adjusted curve, as R
  adjustedCurves::adjusted_surv_quantile() gives it: 729 days with the new medicine and 600 with usual care.
- Fixed: `draw_survival_curves` and `draw_risk_curves` took value= (a value of the event column) for a column when
  the table had a column of that name. `draw_risk_curves(..., value="first_esbl")` on "admissions" said "278 rows with
  empty "first_esbl" were left out of this chart", though no row was left out.
- Fixed: `draw_survival_curves` left out the rows with an empty `followed_from=` or `allowing_for=` column without
  the "left out of this chart" note that an empty time or event gets. It now says, for example, "Note: 5 rows with
  empty "entry" were left out of this chart."
- References: Austin & Fine 2017 (reporting Fine-Gray models) added; issue numbers, full page ranges (Peto & Peto
  1972), the article number of Royston & Parmar 2013 and the publishers of three books added to the survival
  references.

### Added: the statistics book, chapter 8: Multiple regression, ANOVA tables and multiple imputation (2026-12-15)

- `docs/stats_book/ch08_regression.py`: 18 entries (multiple regression with group columns, standardised effects,
  interactions with interaction lines and simple effects, type 2 and type 3 ANOVA tables, model averages and
  ANCOVA, each group against the first, predictions with confidence and prediction intervals, weighted least
  squares, robust and cluster-robust errors, Newey-West errors, generalised least squares, robust regression,
  quantile regression, generalised additive models, natural splines, the multivariate linear model, the
  Oaxaca-Blinder decomposition and multiple imputation), with the chapter's opening, 35 glossary terms and a
  "Further explanation" box for each entry.
- New tested examples, only where none existed: six "same underneath" entries (explain with using= of several
  columns, table_of_tests=, robust_errors= and empty_cells="multiple imputation", and add_predicted_column with
  for_new_rows=, in `src/simplydata/_underneath/models.py`; find_model_averages_of itself in
  `src/simplydata/_underneath/checking.py`), each run next to statsmodels or R (1539 -> 1545 entries), with the
  basis of the two new option entries (1051 -> 1053 defaults), and seven reliability cases on mtcars, warpbreaks,
  sleepstudy and airquality against statsmodels and R (lm, car::Anova type 2 and 3 with effectsize,
  car::Anova(white.adjust = "hc3"), sandwich::vcovCL, mice, emmeans, predict(interval = "prediction");
  1739 -> 1746 cases).
  The R book's step for empty_cells="multiple imputation" now has the option's key, so the R chapter teaches it.
- Fixed: explain() with an interaction now says that the effect printed for a column inside it holds only where
  the other columns of the interaction are at their first group or 0, not over all the rows, and points to
  find_model_averages_of() (tests/test_ch8_review_fixes.py, which fails on the old code). After review, also
  fixed (each with a test in the same file that fails on the old code): the weights line says that a row with
  weight 2 counts like the average of 2 rows (half the variance, not half the spread); robust_errors= with one
  or two cluster columns now gives statsmodels' t-tests and F tests with the number of groups - 1 degrees of
  freedom (use_t=True, as Cameron and Miller 2015 advise), and the R validation cases use coeftest(df = G - 1);
  "in time order" says when rows left out for empty cells leave gaps; the panel Newey-West form says it rests on
  long runs within each group, not on many groups; the "S" and "MM" robust fits no longer say R gives no R
  squared (robustbase::lmrob() does); slopes of a number column within groups are no longer called an
  interaction; two-way terms inside a three-way model get the interaction note; multiple imputation no longer
  depends on how NumPy orders tied predictions (stable sorts in predictive mean matching; the same seed gives the
  same numbers on one computer, and the third digit can still differ a little between computers, from tiny
  floating-point differences in the fits); the missing-at-random wording in the basis is corrected, and the
  airquality case also checks pooled standard errors and degrees of freedom against mice. The basis of explain,
  weights=, robust_errors=, table_of_tests=, empty_cells=, curve_for= and add_predicted_column cites eight new
  sources (each DOI looked up in Crossref).
- Options moved to the chapters that teach them: robust_errors= with link="cauchit" and spread_power= to
  chapter 10, effects= to chapter 12, changes_at= to chapter 18, and find_correlation_between with
  empty_cells="multiple imputation" to chapter 8. No word, option, option value or result column was created or
  renamed.

### Added: the statistics book, chapter 9: Checking, comparing and choosing models (2026-12-15)

- `docs/stats_book/ch09_checking_models.py`: 13 entries (residual pictures with calibration for yes or no; the
  check as numbers: Breusch-Pagan, White and variance inflation factors; RESET, Harvey-Collier and Rainbow tests;
  tests of time order; leverage, studentised residuals and Cook's distance; nested models by F and
  likelihood-ratio tests; the generalised score test of GEE; the J and Cox tests; R squared, adjusted R squared,
  AIC and BIC; AIC tables with AICc and Akaike weights; profile-likelihood intervals and likelihood-ratio p-values;
  10-fold cross-validation; the lasso and the elastic net), with the chapter's opening, 38 glossary terms and a
  "Further explanation" box for each entry.
- `docs/stats_book/checklist.csv`: ten topics that the parent packages' guides teach and simplydata lacks join the
  appendix "Not in simplydata yet" (O20-O29: added-variable and component-plus-residual plots, tests of linear
  hypotheses, best subsets, model averaging, BIC tables, leave-one-out and repeated cross-validation, bootstrap
  validation, the Vuong test, grid search and learning curves, and influence per coefficient: DFBETAS, DFFITS and the
  covariance ratio, which no word gives yet), so influence (O04) lists only Cook's distance, leverage and
  studentised residuals; the R squared of mixed models (O12) moves to chapter 12, overdispersion and separation (O16) to
  chapter 10 and predicted values (O18) to chapter 8, where the methods are taught.
- Fixed: `check_model_of()` without sorted_by= ran the Goldfeld-Quandt, Harvey-Collier and Rainbow tests on the rows
  in table order (statsmodels' setting) and flagged "does a straight line fit?" with no word about the order. In the
  manual's own example ("school", sorted by school) the Harvey-Collier test gives p = 0.007, but 0.60 with the rows
  sorted by hours, and the RESET test 0.73. A flag of one of these three now comes with a note that it reads the rows
  in table order and which tests do not; the numbers are unchanged. On a table sorted by group the note also says a
  flag can mean the rows of a group are alike, and points to grouped_by= (or robust_errors=): in "school" pupils of
  one school are alike, so the plain model's p-values cannot be trusted there.
- Fixed: the Harvey-Collier test of `check_model_of()` was statsmodels 0.15 `linear_harvey_collier()`, which takes
  its t-test from index 3 of the recursive residuals whatever the number of model values, so it was wrong unless
  the model had exactly 3 values (marks from hours on 161 rows: t = 2.72, p = 0.007, against Harvey & Collier and R
  lmtest::harvtest() 2.55, p = 0.012). It is now R harvtest() itself, and without R statsmodels'
  recursive_olsresiduals() from row k on with a one-sample t-test (the same test); the method line names which.
- Fixed: `check_model_of(outcome="yes or no")` stopped with "R stopped with: ... 'breaks' are not unique" when many
  rows share one predicted chance (a model of group columns only, such as passed from breakfast): R
  performance::performance_hosmer() cannot cut such chances into 10 groups. The check now draws its pictures,
  gives the Brier score and says the Hosmer-Lemeshow test cannot be worked out here.
- `compare_models()` with a list of models names `AICcmodavg::aictab(..., second.ord = FALSE)` when it uses plain
  AIC.
- The Hosmer-Lemeshow validation case is now checked against a hand computation in R (as
  ResourceSelection::hoslem.test() does it), not against performance_hosmer(), which simplydata calls.
- Fixed: `check_model_of(outcome="yes or no")` and the count outcomes read picture 2 (normal Q-Q) as "dots on the
  line mean the residuals follow a bell curve". For yes or no the residuals need not follow one, and the printout
  now says so; for counts it says that with large counts they come close to one, so the picture still helps.
- The help example of `check_model_of` also checks a yes-or-no model (calibration, Brier score, Hosmer-Lemeshow).
- `src/simplydata/_method_basis.py`: ten new references (Durbin & Watson 1950, Ramsey 1969, Schwarz 1978, Wilks
  1938, Fox & Monette 1992, Brier 1950, Zou & Hastie 2005, Hoerl & Kennard 1970, Babyak 2004, Hoaglin & Welsch
  1978), each checked in Crossref and cited by the BASIS entry it supports; in the fix round Godfrey 1988, McFadden
  1974, Bollen & Jackman 1990 (the usual source of the 4/n rule for Cook's distance) and R lmtest harvtest. No word, option, option value or result
  column was created or renamed.

### Added: the statistics book, chapter 7: Correlation, lines and curves (2026-12-15)

- `docs/stats_book/ch07_correlation_and_lines.py`: 19 entries (Pearson's correlation with its interval; Spearman's
  and Kendall's rank correlations; Somers' d and Goodman and Kruskal's gamma; the correlation table; the covariance
  and the robust covariance; the partial correlation; comparing two correlations; Chatterjee's xi, the multiscale
  graph correlation, the weighted Kendall's tau and the normal-scores correlation; the least-squares line; the
  standardised major axis, Deming and Passing-Bablok lines; the Theil-Sen line; a line with bends; the polynomial
  curve; isotonic regression; nonlinear least squares with draw_curve; self-starting curves; the dose-response curve
  and the ED50; LOWESS, LOESS and the smoothing spline; the Box-Cox and Yeo-Johnson powers), with the chapter's
  opening, 36 glossary terms and a "Further explanation" box for each entry.
- New tested examples, only where none existed: 9 "same underneath" entries in `src/simplydata/_underneath/lines.py`
  (find_correlation_between with its default, test_method="spearman", "kendall", "somers" and "gamma" and with three
  columns; fit_curve with its default; draw_smooth_line with its default and test_method="spline"), each run next
  to SciPy, pandas, statsmodels or R, and 8 reliability cases on the mtcars data against SciPy, pandas, statsmodels
  and R. No word, option, option value or result column was created or renamed.
- `src/simplydata/_method_basis.py`: eight new references, each checked in Crossref (Pearson 1896, Spearman 1904,
  Kendall 1938, Somers 1962, Goodman & Kruskal 1954, Anscombe 1973, Craven & Wahba 1978, Kim 2015), cited in 6 new
  BASIS entries and in the find_correlation_between, fit_line and partial-correlation entries (1051 -> 1057
  defaults).
- The plan: find_best_power_of (checklist J15) moves to chapter 7, its home; three options move to the chapters of
  their topics: changes_at= to chapter 18 (time series), the correlation of two lists of columns to chapter 17 and
  the correlation with multiple imputation to chapter 8.

### Added: the statistics book, chapter 6: Counts and tables, risks and rates (2026-12-14)

- `docs/stats_book/ch06_counts_risks_rates.py`: 16 entries (the chi-square test of independence with Cramér's V,
  the same test from a paper's counts, Fisher's exact test, Barnard's and Boschloo's tests, the G-test and the
  p-value from random tables, standardised residuals, the Cochran-Armitage test for trend, pairs of percents with
  Holm's adjustment, the risk difference, risk ratio, odds ratio and number needed to treat, the same from counts,
  the Mantel-Haenszel method with the Breslow-Day test, attributable fractions, rates with exact intervals and the
  rate ratio, rates from counts and the E-test, direct and indirect standardisation, and Sison and Glaz's
  simultaneous intervals), with the chapter's opening, 36 glossary terms and a "Further explanation" box for each
  entry.
- New tested examples, only where none existed: ten "same underneath" entries in
  `src/simplydata/_underneath/full_stats.py` (compare_counts_of itself and with test_method="fisher", "barnard",
  "boschloo", "g" and "trend", p_value_by="shuffling" and show="cells"; compare_risks with allowing_for=;
  count_each with interval=), each run next to SciPy, statsmodels or R, with their BASIS entries
  (1529 -> 1539 entries, 1043 -> 1051 defaults), and ten reliability cases on Fleiss's smokers, mtcars, birthwt
  and Quetelet's chest sizes against SciPy, statsmodels and R (1729 -> 1739 cases; the chi-square and trend
  tests also against the numbers printed in R's help). No word, option, option value or result column was created or
  renamed.
- `src/simplydata/_method_basis.py`: fourteen new references (Fisher 1922, Fisher 1935, Agresti 1992, Barnard
  1945, Boschloo 1970, Lydersen et al. 2009, Woolf 1957, Hope 1968, Patefield 1981, Haberman 1973, Armitage 1955
  and Cramér 1946, each checked in Crossref; Breslow & Day 1980 and 1987, IARC Scientific Publications 32 and 82,
  books with no DOI, at IARC's pages); twenty-one references the chapter cites now give their issue and full page range.
- The checklist: the chi-square goodness-of-fit test (D04) and the exact binomial test (D05) move to chapter 3,
  Bowker's symmetry test (D10) to chapter 4, Cochran's Q (D09) to chapter 12 and person-time from dates (S06) to
  chapter 11, where their words are taught; count_each with interval= and compare_each_pair_of with
  based_on="percents" move to chapter 6.
- Fixed in the review of the chapter (PR #145), each with a regression test that fails on the old code:
  `compare_risks(show="attributable fractions")` no longer prints or gives an interval for the population
  attributable fraction: epiR's interval pairs the ends of two separate exact intervals (7.60 % to 33.9 % for the
  clinic's wards, leaving out 0 while p = 0.142), which is not a valid 95 % interval; the estimate is still epiR's,
  and a sentence says why the interval is left out. `compare_risks(allowing_for=)` with a Breslow-Day p-value of
  0.05 or more no longer says "the odds ratio is about the same in every" group: it says there is no clear sign
  that it differs, that this does not show it is the same, and gives each group's odds ratio (statsmodels
  Table2x2). `compare_counts_of(test_method="barnard")` and `"boschloo"` no longer print the note that the
  chi-square p-value may be off. The note of `sdata.compare_risks` and `sdata.compare_rates` (and their help) no
  longer says that R prop.test() puts the first group on top of a ratio: it gives no ratio, but the first group
  minus the second. The reliability case of count_each with interval= now also checks R
  DescTools::MultinomCI(method = "sisonglaz"). No word, option, option value or result column was created or
  renamed.
### Added: the statistics book, chapter 5: Several groups (2026-12-14)

- `docs/stats_book/ch05_several_groups.py`: 15 entries (Welch's and the classic one-way ANOVA with omega-squared,
  the Alexander-Govern test, the Kruskal-Wallis test with epsilon-squared and Mood's median test, the
  Jonckheere-Terpstra trend test, MANOVA; for the pairs: Welch's t-tests with Holm's method, Tukey's and the
  Games-Howell tests, Scheffé's test and Fisher's LSD, Dunn's test, Dunnett's test against a control, group letters,
  and Nemenyi's and Conover's tests for matched groups; for spreads: Levene's (Brown-Forsythe) and O'Brien's tests,
  Bartlett's and the Fligner-Killeen tests, and the F, Ansari-Bradley and Mood tests of two spreads), with the
  chapter's opening, 35 glossary terms and a "Further explanation" box for each entry.
- New tested examples, only where none existed: 18 "same underneath" entries in
  `src/simplydata/_underneath/full_stats.py` (compare_averages_of with test_method="anova", "alexander-govern",
  "median" and "jonckheere" and based_on= with 3 groups; compare_each_pair_of with its default, "tukey",
  "games-howell", "scheffe", "lsd", "dunn", against= and show="letters"; compare_spreads_of with "bartlett",
  "fligner", "f", "ansari" and "mood"), each run next to SciPy, statsmodels or R, and 18 reliability cases on the
  warpbreaks and iris data against SciPy, statsmodels and R (1711 -> 1729 cases). With tied values R's
  ansari.test() gives a different p-value from SciPy's ansari, which simplydata uses (SciPy keeps the untied average
  of the statistic); the case says so and is checked against SciPy only. No word, option, option value or result
  column was created or renamed.
- `src/simplydata/_method_basis.py`: twelve new references, each checked in Crossref (Alexander & Govern 1994,
  Freidlin & Gastwirth 2000, Jonckheere 1954, Hayter 1984 and 1986, Scheffé 1953, Piepho 2004, Bartlett 1937,
  Fligner & Killeen 1976, Box 1953, Ansari & Bradley 1960, Mood 1954), cited in 16 new BASIS entries (1027 -> 1043
  defaults). Seventeen references the chapter cites now give their issue and full page range.
- The plan: the five compare_averages_of options for three groups or more move to chapter 5, each pair of percents
  to chapter 6 and the tests of a whole covariance matrix to chapter 17; eta-squared and partial eta-squared (F06)
  move to chapter 8, where the ANOVA tables print them.

### Added: the statistics book, chapter 4: One and two groups (2026-12-14)

- `docs/stats_book/ch04_two_groups.py`: 11 entries (Welch's and Student's t-tests with Hedges' g, the one-sided
  test, the shuffling p-value, Mann-Whitney with the Hodges-Lehmann shift and the rank-biserial correlation, the
  Brunner-Munzel, Yuen and Baumgartner-Weiss-Schindler tests, Welch's t-test from summary numbers, the paired
  t-test with Cohen's d_z, the Wilcoxon signed-rank and sign tests, McNemar's test, the two-sample
  Kolmogorov-Smirnov, Cramér-von Mises and Epps-Singleton tests, and the k-sample Anderson-Darling and runs tests),
  with the chapter's opening, 37 glossary terms and a "Further explanation" box for each entry. The runs test entry
  warns that its p-value cannot be trusted with many tied values.
- New tested examples, only where none existed: nine "same underneath" entries in
  `src/simplydata/_underneath/full_stats.py` (compare_averages_of with test_method="student", sides=, p_value_by=,
  based_on=, "brunner-munzel" and "yuen"; compare_before_and_after with based_on=, test_method="sign" and yes/no
  columns), each run next to SciPy or statsmodels, and nine reliability cases on the sleep, iris and presidential
  approval data against SciPy, statsmodels and R (1702 -> 1711 cases; the new dataset
  `validation/data/presidential_approval.csv` is Agresti's 2 x 2 table). No word, option, option value or result
  column was created or renamed.
- `src/simplydata/_method_basis.py`: six new references, each checked in Crossref: Ruxton & Neuhäuser 2010,
  Brunner & Munzel 2000, Yuen 1974, Dixon & Mood 1946, Hollander, Wolfe & Chicken 2015 and Smirnov 1948, cited in
  the BASIS entries of compare_averages_of, compare_before_and_after and compare_shapes_of. Sixteen references the
  chapter cites now give their issue and full page range (or article number).
- The checklist: McNemar's test (D08) moves to chapter 4 and Cohen's w and h (F04) to chapter 3, where they are
  taught; MANOVA (compare_averages_of with a list of columns) moves to chapter 5.

### Added: the statistics book, chapter 3: Samples, confidence intervals and the idea of a test (2026-12-13)

- `docs/stats_book/ch03_samples_and_tests.py`: 10 entries (the wobble of an average and its t interval, bootstrap
  intervals of any summary, the one-sample t-test and z-test, Hotelling's T-squared test of several averages, the
  exact binomial test and the intervals of a percent, Shapiro-Wilk and the other tests of the bell shape, the
  skewness, kurtosis and Anderson-Darling tests, tests against a fitted family or a fixed distribution, the runs
  test, and the chi-square and G goodness-of-fit tests), with the chapter's opening, 34 glossary terms ("wobble" is
  paired once with "standard error") and, for each entry, a "further explanation" text for readers who start from
  zero (`FURTHER`, kept ready for the book's skippable box).
- New tested examples, only where none existed: six "same underneath" entries in
  `src/simplydata/_underneath/full_stats.py` (`find_summary_of(show=["standard error"])`,
  `find_interval_of(summary="standard deviation")`, `compare_average_to(test_method="z")`,
  `compare_percent_to(interval_by="wilson")`, `compare_shape_to(shape="lognormal")` and `compare_shape_to` with a
  distribution), each run next to SciPy (and R BSDA for the z-test) by tests/test_underneath.py, and six reliability
  cases on Michelson's data, mtcars and birthwt against SciPy and R (1696 -> 1702 cases; the Anderson-Darling
  statistic of the fitted lognormal against R goftest::ad.test(), so goftest joins the R packages CI installs, the
  full install (environment-full.yml) and
  the README's table of packages used only to check). No word, option, option value or result column was created
  or renamed.
- `src/simplydata/_method_basis.py`: six new references, each checked in Crossref: Pearson 1900, Anderson & Darling
  1954, Lilliefors 1967, D'Agostino & Pearson 1973, Jarque & Bera 1987 and Altman & Bland 2005, cited in the BASIS
  entries of compare_counts_to, compare_shape_to and find_summary_of (all but D'Agostino & Pearson 1973 also in the
  chapter's sources). Student 1908 and Cochran 1954 now give their issue and full page range.

### Added: the statistics book, boxes "Further explanation" (2026-12-13)

- Every entry of chapters 1 and 2 (37 entries) has a shaded box "Further explanation", right after "Your
  question". It explains the ideas the entry rests on from zero, for readers new to statistics: everyday words, an
  example first, no formulas (for example what a gamma distribution is, and what its shape and rate do). Readers
  who know the ideas skip it; the entry reads the same without it. "How to read this book" says so.
- `docs/stats_book/plan.py`: a new field `Entry.further` (one string per paragraph); `docs/make_stats_book.py`
  draws the box and prints its plain-English measure (about 9 to 10 words a sentence).
- `tests/test_stats_book.py`: every entry of a written chapter has its box, once, in the .tex, between the question
  and the idea; the boxes average 12 words a sentence or fewer (15 or fewer for each box), with no formulas or code.
  No word, option or result name changed.

### Added: the statistics book, chapter 2: Probability and distributions (2026-12-12)

- `docs/stats_book/ch02_probability.py`: 14 entries (chances and densities, percentiles, cut-offs and middle
  ranges, solving for a parameter, the properties of a distribution, random numbers, joint distributions, mixtures
  and hand-made distributions, changed values and order statistics, fitting by maximum likelihood, censored values
  and detection limits, comparing families by AIC, the Q-Q plot, kernel densities as numbers, and the Wasserstein
  and energy distances), with the chapter's opening and 33 glossary terms. Each entry's code is taken from a
  tested example; no new code, so no new validation case. No word or option changed.
- `src/simplydata/_method_basis.py`: eight new references, each checked in Crossref: Virtanen et al. 2020
  (SciPy), Harris et al. 2020 (NumPy), Metropolis & Ulam 1949, Forbes et al. 2010, Wishart 1928, McLachlan & Peel
  2000, David & Nagaraja 2003 and Ramdas et al. 2017, cited for the distribution words and in the chapter.
- The book says how far it is, on the title page and at the start of "How to read this book" ("Chapters 1–2 of 21
  are written. New chapters are added one at a time."), counted from `docs/stats_book/plan.py`; test:
  test_the_book_says_how_far_it_is_from_plan_py.
- Chapter 1, fixes from the web check: the weighted summaries entry says that simplydata's analytic weights are
  survey (sampling) weights, not Stata's analytic weights, and that the analytic default holds for the median and
  percentiles (find_standard_deviation_of reads weights as frequency weights unless told); frequency weights are
  explained in new words; the MAD rule gives Leys et al.'s 2.5 and says some use 3. No option renamed.
- Chapter 2, fixes from the web check: solving for a parameter uses SciPy's solving functions (not all closed
  form); the simulation example is one that needs simulation; the AIC is minus twice the log-likelihood plus 2 for
  each parameter; plainer wording in several entries; Delignette-Muller & Dutang 2015 gets its issue and pages.
- Chapter 2, fixes from the review: regression on order statistics cites Helsel & Cohn 1988 (the method, checked in
  Crossref) and Helsel 2005 (the book statsmodels and the printout name, ISBN checked in Open Library); Lee &
  Helsel 2005 is cited for R NADA. The AIC glossary line, the chi-square test, the tail warning for fitted chances,
  a plainer seed example, turn_into_table read in the fitting entry, and one more case in the progress-note test.

### Added: the statistics book, chapter 1: Describing data (2026-12-12)

- `docs/stats_book/ch01_describing_data.py`: 23 entries (counts and cross tables, the middle and the spread,
  percentiles and the nine quantile rules, summary tables and bins, robust and other averages, shape, weights,
  z-scores, outliers, answers on a scale, charts of one and two columns, error bars, and finding, removing and filling
  empty cells), with the chapter's opening and 42 glossary terms. Each entry's code is taken from a tested example.
- `src/simplydata/_underneath/full_stats.py`: 9 new tested examples, each next to SciPy or NumPy, for summaries that
  had none: `find_summary_of(show=)` with "geometric mean", "harmonic mean", "trimmed average", "winsorised
  average", "skewness", "kurtosis", "coefficient of variation" and "median absolute deviation", and
  `find_percentile_of(test_method=)`. No word or option changed.
- `validation/cases_underneath_full_stats.py`: 9 new validation cases, one for each new example, on the
  Michelson speed-of-light data (NIST), checked against SciPy or NumPy and base R.
- `src/simplydata/_method_basis.py`: two new references, Limpert et al. 2001 (the geometric mean with its
  multiplicative standard deviation) and Ferger 1931 (the harmonic mean), cited for `find_summary_of` and in the chapter.
- `docs/make_stats_book.py`: an entry's figures follow the order its code saves them, so they match the text
  (they came in file-name order); test: test_the_figures_of_an_entry_follow_the_order_of_its_code, failing before.
- Fixed in four references: McGill (was Mcgill), a repeated "for the analysis" in Wilk & Gnanadesikan 1968,
  and a double full stop in Schafer & Graham 2002 and Wilcox & Keselman 2003.
- `checklist.csv`: the one-way ANOVA was listed twice (C01 and N01); N01 is removed.

## 0.3.0 (2026-12-12)

### Removed: old word names (2026-12-11)

- The old word names (213 different names in 258 old -> new pairs: sdata 21, charts 74, tables 76, numbers 35,
  grids 25, distributions 14, systems 13) stopped working. They were renamed in the talking-syntax and reflex-names rounds, and
  this file promised that an old word keeps working for one release; that release is over.
- An old word name now stops with a MissingWordError that names the word to use, for example:
  `.chart() is now called .start_chart() (the old name stopped working in version 0.3.0).`
  `sdata.words()` and `sdata.numbers()` stop the same way when called.
- Renamed options still work for one release, with a one-line note the first time they are used.
- Fixed: `show_filter=True` printed the line to save the chart with the old name `.chart()`; it now prints
  `.draw_chart()`. Test: tests/test_filters.py (test_show_filter_shows_the_chart_and_the_line_that_saves_it).
- tests/test_old_names.py checks that every old name in every map stops with its new name, and that Python adds no
  "Did you mean" of its own to that message (it gave "...0.3.0).. Did you mean: 'compare_average_to'?" for 103 of the
  258, often naming another word); test_every_old_word_name_shows_no_python_guess_of_its_own, failing before the fix.

### Added: the statistics book, batch 0: its structure, tests and topic checklist (2026-12-12)

- `docs/stats_book/`: the plan of the book "Statistics with simplydata: what each method does, when to use it, and
  how to read the answer" (21 chapters in the order of a statistics course, each statistics word and option in one
  chapter), the `Entry` of one method, a glossary, and `checklist.csv`, the 403 topics of statistics with the
  chapter of each, re-checked against the code (346 that simplydata does, 13 of them in part; 57 not yet, each with
  a package that does it today). `docs/make_stats_book.py` builds the book with the runner of `docs/make_book.py`;
  the GitHub rebuild runs it. This first PDF holds the front of the book, the plan of the chapters and the appendix
  "Not in simplydata yet"; the chapters come one at a time. `tests/test_stats_book.py` checks that every word,
  option and topic has one place, and skips the tests of a chapter not written yet with that reason. The text and
  figures of the book are under CC BY 4.0 (`docs/stats_book/LICENSE`).

### Added: Colab first steps (2026-12-11)

- `docs/colab/first_steps.ipynb`: a 10 to 15 minute first look at simplydata that opens in Google Colab with one
  click (install, a practice table, keep rows, a summary, a chart and a test in plain words), with an "Open in
  Colab" link in the README. `tests/test_colab_first_steps.py` runs every cell but the install, and checks that it
  uses only current simplydata words.

### Added: the book "Understanding 99 Packages" (#127, 2026-12-11)

- `docs/book/understanding_packages.pdf`: a book that shows the 99 packages underneath simplydata through
  simplydata's own words: 11 Python packages (pandas, Polars, DuckDB, seaborn, matplotlib, NumPy, xarray, SciPy,
  statsmodels, patsy and SymPy) and 88 R packages. It has 22 chapters (one on simplydata's own words, ten on the
  Python packages and eleven on the R packages, grouped by field) and 116 small programs with 999 steps. Every word
  has one home program, and each step says in plain words what it does and which job of the package it is.
- `docs/make_book.py` writes the book and the programs from the code: the chapters and the words of each program
  are in `docs/book/plan.py`, the text of the steps in `docs/book/steps.py`. Each program is
  `programs/<package>/NN_name.py` with a notebook beside it; it uses only simplydata words and reads a practice
  table that comes with simplydata.
- `tests/test_book.py` checks on every test job that every word is in exactly one program and that each .py file
  and the code cells of each notebook are exactly what `docs/make_book.py` writes now (the R chapters where R is
  installed). The printed outputs are compared only on the job that matches the rebuild that writes them (Linux,
  with R, the rebuild's Python).

### Added: the full install, one conda command with R (2026-12-10)

- `environment-full.yml`: Python 3.12, simplydata with every extra, R, rpy2 and the R packages simplydata uses (the
  list CI installs) from conda-forge and bioconda, in one environment called `simplydata`:
  `conda env create -f https://raw.githubusercontent.com/bioforkgithub/simplydata/main/environment-full.yml`
  (mamba and micromamba too). The R packages conda does not have for every system come from one R line, run once,
  given in the file, in README.md and in the manual. README.md and the manual's install page show the light
  (`pip install simplydata`) and the full install side by side, with their sizes.
- `.github/workflows/full-install.yml`: every week (and by hand) it makes the full environment with micromamba on
  Linux, Windows and macOS, with simplydata from the repository, runs a table word, saves a chart, runs a word that
  needs R and checks that every R package loads, and measures the sizes. tests/test_full_install.py checks that every
  R package CI installs is in the full install and that README.md and the manual give the same R line.
- Fixed on Windows: with no R_HOME set, simplydata took the newest R under Program Files even when Python ran in a
  conda environment with its own R (the full install), so the R packages of that environment were "not ready". The R
  of the running environment (its Lib/R folder) now comes first. Test: tests/test_r_bridge.py
  (test_on_windows_the_r_of_this_conda_environment_comes_before_program_files), failing before the fix.

### Fixed: SymPy 1.15 (2026-12-10)

- Formulas with a division (`sdata.formula("(x + 1)/(x - 2)")` and every formula word after it) stopped with
  `NameError: name 'isinstance' is not defined` on SymPy 1.15 (tried with 1.15.0rc3): SymPy's reader now writes a
  division as a small piece of code that calls `isinstance`, and simplydata reads formula text with no Python built-ins.
  The reader now gets that one built-in and nothing else; text such as `isinstance(x, x)` is still refused (#117).
  SymPy 1.15 also prints some sums in another order (`1/(exp(-x) + 1)`); the answers are SymPy's own in both versions,
  and the tests now build the expected text with SymPy's printer (#118). simplydata keeps `sympy>=1.14,<2`: the 121
  tests that failed on 1.15.0rc3 in the weekly upcoming-versions run (issue #92) pass on 1.15.0rc3 and on 1.14.0.

### Fixed: a netCDF block kept on disk with empty_values= (2026-12-08)

- A netCDF block kept on its file with `empty_values=` said the file's whole-number kind (for example int16) before it was read
  and the decimal kind xarray `where` gives (float32 for int16, float64 for int32) after; `find_kind_of_numbers()` and
  `find_memory_used()` now say xarray's kind before reading too, the same as the block read at once. Test:
  tests/test_numbers_batch2_files.py (test_netcdf_kept_on_disk_with_empty_values_...), failing before the fix.

### Fixed: review of the NumPy gaps branch (2026-12-06)

Tests: tests/test_numpy_gaps.py (test_fix1_... to test_fix9_...), each failing before the fix.

- `.save("x.npz")` of numbers named "allow_pickle" or "file" (NumPy's own options of `np.savez_compressed`) wrote an
  empty file or stopped with a raw error; the array is now named "values", and the sentence says so.
- `.save()` with an upper-case ending (`"UP.NPY"`, `"UP.NPZ"`) wrote `UP.NPY.npy`; the file now has exactly the name
  given.
- `turn_into_whole_numbers()` stops with advice for decimals from 2**63 up (2.0**63 wrapped to the smallest int64)
  and for unsigned 64-bit numbers above the int64 maximum (from a .npy file); they are never wrapped round.
- A .npy block kept on its file with `empty_values=` gives float64 numbers, as when it is read at once, and
  `find_kind_of_numbers()` and `find_memory_used()` say the same before and after it is read.
- `find_summary(by_running=)` keeps the numbers' own kind: NumPy `apply_along_axis` decides the kind of the answers
  (whole numbers in, whole numbers out), and 2**53 + 1 keeps every digit.
- `count_in_bins(together_with=[other])` (one list in a list) gives the same grid as `together_with=other`.
- `find_average(weights=)` with weights of another shape says both shapes.
- `sdata.number_list("yes_no.npy")` and `number_grid()` of a .npy file of True/False stop with the same advice as
  a NumPy list of True/False does.
- `block.find_dot_product_with()`: the help says whole numbers follow NumPy and can wrap round past 64 bits.

### Added: whole numbers written in another base (NumPy gaps, B8, 2026-12-06)

New option value (scored and accepted): `numbers.find_number_fact("written in base", base=2)`. Tests:
tests/test_numpy_gaps.py (test_b8_...).

- Each whole number written as text in base= 2 to 36 (NumPy `np.base_repr`; base=2 is `np.binary_repr` without
  `width=`, whose fixed-width two's complement stays with NumPy). A table: number, answer. SymPy is not needed for
  this fact. Decimals stop ("whole numbers only", as `work_on_bits`); a base outside 2 to 36 stops.
- Help: `np.base_repr` and `np.binary_repr` name it (they left their LEAVE list, J10).

### Added: kinds of numbers and the memory they take (NumPy gaps, B6 and B7, 2026-12-06)

New words (names scored and accepted under the owner's standing approval, J8): `find_kind_of_numbers`,
`turn_into_whole_numbers`, `turn_into_decimal_numbers`, `find_memory_used`, and the option value
`show="biggest and smallest"`. Tests: tests/test_numpy_gaps.py (test_b6_..., test_b7_...).

- `numbers.find_kind_of_numbers()` (numbers, grid, block) says "whole numbers", "decimal numbers" or "yes or no" and
  NumPy's dtype; `show="biggest and smallest"` gives a table (kind_of_numbers, smallest, biggest) from `np.iinfo` /
  `np.finfo`: the limits of the kind, not of the numbers.
  A block kept on its file answers without reading it.
- `numbers.turn_into_whole_numbers()` is NumPy `astype(np.int64)`; a part after the point stops with the rounding
  words (it is never guessed which way to round), and so do empty or infinite numbers; yes and no become 1 and 0.
  `turn_into_decimal_numbers()` is `astype(np.float64)`. Both give the same object back (undo works). No `bits=`
  option (J7: small whole numbers wrap round on overflow).
- `numbers.find_memory_used()` (numbers, grid, block) gives the bytes (NumPy `nbytes`) and says the bytes for each
  number (`itemsize`); a block kept on disk is not read. `table.find_memory_used()` (J11) gives each engine's own
  count (pandas `memory_usage(deep=True).sum()`, Polars `estimated_size()`), and the sentence says which counted.
- Help: `ndarray.astype` / `np.astype`, `ndarray.dtype`, `np.int_` / `int64` / `intp` / `longlong`, `np.float64` /
  `double`, `np.finfo` / `iinfo`, `ndarray.nbytes` / `itemsize`, pandas `memory_usage` and Polars `estimated_size`
  name these words. Left the 2026-11-28 LEAVE lists (J10): np.astype, np.int_, ndarray.dtype, ndarray.itemsize,
  ndarray.nbytes, table memory_usage and estimated_size.

### Added: your own summary along directions (NumPy gaps, B5, 2026-12-06)

No new name (J2): the numbers' word `find_summary`, on grids and blocks, with the table's `by_running=` ("runs a
function you wrote") and the objects' own `in_each=` / `over=`. Tests: tests/test_numpy_gaps.py (test_b5_...).

- `block.find_summary(by_running=spread, over="hour")` runs your function on each line of numbers along "hour" (a
  NumPy array) and keeps one number for each (NumPy `np.apply_along_axis`); over several directions they are joined
  first (`np.moveaxis`, reshape), as `np.apply_over_axes` is used. `grid.find_summary(by_running=spread,
  in_each="row")` for grids; `numbers.find_summary(by_running=spread)` gives one number.
- J3: one number for each line; a function that gives several numbers or text stops with the advice to use
  `np.apply_along_axis` on `as_numpy()`. Empty numbers go to the function as they are (NaN), and the sentence says
  so. `show=` and `by_running=` go one at a time.
- Help: `np.apply_along_axis` and `np.apply_over_axes` name it (no longer a hand-over).

### Added: blocks multiply and total over named directions (NumPy gaps, B4, 2026-12-06)

No new name (J2): the numbers' word `find_dot_product_with`, on blocks, with the blocks' `over=`. Tests:
tests/test_numpy_gaps.py (test_b4_...).

- `block.find_dot_product_with(other_block, over="depth")` multiplies where the two blocks' directions match by name
  and totals over the directions `over=` names; a direction both have that `over=` leaves out is multiplied place by
  place and kept; without `over=`, every direction both have is totalled. NumPy `np.einsum` with one letter for each
  direction name (the sentence shows the letters), as `np.tensordot(a, b, axes=...)`. Directions of different sizes
  stop with `block.show_how_it_lines_up_with(other)` as the advice.
- Help: `np.einsum`, `np.tensordot` and `np.linalg.tensordot` name it (np.einsum is no longer a hand-over).

### Added: NumPy's own files and tensors (NumPy gaps, B3, 2026-12-06)

No new name: the file types follow the end of the file name, as before; keep_on_disk= and values= keep their meaning.
Tests: tests/test_numpy_gaps.py (test_b3_...); underneath entries and real-data cases as for B2.

- `sdata.number_list("readings.npy")`, `sdata.number_grid("grid.npy")`, `sdata.number_block("plate.npy")` and
  `sdata.number_block("plates.npz", values="a")` read NumPy's own files (NumPy `np.load(allow_pickle=False)`: a file of
  Python objects is refused, as reading it could run code). A file of another shape stops with the word that reads
  it (J13: `sdata.number_list` of a grid names `sdata.number_grid`; never flattened).
- `numbers.save("x.npy")`, `grid.save`, `block.save("x.npz")` write them (`np.save`; `.npz` compressed with
  `np.savez_compressed`, J6). Only the file named is written.
- `sdata.number_block("big.npy", keep_on_disk=True)` maps the file and reads it only when a word needs the numbers
  (`np.load(mmap_mode="r")`, NumPy's memory map; the file is never written). Needs simplydata[xarray], as for netCDF.
- `sdata.number_block(tensor)` takes a PyTorch, JAX or CuPy tensor in the computer's memory (`np.from_dlpack`, then a
  copy); one on a graphics card stops with `tensor.cpu()` as the advice.
- Help: `np.load`, `np.save`, `np.savez`, `np.savez_compressed`, `np.memmap` (left its LEAVE list) and
  `np.from_dlpack` name these. B1 follow-up: `np.timedelta64` names `turn_into_lengths_of_time("seconds",
  counted_in="seconds")`, `ndarray.choose` and `ndarray.tolist` keep the phrases two earlier pointer tests ask for.

### Added: options a sibling word already has (NumPy gaps, B2, 2026-12-06)

No new name: each option has the name and meaning it already has on a sibling word. Tests:
tests/test_numpy_gaps.py (test_b2_...); underneath entries in _underneath/numpy_gaps.py; real-data cases in
validation/cases_underneath_numpy_gaps.py (mtcars, AirPassengers, iris).

- `numbers.find_average(weights=[1, 2, 1])` and `grid.find_average(weights=other_grid, in_each="row")`: the weighted
  average, as `table.find_average_of(weights=)` (NumPy `np.average(x, weights=w)`); an empty number or weight is
  left out and said; a weight below 0, or weights adding up to 0, stop with advice.
- `numbers.convolve_with(other, flip=False)`: a correlation, as `grid.convolve_with(flip=False)` (SciPy
  `signal.correlate`, equal to `np.correlate`).
- `numbers.turn_into_yes_or_no(is_equal_to=other_numbers, within=0.001)`: one yes or no for each number (NumPy
  `np.isclose(rtol=0, atol=)`, as `check_if_same_as(within=)` uses `np.allclose`).
- J5: `is_above=`, `is_below=`, `is_equal_to=` ... and `with_value=` (on `replace_each_number_that`) take other numbers
  one for each, compared place by place: `numbers.replace_each_number_that(is_below=other, with_value=other)` is
  `np.maximum(numbers, other)`.
- `numbers.check_if_all_numbers(is_="finite")` and `check_if_any_number(is_=)`, the values of
  `turn_into_yes_or_no(is_=)` (the check of `np.asarray_chkfinite`).
- `block.change_shape_to(4, 2, fill=0)`: a number for `fill=` fills a shape of any size with it (NumPy
  `ndarray.resize`); `fill="repeat"` is unchanged.
- `numbers.count_in_bins(together_with=[second, third], other_edges=[...])`: a block of counts (NumPy
  `np.histogramdd`); one other list still gives the grid of `np.histogram2d`.
- Help: `np.average`, `np.correlate`, `np.isclose`, `np.asarray_chkfinite`, `ndarray.resize` / `np.resize`,
  `np.histogramdd` (left the LATER list), `np.maximum` / `np.minimum` name these options.

### Changed: NumPy names point to the words that do their job (NumPy gaps, B1, 2026-12-06)

No new word, option or result-column name. Tests: tests/test_numpy_gaps.py (test_b1_...).

- `sdata.help(...)` now names a word, not a hand-over, for `ndarray.choose`, `ndarray.tolist` (`list(numbers)`),
  `np.recarray` / `np.record` (`sdata.table(record_array)`, both engines), `np.iscomplexobj` / `isrealobj` /
  `sort_complex` (simplydata numbers are real numbers), `np.datetime64`, `np.timedelta64`, `np.datetime_as_string`,
  `np.trim_zeros` (`find_positions_where(is_not_equal_to=0)` then `keep_numbers_by_position`), `np.bool` /
  `np.bool_` / `np.True_` / `np.False_`, `np.shape` (answered nothing since 2026-12-01) and `np.histogram2d`
  (`count_in_bins(together_with=)`, no longer "coming later").
- Tidied: `np.fliplr` says `reverse(over="column")`, `np.corrcoef` names `numbers.find_correlation_with`,
  `np.zeros_like` / `ones_like` / `empty_like` show `sdata.number_block(like=block, filled_with=0)`.
- These names left their 2026-11-28 LEAVE / LATER lists (J10): ndarray.choose, ndarray.tolist, np.trim_zeros,
  np.datetime64, np.datetime_as_string, np.timedelta64, np.histogram2d, np.iscomplexobj, np.isrealobj,
  np.sort_complex.

### Fixed: NumPy names that pointed to the wrong word (NumPy gaps, step 0, 2026-12-06)

No new word, option or result-column name. Tests: tests/test_numpy_gaps.py (test_step0_...).

- `sdata.help("np.choose")` named `sdata.count_ways_to_choose` (combinations); it now shows the picking chain
  `sdata.number_grid([first, second, third]).swap_rows_and_columns().get_numbers_from_each_row_at(columns=picks)`,
  which equals `np.choose(picks, [first, second, third])`.
- `np.fromstring` pointed to a file; it now shows `sdata.number_list([float(x) for x in "3 5 2 8".split()])`.
- `np.roots` pointed to `sdata.solve(..., between=)` (one root in a range); it now shows
  `sdata.polynomial("from numbers", numbers=[1, 0, -2]).find_roots()` (every root).
- `np.var`, `np.nanvar`, `ndarray.var` showed the user's own maths (`find_standard_deviation() ** 2`); they now show
  `numbers.find_summary(show=["variance"])` and say it divides by n - 1 (NumPy `np.var(x, ddof=1)`).
- `np.linalg.eig` and `eigh` now also show `grid.break_down(test_method="diagonal form")` for the eigenvectors.
- `np.fromregex`, `np.unravel_index`, `np.ravel_multi_index`, `np.fft.hfft` / `ihfft`, `np.linalg.tensorsolve`
  pointed to words that do another job; they now show the exact NumPy call and say why it is left to NumPy.

### Fixed: review of the matplotlib gaps (PR #112, 2026-12-05)

No new word, option or result-column name. Tests: tests/test_mpl_gaps.py (test_r1 to test_r4).

- `draw_dots(edge_colour=, thickness=)` on a web page: `show_when_pointing()` shows each dot's row again; the dots
  were taken for summaries of several rows.
- `save(..., with_more_pages=[...], marks_as_picture=True)` stores the marks as a picture on every page; the option
  was left out when the file had more pages.
- `use_scale_x(sdata.formula(...))` / `use_scale_y` with `set_range_x` / `set_range_y` works in either order: a range
  written after the scale is used to find the formula's way back. When the range given does not suit the formula,
  the stop says so instead of advising the range again, and its example formula is never the user's own.
- `draw_onto` stops with advice on a chart with `draw_border_round_page` (a line round the chart's own page), as it
  does for the other words that need a figure of the chart's own; the border was left out without a word.

### Fixed: a pie with other drawings (matplotlib gaps follow-up, 2026-12-05)

No new word, option or result-column name. Tests: tests/test_mpl_gaps.py.

- **Changed:** `draw_pie` stops at the word when the chart already has a drawing on x and y axes (`draw_dots`,
  `draw_bars`, `draw_lines` ...) or another pie, and a drawing after a pie stops the same way; the message gives
  the working chain (the pie on a chart of its own, then `sdata.put_side_by_side(chart, pie)`). The pie was drawn
  over the other drawing, and `draw_dots` + `draw_pie` + `use_log_scale_y` ended in a raw MemoryError ("bad
  allocation") from matplotlib when drawn.
- `use_log_scale_x` / `use_log_scale_y` and `draw_pie` on one chart stop at the word, in either order: a pie has no
  axis of numbers.
- `get_look_drawn()` names its layer kinds as `get_numbers_drawn()` does: a layer drawn with `fill_between`
  (`draw_area`, violins) is "band" (was "area"), other polygons are "shapes" (was "area").
- Reliability study: `save(marks_as_picture=True)` has a real-data case (mtcars as a .pdf), compared with matplotlib
  `Artist.set_rasterized(True)` and `Figure.savefig`.

### Fixed: angles on a round chart (matplotlib gaps, bugs B1-B3, 2026-12-05)

No new word, option or result-column name. Tests: tests/test_mpl_gaps.py.

- `put_ticks_x(0, 90, 180, 270)` on a round chart (`draw_polar`) puts the ticks at those angles in the chart's own
  turn (degrees, or the turn of `full_turn=`): it took them as radians, so the ticks landed at 5156.6, 10313.2 ...
  degrees. With `full_turn=24` (hours) the tick words are the hours given.
- `set_range_x(0, 180)` on a round chart shows half a circle (matplotlib `thetamin` 0, `thetamax` 180): it set the
  angle limits to 0 to 180 radians.
- `get_scales_drawn()` on a round chart gives the angle scale in the chart's own turn (0 to 360 degrees, 0 to 24
  hours ...), read from matplotlib's `get_thetamin`/`get_thetamax`, with kind "angle"; it gave radians (0 to 6.283)
  with kind "numbers".

### Added: the look read back, and two shapes (matplotlib gaps, batches 4 and 5, 2026-12-05)

- `chart.get_look_drawn()`, a sibling of `get_text_drawn()` and `get_scales_drawn()`: a table (panel, part, look,
  value) of the look the chart drew, each value read from matplotlib's own getter: the background colour, frame,
  border round the page, grid under the marks, shape and space around the data of each chart, and for each layer
  its transparency, drawing order, whether it is shown, its edge, marks as picture and hand drawn; on a round chart
  where the angle starts, which way it goes, the hole, a flipped distance and where the distance numbers sit.
  The look values "drawing order", "angle starts at" and "angle goes" were scored with the naming block (J12).
- `chart.draw_oval(centre=, width=, height=, angle=0)` (matplotlib `patches.Ellipse`; `draw_ellipse` is its other
  name) and `chart.draw_polygon(corners=[[x, y], ...])` or `draw_polygon(sides=6, centre=, radius=)` (matplotlib
  `patches.Polygon`, `patches.RegularPolygon`). `sdata.help("Polygon")` now points to `draw_polygon` instead of
  handing the job to matplotlib.

### Added: small new names (matplotlib gaps, batch 3, 2026-12-05)

Names scored with the naming block and accepted under the owner's standing approval (proposals.md section 11).
Tests: tests/test_mpl_gaps.py.

- `chart.flip_z()`: the height of a 3D chart upside down, the sibling of `flip_x` and `flip_y` (matplotlib
  `Axes3D.invert_zaxis`).
- `same_z=` on `draw_one_chart_for_each_group_in`, the sibling of `same_x=` and `same_y=`: small 3D charts now share
  their height range (matplotlib `sharez`); `same_z=False` lets each choose its own. **Changed:** small 3D charts
  used to choose their own height range each.
- `edge_colour=` (and `edge_color=`) with `thickness=` on `draw_dots` and `draw_bars`: the line round each dot or bar
  (matplotlib `scatter(edgecolors=, linewidths=)`, `bar(edgecolor=, linewidth=)`).
- `edge_colour="white"` on `write_title_on_top`, `label_x`, `label_y`, `write_note`,
  `write_small_title_under_title` and `write_caption_at_bottom`: a line round the letters (matplotlib
  `patheffects.withStroke`); `bold=` and `italic=` on the same words (`fontweight=`, `fontstyle=`).
- `save(..., marks_as_picture=True)`: a .pdf, .svg or .eps keeps its text as text and stores the marks as a picture,
  so files with many dots stay small (matplotlib `Artist.set_rasterized`).
- `draw_arrow(drawn_as="two heads")`, `"filled head"` and `"fat"` (matplotlib arrowstyle `<->`, `-|>`, `simple`).
- `draw_pie(with_shadow=True)` (matplotlib `pie(shadow=True)`).
- `chart.draw_border_round_page(colour="grey", thickness=1)`, on pages too: a line round the whole page (matplotlib
  `Figure.patch`); it stays with `save(see_through=True)`.
- `chart.draw_onto(ax)`: the chart drawn on a matplotlib Axes you made, the opposite of `as_matplotlib()` (as
  `plt.sca(ax)` then drawing); words that need a figure of the chart's own stop with advice.

### Added: options a sibling word already has, and fixes (matplotlib gaps, batch 2, 2026-12-05)

No new name except `chart.start_again()`, the word `table.start_again()` and `numbers.start_again()` already have.
Tests: tests/test_mpl_gaps.py.

- `chart.start_again()` takes every step off the chart and keeps its table (matplotlib `ax.cla()`, `fig.clf()`);
  `chart.undo()` brings the steps back.
- `draw_polar(hole=0.3)` leaves the middle of a round chart empty, as `draw_pie(hole=)` (matplotlib `set_rorigin`).
- `draw_circle(hole=0.5)` draws a ring (matplotlib `Annulus`); `draw_circle(between=[0, 90])` draws part of the
  circle, angles in degrees from low to high: a slice (`Wedge`), or with `hollow=True` an arc (`Arc`).
- `write_note(..., colour="teal")`, as `label_x`, `label_y` and `write_title_on_top` take it.
- `write_ticks_x_as(lambda hours: f"{hours:g} h")`: a Python function writes each tick (matplotlib
  `FuncFormatter`); a function that fails or gives no text stops naming the tick value.
- `put_ticks_x(every="10 seconds")`, and "second", "millisecond", "microsecond" with a number in front (matplotlib
  `SecondLocator`, `MicrosecondLocator`).
- `use_colour_scale(stretch="asinh")` (matplotlib `AsinhNorm`, the meaning of `use_scale_x("asinh")`), and
  `stretch=sdata.formula("x**3")` (matplotlib `FuncNorm`, the way back from SymPy `solve`).
- `use_scale_x(sdata.formula("x**0.5"))` and `use_scale_y(...)`: a scale of your own from a formula (matplotlib's
  "function" scale, the way back from SymPy `solve`); a formula that does not go one way only over the data stops
  with advice.
- `gap=20` on `sdata.put_side_by_side`, `put_one_above_other`, `put_in_rows_and_columns` and
  `draw_one_chart_for_each_group_in`: the room between the charts in points (constrained layout pads), as `gap=`
  on `label_x`. With `with_no_gaps=True` it stops: choose one.
- `grid.save("heights.png")`: a grid as a picture, one pixel for each cell (matplotlib `pyplot.imsave`).
- `chart.save("growth.mp4")` saves a moving chart as a video (matplotlib `FFMpegWriter`); without the ffmpeg
  program it stops and says how to get it (conda install ffmpeg) or to save a .gif.

### Changed: small charts line up their axis names and titles (matplotlib gaps J9)

`draw_one_chart_for_each_group_in` lines up the axis names and titles of its small charts across rows and columns
(matplotlib `Figure.align_labels` and `align_titles`), whatever the width of their tick numbers, as constrained
layout always runs. Pictures of small charts with different tick widths move slightly. No option.

### Added: matplotlib names that point to the word that already does it (matplotlib gaps, batch 1, 2026-12-05)

No new word or option. `sdata.help("ax.set_rlim")` and 33 other matplotlib names (polar `set_rgrids`, `set_rlim`,
`set_rscale`, `set_theta_offset`, `get_rmin` ... `get_thetamax`; 3D `semilogz`, `set_zmargin`, `shareview`,
`get_w_lims`; `label_outer`, `set_sketch_params`, `set_fc`, `CirclePolygon`, `GridSpecFromSubplotSpec`,
`ConnectionPatch`, `FancyBboxPatch`, `AnchoredText`, `HTMLWriter`, the asinh, symlog and logit locators, `gci`) now
say which simplydata word does the job. Tests: tests/test_mpl_gaps.py.

### Fixed: chains 100 %, every chain works or stops at the word with advice (owner's rule, 2026-12-04)

From a fresh chain sweep of main (solo words, pairs, triples, idioms and walk-through rows, both table engines). No
new word, option, value or result-column name. Tests: tests/test_chains_100.py.

- `write_ticks_x_as` and `write_ticks_y_as` with a number format on an axis of groups (names) stop at the word,
  not at `save()`, and give the other axis as code when it holds the numbers:
  `chart.write_ticks_y_as("thousands")`. With no drawing yet the format still waits for it.
- `draw_smooth_line()` (LOWESS, the spline or loess) given before `draw_lines`, and `fit_distribution` given before
  `draw_dots`, stop at the drawing word with the message `save()` gave ("works on dots, but the last chart type is
  lines"), as `fit_line` before `draw_bars` already did. The window smoothers (`test_method="moving average"` ...)
  still go with lines, and `fit_line().draw_dots(...)` in that order still works.
- `chart.use_colours({"Sunnyvale": "gold", ...})`, seaborn's `palette={group: colour}`, stops at the word with the
  chain that does it: `chart.order_legend("Sunnyvale", "Rainbridge", "Frostby").use_colours("gold", "grey",
  "navy")` (it said it did not know the colour).
- A chart of numbers, `numbers.start_chart()`, draws `draw_histogram()`, `draw_density()` and
  `draw_cumulative_share()` of its one column with no x= (as `plt.hist(numbers)` and seaborn `histplot(numbers)`);
  the same picture as `x="value"`. A chart with several columns still asks which one.
- `grid.get_numbers_at_pairs(rows=[1, 2], columns=3)`: one whole number on one side goes with every position on the
  other, as NumPy `g[[1, 2], 3]` (it stopped: "needs as many rows as columns"). Two lists still pair one to one.
- `set_range_x([0, 6])` and `set_range_y((0, 20))`: the two ends as one pair, as matplotlib `set_xlim([0, 6])`.
  `set_range_x(range(0, 7))` works too: the axis runs from the range's first to its last number (0 to 6, as Python
  counts), and a note says so and gives `chart.set_range_x(0, 7)` for 0 to 7.
- On a chart whose table has a date column, `set_range_x`, `set_range_y`, `shade_between_x`, `shade_between_y`,
  `draw_line_at_x` and `draw_line_at_y` read a date written as text, "2025-03-01" (year-month-day, an hour may
  follow), as that date (pandas `pd.Timestamp`): the same chart as `datetime.date(2025, 3, 1)`. Elsewhere text still
  stops with "needs numbers".
- A table of one column given as `x=`, `y=` ... (such as `sdata.make_run_of_dates(...)`) gives its values, as
  `table.get_column(...)` does; a table of several columns stops and names `x=table.get_column("...")`.
- A column written with a summary's old name, `"average of marks"` after `find_average_of("marks",
  for_each_group_in="class")`, stops with where the values are: 'A group summary of one column keeps the column's
  name, as pandas df.groupby(...)["marks"].mean() does ... Write "marks" instead of "average of marks".' The same
  for the total, median, biggest and smallest value, standard deviation and percentile.
- `use_log_scale_x` and `use_log_scale_y` after `put_ticks_y(0, 50, 100)` stop and give
  `chart.put_ticks_y(50, 100).use_log_scale_y()` (it was a raw ValueError at `save()`). A log scale and a heatmap
  (whose rows and columns are groups) stop at whichever word comes second and point to
  `chart.use_colour_scale(log_scale=True)` (it was a raw error at `save()`). A log scale on an axis of groups or with
  zero and negative values is still said when the chart is drawn (tests/test_text_axes.py).
- `draw_circle` and `add_third_y` on a 3D chart, and `shade_where` on a 3D or round (polar) chart, stop as the other
  flat-only words do (`draw_circle` was a raw AttributeError at `save()`).
  `fit_line` and the other words of one kind of layer stop at the drawing word after them when it is
  `draw_bars_3d`, `draw_sticks`, `draw_spectrum_over_time` or `draw_flow_arrows`, as for `draw_bars`.

### Fixed: statsmodels close-out pointers (2026-12-05)

Tests: tests/test_statsmodels_closeout.py. No new word, option or result column.

- `sdata.help("fstat_to_wellek")` now leads with the word that gives it:
  `table.compare_averages_of("marks", for_each_group_in="class", same_within=0.5)` with 3 or more groups gives
  Wellek's psi squared as its "effect size" (statsmodels equivalence_oneway works it out as fstat_to_wellek does); the
  statsmodels call stays after the word.
- `sdata.help("add_trend")` now leads with the words that give statsmodels add_trend's trend column, 1, 2, 3 ...:
  `table.add_row_number_column("trend", for_each_group_in="museum", sorted_by="month").change_column("trend",
  "trend + 1")` (and `add_column("trend_squared", "trend ** 2")` for trend="ctt"); the statsmodels call stays after
  the words.
- The names left to statsmodels on purpose that had no pointer now hand over with the exact statsmodels call: `MI`,
  `block_jackknife`, `confint_quantile_poisson`, `tolerance_int_poisson` and `nonequivalence_poisson_2indep`.
- The `BayesGaussMI` pointer's `sm.MI(...)` call now gives `model_args_fn=lambda d: [d]`, without which statsmodels
  stops when a formula is given.

### Fixed: small fixes left over from the statsmodels work (2026-12-04)

Tests: tests/test_statsmodels_small_fixes.py and tests/test_numbers_batch4.py.

- `explain(outcome="groups", matched_by=)` on matched sets too small for statsmodels ConditionalMNLogit to give
  standard errors stops with a plain sentence (how many sets, how big the largest, and what to do) instead of
  statsmodels' raw "need covariance of parameters" error. It is still a ValueError. Whenever statsmodels can give
  the standard errors, the results are its own, as before.
- `compare_average_to(test_method="z", sides=1)`: the open end of the one-sided interval is now inf (or -inf), as R
  t.test() and statsmodels' own one-sided intervals give it, instead of NaN (R BSDA::z.test() leaves it NA); the
  sentence says "at least ..." or "at most ...".
- The test of the advice when a sum runs out of time no longer depends on the speed of the computer: the time is up
  for certain at the sum's own first SymPy call, and the whole message is checked.
- The 74 "convention" entries of how simplydata chooses (statsmodels batches 1 to 7) now cite the statsmodels (or R
  forecast, mgcv, SciPy) documentation page of the function they run, and the original paper or book where the
  method has one (Engle & Granger, Zivot & Andrews, Harvey & Collier, Diebold & Mariano, Newey & West and others);
  each DOI was checked in Crossref.
- `get_cell_where` and `use_scale_z` have their "same underneath" entries (pandas loc[...].item() and Polars
  filter().item(); matplotlib Axes3D.set_zscale), as their siblings get_cell_at and use_scale_x/y.

### Changed: exercise-pilot decisions, Manish 2026-12-03

Tests: tests/test_pilot_fixes.py.

- `keep_columns` and `remove_columns` by name now say what they did in one short sentence, as their other ways
  (to=, of_kind=, starts_with= ...) and their siblings already did: "Kept 3 columns: month, city, temperature." and
  "Removed 2 columns: rain, wind_speed. 5 columns left." `with sdata.hide_answer_lines():` hides it.
- The note after a chain that changed its table now also says that undo() is the lighter way back: "(The table was
  changed: table.undo() takes back this line. To keep the original, start the chain with table.make_copy(); if you
  only want to step back, undo() is lighter, because it needs no second copy of the table.)"
- `get_different_values_in` says its own sentence, 'The 3 different values in "city", in the order they first
  appear: ...', instead of repeating count_different_values_in's.
- Weekday names and month names made by `add_column_with_part_of_date(part="weekday name")` and `part="month name"`
  keep calendar order, in each parent's own ordered type (pandas ordered Categorical, Polars Enum): sort_by,
  count_each (ties), groups (for_each_group_in=), cross tables (across=) and charts go Monday to Sunday and January
  to December. sort_by says it: "(Monday to Sunday, the column's own order)". count_each and charts list only the
  names the table has (pandas value_counts would add the others with 0). get_column still gives plain text, and a
  saved file holds the names. join_with matches such a column with plain text; a value that is not one of the names
  (replace_values_in, fill_empty_cells_in, or a join key) stops with the way out: table.turn_into_text("weekday").

### Added: pilot names (standing approval, Manish 2026-12-03; naming research in design_evidence_private)

- `table.get_cell_where('city == "Frostby" and month == "Mar"', column="temperature")`: one cell picked by a
  written condition, the sibling of get_cell_at (pandas `df.loc[mask, "temperature"].item()`, Polars
  `df.filter(...).item(0, "temperature")`). When no row or several rows meet the condition it stops, says how many,
  and gives the code for all of them: `table.keep_rows_where(...).get_column("temperature")`.
- `chart.use_scale_z("even")`: the z-axis sibling of use_scale_x and use_scale_y on 3D charts, with the same scales
  ("even" takes back use_log_scale_z; "square root", "logit", "asinh"; matplotlib Axes3D.set_zscale).

### Added: statsmodels batch 1, approved by Manish on 2026-12-03

One-job tasks of statsmodels that had no simplydata word (design_evidence_private/statsmodels_names_2026-12-02.md,
batch 1). Each result comes from the package named. Tests: tests/test_statsmodels_batch1.py.

- `table.compare_shape_to("marks", "normal", test_method="anderson-darling")`: the Anderson-Darling test of a bell
  shape with the average and standard deviation taken from the data (statsmodels `normal_ad`, as R
  `nortest::ad.test()`), for 8 values or more. "anderson" and "ad" are accepted.
- `table.add_adjusted_p_value_column(test_method="two-stage")`: the two-stage false discovery rate of Benjamini,
  Krieger and Yekutieli (statsmodels `fdrcorrection_twostage(method="bky")`, at the 0.05 level), in a column called
  "p-value (two-stage)" unless named. "two-stage benjamini-hochberg" and "bky" are accepted.
- `table.find_correlation_between("hours", "sleep", test_method="normal scores")` (statsmodels `corr_normal_scores`,
  "van der waerden" accepted) and `test_method="signs around median"` (the quadrant correlation, statsmodels
  `corr_quadrant`, "quadrant" accepted): two columns, the measure without a p-value. `sdata.help("corr_rank")` points
  to `test_method="spearman"`.
- `table.add_previous_value_column("sales_back", from_column="sales", rows_back=[1, 2, 3])`: a list gives one column
  for each number, "sales_back_1", "sales_back_2" and "sales_back_3" (named as `add_running_column(across=)` names its
  columns), each the pandas or Polars shift that one call gives (the values of statsmodels `lagmat` and `add_lag`).
  The help of `lagmat`, `lagmat2ds` and `add_trend` names the word, and `add_lag` points to it.
- `table.compare_shapes_of("marks", for_each_group_in="breakfast", test_method="runs")`: the Wald-Wolfowitz runs test
  of two groups (statsmodels `runstest_2samp` with its defaults; "wald-wolfowitz" accepted). Its "ties detected" print
  is kept out; the printout says that with tied values statsmodels keeps the larger of its two p-values.
- `table.compare_each_pair_of("passed", for_each_group_in="class", based_on="percents", value="yes", against="red")`:
  each group's percent against the control group only (statsmodels `proportions_chisquare_pairscontrol`, the
  chi-square test without Yates' correction, with `multitest_method="holm"` so the adjusted column is "p-value (Holm)"
  as for every pair), with the same columns as the comparison of every pair. Before, `against=` was refused with
  `based_on="percents"`.
- `table.check_steady_over_time(["price_a", "price_b"], sorted_by="day")`: a list of columns asks whether they wander
  together (cointegration): the Engle-Granger test of statsmodels `coint` (the first column on the others; trend "c",
  or "ct" with `around="straight line"`; MacKinnon's p-value), one row with the columns of the one-column result. It
  needs no R.
- `table.find_correlation_between(["hours", "sleep"], ["marks", "days_absent"])`: two lists give the canonical
  correlation of the two sets of columns (statsmodels `CanCorr` and its `corr_test()`, as R `cancor()`), one row per
  "pair of combinations" with its "correlation" and "p-value". Before, the two lists were joined into one
  correlation table; one list still gives the correlation table.
- `table.explain(["marks", "hours"], using=["sleep", "class"])`: a list of columns is explained together (a
  multivariate linear model, statsmodels `MultivariateLS`): one row for each column and term, with "column" first,
  then one "(whole column)" row per term with Pillai's trace from `mv_test()`. It takes using= alone.
- `table.explain("marks", using=["hours", "sleep"], split_gap_between="breakfast")`: the two-fold Oaxaca-Blinder
  decomposition of the gap between two groups (statsmodels `OaxacaBlinder(...).two_fold()`, the pooled model), with
  the rows "gap", "explained part" and "part not explained". It takes using= alone.
- `table.compare_forecasts_for(..., test_method=["average", "last value"])`: with exactly two methods a last row gives
  the Diebold-Mariano test of their errors on the held-back rows (R `forecast::dm.test()` with its defaults, the
  package the word already runs; owner's judgement J3), with "statistic name", "statistic" and "p-value".
- `sdata.help("powerdiscrepancy")` points to `compare_counts_to(..., test_method="cressie-read")`, the same statistic
  (statsmodels `powerdiscrepancy`, SciPy `power_divergence`).
- New word `table.find_likely_values_below_limit_of("arsenic", flagged_in="below_limit")`: likely values for the
  readings reported only as below a detection limit (regression on order statistics, statsmodels `impute_ros` with
  its defaults, the same values as R `NADA::ros()`). `flagged_in=` is the True/False column that is True for them.
  It gives back statsmodels' own result, a one-column table in statsmodels' order; the values are not put back into
  rows (owner decision 2026-12-03, replacing the proposal's fill_values_below_limit_in).
- `table.explain("temperature", using=["month_number"], curve_for="month_number", repeats_every=12)`: a cyclic curve,
  its end joined to its start (R mgcv `s(x, bs = "cc")`, J2), with its ends one cycle apart starting half the smallest
  gap between the values before the first value (`knots = list(x = c(0.5, 12.5))` for months 1 to 12, as mgcv
  documents; owner decision 2026-12-03). The printout says the ends.
- `table.compare_counts_to("days_absent", expected=fit)` with `fit = table.fit_distribution_to("days_absent",
  "poisson")`: the counts against a distribution of counts, one cell per value that turns up (the first and last
  holding the tails), with the degrees of freedom reduced by the fitted parameters (SciPy `chisquare(ddof=)`; the same
  as R `fitdistrplus::gofstat(chisqbreaks =)`; owner decision 2026-12-03).

### Added: statsmodels batch 2, approved by Manish on 2026-12-03

Regression checks, robust errors and non-nested models (design_evidence_private/statsmodels_names_2026-12-02.md,
batch 2). Each result comes from statsmodels. Tests: tests/test_statsmodels_batch2.py.

- `table.explain("sales", using=["customers"], robust_errors="in time order", rows_back=4)`: Newey-West standard
  errors that allow rows near each other in table order to be alike (statsmodels `cov_type="HAC"`, as R
  `sandwich::NeweyWest(m, lag = 4, prewhite = FALSE, adjust = FALSE)`). Without rows_back= the lag is Newey and
  West's rule floor(4 (n / 100) ^ (2 / 9)), and the printout says so. "newey-west" and "hac" are accepted.
  Least squares only for now (outcome="numbers", no weights=).
- `robust_errors=["firm", "year"]`: two-way cluster-robust errors (statsmodels `cov_type="cluster"` with both
  columns, as R `sandwich::vcovCL(m, cluster = ~firm + year)`); `robust_errors=["firm", "in time order"]`:
  Newey-West errors within each firm (statsmodels `cov_type="hac-panel"`), for a table with the rows of each firm
  together.
- `robust_errors=` now works with `weights=` (it was refused): every kind is the sandwich of the weighted model,
  statsmodels `WLS(weights=).fit(cov_type=)` for least squares (as R `sandwich::vcovHC(lm(..., weights = w))`,
  `vcovCL` and `NeweyWest`) and R sandwich of `glm(weights = w)` for the other outcomes. "in time order" with rows
  of weight 0 is refused, since those rows would drop out of the time order.
- `table.compare_models("marks", using=["hours"], against=["sleep"], test_method="j")`: tests two models when
  neither holds every column of the other, both ways (does the against= model add to the using= model, and the
  other way round): "j" (statsmodels `compare_j`), "cox" (`compare_cox`) or "combined model" (`compare_encompassing`),
  as R `lmtest::jtest()`, `coxtest()` and `encomptest()`. "j test" and "encompassing" are accepted. Without
  test_method=, two such models print a note naming these tests.
- `table.check_model_of("marks", using=["hours", "sleep"], show="numbers")` has more rows for a least-squares
  model: the Durbin-Watson statistic, the Goldfeld-Quandt test, White's specification test and four tests of a
  straight line (RESET, Harvey-Collier, Rainbow, Lagrange multiplier), on the rows in table order
  (statsmodels.stats.diagnostic, as R lmtest). New options `sorted_by=` and `rows_back=`: with sorted_by="week"
  the rows are taken in that order and the tests of time order are added (Breusch-Godfrey, a Lagrange multiplier
  test of the residuals' own lags, ARCH, the OLS-CUSUM and Hansen's tests), with a recursive CUSUM picture.
  The picture printout names only the tests that flag a problem (p below 0.05); show="numbers" gives every one,
  with a line on what each asks. **Check your code:** show="numbers" now gives more rows than before (12 instead
  of 5 for `check_model_of("marks", using=["hours", "sleep"])` on the school table); the earlier rows are
  unchanged and come first.

### Added: statsmodels batch 3, approved by Manish on 2026-12-03

Time-series models (design_evidence_private/statsmodels_names_2026-12-02.md, batch 3). Each result comes from the
package named: R forecast for the one-column forecast jobs (owner's judgement J6), statsmodels for the rest. Tests:
tests/test_statsmodels_batch3.py.

- `table.check_steady_over_time("signal", sorted_by="time", test_method="one break")`: the Zivot-Andrews test, an ADF
  test that allows one jump (statsmodels `zivot_andrews`, regression "c", or "ct" with `around="straight line"`; the
  printout says where the jump is; "zivot-andrews" accepted). `test_method="range"`: the range unit-root test
  (statsmodels `range_unit_root_test`; `around="level"` only; "range unit root" accepted); `test_method="leybourne"`:
  the Leybourne-McCabe test, a KPSS-type test that starts from "steady" (statsmodels `leybourne`). Each gives one row
  in the columns of the ADF and KPSS rows, with no R. A p-value at the end of its table reads "below" or "above".
- `table.add_rolling_column("beta", from_column="stock", with_column="market", window=60, show="slope")`: the slope
  of the straight line in each window of rows (statsmodels `RollingOLS` with a constant; a window with an empty cell
  gives an empty cell); `weight_of_each_row="volume"` weighs each row (statsmodels `RollingWLS`).
  `table.add_running_column(..., show="slope")` gives the slope of the rows so far (statsmodels `RecursiveLS`; the
  first rows, its diffuse start, stay empty).
- `table.forecast("visitors", sorted_by="month", repeats_every="year", trend="automatic", season="automatic")`: R
  `forecast::ets` chooses the form of exponential smoothing by AICc (added or multiplied errors, trend and season);
  the printout names the form, such as ETS(A,A,A), and it is the "method" of each row. One "automatic" keeps the
  other part as given (`trend=True, season="automatic"` is ets model "ZAZ").
- `table.forecast(..., test_method="season removed first")`: STL takes the season out (s.window = 7, as
  add_trend_and_season), ets forecasts the rest and the season is put back (R `forecast::stlf()`); it needs
  `repeats_every=` and is one of the methods of `compare_forecasts_for` too. "stlf" accepted.
- `table.forecast("signal", sorted_by="time", test_method="arima", order=(1, 0, 0), using=["vibration"])`: outside
  columns help the ARIMA forecast (R `forecast::Arima(xreg =)`, or `auto.arima(xreg =)` with `order="automatic"`;
  the model of statsmodels `SARIMAX(exog=)`). The steps forecast are the last rows, whose column is empty and whose
  using= columns are filled; with `check_on_last=12` the last 12 filled rows are checked. The SARIMAX pointer now
  names it.
- `table.forecast(["signal", "vibration"], sorted_by="time", rows_back=2)`: a list of columns is forecast together,
  each from the past of all of them (statsmodels `VAR`; `rows_back="automatic"` is `fit(ic="aic")`); `order=(1, 0, 1)`
  fits statsmodels `VARMAX`; `wander_together=True` fits statsmodels `VECM` with the number of links from
  `select_coint_rank` (Johansen's trace test), and refuses columns that do not wander together;
  `show="what helps predict"` gives the Granger F test of each ordered pair (statsmodels `grangercausalitytests`).
  One row per column and step, with "column" first; `show="model"` gives the estimates. `sdata.help("SVAR")` hands over
  to statsmodels (structural restrictions are an expert's choice, J8).
- `table.explain("signal", using=["vibration"], sorted_by="time", rows_back=2)`: a column explained from its own last
  rows and the using= columns now and in their last rows, the rows in time order (an autoregressive distributed lag
  model, statsmodels `ARDL` with a constant); `rows_back="automatic"` is statsmodels `ardl_select_order(ic="aic")`.
  `show="long run"` gives the error-correction form (statsmodels `UECM`): the long-run relation (`ci_params`) and the
  bounds test of a long-run link (`bounds_test(case=3)`), its p-value if every column is steady and if every column
  wanders. Before, `rows_back=` went only with `robust_errors="in time order"`.

### Added: statsmodels batch 4, approved by Manish on 2026-12-03

GLM families, links and count models (design_evidence_private/statsmodels_names_2026-12-02.md, batch 4). Each
result comes from statsmodels, checked against R where R has the same model. Tests: tests/test_statsmodels_batch4.py.

- `table.explain("re78", using=["treat"], outcome="positive numbers or zero")`: Tweedie regression for amounts that
  are often exactly 0, otherwise positive (catch, biomass, claims): statsmodels GLM with family `Tweedie(var_power=1.5)`
  and a log link, as R `glm(family = statmod::tweedie(var.power = 1.5, link.power = 0))`. The new option
  `spread_power=` sets the power (above 1 and below 2; the printout names it); `link=1/3` gives a power link
  (statsmodels `links.Power`). No AIC is printed: R glm gives NA for a Tweedie model.
- `outcome="positive numbers with a long tail"`: inverse Gaussian regression (statsmodels `InverseGaussian`), a longer
  tail than Gamma's `"positive numbers"`, with a log link as that sibling has; `link="inverse squared"` (the default
  of statsmodels and R for this family), `"inverse"` or `"identity"`. AIC and BIC as R `logLik()` of the glm.
- `link=` takes `"cauchit"`, `"log-log"` and `"log of one minus"` with `outcome="yes or no"` (statsmodels
  `links.Cauchy`, `LogLog`, `LogC`; R `binomial("cauchit")`, and `cloglog` or `log` on the chance of no), and
  `"negative binomial"` with `outcome="counts that vary a lot"` (statsmodels `links.NegativeBinomial`, with the alpha
  that the usual log-link fit finds, as R VGAM `negbinomial.size(lmu = "nbcanlink")`). A fit that leaves the range of
  its link stops with a message instead of an answer. These links do not go with grouped_by=, robust_errors= or
  interval_by="profile" yet.
- `outcome="counts with any spread"`: generalised Poisson regression for counts that vary less, or more, than Poisson
  allows (statsmodels `GeneralizedPoisson(p=1)`; the same estimates as R VGAM `genpoisson1`).
- `outcome="counts that vary a lot", spread_power=1`: NB1 (statsmodels `NegativeBinomialP(p=1)`); any other power is
  statsmodels' p, and `spread_power=2` is the usual negative binomial (R `MASS::glm.nb()`).
- `outcome="counts above zero"` and `"counts above zero that vary a lot"`: zero-truncated Poisson and negative
  binomial regression for counts that cannot be 0 (statsmodels `TruncatedLFPoisson`, `TruncatedLFNegativeBinomialP`;
  R VGAM `pospoisson`, `posnegbinomial`).
- `outcome="counts with many zeros and any spread"`: zero-inflated generalised Poisson regression (statsmodels
  `ZeroInflatedGeneralizedPoisson(p=1)`, the generalised Poisson above with an extra-zeros part), with
  `zero_part_using=`.
- `matched_by=` also works with `outcome="counts"` (conditional Poisson, statsmodels `ConditionalPoisson`; the same
  effects as R `glm(family = poisson)` with one level per set) and `outcome="groups"` (conditional multinomial logit,
  statsmodels `ConditionalMNLogit`, for sets of up to 8 rows: it goes through every ordering of a set's rows).
- `sdata.help()` for Tweedie, InverseGaussian, GeneralizedPoisson, NegativeBinomialP, the truncated and zero-inflated
  generalised models, ConditionalPoisson and Power names the word; the hand-overs for the Cauchy, LogLog, LogC,
  InverseSquared and nbinom links and ConditionalMNLogit name the word that fits them now.

### Added: statsmodels batch 5, approved by Manish on 2026-12-03

Robust, multivariate and kernel methods (design_evidence_private/statsmodels_names_2026-12-02.md, batch 5). Each
result comes from statsmodels, checked against R where R has the same method. Tests: tests/test_statsmodels_batch5.py.

- `table.find_correlation_between("x1", "x2", "x3", show="covariance", giving_outliers_less_weight=True)`: a robust
  covariance table that a few outliers pull less, the minimum covariance determinant (statsmodels `CovDetMCD`, its own
  defaults, reweighted). It has the shape of R `robustbase::covMcd(nsamp = "deterministic")`; its size differs by one
  factor (statsmodels corrects for the rows left out with the chi-square share, R with the share kept). For experts,
  the field terms `"MCD"` (the same as True), `"S"` (`CovDetS`), `"MM"` (`CovDetMM`) and `"M"` (`CovM`, which stops
  with a message when it does not settle from its own start).
- `table.explain("marks", using=["hours"], giving_outliers_less_weight="MM")`: the MM-estimator, robust regression that
  also resists unusual values in the using= columns (statsmodels `RLMDetSMM`, as R `robustbase::lmrob()`, which starts
  from random subsets: the effects agree to about 3 digits); `"S"` the S-estimator (`RLMDetS`, with the subset size
  that `RLMDetSMM` uses); `"M"` is the same as True (Huber, as before).
- `table.find_summary_of("marks", show=["huber scale"])`: Huber's proposal 2 scale (statsmodels
  `robust.scale.huber()`, as R `MASS::hubers()$s`); it works in `find_interval_of(summary=)` too.
- `table.fit_distribution_to(["east", "north"], "kernel density")`: the kernel density of the columns together
  (statsmodels `KDEMultivariate`, normal-reference bandwidths, its default); `given="hours"` gives the density for each
  value of hours (statsmodels `KDEMultivariateConditional`, with the same bandwidth rule). These answer
  `find_density_at({"east": 4, "north": 7})` and `find_chance_that_value(is_at_most={...})`; the words that need one
  column (percentiles, the average ...) say so. `smoothness=` sets the bandwidths, also for one column (SciPy
  `gaussian_kde` with that bandwidth, as R `density(x, bw =)`).
- `window_shape="gamma"` with `smoothness=` on a one-column kernel density: Chen's gamma kernel for values of 0 or
  more, which puts no density below 0 (statsmodels `pdf_kernel_asym` and `cdf_kernel_asym`).
- `table.add_smoothed_column("days_smoothed", from_column="days", test_method="kernel", sorted_by="age")`: kernel
  regression, a weighted average of nearby values, nearer counting more (statsmodels `KernelReg`: local linear, the
  bandwidth by least-squares cross-validation, its defaults), for any number column as x, with repeats allowed.
- `table.compare_spreads_of(["x1", "x2", "x3"], against="no links")` (no groups): a test of the covariance matrix of
  the columns, statsmodels `test_cov_diagonal` (as R `psych::cortest.bartlett()`); `against="same spread and no links"`
  (`test_cov_spherical`, the statistic of R `mauchly.test()`, whose p-value adds Box's second-order term),
  `against=[["x1", "x2"], ["x3"]]` (no links between those blocks, `test_cov_blockdiagonal`) and `against=` a grid
  (that covariance matrix, `test_cov`).
- `table.compare_average_to(["marks", "hours"], [60, 5])` adds the interval of each average to Hotelling's test
  ("average of marks 95 % CI low" and "high", statsmodels `confint_mvmean`, as R `t.test()`), and takes `interval=`.
- `sdata.help()` for CovDetMCD, CovDetS, CovDetMM, CovM, RLMDetS, RLMDetSMM, lmrob, hubers, KDEMultivariate,
  KDEMultivariateConditional, KernelReg, the test_cov tests and confint_mvmean names the word; the hand-overs for
  HuberScale, hubers_scale, pdf_kernel_asym, cdf_kernel_asym and confint_mvmean_fromstats name the word that does the
  job from a table.
- Not added: `censored_by=` with `test_method="kernel"` (statsmodels `KernelCensoredReg`), because statsmodels 0.15's
  KernelCensoredReg stops with an error when there is one x column, the only case of add_smoothed_column.

### Added: statsmodels batch 6, approved by Manish on 2026-12-03

Equivalence, power and rates (design_evidence_private/statsmodels_names_2026-12-02.md, batch 6). Each result comes
from statsmodels, checked against R where R has the same method. Tests: tests/test_statsmodels_batch6.py.

- `table.compare_percent_to("passed", value="yes", percent=50, same_within=10)`: is the percent the same as 50 %
  within 10 percentage points (or `same_within=[-5, 10]`)? Two one-sided exact binomial tests (statsmodels
  `binom_tost`, as two R `binom.test()`), judged by the 90 % exact interval; the answer is one of three, as on the
  other `same_within=` words. `p_value_by="formula"` gives the z-tests (statsmodels `proportions_ztost`, each with the
  variance at its margin, as R `prop.test(correct = FALSE)`) with the Wilson interval.
- `table.compare_percent_to(..., p_value_by="formula")` without `same_within=`: the z-test of one percent (statsmodels
  `proportions_ztest` with the variance at the percent tested, as R `prop.test(correct = FALSE)`); the exact binomial
  test stays the default.
- `sdata.find_how_many_needed(for_test="compare_percent_to", percents=[50], same_within=10)`: the number needed for
  that equivalence test (statsmodels `power_binom_tost`; `test_method="z"` `power_ztost_prop`).
- `sdata.find_how_many_needed(for_test="compare_rates", rates=[0.3, 0.2], time=1)`: two rates, the test of their
  ratio (statsmodels `power_poisson_ratio_2indep`); `same_within=1.25` their equivalence
  (`power_equivalence_poisson_2indep`); `outcome="counts that vary a lot", extra_spread=0.5` negative binomial counts
  (`power_negbin_ratio_2indep`, `power_equivalence_neginb_2indep`); `rates=[0.3], difference=0.1` the test of the
  difference of the rates (`power_poisson_diff_2indep`).
- statsmodels gives these four powers at a number, not the number needed: simplydata asks the power at each whole
  number and gives the first that reaches `power=` (up to 1,000,000 a group). `find_chance_of_finding()` takes the
  same options.
- `table.compare_averages_of("marks", for_each_group_in="class", same_within=0.5)` with 3 or more groups: Wellek's
  equivalence test of the averages (statsmodels `equivalence_oneway(margin_type="wellek")`, on Welch's ANOVA, or the
  usual one with `test_method="anova"`). The margin is Wellek's psi, in standard deviations; above 1 stops and says
  so. The effect size is Wellek's psi squared. With 2 groups `same_within=` keeps its meaning (the data's units).
- `table.compare_spreads_of("marks", for_each_group_in="class", same_within=0.5)`: Wellek's equivalence test of the
  spreads (statsmodels `equivalence_scale_oneway` with its defaults, the margin through `wellek_to_f2`).
- `sdata.find_how_many_needed(for_test="compare_averages", groups=3, same_within=0.5)`: power of Wellek's test
  (statsmodels `power_equivalence_oneway`); `effect_size=` is the Cohen's f you expect.
- `sdata.find_how_many_needed(for_test="compare_counts", percents=[30, 15], test_method="cohen's h")` and
  `test_method="z"` (averages with a known spread): statsmodels `NormalIndPower`, as R `pwr.2p.test()` and
  `pwr.norm.test()`.
- `sdata.help()` for proportions_ztest and NormalIndPower now names these words (they pointed elsewhere); binom_tost,
  proportions_ztost, equivalence_oneway, equivalence_scale_oneway and the power functions name their word; the hand-over
  call of simulate_power_equivalence_oneway gives the four groups statsmodels draws.
- Not added: the simulated power of Wellek's test (statsmodels `simulate_power_equivalence_oneway` draws exactly four
  groups and is marked experimental); it stays a hand-over, and the formula gives the power for any number of groups.

### Added: statsmodels batch 7, approved by Manish on 2026-12-03

GEE working correlations and ordinal GEE (design_evidence_private/statsmodels_names_2026-12-02.md, batch 7). Each
result comes from statsmodels, checked against R where an R package simplydata uses has the same method. Tests:
tests/test_statsmodels_batch7.py.

- `table.explain("marks", using=["hours"], grouped_by="school", effects="for the whole population",
  within_groups="each pair its own")`: each pair of positions in a group gets its own correlation (statsmodels GEE
  with `Unstructured()`, `time=` the position of each row in its group, the rows in table order); "unstructured"
  works too. R geepack's `corstr = "unstructured"` scales every pair by one common variance, statsmodels by the
  variance of each position, so their numbers differ a little; the printout says so.
- `within_groups="by gap in time"` with `rows_back=2`: one correlation for each gap between the rows of a group, up
  to 2 rows apart, 0 beyond (statsmodels `Stationary(max_lag=2, grid=True)`); `rows_back=` is 1 unless given
  (statsmodels' own default), and the printout says it. "stationary" works too.
- `grouped_by=["school", "class"]` with `effects="for the whole population"`: GEE with classes inside schools
  (statsmodels `Nested()`); the printout gives its variance between schools, between classes inside them and within.
- `outcome="ordered groups"` with `grouped_by=` and `effects="for the whole population"`: ordinal GEE (statsmodels
  `OrdinalGEE`), the same rows as the ordered groups without groups (odds ratios, then the cut-points on R polr's
  scale). `within_groups="alike"` (the default) is one global odds ratio for every pair of rows in a group
  (`GlobalOddsRatio("ordinal")`), `"independent"` is `OrdinalIndependence` (the estimates of R `MASS::polr()`).
- `sdata.help()` for Unstructured, Stationary, Nested, OrdinalGEE, ordinal_gee, GlobalOddsRatio and
  OrdinalIndependence names the word; max_lag points to `rows_back=`; Equivalence (classes of pairs you define) stays
  a hand-over.
- Not added: `outcome="groups"` with GEE. statsmodels 0.15 `NominalGEE` solves with a derivative that leaves out the
  links between the groups (`mean_deriv`), so its estimates are not the multinomial ones and its robust standard
  errors are too small (less than half the right size on geepack's koch data). explain() stops and says so; the
  hand-over names it.

### Added and fixed: follow-ups to the statsmodels words (owner's standing approval of 2026-12-03)

No new words or option names: each option is one a sibling already has, with the same values. Each result comes from
the package named. Tests: tests/test_statsmodels_followups.py.

- `table.explain(..., outcome="ordered groups", interval=90)` sets the level of the Wald intervals of the odds
  ratios, without groups (statsmodels OrderedModel `conf_int(alpha=)`, as R `confint.default(polr, level = 0.9)`)
  and with GEE (statsmodels OrdinalGEE, `GEEResults.conf_int(alpha=)`). The cut-points stay log-odds on polr's scale.
  Before, `interval=` was refused there.
- `table.compare_percent_to("passed", value="yes", percent=50, interval=90)` sets the level of the interval it
  shows, the one `interval_by=` chooses (exact Clopper-Pearson by default, Wilson or Agresti-Coull: SciPy
  `proportion_ci(confidence_level=)` and statsmodels `proportion_confint(alpha=)`, as R
  `binom.test(conf.level = 0.9)` and `prop.test(correct = FALSE, conf.level = 0.9)`), with the columns "percent 90 %
  CI low" and "... high", as `find_percent_of_rows_where(interval=)`. With `same_within=` it says that the interval is
  the one that goes with the tests.
- `effects=` on `add_predicted_column`, `check_model_of` and `compare_models`, with explain's values. With
  `grouped_by=` and `effects="for the whole population"` the model is explain's GEE (`within_groups="alike"`):
  `add_predicted_column` adds statsmodels GEE's fitted values, the average for the whole population (with
  `show="residuals"` what is left over); `check_model_of` draws what R geepack `plot.geeglm()` draws, the Pearson
  residuals against the fitted values with a LOWESS line (statsmodels GEE `resid_pearson`); `compare_models` tests
  the extra columns with the generalised score test of statsmodels `GEE.compare_score_test()` and prints no AIC or
  BIC (GEE has no likelihood). Two models where neither holds the other, a list of models or
  `check_on_left_out_rows=` stop with the reason and a call to copy.
- The refusal of `weights=` with `grouped_by=` names the parent of the route: statsmodels GEE with
  `effects="for the whole population"`, R lme4 for yes/no, counts, own slopes, Satterthwaite tests and crossed
  groups, and statsmodels MixedLM for the plain mixed model of numbers (before, it named lme4 for all three); it ends
  with a call to copy.
- `grouped_by=` with three columns and `outcome="ordered groups"` without `in_order=` end with the whole call to
  copy, written with your columns (the groups in sorted order, to put in the right order).
- `outcome="groups"` with GEE stays refused (statsmodels NominalGEE's standard errors are wrong); its message now
  also gives the multinomial model without `grouped_by=` as a call to copy, and says that `robust_errors=` does not go
  with `outcome="groups"`, so its standard errors take every row as independent.

### Added and checked: finishing the statsmodels work (2026-12-03)

From the re-audit of 2026-12-03 (coverage_statsmodels_judged.csv). Tests: tests/test_statsmodels_finish.py and the
dev checks of each underneath entry (tests/test_underneath.py runs them all).

- The same underneath: 74 new entries in `src/simplydata/_underneath/statsmodels_batches.py`, one for each new word,
  option and option value of statsmodels batches 1 to 7 and the follow-ups, keyed as their cases in
  `validation/cases_statsmodels_1.py` to `_7.py`; each runs the word on a practice table next to the statsmodels (or
  R) call it makes. `sdata.cite`, the manual's grey boxes and the reliability report now see them: 1435 entries, 718
  of the 749 words. `table.find_likely_values_below_limit_of` has its entry and its docs/make_manual.py line.
- Reliability study: 3 cases on real data, `find_likely_values_below_limit_of` on the US EPA manganese samples (read
  from R EnvStats, against statsmodels `impute_ros`), and `effects="for the whole population"` on
  `add_predicted_column` and `compare_models` on geepack's ohio (statsmodels GEE `fittedvalues` and
  `compare_score_test()`); 1635 cases, 109 datasets.
- `sdata.help` leads with the word: Cauchy, LogC, LogLog, InverseSquared (and their lowercase names), nbinom,
  ConditionalMNLogit, corr_normal_scores, corr_quadrant, lagmat, lagmat2ds, pdf_kernel_asym and cdf_kernel_asym name
  the word first, then the statsmodels call. 67 names with no pointer now lead to the word that does the job, among
  them conditional_poisson, cov_hc0 to cov_hc3 (`robust_errors="HC0"` ...), cov_white_simple (HC1, its default),
  cov_cluster, probit, cloglog, Gamma, mnlogit, anova_oneway (Welch's ANOVA), test_scale_oneway (equal to
  `method="equal", trim_frac_mean=0`), etest_poisson_2indep (equal to `method="wald"`), pacf_yw (equal to
  `method="mle"`) and the power functions; each says where statsmodels' own default differs.
- The z-test of `compare_average_to(test_method="z", standard_deviation=)` was checked: its statistic, p-value and
  interval come from the normal curve (R BSDA::z.test()), equal to scipy.stats.norm and to statsmodels ztest on data
  scaled to the known spread, two-sided, one-sided and with interval=90. No change.
- CI installs the R packages fitdistrplus, statmod and VGAM (tests/conftest.py and tests.yml), so the R checks of
  batches 1 and 4 run there too; they are listed among the R packages used only to check (23 now). NADA is archived on
  CRAN and stays out.

### Fixed: the owner's four checks on the statsmodels words of batches 6 and 7 (2026-12-03)

Chain sweep, reflex check, statsmodels walk-through and real-program replay of the new words. Tests:
tests/test_statsmodels_checks.py.

- GEE with `within_groups="each pair its own"` or `"by gap in time"`, GEE with groups inside groups and ordinal GEE
  stop with the reason and a call to copy when statsmodels cannot estimate the working correlation (for example a
  table sorted so that the rows of each group lose their order); before, statsmodels gave NaN without a word, or a
  raw LinAlgError or ValueError.
- Ordinal GEE says that statsmodels' global odds ratio follows the row order (it counts each pair of rows one way
  round), so another order gives a slightly different odds ratio.
- `within_groups="nested"`, `"m-dependent"` and `"global odds ratio"` say what they are in simplydata (a list in
  `grouped_by=`, `"by gap in time"` with `rows_back=`, `"alike"` with ordered groups), with a call to copy;
  `within_groups=` without `effects="for the whole population"`, `extra_spread=` without its outcome and a misspelt
  `test_method="cohen's h"` now end with a call to copy; the refusal of `compare_spreads_of([...], same_within=)`
  writes one column in its call (it wrote the list as text).
- R and statsmodels names lead to the word: ordgee, ordLORgee, nomLORgee, Exchangeable, Autoregressive, Independence,
  power.prop.test, tost and TOSTone; so do the options dep_data= (explain), margin=, low=, upp= and prop_var=
  (compare_percent_to), and the words a programmer guesses (explain_with_gee, fit_gee, explain_ordered,
  check_percent_is_within, find_power_of).

### Fixed: ordered groups on the fast engine (2026-12-03)

- `table.explain(..., outcome="ordered groups")` on the fast engine (Polars) stopped: the cut-point rows have no
  statistic name, which became a NaN in a text column. It is now an empty cell, as on the pandas engine.

### Fixed: the owner's four checks on the statsmodels words of batches 1-5 (2026-12-03)

Chain sweep, reflex check, statsmodels walk-through and real-program replay of the new words. Tests:
tests/test_statsmodels_checks.py.

- `sdata.help("KernelCensoredReg")` wrote a call with one x column, which statsmodels 0.15 stops on; the call now
  gives it two ("age" and "died") and runs, and the pointer says that one x column without censoring is
  `add_smoothed_column(..., test_method="kernel")`.
- `table.add_previous_value_column("next", from_column="visitors", rows_ahead=[1, 2])`: a list of rows ahead gives
  one column for each number, "next_1" and "next_2", as its opposite `rows_back=[1, 2]` does (pandas and Polars
  shift(-k)); before, a list was refused.
- R names lead to the word: `ad.test`, `glm.nb`, `ca.jo` and `mauchly.test`; so do the words a programmer guesses
  for the new jobs (`fit_kernel_density_to`, `add_lagged_column`, `add_lag_columns`, `check_cointegration_of`,
  `find_huber_scale_of`, `find_robust_covariance_of`, `find_canonical_correlation_between`).
- The "leave out ..." refusals of the new routes (kernel smoothing, explain with sorted_by= and rows_back=, a list
  to explain, split_gap_between=, the outcomes of batch 4, compare_average_to with a list, two lists of columns,
  forecast with a list, add_rolling_column(show="slope")) end with a call to copy, written with your own columns.
- `add_smoothed_column(..., test_method="kernel", smoothness=5)`: smoothness= is the bandwidth, statsmodels
  `KernelReg(bw=[5])`, in the units of sorted_by=, as on the kernel density; the printout says it. Before, it was
  refused.
- `explain(..., interval=90)` and `robust_errors=` on the outcomes of batch 4 ("positive numbers or zero", "positive
  numbers with a long tail", "counts with any spread", `spread_power=` on "counts that vary a lot", "counts above
  zero", "counts above zero that vary a lot", "counts with many zeros and any spread"): the intervals at that level
  (statsmodels `conf_int(alpha=)`), `robust_errors=True` statsmodels' sandwich for these models (`cov_type="HC0"`; asked
  for HC1 to HC3 it gives the same numbers, so those stop and say so) and `robust_errors="school"` cluster-robust
  errors (`cov_type="cluster"`). Newey-West and two-way errors stay least squares only, and say so.
- `explain(["marks", "hours"], using=["sleep"], interval=90)`: the intervals of statsmodels MultivariateLS at that
  level; robust_errors= stops and says that MultivariateLS has no sandwich errors.
- `find_correlation_between(..., show="covariance", giving_outliers_less_weight="M")` says that statsmodels CovM works
  with its own default method="S", so on some data "M" and "S" give the same covariances.
- `explain(..., outcome="numbers with a log link")` (and other spellings asking for a log link on numbers) points to
  `outcome="positive numbers"`, the Gamma GLM with a log link, with a call to copy, and to statsmodels' Gaussian GLM
  with a log link for the exact model; before, the did-you-mean offered the inverse Gaussian.
- `find_correlation_between("hours", "sleep", test_method="normal scores" | "signs around median",
  for_each_group_in="class")`: statsmodels corr_normal_scores or corr_quadrant on each group's rows, one row per group
  ("class", "column 1", "column 2", "method", "r", "rows").
- `check_steady_over_time(["price_a", "price_b"], sorted_by="day", for_each_group_in="region")`: the Engle-Granger
  test (statsmodels coint) for each group, one row per group with the group column first, as the one-column form.

- `explain(..., outcome="yes or no", link="cauchit", robust_errors=True)` (and "log-log", "log of one minus", and
  "negative binomial" on counts that vary a lot): statsmodels GLM's own sandwich, `cov_type="HC0"`, and
  `robust_errors="school"` `cov_type="cluster"`; `interval=90` gives the intervals at that level (`conf_int(alpha=)`).
  statsmodels builds the sandwich on the observed Hessian, R `sandwich::vcovHC` on the expected information, so for
  these links the two differ a little (the meat is the same). Before, robust_errors= was refused with these links.
  `interval_by="profile"` stays refused and says why: statsmodels GLM has Wald intervals only.
- `explain(..., split_gap_between="breakfast", interval=90)` stays refused, and now says why: statsmodels
  `OaxacaBlinder.two_fold(std=True)` gives bootstrap standard errors only, not an interval at a level.

### Changed: reflex sweep names, approved by Manish on 2026-12-02 (check your code)

Names a Python programmer guesses from a sibling or an opposite word. Old spellings keep working for one release and
print a one-line note with the new name. Tests: tests/test_reflex_names.py.

- Every model result calls the plain number for each term **"estimate"**, as fit_curve, combine_studies and
  draw_forest_plot already did: `explain` (also its Bayesian, lasso and check_model_of rows) gave "effect", and
  "effect (logit scale)" is now "estimate (logit scale)". "odds ratio", "rate ratio", "risk ratio" and "ratio of
  averages" stay, because they say what the number is; the printed sentences still say "effect". Asking for the old
  column ("effect") says its new name. `chart.draw_forest_plot()` now reads the "95 % CI low" and "95 % CI high"
  columns next to the estimate, so `sdata.chart(table.explain(...)).draw_forest_plot(y="term")` works.
- `table.fit_line()` gives one row per term, "(intercept)" and the x column, with fit_curve's columns ("term",
  "estimate", "standard error", "statistic name", "statistic", "degrees of freedom", "p-value", "95 % CI low",
  "95 % CI high", "R squared", "rows"), as `fit_curve(of_degree=1)` (statsmodels, so the intercept now has its t and
  p-value too); before it gave one wide row ("slope", "slope 95 % CI low", "intercept" ...). The other lines
  (test_method="theil-sen", "siegel", "standardised major axis", "major axis", "deming", "passing-bablok") give the
  same shape, with what their parent gives; with `for_each_group_in=` there are two rows per group. `with_bends=`
  gives one row per term too ("(intercept)", "bend 1", "slope 1", "slope 2" ..., with "Davies p-value" on each row),
  and `changes_at=` the rows "(intercept)", "slope before", "level change", "slope change" and "slope after" (owner
  decision 2026-12-02). The printed sentences are unchanged.
- `table.compare_averages_of([...], for_each_group_in=)` (a MANOVA) gives the one-column test's columns: "test"
  ("MANOVA"), "what it compares", "statistic name" (Pillai's trace, Wilks' lambda, Hotelling-Lawley trace, Roy's
  greatest root, the four rows of statsmodels), "statistic", **"approximate F"** (the F that the p-value comes from;
  it was "F"), "degrees of freedom 1", "degrees of freedom 2", "p-value", "effect size name" and "effect size"
  (partial eta-squared from Pillai's trace, R effectsize::eta_squared() on stats::manova(); empty with a note
  without R). The "term" column, which only repeated the statistic name, is gone.
- `chart.animate(over=, build_up=True)` is the new name of `keep=True` (each picture keeps the values before it), so
  that keep= always means "which ones stay". keep= still works.
- **how_many=** on every "how many rows" word: `keep_first_rows`, `keep_last_rows`, `keep_random_rows`,
  `keep_biggest_rows`, `keep_smallest_rows`, `show_first_rows` and `show_last_rows` (tables and grids), as
  `keep_first_numbers(how_many=)`. n= and rows= still work; a number without a name works as before.
- New on numbers: `numbers.find_most_common()`, `numbers.find_summary(show=)`, `numbers.count_different_values()`
  and `numbers.find_interval(summary=, interval=)`, the table words without "_of"/"_in" (as find_average_of became
  find_average), with the same parents. `numbers.find_mode` and `numbers.find_range` point to them.
- The chart show_/hide_ words come in pairs: new `show_frame()` (also `show_frame("top", "right")`, matplotlib
  spines set_visible(True)), `show_ticks_x()`, `show_ticks_y()`, `show_colour_bar()`, `hide_small_ticks_x()`,
  `hide_small_ticks_y()` and `hide_counts_on_colour_bar()`, so a word can be taken back without `undo()`.
- `chart.use_scale_x("even")` (and `use_scale_y`) is the ordinary, evenly spaced scale: it takes back
  `use_log_scale_x()` or another scale. "linear" (matplotlib's and ggplot's name) works too, with a note.
- `table.remove_biggest_rows(how_many, by=)` and `table.remove_smallest_rows(how_many, by=)` (with
  `for_each_group_in=`), the opposites of `keep_biggest_rows` and `keep_smallest_rows`: the rows those words keep go,
  the rest keep their order. `remove_random_rows` points to `keep_random_rows`.
- `table.fit_formula()` gives one row per letter, the columns of fit_curve: "term" (the letter), "estimate",
  "standard error", "statistic name" ("t"), "statistic", "degrees of freedom", "p-value", "95 % CI low",
  "95 % CI high", then the fit's own columns on each row ("R squared", "residual standard error", "AIC", "rows",
  "converged", "method", "formula", "note"). Before it gave one wide row ("a", "standard error of a", "t of a" ...).
  `add_predicted_column(..., using=fit)` and `known=fit` read the new shape.
- `chart.write_small_title_under_title("...")`: a smaller line between the title and the chart (a subtitle, as
  ggplot2 labs(subtitle=)); `write_subtitle` points to it. `chart.hide_title()` takes the title away, also one a
  draw_ word wrote by itself; `write_title_on_top()` brings one back.
- New `numbers.find_correlation_with(other_numbers, test_method=, show=)`, the numbers version of
  `table.find_correlation_between` (SciPy pearsonr, spearmanr, kendalltau), the numbers paired by position.
- New `numbers.turn_into_z_scores()` (SciPy zscore(ddof=1), as R scale()) and `numbers.turn_into_ranks(biggest_first=,
  when_tied=)` (pandas rank), the numbers versions of `add_z_score_column` and `add_rank_column`; `undo()` works.
- `distribution.find_middle_range(interval=95)`: interval= is the level, as everywhere else; percent= still works.
- The system words start with a verb: `find_step_response`, `find_impulse_response`, `find_frequency_response`,
  `find_response_to`, `find_poles`, `find_zeros`, `check_if_stable`, `find_steady_gain`, `turn_into_steps`,
  `feed_into` (was `then`), `add_feedback` (was `with_feedback`), `turn_into_table` and `draw_chart`. The old names
  still work, with a note; `add` and `move_poles_to` stay.
- `table.check_random_order(...)` is the runs test's name again: `check_if_` words answer True or False, and the
  runs test gives a table, as `check_steady_over_time`. `check_if_random_order` still works, with a note.
- `numbers.take_sin`, `take_cos` and `take_tan` take `full_turn=` (360 or "degrees", "radians", 24 for hours ...),
  as `draw_polar` and `find_average_direction_of`; `degrees=True` still works. `grid.find_angles_to` takes
  `full_turn="radians"` (`in_radians=True` still works). The defaults are unchanged (radians for the take_ words,
  degrees for find_angles_to).
- `chart.use_colour_scale(..., log_scale=True)` (also `log_scale="both signs"`), as the other chart words; `log=`
  still works.
- `numbers.take_fourier_transform(inverse=True)` points to `sdata.find_inverse_fourier_transform(table)` (the
  transform gives a table), and `sdata.find_inverse_cosine_transform` points to
  `numbers.take_cosine_transform(inverse=True)`.
- `find_rate_of`, `find_agreement_between`, `find_limits_of_agreement` and `find_reliability_of`: the noun words start
  with find_, as their siblings; `rate_of`, `agreement_between`, `limits_of_agreement` and `reliability_of` still work.
- New `redo()` on tables, charts, numbers, grids, blocks, formulas and exact grids: it puts back what the last
  `undo()` took back, as in every editor. A new step after `undo()` leaves nothing to redo, and redo() says so.
- `curve.find_slope_curve` and `curve.find_area_curve` point to `turn_into_slope_curve()` and `turn_into_area_curve()`;
  `formula.turn_into_slope_formula` and `turn_into_area_formula` point to `find_slope_formula()` and
  `find_area_formula()`.
- `numbers.turn_into_log_odds()` is the new name of `take_log_odds()`, so it pairs with `turn_into_chances()`;
  `take_log_odds` still works.

### Fixed: faults found by the re-measure (2026-12-02)
- `sdata.table({"date": a_one_column_table, ...})` uses that table's column; the cells were `{'date': ...}`. A table with several columns stops and shows `get_column(...)`.
- `use_scale_x("square root")` on an axis of words names its own word in the message, not the log scale.
- `table.explain(..., using=["class"], table_of_tests="type 2")` with one column stopped with a raw `TypeError` when R was on: R effectsize names its column `Eta2` (not `Eta2_partial`) for one term; the value is now read from whichever column R gives.
- A "column not found" stop suggests the column written with other capitals, spaces or underscores: "nmds 1" gives `Did you mean "NMDS1"?`.

### Fixed: faults found by the exercise-book pilot (2026-12-02)
- `table.find_total_of("sales", for_each_group_in="shop", every="month")` (and the other words with `every=`) on a table with a date column outside `for_each_group_in=` now names that column first, with code to copy: `for_each_group_in=["shop", "date"], every="month"`. The message led with `turn_into_dates("shop")`, as if "shop" held dates.
- `rename_column`, `add_column`, `add_group_column(cut_at=...)`, `add_column_with_part_of_date`, `spread_into_columns` and `remove_extra_spaces_in` now say what they did in one short sentence, as their siblings do ("Renamed "marks" to "score".", "Added the column "half"; the table now has 7 columns.", "Replaced the column ..." when the name was taken). `with sdata.hide_answer_lines():` still hides them. `keep_columns` and `remove_columns` with plain names stay quiet (tests/test_table_positions.py asserts it).

### Fixed: what a programmer expects from a sibling word (reflex sweep, letter b, 2026-12-02)

Tests: tests/test_reflex_b.py.

- **Names guessed from a sibling or an opposite point to the word**: `table.add_cumulative_column`,
  `add_percent_column`, `add_percentile_column`, `remove_first_rows`, `remove_last_rows`, `join_columns`,
  `chart.draw_scatter`, `set_limits_x`, `set_limits_y`, `numbers.remove_first_numbers`, `remove_last_numbers` and
  `numbers.as_list` give "In simplydata this is ..." with code to copy.
- **Defaults said out loud**: `sort_by` says the order and that empty cells go last; `add_rank_column` says that
  place 1 is the biggest and how ties share; `fill_empty_cells_in(with_the="average")` (and `"median"`) says the
  value used; `remove_duplicate_rows` says the first copy stayed; `keep_random_rows` and `keep_random_numbers`
  say that the pick changes each run without `with_seed=`.
- **`numbers.show_as_fraction()` gives back the numbers**, unchanged, as `show_first_numbers()` does, so a chain
  goes on.
- **`numbers.take_function(order=1)` with an option but no function name stops** with an example, instead of
  printing the list of functions and leaving the option unused.
- **`for_each_group_in=` where the siblings take it**: `show_first_rows` and `show_last_rows` show (and give back)
  the rows `keep_first_rows` / `keep_last_rows` keep in each group (pandas `groupby().head()` / `tail()`);
  `remove_rows_by_position` removes the positions counted inside each group, the opposite of
  `keep_rows_by_position(for_each_group_in=)`; `add_group_column(into_equal_groups=` or `into_equal_steps=)` cuts
  each group on its own (pandas `groupby().transform(pd.qcut)` / `pd.cut`).
- **`grid.find_average(over=...)`** (and the other grid summaries) point to `in_each="column"` or `in_each="row"`.
- **A list where one column was taken**: `keep_biggest_rows` and `keep_smallest_rows` take `by=["marks", "hours"]`,
  the next column breaking ties (pandas `nlargest(n, columns=[...])` / `nsmallest`);
  `show_rows_with_outliers` and `remove_rows_with_outliers` take a list of columns, a row counting when any of them
  is an outlier, each column judged on its own limits.
- **`chart.draw_sticks(transparency=0.5)`** makes the sticks and their dots see-through, as the other `draw_` words do.
- **`sideways=True` on `draw_boxes`, `draw_violins` and `draw_histogram`** lays them down, as on `draw_bars`:
  seaborn's own boxes, violins and histogram bars, drawn with `orient="h"` (histplot `y=`).
- **`transparency=` on `draw_curve`, `draw_smooth_line`, `draw_event_lines`, `draw_forest_plot`, `draw_funnel_plot`,
  `fit_line`, `fit_curve`, `fit_formula`, `fit_distribution` and `fit_dose_response`**, as on the other `draw_` words
  (matplotlib alpha = 1 - transparency on the lines, curves and marks they draw).
- **`with_confidence_band=True` on `fit_curve` and `fit_dose_response`**, as on `fit_line`: the 95 % band of
  statsmodels `get_prediction()` (the same as R `predict(lm(y ~ poly(x, 2, raw = TRUE)), interval = "confidence")`)
  and of R drc `predict(interval = "confidence")`. `fit_formula` and `fit_distribution` point to the table words with
  intervals instead, because R `predict()` of `nls()` and `MASS::fitdistr()` give no band.
- **`colour="red"` on `draw_qq_dots`, `draw_lag_dots`, `draw_peak_dots`, `draw_difference_dots` and `draw_forecast`**:
  one colour, as on the other `draw_` words (their groups keep coming from `for_each_group_in=`, `rows_back=` or the
  lines before them). `draw_hexagon_bins(colour=)` points to `chart.use_colour_scale(...)`: a hexagon's colour is its
  count.
- **`table.show_differences_from(other)` gives back the differing cells** as a table (row, column, this, other; every
  cell, as pandas `compare()` gives them), and an empty table with those columns when no cell differs (owner
  decision 2026-12-02). Tables that cannot be compared cell by cell still give back None.
- **`chart.draw_count_bars(x="fruit", show="percent")` draws percents instead of counts**, with the same `show=`
  option as `draw_histogram`: percent of the whole table (all bars together make 100 %, also with `colour=`), drawn by
  seaborn `countplot(stat="percent")`; the y axis says percent (owner decision 2026-12-02). Counts stay the default.
- **Charts with colours and `show="percent"` now show shares of the whole table**: `draw_histogram(colour=...,
  show="percent")` (also `side_by_side=True` and `back_to_back=True`) gives percents of all the rows, so all the
  groups' bars together make 100 %, as seaborn `histplot(stat="percent")` with its default `common_norm=True` (owner
  decision 2026-12-02). Before, each group made 100 % on its own. Without `colour=` nothing changes;
  `show="density"` still works each group out on its own.

### Fixed: reflex sweep, part a (2026-12-02)

What a Python programmer guesses from one word now works on its sibling words too. Tests: tests/test_reflex_a.py.

- `test_method=` values are read without regard to capitals in `find_correlation_between` and
  `compare_averages_of` (`test_method="Pearson"`, `test_method="ANOVA"`), as in `compare_spreads_of`.
- Pointers for the `find_` names guessed by analogy: `find_minimum_of` and `find_maximum_of` point to
  `find_smallest_of` and `find_biggest_of`; `find_first_of` and `find_last_of` to
  `find_summary_of(show=["first"])` and `keep_first_rows(1, for_each_group_in=)`; `find_skewness_of`,
  `find_kurtosis_of`, `find_standard_error_of`, `find_quartiles_of`, `find_interquartile_range_of` and
  `find_coefficient_of_variation_of` to `find_summary_of(show=[...])`.
- `compare_averages_of("marks", for_each_group_in=["class", "subject"])` now points to the two-way ANOVA:
  `table.explain("marks", using=["class", "subject"], table_of_tests="type 2")`.
- `find_standard_deviation_of` and `numbers.find_standard_deviation` say they divide by n - 1 (NumPy `std()`
  divides by n); `find_percentile_of` and `numbers.find_percentile` say they use the linear rule between two values.
- `with_totals=True` now works with `across=` on `find_median_of`, `find_smallest_of`, `find_biggest_of`,
  `find_standard_deviation_of` and `find_percentile_of`, as on `find_average_of` (pandas
  `pivot_table(margins=True)`).
- `find_total_of(weights=)` gives the weighted total, each value times its weight added up (statsmodels
  `DescrStatsW.sum`, as R `sum(x * w)`), as `find_average_of(weights=)` gives the weighted average.
- `table.fit_line(for_each_group_in=)` fits the least-squares line of each group, one row per group, as
  `fit_curve(for_each_group_in=)` does (R `lm()` on each group).
- `find_percent_of_rows_where(interval=90)` sets the level of the interval of each percent, as
  `find_average_of(interval=)` does (95 by default); the result columns follow it ("percent 90 % CI low").
- `count_different_values_in(across=)` gives a cross table, one column per value of `across=`, as the other
  `find_` words do (pandas `pivot_table(aggfunc="nunique")`).
- With no column, `find_median_of()`, `find_smallest_of()`, `find_biggest_of()`, `find_standard_deviation_of()`
  and `find_percentile_of(90)` work on every number column, as `find_average_of()` and `find_total_of()` do (pandas
  `df.median(numeric_only=True)` and so on); `for_each_group_in=` works too. Owner's decision 2026-12-02 (rank 4).
- `find_summary_of(for_each_group_in=)` puts the group column(s) first, then `"column"`, then the measures
  (`["class", "column", "average", ...]`), as every grouped result. Owner's decision 2026-12-02 (rank 7).
- Adding `interval=` to `find_average_of`, `find_median_of`, `find_percentile_of` or `find_standard_deviation_of`
  no longer renames the value column: `"marks"`, `"marks 95 % CI low"`, `"marks 95 % CI high"` (the level follows
  `interval=`), with or without `for_each_group_in=`, so the next word in a chain finds `"marks"`. Owner's decision
  2026-12-02 (rank 26).
- `count_different_values_in("name", for_each_group_in="class")` gives the count of each group under the
  column's own name (`["class", "name"]`, was `"different values"`), as `find_average_of` keeps `"marks"` and pandas
  `groupby()[column].nunique()`. Owner's decision 2026-12-02 (rank 34).
- `count_each` gives the counts only; `in_percent=True` adds the percent column as before (and, for answers on a
  scale, the percent of each answer and the percent in the top two). `count_each("fruit", for_each_group_in="shop")`
  counts within each group, the group column first (pandas `groupby()[column].value_counts()`); with `in_percent=True`
  each group adds up to 100. `interval=` goes with `in_percent=True`. Owner's decision 2026-12-02 (rank 11).
- `find_median_of(weights=)` and `find_percentile_of(weights=)` take decimal weights without `weight_kind=`, as
  `find_average_of` does: they are read as `weight_kind="analytic"` (NumPy `percentile(weights=, method="inverted_cdf")`,
  as R `survey::svyquantile(qrule = "math")`), with a note; whole-number weights still repeat the rows, so their
  answers are unchanged. Owner's decision 2026-12-02 (rank 31).
- `find_correlation_between("hours", "marks", for_each_group_in="class")` gives one row per group, the group column
  first, then the columns of `show="result table"` (SciPy `pearsonr`, `spearmanr` or `kendalltau` in each group, as R
  `cor.test()` on each group); `sides=`, `p_value_by=` and `interval_by=` work as without groups; a group with too
  few rows is left out with a note. Owner's decision 2026-12-02 (rank 36).
- `find_most_common_of(["marks", "hours"])` and `find_percent_of_rows_where(["marks", "hours"], is_above=5)` take a list
  of columns and give one row per column (and group): the group columns, then `"column"`, then the measures named as
  in the one-column result (`"most common"` as in `find_summary_of`). Owner's decision 2026-12-02 (rank 15).
- `compare_each_pair_of`, `compare_counts_of` and `compare_shape_to` given a list of columns stop
  and show one call per column, ready to copy (they compare one column at a time). Owner's decision 2026-12-02 (rank 16).
- `compare_spreads_of(["marks", "sleep"], for_each_group_in="breakfast")` runs Box's M test of equal covariance
  matrices (statsmodels `test_cov_oneway`; its chi-square and F results, as the MANOVA result of `compare_averages_of`
  is laid out); rows with an empty cell are left out with a note, and a note says Box's M is very sensitive to values
  that are not bell-shaped; its "statistic name" says "chi-square" and "F", as everywhere else in simplydata.
  Owner's decision 2026-12-02 (rank 16, re-asked).
- `compare_average_to(["marks", "sleep"], [60, 8])` runs the one-sample Hotelling's T-squared test (statsmodels
  `test_mvmean`): one number for each column; rows with an empty cell are left out with a note; `sides=` and the
  one-column options stop kindly. Owner's decision 2026-12-02 (Hotelling T2).
  The printout explains the field term in one line: "Hotelling's T-squared is the several-columns version of the
  t-test's t." Owner's decision 2026-12-02 (keep the name, with the explanation).
- `compare_counts_of(test_method="barnard"` or `"boschloo", sides=1)` now stops saying plainly that a one-sided
  version is not available in simplydata yet (R `Exact::exact.test()` has `alternative=`), with copyable code for
  the one-sided Fisher's test and `compare_risks(sides=1)`; before, it said wrongly that the test looks either way.
- Weighted median and percentile now use one rule for all weights (NumPy inverted_cdf, as R survey); answers with
  whole-number weights can differ slightly from 0.2. `find_median_of(weights=)` and `find_percentile_of(weights=)`
  read every weight, whole or decimal, with NumPy `percentile(weights=, method="inverted_cdf")` (as R
  `survey::svyquantile(qrule = "math")`), so weights of 2 and 2.0001 give nearly the same answer;
  `weight_kind="frequency"`, chosen on purpose, still repeats each row as often as its whole-number weight (and
  keeps `test_method=`). Owner's decision 2026-12-02 (one weighted rule).
- `count_different_values_in(["name", "subject"])` takes a list: one row per column (and group), the group columns,
  then `"column"`, then `"different values"`, each counted as the one-column call counts it (pandas `nunique()`,
  Polars `n_unique()`). Owner's decision 2026-12-02.
- `count_each(columns=, in_order=)` (answers on a scale) says in its help and printout that the percents
  (`"percent <answer>"`, `"percent in top two"`) come only with `in_percent=True`; without it the printout gives the
  median answers and no percents. Owner's decision 2026-12-02.
- `find_interval_of("marks", "median")` without groups, the survey summaries (`find_average_of`, `find_total_of`,
  `find_median_of`, `find_percentile_of` under `use_survey_design`) and `compare_each_pair_of(show="letters")` keep
  the column's own name for the value column: `"marks"`, `"marks 95 % CI low"`/`"high"` (was `"median of marks"`),
  as rank 26. Words that give several measures at once are unchanged. Owner's decision 2026-12-02 (rank 26 extended).
- `find_summary_of([...], for_each_group_in=)` gives its rows group by group, the columns in the order given within
  each group, as its columns read (groups, then `"column"`); the groups sorted as pandas `groupby(sort=True)` and
  Polars `sort()`, also for `show=["joined text"]`. Owner's decision 2026-12-02.
- `interval=90` sets the level of the intervals on `compare_averages_of`, `compare_average_to` and
  `compare_before_and_after` (as on `compare_risks`): the difference or average (SciPy `confidence_interval(confidence_level=)`; R `BSDA::z.test(conf.level =)`),
  the effect sizes (R effectsize `ci =`) the Hodges-Lehmann shift (R `wilcox.test(conf.level =)`) and the change in percent
  (R `exact2x2::mcnemarExactDP(conf.level =)`); the column names follow the level. Tests whose parent gives
  no interval or fixes its level stop and say why. Default 95 unchanged. Owner's decision 2026-12-02 (rank 19).
- `find_correlation_between(interval=90)` sets the level of the interval of r, also with `interval_by="bootstrap"`
  (the two work together) and `for_each_group_in=`: SciPy `pearsonr(...).confidence_interval(confidence_level=)`, R
  DescTools `conf.level =` (Spearman, Kendall, Somers' d, gamma), SciPy `bootstrap(confidence_level=)` and R
  `miceadds::micombine.cor(conf.level =)`. Paths without an interval stop and say why. Owner's decision 2026-12-02 (rank 19).
- `compare_each_pair_of(interval=90)` sets the level of the intervals where the parent takes it: Welch's and the paired
  t-tests, Tukey and Dunnett (SciPy), Games-Howell (R rstatix), Scheffe and LSD (R DescTools `conf.level =`), the
  rank-biserial correlation (R effectsize) and Newcombe's interval (statsmodels `alpha=`); Dunn, Conover, Nemenyi, the
  signed-rank pairs and `show="letters"` stop and say why. Owner's decision 2026-12-02 (rank 19).
- `compare_each_pair_of(sides=1, higher=/lower=)` asks a one-sided question where the parent has one: with `against=`
  (Dunnett, SciPy `dunnett(alternative=)`, name the control group: `lower="A"` means every other group higher than A)
  and with exactly 2 groups (Welch's t-test or Mann-Whitney U, SciPy `alternative=`). Tukey, the R follow-up tests,
  3 or more groups without `against=`, `matched_by=`, percents and letters stop and point to the word that asks it.
  Owner's decision 2026-12-02 (rank 29).
- `compare_spreads_of`: `interval=90` sets the level of the interval of the ratio of the variances (`test_method="f"`,
  R `var.test(conf.level =)`; rank 19), and `sides=1, higher="B"` (B more spread out) asks a one-sided question with
  `test_method="f"` (R `var.test(alternative =)`), `"ansari"` and `"mood"` (SciPy `alternative=`; rank 29). Levene,
  Bartlett, Fligner-Killeen and O'Brien have neither and stop, saying which test has it. Owner's decisions 2026-12-02.
- `compare_counts_of`: `interval=90` sets the level of the interval of Cramer's V (R effectsize `ci =`; rank 19), and
  `sides=1, higher="b"` asks whether group b has the higher share of the event value with Fisher's exact test on a
  2 x 2 table (SciPy `fisher_exact(alternative=)`; rank 29). The chi-square, G and trend tests and `show="cells"`
  stop and say why. Owner's decisions 2026-12-02.
- `explain(interval=90)` sets the level of the intervals of the usual models (least squares, the glm families,
  mixed models, GEE, robust errors): Wald intervals at that level as statsmodels `conf_int(alpha=)` and R
  `confint.default()`, `interval_by="profile"` from R `confint(level =)` and `interval_by="bootstrap"` from SciPy
  `bootstrap(confidence_level=)`; the column names follow the level (`"90 % CI low"`). The other routes (mediation,
  generalised least squares, `changes_at=`, `for_percentile=`, `matched_by=`, `curve_for=`, the other outcomes,
  multiple imputation, Satterthwaite tests, `show="changes in chance"`, Bayesian) stop and say so (rank 19).
  `explain(sides=1)` stops kindly: its parents test each effect both ways; it points to `compare_averages_of` and
  `find_correlation_between`, which ask one-sided questions (rank 29). Owner's decisions 2026-12-02.

### Changed: every position counts from 0, as in Python (2026-12-01)

Decided by Manish on 2026-12-01: "If you know Python, you know simplydata." Two counting rules would cause silent
off-by-one errors where simplydata meets the Python around it. Tests: tests/test_count_from_0.py.

- **Positions a word takes count from 0, and -1 is the last**: `table.get_row(0)` is the first row,
  `table.get_cell_at(row=0, column="marks")`, `numbers.get_number_at(0)`, `grid.get_number_at(row=0, column=1)`,
  the `_by_position` words, grid and block positions, `do_row_step`, `find_fact`, `add_rows(before_row=)`,
  `insert_numbers(at_position=)`, `add_direction(at_position=0)`, `move_direction(to_position=)`, `rank=`,
  `starting_points=`, `channel=` and the impulse `at=`. A run with `to=` still includes both ends, and
  `to="last"` still goes to the end. Code written for counting from 1 now picks the next one: `get_row(1)` is the
  second row.
- **Positions a word gives back count from 0**, so they work straight away in Python: `find_where_biggest`,
  `find_positions_where`, `find_each_peak_that`, `add_row_number_column` (0, 1, 2 ... as `enumerate`),
  `add_run_number_column`, `position_of=`, the rows that messages and result tables name. `find_bin_of_each`
  keeps NumPy `digitize`'s bin numbers, and `add_group_column(into_equal_groups=)` numbers groups from 0 as pandas
  `qcut(labels=False)` does.
- **Printed tables number their rows from 0**, as pandas does.
- **Brackets**: `numbers[0]`, `numbers[-1]`, `numbers[1:3]`, `grid[0]`, `grid[0, 1]` and `grid[:, 2]` work as on a
  Python list and a NumPy array. `table[...]` is pandas syntax and still stops, naming `table.get_row(0)`.
- `add_column_with_part_of_text(characters=[1, 4])` is the Python slice `text[1:4]`; negative numbers count from the end, as in Python.
- **Charts**: `chart.get_numbers_drawn()` numbers panels and layers from 0 (panel 0 is the first chart, layer 0 the
  first thing drawn on it). In `get_text_drawn()` and `get_scales_drawn()` the panel column counts from 0 too, and a
  row that belongs to the whole chart or page (a page title, a legend outside the charts) has an empty panel cell
  instead of 0; the column holds whole numbers with empty cells (pandas `Int64`). Keep only those rows with
  `keep_rows_where("panel", is_empty=True)`. `chart.draw_lines([3, 5, 2])` puts the first number at x = 0, as
  matplotlib `plot(y)` does.
- `keep_rows_by_position(-1, for_each_group_in=...)` keeps the last row of each group, as pandas
  `groupby().nth(-1)`: negative positions count from the end of each group (also as a NumPy whole number, an array
  or a range). `block.insert_numbers(at_position=-1)` and `make_wave(at=...)` take negative and NumPy whole
  numbers, as NumPy does.

### Changed: explain() gives one row per term again; the fit measures are show="how well it fits" (2026-12-01)

Approved by Manish on 2026-12-01; reverses D2a of 2026-11-30 below. Tests: tests/test_explain_fit_table.py.

- **explain() gives back one row per term** (statsmodels `res.params`, R `broom::tidy()`), with every show= value
  and every kind of model. D2a's fit rows under the terms mixed into chains:
  `keep_rows_where("term", is_not_equal_to="(intercept)").sort_by("p-value")` sorted "model as a whole" among the
  effects, and a logistic model's residual deviance sat in the column "odds ratio".
- **show="how well it fits"** gives back the fit measures as a table of their own, one row each, in the order the
  printout says them: "measure" and "value", and for the model as a whole its test (statistic name, statistic,
  degrees of freedom, p-value), as R `broom::glance()` and statsmodels `res.rsquared`, `res.aic`, `res.fvalue`,
  `res.nobs`: `table.explain("marks", using=["hours"], show="how well it fits").get_cell_at("R squared", "value")`.
  The printout is the same as before. "glance", "fit", "goodness of fit", "fit measures", "model fit" and "fit
  statistics" as show= say "Did you mean show="how well it fits"?"; a fit measure asked of the effects table
  (`result.get_cell_at("R squared", "effect")`) and `result.rsquared` / `result.aic` point to it.

### Changed: the owner's last decisions of 2026-11-30

Approved by Manish on 2026-11-30 (design_evidence_private/behaviour_choice_method.md, end of file). Tests:
tests/test_last_decisions.py.

- **A group summary of several columns keeps each column's name** (D7 extended): `table.find_average_of(["hours",
  "marks"], for_each_group_in="class")` gives the columns class, hours and marks, as pandas
  `groupby()[cols].mean()` and dplyr `summarise(across())`, and the sentence says "The columns "hours" and "marks"
  now hold the averages." The same for find_median_of, find_total_of, find_smallest_of, find_biggest_of,
  find_standard_deviation_of and find_percentile_of. Words with several measures of a column (find_summary_of,
  interval=) keep their measure names. Before: "average of hours", "average of marks".
- **Group median fill:** `fill_empty_cells_in("marks", with_the="median", for_each_group_in="class")` fills each
  gap with its group's median (pandas `groupby().transform("median")`, Polars `median().over()`), like the average.
- **Copyable examples in the help pages:** every example in sdata.help() and the manual that named its practice table
  as `table.word(...)   (with sdata.get_example("marks"))` is now two lines that run as they are:
  `table = sdata.get_example("marks")` then `table.word(...)` (a chart starts with `chart =
  sdata.chart(sdata.get_example("marks"))`). Examples on one subject also show the `keep_rows_where` line.
  Messages were already shown this way.

### Added: the missing pieces from the user-guide walk-throughs (2026-11-30)

The 25 jobs and decisions D1-D6 Manish approved on 2026-11-30 (design_evidence_private/
missing_pieces_names_2026-11-30.md), each checked against its parent package. Tests: tests/test_names_25.py.

- **New words.** `table.add_columns_from(other)` puts another table's columns beside these, row by row (pandas
  `pd.concat([a, b], axis=1)`, Polars `hstack`). `table.turn_into_lengths_of_time("wait")` reads "2 hours",
  "30 minutes" or "01:30:00" as lengths of time, and numbers with `counted_in="seconds"` (pandas `pd.to_timedelta`,
  Polars `Duration`). `chart.set_space_around_data(0.2)` is matplotlib `ax.margins(0.2)`; 0 lets the data touch the
  edges.
- **Existing words on more objects.** `make_copy()` on numbers, grids, blocks, charts and pages (D1; NumPy
  `a.copy()`, `copy.deepcopy`); `table.turn_into_yes_or_no("passed", is_equal_to="yes")` with the table conditions
  (an empty cell is no); `sdata.use_style(...)` and `sdata.use_colours(...)` give every chart from now on in the
  script one look (D3; matplotlib `plt.style.use`, seaborn `set_theme` / `set_palette`); `use_style` also takes a dict
  of matplotlib settings or a `.mplstyle` file, and `sdata.use_style(None)` goes back to simplydata's look.
- **New options and values.** `draw_bars` / `draw_lines(error="middle range", interval=50)` (seaborn
  `errorbar=("pi", 50)`; `interval=99` on `error="confidence interval"`); `smoothness=` on `draw_density` and
  `draw_violins` (seaborn `bw_adjust`); `gap=`, `colour=` and `size=` on `label_x`, `label_y` and
  `write_title_on_top` (matplotlib `labelpad` / `pad`, `color`, `fontsize`); `draw_lines(one_line_for_each=
  "subject")` (seaborn `units=`, `estimator=None`); `add_predicted_column(..., show="residuals")`, "left over" the
  same, a column "residual of marks" (D4; statsmodels `res.resid`); `add_group_column(into_equal_steps=4)` (pandas
  `pd.cut(x, 4)`); `fill_empty_cells_in(..., with_the="value above", at_most_in_a_row=1)` (pandas `ffill(limit=1)`);
  `draw_histogram(side_by_side=True)` (seaborn `multiple="dodge"`); `draw_dots(sizes_between=[15, 200])` (seaborn
  `sizes=`); `out_of="all rows"` on `draw_histogram` and `draw_density` (seaborn `common_norm=True`);
  `fit_line(one_line_for_all=True)`; `table.show(with_decimals=1)` rounds what is shown only;
  `x=` on `numbers.turn_into_running_area` and on `sdata.find_area_under(readings, x=x)` for readings at uneven
  places (SciPy `cumulative_trapezoid` / `trapezoid` / `simpson` with `x=`); `grid.replace_part("row 2", ...)` and
  `"column 3"` (NumPy `grid[1] = ...`, `grid[:, 2] = ...`).
- **explain() results carry their fit measures** (reversed on 2026-12-01: now `show="how well it fits"`, see above)
  as rows under the terms (D2a): R squared, adjusted R squared, the
  model as a whole (its F or chi-square test), AIC, BIC, the deviance, a pseudo R squared, the variances of a mixed
  model and the rows used, so `result.get_cell_at("R squared", "effect")` reads them (statsmodels `res.rsquared`,
  `res.aic` ...); `get_cell_at` takes a row's name from the first column. An explain() result predicts for new rows:
  `new.add_predicted_column("marks", using=result)`, with `interval=` (statsmodels `res.predict(new)`,
  `get_prediction(new)`).
- **Symbols and counts.** `numbers % 2` and `numbers // 2` make new numbers as NumPy does (D5); dividing by 0 gives
  an empty value with a note. `table.count_each(["class", "passed"])` counts the combinations (pandas
  `value_counts` on two columns).
- The parents' names point to these words and options (`margins`, `hstack`, `to_timedelta`, `resid`, `mod`,
  `set_theme`, `set_palette`, `labelpad=`, `bw_adjust=`, `units=`, `sizes=`, `common_norm=`, `limit=`,
  `precision=`, `multiple="dodge"` ...).

### Added and fixed: the real-chains batch (replay of 951 real-world programs, 2026-11-30)

The 10 names and 9 decisions Manish approved on 2026-11-30 (design_evidence_private/real_chains_names_2026-11-30.md),
the existing words that do the replay's other jobs, and its small faults. Tests: tests/test_real_chains_fixes.py.

- **New words.** `table.run(my_function, 3, limit=5)` hands the table to your own function inside a chain, the other
  values going on to it, and gives back what the function gives back (pandas `df.pipe(f, *args, **kwargs)`;
  `sdata.help("pipe")` points to it). The formula function `make_date(year, month, day)` in `add_column` makes a date
  from columns or whole numbers (pandas `to_datetime(df[["year", "month", "day"]])`, R `lubridate::make_date`,
  Polars `pl.date`); a day that does not exist stops in words.
- **New options and values.** `draw_boxes(drawn_as="boxes in boxes")` (seaborn `boxenplot`);
  `sdata.draw_all_pairs(..., with_fit_lines=True)` (seaborn `pairplot(kind="reg")`, one line per group);
  `keep_rows_where(col, is_one_of_most_common=5)` and `remove_rows_where(...)`, with every value tied at 5th place
  kept and said (R `forcats::fct_lump_n`); `replace_values_in(col, is_not_one_of_most_common=10, with_value="Other")`;
  `explain(..., robust_errors="school")` for errors that allow rows of the same school to be alike
  (statsmodels `cov_type="cluster"`, R `sandwich::vcovCL`), and `robust_errors="HC0"` ... `"HC3"`;
  `explain(..., outcome="yes or no", show="changes in chance")`, the average marginal effects (statsmodels
  `get_margeff(at="overall")`, R `marginaleffects::avg_slopes`); `add_column(..., by_subtracting=[end, start],
  counted_in="months")`, whole calendar months counted as an age (31 January to 28 February is 0);
  `with_picture=True` on `compare_averages_of(p_value_by="shuffling")` and `compare_average_to(
  p_value_by="bootstrap")` gives back a chart of the made-up results with the p-value area in its own colour (R
  `infer::visualize() + shade_p_value()`).
- **No column named means every number column** (D9) on `find_average_of`, `find_total_of`, `find_summary_of`,
  `fill_empty_cells_in` and `find_correlation_between` (pandas `numeric_only=True`); the sentence names the
  columns. Several number columns one after the other, `find_average_of("marks", "hours",
  for_each_group_in="class")`, are read as a list (one number column second with no groups named still stops with
  both readings).
- **A plain number stays a number** (D7): `r = table.find_correlation_between("hours", "marks")` adds and prints as
  one, but `r, p = ...` and `r.pvalue` stop and show `show="result table"`.
- **Existing words do more of the replay's jobs.** `draw_count_bars(stacked="percent")`; `draw_density(filled=True)`;
  `draw_qq_dots("a", against="b")` (R `qqplot(x, y)`); `every="5 minutes"` (a count and a unit) on the summary
  words (pandas `resample("5min")`); `compare_averages_of(p_value_by="shuffling")` with 3 or more groups (the
  permutation F test); `compare_average_to(p_value_by="bootstrap", resamples=)`; `add_change_column` on a date
  column (whole days); `by_running=` gets NumPy numbers (`values.mean()` works) and `show=my_function` points to it;
  `write_numbers_on_bars("thousands", ending_with=" kg")` with the styles of `write_ticks_x_as`;
  `fill_empty_cells_in(..., with_the="average", for_each_group_in=)` fills each gap with its group's average (pandas
  `groupby().transform("mean")`). Pointers from the parent names: `kind="boxen"`, `kind="reg"`, `fill=`,
  `position="fill"`, `multiple="fill"`, `norm=LogNorm()`, `cov_type=`, `cluster=`, `fct_lump`, `fct_infreq`,
  `LogNorm`, `qqplot_2samples`, `get_margeff`, `vcovCL`, `difftime`, `relativedelta`, `linearHypothesis`, `corrplot`,
  `boxenplot`, `make_date`, `pipe`; `show="matrix"` on `find_correlation_between` says the square table is the default.
- **Small faults.** `draw_line_at_x(2, 4, 6)` stops and shows one step per line (it said "does not know the colour
  6"); `label_legend` on a colour scale points to `label_colour_bar`; `replace_text_in(..., capitals_matter=False)`
  with no match no longer stops with an internal Polars sentence; seaborn's zero-variance warning, pandas' JSON date
  warning and NumPy's all-empty warning (numbers on bars of one row) are said in words or gone; a measure of
  `find_summary_of` that is empty in every group stays a number column; a column not found that an earlier step
  took out of the table names that step.
- **Examples in messages run when copied.** A message's example is shown as two lines,
  `table = sdata.get_example("marks")` then `table.word(...)` (a chart example starts with
  `chart = sdata.chart(sdata.get_example(...))`), instead of `(with sdata.get_example("marks"))` after the code.

### Fixed: chains, from the chaining sweep of 42,516 chains (2026-11-30)

Chains of words now work as freely as pandas and matplotlib chains. No new word, option, value or result-column
name.

- **A group summary of one column keeps the column's name** (owner's decision D7), as pandas
  `df.groupby("class")["marks"].mean()` and Polars `group_by().agg(pl.col("marks").mean())` do, so the next word
  finds it: `table.find_average_of("marks", for_each_group_in="class").sort_by("marks", biggest_first=True)` works.
  The sentence says what the values are now: `The column "marks" now holds the averages.` This holds for
  `find_average_of`, `find_median_of`, `find_total_of`, `find_biggest_of`, `find_smallest_of`,
  `find_standard_deviation_of` and `find_percentile_of`, with or without `weights=`. Words that give several
  measures of a column (`interval=`, `find_interval_of`, `find_summary_of`, `find_most_common_of`, several columns at
  once) keep their names; when a column is not found, the message names the columns that hold its values and the
  `rename_column` that gives the old name back.
- **The undo reminder is said once per line of code** (owner's refinement of D3): a chain says
  `(The table was changed: table.undo() takes back this line, or start with table.make_copy() to keep the
  original.)` once, at its first changing step; a single step on its own line keeps the short reminder.
  `table.undo()` takes back the whole last line, every step of a chain (a chain written over several lines counts
  as one line, and each pass of a loop as its own). `start_again()` and `show_steps()` are unchanged.
- **find_ words only look.** `numbers.find_envelope()`, `grid.find_envelope()` and `grid.find_edges()` give back new
  numbers and leave the original as it was (as SciPy `signal.hilbert` and `ndimage.sobel` give a new array), as every
  other find_ word does. `grid.make_columns_orthogonal()` gives back a new grid, as the other make_ words on numbers
  and grids (`make_number_grid`, `make_pair_table_with`) do.
- **Chart mistakes are said at the word.** `fit_line`, `fit_curve`, `fit_formula`, `fit_dose_response`,
  `draw_smooth_line`, `draw_side_histograms`, `draw_error_bars` and `fit_distribution` stop at the word (or at the
  drawing word that comes after them) when the layer they work on is already of another kind, with the message
  `save()` used to give: `chart.draw_bars(...).fit_line()` stops at `fit_line`. With no layer yet, the check stays at
  `save()`, because the layer may still come. Words that only work on flat charts (`shade_between_x`,
  `shade_between_y`, `draw_rectangle`, `add_second_y`, labelled lines, `draw_line_with_slope`, `use_log_scale_x`,
  `make_square`) stop at the word on 3D or round (polar) charts, and a 3D or polar drawing word stops when the chart
  already has one, instead of a raw matplotlib error at `save()`.
- **No raw Python errors in chains.** Empty numbers or an empty grid (after `keep_each_number_that`, or the null
  space of a full-rank grid) stop with `There are no numbers: the numbers are empty after the step "keep numbers
  above 50", so .take_fourier_transform() has nothing to work on.`; yes/no values given to a number word such as
  `find_percentile` or `round_to` stop in words (NumPy stops on them too) and point to `find_average()` for the share
  of yes; one reading has a Fourier transform; `columns==` and `columnss` are gone from the position messages;
  `add_zoom_box` on a part that is not on the chart stops in words instead of a MemoryError, and `add_to_legend` on a
  legend placed outside the chart keeps it there (the saved picture was thousands of inches wide); `sorted_by=` on a
  result table that lacks the column says `Column "time" not found`; `swap_rows_and_columns()` writes a column that
  mixes text and numbers as text on both engines (with a note), so `as_polars()` works; `table + table` says which
  words join or add tables; a word given a table with no rows left stops in words.
- **An add_ word run again replaces its column**, as `add_column` and pandas `df["x"] = ...` do, and says so
  (`Replaced the column "slow".`): `add_envelope_column`, `add_filtered_column`, `add_smoothed_column`,
  `add_predicted_column`, `add_time_and_event_columns`, `add_trend_and_season` and `spread_into_yes_no_columns`.
- **The show_ words give back what they show** (owner's decision D8), as pandas `head()`, `tail()`, `describe()` and
  `df[mask]` do: `show_first_rows`, `show_last_rows`, `describe_columns`, `show_duplicate_rows`,
  `show_rows_with_empty_cells_in` and `show_rows_with_outliers` give back the rows (or the description) as a new
  table, and `show_first_numbers`, `show_last_numbers` and `grid.show_first_rows`/`show_last_rows` new numbers, so
  `table.show_first_rows(5).sort_by("marks")` sorts those 5 rows. The table itself does not change. What was shown
  is not shown a second time: in Jupyter or IPython the cell's own display of it is skipped in that cell, and at the
  Python prompt the line's echo is `(shown above)`. `table.show()` still gives back nothing.
- **Less noise.** The note that rows repeat one person is said once per column and line of code. seaborn's warning
  that a swarm has no room for every dot, and SciPy's warning that a matrix logarithm may be inaccurate, are said in
  plain words. A `.csv` file read with commas that fit every line no longer says the comma was guessed; it says what
  was read (`Read "m.csv": 54 rows and 6 columns.`). A guess that could be wrong is still said.

### Fixed: habits, from the walk-throughs of the user guides (2026-11-30)

What statsmodels, R, SciPy and pandas users type first now works or says exactly what to type instead. No new word,
option, value or result-column name.

- **A formula where a column name is expected is read, said back and run.** `table.explain("marks ~ hours +
  C(class)")`, `table.explain("Reaction ~ Days + (Days | Subject)")`, `table.compare_averages_of("mpg ~ am")`,
  `table.explain_survival("days ~ age + treatment", event="died")`, `table.fit_dose_response("rootl ~ conc")`,
  `table.compare_to_truth("outcome ~ s100b")`, `table.find_survival_over_time("Surv(time, status) ~ sex")` and the
  other model words print the simplydata call they mean, for example `In simplydata words: table.explain("Reaction",
  using="Days", grouped_by="Subject", own_slope_for="Days")`, and run it, so the numbers are that call's numbers.
  `(1 | g)` is `grouped_by=`, `(x | g)` is `own_slope_for=`, `(1 | a) + (1 | b)` is `crossed_with=`, `(1 | a/b)` is
  `grouped_by=["a", "b"]`, `cbind(k, n - k)` is `out_of=`, `Error(id/w)` is `matched_by=`, `s(x)` is `curve_for=`,
  `y ~ x | z` is `zero_part_using=`, `C(x)` and `factor(x)` are the group column, `.` is every other column, and
  `x * z` and `x:z` stay as they are. `using="hours + breakfast"`, `allowing_for="age + educ"` and one-sided
  `"~pw"` in `use_survey_design` are read the same way. A part simplydata cannot run (`- 1`, `np.log(x)`,
  `I(x**2)`, `C(x, Treatment("red"))`, `| 1`, a whole table on the left) stops before anything runs, names the part,
  and gives the closest simplydata steps (`table.add_column("log_hours", formula="log(hours)")` first, for example).
- **Result habits point to the column of the result.** `res.params`, `.pvalues`, `.pvalue`, `.bse`, `.conf_int()`,
  `.tvalues`, `fixef`, `confint`, SciPy's `res.x`, `res.fun`, `sol.t`, `sol.y` and `res.confidence_interval` say
  which column of the table holds them (`result.get_column("p-value")`); `.summary()` says the table is the summary,
  `.rsquared` and `VarCorr` that they are printed in the sentence, `.f_test()` points to `compare_models`. `a, b =
  result` says that a word gives back one table and names its columns. `sol.t` no longer points to the transpose.
- **Options a model fixes for you say so**: `REML=`/`reml=` (REML, and `compare_models` refits by maximum
  likelihood), `ddf=` (`p_value_by="satterthwaite"`), `correction=` (Greenhouse-Geisser, Yates), `m=` and
  `n_imputations=` (20 imputations), `ties=` (Efron), `it=` (3 LOWESS steps), `chains=` and `iter=` (4 chains of
  2000), `adjust=` on `find_model_averages_of` (Tukey).
- **pandas guesses** `applymap`, `resample`, `ewm`, `add_columns`, `find_count_of`, `find_range_of`, `set_value`,
  `set_cell`, `set_cell_at`, `change_cell_at`, `change_value`, `sort_columns` and `sdata.options` point to the word;
  `sdata.help("pairs")` and `table.pairs` offer both `draw_all_pairs` and `compare_each_pair_of`.

### Fixed: pointer sweep, from the walk-throughs of the user guides (2026-11-30)

The user guides of pandas, Polars, NumPy, SciPy, statsmodels, matplotlib, seaborn and 43 R packages, replicated in
simplydata, found names and options that users of those packages type first and that got no pointer, a wrong "did you
mean", or the wrong help page, although simplydata does the job. They now point to the simplydata word or option, with
an example. No new word, option, value or result-column name.

- **R names with a dot are looked up whole.** `sdata.help("t.test")` (and `lillie.test`, `grubbs.test`, `SIGN.test`,
  `exact.test`, `davies.test`, `roc.test`, `power.t.test`, `mk.test`, `Box.test`, `cpt.mean`, `return.level`,
  `kappam.fleiss`, `pairwise.t.test` ...) said '"test=" is now called "test_method="' and showed the planning page:
  the part after the dot answered for the whole name. It now points to the word (`t.test` to `compare_averages_of`,
  `compare_average_to` and `compare_before_and_after`), and an R name simplydata does not know never gets the
  `test=` note.
- **Option names from R, statsmodels, SciPy, NumPy, matplotlib and seaborn point to the simplydata option** instead
  of the bare option list or a wrong "did you mean": `mu=` is `value=`, `var_equal=True` is `test_method="student"`,
  `paired=True` is `matched_by=` or `compare_before_and_after`, `p_adjust=` and `method="bh"` on
  `compare_each_pair_of` say that Holm's correction is used, `family=` is `outcome=`, `random=`, `groups=` and `id=`
  are `grouped_by=`, `re_formula=` is `own_slope_for=`, `corstr=` is `within_groups=`, `cov_type="HC3"` is
  `robust_errors=True`, `typ=2` is `table_of_tests="type 2"`, `q=` and `tau=` are `for_percentile=`, `d=` is
  `effect_size=`, `sig_level=` and `alpha=` are `significance=`, `axis=0` is `in_each="column"`, `args=` is `known=`,
  `linewidth=` is `thickness=`, `alpha=` on a chart is `transparency=`, `marker=` is `shape=`, `figsize=` is
  `chart.set_size()`, and more (the list is in `_option_pointers.py`).
- **R function names and statsmodels classes point to the word**: `cohens_d`, `hedges_g`, `eta_squared` (it offered
  `make_square`), `DunnTest`, `games_howell_test`, `ScheffeTest`, `TukeyHSD`, `multcompLetters`, `lme`, `aov_car`,
  `multinom`, `polr` and `pool` (they offered `poles`), `mice`, `OLS`, `GLM`, `WLS`, `GLS`, `Logit`, `MixedLM`,
  `PHReg`, `SurvfuncRight`, `AnovaRM`, `TTestIndPower`, `PCA`, `Factor`, `Table2x2`, `TreatmentEffect`, `resid`,
  `get_forecast`, `add_constant` and more; `table.cohens_d(...)` and `table.mixedlm(...)` point too.
- **Wrong pointers corrected**: `deming` and `mcreg` point to `fit_line(test_method="deming")` (not the standardised
  major axis); `icc` names both `agreement_between` and the ICC that `explain(grouped_by=)` prints.
- **`sdata.<name>` finds every list**: `sdata.fft`, `sdata.glm`, `sdata.cohens_d` and the other names `sdata.help()`
  already knew point to their word, and `sdata.draw_histogram(...)` or `sdata.keep_rows_where(...)` say that the word
  belongs to a chart or a table; a name with two meanings (`sdata.vstack`: Polars' tables, NumPy's grids) gives
  both. NumPy's array names on numbers and grids (`grid.T`, `grid.dtype`, `grid.flat`, `numbers.tolist()`) point
  to the word too.
- **pandas and Polars guesses**: `filter_rows`, `select_columns`, `delete_rows`, `sort_rows`, `find_mean_of`,
  `find_max_of`, `count_missing`, `check_if_empty`, `add_columns_from` and others point to the table word, and chart
  guesses (`draw_ecdf`, `draw_regression`, `draw_dose_response`, `hide_spines`, `set_range`) to the chart word.
- simplydata imported again: a line break written inside an f-string (the `make_random_numbers(5)` note) was a
  `SyntaxError`.

### Fixed: silent wrong answers 2, from the walk-throughs of the R field guides (2026-11-30)

Behaviour rule 3, on the R side: where simplydata gave another answer than the R package its sentence names, without a
word, it now gives R's answer, stops and shows both readings, or says the difference in the sentence. No new word,
option, value or result-column name.

- **`sdata.compare_to_truth(670, 202, 74, 640)` stops and shows both readings.** R `epiR::epi.tests()` reads four
  numbers as a 2 x 2 table row by row (true positives, false positives, false negatives, true negatives:
  sensitivity 90.1 %); in the order of simplydata's options (found, missed, false alarms, correct negatives) the same
  numbers gave sensitivity 76.8 % without a word. The message shows the sensitivity and specificity of each reading
  and the call by name for each; the counts are now given by name only.
- **`compare_profiles_of`, `add_nmds` and `find_distances_between_rows` need `columns=`**, as the four other
  community words already did. Without it they took every number column, so after putting vegan's two tables side by
  side the row-number column and A1 were counted as species (PERMANOVA R squared 0.413 instead of vegan's 0.342, NMDS
  stress 0.091 instead of 0.118). The message lists the number columns to copy from.
- **SIMPER honours `permutations=`.** `compare_profiles_of(..., show="contributions")` dropped `permutations=` (the
  method line said `permutations = 0`); it now runs `vegan::simper(permutations = 999)` by default, as vegan does,
  after `set.seed(with_seed)`, and gives each column's permutation p-value in a `p-value` column (equal to vegan's).
- **Defaults that differ from the R package are said in the sentence:** Cramer's V is the unadjusted V (effectsize's
  default `adjust = TRUE` corrects it for bias); `add_nmds` does not transform the counts, and when the largest value
  is above 9 a note says that `metaMDS()`'s default would take square roots and Wisconsin-standardise first;
  `measure="jaccard"` is called presence/absence Jaccard everywhere, with a note that vegan's default Jaccard is
  quantitative; the von Mises fit no longer says "as R circular::mle.vonmises()" (that uses an approximation and
  gives kappa 3.109 where the exact solution is 3.12); factor analysis says that `psych::fa()` would keep the rows
  with an empty cell (pairwise correlations); the balance table says that yes/no columns are standardised
  (`cobalt::bal.tab(binary = "std")`; cobalt's default shows them raw); `match_within=` says that MatchIt's own
  `caliper=` is on the score, not its logit; Egger's test is named as `metafor::regtest(model = "lm")` (metafor's
  default is the mixed-effects version); `check_on_left_out_rows=True` says the number of parts cv.glm really uses
  (11 for 32 rows, not 10).
- **`find_how_many_needed(interval_width=0.05, percents=[10])` stops and shows both readings**: 0.05 percentage
  points (5,531,704 values) or a share of 1, as presize's `conf.width = 0.05` (5 points, 557 values).
- **The note of `sdata.compare_risks` and `sdata.compare_rates` is true now.** It said "as R takes counts in the
  order they are given", but R's count functions (`prop.test()`, `poisson.test()`, `epiR::epi.2by2()`) put the first
  group given on top of the ratio, while simplydata compares against it. The note now says which group is on top
  and which `against=` gives R's way round (risk ratio 4.01 as epi.2by2, instead of 0.250). The numbers are as
  before.
- **R datasets keep R's order of factor levels.** `sdata.get_example(name, from_r_package=)` turned factors into
  text, so `explain()` and the other words took the first value in A to Z order as the baseline. Factors are now
  categories in the order of R's levels (as `turn_into_categories` makes them), so `warpbreaks` gives tension "M"
  and "H" against "L", as R `lm(breaks ~ tension)`.

### Fixed: silent wrong answers, from the walk-throughs of the NumPy, SciPy, pandas, statsmodels and SymPy guides (2026-11-30)

Behaviour rule 3: where simplydata gave a wrong or misleading answer without a word, it now gives the right answer
(as the parent package does), or stops and shows the possible readings. No new word, option, value or result-column
name.

- **Comparison symbols give yes or no values** (NumPy). `numbers == 3`, `numbers != 3`, `<`, `>`, `<=` and `>=` on
  number lists, grids and blocks give one yes or no for each number, the same as `turn_into_yes_or_no(is_equal_to=3)`
  (empty numbers are no). Before, `==` gave one `False` and `<` a raw Python error. `if numbers == other:` stops
  with the words that answer it (`numbers.check_if_same_as(other)`, `check_if_all_numbers`, `check_if_any_number`),
  as NumPy does, instead of quietly being false. A number list compared with text or `None` is simply not equal,
  as before.
- **`table == other` and `table == 3` stop with a plain message** pointing to `table.check_if_same_as(other)` and to
  `table.keep_rows_where("hours", is_equal_to=3)`. pandas compares every cell and gives a table of True/False, which
  simplydata words do not use, and `if table == other:` would then quietly be true.
- **`numbers[yes_no]` works as in NumPy**: `numbers[numbers > 25]` gives the numbers where the yes or no values say
  yes, as new numbers (the original is unchanged); on a grid, a list (`grid[grid < 5]`). Positions in `[ ]` still
  point to the words, since Python counts from 0.
- **`max(grid)`, `min(grid)`, `sorted(grid)` and `sum(grid)` stop** with `grid.find_biggest()`,
  `grid.find_total()` and their `in_each="column"` forms, instead of giving one row (the row with the biggest first
  number) or a raw error. A loop over a grid still gives each row as a list.
- **Whole numbers past the NumPy limit no longer wrap round.** `9223372036854775807 + 1` gave
  `-9223372036854775808`; now `+`, `-`, `*`, `add`, `subtract` and `times` give decimal numbers with a note when a
  whole-number answer would go past 9,223,372,036,854,775,807, as `raise_to_power` already did.
- **A file of numbers without a line of names.** When every column name of a CSV or TSV file is a number (`1, 2, 3`),
  a note says that the first line was read as names, so it is not in the table, and shows
  `column_names=["a", "b", "c"]` to keep it as a row (pandas reads it the same way; NumPy's `loadtxt` would not).
- **`grid.break_down()` unpacks in SciPy's order**: `U, s, Vt = grid.break_down()` gives the grids, as
  `U, s, Vh = linalg.svd(a)`, not the three part names. The result is still a dict by name (`parts["U"]`,
  `parts.keys()`, `parts.items()`); going through it gives the parts. The same for exact grids.
- **`distribution.find_percentile(0.5)` stops and shows both readings** when every value given is from 0 to 1 and
  one lies between them: the 0.5th percentile (`distribution.find_cut_off(with_chance_below=0.005)`) or SciPy's
  `ppf(0.5)`, the median (`distribution.find_percentile(50)`), each with its value. Before, it quietly gave the 0.5th
  percentile.
- **`sdata.count_ways_to_choose(10, 3)` is 120**, read in SciPy's order (`comb(10, 3)`) with a note, when two numbers
  are given by position and the first is the bigger; it said "0 ways". The same for `count_ways_to_order`. With
  `out_of=` by name, a number bigger than `out_of` still gives 0, with a note.
- **Random numbers from a distribution are new on every call unless `with_seed=` is given**, as SciPy's `rvs()` and
  R's `rnorm()`; before, every draw used seed 1, so a loop of draws repeated one sample. `with_seed=1` still gives
  the same numbers every time. `distribution.make_random_numbers(5)` stops and shows its two readings (5 numbers,
  `how_many=5`, or SciPy's `rvs(5)`, a distribution moved to 5).
- **`compare_shape_to(..., samples=, with_seed=)` is never ignored.** With a test whose p-value comes from a formula
  or a table (Shapiro-Wilk, D'Agostino-Pearson, Lilliefors, Jarque-Bera, Kolmogorov-Smirnov, Cramer-von Mises,
  Rayleigh) these options stop with a plain message; they still set the simulated p-value of the Anderson-Darling
  test of another shape (samples=9999, with_seed=1 when left out).
- **`explain()` takes the first category as the baseline.** After `table.turn_into_categories("class",
  in_order=["red", "blue", "green"])`, each group is compared with "red", as R uses the order of a factor's levels;
  before, the order was ignored and the first group in sorted order was the baseline.
- **`with_the="mean"` suggests `with_the="average"`**, not the similar-looking "median" (also "ffill", "bfill" and
  "linear" point to "value above", "value below" and "line between neighbours").
- **`formula.make_simpler()`, `turn_into_sum()` and `turn_into_product()` say when nothing changed**, and why when it
  can be checked: `sqrt(x**2)` becomes `x`, and `log(x*y)` becomes `log(x) + log(y)`, only for positive letters, so
  the line shows `sdata.formula("sqrt(x**2)", letters_are={"x": "positive"})`; otherwise it lists the other words.
- **`e` and `i` alone in `sdata.formula` are said to be letters**: one line says that `e` is not Euler's number
  (write `exp(1)`, and `exp(x)` for e to the power x) and `i` not the square root of -1.

### Fixed: silent wrong charts, from the seaborn and matplotlib user-guide maps (2026-11-30)

No new word, option value or result-column name (draw_one_chart_for_each_group_in takes the page words' with_one_legend=).

- **One colour per group in every small chart.** draw_one_chart_for_each_group_in gave each small chart its own group
  order, so a group could be blue in one chart and orange in the next. Now every small chart takes the order and colours
  of the whole table (as seaborn's small charts do), also when it lacks a group, and a number column has one colour scale
  for all of them. `with_one_legend=True` shows one legend for all the small charts.
- **Colour values are colours.** `colour=(0.1, 0.2, 0.5)` (or four numbers, with how solid it is) is one colour, as in
  matplotlib; it made three groups. Numbers from 0 to 255 stop and show both readings. Colour names paint those colours
  (decision D6): `colour="Sky Blue"`, `colour=["red", "green", "blue"]` (no legend, as matplotlib's color=[...]) or a
  column of colour names (its legend stays), said in a note.
- **A number column in colour= gives a colour scale.** draw_dots and draw_lines with colour= a column of more
  different numbers than there are group colours draw a colour scale and a colour bar (as seaborn does), not a legend
  entry for each number; use_colour_scale(...) now works on lines too. A few numbers (1, 2, 3) stay groups.
- **y= a list of columns.** `chart.draw_lines(x="year", y=["Jan", "Feb", "Mar"])`, draw_boxes and draw_violins draw one
  line, box or violin for each column (seaborn's wide table); the names were read as values and drew a meaningless line.
  Other chart types stop and show table.gather_into_rows(...).
- **Bars that average rows say so.** draw_bars without show= prints how many rows each bar averages
  ("1 to 14 rows per bar"), as seaborn's barplot averages too.
- **draw_lines(with_dots=) takes only True or False**; with_dots="event" was taken and did nothing.

### Changed: usability fix batch F1, from the walk-throughs of the pandas, Polars, matplotlib and seaborn guides (2026-11-30)

Owner's decisions D1 to D3 (2026-11-30) and the safe fixes found by replaying the user guides with simplydata words.
No new word, option, value or result-column name.

- **The condition as it was read** (D3). Every sentence of `keep_rows_where` and `remove_rows_where` repeats the
  condition in plain words, and says that the table was changed and how to take it back:
  `Kept 16 of 54 rows where marks is above 50 and class is "A" (both must be true). The table was changed
  (table.undo() takes it back).` A written condition is read back word by word ("or" says "either is enough",
  `40 <= marks < 60` says which ends are included); `is_between=` says "both included". The other words that keep
  or remove rows add the same undo line. When no row is kept, the sentence says why where the table shows it, and
  each reason is checked on the table before it is said: the biggest value is not above the one asked for, a text
  differs only in capitals (`capitals_matter=False`), or two values of one column are joined by "and"
  (`class == 'A' and class == 'B'` can never both be true; for either, `class in ['A', 'B']` or
  `is_one_of=["A", "B"]`). For parts joined by "and", each part is counted on its own: a part's reason is given
  only when that part alone matches no row, and when every part matches some rows the sentence says so ("each part
  matches some rows, but no row meets both"). Text with double quotes in it is shown with `\"`.
  When the table had already lost rows to an earlier step (a loop that filters the same table again), a note says
  so and shows `table.make_copy().keep_rows_where(...)`.
- **A changed table under a second name** (D1). simplydata words still change the table itself and give it back, so
  chains keep working. When the result is stored under a new name (`small = table.keep_rows_where(...)`), one note
  per session says that `small` and `table` are now the same table and shows the pandas way to keep a separate one:
  `small = table.make_copy().keep_rows_where(...)`. It is found from the code that called the word (the store
  straight after the call, and exactly one other name of the table), in scripts, functions and notebook cells;
  when that is not certain, nothing is printed. The call must be the word's own (`list(map(table.keep_rows_where,
  ...))`, `sorted`, `sum` and `functools.reduce` give no note), and `undo()` never gives it.
- **Options after the column are named** (D2). `find_average_of("marks", "class")` still works for one release,
  with a note: `the second value is read as for_each_group_in="class"; write it by name`. When the second value is
  a number column (`find_average_of("marks", "hours")`, likely meaning two columns) the word stops and shows both
  readings. The old three-place calls (`find_average_of("sales", "date", "month")`, the third value read as
  `every=`) also still work for one release, with a note. The same for `find_median_of`, `find_total_of`, `find_smallest_of`, `find_biggest_of`,
  `find_standard_deviation_of`, `find_most_common_of` and `count_different_values_in`.
- **Never a raw Python error** (rule 4). A word called with a value missing or one too many now says so in plain
  words, with an example (still a `TypeError` for Python tools). A new test calls every word of a table, a list,
  grid and block of numbers and a chart with nothing, a list, a range, None, a number and an unknown object, and
  allows only simplydata messages; the words it caught were fixed (`save` with a name not in quotes,
  `count_empty_cells_in`, `find_survival_over_time`, `draw_error_bars`, `draw_one_chart_for_each_group_in`,
  `fit_dose_response`, `convolve_with`, `deconvolve_by`, `find_phase_locking_to`, the frequency filters,
  `find_number_fact`, `find_prime_factors`, `find_size`, `break_down`, `find_condition_number`, `find_edges`,
  `move_and_stretch_by`, `show_first_rows`, `show_last_rows`). `chart.save`, `chart.show` and
  `chart.get_numbers_drawn` now give the same friendly messages as the other words.
- **Lists where one value is expected.** `is_equal_to=["A", "B"]` is read as `is_one_of=["A", "B"]` (with a note);
  `contains=["bla", "tem"]` keeps the rows that contain any of them; `is_not_equal_to=` a list points to
  `remove_rows_where(..., is_one_of=[...])`; no message suggests a list in quotes any more.
- **A list of columns** works in `fill_empty_cells_in`, `turn_into_numbers`, `turn_into_dates`, `turn_into_text`,
  `turn_into_lowercase`, `turn_into_uppercase`, `turn_into_title_case`, `turn_into_categories`,
  `remove_extra_spaces_in`, `replace_values_in`, `replace_text_in` and `change_column` (with `value=`): the same step
  on each column, one sentence each, one step for `undo()`. It is one step also when it stops: if a later
  column cannot be changed, the table and its steps are put back, and the message says that nothing was changed.
- **Reading files.** A CSV whose lines have one value more than its line of names is told apart from the lines
  themselves: when every line ends with the separator (a comma after the last value), the empty last value is left
  out and the first column kept (with a note); otherwise the first value of each line is read as a row label, as R's
  `write.table` writes row names, and left out with a note that shows how to keep it as a column. No column is
  lost or moved over, on either engine (`fast=True` too). Spaces
  around column names (`a, b, c`) are taken off, with a note. `column_names=` on a file that has its own line of
  names says that the first row looks like names. `describe_columns` works on tables with columns called "b" or
  "c" (it stopped with a raw DuplicateError).
- **Whole numbers with empty cells stay whole** in `show`, `show_first_rows`, `show_last_rows`, `get_row` and
  `get_cell_at` (56, not 56.0), as Polars keeps them; their empty cells are shown as NaN, as in the other number
  columns.
- **Dates.** `is_equal_to="2024"` on a date column means the whole year and `"2024-03"` the whole month; the ends of
  `is_between=` work the same way, and so do written conditions (`date == '2024'`, `date != '2024-03'`). `turn_into_dates` reads times with a UTC offset (`2024-03-01T10:00:00Z`,
  `+02:00`) as times on the UTC clock instead of emptying them, and on a Polars table gives days (Polars `Date`)
  when no cell has a time.
- **Putting values into a table.** `add_column(value=[...])` takes a list, a range or numbers with one value for each
  row, and `value=None` makes an empty column; `sdata.table()` makes one column for each field from a list of
  dicts, named tuples, dataclasses or a NumPy record array, and from a list of tuples with `column_names=`.
- **Counts come back.** `count_empty_cells_in()` gives back a small table ("column", "empty cells") as well as
  printing. `show()`, `show_first_rows()` and `show_last_rows()` still give back nothing, as `print()` and Polars
  `show()` do (owner's decision, 2026-11-30), so the Python prompt shows a table once; `show_first_rows(2.7)` and
  an endless number stop with a plain message.
- **Stacking tables.** `add_rows_from([first, second])` adds the rows of several tables; tables with different
  columns are stacked with empty cells where a column is missing, and a note names those columns.

### Added: `with sdata.hide_answer_lines():` hides the answer lines inside a block; notes still show (2026-11-30)

A new word, approved by Manish 2026-11-30, used as a with-block, in a loop for example:

```python
with sdata.hide_answer_lines():
    for name in table.get_column_names():
        counts = table.count_rows(for_each_group_in=name)
```

Inside the block simplydata's words do not print their answer sentences, "Method:" lines or result tables. Every word
gives back the same value as outside. Still shown: every line that starts with "Note:" (and the lines of the same word
right after it that are indented deeper than the note), errors, warnings, your own `print()`, the `show_` words and
`sdata.help`; charts are still drawn. The sentences come back when the block ends, also when an error stops it. Blocks
inside blocks work, and a block in one thread never hides another thread's lines (threads started inside a block are
not quiet). Inside the block `sys.stdout` answers as the real output (encoding, `isatty()`, `fileno()`, `buffer`). Called without `with`, nothing is hidden, and the next word says once that
it works as a block. `sdata.help("quiet")` (and silent, verbose, suppressMessages, invisible, redirect_stdout,
capture_output, mute, hush) points to it.

### Added: several rows in `table.show(rows=)` and `table.get_cell_at(row=)` (2026-11-30)

Approved by Manish 2026-11-30, with no new names. `table.show(rows=range(3, 6))` shows rows 3, 4 and 5 (every
column, each row with its own number, the table unchanged), and `rows=[9, 3]` those rows in that order;
`table.show(rows=10)` still shows the first 10 rows. `table.get_cell_at(row=range(3, 6), column="marks")` gives
`[77, 73, 98]` on the marks table: simplydata numbers for a column of numbers, else a plain list; `row=[3, 5, 9]`
keeps that order and `range(3, 6, 2)` takes rows 3 and 5. Positions count from 1, as everywhere; a row that does not
exist (60 in a table of 54 rows, or 0) stops with a sentence that names it.

### Added: an error says when an earlier step of the same line changed the table (2026-11-30)

`table.keep_rows_by_position(3, to=5).get_columns("marks")` keeps rows 3 to 5 and then stops (there is no
get_columns). The error now ends with "Note: an earlier step on this line had already changed the table (keep rows 3
to 5); table.undo() takes it back." The line is added only when the change was made by an earlier call of the same
statement in the same run of your code and is still the table's last step; where your source cannot be read
(`python -c`), nothing is added.

### Changed: `table.run_on_each_group` shows the notes of the words inside your function (2026-11-30)

It uses the same rule as `sdata.hide_answer_lines()`: the answer sentences of the words inside your function are
still left out, but their notes (a cell that could not become a number, rows left out ...) are now shown, so a
problem inside one group is no longer hidden. A `show_` word inside your function now shows what it was asked to.

### Changed: notes that did not start with "Note:" now do (2026-11-30)

Lines that warn about something left out or changed now start with "Note:", so they stay visible inside
`hide_answer_lines()`: an empty sheet left out by `sdata.table(..., sheet="all")`, cells that could not become numbers
or dates, the count column and the rows with a count of 0 left out by `repeat_each_row_by`, the rows without a match
left out by `join_with` (nearest), White's test, the Hosmer-Lemeshow test and the variance inflation factors left out,
trim and fill left out with another test method, the people afex left out of a repeated-measures ANOVA, and the Q-Q
picture left out for yes/no and counts.

### Fixed: `table.get_row()` keeps whole numbers whole (2026-11-30)

On a pandas table whose kept columns all held numbers, one of them decimals, `table.get_row(3)` gave whole numbers as
decimals (`{"hours": 7.6, "marks": 77.0, "height": 144.0}`): pandas `df.iloc[2]` puts a row into one kind. Each cell
is now read from its own column, as Polars `df.row(2, named=True)` does, so `marks` is 77. The same upcast is fixed in
`describe_columns` (the smallest and biggest values next to the average), the sentence of `find_total_of` and the
other summaries of several columns, and the web page's pointing box (`show_when_pointing`). Big whole numbers (above
2^53) stay exact.

### Added: matplotlib gallery, batches 3 and 4 (axis lines and ticks, text and legend, looks, output, distributions, polar charts, pies, page layout) (2026-11-29)

The jobs of the gallery examples of these families can now be drawn with simplydata words (names approved by Manish
2026-11-29). Four new words:

- `chart.put_axes_through_zero(with_arrows=True)`: the axis lines cross at 0, with arrows at their ends
  (`with_arrow=` is accepted too).
- `chart.use_frame_colour("white")` (`use_frame_color`): the frame lines, ticks, their numbers and the axis names in
  one colour.
- `chart.add_to_legend("Flood level", colour="red", drawn_as="line")`: a legend entry of your own (`"line"`, `"dot"`
  or `"box"`).
- `chart.add_third_y("wind_speed")`: a third y-axis, set apart on the right, after `add_second_y`.

New options and values:

- `hide_frame("top", "right")` hides only those sides; `move_out=10` sets the other lines apart from the data.
- `put_ticks_x` / `put_ticks_y`: `labels_between=True` (names in the middle between ticks), `where="top"` /
  `"right"` / `"both"` (on a chart with a second scale, the ticks of that scale), `grouped_by="year"` (a second row
  of names for the larger groups).
- `write_ticks_x_as` / `write_ticks_y_as`: `starting_with="$"` and `ending_with=" km"`; the values `"short dates"`,
  `"short numbers"` (12 k, 3.4 M; `"engineering"` means the same) and `"multiples of pi"` (`"pi"`).
- `use_scale_x("leave out missing dates")`: dates with no rows leave no empty stretch.
- `write_title_on_top(where="left")`, `label_x(where="right")`, `label_y(where="top")`.
- `write_note(across_chart=True)`: big, faint, slanted text across the chart (a watermark).
- `use_font("LaTeX")`: all the text set by LaTeX (LaTeX must be installed).
- `use_style("hand drawn")` (`"xkcd"`), and matplotlib's own style sheets by their names (`"ggplot"`,
  `"fivethirtyeight"`, `"bmh"`, `"Solarize_Light2"`, `"petroff10"` ...); `use_colours(from_colour_list="petroff10")`
  and matplotlib's other colour lists.
- `chart.save("report.pdf", with_more_pages=[b, c])`: one PDF, one chart on each page.
- `with_no_gaps=True` on `sdata.put_side_by_side`, `put_one_above_other` and `put_in_rows_and_columns` (the charts
  touch); `with_close_up_lines=True` on `put_one_above_other` and `put_side_by_side` (each chart a close-up of part of
  the one before, joined by two lines).
- `draw_boxes`: `notched=True`, `with_average_mark=True`, `whiskers_reach=` (1.5 box heights, two percents such as
  `[5, 95]`, or `"all values"`); and boxes from numbers already worked out with `median=`, `middle_half=[low, high]`
  and `whisker_ends=[low, high]` (matplotlib `bxp`).
- `draw_histogram`: `back_to_back=True` (two groups of `colour=` in the same bins, one up and one down: a
  back-to-back histogram or population pyramid) and `weights="column"`.
- `draw_violins`: `drawn_as="bars"` (each group a histogram on its side, one scale for all) and `inside=` (`"box"`,
  `"quartile lines"`, `"dots"` or None).
- `draw_dots(with_oval=True)` (`with_ellipse=` means the same): for each colour group, the oval that holds about 95 %
  of the dots if they are normal (or a share such as 0.68), the gallery's confidence ellipse.
- `draw_polar(drawn_as="lines")` (with a legend for `colour=`) and `drawn_as="bars"`.
- `draw_pie`: `break_down="Approve", by="age group"` (bar of pie), `with_lines_to_names=True` (names outside with
  leader lines) and `grouped_by="continent"` (a nested pie); one of the three at a time.
- `pattern_colour=` (`pattern_color=`) on every word with `hatched=`: `draw_bars`, `draw_area`, `draw_histogram`,
  `draw_pie` and `draw_contour`.
- Pointers from matplotlib names: `SubplotZero`, `axisartist`, `spines`, `tick_top`, `tick_right`, `EngFormatter`,
  `ConciseDateFormatter`, `xkcd`, `PdfPages`, `supxlabel`, `supylabel`, `addfont`, `usetex`, `color_sequences`,
  `BboxConnector`, `hspace`, `parasite_axes`, `notch`, `showmeans`, `whis`, `bxp`, `boxplot_stats`, `bihistogram`,
  `inner`, `quart`, `showmedians`, `confidence_ellipse`, `bar_of_pie`, `nested_pie`, `hatchcolor`.

Changed and fixed:

- A title, caption or note longer than the chart now goes onto more lines by itself (it ran off the page).
- `use_font` takes a font file (`"fonts/MyFont.ttf"`); it stopped with "cannot find the font".
- `use_style("ggplot")` and the other matplotlib style names work; they were refused.
- On a round chart, `write_note(x=90, y=2)` reads x as the angle in the chart's own turn (degrees, hours ...); it was
  read as radians.
- A page of charts takes `label_x` and `label_y` (one name for the whole page; they stopped with an error), and a page
  can be one of the charts of a bigger page, keeping its own title (it was refused).
- `chart.get_text_drawn()` kept a text with one `$` (a tick written `$40.00`) as it is drawn; it took the `$` for
  maths and dropped it (found by this batch's reliability case).
- The symmetric log, asinh, logit and square-root scales already worked (`use_log_scale_y(through_zero=True)`,
  `use_scale_y(...)`); they now have a test.

### Added: matplotlib gallery, batches 1 and 2 (colour scale and colour bar, contours, hill shading, lines and bands, the hat graph, error bars, spectra) (2026-11-29)

The jobs of the gallery examples of these families can now be drawn with simplydata words (names approved by Manish
2026-11-29); 3D error bars come with the 3D batch, and a heat map on a curved grid is left to `chart.as_matplotlib()`.
Four new words:

- `chart.put_colour_bar_inside("top right")` (`put_color_bar_inside`): the colour bar small, inside the chart.
- `chart.show_counts_on_colour_bar()` (`show_counts_on_color_bar`): a small histogram along the colour bar.
- `chart.shade_where("rain > 5")`: shade every stretch of x where a written condition is true.
- `chart.write_names_at_end_of_lines()`: each line's name at its end, instead of a legend.

New options and values:

- `use_colour_scale`: `colour_for_empty_cells=`, `colour_below=`, `colour_above=`; `stretch="square root"` (or a
  power); `log="both signs"` with `log_from=` (a log scale on both sides of 0).
- `with_one_colour_bar=True`, `"each row"` or `"each column"` on `sdata.put_side_by_side`, `put_one_above_other`,
  `put_in_rows_and_columns` and `draw_one_chart_for_each_group_in`: one colour scale and one bar.
- `draw_heatmap`: `smoothed=`, `transparency=` a column, `with_true_spacing=`, `only_non_zero=`,
  `with_height_lines=`, `light_from=` (hill shading), and one strip of squares with `x=` and `value=` alone.
- `draw_contour`: `with_numbers=`, `with_decimals=`, `hatched=`, `only_at=`, `mark_side=`; on a full grid, empty cells
  now leave a hole instead of a made-up height. `draw_surface(light_from=)`.
- `draw_lines`: `dashed=[6, 2]`, `with_dots_every=`, `colour_changes_with=`, `empty_cells="break the line"`.
- `draw_area`: `joined_by="steps"`, `down_to=`, `stacked="around the middle"` and `stacked="stream"`.
- `draw_band(y=...)` lies on its side; `write_names_on_dots` also names the tips of `draw_sticks`.
- `draw_bars(drawn_as="hats")`: the hat graph.
- `draw_error_bars`: `column_x=`, `column=["below", "above"]`, `every=`, `with_arrow="down"` / `"up"` / a column,
  `drawn_as="rectangles"`, and error bars on `draw_polar`.
- `draw_spectrum` and `table.find_spectrum_of`: `show="angle"` and `show="phase"`; `draw_spectrum` with two columns:
  `show="cross power"` and `show="coherence"` (or `"follow each other"`). The time column is now given by name,
  `sorted_by=` (the second place in the brackets now takes a second column).
- Option names take the American spelling as any part of the name (`color_below=`, `with_one_color_bar=`).
- Pointers from matplotlib names: `fill_betweenx`, `stairs`, `spy`, `clabel`, `LightSource`, `hillshade`,
  `angle_spectrum`, `phase_spectrum`, `csd`, `cohere`, `LineCollection`, `SymLogNorm`, `PowerNorm`.

After review: lines drawn with `empty_cells="break the line"` or a curve (`joined_by=`), and the names of
`write_names_at_end_of_lines`, take the colours of the normal lines, also for groups of numbers (sorted, as seaborn
colours them); the hat graph's base is the group `draw_bars` lists first; `shade_where` finds bars, boxes and other
group axes by their places; `draw_surface` keeps joining across an empty height (only `draw_contour` leaves a hole).
Plain messages now stop `with_one_colour_bar=` on charts with other `log_from=` or `stretch=` or with `light_from=`,
options `draw_heatmap` would otherwise ignore, colour groups on a two-column `draw_spectrum`, and the old
`draw_spectrum("signal", "time")`.

### Added: matplotlib gallery, batches 5 and 6 (3D charts, triangle meshes, flow arrows, Sankey bands and specialty charts) (2026-11-29)

The jobs of the gallery examples of these families can now be drawn with simplydata words (names approved by Manish
2026-11-29). Map projections wait for the maps phase and the picture examples for the images phase; cubes on a curved
grid are left to `chart.as_matplotlib()`. Eight new words:

- `chart.draw_contour_3d(x=, y=, z=)`: lines of equal height at their own height in a 3D box (filled bands normally;
  `drawn_as="ribbons"` pulls the lines out into ribbons); scattered points are joined by triangles.
- `chart.draw_sticks_3d(x=, y=, z=)`: a stick from the floor up to each point (a 3D stem chart).
- `chart.draw_cubes_3d(x=, y=, z=)`: cubes in a 3D grid (voxels); `block.start_chart().draw_cubes_3d()` on a block
  with three directions; `drawn_as="outside faces"` colours the outside of a box of values.
- `chart.draw_flow_arrows(x=, y=, part_x=, part_y=)` (`x_part=`, `y_part=` too): an arrow at each point (a vector
  field), from the parts, from `direction=` and `speed=`, or up the slope of a value (`slope_of=`);
  `drawn_as="wind barbs"` and `"flow lines"` (streamlines), `legend_arrow=` with `unit=`, `at_true_length=True`,
  `colour_changes_with="speed"`.
- `chart.draw_flow_arrows_3d(...)`: arrows in a 3D box.
- `chart.use_log_scale_z()`: a log scale on the height of a 3D chart.
- `chart.draw_triangles_between_points(x=, y=)`: the triangles that join scattered points (or your own,
  `triangles_from=`), coloured by a column with `colour=`, blended with `smoothed=True`.
- `chart.draw_flow_bands(links_from=, links_to=, strength=)`: a Sankey diagram.

New options and values:

- `draw_surface`: `colour=` (one colour), `with_height_lines="walls"` / `"floor and walls"`, `with_height_bands=`,
  `as_wires="along x"` / `"along y"`, `triangles_from=` (shapes that bend back over themselves).
- `draw_contour(smoothed=True)`: smooth lines from few scattered points (finer triangles, curved values).
- `draw_lines_3d`: `with_band_between=True`, `filled_down=True` with `down_to=` (a waterfall chart).
- `draw_bars_3d`: `drawn_as="flat bars"` (one flat bar chart behind another), `with_bins=` (a histogram of two
  columns as 3D bars).
- `look_from(from_far_away=True)`: no perspective. `write_note(z=)`: a note at x, y, z in a 3D chart.
- `draw_error_bars(column_z=)`: error bars up and down a 3D chart.
- `draw_polar`: names in `angle=` give one spoke each (a radar chart); `drawn_as="area"` fills each group's shape.
  With names, `drawn_as="lines"` closes each loop without the fill and `drawn_as="bars"` draws one bar per spoke;
  `write_note(across_chart=True)` also works on a 3D chart.
- `draw_heatmap`: `drawn_as="squares by size"` (a Hinton diagram), `in_rings=True` (a bullseye).
- `draw_dots(packed_together=True)`: packed bubbles. `draw_bars(with_table_under=True)`: the numbers under the bars.
- A number in `x=`, `y=` or `z=` of `draw_dots_3d` and `draw_lines_3d` puts the points flat on that wall of the box.
- Pointers from matplotlib names: `quiver`, `quiverkey`, `barbs`, `streamplot`, `voxels`, `triplot`, `Triangulation`,
  `tripcolor`, `Sankey`, `table`, and for 3D charts (`Axes3D.`) `contour`, `stem`, `voxels`, `quiver`, `set_zscale`,
  `set_proj_type`, `errorbar`, `text` and `fill_between`.

Fixed:

- `write_note(x=, y=)` on a 3D chart drew the note at a wrong place; it now takes `z=`, and without it says so.
- `write_note(where=)` on a 3D chart stopped with a library error.
- The numbers on a log axis of a 3D chart are written plainly (2, 3, 20), not as "2 x 10^0".

### Changed: the Python words on all pairs of rows check their memory first (same answers; plain limits on very large data) (memory batch 2, 2026-11-28)

Each Python word that works on all pairs of rows, or makes a table of rows x rows, now works out its working memory
first (measured for each word, in bytes per pair of rows, per cell or per row) and, above the 2 GB one word may use
(or half of the free memory), stops with a plain sentence before it starts: the size, what it was to make, and the
way out, such as `table.keep_random_rows(8400, with_seed=1)` or a lighter word. Below the limit the answers are the
same as before (tests compare them with a rebuilt copy of the old table-building code). The limits at 2 GB:

- `find_distances_between_rows` and `find_distances_to_rows_of`: the tables are now built straight from NumPy (the
  same numbers, about a third of the memory: 16 bytes a cell instead of 57); about 8,400 rows (4,800 with
  `measure="yule"`); the sentence points to `find_nearest_rows_to` and `add_clusters` (k-means).
- `add_clusters(test_method="hierarchical")`: about 12,000 rows; `show="tree fit"` about 6,400 (its table is built
  from NumPy too: 80 bytes a pair instead of 249).
- `chart.draw_cluster_tree` (with or without `order_leaves_best=True`): about 7,900 rows;
  `chart.draw_heatmap(cluster=True)`: about 12,000 rows or columns; `with_numbers=True`: about 166,000 squares.
- `fit_line(test_method="theil-sen")` and `"siegel"`, and `find_trend_of`: about 7,400 rows or readings.
- `join_with(keep="every combination")` and `join_with(where=)`: about 83 million cells of the joined table
  (`where=` counted 20 million pairs before, whatever the columns).
- `add_missing_combinations_of`: the unique values of each column are multiplied first; about 42 million cells.
- `repeat_each_row_by`: the total of the counts, checked before the rows are made.
- `compare_distributions_for(show="wasserstein distance")` with several columns: about 800,000 pairs of values of the
  two largest groups; `find_correlation_between(test_method="multiscale graph")`: about 3,500 rows.
- `find_sensitivity_of`, `compare_shape_to` (its simulated samples) and the power simulations of
  `find_chance_of_finding` / `find_how_many_needed`: their samples, checked before SciPy draws them.
- Two plain limits on time: `fit_line(test_method="passing-bablok")` takes at most 10,000 rows (R mcr works on
  about 50 million slopes there) and `find_values_at(joined_by="smooth surface")` at most 5,000 points (its system
  grows with the cube of the points); the sentences suggest `test_method="deming"` and `joined_by="straight lines"`.

`sdata.use_memory_up_to(gigabytes=8)` raises the memory limit for the session. For builders: MAINTAINING.md, "The
memory guard", point 5; 28 places came off the allowlist of `tests/test_no_unguarded_all_pairs.py` (3 left, for
memory batch 5).

### Changed: a pandas table drops its row index when it is made

- simplydata tables keep no row index, and `sdata.table(df)` now drops the index as the table is made (as every
  step already did), so every word works on the rows in the order they stand; the index is not kept as a column,
  and your own `df` keeps it. Row order and values were always right; no answer changes.
  Until now the index stayed until the first step, so `table.as_pandas()` straight after `sdata.table(df)` gave it
  back. A new test runs 51 words on a table with a shuffled index (unsorted numbers, text, repeated labels, two
  levels, dates, a named index) and on the same table numbered 0, 1, 2 ..., on both engines: the answers are the
  same row by row, with one column of each kind (True/False with empty cells, nullable yes/no, categories, text,
  dates, numbers, mixed values).
- Mind pandas itself: `pd.DataFrame({"flag": pd.Series([True, None, False]), "sales": [10, 20, 30]},
  index=[2, 1, 0])` lines the Series up by its labels before simplydata sees the table, so flag is already
  False, empty, True in `df`. Give the column as a list (or `.to_numpy()`) to keep the order you typed.

### Changed: the audit after batches 29-32 (the final numbers integration)

Every public name of the namespaces below was typed into `sdata.help()` again with batches 29-32 joined (pandas 3.1.1,
Polars 2.1.0, NumPy 2.5.4, SciPy 1.18.1, SymPy 1.14.0, seaborn 0.13.2), and each answer was classed by the audit's
second classifier (a name whose help says a job "is left to" the library counts as a hand-over, never as a pointer):

| library | names | word or pointer to a word or option | hand-over (to build) | left on purpose | networks phase | coming later | types, classes, settings | not covered |
|---|---|---|---|---|---|---|---|---|
| pandas | 800 | 695 | 1 | 103 | 0 | 0 | 1 | 0 |
| Polars | 958 | 812 | 1 | 144 | 0 | 0 | 1 | 0 |
| NumPy | 986 | 748 | 0 | 128 | 0 | 2 | 108 | 0 |
| SciPy | 1612 | 1251 | 0 | 198 | 100 | 22 | 41 | 0 |
| SymPy | 1265 | 860 | 5 | 244 | 5 | 131 | 20 | 0 |
| seaborn | 98 | 98 | 0 | 0 | 0 | 0 | 0 | 0 |

The 7 hand-overs still to build: `pd.DataFrame.style` and `pl.DataFrame.style` (cell formats other than the colour
scale of a .html file), SymPy `Matrix.copyin_list` and `Matrix.copyin_matrix` (a block copied into a place other than
the diagonal or a triangle), `Matrix.row_op` and `Matrix.zip_row_op` (a row made by a function of your own) and
`sympy.stats.ChiNoncentral`. Checked: pandas DataFrame, Series, groupby, `.str`, `.dt`, the top level and the
rolling, expanding, ewm and resample objects; Polars DataFrame, Series, expressions, `.str`, `.dt`, `.list`,
group_by and the top level; NumPy's top level, `linalg`, `fft`, a Generator, `np.random`, array methods,
`np.polynomial`, `np.ma` and `np.strings`; SciPy `stats` (with `qmc`), `optimize`, `integrate`, `interpolate`,
`signal`, `linalg`, `special`, `fft`, `ndimage`, `spatial` (with `distance` and `transform`), `sparse` (with
`sparse.linalg` and `csgraph`), `cluster`, `io` and `constants`; SymPy's top level, `Matrix` methods and
`sympy.stats`; seaborn and `seaborn.objects`. Not checked name by name: `np.char`, `np.rec`, `np.emath`, `np.lib`,
`np.testing`; SciPy `odr`, `datasets`, `differentiate`, `misc`; SymPy's other submodules; pandas `.cat`, `.sparse`,
`.plot`, Index methods, `pd.api` and date offsets; Polars LazyFrame, `.cat`, `.struct`, `.arr`, `.bin`, `.name`,
`.meta` and the selectors. (`np.expm1x`, which appears on NumPy only after SciPy is imported and is NumPy's `expm1`,
is not a NumPy name and is left out of the count.)

- Help for `pd.read_hdf`, `DataFrame.to_hdf`, `Series.to_hdf`, `pd.HDFStore` and `pl.read_ods` now points to
  `sdata.table("store.h5", in_table=...)`, `table.save("store.h5", in_table=...)` and `sdata.table("sheet.ods")`
  (batch 31 built them; their help still said they were left to pandas and Polars).
- The exact grid's `multiply_as_matrix_by` takes `other_first=`, as the grid of numbers does since the renames of
  batch 31; `from_the_left=` works for good as its other name.
- CI: the ubuntu Python 3.12 job installs odfpy, so the .ods test writes its file and runs (`[files]` already brings
  PyTables and fastexcel to every job).

### Added: batch 29: SymPy's matrix steps on grids (hand-over classes M1-M9)

Approved by Manish 2026-11-28 (hand-over classes, "BUILD proposals" M1-M9). 81 of the 82 SymPy names that handed
over for now point to a word; every new word works on a grid of numbers and on an exact grid
(`sdata.number_grid(..., exactly=True)`).

- `grid.find_staircase_form()`: the row echelon form (SymPy `echelon_form`); `reduced=True` the reduced one (`rref`,
  pivot columns printed); `together_with=` carries a right side through the same steps (`rref_rhs`). On a grid of
  numbers SymPy works on the numbers as exact fractions (NumPy and SciPy have no row echelon form).
- `grid.do_row_step(...)` and `grid.do_column_step(...)`: one elementary operation at a time: `"swap"`
  (`rows=[1, 2]`), `"multiply"` (`row=`, `by=`), `"add"` (`row=`, `times=`, `of_row=`), `"reorder"` (`order=`); the
  column word takes `columns=`, `column=` and `of_column=`. SymPy `elementary_row_op`, `elementary_col_op`,
  `permute_rows`, `permute_cols` on an exact grid; NumPy `take`, `multiply` and `add` on a grid of numbers.
- `grid.find_fact(...)`: `"adjugate"`, `"cofactors"`, `"cofactor"`, `"minor"` and `"minor grid"` (`row=`,
  `column=`), `"characteristic polynomial"` (in the letter x), `"row space"`, `"left eigenvectors"`, `"jacobian"`
  (`letters=`, on a column of formulas) and `"unit length"` (SymPy `adjugate`, `cofactor_matrix`, `cofactor`,
  `minor`, `minor_submatrix`, `charpoly`, `rowspace`, `left_eigenvects`, `jacobian`, `normalized`).
- `grid.check_if_grid_is(...)`: 17 new kinds: `"positive definite"`, `"positive semidefinite"`, `"negative
  definite"`, `"negative semidefinite"`, `"mixed signs"`, `"diagonalizable"`, `"power becomes zero"`,
  `"anti-symmetric"`, `"square"`, `"all zeros"`, `"identity"`, `"almost upper triangle"`, `"almost lower
  triangle"`, `"strongly diagonally dominant"`, `"weakly diagonally dominant"`, `"staircase form"`, `"with
  letters"` (SymPy `is_positive_definite`
  ... `is_symbolic`). Plain names, with the textbook names as other names: "mixed signs" (indefinite), "power
  becomes zero" (nilpotent), "almost upper triangle" and "almost lower triangle" (upper and lower Hessenberg),
  "staircase form" (row echelon form), "anti-symmetric" (skew-symmetric). On a grid of numbers the definite kinds
  come from SciPy `eigvalsh` on the symmetric part, an eigenvalue within n x machine epsilon x the biggest of 0
  counting as 0 (`within=` sets another tolerance); "diagonalizable" and "power becomes zero" are SymPy's answers on
  the numbers as typed, with a note for decimals; the others are read from the cells with NumPy and SciPy
  `bandwidth`.
- `grid.break_down(test_method=...)`: `"diagonal form"` (SciPy `eig`; SymPy `diagonalize` on an exact grid),
  `"rank"` (SymPy `rank_decomposition`) and `"two diagonals"` (the bidiagonal form, SymPy
  `bidiagonal_decomposition`; "bidiagonal" works too); an exact grid also
  takes `"jordan"`.
- `grid.take_inverse(modulo=26)`: the inverse modulo a whole number, as in the Hill cipher (SymPy `inv_mod`).
- `grid.add_rows([[...]], before_row=2)` and `grid.add_columns([[...]], before_column=2)`: rows and columns put in
  (NumPy `insert`; SymPy `row_insert`, `col_insert`); whole numbers become decimals when a decimal comes in.
- An exact grid now also takes `remove_rows_by_position`, `remove_columns_by_position`, `keep_rows_by_position`,
  `keep_columns_by_position`, `replace_part`, `rotate(by_degrees=90)`, `add`, `multiply_as_matrix_by`,
  `check_if_same_as` and `take_matrix_function` (SymPy `row_del`, `col_del`, `extract`, `rot90`, `add`,
  `multiply`, `rmultiply`, `equals`, `pow`, `analytic_func`), and `sdata.number_grid(kind="blocks", of=...)` with an
  exact grid among the blocks gives an exact grid (SymPy `hstack`, `vstack`).
- Help pointers: SymPy's `Wald`, `BoundedPareto`, `MultivariateBeta`, `MatrixNormal`, `MatrixStudentT`, `Coin` and
  `Die` point to `sdata.distribution("inverse gaussian")`, `"truncated pareto"`, `"dirichlet"`, `"matrix normal"`,
  `"matrix t"`, `"bernoulli"` and `"whole number uniform"`, each with the parameters checked to give the same
  density (MatrixStudentT's Omega is the column spread and Sigma the row spread). `ChiNoncentral` keeps its
  hand-over: it is the noncentral chi distribution, not the noncentral chi-square (its square is).
- 46 underneath entries, 46 reliability cases (45 on the iris correlations and AirPassengers, against NumPy, SciPy,
  SymPy and R; the Jacobian against the slopes worked out by hand), 10 method-basis entries, help examples and the
  "From SymPy" and "From NumPy and SciPy" chapters.

### Added: batch 30, windows and groups (the pandas and Polars completion, W1-W9)

Approved by Manish 2026-11-28 (handover_classes_2026-11-28.md, rows W1-W9; names chosen with
word_choice_method.md and scored with score_words.py). The 65 hand-overs of these jobs (38 pandas, 27 Polars) now
point to a word or option. pandas and Polars tables give one answer, and every new value is tested against pandas'
and Polars' own answers (tests/test_windows_groups.py), has an entry in `simplydata._underneath`
(windows_groups.py), a case on real data in the reliability study (AirPassengers, Seatbelts, warpbreaks:
validation/cases_underneath_windows_groups.py) and a basis for its default (docs/how_simplydata_chooses.md).

- `add_running_column(show=...)`: "median", "standard deviation", "variance", "skewness", "kurtosis",
  "percentile" (percent=), "standard error", "count of different values", "rank", "first", "last", and
  "correlation" or "covariance" (with_column=): one list of summaries for running and rolling (pandas
  `expanding()`, Polars `cumulative_eval`).
- `by_running=` on `add_running_column` and `add_rolling_column`: your own function on the rows so far or on each
  window; it gets the filled values as a list of numbers (pandas `expanding().apply`, `rolling().apply`; Polars
  `cumulative_eval`, `rolling_map`).
- `add_rolling_column(show=...)`: "first", "last", "count of different values", "rank" and "standard error"
  (pandas `rolling()`; Polars `rolling_rank`, and `rolling_rank_by` with `window="7 days"`).
- `add_rolling_column(window_shape="hann")`: a weighted window, any window of `sdata.make_window_shape` (pandas
  `rolling(win_type=)` with SciPy's windows).
- `add_rolling_column(weights="exponential", half_life=, span= or alpha=)`: the exponentially weighted
  "standard deviation", "variance", "total", "correlation" and "covariance" (pandas `ewm()`, Polars `ewm_std`,
  `ewm_var`, `ewm_sum`); `half_life="2 days"` with `sorted_by=` a date weighs by time (Polars `ewm_sum_by`).
  `start_from_first_value=True`, the default, is pandas `adjust=False`, the weights of
  `add_smoothed_column(test_method="exponential")`; `start_from_first_value=False` gives the pandas and Polars
  default (`adjust=True`); both are tested against pandas `ewm`. `empty_cells="keep"` (the default, pandas
  `ignore_na=False`) or `"leave out"`; the row of an empty cell stays empty.
- `needs_at_least=` on `add_rolling_column`: the fewest filled values before an answer (pandas `min_periods`,
  Polars `min_samples`).
- `add_running_column("so_far", across=["q1", "q2", "q3"], show="total")`: from left to right across columns, one
  new column for each (pandas `cumsum(axis=1)`, Polars `cum_sum_horizontal`, `cum_fold`).
- `add_column(..., for_each_group_in="date", every="month")`: a value for each row from its own month (pandas
  `resample().transform`); `add_missing_dates(..., with_the="nearest")`: the new rows take the values of the
  nearest date (pandas `resample().nearest`).
- New word `table.run_on_each_group(my_function, for_each_group_in="class")`: your own function on the rows of each
  group, the answers joined into a new table (pandas `groupby().apply`, Polars `group_by().map_groups`).
- `fill_empty_cells_in(..., with_the="value above" or "value below", sorted_by=, for_each_group_in=)`: the value
  above (below) inside each group (pandas `groupby().ffill()`, Polars `forward_fill().over()`).

Help for `groupby.ffill`, `groupby.bfill`, `groupby.apply`, `pl.Expr.rolling_rank`, `df.ewm().adjust` and the other
covered names now points to these words instead of the hand-over (the tests that asked for the hand-over were
changed only for that reason). The From pandas chapter teaches the new options, and its counts are now: pandas 673
names lead to a word or option and 20 hand over for now; Polars 770 and 40.

### Added: batch 31: pandas and Polars text, dates, files and JSON (families for 100 %, batch 31)

Approved by Manish 2026-11-28 (T1-T15). Each works on pandas and Polars tables and gives one answer on both:

- `table.fill_text_to_length_in("code", to_length=8, at="end", with_character="-")` fills text up to a length at the
  end, the start or both ends (pandas `str.pad`, Polars `str.pad_start` / `str.pad_end`); `add_zeros_in_front_of`
  stays for zeros in front of numbers written as text.
- `table.turn_into_sentence_case("comment")`: a capital for the first letter of the whole text only (pandas
  `str.capitalize`, on both engines).
- `table.turn_into_standard_characters("species", form="NFC")`: one way of writing accented letters, so "é" typed
  two ways matches (pandas `str.normalize`).
- `table.split_column("raw", written_as="json")`: JSON text in a column becomes one column for each field (Polars
  `str.json_decode` and `unnest`); a record (struct) column, as Parquet files keep them, splits without
  `written_as=`.
- `table.add_column_with_part_of_text("site", from_column="raw", from_json_path="site.name")`: one value out of JSON
  text (Polars `str.json_path_match`).
- `table.change_part_of_date_in("visit", part="year", to=2026)` sets one part of each date (Polars `dt.replace`); a
  date that would not exist stops with a sentence.
- `part="millisecond"`, `"microsecond"` and `"nanosecond"` on `add_column_with_part_of_date`, and
  `counted_in="milliseconds"`, `"microseconds"` and `"nanoseconds"` on `add_column(by_subtracting=...)` (Polars
  `dt.millisecond`, `dt.total_milliseconds` ...).
- File types by the end of the name: `.avro` read and written (Polars `read_avro`, `write_avro`), `.orc` read and
  written (pandas `read_orc`, `to_orc`), `.xml` written (pandas `to_xml`).
- `sdata.table("run.log", one_row_per_line=True)` reads a text file as one column, one row per line (Polars
  `read_lines`).
- `is_a_finite_number(marks)` and Python's own `"resit if took_resit else marks"` in formula text.
- `table.save("report.html", colour_scale_on=["marks", "hours"])` colours the cells by their value (pandas
  `Styler.background_gradient`).
- `numbers.work_on_bits("count zeros")`, `"count leading zeros"`, `"count trailing zeros"`, `"count leading ones"`
  and `"count trailing ones"` (Polars bit counts).
- `sdata.number_grid(table)` takes a table of numbers (then `grid.multiply_as_matrix_by`, as pandas `DataFrame.dot`).
- Four more text words (owner's decision D2): `table.turn_into_swapped_case("name")` (pandas `str.swapcase`),
  `table.turn_into_backwards_text("seq")` (Polars `str.reverse`), `table.repeat_text_in("code", how_many_times=3)`
  (pandas `str.repeat`) and `table.break_text_into_lines_in("note", line_length=40)` (pandas `str.wrap`);
  `DataFrame.clear` points to `table.keep_first_rows(0)`.
- `table.save("by_site/", one_file_for_each="site")` writes one file for each group (Polars
  `write_parquet(partition_by=)`; CSV files with a file name such as `"by_site/sales.csv"`).

The pandas and Polars names these close (`str.pad`, `str.center`, `str.capitalize`, `str.normalize`, `unnest`,
`str.json_decode`, `str.json_path_match`, `dt.replace`, `dt.millisecond`, `read_orc`, `read_avro`, `read_lines`,
`to_orc`, `to_xml`, `write_avro`, `is_finite`, the bit counts, `zip_with`, `dot`, `PartitionBy` ...) now point to
their words.

- HDF5 files (owner's decision D3): `sdata.table("store.h5", in_table="samples")` and
  `table.save("store.h5", in_table="samples")` (pandas `read_hdf` and `to_hdf`, with PyTables), and `.ods`
  spreadsheets read by Polars `read_ods` (with fastexcel); both are new optional packages of `simplydata[files]`.
- `sdata.table("by_site/")` reads back a folder that `one_file_for_each=` wrote.
- Review fixes: `one_file_for_each=` writes only into a new or empty folder, refuses group folders that Windows or
  macOS would count as one name (N1 and n1), writes a dot at the end, backslashes and Windows device names with %
  codes, and removes what it wrote if it stops half way; a failed ORC, Avro or XML save leaves no file behind;
  Avro saves times with a time zone as UTC times (with a note); XML refuses column names and control characters it
  cannot hold; a coloured web page writes cells and column names as text (never as HTML) and empty cells as empty;
  a pandas yes or no column with empty cells works in "a if yes_no else b" and `sdata.number_grid(table)`; a
  pandas record column keeps every field; JSON with a field named twice, NaN, whole numbers beyond 64 bits or two
  fields giving one column name stops with a plain sentence; `part="microsecond"` keeps the nanoseconds.

### Changed: 11 option names (old names still work)

Approved by Manish 2026-11-28 (retro name review). Each earlier name works for good as an other name, with a
one-line note (sdata.help("from_the_left=") names the word):
`analog=` is `continuous_time=` (`sdata.frequency_filter`), `basis=` is `written_as=` (`curve.show_pieces`),
`brewer_type=` is `brewer_kind=` (`sdata.pick_colours_with_sliders`), `colour_letters=` is `one_letter_colours=`
(`chart.use_style`), `digits=` is `how_many_digits=` (`formula.show_as_decimal`), `find_order_for=` is
`find_steepness_for=` (`sdata.frequency_filter` and the filter words), `from_the_left=` is `other_first=`
(`grid.multiply_as_matrix_by`), `over_lines=` is `one_term_per_line=` (`formula.show_as_latex`), and three
distribution parameters: `skew` is `asymmetry` (`sdata.distribution("stable")`), `terms` is `how_many_terms`
(`"irwin-hall"`) and `values` is `how_many_values` (`"boltzmann"`).

### Added: batch 32: SciPy and NumPy specialist words (hand-over classes S1-S7)

Approved by Manish 2026-11-28 (hand-over classes, "BUILD proposals" S1-S7). The 29 SciPy names and the 4 NumPy names
of S1-S7 that handed over for now point to a word or option; the parent library does every piece of maths.

- `sdata.make_spread_out_points("sobol", how_many=64, dimensions=2, between=[0, 1], with_seed=1)`: points that fill
  the space evenly (quasi-random points): `"sobol"`, `"halton"`, `"latin hypercube"`, `"poisson disk"`, `"normal"`
  (`averages=`, `covariance=`, as `sdata.distribution("multivariate normal")`) and `"multinomial"` (`tries=`,
  `chances=`, as `sdata.distribution("multinomial")`). SciPy `stats.qmc.Sobol`, `Halton`, `LatinHypercube`,
  `PoissonDisk`, `MultivariateNormalQMC`, `MultinomialQMC`; `between=` is `qmc.scale`, and the sentence gives the
  discrepancy (`qmc.discrepancy`) and the smallest distance between two points (`qmc.geometric_discrepancy`). A
  number of Sobol' points that is not a power of 2 gets SciPy's warning as a plain note.
- `table.find_distances_between_rows(measure=...)`: `"correlation"`, `"jensen-shannon"`, `"mahalanobis"`,
  `"standardized euclidean"`, `"squared euclidean"`, and on present / absent (a value above 0 is present, as
  `"jaccard"`) `"dice"`, `"rogers-tanimoto"`, `"russell-rao"`, `"sokal-sneath"` and `"yule"` (SciPy
  `spatial.distance.pdist`); what a measure cannot compare is refused in a sentence.
  `table.find_distances_to_rows_of(other, test_method="hausdorff")`: the Hausdorff distance each way, with the rows
  that are that far apart (SciPy `directed_hausdorff`).
- `linkage="centroid"`, `"median"` (straight-line distances only, as `"ward"`) and `"weighted"` on
  `table.add_clusters(test_method="hierarchical")` and `chart.draw_cluster_tree`; `show="tree fit"` gives each pair
  of rows with its distance and its height in the tree and prints the cophenetic correlation (SciPy `cophenet`);
  `chart.draw_cluster_tree(order_leaves_best=True)` turns the branches so that neighbouring leaves are as similar as
  possible (SciPy `optimal_leaf_ordering`).
- MATLAB files: `sdata.number_block("experiment.mat", values="signals")` (SciPy `io.loadmat`; without `values=` the
  variables are listed, `io.whosmat`), `block.save("out.mat")` (`io.savemat`, compressed) and
  `sdata.show_whats_inside("experiment.mat")`. MATLAB 7.3 files (HDF5), text, cells and structs are refused in a
  sentence; web addresses are refused as for netCDF files.
- `skipping_dates=["2026-12-25", "2026-12-26"]` on `sdata.make_run_of_dates(..., every="working day")` (NumPy
  `busdaycalendar(holidays=)`, `is_busday`, `busday_offset`) and inside the formulas
  `count_working_days(start, end, skipping_dates=[...])` and `add_working_days(date, 10, skipping_dates=[...])`
  (Polars `holidays=` on both engines).
- `from_the_end=True` on `table.split_column` (splits at the last separators, pandas `str.rsplit`) and on
  `table.add_column_with_part_of_text(position_of=)` (where the last one starts, pandas `str.rfind`), on both
  engines.
- Help pointers: `scipy.signal.correlation_lags` points to `table.find_correlation_between(..., rows_back=)`, whose
  column "shift" holds the lags; the SciPy and NumPy names above point to their words.
- 29 underneath entries, 29 reliability cases (iris, mtcars, the US state centres, AirPassengers and the dune
  meadows, against SciPy, NumPy, pandas and R), 9 method-basis entries, help examples, and the "From NumPy and
  SciPy" and "From pandas and Polars" chapters.

### Changed: the R words on all pairs of rows check R's memory first (same answers; plain limits on very large data) (memory batch 3, 2026-11-28)

R runs inside the Python process, with no memory cap of its own, so a big table could fill the computer's memory
from R. Each R word that works on all pairs of rows now works out R's own working memory first (measured for each R
calculation, in bytes per pair of rows) and, above the 2 GB one word may use (or half of the free memory), stops
with a plain sentence before R starts: the size, what it was to make, and the way out, such as
`table.keep_random_rows(3900, with_seed=1)`. Below the limit the answers are exactly the same as before (the R code
is unchanged; a test pins it). The limits at 2 GB:

- `add_principal_coordinates`: about 4,600 rows (192 bytes a pair: the whole process, with the eigen
  decomposition's work memory, which R's own count leaves out). It is also faster: R `cmdscale` now runs once instead of
  `how_many= + 1` times, and the goodness of fit for 1, 2 ... axes is worked out from its eigenvalues with
  cmdscale's own formula (the same numbers, bit for bit: checked against the old R code in 800 cases and in a test).
- `compare_profiles_of` (PERMANOVA and ANOSIM): about 3,900 rows; `show="contributions"` (SIMPER) counts the pairs
  of rows from two different groups and the columns (256 bytes a pair plus 48 bytes a pair and column).
- `find_correlation_between_profiles` (Mantel and Procrustes): about 5,000 rows.
- `add_nmds`: about 3,200 rows.
- `find_autocorrelation_of(x=, y=)` (Moran's I with every pair of places as neighbours): about 3,900 places. The
  sentence suggests `nearest=8`, but the word never switches to it by itself, because other weights give another
  Moran's I.
- `add_clusters`: the silhouette width is an extra figure, so above about 9,100 rows it is left out with a note and
  the clusters stay the same; `how_many="automatic"` (chosen by the silhouette width) and `show="silhouette"` are
  refused before R starts above that size.
- `explain_profiles_of` (db-RDA, R `vegan::dbrda` and its tests): about 3,500 rows (320 bytes a pair; corrected
  in the review of memory batch 3, which found only vegdist's share checked). Every R word that builds vegan
  distances also checks vegdist's own share (about 12,000 rows).
- `add_nmds` checks its size before the distances are made, also for the distances only R gives (`"hellinger"`,
  `"aitchison"`, `"robust aitchison"`), and `add_nmds` and `compare_profiles_of` check it before R is loaded.

`sdata.use_memory_up_to(gigabytes=8)` raises the limit for the session on a big computer. For builders:
`community_r.R_BYTES_PER_PAIR` and `places_r.MORAN_BYTES_PER_PAIR` (MAINTAINING.md, "The memory guard", point 4);
15 places came off the allowlist of `tests/test_no_unguarded_all_pairs.py` (27 left; 31 with the four places of batch 32).

### Changed: resampling runs in batches (same answers, far less memory) (memory batch 1, 2026-11-28)

Owner decision 2026-11-28: the memory batches come before the 0.3.0 launch, and every answer stays the same.

- The words that resample hand SciPy the resamples in batches of a few hundred MB at most (SciPy's `batch=`):
  `find_interval_of` (bootstrap), `explain(interval_by="bootstrap")`,
  `find_correlation_between(p_value_by="shuffling", interval_by="bootstrap")`, `compare_averages_of(p_value_by=
  "shuffling")` and `test_method="baumgartner-weiss-schindler"`, `compare_before_and_after(p_value_by="shuffling")`,
  `compare_shapes_of(shuffles=)` and the random tables of `compare_counts_of` (Fisher's test on bigger tables,
  `p_value_by="shuffling"`). SciPy draws the same random values in the same order, so every p-value and interval is
  exactly the same as before (a test checks each word). On a table of the usual size a bootstrap holds everything
  in one batch, so it is SciPy's own call, bit for bit. On big data in batches the draws are the same, but an
  interval whose statistic works on many resamples at once (a correlation, the effects of `explain`) can differ in
  the last digit (about 1e-15) on some computers: the linear-algebra library (Accelerate on macOS) adds a batch of
  another size in another order. Before, 9999 resamples of 20,000 rows
  needed about 6 GB, and the BCa interval also held every row x every row at once; now the memory grows with the
  rows only (9999 shuffles of 20,000 values: about 4.8 GB before, about 0.3 GB now).
- Fisher's test on bigger tables makes its random tables in batches that SciPy can always tell apart from one table
  (every batch holds more cells than the table's total count), so an 8 x 21 table of 23,000 rows works and gives the
  same p-value as before.
- Above 50,000 values (rows, for a correlation) the BCa interval of `find_interval_of` and
  `find_correlation_between(interval_by="bootstrap")` prints a note: it works the summary out once more for each
  value left out (the jackknife), so its time grows with the square of the values; the percentile bootstrap skips
  that step.

### Added: sdata.use_memory_up_to(gigabytes=) (memory batch 1, 2026-11-28)

Name approved by Manish 2026-11-28. A word that would need more than 2 GB of working memory (1 GB = 1,000,000,000
bytes), or more than half of the memory free at the time (on Linux, of what a container allows), stops with a plain
sentence before it starts: the size it would need, what it was making and the way out. The limit is the same on
every computer, so whether a word runs never depends on the machine. `sdata.use_memory_up_to(gigabytes=8)` lets
bigger jobs run on a big computer for the session (any number from 0.001); the answers never change.
`sdata.use_memory_up_to()` puts back 2 GB.

For builders: `_memory_guard.py` with `need_memory()`, and `tests/test_no_unguarded_all_pairs.py`, which fails for
any new all-pairs calculation without the guard (MAINTAINING.md, "The memory guard"). The words that compute all
pairs of rows get the guard in memory batches 2 and 3.

### Changed: every hand-over says why it stays one (hand-over decisions, 2026-11-28)

Approved by Manish 2026-11-28 ("Yes go ahead"). The final audit counted 1,016 names whose help hands over to the
parent library; a check of the audit found 129 more whose help names a word but leaves part of the job to the
library (its regex for "is left to ..." never matched). Each of the 1,145 now has a class, and `sdata.help()` says it:

- 629 are left to the library on purpose, each with a one-line reason: SciPy's physical constants and units (161,
  already plain names in `scipy.constants`), the masked arrays of `np.ma` (70; simplydata keeps an empty cell where
  NumPy masks a value), Polars' engines, settings, catalogs and cloud credentials (22; how Polars runs, not a data
  job, and simplydata makes no network connections), memory layout and storage types, SymPy's polynomial machinery
  and its tools for programming SymPy, pickle files (they can run code when read), and calls that are one short line
  in the library (`np.trim_zeros`, `table.as_polars().to_arrow()`). SymPy's tensors (G11) are counted as approved
  leave now too.
- 105 come with the networks phase: `scipy.sparse`, `sparse.linalg`, `csgraph`, Matrix Market files and a grid read
  as a graph.
- 155 are coming later: random processes and random matrices of `sympy.stats`, matrices written as letters, exact
  distributions SciPy does not have, and rare filter-design and rotation tools.
- 14 point to a word that already does the job: `np.polydiv` to `formula.divide_by`, `set_axis` to
  `rename_columns`, `pl.fold` and `pl.reduce` to `add_column(by_running=)`, `to_pandas` to `table.as_pandas()`,
  `Matrix.companion` to `sdata.number_grid(kind="companion")`, `Matrix.replace` to an exact grid's
  `find_value_at` and others.
- 242 are gaps that get words (batches 29-32: SymPy matrix steps such as `rref`, row operations, cofactors and the
  checks of a grid; pandas and Polars windows, own functions on groups, padding text, JSON and record columns,
  parts of a second, more file types; SciPy's spread-out points, distances and linkages). Their help is unchanged
  until the words are built.

The audit now reads: 4,221 names lead to a word or an option value, 242 hand over for now, 825 are approved leave,
105 come with the networks phase, 155 are coming later, and 171 are data types, classes, warnings and settings, of
5,719. The "How complete is simplydata?" paragraphs of the "From" chapters give the counts per library.

### Added: the proof of 100 %: the last help pointers, the final audit and the chapters (families for 100 %, batches 27-28)

Approved by Manish 2026-11-28 (plan section 4, G21). 5,719 public names were typed into `sdata.help()`:
pandas 3.1 (DataFrame, Series, groupby, `.str`, `.dt`, the top level and its classes, the rolling, expanding, ewm
and resample objects), Polars 2.1 (DataFrame, Series, expressions, `.str`, `.dt`, `.list`, group_by, the top level
and its classes), NumPy 2.5 (top level, `linalg`, `fft`, a Generator, `np.random`, array methods, `np.polynomial`,
`np.ma`, `np.strings`), SciPy 1.18 (stats with qmc, optimize, integrate, interpolate, signal, linalg, special, fft,
ndimage, spatial with distance and transform, sparse with sparse.linalg and csgraph, cluster, io, constants), SymPy
1.14 (top level, Matrix methods, sympy.stats) and seaborn 0.13 (with seaborn.objects). 4,336 lead to a word or an
option value, 1,016 to the hand-over with a one-line note, and 196 to the approved "leave" areas (SymPy sets, logic,
geometry, tensors and number transforms; no row index, list columns, lazy plans and pipe in tables; `einsum`,
`einsum_path` and `tensorinv`; `HalfspaceIntersection`). The other 171 are data types, classes, warnings and
settings, which simplydata chooses by itself; no other name is left without an answer. Not checked name by name:
NumPy's `char`, `rec`, `emath`, `lib` and `testing`, SciPy's `odr`, `datasets`, `differentiate` and `misc`, and
SymPy's submodules other than `stats`.

- Help pointers in bulk for the last names: pandas' and Polars' arithmetic and comparison methods (`sub`, `rmul`,
  `eq`, `is_close`), bins, ranks and positions (`bin`, `arg_sort`, `search_sorted`), rolling and exponential
  summaries (`ewm_std`, `rolling_skew`), readers and writers (`read_orc`, `write_delta`), options and memory layout;
  NumPy's constants (`np.pi`, `np.inf`, `np.nan`), `vectorize` and `apply_along_axis`; NumPy Generator's
  `rayleigh`, `zipf`, `logseries`, `noncentral_f` ...; SymPy's core classes and utilities (`Add`, `Mul`, `Dummy`,
  `Lambda`, `Wild`, `prod`, `count_ops`, `flatten`, `sift`, `numbered_symbols`, `topological_sort`, `timed` ...)
  and `gamma`, `digamma`, `beta`, `factorial2`, `E1`; seaborn.objects' `Mark`, `Stat`, `Move` and `Boolean`.
- `sdata.help("pl.DataFrame.show")` explains the word when a library's name with `pd.` or `pl.` in front is a
  simplydata word too, and an old name of a word (`pl.DataFrame.row`) gives the word.
- The manual chapters "From NumPy and SciPy" and "From SymPy" teach the family words in their topics
  (`take_function`, `polynomial`, `curve_through_points`, `find_best_pairing`, `take_matrix_function`,
  `find_edges`, `take_transform`, `find_roots`, `find_fact`, `show_as_code`, `check_solution`, exact grids ...);
  their lists of jobs left to the library now say which names have words. Each "From" chapter ends with a short
  "How complete is simplydata?" paragraph with the counts of the audit.

### Fixed: where the SymPy batches 22-26 meet batches 1-21

- Review of numbers-int-2: `np.concat` points to the word that joins in order, `np.e` to `exp(1)`, Polars
  `is_finite` keeps both bounds, `nan_max`/`nan_min` point to `find_biggest_of`/`find_smallest_of`, `over` to
  `for_each_group_in=`, `bitwise_count_ones` to `work_on_bits("count ones")`, `rolling_skew` to
  `show="skewness"`, `np.log2` to `take_log(base=2)`, `np.rint` to rounding to whole numbers and `pd.Series.size`
  to the count of values; Polars-only jobs (exponentially weighted spread, folds, struct and JSON columns,
  `clear`, `rolling_rank`) hand over to Polars; SymPy `deg` and `rad` point to `change_angles_to`.
- `formula.find_value_at` gives 0 for a true 0 that SymPy's `subs` leaves unsimplified
  (`sin(x)**2 + cos(x)**2 - 1` at 0.3), checked by SymPy `equals` under the time limit.
- `sdata.number_grid(..., exactly=True)` refuses `filled_with=`.
- `sdata.help("pl.DataFrame.show")` and `"pd.Series.size"` give the table's meaning when a pandas or Polars table
  is in front; `df.rolling(3).mean`, `df.expanding().sum`, `df.ewm(span=3).mean` and `df.resample("M").sum` have
  their own help namespaces.
- validation/README.md names the 155 closed-form checks of the reliability study.
- Second review of numbers-int-2: each probed part of a library (np.strings, np.ma, ndarray, sympy.Matrix,
  sympy.stats, cluster.hierarchy, sparse) has its own help list, so `np.strings.add` joins text and a pandas name
  never gets a SymPy or NumPy meaning; the jobs these parts leave to the library (SciPy constants, NumPy's bit
  generators, `stats.qmc`, most of `sympy.stats`) say so and count as hand-overs; the SymPy distributions simplydata
  has point to `sdata.distribution`; `df.ewm().mean` is `adjust=False`, `df.resample().bfill` takes the value
  below, `onenormest` is `find_size(kind="biggest column total")`, and `find_value_at` gives the exact value when
  SymPy shows that a tiny value is not 0.
- The maths family's formula names (batches 7-9) and the SymPy names of batches 22-23 both work in formula text; no
  name is in both tables.
- `sdata.number_grid` keeps `kind=` and `from_formula=` and gains `exactly=True`; giving both says which to leave
  out.
- Help pointers that waited for words now name them: `jn_zeros` and the SymPy polynomial makers point to
  `sdata.find_zeros_of` and `sdata.polynomial`; SymPy's `Identity`, `diag`, `BlockMatrix`, `Trace`, `banded` and
  `randMatrix` point to `number_grid(kind=...)`, `grid.get_part("diagonal")` and `make_random_numbers(rows=,
  columns=)`; `factorint` points to `numbers.find_prime_factors()` and `srepr` to `formula.show_as_code("sympy
  tree")`.
- Pointers of batches 24-26 that the pointer checks of batches 1-21 run: each call now runs (number facts on numbers
  where they have an answer, `make_random_numbers(with_seed=)`), and the exact-grid hand-over goes through
  `formula.as_sympy()`.

### Fixed: where the families for 100 % batches 1-21 meet

- Every choice simplydata makes in batches 1-21 has its basis in "How simplydata chooses methods" (113 new entries,
  783 in all), with 36 new references, each DOI checked in Crossref. Three "simplydata chooses" lines now say what
  the code does: `fit_curve(always=)` puts the biggest y first at a tied x when rising (R `isoreg`'s order),
  `show="differential entropy"` follows SciPy's automatic rule (van Es up to 10 values, Ebrahimi to 1000, Vasicek
  above), and a circular measure needs its unit.
- 15 options of batches 10-13 had no reliability case on real data; each now has one (AirPassengers, iris, mtcars)
  against NumPy, SciPy or SymPy and, except the Hankel transform, base R.
- Help pointers: names that a later batch gives a word (`logm`, `sqrtm`, `matrix_power`, `order_filter`, `hilbert2`,
  `correlate2d` ...) point to the word, not to the hand-over; `special.<name>` points only from names scipy.special
  has.
- The tests in CI install the `[files]` extra (Jinja2 for .tex tables, lxml for web-page tables), and the README
  lists both.

### Added: NumPy words for lists and grids of numbers, and one maker for polynomials (families for 100 %, batches 10-13)

Approved by Manish 2026-11-28 (plan section 2.4, G5, G8 and G17). Each word calls NumPy, SciPy or SymPy once, says
which in a plain sentence, has its help example, its "same underneath" box, reliability cases on real data
(AirPassengers, iris, mtcars) checked against NumPy or SciPy and, where it does the same, R, and tests against the
library itself. Positions count from 1, as everywhere in simplydata.

- Lists: `numbers.find_product()` (NumPy `nanprod`), `numbers.turn_into_changes(rows_back=, how_many_times=)`
  (`diff`, R `diff(lag =, differences =)`), `numbers.turn_into_slopes(time_step=)` (`gradient`),
  `numbers.count_in_bins(edges=)` (`histogram`, `histogram_bin_edges`, and `histogram2d` with `together_with=`),
  `numbers.find_bin_of_each(edges=)` (`digitize`, R `findInterval`), the set words `keep_numbers_also_in`,
  `remove_numbers_also_in`, `keep_numbers_in_only_one` and `join_numbers_with` (`intersect1d`, `setdiff1d`,
  `setxor1d`, `union1d`), `numbers.find_dot_product_with` (`dot`), `numbers.find_cross_product_with` (`cross`),
  `numbers.find_positions_where(is_above=)` (`flatnonzero`) and `numbers.find_size(kind=)` (`linalg.vector_norm`).
- New options: `turn_into_running_total(show="product")` (`nancumprod`), `sort(show="positions")` (`argsort`) and
  `sort(then_by=)` (`lexsort`), `remove_duplicate_numbers(show="positions" | "which number")` (`unique_all`,
  `unique_inverse`), `sdata.number_list(1, to=1000, how_many=4, spacing="log")` (`geomspace`),
  `change_angles_to(remove_jumps=True)` (`unwrap`), `replace_numbers_where(at_positions=, rules=)` and other numbers
  as `with_value=` (`put`, `select`, `copyto`), `take_cosine_transform(kind="sine" | "hankel", inverse=True)` (`dst`,
  `idct`, `idst`, `fht`, `ifht`), `grid.take_inverse(closest_possible=True)` (SciPy `pinv`, `pinvh`) and
  `grid.find_determinant(as_log=True)` (`slogdet`).
- Grids: `grid.multiply_as_matrix_by(other)` (`matmul`, `matvec`, `vecmat`, `linalg.multi_dot`),
  `grid.find_positions_where(is_above=)` (`argwhere`), `grid.add_border(width=, with_value=)` (`pad`), the grid parts
  `grid.get_part("upper triangle")` and `grid.replace_part("diagonal", with_value=1)` (G8: `diagonal`, `triu`, `tril`,
  their `_indices`, `fill_diagonal`), `grid.take_fourier_transform(over=)` (SciPy `fft2`, `rfft2`; back with
  `sdata.find_inverse_fourier_transform`), `grid.take_cosine_transform()` (`dctn`, `dstn`, `idctn`, `idstn`) and the
  size words `grid.find_rank()`, `grid.find_size(kind=)`, `grid.find_condition_number()` and
  `grid.find_column_space()` (`matrix_rank`, `matrix_norm`, `cond`, SciPy `orth`).
- `sdata.number_grid(kind=...)`: `"identity"`, `"diagonal"`, `"ones below diagonal"`, `"vandermonde"`, `"blocks"`
  (NumPy `eye`, `diag`, `tri`, `vander`, `block`), `"toeplitz"`, `"hankel"`, `"circulant"`, `"companion"`,
  `"fiedler"`, `"convolution"`, `"hadamard"`, `"hilbert"`, `"pascal"`, `"leslie"`, `"helmert"`, `"block diagonal"`
  and their inverses (SciPy linalg) and `"rotation"` (SymPy `rot_axis1-3`); `sdata.number_grid(from_formula="row *
  column", rows=3, columns=4)` (`fromfunction`); new word `sdata.make_coordinate_grids(x=, y=)` (`meshgrid`, and
  `indices` with `rows=` and `columns=`).
- New word `sdata.polynomial("legendre", degree=3)` (G5): one maker for the polynomials of NumPy, scipy.special and
  SymPy (Legendre, Chebyshev, Hermite, Laguerre, Jacobi, Gegenbauer and their shifted and generalized forms,
  cyclotomic, Swinnerton-Dyer, Bernoulli, Euler, symmetric, from roots, from numbers, through points), made exactly by
  SymPy as a formula, so every formula word works on it; each name is tested against scipy.special and
  numpy.polynomial.
- `sdata.help("np.argsort")`, `"np.linalg.pinv"`, `"np.fft.fft2"`, `"scipy.linalg.toeplitz"`, `"special.chebyt"`,
  `"np.polynomial.Hermite"`, `"sp.legendre_poly"` and the other names of plan section 2.4 point to the word. Left to
  NumPy, with a pointer to the hand-over: `einsum` (G17), `linalg.tensorinv`, `trim_zeros`.
### Added: SciPy optimize, integrate and interpolate (families for 100 %, batches 14-16)

Approved by Manish 2026-11-28 (plan section 2.6, G6). Each new value or word calls SciPy, prints the method in a plain
sentence, has its help text, its "same underneath" box and reliability cases (mtcars, stackloss, Lake Huron, and
closed-form answers for the words that take a formula), checked against SciPy and, where it does the same, R.

- Every search of `find_where_smallest`, `find_where_biggest` and `solve` now says plainly whether it settled
  (converged), after how many steps, and how many times the formula was worked out; the result table of
  `find_where_smallest` and `find_where_biggest` has a new column, "evaluations".
- `find_where_smallest(test_method=)`: `"golden section"` (golden-section search, SciPy `minimize_scalar(method=
  "golden")`; `"golden"` keeps its old meaning, Brent's method), `"newton conjugate gradient"` (Newton-CG, slopes from
  `scipy.differentiate`) and `"truncated newton"` (TNC, SciPy's central differences), which say that they need a
  smooth formula, and with `search="whole range"` `"grid search"` (SciPy `brute` over the grid points, then a polish
  that keeps to `between=`). SciPy's legacy names work as values: `fmin`, `fmin_bfgs`, `fmin_cg`, `fmin_cobyla`,
  `fmin_l_bfgs_b`, `fmin_ncg`, `fmin_powell`, `fmin_slsqp`, `fmin_tnc`, `brute`. A method that cannot keep to
  `between=` says when its answer is outside it.
- `solve(test_method=)`: `"fixed point"` for an equation written as `"x = cos(x)"` (SciPy `fixed_point`), and for
  several equations `"broyden second"`, `"diagonal broyden"`, `"anderson mixing"`, `"linear mixing"`, `"exciting
  mixing"` and `"newton-krylov"` (SciPy `root`); Broyden's method now runs to the same tight tolerance as these.
- `table.fit_curve(x=, y=, always="rising")` (or `"falling"`): the closest curve that never goes down, by isotonic
  regression (SciPy `isotonic_regression`, as R `isoreg()`, which pools the values at a tied x).
- New word `sdata.find_best_pairing(costs)`: pair each row with one column for the smallest (or `aim_for="biggest
  total"`) total, exactly (SciPy `linear_sum_assignment`, as R `lpSolve::lp.assign()`); `with_distances=` places
  items at places for the smallest total of flow times distance (SciPy `quadratic_assignment`).
- `find_area_under(test_method=)`: `"tanh-sinh"`, `"cubature"`, `"quasi monte carlo"` and `"romberg on even steps"`
  (SciPy `tanhsinh`, `cubature`, `qmc_quad`, `romb`); `find_volume_under` has `test_method=` too (`"cubature"`,
  `"quasi monte carlo"`).
- New word `sdata.find_path_between_ends("d2y/dx2 = -y", at_ends={"y": [0, 1]}, between=[0, 1.5])`: a path with
  values given at both ends (a boundary value problem, SciPy `solve_bvp`).
- `table.find_values_at(joined_by=)`: `"polynomial"` (SciPy `BarycentricInterpolator`; also as `"lagrange"`,
  `"krogh"`), `"rational curve"` (Floater-Hormann), `"aaa"` (SciPy `AAA`; a place between two known points where
  the curve has a pole is left empty, with a note) and, for two columns, `"smooth triangles"` (Clough-Tocher).
- New word `sdata.curve_through_points(x=, y=)` (G6; "spline" is its other name): a spline to read anywhere, with
  `smoothness=`, `allowed_error=`, `knots=`, `slopes=`, `degree=`, `ends=`, `weights=`, `in_order=True` (a path),
  `z=` (a surface) and `on_sphere=True`. New words on the curve: `curve.find_value_at`, `curve.find_slope_at`,
  `curve.find_area_between`, `curve.find_zeros`, `curve.turn_into_slope_curve`, `curve.turn_into_area_curve`,
  `curve.show_pieces`, `curve.show_knots` and `curve.as_scipy` (SciPy `BSpline`, `PPoly`, `BPoly` and the FITPACK
  functions `splev`, `splder`, `splantider`, `splint`, `sproot`, `spalde`).
  A curve or surface is empty outside its points.
- `sdata.help("optimize.basinhopping")`, `"integrate.solve_bvp"`, `"interpolate.splrep"` and every other name of
  scipy.optimize, integrate and interpolate in the plan point to the word or value that does the job.
### Added: SciPy signals and systems: FIR filters, filter order, analog filters, spectra over time (families for 100 %, batches 17-18)

Approved by Manish 2026-11-28 (plan section 2.7). Every number comes from scipy.signal; each new option value is
tested against SciPy directly, has its "same underneath" box, and reliability cases on Lake Huron, Seatbelts and the
air passengers compared with SciPy and, where R has the same function, with R signal and gsignal.

- FIR filters on `keep_each_frequency_that`, `remove_each_frequency_that`, `add_filtered_column` and
  `sdata.frequency_filter`: `test_method="fir"` (SciPy `firwin`, now offered: its weights follow firwin's own formula,
  not R `signal::fir1`, which designs by frequency sampling), `"fir least squares"` (`firls`, as R `gsignal::firls`),
  `"fir equiripple"` (`remez`, as R `signal::remez`) and `"fir frequency sampling"` (`firwin2`), with
  `how_many_weights=` (101), `window_shape=` and `transition_width=`.
- `find_order_for={"loss_at": 20}`: the smallest steepness that keeps the loss within `ripple=` and removes
  `removed_by=` dB from 20 on (SciPy `buttord`, `cheb1ord`, `cheb2ord`, `ellipord`; `kaiserord` for `"fir"`).
- `start_from="first value"` (with `both_ways=False`): the filter starts in its steady state (SciPy `sosfilt_zi`,
  `lfilter_zi`); `with_least_delay=True` for FIR filters (SciPy `minimum_phase`); `test_method="gammatone"` with
  `is_equal_to=` (SciPy `gammatone`).
- `sdata.frequency_filter(..., analog=True)`: the continuous filter (SciPy's designs with `analog=True`: the
  prototypes `buttap` ... `besselap` moved by `lp2lp`, `lp2hp`, `lp2bp`, `lp2bs`).
- Systems: `system.table(form="sections")` (SciPy `tf2sos`) and `form="partial fractions"` (`residue`, `residuez`);
  `sdata.system(sections=..., time_step=...)` (`sos2tf`) and `sdata.system(residues=, poles=, direct_terms=)`
  (`invres`, `invresz`); new word `system.move_poles_to([-2, -3])` (SciPy `place_poles`);
  `system.frequency_response(with_delay=True)` (SciPy `group_delay`).
- Spectra: `numbers.take_fourier_transform(over_time=True)` (SciPy `ShortTimeFFT.stft`; `sdata.find_inverse_fourier_
  transform` gives the numbers back with `istft`), `take_fourier_transform(between=[low, high], how_many=)` (SciPy
  `zoom_fft`, the chirp z-transform on the unit circle) and `numbers.find_spectrum(over_time=True)` (SciPy
  `spectrogram`, as `chart.draw_spectrum_over_time`).
- Waves and resampling: `sdata.make_wave("maximum length sequence")` (SciPy `max_len_seq`), `sweep="polynomial"`
  (`sweep_poly`); `numbers.change_time_step(test_method="cubic spline")` and `"quadratic spline"` (`cspline1d`,
  `qspline1d` and their `_eval`).
- New word `numbers.find_phase_locking_to(period=0.1)`: how strongly event times keep time with a cycle (SciPy
  `vectorstrength`).
- `sdata.help("scipy.signal.buttord")` and the other scipy.signal names point to the word or option; SciPy's helpers
  and its 2-D filters (`order_filter`, `hilbert2`, `correlate2d`, `sepfir2d` ...) point to the hand-over
  (`numbers.as_numpy()`).
### Added: matrices of scipy.linalg, grids as pictures and points (families for 100 %, batches 19-21)

Approved by Manish 2026-11-28 (plan sections 2.8 and 2.9, G7 and G9). Every number comes from SciPy (NumPy's FFT and
matrix_power, SymPy's jordan_form); each word, option and value is tested against its library and has a box in the
manual and cases in the reliability study.

- New family word `grid.take_matrix_function("log")` (G7): `"square root"`, `"exp"`, `"cos"`, `"sin"`, `"tan"`,
  `"cosh"`, `"sinh"`, `"tanh"`, `"sign"`, `"power"` with `power=`, and any formula of x such as `"1 / (1 + x)"`
  (SciPy `logm`, `sqrtm`, `expm`, `cosm` ... `signm`, `fractional_matrix_power`, NumPy `matrix_power`, `funm`).
  `take_matrix_exp` stays. An answer with complex numbers is refused with the reason.
- New words `grid.check_if_grid_is("symmetric")` (`"hermitian"`, `"diagonal"`, `"upper triangle"`, `"lower
  triangle"`, `"banded"`; `within=`), `grid.find_best_rotation_to(other_grid)` (orthogonal Procrustes),
  `grid.find_angles_to(other_grid)` (principal angles, in degrees) and `sdata.solve_matrix_equation("lyapunov", a=,
  q=)` with `"discrete lyapunov"`, `"sylvester"`, `"riccati"` and `"discrete riccati"`.
- `grid.break_down(test_method=)` gets `"rq"`, `"cs"` (with `split_at=`), `"real eigen blocks"` (eig with
  cdf2rdf) and `"jordan"` (exact); `grid.solve_for(structure="banded")` and `grid.find_eigenvalues(structure=
  "banded" / "tridiagonal")` work from the band; `make_pair_table_with(as_blocks=True, column_by_column=True)` is
  the Khatri-Rao product.
- A grid as a picture: `grid.smooth(test_method=)` gets `"biggest"`, `"smallest"`, `"percentile"` (`percentile=`),
  `"rank"` (`rank=`; `ends="zeros"` is signal.order_filter), `"summary"` (`summary=`), `"fourier gaussian"`,
  `"fourier uniform"`, `"fourier ellipsoid"` and `"spline"` (`smoothness=`, signal.spline_filter). New words
  `grid.find_edges()` (Sobel, Prewitt, Laplace, Gaussian Laplace and slope size; `along=`),
  `grid.change_patch_shapes("grow", by=1)` (G9: `"shrink"`, `"open"`, `"close"`, `"fill holes"`, `"top hat"`,
  `"dark top hat"`, `"outline"`, `"laplace"`, `"match pattern"`, `"keep patches with points"`; patches from a
  condition, or a grey picture), `grid.find_distance_to_nearest(is_above=0)`, `grid.split_touching_patches()`
  (watershed), `grid.move_and_stretch_by()` (`matrix=`, `shift=`, `rule=`, `test_method="fourier"`),
  `grid.convolve_with()` (convolve2d, correlate2d with `flip=False`, sepfir2d with `row_weights=` and
  `column_weights=`) and `grid.find_envelope()` (hilbert2). `grid.find_each_patch_that(show=)` adds the biggest and
  smallest and where they are, the median, standard deviation, variance, range, the cells and `"counts in bins"`.
- Points: new words `table.find_triangles_between_points(x=, y=)` (Delaunay; `containing=` for tsearch) and
  `table.find_regions_around_points(x=, y=)` (Voronoi with each region's area; `longitude=` and `latitude=` for
  regions on the earth, SphericalVoronoi); `find_distances_between_rows(measure="minkowski", power=3)`.
- Help pointers for the names of scipy.linalg, scipy.ndimage, scipy.spatial and scipy.signal's 2-D names
  (`linalg.logm`, `ndimage.binary_dilation`, `spatial.Delaunay`, `signal.hilbert2` ...); steps inside the solvers
  (`expm_frechet`, `qr_update`, `matrix_balance` ...) point to the hand-over. Left to the library, as approved:
  `scipy.spatial.HalfspaceIntersection`.
- The reliability study gains the dataset `state.center` (R datasets), read from R.
### Added: calculus checks, series, transforms, code, number theory, ways and exact grids (families for 100 %, batches 24-26)

Approved by Manish 2026-11-28 (plan section 2.10, G11, G13 and G15). Every answer comes from SymPy, under the one
time limit; each word and value is tested against SymPy directly, with reliability cases against closed forms (the
Laplace tables of Abramowitz and Stegun), the OEIS and R (pracma isprime and factors, base R choose and factorial).

- New family word `formula.take_transform("laplace")`: the Laplace, Fourier, Mellin, sine, cosine and Hankel
  transforms and their inverses (SymPy `laplace_transform` ... with `noconds=True`); `from_letter=`, `to_letter=`,
  `order=` (Hankel) and `between=` (the strip of the inverse Mellin transform).
- New word `formula.find_area_along_path(path="x = cos(t), y = sin(t)", between=[0, "2*pi"])`: the line integral
  (SymPy `line_integrate`).
- New family word `formula.check_if_always("rising", between=[0, 5])`: "rising", "falling", "strictly rising",
  "strictly falling", "one way only" and "bending up" (SymPy `is_increasing` ... `is_convex`); None when SymPy cannot
  tell, said plainly.
- New words `formula.find_turning_points()` (SymPy `stationary_points`), `formula.find_where_undefined()`
  (`singularities`) and `formula.find_period()` (`periodicity`).
- New words `formula.find_fourier_series(between=["-pi", "pi"], how_many_terms=3)` (SymPy `fourier_series`),
  `formula.find_residue_at(0)` (`residue`), `formula.list_terms(between=[1, 10])` (`sequence`),
  `formula.find_hessian()` (`hessian`, as an exact grid) and `formula.find_wronskian(["exp(2*x)"])` (`wronskian`;
  `whole_numbers_only=True` gives the Casoratian as a formula).
- New family word `formula.show_as_code("r")`: C, C++, Fortran, GLSL, JavaScript, Julia, Maple, Mathematica,
  MathML, Octave/MATLAB, Python, R, Rust, SMT-LIB, SymPy, text and SymPy's full form (SymPy's code printers), and
  `formula.show_as_tree()` (`print_tree`; `as_graphviz=True`: `dotprint`).
- New options: `find_taylor_series(all_terms=True)` (SymPy `fps`, every term), `find_limit_as(...,
  whole_numbers_only=True)` (`limit_seq`), `find_slope_formula(step=1)` (a forward difference,
  `differentiate_finite`; `difference_delta` for step 1) and `show_as_latex(left_side="y", over_lines=True)`
  (`multiline_latex`).
- New word `sdata.check_solution("dy/dx = y", "y = 3*exp(x)")`: SymPy `checksol`, `checkodesol` and `checkpdesol`.
- New word `sdata.find_product_of_series("k/(k + 1)", between=[1, "n"])` (SymPy `product`).
- `sdata.solve(..., exactly=True)` also solves in whole numbers (`whole_numbers_only=True`, SymPy `diophantine`
  with every sign and order), sequences ("a(n + 2) = a(n + 1) + a(n)" with `at_start={0: 0, 1: 1}`, `rsolve`) and
  partial differential equations ("du/dx + 2*du/dy = 0", `pdsolve`).
- New words `sdata.list_ways_to_choose(2, out_of=[...])` (SymPy `subsets`; `with_repeats=True`; `one_from_each=`:
  `cartes`) and `sdata.list_ways_to_order(2, out_of=[...])` (`variations`), up to 100,000 ways.
- New words on numbers (G13): `numbers.check_if_prime()` (SymPy `isprime`), `numbers.find_prime_factors()`
  (`factorint`; `show="different primes"`: `primefactors`; a fraction: `factorrat`) and the family
  `numbers.find_number_fact("divisors")` for SymPy's other number theory (46 facts: divisors, perfect, next prime,
  primorial, partitions, inverse modulo, discrete log, continued fractions, egyptian fractions ...). Numbers above
  2**53 are refused; an answer above it is given exactly as text.
- `sdata.number_grid([[1, "1/3"], ["a", 2]], exactly=True)`: an exact grid (SymPy Matrix) with fractions and letters,
  with find_determinant, take_inverse, find_eigenvalues, find_null_space, solve_for, find_permanent,
  make_columns_orthogonal and find_value_at; new grid words `grid.find_permanent()` (SymPy `per`) and
  `grid.make_columns_orthogonal()` (`GramSchmidt`).
- Help pointers for every SymPy name of these batches; matrix expressions, ODE classifiers and the like point to
  the hand-over `formula.as_sympy()`.

### Added: polynomial algebra, SymPy's simplifiers and SymPy's names in formulas (families for 100 %, batches 22-23)

Approved by Manish 2026-11-28 (plan section 2.10, G11 and G14). Every answer comes from SymPy, under the one time
limit; each word and value is tested against SymPy directly, with reliability cases against closed forms, the OEIS
and R (polyroot, pracma deconv).

- New word `formula.find_roots()`: the roots of a polynomial in one letter, exactly, one row each with how many
  times it repeats (SymPy `all_roots`; a root without a formula in roots is SymPy's `CRootOf`). `real_only=True`
  (`real_roots`), `fractions_only=True` (`ground_roots`), `between=[0, 3]`, `exactly=False` (`nroots`, decimals),
  `show="count"` (`count_roots`) and `show="intervals"` with `within=0.001` (`intervals`).
- New word `formula.find_degree()`: the highest power (SymPy `degree`); the total degree for several letters
  (`total_degree`); `for_letter=["x", "y"]` for each (`degree_list`).
- New word `formula.divide_by("x - 1")`: the quotient and the remainder (SymPy `div`); `show="quotient"` or
  `"remainder"` (`quo`, `rem`), `without_fractions=True` (pseudo-division: `pdiv`, `pquo`, `prem`) and
  `with_no_remainder=True` (`exquo`, `pexquo`).
- New words `formula.find_common_factor_with("x**2 - 1")` (SymPy `gcd`, `gcd_list`; `show="common factor and the
  rest"`, `"combination"`, `"half combination"`: `cofactors`, `gcdex`, `half_gcdex`) and
  `formula.find_common_multiple_with(...)` (`lcm`, `lcm_list`).
- New words `formula.turn_into_one_fraction()` (SymPy `together`, undo-able), `formula.split_into_top_and_bottom()`
  (`fraction`) and `formula.find_repeated_parts()` (`cse`).
- New family word `formula.find_fact("discriminant")` for the rarer facts of a polynomial: `"resultant"`,
  `"subresultants"`, `"groebner basis"`, `"minimal polynomial"`, `"galois group"`, `"sturm sequence"`,
  `"viete formulas"`, `"leading coefficient"`, `"leading term"`, `"symmetric form"`, `"number factor"`,
  `"without number factor"`, `"factors"`, `"repeated factors"`, `"square-free part"`, `"factorial factors"`,
  `"divided by leading coefficient"`, `"parts it is made of"`, `"put into"`, `"inverse modulo"`,
  `"coefficients modulo"`, `"powers of roots"`, `"term ratio"`, `"remainder by several"` and `"coefficients"`;
  SymPy's names work too (`"LC"`, `"groebner"`, `"sqf_list"`).
- `by=` on `formula.make_simpler()` ("trig functions", "exponentials and trig", "trig rules", "powers", "powers of
  powers", "logs", "fractions", "common factors", "roots in the bottom", "nested roots", "gamma functions",
  "factorials", "bessel functions", "hypergeometric functions", "kronecker deltas", "signs", "letters apart",
  "conditions", "decimals as fractions": SymPy `trigsimp`, `exptrigsimp`, `fu`, `powsimp`, `powdenest`,
  `logcombine` ...), `formula.turn_into_sum()` ("logs", "trig functions", "powers", "power of a product",
  "products", "powers of sums", "real and imaginary parts", "special functions": `expand_log`, `expand_trig` ...)
  and `formula.turn_into_product()` ("common factors", "common factors over one fraction", "common power of
  letters", "repeated factors", "nested": `factor_terms`, `gcd_terms`, `terms_gcd`, `sqf`, `horner`). SymPy's own
  defaults are kept (a log is split only where the letters allow it).
- SymPy's own functions by their SymPy names in the text of `sdata.formula`: `cot`, `sec`, `csc` and the other
  angle and hyperbolic functions, `floor`, `ceiling`, `frac`, `sign`, `Max`, `Min`, `re`, `im`, `arg`,
  `conjugate`, `Mod`, `Rem`, `ln`, the counting functions (`factorial`, `ff`, `rf`, `fibonacci`, `lucas`, `bell`,
  `catalan`, `harmonic`, `partition`, `subfactorial`, `totient`, `primepi` ...; the number inside at most 1000, as
  for gamma), more special functions (`trigamma`, `lerchphi`, `li`, `hankel1`, `mathieuc`, `appellf1`, `hyper`,
  `meijerg`, `Ynm` ...), `DiracDelta`, `KroneckerDelta`, `LeviCivita`, `SingularityFunction`,
  `Piecewise((x, x > 0), (0, True))`, and the constants `Catalan`, `EulerGamma`, `GoldenRatio` and
  `TribonacciConstant`. Without brackets the names stay letters.
- `sdata.help("sympy.real_roots")`, `"sp.gcdex"`, `"sympy.powsimp"`, `"sympy.fibonacci"` and every SymPy name of
  these batches point to the word and the value; SymPy's sets, logic, geometry, tensors, number transforms and its
  polynomial machinery (domains, rings, orders, errors) point to the hand-over `formula.as_sympy()` (G11).

### Added: every SciPy distribution by a plain name, joint distributions, mixtures (families for 100 %, batches 5-6)

Approved by Manish 2026-11-28 (plan section 2.2, G3 and G4). One name table gives the 101 SciPy distributions that
had no family of their own a plain name and plain parameters; each is tested against SciPy.

- `sdata.distribution("skew normal", shape=4, location=10, scale=2)`, `"truncated normal"`, `"beta binomial"`,
  `"noncentral t"`, `"log-logistic"`, `"generalised normal"`, `"studentized range"`, `"zipf"` ... every SciPy
  distribution by its plain name, with plain parameter names (`location=`, `scale=`, `shift=` for counts, and a name
  for what each shape does: `degrees_of_freedom=`, `tries=`, `lower_end=` ...). SciPy's names keep working
  (`sdata.distribution("skewnorm", a=4)`), and fitting works by the plain name too.
- Joint distributions as names of `sdata.distribution` (no new maker): `"multivariate normal"`, `"multivariate t"`,
  `"dirichlet"`, `"multinomial"`, `"multivariate hypergeometric"`, `"dirichlet multinomial"`, `"wishart"`,
  `"inverse wishart"`, `"matrix normal"`, `"matrix t"`, `"von mises-fisher"`, `"uniform direction"`,
  `"random correlation"`, `"random orthogonal"`, `"random rotation"`, `"random unitary"`, `"random table"` and
  `"normal inverse gamma"`: `find_density_at([1, 2])`, `make_random_numbers(how_many=)` (one row per draw, a block
  for the matrix ones), `find_average()`, `find_variance()` and, for the normal and t, `find_chance_that_value(
  is_below=[1, 2])`.
- `sdata.distribution("mixture", of=[first, second], shares=[0.3, 0.7])` (as SciPy `Mixture`), `"from values"`
  (`values=`, `chances=`, SciPy `rv_discrete`) and `"histogram"` (`counts=` and `bin_edges=`, or `of=numbers`,
  SciPy `rv_histogram`).
- New word `distribution.take_function("log")`: the distribution of the log, `"exp"`, `"absolute value"` or
  `"order statistic"` (`rank=`, `out_of=`) of the values (SciPy `stats.log`, `exp`, `abs`, `order_statistic`).
- New word `sdata.find_parameter_that_gives("t", chance_below=0.975, at_value=2.1)`: the one parameter left out
  (scipy.special `stdtridf`, `bdtri`, `nrdtrisd` and 18 more inverse functions).
- `sdata.help("scipy.stats.skewnorm")`, `"scipy.special.bdtr"`, `"rng.dirichlet"` and every other distribution name
  of the plan point to the plain name or the word.

### Added: the SciPy tests and summaries that had no word yet (families for 100 %, batches 3-4)

Approved by Manish 2026-11-28 (plan section 2.2). Each option value calls scipy.stats, prints the method in a plain
sentence, has its help text, its "same underneath" box and reliability cases on real data (NIST, mtcars, iris,
warpbreaks, lung, turtles, hedenfalk), checked against SciPy and, where it does the same, R.

- `find_summary_of(show=)`: `"geometric standard deviation"` (`gstd`), `"power mean 3"` (`pmean`), `"cumulant 2"`
  and `"cumulant variance 2"` (`kstat`, `kstatvar`), `"l-moment 2"` (`lmoment`), `"central moment 3"` (`moment`),
  `"expectile 90"`, `"average between 40 and 80"` with the same for the standard deviation, variance and standard
  error (`tmean`, `tstd`, `tvar`, `tsem`), `"smallest from 40"` and `"biggest up to 80"` (`tmin`, `tmax`),
  `"circular average"`, `"circular standard deviation"` and `"circular variance"` (also `"... in degrees"`),
  `"differential entropy"`, `"percentile rank 70"` (`estimated_cdf`), `"percent at or below 70"`
  (`percentileofscore`) and `"sigma-clipped average"` (`sigmaclip`).
- `find_summary_of(in_bins_of={"depth": 10})` summarises the values in bins of another column (`binned_statistic`,
  `binned_statistic_2d`, `binned_statistic_dd`), with `show=["running count"]` (`cumfreq`) and `"share of values"`
  (`relfreq`).
- New `test_method=` values: `compare_averages_of` `"wilcoxon rank sum"` (`ranksums`) and
  `"baumgartner-weiss-schindler"` (`bws_test`); `compare_shapes_of(test_method=)` (new option) `"cramer-von mises"`
  and `"epps-singleton"`; `compare_shape_to` `"skewness"` and `"kurtosis"` (`skewtest`, `kurtosistest`);
  `compare_counts_to(test_method=)` (new option) `"g"`, `"freeman-tukey"`, `"neyman"`, `"modified g"` and
  `"cressie-read"` (`power_divergence`); `compare_spreads_of` `"o'brien"` (`obrientransform`);
  `find_correlation_between` `"chatterjee xi"`, `"weighted kendall"` and `"multiscale graph"`;
  `compare_rates(test_method="e-test")` (`poisson_means_test`); `find_interval_of(test_method="bayesian")`
  (`bayes_mvs`).
- `combine_studies(p_values="p")` combines the p-values of independent studies (`combine_pvalues`: Fisher, Stouffer,
  Pearson, Tippett, Mudholkar-George), no R needed.
- `find_best_power_of(show=)`: `"log-likelihood"` and `"normal plot correlation"` give a table of the powers from -2
  to 2 (`boxcox_llf`, `yeojohnson_llf`, `boxcox_normplot`, `yeojohnson_normplot`), `"best by normal plot"`
  (`boxcox_normmax(method="pearsonr")`); `test_method="tukey lambda"` (`ppcc_max`, `ppcc_plot`).
- `compare_distributions_for(show="wasserstein distance")` and `"energy distance"`: the distance between the values
  of each pair of groups (`wasserstein_distance`, `wasserstein_distance_nd`, `energy_distance`).
- `fit_distribution_to(censored_by="still_alive")`: a fit that allows for right-censored values (`CensoredData`, as R
  `fitdistrplus::fitdistcens` and `survival::survreg`).
- New word `sdata.find_sensitivity_of("a * x**2 + b", ranges={...})`: which input of a formula matters most
  (Sobol' indices, SciPy `sobol_indices`).
- `sdata.help("scipy.stats.ranksums")` and every other scipy.stats test and summary of the plan now names its word
  and value.
### Added: maths on every number, one family for NumPy and scipy.special (families for 100 %, batches 7-9)

Approved by Manish 2026-11-28 (plan section 2.3, G1-G3, G10). One name table holds every function, and the same
names work for numbers and inside formula text: you learn a name once.

- New word `numbers.take_function(name, **options)` (also on grids and blocks): the functions of scipy.special
  and NumPy by plain name, such as `numbers.take_function("bessel J", order=1)`, `"inverse error function"`,
  `"hyperbolic sine"`, `"legendre polynomial"` (degree=), `"lambert W"`, `"zeta"`, `"struve H"`, `"mathieu ce"`
  and the spheroidal wave functions. The library names work too (`"jv"`, `"special.erfinv"`, `"np.sinh"`).
  Where a function has no value the answer is empty and a note says how many; an infinite answer is inf.
  Complex answers give their real part, or `part="imaginary"`, `"size"` or `"angle"`. A library name that gives
  several answers (`airy`, `sici`, `ellipj`) names its parts, and one that gives a whole run (`legendre_p_all`,
  `lqmn`, `pbdn_seq`) gives the one you ask for. `numbers.take_function()` with no name lists them all.
- The same functions inside formula text (`table.add_column`, `table.fit_formula`, `sdata.find_where_smallest`,
  `sdata.solve`, `sdata.formula`): `bessel_j(1, x)`, `erfinv(x)`, SciPy's names and SymPy's own names in SymPy's
  order (`besseli(1, x)`, `LambertW(x)`, `Ei(x)`, `elliptic_k(m)`). `sdata.formula` keeps SymPy's function where
  SymPy has one, so slopes, series and limits work for the functions SymPy knows. A function SymPy lacks keeps its
  name and is worked out by SciPy; its slope comes from the table where the table has one (Kelvin, Struve,
  parabolic cylinder, the Bessel slopes ...), and otherwise a plain sentence says that no slope formula is known.
  Without brackets these names are still column names and values to find (`y0`, `k1`).
- One rule on every path (numbers, add_column, sdata.formula for one value and for many): the double factorial
  follows SciPy (0 for a whole number below 0, empty for one that is not whole); Ci and Chi are empty below 0,
  where they are complex numbers; an option that must be a whole number (`order=` of expn and polygamma,
  `degree=` of hermite) stops with a plain sentence when it is not one.
- New word `sdata.find_zeros_of(name, how_many=5, order=0)`: the zeros of Bessel, Airy and Kelvin functions
  (`jn_zeros`, `ai_zeros`, `ber_zeros` ...), and the complex zeros of the error function and the Fresnel
  integrals as a table of real and imaginary parts.
- New word `sdata.find_area_points(name, how_many=5)`: the points and weights of Gauss's area rules
  (`roots_legendre`, `roots_hermite` ... and `p_roots`, `h_roots` ...), Newton-Cotes and Lebedev, as a table.
- New word `numbers.work_on_bits(how, with_numbers=, by=)`: NumPy's bit words (`bitwise_and`, `bitwise_or`,
  `bitwise_xor`, `invert`, `bitwise_count`, `left_shift`, `right_shift`, `packbits`, `unpackbits`).
- `numbers.turn_into_yes_or_no(is_="finite")`, and `"infinite"`, `"minus infinity"`, `"plus infinity"`, `"real"`,
  `"complex"`, `"not a time"` (NumPy `isfinite`, `isinf`, `isneginf`, `isposinf`, `isreal`, `iscomplex`, `isnat`).
- Help pointers for every scipy.special and NumPy name of the family (`special.`, `scipy.special.`, `np.`, `sp.`),
  made from the same table; the NumPy names that pointed to the hand-over (sign, arcsin ... gcd, lcm) now point
  to `take_function`.
- Reliability: every name is tested against its library on negative numbers, 0 and numbers above 0; the study
  checks published values from the NIST DLMF and Abramowitz and Stegun (Bessel functions and their zeros, Airy,
  error and elliptic integrals, zeta(3), W(1), Gauss-Legendre points) and base R where R has the function.

### Added: the last pandas and Polars jobs, and seaborn's Path, Shift and Dash (families for 100 %, batches 1-2)

Approved by Manish 2026-11-28. Each word and option calls pandas, Polars, NumPy, SciPy or seaborn, gives one
answer on both table engines, has its help example, its "same underneath" box and reliability cases on real data.

- New words: `table.get_different_values_in("species")` (pandas `unique()`), `table.check_if_all_values_in(...)`
  and `table.check_if_any_value_in(...)` (`all()`, `any()`, `all_horizontal`, with the `keep_rows_where`
  conditions), `table.check_if_sorted_by("date")` (`is_monotonic_increasing`, `is_sorted`),
  `table.add_run_number_column(...)` (Polars `rle_id`), `table.turn_into_title_case("name")` (`str.title`) and
  `chart.draw_dashes(x=, y=)` (seaborn `so.Dash`).
- `find_summary_of`: `show="product"`, `"entropy"`, `"joined text"` with `separator=` (the mirror of
  `split_into_rows`), and `show={"marks": ["average", "count"], "hours": ["total"]}` for different measures of
  different columns, one row per group (pandas named aggregation).
- `add_previous_value_column(rows_ahead=1)` (the next value, `shift(-1)`); `round_numbers_in(significant_figures=)`
  (as R `signif()`: halves to the even digit, where Polars `round_sig_figs` takes 5.25 to 5.3);
  `keep_rows_where(time_of_day_between=["08:00", "17:00"])`; `turn_into_numbers(show_problems=True)`;
  `turn_into_dates(from_unix_seconds=True)`; `add_column_with_part_of_text(every_match=True)` and `position_of=`;
  `add_rolling_column(with_column=)`; `join_with(where="time >= start and time < end")` (Polars `join_where`).
- Written conditions read `gene contains 'bla'`; formulas know `log10`, `log1p`, `sign`, `cbrt`, `floor`, `ceil`,
  `add_working_days(date, 10)` and `count_working_days(start, end)`; date parts `"is month start"`, `"is quarter
  start"`, `"is quarter end"`, `"is year start"`, `"is year end"`, `"month end"`, `"is working day"` and `"unix
  time"`; `sdata.make_run_of_dates(every="working day")`.
- Files: `table.save("table_1.md")`, `.tex` and `.docx` (a finished table for a paper, empty cells blank),
  `table.save("clipboard")`; `sdata.table("page.html", table_number=)`, `fixed_widths=` (text files with columns
  at fixed places), `sdata.table("clipboard")`, and `.json` files with values inside values (`json_normalize`).
  `pip install "simplydata[files]"` now brings jinja2 (for `.tex`) and lxml (for `.html`).
  A web page is read in its own character set (`encoding=` when it names none); `fixed_widths=` takes
  `decimal_mark=`, `thousands_mark=`, `read_as_text=`, `column_names=` and `skip_lines_starting_with=`.
- Charts: `draw_lines(in_row_order=True)` joins the points in the order of the rows (`so.Path`), and
  `move_layer_by=` on `draw_dots`, `draw_lines`, `draw_all_dots` and `draw_dashes` moves a layer along x
  (`so.Shift`).

### Changed: names from pandas, Polars and seaborn.objects point to these words

- `sdata.help("unique")` now names `get_different_values_in`, `str.title` names `turn_into_title_case`,
  `groupby.agg` the dict form of `find_summary_of`, `so.Path` `draw_lines(in_row_order=True)`, and every other
  name of the batches its word. Jobs simplydata leaves to pandas and Polars on purpose (a row index, list columns,
  lazy plans, `pipe`) and plumbing (`memory_usage`, `convert_dtypes`, `to_numpy` ...) point to the nearest word
  and to `table.as_pandas()` or `table.as_polars()`. `list.` and `arr.` names (Polars list columns) have their own
  list, so `list.sum` no longer reads as a table total.

### Changed: `sdata.numbers` is now `sdata.number_list` (check your code)

- `sdata.number_list([3, 5, 2, 8])` makes a list of numbers, so the three makers read alike:
  `sdata.number_list`, `sdata.number_grid` and `sdata.number_block`. `sdata.numbers(...)` still works for one
  release and prints a one-line note with the new name; `sdata.help("numbers")` says the same.

### Changed: examples write names in full

- Every example, help text, lesson and message now writes `formula = sdata.formula(...)`,
  `numbers = sdata.number_list(...)` and `distribution = sdata.distribution(...)`, then
  `formula.turn_into_sum()`, `numbers.find_average()` and `distribution.find_percentile(95)`, in place of the
  short names `f`, `nums` and `dist`. Headings, the manual, the dictionary and `sdata.help()` show the words the
  same way. Your own code can use any name; `sdata.help("numbers.find_average")`, `sdata.help("formula.undo")`
  and `sdata.help("distribution.find_median")` work, as the short names still do.

### Added: the rest of seaborn's colour tools, and seaborn.objects names (owner's decision 2026-11-28)

- `sdata.show_colours("deep")` draws a row of swatches (seaborn `palplot`) and gives back the colour codes.
- `sdata.change_colour("navy", lightness=0.6)` gives a lighter, darker, greyer or stronger colour: `lightness=`,
  `colour_strength=` and `hue=` are seaborn `set_hls_values`, `colour_strength_times=` is `desaturate` and
  `full_colour_strength=True` is `saturate`.
- `sdata.pick_colours_with_sliders(kind="dark")` is seaborn's `choose_*_palette` sliders (`"brewer"`,
  `"cubehelix"`, `"dark"`, `"light"`, `"diverging"`), in Jupyter with ipywidgets; anywhere else it says what is
  needed. simplydata never installs anything.
- `from_colour_list="xkcd"` or `"crayon"` on `use_colour`, `use_colours` and `use_colour_scale` reads the names of
  xkcd's colour survey or Crayola's crayons (seaborn `xkcd_palette`, `crayon_palette`).
- `chart.use_style("paper", colour_letters="seaborn")` makes "b", "g", "r" ... seaborn's colours on that chart
  (seaborn `set_color_codes`); other charts keep matplotlib's letters.
- `sdata.help("so.Dots")`, `sdata.help("so.Plot.facet")`: seaborn.objects names point to the chart words, and
  `dogplot`, `reset_defaults`, `reset_orig` and `get_data_home` say why simplydata needs no such word. 584 words now.

### Added: NumPy, SciPy and SymPy names point to the simplydata word (numbers finishing)

- `sdata.help("np.mean")`, `sdata.help("np.linalg.solve")`, `sdata.help("rng.normal")`,
  `sdata.help("scipy.stats.gamma")`, `sdata.help("optimize.nnls")` and `sdata.help("sp.solve")` name the word for
  that package's meaning: `np.mean` is `numbers.find_average()` (a bare `mean` is still the table word),
  `np.zeros` makes a grid, `np.linalg.norm` hands the numbers to NumPy, `scipy.special.gamma` is the gamma
  function in a formula and `scipy.stats.gamma` the gamma distribution. The names may have `np.`, `numpy.`,
  `np.linalg.`, `np.random.`, `rng.`, `np.fft.`, `scipy.`, `stats.`, `optimize.`, `integrate.`, `interpolate.`,
  `signal.`, `ndimage.`, `spatial.`, `special.`, `sp.` or `sympy.` in front. A test runs every call these
  pointers write.

### Added: manual chapters for readers who know NumPy, SciPy or SymPy (numbers finishing)

- Two new parts after the matplotlib one: "From NumPy and SciPy to simplydata" follows the NumPy absolute
  beginners guide, the NumPy fundamentals and the SciPy user guide; "From SymPy to simplydata" follows the SymPy
  introductory tutorial. For each topic: the job, the simplydata words with a short example, and for the jobs left
  to the library, the hand-over (`numbers.as_numpy()`, `formula.as_sympy()`) and the way back. A test runs every
  example and checks every link.

### Added: `grid.solve_for(b)` and `grid.break_down(test_method=)` (numbers finishing)

- `x = grid.solve_for([5, 10])` solves grid times x = b: SciPy `linalg.solve` for a square grid, least squares
  (`linalg.lstsq`) for a grid that is not square, and the sentence says which. `with_best_fit=True` asks for least
  squares on a square grid too (one whose determinant is 0). `between=[0, None]` keeps every x at 0 or above
  (non-negative least squares, SciPy `optimize.nnls`, as R nnls and MATLAB lsqnonneg), as for unmixing spectra
  or a diet mix; other limits use `optimize.lsq_linear`. `exactly=True` gives SymPy's exact answer. b may be a
  grid, one right side in each column. `sdata.solve` stays the word for equations written as text.
- `parts = grid.break_down(test_method="qr")` gives the parts of a matrix decomposition as a dict of grids and
  prints what each part is and how they multiply back: `"svd"` (the default), `"qr"`, `"lu"`, `"cholesky"`,
  `"schur"`, `"polar"`, `"ldl"`, `"hessenberg"` and `"qz"` (with `together_with=` for the second grid), all from
  SciPy `linalg`. 581 words now.

### Added: `chart.as_matplotlib()`, the door to matplotlib (charts finishing)

- `fig = chart.as_matplotlib()` gives the chart as a plain matplotlib Figure, for a job no simplydata word does,
  as `table.as_pandas()` gives a pandas table. The charts are the Axes in `fig.axes` (`ax = fig.axes[0]`; a
  second y-axis, a colour bar and the other charts of a page come after it), so any matplotlib or seaborn code
  works on them, and `fig.savefig("chart.png")` saves the result. It is a copy: changing `fig` never changes the
  chart, and later words on the chart never change `fig`. It is the matplotlib Figure also for a chart saved as a
  web page, and the last frame of an animation. Pages of charts and pairs charts (`sdata.draw_all_pairs`) have it
  too. 579 words now.

### Added: a manual chapter for readers who know matplotlib or seaborn (charts finishing)

- The manual has a new part, "From matplotlib and seaborn to simplydata", after the pandas one. It follows the
  matplotlib Quick start guide and User guide, then the seaborn tutorial, with a link to each official page: for
  each topic, the job, the simplydata words that do it with a short example on the practice tables, and, for the
  jobs simplydata leaves to matplotlib and seaborn (arrows of your own shape, a tick function, `rcParams`,
  polygons, vector fields, `boxenplot` and more), how to hand the chart over with `chart.as_matplotlib()` and keep
  going. A test runs every example in it.

### Changed: names from matplotlib and seaborn point to the right word (charts finishing)

- About 170 more names from matplotlib and seaborn point to their simplydata word: `lineplot`, `relplot`,
  `displot`, `catplot`, `pairplot`, `clustermap`, `stackplot`, `step`, `bar_label`, `loglog`, `invert_yaxis`,
  `set_xticklabels`, `tick_params`, `colorbar`, `color_palette`, `despine`, `set_theme`, `subplot_mosaic`,
  `gcf` and `gca` (to `as_matplotlib`) and more. The jobs simplydata leaves out (`quiver`, `streamplot`,
  `boxenplot`, `fill` ...) point to the hand-over with `chart.as_matplotlib()`.
- `sdata.help` reads a name with `plt.`, `ax.`, `fig.` or `sns.` in front as matplotlib's or seaborn's name:
  `sdata.help("plt.title")` gives `write_title_on_top` (not pandas' `str.title`), `sdata.help("ax.table")` the
  hand-over, and `fig.axes[0].set_xlabel`, `matplotlib.pyplot.hist` and `df.plot.bar` work too.
- `subplots` also names `sdata.put_in_rows_and_columns`, for a page of different charts.

### Added: a manual chapter for readers who know pandas or Polars (tables finishing)

- The manual has a new part, "From pandas (and Polars) to simplydata". It follows the topics of the pandas
  User Guide and the Polars User Guide, with a link to each official page: for each topic, the job, the
  simplydata words that do it with a short example on the practice tables, and, for the jobs simplydata leaves
  to pandas and Polars (the row index, a function for each group, memory, lazy plans and more), how to hand the
  table over with `table.as_pandas()` or `table.as_polars()` and come back with `sdata.table(...)`. It also
  shows the different values of a column, different measures for different columns, the next value, a yes/no
  column from a text match, text joined for each group, and a table saved as Markdown or LaTeX. A test runs
  every example in it.

### Changed: names from pandas and Polars point to the right word (tables finishing)

- 246 more names from pandas and Polars point to their simplydata word: `ffill`, `idxmax`, `top_k`,
  `rolling_mean`, `ewm_mean`, `case_when`, `insert`, `kurt`, `to_json`, `values`, `from_dict` and more on a
  table or on `sdata`, and the text, date and group steps typed with their namespace: `sdata.help("str.replace")`
  gives `table.replace_text_in`, `sdata.help("dt.round")` gives `table.round_dates_in` and
  `sdata.help("groupby.filter")` gives `table.keep_groups_where`, not the table words with the same short name.
  `Series.str.contains`, `df["name"].str.split(";")` and `pd.read_csv` work too. A short name lists every
  meaning (`sdata.help("replace")` shows `table.replace` and `str.replace`).
- 14 pointers led to the wrong or a half word and are fixed: `cummax`, `cummin` and `cumprod` give
  `show="biggest"`, `"smallest"` and `"product"`; `filter` also gives `keep_columns(contains=)` (pandas
  `DataFrame.filter` keeps columns); `where` gives `replace_values_in` (pandas `where` replaces values); `isin`
  gives `keep_rows_where(is_one_of=)`; `to_excel` saves .xlsx; `count` names the filled cells of each column;
  `astype` names all four `turn_into_` words; and `unique` gives `keep_columns` then `remove_duplicate_rows`, with
  the manual chapter.

### Fixed (tables finishing)

- A .csv file saved with `fast=True` (Polars) wrote times without a time zone as `2024-07-01T23:45:00.000000`,
  which `turn_into_dates` could not read back, while pandas wrote `2024-07-01 23:45:00`. Both engines now write
  pandas' text for times, times of day (`01:02:03`, not `01:02:03.000000000`) and True/False (not true/false).
  Polars could not save durations to .csv at all (a raw error); they are now written as pandas writes them
  (`0 days 01:00:00`). The one difference left: an empty text (`""`) is `""` on Polars and nothing on pandas.
- A one-column table saved as .csv with `fast=True` wrote an empty cell as an empty line, so reading the file back
  lost that row. It is now written as `""`, as pandas does.
- Reading a .csv or .tsv file with `fast=True` (Polars) took a quoted `""` as empty text, so a column of numbers
  with one such cell came back as text. It is now an empty cell, as pandas reads it: both engines read the same
  numbers, True/False values, text and times back.
- `sdata.help("simplydata.table")` and `sdata.help("sd.table")` explain `sdata.table`, and a name of your own in
  front of a word (`sdata.help("weather.draw_bars")`) explains the word.
- A table of one column said "1 columns" (in `describe_columns`, `check_if_same_as`, `show_differences_from`, its
  printout and the cross tables of `across=`); it now says "1 column" and "1 row".
- `spread_into_columns`: its help says to keep only the needed columns first, and with `show=` its sentence names
  the columns in quotes and counts the cells that combine more than one row (it said "for its fruit and day,
  shop, price"). When several columns differ so that no row merges (the weather table without `keep_columns`),
  a note now says why the new columns are mostly empty.

### Changed: line ends in text files (tables finishing)

- Text files (.csv, .tsv, .csv.gz, .tsv.gz) now end their lines the same way on every computer (a line feed, as
  Polars writes them). On Windows pandas wrote a carriage return and a line feed; now the same table gives the same
  file on Windows, macOS and Linux, on both engines.

### Changed: minimum versions

- NumPy 2.1 or newer is needed (was 2.0): `block.split_into_one_block_per` uses NumPy's `np.unstack`, which
  NumPy has from 2.1, and its printout names it.
- The `simplydata[xarray]` extra needs xarray 2024.10 or newer (was 2024.6): pandas 3 refuses older xarray when a
  block is turned into xarray, so `block.keep_where`, `block.remove_where`, `block.split_into_one_block_per` and
  `sdata.number_block` failed with the oldest allowed versions.

### Fixed

- `find_where_smallest(..., start=...)` and `find_where_biggest(..., start=...)` raised a Python `AttributeError`
  whenever SciPy could not find a dip or a peak from the start (for example `find_where_smallest("x", start=0)`).
  They now say the formula keeps getting smaller (or bigger), so it may have no smallest (or biggest) value.
- The dictionary lists the other names of block words (`reshape`, `squeeze`, `rot90`, `flip`, ...), and
  `block.reverse(over=...)` has its own entry (NumPy `flip`).

### Changed: `ends="mirror"` now means SciPy's "mirror" everywhere (numbers phase)

- `nums.smooth(ends="mirror")`, and with it `table.add_smoothed_column(ends="mirror")` and
  `chart.draw_smooth_line(ends="mirror")`, now use SciPy mode "mirror": the readings are mirrored about the end
  reading, which is not repeated (d c b | a b c d). Before this change they used SciPy mode "reflect", which repeats
  the end reading (d c b a | a b c d), so the first and last few smoothed values change. `grid.smooth` and
  `block.smooth` already meant "mirror" this way; now all the smoothing words agree.
- `ends="reflect"` is a separate option on all of them and means SciPy mode "reflect". To get the old numbers of
  `ends="mirror"`, write `ends="reflect"`.
- `test_method="gaussian"` on numbers takes `ends="reflect"` (its default, SciPy's own, so the default numbers do not
  change) or `ends="mirror"`. Before, its only choice was called "mirror" but was SciPy "reflect".
- Tests compare both options with SciPy and R (`stats::filter` on the padded readings), and two new reliability cases
  check them on the Lake Huron levels.

### Added: numbers phase, batch 4 (the SymPy words; approved by Manish 2026-11-26)

- Formulas: `f.find_slope_formula(how_many_times=2)` (up to 20 times) and `for_letter=["x", "y"]` for a mixed
  slope; `f.find_limit_as("x", goes_to=0, from_side="above")` (or `"below"`; `"right"`, `"left"`, `"+"` and `"-"`
  work too); `f.show_as_decimal(digits=50)` (text, up to 10,000 digits); `f.group_by_powers_of("x")` (expand, then
  collect) and `f.turn_into_partial_fractions()` (apart), both undo-able; `f.as_sympy()` gives the SymPy expression
  to carry on in SymPy itself. In Jupyter a formula is shown typeset (`_repr_latex_`).
- `letters_are={"k": "positive"}` on `sdata.formula` and on `sdata.solve(..., exactly=True)`: "positive", "zero or
  more", "negative", "real", "whole number", "positive whole number" (SymPy's assumptions), so `sqrt(k**2)` is `k`,
  `log(k*t)` splits, and `c**2 = 4` gives only `c = 2`.
- `sdata.solve(..., exactly=True)`: `for_letter="T"` rearranges for one letter and keeps the others as letters
  (`p*V = n*R*T` gives `T = V*p/(R*n)`); rules (`<`, `>`, `<=`, `>=`) give the ranges where they hold (SymPy solveset
  over the real numbers, reduce_inequalities for several), as a table of `from`, `to` and whether each end is in; a
  formula made with `sdata.formula` means formula = 0, so `sdata.solve(f.find_slope_formula(), exactly=True)` finds
  the flat points. Without `exactly=True` a rule now points to it.
- `chart.draw_curve(f, between=[0, 10])` draws a formula made with `sdata.formula`.
- `sdata.find_sum_of_series("1/k**2", between=[1, "infinity"])` (SymPy summation): an exact sum, the formula of a
  sum up to a letter (`between=[1, "n"]`), a plain sentence when the sum grows without end or does not settle, and
  the decimal when SymPy finds no exact formula but the series settles.
- `sdata.find_volume_under(..., exactly=True)` (SymPy integrate). `sdata.find_path_over_time(..., exactly=True)`
  without `at_start=` gives the general formula with its free constants (C1, C2); one second-order equation,
  `"d2x/dt2 = -k*x - c*dx/dt"`, is solved exactly (dsolve) or in numbers (solve_ivp with `dx/dt` as a second changing
  value, shown in the table); `at_start=` then needs `x` and `dx/dt`.
- Grids: `find_determinant()` (SciPy linalg.det), `take_inverse()` (linalg.inv, undo-able) and `find_eigenvalues()`
  (linalg.eigvalsh for a symmetric grid, else eigvals; biggest first), each with `exactly=True` (SymPy Matrix with
  the numbers as fractions: det, inv, eigenvals with how many times each comes); `find_null_space(exactly=True)`
  (SymPy nullspace). Exact work takes grids up to 12 x 12 (6 x 6 for eigenvalues).
- Safety: every heavy SymPy call (simplify, factor, expand, integrate, limit, series, solve, solveset, dsolve,
  summation, apart, collect and the exact grid words) runs under one time limit of 60 seconds, in one local helper
  process that is kept alive between calls (multiprocessing, started with "spawn"; it imports SymPy only, and talks
  to Python through a pipe, never the network; it writes nothing and stops when Python exits). A call that runs
  longer is stopped with a plain sentence, and the next call starts a fresh helper. Where no helper process can be
  started, SymPy runs without the limit and simplydata says so once (`SIMPLYDATA_SYMPY_HELPER=0` turns the helper
  off). A sum with letters raised to a whole power above 100 is refused before it is multiplied out (`(x + y + z +
  1)**200` would have about 1.4 million terms).
- Other names from SymPy, MATLAB and R point to the new words (apart, collect, vpa, summation, Sum, symsum,
  reduce_inequalities, refine, det, inv, eig, eigenvals ...).
- After the independent review of the batch: a series with no exact formula prints only the digits SymPy's evalf
  gives the same at 15 and 30 digits of precision (a slowly settling series such as 1/(k log(k)**2) gets 2.1, not
  ten wrong digits), and refuses when not even two agree; a sum up to a letter of the formula uses that same letter;
  a long finite sum is worked out from SymPy's formula of the sum up to n (exactly when it is a polynomial, else as a
  decimal), and a sum whose terms have more than 100,000 digits is refused; `letters_are=` reaches formulas in
  `solve` and the ranges of rules (x positive: 0 < x < 2), and a value or range that contradicts it is refused in
  `find_value_at`, `put_in`, `find_area_under`, `find_volume_under`, `find_where_*` and `draw_curve`; a rule that
  repeats (sin(x) > 0) is refused, since SymPy gives one period only; a letter every number fits is said ("y can be
  any number; x = 3 - y"); `find_eigenvalues` follows R eigen()'s order (by size for a grid that is not symmetric,
  with R isSymmetric's tolerance) and real exact eigenvalues have no imaginary part; exact grids keep a number that
  no short fraction gives back (4 + 1e-15) instead of rounding it; numbers longer than 4300 digits are shown with
  their size; `gamma`, `lgamma`, `digamma`, `beta` and `besselJ` of a number above 1000 are refused while reading;
  `put_in`, `find_value_at` and every decimal of an exact answer run under the time limit; typed decimals and
  `known=` values are the same exact numbers in exact paths; infinity is written as a word.
- The helper process: a watchdog thread ends it as soon as Python is gone (even mid-job), its own output goes to the
  null device, it has a memory limit (half the memory free when it starts, 1 to 4 GB), multiprocessing's preparation data
  leaves your script out instead of swapping `__main__`, an embedded Python whose executable is not Python runs SymPy
  in-process with a note, every SymPy call of one word shares one 60-second deadline, and the stop sentence gives
  advice for that word. On Linux and macOS multiprocessing also starts its own small resource-tracker process.
- After the second review: a series with no exact formula is bounded instead of compared at two precisions (the
  first 1,000 or 10,000 terms added by SymPy evalf, the rest between two integrals of the terms by SymPy: the
  integral test, with the trapezoid and midpoint rules when SymPy shows the terms bend upwards), and only the digits
  both bounds round to are printed (1/(k log(k)**3) now prints 2.065886539, as R); a formula is read unevaluated and
  the numbers inside `gamma`, `lgamma`, `digamma`, `beta` and `besselJ` and of powers are worked out under the time
  limit and checked first (`gamma(abs(-2000))`, `gamma(2000*x/x)` and `(1 + 1/10**4)**(10**4)` are refused, never
  worked out while reading); a repeating rule is answered when it always or never holds, or when the other rules
  keep the letter to a range of finite length (one period of SymPy solveset moved along by whole periods), and
  refused otherwise; the size of a very long number comes from SymPy N and integer_log; `find_eigenvalues(exactly=
  True)` follows R eigen()'s order also among eigenvalues of the same size; `put_in(x="y")` gives y what x was; a
  whole typed decimal is its simplest fraction again (1e23 is 10**23); the sum of r**k has no value (instead of nan)
  where |r| >= 1, so its slope has none there either, and such a formula works in `find_where_*`,
  `find_area_under` (also exactly) and `draw_curve`; each thread keeps its own deadline, and the helper start leaves
  the main script out only for its own thread; the exact grid words share one deadline; a rule always true or false
  for what the letters are, and the ranges of whole-number letters, are said plainly; typed decimals in rules are
  exact (x < 3.5 is x < 7/2).
- After the third review: every power whose base is not a plain letter or number, and every exp of a log, is sized
  before SymPy makes the number (`(abs(999)**100)**100`, `(999*x)**400`, `exp(3000*log(10))` and a typed whole
  number of 400 digits to a power are refused at once); `find_where_smallest`/`find_where_biggest` say when the
  formula has no value anywhere the search looked, instead of an infinite answer; `put_in` refuses an expression in
  place of a letter with a kind unless SymPy shows it has that kind; a repeating rule over too long a finite range
  says how many repeats it covers; a series whose terms rise to 0 gets its decimal too, the bounds leave room for
  the accuracy of SymPy's integrals, and the 1,000-term answer is kept when the 10,000-term round fails.

### Added: numbers phase, batch 3 (formulas, areas and paths, grids, nearest rows; approved by Manish 2026-11-25)

- Exact maths with SymPy (1.14 or newer), the new extra `simplydata[exact]`: `f = sdata.formula("(x + 2)**2 - 4")` with
  `f.make_simpler()`, `f.turn_into_sum()`, `f.turn_into_product()`, `f.find_slope_formula()`, `f.find_area_formula()`,
  `f.find_value_at(x=2)`, `f.put_in(x="y + 1")`, `f.show_as_latex()`, `f.find_limit_as("x", goes_to=0)`,
  `f.find_taylor_series(around=0, up_to_power=4)` and `f.undo()`; `sdata.solve("x**2 = 2", exactly=True)`;
  `nums.show_as_fraction()`. The text is checked with Python's ast before SymPy reads it, and every letter stays a
  letter (E, I, N and beta too). A formula is accepted by `find_where_smallest`, `find_where_biggest` and
  `find_area_under`. Without SymPy these words say how to install it.
- Areas and paths over time (SciPy integrate): `sdata.find_area_under("exp(-x**2)", between=[0, "infinity"])`
  (quad; `test_method="gauss"`; `exactly=True`), `sdata.find_volume_under(...)` (dblquad, tplquad, nquad),
  `sdata.find_path_over_time("dN/dt = r * N * (1 - N / K)", at_start=, between=, known=, time_step=, stop_when=)`
  (solve_ivp with R deSolve's tolerances; `exactly=True` with SymPy dsolve) and `nums.turn_into_running_area()`.
- Numbers: `take_cube_root()` (also on grids), `find_coherence_with(other)`, `take_cosine_transform()`.
- Grids: `get_numbers_at_pairs(rows=, columns=)`, `get_numbers_from_each_row_at(columns=)`,
  `find_each_patch_that(is_above=, touching=)`, `change_size_to(rows=, columns=)`, `rotate(by_degrees=)`,
  `take_matrix_exp()` and `find_null_space()`.
- Tables: `find_nearest_rows_to(point, how_many=, within=)`, `find_distances_to_rows_of(other, using=)` and
  `find_fence_around(x=, y=)` (SciPy spatial).
- Other names from SymPy, SciPy, MATLAB and R point to the new words; lessons 13 and 19 have new parts; SymPy is
  cited (Meurer et al. 2017).

### Added: NumPy + SciPy phase, batch 2 (netCDF files, labels, dates and places; approved by Manish 2026-11-25)

- netCDF files (P21, P22): `sdata.number_block("sst.nc", values="sst")` reads one variable as a block with its names,
  labels and units (decision 2: one block per variable); `values=["u", "v"]` stacks variables as a new direction
  "variable"; `"argo_*.nc"` joins several files by their labels; `keep_on_disk=True` leaves the numbers in the file
  until a word needs them (`keep_where`, `keep_by_position_in` and `get_numbers_nearest_to` cut it there);
  `empty_values=[-999]`; `with_labels={"time": dates}`. `block.save("out.nc")` writes netCDF-4, compressed.
  `sdata.show_whats_inside("file")` shows the variables, sizes, units and labels of a .nc file (and the arrays of
  .npz/.npy, the sheets of .xlsx) without reading the numbers. xarray with h5netcdf (and SciPy's engine for classic
  netCDF-3) is the extra `simplydata[xarray]` (decision 3); without it, a plain error with the install line.
- Privacy: simplydata opens only the file you name; it never downloads or sends anything. A file on a network share
  or a mapped drive is read like any file you name (as `sdata.table` does). Web addresses and every `scheme://` path
  (http, https, s3, OPeNDAP, file:// ...) and `::` tool chains are refused before anything is opened, and so are
  variables that come from another file through a hidden link (HDF5 external links, virtual datasets, soft links to
  nothing). xarray gets an absolute path with the engine named; `show_whats_inside` writes nothing. Tests run with
  the network blocked.
- Dates, labels and places on blocks: `find_average(in_each="month")` (all Januaries together; also "season",
  "year", "quarter", "day of year", "hour") and `find_average(every="month")` (each calendar month) on every block
  summary (P26, xarray groupby and resample); `find_average(in_groups_of={"latitude": 4})` for a coarser grid (P46);
  `block.find_values_at(latitude=60.5, longitude=5.25)` (P27, SciPy interpn as xarray interp);
  `block.get_numbers_nearest_to(latitude=60.4, within=0.5)` (P28); `block.turn_into_change_from_average(
  in_each="month", from_years=["1991", "2020"])` (P29; decision 8: the reference-period option was scored at build
  time, `from_years=` 99.3 against `baseline=` 37.2; confirmed by Manish 2026-11-26, and `baseline=` works as its
  other name);
  `block.get_labels_of("time")` and `block.add_labels_to("time", dates)` (P47).
- `smooth(over=[...])` on grids and blocks (P30): moving average, gaussian and median (SciPy ndimage filters with
  axes=); `block.change_size_to(latitude=90)` (SciPy ndimage.zoom; number labels follow) and
  `block.rotate(by_degrees=15)` (SciPy ndimage.rotate) (P32, block versions).
- Numbers: `nums.make_random_picks(how_many=, putting_back=True, with_chances=, with_seed=)` (P10; decision 5:
  chances must add up to 1), `nums.take_log_odds()` and `nums.turn_into_chances()` (P24, SciPy logit and expit),
  `sdata.count_ways_to_choose(3, out_of=10)` and `sdata.count_ways_to_order(3, out_of=10)` (P23, exact),
  `sdata.numbers("readings.txt", empty_values=[-999])` (P38), `sdata.make_random_numbers(of_shape=(24, 8, 12))`
  (P39, a block).
- Wiring: learn groups (3), help examples, a part of lesson 13, other names (numbers, blocks and sdata; NumPy's
  `choice` now points to make_random_picks), underneath entries (`_underneath/numbers_2.py`), method basis, manual
  library lines, h5netcdf and h5py in the extra and in CI, 22 real-data reliability cases
  (`validation/cases_underneath_numbers_2.py`: El Nino, AirPassengers, iris, Michelson, Lake Huron) against xarray,
  SciPy, NumPy and pandas and, where it has the calculation, base R. Tests: `tests/test_numbers_batch2_*.py`.

### Added: NumPy + SciPy phase, batch 1 (blocks of numbers, yes or no values, rounding and angles; approved by Manish 2026-11-25)

- `sdata.number_block(...)`: numbers with any number of directions (NumPy's n-D array), from lists inside lists, a
  NumPy array, `of_shape=(24, 8, 12), filled_with=0`, `like=other`, a long table (`directions_named=["east",
  "north"], values="height"`: the columns' values become each direction's labels) or an xarray DataArray (its names
  and labels come too). Directions have names: `directions_named=[...]`, or row and column for the last two, then
  page and book (decision 1 of the NumPy review), then direction a, b ... A block prints page by page: "page 1 of
  24 (8 rows x 12 columns)", and every shape is said in words.
- Block words: `find_shape`, `count_directions`, `find_direction_names`, `get_number_at(hour=1, row=2, column=3)`,
  `get_all_numbers`, `turn_into_table` (one column per direction), summaries with `over=` (the directions that go)
  and `in_each=` (the ones kept), `turn_into_running_total(over=)`, `keep_by_position_in` and
  `remove_by_position_in`, `keep_where` and `remove_where` on labels (a range in either order, also when the labels
  run downward), `change_shape_to(8, "rest")` and `change_shape_to(one_row_per="image")` (with `fill="repeat"`),
  `add_direction`, `remove_directions_of_size_one`, `swap_directions`, `move_direction`, `reverse(over=)`,
  `rotate(by_quarter_turns=)`, `move_round_by(3, over=)`, `insert_numbers(at_position=, over=)`,
  `repeat_each_number`, `repeat_whole_block`, `add_numbers_from(other, over=)`, `split_into_pieces`,
  `split_into_one_block_per`, and `sdata.stack_up([a, b, c], as_new_direction="image")`. The maths words take
  `over=`: `plate.subtract(blank, over="row")`.
- Stretching (NumPy's broadcasting) in plain words: blocks that name every direction line up by name (xarray when the
  new extra `simplydata[xarray]` is installed, NumPy expand_dims and transpose otherwise, with a test that both
  agree), others from the right as NumPy does; a clash says, in at most five lines, how the shapes line up and what
  to write instead; words say which numbers were used again, symbols only when both sides stretch.
  `block.show_how_it_lines_up_with(other)`, `only_show_new_shape=True` on every shape-changing word and summary,
  `block.stretch_to(shape)`, `sdata.stretch_to_same_shape(a, b)`, `sdata.hide_stretching_notes()` and
  `sdata.show_stretching_notes()`.
- Yes or no values: `nums.turn_into_yes_or_no(is_above=20)` with `&`, `|` and `~`; `keep_numbers_where`,
  `remove_numbers_where`, `replace_numbers_where(yes_no, with_value="empty")`; `count_numbers_that`,
  `check_if_any_number`, `check_if_all_numbers` (with `over=` on grids and blocks); `check_if_same_as(other,
  within=)`; `grid.keep_rows_where(column=3, is_above=0.5)` and `grid.remove_rows_where`.
  `replace_each_number_that(..., with_value="empty")` works too.
- Rounding and angles: `round_down()`, `round_up()`, `take_whole_part()`; `take_sin`, `take_cos`, `take_tan` (radians,
  as NumPy; `degrees=True` for degrees); `change_angles_to("degrees")`; `divide_by(7, rounding_down=True)`.
- `find_where_biggest()` and `find_where_smallest()` on numbers, grids and blocks: the position counted from 1 (with
  the NumPy index in the sentence), `over=` for one position along a direction.
- `make_pair_table_with(other, by_subtracting=True)`: every pair (NumPy outer; `as_blocks=True` for Kronecker).
- `take_fourier_transform(with_zero_in_middle=True)`: frequency 0 in the middle (SciPy fftshift); the inverse
  transform puts the order back.
- Other tools' names point to the new words (reshape, squeeze, expand_dims, flip, roll, tile, broadcast_to,
  broadcast_shapes, outer, floor, argmax, isclose, count_nonzero ...). Underneath entries, method basis, learn groups
  and two new parts of the numbers lesson; 49 new real-data cases in the reliability study
  (validation/cases_underneath_numbers_1.py: iris as a block, AirPassengers, Lake Huron, Michelson), each against
  NumPy and base R.

### Changed: NumPy + SciPy phase, batch 1

- `table.values_at` is now `table.find_values_at` (decision 7: a verb, as `find_value_at`); the old name works for one
  release with a note.
- Lessons, help examples and the 30-day guide call a page of charts `charts` (`charts = sdata.put_side_by_side(a, b)`),
  since "page" is now the name of a block's third direction.

### Added: charts phase, batch 1 (the priority-1 matplotlib and seaborn words; approved by Manish 2026-11-25)

- Reading a chart back: `chart.get_text_drawn()` (a table of every piece of text: title, axis names, legend title and
  entries, notes, captions, panel letters, tick words, numbers on bars, names next to dots, with where each legend or
  note is), `chart.get_scales_drawn()` (a table of every scale: x, y, second y, z and colour, with its name, range,
  kind, whether it is flipped, its ticks and tick words, the panels sharing its range, and a colour scale's map and
  middle) and `chart.get_size(unit="cm")` (the pair of `set_size`). All three read what matplotlib drew, as
  `get_numbers_drawn()` does; pages of charts have them too.
- `get_numbers_drawn()` gives each drawn point its `colour` ("#0072b2") and, when a named colour has exactly that
  code, its `colour name` ("blue").
- `chart.get_size()` gives the size `chart.save()` writes at 300 dots per inch (read from the picture itself): exactly the size `set_size` asked for, or without it the page trimmed to what is drawn.
- `with_one_legend=True` stops with a message naming the chart that differs unless every chart shows the same legend (name, groups in the same order, colours, kind of mark, shapes, dashes and patterns).
- In black and white the greys stay between about 25 % and 75 % with black edges; patterns are drawn in black or white, whichever shows; boxes, violins and density curves get patterns or dashes too, box medians are white with a black rim, heat maps, contour maps and surfaces use greys (a two-sided scale prints a note), and a page in black and white gets the patterns.
- `chart.undo()`: takes the last word back (a layer, a title, the style, the size), as `table.undo()` does.
- `chart.put_legend_inside("top left")` (or "top right", "bottom left", "bottom right", "top", "bottom", "left",
  "right", "middle", "best").
- `sdata.put_in_rows_and_columns([[a, a], [b, c]], widths=[2, 1], heights=[2, 1])`: rows given as lists, a chart
  named in several places spans them, `None` leaves a place empty; `widths=` and `heights=` also work on a plain
  grid. `with_one_legend=True` on `put_side_by_side`, `put_one_above_other` and `put_in_rows_and_columns`: one
  legend for the whole page.
- `chart.write_letter("B")`: a panel letter on a chart that is not on a page.
- `write_note(..., where="top left")` (a fixed place in the plot), `with_box=True` (a frame round the note) and
  `with_curved_arrow=True`.
- Second cues besides colour: `hatched=True` on `draw_bars`, `draw_histogram`, `draw_area` and `draw_pie` (each group
  its own pattern, in the legend too), `hollow=True` on `draw_dots`, `dashed="city"` (each group its own dashes) and
  `dotted=True` on `draw_lines`, and `chart.use_shapes("circle", "square", "triangle")`.
- `use_style("black and white")`: greys, with patterns, dashes and shapes for the groups; "greyscale" and
  "grayscale" mean the same.
- `use_colours("Set2")`, `use_colours("colour-blind safe")` and `use_colours("viridis", how_many=5)`: named colour
  sets (seaborn's `color_palette`).
- `save("logo.png", see_through=True)`: no background. `.eps` files can be saved (see-through marks are saved solid,
  with a note).
- Other names point to the new words: `get_title`, `get_xlim`, `get_size_inches`, `move_legend`, `tag_levels` ...

### Changed: charts phase, batch 1

- matplotlib 3.11 or newer is needed (`matplotlib>=3.11,<4`; it was `>=3.10`): patterns are drawn in white on dark
  fills with matplotlib's `set_hatchcolor`, which 3.10 does not have (there a pattern always takes the edge
  colour, so in black and white, with black edges, it could not be seen on dark greys).
- Text in saved `.pdf`, `.eps` and `.svg` files stays real text: fonts are kept as TrueType (Type 42) in PDF and
  PostScript, which journal checkers accept, and as text in SVG (decision D6). Files get a little bigger.
- Every chart type starts with `draw_` (decision D11): `draw_sticks`, `draw_spectrum`, `draw_spectrum_over_time`,
  `draw_lag_dots`, `draw_peak_dots`, `draw_difference_dots`, `draw_forecast`, `draw_trend_and_season`,
  `draw_autocorrelation_bars`, `draw_cross_correlation_bars`, `draw_trade_off_curve` and `draw_forest_plot`. The old
  names still work for one release, with a note.

### Fixed: charts phase, batch 1

- `get_numbers_drawn()` no longer stops on lines drawn at named x positions (error bars on dots at groups, as on
  iris): the numbers matplotlib turned the names into are read, and given back as the names.
- `get_numbers_drawn()` on a surface gives each drawn grid point once (kind "surface"), with its height in `value`,
  instead of every corner of every piece.
- `get_numbers_drawn()`: 3D dots coloured by a number keep each dot's colour (matplotlib sorts the drawn colours by depth); colours that cannot be matched to the points are left empty, never guessed.
- `get_scales_drawn()` gives the `middle=` asked for on every colour scale, names heat-map axes as groups, and gives log-axis tick words as shown ("10²", with the small ticks 30, 40 ...); `get_text_drawn()` reads a page title once. `.eps` notes every see-through part (seaborn's bands too), not only `transparency=`.
- `get_numbers_drawn()`: what is drawn on a second y-axis belongs to the panel it is on (panel 1 of a single
  chart), its layers after the panel's own, as the docstring always said.

### Added: charts phase, batch 2 (priority-2 matplotlib and seaborn words; approved by Manish 2026-11-25)

- New chart words: `draw_wind_rose(direction=, speed=, every=30)` (NumPy histogram2d counts as bars round a
  compass), `draw_rug_lines(x=)` (seaborn rugplot), `draw_arrow(start=, end=)`, `put_chart_inside(other_chart,
  where=, size=)`, `add_second_x(...)` (a column, or `formula=` for the same places in other units), `hide_frame()`,
  `hide_ticks_x()` / `_y()`, `show_small_ticks_x()` / `_y()`, `use_true_shape()`, `make_square()`,
  `put_colour_bar_at_bottom()` / `_at_top()` / `_at_left()`, `hide_colour_bar()`, `put_ticks_colour_bar(...)`, the
  3D words `draw_lines_3d()`, `label_z()`, `set_range_z()`, `put_ticks_z()`, `look_from(height=, around=)`
  (`view_from` works too), and `say_what_it_shows()`, which prints and gives back what a chart shows: each chart
  type you drew with its columns and groups ("3 lines, one for each city: ..."), error bars, lines on top, and the
  axes, legend and colour bar read from the drawn figure; nothing is counted or worked out (`describe` points to
  it).
- New options: `y=` on `draw_histogram` and `draw_density` (two-way), `in_halves=True` on `draw_violins`,
  `show=` and `error=` on `draw_dots` (one dot per group, seaborn pointplot; number x keeps its spacing),
  `stacked="percent"` on `draw_bars` and `draw_area` (shares of totals, with the axis named "percent of total";
  values below 0 are refused, and empty places and stacks with a total of 0 get a note), `hole=` on `draw_pie`, `as_wires=` and `with_height_lines=` on `draw_surface`, `between=` on
  `draw_line_at_y` and `draw_line_at_x`, `title=` and `ticks=` on `use_font_size`, `per_row=` on
  `put_legend_at_bottom`, `put_legend_at_top` and `put_legend_inside`, and `formula=` on `add_second_y` (the way back by SciPy brentq).
- One option, one meaning: `value=` and `z=` are the same option on `draw_heatmap`, `draw_contour` and
  `draw_surface`; `x=` and `y=` mean `labels=` and `values=` on `draw_pie`.

- Both batches together: `chart.undo()` takes back every batch-2 word and names the word you used
  ("Undone: chart.draw_wind_rose()", not the step inside it); in black and white, wind roses get greys and a pattern
  for each speed band, 3D lines get dashes, average dots (`show=`) get shapes (`use_shapes` works on them too) and
  two-way histograms get greys; `say_what_it_shows()` names a panel letter (not as a title), notes with their text,
  where a legend was put, patterns, hollow dots, dashes, dot shapes and the black-and-white style; pages have
  `page.say_what_it_shows()` (each chart by its letter and place); `hatched=True` and `drawn_as="outline"` on
  `draw_histogram` are refused together, as `hatched=` with `y=`.

### Changed: charts phase, batch 2

- `draw_histogram(steps=True)` is now `draw_histogram(drawn_as="outline")`; `steps=True` works for one release with
  a note.
- The other name `windrose` now points to `draw_wind_rose` (it pointed to `draw_polar`).

### Added: charts phase, batch 3 (web pages and the priority-3 words; approved by Manish 2026-11-25)

- Web pages: `chart.save("marks.html")` and `chart.show_in_web_page()`. The chart is drawn by matplotlib and seaborn
  as for a picture, and what they drew is copied into plotly (decision D3): the same numbers, words and scales as
  the picture, nothing worked out again. Point at marks, zoom, click the legend. Lines, dots, bars, bands, error
  bars, stems, shapes, contour lines, heat maps, hexagons, pies, round charts, 3D lines, dots, surfaces and bars,
  notes, legends, colour bars, pages of charts and animations (a play button and a slider) all go to the web page.
  Needs the new extra `pip install "simplydata[web]"` (plotly); without it the two words say how to install it.
- Privacy: plotly.js is written inside the page, so it opens with no internet and loads nothing (no web address, no
  MathJax, no web fonts, plotly's links and picture button switched off); pictures still come from matplotlib
  (decision D4). `show_in_web_page()` writes the page to a file on this computer and opens it in the browser (no
  server), or shows it below the cell in a notebook. Saving says once that the page holds the numbers drawn.
- `chart.show_when_pointing("name", "class")`: the columns shown when pointing at a dot or a line (only those, never
  the whole row); `all_lines=True` shows every line at that x. `chart.add_range_bar_x()`: a bar under the x-axis to
  choose the range shown. A picture leaves both out, with a note once.
- Refused in web pages with one sentence (decision D5): `chart.break_between_y(50, 500)` (a broken y-axis, drawn on
  two panels as in the matplotlib gallery), `chart.use_scale_y("square root")` / `use_scale_x` (also "logit" and
  "asinh") and `use_log_scale_y(through_zero=True)` / `use_log_scale_x(through_zero=True)` (matplotlib's symlog);
  all three work in pictures.
- `chart.use_background_colour("ivory")`, `chart.draw_hexagon_bins(x=, y=)` (matplotlib hexbin, with a colour bar
  of the counts), `draw_side_histograms(drawn_as="density")` (seaborn kdeplot on the edges),
  `chart.draw_time_bars(start=, end=, y=)` (bars from a start to an end, dates or numbers),
  `chart.draw_rectangle(x_between=, y_between=)`, `chart.draw_circle(centre=, radius=)`,
  `chart.draw_residual_dots(x=, y=)` (seaborn residplot), `chart.draw_event_lines(x=, y=)` (matplotlib eventplot) and
  `chart.draw_bars_3d(x=, y=, z=)` (matplotlib bar3d, with a note that a heat map is often clearer).
- `get_numbers_drawn()` reads hexagons (kind "hexagon": the centre and the count of each), circles and 3D bars;
  `get_scales_drawn()` names a square-root scale "square root". `say_what_it_shows()` describes the new words, a
  broken axis and the other scales.
- `interactive=True` on `sdata.chart()` and `table.start_chart()`, and plotly names (`write_html`, `iplot`,
  `hovertemplate`, `rangeslider`, `hexbin`, `bar3d` ...) point to the simplydata words. `sdata.show_packages_used()`
  lists plotly when a web page was made.

### Fixed: charts phase, batch 3 (after the independent review)

- `show_when_pointing()` shows a row's columns only on marks that are single rows of the table (dots drawn from the
  rows, and lines with one row at each point), decided from the step that drew the mark; averages, bars, error
  bars, bands, fitted lines, histograms, densities and hexagons say what they are ("the average of several rows")
  and are never matched to a row by their value. A note says so. Groups with the same x and y keep their own rows.
- A second scale (`add_second_x` / `add_second_y`, with `formula=` or a column) is drawn on the web page: it
  overlays its panel's axis on the far side, and its marks use the panel's other axis.
- `break_between_y` refuses a break that would hide drawn values (it says how many, and their range) or leave a part
  empty, checked on the drawn data; `get_numbers_drawn()` lists each point once, on the part that shows it (panel 1
  the upper part, panel 2 the lower).
- What a web page cannot draw is said in a note. Pages fit the window (no sideways scrolling; a chart wider than
  1100 pixels is drawn smaller, text with it); legends are held at matplotlib's corner and show patterns;
  contour maps get a banded colour bar; the animation's buttons sit beside the slider; 3D charts keep their tick
  words inside the scene.
- `show_in_web_page()` in a notebook says once that the page holds the numbers; from a script it says where the
  temporary file is and that it holds the data.
- `get_numbers_drawn()` reads a second y-axis's marks on its panel's x-axis (names of groups, not their places), and
  `get_text_drawn()` lists no tick words of an axis that is not drawn.
- Found by the reliability study of the charts phase: `get_numbers_drawn()` read a band drawn sideways
  (`fill_betweenx`: violins, the density curve on the right of `draw_side_histograms`) with x and y swapped, so the
  web page left the violin bodies out. Each row is now its place on y and its ends along x.
- Web pages: a log axis draws grid lines only where the picture does (at its big ticks, not at the small ticks it
  writes words at); a legend that only just misses a mark in the picture goes outside the chart on the right, the
  page made wider for it, so it covers nothing in a narrow window; marks are given to plotly in matplotlib's
  drawing order, so a violin's box shows over its body.

### Added: the reliability study of the charts phase

- `validation/cases_underneath_charts_2.py`: 56 cases on real data (mtcars, iris, warpbreaks, Seatbelts, Lake Huron,
  birthwt, airquality, the Stanford heart transplant data) for the new chart words and options of batches 1 to 3,
  each against the same chart drawn with matplotlib, seaborn or pandas and, where it is plain base R, against R;
  the web-page words are checked on the plotly figure's own data.

### Changed: Polars and pyarrow are now installed with simplydata (decided by Manish 2026-11-25)

- Polars and pyarrow are now installed with simplydata (`polars>=1.43.2,<3`, `pyarrow>=19,<27`), because several
  table words run on Polars for every table so that pandas and Polars tables give one answer (`round_dates_in`,
  `matches_pattern=` on rows, `replace_text_in(capitals_matter=False)`, `join_with(match="nearest before")`).
  `pip install "simplydata[fast]"` still works and adds nothing more. The messages that asked to install
  `simplydata[fast]` are gone. The lowest Polars is now 1.43.2: older ones stop with a panic in
  `turn_into_dates(written_like=)` for written-out month names.

### Fixed

- One set of time zone rules on every computer (decided by Manish 2026-11-26). pandas reads the clock of a column
  with a time zone through the computer's copy of the world time zone data, Polars through its own; the copies can
  differ before 1970 (Debian and Ubuntu keep Norway's summer time of 1959 to 1965, the main IANA data does not), so
  on Linux 1 July 1959 00:00 in Oslo was month 7 on a pandas table and month 6 on a Polars table. Every date step on
  a column with a time zone now reads and writes its clock through Polars on both engines: the parts of a date,
  `turn_into_text`, `add_column(plus=, minus=, by_subtracting=, counted_in=)`, joined text, `every=`, cross-table
  column names, `keep_rows_where` on dates, `change_time_zone_in(recorded_in=)`, `describe_columns`,
  `add_missing_dates`, `round_dates_in` and Excel and Stata files. Local clock times before 1970 follow the main
  world time-zone data (IANA), the same on every computer; the moments themselves never change. For example,
  Norway's summer time of 1959-65 is not included (it is only in IANA's "backzone" file, which Ubuntu and R on Linux
  include). The reliability study compares pandas through Python's zoneinfo read from the tzdata package (IANA's main
  data) on every system, so `tzdata` (2023.3 to 2027) joins the `test` extra. Where R reads a copy with the
  backzone, its Oslo numbers are listed as an explained difference, only when R given IANA's main data gives simplydata's numbers.
- Time zone names with `_`, `-`, `+` or digits (`America/New_York`, `America/Port-au-Prince`, `Etc/GMT+5`,
  `America/Argentina/Buenos_Aires`) on a pandas table. narwhals (2.27 to 2.29) reads the kind of a pandas column from
  its written dtype with a pattern that takes only letters and `/` in the zone, so such a column was `Unknown`: every
  date word on a pandas table (the parts of a date, days between, `plus=`, `round_dates_in`, `change_time_zone_in`,
  `keep_rows_where`, `every=`, `join_with(match="nearest")`, `add_missing_dates` ...) stopped or called the column
  "other values". simplydata now widens that one narwhals pattern when it is loaded, and only while narwhals needs it;
  the date steps still run in pandas' and Polars' own methods. Polars tables were not affected.
- `every="month"` (and `"quarter"`, `"year"`) on a pandas column with a time zone east of UTC: narwhals truncated
  pandas dates on the UTC clock, so 1 July 00:00 in Oslo was counted in June. It is now truncated by Polars
  `dt.truncate` on the column's own clock, as on a Polars table.
- `keep_rows_where` (`is_after=`, `is_before=`, `is_between=`, a written condition such as `"t > '2024-01-01'"`) on a
  column with a time zone stopped on both engines (a time without a zone cannot be compared with one). A date or time
  given there is now read on the column's clock (pandas `Timestamp.tz_localize`); one that never happens or happens
  twice there stops with a message.
- `round_dates_in`: on a pandas table the sentence counted empty cells as changed.
- `table.save()` with a column that has a time zone: a .csv, .tsv, .csv.gz or .tsv.gz file gets the times with
  their UTC offset in one layout on both engines (`2024-07-01 23:45:00-04:00`; Polars wrote
  `2024-07-01T23:45:00.000000-0400`), and `sdata.table()` now reads a column of such times back as the same
  moments on the UTC clock (pandas `to_datetime(format="ISO8601", utc=True)`); a note names the zone that a text
  file cannot keep. Excel (.xlsx, also `in_sheet=`) and Stata (.dta) have no time zones, and pandas stopped with
  its own error: the clock times of the zone are now saved (pandas `dt.tz_localize(None)`), with a note naming
  the zone and how to save UTC times instead.
- `sdata.table(..., fast=True)`: a blank line in a CSV or TSV file is now skipped, as without `fast=True`. Polars
  made it a row of empty cells, the same row as a line of empty fields (`,,`), which both engines keep; Polars
  cannot tell the two apart, so a file with a row of only empty cells is read by pandas (`skip_blank_lines`) and
  then handed to Polars.

### Added: tables phase, batch 2 (ranks 16-30 of the tables proposal; approved by Manish 2026-11-25)

- `sdata.table(..., columns=[...], column_names=[...], skip_lines_starting_with="#")`: read only some columns (in the
  order given), name the columns of a file without a header line, and skip a logger's note lines (pandas `usecols=`,
  `header=None, names=`, `comment=`; Polars `columns=`, `new_columns=`, `comment_prefix=`). `usecols=`, `names=`,
  `comment=` and friends run with a note once; `header=` points to `column_names=`.
- `capitals_matter=False` on `keep_rows_where`, `remove_rows_where`, `replace_values_in`, `replace_text_in`,
  `find_percent_of_rows_where`, `keep_columns` and `remove_columns`; `matches_pattern=` on `keep_rows_where` and
  `remove_rows_where`. `ignore_case=`, `case=` and `regex=` point to them.
- Durations: `add_column("check_on", from_column="date", plus="1 month")` (also "30 days", "2 weeks", "1 year",
  "12 hours", and `minus=`); `add_column(..., by_subtracting=[end, start], counted_in="hours")`.
- `written_like="31.12.2026"` on `turn_into_text` and `turn_into_dates`: an example date instead of % codes.
- `table.add_missing_combinations_of("station", "depth_m")`, `table.count_columns()`,
  `table.rename_columns({...})` / `rename_columns(add_in_front="w_")`, `table.round_dates_in("date",
  down_to="month")` (`up_to=`, `to_the=`), `table.change_time_zone_in("time", to="UTC", recorded_in="Europe/Oslo")`,
  `table.spread_into_yes_no_columns("fruit")` (empty cells get a column "fruit: (empty)" on both engines),
  `table.fill_empty_cells_from(other, using="id")`.
- `with_totals=True` on `count_rows`, `find_total_of` and `find_average_of` cross tables (a "(total)" row and column; rows with an empty key count in them, unlike pandas margins); `fill_empty_cells_in(...,
  from_column=)`; new `part=` values on `add_column_with_part_of_date` ("date", "time", "second", "is weekend", "days
  in month", "is month end", "is leap year", "year and month"); `add_rank_column(..., for_each_group_in=,
  when_tied=)`; `add_group_column(..., into_equal_groups=4)`.
- One rule on both engines where pandas and Polars differ: `capitals_matter=False` compares after pandas `str.casefold()`; `matches_pattern=` on rows, `round_dates_in` and `replace_text_in(capitals_matter=False)` run through Polars; `into_equal_groups=` through pandas `qcut`.
- Other names: `shape` points to count_rows and count_columns, `crosstab` to count_rows(across=) first, `complete`
  to add_missing_combinations_of and add_missing_dates; get_dummies, tz_convert, combine_first, qcut, strftime ...
  point to the new words.

### Added: tables phase, batch 1 (the 15 jobs a messy table needs most; approved by Manish 2026-11-25)

- `sdata.table("lab.csv", read_as_text=["sample_id"])` keeps columns as text, exactly as typed: 007 stays 007 and a
  lab code such as 3-12 stays text (pandas `read_csv(dtype=)`, Polars `schema_overrides=`). pandas' `dtype=` and
  Polars' `schema_overrides=` (and R's `col_types=`, `colClasses=`) run as `read_as_text=` with a note once when
  every type in them is text.
- `join_with`: `using={"name": "student"}` pairs differently named columns; `keep="all rows from the other table"`
  (the right join); `check_that="each row has one match"` (or "each key appears once in both", "each key appears
  once here") runs pandas' and Polars' own `validate=` and names the repeated keys before anything is joined;
  `with_match_column=True` adds a column "found in" ("both", "this table only", "other table only").
  `how="left"` and friends run as `keep=` with a note once; `left_on=`, `right_on=`, `validate=` and `indicator=`
  point to the simplydata way and never run.
- `table.keep_rows_found_in(other, using=)` and `table.remove_rows_found_in(other, using=)`: semi and anti joins.
- `table.clean_column_names()`: "Max Temp (°C)" becomes max_temp_c (the R janitor rule; pH becomes ph).
- `table.remove_rows_that_are_all_empty()` and `table.remove_columns_that_are_all_empty()`.
- `table.show_duplicate_rows(columns=)` shows every copy with its row number; `remove_duplicate_rows(keep="last")`
  and `keep="none"`.
- `table.add_row_summary_column(name, columns=, show=)`: the average (total, median, ...) across the columns of
  each row.
- `spread_into_columns(..., show="total")` combines rows that would fill the same cell; without `show=` the word
  stops and names the repeated pairs. A pair that never appears stays an empty cell.
- `keep_first_rows`, `keep_last_rows` and `keep_rows_by_position` take `for_each_group_in=`.
- `table.turn_into_categories(column, in_order=[...])`: sorting, group summaries and charts follow the order; a
  value not in the list stops the word with its name.
- `change_column(..., in_rows_where="marks >= 50")`, and `in_rows_where=` on `replace_values_in` and
  `fill_empty_cells_in`: only the rows that meet the condition change.
- `table.keep_groups_where("average(marks) >= 50", for_each_group_in=)` and `remove_groups_where`.
- `table.add_running_column(name, from_column=, show="total")` and `table.add_row_number_column(name,
  for_each_group_in=, sorted_by=)`.
- `table.split_into_rows("genes", separator=";")`.
- New practice tables from one made-up fjord cruise, messy on purpose: `fjord_samples`, `fjord_lab`,
  `fjord_stations`, `fjord_logger` (docs/make_fjord_tables.py), and lesson 37, "Tables: a messy file from a fjord
  cruise". Each new word has a "same underneath" entry (pandas and Polars) and its basis in
  docs/how_simplydata_chooses.md; other names from pandas, Polars and R (semi_join, explode, cumsum, rowMeans,
  factor, clean_names ...) point to the new words.

### Added: tables phase, batch 3 (ranks 31-44 of the proposal; approved by Manish 2026-11-25)

- `table.add_zeros_in_front_of("sample_id", to_length=3)`: "7" becomes "007" (pandas and Polars `str.zfill`);
  longer texts are never cut.
- `find_summary_of(show=["first", "last"])`: the first and last filled value in the order of the rows; with
  `every="month"`, `show=["first", "biggest", "smallest", "last"]` gives open, high, low and close.
- `sort_by("class", "marks", biggest_first=[False, True])`: a direction for each column. Polars' `descending=`
  runs as `biggest_first=`; pandas' `ascending=` (the opposite) points and never runs.
- `gather_into_rows(starts_with="pain_week_", ...)`, and `ends_with=`, `matches_pattern=`: the columns chosen by
  their names, as in `keep_columns`.
- `table.move_columns("marks", to="start")` (or `to="end"`, `after="name"`).
- `table.show_rows_with_empty_cells_in(columns=)`: the rows with a hole, with their row numbers.
- `join_with(rain, using="date", match="nearest before", within="2 days")` (pandas `merge_asof`, Polars
  `join_asof`; also "nearest after" and "nearest"), and `join_with(other, keep="every combination")` (a cross
  join).
- `table.show_differences_from(other)` (pandas `compare`) and `table.check_if_same_as(other)` (pandas and Polars
  `equals`, kinds too).
- File types by name: read .csv.gz, .tsv.gz, .zip (one CSV inside), .feather and .arrow, .jsonl and .ndjson, .xml,
  .sas7bdat, and the databases .sqlite, .db and .duckdb (`sdata.table("lab.sqlite", table_name="samples")`); save
  .csv.gz, .tsv.gz, .feather, .jsonl, .dta and .html, and one table of a database file with
  `table.save("results.sqlite", in_table="river")`, which replaces that table and keeps the others (the mirror of
  `in_sheet=`).
- `table.run_sql("SELECT ... FROM data ...")` and `sdata.run_sql("SELECT ... FROM 'river/*.parquet' ...")`: SQL
  through DuckDB, a new optional extra (`pip install "simplydata[sql]"`); without DuckDB both words stop with the
  install line. For sensitive data, DuckDB is opened with no extensions installed or loaded on their own (so it
  cannot read web or cloud addresses), its settings locked and only one SELECT allowed (checked by DuckDB's own
  parser); a query naming any scheme:// address but file:// (https://, s3://, adl:// ...) is refused before DuckDB
  sees it, and a query on a table cannot open files.
- `tables = table.make_one_table_for_each_group_in("station")`: one table for each group, `tables["Station A"]`.
- Formula functions `length(name)` and `count_text(genes, ";")` (pandas `str.len`, `str.count`; Polars
  `len_chars`, `count_matches`); `length()` works in conditions too.
- `table.as_list()`: one dict per row, for plain Python.
- Each new word and option has a "same underneath" entry (pandas and Polars, or DuckDB, sqlite3) and its basis;
  other names (zfill, relocate, compare, equals, merge_asof, cross_join, partition_by, to_dicts, to_sql, sqldf ...)
  point to them.

### Changed: a front door for new users

- New motto: "Learn basic Python, and simplydata takes you from your first table to sound statistics, in plain
  words, with its results checked against the field's standard tools." It replaces the old one in the README,
  pyproject, CITATION.cff, CONTRIBUTING.md, the package docstring and the title pages of the manual, dictionary
  and 30-day guide.
- A tagline under it, in bold italics, in the README's first screen, on the manual's title page and on the
  30-day guide's front page: ***Easy to do, and you know why you're doing it.***
- The second line says "safe for sensitive data" (was "patient data"), and so do the README's question on it and
  the issue form.
- The README now opens with who it is for, install, a quick start with its real output and where to go next,
  then questions new users ask (why not pandas or R, why not ChatGPT, jamovi or JASP, sensitive data, R). The long
  lists (packages, tasks, fields, lessons, examples by area) moved to
  [docs/what_simplydata_handles.md](docs/what_simplydata_handles.md); the tests check them there.
- The README says why the names are long (you read them more than you type them, you can guess them, and the
  editor completes them), shows three tested "same underneath" pairs side by side, and recommends VS Code or
  Jupyter with a few setup steps; so do the manual's "Install and first steps" and day 1 of the 30 days.
- The 30 days have a new order. Both tracks open a real practice table on day 1 or 2 and test a first difference
  by day 4 (Python track) or day 6 (beginner track); charts are woven in on four days. Models are split over two
  days (Python) or three (beginner), survival curves have a day of their own, and fitting and distributions have
  one day each. Patterns across many columns (lesson 17) and planning a study (lesson 18, example 3) are two
  optional extra days, 31 and 32, opened only with `sdata.show_day(31)` and `sdata.show_day(32)`.
- Progress files of the old order are moved to the new one the first time they are read, with a one-time note: a
  new day is ticked when its lessons were all done before, `sdata.show_today()` carries on with the first day not
  done, and a finished course stays finished. New progress files say which order they follow (`"course": 2`), and
  remember the days passed over with `show_today(follow_calendar=True)`.

### New: easier for new users

- A note when rows repeat one person: when a test or model word (compare_averages_of, compare_spreads_of,
  find_correlation_between, explain, fit_line and the like) runs on a table where an ID column repeats, such as
  "name" in the marks table, one line after the result says so and names the ways out (`matched_by=`,
  `grouped_by=`, `compare_matched_columns`, one row per person). It counts different values only, never changes the
  method and never refuses. An ID column is one named like an ID ("name", "subject", "patient_id", "Sample ID" ...)
  with at least 4 different values, or a column of codes ("P01", "S12") with at least 10 values in 2 to 10 rows
  each; columns the call uses, and calls with matched_by= or grouped_by=, get no note.
- `table.make_copy()` gives an independent copy that keeps the steps so far (pandas `df.copy()`, Polars
  `df.clone()`); `copy.copy(table)` and `copy.deepcopy(table)` do the same. `copy`, `clone`, `deepcopy` and
  `duplicate` point to it.
- `table.count_empty_cells_in("OD600")` and `table.count_empty_cells_in(["a", "b"])` count the empty cells of those
  columns; with no column it counts every column as before, and `show="patterns"` takes the columns too.
- Charts whose `colour=` can be a column (draw_bars, draw_dots, draw_boxes, draw_survival_curves and 16 more) take
  `for_each_group_in=` for the same thing, as the table words do, with a note once; seaborn's `hue=` works too.
- Option names from other tools work with a note once: `on=` and `by=` on `join_with` (its `using=`); `by=`,
  `groupby=` and `group_by=` on every word with `for_each_group_in=`; `random_state=` on every word with
  `with_seed=`; `subset=` on `remove_duplicate_rows` (its `columns=`).

### Changed: copies, not shared tables (check your code)

- `table.as_pandas()` and `table.as_polars()` give a copy: changing it no longer changes the simplydata table, and
  later steps on the table no longer change it (as `nums.as_numpy()` already did). `sdata.table(df)` copies `df`, so
  changing `df` afterwards leaves the table as it was. Under pandas 3 the copy costs nothing until one of them
  changes (copy-on-write).

### New: name completion in editors

- simplydata ships a `py.typed` marker, and every step that gives back the same table, chart or numbers says so in
  its type hints, so VS Code (Pylance) and Jupyter (Jedi) complete `t.keep...` after `t = sdata.table(...)`, and
  chained steps such as `t.keep_rows_where(...).sort_by(...)`. `sdata.get_example()`, `start_chart()`,
  `get_column()`, `turn_into_table()` and `sdata.distribution()` say what they give back. Type hints only: nothing
  runs differently. A test checks the completion with Jedi.

### Changed: reshaping words renamed, and one new word (check your code)

- `table.turn_rows_into_columns` is now `table.spread_into_columns(names_from=..., values_from=...)`, and
  `table.turn_columns_into_rows` is now `table.gather_into_rows(columns, names_to=..., values_to=...)`. The options
  are unchanged; the old names keep working for one release and print a one-line note with the new name.
- `spread_into_columns` adds a note when the new columns get empty cells because another column differs between
  rows that would otherwise merge (hours in the marks table), naming that column and saying how to keep only the
  columns you need.
- New: `table.swap_rows_and_columns()` flips the whole table (pandas `set_index(first).T`; a Polars table goes
  through pandas and back). The first column names the new columns when it holds text with no repeat and no empty
  cell; otherwise they are numbered "1", "2" ... and a note says why. `transpose`, `T` and `t` point to it.

### Fixed: lessons that treated repeated rows as independent

- The marks table has each child three times (one row per subject). Lesson 14 compared the classes on all 54 rows
  and the subjects with Kruskal-Wallis, as if the rows were 54 children. The classes are now compared on one average
  per child (`find_average_of(..., for_each_group_in=["class", "name"])`) or on one subject, and the subjects within
  each child (`compare_matched_columns`, the Friedman test). The lesson says why in a plain sentence. Lessons 12,
  15 and 19, the 30-day guide and the examples and docstrings of the test words do the same.
- The school examples (pupils in 12 schools) that fit ordinary models now say that the p-values are a little too
  small without `grouped_by="school"`.

### Fixed: clearer messages

- `table["marks"]` after a step that took the column away names that step and says `table.undo()`; every
  "no column" message lists the columns there are.
- `table.count_empty_cells_in(show="OD600")` says show= takes only "patterns" and how to count that column,
  instead of `does not know show="OD600"` (a column in the first place is now counted, see above).
- When R does not start, the message says whether R was not found, whether R_HOME points to a folder without R, or
  that R is installed but did not start from Python (with what to try), instead of rpy2's own error.
- `compare_to_truth` without R: the Method line says the likelihood ratios were not computed, and their rows say so,
  instead of naming R epiR as if it had run.
- `remove_duplicate_rows()` that removes nothing says so, and names the columns in which rows that are otherwise the
  same differ.
- Holm's, Bonferroni's, Tukey's and Dunnett's adjustments keep the chance of any false alarm "at most 5 %" (it said
  "stays at 5 %").

### New: several tables in one Excel file

- `table.save("results.xlsx", in_sheet="cleaned")` saves the table as one sheet and keeps the other sheets of the
  file (pandas `ExcelWriter(mode="a", if_sheet_exists="replace")` with openpyxl). A sheet of the same name is
  replaced, and simplydata says so; a file that does not exist is made. Sheet names follow Excel's rules (at most 31
  characters, none of `: \ / ? * [ ]`, no apostrophe at the start or end, not `History`, and the same name in other
  capitals counts as the same sheet). Only .xlsx files have sheets. `sheet=` reads a sheet, `in_sheet=` saves one; `sheet_name=` (pandas) and `sheetName=` (R openxlsx)
  point to `in_sheet=`. Without `in_sheet=`, saving replaces the whole file, as before.
- `sdata.table("results.xlsx", sheet="all")`: when the sheets do not have the same columns, the message still lists
  the differing columns and now gives a line to copy for each sheet, such as
  `patients = sdata.table("study.xlsx", sheet="patients")`.

### New: three numbers given back instead of only printed

- `table.add_correspondence_axes(..., show="numbers")` also gives each axis's eigenvalue (`CA1 eigenvalue`) and the
  `total inertia`, as R vegan gives them (`summary(eigenvals())`, `tot.chi`). On vegan's varespec: 0.5249 and
  0.3568 of 2.083, as Oksanen's vegan tutorial prints. For text columns (MCA) the table gains the total adjusted
  inertia (ca::mjca `inertia.t`).
- `table.find_correlation_between("a", "b", allowing_for="c", show="result table")`: the partial correlation as a
  one-row table: r, its statistic (t, or z for Kendall), the p-value and the rows, from R `ppcor::pcor.test()`.
  `show="result table"` no longer refuses `allowing_for=`.
- `chart.trade_off_curve(...)`: `chart.get_numbers_drawn()` now gives the best cut-off (Youden's index, R
  `pROC::coords(roc, "best")`) in the `value` column of the marked dot, whose `y` is the sensitivity there.

### Changed: `sdata.get_example(name)` gives back a simplydata table (check your 0.2.x code)

- `sdata.get_example("marks")` now gives back a simplydata table, as `get_example(name, from_r_package=)` already
  did, so every table word works on it at once: `sdata.get_example("marks").count_rows()`. Up to simplydata 0.2.x it
  gave back a pandas DataFrame. `sdata.table(sdata.get_example("marks"))` and `sdata.chart(sdata.get_example("marks"))`
  still work as before. Code that used pandas on it, such as `sdata.get_example("marks")["marks"]` or
  `.groupby(...)`, needs simplydata words now (`table.get_column("marks")`, `table.find_average_of(...)`), or, for
  another package, `table.as_pandas()`.
- The "same underneath" boxes of the manual read the practice table from its file with the package itself
  (`pd.read_csv("marks.csv")`); `sdata.get_example("marks").save("marks.csv")` writes that file.

### Fixed: eleven differences found while writing the Underneath entries and by the reference notebooks

- `table.join_with` on a Polars table gave the rows in no fixed order (Polars joins without `maintain_order`). The
  rows now come in the order pandas `merge()` gives on a pandas table: this table's rows in order, each followed by
  its matches in the other table's order; with `keep="all rows from both"` sorted by `using=`. "matching rows" on
  c, a, b, a, z came back b, a, a, a, a, c; now c, a, a, b, a, a, as on pandas.
- `describe_columns` wrote 62.001 as "62.0" (it looked for a whole number before rounding to 2 places); now "62".
- `sdata.compare_rates` and `sdata.compare_risks` said they compared against "the first in sorted order, as R", but
  used the first group of `names=`. They keep that order, which is what R does with counts given as lists
  (`poisson.test()`, `prop.test()` take them in the order given), and now say so: "the first given". The table
  words still sort the groups, as R sorts factor levels.
- `dist.find_middle_range` lost digits near 100 %: the top end was worked out as the value with 1 - tail below it.
  It is now SciPy's `isf(tail)` (R `lower.tail = FALSE`). Normal, 99.99999999 %: 6.4669510747 before, 6.4669511822
  now (= SciPy and R).
- `nums.remove_each_frequency_that(is_equal_to=..., and_multiples=True)` also removed the average (SciPy `iircomb`
  puts a notch at frequency 0 too). It is now one SciPy `iirnotch` at the frequency and at each multiple below half
  the readings per unit of time; the average stays. A signal around 5 came back around 0.012 before, 5.0001 now.
  `sdata.frequency_filter(remove_at=..., and_multiples=True)` changed the same way.
- `chart.spectrum` labelled the 3 biggest values, which can sit on one broad peak, while the sentence of
  `find_spectrum_of` named the strongest peaks. The chart now labels the same peaks as the sentence.
- `chart.show()` left one pyplot figure open after each call. It is now closed once `show()` has finished with it
  (in notebooks with a live window, such as `%matplotlib widget`, the window stays open).
- `round_numbers_in` on a Polars table rounded halves away from zero on Polars before 1.29 (2.5 to 3, 0.125 to 0.13),
  but to the even neighbour (2.5 to 2) on pandas and newer Polars. simplydata[fast] now needs `polars>=1.29`, and an
  older Polars gets a message instead of other numbers.
- `sdata.find_inverse_fourier_transform` trusted the number of readings it stored even after rows of the table were
  removed or reordered, and SciPy quietly padded or cut them. It now refuses with a message; setting the real and
  imaginary parts of some frequencies to 0 still works.
- `compare_each_pair_of(test_method="dunn")`: R FSA's own Holm adjustment leaves out Holm's running maximum, so on
  InsectSprays B - F got 0.926028 where R `p.adjust()` and PMCMRplus give 1 (A25). The adjustment now comes from R
  `p.adjust(method = "holm")`.
- `fit_formula(test_method="trust region")` and `"dogbox"` stopped a little short of the minimum after the A21 change,
  so some standard errors lost digits: NIST Thurber (start 2) 5.8 digits, MGH09 b2 and b4 5.8 to 6.0, ENSO b6 5.9
  (A26). SciPy's stopping rules are now 1e-15: Thurber 6.7, MGH09 7.2, ENSO 6.5, and nothing else of the 27 NIST
  problems got worse (Misra1a, Kirby2 and Hahn1 keep their gains).
- `round_numbers_in` with a negative number of places (tens, hundreds) did the rounding itself (divide, round,
  multiply). It is now pandas `round(-1)`; Polars rounds to decimal places only, so on a Polars table the tens come
  from NumPy's round, the one pandas uses: the same numbers on both.
- `find_spectrum_of` and `nums.find_spectrum` no longer give the "share of variance (%)" column or the "holds 68 % of
  the variance" in the sentence: that share was simplydata's own arithmetic. The powers (SciPy) are unchanged; with
  the periodogram, the powers times the frequency step still add up to the variance.
- `dist.find_middle_range(99.99999999)` printed "The middle 100 %"; it now prints the percent as given.
- The method line of a notch or peak filter read "as R SciPy signal.iirnotch"; it now says what SciPy runs.
### Fixed: closer agreement with certified values, and data licences

- `explain` takes the standard errors of a least-squares model as R `summary.lm()` does, from the QR factor
  (inv(R) inv(R)', R's chol2inv, done with NumPy and LAPACK), not statsmodels' inv(R'R): on NIST Longley they now agree with the certified values to 12.6 to
  14.2 digits (before: 7.97 to 9.42).
- `fit_curve` (polynomials) is unchanged. On NIST Wampler1, 3, 4 and 5 it agrees with the certified values to about
  7 to 9 digits, depending on the computer's linear-algebra library (NIST asks 9); no existing least-squares routine tried (LAPACK gelsd, gelsy and gelss through SciPy,
  NumPy's QR, NumPy's Polynomial.fit) does better on all of them without losing digits on Filip. The reliability study
  now lists these numbers as explained differences (a precision limit), with the reason, and adds Wampler1 to 5.
- `compare_risks(show="attributable fractions")` no longer calls its intervals "Wald": they are the ones epiR gives
  for one table (the score interval of the risk ratio; the exact intervals of the two risks), and the printout says so.
- The power for two percents (`find_chance_of_finding(percents=)` and the "power with that many" of
  `find_how_many_needed(percents=)`) is now R `power.prop.test()`'s default (strict = FALSE): 0.7401659 on R's help
  example, where it gave 0.7401672.
- `combine_studies` (REML, Paule-Mandel), `fit_dose_response` and `find_return_levels_of(values_above=)` ask metafor,
  drc and extRemes for a tighter stopping rule, so their fits converge (Paule-Mandel tau-squared of the BCG trials:
  0.3180685, where metafor's default stopped at 0.3180937); the methods are the same.
- Every practice table is now made up. `job_search`, `bcg`, `passive_smoking`, `ability_tests`, `sea_levels`,
  `sampled_schools`, `job_training` and `drug_levels` keep the columns and size of the real studies they copied, but
  their values are drawn with a fixed seed by `docs/make_job_search.py` and `docs/make_practice_tables.py`, with
  effects built in that the lessons recover; the lessons' answers are updated. simplydata was tested on the real data,
  which it no longer ships: the tests and the reliability study read them from the installed R packages (metadat,
  lavaan, ismev, survey, MatchIt, mediation), and the Schütz et al. (2014) reference datasets from a local file named
  by `SIMPLYDATA_SCHUTZ2014_FILE` (DATA_LICENSES.md).
- The reliability study no longer stores copies of data from GPL or LGPL R packages; it reads them from the installed
  R packages (`validation/r_data.py`). New `DATA_LICENSES.md` lists every table with its source, citation and licence.
- Reliability study: Monte Carlo checks against another generator now allow 4 Monte Carlo standard errors worked out
  for each check (before, 2 to 6 % of the value), with a same-seed exact check next to them; references read from
  rounded printouts are taken at full precision; the GEV, generalised Pareto, drc and metafor references are run to
  convergence. New NIST cases: Longley and Wampler1 to Wampler5. The report counts "explained differences" (a stated
  precision limit) apart from passes and failures.

### Fixed: one-column CSV files were split at a letter (check your one-column files)

- `sdata.table("file.csv")` on a CSV or text file with **one column** could split it at a letter: simplydata let
  pandas guess the separator, and it could pick a letter of the column name, so a column `species` came back as
  columns such as `sp` and `cies`, and `difference` as `diff`, `r`, `nc` (simplydata 0.2.x). If you read one-column
  files with simplydata 0.2.x without `separator=`, read them again. Now simplydata guesses only a comma, semicolon,
  tab or bar (never a letter, digit or other sign); a file with none of them is read as one column. When it guesses,
  it prints one line: `Read "file.csv" with "," between the columns (guessed). To be sure, give separator=",".`
  `separator=` stays the safe way in (`","`, `";"`, `"tab"`, `"|"`, `"space"`): give it when you know it, especially
  for a file with one column. Values lined up with spaces are no longer guessed: give `separator="space"`.

### Fixed: four numbers that differed from their reference

- `explain(..., table_of_tests="in order")`: the p-values are now taken on the full model's residual degrees of
  freedom, as R `anova()` does (statsmodels `anova_lm(typ=1)` on one fit). On `carData::Moore`,
  `conformity ~ fcategory * partner.status`: partner.status p 0.0027934 before (41 df), 0.0028742 now (39 df, =
  R). The F values and sums of squares were already right; types 2 and 3 are unchanged.
- `fit_formula(..., test_method="trust region")` and `"dogbox"`: central differences with a step relative to each
  value (SciPy `jac="3-point"`, `diff_step`), so a small value such as 1e-7 is no longer stepped by 1.5e-8. NIST
  Misra1a standard errors agree to 9.9 digits (4.6 before), Kirby2 to 7.8 (3.1), Hahn1 to 8.5 (0.4). The default
  (Levenberg-Marquardt) is unchanged.
- `compare_forecasts_for` and `forecast(check_on_last=)`: MASE is now scaled by the in-sample error of the same
  season last time, as the printout says: the held-back readings go to R `forecast::accuracy()` as a seasonal `ts`.
  co2, exponential smoothing, last 12: 0.278 before, 0.234 now (= R). With `repeats_every=` the MASE numbers
  change; MAE, RMSE and MAPE do not.
- Savitzky-Golay smoothing (`add_smoothed_column`, `nums.smooth`) refused `of_degree=`, the option its help names, so
  the degree could not be set. `of_degree=` works now; `degree=` is an old name with a note.

### New: six words and options, and four more options

- `chart.get_numbers_drawn()`: a table of the numbers a chart drew (each line, group of dots, set of bars, band,
  stems, error bars, heat map cells, pie slices), read back from matplotlib, for every chart word, page and
  `sdata.draw_all_pairs`.
- `table.show_rows_that_pull_model(...)` now also gives back a table of the rows (or groups) it found.
- `table.check_model_of(..., show="numbers")`: the numbers it prints, as a table (with `test_method="bayesian"`,
  R-hat, effective draws and the predictive check).
- `table.repeat_each_row_by("count")`: one row per thing counted.
- `sdata.get_example("lung", from_r_package="survival")`: a dataset that comes with an installed R package, as a
  table (needs simplydata[r]; nothing is downloaded or installed).
- `table.find_correlation_between("a", "b", show="result table")`: r, its interval, the p-value and the rows as a
  one-row table.
- `table.find_survival_over_time(..., show="median")`: the median time of each group with its 95 % CI, as a table
  (the numbers it prints, as R `print(survfit(...))`).
- `table.fit_formula(...)` gives back a `note` column: "converged" or "did not converge", followed by the warnings
  the fit printed.
- `table.add_nmds(..., show="numbers")`: each row's NMDS coordinates and the stress (vegan::metaMDS) as a table,
  without adding columns.
- `table.add_correspondence_axes(..., show="numbers")`: each row's coordinates and the share of the inertia of each
  axis (vegan::cca, ca::mjca) as a table, without adding columns.

### Fixed: ten differences the reference tests found (A8 to A17)

The reference tests (simplydata_tests, notebooks 18 to 24) ran the words on the examples of their parent packages'
manuals and on real data. These differences are now fixed, or explained where simplydata's answer was right:

- `compare_each_pair_of(test_method="dunn")` with more than three groups put p-values on the wrong pairs (A12). FSA
  lists its pairs in another order than simplydata assumed; each result is now matched to its pair by name. On
  InsectSprays (six sprays) C - B now gets its own p = 5.1e-06, not D - C's 0.586. If you used Dunn's test with four
  or more groups, run it again.
- `compare_counts_of(test_method="barnard")` and `"boschloo"` took the outcome, not the `for_each_group_in=` groups,
  as the two samples (A10). These tests are not symmetric; R Exact fixes the row totals, so it now gets the groups as
  rows. Fisher's twins: Barnard p = 0.000348 (was 0.000280), as R. `sdata.compare_counts()` was right (the rows are the
  samples) and now says so.
- `compare_counts_of(show="cells")` added 0.5 to every cell of a table with an empty cell before working out the
  residuals and expected counts (statsmodels' default). It no longer does, so the residuals are R
  `chisq.test()$stdres` (Agresti's job satisfaction: 0.2096, was 0.0802) (A11).
- Mann-Whitney U with tied values (`compare_averages_of(based_on="ranks")`, `compare_each_pair_of(based_on="ranks")`)
  used the normal approximation; R 4.6.0 made `wilcox.test()` exact with ties below 50 values. That exact p-value now
  comes from R `wilcox.test()` itself (SciPy has none); without R the normal approximation stays and the printout says
  so (A13). InsectSprays C - A after Holm: 1.6e-05 (was 5.1e-04). The Wilcoxon signed-rank test keeps the rule of R
  before 4.6.
- Krippendorff's alpha (`agreement_between(test_method="krippendorff")`) came from R irr, which weights the pairs within
  a row wrongly when three or more raters have no empty cells. It now comes from R icr, which gives Krippendorff's
  published examples (0.743 nominal, 0.849 interval). irr's `anxiety`: 0.1701 (was 0.1631) (A14).
- The ICC of the average of raters with absolute agreement, ICC(A,k), had irr's interval, which does not follow McGraw
  and Wong (1996). Every ICC now comes from R psych `ICC()`: (-0.1266, 0.7451) for irr's `anxiety` (was (-0.1373,
  0.7463)); every other form's numbers are unchanged (A15).
- Spearman's p-value (`find_correlation_between(test_method="spearman")`) was SciPy's t approximation. For fewer than
  1290 rows without ties it is now R `cor.test()`'s default, algorithm AS 89, run in R (without R the t approximation,
  with a note). R's own example: p = 0.0968 (was 0.088) (A9).
- `chart.draw_smooth_line()` fitted every point (LOWESS with delta = 0). It now uses R `lowess()`'s default delta of
  1 % of the x range, and the curve on mtcars is R's to 1e-10 (it differed by up to 5e-4) (A16).
- `find_percentile_of(interval=)`: the help said the quartiles' intervals are R DescTools' exact intervals. They are
  SciPy's Thompson (1936) interval, which splits the chance of missing evenly between the two ends; DescTools picks
  another pair of order statistics away from the median. Both are exact; the help and the printout now say which is
  used (A8). The median's interval is DescTools' `MedianCI()`, as before.
- The smoothing spline with a number for `smoothness=` differs from R `smooth.spline(lambda = )` by about 1e-5. This is
  not about repeated x values: it happens without them too, and SciPy's curve makes the penalised sum a little smaller
  than R's, so the difference is R's rounding. The help now says so (A17).
- New R package: icr (CRAN), for Krippendorff's alpha.

### Changed: one name for choosing the method

- One name for choosing the method: `test_method=` replaces `test=`, `method=`, `rule=` and `methods=` on 57 words,
  and `bayesian=True` becomes `test_method="bayesian"` on 7 words (`prior_width=` stays, with
  `test_method="bayesian"`). `test_method=` chooses the method (the test, estimator or rule) the word uses; each word
  keeps its own choices and its own default, and every printout names the method it used. `sdata.help("test_method=")`
  lists the words. The old names still work and print a one-line note; giving an old name and `test_method=`
  together is refused (`bayesian=False` is simply left out, with the note).
- The values follow one rule: lower case, words separated by spaces, two person names joined by a hyphen.
  `combine_studies` values are now lower case (`"reml"`, `"dersimonian-laird"`, `"paule-mandel"`,
  `"mantel-haenszel"`, `"peto"`; the old spellings are accepted); `find_percentile_of` names its rules with spaces
  (`"median unbiased"`; NumPy's `"median_unbiased"` and R's numbers 1 to 9 are accepted);
  `find_hidden_factors_behind` calls `"ml"` `"maximum likelihood"` (`"ml"` is accepted).
- `compare_each_pair_of(test_method="fisher")` no longer means Fisher's LSD: `"fisher"` is Fisher's exact test, with
  `based_on="percents"`. For Fisher's LSD write `"lsd"` (or `"fisher's lsd"`); the old use gets a message that says so.
- Two options renamed so that they do not look like `test_method=`: the planning words' `test=` (the word whose study
  is planned) is now `for_test=` on `find_how_many_needed` and `find_chance_of_finding`, and `explain`'s
  `test_type=` (the ANOVA table) is now `table_of_tests=`. The old names still work, with a note.
- The second method choices that go together with the main one keep their names: `p_value_by=`, `interval_by=`,
  `linkage=`, `window_shape=`, `search=`, `link=`, `penalty=`, `rotation=`, `zeros_replaced_by=`, `weight_kind=`,
  `empty_cells=` and `band=`.

### New: Bayesian answers (S3d-3)

- `bayesian=True` on `compare_averages_of` (two groups), `compare_before_and_after`, `compare_average_to`,
  `find_correlation_between` (two columns) and `compare_counts_of`: a Bayes factor, said as "the data are 17.3 times
  as likely if the values changed as if they did not", and a 95 % credible interval with its meaning, instead of a
  p-value (R BayesFactor: `ttestBF`, `correlationBF`, `contingencyTableBF(sampleType = "indepMulti", fixedMargin =
  "rows")`, then `posterior()` with 10,000 draws after `set.seed(with_seed)`). `prior_width="medium"` (the default),
  `"wide"`, `"ultrawide"` or a number sets the width of the prior, which is always printed. No p-value and no verdict
  words. The one-column test works on the values minus the number, because BayesFactor's `posterior()` leaves `mu =`
  out (its Bayes factor is the same).
- `explain(..., bayesian=True)`: a Bayesian model from R rstanarm (`stan_glm`, or `stan_glmer` with `grouped_by=`;
  outcome `"numbers"`, `"yes or no"` or `"counts"`), 4 chains of 2000 iterations with `seed = with_seed`. It prints
  the prior (rstanarm's `prior_summary()`), each effect as the posterior median with its 95 % credible interval (odds
  or rate ratios for yes/no and counts), and rank-normalised R-hat and bulk and tail effective draws from the
  posterior package. When R-hat is above 1.01, there are fewer than 400 effective draws or any divergent transition,
  a warning with what to do comes before any estimate. The result table has the columns "R-hat", "effective draws
  (middle)" and "effective draws (tails)".
- `check_model_of(..., bayesian=True)`: the posterior predictive check, the data against 50 sets made up by the
  fitted model (densities for numbers, bars for yes/no and counts, as bayesplot's `pp_check`); `show="prior check"`
  draws the sets made up from the prior alone (`prior_PD = TRUE`).
- rstanarm is a large optional R package (about 400 MB with Stan); its models are compiled when it is installed, so
  nothing is compiled or written while simplydata runs, and simplydata runs the chains one after another
  (`cores = 1`: no worker processes, no sockets).
- Lesson 36 "Bayesian answers: how likely, given the data and the prior"; "more" lines in the lessons on tests and
  on working with a model; other names (`ttestBF`, `correlationBF`, `contingencyTableBF`, `stan_glm`, `stan_glmer`,
  `brm`, `brms`, `pymc`, `bambi`, `pp_check`, `rhat`, `ess`, ...); `rscale=` and `prior_scale=` point to
  `prior_width=`; 8 same-underneath entries, 8 "how simplydata chooses" entries (9 new references, each checked in
  Crossref) and 7 reliability cases on Student's sleep data, mtcars and sleepstudy, with the Bayes factors also
  checked against SciPy versions of the published formulas (Rouder et al. 2009; Gunel and Dickey 1974).

### New: epidemiology and cause and effect (S3d-2)

- `table.compare_balanced_groups_of("re78", for_each_group_in="treat", allowing_for=["age", "educ", "race", ...])`:
  makes two groups alike in other columns, then compares them. The propensity score (R `glm`), the overlap of the
  scores, the balance table (standardised differences before and after, R `cobalt::bal.tab`, the guide 0.1, never
  p-values), the effect with its interval, and the assumptions it rests on, printed every time.
  `method="weighting"` (the default; R `WeightIt::weightit` and `lm_weightit`, standard errors that allow for the
  estimated weights) or `method="matching"` (R `MatchIt::matchit`, 1:1 nearest neighbour, standard errors clustered
  on the pairs); `match_within=0.2` a caliper in standard deviations of the logit of the score; `effect_for=
  "everyone"` (ATE, the default for weighting) or a group's name (ATT, needed for matching); `show="balance"` or
  `show="propensity scores"`. Checked on lalonde: weighting 224.7 (SE 876), matching 894 (SE 705), as WeightIt and
  MatchIt.
- `explain("depress2", using="treat", through="job_seek", allowing_for=[...])`: causal mediation (statsmodels
  `Mediation`, Imai, Keele and Tingley's quasi-Bayesian algorithm, 1000 simulations, as R `mediation::mediate`): the
  indirect effect, the direct and total effects and the share that goes through, with the assumptions printed.
  `against=` names the starting value of the exposure; a yes or no outcome or mediator gets logistic models.
- `compare_risks(..., show="attributable fractions")`: the attributable fraction among the exposed and in the whole
  population (R `epiR::epi.2by2`), labelled crude; for an exposure that goes with fewer events, the preventable
  fraction among the exposed.
- `rate_of(..., allowing_for="age_band", standard_population="whole table")` (or a table of population sizes):
  directly standardised rates with Fay and Feuer's interval (R `epiR::epi.directadj`, the same numbers as
  `epitools::ageadjust.direct`). `compare_rates(..., allowing_for="age_band", standard_rates=national)`: observed /
  expected (SMR) with its exact Poisson interval (R `epiR::epi.indirectadj`; p-value from R `poisson.test`).
- `compare_averages_of("auc", for_each_group_in="formulation", matched_by="subject", period="period",
  same_within=[0.8, 1.25])`: the 2 x 2 crossover (bioequivalence), the EMA model with all effects fixed on the log
  scale (statsmodels OLS), the ratio of geometric means with its 90 % interval and the within-subject CV; no
  carry-over pre-test. `against=` names the reference formulation. Gives the published answers of the three
  reference datasets of Schütz, Labes and Fuglsang (2014).
- `empty_cells="multiple imputation"` on `explain_survival` (R `coxph` on each filled-in table, pooled by R
  `mice::pool`; the filling uses the event and the Nelson-Aalen hazard, White and Royston 2009) and
  `find_correlation_between` (Fisher's z pooled with Rubin's rules, R `miceadds::micombine.cor`), with `with_seed=`.
  Not added to `compare_averages_of` and `compare_risks`: with two columns, filling one from the other gives on
  average the same answer as leaving the rows out, so `explain()` with other columns is the way.
- New practice tables: `job_training` (lalonde, real), `job_search` (JOBS II, real), `drug_levels` (a real crossover,
  Schütz et al. reference dataset A) and `deaths_by_age` (made up).
- New lesson 35, "Cause and effect from observational data" (a "more" lesson); a "more" line in the risks lesson.
- Other names (`propensity`, `matchit`, `weightit`, `ipw`, `mediation`, `smr`, `ageadjust`, `bioequivalence`,
  `attributable_fraction` ...) point to the new words and options.
- Same-underneath entries, "how simplydata chooses" entries and reliability cases for each: lalonde, JOBS II, dry cat
  food and FLUTD (Willeberg 1977), Down syndrome by birth order (Selvin 2004; epitools as a second package), the
  bioequivalence reference datasets (published ratios and intervals), airquality and lung (against R mice).
- CI installs WeightIt, MatchIt, cobalt, miceadds and epitools from CRAN.
### New: planning an experiment and survey answers (S3d-1)

- `sdata.make_design_table({"temperature": [10, 20], "salinity": [30, 35]}, repeats=3, with_seed=1)`: the layout of
  an experiment, every combination of the factors in random order, with the plot to work in and the standard order
  (R `expand.grid()` order). `of_kind="randomised blocks"` (every combination once in each block), `"latin square"`
  (one factor, each level once in every row and column) and `"split plot"` with `whole_plots=` (the factor on whole
  plots). R agricolae, with R's own random number generator (`kinds = "Mersenne-Twister"`) instead of agricolae's
  "Super-Duper", so that `with_seed=` gives the layout an R user gets.
- `sdata.make_random_assignments(how_many=60, groups=["A", "B"], in_blocks_of=[4, 6], for_each_of=["Bergen",
  "Oslo"], with_seed=1)`: a randomisation list in permuted blocks of random sizes, one list for each centre
  (R blockrand, CRAN only). Real block sizes (blockrand counts in multiples of the number of groups); sizes that are
  not a multiple of the number of groups are refused; `groups=3` gives A, B and C. The printout says the last block
  is completed and that the list must be kept from the people who recruit (allocation concealment).
- `keep_random_rows(5, for_each_group_in="site", with_seed=1)`: a stratified random sample (pandas
  `groupby().sample()`), rows kept in table order; a group with too few rows is kept whole, with a note.
  `percent=10` keeps that share of each group (or of the table), at least one row per group.
- `count_empty_cells_in(show="patterns")`: one row for each pattern of empty cells, how many rows have it and how
  many cells it leaves empty (as R `mice::md.pattern()`).
- `count_each(columns=["teaching", "pace"], in_order=["strongly disagree", ..., "strongly agree"])`: answers on a
  scale (Likert items), one row per question with the count and percent of each answer, the percent in the top two
  and the median answer; no averages. `chart.draw_answer_bars(columns=, in_order=)` draws them as diverging bars
  centred on the middle answer (Heiberger and Robbins 2014).
- `table.use_survey_design(weights="weight", strata="school_type", population_sizes="schools_of_type")`: a setting
  that makes `find_average_of`, `find_total_of`, `find_median_of`, `find_percentile_of`, `find_percent_of_rows_where`,
  `count_rows`, `explain`, `compare_averages_of` (two groups) and `compare_counts_of` give answers for the population,
  from R survey (`svymean`, `svytotal`, `svyquantile`, `svyciprop`, `svyby`, `svyglm`, `svyttest`, `svychisq`), with
  intervals on the design's degrees of freedom and `clusters=` for cluster samples. Every printout starts "As a
  survey (...)"; other statistics words refuse while the design is on, and so does a survey word after rows were
  removed (analyse a part with `for_each_group_in=`). `use_survey_design()` turns it off; the table's printout shows
  the setting.
- New practice tables: `sampled_schools` (real: the stratified api sample of the R survey package, Lumley 2010) and
  `course_feedback` (made up: 120 students rate a course on five statements).
- Lesson 34 "Planning an experiment and a survey"; other names (`blockrand`, `expand.grid`, `svydesign`, `svymean`,
  `md.pattern`, `likert` ...) point to the new words; `sdata.help("strata")` now names all three places.
- Same-underneath entries, "how simplydata chooses" entries and reliability cases for each: the api samples (the
  stratified mean 662.29 and the cluster mean 644.17 of Lumley 2010), nhanes (van Buuren and Groothuis-Oudshoorn
  2011), the professional challenges survey (Heiberger and Robbins 2014), and the published properties of permuted
  blocks and Yates' standard order. New R packages: agricolae, blockrand and survey.

### New: small additions to known words (S3c-4)

- `find_percentile_of("price", 90, weights="count")` and `find_median_of("price", weights="count")`: weighted
  percentiles. `weight_kind="frequency"` (the default) repeats each row as often as its whole-number weight and keeps
  `method=`, so weights of 1 change nothing (as R `quantile(rep(x, w))` and `Hmisc::wtd.quantile`);
  `weight_kind="analytic"` is NumPy's weighted inverted CDF (as R `survey::svyquantile(qrule = "math")`). Weights that
  are not whole numbers are refused as frequency weights, with the analytic line to copy.
- `find_correlation_between("hours", "marks", "height", show="covariance")`: the covariance table (pandas
  `DataFrame.cov()`, n - 1, each pair on its own complete rows, as R `cov(use = "pairwise.complete.obs")`), also for
  two columns; the printout says covariances are in the units of the columns multiplied.
- `forecast(..., method="arima", order="automatic")` (also on `compare_forecasts_for` and `chart.forecast`): R
  `forecast::auto.arima` chooses the order and the seasonal order by AICc, trying every order (`stepwise = FALSE,
  approximation = FALSE`) for series of up to 1,000 readings. The printout names the orders chosen and says the
  intervals are a little too narrow because the order was chosen from the data; `seasonal_order=` with
  `order="automatic"` is refused.
- `add_adjusted_p_value_column(method="storey")` (`"q-values"` accepted): Storey's q-values, with the share of true
  nulls (pi0) estimated from the p-values by R `qvalue::qvalue()` (Bioconductor); `method="local fdr"`: each test's
  local false discovery rate, in a column called "local false discovery rate". A note below 100 p-values; a refusal
  that names Benjamini-Hochberg when qvalue cannot estimate pi0. The install message names Bioconductor for qvalue.
- `compare_each_pair_of(..., matched_by="player", test="nemenyi")` and `test="conover"`: Nemenyi's test (no further
  adjustment: its studentized range allows for all pairs) and Conover's test with Holm after Friedman's test, R
  PMCMRplus; the printout notes that mean-rank tests depend on the other groups (Benavoli et al. 2016). Wilcoxon-Holm
  stays the default.
- `compare_each_pair_of("infected", for_each_group_in="age_group", based_on="percents", value="yes")`: the percent of
  each pair of groups, by the 2 x 2 chi-square test with Yates' correction that `compare_counts_of` uses (or
  `test="fisher"`), Holm's adjustment and Newcombe's interval of the difference; the same as R
  `pairwise.prop.test()`.
- New practice table `many_tests` (made up): 2000 genes with their p-values, for q-values.
- "More" lines in lessons 12, 14 and 24; other names (`auto_arima`, `qvalue`, `nemenyi`,
  `pairwise_prop_test`, `weighted_quantile`, `cov` ...) point to the new options.
- Same-underneath entries, "how simplydata chooses" entries and reliability cases for each: Quetelet's chest sizes,
  mtcars, the air passengers (the airline model of Box and Jenkins), Hedenfalk's genes (pi0 0.67, Storey and
  Tibshirani 2003), the rounding-first-base times (Hollander and Wolfe 1973) and Fleiss's smokers.
- CI installs qvalue from Bioconductor (BiocManager, `update = FALSE`).

### New: directions, places and extremes (S3c-3)

- `table.find_average_direction_of("current_direction", full_turn=360)`: the average direction of directions,
  angles or times of day, the resultant length ("close together" or not) and the circular standard deviation
  (SciPy circmean, circstd, circvar, directional_stats). `full_turn=` is required (360, 24, 12, 365 or "radians"),
  because radians read as degrees give a wrong answer without a word.
- `compare_shape_to(..., shape="even around the circle", full_turn=360)` (or `test="rayleigh"`): the Rayleigh test,
  R `circular::rayleigh.test` with the units always given. With `full_turn=`, `shape="uniform"` means the circle too;
  without it, a column named like a direction gets a note.
- `find_autocorrelation_of("zinc", x="east", y="north")`: Moran's I for nearby places, R spdep (1 / distance weights
  between all pairs, row-standardised; `nearest=8` for the 8 nearest; `on_globe=True` for longitude and latitude;
  999 permutations after `with_seed=`). The weights are printed; two rows at one place are refused with the line that
  averages them; longitude and latitude without `on_globe=True` get a note. Mixing it with `sorted_by=` or
  `rows_back=` is refused, with both calls shown.
- `table.find_variogram_of("zinc", x="east", y="north")` and `chart.draw_variogram(...)`: the variogram with a
  spherical, exponential, Gaussian or Matern curve (`of_kind=`), R gstat with its own bins and start values; the
  range said in words for each curve.
- `table.find_return_levels_of("sea_level", once_in=[10, 50, 100], sorted_by="year")`: return levels from yearly
  maxima (GEV), or from every value above a threshold with `values_above=30` and dates in `sorted_by=` (generalised
  Pareto), R extRemes with profile-likelihood intervals; the shape in the extRemes and Coles sign (xi); daily readings
  are refused for block maxima; the extremal index, with a note below 0.7 (no silent declustering).
- `chart.draw_threshold_check(x="rain", between=[10, 30])`: the mean excess and the shape against the threshold
  (R extRemes mrlplot and threshrange.plot), to choose `values_above=`.
- `fit_distribution_to(..., distribution="gev")` and `"generalised pareto"` (`"generalized pareto"`, `"gpd"`): two
  new families, fitted with SciPy and kept in the xi sign (SciPy's genextreme uses c = -xi); d/p/q calls name
  `extRemes::devd` and friends.
- `chart.draw_polar(..., full_turn=360)`: the angles' full turn, and a compass layout (0 at the top, clockwise) with
  `full_turn=` or when the angle column is named like a direction; `degrees=` still works for this release.
- `find_average_of` notes when a column looks like directions, and points to `find_average_direction_of`.
- Practice tables `stations` and `rain` (made up) and `sea_levels` (real: Port Pirie, Coles 2001); lesson 33, "A coastal
  station: currents, neighbours and storms"; same-underneath entries and reliability cases on the turtles and
  intensive-care arrivals (circular), meuse (sp), and Coles's Port Pirie and daily rain (ismev).
- New R packages at run time: circular, spdep with sf, gstat and extRemes; ismev, sp and ape for the checks only.
  Moran's I uses R spdep rather than Python esda/libpysal, which would add about 110 MB of new Python dependencies
  (geopandas, pyproj, shapely, scikit-learn, requests).

### New: how simplydata chooses methods, every default with its published basis

- `docs/how_simplydata_chooses.md` answers a reviewer's question: "simplydata picks the method for the user; how
  does it know which is correct?". It states the five principles simplydata follows (published guidelines first,
  then method comparisons and the method that needs fewer assumptions, then the field's standard software, then
  checks of the data, and openness throughout). For each word and option that chooses a method or setting, it
  gives the default, the alternatives and the option that asks for them, why, the references, and what
  simplydata checks in the data.
- Each default says what kind of basis it has: a published guideline or method comparison, the convention of the
  package named, or simplydata's own starting value (said as such, with the option that changes it).
- Every reference was looked up before it was cited: DOIs in Crossref, the rest at their URL.
- The registry is `src/simplydata/_method_basis.py`, and `docs/make_method_basis.py` writes the document. The
  manual has it as a new last part, "How simplydata chooses methods", and each dictionary entry with a choice
  points to it. A test fails when a "simplydata chooses" line has no basis, when an entry names a word or
  option that no longer exists, or when the document is out of date. No word's behaviour changes.

### Privacy: your data never leaves your computer, checked by tests

- An audit of the whole source found no telemetry, analytics, update checks, crash reports or logging. The only
  network use is `sdata.table("https://...")` with a web address you give; everything else, R included, works
  offline, and files are written only where you ask.
- `r_call()`, simplydata's bridge to R, now refuses R code that names a network, install or file-writing function
  (R does its own networking, out of Python's sight), and R draws into nothing instead of an `Rplots.pdf` file.
- `sdata.table("https://...")` follows a web address on only to another https address (or http from http), never
  from https down to http, to ftp or to a file.
- New `tests/test_privacy.py` scans the source for network code and every R code string for downloads, installs
  and file writing; checks that the list of packages used never holds a value or a column name of your tables;
  and that importing simplydata adds no log file and a script writes only the files it asks for. The whole test
  suite now runs with Python's outgoing network connections and name lookups blocked (`tests/conftest.py`); only
  the tests of reading a web address may reach a local server on 127.0.0.1.
- New README section "Privacy: your data stays on your computer", and `SECURITY.md` with how to report a security
  or privacy problem privately.

### New: `sdata.show_packages_used()`, the packages that did the work and how to cite them

- simplydata now remembers, during a session, every package that did work behind a word that finished without
  an error: Python packages (pandas or Polars, whichever holds the table, narwhals, NumPy, SciPy, statsmodels,
  matplotlib, seaborn ...) and R with each R package it called. Asked for by the owner: "this should happen for
  any package the user uses even for pandas or polars or scipy anything".
- At the end of a script a short list is printed: name, version, language, source (PyPI, conda-forge, CRAN,
  Bioconductor) and a one-line reference. Not in Jupyter or an interactive session. Switch it off with
  `sdata.show_packages_used(at_end=False)` or the environment variable `SIMPLYDATA_NO_CITE_LIST=1`.
- `sdata.show_packages_used()` prints the full references, a sentence for your methods, and the packages you
  loaded yourself (cite them if you used them); `save_as="references.bib"` also writes them as BibTeX.
  simplydata itself comes first, with its Zenodo DOI.
- The references are the packages' own: R's `citation()` and `packageVersion()` for R and its packages, and for
  Python packages the citation each package asks for (a package that asks for none is listed with its name,
  version and home page). No reference is made up, and nothing is computed: results and printouts of the
  other words are unchanged.
- `sdata.help("cite")`, and citation, citations, references, cite_packages, sessionInfo, session_info and bibtex,
  point to the new word.

### Fixed: results from R could change after they were returned

- Numbers coming back from R were NumPy views into R's memory that did not keep the R object alive. When R
  later cleaned up and reused that memory, a result could silently fill with other numbers (seen once on CI,
  where a column turned into one repeated value). Every result from R is now a copy that Python owns. This
  affects every word that runs R; results already printed were right at the time, but numbers kept and used
  later could change.

### explain() grows (S3a-1)

New options of `table.explain`, each checked against the package underneath and R, with a box "The same
underneath" in the manual and a case on real, published data in the reliability study:

- `weights="precision"`: precision weights, as R `lm(weights =)` and `glm(weights =)` (statsmodels WLS and
  `GLM(var_weights=)`); rows with weight 0 are left out first, as R does.
- `outcome="yes or no (overdispersed)"` with `out_of=`: quasi-binomial regression (R `glm(family =
  quasibinomial)`). A yes/no model with `out_of=` now notes when the yes counts vary more than the binomial
  allows and points to it.
- `matched_by="set"` with `outcome="yes or no"`: conditional logistic regression for matched sets
  (statsmodels `ConditionalLogit`, as R `survival::clogit()`).
- `show="risk ratios"`: risk ratios by modified Poisson regression (Zou 2004), or `method="log-binomial"`.
  A yes/no model with odds ratios now notes when yes is common (more than 10 % of the rows), where an odds
  ratio is not a risk ratio. `show="standardised effects"` (also "standardized effects"): each effect per
  standard deviation, refitted on z-scores (R `effectsize::standardize_parameters(method = "refit")`), with
  the warning that these depend on the sample's spread.
- `giving_outliers_less_weight=True`: robust regression by Huber's M-estimation (statsmodels RLM, as R
  `MASS::rlm()`); the printout lists the rows given less weight. Not the same as `robust_errors=True`.
- `with_knots=3` with `curve_for=`: a natural cubic spline (patsy `cr()`, the same curves as R
  `splines::ns()`), with a test of the whole curve; also with `grouped_by=` and `weights=`.
- `interval_by="bootstrap"` (with `resamples=` and `with_seed=`): BCa intervals from SciPy, the rows drawn
  again whole; `interval_by="profile"`: profile-likelihood intervals (R `confint()`, needs R);
  `p_value_by="likelihood ratio"`: a likelihood-ratio test for each column (R `drop1(test = "LRT")`).
- `crossed_with="item"` with `grouped_by=`: two crossed groupings, `(1 | subject) + (1 | item)` (R lme4).
- `outcome="counts with many zeros that vary a lot"` (zero-inflated negative binomial) and `outcome="counts in
  two steps"` (a hurdle model, also "hurdle"; "... that vary a lot" for a negative binomial second step), both
  R pscl; `zero_part_using=` gives the zero part its own columns.
- The fit line of a yes/no model also prints Nagelkerke's and Tjur's pseudo R squared (as R `performance`).
- Lesson 16 has a part on risk ratios; a new lesson 27, "Beyond the average line: outliers", teaches
  `giving_outliers_less_weight=` and how it differs from `robust_errors=`.
- The reliability study adds 16 cases on eight real datasets (Galton's sweet peas, Crowder's Orobanche seeds,
  infert, birthwt, stackloss, mtcars, VerbAgg and the NMES 1988 survey, whose published hurdle and
  zero-inflated estimates (Zeileis, Kleiber & Jackman 2008) it reproduces). The registry of "The same
  underneath" now has entries for options too ("table.explain weights="), each with its own box.

### Lines and curves (S3a-2)

- **New word `table.fit_dose_response(x=, y=)`** and its chart twin **`chart.fit_dose_response()`**: a
  4 parameter log-logistic dose-response curve (R drc) with the ED50 (EC50) and its 95 % interval
  (delta method). `doses_for_effect=[10, 50, 90]` gives more EDs; `of_kind=` "3 parameter
  log-logistic", "5 parameter log-logistic" or "weibull" ("LL.4", "LL.3", "LL.5" accepted);
  `outcome="yes or no", out_of=` gives the LD50 from deaths out of exposed (a 2 parameter
  log-logistic curve from 0 to 100 %); `for_each_group_in=` compares the ED50s of groups (relative
  potency, R drc::EDcomp()). Needs R with drc.
- **New word `table.find_best_power_of(column)`**: the Box-Cox power (SciPy, with its 95 % interval) or
  `method="yeo-johnson"`; with `using=` the power for a model's leftovers (R car::powerTransform()),
  with likelihood-ratio tests of log and no change. Box-Cox with zeros points to Yeo-Johnson.
- `fit_line(method=)`: "theil-sen" and "siegel" (SciPy), "standardised major axis" and "major axis"
  (R smatr), "deming" with `y_error_over_x_error=` and "passing-bablok" (R mcr). Each printout says
  which question the line answers. `y_error_over_x_error=` is y over x; R mcr's `error.ratio` is x
  over y, so simplydata passes 1 / value (tested against R deming::deming as well).
- `fit_line(with_bends=1)`: a line that bends where the data say (R segmented), with each bend's
  interval and Davies' test of "no bend at all". `fit_line(changes_at=37)` and
  `explain(..., changes_at={"month": 37})`: a jump and a change of slope at a point you know
  (interrupted time series), with the lag-1 autocorrelation of the leftovers.
- `fit_curve(of_kind=)`: "logistic growth", "4 parameter logistic", "michaelis-menten", "rise to a
  limit", "rise or fall to a limit", "gompertz growth", "weibull growth" and "two exponentials" (R's
  self-starting models; start values from R's getInitial() when R is there, else a search of the
  whole range). "logistic" and "gompertz" are accepted for the growth curves.
- `explain(..., for_percentile=90)`: percentile (quantile) lines by R quantreg, with standard errors
  by "nid" for every number of rows (R's default below 1001 rows, "rank", gives intervals only).
- `method="loess"` in `add_smoothed_column` (with `interval=95` for its confidence band),
  `draw_smooth_line` (with `with_confidence_band=True`) and `nums.smooth`: R stats::loess() itself.
  **Changed:** "loess" used to be another spelling of "lowess"; it is now its own method (local curves
  of degree 2, no robustness steps), and the printout names which one ran.
- Lesson 19 has a part on growth curves and an optional "if you have R" part on dose-response
  curves, with two tasks. New practice tables `toxicity` and `culture` (made up).
- The reliability study adds NIST Rat42, Misra1a and BoxBOD (certified nonlinear fits), Bliss's
  beetles (1935), Box and Cox's poisons (1964), Bates and Watts's Puromycin, ryegrass (Ritz et al.
  2015), the stagnant band, leaflife, creatinine, the British seat-belt law and Engel's food data.
  Each new option has its own "same underneath" box (keyed by word and option, as for explain()).
- New R packages for the R extra: drc, segmented, smatr, mcr and quantreg (deming for the study).

### Checking and comparing models (S3a-3)

- New: `table.find_columns_that_predict` chooses the columns that predict a column with the lasso or the elastic net, with the penalty checked on left-out rows (R glmnet, the "one standard error" penalty). It prints no p-values and says why.
- New: `table.find_group_levels_of` shows each group's own starting level (and own slope) of a mixed model with a 95 % interval (R lme4 `ranef(condVar = TRUE)`), with the note, printed and in a "note" column, that the levels are not data for later tests.
- New: `chart.draw_interaction_lines` draws one line per group through the averages, with 95 % t intervals (an interaction plot).
- `explain(spread_changes_with=, neighbours_alike_in_order_of=)`: generalised least squares, a spread that changes by group or with a number column, and neighbouring rows that are alike (AR(1), or continuous-time AR(1) for uneven gaps), R nlme `gls()`. `neighbors_alike_in_order_of=` works too.
- `compare_models(using=[[...], [...], ...])` compares several models by AICc (or AIC with 40 or more rows per value estimated) with Akaike weights; `check_on_left_out_rows=True` checks each model on rows it did not see (10 parts, R boot `cv.glm`). A flat `using=` without `against=` now shows the list-of-lists form in its message.
- `check_model_of` prints the Breusch-Pagan and White tests of equal spread as notes under the scale-location picture, and for a yes/no model adds a calibration picture with the Hosmer-Lemeshow test (R performance) and the Brier score.
- `find_model_averages_of(comparing=)`: each with the first, each with the next, each with the average of the ones before (Helmert), each with the average, trend, or your own weights, with emmeans' adjustment printed; `in_order=` orders the groups. `within_each_group_in=` gives simple effects after the interaction test; `over_range_of=` gives the model average across a number column, ready to draw.
- `compare_averages_of(grouped_by=)`: a nested ANOVA (R `aov(y ~ group + Error(unit))`); `compare_averages_of([...], for_each_group_in=)`: a MANOVA with Pillai's trace (statsmodels).
- Lesson 21 gains a three-model comparison line, an `over_range_of=` line and a note; new lesson 28 "When one effect depends on another" (picture first, then simple effects and contrasts).
- Reliability study: 15 new cases on real data (swiss, iris, warpbreaks, Lake Huron, the rat liver glycogen of Sokal & Rohlf, and Dialyzer, sleepstudy and birthwt read from R packages); same-underneath entries for the three new words and nine new options.

### Planning a study (S3b-2)

- `find_how_many_needed` and `find_chance_of_finding` plan survival studies: `test="compare_survival"` with a hazard ratio as `effect_size=` gives the events first (Schoenfeld, R gsDesign) and, with `percents=[30, 40]`, the people (R powerSurvEpi); `method="freedman"` uses Freedman's formula.
- Regression: `test="explain", using=[...]` with Cohen's f² (statsmodels FTestPowerF2, as R pwr.f2.test and, for a whole model, G*Power); `test="compare_models", using=, against=` for the columns in one model and not the other (as R pwr.f2.test). Logistic regression with `outcome="yes or no"`, one bell-shaped column, `percents=[20]` and an odds ratio per standard deviation (R pwrss, Demidenko with variance correction: G*Power's 337 in its manual's example).
- Clusters: `in_clusters_of=20, alike_within_clusters=0.05` multiply by the design effect 1 + (m - 1) x ICC, said with its numbers, with whole clusters and a note below 10 clusters per group. This one line of arithmetic is simplydata's own and waits for the owner's approval (the alternative is R epiR at run time).
- `based_on="ranks"` is no longer refused: Mann-Whitney and Wilcoxon power by simulation with the very test simplydata runs (SciPy stats.power, 10000 tries, with_seed=1), the Monte Carlo error printed as a 95 % interval. `drawing_from=[dist_a, dist_b]` simulates from your own distributions (compare_averages, compare_before_after, compare_spreads), with a list of `values_per_group=` for a power curve; `by_running=one_study` runs your own simulation for any test and refuses a function that ignores its seed.
- `interval_width=10, percents=[30]`: the values needed for a percent's interval (R presize::prec_prop, Wilson).
- `effect_size=` names its scale in the first sentence; a hazard ratio or odds ratio of 1, 0 or below is refused, and Cohen's labels are never printed for them. Lesson 18 gains one line (events first); help examples and other names (schoenfeld, design_effect, power_z_logistic, simulate_power ...).
- Reliability study: 17 new cases, with published answers from the G*Power manual, the Stata power manuals, presize's paper and the pwr vignette, checked against R gsDesign, powerSurvEpi, pwrss, pwr, presize and epiR; same-underneath entries for both power words and nine options. New R packages for the R extra: gsDesign, powerSurvEpi and pwrss (CRAN only).

### Survival and person-time (S3b-3)

- New: `table.add_time_and_event_columns` turns dates into a time column and an event column: from `from_date=` to the first of `event_date=`, `to_date=` and `until=`, in days, weeks, months (30.4375 days) or years (365.25 days, as R Epi and Stata), with the person-time printed and prevalent cases left empty. `competing_with=` takes the dates of competing events (in hospital, discharge before an infection); the event column then names the event that came first.
- New: `table.find_risk_over_time` gives the chance of having had an event by each time when another event can come first (`value=`, `competing_with=`; Aalen-Johansen, R survival), prints how every other value was counted and what 1 minus Kaplan-Meier would wrongly give; with one kind of event it is 1 minus Kaplan-Meier (no R). New chart twin `chart.draw_risk_curves`.
- The survival words refuse an event column with three or more kinds of outcome and show the `find_risk_over_time` call; `value=` names the event in a column of two other values.
- `find_survival_over_time`: `at_time_points=` (survival at chosen times; `at_times=` works too), `method="life table"` (actuarial life table, R KMsurv), `average_time_up_to=` (the average time without the event up to a horizon, restricted mean survival time), `allowing_for=` (curves adjusted by direct adjustment, R adjustedCurves) and `followed_from=` (delayed entry). `draw_survival_curves` takes `allowing_for=` and `followed_from=` too.
- `compare_survival`: `allowing_for=` (stratified log-rank), `followed_from=`, `average_time_up_to=` (difference and ratio of restricted mean survival times, R survRM2), and Gray's test with `value=`, `competing_with=` (R cmprsk).
- `explain_survival`: `allowing_for=` (stratified Cox, text columns only), `followed_from=` (start-stop rows; rows that start at an event time are fitted by R coxph, as statsmodels would count them twice), cause-specific hazard ratios with `value=`, `competing_with=`, `method="fine-gray"` (R cmprsk crr), `distribution=` (Weibull, exponential, lognormal, log-logistic time ratios, R survreg), and with R Harrell's C in every Cox printout.
- New practice table "admissions" (made up: hospital admissions with dates of discharge and first ESBL-positive culture); new lesson "More survival: start times, competing events, adjusted curves" and one "more" line in lesson 18.
- Reliability study: 20 new cases on real data (lung, veteran, Stanford heart transplant and mgus2 from R survival; bfeed, Channing House and larynx from R KMsurv; the UDCA trial's dates); same-underneath entries for the three new words and seventeen new options. New R packages for the R extra: cmprsk, adjustedCurves (with riskRegression), KMsurv and survRM2.

### Combining studies (S3b-1)

- New: `table.combine_studies` combines the results of several studies (a meta-analysis) with R metafor. Ways in: counts (`events=`, `out_of=`; risk ratios, odds ratios, risk differences), estimates with their intervals or `standard_errors=` (`estimates=`; ratios combined on the log scale, `estimates_are_ratios=` decides), averages (`averages=`, `standard_deviations=`, `counts=`; Hedges' g, differences or ratios of averages), events and time (rate ratios) and correlations. Random effects with REML and Hartung-Knapp intervals by default (`method=` "DerSimonian-Laird", "Paule-Mandel", "common effect", "Mantel-Haenszel", "Peto"; `interval_by="normal"`). It always prints the prediction interval (from 3 studies) as "the true effect in a new setting", tau (as a factor for ratios) and I-squared in words; from 10 studies, Peters' test (counts) or Egger's test and trim and fill as a what-if, worded as small-study effects. `for_each_group_in=` gives subgroups, each with its own spread, with the test of their difference first; `using=` a meta-regression. p-values are said as "in about X of 100 sets of studies like these".
- New: `chart.draw_funnel_plot` draws each study's effect against its standard error with the combined effect and the pseudo 95 % funnel (`funnel_plot` and `draw_funnel` point to it).
- `forest_plot` draws the result of `combine_studies` with squares sized by `size="weight %"`, diamonds for the combined effects and a line for the prediction interval; other result tables draw as before.
- The word-list group "Combine and reshape" is now "Join and reshape" (join_with, add_rows_from, ...), so "combine" means only combining studies; a new group "Combining studies" holds combine_studies, forest_plot and draw_funnel_plot.
- New practice tables `bcg` (13 BCG vaccine trials, Colditz et al. 1994) and `passive_smoking` (37 studies, Hackshaw et al. 1997): real published data, said in their descriptions.
- New lesson 30 "Combining studies (meta-analysis)": the forest plot first, then how much the studies differ, then subgroups and the funnel plot; the task is a faded call on the estimates route.
- Reliability study: 18 new cases on real data read from R metadat (BCG trials with Viechtbauer's published numbers, passive smoking with Hackshaw's published pooled odds ratio, Normand, Curtis, Hart and McDaniel), checked against R metafor and, for DerSimonian-Laird and Mantel-Haenszel, statsmodels; same-underneath entries for the two new words and seven options.
- New R package for the R extra: metafor (with metadat); meta for the reliability study.

### Communities and resistomes (S3c-1)

- New: `table.add_diversity_columns` adds richness, Shannon (natural log) and Simpson (1 - D) per row, and on request inverse Simpson, Chao1 (bias-corrected, with its standard error) and Hill numbers (R vegan). Each index is also said as a number of equally common kinds. `at_total_count=` adds the expected richness at a chosen total count (rarefaction as the expected value, not a random subsample); rows below that total get empty cells and are named. Chao1 and `at_total_count=` refuse non-whole numbers; richness works on normalised values with a note.
- New: `chart.draw_richness_curves` draws one rarefaction curve per row (R vegan `rarecurve`) with a dotted line at the smallest total.
- New: `table.add_log_ratio_columns` adds clr (default), alr (`against=`) or ilr columns. Zeros are first replaced by estimated small values (R zCompositions `cmultRepl(method = "GBM", z.delete = FALSE)`; `zeros_replaced_by="multiplicative"` accepted), never by deleting columns; non-whole numbers are refused for it, a column with fewer than two values above 0 is refused with the line that merges rare columns, and the zeros are summed up in one line. `zeros_replaced_by="adding 1"` uses a pseudocount (vegan `decostand`) and says the answer depends on it.
- New measures on every distance word (`find_distances_between_rows`, `add_nmds`, `compare_profiles_of`, `add_clusters`, `add_principal_coordinates`, `explain_profiles_of`, `find_correlation_between_profiles`, `draw_cluster_tree`): `"aitchison"` (zeros replaced first, then vegan `vegdist("aitchison")`), `"robust aitchison"` and `"hellinger"`. Bray-Curtis on raw counts whose row totals differ more than two-fold prints a note on sequencing depth; the distance words print which columns they used.
- New: `table.add_principal_coordinates` (PCoA, R `cmdscale`), with `how_many=`: the printout gives the share of the positive eigenvalues, how many eigenvalues are negative, and why vegan and ape report a higher percent.
- New: `table.explain_profiles_of(columns, using=[...])`: distance-based RDA on Bray-Curtis by default (vegan `dbrda`), RDA with `measure="hellinger"` or `"aitchison"`, CCA with `method="canonical correspondence"`, a partial analysis with `allowing_for=`. Adjusted R squared first; each column tested after all the others (`anova(by = "margin")`). Euclidean RDA on raw counts is refused with the Hellinger line. It gives back one row for all the columns together and one per column.
- New: `table.find_correlation_between_profiles(first=, second=)`: Mantel (default) or Procrustes (`method="procrustes"`, vegan `protest`), with Legendre's caveat.
- `compare_profiles_of(method="anosim")` gives ANOSIM with the spread check; `show="contributions"` gives SIMPER (vegan `simper`, no p-values) with Warton's caveat. Permutation p-values at the floor (no shuffle as extreme) are said as "at most about 1 of 1000".
- `add_clusters`: `measure=` for hierarchical clusters, a linkage chosen by the measure (Ward for straight-line distances, average for the others; Ward with Bray-Curtis is refused, `measure=` with k-means is refused), `how_many="automatic"` (largest average silhouette width, 2 to 10 clusters), the average silhouette width with Kaufman and Rousseeuw's guide whenever R is there, and `show="silhouette"`. New: `chart.draw_cluster_tree` draws the tree with the same choices and prints the cophenetic correlation.
- New: `table.add_axes_that_separate_groups` (linear discriminant analysis, R MASS) prints each axis's share, the leave-one-out accuracy next to the chance of always guessing the largest group, and the prior. New: `table.add_correspondence_axes`: CA for counts (vegan `cca`), MCA with Greenacre's adjusted inertia for text columns (R ca `mjca`).
- New practice table `resistome` (made up, labelled): 14 resistance genes in 24 samples from a hospital effluent, a treatment plant, a harbour and a fjord sediment, with temperature, salinity and reads.
- New lessons 31 "Diversity of a community" and 32 "Make-up of communities"; lesson 17 gains a "more" line.
- Reliability study and same-underneath entries for each new word and option (vegan dune, varespec, BCI; MASS crabs; ca wg93).
- New R packages for the R extra: zCompositions, compositions and ca (cluster and MASS come with R).
### Hidden factors (S3c-2)

- New: `table.find_hidden_factors_behind(columns)` finds the hidden factors behind many columns (exploratory factor analysis, R psych). simplydata chooses minres, oblimin (the factors may correlate; through GPArotation) and parallel analysis to choose how many (`how_many="automatic"`, seeded by `with_seed=`); `how_many=3`, `rotation=` "varimax", "promax" or "none", and `method=` "ml" or "principal axis" on request. It prints why it chose that many factors, the loadings (blank below 0.3), each column's shared part (communality), the share of the spread and the factor correlations, with notes on the KMO, few rows per column, few columns per factor, columns that go with no factor or with two, and Heywood cases. It gives back one row per column with its loadings, shared part and own part. The columns are required: every number column would put ids and ages in too.
- New: `table.check_hidden_factors(measured_by={...})` checks a model of hidden factors written down beforehand (confirmatory factor analysis, R lavaan, maximum likelihood). The chi-square test gets the W2 sentence with its caution turned round (a small p-value is expected with many rows even for a useful model); CFI, TLI, RMSEA with its 90 % interval and SRMR are each said in words with the commonly used guides of Hu & Bentler (1999), as guides, not pass marks; then the standardised loadings, the factor correlations and the three largest modification indices above 10, with a warning against changing the model only to fit these data. Rows with empty cells are kept (lavaan's `missing = "ml"`), where lavaan alone would leave them out. `formula=` takes a whole model in lavaan's syntax (`lavaan::sem()`, paths between factors); a fit_formula-style formula is refused with a sentence.
- New practice table `ability_tests`: the nine mental ability tests of 301 pupils (Holzinger & Swineford 1939), real published data, as R lavaan ships them.
- Lesson 21 gains a "more" line on the two words; factor analysis stays in the manual (it is not core for the life-science audience).
- Other names: fa, efa, factanal, factor_analysis, parallel_analysis, scree, oblimin, varimax, promax, kmo point to find_hidden_factors_behind; cfa, lavaan, structural_equation_model, fit_measures, cfi, rmsea, srmr, modindices to check_hidden_factors ("sem" is left out: scipy.stats.sem is the standard error of the mean).
- Reliability study: 7 new cases on the Holzinger and Swineford data read from R lavaan: the published fit of the three-factor model (Rosseel 2012, Journal of Statistical Software 48(2): chi-square 85.306 on 24 degrees of freedom, CFI 0.931, TLI 0.896, RMSEA 0.092 (0.071 to 0.114), SRMR 0.065), a path model and full-information handling of empty cells against R lavaan, and the exploratory routes against R psych, base R factanal (uniquenesses and varimax loadings) and statsmodels Factor; same-underneath entries for the two new words and four options.
- New R packages for the R extra: GPArotation (the rotations of psych, listed already) and lavaan.

## 0.2.0 (2026-11-20)

More statistics (tests and models), signals and time series, the 30-day course, the talking syntax, the same-underneath boxes and the public reliability study. Every printed statistical result is checked against R.

### The same underneath, and a public reliability study

- The manual now shows, after a word's example, a grey box **The same underneath**: the same job
  written in the package simplydata uses (pandas and then Polars for tables, NumPy for numbers,
  seaborn or matplotlib for charts, SciPy or statsmodels for statistics, R where simplydata runs R
  for you). Each setting where simplydata's default differs from the package's own is marked (1),
  (2) ... and explained, such as Welch's t-test where SciPy's `ttest_ind` assumes equal spreads, or 10
  histogram bins where seaborn chooses the number itself. Chart words show one picture: the chart
  simplydata draws, which the code in the box draws too, without simplydata's paper look.
  Beginners can skip the box. This release has it for ten words, one of each kind: `draw_bars`,
  `draw_histogram`, `draw_dots`, `trade_off_curve` (R pROC), `table.keep_rows_where`,
  `table.find_average_of`, `table.compare_averages_of`, `table.fit_line`, `nums.find_median` and
  `dist.find_chance_that_value`; more words follow in the next releases.
- Each box is kept once in `simplydata/_underneath/` and a test runs it next to its word: numbers
  to a stated tolerance, tables on a pandas and on a Polars table, charts by their data (bars, dots,
  lines, labels), never by pixels. If pandas, seaborn or SciPy change, or a word is renamed, a test
  fails before a reader sees wrong code.
- The dictionary has a new line for every word, **Underneath**: the package that does the work,
  read from the tested code for the words that have a box.
- A public reliability study, `validation/`: `python validation/make_report.py` runs words on real,
  published data and compares them with the published answers (NIST Statistical Reference Datasets
  for the straight-line fit and averages, Student's sleep data, Anscombe's quartet), with the package
  underneath and with R, and writes `validation/report.md` with the tolerance of every check and the
  versions it ran with. Made-up data are used only for edge cases and labelled. The README links to it
  under "How we check simplydata".

### Fixed

- The note on bell shape names what it checked once: `table.compare_before_and_after` says "the
  changes don't look bell-shaped" (it said "the changes in the changes"), and `compare_average_to`,
  `fit_line` and `explain` read the same way.
- `table.compare_averages_of(..., matched_by=)` shows the groups by the names in the table ("1, 2"),
  not by the names afex makes for R ("X1, X2"), in its averages and in afex's notes; number names
  are in order of value (1, 2, ..., 10). Groups that are one name for R, such as "a b" and "a.b"
  ("a.b" and "a.b.1"), had their averages printed under each other's names; each now keeps its
  own. The numbers are unchanged.
- `table.compare_averages_of(..., matched_by=)` says "(Greenhouse-Geisser corrected)" only when the
  correction was applied. It claimed one for every term: for two matched groups, for independent
  groups and their interactions with two matched groups, and where afex could not estimate the
  epsilon (for example with fewer people than groups). Each line, and the Method line, now says
  which of these it is.

### Talking syntax: every line reads as an instruction to the program

A line of simplydata now reads like an instruction you say to the program: the object, a verb
saying what it should do, then the details as options. Most words start with a verb (`draw_`,
`write_`, `put_`, `set_`, `use_`, `find_`, `get_`, `take_`, `make_`, `turn_into_`, `show_`) and the
first input is joined by a small word (`_where`, `_in`, `_of`, `_that`). Every old name and old
option keeps working for one release and prints one line, once per session (`Note: "bars" is now
called "draw_bars". ...`); `sdata.help("old_name")` points to the new word, and old names are not
listed in `sdata.show_all_words()`, the dictionary's word list or the lessons. Old names from other tools
point to the new words.

- Charts: `chart.bars` -> `draw_bars`, `chart.lines` -> `draw_lines`, `chart.dots` -> `draw_dots`,
  `chart.area` -> `draw_area`, `chart.histogram` -> `draw_histogram`, `chart.boxes` -> `draw_boxes`,
  `chart.violins` -> `draw_violins`, `chart.heatmap` -> `draw_heatmap`, `chart.pie` -> `draw_pie`,
  `chart.polar` -> `draw_polar`, `chart.contour` -> `draw_contour`, `chart.surface` -> `draw_surface`,
  `chart.dots_3d` -> `draw_dots_3d`, `chart.band` -> `draw_band`, `chart.empty_cells` ->
  `draw_map_of_empty_cells`, `chart.error_bars` -> `draw_error_bars`, `chart.curve` -> `draw_curve`,
  `chart.smooth_line` -> `draw_smooth_line`, `chart.density` -> `draw_density`, `chart.count_bars` ->
  `draw_count_bars`, `chart.all_dots` -> `draw_all_dots`, `chart.side_histograms` ->
  `draw_side_histograms`, `chart.qq_dots` -> `draw_qq_dots`, `chart.cumulative_share` ->
  `draw_cumulative_share`, `chart.title_top` -> `write_title_on_top`, `chart.caption_bottom` ->
  `write_caption_at_bottom`, `chart.note` -> `write_note`, `chart.numbers_on_bars` ->
  `write_numbers_on_bars`, `chart.names_on_dots` -> `write_names_on_dots`, `chart.font_size` ->
  `use_font_size`, `chart.font_name` -> `use_font`, `chart.range_x` -> `set_range_x`, `chart.range_y` ->
  `set_range_y`, `chart.log_scale_x` -> `use_log_scale_x`, `chart.log_scale_y` -> `use_log_scale_y`,
  `chart.ticks_x` -> `put_ticks_x`, `chart.ticks_y` -> `put_ticks_y`, `chart.tick_format_x` ->
  `write_ticks_x_as`, `chart.tick_format_y` -> `write_ticks_y_as`, `chart.second_y` -> `add_second_y`,
  `chart.colour` -> `use_colour`, `chart.colours` -> `use_colours`, `chart.colour_scale` ->
  `use_colour_scale`, `chart.style` -> `use_style`, `chart.size` -> `set_size`, `chart.legend_top` ->
  `put_legend_at_top`, `chart.legend_bottom` -> `put_legend_at_bottom`, `chart.legend_left` ->
  `put_legend_on_left`, `chart.legend_right` -> `put_legend_on_right`, `chart.one_chart_per` ->
  `draw_one_chart_for_each_group_in`, `chart.zoom_box` -> `add_zoom_box`, `chart.survival_curves` ->
  `draw_survival_curves`, `chart.line_at_x` -> `draw_line_at_x`, `chart.line_at_y` -> `draw_line_at_y`,
  `chart.line_with_slope` -> `draw_line_with_slope`.
- Chart spellings: `chart.color` -> `use_color`, `chart.colors` -> `use_colors`, `chart.color_scale` ->
  `use_color_scale`. The American spellings of the new words (`use_color`, `use_colors`,
  `use_color_scale`, `label_color_bar`) stay for good, with no note, as `color=` does for options.
  `chart.scatter`, `chart.bar`, `chart.line`, `chart.box` and `chart.violin` are names from other tools
  now, like `hist` and `boxplot`: they never run, and say "In simplydata this is chart.draw_dots(...)"
  (and so on), for good. The legend words accept the other spelling too (`put_legend_on_top`,
  `put_legend_on_bottom`, `put_legend_at_left`, `put_legend_at_right`). A page of charts has
  `write_title_on_top`, `use_style` and `set_size`.
- Tables: `table.column_names` -> `get_column_names`, `table.column` -> `get_column`, `table.row` ->
  `get_row`, `table.cell_at` -> `get_cell_at`, `table.keep_rows` -> `keep_rows_where`,
  `table.remove_rows` -> `remove_rows_where`, `table.count_empty_cells` -> `count_empty_cells_in`,
  `table.remove_rows_with_empty_cells` -> `remove_rows_with_empty_cells_in`, `table.fill_empty_cells` ->
  `fill_empty_cells_in`, `table.remove_extra_spaces` -> `remove_extra_spaces_in`, `table.replace_values`
  -> `replace_values_in`, `table.add_date_part_column` -> `add_column_with_part_of_date`,
  `table.add_text_part_column` -> `add_column_with_part_of_text`, `table.replace_text` ->
  `replace_text_in`, `table.average_of` -> `find_average_of`, `table.median_of` -> `find_median_of`,
  `table.total_of` -> `find_total_of`, `table.smallest_of` -> `find_smallest_of`, `table.biggest_of` ->
  `find_biggest_of`, `table.standard_deviation_of` -> `find_standard_deviation_of`, `table.summary_of` ->
  `find_summary_of`, `table.percent_of` -> `find_percent_of_rows_where`, `table.count_different_values`
  -> `count_different_values_in`, `table.percentile_of` -> `find_percentile_of`, `table.most_common_of`
  -> `find_most_common_of`, `table.correlation_between` -> `find_correlation_between`,
  `table.interval_of` -> `find_interval_of`, `table.chart` -> `start_chart`, `table.compare_averages` ->
  `compare_averages_of`, `table.compare_each_pair` -> `compare_each_pair_of`,
  `table.compare_before_after` -> `compare_before_and_after`, `table.compare_counts` ->
  `compare_counts_of`, `table.compare_spreads` -> `compare_spreads_of`, `table.compare_shapes` ->
  `compare_shapes_of`, `table.check_random_order` -> `check_if_random_order`, `table.compare_matched` ->
  `compare_matched_columns`, `table.model_averages_of` -> `find_model_averages_of`, `table.check_model`
  -> `check_model_of`, `table.show_rows_that_pull` -> `show_rows_that_pull_model`,
  `table.principal_components_of` -> `find_principal_components_of`, `table.distances_between_rows` ->
  `find_distances_between_rows`, `table.compare_profiles` -> `compare_profiles_of`,
  `table.survival_over_time` -> `find_survival_over_time`, `table.spectrum_of` -> `find_spectrum_of`,
  `table.check_steady` -> `check_steady_over_time`, `table.autocorrelation_of` ->
  `find_autocorrelation_of`, `table.trend_of` -> `find_trend_of`, `table.compare_forecasts` ->
  `compare_forecasts_for`, `table.find_change_points` -> `find_change_points_in`, `table.find_peaks` ->
  `find_each_peak_that`, `table.find_dips` -> `find_each_dip_that`, `table.map_of` -> `make_map_of`,
  `table.fit_distribution` -> `fit_distribution_to`, `table.compare_distributions` ->
  `compare_distributions_for`, `table.make_numbers` -> `turn_into_numbers`, `table.make_text` ->
  `turn_into_text`, `table.make_dates` -> `turn_into_dates`, `table.make_lowercase` ->
  `turn_into_lowercase`, `table.make_uppercase` -> `turn_into_uppercase`, `table.round_to` ->
  `round_numbers_in`, `table.steps` -> `show_steps`.
- Numbers: `nums.number_at` -> `get_number_at`, `nums.power` -> `raise_to_power`, `nums.square_root` ->
  `take_square_root`, `nums.absolute_value` -> `take_absolute_value`, `nums.log` -> `take_log`,
  `nums.exp` -> `take_exp`, `nums.running_total` -> `turn_into_running_total`, `nums.keep_numbers` ->
  `keep_each_number_that`, `nums.remove_numbers` -> `remove_each_number_that`, `nums.replace_numbers` ->
  `replace_each_number_that`, `nums.average` -> `find_average`, `nums.median` -> `find_median`,
  `nums.total` -> `find_total`, `nums.smallest` -> `find_smallest`, `nums.biggest` -> `find_biggest`,
  `nums.standard_deviation` -> `find_standard_deviation`, `nums.percentile` -> `find_percentile`,
  `nums.number_grid` -> `make_number_grid`, `nums.table` -> `turn_into_table`, `nums.chart` ->
  `start_chart`, `nums.spectrum_of` -> `find_spectrum`, `nums.autocorrelation_of` ->
  `find_autocorrelation`, `nums.keep_frequencies` -> `keep_each_frequency_that`,
  `nums.remove_frequencies` -> `remove_each_frequency_that`, `nums.find_peaks` -> `find_each_peak_that`,
  `nums.find_dips` -> `find_each_dip_that`, `nums.fourier_transform` -> `take_fourier_transform`,
  `nums.envelope` -> `find_envelope`, `nums.steps` -> `show_steps`.
- Grids of numbers (with the number words above that they share): `grid.shape` -> `find_shape`,
  `grid.number_at` -> `get_number_at`, `grid.row` -> `get_row`, `grid.column` -> `get_column`,
  `grid.numbers` -> `get_all_numbers`, `grid.replace_numbers` -> `replace_each_number_that`, `grid.steps`
  -> `show_steps`.
- Distributions: `dist.chance` -> `find_chance_that_value`, `dist.density_at` -> `find_density_at`,
  `dist.percentile` -> `find_percentile`, `dist.cut_off` -> `find_cut_off`, `dist.middle_range` ->
  `find_middle_range`, `dist.average` -> `find_average`, `dist.median` -> `find_median`,
  `dist.standard_deviation` -> `find_standard_deviation`, `dist.variance` -> `find_variance`,
  `dist.summary` -> `show_summary`, `dist.random_numbers` -> `make_random_numbers`, `dist.chart` ->
  `draw_chart`, `dist.table` -> `turn_into_table`, `dist.parameters` -> `show_parameters`.
- sdata words: `sdata.example` -> `get_example`, `sdata.pairs` -> `draw_all_pairs`, `sdata.side_by_side`
  -> `put_side_by_side`, `sdata.one_above_other` -> `put_one_above_other`, `sdata.grid` ->
  `put_in_rows_and_columns`, `sdata.random_numbers` -> `make_random_numbers`, `sdata.how_many_needed` ->
  `find_how_many_needed`, `sdata.chance_to_find` -> `find_chance_of_finding`, `sdata.dates` ->
  `make_run_of_dates`, `sdata.inverse_fourier_transform` -> `find_inverse_fourier_transform`,
  `sdata.wave` -> `make_wave`, `sdata.window_shape` -> `make_window_shape`, `sdata.find_smallest` ->
  `find_where_smallest`, `sdata.find_biggest` -> `find_where_biggest`, `sdata.words` -> `show_all_words`,
  `sdata.lesson` -> `show_lesson`, `sdata.today` -> `show_today`, `sdata.day` -> `show_day`,
  `sdata.answers` -> `show_answers`, `sdata.next_day` -> `go_to_next_day`.
- Options: `above=` -> `is_above=`, `below=` -> `is_below=`, `at_least=` -> `is_at_least=`, `at_most=` ->
  `is_at_most=`, `equal_to=` -> `is_equal_to=`, `not_equal_to=` -> `is_not_equal_to=`, `one_of=` ->
  `is_one_of=`, `after=` -> `is_after=`, `before=` -> `is_before=`, `between=` -> `is_between=`,
  `pattern=` -> `matches_pattern=`, `for_each=` -> `for_each_group_in=`, `arrow=` -> `with_arrow=`,
  `at_risk_table=` -> `with_at_risk_table=`, `censor_marks=` -> `with_censor_marks=`, `confidence_band=`
  -> `with_confidence_band=`, `dots=` -> `with_dots=`, `letters=` -> `with_letters=`, `numbers=` ->
  `with_numbers=`, `bins=` -> `with_bins=`, `decimals=` -> `with_decimals=`, `seed=` -> `with_seed=`,
  `degree=` -> `of_degree=`, `kind=` -> `of_kind=`, `label=` -> `labelled=`.
- Where they apply: the `is_` conditions are on `keep_rows_where`, `remove_rows_where`,
  `replace_values_in`, `find_percent_of_rows_where`, the `each_..._that` words of numbers and grids,
  `keep_each_frequency_that`, `remove_each_frequency_that`, `find_each_peak_that`, `find_each_dip_that`,
  `chart.peak_dots` and `dist.find_chance_that_value`. `between=` stays for every span (axes, search
  ranges, random numbers, colour scales); `after=` and `before=` stay on `compare_before_and_after` (two
  columns) and `add_column_with_part_of_text` (the text around a mark); a grid's summaries take
  `in_each="row"` / `"column"` (was `for_each=`) and `agreement_between` takes `checking_for="agreement"` /
  `"consistency"` (was `kind=`), so `for_each_group_in=` and `of_kind=` each keep one meaning; the old
  spellings work for one release with the usual note. `labeled=` is accepted as well as `labelled=`.
- The note for an old name is given once for each new name, so `table.chart` and `dist.chart` (now
  `start_chart` and `draw_chart`), or `above=` in `keep_rows_where` and in `find_cut_off`, each get their own
  note. `sdata.help("dist.chart")` honours the object written in front and names the object on each line
  (`"dist.chart" is now called "dist.draw_chart".`); an old option lists its words on one line.
- Error messages, step descriptions (`turn marks into text`), docstrings and the lessons use the new names
  throughout.
- The one-page cheat sheet is now the first pages of the dictionary, "All the words at a glance" (every
  word, group by group, with its example and what it does). `docs/cheatsheet.md` and
  `docs/make_cheatsheet.py` are gone: the three documents are the manual, the dictionary and the 30-day
  guide, all built by `python docs/make_manual.py`.
- `dist.find_cut_off(with_chance_above=0.05)` / `with_chance_below=` (was `cut_off(above=)` / `below=`):
  the option says it is a chance, so it does not look like the `is_above=` condition.
- `table.round_numbers_in("price", with_decimals=2)` (was `round_to("price", 2)`); `nums.round_to(2)`
  keeps its name. `draw_one_chart_for_each_group_in("class")` keeps `down=`, `across=` and `per_row=`.
- PLAN section 4 has the new patterns and a rule, "Talking to the program".

### 30 days: everyday work only

- The 30-day guide now teaches only the work people do with data most days; the manual stays the
  complete reference. Left to the manual (the lessons are unchanged): lesson 22 (risks, diagnostic
  tests and agreement), lesson 24 (forecasts), lesson 26 (systems), the spectra, filters and
  steady-or-not parts of lesson 25, finding and solving (lesson 19, example 3) and values between
  points (lesson 20, example 3). Their recall questions go with them, and the days that come near
  them end with one line, "More in the manual: sdata.lesson(n) ...".
- The freed time relieves the fullest days. Python track: 15 models, 16 working with a model,
  17 patterns across many columns, 18 survival and planning a study, 19 fitting and distributions,
  20 time series (lesson 23, with peaks and dips from lesson 25). Beginner track: 22 models,
  23 working with a model, 24 patterns, 25 survival, 26 fitting and distributions, 27 time series.
  Reviews, project days and the final test stay where they were.
- The time-series day sets all of lesson 23 (with a question on `sdata.dates`), and
  `add_rolling_column(window="7 days")` and `trend_of` come back 3 and 7 days later (when the track
  has those days) and in the final test. Lessons 19 and 20 set only their tasks 1 and 2 (task 3 is
  about the part left to the manual).
- The final test also asks every question of a day that has not come up yet, so the words of the
  last learning days of the beginner track are asked from memory too.

### More kinds of outcome in explain()

- `outcome="counts that vary a lot"`: negative binomial regression, as R `MASS::glm.nb()` (theta by
  maximum likelihood with statsmodels, then the GLM with theta held, as glm.nb reports it). It sits
  next to `"counts (overdispersed)"` (quasi-Poisson), and the overdispersion note names both.
- `outcome="positive numbers"`: Gamma regression with a log link for positive, skewed numbers such as
  times or amounts (R `glm(family = Gamma(link = "log"))`); each effect multiplies the average.
- `time="years"` with counts: rates, the count per unit of time (R `offset = log(years)`).
- `out_of="tries"` with `outcome="yes or no"`: the column holds the number of yes out of that many
  tries (R `glm(cbind(yes, tries - yes) ~ ..., family = binomial)`).
- `outcome="ordered groups"` with `in_order=["low", "middle", "high"]`: ordered logistic regression
  (statsmodels OrderedModel, as R `MASS::polr()`), odds ratios of a higher group and the cut-points
  in a short block of their own.
- `outcome="groups"`: multinomial logistic regression (statsmodels MNLogit, as R `nnet::multinom()`),
  one block per group compared with the first.
- `outcome="shares"`: beta regression for shares between 0 and 1, R `betareg::betareg()` itself.
- `outcome="counts with many zeros"`: zero-inflated Poisson regression, R `pscl::zeroinfl()` itself;
  the two parts (how many, and extra zeros) are printed in words, one block each.
- `link=` for experts: "probit" or "cloglog" for yes or no, "identity" or "sqrt" for counts,
  "inverse" or "identity" for positive numbers; the effects are then on that scale.
- Every explain() printout ends its numbers with two lines. "How well it fits:" says it in plain
  words: an R squared when there is one, then AIC and BIC ("smaller is better, but only to compare
  models of the same rows"), for example `How well it fits: pseudo R squared 0.233 (0 = no better than
  no columns). AIC 176, BIC 185: ...` (yes or no from "hours" and "sleep" in the school example). A pseudo
  R squared is never read as "explains 23 %": it does not mean that. The Method line under it names
  the calls that give the same numbers: AIC and BIC as R `AIC()`, `BIC()` (for mixed models those of the REML fit, as R gives them for `lmer`), McFadden's
  pseudo R squared for yes or no, counts, ordered groups, groups and counts with many zeros
  (statsmodels, as R `performance::r2_mcfadden()`), betareg's pseudo R squared for shares, and
  Nakagawa's R squared for mixed models (from the columns alone and with the groups too, marginal and
  conditional, R `performance::r2_nakagawa()` itself, so it needs R; without R the AIC and BIC stay and
  one line says the R squared is left out and how to get R). Quasi-Poisson and GEE have no likelihood,
  and the line says so.
- `explain(..., curve_for="hours")`: "hours" may follow a curve instead of a straight line (a
  generalised additive model with a smooth term), R `mgcv::gam(marks ~ s(hours) + ..., method = "REML")`
  itself, for numbers,
  yes or no and counts: the other effects as usual, and for each curve its effective degrees of freedom
  and the test of whether it is flat (R `summary.gam()`). For numbers the fit line gives adjusted R
  squared and the deviance explained; for yes or no and counts it gives only the deviance explained, as a
  pseudo R squared, for example `deviance explained 0.192 (a pseudo R squared; 0 = no better than no
  columns)`, never as a percentage explained. Each curve's row is matched to R's smooth table by
  name, so `curve_for=` may list the columns in any order; a column needs 10 different values in the rows the model uses.
- `outcome="counts that vary a lot"` on counts that vary no more than Poisson allows now says so
  (theta grows without limit, R `glm.nb()` warns "iteration limit reached") instead of failing inside
  statsmodels.
- Renamed before release, after a review of the names (the old names still work, with a one-line note):
  `smooth_for=` is now `curve_for=` ("smooth" means taking the noise out of readings elsewhere, and the
  pair `own_slope_for=` / `curve_for=` reads as one family); `robust=True` on explain is now
  `robust_errors=True` (robust standard errors, HC3; "robust" alone suggests resistant to outliers,
  which these errors are not).

### Working with a model: averages, checks, rows that pull, comparisons

- `table.model_averages_of("marks", for_each="school", using=["hours", "breakfast"])`: the average the
  model gives for each group, with number columns held at their averages and other group columns
  counted equally (adjusted averages, estimated marginal means), and every pair of groups with
  Tukey's adjustment. R `emmeans::emmeans()` and `pairs()` themselves (needs R); chances of yes and
  odds ratios for `outcome="yes or no"`, average counts and rate ratios for `"counts"`; with `grouped_by=`
  the degrees of freedom emmeans itself used (Kenward-Roger up to 3000 rows, asymptotic above, as
  `pbkrtest.limit`), named in the Method line. Pairs keep group names that hold "-", "+", "/" or "*"
  as they are. `marginal_means_of` and `emmeans` point to it. For `outcome="ordered groups"` and
  `"groups"` the column of each group's value is called "model chance" (it holds a chance), for the
  other outcomes "model average".
- `table.check_model("marks", using=[...])` also prints how strongly each column is linked with the others:
  variance inflation factors as R `car::vif()` (statsmodels `variance_inflation_factor` for least squares;
  R `car::vif()` itself for GLMs and the generalised VIF of group columns with 3 or more groups).
- `table.check_model("marks", using=[...])`: the four pictures of R `plot(lm())` (residuals against
  fitted values, normal Q-Q, scale-location, residuals against leverage with Cook's distance lines),
  with a plain sentence on what to look for in each. Numbers from statsmodels `OLSInfluence` /
  `GLMInfluence`; for yes/no and counts the pictures of R 4.6 `plot(glm())`.
- `table.show_rows_that_pull("marks", using=[...])`: the rows with a Cook's distance above 4 / n,
  biggest first, with leverage and studentised residual (statsmodels, as R `cooks.distance()`,
  `hatvalues()`, `rstudent()`), numbered as in the whole table.
- `table.compare_models("marks", using=["hours"], against=["hours", "breakfast"])`: the F test (or
  likelihood-ratio test for yes/no and counts) of the smaller model against the bigger, as R
  `anova(m0, m1)`, and AIC and BIC for both, as R `AIC()` and `BIC()`, on the same rows.
- The four words work with every outcome they can: `model_averages_of` with all outcomes of `explain()`
  (R emmeans on `MASS::glm.nb`, `glm(quasipoisson)`, `glm(Gamma)`, `betareg`, `zeroinfl`; for
  `"ordered groups"` and `"groups"` the chance of each group, `emmeans(mode = "prob")`, compared pair by
  pair within each group); `check_model` and `show_rows_that_pull` with the count outcomes and
  `"positive numbers"` (hat values from the expected information, as R `hatvalues()`); `compare_models`
  with all outcomes (F tests for quasi-Poisson and Gamma as R `anova(test = "F")`, likelihood-ratio tests
  for the others, with the degrees of freedom of every value estimated, as R).
- With `grouped_by=`: `check_model` shows R `plot(lmer)` (residuals against fitted values, Q-Q of the
  scaled residuals, scale-location) and a Q-Q picture of each group's own starting level, as R
  `qqnorm(ranef(m))` (statsmodels MixedLM; R `lme4::glmer` for yes/no and counts);
  `show_rows_that_pull` shows the groups that pull, each left out in turn, R `lme4` `influence()` and
  `cooks.distance()`; `compare_models` refits both mixed models by maximum likelihood (statsmodels), as R
  `anova(m0, m1)` does.

### Intervals for predictions and robust standard errors

- `table.add_predicted_column(..., interval=95)` adds the low and high end of the 95 % confidence interval
  of the predicted average, in the columns "predicted marks 95 % CI low" and "predicted marks 95 % CI
  high" (the house pattern "<thing> 95 % CI low"; another level gives "90 % CI"), as R `predict(interval = "confidence")` (for yes/no and counts worked out on
  the link scale and turned back); `for_new_rows=True` gives the wider prediction interval where one new
  row would fall, as R `predict(interval = "prediction")` (numbers only), in "predicted marks 95 %
  prediction low" and "... high", so the two kinds of interval keep different names. From statsmodels
  `get_prediction()`.
- `table.explain(..., robust_errors=True)` (experts): robust standard errors (sandwich, HC3), as R
  `sandwich::vcovHC(m, type = "HC3")` with `lmtest::coeftest()` and `coefci()`; the whole-column tests and
  the test of the model as a whole become Wald tests with those errors (as `car::Anova(vcov. = )` and
  `lmtest::waldtest()`). statsmodels for numbers; R `sandwich` itself for yes/no, counts and positive
  numbers, since statsmodels' GLM gives HC0 when HC3 is asked for.

### More choices for grouped rows (grouped_by=)

- `own_slope_for="hours"`: each group gets its own slope for hours as well as its own starting level,
  R `lme4::lmer(... + (1 + hours | school))` itself (and `lme4::glmer()` for yes/no and counts). The
  variance of the slopes and their correlation with the starting levels are printed, with a note on a
  singular fit. R is used because statsmodels' `MixedLM(re_formula=)` does not reliably reach lme4's
  answer.
- `p_value_by="satterthwaite"` (also `"few groups"`): t-tests with Satterthwaite degrees of freedom, their
  intervals and the whole-column F tests from R `lmerTest` itself, instead of the Wald z-tests (still
  the default, without R).
- `effects="for the whole population"`: generalised estimating equations (GEE) instead of a mixed model:
  effects averaged over all groups, with robust standard errors. statsmodels `GEE`, as R
  `geepack::geeglm()`, with `within_groups="alike"` (exchangeable, the default) or `"independent"`;
  `within_groups="in time order"` (AR-1, rows in table order) runs R `geepack` itself, since statsmodels'
  AR-1 estimate differs. The default `effects="for the average group"` is the mixed model.

- `grouped_by=["school", "class"]`: groups inside groups (classes inside schools), as R
  `lme4::lmer(... + (1 | school/class))`: statsmodels MixedLM with a variance component for the inner groups
  (the same REML answer as lme4), and R `lme4::glmer()` for yes/no and counts. The variance at each level
  is printed with its share. `model_averages_of`, `check_model` (a fifth picture: the inner groups' own
  levels, R `qqnorm(ranef(m)$"class:school")`), `compare_models` (both models refitted by maximum
  likelihood, as R `anova()`) and `show_rows_that_pull` (whole outer groups) take the same list.
  `sdata.example("school")` has a `class` column (red, blue or green, 5 pupils of each in every school)
  to practise with, and `sdata.help("table.explain")` shows `grouped_by=["school", "class"]` and
  `curve_for="hours"`.
- Mixed models for yes/no and counts take `time=`, `out_of=` and `link=`, also with `own_slope_for=`
  (R `lme4::glmer(... + offset(log(time)))`, `cbind(yes, tries - yes)`, `binomial(link = "probit")`).
  GEE takes them too: `time=` and `link="probit"` / `"cloglog"` for yes or no with statsmodels `GEE` (the
  same answer as `geepack::geeglm()`), `out_of=` through R `geepack` itself (statsmodels' weighted GEE
  gives other numbers). Links for counts other than log are not in geepack, and GEE says so.
- A mixed model needs fewer groups than rows, for `grouped_by=` and for the inner groups of
  `grouped_by=["school", "class"]`, as R lme4 checks; one row per group is now said plainly before fitting
  (statsmodels would report a group variance that cannot be estimated). If R cannot refit the model for
  Nakagawa's R squared, the fit line says there is no R squared instead of stopping after the printout.

### Repeated measures

- `table.compare_averages("marks", for_each="subject", matched_by="name")`: a repeated-measures ANOVA for
  values measured on the same person (plot, animal ...) in every group, R `afex::aov_ez()` itself, with the
  Greenhouse-Geisser correction, Mauchly's test of sphericity and generalised eta-squared printed.
  `for_each=["subject", "class"]` with one column that changes within a person and one that does not gives
  the mixed ANOVA. simplydata works out which column is which. Needs R. The averages printed are of the
  rows afex analysed: a person not measured in every group is left out by afex, and the printout says so.

### Tables of tests (ANOVA tables)

- `table.explain(..., test_type="type 2")` adds one test for each column: `"type 2"` (the usual choice,
  as R `car::Anova(type = 2)`), `"type 3"` (sum-to-zero coding done for you, as `car::Anova(type = 3)`)
  or `"in order"` (as R `anova()`; the order of `using=` matters: each column after the ones before it,
  main effects before interactions as in R's formula, from nested statsmodels fits). For numbers: F tests
  and sums of squares from statsmodels `anova_lm`, and partial eta-squared from R `effectsize`, matched to
  each column by name. For yes/no and counts: likelihood-ratio tests from R `car::Anova` itself. A
  `test_type=` that cannot be used (with `grouped_by=`, or without R for yes/no and counts) is said
  before the model is printed; type 3's sum-to-zero coding is put back in R even when R stops.
- A model with complete separation now prints "infinite" for an odds ratio instead of stopping with an
  error.

### Mixed models for yes/no and counts

- `table.explain(..., outcome="yes or no", grouped_by="school")` and `outcome="counts"` with
  `grouped_by=` fit a generalised linear mixed model with R `lme4::glmer()` itself (random intercept
  per group, Laplace approximation): odds or rate ratios with Wald intervals, the variance between
  groups and AIC, and the singular-fit and few-groups notes. Needs `simplydata[r]` and R.

### Methods come from established packages

simplydata now calls SciPy and statsmodels for its methods instead of writing them out:
p-value adjustment, Welch's ANOVA, the log-rank test, Kaplan-Meier, the Cox model, linear,
logistic and Poisson models, mixed-model errors, polynomial fits, LOWESS, the line band, PCA,
Cramer's V, the summary measures, and the gamma, Gumbel and von Mises fits. The answers are the
same as before, except that logistic and Poisson standard errors now come from the converged
estimates (R uses the step before), so they agree with R to about 3e-5.

- statsmodels is now required (`pip install "simplydata[stats]"` still works).
- Standard errors of fitted distributions come from statsmodels' numerical Hessian
  (`approx_hess3`); they may move by up to a few in a million (about 3e-6) from before.
- A smoothing spline needs at least 5 different x values (SciPy's spline; it was 4).
- Python 3.11 or newer, and SciPy 1.16 or newer (its quantiles are exact).
- `compare_shape_to` calls SciPy `goodness_of_fit` again; most shapes take a few seconds
  with `samples=9999`, Weibull and t longer (a note says so before a long run).

### One sentence for every p-value

Every test now says its p-value in the same sentence, as a count of studies: "If there were truly
no difference, a difference this big or bigger would turn up in about 3 of 100 studies like this
one (p = 0.031)." Below 0.001 it says "fewer than 1 in 1000 studies"; from 0.05 it adds "This does
not show that there is no difference." Each test words its own "nothing there" ("If the groups were
truly alike", "If B were truly not higher than A", "If there were truly no link", "If the values truly
came from a bell shape" ...). This replaces "unlikely to be chance" / "could easily be chance", which
reads as the chance that chance did it, a common misreading of p-values. The words that list many
p-values (model terms, the strongest correlations, Cox hazard ratios) use a short form: "about 3 of
100 studies would show this much if there were truly none (p = 0.031)"; adjusted p-values in
`compare_each_pair` are printed as "Holm-adjusted p = 0.023". The effect and its interval now come
first, the p-value sentence on its own line after it. The count of studies is the p-value rounded;
nothing is computed anew. The model words and the time-series words say their p-values the same way:
the tests of a model as a whole and of each column (ANOVA tables, smooth curves, ratio models),
`compare_models`, `compare_averages(matched_by=)` and its Mauchly check, a single pair of
`model_averages_of` (several pairs print "Tukey-adjusted p = ..."), `trend_of` and the Ljung-Box test
of `autocorrelation_of`.

### One-sided tests and Kendall's tau

- `sides=1, higher=...` (or its mirror `lower=...`) tests in one direction only, chosen before
  seeing the data: `compare_averages(..., sides=1, higher="B")` or `lower="A"` (two groups: Welch,
  Student, Mann-Whitney, Yuen, Brunner-Munzel), `compare_before_after(..., sides=1, higher="after")`
  or `lower="before"`, `compare_average_to(..., sides=1, higher="average")` or `lower="average"`,
  `compare_percent_to(..., sides=1, higher="percent")` or `lower="percent"`, and
  `correlation_between("hours", "marks", sides=1, higher="positive")` (or `"negative"`). Giving both
  `higher=` and `lower=`, or a word the test does not know, is a friendly error. The interval is then
  one-sided too ("at least 1.2"), and the sentence says what the test does and does not look for.
  R's and SciPy's `alternative="greater"` / `"less"` work as well, with the translation printed.
  Each is checked against R `t.test`, `wilcox.test`, `binom.test` and `cor.test` with `alternative =`.
- `correlation_between(..., method="kendall")`: Kendall's tau-b (SciPy `kendalltau`, as R
  `cor.test(method = "kendall")`).

### More tests to choose with test=

- `compare_averages`: `test="yuen"` (20 % trimmed averages, SciPy, as R `WRS2::yuen`),
  `"brunner-munzel"` (SciPy, as R `brunnermunzel.test`), `"alexander-govern"` (SciPy, as R
  `onewaytests::ag.test`) and `"median"` (Mood's median test, SciPy, as R `chisq.test` on the counts
  above the overall median).
- `compare_spreads`: `test="ansari"` and `"mood"` (SciPy, as R `ansari.test`, `mood.test`), and
  `"f"` (R `var.test`, with the interval of the ratio of the variances).
- `compare_counts`: `test="g"` (G-test, SciPy, as R `DescTools::GTest`), and for 2 x 2 tables
  `"barnard"` and `"boschloo"` (R `Exact::exact.test`; SciPy's versions use another two-sided rule
  and give other p-values).
- `compare_before_after`: `test="sign"` (statsmodels `sign_test`, as R `DescTools::SignTest`).
- `compare_shape_to`: `test="lilliefors"` (R `nortest::lillie.test`; statsmodels' p-value
  approximation differs from R's), `"dagostino"` (SciPy `normaltest`, as R `fBasics::dagoTest`) and
  `"jarque-bera"` (SciPy, as R `tseries::jarque.bera.test`). A distribution with fixed numbers can
  be the shape: `compare_shape_to("marks", sdata.distribution("normal", average=60,
  standard_deviation=15))` gives the one-sample Kolmogorov-Smirnov test (SciPy `ks_1samp`, as R
  `ks.test(x, "pnorm", 60, 15)`), and `test="cramer-von-mises"` the Cramer-von Mises test (SciPy, as
  R `goftest::cvm.test`).
- `percent_of(..., interval_by=)` and `compare_percent_to(..., interval_by=)`: the interval of a
  percent can be `"exact"` (Clopper-Pearson, the default), `"wilson"` or `"agresti-coull"`
  (statsmodels `proportion_confint`, as R `DescTools::BinomCI`). `interval_by=` is the same word
  as on `correlation_between`; `method=` still works, with a note.

### Pairs after a test

- `compare_each_pair(..., test=)` gains `"games-howell"` (R `rstatix::games_howell_test`, for groups
  with different spreads, with simultaneous intervals), `"scheffe"` and `"lsd"` (R
  `DescTools::ScheffeTest`, `PostHocTest(method = "lsd")`; LSD is not adjusted and says so), and for
  ranks `"dunn"` (R `FSA::dunnTest(method = "holm")`) and `"conover"` (R
  `PMCMRplus::kwAllPairsConoverTest`, Holm).
- `compare_each_pair(..., against="A")`: Dunnett's test of every group against one control group
  (SciPy `stats.dunnett`, as R `multcomp::glht(mcp(group = "Dunnett"))`; both use random numbers,
  so simplydata seeds SciPy's, `seed=1`, printed).
- `add_adjusted_p_value_column(method=)` gains `"hochberg"` and `"hommel"` (statsmodels
  `multipletests`, as R `p.adjust`).
- `compare_each_pair(..., show="letters")`: a compact letter display, one row per group; groups
  that share a letter have an adjusted p-value of 0.05 or more between them (R
  `multcompView::multcompLetters`). Works with every `test=`.

### Shuffling and the bootstrap

- `p_value_by="shuffling"` on `compare_averages` (2 groups), `compare_before_after` (numbers) and
  `correlation_between` (2 columns): the p-value from shuffling the group labels, swapping the two
  values within rows, or shuffling one column against the other, `shuffles=9999` times with
  `seed=1` (SciPy `permutation_test`, as R `perm::permTS`). When there are no more arrangements
  than shuffles, every one is counted and the p-value is exact; the sentence says which.
- `correlation_between(..., interval_by="bootstrap")`: a 95 % BCa bootstrap interval of r
  (SciPy `bootstrap`, `resamples=9999`, `seed=1`, as R `boot::boot.ci`), with a note below 20
  values that bootstrap intervals are often too narrow.

### Intervals for summaries

- `interval=95` on `average_of` (t interval, as R `t.test`), `median_of` and `percentile_of`
  (exact interval from the order of the values, SciPy `quantile_test`, as R
  `DescTools::MedianCI(method = "exact")`) and `standard_deviation_of` (R `DescTools::VarCI`,
  square-rooted). They then give back a table with the value, the interval and the count.
- `table.interval_of("marks", "median", for_each="class")`: a bootstrap interval for any summary
  (any one-number `summary_of` measure, or a function of your own); `method="bootstrap"` (BCa),
  `"percentile bootstrap"` or `"reverse percentile bootstrap"` (R's `type = "basic"`; the older
  value `"basic bootstrap"` still works, with a note).
- `summary_of(show=[...])` gains `"harmonic mean"` (SciPy `hmean`, as R `psych::harmonic.mean`)
  and `"winsorised average"` (20 % at each end, SciPy `mstats.winsorize`, as R `WRS2::winmean`;
  `"winsorized average"` works too).
- `percentile_of(..., method=)`: R's nine rules, by R's number or NumPy's name (NumPy
  `percentile`, as R `quantile(type =)`).
- `table.add_z_score_column("marks_z", from_column="marks", for_each="subject")`: SciPy
  `zscore(ddof=1)`, as R `scale()`.
- `weights="people"` on `average_of` (statsmodels `DescrStatsW`, as R `weighted.mean`) and
  `standard_deviation_of`: frequency weights by default (as R `Hmisc::wtd.var`) or
  `weight_kind="analytic"` (NumPy `cov(aweights=)`, as R `Hmisc::wtd.var(normwt = TRUE)`).
- `table.fit_distribution("marks", "kernel density")`: a distribution that follows the values
  (SciPy `gaussian_kde` with Silverman's bandwidth from statsmodels `bw_silverman`, the same curve
  as R `density(x)`), with chance, percentile, random_numbers and the rest. R's `bw.nrd0` divides
  the IQR by 1.34 and statsmodels by 1.349, so the bandwidths differ slightly when the IQR is the
  smaller spread; this is printed.

### Equivalence and non-inferiority

- `same_within=5` (or `[-3, 5]`) on `compare_averages` (2 groups, Welch), `compare_before_after`
  and `compare_average_to`: two one-sided tests (statsmodels `ttost_ind`, `ttost_paired`,
  `DescrStatsW.ttost_mean`, as R `TOSTER::t_TOST`), with the 90 % interval. The answer is one of
  three: the same within the margin, different, or the data cannot tell.
- `same_within=5, not_lower="B"` is a non-inferiority test: is B lower than the other side by no
  more than the margin? (statsmodels `CompareMeans`, as R `t.test(mu = ..., alternative = ...)`).
  `not_higher="B"` is its mirror, for outcomes where lower is better (pain). The words say the
  claim that is tested, which `higher="B"` did not; `sides=1, higher="B"` with `same_within=`
  still works and a note gives the new spelling.

### Power

- `how_many_needed` / `chance_to_find(test="compare_counts", percents=[30, 15])`: two percents
  (statsmodels `power_proportions_2indep` for the power; R `power.prop.test` for the number
  needed).
- `same_within=5, spread=10`: power and numbers for two one-sided tests (R
  `TOSTER::power_t_TOST`).
- `how_many_needed(interval_width=4, spread=10)`: the number needed for a 95 % interval of an
  average of that width (R `presize::prec_mean`).
- `based_on="ranks"` says plainly that no package gives rank-test power.

### Lessons and the 30 days

- Lesson 14 starts with the effect and its 95 % interval (`average_of(..., interval=95)`, then the
  first sentence of `compare_averages`), then shows where a p-value comes from by shuffling the
  labels (`p_value_by="shuffling"`) before the formula p-value, and ends with `compare_matched` on
  three measurements of the same patients.
- The lesson "Risks, diagnostic tests and agreement" is the optional life-science lesson. The
  30-day guide finds it by its title, so its number follows the lessons before it (22 once the
  lesson "Working with a model" is in). Its core needs no R: `compare_risks` (a first example
  with a clear effect, then the forest plot as its own example), `compare_to_truth` with a yes/no
  test and `prevalence=`, and `agreement_between` with Cohen's kappa. Scores and trade-off curves,
  devices, questionnaires, Mantel-Haenszel and rates follow as optional "more" examples, each
  worked. The tasks practise what the examples show, the last one as started lines to complete.
  In the beginner track it has a day of its own (day 25; fitting, solving, distributions and values
  between points share day 26), and the small project's second day comes after the final test (day 30),
  together with looking back. In the Python track it shares day 18 with survival and planning a study.
- Lesson 12 ends with a short worked example of `add_z_score_column` (marks of different subjects on one
  scale), and the 30-day guide asks for that word 3 and 7 days later and in the final test.
- A recall question on the idea, not only the word: "Where only 1 % have it, why are most
  positive results of a good test false alarms?" (asked 3 days later and in the final test).
- The core words of this release come back in the 30-day warm-ups exactly 3 and 7 days after the
  day that teaches them, and in the final test from memory (`spaced=` questions in the guide).

### More from Part A: shifts, trends, bigger tables, correlations

- `compare_averages(..., based_on="ranks")` with two groups also prints the Hodges-Lehmann shift
  with its 95 % interval (R `wilcox.test(conf.int = TRUE)`, the same exact/approximate choice as
  the test), in the columns "shift" and "shift 95 % CI low/high" (so `forest_plot(x="shift")`
  draws it), with Hodges-Lehmann named in "method".
- `compare_average_to(..., test="z", standard_deviation=15)`: the z-test with a known standard
  deviation (R `BSDA::z.test()`; statsmodels' ztest uses the sample's own spread).
- `compare_averages(..., test="jonckheere", in_order=[...])`: the Jonckheere-Terpstra trend test
  (statsmodels, as R `clinfun::jonckheere.test()`; tie handling differs slightly).
- `compare_matched(..., test="page")`: Page's trend test along the column order (SciPy, as R
  `crank::page.trend.test()`).
- `compare_counts`: `test="trend", in_order=[...]` (Cochran-Armitage, R `prop.trend.test()`);
  `test="fisher"` on bigger tables (100,000 seeded random tables in SciPy; `p_value_by="exact"`
  counts every table in R `fisher.test()`); `p_value_by="shuffling"` for the chi-square test
  (SciPy, as R `chisq.test(simulate.p.value = TRUE)`); `show="cells"` with the standardised
  residuals (statsmodels, as R `chisq.test()$stdres`). A p-value found by shuffling or by random
  tables says how in the column "p-value by" (the same words as `p_value_by=`).
- `compare_each_pair(..., matched_by="patient")`: each pair compared within the same patients
  (paired t-tests, or Wilcoxon signed-rank with `based_on="ranks"`, Holm-adjusted; as R
  `pairwise.t.test(paired = TRUE)` / `pairwise.wilcox.test(paired = TRUE)`).
- `correlation_between` with two columns now prints every r with its 95 % interval: Pearson from
  SciPy, Spearman from R `DescTools::SpearmanRho()` (Fisher's z) and Kendall's tau-b from
  `DescTools::KendallTauB()` (its asymptotic standard error). New `method="somers"` and
  `method="gamma"` (R `DescTools::SomersDelta()`, `GoodmanKruskalGamma()`, with intervals) and
  `allowing_for="height"` for the partial correlation (R `ppcor::pcor.test()`).
- New `table.compare_correlations("hours", "marks", for_each="class")`: two correlations in two
  groups (Fisher's z) or two correlations that share a column,
  `compare_correlations(["hours", "marks"], ["height", "marks"])` (Steiger's z), with Zou's
  interval (R `cocor`). The columns are given as in `correlation_between`.
- `count_each(..., interval=95)`: simultaneous Sison-Glaz intervals for the percents (statsmodels,
  as R `DescTools::MultinomCI()`).
- `show_rows_with_outliers` / `remove_rows_with_outliers(rule="grubbs" | "dixon" | "rosner")`:
  outlier tests from R `outliers` and `EnvStats`.

### Risks and rates

- `table.compare_risks("died", for_each="treatment", against="usual care")`: the risk in each group
  (exact interval), then the risk difference with Newcombe's score interval and what it means out
  of 100, the number needed for one event fewer (or more), with its interval through infinity
  when the difference's interval includes 0 (the labels do not assume the event is bad; the
  sentence names NNTB/NNTH for a harmful event), the risk ratio and the odds ratio (Wald intervals
  on the log scale, with a note when the outcome is common), and the p-value (chi-square with
  Yates' correction, as R `prop.test()`). The first option is `column=`, as on the other tests,
  and `value="yes"` says which value is the event (as on `compare_percent_to`; `positive=` is
  accepted too). statsmodels `proportion_confint`, `confint_proportions_2indep`,
  `Table2x2`; checked against R `binom.test`, `DescTools::BinomDiffCI`, `epitools::riskratio` /
  `oddsratio`, `epiR::epi.2by2`. `p_value_by="exact"`: Fisher's exact test and the conditional
  odds ratio (SciPy, as R `fisher.test()`).
- `allowing_for="age_group"`: Mantel-Haenszel odds ratio and risk ratio with the Breslow-Day check
  (statsmodels `StratifiedTable`, as R `mantelhaen.test()`, `DescTools::BreslowDayTest()`; the
  interval of the pooled risk ratio from R `epiR::epi.2by2()`).
- `same_within=15` (percentage points): two one-sided tests of two risks (statsmodels
  `tost_proportions_2indep`, as R `TOSTER::twoprop_test()`); `same_within=15, not_lower="B"` (or
  `not_higher=`) is non-inferiority, as on `compare_averages`. The margin is always said in words
  ("same_within=15 on risks means risk differences from -15 to 15 percentage points"), and a
  number below 1 gets a note (percentage points, not a share). `sides=1` alone gives the one-sided
  test (R `prop.test(alternative =)`).
- `table.compare_rates("infections", time="patient_days", for_each="ward")` and
  `table.rate_of(...)`: rates per 1000 with exact intervals, the rate ratio with the exact
  conditional test (statsmodels `confint_poisson`, `test_poisson_2indep`) and R's exact interval
  of the ratio (`poisson.test()`); `same_within=[0.8, 1.25]` (or `1.25`) for a ratio margin
  (statsmodels `tost_poisson_2indep`, as two one-sided R `poisson.test(r =)`), with `not_lower=` /
  `not_higher=` for non-inferiority ("the rate ratio is not below 0.8"). A single ratio margin of 2
  or more gets a note. Each rate is in the columns "rate" and "rate 95 % CI low/high", with a
  column "per" ("1000 patient_days"), so `forest_plot(x="rate")` draws them.
- `sdata.compare_risks(events=[20, 30], out_of=[60, 60], names=["new", "usual"])` and
  `sdata.compare_rates(events=[15, 30], time=[1200, 1100])` from given counts (`names=`, as on
  `sdata.compare_averages`; `groups=` still works, with a note).
- A 0 in the 2 x 2 table: nothing is added to the empty cells, so the p-value is R's
  (`prop.test(c(5, 0), c(10, 10))`: p = 0.039) and a ratio with a 0 is shown as R
  `epitools::riskratio()` / `oddsratio()` give it: infinite or 0 without an interval, or "cannot be
  worked out" (0 / 0), with a note. No events in either group (or the event in every row) gives no
  p-value, as R gives NaN; `compare_rates` with no events at all says the rate ratio cannot be
  worked out. One-sided risks and rates use the same words as the other tests ("If the risk in B
  were truly not higher than in A, ...").

### Diagnostic tests

- `table.compare_to_truth("rapid_test", truth="infected")`: of 1000 people like these, how many
  the test finds and misses, sensitivity, specificity and the predictive values with exact
  intervals (statsmodels), the likelihood ratios and diagnostic odds ratio from R
  `epiR::epi.tests()`; `prevalence=1` shows the predictive values where 1 % have it.
- With a column of numbers (`"crp"`): the ROC analysis from R pROC: the AUC with DeLong's
  interval, the best cut-off by Youden's index and the answer there; `cut_off=` chooses one.
  Higher scores count as positive (`positive_when="lower"` turns it round; pROC's automatic
  direction is not used, because it hides a test that works the wrong way round).
- `table.compare_accuracy("crp", "procalcitonin", truth="infected")`: DeLong's test of two AUCs
  on the same people (R `pROC::roc.test()`), with the interval of the difference.
- `sdata.compare_to_truth(found=45, missed=5, false_alarms=30, correct_negatives=920)`, or
  `sdata.compare_to_truth(sensitivity=90, specificity=95, prevalence=1)` for the base-rate question.
  `tp=`, `fn=`, `fp=`, `tn=` and `true_positives=` ... `true_negatives=` work too, with a one-line
  pointer to the simplydata name.
- A test with no positive results says that the share of positives that are real (and the positive
  likelihood ratio) cannot be worked out; a positive likelihood ratio below 1 is worded as "less
  common", a test that works the wrong way round.
- New example table `clinic`: 200 made-up patients with a rapid test, CRP and procalcitonin,
  ratings by a nurse and a doctor, two blood-pressure devices, pain scores and hospital infections
  (`caught_infection`, yes or no), and five questionnaire items `item_1` to `item_5`; the yes/no
  pain columns are `in_pain_before` and `in_pain_after`.
- The counts "of 1000", the number needed and the predictive values at another
  prevalence are display arithmetic on the packages' results (shares written as counts).

### Agreement and reliability

- `table.agreement_between("nurse_rating", "doctor_rating")`: Cohen's kappa with its interval, z
  and p, and the raw agreement beside it (statsmodels `cohens_kappa`, as R `irr::kappa2()` and
  `psych::cohen.kappa()`); `near_misses="linear"` / `"quadratic"` with `in_order=` for ordered
  categories (`weights=`, `weight=` and `wt=` work too). Three or more columns: Fleiss' kappa (statsmodels; z and p from R
  `irr::kappam.fleiss()`). Columns of numbers: the intraclass correlation from R `irr::icc()`,
  two-way, absolute agreement, one rater by default (`raters="a sample"`, `"these only"` or
  `"different per row"` (McGraw and Wong's "random", "fixed", "different" work too), `kind=`,
  `of=` choose the form, which is always named, with Koo and Li's guide words beside the
  interval). The test statistic is in "statistic name" / "statistic" (z for kappa, F for the
  ICC), as on every test; the kappa or ICC is the "estimate". The agreement by chance is shown
  for Cohen's kappa only; weighted kappa shows the exact agreement beside it, and the result
  names the R call exactly as it is made (`type = "consistency"` for the one-way ICC).
  `method="krippendorff"` (R `irr::kripp.alpha()`, the "kind of data" in its own column) and
  `method="lin"` (R `DescTools::CCC()`).
- `table.limits_of_agreement("device_a", "device_b")`: Bland-Altman limits of agreement with the
  intervals of the average difference and of both limits (R `BlandAltmanLeh::bland.altman.stats()`),
  and Lin's concordance correlation.
- `table.reliability_of(["item_1", "item_2", "item_3", "item_4", "item_5"])`: Cronbach's alpha with Feldt's interval
  and the alpha without each item (R `psych::alpha()`, `psych::alpha.ci()`).
- Every agreement word says that agreement is not correlation.

### Charts of tests

- `chart.trade_off_curve(score="crp", truth="infected")`: the ROC curve from R pROC, with the AUC
  and its DeLong interval in the legend and the best cut-off marked; several scores give one curve
  each.
- `chart.difference_dots(first="device_a", second="device_b")`: the Bland-Altman chart (the same
  names as `limits_of_agreement`; `x=` and `y=` still work, with a note): dots and average
  difference from statsmodels `mean_diff_plot`, the limits and their shaded intervals from R
  `BlandAltmanLeh` (statsmodels' own limits use the standard deviation with n in the divisor, so
  they differ a little from R's).
- `chart.forest_plot(x="estimate", y="measure")`: each row of a result table as a dot with its
  interval, with a line at no effect (0, or 1 on a log scale for ratios); `log_scale=True/False`
  and `line_at=` choose (`ratios=` still works, with a note). When a table holds intervals of two
  levels (95 % and 90 %), it draws the first and names the rows it left out.
- Their field names (`roc_curve`, `bland_altman`, `interval_dots`, `forestplot`) point to these words.

### Test titles

The help titles of the tests no longer ask "or could it be chance?" (which invites reading the
p-value as the chance that chance did it); they ask "really different?", in line with the
p-value sentence.

### Yes/no and category columns before and after

`compare_before_after` now looks at the kind of column, and the sentence says which test that
gives. Two yes/no columns (yes/no, True/False or 0/1): McNemar's test with continuity correction
(statsmodels `mcnemar`, as R `mcnemar.test`), with the change in the percent and its 95 % interval
from R `exact2x2::mcnemarExactDP`; `p_value_by="exact"` gives the exact binomial test on the rows
that changed (as R `exact2x2::exact2x2(paired = TRUE)`). Two columns of three or more categories:
Bowker's test of symmetry (statsmodels `SquareTable.symmetry`, as R `mcnemar.test` on the k x k
table).

### New tests

- `table.compare_matched("week_0", "week_4", "week_8")`: three or more measurements of the same
  rows. Numbers: the Friedman test (SciPy, as R `friedman.test`), with Kendall's W and its
  bootstrap interval from R `effectsize::kendalls_w` (R seed 1); `test="quade"`: the Quade test (R
  `quade.test`). Yes/no columns: Cochran's Q (statsmodels, as R `DescTools::CochranQTest`). With two
  columns it is `compare_before_after`.
- `table.compare_shapes("marks", for_each="class")`: do the groups differ in the whole shape of
  their values? Two groups: the two-sample Kolmogorov-Smirnov test (SciPy `ks_2samp`, exact as R
  `ks.test`; with tied values R's exact p-value, which SciPy does not give, comes from R). Three or
  more: the Anderson-Darling k-sample test (SciPy `anderson_ksamp`, as R `kSamples::ad.test`
  version 2), with a p-value from shuffling the group labels 9999 times (seed 1).
- `table.check_random_order("marks", sorted_by=None)`: the runs test above and below the
  median (statsmodels, as R `randtests::runs.test`, which leaves out values equal to the median; so
  does simplydata, and says so). Next to `check_steady`; the earlier name `compare_to_random_order`
  still works, with a note.
- `sdata.compare_averages(averages=, standard_deviations=, counts=, names=)`: Welch's t-test (SciPy
  `ttest_ind_from_stats`, as R `BSDA::tsum.test`, whose interval of the difference simplydata uses)
  or, for three or more groups, Welch's ANOVA (statsmodels `anova_generic`, the same as R
  `oneway.test` on the rows), from the summary numbers of a paper or report. `names=` names the
  groups (as on `add_group_column`; `groups=` still works, with a note).
- `sdata.compare_counts([[20, 40], [30, 30]])`: `compare_counts` on a table of counts.

### Effect sizes with their intervals, from R effectsize

- Every effect size now comes with its 95 % interval: Hedges' g, Cohen's d and d_z, omega-squared,
  the rank-biserial correlations (also per pair in `compare_each_pair`), rank epsilon-squared
  (bootstrap interval, R seed 1), and the intervals of Cramer's V and Cohen's w. They come from R
  effectsize (`simplydata[r]`); simplydata's own formulas are removed. Cramer's V (SciPy), Cohen's w
  and Cohen's h (statsmodels) still come from Python.
- Without R the test runs as before; the effect size from R is left empty and one line says how to
  add it.
- `how_many_needed` and `chance_to_find` call statsmodels' power classes (`TTestIndPower`,
  `TTestPower`, `FTestAnovaPower`, `GofChisquarePower`, and their `solve_power`) instead of
  simplydata's own formulas, with the same numbers as R `power.t.test()` (strict = FALSE) and pwr;
  correlations call R `pwr::pwr.r.test` (`simplydata[r]`). The exact number needed now agrees with
  R to about 1e-4 (R's own search precision); the rounded-up number is unchanged.

### python-control for systems: `simplydata[systems]`

The rise time, settling time and overshoot of a step response and the gain and phase margins come from
python-control (`step_info`, `stability_margins`), the established Python package for control systems; R
control has neither. Install it with `pip install "simplydata[systems]"`; without it the responses still
come, with a note.

### R itself, for what only R gives: `simplydata[r]`

Where no Python package gives R's answers, simplydata now runs R's own code through rpy2.
Install once: `pip install "simplydata[r]"`, R from https://cran.r-project.org, and in R
`install.packages(c("vegan", "survival", "mice"))`. Without R these words print what to install
(and name the Python alternative, with its different numbers); there is no fallback of our own.

- `add_clusters()` with k-means: R `kmeans(nstart = 25)` after `set.seed(seed)`.
- `add_nmds()`: R `vegan::metaMDS()`, at least `tries=` starts and up to 100 until the best
  map repeats.
- `compare_profiles()`: R `vegan::adonis2()`, `betadisper()` and `permutest()`; the p-values
  are now exactly R's for the same seed.
- `explain_survival()`: the proportional-hazards check is R `survival::cox.zph()`; without R
  the model is still fitted and a note says how to add the check.
- Smoothing splines with `smoothness="auto"`: R `smooth.spline()` chooses the smoothness (a
  number for `smoothness=` needs no R).
- `explain(..., empty_cells="multiple imputation")`: the results are pooled by R
  `mice::pool()` (Barnard-Rubin degrees of freedom).
- R's warnings are passed on as plain notes, such as
  `Note from R (vegan): some squared distances are negative and changed to zero.`
- Lessons 16, 17 and 18 (and day 17 of the 30-day guide) have a "Needs R" box.

### Signals and time series (first words)

- `table.spectrum_of("signal", sorted_by="time")` and `nums.spectrum_of(time_step=0.01)`: which repeating
  cycles a column holds and how strong each is. method="periodogram" (SciPy; 2 x R `spec.pgram` with
  taper 0, so the powers add up to the variance), "welch" (window= readings per piece) or
  "lomb-scargle" for uneven times (R `lomb::lsp` itself, needs `simplydata[r]`). show="power",
  "decibels" or "amplitude"; between= keeps a frequency range; for_each= one spectrum per group.
  `time_step=` is the time between readings (`sampling_rate=` and `fs=` are accepted).
- `table.check_steady("signal", sorted_by="time")`: does a column stay steady over time, or wander?
  The ADF and KPSS tests together, run in R (`tseries::adf.test`, `tseries::kpss.test`), with R's
  table p-values ("below 0.01", "above 0.1" when outside the tables). around="straight line" checks
  steadiness around a trend. Needs `simplydata[r]`.
- `table.autocorrelation_of("signal", sorted_by="time")` and `nums.autocorrelation_of(rows_back=10)`: how much
  a column is like itself some rows back, with the noise band of R `plot.acf` (band="white noise", or
  "bartlett" as R `ci.type = "ma"`), show="correlation" (R `acf`), "partial" (R `pacf`) or "covariance",
  and the Ljung-Box test of all of them together (R `Box.test(type = "Ljung-Box")`). From statsmodels.
- `table.correlation_between("a", "b", rows_back=12, sorted_by="date")`: the cross-correlation for shifts -12 to
  12 (statsmodels `ccf`, as R `ccf` with the sign of the lag reversed), and which column follows the other.
- `table.add_trend_and_season("visitors", sorted_by="month", repeats_every="year")`: adds the trend, the season and
  the rest as three columns. method="loess" (R `stl`: statsmodels STL with R's settings; season_window="fixed" runs
  R `stl(s.window = "periodic")` itself), "moving averages" (R `decompose`, season "added" or "multiplied") or
  "straight line" (one statsmodels least-squares fit of the line and the season effects, as R `lm`).
- `table.trend_of("visitors", sorted_by="month")`: Sen's slope with its 95 % interval (SciPy `theilslopes`, as R
  `trend::sens.slope`) and the Mann-Kendall test (R `trend::mk.test` itself); repeats_every= gives the seasonal test
  and slope (R `trend::smk.test`, `trend::sea.sens.slope`; per cycle, per year for months). Without R the slope
  is still given. Dates one calendar step apart give the slope per month (quarter, year); other dates per day
  from the dates themselves, so weekly readings and gaps count right.
- `table.forecast("visitors", sorted_by="month", steps_ahead=12, repeats_every="year")` and `nums.forecast(...)`:
  the next values with a 95 % prediction interval (interval=; columns "forecast 95 % prediction low" / "high"),
  the time column carried on. method="exponential smoothing"
  (R `HoltWinters`, with trend= and season "added" or "multiplied"), "last value", "same season last time",
  "average", "straight on" ("drift" and "line from first to last" accepted) (R `forecast::naive`, `snaive`, `meanf`, `rwf(drift = TRUE)`) or "arima" with order=
  and seasonal_order= (R `arima(method = "ML")`). check_on_last=12 holds back the last rows and measures the
  error (R `forecast::accuracy`: MAE, RMSE, MAPE, MASE); show="model" gives the fitted weights or estimates. A
  Ljung-Box test says whether the leftover errors look like noise. All in R itself (statsmodels' exponential
  smoothing and SARIMAX give other numbers). Needs `simplydata[r]`.
- `table.compare_forecasts("visitors", sorted_by="month", repeats_every="year")`: each method fitted on all but
  the last rows and ranked by MASE on them (R `forecast::accuracy`). Needs `simplydata[r]`.
- `table.find_change_points("nitrate", sorted_by="date", for_each="station")`: where the average (or, with
  change="average and spread", also the spread) jumps, by R `changepoint::cpt.mean` / `cpt.meanvar` (PELT,
  penalty="mbic" as R); one row per piece with its average. Needs `simplydata[r]`.
- `sdata.dates("2026-01-01", to="2026-12-31", every="day")` (or how_many=; every="month", "15 minutes", "2 weeks"
  ...): a one-column table of regular dates. Month steps count from the first date, so a run from the 31st stays
  on the month's last day (pandas DateOffset; R's seq(by = "month") overflows instead).
- `table.add_missing_dates("date", every="day", for_each="station")`: a row for every missing date (empty cells),
  between= to extend the run; every= found from the most common step when not given. Month-end dates stay month
  ends (2023-04-30, 2023-05-31, ...; also in forecasts), and dates with a time zone step by the clock of that zone
  (between= is read in it), so a summer-time change does not break every="day".
- `table.add_rolling_column` gains window="7 days" (a window of time, pandas rolling("7D")), centre=True (R stats::filter(sides = 2)), and show= "variance",
  "skewness", "kurtosis", "percentile" (percent=), "count", "correlation" and "covariance" (two columns). window="all"
  (from the first row, pandas expanding) is accepted with a note: running values are planned as their own word,
  add_running_column.
- `nums.smooth(method=..., window=...)` and `table.add_smoothed_column(...)`: "moving average" (weights=, ends=
  "empty"/"shorter windows"/"mirror"; R stats::filter), "median" (R runmed itself, Tukey's end rule; needs
  simplydata[r]), "savitzky-golay" (R signal::sgolayfilt), "exponential" (newest_weight=, alpha=, span=,
  half_life=, com=), "gaussian" (width=), "lowess", "spline", "whittaker" (SciPy 1.17 or newer, so Python 3.12 or newer) and "wiener", from SciPy, pandas and
  statsmodels.
- `nums.remove_trend()` (breaks= for a separate line per piece; SciPy detrend, as R residuals(lm(x ~ t))).
- `nums.keep_frequencies(below=10, time_step=0.005)` / `remove_frequencies(...)` and `table.add_filtered_column(...)`:
  low-pass, high-pass, band, band-stop, notch (equal_to=, width=; and_multiples= for a comb) and peak filters.
  method= "butterworth", "chebyshev", "chebyshev 2", "elliptic" or "bessel"; steepness= the order; both_ways=True
  runs forwards and backwards (SciPy sosfiltfilt; MATLAB's ends rule), both_ways=False forwards only (as R
  signal::filter).
- `find_peaks` / `find_dips` on numbers and tables (at_least= / at_most=, apart=, stands_out_by=, wide_at_least=;
  SciPy find_peaks, positions as R pracma::findpeaks).
- `nums.fourier_transform()` and `sdata.inverse_fourier_transform(table)` (SciPy fft, as R fft), `nums.envelope()`
  (SciPy hilbert, as R gsignal::hilbert), `nums.convolve_with` / `deconvolve_by` (as R convolve, pracma::deconv),
  `nums.change_time_step(to=)` (SciPy resample, resample_poly, decimate), `sdata.wave(...)` and
  `sdata.window_shape(...)` (SciPy; as R gsignal).
- `.wav` sound files: `sdata.numbers("call.wav", channel=1)` reads the readings scaled to -1 to 1 (whole-number files divided by 2^(bits - 1), as MATLAB audioread; R tuneR::readWave keeps the whole numbers) and the numbers
  remember their time step; `nums.save("tone.wav", bits=16)` writes one (SciPy io.wavfile).
- `table.add_envelope_column("signal_envelope", from_column="signal", ...)` (show="envelope", "phase" or
  "frequency"; SciPy hilbert, as R gsignal::hilbert; the new column's name is needed, as on every
  add_..._column word), `sinc(x)` in formulas (as NumPy), and `show_filter=True` on the filter words (the
  filter's Bode chart, titled "run forwards once", and the line that saves it:
  `sdata.frequency_filter(keep_below=10, time_step=0.005).chart().save("filter.png")`).
- Linear systems: `sdata.system("1 / (s**2 + 2*s + 5)")` (or numerator= / denominator=, poles= / zeros= / gain=,
  the matrices a=, b=, c=, d=; z and time_step= for a system in steps; R's num= / den= and A= to D= are
  accepted, but not together with the main spelling) with `step_response(until=, how_many=, time_points=)`
  (rise time, settling time, overshoot from python-control `step_info`; time_points= start at 0),
  `impulse_response`, `response_to(inputs, time_points=)` (inputs in other steps than the system are refused),
  `frequency_response(between=, how_many=, unit=)` (columns gain, "gain (decibels)", "phase (degrees)"; the gain
  and phase margins from python-control `stability_margins`; unit="radians per second" or "cycles per second", "hertz" accepted), `poles` (real part,
  imaginary part, distance from 0, damping ratio, natural frequency), `zeros`, `is_stable`, `steady_gain`,
  `in_steps(time_step=, method=)`, `then`, `add` (side by side, outputs added), `with_feedback(through=, sign=)`,
  `table(form=)` ("power of s" or "power of z", numerator, denominator; "real part" and "imaginary part" for
  poles and zeros) and `chart(show="bode" | "step" | "impulse" | "poles and zeros" | "nyquist", between=, until=,
  unit=)` (an option a chart does not use is refused). sdata.system(poles=, gain=) says that gain= is the number
  in front of the formula, not the steady gain. SciPy signal (lti, dlti, step, lsim, freqresp, freqz,
  cont2discrete, tf2ss), checked against R control, signal and by hand.
- `sdata.frequency_filter(keep_below=10, time_step=0.005)`: the filter of add_filtered_column as a system in steps.
- Chart words: `sticks` (a stem chart), `autocorrelation_bars`, `cross_correlation_bars`, `lag_dots`,
  `trend_and_season` (four panels: the column, its trend, season and rest), `forecast` (dashed line and interval
  band after the lines), `spectrum`, `spectrum_over_time` (SciPy spectrogram) and `peak_dots`. They draw the
  numbers of the table words. The five that draw something other than the column against time take the column
  first and `sorted_by=`, as their table words do: `chart.spectrum("signal", sorted_by="time")`,
  `chart.cross_correlation_bars("signal", "vibration", sorted_by="time")`; x= and y= still work, with a note.
- `add_smoothed_column` without a name adds "<column>_smoothed" (as "_filtered"); `nums.spectrum_of(method=
  "lomb-scargle")` takes the times as `time_points=`.
- Lessons on time series (dates, missing days, time windows, smoothing and trend), forecasts checked on held-back
  months, cycles (spectra, filters, peaks and dips; Welch and check_steady as "more" parts) and, optional, linear
  systems (starting from the filter of the cycles lesson; the Bode chart, margins and systems in steps as "more"
  parts). They come after the lessons of S1 and S2, found by title, so they become lessons 23 to 26. The 30-day
  beginner track gives them a day of their own (day 27), and so does the Python track (day 20; values between
  points moves to day 17, with patterns across many columns).
- `chart.smooth_line(method=...)` takes the methods of `nums.smooth` ("moving average", "median",
  "savitzky-golay", "exponential", "gaussian", "whittaker", "wiener") for evenly spaced x.
- New practice table `visitors`: monthly visitors to two made-up museums, 2014 to 2025.
- New practice table `river`: daily water level and nitrate at two made-up stations, 2024 to 2025, with
  missing days and a few empty cells.
- New practice table `sensor`: five seconds of a made-up sensor at 200 readings per second.

### Fitting

- `table.fit_line(x=, y=)` is the main name of the straight-line fit, the same word as
  `chart.fit_line`; `fit_straight_line` still works for one release, with a note.
- `table.fit_curve(x=, y=, degree=2)` fits a polynomial by least squares (R
  `lm(y ~ poly(x, 2, raw = TRUE))`), with an interval for each term; `weights=` and `for_each=`.
- `table.fit_formula` takes `between=` (limits for the values to find, as R
  `nls(algorithm = "port")`), `weights=`, `for_each=`, `search="whole range"` (differential
  evolution, seed 1, then a least-squares polish) and `method=`, and gives standard errors,
  t, p-values, 95 % intervals, the residual standard error and AIC, as R `nls()`.
- `table.add_predicted_column("population = a * exp(b * (year - 2000))")` fits a formula and adds
  its value for every row (or takes the values of a fit with `using=`).
- On charts: `chart.fit_formula(...)` draws the fitted formula for each colour group and
  `chart.curve(...)` draws any formula of x, or a distribution.

### Finding and solving

- `sdata.find_smallest` and `sdata.find_biggest` find where a formula is smallest or biggest:
  on a range (Brent's method, R `optimize()`), from a start (Nelder-Mead, R `optim()`), with limits
  (L-BFGS-B), under rules (SLSQP; linear programming with HiGHS when everything is a straight line,
  with the value of one more of each rule; `whole_numbers=True` for mixed-integer programming), or
  over the whole range (differential evolution). The method is always printed, never switched
  silently.
- `sdata.solve` finds every solution of an equation in a range (R `uniroot()` on each sign change),
  all roots of a polynomial, complex ones too (R `polyroot()`), and solves sets of equations
  (R `nleqslv`), exactly when they are linear.
- `known=` takes the values of a `fit_formula` result, so a fitted curve can be solved or
  searched straight away.

### Values between points

- `table.values_at(column, at={"year": [2001, 2003]})` estimates a column between the known
  points: `joined_by="straight lines"` (R `approx()`), `"smooth curve"` (natural cubic spline),
  `"curve without overshoot"` (PCHIP), `"steps"` or `"nearest"`, or `smoothness="auto"` for a
  smoothing spline (R `smooth.spline()`); in two or more directions (bilinear on a full grid,
  triangles or a thin-plate spline for scattered points). `outside=` says what happens beyond the
  known points.
- `table.map_of(column, across=["east", "north"])` fills an evenly spaced map, ready for a contour
  map or heatmap.
- `fill_empty_cells(with_the="curve between neighbours")` and `"curve without overshoot"`;
  `chart.lines(joined_by=...)` and `chart.smooth_line(method="spline")`.

### Distributions

- `sdata.distribution("normal", average=50, standard_deviation=10)` for 26 named distributions
  (R's parameters with plain names; R's own names work too) and any other SciPy distribution.
  Its words: `chance` (above=, below=, at_most=, at_least=, between=, or exactly a count),
  `density_at`, `percentile`, `cut_off`, `middle_range`, `average`, `median`,
  `standard_deviation`, `variance`, `summary`, `random_numbers`, `chart`, `table` and
  `parameters`. Each sentence prints the R call that gives the same answer.
- `table.fit_distribution` and `nums.fit_distribution` fit by maximum likelihood (as R
  `MASS::fitdistr`) and give back the fitted distribution; `table.compare_distributions` ranks
  several by AIC, with the goodness-of-fit statistics of R `fitdistrplus::gofstat()`.
- `table.compare_shape_to(column, "gamma")` checks any smooth shape: the Anderson-Darling test with
  a Monte Carlo p-value that allows for the fitting (seed 1). `"normal"` keeps Shapiro-Wilk.
  `samples=` (9999 by default) sets how many simulated samples are refitted. They are refitted
  all at once with the exact likelihood equations, so most shapes take a second or two (Weibull
  went from about a minute to under a second, with the same p-value); t, Cauchy and F are still
  refitted one by one, and a short note says so before a run expected to take more than 10 seconds.
- On charts: `chart.fit_distribution("gamma")` over a histogram or density, and
  `chart.qq_dots(column, distribution="gamma")`.

### Names from other tools

- Names that people bring from pandas, NumPy, SciPy, R, matplotlib and ggplot2 (`sdata.minimize`,
  `sdata.curve_fit`, `sdata.pnorm`, `table.groupby`, `table.merge`, `chart.hist`, `chart.axhline`
  and about 400 more) never run: each says "In simplydata this is ..." with the word to use.
  `sdata.help("minimize")` explains them too.

### Dictionary

- `docs/manual/simplydataDictionary.pdf`: every word A to Z (one entry per word, with a part for
  each object that has it, such as `fit_line` on tables and charts), each with its meaning, a short
  example, its main options, the names other tools use for it, related words and the page of the
  manual that explains it (a link that opens the manual there), plus the lesson that teaches it.
  Its last part, "Coming from another tool?", turns every name from other tools and every old name
  into the simplydata word. It is made from the code by `docs/make_dictionary.py`; building the
  manual (`python docs/make_manual.py`) builds the dictionary too, with the manual's page numbers,
  and a test fails if a word has no page or the pages come from an older manual.

### Lesson 21: working with a model

- `sdata.lesson(21)` "Working with a model: check it, compare it, predict with it": worked examples for
  `check_model`, `show_rows_that_pull`, `compare_models` and `add_predicted_column(interval=95,
  for_new_rows=True)`, then a partly worked task (the learner writes the last line), a task, a task to do
  from memory, and `model_averages_of` last, in an example and a task that need R and may be left out.
  The two tasks on these words that lesson 16 had move here, so lesson 16 keeps its own words.
- The 30 days teach it the day after the models day (day 16 of the Python track, day 23 of the beginner
  track); its words come back in the warm-ups about 3 and 7 days later, and the final test asks for
  `check_model` and `compare_models` from memory. In the Python track lessons 17 and 18 move one day on,
  fitting, finding and distributions share day 19, and values between points shares day 20 with the
  time-series lessons of v0.6.

### 30 days of simplydata

- `sdata.start_30_days(track="python")` starts a course of 30 days of about an hour each:
  `track="python"` for people who already write some Python (about two lessons a day, review days
  on days 7, 14, 21 and 28, then an eight-day project of their own), `track="beginner"` for people
  who have never programmed (three days of just enough Python first, then about one lesson a day
  and a small project). Both cover all the lessons and end with a final test from memory.
- `sdata.today()` shows the day to do next: a 5-minute warm-up of questions on earlier days
  (yesterday, about three days ago, about a week ago; review days mix the whole course), what to do
  (the lesson, the manual's sections and the words to look up) and a task to do without looking
  back. A missed day is never lost: `today()` carries on where you stopped, says so kindly if you
  have fallen behind the calendar, and `today(follow_calendar=True)` jumps to the calendar's day.
- `sdata.day(5)` shows any day (`sdata.day()` lists all 30 with ticks), `sdata.answers(5)` gives
  the warm-up answers and a worked answer to the task, and `sdata.next_day()` goes on now.
- The progress (track, start date and the date each day was opened) is kept only in a small file
  on your computer, `~/.simplydata/progress.json` (`SIMPLYDATA_PROGRESS_FILE` chooses another);
  nothing is sent anywhere.
- `docs/manual/simplydata_30_days.pdf`: the same days on paper, with a calendar to tick for each
  track, one page per day (warm-up questions with lines for the answers, the manual's page for each
  lesson, section and word, and the task) and the answers at the back. It is made by
  `docs/make_30_days.py` from the same source as `sdata.today()` (`simplydata/learn_days.py`), and
  building the manual builds it too. Every piece of code in the days runs in the tests.
- Lesson 1, `sdata.lesson()` and `sdata.help()` say that the 30 days exist; `sdata.help("course")`
  and `sdata.help("tutorial")` point to `start_30_days`.

### Not in this release

Robust (outlier-resistant) curve fitting, gradients given by hand, profile-likelihood intervals
for formula fits, mixtures and truncated distributions, distributions of several variables, and
slopes and areas under splines.

### Models

- `table.explain(column, using=[...])` explains one column from several others: a linear model
  by least squares (multiple regression), with `"a * b"` for an interaction and text columns as
  groups. `outcome="yes or no"` is logistic regression, `outcome="counts"` Poisson regression
  (`"counts (overdispersed)"` quasi-Poisson), `grouped_by=` a mixed model with a random intercept
  per group, and `empty_cells="multiple imputation"` fills empty cells 20 times and pools the
  answers with Rubin's rules.
- `table.add_predicted_column` adds what the model expects for each row.

### Patterns across columns

- `add_principal_components` and `principal_components_of` (PCA), `add_clusters` (k-means or
  hierarchical), `distances_between_rows` (Bray-Curtis, Euclidean, Jaccard, Manhattan),
  `add_nmds` (non-metric multidimensional scaling) and `compare_profiles` (PERMANOVA, with a
  check of the spread of each group).

### Survival

- `survival_over_time` (Kaplan-Meier), `compare_survival` (log-rank test), `explain_survival`
  (Cox model, with a proportional-hazards check) and `chart.survival_curves` (with confidence
  bands, censoring ticks and a number-at-risk table).

### Planning a study

- `sdata.how_many_needed` and `sdata.chance_to_find`: power analysis for the averages, counts and
  correlation tests.

### More tests and summaries

- `compare_spreads` (Levene's test centred on medians, Bartlett or Fligner-Killeen),
  `compare_each_pair(..., test="tukey")` (Tukey's honest significant difference),
  `compare_counts_to` (chi-square goodness of fit) and `compare_percent_to` (exact binomial test).
- `percentile_of`, `most_common_of`, and new `summary_of(show=...)` measures: geometric mean,
  skewness, kurtosis, coefficient of variation, median absolute deviation, trimmed average, most
  common value and any percentile.
- Formulas know `exp`, `sin`, `cos`, `tan`, `pi` and special functions: `erf`, `erfc`, `gamma`,
  `lgamma`, `digamma`, `beta` and `besselJ`.

### Charts

- `colour_scale` chooses the colours for numbers (heatmaps, contour maps, dots coloured by a
  number): named colour-blind-safe scales, your own colours, `middle=`, `log=True`, `steps=` and
  `between=`.
- `transparency=` on every chart type (also survival curves) and `thickness=` on lines.
- `tick_format_x` / `tick_format_y` (percent, thousands, decimals, scientific, dates), and
  `ticks_x(every=...)` / `ticks_y(how_many=...)` for tick spacing, also by year, month or week.
- Histogram options: `show="percent"` or `"density"`, `stacked=`, `steps=`, `cumulative=` and
  `bin_width=`.
- `line_with_slope` (for 1:1 lines), `qq_dots` (Q-Q plots), `cumulative_share` (ECDF) and
  `font_name`.

### Choosing parts by position

- Printed tables number their rows from 1 (`show`, `show_first_rows`, `show_last_rows`, `print`,
  notebooks), so the last row of a 54-row table is row 54; `show_rows_with_outliers` shows each row
  with its number in the whole table. Only the display changes: `as_pandas()` keeps pandas' own
  index.
- `table.keep_rows_by_position(10, to=20)` and `remove_rows_by_position`: rows by their place,
  counting from 1 with both ends included (rows 10 to 20 are 11 rows), `to="last"`, `step=` for every
  n-th row and a list such as `[1, 5, 9]` (as pandas `iloc` and Polars `slice`/`gather_every`).
  `keep_columns_by_position` and `remove_columns_by_position` do the same for columns and say which
  columns they were.
- `table.row(3)` gives one row as a dict, `table.cell_at(row=3, column="marks")` one cell, and
  `table.reverse_rows()` turns the table upside down.
- `keep_columns` and `remove_columns` take a run of names (`keep_columns("hours", to="height")`),
  `kind="number"` (or `"text"`, `"date"`, `"true/false"`), `starts_with=`, `ends_with=`, `contains=`
  and `pattern=`.
- `replace_values` takes the `keep_rows` conditions: `replace_values("marks", above=100,
  with_value=100)`.
- Numbers: `nums.keep_numbers_by_position(3, to=8)`, `remove_numbers_by_position`, and
  `nums.replace_numbers(-999, with_value=None)` or `replace_numbers(above=100, with_value=100)`.
- Grids: `keep_rows_by_position`, `keep_columns_by_position`, `remove_rows_by_position`,
  `remove_columns_by_position` (a block is two steps) and `grid.replace_numbers`. `grid.keep_numbers`
  explains why a grid cannot drop single numbers.
- `"last"` is a position everywhere, also in `nums.number_at`, `grid.row`, `grid.column` and
  `grid.number_at`.
- `table[...]`, `table.marks` and loops over a table explain the words to use instead;
  `iloc`, `iat`, `select_dtypes`, `clip`, `np.where` and other names point to the new words.
- Lesson 10 teaches choosing by position, with a task to do from memory.
- Not yet: setting one cell by position, positions of matching numbers (argwhere, argmax), clip as
  one word, random fractions and sampling with replacement, grid diagonals and flips, unions of
  column choices, nested columns.

### Also

- Example tables `school`, `meadow` and `trial`; lessons 16 to 20; the new words are also taught
  in lessons 3, 5, 6, 11, 12 and 14. Lessons 19 and 20 end with a task that asks you to recall
  the words without looking back.
- The optional extra `stats` (statsmodels), needed only for mixed models and multiple
  imputation.
- Panel letters on a page no longer cover the panel titles of a chart made with
  `one_chart_per`.
- `chart.all_dots` drawn over `boxes` or `violins` uses dark grey dots (or, in colour groups, a
  dark rim), so the dots no longer vanish into boxes of the same colour; `colour=` still wins.

## 0.1.0 (2026-11-14)

The first release: charts, tables, numbers and statistical tests in one small vocabulary.

### Charts

- About 70 words over matplotlib and seaborn: `bars`, `lines`, `dots`, `histogram`, `boxes`,
  `violins`, `heatmap`, `pie`, `error_bars`, `fit_line`, `smooth_line`, `density` and more.
- Titles, labels, legends, ranges, log scales, lines and shaded bands, notes with arrows,
  second y-axis, zoom insets, polar and 3D charts, animation.
- Panels: `sdata.grid(a, b, letters=True)` and `one_chart_per(down=, across=, per_row=)`.
- Months and weekdays in calendar order; `label_legend`, `names_on_dots`, `band`.
- Saving for journals: `chart.size(width=17, height=8, unit="cm")` (inches, cm, mm or pixels)
  gives a file of exactly that size, and `chart.save("figure.tif", resolution=600)` sets the dots
  per inch.
- Charts say how many rows with empty cells they left out; `chart.empty_cells()` shows where
  the gaps are.

### Tables

- Tables on pandas or Polars (through narwhals), with `undo()` and `start_again()`.
- Reading CSV, Excel, whole folders and web addresses; decimal commas and codes such as "NA";
  Word, SPSS and Stata files with the `files` extra.
- Choosing rows, including written conditions: `keep_rows("marks > 50 and class == 'A'")`.
  An empty cell never meets a condition.
- Cleaning: `remove_rows_with_empty_cells`, `fill_empty_cells` (also
  `with_the="line between neighbours"`), `add_is_empty_column`, outliers by Tukey's rule.
- Dates (`make_dates(order=)`, parts of dates, days between dates, `after=`/`before=`), text
  (split, join), rolling averages, previous values and changes, shares per group.
- Summaries: `average_of`, `summary_of`, totals per week, month or year (`every=`), cross
  tables and correlation tables.

### Numbers

- `sdata.numbers`, `sdata.number_grid` and `sdata.random_numbers` over NumPy, with plain words
  and `undo()`.

### Statistical tests

- `compare_averages` (Welch's t-test or Welch's ANOVA; rank tests on request),
  `compare_each_pair` (Holm-adjusted), `compare_before_after`, `compare_average_to`,
  `compare_counts` (chi-square, or Fisher's exact test), `compare_shape_to`,
  `fit_straight_line`, `fit_formula`, adjusted p-values.
- Effect sizes: Hedges' g, omega-squared, Cramér's V. Results checked against R 4.6.2.

### Learning

- `sdata.lesson(1)` to `sdata.lesson(15)`, `sdata.words()`, `sdata.help("word")`,
  `sdata.example()` tables (marks, weather, fruit, growth, island, shop), worked solutions.
- A cheat sheet (`docs/cheatsheet.md`) and a manual (`docs/manual/simplydata_manual.pdf`),
  both made from the code.
