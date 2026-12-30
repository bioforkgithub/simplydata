"""Understanding 103 Packages, chapter 17: simplydata and R: Survival and competing risks
Program 2 of 2: Competing risks

What these R packages are for: These R packages follow people over time until something happens, compare
groups, allow for other columns, and handle a second kind of event that stops the first (competing risks).

What this program does: It follows hospital patients until resistant bacteria are found or they go home, finds
and draws the risk, compares wards and fits the Fine-Gray model.

Read it from the first line to the last. Each step says in plain words what it does and which R job it is. You
do not need to know R to read it. Run it with: python programs/r_survival/02_competing_risks.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table and make the time and event columns
# This reads the practice table admissions: made-up hospital stays, with the day resistant bacteria (ESBL)
# were first found and the day of going home. It then makes one time and one event column.
# pandas job: reading a table from a file, and working out times between dates.
table = sdata.get_example("admissions")
table.add_time_and_event_columns(from_date="admitted", event_date="first_esbl", competing_with="discharged")
table.show_first_rows(3)

# ---- Step 2: The risk of resistant bacteria by day 30
# Going home first stops a patient from catching resistant bacteria in hospital. This gives the risk by day 30
# in each ward, with going home as a competing event.
# R (survival) job: cumulative incidence with competing risks (survfit with several events).
table.find_risk_over_time(time="time", event="event", value="first_esbl", competing_with="discharged",
                          for_each_group_in="ward", at_time_points=[30])

# ---- Step 3: Draw risk curves
# A risk curve rises from 0: the chance of having had the event by each day. Here going home only ends the
# time a patient is watched, so the curves rise too high: at home a patient can no longer catch the bacteria
# in hospital.
# R (survival) job: drawing cumulative incidence curves (survfit).
risk = sdata.chart(table)
risk.draw_risk_curves(time="time", event="event", value="first_esbl", colour="ward")
risk.save("risk_without_competing.png")

# ---- Step 4: Draw risk curves with a competing event
# Now going home counts as an event of its own that can come first. These curves are lower, and they are the
# ones to report.
# R (survival) job: drawing cumulative incidence curves with competing risks (survfit with several events).
risk = sdata.chart(table)
risk.draw_risk_curves(time="time", event="event", value="first_esbl", competing_with="discharged", colour="ward")
risk.save("risk_with_competing.png")

# ---- Step 5: Compare the risk between wards
# Gray's test compares the risk curves of the wards, with going home as a competing event.
# R (cmprsk) job: Gray's test (cuminc).
table.compare_survival(time="time", event="event", value="first_esbl", competing_with="discharged",
                       for_each_group_in="ward")

# ---- Step 6: Which columns go with a higher risk
# The Fine-Gray model gives a ratio for each column, for the risk of the event when the competing event is
# allowed for.
# R (cmprsk) job: the Fine-Gray model (crr).
table.explain_survival(time="time", event="event", value="first_esbl", competing_with="discharged",
                       using=["age"], test_method="fine-gray")


# ---- What you learned
# You can find the risk of an event when another event can come first, draw risk curves with and without the
# competing event, compare groups with Gray's test, and fit the Fine-Gray model.
