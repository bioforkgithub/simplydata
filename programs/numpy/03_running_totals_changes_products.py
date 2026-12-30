"""Understanding 103 Packages, chapter 6: simplydata and NumPy
Program 3 of 16: Running totals, changes and products

What NumPy is for: NumPy works with numbers that are not in a table: a list of numbers, a grid of numbers
(rows and columns) or a block of numbers with more directions. It does maths on all the numbers at once, very
fast.

What this program does: It makes running totals, changes and slopes, slides a small list along the numbers,
and finds products, the length of a list and the bits of whole numbers.

Read it from the first line to the last. Each step says in plain words what it does and which NumPy job it is.
You do not need to know NumPy to read it. Run it with: python
programs/numpy/03_running_totals_changes_products.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table weather: the temperature, the rain and the wind in three made-up cities in
# each month.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("weather")
table.show_first_rows(3)

# ---- Step 2: Make a running total
# This keeps the rain of the first city, one number for each month. turn_into_running_total() makes each
# number the total so far, so the last one is the rain of the whole year.
# NumPy job: taking the cumulative sum (cumsum).
rain = table.get_column("rain").keep_first_numbers(12)
rain.turn_into_running_total()
rain.show_last_numbers(3)

# ---- Step 3: Find the change from month to month
# turn_into_changes() makes each number its change from the number before. The list gets one number shorter.
# NumPy job: taking the differences between neighbours (diff).
warmth = table.get_column("temperature").keep_first_numbers(12)
warmth.turn_into_changes()
warmth.show()

# ---- Step 4: Find the slope at each month
# turn_into_slopes() says how fast the temperature changes at each month. Unlike the changes, the list keeps
# its length.
# NumPy job: taking the gradient of an array.
slopes = table.get_column("temperature").keep_first_numbers(12)
slopes.turn_into_slopes()
slopes.show()

# ---- Step 5: Slide a small list along the numbers
# convolve_with() slides a small list along the numbers and adds up the products. With three thirds it gives
# the average of each month and its two neighbours; the first and last have only one neighbour, so they come
# out lower.
# SciPy job: convolving two arrays.
smooth = table.get_column("temperature").keep_first_numbers(12)
smooth.convolve_with([1 / 3, 1 / 3, 1 / 3], keep="same")
smooth.show()

# ---- Step 6: Multiply all the numbers together
# find_product() multiplies every number of the list: 1 x 2 x 3 x 4 x 5 = 120.
# NumPy job: taking the product of an array.
sdata.number_list(1, to=5).find_product()

# ---- Step 7: Find the dot product
# The dot product multiplies two lists number by number and adds up: 1 x 4 + 2 x 5 + 3 x 6 = 32.
# NumPy job: taking the dot product of two arrays.
sdata.number_list(1, 2, 3).find_dot_product_with(sdata.number_list(4, 5, 6))

# ---- Step 8: Find the cross product
# The cross product of two lists of 3 numbers is a direction at right angles to both. From east and north, it
# points straight up.
# NumPy job: taking the cross product of two arrays.
sdata.number_list(1, 0, 0).find_cross_product_with(sdata.number_list(0, 1, 0))

# ---- Step 9: Find the length of a list
# find_size() gives the length of a list as one number: the square root of the sum of the squares. For 3 and 4
# it is 5, as for the long side of a triangle.
# NumPy job: taking the norm of an array.
sdata.number_list(3, 4).find_size()

# ---- Step 10: Work on the bits
# A computer keeps a whole number as bits, ones and zeros. "count ones" counts the ones of each number: 3 is
# 11 in bits, so it has 2.
# NumPy job: working on the bits of whole numbers (bitwise words).
bits = sdata.number_list(1, 2, 3, 4)
bits.work_on_bits("count ones")
bits.show()


# ---- What you learned
# You can make a running total, the changes and the slopes, convolve two lists, find the product, the dot
# product, the cross product and the length, and work on bits.
