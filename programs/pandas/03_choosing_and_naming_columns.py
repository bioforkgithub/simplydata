"""Understanding 103 Packages, chapter 1: simplydata and pandas
Program 3 of 16: Choosing and naming columns

What pandas is for: pandas works with tables. A table has rows and columns, like a sheet in Excel. With pandas
you can read a table from a file, look at it, choose rows and columns, clean it, sum it up, join it with
another table and save it again.

What this program does: It keeps and removes columns by their names and by their places, renames columns,
makes messy names plain, and moves columns.

Read it from the first line to the last. Each step says in plain words what it does and which pandas job it
is. You do not need to know pandas to read it. Run it with: python
programs/pandas/03_choosing_and_naming_columns.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table fjord_stations: eight places where samples were taken in a made-up fjord. Its
# column names have spaces, capitals and signs, as real files often do.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("fjord_stations")
table.show_first_rows(3)

# ---- Step 2: Keep only some columns
# This keeps the columns you name, in the order you name them, and leaves out the others. Then undo() takes
# the step back, so the next step starts from the whole table again.
# pandas job: choosing columns by their names.
table.keep_columns("Station", "Distance to outfall (km)")
table.show_first_rows(3)
table.undo()

# ---- Step 3: Remove some columns
# This is the opposite: it removes the columns you name and keeps the others.
# pandas job: dropping columns by their names.
table.remove_columns("Fjord")
table.show_first_rows(3)
table.undo()

# ---- Step 4: Keep columns by their place
# This keeps columns 0 to 1, counting from 0 at the left, as Python does. simplydata says which columns they
# were, so you can check.
# pandas job: choosing columns by their position.
table.keep_columns_by_position(0, to=1)
table.undo()

# ---- Step 5: Remove columns by their place
# This removes columns 2 to 3, the latitude and the longitude.
# pandas job: dropping columns by their position.
table.remove_columns_by_position(2, to=3)
table.undo()

# ---- Step 6: Give one column a new name
# This gives the column "Fjord" the new name "Part of fjord".
# pandas job: renaming a column.
table.rename_column("Fjord", to="Part of fjord")
print(table.get_column_names())

# ---- Step 7: Give several columns new names
# This renames two columns at once. You give each old name with its new name.
# pandas job: renaming several columns at once.
table.rename_columns({"Latitude (°N)": "Latitude", "Longitude (°E)": "Longitude"})
print(table.get_column_names())

# ---- Step 8: Make all column names plain
# Names with spaces, capitals and signs are hard to type. This makes every name plain: small letters, no
# signs, and words joined by "_".
# pandas job: cleaning column names.
table.clean_column_names()
print(table.get_column_names())

# ---- Step 9: Move columns
# This moves the column "distance_to_outfall_km" to the start of the table, so it comes first.
# pandas job: changing the order of the columns.
table.move_columns("distance_to_outfall_km", to="start")
table.show_first_rows(3)


# ---- What you learned
# You can keep or remove columns by name or by place, rename one or several columns, make every column name
# plain, and move columns. undo() takes back a step you do not want to keep.
