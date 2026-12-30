"""Understanding 103 Packages, chapter 11: simplydata and R: Tests, pairs and effect sizes
Program 3 of 4: Correlations and many tests at once

What these R packages are for: These R packages give the tests and measures that Python lacks: exact tests of
small tables, pair tests after an ANOVA or Friedman's test, outlier tests, partial correlation, effect sizes
and q-values for many tests.

What this program does: It compares correlations, sets a third column aside, measures ordered scores, and
adjusts thousands of p-values at once.

Read it from the first line to the last. Each step says in plain words what it does and which R job it is. You
do not need to know R to read it. Run it with: python programs/r_tests/03_correlations_many_tests_at.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table clinic: 200 made-up patients in two hospital wards, with their blood tests,
# pain scores and infections.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("clinic")
table.show_first_rows(3)

# ---- Step 2: Is the correlation the same in two groups
# CRP and procalcitonin go up together. This asks whether they go together as strongly in ward A as in ward B.
# R (cocor) job: comparing two correlations (cocor.indep.groups).
table.compare_correlations("crp", "procalcitonin", for_each_group_in="ward")

# ---- Step 3: A correlation with a third column set aside
# Patients who stay longer may have higher values of both. The partial correlation takes the days in hospital
# out first.
# R (ppcor) job: the partial correlation (pcor.test).
table.find_correlation_between("crp", "procalcitonin", allowing_for="patient_days", show="result table")

# ---- Step 4: Set the third column aside from one column only
# Here the days in hospital are taken out of procalcitonin only. Squared, it is the share of CRP that
# procalcitonin explains on top of the days.
# R (ppcor) job: the semi-partial correlation (spcor.test).
table.find_correlation_between("crp", "procalcitonin", allowing_for="patient_days", taken_out_of="procalcitonin")

# ---- Step 5: Ordered scores, and the interval of a median
# Pain scores are in order but are not true measurements, so Somers' d measures how they go together. The
# median CRP of each ward then gets its exact interval.
# R (DescTools) job: measures for ordered values and exact intervals of medians (SomersDelta, MedianCI).
table.find_correlation_between("pain_week_0", "pain_week_4", test_method="somers")
table.find_median_of("crp", for_each_group_in="ward", interval=95)

# ---- Step 6: Pairs in the same order, ties left out
# Goodman and Kruskal's gamma counts the pairs of patients in the same order and in the opposite order at both
# weeks, and leaves the tied pairs out.
# R (DescTools) job: Goodman and Kruskal's gamma (GoodmanKruskalGamma).
table.find_correlation_between("pain_week_0", "pain_week_4", test_method="gamma")

# ---- Step 7: Q-values for many tests
# A second, made-up practice table holds one p-value for each of 2000 genes. Storey's q-value of a gene is the
# share of false finds you accept if you call that gene and all lower ones real.
# R (qvalue) job: Storey's q-values (qvalue).
genes = sdata.get_example("many_tests")
genes.add_adjusted_p_value_column("q_value", test_method="storey")
genes.show_first_rows(5)

# ---- Step 8: The chance that one gene is a false find
# The local false discovery rate looks at each gene on its own: how likely is it that this gene has no real
# difference.
# R (qvalue) job: the local false discovery rate (lfdr of qvalue).
genes.add_adjusted_p_value_column("local_fdr", test_method="local fdr")
genes.show_first_rows(5)

# ---- Step 9: A correlation from a paper's t-value
# A paper gives only t = 2.31 with 28 degrees of freedom. That is enough for the correlation r and its 95 %
# interval, to compare with other studies.
# R (effectsize) job: turning a t-value into r (t_to_r).
sdata.find_correlation_from(t=2.31, degrees_of_freedom=28)


# ---- What you learned
# You can compare two correlations, find a partial correlation, measure how ordered scores go together, find
# the interval of a median, and turn many p-values into q-values and local false discovery rates.
