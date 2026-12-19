"""Understanding 103 Packages, chapter 10: simplydata and SymPy
Program 1 of 7: A formula and its parts

What SymPy is for: SymPy does exact maths with letters, the way you do it on paper. It keeps 1/3 as 1/3, not
0.333. It can make a formula simpler, find its slope and its area, solve it, and work with whole numbers and
grids exactly.

What this program does: It makes a formula, finds its value, puts in other formulas, shows it as decimals,
LaTeX, a tree and code, and takes steps back and forward.

Read it from the first line to the last. Each step says in plain words what it does and which SymPy job it is.
You do not need to know SymPy to read it. Run it with: python programs/sympy/01_formula_its_parts.py
"""
import simplydata as sdata


# ---- Step 1: Make a formula
# A formula keeps its letters and works exactly. Write it as you would on paper, with ** for powers.
# SymPy job: a symbolic expression (sympify).
formula = sdata.formula("(x + 2)**2 - 4")

# ---- Step 2: The value at a number
# When x is 3, the formula is 21.
# SymPy job: putting a number in for a letter (subs, evalf).
formula.find_value_at(x=3)

# ---- Step 3: Put in another formula
# put_in() puts y + 1 in place of x, and gives a new formula.
# SymPy job: putting a formula in for a letter (subs).
formula.put_in(x="y + 1")

# ---- Step 4: Many digits of a number
# The square root of 2 has no end of digits. This shows the first 30.
# SymPy job: working out a number to many digits (evalf).
root_two = sdata.formula("sqrt(2)")
root_two.show_as_decimal(how_many_digits=30)

# ---- Step 5: The formula as LaTeX
# LaTeX is how papers write maths. You can paste this line into a paper.
# SymPy job: writing LaTeX (latex).
formula.show_as_latex()

# ---- Step 6: The terms of a sequence
# n squared for n from 1 to 5 gives 1, 4, 9, 16 and 25.
# SymPy job: the terms of a sequence (sequence).
squares = sdata.formula("n**2")
squares.list_terms(between=[1, 5])

# ---- Step 7: The highest power
# The degree is the highest power of x once the brackets are multiplied out: here 2.
# SymPy job: the degree of a polynomial (degree).
formula.find_degree()

# ---- Step 8: The formula as a tree
# A formula is built from parts inside parts. The tree shows each part on its own line.
# SymPy job: the tree of an expression (print_tree).
formula.show_as_tree()

# ---- Step 9: The formula as code of another language
# This writes the formula in R. Other languages, such as C and Julia, work the same way.
# SymPy job: writing code from an expression (rcode).
formula.show_as_code("r")

# ---- Step 10: The SymPy formula itself
# as_sympy() hands you the SymPy expression behind the formula, for SymPy's own words outside this book.
# SymPy job: the SymPy expression.
expression = formula.as_sympy()

# ---- Step 11: Take a step back
# turn_into_sum() multiplies out the brackets, as the next program shows. undo() takes that step back.
# simplydata's own job: simplydata's own memory of the steps.
formula.turn_into_sum()
formula.undo()

# ---- Step 12: Put the step back
# redo() puts back the step that undo() took back.
# simplydata's own job: simplydata's own memory of the steps.
formula.redo()


# ---- What you learned
# You can make a formula, find its value, put in a number or a formula, show a number to many digits, write a
# formula as LaTeX or code, list the terms of a sequence, find the degree, see the tree, hand it to SymPy, and
# undo and redo a step.
