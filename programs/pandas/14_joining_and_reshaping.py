"""Understanding 101 Packages, chapter 1: simplydata and pandas
Program 14 of 16: Joining and reshaping tables

What pandas is for: pandas works with tables. A table has rows and columns, like a sheet in Excel. With pandas
you can read a table from a file, look at it, choose rows and columns, clean it, sum it up, join it with
another table and save it again.

What this program does: It joins a table with other tables, puts tables under or beside each other, and
changes its shape: columns into rows, rows into columns, rows and columns swapped, missing combinations, and
yes/no columns.

Read it from the first line to the last. Each step says in plain words what it does and which pandas job it
is. You do not need to know pandas to read it. Run it with: python programs/pandas/14_joining_and_reshaping.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table weather: the temperature, the rain and the wind in three made-up cities in
# each month. It keeps four columns, so the table fits on the page.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("weather")
table.keep_columns("month", "city", "temperature", "rain")
table.show_first_rows(3)

# ---- Step 2: Join another table
# This types a small table with the height above the sea of each city (made up, like the practice table).
# join_with() brings that column in, matching the rows on the city.
# pandas job: joining two tables on a key column (a merge).
heights = sdata.table({"city": ["Sunnyvale", "Rainbridge", "Frostby"], "height_m": [20, 150, 900]})
table.join_with(heights, using="city")
table.show_first_rows(3)
table.undo()

# ---- Step 3: Add rows from another table
# This puts the rows of another table under this one. The columns are matched by their names.
# pandas job: putting two tables one under the other (concatenating).
new_city = sdata.table({"month": ["Jan"], "city": ["Mistvale"], "temperature": [2.5], "rain": [60]})
table.add_rows_from(new_city)
table.show_last_rows(2)
table.undo()

# ---- Step 4: Add columns from another table
# This puts the columns of another table beside this one, row by row: its first row goes with the first row
# here. So both tables need the same number of rows. It numbers the rows of this table in a second table and
# adds that column.
# pandas job: putting two tables side by side (concatenating columns).
numbers = table.make_copy()
numbers.add_row_number_column("row")
numbers.keep_columns("row")
table.add_columns_from(numbers)
table.show_first_rows(3)
table.undo()

# ---- Step 5: Keep the rows found in another table
# This keeps only the rows whose city is in another table, a list of cities to study. No columns are added.
# pandas job: keeping the rows that have a match in another table (a semi join).
to_study = sdata.table({"city": ["Frostby"]})
table.keep_rows_found_in(to_study, using="city")
table.undo()

# ---- Step 6: Remove the rows found in another table
# This is the opposite: it removes the rows of the cities in the list, and keeps the others.
# pandas job: dropping the rows that have a match in another table (an anti join).
table.remove_rows_found_in(to_study, using="city")
table.undo()

# ---- Step 7: Turn columns into rows
# This turns the columns "temperature" and "rain" into rows. Each value gets its own row, with its old column
# name beside it. This long form is what many charts and models want.
# pandas job: turning a wide table into a long one (melting).
table.gather_into_rows(["temperature", "rain"])
table.show_first_rows(4)
table.undo()

# ---- Step 8: Turn rows into columns
# This is the opposite. It keeps the month, the city and the temperature, then gives each city its own column
# of temperatures: one row for each month.
# pandas job: turning a long table into a wide one (pivoting).
table.keep_columns("month", "city", "temperature")
table.spread_into_columns(names_from="city", values_from="temperature")
table.show_first_rows(4)

# ---- Step 9: Swap rows and columns
# This flips the wide table of the step before: each row becomes a column and each column a row, so each city
# is now a row.
# pandas job: transposing a table.
table.swap_rows_and_columns()
table.show()

# ---- Step 10: Add the missing combinations
# This starts again from the practice table and removes three rows, as if three readings were lost. Then it
# adds back a row for each month and city that is now missing, with an empty temperature.
# pandas job: completing all combinations of some columns.
table = sdata.get_example("weather")
table.keep_columns("month", "city", "temperature")
table.remove_rows_by_position([2, 15, 30])
table.add_missing_combinations_of("month", "city")
table.show_rows_with_empty_cells_in()

# ---- Step 11: Add a yes/no column for each value
# This adds one True/False column for each city: True in the rows of that city. Some models need this form.
# Then it removes two columns, so the table fits on the page.
# pandas job: making indicator columns (one-hot or dummy columns).
table.spread_into_yes_no_columns("city")
table.remove_columns("month", "temperature")
table.show_first_rows(3)


# ---- What you learned
# You can join another table, add its rows or its columns, keep or remove the rows found in it, turn columns
# into rows and rows into columns, swap rows and columns, add missing combinations, and make yes/no columns.
#
# More ways to use these words: join_with() takes keep="all rows from this table", using= with two different
# column names, and match="nearest before" for dates.
