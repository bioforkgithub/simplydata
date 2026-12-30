"""Understanding 103 Packages, chapter 1: simplydata and pandas
Program 11 of 16: Dates and times

What pandas is for: pandas works with tables. A table has rows and columns, like a sheet in Excel. With pandas
you can read a table from a file, look at it, choose rows and columns, clean it, sum it up, join it with
another table and save it again.

What this program does: It works with dates: a run of dates, missing dates, rounding dates, changing a part of
a date, time zones, and the time between dates.

Read it from the first line to the last. Each step says in plain words what it does and which pandas job it
is. You do not need to know pandas to read it. Run it with: python programs/pandas/11_dates_and_times.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table river: the water level and the nitrate of a river, measured every day for two
# years at two made-up stations.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("river")
table.show_first_rows(3)

# ---- Step 2: Make a run of dates
# This makes a new table with one column of dates: 4 dates, one week apart. every= can also be "day", "month",
# "working day" and more.
# pandas job: making a regular run of dates.
sdata.make_run_of_dates("2024-01-01", how_many=4, every="week")

# ---- Step 3: Add the missing dates
# The river was measured every day, but some days are missing. This adds a row for each missing day at each
# station. The new rows have empty readings, so the gaps are easy to see.
# pandas job: filling in the missing dates of a time series.
table.add_missing_dates("date", every="day", for_each_group_in="station")
table.count_empty_cells_in()

# ---- Step 4: Round the dates
# This rounds every date down to the first day of its month, so all readings of one month share one date.
# pandas job: rounding dates down to the month.
table.round_dates_in("date", down_to="month")
table.show_first_rows(3)
table.undo()

# ---- Step 5: Change one part of each date
# This sets the day of every date to 15 and keeps the year and the month, so each reading moves to the middle
# of its month.
# pandas job: replacing a part of a date.
table.change_part_of_date_in("date", part="day", to=15)
table.show_first_rows(3)
table.undo()

# ---- Step 6: Change the time zone
# The readings were taken at midnight, Oslo time. This changes the times to UTC: in winter, midnight in Oslo
# is 23:00 UTC on the day before.
# pandas job: converting times to another time zone.
table.change_time_zone_in("date", to="UTC", recorded_in="Europe/Oslo")
table.show_first_rows(3)
table.undo()

# ---- Step 7: Add the time followed and whether an event happened
# This step types a small table of three patients: the day each came into hospital, the day each went home,
# and the day an infection was found. It adds the days each patient was followed, and 1 when the infection
# came before going home.
# pandas job: working out the time between dates.
stays = sdata.table({"admitted": ["2026-03-01", "2026-03-02", "2026-03-05"],
                     "discharged": ["2026-03-09", "2026-03-06", "2026-03-20"],
                     "infection": ["2026-03-04", None, None]})
stays.turn_into_dates("admitted")
stays.turn_into_dates("discharged")
stays.turn_into_dates("infection")
stays.add_time_and_event_columns(from_date="admitted", to_date="discharged", event_date="infection")
stays.show()


# ---- What you learned
# You can make a run of dates, add missing dates, round dates, change one part of each date, change the time
# zone, and work out the time followed from date columns.
#
# More ways to use these words: add_missing_dates() takes with_the="nearest" to fill the new rows, and
# round_dates_in() takes to_the="hour" and up_to=.
