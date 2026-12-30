"""Understanding 103 Packages, chapter 8: simplydata and SciPy
Program 13 of 21: Peaks, dips and spectra

What SciPy is for: SciPy is a toolbox for science. It has the statistical tests, the named distributions (like
the normal curve), ways to fit lines and curves, to solve equations, to find areas, to filter signals and to
work with grids as matrices or as pictures.

What this program does: It finds the peaks and dips of a signal, which cycles it holds, and smooths it and
takes away its trend.

Read it from the first line to the last. Each step says in plain words what it does and which SciPy job it is.
You do not need to know SciPy to read it. Run it with: python programs/scipy/13_peaks_dips_spectra.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table sensor: a made-up signal and vibration, read every 0.005 seconds for 5
# seconds.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("sensor")
table.show_first_rows(3)

# ---- Step 2: Find the peaks of a column
# A peak is a reading higher than both neighbours. is_at_least= sets the lowest height that counts, and apart=
# the shortest time between two peaks.
# SciPy job: finding peaks (find_peaks).
table.find_each_peak_that("signal", sorted_by="time", is_at_least=2, apart=0.05)

# ---- Step 3: Find the peaks of a list of numbers
# The same for a list of numbers. Here apart= counts readings, not seconds.
# SciPy job: finding peaks (find_peaks).
signal = table.get_column("signal")
signal.find_each_peak_that(is_at_least=2, apart=10)

# ---- Step 4: Find the dips of a column
# A dip is a peak upside down: a reading lower than both neighbours. is_at_most= sets the highest value that
# counts.
# SciPy job: finding peaks in the values turned upside down (find_peaks).
table.find_each_dip_that("signal", sorted_by="time", is_at_most=-1.5, apart=0.05)

# ---- Step 5: Find the dips of a list of numbers
# The same for the list of numbers.
# SciPy job: finding peaks in the values turned upside down (find_peaks).
signal.find_each_dip_that(is_at_most=-1.5, apart=10)

# ---- Step 6: Which cycles the signal holds
# The spectrum shows how strong each repeating cycle is. The readings are 0.005 seconds apart, so the
# frequencies are in cycles per second.
# SciPy job: the power spectrum (periodogram).
spectrum = signal.find_spectrum(time_step=0.005)
spectrum.show_first_rows(5)

# ---- Step 7: Draw the spectrum
# The chart shows the power of each frequency, and labels the 3 strongest peaks with their period.
# SciPy job: the power spectrum (periodogram), for the chart.
chart = sdata.chart(table)
chart.draw_spectrum("signal", sorted_by="time")
chart.save("spectrum.png")

# ---- Step 8: Take away the trend
# remove_trend() takes away the best straight line, so only the ups and downs round it are left.
# SciPy job: removing a straight-line trend (detrend).
signal.remove_trend()
signal.show_first_numbers(5)

# ---- Step 9: Smooth the numbers
# Each reading becomes the average of the 5 readings around it, so the noise shrinks. The first and last 2
# readings have no full window, so they are empty.
# SciPy job: a moving average (uniform_filter1d).
signal.smooth(window=5)
signal.show_first_numbers(5)


# ---- What you learned
# You can find peaks and dips in a column or a list, find and draw the spectrum, smooth numbers and take away
# their trend.
