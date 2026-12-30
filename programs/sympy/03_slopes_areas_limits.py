"""Understanding 103 Packages, chapter 10: simplydata and SymPy
Program 3 of 7: Slopes, areas and limits

What SymPy is for: SymPy does exact maths with letters, the way you do it on paper. It keeps 1/3 as 1/3, not
0.333. It can make a formula simpler, find its slope and its area, solve it, and work with whole numbers and
grids exactly.

What this program does: It finds the formulas of slopes and areas, limits, Taylor series, turning points and
the places where a formula has no value.

Read it from the first line to the last. Each step says in plain words what it does and which SymPy job it is.
You do not need to know SymPy to read it. Run it with: python programs/sympy/03_slopes_areas_limits.py
"""
import simplydata as sdata


# ---- Step 1: The formula of the slope
# The slope of x cubed minus 3x is 3x squared minus 3, as a new formula.
# SymPy job: differentiating (diff).
curve = sdata.formula("x**3 - 3*x")
curve.find_slope_formula()

# ---- Step 2: The formula of the area
# The area formula goes the other way: its slope is the curve again. You may add any constant to it.
# SymPy job: integrating (integrate).
curve.find_area_formula()

# ---- Step 3: A limit
# sin(x) / x has no value at 0, but it comes closer and closer to 1 as x goes to 0.
# SymPy job: limits (limit).
ratio = sdata.formula("sin(x) / x")
ratio.find_limit_as("x", goes_to=0)

# ---- Step 4: The Taylor series
# Near 0, exp(x) is close to a sum of powers of x. This keeps the powers up to 4.
# SymPy job: the Taylor series (series).
growth = sdata.formula("exp(x)")
growth.find_taylor_series(around=0, up_to_power=4)

# ---- Step 5: The turning points
# Where the slope is 0, the curve can turn, or only be flat for a moment. This curve turns twice: at -1 it is
# higher than just beside it, and at 1 it is lower.
# SymPy job: stationary points (stationary_points).
curve.find_turning_points()

# ---- Step 6: Where the formula has no value
# 1 / (x**2 - 1) divides by 0 at -1 and 1.
# SymPy job: singularities (singularities).
broken = sdata.formula("1/(x**2 - 1)")
broken.find_where_undefined()

# ---- Step 7: The area along a path
# The formula is added up along a circle, each bit of the path times its length.
# SymPy job: a line integral (integrate along a path).
bowl = sdata.formula("x**2 + y**2")
bowl.find_area_along_path(path="x = cos(t), y = sin(t)", between=[0, "2*pi"])

# ---- Step 8: The grid of second slopes
# With two letters there are four second slopes. The Hessian puts them in a grid.
# SymPy job: the Hessian (hessian).
surface = sdata.formula("x**2*y + y**3")
surface.find_hessian()

# ---- Step 9: The Wronskian
# The Wronskian of exp(x) and exp(2*x) is never 0, so neither is a multiple of the other.
# SymPy job: the Wronskian (wronskian).
first = sdata.formula("exp(x)")
first.find_wronskian(["exp(2*x)"])

# ---- Step 10: The length of a curve
# How long is the curve y = x**2 from x = 0 to x = 1, as a piece of string laid along it would measure?
# SymPy job: an arc length (line_integrate of 1 along a Curve).
bowl = sdata.formula("x**2")
bowl.find_length_of_curve(between=[0, 1])


# ---- What you learned
# You can find the slope and the area as formulas, a limit, a Taylor series, the turning points, where a
# formula is undefined, the area along a path, the Hessian and the Wronskian.
