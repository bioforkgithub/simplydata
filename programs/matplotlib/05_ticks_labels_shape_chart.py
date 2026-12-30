"""Understanding 103 Packages, chapter 5: simplydata and matplotlib
Program 5 of 13: Ticks, labels and the shape of the chart

What matplotlib is for: matplotlib draws charts. It gives every chart its canvas, its axes, its titles and its
legend, and it draws the special charts: pie, polar, contour, 3D, arrows and shapes. You can save the chart as
a picture or a PDF.

What this program does: It chooses where the ticks go and how their numbers are written, turns the names along
the axes, colours the frame, and changes the shape of the chart.

Read it from the first line to the last. Each step says in plain words what it does and which matplotlib job
it is. You do not need to know matplotlib to read it. Run it with: python
programs/matplotlib/05_ticks_labels_shape_chart.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table marks: the made-up marks of 18 students in 3 subjects, with the hours each
# studied and their height.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("marks")
table.show_first_rows(3)

# ---- Step 2: Choose the ticks of the y-axis
# Ticks are the small marks with numbers along an axis. put_ticks_y() puts them exactly at 30, 50, 70 and 90.
# matplotlib job: setting the tick positions of the y-axis.
chart = sdata.chart(table)
chart.draw_dots(x="hours", y="marks")
chart.put_ticks_y(30, 50, 70, 90)
chart.save("ticks_y.png")

# ---- Step 3: Put a tick every 2 hours
# every=2 puts a tick on the x-axis every 2 hours.
# matplotlib job: setting the tick positions of the x-axis.
chart.put_ticks_x(every=2)
chart.save("ticks_x.png")

# ---- Step 4: Write the tick numbers your way
# write_ticks_x_as() changes how the numbers under the axis are written. Here each gets 1 decimal and the
# letter h for hours.
# matplotlib job: formatting the tick labels.
chart.write_ticks_x_as(with_decimals=1, ending_with=" h")
chart.save("hours.png")

# ---- Step 5: Make the chart square
# make_square() gives the chart a square plot area, whatever the numbers on the axes.
# matplotlib job: making the plot area square.
chart.make_square()
chart.save("square.png")

# ---- Step 6: Keep one unit the same length on both axes
# use_true_shape() makes 1 unit along x as long as 1 unit along y. It matters for maps and shapes. Here the
# heights go from about 140 to 160 and the marks from about 30 to 100, so the chart becomes tall and thin.
# matplotlib job: using an equal aspect ratio.
shape = sdata.chart(table)
shape.draw_dots(x="height", y="marks")
shape.use_true_shape()
shape.save("true_shape.png")

# ---- Step 7: Turn the names under the x-axis
# This draws a bar for each student. Eighteen names do not fit side by side, so rotate_labels_x(90) stands
# them up.
# matplotlib job: rotating the tick labels of the x-axis.
names = sdata.chart(table)
names.draw_bars(x="name", y="marks")
names.rotate_labels_x(90)
names.save("names_up.png")

# ---- Step 8: Turn the numbers beside the y-axis
# rotate_labels_y(30) turns the numbers beside the y-axis by 30 degrees.
# matplotlib job: rotating the tick labels of the y-axis.
names.rotate_labels_y(30)
names.save("turned_y.png")

# ---- Step 9: Colour the frame
# use_frame_colour() gives one colour to the lines round the chart, the ticks, the numbers and the names of
# the axes. Here they become navy blue.
# matplotlib job: setting the colour of the axes and their labels.
names.use_frame_colour("navy")
names.save("navy_frame.png")


# ---- What you learned
# You can place the ticks, write their numbers your way, turn the names along the axes, colour the frame, make
# a chart square, and keep one unit the same length on both axes.
