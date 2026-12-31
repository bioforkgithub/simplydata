"""30 days of simplydata: the days, their warm-up questions, tasks and answers.

This file is the one source for both sdata.show_today() (and its family: start_30_days, day, answers,
go_to_next_day) and the printable guide docs/manual/simplydata_30_days.pdf (made by
docs/make_30_days.py). The tests run every piece of code in it and check that the guide matches.

There are two tracks of 30 days, about an hour a day:
  "python"    for people who already write some Python: about two lessons a day, then an
              eight-day project of their own;
  "beginner"  for people who have never programmed: just enough Python over the first three days,
              with a real table on day 2, then about one lesson a day and a small project.
Both tracks open a practice table early and test a difference within the first week; charts are woven
in on a few days. Two extra days (31 and 32) are optional and never opened by show_today(). A progress
file from the order before 2026-11-23 (no "course" in it) is moved to this order when it is read.

A day is made of units (UNITS below). A unit belongs to a lesson (sdata.show_lesson(n)) or is a day of
its own (Python first steps, review, project, final test). Each unit has recall questions about its
own words. The warm-up of a day is not written by hand: it asks one question from yesterday, one
from about three days ago, one from about a week ago (and two weeks ago, later on). Taking a short
test is a better way to remember than reading again (retrieval practice, Roediger & Karpicke 2006),
and spreading it over days works better than all at once (spacing, Cepeda et al. 2006).
"""

from __future__ import annotations

import datetime
import json
import os
import textwrap
from pathlib import Path

from ._errors import SimplydataError, suggest
from .learn import (CYCLES_LESSON, FORECASTS_LESSON, OUTLIERS_LESSON, RISKS_LESSON, SYSTEMS_LESSON, TIME_SERIES_LESSON,
                    lesson_number)
from .learn import COMBINING_LESSON, INTERACTIONS_LESSON
from .learn import MORE_SURVIVAL_LESSON  # S3b-3
from .learn import DIVERSITY_LESSON, MAKEUP_LESSON  # S3c-1
from .learn import COAST_LESSON  # S3c-3
from .learn import PLANNING_LESSON  # S3d-1
from .learn import CAUSE_LESSON  # S3d-2
from .learn import BAYES_LESSON  # S3d-3
from .learn import EXACT_MATHS_LESSON

TRACK_NAMES = ("python", "beginner")
DAYS_IN_A_TRACK = 30

# The 30 days teach everyday work; the manual is the complete reference. These lessons are left to the
# manual (and sdata.show_lesson(n)): the days that come near them end with a "More in the manual" line.
# Lessons 19, 20 and 25 are taught in part (see the units "fitting", "distributions" and "time_series").
# The reasons: design_evidence_private/thirty_days_everyday_2026-11-15.md.
MANUAL_ONLY_LESSONS = (RISKS_LESSON, FORECASTS_LESSON, SYSTEMS_LESSON, OUTLIERS_LESSON,
                       # S3a-3: interactions, simple effects and contrasts (the 30-day guide keeps everyday work)
                       INTERACTIONS_LESSON,
                       MORE_SURVIVAL_LESSON,
                       # S3b-1: combining studies (meta-analysis), with R
                       COMBINING_LESSON,
                       # S3c-1: communities and resistomes, with R
                       DIVERSITY_LESSON, MAKEUP_LESSON,
                       # S3c-3: directions, places and extremes, with R
                       COAST_LESSON,
                       # S3d-1: planning an experiment and a survey, with R
                       PLANNING_LESSON,
                       # S3d-2: cause and effect from observational data, with R (a "more" lesson)
                       CAUSE_LESSON,
                       # S3d-3: Bayesian answers, with R (rstanarm is a large optional package)
                       BAYES_LESSON,
                       # exact maths with sdata.formula and sdata.solve (SymPy, an optional extra)
                       EXACT_MATHS_LESSON)

TRACKS = {
    "python": dict(
        title="Python track",
        who="for people who already write some Python",
        about="One or two lessons a day for 20 days, with review days on days 7 and 14: a table on day 2, a "
              "first test on day 4, and charts woven in between. Then an eight-day project of your own (days 21 "
              "to 28, which start and end with a review), a final test from memory (day 29) and a look at the "
              "same work in pandas and matplotlib (day 30). Two extra days (31 and 32) are optional.",
    ),
    "beginner": dict(
        title="Beginner track",
        who="for people who have never programmed",
        about="Just enough Python first, with a real table on day 2 and a first test on day 6, then about "
              "one lesson a day, with charts woven in and review days on days 7, 14, 21 and 28, a small project "
              "of your own (days 26 and 27), a final test from memory (day 29) and a look back. Two extra days "
              "(31 and 32) are optional.",
    ),
}


def _code(text: str) -> str:
    return textwrap.dedent(text).strip()


def _lesson_do(number: int, which: str = "", tasks: bool = True) -> str:
    """tasks=False leaves out the lesson's tasks, for a unit whose lesson tasks are set on another day."""
    part = f", {which}" if which else ""
    text = (f"Work through sdata.show_lesson({number}){part}: type each example yourself (do not copy and paste), "
            f"run it and read what each line does.")
    if tasks:
        text += (f" Then do the lesson's tasks and check them with "
                 f"sdata.show_lesson({number}, solutions=True).")
    return text


def _more(*parts: str) -> str:
    """The one line that points to the rest of a topic in the manual."""
    return "More in the manual: " + "; ".join(parts) + ". Do them when your own work needs them."


# ---------------------------------------------------------------- the units
# Each unit: lessons (sdata.show_lesson numbers), manual (extra sections: (label in the manual, title)),
# words (keys of learn.GROUPS to look up with sdata.help), do (what to do), examples (blocks of
# (code, what it does) that run on their own), errors ((code that fails on purpose, what the error
# says, what it means)), recall ((question, answer)), spaced ((question, answer) about a core word:
# asked in the warm-up exactly 3 and 7 days after the day that teaches it, and in the final test),
# task and solutions (one (code, explanation) per task; the code runs on its own, or is "" for a task
# that is written, not run), more (one line, added after what to do: the rest of the topic, in the manual).
UNITS = {
    # ------------------------------------------------------------ Python first steps (beginner)
    "py_values": dict(
        lessons=[],
        manual=[("start:install", "Install and first steps")],
        words=[],
        do=["Open a place to type Python that completes names for you. We recommend VS Code (with its Python "
            "and Jupyter extensions) or Jupyter (JupyterLab or Notebook); the manual's \"Install and first "
            "steps\" sets up either in a few steps. Other editors (PyCharm, Spyder) also complete names; IDLE "
            "does very little, so it is not recommended.",
            "Type each line of the example below, run it, and read what it prints.",
            "Then save the same lines in a file called day1.py and run the whole file: in a terminal, "
            "type python day1.py. A file of lines like this is called a script."],
        examples=[[
            ('name = "Asha"', 'Give the text "Asha" the name name. Text always goes in quotes.'),
            ("age = 12", "Give the number 12 the name age. Numbers have no quotes."),
            ("print(name)", "print shows a value on the screen: Asha."),
            ("print(age + 1)", "Maths works as on a calculator: + - * / and ** for a power. This prints 13."),
            ('print("Hello", name)', "print can show several values, separated by commas."),
            ("height_m = 1.44", "A name has no spaces (use _ instead), and a decimal number has a point."),
            ("print(height_m * 100)", "Prints 144.0: the height in centimetres."),
        ]],
        recall=[
            ("How do you write the text Asha in Python?",
             '"Asha", in quotes. Without quotes, Python thinks Asha is a name.'),
            ("How do you give the number 12 the name age?",
             "age = 12. The name goes on the left of =, the value on the right."),
            ("What does print(age) do?", "It shows the value of age on the screen."),
        ],
        task=['Give the text "Bergen" the name city and the number 2250 the name rain (the rain in a year, '
              'in mm). Print the words "Rain in", the city, and the rain of an average month (rain / 12).'],
        solutions=[(_code('''
            city = "Bergen"
            rain = 2250
            print("Rain in", city, rain / 12)'''),
            "It prints: Rain in Bergen 187.5. Text in quotes, numbers without, and print with commas "
            "between the values.")],
    ),
    "py_lists": dict(
        lessons=[],
        manual=[("start:install", "Install and first steps")],
        words=["sdata.number_list", "nums.find_average", "nums.keep_each_number_that"],
        do=["Type and run the example below, one line at a time.",
            "Look closely at the brackets: square brackets [ ] make a list, round brackets ( ) call a "
            "word, and curly brackets { } make a table by hand.",
            'Then type sdata.help("find_average") and read what it says.',
            "Let the editor type the long names: type numbers.find and press Tab in Jupyter, or wait a moment in "
            "VS Code (Ctrl+Space brings the list up). Every word that starts with find appears; choose one with "
            "the arrow keys and Enter."],
        examples=[[
            ("marks = [48, 71, 55, 88, 62]", "A list: values in square brackets, with commas between."),
            ("print(len(marks))", "len is a word of Python that counts: 5. A word is called with round "
                                  "brackets around what it works on."),
            ("print(round(3.14159, 2))", "Two things in the brackets, separated by a comma: round 3.14159 "
                                         "to 2 decimals."),
            ("import simplydata as sdata", 'Load simplydata. From now on we call it by its short name, sdata.'),
            ("numbers = sdata.number_list(marks)", "sdata.number_list is a word of sdata: the point joins a thing "
                                                   "and its word. We call the result numbers."),
            ("numbers.find_average()", "A step on the numbers: it prints the answer in a sentence. Empty brackets "
                                       "still have to be there."),
            ("numbers.keep_each_number_that(is_above=50)", "is_above=50 is an option with a name: the name, =, the value."),
            ("numbers.show()", "Show the numbers that are left."),
            ('kids = {"name": ["Asha", "Ben"], "height": [144, 152]}', "A table typed by hand: each column "
                                                                      "name with its list of values."),
            ("table = sdata.table(kids)", "Turn it into a simplydata table."),
            ("table.show()", "Show the table."),
        ]],
        recall=[
            ("How do you write a list of the numbers 3, 5 and 2?", "[3, 5, 2]: square brackets, commas between."),
            ("In numbers.keep_each_number_that(is_above=50), what is is_above=50?",
             "An option with a name: the name, =, and the value, inside the round brackets."),
            ("What does every simplydata program start with?", "import simplydata as sdata"),
            ("Which word gives the average of the numbers you called numbers?", "numbers.find_average()"),
        ],
        task=["Make a list of five temperatures, turn it into simplydata numbers, and find the biggest one "
              "and the median."],
        solutions=[(_code('''
            import simplydata as sdata
            temperatures = [4, 9, 13, 17, 20]
            numbers = sdata.number_list(temperatures)
            numbers.find_biggest()
            numbers.find_median()'''),
            "The biggest is 20 and the median (the middle value when they are in order) is 13.")],
    ),
    "py_errors": dict(
        lessons=[],
        manual=[("start:install", "Install and first steps")],
        words=["sdata.help"],
        do=["Errors are normal: everybody gets them, every day. Today you make some on purpose.",
            "Type each of the errors to make on purpose, below, and read the error from the bottom up: "
            "the last line says what went wrong.",
            "Then go on with lesson 10, below."],
        errors=[
            ("print(nmae)", "is not defined",
             "NameError: a name is misspelt (nmae, not name), or was never given a value with = first."),
            ('print("Asha)', "unterminated string",
             "SyntaxError: a quote mark or a bracket is not closed. Every opening quote mark needs a closing "
             "one, and so does every bracket."),
            ('sdata.get_example("wether")', 'Did you mean sdata.get_example("weather")',
             "simplydata's own errors say what went wrong and suggest the word you probably meant."),
            ("numbers = sdata.number_list([3, 5, 2])\nnumbers.find_avrage()", "Did you mean .find_average()",
             "A misspelt step: simplydata lists the steps you can use and the nearest one."),
        ],
        recall=[
            ("Where in an error message do you look first?",
             "At the last line: it names the kind of error and says what went wrong."),
            ("What does NameError: name 'nmae' is not defined usually mean?",
             "A name is misspelt, or was never given a value (with =) before it was used."),
            ("Python says SyntaxError. What do you check first?",
             "Quote marks and brackets: every one that opens must be closed."),
        ],
        task=['Find and fix the two mistakes in these lines, then run them: '
              'numbers = sdata.number_list([4, 8, 6) and then numbers.averag()'],
        solutions=[(_code('''
            import simplydata as sdata
            numbers = sdata.number_list([4, 8, 6])
            numbers.find_average()'''),
            "The list needs its closing ] before the ), and the word is average. The average is 6.")],
    ),
    # ------------------------------------------------------------ charts (lessons 1 to 8)
    "lesson1": dict(
        lessons=[1],
        words=["sdata.get_example", "sdata.chart", "draw_bars", "save"],
        recall=[
            ("Which word lists the practice tables?", 'sdata.get_example(); sdata.get_example("marks") gets one of them.'),
            ("How do you start a chart of a table called marks?", "chart = sdata.chart(marks)"),
            ("Which word draws one bar for each name, as tall as the marks?", 'chart.draw_bars(x="name", y="marks")'),
            ("How do you save a chart as a PDF?",
             'chart.save("my_chart.pdf"): the end of the file name decides the type.'),
        ],
        task=['Make a bar chart of the "weather" table with x="city" and y="rain", and save it as "rain.png".'],
        solutions=[(_code('''
            import simplydata as sdata
            weather = sdata.get_example("weather")
            chart = sdata.chart(weather)
            chart.draw_bars(x="city", y="rain")
            chart.save("rain.png")'''),
            "One bar for each city, as tall as its average rain over the 12 months.")],
    ),
    "lesson2": dict(
        lessons=[2],
        words=["write_title_on_top", "label_x", "label_y", "rotate_labels_x", "write_caption_at_bottom", "use_font_size"],
        recall=[
            ("Which word puts a title above the chart?", 'chart.write_title_on_top("My title")'),
            ("How do you name the y-axis?", 'chart.label_y("Marks out of 100")'),
            ("The names under the bars bump into each other. Which word helps?", "chart.rotate_labels_x(45)"),
            ("Which word makes all the text on a chart bigger or smaller?", "chart.use_font_size(14)"),
        ],
        task=['Draw dots of "hours" (x) against "marks" (y) from the marks table, with a title, a name for '
              "each axis and a caption at the bottom."],
        solutions=[(_code('''
            import simplydata as sdata
            marks = sdata.get_example("marks")
            chart = sdata.chart(marks)
            chart.draw_dots(x="hours", y="marks")
            chart.write_title_on_top("More study, better marks?")
            chart.label_x("Hours of study")
            chart.label_y("Mark (out of 100)")
            chart.write_caption_at_bottom("Made-up data")
            chart.save("hours_and_marks.png")'''),
            "First draw, then add the words; the order of the word steps does not matter.")],
    ),
    "first_table": dict(
        lessons=[],
        manual=[("start:welcome", "Welcome")],
        words=["sdata.table", "table.keep_rows_where", "table.find_average_of", "table.start_chart"],
        do=["Run the example below: your first table. A table and a chart are separate things: one clean "
            "table can feed many charts. Tables get their own lessons tomorrow, on day 2."],
        examples=[[
            ("import simplydata as sdata", "Load simplydata."),
            ('table = sdata.table(sdata.get_example("marks"))', "Start a table from the marks practice table."),
            ('table.keep_rows_where("marks", is_above=50)', "Keep only the rows with marks above 50. It says how many "
                                                    "rows are left."),
            ('table.find_average_of("marks", for_each_group_in="class")', "The average mark of each class, in a sentence."),
            ("chart = table.start_chart()", "Start a chart from the table as it is now."),
            ('chart.draw_bars(x="class", y="marks")', "One bar for each class."),
            ('chart.save("good_marks.png")', "Save it."),
        ]],
        recall=[
            ("How do you start a table from the marks practice table?", 'table = sdata.table(sdata.get_example("marks"))'),
            ("Which word keeps only the rows with marks above 50?", 'table.keep_rows_where("marks", is_above=50)'),
            ("Which word gives the average mark of each class?", 'table.find_average_of("marks", for_each_group_in="class")'),
        ],
        task=['Start a table of the weather, keep the rows with "temperature" above 15, and give the '
              'average "rain" for each city.'],
        solutions=[(_code('''
            import simplydata as sdata
            table = sdata.table(sdata.get_example("weather"))
            table.keep_rows_where("temperature", is_above=15)
            table.find_average_of("rain", for_each_group_in="city")'''),
            "keep_rows_where says that 10 warm months are left. Their average rain is 68.7 in Rainbridge and 32.4 in "
            "Sunnyvale. Frostby has no month that warm, so it is not in the answer.")],
    ),
    "lesson3": dict(
        lessons=[3],
        words=["use_colour", "use_colours", "put_legend_at_bottom", "order_x", "use_style"],
        recall=[
            ("How do you give each class its own colour in a bar chart?",
             'colour="class" inside the chart step: chart.draw_bars(x="subject", y="marks", colour="class")'),
            ("Which word moves the legend below the chart?", "chart.put_legend_at_bottom()"),
            ("Which word lets you choose the colours of the groups?", 'chart.use_colours("orange", "teal", "purple")'),
            ("How do you put the bars in your own order?", 'chart.order_x("C", "B", "A")'),
        ],
        task=['Weather table: draw lines of "temperature" over "month", one colour for each city. Put the '
              'legend on top and use the style "paper".'],
        solutions=[(_code('''
            import simplydata as sdata
            weather = sdata.get_example("weather")
            chart = sdata.chart(weather)
            chart.draw_lines(x="month", y="temperature", colour="city")
            chart.put_legend_at_top()
            chart.use_style("paper")
            chart.save("temperature.png")'''),
            'colour="city" draws one line for each city and adds a legend; the style changes the whole look.')],
    ),
    "families_saving": dict(
        lessons=[],
        manual=[("start:grammar", "How the words are built")],
        words=["save", "hide_legend", "put_legend_on_left", "sdata.show_all_words"],
        do=['Read "How the words are built" in the manual (two pages). It is the key to guessing words you '
            "have never seen.",
            "Type sdata.show_all_words() and look for the families: keep_ and remove_, ..._x and ..._y, add_..._column, "
            "..._of.",
            "Then do the task: guess first, check with sdata.help after."],
        recall=[
            ("If keep_rows_where keeps rows, what would you guess takes columns away?",
             "remove_columns: verb + thing. keep_ and remove_ work on rows, columns and numbers."),
            ("A word for one axis ends in ...?", "_x or _y: label_y, set_range_x, use_log_scale_y."),
            ("Which file endings give a picture that stays sharp at any size?", ".pdf and .svg"),
        ],
        task=["Save one chart as .png, .pdf and .svg. Then guess, before you look anything up: which word hides "
              "the legend, and which puts it on the left? Try your guesses on a chart with colour=."],
        solutions=[(_code('''
            import simplydata as sdata
            marks = sdata.get_example("marks")
            chart = sdata.chart(marks)
            chart.draw_bars(x="subject", y="marks", colour="class")
            chart.save("subjects.png")
            chart.save("subjects.pdf")
            chart.save("subjects.svg")
            chart.put_legend_on_left()
            chart.hide_legend()
            chart.save("no_legend.png")'''),
            "put_legend_on_left follows put_legend_at_bottom and put_legend_at_top; hide_legend follows show_ and hide_. A family "
            "is learned once.")],
    ),
    "lesson4": dict(
        lessons=[4],
        words=["draw_lines", "draw_dots", "draw_histogram", "draw_boxes", "draw_all_dots", "draw_violins"],
        recall=[
            ("Which chart shows how the values of one column are spread, in bins?", 'chart.draw_histogram(x="marks", with_bins=8)'),
            ("Which two words show the spread of each group, with every value as a dot on top?",
             'chart.draw_boxes(x="class", y="marks") and chart.draw_all_dots(x="class", y="marks")'),
            ("Which word draws one dot for each row, x against y?", 'chart.draw_dots(x="hours", y="marks")'),
            ("Which word draws a line with a dot at each point?", 'chart.draw_lines(x="month", y="temperature", with_dots=True)'),
        ],
        task=['Draw violins of "temperature" for each city in the weather table, with all the dots on top.'],
        solutions=[(_code('''
            import simplydata as sdata
            weather = sdata.get_example("weather")
            chart = sdata.chart(weather)
            chart.draw_violins(x="city", y="temperature")
            chart.draw_all_dots(x="city", y="temperature")
            chart.save("violins.png")'''),
            "A violin shows the shape of the spread; the dots show every month.")],
    ),
    "lesson5": dict(
        lessons=[5],
        manual=[("ideas:sd-se", "Standard deviation or standard error?")],
        words=["show=", "error=", "write_numbers_on_bars", "fit_line", "draw_qq_dots"],
        recall=[
            ("Which option makes a bar show the median instead of the average?", 'show="median"'),
            ("Which option adds error bars that say how sure we are of the average?",
             'error="standard error", or error="confidence interval" for the 95 % interval.'),
            ("Which word draws a straight line through the dots?", "chart.fit_line(), after chart.draw_dots(...)"),
            ("Which word checks by eye whether values are bell-shaped?", 'chart.draw_qq_dots("marks")'),
        ],
        task=['Weather table: draw bars of the average "rain" for each city with 95 % confidence intervals, '
              "and write the numbers on the bars."],
        solutions=[(_code('''
            import simplydata as sdata
            weather = sdata.get_example("weather")
            chart = sdata.chart(weather)
            chart.draw_bars(x="city", y="rain", error="confidence interval")
            chart.write_numbers_on_bars()
            chart.save("rain_ci.png")'''),
            "A line is printed saying which error bars were drawn, so the caption can say it too.")],
    ),
    "lesson6": dict(
        lessons=[6],
        words=["set_range_y", "draw_line_at_y", "shade_between_y", "use_log_scale_y", "draw_line_at_x", "write_ticks_y_as"],
        recall=[
            ("Which word sets the y-axis from 0 to 100?", "chart.set_range_y(0, 100)"),
            ("Which word draws a line across at y = 50, with a label?", 'chart.draw_line_at_y(50, labelled="pass mark")'),
            ("A few values are much bigger than the rest. Which word helps?", "chart.use_log_scale_y()"),
            ("Which word shows the numbers on the y-axis as percents?", 'chart.write_ticks_y_as("percent")'),
        ],
        task=['Growth table: draw lines of "population" over "year", one for each country, with a line at '
              'x = 2010 and the y-axis starting at 0.'],
        solutions=[(_code('''
            import simplydata as sdata
            growth = sdata.get_example("growth")
            chart = sdata.chart(growth)
            chart.draw_lines(x="year", y="population", colour="country")
            chart.draw_line_at_x(2010, labelled="2010")
            chart.set_range_y(0, 60)
            chart.save("growth.png")'''),
            "set_range_y takes the lowest and the highest value of the axis; draw_line_at_x draws a line going up.")],
    ),
    "lesson7": dict(
        lessons=[7],
        words=["draw_one_chart_for_each_group_in", "sdata.put_side_by_side", "sdata.put_one_above_other", "sdata.put_in_rows_and_columns", "sdata.draw_all_pairs"],
        recall=[
            ("Which word draws one small chart for each class?", 'chart.draw_one_chart_for_each_group_in("class")'),
            ("Which word puts two charts next to each other on one page?", "sdata.put_side_by_side(a, b)"),
            ("How do you put four charts in two rows, with the letters A to D?",
             "sdata.put_in_rows_and_columns(a, b, c, d, per_row=2, with_letters=True)"),
        ],
        task=["Make a histogram and a box chart of the marks, and put them one above the other on one page."],
        solutions=[(_code('''
            import simplydata as sdata
            marks = sdata.get_example("marks")
            a = sdata.chart(marks).draw_histogram(x="marks")
            b = sdata.chart(marks).draw_boxes(x="class", y="marks")
            charts = sdata.put_one_above_other(a, b)
            charts.save("two_charts.png")'''),
            "Each chart is made first; put_one_above_other puts them on one page.")],
    ),
    "lesson8": dict(
        lessons=[8],
        do=[_lesson_do(8),
            'Example 6 of lesson 8 (a web page) needs an extra: leave it out, or first install it with '
            'pip install "simplydata[web]".'],
        words=["add_second_y", "set_size", "use_style", "write_note", "draw_heatmap", "animate"],
        recall=[
            ("Which word adds a second y-axis on the right?", 'chart.add_second_y("rain")'),
            ("Which word sets the size of a figure in cm?", 'chart.set_size(width=17, height=8, unit="cm")'),
            ("How do you save a picture sharp enough for a journal?",
             'chart.save("figure.tif", resolution=600), or save it as .pdf'),
            ("Which word writes a note with an arrow on the chart?", 'chart.write_note("X marks the spot", x=10, y=4, with_arrow=True)'),
        ],
        task=['A figure for a journal: dots of "hours" against "marks", style "paper", 8.5 cm wide and 7 cm '
              "high, font size 8, saved as a .tif with 600 dpi."],
        solutions=[(_code('''
            import simplydata as sdata
            marks = sdata.get_example("marks")
            chart = sdata.chart(marks)
            chart.draw_dots(x="hours", y="marks")
            chart.use_style("paper")
            chart.set_size(width=8.5, height=7, unit="cm")
            chart.use_font_size(8)
            chart.save("figure1.tif", resolution=600)'''),
            "Journals often ask for 8.5 cm (one column) or 17 cm (two columns) and 300 to 600 dpi.")],
    ),
    # ------------------------------------------------------------ tables and numbers (lessons 9 to 13)
    "lesson9": dict(
        lessons=[9],
        words=["sdata.table", "table.show_first_rows", "table.describe_columns", "table.count_rows",
               "table.count_each"],
        recall=[
            ("How do you look at the first 5 rows of a table?", "table.show_first_rows(5)"),
            ("Which word describes each column: its kind, empty cells and numbers?", "table.describe_columns()"),
            ("Which word counts the rows of each fruit?", 'table.count_each("fruit")'),
            ("Which word counts the rows?", "table.count_rows()"),
        ],
        task=['Open the "shop" practice table. How many rows does it have, and how many rows does each shop have?'],
        solutions=[(_code('''
            import simplydata as sdata
            table = sdata.table(sdata.get_example("shop"))
            table.count_rows()
            table.count_each("shop")
            table.describe_columns()'''),
            "The table has 180 rows, 90 for each shop. count_rows counts all the rows, count_each the rows of each "
            "shop; describe_columns also shows the empty cells.")],
    ),
    "lesson10": dict(
        lessons=[10],
        words=["table.keep_rows_where", "table.keep_columns", "table.sort_by", "table.undo", "table.show_steps",
               "table.keep_rows_by_position"],
        recall=[
            ("Which word keeps only the rows where subject is Maths?", 'table.keep_rows_where("subject", is_equal_to="Maths")'),
            ("Which word sorts with the biggest marks first?", 'table.sort_by("marks", biggest_first=True)'),
            ("You made a mistake in the last step. Which word takes it back?",
             "table.undo(); table.start_again() goes back to the start."),
            ("Which word keeps rows 10 to 20, by their place in the table?", "table.keep_rows_by_position(10, to=20)"),
            ("Which word lists every step you did to a table?", "table.show_steps()"),
        ],
        task=['Weather table: keep the city "Sunnyvale", keep only the columns month, temperature and rain, '
              'sort by rain with the biggest first, and save it as "sunny.csv".'],
        solutions=[(_code('''
            import simplydata as sdata
            table = sdata.table(sdata.get_example("weather"))
            table.keep_rows_where("city", is_equal_to="Sunnyvale")
            table.keep_columns("month", "temperature", "rain")
            table.sort_by("rain", biggest_first=True)
            table.save("sunny.csv")
            table.show_steps()'''),
            "Each step prints what it did; show_steps() lists them all, in order.")],
    ),
    "lesson11": dict(
        lessons=[11],
        manual=[("ideas:missing", "Missing values and imputation")],
        words=["table.count_empty_cells_in", "table.fill_empty_cells_in", "table.turn_into_numbers", "table.add_column",
               "table.add_group_column"],
        recall=[
            ("Which word counts the empty cells in each column?", "table.count_empty_cells_in()"),
            ("How do you fill the empty marks with the median?", 'table.fill_empty_cells_in("marks", with_the="median")'),
            ('Which word turns a column of text such as "144" into numbers?', 'table.turn_into_numbers("height")'),
            ("Which word adds a new column made from other columns?",
             'table.add_column("total", "Maths + Science"), or table.add_column("per_hour", by_dividing=["marks", "hours"])'),
            ("Which word cuts a column of numbers into named groups?",
             'table.add_group_column("grade", from_column="marks", cut_at=[40, 60, 80], names=["D", "C", "B", "A"])'),
        ],
        task=['Shop table: count the empty cells, fill the empty "sales" with the line between neighbours for '
              'each shop (sorted by "date"), and add a column "weekday" with the name of the weekday.'],
        solutions=[(_code('''
            import simplydata as sdata
            table = sdata.table(sdata.get_example("shop"))
            table.count_empty_cells_in()
            table.fill_empty_cells_in("sales", with_the="line between neighbours", sorted_by="date", for_each_group_in="shop")
            table.add_column_with_part_of_date("weekday", from_column="date", part="weekday name")
            table.show_first_rows()'''),
            "for_each_group_in= keeps the two shops apart, so a gap is never filled from the other shop's days. Two "
            "cells stay empty, because a day at the edge has only one neighbour.")],
    ),
    "lesson12": dict(
        lessons=[12],
        words=["table.find_average_of", "table.find_summary_of", "table.find_correlation_between", "table.join_with",
               "table.find_total_of", "table.add_z_score_column"],
        recall=[
            ("Which word gives the average of a column for each group?", 'table.find_average_of("marks", for_each_group_in="class")'),
            ("Which word tells whether two columns go up and down together?", 'table.find_correlation_between("hours", "marks")'),
            ("Which word joins two tables on a column they share?", 'table.join_with(ages, using="name")'),
            ("Which word gives several summaries at once?",
             'table.find_summary_of("sales", for_each_group_in="shop", show=["average", "median", "count"])'),
        ],
        spaced=[
            ("Which word adds a column that says how many standard deviations each value lies above or below "
             "the average of its group?",
             'table.add_z_score_column("marks_z", from_column="marks", for_each_group_in="subject")'),
        ],
        task=['Fruit table: the total "count" of each fruit, drawn as bars with the numbers on the bars.'],
        solutions=[(_code('''
            import simplydata as sdata
            table = sdata.table(sdata.get_example("fruit"))
            totals = table.find_total_of("count", for_each_group_in="fruit")
            chart = totals.start_chart()
            chart.draw_bars(x="fruit", y="count")
            chart.write_numbers_on_bars()
            chart.save("fruit_totals.png")'''),
            'A summary gives back a new table: its column "count" keeps its name and now holds the totals, '
            'ready for a chart.')],
    ),
    "lesson13": dict(
        lessons=[13],
        do=[_lesson_do(13),
            'Example 6 of lesson 13 (a netCDF file) needs an extra: leave it out, or first install it with '
            'pip install "simplydata[xarray]".'],
        words=["sdata.number_list", "sdata.make_random_numbers", "nums.find_median", "nums.find_percentile", "sdata.number_grid"],
        recall=[
            ("How do you make simplydata numbers from a list?", "numbers = sdata.number_list([12, 15, 9, 20, 14])"),
            ("Which word gives the middle value of numbers?", "numbers.find_median()"),
            ("How do you make 100 random numbers with average 50 and standard deviation 10, the same every time?",
             "sdata.make_random_numbers(how_many=100, average=50, standard_deviation=10, with_seed=1)"),
            ("How do you get the number in the first row, second column of a grid?", "grid.get_number_at(row=0, column=1)"),
        ],
        task=["Make 200 random heights with average 150 and standard deviation 8 (with_seed=1). What is their 90th "
              "percentile? Draw them as a histogram."],
        solutions=[(_code('''
            import simplydata as sdata
            heights = sdata.make_random_numbers(how_many=200, average=150, standard_deviation=8, with_seed=1)
            heights.find_percentile(90)
            chart = heights.start_chart()
            chart.draw_histogram(x="value")
            chart.save("heights.png")'''),
            "About 157: nine heights in ten are below it. with_seed=1 gives the same numbers every time.")],
    ),
    # ------------------------------------------------------------ tests (lessons 14 and 15)
    "tests_a": dict(
        lessons=[14],
        manual=[("ideas:p-value", "The null hypothesis and the p-value"),
                ("ideas:effect-size", "Effect sizes: how big is the difference?")],
        words=["table.compare_averages_of", "table.compare_each_pair_of", "table.fit_line", "table.find_average_of"],
        do=[_lesson_do(14, "examples 1, 2, 3 and 5", tasks=False) + " Then do tasks 1 and 3 of the lesson and check them "
            "with sdata.show_lesson(14, solutions=True). (Tasks 2 and 4 come on the second day of tests.)",
            'Read "The null hypothesis and the p-value" and "Effect sizes" in the manual.'],
        recall=[
            ("Which word tests whether the average marks differ between the classes?",
             'children.compare_averages_of("marks", for_each_group_in="class"), on one value per child: '
             'children = table.find_average_of("marks", for_each_group_in=["class", "name"])'),
            ("Each child is in the marks table three times. Why can a test not count the 54 rows as 54 children?",
             "The three marks of one child are alike, so the rows are not independent: the test would be too "
             "sure. Use one value per child, or compare the subjects within each child."),
            ("Which word says which pairs of groups differ?",
             'children.compare_each_pair_of("marks", for_each_group_in="class")'),
            ('A p-value says how often a difference this big or bigger would turn up if there were truly none. '
             'What says "how big is it?"',
             "The effect size: the difference in averages, Cohen's d or Hedges' g, omega-squared."),
            ("Which option gives the rank-based test, for small groups that are not bell-shaped?",
             'based_on="ranks"'),
        ],
        spaced=[
            ("Which option adds a 95 % confidence interval to find_average_of or find_median_of?",
             'interval=95, as in table.find_average_of("sleep", for_each_group_in="passed", interval=95)'),
            ("Which option gets the p-value by shuffling the group labels, and what does that p-value count?",
             'p_value_by="shuffling", as in table.compare_averages_of("sleep", for_each_group_in="passed", '
             'p_value_by="shuffling"): how often shuffled labels give a difference as big as the real one.'),
        ],
        task=['School table: do the average marks differ between pupils who had breakfast and pupils who did '
              "not? Write down the difference with its interval first, then the effect size and the p-value."],
        solutions=[(_code('''
            import simplydata as sdata
            table = sdata.table(sdata.get_example("school"))
            table.find_average_of("marks", for_each_group_in="breakfast")
            table.compare_averages_of("marks", for_each_group_in="breakfast")'''),
            "Two groups, so it is Welch's t-test. Pupils without breakfast score 3.40 marks lower (95 % CI -6.82 to "
            "0.009; p = 0.051): the data cannot quite tell. The difference in marks is itself an effect size; "
            "Hedges' g (-0.31) is added when R is installed.")],
    ),
    "tests_b": dict(
        lessons=[14],
        manual=[("ideas:multiple", "Many tests at once")],
        words=["table.compare_counts_of", "table.show_rows_with_outliers", "table.compare_matched_columns",
               "table.compare_shape_to", "table.add_adjusted_p_value_column", "table.compare_spreads_of"],
        do=[_lesson_do(14, "examples 4, 6, 7 and 8", tasks=False) + " Then do tasks 2 and 4 of the lesson and check them "
            "with sdata.show_lesson(14, solutions=True).",
            'Read "Many tests at once" in the manual.'],
        recall=[
            ("Which word tests whether the counts of categories differ between groups?",
             'table.compare_counts_of("result", for_each_group_in="class")'),
            ("Which word shows the rows with outliers?", 'table.show_rows_with_outliers("marks", for_each_group_in="class")'),
            ("Which word checks whether values are bell-shaped (normal)?", 'table.compare_shape_to("marks", "normal")'),
            ("You did many tests at once. Which word corrects the p-values?",
             'add_adjusted_p_value_column(test_method="holm"), on the table of results'),
        ],
        spaced=[
            ("Each patient was measured at week 0, 4 and 8. Which word compares the three measurements?",
             'table.compare_matched_columns("pain_week_0", "pain_week_4", "pain_week_8")'),
        ],
        task=['School table: is the share of pupils who "passed" different with and without breakfast?'],
        solutions=[(_code('''
            import simplydata as sdata
            table = sdata.table(sdata.get_example("school"))
            table.count_rows(for_each_group_in="breakfast", across="passed")
            table.compare_counts_of("passed", for_each_group_in="breakfast")'''),
            "passed is a category (yes or no), so the test compares counts: the chi-square test, with "
            "Cramer's V as the effect size. 53 of 115 pupils passed with breakfast and 25 of 65 without it. "
            "V = 0.074 and p = 0.404: the data cannot tell.")],
    ),
    "choose_test": dict(
        lessons=[],
        manual=[("ideas:which-test", "Which test when?"), ("ideas:report", "Writing it up")],
        words=["table.compare_average_to", "table.compare_before_and_after", "table.compare_percent_to"],
        do=['Read "Which test when?" and "Writing it up" in the manual. Answer its four questions for each '
            "task below before you run anything.",
            'Run sdata.help("compare_before_and_after") and sdata.help("compare_average_to") and type their examples.'],
        recall=[
            ("The same children were measured twice. Which word compares the two?",
             'table.compare_before_and_after("before", "after"): the paired test.'),
            ("Which word compares one average with a number you choose?", 'table.compare_average_to("marks", 60)'),
            ("What should a results sentence give?",
             "The summary of each group with n, the effect size (with its interval), the name of the test and "
             "the exact p-value."),
        ],
        task=["Marks table: is each child's Maths mark different from the same child's Science mark? Choose "
              "the right word first.",
              'School table: is the average "sleep" different from 8 hours?'],
        solutions=[(_code('''
            import simplydata as sdata
            table = sdata.table(sdata.get_example("marks"))
            table.keep_columns("name", "subject", "marks")
            table.spread_into_columns(names_from="subject", values_from="marks")
            table.compare_before_and_after("Maths", "Science")'''),
            "The same children twice, so the test must be paired. First one row per child, with a Maths and "
            "a Science column. Science is 6.89 higher (95 % CI -3.09 to 16.9, p = 0.164): the data cannot tell."),
            (_code('''
            import simplydata as sdata
            table = sdata.table(sdata.get_example("school"))
            table.compare_average_to("sleep", 8)'''),
             "One average against a number you choose: the one-sample t-test. Empty sleep cells are skipped, "
             "with a note. The average is 7.94 hours, against 8 (p = 0.390): the data cannot tell.")],
    ),
    "lesson15": dict(
        lessons=[15],
        words=["table.show_steps", "sdata.put_in_rows_and_columns", "table.save", "table.as_pandas"],
        recall=[
            ("Which word lists every change you made to a table, for your methods?", "table.show_steps()"),
            ("How do you give the panels of a figure the letters A and B?",
             "with_letters=True in sdata.put_in_rows_and_columns(...) or sdata.put_side_by_side(...)"),
            ("Which word hands a table on to pandas?", "table.as_pandas()"),
        ],
        task=['From memory: weather table, draw the "temperature" of the cities as boxes with all the dots, and save '
              'the figure as a PDF and the table as "weather.xlsx". Then test whether the cities differ. The same 12 '
              "months were measured in each city: which test fits?"],
        solutions=[(_code('''
            import simplydata as sdata
            table = sdata.table(sdata.get_example("weather"))
            chart = table.start_chart()
            chart.draw_boxes(x="city", y="temperature")
            chart.draw_all_dots(x="city", y="temperature")
            chart.save("temperature.pdf")
            table.save("weather.xlsx")
            table.compare_each_pair_of("temperature", for_each_group_in="city", matched_by="month")'''),
            "The same 12 months were measured in each city, so the cities are compared within each month: "
            "matched_by=\"month\". Each pair of cities differs (Holm-adjusted p < 0.0001): Sunnyvale is on average 6.88 "
            "degrees warmer than Rainbridge, and Rainbridge 9.06 warmer than Frostby. Figure, saved table and test: the "
            "whole analysis in eight lines.")],
    ),
    # ------------------------------------------------------------ going further (lessons 16 to 21)
    "models_one": dict(
        lessons=[16],
        words=["table.explain", "table.add_predicted_column"],
        do=["Work through sdata.show_lesson(16), example 1 only: type each example yourself (do not copy and paste), "
            "run it and read what each line does. Each line of the model is the effect of one column with the "
            "others held the same."],
        recall=[
            ("Which word explains marks from hours, sleep and breakfast together?",
             'table.explain("marks", using=["hours", "sleep", "breakfast"])'),
            ("Which word adds the values a model predicts as a new column?",
             'table.add_predicted_column("marks", using=["hours", "breakfast"])'),
        ],
        task=['School table: explain "marks" using "hours" and "breakfast". How much do the marks change with '
              "each extra hour of study?"],
        solutions=[(_code('''
            import simplydata as sdata
            table = sdata.table(sdata.get_example("school"))
            table.explain("marks", using=["hours", "breakfast"])'''),
            "Read the line for hours: 2.82 more marks for each extra hour (95 % CI 2.29 to 3.34), with breakfast held "
            "the same.")],
    ),
    "models_kinds": dict(
        lessons=[16],
        words=["table.explain"],
        do=["Work through sdata.show_lesson(16), examples 2 and 4: type each example yourself (do not copy and "
            "paste), run it and read what each line does. Then do tasks 2, 3 and 4 of the lesson and check them "
            "with sdata.show_lesson(16, solutions=True)."],
        recall=[
            ('How do you explain a yes-or-no column such as "passed"?', 'outcome="yes or no" (logistic regression)'),
            ("Which outcome= explains a count, such as the days a pupil was absent?",
             'outcome="counts" (Poisson regression)'),
            ("Yes is common in your data. Why is the odds ratio not the change in risk?",
             "When yes is common, the odds ratio lies further from 1 than the risk ratio; "
             'show="risk ratios" gives the risks.'),
        ],
        task=['School table: explain "days_absent" using "sleep" and "breakfast" with outcome="counts". '
              "Does breakfast matter?"],
        solutions=[(_code('''
            import simplydata as sdata
            table = sdata.table(sdata.get_example("school"))
            table.explain("days_absent", using=["sleep", "breakfast"], outcome="counts")'''),
            "Counts of days call for Poisson regression. Read the line for breakfast: pupils with breakfast have "
            "0.950 times as many days absent (95 % CI 0.788 to 1.15, p = 0.592), so the data cannot tell.")],
    ),
    "models_mixed": dict(
        lessons=[16],
        words=["table.explain"],
        do=["Work through sdata.show_lesson(16), example 3: type it yourself (do not copy and paste), run it and "
            "read what each line does. The last step of example 3 (multiple imputation) needs R: do it only if you "
            "have R. Then do task 1 of the lesson and check it with "
            "sdata.show_lesson(16, solutions=True)."],
        recall=[
            ("Pupils of one school are alike in ways the columns do not show. Which option of explain allows for "
             "that?", 'grouped_by="school": a mixed model, as in table.explain("marks", using=["hours"], '
                      'grouped_by="school")'),
            ("What does a mixed model give each school?",
             "Its own starting level (a random intercept), so the pupils of one school are not counted as if "
             "they were independent."),
        ],
        task=['School table: explain "marks" using "sleep", with grouped_by="school". How much of the spread lies '
              "between the schools?"],
        solutions=[(_code('''
            import simplydata as sdata
            table = sdata.table(sdata.get_example("school"))
            table.explain("marks", using=["sleep"], grouped_by="school")'''),
            "About 27 % of the spread that sleep does not explain lies between the schools. Within a school, each extra "
            "hour of sleep goes with 2.98 more marks (95 % CI 1.41 to 4.55).")],
    ),
    "lesson21": dict(
        lessons=[21],
        words=["table.check_model_of", "table.compare_models", "table.add_predicted_column", "table.show_rows_that_pull_model"],
        do=[_lesson_do(21, "examples 1 to 4"),
            "Example 5 (find_model_averages_of) needs R: do it only if you have R, or come back to it later."],
        recall=[
            ("Which word draws the pictures that check a model from explain()?",
             'table.check_model_of("marks", using=["hours", "breakfast"])'),
            ("Which word asks whether adding a column helps a model?",
             'table.compare_models("marks", using=["hours"], against=["hours", "breakfast"])'),
            ("Which options of add_predicted_column add a 95 % interval, and make it the interval for one new row?",
             'interval=95, and for_new_rows=True: '
             'table.add_predicted_column("marks", using=["hours"], interval=95, for_new_rows=True)'),
            ("Which word lists the rows that pull a model the most?",
             'table.show_rows_that_pull_model("marks", using=["hours", "breakfast"])'),
        ],
        # a core word of working with a model: asked again 3 and 7 days later and in the final test
        spaced=[
            ("Which word asks whether adding a column helps a model?",
             'table.compare_models("marks", using=["hours"], against=["hours", "breakfast"])'),
        ],
        task=['School table: does "sleep" help a yes-or-no model of "passed" that already has "hours"? Check the '
              "model with its pictures first."],
        solutions=[(_code('''
            import simplydata as sdata
            table = sdata.table(sdata.get_example("school"))
            charts = table.check_model_of("passed", using=["hours", "sleep"], outcome="yes or no")
            charts.save("passed_checks.png")
            table.compare_models("passed", using=["hours"], against=["hours", "sleep"], outcome="yes or no")'''),
            "A yes-or-no model gets five pictures: the fifth, calibration, shows whether its chances can be trusted. "
            "The first picture shows two bands, as every yes/no model does, and its smooth line stays close to 0. "
            "Sleep helps: chi-square = 11.0, p = 0.0009, and the AIC drops by 9.04.")],
    ),
    "lesson17": dict(
        lessons=[17],
        needs_r="add_clusters(), add_nmds() and compare_profiles_of()",
        r_packages=("vegan", "cluster"),
        words=["table.add_principal_components", "table.add_clusters", "table.add_nmds", "table.compare_profiles_of"],
        recall=[
            ("Which word adds the principal components PC1 and PC2?", "table.add_principal_components(how_many=2)"),
            ("Which word puts rows that are alike into groups?", "table.add_clusters(how_many=2)"),
            ("Which word tests whether groups differ in their make-up across many columns (PERMANOVA)?",
             'table.compare_profiles_of(columns=[...], for_each_group_in="grazed")'),
        ],
        task=['Meadow table: add 3 clusters and count the rows of each cluster across "field".'],
        solutions=[(_code('''
            import simplydata as sdata
            table = sdata.table(sdata.get_example("meadow"))
            table.add_clusters(how_many=3)
            table.count_rows(for_each_group_in="cluster", across="field")'''),
            "If each cluster were mostly one field, the fields would have different plants. It is not so: the two big "
            "clusters mix all three fields, and the printout says \"no real structure\" (silhouette 0.21). Clusters "
            "always appear, even in random data.")],
    ),
    "survival": dict(
        lessons=[18],
        words=["table.find_survival_over_time", "draw_survival_curves", "table.compare_survival", "table.explain_survival"],
        do=["Work through sdata.show_lesson(18), examples 1 and 2: type each example yourself (do not copy and "
            "paste), run it and read what each line does. Then do task 1 of the lesson and check it with "
            "sdata.show_lesson(18, solutions=True)."],
        more=_more(f"sdata.show_lesson({lesson_number(RISKS_LESSON)}), risks, diagnostic tests and agreement (for the "
                   "life sciences): risks out of 100, how many of 1000 people a test finds, and how well two raters "
                   f"agree; sdata.show_lesson({lesson_number(OUTLIERS_LESSON)}), a model that gives outliers less "
                   f"weight; sdata.show_lesson({lesson_number(INTERACTIONS_LESSON)}), effects that depend on each "
                   f"other; sdata.show_lesson({lesson_number(MORE_SURVIVAL_LESSON)}), more survival: dates, chosen "
                   f"times and competing events; sdata.show_lesson({lesson_number(COMBINING_LESSON)}), combining "
                   f"studies; sdata.show_lesson({lesson_number(DIVERSITY_LESSON)}) and "
                   f"sdata.show_lesson({lesson_number(MAKEUP_LESSON)}), the diversity and make-up of communities "
                   f"(resistomes); sdata.show_lesson({lesson_number(COAST_LESSON)}), directions, places and extremes "
                   f"at a coastal station; sdata.show_lesson({lesson_number(PLANNING_LESSON)}), planning an "
                   f"experiment and a survey; sdata.show_lesson({lesson_number(CAUSE_LESSON)}), cause and effect from "
                   "observational data; "
                   f"sdata.show_lesson({lesson_number(BAYES_LESSON)}), Bayesian answers"),
        recall=[
            ("Which word draws survival curves?", 'chart.draw_survival_curves(time="days", event="died", colour="treatment")'),
            ("Which word tests whether survival differs between groups?",
             'table.compare_survival(time="days", event="died", for_each_group_in="treatment")'),
            ("Which word explains the risk from several columns at once (a Cox model)?",
             'table.explain_survival(time="days", event="died", using=["treatment", "age"])'),
        ],
        task=["Trial table: draw the survival curves of the two treatments, and save them."],
        solutions=[(_code('''
            import simplydata as sdata
            table = sdata.table(sdata.get_example("trial"))
            chart = table.start_chart()
            chart.draw_survival_curves(time="days", event="died", colour="treatment")
            chart.save("survival.png")'''),
            "Each curve steps down when a patient dies; a patient still alive at the end of follow-up still counts "
            "until then.")],
    ),
    "power": dict(
        lessons=[18],
        manual=[("ideas:errors", "Two kinds of mistake, and power")],
        words=["sdata.find_how_many_needed", "sdata.find_chance_of_finding"],
        do=["Work through sdata.show_lesson(18), example 3: type it yourself (do not copy and paste), run it and "
            "read what each line does. The last step of example 3 (a survival study) needs R: do it only if you have "
            "R. Then do tasks 2 and 3 of the lesson and check them with "
            "sdata.show_lesson(18, solutions=True).",
            'Read "Two kinds of mistake, and power" in the manual.'],
        recall=[
            ("Which word says how many values you need in each group?", "sdata.find_how_many_needed(effect_size=0.5, power=0.8)"),
            ("Which word gives the chance to find a difference with the values you can collect?",
             "sdata.find_chance_of_finding(effect_size=0.5, values_per_group=20)"),
        ],
        task=["How many values does each group need to find a large difference (effect_size=0.8) with power "
              "0.8? And with a small one (0.2)?"],
        solutions=[(_code('''
            import simplydata as sdata
            sdata.find_how_many_needed(effect_size=0.8, power=0.8)
            sdata.find_how_many_needed(effect_size=0.2, power=0.8)'''),
            "About 26 for a large difference but about 394 for a small one: small effects need big studies.")],
    ),
    "fitting": dict(
        lessons=[19],
        manual=[("ideas:regression", "Fitting a line or a formula")],
        words=["table.fit_line", "table.fit_curve", "table.fit_formula", "fit_formula"],
        do=["Work through sdata.show_lesson(19), examples 1 and 2: type each example yourself (do not copy and paste), "
            "run it and read what each line does. Then do tasks 1 and 2 of the lesson and check them with "
            "sdata.show_lesson(19, solutions=True)."],
        recall=[
            ("Which word fits a straight line on a table?", 'table.fit_line(x="hours", y="marks")'),
            ("How do you fit a curve with x and x squared?", 'table.fit_curve(x="hours", y="marks", of_degree=2)'),
            ("Which word fits a formula of your own, such as growth?",
             'table.fit_formula("population = a * exp(b * (year - 2000))")'),
        ],
        task=['Growth table: fit the formula "forest = a + b * (year - 2000)" for each country. Which country '
              "loses forest fastest?"],
        solutions=[(_code('''
            import simplydata as sdata
            table = sdata.table(sdata.get_example("growth"))
            table.fit_formula("forest = a + b * (year - 2000)", for_each_group_in="country")'''),
            "b is the change in forest each year: the country with the most negative b loses forest fastest. That is "
            "Cherria: b = -0.819, so 0.819 points of its land a year.")],
    ),
    "distributions": dict(
        lessons=[20],
        manual=[("ideas:distribution", "The shape of the values: distributions")],
        words=["sdata.distribution", "dist.find_chance_that_value", "dist.find_percentile", "table.fit_distribution_to"],
        do=["Work through sdata.show_lesson(20), examples 1 and 2: type each example yourself (do not copy and paste), "
            "run it and read what each line does. Then do tasks 1 and 2 of the lesson and check them with "
            "sdata.show_lesson(20, solutions=True)."],
        more=_more("sdata.show_lesson(19), example 3: where a formula is smallest or biggest, and solving an equation "
                   "(sdata.find_where_smallest, sdata.find_where_biggest, sdata.solve)",
                   f"sdata.show_lesson({lesson_number(EXACT_MATHS_LESSON)}), exact maths step by step",
                   "sdata.show_lesson(20), example 3: values between the points you measured, and maps "
                   "(find_values_at, make_map_of)"),
        recall=[
            ("How do you make a normal distribution with average 50 and standard deviation 10?",
             'sdata.distribution("normal", average=50, standard_deviation=10)'),
            ("Which word gives the chance of a value above 80?", "distribution.find_chance_that_value(is_above=80)"),
            ("Which word fits a distribution to a column?", 'table.fit_distribution_to("days_absent", "negative binomial")'),
        ],
        task=["Heights are normal with average 150 and standard deviation 8. What share is taller than 165? "
              "Which height do 95 % of them stay below?"],
        solutions=[(_code('''
            import simplydata as sdata
            heights = sdata.distribution("normal", average=150, standard_deviation=8)
            heights.find_chance_that_value(is_above=165)
            heights.find_percentile(95)'''),
            "About 3 % are taller than 165, and 95 % are below about 163.")],
    ),
    "time_series": dict(
        lessons=[lesson_number(TIME_SERIES_LESSON), lesson_number(CYCLES_LESSON)],
        needs_r="find_trend_of()",
        r_packages=("trend",),
        words=["table.add_missing_dates", "sdata.make_run_of_dates", "table.add_smoothed_column", "table.find_trend_of",
               "table.add_rolling_column", "table.find_each_peak_that"],
        do=[_lesson_do(lesson_number(TIME_SERIES_LESSON)),
            f"Then work through sdata.show_lesson({lesson_number(CYCLES_LESSON)}), example 3 only (peaks and dips), "
            f"and do its task 3.",
            ],
        more=_more(f"sdata.show_lesson({lesson_number(FORECASTS_LESSON)}), forecasts (needs R)",
                   f"the rest of sdata.show_lesson({lesson_number(CYCLES_LESSON)}): spectra, filters and steady or not",
                   f"sdata.show_lesson({lesson_number(SYSTEMS_LESSON)}), systems"),
        recall=[
            ("Which word adds the days that are missing from a daily table?",
             'table.add_missing_dates("date", every="day", for_each_group_in="station")'),
            ("Which word smooths a column with a moving average over its neighbours in time?",
             'table.add_smoothed_column("nitrate_smoothed", from_column="nitrate", window=31, sorted_by="date")'),
            ('Why does window="7 days" still work when days are missing?',
             "It counts days of time, not rows: a window holds whatever readings fall in those 7 days."),
            ("Which word finds the readings higher than both neighbours?",
             'table.find_each_peak_that("signal", sorted_by="time", is_at_least=1)'),
            ("Which word makes a run of dates, one for every day of March 2026?",
             'sdata.make_run_of_dates("2026-03-01", to="2026-03-31", every="day")'),
        ],
        spaced=[
            ("Which word adds a column with the average of the last 7 days of time (not the last 7 rows)?",
             'table.add_rolling_column("week_level", from_column="level", window="7 days", sorted_by="date")'),
            ("Which word tests whether a series has a real trend (Mann-Kendall) and gives its slope?",
             'table.find_trend_of("nitrate", sorted_by="date")'),
        ],
        task=['River table: add the missing days, fill the empty "level" cells, and test whether the level of '
              "each station has a trend."],
        solutions=[(_code('''
            import simplydata as sdata
            table = sdata.table(sdata.get_example("river"))
            table.add_missing_dates("date", every="day", for_each_group_in="station")
            table.fill_empty_cells_in("level", with_the="line between neighbours", sorted_by="date", for_each_group_in="station")
            table.find_trend_of("level", sorted_by="date", for_each_group_in="station")'''),
            "find_trend_of prints Sen's slope for each station (Station A falls by 0.0854 a year), and the Mann-Kendall "
            "p-value when R is there. Read the note under it: each day is almost like the day before "
            "(autocorrelation 0.97), and the level rises and falls with the seasons. So the p-value is far too small, "
            "and these two years do not show a real trend.")],
    ),
    # ------------------------------------------------------------ review days
    "review_p7": dict(
        lessons=[],
        do=["Answer the warm-up on paper, from memory, before you look anything up.",
            "For each question you could not answer, open its day with sdata.show_day(n) and run its example again.",
            "Then do the mixed task without looking back. It uses words from the whole week."],
        task=['Marks table: keep the Maths rows (one row for each child), give the average "marks" of each '
              "class, test whether the classes differ, and draw boxes of the marks for each class with all the "
              "dots and a title. Save the chart as a PDF."],
        solutions=[(_code('''
            import simplydata as sdata
            table = sdata.table(sdata.get_example("marks"))
            table.keep_rows_where("subject", is_equal_to="Maths")
            table.find_average_of("marks", for_each_group_in="class")
            table.compare_averages_of("marks", for_each_group_in="class")
            chart = table.start_chart()
            chart.draw_boxes(x="class", y="marks")
            chart.draw_all_dots(x="class", y="marks")
            chart.write_title_on_top("Maths marks in each class")
            chart.save("maths_classes.pdf")'''),
            "Day 2 (keep_rows_where), day 3 (find_average_of), day 4 (the test), day 6 (boxes and dots) and "
            "day 1 (title and save) in one small program.")],
    ),
    "review_p14": dict(
        lessons=[],
        do=["Answer the warm-up on paper, from memory, before you look anything up.",
            "For each question you could not answer, open its day with sdata.show_day(n) and run its example again.",
            "Then do the mixed task without looking back. It uses words from the whole week."],
        task=['School table: is the share of pupils who "passed" different with and without breakfast? Then '
              'make a figure with two panels: bars of the average "marks" for each breakfast group with 95 % '
              "confidence intervals, and a histogram of the marks."],
        solutions=[(_code('''
            import simplydata as sdata
            table = sdata.table(sdata.get_example("school"))
            table.compare_counts_of("passed", for_each_group_in="breakfast")
            a = table.start_chart()
            a.draw_bars(x="breakfast", y="marks", error="confidence interval")
            b = table.start_chart()
            b.draw_histogram(x="marks")
            figure = sdata.put_side_by_side(a, b, with_letters=True)
            figure.save("review_week_2.png")'''),
            "Counts are tested with compare_counts_of (day 8), error bars come from day 9 and panels from day 11.")],
    ),
    "review_p21": dict(
        lessons=[],
        do=["Answer the warm-up on paper, from memory, before you look anything up.",
            "For each question you could not answer, open its day with sdata.show_day(n) and run its example again."],
        task=['Trial table: test whether survival differs between the treatments, then explain the risk of '
              'dying from "treatment" and "age" together.'],
        solutions=[(_code('''
            import simplydata as sdata
            table = sdata.table(sdata.get_example("trial"))
            table.compare_survival(time="days", event="died", for_each_group_in="treatment")
            table.explain_survival(time="days", event="died", using=["treatment", "age"])'''),
            "The log-rank test compares the curves: p = 0.216, so the data cannot tell. The Cox model gives a hazard "
            "ratio for each column. Usual care against the new medicine: 1.33 (95 % CI 0.795 to 2.24), so the data "
            "cannot tell here either. Each extra year of age: 1.05 (1.03 to 1.08), a higher risk.")],
    ),
    "review_p28": dict(
        lessons=[],
        do=["Answer the warm-up on paper, from memory, before you look anything up.",
            "For each question you could not answer, open its day with sdata.show_day(n) and run its example again."],
        task=["Without looking back: which word fits a formula of your own, and which gives the chance of a value "
              'above a number? Use both: in the growth table, fit the formula "forest = a + b * (year - 2000)" '
              "for each country, and find the share of marks above 70 when they are normal with average 50 and "
              "standard deviation 10."],
        solutions=[(_code('''
            import simplydata as sdata
            table = sdata.table(sdata.get_example("growth"))
            table.fit_formula("forest = a + b * (year - 2000)", for_each_group_in="country")
            distribution = sdata.distribution("normal", average=50, standard_deviation=10)
            distribution.find_chance_that_value(is_above=70)'''),
            "fit_formula and chance: the fit_ family on a table, and the distribution words. About 2 % of marks "
            "are above 70.")],
    ),
    "review_b7": dict(
        lessons=[],
        do=["Answer the warm-up on paper, from memory, before you look anything up.",
            "For each question you could not answer, open its day with sdata.show_day(n) and run its example again.",
            "Then do the mixed task without looking back. It uses words from the whole week."],
        task=["Open the marks table, keep the Maths rows (one row for each child), count the rows of each class "
              'and give the average "marks" of each class. Then draw bars of the marks for each class, with a '
              "title, and save the chart."],
        solutions=[(_code('''
            import simplydata as sdata
            table = sdata.table(sdata.get_example("marks"))
            table.keep_rows_where("subject", is_equal_to="Maths")
            table.count_each("class")
            table.find_average_of("marks", for_each_group_in="class")
            chart = table.start_chart()
            chart.draw_bars(x="class", y="marks")
            chart.write_title_on_top("Maths marks in each class")
            chart.save("maths_marks.png")'''),
            "A table (day 2), choosing rows (day 3), bars and a title (day 4) and a summary (day 5).")],
    ),
    "review_b14": dict(
        lessons=[],
        do=["Answer the warm-up on paper, from memory, before you look anything up.",
            "For each question you could not answer, open its day with sdata.show_day(n) and run its example again.",
            "Then do the mixed task without looking back."],
        task=['Weather table: keep the city "Frostby", sort by "temperature", and draw a line of the temperature '
              "over the month, with a line at y = 0 and the label \"freezing\"."],
        solutions=[(_code('''
            import simplydata as sdata
            table = sdata.table(sdata.get_example("weather"))
            table.keep_rows_where("city", is_equal_to="Frostby")
            table.sort_by("temperature")
            table.show_first_rows(3)
            chart = table.start_chart()
            chart.draw_lines(x="month_number", y="temperature")
            chart.draw_line_at_y(0, labelled="freezing")
            chart.save("frostby.png")'''),
            "A table and its rows (days 2 and 3) feed charts (days 4, 9 and 11).")],
    ),
    "review_b21": dict(
        lessons=[],
        do=["Answer the warm-up on paper, from memory, before you look anything up.",
            "For each question you could not answer, open its day with sdata.show_day(n) and run its example again.",
            "Then do the mixed task without looking back. It uses words from the whole week."],
        task=['School table: explain "marks" using "hours" and "breakfast", check the model with its pictures, '
              'and draw dots of "hours" against "marks" with a fitted line.'],
        solutions=[(_code('''
            import simplydata as sdata
            table = sdata.table(sdata.get_example("school"))
            table.explain("marks", using=["hours", "breakfast"])
            charts = table.check_model_of("marks", using=["hours", "breakfast"])
            charts.save("marks_checks.png")
            chart = table.start_chart()
            chart.draw_dots(x="hours", y="marks")
            chart.fit_line()
            chart.save("hours_and_marks.png")'''),
            "A model (days 17 to 19), its check (day 20) and a chart with a fitted line (day 11). The check flags the "
            "straight line (Harvey-Collier test, p = 0.007), but that test follows the order of the rows, which are "
            "sorted by school; picture 1 shows no curve.")],
    ),
    "review_b28": dict(
        lessons=[],
        do=["Answer the warm-up on paper, from memory, before you look anything up.",
            "For each question you could not answer, open its day with sdata.show_day(n) and run its example again.",
            "Then do the mixed task without looking back. It uses words from the whole course."],
        task=['School table: remove the rows with an empty "sleep", test whether the sleep of pupils who passed '
              'differs from the others, fit a line of "marks" on "sleep", and draw boxes of the sleep for each '
              "group."],
        solutions=[(_code('''
            import simplydata as sdata
            table = sdata.table(sdata.get_example("school"))
            table.remove_rows_with_empty_cells_in("sleep")
            table.compare_averages_of("sleep", for_each_group_in="passed")
            table.fit_line(x="sleep", y="marks")
            chart = table.start_chart()
            chart.draw_boxes(x="passed", y="sleep")
            chart.save("sleep.png")'''),
            "Clean, test, fit and draw: the order of most analyses, with words from every week.")],
    ),
    # ------------------------------------------------------------ your own project
    "proj_question": dict(
        lessons=[],
        manual=[("ideas:tidy", "Tidy data: long and wide tables")],
        words=["sdata.table", "table.describe_columns", "table.save"],
        do=["Choose data of your own: a file from your work, your studies or a public data set. No data? "
            'Use the "school" practice table, as the answers do.',
            "Write your question in one sentence, for example: do pupils who sleep more get better marks?",
            "Keep the raw file as it is: never change it. All the cleaning will be steps on a table, which "
            "you can repeat and undo.",
            "Open the file with sdata.table and look at it. Give separator= when you know it (\",\", \";\", "
            "\"tab\" or \"|\"), especially for a file with one column; without it simplydata guesses and prints "
            "its guess."],
        task=["Write your question in one sentence. Open your raw file and write down how many rows and "
              "columns it has, and which columns have empty cells."],
        solutions=[(_code('''
            import simplydata as sdata
            sdata.table(sdata.get_example("school")).save("school_raw.csv")
            table = sdata.table("school_raw.csv", separator=",")
            table.count_rows()
            table.describe_columns()'''),
            "The first line only makes a raw file to practise on; with your own data, start at the second "
            "line. The school table has 180 rows and 9 columns; sleep has 19 empty cells.")],
    ),
    # Lesson 37, a messy file from a fjord cruise (tables phase): on the day a project is cleaned, first a file that
    # is messy on purpose, then your own (python day 22, beginner day 26).
    "lesson37": dict(
        lessons=[37],
        words=["table.remove_rows_that_are_all_empty", "table.remove_duplicate_rows", "table.clean_column_names",
               "table.keep_rows_found_in", "table.join_with"],
        recall=[
            ('How do you read a file so that sample IDs such as "007" keep their zeros?',
             'sdata.table("fjord_lab.csv", read_as_text=["sample_id"])'),
            ("Which word removes only the rows in which every cell is empty?",
             "table.remove_rows_that_are_all_empty()"),
            ("Which words show the rows pasted twice, and then remove the extra copies?",
             "table.show_duplicate_rows(), then table.remove_duplicate_rows()"),
            ('Which word turns column names such as "Distance to outfall (km)" into names you can type?',
             "table.clean_column_names()"),
        ],
        spaced=[
            ("Which word keeps only the samples that have a row in the lab table, without bringing in its columns?",
             'samples.keep_rows_found_in(lab, using="sample_id")'),
        ],
        task=['Fjord lab file: save the "fjord_lab" practice table as fjord_lab.csv, read it back with sample_id '
              "and lab_code as text, remove the empty rows and the rows pasted twice, and count the rows of each "
              "gene."],
        solutions=[(_code('''
            import simplydata as sdata
            sdata.get_example("fjord_lab").save("fjord_lab.csv")
            lab = sdata.table("fjord_lab.csv", read_as_text=["sample_id", "lab_code"])
            lab.remove_rows_that_are_all_empty()
            lab.show_duplicate_rows()
            lab.remove_duplicate_rows()
            lab.count_each("gene")'''),
            "Look before you remove: show_duplicate_rows lists every copy, and the IDs keep their zeros because "
            "they were read as text.")],
    ),
    "proj_clean": dict(
        lessons=[11],
        words=["table.count_empty_cells_in", "table.remove_extra_spaces_in", "table.replace_values_in",
               "table.fill_empty_cells_in", "table.rename_column"],
        do=["Project day 2: clean. Go column by column through what describe_columns showed you.",
            "Fix text with spaces or mixed capitals, numbers stored as text, odd codes such as -999, and "
            "decide what to do with empty cells (remove, fill, or keep and let the tests skip them).",
            "Save the clean table under a new name, and keep the show_steps()."],
        task=["Clean your table and save it as a new file. Write one line for each decision you made about "
              "empty cells."],
        solutions=[(_code('''
            import simplydata as sdata
            table = sdata.table(sdata.get_example("school"))
            table.count_empty_cells_in()
            table.add_is_empty_column("sleep_was_empty", from_column="sleep")
            table.rename_column("days_absent", to="absent")
            table.save("school_clean.csv")
            table.show_steps()'''),
            "Here the empty sleep cells are kept (tests skip them, and models can use multiple imputation); "
            "a column remembers which were empty.")],
    ),
    "proj_explore": dict(
        lessons=[9, 12],
        words=["table.count_each", "table.find_summary_of", "table.find_correlation_between", "draw_histogram", "sdata.draw_all_pairs"],
        do=["Project day 3: explore. Draw before you test: charts show odd values, skew and outliers that a "
            "single number hides.",
            "Count each category, sum up the numbers for each group, look at histograms and at sdata.draw_all_pairs."],
        task=["Make three summaries and two charts of your table that help to answer your question."],
        solutions=[(_code('''
            import simplydata as sdata
            table = sdata.table(sdata.get_example("school"))
            table.count_each("breakfast")
            table.find_summary_of("marks", for_each_group_in="breakfast", show=["average", "median", "standard deviation", "count"])
            table.find_correlation_between("sleep", "marks")
            chart = table.start_chart()
            chart.draw_histogram(x="marks", colour="breakfast")
            chart.save("marks_histogram.png")
            sdata.draw_all_pairs(table, colour="breakfast").save("pairs.png")'''),
            "Each summary and chart is a small answer; the test comes later.")],
    ),
    "proj_figures": dict(
        lessons=[7, 8, 15],
        words=["sdata.put_in_rows_and_columns", "use_style", "set_size", "save"],
        do=["Project day 4: figures. Make the one figure that answers your question best, with two panels "
            "(A and B), axis names with units, and a caption that says what the error bars or bands show.",
            'Use style "paper", a size of 17 cm wide, and save it as .pdf and as a 600 dpi .tif.'],
        task=["Make your main figure with two panels and save it ready for a journal."],
        solutions=[(_code('''
            import simplydata as sdata
            table = sdata.table(sdata.get_example("school"))
            a = table.start_chart()
            a.draw_boxes(x="breakfast", y="marks")
            a.draw_all_dots(x="breakfast", y="marks")
            a.label_y("Mark (out of 100)")
            b = table.start_chart()
            b.draw_dots(x="sleep", y="marks", colour="breakfast")
            b.fit_line(with_confidence_band=True)
            b.label_x("Sleep (hours)")
            b.label_y("Mark (out of 100)")
            b.put_legend_at_bottom()
            figure = sdata.put_in_rows_and_columns(a, b, per_row=2, with_letters=True)
            figure.use_style("paper")
            figure.set_size(width=17, height=8, unit="cm")
            figure.save("figure1.pdf")
            figure.save("figure1.tif", resolution=600)'''),
            "Panel A shows the groups, panel B the link with sleep; the band is the 95 % confidence interval.")],
    ),
    "proj_tests": dict(
        lessons=[14],
        manual=[("ideas:which-test", "Which test when?")],
        words=["table.compare_averages_of", "table.compare_counts_of", "table.find_correlation_between",
               "table.compare_shape_to"],
        do=["Project day 5: tests. Choose the test with the four questions of \"Which test when?\" before "
            "you run it, and run one test per question.",
            "Check the shape and the outliers first; use based_on=\"ranks\" if the groups are small and far "
            "from bell-shaped."],
        task=["Run the test that answers your question. Write down the test's name, the effect size and the p-value."],
        solutions=[(_code('''
            import simplydata as sdata
            table = sdata.table(sdata.get_example("school"))
            table.compare_shape_to("marks", "normal", for_each_group_in="breakfast")
            table.compare_averages_of("marks", for_each_group_in="breakfast")
            table.find_correlation_between("sleep", "marks")'''),
            "Two groups of numbers: Welch's t-test. Pupils without breakfast score 3.40 marks lower (95 % CI -6.82 to "
            "0.009; p = 0.051): the data cannot quite tell. The difference in marks is itself an effect size; "
            "Hedges' g (-0.31) is added when R is installed. Two columns of numbers: Pearson's correlation (r = 0.24, "
            "p = 0.002). These simple tests do not allow for the 12 schools the pupils come from; the model of "
            "tomorrow does.")],
    ),
    "proj_model": dict(
        lessons=[16, 19],
        words=["table.explain", "table.fit_line", "table.add_predicted_column"],
        do=["Project day 6: go further. If several columns could explain the answer, put them in one model "
            "with explain(); if one column follows another, fit a line or a formula.",
            "Do your rows come in groups, such as pupils in schools? Allow for that with grouped_by=, as on day 16.",
            "Compare the model with the simple test of yesterday: does the answer hold when the other "
            "columns are taken into account?"],
        task=["Explain your main column from two or three others, and say in one sentence what changed "
              "compared with the single test."],
        solutions=[(_code('''
            import simplydata as sdata
            table = sdata.table(sdata.get_example("school"))
            table.explain("marks", using=["hours", "sleep", "breakfast"], grouped_by="school")
            table.fit_line(x="sleep", y="marks")'''),
            "Each line of the model is the effect of one column with the others held the same, and grouped_by= allows "
            "for the 12 schools. Breakfast alone: 3.40 marks more (p = 0.051). In the model: 3.21 more (95 % CI 1.04 to "
            "5.38, p = 0.004). Each hour of sleep: 2.82 marks alone, 2.44 in the model. The model has 161 rows, "
            "because 19 pupils have no sleep value; the test of breakfast alone has 180.")],
    ),
    "proj_text": dict(
        lessons=[],
        manual=[("ideas:report", "Writing it up")],
        words=["table.show_steps"],
        do=["Project day 7: write. Turn the printed answers into a results paragraph: for each finding, the "
            "summary of each group with n, the effect size, the name of the test and the exact p-value.",
            "Write the methods from table.show_steps(): what you removed or filled, and which tests you used.",
            "Write the caption of your figure: what each panel shows, what the bars or bands are, and n."],
        task=["Write a results paragraph, a methods paragraph and a figure caption for your project."],
        solutions=[("", 'For example: "Pupils who had breakfast scored on average 3.4 marks more than pupils '
                        "who did not (49.7 against 46.3; n = 115 and 65; 95 % CI of the difference -0.009 "
                        "to 6.82). With truly no difference, a difference this big or bigger would turn up in about 5 of 100 "
                        "studies like this one (Welch's t-test, p = 0.051; Hedges' g = 0.31), so this test cannot "
                        "tell. The pupils come from 12 schools, and this simple test does not allow for that. A linear "
                        "mixed model does: with the same hours of study and sleep, pupils who had breakfast scored "
                        "3.21 marks more (95 % CI 1.04 to 5.38, p = 0.004). Sleep was not recorded for 19 pupils, so "
                        'the model has 161 pupils. A link does not show that breakfast is the cause." The test prints '
                        "the difference as -3.40 (no minus yes); here breakfast is named first, so the signs are "
                        "turned. Use your own numbers as printed, and report a result the data cannot settle as "
                        "plainly as one they can.")],
    ),
    "proj_finish": dict(
        lessons=[],
        words=["table.show_steps", "table.save"],
        do=["Project day 8: finish. Put every step of your project in one script, from the raw file to the "
            "figure, and run it from the top in a fresh session. It must run without errors.",
            "Read show_steps() out loud: would someone else understand what you did?"],
        task=["Run your whole project script from the top. Check that it makes the clean table, the figure "
              "and the numbers in your text."],
        solutions=[(_code('''
            import simplydata as sdata
            table = sdata.table(sdata.get_example("school"))
            table.add_is_empty_column("sleep_was_empty", from_column="sleep")
            table.compare_averages_of("marks", for_each_group_in="breakfast")
            table.explain("marks", using=["hours", "sleep", "breakfast"], grouped_by="school")
            chart = table.start_chart()
            chart.draw_boxes(x="breakfast", y="marks")
            chart.save("figure1.pdf")
            table.save("school_clean.csv")
            table.show_steps()'''),
            "One script from the raw file to the figure: anyone can run it again and get the same answers.")],
    ),
    "bproj_a": dict(
        lessons=[9, 11, 12],
        words=["sdata.table", "table.describe_columns", "table.count_empty_cells_in", "table.find_summary_of"],
        do=["Your small project, day 1. Choose data of your own (a file from school, work or a public data "
            'set), or use the "school" practice table.',
            "Write your question in one sentence. Open the file, look at it, clean what needs cleaning and "
            "make two summaries."],
        task=["Write your question. Open your file, describe its columns, deal with the empty cells and make "
              "two summaries for each group."],
        solutions=[(_code('''
            import simplydata as sdata
            table = sdata.table(sdata.get_example("school"))
            table.describe_columns()
            table.count_empty_cells_in()
            table.find_average_of("marks", for_each_group_in="breakfast")
            table.find_summary_of("sleep", for_each_group_in="breakfast", show=["average", "count"])'''),
            "Question: do pupils who eat breakfast get better marks? Look, clean, sum up: 49.7 marks on average with "
            "breakfast, 46.3 without. 19 sleep cells are empty; the summary of sleep skips them, and every mark is "
            "kept.")],
    ),
    "bproj_b": dict(
        lessons=[14, 15],
        manual=[("ideas:report", "Writing it up")],
        words=["table.compare_averages_of", "draw_boxes", "save"],
        do=["Your small project, day 2. Test the difference, make one clear figure, and write two sentences "
            "with the numbers as they were printed."],
        task=["Test your question, draw one figure and save it, and write two sentences of results."],
        solutions=[(_code('''
            import simplydata as sdata
            table = sdata.table(sdata.get_example("school"))
            table.compare_averages_of("marks", for_each_group_in="breakfast")
            chart = table.start_chart()
            chart.draw_boxes(x="breakfast", y="marks")
            chart.draw_all_dots(x="breakfast", y="marks")
            chart.label_y("Mark (out of 100)")
            chart.save("breakfast.png")'''),
            "Two sentences: the averages of both groups (46.3 and 49.7), then the test's name, the difference (3.40, 95 % "
            "CI -0.009 to 6.82) and the p-value (0.051): the data cannot tell. Say also that the pupils come from 12 "
            "schools and that this simple test does not allow for that; the mixed model of day 19 does.")],
    ),
    # ------------------------------------------------------------ the last two days
    "final_test": dict(
        lessons=[],
        words=["sdata.show_all_words", "sdata.help"],
        do=["Today's warm-up is the final test: answer every question on paper, from memory. Then check "
            "your answers with sdata.show_answers().",
            "Then write the whole program of the task in an empty file, without looking anything up. Only "
            "when it is finished, check it with sdata.help."],
        task=['From memory, in an empty file: open the "marks" table, remove the rows with empty cells, give '
              'the average marks for each class, test the difference on one average mark per child, and save a two-panel figure (boxes, '
              "and dots of hours against marks with a fitted line) as a PDF.",
              'From memory: school table, check the model of "marks" from "hours" and "breakfast" with its '
              'pictures, then ask whether "sleep" helps it. Allow for the schools in both.'],
        solutions=[(_code('''
            import simplydata as sdata
            table = sdata.table(sdata.get_example("marks"))
            table.remove_rows_with_empty_cells_in()
            table.find_average_of("marks", for_each_group_in="class")
            children = table.find_average_of("marks", for_each_group_in=["class", "name"])
            children.compare_averages_of("marks", for_each_group_in="class")
            a = table.start_chart()
            a.draw_boxes(x="class", y="marks")
            b = table.start_chart()
            b.draw_dots(x="hours", y="marks")
            b.fit_line()
            figure = sdata.put_in_rows_and_columns(a, b, per_row=2, with_letters=True)
            figure.save("final.pdf")'''),
            "If you wrote this from memory, you know the core of simplydata. Words you missed: run their "
            "sdata.help again tomorrow. The dots of panel B are three for each child, so its line is a picture, not a "
            "test."),
            (_code('''
            import simplydata as sdata
            table = sdata.table(sdata.get_example("school"))
            charts = table.check_model_of("marks", using=["hours", "breakfast"], grouped_by="school")
            charts.save("marks_checks.png")
            table.compare_models("marks", using=["hours", "breakfast"], against=["hours", "breakfast", "sleep"],
                                 grouped_by="school")'''),
            "check_model_of, then compare_models, both with grouped_by=\"school\": on the 161 rows with every value, "
            "sleep helps (chi-square = 18.1, p < 0.0001) and the AIC drops by 16.1.")],
    ),
    "compare_pandas": dict(
        lessons=[15],
        words=["table.as_pandas", "table.as_polars", "table.show_steps"],
        do=["Today: the same work in pandas and matplotlib, the libraries simplydata uses underneath. Each "
            "word of the manual's dictionary says which one does the work (\"Underneath\").",
            "Run the simplydata version and the pandas version of the task. Compare them line by line.",
            "Look back at the calendar with sdata.show_day() and choose three days to do again next month."],
        task=["In simplydata: keep the maths marks of classes A and B of the marks table (one row per child), give "
              "the average marks of each class, test the difference and draw it as bars.",
              "Write the same analysis with pandas, SciPy and matplotlib, then compare the two line by line."],
        solutions=[(_code('''
            import simplydata as sdata
            table = sdata.table(sdata.get_example("marks"))
            table.keep_rows_where("subject", is_equal_to="Maths")
            table.keep_rows_where("class", is_one_of=["A", "B"])
            table.find_average_of("marks", for_each_group_in="class")
            table.compare_averages_of("marks", for_each_group_in="class")
            chart = table.start_chart()
            chart.draw_bars(x="class", y="marks")
            chart.save("simplydata_bars.png")'''),
            "The simplydata version: one word per step, and each answer printed in a sentence."),
            (_code('''
            import matplotlib.pyplot as plt
            import pandas as pd
            import simplydata as sdata
            from scipy import stats
            sdata.get_example("marks").save("marks.csv")
            df = pd.read_csv("marks.csv")
            df = df[(df["subject"] == "Maths") & df["class"].isin(["A", "B"])]
            print(df.groupby("class")["marks"].mean())
            a = df.loc[df["class"] == "A", "marks"]
            b = df.loc[df["class"] == "B", "marks"]
            print(stats.ttest_ind(a, b, equal_var=False))
            fig, ax = plt.subplots()
            means = df.groupby("class")["marks"].mean()
            ax.bar(means.index, means.values)
            fig.savefig("pandas_bars.png")'''),
             "The same in pandas, SciPy and matplotlib: the word save writes the practice table to a file, which "
             "pandas reads with its own read_csv; equal_var=False makes it Welch's t-test, as in "
             "simplydata.")],
    ),
    "look_back": dict(
        lessons=[],
        words=["sdata.show_day", "sdata.show_all_words", "table.as_pandas"],
        do=["Look back over the 30 days with sdata.show_day(): it lists every day.",
            "Choose the three days you found hardest and do their tasks again, without looking back.",
            "Take a first look at pandas, the library underneath simplydata tables: table.as_pandas() hands "
            "your table over, and the manual's dictionary says which library does the work of each word."],
        task=["Do the task of your hardest day again from memory. Then hand the marks table to pandas and "
              "print its first rows with pandas' own word head()."],
        solutions=[(_code('''
            import simplydata as sdata
            table = sdata.table(sdata.get_example("marks"))
            df = table.as_pandas()
            print(df.head())'''),
            "head() is pandas' word for show_first_rows(). simplydata knows many such names: "
            'sdata.help("head") points to the simplydata word.')],
    ),
}

# ---------------------------------------------------------------- the two tracks
# (title, goal, units, kind). kind: "learn", "review", "project", "final" or "extra".
# The order (course 2, 2026-11-23): a real table by day 2, a first test by day 4 (Python) or 6 (beginner),
# charts woven in on three or four days, and the dense topics split over more days. Patterns across many
# columns and planning a study are extra days (31 and 32), outside the 30.
_PYTHON = [
    ("Your first chart and your first table",
     "Make a bar chart with titles and labels, and a first table you keep rows of and sum up.",
     ["lesson1", "lesson2", "first_table"], "learn"),
    ("Open a table, choose rows and columns",
     "Look at a table, keep and remove rows and columns (by value and by position), sort, and undo.",
     ["lesson9", "lesson10"], "learn"),
    ("Summaries, and how the words are built",
     "Sum up columns for each group, join and reshape tables, and learn the patterns that make words easy to guess.",
     ["lesson12", "families_saving"], "learn"),
    ("Is a difference real? Tests and effect sizes",
     "Test whether averages differ, find which groups differ, and say how big the difference is.",
     ["tests_a"], "learn"),
    ("Clean the data and add columns",
     "Find and fill empty cells, fix text and numbers, and add new columns, groups and dates.",
     ["lesson11"], "learn"),
    ("Colours, and every kind of chart",
     "Give groups their own colours, and draw lines, dots, histograms, boxes, violins, pies and areas.",
     ["lesson3", "lesson4"], "learn"),
    ("Review of the first week",
     "Remember the words of days 1 to 6 without looking, and use them together in one program.",
     ["review_p7"], "review"),
    ("Counts, outliers and many tests",
     "Test counts of categories, check shapes and outliers, and correct the p-values of many tests.",
     ["tests_b"], "learn"),
    ("Statistics on charts, and axes",
     "Show averages with error bars and fit lines, and control the axes with ranges and reference lines.",
     ["lesson5", "lesson6"], "learn"),
    ("Choosing a test, and writing it up",
     "Choose the right test with four questions, and write a results sentence a reader can check.",
     ["choose_test"], "learn"),
    ("Several charts, and a figure for a journal",
     "Put charts side by side or in a grid, and save a figure at the size and resolution a journal asks for.",
     ["lesson7", "lesson8"], "learn"),
    ("A whole analysis",
     "Go from a question and a file to a tested answer and a figure with panels A and B.",
     ["lesson15"], "learn"),
    ("Numbers and grids",
     "Work with lists and grids of numbers, and make random numbers that are the same every time.",
     ["lesson13"], "learn"),
    ("Review of the second week",
     "Remember the words of days 8 to 13 without looking, and use them together.",
     ["review_p14"], "review"),
    ("Models: explain one column from several",
     "Explain one column from several others, for numbers, yes-or-no answers and counts.",
     ["models_one", "models_kinds"], "learn"),
    ("Working with a model, and groups within groups",
     "Check a model, say how sure a prediction is, and allow for pupils in the same school with a mixed model.",
     ["lesson21", "models_mixed"], "learn"),
    ("Fitting lines, curves and formulas",
     "Fit lines, curves and formulas of your own to a table.",
     ["fitting"], "learn"),
    ("Distributions and chances",
     "Work out chances and percentiles from a distribution, and fit one to a column.",
     ["distributions"], "learn"),
    ("Survival curves",
     "Draw and test survival curves, and explain the risk from several columns.",
     ["survival"], "learn"),
    ("Time series: dates, time windows, smoothing and trend",
     "Add the missing days of a series, average it over time windows, smooth it, test its trend and find its "
     "peaks.",
     ["time_series"], "learn"),
    ("Review, and the question of your project",
     "Remember the words of the third week, then choose the question and the raw file of your own project.",
     ["review_p21", "proj_question"], "review"),
    ("Project: clean, after a messy lab file",
     "Tidy a lab file that is messy on purpose, then clean your raw file into a tidy table, with every step "
     "written down.",
     ["lesson37", "proj_clean"], "project"),
    ("Project: explore",
     "Explore your clean table with summaries and charts before any test.",
     ["proj_explore"], "project"),
    ("Project: figures",
     "Make the main figure of your project, ready for a journal.",
     ["proj_figures"], "project"),
    ("Project: tests",
     "Choose and run the test that answers your question, with its effect size.",
     ["proj_tests"], "project"),
    ("Project: models and fits",
     "Check your answer with a model of several columns, or a fitted line or formula.",
     ["proj_model"], "project"),
    ("Project: results text",
     "Write the results, the methods and the figure caption of your project from the printed answers.",
     ["proj_text"], "project"),
    ("Review, and finish your project",
     "Remember words from the whole course, and run your project as one script from the raw file to the figure.",
     ["review_p28", "proj_finish"], "review"),
    ("Final test from memory",
     "Answer questions on the whole course and write a whole analysis from memory.",
     ["final_test"], "final"),
    ("The same work in pandas and matplotlib",
     "See what simplydata does underneath by writing the same analysis in pandas, SciPy and matplotlib.",
     ["compare_pandas"], "learn"),
]

_BEGINNER = [
    ("Python first steps: values and names",
     "Run your first lines of Python: text in quotes, numbers, names for values, and print.",
     ["py_values"], "learn"),
    ("Lists, words, and your first table",
     "Make lists, call a word with brackets and options, and open a real practice table and look at it.",
     ["py_lists", "lesson9"], "learn"),
    ("Reading an error, and choosing rows and columns",
     "Read an error message calmly from the bottom up, then keep and remove rows and columns, sort, and undo.",
     ["py_errors", "lesson10"], "learn"),
    ("Your first chart, with titles and labels",
     "Make and save your first chart, with a title, axis names and a caption.",
     ["lesson1", "lesson2"], "learn"),
    ("Summaries for each group",
     "Sum up columns for each group, and draw a summary as a chart.",
     ["lesson12"], "learn"),
    ("Is a difference real? Tests and effect sizes",
     "Test whether averages differ, and say how big the difference is.",
     ["tests_a"], "learn"),
    ("Review of the first week",
     "Remember the words of days 1 to 6 without looking, and use them together.",
     ["review_b7"], "review"),
    ("Clean the data and add columns",
     "Find and fill empty cells, fix text and numbers, and add new columns.",
     ["lesson11"], "learn"),
    ("Colours, groups and chart types",
     "Give each group its own colour, and draw lines, dots, histograms, boxes, violins, pies and areas.",
     ["lesson3", "lesson4"], "learn"),
    ("Counts, outliers and many tests",
     "Test counts of categories, and check shapes and outliers.",
     ["tests_b"], "learn"),
    ("Averages, error bars, fit lines and axes",
     "Show averages with error bars, draw a line through dots, and choose the range of an axis.",
     ["lesson5", "lesson6"], "learn"),
    ("Choosing a test, and how the words are built",
     "Choose the right test with four questions, and learn the patterns that make words easy to guess.",
     ["choose_test", "families_saving"], "learn"),
    ("Several charts, and a figure for a journal",
     "Put several charts on one page, and size and save a figure for a journal.",
     ["lesson7", "lesson8"], "learn"),
    ("Review of the second week",
     "Remember the words of days 8 to 13 without looking, and use them together.",
     ["review_b14"], "review"),
    ("A whole analysis",
     "Go from a question and a file to a tested answer and a figure with panels A and B.",
     ["lesson15"], "learn"),
    ("Lists and grids of numbers",
     "Do maths on lists and grids of numbers, and make random numbers.",
     ["lesson13"], "learn"),
    ("Models: explain one column from several",
     "Explain one column from several others with a model.",
     ["models_one"], "learn"),
    ("Models for yes-or-no answers and counts",
     "Explain a yes-or-no column and a count, and read an odds ratio.",
     ["models_kinds"], "learn"),
    ("Groups within groups: mixed models",
     "Allow for pupils in the same school with a mixed model.",
     ["models_mixed"], "learn"),
    ("Working with a model",
     "Check a model with its pictures, ask whether a column helps, and say how sure a prediction is.",
     ["lesson21"], "learn"),
    ("Review of the third week",
     "Remember the words of days 15 to 20 without looking, and use them together.",
     ["review_b21"], "review"),
    ("Fitting lines, curves and formulas",
     "Fit lines, curves and formulas to a table.",
     ["fitting"], "learn"),
    ("Distributions and chances",
     "Work out chances from a distribution, and fit one to a column.",
     ["distributions"], "learn"),
    ("Survival curves",
     "Draw and test survival curves.",
     ["survival"], "learn"),
    ("Time series: dates, time windows, smoothing and trend",
     "Add the missing days of a series, average it over time windows, smooth it, test its trend and find its "
     "peaks.",
     ["time_series"], "learn"),
    ("Small project: a messy lab file, then look, clean and sum up",
     "Tidy a lab file that is messy on purpose, then choose a question and a file, look at it, clean it and sum "
     "it up.",
     ["lesson37", "bproj_a"], "project"),
    ("Small project: test, figure and results",
     "Finish your project with a test, a figure and two sentences of results.",
     ["bproj_b"], "project"),
    ("Review of the whole course",
     "Remember words from every week without looking, and use them together in one program.",
     ["review_b28"], "review"),
    ("Final test from memory",
     "Answer questions on the whole course and write a whole analysis from memory.",
     ["final_test"], "final"),
    ("A look back",
     "Look back over the course, do your hardest day again, and take a first look at pandas.",
     ["look_back"], "learn"),
]

# Extra days, after the 30 and the same in both tracks: optional, opened only with sdata.show_day(31) or (32).
_EXTRA = [
    ("Patterns across many columns",
     "Find patterns across many columns with principal components, clusters, NMDS and PERMANOVA.",
     ["lesson17"], "extra"),
    ("Planning a study: how many values you need",
     "Work out how many values a study needs, and the chance of finding a difference with the values you have.",
     ["power"], "extra"),
]
EXTRA_DAYS = tuple(range(DAYS_IN_A_TRACK + 1, DAYS_IN_A_TRACK + 1 + len(_EXTRA)))

DAYS = {"python": _PYTHON + _EXTRA, "beginner": _BEGINNER + _EXTRA}

# ---------------------------------------------------------------- the order before 2026-11-23 (course 1)
# Only the units of each day, to move an old progress file to the new order: a new day counts as done when
# every one of its units was on a day opened before. A unit split since then stands for its parts.
COURSE = 2
_COURSE_1_UNITS = {
    "python": [["lesson1", "lesson2", "first_table"], ["lesson3", "families_saving"], ["lesson4"],
               ["lesson5", "lesson6"], ["lesson7", "lesson8"], ["lesson9", "lesson10"], ["review_p7"], ["lesson11"],
               ["lesson12", "lesson13"], ["tests_a"], ["tests_b"], ["choose_test"], ["lesson15"], ["review_p14"],
               ["lesson16"], ["lesson21"], ["lesson17"], ["lesson18"], ["fitting", "distributions"],
               ["time_series"], ["review_p21", "proj_question"], ["proj_clean"], ["proj_explore"],
               ["proj_figures"], ["proj_tests"], ["proj_model"], ["proj_text"], ["review_p28", "proj_finish"],
               ["final_test"], ["compare_pandas"]],
    "beginner": [["py_values"], ["py_lists"], ["py_errors", "lesson1"], ["lesson2"], ["lesson3"], ["lesson4"],
                 ["review_b7"], ["lesson5"], ["lesson6"], ["lesson7"], ["lesson8", "families_saving"], ["lesson9"],
                 ["lesson10"], ["review_b14"], ["lesson11"], ["lesson12"], ["lesson13"], ["tests_a"], ["tests_b"],
                 ["choose_test", "lesson15"], ["review_b21"], ["lesson16"], ["lesson21"], ["lesson17"],
                 ["lesson18"], ["fitting", "distributions"], ["time_series"], ["bproj_a"], ["final_test"],
                 ["bproj_b", "look_back"]],
}
_SPLIT_UNITS = {"lesson16": ("models_one", "models_kinds", "models_mixed"), "lesson18": ("survival", "power")}


# ---------------------------------------------------------------- putting a day together
def _unit_do(name: str) -> list[str]:
    unit = UNITS[name]
    do = list(unit["do"]) if "do" in unit else [_lesson_do(n) for n in unit["lessons"]]
    return do + ([unit["more"]] if unit.get("more") else [])


def _has_recall(track: str, number: int) -> bool:
    return any(UNITS[u].get("recall") for u in DAYS[track][number - 1][2])


def _recall_of(track: str, number: int) -> list[tuple[str, str]]:
    return [qa for u in DAYS[track][number - 1][2] for qa in UNITS[u].get("recall", [])]


# How far back the warm-up looks: yesterday, about three days ago, about a week ago and, later,
# two weeks ago. Review and final days look back over everything.
_GAPS = (1, 3, 7, 14)
_REVIEW_GAPS = (1, 2, 3, 4, 5, 6, 7, 10, 14, 21)
_FINAL_GAPS = (1, 2, 3, 5, 7, 9, 11, 13, 15, 17, 19, 22, 25, 28)


def _source_days(track: str, number: int) -> list[int]:
    """The earlier days the warm-up of a day asks about: for each gap, the nearest earlier day with
    recall questions that is not already chosen."""
    kind = DAYS[track][number - 1][3]
    gaps = {"review": _REVIEW_GAPS, "final": _FINAL_GAPS}.get(kind, _GAPS)
    chosen: list[int] = []
    for gap in gaps:
        day = number - gap
        while day >= 1 and (day in chosen or not _has_recall(track, day)):
            day -= 1
        if day >= 1:
            chosen.append(day)
    return chosen


MIN_WARM_UP = 3


def _warm_up_sources(track: str, number: int, last_asked: dict[int, int], used: dict[int, int]) -> list[int]:
    """The source day of each warm-up question.

    Learning days follow the gaps: yesterday, about three days ago, about a week ago. Early on, when
    there are fewer earlier days than questions, the most recent days are asked about twice (with a
    different question). Review, project and final days mix the whole course: first the days with
    questions not asked yet, then the days asked about longest ago; on a tie, the earlier day first,
    so the newest days do not crowd out an old question that has not come up yet."""
    sources = _source_days(track, number)
    if DAYS[track][number - 1][3] not in ("learn", "extra"):
        earlier = [d for d in range(1, number) if _has_recall(track, d)]
        unasked = {d: used.get(d, 0) < len(_recall_of(track, d)) for d in earlier}
        earlier.sort(key=lambda d: (not unasked[d], last_asked.get(d, 0), d))
        return earlier[:max(len(sources), MIN_WARM_UP)]
    earlier = [d for d in range(number - 1, 0, -1) if _has_recall(track, d)]
    i = 0
    while earlier and len(sources) < MIN_WARM_UP:
        sources.append(earlier[i % len(earlier)])
        i += 1
    return sources


SPACED_GAPS = (3, 7)  # a core word comes back 3 and 7 days after it is taught, and in the final test


def _spaced_of(track: str, number: int) -> list[tuple[str, str]]:
    return [qa for u in DAYS[track][number - 1][2] for qa in UNITS[u].get("spaced", [])]


def _spaced_for(track: str, number: int) -> list[tuple[str, str, int]]:
    """The core-word questions due on a day: those taught SPACED_GAPS days before, or every one on the
    final day (spacing and retrieval: Cepeda et al. 2006; Roediger & Karpicke 2006)."""
    if DAYS[track][number - 1][3] == "final":
        days = range(1, number)
    else:
        days = [number - gap for gap in SPACED_GAPS if number - gap >= 1]
    return [(q, a, day) for day in days for q, a in _spaced_of(track, day)]


def _warm_up_table(track: str) -> list[list[tuple[str, str, int]]]:
    """The warm-up of every day: [(question, answer, from day)]. Each time a day is asked about, the
    next of its questions is used, so the questions change. The final test asks every question of a day
    that has not come up yet, so the words of the last learning days are asked too. Then the core-word
    questions that are due (spaced=)."""
    used: dict[int, int] = {}
    last_asked: dict[int, int] = {}
    out = []
    for number in range(1, len(DAYS[track]) + 1):
        final = DAYS[track][number - 1][3] == "final"
        found = []
        for source in _warm_up_sources(track, number, last_asked, used):
            last_asked[source] = number
            questions = _recall_of(track, source)
            how_many = max(1, len(questions) - used.get(source, 0)) if final else 1
            for _ in range(how_many):
                q, a = questions[used.get(source, 0) % len(questions)]
                used[source] = used.get(source, 0) + 1
                found.append((q, a, source))
        asked = {q for q, _, _ in found}
        found += [item for item in _spaced_for(track, number) if item[0] not in asked]
        out.append(found)
    return out


_WARM_UPS: dict[str, list] = {}


def warm_up(track: str, number: int) -> list[tuple[str, str, int]]:
    """The warm-up questions of a day: [(question, answer, the day it comes from)]."""
    if track not in _WARM_UPS:
        _WARM_UPS[track] = _warm_up_table(track)
    return _WARM_UPS[track][number - 1]


WORDS_PER_UNIT = 4  # the words to look up on a day: the first ones of each unit, at most 8
WORDS_PER_DAY = 8


def plan(track: str, number: int) -> dict:
    """Everything about one day, put together from its units."""
    title, goal, units, kind = DAYS[track][number - 1]
    found = dict(track=track, number=number, title=title, goal=goal, kind=kind, units=list(units),
                 lessons=[], manual=[], words=[], do=[], examples=[], errors=[], task=[], solutions=[],
                 needs_r=[], r_packages=[], warm_up=warm_up(track, number))
    for name in units:
        unit = UNITS[name]
        for n in unit["lessons"]:
            if n not in found["lessons"]:
                found["lessons"].append(n)
        for ref in unit.get("manual", []):
            if ref not in found["manual"]:
                found["manual"].append(ref)
        for word in unit.get("words", [])[:WORDS_PER_UNIT]:
            if word not in found["words"] and len(found["words"]) < WORDS_PER_DAY:
                found["words"].append(word)
        found["do"] += _unit_do(name)
        found["examples"] += unit.get("examples", [])
        found["errors"] += unit.get("errors", [])
        found["task"] += unit.get("task", [])
        found["solutions"] += unit.get("solutions", [])
        if unit.get("needs_r"):
            found["needs_r"].append(unit["needs_r"])
            for package in unit["r_packages"]:
                if package not in found["r_packages"]:
                    found["r_packages"].append(package)
    return found


def needs_r_line(p: dict) -> str | None:
    """The "Needs R" line of a day, or None when the day needs no R."""
    if not p["needs_r"]:
        return None
    from .learn import needs_r_text

    words = " and ".join(p["needs_r"])
    return needs_r_text(f"{words} need{'' if ' and ' in words else 's'} R.", packages=tuple(p["r_packages"]))


def all_code() -> list[tuple[str, str]]:
    """(where, code) for every piece of code in the 30 days that must run: examples and solutions."""
    found = []
    for name, unit in UNITS.items():
        for i, block in enumerate(unit.get("examples", []), start=1):
            body = "\n".join(c for c, _ in block)
            found.append((f"{name} example {i}", body))
        for i, (source, _) in enumerate(unit.get("solutions", []), start=1):
            if source:
                found.append((f"{name} solution {i}", source))
    return found


# ---------------------------------------------------------------- progress: one small file on this computer
# Only three things are kept: the track, the day you started and the date each day was first opened.
# Nothing is ever sent anywhere. SIMPLYDATA_PROGRESS_FILE chooses another file (the tests use it).
PROGRESS_ENV = "SIMPLYDATA_PROGRESS_FILE"
GUIDE_URL = "https://bioforkgithub.github.io/simplydata/manual/simplydata_30_days.pdf"
MANUAL_NAME = "simplydata_manual.pdf"


def progress_file() -> Path:
    """Where the progress is kept: SIMPLYDATA_PROGRESS_FILE, else .simplydata/progress.json in your home folder."""
    chosen = os.environ.get(PROGRESS_ENV)
    return Path(chosen).expanduser() if chosen else Path.home() / ".simplydata" / "progress.json"


def _date_today() -> datetime.date:
    return datetime.date.today()


def _read_progress() -> dict | None:
    path = progress_file()
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        course = data.get("course", 1)
        progress = dict(track=data["track"], started=datetime.date.fromisoformat(data["started"]),
                        opened={int(n): datetime.date.fromisoformat(d) for n, d in data.get("opened", {}).items()},
                        skipped={int(n) for n in data.get("skipped", [])})
        days = progress["opened"].keys() | progress["skipped"]
        if (progress["track"] not in TRACK_NAMES or course not in (1, COURSE)
                or not all(1 <= n <= DAYS_IN_A_TRACK for n in days)):
            raise ValueError("unknown track, course or day")
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        print(_wrap(f"(Your progress file {path} could not be read, so this is shown as if you had not started. "
                    "sdata.start_30_days(start_again=True) makes a new one.)"))
        print()
        return None
    if course == 1:
        progress = _move_to_new_order(progress)
        _write_progress(progress)
        if progress["opened"]:
            done, number = len(progress["opened"]), _next_number(progress)
            where = (f"today carries on with day {number}, the first day not done yet" if number <= DAYS_IN_A_TRACK
                     else "you have done them all")
            print(_wrap(f"(The 30 days have a new order: tables and tests now come earlier. Your progress was "
                        f"moved to it: the {done} days whose lessons you had done are ticked, and {where}. "
                        "sdata.show_day() lists them all.)"))
            print()
    return progress


def _move_to_new_order(progress: dict) -> dict:
    """A progress file of the order before 2026-11-23 (course 1, no "course" in the file), in the new order: a
    new day is done when every one of its units was on a day opened before, on the latest of those dates. A
    track that was finished stays finished."""
    old = progress["opened"]
    days = DAYS[progress["track"]][:DAYS_IN_A_TRACK]
    if DAYS_IN_A_TRACK in old:
        opened = {n: old[DAYS_IN_A_TRACK] for n in range(1, DAYS_IN_A_TRACK + 1)}
        return dict(progress, opened=opened, skipped=set())
    done: dict[str, datetime.date] = {}
    for number, date in old.items():
        for unit in _COURSE_1_UNITS[progress["track"]][number - 1]:
            for part in _SPLIT_UNITS.get(unit, (unit,)):
                done[part] = max(date, done.get(part, date))
    opened = {}
    for number, (_, _, units, _) in enumerate(days, start=1):
        if all(u in done for u in units):
            opened[number] = max(done[u] for u in units)
    return dict(progress, opened=opened, skipped=set())


def _next_number(progress: dict) -> int:
    """The day to do next: the first day neither opened nor passed over with follow_calendar=True
    (DAYS_IN_A_TRACK + 1 when there is none)."""
    return next((n for n in range(1, DAYS_IN_A_TRACK + 1)
                 if n not in progress["opened"] and n not in progress["skipped"]), DAYS_IN_A_TRACK + 1)


def _write_progress(progress: dict) -> None:
    path = progress_file()
    data = {
        "about": "Progress in 30 days of simplydata, kept only on this computer. Delete this file to forget it.",
        "course": COURSE,
        "track": progress["track"],
        "started": progress["started"].isoformat(),
        "opened": {str(n): d.isoformat() for n, d in sorted(progress["opened"].items())},
    }
    if progress.get("skipped"):
        data["skipped"] = sorted(progress["skipped"])
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    except OSError:
        print(_wrap(f"(Your progress could not be saved in {path}. To keep it in another file, set the "
                    f"environment variable {PROGRESS_ENV} to that file's name.)"))


# ---------------------------------------------------------------- checking what was typed
def _track(track) -> str:
    """"python" or "beginner", from what was typed ("Python", "beginners" ...)."""
    typed = track.strip().lower() if isinstance(track, str) else None
    if typed is not None and typed.rstrip("s") in TRACK_NAMES:
        return typed.rstrip("s")
    lines = [f"There is no track called {track!r}. There are two:",
             '  track="python"    for people who already write some Python',
             '  track="beginner"  for people who have never programmed']
    guesses = suggest(typed, list(TRACK_NAMES), n=1) if typed else []
    if guesses:
        lines.insert(1, f'Did you mean track="{guesses[0]}"?')
    raise SimplydataError("\n".join(lines))


def _day_number(number, word: str) -> int:
    if isinstance(number, bool) or not isinstance(number, int) or not 1 <= number <= EXTRA_DAYS[-1]:
        extra = " and ".join(map(str, EXTRA_DAYS))
        raise SimplydataError(
            f"There are days 1 to {DAYS_IN_A_TRACK} and the extra days {extra}, so sdata.{word}({number!r}) does "
            f"not exist.\nWrite the day as a whole number, such as sdata.{word}(5); sdata.show_day() lists all "
            f"{DAYS_IN_A_TRACK} days and the extra days.")
    return number


# ---------------------------------------------------------------- printing a day
WIDTH = 78


def _wrap(text: str, indent: str = "", first: str | None = None) -> str:
    return textwrap.fill(text, WIDTH, initial_indent=indent if first is None else first, subsequent_indent=indent,
                         break_long_words=False, break_on_hyphens=False)


def help_name(key: str) -> str:
    """How a word is written in sdata.help("..."): "table.keep_rows_where", "bars", "show=", "today"."""
    return key[len("sdata."):] if key.startswith("sdata.") else key


def _track_title(track: str) -> str:
    return TRACKS[track]["title"]


def _print_day(p: dict, footer: str) -> None:
    number, track = p["number"], p["track"]
    if number in EXTRA_DAYS:
        title = f"Extra day {number}, after the {DAYS_IN_A_TRACK} days ({_track_title(track)}): {p['title']}"
    else:
        title = f"Day {number} of {DAYS_IN_A_TRACK} ({_track_title(track)}): {p['title']}"
    print(title)
    print("=" * min(len(title), WIDTH))
    print(_wrap("Goal: " + p["goal"] + " About an hour."))
    print()
    print("1. Warm-up, 5 minutes: answer from memory, without looking back")
    if p["warm_up"]:
        for i, (question, _, source) in enumerate(p["warm_up"], start=1):
            print(_wrap(f"(day {source}) {question}", "       ", f"   {i:>2}. "))
        print(f"   Then check: sdata.show_answers({number})")
    else:
        print("   Nothing to remember yet on day 1: just start.")
    print()
    print("2. What to do")
    for line in p["do"]:
        print(_wrap(line, "     ", "   - "))
    if p["manual"] or p["lessons"]:
        refs = [f"lesson {n}" for n in p["lessons"]] + [f'"{t}"' for _, t in p["manual"]]
        print(_wrap(f"In the manual ({MANUAL_NAME}): " + ", ".join(refs) + ".", "     ", "   "))
    if p["words"]:
        print(_wrap("Words to look up: " + ", ".join(f'sdata.help("{help_name(k)}")' for k in p["words"]),
                    "     ", "   "))
    if needs_r_line(p):
        print(_wrap("Needs R: " + needs_r_line(p), "     ", "   "))
    for block in p["examples"]:
        print()
        print("   Example (type it yourself)")
        for code, _ in block:
            print(f"       {code}")
        print("   What each line does")
        for code, explain in block:
            print(f"       {code}")
            print(_wrap(explain, "           "))
    if p["errors"]:
        print()
        print("   Errors to make on purpose (read the last line of each error first)")
        for code, _, meaning in p["errors"]:
            for line in code.splitlines():
                print(f"       {line}")
            print(_wrap(meaning, "           "))
    print()
    print("3. Try it yourself, without looking back")
    for i, task in enumerate(p["task"], start=1):
        print(_wrap(task, "       ", f"   {i:>2}. "))
    print(f"   Stuck, or done? Worked answers: sdata.show_answers({number})")
    print()
    print(_wrap(footer))


def _print_answers(p: dict) -> None:
    number = p["number"]
    title = f"Answers to day {number} ({_track_title(p['track'])}): {p['title']}"
    print(title)
    print("=" * min(len(title), WIDTH))
    if p["warm_up"]:
        print()
        print("Warm-up")
        for i, (question, answer, source) in enumerate(p["warm_up"], start=1):
            print(_wrap(f"(day {source}) {question}", "       ", f"   {i:>2}. "))
            print(_wrap(answer, "       ", "       "))
    print()
    print("Try it yourself")
    print(_wrap("There is often more than one good answer: if yours runs and answers the question, it is right.",
                "   ", "   "))
    for i, (task, (code, explain)) in enumerate(zip(p["task"], p["solutions"]), start=1):
        print()
        print(_wrap(task, "       ", f"   {i:>2}. "))
        if code:
            print(textwrap.indent(code, "         "))
        print(_wrap(explain, "       ", "       "))


def _next_footer(track: str, number: int, browsing: bool) -> str:
    if number in EXTRA_DAYS:
        after = (f" Next: sdata.show_day({number + 1})  {DAYS[track][number][0]}" if number < EXTRA_DAYS[-1] else "")
        return ("An extra day: it is optional, and sdata.show_today() never opens it, so your place in the 30 "
                "days stays where it was." + after)
    if number >= DAYS_IN_A_TRACK:
        return ("This is the last day. Well done for getting here! Go back to any day with sdata.show_day(n), "
                "and keep using sdata.help() as you work.")
    title = DAYS[track][number][0]
    if browsing:
        return f"Next: sdata.show_day({number + 1})  {title}"
    return (f"Tomorrow: day {number + 1}, {title}. Type sdata.show_today() tomorrow, or sdata.go_to_next_day() to go on "
            "now.")


def _print_not_started() -> None:
    print(_wrap("You have not started the 30 days of simplydata yet. Choose a track and start with one line:"))
    print("    sdata.start_30_days()                    if you already write some Python")
    print('    sdata.start_30_days(track="beginner")    if you have never programmed')
    print(_wrap("Below is day 1 of the Python track, so you can see what a day looks like. Nothing is "
                "marked as started."))
    print()


def _print_finished(progress: dict) -> None:
    track = progress["track"]
    print(_wrap(f"You have opened all {DAYS_IN_A_TRACK} days of the {_track_title(track)}. Well done!"))
    print(_wrap("Look back at any day with sdata.show_day(n) and its answers with sdata.show_answers(n). To go "
                f'through them again from day 1, type sdata.start_30_days(track="{track}", start_again=True).'))


def _open_day(progress: dict, number: int, notes: list[str]) -> None:
    """Remember that a day was opened today, then show it."""
    if number not in progress["opened"]:
        progress["opened"][number] = _date_today()
        _write_progress(progress)
    for note in notes:
        print(_wrap(note))
        print()
    _print_day(plan(progress["track"], number), _next_footer(progress["track"], number, browsing=False))


def _when(date: datetime.date) -> str:
    return f"{date.day} {date:%B %Y}"


# ---------------------------------------------------------------- the words
def start_30_days(track="python", start_again=False) -> None:
    """Start 30 days of simplydata: an hour a day of warm-up questions, lessons and tasks. sdata.start_30_days()

    track="python" (the normal choice) is for people who already write some Python; track="beginner"
    starts with just enough Python, spread over the first three days. The day you start is kept in a small file on this
    computer (nothing is sent anywhere), so that sdata.show_today() knows which day comes next. If you have
    started already, it says so and changes nothing; start_again=True starts again from day 1:
    sdata.start_30_days(track="beginner", start_again=True).
    """
    track = _track(track)
    old = _read_progress()
    if old is not None and not start_again:
        print(_wrap(f"You started the 30 days ({_track_title(old['track'])}) on {_when(old['started'])} and have "
                    f"opened {len(old['opened'])} of the {DAYS_IN_A_TRACK} days. Type sdata.show_today() to carry on."))
        again = old["track"]
        other = next(t for t in TRACK_NAMES if t != again)
        print(_wrap(f'To start the {_track_title(again)} again from day 1, type '
                    f'sdata.start_30_days(track="{again}", start_again=True); to switch to the '
                    f'{_track_title(other)}, type sdata.start_30_days(track="{other}", start_again=True).'))
        return None
    progress = dict(track=track, started=_date_today(), opened={}, skipped=set())
    info = TRACKS[track]
    print(_wrap(f"Welcome to 30 days of simplydata: the {info['title']}, {info['who']}."))
    print(_wrap(info["about"]))
    print()
    print(_wrap("Each day takes about an hour: a 5-minute warm-up of questions on earlier days (answer them "
                "from memory: trying to remember is what makes words stick), a lesson or two, and a task to do "
                "without looking back."))
    print()
    print("  sdata.show_today()       shows the day to do next; type it every day")
    print("  sdata.show_answers()     the answers to the warm-up and the task")
    print("  sdata.show_day()         all 30 days and the extra days, with the ones you have opened ticked")
    print("  sdata.go_to_next_day()    goes on to the next day now, to do two in one go")
    print()
    print(_wrap("Missed a few days? That is fine: sdata.show_today() carries on where you stopped."))
    print(_wrap(f"Your progress is kept only on this computer, in {progress_file()}."))
    print(_wrap(f"The printable guide, with every day and a calendar to tick: {GUIDE_URL}"))
    print()
    _open_day(progress, 1, [])
    return None


def show_today(follow_calendar=False) -> None:
    """Show today's day of the 30 days of simplydata: warm-up questions, what to do and a task. sdata.show_today()

    The first day you have not done comes next, so a day you miss is never lost: show_today() carries
    on where you stopped (on the same date it shows the same day again). If you have fallen more than
    a day behind the calendar it says so; follow_calendar=True jumps to the calendar's day instead:
    sdata.show_today(follow_calendar=True). Not started yet? It shows how to start, and day 1.
    """
    progress = _read_progress()
    if progress is None:
        _print_not_started()
        _print_day(plan("python", 1), "To start, type sdata.start_30_days().")
        return None
    date = _date_today()
    calendar = max(1, (date - progress["started"]).days + 1)
    opened = progress["opened"]
    last = max(opened, default=0)
    opened_today = [n for n, d in opened.items() if d == date]
    notes = []
    if follow_calendar:
        number = max(min(calendar, DAYS_IN_A_TRACK), 1)
        passed = [n for n in range(1, number) if n not in opened and n not in progress["skipped"]]
        if passed:
            progress["skipped"] |= set(passed)
            skipped = (f"Day {passed[0]} was" if len(passed) == 1 else
                       f"Days {passed[0]} to {passed[-1]} were" if passed[-1] - passed[0] == len(passed) - 1 else
                       "Days " + ", ".join(map(str, passed[:-1])) + f" and {passed[-1]} were")
            notes.append(f"Following the calendar: day {number}. {skipped} not opened; sdata.show_day(n) shows any day.")
            if number in opened:
                _write_progress(progress)
    elif opened_today:
        number = max(opened_today)
    else:
        number = _next_number(progress)
        last = max(opened, key=lambda n: (opened[n], n), default=0)  # the day opened last, by date
        if last and calendar - number >= 2 and number <= DAYS_IN_A_TRACK:
            notes.append(f"By the calendar it is day {min(calendar, DAYS_IN_A_TRACK)}. You last opened day {last}, "
                         f"on {_when(opened[last])}. The days build on each other, so today carries on with day "
                         f"{number}: nothing is lost by taking a break. To follow the calendar instead, type "
                         "sdata.show_today(follow_calendar=True).")
    if number > DAYS_IN_A_TRACK:
        _print_finished(progress)
        return None
    _open_day(progress, number, notes)
    return None


def go_to_next_day() -> None:
    """Go on to the next day now, without waiting for tomorrow. sdata.go_to_next_day()

    It opens the next day not done yet, so two days can be done in one go. Tomorrow, sdata.show_today()
    carries on from there.
    """
    progress = _read_progress()
    if progress is None:
        _print_not_started()
        _print_day(plan("python", 1), "To start, type sdata.start_30_days().")
        return None
    number = _next_number(progress)
    if number > DAYS_IN_A_TRACK:
        _print_finished(progress)
        return None
    _open_day(progress, number, [])
    return None


def _chosen_track(track) -> str:
    if track is not None:
        return _track(track)
    progress = _read_progress()
    return progress["track"] if progress else "python"


def show_day(number=None, track=None) -> None:
    """Show any day of the 30 days, without changing where you are. sdata.show_day(5)

    sdata.show_day() on its own lists all 30 days and the two extra days (31 and 32, optional), with a tick
    for each day you have opened. The track is
    the one you started, else "python": sdata.show_day(1, track="beginner") shows the other one.
    number= is the number of the day, the first thing in the brackets.
    """
    track = _chosen_track(track)
    if number is not None:
        number = _day_number(number, "day")
        _print_day(plan(track, number), _next_footer(track, number, browsing=True))
        return None
    progress = _read_progress()
    opened = progress["opened"] if progress and progress["track"] == track else {}
    heading = f"30 days of simplydata ({_track_title(track)}, {TRACKS[track]['who']})"
    print(heading)
    print("=" * min(len(heading), WIDTH))
    for n, (title, _, units, kind) in enumerate(DAYS[track], start=1):
        if n == EXTRA_DAYS[0]:
            print()
            print(_wrap("Extra days, optional (sdata.show_today() never opens them; type sdata.show_day(n)):"))
        tick = "[x]" if n in opened else "[ ]"
        lessons = sorted({les for u in units for les in UNITS[u]["lessons"]})
        where = f"  (lesson {', '.join(map(str, lessons))})" if lessons and kind in ("learn", "extra") else ""
        mark = {"review": "  - review", "project": "  - project", "final": "  - final test"}.get(kind, "")
        print(_wrap(f"{title}{where}{mark}", "            ", f"{tick} {n:>2}. "))
    print()
    if progress is None:
        print(_wrap('Not started yet: sdata.start_30_days() starts the Python track, '
                    'sdata.start_30_days(track="beginner") the beginner track.'))
    else:
        print(_wrap(f"Started on {_when(progress['started'])}. Type sdata.show_today() for the day to do next, "
                    "or sdata.show_day(n) to look at any day."))
    return None


def show_answers(number=None, track=None) -> None:
    """The answers to a day's warm-up questions, and a worked answer to its task. sdata.show_answers(5)

    sdata.show_answers() on its own gives the answers to the day you opened last. The track is the one you
    started, else "python": sdata.show_answers(5, track="beginner").
    number= is the number of the day, the first thing in the brackets.
    """
    track = _chosen_track(track)
    if number is None:
        progress = _read_progress()
        number = max(progress["opened"], default=1) if progress else 1
    number = _day_number(number, "answers")
    _print_answers(plan(track, number))
    return None
