"""Understanding 103 Packages, chapter 2: simplydata and Polars
Program 1 of 1: The same table on a fast engine

What Polars is for: Polars also works with tables, like pandas, but it is built for speed and for very big
tables. simplydata uses the same words for a Polars table, so you only need to say that you want the fast
engine.

What this program does: It reads a table on the fast engine, Polars, hands the table to other tools as Polars
or pandas, and adds columns with the same words as on pandas.

Read it from the first line to the last. Each step says in plain words what it does and which Polars job it
is. You do not need to know Polars to read it. Run it with: python
programs/polars/01_same_table_fast_engine.py
"""
import simplydata as sdata


# ---- Step 1: Read the table on the fast engine
# This saves the practice table shop (two made-up shops) as a CSV file, and reads it back with fast=True, so
# the table runs on Polars. A CSV file keeps dates as text, so turn_into_dates() makes them dates again. The
# words you use do not change.
# Polars job: reading a table from a file into a Polars table.
table = sdata.get_example("shop")
table.save("shop.csv")
table = sdata.table("shop.csv", fast=True)
table.turn_into_dates("date")
table.show_first_rows(3)

# ---- Step 2: Hand the table to a Polars tool
# simplydata words never need this. It is for another Python tool that wants a plain Polars table: df is a
# copy, so changes to df never change the table.
# Polars job: giving back the table as a plain Polars table.
df = table.as_polars()

# ---- Step 3: Hand the table to a pandas tool
# In the same way, as_pandas() gives a copy of the table as a plain pandas table, for a tool that wants
# pandas.
# Polars job: turning a Polars table into a pandas table (a copy).
df = table.as_pandas()

# ---- Step 4: Add a column worked out from other columns
# This adds the sales for each customer: the sales divided by the customers. The formula uses the names of the
# columns, and the word is the same on both engines.
# Polars job: adding a column from an expression on other columns.
table.add_column("sales_per_customer", "sales / customers")
table.show_first_rows(3)

# ---- Step 5: Add the weekday of each date
# This adds the name of the weekday of each date. Then count_each() counts the rows of each weekday: each day
# has two rows, one for each shop.
# Polars job: taking a part out of each date.
table.add_column_with_part_of_date("weekday", from_column="date", part="weekday name")
table.count_each("weekday")


# ---- What you learned
# You can read a table on the fast engine with fast=True, hand it to other tools as a Polars or pandas table,
# and use the same words as always, such as add_column() and add_column_with_part_of_date().
