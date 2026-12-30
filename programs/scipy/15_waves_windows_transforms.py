"""Understanding 103 Packages, chapter 8: simplydata and SciPy
Program 15 of 21: Waves, windows and transforms

What SciPy is for: SciPy is a toolbox for science. It has the statistical tests, the named distributions (like
the normal curve), ways to fit lines and curves, to solve equations, to find areas, to filter signals and to
work with grids as matrices or as pictures.

What this program does: It makes waves and windows, turns numbers and grids into sums of waves and back,
undoes a convolution, and changes the time between readings.

Read it from the first line to the last. Each step says in plain words what it does and which SciPy job it is.
You do not need to know SciPy to read it. Run it with: python programs/scipy/15_waves_windows_transforms.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table sensor: a made-up signal and vibration, read every 0.005 seconds for 5
# seconds.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("sensor")
table.show_first_rows(3)

# ---- Step 2: Make a wave
# A sine wave of 5 cycles per second, 100 readings 0.01 seconds apart.
# SciPy job: making a wave (sin, square, chirp).
wave = sdata.make_wave("sine", frequency=5, time_step=0.01, how_many=100)
wave.show_first_numbers(5)

# ---- Step 3: The weights of a window
# A window is high in the middle and low at the ends. It is used to soften the ends of a piece of a recording.
# SciPy job: window weights (get_window).
weights = sdata.make_window_shape("hann", how_many=8)
weights.show()

# ---- Step 4: The signal as a sum of waves
# The Fourier transform gives the size and the phase of each frequency in the signal.
# SciPy job: the fast Fourier transform (rfft).
signal = table.get_column("signal")
waves = signal.take_fourier_transform(time_step=0.005)
waves.show_first_rows(5)

# ---- Step 5: From the waves back to the readings
# The inverse transform adds the waves up again. The first readings are back, the same as in the table.
# SciPy job: the inverse fast Fourier transform (irfft).
back = sdata.find_inverse_fourier_transform(waves)
back.show_first_numbers(3)

# ---- Step 6: The cosine transform
# The cosine transform writes the readings as a sum of cosine waves. The first numbers hold the slow changes.
# SciPy job: the discrete cosine transform (dct).
cosines = table.get_column("signal")
cosines.take_cosine_transform()
cosines.show_first_numbers(5)

# ---- Step 7: The Fourier transform of a grid
# A grid can be a sum of waves across its rows and its columns, as a picture. This small grid has a bump in
# the middle. Rounding to 3 decimals hides tiny leftovers of the sums.
# SciPy job: the two-way fast Fourier transform (rfft2).
grid = sdata.number_grid([[1, 2, 1], [2, 4, 2], [1, 2, 1]])
grid_waves = grid.take_fourier_transform()
grid_waves.round_numbers_in(3)
grid_waves.show()

# ---- Step 8: The cosine transform of a grid
# The same with cosine waves, both ways, rounded to 3 decimals.
# SciPy job: the two-way discrete cosine transform (dctn).
grid.take_cosine_transform()
grid.round_to(with_decimals=3)
grid.show_first_rows()

# ---- Step 9: Undo a convolution
# 1, 4, 7, 6 is what you get when 1, 2 is convolved with 1, 2, 3. Deconvolving by 1, 2, 3 gives 1, 2 back.
# SciPy job: deconvolution (deconvolve).
mixed = sdata.number_list([1, 4, 7, 6])
mixed.deconvolve_by([1, 2, 3])
mixed.show()

# ---- Step 10: Change the time between readings
# This keeps a reading every 0.02 seconds in place of every 0.005 seconds, with a filter first.
# SciPy job: resampling (resample).
fewer = signal.change_time_step(to=0.02, time_step=0.005)
print(fewer.count())


# ---- What you learned
# You can make a wave and a window, take the Fourier and cosine transforms of a list or a grid and go back,
# undo a convolution, and change the time between readings.
