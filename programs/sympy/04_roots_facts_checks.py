"""Understanding 101 Packages, chapter 10: simplydata and SymPy
Program 4 of 7: Roots, facts and checks

What SymPy is for: SymPy does exact maths with letters, the way you do it on paper. It keeps 1/3 as 1/3, not
0.333. It can make a formula simpler, find its slope and its area, solve it, and work with whole numbers and
grids exactly.

What this program does: It finds exact roots, checks a solution, finds facts of a polynomial, checks where a
formula rises, and finds periods, Fourier series, residues and transforms.

Read it from the first line to the last. Each step says in plain words what it does and which SymPy job it is.
You do not need to know SymPy to read it. Run it with: python programs/sympy/04_roots_facts_checks.py
"""
import simplydata as sdata


# ---- Step 1: The roots of a polynomial
# The roots are where the polynomial is 0, exactly and as decimals.
# SymPy job: the roots of a polynomial (roots).
cubic = sdata.formula("x**3 - 2*x**2 - x + 2")
cubic.find_roots()

# ---- Step 2: Check a solution
# Is y = 3 exp(x) a solution of dy/dx = y? Put in, it leaves 0, so the answer is True.
# SymPy job: checking the solution of a differential equation (checkodesol).
sdata.check_solution("dy/dx = y", "y = 3*exp(x)")

# ---- Step 3: A fact of a polynomial
# The discriminant says how many real roots a quadratic has: above 0 means two.
# SymPy job: the discriminant (discriminant).
quadratic = sdata.formula("x**2 - 3*x + 1")
quadratic.find_fact("discriminant")

# ---- Step 4: Check if a formula is always rising
# x cubed never goes down between -1 and 1, even though it is flat at 0.
# SymPy job: checking where a function rises (is_increasing).
cube = sdata.formula("x**3")
cube.check_if_always("rising", between=[-1, 1])

# ---- Step 5: How often it repeats
# sin(2x) repeats every pi.
# SymPy job: the period (periodicity).
wave = sdata.formula("sin(2*x)")
wave.find_period()

# ---- Step 6: The Fourier series
# Between -pi and pi, the straight line x is close to a sum of sine waves. This gives the first three.
# SymPy job: the Fourier series (fourier_series).
line = sdata.formula("x")
line.find_fourier_series(between=["-pi", "pi"])

# ---- Step 7: The residue at a point
# The residue is the number in front of 1/x near 0. It is used to find areas in complex maths.
# SymPy job: the residue (residue).
pole = sdata.formula("exp(x)/x**3")
pole.find_residue_at(0)

# ---- Step 8: The Laplace transform
# The Laplace transform of exp(-2t) is 1 / (s + 2), the form used for systems in program 16 of SciPy.
# SymPy job: the Laplace transform (laplace_transform).
decay = sdata.formula("exp(-2*t)")
decay.take_transform("laplace")


# ---- What you learned
# You can find the roots of a polynomial, check a solution, find a fact such as the discriminant, check if a
# formula always rises, and find its period, Fourier series, residue and Laplace transform.
