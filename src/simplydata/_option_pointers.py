"""Option names from other tools (R, pandas, NumPy, SciPy, statsmodels, matplotlib, seaborn) that have a simplydata
option: they never run, they stop with "In simplydata this is ...".

The pointer sweep (2026-11-30) replicated the user guides of those packages and found that their option names were
refused with the bare option list, or with a "Did you mean" that points the wrong way (chains= -> changes_at=,
var_equal= -> nothing). @friendly's pointers= holds the option names of one word; this list holds the ones that
several words share, and the R option names of the statistics words.

OPTION_POINTERS[name] is a list of (words, needs, text): the first entry whose words (None: any word) holds the word
called, and whose options needs= the word has, gives the pointer. text is said as "In simplydata this is <text>.".
An entry that names a simplydata option names it in needs=, so a word without that
option never gets a pointer to it (tests/test_pointer_sweep.py checks every entry against the words).
"""

from __future__ import annotations

_STATS_AVERAGES = ("compare_averages_of", "compare_average_to", "compare_before_and_after", "compare_each_pair_of")
_POWER = ("find_how_many_needed", "find_chance_of_finding")
# the chart's drawing words (and sdata.chart), where a matplotlib or seaborn option is a step of its own
_DRAW = ("chart", "draw_lines", "draw_dots", "draw_bars", "draw_histogram", "draw_density", "draw_boxes",
         "draw_violins", "draw_count_bars", "draw_all_dots", "draw_area", "draw_heatmap", "draw_all_pairs",
         "draw_cumulative_share")
_CHART_TEXT = _DRAW + ("write_title_on_top", "label_x", "label_y", "write_note")

OPTION_POINTERS = {
    # ---------------------------------------------------------------- R and SciPy: the tests
    "var_equal": [(("compare_averages_of",), ("test_method",),
                   'test_method="student" (R var.equal = TRUE); the default is Welch\'s test, which does not assume '
                   'equal spreads')],
    "equal_var": [(("compare_averages_of",), ("test_method",),
                   'test_method="student" (SciPy equal_var=True); the default is Welch\'s test')],
    "mu": [(("compare_average_to",), ("value",), 'value=, the average to compare with: .compare_average_to("marks", '
                                                  "value=60) (R mu = 60)")],
    "paired": [(("compare_averages_of",), ("matched_by",),
                'matched_by="id" when each row is one measurement of a person named in an "id" column, or '
                'table.compare_before_and_after("before", "after") for two columns side by side (R paired = TRUE)')],
    "p_adjust": [(("compare_each_pair_of",), (),
                  "Holm's correction, always used and named in the printout (R p.adjust.method = \"holm\"); "
                  'test_method="tukey" gives Tukey\'s intervals, and table.add_adjusted_p_value_column(..., '
                  'test_method="benjamini-hochberg") adjusts a column of p-values another way')],
    "p_adjust_method": [(("compare_each_pair_of",), (), "Holm's correction, always used and named in the printout; "
                         'table.add_adjusted_p_value_column(..., test_method="benjamini-hochberg") adjusts a column '
                         "of p-values another way")],
    "method": [(("compare_each_pair_of",), ("test_method",),
                'test_method= for the pairs test ("tukey", "dunn", "games-howell" ...); the p-values are always '
                "adjusted with Holm's method (R p.adjust.method = \"holm\")")],
    "blocks": [(("compare_each_pair_of", "compare_averages_of"), ("matched_by",),
                'matched_by="block": the column that names the block (R friedman.test(y, groups, blocks))')],
    "sigma_x": [(("compare_average_to",), ("standard_deviation",),
                 'standard_deviation=6 with test_method="z" (R BSDA z.test(sigma.x = 6))')],
    "sigma": [(("compare_average_to",), ("standard_deviation",),
               'standard_deviation=6 with test_method="z" (the known standard deviation)')],
    "eqb": [(("compare_averages_of", "compare_average_to", "compare_before_and_after"), ("same_within",),
             "same_within=[-1, 1], the equivalence bounds (R TOSTER eqb = 1)")],
    "alternative": [(_POWER, ("sides",), 'sides=1 for a one-sided test (R alternative = "greater"); sides=2 is the '
                                         "default")],
    # ---------------------------------------------------------------- R and statsmodels: models
    "family": [(("explain",), ("outcome",),
                'outcome=: outcome="yes or no" (family = binomial), outcome="counts" (poisson), outcome="shares" '
                "(beta); for example .explain(\"passed\", using=[\"hours\"], outcome=\"yes or no\")")],
    "random": [(("explain",), ("grouped_by", "own_slope_for"),
                'grouped_by="Subject" for (1 | Subject), and own_slope_for="age" too for (age | Subject)')],
    "groups": [(("explain",), ("grouped_by",), 'grouped_by="flask", the column that names the groups '
                                               "(statsmodels mixedlm groups=)")],
    "id": [(("explain",), ("grouped_by",), 'grouped_by="id", the column that names each person (R geepack id=); '
                                           'add effects="for the whole population" for GEE')],
    "re_formula": [(("explain",), ("own_slope_for",), 'own_slope_for="hour": each group gets its own slope for hour '
                                                      '(statsmodels re_formula="~hour")')],
    "corstr": [(("explain",), ("within_groups",), 'within_groups="alike" (exchangeable, the default), "in time order" '
                                                  '(ar1), "independent" or "each pair its own" (unstructured), with '
                                                  'effects="for the whole population"')],
    "cov_struct": [(("explain",), ("within_groups",), 'within_groups="alike" (Exchangeable, the default), '
                                                      '"in time order" (Autoregressive), "independent", "each pair its '
                                                      'own" (Unstructured) or "by gap in time" (Stationary, '
                                                      'rows_back= its max_lag); grouped_by=["school", "class"] for '
                                                      'Nested')],
    # statsmodels batch 7 (approved by Manish 2026-12-03, 7.2): Stationary(max_lag=) is rows_back=
    "max_lag": [(("explain",), ("rows_back",), 'rows_back=2 with within_groups="by gap in time" (statsmodels '
                                               'Stationary(max_lag=2): each gap up to 2 rows its own correlation)')],
    # the statsmodels checks of batches 6 and 7: the parents' option names of the new jobs
    "dep_data": [(("explain",), ("grouped_by",), 'grouped_by=["school", "class"] with effects="for the whole '
                                                 'population" (statsmodels GEE Nested with dep_data= the class)')],
    "margin": [(("compare_percent_to",), ("same_within",), 'same_within=10, the margin in percentage points either way '
                                                           "(statsmodels binom_tost(count, nobs, low, upp))")],
    "low": [(("compare_percent_to",), ("same_within",), 'same_within=[-10, 10] with percent=50 for low=0.4 and upp=0.6 '
                                                        "(statsmodels binom_tost)")],
    "upp": [(("compare_percent_to",), ("same_within",), 'same_within=[-10, 10] with percent=50 for low=0.4 and upp=0.6 '
                                                        "(statsmodels binom_tost)")],
    "prop_var": [(("compare_percent_to",), ("p_value_by",), 'p_value_by="formula", the z-test with the variance at the '
                                                            "percent tested (statsmodels proportions_ztest(prop_var=))")],
    "correlation": [(("explain",), ("within_groups",),
                     'within_groups="in time order" with effects="for the whole population" for rows alike in time '
                     "order (nlme corAR1 is not offered for mixed models)")],
    "typ": [(("explain",), ("table_of_tests",), 'table_of_tests="type 2" (statsmodels anova_lm(typ=2)), or "type 3"')],
    "q": [(("explain",), ("for_percentile",), "for_percentile=50 (statsmodels QuantReg q=0.5 is the 50th percentile)")],
    "tau": [(("explain",), ("for_percentile",), "for_percentile=50 (R quantreg tau = 0.5 is the 50th percentile)"),
            (("compare_survival", "find_survival_over_time"), ("average_time_up_to",),
             "average_time_up_to=10, the restricted mean survival time up to 10 (R survRM2 tau = 10)")],
    "missing": [(("explain",), ("empty_cells",), 'empty_cells="leave out" (the default: rows with an empty cell are '
                                                 'left out and counted; statsmodels missing="drop")')],
    "na_action": [(("explain",), ("empty_cells",), 'empty_cells="leave out" (the default, as R na.omit)')],
    "exposure": [(("explain",), ("time",), 'time="patient_days": the time each row was watched (statsmodels '
                                           "exposure=, or offset = log of it)")],
    "offset": [(("explain",), ("time",), 'time="patient_days": give the time itself, not its log (statsmodels '
                                         "offset=np.log(...))")],
    "disp": [(None, (), "nothing printed while fitting; to hide the answer sentences too, write "
                        "with sdata.hide_answer_lines(): before the step")],
    "cencode": [(None, ("value",), "value= for the code of the event (and competing_with= for a competing one); "
                                   "every other code counts as censored")],
    "times": [(("find_survival_over_time", "find_risk_over_time"), ("at_time_points",),
               "at_time_points=[180, 365] (R summary(fit, times = ...))")],
    "fct": [(("fit_dose_response",), ("of_kind",),
             'of_kind="3 parameter log-logistic" (R drc LL.3()); the default is the 4 parameter log-logistic (LL.4)')],
    "psi": [(("fit_line",), ("with_bends",), "with_bends=1 for one bend (R segmented psi=)")],
    "error_ratio": [(("fit_line",), ("y_error_over_x_error",),
                     'y_error_over_x_error=1 with test_method="deming" (R mcr error.ratio is the x errors over the '
                     "y errors: give its inverse)")],
    "n_factor": [(("find_hidden_factors_behind",), ("how_many",), "how_many=2 (statsmodels Factor n_factor=2)")],
    "n_factors": [(("find_hidden_factors_behind",), ("how_many",), "how_many=2")],
    "nfactors": [(("find_hidden_factors_behind",), ("how_many",), "how_many=2 (R psych nfactors = 2)")],
    "standardize": [(("find_principal_components_of",), ("same_scale",), "same_scale=False (statsmodels "
                                                                         "standardize=False)")],
    "scale": [(("find_principal_components_of",), ("same_scale",), "same_scale=True (R prcomp scale. = TRUE)")],
    # ---------------------------------------------------------------- habits batch (2026-11-30): options a model or
    # test fixes for you; each pointer says what simplydata does instead (checked against the code)
    "REML": [(("explain",), ("grouped_by",),
              "nothing to set: explain() fits a mixed model by REML (R lmer's default, REML = TRUE), and "
              "table.compare_models(...) refits mixed models by maximum likelihood to compare them, as R anova() "
              "does")],
    "reml": [(("explain",), ("grouped_by",),
              "nothing to set: explain() fits a mixed model by REML (statsmodels reml=True), and "
              "table.compare_models(...) refits mixed models by maximum likelihood to compare them")],
    # book gaps, batch E2: R car::linearHypothesis(hypothesis.matrix =, rhs =) and statsmodels f_test(r_matrix=)
    "hypothesis": [(("explain",), ("test_whether",), 'test_whether="hours = sleep" (R car::linearHypothesis(); '
                                                     'statsmodels f_test()), or a list tested together')],
    "hypothesis_matrix": [(("explain",), ("test_whether",), 'test_whether="hours = sleep" (R car::linearHypothesis(); '
                                                            "write the equations, not the matrix)")],
    "r_matrix": [(("explain",), ("test_whether",), 'test_whether="hours = sleep" (statsmodels f_test(r_matrix=); '
                                                   "write the equations, not the matrix)")],
    # book gaps, batch E3: MatchIt's exact= is match_exactly_on= (or the value "matching on same values")
    "exact": [(("compare_balanced_groups_of",), ("match_exactly_on",),
               'match_exactly_on=["race", "married"] with test_method="matching" (R MatchIt exact = ~ race + married), '
               'or test_method="matching on same values" to match every allowing_for= column exactly (method = '
               '"exact")')],
    "ddf": [(("explain",), ("p_value_by",), 'p_value_by="satterthwaite" (R lmerTest ddf = "Satterthwaite") or '
                                            'p_value_by="kenward-roger" (ddf = "Kenward-Roger", with pbkrtest)')],
    "correction": [(("compare_averages_of",), ("matched_by",),
                    "with matched_by= the repeated groups get the Greenhouse-Geisser correction (afex correction = "
                    '"GG"), or test_method="huynh-feldt" for the Huynh-Feldt correction (correction = "HF")'),
                   (("compare_counts_of",), ("test_method",),
                    "nothing to set: a 2 x 2 table gets Yates' correction, as R chisq.test() does; "
                    'test_method="g" (G-test) or test_method="fisher" gives another test'),
                   (("add_principal_coordinates",), ("measure",),
                    "nothing to set: no correction for negative eigenvalues is offered; the printout says how many "
                    'there are, and measure="aitchison" gives none')],
    "m": [(("explain",), ("empty_cells",), 'empty_cells="multiple imputation", which always fills the empty cells in '
                                           "20 times (R mice m = 20)")],
    "n_imputations": [(("explain",), ("empty_cells",), 'empty_cells="multiple imputation", which always fills the '
                                                       "empty cells in 20 times")],
    "ties": [(("explain_survival",), (), "nothing to set: Efron's method for tied times, always (R coxph's default, "
                                         'ties = "efron")')],
    "it": [(("add_smoothed_column",), (), "nothing to set: LOWESS always takes 3 robustness steps (R lowess iter = 3, "
                                          "statsmodels it=3)")],
    "iter": [(("explain",), ("test_method",),
              "nothing to set: the Bayesian fit always runs 4 chains of 2000 iterations (rstanarm's default); "
              "with_seed= fixes the draws")],
    "chains": [(("explain",), ("test_method",),
                "nothing to set: the Bayesian fit always runs 4 chains of 2000 iterations (rstanarm's default); "
                "with_seed= fixes the draws")],
    "adjust": [(("find_model_averages_of",), ("comparing",),
                "nothing to set: each pair of groups gets Tukey's adjustment (emmeans' default for pairs), named in "
                "the printout; table.add_adjusted_p_value_column(...) adjusts a column of p-values another way")],
    # ---------------------------------------------------------------- R: agreement, risks, power and plans
    "levels": [(("compare_to_truth",), ("positive",), 'positive="Poor", the value of truth= that counts as having it '
                                                      "(R pROC levels =)")],
    "direction": [(("compare_to_truth",), ("positive_when",), 'positive_when="above" or "below" the cut-off (R pROC '
                                                              'direction = "<")')],
    "group1": [(("find_limits_of_agreement",), ("first", "second"), 'first="meter_a", second="meter_b"')],
    "group2": [(("find_limits_of_agreement",), ("first", "second"), 'first="meter_a", second="meter_b"')],
    "model": [(("find_agreement_between",), ("raters",), 'raters="a sample" (R irr model = "twoway") or "different per '
                                                    'row" ("oneway")')],
    "type": [(("find_agreement_between",), ("checking_for",), 'checking_for="consistency" (R irr type = "consistency")'),
             (_POWER, ("for_test",), 'for_test="compare_before_and_after" (type = "paired") or "compare_average_to" '
                                     '(type = "one.sample")'),
             (("remove_trend",), ("test_method",), 'test_method="straight line" (SciPy type="linear") or "average" '
                                                   '(type="constant")'),
             (("take_cosine_transform",), ("kind",), 'kind="cosine", which is the type-2 transform (SciPy type=2)')],
    "counts": [(("compare_risks",), ("events", "out_of"), "events=[13, 5], out_of=[2176, 3354]: the events and "
                                                          "the totals of each group")],
    "d": [(_POWER, ("effect_size",), "effect_size=0.5 (R pwr d = 0.5)")],
    "sig_level": [(_POWER, ("significance",), "significance=0.05")],
    "alpha": [(_POWER, ("significance",), "significance=0.05 (statsmodels alpha=0.05)"),
              (("find_columns_that_predict",), ("test_method",), 'test_method="elastic net" (glmnet alpha = 0.5); the '
                                                                 "default is the lasso (alpha = 1)"),
              (None, ("transparency",), "transparency=0.7: how much you see through (alpha=0.3 is "
                                        "transparency=0.7)")],
    "n": [(("find_chance_of_finding",), ("values_per_group",), "values_per_group=30 (R pwr n = 30)")],
    "nobs1": [(("find_chance_of_finding",), ("values_per_group",), "values_per_group=64 (statsmodels nobs1=64)")],
    "nobs": [(("find_chance_of_finding",), ("values_per_group",), "values_per_group=64")],
    "df": [(_POWER, ("groups",), "groups=3, the number of groups (R pwr df = groups - 1)")],
    "trt": [(("make_design_table",), ("factors",), 'factors={"treatment": ["A", "B", "C", "D"]}')],
    "r": [(("make_design_table",), ("repeats",), "repeats=4 (R agricolae r = 4)")],
    "seed": [(("make_design_table",), ("with_seed",), "with_seed=42")],
    "num_levels": [(("make_random_assignments",), ("groups",), 'groups=["A", "B"]')],
    "block_sizes": [(("make_random_assignments",), ("in_blocks_of",), "in_blocks_of=[2, 4], the sizes of the blocks")],
    # ---------------------------------------------------------------- R vegan, spatial and time series
    "index": [(("add_diversity_columns",), ("show",), 'show="simpson" (R vegan diversity(index = "simpson"))')],
    "trymax": [(("add_nmds",), ("tries",), "tries=50 (R vegan trymax = 50)")],
    "distance": [(("add_nmds", "compare_profiles_of", "find_correlation_between_profiles", "explain_profiles_of"),
                  ("measure",), 'measure="jaccard" (R vegan distance =)')],
    "binary": [(("find_distances_between_rows",), ("measure",), 'measure="jaccard" or "sorensen", the measures for '
                                                                "present or absent")],
    "condition": [(("explain_profiles_of",), ("allowing_for",), 'allowing_for="Moisture" (R vegan Condition())')],
    "longlat": [(("find_autocorrelation_of",), ("on_globe",), "on_globe=True (R spdep longlat = TRUE)")],
    "k": [(("add_nmds",), ("dimensions",), "dimensions=3 (R vegan metaMDS k = 3)"),
          (("add_principal_coordinates",), ("how_many",), "how_many=3 (R cmdscale k = 3)"),
          (("find_autocorrelation_of",), ("nearest",), "nearest=8 (R spdep knearneigh k = 8)")],
    "dist": [(("explain_survival",), ("distribution",), 'distribution="weibull" (R survreg dist = "weibull")')],
    "locations": [(("find_variogram_of",), ("x", "y"), 'x="x", y="y": the two columns of the places')],
    "h": [(("forecast",), ("steps_ahead",), "steps_ahead=24 (R forecast h = 24)")],
    "period": [(("add_trend_and_season",), ("repeats_every",), "repeats_every=12 (statsmodels period=12)")],
    "regression": [(("check_steady_over_time",), ("around",), 'around="straight line" (statsmodels regression="ct") '
                                                              'or around="level" ("c")')],
    "smoothing_level": [(("add_smoothed_column",), ("newest_weight",), "newest_weight=0.3 (statsmodels "
                                                                       "smoothing_level=0.3)")],
    "frac": [(("add_smoothed_column",), ("smoothness",), 'smoothness=0.3 with test_method="lowess" (statsmodels '
                                                         "lowess frac=0.3)")],
    # ---------------------------------------------------------------- NumPy and SciPy
    "axis": [(None, ("in_each",), 'in_each="column" (NumPy axis=0) or in_each="row" (axis=1)')],
    # reflex sweep (2026-12-02): block summaries take over= a named direction; a grid's rows and columns are in_each=
    "over": [(("find_average", "find_median", "find_total", "find_smallest", "find_biggest",
               "find_standard_deviation", "find_percentile"), ("in_each",),
              'in_each="column" for one answer per column (NumPy axis=0) or in_each="row" for one per row (axis=1)')],
    "delimiter": [(None, ("separator",), 'separator=";"')],
    "sep": [(None, ("separator",), 'separator=";"')],
    "comments": [(None, ("skip_lines_starting_with",), 'skip_lines_starting_with="#"')],
    "args": [(None, ("known",), 'known={"a": 2, "b": 1}: the values of the other letters')],
    "bounds": [(("find_where_smallest", "find_where_biggest"), ("between",),
                'between={"x": [0, 1], "y": [-0.5, 2]} (or between=[4, 7] for one letter)')],
    "how": [(("make_pair_table_with",), ("by_adding",), "by_adding=True (or by_subtracting=, by_dividing=)")],
    "kind": [(("make_pair_table_with",), ("by_adding",), "by_adding=True (or by_subtracting=, by_dividing=)"),
             (("find_values_at",), ("joined_by",), 'joined_by="smooth curve" (or "straight lines", "steps", '
                                                   '"nearest")'),
             (("draw_histogram",), (), 'chart.draw_density(x="flipper_length_mm") for kind="kde", a word of its own'),
             # real-chains names (approved by Manish 2026-11-30)
             (("draw_boxes",), ("drawn_as",), 'drawn_as="boxes in boxes" for seaborn kind="boxen"'),
             (("draw_all_pairs",), ("with_fit_lines",), 'with_fit_lines=True for seaborn pairplot kind="reg"')],
    "mode": [(("convolve_with",), ("keep",), 'keep="same" (NumPy mode="same"), "all" or "valid"')],
    "order": [(("frequency_filter", "keep_each_frequency_that"), ("steepness",), "steepness=4 (SciPy order N=4)"),
              (("fit_line",), (), 'chart.fit_curve(of_degree=2) for a curve (seaborn order=2)')],
    "symmetric": [(("make_window_shape",), ("periodic",), "periodic=False (the default: symmetric)")],
    "overwrite_a": [(None, (), "nothing: simplydata never changes the grid you give it")],
    # ---------------------------------------------------------------- matplotlib and seaborn
    "linewidth": [(None, ("thickness",), "thickness=3 (in points)")],
    "lw": [(None, ("thickness",), "thickness=3 (in points)")],
    "linestyle": [(None, ("dashed",), 'dashed=True (or dotted=True) for linestyle="--"')],
    "ls": [(None, ("dashed",), 'dashed=True (or dotted=True) for linestyle="--"')],
    "marker": [(None, ("shape",), 'shape="square" (or a column, shape="species")'),
               (None, ("with_dots",), "with_dots=True")],
    "markersize": [(None, ("size",), "size=12")],
    "ms": [(None, ("size",), "size=12")],
    "s": [(None, ("size",), "size=80")],
    "c": [(None, ("colour",), 'colour="red" (or a column, colour="species")')],
    "style": [(None, ("shape",), 'shape="smoker": each group gets its own dot shape')],
    "palette": [(_DRAW, (), 'chart.use_colours("pastel") for groups, or chart.use_colour_scale("crest") for numbers, a '
                           "step after the drawing word")],
    "col": [(_DRAW, (), 'chart.draw_one_chart_for_each_group_in("species"), a step after the drawing word (across= '
                       'and down= place the charts)')],
    "col_wrap": [(None, ("per_row",), "per_row=5")],
    "wrap": [(None, ("per_row",), "per_row=3")],
    "nrows": [(None, ("per_row",), "per_row=2: the charts fill rows of 2")],
    "ncols": [(None, ("per_row",), "per_row=2: the charts fill rows of 2")],
    "density": [(("draw_histogram",), ("show",), 'show="density"')],
    "stat": [(("draw_histogram",), ("show",), 'show="density" or show="percent"'),
             (("draw_count_bars",), ("show",), 'show="percent" (percent of the whole table)')],
    "multiple": [(("draw_histogram",), ("stacked", "side_by_side"),
                  'side_by_side=True for multiple="dodge", stacked=True for multiple="stack"'),
                 (("draw_histogram",), ("stacked",), 'stacked=True for multiple="stack"'),
                 (("draw_count_bars",), ("stacked",), 'stacked="percent" for multiple="fill" (each stack makes 100 %)'),
                 (("draw_density",), ("filled",), 'filled=True for multiple="layer" with fill=True')],
    # real-chains replay (2026-11-30): the existing options that do these jobs
    "position": [(("draw_count_bars", "draw_bars"), ("stacked",),
                  'stacked="percent" for position="fill" (each stack makes 100 %), stacked=True for "stack"')],
    "fill": [(("draw_density",), ("filled",), "filled=True: the area under each curve is coloured")],
    "norm": [(("take_cosine_transform",), (), "nothing: the transform is always orthonormal (SciPy norm=\"ortho\")"),
             (("use_colour_scale", "draw_heatmap"), (), 'chart.use_colour_scale("viridis", log_scale=True) for '
                                                         "norm=LogNorm(), a step after the drawing word")],
    "cov_type": [(("explain",), ("robust_errors",),
                  'robust_errors=True for cov_type="HC3" (or robust_errors="HC0" ... "HC3"), and robust_errors="school" '
                  'for cov_type="cluster" with groups= the school column; robust_errors="in time order" for cov_type="HAC" '
                  '(rows_back= for maxlags), ["firm", "year"] for two-way clusters and ["firm", "in time order"] for '
                  'cov_type="hac-panel"')],
    "cluster": [(("explain",), ("robust_errors",), 'robust_errors="school": errors that allow rows of the same school '
                                                   "to be alike (R vcovCL(cluster = ~school))")],
    "y2": [(("draw_qq_dots",), ("against",), 'against="other_column": the values of one column against another '
                                              "(statsmodels qqplot_2samples)")],
    "kde": [(("draw_histogram",), (), "chart.draw_density(x=...) after the histogram: a word of its own")],
    "legend": [(_DRAW, (), "chart.hide_legend(), a step of its own")],
    "title": [(_DRAW, (), 'chart.write_title_on_top("T"), a step of its own')],
    "xlim": [(("set_range_x",), ("low", "high"), ".set_range_x(0, 3)")],
    "ylim": [(("set_range_y",), ("low", "high"), ".set_range_y(0, 3)")],
    "loc": [(("label_x", "label_y", "write_title_on_top"), ("where",), 'where="left"')],
    "fontsize": [(("label_x", "label_y", "write_title_on_top"), ("size",), "size=14, the font size of this text "
                                                                            "alone (in points)"),
                 (_CHART_TEXT, (), "chart.use_font_size(title=20), a step of its own")],
    # missing-pieces names (approved by Manish 2026-11-30): the parents' option names of the 25 jobs
    "labelpad": [(("label_x", "label_y"), ("gap",), "gap=20, the space between the name and the axis in points")],
    "pad": [(("write_title_on_top",), ("gap",), "gap=20, the space between the title and the chart in points")],
    "errorbar": [(("draw_bars", "draw_lines"), ("error", "interval"),
                  'error="middle range", interval=50 for errorbar=("pi", 50), and error="confidence interval", '
                  'interval=99 for errorbar=("ci", 99)')],
    "bw_adjust": [(("draw_density", "draw_violins"), ("smoothness",), "smoothness=0.25 (bigger is smoother)")],
    "bw_method": [(("draw_density", "draw_violins"), ("smoothness",), "smoothness=, which multiplies Scott's "
                                                                     "bandwidth (bigger is smoother)")],
    "units": [(("draw_lines",), ("one_line_for_each",), 'one_line_for_each="subject"')],
    "estimator": [(("draw_lines",), ("one_line_for_each", "show"),
                   'one_line_for_each="subject" for estimator=None with units=, or show="median" for another '
                   "summary")],
    "sizes": [(("draw_dots",), ("sizes_between",), "sizes_between=[15, 200]")],
    "common_norm": [(("draw_histogram", "draw_density"), ("out_of",), 'out_of="all rows" for common_norm=True')],
    "limit": [(("fill_empty_cells_in",), ("at_most_in_a_row",), "at_most_in_a_row=1")],
    "precision": [(("show",), ("with_decimals",), "with_decimals=1, for the eye only")],
    "bins": [(("add_group_column",), ("into_equal_steps",), "into_equal_steps=4 for pd.cut(x, bins=4), or "
                                                            "cut_at=[...] for your own edges")],
    "into_equal_widths": [(("add_group_column",), ("into_equal_steps",), "into_equal_steps=4")],
    "up_to": [(("fill_empty_cells_in",), ("at_most_in_a_row",), "at_most_in_a_row=1")],
    "at_most": [(("fill_empty_cells_in",), ("at_most_in_a_row",), "at_most_in_a_row=1")],
    "dodge": [(("draw_histogram",), ("side_by_side",), "side_by_side=True")],

    "font_scale": [(("use_font_size",), ("size",), "size=14, the font size in points")],
    "figsize": [(("chart",), (), "chart.set_size(width=5, height=3), a step of its own (in inches)")],
    "height": [(("chart", "draw_one_chart_for_each_group_in"), (),
                "chart.set_size(width=6, height=4), a step of its own (in inches)")],
    "aspect": [(("chart", "draw_one_chart_for_each_group_in"), (),
                "chart.set_size(width=6, height=4), a step of its own (in inches)")],
    "orientation": [(None, ("sideways",), "sideways=True")],
    "sort": [(("draw_lines",), ("in_row_order",), "in_row_order=True: the line joins the rows in table order")],
    "lowess": [(("fit_line",), (), "chart.draw_smooth_line(), a word of its own")],
    "ci": [(("fit_line",), ("with_confidence_band",), "with_confidence_band=False (the default: no band)")],
    # reflex sweep 2026-12-02: fit_line, fit_curve and fit_dose_response shade a band; these fits get none from R
    "with_confidence_band": [
        (("fit_formula",), (), "table.fit_formula(...), which prints a 95 % interval for each value found; no band "
                               "is drawn round the curve, because R predict() of nls() gives none"),
        (("fit_distribution",), (), "table.fit_distribution_to(...), which gives each value found with its standard "
                                    "error; no band is drawn round the curve, because R MASS::fitdistr() gives none")],
    # reflex names #19 (approved by Manish 2026-12-02): the Fourier transform gives a table (real and imaginary
    # parts), so its way back starts from that table; the cosine transform gives numbers, so inverse=True chains
    "inverse": [(("take_fourier_transform",), (),
                 "sdata.find_inverse_fourier_transform(table): the transform gave a table (real and imaginary parts), "
                 "so the way back starts from that table, for example\n  table = numbers.take_fourier_transform("
                 "show=\"all\")\n  back = sdata.find_inverse_fourier_transform(table)")],
    "x_vars": [(("draw_all_pairs",), ("columns",), 'columns=["total_bill", "size", "tip"]')],
    "y_vars": [(("draw_all_pairs",), ("columns",), 'columns=["total_bill", "size", "tip"]')],
    "vars": [(("draw_all_pairs",), ("columns",), 'columns=["sepal_length", "sepal_width"]')],
    "ax": [(_DRAW, (), "sdata.put_in_rows_and_columns(chart_1, chart_2) after drawing each chart on its own")],
    "transparent": [(("save",), ("see_through",), "see_through=True")],
    # reflex sweep 2026-12-02: the colour of a hexagon is its count, so the word takes a colour scale, not one colour
    "colour": [(("draw_hexagon_bins",), (), 'chart.use_colour_scale("blues"), a step of its own: the colour of each '
                                            "hexagon shows how many dots it holds, so one colour cannot be given")],
    "vmin": [(("use_colour_scale",), ("between",), "between=[0, 1]")],
    "vmax": [(("use_colour_scale",), ("between",), "between=[0, 1]")],
}


# Options that are not from another tool but belong to sibling simplydata words: the error names those words, with
# the code to copy, in place of "(a name from another tool)".
SIBLING_OPTIONS = {
    "inverse": "numbers.take_cosine_transform(inverse=True) and grid.take_cosine_transform(inverse=True)",
    "with_confidence_band": "chart.fit_line(with_confidence_band=True), chart.fit_curve(with_confidence_band=True) "
                            "and chart.fit_dose_response(with_confidence_band=True)",
}


def option_pointer(word: str, option: str, params) -> str | None:
    """The line "In simplydata this is ..." for an option name from another tool on word, or None."""
    for words, needs, text in OPTION_POINTERS.get(option, ()):
        if (words is None or word in words) and all(n in params for n in needs):
            return f"In simplydata this is {text}."
    return None
