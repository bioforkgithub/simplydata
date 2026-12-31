"""Understanding 103 Packages, chapter 6: simplydata and NumPy
Program 15 of 16: Stretching blocks to fit each other

What NumPy is for: NumPy works with numbers that are not in a table: a list of numbers, a grid of numbers
(rows and columns) or a block of numbers with more directions. It does maths on all the numbers at once, very
fast.

What this program does: It shows how two blocks line up, stretches them to one shape, hides and shows the
notes about it, sums up each line with your own measure, and multiplies blocks by direction name.

Read it from the first line to the last. Each step says in plain words what it does and which NumPy job it is.
You do not need to know NumPy to read it. Run it with: python programs/numpy/15_stretching_blocks_fit_each.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table island: the height of a made-up island at each place of a grid, in metres;
# below 0 is the sea.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("island")
table.show_first_rows(3)

# ---- Step 2: See how two blocks line up
# This makes the block of heights again, and a small block of 15 numbers along north.
# show_how_it_lines_up_with() shows how they line up before they are combined: the small block is used again
# for every east.
# NumPy job: checking how arrays broadcast.
block = sdata.number_block(table, directions_named=["east", "north"], values="height")
weights = sdata.number_block(sdata.number_list(1, to=15), directions_named=["north"])
block.show_how_it_lines_up_with(weights)

# ---- Step 3: Stretch a block
# stretch_to() stretches the small block to the shape of the island by using its numbers again.
# NumPy job: broadcasting an array to a shape (broadcast_to).
stretched = weights.make_copy()
stretched.stretch_to(block)
stretched.find_shape()

# ---- Step 4: Stretch two blocks to one shape
# sdata.stretch_to_same_shape() stretches both blocks, as a sum would, and gives back two new blocks.
# NumPy job: broadcasting arrays against each other (broadcast_arrays).
big, small = sdata.stretch_to_same_shape(block, weights)
small.find_shape()

# ---- Step 5: Hide the notes about stretching
# When blocks are combined, a note says which numbers were used again. sdata.hide_stretching_notes() stops
# those notes.
# simplydata's own job: switching off the broadcasting notes.
sdata.hide_stretching_notes()

# ---- Step 6: Show the notes again
# sdata.show_stretching_notes() brings them back. They are on unless you hide them.
# simplydata's own job: switching on the broadcasting notes.
sdata.show_stretching_notes()

# ---- Step 7: Sum up each line with your own measure
# find_summary() runs a function you write along a direction. This one gives the last height along north minus
# the first, one number for each east.
# NumPy job: applying a function along an axis.
def rise(numbers):
    return numbers[-1] - numbers[0]
block.find_summary(by_running=rise, over="north").show()

# ---- Step 8: Multiply and add up by direction name
# find_dot_product_with() multiplies the two blocks where north matches and adds up over north. It gives one
# number for each east.
# NumPy job: multiplying and summing over named axes (einsum).
block.find_dot_product_with(weights, over=["north"]).show()


# ---- What you learned
# You can see how blocks line up, stretch one block or two, hide and show the stretching notes, run your own
# measure along a direction, and multiply and add up blocks by direction name.
