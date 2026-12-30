"""Understanding 103 Packages, chapter 15: simplydata and R: Agreement, diagnostic tests and questionnaires
Program 3 of 3: Hidden factors behind many questions

What these R packages are for: These R packages answer: is a test right, do two raters or two methods agree,
is a questionnaire reliable, and which hidden factors lie behind many questions.

What this program does: It finds the hidden abilities behind nine tests, in several ways, then checks a plan
of which tests belong to which ability.

Read it from the first line to the last. Each step says in plain words what it does and which R job it is. You
do not need to know R to read it. Run it with: python programs/r_agreement/03_hidden_factors_behind_many.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table ability_tests: 301 made-up pupils of two schools with their scores in nine
# tests of seeing shapes, words and speed.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("ability_tests")
table.show_first_rows(3)

# ---- Step 2: Find hidden factors behind nine tests
# Made-up pupils took nine tests. This finds how many hidden abilities lie behind them, and how strongly each
# test belongs to each.
# R (psych, GPArotation) job: exploratory factor analysis with parallel analysis (fa, fa.parallel).
table.find_hidden_factors_behind(["x1", "x2", "x3", "x4", "x5", "x6", "x7", "x8", "x9"])

# ---- Step 3: Choose the number of factors
# how_many=3 asks for three factors instead of letting the data decide.
# R (psych, GPArotation) job: factor analysis with a set number of factors (fa).
table.find_hidden_factors_behind(["x1", "x2", "x3", "x4", "x5", "x6", "x7", "x8", "x9"], how_many=3)

# ---- Step 4: Factors that do not go together
# rotation="varimax" keeps the factors unlinked; the default lets them be linked.
# R (psych) job: rotating the factors (fa with varimax).
table.find_hidden_factors_behind(["x1", "x2", "x3", "x4", "x5", "x6", "x7", "x8", "x9"], how_many=3, rotation="varimax")

# ---- Step 5: Another way to find the factors
# test_method="maximum likelihood" finds the factors in another way and adds a test of the fit.
# R (psych, GPArotation) job: maximum likelihood factor analysis (fa with ml).
table.find_hidden_factors_behind(["x1", "x2", "x3", "x4", "x5", "x6", "x7", "x8", "x9"], how_many=3, test_method="maximum likelihood")

# ---- Step 6: Check factors you planned
# Here you say which tests belong to which ability. The answer says how well that plan fits, with CFI, TLI,
# RMSEA and SRMR.
# R (lavaan) job: confirmatory factor analysis (cfa).
table.check_hidden_factors(measured_by={"visual": ["x1", "x2", "x3"], "textual": ["x4", "x5", "x6"], "speed": ["x7", "x8", "x9"]})

# ---- Step 7: A path between two factors
# formula= writes the plan in lavaan's short form, and adds a path: speed goes with visual ability. This plan
# fits less well than the usual guides ask: RMSEA is 0.094 (0.06 or less) and TLI 0.907 (0.95 or more).
# R (lavaan) job: a structural equation model (sem).
table.check_hidden_factors(formula="visual =~ x1 + x2 + x3; speed =~ x7 + x8 + x9; speed ~ visual")


# ---- What you learned
# You can find hidden factors, choose how many, how to rotate them and how to find them, and check a plan of
# factors, also with a path between two of them.
