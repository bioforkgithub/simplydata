"""The text of the book "Understanding N Packages": one reviewed entry for every word, written by hand.

Each word has one Step: a plain title, one to three short sentences in simple English, the job of the package in
everyday words (the "pandas job:" line), and the simplydata lines that do it on the program's practice table.
docs/make_book.py puts print(...) around a line that gives back a value and prints nothing, so the lines here are
written without print. Only simplydata words are used: never pandas, NumPy or matplotlib, and never pandas to read
a result. tests/test_book.py fails when a word of a built chapter has no entry here.

PROGRAMS holds, for each program, what it does (opening), the step that reads its practice table (setup; None when
its first word reads the table), the "What you learned" text, if needed a "More ways to use these words" line, and
extra steps that come after the steps of the words (extra): steps that teach a way of working, not a new word. A
step can carry a box: one key sentence, shown as a highlighted box in the PDF and as a comment block in the program.
"""

from __future__ import annotations

from typing import NamedTuple


class Step(NamedTuple):
    title: str
    text: str
    job: str
    code: str
    own: bool = False  # True: simplydata's own job (no package underneath does it)
    box: str = ""      # a key sentence, shown in a box (PDF) or a comment block (program)


class ProgramText(NamedTuple):
    opening: str
    setup: Step | None
    learned: str
    more: str = ""
    extra: tuple = ()  # steps after the steps of the words: ways of working with words already taught


def _read(name: str, about: str, extra: str = "") -> Step:
    """The first step of most programs: read the practice table."""
    return Step("Read the practice table",
                f"This reads the practice table {name}: {about}" + (" " + extra if extra else ""),
                "reading a table from a file (here, a file that comes with simplydata).",
                f'table = sdata.get_example("{name}")' + ("\ntable.show_first_rows(3)" if not extra else ""))


# ------------------------------------------------------------------------------------------------ the front matter
FRONT = {
    "how": (
        "simplydata gives you plain words for data science. Underneath, it hands each job to a well-known package: "
        "pandas for tables, seaborn and matplotlib for charts, NumPy for numbers, SciPy and statsmodels for "
        "statistics, SymPy for exact maths, and R packages where Python has no method of its own. This book shows "
        "you those packages through simplydata. Each chapter is about one package. It says in simple words what the "
        "package is for, and then gives small programs, one for each kind of job. Each program reads one practice "
        "table that comes with simplydata, so it runs anywhere, without files of your own. Every program is in the "
        "folder programs/ of simplydata on GitHub. You can run it as it is, for example: "
        "python programs/pandas/01_reading_and_looking.py"),
    "step": (
        "A program is a list of steps. Each step has a title, one to three short sentences that say what it does, "
        "and a line that names the job of the package underneath in everyday words. Then come the simplydata lines "
        "that do the job. You never see the code of the package itself: the job line tells you what it does for you."),
    "print": (
        "Most simplydata words print their own answer in a sentence, such as \"Kept 43 of 54 rows where marks is above 50.\" A word that only "
        "gives back a value, such as a list of column names, has print(...) around it, so you see the value. Under "
        "each step, the book shows what the step printed when the book was made."),
}

# ------------------------------------------------------------------------------------------------ chapter openings
CHAPTERS = {
    "pandas": (
        "pandas is the package most people use for tables in Python. simplydata runs its table words on pandas "
        "(and on Polars, when you ask for the fast engine). The 16 programs of this chapter go from reading a table "
        "to cleaning it, summing it up, joining it with another table and saving it. Each program can be read on "
        "its own. Most words that change a table say what they changed, and table.undo() takes the last change back, "
        "so you can try things without fear."),
    "simplydata": (
        "These words belong to simplydata itself: no other package does their work. They help you find words, read "
        "help and lessons, follow the 30-day guide, and see which packages did the work for you. Each step says "
        "\"simplydata's own job\"."),
    "polars": (
        "Polars works with tables, as pandas does, but it is made for speed and for very big tables. simplydata "
        "uses the same words for a Polars table, so the only new thing is how to choose the fast engine."),
    "duckdb": (
        "DuckDB is a small database that runs inside Python, on this computer only. It answers questions written "
        "in SQL, about a table you have or about files, without a server."),
    "seaborn": (
        "seaborn draws the everyday charts of statistics from a table. You name the columns, and it makes the "
        "groups, sums them up and chooses the colours. The 5 programs of this chapter go from a first chart to "
        "colours, legends and extra axes. Every chart is saved as a picture, and the book shows it under the step."),
    "matplotlib": (
        "matplotlib draws every chart of simplydata. The seaborn chapter drew the charts; this chapter finishes "
        "them: the titles and the axes, the ticks and the legend, the size and the look, and the special charts "
        "such as pies, maps, 3D and survival curves. Its 13 programs each save their charts as pictures, and the "
        "book shows them under the steps."),
    "numpy": (
        "NumPy works with numbers outside a table: a list, a grid of rows and columns, or a block with more "
        "directions. Its 16 programs go from a first list to grids, blocks, curves and simple systems. A program "
        "takes its numbers from a practice table, so the numbers are real, and then works on them with NumPy."),
    "xarray": (
        "xarray gives the directions of a block names and labels, such as time, depth or place. Its one program "
        "chooses by label, averages along a named direction, and reads and saves netCDF files, the usual files of "
        "weather and ocean data."),
}

# ------------------------------------------------------------------------------------------------ the steps
STEPS = {
    # ---------------------------------------------------------------- 1.1 Reading a table and looking at it
    "sdata.get_example": Step(
        "Get a practice table",
        "simplydata comes with small practice tables, so you can start without a file of your own. This gets the "
        "table of school marks. Each row is the mark of one student in one subject.",
        "reading a table from a file (here, a file that comes with simplydata).",
        'table = sdata.get_example("marks")'),
    "sdata.table": Step(
        "Read a table from your own file",
        "This saves the practice table as a CSV file in your folder, and then reads it back with sdata.table(). "
        "This is how you read your own files: give the file name, and its ending (.csv, .xlsx ...) tells "
        "simplydata what kind of file it is. separator= says which sign is between the columns.",
        "reading a table from a CSV or Excel file.",
        'table.save("my_marks.csv")\ntable = sdata.table("my_marks.csv", separator=",")'),
    "table.show_first_rows": Step(
        "Look at the first rows",
        "This shows the first 3 rows. The rows are numbered from 0, the way Python counts, so the first row is row 0.",
        "looking at the top of a table.",
        "table.show_first_rows(3)"),
    "table.show_last_rows": Step(
        "Look at the last rows",
        "This shows the last 3 rows, with their row numbers in the whole table.",
        "looking at the bottom of a table.",
        "table.show_last_rows(3)"),
    "table.show": Step(
        "Look at the whole table",
        "This shows every row and every column. A long table takes many lines, so with rows= you can ask for "
        "only the first rows.",
        "showing a whole table.",
        "table.show(rows=6)"),
    "table.get_column_names": Step(
        "See the names of the columns",
        "This gives the names of all columns, from left to right.",
        "finding the column names.",
        "table.get_column_names()"),
    "table.describe_columns": Step(
        "Describe every column",
        "For each column, this shows what kind of values it holds and how many cells are empty. For numbers it "
        "also shows the smallest, the biggest and the average.",
        "a quick summary of every column of a table.",
        "table.describe_columns()"),
    "table.count_rows": Step(
        "Count the rows",
        "This says how many rows the table has. With for_each_group_in= it counts the rows of each group, here "
        "of each class.",
        "finding the number of rows, in the whole table or in each group.",
        'table.count_rows()\ntable.count_rows(for_each_group_in="class")'),
    "table.count_columns": Step(
        "Count the columns",
        "This says how many columns the table has.",
        "finding the number of columns.",
        "table.count_columns()"),
    "table.find_memory_used": Step(
        "See how much memory the table takes",
        "This keeps two columns of whole numbers, and find_memory_used() gives how much of the computer's memory "
        "they take, in bytes, which helps when a table is very big. The number differs a little from one computer "
        "or pandas version to another, so hide_answer_lines() keeps it quiet here: in your own script, leave out "
        "the with line to see it. Then undo() brings the other columns back.",
        "measuring the memory a table uses.",
        'table.keep_columns("marks", "height")\nwith sdata.hide_answer_lines():\n    memory = table.find_memory_used()\ntable.undo()'),

    # ---------------------------------------------------------------- 1.2 Taking out one piece, and checking a table
    "table.get_column": Step(
        "Take one column",
        "This takes the column \"marks\". A column of numbers becomes a list of numbers, so you can use number "
        "words on it next, such as find_average().",
        "choosing one column.",
        'marks = table.get_column("marks")\nmarks.find_average()'),
    "table.get_row": Step(
        "Take one row",
        "This takes row 2 and gives each column name with its value. Rows count from 0, so row 2 is the third row.",
        "choosing one row by its position.",
        "table.get_row(2)"),
    "table.get_cell_at": Step(
        "Take one cell",
        "This takes the value in row 2 of the column \"marks\".",
        "choosing one value by its row and its column.",
        'table.get_cell_at(row=2, column="marks")'),
    "table.get_cell_where": Step(
        "Take one cell by a condition",
        "Often you know the row by its values, not by its place. This takes Ben's mark in Science: the condition "
        "picks exactly one row, and column= names the column.",
        "choosing one value by a condition on the rows and the name of the column.",
        'table.get_cell_where(\'name == "Ben" and subject == "Science"\', column="marks")'),
    "table.check_if_all_values_in": Step(
        "Check that every value meets a condition",
        "This checks whether every mark is above 40. The answer is yes or no, and for no it says how many values "
        "fail and where the first one is.",
        "testing a condition on every value of a column.",
        'table.check_if_all_values_in("marks", is_above=40)'),
    "table.check_if_any_value_in": Step(
        "Check whether any value meets a condition",
        "This checks whether at least one mark is above 95.",
        "testing whether a condition is true for at least one value of a column.",
        'table.check_if_any_value_in("marks", is_above=95)'),
    "table.check_if_sorted_by": Step(
        "Check whether the rows are in order",
        "This checks whether the rows are in order of a column, smallest first (for text: A to Z). The names are "
        "in order, the marks are not.",
        "testing whether a column is sorted.",
        'table.check_if_sorted_by("name")\ntable.check_if_sorted_by("marks")'),
    "table.check_if_same_as": Step(
        "Check whether two tables are the same",
        "This makes a second copy of the marks and changes it a little: every mark above 90 becomes 90. Then it "
        "checks whether the two tables are the same. They are not, and simplydata names the first difference.",
        "testing whether two tables are equal.",
        'other = sdata.get_example("marks")\nother.replace_values_in("marks", is_above=90, with_value=90)\n'
        "table.check_if_same_as(other)"),
    "table.show_differences_from": Step(
        "Show every difference between two tables",
        "This shows each cell that is not the same in the two tables: its row, its column, the value here and the "
        "value in the other table.",
        "comparing two tables cell by cell.",
        "table.show_differences_from(other)"),

    # ---------------------------------------------------------------- 1.3 Choosing and naming columns
    "table.keep_columns": Step(
        "Keep only some columns",
        "This keeps the columns you name, in the order you name them, and leaves out the others. Then undo() takes "
        "the step back, so the next step starts from the whole table again.",
        "choosing columns by their names.",
        'table.keep_columns("Station", "Distance to outfall (km)")\ntable.show_first_rows(3)\ntable.undo()'),
    "table.remove_columns": Step(
        "Remove some columns",
        "This is the opposite: it removes the columns you name and keeps the others.",
        "dropping columns by their names.",
        'table.remove_columns("Fjord")\ntable.show_first_rows(3)\ntable.undo()'),
    "table.keep_columns_by_position": Step(
        "Keep columns by their place",
        "This keeps columns 0 to 1, counting from 0 at the left, as Python does. simplydata says which columns they "
        "were, so you can check.",
        "choosing columns by their position.",
        "table.keep_columns_by_position(0, to=1)\ntable.undo()"),
    "table.remove_columns_by_position": Step(
        "Remove columns by their place",
        "This removes columns 2 to 3, the latitude and the longitude.",
        "dropping columns by their position.",
        "table.remove_columns_by_position(2, to=3)\ntable.undo()"),
    "table.rename_column": Step(
        "Give one column a new name",
        "This gives the column \"Fjord\" the new name \"Part of fjord\".",
        "renaming a column.",
        'table.rename_column("Fjord", to="Part of fjord")\ntable.get_column_names()'),
    "table.rename_columns": Step(
        "Give several columns new names",
        "This renames two columns at once. You give each old name with its new name.",
        "renaming several columns at once.",
        'table.rename_columns({"Latitude (°N)": "Latitude", "Longitude (°E)": "Longitude"})\n'
        "table.get_column_names()"),
    "table.clean_column_names": Step(
        "Make all column names plain",
        "Names with spaces, capitals and signs are hard to type. This makes every name plain: small letters, no "
        "signs, and words joined by \"_\".",
        "cleaning column names.",
        "table.clean_column_names()\ntable.get_column_names()"),
    "table.move_columns": Step(
        "Move columns",
        "This moves the column \"distance_to_outfall_km\" to the start of the table, so it comes first.",
        "changing the order of the columns.",
        'table.move_columns("distance_to_outfall_km", to="start")\ntable.show_first_rows(3)'),

    # ---------------------------------------------------------------- 1.4 Choosing rows
    "table.keep_rows_where": Step(
        "Keep the rows that match a condition",
        "This keeps only the rows where the mark is above 50. simplydata says how many rows it kept, and undo() "
        "takes the step back. With capitals_matter=False, \"maths\" also matches \"Maths\".",
        "choosing the rows of a table that match a condition (filtering rows).",
        'table.keep_rows_where("marks", is_above=50)\ntable.undo()\n'
        'table.keep_rows_where("subject", is_equal_to="maths", capitals_matter=False)\ntable.undo()'),
    "table.remove_rows_where": Step(
        "Remove the rows that match a condition",
        "This is the opposite: it removes the rows of class C and keeps the rest.",
        "dropping the rows that match a condition.",
        'table.remove_rows_where("class", is_equal_to="C")\ntable.undo()'),
    "table.keep_first_rows": Step(
        "Keep the first rows",
        "This keeps the first 4 rows. With for_each_group_in= it keeps the first rows of each group instead, here "
        "the first row of each subject.",
        "keeping the top rows of a table, or of each group.",
        "table.keep_first_rows(4)\ntable.undo()\n"
        'table.keep_first_rows(1, for_each_group_in="subject")\ntable.show()\ntable.undo()'),
    "table.keep_last_rows": Step(
        "Keep the last rows",
        "This keeps the last 4 rows of the table.",
        "keeping the bottom rows of a table.",
        "table.keep_last_rows(4)\ntable.show()\ntable.undo()"),
    "table.keep_rows_by_position": Step(
        "Keep rows by their place",
        "This keeps rows 10 to 12, counting from 0.",
        "choosing rows by their position.",
        "table.keep_rows_by_position(10, to=12)\ntable.show()\ntable.undo()"),
    "table.remove_rows_by_position": Step(
        "Remove rows by their place",
        "This removes the first two rows, rows 0 and 1. You give the places in a list.",
        "dropping rows by their position.",
        "table.remove_rows_by_position([0, 1])\ntable.undo()"),
    "table.reverse_rows": Step(
        "Turn the table upside down",
        "This puts the last row first and the first row last.",
        "reversing the order of the rows.",
        "table.reverse_rows()\ntable.show_first_rows(3)\ntable.undo()"),
    "table.keep_random_rows": Step(
        "Keep some rows picked at random",
        "This keeps 3 rows picked at random. with_seed= makes the same rows come every time, so your result can "
        "be checked. With percent= you give a share of the rows instead of a number.",
        "taking a random sample of rows.",
        "table.keep_random_rows(3, with_seed=1)\ntable.show()\ntable.undo()\n"
        "table.keep_random_rows(percent=10, with_seed=1)\ntable.undo()"),
    "table.keep_biggest_rows": Step(
        "Keep the rows with the biggest values",
        "This keeps the 3 rows with the highest marks.",
        "keeping the rows with the largest values in a column.",
        'table.keep_biggest_rows(3, by="marks")\ntable.show()\ntable.undo()'),
    "table.keep_smallest_rows": Step(
        "Keep the rows with the smallest values, in each group",
        "This keeps the row with the lowest mark in each subject.",
        "keeping the rows with the smallest values in a column, for each group.",
        'table.keep_smallest_rows(1, by="marks", for_each_group_in="subject")\ntable.show()\ntable.undo()'),
    "table.remove_biggest_rows": Step(
        "Remove the rows with the biggest values",
        "This is the opposite of keep_biggest_rows(): it removes the 3 rows with the highest marks and keeps the "
        "rest, in their order.",
        "dropping the rows with the largest values in a column.",
        'table.remove_biggest_rows(3, by="marks")\ntable.undo()'),
    "table.remove_smallest_rows": Step(
        "Remove the rows with the smallest values, in each group",
        "This removes the row with the lowest mark in each subject.",
        "dropping the rows with the smallest values in a column, for each group.",
        'table.remove_smallest_rows(1, by="marks", for_each_group_in="subject")\ntable.undo()'),

    # ---------------------------------------------------------------- 1.5 Repeated rows, unusual rows and whole groups
    "table.remove_duplicate_rows": Step(
        "Remove repeated rows",
        "Two rows count as repeated when they are the same in the columns you name. Here only the school counts, so "
        "the first pupil of each school stays and the other pupils go.",
        "dropping duplicate rows.",
        'table.remove_duplicate_rows(columns=["school"])\ntable.undo()'),
    "table.show_duplicate_rows": Step(
        "Show repeated rows",
        "This shows the rows that repeat another row, with their row numbers, and does not change the table. Here "
        "it looks at the school and the pupil. No pupil is written down twice, and simplydata says so.",
        "finding duplicate rows.",
        'table.show_duplicate_rows(columns=["school", "pupil"])'),
    "table.repeat_each_row_by": Step(
        "Repeat each row by a count",
        "This repeats each row as many times as the number in a column. Here a pupil who was away 3 days gets 3 "
        "rows, one for each day away, so the table then has one row for each day of absence.",
        "repeating rows by the count in a column.",
        'table.repeat_each_row_by("days_absent")\ntable.undo()'),
    "table.show_rows_with_outliers": Step(
        "Show unusual values",
        "This shows the rows whose hours of homework are unusually high or low, and says why. An outlier here is a "
        "value far outside the middle half of the values. The table does not change.",
        "finding outliers in a column.",
        'table.show_rows_with_outliers("hours")'),
    "table.remove_rows_with_outliers": Step(
        "Remove unusual values, school by school",
        "This removes the rows whose hours of sleep are unusual for their own school, and says how many it removed.",
        "dropping outliers, for each group.",
        'table.remove_rows_with_outliers("sleep", for_each_group_in="school")\ntable.undo()'),
    "table.keep_groups_where": Step(
        "Keep whole groups",
        "This keeps every pupil of the schools whose average mark is 50 or more. The condition is about the whole "
        "group, not about one row.",
        "keeping the groups that meet a condition on a group summary.",
        'table.keep_groups_where("average(marks) >= 50", for_each_group_in="school")\ntable.undo()'),
    "table.remove_groups_where": Step(
        "Remove whole groups",
        "This removes the schools where the pupils sleep less than 8 hours on average. Other summaries you can "
        "use are median(), total(), smallest(), biggest() and count(), the number of rows in a group.",
        "dropping the groups that meet a condition on a group summary.",
        'table.remove_groups_where("average(sleep) < 8", for_each_group_in="school")\ntable.undo()'),

    # ---------------------------------------------------------------- 1.6 Empty cells
    "table.count_empty_cells_in": Step(
        "Count the empty cells",
        "This counts the empty cells in each column. With show=\"patterns\" it shows which columns are empty "
        "together in the same rows.",
        "counting missing values.",
        'table.count_empty_cells_in()\ntable.count_empty_cells_in(show="patterns")'),
    "table.show_rows_with_empty_cells_in": Step(
        "Show the rows with an empty cell",
        "This shows each row that has an empty cell, with its row number. The table does not change.",
        "finding the rows with missing values.",
        "table.show_rows_with_empty_cells_in()"),
    "draw_map_of_empty_cells": Step(
        "Draw a map of the empty cells",
        "This draws one strip for each column, with the empty cells coloured, and saves the picture. You see at "
        "once where the gaps are.",
        "finding the missing values of each column (the chart is drawn by seaborn and matplotlib).",
        "chart = sdata.chart(table)\nchart.draw_map_of_empty_cells()\nchart.save(\"empty_cells.png\")"),
    "table.remove_rows_with_empty_cells_in": Step(
        "Remove the rows with an empty cell",
        "This removes the rows where \"sales\" is empty. Without a column name, a row goes when any of its cells is "
        "empty.",
        "dropping the rows with missing values.",
        'table.remove_rows_with_empty_cells_in("sales")\ntable.undo()'),
    "table.remove_rows_that_are_all_empty": Step(
        "Remove rows that are all empty",
        "A spreadsheet often has empty rows between blocks of data. This removes the rows in which every cell is "
        "empty. This table has none, and simplydata says so.",
        "dropping the rows in which every value is missing.",
        "table.remove_rows_that_are_all_empty()"),
    "table.remove_columns_that_are_all_empty": Step(
        "Remove columns that are all empty",
        "This removes the columns that nobody filled in. Again this table has none.",
        "dropping the columns in which every value is missing.",
        "table.remove_columns_that_are_all_empty()"),
    "table.fill_empty_cells_in": Step(
        "Fill the empty cells",
        "This fills the empty cells of \"customers\" with the median of the column. With with_the=\"value above\" "
        "each empty cell takes the value of the day before in the same shop instead.",
        "filling in missing values.",
        'table.fill_empty_cells_in("customers", with_the="median")\ntable.undo()\n'
        'table.fill_empty_cells_in("customers", with_the="value above", sorted_by="date", for_each_group_in="shop")\n'
        "table.undo()"),
    "table.fill_empty_cells_from": Step(
        "Fill the empty cells from another table",
        "Sometimes the missing values are in another table, for example in a late list from a shop. This fills the "
        "empty sales of Northgate on two days from such a list. Cells that are filled already never change.",
        "filling in missing values from the matching rows of another table.",
        'late_list = sdata.table({"date": ["2026-01-18", "2026-02-14"], "shop": ["Northgate", "Northgate"],\n'
        '                         "sales": [410.0, 455.0]})\n'
        'late_list.turn_into_dates("date")\n'
        'table.fill_empty_cells_from(late_list, using=["date", "shop"])\ntable.undo()'),
    "table.add_is_empty_column": Step(
        "Mark the empty cells in a new column",
        "Before you fill empty cells, it is good to remember where they were. This adds a column that is True where "
        "\"sales\" is empty and False where it is filled.",
        "making a yes/no column of missing values.",
        'table.add_is_empty_column("sales_was_empty", from_column="sales")\n'
        'table.keep_rows_where("sales_was_empty", is_equal_to=True)\ntable.show()'),

    # ---------------------------------------------------------------- 1.7 Changing the kind of values in a column
    "table.turn_into_numbers": Step(
        "Turn text into numbers",
        "The marks table is clean, so this step types a small messy table of prices. With show_problems=True, "
        "simplydata first shows the cells that are not numbers and changes nothing. Then turn_into_numbers() reads "
        "\"1,200\" and \" 3 \" as numbers, and \"n/a\" becomes an empty cell.",
        "converting a column of text to numbers.",
        'prices = sdata.table({"price": ["12.5", "1,200", " 3 ", "n/a"]})\n'
        'prices.turn_into_numbers("price", show_problems=True)\nprices.turn_into_numbers("price")\nprices.show()'),
    "table.turn_into_text": Step(
        "Turn numbers into text",
        "This turns the heights into text. Text is not counted or averaged; describe_columns() shows the new kind. "
        "Then undo() makes them numbers again.",
        "converting a column to text.",
        'table.turn_into_text("height")\ntable.describe_columns()\ntable.undo()'),
    "table.turn_into_dates": Step(
        "Turn text into dates",
        "Dates are often typed as text, in different ways. This small table has three dates and one word. "
        "turn_into_dates() reads the dates, and the cell that is not a date becomes empty.",
        "converting a column of text to dates.",
        'days = sdata.table({"when": ["15/03/2026", "16/03/2026", "2026-05-01", "soon"]})\n'
        'days.turn_into_dates("when")\ndays.show()'),
    "table.turn_into_lengths_of_time": Step(
        "Turn numbers into lengths of time",
        "The column \"hours\" holds hours of homework as plain numbers. counted_in=\"hours\" turns them into "
        "lengths of time, which can be added to dates. Then undo() makes them plain numbers again.",
        "converting a column to lengths of time (durations).",
        'table.turn_into_lengths_of_time("hours", counted_in="hours")\ntable.show_first_rows(3)\ntable.undo()'),
    "table.turn_into_categories": Step(
        "Turn text into categories in your order",
        "A category column holds a fixed list of values in an order you give. Here the subjects get the order "
        "Maths, Science, English, and sorting then follows that order instead of A to Z.",
        "making an ordered category column.",
        'table.turn_into_categories("subject", in_order=["Maths", "Science", "English"])\n'
        'table.sort_by("subject")\ntable.show_first_rows(4)'),
    "table.turn_into_yes_or_no": Step(
        "Turn a column into yes or no",
        "This turns each mark into True when it is 50 or more and False when it is not. It takes the same "
        "conditions as keep_rows_where(), but every row stays. Then undo() brings the marks back.",
        "converting a column to True and False values by a condition.",
        'table.turn_into_yes_or_no("marks", is_at_least=50)\ntable.show_first_rows(3)\ntable.undo()'),
    "table.replace_values_in": Step(
        "Replace a value",
        "This replaces the value \"Maths\" with \"Mathematics\" in the column \"subject\". The subjects are "
        "categories now, with a fixed list of values, so it first turns them back into plain text.",
        "replacing values in a column.",
        'table.turn_into_text("subject")\ntable.replace_values_in("subject", "Maths", with_value="Mathematics")\ntable.show_first_rows(3)'),
    "table.round_numbers_in": Step(
        "Round numbers",
        "This rounds the hours to whole numbers (0 decimal places).",
        "rounding the numbers of a column.",
        'table.round_numbers_in("hours", 0)\ntable.show_first_rows(3)'),
    "table.change_column": Step(
        "Change the values of a column",
        "This changes every mark with a small formula: the mark divided by 10, so 61 becomes 6.1. A formula can "
        "use the names of other columns too.",
        "changing a column with a calculation.",
        'table.change_column("marks", "marks / 10")\ntable.show_first_rows(3)'),

    # ---------------------------------------------------------------- 1.8 Tidying text
    "table.remove_extra_spaces_in": Step(
        "Remove extra spaces",
        "Extra spaces make \"pear\" and \"pear \" two different values. This removes spaces at the start and the end "
        "of each text, and double spaces inside it. This table is tidy already, so nothing changes.",
        "trimming spaces from text.",
        'table.remove_extra_spaces_in("fruit")\ntable.get_different_values_in("fruit")'),
    "table.turn_into_lowercase": Step(
        "Write text in small letters",
        "This writes every shop name in small letters.",
        "making text lowercase.",
        'table.turn_into_lowercase("shop")\ntable.get_different_values_in("shop")'),
    "table.turn_into_uppercase": Step(
        "Write text in capital letters",
        "This writes every fruit in capital letters.",
        "making text uppercase.",
        'table.turn_into_uppercase("fruit")\ntable.get_different_values_in("fruit")'),
    "table.turn_into_title_case": Step(
        "Start each word with a capital",
        "This starts each word of the shop names with a capital letter: \"corner shop\" becomes \"Corner Shop\".",
        "making text title case.",
        'table.turn_into_title_case("shop")\ntable.get_different_values_in("shop")'),
    "table.turn_into_sentence_case": Step(
        "Start each text with a capital",
        "This writes the first letter of each text as a capital and the rest in small letters, like a sentence.",
        "making text sentence case.",
        'table.turn_into_sentence_case("fruit")\ntable.get_different_values_in("fruit")'),
    "table.turn_into_swapped_case": Step(
        "Swap capital and small letters",
        "This makes every capital letter small and every small letter a capital.",
        "swapping the case of text.",
        'table.turn_into_swapped_case("shop")\ntable.get_different_values_in("shop")\ntable.undo()'),
    "table.turn_into_backwards_text": Step(
        "Write text backwards",
        "This writes each fruit backwards, from the last letter to the first.",
        "reversing text.",
        'table.turn_into_backwards_text("fruit")\ntable.get_different_values_in("fruit")\ntable.undo()'),
    "table.turn_into_standard_characters": Step(
        "Write accented letters one way",
        "A letter with an accent, such as \"é\", can be stored in two ways that look the same but do not match. "
        "This writes every such letter in one standard way, so the same word always matches.",
        "making the characters of text standard (Unicode normal form).",
        'table.turn_into_standard_characters("shop")'),

    # ---------------------------------------------------------------- 1.9 Sorting, ranks and new columns
    "table.sort_by": Step(
        "Sort the rows",
        "This sorts the rows by class, and in each class by mark, the highest first. biggest_first= takes one "
        "True or False for each column.",
        "sorting the rows of a table.",
        'table.sort_by("class", "marks", biggest_first=[False, True])\ntable.show_first_rows(4)'),
    "table.add_rank_column": Step(
        "Add each row's place",
        "This adds the column \"place\": 1 for the highest mark in each subject, 2 for the next, and so on. "
        "when_tied= says what happens when two marks are the same; here they share the average of their places.",
        "ranking the values of a column.",
        'table.add_rank_column("place", from_column="marks", for_each_group_in="subject",\n'
        '                      when_tied="share the average place")\ntable.show_first_rows(4)'),
    "table.add_group_column": Step(
        "Put each row into a group",
        "This turns marks into grades. A mark below 41 is D, from 41 is C, from 61 is B and from 81 is A. "
        "With into_equal_groups=4 it would make four groups of about the same size instead.",
        "cutting numbers into groups (bins).",
        'table.add_group_column("grade", from_column="marks", cut_at=[41, 61, 81], names=["D", "C", "B", "A"])\n'
        'table.count_each("grade")'),
    "table.add_z_score_column": Step(
        "Add z-scores",
        "A z-score says how far a value is from the average, counted in standard deviations. This adds the "
        "z-score of each mark within its subject.",
        "standardising a column (z-scores).",
        'table.add_z_score_column("marks_z", from_column="marks", for_each_group_in="subject")\n'
        "table.show_first_rows(4)"),
    "table.add_row_summary_column": Step(
        "Add a summary across each row",
        "This step needs several marks in one row. So it makes a second table with one row for each student and "
        "one column for each subject (spread_into_columns() is in program 14). Then it adds the average of the "
        "three subjects for each student.",
        "summing up across the columns of each row.",
        'students = sdata.get_example("marks")\nstudents.keep_columns("name", "subject", "marks")\n'
        'students.spread_into_columns(names_from="subject", values_from="marks")\n'
        'students.add_row_summary_column("average", columns=["Maths", "Science", "English"], show="average")\n'
        "students.show_first_rows(3)"),
    "table.add_row_number_column": Step(
        "Number the rows",
        "This numbers the rows 0, 1, 2 ... and starts again at 0 in each class, as Python counts. The rows are "
        "sorted by mark, so the number is the place of each row in its class, and 0 is the highest mark.",
        "numbering rows, also within each group.",
        'table.add_row_number_column("number", for_each_group_in="class")\ntable.show_first_rows(4)'),
    "order_x": Step(
        "Put the groups along the x-axis in your order",
        "This draws a bar for each class and puts the classes in the order C, B, A along the x-axis.",
        "putting the groups of a column in a fixed order (an ordered category) before the chart is drawn.",
        'chart = sdata.chart(table)\nchart.draw_bars(x="class", y="marks")\nchart.order_x("C", "B", "A")\n'
        'chart.save("order_x.png")'),
    "order_y": Step(
        "Put the groups along the y-axis in your order",
        "With sideways bars the classes are on the y-axis. This puts them in the order C, B, A, the first at the top.",
        "putting the groups of a column in a fixed order (an ordered category) before the chart is drawn.",
        'chart = sdata.chart(table)\nchart.draw_bars(x="class", y="marks", sideways=True)\n'
        'chart.order_y("C", "B", "A")\nchart.save("order_y.png")'),
    "order_legend": Step(
        "Put the colour groups in your order",
        "Here each subject has its own colour. This puts the subjects in the order Science, Maths, English: in the "
        "legend, in the colours and in the bars side by side.",
        "putting the groups of a column in a fixed order (an ordered category) before the chart is drawn.",
        'chart = sdata.chart(table)\nchart.draw_bars(x="class", y="marks", colour="subject")\n'
        'chart.order_legend("Science", "Maths", "English")\nchart.save("order_legend.png")'),

    # ---------------------------------------------------------------- 1.10 Working inside text
    "table.add_column_with_part_of_text": Step(
        "Take a part of each text",
        "The column \"crew\" holds the initials of the people on the boat, such as \"KL;TO\". This takes the first "
        "2 characters, the first person. With matches_pattern= and every_match=True it takes every pair of capital "
        "letters, one for each person.",
        "taking a part of each text (a substring).",
        'table.add_column_with_part_of_text("first_person", from_column="crew", first_characters=2)\n'
        'table.add_column_with_part_of_text("people", from_column="crew", matches_pattern="[A-Z]{2}",\n'
        "                                   every_match=True)\ntable.show_first_rows(4)"),
    "table.split_column": Step(
        "Split a column into two",
        "This splits the station names such as \"St.1\" at the dot, into \"St\" and \"1\", in two new columns.",
        "splitting a text column into several columns.",
        'table.split_column("station", separator=".", into=["kind", "number"])\ntable.show_first_rows(3)\n'
        "table.undo()"),
    "table.replace_text_in": Step(
        "Replace a piece of text",
        "This replaces \"St.\" with \"Station \" inside every station name, so \"St.1\" becomes \"Station 1\".",
        "replacing a piece of text inside each cell.",
        'table.replace_text_in("station", "St.", with_value="Station ")\ntable.get_different_values_in("station")\n'
        "table.undo()"),
    "table.split_into_rows": Step(
        "Split the cells into rows",
        "A cell with \"KL;TO\" holds two people. This gives each person a row of their own, so the table has one "
        "row for each person on each sample.",
        "splitting a column into rows (one value in each row).",
        'table.split_into_rows("crew", separator=";")\ntable.show_first_rows(4)\ntable.undo()'),
    "table.add_zeros_in_front_of": Step(
        "Add zeros in front",
        "Sample numbers are often written with zeros in front, such as \"007\". This turns the sample numbers into "
        "text, and adds zeros until each has 3 characters.",
        "padding text with zeros.",
        'table.turn_into_text("sample_id")\ntable.add_zeros_in_front_of("sample_id", to_length=3)\n'
        "table.show_first_rows(3)"),
    "table.fill_text_to_length_in": Step(
        "Fill text up to a length",
        "This fills each crew text with dots at the end, until it is 8 characters long.",
        "padding text with a character.",
        'table.fill_text_to_length_in("crew", to_length=8, at="end", with_character=".")\n'
        "table.show_first_rows(3)\ntable.undo()"),
    "table.repeat_text_in": Step(
        "Repeat each text",
        "This writes each station name twice in its cell.",
        "repeating text.",
        'table.repeat_text_in("station", how_many_times=2)\ntable.show_first_rows(3)\ntable.undo()'),
    "table.break_text_into_lines_in": Step(
        "Break long text into lines",
        "This puts a line break into the notes, so that no line is longer than 12 characters. It helps long text "
        "fit in a narrow place, such as a chart label.",
        "wrapping long text into lines.",
        'table.break_text_into_lines_in("notes", line_length=12)\n'
        'table.keep_rows_where("notes", is_empty=False)\ntable.get_cell_at(row=0, column="notes")'),

    # ---------------------------------------------------------------- 1.11 Dates and times
    "sdata.make_run_of_dates": Step(
        "Make a run of dates",
        "This makes a new table with one column of dates: 4 dates, one week apart. every= can also be \"day\", "
        "\"month\", \"working day\" and more.",
        "making a regular run of dates.",
        'sdata.make_run_of_dates("2024-01-01", how_many=4, every="week")'),
    "table.add_missing_dates": Step(
        "Add the missing dates",
        "The river was measured every day, but some days are missing. This adds a row for each missing day at each "
        "station. The new rows have empty readings, so the gaps are easy to see.",
        "filling in the missing dates of a time series.",
        'table.add_missing_dates("date", every="day", for_each_group_in="station")\n'
        'table.count_empty_cells_in()'),
    "table.round_dates_in": Step(
        "Round the dates",
        "This rounds every date down to the first day of its month, so all readings of one month share one date.",
        "rounding dates down to the month.",
        'table.round_dates_in("date", down_to="month")\ntable.show_first_rows(3)\ntable.undo()'),
    "table.change_part_of_date_in": Step(
        "Change one part of each date",
        "This sets the day of every date to 15 and keeps the year and the month, so each reading moves to the "
        "middle of its month.",
        "replacing a part of a date.",
        'table.change_part_of_date_in("date", part="day", to=15)\ntable.show_first_rows(3)\ntable.undo()'),
    "table.change_time_zone_in": Step(
        "Change the time zone",
        "The readings were taken at midnight, Oslo time. This changes the times to UTC: in winter, midnight in "
        "Oslo is 23:00 UTC on the day before.",
        "converting times to another time zone.",
        'table.change_time_zone_in("date", to="UTC", recorded_in="Europe/Oslo")\ntable.show_first_rows(3)\n'
        "table.undo()"),
    "table.add_time_and_event_columns": Step(
        "Add the time followed and whether an event happened",
        "This step types a small table of three patients: the day each came into hospital, the day each went home, "
        "and the day an infection was found. It adds the days each patient was followed, and 1 when the infection "
        "came before going home.",
        "working out the time between dates.",
        'stays = sdata.table({"admitted": ["2026-03-01", "2026-03-02", "2026-03-05"],\n'
        '                     "discharged": ["2026-03-09", "2026-03-06", "2026-03-20"],\n'
        '                     "infection": ["2026-03-04", None, None]})\n'
        'stays.turn_into_dates("admitted")\nstays.turn_into_dates("discharged")\nstays.turn_into_dates("infection")\n'
        'stays.add_time_and_event_columns(from_date="admitted", to_date="discharged", event_date="infection")\n'
        "stays.show()"),

    # ---------------------------------------------------------------- 1.12 Row after row
    "table.add_previous_value_column": Step(
        "Add the value from the row before",
        "This adds the sales of the day before, for each shop, with the days in date order. The first day of each "
        "shop has no day before, so its cell is empty. undo() then takes the new column away again.",
        "shifting a column by one row (a lag).",
        'table.add_previous_value_column("sales_day_before", from_column="sales", for_each_group_in="shop",\n'
        '                                sorted_by="date")\ntable.show_first_rows(4)\ntable.undo()'),
    "table.add_change_column": Step(
        "Add the change from the row before",
        "This adds the change in sales from the day before: this day minus the day before. With in_percent=True "
        "the change is in percent.",
        "the difference from the row before.",
        'table.add_change_column("change", from_column="sales", for_each_group_in="shop", sorted_by="date")\n'
        "table.show_first_rows(4)\ntable.undo()"),
    "table.add_running_column": Step(
        "Add a running total",
        "This adds the sales so far: for each day, the total from the first day up to this day, for each shop.",
        "a cumulative sum.",
        'table.add_running_column("sales_so_far", from_column="sales", show="total", for_each_group_in="shop",\n'
        '                         sorted_by="date")\ntable.show_first_rows(4)\ntable.undo()'),
    "table.add_rolling_column": Step(
        "Add a rolling average",
        "This adds the average of the last 7 days for each day. needs_at_least=5 asks for at least 5 days in the "
        "window. The first 4 days have fewer, so their cells stay empty.",
        "a rolling (moving) window.",
        'table.add_rolling_column("week_average", from_column="sales", window=7, needs_at_least=5,\n'
        '                         for_each_group_in="shop", sorted_by="date")\ntable.show_first_rows(6)\n'
        "table.undo()"),
    "table.add_smoothed_column": Step(
        "Add a smoothed copy of a column",
        "Sales go up and down from day to day. This adds a smoothed copy: each value becomes the average of 5 days, "
        "with this day in the middle. The first 2 days have no full window, so their cells stay empty.",
        "smoothing a column with a moving average (a centred rolling window).",
        'table.add_smoothed_column("smooth", from_column="sales", sorted_by="date", for_each_group_in="shop")\n'
        "table.show_first_rows(4)\ntable.undo()"),
    "table.add_run_number_column": Step(
        "Number each run of the same value",
        "First this puts each day into \"quiet\" or \"busy\" by its sales. Then it numbers the runs: days in a row "
        "with the same value share a number, and the number goes up when the value changes.",
        "numbering runs of equal values (a run-length id).",
        'table.add_group_column("busy", from_column="sales", cut_at=[500], names=["quiet", "busy"])\n'
        'table.add_run_number_column("run", from_column="busy", for_each_group_in="shop", sorted_by="date")\n'
        "table.show_first_rows(6)"),

    # ---------------------------------------------------------------- 1.13 Summing up a table
    "table.count_each": Step(
        "Count each value",
        "This counts how many rows each subject has, and gives the percent too.",
        "counting the values of a column (a frequency table).",
        'table.count_each("subject")'),
    "table.find_average_of": Step(
        "Find the average",
        "This finds the average mark, first of the whole table, then of each subject.",
        "the mean of a column, also for each group.",
        'table.find_average_of("marks")\ntable.find_average_of("marks", for_each_group_in="subject")'),
    "table.find_total_of": Step(
        "Find the total",
        "This adds up the hours of homework of each class.",
        "the sum of a column, for each group.",
        'table.find_total_of("hours", for_each_group_in="class")'),
    "table.find_smallest_of": Step(
        "Find the smallest value",
        "This finds the lowest mark in each subject.",
        "the minimum of a column, for each group.",
        'table.find_smallest_of("marks", for_each_group_in="subject")'),
    "table.find_biggest_of": Step(
        "Find the biggest value",
        "This finds the highest mark in the table.",
        "the maximum of a column.",
        'table.find_biggest_of("marks")'),
    "table.find_standard_deviation_of": Step(
        "Find how spread out the values are",
        "The standard deviation says how far the marks lie from their average, on the whole. This finds it for "
        "each class.",
        "the standard deviation of a column, for each group.",
        'table.find_standard_deviation_of("marks", for_each_group_in="class")'),
    "table.find_percent_of_rows_where": Step(
        "Find the percent of rows that meet a condition",
        "This finds what percent of the marks are 50 or more, in each class.",
        "the share of rows that meet a condition, for each group.",
        'table.find_percent_of_rows_where("marks", is_at_least=50, for_each_group_in="class")'),
    "table.count_different_values_in": Step(
        "Count the different values",
        "This counts how many different students there are in the table.",
        "counting the distinct values of a column.",
        'table.count_different_values_in("name")'),
    "table.get_different_values_in": Step(
        "Get the different values",
        "This gives each subject once, in the order they first turn up.",
        "listing the distinct values of a column.",
        'table.get_different_values_in("subject")'),
    "table.find_most_common_of": Step(
        "Find the most common value",
        "This finds the mark that turns up most often (the mode).",
        "the mode of a column.",
        'table.find_most_common_of("marks")'),

    # ---------------------------------------------------------------- 1.14 Joining and reshaping tables
    "table.join_with": Step(
        "Join another table",
        "This types a small table with the height above the sea of each city (made up, like the practice table). "
        "join_with() brings that column in, matching the rows on the city.",
        "joining two tables on a key column (a merge).",
        'heights = sdata.table({"city": ["Sunnyvale", "Rainbridge", "Frostby"], "height_m": [20, 150, 900]})\n'
        'table.join_with(heights, using="city")\ntable.show_first_rows(3)\ntable.undo()'),
    "table.add_rows_from": Step(
        "Add rows from another table",
        "This puts the rows of another table under this one. The columns are matched by their names.",
        "putting two tables one under the other (concatenating).",
        'new_city = sdata.table({"month": ["Jan"], "city": ["Mistvale"], "temperature": [2.5], "rain": [60]})\n'
        "table.add_rows_from(new_city)\ntable.show_last_rows(2)\ntable.undo()"),
    "table.add_columns_from": Step(
        "Add columns from another table",
        "This puts the columns of another table beside this one, row by row: its first row goes with the first "
        "row here. So both tables need the same number of rows. It numbers the rows of this table in a second "
        "table and adds that column.",
        "putting two tables side by side (concatenating columns).",
        'numbers = table.make_copy()\nnumbers.add_row_number_column("row")\nnumbers.keep_columns("row")\n'
        'table.add_columns_from(numbers)\ntable.show_first_rows(3)\ntable.undo()'),
    "table.keep_rows_found_in": Step(
        "Keep the rows found in another table",
        "This keeps only the rows whose city is in another table, a list of cities to study. No columns are added.",
        "keeping the rows that have a match in another table (a semi join).",
        'to_study = sdata.table({"city": ["Frostby"]})\ntable.keep_rows_found_in(to_study, using="city")\n'
        "table.undo()"),
    "table.remove_rows_found_in": Step(
        "Remove the rows found in another table",
        "This is the opposite: it removes the rows of the cities in the list, and keeps the others.",
        "dropping the rows that have a match in another table (an anti join).",
        'table.remove_rows_found_in(to_study, using="city")\ntable.undo()'),
    "table.gather_into_rows": Step(
        "Turn columns into rows",
        "This turns the columns \"temperature\" and \"rain\" into rows. Each value gets its own row, with its old "
        "column name beside it. This long form is what many charts and models want.",
        "turning a wide table into a long one (melting).",
        'table.gather_into_rows(["temperature", "rain"])\ntable.show_first_rows(4)\ntable.undo()'),
    "table.spread_into_columns": Step(
        "Turn rows into columns",
        "This is the opposite. It keeps the month, the city and the temperature, then gives each city its own "
        "column of temperatures: one row for each month.",
        "turning a long table into a wide one (pivoting).",
        'table.keep_columns("month", "city", "temperature")\n'
        'table.spread_into_columns(names_from="city", values_from="temperature")\ntable.show_first_rows(4)'),
    "table.swap_rows_and_columns": Step(
        "Swap rows and columns",
        "This flips the wide table of the step before: each row becomes a column and each column a row, so each "
        "city is now a row.",
        "transposing a table.",
        "table.swap_rows_and_columns()\ntable.show()"),
    "table.add_missing_combinations_of": Step(
        "Add the missing combinations",
        "This starts again from the practice table and removes three rows, as if three readings were lost. Then "
        "it adds back a row for each month and city that is now missing, with an empty temperature.",
        "completing all combinations of some columns.",
        'table = sdata.get_example("weather")\ntable.keep_columns("month", "city", "temperature")\n'
        "table.remove_rows_by_position([2, 15, 30])\n"
        'table.add_missing_combinations_of("month", "city")\ntable.show_rows_with_empty_cells_in()'),
    "table.spread_into_yes_no_columns": Step(
        "Add a yes/no column for each value",
        "This adds one True/False column for each city: True in the rows of that city. Some models need this "
        "form. Then it removes two columns, so the table fits on the page.",
        "making indicator columns (one-hot or dummy columns).",
        'table.spread_into_yes_no_columns("city")\ntable.remove_columns("month", "temperature")\n'
        "table.show_first_rows(3)"),

    # ---------------------------------------------------------------- 1.15 Group by group, going back, and saving
    "table.make_one_table_for_each_group_in": Step(
        "Make one table for each group",
        "This makes one table for each class and gives them back together. tables[\"B\"] is the table of class B.",
        "splitting a table into groups.",
        'tables = table.make_one_table_for_each_group_in("class")\ntables["B"].show_first_rows(3)'),
    "table.run_on_each_group": Step(
        "Run your own function on each group",
        "You can write a small function of your own. This one keeps the two best marks of the rows it gets. "
        "run_on_each_group() runs it on each class and joins the answers into one new table.",
        "running a function on each group and joining the answers (split, apply, combine).",
        'def best_two(rows):\n    return rows.keep_biggest_rows(2, by="marks")\n\n'
        'best = table.run_on_each_group(best_two, for_each_group_in="class")\nbest.show()'),
    "table.run": Step(
        "Run your own function on the whole table",
        "run() hands the whole table to your function, inside a chain. Here best_two() keeps the two best marks of "
        "the whole table. undo() then takes that step back, as for any other word.",
        "running a function on a table inside a chain (piping).",
        'table.run(best_two)\ntable.show()\ntable.undo()'),
    "table.undo": Step(
        "Take the last step back",
        "Every word that changes the table is remembered. undo() takes the last change back.",
        "going back one change (simplydata keeps every step).",
        'table.keep_rows_where("class", is_equal_to="A")\ntable.undo()', own=True),
    "table.redo": Step(
        "Put back the step you took back",
        "redo() puts back the change that undo() took back, as in a text editor. Then undo() takes it back again.",
        "going forward again after going back (simplydata keeps every step).",
        "table.redo()\ntable.undo()", own=True),
    "table.show_steps": Step(
        "See every step you did",
        "This makes two changes and then lists every step done to this table, in order.",
        "listing the changes made to the table.",
        'table.keep_rows_where("subject", is_equal_to="Maths")\ntable.sort_by("marks", biggest_first=True)\n'
        "table.show_steps()", own=True),
    "table.start_again": Step(
        "Start again",
        "This takes the table back to how it was at the start, before every step.",
        "going back to the table as it was read.",
        "table.start_again()\ntable.count_rows()", own=True),
    "table.make_copy": Step(
        "Make a copy",
        "A copy is a second table that does not change when the first one changes. Here the table keeps only class "
        "A, and the copy still has every row.",
        "copying a table.",
        'backup = table.make_copy()\ntable.keep_rows_where("class", is_equal_to="A")\nbackup.count_rows()'),
    "table.save": Step(
        "Save the table",
        "This saves the rows of class A as a CSV file, and as an Excel file with a sheet named \"class A\" "
        "(in_sheet=). The ending of the file name decides the kind of file. The last line reads the CSV file back "
        "and counts its rows, to check.",
        "writing a table to a file.",
        'table.save("class_a.csv")\ntable.save("class_a.xlsx", in_sheet="class A")\n'
        'sdata.table("class_a.csv", separator=",").count_rows()'),
    "table.as_list": Step(
        "Give the table to plain Python",
        "This gives back the table as a list, with one dictionary for each row. Plain Python can work with it.",
        "turning a table into a list of records.",
        "table.keep_first_rows(2)\ntable.as_list()"),

    # ---------------------------------------------------------------- 1.16 From lists of numbers to tables
    "nums.fill_empty_numbers": Step(
        "Fill the empty numbers in a list",
        "The weather table has no empty cells, so this step types a short list of readings with two gaps. "
        "fill_empty_numbers() fills each gap with the average of the list.",
        "filling in missing values of a list.",
        "readings = sdata.number_list([12, None, 9, None, 18])\n"
        'readings.fill_empty_numbers(with_the="average")\nreadings.show()'),
    "nums.count_each": Step(
        "Count each number",
        "This takes the month numbers from the weather table and counts each one: each month is there 3 times, "
        "once for each city.",
        "counting the values of a list (a frequency table).",
        'month_numbers = table.get_column("month_number")\nmonth_numbers.count_each()'),
    "nums.turn_into_table": Step(
        "Turn a list of numbers into a table",
        "This takes the rain as a list of numbers, and turns the list back into a table with one column, "
        "\"rain\". Then every table word works on it.",
        "making a table from a list of values.",
        'rain = table.get_column("rain")\nrain_table = rain.turn_into_table(name="rain")\n'
        "rain_table.show_first_rows(3)"),
    "nums.save": Step(
        "Save a list of numbers",
        "This saves the list of rain values as a CSV file. The ending of the file name decides the kind of file.",
        "writing a list of values to a file.",
        'rain.save("rain.csv")'),
    "dist.turn_into_table": Step(
        "Put a fitted distribution in a table",
        "This fits a gamma distribution, a curve often used for rain, to the rain values. Then turn_into_table() "
        "puts the fit into a table of one row: the name, its parameters and how well it fits. Here the table "
        "keeps four of its columns, so it fits on the page.",
        "putting results into a table of one row.",
        'fit = rain.fit_distribution("gamma")\nfit_table = fit.turn_into_table()\n'
        'fit_table.keep_columns("distribution", "shape", "rate", "AIC")\nfit_table.show()'),
    # ---------------------------------------------------------------- 0.1 Getting help and seeing the packages
    "sdata.show_all_words": Step(
        "See every word",
        "This prints every simplydata word with a short example, group by group. The list is long, so the book "
        "shows only its start.",
        "listing every word with an example.",
        "sdata.show_all_words()", own=True),
    "sdata.help": Step(
        "Ask about one word",
        "sdata.help() explains one word: what it does, its options, and an example you can run. Here it explains "
        "sort_by.",
        "explaining one word, its options and an example.",
        'sdata.help("sort_by")', own=True),
    "sdata.show_lesson": Step(
        "Open a lesson",
        "A lesson is a short example to run, with what each line does and a task at the end. sdata.show_lesson() "
        "on its own lists the lessons; with a number it opens one.",
        "showing a lesson with an example and a task.",
        "sdata.show_lesson(1)", own=True),
    "sdata.show_packages_used": Step(
        "See which packages did the work",
        "sdata.show_packages_used() lists the packages that did the work, with their versions and how to cite "
        "them, and a short list comes at the end of every script. Its versions differ from computer to computer, "
        "so the book does not print it: here at_end=False only switches the short list off for this program.",
        "listing the packages used and how to cite them.",
        "sdata.show_packages_used(at_end=False)", own=True),
    "sdata.use_memory_up_to": Step(
        "Let a word use more memory",
        "A word that needs more than 2 GB of memory stops before it starts, so a big job never freezes your "
        "computer. This lets each word use up to 4 GB, and then puts back the usual 2 GB.",
        "setting how much memory one word may use.",
        "sdata.use_memory_up_to(gigabytes=4)\nsdata.use_memory_up_to()", own=True),
    "sdata.hide_answer_lines": Step(
        "Hide the answer lines for a while",
        "Inside a with block, the words do their work but do not print their sentences. Here two words change "
        "the table quietly, and count_rows() after the block speaks again.",
        "keeping the words quiet inside a block.",
        'with sdata.hide_answer_lines():\n    table.keep_rows_where("marks", is_above=50)\n'
        '    table.sort_by("marks", biggest_first=True)\ntable.count_rows()', own=True),

    # ---------------------------------------------------------------- 0.2 The 30-day guide
    "sdata.start_30_days": Step(
        "Start the 30 days",
        "The 30-day guide gives you about an hour of work a day: questions on earlier days, lessons and a task. "
        "This starts it. It keeps the day you started in a small file on your computer, and nothing is sent "
        "anywhere.",
        "starting the 30-day guide.",
        "sdata.start_30_days()", own=True),
    "sdata.show_today": Step(
        "See today's day",
        "This shows the day to do next: warm-up questions, what to do and a task. A day you miss is never lost, "
        "because it carries on where you stopped.",
        "showing the next day of the guide.",
        "sdata.show_today()", own=True),
    "sdata.show_day": Step(
        "Look at any day",
        "This shows day 5 without changing where you are. sdata.show_day() on its own lists all the days, with a "
        "tick for each day you have opened.",
        "showing one day of the guide.",
        "sdata.show_day(5)", own=True),
    "sdata.show_answers": Step(
        "See the answers",
        "This gives the answers to the warm-up questions of day 1, and a worked answer to its task. Try the task "
        "yourself first.",
        "showing the answers of one day.",
        "sdata.show_answers(1)", own=True),
    "sdata.go_to_next_day": Step(
        "Go on to the next day now",
        "You do not have to wait for tomorrow. This opens the next day now, so you can do two days in one go.",
        "moving on to the next day of the guide.",
        "sdata.go_to_next_day()", own=True),

    # ---------------------------------------------------------------- 2.1 The same table on a fast engine
    "table.as_polars": Step(
        "Hand the table to a Polars tool",
        "simplydata words never need this. It is for another Python tool that wants a plain Polars table: df is a "
        "copy, so changes to df never change the table.",
        "giving back the table as a plain Polars table.",
        "df = table.as_polars()"),
    "table.as_pandas": Step(
        "Hand the table to a pandas tool",
        "In the same way, as_pandas() gives a copy of the table as a plain pandas table, for a tool that wants "
        "pandas.",
        "turning a Polars table into a pandas table (a copy).",
        "df = table.as_pandas()"),
    "table.add_column": Step(
        "Add a column worked out from other columns",
        "This adds the sales for each customer: the sales divided by the customers. The formula uses the names of "
        "the columns, and the word is the same on both engines.",
        "adding a column from an expression on other columns.",
        'table.add_column("sales_per_customer", "sales / customers")\ntable.show_first_rows(3)'),
    "table.add_column_with_part_of_date": Step(
        "Add the weekday of each date",
        "This adds the name of the weekday of each date. Then count_each() counts the days of each weekday.",
        "taking a part out of each date.",
        'table.add_column_with_part_of_date("weekday", from_column="date", part="weekday name")\n'
        'table.count_each("weekday")'),

    # ---------------------------------------------------------------- 3.1 Asking a table questions in SQL
    "table.run_sql": Step(
        "Ask the table a question in SQL",
        "Inside the query the table is called data. This asks for the average nitrate at each station, and gives "
        "the answer as a new table. The table itself does not change.",
        "running an SQL query on a table.",
        'table.run_sql("SELECT station, avg(nitrate) AS nitrate FROM data GROUP BY station ORDER BY station")'),
    "sdata.run_sql": Step(
        "Ask a file a question in SQL",
        "SQL can also read a file without reading it into a table first. This saves the table as a CSV file, and "
        "then asks the file for the highest water level at each station. The file name goes in single quotes.",
        "running an SQL query on a file.",
        'table.save("river.csv")\n'
        "sdata.run_sql(\"SELECT station, max(level) AS highest FROM 'river.csv' GROUP BY station ORDER BY station\")"),

    # ---------------------------------------------------------------- 4.1 Your first charts
    "sdata.chart": Step(
        "Start a chart",
        "A chart starts with sdata.chart() and a table. Then a draw word draws on it, and save() keeps the "
        "picture in a file. Here each dot is one student's hours of homework and mark.",
        "starting a chart from a table.",
        'chart = sdata.chart(table)\nchart.draw_dots(x="hours", y="marks")\nchart.save("first_chart.png")'),
    "table.start_chart": Step(
        "Start a chart from the table itself",
        "table.start_chart() does the same as sdata.chart(table). It fits in a chain, after other table words.",
        "starting a chart from a table.",
        'chart = table.start_chart()\nchart.draw_boxes(x="class", y="marks")\nchart.save("from_table.png")'),
    "nums.start_chart": Step(
        "Start a chart from a list of numbers",
        "A list of numbers can start a chart too. This takes the marks as a list and draws a histogram of them, "
        "with no column names needed.",
        "starting a chart from a list of numbers.",
        'marks = table.get_column("marks")\nchart = marks.start_chart()\nchart.draw_histogram()\n'
        'chart.save("from_numbers.png")'),
    "draw_bars": Step(
        "Draw bars",
        "Each bar is the average mark of a subject, and colour= gives each class its own colour, side by side. "
        "simplydata says that the bars are averages.",
        "drawing bars of a summary of each group (a bar plot).",
        'chart = sdata.chart(table)\nchart.draw_bars(x="subject", y="marks", colour="class")\nchart.save("bars.png")'),
    "draw_lines": Step(
        "Draw lines",
        "Lines suit values that follow each other, such as months. So this step reads a second practice table, "
        "weather, and draws one line of temperatures for each city.",
        "drawing lines through the values in order (a line plot).",
        'weather = sdata.get_example("weather")\nchart = sdata.chart(weather)\n'
        'chart.draw_lines(x="month", y="temperature", colour="city")\nchart.save("lines.png")'),
    "draw_dots": Step(
        "Draw dots in groups",
        "This draws a dot for each row again, now with each class in its own colour.",
        "drawing dots for two columns, coloured by group (a scatter plot).",
        'chart = sdata.chart(table)\nchart.draw_dots(x="hours", y="marks", colour="class")\nchart.save("dots.png")'),

    # ---------------------------------------------------------------- 4.2 How values spread
    "draw_histogram": Step(
        "Draw a histogram",
        "A histogram cuts the values into ranges and counts how many fall in each. with_bins= says how many "
        "ranges.",
        "counting values in ranges and drawing them as bars (a histogram).",
        'chart = sdata.chart(table)\nchart.draw_histogram(x="temperature", with_bins=8)\nchart.save("histogram.png")'),
    "draw_boxes": Step(
        "Draw boxes",
        "Each box holds the middle half of the temperatures of a city, and the line in it is the median. The "
        "whiskers reach the rest of the values.",
        "drawing the median and quartiles of each group (a box plot).",
        'chart = sdata.chart(table)\nchart.draw_boxes(x="city", y="temperature")\nchart.save("boxes.png")'),
    "draw_violins": Step(
        "Draw violins",
        "A violin is wide where many values are and thin where few are. Here it shows the rain of each city.",
        "drawing the shape of the values of each group (a violin plot).",
        'chart = sdata.chart(table)\nchart.draw_violins(x="city", y="rain")\nchart.save("violins.png")'),
    "draw_heatmap": Step(
        "Draw a heatmap",
        "A heatmap is a grid of coloured squares, one colour for each number. Here each square is the rain of a "
        "city in a month, with the number written in it.",
        "drawing a grid of numbers as colours (a heatmap).",
        'chart = sdata.chart(table)\nchart.draw_heatmap(x="month", y="city", value="rain", with_numbers=True)\n'
        'chart.save("heatmap.png")'),
    "draw_dashes": Step(
        "Draw a dash for each value",
        "Each value is a short flat line across its city. Values that are the same lie on top of each other, so "
        "the spread of each city shows at a glance.",
        "drawing a short line for each value of each group.",
        'chart = sdata.chart(table)\nchart.draw_dashes(x="city", y="temperature")\nchart.save("dashes.png")'),

    # ---------------------------------------------------------------- 4.3 Charts that sum up the data
    "show=": Step(
        "Choose what a bar stands for",
        "Normally a bar is the average of its rows. show= chooses another summary: here the median mark of each "
        "class.",
        "summing up each group before the bars are drawn.",
        'chart = sdata.chart(table)\nchart.draw_bars(x="class", y="marks", show="median")\nchart.save("medians.png")'),
    "error=": Step(
        "Add error bars",
        "error= adds a line to each bar that shows how spread out its values are. Here it is one standard "
        "deviation above and below the average.",
        "drawing error bars on the bars.",
        'chart = sdata.chart(table)\nchart.draw_bars(x="class", y="marks", error="standard deviation")\n'
        'chart.save("error_bars.png")'),
    "draw_count_bars": Step(
        "Count the rows of each group",
        "This counts how many rows have a mark of 50 or more in each class. Each bar is a count, so no y= is needed.",
        "counting the rows of each group and drawing the counts (a count plot).",
        'passed = table.make_copy()\npassed.keep_rows_where("marks", is_at_least=50)\n'
        'chart = sdata.chart(passed)\nchart.draw_count_bars(x="class", colour="subject")\nchart.save("counts.png")'),
    "draw_density": Step(
        "Draw a smooth curve of the values",
        "A density curve is high where many values are, like a smooth histogram. Here there is one curve for each "
        "class.",
        "drawing a smooth curve of how values spread (a kernel density estimate).",
        'chart = sdata.chart(table)\nchart.draw_density(x="marks", colour="class")\nchart.save("density.png")'),
    "draw_cumulative_share": Step(
        "Draw the share of values up to each point",
        "Each line climbs from 0 to 1. At a mark of 60, its height is the share of the class that got 60 or less.",
        "drawing the share of values at or below each value (an empirical cumulative distribution).",
        'chart = sdata.chart(table)\nchart.draw_cumulative_share(x="marks", colour="class")\n'
        'chart.save("cumulative.png")'),
    "draw_all_dots": Step(
        "Show every value on top of the boxes",
        "This draws boxes, and then every mark as a dot on top, spread out so no dot hides another.",
        "drawing every value of each group spread out sideways (a swarm plot).",
        'chart = sdata.chart(table)\nchart.draw_boxes(x="class", y="marks")\nchart.draw_all_dots(x="class", y="marks")\n'
        'chart.save("all_dots.png")'),
    "draw_rug_lines": Step(
        "Mark each value along the axis",
        "Under a density curve, a short line at each mark shows where the real values are.",
        "drawing a short line at each value along an axis (a rug plot).",
        'chart = sdata.chart(table)\nchart.draw_density(x="marks")\nchart.draw_rug_lines(x="marks")\nchart.save("rug.png")'),
    "draw_interaction_lines": Step(
        "Draw the averages of two groupings together",
        "Each dot is the average mark of one class in one subject, and the lines join the subjects. Lines that "
        "cross show that the classes differ in a different way in each subject.",
        "drawing group averages with their intervals, joined by lines (a point plot).",
        'chart = sdata.chart(table)\nchart.draw_interaction_lines(x="class", y="marks", colour="subject")\n'
        'chart.save("interaction.png")'),
    "draw_residual_dots": Step(
        "Draw what a straight line leaves over",
        "This fits a straight line of marks on hours, and draws for each row how far its mark is from the line. "
        "If the dots show a pattern, a straight line does not fit well.",
        "drawing the residuals of a straight line (a residual plot).",
        'chart = sdata.chart(table)\nchart.draw_residual_dots(x="hours", y="marks")\nchart.save("residuals.png")'),
    "sdata.draw_all_pairs": Step(
        "Draw every pair of number columns",
        "This draws every number column against every other, with each class in its own colour. On the diagonal "
        "is the shape of each column on its own.",
        "drawing every pair of columns in one grid of charts (a pair plot).",
        'pairs = sdata.draw_all_pairs(table, colour="class")\npairs.save("pairs.png")'),

    # ---------------------------------------------------------------- 4.4 Colours, shapes and legends
    "use_colour": Step(
        "Use one colour",
        "Each dot is one point of the island map. use_colour() gives every dot the same colour.",
        "choosing the colour of the marks.",
        'chart = sdata.chart(table)\nchart.draw_dots(x="east", y="north")\nchart.use_colour("teal")\n'
        'chart.save("one_colour.png")'),
    "use_colours": Step(
        "Use your own colours for the groups",
        "With colour= the groups get colours in order. use_colours() gives your own colours: here blue for the sea "
        "and green for the land.",
        "choosing the colours of the groups (a palette).",
        'chart = sdata.chart(table)\nchart.draw_dots(x="east", y="north", colour="ground")\n'
        'chart.use_colours("blue", "green")\nchart.save("two_colours.png")'),
    "sdata.use_colours": Step(
        "Use the same colours on every chart",
        "sdata.use_colours() chooses the colours for every chart made after it in the program. Here it is the set "
        "of colours \"Set2\". Then sdata.use_style(None) goes back to simplydata's own colours.",
        "setting the colours of every chart from now on.",
        'sdata.use_colours("Set2")\nchart = sdata.chart(table)\nchart.draw_dots(x="east", y="north", colour="ground")\n'
        'chart.save("set2.png")\nsdata.use_style(None)'),
    "use_colour_scale": Step(
        "Choose the colours for numbers",
        "On a heatmap each number gets a colour from a scale. This scale goes from blue to red, with white at a "
        "height of 0. The land is red, and the darker the red, the higher the ground.",
        "choosing a colour map, here with its centre at 0.",
        'chart = sdata.chart(table)\nchart.draw_heatmap(x="east", y="north", value="height")\n'
        'chart.use_colour_scale("blue to red", middle=0)\nchart.save("scale.png")'),
    "use_shapes": Step(
        "Use your own shapes for the groups",
        "Shapes as well as colours help readers who do not see some colours, and charts printed in black and "
        "white.",
        "choosing the marker shape of each group.",
        'chart = sdata.chart(table)\nchart.draw_dots(x="east", y="north", colour="ground")\n'
        'chart.use_shapes("circle", "triangle")\nchart.save("shapes.png")'),
    "show_legend": Step(
        "Show the legend again",
        "hide_legend() takes the legend away, and show_legend() puts it back in its usual place.",
        "showing the legend of the groups.",
        'chart = sdata.chart(table)\nchart.draw_dots(x="east", y="north", colour="ground")\nchart.hide_legend()\n'
        'chart.show_legend()\nchart.save("legend.png")'),
    "put_legend_inside": Step(
        "Put the legend inside the chart",
        "This puts the legend in the top left corner, inside the chart.",
        "placing the legend inside the axes.",
        'chart.put_legend_inside("top left")\nchart.save("legend_inside.png")'),
    "add_to_legend": Step(
        "Add your own entry to the legend",
        "This draws a red line at north 7 and adds it to the legend with a name of your own.",
        "adding an entry of your own to the legend.",
        'chart.draw_line_at_y(7, colour="red")\nchart.add_to_legend("Middle line", colour="red")\n'
        'chart.save("legend_entry.png")'),
    "sdata.show_colours": Step(
        "Look at a set of colours",
        "Before you use a set of colours, you can look at it. This draws the set \"deep\" as a row of squares and "
        "prints the code of each colour.",
        "drawing a palette as a row of colours.",
        'sdata.show_colours("deep", save_as="deep.png")'),
    "sdata.change_colour": Step(
        "Make a colour lighter",
        "This gives a lighter navy blue, as a code that every colour word takes.",
        "changing the lightness of a colour.",
        'sdata.change_colour("navy", lightness=0.6)'),

    # ---------------------------------------------------------------- 4.5 The colour bar, extra axes and a chart inside
    "put_colour_bar_at_bottom": Step(
        "Put the colour bar under the chart",
        "A heatmap has a colour bar that says which number each colour stands for. This puts it under the chart.",
        "placing the colour bar below the chart.",
        'chart = sdata.chart(table)\nchart.draw_heatmap(x="month", y="city", value="rain")\n'
        'chart.put_colour_bar_at_bottom()\nchart.save("bar_bottom.png")'),
    "put_colour_bar_at_top": Step(
        "Put the colour bar above the chart",
        "The same chart, with the colour bar above it.",
        "placing the colour bar above the chart.",
        'chart.put_colour_bar_at_top()\nchart.save("bar_top.png")'),
    "put_colour_bar_at_left": Step(
        "Put the colour bar on the left",
        "And now on the left of the chart.",
        "placing the colour bar on the left.",
        'chart.put_colour_bar_at_left()\nchart.save("bar_left.png")'),
    "hide_colour_bar": Step(
        "Hide the colour bar",
        "This takes the colour bar away. The colours stay, so say in words what they mean.",
        "leaving out the colour bar.",
        'chart.hide_colour_bar()\nchart.save("no_bar.png")'),
    "show_colour_bar": Step(
        "Show the colour bar again",
        "show_colour_bar() brings the colour bar back after hide_colour_bar().",
        "showing the colour bar.",
        'chart.show_colour_bar()\nchart.save("bar_again.png")'),
    "put_ticks_colour_bar": Step(
        "Choose the marks on the colour bar",
        "This puts marks on the colour bar at 0, 50, 100 and 150 mm of rain.",
        "setting the ticks of the colour bar.",
        'chart.put_ticks_colour_bar(0, 50, 100, 150)\nchart.save("bar_ticks.png")'),
    "write_ticks_y_as": Step(
        "Write the numbers of the y-axis your way",
        "This draws the total rain of each city as bars, and writes \" mm\" after every number beside the y-axis.",
        "formatting the tick labels of the y-axis.",
        'chart = sdata.chart(table)\nchart.draw_bars(x="city", y="rain", show="total")\n'
        'chart.write_ticks_y_as("plain", ending_with=" mm")\nchart.save("mm.png")'),
    "add_third_y": Step(
        "Add a second and a third y-axis",
        "Temperature, rain and wind have different units, so each gets its own y-axis. The third axis is set a "
        "little apart on the right.",
        "drawing more columns against extra y-axes (twin axes).",
        'chart = sdata.chart(table)\nchart.draw_lines(x="month_number", y="temperature")\nchart.add_second_y("rain")\n'
        'chart.add_third_y("wind_speed", labelled="Wind (m/s)")\nchart.save("three_axes.png")'),
    "write_names_at_end_of_lines": Step(
        "Name each line at its end",
        "Instead of a legend, this writes the name of each city at the right end of its line, in the line's colour.",
        "labelling each line at its end instead of a legend.",
        'chart = sdata.chart(table)\nchart.draw_lines(x="month", y="temperature", colour="city")\n'
        'chart.write_names_at_end_of_lines()\nchart.save("line_names.png")'),
    "put_axes_through_zero": Step(
        "Let the axes cross at zero",
        "In school maths the axes cross at 0, in the middle. This chart has no table: it draws a curve from a "
        "formula, and puts the axes through 0 with arrows.",
        "moving the axis lines to cross at 0.",
        'chart = sdata.chart()\nchart.draw_curve("x ** 3 - 3 * x", between=[-3, 3])\n'
        'chart.put_axes_through_zero(with_arrows=True)\nchart.save("through_zero.png")'),
    "break_between_y": Step(
        "Leave out a part of the y-axis",
        "When one bar is far above the others, the small bars are hard to read. This leaves out the part of the "
        "y-axis between two values, and marks the break.",
        "breaking the y-axis into two panels.",
        'chart = sdata.chart(table)\nchart.draw_bars(x="city", y="rain", show="total")\n'
        'chart.break_between_y(550, 1250)\nchart.save("broken_axis.png")'),
    "put_chart_inside": Step(
        "Put a small chart inside a big one",
        "This makes a small chart of the total rain of each city, and puts it in the top right corner of the "
        "temperature chart.",
        "drawing a small chart inside another (an inset).",
        'detail = sdata.chart(table)\ndetail.draw_bars(x="city", y="rain", show="total")\n'
        'chart = sdata.chart(table)\nchart.draw_lines(x="month", y="temperature", colour="city")\n'
        'chart.put_chart_inside(detail, where="top right")\nchart.save("inside.png")'),

    # ---------------------------------------------------------------- 5.1 Starting, showing, saving and reading back
    "show": Step(
        "Draw a chart and show it",
        "A chart starts from a table: this draws a dot for each row, with the hours of study along the bottom and "
        "the mark up the side. show() opens the chart in a window. In Jupyter the chart shows by itself, and when "
        "the book is built there is no window, so nothing opens here.",
        "showing a figure in a window.",
        'chart = sdata.chart(table)\nchart.draw_dots(x="hours", y="marks")\nchart.show()'),
    "save": Step(
        "Save the chart as a picture",
        "save() writes the chart to a file. The end of the file name chooses the kind of file: .png for a picture, "
        ".pdf or .svg for a drawing that stays sharp at any size.",
        "saving a figure to a file.",
        'chart.save("dots.png")'),
    "set_size": Step(
        "Choose the size",
        "set_size() makes the chart 12 cm wide and 8 cm high. The saved file has exactly this size, which helps "
        "when a journal asks for a fixed width.",
        "setting the size of a figure.",
        'chart.set_size(width=12, height=8, unit="cm")\nchart.save("small.png")'),
    "use_style": Step(
        "Give this chart another look",
        "A style changes many things at once: colours, lines and letters. \"school\" is one of the looks that come "
        "with simplydata. It changes only this chart.",
        "choosing a style for one figure.",
        'chart.use_style("school")\nchart.save("school.png")'),
    "sdata.use_style": Step(
        "Give every chart the same look",
        "sdata.use_style() changes the look of every chart made after it in the script. Here a bar chart gets the "
        "\"presentation\" look, with big letters for a screen. The last line goes back to the normal look, "
        "\"paper\", for the rest of the program.",
        "choosing a style for every figure.",
        'sdata.use_style("presentation")\nbars = sdata.chart(table)\nbars.draw_bars(x="subject", y="marks")\n'
        'bars.save("presentation.png")\nsdata.use_style("paper")'),
    "get_size": Step(
        "Ask for the size",
        "get_size() gives back the width and the height of the saved chart, here in centimetres. It is the size "
        "that set_size() asked for, a tiny bit smaller, because a saved picture is made of whole dots.",
        "reading the size of a figure.",
        'chart.get_size(unit="cm")'),
    "get_numbers_drawn": Step(
        "Read back the numbers drawn",
        "get_numbers_drawn() gives a table with one row for each point on the chart. So you can check that the "
        "chart shows what you think it shows. The table is long, so this shows its first 5 rows.",
        "reading back the data a figure drew.",
        'drawn = chart.get_numbers_drawn()\ndrawn.show_first_rows(5)'),
    "get_text_drawn": Step(
        "Read back the text drawn",
        "get_text_drawn() gives a table of every piece of text on the chart: the names of the axes, the numbers "
        "along them, and the title when there is one.",
        "reading back the text of a figure.",
        'chart.get_text_drawn()'),
    "get_scales_drawn": Step(
        "Read back the scales",
        "get_scales_drawn() gives one row for each axis: its name, where it starts and ends, and what kind of "
        "scale it is.",
        "reading back the axes of a figure.",
        'chart.get_scales_drawn()'),
    "get_look_drawn": Step(
        "Read back the look",
        "get_look_drawn() gives a table of the look of the chart: its colours, its frame, its shape and the look "
        "of each layer. This shows the first 5 rows.",
        "reading back the colours and the shape of a figure.",
        'look = chart.get_look_drawn()\nlook.show_first_rows(5)'),
    "say_what_it_shows": Step(
        "Say in words what the chart shows",
        "say_what_it_shows() writes a few sentences about the chart: what is drawn, and the name and the range of "
        "each axis. You can use them as a caption, or for a reader who cannot see the picture.",
        "describing a figure in words.",
        'chart.say_what_it_shows()'),
    "as_matplotlib": Step(
        "Hand the chart to matplotlib",
        "Every simplydata chart is a matplotlib figure underneath. as_matplotlib() gives that figure back, for the "
        "rare job no simplydata word does. You do not need it for anything in this book, so nothing more happens "
        "with it here.",
        "giving back the Figure object itself.",
        'figure = chart.as_matplotlib()'),

    # ---------------------------------------------------------------- 5.2 Going back, copies and drawing onto a chart
    "undo": Step(
        "Take a step back",
        "This draws dots and writes a title. Then undo() takes back the last step, so the title goes again.",
        "removing the last thing added to a figure.",
        'chart = sdata.chart(table)\nchart.draw_dots(x="hours", y="marks")\nchart.write_title_on_top("Hours and marks")'
        '\nchart.undo()\nchart.save("undone.png")'),
    "redo": Step(
        "Put the step back",
        "redo() is the opposite of undo(), as in every editor: the title comes back.",
        "adding back what was removed.",
        'chart.redo()\nchart.save("redone.png")'),
    "make_copy": Step(
        "Make a copy of the chart",
        "make_copy() gives a second chart that is free of the first. Here the copy gets a new title, and the first "
        "chart keeps its own title.",
        "copying a figure.",
        'copy = chart.make_copy()\ncopy.write_title_on_top("A copy with its own title")\ncopy.save("copy.png")\n'
        'chart.save("first.png")'),
    "start_again": Step(
        "Start the chart again",
        "start_again() takes every step off the chart, but keeps its table. Then the same chart can draw "
        "something else: here, bars of the average mark of each class.",
        "clearing a figure.",
        'chart.start_again()\nchart.draw_bars(x="class", y="marks")\nchart.save("again.png")'),
    "draw_border_round_page": Step(
        "Draw a line round the page",
        "This draws a black line, 2 points thick, round the whole picture. It helps when the picture sits on a "
        "white page or slide.",
        "drawing a border round a figure.",
        'chart.draw_border_round_page(colour="black", thickness=2)\nchart.save("border.png")'),
    "draw_onto": Step(
        "Draw onto a matplotlib figure",
        "draw_onto() is the opposite of as_matplotlib(): it draws a chart inside a matplotlib figure that already "
        "exists. Here that figure comes from a chart of lines, figure.axes[0] is the place inside it where its "
        "chart sits, and a new chart of dots is drawn there, on top of the lines. It is only for people who mix "
        "simplydata with their own matplotlib code: the words of this book never need it.",
        "drawing on an Axes object that already exists.",
        'lines = sdata.chart(table)\nlines.draw_lines(x="hours", y="marks")\nfigure = lines.as_matplotlib()\n'
        'dots = sdata.chart(table)\ndots.draw_dots(x="hours", y="marks")\ndots.draw_onto(figure.axes[0])'),

    # ---------------------------------------------------------------- 5.3 Words on a chart
    "write_title_on_top": Step(
        "Write a title",
        "This draws a dot for each mark and writes a title above the chart.",
        "writing the title of a chart.",
        'chart = sdata.chart(table)\nchart.draw_dots(x="hours", y="marks")\nchart.write_title_on_top("More hours, higher marks?")'
        '\nchart.save("title.png")'),
    "write_small_title_under_title": Step(
        "Write a small title under it",
        "A second, smaller line under the title can say where the data come from or when.",
        "writing a subtitle.",
        'chart.write_small_title_under_title("54 marks of 18 students")\nchart.save("small_title.png")'),
    "hide_title": Step(
        "Hide the title",
        "hide_title() takes the title away. The small title under it stays. write_title_on_top() would bring a "
        "title back.",
        "removing the title of a chart.",
        'chart.hide_title()\nchart.save("no_title.png")'),
    "write_caption_at_bottom": Step(
        "Write a line at the bottom",
        "A caption is a small line under the whole chart, often for the source of the data.",
        "writing a caption under a figure.",
        'chart.write_caption_at_bottom("Practice data that comes with simplydata")\nchart.save("caption.png")'),
    "label_x": Step(
        "Name the x-axis",
        "The x-axis is the line along the bottom. label_x() writes a clear name under it, in place of the column "
        "name.",
        "writing the name of the x-axis.",
        'chart.label_x("Hours of study in a week")\nchart.save("label_x.png")'),
    "label_y": Step(
        "Name the y-axis",
        "The y-axis is the line up the side. where=\"top\" puts its name at the top end of the axis instead of "
        "the middle.",
        "writing the name of the y-axis.",
        'chart.label_y("Mark", where="top")\nchart.save("label_y.png")'),
    "write_note": Step(
        "Write a note on the chart",
        "A note is a few words anywhere on the chart. where=\"bottom right\" puts it in that corner. With x= and "
        "y= instead, it goes at a place on the chart.",
        "writing text at a place on a chart (an annotation).",
        'chart.write_note("Each dot is one mark", where="bottom right")\nchart.save("note.png")'),
    "use_font_size": Step(
        "Make the letters bigger",
        "use_font_size(14) makes all the text 14 points high, and title=18 makes the title bigger still.",
        "setting the size of the text.",
        'chart.use_font_size(14, title=18)\nchart.save("bigger.png")'),
    "use_font": Step(
        "Choose the font",
        "A font is the shape of the letters. \"serif\" asks for letters with small feet, as in many books. You can "
        "also give the name of a font on your computer.",
        "choosing the font of the text.",
        'chart.use_font("serif")\nchart.save("serif.png")'),
    "write_names_on_dots": Step(
        "Write a name beside each dot",
        "This keeps the Maths marks in a copy of the table, so there is one dot for each student. Then "
        "write_names_on_dots() writes each name next to its dot, where it covers nothing else.",
        "labelling each point with text.",
        'maths = table.make_copy()\nmaths.keep_rows_where("subject", is_equal_to="Maths")\nnames = sdata.chart(maths)\n'
        'names.draw_dots(x="hours", y="marks")\nnames.write_names_on_dots("name")\nnames.save("names.png")'),
    "write_numbers_on_bars": Step(
        "Write the number on each bar",
        "This draws the average mark of each subject as a bar and writes the value on each bar, with 1 decimal.",
        "writing the value on each bar.",
        'bars = sdata.chart(table)\nbars.draw_bars(x="subject", y="marks")\nbars.write_numbers_on_bars(with_decimals=1)'
        '\nbars.save("numbers.png")'),
    "write_letter": Step(
        "Write a letter in the corner",
        "Figures in papers often have a letter in the corner, so the text can say \"see figure 2B\". "
        "write_letter() writes it at the top left.",
        "writing a panel letter.",
        'bars.write_letter("B")\nbars.save("letter.png")'),

    # ---------------------------------------------------------------- 5.4 Axes and their ranges
    "set_range_x": Step(
        "Choose where the x-axis starts and ends",
        "This draws the temperature of each city through the year. set_range_x(1, 6) shows only the months 1 to 6.",
        "setting the limits of the x-axis.",
        'chart = sdata.chart(table)\nchart.draw_lines(x="month_number", y="temperature", colour="city")\n'
        'chart.set_range_x(1, 6)\nchart.save("first_half.png")'),
    "set_range_y": Step(
        "Choose where the y-axis starts and ends",
        "This shows the whole year again and lets the y-axis go from -20 to 30 degrees.",
        "setting the limits of the y-axis.",
        'chart.set_range_x(1, 12)\nchart.set_range_y(-20, 30)\nchart.save("range_y.png")'),
    "set_space_around_data": Step(
        "Take away the space round the lines",
        "Normally a little empty space is left between the data and the edge of the chart. set_space_around_data(0) "
        "lets the lines touch the left and right edges.",
        "setting the margins round the data.",
        'chart.set_space_around_data(0)\nchart.save("no_space.png")'),
    "flip_x": Step(
        "Turn the x-axis around",
        "flip_x() makes the months go from right to left. Then undo() turns the axis back.",
        "turning the x-axis around.",
        'chart.flip_x()\nchart.save("flipped_x.png")\nchart.undo()'),
    "flip_y": Step(
        "Turn the y-axis upside down",
        "flip_y() puts the high numbers at the bottom. It suits depth, which grows as you go down. Then undo() "
        "turns it back.",
        "turning the y-axis upside down.",
        'chart.flip_y()\nchart.save("flipped_y.png")\nchart.undo()'),
    "use_log_scale_y": Step(
        "Use a log scale on the y-axis",
        "This draws the rain of each month against the wind speed. On a log scale 10, 100 and 1000 are the same "
        "distance apart, so small and big amounts of rain both show well.",
        "using a logarithmic y-axis.",
        'rain = sdata.chart(table)\nrain.draw_dots(x="wind_speed", y="rain", colour="city")\nrain.use_log_scale_y()'
        '\nrain.save("log_y.png")'),
    "use_log_scale_x": Step(
        "Use a log scale on the x-axis",
        "The same for the x-axis: now the wind speeds are on a log scale too.",
        "using a logarithmic x-axis.",
        'rain.use_log_scale_x()\nrain.save("log_x.png")'),
    "use_scale_x": Step(
        "Use another scale on the x-axis",
        "use_scale_x() chooses other scales. \"square root\" spreads out the small numbers less than a log scale "
        "does. It takes the place of the log scale.",
        "choosing the scale of the x-axis.",
        'rain.use_scale_x("square root")\nrain.save("root_x.png")'),
    "use_scale_y": Step(
        "Go back to an even scale",
        "\"even\" is the ordinary scale, where equal steps of rain are equal distances. It takes away the log "
        "scale of the y-axis.",
        "choosing the scale of the y-axis.",
        'rain.use_scale_y("even")\nrain.save("even_y.png")'),
    "add_second_y": Step(
        "Add a second y-axis on the right",
        "The left axis is in degrees Celsius. formula= writes the same heights in degrees Fahrenheit on a second "
        "axis at the right, so readers of both kinds can read the chart.",
        "adding a second y-axis (a twin axis).",
        'both = sdata.chart(table)\nboth.draw_lines(x="month_number", y="temperature", colour="city")\n'
        'both.add_second_y(formula="y * 9 / 5 + 32", labelled="Temperature in Fahrenheit")\nboth.save("second_y.png")'),
    "add_second_x": Step(
        "Add a second x-axis at the top",
        "This time the temperature is along the bottom. add_second_x() writes the same places in Fahrenheit along "
        "the top.",
        "adding a second x-axis.",
        'warm = sdata.chart(table)\nwarm.draw_dots(x="temperature", y="rain")\n'
        'warm.add_second_x(formula="x * 9 / 5 + 32", labelled="Temperature in Fahrenheit")\nwarm.save("second_x.png")'),

    # ---------------------------------------------------------------- 5.5 Ticks, labels and the shape of the chart
    "put_ticks_y": Step(
        "Choose the ticks of the y-axis",
        "Ticks are the small marks with numbers along an axis. put_ticks_y() puts them exactly at 30, 50, 70 and "
        "90.",
        "setting the tick positions of the y-axis.",
        'chart = sdata.chart(table)\nchart.draw_dots(x="hours", y="marks")\nchart.put_ticks_y(30, 50, 70, 90)\n'
        'chart.save("ticks_y.png")'),
    "put_ticks_x": Step(
        "Put a tick every 2 hours",
        "every=2 puts a tick on the x-axis every 2 hours.",
        "setting the tick positions of the x-axis.",
        'chart.put_ticks_x(every=2)\nchart.save("ticks_x.png")'),
    "write_ticks_x_as": Step(
        "Write the tick numbers your way",
        "write_ticks_x_as() changes how the numbers under the axis are written. Here each gets 1 decimal and the "
        "letter h for hours.",
        "formatting the tick labels.",
        'chart.write_ticks_x_as(with_decimals=1, ending_with=" h")\nchart.save("hours.png")'),
    "make_square": Step(
        "Make the chart square",
        "make_square() gives the chart a square plot area, whatever the numbers on the axes.",
        "making the plot area square.",
        'chart.make_square()\nchart.save("square.png")'),
    "use_true_shape": Step(
        "Keep one unit the same length on both axes",
        "use_true_shape() makes 1 unit along x as long as 1 unit along y. It matters for maps and shapes. Here "
        "the heights go from about 140 to 160 and the marks from about 30 to 100, so the chart becomes tall and "
        "thin.",
        "using an equal aspect ratio.",
        'shape = sdata.chart(table)\nshape.draw_dots(x="height", y="marks")\nshape.use_true_shape()\n'
        'shape.save("true_shape.png")'),
    "rotate_labels_x": Step(
        "Turn the names under the x-axis",
        "This draws a bar for each student. Eighteen names do not fit side by side, so rotate_labels_x(90) stands "
        "them up.",
        "rotating the tick labels of the x-axis.",
        'names = sdata.chart(table)\nnames.draw_bars(x="name", y="marks")\nnames.rotate_labels_x(90)\n'
        'names.save("names_up.png")'),
    "rotate_labels_y": Step(
        "Turn the numbers beside the y-axis",
        "rotate_labels_y(30) turns the numbers beside the y-axis by 30 degrees.",
        "rotating the tick labels of the y-axis.",
        'names.rotate_labels_y(30)\nnames.save("turned_y.png")'),
    "use_frame_colour": Step(
        "Colour the frame",
        "use_frame_colour() gives one colour to the lines round the chart, the ticks, the numbers and the names "
        "of the axes. Here they become navy blue.",
        "setting the colour of the axes and their labels.",
        'names.use_frame_colour("navy")\nnames.save("navy_frame.png")'),

    # ---------------------------------------------------------------- 5.6 Showing and hiding ticks and the frame
    "hide_ticks_x": Step(
        "Hide the ticks of the x-axis",
        "This draws a dot for each mark, and hide_ticks_x() takes away the marks and the numbers under the x-axis.",
        "hiding the ticks of the x-axis.",
        'chart = sdata.chart(table)\nchart.draw_dots(x="hours", y="marks")\nchart.hide_ticks_x()\n'
        'chart.save("no_ticks_x.png")'),
    "show_ticks_x": Step(
        "Show them again",
        "show_ticks_x() is the opposite: the ticks and their numbers come back.",
        "showing the ticks of the x-axis.",
        'chart.show_ticks_x()\nchart.save("ticks_x_again.png")'),
    "hide_ticks_y": Step(
        "Hide the ticks of the y-axis",
        "The same for the y-axis.",
        "hiding the ticks of the y-axis.",
        'chart.hide_ticks_y()\nchart.save("no_ticks_y.png")'),
    "show_ticks_y": Step(
        "Show them again",
        "And back again.",
        "showing the ticks of the y-axis.",
        'chart.show_ticks_y()\nchart.save("ticks_y_again.png")'),
    "show_small_ticks_x": Step(
        "Add small ticks on the x-axis",
        "Small ticks without numbers sit between the numbered ticks. They help to read a value between two "
        "numbers.",
        "showing the minor ticks of the x-axis.",
        'chart.show_small_ticks_x()\nchart.save("small_ticks_x.png")'),
    "show_small_ticks_y": Step(
        "Add small ticks on the y-axis",
        "The same for the y-axis.",
        "showing the minor ticks of the y-axis.",
        'chart.show_small_ticks_y()\nchart.save("small_ticks_y.png")'),
    "hide_small_ticks_x": Step(
        "Take the small ticks off the x-axis",
        "hide_small_ticks_x() takes them away again.",
        "hiding the minor ticks of the x-axis.",
        'chart.hide_small_ticks_x()\nchart.save("no_small_x.png")'),
    "hide_small_ticks_y": Step(
        "Take the small ticks off the y-axis",
        "And the same for the y-axis.",
        "hiding the minor ticks of the y-axis.",
        'chart.hide_small_ticks_y()\nchart.save("no_small_y.png")'),
    "hide_frame": Step(
        "Hide the frame",
        "hide_frame() leaves only the dots: no axes, no ticks, no numbers. It suits a small picture or an icon.",
        "hiding the axes and their frame.",
        'chart.hide_frame()\nchart.save("no_frame.png")'),
    "show_frame": Step(
        "Show the frame again",
        "show_frame() brings the usual chart back. With the names of sides, such as \"top\" and \"right\", it "
        "also draws those lines, which a simplydata chart normally leaves out.",
        "showing the axes and their frame.",
        'chart.show_frame("top", "right")\nchart.save("full_frame.png")'),

    # ---------------------------------------------------------------- 5.7 Grid lines, legend and background
    "show_grid": Step(
        "Draw grid lines",
        "This draws the temperature of each city through the year. show_grid() adds lines across the chart, which "
        "help to read a value.",
        "showing grid lines.",
        'chart = sdata.chart(table)\nchart.draw_lines(x="month_number", y="temperature", colour="city")\n'
        'chart.show_grid()\nchart.save("grid.png")'),
    "hide_grid": Step(
        "Take the grid lines away",
        "hide_grid() takes them away again.",
        "hiding grid lines.",
        'chart.hide_grid()\nchart.save("no_grid.png")'),
    "label_legend": Step(
        "Name the legend",
        "The legend says which colour is which city. Normally its name is the column name, city. label_legend() "
        "gives it a name of your own.",
        "setting the title of the legend.",
        'chart.label_legend("Made-up city")\nchart.save("legend_name.png")'),
    "put_legend_at_top": Step(
        "Put the legend above the chart",
        "put_legend_at_top() puts the legend in one row above the chart, so the chart can be wider.",
        "placing the legend above the plot.",
        'chart.put_legend_at_top()\nchart.save("legend_top.png")'),
    "put_legend_at_bottom": Step(
        "Put the legend below the chart",
        "put_legend_at_bottom() puts it under the name of the x-axis.",
        "placing the legend below the plot.",
        'chart.put_legend_at_bottom()\nchart.save("legend_bottom.png")'),
    "put_legend_on_left": Step(
        "Put the legend on the left",
        "put_legend_on_left() puts it to the left of the chart.",
        "placing the legend left of the plot.",
        'chart.put_legend_on_left()\nchart.save("legend_left.png")'),
    "put_legend_on_right": Step(
        "Put the legend on the right",
        "put_legend_on_right() puts it to the right, outside the chart, so it never covers a line.",
        "placing the legend right of the plot.",
        'chart.put_legend_on_right()\nchart.save("legend_right.png")'),
    "hide_legend": Step(
        "Hide the legend",
        "hide_legend() takes the legend away, for example when the title already names the groups.",
        "removing the legend.",
        'chart.hide_legend()\nchart.save("no_legend.png")'),
    "use_background_colour": Step(
        "Colour the background",
        "use_background_colour() colours the area behind the lines. The page around the chart stays white.",
        "setting the background colour of the plot.",
        'chart.use_background_colour("ivory")\nchart.save("ivory.png")'),

    # ---------------------------------------------------------------- 5.8 Lines, shading and error bars
    "draw_line_at_x": Step(
        "Draw an upright line at one year",
        "This draws the population of each country over the years. draw_line_at_x() adds a dashed line at the "
        "year 2010, with a name in the legend.",
        "drawing a vertical line.",
        'chart = sdata.chart(table)\nchart.draw_lines(x="year", y="population", colour="country")\n'
        'chart.draw_line_at_x(2010, labelled="2010")\nchart.save("line_x.png")'),
    "draw_line_at_y": Step(
        "Draw a flat line at one value",
        "draw_line_at_y() adds a line across the chart at a population of 20.",
        "drawing a horizontal line.",
        'chart.draw_line_at_y(20, labelled="20")\nchart.save("line_y.png")'),
    "shade_between_x": Step(
        "Shade a stretch of years",
        "shade_between_x() shades the years 2008 to 2012 behind the lines.",
        "shading a vertical band.",
        'chart.shade_between_x(2008, 2012)\nchart.save("shade_x.png")'),
    "shade_between_y": Step(
        "Shade a band of values",
        "shade_between_y() shades the populations from 10 to 20 behind the lines.",
        "shading a horizontal band.",
        'chart.shade_between_y(10, 20)\nchart.save("shade_y.png")'),
    "shade_where": Step(
        "Shade where something is true",
        "shade_where() shades every year in which a country has a population above 46. The condition is written as "
        "in keep_rows_where.",
        "shading where a condition holds.",
        'chart.shade_where("population > 46")\nchart.save("shade_where.png")'),
    "draw_error_bars": Step(
        "Draw error bars",
        "This draws one dot for the average population of each year. draw_error_bars() adds a bar that shows the "
        "standard error, which says how sure the average is.",
        "drawing error bars.",
        'mean = sdata.chart(table)\nmean.draw_dots(x="year", y="population")\nmean.draw_error_bars("standard error")'
        '\nmean.save("error_bars.png")'),
    "draw_line_with_slope": Step(
        "Draw a line with a slope",
        "This draws forest against population, a dot for each country and year. draw_line_with_slope(1) adds the "
        "line where both numbers are the same.",
        "drawing a straight line with a given slope.",
        'dots = sdata.chart(table)\ndots.draw_dots(x="population", y="forest", colour="country")\n'
        'dots.draw_line_with_slope(1, labelled="same number")\ndots.save("slope.png")'),
    "draw_smooth_line": Step(
        "Draw a smooth line through the dots",
        "draw_smooth_line() draws a curve that follows the dots of each country, so a trend shows even when it "
        "is not straight.",
        "drawing a smoothed line (LOWESS).",
        'dots.draw_smooth_line()\ndots.save("smooth.png")'),
    "draw_side_histograms": Step(
        "Add small histograms at the edges",
        "draw_side_histograms() adds a small histogram along the top and the right edge, so you also see how each "
        "column spreads.",
        "adding marginal histograms.",
        'dots.draw_side_histograms()\ndots.save("side.png")'),
    "draw_answer_bars": Step(
        "Draw answers on a scale",
        "Answers such as \"agree\" or \"disagree\" need their own chart. This reads the practice table of course "
        "feedback and draws one bar for each question, with the middle answer in the centre. in_order= gives the "
        "answers from the lowest to the highest.",
        "drawing diverging bars of Likert answers.",
        'feedback = sdata.get_example("course_feedback")\nanswers = sdata.chart(feedback)\n'
        'answers.draw_answer_bars(columns=["teaching", "materials", "pace"],\n'
        '                         in_order=["strongly disagree", "disagree", "neutral", "agree", "strongly agree"])\n'
        'answers.save("answers.png")'),

    # ---------------------------------------------------------------- 5.9 More kinds of chart, and shapes
    "draw_pie": Step(
        "Draw a pie",
        "A pie is a circle cut into slices. Each slice is one fruit, as big as the number sold.",
        "drawing a pie chart.",
        'pie = sdata.chart(table)\npie.draw_pie(labels="fruit", values="count")\npie.save("pie.png")'),
    "draw_area": Step(
        "Draw areas",
        "An area is a line with the space under it coloured in. stacked=True puts the fruits on top of each "
        "other, so the top edge is the total sold each day.",
        "drawing a stacked area chart.",
        'area = sdata.chart(table)\narea.draw_area(x="day", y="count", colour="fruit", stacked=True)\narea.save("area.png")'),
    "draw_sticks": Step(
        "Draw sticks",
        "draw_sticks() draws a thin line from 0 up to each value, with a dot on top. Here each stick is the number "
        "of fruits sold at one price.",
        "drawing a stem plot.",
        'sticks = sdata.chart(table)\nsticks.draw_sticks(x="price", y="count")\nsticks.save("sticks.png")'),
    "draw_event_lines": Step(
        "Draw a short line for each value",
        "draw_event_lines() draws a short upright line at each price, one row for each fruit. You see at once "
        "which fruits are cheap.",
        "drawing an event plot.",
        'events = sdata.chart(table)\nevents.draw_event_lines(x="price", y="fruit")\nevents.save("events.png")'),
    "draw_band": Step(
        "Draw a band",
        "A band is the space between a low and a high column, with one row for each x. So this keeps the apples "
        "of the corner shop in a copy, one row for each day, and adds two columns, 5 below and 5 above each count. "
        "The band goes between them, and a line shows the count itself.",
        "filling the area between two lines.",
        'apples = table.make_copy()\napples.keep_rows_where("fruit", is_equal_to="apple")\n'
        'apples.keep_rows_where("shop", is_equal_to="Corner shop")\n'
        'apples.add_column("fewer", "count - 5")\napples.add_column("more", "count + 5")\nband = sdata.chart(apples)\n'
        'band.draw_band(x="day", between=["fewer", "more"])\nband.draw_lines(x="day", y="count")\nband.save("band.png")'),
    "draw_polar": Step(
        "Draw a round chart",
        "Some values go round, such as the direction of the wind. This reads the weather table and draws each "
        "month as a dot: how far round is the wind direction, and how far out is the wind speed.",
        "drawing on polar axes.",
        'wind = sdata.chart(sdata.get_example("weather"))\n'
        'wind.draw_polar(angle="wind_direction", distance="wind_speed", colour="city")\nwind.save("polar.png")'),
    "draw_time_bars": Step(
        "Draw bars from a start to an end",
        "draw_time_bars() draws one bar on each row, from its start to its end, as in a work plan. Here the start "
        "and the end are typed in as lists.",
        "drawing a timeline (a Gantt chart).",
        'plan = sdata.chart(table)\n'
        'plan.draw_time_bars(start=[1, 3, 6], end=[4, 7, 9], y=["order fruit", "sell fruit", "count money"])\n'
        'plan.save("time_bars.png")'),
    "draw_rectangle": Step(
        "Mark an area with a rectangle",
        "This draws the number sold against the price, and a see-through rectangle over the dear fruits.",
        "drawing a rectangle on a chart.",
        'shapes = sdata.chart(table)\nshapes.draw_dots(x="price", y="count")\n'
        'shapes.draw_rectangle(x_between=[0.3, 0.55], y_between=[5, 50])\nshapes.save("rectangle.png")'),
    "draw_circle": Step(
        "Mark a place with a circle",
        "centre= and radius= are in the units of the axes. The two axes have very different units here, so the "
        "circle looks flat. use_true_shape() would make it round.",
        "drawing a circle on a chart.",
        'shapes.draw_circle(centre=[0.1, 40], radius=0.05)\nshapes.save("circle.png")'),
    "draw_oval": Step(
        "Mark a place with an oval",
        "An oval has its own width and height, both in the units of the axes.",
        "drawing an ellipse on a chart.",
        'shapes.draw_oval(centre=[0.2, 15], width=0.1, height=10)\nshapes.save("oval.png")'),
    "draw_polygon": Step(
        "Draw a shape with straight sides",
        "corners= gives the corners in order, and the last one joins the first.",
        "drawing a polygon on a chart.",
        'shapes.draw_polygon(corners=[[0.05, 45], [0.15, 49], [0.1, 30]])\nshapes.save("polygon.png")'),
    "draw_arrow": Step(
        "Draw an arrow",
        "draw_arrow() draws an arrow from start= to end=, both as [x, y]. labelled= writes words at its start.",
        "drawing an arrow on a chart.",
        'shapes.draw_arrow(start=[0.3, 55], end=[0.5, 55], labelled="dearer")\nshapes.save("arrow.png")'),
    "draw_triangles_between_points": Step(
        "Join the dots into triangles",
        "draw_triangles_between_points() joins the dots into triangles, so that no dot is inside the circle "
        "through the corners of any triangle. Maps are often made from such triangles.",
        "drawing a triangle mesh (Delaunay).",
        'mesh = sdata.chart(table)\nmesh.draw_triangles_between_points(x="price", y="count")\nmesh.save("triangles.png")'),

    # ---------------------------------------------------------------- 5.10 Maps of values and the colour bar
    "draw_contour": Step(
        "Draw a map of heights",
        "draw_contour() colours each place by its height, in bands. Places in one band have about the same height, "
        "and the colour bar says which colour is which height.",
        "drawing a filled contour map.",
        'land = sdata.chart(table)\nland.draw_contour(x="east", y="north", z="height")\nland.save("contour.png")'),
    "label_colour_bar": Step(
        "Name the colour bar",
        "label_colour_bar() writes a name beside the colour bar.",
        "setting the label of the colour bar.",
        'land.label_colour_bar("Height (m)")\nland.save("bar_name.png")'),
    "put_colour_bar_inside": Step(
        "Put the colour bar inside the map",
        "put_colour_bar_inside() puts a small colour bar in a corner of the map, and the map gets the room back.",
        "placing the colour bar inside the plot.",
        'land.put_colour_bar_inside("bottom right")\nland.save("bar_inside.png")'),
    "show_counts_on_colour_bar": Step(
        "Count the places of each colour",
        "show_counts_on_colour_bar() draws a small histogram along the colour bar: how many places have each "
        "colour.",
        "adding a histogram to the colour bar.",
        'land.show_counts_on_colour_bar()\nland.save("bar_counts.png")'),
    "hide_counts_on_colour_bar": Step(
        "Take the counts away",
        "hide_counts_on_colour_bar() is the opposite.",
        "removing the histogram from the colour bar.",
        'land.hide_counts_on_colour_bar()\nland.save("bar_no_counts.png")'),
    "draw_flow_arrows": Step(
        "Draw arrows that show a direction",
        "draw_flow_arrows() draws an arrow at each place. slope_of=\"height\" makes each arrow point the way the "
        "ground goes up, as long as the slope is steep.",
        "drawing a field of arrows (a quiver plot).",
        'slope = sdata.chart(table)\nslope.draw_contour(x="east", y="north", z="height")\n'
        'slope.draw_flow_arrows(x="east", y="north", slope_of="height")\nslope.save("arrows.png")'),
    "draw_surface": Step(
        "Draw the island as a landscape",
        "draw_surface() draws the heights as a landscape in 3D, coloured by height.",
        "drawing a 3D surface.",
        'hill = sdata.chart(table)\nhill.draw_surface(x="east", y="north", z="height")\nhill.save("surface.png")'),
    "draw_hexagon_bins": Step(
        "Count dots in hexagons",
        "When many dots fall on each other, draw_hexagon_bins() counts them in small hexagons: the darker, the more "
        "dots. Here the dots are the heights of the island from west to east.",
        "drawing a hexagonal binning plot.",
        'hexes = sdata.chart(table)\nhexes.draw_hexagon_bins(x="east", y="height", with_bins=10)\nhexes.save("hexagons.png")'),
    "sdata.pick_colours_with_sliders": Step(
        "Pick colours with sliders",
        "In a Jupyter notebook this shows sliders, and the colours change as you move them. Outside Jupyter, as "
        "when the book is built, it says what it needs.",
        "choosing a palette with sliders (seaborn widgets).",
        'sdata.pick_colours_with_sliders(kind="dark")'),
    "draw_flow_bands": Step(
        "Draw bands that flow",
        "A Sankey diagram shows how an amount splits up. This reads the fruit table and keeps the market stall, "
        "because the diagram grows from one place. Each band goes from the stall to a fruit and is as wide as the "
        "number sold.",
        "drawing a Sankey diagram.",
        'fruit = sdata.get_example("fruit")\nfruit.keep_rows_where("shop", is_equal_to="Market stall")\nflows = sdata.chart(fruit)\n'
        'flows.draw_flow_bands(links_from="shop", links_to="fruit", strength="count")\nflows.save("flow.png")'),

    # ---------------------------------------------------------------- 5.11 Several charts, moving charts, web pages
    "draw_one_chart_for_each_group_in": Step(
        "Draw one small chart for each city",
        "draw_one_chart_for_each_group_in() splits the chart into one small chart for each city, 3 in a row. All "
        "of them have the same axes, so they are easy to compare.",
        "drawing small multiples (facets).",
        'small = sdata.chart(table)\nsmall.draw_lines(x="month_number", y="temperature")\n'
        'small.draw_one_chart_for_each_group_in("city", per_row=3)\nsmall.save("small_charts.png")'),
    "sdata.put_side_by_side": Step(
        "Put two charts side by side",
        "This makes two charts, one of the temperature and one of the rain. sdata.put_side_by_side() puts them on "
        "one page, and with_letters=True writes A and B on them.",
        "putting figures side by side (subplots in a row).",
        'warm = sdata.chart(table)\nwarm.draw_lines(x="month_number", y="temperature", colour="city")\n'
        'wet = sdata.chart(table)\nwet.draw_bars(x="city", y="rain")\n'
        'sdata.put_side_by_side(warm, wet, with_letters=True).save("side_by_side.png")'),
    "sdata.put_one_above_other": Step(
        "Put one chart above the other",
        "sdata.put_one_above_other() puts the same two charts on top of each other.",
        "putting figures in a column (subplots in a column).",
        'sdata.put_one_above_other(warm, wet).save("one_above_other.png")'),
    "sdata.put_in_rows_and_columns": Step(
        "Put charts in rows and columns",
        "Each inner list is one row. The temperature chart is named twice in the first row, so it spans the whole "
        "row, and two charts share the second row.",
        "arranging figures in a grid (subplot mosaic).",
        'windy = sdata.chart(table)\nwindy.draw_dots(x="wind_speed", y="rain")\n'
        'sdata.put_in_rows_and_columns([[warm, warm], [wet, windy]]).save("rows_and_columns.png")'),
    "add_zoom_box": Step(
        "Add a close-up box",
        "add_zoom_box() shows a part of the chart bigger, in a small box: here the summer months.",
        "adding a zoomed inset.",
        'warm.add_zoom_box(x_between=[6, 8], y_between=[15, 27])\nwarm.save("zoom.png")'),
    "animate": Step(
        "Make a moving chart",
        "animate() makes one picture for each month and plays them one after the other. A .gif file keeps the "
        "movement. The book cannot move, so it shows no picture here.",
        "making an animation.",
        'moving = sdata.chart(table)\nmoving.draw_bars(x="city", y="temperature")\nmoving.animate(over="month_number")\n'
        'moving.save("months.gif")'),
    "show_when_pointing": Step(
        "Choose what a web page shows when you point",
        "A chart can also be a web page. Saved with a name that ends in .html, it opens in a web browser with no "
        "internet. show_when_pointing() says which columns appear when the pointer rests on a line.",
        "setting the hover text of an interactive figure.",
        'web = sdata.chart(table)\nweb.draw_lines(x="month_number", y="temperature", colour="city")\n'
        'web.show_when_pointing("month", "rain")\nweb.save("temperature.html")'),
    "add_range_bar_x": Step(
        "Add a bar to choose part of the x-axis",
        "add_range_bar_x() adds a small bar under the x-axis of the web page. You drag its ends to look at a part "
        "of the year.",
        "adding a range slider to an interactive figure.",
        'web.add_range_bar_x()\nweb.save("temperature_bar.html")'),
    "show_in_web_page": Step(
        "Open the chart as a web page",
        "show_in_web_page() opens the chart as a web page at once: in Jupyter below the cell, from a script in your "
        "web browser. The book cannot open a browser, so the line starts with #. Take away the # to try it.",
        "showing an interactive figure.",
        '# web.show_in_web_page()'),

    # ---------------------------------------------------------------- 5.12 Charts in 3D
    "draw_contour_3d": Step(
        "Draw heights in 3D",
        "draw_contour_3d() draws the bands of equal height at their own height, inside a 3D box.",
        "drawing contours in 3D.",
        'hill = sdata.chart(table)\nhill.draw_contour_3d(x="east", y="north", z="height")\nhill.save("contour_3d.png")'),
    "label_z": Step(
        "Name the z-axis",
        "A 3D chart has a third axis, z, which goes up. label_z() names it.",
        "writing the name of the z-axis.",
        'hill.label_z("Height (m)")\nhill.save("label_z.png")'),
    "set_range_z": Step(
        "Choose where the z-axis starts and ends",
        "set_range_z() lets the z-axis go from -10 to 140 metres.",
        "setting the limits of the z-axis.",
        'hill.set_range_z(-10, 140)\nhill.save("range_z.png")'),
    "put_ticks_z": Step(
        "Choose the ticks of the z-axis",
        "put_ticks_z() puts the ticks of the z-axis at 0, 50 and 100.",
        "setting the tick positions of the z-axis.",
        'hill.put_ticks_z(0, 50, 100)\nhill.save("ticks_z.png")'),
    "look_from": Step(
        "Look from another place",
        "look_from() chooses where you stand: height= is how many degrees above the ground, around= how far you "
        "walk round the island.",
        "setting the viewing angle of a 3D chart.",
        'hill.look_from(height=20, around=45)\nhill.save("look_from.png")'),
    "flip_z": Step(
        "Turn the z-axis upside down",
        "flip_z() puts the high numbers at the bottom, as for the depth of the sea. Then undo() turns it back.",
        "turning the z-axis upside down.",
        'hill.flip_z()\nhill.save("flipped_z.png")\nhill.undo()'),
    "draw_dots_3d": Step(
        "Draw dots in 3D",
        "draw_dots_3d() draws a dot for each place, floating at its height.",
        "drawing a 3D scatter plot.",
        'dots = sdata.chart(table)\ndots.draw_dots_3d(x="east", y="north", z="height")\ndots.save("dots_3d.png")'),
    "use_log_scale_z": Step(
        "Use a log scale on the z-axis",
        "Some heights are below 0, and a plain log scale has no 0. through_zero=True keeps the scale straight "
        "near 0 and a log scale further out.",
        "using a logarithmic z-axis.",
        'dots.use_log_scale_z(through_zero=True)\ndots.save("log_z.png")'),
    "use_scale_z": Step(
        "Go back to an even scale",
        "use_scale_z(\"even\") takes the log scale away again.",
        "choosing the scale of the z-axis.",
        'dots.use_scale_z("even")\ndots.save("even_z.png")'),
    "draw_lines_3d": Step(
        "Draw a line in 3D",
        "This keeps one line of places, from south to north at east 7, in a copy of the table. draw_lines_3d() "
        "joins them in the order of the table, like a walk across the island.",
        "drawing a line in 3D.",
        'walk = table.make_copy()\nwalk.keep_rows_where("east", is_equal_to=7)\npath = sdata.chart(walk)\n'
        'path.draw_lines_3d(x="east", y="north", z="height")\npath.save("lines_3d.png")'),
    "draw_sticks_3d": Step(
        "Draw sticks in 3D",
        "draw_sticks_3d() draws a stick from the floor up to each place of the walk, with a dot on top.",
        "drawing a 3D stem plot.",
        'sticks = sdata.chart(walk)\nsticks.draw_sticks_3d(x="east", y="north", z="height")\nsticks.save("sticks_3d.png")'),
    "draw_bars_3d": Step(
        "Draw bars in 3D",
        "This reads the weather table. draw_bars_3d() stands a bar for each month and city, as high as the rain.",
        "drawing 3D bars.",
        'weather = sdata.get_example("weather")\nbars = sdata.chart(weather)\n'
        'bars.draw_bars_3d(x="month", y="city", z="rain")\nbars.save("bars_3d.png")'),
    "draw_cubes_3d": Step(
        "Draw small cubes",
        "draw_cubes_3d() puts a small cube at whole-number places. This adds a column \"level\", the height in "
        "steps of 30 metres, and puts a cube at the level of each place.",
        "drawing voxels.",
        'table.add_column("level", "height // 30")\ncubes = sdata.chart(table)\n'
        'cubes.draw_cubes_3d(x="east", y="north", z="level", colour="level")\ncubes.save("cubes.png")'),
    "draw_flow_arrows_3d": Step(
        "Draw arrows in 3D",
        "draw_flow_arrows_3d() draws an arrow at each place from its parts along x, y and z. This adds three "
        "columns, so the arrows go round the middle of the island and do not go up or down.",
        "drawing a 3D field of arrows (quiver).",
        'table.add_column("across", "(north - 7) / 7")\ntable.add_column("along", "(7 - east) / 7")\n'
        'table.add_column("up", "height * 0")\nturning = sdata.chart(table)\n'
        'turning.draw_flow_arrows_3d(x="east", y="north", z="height", part_x="across", part_y="along", part_z="up")\n'
        'turning.save("arrows_3d.png")'),

    # ---------------------------------------------------------------- 5.13 Survival, studies, time and signals
    "draw_survival_curves": Step(
        "Draw survival curves",
        "A survival curve shows the share of patients still without the event over time. This draws one curve for "
        "each treatment. A small mark shows where a patient left the study without the event.",
        "drawing Kaplan-Meier curves.",
        'curves = sdata.chart(table)\ncurves.draw_survival_curves(time="days", event="died", colour="treatment")\n'
        'curves.save("survival.png")'),
    "draw_forest_plot": Step(
        "Draw a forest plot",
        "A forest plot shows many results with their intervals, one line each. This compares the marks of each "
        "pair of subjects, and draws each difference as a dot with its 95 % interval as a line.",
        "drawing a forest plot.",
        'marks = sdata.get_example("marks")\npairs = marks.compare_each_pair_of("marks", for_each_group_in="subject")\n'
        'forest = pairs.start_chart()\nforest.draw_forest_plot(x="difference", y="group 1")\nforest.save("forest.png")'),
    "dist.draw_chart": Step(
        "Draw a distribution",
        "sdata.distribution() makes a named distribution, such as the normal curve. draw_chart() draws its curve "
        "and gives back a chart that you can save.",
        "drawing a probability density.",
        'dist = sdata.distribution("normal")\ncurve = dist.draw_chart()\ncurve.save("normal.png")'),
    "draw_trend_and_season": Step(
        "Split a series into trend and season",
        "This reads the visitors of two museums each month and keeps one museum. draw_trend_and_season() draws "
        "four panels: the visitors, the slow trend, the pattern that comes back every year, and the rest.",
        "plotting a seasonal decomposition.",
        'visitors = sdata.get_example("visitors")\nvisitors.keep_rows_where("museum", is_equal_to="Harbour Museum")\n'
        'season = visitors.start_chart()\nseason.draw_trend_and_season(x="month", y="visitors", repeats_every="year")\n'
        'season.save("season.png")'),
    "draw_autocorrelation_bars": Step(
        "Draw how a series is like itself",
        "draw_autocorrelation_bars() draws the correlation of the visitors with the visitors 1, 2, 3 and more "
        "months before. A high stick at 12 means that each month is like the same month a year before.",
        "plotting the autocorrelation function.",
        'again = visitors.start_chart()\nagain.draw_autocorrelation_bars("visitors", sorted_by="month")\n'
        'again.save("autocorrelation.png")'),
    "draw_lag_dots": Step(
        "Draw each value against an earlier one",
        "draw_lag_dots() draws each month against 1 month before and against 12 months before. Dots near the "
        "dashed line mean the two are alike.",
        "drawing a lag plot.",
        'lags = visitors.start_chart()\nlags.draw_lag_dots("visitors", sorted_by="month", rows_back=[1, 12])\n'
        'lags.save("lags.png")'),
    "draw_cross_correlation_bars": Step(
        "Draw how two series follow each other",
        "This reads the practice table of a sensor with two signals. draw_cross_correlation_bars() shifts the "
        "second signal back and forth: a high stick at a shift means the second follows the first that many rows "
        "later.",
        "plotting the cross-correlation function.",
        'sensor = sdata.get_example("sensor")\nfollow = sdata.chart(sensor)\n'
        'follow.draw_cross_correlation_bars("signal", "vibration", sorted_by="time", rows_back=20)\n'
        'follow.save("cross.png")'),
    "draw_peak_dots": Step(
        "Mark the peaks",
        "This draws the signal as a line. draw_peak_dots() puts a dot on each peak that is at least 1 high and at "
        "least 0.05 seconds from the next.",
        "marking the peaks of a signal.",
        'peaks = sdata.chart(sensor)\npeaks.draw_lines(x="time", y="signal")\npeaks.draw_peak_dots(is_at_least=1, apart=0.05)\n'
        'peaks.save("peaks.png")'),
    "draw_spectrum_over_time": Step(
        "Draw how the cycles change over time",
        "draw_spectrum_over_time() cuts the signal into pieces of 100 readings and finds the strength of each "
        "speed of cycle in each piece. The colours show the strength.",
        "drawing a spectrogram.",
        'cycles = sdata.chart(sensor)\ncycles.draw_spectrum_over_time("signal", sorted_by="time", window=100)\n'
        'cycles.save("spectrum.png")'),
    "system.draw_chart": Step(
        "Draw how a system answers",
        "sdata.system() makes a system from a formula, as in control engineering. draw_chart(show=\"step\") draws "
        "how its output moves when the input jumps from 0 to 1 and stays there.",
        "plotting the step response of a system.",
        'system = sdata.system("1 / (s**2 + 2*s + 5)")\nresponse = system.draw_chart(show="step")\n'
        'response.save("step.png")'),

    # ---------------------------------------------------------------- 6.1 Making a list of numbers and looking at it
    "sdata.number_list": Step(
        "Make a list of numbers",
        "sdata.number_list() makes a list of numbers from a start, an end and a step. Here it counts from 0 to 100 "
        "in steps of 25, and the end is included.",
        "making an array of evenly spaced numbers (arange, linspace).",
        "sdata.number_list(0, to=100, step=25)"),
    "sdata.make_random_numbers": Step(
        "Make random numbers",
        "This throws a dice 10 times: whole numbers from 1 to 6. with_seed=1 gives the same numbers every time, so "
        "you can check your work.",
        "making random numbers (random.default_rng).",
        "dice = sdata.make_random_numbers(how_many=10, between=[1, 6], whole_numbers=True, with_seed=1)"),
    "nums.show": Step(
        "Show every number",
        "show() prints every number of the list.",
        "printing an array.",
        "dice.show()"),
    "nums.show_first_numbers": Step(
        "Take a column as numbers and show the first",
        "get_column() takes the temperatures out of the table as a list of numbers. show_first_numbers(5) shows "
        "the first 5.",
        "looking at the first items of an array.",
        'temperatures = table.get_column("temperature")\ntemperatures.show_first_numbers(5)'),
    "nums.show_last_numbers": Step(
        "Show the last numbers",
        "show_last_numbers(3) shows the last 3: the cold end of the year in Frostby.",
        "looking at the last items of an array.",
        "temperatures.show_last_numbers(3)"),
    "nums.get_number_at": Step(
        "Get the number at a position",
        "Positions count from 0, as in Python, so get_number_at(0) is the first number.",
        "taking one item of an array by its index.",
        "temperatures.get_number_at(0)"),
    "nums.count": Step(
        "Count the numbers",
        "count() says how many numbers the list has: 12 months for each of 3 cities.",
        "finding the size of an array.",
        "temperatures.count()"),
    "nums.count_empty_numbers": Step(
        "Count the empty numbers",
        "An empty number is a value that is missing. This list has none.",
        "counting the missing values (NaN) of an array.",
        "temperatures.count_empty_numbers()"),
    "nums.find_kind_of_numbers": Step(
        "Find the kind of numbers",
        "Numbers are whole numbers, decimal numbers, or yes or no. The temperatures have decimals.",
        "reading the data type (dtype) of an array.",
        "temperatures.find_kind_of_numbers()"),
    "nums.find_memory_used": Step(
        "See how much memory the numbers take",
        "Each decimal number takes 8 bytes of the computer's memory, so the 36 numbers take 288 bytes.",
        "reading the memory an array uses (nbytes).",
        "temperatures.find_memory_used()"),

    # ---------------------------------------------------------------- 6.2 Maths on a list, in words
    "nums.add": Step(
        "Add a number to every number",
        "This takes the rain of each month as numbers and adds 5 mm to every one. The list changes, and the first 3 "
        "show the new values.",
        "adding a number to every item of an array.",
        'rain = table.get_column("rain")\nrain.add(5)\nrain.show_first_numbers(3)'),
    "nums.subtract": Step(
        "Take a number away",
        "subtract(5) takes the 5 away again.",
        "subtracting a number from every item.",
        "rain.subtract(5)\nrain.show_first_numbers(3)"),
    "nums.times": Step(
        "Multiply every number",
        "times(2) doubles every number.",
        "multiplying every item by a number.",
        "rain.times(2)\nrain.show_first_numbers(3)"),
    "nums.divide_by": Step(
        "Divide every number",
        "divide_by(2) halves every number, so the rain is back as it was.",
        "dividing every item by a number.",
        "rain.divide_by(2)\nrain.show_first_numbers(3)"),
    "nums.raise_to_power": Step(
        "Raise every number to a power",
        "raise_to_power(2) squares every number: 18 becomes 324.",
        "raising every item to a power.",
        "rain.raise_to_power(2)\nrain.show_first_numbers(3)"),
    "nums.take_square_root": Step(
        "Take the square root",
        "The square root undoes the square, so the rain is back again.",
        "taking the square root of every item.",
        "rain.take_square_root()\nrain.show_first_numbers(3)"),
    "nums.take_cube_root": Step(
        "Take the cube root",
        "The cube root of 27 is 3, because 3 x 3 x 3 = 27. Unlike the square root, it also works for numbers below 0.",
        "taking the cube root of every item.",
        "rain.take_cube_root()\nrain.show_first_numbers(3)"),
    "nums.take_absolute_value": Step(
        "Take away the minus signs",
        "This takes the temperatures again. take_absolute_value() takes away every minus sign, so -10.4 becomes 10.4.",
        "taking the absolute value of every item.",
        'temperatures = table.get_column("temperature")\ntemperatures.take_absolute_value()\n'
        'temperatures.show_last_numbers(3)'),
    "nums.round_to": Step(
        "Round every number",
        "round_to(0) rounds to whole numbers. A number exactly halfway goes to the even neighbour, as in R and NumPy.",
        "rounding every item.",
        "temperatures.round_to(0)\ntemperatures.show_last_numbers(3)"),
    "nums.take_log": Step(
        "Take the logarithm",
        "This takes the rain again. take_log() gives the natural logarithm of every number; base=10 or base=2 give "
        "other logarithms.",
        "taking the logarithm of every item.",
        'rain = table.get_column("rain")\nrain.take_log()\nrain.show_first_numbers(3)'),
    "nums.take_exp": Step(
        "Undo the logarithm",
        "take_exp() is the opposite of take_log(), so the rain comes back.",
        "taking the exponential of every item.",
        "rain.take_exp()\nrain.show_first_numbers(3)"),

    # ---------------------------------------------------------------- 6.3 Running totals, changes and products
    "nums.turn_into_running_total": Step(
        "Make a running total",
        "This keeps the rain of the first city, one number for each month. turn_into_running_total() makes each "
        "number the total so far, so the last one is the rain of the whole year.",
        "taking the cumulative sum (cumsum).",
        'rain = table.get_column("rain").keep_first_numbers(12)\nrain.turn_into_running_total()\nrain.show_last_numbers(3)'),
    "nums.turn_into_changes": Step(
        "Find the change from month to month",
        "turn_into_changes() makes each number its change from the number before. The list gets one number shorter.",
        "taking the differences between neighbours (diff).",
        'warmth = table.get_column("temperature").keep_first_numbers(12)\nwarmth.turn_into_changes()\nwarmth.show()'),
    "nums.turn_into_slopes": Step(
        "Find the slope at each month",
        "turn_into_slopes() says how fast the temperature changes at each month. Unlike the changes, the list keeps "
        "its length.",
        "taking the gradient of an array.",
        'slopes = table.get_column("temperature").keep_first_numbers(12)\nslopes.turn_into_slopes()\nslopes.show()'),
    "nums.convolve_with": Step(
        "Slide a small list along the numbers",
        "convolve_with() slides a small list along the numbers and adds up the products. With three thirds it gives "
        "the average of each month and its two neighbours; the first and last have only one neighbour, so they come "
        "out lower.",
        "convolving two arrays.",
        'smooth = table.get_column("temperature").keep_first_numbers(12)\n'
        'smooth.convolve_with([1 / 3, 1 / 3, 1 / 3], keep="same")\nsmooth.show()'),
    "nums.find_product": Step(
        "Multiply all the numbers together",
        "find_product() multiplies every number of the list: 1 x 2 x 3 x 4 x 5 = 120.",
        "taking the product of an array.",
        "sdata.number_list(1, to=5).find_product()"),
    "nums.find_dot_product_with": Step(
        "Find the dot product",
        "The dot product multiplies two lists number by number and adds up: 1 x 4 + 2 x 5 + 3 x 6 = 32.",
        "taking the dot product of two arrays.",
        "sdata.number_list(1, 2, 3).find_dot_product_with(sdata.number_list(4, 5, 6))"),
    "nums.find_cross_product_with": Step(
        "Find the cross product",
        "The cross product of two lists of 3 numbers is a direction at right angles to both. From east and north, "
        "it points straight up.",
        "taking the cross product of two arrays.",
        "sdata.number_list(1, 0, 0).find_cross_product_with(sdata.number_list(0, 1, 0))"),
    "nums.find_size": Step(
        "Find the length of a list",
        "find_size() gives the length of a list as one number: the square root of the sum of the squares. For 3 and "
        "4 it is 5, as for the long side of a triangle.",
        "taking the norm of an array.",
        "sdata.number_list(3, 4).find_size()"),
    "nums.work_on_bits": Step(
        "Work on the bits",
        "A computer keeps a whole number as bits, ones and zeros. \"count ones\" counts the ones of each number: "
        "3 is 11 in bits, so it has 2.",
        "working on the bits of whole numbers (bitwise words).",
        'bits = sdata.number_list(1, 2, 3, 4)\nbits.work_on_bits("count ones")\nbits.show()'),

    # ---------------------------------------------------------------- 6.4 Rounding, angles and positions
    "nums.round_down": Step(
        "Round down",
        "This takes the depth of each station in tens of metres. round_down() rounds every number down to a whole "
        "number.",
        "rounding down (floor).",
        'tens = table.get_column("depth").divide_by(10)\ndown = tens.make_copy()\ndown.round_down()\n'
        'down.show_first_numbers(4)'),
    "nums.round_up": Step(
        "Round up",
        "round_up() rounds every number up instead.",
        "rounding up (ceil).",
        "up = tens.make_copy()\nup.round_up()\nup.show_first_numbers(4)"),
    "nums.take_whole_part": Step(
        "Keep the whole part",
        "take_whole_part() drops the decimals. For numbers above 0 it is the same as round_down(); for -2.7 it "
        "gives -2, and round_down() gives -3.",
        "truncating to the whole part (trunc).",
        "whole = tens.make_copy()\nwhole.take_whole_part()\nwhole.show_first_numbers(4)"),
    "nums.turn_into_whole_numbers": Step(
        "Make them whole numbers",
        "After rounding, the numbers are still decimal numbers with .0 at the end. turn_into_whole_numbers() makes "
        "them true whole numbers.",
        "changing the data type to integers (astype).",
        "down.turn_into_whole_numbers()\ndown.find_kind_of_numbers()"),
    "nums.turn_into_decimal_numbers": Step(
        "Make them decimal numbers again",
        "turn_into_decimal_numbers() is the opposite, for example before a division.",
        "changing the data type to floats (astype).",
        "down.turn_into_decimal_numbers()\ndown.find_kind_of_numbers()"),
    "nums.change_angles_to": Step(
        "Change degrees into radians",
        "The current directions are in degrees. change_angles_to(\"radians\") changes them into radians, the unit of "
        "angles in maths, where a full turn is about 6.28.",
        "converting degrees to radians.",
        'directions = table.get_column("current_direction")\ndirections.change_angles_to("radians")\n'
        'directions.show_first_numbers(3)'),
    "nums.take_sin": Step(
        "Find the east part of each direction",
        "The sine of a compass direction is how much it goes east. full_turn=360 says the angles are in degrees.",
        "taking the sine of every item.",
        'east = table.get_column("current_direction")\neast.take_sin(full_turn=360)\neast.show_first_numbers(3)'),
    "nums.take_cos": Step(
        "Find the north part of each direction",
        "The cosine is how much it goes north.",
        "taking the cosine of every item.",
        'north = table.get_column("current_direction")\nnorth.take_cos(full_turn=360)\nnorth.show_first_numbers(3)'),
    "nums.take_tan": Step(
        "Find the tangent",
        "The tangent is the sine divided by the cosine. Near 90 degrees it becomes very big.",
        "taking the tangent of every item.",
        'slope = table.get_column("current_direction")\nslope.take_tan(full_turn=360)\nslope.show_first_numbers(3)'),
    "draw_wind_rose": Step(
        "Draw a rose of directions",
        "draw_wind_rose() draws a bar round a compass for each 30 degrees, as long as the number of stations whose "
        "current goes that way.",
        "drawing directions as bars round a compass (a polar bar chart).",
        'rose = sdata.chart(table)\nrose.draw_wind_rose(direction="current_direction")\nrose.save("rose.png")'),
    "nums.find_where_biggest": Step(
        "Find where the biggest number is",
        "find_where_biggest() gives the position of the biggest zinc value, counting from 0.",
        "finding the index of the biggest item (argmax).",
        'zinc = table.get_column("zinc")\nzinc.find_where_biggest()'),
    "nums.find_where_smallest": Step(
        "Find where the smallest number is",
        "And the position of the smallest.",
        "finding the index of the smallest item (argmin).",
        "zinc.find_where_smallest()"),
    "nums.make_pair_table_with": Step(
        "Make a table of every pair",
        "make_pair_table_with() puts each number with each other number, as in a times table: here 1, 2 and 3 "
        "times 10 and 20.",
        "taking the outer product of two arrays.",
        "pairs = sdata.number_list(1, 2, 3).make_pair_table_with(sdata.number_list(10, 20))\npairs.show_first_rows()"),

    # ---------------------------------------------------------------- 6.5 Choosing numbers from a list
    "nums.keep_each_number_that": Step(
        "Keep the numbers that pass a test",
        "This keeps the months with more than 100 mm of rain.",
        "choosing the items of an array that pass a test (boolean indexing).",
        'wet = table.get_column("rain")\nwet.keep_each_number_that(is_above=100)\nwet.show()'),
    "nums.remove_each_number_that": Step(
        "Remove the numbers that pass a test",
        "This removes the temperatures below 0 and counts what is left.",
        "removing the items of an array that pass a test.",
        'mild = table.get_column("temperature")\nmild.remove_each_number_that(is_below=0)\nmild.count()'),
    "nums.keep_first_numbers": Step(
        "Keep the first numbers",
        "keep_first_numbers(12) keeps the first 12: the months of the first city.",
        "taking the first items of an array (slicing).",
        'first = table.get_column("temperature")\nfirst.keep_first_numbers(12)\nfirst.count()'),
    "nums.keep_last_numbers": Step(
        "Keep the last numbers",
        "keep_last_numbers(12) keeps the last 12: the months of the last city.",
        "taking the last items of an array (slicing).",
        'last = table.get_column("temperature")\nlast.keep_last_numbers(12)\nlast.count()'),
    "nums.keep_random_numbers": Step(
        "Keep some numbers at random",
        "keep_random_numbers() keeps 5 numbers picked at random, in their own order. with_seed=1 gives the same pick "
        "every time.",
        "taking a random sample of an array.",
        'some = table.get_column("temperature")\nsome.keep_random_numbers(5, with_seed=1)\nsome.show()'),
    "nums.keep_numbers_by_position": Step(
        "Keep numbers by their position",
        "This keeps the positions 0 to 11 in steps of 3: one month in each season of the first city.",
        "choosing items by their index (slicing with a step).",
        'seasons = table.get_column("temperature")\nseasons.keep_numbers_by_position(0, to=11, step=3)\nseasons.show()'),
    "nums.remove_numbers_by_position": Step(
        "Remove numbers by their position",
        "remove_numbers_by_position(\"last\") removes the last number.",
        "deleting items by their index.",
        'seasons.remove_numbers_by_position("last")\nseasons.show()'),
    "nums.remove_duplicate_numbers": Step(
        "Remove numbers that repeat",
        "remove_duplicate_numbers() keeps each number once, where it first comes.",
        "keeping the unique items of an array.",
        'once = table.get_column("rain")\nonce.remove_duplicate_numbers()\nonce.count()'),
    "nums.replace_each_number_that": Step(
        "Replace numbers that pass a test",
        "Say the rain gauge could not measure more than 100 mm. replace_each_number_that() makes those months empty.",
        "replacing the items of an array that pass a test.",
        'gauge = table.get_column("rain")\ngauge.replace_each_number_that(is_above=100, with_value=None)\n'
        'gauge.count_empty_numbers()'),
    "nums.remove_empty_numbers": Step(
        "Remove the empty numbers",
        "remove_empty_numbers() takes the empty numbers out of the list.",
        "removing the missing values (NaN) of an array.",
        "gauge.remove_empty_numbers()\ngauge.count()"),

    # ---------------------------------------------------------------- 6.6 Sorting, bins and two lists together
    "nums.sort": Step(
        "Sort the numbers",
        "sort(biggest_first=True) puts the rain in order, the wettest month first.",
        "sorting an array.",
        'rain = table.get_column("rain")\nrain.sort(biggest_first=True)\nrain.show_first_numbers(5)'),
    "nums.reverse": Step(
        "Turn the order round",
        "reverse() turns the order round, so now the driest month comes first.",
        "reversing an array.",
        "rain.reverse()\nrain.show_first_numbers(5)"),
    "nums.turn_into_ranks": Step(
        "Turn numbers into places",
        "turn_into_ranks() gives each number its place, where 1 is the biggest. Numbers that tie share the best "
        "place.",
        "ranking the items of an array (NumPy has no ranking word with ties, so simplydata uses pandas rank here).",
        'places = table.get_column("temperature")\nplaces.turn_into_ranks()\nplaces.show_first_numbers(5)'),
    "nums.count_in_bins": Step(
        "Count the numbers in bins",
        "count_in_bins() counts how many temperatures fall between each pair of edges: below 0, 0 to 10, 10 to 20 "
        "and 20 to 30.",
        "counting the items of an array in bins (histogram).",
        'temperatures = table.get_column("temperature")\ncounts = temperatures.count_in_bins(edges=[-20, 0, 10, 20, 30])\ncounts.show()'),
    "nums.find_bin_of_each": Step(
        "Find the bin of each number",
        "find_bin_of_each() gives each temperature the number of its bin, where bin 1 is the first.",
        "finding the bin of each item (digitize).",
        "bins = temperatures.find_bin_of_each(edges=[-20, 0, 10, 20, 30])\nbins.show_first_numbers(5)"),
    "nums.find_positions_where": Step(
        "Find the positions of numbers that pass a test",
        "find_positions_where() gives the positions, from 0, of the months warmer than 20 degrees.",
        "finding the indexes of items that pass a test (flatnonzero).",
        "warm_months = temperatures.find_positions_where(is_above=20)\nwarm_months.show()"),
    "nums.keep_numbers_also_in": Step(
        "Keep the numbers both lists have",
        "Two short lists: a has 1, 2, 3 and 4, b has 3, 4 and 5. keep_numbers_also_in() keeps the numbers that are "
        "in both.",
        "intersecting two arrays as sets (intersect1d).",
        "a = sdata.number_list(1, 2, 3, 4)\nb = sdata.number_list(3, 4, 5)\nboth = a.make_copy()\n"
        "both.keep_numbers_also_in(b)\nboth.show()"),
    "nums.remove_numbers_also_in": Step(
        "Remove the numbers the other list has",
        "remove_numbers_also_in() keeps the numbers of a that b does not have.",
        "taking the set difference of two arrays (setdiff1d).",
        "only_a = a.make_copy()\nonly_a.remove_numbers_also_in(b)\nonly_a.show()"),
    "nums.keep_numbers_in_only_one": Step(
        "Keep the numbers only one list has",
        "keep_numbers_in_only_one() keeps the numbers that are in one list but not in both.",
        "taking the symmetric difference of two arrays (setxor1d).",
        "one_side = a.make_copy()\none_side.keep_numbers_in_only_one(b)\none_side.show()"),
    "nums.join_numbers_with": Step(
        "Join the two lists",
        "join_numbers_with() gives every different number of both lists, each once.",
        "taking the union of two arrays (union1d).",
        "all_of_them = a.make_copy()\nall_of_them.join_numbers_with(b)\nall_of_them.show()"),

    # ---------------------------------------------------------------- 6.7 Yes or no for each number
    "nums.turn_into_yes_or_no": Step(
        "Say yes or no for each number",
        "turn_into_yes_or_no() gives a new list with yes (True) where the month is warmer than 20 degrees and no "
        "(False) where it is not.",
        "testing every item of an array (a boolean array).",
        'temperatures = table.get_column("temperature")\nwarm = temperatures.turn_into_yes_or_no(is_above=20)\n'
        'warm.show_first_numbers(8)'),
    "nums.keep_numbers_where": Step(
        "Keep the numbers where it says yes",
        "keep_numbers_where(warm) keeps the temperatures where warm says yes.",
        "choosing items with a boolean array (boolean indexing).",
        "hot = temperatures.make_copy()\nhot.keep_numbers_where(warm)\nhot.show()"),
    "nums.remove_numbers_where": Step(
        "Remove the numbers where it says yes",
        "remove_numbers_where(warm) does the opposite and keeps the other months.",
        "removing items with a boolean array.",
        "rest = temperatures.make_copy()\nrest.remove_numbers_where(warm)\nrest.count()"),
    "nums.replace_numbers_where": Step(
        "Replace the numbers where it says yes",
        "replace_numbers_where() puts 20 in place of every temperature above 20, so no month is warmer than 20.",
        "replacing items with a boolean array (where).",
        "capped = temperatures.make_copy()\ncapped.replace_numbers_where(warm, with_value=20)\ncapped.find_biggest()"),
    "nums.count_numbers_that": Step(
        "Count the numbers that pass a test",
        "count_numbers_that() counts the months warmer than 20 degrees.",
        "counting the items that pass a test (count_nonzero).",
        "temperatures.count_numbers_that(is_above=20)"),
    "nums.check_if_any_number": Step(
        "Check if any number passes a test",
        "check_if_any_number() says whether at least one month is colder than -10 degrees, and gives back True or "
        "False.",
        "testing whether any item passes (any).",
        "temperatures.check_if_any_number(is_below=-10)"),
    "nums.check_if_all_numbers": Step(
        "Check if all numbers pass a test",
        "check_if_all_numbers() says whether every month is at least -20 degrees.",
        "testing whether all items pass (all).",
        "temperatures.check_if_all_numbers(is_at_least=-20)"),
    "nums.check_if_same_as": Step(
        "Check if two lists are the same",
        "check_if_same_as() compares two lists number by number. The capped list differs from the temperatures, so "
        "the answer is False.",
        "comparing two arrays (array_equal).",
        "temperatures.check_if_same_as(capped)"),

    # ---------------------------------------------------------------- 6.8 Summing up a list
    "nums.find_average": Step(
        "Find the average",
        "This takes the number of fruits sold in each row and finds their average.",
        "taking the mean of an array.",
        'sold = table.get_column("count")\nsold.find_average()'),
    "nums.find_median": Step(
        "Find the median",
        "The median is the middle number once the numbers are sorted.",
        "taking the median of an array.",
        "sold.find_median()"),
    "nums.find_total": Step(
        "Find the total",
        "find_total() adds up all the numbers: every fruit sold in the week.",
        "taking the sum of an array.",
        "sold.find_total()"),
    "nums.find_smallest": Step(
        "Find the smallest number",
        "The smallest number of fruits sold in one row.",
        "taking the minimum of an array.",
        "sold.find_smallest()"),
    "nums.find_biggest": Step(
        "Find the biggest number",
        "And the biggest.",
        "taking the maximum of an array.",
        "sold.find_biggest()"),
    "nums.find_standard_deviation": Step(
        "Find the standard deviation",
        "The standard deviation says how far the numbers are from their average, as a rule.",
        "taking the standard deviation of an array.",
        "sold.find_standard_deviation()"),
    "nums.find_percentile": Step(
        "Find a percentile",
        "find_percentile(90) gives the number that 90 % of the numbers are below.",
        "taking a percentile of an array.",
        "sold.find_percentile(90)"),
    "nums.count_different_values": Step(
        "Count the different numbers",
        "count_different_values() counts each different number once.",
        "counting the unique items of an array.",
        "sold.count_different_values()"),
    "nums.find_most_common": Step(
        "Find the most common number",
        "find_most_common() gives the number that comes most often, the mode.",
        "finding the most common item (the mode).",
        "sold.find_most_common()"),
    "nums.find_summary": Step(
        "Find several measures at once",
        "find_summary() gives the usual measures together, as a table of one row.",
        "summing up an array with several measures.",
        "sold.find_summary()"),
    "table.find_median_of": Step(
        "Find the median of a column for each group",
        "The table words do the same on a column. This finds the median sold by each shop, in a copy of the table, "
        "because the answer takes the place of the rows.",
        "taking the median of each group.",
        'shops = table.make_copy()\nshops.find_median_of("count", for_each_group_in="shop")'),
    "table.find_percentile_of": Step(
        "Find a percentile of a column",
        "find_percentile_of() gives a percentile of a column of the table.",
        "taking a percentile of a column.",
        'table.find_percentile_of("count", 90)'),

    # ---------------------------------------------------------------- 6.9 Random picks, going back, and handing over
    "nums.make_random_picks": Step(
        "Pick numbers at random",
        "make_random_picks() picks 5 temperatures at random, putting each one back, so one can come up twice. This "
        "is how a bootstrap sample is made.",
        "picking random items from an array (random choice).",
        'temperatures = table.get_column("temperature")\npicks = temperatures.make_random_picks(how_many=5, with_seed=1)\n'
        'picks.show()'),
    "nums.undo": Step(
        "Take a step back",
        "This adds 100 to every temperature, and undo() takes that step back.",
        "going back to the array before the last change.",
        "temperatures.add(100)\ntemperatures.undo()\ntemperatures.show_first_numbers(3)"),
    "nums.redo": Step(
        "Put the step back",
        "redo() puts back the step that undo() took back.",
        "doing the last change again.",
        "temperatures.redo()\ntemperatures.show_first_numbers(3)"),
    "nums.show_steps": Step(
        "List the steps",
        "show_steps() lists every change made to the numbers, in order.",
        "listing the changes made to an array.",
        "temperatures.show_steps()"),
    "nums.start_again": Step(
        "Start again",
        "start_again() goes back to the numbers as they were at the start.",
        "going back to the first array.",
        "temperatures.start_again()\ntemperatures.show_first_numbers(3)"),
    "nums.make_copy": Step(
        "Make a copy",
        "make_copy() gives a second list that is free of the first: doubling the temperatures leaves the copy as it "
        "was.",
        "copying an array.",
        "backup = temperatures.make_copy()\ntemperatures.times(2)\nbackup.show_first_numbers(3)"),
    "nums.as_numpy": Step(
        "Hand the numbers to NumPy",
        "as_numpy() gives the numbers as a plain NumPy array, for another Python tool. Nothing in this book needs it.",
        "giving back the ndarray itself.",
        "array = backup.as_numpy()"),

    # ---------------------------------------------------------------- 6.10 Making a grid of numbers and looking at it
    "sdata.number_grid": Step(
        "Make a grid of numbers",
        "A grid has rows and columns. sdata.number_grid() makes one from lists of rows: here 2 rows of 3 numbers.",
        "making a 2-D array.",
        "sdata.number_grid([[1, 2, 3], [4, 5, 6]])"),
    "nums.make_number_grid": Step(
        "Turn a list into a grid",
        "The heights of the island come as one list of 225 numbers. make_number_grid(columns=15) cuts it into rows "
        "of 15, so each row is one line of the island from south to north.",
        "reshaping a 1-D array into a 2-D array.",
        'heights = table.get_column("height")\ngrid = heights.make_number_grid(columns=15)'),
    "grid.count_rows": Step(
        "Count the rows",
        "count_rows() says how many rows the grid has.",
        "reading the number of rows of a 2-D array.",
        "grid.count_rows()"),
    "grid.count_columns": Step(
        "Count the columns",
        "count_columns() says how many columns.",
        "reading the number of columns of a 2-D array.",
        "grid.count_columns()"),
    "grid.find_shape": Step(
        "Find the shape",
        "find_shape() gives both at once: (rows, columns).",
        "reading the shape of a 2-D array.",
        "grid.find_shape()"),
    "grid.show_first_rows": Step(
        "Show the first rows",
        "show_first_rows(3) shows the first 3 rows: the west coast, mostly sea.",
        "looking at the first rows of a 2-D array.",
        "grid.show_first_rows(3)"),
    "grid.show_last_rows": Step(
        "Show the last rows",
        "show_last_rows(3) shows the last 3 rows: the east coast.",
        "looking at the last rows of a 2-D array.",
        "grid.show_last_rows(3)"),
    "grid.get_number_at": Step(
        "Get the number at a row and column",
        "get_number_at() gives one number. Rows and columns count from 0, so row 7, column 7 is the middle of the "
        "island.",
        "taking one item of a 2-D array by its indexes.",
        "grid.get_number_at(row=7, column=7)"),
    "grid.get_row": Step(
        "Get one row",
        "get_row(7) gives the middle row as a list of numbers.",
        "taking one row of a 2-D array.",
        "grid.get_row(7)"),
    "grid.get_column": Step(
        "Get one column",
        "get_column(7) gives the middle column.",
        "taking one column of a 2-D array.",
        "grid.get_column(7)"),
    "grid.get_all_numbers": Step(
        "Get all the numbers as one list",
        "get_all_numbers() gives every number of the grid as one list, row by row.",
        "flattening a 2-D array.",
        "everything = grid.get_all_numbers()\neverything.count()"),

    # ---------------------------------------------------------------- 6.11 Changing a grid
    "grid.keep_rows_by_position": Step(
        "Keep some rows",
        "This makes the grid of heights again and works on a copy. keep_rows_by_position(5, to=9) keeps the rows 5 "
        "to 9, both included.",
        "choosing rows of a 2-D array (slicing).",
        'grid = table.get_column("height").make_number_grid(columns=15)\nmiddle = grid.make_copy()\n'
        'middle.keep_rows_by_position(5, to=9)'),
    "grid.keep_columns_by_position": Step(
        "Keep some columns",
        "keep_columns_by_position(5, to=9) keeps the columns 5 to 9 as well: the middle of the island, 5 x 5.",
        "choosing columns of a 2-D array (slicing).",
        "middle.keep_columns_by_position(5, to=9)\nmiddle.show_first_rows()"),
    "grid.remove_rows_by_position": Step(
        "Remove a row",
        "remove_rows_by_position(0) removes the first row.",
        "deleting rows of a 2-D array.",
        "middle.remove_rows_by_position(0)\nmiddle.find_shape()"),
    "grid.remove_columns_by_position": Step(
        "Remove a column",
        "remove_columns_by_position(0) removes the first column.",
        "deleting columns of a 2-D array.",
        "middle.remove_columns_by_position(0)\nmiddle.find_shape()"),
    "grid.keep_rows_where": Step(
        "Keep the rows that pass a test",
        "keep_rows_where() looks at one column, here column 7, and keeps the rows where it is higher than 50.",
        "choosing rows by a test on one column (boolean indexing).",
        "high = grid.make_copy()\nhigh.keep_rows_where(column=7, is_above=50)\nhigh.find_shape()"),
    "grid.remove_rows_where": Step(
        "Remove the rows that pass a test",
        "remove_rows_where() removes the rows where column 7 is below 20, near the coast.",
        "removing rows by a test on one column.",
        "dry = grid.make_copy()\ndry.remove_rows_where(column=7, is_below=20)\ndry.find_shape()"),
    "grid.replace_each_number_that": Step(
        "Replace numbers that pass a test",
        "replace_each_number_that() puts 0 in place of every height below 0, so the sea is flat at 0.",
        "replacing the items of a 2-D array that pass a test.",
        "land = grid.make_copy()\nland.replace_each_number_that(is_below=0, with_value=0)\nland.show_first_rows(2)"),
    "grid.find_positions_where": Step(
        "Find the positions of the highest places",
        "On a grid, find_positions_where() gives a table with the row and the column of each number that passes: "
        "here the places higher than 125 metres.",
        "finding the indexes of items that pass a test (argwhere).",
        "grid.find_positions_where(is_above=125)"),
    "grid.swap_rows_and_columns": Step(
        "Swap rows and columns",
        "swap_rows_and_columns() turns each row into a column, the transpose in maths. A grid of 4 rows and 3 "
        "columns becomes 3 rows and 4 columns.",
        "transposing a 2-D array.",
        "middle.swap_rows_and_columns()\nmiddle.find_shape()"),
    "grid.add_border": Step(
        "Add a border",
        "add_border() puts a border of numbers round the grid, here one row and one column of 0 on each side.",
        "padding a 2-D array.",
        "middle.add_border(width=1, with_value=0)\nmiddle.find_shape()"),
    "grid.get_part": Step(
        "Get the diagonal",
        "get_part(\"diagonal\") gives the numbers from the top left corner down to the bottom right: a walk across "
        "the island from corner to corner.",
        "taking the diagonal of a 2-D array.",
        'walk = grid.get_part("diagonal")\nwalk.show()'),
    "grid.replace_part": Step(
        "Replace the diagonal",
        "replace_part() puts new numbers in a part of the grid. Here the diagonal of the copy becomes 0.",
        "filling the diagonal of a 2-D array.",
        'road = grid.make_copy()\nroad.replace_part("diagonal", with_value=0)\nroad.get_part("diagonal").show()'),
    "sdata.make_coordinate_grids": Step(
        "Make grids of x and y",
        "sdata.make_coordinate_grids() gives two grids: the x and the y of every point. Here x is 0, 1 or 2 and y "
        "is 10 or 20, so each grid has 2 rows and 3 columns.",
        "making coordinate grids (meshgrid).",
        "x_grid, y_grid = sdata.make_coordinate_grids(x=[0, 1, 2], y=[10, 20])\ny_grid.show_first_rows()"),

    # ---------------------------------------------------------------- 6.12 Grid maths: matrices and pairs
    "grid.multiply_as_matrix_by": Step(
        "Multiply two grids as matrices",
        "This makes a small square grid. multiply_as_matrix_by() multiplies it by itself as matrices: each number of "
        "the answer is a row times a column, added up.",
        "multiplying matrices (matmul).",
        "square = sdata.number_grid([[2, 1], [1, 2]])\nanswer = square.multiply_as_matrix_by(square)\nanswer.show_first_rows()"),
    "grid.find_determinant": Step(
        "Find the determinant",
        "The determinant is one number of a square grid. When it is 0, the grid has no inverse.",
        "taking the determinant of a matrix.",
        "square.find_determinant()"),
    "grid.find_rank": Step(
        "Find the rank",
        "The rank says how many rows are not made from the other rows.",
        "taking the rank of a matrix.",
        "square.find_rank()"),
    "grid.find_size": Step(
        "Find the size of a grid",
        "find_size() gives the size of the whole grid as one number: the square root of the sum of all the squares.",
        "taking the norm of a matrix.",
        "square.find_size()"),
    "grid.find_condition_number": Step(
        "Find the condition number",
        "The condition number says how much the grid can blow up small errors. Near 1 is safe.",
        "taking the condition number of a matrix.",
        "square.find_condition_number()"),
    "grid.find_summary": Step(
        "Sum up each row with your own measure",
        "find_summary() runs a small function you write on each row. This one gives the last height of the row "
        "minus the first, so you see how much higher the north end of each line is than its south end.",
        "applying a function along each row (apply_along_axis).",
        'island = table.get_column("height").make_number_grid(columns=15)\n'
        'def rise(numbers):\n    return numbers[-1] - numbers[0]\n'
        'island.find_summary(by_running=rise, in_each="row").show()'),
    "grid.do_row_step": Step(
        "Swap two rows",
        "do_row_step(\"swap\") makes two rows change places, as in solving equations by hand.",
        "doing a row operation.",
        'square.do_row_step("swap", rows=[0, 1])\nsquare.show_first_rows()'),
    "grid.do_column_step": Step(
        "Multiply a column",
        "do_column_step(\"multiply\") multiplies every number of column 1 by 2.",
        "doing a column operation.",
        'square.do_column_step("multiply", column=1, by=2)\nsquare.show_first_rows()'),
    "grid.add_rows": Step(
        "Add a row",
        "add_rows() puts a new row at the end of the grid.",
        "adding rows to a 2-D array (insert, vstack).",
        "square.add_rows([[5, 5]])\nsquare.show_first_rows()"),
    "grid.add_columns": Step(
        "Add a column",
        "add_columns() puts a new column at the right. It needs one number for each of the 3 rows.",
        "adding columns to a 2-D array (insert, hstack).",
        "square.add_columns([[9, 9, 9]])\nsquare.show_first_rows()"),
    "grid.get_numbers_at_pairs": Step(
        "Get numbers at pairs of rows and columns",
        "get_numbers_at_pairs() gives the heights at three places of the island: row 0 with column 0, row 7 with "
        "column 7, and row 14 with column 14.",
        "taking items at pairs of indexes (fancy indexing).",
        "island.get_numbers_at_pairs(rows=[0, 7, 14], columns=[0, 7, 14]).show()"),
    "grid.get_numbers_from_each_row_at": Step(
        "Get one number from each row",
        "get_numbers_from_each_row_at() takes one number from each row, at its own column. Here every row gives "
        "its number at column 7.",
        "taking items along an axis (take_along_axis).",
        "island.get_numbers_from_each_row_at(columns=[7] * 15).show()"),

    # ---------------------------------------------------------------- 6.13 Blocks of numbers: making, choosing, saving
    "sdata.number_block": Step(
        "Make a block of numbers from the table",
        "A block can have any number of directions, each with a name. sdata.number_block() places each height of the "
        "table by its east and its north, so the block has two named directions.",
        "making an n-D array from a table.",
        'block = sdata.number_block(table, directions_named=["east", "north"], values="height")'),
    "block.find_shape": Step(
        "Find the shape",
        "find_shape() gives the size of each direction, in words and as NumPy's shape.",
        "reading the shape of an n-D array.",
        "block.find_shape()"),
    "block.count_directions": Step(
        "Count the directions",
        "count_directions() says how many directions the block has.",
        "reading the number of dimensions (ndim).",
        "block.count_directions()"),
    "block.get_number_at": Step(
        "Get the number at a place",
        "get_number_at() takes a position for each direction, by its name. Positions count from 0.",
        "taking one item of an n-D array by its indexes.",
        "block.get_number_at(east=7, north=7)"),
    "block.keep_by_position_in": Step(
        "Keep some positions of one direction",
        "keep_by_position_in() keeps the east positions 0 to 4, in a copy of the block.",
        "choosing positions along an axis (take).",
        'west = block.make_copy()\nwest.keep_by_position_in("east", 0, to=4)\nwest.find_shape()'),
    "block.remove_by_position_in": Step(
        "Remove some positions of one direction",
        "remove_by_position_in() removes the first north position.",
        "deleting positions along an axis.",
        'west.remove_by_position_in("north", 0)\nwest.find_shape()'),
    "block.change_shape_to": Step(
        "Give the block a new shape",
        "change_shape_to() puts the same 225 numbers in a new shape, row by row: 3 pages of 5 rows and 15 columns.",
        "reshaping an n-D array.",
        "pages = block.make_copy()\npages.change_shape_to(3, 5, 15)\npages.find_shape()"),
    "block.add_direction": Step(
        "Add a direction",
        "add_direction() adds a direction of size 1 with a name. Some tools need it, for example for one picture of "
        "a set.",
        "adding an axis of size one (expand_dims).",
        'one = block.make_copy()\none.add_direction("picture")\none.find_shape()'),
    "block.remove_directions_of_size_one": Step(
        "Remove the directions of size 1",
        "remove_directions_of_size_one() takes such directions away again.",
        "removing axes of size one (squeeze).",
        "one.remove_directions_of_size_one()\none.find_shape()"),
    "block.save": Step(
        "Save the block",
        "save() writes the block to a file. A name that ends in .nc makes a netCDF file, which keeps the names of "
        "the directions.",
        "saving an n-D array to a file.",
        'block.save("island.nc")'),

    # ---------------------------------------------------------------- 6.14 Blocks: turning, moving and joining
    "block.swap_directions": Step(
        "Swap two directions",
        "This makes the block of heights by east and north again. swap_directions() makes east and north change "
        "places.",
        "swapping two axes (swapaxes).",
        'block = sdata.number_block(table, directions_named=["east", "north"], values="height")\nswapped = block.make_copy()\nswapped.swap_directions("east", "north")\nswapped.find_shape()'),
    "block.move_direction": Step(
        "Move a direction",
        "move_direction() moves north to the first place.",
        "moving an axis (moveaxis).",
        'moved = block.make_copy()\nmoved.move_direction("north", to_position=0)\nmoved.find_direction_names()'),
    "block.rotate": Step(
        "Turn the block a quarter turn",
        "rotate() turns the block a quarter turn anticlockwise, as you would turn a picture.",
        "rotating an n-D array (rot90).",
        "turned = block.make_copy()\nturned.rotate(by_quarter_turns=1)\nturned.find_direction_names()"),
    "block.reverse": Step(
        "Turn one direction round",
        "reverse(over=\"north\") turns the order of north round, so the island is drawn upside down.",
        "flipping along an axis (flip).",
        'flipped = block.make_copy()\nflipped.reverse(over="north")\nflipped.get_number_at(east=7, north=0)'),
    "block.move_round_by": Step(
        "Move the numbers round",
        "move_round_by() moves every number 3 places along east; the ones that fall off the end come round to the "
        "start.",
        "rolling along an axis (roll).",
        'rolled = block.make_copy()\nrolled.move_round_by(3, over="east")\nrolled.get_number_at(east=3, north=7)'),
    "block.insert_numbers": Step(
        "Put in new numbers",
        "insert_numbers() puts a line of 0 before the first east position.",
        "inserting values along an axis (insert).",
        'wider = block.make_copy()\nwider.insert_numbers(0, at_position=0, over="east")\nwider.find_shape()'),
    "block.repeat_each_number": Step(
        "Repeat each number",
        "repeat_each_number(2) repeats each number along north, so 1, 2 becomes 1, 1, 2, 2.",
        "repeating each item along an axis (repeat).",
        'twice = block.make_copy()\ntwice.repeat_each_number(2, over="north")\ntwice.find_shape()'),
    "block.repeat_whole_block": Step(
        "Repeat the whole block",
        "repeat_whole_block(2) repeats the whole block along east, so 1, 2 becomes 1, 2, 1, 2.",
        "tiling an n-D array (tile).",
        'tiled = block.make_copy()\ntiled.repeat_whole_block(2, over="east")\ntiled.find_shape()'),
    "block.add_numbers_from": Step(
        "Add another block at the end",
        "add_numbers_from() puts the numbers of another block after the end of one direction. The other directions "
        "must have the same sizes.",
        "joining n-D arrays along an axis (concatenate).",
        'joined = block.make_copy()\njoined.add_numbers_from(block, over="east")\njoined.find_shape()'),
    "block.split_into_pieces": Step(
        "Split the block into pieces",
        "split_into_pieces() cuts the block into 3 pieces along east and gives back a list of new blocks. "
        "pieces[0] is the first piece.",
        "splitting an n-D array (array_split).",
        'pieces = block.split_into_pieces(3, over="east")\npieces[0].find_shape()'),
    "block.split_into_one_block_per": Step(
        "Make one block for each position",
        "split_into_one_block_per(\"east\") gives a block for each east position: 15 lines from south to north.",
        "unstacking an n-D array (unstack).",
        'lines = block.split_into_one_block_per("east")\nlines[0].find_shape()'),
    "sdata.stack_up": Step(
        "Stack blocks up",
        "sdata.stack_up() puts blocks of the same shape on top of each other, along a new first direction.",
        "stacking n-D arrays along a new axis (stack).",
        'stacked = sdata.stack_up([block, flipped], as_new_direction="version")\nstacked.find_shape()'),

    # ---------------------------------------------------------------- 6.15 Stretching blocks to fit each other
    "block.show_how_it_lines_up_with": Step(
        "See how two blocks line up",
        "This makes the block of heights again, and a small block of 15 numbers along north. "
        "show_how_it_lines_up_with() shows how they line up before they are combined: the small block is used again "
        "for every east.",
        "checking how arrays broadcast.",
        'block = sdata.number_block(table, directions_named=["east", "north"], values="height")\nweights = sdata.number_block(sdata.number_list(1, to=15), directions_named=["north"])\n'
        'block.show_how_it_lines_up_with(weights)'),
    "block.stretch_to": Step(
        "Stretch a block",
        "stretch_to() stretches the small block to the shape of the island by using its numbers again.",
        "broadcasting an array to a shape (broadcast_to).",
        "stretched = weights.make_copy()\nstretched.stretch_to(block)\nstretched.find_shape()"),
    "sdata.stretch_to_same_shape": Step(
        "Stretch two blocks to one shape",
        "sdata.stretch_to_same_shape() stretches both blocks, as a sum would, and gives back two new blocks.",
        "broadcasting arrays against each other (broadcast_arrays).",
        "big, small = sdata.stretch_to_same_shape(block, weights)\nsmall.find_shape()"),
    "sdata.hide_stretching_notes": Step(
        "Hide the notes about stretching",
        "When blocks are combined, a note says which numbers were used again. sdata.hide_stretching_notes() stops "
        "those notes.",
        "switching off the broadcasting notes.",
        "sdata.hide_stretching_notes()"),
    "sdata.show_stretching_notes": Step(
        "Show the notes again",
        "sdata.show_stretching_notes() brings them back. They are on unless you hide them.",
        "switching on the broadcasting notes.",
        "sdata.show_stretching_notes()"),
    "block.find_summary": Step(
        "Sum up each line with your own measure",
        "find_summary() runs a function you write along a direction. This one gives the last height along north "
        "minus the first, one number for each east.",
        "applying a function along an axis.",
        'def rise(numbers):\n    return numbers[-1] - numbers[0]\nblock.find_summary(by_running=rise, over="north").show()'),
    "block.find_dot_product_with": Step(
        "Multiply and add up by direction name",
        "find_dot_product_with() multiplies the two blocks where north matches and adds up over north. It gives one "
        "number for each east.",
        "multiplying and summing over named axes (einsum).",
        'block.find_dot_product_with(weights, over=["north"])'),

    # ---------------------------------------------------------------- 6.16 Curves, spectra and joined systems
    "fit_curve": Step(
        "Fit a curve through dots",
        "This draws the temperature of each month and fits the curve with one bend that comes closest to the dots. "
        "show_equation=True writes its equation on the chart.",
        "fitting a polynomial (polyfit).",
        'chart = sdata.chart(table)\nchart.draw_dots(x="month_number", y="temperature")\n'
        'chart.fit_curve(of_degree=2, show_equation=True)\nchart.save("curve.png")'),
    "table.find_spectrum_of": Step(
        "Find the cycles in a column",
        "find_spectrum_of() finds which cycles a column holds over time, for each city. The strongest one repeats "
        "every 12 months: the year.",
        "finding the frequencies of a series (Fourier transform).",
        'table.find_spectrum_of("temperature", sorted_by="month_number", for_each_group_in="city")'),
    "system.find_steady_gain": Step(
        "Find where a system settles",
        "A system turns an input into an output, as a heater turns power into warmth. find_steady_gain() says where "
        "the output settles when the input stays at 1.",
        "finding the steady (DC) gain of a system.",
        'heater = sdata.system("1 / (s + 1)")\nheater.find_steady_gain()'),
    "system.feed_into": Step(
        "Put one system after another",
        "feed_into() puts a second system after the first, so the output of one is the input of the next.",
        "joining systems in series.",
        'room = sdata.system("2 / (s + 3)")\nheater.feed_into(room)'),
    "system.add": Step(
        "Put two systems side by side",
        "add() gives both systems the same input and adds their outputs.",
        "joining systems in parallel.",
        "heater.add(room)"),
    "system.add_feedback": Step(
        "Close the loop",
        "add_feedback() feeds the output back and takes it from the input, as a thermostat does. The loop settles at "
        "0.5 instead of 1.",
        "closing a feedback loop.",
        "heater.add_feedback()"),

    # ---------------------------------------------------------------- 7.1 Blocks with named directions
    "block.find_direction_names": Step(
        "Find the names of the directions",
        "This makes a block of the heights, placed by east and north. find_direction_names() gives the names of its "
        "directions.",
        "reading the dimension names (dims).",
        'block = sdata.number_block(table, directions_named=["east", "north"], values="height")\n'
        'block.find_direction_names()'),
    "block.add_labels_to": Step(
        "Give a direction labels",
        "Each position of a direction can have a label, such as a date or a distance. Here east gets the distance "
        "in metres: 0, 100, 200 and so on.",
        "assigning coordinates (assign_coords).",
        'block.add_labels_to("east", sdata.number_list(0, to=1400, step=100))'),
    "block.get_labels_of": Step(
        "Get the labels of a direction",
        "get_labels_of() gives the labels of one direction back.",
        "reading coordinates.",
        'block.get_labels_of("east").show()'),
    "block.keep_where": Step(
        "Keep a part by its labels",
        "keep_where() chooses by label instead of position: here the part from 200 to 500 metres east.",
        "choosing by coordinate values (sel).",
        'part = block.make_copy()\npart.keep_where("east", is_between=[200, 500])\npart.find_shape()'),
    "block.remove_where": Step(
        "Remove a part by its labels",
        "remove_where() removes the north labels 0 and 1.",
        "dropping by coordinate values (drop_sel).",
        'part.remove_where("north", is_one_of=[0, 1])\npart.find_shape()'),
    "block.get_numbers_nearest_to": Step(
        "Get the number nearest to a place",
        "get_numbers_nearest_to() finds the labels nearest to the ones you give, as for the grid cell nearest a "
        "station: here 730 metres east and north 6.8.",
        "choosing the nearest coordinate (sel with method nearest).",
        "block.get_numbers_nearest_to(east=730, north=6.8)"),
    "block.find_average": Step(
        "Find the average along a direction",
        "find_average(over=\"north\") averages over north, so one number is left for each east.",
        "taking the mean over a named dimension.",
        'block.find_average(over="north").show()'),
    "block.turn_into_change_from_average": Step(
        "Take away the usual value of each month",
        "This reads the visitors of two museums each month and makes a block by museum and date. "
        "turn_into_change_from_average(in_each=\"month\") takes the average of all Januaries from each January, and "
        "so on, so the numbers say how far each month was from usual.",
        "computing anomalies (groupby month minus the monthly mean).",
        'visitors = sdata.get_example("visitors")\nvisitors.rename_column("month", "date")\n'
        'monthly = sdata.number_block(visitors, directions_named=["museum", "date"], values="visitors")\n'
        'monthly.turn_into_change_from_average(in_each="month")\nmonthly.get_number_at(museum=0, date=0)'),
    "sdata.show_whats_inside": Step(
        "See what a file holds",
        "This saves the island block as a netCDF file. sdata.show_whats_inside() shows what the file holds without "
        "reading its numbers: its directions, sizes and labels.",
        "reading the header of a netCDF file (open_dataset).",
        'block.save("island.nc")\nsdata.show_whats_inside("island.nc")'),
}


# ------------------------------------------------------------------------------------------------ the programs
PROGRAMS = {
    "pandas/01_reading_and_looking": ProgramText(
        "It reads a table and looks at it: the first and last rows, the whole table, the names of the columns, a "
        "description of every column, the number of rows and columns, and the memory it takes.",
        None,
        "You can get a practice table, read a table from your own file, look at its first rows, its last rows or "
        "the whole table, see its column names, describe every column, count its rows and columns, and see how "
        "much memory it takes."),
    "pandas/02_taking_out_and_checking": ProgramText(
        "It takes one column, one row and one cell (by its place or by a condition) out of a table, and checks a "
        "table: whether every value or any "
        "value meets a condition, whether the rows are in order, and whether two tables are the same.",
        _read("marks", "the marks of 18 students in three subjects."),
        "You can take one column, one row or one cell out of a table, a cell also by a condition. A column of "
        "numbers is ready for number "
        "words. You can check a condition on every value or on any value, check the order of the rows, and "
        "compare two tables. A word prints a sentence for you and gives back a value for your program.",
        extra=(Step(
            "Use the value a word gives back",
            "count_rows() prints a sentence for you to read, and it also gives back the number 54, which is kept "
            "here in n. Your program can work with n, for example double it. Nothing is taken out of the "
            "sentence: the number comes back on its own.",
            "finding the number of rows (the number is given back to your program as well as printed).",
            "n = table.count_rows()\nn * 2",
            box="The sentence is for you, the value is for your program."),)),
    "pandas/03_choosing_and_naming_columns": ProgramText(
        "It keeps and removes columns by their names and by their places, renames columns, makes messy names "
        "plain, and moves columns.",
        _read("fjord_stations", "eight places where samples were taken in a fjord. Its column names have spaces, "
              "capitals and signs, as real files often do."),
        "You can keep or remove columns by name or by place, rename one or several columns, make every column "
        "name plain, and move columns. undo() takes back a step you do not want to keep."),
    "pandas/04_choosing_rows": ProgramText(
        "It keeps and removes rows: by a condition, the first or last rows, rows by their places, rows at random, "
        "and the rows with the biggest or smallest values.",
        _read("marks", "the marks of 18 students in three subjects."),
        "You can keep or remove the rows that match a condition, keep the first or last rows, choose rows by their "
        "places, turn the table upside down, pick rows at random, and keep or remove the rows with the biggest or "
        "smallest values, also in each group.",
        "keep_rows_where() has many conditions, such as is_between=, is_one_of=, contains= and starts_with=. "
        "keep_last_rows() takes for_each_group_in= as keep_first_rows() does."),
    "pandas/05_repeated_unusual_rows_and_groups": ProgramText(
        "It finds and removes repeated rows, repeats rows by a count, finds and removes unusual values, and keeps "
        "or removes whole groups.",
        _read("school", "180 pupils in 12 schools, with their homework, sleep, marks and days away from school."),
        "You can remove and show repeated rows, repeat each row by a count, show and remove outliers (also group "
        "by group), and keep or remove whole groups by a summary of the group."),
    "pandas/06_empty_cells": ProgramText(
        "It finds the empty cells of a table, draws a map of them, removes rows and columns with empty cells, "
        "and fills empty cells in different ways.",
        _read("shop", "the sales and the customers of two shops on each day for 90 days. Some cells are empty."),
        "You can count the empty cells, show and draw them, remove rows and columns that are empty, fill empty "
        "cells with a summary, with the value before, or from another table, and mark where they were.",
        "fill_empty_cells_in() also takes with_value= (a value of your own) and with_the=\"average\", "
        "\"value below\" and more."),
    "pandas/07_changing_kinds_of_values": ProgramText(
        "It changes the kind of values in a column: text into numbers, numbers into text, text into dates, "
        "numbers into lengths of time, text into categories, and values into yes or no. Then it replaces values, "
        "rounds numbers and changes a column with a formula.",
        _read("marks", "the marks of 18 students in three subjects."),
        "You can turn text into numbers, dates or categories in your order, turn numbers into text or lengths of "
        "time, turn values into yes or no, replace values, round numbers, and change a column with a formula.",
        "turn_into_text() takes written_like= to write dates the way you want, and round_numbers_in() takes "
        "significant_figures=."),
    "pandas/08_tidying_text": ProgramText(
        "It tidies text: extra spaces, small and capital letters, text backwards, and letters with accents.",
        _read("fruit", "how many of each fruit two shops sold on five days, and the price."),
        "You can remove extra spaces, write text in small letters, capitals, title case or sentence case, swap "
        "the case, write text backwards, and write accented letters in one standard way."),
    "pandas/09_sorting_ranks_new_columns": ProgramText(
        "It sorts the rows, and adds new columns made from other columns: places, groups, z-scores, a summary "
        "across each row and row numbers. At the end it puts groups in your order on a chart.",
        _read("marks", "the marks of 18 students in three subjects."),
        "You can sort rows, add places (ranks), groups, z-scores, a summary across each row and row numbers, and "
        "put the groups on a chart in the order you want."),
    "pandas/10_working_inside_text": ProgramText(
        "It works inside the text of a column: it takes parts of the text, splits it into columns or rows, "
        "replaces pieces, adds zeros or other characters, repeats text and breaks long text into lines.",
        Step("Read the practice table",
             "This reads the practice table fjord_samples: 60 water samples from a fjord, with the station, the "
             "time, the depth and the people on the boat. It keeps four columns, so the table fits on the page.",
             "reading a table from a file (here, a file that comes with simplydata).",
             'table = sdata.get_example("fjord_samples")\ntable.keep_columns("sample_id", "station", "crew", "notes")\n'
             "table.show_first_rows(3)"),
        "You can take a part of each text, split a column into columns or into rows, replace a piece of text, add "
        "zeros or other characters, repeat text, and break long text into lines.",
        "add_column_with_part_of_text() also takes first_characters=, last_characters=, after= and position_of=."),
    "pandas/11_dates_and_times": ProgramText(
        "It works with dates: a run of dates, missing dates, rounding dates, changing a part of a date, time "
        "zones, and the time between dates.",
        _read("river", "the water level and the nitrate of a river, measured every day for two years at two "
              "stations."),
        "You can make a run of dates, add missing dates, round dates, change one part of each date, change the "
        "time zone, and work out the time followed from date columns.",
        "add_missing_dates() takes with_the=\"nearest\" to fill the new rows, and round_dates_in() takes "
        "to_the=\"hour\" and up_to=."),
    "pandas/12_row_after_row": ProgramText(
        "It adds columns that look at the rows before: the value before, the change, a running total, a rolling "
        "average, a smoothed copy, and numbers for runs of the same value.",
        Step("Read the practice table",
             "This reads the practice table shop: the sales and the customers of two shops on each day for 90 "
             "days. It keeps the date, the shop and the sales. Some sales are empty, and the words of this program "
             "need a value on each day, so it fills each empty sale with the median of all the sales.",
             "reading a table from a file (here, a file that comes with simplydata).",
             'table = sdata.get_example("shop")\ntable.keep_columns("date", "shop", "sales")\n'
             'table.fill_empty_cells_in("sales", with_the="median")\n'
             "table.show_first_rows(3)"),
        "You can add the value of the row before, the change from it, a running total, a rolling average, a "
        "smoothed copy and run numbers, also for each group and in the order of a column.",
        "add_running_column() and add_rolling_column() take show= with \"average\", \"biggest\", \"standard "
        "deviation\", \"rank\" and more, and add_rolling_column() takes window=\"7 days\"."),
    "pandas/13_summing_up": ProgramText(
        "It sums up a table: counts, averages, totals, the smallest and biggest values, the spread, percents, and "
        "the different values of a column.",
        _read("marks", "the marks of 18 students in three subjects.", "Every step below only reads the table."),
        "You can count each value, find the average, total, smallest, biggest and standard deviation, the percent "
        "of rows that meet a condition, the number of different values, the values themselves and the most common "
        "one, for the whole table or for each group."),
    "pandas/14_joining_and_reshaping": ProgramText(
        "It joins a table with other tables, puts tables under or beside each other, and changes its shape: "
        "columns into rows, rows into columns, rows and "
        "columns swapped, missing combinations, and yes/no columns.",
        Step("Read the practice table",
             "This reads the practice table weather: the temperature, the rain and the wind in three made-up cities "
             "in each month. It keeps four columns, so the table fits on the page.",
             "reading a table from a file (here, a file that comes with simplydata).",
             'table = sdata.get_example("weather")\ntable.keep_columns("month", "city", "temperature", "rain")\n'
             "table.show_first_rows(3)"),
        "You can join another table, add its rows or its columns, keep or remove the rows found in it, turn "
        "columns into rows "
        "and rows into columns, swap rows and columns, add missing combinations, and make yes/no columns.",
        "join_with() takes keep=\"all rows from this table\", using= with two different column names, and "
        "match=\"nearest before\" for dates."),
    "pandas/15_groups_going_back_saving": ProgramText(
        "It works group by group, runs your own function, goes back and forward through the steps, makes a copy, "
        "saves the table to files, and hands it to plain Python.",
        _read("marks", "the marks of 18 students in three subjects."),
        "You can make one table for each group, run your own function on each group or on the whole table, undo "
        "a step and redo it, see every step, "
        "start again, make a copy, save a table to a CSV or Excel file, and turn it into a plain list. With a for "
        "loop you can do the same thing for every column, or go through the rows one by one.",
        extra=(Step(
            "Do the same thing for every column",
            "A for loop does the same thing again and again. Here it counts the rows of each group for every "
            "column of the two rows left, and keeps each table it gives back in counts, under the column's name.",
            "counting the rows of each group, once for each column (the loop itself is plain Python).",
            "counts = {}\nfor name in table.get_column_names():\n"
            "    counts[name] = table.count_rows(for_each_group_in=name)\n"
            'counts["subject"].show()'),
            Step(
            "Go through the rows one by one",
            "This takes the rows one at a time: i is the row number, and row is that row, kept in rows "
            "(rows[0] is the first row). simplydata counts rows from 0, as Python's range() does, so "
            "range(table.count_rows()) gives every row number, from 0 to the last row.",
            "choosing one row by its position, for each row in turn (the loop itself is plain Python).",
            "rows = {}\nfor i in range(table.count_rows()):\n    row = table.get_row(i)\n    rows[i] = row\n"
            "rows[0]"),
        )),
    "pandas/16_number_lists_to_tables": ProgramText(
        "It goes between lists of numbers and tables: it fills and counts a list, turns a list into a table, saves "
        "a list, and puts a fitted distribution in a table.",
        _read("weather", "the temperature, the rain and the wind in three made-up cities in each month."),
        "You can fill the gaps in a list of numbers, count each number, turn a list into a table, save a list, and "
        "put a fitted distribution in a table."),
    "simplydata/01_getting_help_seeing_packages": ProgramText(
        "It shows how to find your way in simplydata: every word, help on one word, the lessons, the packages that "
        "did the work, how much memory a word may use, and how to keep the words quiet for a while.",
        _read("marks", "the marks of 18 students in three subjects."),
        "You can list every word, get help on one word, open a lesson, see and cite the packages that did the work, "
        "let a word use more memory, and hide the answer sentences inside a block."),
    "simplydata/02_30_day_guide": ProgramText(
        "It follows the 30-day guide: it starts the guide, shows the next day, looks at any day and its answers, "
        "and moves on to the next day.",
        None,
        "You can start the 30-day guide, see the day to do next, look at any day, see the answers of a day, and go "
        "on to the next day without waiting.",
        "sdata.start_30_days(track=\"beginner\") starts with just enough Python, and "
        "sdata.show_today(follow_calendar=True) jumps to the day of the calendar."),
    "polars/01_same_table_fast_engine": ProgramText(
        "It reads a table on the fast engine, Polars, hands the table to other tools as Polars or pandas, and "
        "adds columns with the same words as on pandas.",
        Step("Read the table on the fast engine",
             "This saves the practice table shop as a CSV file, and reads it back with fast=True, so the table runs "
             "on Polars. A CSV file keeps dates as text, so turn_into_dates() makes them dates again. The words you "
             "use do not change.",
             "reading a table from a file into a Polars table.",
             'table = sdata.get_example("shop")\ntable.save("shop.csv")\ntable = sdata.table("shop.csv", fast=True)\n'
             'table.turn_into_dates("date")\n'
             "table.show_first_rows(3)"),
        "You can read a table on the fast engine with fast=True, hand it to other tools as a Polars or pandas "
        "table, and use the same words as always, such as add_column() and add_column_with_part_of_date()."),
    "duckdb/01_asking_table_questions_sql": ProgramText(
        "It asks questions in SQL, the language of databases: first of a table, then of a file.",
        _read("river", "the water level and the nitrate of a river, measured every day for two years at two "
              "stations."),
        "You can ask a table a question in SQL, where the table is called data, and ask a file a question without "
        "reading it first. A query may only read: it never writes a file or opens a web address."),
    "seaborn/01_first_charts_bars_lines": ProgramText(
        "It makes the first charts: it starts a chart from a table or from a list of numbers, and draws bars, "
        "lines and dots.",
        _read("marks", "the marks of 18 students in three subjects."),
        "You can start a chart from a table, from the table itself or from a list of numbers, draw bars, lines and "
        "dots, give each group its own colour, and save the picture."),
    "seaborn/02_charts_how_values_spread": ProgramText(
        "It draws how the values spread: a histogram, boxes, violins, a heatmap and dashes.",
        _read("weather", "the temperature, the rain and the wind in three made-up cities in each month."),
        "You can draw a histogram, boxes, violins, a heatmap with numbers in it, and a dash for each value."),
    "seaborn/03_charts_sum_up_data": ProgramText(
        "It draws charts that sum up the data: bars of other summaries and with error bars, counts, smooth "
        "curves, shares, every value, group averages, what a line leaves over, and every pair of columns.",
        _read("marks", "the marks of 18 students in three subjects."),
        "You can choose what a bar stands for, add error bars, count rows, draw density curves, cumulative "
        "shares, every value, rug lines, group averages, residuals, and every pair of number columns at once."),
    "seaborn/04_colours_shapes_legends": ProgramText(
        "It chooses colours and shapes, for one chart or for every chart, and places and adds to the legend.",
        Step("Read the practice table",
             "This reads the practice table island: the height of the ground at each point of a map, east and "
             "north. Then it puts each point into a group, sea below 0 and land from 0, so the charts have groups "
             "to colour.",
             "reading a table from a file (here, a file that comes with simplydata).",
             'table = sdata.get_example("island")\n'
             'table.add_group_column("ground", from_column="height", cut_at=[0], names=["sea", "land"])\n'
             "table.show_first_rows(3)"),
        "You can choose one colour, your own colours for the groups, colours for every chart, a colour scale for "
        "numbers and the shapes of the dots. You can show the legend, put it inside the chart, add your own entry, "
        "look at a set of colours and make a colour lighter."),
    "seaborn/05_colour_bar_extra_axes": ProgramText(
        "It moves, hides and marks the colour bar, writes the numbers of an axis your way, adds y-axes, names "
        "lines at their ends, moves or breaks the axes, and puts a small chart inside a big one.",
        _read("weather", "the temperature, the rain and the wind in three made-up cities in each month."),
        "You can put the colour bar under, above or left of a chart, hide it and show it again, choose its marks, "
        "write the numbers of the y-axis your way, add a second and a third y-axis, name lines at their ends, let "
        "the axes cross at 0, break the y-axis, and put a small chart inside a big one."),
    "matplotlib/01_starting_showing_saving_reading": ProgramText(
        "It draws a first chart, shows it, saves it, gives it a size and a look, and then reads back what was "
        "drawn: the numbers, the text, the axes and the look.",
        _read("marks", "the marks of 18 students in 3 subjects, with the hours each studied and their height."),
        "You can show and save a chart, choose its size and its look, read back the numbers, the text, the axes "
        "and the look it drew, say in words what it shows, and hand it to matplotlib."),
    "matplotlib/02_going_back_copies_drawing": ProgramText(
        "It takes steps back and puts them back, copies a chart, starts it again, draws a line round the page "
        "and draws onto a matplotlib figure.",
        _read("marks", "the marks of 18 students in 3 subjects, with the hours each studied and their height."),
        "You can undo and redo a step, copy a chart, start it again, draw a border round the page, and draw a "
        "chart onto a matplotlib figure that already exists."),
    "matplotlib/03_words_on_chart": ProgramText(
        "It writes the words of a chart: the title, a small title, a caption, the names of the axes, a note, names "
        "beside dots, numbers on bars and a letter in the corner, and it changes the size and the font of the text.",
        _read("marks", "the marks of 18 students in 3 subjects, with the hours each studied and their height."),
        "You can write and hide a title, write a small title, a caption, the names of the axes and a note, write a "
        "name beside each dot and the value on each bar, add a panel letter, and choose the size and the font of "
        "the text."),
    "matplotlib/04_axes_their_ranges": ProgramText(
        "It chooses where each axis starts and ends, turns axes around, uses log scales and other scales, and adds "
        "a second y-axis and a second x-axis.",
        _read("weather", "the temperature, the rain and the wind in three made-up cities in each month."),
        "You can choose the range of each axis and the space round the data, turn an axis around, use a log scale "
        "or another scale, and add a second axis in other units."),
    "matplotlib/05_ticks_labels_shape_chart": ProgramText(
        "It chooses where the ticks go and how their numbers are written, turns the names along the axes, colours "
        "the frame, and changes the shape of the chart.",
        _read("marks", "the marks of 18 students in 3 subjects, with the hours each studied and their height."),
        "You can place the ticks, write their numbers your way, turn the names along the axes, colour the frame, "
        "make a chart square, and keep one unit the same length on both axes."),
    "matplotlib/06_showing_hiding_ticks_frame": ProgramText(
        "It hides and shows the ticks, the small ticks and the frame of a chart. Each word has its opposite.",
        _read("marks", "the marks of 18 students in 3 subjects, with the hours each studied and their height."),
        "You can hide and show the ticks of each axis, add and remove small ticks, and hide and show the frame. "
        "Each show_ word has a hide_ word, so you can always go back."),
    "matplotlib/07_grid_lines_legend_background": ProgramText(
        "It draws and hides grid lines, names the legend and moves it round the chart, hides it, and colours the "
        "background.",
        _read("weather", "the temperature, the rain and the wind in three made-up cities in each month."),
        "You can show and hide grid lines, name the legend, put it above, below, left or right of the chart, hide "
        "it, and colour the background."),
    "matplotlib/08_lines_shading_error_bars": ProgramText(
        "It adds lines and shaded bands to a chart, draws error bars, a line with a slope, a smooth line and "
        "small histograms at the edges, and draws answers on a scale.",
        _read("growth", "the population and the share of forest in four made-up countries over 25 years."),
        "You can draw lines at a value or with a slope, shade bands and the places where a condition is true, "
        "draw error bars, a smooth line and side histograms, and draw answers on a scale such as \"agree\"."),
    "matplotlib/09_more_kinds_chart_shapes": ProgramText(
        "It draws more kinds of chart: a pie, areas, sticks, event lines, a band, a round chart and a timeline, "
        "and it draws shapes and arrows on a chart.",
        _read("fruit", "how many pieces of each fruit two shops sold each day, and at what price."),
        "You can draw a pie, areas, sticks, short event lines, a band, a round chart and bars from a start to an "
        "end, mark places with a rectangle, a circle, an oval or a shape, draw an arrow, and join dots into "
        "triangles."),
    "matplotlib/10_maps_values_colour_bar": ProgramText(
        "It draws maps of heights, changes their colour bar, draws arrows and a landscape, counts dots in "
        "hexagons, and draws bands that flow.",
        _read("island", "the height of a made-up island at each place of a grid, in metres; below 0 is the sea."),
        "You can draw a map of heights and a landscape, name the colour bar, put it inside the map, count the "
        "places of each colour, draw arrows of a direction, count dots in hexagons, and draw a Sankey diagram."),
    "matplotlib/11_several_charts_moving_charts": ProgramText(
        "It puts several charts on one page, adds a close-up box, makes a moving chart, and turns a chart into a "
        "web page.",
        _read("weather", "the temperature, the rain and the wind in three made-up cities in each month."),
        "You can draw one small chart for each group, put charts side by side, one above the other or in rows "
        "and columns, add a close-up box, make a moving chart, and save a chart as a web page with what it shows "
        "when you point and a bar to choose part of the x-axis."),
    "matplotlib/12_charts_3d": ProgramText(
        "It draws charts in 3D: heights, dots, lines, sticks, bars, cubes and arrows, and it names, ranges and "
        "turns the third axis.",
        _read("island", "the height of a made-up island at each place of a grid, in metres; below 0 is the sea."),
        "You can draw heights, dots, lines, sticks, bars, cubes and arrows in 3D, name the z-axis and choose its "
        "range, ticks and scale, turn it upside down, and look from another place."),
    "matplotlib/13_charts_survival_studies_time": ProgramText(
        "It draws the special charts of other fields: survival curves, a forest plot, a distribution, "
        "a series split into trend and season, how a series is like itself, peaks and cycles of a signal, and a "
        "system.",
        _read("trial", "made-up patients on a new medicine or usual care, the days each was followed, and whether "
                       "they died."),
        "You can draw survival curves, a forest plot, a distribution, the trend and season of a series, "
        "its autocorrelation and lag dots, how two series follow each other, the peaks and the cycles of a "
        "signal, and how a system answers."),
    "numpy/01_making_list_numbers_looking": ProgramText(
        "It makes lists of numbers, takes a column of the table as numbers, and looks at them: the first and last, "
        "one by its position, how many, how many are empty, their kind and their memory.",
        _read("weather", "the temperature, the rain and the wind in three made-up cities in each month."),
        "You can make a list of numbers or random numbers, take a column as numbers, show them, take one by its "
        "position, count them and the empty ones, and find their kind and the memory they take."),
    "numpy/02_maths_on_list_words": ProgramText(
        "It does maths on every number of a list at once, in words: add, subtract, multiply, divide, powers and "
        "roots, minus signs, rounding, logarithms and their opposite.",
        _read("weather", "the temperature, the rain and the wind in three made-up cities in each month."),
        "You can add, subtract, multiply and divide every number, raise to a power, take square and cube roots, "
        "take away minus signs, round, and take logarithms and undo them."),
    "numpy/03_running_totals_changes_products": ProgramText(
        "It makes running totals, changes and slopes, slides a small list along the numbers, and finds products, "
        "the length of a list and the bits of whole numbers.",
        _read("weather", "the temperature, the rain and the wind in three made-up cities in each month."),
        "You can make a running total, the changes and the slopes, convolve two lists, find the product, the dot "
        "product, the cross product and the length, and work on bits."),
    "numpy/04_rounding_angles_positions": ProgramText(
        "It rounds in different ways, changes the kind of numbers, works with angles, draws directions round a "
        "compass, finds where the biggest and smallest are, and makes a table of every pair.",
        _read("stations", "60 made-up sampling stations at sea, with their place, depth, current direction and the "
                          "zinc in the mud."),
        "You can round down and up, keep the whole part, change numbers into whole or decimal numbers, change "
        "degrees into radians, take the sine, cosine and tangent, draw a rose of directions, find where the biggest "
        "and smallest numbers are, and make a table of every pair."),
    "numpy/05_choosing_numbers_from_list": ProgramText(
        "It chooses numbers from a list: by a test, the first and last, at random, by position, once each, and "
        "without the empty ones.",
        _read("weather", "the temperature, the rain and the wind in three made-up cities in each month."),
        "You can keep or remove numbers that pass a test, keep the first, the last or random numbers, keep or remove "
        "numbers by position, remove repeats, replace numbers that pass a test, and remove empty numbers."),
    "numpy/06_sorting_bins_two_lists": ProgramText(
        "It sorts and reverses numbers, turns them into places, counts them in bins, finds the positions that pass a "
        "test, and works with two lists as sets.",
        _read("weather", "the temperature, the rain and the wind in three made-up cities in each month."),
        "You can sort, reverse and rank numbers, count them in bins and find the bin of each, find positions, and "
        "keep the numbers both lists have, one list has, or either list has."),
    "numpy/07_yes_or_no_each": ProgramText(
        "It says yes or no for each number, keeps, removes and replaces numbers with those answers, counts and "
        "checks them, and compares two lists.",
        _read("weather", "the temperature, the rain and the wind in three made-up cities in each month."),
        "You can make yes or no values from a test, use them to keep, remove or replace numbers, count the numbers "
        "that pass, check whether any or all pass, and check whether two lists are the same."),
    "numpy/08_summing_up_list": ProgramText(
        "It sums up a list of numbers with the usual measures, and does the same on a column of the table.",
        _read("fruit", "how many pieces of each fruit two shops sold each day, and at what price."),
        "You can find the average, median, total, smallest, biggest, standard deviation, a percentile, the number "
        "of different values and the most common one, several measures at once, and the median and a percentile "
        "of a column."),
    "numpy/09_random_picks_going_back": ProgramText(
        "It picks numbers at random, takes steps back and puts them back, lists the steps, starts again, copies the "
        "numbers, and hands them to NumPy.",
        _read("weather", "the temperature, the rain and the wind in three made-up cities in each month."),
        "You can pick numbers at random, undo and redo a step, list the steps, start again, make a copy, and get "
        "the plain NumPy array."),
    "numpy/10_making_grid_numbers_looking": ProgramText(
        "It makes grids of numbers, turns the heights of the island into a grid, and looks at it: its size, its "
        "first and last rows, one number, one row, one column and all the numbers.",
        _read("island", "the height of a made-up island at each place of a grid, in metres; below 0 is the sea."),
        "You can make a grid, turn a list into a grid, count its rows and columns, find its shape, show its first "
        "and last rows, take one number, one row or one column, and take all the numbers as a list."),
    "numpy/11_changing_grid": ProgramText(
        "It changes a grid: keeps and removes rows and columns, by position or by a test, replaces numbers, finds "
        "positions, swaps rows and columns, adds a border, works on the diagonal, and makes grids of x and y.",
        _read("island", "the height of a made-up island at each place of a grid, in metres; below 0 is the sea."),
        "You can keep and remove rows and columns by position or by a test, replace numbers, find positions, swap "
        "rows and columns, add a border, get and replace the diagonal, and make coordinate grids."),
    "numpy/12_grid_maths_matrices_pairs": ProgramText(
        "It does grid maths: multiplies grids as matrices, finds the determinant, rank, size and condition number, "
        "sums up each row with your own measure, does row and column steps, adds rows and columns, and picks "
        "numbers at pairs.",
        _read("island", "the height of a made-up island at each place of a grid, in metres; below 0 is the sea."),
        "You can multiply matrices, find the determinant, rank, size and condition number, run your own measure on "
        "each row, swap rows and multiply columns, add rows and columns, and take numbers at pairs or one from each "
        "row."),
    "numpy/13_blocks_numbers_making_choosing": ProgramText(
        "It makes a block of numbers with named directions from the table, looks at it, keeps and removes positions, "
        "changes its shape, adds and removes directions, and saves it.",
        _read("island", "the height of a made-up island at each place of a grid, in metres; below 0 is the sea."),
        "You can make a block from a table, find its shape and its number of directions, take one number, keep and "
        "remove positions of a direction, give it a new shape, add and remove directions of size 1, and save it."),
    "numpy/14_blocks_numbers_turning_moving": ProgramText(
        "It turns, moves, repeats, joins and splits blocks of numbers, and stacks them up.",
        _read("island", "the height of a made-up island at each place of a grid, in metres; below 0 is the sea."),
        "You can swap and move directions, rotate and reverse a block, move its numbers round, put in new numbers, "
        "repeat numbers or the whole block, join two blocks, split a block into pieces, and stack blocks up."),
    "numpy/15_stretching_blocks_fit_each": ProgramText(
        "It shows how two blocks line up, stretches them to one shape, hides and shows the notes about it, sums up "
        "each line with your own measure, and multiplies blocks by direction name.",
        _read("island", "the height of a made-up island at each place of a grid, in metres; below 0 is the sea."),
        "You can see how blocks line up, stretch one block or two, hide and show the stretching notes, run your own "
        "measure along a direction, and multiply and add up blocks by direction name."),
    "numpy/16_curves_spectra_joined_systems": ProgramText(
        "It fits a curve through dots, finds the cycles in a column, and joins simple systems one after another, "
        "side by side and in a loop.",
        _read("weather", "the temperature, the rain and the wind in three made-up cities in each month."),
        "You can fit a curve, find the cycles of a column, find where a system settles, and put systems after each "
        "other, side by side or in a feedback loop."),
    "xarray/01_blocks_named_directions": ProgramText(
        "It works with directions by name and label: it gives labels, chooses by label, finds the nearest place, "
        "averages along a direction, takes away the usual value of each month, and shows what a netCDF file holds.",
        _read("island", "the height of a made-up island at each place of a grid, in metres; below 0 is the sea."),
        "You can find the names of the directions, give a direction labels and get them back, keep and remove parts "
        "by label, get the number nearest a place, average along a direction, take away the usual value of each "
        "month, and see what a netCDF file holds."),
}
