"""Understanding 103 Packages, chapter 8: simplydata and SciPy
Program 9 of 21: Distributions by their names

What SciPy is for: SciPy is a toolbox for science. It has the statistical tests, the named distributions (like
the normal curve), ways to fit lines and curves, to solve equations, to find areas, to filter signals and to
work with grids as matrices or as pictures.

What this program does: It makes distributions by their names and asks them for chances, percentiles, cut-
offs, ranges and summaries.

Read it from the first line to the last. Each step says in plain words what it does and which SciPy job it is.
You do not need to know SciPy to read it. Run it with: python programs/scipy/09_distributions_their_names.py
"""
import simplydata as sdata


# ---- Step 1: Make a distribution
# A distribution describes how values are spread. Here the heights of children are normal, with an average of
# 150 cm and a standard deviation of 6 cm.
# SciPy job: a named distribution (norm).
heights = sdata.distribution("normal", average=150, standard_deviation=6)

# ---- Step 2: Show the parameters
# The parameters are the numbers that fix the distribution.
# SciPy job: the parameters of a distribution.
print(heights.show_parameters())

# ---- Step 3: Show a summary
# The summary gives the average, the median, the spread, the shape and the lowest and highest possible values.
# SciPy job: the summary numbers of a distribution (stats, entropy).
heights.show_summary()

# ---- Step 4: The chance of a range of values
# What share of children are taller than 160 cm?
# SciPy job: the area under the curve above a value (sf).
heights.find_chance_that_value(is_above=160)

# ---- Step 5: The height of the curve
# The density is the height of the curve at a value. It is not a chance: a chance is an area under the curve.
# SciPy job: the density (pdf).
heights.find_density_at(150)

# ---- Step 6: A percentile
# 90 % of children are shorter than this height.
# SciPy job: the percentile (ppf).
heights.find_percentile(90)

# ---- Step 7: A cut-off with a chance above it
# Only 2.5 % of children are taller than this cut-off.
# SciPy job: the value with a chance above it (isf).
heights.find_cut_off(with_chance_above=0.025)

# ---- Step 8: The middle range
# The middle 95 % of children are between these two heights.
# SciPy job: the central interval (interval).
heights.find_middle_range(95)

# ---- Step 9: The average
# Waiting times are often not bell-shaped: most are short and a few are long. A gamma distribution has such a
# long tail on the right. Its average is the shape divided by the rate, here 2 / 0.2.
# SciPy job: the mean of a distribution (mean).
waits = sdata.distribution("gamma", shape=2, rate=0.2)
waits.find_average()

# ---- Step 10: The median
# Half of the waits are shorter than the median. It is below the average, because a few long waits pull the
# average up.
# SciPy job: the median of a distribution (median).
waits.find_median()

# ---- Step 11: The standard deviation
# The standard deviation says how far the waits usually are from the average.
# SciPy job: the standard deviation of a distribution (std).
waits.find_standard_deviation()

# ---- Step 12: The variance
# The variance is the standard deviation squared.
# SciPy job: the variance of a distribution (var).
waits.find_variance()


# ---- What you learned
# You can make a distribution, show its parameters and summary, find chances, densities, percentiles, cut-offs
# and middle ranges, and its average, median, standard deviation and variance.
