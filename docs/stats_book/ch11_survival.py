"""Chapter 11 of "Statistics with simplydata": survival.

One Entry per method (docs/stats_book/plan.py says what an entry holds). The code of each entry is taken by key from
an example that a test already runs; the text is written for this book (CC BY 4.0, docs/stats_book/LICENSE).
"""

from __future__ import annotations

from stats_book.plan import Entry

ENTRIES = [
    # ---------------------------------------------------------------- setting up: time and event columns
    Entry(
        keys=("table.add_time_and_event_columns",),
        checklist=("S06",),
        title="Time and event columns from dates: follow-up, censoring and person-time",
        question="My table has dates of admission, discharge and infection. How do I get each patient's time "
                 "followed, and whether the event happened?",
        idea=(
            "Hospital records rarely hold a time. They hold dates. Take a patient admitted on 3 January and sent "
            "home on 12 January, with no infection. She was followed for 9 days without the event. Another patient "
            "grew ESBL-producing bacteria (germs that resist many common antibiotics) on day 4. His follow-up ends "
            "at the event. add_time_and_event_columns "
            "turns the dates into two new columns. The column \"time\" holds the days from the start to the first "
            "end date. The column \"event\" holds 1 when the event date came first, and 0 when it did not. A row "
            "with 0 is censored. You know the patient was free of the event up to that time, but not after. A "
            "censored time is not an event time. It must not be dropped either, because it holds real information. "
            "The methods of this chapter assume that censoring has nothing to do with the chance of the event. An "
            "empty event date means no event. unit= counts weeks, months or years instead of days. The printout "
            "adds up the person-time: the time of all patients together (chapter 6)."
        ),
        use_when=(
            "Your table has a start date, an end date, and the date of the event when it happened.",
            "You want a time column and an event column for the other words of this chapter.",
            "You want person-time for a rate, as table.find_rate_of gives it (chapter 6).",
        ),
        not_when=(
            "Your table already has a time column and an event column. Go straight to "
            "table.find_survival_over_time (this chapter).",
            "Another event can stop the one you study, such as going home before an infection, and you want the "
            "risk. Use competing_with= and table.find_risk_over_time (this chapter).",
            "The event can happen many times to one person. This word keeps only the first; count all events per "
            "time with table.find_rate_of (chapter 6).",
        ),
        code=("help:table.add_time_and_event_columns",),
        reading=(
            "The first line says how \"time\" was made. It runs from admission to the first of the ESBL date and "
            "discharge. The second line says that \"event\" is 1 in 22 of the 300 rows. Those patients grew "
            "ESBL-producing bacteria while in hospital. The other 278 went home without it, so their times are "
            "censored. For a rate per patient-day, that is right. For the chance of ESBL by a given day, going "
            "home is a competing event. A later entry of this chapter deals with that. The third line adds up the time: 2,338 patient-days in all. The code then hands the new "
            "columns to find_rate_of. In intensive care, 14 events in 1100 days give 12.7 per 1000 patient-days "
            "(95 % CI 6.96 to 21.4). In surgery, 8 events in 1238 days give 6.46 per 1000 (95 % CI 2.79 to 12.7). "
            "Whether the two rates differ needs a test of its own: table.compare_rates (chapter 6). In a report, "
            "write it like this. \"Follow-up ran from admission to the first ESBL-positive culture or discharge. "
            "In 2,338 patient-days, 22 patients acquired ESBL-producing bacteria.\""
        ),
        references=("klein2003", "garwood1936"),
        terms=("event", "follow-up", "censoring"),
        further=(
            "A study follows people over time. It waits for something to happen, such as an infection. That "
            "something is called the event.",
            "Not everyone has the event while you watch. Some move away. Some are still well when the study "
            "ends. For them you know one thing: the event had not happened by their last day.",
            "Their time is called censored. It is a real piece of information, not a gap. A patient who stayed well "
            "for 30 days tells you more than one who stayed well for 2 days.",
            "So keep these rows. Do not count their last day as an event either. The methods in this chapter use "
            "each kind of row in the right way.",
            "They rest on one promise. Being censored must have nothing to do with the chance of the event, once "
            "the columns in the model are taken into account. If the sickest patients leave the study early, that "
            "promise breaks.",
        ),
    ),
    # ---------------------------------------------------------------- survival curves
    Entry(
        keys=("table.find_survival_over_time",),
        checklist=("P01", "P02"),
        title="Survival curves: the Kaplan-Meier estimate and the median survival time",
        question="What share of patients are still alive at each time, and how long until half of them have died?",
        idea=(
            "Say 10 patients are followed. One dies on day 50, when all 10 are still followed. The share alive "
            "drops to 9 in 10. One patient leaves the study on day 80, still alive. Then one dies on day 120, when 8 "
            "are followed. Now 7 of those 8 live on, so the share becomes 9 in 10 times 7 in 8, about 0.79. The "
            "Kaplan-Meier estimate multiplies these steps "
            "together. Each step uses only the patients still followed at that time: the number at risk. So a "
            "censored patient counts fully until she leaves, and then drops out. The result is the survival curve. "
            "It is a staircase that starts at 1 and steps down at each death. find_survival_over_time gives the "
            "curve of each group, with a 95 % interval worked out as R's survfit does. It also gives the "
            "median survival time: the first time the curve reaches one half. If the curve stays at exactly one "
            "half for a while, the median is the middle of that stretch, as in R. Its interval comes from the interval "
            "of the curve. When the curve never falls to one half, the median is not reached. Deaths on the same day are "
            "taken together, and the order of the rows does not matter. A related curve, the Nelson-Aalen "
            "cumulative hazard, is not in simplydata yet."
        ),
        use_when=(
            "Each row has a time and says whether the event happened by then.",
            "Some times are censored: the patient was still free of the event when follow-up ended.",
            "You want the share without the event over time, and the median time, for each group.",
        ),
        not_when=(
            "You want to test whether the curves of groups differ. Use table.compare_survival (this chapter).",
            "Another event can come first and stop the one you study. Use table.find_risk_over_time with "
            "competing_with= (this chapter).",
            "Patients came under watch some time after the clock started. Add followed_from= (this chapter).",
            "No time is censored and you only want the middle value. Use table.find_median_of (chapter 1).",
        ),
        code=("help:table.find_survival_over_time",),
        reading=(
            "The first line says that 59 of the 120 patients died. The other 61 count as censored at their last "
            "day. The next lines give the median time of each group. With the new medicine, half the patients had "
            "died by day 706. Its interval runs from 486 days to not reached. The upper edge of the curve's band "
            "never fell to one half, so the top of the interval is unknown. With usual care, the median is 545 "
            "days, from 394 days to not reached. Each line also counts the patients and the deaths. With the new "
            "medicine, 25 of 60 died. With usual care, 34 of 60 died. This entry does not test the gap between "
            "the groups. The next entries draw the curves and test them. In a report, write it like this. "
            "\"Median survival was 706 days with the new medicine (95 % CI 486 to not reached). It was 545 days "
            "with usual care (95 % CI 394 to not reached).\""
        ),
        references=("kaplan1958", "klein2003", "therneau2000"),
        terms=("survival curve", "Kaplan-Meier estimate", "number at risk", "median survival time"),
        further=(
            "Picture a staircase. It starts at the top, where everyone is alive. Each time someone dies, it steps "
            "down.",
            "The size of each step depends on how many people were still being watched. One death among 10 people "
            "is a big step. One death among 100 is a small one.",
            "People who leave the study early, still alive, do not make a step. They simply stop being counted "
            "from then on. Up to that day, they helped to make each step smaller.",
            "The median is the time where the staircase crosses one half. By then, half the people have had the "
            "event. If the staircase never gets that low, the median is not reached. That is not a fault. More than "
            "half were simply still free of the event when the study ended.",
        ),
    ),
    Entry(
        keys=("draw_survival_curves",),
        checklist=("P07",),
        title="Drawing survival curves: bands, censor marks and the number at risk",
        question="How do I draw survival curves so that readers see how sure they are, and how many patients are "
                 "left?",
        idea=(
            "A survival curve is easiest to read as a picture. draw_survival_curves draws one staircase for each "
            "group. Small ticks mark the censored patients, at the time they left. with_confidence_band=True "
            "shades the 95 % interval around each curve. with_at_risk_table=True writes the number at risk under "
            "the time axis. That is how many patients were still followed at each mark of the axis. These two "
            "matter. Late in follow-up, few patients are left, and one death can make a big drop. Without the band "
            "and the numbers at risk, such a drop looks as firm as the early part of the curve. Good-practice "
            "papers on trial plots ask for both. simplydata draws them only when you ask, so the plain picture stays simple. "
            "The numbers are those of find_survival_over_time. draw_risk_curves draws the same curves the other "
            "way up: the share who have had the event, rising from 0."
        ),
        use_when=(
            "You want to show survival over time for one group or several.",
            "You report a trial or a cohort, where readers expect the curves with the numbers at risk.",
            "You want to see where the curves part, where they cross, and where they rest on few patients.",
        ),
        not_when=(
            "You want a test of whether the curves differ. Use table.compare_survival (this chapter).",
            "Another event can come first. Use chart.draw_risk_curves with competing_with= (this chapter).",
            "You want curves adjusted for other columns. Use allowing_for= (this chapter); such curves have no "
            "number at risk.",
        ),
        code=("help:draw_survival_curves",),
        reading=(
            "Each group has its own staircase, with its band shaded in the same colour. The curve of the new "
            "medicine lies above that of usual care for most of the follow-up. The bands overlap almost "
            "everywhere. The table under the axis starts with 60 patients in each group. By day 600, 20 patients "
            "are still followed with the new medicine and 22 with usual care. By day 1000, only 4 and 2 are left. "
            "The last drop of usual care, after day 1000, rests on 2 patients. Its band is very wide there. So do "
            "not read much into the right end of the curves. The ticks show censored patients all along the "
            "follow-up. In a report, write it like this. \"Figure 1 shows Kaplan-Meier curves with 95 % confidence "
            "bands. The numbers at risk are given below the time axis.\""
        ),
        references=("kaplan1958", "pocock2002", "morris2019"),
        terms=("censor mark",),
        further=(
            "A curve alone hides how far each part of it can be trusted.",
            "At the start, all patients are watched, and each step is small and firm. Near the end, only a "
            "handful are left. One death among 3 people drops the curve by a third.",
            "The shaded band shows this. It is narrow where many patients are watched, and wide where few are.",
            "The numbers under the axis show it too. They count the patients still watched at each time. When the "
            "count is small, the curve there is little more than a guess.",
            "The small ticks on the curve mark people who left the study at that time, still free of the event.",
        ),
    ),
    Entry(
        keys=("table.find_survival_over_time at_time_points=", 'table.find_survival_over_time test_method="life table"'),
        checklist=("P06",),
        title="Survival at chosen times and by intervals: reading the curve, and the actuarial life table",
        question="What share are still alive at one year and at two years, and what does a classic life table show?",
        idea=(
            "Papers often give survival at fixed times, such as one year. at_time_points= reads the curve at the "
            "times you name. The curve is flat between deaths. So the value at day 365 is the value after the last "
            "death on or before it. Each time comes with its 95 % interval and the number still followed. A time "
            "after a group's last follow-up is left empty, not carried on. The life table is an older way. It cuts "
            "time into intervals, such as years. test_method=\"life table\" counts, for each interval, the "
            "patients at its start, those lost and those with the event. Patients lost during an interval count as "
            "followed for half of it. That is the actuarial assumption. The survival at the start of each interval "
            "comes from these counts, as R's KMsurv gives it. Use it when every time is known only to the year, or "
            "another fixed block shared by all. The intervals must start at 0. Sometimes each patient has visits "
            "of their own, and the event lies somewhere between two of them. Such interval-censored times need "
            "other methods, which are not in simplydata yet."
        ),
        use_when=(
            "You want survival at times chosen beforehand, such as 1 and 2 years.",
            "A paper or a protocol asks for survival at named times.",
            "For the life table: every time is known only to the year, or another fixed block shared by all.",
        ),
        not_when=(
            "You want the whole curve. Use table.find_survival_over_time without at_time_points= (this chapter).",
            "You want one number for the curve up to a time. Use average_time_up_to= (this chapter).",
            "You know each exact time. The Kaplan-Meier curve of table.find_survival_over_time uses more of the "
            "data than test_method=\"life table\" (this chapter).",
        ),
        code=("underneath:table.find_survival_over_time at_time_points=",
              'underneath:table.find_survival_over_time test_method="life table"'),
        reading=(
            "The first part reads the curves at 365 and 730 days. With the new medicine, 76.0 % were alive at one "
            "year (95 % CI 65.8 % to 87.9 %). 37 patients were still followed then. At two years it was 50.0 %, "
            "with only 13 still followed. With usual care, 64.3 % were alive at one year and 39.0 % at two years. "
            "The code keeps one row: the new medicine at 365 days. The second part is the life table, with yearly "
            "intervals. In the first year of the new medicine, 60 patients started, 9 were lost and 14 died. The 9 "
            "lost count as followed for half the year, so 55.5 were at risk in effect. Survival at the start of "
            "the second year is 0.748. That is close to the 76.0 % of the Kaplan-Meier curve. In a report, write "
            "it like this. \"One-year survival was 76.0 % (95 % CI 65.8 % to 87.9 %) with the new medicine. It was "
            "64.3 % (95 % CI 53.2 % to 77.9 %) with usual care.\""
        ),
        references=("kaplan1958", "cutler1958", "klein2003"),
        terms=("life table", "actuarial assumption", "interval-censored time"),
        further=(
            "A survival curve has a value at every time. Often you need only one or two of them, such as the share "
            "still alive after one year.",
            "To find it, go along the time axis to one year and read the height of the staircase. The staircase is "
            "flat between deaths, so you take the last step before that day.",
            "Before computers, people made life tables instead. They cut time into blocks, such as years. For each "
            "block they counted who started it, who died in it and who left it.",
            "Those who left during a block were counted as present for half of it. That is a fair guess when you do "
            "not know the exact day. When you do know it, the staircase uses it, and is more exact.",
        ),
    ),
    # ---------------------------------------------------------------- comparing curves
    Entry(
        keys=("table.compare_survival",),
        checklist=("P03",),
        title="Comparing survival curves: the log-rank test",
        question="Do patients on the new medicine live longer than patients on usual care?",
        idea=(
            "Two survival curves never match exactly, even when two treatments work the same. The log-rank test "
            "asks if the gap is bigger than chance would give. It goes through the deaths one at a time. At each "
            "death, it looks at who was still followed in each group. If the groups were alike, the death would "
            "fall in each group in proportion to its patients at risk. Say 30 patients are followed with the new "
            "medicine and 20 with usual care. Then a death is expected to come from the new medicine 3 times in 5. "
            "Adding these up over all deaths gives the expected deaths of each group. The test compares them with "
            "the deaths seen. It gives every death the same weight, early or late. It has the best chance of "
            "finding a gap when one group's risk is a steady multiple of the other's. When curves cross, it can "
            "miss a real difference. Deaths on the same day are handled as R's survdiff does. The order of the rows "
            "does not matter."
        ),
        use_when=(
            "You compare the whole survival curves of two groups or more.",
            "Some times are censored, and censoring has nothing to do with the chance of the event.",
            "The risk in one group is roughly a steady multiple of the risk in the other.",
        ),
        not_when=(
            "A column such as age goes with both the group and survival. Use allowing_for= on "
            "table.compare_survival, or table.explain_survival (this chapter).",
            "You want the size of the difference, not only a p-value. Use table.explain_survival for a hazard ratio, "
            "or average_time_up_to= (this chapter).",
            "The curves cross. The log-rank test may then miss the gap; compare average_time_up_to= instead (this "
            "chapter).",
            "Another event can come first. Use Gray's test: competing_with= on table.compare_survival (this "
            "chapter).",
        ),
        code=("help:table.compare_survival",),
        reading=(
            "The first line repeats how the event was read. The second line holds the heart of the test. With the "
            "new medicine, 25 patients died, against 29.7 expected if the groups were alike. With usual care, 34 "
            "died, against 29.3 expected. So usual care had a few more deaths than expected. If there were truly "
            "no difference, a gap this big or bigger would turn up in about 22 studies of 100 (p = 0.216). "
            "That is not rare, so nothing here argues that the treatments differ. But the test does not show that "
            "they are the same. With 59 deaths, a modest benefit could be missed. The last line names the test: "
            "chi-square = 1.53 with 1 degree of freedom, as R's survdiff gives. In a report, write it like this. "
            "\"Survival did not differ clearly between the new medicine and usual care (log-rank test, chi-square = 1.53, df = 1, "
            "p = 0.216).\""
        ),
        references=("mantel1966", "peto1972"),
        terms=("log-rank test", "expected events"),
        further=(
            "Two groups of patients are followed. In one, more die early. Is the treatment worse, or was it bad "
            "luck?",
            "The test plays a fair game. At each death, it asks which patients could have died at that moment. If "
            "the treatment made no difference, the death was as likely to strike any one of them as any other.",
            "So a group with more patients still watched should get more of the deaths. The test works out how "
            "many deaths each group should have had. Then it compares this with how many it really had.",
            "A small gap between seen and expected is what chance gives. A large gap is hard to explain by chance "
            "alone. The p-value says how often chance alone would give a gap this large or larger.",
        ),
    ),
    Entry(
        keys=("table.compare_survival allowing_for=",),
        checklist=("P08",),
        title="Comparing survival within groups of similar patients: the stratified log-rank test",
        question="Do the treatments differ when patients are compared only with others of a similar age?",
        idea=(
            "Age changes survival a lot. Say one treatment group happened to be older. The log-rank test would then "
            "mix the effect of age with that of the treatment. allowing_for= splits the patients into strata, such "
            "as 70 or under and over 70. A stratum is a group of similar rows. Within each stratum, the test counts "
            "the deaths seen and expected, as the plain log-rank test does. Then it adds them up over the strata. "
            "So patients are only ever compared with others of their own stratum. Each stratum may have a curve of "
            "its own shape. The test has the most power when the treatment works the same way in each stratum. The "
            "column must hold groups, not numbers. Here table.add_group_column first cuts age into two groups. "
            "Weighted log-rank tests give early or late deaths more weight. They are not in simplydata yet, and "
            "the appendix names a package that has them."
        ),
        use_when=(
            "A column of groups, such as age group or hospital, changes survival a lot.",
            "You want the treatment groups compared only within each of its groups.",
            "Each stratum has enough deaths to count.",
        ),
        not_when=(
            "The column to allow for is a number, such as age. Cut it into groups with table.add_group_column, or "
            "use table.explain_survival (this chapter).",
            "You want to allow for several columns at once. Use table.explain_survival (this chapter).",
            "Patients come in clusters, such as hospitals, and you want that in the wobble. Survival with clusters "
            "is not in simplydata yet; grouped_by= on table.explain does it for other outcomes (chapter 12).",
        ),
        code=("underneath:table.compare_survival allowing_for=",),
        reading=(
            "The first line counts the age groups: 83 patients were 70 or under and 37 were over 70. Within these "
            "groups, 25 patients died with the new medicine, against 29.4 expected. With usual care, 34 died, "
            "against 29.6 expected. The plain test of the previous entry expected 29.7 and 29.3. So allowing for age "
            "changed little here. Say there were truly no difference within the age groups. Then a gap this big or "
            "bigger would turn up in about 24 studies of 100 (p = 0.244). Nothing here argues for a "
            "difference. The last line gives chi-square = 1.35 with 1 degree of freedom, as R's survdiff with "
            "strata gives. In a report, write it like this. \"Within age groups (70 or under, over 70), survival "
            "did not differ clearly between treatments (stratified log-rank test, p = 0.244).\""
        ),
        references=("kalbfleisch2002", "klein2003"),
        terms=("stratum", "stratified log-rank test"),
        further=(
            "Older patients die sooner, whatever their treatment. Say most older patients ended up in one group. "
            "That group would look worse, even if its treatment were just as good.",
            "Strata fix this by comparing like with like. Young patients are compared only with young patients, "
            "and old with old.",
            "The test counts the deaths seen and expected in each stratum, then adds them up. The age mix of the "
            "groups no longer matters.",
            "In a fair trial, where chance decides the treatment, the groups are usually alike already. Strata then "
            "mostly make the test a little sharper.",
        ),
    ),
    # ---------------------------------------------------------------- the Cox model
    Entry(
        keys=("table.explain_survival", 'table.explain_survival empty_cells="multiple imputation"'),
        checklist=("P04", "P05", "P16"),
        title="Explaining survival with several columns: the Cox model and hazard ratios",
        question="How much does each column, such as treatment or age, change the risk of dying at any moment?",
        idea=(
            "The hazard is the risk of the event at a given moment, for someone still free of it. Think of it as a "
            "speed: a higher hazard means the event tends to come sooner. The Cox model says each column "
            "multiplies the hazard by a fixed number, its hazard ratio. A hazard ratio of 2 for usual care means "
            "this. At any moment, the death rate with usual care is twice that with the new medicine. It is not "
            "the chance of dying by the end. The model leaves the shape of the hazard over time free. Its one big "
            "promise is proportional hazards: each ratio stays the same over time. explain_survival checks this "
            "promise with R's cox.zph, and prints a note only when a column fails. It also gives Harrell's C, a "
            "score of how well the model puts patients in the order they died. When deaths share a day, Efron's "
            "method treats their order as unknown, as R does. Breslow's method, the default of SAS "
            "and Stata, gives slightly different numbers. Row order does not matter. empty_cells=\"multiple "
            "imputation\" fills empty cells of number columns many times (chapter 8)."
        ),
        use_when=(
            "You want the effect of several columns on survival at once.",
            "You want a hazard ratio, with its interval, for each column.",
            "Each hazard ratio is about the same over the whole follow-up.",
            "Each row is one patient, and the patients are independent.",
        ),
        not_when=(
            "The check flags a column whose ratio changes over time. Use allowing_for= for that column, or "
            "average_time_up_to= on table.compare_survival (this chapter).",
            "Another event can come first. Use competing_with= on table.explain_survival (this chapter).",
            "Patients come in clusters, such as hospitals, or have repeated events. Such frailty models are not in "
            "simplydata yet. grouped_by= on table.explain handles groups for other outcomes (chapter 12).",
            "You want how much longer patients live, not a ratio of rates. Use distribution= (this chapter).",
        ),
        code=("help:table.explain_survival",),
        reading=(
            "The model used 120 patients with 59 deaths. Usual care has a hazard ratio of 1.33 against the new "
            "medicine, with age held fixed. At any moment, the death rate with usual care is 1.33 times as high. "
            "Its interval runs from 0.795 to 2.24. So the data fit a lower rate as well as a much higher one. Say "
            "there were truly no difference. Then a ratio this far from 1 would turn up in about 28 studies of "
            "100 (p = 0.275). Each extra year of age multiplies the rate by 1.05 (95 % CI 1.03 to 1.08). Harrell's C "
            "is 0.656. Only pairs where the earlier time is a death can be compared. In 65.6 % of those pairs, "
            "the patient who died first had the higher predicted risk. Measured on the same rows, it is likely too "
            "high for new patients. No note about proportional hazards was printed. So the check found "
            "no clear sign that a ratio changes over time. But with 59 deaths it has little power, so look at the "
            "curves too. In a report, write it like this. \"In a "
            "Cox model allowing for age, the hazard ratio for usual care against the new medicine was 1.33. The "
            "95 % CI ran from 0.795 to 2.24 (p = 0.275). "
            "The hazard rose by a factor of 1.05 for each year of age (95 % CI 1.03 to 1.08).\""
        ),
        references=("cox1972", "efron1977", "grambsch1994", "harrell1996"),
        terms=("hazard", "hazard ratio", "Cox model", "proportional hazards", "Efron's method", "Harrell's C"),
        further=(
            "The hazard is the risk of the event right now, for someone who has not had it yet. Think of it as "
            "the speed at which deaths happen among those still alive.",
            "A hazard ratio compares two such speeds. A ratio of 2 means deaths happen twice as fast in one group, "
            "at every moment. It does not mean that twice as many people die by the end of the study.",
            "The Cox model gives each column its own ratio, with the other columns held fixed. It does not need to "
            "know how the speed changes over time. It only needs the ratios to stay the same.",
            "That is the promise of proportional hazards. If a treatment helps at first but not later, the "
            "promise breaks. The single ratio is then only an average over the follow-up.",
            "Harrell's C asks a simple question. Take two patients, one of whom died first. How often does the "
            "model give that one the higher risk? A value of 0.5 is a coin toss, and 1 is perfect.",
            "Pairs where the first patient left the study alive cannot be compared. So C depends on how much is "
            "censored.",
        ),
    ),
    Entry(
        keys=("table.explain_survival allowing_for=",),
        checklist=("P09",),
        title="A separate baseline for each group: the stratified Cox model",
        question="How do I allow for a column whose effect on the risk changes over time, without a hazard ratio "
                 "for it?",
        idea=(
            "Sometimes one column breaks the promise of proportional hazards. Say patients of two clinics have "
            "risks that differ early on, but not later. A single hazard ratio for the clinic would then be wrong. "
            "allowing_for= gives each group of that column its own baseline hazard. The baseline hazard is the "
            "risk over time of a reference patient. That patient is in the first group of each group column, with "
            "each number column at 0. The other columns multiply it. Each stratum gets its own "
            "shape over time, with no promise about how the shapes relate. The other columns still get one hazard "
            "ratio each, shared by all strata. The price is that the stratifying column gets no hazard ratio at "
            "all. So stratify by columns you must allow for but need no number for, such as clinic. Here the code "
            "stratifies by treatment, only to show the option. In a real trial, treatment is the column you want a "
            "number for. The column must hold groups, not numbers."
        ),
        use_when=(
            "A column of groups fails the proportional-hazards check.",
            "You must allow for a column, such as clinic, but need no hazard ratio for it.",
            "Each stratum has enough events of its own.",
        ),
        not_when=(
            "You want a hazard ratio for the column. Put it in using= on table.explain_survival (this chapter).",
            "The column is a number, such as age. Keep it in using=, or cut it into groups with "
            "table.add_group_column first (this chapter).",
            "There are many small strata with few events each. The model then loses much information; use fewer, "
            "wider strata in allowing_for= (this chapter).",
        ),
        code=("underneath:table.explain_survival allowing_for=",),
        reading=(
            "The model explains survival from age, with treatment as the strata. Each extra year of age "
            "multiplies the death rate by 1.05 (95 % CI 1.03 to 1.08). Say age truly made no difference. Then a "
            "ratio this far from 1 would turn up in fewer than 1 study in 10,000 (p < 0.0001). The ratio is the same as in "
            "the previous entry, where treatment had a ratio of its own. The next line says why treatment has no "
            "ratio here: each of its 2 groups has its own baseline risk. The model as a whole gives chi-square = "
            "20.1 with 1 degree of freedom. Harrell's C is 0.647, a little lower than before. Pairs are now "
            "compared only within a stratum. Treatment is also no longer part of the predicted risk. No note was "
            "printed, so the check found no clear sign that the ratio of age changes over time. That is not proof "
            "that it is steady, so look at the curves too. In a report, write it like this. \"The Cox model was stratified by treatment. "
            "The hazard rose by a factor of 1.05 for each year of age (95 % CI 1.03 to 1.08).\""
        ),
        references=("therneau2000", "kalbfleisch2002"),
        terms=("baseline hazard", "stratified Cox model"),
        further=(
            "The baseline is the risk over time of a reference patient. That is a patient in the first group of "
            "each group column, with each number column at 0. The other columns multiply it. In a plain Cox model, every group shares "
            "the same baseline. Groups differ only by a fixed multiple.",
            "Strata give each group its own baseline instead. One clinic can have a high risk early and a low one "
            "later. Another can have the opposite.",
            "The model then compares patients only with others in the same stratum. The ratios of the other "
            "columns come from these comparisons.",
            "Since each stratum has its own baseline, there is no single ratio between them. That is the price of "
            "the freedom.",
        ),
    ),
    Entry(
        keys=("table.find_survival_over_time allowing_for=", "draw_survival_curves allowing_for="),
        checklist=("P11",),
        title="Survival curves adjusted for other columns: direct adjustment",
        question="What would the survival curves of the two treatments look like if both groups had the same ages?",
        idea=(
            "Plain survival curves compare the groups as they are. If one group is older, its curve is lower partly "
            "because of age. allowing_for= adjusts the curves for other columns. simplydata fits a Cox model with "
            "the group and those columns. Then it takes every patient in turn. It predicts that patient's curve as "
            "if in the first group, and again as if in the second. The adjusted curve of each group is the average "
            "of these curves over all patients. This is direct adjustment, done by R's adjustedCurves. Both groups "
            "now share the same mix of ages. This is not the curve of an average patient. Curves bend, so the "
            "curve of the average patient differs from the average of the curves. Adjusted curves rest on the Cox "
            "model, so its promises hold here too. They have no censor marks and no number at risk. "
            "draw_survival_curves with allowing_for= draws them."
        ),
        use_when=(
            "The groups differ in columns that change survival, such as age.",
            "You want curves that compare the groups as if they had the same mix of those columns.",
            "The Cox model with those columns fits the data.",
        ),
        not_when=(
            "You want the curves as they were seen. Use table.find_survival_over_time without allowing_for= (this "
            "chapter).",
            "You want one number for the group effect. Use table.explain_survival (this chapter).",
            "Patients joined late. allowing_for= does not work with followed_from=; use table.explain_survival "
            "with followed_from= (this chapter).",
        ),
        code=("underneath:table.find_survival_over_time allowing_for=",),
        reading=(
            "The first lines say how the curves were made. Each of the 120 patients was put in each group in turn, "
            "and the curves were averaged. The adjusted median survival is 729 days with the new medicine and 600 "
            "days with usual care. The plain medians of the second entry were 706 and 545 days. So allowing for "
            "age moves both medians later, and the gap between them shrinks a little. The method line names the R "
            "call that made the numbers. The code then keeps the row of usual care at 365 days, ready to use; the "
            "book does not print it. Like the plain "
            "curves, adjusted curves do not test the gap between the groups. table.explain_survival does that. In a report, write it "
            "like this. \"Survival curves were adjusted for age by direct adjustment over a Cox model. The adjusted "
            "median survival was 729 days with the new medicine and 600 days with usual care.\""
        ),
        references=("nieto1996", "denz2023"),
        terms=("adjusted survival curve", "direct adjustment"),
        further=(
            "Imagine two groups of patients. One group is mostly young, the other mostly old. The old group's curve "
            "falls faster, even if its treatment is just as good.",
            "To compare fairly, you would like both groups to have the same ages. You cannot change the patients, "
            "but a model can ask what would happen.",
            "The model takes each patient and asks two things. How would this person fare in the first group? And "
            "how in the second? It does this for everyone.",
            "Then it averages, group by group. Both averages are over the very same people. So the gap left "
            "between the curves is not due to age, as far as the model is right.",
            "This is not the same as drawing the curve of one patient of average age. Averages of curves and "
            "curves of averages differ.",
        ),
    ),
    Entry(
        keys=("table.find_survival_over_time average_time_up_to=", "table.compare_survival average_time_up_to="),
        checklist=("P12",),
        title="Average time without the event up to a chosen day: the restricted mean survival time",
        question="On average, how many of the first 700 days did patients live in each group?",
        idea=(
            "A hazard ratio can be hard to explain, and it needs a steady ratio. The restricted mean survival time "
            "is easier. Pick a horizon, such as 700 days. The area under the survival curve up to that day is the "
            "average number of days lived, out of the first 700. If nobody died, it would be 700. It needs no "
            "promise about hazards, so it works when curves cross. Show the curves with it, though. Two different "
            "curves can give the same average. You must choose the horizon yourself, before you "
            "look at the results. simplydata never picks one for you. Nor does it let the horizon go past the last "
            "follow-up time of any group. average_time_up_to= on find_survival_over_time gives the average of each group, "
            "as R's survfit does. On compare_survival, it also gives the difference and the ratio of the two "
            "averages. Both come with intervals and a test, from R's survRM2. That printout starts with the log-rank test."
        ),
        use_when=(
            "You want a difference that anyone can read: days lived out of the first 700.",
            "The curves cross, or a hazard ratio changes over time.",
            "You can choose a sensible horizon before you look, with enough patients still followed there.",
        ),
        not_when=(
            "You have no good reason for a horizon. Show the curves with table.find_survival_over_time and test "
            "them with table.compare_survival (this chapter).",
            "Few patients are still followed at the horizon. Choose an earlier average_time_up_to= (this chapter).",
            "You want to allow for other columns. Use table.explain_survival (this chapter).",
        ),
        code=("underneath:table.compare_survival average_time_up_to=",),
        reading=(
            "The first lines repeat the log-rank test of the earlier entry (p = 0.216). Then come the averages. "
            "In the first 700 days, patients on usual care lived 473 days on average (95 % CI 410 to 537). Patients "
            "on the new medicine lived 528 days (95 % CI 471 to 586). The difference, usual care minus the new "
            "medicine, is -54.8 days (95 % CI -140 to 30.5). So patients on usual care lived about 55 fewer of the first 700 days. "
            "But the data fit anything from a loss of 140 days to a gain of 30.5. The ratio of the two averages is "
            "0.896. If the averages were truly the same, a difference this big or bigger would turn up in about 21 "
            "studies of 100 (p = 0.208). In a report, write it like this. \"Up to 700 days, the restricted mean "
            "survival time was 473 days with usual care and 528 days with the new medicine. The difference (usual "
            "care minus the new medicine) was -54.8 days (95 % CI -140 to 30.5, p = 0.208).\""
        ),
        references=("royston2013", "uno2014"),
        terms=("restricted mean survival time", "horizon"),
        further=(
            "Picture the survival curve as a hill that slopes down. The area under it, up to some day, has a plain "
            "meaning.",
            "It is the average number of days a patient lived, out of all the days up to that point. If nobody "
            "died, the area would be the whole stretch of days.",
            "Each death takes away the days that person did not live. A group whose curve stays higher keeps more "
            "days.",
            "Comparing two groups then gives an answer anyone can follow. Within the first two years, patients on "
            "one treatment lived so many more days on average than on the other.",
            "You must say up to which day. Choose it before you see the results, so that the choice cannot favour "
            "one answer.",
        ),
    ),
    Entry(
        keys=("table.find_survival_over_time followed_from=", "table.compare_survival followed_from=",
              "table.explain_survival followed_from=", "draw_survival_curves followed_from="),
        checklist=("P10",),
        title="Late entry and age as the clock: delayed entry and start-stop rows",
        question="My patients joined the study at different ages. How do I count each one as at risk only after "
                 "they joined?",
        idea=(
            "Survival time need not start at day 0 of a study. For death, age is often the better clock. A patient "
            "who joined at 70 and died at 72 tells you about ages 70 to 72. She tells you nothing about age 50, "
            "because the study did not know her then. followed_from= gives each row its start. A row is at risk "
            "only between its start and its end. This is delayed entry, also called left truncation. Counting rows "
            "before they joined would add time in which no event could be seen. Such time is sometimes called "
            "immortal time. It makes survival look too good. The example makes a column of age at the end of follow-up. Age is then the "
            "clock, and each patient enters at their age on joining. find_survival_over_time, compare_survival, "
            "explain_survival and draw_survival_curves all take followed_from=. On explain_survival it also takes "
            "start-stop rows: one person split into rows, as when a column changes during follow-up."
        ),
        use_when=(
            "Patients came under watch some time after the clock started, such as at different ages.",
            "You want age, not time since joining, as the clock.",
            "A column changes during follow-up, and each person has one row for each period.",
        ),
        not_when=(
            "Everyone was followed from time 0. Leave followed_from= out (this chapter).",
            "Very few people are followed at the start of the clock. The start of the curve is then shaky. Read it "
            "only where the number at risk of chart.draw_survival_curves is large (this chapter).",
            "You want curves adjusted for other columns. allowing_for= does not take followed_from=; use "
            "table.explain_survival (this chapter).",
        ),
        code=("underneath:table.find_survival_over_time followed_from=",
              "underneath:table.explain_survival followed_from="),
        reading=(
            "The first part reads the survival curve with age as the clock. The median age at death comes out as "
            "44.2, with a 95 % CI of 41.2 to 53.6. Do not trust it. The note says why: only 4 patients were "
            "followed at the first death. Few patients joined in their early forties, so each early death cut the "
            "curve by a big step. In fact no age has more than 10 patients followed, because each was followed for "
            "at most 3 years. So the whole curve is shaky, not only its start. Age as the clock needs long "
            "follow-up or a wide range of ages on joining. The second part is a Cox model with age as "
            "the clock. Usual care has a hazard ratio of 1.41 against the new medicine, at the same age (95 % CI "
            "0.724 to 2.75). It rests on the same few patients at each age. Say there were truly no difference. "
            "Then a ratio this far from 1 would turn up in about 31 studies of 100 (p = 0.312). In a report, write it like this. \"Age was the time scale, with entry at the "
            "age of joining. The hazard ratio for usual care against the new medicine was 1.41 (95 % CI 0.724 to "
            "2.75).\""
        ),
        references=("klein2003", "cain2011", "suissa2008", "therneau2000"),
        terms=("delayed entry", "time scale", "immortal time", "start-stop rows"),
        further=(
            "Imagine a study of old age. People join when they move into a care home, at 70, 80 or 90.",
            "Someone who joined at 80 was never at risk of dying at 75 in your study. Had she died at 75, she would "
            "never have joined. So she can only tell you about ages after 80.",
            "The method counts each person only from the age they joined. At each age, it compares those who died "
            "with those then being watched.",
            "Say you counted her from birth instead. You would credit her with years in which she could not have "
            "died in your data. Those years are called immortal time. They make survival look better than it is.",
            "At the youngest ages, few people are watched. The curve there jumps at each death, so do not lean on "
            "it.",
        ),
    ),
    Entry(
        keys=("table.explain_survival distribution=",),
        checklist=("P13",),
        title="How much longer or shorter: accelerated failure time models",
        question="By how much does each year of age stretch or shrink the time until death?",
        idea=(
            "A Cox model speaks of risks at each moment. Sometimes you want to speak of time itself. An accelerated "
            "failure time model says that each column stretches or shrinks the time until the event. Its answer is "
            "a time ratio. A time ratio of 0.9 means the time until the event is 0.9 times as long, or 10 % "
            "shorter. distribution= chooses the shape of the times: \"weibull\", \"exponential\", \"lognormal\" "
            "or \"log-logistic\". R's survreg fits the model. Unlike the Cox model, it assumes a shape, so check "
            "that the shape fits. Compare the AIC of several distributions on the same rows (chapter 2); lower is "
            "better. For the Weibull shape, the printout also says whether the risk rises or falls over time. The "
            "Weibull model is the one shape that is both a time model and a proportional-hazards model. The "
            "exponential, also on offer, is a special case of it. Times of 0 "
            "are refused, because the model works with the log of the time."
        ),
        use_when=(
            "You want effects as how much longer or shorter the time is.",
            "The times follow a known shape, such as Weibull, and the AIC supports it.",
            "You want a model of the whole spread of times, not only of their order.",
        ),
        not_when=(
            "You do not want to assume a shape. Use table.explain_survival without distribution= (this chapter).",
            "Some times are 0. Use the Cox model of table.explain_survival (this chapter).",
            "Another event can come first. Use competing_with= on table.explain_survival (this chapter).",
        ),
        code=("underneath:table.explain_survival distribution=",),
        reading=(
            "The model explains the days until death from age, with a Weibull shape. Each extra year of age makes "
            "the time until death 0.959 times as long (95 % CI 0.942 to 0.978). So each year shortens it by about "
            "4 %. Say age truly made no difference. Then a ratio this far from 1 would turn up in fewer than 1 "
            "study in 10,000 (p < 0.0001). The Weibull shape is 1.23. A shape above 1 means the risk of death rises as time "
            "goes on. The AIC is 913. On its own it means nothing. Compare it with another distribution= on the "
            "same rows. The note points to the Cox model, which needs no shape. In a report, write it like this. "
            "\"A Weibull accelerated failure time model was fitted. Each year of age multiplied the time to death "
            "by 0.959 (95 % CI 0.942 to 0.978).\""
        ),
        references=("kalbfleisch2002", "klein2003"),
        terms=("accelerated failure time model", "time ratio"),
        further=(
            "There are two ways to describe what brings death sooner. One talks about risk: how fast deaths happen "
            "among those still alive. The other talks about time: how long people last.",
            "This model takes the second way. It says each column stretches or shrinks a person's time, like a "
            "clock that runs fast or slow.",
            "A time ratio below 1 means the clock runs fast, so the event comes sooner. Above 1, it comes later.",
            "To do this, the model must assume a shape for the spread of times. Several shapes are on offer. Try "
            "more than one, and keep the one that fits best.",
        ),
    ),
    # ---------------------------------------------------------------- competing events
    Entry(
        keys=("table.find_risk_over_time", "draw_risk_curves", "draw_risk_curves competing_with=",
              "table.compare_survival competing_with="),
        checklist=("P14",),
        title="When another event can come first: cumulative incidence and Gray's test",
        question="What is the chance of acquiring ESBL in hospital, when going home first stops it from "
                 "happening?",
        idea=(
            "In hospital, a patient can grow ESBL-producing bacteria. Or she can go home first, and then the "
            "hospital infection can no longer happen. Going home is a competing event. It does not hide the event, "
            "as censoring does. It takes away the chance of it. Here 1 minus the Kaplan-Meier curve goes wrong. It "
            "treats patients who went home as if they could still be infected later. So it overstates the risk. "
            "The Aalen-Johansen estimate does it right. It gives the cumulative incidence: the chance of having had "
            "each event by each time. The chances of all the events, and of none yet, add up to 1. "
            "find_risk_over_time with competing_with= gives it, from R's survfit. It also prints what 1 minus "
            "Kaplan-Meier would wrongly give. Gray's test compares the cumulative incidence of groups: "
            "competing_with= on compare_survival. draw_risk_curves draws the curves. Without competing_with=, "
            "they are 1 minus Kaplan-Meier."
        ),
        use_when=(
            "Another event can come first and stop the one you study, such as discharge or death.",
            "You want the real chance of the event by each time.",
            "You want to compare that chance between groups.",
        ),
        not_when=(
            "Nothing can stop the event, only the end of the study. Use table.find_survival_over_time (this "
            "chapter).",
            "You want to know what changes the rate of the event among those still at risk. Use competing_with= "
            "on table.explain_survival (this chapter).",
            "The other event only hides the event, such as moving away. Treat it as censoring in "
            "table.find_survival_over_time (this chapter).",
        ),
        code=("help:table.find_risk_over_time", "underneath:table.compare_survival competing_with=",
              "help:draw_risk_curves"),
        reading=(
            "The first lines build the time to the first of ESBL and discharge. 22 patients grew ESBL-producing "
            "bacteria first, and 278 went home first. By day 69, 13.1 % of the patients in intensive care had "
            "acquired ESBL (95 % CI 8.0 % to 21.3 %). The other 86.9 % had gone home first. If going home were "
            "wrongly treated as censoring, the risk would come out as 35.8 %. In surgery, 4.1 % had acquired ESBL "
            "by day 44 (95 % CI 2.1 % to 8.2 %), against a wrong 11.5 %. Gray's test compares the wards: "
            "chi-square = 8.10 with 1 degree of freedom. Say the wards truly did not differ. Then "
            "a gap this big or bigger would turn up in about 4 studies of 1000 (p = 0.004). The picture shows the "
            "curve of intensive care rising faster and higher. In a report, write it like this. \"Discharge "
            "was a competing event. The last days followed were day 69 in intensive care and day 44 in surgery. By "
            "then, the cumulative incidence of ESBL was 13.1 % and 4.1 % (Gray's test, p = 0.004).\""
        ),
        references=("gooley1999", "gray1988", "klein2003", "austin2016"),
        terms=("competing event", "cumulative incidence", "Aalen-Johansen estimate", "Gray's test"),
        further=(
            "Some events stop others from ever happening. A patient who goes home cannot catch a hospital infection "
            "after that.",
            "That is not like a patient who leaves a study but could still have the event out of sight. Such a "
            "patient is censored. Her event may still come; you just will not see it.",
            "Say you treat a patient who went home as censored. You pretend she could still be infected later in "
            "hospital. The method then counts on infections that could never happen. So it makes the risk look too "
            "high.",
            "The right method keeps a running count of each kind of ending. By any day, some patients were "
            "infected, some went home first, and the rest are still in hospital. These three shares add up to the "
            "whole.",
        ),
    ),
    Entry(
        keys=("table.explain_survival competing_with=", 'table.explain_survival test_method="fine-gray"'),
        checklist=("P15",),
        title="Models with competing events: cause-specific hazards and the Fine-Gray model",
        question="Does age change the risk of acquiring ESBL in hospital, when going home can come first?",
        idea=(
            "With a competing event, there are two good questions, and two models. The first asks what changes "
            "the rate of the event among patients still in hospital. competing_with= on explain_survival fits a "
            "cause-specific Cox model. It counts the competing event as the end of follow-up for this one model. "
            "Its cause-specific hazard ratios suit questions about causes. The second asks what changes the chance "
            "of the event by each time. test_method=\"fine-gray\" fits the Fine-Gray model, with R's cmprsk. Its "
            "subdistribution hazard ratios give the direction of the effect on that chance. Their size is not a "
            "ratio of chances. A column can lower the rate of the event and still raise its chance. That can "
            "happen when it also lowers the rate of the competing event. Patients then stay in hospital, and at "
            "risk, for longer. So guides advise reporting both models, and the risk curves too. The Fine-Gray "
            "model uses robust intervals, which do not trust the model's own sums (chapter 8)."
        ),
        use_when=(
            "Another event can come first, and you want to explain the event with several columns.",
            "For the cause-specific model: you ask what changes the rate of the event among those still at risk.",
            "For the Fine-Gray model: you want to predict the chance of the event by each time.",
        ),
        not_when=(
            "Nothing competes with the event. Use table.explain_survival without competing_with= (this chapter).",
            "You want the chance of the event by each time for each group, not a model. Use "
            "table.find_risk_over_time (this chapter).",
            "You need strata or late entry. The Fine-Gray model refuses allowing_for= and followed_from=; use the "
            "cause-specific model of table.explain_survival (this chapter).",
        ),
        code=("underneath:table.explain_survival competing_with=", 'underneath:table.explain_survival test_method="fine-gray"'),
        reading=(
            "The first part is the cause-specific model. Each extra year of age gives a cause-specific hazard "
            "ratio of 0.993 (95 % CI 0.965 to 1.02). If age truly made no difference, a ratio this far from 1 would "
            "turn up in about 63 studies of 100 (p = 0.629). So there is no clear sign that age changes the rate of "
            "ESBL among patients still in hospital. Harrell's C is 0.568, close to a coin toss. The note points to "
            "the other model. The second part is the Fine-Gray model. Its subdistribution hazard ratio for age is "
            "0.991 (95 % CI 0.962 to 1.02, p = 0.583). It gives no clear sign about the chance of ESBL by each time "
            "either. With only 22 events, both intervals are wide enough to hold modest effects. In a report, write "
            "it like this. \"Age was not clearly linked to ESBL acquisition. The cause-specific hazard ratio per "
            "year was 0.993 (95 % CI 0.965 to 1.02). The subdistribution hazard ratio was 0.991 (95 % CI 0.962 to "
            "1.02).\""
        ),
        references=("fine1999", "austin2016", "austin2017", "latouche2013"),
        terms=("cause-specific hazard ratio", "Fine-Gray model", "subdistribution hazard ratio"),
        further=(
            "When two events race each other, you can ask two different questions.",
            "The first is about speed. Among patients still in hospital, does age make infection come faster? This "
            "compares rates, and suits questions about causes.",
            "The second is about the final count. By day 30, what share of patients have been infected? This "
            "depends on both races. A ward that sends people home sooner has fewer infections, even if it does "
            "nothing about germs.",
            "The first question is answered by the cause-specific model, the second by the Fine-Gray model.",
            "Fine-Gray keeps patients who went home in its count, as if still at risk. That is why the size of its "
            "ratio is hard to read.",
            "The two answers can point different ways. That is not a contradiction. They answer different "
            "questions, so report both.",
        ),
    ),
]
