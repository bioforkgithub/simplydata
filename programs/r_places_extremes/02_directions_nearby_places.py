"""Understanding 103 Packages, chapter 20: simplydata and R: Places, directions and extremes
Program 2 of 2: Directions and nearby places

What these R packages are for: These R packages answer questions about where and how extreme: is there a
preferred direction, are nearby places alike, how far apart are places still alike, and how high is the
100-year sea level.

What this program does: It tests for a preferred direction, asks whether nearby stations are alike, and finds
how far apart places are still alike.

Read it from the first line to the last. Each step says in plain words what it does and which R job it is. You
do not need to know R to read it. Run it with: python
programs/r_places_extremes/02_directions_nearby_places.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table stations: 60 made-up sea stations with their place, depth, current direction
# and zinc level.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("stations")
table.show_first_rows(3)

# ---- Step 2: Is there a preferred direction
# The current at each station flows in a direction from 0 to 360 degrees. This tests whether the directions
# spread evenly around the circle.
# R (circular) job: tests of uniform directions (rayleigh.test).
table.compare_shape_to("current_direction", shape="even around the circle", full_turn=360)

# ---- Step 3: Are nearby stations alike
# Moran's I asks whether stations close together have similar zinc levels. Here every pair of stations counts,
# near pairs more than far ones. The answer, 0.174, is above the -0.017 of no pattern.
# R (spdep, sf) job: Moran's I (moran.test).
table.find_autocorrelation_of("zinc", x="east", y="north")

# ---- Step 4: Neighbours as the nearest six
# nearest=6 counts only each station's six nearest stations as its neighbours. Moran's I rises from 0.174 to
# 0.445, because far stations no longer count. So always say which neighbours you chose.
# R (spdep, sf) job: k nearest neighbours (knearneigh).
table.find_autocorrelation_of("zinc", x="east", y="north", nearest=6)

# ---- Step 5: Distances on the globe
# on_globe=True uses longitude and latitude and measures distances on the curved Earth.
# R (spdep, sf) job: great-circle distances (st_distance).
table.find_autocorrelation_of("zinc", x="lon", y="lat", on_globe=True)

# ---- Step 6: How far apart places are still alike
# The variogram shows how different zinc levels are at each distance, and where they stop being alike.
# R (gstat, sf) job: the empirical variogram (variogram).
table.find_variogram_of("zinc", x="east", y="north")

# ---- Step 7: Draw the variogram
# The dots rise with distance and level off where nearby places are no longer alike.
# R (gstat, sf) job: the variogram, for the chart (variogram, fit.variogram).
chart = sdata.chart(table)
chart.draw_variogram("zinc", x="east", y="north")
chart.save("zinc_variogram.png")


# ---- What you learned
# You can test directions on a circle, measure how alike nearby places are in several ways, and find and draw
# a variogram.
