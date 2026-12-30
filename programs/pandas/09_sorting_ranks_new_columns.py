"""Understanding 103 Packages, chapter 1: simplydata and pandas
Program 9 of 16: Sorting, ranks and new columns

What pandas is for: pandas works with tables. A table has rows and columns, like a sheet in Excel. With pandas
you can read a table from a file, look at it, choose rows and columns, clean it, sum it up, join it with
another table and save it again.

What this program does: It sorts the rows, and adds new columns made from other columns: places, groups,
z-scores, a summary across each row and row numbers. At the end it puts groups in your order on a chart.

Read it from the first line to the last. Each step says in plain words what it does and which pandas job it
is. You do not need to know pandas to read it. Run it with: python
programs/pandas/09_sorting_ranks_new_columns.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table marks: the made-up marks of 18 students in three subjects.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("marks")
table.show_first_rows(3)

# ---- Step 2: Sort the rows
# This sorts the rows by class, and in each class by mark, the highest first. biggest_first= takes one True or
# False for each column.
# pandas job: sorting the rows of a table.
table.sort_by("class", "marks", biggest_first=[False, True])
table.show_first_rows(4)

# ---- Step 3: Add each row's place
# This adds the column "place": 1 for the highest mark in each subject, 2 for the next, and so on. when_tied=
# says what happens when two marks are the same; here they share the average of their places.
# pandas job: ranking the values of a column.
table.add_rank_column("place", from_column="marks", for_each_group_in="subject",
                      when_tied="share the average place")
table.show_first_rows(4)

# ---- Step 4: Put each row into a group
# This turns marks into grades. A mark below 41 is D, from 41 is C, from 61 is B and from 81 is A. With
# into_equal_groups=4 it would make four groups of about the same size instead.
# pandas job: cutting numbers into groups (bins).
table.add_group_column("grade", from_column="marks", cut_at=[41, 61, 81], names=["D", "C", "B", "A"])
table.count_each("grade")

# ---- Step 5: Add z-scores
# A z-score says how far a value is from the average, counted in standard deviations. This adds the z-score of
# each mark within its subject.
# SciPy job: standardising a column (z-scores).
table.add_z_score_column("marks_z", from_column="marks", for_each_group_in="subject")
table.show_first_rows(4)

# ---- Step 6: Add a summary across each row
# This step needs several marks in one row. So it makes a second table with one row for each student and one
# column for each subject (spread_into_columns() is in program 14). Then it adds the average of the three
# subjects for each student.
# pandas job: summing up across the columns of each row.
students = sdata.get_example("marks")
students.keep_columns("name", "subject", "marks")
students.spread_into_columns(names_from="subject", values_from="marks")
students.add_row_summary_column("average", columns=["Maths", "Science", "English"], show="average")
students.show_first_rows(3)

# ---- Step 7: Number the rows
# This numbers the rows 0, 1, 2 ... and starts again at 0 in each class, as Python counts. The rows are sorted
# by mark, so the number is the place of each row in its class, and 0 is the highest mark.
# pandas job: numbering rows, also within each group.
table.add_row_number_column("number", for_each_group_in="class")
table.show_first_rows(4)

# ---- Step 8: Put the groups along the x-axis in your order
# This draws a bar for each class and puts the classes in the order C, B, A along the x-axis.
# pandas job: putting the groups of a column in a fixed order (an ordered category) before the chart is drawn.
chart = sdata.chart(table)
chart.draw_bars(x="class", y="marks")
chart.order_x("C", "B", "A")
chart.save("order_x.png")

# ---- Step 9: Put the groups along the y-axis in your order
# With sideways bars the classes are on the y-axis. This puts them in the order C, B, A, the first at the top.
# pandas job: putting the groups of a column in a fixed order (an ordered category) before the chart is drawn.
chart = sdata.chart(table)
chart.draw_bars(x="class", y="marks", sideways=True)
chart.order_y("C", "B", "A")
chart.save("order_y.png")

# ---- Step 10: Put the colour groups in your order
# Here each subject has its own colour. This puts the subjects in the order Science, Maths, English: in the
# legend, in the colours and in the bars side by side.
# pandas job: putting the groups of a column in a fixed order (an ordered category) before the chart is drawn.
chart = sdata.chart(table)
chart.draw_bars(x="class", y="marks", colour="subject")
chart.order_legend("Science", "Maths", "English")
chart.save("order_legend.png")


# ---- What you learned
# You can sort rows, add places (ranks), groups, z-scores, a summary across each row and row numbers, and put
# the groups on a chart in the order you want.
