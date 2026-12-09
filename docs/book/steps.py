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
        "This keeps two columns of whole numbers and says how much of the computer's memory they take, in bytes. "
        "It helps when a table is very big. Then undo() brings the other columns back.",
        "measuring the memory a table uses.",
        'table.keep_columns("marks", "height")\ntable.find_memory_used()\ntable.undo()'),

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
}
