"""Chapter 6 of "Statistics with simplydata": counts and tables, risks and rates.

One Entry per method (docs/stats_book/plan.py says what an entry holds). The code of each entry is taken by key from
an example that a test already runs; the text is written for this book (CC BY 4.0, docs/stats_book/LICENSE).
"""

from __future__ import annotations

from stats_book.plan import Entry

ENTRIES = [
    # ---------------------------------------------------------------- tables of counts: is there a link?
    Entry(
        keys=("table.compare_counts_of",),
        checklist=("D01", "E12"),
        title="Two columns of kinds: the chi-square test of independence and Cramér's V",
        question="Is one column of kinds linked to another, such as infection to age group?",
        idea=(
            "A clinic has 200 patients in three age groups. Some caught an infection. Is infection linked to age? A "
            "cross table counts the patients in each pair of groups, such as infected and under 50. In all, 50 of the "
            "200 were infected, or 25 %. Suppose infection had nothing to do with age. Then each age group would have "
            "about 25 % infected. That gives an expected count for each cell of the table. The test's starting claim "
            "is that the two columns are unrelated. In other words, they are independent. The chi-square test of "
            "independence takes each cell's gap between the count and the expected count. It squares the gap, divides "
            "by the expected count, and adds these up. A big sum means the counts lie far from \"no link\". The "
            "degrees of freedom are the rows minus 1, times the columns minus 1. On a table of two rows and two "
            "columns, simplydata adds Yates' continuity correction, as R does. This is a small change to the test: "
            "each gap is made half a count smaller before it is squared. It makes the p-value a little larger. "
            "Cramér's V gives the strength of the link. It runs from 0, no link, to 1, a complete link."
        ),
        use_when=(
            "Both columns hold kinds, such as yes or no, or an age group.",
            "Each row is one person or thing, counted once.",
            "Every expected count is 5 or more. simplydata's note is strict: it is printed when even one is below "
            "5.",
        ),
        not_when=(
            "Some expected counts are below 5. Use test_method=\"fisher\" or p_value_by=\"shuffling\" (this "
            "chapter).",
            "The groups have a natural order and you expect a steady rise. Use test_method=\"trend\" (this "
            "chapter).",
            "The same people are counted twice, such as before and after. Use table.compare_before_and_after "
            "(chapter 4).",
            "You want the size of the gap between two percents. Use table.compare_risks (this chapter).",
            "One column only, against shares you expect. Use table.compare_counts_to (chapter 3).",
        ),
        code=("underneath:table.compare_counts_of",),
        reading=(
            "Line 1 names the table: 2 rows by 3 columns, from 200 rows. Cramér's V is 0.149, with a 95 % interval "
            "from 0 to 0.276. The line calls it unadjusted. Unadjusted means no correction for small samples. Cohen "
            "gave rough marks for tables with two rows: 0.1 is small and 0.3 is medium. So the link, if real, is "
            "small. Line 2 gives p = 0.107. If infection and age group were truly unrelated, differences this big or "
            "bigger would turn up in about 11 studies of 100. So these counts show no clear sign of a link. That does "
            "not show that there is none. Line 3 gives chi-square = 4.47 with 2 degrees of freedom. There is no note, "
            "so every expected count is 5 or more. The smallest is 13.5. The test does not say which cells differ. "
            "Later entries look at the cells, and at the order of the age groups. In a report, write: \"Infection was "
            "not clearly linked to age group. Chi-square test: chi-square = 4.47, df = 2, p = 0.107; Cramér's V = "
            "0.149.\""
        ),
        references=("pearson1900", "fisher1922", "cramer1946", "cohen1988"),
        terms=("independent", "chi-square test of independence", "Yates' continuity correction", "Cramér's V"),
        further=(
            "Picture 200 patients sorted into boxes. One side of each box says the age group. The other says "
            "whether the patient caught an infection. You count the patients in each box.",
            "If age and infection have nothing to do with each other, each age group should have about the same "
            "share of infections. Luck will still move the counts a little. So the boxes rarely match that share "
            "exactly.",
            "The test asks how far the counts stray from that even share, all boxes taken together. A small stray "
            "is what luck gives. A large one is hard to get by luck alone.",
            "A second number, from 0 to 1, says how strong the link is. A tiny link can give a small p-value when "
            "there are many patients. So look at both numbers.",
        ),
    ),
    # ---------------------------------------------------------------- book gaps: F8 and F11
    Entry(
        keys=("table.compare_counts_of for_each_group_in= with a list of columns", "draw_share_tiles"),
        checklist=("D16",),
        title="Three columns of kinds, and a picture of two: log-linear analysis and the mosaic plot",
        question="Which links do three columns of kinds need, such as infection, ward and age group?",
        idea=(
            "The entry before linked two columns of kinds. Often there are three, such as infection, ward and age "
            "group. A cross table of all three has 2 times 2 times 3, or 12 cells. A log-linear analysis asks "
            "which links between the columns the counts need. It starts from the saturated model. That model has "
            "every link, including the three-way one: a link of two columns that changes with the third. So it "
            "fits the counts exactly. Then it takes links out one "
            "at a time. This is backward elimination. At each step it tests every link that is not part of a "
            "bigger link still in the model. The weakest goes, if its p-value is 0.05 or more. Each test is a "
            "likelihood-ratio chi-square, the G-test of chapter 3, of the model with and without the link. The "
            "printout, like textbooks, calls a link between columns an interaction. The steps stop when every "
            "link left is needed. Like any step-by-step choice, the steps can mislead (chapter 9), so report the "
            "joint tests too. A mosaic plot draws a cross table of two "
            "columns as tiles. The width of each column of tiles shows a group's share of the rows. The heights "
            "show the share of each kind inside it."
        ),
        use_when=(
            "You have three columns of kinds or more, with each row counted once.",
            "You want to know which columns are linked, and whether a link changes with a third column.",
            "You want a picture of a cross table in which the size of each group shows too.",
        ),
        not_when=(
            "There are only two columns. Use the chi-square test of table.compare_counts_of (this chapter).",
            "One column is the outcome, and the others explain it. Use table.explain with outcome=\"yes or no\" "
            "(chapter 10).",
            "Many cells hold fewer than 5 rows. The tests can then be off; for two columns use "
            "test_method=\"fisher\" (this chapter).",
            "The same people are counted twice, such as before and after. Use table.compare_before_and_after "
            "(chapter 4).",
        ),
        code=("underneath:table.compare_counts_of for_each_group_in= with a list of columns", "help:draw_share_tiles"),
        reading=(
            "Line 1 names the table: 2 by 2 by 3, from the 200 made-up patients of \"clinic\". The joint tests "
            "come first. Taking out the three-way link gives chi-square = 4.80, df = 2, p = 0.091. Taking out "
            "every link at once gives p = 0.082. Then come the steps. Step 1 takes out the three-way link. Step 2 "
            "takes out ward with age group, the weakest link (p = 0.825). Step 3 takes out infection with ward "
            "(p = 0.102), and step 4 infection with age group (p = 0.093). So no link is kept. The final model "
            "treats the three columns as unrelated. That does not show that they are unrelated: the data cannot "
            "tell. A note says that 1 of the 12 cells holds fewer than 5 rows. The second code draws the mosaic "
            "plot of ward and infection. The two wards hold 100 patients each, so their tiles are equally wide. "
            "The tile of infected patients is taller in ward B. But step 3 gave p = 0.102 for that link, so the "
            "data cannot tell if it is real. In a report, write: \"Backward elimination kept no link between "
            "infection, ward and age group. The final model gave a likelihood-ratio chi-square of 12.6 (df = 7, "
            "p = 0.082).\""
        ),
        references=("bishop2007", "friendly1994"),
        terms=("saturated model", "backward elimination", "mosaic plot"),
        further=(
            "Picture 200 patients sorted three ways at once: by ward, by age group and by infection. That makes "
            "12 small boxes, one for each mix.",
            "Some columns may be linked. Older patients may catch more infections. Or the link between age and "
            "infection may differ from ward to ward. That would be a link of all three columns.",
            "The analysis starts from a model that fits every box exactly, with every link. Then it takes out the "
            "weakest link and checks whether the counts still fit. It goes on until every link left is needed.",
            "A mosaic plot shows two of the columns as tiles. Wide tiles are big groups. Tall tiles are common "
            "kinds inside a group.",
        ),
    ),
    Entry(
        keys=("sdata.compare_counts",),
        checklist=(),
        title="A table of counts from a paper: the chi-square test from counts",
        question="I only have the counts of a table, not the rows. Can I still test for a link?",
        idea=(
            "A paper often prints a cross table, but not the rows behind it. Say 60 patients had a new treatment and "
            "60 the usual one. In the first group, 20 had a bad outcome and 40 did not. In the second, 30 did and 30 "
            "did not. The chi-square test needs only these four counts. So sdata.compare_counts takes the table as "
            "lists, one list for each row: [[20, 40], [30, 30]]. It gives the same answer as "
            "table.compare_counts_of would give on the rows. The first list is the first row of the table. Rows "
            "and columns are named \"row\" and \"column\" in the answer, since the counts have no names. Give the "
            "table the right way round. Each row should be one group, and each column one kind of outcome. The test "
            "itself gives the same p-value either way. But Barnard's and Boschloo's tests, later in this chapter, "
            "treat the rows as the groups. test_method= chooses Fisher's test, the G-test, Barnard's test or "
            "Boschloo's test, as in compare_counts_of()."
        ),
        use_when=(
            "You have the counts of a cross table, but not the rows.",
            "You want to check a test reported in a paper.",
            "Each person or thing is counted in one cell only.",
        ),
        not_when=(
            "You have the rows. Use table.compare_counts_of (this chapter).",
            "The table gives percents, not counts. Turn them back into counts first; percents alone give a wrong "
            "p-value. Then use sdata.compare_counts (this chapter).",
            "You want the risk difference and risk ratio from two groups' counts. Use sdata.compare_risks (this "
            "chapter).",
            "The counts are of the same people twice. Use table.compare_before_and_after with the rows (chapter 4).",
        ),
        code=("help:sdata.compare_counts",),
        reading=(
            "Line 1 says the table has 2 rows and 2 columns, with 120 counted. Cramér's V is 0.169, with a 95 % "
            "interval from 0 to 0.348. Line 2 gives p = 0.096. If the rows and the columns were truly unrelated, "
            "differences this big or bigger would turn up in about 10 studies of 100. So the table gives no clear "
            "sign of a link. Line 3 gives chi-square = 2.78 with 1 degree of freedom. The table has 2 rows and 2 "
            "columns, so Yates' continuity correction was used, as R chisq.test() does. Without it, the chi-square "
            "would be a little larger and the p-value a little smaller. Say which you used. Campbell (2007) found "
            "Yates' correction too cautious. He prefers the \"N-1\" chi-square test, which leaves out Yates' "
            "correction and shrinks the chi-square a tiny bit. The same four counts "
            "come back later in this chapter, in sdata.compare_risks. There the p-value is the same, 0.096, because "
            "both use the same test. In a report, write: \"From the published counts, the outcome was not clearly "
            "linked to the treatment. Chi-square test with Yates' correction: chi-square = 2.78, df = 1, "
            "p = 0.096.\""
        ),
        references=("pearson1900", "yates1934", "campbell2007"),
        terms=(),
        further=(
            "Many papers show a small table of counts. Each row is a group, and each column an outcome. That table "
            "holds all the test needs.",
            "The test does not look at single people. It only asks how the counts fall into the cells. So four "
            "counts, set out as two rows of two, are enough to repeat it.",
            "Check one thing first. The table must hold counts of people, not percents. Ten percent of 20 people "
            "and ten percent of 2000 people tell very different stories. The test needs to know how many people "
            "there were.",
        ),
    ),
    # ---------------------------------------------------------------- small counts
    Entry(
        keys=('table.compare_counts_of test_method="fisher"',),
        checklist=("D02", "D03"),
        title="Small counts: Fisher's exact test",
        question="My table has small counts. Which test gives a p-value I can trust?",
        idea=(
            "Take the 18 children of the table \"marks\", six in each of three classes. In Maths, 11 scored 60 or "
            "more. Is the share linked to the class? Every expected count is below 5. Then the chi-square "
            "distribution fits the sum badly, and its p-value may be off. Fisher's exact test needs no such "
            "shortcut. It keeps the totals of each row and each column as they are. Then it asks: if there is no "
            "link, what is the chance of a table as uneven as the real one, or more? With these totals, the chance "
            "of each way to fill the cells can be worked out exactly. The p-value adds up the chances of the uneven "
            "ones. On a table of two rows and two columns, simplydata counts every way. On a bigger table it draws "
            "100,000 random tables with the same totals, with seed 1. p_value_by=\"exact\" counts every table "
            "instead, in R. Fisher's test is cautious: on small tables its p-values tend to be a little too large. "
            "So it has less power. Power is the chance that a test finds a real difference. A test with more power "
            "misses fewer real differences."
        ),
        use_when=(
            "Some expected counts are below 5, so the chi-square p-value may be off.",
            "Both columns hold kinds, and each row is counted once.",
            "You want the test that most readers know for small tables.",
        ),
        not_when=(
            "The table has two rows and two columns, and you want more power. Use test_method=\"boschloo\" (this "
            "chapter).",
            "The counts are large. The chi-square test, compare_counts_of() with no test_method=, gives nearly "
            "the same p-value (this chapter).",
            "The same people are counted twice. Use table.compare_before_and_after (chapter 4).",
            "The groups have a natural order. Use test_method=\"trend\" (this chapter).",
        ),
        code=('underneath:table.compare_counts_of test_method="fisher"',),
        reading=(
            "The code keeps the Maths marks and splits them at 60. The first test uses all three classes, a table "
            "of 2 rows by 3 columns. In class A, 5 of 6 scored 60 or more; in B, 4; in C, 2. Cramér's V is 0.426, "
            "with a 95 % interval from 0 to 0.841. Its p is 0.349, from 100,000 random tables. If the share truly "
            "did not depend on the class, a difference this big or bigger would turn up in about 35 studies of "
            "100. The second test keeps classes A and C only. V is 0.507, from 0 to 1.00, and p = 0.242: about 24 studies of 100. "
            "So neither table gives a clear sign of a link. The strength of the link looks large, yet the p-values "
            "are large too. With 6 children a class, only a very large difference would stand out. Note the wide "
            "interval of V. In a report, write: \"In Maths, 5 of 6 children in class A and 2 of 6 in class C "
            "scored 60 or more. Fisher's exact test: p = 0.242.\""
        ),
        references=("fisher1935", "agresti1992", "lydersen2009"),
        terms=("Fisher's exact test", "power"),
        further=(
            "Picture 12 cards. Seven say pass and five say fail. You deal them into two piles of six. If the piles "
            "are picked at random, how often does one pile get five passes or more?",
            "With so few cards, you can list every way the deal could go. You count the ways that are as uneven "
            "as the one you saw, or more. Their share is the p-value. No bell shape and no smooth curve are "
            "needed.",
            "There is a catch. With few cards, the p-value can only jump in big steps. So it often lands a bit "
            "above where a fair p-value would be. The test then misses some real differences. Other tests in this "
            "chapter try to fix that.",
        ),
    ),
    Entry(
        keys=('table.compare_counts_of test_method="barnard"', 'table.compare_counts_of test_method="boschloo"'),
        checklist=("D11",),
        title="Two groups, small counts, more power: Barnard's test and Boschloo's test",
        question="I compare a yes or no answer in two small groups. Is there an exact test that misses fewer real "
                 "differences than Fisher's?",
        idea=(
            "Fisher's test keeps every total of the table fixed, even the total of yes answers. In many studies that "
            "total was not fixed beforehand. Only the size of each group was. Barnard's test and Boschloo's test keep "
            "only the group sizes fixed. They ask how often each table would turn up for any true share of yes. Then "
            "they keep the largest p-value over all those shares, to be safe. These are unconditional exact tests. "
            "They are still exact: the chance of a false alarm stays at 5 % or below. But they are less cautious than "
            "Fisher's, so they find real differences more often. Barnard's test measures how uneven a table is with a "
            "z-score. Boschloo's test uses Fisher's p-value as that measure. So it is never weaker than Fisher's test. "
            "Both work only on tables of two rows and two columns. The groups named in for_each_group_in= are the two "
            "groups whose sizes stay fixed. The tests run in R, with the package Exact. SciPy's Barnard's test can "
            "agree with R, but its answer can change with the order of the rows. SciPy's Boschloo's test doubles the "
            "smaller one-sided p-value, so it can differ."
        ),
        use_when=(
            "You compare a yes or no answer between two groups.",
            "The groups are small, so some expected counts are below 5.",
            "The size of each group was fixed by the design, but the number of yes answers was not.",
        ),
        not_when=(
            "The table is bigger than two rows by two columns. Use test_method=\"fisher\" (this chapter).",
            "The counts are large. Use compare_counts_of() with no test_method= (this chapter).",
            "Readers expect Fisher's test, and you chose it beforehand. Use test_method=\"fisher\" (this chapter).",
            "You need the size of the difference with an interval. Use table.compare_risks (this chapter).",
        ),
        code=('underneath:table.compare_counts_of test_method="barnard"',
              'underneath:table.compare_counts_of test_method="boschloo"'),
        reading=(
            "Both parts use classes A and C, as in the previous entry: 5 of 6 against 2 of 6 scored 60 or more. Barnard's "
            "test gives p = 0.146, and so does Boschloo's test. Fisher's test gave 0.242. So the two unconditional "
            "tests give smaller p-values on the same table, as expected. If the share truly did not depend on the "
            "class, a difference this big or bigger would turn up in about 15 studies of 100. So there is no clear "
            "sign of a difference. Choose one test before you see the data, and report that one. Do not run all three "
            "and keep the smallest p-value. That raises the chance of a false alarm. In a report, write: \"In Maths, 5 "
            "of 6 children in class A and 2 of 6 in class C scored 60 or more. Boschloo's exact test: p = 0.146.\""
        ),
        references=("barnard1945", "boschloo1970", "lydersen2009"),
        terms=("unconditional exact test", "Barnard's test", "Boschloo's test"),
        further=(
            "Fisher's test treats the number of passes as known beforehand. Picture a teacher who decides in advance "
            "that exactly seven children will pass. Then she only chooses which seven. That is rarely how studies "
            "work.",
            "Usually only the size of each group is set. The number of passes could have come out higher or lower. "
            "The tests in this entry allow for that. They think about every possible pass rate, and guard against "
            "the worst one.",
            "Because they hold fewer things fixed, their p-values can take more steps. So they land closer to a "
            "fair value. They miss fewer real differences, and they still keep false alarms at 5 % or less.",
        ),
    ),
    Entry(
        keys=('table.compare_counts_of test_method="g"', 'table.compare_counts_of p_value_by="shuffling"'),
        checklist=("D06",),
        title="Other ways to the same question: the G-test and the p-value from random tables",
        question="Are there other ways to test a table of counts, without the chi-square formula?",
        idea=(
            "The chi-square test is one way to measure how far the counts lie from the expected counts. The G-test "
            "of chapter 3 is another. It works on a cross table in the same way. Its measure comes from logs of the "
            "counts. With large counts, G and the chi-square are close. With small counts they can differ, and "
            "neither p-value is then safe. Both take their p-value from the chi-square distribution. "
            "p_value_by=\"shuffling\" finds the p-value another way. Picture each patient as a card. "
            "simplydata deals the age groups out again at random, so the totals stay the same. It does this 9999 "
            "times and works out the chi-square of each random table. The p-value is the share of random tables "
            "with a chi-square at least as large as the real one. This is a shuffling test, as in chapter 4. It "
            "needs no large counts. The seed fixes the random tables, so the same code gives the same p-value. Pick "
            "one method before you see the data."
        ),
        use_when=(
            "Your field reports the G-test, or you compare it with a model fitted by maximum likelihood (chapter 2).",
            "Some expected counts are small and the table is bigger than two rows by two columns: use "
            "p_value_by=\"shuffling\".",
            "You want a p-value that anyone can repeat with the same seed.",
        ),
        not_when=(
            "No reason to change: use the chi-square test, compare_counts_of() with no option (this chapter).",
            "The table has two rows and two columns and small counts. Use test_method=\"fisher\" or "
            "test_method=\"boschloo\" (this chapter).",
            "One column against expected shares. Use test_method=\"g\" in table.compare_counts_to (chapter 3).",
            "You want the cells that stand out. Use show=\"cells\" (this chapter).",
        ),
        code=('underneath:table.compare_counts_of test_method="g"',
              'underneath:table.compare_counts_of p_value_by="shuffling"'),
        reading=(
            "Both parts use the clinic's table of infection by age group. The first part is the G-test. G = 4.76 "
            "with 2 degrees of freedom, and p = 0.093. The chi-square test gave 4.47 and 0.107. The counts are "
            "large, so the two are close. The second part keeps the chi-square of 4.47. Its p-value comes from 9999 "
            "random tables, with seed 1: p = 0.111. If infection and age group were truly unrelated, differences "
            "this big or bigger would turn up in about 11 studies of 100. All three p-values tell the same story: "
            "no clear sign of a link. Cramér's V stays 0.149 in both parts, since only the p-value changes. Report "
            "the method you chose beforehand. Do not run all three and keep the smallest p-value. In a report, "
            "write: \"Infection was not clearly linked to age group. Chi-square = 4.47, df = 2; p = 0.111 from "
            "9999 random tables, seed 1.\""
        ),
        references=("woolf1957", "hope1968", "patefield1981"),
        terms=("random tables",),
        further=(
            "Picture the 200 patients as cards. Each card shows whether that patient was infected. Now deal the "
            "cards into the three age groups at random, keeping the same number of cards in each group.",
            "Any link with age is gone after the deal, because chance alone decided it. Work out the test's "
            "measure for this dealt table. Deal again, thousands of times. You now have a pile of measures that "
            "luck alone made.",
            "Then look at the real table. Count how many dealt tables are at least as uneven. Their share is the "
            "p-value. This needs no formula for the shape of the measure, and no large counts.",
        ),
    ),
    # ---------------------------------------------------------------- where the difference lies
    Entry(
        keys=('table.compare_counts_of show="cells"',),
        checklist=("D12",),
        title="Which cells stand out: standardised residuals",
        question="Which cells of my table hold more, or fewer, than no link would give?",
        idea=(
            "The chi-square test answers one question for the whole table. It does not say where the counts stray. "
            "show=\"cells\" looks at each cell. For each cell, it takes the count minus the expected count. Then it "
            "divides by how much that gap tends to wobble when there is no link. This is the standardised "
            "residual. With no link, it behaves roughly like a value from the bell shape with an average of 0 and a "
            "standard deviation of 1 (chapter 2). So a "
            "cell beyond 2 or -2 stands out. A plus sign means more than expected, and a minus fewer. In a table "
            "with two rows, the two cells of a column always mirror each other. So look at one row. Take care with "
            "big tables. Each cell is one more chance of a false alarm. With 20 cells, one may pass 2 by luck "
            "alone. Use the residuals to describe a link the test found, not as new tests."
        ),
        use_when=(
            "You want to see which cells drive a link in a cross table.",
            "The overall test is the main result, and the residuals describe it.",
            "The expected counts are not too small, say 5 or more.",
        ),
        not_when=(
            "You want to test which groups differ in a percent. Use based_on=\"percents\" in "
            "table.compare_each_pair_of, which adjusts for the number of pairs (this chapter).",
            "You only want the overall test. Use compare_counts_of() without show= (this chapter).",
            "The groups have a natural order. Use test_method=\"trend\" (this chapter).",
        ),
        code=('underneath:table.compare_counts_of show="cells"',),
        reading=(
            "The first lines repeat the chi-square test: p = 0.107. Then one line names the cells beyond 2 or -2. "
            "Among the patients under 50, 46 were not infected, against 40.5 expected. Only 8 were infected, "
            "against 13.5 expected. The residuals are 2.02 and -2.02. The table at the end gives every cell. In the "
            "group 70 or over, 20 were infected against 16.0 expected: a residual of 1.40. The group 50 to 69 is "
            "close to what no link gives: 0.498. So the youngest group had fewer infections than its share. But "
            "the overall test gave no clear sign of a link. A residual just past 2, among six cells, is weak "
            "evidence on its own. Treat it as a hint for a new study, not a finding. In a report, write: "
            "\"Infection was not clearly linked to age group (p = 0.107). As a hint only, patients under 50 had "
            "fewer infections than no link would give (8 against 13.5; standardised residual -2.02).\""
        ),
        references=("haberman1973",),
        terms=("standardised residual",),
        further=(
            "A cross table can be large. A test of the whole table gives one answer, but you may want to know "
            "where the gap is.",
            "Look at one box. It holds a count, and you know what it would hold if there were no link. The gap "
            "between the two is the first clue. But a gap of 5 means more in a small box than in a big one.",
            "So the gap is scaled by how much it tends to move by luck. After that, gaps from all the boxes can be "
            "compared. A scaled gap past 2, either way, is unusual for luck alone.",
            "But many boxes mean many chances. With enough boxes, one will pass 2 by luck. So use these gaps to "
            "describe, not to prove.",
        ),
    ),
    Entry(
        keys=('table.compare_counts_of test_method="trend"',),
        checklist=("C20",),
        title="A steady rise across ordered groups: the Cochran-Armitage test for trend",
        question="Does a percent rise or fall steadily across groups that have a natural order?",
        idea=(
            "The age groups of the clinic have a natural order: under 50, 50 to 69, 70 or over. A study may plan to "
            "ask one focused question: does the share infected rise with age? The chi-square test ignores the "
            "order. It would give the same p-value if the groups were shuffled. The Cochran-Armitage test uses the "
            "order. It gives the groups scores 1, 2 and 3. Then it asks whether the percent rises, or falls, along "
            "a straight line with these scores. It spends all its power on that one question. So it finds a steady "
            "rise more easily than the chi-square test. But it can miss a pattern that goes up and then down. "
            "Write the groups in order with in_order=. The column must hold yes or no. The test must be chosen "
            "before seeing the data, as the plan's question. Choosing it after seeing which test gives the "
            "smaller p-value raises the chance of a false alarm. The test runs in R, as prop.trend.test()."
        ),
        use_when=(
            "The groups have a natural order, such as age bands or doses.",
            "The column holds yes or no, such as infected or not.",
            "Before seeing the data, you planned to ask whether the percent rises or falls steadily.",
        ),
        not_when=(
            "The groups have no order, such as wards. Use compare_counts_of() with no test_method= (this "
            "chapter).",
            "The pattern may go up and then down. Use the chi-square test, compare_counts_of() (this chapter).",
            "The values are numbers, not yes or no. Use test_method=\"jonckheere\" in table.compare_averages_of "
            "(chapter 5).",
            "You want the size of the rise per group, allowing for other columns. Use outcome=\"yes or no\" in "
            "table.explain (chapter 10).",
        ),
        code=('underneath:table.compare_counts_of test_method="trend"',),
        reading=(
            "Line 1 gives the percent infected in each group, in order. It is 14.8 % under 50, 26.8 % from 50 to "
            "69 and 31.2 % at 70 or over. The percent rises with age. Line 2 gives p = 0.043. If the percent truly had no "
            "trend with age, a trend this strong or stronger would turn up in about 4 studies of 100. "
            "Line 3 gives chi-square = 4.10 with 1 degree of freedom, and the scores 1 to 3. The chi-square test "
            "of the first entry gave p = 0.107 on the same table. That test asks a wider question, so it has less "
            "power for a steady rise. Report the trend test only if the study planned it. If the plan named the "
            "chi-square test, report that one. In a report, write: \"As planned, we tested for a trend with age. "
            "The percent infected rose from 14.8 % under 50 to 31.2 % at 70 or over. Cochran-Armitage test: "
            "chi-square = 4.10, df = 1, p = 0.043.\""
        ),
        references=("armitage1955", "cochran1954"),
        terms=("Cochran-Armitage test",),
        further=(
            "Some groups come in an order. Age bands run from young to old. Doses run from low to high. If you "
            "expect a steady change along that order, you can ask about it directly.",
            "A general test asks whether the groups differ in any way at all. It spreads its effort over every "
            "possible pattern. A trend test asks one thing only: does the share go up, or down, step by step?",
            "Asking one sharp question makes a real trend easier to see. The price is that other patterns, such "
            "as a rise and then a fall, are hard to see.",
            "The question must be fixed before the data are seen. Picking the test that gives the smallest p-value "
            "afterwards makes false alarms more likely.",
        ),
    ),
    Entry(
        keys=('table.compare_each_pair_of based_on="percents"',
              'table.compare_each_pair_of based_on="percents" against='),
        checklist=("D13",),
        title="Which pairs of percents differ: pair tests with Holm's adjustment",
        question="After a test of a whole table, which pairs of groups differ in their percent?",
        idea=(
            "Three age groups make three pairs. compare_each_pair_of() with based_on=\"percents\" compares the percent "
            "of one value, such as infected, in each pair. Each pair gets the chi-square test with Yates' correction, "
            "as compare_counts_of() gives it on two rows and two columns. Three tests give three chances of a false "
            "alarm. So the p-values are adjusted with Holm's method of chapter 5. Then the chance of any false alarm "
            "among the pairs stays at 5 % or less. Each difference also gets Newcombe's interval. It is built from "
            "Wilson's intervals of the two percents (chapter 3). It works well with small groups. compare_risks(), "
            "later in this chapter, gives the same interval. These intervals are not adjusted. So an interval can miss "
            "0 while its adjusted p-value is above 0.05. Trust the adjusted p-values for the question \"which pairs "
            "differ\". against= compares each group with one control group only. That makes fewer comparisons, so the "
            "adjustment is milder. With against=, simplydata uses statsmodels' own method: the chi-square test without "
            "Yates' correction. So the two forms do not give the same p-value for the same pair."
        ),
        use_when=(
            "A column of yes or no answers, and three groups or more.",
            "You want to know which pairs of groups differ in their percent.",
            "With against=: one group is a control, and you compare only the others with it.",
        ),
        not_when=(
            "Only two groups. Use table.compare_risks (this chapter).",
            "The groups have a natural order. Use test_method=\"trend\" in table.compare_counts_of (this "
            "chapter).",
            "The counts in some pairs are small. Use test_method=\"fisher\" in compare_each_pair_of() (this "
            "chapter).",
            "The values are numbers, not yes or no. Use table.compare_each_pair_of without based_on= (chapter 5).",
        ),
        code=('underneath:table.compare_each_pair_of based_on="percents"',
              'underneath:table.compare_each_pair_of based_on="percents" against='),
        reading=(
            "The first part gives the percent infected: 26.8 % from 50 to 69, 31.2 % at 70 or over and 14.8 % under "
            "50. Then one line for each pair. 70 or over against under 50 differs most: 16.4 percentage points higher, "
            "with an interval from 0.967 to 30.5. Its adjusted p is 0.183. If all three groups truly had the same "
            "percent, at least one of the 3 pairs would give so strong a sign in at most about 18 studies of 100. "
            "The interval misses 0, but it is not adjusted. Even before adjustment its p-value is 0.061. The "
            "test uses Yates' correction and the interval does not, so near 0.05 they can disagree. So no pair gives a "
            "clear sign. The other pairs give adjusted p = 0.299 and 0.688. The second part uses the table \"school\". "
            "Classes blue and green are each compared with red, with the 12 schools left out. Red passed 46.7 %, "
            "blue 40.0 % and green 43.3 %. Both "
            "adjusted p-values are 0.922: no clear sign of a difference. In a report, write: \"Pairwise chi-square "
            "tests with Holm's adjustment found no clear difference between age groups. The largest gap was 16.4 "
            "percentage points, 70 or over against under 50; adjusted p = 0.183.\""
        ),
        references=("holm1979", "newcombe1998", "yates1934"),
        terms=("Newcombe's interval",),
        further=(
            "With three groups there are three pairs to compare. Each comparison is a fresh chance of a false "
            "alarm. Three chances add up.",
            "So each p-value is made a little larger, to pay for the number of comparisons. Then the chance of even "
            "one false alarm, over all the pairs, stays small.",
            "The intervals in the answer are not paid for in this way. Each one is honest about its own pair, but "
            "not about all the pairs together. That is why an interval can miss zero while the adjusted p-value "
            "stays large.",
            "If one group is a control, compare the others with it only. Fewer comparisons need a smaller fix.",
        ),
    ),
    # ---------------------------------------------------------------- risks
    Entry(
        keys=("table.compare_risks",),
        checklist=("D07", "S01", "S02", "S03", "S08"),
        title="How much more often: the risk difference, the risk ratio and the odds ratio",
        question="How much more, or less, often does something happen in one group than in another?",
        idea=(
            "In a trial, 60 patients had a new medicine and 60 had the usual care. Of the first group, 25 died; of the "
            "second, 34. The risk is the share who had the event: 41.7 % against 56.7 %. A test only says how "
            "surprising the gap would be if there were no real difference. compare_risks() also says how big it is, in "
            "three ways. The risk difference is one risk minus the other, in percentage points. The risk ratio is one "
            "risk divided by the other. The odds are the chance of the event divided by the chance of no event. The "
            "odds ratio divides one group's odds by the other's. When the event is rare, the odds ratio is close to "
            "the risk ratio. When it is common, as here, the odds ratio lies further from 1. The number needed to "
            "treat asks: how many patients would need the new medicine for one death fewer? It is 1 divided by the "
            "size of the risk difference, rounded up. against= names the group to compare with, such as the usual "
            "care. Each risk also comes with its exact interval in the answer table. For a share of people with a "
            "condition at one time, the same is called a prevalence."
        ),
        use_when=(
            "Two groups, and a column of yes or no, such as died or not.",
            "Each person is in one group, and counted once.",
            "You want the size of the difference, with intervals, not only a p-value.",
        ),
        not_when=(
            "A third column muddles the comparison, such as age. Use allowing_for= (this chapter).",
            "Some people were followed longer than others. Use table.compare_rates (this chapter).",
            "Three groups or more, and you want each pair. Use based_on=\"percents\" in "
            "table.compare_each_pair_of (this chapter).",
            "You want to allow for several columns at once. Use outcome=\"yes or no\" in table.explain "
            "(chapter 10).",
            "The same people are measured twice. Use table.compare_before_and_after (chapter 4).",
        ),
        code=("help:table.compare_risks",),
        reading=(
            "Line 1 gives the risks: 25 of 60 died with the new medicine, 41.7 %, and 34 of 60 with usual care, 56.7 "
            "%. Line 2 gives the risk difference: -15.0 percentage points. The minus means fewer deaths with the new "
            "medicine. The interval runs from -31.5 to 2.80, so it includes 0. Line 3 gives the risk ratio, 0.735 "
            "(0.507 to 1.07), and the odds ratio, 0.546 (0.265 to 1.13). The odds ratio lies further from 1, as the "
            "line warns. Line 4 gives the number needed to treat: 7. On average, giving the new medicine to about 7 "
            "patients instead of usual care would mean one death fewer. But the interval shows the data also fit no "
            "benefit, or harm. Its interval runs from 3.17 for one death fewer through infinity to 35.8 for one death "
            "more. That odd shape comes from a difference whose interval holds 0. Line 5 gives p = 0.144. If the risks "
            "were truly the same, a difference this big or bigger would turn up in about 14 studies of 100. In a "
            "report, write: \"25 of 60 patients died with the new medicine and 34 of 60 with usual care. Risk "
            "difference -15.0 percentage points, 95 % CI -31.5 to 2.8. Risk ratio 0.74, 95 % CI 0.51 to 1.07; p = "
            "0.144.\""
        ),
        references=("newcombe1998", "katz1978", "altman1998", "zhang1998"),
        terms=("risk", "risk difference", "risk ratio", "odds", "odds ratio", "number needed to treat",
               "prevalence"),
        further=(
            "A risk is a share of people who have an event, such as 25 of 60 who died. Two groups give two risks. "
            "There are two simple ways to compare them.",
            "You can subtract: 56.7 % minus 41.7 % is 15 points. Out of 100 such patients, about 15 fewer died. "
            "Or you can divide: 41.7 by 56.7 is about 0.74. The risk is about three quarters as large.",
            "Both are right, but they feel very different. A fall from 2 % to 1 % halves the risk. Yet it spares "
            "only one patient in 100. So give both numbers.",
            "Odds are another way to state a chance: died against lived, such as 25 to 35. They are handy in "
            "some studies and models. But odds are not risks, and readers often mix them up.",
        ),
    ),
    Entry(
        keys=("sdata.compare_risks",),
        checklist=(),
        title="Risks from a paper's counts: the risk difference and ratios from counts",
        question="I only have the number of events and the size of each group. Can I compare the risks?",
        idea=(
            "Papers often give only counts: on a new treatment 20 of 60 had the event, and on the usual one 30 of "
            "60. That is all compare_risks() needs. sdata.compare_risks takes events=, the number with the "
            "event in each group, and out_of=, the size of each group. names= names the groups, and against= says "
            "which group the others are compared with. The answer is the same as table.compare_risks would give on "
            "the rows. It holds the risks, the risk difference, the risk and odds ratios, the number needed to treat "
            "and the p-value. Without against=, the first group given is the reference: the other is compared with "
            "it. Take care with R. epiR puts the first group given on top of the ratio instead, and prop.test() "
            "takes the first group minus the second. The note says which way "
            "round each ratio is. The example keeps only the line of the risk difference, with "
            "keep_rows_where(). Any line of the answer can be kept that way."
        ),
        use_when=(
            "You have the number of events and the size of each group, but not the rows.",
            "You want to check the risks or ratios reported in a paper.",
            "Each person is in one group only.",
        ),
        not_when=(
            "You have the rows. Use table.compare_risks (this chapter).",
            "The paper gives rates per person-year, not counts of people. Use sdata.compare_rates (this "
            "chapter).",
            "The paper gives a whole cross table with more than two outcomes. Use sdata.compare_counts (this "
            "chapter).",
            "You want to combine the counts of several studies. Use table.combine_studies (chapter 16).",
        ),
        code=("underneath:sdata.compare_risks",),
        reading=(
            "The printed lines give the whole answer. 20 of 60 had the event with the new treatment, 33.3 %, and "
            "30 of 60 with the usual one, 50.0 %. The risk difference is -16.7 percentage points: about 17 fewer "
            "out of 100 with the new treatment. Its interval runs from -32.9 to 0.924, so it includes 0. The risk "
            "ratio is 0.667 (0.430 to 1.03), and the odds ratio 0.500 (0.239 to 1.05). The number needed to treat "
            "is 6. The p-value is 0.096. If the risks were truly the same, a difference this big or bigger would "
            "turn up in about 10 studies of 100. These are the counts of the table of sdata.compare_counts, and "
            "the p-value is the same. The last lines keep only the row of the risk difference, with its interval "
            "and method. That one-row table is given back for later use, so it is not printed here. In a report, "
            "write: \"20 of 60 had the event "
            "with the new treatment and 30 of 60 with the usual one. Risk difference -16.7 percentage points, "
            "95 % CI -32.9 to 0.9.\""
        ),
        references=("newcombe1998", "katz1978"),
        terms=(),
        further=(
            "To compare two risks, you need only two numbers from each group. One is how many had the event. The "
            "other is how many people there were.",
            "From those, every measure can be worked out: each risk, their difference, their ratio and the odds "
            "ratio. A paper that gives the counts lets you check its numbers.",
            "Watch which group is on top of a ratio. A ratio of 0.67 one way round is 1.5 the other way. Both say "
            "the same thing, but a reader must know which group is which.",
        ),
    ),
    Entry(
        keys=("table.compare_risks allowing_for=",),
        checklist=("S04",),
        title="Allowing for a third column: the Mantel-Haenszel method",
        question="Two groups differ in risk. Could a third column, such as age, explain part of it?",
        idea=(
            "Ward B had more infections than ward A: 30 % against 20 %. But say ward B also had more old patients, "
            "and old patients catch more infections. Then age could make the wards look more different than they "
            "are. A third column like this is a confounder. allowing_for=\"age_group\" splits the patients into "
            "the age groups. Within one age group, age can muddle the comparison much less. The Mantel-Haenszel method "
            "compares the wards inside each age group, then pools these comparisons into one odds ratio and one "
            "risk ratio. Larger age groups count for more. The Mantel-Haenszel test asks whether the pooled odds "
            "ratio differs from 1. Pooling makes sense only if the wards differ in about the same way in every age "
            "group. The Breslow-Day test looks for a sign that the odds ratio changes from group to group. Like "
            "every test, it can miss a real change when the groups are small. The method can only allow for "
            "columns you measured."
        ),
        use_when=(
            "You compare a yes or no outcome between two groups.",
            "A third column of kinds, such as age group, may muddle the comparison.",
            "Each group of the third column holds people of both of your groups.",
        ),
        not_when=(
            "Several columns may muddle the comparison, or one of them holds numbers. Use outcome=\"yes or no\" "
            "in table.explain (chapter 10).",
            "Three groups or more. allowing_for= works with two; use table.explain (chapter 10).",
            "The odds ratio clearly changes from group to group. Give each group's risks, with "
            "keep_rows_where() and table.compare_risks (this chapter).",
            "You want to combine separate studies, not groups of one study. Use table.combine_studies "
            "(chapter 16).",
        ),
        code=("underneath:table.compare_risks allowing_for=",),
        reading=(
            "The first lines are the crude comparison, without age. 30 of 100 patients in ward B were infected, "
            "and 20 of 100 in ward A. The risk ratio is 1.50 (0.916 to 2.46), and the odds ratio 1.71 (0.895 to "
            "3.29). Allowing for age group, the Mantel-Haenszel odds ratio is 1.76 (0.911 to 3.40). The risk ratio "
            "is 1.52 (0.929 to 2.50). Both are close to the crude ones, "
            "so age explains little of the difference here. The test gives p = 0.126. If the risks were truly "
            "equal in each age group, a difference this big or bigger would turn up in about 13 studies of "
            "100. The Breslow-Day test gives p = 0.107: no clear sign that the odds ratio changes with age. That "
            "does not show it is the same. The three age groups give 2.14 from 50 to 69, 0.818 at 70 or over and "
            "8.33 under 50. The groups are small, so the test has little power. Report each group's odds ratio "
            "beside the pooled one. In a report, write: \"Allowing for age group, the risk of infection was 1.52 "
            "times as high in ward B. 95 % CI 0.93 to 2.50; Mantel-Haenszel test p = 0.126. The odds ratio was "
            "2.14 from 50 to 69, 0.82 at 70 or over and 8.33 under 50 (Breslow-Day test, p = 0.107).\""
        ),
        references=("mantel1959", "greenland1985", "breslow1980", "tarone1985"),
        terms=("confounder", "Mantel-Haenszel method", "Breslow-Day test"),
        further=(
            "Two wards are compared. One has more infections. But suppose that ward also takes in older patients. "
            "Older patients catch more infections anywhere. Part of the gap may come from age, not from the ward.",
            "One fix is to compare like with like. Look at the young patients of both wards. Then at the middle "
            "group, then at the old. Inside each age group, age can explain much less of the gap.",
            "The answers from the age groups are then pooled into one, with bigger groups counting more. If the "
            "pooled answer is close to the first one, age was not muddling much. If it moves a lot, age was part "
            "of the story.",
        ),
    ),
    Entry(
        keys=('table.compare_risks show="attributable fractions"',),
        checklist=(),
        title="How much of the risk goes with an exposure: attributable fractions",
        question="What share of the events goes with being in the exposed group?",
        idea=(
            "In the clinic, 30 % of patients in ward B were infected, and 20 % in ward A. Suppose ward B is the "
            "exposure, and ward A the usual state. An exposure is anything that may change the risk, such as a "
            "ward or a habit. Among ward B's infections, what share goes with being in ward B? With ward A's risk, "
            "ward B would have 20 infections in every 100 patients. Ward B has 30. So 10 of every 30 infections, a "
            "third, go with ward B. That is the attributable fraction among the exposed. The population attributable "
            "fraction asks the same for all the patients of both wards. It depends on how many patients are "
            "exposed. If the exposure goes with fewer events, the answer is the preventable fraction instead. These "
            "fractions are crude: they do not allow for other columns. They mean \"caused by\" only if the exposure "
            "truly causes the events. They also need true risks. A cohort study gives them: it follows people "
            "with and without the exposure, and counts the events. A study that picked people for having the "
            "event does not. against= names the group without the exposure. The numbers come from R, with "
            "the package epiR."
        ),
        use_when=(
            "Two groups: exposed and not, such as a ward or a habit.",
            "The risks come from a cohort, or from a survey of everyone.",
            "You want to say how much of the problem goes with the exposure.",
        ),
        not_when=(
            "The exposure may not cause the events, or a confounder may muddle them. Report the risk ratio with "
            "allowing_for= instead (this chapter).",
            "The study picked people because they had the event, a case-control study. Use the odds ratio of "
            "table.compare_risks (this chapter).",
            "Some people were followed longer than others. Use table.compare_rates (this chapter).",
        ),
        code=('underneath:table.compare_risks show="attributable fractions"',),
        reading=(
            "Line 1 gives the counts: 30 of 100 patients in ward B were infected, and 20 of 100 in ward A. "
            "against=\"ward A\" makes ward B the exposure. Line 2 gives the attributable fraction among the "
            "exposed: 33.3 %. So a third of ward B's infections go with being in ward B. Its interval runs from "
            "-8.30 % to 59.3 %. A minus would mean fewer infections in ward B. So the data also fit no extra risk "
            "at all. This interval comes from a score interval of the risk ratio. So it does not quite match the "
            "risk ratio's interval in the previous entry. Line 3 gives the population attributable fraction: 20.0 %. "
            "So a fifth of all the infections, in both wards, go with ward B. It is smaller, because only half "
            "the patients were in ward B. Line 4 says that epiR gives no valid 95 % interval for it. epiR's "
            "interval joins the ends of two separate intervals. This interval is not a true 95 % interval, so "
            "simplydata leaves it out. The next lines warn that both fractions are crude, and mean \"caused by\" "
            "only if the ward causes the infections. In a "
            "report, write: \"In ward B, 33.3 % of the infections went with the ward (95 % CI -8.3 % to 59.3 %). "
            "The fraction is crude.\""
        ),
        references=("rockhill1998",),
        terms=("exposure", "attributable fraction", "population attributable fraction", "cohort study"),
        further=(
            "Picture two wards. In the first, 20 of every 100 patients catch an infection. In the second, 30 do. "
            "If the second ward were like the first, it would have 20, not 30.",
            "So 10 of its 30 infections are extra. That is a third of them. This share is the fraction that goes "
            "with being in the second ward.",
            "Two warnings. First, the share only means caused by the ward if the ward really causes them. Older or "
            "sicker patients there could explain it. Second, the share for everyone depends on how many people "
            "are in each ward.",
        ),
    ),
    # ---------------------------------------------------------------- rates
    Entry(
        keys=("table.find_rate_of", "table.compare_rates"),
        checklist=("S05",),
        title="Events per unit of time: rates, their exact intervals and the rate ratio",
        question="How often do events happen per day or per year, and is one group's rate higher?",
        idea=(
            "Patients stay in a ward for different numbers of days. A patient who stays 30 days has more chance of an "
            "infection than one who stays 2. So counting infections per patient is not fair. A rate divides the number "
            "of events by the time followed, added up over all the people. This total time is called person-time. It "
            "is often counted in patient-days or person-years. find_rate_of() gives each ward's rate per 1000 "
            "patient-days. Its exact interval comes from the Poisson distribution of chapter 3. It fits counts of "
            "events that happen one at a time, independently, at a steady rate. compare_rates() divides one rate by "
            "the other: the rate ratio. Its test holds the total number of events fixed. It asks how those events "
            "would split between the groups if the rates were equal. This exact test and the interval of the ratio "
            "match R's poisson.test(). Both assume that events happen at a steady rate, one at a time. per= changes "
            "the unit, such as per=100."
        ),
        use_when=(
            "Each row holds a count of events and a time, such as patient-days.",
            "People were followed for different lengths of time.",
            "Events happen one at a time, at a fairly steady rate, and can happen more than once.",
        ),
        not_when=(
            "Everyone was followed for the same time, and each can have the event once. Use table.compare_risks "
            "(this chapter).",
            "Some people have many more events than others, more than chance gives. Use outcome=\"counts that "
            "vary a lot\" in table.explain (chapter 10).",
            "You want the time until the first event. Use table.compare_survival (chapter 11).",
            "The groups differ in age, which changes the rate. Use standard_population= (this chapter).",
        ),
        code=("help:table.find_rate_of", "help:table.compare_rates"),
        reading=(
            "Line 1 gives the rates. Ward A had 4 infections in 1803 patient-days: 2.22 per 1000, with an "
            "interval from 0.604 to 5.68. Ward B had 16 in 1600: 10.0 per 1000, from 5.72 to 16.2. Line 2 names "
            "the method: exact Poisson intervals. The second part compares the rates. The rate ratio is 4.51: the "
            "rate in ward B is 4.51 times the rate in ward A. Its interval runs from 1.45 to 18.5. It is wide, "
            "because ward A had only 4 infections. The p-value is 0.003. If the rates were truly the same, a "
            "difference this big or bigger would turn up in about 3 studies of 1000. The last line names the test "
            "and the R line that gives the same numbers. In a report, write: \"Ward B had 10.0 infections per "
            "1000 patient-days and ward A 2.22. Rate ratio 4.51, 95 % CI 1.45 to 18.5; exact test, p = 0.003.\""
        ),
        references=("garwood1936", "przyborowski1940", "fay2010b"),
        terms=("rate", "person-time", "rate ratio"),
        further=(
            "One patient stays a day, another a month. The second has many more days in which to catch an "
            "infection. Counting infections per patient would be unfair to the ward with long stays.",
            "So count the days instead. Add up the days of every patient. Then divide the infections by those "
            "days. That is a rate, such as 2 infections per 1000 patient-days.",
            "Two rates can then be compared by dividing one by the other. A ratio of 4 means events happen four "
            "times as often in one group, for the same amount of time.",
        ),
    ),
    Entry(
        keys=("sdata.compare_rates", 'table.compare_rates test_method="e-test"'),
        checklist=(),
        title="Rates from a paper's numbers, and a second test: the E-test",
        question="Can I compare two rates from their counts and times alone, and is there a test that misses "
                 "fewer real differences?",
        idea=(
            "A paper may give only the totals: 15 infections in 1200 patient-days in ward A, and 30 in 1100 in "
            "ward B. sdata.compare_rates takes events= and time= as lists, one number for each group. It gives the "
            "same answer as table.compare_rates on the rows: each rate, the rate ratio, its interval and the exact "
            "test. Without against=, the first group given is the reference: the other is compared with it. R's "
            "poisson.test() puts the first group on top of the ratio instead, and the note says so. The exact test "
            "holds the total number of events fixed. Its p-value then moves in steps, which makes it cautious. The "
            "E-test of Krishnamoorthy and Thomson does not hold the total fixed. It compares the two rates with a "
            "z-score. It finds its p-value from every possible pair of counts, with the rates estimated as if "
            "equal. Their studies found it more powerful, and the chance of a false alarm seldom goes above 5 %. "
            "test_method=\"e-test\" gives it, from SciPy. As always, choose the test before you see the data."
        ),
        use_when=(
            "You have the events and the time of each group, but not the rows: use sdata.compare_rates.",
            "You compare two rates and planned a test with more power: use test_method=\"e-test\".",
            "Events happen one at a time, at a fairly steady rate.",
        ),
        not_when=(
            "You have the rows. Use table.compare_rates (this chapter).",
            "You want the interval of the rate ratio. The E-test gives only a p-value; use compare_rates() "
            "without test_method= (this chapter).",
            "Three groups or more. The E-test compares two; use table.compare_rates (this chapter).",
            "You want to combine the rates of several studies. Use table.combine_studies (chapter 16).",
        ),
        code=("help:sdata.compare_rates", 'underneath:table.compare_rates test_method="e-test"'),
        reading=(
            "The first part works from the counts. Ward B had 30 events in 1100 units of time: 27.3 per 1000, with "
            "an interval from 18.4 to 38.9. Ward A had 15 in 1200: 12.5 per 1000, from 7.00 to 20.6. The rate "
            "ratio is 2.18 (1.14 to 4.36), and p = 0.016. If the rates were truly the same, a difference this big "
            "or bigger would turn up in about 2 studies of 100. The second part goes back to the clinic's rows. "
            "The E-test compares 10.0 infections per 1000 patient-days in ward B with 2.22 in ward A. It gives z = "
            "2.85. The last line is the p-value, 0.00346: about 3 studies of 1000. The exact test of the last "
            "entry gave 0.003 on the same rows, so here the two agree. In a report, write: \"Ward B had 30 events "
            "in 1100 days and ward A 15 in 1200. Rate ratio 2.18, 95 % CI 1.14 to 4.36; exact test, p = 0.016.\""
        ),
        references=("krishnamoorthy2004", "przyborowski1940"),
        terms=("E-test",),
        further=(
            "Two wards had 15 and 30 infections. Their patients spent about the same number of days there. Is the "
            "second ward truly worse, or was it luck?",
            "One way to test it fixes the 45 infections. It asks how they would split between the wards if both "
            "had the same rate. A split of 15 and 30 is then fairly rare.",
            "Holding the total fixed makes that test a little cautious. Another way lets the total vary too. It "
            "looks at every pair of counts the two wards could have had. That second way often finds a real "
            "difference more easily.",
        ),
    ),
    Entry(
        keys=("table.find_rate_of standard_population=", "table.compare_rates standard_rates="),
        checklist=("S07",),
        title="Rates fair across ages: direct and indirect standardisation",
        question="Two places have different age mixes. How do I compare their death rates fairly?",
        idea=(
            "Death rates rise steeply with age. A county with many old people has a high crude rate even if the death "
            "rate at each age is low. Crude means the plain events divided by the time, with no allowance. "
            "Standardising removes the effect of the age mix. Direct standardisation asks: what rate would each county "
            "have with one standard age mix? It takes the county's rate in each age band, and weights it by that "
            "band's share in the standard population. simplydata calls this rate the adjusted rate. "
            "standard_population=\"whole table\" uses the pooled person-years of all the counties. Indirect "
            "standardisation goes the other way. It applies standard rates for each age band, such as national rates, "
            "to the county's own person-years. That gives the deaths expected. Observed deaths divided by expected "
            "deaths is the standardised mortality ratio. It needs only each county's total deaths, so it suits small "
            "places. The numbers come from R, with the package epiR."
        ),
        use_when=(
            "You compare rates of places or groups that differ in age, or in another column of bands.",
            "You have events and person-time for each band of each group.",
            "For direct standardisation, each band of each group has enough person-time for a rate.",
            "For indirect standardisation, you have standard rates for each band.",
        ),
        not_when=(
            "The groups have the same age mix. Use table.compare_rates without standard_rates= (this chapter).",
            "You want to allow for several columns at once. Use outcome=\"counts\" in table.explain (chapter 10).",
            "You want to compare two counties' standardised mortality ratios with each other. Each is against "
            "the standard only; use standard_population= instead (this chapter).",
        ),
        code=("underneath:table.find_rate_of standard_population=", "underneath:table.compare_rates standard_rates="),
        reading=(
            "The first part gives the direct standardisation of four counties. Eastmere has the highest crude "
            "rate: 14.3 deaths per 1000 person-years. Its standardised rate is only 7.93, from 7.43 to 8.48. So "
            "Eastmere has many old people, not a high risk at each age. Northvale goes the other way: crude 5.00, "
            "standardised 9.79 (8.92 to 10.7). With the same age mix, Northvale has the highest rate. The second "
            "part is indirect standardisation, with standard rates for six age bands. Northvale had 532 deaths, "
            "and the standard rates give 458. Its standardised mortality ratio is 1.16, from 1.06 to 1.26. If the "
            "standard rates truly held there, a ratio this far from 1 would turn up in under 1 study of 1000 "
            "(p = 0.0007). Eastmere, Southby and Westford give no clear sign of a gap from the standard rates. "
            "Their ratios are 0.963, 0.964 and 1.00, with p from 0.235 to 0.948. Each ratio is against the "
            "standard, not against the other counties. In a report, write: \"Northvale had 532 deaths against "
            "458 expected from the standard rates. Standardised mortality ratio 1.16, 95 % CI 1.06 to 1.26.\""
        ),
        references=("fay1997", "ulm1990", "breslow1987"),
        terms=("crude rate", "direct standardisation", "indirect standardisation", "standardised mortality ratio"),
        further=(
            "Old people die more often than young people. So a town full of old people will have many deaths, "
            "even if its care is good. Comparing its plain death rate with a young town's is unfair.",
            "One fix is to give both towns the same make-up of ages, on paper. Work out each town's rate for each "
            "age band. Then mix those rates in the same proportions for both towns.",
            "The other fix asks how many deaths a town would have if it had the usual rates for each age. Divide "
            "the deaths it really had by that number. A result above 1 means more deaths than expected.",
        ),
    ),
    # ---------------------------------------------------------------- the share of each value
    Entry(
        keys=("table.count_each interval=",),
        checklist=("D14",),
        title="The share of each kind, with intervals for all at once: Sison and Glaz's intervals",
        question="What share of the rows has each value, and how sure can I be of all the shares together?",
        idea=(
            "The clinic's 200 patients fall into three age groups. count_each() with in_percent=True gives the share "
            "of each. interval=95 adds an interval to each share. Chapter 3 gave the interval of one percent. Here "
            "there are three percents, and they add up to 100. A separate 95 % interval for each would hold the truth "
            "for that one share 95 times in 100. But all three at once would be right less often. Sison and Glaz's "
            "intervals are made to hold for all the shares together, 95 times in 100. Intervals like these are called "
            "simultaneous intervals. So each one is a little wider than a single interval. A study by May and Johnson "
            "found them good for tables with many kinds and small counts, spread fairly evenly. simplydata gives Sison "
            "and Glaz's only. The intervals are not centred on the percent: they come from counts, which move in whole "
            "steps."
        ),
        use_when=(
            "One column of kinds, such as age group or the answer to a question.",
            "You want the share of each kind, with intervals that hold for all of them at once.",
            "Each row is counted once.",
        ),
        not_when=(
            "Only two kinds, such as yes or no. Use table.compare_percent_to, with its exact interval (chapter 3).",
            "You want to test the shares against shares you expect. Use table.compare_counts_to (chapter 3).",
            "You want the shares within groups. Use for_each_group_in= in count_each(), without interval= "
            "(chapter 1).",
            "Few kinds, each with a large count. Other intervals, such as Goodman's, are often used then; "
            "interval= gives only Sison and Glaz's (this chapter).",
        ),
        code=("underneath:table.count_each interval=",),
        reading=(
            "Line 1 gives the counts: 82 patients are 50 to 69, 64 are 70 or over and 54 are under 50. Line 2 says "
            "that the intervals hold for all three percents at once. The table gives each percent with its "
            "interval. The group 50 to 69 holds 41.0 % of the patients, from 34.0 % to 49.0 %. The group 70 or "
            "over holds 32.0 %, from 25.0 % to 40.0 %. The group under 50 holds 27.0 %, from 20.0 % to 35.0 %. "
            "Each interval is about 15 percentage points wide, with 200 patients. The upper ends in the table, "
            "such as 48.96, are not round numbers. That is how the method works: it widens the counts by a whole "
            "number, then adds a small share. Each interval says where the true share could lie, while the other "
            "intervals hold at the same time. In a report, write: \"Of 200 patients, 41.0 % were 50 to 69. The "
            "95 % simultaneous interval, by Sison and Glaz's method, ran from 34.0 % to 49.0 %.\""
        ),
        references=("sison1995", "may2000"),
        terms=("simultaneous intervals",),
        further=(
            "A poll asks people to pick one of three parties. Each party gets a share, and the shares add up to all "
            "the people. Each share has some luck in it.",
            "An interval around one share is right most of the time. But with three intervals, the chance that at "
            "least one misses is higher. You want all three to be right together.",
            "So the intervals are made a little wider. Then the whole set of them holds the true shares 95 times "
            "in 100, not just each one on its own.",
        ),
    ),
]
