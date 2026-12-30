"""Understanding 103 Packages, chapter 8: simplydata and SciPy
Program 19 of 21: Grids as pictures: smoothing, edges and patches

What SciPy is for: SciPy is a toolbox for science. It has the statistical tests, the named distributions (like
the normal curve), ways to fit lines and curves, to solve equations, to find areas, to filter signals and to
work with grids as matrices or as pictures.

What this program does: It treats a grid as a picture: it smooths it, finds its edges, finds and splits
patches, and grows them.

Read it from the first line to the last. Each step says in plain words what it does and which SciPy job it is.
You do not need to know SciPy to read it. Run it with: python programs/scipy/19_grids_as_pictures_smoothing.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table island: the height of a made-up island at each place of a grid, in metres;
# below 0 is the sea.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("island")
table.show_first_rows(3)

# ---- Step 2: Smooth the picture
# This makes a grid of the heights, 15 by 15. Then each height becomes the average of the 3 by 3 cells round
# it, as when a picture is blurred.
# SciPy job: a moving average over the grid (uniform_filter).
grid = table.get_column("height").make_number_grid(columns=15)
smooth = grid.make_copy()
smooth.smooth(window=3)
smooth.show_first_rows(3)

# ---- Step 3: Find the edges
# Each cell becomes the size of the change round it: big where the height changes fast, as on the sides of the
# hills, and 0 where it is flat.
# SciPy job: the Sobel edge filter (sobel).
edges = grid.find_edges()
edges.show_first_rows(3)

# ---- Step 4: Find patches of high ground
# A patch is a group of touching cells that meet a condition. Here each patch is a hill above 100 metres.
# SciPy job: labelling touching cells (label).
hills = grid.find_each_patch_that(is_above=100)
hills.show()

# ---- Step 5: Split the land round starting points
# This word needs whole numbers from 0, so 6 is added to every height first. Then water rising from each
# starting point fills the low ground, and the border lies where two floods meet.
# SciPy job: the watershed (watershed_ift).
levels = table.get_column("height")
levels.add(6)
ground = levels.make_number_grid(columns=15)
patches = ground.split_touching_patches(starting_points=[[2, 2], [12, 12]])
patches.show_first_rows(3)

# ---- Step 6: Grow the land by one cell
# is_above=0 says the patches are land. grow makes each patch one cell bigger, and the grid becomes yes or no.
# SciPy job: binary dilation (binary_dilation).
land = grid.make_copy()
land.change_patch_shapes("grow", by=1, is_above=0)
land.show_first_rows(3)


# ---- What you learned
# You can smooth a grid as a picture, find its edges, find patches that meet a condition, split the picture
# round starting points, and change the shape of patches.
