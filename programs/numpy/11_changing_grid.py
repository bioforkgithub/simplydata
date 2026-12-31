"""Understanding 103 Packages, chapter 6: simplydata and NumPy
Program 11 of 16: Changing a grid

What NumPy is for: NumPy works with numbers that are not in a table: a list of numbers, a grid of numbers
(rows and columns) or a block of numbers with more directions. It does maths on all the numbers at once, very
fast.

What this program does: It changes a grid: keeps and removes rows and columns, by position or by a test,
replaces numbers, finds positions, swaps rows and columns, adds a border, works on the diagonal, and makes
grids of x and y.

Read it from the first line to the last. Each step says in plain words what it does and which NumPy job it is.
You do not need to know NumPy to read it. Run it with: python programs/numpy/11_changing_grid.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table island: the height of a made-up island at each place of a grid, in metres;
# below 0 is the sea.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("island")
table.show_first_rows(3)

# ---- Step 2: Keep some rows
# This makes the grid of heights again and works on a copy. keep_rows_by_position(5, to=9) keeps the rows 5 to
# 9, both included.
# NumPy job: choosing rows of a 2-D array (slicing).
grid = table.get_column("height").make_number_grid(columns=15)
middle = grid.make_copy()
middle.keep_rows_by_position(5, to=9)

# ---- Step 3: Keep some columns
# keep_columns_by_position(5, to=9) keeps the columns 5 to 9 as well: the middle of the island, 5 x 5.
# NumPy job: choosing columns of a 2-D array (slicing).
middle.keep_columns_by_position(5, to=9)
middle.show_first_rows()

# ---- Step 4: Remove a row
# remove_rows_by_position(0) removes the first row.
# NumPy job: deleting rows of a 2-D array.
middle.remove_rows_by_position(0)
print(middle.find_shape())

# ---- Step 5: Remove a column
# remove_columns_by_position(0) removes the first column.
# NumPy job: deleting columns of a 2-D array.
middle.remove_columns_by_position(0)
print(middle.find_shape())

# ---- Step 6: Keep the rows that pass a test
# keep_rows_where() looks at one column, here column 7, and keeps the rows where it is higher than 50.
# NumPy job: choosing rows by a test on one column (boolean indexing).
high = grid.make_copy()
high.keep_rows_where(column=7, is_above=50)
print(high.find_shape())

# ---- Step 7: Remove the rows that pass a test
# remove_rows_where() removes the rows where column 7 is below 20, near the coast.
# NumPy job: removing rows by a test on one column.
dry = grid.make_copy()
dry.remove_rows_where(column=7, is_below=20)
print(dry.find_shape())

# ---- Step 8: Replace numbers that pass a test
# replace_each_number_that() puts 0 in place of every height below 0, so the sea is flat at 0.
# NumPy job: replacing the items of a 2-D array that pass a test.
land = grid.make_copy()
land.replace_each_number_that(is_below=0, with_value=0)
land.show_first_rows(2)

# ---- Step 9: Find the positions of the highest places
# On a grid, find_positions_where() gives a table with the row and the column of each number that passes: here
# the places higher than 125 metres.
# NumPy job: finding the indexes of items that pass a test (argwhere).
grid.find_positions_where(is_above=125).show()

# ---- Step 10: Swap rows and columns
# swap_rows_and_columns() turns each row into a column, the transpose in maths. The grid here has 4 rows and 4
# columns, so its size stays the same, but each number changes places.
# NumPy job: transposing a 2-D array.
middle.show_first_rows(4)
middle.swap_rows_and_columns()
middle.show_first_rows(4)

# ---- Step 11: Add a border
# add_border() puts a border of numbers round the grid, here one row and one column of 0 on each side.
# NumPy job: padding a 2-D array.
middle.add_border(width=1, with_value=0)
print(middle.find_shape())

# ---- Step 12: Get the diagonal
# get_part("diagonal") gives the numbers from the top left corner down to the bottom right: a walk across the
# island from corner to corner.
# NumPy job: taking the diagonal of a 2-D array.
walk = grid.get_part("diagonal")
walk.show()

# ---- Step 13: Replace the diagonal
# replace_part() puts new numbers in a part of the grid. Here the diagonal of the copy becomes 0.
# NumPy job: filling the diagonal of a 2-D array.
road = grid.make_copy()
road.replace_part("diagonal", with_value=0)
road.get_part("diagonal").show()

# ---- Step 14: Make grids of x and y
# sdata.make_coordinate_grids() gives two grids: the x and the y of every point. Here x is 0, 1 or 2 and y is
# 10 or 20, so each grid has 2 rows and 3 columns.
# NumPy job: making coordinate grids (meshgrid).
x_grid, y_grid = sdata.make_coordinate_grids(x=[0, 1, 2], y=[10, 20])
y_grid.show_first_rows()


# ---- What you learned
# You can keep and remove rows and columns by position or by a test, replace numbers, find positions, swap
# rows and columns, add a border, get and replace the diagonal, and make coordinate grids.
