"""Understanding 103 Packages, chapter 6: simplydata and NumPy
Program 10 of 16: Making a grid of numbers and looking at it

What NumPy is for: NumPy works with numbers that are not in a table: a list of numbers, a grid of numbers
(rows and columns) or a block of numbers with more directions. It does maths on all the numbers at once, very
fast.

What this program does: It makes grids of numbers, turns the heights of the island into a grid, and looks at
it: its size, its first and last rows, one number, one row, one column and all the numbers.

Read it from the first line to the last. Each step says in plain words what it does and which NumPy job it is.
You do not need to know NumPy to read it. Run it with: python programs/numpy/10_making_grid_numbers_looking.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table island: the height of a made-up island at each place of a grid, in metres;
# below 0 is the sea.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("island")
table.show_first_rows(3)

# ---- Step 2: Make a grid of numbers
# A grid has rows and columns. sdata.number_grid() makes one from lists of rows: here 2 rows of 3 numbers.
# NumPy job: making a 2-D array.
print(sdata.number_grid([[1, 2, 3], [4, 5, 6]]))

# ---- Step 3: Turn a list into a grid
# The heights of the island come as one list of 225 numbers. make_number_grid(columns=15) cuts it into rows of
# 15, so each row is one line of the island from south to north.
# NumPy job: reshaping a 1-D array into a 2-D array.
heights = table.get_column("height")
grid = heights.make_number_grid(columns=15)

# ---- Step 4: Count the rows
# count_rows() says how many rows the grid has.
# NumPy job: reading the number of rows of a 2-D array.
print(grid.count_rows())

# ---- Step 5: Count the columns
# count_columns() says how many columns.
# NumPy job: reading the number of columns of a 2-D array.
print(grid.count_columns())

# ---- Step 6: Find the shape
# find_shape() gives both at once: (rows, columns).
# NumPy job: reading the shape of a 2-D array.
print(grid.find_shape())

# ---- Step 7: Show the first rows
# show_first_rows(3) shows the first 3 rows: the west coast, mostly sea.
# NumPy job: looking at the first rows of a 2-D array.
grid.show_first_rows(3)

# ---- Step 8: Show the last rows
# show_last_rows(3) shows the last 3 rows: the east coast.
# NumPy job: looking at the last rows of a 2-D array.
grid.show_last_rows(3)

# ---- Step 9: Get the number at a row and column
# get_number_at() gives one number. Rows and columns count from 0, so row 7, column 7 is the middle of the
# island.
# NumPy job: taking one item of a 2-D array by its indexes.
print(grid.get_number_at(row=7, column=7))

# ---- Step 10: Get one row
# get_row(7) gives the middle row as a list of numbers.
# NumPy job: taking one row of a 2-D array.
print(grid.get_row(7))

# ---- Step 11: Get one column
# get_column(7) gives the middle column.
# NumPy job: taking one column of a 2-D array.
print(grid.get_column(7))

# ---- Step 12: Get all the numbers as one list
# get_all_numbers() gives every number of the grid as one list, row by row.
# NumPy job: flattening a 2-D array.
everything = grid.get_all_numbers()
print(everything.count())


# ---- What you learned
# You can make a grid, turn a list into a grid, count its rows and columns, find its shape, show its first and
# last rows, take one number, one row or one column, and take all the numbers as a list.
