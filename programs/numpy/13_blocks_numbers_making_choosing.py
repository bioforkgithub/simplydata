"""Understanding 103 Packages, chapter 6: simplydata and NumPy
Program 13 of 16: Blocks of numbers: making, choosing and saving

What NumPy is for: NumPy works with numbers that are not in a table: a list of numbers, a grid of numbers
(rows and columns) or a block of numbers with more directions. It does maths on all the numbers at once, very
fast.

What this program does: It makes a block of numbers with named directions from the table, looks at it, keeps
and removes positions, changes its shape, adds and removes directions, and saves it.

Read it from the first line to the last. Each step says in plain words what it does and which NumPy job it is.
You do not need to know NumPy to read it. Run it with: python
programs/numpy/13_blocks_numbers_making_choosing.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table island: the height of a made-up island at each place of a grid, in metres;
# below 0 is the sea.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("island")
table.show_first_rows(3)

# ---- Step 2: Make a block of numbers from the table
# A block can have any number of directions, each with a name. sdata.number_block() places each height of the
# table by its east and its north, so the block has two named directions.
# pandas and NumPy job: making an n-D array from a table.
block = sdata.number_block(table, directions_named=["east", "north"], values="height")

# ---- Step 3: Find the shape
# find_shape() gives the size of each direction, in words and as NumPy's shape.
# NumPy job: reading the shape of an n-D array.
block.find_shape()

# ---- Step 4: Count the directions
# count_directions() says how many directions the block has.
# NumPy job: reading the number of dimensions (ndim).
block.count_directions()

# ---- Step 5: Get the number at a place
# get_number_at() takes a position for each direction, by its name. Positions count from 0.
# NumPy job: taking one item of an n-D array by its indexes.
print(block.get_number_at(east=7, north=7))

# ---- Step 6: Keep some positions of one direction
# keep_by_position_in() keeps the east positions 0 to 4, in a copy of the block.
# NumPy job: choosing positions along an axis (take).
west = block.make_copy()
west.keep_by_position_in("east", 0, to=4)
west.find_shape()

# ---- Step 7: Remove some positions of one direction
# remove_by_position_in() removes the first north position.
# NumPy job: deleting positions along an axis.
west.remove_by_position_in("north", 0)
west.find_shape()

# ---- Step 8: Give the block a new shape
# change_shape_to() puts the same 225 numbers in a new shape, row by row: 3 pages of 5 rows and 15 columns.
# NumPy job: reshaping an n-D array.
pages = block.make_copy()
pages.change_shape_to(3, 5, 15)
pages.find_shape()

# ---- Step 9: Add a direction
# add_direction() adds a direction of size 1 with a name. Some tools need it, for example for one picture of a
# set.
# NumPy job: adding an axis of size one (expand_dims).
one = block.make_copy()
one.add_direction("picture")
one.find_shape()

# ---- Step 10: Remove the directions of size 1
# remove_directions_of_size_one() takes such directions away again.
# NumPy job: removing axes of size one (squeeze).
one.remove_directions_of_size_one()
one.find_shape()

# ---- Step 11: Save the block
# save() writes the block to a file. A name that ends in .nc makes a netCDF file, which keeps the names of the
# directions.
# xarray job: saving an n-D array to a file.
block.save("island.nc")


# ---- What you learned
# You can make a block from a table, find its shape and its number of directions, take one number, keep and
# remove positions of a direction, give it a new shape, add and remove directions of size 1, and save it.
