"""Understanding 103 Packages, chapter 8: simplydata and SciPy
Program 2 of 21: Comparing counts and rates

What SciPy is for: SciPy is a toolbox for science. It has the statistical tests, the named distributions (like
the normal curve), ways to fit lines and curves, to solve equations, to find areas, to filter signals and to
work with grids as matrices or as pictures.

What this program does: It compares counts between groups, counts with the shares you expect, a table of
counts you only have as numbers, and rates of events per unit of time.

Read it from the first line to the last. Each step says in plain words what it does and which SciPy job it is.
You do not need to know SciPy to read it. Run it with: python programs/scipy/02_comparing_counts_rates.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table clinic: 200 made-up patients in two hospital wards, with their blood tests,
# pain scores and infections.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("clinic")
table.show_first_rows(3)

# ---- Step 2: Compare counts between groups
# Are infections more common in one ward? The counts show 30 of 100 patients in ward B and 20 of 100 in ward
# A, and the test says how often chance alone would make such a difference.
# SciPy job: a chi-square test on a table of counts (chi2_contingency).
counts = table.count_each("infected", for_each_group_in="ward")
counts.show()
table.compare_counts_of("infected", for_each_group_in="ward")

# ---- Step 3: Compare counts with the shares you expect
# Did the patients come in the age groups you expected? Here you expect 40 % under 50 and 30 % in each of the
# two older groups.
# SciPy job: a chi-square goodness-of-fit test (chisquare).
table.compare_counts_to("age_group", expected={"under 50": 0.4, "50 to 69": 0.3, "70 or over": 0.3})

# ---- Step 4: Test a table of counts you only have as numbers
# Sometimes you have only the counts, not the rows. Give one list for each row of the count table.
# SciPy job: a chi-square test of independence from counts (chi2_contingency).
sdata.compare_counts([[20, 40], [30, 30]])

# ---- Step 5: Compare rates per day
# Patients stay for different numbers of days, so plain counts of infections are not fair. This compares
# infections per 1000 patient days in the two wards.
# SciPy job: comparing how often events happen per unit of time in two groups.
table.compare_rates("infections", time="patient_days", for_each_group_in="ward", against="ward A")


# ---- What you learned
# You can test counts between groups, counts against the shares you expect, a table of counts on its own, and
# rates per unit of time.
