"""Chapter 15 of "Statistics with simplydata": power, sample size, study designs and surveys.

One Entry per method (docs/stats_book/plan.py says what an entry holds). The code of each entry is taken by key from
an example that a test already runs; the text is written for this book (CC BY 4.0, docs/stats_book/LICENSE).
"""

from __future__ import annotations

from stats_book.plan import Entry

ENTRIES = [
    # ---------------------------------------------------------------- how many: averages
    Entry(
        keys=("sdata.find_how_many_needed",),
        checklist=("U01", "U02", "U04"),
        title="How many in each group: sample size for comparing averages",
        question="I plan to compare two groups. How many people do I need in each group?",
        idea=(
            "Say a new diet might lower blood pressure. You plan two groups, one on the diet and one not. How many "
            "people do you need? It depends on four things. The first is the smallest difference that would matter. "
            "The second is how much the values spread. The difference divided by the standard deviation is an "
            "effect size called Cohen's d (chapter 3). The third is the chance of a false alarm you accept, usually 5 %. "
            "The fourth is the power: the chance of finding the difference if it is real. Most studies ask for 80 %. "
            "find_how_many_needed takes these and gives the number in each group, always rounded up. Take the "
            "difference from subject knowledge or from earlier studies. The answer is very sensitive to it. Halve "
            "the difference, and you need about four times as many people. Some people will also drop out. Divide "
            "the number by the share you expect to stay, and round up again. groups=3 or more plans a one-way "
            "ANOVA, with Cohen's f as the effect size. It is the spread of the group averages, in standard "
            "deviations. for_test=\"compare_before_and_after\" plans paired values. "
            "for_test=\"compare_average_to\" plans one group against a fixed value. "
            "for_test=\"find_correlation_between\" plans a correlation, with r as the effect size."
        ),
        use_when=(
            "You are planning a study that will compare averages, of two groups or more.",
            "You can say beforehand how big a difference would matter, and how much the values spread.",
            "The analysis will be a t-test, a paired t-test, a one-way ANOVA or a correlation.",
        ),
        not_when=(
            "The study is over, and you want to know if it had enough power. Report the interval of the difference "
            "from table.compare_averages_of instead (chapter 4).",
            "The outcome is yes or no, such as cured or not. Give percents= (this chapter).",
            "You want a narrow interval, not a test. Use interval_width= (this chapter).",
            "The values come in clusters, such as pupils in classes. Add in_clusters_of= (this chapter).",
            "You will compare the groups by ranks. Use based_on=\"ranks\" (this chapter).",
        ),
        code=("underneath:sdata.find_how_many_needed",
              "steps:doc:find_how_many_needed and find_chance_of_finding for ANOVA, chi-square, correlations - pwr"),
        reading=(
            "The first line answers the plan. To find a difference of 0.5 standard deviations, with an 80 % chance, "
            "you need 64 values in each group. That is 128 in all, with a two-sided test at 0.05. The note says the "
            "formula assumes the same spread in both groups. table.compare_averages_of will later run Welch's "
            "t-test (chapter 4). With groups of the same size, the two give nearly the same answer. Cohen's guide "
            "calls 0.5 a medium effect. That label is only a hint: what matters in your field counts more. The "
            "second answer is for three groups and a one-way ANOVA. Cohen's f is 0.25, a medium effect by the same "
            "guide. You need 53 values in each group, 159 in all. Neither number allows for drop-outs yet. In a "
            "report, write it like this. \"To detect a difference of 0.5 standard deviations with 80 % power, 64 "
            "participants per group are needed. The test is a two-sided t-test at the 5 % level.\""
        ),
        references=("cohen1988", "lenth2001"),
        terms=("sample size", "smallest difference that matters", "drop-out", "Cohen's f"),
        further=(
            "Before a study starts, you must decide how many people to ask. Too few, and a real gap may be missed. "
            "Too many, and time and money are lost. Some people may even be put at risk for no gain.",
            "Think of a coin that may be bent. Toss it ten times, and a small bend is easy to miss. Toss it a "
            "thousand times, and even a small bend shows.",
            "So the number you need depends on how big a gap you want to find. A big gap needs few people. A small "
            "gap needs many. Halve the gap, and you need about four times as many.",
            "The gap you plan for must be the smallest one that would matter. Take it from your field, or from past "
            "studies. Do not pick a large gap just to make the study small.",
            "Power is the chance that the study finds the gap, if it is real. Most studies plan for 80 %, or four "
            "chances in five. Then add a few more people for those who will leave.",
        ),
    ),
    Entry(
        keys=("sdata.find_chance_of_finding", 'sdata.find_chance_of_finding test_method="z"'),
        checklist=(),
        title="The chance of finding a difference: the power of a planned study",
        question="My study can have only 20 people in each group. What chance does it have of finding the difference "
                 "I care about?",
        idea=(
            "Sometimes the number is fixed. A rare disease may give you only 40 patients. Then turn the question "
            "around. find_chance_of_finding takes the number in each group and the effect size. It gives the power: "
            "the chance of a p-value below 0.05 if the true difference is the size you give. A list, such as values_per_group=[20, "
            "40], gives the power for each number. That shows how fast power grows with the size of the study. "
            "based_on=\"ranks\" gives the power of a rank test, by simulation. test_method=\"z\" is for a spread "
            "known beforehand, which is rare. Use power only before a study. After a study, some people work out "
            "power from the effect they found. This is called observed or post hoc power. It adds nothing. It "
            "follows from the p-value, and a large p-value always goes with low observed power. To say what a "
            "finished study can tell, give the confidence interval of the effect. A narrow interval around 0 says "
            "much more than any power."
        ),
        use_when=(
            "The number of people is fixed, and you want to know what the study can find.",
            "You want to see how power grows with the number of people.",
            "You are checking a plan before the study starts.",
        ),
        not_when=(
            "The study is over. Power worked out from the effect found adds nothing; report the interval from "
            "table.compare_averages_of (chapter 4).",
            "You want the number needed for a given power. Use sdata.find_how_many_needed (this chapter).",
            "The values will be lopsided and you know their shape. Use drawing_from= (this chapter).",
            "The spread is not truly known beforehand. Leave out test_method=\"z\" and use the t-test plan (this "
            "chapter).",
        ),
        code=("help:sdata.find_chance_of_finding", 'underneath:sdata.find_chance_of_finding test_method="z"'),
        reading=(
            "With 20 values in each group, the study has a 33.8 % chance of finding a difference of 0.5 standard "
            "deviations. So it would miss a real difference of that size about two times in three. The note points "
            "to find_how_many_needed, because this is below the usual 80 %. The next lines are for the "
            "Mann-Whitney test, from 10,000 made-up studies with seed 1. With 20 values in each group, the test "
            "found the difference in 32.5 % of them. With 40 in each group, it found it in 57.9 %. Doubling the "
            "study did not double the power. The interval after each percent shows the Monte Carlo error: the "
            "wobble from making only 10,000 studies. With other "
            "seeds, these percents moved by about one percentage point. The last line is the z-test, for a spread "
            "known beforehand, such as that of a long-used lab instrument. It is one-sided, because the direction "
            "was fixed before the data (chapter 4). With 40 values in each group and a one-sided test, the power for 0.4 "
            "standard deviations is 55.7 %. In a report, write it like this. \"With 20 participants per group, "
            "the study will have 33.8 % power. That is the chance to detect a difference of 0.5 standard "
            "deviations.\""
        ),
        references=("cohen1988", "hoenig2001", "arnold2011"),
        terms=("post hoc power", "Monte Carlo error"),
        further=(
            "Say you can only get 20 people in each group. You can still ask what chance the study has. That chance "
            "is the power.",
            "A power of one in three means this. If the gap is real, two studies out of three like yours will miss "
            "it. They will end with a large p-value, and people may wrongly think there is no gap.",
            "Power is a plan, made before the data come in. Once the study is done, power has nothing more to say. "
            "Some programs still print power worked out from the gap you found. That number is only the p-value in "
            "other clothes. When the p-value is large, that power is always low.",
            "After a study, look at the confidence interval instead. It shows which gaps fit the data. A narrow "
            "interval says a lot, even when the p-value is large. A wide one says the study was too small to tell.",
        ),
    ),
    # ---------------------------------------------------------------- how many: percents and intervals
    Entry(
        keys=('sdata.find_how_many_needed test_method="cohen\'s h"',),
        checklist=("U03", "U05"),
        title="How many for two percents or a table of counts: Cohen's h and the chi-square plan",
        question="About 30 % of patients get an infection now. How many patients do I need to find a drop to 15 %?",
        idea=(
            "For yes or no outcomes, give the two percents you expect, with percents=[30, 15]. "
            "for_test=\"compare_counts\" plans the test of two percents. The answer depends on both percents, not "
            "only on their gap. A drop from 30 % to 15 % is easier to find than one from 60 % to 45 %. Percents "
            "near the middle wobble most. Without test_method=, simplydata uses the formula of R's power.prop.test(). "
            "test_method=\"cohen's h\" uses Cohen's h instead (chapter 3). It puts the gap on a scale made for "
            "percents, and plans a z-test. The two give nearly the same answer. Use the one your field uses. For a "
            "larger cross table, such as three wards and three outcomes, give groups=(3, 3) and Cohen's w as "
            "effect_size=. That plans the chi-square test of chapter 6. Cohen's w is hard to guess, so try a few "
            "values and see how the answer moves. As always, take the percents from earlier studies, or from what "
            "would change practice."
        ),
        use_when=(
            "The outcome is yes or no, and you will compare two groups.",
            "You can say which percents you expect in each group.",
            "You will test a larger cross table of counts, and can give Cohen's w.",
        ),
        not_when=(
            "The same people are counted twice, such as before and after. McNemar's test needs its own plan, which "
            "simplydata does not have yet; chapter 4 runs the test with table.compare_before_and_after.",
            "You want a percent known to within a few points, not a test. Use interval_width= (this chapter).",
            "The outcome is a number of events over time. Use rates= (this chapter).",
            "You want to show that two percents are the same. Use same_within= (this chapter).",
        ),
        code=('underneath:sdata.find_how_many_needed test_method="cohen\'s h"',),
        reading=(
            "To find 30 % against 15 %, Cohen's h is 0.364. You need 119 values in each group, 238 in all. That is "
            "for 80 % power, with a two-sided z-test at 0.05. \"Both tails count\" means a gap in either direction "
            "counts as found, as in R's pwr package. By Cohen's guide, this h lies between a small and a medium "
            "effect. Without test_method=, the same call uses the formula of R's power.prop.test(). Its answer is "
            "very close. Note what 238 patients buy. They give an 80 % chance to find a drop to 15 %. If the true "
            "drop is smaller, say to 20 %, the study will likely miss it. So plan with the smallest drop that would "
            "change practice. Add patients for those who will leave the study early. In a report, write it like "
            "this. \"To detect a fall in infections from 30 % to 15 % with 80 % power, 119 patients per group are "
            "needed. The test is two-sided at the 5 % level.\""
        ),
        references=("cohen1988",),
        terms=(),
        further=(
            "Say three patients in ten now get an infection. A new routine might cut that to about one in seven. "
            "You want to know how many patients to follow.",
            "With yes or no answers, each patient gives very little. A count of 3 in 10 could easily be 5 in 10 by "
            "chance. So studies of percents often need hundreds of people.",
            "The answer depends on where the percents lie, not only on the gap. The same gap is harder to see near "
            "the middle, such as from 50 to 35 in 100. Near an end, such as from 30 to 15 in 100, it is easier.",
            "Plan with the smallest drop that would make doctors change what they do. If you plan for a big drop, "
            "and the real drop is small, the study will likely miss it.",
        ),
    ),
    Entry(
        keys=("sdata.find_how_many_needed interval_width=",),
        checklist=("U06",),
        title="How many for a narrow interval: sample size for the width of a confidence interval",
        question="I want to know what share of farms use antibiotics, to within about 5 points either way. How many "
                 "farms must I ask?",
        idea=(
            "Some studies test nothing. They estimate one number, such as a percent, and want it to be precise. "
            "Then plan the width of the confidence interval, not the power. interval_width=10 asks for a 95 % "
            "interval 10 percentage points wide, from end to end. That is about 5 points either side. Give the "
            "percent you expect with percents=[30]. Percents near 50 % need the most values, and percents near 0 "
            "or 100 % need fewer. If you have no idea, plan with 50 %. That is the safe choice. simplydata uses "
            "the Wilson interval, which keeps its promise better than the simple textbook interval. For an "
            "average, give spread= instead of percents=. The width then depends on the spread, so take it from "
            "earlier studies. Two warnings go with the answer. It gives an interval of about that width, but in "
            "many real studies it comes out a little wider. And the plan assumes a simple random sample. A "
            "sample in clusters, such as farms in a few villages, needs more."
        ),
        use_when=(
            "You want to estimate one percent or one average, not test it.",
            "You know how wide an interval would be useful.",
            "The rows will be a simple random sample of the population.",
        ),
        not_when=(
            "You want to compare two groups. Use sdata.find_how_many_needed with percents=[30, 15] (this "
            "chapter).",
            "The rows come in clusters, such as farms in villages. Allow for the design effect, as in_clusters_of= "
            "does for tests (this chapter).",
            "You have no idea of the percent. Plan with percents=[50], the safest choice (this chapter).",
        ),
        code=("underneath:sdata.find_how_many_needed interval_width=",),
        reading=(
            "For a 95 % interval 10 percentage points wide, around a percent near 30 %, you need 320 values. The "
            "interval is the Wilson interval, worked out by R's presize package. So with 320 farms, a share near "
            "30 % is known to within about 5 points either way. The number is rounded up, as always. Before you "
            "trust it, check the percent you planned with. If the true share is nearer 50 %, 320 farms give a "
            "wider interval. If it is nearer 10 %, they give a narrower one. Halving the width needs about four "
            "times as many values. That is the same rule as for power: precision is costly. The plan also assumes "
            "that every farm answers. If some will not, ask more, and think about whether those who do not answer "
            "differ. In a report, write it like this. \"We will ask 320 farms. If about 30 % use antibiotics, this "
            "gives a 95 % Wilson interval about 10 percentage points wide.\""
        ),
        references=("brown2001", "haynes2021"),
        terms=("Wilson interval",),
        further=(
            "Not every study asks whether two groups differ. Some only want to know one number well. What share of "
            "farms use a drug? What is the usual blood sugar in a town?",
            "For such a study, the aim is a narrow interval. A share of 30 %, give or take 20 points, tells you "
            "little. A share of 30 %, give or take 2 points, tells you a lot.",
            "The width shrinks as you ask more people, but slowly. To make it half as wide, you must ask four times "
            "as many.",
            "So decide first how narrow the interval must be to be useful. Then find how many people that takes.",
        ),
    ),
    Entry(
        keys=("sdata.find_how_many_needed based_on=",),
        checklist=("U07",),
        title="How many for a rank test: sample size for the Mann-Whitney test by simulation",
        question="I will compare two groups with the Mann-Whitney test. How many values do I need?",
        idea=(
            "Chapter 4 compared groups by ranks with the Mann-Whitney test. Its power has only rough formulas, "
            "such as Noether's. They need the chance that a value of one group lies above one of the other. You "
            "rarely know that beforehand. So simplydata simulates. based_on=\"ranks\" makes many studies of bell-shaped values that differ by the effect "
            "size. It runs on each the very test that table.compare_averages_of(based_on=\"ranks\") will run. It "
            "counts how often the p-value is below 0.05. Then it finds the smallest number that reaches the power "
            "wanted. The search starts from the t-test answer. Because the studies are random, the answer moves a "
            "little with the seed. with_seed= fixes it, so the same call gives the same answer. tries= sets how "
            "many studies are made, 10,000 by default. More tries give a firmer answer, but take longer. For "
            "bell-shaped values, a rank test needs only a few more values than the t-test. For values with long "
            "tails, it may need fewer. To plan with the shape you expect, use drawing_from= on "
            "find_chance_of_finding."
        ),
        use_when=(
            "You will compare two groups with the Mann-Whitney test, or pairs with Wilcoxon's signed-rank test.",
            "You can give the effect size as a shift in standard deviations.",
            "You accept an answer that moves a little with the seed.",
        ),
        not_when=(
            "You know the values will be lopsided, and know their shape. Use drawing_from= on "
            "sdata.find_chance_of_finding (this chapter).",
            "You will use a t-test. Use sdata.find_how_many_needed without based_on= (this chapter).",
            "You need a quick answer for many plans. Lower tries=, or use the t-test answer as a guide (this "
            "chapter).",
        ),
        code=("underneath:sdata.find_how_many_needed based_on=",),
        reading=(
            "You need about 68 values in each group. That is the smallest number whose simulated power reached 80 %. "
            "With 68 values in each group, the test found the difference in 81 % of 10,000 made-up studies. The "
            "Monte Carlo interval runs from 80.2 to 81.7 %. The t-test needed 64 values for the same difference, "
            "in the first entry of this chapter. So the rank test needs a few more for bell-shaped values. The "
            "seed was 1 (with_seed=1). With other seeds, the answer moved by one or two values, up or down. So "
            "treat 68 as rough, and round up a little. More tries would make it firmer. The note says "
            "the same. Cohen's guide calls this effect medium. In a report, write it like this. \"By simulation "
            "(10,000 studies, seed 1), 68 participants per group give 80 % power for a Mann-Whitney test. The "
            "planned shift is 0.5 standard deviations.\""
        ),
        references=("noether1987", "arnold2011"),
        terms=(),
        further=(
            "Some tests have only rough formulas for power. Rank tests are like this. Their power depends on the shape "
            "of the values, which you seldom know.",
            "So the computer plays the study many times. It makes up two groups that differ by the gap you want. It "
            "runs the test and notes whether the gap was found. It does this ten thousand times.",
            "The share of times the gap was found is the power. Then it tries other group sizes, until the power "
            "is high enough.",
            "Because the made-up groups are random, the answer can move a little from run to run. A fixed seed "
            "makes the same answer each time. More runs make it firmer.",
        ),
    ),
    # ---------------------------------------------------------------- how many: equivalence
    Entry(
        keys=("sdata.find_how_many_needed same_within=", 'sdata.find_how_many_needed for_test="compare_percent_to"',
              "sdata.find_chance_of_finding same_within= (3 groups)"),
        checklist=("U08",),
        title="How many to show that groups are the same: power of equivalence tests",
        question="I want to show that a cheaper treatment works as well as the usual one. How many people do I need?",
        idea=(
            "Chapter 14 tested whether two things are the same, within a margin. Planning such a study needs its own "
            "sums. same_within=5 sets the margin: a difference up to 5 either way counts as the same. The margin "
            "must come from subject knowledge, before the data are seen. It is the largest difference that would "
            "not matter. spread= gives the standard deviation, from earlier studies. simplydata then plans two "
            "one-sided tests. By default it assumes the true difference is 0. That is the most hopeful case. If "
            "you expect a small true difference, give it with difference=. The number then grows fast. A margin "
            "that is not the same both ways, such as same_within=[-3, 5], is also taken. For one percent against a "
            "fixed value, use for_test=\"compare_percent_to\" with percents=[50] and same_within=10. That plans "
            "two one-sided exact binomial tests. For three groups or more, groups= with same_within= plans "
            "Wellek's test, with the margin in standard deviations."
        ),
        use_when=(
            "The aim is to show that two treatments or methods are the same, within a margin.",
            "The margin was fixed from subject knowledge before the study.",
            "You can give the spread, or the percent you expect.",
        ),
        not_when=(
            "You want to show that the groups differ. Use sdata.find_how_many_needed without same_within= (this "
            "chapter).",
            "You have no margin from subject knowledge. Choose one before planning; chapter 14 explains why, with "
            "table.compare_averages_of same_within=.",
            "You expect a true difference near the edge of the margin. Give difference=, and expect a large number "
            "(this chapter).",
        ),
        code=("steps:doc:equivalence - TOSTER", 'underneath:sdata.find_how_many_needed for_test="compare_percent_to"',
              "underneath:sdata.find_chance_of_finding same_within= (3 groups)"),
        reading=(
            "To show that two averages lie within 5 of each other, with a standard deviation of 10, you need 70 "
            "values in each group. That is 140 in all, for 80 % power. It assumes the true difference is 0. The "
            "first entry of this chapter needed 64 per group to find a difference of that size. So showing "
            "sameness needs a few more here. The second answer is for one percent. To show that it lies between "
            "40 % and 60 %, when it is truly 50 %, you need 214 values. The note warns of a saw-tooth. With counts, "
            "a few more values can give a little less power. The third answer gives the power of Wellek's test for "
            "4 groups. With 50 values in each group, the chance to show sameness within 0.4 standard deviations is "
            "56.5 %. That is too low for most studies. In a report, write it like this. \"With 70 participants per "
            "group, two one-sided tests at the 5 % level have 80 % power. They can show equivalence within 5 "
            "units (half a standard deviation), if the true difference is 0.\""
        ),
        references=("schuirmann1987", "lakens2017", "wellek2010"),
        terms=(),
        further=(
            "Most studies try to show that two things differ. Some try to show that two things are the same. A "
            "cheap drug may work as well as a costly one. A new lab test may read the same as the old one.",
            "You can never show that two things are exactly the same. You can only show that they differ by less "
            "than some amount. That amount is the margin. It is set from what matters in your field, before the "
            "study.",
            "Showing sameness takes about as many people as finding a gap the size of the margin, or more. If the "
            "two things really differ a little, it takes many more.",
            "A study that fails to find a gap has not shown sameness. Only a study planned for sameness can show it.",
        ),
    ),
    # ---------------------------------------------------------------- how many: models
    Entry(
        keys=("sdata.find_how_many_needed using=",),
        checklist=("U09",),
        title="How many rows for a model: power of the F test with f-squared",
        question="I will explain the growth of mussels from temperature, salinity and depth. How many rows do I need?",
        idea=(
            "A model of chapter 8 has an F test for a set of columns. Its effect size is the regression "
            "f-squared, written f². It compares what the tested columns explain with what the model leaves unexplained. An f² "
            "of 0.15 means the columns explain 0.15 times as much as is left over. When they are the only columns, "
            "that is an R squared of about 0.13. Cohen called 0.02 small, 0.15 medium and 0.35 large. "
            "for_test=\"explain\" with using= the columns plans this test. Each name counts as one column. A "
            "column of groups with k kinds counts as k - 1, and an interaction counts more. Then give using= as a "
            "number. To plan for columns added to a model that already has others, give against= the columns of "
            "the smaller model, as on table.compare_models. The answer is the number of rows with a value in every "
            "column. Rows with an empty cell are lost, so plan for more. Rules of thumb ask for 10 or 20 rows per "
            "column. A power plan is better, because it starts from the effect you want to find."
        ),
        use_when=(
            "You will fit a model with table.explain and test a set of its columns.",
            "You can say how much the columns should explain, as f² or R squared.",
            "The outcome is a number.",
        ),
        not_when=(
            "The outcome is yes or no. Use outcome=\"yes or no\" (this chapter).",
            "The rows come in groups, such as pupils in schools. Simulate with by_running= on "
            "sdata.find_chance_of_finding (this chapter).",
            "You will compare group averages only. Use groups= for a one-way ANOVA (this chapter).",
        ),
        code=("underneath:sdata.find_how_many_needed using=",),
        reading=(
            "To find an f² of 0.15 for the three columns, you need 77 rows. That is for 80 % power and the F test "
            "at 0.05. The sentence names the columns: temperature, salinity and depth. It also says what 0.15 "
            "means: the tested columns explain 0.15 times as much as the model leaves unexplained. Cohen's guide "
            "calls this medium. The note says each name counts as one column. If depth were a column of three "
            "kinds, it would count as two. Then you would give using=4, and the number would grow a little. The "
            "77 rows must each have a value in every column. If some rows will have empty cells, plan for more. "
            "In a report, "
            "write it like this. \"For an F test of three predictors, 77 complete rows give 80 % power at the 5 % "
            "level. The planned effect is an f² of 0.15.\""
        ),
        references=("cohen1988", "faul2009"),
        terms=("regression f-squared",),
        further=(
            "A model with several columns can be tested as a whole. Do these columns, taken together, tell us "
            "anything about the outcome?",
            "The size of the effect is how much the columns explain, next to what is left. If they explain a lot, "
            "few rows are enough to see it. If they explain a little, many rows are needed.",
            "Each extra column costs a little. A model with many columns needs more rows than a model with few, for "
            "the same effect.",
            "Old rules say ten or twenty rows for each column. They are a rough guide. A plan based on the effect "
            "you care about is better.",
        ),
    ),
    Entry(
        keys=("sdata.find_how_many_needed outcome=",),
        checklist=("U11",),
        title="How many for a yes-or-no model: power of logistic regression",
        question="I will relate a yes-or-no outcome to a dose with logistic regression. How many people do I need?",
        idea=(
            "Chapter 10 fitted logistic regression for yes or no outcomes. To plan it, give for_test=\"explain\" and "
            "outcome=\"yes or no\". Name the column with using=. Give percents= the percent with the outcome at the "
            "average of the column. effect_size= is the odds ratio for one standard deviation more of the column. "
            "The plan assumes that the column is bell-shaped. Here the dose differs from person to person, roughly "
            "in a bell shape. The odds ratio per standard deviation is not the one "
            "most papers give. Papers often give it per unit, such as per mg. The printout shows how to turn one "
            "into the other. simplydata uses Demidenko's formula, with G*Power's variance correction. It gives the "
            "same answer as G*Power, a common program. An older formula, Hsieh's, is simpler but less accurate. In "
            "the G*Power manual's example, it gave a smaller number. A plan that is too small leaves the study short of power. This plan is for one column. For "
            "several columns at once, simulate the study with by_running= on find_chance_of_finding."
        ),
        use_when=(
            "The outcome is yes or no, and you will fit a logistic regression.",
            "The main column is a number that is roughly bell-shaped.",
            "You can say the percent with the outcome at its average, and the odds ratio you want to find.",
        ),
        not_when=(
            "The main column is two groups. Use percents= with for_test=\"compare_counts\" (this chapter).",
            "Several columns matter together. Simulate with by_running= on sdata.find_chance_of_finding (this "
            "chapter).",
            "The column is very lopsided. Simulate with by_running= (this chapter).",
            "The outcome is a count of events. Use rates= (this chapter).",
        ),
        code=("underneath:sdata.find_how_many_needed outcome=",),
        reading=(
            "To find an odds ratio of 1.5 per standard deviation of dose, you need 337 values. Half the people "
            "have the outcome at the average dose, as percents=[50] says. The power asked for is 95 %, not 80 %. "
            "That is one reason the number is large. The test is two-sided, at 0.05. The method line names "
            "Demidenko's formula, as G*Power uses it. The note says dose is taken to be bell-shaped. It also shows "
            "how to turn an odds ratio per unit into one per standard deviation. An odds ratio of 1.02 per mg, "
            "with a standard deviation of 20 mg, is about 1.49 per standard deviation. So a small odds ratio per "
            "unit can be a sizeable one per standard deviation. If dose is lopsided, the formula can be off. Then "
            "simulate instead. In a report, write it like this. \"An odds ratio of 1.5 per standard deviation of "
            "dose needs 337 participants. This assumes 50 % events at the mean dose. Power is 95 % at the 5 % "
            "level (Demidenko's method).\""
        ),
        references=("demidenko2007", "hsieh1998", "faul2009", "gpower_manual"),
        terms=(),
        further=(
            "Logistic regression links a yes or no outcome to a number, such as a dose. The answer is an odds ratio. "
            "It says how the odds of yes change as the dose goes up.",
            "To plan, you need two guesses. How common is yes at the usual dose? And how much do the odds change "
            "when the dose goes up by a typical step?",
            "The typical step here is one standard deviation of the dose. Papers often give the change per unit "
            "instead, such as per mg. These are easy to mix up, so check which one you have.",
            "Outcomes that are rare need more people. A study where yes is one in two needs fewer than one where "
            "yes is one in twenty.",
        ),
    ),
    Entry(
        keys=("sdata.find_how_many_needed rates=", "sdata.find_how_many_needed extra_spread="),
        checklist=("U12",),
        title="How many for two rates: power for a rate ratio, Poisson and negative binomial",
        question="Infections happen at 0.3 per patient each year now. How many patients do I need to find a drop to "
                 "0.2?",
        idea=(
            "Chapter 6 compared rates: events per unit of time. To plan such a study, give for_test=\"compare_rates\" "
            "and rates=[0.3, 0.2]. time= says how long each person is followed, in the units of the rates. Longer "
            "follow-up gives more events, so fewer people are needed. The plan uses the test of the ratio of the two "
            "rates. It assumes Poisson counts, where the spread of the counts matches their average. Real counts "
            "often spread more. Some people have many events, and most have none. This is overdispersion (chapter "
            "10). Then give outcome=\"counts that vary a lot\" and extra_spread=. The extra spread is the negative "
            "binomial's alpha: 1 divided by the theta of chapter 10, and 0 means Poisson. Take it from earlier "
            "data. More spread needs more people, often many more. "
            "rates=[0.3] with difference=0.1 plans a test of the difference of two rates instead. same_within= "
            "plans their equivalence. statsmodels gives the power at each number. So simplydata tries whole "
            "numbers until the power reaches the target."
        ),
        use_when=(
            "The outcome is a count of events over a known time, such as infections per year.",
            "You will compare two groups by their rates.",
            "You can say the rates you expect, and how long each person is followed.",
        ),
        not_when=(
            "Each person either has the event or not, and time does not matter. Use percents= (this chapter).",
            "You care about the time until a first event. Use for_test=\"compare_survival\" (this chapter).",
            "The counts spread more than their average, and you plan as if they did not. Add extra_spread= (this "
            "chapter).",
        ),
        code=("underneath:sdata.find_how_many_needed rates=", "underneath:sdata.find_how_many_needed extra_spread="),
        reading=(
            "The first answer is for Poisson counts. To find a rate ratio of 1.5, from 0.3 against 0.2, you need 199 "
            "patients in each group, 398 in all. The note says each patient is followed for 2 units of time. "
            "Follow each one for 1 unit, and you need about twice as many. The second answer is for counts that "
            "vary more, with the extra spread named in the sentence. Its patients are also followed for 2 units "
            "of time. You need 247 patients in each group, against 199 for Poisson counts. So the extra spread of "
            "0.5 costs 48 patients in each group. The last note says that extra_spread= is alpha, 1 divided by "
            "theta. Both are for 80 % power and a two-sided test at "
            "0.05. Take the extra spread from earlier data of the same kind. A guess that is too low gives a study "
            "that is too small. In a report, write it like this. \"To detect a fall in the rate from 0.3 to 0.2 "
            "per patient-year, 199 patients per group give 80 % power. Each is followed for two years.\""
        ),
        references=("zhu2014", "sm_power_poisson_ratio", "sm_power_negbin_ratio"),
        terms=(),
        further=(
            "A rate counts events over time, such as falls per person each year. A person followed for two years "
            "can fall more often than one followed for one year.",
            "So the size of a rate study depends on people and on time. Following people longer gives more events. "
            "More events make the gap easier to see.",
            "Counts of events often vary more than the simplest model expects. Most people have none, and a few "
            "have many. This extra spread hides the gap, so more people are needed.",
            "Take the extra spread from earlier data like yours. Programs give it in two ways, one the inverse of "
            "the other, so check which one you have. If you leave it out when it is there, the study will be too "
            "small.",
        ),
    ),
    Entry(
        keys=("sdata.find_how_many_needed for_test=", "sdata.find_how_many_needed test_method="),
        checklist=("U13",),
        title="How many for a survival study: events by Schoenfeld's and Freedman's formulas",
        question="I plan a trial in which the outcome is the time to relapse. How many people do I need?",
        idea=(
            "Chapter 11 compared survival curves with the log-rank test. Its power depends on the number of events, "
            "not of people. A trial of 1,000 people with 10 relapses tells little. So for_test=\"compare_survival\" "
            "first finds the events needed. effect_size= is the hazard ratio you want to find, such as 0.7. Then "
            "the event happens 0.7 times as often, at any moment, in the first group. simplydata uses Schoenfeld's "
            "formula for the events. Then it turns events into people. Give percents= the percent of each group "
            "you expect to have the event during the study. test_method=\"freedman\" uses Freedman's formula, an "
            "older classic. It also works through the events, and gives slightly larger numbers. Both formulas assume that the "
            "hazard ratio stays the same over time (chapter 11). They also plan no time for recruitment, and "
            "nobody lost to follow-up. Real trials lose people, so add a margin for those who leave early. The "
            "share with the event is the hardest number to guess. It depends on how long people are followed."
        ),
        use_when=(
            "The outcome is the time until an event, and some people will be censored.",
            "You will compare two groups with the log-rank test or a Cox model.",
            "You can say the hazard ratio to find, and the share of each group with the event.",
        ),
        not_when=(
            "The hazard ratio will change over time, such as a treatment that works only at first. Simulate with "
            "by_running= on sdata.find_chance_of_finding (this chapter).",
            "Every person is followed for the same time, and only whether the event happened matters. Use "
            "percents= (this chapter).",
            "You want to look at the data before the end and maybe stop early. sdata.find_how_many_needed plans "
            "one final look only; group sequential plans are among the gaps of this chapter.",
        ),
        code=("underneath:sdata.find_how_many_needed for_test=", "underneath:sdata.find_how_many_needed test_method="),
        reading=(
            "To find a hazard ratio of 0.7, Schoenfeld's formula needs 247 events. If 30 % of the first group and "
            "40 % of the second have the event, that is 35 % of everyone. Then 247 events need 706 people, 353 in "
            "each group. The note says what the plan leaves out. It assumes the hazard ratio stays the same over "
            "time. It plans no time to recruit, and nobody lost to follow-up. Freedman's formula gives 361 people "
            "in each group, 722 in all. That is a little more than Schoenfeld's 706. Either is fine to report, but "
            "say which. Keep the events in view. If fewer people have the event than planned, the study needs "
            "longer follow-up, not only more people. In a report, write it like this. \"To detect a hazard ratio "
            "of 0.7 with 80 % power, 247 events are needed (two-sided log-rank test at 5 %, Schoenfeld). With 30 % "
            "and 40 % events expected, this means 706 participants.\""
        ),
        references=("schoenfeld1983", "freedman1982", "powersurvepi"),
        terms=("Schoenfeld's formula", "Freedman's formula"),
        further=(
            "In a survival study, the facts come from the events. A trial where few people relapse tells you little, "
            "however many people it has.",
            "So the plan starts with events. How many relapses must the study see, to find a drop in risk of the "
            "size you care about?",
            "Then it turns events into people. If one in three people will relapse during the study, you need about "
            "three people for each event.",
            "Real trials take time to recruit, and some people leave early. Their events are never seen. So plan "
            "for more people, or a longer study, than the bare answer.",
        ),
    ),
    Entry(
        keys=("sdata.find_how_many_needed in_clusters_of=",),
        checklist=("U15",),
        title="How many when rows come in clusters: the design effect",
        question="Whole classes will get the new lesson plan or the old one, and 10 pupils of each class take the "
                 "test. How many pupils do I need?",
        idea=(
            "Say a new lesson plan is tried on whole classes. Such a study is a cluster randomised trial. Pupils "
            "of one class share a teacher and a room, so "
            "they are alike. Each extra pupil from the same class adds less than a pupil from another class. The "
            "intraclass correlation, or ICC, measures how alike they are (chapter 12). The design effect says how "
            "much bigger the study must be. It is 1 + (m - 1) x ICC, where m is the size of a cluster. With 10 "
            "pupils in each class and an ICC of 0.05, it is 1.45. So you need almost half as many again as for "
            "independent pupils. in_clusters_of=10 and alike_within_clusters=0.05 add this to the plan. simplydata then rounds "
            "up to whole clusters. Even a small ICC matters when the clusters are large. Take the ICC from earlier "
            "studies of the same kind. With few clusters, the design effect is too hopeful. The printout then "
            "says so, and advises a simulation. Clusters of unequal size need more people still."
        ),
        use_when=(
            "Whole groups, such as classes, wards or farms, get the treatment.",
            "Rows are measured in clusters that are alike, even without a treatment.",
            "You can give the cluster size and the ICC from earlier studies.",
        ),
        not_when=(
            "Each person gets the treatment on their own, and people are not grouped. Leave out in_clusters_of= "
            "(this chapter).",
            "The clusters differ a lot in size, or are few. Simulate with by_running= on "
            "sdata.find_chance_of_finding (this chapter).",
            "You are analysing data already collected in clusters. Use grouped_by= in table.explain (chapter 12).",
        ),
        code=("underneath:sdata.find_how_many_needed in_clusters_of=",),
        reading=(
            "Without clusters, you would need 64 values in each group. The ICC is 0.05, so each class of 10 counts "
            "as about 6.9 independent pupils. The design effect is 1.45. So you need 93 pupils in each group. "
            "In whole classes, that is 10 classes of 10 in each group, or 100 pupils. With 10 classes in each "
            "group, the printout gives no warning about few clusters. With fewer, it would advise a simulation "
            "with by_running=. The first note says unequal classes need more. The analysis must "
            "allow for the classes too. Use grouped_by= in table.explain (chapter 12). In a report, write it like "
            "this. \"Allowing for 10 pupils per class with an ICC of 0.05, 93 pupils per group are needed. That "
            "is 10 classes of 10 per group, 100 pupils.\""
        ),
        references=("donner1981", "campbell2012", "eldridge2006"),
        terms=("cluster", "cluster randomised trial", "design effect"),
        further=(
            "Picture a school study. Pupils in one class share a teacher, a room and a timetable. So their marks "
            "tend to be alike.",
            "Ask twenty pupils from one class, and you learn less than from twenty pupils of twenty classes. Part "
            "of what you hear is the same story twenty times.",
            "The design effect says how much less. It grows with the size of each class, and with how alike its "
            "pupils are. Even a small likeness counts when the classes are big.",
            "So a study of whole classes needs more pupils than a study of single pupils. It also needs enough "
            "classes. A few big classes are not enough, however many pupils they hold.",
        ),
    ),
    Entry(
        keys=("sdata.find_chance_of_finding drawing_from=", "sdata.find_chance_of_finding by_running="),
        checklist=("U16",),
        title="Power for any plan: power by simulation",
        question="My values will be lopsided, and no formula fits my plan. What chance does my study have?",
        idea=(
            "Every formula in this chapter rests on assumptions, such as bell-shaped values. When they do not hold, "
            "simulate. Make up many studies like yours, run the test on each, and count how often it finds the "
            "effect. That share is the power. drawing_from= takes two distributions made with sdata.distribution "
            "(chapter 2). Here the values are lognormal: lopsided, with a long right tail. simplydata draws "
            "values_per_group= values from each, 10,000 times. It runs the test that compare_averages_of runs, "
            "Welch's t-test. based_on=\"ranks\" gives the Mann-Whitney test instead. For any design at all, write "
            "a function that makes one study and gives back its p-value. by_running= runs it once for each seed and "
            "counts the p-values below 0.05. That covers clusters, several columns or empty cells, whatever the "
            "plan needs. The answer always has a Monte Carlo error: the wobble from making only so many studies. "
            "More tries make it smaller. The seed fixes the answer, so it can be repeated."
        ),
        use_when=(
            "The values will not be bell-shaped, and you can say what shape they will have.",
            "No formula fits the test or the design you plan.",
            "You can write the analysis as a function that gives back a p-value.",
        ),
        not_when=(
            "A formula fits your plan. Use sdata.find_how_many_needed (this chapter); it is faster, and has no Monte "
            "Carlo error.",
            "You cannot say what shape the values will have. A simulation is only as good as the shapes you give; "
            "try several with sdata.distribution (chapter 2).",
            "The study is over. Simulated power from the effect found adds nothing; report the interval of "
            "table.compare_averages_of (chapter 4).",
        ),
        code=("underneath:sdata.find_chance_of_finding drawing_from=",),
        reading=(
            "In 10,000 made-up studies with 20 values in each group, Welch's t-test found the difference in 22.1 % "
            "of them. The Monte Carlo interval runs from 21.3 to 23 %. So a study of this size would miss this "
            "difference most of the time. The method line names the two lognormal distributions. Their log "
            "averages are 0 and 0.5, with a log standard deviation of 1. The seed was 1 (with_seed=1). With other "
            "seeds, the power moved by less than one percentage point. For lopsided values like these, a rank test "
            "may do better. Try based_on=\"ranks\" with the same distributions, and compare. To see how power "
            "grows, give a list such as values_per_group=[20, 40, 60]. In a report, write it like this. \"By "
            "simulation, 20 participants per group give 22.1 % power for Welch's t-test. We used 10,000 made-up "
            "studies with lognormal values (seed 1).\""
        ),
        references=("arnold2011",),
        terms=(),
        further=(
            "A formula for power is a shortcut. It works when the values follow the shape it expects, often the bell "
            "shape.",
            "When they do not, you can play the study out instead. Tell the computer what the values will look like "
            "in each group. It makes up a study, runs the test, and notes the p-value.",
            "Do this ten thousand times. The share of studies with a small p-value is the power.",
            "This works for any plan, however odd. The price is a small wobble in the answer, because the studies "
            "are made up at random. More runs make the wobble smaller.",
        ),
    ),
    # ---------------------------------------------------------------- picking rows and making lists
    Entry(
        keys=(),
        checklist=("V01", "V02"),
        title="Picking rows at random: simple and stratified random samples",
        question="I can only measure some of the rows on my list. How do I pick them so that the sample is fair?",
        idea=(
            "A sample tells you about a population only if it was picked fairly. The surest way is chance. In a "
            "simple random sample, every row of the list has the same chance to be picked. "
            "table.keep_random_rows(10, with_seed=1) keeps 10 rows picked at random, and drops the others. The "
            "seed makes the same pick again, so others can check it. Sometimes the list has groups that differ, "
            "such as classes or regions. A simple random sample may then miss a small group, or hold too many of "
            "one. A stratified random sample picks from each group on its own. for_each_group_in=\"ward\" keeps "
            "the same number from each ward. percent= keeps the same share of each group instead. Each group is a "
            "stratum (chapter 11). When groups are sampled at different rates, each row stands for a different "
            "number of rows in the population. Its weight says how many. Then the survey words at the end of this "
            "chapter give fair answers. keep_random_rows changes the table, and table.undo() takes it back."
        ),
        use_when=(
            "You have a list of the population, and can measure only some of it.",
            "You want every row to have a known chance of being picked.",
            "The list has groups, and every group must be in the sample.",
        ),
        not_when=(
            "You want to decide who gets which treatment. Use sdata.make_random_assignments (this chapter).",
            "Groups were sampled at different rates. Analyse with table.use_survey_design and its weights (this "
            "chapter).",
            "The list has one row per measurement, not per person. Then table.keep_random_rows picks measurements; "
            "pick from a list with one row per person instead (this chapter).",
        ),
        code=("help:table.keep_random_rows", "underneath:table.keep_random_rows for_each_group_in="),
        reading=(
            "The first part keeps 10 of the 54 rows, at random. The table \"marks\" has one row for each child and "
            "subject. So this is a sample of rows, not of children: Kofi turns up three times. To sample children, "
            "pick from a list with one row per child. The second part uses the table \"clinic\", with one row "
            "per patient. It keeps 5 random patients from each ward, 10 of 200. Each ward is a stratum, and each "
            "gets exactly 5 patients. A simple random sample of 10 could, by bad luck, hold few from one ward. The "
            "seed was 1 in both parts. Another seed picks other rows, by the same fair rule. Here the two wards "
            "have 100 patients each, so each patient has the same chance. With groups of unequal size, the chances differ, and the analysis needs "
            "weights. The printout notes that the table was changed. In a report, write it like this. \"We drew a "
            "stratified random sample of 5 patients from each ward (seed 1, simplydata keep_random_rows).\""
        ),
        references=("lumley2010",),
        terms=("simple random sample", "stratified random sample"),
        further=(
            "A sample stands in for a larger group. It can only do that if it was picked fairly. The fairest way is "
            "to let chance pick, like drawing names from a hat.",
            "If you pick by hand, you may pick without meaning to. You may choose the farms near the road, or the "
            "people who answer the phone. They may differ from the rest.",
            "Sometimes the list has groups, such as towns. A draw from the whole list can miss a small town by bad "
            "luck. So you draw from each town on its own. That is a stratified sample.",
            "Write down the seed. Then anyone can make the same draw again and check it.",
        ),
    ),
    Entry(
        keys=("sdata.make_random_assignments",),
        checklist=("V03",),
        title="Who gets which treatment: randomisation lists in permuted blocks",
        question="In my trial, who should get the new treatment and who the old one?",
        idea=(
            "In a randomised trial, chance decides who gets which treatment (chapter 4). Then the groups differ only "
            "by chance at the start, in what you measured and what you did not. The order must be fixed before the "
            "first person is recruited. make_random_assignments makes such a list. how_many= is the number of "
            "places, and groups= the treatments. Plain coin tosses can leave the groups unequal in size, mostly in a "
            "small trial. Permuted blocks prevent that. In a block of 4, two places go to A and two to B, in a random "
            "order. So after every block the groups are the same size. But blocks of one fixed size can be guessed. "
            "A recruiter who saw A, A and B in a block of 4 knows the next is B. So simplydata mixes blocks of "
            "random sizes. That makes guessing harder, but not impossible. In an open trial, larger blocks, such "
            "as 6 and 10, are safer. for_each_of= makes a separate list for each centre: stratified "
            "randomisation. Keep the list hidden from the people who recruit, for example with numbered, opaque, "
            "sealed envelopes, or better, a central phone line or website. This is allocation concealment. simplydata makes only block lists, not plain "
            "coin tosses."
        ),
        use_when=(
            "You are planning a randomised trial, and need the list before recruiting starts.",
            "You want the groups to stay about the same size all the way through.",
            "The trial has several centres, and each needs its own list.",
        ),
        not_when=(
            "Whole groups, such as classes, get the treatment. Make the list for the classes, not the pupils, and "
            "plan with in_clusters_of= (this chapter).",
            "You want to pick a sample from a list, not give treatments. Use table.keep_random_rows (this "
            "chapter).",
            "You are laying out plots or tanks for an experiment. Use sdata.make_design_table (this chapter).",
        ),
        code=("help:sdata.make_random_assignments",),
        reading=(
            "The first list asked for 60 places for A and B, in random blocks of 6 and 10. The last block is "
            "completed, so the list is 66 places long. Each block holds A and B equally often. The next line says "
            "to keep the list from the people who recruit. with_seed=1 makes the same list again, in R 3.6.0 or "
            "newer. The second call makes one list for Bergen and one for Oslo. Each asked for 40 places. Each "
            "list is 42 places long, 84 in all. Use the places in order, from number 1. simplydata chose the block "
            "sizes 4 and 6 here, because none were given. Its note says that larger blocks are safer in an open "
            "trial. The book shows only the notes. The word gives back the list as a table. Each place has a "
            "number, a block, the block size and a group. Print it or save it, and hand it to someone who does not "
            "recruit. In a report, write it like this. \"Participants were allocated 1:1 in permuted blocks of "
            "random size 6 and 10 (seed 1).\""
        ),
        references=("schulz2002gen", "schulz2002conceal", "efird2011"),
        terms=("randomisation list", "permuted block", "stratified randomisation", "allocation concealment"),
        further=(
            "In a fair trial, chance decides who gets the new treatment. Then the two groups start out alike, apart "
            "from luck. Then a gap at the end comes from the treatment or from chance. The test says how often "
            "chance alone would give a gap this big or bigger.",
            "The list must be made before the first person joins. If staff choose, they may give the new drug to "
            "the people they think will do well.",
            "Blocks keep the groups the same size along the way. But if every block has four places, a nurse can "
            "work out the last one. So the blocks come in sizes that change at random. That makes guessing harder, "
            "though not impossible.",
            "Keep the list away from the staff who sign people up. They must not know what comes next. Otherwise "
            "they could steer who joins when.",
        ),
    ),
    Entry(
        keys=("sdata.make_design_table", 'sdata.make_design_table of_kind="randomised blocks"'),
        checklist=("V04",),
        title="A table of runs for an experiment: full factorial, completely random and randomised blocks",
        question="I will test two temperatures and two salinities, three times each. In what order should I run the "
                 "tanks?",
        idea=(
            "An experiment tries treatments on plots, tanks or animals. A full factorial design tries every "
            "combination of the factors. Two temperatures and two salinities give 4 combinations. make_design_table lists them, "
            "each repeated as often as repeats= says. Repeats must be true replicates: separate tanks, not readings "
            "from one tank (chapter 12). The order matters too. Tanks near a window, or runs late in the day, may "
            "differ. If all the warm tanks sit by the window, warmth and window are mixed up. So the word puts the "
            "runs in a random order. This is a completely randomised design. Sometimes the plots fall into groups "
            "that differ, such as days or benches. of_kind=\"randomised blocks\" makes each repeat a block: a "
            "randomised block design. Each block holds every combination once, in its own random order. Then differences between days drop out "
            "of the comparison. Analyse a block design with the block in the model (chapter 8). The table also has "
            "a column \"standard order\", which numbers the combinations as design textbooks do."
        ),
        use_when=(
            "You will try every combination of two or more factors.",
            "You can repeat each combination on separate plots, tanks or animals.",
            "The plots are alike, or fall into blocks such as days or benches.",
        ),
        not_when=(
            "The plots differ in two directions, such as rows and columns of a field. Use of_kind=\"latin square\" "
            "(this chapter).",
            "One factor is hard to change on small plots. Use of_kind=\"split plot\" (this chapter).",
            "You need only some of the combinations, because there are too many. Fractional designs are among the "
            "gaps of this chapter; for numeric inputs see sdata.make_spread_out_points (this chapter).",
            "You are giving treatments to people as they join a trial. Use sdata.make_random_assignments (this "
            "chapter).",
        ),
        code=("underneath:sdata.make_design_table", 'underneath:sdata.make_design_table of_kind="randomised blocks"'),
        reading=(
            "The first table has 12 plots: the 4 combinations, each 3 times. The plots come in one random order. "
            "Work through them in the order of the column \"plot\". The note says the random order spreads unknown "
            "differences evenly over the treatments. \"standard order\" numbers the combinations the way textbooks "
            "list them, with the first factor changing fastest. The seed was 1. It uses R's Mersenne-Twister "
            "generator. An R user gets the same layout from agricolae with kinds=\"Mersenne-Twister\". The second table also has 12 plots, but in 3 blocks. "
            "Each block holds each combination once, in its own random order. Use one block per day, or per bench. "
            "The book shows only the notes. The word gives back the design as a table, one row per plot. Save it "
            "before the experiment starts, and record the results beside it. In a report, write it like this. "
            "\"The 2 x 2 factorial was run in 3 randomised complete blocks, one per day. The layout came from R "
            "agricolae (seed 1).\""
        ),
        references=("casler2015", "hurlbert1984"),
        terms=("factor (of an experiment)", "full factorial design", "replicate", "completely randomised design",
               "randomised block design"),
        further=(
            "An experiment asks what happens when you change something on purpose. The things you change are the "
            "factors, such as heat and salt.",
            "A full factorial tries every mix of them. Two temperatures and two salt levels make four mixes.",
            "Each mix needs its own tanks, more than one. One tank read three times is still one tank.",
            "The order of the tanks should be left to chance. If all warm tanks sit by the window, you cannot tell "
            "heat from sun.",
            "When the tanks come in groups that differ, such as days, put every mix in each group. Then the days "
            "drop out of the comparison.",
        ),
    ),
    Entry(
        keys=('sdata.make_design_table of_kind="latin square"', 'sdata.make_design_table of_kind="split plot"'),
        checklist=("V06",),
        title="Layouts for two directions and hard-to-change factors: Latin square and split plot",
        question="My greenhouse is warmer at one end and lighter on one side. How do I lay out four varieties?",
        idea=(
            "Sometimes plots differ in two directions at once. A field may be wetter at the bottom and windier on "
            "the left. A Latin square handles both. Picture the plots as a grid of rows and columns. Each variety "
            "appears once in every row and once in every column. So no variety gets more of the wet rows or the "
            "windy columns. of_kind=\"latin square\" makes one, with rows and columns in random order. It needs one "
            "factor with 3 levels or more, and as many rows and columns as levels. Some factors are hard to change "
            "on small plots, such as irrigation. A split plot puts them on whole plots. Each whole plot is then "
            "split into parts for the other factor. of_kind=\"split plot\" with whole_plots=\"irrigation\" does "
            "this. The whole plots sit in randomised blocks. A split plot has two sizes of error: one between whole "
            "plots and one between their parts. So it must be analysed as a split plot. A plain analysis would make "
            "the irrigation effect look far too sure."
        ),
        use_when=(
            "The plots differ in two directions, such as rows and columns of a field or a greenhouse.",
            "One factor can only be changed on large plots, such as irrigation or a ploughing method.",
            "You can analyse the result with the layout in the model.",
        ),
        not_when=(
            "The plots differ in one direction only. Use of_kind=\"randomised blocks\" (this chapter).",
            "You have two factors for a Latin square. Make one factor of their combinations, such as 4 mixes for a "
            "2 x 2, and give it to sdata.make_design_table (this chapter).",
            "Both factors can be changed on small plots. A split plot then only loses power on the whole-plot "
            "factor; use of_kind=\"randomised blocks\" (this chapter).",
        ),
        code=('underneath:sdata.make_design_table of_kind="latin square"',
              'underneath:sdata.make_design_table of_kind="split plot"'),
        reading=(
            "The first table is a 4 x 4 Latin square of 16 plots. Each variety is once in every row and every "
            "column. Rows and columns were put in random order, with seed 1. The second table is a split plot of 18 "
            "plots in 3 blocks. Irrigation, dry or wet, goes on whole plots. The three varieties go on the parts of "
            "each whole plot. So each block has 2 whole plots, each split into 3. Work through the plots in the "
            "order of \"whole plot\". Analyse the yields with table.explain, grouped_by= the whole plot, and the "
            "block in using= (chapter 12). With so few whole plots, add p_value_by=\"satterthwaite\". Then "
            "irrigation is tested against the whole plots, and variety against "
            "their parts. With only 3 blocks, the test of irrigation rests on 6 whole plots. So it has little "
            "power. More blocks would help. The book shows only the notes; the word gives back the table. In a report, write "
            "it like this. \"Irrigation was applied to whole plots in 3 randomised blocks. The three varieties "
            "were on split plots (R agricolae, seed 1).\""
        ),
        references=("casler2015",),
        terms=("Latin square", "split plot"),
        further=(
            "Fields and greenhouses are seldom the same all over. One end may be warm, and one side may get more "
            "light.",
            "A Latin square deals with both at once. Think of a grid of four rows and four columns. Each kind of "
            "plant goes once in each row and once in each column. So no kind gets all the warm spots.",
            "A split plot is for something that is hard to change on a small patch, such as watering. Big plots get "
            "the watering. Each big plot is then cut into small plots for the plant kinds.",
            "The big plots are few, so the watering is tested on few units. The analysis must know this, or it will "
            "be far too sure.",
        ),
    ),
    Entry(
        keys=(),
        checklist=("V08",),
        title="Points that fill a range evenly: Latin hypercube samples",
        question="A computer model has three inputs, and each run takes an hour. Which 20 settings should I run?",
        idea=(
            "Some studies run a computer model, not an experiment on plots. Each run is costly, so you can afford "
            "only a few. You want the runs to cover the whole range of every input. A grid wastes runs: with three "
            "inputs, even 3 levels each need 27 runs. Random points are cheaper, but they can bunch up and leave "
            "gaps. A Latin hypercube cuts the range of each input into as many equal slices as there are runs. Then "
            "it puts exactly one run in each slice of each input. So every input is spread evenly over its whole "
            "range, whatever the number of runs. sdata.make_spread_out_points(\"latin hypercube\", ...) makes such "
            "points, from SciPy. how_many= is the number of runs, and dimensions= the number of inputs. The points "
            "lie between 0 and 1, and between= stretches them to the ranges you need. Other kinds, such as "
            "\"sobol\", spread the points evenly in all directions together. Sobol points keep their balance "
            "best for 2, 4, 8, 16 or 32 points. The seed makes the same points again."
        ),
        use_when=(
            "Each run of a model or a costly test can be set to any value of its inputs.",
            "You can afford only a few runs, and want each input covered over its whole range.",
            "The inputs are numbers, not groups.",
        ),
        not_when=(
            "The inputs have only a few fixed levels. Use a full factorial with sdata.make_design_table (this "
            "chapter).",
            "You need points that are even in all directions together. Use sdata.make_spread_out_points(\"sobol\") "
            "(this chapter).",
            "You want to pick rows from a list. Use table.keep_random_rows (this chapter).",
        ),
        code=('underneath:sdata.make_spread_out_points kind="latin hypercube"',),
        reading=(
            "The output gives 20 points in 3 directions, between 0 and 1, from seed 1. Each direction is cut into "
            "20 slices, and each slice holds one point. The discrepancy is 0.00521. It measures how far the points "
            "are from perfectly even, and smaller is more even. The smallest distance between two points is 0.161. "
            "A larger smallest distance means no two runs are nearly the same. Both numbers help when you compare "
            "layouts, such as those from two seeds. The end of the printout names the SciPy call that made the "
            "points. The points themselves are in the table the word gives back. Stretch each column to the range "
            "of its input, or give between= at the start. Run the model at each point, and keep the seed. In a "
            "report, write it like this. \"We chose 20 settings of the three inputs by a Latin hypercube sample. The "
            "points came from SciPy (seed 1).\""
        ),
        references=("mckay1979",),
        terms=("Latin hypercube sample", "discrepancy"),
        further=(
            "Say a computer model of a fjord has three dials: heat, salt and wind. Each run takes an hour. You can "
            "afford twenty runs.",
            "You could try a few fixed values of each dial. But three values of each already make many runs, and "
            "the values in between are never tried.",
            "A Latin hypercube cuts the range of each dial into twenty slices. It puts one run in each slice of "
            "each dial. So every dial is tried across its whole range.",
            "Within each slice, chance places the run. Keep the seed, and the same runs can be made again.",
        ),
    ),
    # ---------------------------------------------------------------- surveys
    Entry(
        keys=("table.use_survey_design", "table.find_average_of after use_survey_design()",
              "table.find_percent_of_rows_where after use_survey_design()",
              "table.find_total_of after use_survey_design()", "table.count_rows after use_survey_design()"),
        checklist=("W01",),
        title="Averages, totals and percents of a population from a survey: design-based estimates",
        question="A sample of 200 schools was drawn by school type, with weights. What is the average score of all "
                 "the schools?",
        idea=(
            "Many surveys do not pick rows with equal chances. The table \"sampled_schools\" holds 200 made-up "
            "schools drawn by school type. Each type got its own share of the sample. A school's weight says how "
            "many "
            "schools of the population it stands for. A school with weight 20 stands for 20 schools. An average "
            "of the rows would let each type count by its share of the sample, not of the population. Weights fix "
            "the estimate. The plan of the survey also changes the wobble. Strata, drawn on their own, usually make "
            "the wobble smaller. Clusters, such as whole districts, make it larger. Ignore them, and the intervals "
            "are wrong. table.use_survey_design tells simplydata the survey design: weights=, strata=, clusters= "
            "and population_sizes=, the population size of each stratum. From then on, find_average_of, "
            "find_total_of, find_percent_of_rows_where and count_rows describe the population. So do the words of "
            "the next three entries. Other statistics words refuse, so you cannot forget the design. "
            "table.use_survey_design() with nothing turns it off. These are design-based estimates. They describe "
            "the population that was sampled."
        ),
        use_when=(
            "The rows were drawn by a known plan, with weights, strata or clusters.",
            "You want numbers for the population, not for the rows.",
            "You know the weights, and the strata and clusters the plan used.",
        ),
        not_when=(
            "The rows are a simple random sample, and the population is large. The usual words, such as "
            "table.find_interval_of (chapter 3), give nearly the same answers.",
            "The rows were not drawn by a plan, such as volunteers. Survey weights cannot fix that; say so, and "
            "describe only the rows, with table.find_interval_of (chapter 3).",
            "You do not know the clusters the plan used. Leaving out clusters= gives intervals that are too narrow; "
            "ask for the design columns first (this chapter).",
        ),
        code=("help:table.use_survey_design", "underneath:table.find_total_of after use_survey_design()",
              "underneath:table.count_rows after use_survey_design()"),
        reading=(
            "The first lines set up the design. There are 200 rows in 3 strata, with 197 design degrees of "
            "freedom: the rows minus the strata. The column schools_of_type is read as the number of schools in "
            "each stratum of the population. The population average score is 688.41, with a 95 % interval from "
            "675.89 to 700.92. The interval uses the t distribution on those 197 degrees of freedom. R survey's "
            "confint() uses the normal curve unless given df = degf(design), so its interval is a little narrower. "
            "In the "
            "population, 64.7 % of schools met their target (95 % CI 57.1 % to 71.5 %). That interval is worked "
            "out on the log-odds scale, so it stays between 0 and 100 %. The total number of pupils in all the "
            "schools is 5,100,218. Its 95 % interval runs from 4,723,273 to 5,477,163. The last answer counts "
            "schools in the population: 2519 without an award and 3631 with one. Each line is about all the "
            "schools, not the 200 sampled. In a report, write it like this. \"Using the survey weights and strata, "
            "the mean score in the population was 688.41. The 95 % CI was 675.89 to 700.92.\""
        ),
        references=("lumley2010", "lumley2004", "korn1999"),
        terms=("survey design", "population size", "design-based estimate", "design degrees of freedom"),
        further=(
            "Say a country has many small schools and few large ones. A survey may pick large schools more often, "
            "to learn enough about them.",
            "Then the sample holds too many large schools. A plain average of the sample would lean towards them.",
            "Weights put this right. Each school counts for the number of schools it stands for. A school picked "
            "with a small chance stands for many, so it counts a lot.",
            "The way the sample was drawn also changes how sure you can be. Drawing from each group on its own makes "
            "the answer firmer. Drawing whole towns at once makes it less firm. So tell the program how the sample "
            "was drawn.",
        ),
    ),
    Entry(
        keys=("table.find_median_of after use_survey_design()", "table.find_percentile_of after use_survey_design()"),
        checklist=(),
        title="Medians and percentiles of a population from a survey: Woodruff's interval",
        question="Below what score do half of all the schools lie, and below what score do 90 % lie?",
        idea=(
            "Chapter 1 found medians and percentiles of rows. Under a survey design they use the weights. Each "
            "school counts as many times as its weight says. Then the median is the score with half of the "
            "population's weight below it. find_median_of and find_percentile_of do this after "
            "table.use_survey_design. Their intervals are Woodruff intervals. Woodruff's method first finds an interval for the "
            "share of schools below a score. Then it turns that interval back into scores. So the interval keeps "
            "the survey plan, and need not be even around the median. Medians suit lopsided values, such as "
            "incomes, where a few large values pull the average. Here simplydata takes the median as the lowest "
            "score with at least half the weight at or below it. That is the rule qrule=\"math\" of R's survey "
            "package. Other rules can give a slightly different value, between two scores. With few rows near the "
            "middle, the interval can be wide and jumpy."
        ),
        use_when=(
            "The rows come from a survey design, and you want a median or percentile of the population.",
            "The values are lopsided, so the median says more than the average.",
            "You want an interval that follows the survey plan.",
        ),
        not_when=(
            "The rows are a simple random sample. table.find_median_of without a design gives the median of the "
            "rows (chapter 1).",
            "You want the average of the population. Use table.find_average_of after table.use_survey_design (this "
            "chapter).",
            "Very few rows lie near the percentile you want, such as the 99th. The interval will be poor; report it "
            "with care, or use table.find_percentile_of for a less extreme percent (this chapter).",
        ),
        code=("underneath:table.find_median_of after use_survey_design()",
              "underneath:table.find_percentile_of after use_survey_design()"),
        reading=(
            "The population median score is 687, with a 95 % interval from 673 to 714. The interval is not even "
            "around 687: it reaches further above than below. That is normal for a Woodruff interval. The median "
            "is close to the population average of the previous entry. That hints that the scores are not very "
            "lopsided. The 90th percentile is 796, with an interval from 779 to 821. So in the population, about "
            "90 % of schools score at or below 796, and the rest higher. Both answers use the design's 197 degrees of freedom. Both come "
            "from the same survey design as before, with weights and strata. The printout says the same at the "
            "start. Scores are whole numbers, so the median and its ends are whole numbers too. In a report, write "
            "it like this. \"The median score in the population was 687 (95 % CI 673 to 714). We used Woodruff's "
            "method, with survey weights and strata.\""
        ),
        references=("woodruff1952", "lumley2010"),
        terms=("Woodruff interval",),
        further=(
            "The median is the middle value: half lie below it and half above. In a survey, each school stands for "
            "a number of schools. So the median must count each school that many times.",
            "Picture all the schools of the country in a long line, from the lowest score to the highest. The "
            "median is the school in the middle of that line, not of the sample.",
            "The interval tells how sure you can be. For a median it is often lopsided, longer on one side. That "
            "is fine, and it is no mistake.",
        ),
    ),
    Entry(
        keys=("table.compare_averages_of after use_survey_design()",
              "table.compare_counts_of after use_survey_design()"),
        checklist=("W03",),
        title="Tests on survey data: the design-based t-test and the Rao-Scott chi-square test",
        question="In the whole population, do schools with an award score higher? Do school types differ in how often "
                 "they got an award?",
        idea=(
            "Tests change under a survey design too. compare_averages_of compares two groups with a design-based "
            "t-test. The difference uses the weights, and its wobble uses the strata, clusters and population "
            "sizes. The degrees of freedom come from the design, not from the number of rows. compare_counts_of "
            "tests whether two columns of kinds are linked, like the chi-square test of chapter 6. On survey data "
            "the plain chi-square test can give too many false alarms. Rows drawn in clusters are alike, and weights "
            "make some rows count more. The Rao-Scott correction fixes this. It scales the chi-square by the design "
            "effects of the table, and reads the result as an F test. These answers describe the population. They "
            "are not about the 200 schools themselves. For three groups or more, use table.explain with the group "
            "column in using= (next entry)."
        ),
        use_when=(
            "The rows come from a survey design, and you want to compare two groups in the population.",
            "You want to know whether two columns of kinds are linked in the population.",
            "The design has weights, strata or clusters.",
        ),
        not_when=(
            "You want to compare three groups or more. Use table.explain with using= the group column, after "
            "table.use_survey_design (this chapter).",
            "The rows are a simple random sample. Use table.compare_averages_of or table.compare_counts_of without a "
            "design (chapter 4 and chapter 6).",
            "The same schools are measured twice, such as in two years. Paired tests under a survey design are not "
            "in simplydata yet; chapter 4 has table.compare_before_and_after for plain samples.",
        ),
        code=("underneath:table.compare_averages_of after use_survey_design()",
              "underneath:table.compare_counts_of after use_survey_design()"),
        reading=(
            "The estimated difference in the population, yes minus no, is -10.14. In these made-up data, schools "
            "with an award score about 10 points lower. The printout says \"10.14 lower for yes than for no\", and gives "
            "the difference with its sign, -10.14, beside it. The "
            "95 % interval runs from -36.3 to 16.02, so it holds 0. Say the two groups had the same average in the "
            "population. Then a gap this big or bigger would turn up in about 45 studies of 100 (p = 0.446). "
            "So the data cannot tell whether awards go with higher or lower scores. That is not proof of no "
            "difference. The Rao-Scott test of award by school type gives F = 0.02, on 1.9 and 375.2 degrees of "
            "freedom. The correction makes the degrees of freedom fractional. Say the shares of awards were the same in every school type. Then shares this far apart or further would "
            "turn up in about 98 studies of 100 (p = 0.980). Nothing argues against equal shares, but that is not proof "
            "of them. In a report, write it like this. \"In the population, the difference in score, award minus "
            "no award, was -10.14 points (95 % CI -36.3 to 16.02; design-based t-test, p = 0.446). The data cannot "
            "tell whether awards go with higher or lower scores.\""
        ),
        references=("rao1984", "lumley2010"),
        terms=("Rao-Scott correction",),
        further=(
            "A test on survey data must follow the plan of the survey, as the averages did. Otherwise its p-value "
            "is wrong.",
            "The plain chi-square test treats each row as a fresh, equal draw. Survey rows are not like that. Some "
            "count more, and some come in groups that are alike. Then the plain test finds links that are not "
            "there too often.",
            "The Rao-Scott test usually shrinks the chi-square to make up for this. Its answer is about the whole country, "
            "not the schools in the sample.",
        ),
    ),
    Entry(
        keys=("table.explain after use_survey_design()",),
        checklist=("W02",),
        title="A model of a population from a survey: survey-weighted regression",
        question="In the whole population of schools, how does the score go with the share of pupils on free meals?",
        idea=(
            "table.explain fits a model, as in chapter 8. Under a survey design it fits a survey-weighted model. "
            "Each row counts by its weight, and the wobble of each effect comes from the design. outcome= takes "
            "\"numbers\", \"yes or no\" or \"counts\". The tests use the model's degrees of freedom from the "
            "design. Weights matter here for two reasons. If the effect differs between strata, the weighted model "
            "gives the slope you would get by fitting the model to the whole population. And the intervals stay honest when rows were drawn unequally. "
            "A survey model describes the population that was sampled. It says how score and free meals go "
            "together there. It does not say that free meals cause lower scores. Schools with many pupils on free "
            "meals differ in many other ways too. A design-based estimate is a fair summary of the population, "
            "not a causal effect. For cause and effect from observational data, see chapter 20."
        ),
        use_when=(
            "The rows come from a survey design, and you want a model of the population.",
            "The outcome is a number, yes or no, or a count.",
            "You want the links as they are in the population, with honest intervals.",
        ),
        not_when=(
            "You want to know what would happen if you changed a column. A survey model gives links, not causes; "
            "see table.compare_balanced_groups_of (chapter 20).",
            "The rows are a simple random sample. Use table.explain without a design (chapter 8).",
            "You want an effect for each district, not for the population. Use grouped_by= in "
            "table.explain without the design (chapter 12).",
        ),
        code=("underneath:table.explain after use_survey_design()",),
        reading=(
            "The model explains score_2000 from english_learners and free_meals, with 195 degrees of freedom. The "
            "slope of free_meals is -2.71. So a school with one percentage point more pupils on free meals scores "
            "lower by that amount, on average, with english_learners held fixed. The 95 % interval runs from -3.11 to -2.32. Say free_meals had no link to "
            "the score in the population. Then a slope this steep or steeper would turn up in fewer than 1 study in 10,000 "
            "(p < 0.0001). For english_learners the slope is -0.35 (95 % CI -0.95 to 0.25). A slope this far from "
            "0 would turn up in about 25 studies of 100 with no link (p = 0.254). So the data cannot tell whether "
            "english_learners goes with the score, once free_meals is held fixed. The last line says these are "
            "links in the population, not proof of cause and effect. In a report, write it like this. \"In the "
            "population, each percentage point more pupils on free meals went with a score difference of -2.71 "
            "points (95 % CI -3.11 to -2.32).\""
        ),
        references=("lumley2010",),
        terms=("survey-weighted model",),
        further=(
            "A model on survey data asks how two things go together in the whole population, not just in the "
            "sample. Each school counts for the schools it stands for.",
            "Say poor schools score lower. That is a fact about the schools of the country. It does not say why. "
            "Poor schools may have fewer books, larger classes or tired pupils.",
            "So a survey model tells you what is, not what would happen if you changed something. To ask that, you "
            "need a trial, or the careful methods of chapter 20.",
        ),
    ),
]
