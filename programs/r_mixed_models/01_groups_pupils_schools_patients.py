"""Understanding 99 Packages, chapter 12: simplydata and R: Mixed models and model averages
Program 1 of 2: Groups: pupils in schools, patients over time

What these R packages are for: These R packages fit models for data in groups, such as pupils in classes in
schools, or the same person measured many times, and give the average of each group after the other columns
are allowed for.

What this program does: It fits models for pupils in schools, finds each school's level and the schools that
pull the model, then compares the same patients over three weeks.

Read it from the first line to the last. Each step says in plain words what it does and which R job it is. You
do not need to know R to read it. Run it with: python
programs/r_mixed_models/01_groups_pupils_schools_patients.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table school: 180 pupils in 12 schools, with their homework, sleep, marks and days
# away from school.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("school")
table.show_first_rows(3)

# ---- Step 2: A model for pupils in schools
# Pupils of the same school are alike, so grouped_by= gives each school its own starting level. R adds two R
# squared values: one for hours alone, one for hours and the schools together.
# R (lme4, performance) job: a mixed model with Nakagawa's R squared (lmer, r2_nakagawa).
table.explain("marks", using=["hours"], grouped_by="school")

# ---- Step 3: Each school with its own slope
# own_slope_for= lets the effect of homework be a little different in each school. The tests use degrees of
# freedom made for mixed models.
# R (lme4, lmerTest, pbkrtest) job: random slopes and their tests (lmer, lmerTest).
table.explain("marks", using=["hours"], grouped_by="school", own_slope_for="hours")

# ---- Step 4: Two groupings at the same time
# Every school has a red, a blue and a green class. crossed_with= gives the schools and the class colours each
# their own level.
# R (lme4) job: a mixed model with crossed groups (lmer).
table.explain("marks", using=["hours"], grouped_by="school", crossed_with="class")

# ---- Step 5: The level of each school
# This gives each school's own level: how far above or below the average school it lies, with an interval.
# R (lme4) job: the levels of each group (ranef, coef).
table.find_group_levels_of("marks", using=["hours"], grouped_by="school")

# ---- Step 6: Schools that pull the model
# Each school is left out in turn and the model fitted again. The schools that move it most are shown first.
# R (lme4) job: the influence of each group (influence, cooks.distance).
table.show_rows_that_pull_model("marks", using=["hours"], grouped_by="school")

# ---- Step 7: The same patients measured three times
# A second practice table has a pain score for each patient in week 0, 4 and 8; first the weeks go into one
# column. The repeated-measures ANOVA compares the weeks within each patient.
# R (afex) job: the repeated-measures ANOVA (aov_ez).
patients = sdata.get_example("clinic")
patients.gather_into_rows(["pain_week_0", "pain_week_4", "pain_week_8"], names_to="week", values_to="pain")
patients.compare_averages_of("pain", for_each_group_in="week", matched_by="patient")

# ---- Step 8: Patients inside wards
# Each patient has three scores, so the rows are not independent. grouped_by= compares the wards with the
# patients as the units.
# R job: the ANOVA of a nested design (aov with an error term).
patients.compare_averages_of("pain", for_each_group_in="ward", grouped_by="patient")

# ---- Step 9: The average change over the weeks
# This model gives the change in pain for patients on average. The rows are sorted by patient and week,
# because scores close in time are more alike.
# R (geepack) job: generalised estimating equations with neighbours in time (geeglm).
patients.sort_by("patient", "week")
patients.explain("pain", using=["week"], grouped_by="patient", effects="for the whole population", within_groups="in time order")


# ---- What you learned
# You can fit a mixed model, with own slopes or crossed groups, see each group's level and the groups that
# pull the model, and compare measurements of the same people over time.
