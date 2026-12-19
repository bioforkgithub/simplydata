"""Understanding 102 Packages, chapter 6: simplydata and NumPy
Program 6 of 16: Sorting, bins and two lists together

What NumPy is for: NumPy works with numbers that are not in a table: a list of numbers, a grid of numbers
(rows and columns) or a block of numbers with more directions. It does maths on all the numbers at once, very
fast.

What this program does: It sorts and reverses numbers, turns them into places, counts them in bins, finds the
positions that pass a test, and works with two lists as sets.

Read it from the first line to the last. Each step says in plain words what it does and which NumPy job it is.
You do not need to know NumPy to read it. Run it with: python programs/numpy/06_sorting_bins_two_lists.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table weather: the temperature, the rain and the wind in three made-up cities in
# each month.
# NumPy job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("weather")
table.show_first_rows(3)

# ---- Step 2: Sort the numbers
# sort(biggest_first=True) puts the rain in order, the wettest month first.
# NumPy job: sorting an array.
rain = table.get_column("rain")
rain.sort(biggest_first=True)
rain.show_first_numbers(5)

# ---- Step 3: Turn the order round
# reverse() turns the order round, so now the driest month comes first.
# NumPy job: reversing an array.
rain.reverse()
rain.show_first_numbers(5)

# ---- Step 4: Turn numbers into places
# turn_into_ranks() gives each number its place, where 1 is the biggest. Numbers that tie share the best
# place.
# NumPy job: ranking the items of an array (NumPy has no ranking word with ties, so simplydata uses pandas
# rank here).
places = table.get_column("temperature")
places.turn_into_ranks()
places.show_first_numbers(5)

# ---- Step 5: Count the numbers in bins
# count_in_bins() counts how many temperatures fall between each pair of edges: below 0, 0 to 10, 10 to 20 and
# 20 to 30.
# NumPy job: counting the items of an array in bins (histogram).
temperatures = table.get_column("temperature")
counts = temperatures.count_in_bins(edges=[-20, 0, 10, 20, 30])
counts.show()

# ---- Step 6: Find the bin of each number
# find_bin_of_each() gives each temperature the number of its bin, where bin 1 is the first.
# NumPy job: finding the bin of each item (digitize).
bins = temperatures.find_bin_of_each(edges=[-20, 0, 10, 20, 30])
bins.show_first_numbers(5)

# ---- Step 7: Find the positions of numbers that pass a test
# find_positions_where() gives the positions, from 0, of the months warmer than 20 degrees.
# NumPy job: finding the indexes of items that pass a test (flatnonzero).
warm_months = temperatures.find_positions_where(is_above=20)
warm_months.show()

# ---- Step 8: Keep the numbers both lists have
# Two short lists: a has 1, 2, 3 and 4, b has 3, 4 and 5. keep_numbers_also_in() keeps the numbers that are in
# both.
# NumPy job: intersecting two arrays as sets (intersect1d).
a = sdata.number_list(1, 2, 3, 4)
b = sdata.number_list(3, 4, 5)
both = a.make_copy()
both.keep_numbers_also_in(b)
both.show()

# ---- Step 9: Remove the numbers the other list has
# remove_numbers_also_in() keeps the numbers of a that b does not have.
# NumPy job: taking the set difference of two arrays (setdiff1d).
only_a = a.make_copy()
only_a.remove_numbers_also_in(b)
only_a.show()

# ---- Step 10: Keep the numbers only one list has
# keep_numbers_in_only_one() keeps the numbers that are in one list but not in both.
# NumPy job: taking the symmetric difference of two arrays (setxor1d).
one_side = a.make_copy()
one_side.keep_numbers_in_only_one(b)
one_side.show()

# ---- Step 11: Join the two lists
# join_numbers_with() gives every different number of both lists, each once.
# NumPy job: taking the union of two arrays (union1d).
all_of_them = a.make_copy()
all_of_them.join_numbers_with(b)
all_of_them.show()


# ---- What you learned
# You can sort, reverse and rank numbers, count them in bins and find the bin of each, find positions, and
# keep the numbers both lists have, one list has, or either list has.
