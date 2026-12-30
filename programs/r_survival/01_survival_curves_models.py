"""Understanding 103 Packages, chapter 17: simplydata and R: Survival and competing risks
Program 1 of 2: Survival curves and models

What these R packages are for: These R packages follow people over time until something happens, compare
groups, allow for other columns, and handle a second kind of event that stops the first (competing risks).

What this program does: It finds survival with age allowed for, a life table and the average time alive, fits
survival models, checks the Cox model, and reads a table from an R package.

Read it from the first line to the last. Each step says in plain words what it does and which R job it is. You
do not need to know R to read it. Run it with: python programs/r_survival/01_survival_curves_models.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table trial: made-up patients on a new medicine or usual care, the days each was
# followed, and whether they died.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("trial")
table.show_first_rows(3)

# ---- Step 2: Survival with age allowed for
# The groups may differ in age. allowing_for= gives the survival each group would have if both had the ages of
# all patients, here after 365 days.
# R (survival, adjustedCurves, riskRegression) job: adjusted survival curves (adjustedsurv).
adjusted = table.find_survival_over_time(time="days", event="died", for_each_group_in="treatment",
                                         allowing_for=["age"], at_time_points=[365])
adjusted.show()

# ---- Step 3: Draw the adjusted survival curves
# The same curves with age allowed for, one line for each treatment.
# R (survival, adjustedCurves, riskRegression) job: adjusted survival curves, for the chart (adjustedsurv).
chart = sdata.chart(table)
chart.draw_survival_curves(time="days", event="died", colour="treatment", allowing_for=["age"])
chart.save("adjusted_survival.png")

# ---- Step 4: A life table
# A life table counts the patients alive, dying and leaving in each year, instead of at each death.
# R (KMsurv) job: the life table (lifetab).
table.find_survival_over_time(time="days", event="died", for_each_group_in="treatment", test_method="life table",
                              at_time_points=[0, 365, 730])

# ---- Step 5: The average time alive up to a day
# average_time_up_to=700 gives the average number of days lived in the first 700 days, the restricted mean.
# R (survival) job: the restricted mean survival time (survfit with rmean).
table.find_survival_over_time(time="days", event="died", for_each_group_in="treatment", average_time_up_to=700)

# ---- Step 6: Compare the average time alive
# This compares the restricted means of the two treatments: how many days more, on average, in the first 700
# days.
# R (survRM2) job: comparing restricted mean survival times (rmst2).
table.compare_survival(time="days", event="died", for_each_group_in="treatment", average_time_up_to=700)

# ---- Step 7: A survival model with a named shape
# distribution="weibull" says how the risk changes over time, so the model can also tell the time to death
# directly.
# R (survival) job: parametric survival models (survreg).
table.explain_survival(time="days", event="died", using=["age"], distribution="weibull")

# ---- Step 8: Check the Cox model
# The Cox model gives hazard ratios. R adds a note when a hazard ratio seems to change over time, and
# Harrell's C: how often the model ranks two patients the right way.
# R (survival) job: the proportional-hazards check and the concordance (cox.zph, concordance).
table.explain_survival(time="days", event="died", using=["treatment", "age"])

# ---- Step 9: A practice table from an R package
# R packages come with tables of their own. from_r_package= reads one from the installed package; nothing is
# downloaded.
# R (survival) job: reading a table that comes with an R package (data).
lung = sdata.get_example("lung", from_r_package="survival")
lung.show_first_rows(3)


# ---- What you learned
# You can find and draw adjusted survival, make a life table, find and compare the restricted mean, fit a
# survival model with a named shape, check a Cox model, and read practice tables from R packages.
