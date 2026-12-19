"""Understanding 102 Packages, chapter 5: simplydata and matplotlib
Program 7 of 13: Grid lines, legend and background

What matplotlib is for: matplotlib draws charts. It gives every chart its canvas, its axes, its titles and its
legend, and it draws the special charts: pie, polar, contour, 3D, arrows and shapes. You can save the chart as
a picture or a PDF.

What this program does: It draws and hides grid lines, names the legend and moves it round the chart, hides
it, and colours the background.

Read it from the first line to the last. Each step says in plain words what it does and which matplotlib job
it is. You do not need to know matplotlib to read it. Run it with: python
programs/matplotlib/07_grid_lines_legend_background.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table weather: the temperature, the rain and the wind in three made-up cities in
# each month.
# matplotlib job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("weather")
table.show_first_rows(3)

# ---- Step 2: Draw grid lines
# This draws the temperature of each city through the year. show_grid() adds lines across the chart, which
# help to read a value.
# matplotlib job: showing grid lines.
chart = sdata.chart(table)
chart.draw_lines(x="month_number", y="temperature", colour="city")
chart.show_grid()
chart.save("grid.png")

# ---- Step 3: Take the grid lines away
# hide_grid() takes them away again.
# matplotlib job: hiding grid lines.
chart.hide_grid()
chart.save("no_grid.png")

# ---- Step 4: Name the legend
# The legend says which colour is which city. Normally its name is the column name, city. label_legend() gives
# it a name of your own.
# matplotlib job: setting the title of the legend.
chart.label_legend("Made-up city")
chart.save("legend_name.png")

# ---- Step 5: Put the legend above the chart
# put_legend_at_top() puts the legend in one row above the chart, so the chart can be wider.
# matplotlib job: placing the legend above the plot.
chart.put_legend_at_top()
chart.save("legend_top.png")

# ---- Step 6: Put the legend below the chart
# put_legend_at_bottom() puts it under the name of the x-axis.
# matplotlib job: placing the legend below the plot.
chart.put_legend_at_bottom()
chart.save("legend_bottom.png")

# ---- Step 7: Put the legend on the left
# put_legend_on_left() puts it to the left of the chart.
# matplotlib job: placing the legend left of the plot.
chart.put_legend_on_left()
chart.save("legend_left.png")

# ---- Step 8: Put the legend on the right
# put_legend_on_right() puts it to the right, outside the chart, so it never covers a line.
# matplotlib job: placing the legend right of the plot.
chart.put_legend_on_right()
chart.save("legend_right.png")

# ---- Step 9: Hide the legend
# hide_legend() takes the legend away, for example when the title already names the groups.
# matplotlib job: removing the legend.
chart.hide_legend()
chart.save("no_legend.png")

# ---- Step 10: Colour the background
# use_background_colour() colours the area behind the lines. The page around the chart stays white.
# matplotlib job: setting the background colour of the plot.
chart.use_background_colour("ivory")
chart.save("ivory.png")


# ---- What you learned
# You can show and hide grid lines, name the legend, put it above, below, left or right of the chart, hide it,
# and colour the background.
