"""Understanding 103 Packages, chapter 8: simplydata and SciPy
Program 12 of 21: Places, directions and spread-out points

What SciPy is for: SciPy is a toolbox for science. It has the statistical tests, the named distributions (like
the normal curve), ways to fit lines and curves, to solve equations, to find areas, to filter signals and to
work with grids as matrices or as pictures.

What this program does: It finds the nearest places, the average direction, the fence round the points,
triangles and regions between them, and points that spread out evenly.

Read it from the first line to the last. Each step says in plain words what it does and which SciPy job it is.
You do not need to know SciPy to read it. Run it with: python
programs/scipy/12_places_directions_spread_out.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table stations: 60 made-up sampling stations at sea, with their place, depth,
# current direction and the zinc in the mud.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("stations")
table.show_first_rows(3)

# ---- Step 2: The nearest stations to a place
# Which 3 stations are nearest to a boat at east 4000 and north 1000? The distance is in the units of the
# columns.
# SciPy job: a fast search for the nearest points (KDTree).
nearest = table.find_nearest_rows_to({"east": 4000, "north": 1000}, how_many=3)
nearest.show()

# ---- Step 3: The average direction
# Directions cannot be averaged as plain numbers: the average of 350 and 10 degrees is 0, north. full_turn=360
# says the values are degrees.
# SciPy job: the circular mean (circmean).
table.find_average_direction_of("current_direction", full_turn=360)

# ---- Step 4: The shortest fence around the stations
# The fence goes round all the stations by the shortest way. The answer gives its corners in order, its length
# and the area inside.
# SciPy job: the convex hull (ConvexHull).
fence = table.find_fence_around(x="east", y="north")
fence.show()

# ---- Step 5: Join the stations into triangles
# This joins the stations into triangles with no station inside any triangle. There is one row for each
# triangle.
# SciPy job: Delaunay triangles (Delaunay).
triangles = table.find_triangles_between_points(x="east", y="north")
triangles.count_rows()

# ---- Step 6: The region nearest each station
# Each station gets the region of sea that is nearer to it than to any other station.
# SciPy job: Voronoi regions (Voronoi).
regions = table.find_regions_around_points(x="east", y="north")
regions.show_first_rows(3)

# ---- Step 7: Points that spread out evenly
# Random points clump together and leave gaps. Sobol points fill the space evenly, which helps when you plan
# where to sample.
# SciPy job: quasi-random points (qmc.Sobol).
points = sdata.make_spread_out_points("sobol", how_many=8, dimensions=2, between=[0, 1], with_seed=1)
points.show()


# ---- What you learned
# You can find the nearest rows to a place, the average of directions, the fence around points, the triangles
# and the regions between points, and make points that spread out evenly.
