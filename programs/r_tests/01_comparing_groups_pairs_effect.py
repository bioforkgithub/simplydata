"""Understanding 99 Packages, chapter 11: simplydata and R: Tests, pairs and effect sizes
Program 1 of 3: Comparing groups in pairs, and effect sizes

What these R packages are for: These R packages give the tests and measures that Python lacks: exact tests of
small tables, pair tests after an ANOVA or Friedman's test, outlier tests, partial correlation, effect sizes
and q-values for many tests.

What this program does: It adds effect sizes with intervals to a test, compares every pair of groups, gives
groups letters, and compares three columns of the same patients, week by week.

Read it from the first line to the last. Each step says in plain words what it does and which R job it is. You
do not need to know R to read it. Run it with: python programs/r_tests/01_comparing_groups_pairs_effect.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table clinic: 200 made-up patients in two hospital wards, with their blood tests,
# pain scores and infections.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("clinic")
table.show_first_rows(3)

# ---- Step 2: How big is the difference, with an interval
# A p-value says whether a difference is likely real, not how big it is. Next to the test, R adds Hedges' g:
# the difference between the two wards in standard deviations, with its 95 % interval.
# R (effectsize) job: effect sizes with their intervals (hedges_g, omega_squared, cramers_v).
table.compare_averages_of("crp", for_each_group_in="ward")

# ---- Step 3: Compare every pair of groups when the spreads differ
# The three age groups are compared two at a time. Games-Howell's test does not need the groups to have the
# same spread; "scheffe", "dunn" and "conover" are other choices for test_method=.
# R (rstatix, DescTools, FSA) job: pair tests after an ANOVA or a rank test (games_howell_test, PostHocTest,
# dunnTest).
table.compare_each_pair_of("crp", for_each_group_in="age_group", test_method="games-howell")

# ---- Step 4: Letters for groups that do not differ
# Instead of a row for each pair, each group gets letters. Groups that share a letter do not differ clearly.
# R (multcompView) job: a compact letter display (multcompLetters).
table.compare_each_pair_of("crp", for_each_group_in="age_group", show="letters")

# ---- Step 5: Compare three columns of the same patients
# Each patient gave a pain score in week 0, week 4 and week 8. Friedman's test compares the three weeks
# patient by patient, and Kendall's W says how alike the patients rank the weeks.
# R (effectsize) job: Friedman's test with Kendall's W and its interval (friedman.test, kendalls_w).
table.compare_matched_columns("pain_week_0", "pain_week_4", "pain_week_8")

# ---- Step 6: Which weeks differ, patient by patient
# First the three week columns go into one column, one row per patient and week. Then Nemenyi's test compares
# each pair of weeks, matched by patient.
# R (PMCMRplus) job: Nemenyi's pair test after Friedman's test (frdAllPairsNemenyiTest).
table.gather_into_rows(["pain_week_0", "pain_week_4", "pain_week_8"], names_to="week", values_to="pain")
table.compare_each_pair_of("pain", for_each_group_in="week", matched_by="patient", test_method="nemenyi")

# ---- Step 7: The same pairs with Conover's test
# Conover's test asks the same question as Nemenyi's and often finds a difference more easily.
# R (PMCMRplus) job: Conover's pair test after Friedman's test (frdAllPairsConoverTest).
table.compare_each_pair_of("pain", for_each_group_in="week", matched_by="patient", test_method="conover")


# ---- What you learned
# You can see how big a difference is, compare every pair of groups with the test that suits them, show the
# result as letters, and compare columns of the same patients, with the pairs after Friedman's test.
