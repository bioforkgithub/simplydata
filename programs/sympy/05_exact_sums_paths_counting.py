"""Understanding 103 Packages, chapter 10: simplydata and SymPy
Program 5 of 7: Exact sums, paths and counting

What SymPy is for: SymPy does exact maths with letters, the way you do it on paper. It keeps 1/3 as 1/3, not
0.333. It can make a formula simpler, find its slope and its area, solve it, and work with whole numbers and
grids exactly.

What this program does: It adds up and multiplies series exactly, finds a path from how fast it changes, and
lists the ways to choose and to order.

Read it from the first line to the last. Each step says in plain words what it does and which SymPy job it is.
You do not need to know SymPy to read it. Run it with: python programs/sympy/05_exact_sums_paths_counting.py
"""
import simplydata as sdata


# ---- Step 1: The sum of a series
# 1 + 1/4 + 1/9 + ... adds up to exactly pi squared over 6.
# SymPy job: exact sums (summation).
sdata.find_sum_of_series("1/k**2", between=[1, "infinity"])

# ---- Step 2: The product of a series
# 1/2 times 2/3 times 3/4 and so on up to n, as a formula of n. make_simpler() then writes it as 1 / (n + 1).
# SymPy job: exact products (product).
product = sdata.find_product_of_series("k/(k + 1)", between=[1, "n"])
product.make_simpler(by="gamma functions")

# ---- Step 3: A path from how fast it changes
# A population grows fast at first and slows near 1000, the most the place can hold. at_start= gives the start
# and known= the growth rate and the limit.
# SymPy job: reading the equation (sympify); the path is worked out step by step by SciPy (solve_ivp).
growth = sdata.find_path_over_time("dN/dt = r * N * (1 - N / K)", at_start={"N": 10}, between=[0, 50],
                                   known={"r": 0.3, "K": 1000}, time_step=0.5)
growth.show_last_rows(3)

# ---- Step 4: List the ways to choose
# Every way to choose 2 of 4 people for a team, when the order does not matter.
# SymPy job: listing subsets (subsets).
teams = sdata.list_ways_to_choose(2, out_of=["Ana", "Ben", "Chen", "Dina"])
teams.show()

# ---- Step 5: List the ways in order
# Every way to give a first and a second prize to 2 of 3 people.
# SymPy job: listing ordered choices (variations).
prizes = sdata.list_ways_to_order(2, out_of=["Ana", "Ben", "Chen"])
prizes.show()

# ---- Step 6: Every size at once
# Every team that can be made from 3 people, from nobody to all three: 8 ways, the smallest first.
# SymPy job: the power set (subsets for each size).
teams = sdata.list_ways_to_choose(how_many="all sizes", out_of=["Ana", "Ben", "Chen"])
teams.show()

# ---- Step 7: Count every size at once
# With 10 toppings, how many different pizzas can be made, from none to all ten? 2 to the power 10.
# SymPy job: counting the power set (2**n).
sdata.count_ways_to_choose(how_many="all sizes", out_of=10)


# ---- What you learned
# You can find the exact sum and product of a series, the path of a value over time, and list every way to
# choose and to order.
