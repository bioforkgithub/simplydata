"""Understanding 99 Packages, chapter 1: simplydata and pandas
Program 15 of 16: Group by group, going back, and saving

What pandas is for: pandas works with tables. A table has rows and columns, like a sheet in Excel. With pandas
you can read a table from a file, look at it, choose rows and columns, clean it, sum it up, join it with
another table and save it again.

What this program does: It works group by group, goes back to earlier steps, makes a copy, saves the table to
files, and hands it to plain Python.

Read it from the first line to the last. Each step says in plain words what it does and which pandas job it
is. You do not need to know pandas to read it. Run it with: python
programs/pandas/15_groups_going_back_saving.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table marks: the marks of 18 students in three subjects.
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

# ---- Step 4: Take the last step back
# Every word that changes the table is remembered. undo() takes the last change back.
# simplydata's own job: going back one change (simplydata keeps every step).
table.keep_rows_where("class", is_equal_to="A")
table.undo()

# ---- Step 5: See every step you did
# This makes two changes and then lists every step done to this table, in order.
# simplydata's own job: listing the changes made to the table.
table.keep_rows_where("subject", is_equal_to="Maths")
table.sort_by("marks", biggest_first=True)
table.show_steps()

# ---- Step 6: Start again
# This takes the table back to how it was at the start, before every step.
# simplydata's own job: going back to the table as it was read.
table.start_again()
table.count_rows()

# ---- Step 7: Make a copy
# A copy is a second table that does not change when the first one changes. Here the table keeps only class A,
# and the copy still has every row.
# pandas job: copying a table.
backup = table.make_copy()
table.keep_rows_where("class", is_equal_to="A")
backup.count_rows()

# ---- Step 8: Save the table
# This saves the rows of class A as a CSV file, and as an Excel file with a sheet named "class A" (in_sheet=).
# The ending of the file name decides the kind of file. The last line reads the CSV file back and counts its
# rows, to check.
# pandas job: writing a table to a file.
table.save("class_a.csv")
table.save("class_a.xlsx", in_sheet="class A")
sdata.table("class_a.csv", separator=",").count_rows()

# ---- Step 9: Give the table to plain Python
# This gives back the table as a list, with one dictionary for each row. Plain Python can work with it.
# pandas job: turning a table into a list of records.
table.keep_first_rows(2)
print(table.as_list())


# ---- What you learned
# You can make one table for each group, run your own function on each group, undo a step, see every step,
# start again, make a copy, save a table to a CSV or Excel file, and turn it into a plain list.
