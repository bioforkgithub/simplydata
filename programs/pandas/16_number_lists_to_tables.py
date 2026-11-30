"""Understanding 99 Packages, chapter 1: simplydata and pandas
Program 16 of 16: From lists of numbers to tables

What pandas is for: pandas works with tables. A table has rows and columns, like a sheet in Excel. With pandas
you can read a table from a file, look at it, choose rows and columns, clean it, sum it up, join it with
another table and save it again.

What this program does: It goes between lists of numbers and tables: it fills and counts a list, turns a list
into a table, saves a list, puts a fitted distribution in a table, and turns a table into a block of numbers.

Read it from the first line to the last. Each step says in plain words what it does and which pandas job it
is. You do not need to know pandas to read it. Run it with: python
programs/pandas/16_number_lists_to_tables.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table weather: the temperature, the rain and the wind in three made-up cities in
# each month.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("weather")
table.show_first_rows(3)

# ---- Step 2: Fill the empty numbers in a list
# The weather table has no empty cells, so this step types a short list of readings with two gaps.
# fill_empty_numbers() fills each gap with the average of the list.
# pandas job: filling in missing values of a list.
readings = sdata.number_list([12, None, 9, None, 18])
readings.fill_empty_numbers(with_the="average")
readings.show()

# ---- Step 3: Count each number
# This takes the month numbers from the weather table and counts each one: each month is there 3 times, once
# for each city.
# pandas job: counting the values of a list (a frequency table).
month_numbers = table.get_column("month_number")
month_numbers.count_each()

# ---- Step 4: Turn a list of numbers into a table
# This takes the rain as a list of numbers, and turns the list back into a table with one column, "rain". Then
# every table word works on it.
# pandas job: making a table from a list of values.
rain = table.get_column("rain")
rain_table = rain.turn_into_table(name="rain")
rain_table.show_first_rows(3)

# ---- Step 5: Save a list of numbers
# This saves the list of rain values as a CSV file. The ending of the file name decides the kind of file.
# pandas job: writing a list of values to a file.
rain.save("rain.csv")

# ---- Step 6: Put a fitted distribution in a table
# This fits a gamma distribution, a curve often used for rain, to the rain values. Then turn_into_table() puts
# the fit into a table of one row: the name, its parameters and how well it fits. Here the table keeps four of
# its columns, so it fits on the page.
# pandas job: putting results into a table of one row.
fit = rain.fit_distribution("gamma")
fit_table = fit.turn_into_table()
fit_table.keep_columns("distribution", "shape", "rate", "AIC")
fit_table.show()

# ---- Step 7: Turn a table into a block of numbers
# A block of numbers has directions instead of columns. This turns the temperatures into a block with two
# directions: the city and the month number.
# pandas job: reading the values of a table into a block of numbers by their labels (unstacking).
block = sdata.number_block(table, directions_named=["city", "month_number"], values="temperature")
block.find_shape()


# ---- What you learned
# You can fill the gaps in a list of numbers, count each number, turn a list into a table, save a list, put a
# fitted distribution in a table, and turn a table into a block of numbers.
