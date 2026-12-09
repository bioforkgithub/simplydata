"""Understanding 99 Packages, chapter 8: simplydata and SciPy
Program 8 of 21: A smooth curve through points, and what it tells you

What SciPy is for: SciPy is a toolbox for science. It has the statistical tests, the named distributions (like
the normal curve), ways to fit lines and curves, to solve equations, to find areas, to filter signals and to
work with grids as matrices or as pictures.

What this program does: It puts a smooth curve through points and asks it for values, slopes, areas and zeros,
turns it into new curves, and shows how it is made.

Read it from the first line to the last. Each step says in plain words what it does and which SciPy job it is.
You do not need to know SciPy to read it. Run it with: python programs/scipy/08_smooth_curve_through_points.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table growth: the population and the share of forest in four made-up countries over
# 25 years.
# SciPy job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("growth")
table.show_first_rows(3)

# ---- Step 2: A smooth curve through points
# This keeps one country, Applia, and puts a smooth curve through its population in each year. The curve goes
# through every point.
# SciPy job: a cubic spline (make_interp_spline).
table.keep_rows_where("country", is_equal_to="Applia")
curve = sdata.curve_through_points(x=table.get_column("year"), y=table.get_column("population"))

# ---- Step 3: The value at any place
# The population is known every other year. The curve gives it in a year between, here 2011.
# SciPy job: working out the spline at a place.
curve.find_value_at(2011)

# ---- Step 4: The slope at a place
# The slope says how fast the population grows in 2011, in millions a year.
# SciPy job: the slope of the spline (its derivative).
curve.find_slope_at(2011)

# ---- Step 5: The area under the curve
# The area under the curve from 2000 to 2010, in millions of people times years.
# SciPy job: the integral of the spline.
curve.find_area_between(2000, 2010)

# ---- Step 6: Where the curve reaches a value
# where_value_is= finds the years when the population is 20 million.
# SciPy job: where a spline reaches a value (PPoly.solve).
curve.find_zeros(where_value_is=20)

# ---- Step 7: A curve of the slopes
# turn_into_slope_curve() gives a new curve: the slope at each year. Its value in 2011 is the slope of the
# step before.
# SciPy job: the derivative of a spline as a new spline.
slopes = curve.turn_into_slope_curve()
slopes.find_value_at(2011)

# ---- Step 8: A curve of the area so far
# turn_into_area_curve() gives a new curve: the area from the first year. Its value in 2010 is the area found
# before.
# SciPy job: the antiderivative of a spline as a new spline.
areas = curve.turn_into_area_curve()
areas.find_value_at(2010)

# ---- Step 9: The pieces of the curve
# A spline is made of small polynomials, one for each gap between points. Here are the first 3 pieces.
# SciPy job: turning a spline into its polynomial pieces (PPoly.from_spline).
pieces = curve.show_pieces()
pieces.show_first_rows(3)

# ---- Step 10: The knots of the curve
# The knots are the places where one piece ends and the next begins. The numbers beside them fix the curve.
# SciPy job: the knots and the numbers of a B-spline.
knots = curve.show_knots()
knots.show_first_rows(5)

# ---- Step 11: The SciPy curve itself
# as_scipy() hands you the SciPy object behind the curve, for SciPy's own words outside this book.
# SciPy job: the BSpline object.
spline = curve.as_scipy()


# ---- What you learned
# You can put a smooth curve through points, find its value, slope, area and zeros, turn it into a slope curve
# or an area curve, show its pieces and knots, and hand it to SciPy.
