"""Understanding 100 Packages, chapter 10: simplydata and SymPy
Program 2 of 7: Making a formula simpler

What SymPy is for: SymPy does exact maths with letters, the way you do it on paper. It keeps 1/3 as 1/3, not
0.333. It can make a formula simpler, find its slope and its area, solve it, and work with whole numbers and
grids exactly.

What this program does: It makes formulas simpler, multiplies out and factors them, gathers terms, splits and
joins fractions, and divides polynomials.

Read it from the first line to the last. Each step says in plain words what it does and which SymPy job it is.
You do not need to know SymPy to read it. Run it with: python programs/sympy/02_making_formula_simpler.py
"""
import simplydata as sdata


# ---- Step 1: Make a formula simpler
# x squared minus 1, over x minus 1, is simply x plus 1.
# SymPy job: simplifying (simplify).
fraction = sdata.formula("(x**2 - 1) / (x - 1)")
fraction.make_simpler()

# ---- Step 2: Multiply out the brackets
# turn_into_sum() multiplies out the brackets, so the formula becomes a sum of terms.
# SymPy job: expanding (expand).
square = sdata.formula("(x + 2)**2 - 4")
square.turn_into_sum()

# ---- Step 3: Write it as a product
# turn_into_product() goes the other way: it finds the factors.
# SymPy job: factoring (factor).
square.turn_into_product()

# ---- Step 4: Gather the terms by powers of x
# The terms with x squared go together, and so do the terms with x.
# SymPy job: collecting terms (collect).
mixed = sdata.formula("a*x**2 + b*x**2 + a*x - x")
mixed.group_by_powers_of("x")

# ---- Step 5: Split into simple fractions
# A fraction with a product at the bottom can be split into a sum of simpler fractions.
# SymPy job: partial fractions (apart).
parts = sdata.formula("(3*x + 5) / ((x + 1)*(x + 2))")
parts.turn_into_partial_fractions()

# ---- Step 6: Put it back over one fraction
# turn_into_one_fraction() adds the fractions up again, over one bottom.
# SymPy job: putting fractions together (together).
parts.turn_into_one_fraction()

# ---- Step 7: The top and the bottom
# This gives the top and the bottom of the fraction as two formulas.
# SymPy job: splitting a fraction (fraction).
parts.split_into_top_and_bottom()

# ---- Step 8: Parts that repeat
# x + 1 comes twice in this formula. The word gives it a short name, so it is worked out only once.
# SymPy job: common subexpression elimination (cse).
repeats = sdata.formula("(x + 1)**2 + sin(x + 1)")
repeats.find_repeated_parts()

# ---- Step 9: Divide one polynomial by another
# This divides by x - 1 and gives the quotient and the remainder, as in long division.
# SymPy job: polynomial division (div).
cubic = sdata.formula("x**3 - 2*x + 5")
cubic.divide_by("x - 1")

# ---- Step 10: The greatest common factor
# Both formulas can be divided by x + 1.
# SymPy job: the greatest common divisor of polynomials (gcd).
full_square = sdata.formula("x**2 + 2*x + 1")
full_square.find_common_factor_with("x**2 - 1")

# ---- Step 11: The least common multiple
# The smallest formula that both formulas divide into.
# SymPy job: the least common multiple of polynomials (lcm).
full_square.find_common_multiple_with("x**2 - 1")


# ---- What you learned
# You can make a formula simpler, write it as a sum or a product, gather it by powers, split it into simple
# fractions and put it back, find repeated parts, divide polynomials, and find their common factor and
# multiple.
