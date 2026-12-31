"""Understanding 103 Packages, chapter 6: simplydata and NumPy
Program 8 of 16: Summing up a list

What NumPy is for: NumPy works with numbers that are not in a table: a list of numbers, a grid of numbers
(rows and columns) or a block of numbers with more directions. It does maths on all the numbers at once, very
fast.

What this program does: It sums up a list of numbers with the usual measures, and does the same on a column of
the table.

Read it from the first line to the last. Each step says in plain words what it does and which NumPy job it is.
You do not need to know NumPy to read it. Run it with: python programs/numpy/08_summing_up_list.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table fruit: how many pieces of each fruit two made-up shops sold each day, and at
# what price.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("fruit")
table.show_first_rows(3)

# ---- Step 2: Find the average
# This takes the number of fruits sold in each row and finds their average.
# NumPy job: taking the mean of an array.
sold = table.get_column("count")
sold.find_average()

# ---- Step 3: Find the median
# The median is the middle number once the numbers are sorted.
# NumPy job: taking the median of an array.
sold.find_median()

# ---- Step 4: Find the total
# find_total() adds up all the numbers: every fruit sold in the week.
# NumPy job: taking the sum of an array.
sold.find_total()

# ---- Step 5: Find the smallest number
# The smallest number of fruits sold in one row.
# NumPy job: taking the minimum of an array.
sold.find_smallest()

# ---- Step 6: Find the biggest number
# And the biggest.
# NumPy job: taking the maximum of an array.
sold.find_biggest()

# ---- Step 7: Find the standard deviation
# The standard deviation says how far the numbers are from their average, as a rule.
# NumPy job: taking the standard deviation of an array.
sold.find_standard_deviation()

# ---- Step 8: Find a percentile
# find_percentile(90) gives the number that 90 % of the numbers are below.
# NumPy job: taking a percentile of an array.
sold.find_percentile(90)

# ---- Step 9: Count the different numbers
# count_different_values() counts each different number once.
# pandas job: counting the unique items of an array.
sold.count_different_values()

# ---- Step 10: Find the most common number
# find_most_common() gives the number that comes most often, the mode.
# pandas job: finding the most common item (the mode).
sold.find_most_common()

# ---- Step 11: Find several measures at once
# find_summary() gives the usual measures together, as a table of one row.
# pandas job: summing up an array with several measures.
sold.find_summary()

# ---- Step 12: Find the median of a column for each group
# The table words do the same on a column. This finds the median sold by each shop, in a copy of the table,
# because the answer takes the place of the rows.
# pandas job: taking the median of each group.
shops = table.make_copy()
shops.find_median_of("count", for_each_group_in="shop")

# ---- Step 13: Find a percentile of a column
# find_percentile_of() gives a percentile of a column of the table.
# pandas job: taking a percentile of a column.
table.find_percentile_of("count", 90)


# ---- What you learned
# You can find the average, median, total, smallest, biggest, standard deviation, a percentile, the number of
# different values and the most common one, several measures at once, and the median and a percentile of a
# column.
