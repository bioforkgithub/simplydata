"""Understanding 103 Packages, chapter 1: simplydata and pandas
Program 12 of 16: Row after row

What pandas is for: pandas works with tables. A table has rows and columns, like a sheet in Excel. With pandas
you can read a table from a file, look at it, choose rows and columns, clean it, sum it up, join it with
another table and save it again.

What this program does: It adds columns that look at the rows before: the value before, the change, a running
total, a rolling average, a smoothed copy, and numbers for runs of the same value.

Read it from the first line to the last. Each step says in plain words what it does and which pandas job it
is. You do not need to know pandas to read it. Run it with: python programs/pandas/12_row_after_row.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table shop: the sales and the customers of two made-up shops on each day for 90
# days. It keeps the date, the shop and the sales. Some sales are empty, and the words of this program need a
# value on each day, so it fills each empty sale with the median of all the sales.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("shop")
table.keep_columns("date", "shop", "sales")
table.fill_empty_cells_in("sales", with_the="median")
table.show_first_rows(3)

# ---- Step 2: Add the value from the row before
# This adds the sales of the day before, for each shop, with the days in date order. The first day of each
# shop has no day before, so its cell is empty. undo() then takes the new column away again.
# pandas job: shifting a column by one row (a lag).
table.add_previous_value_column("sales_day_before", from_column="sales", for_each_group_in="shop",
                                sorted_by="date")
table.show_first_rows(4)
table.undo()

# ---- Step 3: Add the change from the row before
# This adds the change in sales from the day before: this day minus the day before. With in_percent=True the
# change is in percent.
# pandas job: the difference from the row before.
table.add_change_column("change", from_column="sales", for_each_group_in="shop", sorted_by="date")
table.show_first_rows(4)
table.undo()

# ---- Step 4: Add a running total
# This adds the sales so far: for each day, the total from the first day up to this day, for each shop.
# pandas job: a cumulative sum.
table.add_running_column("sales_so_far", from_column="sales", show="total", for_each_group_in="shop",
                         sorted_by="date")
table.show_first_rows(4)
table.undo()

# ---- Step 5: Add a rolling average
# This adds the average of the last 7 days for each day. needs_at_least=5 asks for at least 5 days in the
# window. The first 4 days have fewer, so their cells stay empty.
# pandas job: a rolling (moving) window.
table.add_rolling_column("week_average", from_column="sales", window=7, needs_at_least=5,
                         for_each_group_in="shop", sorted_by="date")
table.show_first_rows(6)
table.undo()

# ---- Step 6: Add a smoothed copy of a column
# Sales go up and down from day to day. This adds a smoothed copy: each value becomes the average of 5 days,
# with this day in the middle. The first 2 days have no full window, so their cells stay empty.
# pandas job: smoothing a column with a moving average (a centred rolling window).
table.add_smoothed_column("smooth", from_column="sales", sorted_by="date", for_each_group_in="shop")
table.show_first_rows(4)
table.undo()

# ---- Step 7: Number each run of the same value
# First this puts each day into "quiet" or "busy" by its sales. Then it numbers the runs: days in a row with
# the same value share a number, and the number goes up when the value changes.
# pandas job: numbering runs of equal values (a run-length id).
table.add_group_column("busy", from_column="sales", cut_at=[500], names=["quiet", "busy"])
table.add_run_number_column("run", from_column="busy", for_each_group_in="shop", sorted_by="date")
table.show_first_rows(6)


# ---- What you learned
# You can add the value of the row before, the change from it, a running total, a rolling average, a smoothed
# copy and run numbers, also for each group and in the order of a column.
#
# More ways to use these words: add_running_column() and add_rolling_column() take show= with "average",
# "biggest", "standard deviation", "rank" and more, and add_rolling_column() takes window="7 days".
