"""Chapter 4 of "Statistics with simplydata": one and two groups.

One Entry per method (docs/stats_book/plan.py says what an entry holds). The code of each entry is taken by key from
an example that a test already runs; the text is written for this book (CC BY 4.0, docs/stats_book/LICENSE).
"""

from __future__ import annotations

from stats_book.plan import Entry

ENTRIES = [
    # ---------------------------------------------------------------- two groups: their averages
    Entry(
        keys=("table.compare_averages_of", 'table.compare_averages_of test_method="student"'),
        checklist=("B02", "B03", "F01", "F05"),
        title="Two averages: Welch's t-test and Student's t-test",
        question="Is the average of one group really different from the average of another, or could the gap be "
                 "chance?",
        idea=(
            "180 pupils sat a test. 65 of them had no breakfast that morning, and 115 did. The pupils with no "
            "breakfast averaged 46.3 marks, and the others 49.7. Is the gap of 3.4 marks real, or chance? Each pupil "
            "is in one group only, so the groups are independent. But the pupils come from 12 schools, and pupils of "
            "one school tend to be alike. This entry leaves that out, to show the test by itself. The test's "
            "starting claim is that the two "
            "true averages are the same. Then it measures the gap in wobbles, as in chapter 3. The wobble of a gap "
            "comes from the spread and the size of both groups. Welch's t-test lets each group keep its own "
            "spread. Student's t-test, the older one, mixes the two spreads into one shared spread. That is fair "
            "only when the true spreads are equal. Welch's test works well in both cases, so simplydata uses it "
            "unless you ask for Student's test. The answer also gives an effect size: a number for how big the gap "
            "is, whatever the units. Hedges' g is the gap divided by the usual spread inside each group. It is "
            "Cohen's d of chapter 3, with a small correction for small groups."
        ),
        use_when=(
            "You compare the averages of two groups, and each row is in one group only.",
            "The values are numbers, such as marks, weights or times.",
            "Each group is close to bell-shaped, or has 30 values or more that are not strongly lopsided.",
            "Use Student's t-test only when you know the true spreads are equal, which is rare.",
        ),
        not_when=(
            "The same people are measured twice. Use table.compare_before_and_after (this chapter).",
            "You care about typical values more than averages, and the values are lopsided. Use "
            "based_on=\"ranks\" (this chapter).",
            "There are three groups or more. Use the same word, compare_averages_of() (chapter 5).",
            "Rows come in clusters, such as pupils of the same school. Use grouped_by= in table.explain (chapter "
            "12). Here it gives a gap of 3.39 marks (95 % CI 0.356 to 6.42, p = 0.029), so the schools matter.",
            "You want to show that two averages are the same. A large p-value cannot show that. Use same_within= "
            "(chapter 14).",
            "The values are times until an event, and some events have not happened yet. Use "
            "table.compare_survival (chapter 11).",
        ),
        code=('underneath:table.compare_averages_of test_method="student"',),
        reading=(
            "The first part is Welch's t-test. The pupils with no breakfast average 46.3 marks, and the others 49.7. "
            "So the pupils with no breakfast score 3.40 marks lower. The 95 % interval of the gap runs from -6.82 to "
            "0.00914. It just includes 0. Hedges' g is -0.307, with an interval from -0.611 to -0.00187. That one "
            "just leaves out 0: the two intervals are worked out in different ways, so they can disagree at the "
            "edge. By Cohen's rough marks, 0.2 is small and 0.5 medium. So this gap is small. Line 2 gives p "
            "= 0.051. If there were truly no difference, a gap this big or bigger would turn up in about 5 studies "
            "of 100. Line 3 gives t = -1.97 with 130.432 degrees of freedom. Welch's degrees of freedom need not be "
            "whole numbers. The second part is Student's t-test. Its t is -1.99, with 178 degrees of freedom: 180 "
            "pupils minus 2. Its p is 0.049, just below 0.05. Both tests tell the same story: some sign of a gap, "
            "but weak. Do not call one result real and the other not. In a report, write: \"Pupils with no "
            "breakfast scored 3.4 marks lower (95 % CI -6.8 to 0.0; Hedges' g = -0.31). Welch's t-test gave t = "
            "-1.97, df = 130.4, p = 0.051.\""
        ),
        references=("welch1947", "delacre2017", "hedges1981", "cohen1988"),
        terms=("independent groups", "Welch's t-test", "Student's t-test", "effect size", "Hedges' g"),
        further=(
            "Two groups of pupils took the same test. One group scored a bit higher on the whole. But pupils "
            "differ a lot from one to the next. So two groups picked at random will never score just the same. "
            "The real question is whether the gap is bigger than such luck tends to make.",
            "Two things decide that. The first is how much the marks spread within each group. If marks run from "
            "10 to 90, a gap of 3 is easy to get by luck. If they run from 45 to 55, it is not. The second is how "
            "many pupils there are. With many pupils, luck tends to cancel out, so the group averages move less.",
            "The test puts both things into one number, t. It is the gap divided by how much such a gap tends to "
            "move from sample to sample. A big t is hard to get by luck alone.",
            "The p-value then says how often luck alone would give a gap this big or bigger. It does not say how "
            "big the gap is. For that, look at the gap itself, its interval, and the effect size.",
        ),
    ),
    Entry(
        keys=("table.compare_averages_of sides=",),
        checklist=("B14",),
        title="One direction only: the one-sided t-test",
        question="I only care whether one group is higher. Can the test look in that direction alone?",
        idea=(
            "Most tests are two-sided. They look for a gap in either direction: no breakfast could score higher or "
            "lower. Sometimes only one direction matters, and you know that before you see the data. A school may "
            "plan to hand out free breakfasts only if breakfast helps. A gap the other way would lead to the same "
            "choice as no gap. A one-sided test then asks only about the direction you chose. Its p-value counts "
            "only gaps in that direction. When the data lean that way, its p-value is half the two-sided one. So "
            "it is easier to get a small p-value. That is why the direction must be fixed beforehand. Choosing it "
            "after a look at the data doubles the chance of a false alarm. In simplydata, write sides=1 and name "
            "the group that should be higher with higher=. The interval of the gap is then one-sided too. It has a "
            "limit on one side only; the other side is open."
        ),
        use_when=(
            "A gap in the other direction would mean the same to you as no gap at all.",
            "You fix the direction before you see the data, and you can say so in the report.",
            "The study plan, or the field's rules, name a one-sided test.",
        ),
        not_when=(
            "You chose the direction after looking at the data. Use the usual two-sided test, sides=2 (this "
            "chapter).",
            "A gap in either direction would matter, such as a medicine that might harm. Use sides=2 (this "
            "chapter).",
            "You want to show that a new treatment is not worse by more than a margin. Use not_lower= with "
            "same_within= (chapter 14).",
            "There are three groups or more. simplydata refuses sides=1 there. Compare two groups at a time with "
            "compare_each_pair_of() (chapter 5).",
        ),
        code=("underneath:table.compare_averages_of sides=",),
        reading=(
            "The code asks whether the pupils who had breakfast score higher, with higher=\"yes\". The first line "
            "gives the same averages as before, and again leaves out the 12 schools: 46.3 marks with no breakfast "
            "and 49.7 with breakfast. The gap is "
            "3.40. The interval of the gap is one-sided now. It says the gap, no minus yes, is at most -0.546. In "
            "other words, breakfast pupils score at least about 0.5 marks more. Hedges' g is still -0.307. Its "
            "interval, -0.611 to -0.00187, is still the two-sided one. Line 2 gives p = 0.025. If pupils who had "
            "breakfast truly did not score higher, a gap this big or bigger would turn up in about 3 studies of "
            "100. That is half of the two-sided 0.051 of the previous entry. The last line says that the test looks in "
            "one direction only, as asked before seeing the data. A result in the other direction, however large, "
            "would not count. Say when and why the direction was chosen. In a report, write: \"As planned, we "
            "tested one direction only. Pupils who had breakfast scored higher (one-sided Welch's t-test, t = -1.97 "
            "for no minus yes, df = 130.4, p = 0.025).\""
        ),
        references=("ruxton2010", "welch1947"),
        terms=("two-sided test", "one-sided test"),
        further=(
            "Picture a coin you think may land heads too often. You toss it and count. If you only want to know "
            "about too many heads, too many tails does not interest you. So you only look at one end of the "
            "results.",
            "A test that looks at one end is one-sided. One that looks at both ends is two-sided. The one-sided "
            "test finds a gap in its direction more easily. That is fair only if you would truly have ignored a "
            "gap the other way.",
            "The trap is to look at the data first, see which way they lean, and then pick that side. You gave "
            "luck two chances, but count only one. So the side must be chosen before the data are seen, and "
            "written down.",
        ),
    ),
    Entry(
        keys=("table.compare_averages_of p_value_by=",),
        checklist=(),
        title="A p-value from shuffling the groups: the shuffling test of two averages",
        question="Can I get a p-value for the gap between two averages without the t distribution?",
        idea=(
            "The t-test takes its p-value from the t distribution of chapter 2. That holds when the values are "
            "close to bell-shaped, or there are many of them. Shuffling needs neither. Suppose breakfast made no "
            "difference. Then the labels \"yes\" and \"no\" are just tags on the pupils. Any other way of handing "
            "out 65 \"no\" tags and 115 \"yes\" tags would be just as likely. So simplydata shuffles the tags at "
            "random and works out the gap in averages again. It does this 9999 times. It counts the shuffles with a "
            "gap at least as big as the real one, on the same side. The p-value is twice that share. This is a "
            "shuffling test, which textbooks call a permutation test. The seed fixes the shuffles, so the same code "
            "gives the same p-value. With few rows there are fewer ways to hand out the tags than 9999. Then "
            "simplydata tries every way, and the p-value is exact. The gap, its interval and Hedges' g stay those "
            "of the t-test."
        ),
        use_when=(
            "You compare the averages of two groups, and you doubt the t distribution fits, such as with small, "
            "lopsided groups.",
            "Swapping the group labels is fair when there is truly no difference. This is so in a randomised "
            "trial, where chance alone decides who goes in which group.",
            "You want a p-value that anyone can repeat with the same seed.",
        ),
        not_when=(
            "The groups differ in spread as well as in average. Shuffling then tests the spread too, not only the "
            "averages. Use Welch's t-test, the default of compare_averages_of() (this chapter).",
            "The same people are measured twice. Use p_value_by=\"shuffling\" in table.compare_before_and_after "
            "(this chapter), which swaps the values within rows.",
            "You want an interval from resampling. Use table.find_interval_of (chapter 3), or "
            "interval_by=\"bootstrap\" in table.explain (chapter 14).",
            "There are three groups or more. The same option then shuffles the groups for the analysis of "
            "variance, the test of three averages or more; see compare_averages_of() (chapter 5).",
        ),
        code=("underneath:table.compare_averages_of p_value_by=",),
        reading=(
            "This example too leaves out the 12 schools. The first line is the same as for Welch's t-test. It gives "
            "46.3 marks with no breakfast, 49.7 with "
            "breakfast, and a gap of 3.40. The interval, -6.82 to 0.00914, and Hedges' g, -0.307, are unchanged. "
            "Only the p-value is new. Line 2 gives p = 0.043. If there were truly no difference, a gap this big or "
            "bigger would turn up in about 4 studies of 100. The t distribution gave 0.051. Both say the same: the "
            "gap is on the edge of what luck makes. Line 3 says how the p-value was found. The group labels were "
            "shuffled 9999 times, with seed 1. The same seed gives the same p-value. Another seed would give a "
            "slightly different p-value. Name the number of shuffles and the seed, so a reader can repeat it. In a "
            "report, write: \"Pupils with no breakfast scored 3.4 marks lower (95 % CI -6.8 to 0.0). The p-value "
            "from 9999 shuffles of the group labels (seed 1) was 0.043.\""
        ),
        references=("ernst2004",),
        terms=("shuffling test", "randomised trial", "analysis of variance"),
        further=(
            "Put the 180 marks on cards. Tag 115 of them with the word breakfast, and the other 65 with no "
            "breakfast. If breakfast truly does not matter, the tags could have gone on any cards. Each pupil's mark "
            "would stay the same; only the tag would differ.",
            "So shuffle the tags and deal them out again, at random. Work out the gap between the two new groups. "
            "Do it thousands of times. You now have a pile of gaps that luck alone made.",
            "Then look at the real gap. Count the shuffled gaps that are at least as big, on the same side. Double "
            "their share of the pile, because a gap on the other side would count too. That is the p-value. If "
            "few shuffled gaps reach the real one, luck is a poor reason for it.",
            "This needs no bell shape and no formula. It needs only one thing: that swapping the tags is fair when "
            "nothing is going on. In a trial where a coin decided the groups, that is true by design.",
        ),
    ),
    # ---------------------------------------------------------------- two groups: ranks
    Entry(
        keys=("table.compare_averages_of based_on=", 'table.compare_averages_of test_method="wilcoxon rank sum"'),
        checklist=("B05", "B07", "F03"),
        title="Two groups by ranks: the Mann-Whitney U test and the Hodges-Lehmann shift",
        question="Do the values of one group tend to lie higher than those of the other, without assuming a bell "
                 "shape?",
        idea=(
            "Put all 180 marks in one line, from low to high. Number them 1, 2, 3 and so on. A value's number is "
            "its rank. Tied values share the average of their places: two marks tied for places 7 and 8 both get "
            "7.5. The Mann-Whitney U test then asks one question. If you pick one pupil from each group, how often "
            "is the breakfast pupil's mark higher? If the groups do not differ, that happens about half the time. "
            "U counts it over every way of taking one pupil from each group. Ranks do not care how far out a value "
            "lies, so a few extreme values matter little. Many people think this test compares medians. It does "
            "not. Two groups with the same median can still give a small p-value. The Hodges-Lehmann shift gives "
            "the size of the gap: the median of all those gaps between two pupils. The rank-biserial correlation "
            "is the effect size. It is the share of those ways where the first group is higher, minus the share "
            "where it is lower. So it runs from -1 to 1."
        ),
        use_when=(
            "You compare two groups, each row in one group only.",
            "The values are lopsided, have extreme values, or are ordered scores such as 1 to 5.",
            "You want to know whether one group's values tend to lie higher, with a shift and its interval.",
            "The groups have a similar spread and shape, so that a shift describes the gap well.",
        ),
        not_when=(
            "The groups differ much in spread or shape. Use test_method=\"brunner-munzel\" (this chapter).",
            "You want to compare averages, such as total costs. Use Welch's t-test, the default of "
            "compare_averages_of() (this chapter).",
            "The same people are measured twice. Use based_on=\"ranks\" in table.compare_before_and_after (this "
            "chapter).",
            "There are three groups or more. based_on=\"ranks\" then gives the Kruskal-Wallis test (chapter 5).",
        ),
        code=("underneath:table.compare_averages_of based_on=",
              'underneath:table.compare_averages_of test_method="wilcoxon rank sum"'),
        reading=(
            "The first part is the Mann-Whitney U test on the breakfast data, with the 12 schools left out. The "
            "median mark is 45 with no "
            "breakfast and 48 with breakfast. The rank-biserial correlation is -0.163, with an interval from "
            "-0.328 to 0.0111. The Hodges-Lehmann shift is -3.00 marks. Its interval runs from -7.00 to almost "
            "exactly 0; the printout writes 2.61e-05. Line 2 gives p = 0.069. If there were truly no difference, a "
            "gap this big or bigger would turn up in about 7 studies of 100. Line 3 gives U = 3126.5. When a group "
            "has 50 values or more, the p-value comes from the bell shape. Ranks are whole numbers, but the bell "
            "shape is smooth. A small fix, the continuity correction, makes up for that. The second part keeps the "
            "Maths marks of classes A and B, 6 children each. The Wilcoxon rank-sum test gives z = 0.240 and p = "
            "0.810. Here it uses no correction, and it does not allow for ties. For small groups like these, "
            "based_on=\"ranks\" gives the exact p-value instead. In a report, write: \"Marks tended to be lower "
            "without breakfast, but the difference was not clear (Hodges-Lehmann shift -3.0 marks, 95 % CI -7.0 to "
            "0.0). The Mann-Whitney U test gave "
            "U = 3126.5, p = 0.069.\""
        ),
        references=("mann1947", "wilcoxon1945", "hodges1963", "fay2010"),
        terms=("rank", "tied values", "Mann-Whitney U test", "Wilcoxon rank-sum test", "Hodges-Lehmann shift",
               "rank-biserial correlation", "continuity correction"),
        further=(
            "Line up a class from the shortest child to the tallest. You no longer need to know each child's "
            "height, only who stands where. The place in the line is the rank. In a class of 30, the tallest "
            "child keeps rank 30 even if she grows a lot. So ranks do not mind a few extreme values.",
            "Now line up two classes together. If one class tends to be taller, its children crowd at the tall "
            "end of the line. A rank test asks whether the ranks of one group sit higher than luck would put them.",
            "Another way to see it is to pair each child of one class with each child of the other. Count how "
            "often the first child is taller. If it is close to half of the pairs, the classes are alike in height. "
            "If it is far from half, one class tends to be taller.",
        ),
    ),
    Entry(
        keys=('table.compare_averages_of test_method="brunner-munzel"', 'table.compare_averages_of test_method="yuen"',
              'table.compare_averages_of test_method="baumgartner-weiss-schindler"'),
        checklist=("B09", "B11"),
        title="When spreads or tails differ: the Brunner-Munzel, Yuen and Baumgartner-Weiss-Schindler tests",
        question="Which test of two groups still works when the groups differ in spread, or have extreme values?",
        idea=(
            "The Mann-Whitney U test works best when the two groups have the same shape and spread. If one group "
            "spreads much more, its p-value can be off, even when neither group tends higher. The Brunner-Munzel "
            "test asks the same question as Mann-Whitney. How often does a value of one group beat a value of the "
            "other? But it allows the groups to differ in spread and shape. Yuen's test is a t-test of trimmed "
            "averages. It cuts the lowest and highest 20 % of each group, then compares the averages of what is "
            "left. A few extreme values then do little harm. Like Welch's test, it lets each group keep its own "
            "spread. The Baumgartner-Weiss-Schindler test is another rank test. It asks whether the two groups "
            "come from the same shape. It looks more closely at the ends of the groups, where Mann-Whitney looks "
            "less. Its p-value comes from shuffling the group labels. Each test answers a slightly different "
            "question. Choose one before you see the data, from what you want to compare."
        ),
        use_when=(
            "You compare two groups, each row in one group only.",
            "The groups may differ in spread or shape: use Brunner-Munzel for a rank test.",
            "There are a few extreme values, and you want to compare the middle of each group: use Yuen's test.",
            "You want a rank test that also looks at the ends of the groups: use Baumgartner-Weiss-Schindler.",
        ),
        not_when=(
            "The values are close to bell-shaped. Use Welch's t-test, the default of compare_averages_of() (this "
            "chapter).",
            "You want the size of the gap with its interval from ranks. Use based_on=\"ranks\", which gives the "
            "Hodges-Lehmann shift (this chapter).",
            "You want to know whether the whole shapes differ. Use table.compare_shapes_of (this chapter).",
            "There are three groups or more. Use test_method=\"alexander-govern\" or based_on=\"ranks\" "
            "(chapter 5).",
        ),
        code=('underneath:table.compare_averages_of test_method="brunner-munzel"',
              'underneath:table.compare_averages_of test_method="yuen"',
              'underneath:table.compare_averages_of test_method="baumgartner-weiss-schindler"'),
        reading=(
            "The first part is the Brunner-Munzel test on the breakfast data, with the 12 schools left out. The "
            "medians are 45 and 48 marks, as "
            "before. Line 2 gives p = 0.071. If neither group truly tended to lie higher, a gap this big or bigger "
            "would turn up in about 7 studies of 100. Its W is 1.82. Mann-Whitney gave 0.069, so here the two rank "
            "tests agree. The second part is Yuen's test. The 20 % trimmed average marks are 46.5 with no breakfast "
            "and 49.1 with breakfast. The gap is 2.65 marks, with an interval from -6.47 to 1.16. The p-value is "
            "0.170, and t = -1.39 with 71.1 degrees of freedom. The trimmed gap is smaller than the gap in "
            "averages, 3.40, and its p-value is larger. The third part keeps the Maths marks of classes A and B. "
            "The Baumgartner-Weiss-Schindler test gives B = 0.481 and p = 0.844. With 12 children there are fewer "
            "than 9999 ways to share them out, so every way was counted. In a report, write: \"The 20 % trimmed "
            "marks did not differ clearly by breakfast. Yuen's test gave t = -1.39, df = 71.1, p = 0.170.\""
        ),
        references=("brunner2000", "yuen1974", "baumgartner1998"),
        terms=("Brunner-Munzel test", "Yuen's test", "Baumgartner-Weiss-Schindler test"),
        further=(
            "Picture two classes. In one, almost every child scores between 40 and 60. In the other, some score "
            "10 and some 90. Both have a middle near 50. The second class is far more spread out.",
            "Some tests quietly assume the two groups spread the same. When they do not, those tests can raise an "
            "alarm about the middle when the real change is in the spread. The tests in this entry are built to "
            "cope with that.",
            "One way is to compare who tends to beat whom, while allowing for the spread. Another is to cut off the "
            "far ends of each group first, so a few wild values cannot pull the result. A third looks hard at the "
            "far ends on purpose. They answer slightly different questions, so pick the one that matches yours.",
        ),
    ),
    Entry(
        keys=("sdata.compare_averages", "sdata.find_correlation_from"),
        checklist=("B13", "F10"),
        title="Two averages from a paper's numbers: Welch's t-test from summary numbers",
        question="I only have the averages, standard deviations and counts of two groups. Can I still compare them?",
        idea=(
            "Papers and reports often give a table of summary numbers, not the rows. Group 1 averaged 63.2, with "
            "a standard deviation of 8.1, from 20 people. Group 2 averaged 68.9, with a standard deviation of 9.0, "
            "from 22 people. That is all Welch's t-test needs. It uses each group's average, its spread and its "
            "size to find the wobble of the gap. So sdata.compare_averages gives the same t, degrees of freedom "
            "and p-value as the test on the rows would. The "
            "summary numbers must be the standard deviations of the values, not the wobbles of the averages. Some "
            "papers give the wobble instead, so read their table with care. Without the rows, simplydata cannot "
            "check the shape of each group, or give Hedges' g with its interval. test_method=\"student\" gives "
            "Student's t-test instead. With three groups or more, the word gives Welch's analysis of variance "
            "(chapter 5). Some papers give only t and its degrees of freedom. sdata.find_correlation_from turns "
            "that into r, a correlation used as an effect size (chapter 7). From t, r is t divided by the square "
            "root of the sum of t squared and the degrees of freedom. From z, it divides z by the square root of "
            "the sum of z squared and the number of rows, as R effectsize does. Rosenthal's older rule leaves out "
            "z squared, so it gives a slightly larger r. Say which rule you used."
        ),
        use_when=(
            "You have each group's average, standard deviation and count, but not the rows.",
            "You want to check a test reported in a paper.",
            "The groups are independent, and each is close to bell-shaped or large.",
            "A paper gives only t, z, d or an odds ratio, and you want r: use sdata.find_correlation_from.",
        ),
        not_when=(
            "You have the rows. Use table.compare_averages_of (this chapter), which also gives Hedges' g.",
            "The paper gives the wobble of each average, which papers call SE or SEM. To turn it into a standard "
            "deviation, multiply it by the square root of the count. Otherwise the p-value will be far too small; "
            "find_summary_of() can show both for your own rows (chapter 3).",
            "The two groups are the same people measured twice. The summary numbers cannot give the paired test; "
            "use table.compare_before_and_after with the rows (this chapter).",
            "You want to plan how many people a new study needs. Use sdata.find_how_many_needed (chapter 15).",
        ),
        code=("help:sdata.compare_averages", "help:sdata.find_correlation_from"),
        reading=(
            "The code gives the averages 63.2 and 68.9, the standard deviations 8.1 and 9.0, and the counts 20 and "
            "22. Line 1 says group 1 is 5.70 lower. The 95 % interval of the gap runs from -11.0 to -0.367. It "
            "stays below 0. Line 2 gives p = 0.037. If there were truly no difference, a gap this big or bigger "
            "would turn up in about 4 studies of 100. Line 3 names Welch's t-test from summary numbers, with t = "
            "-2.16 and 40.0 degrees of freedom. It also names R BSDA::tsum.test(), which gives the same numbers. "
            "There is no effect size, because the word does not have the rows. Say that the test used summary "
            "numbers, not the rows. A reader then knows that the shape of each group was not checked. In a report, "
            "write: \"From the published summary numbers, group 1 averaged 5.7 lower (95 % CI -11.0 to -0.4). "
            "Welch's t-test gave t = -2.16, df = 40.0, p = 0.037.\" The second code turns t = 2.31 with 28 "
            "degrees of freedom into r = 0.400. Its 95 % interval runs from 0.0455 to 0.634. By Cohen's marks, "
            "0.3 is medium and 0.5 large, so the line calls it medium. The last line names the rule and the same "
            "call in R, effectsize::t_to_r."
        ),
        references=("welch1947", "benshachar2020", "rosenthal1991", "cohen1988"),
        terms=("summary numbers", "effect size conversion"),
        further=(
            "A test of two averages does not need every single value. It needs three numbers from each group: the "
            "average, how far the values spread around it, and how many values there are.",
            "From those, it can work out how much the gap would move by luck from sample to sample. That is all "
            "the test uses. So a table in a paper is often enough to repeat its test.",
            "Take care with one thing. Papers show the spread in two ways. One is how far single values spread. "
            "The other is how much the average itself would move. The second is much smaller. Mixing them up makes "
            "a gap look far more certain than it is. Check which one the paper gives.",
            "Some papers report only a test result, such as t. That number grows with the size of the study, so it "
            "does not say how strong the effect is. A correlation does. A short rule turns one into the other, so "
            "studies of different sizes can be set side by side.",
        ),
    ),
    # ---------------------------------------------------------------- the same rows measured twice
    Entry(
        keys=("table.compare_before_and_after", 'table.compare_before_and_after based_on="trimmed averages"'),
        checklist=("B04", "B15"),
        title="The same rows measured twice: the paired t-test and Yuen's paired test",
        question="Did the values change from one column to the other, row by row?",
        idea=(
            "Each of 18 children took a Maths test and a Science test. You want to know whether they did better in "
            "one subject. The two marks of one child belong together: they form a pair. A child who is good at "
            "Maths is often good at Science too. So the marks of the two subjects are not independent groups. The "
            "paired t-test uses this. It takes each child's change: Science minus Maths. Then it asks whether the "
            "average change is 0. It is the one-sample t-test of chapter 3, on the changes. The large differences "
            "between children drop out, because each child is compared with themselves. So a paired test often "
            "finds a real change that a test of two groups would miss. The effect size is Cohen's d_z. It is the "
            "average change divided by the standard deviation of the changes. simplydata gives it with its "
            "interval. Rows with an empty cell in either column are left out. Another way is "
            "based_on=\"trimmed averages\", Yuen's test for paired values. It sets aside the lowest and highest "
            "20 % of each column. Then it compares the trimmed averages, allowing for the pairing. A few extreme "
            "values then matter less. It asks whether the middles of the two columns differ, and it needs R."
        ),
        use_when=(
            "The same people or things are measured twice, such as before and after a course.",
            "Each row holds both values, side by side in two columns.",
            "The changes are close to bell-shaped, or there are 30 rows or more and the changes are not strongly "
            "lopsided.",
            "The columns have a few extreme values, and you want to compare their middles: use "
            "based_on=\"trimmed averages\".",
        ),
        not_when=(
            "The two columns hold different people. Use table.compare_averages_of (this chapter).",
            "The changes are lopsided. Use test_method=\"sign\" (this chapter).",
            "The changes have a few extreme values, but are roughly even on both sides of their centre. Use "
            "based_on=\"ranks\" (this chapter).",
            "The columns hold yes or no answers. compare_before_and_after() then gives McNemar's test (this "
            "chapter).",
            "Each person is measured three times or more. Use compare_averages_of() with matched_by= (chapter 12).",
            "The data are in one column with a column for the time. Use spread_into_columns() first, as in the "
            "code (this chapter).",
        ),
        code=("help:table.compare_before_and_after",
              'underneath:table.compare_before_and_after based_on="trimmed averages"'),
        reading=(
            "The code keeps the name, subject and marks. Then spread_into_columns puts each subject in its own "
            "column. Line 3 says that on average Science is 6.89 marks higher than Maths "
            "(95 % CI -3.09 to 16.9). The interval holds 0, so the data cannot tell. Cohen's d_z is 0.343. "
            "Line 4 gives p = 0.164. If there were truly no change, a change this big or "
            "bigger would turn up in about 16 studies of 100. The last line gives t = 1.46 with 17 degrees of "
            "freedom: 18 children minus 1. In a report, write: \"In the "
            "same children, Science marks averaged 6.9 more than Maths marks (95 % CI -3.1 to 16.9). A paired "
            "t-test gave t = 1.46, df = 17, p = 0.164.\" The second code takes pain, from 0 to 10, at weeks 0 "
            "and 4 of the 200 made-up patients of \"clinic\". Its many steps let it count as a number. "
            "At week 4 the 20 % trimmed average is 1.10 lower (95 % CI -1.31 to -0.892). Yuen's t is -10.5, "
            "with 119 degrees of freedom. If there were truly no change, a change this big or bigger would turn up "
            "in fewer than 1 study in 10,000. The effect size is 0.425, Wilcox and Tian's explanatory measure: 0 "
            "means no difference. By "
            "the marks of Mair and Wilcox, 0.10 is small, 0.30 medium and 0.50 large."
        ),
        references=("student1908", "lakens2013", "mair2020", "wilcox2011"),
        terms=("paired data", "paired t-test", "Cohen's d_z", "explanatory measure of effect size"),
        further=(
            "Suppose you want to know whether a course helps. One way is to test some people who took it and some "
            "who did not. But people differ a lot to start with. A strong group may score high whatever the course "
            "does.",
            "A better way is to test the same people before and after. Each person is then compared with "
            "themselves. Their own skill drops out, and only the change is left.",
            "Two values that belong to the same person are paired. The test looks at the change in each pair. "
            "Since people differ less in how much they change than in where they start, the test sees a real "
            "change more easily. But it only works if you keep each pair together. Mixing up whose value is whose "
            "breaks it.",
            "Sometimes a few people give wild values, perhaps from a rare reaction. A trimmed average "
            "sets aside the most extreme values at each end before it averages. Then those few people cannot drag "
            "the answer far.",
        ),
    ),
    Entry(
        keys=("table.compare_before_and_after based_on=", 'table.compare_before_and_after test_method="sign"'),
        checklist=("B06", "B08"),
        title="Changes without a bell shape: the Wilcoxon signed-rank test and the sign test",
        question="Did the values change, row by row, when the changes are not close to bell-shaped?",
        idea=(
            "200 patients rated their pain from 0 to 10 at the start, and again 8 weeks later. The scores can take "
            "only 11 values, so many changes are tied, and the changes are far from bell-shaped. Two tests need no "
            "bell shape. The Wilcoxon signed-rank test leaves out the rows with no change. It ranks the other "
            "changes by size, ignoring the sign. Then it adds up the ranks of the changes that went up. Its "
            "starting claim is that the changes spread evenly around 0. Then that sum would be about half of all "
            "the ranks. So the test assumes the changes are spread evenly on both sides of their centre. It is not "
            "a fix for lopsided changes. The sign test assumes less. It counts only how many rows went up and how "
            "many went down. If ups and downs were equally likely, each would be about half. It ignores how big "
            "each change is, so it can miss a real change. The effect size of the signed-rank test is the "
            "matched-pairs rank-biserial correlation. It is the rank total of the rises, minus that of the falls, "
            "as a share of all the ranks."
        ),
        use_when=(
            "The same people are measured twice, and the changes are not close to bell-shaped.",
            "The values are scores on a scale, such as pain from 0 to 10.",
            "For the signed-rank test: the changes spread about evenly on both sides of their centre.",
            "For the sign test: only the direction of each change counts, or the changes are lopsided.",
        ),
        not_when=(
            "The changes are close to bell-shaped, or there are 30 rows or more and the changes are not strongly "
            "lopsided. Use the paired t-test, table.compare_before_and_after (this chapter).",
            "The two columns hold different people. Use based_on=\"ranks\" in table.compare_averages_of (this "
            "chapter).",
            "The columns hold yes or no answers. compare_before_and_after() gives McNemar's test (this chapter).",
            "Each person is measured three times or more. Use table.compare_matched_columns, the Friedman test "
            "(chapter 12).",
        ),
        code=("underneath:table.compare_before_and_after based_on=",
              'underneath:table.compare_before_and_after test_method="sign"'),
        reading=(
            "The 200 changes are not lopsided, so the paired t-test would do too. Ranks are used here because the "
            "scores are whole numbers from 0 to 10. The first part is the Wilcoxon signed-rank test. The median "
            "change is -2.00: the typical patient "
            "lost 2 points of pain. The matched-pairs rank-biserial correlation is -0.977, "
            "with an interval from -0.984 to -0.968. That is close to -1, the largest possible lean down. The "
            "p-value is below 0.0001. If there were truly no change, a change this big or bigger would turn up in "
            "fewer than 1 study in 10,000. V = 179 is the sum of the ranks of the changes that went up. The last "
            "line says 24 rows with no change were left out. With 176 "
            "changes, R gives the same kind of p-value. With fewer than 50 changes and some ties or zero changes, "
            "simplydata takes R 4.6's exact p-value from R itself, and the Test line says so. The second part is the sign test. Pain went up in 5 "
            "patients and down in 171. The other 24 did not change. If ups and downs were equally likely, a split "
            "this uneven or more would turn up in fewer than 1 study in 10,000. In a report, write: \"Pain fell in "
            "171 patients and rose in 5; 24 did not change. The median change was -2 points (sign test, p < "
            "0.0001).\""
        ),
        references=("wilcoxon1945", "dixon1946", "hollander2015"),
        terms=("Wilcoxon signed-rank test", "sign test", "matched-pairs rank-biserial correlation"),
        further=(
            "Think of 10 people who tried a new diet. For each one, you know whether they lost or gained weight. "
            "If the diet did nothing, about half would lose and half would gain, by luck. If 9 of 10 lost weight, "
            "luck is a poor reason. That is the sign test. It only counts ups and downs.",
            "The signed-rank test also uses how big each change is, but only by its rank. A big loss counts more "
            "than a small one. So it can find a change that the sign test misses.",
            "There is a price. The signed-rank test supposes that, with no real change, the ups and downs would "
            "mirror each other in size. If the changes lean to one side by nature, that is not so. Then the sign "
            "test is the safer choice.",
        ),
    ),
    Entry(
        keys=("table.compare_before_and_after yes or no columns",),
        checklist=("D08", "D10"),
        title="Yes or no, asked twice: McNemar's test",
        question="Did the share of yes answers change, when the same people answered twice?",
        idea=(
            "200 patients said whether they were in pain before a treatment, and again after it. Before, 121 said "
            "yes. After, 47 said yes. The same patients answered twice, so the two shares are paired. Most "
            "patients gave the same answer twice. They tell you nothing about a change. Only the patients whose "
            "answer changed count. Some went from yes to no, and some from no to yes. If nothing changed in "
            "truth, these two counts would be about equal. McNemar's test asks whether they are too far apart for "
            "chance. It works out a chi-square from the two counts, with a small correction. The correction "
            "follows R's default. p_value_by=\"exact\" gives the exact binomial test of chapter 3 on them instead. "
            "The exact test is cautious: its p-values tend to be too large. Fagerland and others prefer the mid-p "
            "test or the test without the correction. simplydata does not offer those two yet. When the answers "
            "have three kinds or more, the same word gives Bowker's test."
        ),
        use_when=(
            "The same people give a yes or no answer twice, such as before and after a treatment.",
            "Each row holds both answers, in two columns.",
            "You want to know whether the share of yes changed.",
            "You want the test R gives by default, with the continuity correction.",
        ),
        not_when=(
            "The two answers come from different people. Use table.compare_risks (chapter 6).",
            "The answers have three kinds or more, such as mild, moderate or severe. compare_before_and_after() "
            "then gives Bowker's test (this chapter).",
            "The same people answer three times or more. Use compare_matched_columns(), Cochran's Q test "
            "(chapter 12).",
            "You want to know how well two raters agree, not whether the share changed. Use "
            "table.find_agreement_between (chapter 13).",
        ),
        code=("underneath:table.compare_before_and_after yes or no columns",),
        reading=(
            "Line 1 gives the counts. 121 of 200 patients were in pain before, and 47 of 200 after. 79 patients "
            "went from yes to no, and 5 from no to yes. The others gave the same answer twice. The percent in "
            "pain fell by 37.0 percentage points. A percentage point is one step on the percent scale: going from "
            "50 % to 40 % is a fall of 10 percentage points. The 95 % interval runs from -44.7 to -28.5. Line 2 "
            "gives the p-value. If there were truly no change, a split this uneven or more would turn up in fewer "
            "than 1 study in 10,000. Line 3 names McNemar's test with continuity correction: chi-square "
            "= 63.4 with 1 degree of freedom. It uses only the patients who changed. The interval of the change "
            "comes from R exact2x2. Note that the test does not say why the pain eased. Without a group that had "
            "no treatment, pain may simply have eased with time. In a report, write: \"121 of 200 patients were in "
            "pain before the treatment and 47 after. The difference was -37.0 percentage points (95 % CI -44.7 to "
            "-28.5). McNemar's test gave chi-square = 63.4, df = 1, p < 0.0001.\""
        ),
        references=("mcnemar1947", "fagerland2013", "bowker1948"),
        terms=("McNemar's test", "mid-p test", "Bowker's test", "percentage point"),
        further=(
            "Ask 100 people a yes or no question, and ask them again a month later. Most give the same answer "
            "twice. They show no change, so they cannot tell you about one.",
            "The people who switched are the ones that matter. Some went from yes to no, and some from no to "
            "yes. If nothing real happened, those two groups should be about the same size, give or take some "
            "luck. It is like tossing a coin once for each person who switched.",
            "If many more switched one way than the other, luck is a poor reason. McNemar's test checks just "
            "that. This is why a test of two separate shares is wrong here. It would treat the same people as two "
            "unlinked groups, and miss that each person is paired with themselves.",
        ),
    ),
    # ---------------------------------------------------------------- the whole shapes of two or more groups
    Entry(
        keys=("table.compare_shapes_of two groups", 'table.compare_shapes_of test_method="cramer-von mises"',
              'table.compare_shapes_of test_method="epps-singleton"'),
        checklist=("B10",),
        title="Two whole shapes: the two-sample Kolmogorov-Smirnov, Cramér-von Mises and Epps-Singleton tests",
        question="Do two groups differ anywhere in their values, not only in their middle?",
        idea=(
            "Two groups can have the same average and still differ. One can spread wider, or have two humps. The "
            "tests in this entry compare the whole shapes. Chapter 1 drew the cumulative share of a column: for "
            "each value, the share of values at or below it. Draw it for each group. If the groups come from the "
            "same shape, the two lines stay close. The two-sample Kolmogorov-Smirnov test takes the biggest gap "
            "between them, D. The Cramér-von Mises test adds up the squared gaps along the whole range. So it "
            "notices many small gaps, not just the biggest one. The Epps-Singleton test compares a different "
            "summary of each group. The maths is beyond this book. What matters is that it copes with many tied "
            "values. All three ask whether the shapes differ, not which group is higher. With small groups they "
            "find only large differences. With tied values, simplydata takes the exact Kolmogorov-Smirnov "
            "p-value from R, which allows for the ties."
        ),
        use_when=(
            "You want to know whether two groups differ in any way: middle, spread or shape.",
            "Each row is in one group only, and the rows are independent.",
            "Use Epps-Singleton when many values are tied, such as counts or scores.",
        ),
        not_when=(
            "You want to know which group is higher. Use compare_averages_of() or based_on=\"ranks\" (this "
            "chapter).",
            "You compare one group with a fixed distribution. Use table.compare_shape_to (chapter 3).",
            "There are three groups or more. compare_shapes_of() then gives the k-sample Anderson-Darling test "
            "(this chapter).",
            "Each person has several rows, as in the first part of the code. Keep one row for each person first, "
            "with keep_rows_where() (this chapter).",
        ),
        code=("underneath:table.compare_shapes_of two groups",
              'underneath:table.compare_shapes_of test_method="cramer-von mises"',
              'underneath:table.compare_shapes_of test_method="epps-singleton"'),
        reading=(
            "The first part keeps classes A and B, with all three subjects: 36 marks. The biggest gap is at 71 "
            "marks. 72 % of B's marks are at or below 71, but only 39 % of A's. So D = 0.333. The p-value is "
            "0.247. If the two groups truly had the same shape, a gap this big or bigger would turn up in about 25 "
            "studies of 100. The marks have ties, so the exact p-value came from R. But the note warns that each "
            "name appears 3 times. The 36 marks are not 36 separate children, so this p-value may be off. The "
            "classes hold different children, so of the ways out it names, one row per person is the one that fits. "
            "Its \"lesson 14\" is inside simplydata: sdata.show_lesson(14). The "
            "other two parts keep only the Maths marks of A and B, 6 children each. The Cramér-von Mises test gives "
            "T = 0.0833 and p = 0.758. The Epps-Singleton test gives W2 = 2.13 and p = 0.712. Neither finds a "
            "clear sign of a difference in shape. With only 6 children in each class, they could find only a large "
            "one. In a report, write: \"The Maths marks of classes A and B, 6 children each, showed no clear "
            "difference in shape. The two-sample Cramér-von Mises test gave T = 0.083, p = 0.76.\""
        ),
        references=("smirnov1948", "anderson1962", "epps1986"),
        terms=("two-sample Kolmogorov-Smirnov test", "two-sample Cramér-von Mises test", "Epps-Singleton test"),
        further=(
            "Sort the marks of one class from low to high. Walk along the scale, from the lowest mark to the "
            "highest. At each mark, note what share of the class scored that much or less. The share climbs from "
            "0 to 1. Do the same for a second class.",
            "If the two classes have the same shape of marks, the two climbing lines lie close together. If one "
            "class has more low marks, its line climbs sooner. If one class is more spread out, its line climbs "
            "more slowly.",
            "A test of two shapes measures how far apart the two lines are. One test takes the widest gap. "
            "Another adds up the gaps all along the way. Then each asks how big a gap luck alone tends to make, "
            "with groups of these sizes.",
        ),
    ),
    Entry(
        keys=("table.compare_shapes_of", 'table.compare_shapes_of test_method="runs"'),
        checklist=(),
        title="The shapes of several groups, and how two groups mix: the k-sample Anderson-Darling test and the "
              "Wald-Wolfowitz runs test",
        question="Do three or more groups share the same shape of values, and do two groups mix like random draws?",
        idea=(
            "The previous entry compared the shapes of two groups. With three groups or more, compare_shapes_of gives "
            "the k-sample Anderson-Darling test. K-sample means any number of groups. It compares each group's "
            "cumulative share with that of all the values together. Like the Anderson-Darling test of chapter 3, it "
            "gives the ends extra weight. Its p-value comes from shuffling the group labels 9999 times, with seed "
            "1. The Wald-Wolfowitz runs test asks about two groups in another way. Put all the values in one line, "
            "from low to high, and note each one's group. In chapter 3, a run was a stretch on one side of the "
            "median. Here, a run is an unbroken stretch of values from one group. If the groups come from the same "
            "shape, they mix well, and there are many runs. Too few runs means the groups keep apart. The runs test "
            "is simple, but it often misses differences that the tests of the previous entry find. Tied values are a "
            "problem for it. Within a tie, the order of the groups is not fixed, but the count of runs depends on "
            "it."
        ),
        use_when=(
            "You compare the whole shapes of three groups or more, each row in one group only.",
            "Use the Anderson-Darling test when differences in the ends of the groups matter.",
            "Use the runs test only for two groups of values with few or no ties.",
        ),
        not_when=(
            "There are two groups only. The default is then the Kolmogorov-Smirnov test of compare_shapes_of() "
            "(this chapter).",
            "You want to know which groups differ in their averages. Use table.compare_averages_of (chapter 5).",
            "Many values are tied, such as whole marks or counts. Do not use the runs test; use "
            "test_method=\"epps-singleton\" (this chapter).",
            "You want to know whether one column comes in random order. Use table.check_random_order "
            "(chapter 3).",
        ),
        code=("help:table.compare_shapes_of", 'underneath:table.compare_shapes_of test_method="runs"'),
        reading=(
            "The first part keeps the Maths marks of all three classes, 6 children each. Line 2 gives each class's "
            "median and middle half. Class A has 73.5 (64.0 to 74.0). B has 67.5 (57.2 to 77.8), and C "
            "has 57.0 (49.0 to 61.2). The k-sample Anderson-Darling test gives T = 0.378 and p = 0.291. If the "
            "groups truly had the same shape, differences this big or bigger would turn up in about 29 studies of "
            "100. With 6 children each, that is no clear sign of a difference. The second part is the runs test on "
            "the breakfast data, with the 12 schools left out. It gives z = -4.55 and p below 0.0001. Do not trust "
            "this. The note below it says "
            "many values are tied with a value in the other group: the marks are whole numbers with many ties. "
            "Within each tie, statsmodels keeps the two groups apart, so it counts too few runs. Mann-Whitney gave p = 0.069 on the same marks. Here "
            "the runs test is the wrong tool. In a report, write: \"The Maths marks of the three classes showed no "
            "clear difference in shape. The k-sample Anderson-Darling test gave T = 0.378, p = 0.29 (9999 "
            "shuffles).\""
        ),
        references=("scholz1987", "wald1940"),
        terms=("k-sample", "k-sample Anderson-Darling test", "Wald-Wolfowitz runs test"),
        further=(
            "Take the marks of two classes and write each one on a card, red for one class and blue for the "
            "other. Lay all the cards in a row, from the lowest mark to the highest.",
            "If the classes are alike, the colours mix: red, blue, blue, red and so on. A stretch of one colour is "
            "a run. Well mixed cards make many short runs. If one class scored lower, its cards pile up at one end. "
            "Then there are only a few long runs.",
            "A problem comes when two cards show the same mark. Which one goes first? The answer changes the count "
            "of runs. With many equal marks, the count, and the test, can go badly wrong.",
            "For three or more classes, there is another way. Draw the climbing share line of all the marks "
            "together. Then draw the line of each class on its own. If the classes share one shape, each line "
            "stays close to the line of all the marks. The k-sample test adds up how far each class strays, with "
            "extra weight at the ends. Then it asks how often shuffled class labels stray as far.",
        ),
    ),
]
