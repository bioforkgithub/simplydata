"""Build the simplydata Exercise Book: docs/exercises/exercise_book.md and the answer notebooks.

The book has only the exercises. The model answers live in one Jupyter notebook per chapter,
docs/exercises/answers/chapter_NN_<name>.ipynb: a Markdown cell with the question, then a code cell
with the answer, in simplydata words only. Both are written from the list below, so a question
reads the same in the book and in its notebook.

    python docs/make_exercise_book.py      # write the book and the (empty) notebooks

Then run the notebooks so that readers see the right output, for example
    jupyter nbconvert --to notebook --execute --inplace docs/exercises/answers/*.ipynb
tests/test_exercise_book.py runs every answer on GitHub and checks that the book holds no answers.

Levels: starter (one word, used correctly), middle (a short chain of words that answers a real
question), challenge (a small analysis from a question to an answer or a figure).
"""

from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent / "exercises"
BOOK = HERE / "exercise_book.md"
ANSWERS = HERE / "answers"

WELCOME = (
    "Practise in any order you like: pick what you need today, skip what you already know, and come back "
    "whenever you want. There is no wrong place to start."
)

# Each chapter: (file name, title, manual lesson, exercises). Each exercise: (level, question, data, hint, answer).
CHAPTERS = [
    (
        "chapter_01_tables_open_and_look",
        "Tables: open one and look at it",
        9,
        [
            ("starter", "How many rows does the weather table have?", 'sdata.get_example("weather")', None,
             'sdata.get_example("weather").count_rows()'),
            ("starter", "Show the first 8 rows of the fruit table.", 'sdata.get_example("fruit")', None,
             'sdata.get_example("fruit").show_first_rows(8)'),
            ("starter", "What are the names of the columns in the school table?", 'sdata.get_example("school")', None,
             'sdata.get_example("school").get_column_names()'),
            ("starter",
             "Make your own table of four planets, with their names and their distance from the Sun in millions "
             "of kilometres: Mercury 58, Venus 108, Earth 150 and Mars 228. Print it.",
             "your own numbers", None,
             'planets = sdata.table({"planet": ["Mercury", "Venus", "Earth", "Mars"], "distance": [58, 108, 150, 228]})\n'
             "print(planets)"),
            ("middle", "Which cities are in the weather table, and how many rows does each city have?",
             'sdata.get_example("weather")', "One word counts how often each different value turns up in a column.",
             'sdata.get_example("weather").count_each("city")'),
            ("middle",
             "Which columns of the shop table have empty cells, and how many? Is each column numbers or text?",
             'sdata.get_example("shop")', "One word describes every column at once.",
             'sdata.get_example("shop").describe_columns()'),
            ("middle", "How many different fruits do the two shops sell, and which are they?",
             'sdata.get_example("fruit")',
             "First count the different values in the fruit column, then ask for the values themselves.",
             'fruit = sdata.get_example("fruit")\n'
             'fruit.count_different_values_in("fruit")\n'
             'fruit.get_different_values_in("fruit")'),
            ("middle",
             "The first 12 rows of the weather table are one city's year. Save them as a CSV file, open that "
             "file again as a new table, and check that it has 12 rows.",
             'sdata.get_example("weather")', "Keep the first rows, save, then give sdata.table the file name.",
             'sdata.get_example("weather").keep_first_rows(12).save("one_city.csv")\n'
             'sdata.table("one_city.csv").count_rows()'),
            ("challenge",
             "You are handed the school table for the first time. Write a short first look: how many pupils and "
             "how many columns, how many pupils in each school, how many passed and how many did not, and what "
             "the last 3 rows look like.",
             'sdata.get_example("school")',
             "Count the rows and the columns, count each value in two columns, then show the last rows.",
             'school = sdata.get_example("school")\n'
             "school.count_rows()\n"
             "school.count_columns()\n"
             'school.count_each("school")\n'
             'school.count_each("passed")\n'
             "school.show_last_rows(3)"),
            ("challenge",
             "Which fruit turns up on the most rows of the fruit table? Count the rows for each fruit, then draw "
             "the counts as a bar chart with the number written on each bar.",
             'sdata.get_example("fruit")',
             "Counting gives a new table, and any table can start a chart (Chapter 4 has more on charts).",
             'counts = sdata.get_example("fruit").count_each("fruit")\n'
             'counts.start_chart().draw_bars(x="fruit", y="count").write_numbers_on_bars()'),
        ],
    ),
    (
        "chapter_02_tables_choose_rows_and_columns",
        "Tables: choose rows and columns, and undo",
        10,
        [
            ("starter", "Keep only the name, subject and marks columns of the marks table.",
             'sdata.get_example("marks")', None,
             'sdata.get_example("marks").keep_columns("name", "subject", "marks").show_first_rows()'),
            ("starter", "Keep only the rows of fruit sold at the Market stall. How many rows are left?",
             'sdata.get_example("fruit")', None,
             'sdata.get_example("fruit").keep_rows_where("shop", is_equal_to="Market stall").count_rows()'),
            ("starter", "Sort the weather table so that the wettest month comes first, and show the top 5 rows.",
             'sdata.get_example("weather")', None,
             'sdata.get_example("weather").sort_by("rain", biggest_first=True).show_first_rows(5)'),
            ("starter", 'In the fruit table, give the column "count" the new name "number_sold".',
             'sdata.get_example("fruit")', None,
             'sdata.get_example("fruit").rename_column("count", to="number_sold").get_column_names()'),
            ("middle", "Which were the three warmest months in Frostby?", 'sdata.get_example("weather")',
             "Keep the city's rows first, then keep the rows with the biggest temperature.",
             "(\n"
             '    sdata.get_example("weather")\n'
             '    .keep_rows_where("city", is_equal_to="Frostby")\n'
             '    .keep_biggest_rows(how_many=3, by="temperature")\n'
             '    .keep_columns("month", "temperature")\n'
             ")"),
            ("middle",
             "Keep the Maths rows with marks above 70 and count them. Then take back the last step: how many "
             "Maths rows are there in all? Put the step back again, and list every step you took.",
             'sdata.get_example("marks")',
             "Every change can be taken back, and put back again; one word lists the steps.",
             'marks = sdata.get_example("marks")\n'
             'marks.keep_rows_where("subject", is_equal_to="Maths").keep_rows_where("marks", is_above=70).count_rows()\n'
             "marks.undo().count_rows()\n"
             "marks.redo().count_rows()\n"
             "marks.show_steps()"),
            ("middle", "What mark did Chen get in English?", 'sdata.get_example("marks")',
             "Keep the one row where both things are true, then read one cell of it.",
             "(\n"
             '    sdata.get_example("marks")\n'
             "    .keep_rows_where(\"name == 'Chen' and subject == 'English'\")\n"
             '    .get_cell_at(row=0, column="marks")\n'
             ")"),
            ("middle", "Who got the best mark in each subject? Show only the subject, the name and the mark.",
             'sdata.get_example("marks")', "The word that keeps the biggest rows can do it for each group.",
             "(\n"
             '    sdata.get_example("marks")\n'
             '    .keep_biggest_rows(how_many=1, by="marks", for_each_group_in="subject")\n'
             '    .keep_columns("subject", "name", "marks")\n'
             ")"),
            ("challenge",
             "A summer report. Keep June, July and August (month numbers 6 to 8), leave out Frostby and the two "
             'wind columns, and call the temperature column "temp". What was the average summer temperature in '
             "each of the two cities left?",
             'sdata.get_example("weather")',
             "Choose rows by a range of numbers, remove rows and columns, rename, and then find an average for "
             "each group (Chapter 4).",
             "(\n"
             '    sdata.get_example("weather")\n'
             '    .keep_rows_where("month_number", is_between=[6, 8])\n'
             '    .remove_rows_where("city", is_equal_to="Frostby")\n'
             '    .remove_columns("wind_direction", "wind_speed")\n'
             '    .rename_column("temperature", to="temp")\n'
             '    .find_average_of("temp", for_each_group_in="city")\n'
             ")"),
            ("challenge",
             "Do the shops' busiest days also have the most customers? Draw customers against sales as dots, "
             "coloured by shop, for the 20 days with the biggest sales, and next to it the same chart for the 20 "
             "days with the smallest sales.",
             'sdata.get_example("shop")',
             "Keep the biggest rows and start a chart; go back to the whole table; keep the smallest rows and "
             "start a second chart; then put the two charts side by side.",
             'shop = sdata.get_example("shop")\n'
             'busy = shop.keep_biggest_rows(how_many=20, by="sales").start_chart()\n'
             'busy.draw_dots(x="customers", y="sales", colour="shop").write_title_on_top("20 busiest days")\n'
             "shop.start_again()\n"
             'quiet = shop.keep_smallest_rows(how_many=20, by="sales").start_chart()\n'
             'quiet.draw_dots(x="customers", y="sales", colour="shop").write_title_on_top("20 quietest days")\n'
             "sdata.put_side_by_side(busy, quiet)"),
        ],
    ),
    (
        "chapter_03_tables_clean_and_add_columns",
        "Tables: clean the data and add new columns",
        11,
        [
            ("starter", "How many empty cells does each column of the school table have?",
             'sdata.get_example("school")', None,
             'sdata.get_example("school").count_empty_cells_in()'),
            ("starter", 'Add a column "price_in_cents" to the fruit table: the price times 100.',
             'sdata.get_example("fruit")', None,
             'sdata.get_example("fruit").add_column("price_in_cents", "price * 100").show_first_rows()'),
            ("starter", "Round the hours in the marks table to whole numbers.", 'sdata.get_example("marks")', None,
             'sdata.get_example("marks").round_numbers_in("hours", 0).show_first_rows()'),
            ("starter", "Write the city names of the weather table in capital letters.",
             'sdata.get_example("weather")', None,
             'sdata.get_example("weather").turn_into_uppercase("city").count_each("city")'),
            ("middle",
             'Fill the empty cells of "sleep" in the school table with the average sleep, then check that no '
             "empty cells are left in that column.",
             'sdata.get_example("school")', "Fill first, then count the empty cells in that one column.",
             "(\n"
             '    sdata.get_example("school")\n'
             '    .fill_empty_cells_in("sleep", with_the="average")\n'
             '    .count_empty_cells_in("sleep")\n'
             ")"),
            ("middle",
             'A messy table: names " ola", "kari " and "Nils", and weights "31.5", "n/a" and "28". Take away the '
             "extra spaces, start each name with a capital letter, turn the weights into numbers, and describe the "
             "columns.",
             'sdata.table({"name": [" ola", "kari ", "Nils"], "weight": ["31.5", "n/a", "28"]})',
             "Three cleaning words, one per problem; a weight that is not a number becomes an empty cell.",
             '(\n'
             '    sdata.table({"name": [" ola", "kari ", "Nils"], "weight": ["31.5", "n/a", "28"]})\n'
             '    .remove_extra_spaces_in("name")\n'
             '    .turn_into_title_case("name")\n'
             '    .turn_into_numbers("weight")\n'
             "    .describe_columns()\n"
             ")"),
            ("middle",
             'Give every test in the marks table a level: "low" below 50, "middle" from 50 to below 70, and '
             '"high" from 70. How many tests are at each level?',
             'sdata.get_example("marks")', "Add a group column with two cut points and three names, then count.",
             "(\n"
             '    sdata.get_example("marks")\n'
             '    .add_group_column("level", from_column="marks", cut_at=[50, 70], names=["low", "middle", "high"])\n'
             '    .count_each("level")\n'
             ")"),
            ("middle",
             "In the shop table, add a column with the name of the weekday of each date, and a column with the "
             "sales per customer. Show the first rows.",
             'sdata.get_example("shop")', "One word takes a part of a date; another divides one column by another.",
             "(\n"
             '    sdata.get_example("shop")\n'
             '    .add_column_with_part_of_date("weekday", from_column="date", part="weekday name")\n'
             '    .add_column("sales_per_customer", by_dividing=["sales", "customers"])\n'
             "    .show_first_rows()\n"
             ")"),
            ("challenge",
             "On which weekday do the shops sell the most, on average? Answer with a table sorted from the best "
             "day to the worst, and a bar chart.",
             'sdata.get_example("shop")',
             "Add the weekday, find the average sales for each weekday (Chapter 4), sort, and draw bars.",
             "days = (\n"
             '    sdata.get_example("shop")\n'
             '    .add_column_with_part_of_date("weekday", from_column="date", part="weekday name")\n'
             '    .find_average_of("sales", for_each_group_in="weekday")\n'
             '    .sort_by("sales", biggest_first=True)\n'
             ")\n"
             "days.show()\n"
             'days.start_chart().draw_bars(x="weekday", y="sales")'),
            ("challenge",
             "Which five children have the biggest total over Maths, Science and English? Make one row per child, "
             "add the total and a place (1 for the best), keep the top five and draw their totals as bars.",
             'sdata.get_example("marks")',
             "Spread the subjects into columns, add a column from a formula, add a rank column, sort, keep the "
             "first rows.",
             "top_five = (\n"
             '    sdata.get_example("marks")\n'
             '    .keep_columns("name", "subject", "marks")\n'
             '    .spread_into_columns(names_from="subject", values_from="marks")\n'
             '    .add_column("total", "Maths + Science + English")\n'
             '    .add_rank_column("place", from_column="total")\n'
             '    .sort_by("place")\n'
             "    .keep_first_rows(how_many=5)\n"
             ")\n"
             "top_five.show()\n"
             'top_five.start_chart().draw_bars(x="name", y="total")'),
        ],
    ),
    (
        "chapter_04_tables_summaries_and_charts",
        "Tables: summaries, and from a table to a chart",
        12,
        [
            ("starter", "What is the average temperature over the whole weather table?",
             'sdata.get_example("weather")', None,
             'sdata.get_example("weather").find_average_of("temperature")'),
            ("starter", "How many pieces of fruit did each shop sell in all?", 'sdata.get_example("fruit")', None,
             'sdata.get_example("fruit").find_total_of("count", for_each_group_in="shop")'),
            ("starter", "What is the median mark in each subject?", 'sdata.get_example("marks")', None,
             'sdata.get_example("marks").find_median_of("marks", for_each_group_in="subject")'),
            ("starter", "What is the most common number of days absent in the school table?",
             'sdata.get_example("school")', None,
             'sdata.get_example("school").find_most_common_of("days_absent")'),
            ("middle", "Which city had the most rain over the year? List the cities from the wettest to the driest.",
             'sdata.get_example("weather")', "Find a total for each group, then sort the new table.",
             "(\n"
             '    sdata.get_example("weather")\n'
             '    .find_total_of("rain", for_each_group_in="city")\n'
             '    .sort_by("rain", biggest_first=True)\n'
             ")"),
            ("middle", "In Science, do children who study for more hours get higher marks?",
             'sdata.get_example("marks")', "Keep the Science rows, then find the correlation between two columns.",
             "(\n"
             '    sdata.get_example("marks")\n'
             '    .keep_rows_where("subject", is_equal_to="Science")\n'
             '    .find_correlation_between("hours", "marks")\n'
             ")"),
            ("middle",
             "For each shop, give the average, the median and the standard deviation of the sales, and the "
             "number of empty cells.",
             'sdata.get_example("shop")', "One word gives several summaries at once; say which ones you want.",
             "(\n"
             '    sdata.get_example("shop")\n'
             '    .find_summary_of("sales", for_each_group_in="shop",\n'
             '                     show=["average", "median", "standard deviation", "empty cells"])\n'
             ")"),
            ("middle", "What percent of the pupils passed in each school? Show the three schools with the most.",
             'sdata.get_example("school")',
             'Find the percent of rows where "passed" is "yes" for each school, then sort the new table.',
             "(\n"
             '    sdata.get_example("school")\n'
             '    .find_percent_of_rows_where("passed", is_equal_to="yes", for_each_group_in="school")\n'
             '    .sort_by("percent", biggest_first=True)\n'
             "    .show_first_rows(3)\n"
             ")"),
            ("challenge",
             "How did the sales of each shop change from month to month? Make a table of the total sales in each "
             "month for each shop, and draw it as a line chart with one line per shop.",
             'sdata.get_example("shop")',
             "Find the total for each shop and each date at once, with every month; then draw lines coloured "
             "by shop.",
             "months = (\n"
             '    sdata.get_example("shop")\n'
             '    .find_total_of("sales", for_each_group_in=["shop", "date"], every="month")\n'
             ")\n"
             "months.show()\n"
             'months.start_chart().draw_lines(x="date", y="sales", colour="shop")'),
            ("challenge",
             "Do pupils who eat breakfast get better marks? Find the average mark with and without breakfast, "
             "then the same in each school, and draw the school averages as bars coloured by breakfast.",
             'sdata.get_example("school")',
             "An average for each group; for two groups at once, give both column names in a list.",
             'school = sdata.get_example("school")\n'
             'school.find_average_of("marks", for_each_group_in="breakfast")\n'
             'averages = school.find_average_of("marks", for_each_group_in=["school", "breakfast"])\n'
             'averages.start_chart().draw_bars(x="school", y="marks", colour="breakfast")'),
        ],
    ),
    (
        "chapter_05_different_chart_types",
        "Different chart types",
        4,
        [
            ("starter",
             "How are the marks of the pupils spread out? Draw a histogram of the marks.",
             'sdata.get_example("school")',
             None,
             'sdata.get_example("school").start_chart().draw_histogram(x="marks")'),
            ("starter",
             "Compare the marks in the three classes with box plots: one box for each class.",
             'sdata.get_example("school")',
             None,
             'sdata.get_example("school").start_chart().draw_boxes(x="class", y="marks")'),
            ("starter",
             "How many pupils were absent for 0 days, for 1 day, for 2 days, and so on? Draw a bar for each number"
             " of days absent, as high as its number of rows.",
             'sdata.get_example("school")',
             None,
             'sdata.get_example("school").start_chart().draw_count_bars(x="days_absent")'),
            ("starter",
             "Draw the marks in each subject as dots, with every pupil's mark to be seen and no dot hiding "
             "another.",
             'sdata.get_example("marks")',
             None,
             'sdata.get_example("marks").start_chart().draw_all_dots(x="subject", y="marks")'),
            ("middle",
             "Which fruit makes up the biggest share of all the fruit sold? Find the total for each fruit, and "
             "draw the totals as a pie chart with a title.",
             'sdata.get_example("fruit")',
             "Find a total for each group, start a chart from the new table, then give the pie its labels and its "
             "values.",
             "(\n"
             '    sdata.get_example("fruit")\n'
             '    .find_total_of("count", for_each_group_in="fruit")\n'
             "    .start_chart()\n"
             '    .draw_pie(labels="fruit", values="count")\n'
             '    .write_title_on_top("Fruit sold in both shops")\n'
             ")"),
            ("middle",
             "When is each city warm, and when is it cold? Draw a heatmap with the months along the bottom, one "
             "row for each city, and the temperature written in each square.",
             'sdata.get_example("weather")',
             "A heatmap needs three columns: one for x, one for y, and one for the colour.",
             "(\n"
             '    sdata.get_example("weather")\n'
             "    .start_chart()\n"
             '    .draw_heatmap(x="month", y="city", value="temperature", with_numbers=True)\n'
             '    .write_title_on_top("Temperature through the year")\n'
             ")"),
            ("middle",
             "Do pupils who pass sleep longer than pupils who do not? Leave out the rows with an empty sleep cell,"
             " draw a violin for each group, and name both axes in plain words.",
             'sdata.get_example("school")',
             "Clean the table first, then draw the violins, then name the axes.",
             "(\n"
             '    sdata.get_example("school")\n'
             '    .remove_rows_with_empty_cells_in("sleep")\n'
             "    .start_chart()\n"
             '    .draw_violins(x="passed", y="sleep")\n'
             '    .label_x("Passed the test")\n'
             '    .label_y("Hours of sleep")\n'
             ")"),
            ("middle",
             "How does the rain in Sunnyvale change through the year? Keep only that city, draw its rain as an "
             "area, and write under the chart where the numbers come from.",
             'sdata.get_example("weather")',
             "Keep the rows of one city; an area is a line with the space under it coloured in.",
             "(\n"
             '    sdata.get_example("weather")\n'
             '    .keep_rows_where("city", is_equal_to="Sunnyvale")\n'
             "    .start_chart()\n"
             '    .draw_area(x="month", y="rain")\n'
             '    .write_title_on_top("Rain in Sunnyvale")\n'
             '    .write_caption_at_bottom("Made-up practice data from simplydata")\n'
             ")"),
            ("challenge",
             "In which subject do the marks lie highest? Draw a smooth curve of the marks for each subject, all on"
             " one chart, and add a dashed line at the pass mark, 50, with its name on it. Then get the chart to "
             "say in words what it shows.",
             'sdata.get_example("marks")',
             "A density curve is a smooth histogram; colour it by subject. Give the chart a name, so that you can "
             "ask it for its words and still show it.",
             "curves = (\n"
             '    sdata.get_example("marks")\n'
             "    .start_chart()\n"
             '    .draw_density(x="marks", colour="subject")\n'
             '    .draw_line_at_x(50, labelled="pass mark")\n'
             '    .write_title_on_top("Marks in each subject")\n'
             ")\n"
             "curves.say_what_it_shows()\n"
             "curves"),
            ("challenge",
             "Which city is the windiest, and where does its strongest wind come from? Find the average wind speed"
             " of each city, then draw the windiest city on a round chart: the wind's direction as the angle, its "
             "speed as the distance from the middle. Save the chart as a PNG file.",
             'sdata.get_example("weather")',
             "Sort the averages to find the city. Then keep its rows and draw a polar chart.",
             'weather = sdata.get_example("weather")\n'
             'averages = weather.find_average_of("wind_speed", for_each_group_in="city")\n'
             'averages.sort_by("wind_speed", biggest_first=True).show()\n'
             "(\n"
             "    weather\n"
             '    .keep_rows_where("city", is_equal_to="Rainbridge")\n'
             "    .start_chart()\n"
             '    .draw_polar(angle="wind_direction", distance="wind_speed")\n'
             '    .write_title_on_top("Wind in Rainbridge")\n'
             '    .save("wind.png")\n'
             ")"),
        ],
    ),
    (
        "chapter_06_averages_error_bars_and_fit_lines",
        "Statistics: averages, error bars and fit lines",
        5,
        [
            ("starter",
             "What is the median mark in each subject? Draw a bar for each subject, as high as its median.",
             'sdata.get_example("marks")',
             None,
             'sdata.get_example("marks").start_chart().draw_bars(x="subject", y="marks", show="median")'),
            ("starter",
             "Is there an interaction between class and breakfast: does the difference breakfast makes change from"
             " class to class? Draw the interaction lines for the marks.",
             'sdata.get_example("school")',
             None,
             'sdata.get_example("school").start_chart()'
             '.draw_interaction_lines(x="class", y="marks", colour="breakfast")'),
            ("starter",
             "Do the hours of sleep follow a normal (bell) curve? Draw the dots that lie on a straight line when "
             "they do.",
             'sdata.get_example("school")',
             None,
             'sdata.get_example("school").start_chart().draw_qq_dots("sleep")'),
            ("starter",
             "What share of the days had 80 customers or fewer? Draw, for each shop, the line that climbs from 0 "
             "to 1.",
             'sdata.get_example("shop")',
             None,
             'sdata.get_example("shop").start_chart().draw_cumulative_share(x="customers", colour="shop")'),
            ("middle",
             "How sure are we of the average mark in each subject? Draw the averages as bars, with the 95 % "
             "confidence interval as error bars, and write each average on its bar.",
             'sdata.get_example("marks")',
             "The bars can draw their own error bars; one more word writes the numbers.",
             "(\n"
             '    sdata.get_example("marks")\n'
             "    .start_chart()\n"
             '    .draw_bars(x="subject", y="marks", error="confidence interval")\n'
             "    .write_numbers_on_bars()\n"
             '    .write_title_on_top("Average mark, with 95 % confidence intervals")\n'
             ")"),
            ("middle",
             "Do more hours of study go with higher marks in the school? Draw a dot for each pupil, add the "
             "straight line that fits best with its confidence band, and write its equation on the chart.",
             'sdata.get_example("school")',
             "First the dots, then the line; the band and the equation are options of the line.",
             "(\n"
             '    sdata.get_example("school")\n'
             "    .start_chart()\n"
             '    .draw_dots(x="hours", y="marks", transparency=0.5)\n'
             "    .fit_line(with_confidence_band=True, show_equation=True)\n"
             '    .label_x("Hours of study")\n'
             ")"),
            ("middle",
             "The temperature in Frostby goes up and comes down again, so a straight line can't follow it. Fit a "
             "curve with one bend, and shade the months from June to August.",
             'sdata.get_example("weather")',
             "Use the number of the month for x, so that a curve can be fitted.",
             "(\n"
             '    sdata.get_example("weather")\n'
             '    .keep_rows_where("city", is_equal_to="Frostby")\n'
             "    .start_chart()\n"
             '    .draw_dots(x="month_number", y="temperature")\n'
             "    .fit_curve(of_degree=2, show_equation=True)\n"
             "    .shade_between_x(6, 8)\n"
             ")"),
            ("middle",
             "How do hours and marks go together, and how is each of them spread out? Draw the dots, let a smooth "
             "line follow them, and put a small histogram along the top and the right.",
             'sdata.get_example("school")',
             "A smooth line follows the dots freely; the small histograms are added last.",
             "(\n"
             '    sdata.get_example("school")\n'
             "    .start_chart()\n"
             '    .draw_dots(x="hours", y="marks")\n'
             "    .draw_smooth_line()\n"
             "    .draw_side_histograms()\n"
             ")"),
            ("challenge",
             "How does the average temperature of the three cities change through the year, and how far apart are "
             "the cities? Draw the average of each month as a line with dots, add the standard deviation as error "
             "bars, mark the freezing point, and give the chart a title and a small title that says what the error"
             " bars are. Then make a table of where each error bar begins and ends.",
             'sdata.get_example("weather")',
             "A line shows the average by itself when a month has several rows. A finished chart can give back the"
             " numbers it drew as a table, and the chain goes on from there.",
             "year = (\n"
             '    sdata.get_example("weather")\n'
             "    .start_chart()\n"
             '    .draw_lines(x="month", y="temperature", with_dots=True)\n'
             '    .draw_error_bars("standard deviation")\n'
             '    .draw_line_at_y(0, labelled="freezing point")\n'
             '    .write_title_on_top("Average temperature of three cities")\n'
             '    .write_small_title_under_title("Error bars: standard deviation between the cities")\n'
             ")\n"
             "(\n"
             "    year\n"
             "    .get_numbers_drawn()\n"
             '    .keep_rows_where("kind", is_equal_to="error bar")\n'
             '    .keep_columns("x", "low", "high")\n'
             "    .show()\n"
             ")\n"
             "year"),
            ("challenge",
             "Do the marks follow a normal curve? Find their average and their standard deviation, draw a "
             "histogram of the marks, and draw the normal curve with that average and that standard deviation over"
             " it.",
             'sdata.get_example("school")',
             "Find the two numbers first and give them names. Then make a normal distribution from them, and draw "
             "it as a curve over the histogram.",
             'school = sdata.get_example("school")\n'
             'average = school.find_average_of("marks")\n'
             'spread = school.find_standard_deviation_of("marks")\n'
             'bell = sdata.distribution("normal", average=average, standard_deviation=spread)\n'
             "(\n"
             "    school\n"
             "    .start_chart()\n"
             '    .draw_histogram(x="marks")\n'
             '    .draw_curve(bell, labelled="normal curve")\n'
             '    .write_title_on_top("Marks, and the normal curve that fits them")\n'
             ")"),
        ],
    ),
]

LEVEL_NAMES = {"starter": "Starter", "middle": "Middle", "challenge": "Challenge"}


def _book() -> str:
    lines = [
        "# simplydata Exercise Book",
        "",
        f"*{WELCOME}*",
        "",
        "Each exercise asks one plain question about a practice table that comes with simplydata. Start every "
        "exercise with `import simplydata as sdata`, and open the table named under **Data**.",
        "",
        "- **Starter**: one word, used the right way.",
        "- **Middle**: a short chain of words that answers a real question.",
        "- **Challenge**: a small analysis, from a question to an answer or a figure.",
        "",
        "Each chapter goes with the lesson of the same name in the simplydata manual. The answers are not in "
        "this book: they are in one Jupyter notebook per chapter, in the folder `answers/`, with the output each "
        "answer gives. There is often more than one good answer; if yours gives the same result, it is right.",
        "",
    ]
    for number, (name, title, lesson, exercises) in enumerate(CHAPTERS, start=1):
        lines += [f"## Chapter {number}. {title}", "",
                  f"With Lesson {lesson} of the manual. Answers: [answers/{name}.ipynb](answers/{name}.ipynb)", ""]
        for item, (level, question, data, hint, _answer) in enumerate(exercises, start=1):
            lines += [f"### {number}.{item} {LEVEL_NAMES[level]}", "", question, "", f"**Data:** `{data}`"
                      if data.startswith("sdata.") else f"**Data:** {data}", ""]
            if hint:
                lines += [f"**Hint:** {hint}", ""]
    return "\n".join(lines).rstrip() + "\n"


def _cell(kind: str, text: str, cell_id: str) -> dict:
    cell = {"cell_type": kind, "id": cell_id, "metadata": {}, "source": text.splitlines(keepends=True)}
    if kind == "code":
        cell.update(execution_count=None, outputs=[])
    return cell


def _notebook(number: int, title: str, lesson: int, exercises: list) -> dict:
    cells = [
        _cell("markdown", f"# Answers to Chapter {number}. {title}\n\n"
              f"Model answers for the simplydata Exercise Book, Chapter {number} (Lesson {lesson} of the manual). "
              "Run the first cell first; after that the answers can be run in any order. Each answer starts from a "
              "fresh practice table.", "title"),
        _cell("code", "import simplydata as sdata", "setup"),
    ]
    for item, (level, question, data, hint, answer) in enumerate(exercises, start=1):
        cells.append(_cell("markdown", f"### {number}.{item} {LEVEL_NAMES[level]}\n\n{question}", f"q{number}-{item}"))
        cells.append(_cell("code", answer, f"a{number}-{item}"))
    return {
        "cells": cells,
        "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                     "language_info": {"name": "python"}},
        "nbformat": 4,
        "nbformat_minor": 5,
    }


def main() -> None:
    ANSWERS.mkdir(parents=True, exist_ok=True)
    BOOK.write_text(_book(), encoding="utf-8")
    for number, (name, title, lesson, exercises) in enumerate(CHAPTERS, start=1):
        path = ANSWERS / f"{name}.ipynb"
        path.write_text(json.dumps(_notebook(number, title, lesson, exercises), indent=1, ensure_ascii=False) + "\n",
                        encoding="utf-8")
    print(f"Wrote {BOOK} and {len(CHAPTERS)} notebooks in {ANSWERS}")


if __name__ == "__main__":
    main()
