"""Understanding 103 Packages, chapter 8: simplydata and SciPy
Program 21 of 21: Blocks, chances and counting the ways

What SciPy is for: SciPy is a toolbox for science. It has the statistical tests, the named distributions (like
the normal curve), ways to fit lines and curves, to solve equations, to find areas, to filter signals and to
work with grids as matrices or as pictures.

What this program does: It estimates and smooths values in a block, gives it a new size, turns chances into
log-odds and back, and counts the ways to choose and to order.

Read it from the first line to the last. Each step says in plain words what it does and which SciPy job it is.
You do not need to know SciPy to read it. Run it with: python
programs/scipy/21_blocks_chances_counting_ways.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table island: the height of a made-up island at each place of a grid, in metres;
# below 0 is the sea.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("island")
table.show_first_rows(3)

# ---- Step 2: Values between the labels of a block
# This makes a block of the heights with the directions east and north. Then it estimates the height at a
# place between the labels.
# SciPy job: interpolation on a grid of labels (interpn).
block = sdata.number_block(table, directions_named=["east", "north"], values="height")
height = block.find_values_at(east=6.5, north=7.5)
sdata.number_list([height]).show()

# ---- Step 3: Smooth a block
# over= names the directions to smooth along. Each number becomes the average of the 3 by 3 numbers round it.
# SciPy job: a moving average over the block (uniform_filter).
smooth = block.make_copy()
smooth.smooth(over=["east", "north"], window=3)
print(smooth.get_number_at(east=7, north=7))

# ---- Step 4: Give a block a new size
# Each direction gets 29 places in place of 15, and the new numbers are filled in between.
# SciPy job: zooming a block (zoom).
finer = block.make_copy()
finer.change_size_to(east=29, north=29)
finer.find_shape()

# ---- Step 5: Turn chances into log-odds
# A chance of 0.5 has log-odds 0. Chances above 0.5 have log-odds above 0.
# SciPy job: the logit (logit).
chances = sdata.number_list([0.1, 0.5, 0.8])
chances.turn_into_log_odds()
chances.show()

# ---- Step 6: Turn log-odds back into chances
# turn_into_chances() takes the log-odds back to chances from 0 to 1.
# SciPy job: the logistic function (expit).
chances.turn_into_chances()
chances.show()

# ---- Step 7: Count the ways to choose
# How many ways are there to choose 3 hill tops out of 10 for weather stations? The order does not matter.
# SciPy job: counting combinations (comb).
sdata.count_ways_to_choose(3, out_of=10)

# ---- Step 8: Count the ways in order
# Now the order matters: the first station, the second and the third.
# SciPy job: counting permutations (perm).
sdata.count_ways_to_order(3, out_of=10)


# ---- What you learned
# You can estimate values between the labels of a block, smooth it and give it a new size, turn chances into
# log-odds and back, and count the ways to choose and to order.
