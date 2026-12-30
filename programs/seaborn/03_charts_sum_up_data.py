"""Understanding 103 Packages, chapter 4: simplydata and seaborn
Program 3 of 5: Charts that sum up the data

What seaborn is for: seaborn draws the everyday charts of statistics: bars, lines, dots, histograms, boxes,
violins and heatmaps. It reads the table for you, makes the groups, and chooses good colours.

What this program does: It draws charts that sum up the data: bars of other summaries and with error bars,
counts, smooth curves, shares, every value, group averages, what a line leaves over, and every pair of
columns.

Read it from the first line to the last. Each step says in plain words what it does and which seaborn job it
is. You do not need to know seaborn to read it. Run it with: python programs/seaborn/03_charts_sum_up_data.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table marks: the made-up marks of 18 students in three subjects.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("marks")
table.show_first_rows(3)

# ---- Step 2: Choose what a bar stands for
# Normally a bar is the average of its rows. show= chooses another summary: here the median mark of each
# class.
# seaborn job: summing up each group before the bars are drawn.
chart = sdata.chart(table)
chart.draw_bars(x="class", y="marks", show="median")
chart.save("medians.png")

# ---- Step 3: Add error bars
# error= adds a line to each bar that shows how spread out its values are. Here it is one standard deviation
# above and below the average.
# seaborn job: drawing error bars on the bars.
chart = sdata.chart(table)
chart.draw_bars(x="class", y="marks", error="standard deviation")
chart.save("error_bars.png")

# ---- Step 4: Count the rows of each group
# This counts how many rows have a mark of 50 or more in each class. Each bar is a count, so no y= is needed.
# seaborn job: counting the rows of each group and drawing the counts (a count plot).
passed = table.make_copy()
passed.keep_rows_where("marks", is_at_least=50)
chart = sdata.chart(passed)
chart.draw_count_bars(x="class", colour="subject")
chart.save("counts.png")

# ---- Step 5: Draw a smooth curve of the values
# A density curve is high where many values are, like a smooth histogram. Here there is one curve for each
# class.
# seaborn job: drawing a smooth curve of how values spread (a kernel density estimate).
chart = sdata.chart(table)
chart.draw_density(x="marks", colour="class")
chart.save("density.png")

# ---- Step 6: Draw the share of values up to each point
# Each line climbs from 0 to 1. At a mark of 60, its height is the share of the class that got 60 or less.
# seaborn job: drawing the share of values at or below each value (an empirical cumulative distribution).
chart = sdata.chart(table)
chart.draw_cumulative_share(x="marks", colour="class")
chart.save("cumulative.png")

# ---- Step 7: Show every value on top of the boxes
# This draws boxes, and then every mark as a dot on top, spread out so no dot hides another. An empty circle
# is the box's own mark for a value far from its box.
# seaborn job: drawing every value of each group spread out sideways (a swarm plot).
chart = sdata.chart(table)
chart.draw_boxes(x="class", y="marks")
chart.draw_all_dots(x="class", y="marks")
chart.save("all_dots.png")

# ---- Step 8: Mark each value along the axis
# Under a density curve, a short line at each mark shows where the real values are.
# seaborn job: drawing a short line at each value along an axis (a rug plot).
chart = sdata.chart(table)
chart.draw_density(x="marks")
chart.draw_rug_lines(x="marks")
chart.save("rug.png")

# ---- Step 9: Draw the averages of two groupings together
# Each dot is the average mark of one class in one subject, and each line joins the classes of one subject.
# Lines that cross or spread apart can be a sign that the classes differ in another way in each subject. But
# averages of 6 marks also cross by chance, so a test must check it, with the word in the printed line.
# seaborn job: drawing group averages with their intervals, joined by lines (a point plot).
chart = sdata.chart(table)
chart.draw_interaction_lines(x="class", y="marks", colour="subject")
chart.save("interaction.png")

# ---- Step 10: Draw what a straight line leaves over
# This fits a straight line of marks on hours, and draws for each row how far its mark is from the line. If
# the dots show a pattern, a straight line does not fit well.
# seaborn job: drawing the residuals of a straight line (a residual plot).
chart = sdata.chart(table)
chart.draw_residual_dots(x="hours", y="marks")
chart.save("residuals.png")

# ---- Step 11: Draw every pair of number columns
# This draws every number column against every other, with each class in its own colour. On the diagonal is
# the shape of each column on its own.
# seaborn job: drawing every pair of columns in one grid of charts (a pair plot).
pairs = sdata.draw_all_pairs(table, colour="class")
pairs.save("pairs.png")


# ---- What you learned
# You can choose what a bar stands for, add error bars, count rows, draw density curves, cumulative shares,
# every value, rug lines, group averages, residuals, and every pair of number columns at once.
