"""Understanding 103 Packages, chapter 11: simplydata and R: Tests, pairs and effect sizes
Program 2 of 4: Exact tests, shapes and outliers

What these R packages are for: These R packages give the tests and measures that Python lacks: exact tests of
small tables, pair tests after an ANOVA or Friedman's test, outlier tests, partial correlation, effect sizes
and q-values for many tests.

What this program does: It compares averages from a paper's summary, runs exact tests of yes-or-no answers,
checks the shape of a column, tests an outlier, and compares the shapes of two groups.

Read it from the first line to the last. Each step says in plain words what it does and which R job it is. You
do not need to know R to read it. Run it with: python programs/r_tests/02_exact_tests_shapes_outliers.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table clinic: 200 made-up patients in two hospital wards, with their blood tests,
# pain scores and infections.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("clinic")
table.show_first_rows(3)

# ---- Step 2: Compare two averages when you only have the summary
# A paper gives only the average, the standard deviation and the count of each group. That is enough for
# Welch's t-test and the interval of the difference.
# R (BSDA) job: a t-test from summary numbers (tsum.test).
sdata.compare_averages(averages=[63.2, 68.9], standard_deviations=[8.1, 9.0], counts=[20, 22])

# ---- Step 3: An exact test of a two-by-two table
# Barnard's test asks whether infections are more common in one ward. It is exact like Fisher's test, and
# often finds a real difference more easily. Choose one test before you look: to run several and keep the
# smallest p-value is not fair.
# R (Exact) job: Barnard's unconditional exact test (exact.test).
table.compare_counts_of("infected", for_each_group_in="ward", test_method="barnard")

# ---- Step 4: The same table with Boschloo's test
# Boschloo's test is another exact test of a two-by-two table. It uses Fisher's p-value as its measure, and it
# is never weaker than Fisher's test.
# R (Exact) job: Boschloo's unconditional exact test (exact.test).
table.compare_counts_of("infected", for_each_group_in="ward", test_method="boschloo")

# ---- Step 5: A trend in a percent across age groups
# The age groups have a natural order. The Cochran-Armitage test asks whether the percent infected rises or
# falls steadily from the youngest group to the oldest.
# R (stats) job: the test for a trend in proportions (prop.trend.test).
table.compare_counts_of("infected", for_each_group_in="age_group", test_method="trend",
                        in_order=["under 50", "50 to 69", "70 or over"])

# ---- Step 6: Yes or no before and after, in the same patients
# Each patient said yes or no to being in pain, before and after. McNemar's test looks at the patients who
# changed, and R adds the exact interval of the change in the percent.
# R (exact2x2) job: the exact interval of the change in a paired percent (mcnemarExactDP).
table.compare_before_and_after("in_pain_before", "in_pain_after")

# ---- Step 7: Is the column bell-shaped
# The Lilliefors test compares the CRP values with a bell curve that has their own average and spread.
# R (nortest) job: the Lilliefors test (lillie.test).
table.compare_shape_to("crp", test_method="lilliefors")

# ---- Step 8: Test the value farthest from the rest
# Grubbs' test checks whether the blood pressure farthest from the average is too far to belong with the
# others. It needs bell-shaped values: in a column with a long tail, such as CRP, it calls ordinary high
# values outliers. "dixon" and "rosner" are other outlier tests.
# R (outliers, EnvStats) job: outlier tests (grubbs.test, dixon.test, rosnerTest).
table.show_rows_with_outliers("device_a", test_method="grubbs")

# ---- Step 9: Do two groups have the same shape
# This compares the whole spread of CRP values in the two wards, not only the middle. For groups as large as
# these the p-value is an approximation, and the answer says so.
# R job: the two-sample Kolmogorov-Smirnov test (ks.test).
table.compare_shapes_of("crp", for_each_group_in="ward")

# ---- Step 10: One average against a number, with the spread known
# Suppose a large earlier survey gives the standard deviation of CRP as 2. The z-test then uses that number
# instead of the spread of these 200 patients.
# R (BSDA) job: the one-sample z-test (z.test).
table.compare_average_to("crp", 5, test_method="z", standard_deviation=2)

# ---- Step 11: Three columns of kinds at once
# Is infection linked to the ward, to the age group, or to both together? The loglinear analysis takes out the
# links one at a time, from the three-way link down, and tests each.
# R (MASS) job: the hierarchical loglinear analysis (loglm and anova).
table.compare_counts_of("infected", for_each_group_in=["ward", "age_group"])

# ---- Step 12: Several columns bell-shaped together
# Each test score can look bell-shaped on its own while the three together do not. The Henze-Zirkler test
# looks at them together, here in a second practice table: made-up scores of 301 pupils.
# R (MVN) job: a multivariate normality test (hz).
abilities = sdata.get_example("ability_tests")
abilities.compare_shape_to(["x1", "x2", "x3"], "normal")


# ---- What you learned
# You can test averages from summary numbers, use exact tests for small tables and for yes or no before and
# after, check for a bell shape, test an outlier, and compare the shapes of two groups.
