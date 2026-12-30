"""Understanding 103 Packages, chapter 6: simplydata and NumPy
Program 7 of 16: Yes or no for each number

What NumPy is for: NumPy works with numbers that are not in a table: a list of numbers, a grid of numbers
(rows and columns) or a block of numbers with more directions. It does maths on all the numbers at once, very
fast.

What this program does: It says yes or no for each number, keeps, removes and replaces numbers with those
answers, counts and checks them, and compares two lists.

Read it from the first line to the last. Each step says in plain words what it does and which NumPy job it is.
You do not need to know NumPy to read it. Run it with: python programs/numpy/07_yes_or_no_each.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table weather: the temperature, the rain and the wind in three made-up cities in
# each month.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("weather")
table.show_first_rows(3)

# ---- Step 2: Say yes or no for each number
# turn_into_yes_or_no() gives a new list with yes (True) where the month is warmer than 20 degrees and no
# (False) where it is not.
# NumPy job: testing every item of an array (a boolean array).
temperatures = table.get_column("temperature")
warm = temperatures.turn_into_yes_or_no(is_above=20)
warm.show_first_numbers(8)

# ---- Step 3: Keep the numbers where it says yes
# keep_numbers_where(warm) keeps the temperatures where warm says yes.
# NumPy job: choosing items with a boolean array (boolean indexing).
hot = temperatures.make_copy()
hot.keep_numbers_where(warm)
hot.show()

# ---- Step 4: Remove the numbers where it says yes
# remove_numbers_where(warm) does the opposite and keeps the other months.
# NumPy job: removing items with a boolean array.
rest = temperatures.make_copy()
rest.remove_numbers_where(warm)
print(rest.count())

# ---- Step 5: Replace the numbers where it says yes
# replace_numbers_where() puts 20 in place of every temperature above 20, so no month is warmer than 20.
# NumPy job: replacing items with a boolean array (where).
capped = temperatures.make_copy()
capped.replace_numbers_where(warm, with_value=20)
capped.find_biggest()

# ---- Step 6: Count the numbers that pass a test
# count_numbers_that() counts the months warmer than 20 degrees.
# NumPy job: counting the items that pass a test (count_nonzero).
temperatures.count_numbers_that(is_above=20)

# ---- Step 7: Check if any number passes a test
# check_if_any_number() says whether at least one month is colder than -10 degrees, and gives back True or
# False.
# NumPy job: testing whether any item passes (any).
temperatures.check_if_any_number(is_below=-10)

# ---- Step 8: Check if all numbers pass a test
# check_if_all_numbers() says whether every month is at least -20 degrees.
# NumPy job: testing whether all items pass (all).
temperatures.check_if_all_numbers(is_at_least=-20)

# ---- Step 9: Check if two lists are the same
# check_if_same_as() compares two lists number by number. The capped list differs from the temperatures, so
# the answer is False.
# NumPy job: comparing two arrays (array_equal).
temperatures.check_if_same_as(capped)


# ---- What you learned
# You can make yes or no values from a test, use them to keep, remove or replace numbers, count the numbers
# that pass, check whether any or all pass, and check whether two lists are the same.
