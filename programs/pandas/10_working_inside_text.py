"""Understanding 103 Packages, chapter 1: simplydata and pandas
Program 10 of 16: Working inside text

What pandas is for: pandas works with tables. A table has rows and columns, like a sheet in Excel. With pandas
you can read a table from a file, look at it, choose rows and columns, clean it, sum it up, join it with
another table and save it again.

What this program does: It works inside the text of a column: it takes parts of the text, splits it into
columns or rows, replaces pieces, adds zeros or other characters, repeats text and breaks long text into
lines.

Read it from the first line to the last. Each step says in plain words what it does and which pandas job it
is. You do not need to know pandas to read it. Run it with: python programs/pandas/10_working_inside_text.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table fjord_samples: 60 water samples from a made-up fjord, with the station, the
# time, the depth and the people on the boat. It keeps four columns, so the table fits on the page.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("fjord_samples")
table.keep_columns("sample_id", "station", "crew", "notes")
table.show_first_rows(3)

# ---- Step 2: Take a part of each text
# The column "crew" holds the initials of the people on the boat, such as "KL;TO". This takes the first 2
# characters, the first person. With matches_pattern= and every_match=True it takes every pair of capital
# letters, one for each person.
# pandas job: taking a part of each text (a substring).
table.add_column_with_part_of_text("first_person", from_column="crew", first_characters=2)
table.add_column_with_part_of_text("people", from_column="crew", matches_pattern="[A-Z]{2}",
                                   every_match=True)
table.show_first_rows(4)

# ---- Step 3: Split a column into two
# This splits the station names such as "St.1" at the dot, into "St" and "1", in two new columns.
# pandas job: splitting a text column into several columns.
table.split_column("station", separator=".", into=["kind", "number"])
table.show_first_rows(3)
table.undo()

# ---- Step 4: Replace a piece of text
# This replaces "St." with "Station " inside every station name, so "St.1" becomes "Station 1".
# pandas job: replacing a piece of text inside each cell.
table.replace_text_in("station", "St.", with_value="Station ")
table.get_different_values_in("station")
table.undo()

# ---- Step 5: Split the cells into rows
# A cell with "KL;TO" holds two people. This gives each person a row of their own, so the table has one row
# for each person on each sample.
# pandas job: splitting a column into rows (one value in each row).
table.split_into_rows("crew", separator=";")
table.show_first_rows(4)
table.undo()

# ---- Step 6: Add zeros in front
# Sample numbers are often written with zeros in front, such as "007". This turns the sample numbers into
# text, and adds zeros until each has 3 characters.
# pandas job: padding text with zeros.
table.turn_into_text("sample_id")
table.add_zeros_in_front_of("sample_id", to_length=3)
table.show_first_rows(3)

# ---- Step 7: Fill text up to a length
# This fills each crew text with dots at the end, until it is 8 characters long.
# pandas job: padding text with a character.
table.fill_text_to_length_in("crew", to_length=8, at="end", with_character=".")
table.show_first_rows(3)
table.undo()

# ---- Step 8: Repeat each text
# This writes each station name twice in its cell.
# pandas job: repeating text.
table.repeat_text_in("station", how_many_times=2)
table.show_first_rows(3)
table.undo()

# ---- Step 9: Break long text into lines
# This puts a line break into the notes, so that no line is longer than 12 characters. It helps long text fit
# in a narrow place, such as a chart label.
# pandas job: wrapping long text into lines.
table.break_text_into_lines_in("notes", line_length=12)
table.keep_rows_where("notes", is_empty=False)
print(table.get_cell_at(row=0, column="notes"))


# ---- What you learned
# You can take a part of each text, split a column into columns or into rows, replace a piece of text, add
# zeros or other characters, repeat text, and break long text into lines.
#
# More ways to use these words: add_column_with_part_of_text() also takes first_characters=, last_characters=,
# after= and position_of=.
