"""Understanding 101 Packages, chapter 10: simplydata and SymPy
Program 7 of 7: Exact grids

What SymPy is for: SymPy does exact maths with letters, the way you do it on paper. It keeps 1/3 as 1/3, not
0.333. It can make a formula simpler, find its slope and its area, solve it, and work with whole numbers and
grids exactly.

What this program does: It checks the kind of a grid, finds its staircase form, its permanent and its
adjugate, and makes its columns orthogonal.

Read it from the first line to the last. Each step says in plain words what it does and which SymPy job it is.
You do not need to know SymPy to read it. Run it with: python programs/sympy/07_exact_grids.py
"""
import simplydata as sdata


# ---- Step 1: Check what kind of grid it is
# A symmetric grid is the same when its rows become its columns.
# SymPy job: checking a matrix for symmetry.
grid = sdata.number_grid([[2, 1], [1, 2]])
grid.check_if_grid_is("symmetric")

# ---- Step 2: The staircase form
# Row steps leave zeros below the first number of each row, like a staircase.
# SymPy job: the row echelon form (echelon_form).
wide = sdata.number_grid([[1, 2, 3], [4, 5, 6]])
wide.find_staircase_form()

# ---- Step 3: The permanent
# The permanent is the determinant with every sign a plus: 1 times 4 plus 2 times 3.
# SymPy job: the permanent (per).
square = sdata.number_grid([[1, 2], [3, 4]])
square.find_permanent()

# ---- Step 4: Columns at right angles
# Gram-Schmidt takes from each column the part along the columns before it, so the columns end up at right
# angles.
# SymPy job: Gram-Schmidt (GramSchmidt).
columns = sdata.number_grid([[1, 1], [1, 0]])
columns.make_columns_orthogonal()

# ---- Step 5: A fact of a grid
# The adjugate is the grid that, times the first grid, gives the determinant on the diagonal.
# SymPy job: the adjugate (adjugate).
grid.find_fact("adjugate")


# ---- What you learned
# You can check what kind a grid is, find its staircase form and its permanent, make its columns orthogonal,
# and find a fact such as the adjugate.
