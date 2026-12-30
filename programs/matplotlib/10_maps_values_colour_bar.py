"""Understanding 103 Packages, chapter 5: simplydata and matplotlib
Program 10 of 13: Maps of values and the colour bar

What matplotlib is for: matplotlib draws charts. It gives every chart its canvas, its axes, its titles and its
legend, and it draws the special charts: pie, polar, contour, 3D, arrows and shapes. You can save the chart as
a picture or a PDF.

What this program does: It draws maps of heights, changes their colour bar, draws arrows and a landscape,
counts dots in hexagons, and draws bands that flow.

Read it from the first line to the last. Each step says in plain words what it does and which matplotlib job
it is. You do not need to know matplotlib to read it. Run it with: python
programs/matplotlib/10_maps_values_colour_bar.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table island: the height of a made-up island at each place of a grid, in metres;
# below 0 is the sea.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("island")
table.show_first_rows(3)

# ---- Step 2: Draw a map of heights
# draw_contour() colours each place by its height, in bands. Places in one band have about the same height,
# and the colour bar says which colour is which height.
# matplotlib job: drawing a filled contour map.
land = sdata.chart(table)
land.draw_contour(x="east", y="north", z="height")
land.save("contour.png")

# ---- Step 3: Name the colour bar
# label_colour_bar() writes a name beside the colour bar.
# matplotlib job: setting the label of the colour bar.
land.label_colour_bar("Height (m)")
land.save("bar_name.png")

# ---- Step 4: Put the colour bar inside the map
# put_colour_bar_inside() puts a small colour bar in a corner of the map, and the map gets the room back.
# use_colour_scale() makes the low land and the sea pale, so the numbers can be read there.
# matplotlib job: placing the colour bar inside the plot.
land.use_colour_scale("blue to red", middle=0)
land.put_colour_bar_inside("bottom right")
land.save("bar_inside.png")

# ---- Step 5: Count the places of each colour
# show_counts_on_colour_bar() draws a small histogram along the colour bar: how many places have each colour.
# This is a new map, with the colour bar beside it again.
# matplotlib job: adding a histogram to the colour bar.
heights = sdata.chart(table)
heights.draw_contour(x="east", y="north", z="height")
heights.show_counts_on_colour_bar()
heights.save("bar_counts.png")

# ---- Step 6: Take the counts away
# hide_counts_on_colour_bar() is the opposite.
# matplotlib job: removing the histogram from the colour bar.
heights.hide_counts_on_colour_bar()
heights.save("bar_no_counts.png")

# ---- Step 7: Draw arrows that show a direction
# draw_flow_arrows() draws an arrow at each place. slope_of="height" makes each arrow point the way the ground
# goes up, and a longer arrow means a steeper slope.
# matplotlib job: drawing a field of arrows (a quiver plot).
slope = sdata.chart(table)
slope.draw_contour(x="east", y="north", z="height")
slope.draw_flow_arrows(x="east", y="north", slope_of="height", colour="white")
slope.save("arrows.png")

# ---- Step 8: Draw the island as a landscape
# draw_surface() draws the heights as a landscape in 3D, coloured by height.
# matplotlib job: drawing a 3D surface.
hill = sdata.chart(table)
hill.draw_surface(x="east", y="north", z="height")
hill.save("surface.png")

# ---- Step 9: Count dots in hexagons
# When many dots fall on each other, draw_hexagon_bins() counts them in small hexagons: the lighter
# (yellower), the more dots. Here the dots are the heights of the island from west to east.
# matplotlib job: drawing a hexagonal binning plot.
hexes = sdata.chart(table)
hexes.draw_hexagon_bins(x="east", y="height", with_bins=10)
hexes.save("hexagons.png")

# ---- Step 10: Pick colours with sliders
# In a Jupyter notebook this shows sliders, and the colours change as you move them. Outside Jupyter, as when
# the book is built, it says what it needs.
# seaborn job: choosing a palette with sliders (its widgets).
sdata.pick_colours_with_sliders(kind="dark")

# ---- Step 11: Draw bands that flow
# A Sankey diagram shows how an amount splits up. This reads the made-up fruit table and keeps the market
# stall, because the diagram grows from one place. Each band goes from the stall to a fruit and is as wide as
# the number sold.
# matplotlib job: drawing a Sankey diagram.
fruit = sdata.get_example("fruit")
fruit.keep_rows_where("shop", is_equal_to="Market stall")
flows = sdata.chart(fruit)
flows.draw_flow_bands(links_from="shop", links_to="fruit", strength="count")
flows.save("flow.png")


# ---- What you learned
# You can draw a map of heights and a landscape, name the colour bar, put it inside the map, count the places
# of each colour, draw arrows of a direction, count dots in hexagons, and draw a Sankey diagram.
