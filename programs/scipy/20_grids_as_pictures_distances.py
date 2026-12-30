"""Understanding 103 Packages, chapter 8: simplydata and SciPy
Program 20 of 21: Grids as pictures: distances, resizing and moving

What SciPy is for: SciPy is a toolbox for science. It has the statistical tests, the named distributions (like
the normal curve), ways to fit lines and curves, to solve equations, to find areas, to filter signals and to
work with grids as matrices or as pictures.

What this program does: It finds distances in a picture, resizes, turns and moves it, filters it with weights,
and finds its envelope.

Read it from the first line to the last. Each step says in plain words what it does and which SciPy job it is.
You do not need to know SciPy to read it. Run it with: python programs/scipy/20_grids_as_pictures_distances.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table island: the height of a made-up island at each place of a grid, in metres;
# below 0 is the sea.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("island")
table.show_first_rows(3)

# ---- Step 2: The distance to the nearest land
# This makes a grid of the heights. Then each cell gets its distance to the nearest land cell, counted in
# cells: 0 on land.
# SciPy job: the distance transform (distance_transform_edt).
grid = table.get_column("height").make_number_grid(columns=15)
distances = grid.find_distance_to_nearest(is_above=0)
distances.show_first_rows(3)

# ---- Step 3: Make the picture bigger
# The grid becomes 30 by 30, and the new cells are filled in from their neighbours.
# SciPy job: zooming a grid (zoom).
bigger = grid.make_copy()
bigger.change_size_to(rows=30, columns=30)
print(bigger.find_shape())

# ---- Step 4: Turn the picture
# This turns the picture 15 degrees round its centre. Cells that come from outside the old grid are empty.
# SciPy job: rotating a grid (rotate).
turned = grid.make_copy()
turned.rotate(by_degrees=15)
turned.show_first_rows(3)

# ---- Step 5: Move the picture
# shift= moves the picture: each cell takes the number from 2 columns further on.
# SciPy job: an affine transform (affine_transform).
moved = grid.make_copy()
moved.move_and_stretch_by(shift=[0, 2])
moved.show_first_rows(3)

# ---- Step 6: Filter the picture with weights
# A small grid of weights slides over the picture. The weights add up to 1, so the heights are blurred but
# stay about as high as they were. keep="same" keeps the picture the same size.
# SciPy job: two-way convolution (convolve2d).
blurred = grid.make_copy()
blurred.convolve_with([[0, 0.125, 0], [0.125, 0.5, 0.125], [0, 0.125, 0]], keep="same")
blurred.show_first_rows(3)

# ---- Step 7: The envelope of a picture
# The envelope follows the outline of the waves and ripples in a picture.
# SciPy job: the two-way Hilbert transform (hilbert2).
outline = grid.find_envelope()
outline.show_first_rows(3)


# ---- What you learned
# You can find the distance to the nearest cell that meets a condition, change the size of a grid, turn and
# move it, convolve it with weights, and find its envelope.
