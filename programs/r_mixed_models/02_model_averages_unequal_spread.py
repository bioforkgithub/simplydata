"""Understanding 103 Packages, chapter 12: simplydata and R: Mixed models and model averages
Program 2 of 2: Model averages, unequal spread and rows in time order

What these R packages are for: These R packages fit models for data in groups, such as pupils in classes in
schools, or the same person measured many times, and give the average of each group after the other columns
are allowed for.

What this program does: It finds the average of each class with other columns allowed for, and fits models
where the spread changes or neighbouring rows are alike.

Read it from the first line to the last. Each step says in plain words what it does and which R job it is. You
do not need to know R to read it. Run it with: python
programs/r_mixed_models/02_model_averages_unequal_spread.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table school: 180 made-up pupils in 12 schools, with their hours of study, sleep,
# marks and days away from school.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("school")
table.show_first_rows(3)

# ---- Step 2: The average of each class, other columns allowed for
# Classes differ in hours of study too. This gives the average mark each class would have with the same hours,
# and compares every pair of classes.
# R (emmeans) job: estimated marginal means and their pairs (emmeans, pairs).
table.find_model_averages_of("marks", for_each_group_in="class", using=["hours", "class"])

# ---- Step 3: Each class against the first
# comparing="each with the first" compares each class only with the first one, so there are fewer tests. Blue
# and green have p = 0.048 here and p = 0.065 in the step before. So choose the comparisons before you see the
# numbers.
# R (emmeans) job: comparisons against a control group (emmeans contrasts).
table.find_model_averages_of("marks", for_each_group_in="class", using=["hours", "class"], comparing="each with the first")

# ---- Step 4: Classes compared within breakfast groups
# The effect of the class may depend on breakfast. This compares the classes separately for pupils with and
# without breakfast.
# R (emmeans) job: model averages within each level of another column (emmeans by=).
table.find_model_averages_of("marks", for_each_group_in="class", using=["class * breakfast"], within_each_group_in="breakfast")

# ---- Step 5: Averages along a range of hours
# over_range_of= gives the expected mark at several numbers of study hours, with breakfast held even.
# R (emmeans) job: model averages at chosen values of a number column (emmeans at=).
table.find_model_averages_of("marks", over_range_of="hours", using=["hours", "breakfast"])

# ---- Step 6: Some schools spread more than others
# spread_changes_with= lets the marks in each school have their own spread, instead of one spread for all.
# R (nlme) job: generalised least squares with a spread for each group (gls with varIdent).
# +----------------------------------------------------------------------------------------------------------+
# | These numbers can differ in the second or third digit from one computer to another, because the maths    |
# | library picks its routines for the processor. The book's numbers come from its rebuild on GitHub, always |
# | with the same system, Python version and setting of that library.                                        |
# +----------------------------------------------------------------------------------------------------------+
table.explain("marks", using=["hours"], spread_changes_with="school")

# ---- Step 7: Months next to each other are alike
# A second, made-up practice table has the visitors of a museum. A month is like the month before it, and the
# model allows for that: here neighbours have a correlation of 0.80, partly from the season. Without it the
# interval of the growth would be too narrow.
# R (nlme) job: generalised least squares with neighbours alike (gls with corAR1).
museums = sdata.get_example("visitors")
harbour = museums.make_copy()
harbour.keep_rows_where("museum", is_equal_to="Harbour Museum")
harbour.add_row_number_column("month_number")
harbour.explain("visitors", using=["month_number"], neighbours_alike_in_order_of="month_number")

# ---- Step 8: Neighbours alike inside each group
# Now both museums are in one model: each has its own level, and the months next to each other are alike
# inside each museum. Two museums are few for such a model; in a real study use more groups.
# R (nlme) job: a mixed model with AR(1) inside each group (lme with corAR1).
museums.add_row_number_column("month_number", for_each_group_in="museum")
museums.explain("visitors", using=["month_number"], grouped_by="museum",
                neighbours_alike_in_order_of="month_number")

# ---- Step 9: Kenward-Roger: adjusted errors as well
# p_value_by="kenward-roger" also gives t-tests for few schools, and it adjusts the standard errors as well as
# the degrees of freedom (Kenward and Roger 1997). It needs the REML fit, which explain() uses.
# R (lmerTest, pbkrtest) job: t-tests with Kenward-Roger degrees of freedom and standard errors (lmerTest with
# pbkrtest).
table.explain("marks", using=["hours", "breakfast"], grouped_by="school", p_value_by="kenward-roger")

# ---- Step 10: A less strict correction
# test_method="huynh-feldt" corrects the degrees of freedom with Huynh and Feldt's epsilon instead of
# Greenhouse and Geisser's. It is never below Greenhouse-Geisser's, so it corrects less. The pain scores of
# the made-up clinic table go into one column again, as in the first program.
# R (afex) job: the repeated-measures ANOVA with the Huynh-Feldt correction (anova(correction = "HF")).
patients = sdata.get_example("clinic")
patients.gather_into_rows(["pain_week_0", "pain_week_4", "pain_week_8"], names_to="week", values_to="pain")
patients.compare_averages_of("pain", for_each_group_in="week", matched_by="patient", test_method="huynh-feldt")


# ---- What you learned
# You can find model averages and compare them in pairs, against the first group or within other groups,
# follow them along a number column, and allow for unequal spread and for neighbours that are alike.
