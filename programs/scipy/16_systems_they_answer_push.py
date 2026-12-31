"""Understanding 103 Packages, chapter 8: simplydata and SciPy
Program 16 of 21: Systems: how they answer a push

What SciPy is for: SciPy is a toolbox for science. It has the statistical tests, the named distributions (like
the normal curve), ways to fit lines and curves, to solve equations, to find areas, to filter signals and to
work with grids as matrices or as pictures.

What this program does: It makes a system and finds how it answers a step, a kick, any input and each
frequency, looks at its poles and zeros, and changes it.

Read it from the first line to the last. Each step says in plain words what it does and which SciPy job it is.
You do not need to know SciPy to read it. Run it with: python programs/scipy/16_systems_they_answer_push.py
"""
import simplydata as sdata


# ---- Step 1: Make a system
# A system turns an input into an output, as a car spring turns a bump into a bounce. Its formula is written
# in s.
# SciPy job: a linear system (lti).
spring = sdata.system("1 / (s**2 + 2*s + 5)")

# ---- Step 2: The answer to a step
# The input jumps from 0 to 1 and stays there. The output rises, swings a little and settles.
# SciPy job: the step response (step).
spring.find_step_response(until=10)

# ---- Step 3: The answer to a kick
# A short kick at time 0: the output starts at 0, swings up to its highest point after about half a second,
# and dies away.
# SciPy job: the impulse response (impulse).
spring.find_impulse_response(until=10)

# ---- Step 4: The answer to any input
# Here the input is a square wave that jumps between 1 and -1. The output follows it with a delay.
# SciPy job: simulating a system (lsim).
push = sdata.make_wave("square", frequency=0.2, time_step=0.05, how_many=400)
answer = spring.find_response_to(push)
answer.show_last_rows(3)

# ---- Step 5: How much of each frequency gets through
# The gain says how much of each frequency passes, and the phase how much it is delayed.
# SciPy job: the frequency response (bode).
bode = spring.find_frequency_response(between=[0.1, 100])
bode.show_first_rows(3)

# ---- Step 6: The poles
# The poles are where the bottom of the formula is 0. They set how the system moves.
# SciPy job: the poles of a system (lti poles).
spring.find_poles()

# ---- Step 7: The zeros
# The zeros are where the top of the formula is 0. This formula has 1 on top, so it has none.
# SciPy job: the zeros of a system (lti zeros).
spring.find_zeros()

# ---- Step 8: Check if the system settles
# A system is stable when every pole has a negative real part, so the output settles.
# SciPy job: checking the poles.
spring.check_if_stable()

# ---- Step 9: The system in steps of time
# A computer reads and acts in steps. This writes the same system in steps of 0.1 seconds, and its poles
# change with it.
# SciPy job: turning a system into discrete time (cont2discrete).
in_steps = spring.turn_into_steps(time_step=0.1)
in_steps.find_poles()

# ---- Step 10: The system as a table
# form="state space" gives the matrices of the system, one number in each row.
# SciPy job: the state-space form (tf2ss).
print(spring.turn_into_table(form="state space"))

# ---- Step 11: Move the poles
# Feedback can move the poles. Poles at -2 and -3 make a system that settles fast and does not swing.
# SciPy job: pole placement (place_poles).
faster = spring.move_poles_to([-2, -3])
faster.find_poles()


# ---- What you learned
# You can make a system, find its step, impulse and frequency responses and its answer to any input, find its
# poles and zeros, check if it settles, write it in steps or as a table, and move its poles.
