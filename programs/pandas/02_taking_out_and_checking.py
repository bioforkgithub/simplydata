"""Understanding 103 Packages, chapter 1: simplydata and pandas
Program 2 of 16: Taking out one piece, and checking a table

What pandas is for: pandas works with tables. A table has rows and columns, like a sheet in Excel. With pandas
you can read a table from a file, look at it, choose rows and columns, clean it, sum it up, join it with
another table and save it again.

What this program does: It takes one column, one row and one cell (by its place or by a condition) out of a
table, and checks a table: whether every value or any value meets a condition, whether the rows are in order,
and whether two tables are the same.

Read it from the first line to the last. Each step says in plain words what it does and which pandas job it
is. You do not need to know pandas to read it. Run it with: python
programs/pandas/02_taking_out_and_checking.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table marks: the made-up marks of 18 students in three subjects.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("marks")
table.show_first_rows(3)

# ---- Step 2: Take one column
# This takes the column "marks". A column of numbers becomes a list of numbers, so you can use number words on
# it next, such as find_average().
# pandas job: choosing one column.
marks = table.get_column("marks")
marks.find_average()

# ---- Step 3: Take one row
# This takes row 2 and gives each column name with its value. Rows count from 0, so row 2 is the third row.
# pandas job: choosing one row by its position.
print(table.get_row(2))

# ---- Step 4: Take one cell
# This takes the value in row 2 of the column "marks".
# pandas job: choosing one value by its row and its column.
print(table.get_cell_at(row=2, column="marks"))

# ---- Step 5: Take one cell by a condition
# Often you know the row by its values, not by its place. This takes Ben's mark in Science: the condition
# picks exactly one row, and column= names the column.
# pandas job: choosing one value by a condition on the rows and the name of the column.
print(table.get_cell_where('name == "Ben" and subject == "Science"', column="marks"))

# ---- Step 6: Check that every value meets a condition
# This checks whether every mark is above 40. The answer is yes or no, and for no it says how many values fail
# and where the first one is.
# pandas job: testing a condition on every value of a column.
table.check_if_all_values_in("marks", is_above=40)

# ---- Step 7: Check whether any value meets a condition
# This checks whether at least one mark is above 95.
# pandas job: testing whether a condition is true for at least one value of a column.
table.check_if_any_value_in("marks", is_above=95)

# ---- Step 8: Check whether the rows are in order
# This checks whether the rows are in order of a column, smallest first (for text: A to Z). The names are in
# order, the marks are not.
# pandas job: testing whether a column is sorted.
table.check_if_sorted_by("name")
table.check_if_sorted_by("marks")

# ---- Step 9: Check whether two tables are the same
# This makes a second copy of the marks and changes it a little: every mark above 90 becomes 90. Then it
# checks whether the two tables are the same. They are not, and simplydata names the first difference.
# pandas job: testing whether two tables are equal.
other = sdata.get_example("marks")
other.replace_values_in("marks", is_above=90, with_value=90)
table.check_if_same_as(other)

# ---- Step 10: Show every difference between two tables
# This shows each cell that is not the same in the two tables: its row, its column, the value here and the
# value in the other table.
# pandas job: comparing two tables cell by cell.
table.show_differences_from(other)

# ---- Step 11: Use the value a word gives back
# count_rows() prints a sentence for you to read, and it also gives back the number 54, which is kept here in
# n. Your program can work with n, for example double it. Nothing is taken out of the sentence: the number
# comes back on its own.
# pandas job: finding the number of rows (the number is given back to your program as well as printed).
# +---------------------------------------------------------+
# | The sentence is for you, the value is for your program. |
# +---------------------------------------------------------+
n = table.count_rows()
print(n * 2)


# ---- What you learned
# You can take one column, one row or one cell out of a table, a cell also by a condition. A column of numbers
# is ready for number words. You can check a condition on every value or on any value, check the order of the
# rows, and compare two tables. A word prints a sentence for you and gives back a value for your program.
