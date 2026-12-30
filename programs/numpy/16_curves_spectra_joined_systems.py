"""Understanding 103 Packages, chapter 6: simplydata and NumPy
Program 16 of 16: Curves, spectra and joined systems

What NumPy is for: NumPy works with numbers that are not in a table: a list of numbers, a grid of numbers
(rows and columns) or a block of numbers with more directions. It does maths on all the numbers at once, very
fast.

What this program does: It fits a curve through dots, finds the cycles in a column, and joins simple systems
one after another, side by side and in a loop.

Read it from the first line to the last. Each step says in plain words what it does and which NumPy job it is.
You do not need to know NumPy to read it. Run it with: python
programs/numpy/16_curves_spectra_joined_systems.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table weather: the temperature, the rain and the wind in three made-up cities in
# each month.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("weather")
table.show_first_rows(3)

# ---- Step 2: Fit a curve through dots
# This draws the temperature of each month and fits the curve with one bend that comes closest to the dots.
# show_equation=True writes its equation on the chart.
# NumPy job: fitting a polynomial (polyfit).
chart = sdata.chart(table)
chart.draw_dots(x="month_number", y="temperature")
chart.fit_curve(of_degree=2, show_equation=True)
chart.save("curve.png")

# ---- Step 3: Find the cycles in a column
# find_spectrum_of() finds which cycles a column holds over time. This reads the visitors of two made-up
# museums in each month of 12 years. The strongest cycle repeats every 12 months: the year.
# SciPy job: finding the frequencies of a series (Fourier transform).
visitors = sdata.get_example("visitors")
visitors.find_spectrum_of("visitors", sorted_by="month", for_each_group_in="museum")

# ---- Step 4: Find where a system settles
# A system turns an input into an output, as a heater turns power into warmth. find_steady_gain() says where
# the output settles when the input stays at 1.
# NumPy job: finding the steady (DC) gain of a system.
heater = sdata.system("1 / (s + 1)")
heater.find_steady_gain()

# ---- Step 5: Put one system after another
# feed_into() puts a second system after the first, so the output of one is the input of the next.
# NumPy job: joining systems in series.
room = sdata.system("2 / (s + 3)")
heater.feed_into(room)

# ---- Step 6: Put two systems side by side
# add() gives both systems the same input and adds their outputs.
# NumPy job: joining systems in parallel.
heater.add(room)

# ---- Step 7: Close the loop
# add_feedback() feeds the output back and takes it from the input, as a thermostat does. The loop settles at
# 0.5 instead of 1.
# NumPy job: closing a feedback loop.
heater.add_feedback()


# ---- What you learned
# You can fit a curve, find the cycles of a column, find where a system settles, and put systems after each
# other, side by side or in a feedback loop.
