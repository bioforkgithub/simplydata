"""Understanding 103 Packages, chapter 11: simplydata and R: Tests, pairs and effect sizes
Program 4 of 4: Trimmed averages in more designs, hidden scales and the spread ratio

What these R packages are for: These R packages give the tests and measures that Python lacks: exact tests of
small tables, pair tests after an ANOVA or Friedman's test, outlier tests, partial correlation, effect sizes
and q-values for many tests.

What this program does: It compares trimmed averages with two group columns, with another column allowed for,
with a bootstrap p-value and with the same pupils measured again, finds a correlation of answers in order, and
divides the biggest spread by the smallest.

Read it from the first line to the last. Each step says in plain words what it does and which R job it is. You
do not need to know R to read it. Run it with: python programs/r_tests/04_trimmed_averages_more_designs.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table school: 180 made-up pupils in 12 schools, with their homework, sleep, marks
# and days away from school.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("school")
table.show_first_rows(3)

# ---- Step 2: Two group columns on trimmed averages
# Do breakfast and class both matter for the marks, and does the effect of breakfast differ by class? The
# two-way ANOVA on trimmed averages answers all three, with a few extreme marks counting less.
# R (WRS2) job: the two-way ANOVA on trimmed averages (t2way).
table.compare_averages_of("marks", for_each_group_in=["breakfast", "class"], based_on="trimmed averages")

# ---- Step 3: Compare two groups at several hours of homework
# Pupils who eat breakfast may also do more homework. This compares the two groups at up to 5 values of the
# hours, each time only among pupils with about that many hours, so the groups need not follow straight lines.
# R (WRS2) job: the ANCOVA on trimmed averages (ancova).
table.compare_averages_of("marks", for_each_group_in="breakfast", allowing_for="hours", based_on="trimmed averages")

# ---- Step 4: A p-value from resampling
# With small or skewed groups the formula can mislead. The bootstrap draws the pupils again many times and
# takes the p-value from those draws; the seed makes the answer repeat.
# R (WRS2) job: Yuen's bootstrap test of trimmed averages (yuenbt).
table.compare_averages_of("marks", for_each_group_in="breakfast", based_on="trimmed averages", p_value_by="bootstrap")

# ---- Step 5: The same pupils in every subject
# A second, made-up practice table has each pupil's marks in three subjects. matched_by= compares the subjects
# pupil by pupil, on trimmed averages.
# R (WRS2) job: the repeated-measures ANOVA on trimmed averages (rmanova).
marks = sdata.get_example("marks")
marks.compare_averages_of("marks", for_each_group_in="subject", matched_by="name", based_on="trimmed averages")

# ---- Step 6: Which subjects differ
# Each pair of subjects is compared on the trimmed average of each pupil's differences.
# R (WRS2) job: the pairs of matched trimmed averages (rmmcp).
marks.compare_each_pair_of("marks", for_each_group_in="subject", matched_by="name", based_on="trimmed averages")

# ---- Step 7: Subjects within pupils, classes between them
# Each pupil sits every subject but is in one class. The mixed design tests the class, the subject, and
# whether the subjects differ by class. Each class has the same number of pupils, as this test needs.
# R (WRS2) job: the mixed ANOVA on trimmed averages (bwtrim).
marks.compare_averages_of("marks", for_each_group_in=["subject", "class"], matched_by="name", based_on="trimmed averages")

# ---- Step 8: A correlation of answers in order
# Made-up answers from strongly disagree to strongly agree are taken as cuts of a hidden bell-shaped scale.
# The correlation is that of the two hidden scales.
# R (polycor) job: the polychoric correlation (polychor).
feedback = sdata.get_example("course_feedback")
feedback.turn_into_categories(["teaching", "materials"], in_order=["strongly disagree", "disagree", "neutral", "agree", "strongly agree"])
feedback.find_correlation_between("teaching", "materials", test_method="hidden bell curves")

# ---- Step 9: The biggest spread over the smallest
# Hartley's test divides the biggest variance by the smallest. It needs groups of the same size, so it looks
# at the Maths marks of each class.
# R (PMCMRplus) job: Hartley's Fmax test (hartleyTest).
marks.keep_rows_where("subject", is_equal_to="Maths")
marks.compare_spreads_of("marks", for_each_group_in="class", test_method="biggest over smallest spread")


# ---- What you learned
# You can compare trimmed averages in two-way, ANCOVA, bootstrap, repeated and mixed designs, find the
# correlation of two hidden scales behind ordered answers, and run Hartley's test of spreads.
