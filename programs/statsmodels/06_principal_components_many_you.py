"""Understanding 103 Packages, chapter 9: simplydata and statsmodels (with patsy)
Program 6 of 6: Principal components, and how many you need

What statsmodels is for: statsmodels fits statistical models: it explains one column by others and says how
sure it is. It also has survival curves, risks and rates, time series and sample sizes. patsy, which comes
with statsmodels, turns a short formula into the columns a model needs.

What this program does: It turns many columns into a few principal components, and plans a study: how many it
needs and what chance it has.

Read it from the first line to the last. Each step says in plain words what it does and which statsmodels job
it is. You do not need to know statsmodels to read it. Run it with: python
programs/statsmodels/06_principal_components_many_you.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table meadow: 30 made-up plots in three fields, with the count of 10 kinds of plants
# in each plot.
# statsmodels job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("meadow")
table.show_first_rows(3)

# ---- Step 2: Add principal components
# Ten plant counts are many columns to look at. The first two principal components put a little less than half
# of their spread (45.1 %) into two new columns, PC1 and PC2.
# statsmodels job: principal component analysis (PCA).
plants = ["clover", "daisy", "buttercup", "dandelion", "nettle", "thistle", "moss", "fern", "orchid", "yarrow"]
table.add_principal_components(columns=plants, how_many=2)
table.show_first_rows(3)

# ---- Step 3: How much each component holds
# This gives one row for each component, with the share of the spread it holds. The full answer also has the
# weight of each plant.
# statsmodels job: principal component analysis (PCA).
parts = table.find_principal_components_of(columns=plants)
parts.keep_columns("component", "spread explained (%)", "cumulative (%)")
parts.show()

# ---- Step 4: How many do I need
# Before a study: how many in each group are needed to find a medium difference (an effect size of 0.5)?
# statsmodels job: the sample size for a t-test (TTestIndPower).
sdata.find_how_many_needed(effect_size=0.5)

# ---- Step 5: The chance of finding a difference
# With only 30 in each group, what chance does the study have to find that difference?
# statsmodels job: the power of a t-test (TTestIndPower).
sdata.find_chance_of_finding(effect_size=0.5, values_per_group=30)


# ---- What you learned
# You can add principal components and see what each holds, find how many a study needs, and find its chance
# of finding a difference.
