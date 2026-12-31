"""Understanding 103 Packages, chapter 6: simplydata and NumPy
Program 5 of 16: Choosing numbers from a list

What NumPy is for: NumPy works with numbers that are not in a table: a list of numbers, a grid of numbers
(rows and columns) or a block of numbers with more directions. It does maths on all the numbers at once, very
fast.

What this program does: It chooses numbers from a list: by a test, the first and last, at random, by position,
once each, and without the empty ones.

Read it from the first line to the last. Each step says in plain words what it does and which NumPy job it is.
You do not need to know NumPy to read it. Run it with: python programs/numpy/05_choosing_numbers_from_list.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table weather: the temperature, the rain and the wind in three made-up cities in
# each month.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("weather")
table.show_first_rows(3)

# ---- Step 2: Keep the numbers that pass a test
# This keeps the months with more than 100 mm of rain.
# NumPy job: choosing the items of an array that pass a test (boolean indexing).
wet = table.get_column("rain")
wet.keep_each_number_that(is_above=100)
wet.show()

# ---- Step 3: Remove the numbers that pass a test
# This removes the temperatures below 0 and counts what is left.
# NumPy job: removing the items of an array that pass a test.
mild = table.get_column("temperature")
mild.remove_each_number_that(is_below=0)
print(mild.count())

# ---- Step 4: Keep the first numbers
# keep_first_numbers(12) keeps the first 12: the months of the first city.
# NumPy job: taking the first items of an array (slicing).
first = table.get_column("temperature")
first.keep_first_numbers(12)
print(first.count())

# ---- Step 5: Keep the last numbers
# keep_last_numbers(12) keeps the last 12: the months of the last city.
# NumPy job: taking the last items of an array (slicing).
last = table.get_column("temperature")
last.keep_last_numbers(12)
print(last.count())

# ---- Step 6: Keep some numbers at random
# keep_random_numbers() keeps 5 numbers picked at random, in their own order. with_seed=1 gives the same pick
# every time.
# NumPy job: taking a random sample of an array.
some = table.get_column("temperature")
some.keep_random_numbers(5, with_seed=1)
some.show()

# ---- Step 7: Keep numbers by their position
# This keeps the positions 0 to 11 in steps of 3: one month in each season of the first city.
# NumPy job: choosing items by their index (slicing with a step).
seasons = table.get_column("temperature")
seasons.keep_numbers_by_position(0, to=11, step=3)
seasons.show()

# ---- Step 8: Remove numbers by their position
# remove_numbers_by_position("last") removes the last number.
# NumPy job: deleting items by their index.
seasons.remove_numbers_by_position("last")
seasons.show()

# ---- Step 9: Remove numbers that repeat
# remove_duplicate_numbers() keeps each number once, where it first comes.
# pandas job: keeping the unique items of an array.
once = table.get_column("rain")
once.remove_duplicate_numbers()
print(once.count())

# ---- Step 10: Replace numbers that pass a test
# Say the rain gauge could not measure more than 100 mm. replace_each_number_that() makes those months empty.
# NumPy job: replacing the items of an array that pass a test.
gauge = table.get_column("rain")
gauge.replace_each_number_that(is_above=100, with_value=None)
print(gauge.count_empty_numbers())

# ---- Step 11: Remove the empty numbers
# remove_empty_numbers() takes the empty numbers out of the list.
# NumPy job: removing the missing values (NaN) of an array.
gauge.remove_empty_numbers()
print(gauge.count())


# ---- What you learned
# You can keep or remove numbers that pass a test, keep the first, the last or random numbers, keep or remove
# numbers by position, remove repeats, replace numbers that pass a test, and remove empty numbers.
