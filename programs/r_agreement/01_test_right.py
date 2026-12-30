"""Understanding 103 Packages, chapter 15: simplydata and R: Agreement, diagnostic tests and questionnaires
Program 1 of 3: Is a test right?

What these R packages are for: These R packages answer: is a test right, do two raters or two methods agree,
is a questionnaire reliable, and which hidden factors lie behind many questions.

What this program does: It checks a test against the truth, from counts and from a column of numbers, compares
two tests and draws the ROC curve.

Read it from the first line to the last. Each step says in plain words what it does and which R job it is. You
do not need to know R to read it. Run it with: python programs/r_agreement/01_test_right.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table clinic: 200 made-up patients in two hospital wards, with their blood tests,
# pain scores and infections.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("clinic")
table.show_first_rows(3)

# ---- Step 2: A test checked from four counts
# A test found 45 sick people and missed 5; it gave 30 false alarms and cleared 920 healthy people. This gives
# how often it is right, and the likelihood ratios.
# R (epiR) job: accuracy of a test from a two-by-two table (epi.tests).
sdata.compare_to_truth(found=45, missed=5, false_alarms=30, correct_negatives=920)

# ---- Step 3: How well a number finds the truth
# CRP is a number, not positive or negative. The ROC analysis tries every cut-off and gives the area under the
# curve (AUC).
# R (pROC) job: the ROC curve and its AUC (roc, ci.auc).
table.compare_to_truth("crp", truth="infected")

# ---- Step 4: Which of two tests is better
# DeLong's test compares the AUC of CRP and of procalcitonin on the same patients.
# R (pROC) job: comparing two ROC curves (roc.test).
table.compare_accuracy("crp", "procalcitonin", truth="infected")

# ---- Step 5: Draw the ROC curve
# The curve shows what you gain in found infections for each extra false alarm.
# R (pROC) job: the ROC curve, for the chart (roc).
chart = sdata.chart(table)
chart.draw_trade_off_curve(score="crp", truth="infected")
chart.save("roc_curve.png")

# ---- Step 6: How true are the chances
# A model fitted to 100 patients gives each of the other 100 a chance of infection. The Brier score and the
# calibration slope say how close these chances are to what happened. Check new rows, as here: on the rows a
# model was fitted to, this slope is always 1.
# R (DescTools) job: the Brier score (BrierScore) and the calibration slope and intercept (glm).
seen = table.make_copy()
seen.keep_random_rows(100, with_seed=1)
new = table.make_copy()
new.remove_rows_found_in(seen, using="patient")
model = seen.explain("infected", using=["crp"], outcome="yes or no")
new.add_predicted_column("infected", using=model, name="chance")
new.compare_to_truth("chance", truth="infected", show="how true the chances are")


# ---- What you learned
# You can check a test from four counts, find the AUC of a number, compare two tests on the same patients, and
# draw the ROC curve.
