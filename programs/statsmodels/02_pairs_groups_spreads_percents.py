"""Understanding 103 Packages, chapter 9: simplydata and statsmodels (with patsy)
Program 2 of 6: Pairs of groups, spreads, percents and distributions

What statsmodels is for: statsmodels fits statistical models: it explains one column by others and says how
sure it is. It also has survival curves, risks and rates, time series and sample sizes. patsy, which comes
with statsmodels, turns a short formula into the columns a model needs.

What this program does: It compares every pair of groups, the spreads of groups and a percent with a number,
fits a distribution to a column, and finds likely values for readings below a limit.

Read it from the first line to the last. Each step says in plain words what it does and which statsmodels job
it is. You do not need to know statsmodels to read it. Run it with: python
programs/statsmodels/02_pairs_groups_spreads_percents.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table school: 180 made-up pupils in 12 schools, with their homework, sleep, marks
# and days away from school.
# statsmodels job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("school")
table.show_first_rows(3)

# ---- Step 2: Compare every pair of groups
# The pupils are in three classes: red, blue and green. This compares every pair of classes and corrects the
# p-values for making three comparisons.
# statsmodels job: comparing every pair of groups, with a correction for many tests (multipletests).
table.compare_each_pair_of("marks", for_each_group_in="class")

# ---- Step 3: Compare the spreads of groups
# Do the marks spread out more in one class than in another? This tests the spreads, not the averages.
# statsmodels job: Levene's test of equal spreads.
table.compare_spreads_of("marks", for_each_group_in="class")

# ---- Step 4: Compare a percent with a number
# Did really more or fewer than half of the pupils pass? The test counts each pupil on its own. Pupils of one
# school are alike, so the true interval is wider than the printed one.
# SciPy job: the exact binomial test (binomtest).
table.compare_percent_to("passed", value="yes", percent=50)

# ---- Step 5: Fit a distribution to a column
# This fits a gamma distribution to the hours of homework. The fit is a distribution, so you can ask it
# chances, here the chance of more than 8 hours.
# statsmodels job: fitting a distribution by maximum likelihood.
fit = table.fit_distribution_to("hours", "gamma")
fit.find_chance_that_value(is_above=8)

# ---- Step 6: Values reported only as below a limit
# A lab writes the detection limit when a reading is too small to measure, and this small made-up table marks
# those rows. The word reads likely values from a line through the measured ones. They are good for averages
# and spreads, not one by one: two of the three values marked below 1.0 come out above it.
# statsmodels job: regression on order statistics (ROS).
lab = sdata.table({"arsenic": [1.0, 1.0, 2.0, 3.1, 2.0, 5.2, 7.4, 1.0, 9.9, 4.3],
                   "below_limit": [True, True, True, False, True, False, False, True, False, False]})
likely = lab.find_likely_values_below_limit_of("arsenic", flagged_in="below_limit")
likely.show()

# ---- Step 7: Tiles that show two columns of kinds
# Each class is a column of tiles, as wide as its share of the pupils. Inside it, the tiles are as tall as the
# shares of pupils who passed and failed.
# statsmodels job: a mosaic plot (mosaic).
tiles = table.start_chart()
tiles.draw_share_tiles(x="class", colour="passed")
tiles.save("share_tiles.png")


# ---- What you learned
# You can compare every pair of groups, compare spreads, compare a percent with a number, fit a distribution
# to a column, and find likely values for readings below a detection limit.
