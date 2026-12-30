"""Understanding 103 Packages, chapter 13: simplydata and R: More kinds of models, lines and dose-response
Program 1 of 3: Counts with many zeros, shares and percentiles

What these R packages are for: These R packages fit the models Python does not have, or does not fit the way R
does: counts with many zeros, shares, percentiles, smooth curves, the lasso, lines for comparing two methods,
lines that bend and dose-response curves.

What this program does: It explains counts with many zeros, a choice between groups, a share, the high values
of a column, and curves, including one that repeats every year.

Read it from the first line to the last. Each step says in plain words what it does and which R job it is. You
do not need to know R to read it. Run it with: python programs/r_more_models/01_counts_many_zeros_shares.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table meadow: 30 made-up plots in three fields, some grazed, with the number of each
# kind of plant.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("meadow")
table.show_first_rows(3)

# ---- Step 2: Counts with many zeros
# Six of the 30 plots have no thistle. This model has a part for the extra zeros and a part for the counts,
# which vary more than a plain count model allows. Six zeros are not many: outcome="counts that vary a lot",
# without the extra part, fits about as well (AIC 165).
# R (pscl) job: the zero-inflated negative binomial model (zeroinfl).
table.explain("thistle", using=["grazed", "nettle"], outcome="counts with many zeros that vary a lot")

# ---- Step 3: Counts in two steps
# First: is there any thistle at all? Then, if there is: how many? Each step gets its own effects.
# R (pscl) job: the hurdle model (hurdle).
table.explain("thistle", using=["grazed", "nettle"], outcome="counts in two steps")

# ---- Step 4: Choose the columns of the zero part
# zero_part_using= says which columns explain the extra zeros; here only grazing.
# R (pscl) job: the zero part of a zero-inflated model (zeroinfl with a second formula).
table.explain("thistle", using=["grazed", "nettle"], outcome="counts with many zeros", zero_part_using=["grazed"])

# ---- Step 5: Standard errors that ask less of the model
# robust_errors=True keeps the effects and only changes their standard errors, so they hold even when the
# spread is not what the model expects. The clover counts vary more than a Poisson model allows, so the
# intervals become wider.
# R (sandwich) job: robust standard errors (vcovHC).
table.explain("clover", using=["grazed"], outcome="counts", robust_errors=True)

# ---- Step 6: Which field is a plot in
# The answer is one of three fields. Each field is compared with the first: an odds ratio says how the odds of
# that field, rather than the first, change with one more clover or one more nettle.
# R (nnet) job: the multinomial model (multinom).
table.explain("field", using=["clover", "nettle"], outcome="groups")

# ---- Step 7: A share between 0 and 1
# This works out the share of clover among four plants, then explains that share. Beta regression is made for
# numbers between 0 and 1.
# R (betareg) job: beta regression (betareg).
table.add_column("clover_share", "clover / (clover + daisy + buttercup + dandelion)")
table.explain("clover_share", using=["grazed"], outcome="shares")

# ---- Step 8: A line for the top of the values
# for_percentile=90 fits the line that 90 % of the clover counts lie below, instead of the average. Only about
# 3 of the 30 plots lie above it, so the line is not sure, and R's note says that its errors may be
# unreliable.
# R (quantreg) job: quantile regression (rq).
table.explain("clover", using=["nettle"], for_percentile=90)

# ---- Step 9: Let a column follow a curve
# curve_for= lets the model follow a smooth curve of daisy instead of a straight line. The data decide how
# much it bends. Here it does not bend at all: 1.00 effective degrees of freedom is a straight line.
# R (mgcv) job: a generalised additive model (gam).
table.explain("clover", using=["daisy"], curve_for="daisy")

# ---- Step 10: A curve that joins its end to its start
# A second, made-up practice table has the temperature of each month in three cities, all put on one curve
# here. repeats_every=12 makes December join January.
# R (mgcv) job: a cyclic smooth curve (gam with a cyclic spline).
weather = sdata.get_example("weather")
weather.explain("temperature", using=["month_number"], curve_for="month_number", repeats_every=12)


# ---- What you learned
# You can choose a model for counts with many zeros, for groups and for shares, use robust standard errors,
# fit a line for a percentile, and let a column follow a curve, also one that repeats.
