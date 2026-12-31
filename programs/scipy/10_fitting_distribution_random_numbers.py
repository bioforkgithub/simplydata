"""Understanding 103 Packages, chapter 8: simplydata and SciPy
Program 10 of 21: Fitting a distribution, and random numbers from it

What SciPy is for: SciPy is a toolbox for science. It has the statistical tests, the named distributions (like
the normal curve), ways to fit lines and curves, to solve equations, to find areas, to filter signals and to
work with grids as matrices or as pictures.

What this program does: It fits a distribution to numbers, draws and checks the fit, finds the best
distribution, makes random numbers, and finds a parameter from a chance.

Read it from the first line to the last. Each step says in plain words what it does and which SciPy job it is.
You do not need to know SciPy to read it. Run it with: python
programs/scipy/10_fitting_distribution_random_numbers.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table marks: the made-up marks of 18 students in 3 subjects, with the hours each
# studied and their height.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("marks")
table.show_first_rows(3)

# ---- Step 2: Fit a distribution to numbers
# This finds the normal curve that fits the marks best. It gives back a distribution, so you can ask it
# questions.
# SciPy job: fitting a distribution by maximum likelihood (fit).
marks = table.get_column("marks")
fitted = marks.fit_distribution("normal")

# ---- Step 3: Draw the fitted curve over a histogram
# fit_distribution() after a histogram draws the curve that fits best over the bars.
# SciPy job: fitting a distribution by maximum likelihood, for the chart.
chart = sdata.chart(table)
chart.draw_histogram(x="marks", show="density")
chart.fit_distribution("normal")
chart.save("marks_normal.png")

# ---- Step 4: Check the shape with Q-Q dots
# When the values follow the normal curve, the dots lie on the straight line. Dots that bend away at the ends
# mean long or short tails.
# SciPy job: a normal Q-Q plot (probplot).
chart = sdata.chart(table)
chart.draw_qq_dots("marks")
chart.save("marks_qq.png")

# ---- Step 5: Which distribution fits best
# This fits several distributions to the marks and puts the one with the smallest AIC first. A difference in
# AIC below 2, as between the first two here, is too small to choose between them.
# SciPy job: fitting several distributions by maximum likelihood (fit).
table.compare_distributions_for("marks")

# ---- Step 6: Random numbers from a distribution
# Five made-up marks drawn from the fitted curve. with_seed=1 gives the same numbers every time.
# SciPy job: random numbers from a distribution (rvs).
made_up = fitted.make_random_numbers(how_many=5, with_seed=1)
made_up.show()

# ---- Step 7: The distribution of the best mark
# What is the best mark of 18 students likely to be? The order statistic with rank 18 out of 18 is the highest
# of 18 values.
# SciPy job: the distribution of an order statistic (order_statistic).
best = fitted.take_function("order statistic", rank=18, out_of=18)
best.find_average()

# ---- Step 8: Find the parameter that gives a chance
# Which degrees of freedom put 97.5 % of the t distribution below 2.1? The one parameter you leave out is the
# one found.
# SciPy job: solving for a parameter of a distribution.
sdata.find_parameter_that_gives("t", chance_below=0.975, at_value=2.1)


# ---- What you learned
# You can fit a distribution, draw it over a histogram, check the shape with Q-Q dots, compare distributions,
# make random numbers, find the distribution of the best value, and find a parameter that gives a chance.
