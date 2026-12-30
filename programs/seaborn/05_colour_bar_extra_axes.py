"""Understanding 103 Packages, chapter 4: simplydata and seaborn
Program 5 of 5: The colour bar, extra axes and a chart inside a chart

What seaborn is for: seaborn draws the everyday charts of statistics: bars, lines, dots, histograms, boxes,
violins and heatmaps. It reads the table for you, makes the groups, and chooses good colours.

What this program does: It moves, hides and marks the colour bar, writes the numbers of an axis your way, adds
y-axes, names lines at their ends, moves or breaks the axes, and puts a small chart inside a big one.

Read it from the first line to the last. Each step says in plain words what it does and which seaborn job it
is. You do not need to know seaborn to read it. Run it with: python
programs/seaborn/05_colour_bar_extra_axes.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table weather: the temperature, the rain and the wind in three made-up cities in
# each month.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("weather")
table.show_first_rows(3)

# ---- Step 2: Put the colour bar under the chart
# A heatmap has a colour bar that says which number each colour stands for. This puts it under the chart.
# seaborn job: placing the colour bar below the chart.
chart = sdata.chart(table)
chart.draw_heatmap(x="month", y="city", value="rain")
chart.put_colour_bar_at_bottom()
chart.save("bar_bottom.png")

# ---- Step 3: Put the colour bar above the chart
# The same chart, with the colour bar above it.
# seaborn job: placing the colour bar above the chart.
chart.put_colour_bar_at_top()
chart.save("bar_top.png")

# ---- Step 4: Put the colour bar on the left
# And now on the left of the chart.
# seaborn job: placing the colour bar on the left.
chart.put_colour_bar_at_left()
chart.save("bar_left.png")

# ---- Step 5: Hide the colour bar
# This takes the colour bar away. The colours stay, so say in words what they mean.
# seaborn job: leaving out the colour bar.
chart.hide_colour_bar()
chart.save("no_bar.png")

# ---- Step 6: Show the colour bar again
# show_colour_bar() brings the colour bar back after hide_colour_bar().
# seaborn job: showing the colour bar.
chart.show_colour_bar()
chart.save("bar_again.png")

# ---- Step 7: Choose the marks on the colour bar
# This puts marks on the colour bar at 0, 50, 100 and 150 mm of rain.
# matplotlib job: setting the ticks of the colour bar.
chart.put_ticks_colour_bar(0, 50, 100, 150)
chart.save("bar_ticks.png")

# ---- Step 8: Write the numbers of the y-axis your way
# This draws the total rain of each city as bars, and writes " mm" after every number beside the y-axis.
# matplotlib job: formatting the tick labels of the y-axis.
chart = sdata.chart(table)
chart.draw_bars(x="city", y="rain", show="total")
chart.write_ticks_y_as("plain", ending_with=" mm")
chart.save("mm.png")

# ---- Step 9: Add a second and a third y-axis
# Temperature, rain and wind have different units, so each gets its own y-axis. Each line is the average of
# the three cities. The axes on the right have the colours of their lines, so hide_legend() leaves the legend
# out.
# matplotlib job: drawing more columns against extra y-axes (twin axes).
chart = sdata.chart(table)
chart.draw_lines(x="month_number", y="temperature")
chart.add_second_y("rain")
chart.add_third_y("wind_speed", labelled="Wind (km/h)")
chart.hide_legend()
chart.save("three_axes.png")

# ---- Step 10: Name each line at its end
# Instead of a legend, this writes the name of each city at the right end of its line, in the line's colour.
# matplotlib job: labelling each line at its end instead of a legend.
chart = sdata.chart(table)
chart.draw_lines(x="month", y="temperature", colour="city")
chart.write_names_at_end_of_lines()
chart.save("line_names.png")

# ---- Step 11: Let the axes cross at zero
# In school maths the axes cross at 0, in the middle. This chart has no table: it draws a curve from a
# formula, puts the axes through 0 with arrows, and writes x and y at their ends.
# matplotlib job: moving the axis lines to cross at 0.
chart = sdata.chart()
chart.draw_curve("x ** 3 - 3 * x", between=[-3, 3])
chart.put_axes_through_zero(with_arrows=True)
chart.label_x("x", where="right")
chart.label_y("y", where="top")
chart.save("through_zero.png")

# ---- Step 12: Leave out a part of the y-axis
# When one bar is far above the others, the small bars are hard to read. This leaves out the part of the
# y-axis between two values, and marks the break.
# matplotlib job: breaking the y-axis into two panels.
chart = sdata.chart(table)
chart.draw_bars(x="city", y="rain", show="total")
chart.break_between_y(550, 1250)
chart.save("broken_axis.png")

# ---- Step 13: Put a small chart inside a big one
# This makes a small chart of the total rain of each city, and puts it in the top right corner of the
# temperature chart. set_range_y() and put_legend_at_bottom() first make room there.
# matplotlib job: drawing a small chart inside another (an inset).
detail = sdata.chart(table)
detail.draw_bars(x="city", y="rain", show="total")
chart = sdata.chart(table)
chart.draw_lines(x="month", y="temperature", colour="city")
chart.set_range_y(-15, 75)
chart.put_legend_at_bottom()
chart.put_chart_inside(detail, where="top right")
chart.save("inside.png")


# ---- What you learned
# You can put the colour bar under, above or left of a chart, hide it and show it again, choose its marks,
# write the numbers of the y-axis your way, add a second and a third y-axis, name lines at their ends, let the
# axes cross at 0, break the y-axis, and put a small chart inside a big one.
