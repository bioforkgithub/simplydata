"""Understanding 103 Packages, chapter 6: simplydata and NumPy
Program 2 of 16: Maths on a list, in words

What NumPy is for: NumPy works with numbers that are not in a table: a list of numbers, a grid of numbers
(rows and columns) or a block of numbers with more directions. It does maths on all the numbers at once, very
fast.

What this program does: It does maths on every number of a list at once, in words: add, subtract, multiply,
divide, powers and roots, minus signs, rounding, logarithms and their opposite.

Read it from the first line to the last. Each step says in plain words what it does and which NumPy job it is.
You do not need to know NumPy to read it. Run it with: python programs/numpy/02_maths_on_list_words.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table weather: the temperature, the rain and the wind in three made-up cities in
# each month.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("weather")
table.show_first_rows(3)

# ---- Step 2: Add a number to every number
# This takes the rain of each month as numbers and adds 5 mm to every one. The list changes, and the first 3
# show the new values.
# NumPy job: adding a number to every item of an array.
rain = table.get_column("rain")
rain.add(5)
rain.show_first_numbers(3)

# ---- Step 3: Take a number away
# subtract(5) takes the 5 away again.
# NumPy job: subtracting a number from every item.
rain.subtract(5)
rain.show_first_numbers(3)

# ---- Step 4: Multiply every number
# times(2) doubles every number.
# NumPy job: multiplying every item by a number.
rain.times(2)
rain.show_first_numbers(3)

# ---- Step 5: Divide every number
# divide_by(2) halves every number, so the rain is back as it was.
# NumPy job: dividing every item by a number.
rain.divide_by(2)
rain.show_first_numbers(3)

# ---- Step 6: Raise every number to a power
# raise_to_power(2) squares every number: 18 becomes 324.
# NumPy job: raising every item to a power.
rain.raise_to_power(2)
rain.show_first_numbers(3)

# ---- Step 7: Take the square root
# The square root undoes the square, so the rain is back again.
# NumPy job: taking the square root of every item.
rain.take_square_root()
rain.show_first_numbers(3)

# ---- Step 8: Take the cube root
# The cube root of 27 is 3, because 3 x 3 x 3 = 27. Unlike the square root, it also works for numbers below 0.
# NumPy job: taking the cube root of every item.
rain.take_cube_root()
rain.show_first_numbers(3)

# ---- Step 9: Take away the minus signs
# This takes the temperatures again. take_absolute_value() takes away every minus sign, so -10.4 becomes 10.4.
# NumPy job: taking the absolute value of every item.
temperatures = table.get_column("temperature")
temperatures.take_absolute_value()
temperatures.show_last_numbers(3)

# ---- Step 10: Round every number
# round_to(0) rounds to whole numbers. A number exactly halfway goes to the even neighbour, as in R and NumPy.
# NumPy job: rounding every item.
temperatures.round_to(0)
temperatures.show_last_numbers(3)

# ---- Step 11: Take the logarithm
# This takes the rain again. take_log() gives the natural logarithm of every number; base=10 or base=2 give
# other logarithms.
# NumPy job: taking the logarithm of every item.
rain = table.get_column("rain")
rain.take_log()
rain.show_first_numbers(3)

# ---- Step 12: Undo the logarithm
# take_exp() is the opposite of take_log(), so the rain comes back.
# NumPy job: taking the exponential of every item.
rain.take_exp()
rain.show_first_numbers(3)


# ---- What you learned
# You can add, subtract, multiply and divide every number, raise to a power, take square and cube roots, take
# away minus signs, round, and take logarithms and undo them.
