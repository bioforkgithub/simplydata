"""Understanding 103 Packages, chapter 8: simplydata and SciPy
Program 5 of 21: Finding the lowest point, and solving

What SciPy is for: SciPy is a toolbox for science. It has the statistical tests, the named distributions (like
the normal curve), ways to fit lines and curves, to solve equations, to find areas, to filter signals and to
work with grids as matrices or as pictures.

What this program does: It finds where a formula is lowest or highest, solves equations, works with named
maths functions and polynomials, finds which input matters most, and pairs workers with jobs.

Read it from the first line to the last. Each step says in plain words what it does and which SciPy job it is.
You do not need to know SciPy to read it. Run it with: python
programs/scipy/05_finding_lowest_point_solving.py
"""
import simplydata as sdata


# ---- Step 1: Find where a formula is lowest
# Where is this curve lowest, and how low is it? between= says where to look.
# SciPy job: finding the lowest point of a function (minimize_scalar).
sdata.find_where_smallest("x**2 - 4*x + 1", between=[0, 5])

# ---- Step 2: Find the best plan within limits
# A workshop earns 3 for each chair (x) and 2 for each stool (y). rules= gives the limits of wood and time,
# and the word finds the plan that earns most.
# SciPy job: linear programming (linprog).
sdata.find_where_biggest("3*x + 2*y", rules=["x + y <= 4", "x + 3*y <= 6", "x >= 0", "y >= 0"])

# ---- Step 3: Solve an equation
# solve() finds the x that makes the two sides equal. Here it looks between 0 and 3.
# SciPy job: finding where a function crosses zero (brentq).
sdata.solve("x**3 - 2*x = 5", between=[0, 3])

# ---- Step 4: The zeros of a named maths function
# Some maths functions go up and down like waves. This gives the first 3 places where the Bessel function of
# order 0, the shape of a drum skin, is 0.
# SciPy job: the zeros of special functions (jn_zeros).
sdata.find_zeros_of("bessel J", order=0, how_many=3)

# ---- Step 5: A named polynomial
# Some polynomials have names, because they turn up again and again. This is the Legendre polynomial of degree
# 3.
# SciPy job: the named polynomials (legendre).
sdata.polynomial("legendre", degree=3)

# ---- Step 6: A maths function of every number
# take_function() works out a named maths function for each number. The error function is used for chances
# under the bell curve.
# SciPy job: the special maths functions (scipy.special).
numbers = sdata.number_list(0, to=2, step=0.5)
values = numbers.take_function("error function")
values.show()

# ---- Step 7: Which input matters most
# Every name in the formula moves over its range at the same time. The spread of the answer is then shared out
# among the names: the biggest share matters most.
# SciPy job: Sobol' sensitivity indices (sobol_indices).
sdata.find_sensitivity_of("a * x**2 + b", ranges={"a": [0, 1], "b": [0, 5], "x": [0, 2]})

# ---- Step 8: Pair workers with jobs
# Three workers and three jobs: each number is the cost of one worker doing one job. Each worker gets one job,
# for the smallest total cost. The answer counts the workers (rows) and the jobs (columns) from 0.
# SciPy job: the assignment problem (linear_sum_assignment).
sdata.find_best_pairing([[4, 1, 3], [2, 0, 5], [3, 2, 2]])

# ---- Step 9: Points and weights for an area
# An area can be worked out from a few chosen points and their weights. These are Gauss's points between -1
# and 1.
# SciPy job: Gauss's points and weights (roots_legendre).
points = sdata.find_area_points("legendre", how_many=3)
points.show()


# ---- What you learned
# You can find the lowest and the highest point of a formula, solve an equation, find the zeros of a named
# function, write a named polynomial, take a maths function of numbers, find which input matters most, pair
# rows with columns, and find the points and weights for an area.
