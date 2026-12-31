"""Understanding 103 Packages, chapter 8: simplydata and SciPy
Program 7 of 21: Values between known points

What SciPy is for: SciPy is a toolbox for science. It has the statistical tests, the named distributions (like
the normal curve), ways to fit lines and curves, to solve equations, to find areas, to filter signals and to
work with grids as matrices or as pictures.

What this program does: It estimates values between known points, in two directions and along one line, and
makes a map of estimated values.

Read it from the first line to the last. Each step says in plain words what it does and which SciPy job it is.
You do not need to know SciPy to read it. Run it with: python programs/scipy/07_values_between_known_points.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table island: the height of a made-up island at each place of a grid, in metres;
# below 0 is the sea.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("island")
table.show_first_rows(3)

# ---- Step 2: Estimate values between known points
# The heights are known only at whole-number places. This estimates the height at two places in between by
# joining the known points with straight lines along each direction.
# SciPy job: interpolation on a full grid of points (interpn).
found = table.find_values_at("height", at={"east": [1.5, 2.5], "north": [3, 4.5]})
found.show()

# ---- Step 3: Join the points more smoothly
# joined_by="smooth triangles" joins the points with curved pieces in place of straight lines. The answers
# change a little.
# SciPy job: smooth interpolation over triangles (CloughTocher2DInterpolator).
found = table.find_values_at("height", at={"east": [1.5, 2.5], "north": [3, 4.5]}, joined_by="smooth triangles")
found.show()

# ---- Step 4: Make a map of estimated values
# make_map_of() estimates the height at evenly spaced places across the island, ready for a contour chart.
# SciPy job: interpolation on a full grid of points (interpn).
heights = table.make_map_of("height", across=["east", "north"], steps=30)
heights.count_rows()

# ---- Step 5: Along one line: a rational curve
# Along one line of the island (north 7) the points can be joined by one curve. A rational curve does not
# swing wildly between the points.
# SciPy job: the Floater-Hormann rational curve (FloaterHormannInterpolator).
line = table.make_copy()
line.keep_rows_where("north", is_equal_to=7)
found = line.find_values_at("height", at={"east": [2.5, 6.5]}, joined_by="rational curve")
found.show()

# ---- Step 6: Along one line: one polynomial
# joined_by="polynomial" puts one polynomial through all 15 points. With many points it can swing far between
# them, so compare the answers with the last step.
# SciPy job: one polynomial through every point (BarycentricInterpolator).
found = line.find_values_at("height", at={"east": [2.5, 6.5]}, joined_by="polynomial")
found.show()


# ---- What you learned
# You can estimate values between known points with flat or smooth triangles, make a map of them, and along
# one line join the points with a rational curve or one polynomial.
