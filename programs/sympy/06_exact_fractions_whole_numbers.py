"""Understanding 103 Packages, chapter 10: simplydata and SymPy
Program 6 of 7: Exact fractions and whole numbers

What SymPy is for: SymPy does exact maths with letters, the way you do it on paper. It keeps 1/3 as 1/3, not
0.333. It can make a formula simpler, find its slope and its area, solve it, and work with whole numbers and
grids exactly.

What this program does: It shows numbers as exact fractions, checks for primes, finds prime factors and other
facts of whole numbers.

Read it from the first line to the last. Each step says in plain words what it does and which SymPy job it is.
You do not need to know SymPy to read it. Run it with: python
programs/sympy/06_exact_fractions_whole_numbers.py
"""
import simplydata as sdata


# ---- Step 1: Show numbers as fractions
# 0.25 is 1/4 and 0.125 is 1/8. The numbers themselves do not change.
# SymPy job: turning decimals into exact fractions (nsimplify).
shares = sdata.number_list([0.25, 0.5, 0.125])
shares.show_as_fraction()

# ---- Step 2: Check which numbers are prime
# A prime can be divided only by 1 and itself. 561 looks prime but is 3 times 11 times 17.
# SymPy job: testing for primes (isprime).
numbers = sdata.number_list([2, 9, 11, 561])
numbers.check_if_prime()

# ---- Step 3: The prime factors
# 360 is 2 times 2 times 2, times 3 times 3, times 5.
# SymPy job: factoring whole numbers (factorint).
whole = sdata.number_list([12, 35, 360])
whole.find_prime_factors()

# ---- Step 4: Each prime once
# show="different primes" lists each prime once, without how many times it divides the number.
# SymPy job: the different prime factors (primefactors).
whole.find_prime_factors(show="different primes")

# ---- Step 5: A fact of whole numbers
# The divisors of 28 add up to 28 without the number itself, so 28 is a perfect number.
# SymPy job: number theory (divisors).
perfect = sdata.number_list([12, 28])
perfect.find_number_fact("divisors")

# ---- Step 6: Change miles into kilometres, exactly
# SymPy knows that a mile is exactly 1.609344 km, so 26.2 miles are exactly 42.1648128 km. A marathon is
# 42.195 km, so 26.2 miles is a rounded number.
# SymPy job: changing units with the exact factor (convert_to).
race = sdata.number_list([1, 13.1, 26.2])
race.change_unit(to="km", recorded_in="miles")
race.show()


# ---- What you learned
# You can show numbers as fractions, check which are prime, find their prime factors, with or without how many
# times each divides, and find facts such as the divisors.
