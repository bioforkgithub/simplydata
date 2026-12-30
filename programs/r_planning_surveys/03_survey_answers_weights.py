"""Understanding 103 Packages, chapter 18: simplydata and R: Planning studies, experiments and surveys
Program 3 of 3: Survey answers with weights

What these R packages are for: These R packages help before and around the data: how many people a study
needs, a design table for an experiment, a randomisation list, and answers from a survey with weights, strata
and clusters.

What this program does: It tells simplydata how a sample of schools was drawn, then counts, averages, totals,
percentiles, percents, tests and a model all use that design.

Read it from the first line to the last. Each step says in plain words what it does and which R job it is. You
do not need to know R to read it. Run it with: python programs/r_planning_surveys/03_survey_answers_weights.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table sampled_schools: 200 made-up schools drawn from the schools of an area by
# type, each with a weight, its scores and its pupils.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("sampled_schools")
table.show_first_rows(3)

# ---- Step 2: Tell simplydata how the sample was drawn
# Each school stands for many schools (weight), the schools were drawn by type (strata), and the number of
# schools of each type is known. The words after this use the design.
# R (survey) job: a survey design (svydesign).
table.use_survey_design(weights="weight", strata="school_type", population_sizes="schools_of_type")

# ---- Step 3: How many schools there are, by award
# With the design, the counts are for all the schools, not only the sampled ones.
# R (survey) job: weighted counts with their standard errors (svytable, svytotal).
table.count_rows(for_each_group_in="award")

# ---- Step 4: The average score of all schools
# The average uses the weights, and its standard error allows for how the sample was drawn.
# R (survey) job: the survey average (svymean).
table.find_average_of("score_2000")

# ---- Step 5: The total number of pupils
# The total of pupils in all the schools of the area, from the sampled schools.
# R (survey) job: the survey total (svytotal).
table.find_total_of("pupils")

# ---- Step 6: The median score
# The median with the weights, with its interval.
# R (survey) job: survey percentiles (svyquantile).
table.find_median_of("score_2000")

# ---- Step 7: The 90th percentile
# The score that 90 % of all schools stay below.
# R (survey) job: survey percentiles (svyquantile).
table.find_percentile_of("score_2000", 90)

# ---- Step 8: The percent of schools that met the target
# This gives the percent of all schools that met their target, with its interval.
# R (survey) job: a survey percent (svyciprop).
table.find_percent_of_rows_where("met_target", is_equal_to="yes")

# ---- Step 9: Compare averages with the design
# Do schools with an award score higher? The test allows for the weights and the strata.
# R (survey) job: the survey t-test (svyttest).
table.compare_averages_of("score_2000", for_each_group_in="award")

# ---- Step 10: Compare counts with the design
# Do the kinds of school differ in how often they got an award? The chi-square test is corrected for the
# design.
# R (survey) job: the survey chi-square test (svychisq).
table.compare_counts_of("award", for_each_group_in="school_type")

# ---- Step 11: A model with the design
# The score explained by the share of pupils learning English and of pupils with free meals, with the design
# allowed for.
# R (survey) job: survey regression (svyglm).
table.explain("score_2000", using=["english_learners", "free_meals"])


# ---- What you learned
# You can set a survey design once and then use the everyday words, which give answers for the whole
# population with the right standard errors.
