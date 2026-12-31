"""Chapter 14 of "Statistics with simplydata": resampling, many tests at once, and equivalence.

One Entry per method (docs/stats_book/plan.py says what an entry holds). The code of each entry is taken by key from
an example that a test already runs; the text is written for this book (CC BY 4.0, docs/stats_book/LICENSE).
"""

from __future__ import annotations

from stats_book.plan import Entry

ENTRIES = [
    # ---------------------------------------------------------------- many tests at once
    Entry(
        keys=("table.add_adjusted_p_value_column",),
        checklist=("G01", "G02"),
        title="Many tests at once: Holm, Bonferroni and the false discovery rate",
        question="I tested 2000 genes. Which of the small p-values can I trust?",
        idea=(
            "Say you test 2000 genes, and none of them truly differs. About 5 % of the tests would still give a "
            "p-value below 0.05. That is some 100 false alarms. Each test is one more chance of a false alarm. "
            "Adjusted p-values allow for the number of tests. They come with one of two promises. The first is "
            "about any false alarm at all. The Bonferroni method multiplies each p-value by the number of tests, up "
            "to 1. Holm's method, from chapter 5, does the same job a little better. Both keep the family-wise "
            "error rate at 5 % or less, however the tests are linked. That is the chance of even one false alarm "
            "among all the tests. Hochberg's and Hommel's methods find a little more. But their promise holds only "
            "when the tests are independent, or linked in the same direction. With thousands of tests, all four "
            "are very strict. The second promise is about the share of false findings. The Benjamini-Hochberg "
            "method keeps the false discovery rate at 5 % or less. On average, at most 5 in 100 of the genes it "
            "picks are false alarms. It lets a few through, so it finds far more. It too needs tests that are "
            "independent, or linked in the same direction. The Benjamini-Yekutieli method keeps the promise "
            "however the tests are linked. It pays for that by finding less."
        ),
        use_when=(
            "You run many tests on one set of data, such as one for each gene or each question.",
            "Even one false alarm would be costly. Use Holm's method, the default.",
            "You screen many tests for ones worth a closer look. Use test_method=\"benjamini-hochberg\".",
            "The tests may be linked in ways you do not know. Use test_method=\"benjamini-yekutieli\".",
        ),
        not_when=(
            "You compare each pair of groups after a test of several groups. Use table.compare_each_pair_of, "
            "which adjusts for you (chapter 5).",
            "You have hundreds of tests and expect many real findings. Use test_method=\"storey\" (this chapter).",
            "You want one answer from several tests of the same question. Use p_values= in table.combine_studies "
            "(this chapter).",
            "One test, chosen before the study, answers your main question. Report its own p-value, such as "
            "table.compare_averages_of gives it (chapter 4); do not adjust it for side questions.",
        ),
        code=("underneath:table.add_adjusted_p_value_column",),
        reading=(
            "The table holds 2000 made-up genes. Before any adjusting, 373 p-values are below 0.05. The data were "
            "made so that about one gene in five truly differs. Each line adds one column of adjusted p-values. "
            "The Bonferroni method leaves 43 genes below 0.05. Holm's, Hochberg's and Hommel's methods also leave "
            "43. They can never find fewer than the Bonferroni method, but here they find no more. The "
            "Benjamini-Hochberg method leaves 205 genes. That is almost five times as many, because it lets a few "
            "false alarms through. Its line gives the promise: at most 5 % of these are expected to be false "
            "alarms, on average. The Benjamini-Yekutieli method leaves 92. Its promise holds however the tests are "
            "linked. With 2000 tests it is in fact far stricter than 5 %, so it finds less. Choose the method "
            "before you look at the results. Picking the one that finds most would break its promise. In a report, "
            "write it like this. \"Of 2000 genes, 205 had a Benjamini-Hochberg adjusted p-value below 0.05.\""
        ),
        references=("holm1979", "benjamini1995", "benjamini2001", "hommel1989"),
        terms=("family-wise error rate", "false discovery rate", "Benjamini-Hochberg method",
               "Benjamini-Yekutieli method", "Hochberg's method", "Hommel's method"),
        further=(
            "Roll a die once. A six is a small surprise. Roll it twenty times, and a six is almost sure to turn up. "
            "Tests act the same way.",
            "When nothing is going on, one test at the 5 % level gives a false alarm one time in twenty. Run twenty "
            "such tests, and one or two false alarms would be no surprise.",
            "There are two ways to deal with this. The first keeps the chance of any false alarm low. It is safe. "
            "But with thousands of tests it lets almost nothing through.",
            "The second allows a few false alarms, as long as they stay a small share of what you find. A "
            "scientist who screens genes often takes this view. The genes found are checked again later, so a few "
            "wrong ones do little harm.",
            "Decide which promise you need before you look at the results.",
        ),
    ),
    Entry(
        keys=('table.add_adjusted_p_value_column test_method="storey"',
              'table.add_adjusted_p_value_column test_method="local fdr"',
              'table.add_adjusted_p_value_column test_method="two-stage"'),
        checklist=("G03",),
        title="How many of the tests are real: Storey's q-values and the local false discovery rate",
        question="Among thousands of tests, how many findings can I expect to be real, and how sure am I of each one?",
        idea=(
            "The Benjamini-Hochberg method plays safe. It acts as if no test had anything to find. In a study of "
            "genes, that is rarely so. Often a share of the genes truly differ. Storey's method first estimates "
            "the share of true nulls, called pi0. A true null is a test whose starting claim is true: it has "
            "nothing to find. The method reads pi0 from the large p-values. When there is nothing to find, "
            "p-values spread evenly from 0 to 1. So the number of large p-values shows roughly how many true nulls "
            "there are. simplydata calls R qvalue, the package of Storey's own group. Each test then gets a "
            "q-value. It is the smallest false discovery rate at which this test counts as a finding. The local "
            "false discovery rate is something else. It is the chance that this one test, on its own, is a false "
            "alarm. Both need many p-values. With fewer than 100, pi0 is shaky, and a note says so. The two-stage "
            "method of Benjamini, Krieger and Yekutieli also estimates the number of true nulls. It runs in "
            "Python, through statsmodels, and it keeps its promise with fewer tests too."
        ),
        use_when=(
            "You have hundreds or thousands of p-values, such as one for each gene.",
            "You expect a fair share of the tests to find something real.",
            "You want a q-value for each test, or the chance that one given finding is false.",
        ),
        not_when=(
            "You have fewer than about 100 tests. Use test_method=\"two-stage\" or \"benjamini-hochberg\" (this "
            "chapter).",
            "Even one false alarm would be costly. Use Holm's method, the default of "
            "table.add_adjusted_p_value_column (this chapter).",
            "R is not installed. Use test_method=\"two-stage\", which needs only Python (this chapter).",
            "The p-values are not spread evenly when nothing is going on, such as p-values from small counts. pi0 "
            "then comes out too high, and the gain over test_method=\"benjamini-hochberg\" is lost (this chapter).",
        ),
        code=('underneath:table.add_adjusted_p_value_column test_method="storey"',
              'underneath:table.add_adjusted_p_value_column test_method="local fdr"',
              'underneath:table.add_adjusted_p_value_column test_method="two-stage"'),
        reading=(
            "Storey's method finds that about 80.5 % of the tests look like true nulls (pi0 = 0.805). The data "
            "were made with about four genes in five having nothing to find, so the estimate is close. With this "
            "share, 223 genes have a q-value below 0.05. The Benjamini-Hochberg method found 205 in the last "
            "entry. The gain comes from not treating all 2000 tests as true nulls. The next line says the same. "
            "The local false discovery rate is below 0.05 for 139 genes. This list is shorter, because each gene "
            "must pass on its own. Its last line warns that it is not an adjusted p-value. The two-stage method "
            "takes 1792 of the 2000 tests as true nulls. It finds 208 genes below 0.05. Its last line says to read "
            "its numbers against 0.05 only. In a report, write it like this. \"Storey's q-values (R qvalue, pi0 = "
            "0.805) gave 223 genes with a q-value below 0.05.\""
        ),
        references=("storey2002", "storey2003", "efron2001", "benjamini2006"),
        terms=("true null", "q-value", "local false discovery rate", "two-stage method"),
        further=(
            "Think of a fishing net. You pull up 200 things. Most are fish, but some are old boots.",
            "The false discovery rate is the share of boots in the whole catch. A q-value asks: if I keep "
            "everything up to this one, what share of my catch is boots?",
            "The local false discovery rate asks about one thing only. How likely is it that this one is a boot? "
            "Things near the edge of the catch are often boots, even when the catch as a whole is good.",
            "To judge the catch, it helps to know how many boots lie on the sea floor. The Benjamini-Hochberg "
            "method plans for the worst: a floor of boots and nothing else. Storey's method guesses the real number "
            "from the tests that found nothing. If there are fewer boots than the worst case, it can keep more of "
            "the catch.",
        ),
    ),
    Entry(
        keys=("table.combine_studies p_values=", 'table.combine_studies p_values= with test_method="stouffer"'),
        checklist=("G13",),
        title="One answer from several p-values: Fisher's and Stouffer's methods",
        question="I have only the p-values of several studies. Taken together, do they show that something is real?",
        idea=(
            "Sometimes you have only p-values, not the effects behind them. Old papers may give nothing else. "
            "Combining the p-values of separate studies gives one answer to one question. Could all the starting "
            "claims be true together? The answer is a combined p-value. Fisher's method of combining p-values in "
            "effect multiplies them. A very small p-value pulls the result down hard. So one strong result can make "
            "the combined p-value small on its own. Stouffer's method turns each p-value into a z: the point on "
            "the bell shape with that much area beyond it. It adds the z's and divides by the square root of how "
            "many there are. One very small p-value then counts for less. Many small effects in the same "
            "direction count for more. Each method is best against its own kind of effect, so choose before you "
            "look. Neither says how big an effect is, or which study has it. Both assume the studies are "
            "independent. With one-sided p-values, effects in opposite directions cancel out in Stouffer's method. "
            "Two-sided p-values hide the direction, so both methods then count effects either way."
        ),
        use_when=(
            "You have p-values from several independent studies, but not the effects behind them.",
            "You want to know whether any of the studies found something real.",
            "You expect one or two strong effects: use Fisher's method, the default.",
            "You expect many small effects in the same direction: use test_method=\"stouffer\".",
        ),
        not_when=(
            "You have each study's effect and its wobble. Combine those with estimates= in table.combine_studies "
            "(chapter 16); it also says how big the effect is.",
            "You want to know which of the tests found something. Use table.add_adjusted_p_value_column (this "
            "chapter).",
            "The tests share data, such as several tests on the same people. The combined p-value is then too "
            "small; report the tests with table.add_adjusted_p_value_column instead (this chapter).",
        ),
        code=("underneath:table.combine_studies p_values=",
              'underneath:table.combine_studies p_values= with test_method="stouffer"'),
        reading=(
            "The table is made up. Six small, separate trials of the same medicine each gave only a one-sided "
            "p-value. Each asked whether the medicine helps. None is small enough at the usual 5 % level on its own. "
            "Both methods are shown here to compare them. In your own work, choose one before you see the p-values, "
            "not the one with the smaller answer. Fisher's method gives a "
            "combined p = 0.009, with a chi-square of 26.4. Say none of the six effects were real. Then "
            "p-values this small or smaller together would turn up in about 1 study of 100. Stouffer's method gives p = 0.002, "
            "with z = 2.93. That is smaller still. All six trials lean the same way, each by a little. Stouffer's "
            "method is built for just that. Fisher's method would win if one trial had a tiny p-value and the rest "
            "were large. The last line of each part is the p-value again, from the result. The method lines give a "
            "warning. Combining p-values says whether any effect is real, not how big it is. In a report, write it "
            "like this. \"Stouffer's method combined the one-sided p-values of six trials into p = 0.002.\""
        ),
        references=("heard2018",),
        terms=("combined p-value", "Fisher's method of combining p-values", "Stouffer's method"),
        further=(
            "Ten friends each flip a coin twenty times. Each one reports how surprised they are by their own "
            "count of heads. None of them is struck by it.",
            "Can you still learn something from all ten together? Perhaps. If all ten are a little surprised in "
            "the same way, the coins may all lean the same way.",
            "Or one friend may be very surprised, and the rest not at all. Then one coin may be odd, and the rest "
            "fair.",
            "Combining p-values puts the ten answers together. Different ways of doing it listen for different "
            "patterns. One listens hard for one loud voice. Another listens for many quiet voices saying the same "
            "thing.",
        ),
    ),
    # ---------------------------------------------------------------- resampling
    Entry(
        keys=('table.find_interval_of test_method="percentile bootstrap"', 'table.explain interval_by="bootstrap"'),
        checklist=("H01", "H07"),
        title="Resampling for any summary and for a model: the percentile and BCa bootstrap intervals",
        question="How sure can I be of a summary with no simple formula, or of a model's effect when the values are "
                 "lopsided?",
        idea=(
            "Chapter 3 met the bootstrap. It draws your rows again at random, with replacement, many times. With "
            "replacement means each row is put back after it is drawn. Each draw is a resample. The summaries of "
            "the resamples show how much your summary wobbles. There are several ways to turn them into an "
            "interval. The percentile interval simply takes the middle 95 % of them. The BCa interval, the "
            "default, moves both ends a little. It corrects for resampled summaries that lean to one side, or sit "
            "off-centre. That makes it more accurate in general. The percentile interval is simpler. It still "
            "works when the summaries take too few different values for BCa, such as the median of a few whole "
            "numbers. The same idea works for a model. interval_by=\"bootstrap\" in explain() draws whole rows, "
            "and fits the model again to each new table. This is case resampling: each row keeps its columns "
            "together. It needs no bell shape and no even spread of the leftovers. The bootstrap has limits. In "
            "small samples its intervals tend to be too narrow. It fails for summaries like the largest value, "
            "which a resample can never go beyond. The jackknife leaves out one row at a time instead. simplydata "
            "does not offer it."
        ),
        use_when=(
            "You want an interval for a summary with no simple formula, such as the standard deviation of lopsided "
            "values.",
            "You want intervals for a model's effects, and the leftovers are lopsided or unevenly spread.",
            "You have a fair number of independent rows, say 20 to 30 or more.",
            "You want the interval to repeat: with_seed= fixes the draws.",
        ),
        not_when=(
            "You have only a few rows. Bootstrap intervals are then too narrow; for an average, use the t interval "
            "of find_summary_of() (chapter 3).",
            "You want to learn about the largest values. The bootstrap fails for them; use "
            "table.find_return_levels_of (chapter 19).",
            "The rows come in groups, such as pupils in schools. Drawing single rows breaks the groups; use "
            "grouped_by= in table.explain (chapter 12).",
            "You want the jackknife. simplydata does not offer it; the appendix Not in simplydata yet names R's "
            "bootstrap::jackknife() (this chapter's part of it).",
        ),
        code=('underneath:table.find_interval_of test_method="percentile bootstrap"',
              'underneath:table.explain interval_by="bootstrap"'),
        reading=(
            "The first part works out the standard deviation of the 1978 earnings of 614 men: 6879.22 dollars. "
            "The BCa interval runs from 6218.9 to 7989.02. The percentile interval runs from 6095.31 to 7731.31. "
            "Both reach further above 6879.22 than below it. The BCa interval is shifted further up. Earnings have "
            "a long tail of high values, and BCa allows for the lean this gives. Another seed would move the ends "
            "a little. The second part explains the earnings by years of schooling. Each extra year goes with 219 "
            "more dollars. The bootstrap interval runs from -22.9 to 448, so it just holds 0. The p-value, 0.049, "
            "is just below 0.05. So the two sit on opposite sides of the line. Together they say the evidence of a "
            "link is weak. They rest on different things. The p-value comes from the model's usual t-test, which "
            "assumes an even spread of the leftovers. The bootstrap interval does not. The rows were drawn only "
            "999 times, with seed 1, so that the example runs fast. With so few resamples, the ends move with the "
            "seed. With the default of 9999 resamples, the low end lies just above 0. For a report, keep the "
            "default. Then write it like this, with your own numbers. \"Each extra year of schooling went with ... "
            "more dollars (95 % BCa bootstrap interval ... to ...; 9999 resamples of whole rows, seed 1).\""
        ),
        references=("efron1987", "davison1997", "diciccio1996", "hesterberg2015"),
        terms=("percentile interval", "BCa interval", "case resampling", "jackknife"),
        further=(
            "Picture your rows as slips of paper in a hat. Draw one, note it, and put it back. Do this as many "
            "times as you have rows. You have made one new sample from your own.",
            "Make thousands of such samples, and work out your summary in each. The answers spread out. That "
            "spread shows how much your summary would wobble in new samples.",
            "Now trim off the lowest 2.5 % and the highest 2.5 % of the answers. What is left is a 95 % "
            "interval.",
            "The trick works because a fair sample looks, roughly, like the world it came from. It works badly "
            "when the sample is tiny. It also works badly for the largest value. No new sample can hold a value "
            "above your largest one, so the hat can never show how much higher the truth might be.",
        ),
    ),
    Entry(
        keys=('table.compare_before_and_after p_value_by="shuffling"',
              'table.find_correlation_between p_value_by="shuffling"'),
        checklist=("H02",),
        title="Shuffling for matched rows and for a correlation: shuffling tests",
        question="Can I get a p-value for a change in the same people, or for a correlation, without the t "
                 "distribution?",
        idea=(
            "Chapter 4 shuffled group labels to test two averages. The same idea works for other designs. What "
            "gets shuffled depends on what would be fair if nothing were going on. For matched rows, such as two "
            "marks of the same child, simplydata swaps the two values within each row at random. That flips the "
            "sign of the row's change. It works out the average change again, 9999 times. It counts the shuffled "
            "changes at least as far out as the real one, on the same side. The p-value is twice that share. This is "
            "fair when, with no true "
            "change, a change up is as likely as the same change down. For a correlation, simplydata shuffles one "
            "column against the other. Each shuffle breaks any link, and gives a new r. The p-value is found in the "
            "same way. This tests that the columns are unlinked in "
            "every way, not only that r is 0. In every shuffling test, the real data count as one of the shuffles, "
            "so the p-value is never 0. With 9999 shuffles, the smallest p-value is 0.0002, twice 1 in 10,000."
        ),
        use_when=(
            "The same people or things were measured twice, and you doubt the t distribution fits, such as with "
            "few rows.",
            "You want a p-value for a correlation without assuming bell-shaped values.",
            "Swapping is fair when nothing is going on: each change as likely up as down by the same amount, or "
            "the columns truly unlinked.",
            "You want a p-value that anyone can repeat with the same seed.",
        ),
        not_when=(
            "The changes are lopsided. Swapping can then mislead about the average; the sign test asks about the "
            "median change instead (test_method=\"sign\" in table.compare_before_and_after, chapter 4).",
            "You compare two separate groups. Use p_value_by=\"shuffling\" in table.compare_averages_of "
            "(chapter 4).",
            "The rows are not independent, such as pupils of the same school. Shuffling single rows ignores the "
            "groups; use grouped_by= in table.explain (chapter 12).",
            "You want an interval, not a p-value. Use interval_by=\"bootstrap\" (this chapter).",
        ),
        code=('underneath:table.compare_before_and_after p_value_by="shuffling"',
              'underneath:table.find_correlation_between p_value_by="shuffling"'),
        reading=(
            "The first part turns the marks table round, so that each child has one row with a column for each "
            "subject. On average, Science is 6.89 marks higher than Maths. The interval runs from -3.09 to 16.9. It "
            "still comes from the t distribution; only the p-value comes from the swaps. The p-value from swapping "
            "is 0.163. If there were truly no change, a change this big or bigger would turn up in about 16 studies "
            "of 100. There are only 18 children, so this check on the t distribution is welcome. The values in "
            "each row were swapped 9999 times, with seed 1. Another seed may move the p-value by 1 or 2 in 100. "
            "The second part tests the link between two blood tests of 200 patients. Pearson's r is 0.22, a weak "
            "link going up. The p-value from shuffling is 0.008. If the two were truly unlinked, a link this "
            "strong or stronger would turn up in about 1 study of 100. The values of both blood tests are lopsided, so the "
            "shuffled p-value is safer than the usual formula's. In a report, write it like this. \"Science marks "
            "were 6.89 higher on average than Maths marks. The p-value from 9999 random swaps (seed 1) was "
            "0.163.\""
        ),
        references=("ernst2004", "phipson2010"),
        terms=(),
        further=(
            "Each child sat a Maths test and a Science test. Suppose the subject made no difference. Then which "
            "mark is labelled Maths and which Science is just luck.",
            "So swap the two labels for some children, chosen by a coin. Work out the average gain again. Do this "
            "thousands of times. You get a pile of gains that luck alone made.",
            "If the real gain sits far out in the pile, luck is a poor reason for it.",
            "A correlation works the same way. Deal one column out again in a random order. Any real link is now "
            "broken. Count how often the shuffled link is as strong as the real one.",
        ),
    ),
    # ---------------------------------------------------------------- book gaps: F9 (WRS2 yuenbt, t1waybt, ancboot)
    Entry(
        keys=('table.compare_averages_of p_value_by="bootstrap"',),
        checklist=("H08",),
        title="Trimmed averages with a bootstrap p-value: the bootstrap-t test of Yuen and Wilcox",
        question="Can I compare trimmed averages without leaning on the t distribution, when groups are small and "
                 "lopsided?",
        idea=(
            "Chapter 4 compared two trimmed averages with Yuen's test. Its p-value comes from the t distribution. "
            "With small, lopsided groups, that formula can be off. p_value_by=\"bootstrap\" finds the p-value "
            "and the interval by resampling instead. First each group is shifted so that its trimmed average is "
            "0. Then rows are drawn from each group with replacement, 599 times, and Yuen's t is worked out each "
            "time. These t values show how far t strays by luck when there is truly no difference. The real t is "
            "set against them. This is the bootstrap-t. Two groups use WRS2's yuenbt, and three or more use "
            "t1waybt. With allowing_for=, the bootstrap ANCOVA comes from WRS2's ancboot. It always uses its "
            "own fixed seed, 2, so its numbers repeat whatever seed you give. So with_seed= stops there with "
            "advice. To check how much its numbers depend on luck, change resamples= instead. Otherwise the seed "
            "is 1, and the printout names it."
        ),
        use_when=(
            "You compare trimmed averages, and the groups are small or lopsided.",
            "You trim only a little, such as \"trimmed averages 10\". Yuen's formula is then less safe.",
            "You want a p-value and an interval that do not lean on the t distribution.",
            "Each row comes from a different person or thing, and the rows are independent.",
        ),
        not_when=(
            "The groups are large and roughly even, or you trim 20 %. The formula of based_on=\"trimmed "
            "averages\" is then usually enough (chapter 4).",
            "You compare plain averages. Use p_value_by=\"shuffling\" in table.compare_averages_of (chapter 4).",
            "The rows come in groups, such as pupils of one school. Resampling single rows ignores the groups; use "
            "grouped_by= in table.explain (chapter 12).",
            "You want an interval for any summary of one column. Use interval_by=\"bootstrap\" (this chapter).",
        ),
        code=("case:table.compare_averages_of|meadow: clover in the 10 plots of North field and the 10 of River "
              "field, the bootstrap test of 10 % trimmed averages (599 resamples, R seed 1)",),
        reading=(
            "The code compares clover counts in two fields of the made-up table \"meadow\". Each field has "
            "only 10 plots, 20 rows in all. Both are lopsided: most counts are small, but North field has plots "
            "of 42 and 51. The code trims 10 % from each end, so one plot goes from each side. The trimmed "
            "averages are 15.2 in North field and 19.0 in River field. So North field is 3.75 lower. The 95 % "
            "bootstrap interval runs from -19.2 to 11.7, which holds 0. The p-value is 0.646. If there were truly "
            "no difference, a gap this big or bigger would turn up in about 65 studies of 100. So the data cannot "
            "tell. The line gives t = -0.490, and names R WRS2::yuenbt with 599 resamples and seed 1. Another "
            "seed gives slightly different numbers. The last line repeats the numbers with all their digits. In a "
            "report: \"The 10 % trimmed average of clover was 3.75 lower in North field (95 % "
            "bootstrap-t CI -19.2 to 11.7).\""
        ),
        references=("mair2020", "wilcox2003"),
        terms=("bootstrap-t",),
        further=(
            "A test needs to know how far its number would stray by luck alone. A formula gives that for "
            "well-behaved data. Small, lopsided groups may not be well behaved.",
            "The bootstrap asks the data instead. First it moves each group so that both have the same middle. "
            "Now there is truly no difference. Then it draws new samples from those rows, again and again.",
            "Each new sample gives a test number made by luck alone. If the real number lies far out among them, "
            "luck is a poor reason for it.",
        ),
    ),
    Entry(
        keys=('table.compare_shape_to shape="lognormal" (a blood test)',
              'table.compare_counts_of p_value_by="shuffling" (small counts)'),
        checklist=("H03", "H05"),
        title="P-values from simulated data: Monte Carlo tests of a shape and of a cross table",
        question="The formula behind my test does not fit my data. Can the computer find the p-value by simulation?",
        idea=(
            "Many p-values come from a formula, such as the chi-square distribution. Some formulas only hold for "
            "large samples. For some tests there is no formula at all. A Monte Carlo p-value gets round this by "
            "simulation. The computer makes many data sets in which the starting claim is true. It works out the "
            "test's number for each one. The p-value is about the share of simulated numbers at least as extreme "
            "as yours. Hope described this recipe in 1968. Chapter 3 used it for a shape. To test whether values "
            "follow a lognormal shape, simplydata fits that shape. It then draws 9999 samples from the fitted "
            "shape, and fits each one again. Chapter 6 used it for a cross table. With small expected counts, the "
            "chi-square formula may be off. simplydata then makes 9999 random tables with the same row and column "
            "totals. As with shuffling, your own data count as one of the draws. So the p-value is never 0. The "
            "seed fixes the draws, so the same code gives the same p-value."
        ),
        use_when=(
            "The usual formula for the p-value holds only for large samples, and yours is small.",
            "The shape's parameters were fitted to the same values you test.",
            "A cross table bigger than 2 x 2 has expected counts below 5.",
        ),
        not_when=(
            "The usual formula fits, such as a cross table with large expected counts. Use the default of "
            "table.compare_counts_of (chapter 6).",
            "A 2 x 2 table has small counts. Fisher's exact test is exact and needs no seed; use "
            "test_method=\"fisher\" (chapter 6).",
            "You want to choose among several shapes. Use table.compare_distributions_for (chapter 2).",
        ),
        code=('underneath:table.compare_shape_to shape="lognormal" (a blood test)',
              'underneath:table.compare_counts_of p_value_by="shuffling" (small counts)'),
        reading=(
            "The first part tests whether a blood test, procalcitonin, follows a lognormal shape. Its 200 values "
            "are lopsided. The Anderson-Darling number is A = 0.236. From 9999 simulated samples, each fitted "
            "again, the p-value is 0.796. Nothing argues against the lognormal shape. That does not prove the shape "
            "is right. The second part asks whether 120 students would recommend a course equally in three "
            "programmes. The answers have five levels, so the table is 5 x 3. 6 of its 15 expected counts are "
            "below 5, so the formula may be off. The chi-square is 12.3. From 9999 random tables with the same "
            "totals, the p-value is 0.138. If the two were truly unrelated, differences this big or bigger would "
            "turn up in about 14 studies of 100. So there is no clear sign of a link. Here the usual formula gives "
            "almost the same p-value, but only the simulation shows that it could be trusted. Both p-values used "
            "seed 1. Another seed may move each p-value by up to 1 in 100. In a report, write it like this. \"The "
            "answers did not clearly differ by programme (chi-square = 12.3; p = 0.138 from 9999 random tables, "
            "seed 1).\""
        ),
        references=("hope1968", "patefield1981", "phipson2010"),
        terms=("Monte Carlo p-value",),
        further=(
            "Say you want to know how often a fair coin gives 8 heads or more in 10 flips. You could work it out "
            "with a formula. Or you could flip a fair coin 10 times, again and again, and count.",
            "A computer can flip a fake coin millions of times in a second. So it can find the answer by trying.",
            "A Monte Carlo test does just that. It makes up many data sets in which nothing is going on. Then it "
            "sees how often they look as odd as yours. No formula is needed, only a fair way to make up the data.",
        ),
    ),
    # ---------------------------------------------------------------- equivalence and non-inferiority
    Entry(
        keys=("table.compare_averages_of same_within=", "table.compare_before_and_after same_within="),
        checklist=("I01", "I02"),
        title="The same within a margin: two one-sided tests (TOST) of averages",
        question="Do two groups, or two devices used on the same people, give the same average, within a margin I "
                 "set beforehand?",
        idea=(
            "A usual test asks whether two averages differ. A large p-value then only says the data cannot tell. "
            "It never shows that they are the same. An equivalence test asks the opposite question. First you fix "
            "an equivalence margin: the largest difference that would not matter. It must come from subject "
            "knowledge, before you see the data. A margin picked after seeing the data proves nothing. Then two "
            "one-sided tests run, one at each end of the margin. The first asks whether the difference is clearly "
            "above the low end. The second asks whether it is clearly below the high end. Both must give p below "
            "0.05, so the larger p-value counts. This is the same as asking whether the 90 % interval lies inside "
            "the margin. It is 90 %, not 95 %, because each end gets its own 5 % test. For two groups, simplydata "
            "uses Welch's form, so the spreads may differ. For matched rows, it tests the average change. "
            "compare_average_to() with same_within= tests one average against a number in the same way. The "
            "answer is one of three: the same within the margin, different, or the data cannot tell."
        ),
        use_when=(
            "You want to show that two groups, or two methods, give about the same average.",
            "You can name the largest difference that would not matter, from subject knowledge, before seeing the "
            "data.",
            "The values are close to bell-shaped, or each group has about 30 values or more that are not strongly "
            "lopsided.",
            "The same people or things were measured twice: use compare_before_and_after() with same_within=.",
        ),
        not_when=(
            "You only want to know whether the averages differ. Use table.compare_averages_of without "
            "same_within= (chapter 4).",
            "Only one direction matters, such as a new treatment not being worse. Use not_higher= or not_lower= "
            "with same_within= (this chapter).",
            "You want to know whether single readings of two devices agree, not their averages. Use "
            "table.find_limits_of_agreement (chapter 13).",
            "There are three groups or more. Use same_within= with all the groups: Wellek's test (this chapter).",
            "The values are drug levels from a 2 x 2 crossover, and the margin is a ratio. Use period= with "
            "same_within=[0.8, 1.25] (this chapter).",
        ),
        code=("underneath:table.compare_averages_of same_within=",
              "underneath:table.compare_before_and_after same_within="),
        reading=(
            "The first part compares the pain scores of patients in two wards, on arrival. Say the team decided "
            "beforehand that a gap of up to 1 point would not matter. The difference, ward A minus ward B, is "
            "0.440. The 90 % interval runs from 0.0392 to 0.841. It lies inside -1 to 1. So the two wards are the "
            "same within 1 point. The larger of the two p-values is 0.011. Note that this interval does not hold "
            "0. So ward A may well be a little higher, but by less than 1 point. The second part compares two "
            "blood pressure devices on the same 200 patients. Say the team decided beforehand that an average gap "
            "of up to 5 mmHg would not matter. Device B reads 2.18 mmHg higher on average. The 90 % interval, 1.61 "
            "to 2.75, lies inside -5 to 5. So the two devices are the same within 5 mmHg. The p-value is below "
            "0.0001. If they truly differed by more than 5 mmHg, a gap this small or smaller would turn up in fewer than 1 "
            "study in 10,000. Here the gap is clear, and still too small to matter. In a report, write "
            "it like this. \"Device B read 2.18 mmHg higher than device A (90 % CI 1.61 to 2.75), within the "
            "margin of 5 mmHg set beforehand.\""
        ),
        references=("schuirmann1987", "lakens2017", "walker2011"),
        terms=("equivalence test", "equivalence margin", "two one-sided tests"),
        further=(
            "A baker wants to swap one flour for a cheaper one. She does not need the new loaf to be better. She "
            "needs it to be as good. A loaf 5 grams lighter would not matter to anyone.",
            "So she bakes with both flours and weighs the loaves. If the new loaves differ by less than 5 grams, "
            "with room to spare, she can switch.",
            "Note what would not be enough. Finding no clear difference is not enough. With only a few loaves, "
            "even a big difference could hide in the noise.",
            "She must show that the whole range of likely differences sits inside her 5 grams. And she must pick "
            "the 5 grams before she weighs a single loaf.",
        ),
    ),
    Entry(
        keys=("table.compare_averages_of same_within= (3 groups)", "table.compare_spreads_of same_within="),
        checklist=(),
        title="Three groups or more the same: Wellek's equivalence test of averages and of spreads",
        question="Are the averages of three age groups, or their spreads, the same within a margin?",
        idea=(
            "With three groups or more, there is no single difference to put inside a margin. Wellek's test "
            "measures how far the group averages spread out around their overall average. It puts that spread in "
            "units of the standard deviation within the groups. The margin, Wellek's psi, is a number in those "
            "units. A larger psi lets the averages lie further apart. The test asks whether the spread of the "
            "averages is clearly below that margin. simplydata uses a form in which the groups may differ in "
            "spread: the extended Welch test of Jan and Shieh. The same idea works for spreads. compare_spreads_of() "
            "with same_within= asks whether groups are equally spread out. It measures each value's distance from "
            "its group's median, as the Brown-Forsythe test does in chapter 5. Then it runs the same kind of "
            "equivalence test on those distances, as statsmodels does. statsmodels reports this part on another "
            "scale, Cohen's f squared. As with two groups, the margin must be set beforehand, from what matters in "
            "your field. The answer is one of three: the same within the margin, different, or the data cannot "
            "tell."
        ),
        use_when=(
            "You want to show that three groups or more have about the same average.",
            "You want to show that three groups or more are about equally spread out, such as before pooling "
            "them.",
            "You can say beforehand how far apart the averages may be, in standard deviations.",
        ),
        not_when=(
            "There are only two groups. Use same_within= with a margin in the data's units (this chapter).",
            "You only want to know whether the averages differ. Use table.compare_averages_of (chapter 5).",
            "You only want to know whether the spreads differ. Use table.compare_spreads_of without same_within= "
            "(chapter 5).",
        ),
        code=("underneath:table.compare_averages_of same_within= (3 groups)",
              "underneath:table.compare_spreads_of same_within="),
        reading=(
            "The first part compares the pain scores on arrival in three age groups. Their averages are 5.98 for "
            "50 to 69, 5.94 for 70 or over and 6.07 for under 50. Wellek's effect, psi squared, is 0.00270. It "
            "must be below 0.0995 for the test to call the averages the same. It is, so the averages are the same "
            "within psi = 0.5. The p-value is below 0.0001. If they truly lay that far apart or more, averages "
            "this close or closer would turn up in fewer than 1 study in 10,000. The method line names Welch's "
            "ANOVA, with F = 0.0901. The note says how psi is worked out. The second part compares the spreads. "
            "The standard deviations are 1.68, 1.73 and 1.81. Here the effect is Cohen's f squared. It is 0.000279, "
            "below the limit of 0.0168. So the spreads are the same within psi = 0.5 too, again with p below "
            "0.0001. The last note says how the margin is turned into Cohen's f squared. In a report, write it like "
            "this. \"The average pain scores of the three age groups were 5.98, 5.94 and 6.07. They were the same "
            "within Wellek's psi of 0.5, set beforehand (p < 0.0001).\""
        ),
        references=("wellek2010", "jan2019", "brown1974"),
        terms=("Wellek's test", "Cohen's f squared"),
        further=(
            "With two groups, sameness is easy to picture. The gap between them must be small.",
            "With three groups, there are three gaps. One way to sum them up is to ask how far the group "
            "averages scatter around their common middle.",
            "If the scatter is tiny next to how much single values vary, the groups are much alike. Wellek's "
            "test checks whether the scatter is clearly smaller than a limit you set in advance.",
            "Here the limit is in standard deviations. Choose it from what matters in your field, not from your "
            "data.",
        ),
    ),
    Entry(
        keys=("table.compare_percent_to same_within=",
              'table.compare_percent_to same_within= with p_value_by="formula"'),
        checklist=("I03",),
        title="A percent the same as a target: two one-sided exact binomial tests",
        question="Is the share of patients with an infection the same as 30 %, within 10 percentage points?",
        idea=(
            "The same idea works for one percent against a target. Say a hospital plans for about 30 % of its "
            "patients to have an infection. It decides beforehand that 10 percentage points either way would not "
            "matter. So the equivalence margin runs from 20 % to 40 %. compare_percent_to() with same_within=10 "
            "runs two one-sided tests. One asks whether the percent is clearly above 20 %. The other asks whether "
            "it is clearly below 40 %. By default, each is an exact binomial test, as in chapter 3. With "
            "p_value_by=\"formula\", each is a z-test instead, with its spread worked out at the margin. A margin "
            "can be lopsided. same_within=[-5, 10] runs from 5 points below the target to 10 points above it. "
            "The answer is the same three-way answer as for averages. For two groups, compare_risks() takes "
            "same_within= too, in percentage points. For rates, compare_rates() takes it as a ratio, such as "
            "[0.8, 1.25]."
        ),
        use_when=(
            "You want to show that a percent is close to a target, within a margin set beforehand.",
            "Each row is one yes or no from a separate person or thing.",
            "The margin is in percentage points; it can be lopsided, such as [-5, 10].",
        ),
        not_when=(
            "You only want to know whether the percent differs from the target. Use table.compare_percent_to "
            "without same_within= (chapter 3).",
            "You compare the risks of two groups. Use same_within= in table.compare_risks (this chapter).",
            "The rows come in groups, such as pupils of one school, and the groups differ. Each row is then not a "
            "separate yes or no; use outcome=\"yes or no\" with grouped_by= in table.explain (chapter 12).",
        ),
        code=("underneath:table.compare_percent_to same_within=",
              'underneath:table.compare_percent_to same_within= with p_value_by="formula"'),
        reading=(
            "The first part tests the share of 200 patients with an infection: 50 had one, which is 25.0 %. The "
            "target is 30 %, with a margin of 10 points. The difference is -5.00 points. The 90 % interval runs "
            "from -9.98 to 0.547. It lies inside -10 to 10, but only just. So the share is the same as 30 % within "
            "10 points. The test against 20 % gives p = 0.049, and this larger p-value counts. The second part "
            "uses a target of 20 % and a lopsided margin, from 5 points below to 10 above. The z-tests give a "
            "difference of 5.00 points, with a 90 % interval from 0.320 to 10.3. Its high end lies above 10. So "
            "the data cannot tell, with p = 0.061. More patients would narrow the interval. Note what this does not "
            "say. It does not say the share differs from 20 %. The 95 % interval, -0.492 to 11.4, still holds 0. "
            "In a report, write it like this. \"Of 200 patients, 50 (25.0 %) had an infection. This was the same "
            "as the planned 30 % within 10 percentage points (p = 0.049).\""
        ),
        references=("wellek2010", "sm_binom_tost", "sm_proportions_ztost"),
        terms=(),
        further=(
            "A coin maker wants to show that a new coin is fair enough. Heads between 40 % and 60 % of the time "
            "would do for a game.",
            "She flips the coin many times. One test asks: is the share of heads clearly above 40 %? Another "
            "asks: is it clearly below 60 %?",
            "Only if both answers are yes can she say the coin is fair enough. If either is unclear, she needs "
            "more flips.",
            "Note that she must choose the 40 % and the 60 % before she flips. Choosing them after she sees the "
            "count would be cheating.",
        ),
    ),
    Entry(
        keys=("table.compare_risks same_within=", "table.compare_risks same_within=, not_higher="),
        checklist=("I04",),
        title="Not worse by more than a margin: the non-inferiority test",
        question="Is the risk of death on a new medicine not higher than on usual care by more than 5 percentage "
                 "points?",
        idea=(
            "A new treatment may be cheaper, safer or easier to take. Then it need not be better. It is enough to "
            "show that it is not much worse. A non-inferiority test asks just that, in one direction. First you "
            "fix the margin: the largest loss you would accept for the other gains. Then one one-sided test asks "
            "whether the difference is clearly better than that margin. simplydata runs it at 5 %, and gives the "
            "one-sided 95 % interval. Medicine agencies usually ask for more: a one-sided test at 2.5 %. That is "
            "the upper end of the usual two-sided 95 % interval. In simplydata, same_within= gives the margin. "
            "Then you name the group that must not be worse. not_higher=\"new medicine\" says its risk must not be "
            "higher by more than the margin. not_lower= is the mirror, for outcomes where higher is better. "
            "Without either, compare_risks() with same_within= runs the two one-sided tests of equivalence. "
            "compare_averages_of() and compare_before_and_after() take the same options for averages. The margin "
            "is the hardest part. It must be set from earlier trials and clinical judgement, before the data are "
            "seen. Too wide a margin lets a worse treatment through."
        ),
        use_when=(
            "A new treatment has other gains, and you want to show it is not worse by more than a margin.",
            "The margin was fixed beforehand, from earlier studies and clinical judgement.",
            "Each group has enough people that the risks are not close to 0 or 100 %.",
        ),
        not_when=(
            "You want to show the two are the same in both directions. Use same_within= without not_higher= "
            "(this chapter).",
            "You want to show that the new treatment is better. Use a one-sided test, sides=1, in "
            "table.compare_risks (chapter 6).",
            "People were followed for different lengths of time. Shares of deaths are then not fair to compare. Set "
            "the margin for the hazard ratio instead, and read its interval from table.explain_survival (chapter "
            "11).",
            "The groups are small, or the risks are near 0 or 100 %. The Wald test used here is then too "
            "generous; check the margin against Newcombe's interval of table.compare_risks (chapter 6).",
        ),
        code=("underneath:table.compare_risks same_within=, not_higher=",),
        reading=(
            "25 of 60 patients died on the new medicine: 41.7 %. On usual care, 34 of 60 died: 56.7 %. "
            "Shares of "
            "deaths may be compared like this only when all patients were followed equally long. That is not so in "
            "this table: the other 61 were last seen at different times. So take the example as a pattern for the "
            "code, not as a finding. table.explain_survival (chapter 11) handles such data. Say the trial team set the margin at "
            "5 percentage points before the trial. The second line says how simplydata "
            "reads same_within=5 for risks. The risk difference is -15.0 points. The one-sided 95 % interval reaches "
            "at most -0.157 percentage points. That is well below the margin "
            "of 5. With equal follow-up, this would show that the new medicine is not worse by more than 5 points. "
            "Say its risk were truly higher by 5 "
            "points or more. Then a difference this far from that or further would turn up in about 1 study of 100 (p = "
            "0.013). That p-value also passes the stricter level that agencies use. The method line names the "
            "one-sided Wald z-test. In a report of a trial with equal follow-up, write it like this. \"All patients "
            "were followed for the full period. The risk of death was 41.7 % with the new medicine and 56.7 % with "
            "usual care. The new medicine was non-inferior within "
            "a margin of 5 percentage points (p = 0.013).\""
        ),
        references=("walker2011", "schuirmann1987", "newcombe1998", "ich_e9"),
        terms=("non-inferiority test",),
        further=(
            "A new pill is much cheaper than the old one. If it works almost as well, many more people could "
            "afford it.",
            "So the question is not whether it is better. It is whether it is not much worse. How much worse is "
            "too much? Doctors must agree on that before the trial starts.",
            "Then the trial checks one side only. Is the new pill clearly not worse than the old one by more than "
            "that amount?",
            "Pick the amount with care. If it is too generous, a pill that is truly worse could pass.",
        ),
    ),
    Entry(
        keys=("table.compare_averages_of period=",),
        checklist=("I05",),
        title="Two medicines the same in the body: average bioequivalence of a 2 x 2 crossover",
        question="Does a test tablet give the same drug level as the reference tablet, within 80 % to 125 %?",
        idea=(
            "Chapter 12 fitted the model of a 2 x 2 crossover trial. This entry reads the same example for the "
            "decision: are the two tablets bioequivalent? Agencies look at two drug levels. One is the AUC: the "
            "area under the curve of drug level over time. The other is Cmax, the highest level reached. Each must "
            "pass on its own; the example shows the AUC. Drug levels vary by a factor, not by a fixed amount. So "
            "the comparison is a ratio: the test level divided by the reference level. On the log scale, a ratio "
            "becomes a difference, and the two one-sided tests of this chapter apply. This gives the ratio of the "
            "geometric means, test over reference. The usual margin for bioequivalence is 80 % to 125 %. It looks "
            "lopsided, but it is even on the log scale: 125 % is 1 divided by 80 %. The rule is that the 90 % "
            "interval of the ratio lies inside it. That is the same as two one-sided tests at 5 % each. The limits "
            "come from the guidelines of medicine agencies, such as the European Medicines Agency, not from the "
            "data. Some drugs with a narrow safe range need tighter limits."
        ),
        use_when=(
            "Two forms of a medicine are compared in a 2 x 2 crossover trial.",
            "The outcome is a drug level, such as the AUC or Cmax, that is above 0 and varies by a factor.",
            "The limits, usually 80 % to 125 %, come from a guideline.",
        ),
        not_when=(
            "The two forms were given to separate groups of people. Use same_within= in "
            "table.compare_averages_of with for_each_group_in= on the logs (this chapter).",
            "There are more than two forms or periods. Use table.explain with grouped_by= (chapter 12).",
            "The margin is a difference in the data's units, not a ratio. Use same_within= with a number (this "
            "chapter).",
        ),
        code=("underneath:table.compare_averages_of period=",),
        reading=(
            "This is the example of chapter 12, read now for the decision. The test tablet gives 94.74 % of the "
            "reference level, as a ratio of geometric means. Its 90 % interval runs from 88.18 % to 101.80 %. Both "
            "ends lie inside 80.00 % to 125.00 %. So, for the AUC, the two made-up tablets are bioequivalent. A full "
            "study "
            "would check Cmax in the same way. The within-subject CV is 12.39 %. A larger CV would need more "
            "volunteers to fit the interval inside the limits. Note that the interval includes 100 %. A usual test "
            "would find no clear difference. That alone would prove nothing. What counts is that the whole "
            "interval lies inside the limits. In a report, write it like this. \"The ratio of geometric means for "
            "AUC, test over reference, was 94.74 % (90 % CI 88.18 % to 101.80 %). This lies within 80.00 % to "
            "125.00 %.\""
        ),
        references=("ema2010", "schuirmann1987", "senn2002"),
        terms=("Cmax",),
        further=(
            "A cheaper copy of a medicine must do the same job in the body as the original. One check is how much "
            "of the drug reaches the blood over time.",
            "Some people take up drugs more than others, by a factor. One person may get twice the level of "
            "another from the same tablet. So it makes sense to compare the two tablets as a ratio, within each "
            "person.",
            "Agencies say the copy is close enough if the ratio is between 80 % and 125 %. The whole likely range "
            "of the ratio must sit inside those limits, not only the best guess.",
        ),
    ),
]
