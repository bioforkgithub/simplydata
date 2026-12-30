"""Understanding 103 Packages, chapter 1: simplydata and pandas
Program 7 of 16: Changing the kind of values in a column

What pandas is for: pandas works with tables. A table has rows and columns, like a sheet in Excel. With pandas
you can read a table from a file, look at it, choose rows and columns, clean it, sum it up, join it with
another table and save it again.

What this program does: It changes the kind of values in a column: text into numbers, numbers into text, text
into dates, numbers into lengths of time, text into categories, and values into yes or no. Then it replaces
values, rounds numbers and changes a column with a formula.

Read it from the first line to the last. Each step says in plain words what it does and which pandas job it
is. You do not need to know pandas to read it. Run it with: python
programs/pandas/07_changing_kinds_of_values.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table marks: the made-up marks of 18 students in three subjects.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("marks")
table.show_first_rows(3)

# ---- Step 2: Turn text into numbers
# The marks table is clean, so this step types a small messy table of prices. With show_problems=True,
# simplydata first shows the cells that are not numbers and changes nothing. Then turn_into_numbers() reads
# "1,200" and " 3 " as numbers, and "n/a" becomes an empty cell.
# pandas job: converting a column of text to numbers.
prices = sdata.table({"price": ["12.5", "1,200", " 3 ", "n/a"]})
prices.turn_into_numbers("price", show_problems=True)
prices.turn_into_numbers("price")
prices.show()

# ---- Step 3: Turn numbers into text
# This turns the heights into text. Text is not counted or averaged; describe_columns() shows the new kind.
# Then undo() makes them numbers again.
# pandas job: converting a column to text.
table.turn_into_text("height")
table.describe_columns()
table.undo()

# ---- Step 4: Turn text into dates
# Dates are often typed as text, in different ways. This small table has three dates and one word.
# turn_into_dates() reads the dates, and the cell that is not a date becomes empty.
# pandas job: converting a column of text to dates.
days = sdata.table({"when": ["15/03/2026", "16/03/2026", "2026-05-01", "soon"]})
days.turn_into_dates("when")
days.show()

# ---- Step 5: Turn numbers into lengths of time
# The column "hours" holds hours of study as plain numbers. counted_in="hours" turns them into lengths of
# time, which can be added to dates. Then undo() makes them plain numbers again.
# pandas job: converting a column to lengths of time (durations).
table.turn_into_lengths_of_time("hours", counted_in="hours")
table.show_first_rows(3)
table.undo()

# ---- Step 6: Turn text into categories in your order
# A category column holds a fixed list of values in an order you give. Here the subjects get the order Maths,
# Science, English, and sorting then follows that order instead of A to Z.
# pandas job: making an ordered category column.
table.turn_into_categories("subject", in_order=["Maths", "Science", "English"])
table.sort_by("subject")
table.show_first_rows(4)

# ---- Step 7: Turn a column into yes or no
# This turns each mark into True when it is 50 or more and False when it is not. It takes the same conditions
# as keep_rows_where(), but every row stays. Then undo() brings the marks back.
# pandas job: converting a column to True and False values by a condition.
table.turn_into_yes_or_no("marks", is_at_least=50)
table.show_first_rows(3)
table.undo()

# ---- Step 8: Replace a value
# This replaces the value "Maths" with "Mathematics" in the column "subject". The subjects are categories now,
# with a fixed list of values, so it first turns them back into plain text.
# pandas job: replacing values in a column.
table.turn_into_text("subject")
table.replace_values_in("subject", "Maths", with_value="Mathematics")
table.show_first_rows(3)

# ---- Step 9: Round numbers
# This rounds the hours to whole numbers (0 decimal places).
# pandas job: rounding the numbers of a column.
table.round_numbers_in("hours", 0)
table.show_first_rows(3)

# ---- Step 10: Change the values of a column
# This changes every mark with a small formula: the mark divided by 10, so 61 becomes 6.1. A formula can use
# the names of other columns too.
# pandas job: changing a column with a calculation.
table.change_column("marks", "marks / 10")
table.show_first_rows(3)


# ---- What you learned
# You can turn text into numbers, dates or categories in your order, turn numbers into text or lengths of
# time, turn values into yes or no, replace values, round numbers, and change a column with a formula.
#
# More ways to use these words: turn_into_text() takes written_like= to write dates the way you want, and
# round_numbers_in() takes significant_figures=.
