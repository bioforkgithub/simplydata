"""Understanding 103 Packages, chapter 5: simplydata and matplotlib
Program 1 of 13: Starting, showing, saving and reading back a chart

What matplotlib is for: matplotlib draws charts. It gives every chart its canvas, its axes, its titles and its
legend, and it draws the special charts: pie, polar, contour, 3D, arrows and shapes. You can save the chart as
a picture or a PDF.

What this program does: It draws a first chart, shows it, saves it, gives it a size and a look, and then reads
back what was drawn: the numbers, the text, the axes and the look.

Read it from the first line to the last. Each step says in plain words what it does and which matplotlib job
it is. You do not need to know matplotlib to read it. Run it with: python
programs/matplotlib/01_starting_showing_saving_reading.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table marks: the made-up marks of 18 students in 3 subjects, with the hours each
# studied and their height.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("marks")
table.show_first_rows(3)

# ---- Step 2: Draw a chart and show it
# A chart starts from a table: this draws a dot for each row, with the hours of study along the bottom and the
# mark up the side. show() opens the chart in a window. In Jupyter the chart shows by itself, and when the
# book is built there is no window, so nothing opens here.
# matplotlib job: showing a figure in a window.
chart = sdata.chart(table)
chart.draw_dots(x="hours", y="marks")
chart.show()

# ---- Step 3: Save the chart as a picture
# save() writes the chart to a file. The end of the file name chooses the kind of file: .png for a picture,
# .pdf or .svg for a drawing that stays sharp at any size.
# matplotlib job: saving a figure to a file.
chart.save("dots.png")

# ---- Step 4: Choose the size
# set_size() makes the chart 12 cm wide and 8 cm high. The saved file has this size, which helps when a
# journal asks for a fixed width.
# matplotlib job: setting the size of a figure.
chart.set_size(width=12, height=8, unit="cm")
chart.save("small.png")

# ---- Step 5: Give this chart another look
# A style changes many things at once: colours, lines and letters. "school" is one of the looks that come with
# simplydata. It changes only this chart.
# matplotlib job: choosing a style for one figure.
chart.use_style("school")
chart.save("school.png")

# ---- Step 6: Give every chart the same look
# sdata.use_style() changes the look of every chart made after it in the script. Here a bar chart gets the
# "presentation" look, with big letters for a screen. The last line goes back to the normal look, "paper", for
# the rest of the program.
# matplotlib job: choosing a style for every figure.
sdata.use_style("presentation")
bars = sdata.chart(table)
bars.draw_bars(x="subject", y="marks")
bars.save("presentation.png")
sdata.use_style("paper")

# ---- Step 7: Ask for the size
# get_size() gives back the width and the height of the saved chart, here in centimetres. It is the size that
# set_size() asked for, up to one dot smaller, because a saved picture is made of whole dots.
# matplotlib job: reading the size of a figure.
chart.get_size(unit="cm")

# ---- Step 8: Read back the numbers drawn
# get_numbers_drawn() gives a table with one row for each point on the chart. So you can check that the chart
# shows what you think it shows. The table is long, so this shows its first 5 rows.
# matplotlib job: reading back the data a figure drew.
drawn = chart.get_numbers_drawn()
drawn.show_first_rows(5)

# ---- Step 9: Read back the text drawn
# get_text_drawn() gives a table of every piece of text on the chart: the names of the axes, the numbers along
# them, and the title when there is one.
# matplotlib job: reading back the text of a figure.
chart.get_text_drawn()

# ---- Step 10: Read back the scales
# get_scales_drawn() gives one row for each axis: its name, where it starts and ends, and what kind of scale
# it is.
# matplotlib job: reading back the axes of a figure.
chart.get_scales_drawn()

# ---- Step 11: Read back the look
# get_look_drawn() gives a table of the look of the chart: its colours, its frame, its shape and the look of
# each layer. This shows the first 5 rows.
# matplotlib job: reading back the colours and the shape of a figure.
look = chart.get_look_drawn()
look.show_first_rows(5)

# ---- Step 12: Say in words what the chart shows
# say_what_it_shows() writes a few sentences about the chart: what is drawn, and the name and the range of
# each axis. You can use them as a caption, or for a reader who cannot see the picture.
# simplydata's own job: describing a chart in words.
chart.say_what_it_shows()

# ---- Step 13: Hand the chart to matplotlib
# Every simplydata chart is a matplotlib figure underneath. as_matplotlib() gives that figure back, for the
# rare job no simplydata word does. You do not need it for anything in this book, so nothing more happens with
# it here.
# matplotlib job: giving back the Figure object itself.
figure = chart.as_matplotlib()


# ---- What you learned
# You can show and save a chart, choose its size and its look, read back the numbers, the text, the axes and
# the look it drew, say in words what it shows, and hand it to matplotlib.
