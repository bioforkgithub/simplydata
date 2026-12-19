"""Understanding 102 Packages, chapter 9: simplydata and statsmodels (with patsy)
Program 4 of 6: Survival: how long until something happens

What statsmodels is for: statsmodels fits statistical models: it explains one column by others and says how
sure it is. It also has survival curves, risks and rates, time series and sample sizes. patsy, which comes
with statsmodels, turns a short formula into the columns a model needs.

What this program does: It follows patients until they die or the study ends: survival curves, survival at
chosen times, the comparison of groups, also within age groups, and the columns that go with a higher risk.

Read it from the first line to the last. Each step says in plain words what it does and which statsmodels job
it is. You do not need to know statsmodels to read it. Run it with: python
programs/statsmodels/04_survival_long_until_something.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table trial: made-up patients on a new medicine or usual care, the days each was
# followed, and whether they died.
# statsmodels job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("trial")
table.show_first_rows(3)

# ---- Step 2: Survival curves
# This gives the share of patients still alive over time, in each group, with the median time.
# statsmodels job: the Kaplan-Meier estimate (SurvfuncRight).
table.find_survival_over_time(time="days", event="died", for_each_group_in="treatment")

# ---- Step 3: Survival at chosen times
# at_time_points= gives the share still alive after one year and after two years.
# statsmodels job: reading the Kaplan-Meier curve at chosen times.
table.find_survival_over_time(time="days", event="died", for_each_group_in="treatment", at_time_points=[365, 730])

# ---- Step 4: Compare survival between groups
# Do patients on the new medicine live longer? The log-rank test compares the two curves.
# statsmodels job: the log-rank test (survdiff).
table.compare_survival(time="days", event="died", for_each_group_in="treatment")

# ---- Step 5: Compare survival within age groups
# Older patients die sooner. This first sorts the patients into two age groups, then compares the treatments
# inside each age group.
# statsmodels job: the stratified log-rank test (survdiff with strata).
table.add_group_column("age_group", from_column="age", cut_at=[70], names=["up to 70", "over 70"])
table.compare_survival(time="days", event="died", for_each_group_in="treatment", allowing_for="age_group")

# ---- Step 6: Which columns go with a higher risk
# The Cox model gives a hazard ratio for each column: above 1 means a higher risk of dying at any moment.
# statsmodels job: the Cox proportional hazards model (PHReg).
table.explain_survival(time="days", event="died", using=["treatment", "age"])


# ---- What you learned
# You can find survival curves and the survival at chosen times, compare groups, also within other groups, and
# find which columns go with a higher risk.
