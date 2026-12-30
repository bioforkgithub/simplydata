"""Understanding 103 Packages, chapter 8: simplydata and SciPy
Program 14 of 21: Filters and envelopes

What SciPy is for: SciPy is a toolbox for science. It has the statistical tests, the named distributions (like
the normal curve), ways to fit lines and curves, to solve equations, to find areas, to filter signals and to
work with grids as matrices or as pictures.

What this program does: It filters a signal to keep or remove some cycles, finds its envelope, and checks how
closely two recordings or events go together.

Read it from the first line to the last. Each step says in plain words what it does and which SciPy job it is.
You do not need to know SciPy to read it. Run it with: python programs/scipy/14_filters_envelopes.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table sensor: a made-up signal and vibration, read every 0.005 seconds for 5
# seconds.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("sensor")
table.show_first_rows(3)

# ---- Step 2: Look at a filter before you use it
# This makes a filter that keeps the cycles slower than 10 per second, before you use it on your readings. In
# the printed formula, dividing by z means one reading back. The answer also says the filter is stable: its
# output does not grow without end.
# SciPy job: designing a Butterworth filter (butter).
sdata.frequency_filter(keep_below=10, time_step=0.005)

# ---- Step 3: Add a filtered column
# This adds a copy of the signal with only its slow cycles, below 10 per second: a low-pass filter.
# SciPy job: filtering forwards and backwards (butter, sosfiltfilt).
table.add_filtered_column("slow", from_column="signal", keep_below=10, sorted_by="time")
table.show_first_rows(3)

# ---- Step 4: Keep only the fast cycles
# is_above=10 keeps the cycles faster than 10 per second: a high-pass filter.
# SciPy job: filtering forwards and backwards (butter, sosfiltfilt).
fast = table.get_column("signal")
fast.keep_each_frequency_that(is_above=10, time_step=0.005)
fast.show_first_numbers(3)

# ---- Step 5: Remove one frequency
# The spectrum of program 13 showed cycles of 5, 20 and 50 per second. is_equal_to=50 removes the cycles at 50
# per second, like an electric hum, and keeps the rest: a notch filter.
# SciPy job: a notch filter, run forwards and backwards (iirnotch, filtfilt).
cleaned = table.get_column("signal")
cleaned.remove_each_frequency_that(is_equal_to=50, time_step=0.005)
cleaned.show_first_numbers(3)

# ---- Step 6: The envelope of the signal
# The envelope says how big the wave is at each moment, so it follows the outline of the ups and downs.
# SciPy job: the Hilbert transform (hilbert).
signal = table.get_column("signal")
envelope = signal.find_envelope()
envelope.show_first_numbers(3)

# ---- Step 7: Add the envelope as a column
# The same as a new column of the table.
# SciPy job: the Hilbert transform (hilbert).
table.add_envelope_column("size", from_column="signal", sorted_by="time")
table.show_first_rows(3)

# ---- Step 8: How closely two recordings go together
# The coherence goes from 0 to 1 for each frequency. Near 1, the signal and the vibration move together at
# that frequency.
# SciPy job: the coherence (coherence).
vibration = table.get_column("vibration")
coherence = signal.find_coherence_with(vibration, time_step=0.005)
coherence.show_first_rows(5)

# ---- Step 9: Do events keep time with a cycle
# Here the events are the times of the peaks of the signal. The answer is near 1 when they come at the same
# point of every cycle of the period.
# SciPy job: the vector strength (vectorstrength).
peaks = table.find_each_peak_that("signal", sorted_by="time", is_at_least=2)
peak_times = peaks.get_column("time")
peak_times.find_phase_locking_to(period=0.2)


# ---- What you learned
# You can look at a filter, add a filtered column, keep or remove cycles, find the envelope of a list or a
# column, find the coherence of two recordings, and check whether events keep time with a cycle.
