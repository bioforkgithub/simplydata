"""Understanding 103 Packages, chapter 9: simplydata and statsmodels (with patsy)
Program 3 of 6: Risks, rates, agreement and many p-values

What statsmodels is for: statsmodels fits statistical models: it explains one column by others and says how
sure it is. It also has survival curves, risks and rates, time series and sample sizes. patsy, which comes
with statsmodels, turns a short formula into the columns a model needs.

What this program does: It compares risks, finds rates, checks a test against the truth and two raters against
each other, adjusts p-values for many tests, and checks the order of values.

Read it from the first line to the last. Each step says in plain words what it does and which statsmodels job
it is. You do not need to know statsmodels to read it. Run it with: python
programs/statsmodels/03_risks_rates_agreement_many.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table clinic: 200 made-up patients in two hospital wards, with their blood tests,
# pain scores and infections.
# statsmodels job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("clinic")
table.show_first_rows(3)

# ---- Step 2: Compare risks between groups
# How much more often do patients in ward B catch an infection than in ward A? The answer gives the risk
# difference and the risk ratio.
# statsmodels job: risks, their difference and their ratio (Table2x2).
table.compare_risks("caught_infection", for_each_group_in="ward", against="ward A")

# ---- Step 3: Compare risks from counts
# When you have only the counts: 20 of 60 people on a new medicine had the event, and 30 of 60 on the usual
# care.
# statsmodels job: risks, their difference and their ratio from counts (Table2x2).
sdata.compare_risks(events=[20, 30], out_of=[60, 60], names=["new", "usual"], against="usual")

# ---- Step 4: A rate per 1000 days
# This gives the infections per 1000 patient days in each ward, with an exact interval.
# statsmodels job: exact intervals of a rate (confint_poisson).
table.find_rate_of("infections", time="patient_days", for_each_group_in="ward")

# ---- Step 5: How well a test finds the truth
# The rapid test says positive or negative; infected says what was really there. This gives the share of
# infections the test finds and the share of the others it clears.
# statsmodels job: sensitivity, specificity and their intervals (proportion_confint).
table.compare_to_truth("rapid_test", truth="infected")

# ---- Step 6: Do two raters agree
# A nurse and a doctor rated each patient as mild, moderate or severe. Cohen's kappa says how much they agree
# beyond what chance would give. It counts mild against moderate as much a miss as mild against severe.
# statsmodels job: Cohen's kappa (cohens_kappa).
table.find_agreement_between("nurse_rating", "doctor_rating")

# ---- Step 7: Adjust p-values for many tests
# This tests the correlation of every pair of four columns, one row per pair. The more tests you run, the more
# likely one looks real by chance, so the adjusted p-values allow for that.
# statsmodels job: adjusting p-values (multipletests).
pairs = table.find_correlation_between("crp", "procalcitonin", "pain_week_0", "patient_days", show="each pair")
pairs.add_adjusted_p_value_column("p_adjusted", test_method="benjamini-hochberg")
pairs.show()

# ---- Step 8: Do the values come in a random order
# Each CRP value is above or below the median. Too few runs on one side means clumps, too many means the
# values flip back and forth.
# statsmodels job: the runs test (runstest_1samp).
table.check_random_order("crp")


# ---- What you learned
# You can compare risks from a table or from counts, find a rate, check a test against the truth, measure how
# two raters agree, adjust p-values for many tests, and check whether values come in a random order.
