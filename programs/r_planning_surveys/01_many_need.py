"""Understanding 103 Packages, chapter 18: simplydata and R: Planning studies, experiments and surveys
Program 1 of 3: How many do I need?

What these R packages are for: These R packages help before and around the data: how many people a study
needs, a design table for an experiment, a randomisation list, and answers from a survey with weights, strata
and clusters.

What this program does: It finds how many people a study needs: for three groups, to show two groups are the
same, for a narrow interval, for a survival study and for a yes-or-no model.

Read it from the first line to the last. Each step says in plain words what it does and which R job it is. You
do not need to know R to read it. Run it with: python programs/r_planning_surveys/01_many_need.py
"""
import simplydata as sdata


# ---- Step 1: How many for three groups
# A study will compare three groups with an ANOVA. For a medium difference (Cohen's f of 0.25) this gives the
# people needed in each group.
# R (pwr) job: sample sizes for ANOVA, chi-square and correlation (pwr.anova.test).
sdata.find_how_many_needed(for_test="compare_averages", groups=3, effect_size=0.25)

# ---- Step 2: How many to show two groups are the same
# Sometimes the aim is to show that two treatments are the same within 5 points. same_within= plans for that.
# R (TOSTER) job: sample sizes for equivalence tests (power_t_TOST).
sdata.find_how_many_needed(same_within=5, spread=10)

# ---- Step 3: How many for a narrow interval
# Instead of a test, plan the width: a percent near 30 % known within an interval 10 points wide.
# R (presize) job: sample sizes for the width of an interval (prec_prop).
sdata.find_how_many_needed(interval_width=10, percents=[30])

# ---- Step 4: How many for a survival study
# for_test="compare_survival" first finds the deaths needed for a hazard ratio of 0.7, then the people, if 30
# % and 40 % of the groups die.
# R (gsDesign, powerSurvEpi) job: sample sizes for survival studies (nEvents).
sdata.find_how_many_needed(for_test="compare_survival", effect_size=0.7, percents=[30, 40])

# ---- Step 5: The same with Freedman's formula
# test_method="freedman" uses another formula for the same question, so you can compare the two answers.
# R (powerSurvEpi) job: Freedman's sample size for survival (ssizeCT.default).
sdata.find_how_many_needed(for_test="compare_survival", effect_size=0.7, percents=[30, 40], test_method="freedman")

# ---- Step 6: How many for a yes-or-no model
# outcome="yes or no" plans a logistic regression: half the people have the outcome, and each standard
# deviation more of the dose multiplies the odds by 1.5. power=0.95 asks for a 95 % chance of finding that.
# R (pwrss) job: sample sizes for logistic regression (power.z.logistic).
sdata.find_how_many_needed(for_test="explain", outcome="yes or no", using=["dose"], percents=[50],
                           effect_size=1.5, power=0.95)


# ---- What you learned
# You can plan the size of a study for many kinds of test, for an interval of a chosen width, for survival and
# for a logistic regression.
