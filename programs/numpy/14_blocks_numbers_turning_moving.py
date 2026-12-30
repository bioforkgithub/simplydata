"""Understanding 103 Packages, chapter 6: simplydata and NumPy
Program 14 of 16: Blocks of numbers: turning, moving and joining

What NumPy is for: NumPy works with numbers that are not in a table: a list of numbers, a grid of numbers
(rows and columns) or a block of numbers with more directions. It does maths on all the numbers at once, very
fast.

What this program does: It turns, moves, repeats, joins and splits blocks of numbers, and stacks them up.

Read it from the first line to the last. Each step says in plain words what it does and which NumPy job it is.
You do not need to know NumPy to read it. Run it with: python
programs/numpy/14_blocks_numbers_turning_moving.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table island: the height of a made-up island at each place of a grid, in metres;
# below 0 is the sea.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("island")
table.show_first_rows(3)

# ---- Step 2: Swap two directions
# This makes the block of heights by east and north again. swap_directions() makes east and north change
# places.
# NumPy job: swapping two axes (swapaxes).
block = sdata.number_block(table, directions_named=["east", "north"], values="height")
swapped = block.make_copy()
swapped.swap_directions("east", "north")
swapped.find_shape()

# ---- Step 3: Move a direction
# move_direction() moves north to the first place.
# NumPy job: moving an axis (moveaxis).
moved = block.make_copy()
moved.move_direction("north", to_position=0)
moved.find_direction_names()

# ---- Step 4: Turn the block a quarter turn
# rotate() turns the block a quarter turn anticlockwise, as you would turn a picture.
# NumPy job: rotating an n-D array (rot90).
turned = block.make_copy()
turned.rotate(by_quarter_turns=1)
turned.find_direction_names()

# ---- Step 5: Turn one direction round
# reverse(over="north") turns the order of north round, so the island is drawn upside down.
# NumPy job: flipping along an axis (flip).
flipped = block.make_copy()
flipped.reverse(over="north")
print(flipped.get_number_at(east=7, north=0))

# ---- Step 6: Move the numbers round
# move_round_by() moves every number 3 places along east; the ones that fall off the end come round to the
# start.
# NumPy job: rolling along an axis (roll).
rolled = block.make_copy()
rolled.move_round_by(3, over="east")
print(rolled.get_number_at(east=3, north=7))

# ---- Step 7: Put in new numbers
# insert_numbers() puts a line of 0 before the first east position.
# NumPy job: inserting values along an axis (insert).
wider = block.make_copy()
wider.insert_numbers(0, at_position=0, over="east")
wider.find_shape()

# ---- Step 8: Repeat each number
# repeat_each_number(2) repeats each number along north, so 1, 2 becomes 1, 1, 2, 2.
# NumPy job: repeating each item along an axis (repeat).
twice = block.make_copy()
twice.repeat_each_number(2, over="north")
twice.find_shape()

# ---- Step 9: Repeat the whole block
# repeat_whole_block(2) repeats the whole block along east, so 1, 2 becomes 1, 2, 1, 2.
# NumPy job: tiling an n-D array (tile).
tiled = block.make_copy()
tiled.repeat_whole_block(2, over="east")
tiled.find_shape()

# ---- Step 10: Add another block at the end
# add_numbers_from() puts the numbers of another block after the end of one direction. The other directions
# must have the same sizes.
# NumPy job: joining n-D arrays along an axis (concatenate).
joined = block.make_copy()
joined.add_numbers_from(block, over="east")
joined.find_shape()

# ---- Step 11: Split the block into pieces
# split_into_pieces() cuts the block into 3 pieces along east and gives back a list of new blocks. pieces[0]
# is the first piece.
# NumPy job: splitting an n-D array (array_split).
pieces = block.split_into_pieces(3, over="east")
pieces[0].find_shape()

# ---- Step 12: Make one block for each position
# split_into_one_block_per("east") gives a block for each east position: 15 lines from south to north.
# NumPy job: unstacking an n-D array (unstack).
lines = block.split_into_one_block_per("east")
lines[0].find_shape()

# ---- Step 13: Stack blocks up
# sdata.stack_up() puts blocks of the same shape on top of each other, along a new first direction.
# NumPy job: stacking n-D arrays along a new axis (stack).
stacked = sdata.stack_up([block, flipped], as_new_direction="version")
stacked.find_shape()


# ---- What you learned
# You can swap and move directions, rotate and reverse a block, move its numbers round, put in new numbers,
# repeat numbers or the whole block, join two blocks, split a block into pieces, and stack blocks up.
