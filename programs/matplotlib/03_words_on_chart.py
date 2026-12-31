"""Understanding 103 Packages, chapter 5: simplydata and matplotlib
Program 3 of 13: Words on a chart

What matplotlib is for: matplotlib draws charts. It gives every chart its canvas, its axes, its titles and its
legend, and it draws the special charts: pie, polar, contour, 3D, arrows and shapes. You can save the chart as
a picture or a PDF.

What this program does: It writes the words of a chart: the title, a small title, a caption, the names of the
axes, a note, names beside dots, numbers on bars and a letter in the corner, and it changes the size and the
font of the text.

Read it from the first line to the last. Each step says in plain words what it does and which matplotlib job
it is. You do not need to know matplotlib to read it. Run it with: python
programs/matplotlib/03_words_on_chart.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table marks: the made-up marks of 18 students in 3 subjects, with the hours each
# studied and their height.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("marks")
table.show_first_rows(3)

# ---- Step 2: Write a title
# This draws a dot for each mark and writes a title above the chart.
# matplotlib job: writing the title of a chart.
chart = sdata.chart(table)
chart.draw_dots(x="hours", y="marks")
chart.write_title_on_top("More hours, higher marks?")
chart.save("title.png")

# ---- Step 3: Write a small title under it
# A second, smaller line under the title can say where the data come from or when.
# matplotlib job: writing a subtitle.
chart.write_small_title_under_title("54 marks of 18 students")
chart.save("small_title.png")

# ---- Step 4: Hide the title
# hide_title() takes the title away. The small title under it stays. write_title_on_top() would bring a title
# back.
# matplotlib job: removing the title of a chart.
chart.hide_title()
chart.save("no_title.png")

# ---- Step 5: Write a line at the bottom
# A caption is a small line under the whole chart, often for the source of the data.
# matplotlib job: writing a caption under a figure.
chart.write_caption_at_bottom("Practice data that comes with simplydata")
chart.save("caption.png")

# ---- Step 6: Name the x-axis
# The x-axis is the line along the bottom. label_x() writes a clear name under it, in place of the column
# name.
# matplotlib job: writing the name of the x-axis.
chart.label_x("Hours of study for the test")
chart.save("label_x.png")

# ---- Step 7: Name the y-axis
# The y-axis is the line up the side. where="top" puts its name at the top end of the axis instead of the
# middle.
# matplotlib job: writing the name of the y-axis.
chart.label_y("Mark", where="top")
chart.save("label_y.png")

# ---- Step 8: Write a note on the chart
# A note is a few words anywhere on the chart. where="bottom right" puts it in that corner. With x= and y=
# instead, it goes at a place on the chart.
# matplotlib job: writing text at a place on a chart (an annotation).
chart.write_note("Each dot is one mark", where="bottom right")
chart.save("note.png")

# ---- Step 9: Make the letters bigger
# This writes a title again. use_font_size(14) makes all the text 14 points high, and title=18 makes the title
# bigger still.
# matplotlib job: setting the size of the text.
chart.write_title_on_top("Hours and marks")
chart.use_font_size(14, title=18)
chart.save("bigger.png")

# ---- Step 10: Choose the font
# A font is the shape of the letters. "serif" asks for letters with small feet, as in many books. You can also
# give the name of a font on your computer.
# matplotlib job: choosing the font of the text.
chart.use_font("serif")
chart.save("serif.png")

# ---- Step 11: Write a name beside each dot
# This keeps the Maths marks in a copy of the table, so there is one dot for each student. Then
# write_names_on_dots() writes each name next to its dot, where it covers nothing else.
# matplotlib job: labelling each point with text.
maths = table.make_copy()
maths.keep_rows_where("subject", is_equal_to="Maths")
names = sdata.chart(maths)
names.draw_dots(x="hours", y="marks")
names.write_names_on_dots("name")
names.save("names.png")

# ---- Step 12: Write the number on each bar
# This draws the average mark of each subject as a bar and writes the value on each bar, with 1 decimal.
# matplotlib job: writing the value on each bar.
bars = sdata.chart(table)
bars.draw_bars(x="subject", y="marks")
bars.write_numbers_on_bars(with_decimals=1)
bars.save("numbers.png")

# ---- Step 13: Write a letter in the corner
# Figures in papers often have a letter in the corner, so the text can say "see figure 2B". write_letter()
# writes it at the top left.
# matplotlib job: writing a panel letter.
bars.write_letter("B")
bars.save("letter.png")


# ---- What you learned
# You can write and hide a title, write a small title, a caption, the names of the axes and a note, write a
# name beside each dot and the value on each bar, add a panel letter, and choose the size and the font of the
# text.
