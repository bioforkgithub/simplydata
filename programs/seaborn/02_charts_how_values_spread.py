"""Understanding 103 Packages, chapter 4: simplydata and seaborn
Program 2 of 5: Charts of how values spread: histograms, boxes, violins and heatmaps

What seaborn is for: seaborn draws the everyday charts of statistics: bars, lines, dots, histograms, boxes,
violins and heatmaps. It reads the table for you, makes the groups, and chooses good colours.

What this program does: It draws how the values spread: a histogram, boxes, violins, a heatmap and dashes.

Read it from the first line to the last. Each step says in plain words what it does and which seaborn job it
is. You do not need to know seaborn to read it. Run it with: python
programs/seaborn/02_charts_how_values_spread.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table weather: the temperature, the rain and the wind in three made-up cities in
# each month.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("weather")
table.show_first_rows(3)

# ---- Step 2: Draw a histogram
# A histogram cuts the values into ranges and counts how many fall in each. with_bins= says how many ranges.
# seaborn job: counting values in ranges and drawing them as bars (a histogram).
chart = sdata.chart(table)
chart.draw_histogram(x="temperature", with_bins=8)
chart.save("histogram.png")

# ---- Step 3: Draw boxes
# Each box holds the middle half of the temperatures of a city, and the line in it is the median. The whiskers
# reach the furthest value that is not more than 1.5 box lengths from the box. A value further away stands
# alone as a small circle; here there is none.
# seaborn job: drawing the median and quartiles of each group (a box plot).
chart = sdata.chart(table)
chart.draw_boxes(x="city", y="temperature")
chart.save("boxes.png")

# ---- Step 4: Draw violins
# A violin is wide where many values are and thin where few are. Here it shows the rain of each city.
# seaborn job: drawing the shape of the values of each group (a violin plot).
chart = sdata.chart(table)
chart.draw_violins(x="city", y="rain")
chart.save("violins.png")

# ---- Step 5: Draw a heatmap
# A heatmap is a grid of coloured squares, one colour for each number. Here each square is the rain of a city
# in a month, with the number written in it.
# seaborn job: drawing a grid of numbers as colours (a heatmap).
chart = sdata.chart(table)
chart.draw_heatmap(x="month", y="city", value="rain", with_numbers=True)
chart.save("heatmap.png")

# ---- Step 6: Draw a dash for each value
# Each value is a short flat line across its city. Values that are the same lie on top of each other, so the
# spread of each city shows at a glance.
# seaborn job: drawing a short line for each value of each group.
chart = sdata.chart(table)
chart.draw_dashes(x="city", y="temperature")
chart.save("dashes.png")


# ---- What you learned
# You can draw a histogram, boxes, violins, a heatmap with numbers in it, and a dash for each value.
