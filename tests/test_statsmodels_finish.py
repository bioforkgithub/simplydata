"""Finishing the statsmodels work (2026-12-03): sdata.help leads with the word that does the job.

The re-audit of 2026-12-03 (coverage_statsmodels_judged.csv) found statsmodels names whose pointer began with
table.as_pandas() although a word does the job now, and names with no pointer at all although a word does the job.
Each test here failed before: the first group led with the hand-over, the second said "simplydata has no word called".
The statsmodels call stays after the word for the names judged "hand-over fine" (tests/test_statsmodels_fixes.py).
"""

from __future__ import annotations

import pytest

import simplydata as sdata
from simplydata._other_names import OTHER_NAMES


def _said(name, capsys):
    sdata.help(name)
    return " ".join(capsys.readouterr().out.split())


def _after_pointer(text):
    assert "In simplydata this is " in text, text
    return text.split("In simplydata this is ", 1)[1]


# the 16 names that began with table.as_pandas() (the re-audit's "hand-over" rows that a word does now)
WORD_FIRST = [
    ("Cauchy", 'table.explain("passed", using=["hours"], outcome="yes or no", link="cauchit")'),
    ("cauchy", 'table.explain("passed", using=["hours"], outcome="yes or no", link="cauchit")'),
    ("LogLog", 'table.explain("passed", using=["hours"], outcome="yes or no", link="log-log")'),
    ("loglog", 'table.explain("passed", using=["hours"], outcome="yes or no", link="log-log")'),
    ("LogC", 'table.explain("died", using=["age"], outcome="yes or no", link="log of one minus")'),
    ("logc", 'table.explain("died", using=["age"], outcome="yes or no", link="log of one minus")'),
    ("InverseSquared", 'table.explain("marks", using=["hours"], outcome="positive numbers with a long tail", '
                       'link="inverse squared")'),
    ("inverse_squared", 'table.explain("marks", using=["hours"], outcome="positive numbers with a long tail", '
                        'link="inverse squared")'),
    ("nbinom", 'table.explain("days_absent", using=["hours"], outcome="counts that vary a lot", '
               'link="negative binomial")'),
    ("ConditionalMNLogit", 'table.explain(..., outcome="groups", matched_by="person")'),
    ("conditional_mnlogit", 'table.explain(..., outcome="groups", matched_by="person")'),
    ("corr_normal_scores", 'table.find_correlation_between("marks", "hours", test_method="normal scores")'),
    ("corr_quadrant", 'table.find_correlation_between("marks", "hours", test_method="signs around median")'),
    ("lagmat", 'table.add_previous_value_column("visitors_back", from_column="visitors", rows_back=[1, 2, 3])'),
    ("lagmat2ds", 'table.add_previous_value_column("visitors_back", from_column="visitors", rows_back=[1, 2, 3])'),
    ("pdf_kernel_asym", 'table.fit_distribution_to("days", "kernel density", window_shape="gamma", smoothness=20)'),
    ("cdf_kernel_asym", 'table.fit_distribution_to("days", "kernel density", window_shape="gamma", smoothness=20)'),
]


@pytest.mark.parametrize("name, word", WORD_FIRST)
def test_the_word_comes_before_the_hand_over(name, word, capsys):
    after = _after_pointer(_said(name, capsys))
    assert after.startswith(word), after
    # the statsmodels call is still there, after the word
    assert after.index("table.as_pandas()") > len(word), after


# names with no pointer before, although a word does the job (the re-audit's "word" rows with no pointer)
NEW_POINTERS = [
    ("conditional_poisson", "table", 'table.explain("deaths", using=["age_band"], outcome="counts", '
                                     'matched_by="county")'),
    ("cov_hc0", "table", 'table.explain("marks", using=["hours"], robust_errors="HC0")'),
    ("cov_hc1", "table", 'table.explain("marks", using=["hours"], robust_errors="HC1")'),
    ("cov_hc2", "table", 'table.explain("marks", using=["hours"], robust_errors="HC2")'),
    ("cov_hc3", "table", 'table.explain("marks", using=["hours"], robust_errors="HC3")'),
    ("cov_white_simple", "table", 'table.explain("marks", using=["hours"], robust_errors="HC1")'),
    ("cov_cluster", "table", 'table.explain("marks", using=["hours"], robust_errors="school")'),
    ("BinomialBayesMixedGLM", "table", 'table.explain("passed", using=["hours"], outcome="yes or no", '
                                       'grouped_by="school", test_method="bayesian")'),
    ("PoissonBayesMixedGLM", "table", 'table.explain("passed", using=["hours"], outcome="yes or no", '
                                      'grouped_by="school", test_method="bayesian")'),
    ("ZeroInflatedPoisson", "table", 'table.explain("thistle", using=["grazed"], outcome="counts with many zeros")'),
    ("mnlogit", "table", 'table.explain("class", using=["hours"], outcome="groups")'),
    ("probit", "table", 'table.explain("passed", using=["hours"], outcome="yes or no", link="probit")'),
    ("CLogLog", "table", 'table.explain("passed", using=["hours"], outcome="yes or no", link="cloglog")'),
    ("cloglog", "table", 'table.explain("passed", using=["hours"], outcome="yes or no", link="cloglog")'),
    ("InversePower", "table", 'table.explain("days", using=["age"], outcome="positive numbers", link="inverse")'),
    ("inverse_power", "table", 'table.explain("days", using=["age"], outcome="positive numbers", link="inverse")'),
    ("Gamma", "table", 'table.explain("days", using=["age"], outcome="positive numbers")'),
    ("Gaussian", "table", 'table.explain("marks", using=["hours"])'),
    ("glmgam", "table", 'table.explain("marks", using=["hours", "breakfast"], curve_for="hours")'),
    ("BSplines", "table", 'table.explain("marks", using=["hours", "breakfast"], curve_for="hours")'),
    ("CyclicCubicSplines", "table", 'table.explain("temperature", using=["month_number"], curve_for="month_number", '
                                    'repeats_every=12)'),
    ("BetaModel", "table", 'table.add_column("share", "forest / 100"), then table.explain("share", '
                           'using=["population"], outcome="shares")'),
    ("Huber", "table", 'table.explain("marks", using=["hours"], giving_outliers_less_weight=True)'),
    ("Mediation", "table", 'table.explain("depress2", using="treat", through="job_seek"'),
    ("mad", "table", 'table.find_summary_of("marks", show=["median absolute deviation"])'),
    ("CompareMeans", "table", 'table.compare_averages_of("marks", for_each_group_in="breakfast")'),
    ("anova_oneway", "table", 'table.compare_averages_of("marks", for_each_group_in="class")'),
    ("anova_generic", "table", 'table.compare_averages_of("marks", for_each_group_in="class")'),
    ("effectsize_smd", "table", 'table.compare_averages_of("marks", for_each_group_in="breakfast")'),
    ("confint_noncentrality", "table", 'table.compare_averages_of("marks", for_each_group_in="breakfast")'),
    ("ttost_ind", "table", 'table.compare_averages_of("marks", for_each_group_in="breakfast", same_within=5)'),
    ("ttost_paired", "table", 'table.compare_before_and_after("pain_week_0", "pain_week_4", same_within=1)'),
    ("SquareTable", "table", 'table.compare_before_and_after("nurse_rating", "doctor_rating")'),
    ("StratifiedTable", "table", 'table.compare_risks("passed", for_each_group_in="breakfast", allowing_for="class")'),
    ("confint_proportions_2indep", "table", 'table.compare_risks("died", for_each_group_in="treatment"'),
    ("effectsize_2proportions", "table", 'table.compare_risks("died", for_each_group_in="treatment"'),
    ("test_proportions_2indep", "table", 'table.compare_risks("died", for_each_group_in="treatment"'),
    ("tost_proportions_2indep", "table", 'table.compare_risks("died", for_each_group_in="treatment", '
                                         'against="usual care", same_within=10)'),
    ("proportions_chisquare", "table", 'table.compare_counts_of("passed", for_each_group_in="class")'),
    ("proportions_chisquare_allpairs", "table", 'table.compare_each_pair_of("passed", for_each_group_in="class", '
                                                'based_on="percents", value="yes")'),
    ("chisquare_effectsize", "table", 'table.compare_counts_to("breakfast", expected='),
    ("confint_poisson", "table", 'table.find_rate_of("infections", time="patient_days"'),
    ("confint_poisson_2indep", "table", 'table.compare_rates("infections", time="patient_days"'),
    ("etest_poisson_2indep", "table", 'table.compare_rates("infections", time="patient_days", '
                                      'for_each_group_in="ward", against="ward A", test_method="e-test")'),
    ("tost_poisson_2indep", "table", 'table.compare_rates("infections", time="patient_days", '
                                     'for_each_group_in="ward", against="ward A", same_within=1.25)'),
    ("test_cov_oneway", "table", 'table.compare_spreads_of(["x1", "x2", "x3"], for_each_group_in="school")'),
    ("test_mvmean", "table", 'table.compare_average_to(["x1", "x2"], [5, 6])'),
    ("test_mvmean_2indep", "table", 'table.compare_averages_of(["x1", "x2"], for_each_group_in="school")'),
    ("test_scale_oneway", "table", 'table.compare_spreads_of("marks", for_each_group_in="class")'),
    ("omni_normtest", "table", 'table.compare_shape_to("marks", "normal", test_method="d\'agostino")'),
    ("tukeyhsd", "table", 'table.compare_each_pair_of("marks", for_each_group_in="class", test_method="tukey")'),
    ("fdrcorrection", "table", 'table.add_adjusted_p_value_column("p_adjusted", test_method="benjamini-hochberg")'),
    ("acorr_ljungbox", "table", 'table.find_autocorrelation_of("signal", sorted_by="time")'),
    ("q_stat", "table", 'table.find_autocorrelation_of("signal", sorted_by="time")'),
    ("pacf_yw", "table", 'table.find_autocorrelation_of("sea_level", sorted_by="year", rows_back=5, show="partial")'),
    ("Holt", "table", 'table.forecast("sea_level", sorted_by="year")'),
    ("SimpleExpSmoothing", "table", 'table.forecast("sea_level", sorted_by="year")'),
    ("arma_order_select_ic", "table", 'table.forecast("visitors", sorted_by="month", repeats_every="year", '
                                      'test_method="arima", order="automatic"'),
    ("tt_ind_solve_power", "sdata", "sdata.find_how_many_needed(effect_size=0.5)"),
    ("tt_solve_power", "sdata", "sdata.find_how_many_needed(effect_size=0.5)"),
    ("FTestPower", "sdata", 'sdata.find_how_many_needed(for_test="explain", effect_size=0.15'),
    ("power_proportions_2indep", "sdata", 'sdata.find_chance_of_finding(for_test="compare_counts", percents=[30, 15]'),
    ("samplesize_proportions_2indep_onetail", "sdata", 'sdata.find_chance_of_finding(for_test="compare_counts"'),
    ("proportion_effectsize", "sdata", 'sdata.find_how_many_needed(for_test="compare_counts", percents=[30, 15], '
                                       'test_method="cohen\'s h")'),
    ("samplesize_confint_proportion", "sdata", "sdata.find_how_many_needed(interval_width=10, percents=[30])"),
    ("ProbPlot", "chart", 'chart.draw_qq_dots("marks")'),
    ("qqline", "chart", 'chart.draw_qq_dots("marks")'),
]


@pytest.mark.parametrize("name, kind, word", NEW_POINTERS)
def test_names_a_word_does_now_point_to_it(name, kind, word, capsys):
    assert OTHER_NAMES[kind][name].startswith(word), OTHER_NAMES[kind][name]
    assert _after_pointer(_said(name, capsys)).startswith(word)

