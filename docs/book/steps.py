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
    who: str = ""      # whose job it is, when not the chapter's package: in the R chapters, "R (lme4)"


class ProgramText(NamedTuple):
    opening: str
    setup: Step | None
    learned: str
    more: str = ""
    extra: tuple = ()  # steps after the steps of the words: ways of working with words already taught


def _read(name: str, about: str, extra: str = "") -> Step:
    """The first step of most programs: read the practice table. Reading a table is pandas' job in every chapter."""
    return Step("Read the practice table",
                f"This reads the practice table {name}: {about}" + (" " + extra if extra else ""),
                "reading a table from a file (here, a file that comes with simplydata).",
                f'table = sdata.get_example("{name}")' + ("\ntable.show_first_rows(3)" if not extra else ""),
                who="pandas")


def _read_r(name: str, about: str) -> Step:
    """The first step of an R chapter's program: reading the table is pandas' job, the rest is R's."""
    return _read(name, about)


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
        "DuckDB is a small database that runs inside Python, without a server. It answers questions written in "
        "SQL. simplydata lets it read a table you have or files on this computer, and nothing from the web."),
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
        "takes its numbers from a practice table, so you know what they mean, and then works on them with NumPy."),
    "xarray": (
        "xarray gives the directions of a block names and labels, such as time, depth or place. Its one program "
        "chooses by label, averages along a named direction, and reads and saves netCDF files, the usual files of "
        "weather and ocean data."),
    "scipy": (
        "SciPy is a toolbox for science. Its 21 programs go from statistical tests and named distributions to "
        "fitting curves, solving equations, finding areas, filtering signals, systems, matrices and grids as "
        "pictures. Each program reads a practice table, or makes its own small numbers when the job is pure maths. "
        "Some steps let R work out one part of the answer, such as an interval; without R they print the rest and "
        "say what is missing."),
    "statsmodels": (
        "statsmodels fits statistical models and runs the tests that go with them. Its 6 programs explain one column "
        "by others, compare groups, risks and rates, follow people over time, look at time series, and plan a "
        "study. patsy works inside it: it turns the columns you name into what a model needs. Some "
        "steps let R work out one part of the answer; without R they print the rest and say what is missing."),
    "sympy": (
        "SymPy does exact maths with letters. Its 7 programs make formulas, make them simpler, find slopes, areas "
        "and roots, add up series exactly, and work with whole numbers and grids without rounding."),
    "r_tests": (
        "From here on the book uses R in every program. The words stay the same simplydata words: for some jobs "
        "simplydata runs a package of R underneath, and each step names it. You need R and its packages for these programs "
        "(pip install \"simplydata[r]\"). This chapter's 4 programs give pair tests, exact tests, outlier tests, "
        "effect sizes and q-values."),
    "r_mixed_models": (
        "Its 2 programs fit models for rows that belong together, such as pupils in the same school or the same "
        "patient measured three times, and give the average of each group with other columns allowed for."),
    "r_more_models": (
        "Its 3 programs fit models for counts with many zeros, groups, shares and percentiles, choose and check "
        "columns, fill in empty cells, and fit dose-response curves and lines for comparing two methods."),
    "r_bayesian": (
        "Its 2 programs give Bayesian answers: a Bayes factor says how much better the data fit one idea than "
        "another, and a credible interval is where the true value probably lies. The models of program 2 take a "
        "minute or more each."),
    "r_agreement": (
        "Its 3 programs check a test against the truth, measure how raters and devices agree, check a "
        "questionnaire, and find the hidden factors behind many test scores."),
    "r_epidemiology": (
        "Its 2 programs work on rates and risks the way epidemiology does, make groups alike before comparing "
        "them, and combine many studies into one answer."),
    "r_survival": (
        "Its 2 programs follow people over time: survival with other columns allowed for, life tables, survival "
        "models, and risks when another event can come first."),
    "r_planning_surveys": (
        "Its 3 programs help before the data: how many people a study needs and how to lay out an experiment; and "
        "after, when the data come from a survey with weights and strata."),
    "r_ecology": (
        "Its 3 programs look at many counts at once, such as resistance genes in samples: diversity, log "
        "ratios, maps of samples, and tests of whether groups differ in make-up."),
    "r_places_extremes": (
        "Its 2 programs look at extremes, such as the 100-year sea level, and at places and directions: are nearby "
        "places alike, and is there a preferred direction."),
    "r_time_series": (
        "Its 2 programs look at readings in time order: trend, steadiness, change points, smoothing and "
        "forecasts."),
}

# ------------------------------------------------------------------------------------------------ the steps
STEPS = {
    # ---------------------------------------------------------------- 1.1 Reading a table and looking at it
    "sdata.get_example": Step(
        "Get a practice table",
        "simplydata comes with small practice tables, so you can start without a file of your own. This gets the "
        "table of made-up school marks. Each row is the mark of one student in one subject.",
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
        "This shows the rows whose hours of study are unusually high or low, and says why. An outlier here is a "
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
        "The column \"hours\" holds hours of study as plain numbers. counted_in=\"hours\" turns them into "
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
        'table.turn_into_backwards_text("fruit")\ntable.get_different_values_in("fruit")\ntable.undo()', who="Polars"),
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
        "table.show_first_rows(4)", who="SciPy"),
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
        "This adds up the hours of study of each class.",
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
        "puts the fit into a table of one row: the name, its parameters and measures such as AIC, which only "
        "compares fits to the same numbers (lower is better). Here the table "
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
        "This gives a worked answer to the task of day 1. From day 2 on there are also answers to the warm-up "
        "questions. Try the task yourself first.",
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
        "This adds the name of the weekday of each date. Then count_each() counts the rows of each "
        "weekday: each day has two rows, one for each shop.",
        "taking a part out of each date.",
        'table.add_column_with_part_of_date("weekday", from_column="date", part="weekday name")\n'
        'table.count_each("weekday")'),

    # ---------------------------------------------------------------- 3.1 Asking a table questions in SQL
    "table.run_sql": Step(
        "Ask the table a question in SQL",
        "Inside the query the table is called data. This asks for the average nitrate at each station, and gives "
        "the answer as a new table. The table itself does not change.",
        "running an SQL query on a table.",
        'table.run_sql("SELECT station, avg(nitrate) AS nitrate FROM data GROUP BY station ORDER BY station").show()'),
    "sdata.run_sql": Step(
        "Ask a file a question in SQL",
        "SQL can also read a file without reading it into a table first. This saves the table as a CSV file, and "
        "then asks the file for the highest water level at each station. The file name goes in single quotes.",
        "running an SQL query on a file.",
        'table.save("river.csv")\n'
        "sdata.run_sql(\"SELECT station, max(level) AS highest FROM 'river.csv' GROUP BY station ORDER BY station\").show()"),

    # ---------------------------------------------------------------- 4.1 Your first charts
    "sdata.chart": Step(
        "Start a chart",
        "A chart starts with sdata.chart() and a table. Then a draw word draws on it, and save() keeps the "
        "picture in a file. Here each dot is one student's hours of study and mark.",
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
        "weather (made-up cities), and draws one line of temperatures for each city.",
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
        "whiskers reach the furthest value that is not more than 1.5 box lengths from the box. A value further "
        "away stands alone as a small circle; here there is none.",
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
        "This draws boxes, and then every mark as a dot on top, spread out so no dot hides another. An empty circle "
        "is the box's own mark for a value far from its box.",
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
        "Each dot is the average mark of one class in one subject, and each line joins the classes of one subject. "
        "Lines that cross or spread apart can be a sign that the classes differ in another way in each subject. But "
        "averages of 6 marks also cross by chance, so a test must check it, with the word in the printed line.",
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
        "and green for the land. set_range_y() makes room above the dots for the legend.",
        "choosing the colours of the groups (a palette).",
        'chart = sdata.chart(table)\nchart.draw_dots(x="east", y="north", colour="ground")\n'
        'chart.set_range_y(-1, 20)\nchart.use_colours("blue", "green")\nchart.save("two_colours.png")'),
    "sdata.use_colours": Step(
        "Use the same colours on every chart",
        "sdata.use_colours() chooses the colours for every chart made after it in the program. Here it is the set "
        "of colours \"Set2\". Then sdata.use_style(None) goes back to simplydata's own colours.",
        "setting the colours of every chart from now on.",
        'sdata.use_colours("Set2")\nchart = sdata.chart(table)\nchart.draw_dots(x="east", y="north", colour="ground")\n'
        'chart.set_range_y(-1, 20)\nchart.save("set2.png")\nsdata.use_style(None)'),
    "use_colour_scale": Step(
        "Choose the colours for numbers",
        "On a heatmap each number gets a colour from a scale. This scale goes from blue to red, with white at a "
        "height of 0: the land is red, and the darker the red, the higher the ground. A heatmap "
        "counts its rows downwards, so north 0 is at the top.",
        "choosing a colour map, here with its centre at 0.",
        'chart = sdata.chart(table)\nchart.draw_heatmap(x="east", y="north", value="height")\n'
        'chart.use_colour_scale("blue to red", middle=0)\nchart.save("scale.png")'),
    "use_shapes": Step(
        "Use your own shapes for the groups",
        "Shapes as well as colours help readers who do not see some colours, and charts printed in black and "
        "white.",
        "choosing the marker shape of each group.",
        'chart = sdata.chart(table)\nchart.draw_dots(x="east", y="north", colour="ground")\n'
        'chart.set_range_y(-1, 20)\nchart.use_shapes("circle", "triangle")\nchart.save("shapes.png")'),
    "show_legend": Step(
        "Show the legend again",
        "hide_legend() takes the legend away, and show_legend() puts it back in its usual place.",
        "showing the legend of the groups.",
        'chart = sdata.chart(table)\nchart.draw_dots(x="east", y="north", colour="ground")\n'
        'chart.set_range_y(-1, 20)\nchart.hide_legend()\n'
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
        'chart.save("legend_entry.png")', who="matplotlib"),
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
        'chart.put_ticks_colour_bar(0, 50, 100, 150)\nchart.save("bar_ticks.png")', who="matplotlib"),
    "write_ticks_y_as": Step(
        "Write the numbers of the y-axis your way",
        "This draws the total rain of each city as bars, and writes \" mm\" after every number beside the y-axis.",
        "formatting the tick labels of the y-axis.",
        'chart = sdata.chart(table)\nchart.draw_bars(x="city", y="rain", show="total")\n'
        'chart.write_ticks_y_as("plain", ending_with=" mm")\nchart.save("mm.png")', who="matplotlib"),
    "add_third_y": Step(
        "Add a second and a third y-axis",
        "Temperature, rain and wind have different units, so each gets its own y-axis. Each line is the "
        "average of the three cities. The axes on the right have the colours of their lines, so hide_legend() leaves "
        "the legend out.",
        "drawing more columns against extra y-axes (twin axes).",
        'chart = sdata.chart(table)\nchart.draw_lines(x="month_number", y="temperature")\nchart.add_second_y("rain")\n'
        'chart.add_third_y("wind_speed", labelled="Wind (km/h)")\n'
        'chart.hide_legend()\nchart.save("three_axes.png")', who="matplotlib"),
    "write_names_at_end_of_lines": Step(
        "Name each line at its end",
        "Instead of a legend, this writes the name of each city at the right end of its line, in the line's colour.",
        "labelling each line at its end instead of a legend.",
        'chart = sdata.chart(table)\nchart.draw_lines(x="month", y="temperature", colour="city")\n'
        'chart.write_names_at_end_of_lines()\nchart.save("line_names.png")', who="matplotlib"),
    "put_axes_through_zero": Step(
        "Let the axes cross at zero",
        "In school maths the axes cross at 0, in the middle. This chart has no table: it draws a curve from a "
        "formula, puts the axes through 0 with arrows, and writes x and y at their ends.",
        "moving the axis lines to cross at 0.",
        'chart = sdata.chart()\nchart.draw_curve("x ** 3 - 3 * x", between=[-3, 3])\n'
        'chart.put_axes_through_zero(with_arrows=True)\n'
        'chart.label_x("x", where="right")\nchart.label_y("y", where="top")\nchart.save("through_zero.png")', who="matplotlib"),
    "break_between_y": Step(
        "Leave out a part of the y-axis",
        "When one bar is far above the others, the small bars are hard to read. This leaves out the part of the "
        "y-axis between two values, and marks the break.",
        "breaking the y-axis into two panels.",
        'chart = sdata.chart(table)\nchart.draw_bars(x="city", y="rain", show="total")\n'
        'chart.break_between_y(550, 1250)\nchart.save("broken_axis.png")', who="matplotlib"),
    "put_chart_inside": Step(
        "Put a small chart inside a big one",
        "This makes a small chart of the total rain of each city, and puts it in the top right corner of the "
        "temperature chart. set_range_y() and put_legend_at_bottom() first make room there.",
        "drawing a small chart inside another (an inset).",
        'detail = sdata.chart(table)\ndetail.draw_bars(x="city", y="rain", show="total")\n'
        'chart = sdata.chart(table)\nchart.draw_lines(x="month", y="temperature", colour="city")\n'
        'chart.set_range_y(-15, 75)\nchart.put_legend_at_bottom()\n'
        'chart.put_chart_inside(detail, where="top right")\nchart.save("inside.png")', who="matplotlib"),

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
        "set_size() makes the chart 12 cm wide and 8 cm high. The saved file has this size, which helps "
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
        "that set_size() asked for, up to one dot smaller, because a saved picture is made of whole dots.",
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
        "describing a chart in words.",
        'chart.say_what_it_shows()', own=True),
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
        "taking back the last step.",
        'chart = sdata.chart(table)\nchart.draw_dots(x="hours", y="marks")\nchart.write_title_on_top("Hours and marks")'
        '\nchart.undo()\nchart.save("undone.png")', own=True),
    "redo": Step(
        "Put the step back",
        "redo() is the opposite of undo(), as in every editor: the title comes back.",
        "doing the step again.",
        'chart.redo()\nchart.save("redone.png")', own=True),
    "make_copy": Step(
        "Make a copy of the chart",
        "make_copy() gives a second chart that is free of the first. Here the copy gets a new title, and the first "
        "chart keeps its own title.",
        "copying a chart with its steps.",
        'copy = chart.make_copy()\ncopy.write_title_on_top("A copy with its own title")\ncopy.save("copy.png")\n'
        'chart.save("first.png")', own=True),
    "start_again": Step(
        "Start the chart again",
        "start_again() takes every step off the chart, but keeps its table. Then the same chart can draw "
        "something else: here, bars of the average mark of each class.",
        "taking every step off a chart.",
        'chart.start_again()\nchart.draw_bars(x="class", y="marks")\nchart.save("again.png")', own=True),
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
        'chart.label_x("Hours of study for the test")\nchart.save("label_x.png")'),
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
        "This writes a title again. use_font_size(14) makes all the text 14 points high, and title=18 makes the title "
        "bigger still.",
        "setting the size of the text.",
        'chart.write_title_on_top("Hours and marks")\nchart.use_font_size(14, title=18)\nchart.save("bigger.png")'),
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
        "show_frame() brings the usual chart back (the first picture). With the names of sides, such as \"top\" "
        "and \"right\", it also draws those lines, which a simplydata chart normally leaves out.",
        "showing the axes and their frame.",
        'chart.show_frame()\nchart.save("frame_again.png")\nchart.show_frame("top", "right")\nchart.save("full_frame.png")'),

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
        "year 2010, with the year written on it.",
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
        "This draws a dot for each country and year. draw_error_bars() adds the average of each year as a short "
        "black line, and a bar one standard error up and down from it. The bars are long because an average of only "
        "four countries, which differ a lot, is not sure.",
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
        'dots.draw_smooth_line()\ndots.save("smooth.png")', who="statsmodels"),
    "draw_side_histograms": Step(
        "Add small histograms at the edges",
        "draw_side_histograms() adds a small histogram along the top and the right edge, so you also see how each "
        "column spreads.",
        "adding marginal histograms.",
        'dots.draw_side_histograms()\ndots.save("side.png")'),
    "draw_answer_bars": Step(
        "Draw answers on a scale",
        "Answers such as \"agree\" or \"disagree\" need their own chart. This reads the practice table of made-up course "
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
        "An area is a line with the space under it coloured in. The table has several sales of a fruit on one day, so "
        "find_total_of() first adds them up, and order_x() puts the days in order. stacked=True puts the fruits on "
        "top of each other, so the top edge is the total sold each day.",
        "drawing a stacked area chart.",
        'daily = table.find_total_of("count", for_each_group_in=["day", "fruit"])\narea = sdata.chart(daily)\n'
        'area.order_x("Mon", "Tue", "Wed", "Thu", "Fri")\narea.draw_area(x="day", y="count", colour="fruit", stacked=True)\narea.save("area.png")'),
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
        "Some values go round, such as the direction of the wind. This reads the made-up weather table and draws each "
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
        'shapes.draw_arrow(start=[0.35, 34], end=[0.52, 34], labelled="dearer")\nshapes.save("arrow.png")'),
    "draw_triangles_between_points": Step(
        "Join the dots into triangles",
        "draw_triangles_between_points() joins the dots into triangles, so that no dot is inside the circle "
        "through the corners of any triangle. Maps are often made from such triangles.",
        "drawing a triangle mesh (Delaunay).",
        'mesh = sdata.chart(table)\nmesh.draw_triangles_between_points(x="price", y="count")\nmesh.save("triangles.png")'),

    "draw_shared_circles": Step(
        "Circles that share their values",
        "This keeps, in a copy, the sales of more than 20 pieces. Each shop is a circle holding the kinds of fruit "
        "it sold in such big sales. Where the circles overlap are the kinds both shops have, and each part has its "
        "count written in.",
        "drawing a Venn diagram (venn2), on matplotlib's axes.",
        'big_sales = table.make_copy()\nbig_sales.keep_rows_where("count", is_above=20)\n'
        'circles = sdata.chart(big_sales)\ncircles.draw_shared_circles("fruit", colour="shop")\ncircles.save("shared_circles.png")',
        who="matplotlib-venn"),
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
        "put_colour_bar_inside() puts a small colour bar in a corner of the map, and the map gets the room back. "
        "use_colour_scale() makes the low land and the sea pale, so the numbers can be read there.",
        "placing the colour bar inside the plot.",
        'land.use_colour_scale("blue to red", middle=0)\nland.put_colour_bar_inside("bottom right")\nland.save("bar_inside.png")'),
    "show_counts_on_colour_bar": Step(
        "Count the places of each colour",
        "show_counts_on_colour_bar() draws a small histogram along the colour bar: how many places have each "
        "colour. This is a new map, with the colour bar beside it again.",
        "adding a histogram to the colour bar.",
        'heights = sdata.chart(table)\nheights.draw_contour(x="east", y="north", z="height")\n'
        'heights.show_counts_on_colour_bar()\nheights.save("bar_counts.png")'),
    "hide_counts_on_colour_bar": Step(
        "Take the counts away",
        "hide_counts_on_colour_bar() is the opposite.",
        "removing the histogram from the colour bar.",
        'heights.hide_counts_on_colour_bar()\nheights.save("bar_no_counts.png")'),
    "draw_flow_arrows": Step(
        "Draw arrows that show a direction",
        "draw_flow_arrows() draws an arrow at each place. slope_of=\"height\" makes each arrow point the way the "
        "ground goes up, and a longer arrow means a steeper slope.",
        "drawing a field of arrows (a quiver plot).",
        'slope = sdata.chart(table)\nslope.draw_contour(x="east", y="north", z="height")\n'
        'slope.draw_flow_arrows(x="east", y="north", slope_of="height", colour="white")\nslope.save("arrows.png")'),
    "draw_surface": Step(
        "Draw the island as a landscape",
        "draw_surface() draws the heights as a landscape in 3D, coloured by height.",
        "drawing a 3D surface.",
        'hill = sdata.chart(table)\nhill.draw_surface(x="east", y="north", z="height")\nhill.save("surface.png")'),
    "draw_hexagon_bins": Step(
        "Count dots in hexagons",
        "When many dots fall on each other, draw_hexagon_bins() counts them in small hexagons: the lighter "
        "(yellower), the more dots. Here the dots are the heights of the island from west to east.",
        "drawing a hexagonal binning plot.",
        'hexes = sdata.chart(table)\nhexes.draw_hexagon_bins(x="east", y="height", with_bins=10)\nhexes.save("hexagons.png")'),
    "sdata.pick_colours_with_sliders": Step(
        "Pick colours with sliders",
        "In a Jupyter notebook this shows sliders, and the colours change as you move them. Outside Jupyter, as "
        "when the book is built, it says what it needs.",
        "choosing a palette with sliders (its widgets).",
        'sdata.pick_colours_with_sliders(kind="dark")', who="seaborn"),
    "draw_flow_bands": Step(
        "Draw bands that flow",
        "A Sankey diagram shows how an amount splits up. This reads the made-up fruit table and keeps the market stall, "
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
        "add_zoom_box() shows a part of the chart bigger, in a small box: here the summer months. set_range_y() and "
        "put_legend_at_bottom() first make room for the box.",
        "adding a zoomed inset.",
        'warm.set_range_y(-15, 75)\nwarm.put_legend_at_bottom()\n'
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
        'web.show_when_pointing("month", "rain")\nweb.save("temperature.html")', who="plotly"),
    "add_range_bar_x": Step(
        "Add a bar to choose part of the x-axis",
        "add_range_bar_x() adds a small bar under the x-axis of the web page. You drag its ends to look at a part "
        "of the year.",
        "adding a range slider to an interactive figure.",
        'web.add_range_bar_x()\nweb.save("temperature_bar.html")', who="plotly"),
    "show_in_web_page": Step(
        "Open the chart as a web page",
        "show_in_web_page() opens the chart as a web page at once: in Jupyter below the cell, from a script in your "
        "web browser. The book cannot open a browser, so the line starts with #. Take away the # to try it.",
        "showing an interactive figure.",
        '# web.show_in_web_page()', who="plotly"),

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
        "This reads the made-up weather table. draw_bars_3d() stands a bar for each month and city, as high as the rain.",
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
        "A forest plot shows many results with their intervals, one line each. This reads 37 made-up "
        "studies, each with its odds ratio (how many times higher the odds of an illness are in one group), and keeps "
        "the first 10. Each study is a dot with its 95 % interval, and the dashed line at 1 means no difference.",
        "drawing a forest plot.",
        'studies = sdata.get_example("passive_smoking")\nstudies.keep_first_rows(10)\nforest = studies.start_chart()\n'
        'forest.draw_forest_plot(x="odds ratio", y="study")\nforest.save("forest.png")'),
    "dist.draw_chart": Step(
        "Draw a distribution",
        "sdata.distribution() makes a named distribution, such as the normal curve. draw_chart() draws its curve "
        "and gives back a chart that you can save.",
        "drawing a probability density.",
        'dist = sdata.distribution("normal")\ncurve = dist.draw_chart()\ncurve.save("normal.png")'),
    "draw_trend_and_season": Step(
        "Split a series into trend and season",
        "This reads the visitors of two made-up museums each month and keeps one museum. draw_trend_and_season() draws "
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
        "This reads the practice table of a made-up sensor with two signals. draw_cross_correlation_bars() shifts the "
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
        'smooth.convolve_with([1 / 3, 1 / 3, 1 / 3], keep="same")\nsmooth.show()', who="SciPy"),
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
        'rose = sdata.chart(table)\nrose.draw_wind_rose(direction="current_direction")\nrose.save("rose.png")',
        who="matplotlib"),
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
        'once = table.get_column("rain")\nonce.remove_duplicate_numbers()\nonce.count()', who="pandas"),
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
        "ranking the items of a list (rank; NumPy has no ranking word with ties).",
        'places = table.get_column("temperature")\nplaces.turn_into_ranks()\nplaces.show_first_numbers(5)',
        who="pandas"),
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
        "sold.count_different_values()", who="pandas"),
    "nums.find_most_common": Step(
        "Find the most common number",
        "find_most_common() gives the number that comes most often, the mode.",
        "finding the most common item (the mode).",
        "sold.find_most_common()", who="pandas"),
    "nums.find_summary": Step(
        "Find several measures at once",
        "find_summary() gives the usual measures together, as a table of one row.",
        "summing up an array with several measures.",
        "sold.find_summary()", who="pandas"),
    "table.find_median_of": Step(
        "Find the median of a column for each group",
        "The table words do the same on a column. This finds the median sold by each shop, in a copy of the table, "
        "because the answer takes the place of the rows.",
        "taking the median of each group.",
        'shops = table.make_copy()\nshops.find_median_of("count", for_each_group_in="shop")', who="pandas"),
    "table.find_percentile_of": Step(
        "Find a percentile of a column",
        "find_percentile_of() gives a percentile of a column of the table.",
        "taking a percentile of a column.",
        'table.find_percentile_of("count", 90)', who="pandas"),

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
        "taking back the last step.",
        "temperatures.add(100)\ntemperatures.undo()\ntemperatures.show_first_numbers(3)", own=True),
    "nums.redo": Step(
        "Put the step back",
        "redo() puts back the step that undo() took back.",
        "doing the step again.",
        "temperatures.redo()\ntemperatures.show_first_numbers(3)", own=True),
    "nums.show_steps": Step(
        "List the steps",
        "show_steps() lists every change made to the numbers, in order.",
        "listing the steps.",
        "temperatures.show_steps()", own=True),
    "nums.start_again": Step(
        "Start again",
        "start_again() goes back to the numbers as they were at the start.",
        "taking back every step.",
        "temperatures.start_again()\ntemperatures.show_first_numbers(3)", own=True),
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
        "grid.find_positions_where(is_above=125).show()"),
    "grid.swap_rows_and_columns": Step(
        "Swap rows and columns",
        "swap_rows_and_columns() turns each row into a column, the transpose in maths. The grid here "
        "has 4 rows and 4 columns, so its size stays the same, but each number changes places.",
        "transposing a 2-D array.",
        "middle.show_first_rows(4)\nmiddle.swap_rows_and_columns()\nmiddle.show_first_rows(4)"),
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
        "square.find_determinant()", who="SciPy"),
    "grid.find_rank": Step(
        "Find the rank",
        "The rank says how many rows are left when you take away every row that can be made from the rows before it. "
        "Here no row can, so both are left.",
        "taking the rank of a matrix.",
        "square.find_rank()"),
    "grid.find_size": Step(
        "Find the size of a grid",
        "find_size() gives the size of the whole grid as one number: the square root of the sum of all the squares. "
        "In maths this is the Frobenius norm.",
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
        "minus the first, so you see how much higher the north end of each line is than its south "
        "end. in_each=\"row\" runs it along each row.",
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
        'block = sdata.number_block(table, directions_named=["east", "north"], values="height")',
        who="pandas and NumPy"),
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
        'block.save("island.nc")', who="xarray"),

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
        "sdata.hide_stretching_notes()", own=True),
    "sdata.show_stretching_notes": Step(
        "Show the notes again",
        "sdata.show_stretching_notes() brings them back. They are on unless you hide them.",
        "switching on the broadcasting notes.",
        "sdata.show_stretching_notes()", own=True),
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
        'block.find_dot_product_with(weights, over=["north"]).show()'),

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
        "find_spectrum_of() finds which cycles a column holds over time. This reads the visitors of two made-up museums in "
        "each month of 12 years. The strongest cycle repeats every 12 months: the year.",
        "finding the frequencies of a series (Fourier transform).",
        'visitors = sdata.get_example("visitors")\n'
        'visitors.find_spectrum_of("visitors", sorted_by="month", for_each_group_in="museum")', who="SciPy"),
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
        "in metres: 0, 1000, 2000 and so on.",
        "assigning coordinates (assign_coords).",
        'block.add_labels_to("east", sdata.number_list(0, to=14000, step=1000))'),
    "block.get_labels_of": Step(
        "Get the labels of a direction",
        "get_labels_of() gives the labels of one direction back.",
        "reading coordinates.",
        'block.get_labels_of("east").show()'),
    "block.keep_where": Step(
        "Keep a part by its labels",
        "keep_where() chooses by label instead of position: here the part from 2000 to 5000 metres east.",
        "choosing by coordinate values (sel).",
        'part = block.make_copy()\npart.keep_where("east", is_between=[2000, 5000])\npart.find_shape()'),
    "block.remove_where": Step(
        "Remove a part by its labels",
        "remove_where() removes the north labels 0 and 1.",
        "dropping by coordinate values (drop_sel).",
        'part.remove_where("north", is_one_of=[0, 1])\npart.find_shape()'),
    "block.get_numbers_nearest_to": Step(
        "Get the number nearest to a place",
        "get_numbers_nearest_to() finds the labels nearest to the ones you give, as for the grid cell nearest a "
        "station: here 7300 metres east and north 6.8.",
        "choosing the nearest coordinate (sel with method nearest).",
        "height = block.get_numbers_nearest_to(east=7300, north=6.8)\nheight", who="pandas"),
    "block.find_average": Step(
        "Find the average along a direction",
        "find_average(over=\"north\") averages over north, so one number is left for each east.",
        "taking the mean over a named dimension.",
        'block.find_average(over="north").show()', who="NumPy"),
    "block.turn_into_change_from_average": Step(
        "Take away the usual value of each month",
        "This reads the visitors of two made-up museums each month and makes a block by museum and month. "
        "turn_into_change_from_average(in_each=\"month\") takes the average of all Januaries from each January, and "
        "so on, so the numbers say how far each month was from usual.",
        "computing anomalies (groupby month minus the monthly mean).",
        'visitors = sdata.get_example("visitors")\n'
        'monthly = sdata.number_block(visitors, directions_named=["museum", "month"], values="visitors")\n'
        'monthly.turn_into_change_from_average(in_each="month")\nmonthly.get_number_at(museum=0, month=0)'),
    "sdata.show_whats_inside": Step(
        "See what a file holds",
        "This saves the island block as a netCDF file. sdata.show_whats_inside() shows what the file holds without "
        "reading its numbers: its directions, sizes and labels.",
        "reading the header of a netCDF file (open_dataset).",
        'block.save("island.nc")\nsdata.show_whats_inside("island.nc")'),

    # ---------------------------------------------------------------- 8.1 Comparing averages and shapes
    "table.compare_averages_of": Step(
        "Compare the averages of two groups",
        "Is the average CRP, a blood test for inflammation, really different in ward A and ward B? The answer gives "
        "both averages, the difference with its interval, and a p-value.",
        "a t-test for two groups (Welch's t-test, ttest_ind).",
        'table.compare_averages_of("crp", for_each_group_in="ward")'),
    "table.compare_before_and_after": Step(
        "Compare before and after, row by row",
        "Each patient gave a pain score at the start and again after 8 weeks. This test works on the change in each "
        "row, so every patient is compared with themselves.",
        "a paired t-test (ttest_rel).",
        'table.compare_before_and_after("pain_week_0", "pain_week_8")'),
    "table.compare_average_to": Step(
        "Compare an average with a number",
        "The pain scale goes from 0 to 10. Is the average pain at the start really different from 5, the middle of "
        "the scale?",
        "a one-sample t-test (ttest_1samp).",
        'table.compare_average_to("pain_week_0", 5)'),
    "table.compare_shape_to": Step(
        "Check for the bell shape",
        "Many tests expect values with the bell shape of the normal curve. This checks whether CRP is too far from "
        "that shape.",
        "a test of whether values follow the normal curve.",
        'table.compare_shape_to("crp", "normal")'),
    "table.compare_shapes_of": Step(
        "Compare the whole shapes of two groups",
        "Two groups can have the same average and still differ: one can be spread wide and the other narrow. This "
        "compares the whole shape of CRP in the two wards.",
        "a test that compares the whole spread of values of two groups.",
        'table.compare_shapes_of("crp", for_each_group_in="ward")'),
    # ---------------------------------------------------------------- 8.2 Comparing counts and rates
    "table.compare_counts_of": Step(
        "Compare counts between groups",
        "Are infections more common in one ward? The counts show 30 of 100 patients in ward B and 20 of 100 in ward "
        "A, and the test says how often chance alone would make such a difference.",
        "a chi-square test on a table of counts (chi2_contingency).",
        'counts = table.count_each("infected", for_each_group_in="ward")\n'
        "counts.show()\n"
        'table.compare_counts_of("infected", for_each_group_in="ward")'),
    "table.compare_counts_to": Step(
        "Compare counts with the shares you expect",
        "Did the patients come in the age groups you expected? Here you expect 40 % under 50 and 30 % in each of the "
        "two older groups.",
        "a chi-square goodness-of-fit test (chisquare).",
        'table.compare_counts_to("age_group", expected={"under 50": 0.4, "50 to 69": 0.3, "70 or over": 0.3})'),
    "sdata.compare_counts": Step(
        "Test a table of counts you only have as numbers",
        "Sometimes you have only the counts, not the rows. Give one list for each row of the count table.",
        "a chi-square test of independence from counts (chi2_contingency).",
        "sdata.compare_counts([[20, 40], [30, 30]])"),
    "table.compare_rates": Step(
        "Compare rates per day",
        "Patients stay for different numbers of days, so plain counts of infections are not fair. This compares "
        "infections per 1000 patient days in the two wards.",
        "comparing how often events happen per unit of time in two groups.",
        'table.compare_rates("infections", time="patient_days", for_each_group_in="ward", against="ward A")'),
    # ---------------------------------------------------------------- 8.3 Summaries with intervals, correlation, z-scores
    "table.find_summary_of": Step(
        "Several summaries at once",
        "show= lists the summaries you want. Here you get the average, the standard deviation and the count of the "
        "marks in each subject.",
        "working out several summary numbers at once (describe).",
        'table.find_summary_of("marks", for_each_group_in="subject", show=["average", "standard deviation", "count"])',
        who="pandas"),
    "table.find_interval_of": Step(
        "An interval for any summary",
        "Each student is in the table three times, once for each subject, so this first keeps only Maths. Then it "
        "finds a 95 % interval for the median mark of each class.",
        "a bootstrap confidence interval (bootstrap).",
        'table.keep_rows_where("subject", is_equal_to="Maths")\n'
        'table.find_interval_of("marks", "median", for_each_group_in="class")'),
    "nums.find_interval": Step(
        "An interval for a list of numbers",
        "The same works on a list of numbers. Here it is a 90 % interval for the average Maths mark.",
        "a bootstrap confidence interval (bootstrap).",
        'marks = table.get_column("marks")\nmarks.find_interval(summary="average", interval=90)'),
    "table.find_correlation_between": Step(
        "How strongly two columns go together",
        "Do students who study more hours get higher Maths marks? An r near 1 means the two rise together along a "
        "straight line. An r near 0 means no straight-line link; a curved one is still possible.",
        "Pearson's correlation with its test (pearsonr).",
        'table.find_correlation_between("hours", "marks")'),
    "nums.find_correlation_with": Step(
        "The same for two lists of numbers",
        'test_method="spearman" works on the ranks of the numbers, so one very high value counts less.',
        "Spearman's rank correlation (spearmanr).",
        'hours = table.get_column("hours")\nhours.find_correlation_with(marks, test_method="spearman")'),
    "nums.turn_into_z_scores": Step(
        "Turn numbers into z-scores",
        "Each mark becomes its distance from the average, counted in standard deviations. A z-score of 2 is far "
        "above the average.",
        "z-scores (zscore).",
        "marks.turn_into_z_scores()\nmarks.show_first_numbers(5)"),
    "table.change_unit_in": Step(
        "Change the unit of a column",
        "The temperatures in the made-up table weather are in degrees Celsius. This changes them into Fahrenheit, "
        "with SciPy's own formula, and undo() would take them back.",
        "changing temperatures (convert_temperature).",
        'weather = sdata.get_example("weather")\n'
        'weather.change_unit_in("temperature", to="fahrenheit", recorded_in="celsius")'),
    # ---------------------------------------------------------------- 8.4 Fitting lines and curves
    "table.fit_line": Step(
        "Fit a straight line",
        "This fits a straight line to the share of forest over the years, one line for each country. The slope says "
        "how much forest each country gains or loses in a year.",
        "fitting a straight line by least squares (linregress).",
        'table.fit_line(x="year", y="forest", for_each_group_in="country")'),
    "fit_line": Step(
        "Draw the fitted lines on a chart",
        "fit_line() after the dots draws the best straight line through the dots of each country.",
        "fitting a straight line by least squares, for the chart.",
        'chart = sdata.chart(table)\nchart.draw_dots(x="year", y="forest", colour="country")\nchart.fit_line()\n'
        'chart.save("forest_lines.png")'),
    "table.fit_curve": Step(
        "Fit a curve that can bend",
        "of_degree=2 adds a squared term, so the line can bend once. Here it follows the population of each country. "
        "The numbers in the printed formula are rounded, too much to work out a population from them by hand.",
        "fitting a polynomial curve by least squares.",
        'table.fit_curve(x="year", y="population", of_degree=2, for_each_group_in="country")', who="statsmodels"),
    "table.fit_formula": Step(
        "Fit your own formula",
        "You can write the formula yourself. Names that are not columns, here a and b, are the values to find: a is "
        "the population in 2000 and b the growth rate.",
        "fitting a formula by nonlinear least squares (least_squares).",
        'table.fit_formula("population = a * exp(b * (year - 2000))", for_each_group_in="country")'),
    "fit_formula": Step(
        "Draw the fitted formula on a chart",
        "fit_formula() after the dots draws the fitted formula as a curve for each country.",
        "fitting a formula by nonlinear least squares, for the chart.",
        "chart = sdata.chart(table)\n"
        'chart.draw_dots(x="year", y="population", colour="country")\n'
        'chart.fit_formula("population = a * exp(b * (year - 2000))")\n'
        "chart.put_legend_on_right()\n"
        'chart.save("population_curves.png")'),
    "draw_curve": Step(
        "Draw any formula as a curve",
        "draw_curve() draws a formula you write, here your own guess for Applia, which had about 12 million people "
        "in 2000. It is a dashed line over the dots of all four countries.",
        "working out the formula at many places along x (for a distribution, from its SciPy curve).",
        "chart = sdata.chart(table)\n"
        'chart.draw_dots(x="year", y="population", colour="country")\n'
        'chart.draw_curve("y = 12 * exp(0.03 * (x - 2000))", dashed=True)\n'
        "chart.put_legend_on_right()\n"
        'chart.save("population_guess.png")'),
    "table.find_best_power_of": Step(
        "Find the power that gives a bell shape",
        "Some tests want values with a bell shape. This finds the power that brings the population closest to it: "
        "0.5 is the square root and 0 is the log.",
        "the Box-Cox method (boxcox).",
        'table.find_best_power_of("population")'),
    # ---------------------------------------------------------------- 8.5 Finding the lowest point, and solving
    "sdata.find_where_smallest": Step(
        "Find where a formula is lowest",
        "Where is this curve lowest, and how low is it? between= says where to look.",
        "finding the lowest point of a function (minimize_scalar).",
        'sdata.find_where_smallest("x**2 - 4*x + 1", between=[0, 5])'),
    "sdata.find_where_biggest": Step(
        "Find the best plan within limits",
        "A workshop earns 3 for each chair (x) and 2 for each stool (y). rules= gives the limits of wood and time, "
        "and the word finds the plan that earns most.",
        "linear programming (linprog).",
        'sdata.find_where_biggest("3*x + 2*y", rules=["x + y <= 4", "x + 3*y <= 6", "x >= 0", "y >= 0"])'),
    "sdata.solve": Step(
        "Solve an equation",
        "solve() finds the x that makes the two sides equal. Here it looks between 0 and 3.",
        "finding where a function crosses zero (brentq).",
        'sdata.solve("x**3 - 2*x = 5", between=[0, 3])'),
    "sdata.find_zeros_of": Step(
        "The zeros of a named maths function",
        "Some maths functions go up and down like waves. This gives the first 3 places where the Bessel function of "
        "order 0, the shape of a drum skin, is 0.",
        "the zeros of special functions (jn_zeros).",
        'sdata.find_zeros_of("bessel J", order=0, how_many=3)'),
    "sdata.polynomial": Step(
        "A named polynomial",
        "Some polynomials have names, because they turn up again and again. This is the Legendre polynomial of "
        "degree 3.",
        "the named polynomials (legendre).",
        'sdata.polynomial("legendre", degree=3)'),
    "nums.take_function": Step(
        "A maths function of every number",
        "take_function() works out a named maths function for each number. The error function is used for chances "
        "under the bell curve.",
        "the special maths functions (scipy.special).",
        'numbers = sdata.number_list(0, to=2, step=0.5)\nvalues = numbers.take_function("error function")\nvalues.show()'),
    "sdata.find_sensitivity_of": Step(
        "Which input matters most",
        "Every name in the formula moves over its range at the same time. The spread of the answer is then shared "
        "out among the names: the biggest share matters most.",
        "Sobol' sensitivity indices (sobol_indices).",
        'sdata.find_sensitivity_of("a * x**2 + b", ranges={"a": [0, 1], "b": [0, 5], "x": [0, 2]})'),
    "sdata.find_best_pairing": Step(
        "Pair workers with jobs",
        "Three workers and three jobs: each number is the cost of one worker doing one job. Each worker gets one "
        "job, for the smallest total cost. The answer counts the workers (rows) and the jobs (columns) from 0.",
        "the assignment problem (linear_sum_assignment).",
        "sdata.find_best_pairing([[4, 1, 3], [2, 0, 5], [3, 2, 2]])"),
    "sdata.find_area_points": Step(
        "Points and weights for an area",
        "An area can be worked out from a few chosen points and their weights. These are Gauss's points between -1 "
        "and 1.",
        "Gauss's points and weights (roots_legendre).",
        'points = sdata.find_area_points("legendre", how_many=3)\npoints.show()'),
    # ---------------------------------------------------------------- 8.6 Areas, volumes and paths
    "sdata.find_area_under": Step(
        "The area under a curve",
        "The area under x squared from 0 to 3 is 9. An end can also be infinity, as in the second line.",
        "numerical integration (quad).",
        'sdata.find_area_under("x**2", between=[0, 3])\nsdata.find_area_under("exp(-x**2)", between=[0, "infinity"])'),
    "sdata.find_volume_under": Step(
        "The volume under a surface",
        "With two letters the answer is a volume. between= gives a range for each letter.",
        "a double integral (dblquad).",
        'sdata.find_volume_under("x * y", between={"x": [0, 1], "y": [0, 2]})'),
    "nums.turn_into_running_area": Step(
        "The area so far",
        "A pipe's flow in litres per second, read once a minute. The running area is the water that has passed so "
        "far, and the last number is the total.",
        "a running integral with straight lines between readings (cumulative_trapezoid).",
        "flow = sdata.number_list([2, 4, 4, 3, 1])\nflow.turn_into_running_area(time_step=60)\nflow.show()"),
    "nums.turn_into_running_area test_method=": Step(
        "The area so far, with curves between readings",
        'undo() brings the readings back. test_method="simpson" joins them with curves in place of straight lines, '
        "so the answer changes a little.",
        "a running integral with curves between readings (cumulative_simpson).",
        'flow.undo()\nflow.turn_into_running_area(time_step=60, test_method="simpson")\nflow.show()'),
    "sdata.find_path_between_ends": Step(
        "A path with known ends",
        "The equation says how the slope of y changes along x. at_ends= gives y at the two ends, 0 and 1, and the "
        "word finds the path between them.",
        "solving a boundary value problem (solve_bvp).",
        'path = sdata.find_path_between_ends("d2y/dx2 = -y", at_ends={"y": [0, 1]}, between=[0, 1.5])\n'
        "path.show_first_rows(5)"),
    # ---------------------------------------------------------------- 8.7 Values between known points
    "table.find_values_at": Step(
        "Estimate values between known points",
        "The heights are known only at whole-number places. This estimates the height at two places in between by "
        "joining the known points with straight lines along each direction.",
        "interpolation on a full grid of points (interpn).",
        'found = table.find_values_at("height", at={"east": [1.5, 2.5], "north": [3, 4.5]})\nfound.show()'),
    'table.find_values_at joined_by="smooth triangles"': Step(
        "Join the points more smoothly",
        'joined_by="smooth triangles" joins the points with curved pieces in place of straight lines. The answers change '
        "a little.",
        "smooth interpolation over triangles (CloughTocher2DInterpolator).",
        'found = table.find_values_at("height", at={"east": [1.5, 2.5], "north": [3, 4.5]}, joined_by="smooth triangles")\n'
        "found.show()"),
    "table.make_map_of": Step(
        "Make a map of estimated values",
        "make_map_of() estimates the height at evenly spaced places across the island, ready for a contour chart.",
        "interpolation on a full grid of points (interpn).",
        'heights = table.make_map_of("height", across=["east", "north"], steps=30)\nheights.count_rows()'),
    'table.find_values_at joined_by="rational curve"': Step(
        "Along one line: a rational curve",
        "Along one line of the island (north 7) the points can be joined by one curve. A rational curve does not "
        "swing wildly between the points.",
        "the Floater-Hormann rational curve (FloaterHormannInterpolator).",
        'line = table.make_copy()\nline.keep_rows_where("north", is_equal_to=7)\n'
        'found = line.find_values_at("height", at={"east": [2.5, 6.5]}, joined_by="rational curve")\nfound.show()'),
    'table.find_values_at joined_by="polynomial"': Step(
        "Along one line: one polynomial",
        'joined_by="polynomial" puts one polynomial through all 15 points. With many points it can swing far '
        "between them, so compare the answers with the last step.",
        "one polynomial through every point (BarycentricInterpolator).",
        'found = line.find_values_at("height", at={"east": [2.5, 6.5]}, joined_by="polynomial")\nfound.show()'),
    # ---------------------------------------------------------------- 8.8 A smooth curve through points
    "sdata.curve_through_points": Step(
        "A smooth curve through points",
        "This keeps one country, Applia, and puts a smooth curve through its population in each year. The curve "
        "goes through every point.",
        "a cubic spline (make_interp_spline).",
        'table.keep_rows_where("country", is_equal_to="Applia")\n'
        'curve = sdata.curve_through_points(x=table.get_column("year"), y=table.get_column("population"))'),
    "curve.find_value_at": Step(
        "The value at any place",
        "The population is known every other year. The curve gives it in a year between, here 2011.",
        "working out the spline at a place.",
        "curve.find_value_at(2011)"),
    "curve.find_slope_at": Step(
        "The slope at a place",
        "The slope says how fast the population grows in 2011, in millions a year.",
        "the slope of the spline (its derivative).",
        "curve.find_slope_at(2011)"),
    "curve.find_area_between": Step(
        "The area under the curve",
        "The area under the curve from 2000 to 2010, in millions of people times years.",
        "the integral of the spline.",
        "curve.find_area_between(2000, 2010)"),
    "curve.find_zeros": Step(
        "Where the curve reaches a value",
        "where_value_is= finds the years when the population is 20 million.",
        "where a spline reaches a value (PPoly.solve).",
        "curve.find_zeros(where_value_is=20)"),
    "curve.turn_into_slope_curve": Step(
        "A curve of the slopes",
        "turn_into_slope_curve() gives a new curve: the slope at each year. Its value in 2011 is the slope of the "
        "step before.",
        "the derivative of a spline as a new spline.",
        "slopes = curve.turn_into_slope_curve()\nslopes.find_value_at(2011)"),
    "curve.turn_into_area_curve": Step(
        "A curve of the area so far",
        "turn_into_area_curve() gives a new curve: the area from the first year. Its value in 2010 is the area found "
        "before.",
        "the antiderivative of a spline as a new spline.",
        "areas = curve.turn_into_area_curve()\nareas.find_value_at(2010)"),
    "curve.show_pieces": Step(
        "The pieces of the curve",
        "A spline is made of small polynomials, one for each gap between points. show_pieces() shows every piece, one row each.",
        "turning a spline into its polynomial pieces (PPoly.from_spline).",
        "curve.show_pieces()"),
    "curve.show_knots": Step(
        "The knots of the curve",
        "The knots are the places where one piece ends and the next begins. The numbers beside them fix the curve.",
        "the knots and the numbers of a B-spline.",
        "curve.show_knots()"),
    "curve.as_scipy": Step(
        "The SciPy curve itself",
        "as_scipy() hands you the SciPy object behind the curve, for SciPy's own words outside this book.",
        "the BSpline object.",
        "spline = curve.as_scipy()"),
    # ---------------------------------------------------------------- 8.9 Distributions by their names
    "sdata.distribution": Step(
        "Make a distribution",
        "A distribution describes how values are spread. Here the heights of children are normal, with an average "
        "of 150 cm and a standard deviation of 6 cm.",
        "a named distribution (norm).",
        'heights = sdata.distribution("normal", average=150, standard_deviation=6)'),
    "dist.show_parameters": Step(
        "Show the parameters",
        "The parameters are the numbers that fix the distribution.",
        "the parameters of a distribution.",
        "heights.show_parameters()"),
    "dist.show_summary": Step(
        "Show a summary",
        "The summary gives the average, the median, the spread, the shape and the lowest and highest possible "
        "values.",
        "the summary numbers of a distribution (stats, entropy).",
        "heights.show_summary()"),
    "dist.find_chance_that_value": Step(
        "The chance of a range of values",
        "What share of children are taller than 160 cm?",
        "the area under the curve above a value (sf).",
        "heights.find_chance_that_value(is_above=160)"),
    "dist.find_density_at": Step(
        "The height of the curve",
        "The density is the height of the curve at a value. It is not a chance: a chance is an area under the curve.",
        "the density (pdf).",
        "heights.find_density_at(150)"),
    "dist.find_percentile": Step(
        "A percentile",
        "90 % of children are shorter than this height.",
        "the percentile (ppf).",
        "heights.find_percentile(90)"),
    "dist.find_cut_off": Step(
        "A cut-off with a chance above it",
        "Only 2.5 % of children are taller than this cut-off.",
        "the value with a chance above it (isf).",
        "heights.find_cut_off(with_chance_above=0.025)"),
    "dist.find_middle_range": Step(
        "The middle range",
        "The middle 95 % of children are between these two heights.",
        "the central interval (interval).",
        "heights.find_middle_range(95)"),
    "dist.find_average": Step(
        "The average",
        "Waiting times are often not bell-shaped: most are short and a few are long. A gamma distribution has such a "
        "long tail on the right. Its average is the shape divided by the rate, here 2 / 0.2.",
        "the mean of a distribution (mean).",
        'waits = sdata.distribution("gamma", shape=2, rate=0.2)\nwaits.find_average()'),
    "dist.find_median": Step(
        "The median",
        "Half of the waits are shorter than the median. It is below the average, because a few long waits pull the "
        "average up.",
        "the median of a distribution (median).",
        "waits.find_median()"),
    "dist.find_standard_deviation": Step(
        "The standard deviation",
        "The standard deviation says how far the waits usually are from the average.",
        "the standard deviation of a distribution (std).",
        "waits.find_standard_deviation()"),
    "dist.find_variance": Step(
        "The variance",
        "The variance is the standard deviation squared.",
        "the variance of a distribution (var).",
        "waits.find_variance()"),
    # ---------------------------------------------------------------- 8.10 Fitting a distribution, random numbers
    "nums.fit_distribution": Step(
        "Fit a distribution to numbers",
        "This finds the normal curve that fits the marks best. It gives back a distribution, so you can ask it "
        "questions.",
        "fitting a distribution by maximum likelihood (fit).",
        'marks = table.get_column("marks")\nfitted = marks.fit_distribution("normal")'),
    "fit_distribution": Step(
        "Draw the fitted curve over a histogram",
        "fit_distribution() after a histogram draws the curve that fits best over the bars.",
        "fitting a distribution by maximum likelihood, for the chart.",
        'chart = sdata.chart(table)\nchart.draw_histogram(x="marks", show="density")\nchart.fit_distribution("normal")\n'
        'chart.save("marks_normal.png")'),
    "draw_qq_dots": Step(
        "Check the shape with Q-Q dots",
        "When the values follow the normal curve, the dots lie on the straight line. Dots that bend away at the ends "
        "mean long or short tails.",
        "a normal Q-Q plot (probplot).",
        'chart = sdata.chart(table)\nchart.draw_qq_dots("marks")\nchart.save("marks_qq.png")'),
    "table.compare_distributions_for": Step(
        "Which distribution fits best",
        "This fits several distributions to the marks and puts the one with the smallest AIC first. A difference in "
        "AIC below 2, as between the first two here, is too small to choose between them.",
        "fitting several distributions by maximum likelihood (fit).",
        'table.compare_distributions_for("marks")'),
    "dist.make_random_numbers": Step(
        "Random numbers from a distribution",
        "Five made-up marks drawn from the fitted curve. with_seed=1 gives the same numbers every time.",
        "random numbers from a distribution (rvs).",
        "made_up = fitted.make_random_numbers(how_many=5, with_seed=1)\nmade_up.show()"),
    "dist.take_function": Step(
        "The distribution of the best mark",
        "What is the best mark of 18 students likely to be? The order statistic with rank 18 out of 18 is the "
        "highest of 18 values.",
        "the distribution of an order statistic (order_statistic).",
        'best = fitted.take_function("order statistic", rank=18, out_of=18)\nbest.find_average()'),
    "sdata.find_parameter_that_gives": Step(
        "Find the parameter that gives a chance",
        "Which degrees of freedom put 97.5 % of the t distribution below 2.1? The one parameter you leave out is the "
        "one found.",
        "solving for a parameter of a distribution.",
        'sdata.find_parameter_that_gives("t", chance_below=0.975, at_value=2.1)'),
    # ---------------------------------------------------------------- 8.11 Distances between rows, and clusters
    "table.find_distances_between_rows": Step(
        "How different each plot is from each other plot",
        "columns= lists the plants to compare the plots on. The Bray-Curtis distance is 0 for plots with the same "
        "count of every plant and 1 for plots with no plant in common.",
        "distances between rows (pdist).",
        'plants = ["clover", "daisy", "buttercup", "dandelion", "nettle", "thistle", "moss", "fern", "orchid", "yarrow"]\n'
        'distances = table.find_distances_between_rows(columns=plants, names="plot")\ndistances.show_first_rows(3)'),
    "table.find_distances_to_rows_of": Step(
        "Distances to the rows of another table",
        "This keeps two plots in a second table and finds how far every plot is from each of them.",
        "distances between the rows of two tables (cdist).",
        'two_plots = table.make_copy()\ntwo_plots.keep_rows_where("plot", is_one_of=["NG1", "NG2"])\n'
        'to_two = table.find_distances_to_rows_of(two_plots, using=plants, test_method="bray-curtis", names="plot")\n'
        "to_two.show_first_rows(5)"),
    "table.add_clusters": Step(
        "Sort the plots into groups",
        "add_clusters() puts plots with similar plants in the same group, in a new column called cluster; "
        'test_method="hierarchical" joins the closest plots step by step. It always makes the groups you ask for. '
        "The silhouette says whether they are real, and here, at 0.18, they are not clear groups.",
        "hierarchical clustering (linkage, fcluster).",
        'table.add_clusters(columns=plants, how_many=3, test_method="hierarchical")\ntable.count_each("cluster")'),
    "draw_cluster_tree": Step(
        "Draw the cluster tree",
        "The tree shows which plots join first and at what distance. Plots that join low down are much alike. This "
        "tree uses the Bray-Curtis distance, so its groups can differ from those of the last step.",
        "hierarchical clustering and its tree (linkage, dendrogram).",
        'chart = sdata.chart(table)\nchart.draw_cluster_tree(columns=plants, measure="bray-curtis", names="plot")\n'
        'chart.save("meadow_tree.png")'),
    # ---------------------------------------------------------------- 8.12 Places, directions and spread-out points
    "table.find_nearest_rows_to": Step(
        "The nearest stations to a place",
        "Which 3 stations are nearest to a boat at east 4000 and north 1000? The distance is in the units of the "
        "columns.",
        "a fast search for the nearest points (KDTree).",
        'nearest = table.find_nearest_rows_to({"east": 4000, "north": 1000}, how_many=3)\n'
        "nearest.show()"),
    "table.find_average_direction_of": Step(
        "The average direction",
        "Directions cannot be averaged as plain numbers: the average of 350 and 10 degrees is 0, north. full_turn=360 "
        "says the values are degrees.",
        "the circular mean (circmean).",
        'table.find_average_direction_of("current_direction", full_turn=360)'),
    "table.find_fence_around": Step(
        "The shortest fence around the stations",
        "The fence goes round all the stations by the shortest way. The answer gives its corners in order, its "
        "length and the area inside.",
        "the convex hull (ConvexHull).",
        'fence = table.find_fence_around(x="east", y="north")\n'
        "fence.show()"),
    "table.find_triangles_between_points": Step(
        "Join the stations into triangles",
        "This joins the stations into triangles with no station inside any triangle. There is one row for each "
        "triangle.",
        "Delaunay triangles (Delaunay).",
        'triangles = table.find_triangles_between_points(x="east", y="north")\ntriangles.count_rows()'),
    "table.find_regions_around_points": Step(
        "The region nearest each station",
        "Each station gets the region of sea that is nearer to it than to any other station.",
        "Voronoi regions (Voronoi).",
        'regions = table.find_regions_around_points(x="east", y="north")\nregions.show_first_rows(3)'),
    "sdata.make_spread_out_points": Step(
        "Points that spread out evenly",
        "Random points clump together and leave gaps. Sobol points fill the space evenly, which helps when you plan "
        "where to sample.",
        "quasi-random points (qmc.Sobol).",
        'points = sdata.make_spread_out_points("sobol", how_many=8, dimensions=2, between=[0, 1], with_seed=1)\n'
        "points.show()"),
    # ---------------------------------------------------------------- 8.13 Peaks, dips and spectra
    "table.find_each_peak_that": Step(
        "Find the peaks of a column",
        "A peak is a reading higher than both neighbours. is_at_least= sets the lowest height that counts, and "
        "apart= the shortest time between two peaks.",
        "finding peaks (find_peaks).",
        'table.find_each_peak_that("signal", sorted_by="time", is_at_least=2, apart=0.05)'),
    "nums.find_each_peak_that": Step(
        "Find the peaks of a list of numbers",
        "The same for a list of numbers. Here apart= counts readings, not seconds.",
        "finding peaks (find_peaks).",
        'signal = table.get_column("signal")\nsignal.find_each_peak_that(is_at_least=2, apart=10)'),
    "table.find_each_dip_that": Step(
        "Find the dips of a column",
        "A dip is a peak upside down: a reading lower than both neighbours. is_at_most= sets the highest value that "
        "counts.",
        "finding peaks in the values turned upside down (find_peaks).",
        'table.find_each_dip_that("signal", sorted_by="time", is_at_most=-1.5, apart=0.05)'),
    "nums.find_each_dip_that": Step(
        "Find the dips of a list of numbers",
        "The same for the list of numbers.",
        "finding peaks in the values turned upside down (find_peaks).",
        "signal.find_each_dip_that(is_at_most=-1.5, apart=10)"),
    "nums.find_spectrum": Step(
        "Which cycles the signal holds",
        "The spectrum shows how strong each repeating cycle is. The readings are 0.005 seconds apart, so the "
        "frequencies are in cycles per second.",
        "the power spectrum (periodogram).",
        "spectrum = signal.find_spectrum(time_step=0.005)\nspectrum.show_first_rows(5)"),
    "draw_spectrum": Step(
        "Draw the spectrum",
        "The chart shows the power of each frequency, and labels the 3 strongest peaks with their period.",
        "the power spectrum (periodogram), for the chart.",
        'chart = sdata.chart(table)\nchart.draw_spectrum("signal", sorted_by="time")\nchart.save("spectrum.png")'),
    "nums.remove_trend": Step(
        "Take away the trend",
        "remove_trend() takes away the best straight line, so only the ups and downs round it are left.",
        "removing a straight-line trend (detrend).",
        "signal.remove_trend()\nsignal.show_first_numbers(5)"),
    "nums.smooth": Step(
        "Smooth the numbers",
        "Each reading becomes the average of the 5 readings around it, so the noise shrinks. The first and last 2 "
        "readings have no full window, so they are empty.",
        "a moving average (uniform_filter1d).",
        "signal.smooth(window=5)\nsignal.show_first_numbers(5)"),
    # ---------------------------------------------------------------- 8.14 Filters and envelopes
    "sdata.frequency_filter": Step(
        "Look at a filter before you use it",
        "This makes a filter that keeps the cycles slower than 10 per second, before you use it on your readings. In "
        "the printed formula, dividing by z means one reading back. The answer also says the filter is stable: its "
        "output does not grow without end.",
        "designing a Butterworth filter (butter).",
        "sdata.frequency_filter(keep_below=10, time_step=0.005)"),
    "table.add_filtered_column": Step(
        "Add a filtered column",
        "This adds a copy of the signal with only its slow cycles, below 10 per second: a low-pass filter.",
        "filtering forwards and backwards (butter, sosfiltfilt).",
        'table.add_filtered_column("slow", from_column="signal", keep_below=10, sorted_by="time")\n'
        "table.show_first_rows(3)"),
    "nums.keep_each_frequency_that": Step(
        "Keep only the fast cycles",
        "is_above=10 keeps the cycles faster than 10 per second: a high-pass filter.",
        "filtering forwards and backwards (butter, sosfiltfilt).",
        'fast = table.get_column("signal")\nfast.keep_each_frequency_that(is_above=10, time_step=0.005)\n'
        "fast.show_first_numbers(3)"),
    "nums.remove_each_frequency_that": Step(
        "Remove one frequency",
        "The spectrum of program 13 showed cycles of 5, 20 and 50 per second. is_equal_to=50 removes the cycles "
        "at 50 per second, like an electric hum, and keeps the rest: a notch filter.",
        "a notch filter, run forwards and backwards (iirnotch, filtfilt).",
        'cleaned = table.get_column("signal")\ncleaned.remove_each_frequency_that(is_equal_to=50, time_step=0.005)\n'
        "cleaned.show_first_numbers(3)"),
    "nums.find_envelope": Step(
        "The envelope of the signal",
        "The envelope says how big the wave is at each moment, so it follows the outline of the ups and downs.",
        "the Hilbert transform (hilbert).",
        'signal = table.get_column("signal")\nenvelope = signal.find_envelope()\nenvelope.show_first_numbers(3)'),
    "table.add_envelope_column": Step(
        "Add the envelope as a column",
        "The same as a new column of the table.",
        "the Hilbert transform (hilbert).",
        'table.add_envelope_column("size", from_column="signal", sorted_by="time")\ntable.show_first_rows(3)'),
    "nums.find_coherence_with": Step(
        "How closely two recordings go together",
        "The coherence goes from 0 to 1 for each frequency. Near 1, the signal and the vibration move together at "
        "that frequency.",
        "the coherence (coherence).",
        'vibration = table.get_column("vibration")\ncoherence = signal.find_coherence_with(vibration, time_step=0.005)\n'
        "coherence.show_first_rows(5)"),
    "nums.find_phase_locking_to": Step(
        "Do events keep time with a cycle",
        "Here the events are the times of the peaks of the signal. The answer is near 1 when they come at the same "
        "point of every cycle of the period.",
        "the vector strength (vectorstrength).",
        'peaks = table.find_each_peak_that("signal", sorted_by="time", is_at_least=2)\n'
        'peak_times = peaks.get_column("time")\npeak_times.find_phase_locking_to(period=0.2)'),
    # ---------------------------------------------------------------- 8.15 Waves, windows and transforms
    "sdata.make_wave": Step(
        "Make a wave",
        "A sine wave of 5 cycles per second, 100 readings 0.01 seconds apart.",
        "making a wave (sin, square, chirp).",
        'wave = sdata.make_wave("sine", frequency=5, time_step=0.01, how_many=100)\nwave.show_first_numbers(5)'),
    "sdata.make_window_shape": Step(
        "The weights of a window",
        "A window is high in the middle and low at the ends. It is used to soften the ends of a piece of a recording.",
        "window weights (get_window).",
        'weights = sdata.make_window_shape("hann", how_many=8)\nweights.show()'),
    "nums.take_fourier_transform": Step(
        "The signal as a sum of waves",
        "The Fourier transform gives the size and the phase of each frequency in the signal.",
        "the fast Fourier transform (rfft).",
        'signal = table.get_column("signal")\nwaves = signal.take_fourier_transform(time_step=0.005)\n'
        "waves.show_first_rows(5)"),
    "sdata.find_inverse_fourier_transform": Step(
        "From the waves back to the readings",
        "The inverse transform adds the waves up again. The first readings are back, the same as in the table.",
        "the inverse fast Fourier transform (irfft).",
        "back = sdata.find_inverse_fourier_transform(waves)\nback.show_first_numbers(3)"),
    "nums.take_cosine_transform": Step(
        "The cosine transform",
        "The cosine transform writes the readings as a sum of cosine waves. The first numbers hold the slow "
        "changes.",
        "the discrete cosine transform (dct).",
        'cosines = table.get_column("signal")\ncosines.take_cosine_transform()\ncosines.show_first_numbers(5)'),
    "grid.take_fourier_transform": Step(
        "The Fourier transform of a grid",
        "A grid can be a sum of waves across its rows and its columns, as a picture. This small grid has a bump in "
        "the middle. Rounding to 3 decimals hides tiny leftovers of the sums.",
        "the two-way fast Fourier transform (rfft2).",
        "grid = sdata.number_grid([[1, 2, 1], [2, 4, 2], [1, 2, 1]])\ngrid_waves = grid.take_fourier_transform()\n"
        "grid_waves.round_numbers_in(3)\ngrid_waves.show()"),
    "grid.take_cosine_transform": Step(
        "The cosine transform of a grid",
        "The same with cosine waves, both ways, rounded to 3 decimals.",
        "the two-way discrete cosine transform (dctn).",
        "grid.take_cosine_transform()\ngrid.round_to(with_decimals=3)\ngrid.show_first_rows()"),
    "nums.deconvolve_by": Step(
        "Undo a convolution",
        "1, 4, 7, 6 is what you get when 1, 2 is convolved with 1, 2, 3. Deconvolving by 1, 2, 3 gives 1, 2 back.",
        "deconvolution (deconvolve).",
        "mixed = sdata.number_list([1, 4, 7, 6])\nmixed.deconvolve_by([1, 2, 3])\nmixed.show()"),
    "nums.change_time_step": Step(
        "Change the time between readings",
        "This keeps a reading every 0.02 seconds in place of every 0.005 seconds, with a filter first.",
        "resampling (resample).",
        "fewer = signal.change_time_step(to=0.02, time_step=0.005)\nfewer.count()"),
    # ---------------------------------------------------------------- 8.16 Systems: how they answer a push
    "sdata.system": Step(
        "Make a system",
        "A system turns an input into an output, as a car spring turns a bump into a bounce. Its formula is written "
        "in s.",
        "a linear system (lti).",
        'spring = sdata.system("1 / (s**2 + 2*s + 5)")'),
    "system.find_step_response": Step(
        "The answer to a step",
        "The input jumps from 0 to 1 and stays there. The output rises, swings a little and settles.",
        "the step response (step).",
        "spring.find_step_response(until=10)"),
    "system.find_impulse_response": Step(
        "The answer to a kick",
        "A short kick at time 0: the output starts at 0, swings up to its highest point after about half a second, "
        "and dies away.",
        "the impulse response (impulse).",
        "spring.find_impulse_response(until=10)"),
    "system.find_response_to": Step(
        "The answer to any input",
        "Here the input is a square wave that jumps between 1 and -1. The output follows it with a delay.",
        "simulating a system (lsim).",
        'push = sdata.make_wave("square", frequency=0.2, time_step=0.05, how_many=400)\n'
        "answer = spring.find_response_to(push)\nanswer.show_last_rows(3)"),
    "system.find_frequency_response": Step(
        "How much of each frequency gets through",
        "The gain says how much of each frequency passes, and the phase how much it is delayed.",
        "the frequency response (bode).",
        "bode = spring.find_frequency_response(between=[0.1, 100])\nbode.show_first_rows(3)"),
    "system.find_poles": Step(
        "The poles",
        "The poles are where the bottom of the formula is 0. They set how the system moves.",
        "the poles of a system (lti poles).",
        "spring.find_poles()"),
    "system.find_zeros": Step(
        "The zeros",
        "The zeros are where the top of the formula is 0. This formula has 1 on top, so it has none.",
        "the zeros of a system (lti zeros).",
        "spring.find_zeros()"),
    "system.check_if_stable": Step(
        "Check if the system settles",
        "A system is stable when every pole has a negative real part, so the output settles.",
        "checking the poles.",
        "spring.check_if_stable()"),
    "system.turn_into_steps": Step(
        "The system in steps of time",
        "A computer reads and acts in steps. This writes the same system in steps of 0.1 seconds, and its poles change with it.",
        "turning a system into discrete time (cont2discrete).",
        "in_steps = spring.turn_into_steps(time_step=0.1)\nin_steps.find_poles()"),
    "system.turn_into_table": Step(
        "The system as a table",
        'form="state space" gives the matrices of the system, one number in each row.',
        "the state-space form (tf2ss).",
        'spring.turn_into_table(form="state space")'),
    "system.move_poles_to": Step(
        "Move the poles",
        "Feedback can move the poles. Poles at -2 and -3 make a system that settles fast and does not swing.",
        "pole placement (place_poles).",
        "faster = spring.move_poles_to([-2, -3])\nfaster.find_poles()"),
    # ---------------------------------------------------------------- 8.17 Solving with a grid of numbers
    "grid.solve_for": Step(
        "Solve equations written as a grid",
        "Two apples and a pear cost 5, and an apple and three pears cost 10. solve_for() finds the price of each: "
        "the grid holds the left sides and the list the right sides.",
        "solving linear equations (solve).",
        "prices = sdata.number_grid([[2, 1], [1, 3]])\nprices.solve_for([5, 10])"),
    "grid.take_inverse": Step(
        "The inverse of a grid",
        "The inverse is the grid that multiplies this one to give 1s on the diagonal and 0s elsewhere.",
        "the matrix inverse (inv).",
        "inverse = prices.make_copy()\ninverse.take_inverse()\ninverse.show_first_rows()"),
    "grid.solve_for with_best_fit=": Step(
        "More equations than unknowns",
        "Three equations with two unknowns usually have no exact answer. with_best_fit=True gives the answer that "
        "comes closest.",
        "least squares (lstsq).",
        "tall = sdata.number_grid([[1, 1], [1, 2], [1, 3]])\ntall.solve_for([1, 2, 2], with_best_fit=True)"),
    "sdata.solve_matrix_equation": Step(
        "Solve a matrix equation",
        "Some equations have a whole grid as the unknown. This solves a Lyapunov equation, used to check that a "
        "system settles.",
        "the Lyapunov equation (solve_continuous_lyapunov).",
        'answer = sdata.solve_matrix_equation("lyapunov", a=[[-1, 0], [0, -2]], q=[[1, 0], [0, 1]])\n'
        "answer.show()"),
    "grid.find_eigenvalues": Step(
        "The eigenvalues",
        "The eigenvalues say how much the grid stretches its special directions.",
        "eigenvalues (eigvals).",
        "prices.find_eigenvalues()"),
    # ---------------------------------------------------------------- 8.18 Breaking a matrix down, matrix functions
    "grid.break_down": Step(
        "Break a grid down",
        'test_method="cholesky" writes the grid as a triangle grid times itself turned over.',
        "the Cholesky decomposition (cholesky).",
        'grid = sdata.number_grid([[4, 2], [2, 3]])\nparts = grid.break_down(test_method="cholesky")\n'
        'parts["U"].show_first_rows()'),
    "grid.find_null_space": Step(
        "The directions that become zero",
        "The second row of this grid is twice the first. So one direction is turned into zeros, and this finds it.",
        "the null space (null_space).",
        "flat = sdata.number_grid([[1, 2], [2, 4]])\nto_zero = flat.find_null_space()\nto_zero.show_first_rows()"),
    "grid.find_column_space": Step(
        "The directions the columns reach",
        "The columns of the same grid reach only one direction, and this finds it.",
        "the column space (orth).",
        "reached = flat.find_column_space()\nreached.show_first_rows()"),
    "grid.take_matrix_exp": Step(
        "The matrix exponential",
        "The grid holds the rates of moving between two states each day. Its matrix exponential gives the chances "
        "of being in each state after one day.",
        "the matrix exponential (expm).",
        "rates = sdata.number_grid([[-0.2, 0.2], [0.1, -0.1]])\nrates.take_matrix_exp()\nrates.show_first_rows()"),
    "grid.take_matrix_function": Step(
        "The square root of a grid",
        "The matrix square root, multiplied by itself as a matrix, gives the grid back.",
        "the matrix square root (sqrtm).",
        'root = grid.make_copy()\nroot.take_matrix_function("square root")\nroot.show_first_rows()'),
    "grid.find_best_rotation_to": Step(
        "The best rotation from one grid to another",
        "Three points, and the same points turned a quarter turn and moved a little. This finds the rotation "
        "that lines them up best.",
        "the orthogonal Procrustes problem (orthogonal_procrustes).",
        "points = sdata.number_grid([[1, 0], [0, 1], [1, 1]])\nturned = sdata.number_grid([[0, 1], [-1, 0], [-1, 1.2]])\n"
        "rotation = points.find_best_rotation_to(turned)\nrotation.show_first_rows()"),
    "grid.find_angles_to": Step(
        "The angles between two grids",
        "Each grid here has one column: one direction in space. The angle between the two directions is 45 "
        "degrees.",
        "the principal angles (subspace_angles).",
        "one_way = sdata.number_grid([[1], [0], [0]])\nother_way = sdata.number_grid([[1], [1], [0]])\n"
        "one_way.find_angles_to(other_way)"),
    # ---------------------------------------------------------------- 8.19 Grids as pictures: smoothing, edges, patches
    "grid.smooth": Step(
        "Smooth the picture",
        "This makes a grid of the heights, 15 by 15. Then each height becomes the average of the 3 by 3 cells round "
        "it, as when a picture is blurred.",
        "a moving average over the grid (uniform_filter).",
        'grid = table.get_column("height").make_number_grid(columns=15)\nsmooth = grid.make_copy()\n'
        "smooth.smooth(window=3)\nsmooth.show_first_rows(3)"),
    "grid.find_edges": Step(
        "Find the edges",
        "Each cell becomes the size of the change round it: big where the height changes fast, as on the sides of "
        "the hills, and 0 where it is flat.",
        "the Sobel edge filter (sobel).",
        "edges = grid.find_edges()\nedges.show_first_rows(3)"),
    "grid.find_each_patch_that": Step(
        "Find patches of high ground",
        "A patch is a group of touching cells that meet a condition. Here each patch is a hill above 100 metres.",
        "labelling touching cells (label).",
        "hills = grid.find_each_patch_that(is_above=100)\nhills.show()"),
    "grid.split_touching_patches": Step(
        "Split the land round starting points",
        "This word needs whole numbers from 0, so 6 is added to every height first. Then water rising from each "
        "starting point fills the low ground, and the border lies where two floods meet.",
        "the watershed (watershed_ift).",
        'levels = table.get_column("height")\nlevels.add(6)\nground = levels.make_number_grid(columns=15)\n'
        "patches = ground.split_touching_patches(starting_points=[[2, 2], [12, 12]])\npatches.show_first_rows(3)"),
    "grid.change_patch_shapes": Step(
        "Grow the land by one cell",
        "is_above=0 says the patches are land. grow makes each patch one cell bigger, and the grid becomes yes or no.",
        "binary dilation (binary_dilation).",
        'land = grid.make_copy()\nland.change_patch_shapes("grow", by=1, is_above=0)\nland.show_first_rows(3)'),
    # ---------------------------------------------------------------- 8.20 Grids as pictures: distances, resizing, moving
    "grid.find_distance_to_nearest": Step(
        "The distance to the nearest land",
        "This makes a grid of the heights. Then each cell gets its distance to the nearest land cell, counted in "
        "cells: 0 on land.",
        "the distance transform (distance_transform_edt).",
        'grid = table.get_column("height").make_number_grid(columns=15)\n'
        "distances = grid.find_distance_to_nearest(is_above=0)\ndistances.show_first_rows(3)"),
    "grid.change_size_to": Step(
        "Make the picture bigger",
        "The grid becomes 30 by 30, and the new cells are filled in from their neighbours.",
        "zooming a grid (zoom).",
        "bigger = grid.make_copy()\nbigger.change_size_to(rows=30, columns=30)\nbigger.find_shape()"),
    "grid.rotate": Step(
        "Turn the picture",
        "This turns the picture 15 degrees round its centre. Cells that come from outside the old grid are empty.",
        "rotating a grid (rotate).",
        "turned = grid.make_copy()\nturned.rotate(by_degrees=15)\nturned.show_first_rows(3)"),
    "grid.move_and_stretch_by": Step(
        "Move the picture",
        "shift= moves the picture: each cell takes the number from 2 columns further on.",
        "an affine transform (affine_transform).",
        "moved = grid.make_copy()\nmoved.move_and_stretch_by(shift=[0, 2])\nmoved.show_first_rows(3)"),
    "grid.convolve_with": Step(
        "Filter the picture with weights",
        "A small grid of weights slides over the picture. The weights add up to 1, so the heights are blurred but "
        'stay about as high as they were. keep="same" keeps the picture the same size.',
        "two-way convolution (convolve2d).",
        "blurred = grid.make_copy()\n"
        'blurred.convolve_with([[0, 0.125, 0], [0.125, 0.5, 0.125], [0, 0.125, 0]], keep="same")\n'
        "blurred.show_first_rows(3)"),
    "grid.find_envelope": Step(
        "The envelope of a picture",
        "The envelope follows the outline of the waves and ripples in a picture.",
        "the two-way Hilbert transform (hilbert2).",
        "outline = grid.find_envelope()\noutline.show_first_rows(3)"),
    # ---------------------------------------------------------------- 8.21 Blocks, chances and counting the ways
    "block.find_values_at": Step(
        "Values between the labels of a block",
        "This makes a block of the heights with the directions east and north. Then it estimates the height at a "
        "place between the labels.",
        "interpolation on a grid of labels (interpn).",
        'block = sdata.number_block(table, directions_named=["east", "north"], values="height")\n'
        "height = block.find_values_at(east=6.5, north=7.5)\n"
        "sdata.number_list([height]).show()"),
    "block.smooth": Step(
        "Smooth a block",
        "over= names the directions to smooth along. Each number becomes the average of the 3 by 3 numbers round it.",
        "a moving average over the block (uniform_filter).",
        'smooth = block.make_copy()\nsmooth.smooth(over=["east", "north"], window=3)\nsmooth.get_number_at(east=7, north=7)'),
    "block.change_size_to": Step(
        "Give a block a new size",
        "Each direction gets 29 places in place of 15, and the new numbers are filled in between.",
        "zooming a block (zoom).",
        "finer = block.make_copy()\nfiner.change_size_to(east=29, north=29)\nfiner.find_shape()"),
    "nums.turn_into_log_odds": Step(
        "Turn chances into log-odds",
        "A chance of 0.5 has log-odds 0. Chances above 0.5 have log-odds above 0.",
        "the logit (logit).",
        "chances = sdata.number_list([0.1, 0.5, 0.8])\nchances.turn_into_log_odds()\nchances.show()"),
    "nums.turn_into_chances": Step(
        "Turn log-odds back into chances",
        "turn_into_chances() takes the log-odds back to chances from 0 to 1.",
        "the logistic function (expit).",
        "chances.turn_into_chances()\nchances.show()"),
    "sdata.count_ways_to_choose": Step(
        "Count the ways to choose",
        "How many ways are there to choose 3 hill tops out of 10 for weather stations? The order does not matter.",
        "counting combinations (comb).",
        "sdata.count_ways_to_choose(3, out_of=10)"),
    "sdata.count_ways_to_order": Step(
        "Count the ways in order",
        "Now the order matters: the first station, the second and the third.",
        "counting permutations (perm).",
        "sdata.count_ways_to_order(3, out_of=10)"),

    # ---------------------------------------------------------------- 9.1 Explaining one column by others
    "table.explain": Step(
        "Explain one column by others",
        "explain() fits a model: the marks are explained by the hours of study and by breakfast. Each effect says "
        "how much higher or lower the marks are on average, with its interval and p-value. It does not show that "
        "study or breakfast causes the difference.",
        "a linear model by least squares (OLS), from a formula made by patsy.",
        'table.explain("marks", using=["hours", "breakfast"])'),
    "table.add_predicted_column": Step(
        "Add the marks the model expects",
        "This adds a column with the mark the model expects for each pupil, from their hours and breakfast.",
        "the fitted values of a linear model (OLS).",
        'table.add_predicted_column("marks", using=["hours", "breakfast"])\ntable.show_first_rows(3)'),
    "table.check_model_of": Step(
        "Check the model",
        "A model rests on a few rules: the leftovers are bell-shaped and have the same spread everywhere, and the "
        "rows do not depend on each other. The four pictures check the first two. The third is not met here, because "
        "pupils share schools; chapter 12 has models for that.",
        "the residuals and their checks (OLS influence).",
        'checks = table.check_model_of("marks", using=["hours", "breakfast"])\n'
        'checks.save("model_checks.png")'),
    "table.show_rows_that_pull_model": Step(
        "The rows that pull the model most",
        "Some pupils change the model more than others. This shows the rows that would move the effects most if "
        "they were left out.",
        "Cook's distance (OLSInfluence).",
        'table.show_rows_that_pull_model("marks", using=["hours", "breakfast"])'),
    "table.compare_models": Step(
        "Compare a smaller and a bigger model",
        "Does breakfast add anything once the hours are in the model? The test compares the model with hours only "
        "against the model with both.",
        "an F test of two nested models (anova_lm).",
        'table.compare_models("marks", using=["hours"], against=["hours", "breakfast"])'),
    # ---------------------------------------------------------------- 9.2 Pairs of groups, spreads, percents, distributions
    "table.compare_each_pair_of": Step(
        "Compare every pair of groups",
        "The pupils are in three classes: red, blue and green. This compares every pair of classes and corrects "
        "the p-values for making three comparisons.",
        "comparing every pair of groups, with a correction for many tests (multipletests).",
        'table.compare_each_pair_of("marks", for_each_group_in="class")'),
    "table.compare_spreads_of": Step(
        "Compare the spreads of groups",
        "Do the marks spread out more in one class than in another? This tests the spreads, not the averages.",
        "Levene's test of equal spreads.",
        'table.compare_spreads_of("marks", for_each_group_in="class")', who="SciPy"),
    "table.compare_percent_to": Step(
        "Compare a percent with a number",
        "Did really more or fewer than half of the pupils pass? The test counts each pupil on its own. Pupils of one "
        "school are alike, so the true interval is wider than the printed one.",
        "the exact binomial test (binomtest).",
        'table.compare_percent_to("passed", value="yes", percent=50)', who="SciPy"),
    "table.fit_distribution_to": Step(
        "Fit a distribution to a column",
        "This fits a gamma distribution to the hours of study. The fit is a distribution, so you can ask it "
        "chances, here the chance of more than 8 hours.",
        "fitting a distribution by maximum likelihood.",
        'fit = table.fit_distribution_to("hours", "gamma")\nfit.find_chance_that_value(is_above=8)'),
    "draw_share_tiles": Step(
        "Tiles that show two columns of kinds",
        "Each class is a column of tiles, as wide as its share of the pupils. Inside it, the tiles are as tall as "
        "the shares of pupils who passed and failed.",
        "a mosaic plot (mosaic).",
        'tiles = table.start_chart()\ntiles.draw_share_tiles(x="class", colour="passed")\ntiles.save("share_tiles.png")'),
    "table.find_likely_values_below_limit_of": Step(
        "Values reported only as below a limit",
        "A lab writes the detection limit when a reading is too small to measure, and this small made-up table marks "
        "those rows. The word reads likely values from a line through the measured ones. They are good for averages "
        "and spreads, not one by one: two of the three values marked below 1.0 come out above it.",
        "regression on order statistics (ROS).",
        'lab = sdata.table({"arsenic": [1.0, 1.0, 2.0, 3.1, 2.0, 5.2, 7.4, 1.0, 9.9, 4.3],\n'
        '                   "below_limit": [True, True, True, False, True, False, False, True, False, False]})\n'
        'likely = lab.find_likely_values_below_limit_of("arsenic", flagged_in="below_limit")\nlikely.show()'),
    # ---------------------------------------------------------------- 9.3 Risks, rates, agreement and many p-values
    "table.compare_risks": Step(
        "Compare risks between groups",
        "How much more often do patients in ward B catch an infection than in ward A? The answer gives the risk "
        "difference and the risk ratio.",
        "risks, their difference and their ratio (Table2x2).",
        'table.compare_risks("caught_infection", for_each_group_in="ward", against="ward A")'),
    "sdata.compare_risks": Step(
        "Compare risks from counts",
        "When you have only the counts: 20 of 60 people on a new medicine had the event, and 30 of 60 on the usual "
        "care.",
        "risks, their difference and their ratio from counts (Table2x2).",
        'sdata.compare_risks(events=[20, 30], out_of=[60, 60], names=["new", "usual"], against="usual")'),
    "table.find_rate_of": Step(
        "A rate per 1000 days",
        "This gives the infections per 1000 patient days in each ward, with an exact interval.",
        "exact intervals of a rate (confint_poisson).",
        'table.find_rate_of("infections", time="patient_days", for_each_group_in="ward")'),
    "table.compare_to_truth": Step(
        "How well a test finds the truth",
        "The rapid test says positive or negative; infected says what was really there. This gives the share of "
        "infections the test finds and the share of the others it clears.",
        "sensitivity, specificity and their intervals (proportion_confint).",
        'table.compare_to_truth("rapid_test", truth="infected")'),
    "table.find_agreement_between": Step(
        "Do two raters agree",
        "A nurse and a doctor rated each patient as mild, moderate or severe. Cohen's kappa says how much they agree "
        "beyond what chance would give. It counts mild against moderate as much a miss as mild against severe.",
        "Cohen's kappa (cohens_kappa).",
        'table.find_agreement_between("nurse_rating", "doctor_rating")'),
    "table.add_adjusted_p_value_column": Step(
        "Adjust p-values for many tests",
        "This tests the correlation of every pair of four columns, one row per pair. The more tests you run, the "
        "more likely one looks real by chance, so the adjusted p-values allow for that.",
        "adjusting p-values (multipletests).",
        'pairs = table.find_correlation_between("crp", "procalcitonin", "pain_week_0", "patient_days", show="each pair")\n'
        'pairs.add_adjusted_p_value_column("p_adjusted", test_method="benjamini-hochberg")\npairs.show()'),
    "table.check_random_order": Step(
        "Do the values come in a random order",
        "Each CRP value is above or below the median. Too few runs on one side means clumps, too many means the "
        "values flip back and forth.",
        "the runs test (runstest_1samp).",
        'table.check_random_order("crp")'),
    # ---------------------------------------------------------------- 9.4 Survival
    "table.find_survival_over_time": Step(
        "Survival curves",
        "This gives the share of patients still alive over time, in each group, with the median time.",
        "the Kaplan-Meier estimate (SurvfuncRight).",
        'table.find_survival_over_time(time="days", event="died", for_each_group_in="treatment")'),
    "table.find_survival_over_time at_time_points=": Step(
        "Survival at chosen times",
        "at_time_points= gives the share still alive after one year and after two years.",
        "reading the Kaplan-Meier curve at chosen times.",
        'table.find_survival_over_time(time="days", event="died", for_each_group_in="treatment", '
        "at_time_points=[365, 730])"),
    "table.compare_survival": Step(
        "Compare survival between groups",
        "Do patients on the new medicine live longer? The log-rank test compares the two curves.",
        "the log-rank test (survdiff).",
        'table.compare_survival(time="days", event="died", for_each_group_in="treatment")'),
    "table.compare_survival allowing_for=": Step(
        "Compare survival within age groups",
        "Older patients die sooner. This first sorts the patients into two age groups, then compares the treatments "
        "inside each age group.",
        "the stratified log-rank test (survdiff with strata).",
        'table.add_group_column("age_group", from_column="age", cut_at=[70], names=["up to 70", "over 70"])\n'
        'table.compare_survival(time="days", event="died", for_each_group_in="treatment", allowing_for="age_group")'),
    "table.explain_survival": Step(
        "Which columns go with a higher risk",
        "The Cox model gives a hazard ratio for each column: above 1 means a higher risk of dying at any moment.",
        "the Cox proportional hazards model (PHReg).",
        'table.explain_survival(time="days", event="died", using=["treatment", "age"])'),
    # ---------------------------------------------------------------- 9.5 Time series
    "table.add_trend_and_season": Step(
        "Split into trend and season",
        "The visitors of each museum are split into a slow trend, a season that repeats every year, and the rest.",
        "a seasonal and trend split by loess (STL).",
        'table.add_trend_and_season("visitors", sorted_by="month", repeats_every="year", for_each_group_in="museum")\n'
        "table.show_first_rows(3)"),
    "table.find_autocorrelation_of": Step(
        "How much a column is like itself months back",
        "A pattern that repeats every year shows as a high correlation 12 months back. The answer is a table with "
        "one row for each number of months; this shows the row for 12.",
        "the autocorrelation (acf).",
        'alike = table.find_autocorrelation_of("visitors", sorted_by="month", rows_back=24, '
        'for_each_group_in="museum")\n'
        'alike.keep_rows_where("rows back", is_equal_to=12)\n'
        'alike.keep_columns("museum", "rows back", "correlation")\n'
        "alike.show()"),
    "table.forecast": Step(
        "Forecast two museums together",
        "First each museum gets a column of its own visitors, one row for each month. Then the two are forecast "
        "together for the next 12 months: each forecast uses the last 12 months of both.",
        "a vector autoregression (VAR).",
        'museums = table.make_copy()\nmuseums.keep_columns("month", "museum", "visitors")\n'
        'museums.spread_into_columns(names_from="museum", values_from="visitors")\n'
        'together = museums.forecast(["Harbour Museum", "Hill Gallery"], sorted_by="month", rows_back=12, steps_ahead=12)\n'
        "together.show_first_rows(3)"),
    'table.forecast show="what helps predict"': Step(
        "Does one museum help to forecast the other",
        "Two museums with the same busy months seem to predict each other. So each number first becomes the change "
        "from the same month a year before, which takes out the season and the steady growth. Then the test asks "
        "whether the past of one museum still helps to forecast the other, beyond its own past.",
        "the Granger causality test (grangercausalitytests).",
        "changes = table.make_copy()\n"
        'changes.add_change_column("change", from_column="visitors", rows_back=12, for_each_group_in="museum")\n'
        'changes.keep_columns("month", "museum", "change")\n'
        'changes.spread_into_columns(names_from="museum", values_from="change")\n'
        'changes.remove_rows_with_empty_cells_in("Harbour Museum")\n'
        'changes.forecast(["Harbour Museum", "Hill Gallery"], sorted_by="month", rows_back=12, show="what helps '
        'predict")'),
    "nums.find_autocorrelation": Step(
        "The same for a list of numbers",
        "This keeps one museum and takes its visitors as a list of numbers, in month order.",
        "the autocorrelation (acf).",
        'table.keep_rows_where("museum", is_equal_to="Harbour Museum")\nharbour = table.get_column("visitors")\n'
        "harbour.find_autocorrelation(rows_back=12)"),
    # ---------------------------------------------------------------- 9.6 Principal components, and how many you need
    "table.add_principal_components": Step(
        "Add principal components",
        "Ten plant counts are many columns to look at. The first two principal components put a little less than "
        "half of their spread (45.1 %) into two new columns, PC1 and PC2.",
        "principal component analysis (PCA).",
        'plants = ["clover", "daisy", "buttercup", "dandelion", "nettle", "thistle", "moss", "fern", "orchid", "yarrow"]\n'
        "table.add_principal_components(columns=plants, how_many=2)\ntable.show_first_rows(3)"),
    "table.find_principal_components_of": Step(
        "How much each component holds",
        "This gives one row for each component, with the share of the spread it holds. The full answer also has the "
        "weight of each plant.",
        "principal component analysis (PCA).",
        "parts = table.find_principal_components_of(columns=plants)\n"
        'parts.keep_columns("component", "spread explained (%)", "cumulative (%)")\n'
        "parts.show()"),
    "sdata.find_how_many_needed": Step(
        "How many do I need",
        "Before a study: how many in each group are needed to find a medium difference (an effect size of 0.5)?",
        "the sample size for a t-test (TTestIndPower).",
        "sdata.find_how_many_needed(effect_size=0.5)"),
    "sdata.find_chance_of_finding": Step(
        "The chance of finding a difference",
        "With only 30 in each group, what chance does the study have to find that difference?",
        "the power of a t-test (TTestIndPower).",
        "sdata.find_chance_of_finding(effect_size=0.5, values_per_group=30)"),
    # ---------------------------------------------------------------- 10.1 A formula and its parts
    "sdata.formula": Step(
        "Make a formula",
        "A formula keeps its letters and works exactly. Write it as you would on paper, with ** for powers.",
        "a symbolic expression (sympify).",
        'formula = sdata.formula("(x + 2)**2 - 4")'),
    "f.find_value_at": Step(
        "The value at a number",
        "When x is 3, the formula is 21.",
        "putting a number in for a letter (subs, evalf).",
        "formula.find_value_at(x=3)"),
    "f.put_in": Step(
        "Put in another formula",
        "put_in() puts y + 1 in place of x, and gives a new formula.",
        "putting a formula in for a letter (subs).",
        'formula.put_in(x="y + 1")'),
    "f.show_as_decimal": Step(
        "Many digits of a number",
        "The square root of 2 has no end of digits. This shows the first 30.",
        "working out a number to many digits (evalf).",
        'root_two = sdata.formula("sqrt(2)")\nroot_two.show_as_decimal(how_many_digits=30)'),
    "f.show_as_latex": Step(
        "The formula as LaTeX",
        "LaTeX is how papers write maths. You can paste this line into a paper.",
        "writing LaTeX (latex).",
        "formula.show_as_latex()"),
    "f.list_terms": Step(
        "The terms of a sequence",
        "n squared for n from 1 to 5 gives 1, 4, 9, 16 and 25.",
        "the terms of a sequence (sequence).",
        'squares = sdata.formula("n**2")\nsquares.list_terms(between=[1, 5])'),
    "f.find_degree": Step(
        "The highest power",
        "The degree is the highest power of x once the brackets are multiplied out: here 2.",
        "the degree of a polynomial (degree).",
        "formula.find_degree()"),
    "f.show_as_tree": Step(
        "The formula as a tree",
        "A formula is built from parts inside parts. The tree shows each part on its own line.",
        "the tree of an expression (print_tree).",
        "formula.show_as_tree()"),
    "f.show_as_code": Step(
        "The formula as code of another language",
        "This writes the formula in R. Other languages, such as C and Julia, work the same way.",
        "writing code from an expression (rcode).",
        'formula.show_as_code("r")'),
    "f.as_sympy": Step(
        "The SymPy formula itself",
        "as_sympy() hands you the SymPy expression behind the formula, for SymPy's own words outside this book.",
        "the SymPy expression.",
        "expression = formula.as_sympy()"),
    "f.undo": Step(
        "Take a step back",
        "turn_into_sum() multiplies out the brackets, as the next program shows. undo() takes that step back.",
        "simplydata's own memory of the steps.",
        "formula.turn_into_sum()\nformula.undo()",
        own=True),
    "f.redo": Step(
        "Put the step back",
        "redo() puts back the step that undo() took back.",
        "simplydata's own memory of the steps.",
        "formula.redo()",
        own=True),
    # ---------------------------------------------------------------- 10.2 Making a formula simpler
    "f.make_simpler": Step(
        "Make a formula simpler",
        "x squared minus 1, over x minus 1, is simply x plus 1.",
        "simplifying (simplify).",
        'fraction = sdata.formula("(x**2 - 1) / (x - 1)")\nfraction.make_simpler()'),
    "f.turn_into_sum": Step(
        "Multiply out the brackets",
        "turn_into_sum() multiplies out the brackets, so the formula becomes a sum of terms.",
        "expanding (expand).",
        'square = sdata.formula("(x + 2)**2 - 4")\nsquare.turn_into_sum()'),
    "f.turn_into_product": Step(
        "Write it as a product",
        "turn_into_product() goes the other way: it finds the factors.",
        "factoring (factor).",
        "square.turn_into_product()"),
    "f.group_by_powers_of": Step(
        "Gather the terms by powers of x",
        "The terms with x squared go together, and so do the terms with x.",
        "collecting terms (collect).",
        'mixed = sdata.formula("a*x**2 + b*x**2 + a*x - x")\nmixed.group_by_powers_of("x")'),
    "f.turn_into_partial_fractions": Step(
        "Split into simple fractions",
        "A fraction with a product at the bottom can be split into a sum of simpler fractions.",
        "partial fractions (apart).",
        'parts = sdata.formula("(3*x + 5) / ((x + 1)*(x + 2))")\nparts.turn_into_partial_fractions()'),
    "f.turn_into_one_fraction": Step(
        "Put it back over one fraction",
        "turn_into_one_fraction() adds the fractions up again, over one bottom.",
        "putting fractions together (together).",
        "parts.turn_into_one_fraction()"),
    "f.split_into_top_and_bottom": Step(
        "The top and the bottom",
        "This gives the top and the bottom of the fraction as two formulas.",
        "splitting a fraction (fraction).",
        "parts.split_into_top_and_bottom()"),
    "f.find_repeated_parts": Step(
        "Parts that repeat",
        "x + 1 comes twice in this formula. The word gives it a short name, so it is worked out only once.",
        "common subexpression elimination (cse).",
        'repeats = sdata.formula("(x + 1)**2 + sin(x + 1)")\nrepeats.find_repeated_parts()'),
    "f.divide_by": Step(
        "Divide one polynomial by another",
        "This divides by x - 1 and gives the quotient and the remainder, as in long division.",
        "polynomial division (div).",
        'cubic = sdata.formula("x**3 - 2*x + 5")\ncubic.divide_by("x - 1")'),
    "f.find_common_factor_with": Step(
        "The greatest common factor",
        "Both formulas can be divided by x + 1.",
        "the greatest common divisor of polynomials (gcd).",
        'full_square = sdata.formula("x**2 + 2*x + 1")\nfull_square.find_common_factor_with("x**2 - 1")'),
    "f.find_common_multiple_with": Step(
        "The least common multiple",
        "The smallest formula that both formulas divide into.",
        "the least common multiple of polynomials (lcm).",
        'full_square.find_common_multiple_with("x**2 - 1")'),
    # ---------------------------------------------------------------- 10.3 Slopes, areas and limits
    "f.find_slope_formula": Step(
        "The formula of the slope",
        "The slope of x cubed minus 3x is 3x squared minus 3, as a new formula.",
        "differentiating (diff).",
        'curve = sdata.formula("x**3 - 3*x")\ncurve.find_slope_formula()'),
    "f.find_area_formula": Step(
        "The formula of the area",
        "The area formula goes the other way: its slope is the curve again. You may add any constant to it.",
        "integrating (integrate).",
        "curve.find_area_formula()"),
    "f.find_limit_as": Step(
        "A limit",
        "sin(x) / x has no value at 0, but it comes closer and closer to 1 as x goes to 0.",
        "limits (limit).",
        'ratio = sdata.formula("sin(x) / x")\nratio.find_limit_as("x", goes_to=0)'),
    "f.find_taylor_series": Step(
        "The Taylor series",
        "Near 0, exp(x) is close to a sum of powers of x. This keeps the powers up to 4.",
        "the Taylor series (series).",
        'growth = sdata.formula("exp(x)")\ngrowth.find_taylor_series(around=0, up_to_power=4)'),
    "f.find_turning_points": Step(
        "The turning points",
        "Where the slope is 0, the curve can turn, or only be flat for a moment. This curve turns twice: at -1 it is "
        "higher than just beside it, and at 1 it is lower.",
        "stationary points (stationary_points).",
        "curve.find_turning_points()"),
    "f.find_where_undefined": Step(
        "Where the formula has no value",
        "1 / (x**2 - 1) divides by 0 at -1 and 1.",
        "singularities (singularities).",
        'broken = sdata.formula("1/(x**2 - 1)")\nbroken.find_where_undefined()'),
    "f.find_area_along_path": Step(
        "The area along a path",
        "The formula is added up along a circle, each bit of the path times its length.",
        "a line integral (integrate along a path).",
        'bowl = sdata.formula("x**2 + y**2")\nbowl.find_area_along_path(path="x = cos(t), y = sin(t)", between=[0, "2*pi"])'),
    "f.find_length_of_curve": Step(
        "The length of a curve",
        "How long is the curve y = x**2 from x = 0 to x = 1, as a piece of string laid along it would measure?",
        "an arc length (line_integrate of 1 along a Curve).",
        'bowl = sdata.formula("x**2")\nbowl.find_length_of_curve(between=[0, 1])'),
    "f.find_hessian": Step(
        "The grid of second slopes",
        "With two letters there are four second slopes. The Hessian puts them in a grid.",
        "the Hessian (hessian).",
        'surface = sdata.formula("x**2*y + y**3")\nsurface.find_hessian()'),
    "f.find_wronskian": Step(
        "The Wronskian",
        "The Wronskian of exp(x) and exp(2*x) is never 0, so neither is a multiple of the other.",
        "the Wronskian (wronskian).",
        'first = sdata.formula("exp(x)")\nfirst.find_wronskian(["exp(2*x)"])'),
    # ---------------------------------------------------------------- 10.4 Roots, facts and checks
    "f.find_roots": Step(
        "The roots of a polynomial",
        "The roots are where the polynomial is 0, exactly and as decimals.",
        "the roots of a polynomial (roots).",
        'cubic = sdata.formula("x**3 - 2*x**2 - x + 2")\ncubic.find_roots()'),
    "sdata.check_solution": Step(
        "Check a solution",
        "Is y = 3 exp(x) a solution of dy/dx = y? Put in, it leaves 0, so the answer is True.",
        "checking the solution of a differential equation (checkodesol).",
        'sdata.check_solution("dy/dx = y", "y = 3*exp(x)")'),
    "f.find_fact": Step(
        "A fact of a polynomial",
        "The discriminant says how many real roots a quadratic has: above 0 means two.",
        "the discriminant (discriminant).",
        'quadratic = sdata.formula("x**2 - 3*x + 1")\nquadratic.find_fact("discriminant")'),
    "f.check_if_always": Step(
        "Check if a formula is always rising",
        "x cubed never goes down between -1 and 1, even though it is flat at 0.",
        "checking where a function rises (is_increasing).",
        'cube = sdata.formula("x**3")\ncube.check_if_always("rising", between=[-1, 1])'),
    "f.find_period": Step(
        "How often it repeats",
        "sin(2x) repeats every pi.",
        "the period (periodicity).",
        'wave = sdata.formula("sin(2*x)")\nwave.find_period()'),
    "f.find_fourier_series": Step(
        "The Fourier series",
        "Between -pi and pi, the straight line x is close to a sum of sine waves. This gives the first three.",
        "the Fourier series (fourier_series).",
        'line = sdata.formula("x")\nline.find_fourier_series(between=["-pi", "pi"])'),
    "f.find_residue_at": Step(
        "The residue at a point",
        "The residue is the number in front of 1/x near 0. It is used to find areas in complex maths.",
        "the residue (residue).",
        'pole = sdata.formula("exp(x)/x**3")\npole.find_residue_at(0)'),
    "f.take_transform": Step(
        "The Laplace transform",
        "The Laplace transform of exp(-2t) is 1 / (s + 2), the form used for systems in program 16 of SciPy.",
        "the Laplace transform (laplace_transform).",
        'decay = sdata.formula("exp(-2*t)")\ndecay.take_transform("laplace")'),
    # ---------------------------------------------------------------- 10.5 Exact sums, paths and counting
    "sdata.find_sum_of_series": Step(
        "The sum of a series",
        "1 + 1/4 + 1/9 + ... adds up to exactly pi squared over 6.",
        "exact sums (summation).",
        'sdata.find_sum_of_series("1/k**2", between=[1, "infinity"])'),
    "sdata.find_product_of_series": Step(
        "The product of a series",
        "1/2 times 2/3 times 3/4 and so on up to n, as a formula of n. make_simpler() then writes it as 1 / (n + 1).",
        "exact products (product).",
        'product = sdata.find_product_of_series("k/(k + 1)", between=[1, "n"])\n'
        'product.make_simpler(by="gamma functions")'),
    "sdata.find_path_over_time": Step(
        "A path from how fast it changes",
        "A population grows fast at first and slows near 1000, the most the place can hold. at_start= gives the "
        "start and known= the growth rate and the limit.",
        "reading the equation (sympify); the path is worked out step by step by SciPy (solve_ivp).",
        'growth = sdata.find_path_over_time("dN/dt = r * N * (1 - N / K)", at_start={"N": 10}, between=[0, 50],\n'
        '                                   known={"r": 0.3, "K": 1000}, time_step=0.5)\ngrowth.show_last_rows(3)'),
    "sdata.list_ways_to_choose": Step(
        "List the ways to choose",
        "Every way to choose 2 of 4 people for a team, when the order does not matter.",
        "listing subsets (subsets).",
        'teams = sdata.list_ways_to_choose(2, out_of=["Ana", "Ben", "Chen", "Dina"])\nteams.show()'),
    'sdata.list_ways_to_choose how_many="all sizes"': Step(
        "Every size at once",
        "Every team that can be made from 3 people, from nobody to all three: 8 ways, the smallest first.",
        "the power set (subsets for each size).",
        'teams = sdata.list_ways_to_choose(how_many="all sizes", out_of=["Ana", "Ben", "Chen"])\nteams.show()'),
    'sdata.count_ways_to_choose how_many="all sizes"': Step(
        "Count every size at once",
        "With 10 toppings, how many different pizzas can be made, from none to all ten? 2 to the power 10.",
        "counting the power set (2**n).",
        'sdata.count_ways_to_choose(how_many="all sizes", out_of=10)'),
    "sdata.list_ways_to_order": Step(
        "List the ways in order",
        "Every way to give a first and a second prize to 2 of 3 people.",
        "listing ordered choices (variations).",
        'prizes = sdata.list_ways_to_order(2, out_of=["Ana", "Ben", "Chen"])\nprizes.show()'),
    # ---------------------------------------------------------------- 10.6 Exact fractions and whole numbers
    "nums.show_as_fraction": Step(
        "Show numbers as fractions",
        "0.25 is 1/4 and 0.125 is 1/8. The numbers themselves do not change.",
        "turning decimals into exact fractions (nsimplify).",
        "shares = sdata.number_list([0.25, 0.5, 0.125])\nshares.show_as_fraction()"),
    "nums.check_if_prime": Step(
        "Check which numbers are prime",
        "A prime can be divided only by 1 and itself. 561 looks prime but is 3 times 11 times 17.",
        "testing for primes (isprime).",
        "numbers = sdata.number_list([2, 9, 11, 561])\nnumbers.check_if_prime()"),
    "nums.find_prime_factors": Step(
        "The prime factors",
        "360 is 2 times 2 times 2, times 3 times 3, times 5.",
        "factoring whole numbers (factorint).",
        "whole = sdata.number_list([12, 35, 360])\nwhole.find_prime_factors()"),
    "nums.find_prime_factors show=": Step(
        "Each prime once",
        'show="different primes" lists each prime once, without how many times it divides the number.',
        "the different prime factors (primefactors).",
        'whole.find_prime_factors(show="different primes")'),
    "nums.find_number_fact": Step(
        "A fact of whole numbers",
        "The divisors of 28 add up to 28 without the number itself, so 28 is a perfect number.",
        "number theory (divisors).",
        'perfect = sdata.number_list([12, 28])\nperfect.find_number_fact("divisors")'),
    "nums.change_unit": Step(
        "Change miles into kilometres, exactly",
        "SymPy knows that a mile is exactly 1.609344 km, so 26.2 miles are exactly 42.1648128 km. A marathon is "
        "42.195 km, so 26.2 miles is a rounded number.",
        "changing units with the exact factor (convert_to).",
        "race = sdata.number_list([1, 13.1, 26.2])\n"
        'race.change_unit(to="km", recorded_in="miles")\n'
        "race.show()"),
    # ---------------------------------------------------------------- 10.7 Exact grids
    "grid.check_if_grid_is": Step(
        "Check what kind of grid it is",
        "A symmetric grid is the same when its rows become its columns.",
        "checking a matrix for symmetry.",
        "grid = sdata.number_grid([[2, 1], [1, 2]])\ngrid.check_if_grid_is(\"symmetric\")", who="SciPy"),
    "grid.find_staircase_form": Step(
        "The staircase form",
        "Row steps leave zeros below the first number of each row, like a staircase.",
        "the row echelon form (echelon_form).",
        "wide = sdata.number_grid([[1, 2, 3], [4, 5, 6]])\nwide.find_staircase_form()"),
    "grid.find_permanent": Step(
        "The permanent",
        "The permanent is the determinant with every sign a plus: 1 times 4 plus 2 times 3.",
        "the permanent (per).",
        "square = sdata.number_grid([[1, 2], [3, 4]])\nsquare.find_permanent()"),
    "grid.make_columns_orthogonal": Step(
        "Columns at right angles",
        "Gram-Schmidt takes from each column the part along the columns before it, so the columns end up at right "
        "angles.",
        "Gram-Schmidt (GramSchmidt).",
        "columns = sdata.number_grid([[1, 1], [1, 0]])\ncolumns.make_columns_orthogonal()"),
    "grid.find_fact": Step(
        "A fact of a grid",
        "The adjugate is the grid that, times the first grid, gives the determinant on the diagonal.",
        "the adjugate (adjugate).",
        'grid.find_fact("adjugate")'),
    # ================================================================ the R chapters
    # ---------------------------------------------------------------- 11.1 Pairs and effect sizes
    "doc:effect sizes with intervals (Hedges' g, omega-squared, Cramer's V) - effectsize": Step(
        "How big is the difference, with an interval",
        "A p-value says how often a difference this big or bigger would turn up if the wards were truly "
        "alike, not how big the difference is. Next to the test, R adds Hedges' g: the difference between the two "
        "wards in standard deviations, with its 95 % interval.",
        "effect sizes with their intervals (hedges_g, omega_squared, cramers_v).",
        'table.compare_averages_of("crp", for_each_group_in="ward")',
        who="R (effectsize)"),
    'table.compare_each_pair_of test_method="games-howell"': Step(
        "Compare every pair of groups when the spreads differ",
        "The three age groups are compared two at a time. Games-Howell's test does not need the groups to have the "
        "same spread.",
        "pair tests after an ANOVA (games_howell_test).",
        'table.compare_each_pair_of("crp", for_each_group_in="age_group", test_method="games-howell")',
        who="R (rstatix)"),
    'table.compare_each_pair_of test_method="scheffe"': Step(
        "The same pairs with Scheffe's test",
        "Scheffe's test is more cautious: its intervals hold for any comparison of the averages, not only the "
        "pairs, so they are wider.",
        "Scheffe's pair test after an ANOVA (ScheffeTest).",
        'table.compare_each_pair_of("crp", for_each_group_in="age_group", test_method="scheffe")',
        who="R (DescTools)"),
    'table.compare_each_pair_of test_method="lsd"': Step(
        "The same pairs, not adjusted",
        "Fisher's least significant difference runs a t-test on each pair and does not adjust the p-values for "
        "the number of pairs. The answer says so.",
        "Fisher's LSD after an ANOVA (PostHocTest).",
        'table.compare_each_pair_of("crp", for_each_group_in="age_group", test_method="lsd")',
        who="R (DescTools)"),
    'table.compare_each_pair_of test_method="dunn"': Step(
        "The same pairs by ranks",
        "Dunn's test compares the pairs on the ranks of all the groups together, the usual follow-up to a "
        "Kruskal-Wallis test, with Holm's correction.",
        "Dunn's pair test after a rank test (dunnTest, then p.adjust).",
        'table.compare_each_pair_of("crp", for_each_group_in="age_group", test_method="dunn")',
        who="R (FSA)"),
    'table.compare_each_pair_of show="letters"': Step(
        "Letters for groups that are not clearly different",
        "Instead of a row for each pair, each group gets letters. Groups that share a letter are not clearly "
        "different; that does not show that they are the same.",
        "a compact letter display (multcompLetters).",
        'table.compare_each_pair_of("crp", for_each_group_in="age_group", show="letters")',
        who="R (multcompView)"),
    'table.compare_spreads_of test_method="f"': Step(
        "Compare the spreads of two wards",
        "The F test divides the variance of one ward by that of the other and gives an interval for the ratio. It "
        "needs bell-shaped values, so it looks at the blood pressures of device A and not at CRP, which has a long "
        "tail.",
        "the F test of two variances (var.test).",
        'table.compare_spreads_of("device_a", for_each_group_in="ward", test_method="f")',
        who="R (stats)"),
    'table.compare_spreads_of test_method="ansari"': Step(
        "Compare the spreads by ranks",
        "The Ansari-Bradley test needs no bell shape, only two groups with about the same middle. It scores each "
        "value by how near it lies to an end of the queue of both wards. With tied values SciPy's p-value differs "
        "from R's, so simplydata then runs R itself.",
        "the Ansari-Bradley test with tied values (ansari.test).",
        'table.compare_spreads_of("device_a", for_each_group_in="ward", test_method="ansari")',
        who="R (stats)"),
    "table.compare_matched_columns": Step(
        "Compare three columns of the same patients",
        "Each patient gave a pain score in week 0, week 4 and week 8. Friedman's test compares the three weeks "
        "patient by patient, and Kendall's W says how alike the patients rank the weeks.",
        "Friedman's test with Kendall's W and its interval (friedman.test, kendalls_w).",
        'table.compare_matched_columns("pain_week_0", "pain_week_4", "pain_week_8")',
        who="R (effectsize)"),
    'table.compare_each_pair_of matched_by=, test_method="nemenyi"': Step(
        "Which weeks differ, patient by patient",
        "First the three week columns go into one column, one row per patient and week. Then Nemenyi's test "
        "compares each pair of weeks, matched by patient.",
        "Nemenyi's pair test after Friedman's test (frdAllPairsNemenyiTest).",
        'table.gather_into_rows(["pain_week_0", "pain_week_4", "pain_week_8"], names_to="week", values_to="pain")\n'
        'table.compare_each_pair_of("pain", for_each_group_in="week", matched_by="patient", test_method="nemenyi")',
        who="R (PMCMRplus)"),
    'table.compare_each_pair_of matched_by=, test_method="conover"': Step(
        "The same pairs with Conover's test",
        "Conover's test asks the same question as Nemenyi's and often finds a difference more easily.",
        "Conover's pair test after Friedman's test (frdAllPairsConoverTest).",
        'table.compare_each_pair_of("pain", for_each_group_in="week", matched_by="patient", test_method="conover")',
        who="R (PMCMRplus)"),
    'table.compare_averages_of based_on="trimmed averages"': Step(
        "Compare groups on trimmed averages",
        "A few very high values can hide a difference. This sets aside the lowest and highest 20 % of each age "
        "group and compares the averages of the rest.",
        "Wilcox's ANOVA on trimmed averages (t1way).",
        'table.compare_averages_of("crp", for_each_group_in="age_group", based_on="trimmed averages")',
        who="R (WRS2)"),
    'table.compare_each_pair_of based_on="trimmed averages"': Step(
        "Every pair on trimmed averages",
        "The same trimmed averages, two age groups at a time, with intervals that hold for all the pairs at once. "
        "The p-values are adjusted by Hochberg's method, and the answer says so.",
        "pair tests of trimmed averages (lincon).",
        'table.compare_each_pair_of("crp", for_each_group_in="age_group", based_on="trimmed averages")',
        who="R (WRS2)"),
    'table.compare_before_and_after based_on="trimmed averages"': Step(
        "Before and after on trimmed averages",
        "Pain is measured twice in the same patients. Yuen's paired test compares the trimmed averages of the two "
        "weeks, row by row.",
        "Yuen's paired test (yuend).",
        'table.compare_before_and_after("pain_week_0", "pain_week_4", based_on="trimmed averages")',
        who="R (WRS2)"),
    # ---------------------------------------------------------------- 11.2 Exact tests, shapes and outliers
    "sdata.compare_averages": Step(
        "Compare two averages when you only have the summary",
        "A paper gives only the average, the standard deviation and the count of each group. That is enough for "
        "Welch's t-test and the interval of the difference.",
        "a t-test from summary numbers (tsum.test).",
        "sdata.compare_averages(averages=[63.2, 68.9], standard_deviations=[8.1, 9.0], counts=[20, 22])",
        who="R (BSDA)"),
    'table.compare_counts_of test_method="barnard"': Step(
        "An exact test of a two-by-two table",
        "Barnard's test asks whether infections are more common in one ward. It is exact like Fisher's test, and "
        "often finds a real difference more easily. Choose one test before you look: to run several and keep the "
        "smallest p-value is not fair.",
        "Barnard's unconditional exact test (exact.test).",
        'table.compare_counts_of("infected", for_each_group_in="ward", test_method="barnard")',
        who="R (Exact)"),
    'table.compare_counts_of test_method="boschloo"': Step(
        "The same table with Boschloo's test",
        "Boschloo's test is another exact test of a two-by-two table. It uses Fisher's p-value as its measure, and "
        "it is never weaker than Fisher's test.",
        "Boschloo's unconditional exact test (exact.test).",
        'table.compare_counts_of("infected", for_each_group_in="ward", test_method="boschloo")',
        who="R (Exact)"),
    'table.compare_counts_of test_method="trend"': Step(
        "A trend in a percent across age groups",
        "The age groups have a natural order. The Cochran-Armitage test asks whether the percent infected rises or "
        "falls steadily from the youngest group to the oldest.",
        "the test for a trend in proportions (prop.trend.test).",
        'table.compare_counts_of("infected", for_each_group_in="age_group", test_method="trend",\n'
        '                        in_order=["under 50", "50 to 69", "70 or over"])',
        who="R (stats)"),
    "doc:the exact interval of McNemar's test - exact2x2": Step(
        "Yes or no before and after, in the same patients",
        "Each patient said yes or no to being in pain, before and after. McNemar's test looks at the patients who "
        "changed, and R adds the exact interval of the change in the percent.",
        "the exact interval of the change in a paired percent (mcnemarExactDP).",
        'table.compare_before_and_after("in_pain_before", "in_pain_after")',
        who="R (exact2x2)"),
    'doc:compare_shape_to(test_method="lilliefors") - nortest': Step(
        "Is the column bell-shaped",
        "The Lilliefors test compares the CRP values with a bell curve that has their own average and spread.",
        "the Lilliefors test (lillie.test).",
        'table.compare_shape_to("crp", test_method="lilliefors")',
        who="R (nortest)"),
    'doc:show_rows_with_outliers(test_method="grubbs") - outliers, EnvStats': Step(
        "Test the value farthest from the rest",
        "Grubbs' test checks whether the blood pressure farthest from the average is too far to belong with the "
        "others. It needs bell-shaped values: in a column with a long tail, such as CRP, it calls ordinary high "
        'values outliers. "dixon" and "rosner" are other outlier tests.',
        "outlier tests (grubbs.test, dixon.test, rosnerTest).",
        'table.show_rows_with_outliers("device_a", test_method="grubbs")',
        who="R (outliers, EnvStats)"),
    "table.compare_shapes_of two groups": Step(
        "Do two groups have the same shape",
        "This compares the whole spread of CRP values in the two wards, not only the middle. For groups as large as "
        "these the p-value is an approximation, and the answer says so.",
        "the two-sample Kolmogorov-Smirnov test (ks.test).",
        'table.compare_shapes_of("crp", for_each_group_in="ward")',
        who="R"),
    'table.compare_average_to test_method="z"': Step(
        "One average against a number, with the spread known",
        "Suppose a large earlier survey gives the standard deviation of CRP as 2. The z-test then uses that "
        "number instead of the spread of these 200 patients.",
        "the one-sample z-test (z.test).",
        'table.compare_average_to("crp", 5, test_method="z", standard_deviation=2)',
        who="R (BSDA)"),
    "table.compare_shape_to a list of columns": Step(
        "Several columns bell-shaped together",
        "Each test score can look bell-shaped on its own while the three together do not. The Henze-Zirkler test "
        "looks at them together, here in a second practice table: made-up scores of 301 pupils.",
        "a multivariate normality test (hz).",
        'abilities = sdata.get_example("ability_tests")\nabilities.compare_shape_to(["x1", "x2", "x3"], "normal")',
        who="R (MVN)"),
    "table.compare_counts_of for_each_group_in= with a list of columns": Step(
        "Three columns of kinds at once",
        "Is infection linked to the ward, to the age group, or to both together? The loglinear analysis takes out "
        "the links one at a time, from the three-way link down, and tests each.",
        "the hierarchical loglinear analysis (loglm and anova).",
        'table.compare_counts_of("infected", for_each_group_in=["ward", "age_group"])',
        who="R (MASS)"),
    # ---------------------------------------------------------------- 11.3 Correlations and many tests
    "table.compare_correlations": Step(
        "Is the correlation the same in two groups",
        "CRP and procalcitonin go up together. This asks whether they go together as strongly in ward A as in ward B.",
        "comparing two correlations (cocor.indep.groups).",
        'table.compare_correlations("crp", "procalcitonin", for_each_group_in="ward")',
        who="R (cocor)"),
    'table.find_correlation_between allowing_for=, show="result table"': Step(
        "A correlation with a third column set aside",
        "Patients who stay longer may have higher values of both. The partial correlation takes the days in "
        "hospital out first.",
        "the partial correlation (pcor.test).",
        'table.find_correlation_between("crp", "procalcitonin", allowing_for="patient_days", show="result table")',
        who="R (ppcor)"),
    "table.find_correlation_between allowing_for=, taken_out_of=": Step(
        "Set the third column aside from one column only",
        "Here the days in hospital are taken out of procalcitonin only. Squared, it is the share of CRP that "
        "procalcitonin explains on top of the days.",
        "the semi-partial correlation (spcor.test).",
        'table.find_correlation_between("crp", "procalcitonin", allowing_for="patient_days", '
        'taken_out_of="procalcitonin")',
        who="R (ppcor)"),
    'table.find_correlation_between test_method="somers"': Step(
        "Ordered scores, and the interval of a median",
        "Pain scores are in order but are not true measurements, so Somers' d measures how they go together. The "
        "median CRP of each ward then gets its exact interval.",
        "measures for ordered values and exact intervals of medians (SomersDelta, MedianCI).",
        'table.find_correlation_between("pain_week_0", "pain_week_4", test_method="somers")\n'
        'table.find_median_of("crp", for_each_group_in="ward", interval=95)',
        who="R (DescTools)"),
    'table.find_correlation_between test_method="gamma"': Step(
        "Pairs in the same order, ties left out",
        "Goodman and Kruskal's gamma counts the pairs of patients in the same order and in the opposite order at "
        "both weeks, and leaves the tied pairs out.",
        "Goodman and Kruskal's gamma (GoodmanKruskalGamma).",
        'table.find_correlation_between("pain_week_0", "pain_week_4", test_method="gamma")',
        who="R (DescTools)"),
    'table.add_adjusted_p_value_column test_method="storey"': Step(
        "Q-values for many tests",
        "A second, made-up practice table holds one p-value for each of 2000 genes. Storey's q-value of a gene is "
        "the share of false finds you accept if you call that gene and all lower ones real.",
        "Storey's q-values (qvalue).",
        'genes = sdata.get_example("many_tests")\n'
        'genes.add_adjusted_p_value_column("q_value", test_method="storey")\n'
        "genes.show_first_rows(5)",
        who="R (qvalue)"),
    'table.add_adjusted_p_value_column test_method="local fdr"': Step(
        "The chance that one gene is a false find",
        "The local false discovery rate looks at each gene on its own: how likely is it that this gene has no real "
        "difference.",
        "the local false discovery rate (lfdr of qvalue).",
        'genes.add_adjusted_p_value_column("local_fdr", test_method="local fdr")\n'
        "genes.show_first_rows(5)",
        who="R (qvalue)"),
    "sdata.find_correlation_from": Step(
        "A correlation from a paper's t-value",
        "A paper gives only t = 2.31 with 28 degrees of freedom. That is enough for the correlation r and its "
        "95 % interval, to compare with other studies.",
        "turning a t-value into r (t_to_r).",
        "sdata.find_correlation_from(t=2.31, degrees_of_freedom=28)",
        who="R (effectsize)"),
    # ---------------------------------------------------------------- 11.4 Trimmed averages in more designs
    'table.compare_averages_of based_on="trimmed averages", for_each_group_in= a list': Step(
        "Two group columns on trimmed averages",
        "Do breakfast and class both matter for the marks, and does the effect of breakfast differ by class? The "
        "two-way ANOVA on trimmed averages answers all three, with a few extreme marks counting less.",
        "the two-way ANOVA on trimmed averages (t2way).",
        'table.compare_averages_of("marks", for_each_group_in=["breakfast", "class"], based_on="trimmed averages")',
        who="R (WRS2)"),
    "table.compare_averages_of allowing_for=": Step(
        "Compare two groups at several hours of study",
        "Pupils who eat breakfast may also study longer. This compares the two groups at up to 5 values of the "
        "hours, each time only among pupils with about that many hours, so the groups need not follow straight "
        "lines.",
        "the ANCOVA on trimmed averages (ancova).",
        'table.compare_averages_of("marks", for_each_group_in="breakfast", allowing_for="hours", '
        'based_on="trimmed averages")',
        who="R (WRS2)"),
    'table.compare_averages_of p_value_by="bootstrap"': Step(
        "A p-value from resampling",
        "With small or skewed groups the formula can mislead. The bootstrap draws the pupils again many times and "
        "takes the p-value from those draws; the seed makes the answer repeat.",
        "Yuen's bootstrap test of trimmed averages (yuenbt).",
        'table.compare_averages_of("marks", for_each_group_in="breakfast", based_on="trimmed averages", '
        'p_value_by="bootstrap")',
        who="R (WRS2)"),
    'table.compare_averages_of based_on="trimmed averages", matched_by=': Step(
        "The same pupils in every subject",
        "A second, made-up practice table has each pupil's marks in three subjects. matched_by= compares the "
        "subjects pupil by pupil, on trimmed averages.",
        "the repeated-measures ANOVA on trimmed averages (rmanova).",
        'marks = sdata.get_example("marks")\n'
        'marks.compare_averages_of("marks", for_each_group_in="subject", matched_by="name", '
        'based_on="trimmed averages")',
        who="R (WRS2)"),
    'table.compare_each_pair_of based_on="trimmed averages", matched_by=': Step(
        "Which subjects differ",
        "Each pair of subjects is compared on the trimmed average of each pupil's differences.",
        "the pairs of matched trimmed averages (rmmcp).",
        'marks.compare_each_pair_of("marks", for_each_group_in="subject", matched_by="name", '
        'based_on="trimmed averages")',
        who="R (WRS2)"),
    'table.compare_averages_of based_on="trimmed averages", matched_by=, for_each_group_in= a list': Step(
        "Subjects within pupils, classes between them",
        "Each pupil sits every subject but is in one class. The mixed design tests the class, the subject, and "
        "whether the subjects differ by class. Each class has the same number of pupils, as this test needs.",
        "the mixed ANOVA on trimmed averages (bwtrim).",
        'marks.compare_averages_of("marks", for_each_group_in=["subject", "class"], matched_by="name", '
        'based_on="trimmed averages")',
        who="R (WRS2)"),
    'table.find_correlation_between test_method="hidden bell curves"': Step(
        "A correlation of answers in order",
        "Made-up answers from strongly disagree to strongly agree are taken as cuts of a hidden bell-shaped scale. "
        "The correlation is that of the two hidden scales.",
        "the polychoric correlation (polychor).",
        'feedback = sdata.get_example("course_feedback")\n'
        'feedback.turn_into_categories(["teaching", "materials"], in_order=["strongly disagree", "disagree", '
        '"neutral", "agree", "strongly agree"])\n'
        'feedback.find_correlation_between("teaching", "materials", test_method="hidden bell curves")',
        who="R (polycor)"),
    'table.compare_spreads_of test_method="biggest over smallest spread"': Step(
        "The biggest spread over the smallest",
        "Hartley's test divides the biggest variance by the smallest. It needs groups of the same size, so it "
        "looks at the Maths marks of each class.",
        "Hartley's Fmax test (hartleyTest).",
        'marks.keep_rows_where("subject", is_equal_to="Maths")\n'
        'marks.compare_spreads_of("marks", for_each_group_in="class", test_method="biggest over smallest spread")',
        who="R (PMCMRplus)"),
    # ---------------------------------------------------------------- 12.1 Pupils in schools, patients over time
    "table.explain grouped_by=": Step(
        "A model for pupils in schools",
        "Pupils of the same school are alike, so grouped_by= gives each school its own starting level. R adds two R "
        "squared values: one for hours alone, one for hours and the schools together.",
        "a mixed model with Nakagawa's R squared (lmer, r2_nakagawa).",
        'table.explain("marks", using=["hours"], grouped_by="school")',
        who="R (lme4, performance)"),
    "table.explain own_slope_for=": Step(
        "Each school with its own slope",
        "own_slope_for= lets the effect of the hours of study be a little different in each school. With these data the "
        "schools hardly differ in slope, and simplydata says the fit is singular.",
        "random slopes (lmer).",
        'table.explain("marks", using=["hours"], grouped_by="school", own_slope_for="hours")',
        who="R (lme4)"),
    "table.explain grouped_by= a list": Step(
        "Classes inside schools",
        "Each school has its own red, blue and green class. A list in grouped_by=, largest group first, gives each "
        "school and each class inside it its own level.",
        "a mixed model with nested groups (lmer with school/class).",
        'table.explain("marks", using=["hours"], grouped_by=["school", "class"])',
        who="R (lme4)"),
    "table.explain crossed_with=": Step(
        "Two groupings at the same time",
        "Every school has a red, a blue and a green class. crossed_with= gives the schools and the class colours each "
        "their own level.",
        "a mixed model with crossed groups (lmer).",
        'table.explain("marks", using=["hours"], grouped_by="school", crossed_with="class")',
        who="R (lme4)"),
    'table.explain p_value_by="satterthwaite"': Step(
        "Safer tests with few schools",
        "With only 12 schools, p_value_by=\"satterthwaite\" gives t-tests whose degrees of freedom allow for the "
        "number of schools.",
        "t-tests with Satterthwaite degrees of freedom (lmerTest).",
        'table.explain("marks", using=["hours", "breakfast"], grouped_by="school", p_value_by="satterthwaite")',
        who="R (lmerTest)"),
    'table.explain p_value_by="kenward-roger"': Step(
        "Kenward-Roger: adjusted errors as well",
        "p_value_by=\"kenward-roger\" also gives t-tests for few schools, and it adjusts the standard errors as "
        "well as the degrees of freedom (Kenward and Roger 1997). It needs the REML fit, which explain() uses.",
        "t-tests with Kenward-Roger degrees of freedom and standard errors (lmerTest with pbkrtest).",
        'table.explain("marks", using=["hours", "breakfast"], grouped_by="school", p_value_by="kenward-roger")',
        who="R (lmerTest, pbkrtest)"),
    "table.compare_models grouped_by=": Step(
        "Does breakfast add to the model",
        "compare_models fits the two mixed models again by maximum likelihood and compares them with a "
        "likelihood-ratio test. A clear answer means that breakfast goes with the marks, not that it raises them.",
        "two mixed models compared (MixedLM), as R's anova() of two lmer fits does.",
        'table.compare_models("marks", using=["hours"], against=["hours", "breakfast"], grouped_by="school")',
        who="statsmodels"),
    'table.explain grouped_by= with outcome="yes or no"': Step(
        "Passing or not, pupils in schools",
        "outcome=\"yes or no\" with grouped_by= gives a logistic mixed model: odds ratios within a typical school.",
        "a logistic mixed model (glmer, family = binomial).",
        'table.explain("passed", using=["hours"], outcome="yes or no", grouped_by="school")',
        who="R (lme4, performance)"),
    'table.explain grouped_by= with outcome="counts"': Step(
        "Days away from school",
        "outcome=\"counts\" with grouped_by= gives a Poisson mixed model: rate ratios within a typical school.",
        "a Poisson mixed model (glmer, family = poisson).",
        'table.explain("days_absent", using=["hours"], outcome="counts", grouped_by="school")',
        who="R (lme4)"),
    "table.find_group_levels_of": Step(
        "The level of each school",
        "This gives each school's own level: how far above or below the average school it lies, with an interval.",
        "the levels of each group (ranef, coef).",
        'table.find_group_levels_of("marks", using=["hours"], grouped_by="school")',
        who="R (lme4)"),
    "doc:show_rows_that_pull_model (groups that pull the model) - lme4": Step(
        "Schools that pull the model",
        "Each school is left out in turn and the model fitted again. A school that moves the model a lot would be "
        "listed; here none does, and the answer names the one that moves it most.",
        "the influence of each group (influence, cooks.distance).",
        'table.show_rows_that_pull_model("marks", using=["hours"], grouped_by="school")',
        who="R (lme4)"),
    "table.compare_averages_of matched_by=": Step(
        "The same patients measured three times",
        "A second, made-up practice table has a pain score for each patient in week 0, 4 and 8; first the weeks go "
        "into one column. The repeated-measures ANOVA compares the weeks within each patient.",
        "the repeated-measures ANOVA (aov_ez).",
        'patients = sdata.get_example("clinic")\n'
        'patients.gather_into_rows(["pain_week_0", "pain_week_4", "pain_week_8"], names_to="week", values_to="pain")\n'
        'patients.compare_averages_of("pain", for_each_group_in="week", matched_by="patient")',
        who="R (afex)"),
    'table.compare_averages_of test_method="huynh-feldt"': Step(
        "A less strict correction",
        "test_method=\"huynh-feldt\" corrects the degrees of freedom with Huynh and Feldt's epsilon instead of "
        "Greenhouse and Geisser's. It is never below Greenhouse-Geisser's, so it corrects less. The pain scores of "
        "the made-up clinic table go into one column again, as in the first program.",
        "the repeated-measures ANOVA with the Huynh-Feldt correction (anova(correction = \"HF\")).",
        'patients = sdata.get_example("clinic")\n'
        'patients.gather_into_rows(["pain_week_0", "pain_week_4", "pain_week_8"], names_to="week", values_to="pain")\n'
        'patients.compare_averages_of("pain", for_each_group_in="week", matched_by="patient", test_method="huynh-feldt")',
        who="R (afex)"),
    "table.compare_averages_of grouped_by=": Step(
        "Patients inside wards",
        "Each patient has three scores, so the rows are not independent. grouped_by= compares the wards with the "
        "patients as the units.",
        "the ANOVA of a nested design (aov with an error term).",
        'patients.compare_averages_of("pain", for_each_group_in="ward", grouped_by="patient")',
        who="R"),
    'table.explain within_groups="in time order"': Step(
        "The average change over the weeks",
        "This model gives the change in pain for patients on average. The rows are sorted by patient and week, "
        "because scores close in time are more alike.",
        "generalised estimating equations with neighbours in time (geeglm).",
        'patients.sort_by("patient", "week")\n'
        'patients.explain("pain", using=["week"], grouped_by="patient", effects="for the whole population", '
        'within_groups="in time order")',
        who="R (geepack)"),
    "draw_error_bars matched_by=": Step(
        "Error bars when the same people are measured again",
        "In the made-up table marks each pupil has a mark in every subject. These bars leave out how much the pupils "
        "differ from each other, so they show how sure the comparison of the subjects is.",
        "within-subject intervals (summarySEwithin).",
        'marks = sdata.get_example("marks")\nbars = sdata.chart(marks)\nbars.draw_dots(x="subject", y="marks")\n'
        'bars.draw_error_bars("confidence interval", matched_by="name")\nbars.save("within_bars.png")',
        who="R (Rmisc)"),
    # ---------------------------------------------------------------- 12.2 Model averages
    "table.find_model_averages_of": Step(
        "The average of each class, other columns allowed for",
        "Classes differ in hours of study too. This gives the average mark each class would have with the same hours, "
        "and compares every pair of classes.",
        "estimated marginal means and their pairs (emmeans, pairs).",
        'table.find_model_averages_of("marks", for_each_group_in="class", using=["hours", "class"])',
        who="R (emmeans)"),
    'table.find_model_averages_of comparing="each with the first"': Step(
        "Each class against the first",
        'comparing="each with the first" compares each class only with the first one, so there are fewer tests. Blue '
        "and green have p = 0.048 here and p = 0.065 in the step before. So choose the comparisons before you see "
        "the numbers.",
        "comparisons against a control group (emmeans contrasts).",
        'table.find_model_averages_of("marks", for_each_group_in="class", using=["hours", "class"], '
        'comparing="each with the first")',
        who="R (emmeans)"),
    "table.find_model_averages_of within_each_group_in=": Step(
        "Classes compared within breakfast groups",
        "The effect of the class may depend on breakfast. This compares the classes separately for pupils with and "
        "without breakfast.",
        "model averages within each level of another column (emmeans by=).",
        'table.find_model_averages_of("marks", for_each_group_in="class", using=["class * breakfast"], '
        'within_each_group_in="breakfast")',
        who="R (emmeans)"),
    "table.find_model_averages_of over_range_of=": Step(
        "Averages along a range of hours",
        "over_range_of= gives the expected mark at several numbers of study hours, with breakfast held even.",
        "model averages at chosen values of a number column (emmeans at=).",
        'table.find_model_averages_of("marks", over_range_of="hours", using=["hours", "breakfast"])',
        who="R (emmeans)"),
    "table.explain spread_changes_with=": Step(
        "Some schools spread more than others",
        "spread_changes_with= lets the marks in each school have their own spread, instead of one spread for all.",
        "generalised least squares with a spread for each group (gls with varIdent).",
        'table.explain("marks", using=["hours"], spread_changes_with="school")',
        box="These numbers can differ in the second or third digit from one computer to another, because the maths "
            "library picks its routines for the processor. The book's numbers come from its rebuild on GitHub, "
            "always with the same system, Python version and setting of that library.",
        who="R (nlme)"),
    "table.explain neighbours_alike_in_order_of=": Step(
        "Months next to each other are alike",
        "A second, made-up practice table has the visitors of a museum. A month is like the month before it, and the "
        "model allows for that: here neighbours have a correlation of 0.80, partly from the season. Without it the "
        "interval of the growth would be too narrow.",
        "generalised least squares with neighbours alike (gls with corAR1).",
        'museums = sdata.get_example("visitors")\n'
        "harbour = museums.make_copy()\n"
        'harbour.keep_rows_where("museum", is_equal_to="Harbour Museum")\n'
        'harbour.add_row_number_column("month_number")\n'
        'harbour.explain("visitors", using=["month_number"], neighbours_alike_in_order_of="month_number")',
        who="R (nlme)"),
    "table.explain neighbours_alike_in_order_of= with grouped_by=": Step(
        "Neighbours alike inside each group",
        "Now both museums are in one model: each has its own level, and the months next to each other are alike "
        "inside each museum. Two museums are few for such a model; in a real study use more groups.",
        "a mixed model with AR(1) inside each group (lme with corAR1).",
        'museums.add_row_number_column("month_number", for_each_group_in="museum")\n'
        'museums.explain("visitors", using=["month_number"], grouped_by="museum",\n'
        '                neighbours_alike_in_order_of="month_number")',
        who="R (nlme)"),
    # ---------------------------------------------------------------- 13.1 Counts with many zeros, shares
    'table.explain outcome="counts with many zeros that vary a lot"': Step(
        "Counts with many zeros",
        "Six of the 30 plots have no thistle. This model has a part for the extra zeros and a part for the counts, "
        'which vary more than a plain count model allows. Six zeros are not many: outcome="counts that vary a lot", '
        "without the extra part, fits about as well (AIC 165).",
        "the zero-inflated negative binomial model (zeroinfl).",
        'table.explain("thistle", using=["grazed", "nettle"], outcome="counts with many zeros that vary a lot")',
        who="R (pscl)"),
    'table.explain outcome="counts in two steps"': Step(
        "Counts in two steps",
        "First: is there any thistle at all? Then, if there is: how many? Each step gets its own effects.",
        "the hurdle model (hurdle).",
        'table.explain("thistle", using=["grazed", "nettle"], outcome="counts in two steps")',
        who="R (pscl)"),
    "table.explain zero_part_using=": Step(
        "Choose the columns of the zero part",
        "zero_part_using= says which columns explain the extra zeros; here only grazing.",
        "the zero part of a zero-inflated model (zeroinfl with a second formula).",
        'table.explain("thistle", using=["grazed", "nettle"], outcome="counts with many zeros", '
        'zero_part_using=["grazed"])',
        who="R (pscl)"),
    "doc:explain(robust_errors=True) - sandwich": Step(
        "Standard errors that ask less of the model",
        "robust_errors=True keeps the effects and only changes their standard errors, so they hold even when the "
        "spread is not what the model expects. The clover counts vary more than a Poisson model allows, so the "
        "intervals become wider.",
        "robust standard errors (vcovHC).",
        'table.explain("clover", using=["grazed"], outcome="counts", robust_errors=True)',
        who="R (sandwich)"),
    "doc:multinomial and ordered models refitted in R - nnet, MASS": Step(
        "Which field is a plot in",
        "The answer is one of three fields. Each field is compared with the first: an odds ratio says how the odds "
        "of that field, rather than the first, change with one more clover or one more nettle.",
        "the multinomial model (multinom).",
        'table.explain("field", using=["clover", "nettle"], outcome="groups")',
        who="R (nnet)"),
    'table.explain outcome="shares"': Step(
        "A share between 0 and 1",
        "This works out the share of clover among four plants, then explains that share. Beta regression is made "
        "for numbers between 0 and 1.",
        "beta regression (betareg).",
        'table.add_column("clover_share", "clover / (clover + daisy + buttercup + dandelion)")\n'
        'table.explain("clover_share", using=["grazed"], outcome="shares")',
        who="R (betareg)"),
    "table.explain for_percentile=": Step(
        "A line for the top of the values",
        "for_percentile=90 fits the line that 90 % of the clover counts lie below, instead of the average. Only "
        "about 3 of the 30 plots lie above it, so the line is not sure, and R's note says that its errors may be "
        "unreliable.",
        "quantile regression (rq).",
        'table.explain("clover", using=["nettle"], for_percentile=90)',
        who="R (quantreg)"),
    "doc:explain(curve_for=) - mgcv": Step(
        "Let a column follow a curve",
        "curve_for= lets the model follow a smooth curve of daisy instead of a straight line. The data decide how "
        "much it bends. Here it does not bend at all: 1.00 effective degrees of freedom is a straight line.",
        "a generalised additive model (gam).",
        'table.explain("clover", using=["daisy"], curve_for="daisy")',
        who="R (mgcv)"),
    "table.explain repeats_every=": Step(
        "A curve that joins its end to its start",
        "A second, made-up practice table has the temperature of each month in three cities, all put on one curve "
        "here. repeats_every=12 makes December join January.",
        "a cyclic smooth curve (gam with a cyclic spline).",
        'weather = sdata.get_example("weather")\n'
        'weather.explain("temperature", using=["month_number"], curve_for="month_number", repeats_every=12)',
        who="R (mgcv)"),
    # ---------------------------------------------------------------- 13.2 Choosing columns, checking a model
    "table.find_columns_that_predict": Step(
        "Which columns help to predict",
        "The lasso keeps the columns that help to predict marks and shrinks the others to 0.",
        "the lasso with cross-validation (cv.glmnet).",
        'table.find_columns_that_predict("marks", using=["hours", "sleep", "days_absent"])',
        who="R (glmnet)"),
    'table.find_columns_that_predict test_method="step by step"': Step(
        "Choose columns step by step",
        "Starting from every column, each step takes out the column that lowers the AIC most, until no step "
        "lowers it. The printout warns that the p-values after such a search are too small.",
        "stepwise selection by AIC (step).",
        'table.find_columns_that_predict("marks", using=["hours", "sleep", "days_absent"], test_method="step by step")',
        who="R (stats)"),
    "table.compare_models check_on_left_out_rows=True": Step(
        "Check a model on rows it did not see",
        "The rows are split into 10 parts. Each part is predicted by a model fitted to the other nine.",
        "10-fold cross-validation (cv.glm).",
        'table.compare_models("marks", using=["hours"], check_on_left_out_rows=True)',
        who="R (boot)"),
    'table.explain interval_by="profile"': Step(
        "Better intervals for a yes-or-no model",
        "interval_by=\"profile\" works out the interval of each odds ratio from the shape of the likelihood, which "
        "suits small samples better.",
        "profile likelihood intervals (confint of glm).",
        'table.explain("passed", using=["hours"], outcome="yes or no", interval_by="profile")',
        who="R"),
    'doc:explain(table_of_tests="type 2") - car': Step(
        "One test for each column",
        "table_of_tests=\"type 2\" adds an ANOVA table: one test for each column, with the other column allowed for.",
        "type 2 ANOVA tables (Anova).",
        'table.explain("marks", using=["class", "breakfast"], table_of_tests="type 2")',
        who="R (car)"),
    "doc:check_model_of variance inflation factors - car": Step(
        "Are the columns too much alike",
        "The pictures check the model, and each column gets a variance inflation factor. A big one means the column "
        "is closely linked with the others.",
        "variance inflation factors (vif).",
        'checks = table.check_model_of("marks", using=["hours", "sleep", "days_absent"])\n'
        'checks.save("column_checks.png")',
        who="R (car)"),
    "doc:find_best_power_of(using=) - car": Step(
        "The best power for a model",
        "using= finds the power of the marks that makes the leftovers of the model closest to a bell shape.",
        "the Box-Cox power of a model (powerTransform).",
        'table.find_best_power_of("marks", using=["breakfast"])',
        who="R (car)"),
    "table.explain empty_cells=": Step(
        "A model when some cells are empty",
        "Some pupils have no sleep value. Multiple imputation fills them in many times and puts the models together.",
        "multiple imputation and pooling (mice, pool).",
        'table.explain("marks", using=["hours", "sleep"], empty_cells="multiple imputation")',
        box="These numbers can differ in the second or third digit from one computer to another: the maths library "
            "picks its routines for the processor, and another NumPy version can fill in the empty cells a little "
            "differently. The book's numbers come from its rebuild on GitHub, always with the same system, Python "
            "version and setting of that library.",
        who="R (mice)"),
    'table.find_correlation_between empty_cells="multiple imputation"': Step(
        "A correlation when some cells are empty",
        "The same idea for a correlation: the empty sleep values are filled in many times and the answers pooled.",
        "pooled correlations after imputation (micombine.cor).",
        'table.find_correlation_between("sleep", "marks", empty_cells="multiple imputation")',
        who="R (mice, miceadds)"),
    # ---------------------------------------------------------------- 13.3 Lines for two methods, dose-response
    "table.fit_dose_response": Step(
        "The dose that gives half the effect",
        "This keeps chemical A and fits an S-shaped dose-response curve. The ED50 is the dose that brings the roots "
        "halfway from the upper limit of the curve (41.9) to the lower one (4.05), so to about 23.",
        "the 4 parameter log-logistic curve and the ED50 (drm, ED).",
        'table.keep_rows_where("chemical", is_equal_to="A")\n'
        'table.fit_dose_response(x="concentration", y="root_length")',
        who="R (drc)"),
    "fit_dose_response": Step(
        "Draw the dose-response curve",
        "The dots are the dishes and the line is the fitted curve.",
        "the dose-response curve, for the chart (drm).",
        "chart = sdata.chart(table)\n"
        'chart.draw_dots(x="concentration", y="root_length").fit_dose_response()\n'
        'chart.save("dose_response.png")',
        who="R (drc)"),
    "table.fit_line with_bends=": Step(
        "A line that bends",
        "with_bends=1 lets the line change its slope once, and finds where.",
        "a segmented line and its break point (segmented).",
        'table.fit_line(x="concentration", y="root_length", with_bends=1)',
        who="R (segmented)"),
    'doc:fit_curve(of_kind="logistic growth") self-starting curves - stats': Step(
        "A named curve that falls to a limit",
        "of_kind= fits a curve with a meaning, here one that falls towards a lowest level. R finds the starting "
        "values by itself.",
        "self-starting nonlinear curves (nls with SSasymp).",
        'table.fit_curve(x="concentration", y="root_length", of_kind="rise or fall to a limit")',
        who="R"),
    'table.fit_line test_method="deming", y_error_over_x_error=': Step(
        "Compare two devices with a Deming line",
        "A second, made-up practice table has blood pressure from two devices. Both have errors, so the Deming line "
        "allows for errors in x as well as in y.",
        "Deming regression (mcreg).",
        'devices = sdata.get_example("clinic")\n'
        'devices.fit_line(x="device_a", y="device_b", test_method="deming", y_error_over_x_error=1)',
        who="R (mcr)"),
    'table.fit_line test_method="passing-bablok"': Step(
        "A Passing-Bablok line",
        "This line uses the slopes between pairs of points, so a few wild values do not move it much.",
        "Passing-Bablok regression (mcreg).",
        'devices.fit_line(x="device_a", y="device_b", test_method="passing-bablok")',
        who="R (mcr)"),
    'table.fit_line test_method="standardised major axis"': Step(
        "A line when neither column comes first",
        "The standardised major axis treats the two devices the same way, neither as the cause.",
        "standardised major axis lines (sma).",
        'devices.fit_line(x="device_a", y="device_b", test_method="standardised major axis")',
        who="R (smatr)"),
    # ---------------------------------------------------------------- 14.1 Bayes factors
    'table.compare_averages_of test_method="bayesian"': Step(
        "A Bayes factor for two averages",
        "Instead of a p-value, the Bayes factor says how many times better the data fit a difference between the "
        "wards than no difference.",
        "the Bayes factor of a t-test (ttestBF).",
        'table.compare_averages_of("crp", for_each_group_in="ward", test_method="bayesian")',
        who="R (BayesFactor)"),
    'table.compare_before_and_after test_method="bayesian"': Step(
        "A Bayes factor for before and after",
        "The same idea for the pain of each patient in week 0 and week 4.",
        "the Bayes factor of a paired t-test (ttestBF with paired).",
        'table.compare_before_and_after("pain_week_0", "pain_week_4", test_method="bayesian")',
        who="R (BayesFactor)"),
    'table.compare_average_to test_method="bayesian"': Step(
        "A Bayes factor for one average and a number",
        "Is the average CRP different from 5? The answer comes with a credible interval.",
        "the Bayes factor of a one-sample t-test (ttestBF).",
        'table.compare_average_to("crp", 5, test_method="bayesian")',
        who="R (BayesFactor)"),
    'table.compare_counts_of test_method="bayesian"': Step(
        "A Bayes factor for a table of counts",
        "Do infections depend on the ward? The Bayes factor weighs \"they depend\" against \"they do not\".",
        "the Bayes factor of a table of counts (contingencyTableBF).",
        'table.compare_counts_of("infected", for_each_group_in="ward", test_method="bayesian")',
        who="R (BayesFactor)"),
    'table.find_correlation_between test_method="bayesian"': Step(
        "A Bayes factor for a correlation",
        "How strongly do CRP and procalcitonin go together, and how much do the data support a correlation at all?",
        "the Bayes factor of a correlation (correlationBF).",
        'table.find_correlation_between("crp", "procalcitonin", test_method="bayesian")',
        who="R (BayesFactor)"),
    # ---------------------------------------------------------------- 14.2 Bayesian models
    'table.explain test_method="bayesian"': Step(
        "A Bayesian model",
        "The model is fitted by drawing many likely values of each effect. Each effect gets a credible interval, "
        "and the priors are printed.",
        "Bayesian regression with Stan (stan_glm).",
        'table.explain("marks", using=["hours", "breakfast"], test_method="bayesian")',
        who="R (rstanarm, rstan, posterior)"),
    'table.explain test_method="bayesian", grouped_by=': Step(
        "A Bayesian model for pupils in schools",
        "grouped_by= gives each school its own level, as in a mixed model, now with Bayesian answers.",
        "a Bayesian mixed model (stan_glmer).",
        'table.explain("marks", using=["hours"], grouped_by="school", test_method="bayesian")',
        who="R (rstanarm, rstan, posterior)"),
    'table.check_model_of test_method="bayesian"': Step(
        "Check a Bayesian model",
        "The model makes many new sets of marks. If they look like the real marks, the check shows no clear misfit.",
        "the posterior predictive check (pp_check).",
        'check = table.check_model_of("marks", using=["hours", "breakfast"], test_method="bayesian")\n'
        'check.save("predictive_check.png")',
        who="R (rstanarm, rstan, posterior)"),
    'doc:check_model_of(test_method="bayesian", show="prior check") - rstanarm, posterior': Step(
        "Check the priors before the data",
        'show="prior check" makes marks from the priors alone. Marks go from 0 to 100, but the picture also has '
        "marks far below 0 and above 100, so these wide default priors do not know what a mark can be. With 180 "
        "pupils the data count far more than the priors; with few rows they would not.",
        "the prior predictive check (stan_glm with prior_PD).",
        'prior = table.check_model_of("marks", using=["hours", "breakfast"], test_method="bayesian",\n'
        '                             show="prior check")\n'
        'prior.save("prior_check.png")',
        who="R (rstanarm, posterior)"),
    # ---------------------------------------------------------------- 15.1 Is a test right
    "sdata.compare_to_truth": Step(
        "A test checked from four counts",
        "A test found 45 sick people and missed 5; it gave 30 false alarms and cleared 920 healthy people. This "
        "gives how often it is right, and the likelihood ratios.",
        "accuracy of a test from a two-by-two table (epi.tests).",
        "sdata.compare_to_truth(found=45, missed=5, false_alarms=30, correct_negatives=920)",
        who="R (epiR)"),
    "table.compare_to_truth a column of numbers": Step(
        "How well a number finds the truth",
        "CRP is a number, not positive or negative. The ROC analysis tries every cut-off and gives the area under "
        "the curve (AUC).",
        "the ROC curve and its AUC (roc, ci.auc).",
        'table.compare_to_truth("crp", truth="infected")',
        who="R (pROC)"),
    "table.compare_accuracy": Step(
        "Which of two tests is better",
        "DeLong's test compares the AUC of CRP and of procalcitonin on the same patients.",
        "comparing two ROC curves (roc.test).",
        'table.compare_accuracy("crp", "procalcitonin", truth="infected")',
        who="R (pROC)"),
    "draw_trade_off_curve": Step(
        "Draw the ROC curve",
        "The curve shows what you gain in found infections for each extra false alarm.",
        "the ROC curve, for the chart (roc).",
        "chart = sdata.chart(table)\n"
        'chart.draw_trade_off_curve(score="crp", truth="infected")\n'
        'chart.save("roc_curve.png")',
        who="R (pROC)"),
    'table.compare_to_truth show="how true the chances are"': Step(
        "How true are the chances",
        "A model fitted to 100 patients gives each of the other 100 a chance of infection. The Brier score and the "
        "calibration slope say how close these chances are to what happened. Check new rows, as here: on the rows a "
        "model was fitted to, this slope is always 1.",
        "the Brier score (BrierScore) and the calibration slope and intercept (glm).",
        "seen = table.make_copy()\n"
        "seen.keep_random_rows(100, with_seed=1)\n"
        "new = table.make_copy()\n"
        'new.remove_rows_found_in(seen, using="patient")\n'
        'model = seen.explain("infected", using=["crp"], outcome="yes or no")\n'
        'new.add_predicted_column("infected", using=model, name="chance")\n'
        'new.compare_to_truth("chance", truth="infected", show="how true the chances are")',
        who="R (DescTools)"),
    # ---------------------------------------------------------------- 15.2 Raters and methods
    "table.find_agreement_between columns of numbers": Step(
        "Do two devices agree",
        "For two columns of numbers this gives the intraclass correlation (ICC). The form of the ICC is always named.",
        "the intraclass correlation (ICC).",
        'table.find_agreement_between("device_a", "device_b")',
        who="R (irr, psych)"),
    "doc:Krippendorff's alpha - icr": Step(
        "Agreement of two raters with Krippendorff's alpha",
        "Krippendorff's alpha measures how much the nurse and the doctor agree, and still works when some answers "
        "are missing.",
        "Krippendorff's alpha (krippalpha).",
        'table.find_agreement_between("nurse_rating", "doctor_rating", test_method="krippendorff")',
        who="R (icr)"),
    "doc:the ICC - psych": Step(
        "Another form of the ICC",
        'checking_for="consistency" asks whether the gap between the two devices stays the same from patient to '
        "patient, even if one always reads higher.",
        "the intraclass correlation in its consistency form (ICC).",
        'table.find_agreement_between("device_a", "device_b", checking_for="consistency")',
        who="R (psych)"),
    "table.find_limits_of_agreement": Step(
        "Limits of agreement",
        "For each patient this takes the difference between the devices. Most differences lie between the two "
        "limits, each with its interval.",
        "Bland-Altman limits of agreement (bland.altman.stats).",
        'table.find_limits_of_agreement("device_a", "device_b")',
        who="R (BlandAltmanLeh, DescTools)"),
    "draw_difference_dots": Step(
        "Draw the differences",
        "Each dot is a patient: the average of the two devices across, the difference up, with the limits as lines.",
        "the Bland-Altman plot, for the chart (bland.altman.stats).",
        "chart = sdata.chart(table)\n"
        'chart.draw_difference_dots(first="device_a", second="device_b")\n'
        'chart.save("device_differences.png")',
        who="R (BlandAltmanLeh)"),
    "table.find_reliability_of": Step(
        "Is a questionnaire reliable",
        "Five questions should measure the same thing. Cronbach's alpha says how well they hang together.",
        "Cronbach's alpha and its interval (alpha, alpha.ci).",
        'table.find_reliability_of(["item_1", "item_2", "item_3", "item_4", "item_5"])',
        who="R (psych)"),
    # ---------------------------------------------------------------- 15.3 Hidden factors
    "table.find_hidden_factors_behind": Step(
        "Find hidden factors behind nine tests",
        "Made-up pupils took nine tests. This finds how many hidden abilities lie behind them, and how strongly each "
        "test belongs to each.",
        "exploratory factor analysis with parallel analysis (fa, fa.parallel).",
        'table.find_hidden_factors_behind(["x1", "x2", "x3", "x4", "x5", "x6", "x7", "x8", "x9"])',
        who="R (psych, GPArotation)"),
    "table.find_hidden_factors_behind how_many=": Step(
        "Choose the number of factors",
        "how_many=3 asks for three factors instead of letting the data decide.",
        "factor analysis with a set number of factors (fa).",
        'table.find_hidden_factors_behind(["x1", "x2", "x3", "x4", "x5", "x6", "x7", "x8", "x9"], how_many=3)',
        who="R (psych, GPArotation)"),
    "table.find_hidden_factors_behind rotation=": Step(
        "Factors that do not go together",
        "rotation=\"varimax\" keeps the factors unlinked; the default lets them be linked.",
        "rotating the factors (fa with varimax).",
        'table.find_hidden_factors_behind(["x1", "x2", "x3", "x4", "x5", "x6", "x7", "x8", "x9"], how_many=3, '
        'rotation="varimax")',
        who="R (psych)"),
    "table.find_hidden_factors_behind test_method=": Step(
        "Another way to find the factors",
        "test_method=\"maximum likelihood\" finds the factors in another way and adds a test of the fit.",
        "maximum likelihood factor analysis (fa with ml).",
        'table.find_hidden_factors_behind(["x1", "x2", "x3", "x4", "x5", "x6", "x7", "x8", "x9"], how_many=3, '
        'test_method="maximum likelihood")',
        who="R (psych, GPArotation)"),
    "table.check_hidden_factors": Step(
        "Check factors you planned",
        "Here you say which tests belong to which ability. The answer says how well that plan fits, with CFI, TLI, "
        "RMSEA and SRMR.",
        "confirmatory factor analysis (cfa).",
        'table.check_hidden_factors(measured_by={"visual": ["x1", "x2", "x3"], "textual": ["x4", "x5", "x6"], '
        '"speed": ["x7", "x8", "x9"]})',
        who="R (lavaan)"),
    "table.check_hidden_factors formula=": Step(
        "A path between two factors",
        "formula= writes the plan in lavaan's short form, and adds a path: speed goes with visual ability. This plan "
        "fits less well than the usual guides ask: RMSEA is 0.094 (0.06 or less) and TLI 0.907 (0.95 or more).",
        "a structural equation model (sem).",
        'table.check_hidden_factors(formula="visual =~ x1 + x2 + x3; speed =~ x7 + x8 + x9; speed ~ visual")',
        who="R (lavaan)"),
    # ---------------------------------------------------------------- 16.1 Rates by age, groups made alike
    "table.find_rate_of standard_population=": Step(
        "Death rates as if every county had the same ages",
        "One county may have more old people, so more deaths. standard_population= works out each county's rate "
        "as if its people had the ages of the whole table.",
        "directly standardised rates (epi.directadj).",
        'table.find_rate_of("deaths", time="person_years", for_each_group_in="county", allowing_for="age_band", '
        'standard_population="whole table")',
        who="R (epiR)"),
    "table.compare_rates standard_rates=": Step(
        "Observed deaths against expected deaths",
        "standard_rates= gives a known death rate for each age band. Each county's deaths are then compared with "
        "the deaths those rates would give (the SMR).",
        "indirectly standardised rates and the standardised mortality ratio (epi.indirectadj).",
        'table.compare_rates("deaths", time="person_years", for_each_group_in="county", allowing_for="age_band",\n'
        '                    standard_rates={"0-19": 0.3, "20-39": 1.0, "40-59": 4.0, "60-69": 12.0, "70-79": 30.0,\n'
        '                                    "80+": 90.0})',
        who="R (epiR)"),
    "sdata.compare_rates": Step(
        "Compare two rates from counts",
        "When you have only the counts: 30 infections in 1100 patient days in one ward, 15 in 1200 in the other. "
        "This gives the rate ratio and the rate difference.",
        "comparing two rates from their counts and times (poisson.test).",
        'sdata.compare_rates(events=[30, 15], time=[1100, 1200], names=["ward B", "ward A"])',
        who="R"),
    'table.compare_risks show="attributable fractions"': Step(
        "How many infections go with the ward",
        "A second, made-up practice table has patients in two wards. The attributable fraction is the share of "
        "infections in ward B beyond what ward A's risk would give. It would be the ward's doing only if the ward "
        "were the cause, and here the interval includes 0.",
        "attributable fractions (epi.2by2).",
        'clinic = sdata.get_example("clinic")\n'
        'clinic.compare_risks("infected", for_each_group_in="ward", against="ward A", show="attributable fractions")',
        who="R (epiR)"),
    "table.compare_balanced_groups_of": Step(
        "Compare groups made more alike",
        "A third, made-up practice table has people who did or did not join a job course, and the two groups differ "
        'in age, schooling and earlier earnings. effect_for="1" gives those who did not join weights that make them '
        "more like those who did. Look at the balance table before the answer: here the earnings of 1974 (re74) stay "
        "0.2 apart, so the groups are not fully alike.",
        "weighting for balance and checking it (weightit, bal.tab).",
        'jobs = sdata.get_example("job_training")\n'
        'jobs.compare_balanced_groups_of("re78", for_each_group_in="treat", effect_for="1",\n'
        '                                allowing_for=["age", "educ", "race", "married", "nodegree", "re74", "re75"])',
        who="R (WeightIt, cobalt)"),
    # ---------------------------------------------------------------- 16.2 Combining studies
    "table.combine_studies": Step(
        "Combine many studies into one answer",
        "Each row is a made-up trial of the BCG vaccine against TB. This gives each trial's risk ratio and one "
        "combined risk ratio, with how much the trials differ.",
        "random-effects meta-analysis (rma).",
        'result = table.combine_studies(names="trial", events=["tb_vaccinated", "tb_unvaccinated"],\n'
        '                               out_of=["vaccinated", "unvaccinated"])\n'
        "short = result.make_copy()\n"
        'short.keep_columns("study", "estimate", "estimate 95 % CI low", "estimate 95 % CI high", "weight %")\n'
        "short.show()",
        who="R (metafor)"),
    'table.combine_studies test_method="mantel-haenszel"': Step(
        "The Mantel-Haenszel way",
        'test_method="mantel-haenszel" combines the trials with one common effect, weighted by their counts. It '
        "takes every trial to have the same true effect. These trials differ a lot (I-squared 87 %), so its narrow "
        "interval is too sure.",
        "the Mantel-Haenszel method (rma.mh).",
        'table.combine_studies(names="trial", events=["tb_vaccinated", "tb_unvaccinated"],\n'
        '                      out_of=["vaccinated", "unvaccinated"], test_method="mantel-haenszel")',
        who="R (metafor)"),
    "table.combine_studies interval_by=": Step(
        "Another kind of interval",
        "interval_by=\"normal\" uses the plain normal interval for the combined effect instead of the default.",
        "the interval of the combined effect (rma with test=).",
        'table.combine_studies(names="trial", events=["tb_vaccinated", "tb_unvaccinated"],\n'
        '                      out_of=["vaccinated", "unvaccinated"], interval_by="normal")',
        who="R (metafor)"),
    "table.combine_studies for_each_group_in=": Step(
        "Do groups of studies differ",
        "The trials chose in different ways who got the vaccine: by chance, by turns, or by a system. "
        "for_each_group_in= combines each group of trials and tests whether the groups differ.",
        "subgroup analysis (rma with a moderator).",
        'table.combine_studies(names="trial", events=["tb_vaccinated", "tb_unvaccinated"],\n'
        '                      out_of=["vaccinated", "unvaccinated"], for_each_group_in="allocation")',
        who="R (metafor)"),
    "draw_funnel_plot": Step(
        "A funnel plot",
        "Each dot is a trial: its effect across, and small trials at the bottom. Small trials missing on one side "
        "can mean that some results were never published. Here many dots lie outside the dashed lines, because the "
        "trials differ by more than chance.",
        "the funnel plot (funnel).",
        "chart = sdata.chart(result)\n"
        'chart.draw_funnel_plot(x="estimate", y="standard error")\n'
        'chart.save("funnel_plot.png")',
        who="R (metafor)"),
    "doc:draw_forest_plot (home: matplotlib) - metafor": Step(
        "A forest plot",
        "Each trial is a square with its interval, sized by its weight; the combined effect is a diamond.",
        "the numbers of the forest plot (rma), drawn by matplotlib.",
        "chart = sdata.chart(result)\n"
        'chart.draw_forest_plot(x="estimate", y="study", size="weight %")\n'
        'chart.save("forest_plot.png")',
        who="R (metafor)"),
    # ---------------------------------------------------------------- 17.1 Survival curves and models
    "table.find_survival_over_time allowing_for=": Step(
        "Survival with age allowed for",
        "The groups may differ in age. allowing_for= gives the survival each group would have if both had the ages "
        "of all patients, here after 365 days.",
        "adjusted survival curves (adjustedsurv).",
        'adjusted = table.find_survival_over_time(time="days", event="died", for_each_group_in="treatment",\n'
        '                                         allowing_for=["age"], at_time_points=[365])\n'
        "adjusted.show()",
        who="R (survival, adjustedCurves, riskRegression)"),
    "draw_survival_curves allowing_for=": Step(
        "Draw the adjusted survival curves",
        "The same curves with age allowed for, one line for each treatment.",
        "adjusted survival curves, for the chart (adjustedsurv).",
        "chart = sdata.chart(table)\n"
        'chart.draw_survival_curves(time="days", event="died", colour="treatment", allowing_for=["age"])\n'
        'chart.save("adjusted_survival.png")',
        who="R (survival, adjustedCurves, riskRegression)"),
    'table.find_survival_over_time test_method="life table"': Step(
        "A life table",
        "A life table counts the patients alive, dying and leaving in each year, instead of at each death.",
        "the life table (lifetab).",
        'table.find_survival_over_time(time="days", event="died", for_each_group_in="treatment", '
        'test_method="life table",\n'
        "                              at_time_points=[0, 365, 730])",
        who="R (KMsurv)"),
    "table.find_survival_over_time average_time_up_to=": Step(
        "The average time alive up to a day",
        "average_time_up_to=700 gives the average number of days lived in the first 700 days, the restricted mean.",
        "the restricted mean survival time (survfit with rmean).",
        'table.find_survival_over_time(time="days", event="died", for_each_group_in="treatment", '
        "average_time_up_to=700)",
        who="R (survival)"),
    "table.compare_survival average_time_up_to=": Step(
        "Compare the average time alive",
        "This compares the restricted means of the two treatments: how many days more, on average, in the first "
        "700 days.",
        "comparing restricted mean survival times (rmst2).",
        'table.compare_survival(time="days", event="died", for_each_group_in="treatment", average_time_up_to=700)',
        who="R (survRM2)"),
    "table.explain_survival distribution=": Step(
        "A survival model with a named shape",
        "distribution=\"weibull\" says how the risk changes over time, so the model can also tell the time to "
        "death directly.",
        "parametric survival models (survreg).",
        'table.explain_survival(time="days", event="died", using=["age"], distribution="weibull")',
        who="R (survival)"),
    "doc:the Cox proportional-hazards check and Harrell's C - survival": Step(
        "Check the Cox model",
        "The Cox model gives hazard ratios. R adds a note when a hazard ratio seems to change over time, and "
        "Harrell's C: how often the model ranks two patients the right way.",
        "the proportional-hazards check and the concordance (cox.zph, concordance).",
        'table.explain_survival(time="days", event="died", using=["treatment", "age"])',
        who="R (survival)"),
    "sdata.get_example from_r_package=": Step(
        "A practice table from an R package",
        "R packages come with tables of their own. from_r_package= reads one from the installed package; nothing "
        "is downloaded.",
        "reading a table that comes with an R package (data).",
        'lung = sdata.get_example("lung", from_r_package="survival")\n'
        "lung.show_first_rows(3)",
        who="R (survival)"),
    # ---------------------------------------------------------------- 17.2 Competing risks
    "table.find_risk_over_time": Step(
        "The risk of resistant bacteria by day 30",
        "Going home first stops a patient from catching resistant bacteria in hospital. This gives the risk by day "
        "30 in each ward, with going home as a competing event.",
        "cumulative incidence with competing risks (survfit with several events).",
        'table.find_risk_over_time(time="time", event="event", value="first_esbl", competing_with="discharged",\n'
        '                          for_each_group_in="ward", at_time_points=[30])',
        who="R (survival)"),
    "draw_risk_curves": Step(
        "Draw risk curves",
        "A risk curve rises from 0: the chance of having had the event by each day. Here going home only ends the "
        "time a patient is watched, so the curves rise too high: at home a patient can no longer catch the bacteria "
        "in hospital.",
        "drawing cumulative incidence curves (survfit).",
        "risk = sdata.chart(table)\n"
        'risk.draw_risk_curves(time="time", event="event", value="first_esbl", colour="ward")\n'
        'risk.save("risk_without_competing.png")',
        who="R (survival)"),
    "draw_risk_curves competing_with=": Step(
        "Draw risk curves with a competing event",
        "Now going home counts as an event of its own that can come first. These curves are lower, and they are the "
        "ones to report.",
        "drawing cumulative incidence curves with competing risks (survfit with several events).",
        "risk = sdata.chart(table)\n"
        'risk.draw_risk_curves(time="time", event="event", value="first_esbl", competing_with="discharged", '
        'colour="ward")\n'
        'risk.save("risk_with_competing.png")',
        who="R (survival)"),
    "table.compare_survival competing_with=": Step(
        "Compare the risk between wards",
        "Gray's test compares the risk curves of the wards, with going home as a competing event.",
        "Gray's test (cuminc).",
        'table.compare_survival(time="time", event="event", value="first_esbl", competing_with="discharged",\n'
        '                       for_each_group_in="ward")',
        who="R (cmprsk)"),
    'table.explain_survival test_method="fine-gray"': Step(
        "Which columns go with a higher risk",
        "The Fine-Gray model gives a ratio for each column, for the risk of the event when the competing event is "
        "allowed for.",
        "the Fine-Gray model (crr).",
        'table.explain_survival(time="time", event="event", value="first_esbl", competing_with="discharged",\n'
        '                       using=["age"], test_method="fine-gray")',
        who="R (cmprsk)"),
    # ---------------------------------------------------------------- 18.1 How many do I need
    "doc:find_how_many_needed and find_chance_of_finding for ANOVA, chi-square, correlations - pwr": Step(
        "How many for three groups",
        "A study will compare three groups with an ANOVA. For a medium difference (Cohen's f of 0.25) this gives "
        "the people needed in each group.",
        "sample sizes for ANOVA, chi-square and correlation (pwr.anova.test).",
        'sdata.find_how_many_needed(for_test="compare_averages", groups=3, effect_size=0.25)',
        who="R (pwr)"),
    "doc:equivalence - TOSTER": Step(
        "How many to show two groups are the same",
        "Sometimes the aim is to show that two treatments are the same within 5 points. same_within= plans for that.",
        "sample sizes for equivalence tests (power_t_TOST).",
        "sdata.find_how_many_needed(same_within=5, spread=10)",
        who="R (TOSTER)"),
    "sdata.find_how_many_needed interval_width=": Step(
        "How many for a narrow interval",
        "Instead of a test, plan the width: a percent near 30 % known within an interval 10 points wide.",
        "sample sizes for the width of an interval (prec_prop).",
        "sdata.find_how_many_needed(interval_width=10, percents=[30])",
        who="R (presize)"),
    "sdata.find_how_many_needed for_test=": Step(
        "How many for a survival study",
        "for_test=\"compare_survival\" first finds the deaths needed for a hazard ratio of 0.7, then the people, if "
        "30 % and 40 % of the groups die.",
        "sample sizes for survival studies (nEvents).",
        'sdata.find_how_many_needed(for_test="compare_survival", effect_size=0.7, percents=[30, 40])',
        who="R (gsDesign, powerSurvEpi)"),
    "sdata.find_how_many_needed test_method=": Step(
        "The same with Freedman's formula",
        "test_method=\"freedman\" uses another formula for the same question, so you can compare the two answers.",
        "Freedman's sample size for survival (ssizeCT.default).",
        'sdata.find_how_many_needed(for_test="compare_survival", effect_size=0.7, percents=[30, 40], '
        'test_method="freedman")',
        who="R (powerSurvEpi)"),
    "sdata.find_how_many_needed outcome=": Step(
        "How many for a yes-or-no model",
        'outcome="yes or no" plans a logistic regression: half the people have the outcome, and each standard '
        "deviation more of the dose multiplies the odds by 1.5. power=0.95 asks for a 95 % chance of finding that.",
        "sample sizes for logistic regression (power.z.logistic).",
        'sdata.find_how_many_needed(for_test="explain", outcome="yes or no", using=["dose"], percents=[50],\n'
        "                           effect_size=1.5, power=0.95)",
        who="R (pwrss)"),
    # ---------------------------------------------------------------- 18.2 Planning an experiment
    "sdata.make_design_table": Step(
        "A design table for an experiment",
        "Two temperatures and two salinities, each pair 3 times, in a random order: this lists every run.",
        "a completely randomised design (design.ab).",
        'plan = sdata.make_design_table({"temperature": [10, 20], "salinity": [30, 35]}, repeats=3, with_seed=1)\n'
        "plan.show()",
        who="R (agricolae)"),
    'sdata.make_design_table of_kind="randomised blocks"': Step(
        "Runs in blocks",
        "of_kind=\"randomised blocks\" puts each full set of runs in its own block, such as one day, in a random "
        "order inside the block.",
        "a randomised complete block design (design.ab with design=\"rcbd\").",
        'plan = sdata.make_design_table({"temperature": [10, 20], "salinity": [30, 35]}, repeats=3,\n'
        '                               of_kind="randomised blocks", with_seed=1)\n'
        "plan.show()",
        who="R (agricolae)"),
    'sdata.make_design_table of_kind="latin square"': Step(
        "A Latin square",
        "Four varieties in a grid of rows and columns, each once in every row and every column.",
        "a Latin square design (design.lsd).",
        'plan = sdata.make_design_table({"variety": ["A", "B", "C", "D"]}, of_kind="latin square", with_seed=1)\n'
        "plan.show()",
        who="R (agricolae)"),
    'sdata.make_design_table of_kind="split plot"': Step(
        "A split-plot design",
        "Watering is hard to change, so it goes on big plots, and the varieties on smaller plots inside them.",
        "a split-plot design (design.split).",
        'plan = sdata.make_design_table({"irrigation": ["dry", "wet"], "variety": ["A", "B", "C"]}, repeats=2,\n'
        '                               of_kind="split plot", whole_plots="irrigation", with_seed=1)\n'
        "plan.show()",
        who="R (agricolae)"),
    "sdata.make_random_assignments": Step(
        "A randomisation list",
        "At least 20 people go to group A or B in blocks of 4 or 6, so the groups stay about the same size along the "
        "way. The last block is completed, so this list has 22 places.",
        "block randomisation (blockrand).",
        'places = sdata.make_random_assignments(how_many=20, groups=["A", "B"], in_blocks_of=[4, 6], with_seed=1)\n'
        "places.show()",
        who="R (blockrand)"),
    # ---------------------------------------------------------------- 18.3 Survey answers with weights
    "table.use_survey_design": Step(
        "Tell simplydata how the sample was drawn",
        "Each school stands for many schools (weight), the schools were drawn by type (strata), and the number of "
        "schools of each type is known. The words after this use the design.",
        "a survey design (svydesign).",
        'table.use_survey_design(weights="weight", strata="school_type", population_sizes="schools_of_type")',
        who="R (survey)"),
    "table.count_rows after use_survey_design()": Step(
        "How many schools there are, by award",
        "With the design, the counts are for all the schools, not only the sampled ones.",
        "weighted counts with their standard errors (svytable, svytotal).",
        'table.count_rows(for_each_group_in="award")',
        who="R (survey)"),
    "table.find_average_of after use_survey_design()": Step(
        "The average score of all schools",
        "The average uses the weights, and its standard error allows for how the sample was drawn.",
        "the survey average (svymean).",
        'table.find_average_of("score_2000")',
        who="R (survey)"),
    "table.find_total_of after use_survey_design()": Step(
        "The total number of pupils",
        "The total of pupils in all the schools of the area, from the sampled schools.",
        "the survey total (svytotal).",
        'table.find_total_of("pupils")',
        who="R (survey)"),
    "table.find_median_of after use_survey_design()": Step(
        "The median score",
        "The median with the weights, with its interval.",
        "survey percentiles (svyquantile).",
        'table.find_median_of("score_2000")',
        who="R (survey)"),
    "table.find_percentile_of after use_survey_design()": Step(
        "The 90th percentile",
        "The score that 90 % of all schools stay below.",
        "survey percentiles (svyquantile).",
        'table.find_percentile_of("score_2000", 90)',
        who="R (survey)"),
    "table.find_percent_of_rows_where after use_survey_design()": Step(
        "The percent of schools that met the target",
        "This gives the percent of all schools that met their target, with its interval.",
        "a survey percent (svyciprop).",
        'table.find_percent_of_rows_where("met_target", is_equal_to="yes")',
        who="R (survey)"),
    "table.compare_averages_of after use_survey_design()": Step(
        "Compare averages with the design",
        "Do schools with an award score higher? The test allows for the weights and the strata.",
        "the survey t-test (svyttest).",
        'table.compare_averages_of("score_2000", for_each_group_in="award")',
        who="R (survey)"),
    "table.compare_counts_of after use_survey_design()": Step(
        "Compare counts with the design",
        "Do the kinds of school differ in how often they got an award? The chi-square test is corrected for the "
        "design.",
        "the survey chi-square test (svychisq).",
        'table.compare_counts_of("award", for_each_group_in="school_type")',
        who="R (survey)"),
    "table.explain after use_survey_design()": Step(
        "A model with the design",
        "The score explained by the share of pupils learning English and of pupils with free meals, with the "
        "design allowed for.",
        "survey regression (svyglm).",
        'table.explain("score_2000", using=["english_learners", "free_meals"])',
        who="R (survey)"),
    # ---------------------------------------------------------------- 19.1 How diverse is each sample
    "table.add_diversity_columns": Step(
        "How diverse is each sample",
        "This adds three columns: how many genes were found (richness), and two diversity numbers that also look at "
        "how even the counts are.",
        "richness and the Shannon and Simpson diversity (specnumber, diversity).",
        "table.add_diversity_columns(columns=genes)\n"
        'table.show_first_rows(3)',
        who="R (vegan)"),
    "draw_richness_curves": Step(
        "Richness curves",
        "Each line shows how many genes you would find in fewer reads. A line that is still rising means more genes "
        "are left to find.",
        "rarefaction curves (rarecurve).",
        "chart = sdata.chart(table)\n"
        "chart.draw_richness_curves(columns=genes)\n"
        'chart.save("richness_curves.png")',
        who="R (vegan)"),
    "table.add_log_ratio_columns": Step(
        "Log ratios for counts that are parts of a whole",
        "Gene counts depend on how many reads a sample got. The centred log ratio compares each gene with the "
        "others in its sample; zeros are replaced first.",
        "zero replacement and centred log ratios (cmultRepl, clr).",
        "table.add_log_ratio_columns(columns=genes)\n"
        'table.show_first_rows(3)',
        who="R (zCompositions, compositions)"),
    'table.find_distances_between_rows measure="aitchison"': Step(
        "Distances between samples",
        "The Aitchison distance is the distance between the log ratios of two samples.",
        "the Aitchison distance (vegdist with method=\"aitchison\").",
        'table.find_distances_between_rows(columns=genes, measure="aitchison")',
        who="R (vegan, zCompositions)"),
    # ---------------------------------------------------------------- 19.2 Maps of samples
    "table.add_principal_coordinates": Step(
        "A map of the samples",
        "Principal coordinates place the samples on a map so that samples with alike genes are close. The two new "
        "columns, PCo1 and PCo2, are the map: each dot is a sample, coloured by its site.",
        "principal coordinates analysis (wcmdscale).",
        "shares.add_principal_coordinates(columns=genes)\n"
        "chart = sdata.chart(shares)\n"
        'chart.draw_dots(x="PCo1", y="PCo2", colour="site")\n'
        'chart.save("map_of_samples.png")',
        who="R (vegan)"),
    "table.add_nmds": Step(
        "A map that keeps the order of distances",
        "NMDS tries many maps and keeps the one where the order of the distances is best kept. The stress says how "
        "well: here 0.16, so do not read much into small details.",
        "non-metric multidimensional scaling (metaMDS).",
        'shares.add_nmds(columns=genes, measure="bray-curtis")\n'
        "chart = sdata.chart(shares)\n"
        'chart.draw_dots(x="NMDS1", y="NMDS2", colour="site")\n'
        'chart.save("nmds_map.png")',
        who="R (vegan)"),
    "table.add_correspondence_axes": Step(
        "Correspondence axes",
        "Correspondence analysis makes a map from the profile of each sample, the share of each gene in it. This "
        "adds its first two axes as columns.",
        "correspondence analysis (cca).",
        "shares.add_correspondence_axes(columns=genes)",
        who="R (vegan)"),
    'table.add_clusters how_many="automatic"': Step(
        "Let the data choose the number of clusters",
        'how_many="automatic" tries several numbers of clusters and keeps the best by the silhouette. The best is 3 '
        "here, but its silhouette is only 0.26: the clusters are weak.",
        "hierarchical clusters and the silhouette (hclust, silhouette).",
        'shares.add_clusters(columns=genes, how_many="automatic", test_method="hierarchical", '
        'measure="bray-curtis",\n'
        '                    name="cluster_auto")',
        who="R (vegan, cluster)"),
    "table.add_clusters measure=": Step(
        "Clusters by an ecology distance",
        'measure="bray-curtis" uses the distance ecologists use for counts and shares, here with four clusters, as '
        "many as there are sites. The count shows that the clusters are not the same as the sites.",
        "Bray-Curtis distances for clustering (vegdist).",
        'shares.add_clusters(columns=genes, how_many=4, test_method="hierarchical", measure="bray-curtis")\n'
        'counts = shares.count_each("cluster", for_each_group_in="site")\n'
        "counts.show()",
        who="R (vegan)"),
    "table.add_axes_that_separate_groups": Step(
        "Axes that separate the sites",
        "Linear discriminant analysis finds the mixes of temperature, salinity and reads that best tell the sites "
        "apart. The reads are how much of each sample was read, so part of the answer can come from the laboratory "
        "and not from the site.",
        "linear discriminant analysis (lda).",
        'table.add_axes_that_separate_groups(columns=["temperature", "salinity", "reads"], for_each_group_in="site")',
        who="R (MASS)"),
    # ---------------------------------------------------------------- 19.3 Do the groups differ in make-up
    "table.compare_profiles_of": Step(
        "Do the sites differ in their genes",
        "PERMANOVA tests whether the gene make-up differs between the sites, by shuffling the samples.",
        "PERMANOVA (adonis2).",
        'shares.compare_profiles_of(genes, for_each_group_in="site")',
        who="R (vegan)"),
    'table.compare_profiles_of test_method="anosim"': Step(
        "The same question with ANOSIM",
        "ANOSIM compares the ranks of the distances within and between sites.",
        "analysis of similarities (anosim).",
        'shares.compare_profiles_of(genes, for_each_group_in="site", test_method="anosim")',
        who="R (vegan)"),
    'table.compare_profiles_of show="contributions"': Step(
        "Which genes make the difference",
        "show=\"contributions\" lists how much each gene adds to the difference between the sites.",
        "similarity percentages (simper).",
        'shares.compare_profiles_of(genes, for_each_group_in="site", show="contributions")',
        who="R (vegan)"),
    'table.compare_profiles_of measure="aitchison"': Step(
        "PERMANOVA on log ratios",
        'measure="aitchison" compares the sites on the log ratios, which suits counts that are parts of a whole. It '
        "takes the counts themselves, so this step uses the first table again.",
        "PERMANOVA with the Aitchison distance (adonis2, cmultRepl).",
        'table.compare_profiles_of(genes, for_each_group_in="site", measure="aitchison")',
        who="R (vegan, zCompositions)"),
    "table.explain_profiles_of": Step(
        "Explain the make-up by the water",
        "Redundancy analysis asks how much of the gene make-up temperature and salinity explain: together about a "
        "third. Each is also tested with the other allowed for: temperature is linked with the make-up (p = 0.034), "
        "salinity not clearly (p = 0.138).",
        "distance-based redundancy analysis (dbrda).",
        'shares.explain_profiles_of(genes, using=["temperature", "salinity"])',
        who="R (vegan)"),
    "table.find_correlation_between_profiles": Step(
        "Do two sets of columns go together",
        "The Mantel test asks whether samples far apart in genes are also far apart in temperature and salinity.",
        "the Mantel test (mantel).",
        'shares.find_correlation_between_profiles(first=genes, second=["temperature", "salinity"])',
        who="R (vegan)"),
    # ---------------------------------------------------------------- 20.1 The 100-year sea level
    "table.find_return_levels_of": Step(
        "The 100-year sea level",
        "The highest sea level of each year is used to find the level reached on average once in 100 years.",
        "return levels from the generalised extreme value distribution (fevd, return.level).",
        'table.find_return_levels_of("sea_level", once_in=[100], sorted_by="year")',
        who="R (extRemes)"),
    'table.fit_distribution_to distribution="gev"': Step(
        "Fit the extreme value distribution",
        "This fits the GEV distribution to the yearly highest levels and gives its three numbers.",
        "fitting the GEV distribution (fevd).",
        'table.fit_distribution_to("sea_level", distribution="gev").turn_into_table()',
        who="R (extRemes)"),
    "draw_threshold_check": Step(
        "Choose a threshold for heavy rain",
        "A second practice table has the made-up daily rain of ten years. The chart helps to choose the level above "
        "which rain counts as extreme. From a good level on, the upper line is about straight and the shapes below "
        "stay about the same.",
        "threshold choice plots (threshrange.plot).",
        'rain = sdata.get_example("rain")\n'
        "chart = sdata.chart(rain)\n"
        'chart.draw_threshold_check(x="rain", between=[10, 30])\n'
        'chart.save("rain_threshold.png")',
        who="R (extRemes)"),
    'table.fit_distribution_to distribution="generalised pareto"': Step(
        "Fit the rain above the threshold",
        "This keeps the days with more than 20 mm and fits the generalised Pareto distribution to the rain above "
        "20 mm.",
        "fitting the generalised Pareto distribution (fevd with type=\"GP\").",
        'rain.keep_rows_where("rain > 20")\n'
        'rain.add_column("excess", "rain - 20")\n'
        'rain.fit_distribution_to("excess", distribution="generalised pareto").turn_into_table()',
        who="R (extRemes)"),
    # ---------------------------------------------------------------- 20.2 Directions and nearby places
    'table.compare_shape_to shape="even around the circle"': Step(
        "Is there a preferred direction",
        "The current at each station flows in a direction from 0 to 360 degrees. This tests whether the directions "
        "spread evenly around the circle.",
        "tests of uniform directions (rayleigh.test).",
        'table.compare_shape_to("current_direction", shape="even around the circle", full_turn=360)',
        who="R (circular)"),
    "table.find_autocorrelation_of x=": Step(
        "Are nearby stations alike",
        "Moran's I asks whether stations close together have similar zinc levels. Here every pair of stations "
        "counts, near pairs more than far ones. The answer, 0.174, is above the -0.017 of no pattern.",
        "Moran's I (moran.test).",
        'table.find_autocorrelation_of("zinc", x="east", y="north")',
        who="R (spdep, sf)"),
    "table.find_autocorrelation_of nearest=": Step(
        "Neighbours as the nearest six",
        "nearest=6 counts only each station's six nearest stations as its neighbours. Moran's I rises from 0.174 to "
        "0.445, because far stations no longer count. So always say which neighbours you chose.",
        "k nearest neighbours (knearneigh).",
        'table.find_autocorrelation_of("zinc", x="east", y="north", nearest=6)',
        who="R (spdep, sf)"),
    "table.find_autocorrelation_of on_globe=": Step(
        "Distances on the globe",
        "on_globe=True uses longitude and latitude and measures distances on the curved Earth.",
        "great-circle distances (st_distance).",
        'table.find_autocorrelation_of("zinc", x="lon", y="lat", on_globe=True)',
        who="R (spdep, sf)"),
    "table.find_variogram_of": Step(
        "How far apart places are still alike",
        "The variogram shows how different zinc levels are at each distance, and where they stop being alike.",
        "the empirical variogram (variogram).",
        'table.find_variogram_of("zinc", x="east", y="north")',
        who="R (gstat, sf)"),
    "draw_variogram": Step(
        "Draw the variogram",
        "The dots rise with distance and level off where nearby places are no longer alike.",
        "the variogram, for the chart (variogram, fit.variogram).",
        "chart = sdata.chart(table)\n"
        'chart.draw_variogram("zinc", x="east", y="north")\n'
        'chart.save("zinc_variogram.png")',
        who="R (gstat, sf)"),
    # ---------------------------------------------------------------- 21.1 Trend, steadiness, change points
    "table.find_trend_of": Step(
        "Is there a trend",
        "This keeps one museum. The Mann-Kendall test asks whether visitors go up or down over the years, and Sen's "
        "slope says how fast. Each month is like the one before it and the season is still in, so the p-value is too "
        "small and the interval too narrow, as the answer says.",
        "the Mann-Kendall test and Sen's slope (mk.test, sens.slope).",
        'table.keep_rows_where("museum", is_equal_to="Harbour Museum")\n'
        'table.find_trend_of("visitors", sorted_by="month")',
        who="R (trend)"),
    "table.check_steady_over_time": Step(
        "Is the series steady",
        "Two tests ask whether the series keeps the same level over time, which many forecasts need.",
        "the KPSS and augmented Dickey-Fuller tests (ur.kpss, adf.test).",
        'table.check_steady_over_time("visitors", sorted_by="month")',
        who="R (urca, tseries)"),
    "table.find_change_points_in": Step(
        "Where does the series change",
        "A second, made-up practice table has the nitrate in a river on each day. The word finds the day the average "
        "jumps to a new level: at Station B it drops on 1 April 2025, when a new treatment works opened. Take a "
        "season out first; on the visitors this word would only find each summer.",
        "change point detection (cpt.mean).",
        'river = sdata.get_example("river")\n'
        'river.keep_rows_where("station", is_equal_to="Station B")\n'
        'river.find_change_points_in("nitrate", sorted_by="date")',
        who="R (changepoint)"),
    'table.add_smoothed_column test_method="loess", interval=': Step(
        "A smooth line with its interval",
        "This numbers the months, then adds a LOESS smooth of the visitors with a 95 % interval.",
        "LOESS smoothing with intervals (loess, predict).",
        'table.add_row_number_column("month_number")\n'
        'table.add_smoothed_column("smooth", from_column="visitors", sorted_by="month_number", test_method="loess", '
        "interval=95)\n"
        "table.show_first_rows(3)",
        who="R"),
    'draw_smooth_line test_method="loess", with_confidence_band=': Step(
        "Draw the smooth line",
        "The dots are the months and the line is the LOESS smooth with its band. The line shows the slow growth and "
        "passes through the middle of the seasons.",
        "the LOESS line, for the chart (loess).",
        'chart = sdata.chart(table).draw_dots(x="month_number", y="visitors")\n'
        'chart.draw_smooth_line(test_method="loess", with_confidence_band=True)\n'
        'chart.save("visitors_loess.png")',
        who="R"),
    'draw_smooth_line test_method="spline"': Step(
        "A smoothing spline",
        'test_method="spline" draws a smoothing spline; smoothness="auto" lets R choose how smooth. Here R chooses a '
        "line that follows every summer, because the months form a regular wave.",
        "smoothing splines (smooth.spline).",
        'chart = sdata.chart(table).draw_dots(x="month_number", y="visitors")\n'
        'chart.draw_smooth_line(test_method="spline", smoothness="auto")\n'
        'chart.save("visitors_spline.png")',
        who="R"),
    # ---------------------------------------------------------------- 21.2 Forecasts
    'table.forecast order="automatic"': Step(
        "Forecast each museum",
        "order=\"automatic\" lets R choose the ARIMA model for each museum, with a season of 12 months.",
        "automatic ARIMA forecasts (auto.arima, forecast).",
        'table.forecast("visitors", sorted_by="month", test_method="arima", order="automatic", repeats_every=12,\n'
        '               for_each_group_in="museum")',
        who="R (forecast)"),
    'table.forecast trend="automatic", season="automatic"': Step(
        "Exponential smoothing chosen by the data",
        "This keeps one museum. trend= and season= let R choose whether the forecast has a trend and a season. The "
        "answer says that the leftover errors still hold a pattern, so another method may do better; step 6 compares "
        "some.",
        "automatic exponential smoothing (ets).",
        'table.keep_rows_where("museum", is_equal_to="Harbour Museum")\n'
        'table.forecast("visitors", sorted_by="month", repeats_every="year", trend="automatic", season="automatic",\n'
        "               steps_ahead=6)",
        who="R (forecast)"),
    'table.forecast test_method="season removed first"': Step(
        "Take the season out first",
        "This takes out the season, forecasts what is left, and puts the season back.",
        "forecasts after a seasonal split (stlf).",
        'table.forecast("visitors", sorted_by="month", repeats_every="year", test_method="season removed first",\n'
        "               steps_ahead=6)",
        who="R (forecast)"),
    "draw_forecast": Step(
        "Draw a forecast",
        "The line is the past. After it come the next 12 months, with their intervals as the shaded part.",
        "the forecast, for the chart (forecast).",
        'chart = sdata.chart(table).draw_lines(x="month", y="visitors")\n'
        'chart.draw_forecast(steps_ahead=12, repeats_every="year")\n'
        'chart.save("visitors_forecast.png")',
        who="R (forecast)"),
    "table.compare_forecasts_for": Step(
        "Which forecast was best",
        "Each method forecasts the last months from the months before them, and the errors are compared.",
        "comparing forecast accuracy (accuracy).",
        'table.compare_forecasts_for("visitors", sorted_by="month", repeats_every="year")',
        who="R (forecast)"),
    "nums.forecast": Step(
        "Forecast a list of numbers",
        "A list of monthly numbers can be forecast too, here the next 12 months.",
        "forecasting a series (forecast).",
        'numbers = table.get_column("visitors")\n'
        "numbers.forecast(steps_ahead=12, repeats_every=12)",
        who="R (forecast)"),
    "table.forecast using=": Step(
        "A forecast with a second column",
        "A second, made-up practice table has a machine signal and its vibration. using= gives the vibration to the "
        "model, and the second forecast leaves it out; both are checked on the last 12 readings. The average error "
        "(MAE) is 0.493 with the vibration and 0.466 without it, so here it does not make the forecast better.",
        "ARIMA with extra columns (Arima with xreg).",
        'sensor = sdata.get_example("sensor")\n'
        'sensor.forecast("signal", sorted_by="time", test_method="arima", order=(1, 0, 0), using=["vibration"],\n'
        "                check_on_last=12)\n"
        'sensor.forecast("signal", sorted_by="time", test_method="arima", order=(1, 0, 0), check_on_last=12)',
        who="R (forecast)"),
    'doc:find_spectrum_of(test_method="lomb-scargle") - lomb': Step(
        "Cycles in readings at uneven times",
        "This keeps a random half of the readings, so the times between them are uneven. The Lomb-Scargle method "
        "still finds the strongest cycles, near 5, 20 and 50 a second.",
        "the Lomb-Scargle periodogram (lsp).",
        "sensor.keep_random_rows(500, with_seed=1)\n"
        'sensor.find_spectrum_of("signal", sorted_by="time", test_method="lomb-scargle")',
        who="R (lomb)"),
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
        _read("marks", "the made-up marks of 18 students in three subjects."),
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
        _read("fjord_stations", "eight places where samples were taken in a made-up fjord. Its column names have spaces, "
              "capitals and signs, as real files often do."),
        "You can keep or remove columns by name or by place, rename one or several columns, make every column "
        "name plain, and move columns. undo() takes back a step you do not want to keep."),
    "pandas/04_choosing_rows": ProgramText(
        "It keeps and removes rows: by a condition, the first or last rows, rows by their places, rows at random, "
        "and the rows with the biggest or smallest values.",
        _read("marks", "the made-up marks of 18 students in three subjects."),
        "You can keep or remove the rows that match a condition, keep the first or last rows, choose rows by their "
        "places, turn the table upside down, pick rows at random, and keep or remove the rows with the biggest or "
        "smallest values, also in each group.",
        "keep_rows_where() has many conditions, such as is_between=, is_one_of=, contains= and starts_with=. "
        "keep_last_rows() takes for_each_group_in= as keep_first_rows() does."),
    "pandas/05_repeated_unusual_rows_and_groups": ProgramText(
        "It finds and removes repeated rows, repeats rows by a count, finds and removes unusual values, and keeps "
        "or removes whole groups.",
        _read("school", "180 made-up pupils in 12 schools, with their hours of study, sleep, marks and days away from "
              "school."),
        "You can remove and show repeated rows, repeat each row by a count, show and remove outliers (also group "
        "by group), and keep or remove whole groups by a summary of the group."),
    "pandas/06_empty_cells": ProgramText(
        "It finds the empty cells of a table, draws a map of them, removes rows and columns with empty cells, "
        "and fills empty cells in different ways.",
        _read("shop", "the sales and the customers of two made-up shops on each day for 90 days. Some cells are empty."),
        "You can count the empty cells, show and draw them, remove rows and columns that are empty, fill empty "
        "cells with a summary, with the value before, or from another table, and mark where they were.",
        "fill_empty_cells_in() also takes with_value= (a value of your own) and with_the=\"average\", "
        "\"value below\" and more."),
    "pandas/07_changing_kinds_of_values": ProgramText(
        "It changes the kind of values in a column: text into numbers, numbers into text, text into dates, "
        "numbers into lengths of time, text into categories, and values into yes or no. Then it replaces values, "
        "rounds numbers and changes a column with a formula.",
        _read("marks", "the made-up marks of 18 students in three subjects."),
        "You can turn text into numbers, dates or categories in your order, turn numbers into text or lengths of "
        "time, turn values into yes or no, replace values, round numbers, and change a column with a formula.",
        "turn_into_text() takes written_like= to write dates the way you want, and round_numbers_in() takes "
        "significant_figures=."),
    "pandas/08_tidying_text": ProgramText(
        "It tidies text: extra spaces, small and capital letters, text backwards, and letters with accents.",
        _read("fruit", "how many of each fruit two made-up shops sold on five days, and the price."),
        "You can remove extra spaces, write text in small letters, capitals, title case or sentence case, swap "
        "the case, write text backwards, and write accented letters in one standard way."),
    "pandas/09_sorting_ranks_new_columns": ProgramText(
        "It sorts the rows, and adds new columns made from other columns: places, groups, z-scores, a summary "
        "across each row and row numbers. At the end it puts groups in your order on a chart.",
        _read("marks", "the made-up marks of 18 students in three subjects."),
        "You can sort rows, add places (ranks), groups, z-scores, a summary across each row and row numbers, and "
        "put the groups on a chart in the order you want."),
    "pandas/10_working_inside_text": ProgramText(
        "It works inside the text of a column: it takes parts of the text, splits it into columns or rows, "
        "replaces pieces, adds zeros or other characters, repeats text and breaks long text into lines.",
        Step("Read the practice table",
             "This reads the practice table fjord_samples: 60 water samples from a made-up fjord, with the station, the "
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
              "made-up stations."),
        "You can make a run of dates, add missing dates, round dates, change one part of each date, change the "
        "time zone, and work out the time followed from date columns.",
        "add_missing_dates() takes with_the=\"nearest\" to fill the new rows, and round_dates_in() takes "
        "to_the=\"hour\" and up_to=."),
    "pandas/12_row_after_row": ProgramText(
        "It adds columns that look at the rows before: the value before, the change, a running total, a rolling "
        "average, a smoothed copy, and numbers for runs of the same value.",
        Step("Read the practice table",
             "This reads the practice table shop: the sales and the customers of two made-up shops on each day for 90 "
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
        _read("marks", "the made-up marks of 18 students in three subjects.", "Every step below only reads the table."),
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
        _read("marks", "the made-up marks of 18 students in three subjects."),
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
        _read("marks", "the made-up marks of 18 students in three subjects."),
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
             "This saves the practice table shop (two made-up shops) as a CSV file, and reads it back with fast=True, so the table runs "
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
              "made-up stations."),
        "You can ask a table a question in SQL, where the table is called data, and ask a file a question without "
        "reading it first. A query may only read: it never writes a file or opens a web address."),
    "seaborn/01_first_charts_bars_lines": ProgramText(
        "It makes the first charts: it starts a chart from a table or from a list of numbers, and draws bars, "
        "lines and dots.",
        _read("marks", "the made-up marks of 18 students in three subjects."),
        "You can start a chart from a table, from the table itself or from a list of numbers, draw bars, lines and "
        "dots, give each group its own colour, and save the picture."),
    "seaborn/02_charts_how_values_spread": ProgramText(
        "It draws how the values spread: a histogram, boxes, violins, a heatmap and dashes.",
        _read("weather", "the temperature, the rain and the wind in three made-up cities in each month."),
        "You can draw a histogram, boxes, violins, a heatmap with numbers in it, and a dash for each value."),
    "seaborn/03_charts_sum_up_data": ProgramText(
        "It draws charts that sum up the data: bars of other summaries and with error bars, counts, smooth "
        "curves, shares, every value, group averages, what a line leaves over, and every pair of columns.",
        _read("marks", "the made-up marks of 18 students in three subjects."),
        "You can choose what a bar stands for, add error bars, count rows, draw density curves, cumulative "
        "shares, every value, rug lines, group averages, residuals, and every pair of number columns at once."),
    "seaborn/04_colours_shapes_legends": ProgramText(
        "It chooses colours and shapes, for one chart or for every chart, and places and adds to the legend.",
        Step("Read the practice table",
             "This reads the practice table island: the height of the ground at each point of a made-up map, east and "
             "north. Then it puts each point into a group, sea below 0 and land from 0, so the charts have groups "
             "to colour.",
             "reading a table from a file (here, a file that comes with simplydata).",
             'table = sdata.get_example("island")\n'
             'table.add_group_column("ground", from_column="height", cut_at=[0], names=["sea", "land"])\n'
             "table.show_first_rows(3)",
             who="pandas"),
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
        _read("marks", "the made-up marks of 18 students in 3 subjects, with the hours each studied and their height."),
        "You can show and save a chart, choose its size and its look, read back the numbers, the text, the axes "
        "and the look it drew, say in words what it shows, and hand it to matplotlib."),
    "matplotlib/02_going_back_copies_drawing": ProgramText(
        "It takes steps back and puts them back, copies a chart, starts it again, draws a line round the page "
        "and draws onto a matplotlib figure.",
        _read("marks", "the made-up marks of 18 students in 3 subjects, with the hours each studied and their height."),
        "You can undo and redo a step, copy a chart, start it again, draw a border round the page, and draw a "
        "chart onto a matplotlib figure that already exists."),
    "matplotlib/03_words_on_chart": ProgramText(
        "It writes the words of a chart: the title, a small title, a caption, the names of the axes, a note, names "
        "beside dots, numbers on bars and a letter in the corner, and it changes the size and the font of the text.",
        _read("marks", "the made-up marks of 18 students in 3 subjects, with the hours each studied and their height."),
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
        _read("marks", "the made-up marks of 18 students in 3 subjects, with the hours each studied and their height."),
        "You can place the ticks, write their numbers your way, turn the names along the axes, colour the frame, "
        "make a chart square, and keep one unit the same length on both axes."),
    "matplotlib/06_showing_hiding_ticks_frame": ProgramText(
        "It hides and shows the ticks, the small ticks and the frame of a chart. Each word has its opposite.",
        _read("marks", "the made-up marks of 18 students in 3 subjects, with the hours each studied and their height."),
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
        _read("fruit", "how many pieces of each fruit two made-up shops sold each day, and at what price."),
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
        _read("fruit", "how many pieces of each fruit two made-up shops sold each day, and at what price."),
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
    "scipy/01_comparing_averages_shapes": ProgramText(
        "It compares the averages of two groups, before and after, an average with a number, and the shape of the "
        "values with the bell shape and between groups.",
        _read("clinic", "200 made-up patients in two hospital wards, with their blood tests, pain scores and "
                        "infections."),
        "You can test whether two groups differ in their averages, whether values changed from before to after, "
        "whether an average differs from a number, whether values have the bell shape, and whether two groups "
        "differ in their whole shape."),
    "scipy/02_comparing_counts_rates": ProgramText(
        "It compares counts between groups, counts with the shares you expect, a table of counts you only have as "
        "numbers, and rates of events per unit of time.",
        _read("clinic", "200 made-up patients in two hospital wards, with their blood tests, pain scores and "
                        "infections."),
        "You can test counts between groups, counts against the shares you expect, a table of counts on its own, "
        "and rates per unit of time."),
    "scipy/03_summaries_intervals_correlation_z": ProgramText(
        "It finds several summaries at once, an interval for any summary, how strongly two columns go together, "
        "and z-scores.",
        _read("marks", "the made-up marks of 18 students in 3 subjects, with the hours each studied and their height."),
        "You can find several summaries at once, an interval for a summary of a column or a list, the correlation "
        "of two columns or two lists, and the z-score of each number."),
    "scipy/04_fitting_lines_curves": ProgramText(
        "It fits straight lines, bending curves and your own formulas to the points, draws them on charts, and finds "
        "the power that gives a bell shape.",
        _read("growth", "the population and the share of forest in four made-up countries over 25 years."),
        "You can fit a straight line, a curve or your own formula, draw them over the dots, draw any formula as a "
        "curve, and find the best power of a column."),
    "scipy/05_finding_lowest_point_solving": ProgramText(
        "It finds where a formula is lowest or highest, solves equations, works with named maths functions and "
        "polynomials, finds which input matters most, and pairs workers with jobs.",
        None,
        "You can find the lowest and the highest point of a formula, solve an equation, find the zeros of a named "
        "function, write a named polynomial, take a maths function of numbers, find which input matters most, pair "
        "rows with columns, and find the points and weights for an area."),
    "scipy/06_areas_volumes_paths": ProgramText(
        "It finds the area under a curve, the volume under a surface, the area so far of readings, and a path with "
        "known ends.",
        None,
        "You can find an area and a volume, turn readings into the area so far with straight lines or curves "
        "between them, and find a path between two known ends."),
    "scipy/07_values_between_known_points": ProgramText(
        "It estimates values between known points, in two directions and along one line, and makes a map of "
        "estimated values.",
        _read("island", "the height of a made-up island at each place of a grid, in metres; below 0 is the sea."),
        "You can estimate values between known points with flat or smooth triangles, make a map of them, and along "
        "one line join the points with a rational curve or one polynomial."),
    "scipy/08_smooth_curve_through_points": ProgramText(
        "It puts a smooth curve through points and asks it for values, slopes, areas and zeros, turns it into new "
        "curves, and shows how it is made.",
        _read("growth", "the population and the share of forest in four made-up countries over 25 years."),
        "You can put a smooth curve through points, find its value, slope, area and zeros, turn it into a slope "
        "curve or an area curve, show its pieces and knots, and hand it to SciPy."),
    "scipy/09_distributions_their_names": ProgramText(
        "It makes distributions by their names and asks them for chances, percentiles, cut-offs, ranges and "
        "summaries.",
        None,
        "You can make a distribution, show its parameters and summary, find chances, densities, percentiles, "
        "cut-offs and middle ranges, and its average, median, standard deviation and variance."),
    "scipy/10_fitting_distribution_random_numbers": ProgramText(
        "It fits a distribution to numbers, draws and checks the fit, finds the best distribution, makes random "
        "numbers, and finds a parameter from a chance.",
        _read("marks", "the made-up marks of 18 students in 3 subjects, with the hours each studied and their height."),
        "You can fit a distribution, draw it over a histogram, check the shape with Q-Q dots, compare "
        "distributions, make random numbers, find the distribution of the best value, and find a parameter that "
        "gives a chance."),
    "scipy/11_distances_between_rows_clusters": ProgramText(
        "It finds how different the rows are from each other, sorts them into groups and draws the cluster tree.",
        _read("meadow", "30 made-up plots in three fields, with the count of 10 kinds of plants in each plot."),
        "You can find the distances between rows and to the rows of another table, sort rows into clusters, and "
        "draw the cluster tree."),
    "scipy/12_places_directions_spread_out": ProgramText(
        "It finds the nearest places, the average direction, the fence round the points, triangles and regions "
        "between them, and points that spread out evenly.",
        _read("stations", "60 made-up sampling stations at sea, with their place, depth, current direction and the "
                          "zinc in the mud."),
        "You can find the nearest rows to a place, the average of directions, the fence around points, the "
        "triangles and the regions between points, and make points that spread out evenly."),
    "scipy/13_peaks_dips_spectra": ProgramText(
        "It finds the peaks and dips of a signal, which cycles it holds, and smooths it and takes away its trend.",
        _read("sensor", "a made-up signal and vibration, read every 0.005 seconds for 5 seconds."),
        "You can find peaks and dips in a column or a list, find and draw the spectrum, smooth numbers and take "
        "away their trend."),
    "scipy/14_filters_envelopes": ProgramText(
        "It filters a signal to keep or remove some cycles, finds its envelope, and checks how closely two "
        "recordings or events go together.",
        _read("sensor", "a made-up signal and vibration, read every 0.005 seconds for 5 seconds."),
        "You can look at a filter, add a filtered column, keep or remove cycles, find the envelope of a list or a "
        "column, find the coherence of two recordings, and check whether events keep time with a cycle."),
    "scipy/15_waves_windows_transforms": ProgramText(
        "It makes waves and windows, turns numbers and grids into sums of waves and back, undoes a convolution, and "
        "changes the time between readings.",
        _read("sensor", "a made-up signal and vibration, read every 0.005 seconds for 5 seconds."),
        "You can make a wave and a window, take the Fourier and cosine transforms of a list or a grid and go back, "
        "undo a convolution, and change the time between readings."),
    "scipy/16_systems_they_answer_push": ProgramText(
        "It makes a system and finds how it answers a step, a kick, any input and each frequency, looks at its "
        "poles and zeros, and changes it.",
        None,
        "You can make a system, find its step, impulse and frequency responses and its answer to any input, find "
        "its poles and zeros, check if it settles, write it in steps or as a table, and move its poles."),
    "scipy/17_solving_grid_numbers_matrices": ProgramText(
        "It solves equations written as a grid, takes the inverse, finds the best answer when there are more "
        "equations than unknowns, solves a matrix equation and finds eigenvalues.",
        None,
        "You can solve equations written as a grid, exactly or with the best fit, take the inverse, solve a matrix "
        "equation, and find the eigenvalues."),
    "scipy/18_breaking_matrix_down_matrix": ProgramText(
        "It breaks a grid down into parts, finds the directions it turns into zeros and the directions it reaches, "
        "takes matrix functions, and lines up two grids.",
        None,
        "You can break a grid down, find its null space and column space, take the matrix exponential and other "
        "matrix functions, and find the best rotation and the angles between two grids."),
    "scipy/19_grids_as_pictures_smoothing": ProgramText(
        "It treats a grid as a picture: it smooths it, finds its edges, finds and splits patches, and grows them.",
        _read("island", "the height of a made-up island at each place of a grid, in metres; below 0 is the sea."),
        "You can smooth a grid as a picture, find its edges, find patches that meet a condition, split the picture "
        "round starting points, and change the shape of patches."),
    "scipy/20_grids_as_pictures_distances": ProgramText(
        "It finds distances in a picture, resizes, turns and moves it, filters it with weights, and finds its "
        "envelope.",
        _read("island", "the height of a made-up island at each place of a grid, in metres; below 0 is the sea."),
        "You can find the distance to the nearest cell that meets a condition, change the size of a grid, turn and "
        "move it, convolve it with weights, and find its envelope."),
    "scipy/21_blocks_chances_counting_ways": ProgramText(
        "It estimates and smooths values in a block, gives it a new size, turns chances into log-odds and back, and "
        "counts the ways to choose and to order.",
        _read("island", "the height of a made-up island at each place of a grid, in metres; below 0 is the sea."),
        "You can estimate values between the labels of a block, smooth it and give it a new size, turn chances into "
        "log-odds and back, and count the ways to choose and to order."),
    "statsmodels/01_explaining_one_column_others": ProgramText(
        "It explains one column by others with a model, adds the values the model expects, checks the model, finds "
        "the rows that pull it, and compares two models.",
        _read("school", "180 made-up pupils in 12 schools, with their hours of study, sleep, marks and days away from "
              "school."),
        "You can explain a column by others, add the predicted values, check the model, see the rows that pull it "
        "most, and compare a smaller model with a bigger one."),
    "statsmodels/02_pairs_groups_spreads_percents": ProgramText(
        "It compares every pair of groups, the spreads of groups and a percent with a number, fits a distribution "
        "to a column, and finds likely values for readings below a limit.",
        _read("school", "180 made-up pupils in 12 schools, with their hours of study, sleep, marks and days away from "
              "school."),
        "You can compare every pair of groups, compare spreads, compare a percent with a number, fit a distribution "
        "to a column, and find likely values for readings below a detection limit."),
    "statsmodels/03_risks_rates_agreement_many": ProgramText(
        "It compares risks, finds rates, checks a test against the truth and two raters against each other, adjusts "
        "p-values for many tests, and checks the order of values.",
        _read("clinic", "200 made-up patients in two hospital wards, with their blood tests, pain scores and "
                        "infections."),
        "You can compare risks from a table or from counts, find a rate, check a test against the truth, measure "
        "how two raters agree, adjust p-values for many tests, and check whether values come in a random order."),
    "statsmodels/04_survival_long_until_something": ProgramText(
        "It follows patients until they die or the study ends: survival curves, survival at chosen times, the "
        "comparison of groups, also within age groups, and the columns that go with a higher risk.",
        _read("trial", "made-up patients on a new medicine or usual care, the days each was followed, and whether "
                       "they died."),
        "You can find survival curves and the survival at chosen times, compare groups, also within other groups, "
        "and find which columns go with a higher risk."),
    "statsmodels/05_time_series_trend_season": ProgramText(
        "It splits a series into trend and season, finds how much it is like itself months back, and forecasts the "
        "next year.",
        _read("visitors", "the visitors of two made-up museums in each month for 12 years."),
        "You can split a column into trend, season and the rest, find the autocorrelation of a column or a list, and "
        "forecast the next values with an interval."),
    "statsmodels/06_principal_components_many_you": ProgramText(
        "It turns many columns into a few principal components, and plans a study: how many it needs and what "
        "chance it has.",
        _read("meadow", "30 made-up plots in three fields, with the count of 10 kinds of plants in each plot."),
        "You can add principal components and see what each holds, find how many a study needs, and find its "
        "chance of finding a difference."),
    "sympy/01_formula_its_parts": ProgramText(
        "It makes a formula, finds its value, puts in other formulas, shows it as decimals, LaTeX, a tree and code, "
        "and takes steps back and forward.",
        None,
        "You can make a formula, find its value, put in a number or a formula, show a number to many digits, write "
        "a formula as LaTeX or code, list the terms of a sequence, find the degree, see the tree, hand it to SymPy, "
        "and undo and redo a step."),
    "sympy/02_making_formula_simpler": ProgramText(
        "It makes formulas simpler, multiplies out and factors them, gathers terms, splits and joins fractions, and "
        "divides polynomials.",
        None,
        "You can make a formula simpler, write it as a sum or a product, gather it by powers, split it into simple "
        "fractions and put it back, find repeated parts, divide polynomials, and find their common factor and "
        "multiple."),
    "sympy/03_slopes_areas_limits": ProgramText(
        "It finds the formulas of slopes and areas, limits, Taylor series, turning points and the places where a "
        "formula has no value.",
        None,
        "You can find the slope and the area as formulas, a limit, a Taylor series, the turning points, where a "
        "formula is undefined, the area along a path, the Hessian and the Wronskian."),
    "sympy/04_roots_facts_checks": ProgramText(
        "It finds exact roots, checks a solution, finds facts of a polynomial, checks where a formula rises, and "
        "finds periods, Fourier series, residues and transforms.",
        None,
        "You can find the roots of a polynomial, check a solution, find a fact such as the discriminant, check if a "
        "formula always rises, and find its period, Fourier series, residue and Laplace transform."),
    "sympy/05_exact_sums_paths_counting": ProgramText(
        "It adds up and multiplies series exactly, finds a path from how fast it changes, and lists the ways to "
        "choose and to order.",
        None,
        "You can find the exact sum and product of a series, the path of a value over time, and list every way to "
        "choose and to order."),
    "sympy/06_exact_fractions_whole_numbers": ProgramText(
        "It shows numbers as exact fractions, checks for primes, finds prime factors and other facts of whole "
        "numbers.",
        None,
        "You can show numbers as fractions, check which are prime, find their prime factors, with or without how "
        "many times each divides, and find facts such as the divisors."),
    "sympy/07_exact_grids": ProgramText(
        "It checks the kind of a grid, finds its staircase form, its permanent and its adjugate, and makes its "
        "columns orthogonal.",
        None,
        "You can check what kind a grid is, find its staircase form and its permanent, make its columns orthogonal, "
        "and find a fact such as the adjugate."),
    # ================================================================ the R chapters
    "r_tests/01_comparing_groups_pairs_effect": ProgramText(
        "It adds effect sizes with intervals to a test, compares every pair of groups, gives groups letters, and "
        "compares three columns of the same patients, week by week.",
        _read_r("clinic", "200 made-up patients in two hospital wards, with their blood tests, pain scores and "
                          "infections."),
        "You can see how big a difference is, compare every pair of groups with the test that suits them, show "
        "the result as letters, and compare columns of the same patients, with the pairs after Friedman's test."),
    "r_tests/02_exact_tests_shapes_outliers": ProgramText(
        "It compares averages from a paper's summary, runs exact tests of yes-or-no answers, checks the shape of a "
        "column, tests an outlier, and compares the shapes of two groups.",
        _read_r("clinic", "200 made-up patients in two hospital wards, with their blood tests, pain scores and "
                          "infections."),
        "You can test averages from summary numbers, use exact tests for small tables and for yes or no before "
        "and after, check for a bell shape, test an outlier, and compare the shapes of two groups."),
    "r_tests/03_correlations_many_tests_at": ProgramText(
        "It compares correlations, sets a third column aside, measures ordered scores, and adjusts thousands of "
        "p-values at once.",
        _read_r("clinic", "200 made-up patients in two hospital wards, with their blood tests, pain scores and "
                          "infections."),
        "You can compare two correlations, find a partial correlation, measure how ordered scores go together, "
        "find the interval of a median, and turn many p-values into q-values and local false discovery rates."),
    "r_tests/04_trimmed_averages_more_designs": ProgramText(
        "It compares trimmed averages with two group columns, with another column allowed for, with a bootstrap "
        "p-value and with the same pupils measured again, finds a correlation of answers in order, and divides the "
        "biggest spread by the smallest.",
        _read_r("school", "180 made-up pupils in 12 schools, with their hours of study, sleep, marks and days away from "
                "school."),
        "You can compare trimmed averages in two-way, ANCOVA, bootstrap, repeated and mixed designs, find the "
        "correlation of two hidden scales behind ordered answers, and run Hartley's test of spreads."),
    "r_mixed_models/01_groups_pupils_schools_patients": ProgramText(
        "It fits models for pupils in schools, with own slopes, groups inside groups, safer tests and yes/no and "
        "count outcomes, finds each school's level and the schools that pull the model, then compares the same "
        "patients over three weeks.",
        _read_r("school", "180 made-up pupils in 12 schools, with their hours of study, sleep, marks and days away from "
                "school."),
        "You can fit a mixed model, with own slopes, nested or crossed groups, safer tests, model comparisons and "
        "yes/no or count outcomes, see each group's level and the groups that pull the model, and compare "
        "measurements of the same people over time."),
    "r_mixed_models/02_model_averages_unequal_spread": ProgramText(
        "It finds the average of each class with other columns allowed for, and fits models where the spread "
        "changes or neighbouring rows are alike.",
        _read_r("school", "180 made-up pupils in 12 schools, with their hours of study, sleep, marks and days away from "
                "school."),
        "You can find model averages and compare them in pairs, against the first group or within other groups, "
        "follow them along a number column, and allow for unequal spread and for neighbours that are alike."),
    "r_more_models/01_counts_many_zeros_shares": ProgramText(
        "It explains counts with many zeros, a choice between groups, a share, the high values of a column, and "
        "curves, including one that repeats every year.",
        _read_r("meadow", "30 made-up plots in three fields, some grazed, with the number of each kind of plant."),
        "You can choose a model for counts with many zeros, for groups and for shares, use robust standard errors, "
        "fit a line for a percentile, and let a column follow a curve, also one that repeats."),
    "r_more_models/02_choosing_columns_checking_model": ProgramText(
        "It chooses the columns that help, checks a model on left-out rows and checks its columns, and fits models "
        "when some cells are empty.",
        _read_r("school", "180 made-up pupils in 12 schools, with their hours of study, sleep, marks and days away from "
                "school."),
        "You can let the lasso choose columns, check a model on rows it did not see, get better intervals and an "
        "ANOVA table, check the columns, find the best power, and work with empty cells by multiple imputation."),
    "r_more_models/03_lines_two_methods_lines": ProgramText(
        "It fits a dose-response curve, a line that bends and a named curve, then lines for comparing two "
        "measuring devices.",
        _read_r("toxicity", "made-up seedlings grown in dishes with more and more of two chemicals, A and B, and "
                            "the length of their roots."),
        "You can find the dose that gives half of an effect and draw its curve, fit a line that bends or a named curve, "
        "and compare two methods with Deming, Passing-Bablok and major axis lines."),
    "r_bayesian/01_bayes_factors_everyday_tests": ProgramText(
        "It gives Bayes factors and credible intervals for the everyday tests: two averages, before and after, one "
        "average, counts and a correlation.",
        _read_r("clinic", "200 made-up patients in two hospital wards, with their blood tests, pain scores and "
                          "infections."),
        "You can add test_method=\"bayesian\" to the everyday tests and read a Bayes factor and a credible "
        "interval instead of a p-value."),
    "r_bayesian/02_bayesian_models": ProgramText(
        "It fits Bayesian models, also for pupils in schools, and checks them against the data and against the "
        "priors.",
        _read_r("school", "180 made-up pupils in 12 schools, with their hours of study, sleep, marks and days away from "
                "school."),
        "You can fit a Bayesian model, with groups too, read its credible intervals and priors, and check the "
        "model and its priors with new made-up data."),
    "r_agreement/01_test_right": ProgramText(
        "It checks a test against the truth, from counts and from a column of numbers, compares two tests and "
        "draws the ROC curve.",
        _read_r("clinic", "200 made-up patients in two hospital wards, with their blood tests, pain scores and "
                          "infections."),
        "You can check a test from four counts, find the AUC of a number, compare two tests on the same patients, "
        "and draw the ROC curve."),
    "r_agreement/02_two_raters_or_two": ProgramText(
        "It measures how two devices and two raters agree, finds the limits of agreement and draws them, and "
        "checks a questionnaire.",
        _read_r("clinic", "200 made-up patients in two hospital wards, with their blood tests, pain scores and "
                          "infections."),
        "You can find the ICC in its forms and Krippendorff's alpha, the limits of agreement with their chart, "
        "and Cronbach's alpha of a questionnaire."),
    "r_agreement/03_hidden_factors_behind_many": ProgramText(
        "It finds the hidden abilities behind nine tests, in several ways, then checks a plan of which tests belong "
        "to which ability.",
        _read_r("ability_tests", "301 made-up pupils of two schools with their scores in nine tests of seeing "
                                 "shapes, words and speed."),
        "You can find hidden factors, choose how many, how to rotate them and how to find them, and check a plan "
        "of factors, also with a path between two of them."),
    "r_epidemiology/01_rates_age_attributable_fractions": ProgramText(
        "It finds death rates as if every county had the same ages, compares observed and expected deaths and two "
        "rates, finds attributable fractions, and compares groups made alike.",
        _read_r("deaths_by_age", "made-up deaths and person-years in four counties, by age band."),
        "You can standardise rates directly and indirectly, compare two rates from counts, find attributable "
        "fractions, and weight groups so they are more alike, and check it, before you compare them."),
    "r_epidemiology/02_combining_studies_into_one": ProgramText(
        "It combines trials of a vaccine into one answer in several ways, compares groups of trials, and draws the "
        "funnel and forest plots.",
        _read_r("bcg", "13 made-up trials of the BCG vaccine against tuberculosis, with the cases among the vaccinated "
                       "and the unvaccinated. The numbers are not real results."),
        "You can combine studies with random effects or Mantel-Haenszel, choose the interval, compare groups of "
        "studies, and draw funnel and forest plots."),
    "r_survival/01_survival_curves_models": ProgramText(
        "It finds survival with age allowed for, a life table and the average time alive, fits survival models, "
        "checks the Cox model, and reads a table from an R package.",
        _read_r("trial", "made-up patients on a new medicine or usual care, the days each was followed, and whether "
                         "they died."),
        "You can find and draw adjusted survival, make a life table, find and compare the restricted mean, fit a "
        "survival model with a named shape, check a Cox model, and read practice tables from R packages."),
    "r_survival/02_competing_risks": ProgramText(
        "It follows hospital patients until resistant bacteria are found or they go home, finds and draws the risk, "
        "compares wards and fits the Fine-Gray model.",
        Step("Read the practice table and make the time and event columns",
             "This reads the practice table admissions: made-up hospital stays, with the day resistant bacteria "
             "(ESBL) were first found and the day of going home. It then makes one time and one event column.",
             "reading a table from a file, and working out times between dates.",
             'table = sdata.get_example("admissions")\n'
             'table.add_time_and_event_columns(from_date="admitted", event_date="first_esbl", '
             'competing_with="discharged")\n'
             "table.show_first_rows(3)",
             who="pandas"),
        "You can find the risk of an event when another event can come first, draw risk curves with and without "
        "the competing event, compare groups with Gray's test, and fit the Fine-Gray model."),
    "r_planning_surveys/01_many_need": ProgramText(
        "It finds how many people a study needs: for three groups, to show two groups are the same, for a narrow "
        "interval, for a survival study and for a yes-or-no model.",
        None,
        "You can plan the size of a study for many kinds of test, for an interval of a chosen width, for survival "
        "and for a logistic regression."),
    "r_planning_surveys/02_planning_experiment": ProgramText(
        "It makes design tables for experiments, in blocks, as a Latin square and as a split plot, and a "
        "randomisation list.",
        None,
        "You can make the table of runs of an experiment in the design you need, and a randomisation list in "
        "blocks."),
    "r_planning_surveys/03_survey_answers_weights": ProgramText(
        "It tells simplydata how a sample of schools was drawn, then counts, averages, totals, percentiles, "
        "percents, tests and a model all use that design.",
        _read_r("sampled_schools", "200 made-up schools drawn from the schools of an area by type, each with a "
                                   "weight, its scores and its pupils."),
        "You can set a survey design once and then use the everyday words, which give answers for the whole "
        "population with the right standard errors."),
    "r_ecology/01_diverse_each_sample": ProgramText(
        "It finds how diverse each sample is, draws richness curves, makes log ratios and finds distances between "
        "samples.",
        Step("Read the practice table and name the gene columns",
             "This reads the practice table resistome: made-up counts of 14 resistance genes in samples from four "
             "sites: hospital effluent, a treatment plant, a harbour and fjord sediment. The list genes names the count "
             "columns, so the next steps can use it.",
             "reading a table from a file (here, a file that comes with simplydata).",
             'table = sdata.get_example("resistome")\n'
             'genes = ["blaTEM", "blaCTXM", "blaOXA48", "blaNDM", "sul1", "sul2", "tetA", "tetM", "qnrS", "ermB", '
             '"aadA", "mphA",\n'
             '         "vanA", "mcr1"]',
             who="pandas"),
        "You can add richness and diversity, draw richness curves, turn counts into log ratios, and find the "
        "Aitchison distance between samples."),
    "r_ecology/02_maps_samples": ProgramText(
        "It makes maps of the samples in several ways, finds clusters and finds the axes that separate the sites.",
        Step("Read the practice table and turn the counts into shares",
             "This reads the practice table resistome: made-up counts of 14 resistance genes in samples from four "
             "sites: hospital effluent, a treatment plant, a harbour and fjord sediment. The samples got very different "
             "numbers of reads, so in a copy each count becomes its share of its own sample. Otherwise samples would "
             "look different only because they were read more or less.",
             "reading a table from a file (here, a file that comes with simplydata).",
             'table = sdata.get_example("resistome")\n'
             'genes = ["blaTEM", "blaCTXM", "blaOXA48", "blaNDM", "sul1", "sul2", "tetA", "tetM", "qnrS", "ermB", '
             '"aadA", "mphA",\n'
             '         "vanA", "mcr1"]\n'
             "shares = table.make_copy()\n"
             'shares.add_row_summary_column("total", columns=genes, show="total")\n'
             "for gene in genes:\n"
             '    shares.change_column(gene, f"{gene} / total")',
             who="pandas"),
        "You can turn counts into shares, map samples with principal coordinates, NMDS and correspondence analysis, "
        "find clusters with an ecology distance, and find the axes that separate groups."),
    "r_ecology/03_groups_differ_make_up": ProgramText(
        "It tests whether the sites differ in their genes, finds the genes that make the difference, and relates "
        "the make-up to the water.",
        Step("Read the practice table and turn the counts into shares",
             "This reads the practice table resistome: made-up counts of 14 resistance genes in samples from four "
             "sites: hospital effluent, a treatment plant, a harbour and fjord sediment. The samples got very different "
             "numbers of reads, so in a copy each count becomes its share of its own sample. Otherwise samples would "
             "look different only because they were read more or less.",
             "reading a table from a file (here, a file that comes with simplydata).",
             'table = sdata.get_example("resistome")\n'
             'genes = ["blaTEM", "blaCTXM", "blaOXA48", "blaNDM", "sul1", "sul2", "tetA", "tetM", "qnrS", "ermB", '
             '"aadA", "mphA",\n'
             '         "vanA", "mcr1"]\n'
             "shares = table.make_copy()\n"
             'shares.add_row_summary_column("total", columns=genes, show="total")\n'
             "for gene in genes:\n"
             '    shares.change_column(gene, f"{gene} / total")',
             who="pandas"),
        "You can compare the make-up of groups with PERMANOVA and ANOSIM, find the genes behind a difference, "
        "use log ratios, explain the make-up by other columns, and run a Mantel test."),
    "r_places_extremes/01_100_year_sea_level": ProgramText(
        "It finds the 100-year sea level, fits the extreme value distributions, and chooses a threshold for heavy "
        "rain.",
        _read_r("sea_levels", "the made-up highest sea level of each year at one place, in metres."),
        "You can find return levels, fit the GEV and generalised Pareto distributions, and choose a threshold for "
        "extremes."),
    "r_places_extremes/02_directions_nearby_places": ProgramText(
        "It tests for a preferred direction, asks whether nearby stations are alike, and finds how far apart "
        "places are still alike.",
        _read_r("stations", "60 made-up sea stations with their place, depth, current direction and zinc level."),
        "You can test directions on a circle, measure how alike nearby places are in several ways, and find and "
        "draw a variogram."),
    "r_time_series/01_trend_steadiness_change_points": ProgramText(
        "It tests a series of monthly visitors for a trend and for steadiness, finds the day a river changed, and smooths "
        "a series.",
        _read_r("visitors", "made-up monthly visitors to two museums over 12 years."),
        "You can test for a trend and for steadiness, find change points, and smooth a series with LOESS and with "
        "a spline."),
    "r_time_series/02_forecasts": ProgramText(
        "It forecasts monthly visitors in several ways, draws and compares the forecasts, and uses a second column "
        "to help.",
        _read_r("visitors", "made-up monthly visitors to two museums over 12 years."),
        "You can forecast with ARIMA and exponential smoothing chosen by the data, take the season out first, draw "
        "and compare forecasts, forecast a list, use another column, and find cycles in uneven readings."),
}
