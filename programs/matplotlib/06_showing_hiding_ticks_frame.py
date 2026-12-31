"""Understanding 103 Packages, chapter 5: simplydata and matplotlib
Program 6 of 13: Showing and hiding ticks and the frame

What matplotlib is for: matplotlib draws charts. It gives every chart its canvas, its axes, its titles and its
legend, and it draws the special charts: pie, polar, contour, 3D, arrows and shapes. You can save the chart as
a picture or a PDF.

What this program does: It hides and shows the ticks, the small ticks and the frame of a chart. Each word has
its opposite.

Read it from the first line to the last. Each step says in plain words what it does and which matplotlib job
it is. You do not need to know matplotlib to read it. Run it with: python
programs/matplotlib/06_showing_hiding_ticks_frame.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table marks: the made-up marks of 18 students in 3 subjects, with the hours each
# studied and their height.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("marks")
table.show_first_rows(3)

# ---- Step 2: Hide the ticks of the x-axis
# This draws a dot for each mark, and hide_ticks_x() takes away the marks and the numbers under the x-axis.
# matplotlib job: hiding the ticks of the x-axis.
chart = sdata.chart(table)
chart.draw_dots(x="hours", y="marks")
chart.hide_ticks_x()
chart.save("no_ticks_x.png")

# ---- Step 3: Show them again
# show_ticks_x() is the opposite: the ticks and their numbers come back.
# matplotlib job: showing the ticks of the x-axis.
chart.show_ticks_x()
chart.save("ticks_x_again.png")

# ---- Step 4: Hide the ticks of the y-axis
# The same for the y-axis.
# matplotlib job: hiding the ticks of the y-axis.
chart.hide_ticks_y()
chart.save("no_ticks_y.png")

# ---- Step 5: Show them again
# And back again.
# matplotlib job: showing the ticks of the y-axis.
chart.show_ticks_y()
chart.save("ticks_y_again.png")

# ---- Step 6: Add small ticks on the x-axis
# Small ticks without numbers sit between the numbered ticks. They help to read a value between two numbers.
# matplotlib job: showing the minor ticks of the x-axis.
chart.show_small_ticks_x()
chart.save("small_ticks_x.png")

# ---- Step 7: Add small ticks on the y-axis
# The same for the y-axis.
# matplotlib job: showing the minor ticks of the y-axis.
chart.show_small_ticks_y()
chart.save("small_ticks_y.png")

# ---- Step 8: Take the small ticks off the x-axis
# hide_small_ticks_x() takes them away again.
# matplotlib job: hiding the minor ticks of the x-axis.
chart.hide_small_ticks_x()
chart.save("no_small_x.png")

# ---- Step 9: Take the small ticks off the y-axis
# And the same for the y-axis.
# matplotlib job: hiding the minor ticks of the y-axis.
chart.hide_small_ticks_y()
chart.save("no_small_y.png")

# ---- Step 10: Hide the frame
# hide_frame() leaves only the dots: no axes, no ticks, no numbers. It suits a small picture or an icon.
# matplotlib job: hiding the axes and their frame.
chart.hide_frame()
chart.save("no_frame.png")

# ---- Step 11: Show the frame again
# show_frame() brings the usual chart back (the first picture). With the names of sides, such as "top" and
# "right", it also draws those lines, which a simplydata chart normally leaves out.
# matplotlib job: showing the axes and their frame.
chart.show_frame()
chart.save("frame_again.png")
chart.show_frame("top", "right")
chart.save("full_frame.png")


# ---- What you learned
# You can hide and show the ticks of each axis, add and remove small ticks, and hide and show the frame. Each
# show_ word has a hide_ word, so you can always go back.
