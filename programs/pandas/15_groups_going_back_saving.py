"""Understanding 103 Packages, chapter 1: simplydata and pandas
Program 15 of 16: Group by group, going back, and saving

What pandas is for: pandas works with tables. A table has rows and columns, like a sheet in Excel. With pandas
you can read a table from a file, look at it, choose rows and columns, clean it, sum it up, join it with
another table and save it again.

What this program does: It works group by group, runs your own function, goes back and forward through the
steps, makes a copy, saves the table to files, and hands it to plain Python.

Read it from the first line to the last. Each step says in plain words what it does and which pandas job it
is. You do not need to know pandas to read it. Run it with: python
programs/pandas/15_groups_going_back_saving.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table marks: the made-up marks of 18 students in three subjects.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("marks")
table.show_first_rows(3)

# ---- Step 2: Make one table for each group
# This makes one table for each class and gives them back together. tables["B"] is the table of class B.
# pandas job: splitting a table into groups.
tables = table.make_one_table_for_each_group_in("class")
tables["B"].show_first_rows(3)

# ---- Step 3: Run your own function on each group
# You can write a small function of your own. This one keeps the two best marks of the rows it gets.
# run_on_each_group() runs it on each class and joins the answers into one new table.
# pandas job: running a function on each group and joining the answers (split, apply, combine).
def best_two(rows):
    return rows.keep_biggest_rows(2, by="marks")

best = table.run_on_each_group(best_two, for_each_group_in="class")
best.show()

# ---- Step 4: Run your own function on the whole table
# run() hands the whole table to your function, inside a chain. Here best_two() keeps the two best marks of
# the whole table. undo() then takes that step back, as for any other word.
# pandas job: running a function on a table inside a chain (piping).
table.run(best_two)
table.show()
table.undo()

# ---- Step 5: Take the last step back
# Every word that changes the table is remembered. undo() takes the last change back.
# simplydata's own job: going back one change (simplydata keeps every step).
table.keep_rows_where("class", is_equal_to="A")
table.undo()

# ---- Step 6: Put back the step you took back
# redo() puts back the change that undo() took back, as in a text editor. Then undo() takes it back again.
# simplydata's own job: going forward again after going back (simplydata keeps every step).
table.redo()
table.undo()

# ---- Step 7: See every step you did
# This makes two changes and then lists every step done to this table, in order.
# simplydata's own job: listing the changes made to the table.
table.keep_rows_where("subject", is_equal_to="Maths")
table.sort_by("marks", biggest_first=True)
table.show_steps()

# ---- Step 8: Start again
# This takes the table back to how it was at the start, before every step.
# simplydata's own job: going back to the table as it was read.
table.start_again()
table.count_rows()

# ---- Step 9: Make a copy
# A copy is a second table that does not change when the first one changes. Here the table keeps only class A,
# and the copy still has every row.
# pandas job: copying a table.
backup = table.make_copy()
table.keep_rows_where("class", is_equal_to="A")
backup.count_rows()

# ---- Step 10: Save the table
# This saves the rows of class A as a CSV file, and as an Excel file with a sheet named "class A" (in_sheet=).
# The ending of the file name decides the kind of file. The last line reads the CSV file back and counts its
# rows, to check.
# pandas job: writing a table to a file.
table.save("class_a.csv")
table.save("class_a.xlsx", in_sheet="class A")
sdata.table("class_a.csv", separator=",").count_rows()

# ---- Step 11: Give the table to plain Python
# This gives back the table as a list, with one dictionary for each row. Plain Python can work with it.
# pandas job: turning a table into a list of records.
table.keep_first_rows(2)
print(table.as_list())

# ---- Step 12: Do the same thing for every column
# A for loop does the same thing again and again. Here it counts the rows of each group for every column of
# the two rows left, and keeps each table it gives back in counts, under the column's name.
# pandas job: counting the rows of each group, once for each column (the loop itself is plain Python).
counts = {}
for name in table.get_column_names():
    counts[name] = table.count_rows(for_each_group_in=name)
counts["subject"].show()

# ---- Step 13: Go through the rows one by one
# This takes the rows one at a time: i is the row number, and row is that row, kept in rows (rows[0] is the
# first row). simplydata counts rows from 0, as Python's range() does, so range(table.count_rows()) gives
# every row number, from 0 to the last row.
# pandas job: choosing one row by its position, for each row in turn (the loop itself is plain Python).
rows = {}
for i in range(table.count_rows()):
    row = table.get_row(i)
    rows[i] = row
print(rows[0])


# ---- What you learned
# You can make one table for each group, run your own function on each group or on the whole table, undo a
# step and redo it, see every step, start again, make a copy, save a table to a CSV or Excel file, and turn it
# into a plain list. With a for loop you can do the same thing for every column, or go through the rows one by
# one.
