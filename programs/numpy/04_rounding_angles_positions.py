"""Understanding 103 Packages, chapter 6: simplydata and NumPy
Program 4 of 16: Rounding, angles and positions

What NumPy is for: NumPy works with numbers that are not in a table: a list of numbers, a grid of numbers
(rows and columns) or a block of numbers with more directions. It does maths on all the numbers at once, very
fast.

What this program does: It rounds in different ways, changes the kind of numbers, works with angles, draws
directions round a compass, finds where the biggest and smallest are, and makes a table of every pair.

Read it from the first line to the last. Each step says in plain words what it does and which NumPy job it is.
You do not need to know NumPy to read it. Run it with: python programs/numpy/04_rounding_angles_positions.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table stations: 60 made-up sampling stations at sea, with their place, depth,
# current direction and the zinc in the mud.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("stations")
table.show_first_rows(3)

# ---- Step 2: Round down
# This takes the depth of each station in tens of metres. round_down() rounds every number down to a whole
# number.
# NumPy job: rounding down (floor).
tens = table.get_column("depth").divide_by(10)
down = tens.make_copy()
down.round_down()
down.show_first_numbers(4)

# ---- Step 3: Round up
# round_up() rounds every number up instead.
# NumPy job: rounding up (ceil).
up = tens.make_copy()
up.round_up()
up.show_first_numbers(4)

# ---- Step 4: Keep the whole part
# take_whole_part() drops the decimals. For numbers above 0 it is the same as round_down(); for -2.7 it gives
# -2, and round_down() gives -3.
# NumPy job: truncating to the whole part (trunc).
whole = tens.make_copy()
whole.take_whole_part()
whole.show_first_numbers(4)

# ---- Step 5: Make them whole numbers
# After rounding, the numbers are still decimal numbers with .0 at the end. turn_into_whole_numbers() makes
# them true whole numbers.
# NumPy job: changing the data type to integers (astype).
down.turn_into_whole_numbers()
down.find_kind_of_numbers()

# ---- Step 6: Make them decimal numbers again
# turn_into_decimal_numbers() is the opposite, for example before a division.
# NumPy job: changing the data type to floats (astype).
down.turn_into_decimal_numbers()
down.find_kind_of_numbers()

# ---- Step 7: Change degrees into radians
# The current directions are in degrees. change_angles_to("radians") changes them into radians, the unit of
# angles in maths, where a full turn is about 6.28.
# NumPy job: converting degrees to radians.
directions = table.get_column("current_direction")
directions.change_angles_to("radians")
directions.show_first_numbers(3)

# ---- Step 8: Find the east part of each direction
# The sine of a compass direction is how much it goes east. full_turn=360 says the angles are in degrees.
# NumPy job: taking the sine of every item.
east = table.get_column("current_direction")
east.take_sin(full_turn=360)
east.show_first_numbers(3)

# ---- Step 9: Find the north part of each direction
# The cosine is how much it goes north.
# NumPy job: taking the cosine of every item.
north = table.get_column("current_direction")
north.take_cos(full_turn=360)
north.show_first_numbers(3)

# ---- Step 10: Find the tangent
# The tangent is the sine divided by the cosine. Near 90 degrees it becomes very big.
# NumPy job: taking the tangent of every item.
slope = table.get_column("current_direction")
slope.take_tan(full_turn=360)
slope.show_first_numbers(3)

# ---- Step 11: Draw a rose of directions
# draw_wind_rose() draws a bar round a compass for each 30 degrees, as long as the number of stations whose
# current goes that way.
# matplotlib job: drawing directions as bars round a compass (a polar bar chart).
rose = sdata.chart(table)
rose.draw_wind_rose(direction="current_direction")
rose.save("rose.png")

# ---- Step 12: Find where the biggest number is
# find_where_biggest() gives the position of the biggest zinc value, counting from 0.
# NumPy job: finding the index of the biggest item (argmax).
zinc = table.get_column("zinc")
zinc.find_where_biggest()

# ---- Step 13: Find where the smallest number is
# And the position of the smallest.
# NumPy job: finding the index of the smallest item (argmin).
zinc.find_where_smallest()

# ---- Step 14: Make a table of every pair
# make_pair_table_with() puts each number with each other number, as in a times table: here 1, 2 and 3 times
# 10 and 20.
# NumPy job: taking the outer product of two arrays.
pairs = sdata.number_list(1, 2, 3).make_pair_table_with(sdata.number_list(10, 20))
pairs.show_first_rows()


# ---- What you learned
# You can round down and up, keep the whole part, change numbers into whole or decimal numbers, change degrees
# into radians, take the sine, cosine and tangent, draw a rose of directions, find where the biggest and
# smallest numbers are, and make a table of every pair.
