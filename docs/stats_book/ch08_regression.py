"""Chapter 8 of "Statistics with simplydata": multiple regression, ANOVA tables and multiple imputation.

One Entry per method (docs/stats_book/plan.py says what an entry holds). The code of each entry is taken by key from
an example that a test already runs; the text is written for this book (CC BY 4.0, docs/stats_book/LICENSE).
"""

from __future__ import annotations

from stats_book.plan import Entry

ENTRIES = [
    # ---------------------------------------------------------------- one outcome, several columns
    Entry(
        keys=("table.explain", "table.explain using="),
        checklist=("J02", "S09"),
        title="Several columns at once: multiple regression",
        question="How does a column of numbers change with several other columns, each with the others held fixed?",
        idea=(
            "Take the 180 pupils of the practice table \"school\". Each pupil has a mark and hours of study. Each "
            "also has breakfast or not, and a class: blue, green or red. Chapter 7 fitted a line from one column. "
            "But pupils who eat breakfast may also study more. A line from breakfast alone would then mix the two. "
            "Multiple regression puts all the columns in one model. Each effect is then the change in marks that "
            "goes with that column, with the other columns held fixed. For hours, it is the change for one more "
            "hour, among pupils with the same breakfast and the same class. A group column becomes steps from a "
            "baseline group. simplydata takes the first group in sorted order as the baseline, here blue. Green "
            "and red each get their own step up or down from blue. Holding a column fixed is how a model allows "
            "for a confounder (chapter 6). But it only allows for the columns you put in. So an effect is still a "
            "link, not a proof of cause. Choose the columns before you look at the answers, from what you know "
            "about the subject."
        ),
        use_when=(
            "The outcome is a number, such as a mark or a weight.",
            "You want the link of each column with the outcome, with the others held fixed.",
            "You want to allow for a confounder that you have measured.",
            "Each row is a different person or thing, and the rows do not come in groups that are alike.",
        ),
        not_when=(
            "The outcome is yes or no, a count or a share. Use outcome= on table.explain (chapter 10).",
            "The rows come in groups, such as pupils in schools, and you want the typical group. Use grouped_by= "
            "(chapter 12).",
            "There is only one column to explain from. Use table.fit_line (chapter 7).",
            "You want the data to choose the columns. Use table.find_columns_that_predict (chapter 9), and say so "
            "in the report.",
            "You want to check what the model takes for granted. Use table.check_model_of (chapter 9).",
        ),
        code=("underneath:table.explain using=",),
        reading=(
            "The answer has one line for each effect. Each extra hour of study goes with 2.85 more marks (95 % CI "
            "2.33 to 3.37). That holds among pupils with the same breakfast and class. If hours truly made no "
            "difference, an effect this big or bigger would turn up in fewer than 1 study in 10,000 (p < 0.0001). "
            "Pupils who eat breakfast score 2.85 marks higher (95 % CI 0.182 to 5.53, p = 0.036). By chance, this "
            "is the same number as for hours. Green scores 3.15 higher than blue (p = 0.049), and red 1.45 higher "
            "(p = 0.356). Green against blue is only one of three pairs. The line for class as a whole asks once "
            "if the classes differ at all. Its F test gives p = 0.143. So there is no clear sign that class "
            "matters. R squared is 0.417 (chapter 7): the model explains about 42 % of the differences "
            "in marks. The adjusted R squared, 0.403, takes a little off for each column. The pupils come from 12 "
            "schools, which differ a lot. This model leaves them out. Cluster-robust errors, later in this chapter, "
            "allow for them in the intervals. But 12 schools are few, so grouped_by= (chapter 12) is better. In a "
            "report, write: \"Holding "
            "breakfast and class fixed, each hour of study went with 2.85 more marks (95 % CI 2.33 to 3.37, "
            "p < 0.0001).\""
        ),
        references=("harrell2015",),
        terms=("multiple regression", "baseline group", "adjusted R squared"),
        further=(
            "Think of two pupils who differ in only one way. Both eat breakfast. Both are in the blue class. One "
            "studies an hour more than the other. How much higher is that pupil's mark, on the whole? That is the "
            "effect of one hour, with the others held fixed.",
            "In real data, no two pupils match so neatly. The model does the matching for you. It finds the one "
            "set of effects that fits all the pupils best at once.",
            "Why not look at breakfast alone? Say pupils who eat breakfast also study more. Then they score "
            "higher for two reasons. A plain comparison mixes both. The model splits the gap into a part for "
            "hours and a part for breakfast.",
            "The model can only hold fixed what is in the table. Something not measured, such as how keen a pupil "
            "is, can still hide behind an effect.",
        ),
    ),
    Entry(
        keys=('table.explain show="standardised effects"',),
        checklist=("F07",),
        title="Effects on one scale: standardised effects",
        question="How can effects of columns with different units be put on one scale?",
        idea=(
            "An hour of study and a year of age are different units. Their effects cannot be set side by side "
            "directly. One way out is to turn every number column into z-scores first (chapter 1). Then a step of 1 "
            "is one standard deviation. A standardised effect says how many standard deviations the outcome moves "
            "for one standard deviation more of the column. For a group column, such as breakfast, it is the gap "
            "between the groups, in standard deviations of the outcome. simplydata fits the model again on z-scores. "
            "The output names the R code that does the same. The numbers depend on the spread of this sample. A "
            "sample with a wider range of hours gives a bigger standardised effect for the same link. So they do not "
            "say how important a column is. They cannot be compared across studies with different spreads either. "
            "Use them to describe one study, next to the effects in their own units."
        ),
        use_when=(
            "Readers in your field expect effects in standard deviations.",
            "The columns have no plain unit, such as scores on a scale.",
            "You also give the effects in their own units.",
        ),
        not_when=(
            "You want to say which column matters most. No single number does that. Give the effects in their "
            "own units with table.explain (this chapter).",
            "You compare studies whose samples differ in spread. Give the effects in their own units with "
            "table.explain (this chapter).",
            "You want the size of a gap between two groups only. Use table.compare_averages_of, which gives "
            "Cohen's d (chapter 4).",
        ),
        code=('underneath:table.explain show="standardised effects"',),
        reading=(
            "This model has hours and breakfast. Each standard deviation more hours goes with 0.618 standard "
            "deviations more marks (95 % CI 0.503 to 0.733). If hours truly made no difference, an effect this big "
            "or bigger would turn up in fewer than 1 study in 10,000 (p < 0.0001). Pupils who eat breakfast score "
            "0.288 standard deviations higher (95 % CI 0.0503 to 0.526). If breakfast truly made no difference, a "
            "gap this big or bigger would turn up in about 2 studies of 100 (p = 0.018). A line near the end gives "
            "one standard deviation in these rows: 2.44 hours and 11.1 marks. These turn the effects back into "
            "units. R squared is 0.403. The same model on the columns' own scale gives the same R squared: z-scores "
            "do not change the fit. The last note warns that standardised effects do not measure importance. So in a "
            "report, give the effects in their own units too, from table.explain without show=. In a report, write: "
            "\"Each 2.44 hours more study went with 0.62 standard deviations more marks (95 % CI 0.50 to 0.73).\""
        ),
        references=("greenland1986", "gelman2008"),
        terms=("standardised effect",),
        further=(
            "Marks are counted in points. Study time is counted in hours. You cannot say if one point is more than "
            "one hour. They are different things.",
            "A z-score puts them on the same ruler. It says how far a value is from the average of its column, "
            "counted in standard deviations. A mark 1 standard deviation above the average is a good mark for this "
            "group. Study time 1 standard deviation above the average is a lot of study for this group.",
            "Now the model can say: one step up the hours ruler goes with so many steps up the marks ruler.",
            "But the ruler comes from this group of pupils. In a group where study time varies more, one step "
            "is longer. Then the same link gives a bigger number. That is why the number is not a measure of "
            "how much a column matters.",
        ),
    ),
    # ---------------------------------------------------------------- interactions and ANOVA tables
    Entry(
        keys=("draw_interaction_lines", "table.find_model_averages_of within_each_group_in="),
        checklist=("J03", "N12", "N13"),
        title="When one effect depends on another: interactions",
        question="Does the effect of one column change with the value of another column?",
        idea=(
            "Does breakfast help every class the same? Perhaps it helps blue a lot and red not at all. Then the "
            "effect of breakfast depends on class. That is an interaction. A picture comes first. "
            "draw_interaction_lines draws the average mark of each class, with one line for each breakfast group. "
            "Parallel lines mean the same breakfast gap in every class. Lines that spread apart or cross mean the "
            "gap changes. Do not judge it by eye, though. In small samples the lines wobble a lot by chance. In "
            "using=, \"class * breakfast\" asks for both columns and their interaction. The interaction test asks "
            "if the gaps differ more than chance would make them. If the gaps clearly differ, there is no single "
            "effect. Report it group by group instead: these are the simple effects. find_model_averages_of with "
            "within_each_group_in= gives them, with the interaction test first. The example looks at class within "
            "each breakfast group. The question is the same either way round. An interaction also changes how "
            "the other effects read. In a model with \"class * breakfast\", the effect of breakfast holds only in "
            "the baseline class. simplydata prints a note that says so."
        ),
        use_when=(
            "You expect, before looking, that one effect may differ between groups.",
            "Two group columns describe each row, such as class and breakfast.",
            "You want a picture of the group averages to go with the test.",
            "You report the effect within each group when the effects differ.",
        ),
        not_when=(
            "You look for an interaction only because one group had a small p-value and another did not. Test "
            "the interaction itself with within_each_group_in= (this chapter).",
            "You want one test for each column, not the averages. Use table_of_tests= on table.explain (this "
            "chapter).",
            "The rows are the same pupils measured again, such as before and after. Use grouped_by= "
            "(chapter 12).",
            "One of the two columns holds numbers. Use \"hours * breakfast\" in using= on table.explain (this "
            "chapter), with over_range_of= for the picture.",
        ),
        code=("help:draw_interaction_lines", "underneath:table.find_model_averages_of within_each_group_in="),
        reading=(
            "The chart has one line for each breakfast group, with the classes in the order red, blue, green. "
            "Without breakfast, the averages are 48.4 for red, 44.0 for blue and 46.4 for green. With breakfast, "
            "they are 47.6, 49.8 and 51.2. So the lines cross near red. The error bars are long and overlap a lot. "
            "The printed line under the chart warns not to judge this by eye. The interaction test gives F = 1.48, "
            "with 2 and 174 degrees of freedom. Say the effect of class were truly the same with and without "
            "breakfast. This is the same question turned round. Then gaps this big or bigger would turn up in about "
            "23 studies of 100 (p = 0.230). So there "
            "is no clear sign of an interaction. That does not show that there is none: the data cannot tell. Within "
            "each breakfast group, the classes do not clearly differ either (p = 0.369 and p = 0.371). The pairs "
            "below come with Tukey's adjustment (chapter 5). The last line keeps the row of the interaction test as "
            "a table. In a report, write: \"There was no clear sign that the effect of class depended on breakfast "
            "(F = 1.48, df = 2 and 174, p = 0.23).\""
        ),
        references=("brambor2006", "gelman2006"),
        terms=("interaction", "interaction lines", "simple effect"),
        further=(
            "Picture two lines on a chart. One shows pupils who eat breakfast. The other shows pupils who do not. "
            "Each line goes through the average mark of each class.",
            "If breakfast adds the same few marks in every class, the two lines run side by side. The gap "
            "between them is the same everywhere.",
            "If breakfast helps in one class but not in another, the gap grows or shrinks. The lines may even "
            "cross. Then you cannot give one number for what breakfast does. You have to say it class by class.",
            "Lines drawn from a sample never run quite side by side. Small groups make them wobble. The test "
            "asks if the gaps differ by more than such wobble. Only then is it worth telling the story class by "
            "class.",
        ),
    ),
    Entry(
        keys=("table.explain table_of_tests=",),
        checklist=("N02", "N03", "F06", "N08"),
        title="One test for each column: ANOVA tables of type 2 and type 3",
        question="Does each column of a model matter, tested as a whole?",
        idea=(
            "A model with class and breakfast has several lines for class: one for each step from blue. "
            "table_of_tests= adds one test for each column as a whole. With two group columns, this is called a "
            "two-way ANOVA table. When "
            "every class has the same number of pupils with and without breakfast, the data are balanced. Then "
            "all ways of testing agree. In real data the numbers are unequal. Then the order of testing matters, "
            "and there are three common kinds of table. \"in order\" tests each column after the ones before it "
            "in using=, as R anova() does. \"type 2\" tests each column after the others, but not after its own "
            "interactions, as R car::Anova() does by default. \"type 3\" tests each column after everything, "
            "interactions too. It needs each group to be compared with the average of all groups, not with the "
            "baseline group. This is called sum-to-zero coding, and simplydata sets it for you. Many statisticians "
            "prefer type 2 when the interaction is small. SPSS and SAS give type 3 by default. Whichever you use, "
            "choose it before you look, and name it. Take a model with an interaction. Its type 3 test of a column "
            "is about the column's effect averaged "
            "over the other groups. A block design, such as fields in a farm trial, is the same model. Put the "
            "block column in using= with the treatment."
        ),
        use_when=(
            "You want one test for each column of a model, as in an ANOVA table.",
            "Two group columns or more describe each row.",
            "The groups have unequal numbers of rows, and you choose the type before you look.",
            "Each row is a different person or thing, or a plot in a block.",
        ),
        not_when=(
            "There is only one group column. Use test_method=\"anova\" on table.compare_averages_of (chapter 5).",
            "The spread differs a lot between groups. Use robust_errors=True on table.explain (this chapter).",
            "The rows are the same pupils measured again. Use grouped_by= on table.explain (chapter 12).",
            "You want the averages of the groups and their pairs. Use table.find_model_averages_of (this chapter).",
        ),
        code=("underneath:table.explain table_of_tests=",),
        reading=(
            "The code fits the same model twice, with a type 2 and a type 3 table. Each table ends its printout. In "
            "the type 2 table, class gives F = 0.517, with 2 and 174 degrees of freedom (p = 0.597). Breakfast gives "
            "F = 3.26 (p = 0.073), and the interaction F = 1.48 (p = 0.230). If breakfast truly made no difference, "
            "an F this big or bigger would turn up in about 7 studies of 100. So there is no clear sign that "
            "breakfast matters, in this model. It leaves out hours, so it differs from the first entry. In the type "
            "3 table, class gives F = 0.379 (p = 0.685), and breakfast "
            "F = 3.53 (p = 0.062). The numbers differ because the groups are unequal. The interaction is the same in "
            "both, as it should be. Each test also gives a partial eta-squared (chapter 5). In the type 2 table it "
            "is 0.00591 for class and 0.0184 for breakfast: small shares. Above the tables, a note says where each "
            "effect of the model holds. Name the type. In a report, write: \"With type 2 tests, there "
            "was no clear sign of an effect of class (F = 0.52, df = 2 and 174, p = 0.60).\""
        ),
        references=("langsrud2003", "yates1934unequal"),
        terms=("ANOVA table", "balanced", "type 2 test", "type 3 test", "sum-to-zero coding", "block"),
        further=(
            "An ANOVA table splits the differences between pupils into parts. One part goes with class. One part "
            "goes with breakfast. What is left over is the spread inside the groups.",
            "Each test asks if a part is bigger than the left-over spread would make it by chance.",
            "With equal groups, the parts do not overlap, and the split is clear. With unequal groups, class and "
            "breakfast share some of the differences. Who gets the shared part? Each type of table answers that "
            "in its own way.",
            "In order: the first column takes the shared part. Type 2: no column takes it, but an interaction "
            "waits until its columns are in. Type 3: no column takes it, and each column is tested after the "
            "interactions too.",
            "None of them is wrong. They answer different questions. So choose one before you look, and name it "
            "in the report.",
        ),
    ),
    Entry(
        keys=("table.find_model_averages_of",),
        checklist=("N04", "N11", "G12"),
        title="Group averages with other columns held fixed: model averages and ANCOVA",
        question="What is the average of each group once another column is held at the same value?",
        idea=(
            "The classes may differ in how much their pupils study. Then their plain averages mix class and "
            "study time. find_model_averages_of fits a model first, here marks from hours and class. Then it "
            "asks what the average mark of each class would be, at the same hours for all. simplydata holds a "
            "number column at its average. If the model has another group column, each of its groups counts the "
            "same. These are model "
            "averages, also called estimated marginal means. Comparing groups this way, with a number column held "
            "fixed, is the analysis of covariance, ANCOVA for short. Every pair of groups is then compared, with "
            "Tukey's adjustment (chapter 5). The numbers come from R's emmeans package. ANCOVA takes for granted "
            "that hours has the same slope in every class. Check that first: \"hours * class\" in using= on "
            "table.explain tests it. With a group column inside an interaction, simplydata prints a note. The "
            "average of a group then depends on the other group, and within_each_group_in= gives the pairs "
            "within each group."
        ),
        use_when=(
            "You compare the averages of groups, with a number column held fixed.",
            "The groups differ in that number column, such as study time.",
            "The slope of the number column is about the same in every group.",
            "You want each pair of groups compared, with an adjustment for many pairs.",
        ),
        not_when=(
            "There is no other column to hold fixed. Use table.compare_each_pair_of (chapter 5).",
            "The slope of the number column differs between groups. Report the slopes within each group, with "
            "\"hours * class\" in using= on table.explain (this chapter).",
            "You compare each group with a control group only. Use comparing=\"each with the first\" (this "
            "chapter).",
            "The groups were not formed at random and you want a cause. Use table.compare_balanced_groups_of "
            "(chapter 20), and still be careful.",
        ),
        code=("underneath:table.find_model_averages_of",),
        reading=(
            "The first line says that hours is held at its average, 5.00. At that value, blue averages 46.8 marks "
            "(95 % CI 44.6 to 49.0). Green averages 50.4 (95 % CI 48.2 to 52.6), and red 48.2 (95 % CI 46.0 to "
            "50.4). Then each pair is compared. Blue minus green is -3.58 marks (95 % CI -7.34 to 0.176). Say the "
            "classes truly did not differ. Then a gap this big or bigger would turn up among the three pairs in "
            "about 1 study in 15 (Tukey-adjusted p = 0.065). The other pairs give p = 0.667 and p = 0.344. So "
            "there is no clear sign that any two classes differ, with hours held fixed. The intervals of the pairs "
            "allow for making three comparisons. The method line names the R code: the model, then emmeans and "
            "pairs(). In a report, write: \"With study hours held at 5.0, the model averages were 46.8 (blue), 50.4 "
            "(green) and 48.2 (red) marks. No pair differed clearly (Tukey-adjusted p from 0.065 to 0.67).\""
        ),
        references=("searle1980", "emmeans", "kramer1956"),
        terms=("model average", "ANCOVA"),
        further=(
            "Say the green class happens to study more than the others. Then green pupils may score higher just "
            "because of the extra study. The plain average of green mixes two things.",
            "A model average asks a fairer question. What would each class score if every pupil studied the same "
            "number of hours? The model knows how marks change with hours. So it can slide each class to the same "
            "hours and read off its mark.",
            "This only works if hours adds marks at the same rate in every class. If one class gains much more "
            "from each hour, there is no single fair answer. It depends on how many hours you choose.",
            "A model average is not a value anyone measured. It is what the model expects at the values you hold "
            "fixed. So say which values those are.",
        ),
    ),
    Entry(
        keys=('table.find_model_averages_of comparing="each with the first"',),
        checklist=("N10",),
        title="Each group against one: model averages compared with a control",
        question="Does each group differ from one chosen group, once other columns are held fixed?",
        idea=(
            "Sometimes one group is special. It may be the control group of a trial, or the usual way of doing "
            "things. Then you only care how each other group differs from it. comparing=\"each with the first\" "
            "compares each group with the first one. That makes fewer comparisons than all pairs, so each one "
            "needs less adjustment. The adjustment is a close approximation to Dunnett's (chapter 5), the one that "
            "R's emmeans package uses. The first group is the first in sorted order. in_order= puts another group "
            "first. "
            "The same option offers other planned comparisons, which textbooks call contrasts. \"each with the "
            "next\" compares neighbours in order. \"each with the average\" compares each group with the average "
            "of all. \"trend\" tests a straight-line trend across ordered groups. Choose the comparison before "
            "you see the data. Choosing it after, from the gaps you see, makes small p-values too easy."
        ),
        use_when=(
            "One group is a control, and the others are compared with it.",
            "You chose the comparisons before you looked at the data.",
            "Another column, such as study time, is held fixed in a model.",
        ),
        not_when=(
            "Every pair matters. Use table.find_model_averages_of with its default (this chapter).",
            "There is no other column to hold fixed. Use against= on table.compare_each_pair_of (chapter 5).",
            "The groups are ordered and you want to know if they rise or fall. Use comparing=\"trend\" (this "
            "chapter).",
        ),
        code=('underneath:table.find_model_averages_of comparing="each with the first"',),
        reading=(
            "The model averages are the same as before: blue 46.8, green 50.4 and red 48.2. Then each class is "
            "compared with blue, the first in sorted order. Green minus blue is 3.58 marks (95 % CI 0.0200 to 7.14). "
            "Say the classes truly did not differ. Then a gap this big or bigger would turn up among the two "
            "comparisons in about 5 studies of 100 (adjusted p = 0.048). Red minus blue is 1.36 (95 % CI -2.19 to "
            "4.92, adjusted p = 0.597). The output says how to put another group first. The last part keeps the row "
            "of green minus blue as a table. Compare this with the previous entry. There, the same pair was one of "
            "three comparisons, and its p was above 0.05. Fewer comparisons give a smaller p for the same gap. That "
            "is why the "
            "choice must come before the data. In a report, write: \"With hours held fixed, green scored 3.58 marks "
            "more than blue (95 % CI 0.02 to 7.14, Dunnett-adjusted p = 0.048).\""
        ),
        references=("dunnett1955", "emmeans"),
        terms=("contrast",),
        further=(
            "A trial may test two new teaching plans against the old one. Nobody cares much how the two new plans "
            "compare with each other. The question is if each new plan beats the old one.",
            "So you make two comparisons, not three. Each comparison is a small risk of a false alarm. Fewer "
            "comparisons mean less risk to pay for. The test can then be a little less strict with each one.",
            "This only works if you chose the old plan as the yardstick before you saw the marks. Picking the "
            "yardstick after you see which gap is biggest would fool you. The biggest gap of many always looks "
            "impressive.",
        ),
    ),
    # ---------------------------------------------------------------- book gaps: F4 and F7 (WRS2 t2way, ancova)
    Entry(
        keys=('table.compare_averages_of based_on="trimmed averages", for_each_group_in= a list',
              "table.compare_averages_of allowing_for="),
        checklist=("N16", "N17"),
        title="Two group columns, or a number column, on trimmed averages: Wilcox's two-way ANOVA and robust "
              "ANCOVA",
        question="Do two group columns change the trimmed averages, or do two groups differ at the same value of "
                 "a number column?",
        idea=(
            "The ANOVA tables earlier in this chapter compare averages. based_on=\"trimmed averages\" asks the "
            "same questions of 20 % trimmed averages. With two group columns, it runs Wilcox's two-way ANOVA on "
            "trimmed averages. It tests each column and their interaction with Johansen's test, which lets each "
            "group keep its own spread. Its test number is called Q. Three group columns give the three-way form. "
            "WRS2 finds each p-value in steps of 0.001, so a p-value of 0.001 means 0.001 or less. "
            "allowing_for= gives an ANCOVA on trimmed averages of two groups. It fits no straight lines. Instead, "
            "WRS2 picks up to 5 values of the number column. At each value, it compares the two groups on the "
            "rows close by, with Yuen's test. A row is close by when its value lies within one median absolute "
            "deviation, scaled by 1.4826. WRS2 only picks values with at least 12 rows close by in each group. "
            "So the groups need not follow straight or parallel lines. Each p-value is for its own value. Both "
            "words need R and its package WRS2."
        ),
        use_when=(
            "You compare groups formed by two or three group columns, and a few values lie far out.",
            "You compare two groups at the same values of a number column, without assuming straight, parallel "
            "lines.",
            "Each row comes from a different person or thing, and the rows are independent.",
        ),
        not_when=(
            "The values are close to bell-shaped. Use table_of_tests=\"type 2\" in table.explain (this chapter).",
            "There are more than two groups with allowing_for=. WRS2's ANCOVA takes two; use table.explain "
            "(this chapter).",
            "Fewer than about 12 rows of a group lie close to the values of the number column. WRS2 then stops; "
            "use table.explain (this chapter).",
            "The rows come in groups, such as pupils of one school. Use grouped_by= in table.explain (chapter 12).",
        ),
        code=("case:table.compare_averages_of|warpbreaks, as the book reads it from R: breaks of warp yarn by wool "
              "and by tension, Wilcox's two-way ANOVA on 20 % trimmed averages",
              "case:table.compare_averages_of|birthwt, as the book reads it from R: birth weights of babies of "
              "mothers who did and did not smoke, allowing for the mother's weight, Wilcox's ANCOVA on 20 % "
              "trimmed averages"),
        reading=(
            "The first code reads \"warpbreaks\" from R: the breaks in 54 pieces of yarn, by wool and by tension. "
            "Each of the 6 groups holds 9 pieces. The trimmed averages run from 18.3 breaks, wool B at high "
            "tension, to 43.7, wool A at low tension. Tension gives Q = 10.8 and p = 0.015. If tension truly made "
            "no difference, a gap this big or bigger would turn up in about 2 studies of 100. For wool, p = 0.130, "
            "and for the interaction p = 0.112. So the data cannot tell whether wool matters. The second code "
            "reads the 189 births of \"birthwt\". In smoke, 1 means the mother smoked and 0 that she did not. "
            "WRS2 compares the two groups at 5 weights of the mother. At 120 pounds, babies of non-smokers weigh "
            "407 grams more (95 % CI 44.2 to 770; p = 0.004). At 85 pounds the gap is unclear (p = 0.252). The "
            "p-values are not adjusted for the 5 values. In a report, write: \"Tension changed the 20 % trimmed "
            "average of breaks (two-way ANOVA on trimmed averages, Q = 10.8, p = 0.015).\""
        ),
        references=("mair2020", "wilcox2003"),
        terms=("Johansen's test", "ANCOVA on trimmed averages"),
        further=(
            "Earlier entries asked whether two group columns change the average. Here the same question is asked "
            "of trimmed averages, which far-out values pull less.",
            "An ANCOVA compares groups while a number column, such as the mother's weight, is held in view. The "
            "usual ANCOVA fits a straight line for each group. This one does not. It looks at a few chosen "
            "weights. At each, it compares the mothers whose weight lies close to it.",
            "So the groups may differ in a curved way, or differ more at some weights than at others. The price "
            "is that each comparison uses fewer rows, so each says less.",
        ),
    ),
    Entry(
        keys=("table.add_predicted_column", "table.add_predicted_column for_new_rows=",
              "table.find_model_averages_of over_range_of="),
        checklist=("J07",),
        title="What the model expects: predictions with confidence and prediction intervals",
        question="What value does the model expect for given values of the other columns, and how sure is it?",
        idea=(
            "A model can be used to predict. Give it the hours and breakfast of a pupil, and it gives the mark it "
            "expects. That is the predicted value. There are two kinds of interval around it. The confidence "
            "interval is about the average mark of all pupils with these values. It narrows as the sample grows. "
            "The prediction interval is about one new pupil with these values. It adds the spread of single "
            "pupils around their average. So it is always wider, and it does not shrink much with more data. It "
            "also takes for granted that the spread is the same everywhere and roughly bell-shaped. A large sample "
            "does not fix that. "
            "over_range_of= on find_model_averages_of gives the expected mark along a number column, with a "
            "confidence interval. add_predicted_column adds the expected value to each row. With interval=95 it "
            "adds the confidence interval. With for_new_rows=True as well, it adds the prediction interval "
            "instead. Predictions hold only inside the range of the data the model was fitted to."
        ),
        use_when=(
            "You want the expected value for given values of the other columns.",
            "You want a line of expected values along one column, for a chart.",
            "You want a range for one new row: use the prediction interval.",
            "The new values lie inside the range of the data.",
        ),
        not_when=(
            "The new values lie far outside the data, such as 20 hours of study. The model still gives a number, "
            "but nothing in the data backs it. Stay inside the range with over_range_of= (this chapter).",
            "You want to know how well the model predicts new data. Use table.compare_models (chapter 9).",
            "The outcome is yes or no or a count. Use outcome= on table.add_predicted_column (chapter 10).",
            "The rows are in time order and you want the next values. Use table.add_trend_and_season (chapter 18).",
        ),
        code=("underneath:table.find_model_averages_of over_range_of=",
              "underneath:table.add_predicted_column for_new_rows="),
        reading=(
            "The first part uses a model of marks from hours and breakfast. It counts the two breakfast groups "
            "equally and moves along 50 values of hours. At 0.600 hours, the expected average is 35.6 marks (95 % CI "
            "33.0 to "
            "38.3). At 6.57 hours it is 52.4 (95 % CI 50.9 to 54.0), and at 12.3 hours 68.6 (95 % CI 64.5 to 72.6). "
            "The interval is widest at the ends, far from the average hours. The output says how to draw the line "
            "with its band; the next entry draws it. The second part adds three columns to each pupil. The first "
            "pupil has an expected mark "
            "of 44.5. One new pupil like this one would score between 27.2 and 61.7, 95 times in 100. That is a wide "
            "range, because single pupils vary a lot around their average. In a report, write: \"For a pupil like "
            "pupil 1, the model expected 44.5 marks (95 % prediction interval for one new pupil 27.2 to 61.7).\""
        ),
        references=("meeker2017", "emmeans"),
        terms=("predicted value", "prediction interval"),
        further=(
            "Ask a model about pupils who study 6 hours and eat breakfast. It can answer two different questions.",
            "First: what is the average mark of all such pupils? The model is fairly sure about that, because it "
            "has seen many pupils like them. The confidence interval gives that answer.",
            "Second: what will the next such pupil score? That is much harder. Pupils with the same habits still "
            "differ a lot. One may have a bad day. The prediction interval gives this answer, and it is much "
            "wider.",
            "A weather forecast works the same way. The average July day is easy to forecast. Next Tuesday is "
            "not.",
            "Both answers hold only for pupils like the ones in the data. Ask about 20 hours of study, far beyond "
            "the data, and the model still gives a number. Nothing in the data backs it.",
        ),
    ),
    # ---------------------------------------------------------------- book gaps, batch E3: O18 (model-average charts)
    Entry(
        keys=("table.find_model_averages_of with_picture=",),
        checklist=("O18",),
        title="Drawing what the model expects: charts of model averages and of changes in chance",
        question="How do I draw what my model expects, with its interval, for each group? And how much does a "
                 "column change the chance of yes?",
        idea=(
            "Take 189 babies born in one hospital. A model explains each baby's weight from the mother's weight and "
            "whether she smoked. The previous entry gave its model averages as a table. with_picture=True on "
            "find_model_averages_of draws them. With over_range_of=, it draws the line of model averages. Around it "
            "lies a confidence band (chapter 7). for_each_group_in= gives one line and band for each group. Without "
            "over_range_of=, it draws a dot for each group, with an interval bar. R emmeans gives the numbers, so "
            "chart and table agree. The band is on the scale of the outcome, grams here. For a yes-or-no outcome, it "
            "is a chance. Each line runs over the whole range of the number column. So check that each group has rows "
            "along that range. Another picture asks how much a column moves the chance of yes. explain with "
            "show=\"changes in chance\" finds it for each row. For a group column, it is the chance in the group "
            "minus that in the first group. For a number column, it is the change per one unit. Then it averages "
            "them. This average change in chance is what textbooks call the average marginal effect. draw_forest_plot "
            "draws each change as a dot with its interval, as a share. The interval columns are just \"95 % CI low\" "
            "and \"95 % CI high\". draw_forest_plot uses them only when x lies between them on every row. So it will "
            "not take another column's interval by mistake."
        ),
        use_when=(
            "You want to show what a model expects, with its interval, rather than give a table.",
            "A number column runs along the bottom, with one line for each group.",
            "Each group has rows across the whole range of that number column.",
            "The outcome is yes or no, and you want to show how much each column changes the chance.",
        ),
        not_when=(
            "You want the numbers themselves. Leave out with_picture= for the table (previous entry, this chapter).",
            "You want the gaps between groups, not the averages. Leave out with_picture=, and use comparing= (this "
            "chapter).",
            "A group has no rows over part of the range. Its line there rests on the other groups. Keep only the "
            "rows of the range the groups share with table.keep_rows_where, as this entry's code does (this "
            "chapter).",
            "The rows come in groups, such as pupils of one school. Add grouped_by= so the intervals allow for "
            "it (chapter 12).",
        ),
        code=("case:table.find_model_averages_of|birthwt, as the book reads it from R: birth weight by the mother's "
              "weight, one line for smokers and one for non-smokers, and the forest plot of the change in the "
              "chance of a low birth weight, read back from the charts",),
        reading=(
            "The code reads \"birthwt\" from R. The picture with two lines models birth weight in grams on the "
            "mother's weight "
            "in pounds and smoke. keep_rows_where keeps the non-smokers' range, 85 to 241 pounds. That leaves 187 "
            "births. Smokers there weigh 85 to 235 pounds. For non-smokers at 85 pounds, the model expects 2867 grams "
            "(95 % CI 2658 to 3075). At 241 pounds, it is 3509 (95 % CI 3099 to 3919). The smokers' line lies 268 "
            "grams lower. The picture with dots and bars comes from a separate yes-or-no model of all 189 births. "
            "Its outcome, "
            "low, is a birth weight under 2500 grams. Keep each mother's own weight. Her chance if she smoked, minus "
            "her chance if not, averages 14.3 percentage points (95 % CI 0.741 to 27.9). Say smoking truly made no "
            "difference. Then a change this big or bigger would turn up in about 4 studies of 100 (p = 0.039). The "
            "plain gap is 15.3 points (30 of 74 against 29 of 115). Each extra pound went with a change in chance of "
            "-0.271 percentage points (95 % CI -0.504 to -0.0380; p = 0.023). In a report, write it like this. "
            "\"Allowing for the mother's weight, smoking went with a 14.3 "
            "percentage points higher chance of a low birth weight. This is the average change in chance (95 % CI "
            "0.741 to 27.9; p = 0.039).\""
        ),
        references=("emmeans", "searle1980", "arelbundock2024"),
        terms=("change in chance",),
        further=(
            "A table of numbers is hard to take in at a glance. A picture of the same numbers is easier.",
            "Here the picture shows two lines. One is for mothers who smoked, one for mothers who did not. Each "
            "line shows the birth weight the model expects for each weight of the mother.",
            "Around each line lies a shaded band. It shows how sure the model is. Where the band is narrow, the "
            "model is sure. Where it is wide, it is less sure. Bands are often wide at the ends, where there are "
            "few mothers.",
            "The second picture is about a yes-or-no outcome: was the baby small? It shows how much each column "
            "changes the chance of a small baby. A dot sits at the change, and a line shows its interval. A "
            "dashed line marks no change at all.",
            "A change in chance is easier to grasp than an odds ratio. Ten more in a hundred is plain to most "
            "readers.",
        ),
    ),
    # ---------------------------------------------------------------- when the rows are not all alike
    Entry(
        keys=("table.explain weights=",),
        checklist=("J06",),
        title="Rows that count more: weighted least squares",
        question="How can rows that are more precise count more in a model?",
        idea=(
            "Sometimes each row of a table is an average of several values. Take the school table, and find the "
            "average mark of the pupils with and without breakfast in each school. That gives 24 rows. The column "
            "\"count\" says how many pupils each average is made of. An average of 12 pupils is surer than an "
            "average of 3. weights= makes each row count as much as its weight says. A row with weight 2 counts "
            "like the average of 2 rows: its variance (chapter 1) is half as large. This is weighted least "
            "squares. simplydata uses these precision weights, as R lm(weights =) does. They are not the same as "
            "copying each row as often as its count. That would claim 12 separate marks where there is one "
            "average, and give intervals that are far too narrow. Weights should come from what you know about "
            "the rows, such as group sizes. Do not choose them to make the answer look better. A weight of 0 "
            "leaves a row out."
        ),
        use_when=(
            "Each row is an average of several values, and you know how many.",
            "Some rows are known to be more precise than others.",
            "The weights come from the design, not from the answer.",
        ),
        not_when=(
            "Each row stands for many identical rows that you want counted one by one. Repeat the rows first with "
            "table.repeat_each_row_by (chapter 20), and say so.",
            "You do not know how precise the rows are, only that the spread changes. Use robust_errors=True "
            "(this chapter).",
            "The spread changes with a column in a way you want to estimate. Use spread_changes_with= (this "
            "chapter).",
            "The rows come from a survey with sampling weights. Use table.use_survey_design (chapter 15).",
        ),
        code=("underneath:table.explain weights=",),
        reading=(
            "The first line lists the average mark of each school and breakfast group, with its interval. The "
            "column \"marks\" now holds these averages, and \"count\" the pupils behind each. The model explains the "
            "24 averages from breakfast, each weighted by its count. Pupils who eat breakfast score 3.40 marks "
            "higher (95 % CI -2.12 to 8.93). That is the same gap as from the 180 pupils one by one, because each "
            "average counts as much as its pupils. Say breakfast truly made no difference. Then a gap this big or "
            "bigger would turn up in about 21 studies of 100 (p = 0.215). So there is no clear sign of a gap here. "
            "The interval is wide because it rests on how far the 24 averages lie from the model. Those distances "
            "hold the big differences between schools. The weights line says that these are precision weights, as "
            "R lm(weights = count) uses them. In a report, write: \"Each group average was weighted by its number "
            "of pupils. Pupils who ate breakfast scored 3.40 marks more (95 % CI -2.12 to 8.93, p = 0.21).\""
        ),
        references=("aitken1936",),
        terms=("weighted least squares", "precision weight"),
        further=(
            "Think of two notes about the marks in a school. One is the average of 12 pupils. The other is the "
            "average of 3 pupils. Which note tells you more? The one with more pupils behind it.",
            "Weights let the model listen more to some rows than to others. A row with twice the weight pulls "
            "the line twice as hard.",
            "But a weight is not a copy. An average of 12 pupils is still one number. Copying it 12 times would "
            "pretend you had 12 separate marks. The model would then be far too sure of itself.",
            "So choose weights from how the rows were made, never from which answer you like.",
        ),
    ),
    Entry(
        keys=("table.explain robust_errors=", 'table.explain robust_errors=["a", "b"]'),
        checklist=("L03", "N14"),
        title="Intervals that ask less of the model: robust and cluster-robust errors",
        question="How can the intervals of a model stay right when the spread is uneven or rows come in groups?",
        idea=(
            "A model's intervals and p-values take two things for granted. The spread around the model is the "
            "same everywhere. And each row is separate from the others. Often neither holds. Marks may spread "
            "more among pupils who study a lot. Pupils of one school may be alike. robust_errors=True keeps the "
            "effects but works out their wobble (chapter 3) in a way that allows for uneven spread. simplydata "
            "uses the HC3 form, which works well in small samples. With a group column, the test of the column "
            "as a whole uses the robust errors too. That is the White-adjusted ANOVA test. robust_errors= with a "
            "column name allows rows of the same group to be alike. These are cluster-robust errors. They need "
            "many groups to be right: at least 20 to 50, and more if the groups differ a lot in size. Their tests "
            "use the number of groups minus 1 as degrees of freedom, as statsmodels does. A list of two columns "
            "allows for two groupings at once, such as country and year."
        ),
        use_when=(
            "The spread around the model changes from one part of the data to another.",
            "Rows come in groups, such as pupils in schools, and you want the effect over all rows.",
            "There are many groups, at least 20 to 50, for cluster-robust errors.",
            "You want the effects themselves to stay as least squares gives them.",
        ),
        not_when=(
            "Rows are in time order and neighbours are alike. Use robust_errors=\"in time order\" (this "
            "chapter).",
            "There are few groups, or you want the typical group. Use grouped_by= (chapter 12).",
            "A few far-out rows pull the effects themselves. Use giving_outliers_less_weight= (this chapter).",
            "You want to model how the spread changes. Use spread_changes_with= (this chapter).",
        ),
        code=("underneath:table.explain robust_errors=", 'underneath:table.explain robust_errors=["a", "b"]'),
        reading=(
            "The first model is the one from the start of the chapter, with HC3 errors. The effects stay the "
            "same: hours 2.85, breakfast 2.85, green 3.15. Only the intervals move. Green against blue now runs "
            "from -0.0332 to 6.33 (p = 0.052). Class as a whole gets a robust test: F = 1.91, with 2 and 175 "
            "degrees of freedom (p = 0.151). The second model allows pupils of one school to be alike. Its tests "
            "use 11 degrees of freedom: 12 schools minus 1. Breakfast now runs from 0.185 to 5.52 (p = 0.038). If "
            "breakfast truly made no difference, a gap this big or bigger would turn up in about 4 studies of 100. "
            "The interval is about as wide as the plain one of the first entry. The schools differ a lot, but "
            "breakfast and class vary inside each school. So their errors come out smaller, and the 11 degrees of "
            "freedom widen the interval again. A note warns that 12 schools are too few for cluster-robust errors. "
            "The third model, of forest cover, allows for country and year at once. With only 4 countries this is "
            "far too few groups, so take it only as a pattern for the code. In a report, write: \"With HC3 robust "
            "errors, each hour of study went with 2.85 more marks (95 % CI 2.32 to 3.38).\""
        ),
        references=("white1980", "long2000", "cameron2015"),
        terms=("robust errors", "cluster-robust errors"),
        further=(
            "A model works out how sure it is from how far the rows lie from it. To do that, it assumes the rows "
            "scatter the same amount everywhere. It also assumes each row is a fresh, separate piece of news.",
            "Real data often break both. Some pupils scatter more than others. Pupils from one school share "
            "teachers, so ten of them are not ten separate pieces of news.",
            "Robust errors drop the first assumption. They look at how far each row really lies from the model, "
            "and build the interval from that.",
            "Cluster-robust errors also drop the second. They treat each school as one piece of news. That only "
            "works with many schools. With a handful, the intervals can come out too narrow.",
            "Neither kind changes the effects. They only change how sure you may be about them.",
        ),
    ),
    Entry(
        keys=('table.explain robust_errors="in time order"', 'table.explain robust_errors=["a", "in time order"]'),
        checklist=(),
        title="Neighbours in time that are alike: Newey-West errors",
        question="How can the intervals of a model allow for rows next to each other in time being alike?",
        idea=(
            "A shop counts its customers and sales each day. A busy week makes several days in a row high. So "
            "what the model misses on one day is like what it misses on the next. Ordinary intervals take each "
            "day as separate news. They are then usually too narrow. robust_errors=\"in time order\" works out the "
            "wobble of the effects in a way that allows neighbours to be alike. It also allows the spread to "
            "change. These are the Newey-West errors. They look up to a few rows back. Without rows_back=, "
            "simplydata uses Newey and West's rule, which grows slowly with the number of rows. The rows are "
            "taken in the order of the table. So sort it by time first. If it holds several shops, keep one shop. "
            "Or use a list of a group column and \"in time order\". It does the same within each shop. Then sort "
            "by shop and then by time. Rows left out for empty cells leave gaps, and the rows on either side "
            "then count as neighbours. simplydata says so. The effects do not change: only their intervals do."
        ),
        use_when=(
            "The rows are in time order, one after the other.",
            "Neighbouring rows are likely to be alike, such as days in a busy week.",
            "You want the effect itself as least squares gives it.",
        ),
        not_when=(
            "The rows are not in time order. Use robust_errors=True (this chapter).",
            "You want to model how alike the neighbours are. Use neighbours_alike_in_order_of= (this chapter).",
            "You want to forecast the next values. Use table.add_trend_and_season (chapter 18).",
            "There are many groups, each with only a few rows. Use robust_errors= with the group column (this "
            "chapter).",
            "The rows hold several groups, such as shops, mixed together by date. Sort them by group and time and "
            "use robust_errors=[\"shop\", \"in time order\"] (this chapter).",
        ),
        code=('underneath:table.explain robust_errors="in time order"',
              'underneath:table.explain robust_errors=["a", "in time order"]'),
        reading=(
            "The code keeps the 90 days of the shop Northgate, in date order. It leaves out 7 days with empty "
            "cells. So 83 days remain. Each extra customer goes with 7.12 more in sales (95 % CI 6.41 to 7.83). If "
            "customers truly made no difference, an effect this big or bigger would turn up in fewer than 1 study "
            "in 10,000 (p < 0.0001). R squared is 0.873. The method line says the errors look up to 3 rows back, by "
            "Newey and West's rule. The next line reminds you to sort the table by time first. A note says that "
            "the 7 days left out leave gaps, so the days on either side count as neighbours. The second model uses "
            "both shops: 165 shop-days, sorted by shop and then by date. It looks 3 rows back within each shop. The "
            "effect is 7.44, with an interval from 7.06 to 7.82. A line says that these errors rest on long runs of "
            "days in each shop, here at least 82. In a report, write: \"Each extra customer went with 7.12 more in "
            "sales (95 % CI 6.41 to 7.83; n = 83 days of one shop). The errors were Newey-West, 3 days back.\""
        ),
        references=("neweywest1987", "neweywest1994"),
        terms=("Newey-West errors",),
        further=(
            "Think of daily sales in a shop. A sunny week brings crowds for several days. A rainy week keeps "
            "people at home for several days.",
            "So today's surprise tells you something about tomorrow's. If sales were higher than expected today, "
            "they will likely be higher tomorrow too.",
            "That means 100 days are not 100 separate pieces of news. They are fewer, because neighbours repeat "
            "each other. A model that counts them as 100 is too sure of itself.",
            "These errors look at how alike each day is to the few days before it. They widen the interval to "
            "match. The line itself stays where it was.",
        ),
    ),
    Entry(
        keys=("table.explain spread_changes_with=", "table.explain neighbours_alike_in_order_of="),
        checklist=("J14",),
        title="Modelling uneven spread and alike neighbours: generalised least squares",
        question="How can a model describe a spread that differs between groups, or neighbours that are alike?",
        idea=(
            "Robust errors only correct the intervals. Generalised least squares goes further. It puts the "
            "uneven spread, or the likeness of neighbours, into the model itself. Then rows with less spread count "
            "more, and the effects can change a little. spread_changes_with= a group column gives each group its "
            "own spread. With a number column, the spread grows or shrinks steadily with that column, and the "
            "model finds how fast. neighbours_alike_in_order_of= lets rows next to each other in that order be "
            "alike, such as years in time order. The likeness fades with each step further apart. Textbooks call "
            "this the AR(1) pattern. With uneven gaps between the values, simplydata uses a form that allows for "
            "the size of each gap. Each time, simplydata compares the model with and without the extra part. It "
            "gives the AIC of both, and a test of whether the extra part fits clearly better. That is a "
            "likelihood-ratio test. The model is fitted in R, by the nlme package."
        ),
        use_when=(
            "The spread clearly differs between groups, and you want to describe how.",
            "Neighbouring rows in time or order are alike, and you want to know how alike.",
            "There are enough rows in each group to estimate its own spread.",
        ),
        not_when=(
            "You only want intervals that allow for uneven spread. Use robust_errors=True (this chapter).",
            "The groups are a sample of many, such as schools, and you want the typical one. Use grouped_by= "
            "(chapter 12).",
            "The outcome is yes or no or a count. Use outcome= on table.explain (chapter 10).",
        ),
        code=("underneath:table.explain spread_changes_with=", "underneath:table.explain neighbours_alike_in_order_of="),
        reading=(
            "The first model explains marks from hours, with its own spread for each of the 12 schools. Each extra "
            "hour goes with 2.75 more marks (95 % CI 2.31 to 3.20). Next come the spreads, each against School A. "
            "School C spreads 1.60 times as much, and School F 0.618 times. With these spreads the AIC is 1286, "
            "against 1296 without. The likelihood-ratio test gives chi-square = 31.8, with 11 degrees of freedom. "
            "Say the spread were truly the same in every school. Then a difference this big or bigger would turn up "
            "in about 8 studies of 10000 (p = 0.0008). The second part makes a small table: a made-up level, "
            "measured once a year for 40 years. It rises slowly, with runs of high and low years. The model lets "
            "neighbouring years be alike. Their correlation is 0.387 (95 % CI 0.0283 to 0.657), and the AIC falls "
            "from 149 to 146. The likelihood-ratio test gives p = 0.019. The level rises by 0.0867 a year (95 % CI "
            "0.0309 to 0.142). In a report, write: \"Allowing each school its own spread, each hour of study went "
            "with 2.75 more marks (95 % CI 2.31 to 3.20).\""
        ),
        references=("aitken1936", "pinheiro2000"),
        terms=("generalised least squares",),
        further=(
            "Ordinary least squares treats every row the same. It listens to each one equally.",
            "Now say the marks in one school are all over the place, while another school is very steady. A row "
            "from the steady school is a clearer signal. It makes sense to listen to it more.",
            "Generalised least squares does that. It first works out how much each school scatters. Then it lets "
            "the steady rows count more.",
            "The same idea works for rows in time. If each year is a lot like the year before, two neighbouring "
            "years say less than two far-apart years. The model can allow for that too.",
            "Both parts are tested. If the extra part does not help, the plain model is good enough.",
        ),
    ),
    # ---------------------------------------------------------------- other kinds of line
    Entry(
        keys=("table.explain giving_outliers_less_weight=", 'table.explain giving_outliers_less_weight="MM"',
              'table.explain giving_outliers_less_weight="S"'),
        checklist=("L02",),
        title="Lines that far-out rows cannot drag: robust regression",
        question="How can a model keep a few far-out rows from pulling its effects?",
        idea=(
            "Least squares counts every row fully. One pupil with a strange mark can then drag the line. Robust "
            "regression gives such rows less weight. It fits the model, sees which rows lie far from it, and "
            "turns their weight down. Then it fits again, and repeats until the weights settle. "
            "giving_outliers_less_weight=True uses Huber's weights, as R MASS::rlm() does. Rows near the line "
            "keep full weight; far rows get less, but never none. Huber's weights only help with strange marks. A "
            "pupil with a strange number of hours can still drag the line. \"S\" gives the S-estimator. It can "
            "withstand "
            "up to half the rows being far out, but it wobbles more. \"MM\" starts from the S-estimator, then "
            "tunes the fit to be nearly as precise as least squares. It helps with strange marks and strange hours "
            "alike, and is the usual choice when many rows may be odd. simplydata lists the rows given less weight. "
            "Look at them. A far-out row may be a typing error "
            "to fix, or the most interesting pupil in the table."
        ),
        use_when=(
            "A few rows lie far from the rest, and you cannot tell if they are errors.",
            "You want effects that most of the rows agree on.",
            "You also report the ordinary model, so readers see the difference.",
        ),
        not_when=(
            "The far-out rows are errors you can check. Fix them in the table and use table.explain (this "
            "chapter).",
            "You want the line for the middle of the values. Use for_percentile=50 (this chapter).",
            "You want to find which rows pull the model. Use table.show_rows_that_pull_model (chapter 9).",
            "The spread is uneven but no row is far out. Use robust_errors=True (this chapter).",
        ),
        code=("underneath:table.explain giving_outliers_less_weight=",
              'underneath:table.explain giving_outliers_less_weight="MM"'),
        reading=(
            "The first model uses the practice table \"marks\". It keeps the 18 pupils of Maths and uses Huber's "
            "weights. Each extra hour goes with 6.01 more marks (95 % CI 4.72 to 7.31, p < 0.0001). The scale line "
            "gives the typical distance of a pupil from the line: 6.47 marks. Huber's fit, like R's rlm(), gives no "
            "R squared, and the output says so. Two pupils got less weight: row 7 (weight 0.36) and row 5 (weight "
            "0.86). The others kept full weight. The second model goes back to the school table, with the "
            "MM-estimator. 19 rows with empty cells were left out, so 161 remain. Each extra hour goes with 2.70 "
            "more marks (95 % CI 2.16 to 3.24). Each extra hour of sleep goes with 2.66 more (95 % CI 1.25 to 4.07). "
            "If sleep truly made no difference, an effect this big or bigger would turn up in about 2 studies of "
            "10000 (p = 0.0002). With \"MM\", every row gets a weight a little under 1, so look at the lowest: row "
            "47 has 0.10. In a report, write: \"With MM-estimation, each hour of study went with 2.70 more marks "
            "(95 % CI 2.16 to 3.24, n = 161).\""
        ),
        references=("huber1964", "yohai1987", "rousseeuwyohai1984"),
        terms=("robust regression",),
        further=(
            "Picture a line drawn through dots. Least squares pulls the line toward every dot by the same rule. "
            "The further away a dot is, the harder it pulls.",
            "Robust regression changes the rule. Near dots pull as usual. Far dots pull more gently, as if on a "
            "weaker spring. Some ways cut the spring for dots very far away.",
            "The line then follows the bulk of the dots, not the few strays.",
            "That is useful, but it does not tell you why a dot is far away. It may be a typing slip. It may be a "
            "real pupil who needs a closer look. So always look at the rows that got less weight.",
        ),
    ),
    Entry(
        keys=("table.explain for_percentile=",),
        checklist=("L01",),
        title="Lines for the top or bottom of the values: quantile regression",
        question="How does the top, the bottom or the middle of a column change with another column?",
        idea=(
            "Least squares follows the average. But sometimes the edges matter more. A teacher may care how the top "
            "marks change with study, or how the bottom marks do. for_percentile=90 fits the line under which 90 % "
            "of the marks fall, at each number of hours. This is quantile regression. The slope of each line says "
            "how that part of the marks changes with each hour. for_percentile=50 fits the line of the median. Such "
            "a line is hardly pulled by a few far-out marks, as an average is. A row far out in hours can still pull "
            "it. If the lines for 10, 50 and 90 have different slopes, the spread changes with hours. The fit is "
            "done by R's quantreg package. simplydata asks it for intervals and p-values for any number of rows. "
            "Lines near the very top or bottom need many rows, "
            "because few rows lie out there. Choose the percentiles before you look, from the question you want to "
            "answer."
        ),
        use_when=(
            "You care about the top or bottom of the values, not the average.",
            "You want a line for the median that far-out values cannot drag.",
            "You suspect the spread changes with the other column.",
            "You want to describe how the spread changes, with lines for 10, 50 and 90.",
        ),
        not_when=(
            "You want the line for the average. Use table.explain without for_percentile= (this chapter).",
            "You want percentiles of one column, with no other column. Use table.find_percentile_of (chapter 1).",
            "There are very few rows, such as under 20. A line near the top then rests on one or two rows. For the "
            "middle line, use giving_outliers_less_weight= (this chapter). For the top, collect more rows.",
            "The outcome is yes or no, or a count. Use outcome= on table.explain (chapter 10).",
        ),
        code=("underneath:table.explain for_percentile=",),
        reading=(
            "The code fits the 90th percentile line of marks from hours, for all 180 pupils of the school table. The "
            "first line says what a percentile line is. Each extra hour moves the line up by 3.03 marks (95 % CI "
            "2.08 to 3.98). Say hours truly made no difference at the top. Then a slope this big or bigger would "
            "turn up in fewer than 1 study in 10,000 (p < 0.0001). So the top marks clearly rise with hours. With "
            "180 rows, about 18 pupils lie above the line, enough for a firm answer. The method line names the R "
            "code, quantreg::rq() with tau = 0.9. It also says that simplydata asks for the \"nid\" intervals, which "
            "give a p-value for any number of rows. for_percentile=[10, 50, 90] gives three lines at once. If their "
            "slopes differ, the spread of the marks changes with hours. In a report, write: \"At the 90th "
            "percentile of marks, each hour of study went with 3.03 more marks (95 % CI 2.08 to 3.98, n = 180).\""
        ),
        references=("koenker1978", "hendricks1992"),
        terms=("quantile regression",),
        further=(
            "Picture all the pupils who study 5 hours. Their marks spread out: some low, most in the middle, a "
            "few high. The same holds at 3 hours, and at 8.",
            "An ordinary line goes through the middle of each spread. A 90th percentile line goes near the top "
            "of each spread instead. Only one pupil in ten lies above it.",
            "Now compare the slopes. If the top line climbs faster than the middle line, the top marks rise faster "
            "with hours than the middle marks. The marks spread out more as hours grow. If the two climb at the "
            "same rate, the spread stays the same.",
            "Lines near the edges rest on few pupils, so they wobble more. Use them with plenty of rows.",
        ),
    ),
    Entry(
        keys=("table.explain curve_for=", "table.explain repeats_every="),
        checklist=("L05",),
        title="Let the data choose the curve: generalised additive models",
        question="How can a column follow a smooth curve inside a model, without choosing its shape first?",
        idea=(
            "Some links bend, and you do not know the shape. curve_for= lets a number column follow a smooth curve "
            "inside the model. The other columns stay as they are. This is a generalised additive model. The "
            "curve is built from many simple curves added together. A rule that punishes extra bends keeps it from "
            "wiggling too much. simplydata asks R's mgcv package to choose how smooth it should be, by a method "
            "called REML. The answer gives the "
            "effective degrees of freedom of the curve. A value near 1 means a straight line. Larger values mean "
            "more bends. A test asks if the curve is flat. Some columns go round in a circle, such as month of the "
            "year. December is next to January. repeats_every=12 makes the end of the curve join its start. Such a "
            "curve cannot be a straight line: its simplest shape is flat, with a value near 0. A picture helps. "
            "draw_smooth_line() (chapter 7) gives a rough idea, but it is another smoother and leaves out the other "
            "columns."
        ),
        use_when=(
            "A number column has a curved link with the outcome, of unknown shape.",
            "You want the data to choose how much the curve bends.",
            "The column goes round in a cycle, such as months or hours of the day: add repeats_every=.",
            "The column has at least 10 different values.",
        ),
        not_when=(
            "You want a curve with a fixed number of bends, as in a planned analysis. Use with_knots= (this "
            "chapter).",
            "The curve has a known formula, such as growth that levels off. Use table.fit_curve (chapter 7).",
            "You only want a smooth line on a chart. Use draw_smooth_line() (chapter 7).",
            "The rows are a time series and you want trend and season. Use table.add_trend_and_season (chapter "
            "18).",
        ),
        code=("underneath:table.explain repeats_every=",),
        reading=(
            "The practice table \"weather\" has the temperature of each month in three cities: 36 rows. The month "
            "number goes round from 1 to 12. This small model leaves out the city. The curve has 2.65 effective "
            "degrees of freedom, where 0 would be flat: it has a few gentle bends. Is the curve flat? F = 2.99. If "
            "month truly made no difference, a curve this far from flat would turn up in about 1 study in 10000 (p "
            "= 0.0001). The next line says how the ends join: at 0.5 and 12.5, one cycle of 12 apart. So December "
            "leads smoothly into January. The model explains 45.1 % of the differences in temperature. Textbooks "
            "call this the deviance explained. The adjusted R squared is 0.406. Much of the rest is the gap between "
            "the cities, which a city column in using= would take up. In a report, write: \"Temperature followed a "
            "smooth yearly cycle (cyclic smooth of month, 2.65 effective degrees of freedom, F = 2.99, p = "
            "0.0001).\""
        ),
        references=("hastie1986", "wood2011"),
        terms=("generalised additive model", "effective degrees of freedom"),
        further=(
            "A straight line has one number that matters: how steep it is. A curve has many. How do you choose "
            "the right curve?",
            "Picture a long, bendy ruler. You lay it along the dots. If the ruler is stiff, it stays nearly "
            "straight. If it is soft, it follows every dot, even the chance ups and downs.",
            "The model picks the stiffness for you. It looks for the softest ruler that still ignores the chance "
            "ups and downs.",
            "How bendy the curve ends up is given by its effective degrees of freedom. A value of 1 means "
            "straight. Three or four means a few gentle bends.",
            "Months need one more trick. December and January are neighbours, but on a ruler they sit at opposite "
            "ends. Joining the ends makes the ruler into a ring.",
        ),
    ),
    Entry(
        keys=("table.explain with_knots=",),
        checklist=("L04",),
        title="A curve with planned bends: natural splines",
        question="How can a number column bend inside a model, with the amount of bending chosen beforehand?",
        idea=(
            "A generalised additive model lets the data choose how much a curve bends. Sometimes you want to fix "
            "that beforehand, for a planned analysis. with_knots= does this. The curve is made of smooth curved "
            "pieces, joined smoothly at points called knots. with_knots=3 puts three inner knots at the quartiles of "
            "the column. They split the rows into four groups of about the same size. The curve is a natural spline: "
            "beyond the outer knots, at the smallest and largest values, it runs straight. That keeps the ends from "
            "flying off. The output names the R code for the same curve, splines::ns(). The answer gives one test "
            "for the whole curve, since the pieces have no meaning on their own. Harrell advises 3 to 5 knots in "
            "all, counting the two at the ends. That is 1 to 3 inner knots. More knots allow more bends, but each "
            "one costs a degree of freedom. Choose the number before you see the answer."
        ),
        use_when=(
            "A number column may bend, and you want to fix how much beforehand.",
            "You want an ordinary model with a curve in it, as in a planned analysis.",
            "The other columns are to stay as straight effects.",
            "You want one test of the whole curve for a report.",
        ),
        not_when=(
            "You want the data to choose how much the curve bends. Use curve_for= without with_knots= (this "
            "chapter).",
            "The curve has a known formula. Use table.fit_curve (chapter 7).",
            "There are few rows, such as under 30. Use table.explain with a straight effect (this chapter), or "
            "fewer knots.",
        ),
        code=("underneath:table.explain with_knots=",),
        reading=(
            "The model explains marks from breakfast and a curve for hours with 3 inner knots. Pupils who eat "
            "breakfast score 3.23 marks higher (95 % CI 0.521 to 5.94), with hours held fixed. If breakfast truly "
            "made no difference, a gap this big or bigger would turn up in about 2 studies of 100 (p = 0.020). The "
            "curve for hours gets one test: is it flat? F = 28.0 with 4 and 174 degrees of freedom (p < 0.0001). The "
            "4 degrees of freedom are the 3 inner knots plus 1. R squared is 0.405, and the adjusted R squared "
            "0.388. The model with a straight line for hours, in the entry on standardised effects, had a slightly "
            "higher adjusted R squared. So the bends add nothing here. The "
            "method line names the R code, lm() with splines::ns(). In a report, write: \"With hours as a natural "
            "spline (3 inner knots), breakfast went with 3.23 more marks (95 % CI 0.52 to 5.94, p = 0.020).\""
        ),
        references=("perperoglou2019", "harrell2015"),
        terms=("natural spline", "knot"),
        further=(
            "Think of a curve made from a few short pieces of wire. Each piece can bend a little. Where two pieces "
            "meet, they are joined so smoothly that you cannot see the join. The joins are the knots.",
            "With no inner knots, you get a straight line. With three inner knots, you get four pieces, enough for "
            "a few gentle bends.",
            "At the two ends, the wire is kept straight. Ends with few dots would otherwise swing wildly.",
            "You pick the number of knots before you look. That keeps you from adding bends until the answer "
            "looks the way you hoped.",
        ),
    ),
    # ---------------------------------------------------------------- more than one outcome, and gaps
    Entry(
        keys=("table.explain a list of columns",),
        checklist=(),
        title="Several outcomes at once: the multivariate linear model",
        question="How do several outcome columns, taken together, change with the same columns?",
        idea=(
            "A school may measure both marks and study hours, and ask how both go with sleep and class. Two separate "
            "models give two separate answers. A list of outcome columns in table.explain fits them together. This "
            "is the multivariate linear model. Here the outcomes are marks and hours, and the columns that explain "
            "them are sleep and class. The effects on each outcome are the same as from its own model. What is new "
            "is one test for each column on all the outcomes at once. simplydata uses Pillai's trace (chapter 5) for "
            "this test. It asks if sleep goes with the pair of outcomes, taking into account that they are linked. "
            "One test keeps the false alarms lower than one test for each outcome. Tests of each outcome after it "
            "are not protected. With one group column and nothing "
            "else, this is MANOVA (chapter 5). Rows with an empty cell in any of the columns are left out."
        ),
        use_when=(
            "Two or more outcomes are measured on the same rows and are linked.",
            "You want one test of each column on all the outcomes together.",
            "You want to keep the false alarms low across the outcomes.",
            "Each row is a different person or thing.",
        ),
        not_when=(
            "Only one outcome matters. Use table.explain with one column (this chapter).",
            "The outcomes are counts of many species. Use table.explain_profiles_of (chapter 17).",
            "There is only one group column. Use for_each_group_in= with a list on table.compare_averages_of "
            "(chapter 5).",
            "The outcomes are the same thing measured on the same pupils at several times. Use grouped_by= "
            "(chapter 12).",
        ),
        code=("underneath:table.explain a list of columns",),
        reading=(
            "The first line says that 19 rows with empty cells were left out, so 161 remain. Sleep gives Pillai's "
            "trace 0.0722 (approximate F = 6.07, with 2 and 156 degrees of freedom). If sleep truly went with "
            "neither outcome, a Pillai's trace this big or bigger would turn up in about 3 studies of 1000 (p = "
            "0.003). Class gives 0.0485 (F = 1.95, with 4 and 314 degrees of freedom, p = 0.102). So there is no "
            "clear sign that class goes with the pair. That does not show that class has no link: the data cannot "
            "tell. The method line "
            "names the statsmodels code that does the work. The effects on each outcome are in the table that comes "
            "back, one row for each effect. In a report, write: \"Sleep went with marks and study hours taken "
            "together (Pillai's trace 0.072, approximate F = 6.07, df = 2 and 156, p = 0.003).\""
        ),
        references=("pillai1955",),
        terms=("multivariate linear model",),
        further=(
            "Two outcomes measured on the same pupils often move together. Pupils who study more also tend to "
            "score more.",
            "Two separate models ignore that link. Each looks at one outcome as if the other did not exist.",
            "A joint model looks at both at once. It asks if sleep shifts the pair of outcomes, as a pair. Think "
            "of each pupil as a dot on a chart, with hours across and marks up. The test asks if pupils with more "
            "sleep sit in a different part of that chart.",
            "One joint test also means fewer chances of a false alarm than two separate tests.",
        ),
    ),
    Entry(
        keys=("table.explain split_gap_between=",),
        checklist=(),
        title="Splitting a gap between two groups: the Oaxaca-Blinder decomposition",
        question="How much of the gap between two groups comes from how they differ in other columns?",
        idea=(
            "Pupils who eat breakfast score higher on average. Part of that gap may be because they also study more "
            "or sleep more. Then part of their higher marks comes from the extra study, not from breakfast. "
            "split_gap_between= splits the gap in two. The explained part is the gap you would expect from the "
            "differences in the other columns. The part not explained is what is left: pupils with the same values "
            "still score differently. This is the Oaxaca-Blinder decomposition, from studies of pay gaps between "
            "groups. simplydata uses the two-fold form from statsmodels. A model of both groups together sets the "
            "yardstick for each column. The group with the higher average comes first. The part not explained is not "
            "proof of a cause. It holds everything the model leaves out, measured or not. simplydata gives no "
            "intervals for the split, so it describes a gap but does not test it."
        ),
        use_when=(
            "You want to know how much of a gap between two groups other columns account for.",
            "The other columns are measured in both groups.",
            "There are only two groups to compare.",
            "You want to describe a gap, not to test it.",
        ),
        not_when=(
            "There are more than two groups. Use table.find_model_averages_of (this chapter).",
            "You want the effect of the group with the other columns held fixed. Use table.explain (this chapter).",
            "You want to know if the gap is bigger than chance would make it. Use table.compare_averages_of (chapter "
            "4).",
            "You want to know what causes the gap. Use table.compare_balanced_groups_of (chapter 20), and still be "
            "careful.",
        ),
        code=("underneath:table.explain split_gap_between=",),
        reading=(
            "The note says that 19 rows with empty cells were left out, so 161 remain. Pupils who eat breakfast "
            "score 3.44 marks more on average. Of that gap, 0.206 marks is the explained part. Pupils who eat "
            "breakfast differ a little in hours and sleep, and that accounts for 0.206 marks. The other 3.24 marks "
            "are not explained: pupils with the same hours and sleep still score differently. So most of the gap is "
            "not explained by study and sleep. A bigger explained part would mean that more of the gap goes with the "
            "differences in hours and sleep. The method line names the statsmodels code. The table that comes back "
            "holds the three numbers. There are no intervals here, so the split is a description, not a test. In a "
            "report, write: \"Pupils with breakfast scored 3.44 marks more than pupils without. Of this gap, 0.21 "
            "marks were explained by study and sleep (two-fold Oaxaca-Blinder decomposition).\""
        ),
        references=("oaxaca1973", "blinder1973"),
        terms=("Oaxaca-Blinder decomposition",),
        further=(
            "Say one group earns more than another. Why? Maybe its members have more years at school. Maybe they "
            "do jobs that pay more. Or maybe they are paid more for the same work.",
            "The split answers a careful question. How big would the gap be if the only difference were in the "
            "measured things, such as years at school? That is the explained part.",
            "The rest is the part not explained. It is what is left when people with the same measured values "
            "still end up apart.",
            "Do not read too much into that part. It holds everything the model does not measure, as well as any "
            "unfair treatment.",
        ),
    ),
    Entry(
        keys=("table.explain empty_cells=", 'table.find_correlation_between empty_cells="multiple imputation"'),
        checklist=("X04", "X05"),
        title="Filling empty cells many times: multiple imputation",
        question="How can a model use the rows with empty cells, without pretending to know what was in them?",
        idea=(
            "In the school table, 19 pupils have no value for sleep. A model normally leaves those rows out. That "
            "wastes data, and it can bias the answer. Filling each cell once makes the answer look too sure (chapter "
            "1). Multiple imputation fills each empty cell many times, each time a little differently. "
            "empty_cells=\"multiple imputation\" makes 20 filled-in tables. Each cell is filled with the value of a "
            "similar pupil, chosen at random from 5 close ones. This is predictive mean matching, the default of R's "
            "mice package. statsmodels does the filling, and R's mice does the pooling. The model is fitted to each "
            "table. Rubin's rules then pool the 20 answers. The interval adds the wobble within each table to the "
            "differences between them. This rests on the cells being missing at random. Say you know the other "
            "columns. Then whether a cell is empty must have nothing more to do with what would have been in it. It "
            "cannot be checked from the data. On "
            "find_correlation_between, the same option gives a correlation from filled-in tables."
        ),
        use_when=(
            "Some cells are empty, and leaving out those rows would waste data.",
            "Which cells are empty depends only on things the table records, not on what the empty cells would hold.",
            "You report how many rows had cells filled in.",
            "You want a correlation from all the rows: use the option on find_correlation_between.",
        ),
        not_when=(
            "Cells are empty because of the value itself, such as people with high incomes not saying. No "
            "filling-in fixes that. Report it, and use table.explain on complete rows (this chapter) as one of "
            "several answers.",
            "Only a few rows have empty cells. Use table.explain with its default of complete rows (this "
            "chapter).",
            "The empty cells are in a text column. simplydata cannot fill those many times yet. Use complete rows "
            "with table.explain (this chapter), or fill once with table.fill_empty_cells_in (chapter 1) and say that "
            "the intervals are then too narrow.",
            "You only want a picture of where the cells are empty. Use table.count_empty_cells_in (chapter 1).",
        ),
        code=("underneath:table.explain empty_cells=",
              'underneath:table.find_correlation_between empty_cells="multiple imputation"'),
        reading=(
            "The first line says that 19 of the 180 rows had cells filled in. Each extra hour of study goes with 2.75 "
            "more marks (95 % CI 2.23 to 3.27). Each extra hour of sleep goes with 2.18 more marks (95 % CI 0.786 to "
            "3.57). If sleep truly made no difference, an effect this big or bigger would turn up in about 2 studies "
            "of 1000 (p = 0.002). The method line names the seed, 1, so the same code gives the same numbers. On "
            "another computer the last digit can still differ a little. Up to "
            "6 % of the wobble of an effect, counted as a variance, comes from the differences between the filled-in "
            "tables. That is small, as only 19 rows had gaps. The second part is the correlation of sleep and marks, "
            "from all 180 rows. It is r = 0.250 (95 % CI 0.0979 to 0.391, p = 0.001). In a report, write: \"Empty "
            "sleep values (19 of 180 pupils) were filled in 20 times by predictive mean matching. The results were "
            "pooled by Rubin's rules. With study hours held fixed, each hour of sleep went with 2.18 more marks (95 % "
            "CI 0.79 to 3.57, p = 0.002).\""
        ),
        references=("rubin1976", "rubin1987", "barnard1999", "vanbuuren2011"),
        terms=("multiple imputation", "predictive mean matching", "Rubin's rules", "missing at random"),
        further=(
            "A cell is empty. You do not know what was in it. What do you do?",
            "You could guess once and carry on. But then the guess looks as solid as a real value. The model ends "
            "up too sure.",
            "Multiple imputation guesses many times instead. Each guess is a fair one, taken from pupils who look "
            "alike in the other columns. You end up with many full tables that differ a little in the filled "
            "cells.",
            "Then you fit the model to each table and put the answers together. Where the tables agree, the "
            "guesses did not matter much. Where they differ, the answer gets a wider interval. That is honest: "
            "it shows what the empty cells cost you.",
            "This only works if the other columns tell you enough about the empty ones. Say pupils who sleep badly "
            "also skip the question. If nothing else in the table hints at it, no method can fill that gap.",
        ),
    ),
]
