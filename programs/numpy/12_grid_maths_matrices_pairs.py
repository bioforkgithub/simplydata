"""Understanding 103 Packages, chapter 6: simplydata and NumPy
Program 12 of 16: Grid maths: matrices and pairs

What NumPy is for: NumPy works with numbers that are not in a table: a list of numbers, a grid of numbers
(rows and columns) or a block of numbers with more directions. It does maths on all the numbers at once, very
fast.

What this program does: It does grid maths: multiplies grids as matrices, finds the determinant, rank, size
and condition number, sums up each row with your own measure, does row and column steps, adds rows and
columns, and picks numbers at pairs.

Read it from the first line to the last. Each step says in plain words what it does and which NumPy job it is.
You do not need to know NumPy to read it. Run it with: python programs/numpy/12_grid_maths_matrices_pairs.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table island: the height of a made-up island at each place of a grid, in metres;
# below 0 is the sea.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("island")
table.show_first_rows(3)

# ---- Step 2: Multiply two grids as matrices
# This makes a small square grid. multiply_as_matrix_by() multiplies it by itself as matrices: each number of
# the answer is a row times a column, added up.
# NumPy job: multiplying matrices (matmul).
square = sdata.number_grid([[2, 1], [1, 2]])
answer = square.multiply_as_matrix_by(square)
answer.show_first_rows()

# ---- Step 3: Find the determinant
# The determinant is one number of a square grid. When it is 0, the grid has no inverse.
# SciPy job: taking the determinant of a matrix.
square.find_determinant()

# ---- Step 4: Find the rank
# The rank says how many rows are left when you take away every row that can be made from the rows before it.
# Here no row can, so both are left.
# NumPy job: taking the rank of a matrix.
square.find_rank()

# ---- Step 5: Find the size of a grid
# find_size() gives the size of the whole grid as one number: the square root of the sum of all the squares.
# In maths this is the Frobenius norm.
# NumPy job: taking the norm of a matrix.
square.find_size()

# ---- Step 6: Find the condition number
# The condition number says how much the grid can blow up small errors. Near 1 is safe.
# NumPy job: taking the condition number of a matrix.
square.find_condition_number()

# ---- Step 7: Sum up each row with your own measure
# find_summary() runs a small function you write on each row. This one gives the last height of the row minus
# the first, so you see how much higher the north end of each line is than its south end. in_each="row" runs
# it along each row.
# NumPy job: applying a function along each row (apply_along_axis).
island = table.get_column("height").make_number_grid(columns=15)
def rise(numbers):
    return numbers[-1] - numbers[0]
island.find_summary(by_running=rise, in_each="row").show()

# ---- Step 8: Swap two rows
# do_row_step("swap") makes two rows change places, as in solving equations by hand.
# NumPy job: doing a row operation.
square.do_row_step("swap", rows=[0, 1])
square.show_first_rows()

# ---- Step 9: Multiply a column
# do_column_step("multiply") multiplies every number of column 1 by 2.
# NumPy job: doing a column operation.
square.do_column_step("multiply", column=1, by=2)
square.show_first_rows()

# ---- Step 10: Add a row
# add_rows() puts a new row at the end of the grid.
# NumPy job: adding rows to a 2-D array (insert, vstack).
square.add_rows([[5, 5]])
square.show_first_rows()

# ---- Step 11: Add a column
# add_columns() puts a new column at the right. It needs one number for each of the 3 rows.
# NumPy job: adding columns to a 2-D array (insert, hstack).
square.add_columns([[9, 9, 9]])
square.show_first_rows()

# ---- Step 12: Get numbers at pairs of rows and columns
# get_numbers_at_pairs() gives the heights at three places of the island: row 0 with column 0, row 7 with
# column 7, and row 14 with column 14.
# NumPy job: taking items at pairs of indexes (fancy indexing).
island.get_numbers_at_pairs(rows=[0, 7, 14], columns=[0, 7, 14]).show()

# ---- Step 13: Get one number from each row
# get_numbers_from_each_row_at() takes one number from each row, at its own column. Here every row gives its
# number at column 7.
# NumPy job: taking items along an axis (take_along_axis).
island.get_numbers_from_each_row_at(columns=[7] * 15).show()


# ---- What you learned
# You can multiply matrices, find the determinant, rank, size and condition number, run your own measure on
# each row, swap rows and multiply columns, add rows and columns, and take numbers at pairs or one from each
# row.
