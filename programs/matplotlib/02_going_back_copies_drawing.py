"""Understanding 103 Packages, chapter 5: simplydata and matplotlib
Program 2 of 13: Going back, copies and drawing onto a chart

What matplotlib is for: matplotlib draws charts. It gives every chart its canvas, its axes, its titles and its
legend, and it draws the special charts: pie, polar, contour, 3D, arrows and shapes. You can save the chart as
a picture or a PDF.

What this program does: It takes steps back and puts them back, copies a chart, starts it again, draws a line
round the page and draws onto a matplotlib figure.

Read it from the first line to the last. Each step says in plain words what it does and which matplotlib job
it is. You do not need to know matplotlib to read it. Run it with: python
programs/matplotlib/02_going_back_copies_drawing.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table marks: the made-up marks of 18 students in 3 subjects, with the hours each
# studied and their height.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("marks")
table.show_first_rows(3)

# ---- Step 2: Take a step back
# This draws dots and writes a title. Then undo() takes back the last step, so the title goes again.
# simplydata's own job: taking back the last step.
chart = sdata.chart(table)
chart.draw_dots(x="hours", y="marks")
chart.write_title_on_top("Hours and marks")
chart.undo()
chart.save("undone.png")

# ---- Step 3: Put the step back
# redo() is the opposite of undo(), as in every editor: the title comes back.
# simplydata's own job: doing the step again.
chart.redo()
chart.save("redone.png")

# ---- Step 4: Make a copy of the chart
# make_copy() gives a second chart that is free of the first. Here the copy gets a new title, and the first
# chart keeps its own title.
# simplydata's own job: copying a chart with its steps.
copy = chart.make_copy()
copy.write_title_on_top("A copy with its own title")
copy.save("copy.png")
chart.save("first.png")

# ---- Step 5: Start the chart again
# start_again() takes every step off the chart, but keeps its table. Then the same chart can draw something
# else: here, bars of the average mark of each class.
# simplydata's own job: taking every step off a chart.
chart.start_again()
chart.draw_bars(x="class", y="marks")
chart.save("again.png")

# ---- Step 6: Draw a line round the page
# This draws a black line, 2 points thick, round the whole picture. It helps when the picture sits on a white
# page or slide.
# matplotlib job: drawing a border round a figure.
chart.draw_border_round_page(colour="black", thickness=2)
chart.save("border.png")

# ---- Step 7: Draw onto a matplotlib figure
# draw_onto() is the opposite of as_matplotlib(): it draws a chart inside a matplotlib figure that already
# exists. Here that figure comes from a chart of lines, figure.axes[0] is the place inside it where its chart
# sits, and a new chart of dots is drawn there, on top of the lines. It is only for people who mix simplydata
# with their own matplotlib code: the words of this book never need it.
# matplotlib job: drawing on an Axes object that already exists.
lines = sdata.chart(table)
lines.draw_lines(x="hours", y="marks")
figure = lines.as_matplotlib()
dots = sdata.chart(table)
dots.draw_dots(x="hours", y="marks")
dots.draw_onto(figure.axes[0])


# ---- What you learned
# You can undo and redo a step, copy a chart, start it again, draw a border round the page, and draw a chart
# onto a matplotlib figure that already exists.
