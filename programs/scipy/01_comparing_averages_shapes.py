"""Understanding 103 Packages, chapter 8: simplydata and SciPy
Program 1 of 21: Comparing averages and shapes

What SciPy is for: SciPy is a toolbox for science. It has the statistical tests, the named distributions (like
the normal curve), ways to fit lines and curves, to solve equations, to find areas, to filter signals and to
work with grids as matrices or as pictures.

What this program does: It compares the averages of two groups, before and after, an average with a number,
and the shape of the values with the bell shape and between groups.

Read it from the first line to the last. Each step says in plain words what it does and which SciPy job it is.
You do not need to know SciPy to read it. Run it with: python programs/scipy/01_comparing_averages_shapes.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table clinic: 200 made-up patients in two hospital wards, with their blood tests,
# pain scores and infections.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("clinic")
table.show_first_rows(3)

# ---- Step 2: Compare the averages of two groups
# Is the average CRP, a blood test for inflammation, really different in ward A and ward B? The answer gives
# both averages, the difference with its interval, and a p-value.
# SciPy job: a t-test for two groups (Welch's t-test, ttest_ind).
table.compare_averages_of("crp", for_each_group_in="ward")

# ---- Step 3: Compare before and after, row by row
# Each patient gave a pain score at the start and again after 8 weeks. This test works on the change in each
# row, so every patient is compared with themselves.
# SciPy job: a paired t-test (ttest_rel).
table.compare_before_and_after("pain_week_0", "pain_week_8")

# ---- Step 4: Compare an average with a number
# The pain scale goes from 0 to 10. Is the average pain at the start really different from 5, the middle of
# the scale?
# SciPy job: a one-sample t-test (ttest_1samp).
table.compare_average_to("pain_week_0", 5)

# ---- Step 5: Check for the bell shape
# Many tests expect values with the bell shape of the normal curve. This checks whether CRP is too far from
# that shape.
# SciPy job: a test of whether values follow the normal curve.
table.compare_shape_to("crp", "normal")

# ---- Step 6: Compare the whole shapes of two groups
# Two groups can have the same average and still differ: one can be spread wide and the other narrow. This
# compares the whole shape of CRP in the two wards.
# SciPy job: a test that compares the whole spread of values of two groups.
table.compare_shapes_of("crp", for_each_group_in="ward")


# ---- What you learned
# You can test whether two groups differ in their averages, whether values changed from before to after,
# whether an average differs from a number, whether values have the bell shape, and whether two groups differ
# in their whole shape.
