"""Understanding 103 Packages, chapter 0: Before you start: simplydata's own words
Program 2 of 2: The 30-day guide

What simplydata is for: These words belong to simplydata itself. They do not hand work to another package.
They help you find words, read lessons, follow the 30-day guide and see which packages did the work.

What this program does: It follows the 30-day guide: it starts the guide, shows the next day, looks at any day
and its answers, and moves on to the next day.

Read it from the first line to the last. Each step says in plain words what it does and which simplydata job
it is. You do not need to know simplydata to read it. Run it with: python
programs/simplydata/02_30_day_guide.py
"""
import simplydata as sdata


# ---- Step 1: Start the 30 days
# The 30-day guide gives you about an hour of work a day: questions on earlier days, lessons and a task. This
# starts it. It keeps the day you started in a small file on your computer, and nothing is sent anywhere.
# simplydata's own job: starting the 30-day guide.
sdata.start_30_days()

# ---- Step 2: See today's day
# This shows the day to do next: warm-up questions, what to do and a task. A day you miss is never lost,
# because it carries on where you stopped.
# simplydata's own job: showing the next day of the guide.
sdata.show_today()

# ---- Step 3: Look at any day
# This shows day 5 without changing where you are. sdata.show_day() on its own lists all the days, with a tick
# for each day you have opened.
# simplydata's own job: showing one day of the guide.
sdata.show_day(5)

# ---- Step 4: See the answers
# This gives a worked answer to the task of day 1. From day 2 on there are also answers to the warm-up
# questions. Try the task yourself first.
# simplydata's own job: showing the answers of one day.
sdata.show_answers(1)

# ---- Step 5: Go on to the next day now
# You do not have to wait for tomorrow. This opens the next day now, so you can do two days in one go.
# simplydata's own job: moving on to the next day of the guide.
sdata.go_to_next_day()


# ---- What you learned
# You can start the 30-day guide, see the day to do next, look at any day, see the answers of a day, and go on
# to the next day without waiting.
#
# More ways to use these words: sdata.start_30_days(track="beginner") starts with just enough Python, and
# sdata.show_today(follow_calendar=True) jumps to the day of the calendar.
