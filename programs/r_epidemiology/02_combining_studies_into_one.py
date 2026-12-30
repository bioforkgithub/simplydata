"""Understanding 103 Packages, chapter 16: simplydata and R: Risks, rates, cause and effect, and combining studies
Program 2 of 2: Combining studies into one answer

What these R packages are for: These R packages work on the numbers of epidemiology: attributable fractions,
rates standardised by age, groups made alike before they are compared, and many studies combined into one
answer (meta-analysis).

What this program does: It combines trials of a vaccine into one answer in several ways, compares groups of
trials, and draws the funnel and forest plots.

Read it from the first line to the last. Each step says in plain words what it does and which R job it is. You
do not need to know R to read it. Run it with: python programs/r_epidemiology/02_combining_studies_into_one.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table bcg: 13 made-up trials of the BCG vaccine against tuberculosis, with the cases
# among the vaccinated and the unvaccinated. The numbers are not real results.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("bcg")
table.show_first_rows(3)

# ---- Step 2: Combine many studies into one answer
# Each row is a made-up trial of the BCG vaccine against TB. This gives each trial's risk ratio and one
# combined risk ratio, with how much the trials differ.
# R (metafor) job: random-effects meta-analysis (rma).
result = table.combine_studies(names="trial", events=["tb_vaccinated", "tb_unvaccinated"],
                               out_of=["vaccinated", "unvaccinated"])
short = result.make_copy()
short.keep_columns("study", "estimate", "estimate 95 % CI low", "estimate 95 % CI high", "weight %")
short.show()

# ---- Step 3: The Mantel-Haenszel way
# test_method="mantel-haenszel" combines the trials with one common effect, weighted by their counts. It takes
# every trial to have the same true effect. These trials differ a lot (I-squared 87 %), so its narrow interval
# is too sure.
# R (metafor) job: the Mantel-Haenszel method (rma.mh).
table.combine_studies(names="trial", events=["tb_vaccinated", "tb_unvaccinated"],
                      out_of=["vaccinated", "unvaccinated"], test_method="mantel-haenszel")

# ---- Step 4: Another kind of interval
# interval_by="normal" uses the plain normal interval for the combined effect instead of the default.
# R (metafor) job: the interval of the combined effect (rma with test=).
table.combine_studies(names="trial", events=["tb_vaccinated", "tb_unvaccinated"],
                      out_of=["vaccinated", "unvaccinated"], interval_by="normal")

# ---- Step 5: Do groups of studies differ
# The trials chose in different ways who got the vaccine: by chance, by turns, or by a system.
# for_each_group_in= combines each group of trials and tests whether the groups differ.
# R (metafor) job: subgroup analysis (rma with a moderator).
table.combine_studies(names="trial", events=["tb_vaccinated", "tb_unvaccinated"],
                      out_of=["vaccinated", "unvaccinated"], for_each_group_in="allocation")

# ---- Step 6: A funnel plot
# Each dot is a trial: its effect across, and small trials at the bottom. Small trials missing on one side can
# mean that some results were never published. Here many dots lie outside the dashed lines, because the trials
# differ by more than chance.
# R (metafor) job: the funnel plot (funnel).
chart = sdata.chart(result)
chart.draw_funnel_plot(x="estimate", y="standard error")
chart.save("funnel_plot.png")

# ---- Step 7: A forest plot
# Each trial is a square with its interval, sized by its weight; the combined effect is a diamond.
# R (metafor) job: the numbers of the forest plot (rma), drawn by matplotlib.
chart = sdata.chart(result)
chart.draw_forest_plot(x="estimate", y="study", size="weight %")
chart.save("forest_plot.png")


# ---- What you learned
# You can combine studies with random effects or Mantel-Haenszel, choose the interval, compare groups of
# studies, and draw funnel and forest plots.
