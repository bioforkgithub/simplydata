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
            "different schools. If you treat them "
            "as unlinked, the p-values are wrong. Most often they come out too small. A mixed model deals with this. "
            "It gives each school its "
            "own starting level. That is a random intercept: a starting level of its own for each group. The model "
            "does not estimate each school's level as an effect of its own. It estimates how much the levels vary between "
            "schools. A group's own departure from the average is a random effect. explain() fits this model when you add grouped_by=. It works as R lme4 "
            "does, by REML. REML is the usual way to fit a mixed model. It allows for the effects being estimated "
            "when it estimates the variances. The printout splits the leftover differences into a part between "
            "schools and a part within them. The share between schools is the intraclass correlation (ICC). It is "
            "the share left after the columns, so it changes when columns are added. Chapter 13 uses the same "
            "share for how well raters agree. Two R "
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
            "3.25). Say there were truly no link. Then a slope this steep or steeper would turn up in fewer than 1 study in "
            "10,000. The next line counts 12 schools. The variance between schools is 30.5, and within schools "
            "48.5. So the ICC is 0.386: about 39 % of the leftover differences lies between schools. Pupils of one "
            "school are clearly alike. The line on p-values says how they were worked out. Wald z-tests are fine "
            "with many groups. Twelve schools are few, so entry 12 gives a safer choice. The R squared is 0.376 from "
            "hours alone. It is 0.617 with the schools too. So the schools explain a good share that hours do not. "
            "These AIC and BIC come from REML. They only compare models with the same rows and the same columns. "
            "Entry 12 shows how to compare columns. In a report, write it like this. \"We fitted a "
            "linear mixed model with a random intercept for school (180 pupils in 12 schools). Each extra hour of "
            "study went with 2.82 more marks (95 % CI 2.39 to 3.25; p < 0.0001). The ICC was 0.386.\""
        ),
        references=("bates2015", "nakagawa2013", "laird1982", "hurlbert1984"),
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
            "Leave the schools out and your p-values are wrong, most often too small. You would claim to know more "
            "than you do.",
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
            "So simplydata applies the Greenhouse-Geisser correction by default. It multiplies the degrees of freedom by "
            "a number called epsilon. An epsilon of 1 means no correction. test_method=\"huynh-feldt\" gives the less "
            "strict Huynh-Feldt correction instead (next entry). Add a column that does not change within a patient, such as the ward, to "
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
            "The values are ranks, scores with only a few steps, or lopsided. Use table.compare_matched_columns "
            "(this chapter).",
            "There are only two times. Use table.compare_before_and_after (chapter 4).",
            "Time is a number and you want a slope over it. Use table.explain with grouped_by= (this chapter).",
        ),
        code=("underneath:table.compare_averages_of matched_by=",),
        reading=(
            "Pain is a score from 0 to 10. With many steps and 200 patients, averages suit it. It falls from 5.99 at "
            "week 0 to 4.82 at week 4 and 3.98 at "
            "week 8. The test gives F = 225, with 1.97 and 392 degrees of freedom. Say pain "
            "truly did not change. Then a fall this big or bigger would turn up in fewer than 1 study in 10,000. The "
            "generalised eta-squared is 0.177. Mauchly's test gives W = 0.984. A gap from sphericity this big or "
            "bigger would turn up in about 20 studies of 100 if the spread were truly the same. That is no proof, but "
            "nothing argues against sphericity. Epsilon is 0.984: a tiny correction. The second "
            "part adds the ward. Ward A averages 5.17 and ward B 4.68. A gap this big or bigger "
            "would turn up in about 3 studies of 100 if there were truly no difference. For the interaction, about "
            "49 studies of 100 would show this much. So there is no clear sign that the two wards differed in pace. "
            "In a report, write: \"Average pain fell from 5.99 at week 0 to 3.98 at "
            "week 8. A repeated-measures ANOVA with the Greenhouse-Geisser correction gave F = 225 (df 1.97 and "
            "392, p < 0.0001). In a mixed ANOVA, pain was lower in ward B than in ward A (4.68 against 5.17; p = "
            "0.031).\""
        ),
        references=("greenhouse1959", "mauchly1940", "olejnik2003"),
        terms=("repeated measures", "repeated-measures ANOVA", "sphericity", "Mauchly's test",
               "Greenhouse-Geisser correction", "epsilon", "mixed ANOVA", "generalised eta-squared"),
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
    # ---------------------------------------------------------------- book gaps, batch E1: N05 (Huynh-Feldt)
    Entry(
        keys=('table.compare_averages_of test_method="huynh-feldt"',),
        checklist=(),
        title="A less strict correction: the Huynh-Feldt correction",
        question="Sphericity fails only a little, and Greenhouse-Geisser's correction may be too strict. Is there a "
                 "less strict one?",
        idea=(
            "Say a distance in the skull of 27 children is measured at ages 8, 10, 12 and 14. Sphericity may fail "
            "a little. The previous entry then multiplies the degrees of freedom by Greenhouse and Geisser's epsilon. "
            "When sphericity nearly holds, that epsilon tends to come out too small. Then the correction is too "
            "strict, and the test can miss real changes. Huynh and Feldt worked out an epsilon with less of this "
            "bias. It is never below Greenhouse-Geisser's, so it corrects less. test_method=\"huynh-feldt\" uses "
            "it, as R afex does with correction = \"HF\". An epsilon above 1 is used as 1, which means no "
            "correction. The choice is debated. When epsilon is low, Huynh and Feldt's can come out too large. "
            "The test then finds changes too often. So a common rule of thumb uses Huynh-Feldt only when "
            "Greenhouse-Geisser's epsilon is above about 0.75. One large simulation study of designs without "
            "groups found Huynh-Feldt as good or better in every case it tried. Some designs also have a group "
            "column that stays the same within a child, such as sex. For these mixed designs, Lecoutre fixed the "
            "formula in 1991. R car and afex use Lecoutre's form. SPSS used the 1976 formula, at least up to "
            "2007, so its numbers can differ."
        ),
        use_when=(
            "The same people or things are measured at the same three or more times or conditions.",
            "Every person or thing has a value at every time.",
            "The epsilons suggest a mild lack of sphericity: Greenhouse-Geisser's epsilon is above about 0.75.",
            "You want a correction that is less strict than Greenhouse-Geisser's.",
        ),
        not_when=(
            "Greenhouse-Geisser's epsilon is below about 0.75. Huynh and Feldt's can then be too large; leave out "
            "test_method= for Greenhouse-Geisser (previous entry, this chapter).",
            "Some children miss an age. They would be left out whole; use table.explain with grouped_by= (this "
            "chapter).",
            "You must match SPSS in a mixed design, which used the 1976 formula at least up to 2007. Leave out "
            "test_method= for Greenhouse-Geisser, whose formula is the same in both (this chapter).",
            "A few values lie far out. Use based_on=\"trimmed averages\" with matched_by= (next entry, this "
            "chapter).",
            "There are only two times. Sphericity cannot fail then; use table.compare_before_and_after (chapter 4).",
        ),
        code=("case:table.compare_averages_of|Orthodont, as the book reads it from R: a skull distance of 27 "
              "children at ages 8 to 14, by sex, the mixed ANOVA with the Huynh-Feldt correction",),
        reading=(
            "The code reads \"Orthodont\" from R: real data on a distance in the skull of 16 boys and 11 girls (108 rows). "
            "It was measured on X-rays, in mm, at ages 8, 10, 12 and 14. Mauchly's W is 0.735. A gap from sphericity this big or bigger would turn up in about 20 studies of 100 if "
            "the spread were truly the same. With 27 children, the test can miss real problems. "
            "Greenhouse-Geisser's epsilon is 0.867, and Huynh-Feldt's is 0.977. So sphericity fails only a little, "
            "the case for Huynh-Feldt. The average grows from 22.2 mm at age 8 to 26.1 mm at 14. For age, F = 35.3 "
            "with 2.93 and 73.3 degrees of freedom. If the distance truly did not change, a rise this big or bigger would "
            "turn up in fewer than 1 study in 10,000. For sex by age, p = 0.080: the data cannot tell "
            "whether boys and girls grow at a different pace. The last line gives seven "
            "numbers in full; rows count from 0, so row 1 is age. The 1976 formula gives 1.016, above 1: no "
            "correction. In a report, write: \"A mixed ANOVA used the Huynh-Feldt correction (Lecoutre's "
            "form, epsilon 0.977). The distance grew with age (F = 35.3; df 2.93 and 73.3; p < 0.0001). The data "
            "could not tell whether boys and girls grew differently (p = 0.080).\""
        ),
        references=("huynh1976", "girden1992", "haverkamp2017", "dalgaard2007"),
        terms=("Huynh-Feldt correction", "Lecoutre's form"),
        further=(
            "Think of a recipe that says to bake a cake for 40 minutes. Ovens differ. So a careful cook takes a few "
            "minutes off, to be safe.",
            "A correction for sphericity works the same way. When the promise of equal spreads fails, the test is "
            "too eager. It finds changes that are not there. So the correction takes some degrees of freedom away.",
            "Greenhouse and Geisser's way often takes off a lot. It is safe, but sometimes too safe. Then it misses "
            "changes that are real.",
            "Huynh and Feldt's way takes off less. When the promise nearly holds, that is often the right amount. "
            "When the promise fails badly, it can take off too little. Experts still argue about where the line "
            "lies.",
            "Both ways give a number called epsilon. A value of 1 means the promise holds, and nothing is taken off.",
        ),
    ),
    # ---------------------------------------------------------------- book gaps: F5, F18 and F19 (WRS2)
    Entry(
        keys=('table.compare_averages_of based_on="trimmed averages", matched_by=',
              'table.compare_each_pair_of based_on="trimmed averages", matched_by=',
              'table.compare_averages_of based_on="trimmed averages", matched_by=, for_each_group_in= a list'),
        checklist=("M15", "M18"),
        title="The same people on trimmed averages: robust repeated-measures and mixed ANOVA",
        question="Do the middles of three subjects differ for the same children, when a few marks lie far out?",
        idea=(
            "The repeated-measures ANOVAs of the last two entries compare plain averages. A few far-out values can pull "
            "them. based_on=\"trimmed averages\" with matched_by= compares 20 % trimmed averages instead. WRS2's "
            "rmanova runs the test. Its degrees of freedom are multiplied by Huynh and Feldt's epsilon, worked out "
            "from winsorised values (chapter 1). So the test allows for a lack of sphericity. "
            "compare_each_pair_of then compares each pair of subjects on the trimmed average of the differences. "
            "simplydata adjusts those p-values with Hochberg's method, through R p.adjust. WRS2's guide also "
            "names Hochberg, but its code uses Rom's cut-offs, which step through the sorted p-values like "
            "Hochberg's. In WRS2 1.1.7 they are worked out from the wrong column, so they are not used. Hochberg's "
            "method assumes the tests are independent or pull the same way. Add a group column that stays the same within a person to "
            "for_each_group_in=. Then you get a mixed ANOVA on trimmed averages, with Johansen's test of each "
            "term. If the groups of that column differ in size, simplydata stops with advice. WRS2 can then give "
            "wrong answers."
        ),
        use_when=(
            "The same people are measured in each of three groups or more, such as subjects or weeks.",
            "A few values lie far out, and you want to compare the middles.",
            "Every person has a value in every group.",
            "For the mixed form, each group of the between column holds the same number of people.",
        ),
        not_when=(
            "The values are close to bell-shaped. Use matched_by= without based_on= (this chapter).",
            "Some people miss a group. They would be left out whole; use table.explain with grouped_by= (this "
            "chapter).",
            "The values are ranks or scores on a short scale. Use table.compare_matched_columns (this chapter).",
            "There are only two groups. Use based_on=\"trimmed averages\" in table.compare_before_and_after "
            "(chapter 4).",
        ),
        code=('underneath:table.compare_averages_of based_on="trimmed averages", matched_by=',
              'underneath:table.compare_each_pair_of based_on="trimmed averages", matched_by=',
              'underneath:table.compare_averages_of based_on="trimmed averages", matched_by=, for_each_group_in= '
              'a list'),
        reading=(
            "The first code uses the 18 children of the made-up table \"marks\", each with three subjects. The "
            "20 % trimmed averages are 63.5 in English, 63.8 in Maths and 70.2 in Science. The test gives F = 1.09, "
            "with 1.99 and 21.9 degrees of freedom, and p = 0.352. If the subjects were truly alike, differences "
            "this big or bigger would turn up in about 35 studies of 100. So the data cannot tell. The second code "
            "compares each pair. It trims each child's own differences, so a gap need not match the gap between the "
            "trimmed averages above. English is 8.92 lower than Science (95 % CI -22.3 to 4.45), with "
            "Hochberg-adjusted p = 0.260. The intervals hold for all 3 pairs at once. The third code adds the "
            "class, with 6 children in each. Class gives Q = 3.61 and p = 0.094. Subject gives p = 0.302, and "
            "the interaction p = 0.953. No term shows a clear sign. In a report, write: \"On 20 % trimmed "
            "averages, marks did not clearly differ between subjects. A robust repeated-measures ANOVA gave "
            "F = 1.09 (df = 1.99 and 21.9), p = 0.352.\""
        ),
        references=("mair2020", "hochberg1988", "rom1990", "wilcox2003"),
        further=(
            "Picture 18 children who each sat three tests. One child had a terrible day in Maths. That one mark "
            "drags the plain Maths average down.",
            "Trimming sets the most extreme marks of each test aside. The comparison then rests on the middle "
            "marks, which one bad day cannot move far.",
            "Each child is still compared with themselves. So the large gaps between strong and weak pupils drop "
            "out, as in the last two entries.",
            "The cost is a little less power when every mark is well behaved. With far-out marks, trimming often "
            "finds more.",
        ),
    ),
    # ---------------------------------------------------------------- book gaps: F10 (Rmisc summarySEwithin)
    Entry(
        keys=("draw_error_bars matched_by=",),
        checklist=("M16",),
        title="Error bars for the same people: within-subject confidence intervals",
        question="How should error bars look when the same people are measured in every group?",
        idea=(
            "Error bars usually show how sure each average is. With the same people in every group, those bars "
            "mislead. They include the large gaps between people. But the test of the last entries takes those "
            "gaps away. So the bars can overlap a lot while the test finds a clear change. draw_error_bars with "
            "matched_by= draws within-subject intervals instead. First it takes each person's own average out of "
            "their values, and puts back the average of all values (the grand average). This is Cousineau's method. Then it widens the "
            "intervals a little, by Morey's correction, because the first step makes them too narrow. The bars "
            "then show how sure the differences between the groups are. They no longer show how far the values "
            "spread. The same numbers come from R's Rmisc::summarySEwithin. Do not judge a difference only by "
            "whether two of these bars overlap. Read them as a picture of the test, beside its p-value."
        ),
        use_when=(
            "The same people are measured in every group, and you draw the group averages.",
            "You want error bars that match a repeated-measures test.",
            "Every person has a value in every group.",
        ),
        not_when=(
            "Each group holds different people. Use draw_error_bars without matched_by= (chapter 1).",
            "You want to show how spread out the values are. Draw the values themselves with chart.draw_all_dots "
            "(chapter 1).",
            "You want a test of the groups. Use table.compare_averages_of with matched_by= (this chapter).",
            "Some people miss a group. The bars need every person in every group; fit table.explain with "
            "grouped_by= instead (this chapter).",
        ),
        code=("case:draw_error_bars|sleep, as the book reads it from R: the same 10 patients with each of two "
              "drugs, plain and within-subject 95 % intervals, read back from the charts",),
        reading=(
            "The code reads Student's \"sleep\" from R: the extra hours of sleep of the same 10 patients with "
            "each of two drugs, 20 rows. It draws two charts, one with plain bars and one with matched_by=\"ID\". "
            "The book does not save the charts. Instead, the code reads the bars back with get_numbers_drawn. The "
            "bar numbers come from the chart's own table. The last line gives half the length of each bar. The "
            "plain bars reach 1.28 and 1.43 hours each way. The within-subject bars reach 0.622 each way, less "
            "than half as far. The gaps between patients have been taken out. The printout names Cousineau's "
            "method, Morey's correction and R's Rmisc. It warns that the bars show how sure the differences "
            "are, not how spread out the values are. In a figure legend, write: \"Error bars are within-subject "
            "95 % confidence intervals (Cousineau's method with Morey's correction).\" Such bars are only right "
            "if every patient has a value with each drug."
        ),
        references=("cousineau2005", "morey2008"),
        terms=("within-subject confidence interval",),
        further=(
            "Say you time five runners on three tracks. Some runners are much faster than others. Plain error "
            "bars include those gaps between runners, so they are wide.",
            "But you want to know about the tracks. Each runner was timed on every track. So you can ask how much "
            "faster each runner was on one track than on another.",
            "Within-subject bars first take each runner's own speed away. What is left shows the tracks, so the "
            "bars become narrower and more honest for that question.",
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
            "test. It also ranks within rows, but rows that vary more count for more. So the values must be on one "
            "scale that can be compared between rows. It often finds a difference "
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
            "alike. The next example uses the pain scores of 200 patients. R prints its note first. In 102 patients, "
            "two or more weeks have the same score. Tied scores share their ranks. The Quade test gives F = 202. Say pain truly did not change. Then a gap this big or bigger would "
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
            "So the test does not care how strong each pupil is. It only asks which subjects come out high and low "
            "for each pupil.",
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
            "correction. Cochran's Q says whether the weeks differ, not which ones. With few patients whose answers "
            "change, its p-value is only rough."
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
            "Then a change this big or bigger would turn up in fewer than 1 study in 10,000. The last line names the test "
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
            "mixed model predicts it, pulled towards the average. Statisticians call a group level a BLUP: a best "
            "linear unbiased prediction. Why pulled? Say a school had 15 pupils with one "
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
            "to the highest. School C is lowest, at -10.8 from the average, so its own level is 23.5 (after "
            "rounding). "
            "School D is highest, at +8.34, with its own level at 42.7. School A is at -5.52 (95 % interval -8.87 "
            "to -2.17). Its interval does not reach 0, so School A is likely below the "
            "average. Intervals that cross 0, such as School J's, do not say that. The note repeats the warning: "
            "these levels are shrunk and carry uncertainty. The last line keeps only the row of School A. In a "
            "report, write it like this. \"After allowing for hours of study, School A's own level was 28.8 "
            "marks, against 34.4 for the average school. The gap had a 95 % interval of -8.87 to -2.17.\""
        ),
        references=("robinson1991", "houslay2017", "bates2015"),
        terms=("group level", "BLUP", "shrinkage"),
        further=(
            "Picture two players. One scored in her only game. The other scored in 30 of 60 games. Who is the "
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
        question="Reaction times grow with each day of a sleep study. Does each person slow down at their own pace?",
        idea=(
            "The practice table \"sleepstudy\" comes with R lme4. It holds the reaction times of 18 people over 10 "
            "days of a sleep study by Belenky and others. After day 2, they spent only 3 hours a night in bed. "
            "A random intercept would give each person a starting level. It would still force "
            "one slope on all of them. But some people slow down much faster than others. own_slope_for= adds a "
            "random slope: a slope of its own for each group. The model then estimates three more things: how far "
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
            "There are few groups, say fewer than 5. Put the group column in using= of table.explain instead "
            "(chapter 8).",
            "You want the average slope over the whole population. Use effects=\"for the whole population\" (this "
            "chapter).",
        ),
        code=("underneath:table.explain own_slope_for=",),
        reading=(
            "The first line loads the table from R. Each extra day of the study goes with a reaction time 10.5 "
            "milliseconds slower (95 % CI 7.44 to 13.5). Say there were truly no change. Then a slope this steep or steeper "
            "would turn up in fewer than 1 study in 10,000. The average person starts at 251 milliseconds. The "
            "starting levels vary between people with a variance of 612. The variance within people is 655. The "
            "slopes vary with a variance of 35.1. The link between starting level and slope is 0.0656, close to "
            "none. So slow starters do not clearly slow down faster. The R squared is 0.279 from days alone. It is "
            "0.799 with each person's own line. So people differ a lot. In a report, write it like this. \"We "
            "fitted a linear mixed model with a random intercept and a random slope for days, per person (18 "
            "people). Each extra day of the study went with a reaction time 10.5 ms slower (95 % CI 7.44 to "
            "13.5; p < 0.0001).\""
        ),
        references=("bates2015", "bolker2009", "schielzeth2009", "belenky2003"),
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
    # ---------------------------------------------------------------- book gaps: F12 (centring)
    Entry(
        keys=(),
        checklist=("M17",),
        title="Within a group or between groups: centring a column",
        question="Do pupils who study more than their school's average do better, and do schools that study more "
                 "do better?",
        idea=(
            "In the made-up table \"school\", hours of study can matter in two ways. A pupil may study more than "
            "others in the same school. Or a whole school may study more than other schools. A plain mixed model "
            "mixes the two into one slope. Centring separates them. First, add_column with for_each_group_in= "
            "makes a column of each pupil's hours less the school's average. This is group-mean centring. It "
            "holds the effect within schools. Next, a second column holds each school's average hours. It holds "
            "the effect between schools. Put both in using=, and the model gives one slope for each. Hours less "
            "the average of all pupils is grand-mean centring. It moves the zero to the average, so the intercept "
            "becomes the expected mark of a pupil with average hours. The slope stays the same. With only 12 "
            "schools, the code asks for p_value_by=\"satterthwaite\" (this chapter). All of this uses simplydata's own "
            "add_column. No new word is needed."
        ),
        use_when=(
            "Rows come in groups, and a number column varies both within and between groups.",
            "You want separate slopes for the effect within groups and between them.",
            "You want the intercept to mean something, such as the mark of an average pupil.",
        ),
        not_when=(
            "The column does not change within a group, such as the size of a school. It has only a between "
            "effect; use it as it is in table.explain with grouped_by= (this chapter).",
            "There are only a few groups. The between slope then rests on a few group averages; report it with "
            "care, and prefer p_value_by=\"satterthwaite\" (this chapter).",
            "You only want to put columns on one scale. Use table.add_z_score_column (chapter 1).",
        ),
        code=("case:table.add_column|school: each pupil's hours less the school's average (group-mean centring), "
              "and the school's average itself",),
        reading=(
            "The code makes three columns and fits the model on all 180 pupils in 12 schools. Within a school, "
            "each extra hour goes with 2.82 more marks (95 % CI 2.39 to 3.26). With no true link, fewer than 1 "
            "study in 10,000 would show this. Between schools, each extra hour of the school's average goes with "
            "2.85 more marks. But its interval runs from -3.23 to 8.92, and p = 0.321. So the data cannot tell "
            "whether schools that study more do better. Only 12 school averages carry this slope, and they lie "
            "close together. The ICC is 0.411. The last line shows the three new cells of pupil 1. Centred on "
            "all pupils, the pupil's hours are -0.698. Centred in the school, they are -1.47, below the school's "
            "average of 5.77. In a report, write: \"Within schools, each extra hour went with 2.82 "
            "more marks (95 % CI 2.39 to 3.26). The slope between schools was unclear (2.85; 95 % CI -3.23 to "
            "8.92; Satterthwaite t-tests).\""
        ),
        references=("enders2007", "kreft1995"),
        terms=("group-mean centring", "grand-mean centring"),
        further=(
            "Ask two questions about study time. Does a pupil who studies more than classmates do better? And do "
            "schools where everyone studies more do better? The answers can differ.",
            "A rich school may study more and score higher for many reasons. That is a different story from one "
            "pupil putting in extra hours.",
            "Centring splits the column in two. One part says how far a pupil is from the school's average. The "
            "other is the school's average itself. Each part gets its own slope.",
            "Moving the zero to the average changes no slope. It only makes the starting value easier to read.",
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
            "that sit inside other groups. Give grouped_by= a list, outer grouping first: school, then class. Then each school gets its "
            "own level, and each class gets its own level around its school. The printout splits the leftover "
            "differences three ways. Some lie between schools, some between classes of a school, and the rest "
            "between pupils. Crossed groups are different. They cut across each other. Think of pupils rated by "
            "several examiners, where each examiner rates pupils of many schools. crossed_with= names the second "
            "grouping. Each value of it is one group across all of the first grouping. The second example uses "
            "the practice table \"VerbAgg\" of R lme4. There, 316 people answered the same 24 questions about "
            "cursing, scolding or shouting. Each person meets every question, so people and questions cross. Leaving "
            "out a "
            "grouping that matters makes p-values wrong, most often too small. With fewer "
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
            "alone and 0.637 with the groups. The second model asks whether each person would curse, scold or shout. "
            "Its outcome counts \"perhaps\" as yes, so the model gives odds ratios. Each extra point on an anger "
            "scale "
            "multiplies the odds of yes by 1.06 (95 % CI 1.02 to 1.09). The odds of men are 1.38 times those of "
            "women (95 % CI 0.946 to 2.01). A gap this big or bigger would turn up in about 10 studies of 100 if "
            "there were truly no difference. The variance is 1.80 between people and 1.28 between questions. So "
            "both groupings matter. "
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
            "Each grouping needs enough groups. Five is a rough minimum. With three groups, the model can hardly tell "
            "how far they spread.",
        ),
    ),
    Entry(
        keys=('table.explain p_value_by="satterthwaite"', "table.compare_models grouped_by="),
        checklist=("M06", "M07"),
        title="Safer tests in mixed models: Satterthwaite degrees of freedom and likelihood-ratio tests",
        question="Four diets were each given to whole chicks, weighed many times. How sure can I be about the "
                 "diets, and how do I test a column by comparing two models?",
        idea=(
            "explain() with grouped_by= gives Wald z-tests by default. They treat the wobble of each effect as "
            "known exactly. With many groups that is fine. With few groups it is not, and the p-values come out too "
            "small. p_value_by=\"satterthwaite\" gives t-tests instead, as R lmerTest does. Their degrees of "
            "freedom are worked out from how much the data say about each effect. These are Satterthwaite degrees "
            "of freedom. A column that is the same for every row of a group can only learn from the groups. So it "
            "gets few degrees of freedom when there are few groups, and a wider interval. The Kenward-Roger "
            "method of the next entry is a close cousin. A second way to test a column is to compare two "
            "models. compare_models with grouped_by= fits the model with and without breakfast. REML values of "
            "models with different columns cannot be compared. So compare_models refits both by maximum likelihood "
            "(chapter 2) first, as R anova() does. Then it gives a likelihood-ratio test (chapter 9) and the AIC of "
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
            "the usual likelihood-ratio p-value is then about twice too large. Read the ICC of table.explain with "
            "grouped_by= and its size instead (this chapter).",
            "The two models are fitted to different rows. Keep only the rows complete in both with "
            "table.remove_rows_with_empty_cells_in (chapter 1).",
            "The outcome is yes or no. Use outcome=\"yes or no\" with grouped_by= (this chapter).",
        ),
        code=('underneath:table.explain p_value_by="satterthwaite"', "underneath:table.compare_models grouped_by="),
        reading=(
            "The first model uses R's practice table \"ChickWeight\". It holds 50 chicks on 4 diets, each "
            "weighed up to 12 times. Each extra day goes with 8.72 g more weight. Chicks on diet 3 weighed 36.5 g "
            "more than chicks on diet 1 (95 % CI 17.5 to 55.6). The test of all four diets gives F = 6.28, with 3 "
            "and 46.0 degrees of freedom. A chick keeps its diet in every row. So the test can only learn from the "
            "50 chicks, not from the 578 rows. Say the diets truly did not differ. Then a gap this big or bigger would turn "
            "up in about 1 study of 1000. The second part uses the pupils "
            "again. It compares the models with and without breakfast. Both "
            "are refitted by maximum likelihood. The AIC falls from 1244 to 1238 with breakfast, by 5.26 (the AICs "
            "are rounded). The "
            "likelihood-ratio test gives a chi-square of 7.26 with 1 degree of freedom. A gap this big or "
            "bigger would turn up in about 1 study of 100 if breakfast truly did not help. The "
            "last line keeps only the row of the chi-square. In a report, write it like this. \"Chicks on diet 3 "
            "weighed 36.5 g more than chicks on diet 1 (95 % CI 17.5 to 55.6; p = 0.0003). This used a linear "
            "mixed model with a random intercept for chick and Satterthwaite degrees of freedom.\""
        ),
        references=("satterthwaite1946", "luke2017", "kenward1997", "pinheiro2000"),
        terms=("Satterthwaite degrees of freedom",),
        further=(
            "A t-test has degrees of freedom. They say how much the data can tell you about the wobble of a value. "
            "More degrees of freedom means the wobble is better known, and the interval is narrower.",
            "In a mixed model, the degrees of freedom are not simply the number of rows. A diet given to whole "
            "chicks can only learn from the chicks. With 50 chicks, that is 50 pieces of news, not 578.",
            "Satterthwaite's method works out a fair number for each effect. With few groups, the number is small, "
            "and the p-value is a little larger. That is the honest answer.",
            "Comparing two models is another way to ask the same question. Fit one model with the column and one "
            "without. If the column helps, the model with it fits clearly better.",
        ),
    ),
    # ---------------------------------------------------------------- book gaps, batch E1: M06 (Kenward-Roger)
    Entry(
        keys=('table.explain p_value_by="kenward-roger"',),
        checklist=(),
        title="Tests that allow for unsure variances: the Kenward-Roger method",
        question="My diets were given to whole chicks. Can the tests of the diets also allow for how unsure the "
                 "variances are?",
        idea=(
            "In the previous entry, the tests of the diets used Satterthwaite degrees of freedom. They work out the "
            "wobble of each effect as if the variances were known exactly. They are not known. They are estimated "
            "from the same 50 chicks. Kenward and Roger's method allows for that. It adjusts the wobble of each "
            "effect for how unsure the variances are. Most often this makes the wobble a little larger. Then the "
            "method works out the degrees of freedom to match. p_value_by=\"kenward-roger\" does this, as R lmerTest "
            "does with the pbkrtest package. It also tests a group column with three or more groups as a whole. "
            "The method needs the REML fit, and explain() always fits by REML. It is only for outcomes that are "
            "numbers. In a simulation study, both methods kept false alarms near the planned rate, even in smaller "
            "samples. Their answers can differ in small data with groups of unequal size. Even then they are often "
            "close, as in data on the exercise of 231 girls with unequal visits. The work grows "
            "fast with the number of rows. Above 3000 rows, the printout says it may be slow and points to "
            "p_value_by=\"satterthwaite\". R's emmeans package uses the same cut-off: above 3000 rows, it switches "
            "both methods off."
        ),
        use_when=(
            "You fitted a mixed model of numbers with few groups.",
            "The groups differ in size, or some rows are missing.",
            "You want tests that allow for how unsure the estimated variances are.",
            "The table has no more than a few thousand rows.",
        ),
        not_when=(
            "The table has many thousands of rows. Kenward-Roger is then slow; use p_value_by=\"satterthwaite\" "
            "(this chapter).",
            "The outcome is yes or no, or a count. Kenward-Roger is only for numbers; use outcome=\"yes or no\" or "
            "outcome=\"counts\" with grouped_by= (this chapter).",
            "The rows do not come in groups. Use table.explain without grouped_by= (chapter 8).",
        ),
        code=('underneath:table.explain p_value_by="kenward-roger"',),
        reading=(
            "The code fits the model of the previous entry to R's \"ChickWeight\": 50 chicks on 4 diets, 578 rows. "
            "Only the tests change. Chicks on diet 3 weighed 36.5 g more than chicks on diet 1 (95 % CI 17.5 to "
            "55.6). Say the diets truly did not differ. Then a gap this big or bigger would turn up in fewer than 1 study in "
            "1000 (p = 0.0004). The test of all four diets gives F = 6.27, with 3 and 45.5 degrees of freedom. The "
            "previous entry gave F = 6.28, with 3 and 46.0. So with 50 chicks the two methods nearly agree. Diet 2 "
            "gives a gap of 16.2 g (95 % CI -2.85 to 35.3). A gap this big or bigger would turn up in about 9 "
            "studies of 100 if there were truly no difference. So the data cannot tell. With fewer than 3000 "
            "rows, there is no note about speed. One caution: this model gives every diet the same growth rate. "
            "The diets also differ in how fast chicks grow. That needs Time : Diet in using= (chapter 8). So read "
            "36.5 g as an average gap in a simple model. In a report, write it like this. \"In a mixed model with "
            "one growth rate for all diets, chicks on diet 3 weighed 36.5 g more than on diet 1. The 95 % CI was "
            "17.5 to 55.6 (p = 0.0004, Kenward-Roger tests).\""
        ),
        references=("kenward1997", "luke2017", "halekoh2014", "emmeans"),
        terms=("Kenward-Roger method",),
        further=(
            "Say you weigh a parcel on a kitchen scale. You know the scale can be a little off. So you say the "
            "parcel weighs 2 kilos, give or take 50 grams.",
            "Now say you do not really know how good the scale is. You only guessed it from a few test weights. "
            "Then your give or take should be a little wider. Your guess about the scale may itself be off.",
            "A mixed model is in the same spot. It guesses how much the groups vary from the same data. With few "
            "groups, that guess is shaky.",
            "Kenward and Roger's method allows for the shaky guess. It adjusts the wobble of each effect, and then "
            "picks the degrees of freedom to fit. So the p-values stay closer to honest when there are few groups.",
            "With many groups the guess is good. Then the method changes little, as with the 50 chicks here.",
        ),
    ),
    Entry(
        keys=('table.explain grouped_by= with outcome="yes or no"', 'table.explain grouped_by= with outcome="counts"'),
        checklist=("M08",),
        title="Yes or no and counts in groups: generalised linear mixed models",
        question="Does each extra hour of study raise the odds of passing, when pupils of a school are alike?",
        idea=(
            "Chapter 10 explained yes or no outcomes with odds ratios, and counts with rate ratios. Pupils of one "
            "school are still alike. Add grouped_by= and the model gives each school its own starting level, on "
            "the log-odds or log scale. This is a generalised linear mixed model: a mixed model for yes or no, or "
            "count outcomes. simplydata runs it in R lme4. It uses the Laplace approximation: a quick way to work "
            "out the likelihood (chapter 2) of such a model. That likelihood has to average over every possible "
            "level of each group. Read each odds ratio as the effect for two pupils of the same school. It lies "
            "further from 1 than the effect averaged over all schools, because of how odds work. For the average over the "
            "whole population, use effects=\"for the whole population\" (a later entry). For counts, the rate "
            "ratio says how many times the expected count is multiplied. Both outcomes get a variance between "
            "schools, on their own scale. A variance of 0 is a singular fit. Then the data cannot tell the schools "
            "apart, and the model is the same as without grouped_by=. Rows with an empty cell are left out, and "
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
            "to 2.42). Say there were truly no link. Then an effect this big or bigger would turn up in fewer than 1 study in "
            "10,000. The variance between schools is 2.14 on the log-odds scale. The R squared is 0.324 from hours "
            "alone and 0.591 with the schools. So schools matter a lot for passing. The second model is about days "
            "absent. Each extra hour multiplies the expected number of days absent by 0.861 (95 % CI 0.828 to "
            "0.895). Pupils who study more miss fewer days. Here the variance between schools is 0. The note calls "
            "this a singular fit. So the data cannot tell the schools apart in days absent. There is no R squared for "
            "this model. In a report, write it like this. \"We fitted a logistic mixed model with a random "
            "intercept for school. Each extra hour of study multiplied the odds of passing by 1.94 (95 % CI 1.55 "
            "to 2.42; p < 0.0001).\""
        ),
        references=("breslow1993", "bolker2009", "bates2015", "nakagawa2013"),
        terms=("generalised linear mixed model", "Laplace approximation"),
        further=(
            "Some outcomes are yes or no, such as passing a test. Others are counts, such as days absent. Chapter 10 "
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
        question="I want the effect of hours of study on passing across all pupils, not within one school. How do "
                 "I allow for the schools?",
        idea=(
            "A mixed model gives subject-specific effects: the effect of a column within one group. Sometimes you "
            "want the population-average effect: the effect of a column averaged over all groups. "
            "effects=\"for the whole population\" gives it, with "
            "generalised estimating equations (GEE). GEE fits the same kind of model as chapter 8 or 10. But it "
            "weights the rows of a group by a working correlation. That is the pattern of likeness between rows "
            "of a group that GEE is told to assume. Then it uses cluster-robust errors (chapter 8) for the wobble. "
            "The default is exchangeable: every two rows of a group are equally alike. A wrong working correlation "
            "makes the effects less sharp, not wrong. That holds when there are many groups and the model of the "
            "average is right. A column that changes within a group, such as a dose over time, is an exception. "
            "Then a wrong working correlation can bias its effect, and \"independent\" is the safe choice. With "
            "fewer than about 40 groups, the robust errors tend to be too small. Below 20 they can be much too "
            "small, and simplydata warns. GEE has no likelihood, so there is no AIC or R squared. For plain "
            "numbers, both kinds of effect are the same. For counts, they agree when only the starting level "
            "varies. For yes or no outcomes, they differ. add_predicted_column with the same options adds the "
            "fitted values. Rows with an empty cell are left out."
        ),
        use_when=(
            "Rows come in groups, and you want the average effect over the whole population.",
            "There are many groups, say 40 or more.",
            "You care about the effects, not about how much the groups vary.",
        ),
        not_when=(
            "You want the effect within a typical group, or each group's own level. Use table.explain with "
            "grouped_by= alone (this chapter).",
            "There are few groups, say fewer than 40, and the outcome is a number. Use "
            "p_value_by=\"satterthwaite\" with grouped_by= (this chapter).",
            "Whether a value is empty may depend on earlier values of the outcome. GEE then gives biased effects; "
            "use table.explain with grouped_by= (this chapter).",
        ),
        code=("underneath:table.explain effects=", "underneath:table.add_predicted_column effects="),
        reading=(
            "Each extra hour of study multiplies the odds of passing by 1.64 (95 % CI 1.41 to 1.90). Say there "
            "were truly no link. Then an effect this big or bigger would turn up in fewer than 1 study in 10,000. The mixed "
            "model of entry 14 gave a larger odds ratio for the same data. The GEE odds ratio lies nearer 1, as "
            "expected. It averages over schools with high and low starting levels. The method line names the "
            "working correlation, \"exchangeable\". The next line gives it: 0.199 between two pupils of a "
            "school. The note warns that 12 schools are too few. The robust errors may be too small, so the interval "
            "may be too narrow. Read it with care. Hours change from pupil to pupil within a school. So run the "
            "model again with within_groups=\"independent\" and compare: here that gives 1.65 (95 % CI 1.42 to "
            "1.92), nearly the same. GEE gives no AIC, BIC or R squared. The last line "
            "comes from add_predicted_column, run on a model of marks. It adds a column \"predicted marks\" with "
            "the fitted value of each pupil. In a report, write it like this. \"Across the population of pupils, "
            "each extra hour of study multiplied the odds of passing by 1.64. This used GEE with an exchangeable "
            "working correlation and cluster-robust errors. With only 12 schools, the interval (1.41 to 1.90) may "
            "be too narrow.\""
        ),
        references=("liang1986", "zeger1988", "hubbard2010", "mancl2001"),
        terms=("subject-specific effect", "population-average effect", "GEE", "working correlation",
               "exchangeable"),
        further=(
            "There are two ways to ask about an effect. One asks about a single school. The other asks about all "
            "pupils "
            "of the country at once.",
            "For marks, the two answers are the same. For yes or no outcomes, they differ. The effect inside one "
            "school is stronger than the effect over all schools mixed together.",
            "GEE answers the second question. It fits a plain model, weighted for how alike pupils of a school are. "
            "Then it fixes how sure it is, from how the answers of each school move together.",
            "It also needs a guess of how alike rows of a group are. A wrong guess does not spoil the effects, as "
            "long as there are many groups and the model of the average is right. It only makes them less "
            "sharp.",
            "With few groups, GEE is too sure of itself. Its intervals are then too narrow.",
        ),
    ),
    Entry(
        keys=('table.explain grouped_by= a list with effects="for the whole population"',
              'table.explain within_groups="in time order"', 'table.explain within_groups="each pair its own"',
              'table.explain within_groups="by gap in time"'),
        checklist=(),
        title="How alike rows of a group are: working correlations in GEE, including AR(1)",
        question="My rows are classes inside schools, or visits in time order. Which working correlation should "
                 "GEE assume?",
        idea=(
            "GEE needs a working correlation. within_groups= chooses it. \"alike\" is the default, exchangeable. "
            "\"independent\" assumes no likeness, and lets the robust errors do all the work. \"in time order\" is "
            "AR(1), short for autoregressive of order 1. Rows next to each other are most alike, and the likeness fades with each step apart. It suits "
            "visits in time order. \"by gap in time\" gives each gap, up to rows_back= rows, its own "
            "correlation, and none beyond. \"each pair its own\" is unstructured: every pair of positions in a "
            "group gets its own correlation. That needs many groups and the same positions in each. These last "
            "three read the rows of each group in table order. So the table must be sorted in time within each "
            "group. With grouped_by= a list, GEE allows for groups inside groups, such as classes in schools. A "
            "good working correlation gives sharper effects. A poor one still gives fair effects when there are "
            "many groups and the model of the average is right. With a column that changes within a group, "
            "\"independent\" is the safest choice. A mixed model with AR(1) rows is in the next entry."
        ),
        use_when=(
            "You fit GEE and know something about how rows of a group are linked.",
            "Rows of a group are visits in time order: use \"in time order\" or \"by gap in time\".",
            "Rows sit in groups inside groups: give grouped_by= a list.",
            "There are many groups, say 40 or more.",
        ),
        not_when=(
            "The rows of a group have no order, such as pupils of a school. Use the default within_groups=\"alike\" "
            "(this chapter).",
            "There are few groups, or few rows in each. Use within_groups=\"alike\" or \"independent\" (this "
            "chapter).",
            "You want each group's own level, with AR(1) rows. Use neighbours_alike_in_order_of= with grouped_by= "
            "(this chapter).",
        ),
        code=('underneath:table.explain grouped_by= a list with effects="for the whole population"',
              'underneath:table.explain within_groups="in time order"',
              'underneath:table.explain within_groups="each pair its own"',
              'underneath:table.explain within_groups="by gap in time"'),
        reading=(
            "The first model allows for classes inside schools. Each extra hour goes with 2.78 more marks (95 % CI "
            "2.42 to 3.14). The working variances are 26.5 between schools, 4.29 between classes of a school, and "
            "46.0 within. The note warns that 12 schools are too few for robust errors. The next three models use "
            "the pain scores of 200 patients at weeks 0, 4 and 8. gather_into_rows makes one row per patient and "
            "week. sort_by puts the weeks of each patient in time order. The AR(1) model gives a working "
            "correlation of 0.784 between neighbouring weeks. The unstructured model gives one for each pair of "
            "weeks: 0.732, 0.681 and 0.733. The model by gap in time gives 0.732 for weeks next to each other, "
            "and 0 further apart. All three give the same effects. Pain is 2.01 lower at week 8 than at week 0 "
            "(95 % CI -2.21 to -1.81). They agree because each patient has all three weeks, and the model has "
            "one effect per week. With missing weeks or a number column, the choice would matter more, and "
            "\"independent\" would be the safe one. In a "
            "report, write it like this. \"Across the population of patients, pain was 2.01 lower at week 8 than "
            "at week 0 (95 % CI -2.21 to -1.81). This used GEE with an AR(1) working correlation and "
            "cluster-robust errors.\""
        ),
        references=("liang1986", "zeger1988", "pepe1994", "pinheiro2000"),
        terms=("AR(1)", "unstructured"),
        further=(
            "Think of a patient seen every month. Her blood pressure this month is close to last month's. It is "
            "less close to the value of a year ago.",
            "A working correlation is GEE's picture of this. The simplest picture says every two visits are just as "
            "alike. Another says the likeness fades as visits grow further apart.",
            "The picture only has to be roughly right. With many patients and a right model of the average, GEE "
            "still gives fair effects. A better picture makes them sharper.",
            "Some pictures need the visits in the right order. Sort the table by time within each patient before "
            "you use them.",
        ),
    ),
    # ---------------------------------------------------------------- book gaps: F12 (AR(1) inside a mixed model)
    Entry(
        keys=('table.explain neighbours_alike_in_order_of= with grouped_by=',),
        checklist=("M13",),
        title="Neighbours in time inside each group: a mixed model with AR(1) rows",
        question="Each person is measured every day. Are rows next in time more alike than the mixed model "
                 "assumes?",
        idea=(
            "A mixed model with grouped_by= assumes that all rows of a group are equally alike. Rows measured "
            "one day apart are often more alike than rows a week apart. neighbours_alike_in_order_of= with "
            "grouped_by= adds AR(1) rows inside each group. Neighbours in that order are most alike, and the "
            "likeness fades with each step apart. The model comes from R nlme, with corAR1 when the steps are "
            "evenly spaced. With uneven gaps, simplydata uses corCAR1, which allows for the size of each gap. The "
            "printout gives the correlation of neighbours. It also compares the model with the same mixed model "
            "without AR(1), by AIC and a likelihood-ratio test. The rows of each group must have a value in the "
            "order column. This entry is the mixed-model cousin of GEE with \"in time order\" in the previous entry. "
            "GEE answers for the whole population; this model also gives each group its own level."
        ),
        use_when=(
            "Rows come in groups, and each group is measured several times in order, such as days or visits.",
            "Rows close in time may be more alike than rows far apart.",
            "You want each group's own level, as in a mixed model.",
        ),
        not_when=(
            "There are no groups, only one series. Use neighbours_alike_in_order_of= without grouped_by= "
            "(chapter 8).",
            "You want effects for the whole population. Use within_groups=\"in time order\" with "
            "effects=\"for the whole population\" (this chapter).",
            "The outcome is yes or no, or counts. nlme fits numbers only; use GEE with within_groups=\"in time "
            "order\" (this chapter).",
        ),
        code=("case:table.explain|sleepstudy, as the book reads it from R: reaction times of 18 people over 10 "
              "days, a random intercept for each person and AR(1) inside each person",),
        reading=(
            "The code reads \"sleepstudy\" from R's lme4: the reaction times of 18 people kept short of sleep, "
            "on each of 10 days. That makes 180 rows. Each extra day goes with 10.5 milliseconds more reaction "
            "time (95 % CI 7.81 to 13.1). The starting levels of the people spread by 31.7, and what is left over "
            "by 37.6. Neighbouring days of one person have a correlation of 0.653 (95 % CI 0.434 to 0.799). "
            "Days two steps apart are less alike. The model with AR(1) has an AIC of 1746, against 1794 without "
            "it. The likelihood-ratio test gives chi-square = 50.3 with 1 degree of freedom. If neighbours were "
            "truly not alike, a gap this big or bigger would turn up in fewer than 1 study in 10,000. Take care: each "
            "person may also have their own slope (this chapter). A missed slope can look like alike neighbours. "
            "In a report, write: \"A mixed model with AR(1) rows gave a neighbour correlation of 0.653 (95 % CI "
            "0.434 to 0.799).\""
        ),
        references=("pinheiro2000",),
        terms=(),
        further=(
            "Measure a tired person's reaction time every day. Today's value is close to yesterday's. It is less "
            "close to the value of a week ago.",
            "A plain mixed model treats all days of a person as equally alike. That is not quite true, so its "
            "intervals can be off.",
            "AR(1) says that likeness fades with each step apart. The model learns how fast it fades.",
            "A strong likeness of neighbours can also mean the model misses a curve. Draw the values over time "
            "before you trust it.",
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
            "Chapter 10 explained them with an ordered model and odds ratios. Students of one programme may be "
            "alike. With effects=\"for the whole population\" and grouped_by=, explain() fits an ordinal GEE: GEE "
            "for ordered outcomes. Each odds ratio says how much the odds of a higher rating change. It is the same "
            "at every cut-point between the groups. By default, simplydata links the rows of a group by one global "
            "odds ratio. It says how much more likely two students of a programme are to fall on the same side of "
            "a cut-point. A value of 1 means no link. statsmodels' own default is independence. It reads the rows in table order, so the row order matters a little. "
            "within_groups=\"independent\" leaves out the link and lets the robust errors do the work. Sometimes "
            "statsmodels has to adjust the working correlation to fit it. The effects can then move a long way. "
            "simplydata says so in a note. Compare with within_groups=\"independent\" when you see it. Ordinal "
            "GEE has the same need for many groups as all GEE. The example has only 3 programmes, far too few. It "
            "shows the options, and the warnings that too few groups bring. Nominal GEE, for groups with no order, is not in "
            "simplydata yet."
        ),
        use_when=(
            "The outcome is ordered groups, such as a rating scale.",
            "Rows come in groups, and you want effects over the whole population.",
            "There are many groups, say 40 or more.",
        ),
        not_when=(
            "There are few groups, say fewer than 40. Put the group column in using= of table.explain "
            "with outcome=\"ordered groups\" (chapter 10).",
            "The groups of the outcome have no order. Nominal GEE is not in simplydata yet; use "
            "outcome=\"groups\" of table.explain (chapter 10).",
            "The outcome is yes or no. Use outcome=\"yes or no\" with effects=\"for the whole population\" (this "
            "chapter).",
        ),
        code=('underneath:table.explain outcome="ordered groups" with grouped_by=',
              'underneath:table.explain outcome="ordered groups" with within_groups="independent"'),
        reading=(
            "The first model links the students of a programme by a global odds ratio of 0.903. Below 1, students "
            "of a programme are, if anything, a little less alike than chance. It says students "
            "who disagree that they would recommend the course have odds of a higher rating 0.0869 times those who "
            "agree. Then comes a note. statsmodels had to adjust the working correlation of some programmes. The "
            "note says to compare with the second model, and the gap is large. With within_groups=\"independent\", "
            "the same odds ratio is 0.765 (95 % CI 0.252 to 2.32). A gap this big or bigger would turn up in about "
            "64 studies of 100 if there were truly no difference. None of the four odds ratios is clear there. So "
            "the strong effect of the first model most likely comes from the adjustment, not from the data. Both models also "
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
            "With very few groups, GEE cannot judge how much its effects wobble. Then its intervals mean little, "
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
            "period is in because values can drift from the first turn to the second, whatever the tablet. That "
            "drift is a period effect. The "
            "answer is the ratio of the geometric means (chapter 1), test over reference. same_within= gives the "
            "limits for bioequivalence: the two tablets give drug levels close enough to count as the same. The "
            "usual limits are 80 % to 125 %. The 90 % interval must lie inside them. It is 90 %, not 95 %, because "
            "it stands for two one-sided tests at 5 % each (chapter 14). Carry-over is an effect of the "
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
            "The first line counts 18 people, 9 in each sequence. The values are the AUC: the area under the curve "
            "of drug level over time, a measure of total exposure. The test tablet gives a drug level 94.74 % of the "
            "reference level, as a ratio of geometric means. The 90 % interval runs from 88.18 % to 101.80 %. The "
            "within-subject CV is 12.39 %. That is how much one person's level varies from one period to the next. "
            "The next line checks the limits. The interval lies inside 80.00 % to 125.00 %. So the two made-up "
            "tablets count as bioequivalent. The method line names the model and the limits. The last line says why "
            "simplydata does not test for carry-over first. In a report, write it like this. \"This was a 2 x "
            "2 crossover trial of 18 volunteers. The test tablet gave 94.74 % of the reference tablet's drug "
            "level (90 % CI 88.18 % to 101.80 %). This lies within the limits of 80.00 % to 125.00 %, so the two are "
            "bioequivalent. The within-subject CV was 12.39 %.\""
        ),
        references=("senn2002", "ema2010", "freeman1989"),
        terms=("crossover trial", "washout", "period effect", "bioequivalence", "carry-over", "within-subject CV"),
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
        question="Each of 6 rats gave 6 liver readings, and the rats got 3 treatments. Do the treatments change the "
                 "average "
                 "glycogen?",
        idea=(
            "Three treatments were each given to two rats: a control, compound 217, and compound 217 with sugar. "
            "From each rat came six readings: three pieces of liver, each "
            "measured twice. Here the six readings of a rat are treated alike. The data are a classic example of "
            "Sokal and Rohlf. That makes 36 rows, but only 6 rats. The treatment was given to rats, not to readings. "
            "So the treatments must be compared by how much the rats differ, not the readings. Treating the 36 "
            "readings as "
            "independent is pseudoreplication: counting "
            "repeated samples from one unit as if they were separate units. It makes p-values far too small. "
            "compare_averages_of with grouped_by=\"rat\" gives a nested ANOVA. It tests the treatments against the "
            "differences between rats, as R aov() does with an error term. With only 6 rats, there are only 3 "
            "degrees of freedom left for that test. The printout also splits the variance into a part between "
            "rats and a part within a rat. These come from a mixed model, as R lme4 fits it. The classical table "
            "needs the same number of readings from each unit. With unequal numbers, use a mixed model instead. A "
            "unit with no readings drops out, and row order does not matter."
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
            "The first line counts 36 rows from 6 rats in 3 treatments. It says the treatment is tested against the "
            "rats, "
            "not the rows. The average glycogen is 140 in the control group, 151 with compound 217 and 135 with "
            "compound 217 and sugar. The test gives F = 2.93 with 2 and 3 degrees of freedom. A gap this big or "
            "bigger would "
            "turn up in about 20 studies of 100 if there were truly no difference. With only 6 rats, the test has "
            "little power. So this is no proof that the treatments are alike. The variance between rats is 38.9, and "
            "within a rat 32.5. So about 54 % of the leftover differences lies between rats. The readings of a rat "
            "are much alike. Counting them as 36 separate rats would make the p-value far too small. In a report, write it like this. \"Average "
            "liver glycogen was 151 with compound 217, against 140 in the control group. A nested ANOVA with rats as "
            "units gave F = 2.93 (df 2 and 3, p = 0.197). This is no clear sign of a difference.\""
        ),
        references=("hurlbert1984", "sokal1995", "bates2015"),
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
