"""Understanding 103 Packages, chapter 8: simplydata and SciPy
Program 3 of 21: Summaries with intervals, correlation and z-scores

What SciPy is for: SciPy is a toolbox for science. It has the statistical tests, the named distributions (like
the normal curve), ways to fit lines and curves, to solve equations, to find areas, to filter signals and to
work with grids as matrices or as pictures.

What this program does: It finds several summaries at once, an interval for any summary, how strongly two
columns go together, and z-scores.

Read it from the first line to the last. Each step says in plain words what it does and which SciPy job it is.
You do not need to know SciPy to read it. Run it with: python
programs/scipy/03_summaries_intervals_correlation_z.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table marks: the made-up marks of 18 students in 3 subjects, with the hours each
# studied and their height.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("marks")
table.show_first_rows(3)

# ---- Step 2: Several summaries at once
# show= lists the summaries you want. Here you get the average, the standard deviation and the count of the
# marks in each subject.
# pandas job: working out several summary numbers at once (describe).
table.find_summary_of("marks", for_each_group_in="subject", show=["average", "standard deviation", "count"])

# ---- Step 3: An interval for any summary
# Each student is in the table three times, once for each subject, so this first keeps only Maths. Then it
# finds a 95 % interval for the median mark of each class.
# SciPy job: a bootstrap confidence interval (bootstrap).
table.keep_rows_where("subject", is_equal_to="Maths")
table.find_interval_of("marks", "median", for_each_group_in="class")

# ---- Step 4: An interval for a list of numbers
# The same works on a list of numbers. Here it is a 90 % interval for the average Maths mark.
# SciPy job: a bootstrap confidence interval (bootstrap).
marks = table.get_column("marks")
marks.find_interval(summary="average", interval=90)

# ---- Step 5: How strongly two columns go together
# Do students who study more hours get higher Maths marks? An r near 1 means the two rise together along a
# straight line. An r near 0 means no straight-line link; a curved one is still possible.
# SciPy job: Pearson's correlation with its test (pearsonr).
table.find_correlation_between("hours", "marks")

# ---- Step 6: The same for two lists of numbers
# test_method="spearman" works on the ranks of the numbers, so one very high value counts less.
# SciPy job: Spearman's rank correlation (spearmanr).
hours = table.get_column("hours")
hours.find_correlation_with(marks, test_method="spearman")

# ---- Step 7: Turn numbers into z-scores
# Each mark becomes its distance from the average, counted in standard deviations. A z-score of 2 is far above
# the average.
# SciPy job: z-scores (zscore).
marks.turn_into_z_scores()
marks.show_first_numbers(5)

# ---- Step 8: Change the unit of a column
# The temperatures in the made-up table weather are in degrees Celsius. This changes them into Fahrenheit,
# with SciPy's own formula, and undo() would take them back.
# SciPy job: changing temperatures (convert_temperature).
weather = sdata.get_example("weather")
weather.change_unit_in("temperature", to="fahrenheit", recorded_in="celsius")


# ---- What you learned
# You can find several summaries at once, an interval for a summary of a column or a list, the correlation of
# two columns or two lists, and the z-score of each number.
