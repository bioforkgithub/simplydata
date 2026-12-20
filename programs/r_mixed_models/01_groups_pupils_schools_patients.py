"""Understanding 103 Packages, chapter 12: simplydata and R: Mixed models and model averages
Program 1 of 2: Groups: pupils in schools, patients over time

What these R packages are for: These R packages fit models for data in groups, such as pupils in classes in
schools, or the same person measured many times, and give the average of each group after the other columns
are allowed for.

What this program does: It fits models for pupils in schools, with own slopes, groups inside groups, safer
tests and yes/no and count outcomes, finds each school's level and the schools that pull the model, then
compares the same patients over three weeks.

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
# own_slope_for= lets the effect of homework be a little different in each school. With these data the schools
# hardly differ in slope, and simplydata says the fit is singular.
# R (lme4) job: random slopes (lmer).
table.explain("marks", using=["hours"], grouped_by="school", own_slope_for="hours")

# ---- Step 4: Classes inside schools
# Each school has its own red, blue and green class. A list in grouped_by=, largest group first, gives each
# school and each class inside it its own level.
# R (lme4) job: a mixed model with nested groups (lmer with school/class).
table.explain("marks", using=["hours"], grouped_by=["school", "class"])

# ---- Step 5: Two groupings at the same time
# Every school has a red, a blue and a green class. crossed_with= gives the schools and the class colours each
# their own level.
# R (lme4) job: a mixed model with crossed groups (lmer).
table.explain("marks", using=["hours"], grouped_by="school", crossed_with="class")

# ---- Step 6: Safer tests with few schools
# With only 12 schools, p_value_by="satterthwaite" gives t-tests whose degrees of freedom allow for the number
# of schools.
# R (lmerTest) job: t-tests with Satterthwaite degrees of freedom (lmerTest).
table.explain("marks", using=["hours", "breakfast"], grouped_by="school", p_value_by="satterthwaite")

# ---- Step 7: Kenward-Roger: adjusted errors as well
# p_value_by="kenward-roger" also gives t-tests for few schools, and it adjusts the standard errors as well as
# the degrees of freedom (Kenward and Roger 1997). It needs the REML fit, which explain() uses.
# R (lmerTest, pbkrtest) job: t-tests with Kenward-Roger degrees of freedom and standard errors (lmerTest with
# pbkrtest).
table.explain("marks", using=["hours", "breakfast"], grouped_by="school", p_value_by="kenward-roger")

# ---- Step 8: Does breakfast help?
# compare_models fits the two mixed models again by maximum likelihood and compares them with a
# likelihood-ratio test.
# R (lme4) job: two mixed models compared (anova of two lmer fits).
table.compare_models("marks", using=["hours"], against=["hours", "breakfast"], grouped_by="school")

# ---- Step 9: Passing or not, pupils in schools
# outcome="yes or no" with grouped_by= gives a logistic mixed model: odds ratios within a typical school.
# R (lme4, performance) job: a logistic mixed model (glmer, family = binomial).
table.explain("passed", using=["hours"], outcome="yes or no", grouped_by="school")

# ---- Step 10: Days away from school
# outcome="counts" with grouped_by= gives a Poisson mixed model: rate ratios within a typical school.
# R (lme4) job: a Poisson mixed model (glmer, family = poisson).
table.explain("days_absent", using=["hours"], outcome="counts", grouped_by="school")

# ---- Step 11: The level of each school
# This gives each school's own level: how far above or below the average school it lies, with an interval.
# R (lme4) job: the levels of each group (ranef, coef).
table.find_group_levels_of("marks", using=["hours"], grouped_by="school")

# ---- Step 12: Schools that pull the model
# Each school is left out in turn and the model fitted again. The schools that move it most are shown first.
# R (lme4) job: the influence of each group (influence, cooks.distance).
table.show_rows_that_pull_model("marks", using=["hours"], grouped_by="school")

# ---- Step 13: The same patients measured three times
# A second practice table has a pain score for each patient in week 0, 4 and 8; first the weeks go into one
# column. The repeated-measures ANOVA compares the weeks within each patient.
# R (afex) job: the repeated-measures ANOVA (aov_ez).
patients = sdata.get_example("clinic")
patients.gather_into_rows(["pain_week_0", "pain_week_4", "pain_week_8"], names_to="week", values_to="pain")
patients.compare_averages_of("pain", for_each_group_in="week", matched_by="patient")

# ---- Step 14: A less strict correction
# test_method="huynh-feldt" corrects the degrees of freedom with Huynh and Feldt's epsilon instead of
# Greenhouse and Geisser's. It is never below Greenhouse-Geisser's, so it corrects less.
# R (afex) job: the repeated-measures ANOVA with the Huynh-Feldt correction (anova(correction = "HF")).
patients.compare_averages_of("pain", for_each_group_in="week", matched_by="patient", test_method="huynh-feldt")

# ---- Step 15: Patients inside wards
# Each patient has three scores, so the rows are not independent. grouped_by= compares the wards with the
# patients as the units.
# R job: the ANOVA of a nested design (aov with an error term).
patients.compare_averages_of("pain", for_each_group_in="ward", grouped_by="patient")

# ---- Step 16: The average change over the weeks
# This model gives the change in pain for patients on average. The rows are sorted by patient and week,
# because scores close in time are more alike.
# R (geepack) job: generalised estimating equations with neighbours in time (geeglm).
patients.sort_by("patient", "week")
patients.explain("pain", using=["week"], grouped_by="patient", effects="for the whole population", within_groups="in time order")

# ---- Step 17: Error bars when the same people are measured again
# Each pupil has a mark in every subject. These bars leave out how much the pupils differ from each other, so
# they show how sure the comparison of the subjects is.
# R (Rmisc) job: within-subject intervals (summarySEwithin).
marks = sdata.get_example("marks")
bars = sdata.chart(marks)
bars.draw_dots(x="subject", y="marks")
bars.draw_error_bars("confidence interval", matched_by="name")
bars.save("within_bars.png")


# ---- What you learned
# You can fit a mixed model, with own slopes, nested or crossed groups, safer tests, model comparisons and
# yes/no or count outcomes, see each group's level and the groups that pull the model, and compare
# measurements of the same people over time.
