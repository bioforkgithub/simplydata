"""Chapter 12 of "Statistics with simplydata": repeated measures and mixed models.

One Entry per method (docs/stats_book/plan.py says what an entry holds). The code of each entry is taken by key from
an example that a test already runs; the text is written for this book (CC BY 4.0, docs/stats_book/LICENSE).
"""

from __future__ import annotations

from stats_book.plan import Entry

ENTRIES = [
    # ---------------------------------------------------------------- why rows of a group are not independent
    Entry(
        keys=("table.explain grouped_by=",),
        checklist=("M01", "M02", "O12"),
        title="Rows that come in groups: a mixed model with a random intercept, and the ICC",
        question="My 180 pupils come from 12 schools. How do I explain their marks by hours of study, when pupils "
                 "of one school are alike?",
        idea=(
            "Pupils of one school share teachers, rooms and friends. So their marks are more alike than marks from "
            "different schools. Most tests assume that each row brings new information. "
            "Fifteen pupils of one school tell you less than fifteen pupils of fifteen schools. If you treat them "
            "as unlinked, the p-values come out too small. A mixed model deals with this. It gives each school its "
            "own starting level. That is a random intercept: a starting level of its own for each group. The model "
            "does not estimate each school's level as a fixed effect. It estimates how much the levels vary between "
            "schools. A group's own departure from the average is a random effect. The effect of hours stays one "
            "number, shared by all schools. explain() fits this model when you add grouped_by=. It works as R lme4 "
            "does, by REML. REML is the usual way to fit a mixed model. It allows for the effects being estimated "
            "when it estimates the variances. The printout splits the leftover differences into a part between "
            "schools and a part within them. The share between schools is the intraclass correlation (ICC). Two R "
            "squared values follow. Marginal R squared is the share explained by the columns alone. Conditional R "
            "squared is the share explained by the columns and the groups together. A pupil with an empty cell is "
            "left out, but the rest of the school stays in. The order of the rows does not matter."
        ),
        use_when=(
            "Rows come in groups, such as pupils in schools or several visits of one patient.",
            "Rows of a group are likely to be more alike than rows of different groups.",
            "You want the effect of a column within groups, with p-values that allow for the grouping.",
            "You want to know how much of the leftover differences lies between groups.",
        ),
        not_when=(
            "You want the average effect over the whole population of groups. Use effects=\"for the whole "
            "population\" (this chapter).",
            "There are fewer than about 5 groups. Their variance is then poorly estimated; put the group column in "
            "using= instead (chapter 8).",
            "You only compare a few fixed times in the same people, with no empty cells. table.compare_averages_of "
            "with matched_by= gives a repeated-measures ANOVA (this chapter).",
            "The outcome is yes or no, or a count. Add outcome=\"yes or no\" or outcome=\"counts\" (this chapter).",
        ),
        code=("underneath:table.explain grouped_by=",),
        reading=(
            "The first lines give the effects. Each extra hour of study goes with 2.82 more marks (95 % CI 2.39 to "
            "3.25). Say there were truly no link. Then a slope this steep would turn up in fewer than 1 study in "
            "10,000. The next line counts 12 schools. The variance between schools is 30.5, and within schools "
            "48.5. So the ICC is 0.386: about 39 % of the leftover differences lies between schools. Pupils of one "
            "school are clearly alike. The line on p-values says how they were worked out. Wald z-tests are fine "
            "with many groups. With few groups, a later entry gives a safer choice. The R squared is 0.376 from "
            "hours alone. It is 0.617 with the schools too. So the schools explain a good share that hours do not. "
            "AIC and BIC only compare models of the same rows. In a report, write it like this. \"We fitted a "
            "linear mixed model with a random intercept for school (180 pupils in 12 schools). Each extra hour of "
            "study went with 2.82 more marks (95 % CI 2.39 to 3.25; p < 0.0001). The ICC was 0.386.\""
        ),
        references=("bates2015", "nakagawa2013", "laird1982"),
        terms=("mixed model", "random intercept", "random effect", "REML", "intraclass correlation",
               "marginal R squared", "conditional R squared"),
        further=(
            "Most tests treat each row as a fresh piece of news. Pupils of one school are not fresh news. They "
            "share teachers and friends, so their marks are alike.",
            "Think of tasting soup. Ten spoons from one pot tell you about that pot. They tell you little about "
            "other pots. To learn about soup in general, you need many pots.",
            "A mixed model keeps track of the pots. Each school gets its own starting level. The model learns how "
            "far these levels spread. It does not learn each level as a fixed fact.",
            "The share of the spread that lies between schools has a name: the intraclass correlation. Near 0, "
            "schools hardly differ. When it is large, pupils of one school are much alike.",
            "Leave the schools out and your p-values come out too small. You would claim to know more than you "
            "do.",
        ),
    ),
    # ---------------------------------------------------------------- comparing matched columns
    Entry(
        keys=("table.compare_averages_of matched_by=",),
        checklist=("N05", "N06"),
        title="The same people at several times: repeated-measures ANOVA and mixed ANOVA",
        question="I scored the pain of 200 patients at weeks 0, 4 and 8. Does the average pain change, and does it "
                 "change in the same way in two wards?",
        idea=(
            "Each patient gives three pain scores. These are repeated measures: several values from the same "
            "person. Scores of one patient are linked, so a one-way ANOVA (chapter 5) would be wrong. A "
            "repeated-measures ANOVA compares the averages of the weeks. It takes away each patient's own level "
            "first. So it tests the changes within patients. compare_averages_of does this when you add "
            "matched_by= with the column that names the patient. The table needs one row per patient and week, so "
            "gather_into_rows comes first. The test rests on sphericity. That means the changes between any two "
            "weeks are equally spread. Mauchly's test checks it, but with few patients it misses real problems. "
            "So simplydata always applies the Greenhouse-Geisser correction. It shrinks the degrees of freedom by "
            "a factor called epsilon. An epsilon of 1 means no correction. The milder Huynh-Feldt correction is not "
            "in simplydata yet. Add a column that does not change within a patient, such as the ward, to "
            "for_each_group_in=. Then you get a mixed ANOVA. It tests the wards, the weeks and their interaction. "
            "The effect size is the generalised eta-squared. A patient with an empty week is left out whole. A "
            "mixed model keeps that patient's other weeks."
        ),
        use_when=(
            "The same people are measured at the same few times, or under the same few conditions.",
            "Every person has a value at every time.",
            "The values are numbers, roughly bell-shaped within each time.",
            "You may also have a group column that stays the same within a person, such as the ward.",
        ),
        not_when=(
            "Some people miss a time. They would be left out whole; use table.explain with grouped_by= (this "
            "chapter).",
            "The values are ranks, scores on a short scale or lopsided. Use table.compare_matched_columns (this "
            "chapter).",
            "There are only two times. Use table.compare_before_and_after (chapter 4).",
            "Time is a number and you want a slope over it. Use table.explain with grouped_by= (this chapter).",
        ),
        code=("underneath:table.compare_averages_of matched_by=",),
        reading=(
            "Pain falls from 5.99 at week 0 to 4.82 at week 4 and 3.98 at "
            "week 8. The test gives F = 225, with 1.97 and 392 degrees of freedom after the correction. Say pain "
            "truly did not change. Then a fall this big would turn up in fewer than 1 study in 10,000. The "
            "generalised eta-squared is 0.177. Mauchly's test gives W = 0.984. A gap from sphericity this big or "
            "bigger would turn up in about 20 studies of 100 if the spread were truly the same. That is no proof, but "
            "nothing argues against sphericity. Epsilon is 0.984, so the correction is tiny. The second "
            "part adds the ward. Ward A averages 5.17 and ward B 4.68, over all weeks. A gap this big or bigger "
            "would turn up in about 3 studies of 100 if there were truly no difference. For the interaction, about "
            "49 studies of 100 would show this much. So there is no clear sign that pain fell at a different pace "
            "in the two wards. In a report, write it like this. \"Average pain fell from 5.99 at week 0 to 3.98 at "
            "week 8. A repeated-measures ANOVA with the Greenhouse-Geisser correction gave F = 225 (df 1.97 and "
            "392, p < 0.0001). Pain was lower in ward B than in ward A (4.68 against 5.17; p = 0.031).\""
        ),
        references=("greenhouse1959", "mauchly1940", "olejnik2003"),
        terms=("repeated measures", "repeated-measures ANOVA", "sphericity", "Mauchly's test",
               "Greenhouse-Geisser correction", "mixed ANOVA", "generalised eta-squared"),
        further=(
            "Say you weigh the same ten people each month. Some are heavy and some are light. That gap between "
            "people is large, but it is not what you want to study.",
            "A repeated-measures ANOVA first takes each person's own level away. What is left is how each person "
            "changed. So the big gaps between people no longer hide a small change over time.",
            "The test makes one promise about those changes. The change from month 1 to month 2 should be about as "
            "spread out as the change from month 1 to month 3. This promise is called sphericity.",
            "When it fails, the test finds changes too often. A correction makes the test more careful. It is safe "
            "to use it every time, so simplydata does.",
        ),
    ),
    Entry(
        keys=("table.compare_matched_columns", 'table.compare_matched_columns test_method="quade"',
              'table.compare_matched_columns test_method="page"'),
        checklist=("C04", "C05", "C09"),
        title="Matched columns by ranks: the Friedman, Quade and Page tests",
        question="Each pupil has a mark in Maths, Science and English. Do the subjects differ, without assuming "
                 "bell-shaped marks?",
        idea=(
            "Each pupil sat three tests. Rank each pupil's three marks: 1 for the lowest, 3 for the highest. If "
            "the subjects do not differ, each subject gets every rank about equally often. The Friedman test checks "
            "this. It only compares marks within a pupil, so it needs no bell shape. compare_matched_columns gives "
            "it when the columns hold numbers measured in the same rows. Tied marks within a row share their ranks, "
            "as R does. A row with an empty cell is left out whole. Kendall's W comes with it. It runs from 0 (no "
            "common order) to 1 (every row ranks the columns the same way). test_method=\"quade\" gives the Quade "
            "test. It also ranks within rows, but rows that vary more count for more. It often finds a difference "
            "with fewer rows when there are only a few columns. test_method=\"page\" gives Page's test. It only "
            "asks whether values rise from the first column to the last, in the order you give. A fall would not "
            "count, so give the columns the other way round to look for one. The order of the columns matters for "
            "Page's test only."
        ),
        use_when=(
            "The same rows are measured in three or more columns, such as subjects, weeks or treatments.",
            "The values are ranks, scores on a short scale, or lopsided numbers.",
            "Every row has a value in every column.",
            "With test_method=\"page\": you expected beforehand that the values rise in a given order.",
        ),
        not_when=(
            "There are only two columns. Use table.compare_before_and_after with based_on=\"ranks\" (chapter 4).",
            "The values are bell-shaped numbers and you want averages. Use table.compare_averages_of with "
            "matched_by= (this chapter).",
            "The columns hold yes or no answers. table.compare_matched_columns then gives Cochran's Q test (this "
            "chapter).",
            "You want to know which pairs of columns differ. Use table.compare_each_pair_of with matched_by= "
            "(chapter 5).",
        ),
        code=("help:table.compare_matched_columns", 'underneath:table.compare_matched_columns test_method="quade"',
              'underneath:table.compare_matched_columns test_method="page"'),
        reading=(
            "The first lines turn the marks into one column per subject. The medians are 64.5 in Maths, 70.0 in "
            "Science and 62.0 in English. Kendall's W is 0.160 (95 % CI 0.0216 to 0.528), so the pupils share only "
            "a weak common order. The Friedman test gives a chi-square of 5.78. A gap this big or bigger would turn "
            "up in about 6 studies of 100 if there were truly no difference. That is no proof that the subjects are "
            "alike. The note from R says that many rows have tied marks. The next example uses the pain scores of "
            "200 patients. The Quade test gives F = 202. Say pain truly did not change. Then a gap this big would "
            "turn up in fewer than 1 study in 10,000. Page's test gives the columns from week 8 to week 0. It asks "
            "whether pain rises in that order, so whether it falls over time. A trend this steady would turn up in "
            "fewer than 1 study in 10,000 if there were none. In a report, write it like this. \"Marks did not "
            "clearly differ between Maths, Science and English (Friedman test, chi-square 5.78, df 2, p = 0.056). "
            "Kendall's W was 0.160.\""
        ),
        references=("friedman1937", "kendall1939", "quade1979", "page1963"),
        terms=("Kendall's W", "Quade test", "Page's test"),
        further=(
            "A rank is a place in a line. The smallest value gets rank 1, the next gets rank 2, and so on.",
            "Here the ranks are given inside each row. Take one pupil. Her lowest mark gets rank 1 and her highest "
            "gets rank 3. A pupil who is good at all subjects still gets ranks 1, 2 and 3.",
            "So the test does not care how strong each pupil is. It only asks which subject comes out on top for "
            "each pupil.",
            "If the subjects are truly alike, each one comes out on top about as often as the others. When one "
            "subject comes out on top for most pupils, the test notices.",
        ),
    ),
    Entry(
        keys=("table.compare_matched_columns with yes/no columns",),
        checklist=("D09",),
        title="Yes or no, asked three times or more: Cochran's Q test",
        question="The same 200 patients said whether they had pain at weeks 0, 4 and 8. Does the share in pain "
                 "change?",
        idea=(
            "Each patient answers the same yes or no question three times. The answers of one patient are linked. "
            "So a chi-square test of the three weeks (chapter 6) would be wrong. Cochran's Q test looks only at "
            "patients whose answers change. A patient who says yes every week tells you nothing about the weeks. "
            "Nor does one who always says no. If the weeks do not differ, a patient's yes answers are equally "
            "likely to fall in any week. Cochran's Q checks this. compare_matched_columns gives it when every "
            "column holds two values, such as \"yes\" and \"no\". It counts the yes answers in each column first. "
            "In the example, a pain score of 4 or more counts as yes. add_group_column makes the three yes or no "
            "columns from the scores. A row with an empty cell is left out whole. The order of the rows does not "
            "matter. With only two columns, Cochran's Q is the same as McNemar's test without a continuity "
            "correction. Cochran's Q says whether the weeks differ, not which ones."
        ),
        use_when=(
            "The same rows answer a yes or no question in three or more columns.",
            "Every row has an answer in every column.",
            "You want to know whether the share of yes differs between the columns.",
        ),
        not_when=(
            "There are only two columns. Use table.compare_before_and_after, which gives McNemar's test (chapter 4).",
            "Each row answers only once, in one group. Use table.compare_counts_of (chapter 6).",
            "The answers are numbers or ranks. table.compare_matched_columns then gives the Friedman test (this "
            "chapter).",
            "You want the effect of other columns on the chance of yes. Use table.explain with outcome=\"yes or "
            "no\" and grouped_by= (this chapter).",
        ),
        code=("underneath:table.compare_matched_columns with yes/no columns",),
        reading=(
            "The first three lines come from add_group_column. They count the patients in pain at each week. "
            "There were 187 at week 0, 160 at week 4 and 124 at week 8, out of 200. So fewer patients were in pain "
            "over time. Cochran's Q is 85.6 with 2 degrees of freedom. Say the share in pain truly stayed the same. "
            "Then a change this big would turn up in fewer than 1 study in 10,000. The last line names the test "
            "and the value counted as yes. To see which weeks differ, compare pairs of weeks with "
            "table.compare_before_and_after. Then adjust the p-values for the number of pairs (chapter 5). In a "
            "report, write it like this. \"The share of patients in pain fell from 187 of 200 at week 0 to 124 of "
            "200 at week 8. Cochran's Q test gave Q = 85.6 (df 2, p < 0.0001).\" Give the three counts too. They "
            "say how big the change is, which the p-value does not."
        ),
        references=("cochran1950",),
        terms=("Cochran's Q test",),
        further=(
            "Think of 200 people asked the same question in three weeks. Many give the same answer each time. "
            "Those people say nothing about a change.",
            "The test looks at the people whose answer changes. Some of them say yes in week 1 and no in week 3. "
            "Others do the opposite.",
            "If nothing really changes, both kinds of switch should be about as common. If most people switch "
            "from yes to no, that is a sign of a real change.",
            "This is the same idea as McNemar's test in chapter 4. Cochran's test lets you ask about three or more "
            "weeks at once.",
        ),
    ),
    # ---------------------------------------------------------------- mixed models
    Entry(
        keys=("table.find_group_levels_of",),
        checklist=("M12",),
        title="Each group's own level: group-level predictions (BLUPs)",
        question="Which schools do better or worse than the average, after allowing for hours of study?",
        idea=(
            "A mixed model estimates how much schools vary. It does not give each school's own level directly. "
            "find_group_levels_of works them out after the fit. Each is a group level: a group's own level as the "
            "mixed model predicts it, pulled towards the average. Why pulled? Say a school had 15 pupils with one "
            "very bad day. Its raw average would be too low. The model knows that schools vary only so much. So it "
            "moves each school's level part of the way back to the average. This is shrinkage. Small groups and "
            "noisy groups are pulled more. Large groups keep most of their own value. Shrunk levels predict new "
            "pupils of a school better than raw averages do. The printout gives each school's distance from the "
            "average starting level, with a 95 % interval. It also gives the school's own value. These levels are "
            "predictions, not measured data. Do not use them as data in a later test, such as a t-test of the "
            "levels. That test would treat them as exact, and give p-values that are too small. Put the column "
            "you want to test in the mixed model instead. The order of the rows does not change the levels."
        ),
        use_when=(
            "You fitted a mixed model and want each group's own starting level.",
            "You want to rank or plot the groups, with their uncertainty.",
            "Some groups are small, and you want levels that are not thrown about by a few rows.",
        ),
        not_when=(
            "You want to test whether a group column explains the levels. Put it in using= of table.explain with "
            "grouped_by= (this chapter).",
            "You want the plain average of each group. Use table.find_average_of with for_each_group_in= (chapter "
            "1).",
            "You want a predicted value for each row. Use table.add_predicted_column (chapter 8).",
        ),
        code=("underneath:table.find_group_levels_of",),
        reading=(
            "The first line names the model: 180 pupils in 12 schools. The next line says how to read the rest. The "
            "average starting level is 34.4 marks, where hours is 0. Each school then gets a line, from the lowest "
            "to the highest. School C is lowest, at -10.8 from the average, so its own level is 23.5. "
            "School D is highest, at +8.34, with its own level at 42.7. School A is at -5.52 (95 % interval -8.87 "
            "to -2.17). Its interval does not reach 0, so School A is clearly below the "
            "average. Intervals that cross 0, such as School J's, do not say that. The note repeats the warning: "
            "these levels are shrunk and carry uncertainty. The last line keeps only the row of School A. In a "
            "report, write it like this. \"After allowing for hours of study, School A's own level was 28.8 "
            "marks, against 34.4 for the average school. The gap had a 95 % interval of -8.87 to -2.17.\""
        ),
        references=("robinson1991", "houslay2017", "bates2015"),
        terms=("group level", "shrinkage"),
        further=(
            "Picture two new players. One scored in her only game. The other scored in 30 of 60 games. Who is the "
            "better player? The first has a perfect record, but from one game only.",
            "A wise guess pulls the first player towards the average of all players. One game says little. The "
            "second player has a long record, so her own numbers count for more.",
            "A mixed model makes the same kind of guess for each group. Small and noisy groups are pulled most "
            "towards the average. This is called shrinkage.",
            "These guesses are useful for ranking groups. They are still guesses. So do not treat them as measured "
            "values in a later test.",
        ),
    ),
    Entry(
        keys=("table.explain own_slope_for=",),
        checklist=("M03",),
        title="Each group its own slope: random slopes",
        question="Reaction times grow with each day without sleep. Does each person slow down at their own pace?",
        idea=(
            "The practice table \"sleepstudy\" comes with R lme4. It holds the reaction times of 18 people over 10 "
            "days of short sleep. A random intercept would give each person a starting level. It would still force "
            "one slope on all of them. But some people slow down much faster than others. own_slope_for= adds a "
            "random slope: a slope of its own for each group. The model then estimates three more things. How far "
            "the starting levels spread, how far the slopes spread, and how the two are linked. A positive link "
            "means that people who start slow also slow down faster. The shared slope is now the slope of the "
            "average person. Its interval is wider, and fairer, because people really differ in their slopes. "
            "Leaving out a slope that truly varies makes the p-value of that column too small. Some data are too "
            "thin for this model. Then a variance comes out as 0, or the link as -1 or 1. That is a singular fit: "
            "a sign the model is richer than the data can support. simplydata says so in a note. A person with a "
            "missing day keeps the other days."
        ),
        use_when=(
            "Each group has several rows across a range of a number column, such as days or doses.",
            "The effect of that column may differ from group to group.",
            "You want the average slope, with an interval that allows for groups that differ.",
        ),
        not_when=(
            "Each group has only one or two values of the column. Use table.explain with grouped_by= alone (this "
            "chapter).",
            "There are few groups, say fewer than 5. Use table.explain with grouped_by= alone (this chapter).",
            "You want the average slope over the whole population. Use effects=\"for the whole population\" (this "
            "chapter).",
        ),
        code=("underneath:table.explain own_slope_for=",),
        reading=(
            "The first line loads the table from R. Each extra day of short sleep goes with a reaction time 10.5 "
            "milliseconds slower (95 % CI 7.44 to 13.5). Say there were truly no change. Then a slope this steep "
            "would turn up in fewer than 1 study in 10,000. The average person starts at 251 milliseconds. The "
            "starting levels vary between people with a variance of 612. The variance within people is 655. The "
            "slopes vary with a variance of 35.1. The link between starting level and slope is 0.0656, close to "
            "none. So slow starters do not clearly slow down faster. The R squared is 0.279 from days alone. It is "
            "0.799 with each person's own line. So people differ a lot. In a report, write it like this. \"We "
            "fitted a linear mixed model with a random intercept and a random slope for days, per person (18 "
            "people). Each extra day of short sleep went with a reaction time 10.5 ms slower (95 % CI 7.44 to "
            "13.5; p < 0.0001).\""
        ),
        references=("bates2015", "pinheiro2000", "bolker2009"),
        terms=("random slope", "singular fit"),
        further=(
            "Think of people learning to type. All of them get faster with practice. Some get faster quickly. "
            "Others improve slowly.",
            "A model with one slope for everyone would miss this. It would act as if everyone improved at the same "
            "pace.",
            "A random slope lets each person have a pace of their own. The model learns the average pace, and how "
            "much paces differ.",
            "That makes the average pace less certain, and that is honest. If paces really differ, a single pace "
            "would claim too much.",
            "With few people or few rows each, the model may fail to learn the spread. Then it reports a spread of "
            "0. That is a warning sign, not a finding.",
        ),
    ),
    Entry(
        keys=("table.explain grouped_by= a list", "table.explain crossed_with="),
        checklist=("M04", "M05"),
        title="Groups inside groups, and groups that cross: nested and crossed random effects",
        question="My pupils sit in classes inside schools. How do I allow for both, and what if two groupings "
                 "cross?",
        idea=(
            "Each school in the table has three classes, called red, blue and green. The red class of School A is "
            "not the red class of School B. Each class belongs to one school only. These are nested groups: groups "
            "that sit inside other groups. Give grouped_by= a list, largest group first. Then each school gets its "
            "own level, and each class gets its own level around its school. The printout splits the leftover "
            "differences three ways. Some lie between schools, some between classes of a school, and the rest "
            "between pupils. Crossed groups are different. They cut across each other. Think of pupils rated by "
            "several examiners, where each examiner rates pupils of many schools. crossed_with= names the second "
            "grouping. Each level of it is one group across all schools. The example uses crossed_with=\"class\" "
            "only to show the option. It treats all red classes as one group, which suits colours of a uniform "
            "better than real classes. Leaving out a grouping that matters makes p-values too small. With fewer "
            "than 5 groups in a grouping, its variance is poorly estimated, and simplydata says so. Rows with an "
            "empty cell are left out, and row order does not matter."
        ),
        use_when=(
            "Rows come in groups inside groups, such as pupils in classes in schools.",
            "Rows belong to two groupings that cross, such as pupils and examiners, or patients and doctors.",
            "Each grouping has enough groups, say 5 or more.",
        ),
        not_when=(
            "There is one grouping only. Use table.explain with grouped_by= a single column (this chapter).",
            "You want the effect for the whole population. Use effects=\"for the whole population\" with grouped_by= "
            "a list (this chapter).",
            "You compare the averages of groups that each hold several rows, in a balanced design. "
            "table.compare_averages_of with grouped_by= gives a nested ANOVA (this chapter).",
        ),
        code=("underneath:table.explain grouped_by= a list", "underneath:table.explain crossed_with="),
        reading=(
            "The first model has classes inside schools. Each extra hour goes with 2.78 more marks (95 % CI 2.35 to "
            "3.21). The variance between schools is 29.3, between classes of a school 4.30, and within classes "
            "45.5. So about 37 % of the leftover differences lies between schools and 5 % between classes. Pupils "
            "of a class are only a little more alike than pupils of a school. The R squared is 0.368 from hours "
            "alone and 0.637 with the groups. The second model crosses schools with the three class colours. Each "
            "extra hour now goes with 2.85 more marks (95 % CI 2.43 to 3.28). The variance between colours is 2.48. "
            "The note warns that 3 groups are too few to estimate it well. So do not read much into that number. "
            "In a report, write it like this. \"We fitted a linear mixed model with random intercepts for school "
            "and for class within school. Each extra hour of study went with 2.78 more marks (95 % CI 2.35 to "
            "3.21; p < 0.0001).\""
        ),
        references=("bates2015", "baayen2008", "bolker2009"),
        terms=("nested groups", "crossed groups"),
        further=(
            "Think of a family tree. Each child has one mother. Each mother has one mother too. Children sit inside "
            "families, and families sit inside larger families. Groups like these are nested.",
            "Now think of a school exam. Each pupil is marked by several examiners. Each examiner marks pupils from "
            "many schools. Examiners and schools cut across each other. Groups like these are crossed.",
            "A mixed model can allow for both kinds. It just needs to know which kind you have.",
            "Each grouping needs enough groups. Five is a rough least. With three groups, the model can hardly tell "
            "how far they spread.",
        ),
    ),
    Entry(
        keys=('table.explain p_value_by="satterthwaite"', "table.compare_models grouped_by="),
        checklist=("M06", "M07"),
        title="Safer tests in mixed models: Satterthwaite degrees of freedom and likelihood-ratio tests",
        question="Does breakfast help marks, after hours of study and school are allowed for, and how sure can I be "
                 "with only 12 schools?",
        idea=(
            "explain() with grouped_by= gives Wald z-tests by default. They treat the wobble of each effect as "
            "known exactly. With many groups that is fine. With few groups it is not, and the p-values come out too "
            "small. p_value_by=\"satterthwaite\" gives t-tests instead, as R lmerTest does. Their degrees of "
            "freedom are worked out from how much the data say about each effect. These are Satterthwaite degrees "
            "of freedom. With fewer groups, there are fewer degrees of freedom, and wider intervals. The Kenward-Roger "
            "method, a close cousin, is not in explain() yet. A second way to test a column is to compare two "
            "models. compare_models with grouped_by= fits the model with and without breakfast. REML values of "
            "models with different columns cannot be compared. So compare_models refits both by maximum likelihood "
            "(chapter 3) first, as R anova() does. Then it gives a likelihood-ratio test (chapter 9) and the AIC of "
            "each model. Both ways answer the same question. With many groups, they agree closely. The order of "
            "the rows does not matter for either."
        ),
        use_when=(
            "You fitted a mixed model with few groups, say fewer than 50.",
            "You want t-tests and intervals that allow for the number of groups.",
            "You want to test whether one or more columns help, by comparing two mixed models of the same rows.",
        ),
        not_when=(
            "You want to test a variance, such as whether schools differ at all. A variance cannot fall below 0, so "
            "the usual tests are too cautious; read the ICC of table.explain with grouped_by= (this chapter).",
            "The two models are fitted to different rows. Keep only the rows complete in both with "
            "table.remove_rows_with_empty_cells_in (chapter 1).",
            "The outcome is yes or no. Use outcome=\"yes or no\" with grouped_by= (this chapter).",
        ),
        code=('underneath:table.explain p_value_by="satterthwaite"', "underneath:table.compare_models grouped_by="),
        reading=(
            "The first model has hours and breakfast. Each extra hour goes with 2.81 more marks. Pupils who had "
            "breakfast scored 2.97 marks higher than those who did not (95 % CI 0.803 to 5.15). A gap this big or "
            "bigger would turn up in about 1 study of 100 if there were truly no difference. These are "
            "Satterthwaite t-tests, run in R. The second part compares the models with and without breakfast. Both "
            "are refitted by maximum likelihood. The AIC falls from 1244 to 1238 with breakfast, by 5.26. The "
            "likelihood-ratio test gives a chi-square of 7.26 with 1 degree of freedom. Again a gap this big or "
            "bigger would turn up in about 1 study of 100 if breakfast truly did not help. The two ways agree. The "
            "last line keeps only the row of the chi-square. In a report, write it like this. \"Pupils who had "
            "breakfast scored 2.97 marks higher than pupils who had not (95 % CI 0.803 to 5.15; p = 0.008). This "
            "used a linear mixed model with a random intercept for school and Satterthwaite degrees of freedom.\""
        ),
        references=("satterthwaite1946", "luke2017", "kenward1997", "pinheiro2000"),
        terms=("Satterthwaite degrees of freedom",),
        further=(
            "A t-test has degrees of freedom. They say how much the data can tell you about the wobble of a value. "
            "More degrees of freedom means a firmer wobble, and a narrower interval.",
            "In a mixed model, the degrees of freedom are not simply the number of rows. An effect that changes "
            "between schools can only learn from the schools. With 12 schools, that is not much.",
            "Satterthwaite's method works out a fair number for each effect. With few groups, the number is small, "
            "and the p-value is a little larger. That is the honest answer.",
            "Comparing two models is another way to ask the same question. Fit one model with the column and one "
            "without. If the column helps, the model with it fits clearly better.",
        ),
    ),
    Entry(
        keys=('table.explain grouped_by= with outcome="yes or no"', 'table.explain grouped_by= with outcome="counts"'),
        checklist=("M08",),
        title="Yes or no and counts in groups: generalised linear mixed models",
        question="Does each extra hour of study raise the odds of passing, when pupils of a school are alike?",
        idea=(
            "Chapter 9 explained yes or no outcomes with odds ratios, and counts with rate ratios. Pupils of one "
            "school are still alike. Add grouped_by= and the model gives each school its own starting level, on "
            "the log-odds or log scale. This is a generalised linear mixed model: a mixed model for yes or no, or "
            "count outcomes. simplydata runs it in R lme4, with the Laplace approximation, a quick way to work "
            "out how well such a model fits. Read each odds ratio as the effect within a typical school. It lies "
            "further from 1 than the effect averaged over all schools, because of how odds work. For the average over the "
            "whole population, use effects=\"for the whole population\" (a later entry). For counts, the rate "
            "ratio says how many times the expected count is multiplied. Both outcomes get a variance between "
            "schools, on their own scale. A variance of 0 is a singular fit. Then the schools differ no more than "
            "chance, and the model is the same as without grouped_by=. Rows with an empty cell are left out, and "
            "row order does not matter."
        ),
        use_when=(
            "The outcome is yes or no, or a count, and rows come in groups.",
            "You want the effect of a column within a typical group.",
            "Each grouping has enough groups, say 5 or more.",
        ),
        not_when=(
            "You want the effect over the whole population of groups. Use effects=\"for the whole population\" "
            "(this chapter).",
            "The counts vary far more than a Poisson count would. A negative binomial mixed model is not in "
            "simplydata yet; use effects=\"for the whole population\" (this chapter).",
            "The outcome is a number. Leave out outcome= (this chapter).",
        ),
        code=('underneath:table.explain grouped_by= with outcome="yes or no"',
              'underneath:table.explain grouped_by= with outcome="counts"'),
        reading=(
            "The first model is about passing. Each extra hour multiplies the odds of passing by 1.94 (95 % CI 1.55 "
            "to 2.42). Say there were truly no link. Then an effect this big would turn up in fewer than 1 study in "
            "10,000. The variance between schools is 2.14 on the log-odds scale. The R squared is 0.324 from hours "
            "alone and 0.591 with the schools. So schools matter a lot for passing. The second model is about days "
            "absent. Each extra hour multiplies the expected number of days absent by 0.861 (95 % CI 0.828 to "
            "0.895). Pupils who study more miss fewer days. Here the variance between schools is 0. The note calls "
            "this a singular fit. The schools differ no more than chance in days absent. There is no R squared for "
            "this model. In a report, write it like this. \"We fitted a logistic mixed model with a random "
            "intercept for school. Each extra hour of study multiplied the odds of passing by 1.94 (95 % CI 1.55 "
            "to 2.42; p < 0.0001).\""
        ),
        references=("breslow1993", "bolker2009", "bates2015", "nakagawa2013"),
        terms=("generalised linear mixed model", "Laplace approximation"),
        further=(
            "Some outcomes are yes or no, such as passing a test. Others are counts, such as days absent. Chapter 9 "
            "showed models for both.",
            "When rows come in groups, these models need the same fix as before. Each school gets its own starting "
            "level. The model learns how far the levels spread.",
            "There is one twist. For yes or no outcomes, the effect inside one school is not the same as the "
            "effect over all schools together. Mixing schools blurs the effect, so the overall effect is weaker.",
            "So ask yourself which one you want. For a pupil in a given school, use this model. For a whole "
            "country of pupils, use the model of a later entry.",
        ),
    ),
    # ---------------------------------------------------------------- GEE
    Entry(
        keys=("table.explain effects=", "table.add_predicted_column effects="),
        checklist=("M10",),
        title="Effects for the whole population: generalised estimating equations (GEE)",
        question="I want the effect of hours of study on marks across all pupils, not within one school. How do I "
                 "allow for the schools?",
        idea=(
            "A mixed model gives subject-specific effects: the effect of a column within one group. Sometimes you "
            "want the population-average effect: the effect of a column averaged over all groups. A health "
            "authority asks this kind of question. effects=\"for the whole population\" gives it, with "
            "generalised estimating equations (GEE). GEE fits an ordinary model, as in chapter 8 or 9. Then it "
            "fixes the wobble of each effect for the grouping. It uses robust errors (chapter 8), worked out group "
            "by group. It also uses a working correlation: the pattern of likeness between rows of a group that "
            "GEE is told to assume. The default is exchangeable: every two rows of a group are equally alike. A "
            "wrong working correlation costs precision, not correctness, when there are many groups. With few "
            "groups, say fewer than 20, the robust errors are too small, and simplydata warns. GEE has no "
            "likelihood, so there is no AIC or R squared. For plain numbers, both kinds of effect are the same. "
            "For yes or no outcomes, they differ. add_predicted_column with the same options adds the fitted "
            "values. Rows with an empty cell are left out."
        ),
        use_when=(
            "Rows come in groups, and you want the average effect over the whole population.",
            "There are many groups, say 20 or more.",
            "You care about the effects, not about how much the groups vary.",
        ),
        not_when=(
            "You want the effect within a typical group, or each group's own level. Use table.explain with "
            "grouped_by= alone (this chapter).",
            "There are few groups, say fewer than 20. Use p_value_by=\"satterthwaite\" with grouped_by= (this "
            "chapter).",
            "Whether a value is empty may depend on earlier values of the outcome. GEE then gives biased effects; "
            "use table.explain with grouped_by= (this chapter).",
        ),
        code=("underneath:table.explain effects=", "underneath:table.add_predicted_column effects="),
        reading=(
            "Each extra hour of study goes with 2.82 more marks (95 % CI 2.44 to 3.20). Say there were truly no "
            "link. Then a slope this steep would turn up in fewer than 1 study in 10,000. The method line names "
            "the working correlation, \"exchangeable\". The next line gives it: 0.365 between two pupils of a "
            "school. The note warns that 12 schools are too few. The robust errors may be too small, so the "
            "interval may be too narrow. Read it with care, and prefer the mixed model with Satterthwaite tests "
            "here. GEE gives no AIC, BIC or R squared. The last line comes from add_predicted_column. It adds a "
            "column \"predicted marks\" with the fitted value of each pupil. In a report, write it like this. "
            "\"Across the population of pupils, each extra hour of study went with 2.82 more marks (GEE with an "
            "exchangeable working correlation and robust errors). With only 12 schools, the robust interval (2.44 "
            "to 3.20) may be too narrow.\""
        ),
        references=("liang1986", "zeger1988", "hubbard2010", "mancl2001"),
        terms=("subject-specific effect", "population-average effect", "GEE", "working correlation",
               "exchangeable"),
        further=(
            "There are two ways to ask about an effect. One asks about a single school. One asks about all pupils "
            "of the country at once.",
            "For marks, the two answers are the same. For yes or no outcomes, they differ. The effect inside one "
            "school is stronger than the effect over all schools mixed together.",
            "GEE answers the second question. It fits a plain model first. Then it fixes how sure it is, by "
            "looking at how much the schools differ.",
            "It also needs a guess of how alike rows of a group are. A wrong guess does not spoil the effects, as "
            "long as there are many groups. It only makes them less sharp.",
            "With few groups, GEE is too sure of itself. Its intervals are then too narrow.",
        ),
    ),
    Entry(
        keys=('table.explain grouped_by= a list with effects="for the whole population"',
              'table.explain within_groups="each pair its own"', 'table.explain within_groups="by gap in time"'),
        checklist=("M13",),
        title="How alike rows of a group are: working correlations in GEE, including AR(1)",
        question="My rows are classes inside schools, or visits in time order. Which working correlation should "
                 "GEE assume?",
        idea=(
            "GEE needs a working correlation. within_groups= chooses it. \"alike\" is the default, exchangeable. "
            "\"independent\" assumes no likeness, and lets the robust errors do all the work. \"in time order\" is "
            "AR(1): rows next to each other are most alike, and the likeness fades with each step apart. It suits "
            "visits in time order. \"by gap in time\" gives each gap, up to rows_back= rows, its own "
            "correlation, and none beyond. \"each pair its own\" is unstructured: every pair of positions in a "
            "group gets its own correlation. That needs many groups and the same positions in each. These last "
            "three read the rows of each group in table order. So the table must be sorted in time within each "
            "group. With grouped_by= a list, GEE allows for groups inside groups, such as classes in schools. A "
            "good working correlation gives sharper effects. A poor one still gives fair effects when there are "
            "many groups. Mixed models with AR(1) rows, as R nlme fits, are not in simplydata yet."
        ),
        use_when=(
            "You fit GEE and know something about how rows of a group are linked.",
            "Rows of a group are visits in time order: use \"in time order\" or \"by gap in time\".",
            "Rows sit in groups inside groups: give grouped_by= a list.",
            "There are many groups, say 20 or more.",
        ),
        not_when=(
            "The rows of a group have no order, as pupils of a school. Use the default within_groups=\"alike\" "
            "(this chapter).",
            "There are few groups, or few rows in each. Use within_groups=\"alike\" or \"independent\" (this "
            "chapter).",
            "You want a mixed model with AR(1) rows. That is not in simplydata yet; use within_groups=\"in time "
            "order\" with effects=\"for the whole population\" (this chapter).",
        ),
        code=('underneath:table.explain grouped_by= a list with effects="for the whole population"',
              'underneath:table.explain within_groups="each pair its own"',
              'underneath:table.explain within_groups="by gap in time"'),
        reading=(
            "The first model allows for classes inside schools. Each extra hour goes with 2.78 more marks (95 % CI "
            "2.42 to 3.14). The working variances are 26.5 between schools, 4.29 between classes of a school, and "
            "46.0 within. The next two models only show the options. Pupils of a school have no time order, so "
            "their row order means nothing here. The unstructured model has a working correlation for each of "
            "105 pairs of positions. With 12 schools, that is far too many values to estimate. The fit did not "
            "settle, and the note says so. Its numbers even change a little from one computer to another. So do "
            "not trust them. The "
            "model by gap in time gives 2.96 (95 % CI 2.37 to 3.55). Its correlations are 0.365 one row apart and "
            "0.319 two rows apart. The notes warn that 12 schools are too few for robust errors. In a report, "
            "write it like this. \"Across the population of pupils, each extra hour went with 2.78 more marks. "
            "This used GEE with classes nested in schools. With only 12 schools, the robust interval may be too "
            "narrow.\""
        ),
        references=("liang1986", "zeger1988", "pinheiro2000"),
        terms=("AR(1)", "unstructured"),
        further=(
            "Think of a patient seen every month. Her blood pressure this month is close to last month's. It is "
            "less close to the value of a year ago.",
            "A working correlation is GEE's picture of this. The simplest picture says every two visits are just as "
            "alike. Another says the likeness fades as visits grow further apart.",
            "The picture only has to be roughly right. With many patients, GEE still gives fair effects. A better "
            "picture makes them sharper.",
            "Some pictures need the visits in the right order. Sort the table by time within each patient before "
            "you use them.",
        ),
    ),
    Entry(
        keys=('table.explain outcome="ordered groups" with grouped_by=',
              'table.explain outcome="ordered groups" with within_groups="independent"'),
        checklist=("M11",),
        title="Ordered answers in groups: ordinal GEE",
        question="Students of three programmes rated their teaching from strongly disagree to strongly agree. Does "
                 "the rating go with whether they would recommend the course?",
        idea=(
            "Ratings such as strongly disagree, disagree, neutral, agree and strongly agree are ordered groups. "
            "Chapter 9 explained them with an ordered model and odds ratios. Students of one programme may be "
            "alike. With effects=\"for the whole population\" and grouped_by=, explain() fits an ordinal GEE: GEE "
            "for ordered outcomes. Each odds ratio says how much the odds of a higher rating change. It is the same "
            "at every cut-point between the groups. By default, the rows of a group are linked by one global odds "
            "ratio. That is one number for how often two students of a programme fall on the same side of a "
            "cut-point. It reads the rows in table order, so the row order matters a little. "
            "within_groups=\"independent\" leaves out the link and lets the robust errors do the work. Sometimes "
            "statsmodels has to adjust the working correlation to fit it. The effects can then move a long way. "
            "simplydata says so in a note. Compare with within_groups=\"independent\" when you see it. Ordinal "
            "GEE has the same need for many groups as all GEE. Nominal GEE, for groups with no order, is not in "
            "simplydata yet."
        ),
        use_when=(
            "The outcome is ordered groups, such as a rating scale.",
            "Rows come in groups, and you want effects over the whole population.",
            "There are many groups, say 20 or more.",
        ),
        not_when=(
            "There are only a few groups, say fewer than 10. Put the group column in using= of table.explain "
            "with outcome=\"ordered groups\" (chapter 9).",
            "The groups of the outcome have no order. Nominal GEE is not in simplydata yet; use "
            "outcome=\"groups\" of table.explain (chapter 9).",
            "The outcome is yes or no. Use outcome=\"yes or no\" with effects=\"for the whole population\" (this "
            "chapter).",
        ),
        code=('underneath:table.explain outcome="ordered groups" with grouped_by=',
              'underneath:table.explain outcome="ordered groups" with within_groups="independent"'),
        reading=(
            "The first model links the students of a programme by a global odds ratio of 0.903. It says students "
            "who disagree that they would recommend the course have odds of a higher rating 0.0869 times those who "
            "agree. Then comes a note. statsmodels had to adjust the working correlation of some programmes. The "
            "note says to compare with the second model, and the gap is large. With within_groups=\"independent\", "
            "the same odds ratio is 0.765 (95 % CI 0.252 to 2.32). A gap this big or bigger would turn up in about "
            "64 studies of 100 if there were truly no difference. None of the four odds ratios is clear there. So "
            "the strong effect of the first model comes from the adjustment, not from the data. Both models also "
            "warn that 3 programmes are far too few for robust errors. So neither interval can be trusted. In a "
            "report, write it like this. \"With only three programmes, an ordinal GEE could not give intervals we "
            "could trust. We therefore report no population-average effect of recommending the course on the "
            "teaching rating.\""
        ),
        references=("heagerty1996", "liang1986", "mancl2001"),
        terms=("ordinal GEE", "global odds ratio"),
        further=(
            "Some answers come in an order, such as from strongly disagree to strongly agree. The gaps between "
            "them are not known. Only the order is.",
            "An ordered model asks how a column moves people up the scale. It gives one odds ratio for moving up, "
            "at every step of the scale.",
            "When answers come in groups, such as students of one programme, GEE fixes how sure the model is. It "
            "does this as for other outcomes.",
            "With very few groups, GEE cannot judge how much the groups differ. Then its intervals mean little, "
            "whatever the model.",
        ),
    ),
    # ---------------------------------------------------------------- designs
    Entry(
        keys=(),
        checklist=("V09",),
        title="Each person gets both treatments: crossover trials",
        question="Eighteen volunteers took a test tablet and a reference tablet, in random order. Do the two give "
                 "the same drug level in the blood?",
        idea=(
            "In a crossover trial, each person gets both treatments, one after the other. Half get the reference "
            "first and the test second. The other half get them the other way round. Each order is a sequence, and "
            "each turn is a period. Between the periods comes a washout: a break long enough for the first "
            "treatment to leave the body. Each person is compared with themselves, so fewer people are needed. "
            "compare_averages_of with matched_by= and period= analyses this design, as the European Medicines "
            "Agency asks. It fits the sequence, the person, the period and the treatment, on the log scale. The "
            "answer is the ratio of the geometric means (chapter 1), test over reference. same_within= gives the "
            "limits for bioequivalence: the two tablets give drug levels close enough to count as the same. The "
            "usual limits are 80 % to 125 %. The 90 % interval must lie inside them. Carry-over is an effect of the "
            "first period that lasts into the second. simplydata does not test for it first. That two-stage way "
            "biases the answer. A long enough washout is the defence. A person missing one period drops out of the "
            "comparison."
        ),
        use_when=(
            "Each person gets two treatments in two periods, in one of two orders.",
            "The washout is long enough for the first treatment to wear off.",
            "You want the ratio of the two treatments, or to show they are equivalent.",
        ),
        not_when=(
            "Each person gets one treatment only. Use table.compare_averages_of with for_each_group_in= (chapter 4).",
            "The disease changes over the trial, or the treatment cures it. Then the periods are not alike; use "
            "table.compare_averages_of with for_each_group_in= (chapter 4).",
            "There are more than two treatments or periods. Use table.explain with grouped_by= and the period in "
            "using= (this chapter).",
        ),
        code=("underneath:table.compare_averages_of period=",),
        reading=(
            "The first line counts 18 people, 9 in each sequence. The test tablet gives a drug level 94.74 % of the "
            "reference level, as a ratio of geometric means. The 90 % interval runs from 88.18 % to 101.80 %. The "
            "within-subject CV is 12.39 %. That is how much one person's level varies from one period to the next. "
            "The next line checks the limits. The interval lies inside 80.00 % to 125.00 %. So the two tablets "
            "count as bioequivalent. The method line names the model and the limits. The last line says why "
            "simplydata does not test for carry-over first. In a report, write it like this. \"This was a 2 x "
            "2 crossover trial of 18 volunteers. The test tablet gave 94.74 % of the reference tablet's drug "
            "level (90 % CI 88.18 % to 101.80 %). This lies within the limits of 80.00 % to 125.00 %, so the two are "
            "bioequivalent. The within-subject CV was 12.39 %.\""
        ),
        references=("senn2002", "ema2010", "freeman1989"),
        terms=("crossover trial", "washout", "bioequivalence", "carry-over", "within-subject CV"),
        further=(
            "In most trials, each person gets one treatment. Then you compare two groups of people. People differ a "
            "lot, so you need many of them.",
            "In a crossover trial, each person gets both treatments, one after the other. Each person is compared "
            "with themselves. The big gaps between people drop out.",
            "This only works if the first treatment has worn off before the second starts. The break between them "
            "is called the washout.",
            "It also needs a stable illness. If patients get better on their own, the second period is not like "
            "the first.",
        ),
    ),
    Entry(
        keys=("table.compare_averages_of grouped_by=",),
        checklist=("N07",),
        title="Several rows from each unit: nested ANOVA",
        question="Each of 6 rats gave 6 liver samples, and the rats got 3 diets. Do the diets change the average "
                 "glycogen?",
        idea=(
            "Three diets were each given to two rats. From each rat came six samples. That makes 36 rows, but only "
            "6 rats. The diet was given to rats, not to samples. So the diets must be compared by how much the rats "
            "differ, not the samples. Treating the 36 samples as independent is pseudoreplication: counting "
            "repeated samples from one unit as if they were separate units. It makes p-values far too small. "
            "compare_averages_of with grouped_by=\"rat\" gives a nested ANOVA. It tests the diets against the "
            "differences between rats, as R aov() does with an error term. With only 6 rats, there are only 3 "
            "degrees of freedom left for that test. The printout also splits the variance into a part between "
            "rats and a part within a rat. These come from a mixed model, as R lme4 fits it. The classical table "
            "needs the same number of samples from each unit. With unequal numbers, use a mixed model instead. A "
            "unit with no samples drops out, and row order does not matter."
        ),
        use_when=(
            "A treatment was given to whole units, such as rats, pots or tanks.",
            "Each unit gave several rows, such as samples or plants.",
            "Each unit gave the same number of rows.",
        ),
        not_when=(
            "Units gave different numbers of rows. Use table.explain with grouped_by= (this chapter).",
            "Each unit was measured under every treatment. Use table.compare_averages_of with matched_by= (this "
            "chapter).",
            "Each unit gave one row only. Use table.compare_averages_of with for_each_group_in= (chapter 5).",
        ),
        code=("underneath:table.compare_averages_of grouped_by=",),
        reading=(
            "The first line counts 36 rows from 6 rats in 3 diets. It says the diet is tested against the rats, "
            "not the rows. The average glycogen is 140 with the control diet, 151 with glucose and 135 with glucose "
            "and fructose. The test gives F = 2.93 with 2 and 3 degrees of freedom. A gap this big or bigger would "
            "turn up in about 20 studies of 100 if there were truly no difference. With only 6 rats, the test has "
            "little power. So this is no proof that the diets are alike. The variance between rats is 38.9, and "
            "within a rat 32.5. So about 54 % of the leftover differences lies between rats. The samples of a rat "
            "are much alike, which is why the rats must be the units. In a report, write it like this. \"Average "
            "liver glycogen was 151 with glucose, against 140 with the control diet. A nested ANOVA with rats as "
            "units gave F = 2.93 (df 2 and 3, p = 0.197). This is no clear sign of a difference.\""
        ),
        references=("hurlbert1984", "bates2015"),
        terms=("nested ANOVA", "pseudoreplication"),
        further=(
            "Say you test a fertiliser on two pots. You measure ten leaves from each pot. You now have twenty "
            "numbers, but only two pots.",
            "The fertiliser went to pots, not to leaves. Leaves of one pot share the same soil and light. So they "
            "are alike for reasons that have nothing to do with the fertiliser.",
            "To judge the fertiliser, you must ask how much pots differ. Counting the twenty leaves as twenty pots "
            "would fool you. You would find effects that are not there.",
            "A nested ANOVA counts the pots, not the leaves. The leaves still help, because they pin down each pot's "
            "own value.",
        ),
    ),
]
