"""Understanding 103 Packages, chapter 13: simplydata and R: More kinds of models, lines and dose-response
Program 2 of 3: Choosing columns and checking a model

What these R packages are for: These R packages fit the models Python does not have, or does not fit the way R
does: counts with many zeros, shares, percentiles, smooth curves, the lasso, lines for comparing two methods,
lines that bend and dose-response curves.

What this program does: It chooses the columns that help, checks a model on left-out rows and checks its
columns, and fits models when some cells are empty.

Read it from the first line to the last. Each step says in plain words what it does and which R job it is. You
do not need to know R to read it. Run it with: python
programs/r_more_models/02_choosing_columns_checking_model.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table school: 180 made-up pupils in 12 schools, with their hours of study, sleep,
# marks and days away from school.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("school")
table.show_first_rows(3)

# ---- Step 2: Which columns help to predict
# The lasso keeps the columns that help to predict marks and shrinks the others to 0.
# R (glmnet) job: the lasso with cross-validation (cv.glmnet).
table.find_columns_that_predict("marks", using=["hours", "sleep", "days_absent"])

# ---- Step 3: Choose columns step by step
# Starting from every column, each step takes out the column that lowers the AIC most, until no step lowers
# it. The printout warns that the p-values after such a search are too small.
# R (stats) job: stepwise selection by AIC (step).
table.find_columns_that_predict("marks", using=["hours", "sleep", "days_absent"], test_method="step by step")

# ---- Step 4: Check a model on rows it did not see
# The rows are split into 10 parts. Each part is predicted by a model fitted to the other nine.
# R (boot) job: 10-fold cross-validation (cv.glm).
table.compare_models("marks", using=["hours"], check_on_left_out_rows=True)

# ---- Step 5: Better intervals for a yes-or-no model
# interval_by="profile" works out the interval of each odds ratio from the shape of the likelihood, which
# suits small samples better.
# R job: profile likelihood intervals (confint of glm).
table.explain("passed", using=["hours"], outcome="yes or no", interval_by="profile")

# ---- Step 6: One test for each column
# table_of_tests="type 2" adds an ANOVA table: one test for each column, with the other column allowed for.
# R (car) job: type 2 ANOVA tables (Anova).
table.explain("marks", using=["class", "breakfast"], table_of_tests="type 2")

# ---- Step 7: Are the columns too much alike
# The pictures check the model, and each column gets a variance inflation factor. A big one means the column
# is closely linked with the others.
# R (car) job: variance inflation factors (vif).
checks = table.check_model_of("marks", using=["hours", "sleep", "days_absent"])
checks.save("column_checks.png")

# ---- Step 8: The best power for a model
# using= finds the power of the marks that makes the leftovers of the model closest to a bell shape.
# R (car) job: the Box-Cox power of a model (powerTransform).
table.find_best_power_of("marks", using=["breakfast"])

# ---- Step 9: A model when some cells are empty
# Some pupils have no sleep value. Multiple imputation fills them in many times and puts the models together.
# R (mice) job: multiple imputation and pooling (mice, pool).
# +-------------------------------------------------------------------------------------------------------+
# | These numbers can differ in the second or third digit from one computer to another: the maths library |
# | picks its routines for the processor, and another NumPy version can fill in the empty cells a little  |
# | differently. The book's numbers come from its rebuild on GitHub, always with the same system, Python  |
# | version and setting of that library.                                                                  |
# +-------------------------------------------------------------------------------------------------------+
table.explain("marks", using=["hours", "sleep"], empty_cells="multiple imputation")

# ---- Step 10: A correlation when some cells are empty
# The same idea for a correlation: the empty sleep values are filled in many times and the answers pooled.
# R (mice, miceadds) job: pooled correlations after imputation (micombine.cor).
table.find_correlation_between("sleep", "marks", empty_cells="multiple imputation")


# ---- What you learned
# You can let the lasso choose columns, check a model on rows it did not see, get better intervals and an
# ANOVA table, check the columns, find the best power, and work with empty cells by multiple imputation.
