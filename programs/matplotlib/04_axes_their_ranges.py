"""Understanding 103 Packages, chapter 5: simplydata and matplotlib
Program 4 of 13: Axes and their ranges

What matplotlib is for: matplotlib draws charts. It gives every chart its canvas, its axes, its titles and its
legend, and it draws the special charts: pie, polar, contour, 3D, arrows and shapes. You can save the chart as
a picture or a PDF.

What this program does: It chooses where each axis starts and ends, turns axes around, uses log scales and
other scales, and adds a second y-axis and a second x-axis.

Read it from the first line to the last. Each step says in plain words what it does and which matplotlib job
it is. You do not need to know matplotlib to read it. Run it with: python
programs/matplotlib/04_axes_their_ranges.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table weather: the temperature, the rain and the wind in three made-up cities in
# each month.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("weather")
table.show_first_rows(3)

# ---- Step 2: Choose where the x-axis starts and ends
# This draws the temperature of each city through the year. set_range_x(1, 6) shows only the months 1 to 6.
# matplotlib job: setting the limits of the x-axis.
chart = sdata.chart(table)
chart.draw_lines(x="month_number", y="temperature", colour="city")
chart.set_range_x(1, 6)
chart.save("first_half.png")

# ---- Step 3: Choose where the y-axis starts and ends
# This shows the whole year again and lets the y-axis go from -20 to 30 degrees.
# matplotlib job: setting the limits of the y-axis.
chart.set_range_x(1, 12)
chart.set_range_y(-20, 30)
chart.save("range_y.png")

# ---- Step 4: Take away the space round the lines
# Normally a little empty space is left between the data and the edge of the chart. set_space_around_data(0)
# lets the lines touch the left and right edges.
# matplotlib job: setting the margins round the data.
chart.set_space_around_data(0)
chart.save("no_space.png")

# ---- Step 5: Turn the x-axis around
# flip_x() makes the months go from right to left. Then undo() turns the axis back.
# matplotlib job: turning the x-axis around.
chart.flip_x()
chart.save("flipped_x.png")
chart.undo()

# ---- Step 6: Turn the y-axis upside down
# flip_y() puts the high numbers at the bottom. It suits depth, which grows as you go down. Then undo() turns
# it back.
# matplotlib job: turning the y-axis upside down.
chart.flip_y()
chart.save("flipped_y.png")
chart.undo()

# ---- Step 7: Use a log scale on the y-axis
# This draws the rain of each month against the wind speed. On a log scale 10, 100 and 1000 are the same
# distance apart, so small and big amounts of rain both show well.
# matplotlib job: using a logarithmic y-axis.
rain = sdata.chart(table)
rain.draw_dots(x="wind_speed", y="rain", colour="city")
rain.use_log_scale_y()
rain.save("log_y.png")

# ---- Step 8: Use a log scale on the x-axis
# The same for the x-axis: now the wind speeds are on a log scale too.
# matplotlib job: using a logarithmic x-axis.
rain.use_log_scale_x()
rain.save("log_x.png")

# ---- Step 9: Use another scale on the x-axis
# use_scale_x() chooses other scales. "square root" spreads out the small numbers less than a log scale does.
# It takes the place of the log scale.
# matplotlib job: choosing the scale of the x-axis.
rain.use_scale_x("square root")
rain.save("root_x.png")

# ---- Step 10: Go back to an even scale
# "even" is the ordinary scale, where equal steps of rain are equal distances. It takes away the log scale of
# the y-axis.
# matplotlib job: choosing the scale of the y-axis.
rain.use_scale_y("even")
rain.save("even_y.png")

# ---- Step 11: Add a second y-axis on the right
# The left axis is in degrees Celsius. formula= writes the same heights in degrees Fahrenheit on a second axis
# at the right, so readers of both kinds can read the chart.
# matplotlib job: adding a second y-axis (a twin axis).
both = sdata.chart(table)
both.draw_lines(x="month_number", y="temperature", colour="city")
both.add_second_y(formula="y * 9 / 5 + 32", labelled="Temperature in Fahrenheit")
both.save("second_y.png")

# ---- Step 12: Add a second x-axis at the top
# This time the temperature is along the bottom. add_second_x() writes the same places in Fahrenheit along the
# top.
# matplotlib job: adding a second x-axis.
warm = sdata.chart(table)
warm.draw_dots(x="temperature", y="rain")
warm.add_second_x(formula="x * 9 / 5 + 32", labelled="Temperature in Fahrenheit")
warm.save("second_x.png")

# ---- Step 13: Let the axes cross at zero
# In school maths the axes cross at 0, in the middle. This chart has no table: it draws a curve from a
# formula, puts the axes through 0 with arrows, and writes x and y at their ends.
# matplotlib job: moving the axis lines to cross at 0.
chart = sdata.chart()
chart.draw_curve("x ** 3 - 3 * x", between=[-3, 3])
chart.put_axes_through_zero(with_arrows=True)
chart.label_x("x", where="right")
chart.label_y("y", where="top")
chart.save("through_zero.png")


# ---- What you learned
# You can choose the range of each axis and the space round the data, turn an axis around, use a log scale or
# another scale, and add a second axis in other units.
