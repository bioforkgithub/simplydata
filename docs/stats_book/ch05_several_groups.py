"""Chapter 5 of "Statistics with simplydata": several groups.

One Entry per method (docs/stats_book/plan.py says what an entry holds). The code of each entry is taken by key from
an example that a test already runs; the text is written for this book (CC BY 4.0, docs/stats_book/LICENSE).
"""

from __future__ import annotations

from stats_book.plan import Entry

ENTRIES = [
    # ---------------------------------------------------------------- several groups: one overall test
    Entry(
        keys=('table.compare_averages_of test_method="anova"',),
        checklist=("C01", "C02", "F02"),
        title="Three averages or more: Welch's ANOVA and the one-way ANOVA",
        question="Do the averages of three groups or more differ, or could the differences be chance?",
        idea=(
            "A farmer counted buttercups in 30 plots, 10 in each of three fields. North field averages 13.9 plants a "
            "plot, River field 11.3 and South field 5.30. Do the fields really differ? You could run a t-test on each "
            "pair of fields. But three tests give three chances of a false alarm. An analysis of variance asks one "
            "question first: do any of the averages differ? Its short name is ANOVA. The name says how it works: it "
            "compares two kinds of spread, and variance is a measure of spread. Its starting claim is that all the "
            "true averages are equal. One-way means that one column sorts the rows into groups. The first spread is "
            "how far the group averages lie from each other. The second is how much the plots vary inside each group. "
            "F is the first spread divided by the second. A large F means the averages differ more than the spread "
            "inside the groups would explain. The classic one-way ANOVA pools one spread for all the groups. That is "
            "fair only if the true spreads are equal. Welch's ANOVA lets each group keep its own spread, as Welch's "
            "t-test does. It loses little when the spreads are equal. So simplydata uses it unless you ask for "
            "test_method=\"anova\". The answer also gives omega-squared: the share of the differences between plots "
            "that the groups explain."
        ),
        use_when=(
            "You compare the averages of three groups or more, and each row is in one group only.",
            "The values are numbers, and each group is close to bell-shaped or has 30 values or more.",
            "Use the classic one-way ANOVA only when you know beforehand that the true spreads are equal.",
        ),
        not_when=(
            "There are only two groups. Use compare_averages_of() with two groups, Welch's t-test (chapter 4).",
            "The values are lopsided or have outliers. Use based_on=\"ranks\" (this chapter).",
            "The same rows are measured in each group, such as patients at three visits. Use matched_by= "
            "(chapter 12).",
            "Two columns sort the rows into groups, such as field and grazing. Use table.explain (chapter 8).",
            "You want to know which groups differ. Follow up with table.compare_each_pair_of (this chapter).",
        ),
        code=('underneath:table.compare_averages_of test_method="anova"',),
        reading=(
            "The code runs the word twice. The first three lines are Welch's ANOVA, the default. Line 1 repeats "
            "the averages. Omega-squared is "
            "0.145, with a 95 % interval from 0 to 0.371. So the fields explain about 14 % of the differences "
            "between plots. The interval is wide, because 30 plots are few. Line 2 gives p = 0.020. If the fields "
            "truly had the same average, differences this big or bigger would turn up in about 2 studies of 100. "
            "Line 3 gives F = 5.10, with 2 and 15.0 degrees of freedom. The next three lines are the classic "
            "one-way ANOVA. Its F is 3.54, with 2 and 27 degrees of freedom, and p = 0.043. These are 3 groups "
            "minus 1, and 30 plots minus 3. simplydata works out omega-squared from the classic ANOVA, so both "
            "parts give the same value. The two tests agree here: some sign that the fields differ. Neither says "
            "which fields differ. Each field has only 10 counts, and plant counts are often lopsided. So the "
            "bell shape is in doubt. The Kruskal-Wallis test, later in this chapter, uses ranks and agrees "
            "(p = 0.032). In a report, write: \"Buttercup counts differed between fields (Welch's ANOVA, "
            "F = 5.10, df = 2 and 15.0, p = 0.020). Omega-squared was 0.145 (95 % CI 0 to 0.371).\""
        ),
        references=("welch1951", "delacre2019", "okada2013"),
        terms=("one-way ANOVA", "Welch's ANOVA", "F", "omega-squared"),
        further=(
            "Picture three fields, with plants counted in small squares. Even in one field, the counts differ "
            "from square to square. So three fields will never have just the same average, even if they are "
            "truly alike.",
            "The question is whether the field averages differ more than square-to-square changes would explain. The "
            "test compares two things. The first is how far apart the field averages are. The second is how much the "
            "counts vary inside each field. If the averages lie far apart while each field is fairly even, the fields "
            "likely differ.",
            "Testing one pair of fields at a time seems simpler. But every test is a fresh chance of a false "
            "alarm. With three pairs, the chance of at least one grows. One overall test avoids that. It asks a "
            "single question: is there any difference at all?",
            "A small p-value says that some averages differ. It does not say which. Other tests in this chapter "
            "answer that.",
        ),
    ),
    Entry(
        keys=('table.compare_averages_of test_method="alexander-govern"',),
        checklist=("C07",),
        title="Unequal spreads, another way: the Alexander-Govern test",
        question="Is there a second test of several averages that allows for different spreads?",
        idea=(
            "Welch's ANOVA is not the only test that lets each group keep its own spread. In 1994, Alexander and "
            "Govern gave another. Take the buttercup fields again. Each field's average has its own wobble, as in "
            "chapter 3: how much it would move in another sample. The wobble comes from the field's own spread and "
            "size. The test first finds a joint average of all the fields. It weights each field by how sure its "
            "average is. A sure average counts for more. Then it asks how far each field's average lies from that "
            "joint average, in wobbles. Each distance is then turned into a z-score, the scale of chapter 1 with "
            "average 0 and standard deviation 1. The test adds up their squares into one number, A. If the true "
            "averages are equal, A follows a chi-square distribution. Its degrees of freedom are the number of groups "
            "minus 1. Alexander and Govern found that the test keeps false alarms close to 5 %, much like Welch's "
            "ANOVA. Choose one of the two before you see the data. Do not run both and report the smaller p-value."
        ),
        use_when=(
            "You compare the averages of three groups or more, and the spreads may differ.",
            "Each group is close to bell-shaped.",
            "Your field, or a study plan written beforehand, names this test.",
        ),
        not_when=(
            "You have no reason to prefer it. The default of compare_averages_of(), Welch's ANOVA, is better "
            "known (this chapter).",
            "The values are lopsided, with long tails. Use based_on=\"ranks\" (this chapter).",
            "There are only two groups. Use compare_averages_of() with two groups (chapter 4).",
            "You know beforehand that the spreads are equal. Use test_method=\"anova\" (this chapter).",
        ),
        code=('underneath:table.compare_averages_of test_method="alexander-govern"',),
        reading=(
            "Line 1 gives the averages again. They are 13.9 in North field, 11.3 in River field and 5.30 in South "
            "field. Line 2 gives p = 0.015. If the fields truly had the same average, differences this big or "
            "bigger would turn up in about 2 studies of 100. Line 3 gives A = 8.37, with 2 degrees of freedom: "
            "3 fields minus 1. It also says that this test, like Welch's ANOVA, does not assume equal spreads. "
            "Welch's ANOVA, in the previous entry, gave p = 0.020. The two tests agree closely, as they usually do. "
            "This answer gives no effect size. The omega-squared of the previous entry describes the same averages. "
            "The numbers come from SciPy. Like any overall test, it does not say which fields differ. Use "
            "compare_each_pair_of() for that, later in this chapter. In a report, write: \"Buttercup counts "
            "differed between fields (Alexander-Govern test, A = 8.37, df = 2, p = 0.015).\""
        ),
        references=("alexander1994",),
        terms=("Alexander-Govern test",),
        further=(
            "Suppose two friends guess the weight of a cake. One is a baker and is usually close. The other often "
            "guesses wildly. To combine their guesses, you would trust the baker more.",
            "This test treats group averages the same way. A group with many values and little spread has a sure "
            "average. A small group with a wide spread has a shaky one. The test gives each group a weight from "
            "how sure its average is.",
            "Then it asks how far each group's average lies from the joint average. A shaky group may lie far "
            "off by luck, so its distance counts for less.",
            "This matters when groups differ in spread. A test that treats all groups as equally sure can then "
            "raise false alarms too often.",
        ),
    ),
    Entry(
        keys=("table.compare_averages_of based_on= (3 groups)", 'table.compare_averages_of test_method="median"'),
        checklist=("C03", "C06"),
        title="Several groups by ranks: the Kruskal-Wallis test and Mood's median test",
        question="Do the values of some groups tend to lie higher than others, when the values are not "
                 "bell-shaped?",
        idea=(
            "Plant counts are often lopsided. Most plots have a few plants, and some have many. A rank test then "
            "works better than a test of averages. The Kruskal-Wallis test does for several groups what the "
            "Mann-Whitney U test of chapter 4 does for two. It puts all 30 plots in order and gives each its rank. "
            "Tied counts share their ranks. Then it compares the average rank of each field. If the fields were "
            "alike, each would get a fair mix of low and high ranks. The number H measures how far the average "
            "ranks lie apart. The test asks whether the values of some groups tend to lie higher. It does not "
            "test medians as such. Mood's median test is cruder. It finds the median of all the values together. "
            "Then it counts, in each group, how many values lie above it. A chi-square test compares those "
            "counts. It ignores how far each value lies from the median. So it usually finds less than the "
            "Kruskal-Wallis test."
        ),
        use_when=(
            "You compare three groups or more, and the values are lopsided or have outliers.",
            "The values are ordered scores, such as answers on a scale from 1 to 5.",
            "Use Mood's median test only when you need a statement about medians, and the groups are large.",
        ),
        not_when=(
            "The values are close to bell-shaped. The default of compare_averages_of(), Welch's ANOVA, uses them "
            "better (this chapter).",
            "The groups follow an order, such as doses, and you expect a trend. Use test_method=\"jonckheere\" "
            "(this chapter).",
            "The same rows are measured in each group. Use matched_by= (chapter 12).",
            "There are only two groups. Use based_on=\"ranks\" with two groups, the Mann-Whitney U test "
            "(chapter 4).",
        ),
        code=("underneath:table.compare_averages_of based_on= (3 groups)",
              'underneath:table.compare_averages_of test_method="median"'),
        reading=(
            "The first part is the Kruskal-Wallis test. The medians are 12.5 in North field, 9.50 in River field "
            "and 5.00 in South field. Epsilon-squared is 0.236. So the fields explain about 24 % of the "
            "differences in the ranks. Its 95 % interval runs from 0.0585 to 0.534. It comes from resampling in "
            "R, with seed 1. Line 2 gives p = 0.032. If the fields were truly alike, differences this big or "
            "bigger would turn up in about 3 studies of 100. Line 3 gives H = 6.86, with 2 degrees of freedom. "
            "The second part is Mood's median test. The median of all 30 plots is 7.50. Above it lie 7 of 10 "
            "plots in North field, 6 in River field and 2 in South field. The chi-square is 5.60, with p = 0.061. "
            "That is no proof that the fields are alike. The median test simply uses less of the data. In a "
            "report, write: \"Buttercup counts differed between fields (Kruskal-Wallis test, H = 6.86, df = 2, "
            "p = 0.032).\""
        ),
        references=("kruskal1952", "freidlin2000"),
        terms=("Kruskal-Wallis test", "epsilon-squared", "Mood's median test"),
        further=(
            "Ranks turn values into places in a queue. The smallest value is first, the next is second, and so "
            "on. One huge value just becomes last in the queue. It cannot pull the result far, as it can pull an "
            "average.",
            "Now mix the plots of all three fields into one queue. If the fields are alike, each field's plots "
            "should be spread along the whole queue. If one field's plots crowd at the back, that field tends to "
            "have more plants.",
            "The test checks how unevenly the fields sit in the queue. Luck alone makes them a bit uneven. The "
            "p-value says how often luck would make them this uneven.",
            "The median test is simpler still. It only asks whether each plot is in the front half or the back "
            "half. That loses detail, so it needs a bigger difference to notice it.",
        ),
    ),
    # ---------------------------------------------------------------- book gaps: F3 (WRS2 t1way and lincon)
    Entry(
        keys=('table.compare_averages_of based_on="trimmed averages"',
              'table.compare_each_pair_of based_on="trimmed averages"'),
        checklist=("L12", "G14"),
        title="Several groups on trimmed averages: Wilcox's robust ANOVA and Yuen's pair tests",
        question="Do the middles of three groups or more differ, when a few far-out values could mislead an "
                 "ANOVA?",
        idea=(
            "Clover counts in the made-up table \"meadow\" are lopsided. North field has 10 plots. Two of them "
            "hold 42 and 51 plants, and the rest hold 22 or fewer. Those two plots pull a plain average up a lot. A "
            "trimmed average sets them aside. With 20 % trimming and 10 plots, the 2 lowest and the 2 highest "
            "counts of each field go. The average of the middle 6 is the trimmed average. "
            "based_on=\"trimmed averages\" compares these across the groups. With three groups or more, it runs "
            "Wilcox's one-way ANOVA on trimmed averages. Like Welch's ANOVA, it lets each group keep its own "
            "spread. The effect size is Wilcox and Tian's explanatory measure, where 0 means no difference. "
            "compare_each_pair_of then compares each pair with Yuen's test. WRS2 adjusts those p-values with "
            "Hochberg's method, which finds a little more than Holm's (chapter 14). \"trimmed averages 10\" sets "
            "aside 10 % at each end instead. Both words need R and its package WRS2."
        ),
        use_when=(
            "You compare three groups or more, and a few values lie far out at one or both ends.",
            "You want to compare the middles of the groups, not their ranks.",
            "The groups may differ in spread.",
        ),
        not_when=(
            "The values are close to bell-shaped. Welch's ANOVA, the default of compare_averages_of(), uses all "
            "of them (this chapter).",
            "There are only two groups. based_on=\"trimmed averages\" then gives Yuen's test (chapter 4).",
            "The same rows are measured in each group. Use matched_by= with based_on=\"trimmed averages\" "
            "(chapter 12).",
            "The rows come in clusters, such as pupils of one school. Use grouped_by= in table.explain "
            "(chapter 12).",
        ),
        code=('underneath:table.compare_averages_of based_on="trimmed averages"',
              'underneath:table.compare_each_pair_of based_on="trimmed averages"'),
        reading=(
            "The first code compares the clover counts of the three fields. The 20 % trimmed averages are 12.8 in "
            "North field, 17.0 in River field and 11.8 in South field. Line 2 gives p = 0.523. If the fields were "
            "truly alike, differences this big or bigger would turn up in about 52 studies of 100. So the data "
            "cannot tell whether the middles differ. Line 3 gives F = 0.696, with 2 and 9.26 degrees of freedom. "
            "The second number is small: trimming leaves 6 plots in each field, and the test allows for unequal "
            "spreads. The effect size is 0.249, between small and medium by the marks of Mair and Wilcox. Its bootstrap "
            "interval runs from 0.0574 to 0.804, so 30 plots say little about it. The second code compares each "
            "pair. North field's trimmed average is 4.17 lower than River field's (95 % CI -20.5 to 12.2). Every "
            "Hochberg-adjusted p-value is 0.769 or more. In a report, write: \"Clover counts did not clearly differ "
            "between fields. A one-way ANOVA on 20 % trimmed averages gave F = 0.70 (df = 2 and 9.3), p = 0.52.\""
        ),
        references=("wilcox2003", "mair2020", "wilcox2011", "hochberg1988"),
        terms=("ANOVA on trimmed averages",),
        further=(
            "Picture ten plots in a field. Most hold a handful of clover plants. Two hold more than 40. Those two "
            "pull the plain average up, so it describes no plot well.",
            "A trimmed average first sets aside a few values at each end. With ten plots and 20 % trimming, the "
            "two smallest and the two largest go. The average of the middle six is left. One wild plot can no "
            "longer drag it far.",
            "Now compare the fields by their trimmed averages. The test asks if the middles differ by more than "
            "luck would give. It does not need the plots to follow a bell curve.",
            "Trimming does throw some information away. When the values are well behaved, the plain average "
            "does a little better.",
        ),
    ),
    Entry(
        keys=('table.compare_averages_of test_method="jonckheere"',),
        checklist=("C08",),
        title="Groups in a natural order: the Jonckheere-Terpstra test",
        question="Do the values rise or fall along groups that have a natural order, such as doses?",
        idea=(
            "A lab grew seedlings at eight doses of chemical A, from 0 to 32. There were three dishes at each "
            "dose. The question is not just whether the doses differ. It is whether roots get shorter as the dose "
            "rises. The Kruskal-Wallis test ignores the order of the groups. Shuffle the dose labels, and it gives "
            "the same answer. The Jonckheere-Terpstra test uses the order. It takes every pair of groups, lower "
            "dose first. For each pair, it counts how often a value of the lower dose lies below a value of the "
            "higher one. A tie counts as one half. The total is called JT. If roots grow with the dose, JT is "
            "large. If they shrink, JT is small. The test is two-sided: it looks for a trend in either direction. "
            "You give the order with in_order=. Choose the order before you see the data. A test that looks for "
            "one pattern finds it with fewer values than a test that looks for any difference."
        ),
        use_when=(
            "The groups have a natural order, such as doses, age bands or grades.",
            "You expect the values to rise, or to fall, along that order.",
            "The values are lopsided, or the groups are small, so ranks suit them.",
        ),
        not_when=(
            "The groups have no order, such as fields or brands. Use based_on=\"ranks\" (this chapter).",
            "The dose is a number, and you want the shape of the curve. Use table.fit_dose_response (chapter 7).",
            "You expect the values to rise and then fall. This test can miss that. Compare the pairs with "
            "compare_each_pair_of() (this chapter).",
        ),
        code=('underneath:table.compare_averages_of test_method="jonckheere"',),
        reading=(
            "Line 1 keeps the 24 rows of chemical A: eight doses with three dishes each. Line 2 gives the median root "
            "length at each dose, in the order given. It falls from 43.5 at dose 0 to 7.50 at dose 32. Line 3 gives p "
            "< 0.0001. If there were truly no trend, a trend this strong or stronger would turn up in fewer than 1 in "
            "10,000 studies. Line 4 gives JT = 9. That is the number of pairs, lower dose first, where the root at the "
            "lower dose was shorter (ties count one half). There are 252 such pairs, and only 9 went that way. So the "
            "roots got shorter as the dose rose. The p-value uses the bell shape as a shortcut, corrected for ties. "
            "The test does not say where the fall starts. For that, compare each dose with the control, with Dunnett's "
            "test later in this chapter. In a report, write: \"Root length fell as the dose rose (Jonckheere-Terpstra "
            "test, JT = 9, p < 0.0001).\""
        ),
        references=("jonckheere1954", "terpstra1952", "hollander2015"),
        terms=("trend", "Jonckheere-Terpstra test"),
        further=(
            "Think of a row of shelves, from the lowest dose to the highest. On each shelf are three dishes of "
            "seedlings. If the chemical harms roots, the roots should get shorter shelf by shelf.",
            "A test that ignores the order only asks if the shelves differ. It would give the same answer if you "
            "mixed up the shelves. So it wastes what you know.",
            "This test compares every lower shelf with every higher shelf. It counts how often the lower shelf "
            "has the shorter root. If the roots truly shrink, that almost never happens.",
            "Because it looks for one pattern, it finds that pattern with fewer dishes. The price is that the "
            "order must be fixed before you look.",
        ),
    ),
    Entry(
        keys=("table.compare_averages_of for_each_group_in= with a list of columns",),
        checklist=("N09",),
        title="Several columns at once: MANOVA",
        question="Do groups differ when two or more columns, taken together, are measured on each row?",
        idea=(
            "The practice table \"school\" has pupils in three classes. Each pupil has marks and hours of study. "
            "You could compare the classes on marks, and then on hours. That is two tests, and two chances of a "
            "false alarm. It also ignores how marks and hours move together. A MANOVA tests all the columns at "
            "once. The name is short for multivariate analysis of variance: an ANOVA of many columns. Its starting "
            "claim is that the classes have the same average in every column. It treats the "
            "averages of each class as one point. Then it asks if the points lie further apart than the spread "
            "within the classes would explain. There are four ways to turn this into one number. simplydata "
            "reports Pillai's trace. It is 0 when the class points sit together, and grows as they move apart. It "
            "is the safest of the four when groups differ in size or in spread. The "
            "answer turns it into an approximate F, which gives the p-value. A small p-value says that the "
            "classes differ somewhere. It does not say in which column. Test each column next. Then adjust their "
            "p-values: make them larger to allow for the number of tests. The next entry, on Holm's method, shows "
            "how."
        ),
        use_when=(
            "Each row has two or more number columns, and you compare groups on all of them.",
            "You want one test of all the columns before you look at each.",
            "The columns are linked, such as height and weight, so separate tests would count the same thing "
            "twice.",
        ),
        not_when=(
            "You care about each column on its own. Use compare_averages_of() for each column, then "
            "table.add_adjusted_p_value_column (chapter 14).",
            "The columns are the same measure at different times. Use matched_by= (chapter 12).",
            "You want to know which mix of columns separates the groups. Use table.add_axes_that_separate_groups "
            "(chapter 17).",
            "The columns have far-out values, and you want a robust MANOVA. simplydata has none yet. PERMANOVA, "
            "table.compare_profiles_of (chapter 17), needs no bell shape. It compares distances, Bray-Curtis by "
            "default, so choose a measure= that suits the columns. It is not robust to far-out values as such, "
            "and groups that differ only in spread can also make it flag.",
        ),
        code=("underneath:table.compare_averages_of for_each_group_in= with a list of columns",),
        reading=(
            "Line 1 says what was tested: marks and hours together, for 180 pupils in 3 classes. They come from 12 "
            "schools, which this example leaves out (chapter 12). The next lines "
            "give each class's averages. Blue averages 47.5 marks and 5.23 hours. Green averages 50.0 and 4.85, "
            "and red 48.0 and 4.92. Then comes the test. Pillai's trace is 0.0331. The approximate F is 1.49, with "
            "4 and 354 degrees of freedom. The p-value is 0.204. If the classes truly had the same averages, "
            "differences this big or bigger would turn up in about 20 studies of 100. So there is no clear sign "
            "that the classes differ. That is no proof that they are alike. The effect size is partial "
            "eta-squared, 0.0166. The classes explain under 2 % of the differences in the two columns together. "
            "Partial means that the share leaves out what any other parts of a model explain. Here there are "
            "none. A later line says how to test each column, and to adjust the p-values. In a report, write: \"The "
            "classes did not clearly differ in marks and study hours together (MANOVA, p = 0.204). Pillai's trace "
            "was 0.033, and the approximate F was 1.49 (df = 4 and 354).\""
        ),
        references=("pillai1955", "olson1974", "olson1976", "huberty1989"),
        terms=("MANOVA", "Pillai's trace", "partial eta-squared"),
        further=(
            "Suppose each pupil has two numbers: marks and hours of study. You can picture each pupil as a dot on "
            "a chart, with marks across and hours up. Each class is then a cloud of dots.",
            "The question is whether the clouds sit in different places. A test of marks alone looks only from "
            "one side. A test of hours alone looks from another side. Two clouds can overlap from both sides and "
            "still sit apart on a slant. Say pupils who study longer usually get higher marks. One class could have "
            "higher marks than its hours would suggest. Its marks alone and its hours alone may not stand out. One "
            "test of both columns together can see that.",
            "It also gives one first answer, where separate tests give many chances of a false alarm. But it does "
            "not guard the tests of each column that follow. Adjust their p-values too.",
            "If this test finds a difference, look at each column next. If it finds none, that is no proof that "
            "the clouds sit in the same place.",
        ),
    ),
    # ---------------------------------------------------------------- which pairs differ
    Entry(
        keys=("table.compare_each_pair_of",),
        checklist=("G05",),
        title="Which pairs differ: Welch's t-tests with Holm's method",
        question="After an overall test, which pairs of groups differ?",
        idea=(
            "Welch's ANOVA found some sign that the three fields differ. Now you want to know which ones. With "
            "three fields there are three pairs. compare_each_pair_of() runs the Welch's t-test of chapter 4 on "
            "each pair. Each test alone has a 5 % chance of a false alarm. Over three tests, the chance of at "
            "least one false alarm is higher. Holm's method allows for that. It sorts the p-values from smallest "
            "to largest. The smallest is multiplied by 3, the next by 2 and the last by 1. No adjusted p-value "
            "may be smaller than the one before it. Then the chance of any false alarm among the pairs stays at "
            "5 % or less. Holm's method always finds at least as much as the older Bonferroni method. That one "
            "multiplies every p-value by the number of pairs. Tests run after an overall test are follow-up "
            "tests. Textbooks call follow-up tests post hoc tests. This one is the default, because each pair "
            "keeps its own spread."
        ),
        use_when=(
            "An overall test of three groups or more found a difference, and you want to know where.",
            "The spreads may differ between groups.",
            "You plan to compare every pair, and there are not many groups.",
        ),
        not_when=(
            "You compare each group with one control group only. Use against= (this chapter).",
            "The values are lopsided. Use based_on=\"ranks\", or test_method=\"dunn\" (this chapter).",
            "You want intervals that hold for all the pairs at once. Use test_method=\"games-howell\" (this "
            "chapter).",
            "The same rows are in each group. Use matched_by= (this chapter).",
        ),
        code=("underneath:table.compare_each_pair_of",),
        reading=(
            "Line 1 says what was done: Welch's t-test for each pair, with Holm's method for 3 pairs. Then comes "
            "one line for each pair. North field averages 2.60 more plants than River field. The adjusted p is "
            "0.515. North field averages 8.60 more than South field, with adjusted p = 0.056. River field "
            "averages 6.00 more than South field, with adjusted p = 0.107. So no pair gives a clear sign on its "
            "own. North against South comes closest. If all three fields truly had the same average, at least one of "
            "the 3 pairs would give so strong a sign in at most about 6 studies of 100. The overall test "
            "found some sign of a difference, yet no pair stands out. That can happen. The overall test pools the "
            "evidence from all the groups. Each pair uses only two. In a report, write: \"Welch's t-tests with "
            "Holm's adjustment compared each pair of fields. On average, North field had 8.6 more plants per plot "
            "than South field, but the difference was not clear (Holm-adjusted p = 0.056). The other pairs gave "
            "p = 0.107 and 0.515.\""
        ),
        references=("holm1979", "aickin1996"),
        terms=("follow-up test", "Holm's method", "adjusted p-value", "Bonferroni method"),
        further=(
            "Think of buying lottery tickets. One ticket rarely wins. Buy twenty, and your chance of some win "
            "grows a lot. Tests work the same way. Each test has a small chance of a false alarm. Run many, and "
            "one false alarm becomes likely.",
            "So when you compare many pairs, you must ask more of each one. The p-values are adjusted upward. "
            "Then the chance of even one false alarm, over all the pairs, stays small.",
            "The simplest fix multiplies every p-value by the number of pairs. That is safe but harsh. Holm's "
            "method is gentler. It is strictest on the smallest p-value and less strict on the others. It still "
            "keeps the overall chance of a false alarm at 5 % or less.",
        ),
    ),
    Entry(
        keys=('table.compare_each_pair_of test_method="tukey"', 'table.compare_each_pair_of test_method="games-howell"'),
        checklist=("G04", "G06"),
        title="Every pair with intervals: Tukey's test and the Games-Howell test",
        question="Which pairs of groups differ, and by how much, with intervals that hold for all the pairs at once?",
        idea=(
            "Holm's method adjusts the p-values. It gives no intervals that allow for the number of pairs. "
            "Tukey's test does. It looks at the largest gap among all the group averages. It asks how big that "
            "gap tends to be by chance alone. Every pair is judged against that yardstick. So the 95 % intervals "
            "hold for all the pairs at once. In 95 studies of 100, every interval holds its true gap. When the "
            "groups differ in size, this is called the Tukey-Kramer test. It is then a little cautious: its "
            "chance of any false alarm is at most 5 %. Tukey's test pools one spread for all the groups. That is "
            "fair only if the true spreads are equal. The Games-Howell test drops that need. Each pair keeps its "
            "own spread, as in Welch's t-test. Use it when the spreads may differ. "
            "Choose between the two before you see the data. The Games-Howell test is approximate. With very small "
            "groups, under about 6 values each, its false alarms can stray from 5 %. simplydata warns when the "
            "largest standard deviation is more than twice the smallest."
        ),
        use_when=(
            "You want the size of each gap, with an interval, for every pair of groups.",
            "Use Tukey's test when the spreads are about equal, and the Games-Howell test when they may differ.",
            "The groups are close to bell-shaped, or each has 30 values or more.",
        ),
        not_when=(
            "You compare each group with one control only. Use against= (this chapter): its intervals are "
            "narrower.",
            "The values are lopsided. Use test_method=\"dunn\" (this chapter).",
            "The same rows are in each group. Use matched_by= (this chapter).",
        ),
        code=('underneath:table.compare_each_pair_of test_method="tukey"',
              'underneath:table.compare_each_pair_of test_method="games-howell"'),
        reading=(
            "The first part is Tukey's test. North field averages 2.60 more plants than River field. The 95 % "
            "interval runs from -5.62 to 10.8, and p = 0.716. North field averages 8.60 more than South field. "
            "The interval runs from 0.376 to 16.8, and p = 0.039. River field averages 6.00 more than South "
            "field. The interval runs from -2.22 to 14.2, with p = 0.186. Then comes a note. The largest standard "
            "deviation is 2.66 times the smallest. So Tukey's need for equal spreads is in doubt. The second part "
            "is the Games-Howell test, which does not need it. North against South gives p = 0.045. The interval "
            "runs from 0.175 to 17.0. The other pairs give p = 0.786 and p = 0.123. Tukey's numbers come from "
            "SciPy and agree with R's TukeyHSD(). The Games-Howell numbers come from R's rstatix package. Plant "
            "counts often vary more where there are more plants. So choose the Games-Howell test for counts like "
            "these before you look. The note bears that out. In a report, write: \"On average, North field had "
            "8.6 more plants per plot than South field (Games-Howell test, p = 0.045). The 95 % CI ran from 0.2 to "
            "17.0.\""
        ),
        references=("kramer1956", "hayter1984", "games1976"),
        terms=("Tukey's test", "Tukey-Kramer test", "Games-Howell test"),
        further=(
            "Picture three runners. You time each one several times, and the times vary. You want to say who is "
            "faster than whom, with a margin for each pair.",
            "One margin alone is easy to give. But here you give three margins at once. If each is right 95 times "
            "in 100, the chance that all three are right is lower. So each margin must be a bit wider.",
            "Tukey's test widens them by just the right amount. Then all the margins are right together 95 times "
            "in 100. It looks at the biggest gap among the runners and asks how big that gets by luck.",
            "Tukey's test assumes that every runner varies by the same amount. If one runner is far steadier, "
            "that is not fair. The Games-Howell test lets each runner keep their own amount of variation.",
        ),
    ),
    Entry(
        keys=('table.compare_each_pair_of test_method="scheffe"', 'table.compare_each_pair_of test_method="lsd"'),
        checklist=("G10",),
        title="Wider and narrower than Tukey: Scheffé's test and Fisher's least significant difference",
        question="What do Scheffé's test and Fisher's least significant difference give, and when do they fit?",
        idea=(
            "Two older follow-up tests sit on either side of Tukey's test. Scheffé's test is the most cautious. "
            "Its intervals hold not only for every pair. They also hold for any mix of groups, such as North and "
            "River together against South. You may even choose such mixes after seeing the data. The price is "
            "width. For pairs alone, its intervals are wider than Tukey's. Fisher's least significant difference, "
            "LSD for short, is the least cautious. It runs a t-test on each pair, with one spread pooled from all "
            "the groups. It does not adjust for the number of pairs. The usual rule is to use it only after an "
            "overall test found a difference. With exactly three groups, that rule keeps the chance of any false "
            "alarm at 5 % or less. With four groups or more, it does not. Both tests pool one spread, as Tukey's "
            "test does. So both need equal spreads."
        ),
        use_when=(
            "Use Scheffé's test when you will compare mixes of groups, not only pairs, perhaps chosen after "
            "seeing the data.",
            "Use Fisher's least significant difference only with exactly three groups, after an overall test "
            "found a difference.",
            "The spreads are about equal, and the groups are close to bell-shaped.",
        ),
        not_when=(
            "You compare pairs only. Use test_method=\"tukey\" (this chapter): its intervals are narrower than "
            "Scheffé's.",
            "There are four groups or more. Fisher's LSD then raises too many false alarms. Use "
            "test_method=\"tukey\" (this chapter).",
            "The spreads may differ. Use test_method=\"games-howell\" (this chapter).",
        ),
        code=('underneath:table.compare_each_pair_of test_method="scheffe"',
              'underneath:table.compare_each_pair_of test_method="lsd"'),
        reading=(
            "The first part is Scheffé's test. North field averages 8.60 more plants than South field. The interval "
            "runs from 0.00955 to 17.2, and p = 0.0497, just below 0.05. Tukey's interval for the same pair ran "
            "from 0.376 to 16.8. Scheffé's is wider, as expected. The other pairs give p = 0.738 and p = 0.213. "
            "The second part is "
            "Fisher's LSD. Its first line says it plainly: the p-values are not adjusted. North against South gives p "
            "= 0.015, with an interval from 1.79 to 15.4. River against South gives p = 0.082, and North against River "
            "p = 0.440. The LSD intervals are the narrowest. There are three fields, and the classic ANOVA of the "
            "first entry gave p = 0.043. So the LSD rule is met: three groups, and the overall test found a "
            "difference. But recall the note on spreads: the largest standard deviation is 2.66 times the smallest. "
            "Both tests pool one spread, so they suit these fields poorly. If you use the LSD, say so. Write: "
            "\"Fisher's LSD, not adjusted: on average, North field had 8.6 more plants per plot than South field (p = "
            "0.015).\""
        ),
        references=("scheffe1953", "hayter1986"),
        terms=("Scheffé's test", "Fisher's least significant difference"),
        further=(
            "Imagine a judge who must rule on many cases in one day. A strict judge rarely blames the innocent, "
            "but lets some guilty people go. A mild judge catches more of the guilty, but blames more innocent "
            "people too.",
            "Follow-up tests make the same trade. Scheffé's test is the strict judge. It guards against false "
            "alarms for every question you could ask of the groups. So it is slow to find a real difference.",
            "Fisher's LSD is the mild judge. It makes no allowance for the number of pairs. With three groups, "
            "a first overall test keeps it honest. With more groups, it raises false alarms too often.",
            "For pairs, Tukey's test sits between the two.",
        ),
    ),
    Entry(
        keys=('table.compare_each_pair_of test_method="dunn"',),
        checklist=("G07",),
        title="Pairs by ranks: Dunn's test",
        question="After a Kruskal-Wallis test, which pairs of groups differ?",
        idea=(
            "The Kruskal-Wallis test found some sign that the fields differ in their ranks. Dunn's test asks which "
            "pairs differ. It uses the same ranks as the overall test. All 30 plots are put in order, from the fewest "
            "buttercups to the most. Each field then has a mean rank: the average rank of the Kruskal-Wallis test. For "
            "each pair of fields, the test compares their mean ranks. It measures the gap in wobbles: how much mean "
            "ranks move by chance alone. Then it turns that into a p-value. Holm's method then adjusts the p-values "
            "for the number of pairs. There is one catch. The ranks come from all the groups. So the answer for one "
            "pair depends on the other groups. Add a fourth field, and the result for North against South can change. "
            "The other choice, based_on=\"ranks\", runs a Mann-Whitney U test on each pair alone. That avoids the "
            "catch. Holm's method adjusts those p-values too."
        ),
        use_when=(
            "An overall rank test, such as the Kruskal-Wallis test, found a difference.",
            "The values are lopsided, have outliers or are ordered scores.",
            "You want the follow-up to use the same ranks as the overall test.",
        ),
        not_when=(
            "You want each pair judged on its own two groups. Use based_on=\"ranks\" (this chapter).",
            "The values are close to bell-shaped. Use compare_each_pair_of() with its default (this chapter).",
            "The same rows are in each group. Use matched_by= (this chapter).",
        ),
        code=('underneath:table.compare_each_pair_of test_method="dunn"',),
        reading=(
            "Line 1 names the test and the adjustment. Dunn's test ran in R, with Holm's method for 3 pairs. Then "
            "each pair has a line. The median of North field is 3.00 higher than that of River field. The "
            "adjusted p is 0.516. The median of North field is 7.50 higher than that of South field, with "
            "adjusted p = 0.035. The median of River field is 4.50 higher than that of South field, with adjusted "
            "p = 0.122. So North and South are the one pair with a clear sign of a difference. If all three fields "
            "were truly alike, at least one of the 3 pairs would give so strong a sign in at most about 4 studies of "
            "100. The medians only describe the gaps. The test itself compares mean ranks. The other two "
            "pairs show no clear sign. That is no proof that those fields are alike. In a report, "
            "write: \"Dunn's test with Holm's adjustment followed a Kruskal-Wallis test. North field tended to have "
            "more plants than South field (p = 0.035). The other pairs gave p = 0.122 and 0.516.\""
        ),
        references=("dunn1964", "holm1979", "benavoli2016"),
        terms=("Dunn's test", "mean rank"),
        further=(
            "Picture all the plots of all the fields standing in one long queue. The plot with the fewest plants "
            "stands first, and the one with the most stands last. Each plot gets its place number.",
            "For each field, take the average of its place numbers. A field near the back has a high average "
            "place. A field near the front has a low one.",
            "Dunn's test compares these average places, two fields at a time. Luck alone moves them a little. The "
            "test asks if the gap is bigger than luck tends to make.",
            "Because all the fields share one queue, a new field would shift every place. So the answer for one "
            "pair can change when another field joins. Testing each pair in its own queue avoids that.",
        ),
    ),
    Entry(
        keys=("table.compare_each_pair_of against=",),
        checklist=("G08",),
        title="Each group against a control: Dunnett's test",
        question="Which treated groups differ from the control group?",
        idea=(
            "The seedling study has a control: dishes with no chemical, dose 0.0. The question is which doses "
            "change the roots, compared with the control. Comparing the doses with each other is not needed. With "
            "eight groups there are 28 pairs, but only 7 against the control. Fewer comparisons need less "
            "adjustment. So Dunnett's test finds real differences more easily than Tukey's test. It compares each "
            "group's average with the control's. Its intervals hold for all the comparisons at once. Like Tukey's "
            "test, it pools one spread from all the groups. So it needs about equal spreads. You name the control "
            "with against=. Choose the control before the study, not after a look at the data. SciPy works out "
            "the p-values with random numbers, so simplydata fixes the seed. The same code then gives the same "
            "answer every time."
        ),
        use_when=(
            "One group is a control, such as no treatment or the usual one.",
            "You care only about each group against that control, not about the other pairs.",
            "The spreads are about equal, and the groups are close to bell-shaped.",
        ),
        not_when=(
            "You want every pair. Use test_method=\"tukey\" (this chapter).",
            "The groups follow an order, and you ask about a trend. Use test_method=\"jonckheere\" (this "
            "chapter).",
            "You want the dose at which the roots are halved. Use table.fit_dose_response (chapter 7).",
        ),
        code=("underneath:table.compare_each_pair_of against=",),
        reading=(
            "Line 1 keeps the 24 rows of chemical A. Line 2 names the control, 0.0, and the 7 other groups. It adds "
            "that SciPy uses random numbers, with seed 1, so the last digit can differ from R's. Then each dose has a "
            "line. At 0.5, the roots average 2.23 shorter than the control. The interval runs from -8.28 to 3.82, and "
            "p = 0.806. A minus sign means shorter than the control. At 1.0, they are 4.23 shorter, with p = 0.242. At "
            "2.0, they are 10.6 shorter. The interval runs from -16.6 to -4.55, and p = 0.0006. If no dose truly "
            "changed the roots, at least one of the 7 comparisons would give so strong a sign in fewer than 1 in "
            "1000 studies. The higher "
            "doses give p < 0.0001, with gaps from 18.7 to 36.4. So the roots are clearly shorter from dose 2.0 on. "
            "Doses 0.5 and 1.0 show no clear sign. That does not prove they are harmless. In a report, write: \"On "
            "average, roots were 10.6 shorter at dose 2.0 than in the control (Dunnett's test, p = 0.0006). The 95 % "
            "CI ran from 4.6 to 16.6 shorter.\""
        ),
        references=("dunnett1955",),
        terms=("control group", "Dunnett's test"),
        further=(
            "A study often has one group that gets nothing new. This control group shows what happens anyway. "
            "Each treated group is then judged against it.",
            "You could compare every group with every other. But most of those comparisons do not answer your "
            "question. Each extra comparison has a cost: the test must be stricter to keep false alarms rare.",
            "By asking only about the control, the test makes fewer comparisons. So it can be less strict with "
            "each one. That makes it better at finding a real effect of a treatment.",
            "The control should be chosen before the study. Picking it after seeing the data would bend the "
            "result.",
        ),
    ),
    Entry(
        keys=('table.compare_each_pair_of show="letters"',),
        checklist=("G11",),
        title="Letters for groups: the letter display",
        question="How can I show in a table or a chart which groups differ from which?",
        idea=(
            "With many groups, a list of every pair is hard to read. Papers often show letters next to each group "
            "instead. Groups that share a letter do not differ clearly. Groups with no letter in common do. Take "
            "the buttercup fields and Tukey's test. North field gets a, River field ab and South field b. North "
            "and South share no letter, so they differ. River shares a with North and b with South. So it differs "
            "clearly from neither. Papers and software call group letters a compact "
            "letter display. The letters "
            "come from the adjusted p-values of all the pairs. A pair counts as different when its p-value is "
            "below 0.05. Letters hide the size of each gap. They also turn a p-value of 0.049 and one of 0.051 "
            "into opposite answers. So give the gaps and their intervals as well. Choose the test for the pairs "
            "first. The letters follow from it."
        ),
        use_when=(
            "You show many groups in a table or a bar chart, and want to mark which ones differ.",
            "Your field or your journal expects letters.",
            "You have already chosen the follow-up test, such as Tukey's test.",
        ),
        not_when=(
            "There are only two or three groups. Give each pair with its interval, with compare_each_pair_of() "
            "(this chapter).",
            "The size of each gap matters to the reader. Show the intervals from test_method=\"tukey\" (this "
            "chapter).",
            "You compare each group with a control only. Use against= (this chapter).",
        ),
        code=('underneath:table.compare_each_pair_of show="letters"',),
        reading=(
            "The code runs Tukey's test and asks for letters with show=\"letters\". The first lines are Tukey's test, "
            "as in the entry on Tukey's test. The note says the largest standard deviation is 2.66 times the smallest. "
            "So the spreads may differ, and the entry on Tukey's test chose the Games-Howell test. Here Tukey's test "
            "only shows how letters work. show=\"letters\" works with test_method=\"games-howell\" too, and gives the "
            "same letters here. The last line gives the letters: North field a, River field ab and South field b. "
            "Groups that share a letter could not be told apart. Their Tukey p-value is 0.05 or more. North and South "
            "share no letter. Their Tukey p-value is 0.039, below 0.05. River shares a letter with each. Its p-values "
            "are 0.716 against North and 0.186 against South. The letters come from R's multcompView package. The "
            "default, Welch's t-tests with Holm's method, gave no adjusted p-value below 0.05. With it, all three "
            "fields would share the letter a. So the letters depend on the test you choose. Choose it before you look. "
            "In a report, put the letters next to each field. Say that they come from Tukey's test at the 5 % level. "
            "With only three fields, a list of the pairs would be easy to read too. Three fields keep the example "
            "small."
        ),
        references=("piepho2004",),
        terms=("group letters",),
        further=(
            "Imagine five brands of bread, tested for softness. A table of every pair would have ten lines. That "
            "is hard to take in at a glance.",
            "Letters squeeze it into one line. Each brand gets one or more letters. If two brands share a letter, "
            "the test could not tell them apart. If they share none, it could.",
            "A brand with two letters sits between the others. It is not clearly different from either side.",
            "Letters are handy, but they hide a lot. They do not say how big a gap is. A gap that only just "
            "misses the cut-off looks the same as no gap at all.",
        ),
    ),
    Entry(
        keys=("table.compare_each_pair_of matched_by=", 'table.compare_each_pair_of matched_by=, test_method="nemenyi"',
              'table.compare_each_pair_of matched_by=, test_method="conover"'),
        checklist=("G09",),
        title="Pairs of matched groups: Nemenyi's test and Conover's test",
        question="When the same rows are measured in each group, which pairs of groups differ?",
        idea=(
            "A clinic measured pain in 200 patients at weeks 0, 4 and 8. Each patient is in all three weeks. So "
            "the weeks are not independent groups. A patient with much pain at week 0 likely still has more pain "
            "than other patients at week 8. matched_by=\"patient\" tells simplydata which rows belong together. "
            "By default, each pair of weeks gets its own signed-rank test, as in chapter 4. Holm's method adjusts "
            "the p-values. Two other tests rank the weeks within each patient: 1 for the lowest pain and 3 for "
            "the highest. Then they compare the mean rank of each week. The Friedman test does the same for all "
            "the weeks at once. It is the rank test of matched groups, and chapter 12 covers it. Nemenyi's test "
            "allows for all the pairs at once. Conover's test is a t-test on the same ranks, and less cautious. "
            "Holm's method adjusts its p-values too. Both tests share a catch seen earlier in this chapter. The answer "
            "for one pair depends on the other groups."
        ),
        use_when=(
            "The same rows, such as patients, are measured in each group, such as visits.",
            "The values are ordered scores or lopsided, so ranks suit them.",
            "Use Nemenyi's or Conover's test to follow up a Friedman test.",
        ),
        not_when=(
            "Each row is in one group only. Use test_method=\"dunn\" (this chapter).",
            "You want each pair judged on its own two weeks. Leave out test_method=, for the Wilcoxon "
            "signed-rank tests (this chapter).",
            "The values are close to bell-shaped, and you want the change in averages. Use "
            "table.compare_matched_columns (chapter 12).",
        ),
        code=('underneath:table.compare_each_pair_of matched_by=, test_method="nemenyi"',
              'underneath:table.compare_each_pair_of matched_by=, test_method="conover"'),
        reading=(
            "The code first gathers the three pain columns into rows, with gather_into_rows(). Each patient then "
            "has three rows, one for each week. The first part is Nemenyi's test. Week 0 has a mean rank of 2.73, "
            "week 4 of 1.90 and week 8 of 1.37. So pain ranks highest at week 0 and falls over time. Every pair "
            "gives p < 0.0001. If the weeks truly had the same typical pain, differences this big or bigger "
            "would turn up in fewer than 1 in 10,000 studies. Nemenyi's p-values already allow for all the pairs. "
            "Do not adjust them again. The second part is Conover's test, adjusted with Holm's method. It gives "
            "p < 0.0001 for every pair too. A note after each part repeats the catch of mean ranks. In a report, "
            "write: \"Pain fell over the 8 weeks. Every pair of weeks differed (Nemenyi's test, p < 0.0001 for "
            "each pair).\""
        ),
        references=("demsar2006", "conover1979", "benavoli2016"),
        terms=("Friedman test", "Nemenyi's test", "Conover's test"),
        further=(
            "Suppose you ask the same patients about their pain three times. Some patients always feel more pain "
            "than others. That is part of who they are, not part of the weeks.",
            "To see the effect of time, compare each patient with themselves. Rank each patient's three weeks: "
            "lowest pain first, highest last. Now every patient uses the same scale, from 1 to 3.",
            "If time made no difference, each week would get low and high ranks about equally. If pain falls, the "
            "early weeks collect the high ranks.",
            "The tests compare the average rank of each week, two weeks at a time. They allow for the number of "
            "pairs, so false alarms stay rare.",
        ),
    ),
    # ---------------------------------------------------------------- spreads
    Entry(
        keys=("table.compare_spreads_of", "table.compare_spreads_of test_method=\"o'brien\"",
              'table.compare_spreads_of test_method="biggest over smallest spread"'),
        checklist=("C10", "C21"),
        title="Do the spreads differ: Levene's test, O'Brien's test and Hartley's Fmax",
        question="Do some groups vary more than others?",
        idea=(
            "Sometimes the spread itself is the question. A new machine may cut parts more evenly than an old "
            "one. Spreads also matter when you choose a test. Tukey's test and the classic ANOVA need equal "
            "spreads. Levene's test turns spread into distances. For each value, it finds the distance from the "
            "centre of its group. A group with a wide spread has large distances. Then it runs a one-way ANOVA on "
            "those distances. Levene's own test, from 1960, took the group average as the centre. In 1974, Brown "
            "and Forsythe took the median instead. That copes better with values that are not bell-shaped. "
            "simplydata uses the median, so its test is the Brown-Forsythe test. Many programs still call it "
            "Levene's test. O'Brien's test works in a "
            "similar way. It turns each value into a score. In each group, the average score is the group's "
            "variance. Then it runs a one-way ANOVA on the scores. Hartley's Fmax is the biggest variance divided "
            "by the smallest. It needs groups of the same size and bell-shaped values. Slightly lopsided values "
            "easily fool it. Do not use a spread test as a gate before Welch's ANOVA. Welch's test does not need "
            "equal spreads, so simply use it."
        ),
        use_when=(
            "The spread itself is your question, such as which machine works more evenly.",
            "You want to describe how much the spreads differ, next to the averages.",
            "The values may not be bell-shaped. Levene's test copes with that.",
        ),
        not_when=(
            "There are only two groups, and you want an interval for the ratio of the spreads. Use "
            "test_method=\"f\" (this chapter), for bell-shaped values only.",
            "You plan Welch's ANOVA or Welch's t-tests. They need no check of spreads. Use compare_averages_of() "
            "(this chapter).",
            "You want to show that the spreads are the same. A large p-value cannot show that. Use same_within= "
            "(chapter 14).",
            "The groups differ in size, or the values may not be bell-shaped. Do not use Hartley's Fmax; use "
            "Levene's test, the default of table.compare_spreads_of (this chapter).",
        ),
        code=("underneath:table.compare_spreads_of", "underneath:table.compare_spreads_of test_method=\"o'brien\"",
              'underneath:table.compare_spreads_of test_method="biggest over smallest spread"'),
        reading=(
            "The code keeps the Maths marks: 18 children in three classes. The first part is Levene's test. Line 2 "
            "gives each class's standard deviation: 12.3 in A, 20.4 in B and 14.1 in C. Line 3 gives p = 0.609. If the "
            "classes truly had the same spread, differences this big or bigger would turn up in about 61 studies of "
            "100. That does not show that the spreads are equal. Line 4 gives F = 0.513, with 2 and 15 degrees of "
            "freedom. The second part is O'Brien's test, on the same marks. It gives F = 0.781 and p = 0.476. The next "
            "line, 0.4758710637074666, is the same p-value with all its digits. The code read it from the result with "
            "get_cell_at(). The third part is Hartley's Fmax, on the same three classes of 6. Fmax is 2.76: the "
            "variance of class B over that of class A. Its p-value is 0.532. The test found no clear sign, but "
            "with 18 children it could easily miss one. In a report, "
            "write: \"The spread of marks showed no clear difference between classes (Levene's test, median-centred, p "
            "= 0.61). F was 0.51, with 2 and 15 degrees of freedom.\""
        ),
        references=("brown1974", "conover1981", "obrien1981", "hartley1950"),
        terms=("Levene's test", "Brown-Forsythe test", "O'Brien's test", "Hartley's Fmax"),
        further=(
            "Two groups can have the same average and still differ. Picture two archers. Both aim at the centre, "
            "on the whole. One puts every arrow close together. The other scatters them across the target.",
            "The spread says how far the values stray from their middle. A spread test asks if some groups stray "
            "more than others.",
            "Levene's test measures how far each value lies from its group's middle. Then it asks if those "
            "distances are bigger in some groups. So a question about spread becomes a question about the "
            "average distance.",
            "Small groups give rough spreads. So with few values, even quite different spreads may not stand "
            "out.",
        ),
    ),
    Entry(
        keys=('table.compare_spreads_of test_method="bartlett"', 'table.compare_spreads_of test_method="fligner"'),
        checklist=("C11",),
        title="Spreads, two more ways: Bartlett's test and the Fligner-Killeen test",
        question="Which other tests compare the spreads of several groups, and how do they differ from Levene's?",
        idea=(
            "Bartlett's test compares the variances of the groups directly. It is one of the most sensitive tests of "
            "spread, when values are bell-shaped. But it is badly misled when they are not. To it, values with long "
            "tails look like unequal spreads. It then raises false alarms far too often. A large study by Conover and "
            "two colleagues showed this in 1981. So simplydata's answer says that it assumes bell-shaped values. The "
            "Fligner-Killeen test goes the other way. It takes each value's distance from its group's median. Then it "
            "ranks those distances, and compares the groups' ranks. Lopsided values and outliers barely move it. In "
            "the same study, it was among the few tests that kept false alarms near 5 % without a bell shape. The "
            "median-centred Levene's test was another. Choose your test of spread before you see the data."
        ),
        use_when=(
            "Use Bartlett's test only when you are sure the values in each group are bell-shaped.",
            "Use the Fligner-Killeen test when the values may be lopsided or have outliers.",
            "The spread itself is your question, or you want to describe how much the spreads differ.",
        ),
        not_when=(
            "The values may not be bell-shaped. Do not use Bartlett's test. Use the default, Levene's test, or "
            "test_method=\"fligner\" (this chapter).",
            "There are only two groups, and you want an interval. Use test_method=\"f\" (this chapter), for "
            "bell-shaped values only.",
            "You plan Welch's ANOVA. It needs no check of spreads. Use compare_averages_of() (this chapter).",
        ),
        code=('underneath:table.compare_spreads_of test_method="bartlett"',
              'underneath:table.compare_spreads_of test_method="fligner"'),
        reading=(
            "The code runs three tests on the buttercup counts. The standard deviations are 9.29 in North field, "
            "8.15 in River field and 3.50 in South field. The first part is Levene's test, the default. It gives "
            "F = 2.97 and p = 0.068. If the fields truly had the same spread, differences this big or bigger "
            "would turn up in about 7 studies of 100. The second part is Bartlett's test. It gives K-squared = "
            "7.41 and p = 0.025. The third part is the Fligner-Killeen test. It gives a chi-square of 6.60 and "
            "p = 0.037. So the tests disagree a little. Two give p below 0.05, and Levene's does not. All three "
            "point the same way, though: South field varies less. Counts of plants are rarely bell-shaped. So "
            "Fligner-Killeen or Levene suits them better than Bartlett. The note after each test says that "
            "Welch's ANOVA needs no equal spreads. Report the test you chose before the look, here the default. Do "
            "not switch to the test with the smallest p-value. In a report, write: \"The spread of plant counts "
            "showed no clear difference between fields (Levene's test, median-centred, p = 0.068). F was 2.97, "
            "with 2 and 27 degrees of freedom.\""
        ),
        references=("bartlett1937", "fligner1976", "conover1981"),
        terms=("Bartlett's test", "Fligner-Killeen test"),
        further=(
            "A smoke alarm can be too touchy. If it goes off at burnt toast, it soon stops being useful. Some "
            "tests of spread are like that.",
            "Bartlett's test works well when values are bell-shaped. But real data often have a few far-out "
            "values. Bartlett's test mistakes those for a wider spread. It then cries out when nothing is wrong.",
            "The Fligner-Killeen test is calmer. It puts the distances from the middle in order, and uses only "
            "their places in the queue. One far-out value just takes the last place. It cannot pull the answer "
            "far.",
            "So when you are not sure about the shape of the values, choose the calmer test.",
        ),
    ),
    Entry(
        keys=('table.compare_spreads_of test_method="f"', 'table.compare_spreads_of test_method="ansari"',
              'table.compare_spreads_of test_method="mood"'),
        checklist=("C12", "C13"),
        title="The spreads of two groups: the F test, the Ansari-Bradley test and Mood's test",
        question="Does one of two groups vary more than the other, and by how much?",
        idea=(
            "With two groups, the spreads can be compared as a ratio. The F test divides the variance of one "
            "group by that of the other. A ratio near 1 means similar spreads. The answer gives an interval for "
            "the ratio. But the F test needs bell-shaped values, just as Bartlett's test does. Long tails "
            "fool it badly. The Ansari-Bradley test and Mood's test use ranks instead. They put both groups in "
            "one queue. If one group varies more, its values crowd at both ends of the queue. The other group's "
            "values crowd in the middle. The Ansari-Bradley test scores each value by how near it is to an end. "
            "Mood's test scores it by the squared distance from the middle of the queue. "
            "This is not Mood's median test, earlier in this chapter. Both assume that the two "
            "groups share the same middle. If the medians differ, they can mistake a shift for a spread."
        ),
        use_when=(
            "You compare the spreads of exactly two groups.",
            "Use the F test only when both groups are bell-shaped, and you want an interval for the ratio.",
            "Use the Ansari-Bradley test or Mood's test when the shape is in doubt, and both groups have about "
            "the same median.",
        ),
        not_when=(
            "There are three groups or more. Use the default of compare_spreads_of(), Levene's test (this "
            "chapter).",
            "The two medians differ. Use compare_spreads_of() with its default, Levene's test. It measures "
            "distances from each group's own median (this chapter).",
            "The values may not be bell-shaped, and you meant to use the F test. Use test_method=\"ansari\" or "
            "the default (this chapter).",
        ),
        code=('underneath:table.compare_spreads_of test_method="f"',
              'underneath:table.compare_spreads_of test_method="ansari"',
              'underneath:table.compare_spreads_of test_method="mood"'),
        reading=(
            "The data are the ages of patients in two wards. This entry reports Mood's test, chosen beforehand. Ages "
            "have many tied values. With ties, SciPy's Ansari-Bradley p-value differs from R's, so simplydata runs "
            "R ansari.test() itself. Mood's test gives the same p-value in both. The standard deviation is 12.6 in intensive care and "
            "15.4 in surgery. The first part is the F test. The ratio of the variances, intensive care over surgery, "
            "is 0.674. Its 95 % interval runs from 0.485 to 0.952, below 1. The p-value is 0.025. The degrees of "
            "freedom, 106 and 192, are each ward's size minus 1. The second part is the Ansari-Bradley test, with p = "
            "0.0002. The third part is Mood's test, with z = -3.30 and p = 0.0010. If the two wards truly had the same "
            "spread, a difference this big or bigger would turn up in fewer than 1 in 1000 studies. All three agree: "
            "ages in intensive care vary less. In a report, write: \"Ages varied less in intensive care than in "
            "surgery (Mood's test, z = -3.30, p = 0.001).\""
        ),
        references=("box1953", "ansari1960", "mood1954"),
        terms=("F test of two variances", "Ansari-Bradley test", "Mood's test of scale"),
        further=(
            "Compare two classrooms by the ages of their pupils. In one, everyone is about ten. In the other, "
            "ages run from six to fourteen. The middle is the same, but the spread is not.",
            "One way to compare spreads is to divide one by the other. If the result is near one, the spreads "
            "are similar. If it is far from one, they differ.",
            "That works well only for bell-shaped values. A few far-out ages would throw it off.",
            "The rank tests line up all the pupils, from youngest to oldest. If one classroom has a wider spread, "
            "its pupils fill both ends of the line. The other classroom's pupils sit near the middle. The tests "
            "check for that pattern.",
        ),
    ),
]
