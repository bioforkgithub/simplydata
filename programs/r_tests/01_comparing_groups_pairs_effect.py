"""Understanding 103 Packages, chapter 11: simplydata and R: Tests, pairs and effect sizes
Program 1 of 4: Comparing groups in pairs, and effect sizes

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
# A p-value says how often a difference this big or bigger would turn up if the wards were truly alike, not
# how big the difference is. Next to the test, R adds Hedges' g: the difference between the two wards in
# standard deviations, with its 95 % interval.
# R (effectsize) job: effect sizes with their intervals (hedges_g, omega_squared, cramers_v).
table.compare_averages_of("crp", for_each_group_in="ward")

# ---- Step 3: Compare every pair of groups when the spreads differ
# The three age groups are compared two at a time. Games-Howell's test does not need the groups to have the
# same spread.
# R (rstatix) job: pair tests after an ANOVA (games_howell_test).
table.compare_each_pair_of("crp", for_each_group_in="age_group", test_method="games-howell")

# ---- Step 4: The same pairs with Scheffe's test
# Scheffe's test is more cautious: its intervals hold for any comparison of the averages, not only the pairs,
# so they are wider.
# R (DescTools) job: Scheffe's pair test after an ANOVA (ScheffeTest).
table.compare_each_pair_of("crp", for_each_group_in="age_group", test_method="scheffe")

# ---- Step 5: The same pairs, not adjusted
# Fisher's least significant difference runs a t-test on each pair and does not adjust the p-values for the
# number of pairs. The answer says so.
# R (DescTools) job: Fisher's LSD after an ANOVA (PostHocTest).
table.compare_each_pair_of("crp", for_each_group_in="age_group", test_method="lsd")

# ---- Step 6: The same pairs by ranks
# Dunn's test compares the pairs on the ranks of all the groups together, the usual follow-up to a
# Kruskal-Wallis test, with Holm's correction.
# R (FSA) job: Dunn's pair test after a rank test (dunnTest, then p.adjust).
table.compare_each_pair_of("crp", for_each_group_in="age_group", test_method="dunn")

# ---- Step 7: Letters for groups that are not clearly different
# Instead of a row for each pair, each group gets letters. Groups that share a letter are not clearly
# different; that does not show that they are the same.
# R (multcompView) job: a compact letter display (multcompLetters).
table.compare_each_pair_of("crp", for_each_group_in="age_group", show="letters")

# ---- Step 8: Compare the spreads of two wards
# The F test divides the variance of one ward by that of the other and gives an interval for the ratio. It
# needs bell-shaped values, so it looks at the blood pressures of device A and not at CRP, which has a long
# tail.
# R (stats) job: the F test of two variances (var.test).
table.compare_spreads_of("device_a", for_each_group_in="ward", test_method="f")

# ---- Step 9: Compare the spreads by ranks
# The Ansari-Bradley test needs no bell shape, only two groups with about the same middle. It scores each
# value by how near it lies to an end of the queue of both wards. With tied values SciPy's p-value differs
# from R's, so simplydata then runs R itself.
# R (stats) job: the Ansari-Bradley test with tied values (ansari.test).
table.compare_spreads_of("device_a", for_each_group_in="ward", test_method="ansari")

# ---- Step 10: Compare groups on trimmed averages
# A few very high values can hide a difference. This sets aside the lowest and highest 20 % of each age group
# and compares the averages of the rest.
# R (WRS2) job: Wilcox's ANOVA on trimmed averages (t1way).
table.compare_averages_of("crp", for_each_group_in="age_group", based_on="trimmed averages")

# ---- Step 11: Every pair on trimmed averages
# The same trimmed averages, two age groups at a time, with intervals that hold for all the pairs at once. The
# p-values are adjusted by Hochberg's method, and the answer says so.
# R (WRS2) job: pair tests of trimmed averages (lincon).
table.compare_each_pair_of("crp", for_each_group_in="age_group", based_on="trimmed averages")

# ---- Step 12: Before and after on trimmed averages
# Pain is measured twice in the same patients. Yuen's paired test compares the trimmed averages of the two
# weeks, row by row.
# R (WRS2) job: Yuen's paired test (yuend).
table.compare_before_and_after("pain_week_0", "pain_week_4", based_on="trimmed averages")

# ---- Step 13: Compare three columns of the same patients
# Each patient gave a pain score in week 0, week 4 and week 8. Friedman's test compares the three weeks
# patient by patient, and Kendall's W says how alike the patients rank the weeks.
# R (effectsize) job: Friedman's test with Kendall's W and its interval (friedman.test, kendalls_w).
table.compare_matched_columns("pain_week_0", "pain_week_4", "pain_week_8")

# ---- Step 14: Which weeks differ, patient by patient
# First the three week columns go into one column, one row per patient and week. Then Nemenyi's test compares
# each pair of weeks, matched by patient.
# R (PMCMRplus) job: Nemenyi's pair test after Friedman's test (frdAllPairsNemenyiTest).
table.gather_into_rows(["pain_week_0", "pain_week_4", "pain_week_8"], names_to="week", values_to="pain")
table.compare_each_pair_of("pain", for_each_group_in="week", matched_by="patient", test_method="nemenyi")

# ---- Step 15: The same pairs with Conover's test
# Conover's test asks the same question as Nemenyi's and often finds a difference more easily.
# R (PMCMRplus) job: Conover's pair test after Friedman's test (frdAllPairsConoverTest).
table.compare_each_pair_of("pain", for_each_group_in="week", matched_by="patient", test_method="conover")


# ---- What you learned
# You can see how big a difference is, compare every pair of groups with the test that suits them, show the
# result as letters, and compare columns of the same patients, with the pairs after Friedman's test.
