"""Understanding 103 Packages, chapter 6: simplydata and NumPy
Program 9 of 16: Random picks, going back, and handing over

What NumPy is for: NumPy works with numbers that are not in a table: a list of numbers, a grid of numbers
(rows and columns) or a block of numbers with more directions. It does maths on all the numbers at once, very
fast.

What this program does: It picks numbers at random, takes steps back and puts them back, lists the steps,
starts again, copies the numbers, and hands them to NumPy.

Read it from the first line to the last. Each step says in plain words what it does and which NumPy job it is.
You do not need to know NumPy to read it. Run it with: python programs/numpy/09_random_picks_going_back.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table weather: the temperature, the rain and the wind in three made-up cities in
# each month.
# NumPy job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("weather")
table.show_first_rows(3)

# ---- Step 2: Pick numbers at random
# make_random_picks() picks 5 temperatures at random, putting each one back, so one can come up twice. This is
# how a bootstrap sample is made.
# NumPy job: picking random items from an array (random choice).
temperatures = table.get_column("temperature")
picks = temperatures.make_random_picks(how_many=5, with_seed=1)
picks.show()

# ---- Step 3: Take a step back
# This adds 100 to every temperature, and undo() takes that step back.
# NumPy job: going back to the array before the last change.
temperatures.add(100)
temperatures.undo()
temperatures.show_first_numbers(3)

# ---- Step 4: Put the step back
# redo() puts back the step that undo() took back.
# NumPy job: doing the last change again.
temperatures.redo()
temperatures.show_first_numbers(3)

# ---- Step 5: List the steps
# show_steps() lists every change made to the numbers, in order.
# NumPy job: listing the changes made to an array.
temperatures.show_steps()

# ---- Step 6: Start again
# start_again() goes back to the numbers as they were at the start.
# NumPy job: going back to the first array.
temperatures.start_again()
temperatures.show_first_numbers(3)

# ---- Step 7: Make a copy
# make_copy() gives a second list that is free of the first: doubling the temperatures leaves the copy as it
# was.
# NumPy job: copying an array.
backup = temperatures.make_copy()
temperatures.times(2)
backup.show_first_numbers(3)

# ---- Step 8: Hand the numbers to NumPy
# as_numpy() gives the numbers as a plain NumPy array, for another Python tool. Nothing in this book needs it.
# NumPy job: giving back the ndarray itself.
array = backup.as_numpy()


# ---- What you learned
# You can pick numbers at random, undo and redo a step, list the steps, start again, make a copy, and get the
# plain NumPy array.
