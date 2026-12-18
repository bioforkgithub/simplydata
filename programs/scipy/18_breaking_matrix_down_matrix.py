"""Understanding 100 Packages, chapter 8: simplydata and SciPy
Program 18 of 21: Breaking a matrix down, and matrix functions (matrices, part 2)

What SciPy is for: SciPy is a toolbox for science. It has the statistical tests, the named distributions (like
the normal curve), ways to fit lines and curves, to solve equations, to find areas, to filter signals and to
work with grids as matrices or as pictures.

What this program does: It breaks a grid down into parts, finds the directions it turns into zeros and the
directions it reaches, takes matrix functions, and lines up two grids.

Read it from the first line to the last. Each step says in plain words what it does and which SciPy job it is.
You do not need to know SciPy to read it. Run it with: python programs/scipy/18_breaking_matrix_down_matrix.py
"""
import simplydata as sdata


# ---- Step 1: Break a grid down
# test_method="cholesky" writes the grid as a triangle grid times itself turned over.
# SciPy job: the Cholesky decomposition (cholesky).
grid = sdata.number_grid([[4, 2], [2, 3]])
parts = grid.break_down(test_method="cholesky")
parts["U"].show_first_rows()

# ---- Step 2: The directions that become zero
# The second row of this grid is twice the first. So one direction is turned into zeros, and this finds it.
# SciPy job: the null space (null_space).
flat = sdata.number_grid([[1, 2], [2, 4]])
to_zero = flat.find_null_space()
to_zero.show_first_rows()

# ---- Step 3: The directions the columns reach
# The columns of the same grid reach only one direction, and this finds it.
# SciPy job: the column space (orth).
reached = flat.find_column_space()
reached.show_first_rows()

# ---- Step 4: The matrix exponential
# The grid holds the rates of moving between two states each day. Its matrix exponential gives the chances of
# being in each state after one day.
# SciPy job: the matrix exponential (expm).
rates = sdata.number_grid([[-0.2, 0.2], [0.1, -0.1]])
rates.take_matrix_exp()
rates.show_first_rows()

# ---- Step 5: The square root of a grid
# The matrix square root, multiplied by itself as a matrix, gives the grid back.
# SciPy job: the matrix square root (sqrtm).
root = grid.make_copy()
root.take_matrix_function("square root")
root.show_first_rows()

# ---- Step 6: The best rotation from one grid to another
# Three points, and the same points turned a quarter turn and moved a little. This finds the rotation that
# lines them up best.
# SciPy job: the orthogonal Procrustes problem (orthogonal_procrustes).
points = sdata.number_grid([[1, 0], [0, 1], [1, 1]])
turned = sdata.number_grid([[0, 1], [-1, 0], [-1, 1.2]])
rotation = points.find_best_rotation_to(turned)
rotation.show_first_rows()

# ---- Step 7: The angles between two grids
# Each grid here has one column: one direction in space. The angle between the two directions is 45 degrees.
# SciPy job: the principal angles (subspace_angles).
one_way = sdata.number_grid([[1], [0], [0]])
other_way = sdata.number_grid([[1], [1], [0]])
one_way.find_angles_to(other_way)


# ---- What you learned
# You can break a grid down, find its null space and column space, take the matrix exponential and other
# matrix functions, and find the best rotation and the angles between two grids.
