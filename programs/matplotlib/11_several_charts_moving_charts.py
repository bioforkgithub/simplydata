"""Understanding 103 Packages, chapter 5: simplydata and matplotlib
Program 11 of 13: Several charts, moving charts and web pages

What matplotlib is for: matplotlib draws charts. It gives every chart its canvas, its axes, its titles and its
legend, and it draws the special charts: pie, polar, contour, 3D, arrows and shapes. You can save the chart as
a picture or a PDF.

What this program does: It puts several charts on one page, adds a close-up box, makes a moving chart, and
turns a chart into a web page.

Read it from the first line to the last. Each step says in plain words what it does and which matplotlib job
it is. You do not need to know matplotlib to read it. Run it with: python
programs/matplotlib/11_several_charts_moving_charts.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table weather: the temperature, the rain and the wind in three made-up cities in
# each month.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("weather")
table.show_first_rows(3)

# ---- Step 2: Draw one small chart for each city
# draw_one_chart_for_each_group_in() splits the chart into one small chart for each city, 3 in a row. All of
# them have the same axes, so they are easy to compare.
# matplotlib job: drawing small multiples (facets).
small = sdata.chart(table)
small.draw_lines(x="month_number", y="temperature")
small.draw_one_chart_for_each_group_in("city", per_row=3)
small.save("small_charts.png")

# ---- Step 3: Put two charts side by side
# This makes two charts, one of the temperature and one of the rain. sdata.put_side_by_side() puts them on one
# page, and with_letters=True writes A and B on them.
# matplotlib job: putting figures side by side (subplots in a row).
warm = sdata.chart(table)
warm.draw_lines(x="month_number", y="temperature", colour="city")
wet = sdata.chart(table)
wet.draw_bars(x="city", y="rain")
sdata.put_side_by_side(warm, wet, with_letters=True).save("side_by_side.png")

# ---- Step 4: Put one chart above the other
# sdata.put_one_above_other() puts the same two charts on top of each other.
# matplotlib job: putting figures in a column (subplots in a column).
sdata.put_one_above_other(warm, wet).save("one_above_other.png")

# ---- Step 5: Put charts in rows and columns
# Each inner list is one row. The temperature chart is named twice in the first row, so it spans the whole
# row, and two charts share the second row.
# matplotlib job: arranging figures in a grid (subplot mosaic).
windy = sdata.chart(table)
windy.draw_dots(x="wind_speed", y="rain")
sdata.put_in_rows_and_columns([[warm, warm], [wet, windy]]).save("rows_and_columns.png")

# ---- Step 6: Add a close-up box
# add_zoom_box() shows a part of the chart bigger, in a small box: here the summer months. set_range_y() and
# put_legend_at_bottom() first make room for the box.
# matplotlib job: adding a zoomed inset.
warm.set_range_y(-15, 75)
warm.put_legend_at_bottom()
warm.add_zoom_box(x_between=[6, 8], y_between=[15, 27])
warm.save("zoom.png")

# ---- Step 7: Make a moving chart
# animate() makes one picture for each month and plays them one after the other. A .gif file keeps the
# movement. The book cannot move, so it shows no picture here.
# matplotlib job: making an animation.
moving = sdata.chart(table)
moving.draw_bars(x="city", y="temperature")
moving.animate(over="month_number")
moving.save("months.gif")

# ---- Step 8: Choose what a web page shows when you point
# A chart can also be a web page. Saved with a name that ends in .html, it opens in a web browser with no
# internet. show_when_pointing() says which columns appear when the pointer rests on a line.
# plotly job: setting the hover text of an interactive figure.
web = sdata.chart(table)
web.draw_lines(x="month_number", y="temperature", colour="city")
web.show_when_pointing("month", "rain")
web.save("temperature.html")

# ---- Step 9: Add a bar to choose part of the x-axis
# add_range_bar_x() adds a small bar under the x-axis of the web page. You drag its ends to look at a part of
# the year.
# plotly job: adding a range slider to an interactive figure.
web.add_range_bar_x()
web.save("temperature_bar.html")

# ---- Step 10: Open the chart as a web page
# show_in_web_page() opens the chart as a web page at once: in Jupyter below the cell, from a script in your
# web browser. The book cannot open a browser, so the line starts with #. Take away the # to try it.
# plotly job: showing an interactive figure.
# web.show_in_web_page()


# ---- What you learned
# You can draw one small chart for each group, put charts side by side, one above the other or in rows and
# columns, add a close-up box, make a moving chart, and save a chart as a web page with what it shows when you
# point and a bar to choose part of the x-axis.
