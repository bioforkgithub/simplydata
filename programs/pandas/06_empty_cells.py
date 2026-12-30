"""Understanding 103 Packages, chapter 1: simplydata and pandas
Program 6 of 16: Empty cells

What pandas is for: pandas works with tables. A table has rows and columns, like a sheet in Excel. With pandas
you can read a table from a file, look at it, choose rows and columns, clean it, sum it up, join it with
another table and save it again.

What this program does: It finds the empty cells of a table, draws a map of them, removes rows and columns
with empty cells, and fills empty cells in different ways.

Read it from the first line to the last. Each step says in plain words what it does and which pandas job it
is. You do not need to know pandas to read it. Run it with: python programs/pandas/06_empty_cells.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table shop: the sales and the customers of two made-up shops on each day for 90
# days. Some cells are empty.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("shop")
table.show_first_rows(3)

# ---- Step 2: Count the empty cells
# This counts the empty cells in each column. With show="patterns" it shows which columns are empty together
# in the same rows.
# pandas job: counting missing values.
table.count_empty_cells_in()
table.count_empty_cells_in(show="patterns")

# ---- Step 3: Show the rows with an empty cell
# This shows each row that has an empty cell, with its row number. The table does not change.
# pandas job: finding the rows with missing values.
table.show_rows_with_empty_cells_in()

# ---- Step 4: Draw a map of the empty cells
# This draws one strip for each column, with the empty cells coloured, and saves the picture. You see at once
# where the gaps are.
# pandas job: finding the missing values of each column (the chart is drawn by seaborn and matplotlib).
chart = sdata.chart(table)
chart.draw_map_of_empty_cells()
chart.save("empty_cells.png")

# ---- Step 5: Remove the rows with an empty cell
# This removes the rows where "sales" is empty. Without a column name, a row goes when any of its cells is
# empty.
# pandas job: dropping the rows with missing values.
table.remove_rows_with_empty_cells_in("sales")
table.undo()

# ---- Step 6: Remove rows that are all empty
# A spreadsheet often has empty rows between blocks of data. This removes the rows in which every cell is
# empty. This table has none, and simplydata says so.
# pandas job: dropping the rows in which every value is missing.
table.remove_rows_that_are_all_empty()

# ---- Step 7: Remove columns that are all empty
# This removes the columns that nobody filled in. Again this table has none.
# pandas job: dropping the columns in which every value is missing.
table.remove_columns_that_are_all_empty()

# ---- Step 8: Fill the empty cells
# This fills the empty cells of "customers" with the median of the column. With with_the="value above" each
# empty cell takes the value of the day before in the same shop instead.
# pandas job: filling in missing values.
table.fill_empty_cells_in("customers", with_the="median")
table.undo()
table.fill_empty_cells_in("customers", with_the="value above", sorted_by="date", for_each_group_in="shop")
table.undo()

# ---- Step 9: Fill the empty cells from another table
# Sometimes the missing values are in another table, for example in a late list from a shop. This fills the
# empty sales of Northgate on two days from such a list. Cells that are filled already never change.
# pandas job: filling in missing values from the matching rows of another table.
late_list = sdata.table({"date": ["2026-01-18", "2026-02-14"], "shop": ["Northgate", "Northgate"],
                         "sales": [410.0, 455.0]})
late_list.turn_into_dates("date")
table.fill_empty_cells_from(late_list, using=["date", "shop"])
table.undo()

# ---- Step 10: Mark the empty cells in a new column
# Before you fill empty cells, it is good to remember where they were. This adds a column that is True where
# "sales" is empty and False where it is filled.
# pandas job: making a yes/no column of missing values.
table.add_is_empty_column("sales_was_empty", from_column="sales")
table.keep_rows_where("sales_was_empty", is_equal_to=True)
table.show()


# ---- What you learned
# You can count the empty cells, show and draw them, remove rows and columns that are empty, fill empty cells
# with a summary, with the value before, or from another table, and mark where they were.
#
# More ways to use these words: fill_empty_cells_in() also takes with_value= (a value of your own) and
# with_the="average", "value below" and more.
