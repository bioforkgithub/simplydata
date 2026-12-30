"""Understanding 103 Packages, chapter 6: simplydata and NumPy
Program 1 of 16: Making a list of numbers and looking at it

What NumPy is for: NumPy works with numbers that are not in a table: a list of numbers, a grid of numbers
(rows and columns) or a block of numbers with more directions. It does maths on all the numbers at once, very
fast.

What this program does: It makes lists of numbers, takes a column of the table as numbers, and looks at them:
the first and last, one by its position, how many, how many are empty, their kind and their memory.

Read it from the first line to the last. Each step says in plain words what it does and which NumPy job it is.
You do not need to know NumPy to read it. Run it with: python programs/numpy/01_making_list_numbers_looking.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table weather: the temperature, the rain and the wind in three made-up cities in
# each month.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("weather")
table.show_first_rows(3)

# ---- Step 2: Make a list of numbers
# sdata.number_list() makes a list of numbers from a start, an end and a step. Here it counts from 0 to 100 in
# steps of 25, and the end is included.
# NumPy job: making an array of evenly spaced numbers (arange, linspace).
print(sdata.number_list(0, to=100, step=25))

# ---- Step 3: Make random numbers
# This throws a dice 10 times: whole numbers from 1 to 6. with_seed=1 gives the same numbers every time, so
# you can check your work.
# NumPy job: making random numbers (random.default_rng).
dice = sdata.make_random_numbers(how_many=10, between=[1, 6], whole_numbers=True, with_seed=1)

# ---- Step 4: Show every number
# show() prints every number of the list.
# NumPy job: printing an array.
dice.show()

# ---- Step 5: Take a column as numbers and show the first
# get_column() takes the temperatures out of the table as a list of numbers. show_first_numbers(5) shows the
# first 5.
# NumPy job: looking at the first items of an array.
temperatures = table.get_column("temperature")
temperatures.show_first_numbers(5)

# ---- Step 6: Show the last numbers
# show_last_numbers(3) shows the last 3: the cold end of the year in Frostby.
# NumPy job: looking at the last items of an array.
temperatures.show_last_numbers(3)

# ---- Step 7: Get the number at a position
# Positions count from 0, as in Python, so get_number_at(0) is the first number.
# NumPy job: taking one item of an array by its index.
print(temperatures.get_number_at(0))

# ---- Step 8: Count the numbers
# count() says how many numbers the list has: 12 months for each of 3 cities.
# NumPy job: finding the size of an array.
print(temperatures.count())

# ---- Step 9: Count the empty numbers
# An empty number is a value that is missing. This list has none.
# NumPy job: counting the missing values (NaN) of an array.
print(temperatures.count_empty_numbers())

# ---- Step 10: Find the kind of numbers
# Numbers are whole numbers, decimal numbers, or yes or no. The temperatures have decimals.
# NumPy job: reading the data type (dtype) of an array.
temperatures.find_kind_of_numbers()

# ---- Step 11: See how much memory the numbers take
# Each decimal number takes 8 bytes of the computer's memory, so the 36 numbers take 288 bytes.
# NumPy job: reading the memory an array uses (nbytes).
temperatures.find_memory_used()


# ---- What you learned
# You can make a list of numbers or random numbers, take a column as numbers, show them, take one by its
# position, count them and the empty ones, and find their kind and the memory they take.
