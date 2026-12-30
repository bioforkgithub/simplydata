"""Understanding 103 Packages, chapter 16: simplydata and R: Risks, rates, cause and effect, and combining studies
Program 1 of 2: Rates by age, attributable fractions, and groups made alike

What these R packages are for: These R packages work on the numbers of epidemiology: attributable fractions,
rates standardised by age, groups made alike before they are compared, and many studies combined into one
answer (meta-analysis).

What this program does: It finds death rates as if every county had the same ages, compares observed and
expected deaths and two rates, finds attributable fractions, and compares groups made alike.

Read it from the first line to the last. Each step says in plain words what it does and which R job it is. You
do not need to know R to read it. Run it with: python
programs/r_epidemiology/01_rates_age_attributable_fractions.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table deaths_by_age: made-up deaths and person-years in four counties, by age band.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("deaths_by_age")
table.show_first_rows(3)

# ---- Step 2: Death rates as if every county had the same ages
# One county may have more old people, so more deaths. standard_population= works out each county's rate as if
# its people had the ages of the whole table.
# R (epiR) job: directly standardised rates (epi.directadj).
table.find_rate_of("deaths", time="person_years", for_each_group_in="county", allowing_for="age_band", standard_population="whole table")

# ---- Step 3: Observed deaths against expected deaths
# standard_rates= gives a known death rate for each age band. Each county's deaths are then compared with the
# deaths those rates would give (the SMR).
# R (epiR) job: indirectly standardised rates and the standardised mortality ratio (epi.indirectadj).
table.compare_rates("deaths", time="person_years", for_each_group_in="county", allowing_for="age_band",
                    standard_rates={"0-19": 0.3, "20-39": 1.0, "40-59": 4.0, "60-69": 12.0, "70-79": 30.0,
                                    "80+": 90.0})

# ---- Step 4: Compare two rates from counts
# When you have only the counts: 30 infections in 1100 patient days in one ward, 15 in 1200 in the other. This
# gives the rate ratio and the rate difference.
# R job: comparing two rates from their counts and times (poisson.test).
sdata.compare_rates(events=[30, 15], time=[1100, 1200], names=["ward B", "ward A"])

# ---- Step 5: How many infections go with the ward
# A second, made-up practice table has patients in two wards. The attributable fraction is the share of
# infections in ward B beyond what ward A's risk would give. It would be the ward's doing only if the ward
# were the cause, and here the interval includes 0.
# R (epiR) job: attributable fractions (epi.2by2).
clinic = sdata.get_example("clinic")
clinic.compare_risks("infected", for_each_group_in="ward", against="ward A", show="attributable fractions")

# ---- Step 6: Compare groups made more alike
# A third, made-up practice table has people who did or did not join a job course, and the two groups differ
# in age, schooling and earlier earnings. effect_for="1" gives those who did not join weights that make them
# more like those who did. Look at the balance table before the answer: here the earnings of 1974 (re74) stay
# 0.2 apart, so the groups are not fully alike.
# R (WeightIt, cobalt) job: weighting for balance and checking it (weightit, bal.tab).
jobs = sdata.get_example("job_training")
jobs.compare_balanced_groups_of("re78", for_each_group_in="treat", effect_for="1",
                                allowing_for=["age", "educ", "race", "married", "nodegree", "re74", "re75"])


# ---- What you learned
# You can standardise rates directly and indirectly, compare two rates from counts, find attributable
# fractions, and weight groups so they are more alike, and check it, before you compare them.
