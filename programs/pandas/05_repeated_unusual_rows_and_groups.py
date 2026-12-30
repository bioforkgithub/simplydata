"""Understanding 103 Packages, chapter 1: simplydata and pandas
Program 5 of 16: Repeated rows, unusual rows and whole groups

What pandas is for: pandas works with tables. A table has rows and columns, like a sheet in Excel. With pandas
you can read a table from a file, look at it, choose rows and columns, clean it, sum it up, join it with
another table and save it again.

What this program does: It finds and removes repeated rows, repeats rows by a count, finds and removes unusual
values, and keeps or removes whole groups.

Read it from the first line to the last. Each step says in plain words what it does and which pandas job it
is. You do not need to know pandas to read it. Run it with: python
programs/pandas/05_repeated_unusual_rows_and_groups.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table school: 180 made-up pupils in 12 schools, with their hours of study, sleep,
# marks and days away from school.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("school")
table.show_first_rows(3)

# ---- Step 2: Remove repeated rows
# Two rows count as repeated when they are the same in the columns you name. Here only the school counts, so
# the first pupil of each school stays and the other pupils go.
# pandas job: dropping duplicate rows.
table.remove_duplicate_rows(columns=["school"])
table.undo()

# ---- Step 3: Show repeated rows
# This shows the rows that repeat another row, with their row numbers, and does not change the table. Here it
# looks at the school and the pupil. No pupil is written down twice, and simplydata says so.
# pandas job: finding duplicate rows.
table.show_duplicate_rows(columns=["school", "pupil"])

# ---- Step 4: Repeat each row by a count
# This repeats each row as many times as the number in a column. Here a pupil who was away 3 days gets 3 rows,
# one for each day away, so the table then has one row for each day of absence.
# pandas job: repeating rows by the count in a column.
table.repeat_each_row_by("days_absent")
table.undo()

# ---- Step 5: Show unusual values
# This shows the rows whose hours of study are unusually high or low, and says why. An outlier here is a value
# far outside the middle half of the values. The table does not change.
# pandas job: finding outliers in a column.
table.show_rows_with_outliers("hours")

# ---- Step 6: Remove unusual values, school by school
# This removes the rows whose hours of sleep are unusual for their own school, and says how many it removed.
# pandas job: dropping outliers, for each group.
table.remove_rows_with_outliers("sleep", for_each_group_in="school")
table.undo()

# ---- Step 7: Keep whole groups
# This keeps every pupil of the schools whose average mark is 50 or more. The condition is about the whole
# group, not about one row.
# pandas job: keeping the groups that meet a condition on a group summary.
table.keep_groups_where("average(marks) >= 50", for_each_group_in="school")
table.undo()

# ---- Step 8: Remove whole groups
# This removes the schools where the pupils sleep less than 8 hours on average. Other summaries you can use
# are median(), total(), smallest(), biggest() and count(), the number of rows in a group.
# pandas job: dropping the groups that meet a condition on a group summary.
table.remove_groups_where("average(sleep) < 8", for_each_group_in="school")
table.undo()


# ---- What you learned
# You can remove and show repeated rows, repeat each row by a count, show and remove outliers (also group by
# group), and keep or remove whole groups by a summary of the group.
