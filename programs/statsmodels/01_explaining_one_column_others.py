"""Understanding 103 Packages, chapter 9: simplydata and statsmodels (with patsy)
Program 1 of 6: Explaining one column by others

What statsmodels is for: statsmodels fits statistical models: it explains one column by others and says how
sure it is. It also has survival curves, risks and rates, time series and sample sizes. patsy, which comes
with statsmodels, turns a short formula into the columns a model needs.

What this program does: It explains one column by others with a model, adds the values the model expects,
checks the model, finds the rows that pull it, and compares two models.

Read it from the first line to the last. Each step says in plain words what it does and which statsmodels job
it is. You do not need to know statsmodels to read it. Run it with: python
programs/statsmodels/01_explaining_one_column_others.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table school: 180 made-up pupils in 12 schools, with their homework, sleep, marks
# and days away from school.
# statsmodels job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("school")
table.show_first_rows(3)

# ---- Step 2: Explain one column by others
# explain() fits a model: the marks are explained by the hours of homework and by breakfast. Each effect says
# how much higher or lower the marks are on average, with its interval and p-value. It does not show that
# homework or breakfast causes the difference.
# statsmodels job: a linear model by least squares (OLS), from a formula made by patsy.
table.explain("marks", using=["hours", "breakfast"])

# ---- Step 3: Add the marks the model expects
# This adds a column with the mark the model expects for each pupil, from their hours and breakfast.
# statsmodels job: the fitted values of a linear model (OLS).
table.add_predicted_column("marks", using=["hours", "breakfast"])
table.show_first_rows(3)

# ---- Step 4: Check the model
# A model rests on a few rules: the leftovers are bell-shaped and have the same spread everywhere, and the
# rows do not depend on each other. The four pictures check the first two. The third is not met here, because
# pupils share schools; chapter 12 has models for that.
# statsmodels job: the residuals and their checks (OLS influence).
checks = table.check_model_of("marks", using=["hours", "breakfast"])
checks.save("model_checks.png")

# ---- Step 5: The rows that pull the model most
# Some pupils change the model more than others. This shows the rows that would move the effects most if they
# were left out.
# statsmodels job: Cook's distance (OLSInfluence).
table.show_rows_that_pull_model("marks", using=["hours", "breakfast"])

# ---- Step 6: Compare a smaller and a bigger model
# Does breakfast add anything once the hours are in the model? The test compares the model with hours only
# against the model with both.
# statsmodels job: an F test of two nested models (anova_lm).
table.compare_models("marks", using=["hours"], against=["hours", "breakfast"])


# ---- What you learned
# You can explain a column by others, add the predicted values, check the model, see the rows that pull it
# most, and compare a smaller model with a bigger one.
