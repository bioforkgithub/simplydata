"""Understanding 103 Packages, chapter 8: simplydata and SciPy
Program 6 of 21: Areas, volumes and paths

What SciPy is for: SciPy is a toolbox for science. It has the statistical tests, the named distributions (like
the normal curve), ways to fit lines and curves, to solve equations, to find areas, to filter signals and to
work with grids as matrices or as pictures.

What this program does: It finds the area under a curve, the volume under a surface, the area so far of
readings, and a path with known ends.

Read it from the first line to the last. Each step says in plain words what it does and which SciPy job it is.
You do not need to know SciPy to read it. Run it with: python programs/scipy/06_areas_volumes_paths.py
"""
import simplydata as sdata


# ---- Step 1: The area under a curve
# The area under x squared from 0 to 3 is 9. An end can also be infinity, as in the second line.
# SciPy job: numerical integration (quad).
sdata.find_area_under("x**2", between=[0, 3])
sdata.find_area_under("exp(-x**2)", between=[0, "infinity"])

# ---- Step 2: The volume under a surface
# With two letters the answer is a volume. between= gives a range for each letter.
# SciPy job: a double integral (dblquad).
sdata.find_volume_under("x * y", between={"x": [0, 1], "y": [0, 2]})

# ---- Step 3: The area so far
# A pipe's flow in litres per second, read once a minute. The running area is the water that has passed so
# far, and the last number is the total.
# SciPy job: a running integral with straight lines between readings (cumulative_trapezoid).
flow = sdata.number_list([2, 4, 4, 3, 1])
flow.turn_into_running_area(time_step=60)
flow.show()

# ---- Step 4: The area so far, with curves between readings
# undo() brings the readings back. test_method="simpson" joins them with curves in place of straight lines, so
# the answer changes a little.
# SciPy job: a running integral with curves between readings (cumulative_simpson).
flow.undo()
flow.turn_into_running_area(time_step=60, test_method="simpson")
flow.show()

# ---- Step 5: A path with known ends
# The equation says how the slope of y changes along x. at_ends= gives y at the two ends, 0 and 1, and the
# word finds the path between them.
# SciPy job: solving a boundary value problem (solve_bvp).
path = sdata.find_path_between_ends("d2y/dx2 = -y", at_ends={"y": [0, 1]}, between=[0, 1.5])
path.show_first_rows(5)


# ---- What you learned
# You can find an area and a volume, turn readings into the area so far with straight lines or curves between
# them, and find a path between two known ends.
