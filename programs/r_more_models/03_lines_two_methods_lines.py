"""Understanding 103 Packages, chapter 13: simplydata and R: More kinds of models, lines and dose-response
Program 3 of 3: Lines for two methods, lines that bend, and dose-response

What these R packages are for: These R packages fit the models Python does not have, or does not fit the way R
does: counts with many zeros, shares, percentiles, smooth curves, the lasso, lines for comparing two methods,
lines that bend and dose-response curves.

What this program does: It fits a dose-response curve, a line that bends and a named curve, then lines for
comparing two measuring devices.

Read it from the first line to the last. Each step says in plain words what it does and which R job it is. You
do not need to know R to read it. Run it with: python programs/r_more_models/03_lines_two_methods_lines.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table toxicity: made-up seedlings grown in dishes with more and more of two
# chemicals, A and B, and the length of their roots.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("toxicity")
table.show_first_rows(3)

# ---- Step 2: The dose that gives half the effect
# This keeps chemical A and fits an S-shaped dose-response curve. The ED50 is the dose that brings the roots
# halfway from the upper limit of the curve (41.9) to the lower one (4.05), so to about 23.
# R (drc) job: the 4 parameter log-logistic curve and the ED50 (drm, ED).
table.keep_rows_where("chemical", is_equal_to="A")
table.fit_dose_response(x="concentration", y="root_length")

# ---- Step 3: Draw the dose-response curve
# The dots are the dishes and the line is the fitted curve.
# R (drc) job: the dose-response curve, for the chart (drm).
chart = sdata.chart(table)
chart.draw_dots(x="concentration", y="root_length").fit_dose_response()
chart.save("dose_response.png")

# ---- Step 4: A line that bends
# with_bends=1 lets the line change its slope once, and finds where.
# R (segmented) job: a segmented line and its break point (segmented).
table.fit_line(x="concentration", y="root_length", with_bends=1)

# ---- Step 5: A named curve that falls to a limit
# of_kind= fits a curve with a meaning, here one that falls towards a lowest level. R finds the starting
# values by itself.
# R job: self-starting nonlinear curves (nls with SSasymp).
table.fit_curve(x="concentration", y="root_length", of_kind="rise or fall to a limit")

# ---- Step 6: Compare two devices with a Deming line
# A second, made-up practice table has blood pressure from two devices. Both have errors, so the Deming line
# allows for errors in x as well as in y.
# R (mcr) job: Deming regression (mcreg).
devices = sdata.get_example("clinic")
devices.fit_line(x="device_a", y="device_b", test_method="deming", y_error_over_x_error=1)

# ---- Step 7: A Passing-Bablok line
# This line uses the slopes between pairs of points, so a few wild values do not move it much.
# R (mcr) job: Passing-Bablok regression (mcreg).
devices.fit_line(x="device_a", y="device_b", test_method="passing-bablok")

# ---- Step 8: A line when neither column comes first
# The standardised major axis treats the two devices the same way, neither as the cause.
# R (smatr) job: standardised major axis lines (sma).
devices.fit_line(x="device_a", y="device_b", test_method="standardised major axis")


# ---- What you learned
# You can find the dose that gives half of an effect and draw its curve, fit a line that bends or a named
# curve, and compare two methods with Deming, Passing-Bablok and major axis lines.
