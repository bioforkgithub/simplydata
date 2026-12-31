# What simplydata handles

The full lists behind the short summary in the [README](https://github.com/bioforkgithub/simplydata#what-simplydata-handles): how much
simplydata reduces the problem, every package it runs, what you can do task by task and field by field, the
thirty-eight lessons, and short examples by area. Tests (tests/test_readme_handles.py) check that the package
tables and the counts here match the code.

## How much simplydata reduces the problem

The functions of the packages underneath were counted on 2026-11-21 (approximate), and the packages on 2026-12-13;
simplydata's names and the code per task are counted again from the code with every change.

| | With the packages underneath | With simplydata |
|---|---|---|
| Names to learn | about 10,650 functions: about 5,460 in the Python packages (SciPy about 1,750, pandas 850, Polars 815, matplotlib 745, NumPy 660, statsmodels 545, seaborn 100; each package's public API) and about 5,190 in the R packages, with R's `stats` (R `getNamespaceExports`; before the community packages were added) | 1465 names: 772 commands and 693 options, about 92 % fewer |
| Packages and languages | 116 packages run by simplydata (25 Python, 91 R), plus 25 R ones that only check its answers, in Python and R | 1 package, in basic Python |
| Code per task | 8928 lines and 8202 function calls in the 1564 tasks of the manual's "same underneath" boxes (median 5 lines a task); this library code is the bare minimum, without the plain-sentence result or the checks | 4067 lines and 4426 calls (median 2 lines a task), about 54 % fewer lines; recount with `python validation/count_reduction.py` |
| Choosing the method | you choose, from the package's documentation | the recommended default, with its published basis: see [How simplydata chooses methods](how_simplydata_chooses.md) (you can also choose the method you want) |

## Packages underneath

Python packages:

| Package | What simplydata does with it | Needs |
|---|---|---|
| pandas | the tables behind `sdata.table`: reading files, choosing rows and columns, cleaning, grouping, joining and reshaping (`keep_rows_where`, `fill_empty_cells_in`, `join_with`, `gather_into_rows`); `table.as_pandas()` hands the table back | built in |
| Polars | the same table words on a fast engine for big data: `sdata.table(..., fast=True)`, `table.as_polars()`; some table words run on Polars for every table, so that pandas and Polars tables give one answer | built in |
| pyarrow | Parquet and Feather files (`sdata.table("file.parquet")`, `table.save("clean.parquet")`) and passing tables between Polars and pandas | built in |
| narwhals | lets every table word run on pandas or Polars alike | built in |
| NumPy | the number words: `sdata.number_list`, `sdata.number_grid`, `sdata.number_block` (any number of directions), maths in words (`take_log`, `turn_into_running_total`), random numbers, `numbers.as_numpy()` | built in |
| SciPy | tests (t-tests, ANOVA, rank tests, chi-square, Fisher, Kolmogorov-Smirnov, Shapiro-Wilk), 28 named distributions (with the GEV and generalised Pareto curves of extremes) and any other `scipy.stats` one (`sdata.distribution`), fitting and solving (`fit_formula`, `solve`, `find_where_smallest`), values between points (`find_values_at`, `make_map_of`), bootstrap intervals (`find_interval_of`), the average direction of directions or times of day (`find_average_direction_of`), distances and clusters, spectra, filters, peaks, the Hilbert envelope and the Fourier transform (`find_spectrum_of`, `add_filtered_column`, `find_each_peak_that`, `find_envelope`), linear systems (`sdata.system`) | built in |
| statsmodels (with its formula helper patsy) | models in `explain`: linear, logistic, Poisson, negative binomial, Gamma, ordered, multinomial, mixed models, GEE, robust regression, conditional logistic; tests of equations of the effects (`explain(test_whether=)`); added-variable and component-plus-residual pictures (`check_model_of(show="what each column adds")`, `"bends in each column"`); Welch's ANOVA, corrections for many tests, kappa, exact intervals of percents and rates (`find_rate_of`, `compare_to_truth`), PCA, lowess and STL (`add_trend_and_season`), power of regression and of two percents, multiple-imputation fits | built in |
| matplotlib | every chart's canvas (`sdata.chart`), pie, polar, contour, surface and 3D charts, titles, axes, legends, several charts on one page, `animate` | built in |
| seaborn | bars, lines, dots, histograms, boxes, violins, heatmaps, density curves, count bars and cumulative shares (`draw_bars`, `draw_lines`, `draw_boxes`, `draw_violins`, `draw_heatmap`, `draw_density`), with averages and error bars (`show="average", error="standard error"`) | built in |
| openpyxl | reading and saving Excel files (`sdata.table("file.xlsx", sheet="all")`, `table.save("clean.xlsx")`) | built in |
| python-docx, pyreadstat | reading tables from Word files (`table_number=`) and from SPSS and Stata files | [files] |
| Jinja2, lxml | saving a table as a LaTeX table (`table.save("table_1.tex")`, through pandas `to_latex`, which needs Jinja2) and reading the tables of a web page (`sdata.table("page.html")`, through pandas `read_html`, which needs lxml); both BSD-3-Clause | [files] |
| PyTables (tables), fastexcel | reading and saving HDF5 files (`sdata.table("store.h5", in_table="samples")`, `table.save("store.h5", in_table="samples")`, through pandas `read_hdf` and `to_hdf`, which need PyTables) and reading OpenDocument spreadsheets (`sdata.table("sheet.ods")`, through Polars `read_ods`, which needs fastexcel); BSD-3-Clause and MIT | [files] |
| DuckDB | SQL on a table or on files (`table.run_sql`, `sdata.run_sql`) and .duckdb database files, kept on this computer: no extensions, no web addresses | [sql] |
| xarray, h5netcdf, h5py | xarray lines up blocks of numbers by the names of their directions (`plate - blank`) and chooses by labels (`block.keep_where`); without it NumPy does the same job. h5netcdf and h5py read and write netCDF-4 files (`sdata.number_block("sst.nc")`, `block.save("out.nc")`, `sdata.show_whats_inside`) | [xarray] |
| SymPy | exact maths: `sdata.formula(...)` and its words, `sdata.solve(exactly=True)`, `find_area_under(exactly=True)`, `find_path_over_time(exactly=True)`, `numbers.show_as_fraction()` | [exact] |
| python-control | rise time, settling time and overshoot of `system.find_step_response()`; gain and phase margins of `system.find_frequency_response()` | [systems] |
| plotly | web pages you can point at: `chart.save("chart.html")` and `chart.show_in_web_page()` copy what matplotlib drew into a plotly figure, with plotly.js written inside the page, so it opens with no internet | [web] |
| matplotlib-venn | Venn diagrams of the values each group holds (`chart.draw_shared_circles("fruit", colour="shop")`, `venn2` and `venn3` on simplydata's own axes); MIT | [venn] |
| rpy2 | the bridge to R: runs the R package itself and brings the answer back; reads an R data frame saved in an .rds file with R's own readRDS (`sdata.table("results.rds")`). Open only .rds files you trust. R 4.4.0 or newer closes the known hole, and simplydata refuses older R. | [r] |

R packages that simplydata runs, where Python has no method of its own or none that gives R's answer (all need `[r]` and R):

| Package | What simplydata does with it | Needs |
|---|---|---|
| stats (comes with R) | k-means (`add_clusters`), smoothing splines (`draw_smooth_line(test_method="spline")`), the fixed-season STL and the running median, profile-likelihood intervals (`explain(interval_by="profile")`), exact Fisher tests of big tables, the Quade test, R's self-starting curves (`fit_curve(of_kind="logistic growth")`), Holt-Winters and ARIMA forecasts (`forecast`) | [r] |
| car, effectsize | ANOVA tables (`explain(table_of_tests="type 2")`), variance inflation factors (`check_model_of`), the best power of a model's leftovers (`find_best_power_of(using=)`); effect sizes with intervals (Hedges' g, omega-squared, partial eta-squared, Kendall's W, Cramer's V, standardised effects) | [r] |
| lme4, lmerTest, pbkrtest, performance | mixed models for numbers, yes/no and counts (`explain(grouped_by=, own_slope_for=, crossed_with=)`), Satterthwaite and Kenward-Roger degrees of freedom, each group's own level (`find_group_levels_of`), groups that pull the model (`show_rows_that_pull_model`), Nakagawa's R squared | [r] |
| emmeans, afex, nlme | model averages and their pairs, and their chart (`find_model_averages_of`, `with_picture=True`); repeated-measures ANOVA with the Greenhouse-Geisser or Huynh-Feldt correction (`compare_averages_of(matched_by=, test_method="huynh-feldt")`); generalised least squares with unequal spread or AR(1) neighbours (`explain(spread_changes_with=, neighbours_alike_in_order_of=)`) | [r] |
| MASS, nnet, betareg, pscl | negative binomial, ordered and multinomial models when R refits them; axes that separate groups, LDA (`add_axes_that_separate_groups`); beta regression for shares (`explain(outcome="shares")`); zero-inflated and hurdle counts (`outcome="counts with many zeros"`, `"counts in two steps"`) | [r] |
| WeightIt, MatchIt, cobalt, lmtest | groups made alike in other columns before they are compared: propensity scores, weighting and matching, with the balance table (`compare_balanced_groups_of`, `test_method="matching"`, `match_within=`), exact matching on the same values (`test_method="matching on same values"`, `match_exactly_on=`) | [r] |
| geepack, mgcv, sandwich, quantreg | GEE with rows in time order (`explain(effects="for the whole population", within_groups="in time order")`); smooth curves in a model, GAM (`explain(curve_for=)`); robust standard errors of GLMs (`robust_errors=True`); quantile regression (`explain(for_percentile=90)`) | [r] |
| mice, miceadds, glmnet, boot | pooling multiple imputation (`explain(empty_cells="multiple imputation")`, also `explain_survival` and, with miceadds, `find_correlation_between`); the lasso and elastic net (`find_columns_that_predict`); checking models on left-out rows (`compare_models(check_on_left_out_rows=True)`) | [r] |
| drc, segmented, smatr, mcr | dose-response curves and ED50 (`fit_dose_response`); lines that bend (`fit_line(with_bends=1)`); standardised major axis lines (`fit_line(test_method="standardised major axis")`); Deming and Passing-Bablok lines for comparing two methods (`fit_line(test_method="deming")`) | [r] |
| pwr, TOSTER, presize, gsDesign, powerSurvEpi, pwrss | sample size and power (`sdata.find_how_many_needed`, `sdata.find_chance_of_finding`) for ANOVA, chi-square, correlations, equivalence, interval width, survival (Schoenfeld, Freedman) and logistic regression | [r] |
| Exact, exact2x2, BSDA, nortest | Barnard's and Boschloo's tests (`compare_counts_of(test_method="barnard")`); the exact interval of McNemar's test; the z-test and the t-test from averages alone (`sdata.compare_averages`); the Lilliefors test (`compare_shape_to(test_method="lilliefors")`) | [r] |
| DescTools, rstatix, FSA, PMCMRplus, multcompView | intervals of medians, quantiles and percents; Scheffe, Games-Howell, Dunn's and Conover's pair tests (`compare_each_pair_of(test_method=)`), and Nemenyi's and Conover's after Friedman's test (`compare_each_pair_of(matched_by=, test_method="nemenyi")`); letters for groups that do not differ (`show="letters"`); Somers', Goodman-Kruskal and Lin's measures; Hartley's Fmax (`compare_spreads_of(test_method="biggest over smallest spread")`); the Brier score of chances, also chances made elsewhere (`compare_to_truth(show="how true the chances are")`, `check_model_of`) | [r] |
| ppcor, cocor, outliers, EnvStats | partial and semi-partial correlation (`find_correlation_between(allowing_for=)`, `taken_out_of=`); comparing two correlations (`compare_correlations`); Grubbs', Dixon's and Rosner's outlier tests (`show_rows_with_outliers(test_method="grubbs")`) | [r] |
| WRS2 | tests on 20 % trimmed averages: 3 or more groups (`compare_averages_of(based_on="trimmed averages")`, Wilcox's one-way ANOVA), each pair with intervals for all pairs at once (`compare_each_pair_of(based_on="trimmed averages")`) and before and after (`compare_before_and_after(based_on="trimmed averages")`, Yuen's paired test); two or three group columns (`t2way`, `t3way`), the same people in every group (`matched_by=`: `rmanova`, its pairs `rmmcp`), a mixed design (`bwtrim`), another column allowed for (`allowing_for=`: `ancova`) and bootstrap tests (`p_value_by="bootstrap"`: `yuenbt`, `t1waybt`, `ancboot`) | [r] |
| polycor | the correlation of the hidden bell-shaped scales behind ordered groups (`find_correlation_between(test_method="hidden bell curves")`: polychoric, tetrachoric, polyserial and biserial) | [r] |
| Rmisc | within-subject error bars of repeated measures (`chart.draw_error_bars("confidence interval", matched_by="name")`, `summarySEwithin`: Cousineau's normalising with Morey's correction) | [r] |
| MVN | several columns bell-shaped together (`compare_shape_to(["x1", "x2", "x3"], "normal")`: `hz` Henze-Zirkler, `mardia` skewness and kurtosis, `royston`) | [r] |
| epiR, pROC | Mantel-Haenszel risk ratios (`compare_risks(allowing_for=)`), attributable fractions (`compare_risks(show="attributable fractions")`), directly and indirectly standardised rates (`find_rate_of(standard_population=)`, `compare_rates(standard_rates=)`) and likelihood ratios of a diagnostic test (`compare_to_truth`); ROC curves, AUC and DeLong's test (`compare_to_truth`, `compare_accuracy`, `chart.draw_trade_off_curve`) | [r] |
| irr, icr, psych, BlandAltmanLeh | Fleiss' kappa p-value (irr), Krippendorff's alpha (icr, CRAN only) and the ICC (psych) of `find_agreement_between`; Cronbach's alpha (`find_reliability_of`); exploratory factor analysis with parallel analysis and the KMO (`find_hidden_factors_behind`); Bland-Altman limits (`find_limits_of_agreement`, `chart.draw_difference_dots`) | [r] |
| GPArotation, lavaan | the oblimin rotation of psych's factor analysis (`find_hidden_factors_behind`); confirmatory factor analysis and models with paths between hidden factors, with CFI, TLI, RMSEA and SRMR (`check_hidden_factors`) | [r] |
| survival, cmprsk, adjustedCurves, riskRegression, KMsurv, survRM2 | the Cox proportional-hazards check and Harrell's C, parametric survival models (`explain_survival(distribution="weibull")`), conditional logistic regression, Aalen-Johansen risks (`find_risk_over_time`); Gray's test and Fine-Gray models (`competing_with=`); adjusted survival curves (`find_survival_over_time(allowing_for=)`); life tables (`test_method="life table"`); restricted mean survival time (`compare_survival(average_time_up_to=)`) | [r] |
| metafor | meta-analysis (`combine_studies`): random and common effects, Hartung-Knapp, subgroups, meta-regression, Egger's and Peters' tests, trim and fill; `chart.draw_forest_plot`, `chart.draw_funnel_plot` | [r] |
| vegan | NMDS (`add_nmds`); PERMANOVA and its spread check, ANOSIM and SIMPER (`compare_profiles_of(test_method="anosim")`, `show="contributions"`); diversity: richness, Shannon, Simpson, Chao1, Hill numbers and rarefaction (`add_diversity_columns`, `chart.draw_richness_curves`); Aitchison and Hellinger distances; PCoA (`add_principal_coordinates`); RDA, db-RDA and CCA (`explain_profiles_of`); Mantel and Procrustes (`find_correlation_between_profiles`); correspondence analysis (`add_correspondence_axes`) | [r] |
| zCompositions, compositions | zeros replaced by estimated small values, then log ratios: clr, alr, ilr (`add_log_ratio_columns`) | [r] |
| cluster, ca | silhouette widths of clusters (`add_clusters(show="silhouette")`); multiple correspondence analysis of text columns (`add_correspondence_axes`) | [r] |
| circular | the Rayleigh test: is there a preferred direction, or are the directions spread evenly around the circle (`compare_shape_to(shape="even around the circle", full_turn=360)`), always with the units given | [r] |
| spdep, sf | Moran's I: are the values of nearby places alike, with 1 / distance or nearest-neighbour weights and a permutation p-value (`find_autocorrelation_of(x=, y=)`, `on_globe=True` for longitude and latitude) | [r] |
| gstat | the variogram and its fitted curve: range, nugget and sill (`find_variogram_of`, `chart.draw_variogram`) | [r] |
| extRemes | return levels with profile-likelihood intervals: GEV for yearly maxima, generalised Pareto above a threshold (`find_return_levels_of(once_in=[10, 100])`, `values_above=`); the extremal index; the threshold check (`chart.draw_threshold_check`) | [r] |
| qvalue | Storey's q-values and the local false discovery rate for many tests, such as genes (`add_adjusted_p_value_column(test_method="storey")`, `test_method="local fdr"`); from Bioconductor (in R: `install.packages("BiocManager")`, then install qvalue with it) | [r] |
| agricolae | design tables for experiments: every combination in random order, randomised blocks, latin squares and split plots (`sdata.make_design_table`) | [r] |
| blockrand | randomisation lists in random blocks, one list for each centre (`sdata.make_random_assignments`); CRAN only | [r] |
| survey | survey-weighted averages, totals, percentiles, percents, population counts, models and tests with strata, clusters and population sizes (`table.use_survey_design`) | [r] |
| BayesFactor | Bayes factors with credible intervals instead of p-values, for two averages, before and after, one average, a correlation and a table of counts (`test_method="bayesian"`, `prior_width=`) | [r] |
| rstanarm, rstan, posterior | Bayesian models and mixed models with their priors, credible intervals, R-hat and effective draws (`explain(test_method="bayesian")`), and the posterior and prior predictive checks (`check_model_of(test_method="bayesian")`, `show="prior check"`); rstanarm is large (about 400 MB with Stan) and comes ready-made for Windows, macOS and Linux (Posit's package manager) | [r] |
| trend, tseries, urca, forecast, changepoint, lomb | the Mann-Kendall test and Sen's slope (`find_trend_of`); ADF and KPSS tests (`check_steady_over_time`); forecasts and their check on held-back readings (`forecast`, `compare_forecasts_for`), with the ARIMA order chosen by auto.arima (`order="automatic"`); change points, and Pettitt's test of one change (`find_change_points_in(based_on="ranks")`); the Lomb-Scargle spectrum of uneven readings (`find_spectrum_of(test_method="lomb-scargle")`) | [r] |

R packages used only to check simplydata's answers, in the tests and the
[reliability study](https://github.com/bioforkgithub/simplydata/blob/main/validation/report.md); no word runs them,
so you never need them:

| Package | What the checks use it for |
|---|---|
| deming | a second check of the Deming line of `fit_line(test_method="deming")`, next to mcr |
| epitools | a second package for directly and indirectly standardised rates (`ageadjust.direct`, `ageadjust.indirect`) that `find_rate_of(standard_population=)` and `compare_rates(standard_rates=)` are checked against |
| AICcmodavg | the AICc table and Akaike weights that `compare_models(using=[[...], [...]])` is checked against |
| meta, metadat | a second meta-analysis package, and the published study data (BCG vaccine, passive smoking), that `combine_studies` is checked against |
| ismev, sp | the published data of Coles (2001: Port Pirie sea levels, daily rain) and the meuse soil samples that `find_return_levels_of`, `find_autocorrelation_of(x=, y=)` and `find_variogram_of` are checked against |
| carData | Blackmore and Davis's exercise data, on which `explain(grouped_by=, p_value_by="kenward-roger")` is checked against lmerTest and pbkrtest; Duncan's and the Canadian occupations (Duncan, Prestige), on which `explain(test_whether=)` and `check_model_of(show="what each column adds")`, `"bends in each column"` are checked against car |
| ape | a second Moran's I (`ape::Moran.I`) that `find_autocorrelation_of(x=, y=)` is checked against |
| gsignal, signal, pracma, control | the filter, envelope, peak and system answers that `frequency_filter`, `find_envelope`, `find_each_peak_that` and the `system` words are checked against (Octave-style `butter` and `hilbert`, `findpeaks`, and transfer functions; signal's `remez`, `blackman` and `filtfilt` for the FIR filters of `keep_each_frequency_that` and `add_filtered_column`) |
| Matrix | the matrix exponential (`Matrix::expm`) that `grid.take_matrix_exp()` is checked against |
| nleqslv, lpSolve, cubature | Broyden's method for a set of equations (`nleqslv`), the linear assignment problem (`lp.assign`) and adaptive cubature (`hcubature`) that the new `sdata.solve(test_method=)` values, `sdata.find_best_pairing` and `find_area_under(test_method="cubature")` are checked against |
| fitdistrplus, statmod, VGAM | the chi-square of counts against a fitted Poisson (`fitdistrplus::gofstat`) that `compare_counts_to(expected=)` is checked against, the Tweedie model (`statmod::tweedie`) of `explain(outcome="positive numbers or zero")`, and the generalised Poisson, truncated and negative binomial link models (`VGAM::vglm`) of `explain`'s new count outcomes and `link="negative binomial"` |
| goftest | the Anderson-Darling statistic of a fitted lognormal (`goftest::ad.test`) that `compare_shape_to(column, "lognormal")` is checked against |
| AER, alr4, HH, mediation | published data the reliability study reads from the installed package instead of storing a copy (NMES 1988, Galton's sweet peas, Heiberger & Robbins's survey counts, the JOBS II records; see [DATA_LICENSES.md](https://github.com/bioforkgithub/simplydata/blob/main/DATA_LICENSES.md)) |

Many printouts also name the R function that gives the same answer ("as R zoo::na.spline"); those are pointers for
R users, not packages simplydata needs.

## By task

| Task | What you can do | Example words |
|---|---|---|
| Reading and saving tables | read Excel (one sheet or all), CSV, TSV, Parquet, JSON, Word, SPSS and Stata files, compressed CSV, Feather, JSON lines, XML, SAS and database files (SQLite, DuckDB), R data frames saved in .rds files (with R), several files at once or a file on the web, with IDs such as 007 kept as typed; save as Excel, CSV, TSV, Parquet, JSON, Feather, Stata, HTML or a table of a database; SQL on a table or on files | `sdata.table("data/*.csv")`, `sdata.table("lab.csv", read_as_text=["sample_id"])`, `sdata.table("file.xlsx", sheet="all")`, `table.save("clean.xlsx")` |
| Looking and choosing | see the first rows and each column; keep or remove columns and rows by condition, position, random draw or biggest values (within each group too); keep or remove whole groups by a summary | `show_first_rows`, `describe_columns`, `keep_rows_where`, `keep_columns`, `keep_random_rows`, `keep_biggest_rows`, `keep_first_rows(2, for_each_group_in=...)`, `keep_groups_where` |
| Cleaning | turn text into numbers, dates or categories in an order, clean column names, fix spaces and case, replace values (in chosen rows too), round, show and remove duplicates, show or remove outliers, one value per cell | `turn_into_numbers`, `turn_into_dates`, `turn_into_categories`, `clean_column_names`, `remove_extra_spaces_in`, `replace_values_in`, `show_duplicate_rows`, `remove_duplicate_rows`, `show_rows_with_outliers`, `split_into_rows` |
| Empty cells (missing data) | count them, find which are empty together (patterns), map them, remove rows, remove rows or columns that are all empty, fill with a value, average, median, neighbour, a straight line or a smooth curve; fill missing dates; multiple imputation in a model, a Cox model or a correlation | `count_empty_cells_in`, `draw_map_of_empty_cells`, `fill_empty_cells_in(with_the="line between neighbours")`, `add_missing_dates`, `explain(empty_cells="multiple imputation")` |
| New columns, dates and text | groups from numbers, ranks, z-scores, parts of dates and text, rolling and running values, row numbers, a summary across the columns of a row, previous values and changes | `add_group_column`, `add_rank_column`, `add_z_score_column`, `add_column_with_part_of_date`, `split_column`, `add_rolling_column`, `add_running_column`, `add_row_number_column`, `add_row_summary_column`, `add_change_column` |
| Reshaping and joining | join two tables (keys with other names, checked for repeats, with a column saying where each row was found), keep or remove the rows found in another table, stack rows, turn columns into rows and back (combining repeats with show=), undo any step | `join_with`, `keep_rows_found_in`, `remove_rows_found_in`, `add_rows_from`, `gather_into_rows`, `spread_into_columns`, `undo`, `show_steps` |
| Summaries | counts, averages, medians, totals, percentiles, standard deviations (weighted too), intervals for any summary (bootstrap), correlations (Pearson, Spearman, Kendall, partial) and covariances; answers on a scale (Likert items) | `count_each`, `find_summary_of`, `find_percentile_of`, `find_interval_of`, `find_correlation_between` |
| Charts | bars, lines, dots, area, histograms, boxes, violins, heatmaps, pie, polar, contour, surface, 3D dots, bands, sticks, density, Q-Q dots, all pairs, survival and risk curves, forest and funnel plots, richness curves, cluster trees, variograms, threshold checks, compass charts, diverging bars of answers on a scale, spectra; lines, labels, axes, colours, legends, side by side, animation | `draw_bars`, `draw_boxes`, `draw_heatmap`, `draw_contour`, `draw_qq_dots`, `sdata.draw_all_pairs`, `draw_richness_curves`, `draw_cluster_tree`, `draw_one_chart_for_each_group_in`, `animate` |
| Comparing groups (tests) | two or more averages (Welch, Student, ANOVA, Yuen, Brunner-Munzel, rank tests), pairs of groups (Holm, Tukey, Games-Howell, Dunn, Dunnett, pairs of percents), before and after, repeated measures (Friedman with Nemenyi or Conover after it, repeated-measures ANOVA), spreads, shapes, counts (chi-square, Fisher, G-test, trend), percents, equivalence and non-inferiority, many tests at once (Holm, Benjamini-Hochberg, Storey's q-values); Bayes factors and credible intervals (`test_method="bayesian"`) | `compare_averages_of`, `compare_each_pair_of`, `compare_before_and_after`, `compare_matched_columns`, `compare_spreads_of`, `compare_counts_of`, `compare_percent_to`, `add_adjusted_p_value_column` |
| Relationships and models | linear, logistic, Poisson, negative binomial, Gamma, ordered, multinomial, beta, zero-inflated and hurdle models; mixed models and GEE; GAMs, splines, quantile and robust regression; GLS; interrupted time series; Bayesian models with their priors and predictive checks; model averages, checks, comparisons and the lasso | `explain(outcome="yes or no")`, `explain(grouped_by="school")`, `explain(curve_for="hours")`, `explain(for_percentile=90)`, `find_model_averages_of`, `check_model_of`, `compare_models`, `find_columns_that_predict` |
| Lines, curves and dose-response | straight lines (least squares, Theil-Sen, major axis, Deming, Passing-Bablok), lines that bend, polynomial and named curves (logistic growth, Michaelis-Menten, Gompertz ...), any formula, dose-response curves with ED50 | `fit_line`, `fit_line(with_bends=1)`, `fit_curve(of_kind="michaelis-menten")`, `fit_formula`, `fit_dose_response` |
| Counts, yes/no, risks and rates | risk difference, risk and odds ratios, number needed to treat, Mantel-Haenszel, attributable fractions; rates per 1000 person-days and rate ratios; age-standardised rates and observed / expected (SMR) | `compare_risks`, `find_rate_of`, `compare_rates` |
| Cause and effect from observational data | groups made alike by weighting or matching on the propensity score, with the balance table and the assumptions printed; mediation (how much of an effect goes through another column); the bioequivalence crossover | `compare_balanced_groups_of`, `explain(through=)`, `compare_averages_of(period=)` |
| Diagnostic tests | sensitivity, specificity, predictive values, likelihood ratios; ROC curves, AUC and the best cut-off; comparing two scores | `compare_to_truth`, `compare_accuracy`, `chart.draw_trade_off_curve` |
| Agreement and method comparison | kappa, ICC, Krippendorff's alpha, Lin's concordance, Bland-Altman limits, Cronbach's alpha | `find_agreement_between`, `find_limits_of_agreement`, `find_reliability_of`, `chart.draw_difference_dots` |
| Survival and competing risks | Kaplan-Meier curves and median times, log-rank tests, Cox models, parametric models, life tables, restricted mean time, competing risks (Aalen-Johansen, Gray, Fine-Gray), adjusted curves, delayed entry | `find_survival_over_time`, `compare_survival`, `explain_survival`, `find_risk_over_time`, `add_time_and_event_columns`, `draw_survival_curves` |
| Combining studies (meta-analysis) | combine counts, estimates, averages, rates or correlations; heterogeneity, prediction interval, subgroups, meta-regression, small-study effects | `combine_studies`, `draw_forest_plot`, `draw_funnel_plot` |
| Planning a study | sample size and power for averages, counts, percents, correlations, regression, survival, equivalence, interval width and clustered designs; power by simulation | `sdata.find_how_many_needed`, `sdata.find_chance_of_finding` |
| Planning an experiment and surveys | design tables (full factorial, randomised blocks, latin square, split plot), randomisation lists in random blocks for each centre, stratified random samples; survey-weighted averages, totals, percentiles, percents, population counts, models and tests (strata, clusters, population sizes) | `sdata.make_design_table`, `sdata.make_random_assignments`, `keep_random_rows(for_each_group_in=)`, `use_survey_design` |
| Distributions | 28 named distributions (normal to von Mises, GEV and generalised Pareto, binomial to hypergeometric) and any SciPy one: chances, percentiles, random numbers; fit one to a column and compare several by AIC | `sdata.distribution`, `find_chance_that_value`, `fit_distribution_to`, `compare_distributions_for` |
| Time series and forecasting | runs of dates, smoothing, trend tests and Sen's slope, trend and season split, autocorrelation, steadiness tests, change points, forecasts (with the ARIMA order chosen automatically) and their checks | `make_run_of_dates`, `add_smoothed_column`, `find_trend_of`, `add_trend_and_season`, `check_steady_over_time`, `find_change_points_in`, `forecast` |
| Signals, cycles and filters | peaks and dips, spectra (periodogram, Welch, Lomb-Scargle), spectrograms, low-, high- and band-pass and notch filters, envelopes, Fourier transforms, waves and windows, convolution | `find_each_peak_that`, `find_spectrum_of`, `draw_spectrum_over_time`, `add_filtered_column`, `find_envelope`, `take_fourier_transform`, `sdata.make_wave` |
| Systems | linear systems from a formula, poles and zeros or matrices; step, impulse and frequency responses, stability, margins, feedback | `sdata.system`, `find_step_response`, `find_frequency_response`, `check_if_stable`, `add_feedback` |
| Fitting, finding and solving | the lowest or highest point of a function, solutions of equations, values between known points, maps across two columns | `sdata.find_where_smallest`, `sdata.solve`, `find_values_at`, `make_map_of` |
| Patterns across many columns, communities and resistomes | principal components, clusters with silhouettes, distances (Bray-Curtis, Jaccard, Aitchison, Hellinger), diversity and rarefaction, log ratios, NMDS, PCoA, PERMANOVA, ANOSIM, SIMPER, RDA and CCA, Mantel and Procrustes, LDA, correspondence analysis | `add_principal_components`, `add_clusters`, `find_distances_between_rows`, `add_diversity_columns`, `add_log_ratio_columns`, `add_nmds`, `add_principal_coordinates`, `compare_profiles_of`, `explain_profiles_of`, `find_correlation_between_profiles`, `add_axes_that_separate_groups`, `add_correspondence_axes` |
| Hidden factors (questionnaires, test batteries) | how many hidden factors lie behind many columns and which columns go with which (parallel analysis, minres, oblimin); whether a model of hidden factors written down beforehand fits the data, and paths between factors | `find_hidden_factors_behind`, `check_hidden_factors` |
| Directions, places and extremes | the average direction of currents, winds or times of day, and the Rayleigh test; Moran's I for nearby places; variograms; return levels (the 100-year sea level) from yearly maxima or from values above a threshold, with profile-likelihood intervals, and the threshold check | `find_average_direction_of`, `compare_shape_to(shape="even around the circle")`, `find_autocorrelation_of(x=, y=)`, `find_variogram_of`, `find_return_levels_of`, `chart.draw_threshold_check` |
| Numbers and grids | lists and grids of numbers without a table: maths, choosing, sorting, filling, summaries | `sdata.number_list`, `numbers.find_average`, `sdata.number_grid`, `grid.swap_rows_and_columns` |
| Learning and citing | every word with an example, help for one word, lessons, the 30-day course, the packages to cite | `sdata.show_all_words`, `sdata.help`, `sdata.show_lesson`, `sdata.start_30_days`, `sdata.show_packages_used` |
| Coming next | an exercise book (being written), then circular (Circos-style) plots, geographic maps, networks and images, and a conda-forge package | planned |

## Across the sciences

| Field | Examples of what simplydata does |
|---|---|
| Biology and ecology | growth curves (`fit_curve(of_kind="logistic growth")`); thousands of genes tested at once, with Storey's q-values (`add_adjusted_p_value_column(test_method="storey")`, practice table "many_tests"); species diversity and rarefaction (`add_diversity_columns`, `chart.draw_richness_curves`); whether nearby plots are alike (Moran's I, `find_autocorrelation_of(x=, y=)`) and a variogram of it (`find_variogram_of`); animal headings and homing directions (`find_average_direction_of`, the Rayleigh test); species make-up of plots: Bray-Curtis distances, NMDS, PCoA, PERMANOVA, ANOSIM, SIMPER and RDA (`find_distances_between_rows`, `add_nmds`, `add_principal_coordinates`, `compare_profiles_of`, `explain_profiles_of`); clusters and principal components; allometric lines (`fit_line(test_method="standardised major axis")`); mixed models for plots within sites (`explain(grouped_by=)`); the log response ratio across studies (`combine_studies(show="ratios of averages")`) |
| Medicine and epidemiology, including antimicrobial resistance | resistome gene counts: diversity, log ratios and PCoA (`add_diversity_columns`, `add_log_ratio_columns`, `add_principal_coordinates`, practice table "resistome"); risk and odds ratios, number needed to treat (`compare_risks`); infections per 1000 patient-days by ward (`find_rate_of`, `compare_rates`); time to first ESBL carriage with discharge as a competing event (`find_risk_over_time`, practice table "admissions"); Kaplan-Meier, Cox and Fine-Gray models; diagnostic accuracy and ROC curves (`compare_to_truth`, `compare_accuracy`); matched case-control sets (`explain(matched_by=)`); an interrupted time series around a change in practice (`explain(changes_at=)`); meta-analysis (`combine_studies`); sample size for a trial (`find_how_many_needed(for_test="compare_survival")`); treated and untreated patients made alike before they are compared (`compare_balanced_groups_of`, practice table "job_training"); attributable fractions and age-standardised death rates (`compare_risks(show="attributable fractions")`, `find_rate_of(standard_population=)`, practice table "deaths_by_age"); bioequivalence of two formulations (`compare_averages_of(period=)`, practice table "drug_levels") |
| Physics and engineering | step and frequency responses, stability and margins of a system (`sdata.system`); filters, spectra, peaks and envelopes of a sensor signal (`add_filtered_column`, `find_spectrum_of`, `find_each_peak_that`); fitting any formula (`fit_formula`); solving equations (`sdata.solve`); calibration lines checked against NIST certified values |
| Chemistry | calibration lines (`fit_line`); enzyme kinetics (`fit_curve(of_kind="michaelis-menten")`); EC50 and LD50 from dose-response curves (`fit_dose_response`); comparing two measurement methods (`fit_line(test_method="passing-bablok")`, `find_limits_of_agreement`) |
| Earth and marine science | the average current or wind direction and the Rayleigh test (`find_average_direction_of`, `compare_shape_to(shape="even around the circle", full_turn=360)`, practice table "stations"); whether metals in sediment are alike at nearby stations (`find_autocorrelation_of(x=, y=, on_globe=True)`); variograms (`find_variogram_of`, `chart.draw_variogram`); the 100-year sea level from yearly maxima (`find_return_levels_of`, practice table "sea_levels", made up after the Port Pirie data; the real data are tested in the reliability study); how much temperature and salinity explain the make-up of samples (`explain_profiles_of`), and whether genes and water chemistry vary together (`find_correlation_between_profiles`); trends with the Mann-Kendall test and Sen's slope, seasonal too (`find_trend_of`); trend and season split (`add_trend_and_season`); jumps in nitrate at river stations (`find_change_points_in`); spectra of unevenly spaced readings (`find_spectrum_of(test_method="lomb-scargle")`); maps and contours from scattered points (`make_map_of`, `draw_contour`); forecasts (`forecast`); models with AR(1) neighbours (`explain(neighbours_alike_in_order_of=)`) |
| Climate and hydrology | return levels of rain, floods, storm surges and heat from yearly maxima or from every value above a threshold, with profile-likelihood intervals (`find_return_levels_of(values_above=30, sorted_by="date")`, practice table "rain"); choosing the threshold (`chart.draw_threshold_check`); the extremal index for values that come in runs; times of day and seasons on a circle (`find_average_direction_of(full_turn=24)`) |
| Social science and psychology | questionnaire reliability (`find_reliability_of`); hidden factors behind questionnaire items, explored and checked (`find_hidden_factors_behind`, `check_hidden_factors`); agreement between raters (`find_agreement_between`); ordered answers (`explain(outcome="ordered groups")`); subjects crossed with items (`explain(crossed_with=)`); repeated measures (`compare_averages_of(matched_by=)`, `compare_matched_columns`); adjusted group averages (`find_model_averages_of`); power for a planned study (`find_chance_of_finding`) |
| Education | pupils in classes in schools (`explain(grouped_by=["school", "class"])`); comparing classes (`compare_averages_of`, `compare_each_pair_of`); the course itself: lessons, the 30-day course and plain words for teaching charts, tables and statistics (`sdata.show_lesson`, `sdata.start_30_days`) |

## The lessons, one by one

There are thirty-eight short lessons. Lessons 1 to 8 teach charts, from your first chart to
animations. Lessons 9 to 12 teach tables: looking at your data, choosing rows and columns,
cleaning it, and summing it up. Lesson 13 teaches numbers (lists and grids of numbers), and
lesson 14 the statistical tests: is a difference real, and how big is it? Lesson 15 puts it
all together, from a question and a file to a figure with panels A and B and a saved table.
Lessons 16 to 22 go further: models (multiple, logistic, Poisson and mixed regression, multiple
imputation), patterns across many columns (PCA, clustering, Bray-Curtis distances, NMDS,
PERMANOVA), survival curves and Cox models, power analysis, fitting curves and formulas,
finding the smallest or biggest value and solving equations, distributions and chances,
values between the points you measured, working with a model (checking it, comparing two
models and predicting with an interval), and risks, diagnostic tests and agreement. Lessons 23 to 26 cover time series (dates, missing
days, time windows, smoothing and trend), forecasts checked on held-back months, cycles in a
recording (spectra, filters, peaks, and whether a series stays steady) and, optional, linear
systems (step and frequency responses, feedback). Lesson 27 goes beyond the average line: a model
that gives outliers less weight. Lesson 28 shows effects that depend on each other: the interaction picture
first, then comparisons within groups and against a control. Lesson 29 is more survival: dates turned
into time and event columns, survival at chosen times, and the chance of an event when another can come
first. Lesson 30 combines studies (a meta-analysis): the combined effect, how much the
studies differ, and the forest and funnel plots. Lessons 31 and 32 read a community or resistome table:
diversity at the same total count, then log ratios, PCoA and how much temperature and salinity explain. Lesson
33 follows a coastal station: the average direction of its currents, whether nearby stations have alike zinc
(Moran's I), and the 100-year sea level of a made-up coastal town. Lesson 34 plans an experiment and a
survey: a design table in randomised blocks, a randomisation list in random blocks for each hospital, and
a stratified random sample of made-up schools. Lesson 35 asks about cause and effect in observational
data: a job-training study made alike by weighting and by matching, with the balance table first, and how much of a
workshop's effect on depression went through job-search confidence (mediation). Lesson 36 gives Bayesian answers: a Bayes factor for two
wards, a credible interval for a change in pain, and a Bayesian model with its prior and its
predictive check. Lesson 37 tidies a messy file from a fjord cruise: IDs read as text, empty rows and
repeats removed, column names cleaned, samples matched to lab results and stations, and work group by
group. Lesson 38 is exact maths step by step (with the extra `simplydata[exact]`): formulas with letters,
equations, exact answers against decimals, angles in degrees, and what a slope and an area mean. Each
lesson has an example you can run, says what every line does, explains the idea behind it
(average or median, standard deviation or standard error, p-values) and ends with a small task
to try yourself.

## Short examples by area

Tables, charts and numbers are separate objects, as in pandas, Polars, NumPy and matplotlib:
one cleaned table can feed many charts, and charts go side by side with
`sdata.put_in_rows_and_columns(a, b, with_letters=True)` (panels A, B, C ... as in papers).

### Tables

Plain words for looking at data, cleaning it and summing it up, on pandas or Polars:

```python
table = sdata.table(sdata.get_example("marks"))                # or sdata.table("marks.csv", separator=",")
table.keep_rows_where("marks", is_above=50)
table.sort_by("marks", biggest_first=True)
table.find_average_of("marks", for_each_group_in="class")      # says the answer in a sentence
table.compare_averages_of("marks", for_each_group_in="class")  # real difference, or chance?
table.undo()                                                   # take the last step back
table.save("good_marks.xlsx")
chart = table.start_chart()                                    # draw it
```

### Numbers

Plain words over NumPy for lists and grids of numbers:

```python
numbers = sdata.number_list([12, 15, 9, 20, 14])
bigger = numbers * 2                        # symbols make new numbers
numbers.keep_each_number_that(is_above=10)  # words change the numbers you have ...
numbers.undo()                              # ... and can be taken back
numbers.find_average()
grid = sdata.number_grid([[3, 5, 2], [8, 6, 4]])
grid.find_total(in_each="row")
```

### Choosing parts

Rows, columns and numbers by their place, counting from 0 as in Python and the printed row numbers,
with both ends included:

```python
table = sdata.table(sdata.get_example("marks"))
table.keep_rows_by_position(9, to=19)                                 # rows 9 to 19, both ends included
table.keep_rows_by_position(0, step=2)                                 # every 2nd row
table.keep_columns("hours", to="height")                               # a run of columns by name
table.keep_columns(of_kind="number")                                   # every number column
table.get_cell_at(row=2, column="marks")                               # one cell
table.replace_values_in("marks", is_above=90, with_value=90)
grid = sdata.number_list(1, to=24).make_number_grid(columns=6)
grid.keep_rows_by_position(1, to=2).keep_columns_by_position(0, to=2)  # a block
```

### More statistics

Models, patterns across many columns, survival and planning a study, each checked against R:

```python
school = sdata.table(sdata.get_example("school"))
school.explain("marks", using=["hours", "sleep", "breakfast"])  # multiple regression
school.explain("passed", using=["hours"], outcome="yes or no")  # logistic regression
school.explain("marks", using=["hours"], grouped_by="school")   # mixed model

meadow = sdata.table(sdata.get_example("meadow"))
meadow.add_principal_components(how_many=2)                     # PCA
meadow.add_nmds(measure="bray-curtis")                          # NMDS map
meadow.compare_profiles_of(for_each_group_in="grazed")          # PERMANOVA

trial = sdata.table(sdata.get_example("trial"))
trial.compare_survival(time="days", event="died", for_each_group_in="treatment") # log-rank test
trial.compare_risks("died", for_each_group_in="treatment", against="usual care") # risk ratio, NNT
sdata.find_how_many_needed(effect_size=0.5)                     # power analysis

clinic = sdata.table(sdata.get_example("clinic"))
clinic.compare_to_truth("rapid_test", truth="infected")         # sensitivity, specificity
clinic.compare_to_truth("crp", truth="infected")                # ROC curve, AUC
```

### Fitting, finding and distributions

Fit a line, a curve or your own formula; find the best value; solve an equation; ask a
distribution for chances; estimate values between the points you measured:

```python
growth = sdata.table(sdata.get_example("growth"))
growth.fit_formula("population = a * exp(b * (year - 2000))", for_each_group_in="country")  # as R nls()
growth.find_values_at("population", at={"year": [2001, 2011]}, for_each_group_in="country")      # as R approx()

sdata.find_where_smallest("x**2 - 4*x + 1", between=[0, 5])                                 # -3, at x = 2 (as R optimize())
sdata.solve("x**3 - 2*x = 5", between=[0, 3])                                               # x = 2.09455 (as R uniroot())

distribution = sdata.distribution("normal", average=50, standard_deviation=10)
distribution.find_chance_that_value(is_above=80)                                            # 0.135 %, and the R call: pnorm(...)
school = sdata.table(sdata.get_example("school"))
school.compare_distributions_for("days_absent", distributions=("poisson", "negative binomial"))
```

Coming from another tool? Its names point to the simplydata word and never run:
`sdata.minimize` says "In simplydata this is sdata.find_where_smallest(...)", `table.groupby` points to
`for_each_group_in=`, `chart.hist` to `chart.draw_histogram`.
