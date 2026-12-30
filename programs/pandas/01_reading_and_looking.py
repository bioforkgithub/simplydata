"""Understanding 103 Packages, chapter 1: simplydata and pandas
Program 1 of 16: Reading a table and looking at it

What pandas is for: pandas works with tables. A table has rows and columns, like a sheet in Excel. With pandas
you can read a table from a file, look at it, choose rows and columns, clean it, sum it up, join it with
another table and save it again.

What this program does: It reads a table and looks at it: the first and last rows, the whole table, the names
of the columns, a description of every column, the number of rows and columns, and the memory it takes.

Read it from the first line to the last. Each step says in plain words what it does and which pandas job it
is. You do not need to know pandas to read it. Run it with: python programs/pandas/01_reading_and_looking.py
"""
import simplydata as sdata


# ---- Step 1: Get a practice table
# simplydata comes with small practice tables, so you can start without a file of your own. This gets the
# table of made-up school marks. Each row is the mark of one student in one subject.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("marks")

# ---- Step 2: Read a table from your own file
# This saves the practice table as a CSV file in your folder, and then reads it back with sdata.table(). This
# is how you read your own files: give the file name, and its ending (.csv, .xlsx ...) tells simplydata what
# kind of file it is. separator= says which sign is between the columns.
# pandas job: reading a table from a CSV or Excel file.
table.save("my_marks.csv")
table = sdata.table("my_marks.csv", separator=",")

# ---- Step 3: Look at the first rows
# This shows the first 3 rows. The rows are numbered from 0, the way Python counts, so the first row is row 0.
# pandas job: looking at the top of a table.
table.show_first_rows(3)

# ---- Step 4: Look at the last rows
# This shows the last 3 rows, with their row numbers in the whole table.
# pandas job: looking at the bottom of a table.
table.show_last_rows(3)

# ---- Step 5: Look at the whole table
# This shows every row and every column. A long table takes many lines, so with rows= you can ask for only the
# first rows.
# pandas job: showing a whole table.
table.show(rows=6)

# ---- Step 6: See the names of the columns
# This gives the names of all columns, from left to right.
# pandas job: finding the column names.
print(table.get_column_names())

# ---- Step 7: Describe every column
# For each column, this shows what kind of values it holds and how many cells are empty. For numbers it also
# shows the smallest, the biggest and the average.
# pandas job: a quick summary of every column of a table.
table.describe_columns()

# ---- Step 8: Count the rows
# This says how many rows the table has. With for_each_group_in= it counts the rows of each group, here of
# each class.
# pandas job: finding the number of rows, in the whole table or in each group.
table.count_rows()
table.count_rows(for_each_group_in="class")

# ---- Step 9: Count the columns
# This says how many columns the table has.
# pandas job: finding the number of columns.
table.count_columns()

# ---- Step 10: See how much memory the table takes
# This keeps two columns of whole numbers, and find_memory_used() gives how much of the computer's memory they
# take, in bytes, which helps when a table is very big. The number differs a little from one computer or
# pandas version to another, so hide_answer_lines() keeps it quiet here: in your own script, leave out the
# with line to see it. Then undo() brings the other columns back.
# pandas job: measuring the memory a table uses.
table.keep_columns("marks", "height")
with sdata.hide_answer_lines():
    memory = table.find_memory_used()
table.undo()


# ---- What you learned
# You can get a practice table, read a table from your own file, look at its first rows, its last rows or the
# whole table, see its column names, describe every column, count its rows and columns, and see how much
# memory it takes.
