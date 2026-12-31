"""Chapter 3 of "Statistics with simplydata": samples, confidence intervals and the idea of a test.

One Entry per method (docs/stats_book/plan.py says what an entry holds). The code of each entry is taken by key from
an example that a test already runs; the text is written for this book (CC BY 4.0, docs/stats_book/LICENSE).
"""

from __future__ import annotations

from stats_book.plan import Entry

ENTRIES = [
    # ---------------------------------------------------------------- from a sample to the population
    Entry(
        keys=('table.find_summary_of show="standard error"',),
        checklist=("A03",),
        title="How much an average wobbles: the standard error and the t interval of an average",
        question="How far could the average of my rows be from the average of everyone?",
        idea=(
            "A Maths class has 18 children. Their average mark is 62.8. Test 18 other children, and the average "
            "comes out a little different. Test another 18, and it moves again. The children you measured are a "
            "sample. Everyone you could have measured is the population. The average of the population is the "
            "true average. You never see it. You only see the average of your sample. How much a sample average "
            "moves from sample to sample is its wobble. Textbooks call the wobble the standard error. It grows "
            "with the spread of the values. It shrinks as the sample grows: four times as many values halve it. "
            "A confidence interval turns the wobble into a range. The 95 % interval of an average reaches about "
            "two wobbles to each side. Repeat the study many times, and about 95 of 100 such intervals hold the "
            "true average. This one is the t interval, because it uses the t distribution of chapter 2. With few "
            "values, t reaches further out than the bell shape. So small samples get wider intervals."
        ),
        use_when=(
            "You report the average of a sample, and want to say how precise it is.",
            "The values are close to bell-shaped, or there are 30 values or more and they are not strongly "
            "lopsided.",
            "Each row is a separate person or thing, measured once.",
            "You need the wobble itself, for a table or for error bars.",
        ),
        not_when=(
            "You want to say how far the values spread, not how sure the average is. Use "
            "table.find_standard_deviation_of (chapter 1).",
            "The values are lopsided, and their median describes them better. Use table.find_interval_of with "
            "\"median\" (this chapter).",
            "You want to test the average against a fixed number. Use table.compare_average_to (this chapter).",
            "Rows come in clusters, such as several marks of each child. Use grouped_by= in table.explain "
            "(chapter 12).",
            "The rows come from a survey with weights. Use table.use_survey_design (chapter 15).",
        ),
        code=('underneath:table.find_summary_of show="standard error"',),
        reading=(
            "The code keeps the 18 Maths rows, one for each child. The summary line gives three numbers. The average "
            "mark is 62.78. The wobble of the average is 3.83 marks. The 95 % interval runs from 54.69 to 70.87. That "
            "is the average plus and minus 8.09 marks, a little more than two wobbles. With only 18 values, t asks for "
            "2.11 wobbles instead of 2. The last line repeats the wobble with all its digits, read from the result "
            "table. How do you read the interval? True averages from 54.7 to 70.9 are in line with these 18 marks. It "
            "does not say that 95 % of the children score in it. Only 6 of the 18 marks lie inside it. Single values "
            "spread far more than their average wobbles. With 72 children of the same spread, the wobble would be "
            "about half as big. In a report, write: \"The average mark was 62.8 (95 % confidence interval 54.7 to "
            "70.9; t interval, n = 18).\" If a journal asks for the wobble, say which number it is."
        ),
        references=("altman2005", "student1908"),
        terms=("sample", "population", "wobble", "confidence interval", "t interval"),
        further=(
            "Picture a large bag of marbles, each with a number on it. You may take out 18 marbles, but never look at "
            "all of them. The 18 you take are your sample; the whole bag is the population. Work out the average of "
            "your 18. Put them back, shake the bag, and take 18 again. The new average is a little different, because "
            "other marbles came out.",
            "Do this a thousand times, and the averages pile up around the average of the whole bag. The width of that "
            "pile is the wobble. Two things make it wide. The numbers in the bag may lie far apart. Or you may take "
            "only a few marbles.",
            "With more marbles each time, the averages crowd closer together. A confidence interval uses this. It is a "
            "range around your one average, wide enough to catch the bag's average in most samples. A 95 % interval "
            "catches it in about 95 samples of 100. You cannot know whether yours is one of the 95. That is why it is "
            "a range, not a promise.",
        ),
    ),
    Entry(
        keys=("table.find_interval_of", 'table.find_interval_of summary="standard deviation"'),
        checklist=("A15", "A16"),
        title="A range of likely values for any summary: the bootstrap confidence interval",
        question="How sure can I be of a median, a standard deviation or another summary?",
        idea=(
            "The previous entry had a rule for the wobble of an average. Most other summaries have no simple rule. The "
            "median and the standard deviation are two of them. The bootstrap finds the wobble by trying. It treats "
            "your rows, a sample drawn at random, as a small copy of the population. It draws rows from them at "
            "random, as many as you have. A row can be drawn twice, or not at all. Each such draw is a resample. "
            "simplydata works out the summary in each of 9999 resamples. The spread of those 9999 answers shows how "
            "much the summary wobbles. The interval comes from them. simplydata uses the BCa interval (bias-corrected "
            "and accelerated). It moves the ends of the middle 95 % of the answers a little. That corrects for answers "
            "that lean to one side, or are shifted a little from the true value. The seed fixes the random draws, so "
            "the same code gives the same interval again. With fewer than about 20 values, bootstrap intervals tend to "
            "be too narrow."
        ),
        use_when=(
            "You want an interval for a median, a standard deviation, a percentile or another summary.",
            "You want an interval that does not assume a bell shape.",
            "You have about 20 values or more, each from a separate person or thing.",
            "You have a summary of your own, written as a function that gets the numbers.",
        ),
        not_when=(
            "You want the interval of an average from bell-shaped values. The t interval needs no resampling: use "
            "find_summary_of(show=[\"confidence interval\"]) (this chapter).",
            "You have few values and want the interval of a median. Use find_median_of(interval=), which needs no "
            "resampling (chapter 1).",
            "You want the interval of a percent. Use table.compare_percent_to (this chapter).",
            "The rows are not independent, such as repeated marks of the same child. Plain resampling breaks the "
            "links; use grouped_by= in table.explain (chapter 12).",
            "You want the interval of an estimate of a model. Use interval_by=\"bootstrap\" in table.explain "
            "(chapter 14).",
        ),
        code=("help:table.find_interval_of", "underneath:table.find_interval_of",
              'underneath:table.find_interval_of summary="standard deviation"'),
        reading=(
            "The first part keeps the Maths rows and asks for the median of each class, with its interval. Class A has "
            "a median of 73.5, with an interval from 60 to 77.5. Class B has 67.5, from 43.5 to 86. Class C has 57, "
            "from 39 to 67. Each class has only 6 children, so the intervals are wide. Even so, the note warns that "
            "with fewer than 20 values they are often too narrow. Overlapping intervals do not show that the classes "
            "are alike. Chapter 5 compares several groups with a test. The second part gives the average of all 18 "
            "marks: 62.78, from 55 to 69.67. The t interval of the previous entry ran from 54.69 to 70.87, so the two "
            "roughly agree. The third part gives the standard deviation: 16.26, from 12.3 to 21.92. That interval is "
            "not the same width on both sides of 16.26: it reaches further up than down. The method line names the "
            "seed, so a reader can repeat it. In a report, write: \"The median mark of class A was 73.5 (95 % BCa "
            "bootstrap interval 60 to 77.5; 9999 resamples, seed 1).\""
        ),
        references=("efron1987", "diciccio1996", "hesterberg2015"),
        terms=("bootstrap", "resample"),
        further=(
            "Suppose you have no rule for how much a median wobbles. You could take many samples from the population "
            "and watch. But you have only one sample. The bootstrap makes your sample stand in for the population. "
            "Write each of your values on a slip and put the slips in a hat.",
            "Draw a slip, note it, and put it back. Do this as many times as you have values. Some slips come out "
            "twice, others not at all. Work out the median of what you drew.",
            "Repeat this thousands of times. The medians you get spread out, much as the medians of real new samples "
            "would. A computer does the drawing in a moment. The method works because a fair sample looks, roughly, "
            "like the population it came from. With very few values that is less true, so the result is less "
            "trustworthy.",
        ),
    ),
    # ---------------------------------------------------------------- the idea of a test: one average
    Entry(
        keys=("table.compare_average_to", 'table.compare_average_to test_method="z"'),
        checklist=("B01", "B12"),
        title="One average against a number: the one-sample t-test and the z-test",
        question="Is the average really different from a number I chose, or could the gap be chance?",
        idea=(
            "A national test is set so that the average mark is 60. The 18 children of one class average 62.8. "
            "Is this class really above 60? Or could 18 children average 62.8 by chance, when the true average is "
            "60? A test answers this kind of question. It starts by supposing there is nothing to find: the true "
            "average is 60. This starting claim, that there is nothing to find, is what textbooks call the null "
            "hypothesis. Then it asks how surprising your data would be. The t-test divides the gap, 2.8, by "
            "the wobble of the average. The answer, t, is the gap measured in wobbles. A t near 0 is easy to get "
            "by chance. A t beyond about 2, either way, is hard to get. The p-value says how often a gap this big "
            "or bigger would turn up by chance alone, if the true average were 60. A small p-value, below 0.05 by "
            "custom, says chance alone is a poor explanation. A large p-value does not show that the average is "
            "60. The z-test is the same, but it uses a spread known beforehand, not one taken from the data."
        ),
        use_when=(
            "One column holds numbers, and you have a fixed number to compare its average with.",
            "The number comes from outside the data: a standard, a target or a past value.",
            "The values are close to bell-shaped, or there are 30 values or more and they are not strongly "
            "lopsided.",
            "Use the z-test only when the spread is known beforehand, such as from the makers of a test.",
        ),
        not_when=(
            "You compare the averages of two groups. Use table.compare_averages_of (chapter 4).",
            "The same people are measured twice, and you compare the two. Use table.compare_before_and_after "
            "(chapter 4).",
            "The values are clearly lopsided. The Wilcoxon signed-rank test, based_on=\"ranks\" (chapter 4), "
            "assumes values spread evenly on both sides of their middle, so it does not fit either. Use the "
            "interval of the median, table.find_interval_of with \"median\" (this chapter).",
            "You want to show that the average is close to the number. A large p-value cannot show that. Use "
            "same_within= (equivalence, chapter 14).",
            "You compare several averages with several numbers at once. Use compare_average_to() with a list of "
            "columns (this chapter).",
        ),
        code=("help:table.compare_average_to", 'underneath:table.compare_average_to test_method="z"'),
        reading=(
            "The first part is the t-test on the 18 Maths marks. Line 2 gives the average, 62.8, which is 2.78 above "
            "60. \"CI\" is short for confidence interval. It runs from 54.7 to 70.9, the t interval of the first "
            "entry. It holds 60, so 60 is in line with these marks. Cohen's d is 0.171. It is the gap divided by the "
            "standard deviation. It tells how big the gap is, whatever the units. Line 3 gives the p-value: 0.479. If "
            "the true average were 60, a gap this big or bigger would turn up in about 48 studies of 100. So chance "
            "explains the gap easily. Line 4 names the test: t = 0.725, with 17 degrees of freedom (df). They pick the "
            "member of the t family: here 18 minus 1. The second part is the z-test, with a spread of 15 known "
            "beforehand. Its z is 0.786 and its p-value 0.432. Its interval, 55.8 to 69.7, is narrower here, for two "
            "reasons. The known spread, 15, is smaller than the spread of the marks, 16.26. And the z-test uses the "
            "bell shape, not t, because it guesses no spread from the data. In a report, write: \"The average mark "
            "(62.8; 95 % CI 54.7 to 70.9) did not differ clearly from 60 (one-sample t-test, t = 0.725, df = 17, p = "
            "0.479).\""
        ),
        references=("student1908", "wasserstein2016"),
        terms=("test", "starting claim", "p-value", "t-test", "degrees of freedom", "z-test", "Cohen's d"),
        further=(
            "A test works like a court that starts from “not guilty”. The starting claim is that nothing is going on: "
            "the true average is the number you chose. The data are the evidence. The test asks how often evidence "
            "this strong or stronger would turn up if the starting claim were true.",
            "That share is the p-value. If it is small, the starting claim is hard to believe. If it is large, the "
            "claim survives, but it is not proven. A court that lets someone go has not shown that they are innocent. "
            "The cut at 0.05 is only a custom.",
            "A p-value of 0.04 and one of 0.06 say almost the same thing. A p-value also says nothing about how big or "
            "how important a gap is. For that, look at the gap itself and its confidence interval. So report all "
            "three: the gap, the interval and the p-value.",
        ),
    ),
    Entry(
        keys=("table.compare_average_to a list of columns",),
        checklist=(),
        title="Several averages against numbers at once: Hotelling's T-squared test",
        question="Are the averages of several columns, together, equal to the numbers I chose?",
        idea=(
            "A school wants its pupils to average 60 marks and 8 hours of sleep. You could test each column on its "
            "own, as in the previous entry. But each test is a chance of a false alarm: a small p-value when nothing is "
            "there. Two tests give two such chances. And the columns may be linked, as when pupils who sleep more also "
            "score more. Hotelling's T-squared test asks one question about all the columns at once. Are the averages, "
            "together, the numbers given? It is the t-test for several columns. It measures how far the averages lie "
            "from the numbers, in wobbles. It allows for how much they wobble together. It looks for a difference in "
            "any direction. The answer comes as an F value, a number like t for several columns. F has two degrees of "
            "freedom. The first is the number of columns. The second is the number of rows minus the number of "
            "columns. A p-value comes with it. A row with an empty cell in any of the columns is left out, because "
            "each row must give all the values. simplydata also gives the interval of each average on its own."
        ),
        use_when=(
            "Two or more columns of numbers are measured on the same rows.",
            "You have a target number for the average of each column.",
            "You want one answer for all the columns, not one test each.",
            "There are many more rows than columns.",
        ),
        not_when=(
            "You care about each column on its own. Use table.compare_average_to with one column (this chapter).",
            "You compare the averages of several columns between groups. Use compare_averages_of() with a list of "
            "columns (MANOVA, chapter 5).",
            "You compare the columns with each other, such as one score at three times. Use "
            "table.compare_matched_columns (chapter 12).",
            "You want to test one direction only. Hotelling's test has none. Use sides=1 on one column at a time "
            "(this chapter). It tests only one direction, such as above 60.",
        ),
        code=("underneath:table.compare_average_to a list of columns",),
        reading=(
            "The table \"school\" has 180 pupils. The first line says 19 rows had an empty cell in one of the two "
            "columns. They were left out, so 161 rows remain. The second line gives the averages: 48.9 marks, "
            "against 60, and 7.94 hours of sleep, against 8. The third line gives the test. T-squared is 165. As F "
            "it is 81.9, with 2 and 159 degrees of freedom. The p-value is below 0.0001. So the two averages, "
            "together, are far from 60 and 8. The next lines say what T-squared is and name the method. The last "
            "line gives the interval of each average on its own. Marks run from 47.2 to 50.6, far below 60. Sleep "
            "runs from 7.79 to 8.08, which holds 8. So the marks drive the result. The pupils come from 12 schools, "
            "which this example leaves out (chapter 12). The joint test does not say "
            "which column is off; the intervals do. In a report, write: \"Together, the average marks and sleep "
            "differed from 60 and 8 (one-sample Hotelling's T-squared = 165, F = 81.9, df = 2 and 159, "
            "p < 0.0001).\""
        ),
        references=("hotelling1931",),
        terms=("false alarm", "Hotelling's T-squared test"),
        further=(
            "Imagine a doctor who runs 20 different checks on a healthy person. Each check has a small chance of a "
            "false alarm: one in 20. Run 20 of them, and at least one false alarm becomes likely. The same happens "
            "with tests.",
            "Each test you run on the same data adds one more chance of a false alarm. One way out is to ask one "
            "question instead of many. A joint test does that. It looks at all the columns together, and keeps the "
            "chance of a false alarm at 5 %, the usual cut.",
            "It also knows that the columns can move together. Two columns that tend to rise together are often both a "
            "little high at once. So that surprises less than it would for two unrelated columns. The price is that a "
            "joint test does not say which column is off. The intervals of each column, side by side, help with that.",
        ),
    ),
    # ---------------------------------------------------------------- one percent
    Entry(
        keys=("table.compare_percent_to", 'table.compare_percent_to interval_by="wilson"',
              'table.compare_percent_to p_value_by="formula"'),
        checklist=("A17", "A18", "D05"),
        title="One percent against a number: the exact binomial test and intervals of a percent",
        question="Is the percent of rows with one value really different from a percent I chose?",
        idea=(
            "180 pupils sat a test, and 78 passed: 43.3 %. The school hoped that half would pass. Is 43.3 % "
            "really below 50 %, or could it be chance? Each pupil passes or not. So the count of passes follows "
            "the binomial distribution of chapter 2. If the true percent were 50, each count from 0 to 180 would "
            "have a known chance. The exact binomial test adds up the chances of all counts as far from half as 78 "
            "is, or further. That sum is the p-value. It needs no rule of thumb, so it is right for any number of "
            "pupils. The interval of "
            "a percent comes in several versions. The exact one, by Clopper and Pearson, holds the true percent at "
            "least 95 times in 100. So it tends to be a little wide. Wilson's interval is a little narrower, and "
            "on average it comes closer to its 95 %. The Agresti-Coull interval is close to Wilson's. The z-test "
            "uses a formula instead of the exact chances. With large counts, it gives nearly the same p-value."
        ),
        use_when=(
            "A column has two kinds of value, such as passed and not passed.",
            "You have a target percent from outside the data.",
            "You want the interval of a percent: exact, Wilson's or Agresti-Coull's.",
            "Each row is a separate person or thing.",
        ),
        not_when=(
            "You compare the percent in two groups. Use table.compare_risks (chapter 6).",
            "The column has three kinds of value or more. Use table.compare_counts_to (this chapter).",
            "The same people answer twice, such as before and after a course. Use table.compare_before_and_after "
            "(McNemar's test, chapter 4).",
            "You want to show that the percent is close to a target. Use same_within= (chapter 14).",
            "You only want the percent with its interval, and no test. Use find_percent_of_rows_where(interval=) "
            "(chapter 1).",
        ),
        code=("help:table.compare_percent_to", 'underneath:table.compare_percent_to interval_by="wilson"',
              'underneath:table.compare_percent_to p_value_by="formula"'),
        reading=(
            "The first part is the exact test. Line 1 says 78 of 180 pupils passed: 43.3 %. The exact interval runs "
            "from 36.0 % to 50.9 %. It holds 50 %, but only just. Cohen's h, -0.134, is the size of the gap on a scale "
            "made for percents; 0.2 counts as small. Line 2 gives the p-value, 0.086. If half truly passed, a gap this "
            "big or bigger would turn up in about 9 studies of 100. So chance could explain the gap, though 0.086 is "
            "not far above 0.05. Line 3 names the test and the interval. The second part changes only the interval. "
            "Wilson's runs from 36.3 % to 50.6 %, a little narrower. The p-value stays 0.086, because the test is "
            "still the exact one. The third part uses the formula, the z-test: z = -1.79 and p = 0.074. With 180 "
            "pupils it comes close to the exact test. The pupils come from 12 schools; this example leaves that out "
            "(chapter 12). In a report, write: \"43.3 % of pupils passed (78 of 180; 95 % "
            "CI 36.0 % to 50.9 %, Clopper-Pearson); exact binomial test against 50 %, p = 0.086.\""
        ),
        references=("clopper1934", "wilson1927", "agresti1998", "brown2001"),
        terms=("exact binomial test", "Cohen's h"),
        further=(
            "Toss a fair coin 10 times. You expect 5 heads, but 4 or 6 come up often too. Even 2 or 8 come up "
            "sometimes. For each number of heads there is a chance, and these chances add up to 100 %. This list of "
            "chances is the binomial distribution.",
            "A test of a percent compares your count with this list. Suppose you saw 2 heads. How often would a fair "
            "coin give a result as far from 5 as that, or further? Add up the chances of 0, 1, 2, 8, 9 and 10 heads.",
            "That sum is the p-value. An interval of a percent works the other way round. It asks which true percents "
            "would make your count an ordinary result. Those percents form the interval. Different versions draw this "
            "line a little differently, so their ends differ a little.",
        ),
    ),
    # ---------------------------------------------------------------- the shape of one column
    Entry(
        keys=("table.compare_shape_to",),
        checklist=("C14", "C17"),
        title="Bell-shaped or not: the Shapiro-Wilk test and other tests of the bell shape",
        question="Could my values come from a bell shape, or are they too far from it?",
        idea=(
            "Many methods, such as the t-test, assume bell-shaped values. Chapter 2 checked the shape by eye, with a "
            "Q-Q plot. A test of the shape gives a number instead. It supposes the values come from a bell shape, and "
            "asks how far yours are from one. The Shapiro-Wilk test compares your sorted values with the values a bell "
            "shape would give in each place. Its W is close to 1 when they match. It is one of the best at spotting a "
            "shape that is not a bell. The Jarque-Bera test looks only at two numbers of chapter 1: the skewness and "
            "the kurtosis. A bell shape has 0 for both. Three more tests can be chosen. Lilliefors' test finds the "
            "biggest gap between the cumulative share of your values and that of a fitted bell. The Anderson-Darling "
            "test adds up all these gaps, and gives those at the two ends more weight. D'Agostino and Pearson's test "
            "joins the skewness and the kurtosis in another way. Read every answer with care. With few values, a test "
            "can miss a shape that is far off. With many values, it flags tiny gaps that do no harm."
        ),
        use_when=(
            "You want a check of the bell shape before a method that assumes it, as a guide.",
            "Each group has at least about 10 values (Shapiro-Wilk takes 3 to 5000).",
            "You want one test for each group, with for_each_group_in=.",
            "A journal asks for a test of the bell shape; give it next to a Q-Q plot.",
        ),
        not_when=(
            "You want to see where the shape departs. Use draw_qq_dots() (chapter 2).",
            "You test the leftovers of a model, not raw values. Use table.check_model_of (chapter 9).",
            "Your values should follow another family, such as the lognormal. Use compare_shape_to(column, "
            "\"lognormal\") (this chapter).",
            "You want the test to choose between the t-test and a rank test. Choosing after a look changes the "
            "meaning of the p-value; decide on based_on= beforehand (chapter 4).",
        ),
        code=("help:table.compare_shape_to",),
        reading=(
            "The code keeps the Maths rows, one for each child. The first part tests each class with "
            "Shapiro-Wilk. Class A has W = 0.868 and p = 0.217. Class B has W = 0.968 and p = 0.882. Class C has "
            "W = 0.965 and p = 0.855. So there is no clear sign that any class is not bell-shaped. But each class "
            "has only 6 children, fewer than the 10 suggested above. With so few values, a test finds only large "
            "departures. So \"no clear sign\" says little here. The "
            "next line says so: a large p-value does not prove the bell shape. The second part tests all 18 marks "
            "with Anderson-Darling. A2 is 0.249, with p = 0.707. Again nothing argues against a bell shape. "
            "Jarque-Bera would not suit these marks: it takes its p-value from a formula meant for large samples, so "
            "with 18 values it is rough. The last line says the test was chosen with test_method=. "
            "In a report, write: \"The marks of each class did "
            "not depart clearly from a bell shape (Shapiro-Wilk test, p = 0.22 to 0.88, 6 values per class).\" "
            "Show a Q-Q plot next to it."
        ),
        references=("shapiro1965", "yap2011", "jarque1987", "anderson1954"),
        terms=("Shapiro-Wilk test", "Jarque-Bera test", "central limit theorem"),
        further=(
            "Many methods assume that the values, or the leftovers of a model, are bell-shaped. The bell shape is the "
            "normal distribution of chapter 2. Real data are never exactly bell-shaped. The real question is whether "
            "they are close enough for the method to work.",
            "A test of the shape cannot answer that directly. It only asks whether the data could have come from a "
            "perfect bell. With few values, almost anything could have. With thousands of values, almost nothing could "
            "have, even data that are fine to use.",
            "Averages of many values behave as if bell-shaped even when the values are not. That is the central limit "
            "theorem. The t-test works with averages. So with many values it works well, even if the values are not "
            "bell-shaped. So the test of the shape is a guide, not a gate. A picture, such as a Q-Q plot, and your "
            "knowledge of how the data arose matter as much.",
        ),
    ),
    Entry(
        keys=('table.compare_shape_to test_method="anderson-darling"', 'table.compare_shape_to test_method="skewness"',
              'table.compare_shape_to test_method="kurtosis"'),
        checklist=(),
        title="Which part of the shape is off: the Anderson-Darling, skewness and kurtosis tests",
        question="Do my values depart from a bell shape in their tails, or by leaning to one side?",
        idea=(
            "A shape can differ from a bell in several ways. One side can stretch further than the other: the values "
            "are lopsided. Or the tails can hold more extreme values than a bell gives. Some tests look at one of "
            "these only. D'Agostino's skewness test asks whether the values lean to one side. It turns the skewness of "
            "chapter 1 into a z: the skewness in units of its wobble for a bell shape. The Anscombe-Glynn test does "
            "the same for the kurtosis: are the tails heavier or lighter than a bell's? A z far from 0, either way, "
            "gives a small p-value. The Anderson-Darling test looks at the whole shape again, like Shapiro-Wilk. It "
            "compares the cumulative share of your values with that of a bell shape. Its number is A². It gives extra "
            "weight to the tails, where other tests look less closely. It takes the average and the standard deviation "
            "from your values, and its p-value from published formulas."
        ),
        use_when=(
            "You want to know whether the values lean to one side, apart from anything else.",
            "You want to know whether the tails are heavier or lighter than a bell's.",
            "You want a test of the whole shape that watches the tails closely.",
            "The skewness test needs at least 8 values; the kurtosis test 5, and about 20 for a good p-value.",
        ),
        not_when=(
            "You want one general test of the bell shape. Use table.compare_shape_to with its default, "
            "Shapiro-Wilk (this chapter).",
            "You only want the skewness or the kurtosis as numbers. Use find_summary_of(show=[\"skewness\", "
            "\"kurtosis\"]) (chapter 1).",
            "Your values should follow another family, such as the gamma. Use compare_shape_to(column, "
            "\"gamma\") (this chapter).",
            "The rows are not independent, such as three marks of each child. Keep one row for each child first, "
            "with keep_rows_where() (as in this chapter).",
        ),
        code=('underneath:table.compare_shape_to test_method="anderson-darling"',
              'underneath:table.compare_shape_to test_method="skewness"',
              'underneath:table.compare_shape_to test_method="kurtosis"'),
        reading=(
            "The first line tests the 180 marks of the table \"school\" with Anderson-Darling. A² is 0.483, and the "
            "p-value 0.227. So the shape, tails included, does not argue against a bell shape. The next part tests the "
            "skewness of all 54 marks of the table \"marks\". z is -0.793, and p = 0.428. The minus sign means the "
            "long side is on the left: a few marks trail off towards low values, as the Q-Q plot of chapter 2 showed. "
            "But a lean this small is common by chance. The note warns that each child has 3 rows. So the 54 marks "
            "are not 54 separate children, and the p-value may be off. Its \"lesson 14\" is a lesson inside "
            "simplydata; sdata.show_lesson(14) prints it. The number after the note is that p-value again, "
            "read from the result table. The kurtosis test gives z = -0.483 and p = 0.629. The test finds no clear "
            "sign of heavier or lighter tails. Before a report, keep one row for each child and test again. Then "
            "write, with your own numbers: \"The marks showed no clear skewness (D'Agostino's test, z = ..., p = "
            "...).\""
        ),
        references=("stephens1974", "dagostino1970", "anscombe1983", "anderson1954"),
        terms=("skewness test", "kurtosis test", "Anderson-Darling test"),
        further=(
            "Look at a histogram of bell-shaped values. It is the same on both sides, and it thins out smoothly "
            "towards the ends. A real shape can break this in two simple ways. It can lean: one side runs out further, "
            "like waiting times with a few very long waits. Skewness measures this lean. Or it can have heavy tails: "
            "more values far out on both sides than a bell would hold. Kurtosis measures this.",
            "Both are 0 for a perfect bell. In a sample they are never exactly 0, and they wobble like an average "
            "does.",
            "A test of skewness asks whether the lean is bigger than this wobble. A test of kurtosis asks the same of "
            "the tails. Tests of the whole shape, such as Anderson-Darling, sum up all kinds of gaps in one number.",
        ),
    ),
    Entry(
        keys=('table.compare_shape_to shape="lognormal"', "table.compare_shape_to shape=a distribution"),
        checklist=("C15", "C16"),
        title="Does a chosen shape fit: Anderson-Darling with simulation, Kolmogorov-Smirnov and Cramér-von Mises",
        question="Do my values follow a family I chose, such as the lognormal, or one fixed distribution?",
        idea=(
            "Chapter 2 found that the lognormal fits the daily sales best of four families. But the best of four "
            "can still fit badly. A test against the lognormal asks whether it fits at all. simplydata first fits "
            "the family to your values, by maximum likelihood. Then it measures the gap with the Anderson-Darling "
            "number, A². The usual tables of p-values for it assume the parameters were known beforehand. Here they "
            "were fitted to the same values, which makes the gap look smaller. So simplydata finds the p-value by "
            "simulation. It draws 9999 samples of the same size from the fitted lognormal. It fits each sample "
            "again, and measures its gap. The p-value is about the share of samples with a gap at least as big as "
            "yours. Sometimes the distribution is known beforehand, with all its numbers given. Then nothing is "
            "fitted. The Kolmogorov-Smirnov test finds the biggest gap between the cumulative share of your values "
            "and that of the distribution. The Cramér-von Mises test adds up the squared gaps along the whole "
            "range."
        ),
        use_when=(
            "Theory or chapter 2 points to a family, such as the lognormal or the gamma, and you want to check it.",
            "The parameters come from the same values: give the family's name, and the p-value allows for that.",
            "A distribution is known beforehand, with all its numbers: give it with sdata.distribution(...).",
            "You want the p-value to repeat: the seed is printed, and with_seed= sets it.",
        ),
        not_when=(
            "The family is the bell shape. Use compare_shape_to(column, \"normal\"), the Shapiro-Wilk test (this "
            "chapter).",
            "You want to choose among several families. Use table.compare_distributions_for (chapter 2).",
            "You compare the values of two groups with each other. Use table.compare_shapes_of (chapter 4).",
            "The values are counts, such as days absent. Use compare_counts_to(expected=) with a fitted "
            "distribution (this chapter).",
            "You took the numbers of sdata.distribution from these same values. The p-value is then too large; "
            "give the family's name instead (this chapter).",
        ),
        code=('underneath:table.compare_shape_to shape="lognormal"',
              "underneath:table.compare_shape_to shape=a distribution"),
        reading=(
            "The first line says 10 empty cells of \"sales\" were skipped. The next line tests the lognormal. A² is "
            "0.283, from 170 values; the printout calls it A. The fitted log average is 6.08, and the log standard "
            "deviation 0.273, as in chapter 2. The p-value is 0.652. If the sales were lognormal, a gap this big or "
            "bigger would turn up in about 65 studies of 100. Nothing argues against the lognormal. The method line "
            "says the p-value came from 9999 simulated samples, each fitted again, with seed 1. The second part "
            "compares the 18 Maths marks with one fixed bell shape: average 60, standard deviation 15. The "
            "Kolmogorov-Smirnov D is 0.180. So at one point, the cumulative share of the marks and that of the bell "
            "differ by 0.18, or 18 in 100. The p-value is 0.607, so nothing argues against this bell shape either. In "
            "a report, write: \"The daily sales did not depart clearly from a lognormal distribution (Anderson-Darling "
            "A² = 0.283, p = 0.652 from 9999 simulated samples, each refitted).\""
        ),
        references=("anderson1954", "stute1993", "massey1951", "stephens1974"),
        terms=("Kolmogorov-Smirnov test", "Cramér-von Mises test"),
        further=(
            "Line up your values from small to large. At each value, ask what share of your values lies at or below "
            "it. These shares climb from 0 to 1 in steps: this is the cumulative share of chapter 1. A distribution "
            "has its own smooth climbing curve.",
            "If your values follow it, the steps stay close to the curve. The tests in this entry measure how far "
            "apart the steps and the curve are. One takes the biggest gap. Another adds up all the gaps. A third adds "
            "them up but counts the ends more.",
            "Then each asks how big a gap would be common by chance alone. When the curve was fitted to your own "
            "values, it hugs the steps more closely than it would hug new data. A fair test must allow for that, which "
            "is why simplydata simulates.",
        ),
    ),
    # ---------------------------------------------------------------- the order of one column
    Entry(
        keys=("table.check_random_order",),
        checklist=("C18",),
        title="Random order or not: the runs test",
        question="Do high and low values follow each other at random, or do they cluster?",
        idea=(
            "Think of the forest cover of one country, measured year after year. If the years go up and down at "
            "random, high and low years mix. If there is a trend, the low years come first and the high years later. "
            "The runs test checks the order. It first finds the median. Each value is then above or below it. A run is "
            "a stretch of values on the same side, one after the other. The order above, above, below, above has three "
            "runs. Too few runs mean that values on one side stick together, as in a trend or a slow cycle. Too many "
            "runs mean that the values swing back and forth too regularly. The test compares the number of runs with "
            "the number a random order gives, on average. Values equal to the median are left out, as R "
            "randtests::runs.test does. The order is the order of the rows, unless sorted_by= names a column, such as "
            "the year."
        ),
        use_when=(
            "The rows come in an order that matters, such as time or the place along a line.",
            "You want a simple check that values above and below the middle mix at random.",
            "You check a series before a method that assumes independent rows.",
        ),
        not_when=(
            "You want the size and direction of a trend. Use table.find_trend_of (chapter 18).",
            "You want to know how strongly each value goes with the one before. Use table.find_autocorrelation_of "
            "(chapter 18).",
            "You want to test whether a series stays steady over time. Use table.check_steady_over_time "
            "(chapter 18).",
            "The order of the rows means nothing, as in a list sorted by name. Then the test answers no real "
            "question; use sorted_by= only with a real order (this chapter).",
        ),
        code=("help:table.check_random_order", "underneath:table.check_random_order"),
        reading=(
            "The first part takes the 18 Maths marks in the order of the rows. That order means nothing here, so this "
            "part only shows the output. The median is 64.5. The marks make 9 runs above and below it. The line says "
            "this is fewer runs than a random order usually gives, but no clear sign of a pattern. The p-value is "
            "0.627, so 9 runs are common by chance. A large p-value does not prove the order is random, either. The "
            "second part has a real order: the forest cover of the "
            "country \"Applia\", year after year, in the table \"growth\". It keeps 13 rows. One value equals the "
            "median, 52.7, and is left out, so 12 values remain. They make only 2 runs: one stretch on one side of the "
            "median, then one on the other. The p-value is 0.002. A random order would rarely give so few runs. The "
            "low years come together, and so do the high years, as in a trend. The test turns the 2 runs into z = "
            "-3.03. The test line names the R function, and warns that statsmodels counts in another way. In a report, "
            "write: \"The yearly forest cover was not in random order (runs test about the median, 2 runs in 12 "
            "values, z = -3.03, p = 0.002).\""
        ),
        references=("wald1940", "swed1943"),
        terms=("run", "runs test"),
        further=(
            "Toss a coin 20 times and write H or T. A random list has some streaks, such as HHH, but not too many. If "
            "someone writes HHHHHHHHHHTTTTTTTTTT, you would not believe it came from a coin. The streaks are too long "
            "and too few.",
            "If they write HTHTHTHTHT..., you would not believe that either. The coin seems to know what came last. A "
            "run is one streak.",
            "Counting the runs is a simple way to tell whether the order looks like chance. For numbers, the coin's "
            "two sides become “above the median” and “below the median”. The test does not care how far above or below "
            "a value lies, only on which side. That makes it simple and hard to throw off by extreme values. But it "
            "can miss patterns that change the size of values without changing the side.",
        ),
    ),
    # ---------------------------------------------------------------- the counts of one column
    Entry(
        keys=("table.compare_counts_to", 'table.compare_counts_to test_method="g"',
              "table.compare_counts_to expected=a fitted distribution"),
        checklist=("F04", "D04"),
        title="Counts against expected shares: the chi-square and G goodness-of-fit tests",
        question="Do the counts of each value match the shares I expected?",
        idea=(
            "A school expects 60 % of its pupils to eat breakfast, and 40 % not to. Of 180 pupils, it expects 108 and "
            "72. It counts 115 and 65. Is the gap more than chance? The chi-square goodness-of-fit test answers this. "
            "For each kind of value it takes the gap between the count seen and the count expected. It squares the "
            "gap, divides it by the count expected, and adds these up. The sum is the chi-square. It is compared with "
            "the chi-square distribution. Its degrees of freedom are the number of kinds minus 1, because the counts "
            "must add up to the total. The G-test asks the same question with another measure of the gap, made from "
            "logs. With large counts the two agree. Cohen's w gives the size of the gap, whatever the number of "
            "pupils. The expected shares can also come from a fitted distribution, such as the Poisson for counts of "
            "days. Then about one more degree of freedom is lost for each fitted parameter."
        ),
        use_when=(
            "A column has two or more kinds of value, and you expect a share for each.",
            "Each row is one person or thing, counted once.",
            "Every expected count is about 5 or more.",
            "You want to check whether counts, such as days absent, follow a fitted distribution.",
        ),
        not_when=(
            "The column has only two kinds of value and the counts are small. Use table.compare_percent_to, which "
            "is exact (this chapter).",
            "You compare the counts of two or more groups with each other. Use table.compare_counts_of "
            "(chapter 6).",
            "The values are measured numbers, not kinds or counts. Use table.compare_shape_to (this chapter).",
            "The same people are counted twice, such as before and after. Use table.compare_before_and_after "
            "(chapter 4).",
        ),
        code=("help:table.compare_counts_to", 'underneath:table.compare_counts_to test_method="g"',
              "underneath:table.compare_counts_to expected=a fitted distribution"),
        reading=(
            "The first part gives the counts: 115 pupils eat breakfast, against 108 expected, and 65 do not, against "
            "72. Cohen's w is 0.0794. That is below 0.1, the usual mark of a small gap. Its interval runs from 0 to "
            "0.225. The p-value is 0.287, so chance explains the gap well. The test line gives chi-square = 1.13, with "
            "1 degree of freedom. The G-test gives G = 1.15 and p = 0.284, nearly the same. The number below is that "
            "p-value, read from the result table. The pupils come from 12 schools; this example leaves that out "
            "(chapter 12). The last part fits a Poisson distribution to the days absent. The "
            "Poisson is a family for counts of events. Its fitted average is 3.09 days. Then come the counts of each "
            "number of days, next to the counts the Poisson expects. For 3 days, 29 were seen and 40.3 expected. The "
            "p-value is 0.008, so the Poisson does not fit these counts well. The test has 9 degrees of freedom: 11 "
            "groups of days, minus 1, minus 1 for the fitted average. The note warns that 4 expected counts are below "
            "5, so this p-value is rough. In a report, write: \"The breakfast counts did not differ clearly from the "
            "expected shares (chi-square goodness-of-fit test, chi-square = 1.13, df = 1, p = 0.287).\""
        ),
        references=("pearson1900", "cochran1954", "cressie1984", "delignette2015"),
        terms=("chi-square goodness-of-fit test", "chi-square", "expected count", "G-test", "Cohen's w",
               "Poisson distribution"),
        further=(
            "Roll a die 60 times. You expect each face about 10 times, but not exactly 10. Some faces come up 7 times, "
            "others 13. The question is whether the gaps from 10 are the usual size for a fair die, or too big.",
            "The chi-square test sums up all the gaps in one number. It squares each gap, so gaps up and down both "
            "count. It divides each by the count expected, so a gap of 3 counts more when 10 were expected than when "
            "100 were.",
            "A fair die gives a chi-square near the number of faces minus 1, on average. Much bigger values are rare "
            "for a fair die. The test works well only when each expected count is not too small, about 5 or more. With "
            "smaller counts, merge neighbouring groups.",
        ),
    ),
]
