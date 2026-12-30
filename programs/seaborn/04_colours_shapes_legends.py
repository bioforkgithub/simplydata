"""Understanding 103 Packages, chapter 4: simplydata and seaborn
Program 4 of 5: Colours, shapes and legends

What seaborn is for: seaborn draws the everyday charts of statistics: bars, lines, dots, histograms, boxes,
violins and heatmaps. It reads the table for you, makes the groups, and chooses good colours.

What this program does: It chooses colours and shapes, for one chart or for every chart, and places and adds
to the legend.

Read it from the first line to the last. Each step says in plain words what it does and which seaborn job it
is. You do not need to know seaborn to read it. Run it with: python
programs/seaborn/04_colours_shapes_legends.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table island: the height of the ground at each point of a made-up map, east and
# north. Then it puts each point into a group, sea below 0 and land from 0, so the charts have groups to
# colour.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("island")
table.add_group_column("ground", from_column="height", cut_at=[0], names=["sea", "land"])
table.show_first_rows(3)

# ---- Step 2: Use one colour
# Each dot is one point of the island map. use_colour() gives every dot the same colour.
# seaborn job: choosing the colour of the marks.
chart = sdata.chart(table)
chart.draw_dots(x="east", y="north")
chart.use_colour("teal")
chart.save("one_colour.png")

# ---- Step 3: Use your own colours for the groups
# With colour= the groups get colours in order. use_colours() gives your own colours: here blue for the sea
# and green for the land. set_range_y() makes room above the dots for the legend.
# seaborn job: choosing the colours of the groups (a palette).
chart = sdata.chart(table)
chart.draw_dots(x="east", y="north", colour="ground")
chart.set_range_y(-1, 20)
chart.use_colours("blue", "green")
chart.save("two_colours.png")

# ---- Step 4: Use the same colours on every chart
# sdata.use_colours() chooses the colours for every chart made after it in the program. Here it is the set of
# colours "Set2". Then sdata.use_style(None) goes back to simplydata's own colours.
# seaborn job: setting the colours of every chart from now on.
sdata.use_colours("Set2")
chart = sdata.chart(table)
chart.draw_dots(x="east", y="north", colour="ground")
chart.set_range_y(-1, 20)
chart.save("set2.png")
sdata.use_style(None)

# ---- Step 5: Choose the colours for numbers
# On a heatmap each number gets a colour from a scale. This scale goes from blue to red, with white at a
# height of 0: the land is red, and the darker the red, the higher the ground. A heatmap counts its rows
# downwards, so north 0 is at the top.
# seaborn job: choosing a colour map, here with its centre at 0.
chart = sdata.chart(table)
chart.draw_heatmap(x="east", y="north", value="height")
chart.use_colour_scale("blue to red", middle=0)
chart.save("scale.png")

# ---- Step 6: Use your own shapes for the groups
# Shapes as well as colours help readers who do not see some colours, and charts printed in black and white.
# seaborn job: choosing the marker shape of each group.
chart = sdata.chart(table)
chart.draw_dots(x="east", y="north", colour="ground")
chart.set_range_y(-1, 20)
chart.use_shapes("circle", "triangle")
chart.save("shapes.png")

# ---- Step 7: Show the legend again
# hide_legend() takes the legend away, and show_legend() puts it back in its usual place.
# seaborn job: showing the legend of the groups.
chart = sdata.chart(table)
chart.draw_dots(x="east", y="north", colour="ground")
chart.set_range_y(-1, 20)
chart.hide_legend()
chart.show_legend()
chart.save("legend.png")

# ---- Step 8: Put the legend inside the chart
# This puts the legend in the top left corner, inside the chart.
# seaborn job: placing the legend inside the axes.
chart.put_legend_inside("top left")
chart.save("legend_inside.png")

# ---- Step 9: Add your own entry to the legend
# This draws a red line at north 7 and adds it to the legend with a name of your own.
# matplotlib job: adding an entry of your own to the legend.
chart.draw_line_at_y(7, colour="red")
chart.add_to_legend("Middle line", colour="red")
chart.save("legend_entry.png")

# ---- Step 10: Look at a set of colours
# Before you use a set of colours, you can look at it. This draws the set "deep" as a row of squares and
# prints the code of each colour.
# seaborn job: drawing a palette as a row of colours.
sdata.show_colours("deep", save_as="deep.png")

# ---- Step 11: Make a colour lighter
# This gives a lighter navy blue, as a code that every colour word takes.
# seaborn job: changing the lightness of a colour.
sdata.change_colour("navy", lightness=0.6)


# ---- What you learned
# You can choose one colour, your own colours for the groups, colours for every chart, a colour scale for
# numbers and the shapes of the dots. You can show the legend, put it inside the chart, add your own entry,
# look at a set of colours and make a colour lighter.
