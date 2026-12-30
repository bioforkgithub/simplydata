"""Understanding 103 Packages, chapter 18: simplydata and R: Planning studies, experiments and surveys
Program 2 of 3: Planning an experiment

What these R packages are for: These R packages help before and around the data: how many people a study
needs, a design table for an experiment, a randomisation list, and answers from a survey with weights, strata
and clusters.

What this program does: It makes design tables for experiments, in blocks, as a Latin square and as a split
plot, and a randomisation list.

Read it from the first line to the last. Each step says in plain words what it does and which R job it is. You
do not need to know R to read it. Run it with: python programs/r_planning_surveys/02_planning_experiment.py
"""
import simplydata as sdata


# ---- Step 1: A design table for an experiment
# Two temperatures and two salinities, each pair 3 times, in a random order: this lists every run.
# R (agricolae) job: a completely randomised design (design.ab).
plan = sdata.make_design_table({"temperature": [10, 20], "salinity": [30, 35]}, repeats=3, with_seed=1)
plan.show()

# ---- Step 2: Runs in blocks
# of_kind="randomised blocks" puts each full set of runs in its own block, such as one day, in a random order
# inside the block.
# R (agricolae) job: a randomised complete block design (design.ab with design="rcbd").
plan = sdata.make_design_table({"temperature": [10, 20], "salinity": [30, 35]}, repeats=3,
                               of_kind="randomised blocks", with_seed=1)
plan.show()

# ---- Step 3: A Latin square
# Four varieties in a grid of rows and columns, each once in every row and every column.
# R (agricolae) job: a Latin square design (design.lsd).
plan = sdata.make_design_table({"variety": ["A", "B", "C", "D"]}, of_kind="latin square", with_seed=1)
plan.show()

# ---- Step 4: A split-plot design
# Watering is hard to change, so it goes on big plots, and the varieties on smaller plots inside them.
# R (agricolae) job: a split-plot design (design.split).
plan = sdata.make_design_table({"irrigation": ["dry", "wet"], "variety": ["A", "B", "C"]}, repeats=2,
                               of_kind="split plot", whole_plots="irrigation", with_seed=1)
plan.show()

# ---- Step 5: A randomisation list
# At least 20 people go to group A or B in blocks of 4 or 6, so the groups stay about the same size along the
# way. The last block is completed, so this list has 22 places.
# R (blockrand) job: block randomisation (blockrand).
places = sdata.make_random_assignments(how_many=20, groups=["A", "B"], in_blocks_of=[4, 6], with_seed=1)
places.show()


# ---- What you learned
# You can make the table of runs of an experiment in the design you need, and a randomisation list in blocks.
