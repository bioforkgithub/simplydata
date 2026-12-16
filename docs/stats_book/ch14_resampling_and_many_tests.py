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
            "p-value below 0.05. That is some 100 false alarms. Each test is one more chance of one. Adjusted "
            "p-values allow for the number of tests. They come with one of two promises. The first is about any "
            "false alarm at all. Bonferroni's method multiplies each p-value by the number of tests. Holm's method, "
            "from chapter 5, does the same job a little better. Hochberg's and Hommel's methods do better still "
            "when the tests are independent. All four keep the family-wise error rate at 5 % or less. That is the "
            "chance of even one false alarm among all the tests. With thousands of tests, this is very strict. The "
            "second promise is about the share of false findings. The Benjamini-Hochberg method keeps the false "
            "discovery rate at 5 % or less. On average, at most 5 in 100 of the genes it picks are false alarms. "
            "It lets a few through, so it finds far more. It needs tests that are independent, or linked in the "
            "same direction. The Benjamini-Yekutieli method keeps the promise however the tests are linked. It "
            "pays for that by finding less."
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
            "Bonferroni's method leaves 43 genes below 0.05. Holm's, Hochberg's and Hommel's methods also leave 43. "
            "They can never find fewer than Bonferroni, but here they find no more. The Benjamini-Hochberg method "
            "leaves 205 genes. That is almost five times as many, because it lets a few false alarms through. Its "
            "line says about 5 % of these are expected to be false alarms. Strictly, the promise is at most 5 %, "
            "on average over many studies. The Benjamini-Yekutieli method leaves 92. It allows for any link "
            "between the tests, so it finds less. Choose the method before you look at the results. Picking the "
            "one that finds most would break its promise. In a report, write it like this. \"Of 2000 genes, 205 "
            "had a Benjamini-Hochberg adjusted p-value below 0.05.\""
        ),
        references=("holm1979", "benjamini1995", "benjamini2001", "hochberg1988"),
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
            "the share of true nulls: the tests with truly nothing to find. It reads this share from the large "
            "p-values. When there is nothing to find, p-values spread evenly from 0 to 1. So the number of large "
            "p-values shows roughly how many true nulls there are. simplydata calls R qvalue, the package of "
            "Storey's own group. Each test then gets a q-value. It is the false discovery rate you accept if you "
            "call this test, and every test with a smaller p-value, a finding. The local false discovery rate is "
            "something else. It is the chance that this one test, on its own, is a false alarm. The two-stage "
            "method of Benjamini, Krieger and Yekutieli also estimates the number of true nulls. It runs in "
            "Python, through statsmodels. All three need many p-values. With fewer than 100, the estimated share "
            "is shaky, and a note says so."
        ),
        use_when=(
            "You have hundreds or thousands of p-values, such as one for each gene.",
            "You expect a fair share of the tests to find something real.",
            "You want a q-value for each test, or the chance that one given finding is false.",
        ),
        not_when=(
            "You have fewer than about 100 tests. Use test_method=\"benjamini-hochberg\" (this chapter).",
            "Even one false alarm would be costly. Use Holm's method, the default of "
            "table.add_adjusted_p_value_column (this chapter).",
            "R is not installed. Use test_method=\"two-stage\", which needs only Python (this chapter).",
            "The p-values are not spread evenly when nothing is going on, such as p-values from discrete counts. "
            "The share of true nulls is then off; use test_method=\"benjamini-hochberg\" (this chapter).",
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
            "To judge the catch, it helps to know how many boots lie on the sea floor. Storey's method guesses "
            "that from the tests that found nothing. If few tests are boots, it can keep more of the catch.",
        ),
    ),
    Entry(
        keys=("table.combine_studies p_values=", 'table.combine_studies p_values= with test_method="stouffer"'),
        checklist=("G13",),
        title="One answer from several p-values: Fisher's and Stouffer's methods",
        question="I have only the p-values of several tests. Taken together, do they show that something is real?",
        idea=(
            "Sometimes you have only p-values, not the effects behind them. Old papers may give nothing else. "
            "Combining the p-values gives one answer to one question. Could all the starting claims be true "
            "together? The answer is a combined p-value. Fisher's method of combining p-values in effect "
            "multiplies them. A very small p-value pulls the result down hard. So one strong result can make the "
            "combined p-value small on its own. Stouffer's method turns each p-value into a z-score of the bell "
            "shape. It adds the z-scores and divides by the square root of how many there are. One very small "
            "p-value then counts for less. Many small effects in the same direction count for more. Each method "
            "is best against its own kind of effect, so choose before you look. Neither says how big an effect "
            "is, or which test has it. Both assume the tests are independent. With one-sided p-values, effects in "
            "opposite directions cancel out in Stouffer's method. Two-sided p-values hide the direction, so both "
            "methods then count effects either way."
        ),
        use_when=(
            "You have p-values from several independent tests, but not the effects behind them.",
            "You want to know whether any of the tests found something real.",
            "You expect one or two strong effects: use Fisher's method, the default.",
            "You expect many small effects in the same direction: use test_method=\"stouffer\".",
        ),
        not_when=(
            "You have each study's effect and its wobble. Combine those with estimates= in table.combine_studies "
            "(chapter 16); it also says how big the effect is.",
            "You want to know which of the tests found something. Use table.add_adjusted_p_value_column (this "
            "chapter).",
            "The tests share data, such as several tests on the same people. The combined p-value is then too "
            "small; report the tests with add_adjusted_p_value_column() instead (this chapter).",
        ),
        code=("underneath:table.combine_studies p_values=",
              'underneath:table.combine_studies p_values= with test_method="stouffer"'),
        reading=(
            "Both parts keep the first 10 genes of the table. Fisher's method gives a combined p-value of 0.0217, "
            "with a chi-square of 34.7. Say none of the 10 effects were real. Then p-values this small together "
            "would turn up in about 2 studies of 100. The last line of each part is the p-value again, from the result. "
            "Stouffer's method gives 0.270, with z = 0.613. Here the data cannot tell. Why do they differ so much? "
            "The fourth gene, G0004, has a tiny p-value, below 1 in 10,000. The other nine are all above 1 in 20. "
            "That one tiny value drives Fisher's answer. Stouffer's method weighs it less, so its answer stays large. The "
            "method lines give a warning. Combining p-values says whether any effect is real, not how big it is. "
            "In a report, write it like this. \"Fisher's method gave a combined p-value of 0.022 for the 10 genes, "
            "mainly from gene G0004.\""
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
            "Chapter 3 met the bootstrap. It draws your rows again at random, with replacement, many times. Each "
            "draw is a resample. The summaries of the resamples show how much your summary wobbles. There are "
            "several ways to turn them into an interval. The percentile interval simply takes the middle 95 % of "
            "them. The BCa interval, the default, moves both ends a little. It corrects for resampled summaries "
            "that lean to one side, or sit off-centre. That makes it more accurate in general. The percentile "
            "interval is simpler. It still works when the summaries take too few different values for BCa. The "
            "same idea works for a model. interval_by=\"bootstrap\" in explain() draws whole rows, and fits the "
            "model again to each new table. This is case resampling: each row keeps its columns together. It "
            "needs no bell shape and no even spread of the leftovers. The bootstrap has limits. With fewer than "
            "about 20 rows, its intervals tend to be too narrow. It fails for summaries like the largest value, "
            "which a resample can never go beyond. The jackknife leaves out one row at a time instead. simplydata "
            "does not offer it."
        ),
        use_when=(
            "You want an interval for a summary with no simple formula, such as the standard deviation of lopsided "
            "values.",
            "You want intervals for a model's effects, and the leftovers are lopsided or unevenly spread.",
            "You have about 20 independent rows or more.",
            "You want the interval to repeat: with_seed= fixes the draws.",
        ),
        not_when=(
            "You have fewer than about 20 rows. Bootstrap intervals are then too narrow; for an average, use the t "
            "interval of find_summary_of() (chapter 3).",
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
            "more dollars. The bootstrap interval runs from -22.9 to 448. Its low end lies close to 0. The "
            "p-value, 0.049, lies just below 0.05. Both say the same: the evidence of a link is weak. The p-value "
            "comes from the model's usual t-test, which assumes an even spread of the leftovers. The bootstrap "
            "interval does not. The rows were drawn only 999 times, with seed 1, so that the example runs fast. "
            "With so few resamples, the ends move with the seed. Here the low end can land on either side of 0. "
            "For a report, keep the default of 9999 resamples. Then write it like this, with your own numbers. "
            "\"Each extra year of schooling went with ... more dollars (95 % BCa bootstrap interval ... to ...; "
            "9999 resamples of whole rows, seed 1).\""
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
            "sign of the row's change. It works out the average change again, 9999 times. The p-value counts how "
            "often a shuffled average change is at least as big as the real one. This is fair when, with no true "
            "change, each change is as likely to go up as down. For a correlation, simplydata shuffles one column "
            "against the other. Each shuffle breaks any link, and gives a new r. The p-value counts how often a "
            "shuffled r is at least as strong as the real one. This tests that the columns are unlinked in every "
            "way, not only that r is 0. In every shuffling test, the real data count as one of the shuffles. So "
            "the p-value is never 0. With 9999 shuffles, the smallest p-value is 0.0002."
        ),
        use_when=(
            "The same people or things were measured twice, and you doubt the t distribution fits, such as with "
            "few rows.",
            "You want a p-value for a correlation without assuming bell-shaped values.",
            "Swapping is fair when nothing is going on: each change as likely up as down, or the columns truly "
            "unlinked.",
            "You want a p-value that anyone can repeat with the same seed.",
        ),
        not_when=(
            "The changes may lean one way even with no true change. Swapping then misleads, as does the "
            "signed-rank test; use test_method=\"sign\" in table.compare_before_and_after (chapter 4).",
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
            "subject. On average, Science is 6.89 marks higher than Maths. The interval runs from -3.09 to 16.9. "
            "The p-value from swapping is 0.163. If there were truly no change, a change this big or bigger would "
            "turn up in about 16 studies of 100. There are only 18 children, so this check on the t distribution "
            "is welcome. The values in each row were swapped 9999 times, with seed 1. Another seed may move the "
            "p-value by about 1 in 100. The second part tests the link between two blood tests of 200 patients. "
            "Pearson's r is 0.22, a weak link going up. The p-value from shuffling is 0.008. If the two were truly "
            "unlinked, a link this strong would turn up in about 1 study of 100. The values of both blood tests "
            "are lopsided, so the shuffled p-value is the safer one. In a report, write it like this. \"Science "
            "marks were 6.89 higher on average than Maths marks (95 % CI -3.09 to 16.9). The p-value from 9999 "
            "random swaps (seed 1) was 0.163.\""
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
    Entry(
        keys=(),
        checklist=("H03", "H05"),
        title="P-values from simulated data: Monte Carlo tests of a shape and of a cross table",
        question="The formula behind my test does not fit my data. Can the computer find the p-value by simulation?",
        idea=(
            "Many p-values come from a formula, such as the chi-square distribution. Some formulas only hold for "
            "large samples. For some tests there is no formula at all. A Monte Carlo p-value gets round this by "
            "simulation. The computer makes many data sets in which the starting claim is true. It works out the "
            "test's number for each one. The p-value is about the share of simulated numbers at least as extreme "
            "as yours. Hope described this recipe in 1968. Chapter 3 used it for a shape. To test whether daily "
            "sales follow a lognormal shape, simplydata fits that shape. It then draws 9999 samples from the "
            "fitted shape, and fits each one again. Chapter 6 used it for a cross table. With small expected "
            "counts, the chi-square formula is off. simplydata then makes 9999 random tables with the same row "
            "and column totals. As with shuffling, your own data count as one of the draws. So the p-value is "
            "never 0. The seed fixes the draws, so the same code gives the same p-value."
        ),
        use_when=(
            "The usual formula for the p-value holds only for large samples, and yours is small.",
            "The shape's parameters were fitted to the same values you test.",
            "A cross table has expected counts below 5.",
        ),
        not_when=(
            "The usual formula fits, such as a cross table with large expected counts. Use the default of "
            "table.compare_counts_of (chapter 6).",
            "A 2 x 2 table has small counts. Fisher's exact test is exact and needs no seed; use "
            "test_method=\"fisher\" (chapter 6).",
            "You want to choose among several shapes. Use table.compare_distributions_for (chapter 2).",
        ),
        code=('underneath:table.compare_shape_to shape="lognormal"',
              'underneath:table.compare_counts_of p_value_by="shuffling"'),
        reading=(
            "The first part tests whether the daily sales follow a lognormal shape. 10 empty cells are skipped, "
            "leaving 170 values. The Anderson-Darling number is A = 0.283. From 9999 simulated samples, each fitted "
            "again, the p-value is 0.652. Nothing argues against the lognormal shape. That does not prove the "
            "shape is right. The second part asks whether infection goes with age group, in 200 patients. The "
            "chi-square is 4.47. From 9999 random tables with the same totals, the p-value is 0.111. If the two "
            "were truly unrelated, differences this big or bigger would turn up in about 11 studies of 100. So "
            "there is no clear sign of a link. Both p-values used seed 1. Another seed may change the last digit. "
            "In a report, write it like this. \"Infection did not clearly differ by age group (chi-square = 4.47; "
            "p = 0.111 from 9999 random tables, seed 1).\""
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
            "There are three groups or more. Use same_within= with three groups, Wellek's test (this chapter).",
            "The values are drug levels, and the margin is a ratio. Use period= with same_within=[0.8, 1.25] "
            "(this chapter).",
        ),
        code=("underneath:table.compare_averages_of same_within=",
              "underneath:table.compare_before_and_after same_within="),
        reading=(
            "The first part compares the marks of pupils with and without breakfast. Say the school decided "
            "beforehand that a gap of up to 5 marks would not matter. The difference, no breakfast minus breakfast, "
            "is -3.40 marks. The 90 % interval runs from -6.26 to -0.546. It does not lie inside -5 to 5. So the data "
            "cannot tell whether the groups are the same within 5. The larger of the two p-values is 0.178. "
            "The 95 % interval, -6.82 to 0.00914, holds 0, so a usual test finds no clear difference either. So "
            "neither a difference nor sameness is shown. That is "
            "the point of this test: no clear difference is not evidence of no difference. The second part "
            "compares two blood pressure devices on the same 200 patients. Standards for such devices accept an "
            "average gap of up to 5 mmHg. Device B reads 2.18 mmHg higher on average. The 90 % interval, 1.61 to "
            "2.75, lies inside -5 to 5. So the two devices are the same within 5 mmHg. The p-value line shows "
            "this would happen in fewer than 1 study in 10,000 if they truly differed by more. A difference can "
            "be clear and still too small to matter. In a report, write it like this. "
            "\"Device B read 2.18 mmHg higher than device A (90 % CI 1.61 to 2.75), within the margin of 5 mmHg "
            "set beforehand.\""
        ),
        references=("schuirmann1987", "lakens2017", "walker2011"),
        terms=("equivalence test", "equivalence margin", "two one-sided tests"),
        further=(
            "A baker wants to swap one flour for a cheaper one. She does not need the new loaf to be better. She "
            "needs it to be as good. A loaf 5 grams lighter would not matter to anyone.",
            "So she bakes with both flours and weighs the loaves. If the new loaves differ by less than 5 grams, "
            "with room to spare, she can switch.",
            "Note what would not do. Finding no clear difference is not enough. With only a few loaves, even a "
            "big difference could hide in the noise.",
            "She must show that the whole range of likely differences sits inside her 5 grams. And she must pick "
            "the 5 grams before she weighs a single loaf.",
        ),
    ),
    Entry(
        keys=("table.compare_averages_of same_within= (3 groups)", "table.compare_spreads_of same_within="),
        checklist=(),
        title="Three groups or more the same: Wellek's equivalence test of averages and of spreads",
        question="Are the averages of three classes, or their spreads, the same within a margin?",
        idea=(
            "With three groups or more, there is no single difference to put inside a margin. Wellek's test "
            "measures how far the group averages spread out around their overall average. It puts that spread in "
            "units of the standard deviation within the groups. The margin, Wellek's psi, is a number in those "
            "units. A psi of 0.5 lets the averages spread by up to half a standard deviation. The test asks "
            "whether the spread of the averages is clearly below that margin. simplydata uses Welch's form, so "
            "the groups may differ in spread. The same idea works for spreads. compare_spreads_of() with "
            "same_within= asks whether groups are equally spread out. It measures each value's distance from its "
            "group's median, as Levene's test does in chapter 5. Then it runs Wellek's test on those distances. "
            "As with two groups, the margin must be set beforehand. Wellek's guide calls 0.25 strict and 0.5 "
            "loose. A margin from your own field is better than either. The answer is one of three: the same "
            "within the margin, different, or the data cannot tell."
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
            "The first part compares the marks of the blue, green and red classes. Their averages are 47.5, 50.0 "
            "and 48.0. Wellek's effect, psi squared, is 0.0290. It must be below 0.0943 for the test to call the "
            "averages the same. It is, so the averages are the same within psi = 0.5. Say the averages truly "
            "spread by psi = 0.5 or more. Then averages this close would turn up in about 3 studies of 1000. The "
            "method line names Welch's ANOVA, with F = 0.869. The note says how psi is worked out. The second "
            "part compares the spreads. The standard deviations are 12.4, 10.4 and 10.5. Cohen's f squared is "
            "0.00792, below the limit of 0.0159. So the spreads are the same within psi = 0.5 too, with p = 0.009. "
            "In a report, write it like this. \"The average marks of the three classes were 47.5, 50.0 and 48.0. "
            "They were the same within Wellek's psi of 0.5, set beforehand (p = 0.003).\""
        ),
        references=("wellek2010", "lakens2017"),
        terms=("Wellek's test",),
        further=(
            "With two groups, sameness is easy to picture. The gap between them must be small.",
            "With three groups, there are three gaps. One way to sum them up is to ask how far the group "
            "averages scatter around their common middle.",
            "If the scatter is tiny next to how much single values vary, the groups are much alike. Wellek's "
            "test checks whether the scatter is clearly smaller than a limit you set in advance.",
            "Here the limit is in standard deviations. A limit of half a standard deviation is a loose one. Choose "
            "it from what matters in your field, not from your data.",
        ),
    ),
    Entry(
        keys=("table.compare_percent_to same_within=",
              'table.compare_percent_to same_within= with p_value_by="formula"'),
        checklist=("I03",),
        title="A percent the same as a target: two one-sided exact binomial tests",
        question="Is the share of pupils who passed the same as 50 %, within 10 percentage points?",
        idea=(
            "The same idea works for one percent against a target. Say a school wants to show that its pass rate "
            "is close to 50 %. It decides beforehand that 10 percentage points either way would not matter. So "
            "the equivalence margin runs from 40 % to 60 %. compare_percent_to() with same_within=10 runs two "
            "one-sided tests. One asks whether the percent is clearly above 40 %. The other asks whether it is "
            "clearly below 60 %. By default, each is an exact binomial test, as in chapter 3. With "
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
            "The first part tests the pass rate of 180 pupils: 78 passed, which is 43.3 %. The target is 50 %, with "
            "a margin of 10 points. The difference is -6.67 points. The 90 % interval runs from -12.9 to -0.265. "
            "Its low end lies below -10. So the data cannot tell whether the rate is the same as 50 % within 10 "
            "points. The test against 40 % gives p = 0.201, and this larger p-value counts. More pupils would "
            "narrow the interval. The second part uses a target of 45 % and a lopsided margin, from 5 points below "
            "to 10 above. The z-tests give a difference of -1.67 points, with a 90 % interval from -7.60 to 4.46. "
            "Its low end falls below -5. So again the data cannot tell, with p = 0.181. Note what this does not "
            "say. It does not say the rate differs from the target. In the first part, the 95 % interval, -14.0 "
            "to 0.909, still holds 0. In a report, write it like this. \"The pass rate was 43.3 % (78 of 180). "
            "Equivalence to 50 % within 10 percentage points was not shown (p = 0.201).\""
        ),
        references=("schuirmann1987", "walker2011"),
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
            "whether the difference is clearly better than that margin. That matches asking whether the "
            "one-sided 95 % interval stays on the good side of the margin. In simplydata, same_within= gives the "
            "margin. Then you name the group that must not be worse. not_higher=\"new medicine\" says its risk "
            "must not be higher by more than the margin. not_lower= is the mirror, for outcomes where higher is "
            "better. Without either, compare_risks() with same_within= runs the two one-sided tests of "
            "equivalence. compare_averages_of() and compare_before_and_after() take the same options for "
            "averages. The margin is the hardest part. It must be set from earlier trials and clinical "
            "judgement, before the data are seen. Too wide a margin lets a worse treatment through."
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
            "The groups are small, or the risks are near 0 or 100 %. The Wald test used here is then too "
            "generous; check the margin against Newcombe's interval of table.compare_risks (chapter 6).",
        ),
        code=("underneath:table.compare_risks same_within=, not_higher=",),
        reading=(
            "25 of 60 patients died on the new medicine: 41.7 %. On usual care, 34 of 60 died: 56.7 %. Say the "
            "trial team set the margin at 5 percentage points before the trial. The second line says how simplydata "
            "reads same_within=5 for risks. The risk difference is -15.0 points: fewer deaths on the new medicine. "
            "The one-sided 95 % interval reaches at most -0.157. That is well below the margin of 5. So the new "
            "medicine is not worse by more than 5 points. Say its risk were truly higher by 5 points or more. Then a "
            "difference this far from that would turn up in about 1 study of 100 (p = 0.013). The method line "
            "names the one-sided Wald z-test. In a report, write it like this. \"The risk of death was 41.7 % with "
            "the new medicine and 56.7 % with usual care. The new medicine was non-inferior within a margin of 5 "
            "percentage points (upper one-sided 95 % limit -0.157; p = 0.013).\""
        ),
        references=("walker2011", "schuirmann1987", "newcombe1998"),
        terms=("non-inferiority test",),
        further=(
            "A new pill is much cheaper than the old one. If it works almost as well, many more people could "
            "afford it.",
            "So the question is not whether it is better. It is whether it is not much worse. How much worse is "
            "too much? Doctors must agree on that before the trial starts.",
            "Then the trial checks one side only. Is the new pill clearly no worse than the old one by more than "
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
            "Chapter 12 showed how a crossover trial works. Here the focus is the decision. The drug level is "
            "measured as the AUC: the area under the curve of drug level over time. Drug levels vary by a factor, "
            "not by a fixed amount. So the comparison is a ratio: the test level divided by the reference level. "
            "On the log scale, a ratio becomes a difference, and the two one-sided tests of this chapter apply. "
            "simplydata fits the model on the logs, then takes the answer back to a ratio. This gives the ratio "
            "of the geometric means, test over reference. The usual margin for bioequivalence is 80 % to 125 %. It "
            "looks lopsided, but it is even on the log scale: 125 % is 1 divided by 80 %. The rule is that the 90 % "
            "interval of the ratio lies inside it. That is the same as two one-sided tests at 5 % each. The limits "
            "come from the guidelines of medicine agencies, such as the European Medicines Agency, not from the "
            "data. Some drugs with a narrow safe range need tighter limits."
        ),
        use_when=(
            "Two forms of a medicine are compared in a 2 x 2 crossover trial.",
            "The outcome is a drug level, such as the AUC, that is above 0 and varies by a factor.",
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
            "The 18 volunteers took both tablets, 9 in each order. The test tablet gives 94.74 % of the reference "
            "level, as a ratio of geometric means. Its 90 % interval runs from 88.18 % to 101.80 %. Both ends lie "
            "inside 80.00 % to 125.00 %. So the two tablets are bioequivalent. The within-subject CV is 12.39 %: "
            "how much one person's level moves between periods. A larger CV needs more volunteers to fit the "
            "interval inside the limits. Note that the interval includes 100 %. A usual test would find no clear "
            "difference. That alone would prove nothing. What counts is that the whole interval lies inside the "
            "limits. The method line names the model, and the last line says why simplydata does not test for "
            "carry-over first. In a report, write it like this. \"The ratio of geometric means for AUC, test over "
            "reference, was 94.74 % (90 % CI 88.18 % to 101.80 %). This lies within 80.00 % to 125.00 %.\""
        ),
        references=("ema2010", "schuirmann1987", "senn2002"),
        terms=(),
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
