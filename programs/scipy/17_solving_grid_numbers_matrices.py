"""Understanding 103 Packages, chapter 8: simplydata and SciPy
Program 17 of 21: Solving with a grid of numbers (matrices, part 1)

What SciPy is for: SciPy is a toolbox for science. It has the statistical tests, the named distributions (like
the normal curve), ways to fit lines and curves, to solve equations, to find areas, to filter signals and to
work with grids as matrices or as pictures.

What this program does: It solves equations written as a grid, takes the inverse, finds the best answer when
there are more equations than unknowns, solves a matrix equation and finds eigenvalues.

Read it from the first line to the last. Each step says in plain words what it does and which SciPy job it is.
You do not need to know SciPy to read it. Run it with: python
programs/scipy/17_solving_grid_numbers_matrices.py
"""
import simplydata as sdata


# ---- Step 1: Solve equations written as a grid
# Two apples and a pear cost 5, and an apple and three pears cost 10. solve_for() finds the price of each: the
# grid holds the left sides and the list the right sides.
# SciPy job: solving linear equations (solve).
prices = sdata.number_grid([[2, 1], [1, 3]])
prices.solve_for([5, 10])

# ---- Step 2: The inverse of a grid
# The inverse is the grid that multiplies this one to give 1s on the diagonal and 0s elsewhere.
# SciPy job: the matrix inverse (inv).
inverse = prices.make_copy()
inverse.take_inverse()
inverse.show_first_rows()

# ---- Step 3: More equations than unknowns
# Three equations with two unknowns usually have no exact answer. with_best_fit=True gives the answer that
# comes closest.
# SciPy job: least squares (lstsq).
tall = sdata.number_grid([[1, 1], [1, 2], [1, 3]])
tall.solve_for([1, 2, 2], with_best_fit=True)

# ---- Step 4: Solve a matrix equation
# Some equations have a whole grid as the unknown. This solves a Lyapunov equation, used to check that a
# system settles.
# SciPy job: the Lyapunov equation (solve_continuous_lyapunov).
answer = sdata.solve_matrix_equation("lyapunov", a=[[-1, 0], [0, -2]], q=[[1, 0], [0, 1]])
answer.show()

# ---- Step 5: The eigenvalues
# The eigenvalues say how much the grid stretches its special directions.
# SciPy job: eigenvalues (eigvals).
prices.find_eigenvalues()


# ---- What you learned
# You can solve equations written as a grid, exactly or with the best fit, take the inverse, solve a matrix
# equation, and find the eigenvalues.
