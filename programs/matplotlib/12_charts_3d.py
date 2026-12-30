"""Understanding 103 Packages, chapter 5: simplydata and matplotlib
Program 12 of 13: Charts in 3D

What matplotlib is for: matplotlib draws charts. It gives every chart its canvas, its axes, its titles and its
legend, and it draws the special charts: pie, polar, contour, 3D, arrows and shapes. You can save the chart as
a picture or a PDF.

What this program does: It draws charts in 3D: heights, dots, lines, sticks, bars, cubes and arrows, and it
names, ranges and turns the third axis.

Read it from the first line to the last. Each step says in plain words what it does and which matplotlib job
it is. You do not need to know matplotlib to read it. Run it with: python programs/matplotlib/12_charts_3d.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table island: the height of a made-up island at each place of a grid, in metres;
# below 0 is the sea.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("island")
table.show_first_rows(3)

# ---- Step 2: Draw heights in 3D
# draw_contour_3d() draws the bands of equal height at their own height, inside a 3D box.
# matplotlib job: drawing contours in 3D.
hill = sdata.chart(table)
hill.draw_contour_3d(x="east", y="north", z="height")
hill.save("contour_3d.png")

# ---- Step 3: Name the z-axis
# A 3D chart has a third axis, z, which goes up. label_z() names it.
# matplotlib job: writing the name of the z-axis.
hill.label_z("Height (m)")
hill.save("label_z.png")

# ---- Step 4: Choose where the z-axis starts and ends
# set_range_z() lets the z-axis go from -10 to 140 metres.
# matplotlib job: setting the limits of the z-axis.
hill.set_range_z(-10, 140)
hill.save("range_z.png")

# ---- Step 5: Choose the ticks of the z-axis
# put_ticks_z() puts the ticks of the z-axis at 0, 50 and 100.
# matplotlib job: setting the tick positions of the z-axis.
hill.put_ticks_z(0, 50, 100)
hill.save("ticks_z.png")

# ---- Step 6: Look from another place
# look_from() chooses where you stand: height= is how many degrees above the ground, around= how far you walk
# round the island.
# matplotlib job: setting the viewing angle of a 3D chart.
hill.look_from(height=20, around=45)
hill.save("look_from.png")

# ---- Step 7: Turn the z-axis upside down
# flip_z() puts the high numbers at the bottom, as for the depth of the sea. Then undo() turns it back.
# matplotlib job: turning the z-axis upside down.
hill.flip_z()
hill.save("flipped_z.png")
hill.undo()

# ---- Step 8: Draw dots in 3D
# draw_dots_3d() draws a dot for each place, floating at its height.
# matplotlib job: drawing a 3D scatter plot.
dots = sdata.chart(table)
dots.draw_dots_3d(x="east", y="north", z="height")
dots.save("dots_3d.png")

# ---- Step 9: Use a log scale on the z-axis
# Some heights are below 0, and a plain log scale has no 0. through_zero=True keeps the scale straight near 0
# and a log scale further out.
# matplotlib job: using a logarithmic z-axis.
dots.use_log_scale_z(through_zero=True)
dots.save("log_z.png")

# ---- Step 10: Go back to an even scale
# use_scale_z("even") takes the log scale away again.
# matplotlib job: choosing the scale of the z-axis.
dots.use_scale_z("even")
dots.save("even_z.png")

# ---- Step 11: Draw a line in 3D
# This keeps one line of places, from south to north at east 7, in a copy of the table. draw_lines_3d() joins
# them in the order of the table, like a walk across the island.
# matplotlib job: drawing a line in 3D.
walk = table.make_copy()
walk.keep_rows_where("east", is_equal_to=7)
path = sdata.chart(walk)
path.draw_lines_3d(x="east", y="north", z="height")
path.save("lines_3d.png")

# ---- Step 12: Draw sticks in 3D
# draw_sticks_3d() draws a stick from the floor up to each place of the walk, with a dot on top.
# matplotlib job: drawing a 3D stem plot.
sticks = sdata.chart(walk)
sticks.draw_sticks_3d(x="east", y="north", z="height")
sticks.save("sticks_3d.png")

# ---- Step 13: Draw bars in 3D
# This reads the made-up weather table. draw_bars_3d() stands a bar for each month and city, as high as the
# rain.
# matplotlib job: drawing 3D bars.
weather = sdata.get_example("weather")
bars = sdata.chart(weather)
bars.draw_bars_3d(x="month", y="city", z="rain")
bars.save("bars_3d.png")

# ---- Step 14: Draw small cubes
# draw_cubes_3d() puts a small cube at whole-number places. This adds a column "level", the height in steps of
# 30 metres, and puts a cube at the level of each place.
# matplotlib job: drawing voxels.
table.add_column("level", "height // 30")
cubes = sdata.chart(table)
cubes.draw_cubes_3d(x="east", y="north", z="level", colour="level")
cubes.save("cubes.png")

# ---- Step 15: Draw arrows in 3D
# draw_flow_arrows_3d() draws an arrow at each place from its parts along x, y and z. This adds three columns,
# so the arrows go round the middle of the island and do not go up or down.
# matplotlib job: drawing a 3D field of arrows (quiver).
table.add_column("across", "(north - 7) / 7")
table.add_column("along", "(7 - east) / 7")
table.add_column("up", "height * 0")
turning = sdata.chart(table)
turning.draw_flow_arrows_3d(x="east", y="north", z="height", part_x="across", part_y="along", part_z="up")
turning.save("arrows_3d.png")


# ---- What you learned
# You can draw heights, dots, lines, sticks, bars, cubes and arrows in 3D, name the z-axis and choose its
# range, ticks and scale, turn it upside down, and look from another place.
