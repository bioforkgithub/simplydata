"""Understanding 103 Packages, chapter 5: simplydata and matplotlib
Program 9 of 13: More kinds of chart, and shapes

What matplotlib is for: matplotlib draws charts. It gives every chart its canvas, its axes, its titles and its
legend, and it draws the special charts: pie, polar, contour, 3D, arrows and shapes. You can save the chart as
a picture or a PDF.

What this program does: It draws more kinds of chart: a pie, areas, sticks, event lines, a band, a round chart
and a timeline, and it draws shapes and arrows on a chart.

Read it from the first line to the last. Each step says in plain words what it does and which matplotlib job
it is. You do not need to know matplotlib to read it. Run it with: python
programs/matplotlib/09_more_kinds_chart_shapes.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table fruit: how many pieces of each fruit two made-up shops sold each day, and at
# what price.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("fruit")
table.show_first_rows(3)

# ---- Step 2: Draw a pie
# A pie is a circle cut into slices. Each slice is one fruit, as big as the number sold.
# matplotlib job: drawing a pie chart.
pie = sdata.chart(table)
pie.draw_pie(labels="fruit", values="count")
pie.save("pie.png")

# ---- Step 3: Draw areas
# An area is a line with the space under it coloured in. The table has several sales of a fruit on one day, so
# find_total_of() first adds them up, and order_x() puts the days in order. stacked=True puts the fruits on
# top of each other, so the top edge is the total sold each day.
# matplotlib job: drawing a stacked area chart.
daily = table.find_total_of("count", for_each_group_in=["day", "fruit"])
area = sdata.chart(daily)
area.order_x("Mon", "Tue", "Wed", "Thu", "Fri")
area.draw_area(x="day", y="count", colour="fruit", stacked=True)
area.save("area.png")

# ---- Step 4: Draw sticks
# draw_sticks() draws a thin line from 0 up to each value, with a dot on top. Here each stick is the number of
# fruits sold at one price.
# matplotlib job: drawing a stem plot.
sticks = sdata.chart(table)
sticks.draw_sticks(x="price", y="count")
sticks.save("sticks.png")

# ---- Step 5: Draw a short line for each value
# draw_event_lines() draws a short upright line at each price, one row for each fruit. You see at once which
# fruits are cheap.
# matplotlib job: drawing an event plot.
events = sdata.chart(table)
events.draw_event_lines(x="price", y="fruit")
events.save("events.png")

# ---- Step 6: Draw a band
# A band is the space between a low and a high column, with one row for each x. So this keeps the apples of
# the corner shop in a copy, one row for each day, and adds two columns, 5 below and 5 above each count. The
# band goes between them, and a line shows the count itself.
# matplotlib job: filling the area between two lines.
apples = table.make_copy()
apples.keep_rows_where("fruit", is_equal_to="apple")
apples.keep_rows_where("shop", is_equal_to="Corner shop")
apples.add_column("fewer", "count - 5")
apples.add_column("more", "count + 5")
band = sdata.chart(apples)
band.draw_band(x="day", between=["fewer", "more"])
band.draw_lines(x="day", y="count")
band.save("band.png")

# ---- Step 7: Draw a round chart
# Some values go round, such as the direction of the wind. This reads the made-up weather table and draws each
# month as a dot: how far round is the wind direction, and how far out is the wind speed.
# matplotlib job: drawing on polar axes.
wind = sdata.chart(sdata.get_example("weather"))
wind.draw_polar(angle="wind_direction", distance="wind_speed", colour="city")
wind.save("polar.png")

# ---- Step 8: Draw bars from a start to an end
# draw_time_bars() draws one bar on each row, from its start to its end, as in a work plan. Here the start and
# the end are typed in as lists.
# matplotlib job: drawing a timeline (a Gantt chart).
plan = sdata.chart(table)
plan.draw_time_bars(start=[1, 3, 6], end=[4, 7, 9], y=["order fruit", "sell fruit", "count money"])
plan.save("time_bars.png")

# ---- Step 9: Mark an area with a rectangle
# This draws the number sold against the price, and a see-through rectangle over the dear fruits.
# matplotlib job: drawing a rectangle on a chart.
shapes = sdata.chart(table)
shapes.draw_dots(x="price", y="count")
shapes.draw_rectangle(x_between=[0.3, 0.55], y_between=[5, 50])
shapes.save("rectangle.png")

# ---- Step 10: Mark a place with a circle
# centre= and radius= are in the units of the axes. The two axes have very different units here, so the circle
# looks flat. use_true_shape() would make it round.
# matplotlib job: drawing a circle on a chart.
shapes.draw_circle(centre=[0.1, 40], radius=0.05)
shapes.save("circle.png")

# ---- Step 11: Mark a place with an oval
# An oval has its own width and height, both in the units of the axes.
# matplotlib job: drawing an ellipse on a chart.
shapes.draw_oval(centre=[0.2, 15], width=0.1, height=10)
shapes.save("oval.png")

# ---- Step 12: Draw a shape with straight sides
# corners= gives the corners in order, and the last one joins the first.
# matplotlib job: drawing a polygon on a chart.
shapes.draw_polygon(corners=[[0.05, 45], [0.15, 49], [0.1, 30]])
shapes.save("polygon.png")

# ---- Step 13: Draw an arrow
# draw_arrow() draws an arrow from start= to end=, both as [x, y]. labelled= writes words at its start.
# matplotlib job: drawing an arrow on a chart.
shapes.draw_arrow(start=[0.35, 34], end=[0.52, 34], labelled="dearer")
shapes.save("arrow.png")

# ---- Step 14: Join the dots into triangles
# draw_triangles_between_points() joins the dots into triangles, so that no dot is inside the circle through
# the corners of any triangle. Maps are often made from such triangles.
# matplotlib job: drawing a triangle mesh (Delaunay).
mesh = sdata.chart(table)
mesh.draw_triangles_between_points(x="price", y="count")
mesh.save("triangles.png")

# ---- Step 15: Circles that share their values
# This keeps, in a copy, the sales of more than 20 pieces. Each shop is a circle holding the kinds of fruit it
# sold in such big sales. Where the circles overlap are the kinds both shops have, and each part has its count
# written in.
# matplotlib-venn job: drawing a Venn diagram (venn2), on matplotlib's axes.
big_sales = table.make_copy()
big_sales.keep_rows_where("count", is_above=20)
circles = sdata.chart(big_sales)
circles.draw_shared_circles("fruit", colour="shop")
circles.save("shared_circles.png")


# ---- What you learned
# You can draw a pie, areas, sticks, short event lines, a band, a round chart and bars from a start to an end,
# mark places with a rectangle, a circle, an oval or a shape, draw an arrow, and join dots into triangles.
