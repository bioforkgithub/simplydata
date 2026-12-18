"""Understanding 100 Packages, chapter 14: simplydata and R: Bayesian answers
Program 1 of 2: Bayes factors for the everyday tests

What these R packages are for: These R packages give Bayesian answers: instead of a p-value, how much more the
data support one idea than another, and a range where the true value probably lies, with the prior written
out.

What this program does: It gives Bayes factors and credible intervals for the everyday tests: two averages,
before and after, one average, counts and a correlation.

Read it from the first line to the last. Each step says in plain words what it does and which R job it is. You
do not need to know R to read it. Run it with: python programs/r_bayesian/01_bayes_factors_everyday_tests.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table clinic: 200 made-up patients in two hospital wards, with their blood tests,
# pain scores and infections.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("clinic")
table.show_first_rows(3)

# ---- Step 2: A Bayes factor for two averages
# Instead of a p-value, the Bayes factor says how many times better the data fit a difference between the
# wards than no difference.
# R (BayesFactor) job: the Bayes factor of a t-test (ttestBF).
table.compare_averages_of("crp", for_each_group_in="ward", test_method="bayesian")

# ---- Step 3: A Bayes factor for before and after
# The same idea for the pain of each patient in week 0 and week 4.
# R (BayesFactor) job: the Bayes factor of a paired t-test (ttestBF with paired).
table.compare_before_and_after("pain_week_0", "pain_week_4", test_method="bayesian")

# ---- Step 4: A Bayes factor for one average and a number
# Is the average CRP different from 5? The answer comes with a credible interval.
# R (BayesFactor) job: the Bayes factor of a one-sample t-test (ttestBF).
table.compare_average_to("crp", 5, test_method="bayesian")

# ---- Step 5: A Bayes factor for a table of counts
# Do infections depend on the ward? The Bayes factor weighs "they depend" against "they do not".
# R (BayesFactor) job: the Bayes factor of a table of counts (contingencyTableBF).
table.compare_counts_of("infected", for_each_group_in="ward", test_method="bayesian")

# ---- Step 6: A Bayes factor for a correlation
# How strongly do CRP and procalcitonin go together, and how much do the data support a correlation at all?
# R (BayesFactor) job: the Bayes factor of a correlation (correlationBF).
table.find_correlation_between("crp", "procalcitonin", test_method="bayesian")


# ---- What you learned
# You can add test_method="bayesian" to the everyday tests and read a Bayes factor and a credible interval
# instead of a p-value.
