"""Understanding 103 Packages, chapter 1: simplydata and pandas
Program 4 of 16: Choosing rows

What pandas is for: pandas works with tables. A table has rows and columns, like a sheet in Excel. With pandas
you can read a table from a file, look at it, choose rows and columns, clean it, sum it up, join it with
another table and save it again.

What this program does: It keeps and removes rows: by a condition, the first or last rows, rows by their
places, rows at random, and the rows with the biggest or smallest values.

Read it from the first line to the last. Each step says in plain words what it does and which pandas job it
is. You do not need to know pandas to read it. Run it with: python programs/pandas/04_choosing_rows.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table marks: the made-up marks of 18 students in three subjects.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("marks")
table.show_first_rows(3)

# ---- Step 2: Keep the rows that match a condition
# This keeps only the rows where the mark is above 50. simplydata says how many rows it kept, and undo() takes
# the step back. With capitals_matter=False, "maths" also matches "Maths".
# pandas job: choosing the rows of a table that match a condition (filtering rows).
table.keep_rows_where("marks", is_above=50)
table.undo()
table.keep_rows_where("subject", is_equal_to="maths", capitals_matter=False)
table.undo()

# ---- Step 3: Remove the rows that match a condition
# This is the opposite: it removes the rows of class C and keeps the rest.
# pandas job: dropping the rows that match a condition.
table.remove_rows_where("class", is_equal_to="C")
table.undo()

# ---- Step 4: Keep the first rows
# This keeps the first 4 rows. With for_each_group_in= it keeps the first rows of each group instead, here the
# first row of each subject.
# pandas job: keeping the top rows of a table, or of each group.
table.keep_first_rows(4)
table.undo()
table.keep_first_rows(1, for_each_group_in="subject")
table.show()
table.undo()

# ---- Step 5: Keep the last rows
# This keeps the last 4 rows of the table.
# pandas job: keeping the bottom rows of a table.
table.keep_last_rows(4)
table.show()
table.undo()

# ---- Step 6: Keep rows by their place
# This keeps rows 10 to 12, counting from 0.
# pandas job: choosing rows by their position.
table.keep_rows_by_position(10, to=12)
table.show()
table.undo()

# ---- Step 7: Remove rows by their place
# This removes the first two rows, rows 0 and 1. You give the places in a list.
# pandas job: dropping rows by their position.
table.remove_rows_by_position([0, 1])
table.undo()

# ---- Step 8: Turn the table upside down
# This puts the last row first and the first row last.
# pandas job: reversing the order of the rows.
table.reverse_rows()
table.show_first_rows(3)
table.undo()

# ---- Step 9: Keep some rows picked at random
# This keeps 3 rows picked at random. with_seed= makes the same rows come every time, so your result can be
# checked. With percent= you give a share of the rows instead of a number.
# pandas job: taking a random sample of rows.
table.keep_random_rows(3, with_seed=1)
table.show()
table.undo()
table.keep_random_rows(percent=10, with_seed=1)
table.undo()

# ---- Step 10: Keep the rows with the biggest values
# This keeps the 3 rows with the highest marks.
# pandas job: keeping the rows with the largest values in a column.
table.keep_biggest_rows(3, by="marks")
table.show()
table.undo()

# ---- Step 11: Keep the rows with the smallest values, in each group
# This keeps the row with the lowest mark in each subject.
# pandas job: keeping the rows with the smallest values in a column, for each group.
table.keep_smallest_rows(1, by="marks", for_each_group_in="subject")
table.show()
table.undo()

# ---- Step 12: Remove the rows with the biggest values
# This is the opposite of keep_biggest_rows(): it removes the 3 rows with the highest marks and keeps the
# rest, in their order.
# pandas job: dropping the rows with the largest values in a column.
table.remove_biggest_rows(3, by="marks")
table.undo()

# ---- Step 13: Remove the rows with the smallest values, in each group
# This removes the row with the lowest mark in each subject.
# pandas job: dropping the rows with the smallest values in a column, for each group.
table.remove_smallest_rows(1, by="marks", for_each_group_in="subject")
table.undo()


# ---- What you learned
# You can keep or remove the rows that match a condition, keep the first or last rows, choose rows by their
# places, turn the table upside down, pick rows at random, and keep or remove the rows with the biggest or
# smallest values, also in each group.
#
# More ways to use these words: keep_rows_where() has many conditions, such as is_between=, is_one_of=,
# contains= and starts_with=. keep_last_rows() takes for_each_group_in= as keep_first_rows() does.
