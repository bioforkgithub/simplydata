"""Understanding 103 Packages, chapter 21: simplydata and R: Time series and signals
Program 1 of 2: Trend, steadiness and change points

What these R packages are for: These R packages look at readings in time order: is there a trend, is the
series steady, where does it change, what comes next, and which cycles are in readings taken at uneven times.

What this program does: It tests a series of monthly visitors for a trend and for steadiness, finds the day a
river changed, and smooths a series.

Read it from the first line to the last. Each step says in plain words what it does and which R job it is. You
do not need to know R to read it. Run it with: python
programs/r_time_series/01_trend_steadiness_change_points.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table visitors: made-up monthly visitors to two museums over 12 years.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("visitors")
table.show_first_rows(3)

# ---- Step 2: Is there a trend
# This keeps one museum. The Mann-Kendall test asks whether visitors go up or down over the years, and Sen's
# slope says how fast. Each month is like the one before it and the season is still in, so the p-value is too
# small and the interval too narrow, as the answer says.
# R (trend) job: the Mann-Kendall test and Sen's slope (mk.test, sens.slope).
table.keep_rows_where("museum", is_equal_to="Harbour Museum")
table.find_trend_of("visitors", sorted_by="month")

# ---- Step 3: Is the series steady
# Two tests ask whether the series keeps the same level over time, which many forecasts need.
# R (urca, tseries) job: the KPSS and augmented Dickey-Fuller tests (ur.kpss, adf.test).
table.check_steady_over_time("visitors", sorted_by="month")

# ---- Step 4: Where does the series change
# A second, made-up practice table has the nitrate in a river on each day. The word finds the day the average
# jumps to a new level: at Station B it drops on 1 April 2025, when a new treatment works opened. Take a
# season out first; on the visitors this word would only find each summer.
# R (changepoint) job: change point detection (cpt.mean).
river = sdata.get_example("river")
river.keep_rows_where("station", is_equal_to="Station B")
river.find_change_points_in("nitrate", sorted_by="date")

# ---- Step 5: A smooth line with its interval
# This numbers the months, then adds a LOESS smooth of the visitors with a 95 % interval.
# R job: LOESS smoothing with intervals (loess, predict).
table.add_row_number_column("month_number")
table.add_smoothed_column("smooth", from_column="visitors", sorted_by="month_number", test_method="loess", interval=95)
table.show_first_rows(3)

# ---- Step 6: Draw the smooth line
# The dots are the months and the line is the LOESS smooth with its band. The line shows the slow growth and
# passes through the middle of the seasons.
# R job: the LOESS line, for the chart (loess).
chart = sdata.chart(table).draw_dots(x="month_number", y="visitors")
chart.draw_smooth_line(test_method="loess", with_confidence_band=True)
chart.save("visitors_loess.png")

# ---- Step 7: A smoothing spline
# test_method="spline" draws a smoothing spline; smoothness="auto" lets R choose how smooth. Here R chooses a
# line that follows every summer, because the months form a regular wave.
# R job: smoothing splines (smooth.spline).
chart = sdata.chart(table).draw_dots(x="month_number", y="visitors")
chart.draw_smooth_line(test_method="spline", smoothness="auto")
chart.save("visitors_spline.png")


# ---- What you learned
# You can test for a trend and for steadiness, find change points, and smooth a series with LOESS and with a
# spline.
