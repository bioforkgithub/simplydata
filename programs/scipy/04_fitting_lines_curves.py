"""Understanding 103 Packages, chapter 8: simplydata and SciPy
Program 4 of 21: Fitting lines and curves

What SciPy is for: SciPy is a toolbox for science. It has the statistical tests, the named distributions (like
the normal curve), ways to fit lines and curves, to solve equations, to find areas, to filter signals and to
work with grids as matrices or as pictures.

What this program does: It fits straight lines, bending curves and your own formulas to the points, draws them
on charts, and finds the power that gives a bell shape.

Read it from the first line to the last. Each step says in plain words what it does and which SciPy job it is.
You do not need to know SciPy to read it. Run it with: python programs/scipy/04_fitting_lines_curves.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table growth: the population and the share of forest in four made-up countries over
# 25 years.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("growth")
table.show_first_rows(3)

# ---- Step 2: Fit a straight line
# This fits a straight line to the share of forest over the years, one line for each country. The slope says
# how much forest each country gains or loses in a year.
# SciPy job: fitting a straight line by least squares (linregress).
table.fit_line(x="year", y="forest", for_each_group_in="country")

# ---- Step 3: Draw the fitted lines on a chart
# fit_line() after the dots draws the best straight line through the dots of each country.
# SciPy job: fitting a straight line by least squares, for the chart.
chart = sdata.chart(table)
chart.draw_dots(x="year", y="forest", colour="country")
chart.fit_line()
chart.save("forest_lines.png")

# ---- Step 4: Fit a curve that can bend
# of_degree=2 adds a squared term, so the line can bend once. Here it follows the population of each country.
# The numbers in the printed formula are rounded, too much to work out a population from them by hand.
# statsmodels job: fitting a polynomial curve by least squares.
table.fit_curve(x="year", y="population", of_degree=2, for_each_group_in="country")

# ---- Step 5: Fit your own formula
# You can write the formula yourself. Names that are not columns, here a and b, are the values to find: a is
# the population in 2000 and b the growth rate.
# SciPy job: fitting a formula by nonlinear least squares (least_squares).
table.fit_formula("population = a * exp(b * (year - 2000))", for_each_group_in="country")

# ---- Step 6: Draw the fitted formula on a chart
# fit_formula() after the dots draws the fitted formula as a curve for each country.
# SciPy job: fitting a formula by nonlinear least squares, for the chart.
chart = sdata.chart(table)
chart.draw_dots(x="year", y="population", colour="country")
chart.fit_formula("population = a * exp(b * (year - 2000))")
chart.put_legend_on_right()
chart.save("population_curves.png")

# ---- Step 7: Draw any formula as a curve
# draw_curve() draws a formula you write, here your own guess for Applia, which had about 12 million people in
# 2000. It is a dashed line over the dots of all four countries.
# SciPy job: working out the formula at many places along x (for a distribution, from its SciPy curve).
chart = sdata.chart(table)
chart.draw_dots(x="year", y="population", colour="country")
chart.draw_curve("y = 12 * exp(0.03 * (x - 2000))", dashed=True)
chart.put_legend_on_right()
chart.save("population_guess.png")

# ---- Step 8: Find the power that gives a bell shape
# Some tests want values with a bell shape. This finds the power that brings the population closest to it: 0.5
# is the square root and 0 is the log.
# SciPy job: the Box-Cox method (boxcox).
table.find_best_power_of("population")


# ---- What you learned
# You can fit a straight line, a curve or your own formula, draw them over the dots, draw any formula as a
# curve, and find the best power of a column.
