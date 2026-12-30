"""Understanding 103 Packages, chapter 15: simplydata and R: Agreement, diagnostic tests and questionnaires
Program 2 of 3: Do two raters or two methods agree?

What these R packages are for: These R packages answer: is a test right, do two raters or two methods agree,
is a questionnaire reliable, and which hidden factors lie behind many questions.

What this program does: It measures how two devices and two raters agree, finds the limits of agreement and
draws them, and checks a questionnaire.

Read it from the first line to the last. Each step says in plain words what it does and which R job it is. You
do not need to know R to read it. Run it with: python programs/r_agreement/02_two_raters_or_two.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table clinic: 200 made-up patients in two hospital wards, with their blood tests,
# pain scores and infections.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("clinic")
table.show_first_rows(3)

# ---- Step 2: Do two devices agree
# For two columns of numbers this gives the intraclass correlation (ICC). The form of the ICC is always named.
# R (irr, psych) job: the intraclass correlation (ICC).
table.find_agreement_between("device_a", "device_b")

# ---- Step 3: Agreement of two raters with Krippendorff's alpha
# Krippendorff's alpha measures how much the nurse and the doctor agree, and still works when some answers are
# missing.
# R (icr) job: Krippendorff's alpha (krippalpha).
table.find_agreement_between("nurse_rating", "doctor_rating", test_method="krippendorff")

# ---- Step 4: Another form of the ICC
# checking_for="consistency" asks whether the gap between the two devices stays the same from patient to
# patient, even if one always reads higher.
# R (psych) job: the intraclass correlation in its consistency form (ICC).
table.find_agreement_between("device_a", "device_b", checking_for="consistency")

# ---- Step 5: Limits of agreement
# For each patient this takes the difference between the devices. Most differences lie between the two limits,
# each with its interval.
# R (BlandAltmanLeh, DescTools) job: Bland-Altman limits of agreement (bland.altman.stats).
table.find_limits_of_agreement("device_a", "device_b")

# ---- Step 6: Draw the differences
# Each dot is a patient: the average of the two devices across, the difference up, with the limits as lines.
# R (BlandAltmanLeh) job: the Bland-Altman plot, for the chart (bland.altman.stats).
chart = sdata.chart(table)
chart.draw_difference_dots(first="device_a", second="device_b")
chart.save("device_differences.png")

# ---- Step 7: Is a questionnaire reliable
# Five questions should measure the same thing. Cronbach's alpha says how well they hang together.
# R (psych) job: Cronbach's alpha and its interval (alpha, alpha.ci).
table.find_reliability_of(["item_1", "item_2", "item_3", "item_4", "item_5"])


# ---- What you learned
# You can find the ICC in its forms and Krippendorff's alpha, the limits of agreement with their chart, and
# Cronbach's alpha of a questionnaire.
