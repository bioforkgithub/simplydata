"""Understanding 103 Packages, chapter 4: simplydata and seaborn
Program 1 of 5: Your first charts: bars, lines and dots

What seaborn is for: seaborn draws the everyday charts of statistics: bars, lines, dots, histograms, boxes,
violins and heatmaps. It reads the table for you, makes the groups, and chooses good colours.

What this program does: It makes the first charts: it starts a chart from a table or from a list of numbers,
and draws bars, lines and dots.

Read it from the first line to the last. Each step says in plain words what it does and which seaborn job it
is. You do not need to know seaborn to read it. Run it with: python
programs/seaborn/01_first_charts_bars_lines.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table marks: the made-up marks of 18 students in three subjects.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("marks")
table.show_first_rows(3)

# ---- Step 2: Start a chart
# A chart starts with sdata.chart() and a table. Then a draw word draws on it, and save() keeps the picture in
# a file. Here each dot is one student's hours of study and mark.
# seaborn job: starting a chart from a table.
chart = sdata.chart(table)
chart.draw_dots(x="hours", y="marks")
chart.save("first_chart.png")

# ---- Step 3: Start a chart from the table itself
# table.start_chart() does the same as sdata.chart(table). It fits in a chain, after other table words.
# seaborn job: starting a chart from a table.
chart = table.start_chart()
chart.draw_boxes(x="class", y="marks")
chart.save("from_table.png")

# ---- Step 4: Start a chart from a list of numbers
# A list of numbers can start a chart too. This takes the marks as a list and draws a histogram of them, with
# no column names needed.
# seaborn job: starting a chart from a list of numbers.
marks = table.get_column("marks")
chart = marks.start_chart()
chart.draw_histogram()
chart.save("from_numbers.png")

# ---- Step 5: Draw bars
# Each bar is the average mark of a subject, and colour= gives each class its own colour, side by side.
# simplydata says that the bars are averages.
# seaborn job: drawing bars of a summary of each group (a bar plot).
chart = sdata.chart(table)
chart.draw_bars(x="subject", y="marks", colour="class")
chart.save("bars.png")

# ---- Step 6: Draw lines
# Lines suit values that follow each other, such as months. So this step reads a second practice table,
# weather (made-up cities), and draws one line of temperatures for each city.
# seaborn job: drawing lines through the values in order (a line plot).
weather = sdata.get_example("weather")
chart = sdata.chart(weather)
chart.draw_lines(x="month", y="temperature", colour="city")
chart.save("lines.png")

# ---- Step 7: Draw dots in groups
# This draws a dot for each row again, now with each class in its own colour.
# seaborn job: drawing dots for two columns, coloured by group (a scatter plot).
chart = sdata.chart(table)
chart.draw_dots(x="hours", y="marks", colour="class")
chart.save("dots.png")


# ---- What you learned
# You can start a chart from a table, from the table itself or from a list of numbers, draw bars, lines and
# dots, give each group its own colour, and save the picture.
