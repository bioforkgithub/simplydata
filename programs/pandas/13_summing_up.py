"""Understanding 103 Packages, chapter 1: simplydata and pandas
Program 13 of 16: Summing up a table

What pandas is for: pandas works with tables. A table has rows and columns, like a sheet in Excel. With pandas
you can read a table from a file, look at it, choose rows and columns, clean it, sum it up, join it with
another table and save it again.

What this program does: It sums up a table: counts, averages, totals, the smallest and biggest values, the
spread, percents, and the different values of a column.

Read it from the first line to the last. Each step says in plain words what it does and which pandas job it
is. You do not need to know pandas to read it. Run it with: python programs/pandas/13_summing_up.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table marks: the made-up marks of 18 students in three subjects. Every step below
# only reads the table.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("marks")

# ---- Step 2: Count each value
# This counts how many rows each subject has, and gives the percent too.
# pandas job: counting the values of a column (a frequency table).
table.count_each("subject")

# ---- Step 3: Find the average
# This finds the average mark, first of the whole table, then of each subject.
# pandas job: the mean of a column, also for each group.
table.find_average_of("marks")
table.find_average_of("marks", for_each_group_in="subject")

# ---- Step 4: Find the total
# This adds up the hours of study of each class.
# pandas job: the sum of a column, for each group.
table.find_total_of("hours", for_each_group_in="class")

# ---- Step 5: Find the smallest value
# This finds the lowest mark in each subject.
# pandas job: the minimum of a column, for each group.
table.find_smallest_of("marks", for_each_group_in="subject")

# ---- Step 6: Find the biggest value
# This finds the highest mark in the table.
# pandas job: the maximum of a column.
table.find_biggest_of("marks")

# ---- Step 7: Find how spread out the values are
# The standard deviation says how far the marks lie from their average, on the whole. This finds it for each
# class.
# pandas job: the standard deviation of a column, for each group.
table.find_standard_deviation_of("marks", for_each_group_in="class")

# ---- Step 8: Find the percent of rows that meet a condition
# This finds what percent of the marks are 50 or more, in each class.
# pandas job: the share of rows that meet a condition, for each group.
table.find_percent_of_rows_where("marks", is_at_least=50, for_each_group_in="class")

# ---- Step 9: Count the different values
# This counts how many different students there are in the table.
# pandas job: counting the distinct values of a column.
table.count_different_values_in("name")

# ---- Step 10: Get the different values
# This gives each subject once, in the order they first turn up.
# pandas job: listing the distinct values of a column.
table.get_different_values_in("subject")

# ---- Step 11: Find the most common value
# This finds the mark that turns up most often (the mode).
# pandas job: the mode of a column.
table.find_most_common_of("marks")


# ---- What you learned
# You can count each value, find the average, total, smallest, biggest and standard deviation, the percent of
# rows that meet a condition, the number of different values, the values themselves and the most common one,
# for the whole table or for each group.
