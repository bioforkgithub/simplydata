"""Understanding 103 Packages, chapter 5: simplydata and matplotlib
Program 13 of 13: Charts for survival, studies, time and signals

What matplotlib is for: matplotlib draws charts. It gives every chart its canvas, its axes, its titles and its
legend, and it draws the special charts: pie, polar, contour, 3D, arrows and shapes. You can save the chart as
a picture or a PDF.

What this program does: It draws the special charts of other fields: survival curves, a forest plot, a
distribution, a series split into trend and season, how a series is like itself, peaks and cycles of a signal,
and a system.

Read it from the first line to the last. Each step says in plain words what it does and which matplotlib job
it is. You do not need to know matplotlib to read it. Run it with: python
programs/matplotlib/13_charts_survival_studies_time.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table trial: made-up patients on a new medicine or usual care, the days each was
# followed, and whether they died.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("trial")
table.show_first_rows(3)

# ---- Step 2: Draw survival curves
# A survival curve shows the share of patients still without the event over time. This draws one curve for
# each treatment. A small mark shows where a patient left the study without the event.
# matplotlib job: drawing Kaplan-Meier curves.
curves = sdata.chart(table)
curves.draw_survival_curves(time="days", event="died", colour="treatment")
curves.save("survival.png")

# ---- Step 3: Draw a forest plot
# A forest plot shows many results with their intervals, one line each. This reads 37 made-up studies, each
# with its odds ratio (how many times higher the odds of an illness are in one group), and keeps the first 10.
# Each study is a dot with its 95 % interval, and the dashed line at 1 means no difference.
# matplotlib job: drawing a forest plot.
studies = sdata.get_example("passive_smoking")
studies.keep_first_rows(10)
forest = studies.start_chart()
forest.draw_forest_plot(x="odds ratio", y="study")
forest.save("forest.png")

# ---- Step 4: Draw a distribution
# sdata.distribution() makes a named distribution, such as the normal curve. draw_chart() draws its curve and
# gives back a chart that you can save.
# matplotlib job: drawing a probability density.
dist = sdata.distribution("normal")
curve = dist.draw_chart()
curve.save("normal.png")

# ---- Step 5: Split a series into trend and season
# This reads the visitors of two made-up museums each month and keeps one museum. draw_trend_and_season()
# draws four panels: the visitors, the slow trend, the pattern that comes back every year, and the rest.
# matplotlib job: plotting a seasonal decomposition.
visitors = sdata.get_example("visitors")
visitors.keep_rows_where("museum", is_equal_to="Harbour Museum")
season = visitors.start_chart()
season.draw_trend_and_season(x="month", y="visitors", repeats_every="year")
season.save("season.png")

# ---- Step 6: Draw how a series is like itself
# draw_autocorrelation_bars() draws the correlation of the visitors with the visitors 1, 2, 3 and more months
# before. A high stick at 12 means that each month is like the same month a year before.
# matplotlib job: plotting the autocorrelation function.
again = visitors.start_chart()
again.draw_autocorrelation_bars("visitors", sorted_by="month")
again.save("autocorrelation.png")

# ---- Step 7: Draw each value against an earlier one
# draw_lag_dots() draws each month against 1 month before and against 12 months before. Dots near the dashed
# line mean the two are alike.
# matplotlib job: drawing a lag plot.
lags = visitors.start_chart()
lags.draw_lag_dots("visitors", sorted_by="month", rows_back=[1, 12])
lags.save("lags.png")

# ---- Step 8: Draw how two series follow each other
# This reads the practice table of a made-up sensor with two signals. draw_cross_correlation_bars() shifts the
# second signal back and forth: a high stick at a shift means the second follows the first that many rows
# later.
# matplotlib job: plotting the cross-correlation function.
sensor = sdata.get_example("sensor")
follow = sdata.chart(sensor)
follow.draw_cross_correlation_bars("signal", "vibration", sorted_by="time", rows_back=20)
follow.save("cross.png")

# ---- Step 9: Mark the peaks
# This draws the signal as a line. draw_peak_dots() puts a dot on each peak that is at least 1 high and at
# least 0.05 seconds from the next.
# matplotlib job: marking the peaks of a signal.
peaks = sdata.chart(sensor)
peaks.draw_lines(x="time", y="signal")
peaks.draw_peak_dots(is_at_least=1, apart=0.05)
peaks.save("peaks.png")

# ---- Step 10: Draw how the cycles change over time
# draw_spectrum_over_time() cuts the signal into pieces of 100 readings and finds the strength of each speed
# of cycle in each piece. The colours show the strength.
# matplotlib job: drawing a spectrogram.
cycles = sdata.chart(sensor)
cycles.draw_spectrum_over_time("signal", sorted_by="time", window=100)
cycles.save("spectrum.png")

# ---- Step 11: Draw how a system answers
# sdata.system() makes a system from a formula, as in control engineering. draw_chart(show="step") draws how
# its output moves when the input jumps from 0 to 1 and stays there.
# matplotlib job: plotting the step response of a system.
system = sdata.system("1 / (s**2 + 2*s + 5)")
response = system.draw_chart(show="step")
response.save("step.png")


# ---- What you learned
# You can draw survival curves, a forest plot, a distribution, the trend and season of a series, its
# autocorrelation and lag dots, how two series follow each other, the peaks and the cycles of a signal, and
# how a system answers.
