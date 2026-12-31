"""Chapter 7 of "Statistics with simplydata": correlation, lines and curves.

One Entry per method (docs/stats_book/plan.py says what an entry holds). The code of each entry is taken by key from
an example that a test already runs; the text is written for this book (CC BY 4.0, docs/stats_book/LICENSE).
"""

from __future__ import annotations

from stats_book.plan import Entry

ENTRIES = [
    # ---------------------------------------------------------------- correlations
    Entry(
        keys=("table.find_correlation_between", 'table.find_correlation_between show="result table"'),
        checklist=("E01", "E04", "E06"),
        title="How closely two columns go up together: Pearson's correlation",
        question="Do two columns of numbers go up or down together, and how closely?",
        idea=(
            "Take the 18 children of the practice table \"marks\", in Maths. Each child has hours of study and a "
            "mark. Children who study more tend to get higher marks. But how closely? Draw each child as a dot, "
            "with hours across and marks up. If the dots lie close to a rising straight line, the link is strong. "
            "Pearson's r puts this in one number, the correlation. It runs from -1 to 1. At 1 the dots lie exactly "
            "on a rising line. At -1 they lie exactly on a falling line. At 0 there is no straight-line link. The "
            "sign gives the direction, and the size gives the closeness. The answer has an interval too. Another "
            "18 children would give another r. Fisher worked out how r varies from sample to sample. The 95 % "
            "interval comes from his work. The p-value asks how often a link this strong or stronger would turn up with no "
            "link at all. A correlation only measures a straight-line link. It does not say how steep the line is. "
            "It does not say that one column causes the other. When one column holds only 0 and 1, such as yes "
            "and no, the same r is called the point-biserial correlation. With two such columns it is called phi. "
            "simplydata gives them as Pearson's r, without their own names."
        ),
        use_when=(
            "Both columns hold numbers, measured on the same rows.",
            "The dots on a chart lie roughly along a straight line, not a curve.",
            "Each row is a different person or thing, and no row is counted twice.",
            "There are no far-out dots that could pull the line on their own.",
            "For the interval and the p-value, both columns are roughly bell-shaped.",
        ),
        not_when=(
            "The dots follow a curve that keeps going one way, or there are far-out values. Use "
            "test_method=\"spearman\" (this chapter).",
            "The columns are ordered groups with many ties, such as pain scores. Use test_method=\"somers\" or "
            "\"gamma\" (this chapter).",
            "You want how much one column changes for each step of the other. Use table.fit_line (this chapter).",
            "Two people or devices measure the same thing, and you want to know if they agree. Use "
            "table.find_limits_of_agreement (chapter 13).",
            "Each child is in the table several times, such as once for each subject. Keep one row per child "
            "first with keep_rows_where() (chapter 1).",
        ),
        code=("underneath:table.find_correlation_between",),
        reading=(
            "Line 1 keeps the 18 rows of Maths. Each child is in the table three times, once for each subject. A "
            "test needs rows that are independent, so the code keeps one subject. Line 2 gives r = 0.88. The "
            "strength in words is very strong, going up. These words follow the scale of Evans, from 1996. Other "
            "fields use other scales. So always give the number too. The 95 % interval runs from 0.702 to 0.955. "
            "Even the low end, 0.70, counts as strong. Line 3 gives p < 0.0001. If there were truly no "
            "link, a link this strong or stronger would turn up in fewer than 1 in 10,000 studies like this one. The "
            "answer does not say that study causes high marks. Keen children may both study more and do better. "
            "show=\"result table\" gives the same numbers as a one-row table, for a report or the next step. In a "
            "report, write it like this. \"Study hours and Maths marks were very strongly correlated (Pearson's r "
            "= 0.88, 95 % CI 0.70 to 0.95, n = 18, p < 0.0001).\""
        ),
        references=("pearson1896", "fisher1915", "evans1996", "schober2018"),
        terms=("correlation", "Pearson's r"),
        further=(
            "Picture a chart with one dot for each child. Hours of study run across. Marks run up. If the dots "
            "climb from the lower left to the upper right, the two go up together.",
            "A correlation is one number for how neat that climb is. If every dot sits on one straight line, the "
            "number is 1. If the dots form a round cloud, it is near 0. If they fall from the upper left to the "
            "lower right, it is below 0.",
            "Be careful with it. A strong correlation does not mean that one thing causes the other. Both may "
            "follow a third thing. A correlation near 0 does not mean no link either. The dots may follow a curve, "
            "such as a hill. A straight-line measure misses that.",
            "So always draw the dots first. One look at the chart tells you if a straight line makes sense.",
        ),
    ),
    Entry(
        keys=('table.find_correlation_between test_method="spearman"',
              'table.find_correlation_between test_method="kendall"'),
        checklist=("E02", "E03"),
        title="Ranks instead of values: Spearman's and Kendall's correlations",
        question="How closely do two columns go up together, when the link is not straight or has outliers?",
        idea=(
            "Pearson's r looks at the values themselves. One far-out child can pull it a lot. Rank correlations "
            "look only at order. Put the 18 children in order of hours: 1 for the fewest, 18 for the most. Do the "
            "same for marks. Spearman's rho is Pearson's r worked out on these ranks. If the child with more hours "
            "always has the higher mark, rho is 1. That holds even when the link is a curve, as long as it keeps "
            "going up. Kendall's tau works with pairs of children. For each pair, it asks a simple question. Does "
            "the one with more hours also have the higher mark? Tau is the share of pairs where the answer is yes, "
            "minus the share where it is no. simplydata gives tau-b, the form that allows for tied values. Tau is "
            "usually closer to 0 than rho for the same data. The two measure different things, so do not compare "
            "them with each other. Choose one before you look at the data."
        ),
        use_when=(
            "The link keeps going one way, but may be a curve.",
            "There are far-out values that would pull Pearson's r.",
            "The values are scores or ranks, such as answers on a scale from 1 to 10.",
            "Many textbooks prefer Kendall's tau when there are many tied values or few rows.",
        ),
        not_when=(
            "The link goes up and then down, such as a hill. Spearman's rho and Kendall's tau miss that. Use "
            "test_method=\"chatterjee xi\" (this chapter).",
            "Both columns are ordered groups with few levels and many ties. Use test_method=\"somers\" or "
            "\"gamma\" (this chapter).",
            "The dots lie along a straight line and there are no far-out values. Pearson's r then finds a link a "
            "little more easily. Use find_correlation_between() with its default (this chapter).",
        ),
        code=('underneath:table.find_correlation_between test_method="spearman"',
              'underneath:table.find_correlation_between test_method="kendall"'),
        reading=(
            "The first part is Spearman's rho for the same 18 children. Rho is 0.82, very strong and going up. The "
            "95 % interval runs from 0.566 to 0.929. It comes from Fisher's z, as for Pearson's r. Fisher's z "
            "stretches r onto a scale where its interval is easy to find, then turns the ends back. The entry on "
            "comparing two correlations says more. The numbers come from R's DescTools. The p-value is "
            "below 0.0001. If there were truly no link, a link this strong or stronger would turn up in fewer than 1 "
            "in 10,000 studies like this one. The second part is Kendall's tau. Tau is 0.67, with an interval from "
            "0.429 to 0.918. Its p-value is 0.0001. The words call tau strong, not very strong. That is only because "
            "tau runs closer to 0 than rho for the same link. It is not a weaker link. All three measures agree "
            "here: Pearson's r was 0.88. The dots lie close to a straight line, with no far-out child. So Pearson's "
            "r is the natural choice for these data. In a report, give the one you chose beforehand. If you had "
            "chosen Spearman's rho, write it like this: "
            "\"Study hours and Maths marks were correlated (Spearman's rho = 0.82, n = 18, p < 0.0001).\""
        ),
        references=("spearman1904", "kendall1938", "best1975"),
        terms=("Spearman's rho", "Kendall's tau"),
        further=(
            "Ranks turn values into places in a queue. The shortest child is first, the next is second, and so "
            "on. A giant at the end is just last. He cannot pull the answer far.",
            "Now line the children up twice. Once by hours of study, once by marks. If the two queues are in the "
            "same order, the ranks agree fully. If one queue is the other turned round, they disagree fully.",
            "Spearman's way compares the two places of each child. Kendall's way takes every pair of children. It "
            "asks if the pair is in the same order in both queues.",
            "Both only care about order. So a link that rises fast and then slowly still counts as a perfect "
            "link. Every dot just has to be higher than the one before.",
        ),
    ),
    Entry(
        keys=('table.find_correlation_between test_method="somers"',
              'table.find_correlation_between test_method="gamma"'),
        checklist=("E09",),
        title="Ordered groups: Somers' d and Goodman and Kruskal's gamma",
        question="Do two columns of ordered groups, such as pain scores, go up together?",
        idea=(
            "A clinic scored the pain of 200 patients from 0 to 10, at week 0 and again at week 8. The scores are "
            "ordered groups. Many patients share the same score, so there are many ties. Two measures were made "
            "for such data. Both look at pairs of patients, as Kendall's tau does. Take two patients with "
            "different pain at week 0. Is the one with more pain at week 0 also in more pain at week 8? Count the "
            "pairs where the answer is yes and the pairs where it is no. Goodman and Kruskal's gamma is the yes "
            "pairs minus the no pairs, over all pairs that are not tied. Ties are simply left out. So with many "
            "ties gamma can be far from 0 even when the link is loose. Somers' d is one-way. It asks how well the "
            "first column predicts the order of the second. It only counts the pairs that differ in the first "
            "column. Swap the "
            "columns and d changes. Both come with a 95 % interval from R."
        ),
        use_when=(
            "Both columns are ordered groups, such as scores, grades or stages.",
            "There are many tied values, because each column has few levels.",
            "Use Somers' d when one column comes first and you ask how well it predicts the other.",
        ),
        not_when=(
            "The columns hold measured numbers with few ties. Use test_method=\"spearman\" or \"kendall\" (this "
            "chapter).",
            "The groups have no order, such as wards or brands. Use table.compare_counts_of (chapter 6).",
            "The same thing is scored twice and you ask if the two scores agree. Use "
            "table.find_agreement_between (chapter 13).",
        ),
        code=('underneath:table.find_correlation_between test_method="somers"',
              'underneath:table.find_correlation_between test_method="gamma"'),
        reading=(
            "The first part is Somers' d of the pain at week 8, given the pain at week 0. It is 0.566, for 200 "
            "patients. The 95 % interval runs from 0.495 to 0.637. The line says that the interval leaves out 0, so "
            "the data show a link. The next line says what d is. It takes the pairs of patients with different pain "
            "at week 0. It counts the share of pairs where week 8 goes the same way. Then it takes away the share "
            "where week 8 goes the other way. The second part is gamma, 0.660, with an interval from 0.585 to 0.735. "
            "Gamma is further from 0 than d. That is expected, because gamma leaves the tied pairs out. These "
            "answers give no p-value. The interval does the work of one. The numbers come from R's DescTools "
            "package. In a report, write it like this. \"Patients in more pain at week 0 tended to stay in more "
            "pain (Somers' d = 0.57, 95 % CI 0.50 to 0.64).\""
        ),
        references=("somers1962", "goodman1954"),
        terms=("Somers' d", "Goodman and Kruskal's gamma"),
        further=(
            "Picture two patients side by side. At the start, one hurts more than the other. Eight weeks later, "
            "does the same one still hurt more? If so, the pair goes the same way.",
            "Now do this for every pair of patients. Count the pairs that go the same way, and the pairs that go "
            "the other way. If the first count is much bigger, the two scores are linked.",
            "Pain scores have few steps, from 0 to 10. So many patients share a score. A pair with the same score "
            "cannot go either way. The two measures treat such pairs a little differently.",
            "That is why the two numbers differ. Neither is wrong. Say which one you used.",
        ),
    ),
    # ---------------------------------------------------------------- book gaps: F14 and F15 (R polycor)
    Entry(
        keys=('table.find_correlation_between test_method="hidden bell curves"',),
        checklist=("E10", "E14"),
        title="Ordered groups as hidden bell curves: polychoric, polyserial, tetrachoric and biserial correlations",
        question="How strongly are two ordered answers linked, if each comes from a hidden bell-shaped scale?",
        idea=(
            "Students rate the teaching from strongly disagree to strongly agree. Behind the five answers may lie "
            "a smooth opinion that nobody sees. Each answer is a stretch of that hidden scale. "
            "test_method=\"hidden bell curves\" assumes that the two hidden scales are bell-shaped together. Then "
            "it finds the correlation of the two hidden scales. For two columns of ordered groups, this is the "
            "polychoric correlation. For two yes-or-no columns it is called tetrachoric. For a number column with "
            "ordered groups it is polyserial, and with a yes-or-no column biserial. The biserial is not the "
            "point-biserial of entry 1, which is Pearson's r on 0 and 1. For these two, the number column must "
            "be bell-shaped together with the hidden scale. The kinds of the two columns "
            "choose the measure. Text groups need an order, given with turn_into_categories(in_order=). The answer "
            "comes with its wobble and a test of the bell-curve assumption. A large p-value there does not prove "
            "the assumption. Sometimes the groups split each other almost perfectly. Then the search runs off "
            "towards 1 or -1, and simplydata stops and suggests Spearman's rho. The numbers come from R's package "
            "polycor, which gives no p-value for r."
        ),
        use_when=(
            "Both columns are ordered groups, such as answers on a scale, or yes or no.",
            "One column holds numbers, and the other ordered groups or yes or no.",
            "You can believe that a smooth, bell-shaped quantity lies behind each set of groups.",
        ),
        not_when=(
            "You do not believe in a hidden bell-shaped scale. Use test_method=\"spearman\" or \"kendall\" "
            "(this chapter).",
            "You want a measure of pairs in the same order, with no hidden scale. Use test_method=\"somers\" or "
            "\"gamma\" (this chapter).",
            "The groups have no order, such as colours. Use Cramér's V from table.compare_counts_of (chapter 6).",
            "Both columns hold plain numbers. Use Pearson's r, the default of table.find_correlation_between (this "
            "chapter).",
        ),
        code=('underneath:table.find_correlation_between test_method="hidden bell curves"',),
        reading=(
            "The code first gives both columns their order, from strongly disagree to strongly agree. Then it "
            "asks for the correlation of the hidden bell curves. Both columns are ordered groups, so simplydata "
            "gives the polychoric correlation. A note says 3 rows had an empty cell, so 117 of the 120 made-up "
            "students are used. The correlation is r = 0.04, very weak. Its wobble is 0.104, more than twice r "
            "itself. So the data cannot even tell the direction of the link. The next line names the groups, from "
            "low to high. The check of the bell curves gives chi-square = 8.52 with 15 degrees of freedom, and "
            "p = 0.901. So nothing argues against the hidden bell curves. That does not prove they are there. The "
            "method line names R polycor::polychor, by maximum likelihood. In a report, write: \"The polychoric "
            "correlation of the ratings of teaching and of materials was 0.04 (SE 0.10, n = 117).\""
        ),
        references=("olsson1979", "olsson1982"),
        terms=("polychoric correlation", "tetrachoric correlation", "polyserial correlation", "biserial correlation"),
        further=(
            "Think of a question with five answers, from strongly disagree to strongly agree. Behind it may lie a "
            "smooth feeling, from very negative to very positive. The five answers cut that feeling into five "
            "stretches.",
            "Two such questions each have their hidden feeling. If the two feelings are linked, the answers are "
            "linked too. But the cuts blur the link, so a plain correlation of the answers comes out weaker.",
            "This method guesses where the cuts lie. Then it works out the link between the two hidden feelings. "
            "It only makes sense if those feelings exist and follow a bell shape.",
            "A yes or no question cuts its hidden feeling into just two stretches. The same idea still works.",
        ),
    ),
    Entry(
        keys=("table.find_correlation_between three or more columns",),
        checklist=("E05",),
        title="Every pair at once: the correlation table",
        question="How do several columns of numbers go together, pair by pair?",
        idea=(
            "Name three columns or more, and find_correlation_between() gives a square table. Each cell holds "
            "Pearson's r of one pair. The table is a mirror: the cell for hours and marks equals the cell for "
            "marks and hours. The cells on the diagonal are 1, the link of each column with itself. Each pair uses "
            "the rows where both columns have a number. So different cells can rest on different rows, when some "
            "cells are empty. The printout also lists the strongest pairs, each with its p-value. Here is the "
            "catch. A table of 10 columns has 45 pairs. With 45 tests, a few small p-values turn up by chance "
            "alone. The printed p-values are not adjusted for this. A note says how to adjust them. Such a table "
            "can also be odd for methods that use the whole table, when cells rest on different rows. For those, "
            "keep only rows with no empty cell. show=\"p-value\" gives "
            "the table of p-values instead. show=\"each pair\" gives one row per pair, ready for "
            "add_adjusted_p_value_column()."
        ),
        use_when=(
            "You want a first look at how many columns go together.",
            "All the columns hold numbers, measured on the same rows.",
            "You plan to adjust the p-values when you test many pairs.",
        ),
        not_when=(
            "You care about one pair only. Use find_correlation_between() with two columns (this chapter).",
            "You want the link of two columns after taking out a third. Use allowing_for= (this chapter).",
            "You want to know which mix of many columns explains most of their spread. Use "
            "table.find_principal_components_of (chapter 17).",
            "You want to test many pairs and keep false alarms rare. Use show=\"each pair\", then "
            "add_adjusted_p_value_column() (chapter 14).",
        ),
        code=("underneath:table.find_correlation_between three or more columns",),
        reading=(
            "Line 1 keeps the 18 children of Maths. Line 2 says that the table is of Pearson's r, for 3 pairs. Then "
            "come the pairs, strongest first. Hours and marks give r = 0.88, with p < 0.0001. Hours and height give "
            "r = -0.08, very weak, with p = 0.746. Marks and height give r = -0.02, with p = 0.927. If there were "
            "truly no link between marks and height, a link this strong or stronger would turn up in about 93 "
            "studies of 100. So there is no clear sign that height goes with marks. That is not proof that there is "
            "no link. Then comes the note. The three p-values are not adjusted for testing 3 pairs. The note gives "
            "the code that adjusts them: show=\"each pair\", then add_adjusted_p_value_column(). In a report, give "
            "the table. Say that the p-values were not adjusted, or adjust them."
        ),
        references=("pearson1896", "holm1979"),
        terms=("correlation table",),
        further=(
            "Suppose you measured height, weight, age and marks for each child. That makes six pairs of columns. "
            "You could find the correlation of each pair, one by one.",
            "A correlation table does it all at once. It has one row and one column for each measure. Where a row "
            "and a column meet, you find the correlation of that pair.",
            "The table is handy for a first look. But be careful with many pairs. If you test twenty pairs, one of "
            "them may look strong by luck alone.",
            "So treat a strong pair in a big table as a lead to check. It is not yet a finding.",
        ),
    ),
    Entry(
        keys=('table.find_correlation_between show="covariance"',
              "table.find_correlation_between giving_outliers_less_weight=",
              'table.find_correlation_between giving_outliers_less_weight="MM"'),
        checklist=("A25",),
        title="How two columns vary together, in their units: the covariance",
        question="How much do two columns vary together, in the units of the columns?",
        idea=(
            "Chapter 2 met the covariance. It is the link of two columns, kept in their own units. Take each "
            "child's hours minus the average hours. Do the same for marks. Multiply the two, child by child. Add up "
            "the products and divide by one less than the number of children, as for the standard deviation. That "
            "is the covariance. When both are above their averages, the product is positive. When both are below, "
            "it is positive too, because minus times minus is plus. So a rising link gives a positive covariance. "
            "Its size depends on the units. "
            "Marks out of 100 give a covariance ten times that of marks out of 10. So it is hard to read alone. The "
            "correlation is the same link without units. The covariance is still needed, because many methods are "
            "built on it. The diagonal of a covariance table holds each column's variance. A few far-out rows can "
            "pull a covariance a lot. giving_outliers_less_weight=True gives a robust covariance instead. It first "
            "finds the half of the rows that lie closest together. Then it keeps every row that is not far from "
            "them, and builds the covariance from those. Rows far from them are left out. That is the minimum "
            "covariance determinant. \"MM\" asks for another robust method, the MM-estimate. It also gives "
            "far-out rows less weight, in another way."
        ),
        use_when=(
            "A method or a paper needs the covariance table itself.",
            "You want the link in the units of the columns, not from -1 to 1.",
            "Use giving_outliers_less_weight= when a few far-out rows could pull the covariances.",
        ),
        not_when=(
            "You want to know how strong a link is. Use find_correlation_between() with its default (this "
            "chapter).",
            "You want to find the far-out rows themselves. Use table.find_distances_to_rows_of (chapter 17).",
            "The columns are on different scales and you want to compare links. Use find_correlation_between() with "
            "three columns (this chapter).",
        ),
        code=('underneath:table.find_correlation_between show="covariance"',
              "underneath:table.find_correlation_between giving_outliers_less_weight="),
        reading=(
            "The first part is the covariance table of the 18 children. Hours and marks give 33.31. Hours and height "
            "give -1.12, and marks and height -2.2. The line also says that the diagonal of the table holds each "
            "column's variance. The next line warns that these numbers depend on the units. The second part uses the "
            "practice table \"ability_tests\". It holds the scores of 301 made-up children in nine tests. The code "
            "asks for "
            "the robust covariance of the first three tests. Here the method keeps 290 of the 301 rows. Tests x1 and x2 give 0.53, x1 and x3 give 0.43, and x2 "
            "and x3 give 0.33. The robust averages are 4.9, 6.11 and 2.14. The method line says that R's covMcd() "
            "scales the result in another way. It uses a factor from the share of rows kept, and a small-sample "
            "correction. While the same rows are kept, all its covariances differ from these by one factor. So "
            "the pattern is the same. A covariance has no p-value here. In a report, give the table and name the method, such as \"the "
            "minimum covariance determinant (statsmodels)\"."
        ),
        references=("rousseeuw1984", "hubert2012"),
        terms=("robust covariance",),
        further=(
            "Think of two friends on a walk. When one speeds up, does the other speed up too? If so, their speeds "
            "vary together.",
            "The covariance measures this in the units you used. It multiplies the units of the two columns. That "
            "makes it hard to read. Change kilometres per hour to metres per second, and the number changes, though "
            "the walk is the same.",
            "The correlation fixes that. It is the covariance put on a scale from minus one to one. So most "
            "people read the correlation. Many methods still work with the covariance inside.",
            "A robust covariance gives a few strange rows little or no say. Picture one friend stopping to tie a shoe. A robust "
            "method does not let that one moment change the whole answer.",
        ),
    ),
    Entry(
        keys=('table.find_correlation_between allowing_for=, show="result table"',
              "table.find_correlation_between allowing_for=, taken_out_of="),
        checklist=("E07", "E13"),
        title="Taking out a third column: the partial and semi-partial correlations",
        question="Are two columns still linked after taking out what both share with a third?",
        idea=(
            "Ice cream sales and sunburn go up together. Hot weather drives both. To see what links them beyond "
            "the weather, take the weather out first. The partial correlation does this. It finds what is left of "
            "each column once the third column has explained what it can. Then it finds the correlation of what is "
            "left. If the link vanishes, the third column may explain it. If it stays, the link is not only through "
            "the third column. In the Maths example, height is the third column. Older children may be taller, "
            "study more and score higher. allowing_for=\"height\" asks whether hours and marks still go together "
            "once a straight-line effect of height is taken out. The numbers come from R's ppcor package. It gives a p-value, but no "
            "interval. The partial correlation only takes out a straight-line effect of the third "
            "column. It cannot take out columns you did not measure. Another way takes the third column out of "
            "one column only. taken_out_of=\"marks\" takes height out of marks, but not out of hours. This is the "
            "semi-partial correlation, also called the part correlation. It is the correlation of hours with "
            "what is left of marks once height is taken out."
        ),
        use_when=(
            "A third column could explain the link between two others.",
            "All three columns hold numbers, measured on the same rows.",
            "The third column acts on the other two in a roughly straight-line way.",
            "You want to take the third column out of one column only: use taken_out_of=.",
        ),
        not_when=(
            "You want to predict one column from several others. Use table.explain (chapter 8).",
            "You want to know whether the link differs between groups, such as classes. Use "
            "compare_correlations() (this chapter).",
            "You want to know what causes what. Use table.compare_balanced_groups_of (chapter 20), and think hard "
            "about what you did not measure.",
        ),
        code=('underneath:table.find_correlation_between allowing_for=, show="result table"',
              "underneath:table.find_correlation_between allowing_for=, taken_out_of="),
        reading=(
            "Line 1 keeps the 18 children of Maths. The next line gives the partial correlation of hours and marks, "
            "allowing for height. It is r = 0.88, very strong and going up. The line also gives the plain "
            "correlation on the same rows, again 0.88. The two are the same to two digits. So height explains next "
            "to none of the link between hours and marks. That fits the correlation table, where height went with "
            "neither. The p-value is below 0.0001. If there were truly no link beyond height, a link this "
            "strong or stronger would turn up in fewer than 1 in 10,000 studies like this one. The method line "
            "repeats that a correlation does not show cause. The last line says that show=\"result table\" gives the "
            "answer back as a one-row table. In a report, write it like this. \"Allowing for height, study hours and "
            "Maths marks stayed correlated (partial r = 0.88, n = 18, p < 0.0001).\" The second code takes height "
            "out of marks only. The semi-partial correlation is again r = 0.88, with p < 0.0001. Height adds "
            "nothing here, so all three correlations agree."
        ),
        references=("kim2015",),
        terms=("partial correlation", "semi-partial correlation"),
        further=(
            "On hot days, people buy more ice cream. On hot days, more people get sunburnt. So ice cream and "
            "sunburn go up together. But ice cream does not cause sunburn. The sun causes both.",
            "To see this in numbers, take the sun out of both. Ask how much ice cream sold beyond what the heat "
            "explains. Ask the same about sunburn. Then see if those two leftovers still go together.",
            "If the leftovers are not linked, the sun explained the whole link. If they still go together, "
            "something more is going on.",
            "This only works for things you measured. A cause you never measured stays hidden.",
            "Sometimes you take the third column out of one column only. Ask how much ice cream sold beyond what "
            "the heat explains. Then see how that leftover goes with sunburn itself.",
        ),
    ),
    Entry(
        keys=("table.compare_correlations",),
        checklist=("E08",),
        title="Is the link stronger in one group: comparing two correlations",
        question="Is the correlation of two columns different in two groups?",
        idea=(
            "In class A, hours and marks may go together more closely than in class B. Two correlations from two "
            "samples always differ a little. The question is whether the gap is bigger than chance would give. "
            "Fisher's z test answers it. An r cannot go past 1 or below -1. So near those ends, its wobble from "
            "sample to sample is small and lopsided. Fisher's z stretches the scale near -1 and 1. On that scale "
            "the wobble is about the same size everywhere, and bell-shaped. So the test first turns each r into "
            "Fisher's z. Then it compares the two, allowing for the size "
            "of each group. The answer gives the gap with Zou's 95 % interval. The numbers come from R's cocor "
            "package. A second form compares two correlations in the same rows that share a column. For example, "
            "do marks go more with hours or with height? That is Steiger's test, from the same package. Small "
            "groups give wide intervals. Two correlations need large groups before a gap between them is clear."
        ),
        use_when=(
            "You have the same two columns in two separate groups, such as two classes.",
            "Each group has at least a few dozen rows, for a clear answer.",
            "Use two pairs of columns that share one, in the same rows, for Steiger's test.",
        ),
        not_when=(
            "You want to know if the slope of a line differs between groups. Use table.explain with the group and "
            "its interaction (chapter 8).",
            "Both correlations come from the same rows and share a column. Use compare_correlations([\"hours\", "
            "\"marks\"], [\"height\", \"marks\"]) (this chapter).",
            "You have only one group. Use find_correlation_between() (this chapter).",
        ),
        code=("help:table.compare_correlations",),
        reading=(
            "Lines 1 and 2 keep the Maths rows of classes A and B: 12 children. The next line gives each "
            "correlation: r is 0.88 in class A and 0.83 in class B. The gap is 0.0505, with a 95 % interval from "
            "-0.612 to 0.835. The interval is very wide, because each class has only 6 children. The p-value is "
            "0.818. If the two classes truly had the same correlation, a gap this big or bigger would turn up in "
            "about 82 studies of 100. So there is no clear sign that the link differs between the classes. That is "
            "no proof that it is the same, and the program says so too. The interval holds 0, but it also holds "
            "large gaps either way. With 6 children a class, this test could easily miss a real gap. In a report, "
            "give the size of each class. Then write it like this. \"The link of hours and marks did not clearly "
            "differ between the classes (difference 0.05, 95 % CI -0.61 to 0.84; Fisher's z test, z = 0.23, p = "
            "0.82).\""
        ),
        references=("diedenhofen2015", "zou2007", "steiger1980"),
        terms=("Fisher's z test",),
        further=(
            "Suppose you find a strong link in one class and a weaker one in another. Is the difference real?",
            "Each correlation wobbles from sample to sample. With few children, it wobbles a lot. So two classes "
            "can show quite different numbers by luck alone.",
            "This test asks if the gap between the two numbers is bigger than that wobble. It also gives a range "
            "for the gap.",
            "Comparing two correlations needs many more rows than finding one. With small groups, the range is "
            "wide, and the test rarely finds a gap. That does not mean the groups are alike.",
        ),
    ),
    Entry(
        keys=('table.find_correlation_between test_method="chatterjee xi"',
              'table.find_correlation_between test_method="multiscale graph"',
              'table.find_correlation_between test_method="weighted kendall"',
              'table.find_correlation_between test_method="normal scores"'),
        checklist=("E11",),
        title="Links of any shape and other measures: Chatterjee's xi and the multiscale graph correlation",
        question="Is there any link between two columns, even one that goes up and then down?",
        idea=(
            "Pearson's and Spearman's correlations miss a link that rises and then falls. Picture plant growth "
            "against temperature: low in the cold, high in the middle, low in the heat. The correlation can be "
            "near 0, though the link is strong. Chatterjee's xi looks for any such link. Sort the rows by the "
            "first column. Then see how much the ranks of the second column jump from one row to the next. If the "
            "second column follows from the first, the jumps are small. Xi is near 0 when there is no link, and "
            "near 1 when the second column follows exactly from the first. In a small sample it can dip a little "
            "below 0. Xi is not the same both ways round: swap the columns and it changes. Its p-value is approximate: it comes from a formula for large samples. The "
            "multiscale graph correlation also finds links of any "
            "shape. It looks at how near the rows lie to each other in each column, at many scales. Its p-value "
            "comes from shuffling one column 1000 times. Two more measures are offered. The weighted Kendall's tau "
            "counts the top of the ranking most. Normal scores turn ranks into points of the bell curve, then "
            "find Pearson's r. These two look for a link that keeps going one way, like Spearman's rho. Neither "
            "gives a p-value."
        ),
        use_when=(
            "You suspect a link that goes up and then down, or down and then up, such as a hill or a U.",
            "You want to know whether any link exists before you choose its shape.",
            "There are enough rows: at least a few dozen for xi, whose p-value is a shortcut.",
        ),
        not_when=(
            "The link keeps going one way. Use test_method=\"spearman\" (this chapter): it finds such links more "
            "easily.",
            "You want the shape of the link, not just whether there is one. Use draw_smooth_line() (this "
            "chapter).",
            "You want a measure readers know well. Use find_correlation_between() with its default (this "
            "chapter).",
        ),
        code=('underneath:table.find_correlation_between test_method="chatterjee xi"',
              'underneath:table.find_correlation_between test_method="multiscale graph"',
              'underneath:table.find_correlation_between test_method="weighted kendall"',
              'underneath:table.find_correlation_between test_method="normal scores"'),
        reading=(
            "The first three parts use the 18 children of Maths. Chatterjee's xi of marks given hours is 0.420, "
            "with p = 0.003. If there were truly no link, a link this strong or stronger would turn up in about 3 "
            "studies of 1000. This p-value is one-sided: it asks only whether xi is bigger than chance would make "
            "it. With only 18 rows, it is only a rough guide. The note says that hours has ties: three pairs of "
            "children share the same hours. SciPy breaks such ties by the row order. So the same rows in another "
            "order give xi from 0.38 to 0.44. The multiscale "
            "graph correlation is 0.797, with p = 0.0010 from 1000 shuffles. With 1000 shuffles, 0.0010 is about "
            "the smallest p-value possible. The weighted Kendall's tau is 0.596. The last part "
            "uses the practice table \"school\". It skips 19 pupils with an empty cell. The normal-scores "
            "correlation of hours and sleep is 0.0684 for the other 161 pupils: very weak. Their 12 schools are left "
            "out. Xi is "
            "smaller than Pearson's r of 0.88. Do not compare the two: they are on different scales. Xi is built "
            "to find links of any shape. The price is that it finds a plain straight link less easily than r. In "
            "a report, write: \"Marks followed from hours of study (Chatterjee's xi = 0.42, "
            "n = 18, p = 0.003).\""
        ),
        references=("chatterjee2021", "vogelstein2019", "vigna2015", "boudt2012"),
        terms=("Chatterjee's xi", "multiscale graph correlation"),
        further=(
            "Some links are not a straight climb. Plants grow best when it is warm, not too cold and not too hot. "
            "On a chart, growth rises and then falls, like a hill.",
            "An ordinary correlation looks for a climb or a fall. A hill is both, so the two halves cancel out. "
            "The number can be close to zero, though the link is strong.",
            "Measures of any shape ask a simpler question. If you know the first value, can you guess the second? "
            "On a hill you can, so the measure is high.",
            "The price is that these measures are weaker at finding a plain climb. Use them when the shape is "
            "unknown, not by habit.",
        ),
    ),
    # ---------------------------------------------------------------- lines
    Entry(
        keys=("table.fit_line", "fit_line"),
        checklist=("J01",),
        title="A straight line through the dots: least squares",
        question="How much does one column change for each step up in another?",
        idea=(
            "A correlation says how closely the dots follow a line. A line says how steep it is. For the 18 "
            "children, the line says how many marks go with one more hour of study. Least squares chooses the line. "
            "Each dot lies a little above or below any line. That up-and-down distance is the dot's residual. Square "
            "each residual and add them up. The least-squares line makes this sum as small as it can be. The line "
            "has two numbers. The slope is how much marks rise for each extra hour. The intercept is where the line "
            "meets 0 hours. R squared is the share of the differences in marks that the line explains. The "
            "answer gives a 95 % interval and a p-value for the slope. They are fair when the residuals are about "
            "bell-shaped, with the same spread all along the line. A line says nothing about cause. It also says "
            "nothing beyond the hours in the data. Using a line far beyond the data is extrapolation, and it often "
            "goes wrong. Always draw the dots with the line."
        ),
        use_when=(
            "You want to predict one column from another, or know how steep the link is.",
            "The dots lie roughly along a straight line.",
            "The residuals have about the same spread all along the line.",
            "The column across is measured well, and the question is how the other column depends on it.",
        ),
        not_when=(
            "The dots follow a curve. Use table.fit_curve or table.fit_formula (this chapter).",
            "A few far-out dots pull the line. Use test_method=\"theil-sen\" (this chapter).",
            "Both columns carry measuring error, and neither predicts the other. Use "
            "test_method=\"standardised major axis\" (this chapter).",
            "You want to allow for other columns too. Use table.explain (chapter 8).",
            "The outcome is yes or no, or a count. Use table.explain with outcome= (chapter 10).",
        ),
        code=("underneath:table.fit_line", "help:fit_line"),
        reading=(
            "Line 1 keeps the 18 children of Maths. Line 2 is the main result. Marks go up by 6.16 for each extra "
            "hour of study. The 95 % interval runs from 4.40 to 7.91. R squared is 0.78, so hours explain about 78 "
            "% of the differences in marks. Line 3 gives p < 0.0001. If there were truly no slope, a slope this "
            "steep or steeper would turn up in fewer than 1 in 10,000 studies like this one. Line 4 gives the line: "
            "marks = 6.16 times hours plus 30.3. The intercept, 30.3, is the line at 0 hours. The fewest hours in "
            "the data are 0.5, so 0 hours lies just outside the data. Read the intercept as where the line points, "
            "not as a real child's mark. Then comes a note. The residuals do not look bell-shaped (Shapiro-Wilk p "
            "= 0.011). So the interval and the p-value may be off. The chart uses the same 18 children of Maths, "
            "one row per child. So it draws the line of line 4. The grey band is the 95 % confidence band. It "
            "shows where the true line could lie. In a report, write it like this. "
            "\"Maths marks rose by 6.2 for each extra hour of study (95 % CI 4.4 to 7.9, R squared = 0.78).\""
        ),
        references=("anscombe1973",),
        terms=("least-squares line", "slope", "intercept", "residual", "R squared", "extrapolation",
               "confidence band"),
        further=(
            "Stretch a thread across a chart of dots, so that it passes as close to them as it can. That thread "
            "is the line.",
            "Every dot misses the thread by a bit, above or below. Least squares is one rule for placing the "
            "thread. It makes the misses as small as it can, giving big misses extra weight.",
            "The line has a slope. It says how much the dots rise for each step to the right. The line also gives "
            "a share, from zero to one. It says how much of the up and down of the dots the line explains.",
            "A line is only a summary of the dots you have. Far beyond them, it is a guess. And a line from study "
            "hours to marks does not prove that the hours caused the marks.",
        ),
    ),
    Entry(
        keys=('table.fit_line test_method="standardised major axis"',
              'table.fit_line test_method="deming", y_error_over_x_error=',
              'table.fit_line test_method="passing-bablok"'),
        checklist=("J11",),
        title="When both columns carry error: the standardised major axis, Deming and Passing-Bablok lines",
        question="Which line describes two columns that are both measured with error?",
        idea=(
            "Least squares measures misses only up and down. It treats the column across as exact. That fits a "
            "question like \"predict marks from hours\". It still fits when hours carry error, as long as you only "
            "want to predict. But sometimes you want the true link between two measures that both carry error. "
            "Then the least-squares slope comes out too flat. Three lines treat both columns as measured with "
            "error. The standardised major axis treats both columns alike. It suits questions like \"how does leaf "
            "size change with leaf weight\", where neither column comes first. Biologists use it to see how one "
            "body part grows with another. Deming regression is for comparing two ways to measure the same thing, "
            "such as two lab methods. You give y_error_over_x_error=. It says how much bigger the measuring errors "
            "of the y column are than those of the x column. It is a ratio of variances: each is the standard "
            "deviation of the errors times itself. So 4 means the y errors are about twice as big. It should come from repeated measurements. Passing-Bablok regression is "
            "also for comparing methods. It takes the slope between every pair of dots, and uses the middle of "
            "these slopes. So far-out dots, or outliers, pull it little. It needs no bell shape, but it does "
            "assume a straight-line link. For two methods that agree, the slope is 1 and the intercept 0. All "
            "three come from R."
        ),
        use_when=(
            "Both columns are measured with error, and neither is the one you predict.",
            "Use Deming or Passing-Bablok regression to compare two ways of measuring one thing.",
            "Use the standardised major axis to describe how two measures change together, such as in body "
            "shapes.",
            "Passing-Bablok regression needs about 30 pairs or more.",
        ),
        not_when=(
            "You want to predict one column from the other. Use table.fit_line with its default (this chapter).",
            "You want to know how well two methods agree, in the units measured. Use "
            "table.find_limits_of_agreement (chapter 13).",
            "Far-out dots worry you, and only the second column carries error. Use test_method=\"theil-sen\" "
            "(this chapter).",
        ),
        code=('underneath:table.fit_line test_method="standardised major axis"',
              'underneath:table.fit_line test_method="deming", y_error_over_x_error=',
              'underneath:table.fit_line test_method="passing-bablok"'),
        reading=(
            "These examples use hours and marks only to show the code. Hours and marks are not two ways to measure "
            "one thing. For them, the least-squares line of the previous entry answers the question. For method "
            "comparison, think of two devices that measure the same blood value. The first part is the standardised "
            "major axis. Its slope is 6.99, with an interval from 5.45 to 8.97. That is steeper than the "
            "least-squares slope of 6.16. It always is: the standardised major axis slope is the least-squares slope "
            "divided by r. So the gap says nothing on its own about measuring error. The second part is Deming "
            "regression, with the error variance of marks 4 times that of hours. Its slope is 7.80, from 5.58 to "
            "10.0. The third part is Passing-Bablok regression, with a slope "
            "of 7.58, from 5.77 to 11.2. It warns that 18 pairs are fewer than 30. In a report on two methods, give "
            "the slope and the intercept with their intervals. Say whether the interval of the slope holds 1, and "
            "that of the intercept holds 0."
        ),
        references=("warton2006", "linnet1993", "passing1983"),
        terms=("standardised major axis", "Deming regression", "Passing-Bablok regression"),
        further=(
            "Suppose two thermometers measure the same water. Neither is perfect. Each reads a little high or low "
            "at random.",
            "An ordinary line treats one thermometer as perfect and blames all the misses on the other. That "
            "makes the line too flat. It is not fair here.",
            "These lines share the blame between the two. One way treats both alike. Another lets you say which "
            "one makes bigger errors. A third takes the middle one of the slopes between every pair of readings, so "
            "a few odd readings pull it little.",
            "If the two thermometers agree, the line rises one step for each step. It also passes through zero. "
            "The answer shows how far from that the two are.",
        ),
    ),
    Entry(
        keys=('table.fit_line test_method="theil-sen"',),
        checklist=("J12",),
        title="A line that outliers pull little: the Theil-Sen line",
        question="What is the slope when a few far-out dots could pull the line?",
        idea=(
            "One far-out dot can tilt a least-squares line. Its miss is large, and squaring makes it larger. The "
            "Theil-Sen line is hard to tilt. Take every pair of dots and work out the slope between them. With 18 "
            "children there are 153 pairs. Three pairs have the same hours, so they give no slope and are left out. "
            "The slope of the line is the median of the other 150 slopes. A few far-out dots, or outliers, change "
            "only a few pair slopes, so the median barely moves. "
            "The intercept comes from medians too. The answer gives a 95 % interval for the slope by Sen's method. "
            "It gives no p-value. When the dots are well-behaved, the Theil-Sen slope is close to the "
            "least-squares slope, with a slightly wider interval. test_method=\"siegel\" gives Siegel's line, which "
            "is even harder to tilt. It takes the median of slopes for each dot, then the median of those."
        ),
        use_when=(
            "A few dots lie far from the rest, and you do not want them to tilt the line.",
            "The residuals are not bell-shaped.",
            "You want a slope without assuming the shape of the residuals.",
        ),
        not_when=(
            "The dots are well-behaved, with no far-out values. Use table.fit_line with its default (this "
            "chapter): it gives p-values and R squared.",
            "The trend is over time, such as a yearly series. Use table.find_trend_of (chapter 18), which gives "
            "Sen's slope with a trend test.",
            "Both columns carry measuring error. Use test_method=\"passing-bablok\" (this chapter).",
        ),
        code=('underneath:table.fit_line test_method="theil-sen"',),
        reading=(
            "Line 1 keeps the 18 children of Maths. Line 2 gives the slope: marks go up by 5.81 for each extra "
            "hour. The 95 % interval runs from 4.35 to 7.62. The least-squares slope was 6.16, inside this "
            "interval. So the two lines agree, and no far-out child seems to tilt the least-squares line much. Line 3 gives the line: marks = 5.81 "
            "times hours plus 29.4. The next line says which question this line answers: the same as least "
            "squares, in a way that outliers pull little. The method line says how the slope and the intercept "
            "were found. R's mblm package takes the intercept another way, so its intercept can differ a little. "
            "There is no p-value. The interval leaves out 0, which says the same thing in its own way. In a report, "
            "write it like this. \"Maths marks rose by 5.8 for each extra hour of study (Theil-Sen slope, 95 % CI "
            "4.4 to 7.6).\""
        ),
        references=("sen1968", "siegel1982"),
        terms=("Theil-Sen line",),
        further=(
            "Ask a class to guess the weight of a cake. Most guesses are close. One joker shouts a silly number. "
            "If you take the average, the joker pulls it off. If you take the middle guess, he does not.",
            "This line uses the same trick. It looks at every pair of dots, and at the slope between them. Most "
            "pairs agree roughly. A few odd dots give odd slopes.",
            "Then it takes the middle slope. The odd slopes sit at the ends of the queue and are ignored.",
            "So a few strange dots cannot tilt this line much. The price is a slightly wider range of likely "
            "slopes.",
        ),
    ),
    Entry(
        keys=("table.fit_line with_bends=",),
        checklist=("J10",),
        title="A line with a bend: segmented regression",
        question="Does the line change its slope somewhere, and where?",
        idea=(
            "A culture of cells grows fast for a while, then slows. One straight line fits neither part well. A "
            "line with a bend has two straight parts that meet at one point. Textbooks call the bend a breakpoint. "
            "with_bends=1 asks R's segmented package to find where the bend is, and the slope on each side. The "
            "parts are joined: the line bends, it does not jump. The bend comes with a 95 % interval. There is a "
            "trap. The data chose where the bend is. An ordinary test at that spot gives p-values that are too "
            "small, because the spot was picked to fit. Davies' test allows for that. It asks if there is any bend at all. A bend in "
            "the data does not mean something changed at that moment. A smooth curve can look like a bend too. "
            "Up to 3 bends are allowed. More bends always fit better, so choose the number before you look. The "
            "answer also gives each slope with its interval. Read the two slopes on a chart, with the dots. If the "
            "bend lies near the first or the last dot, it rests on very few rows. Then treat it with care. Check it "
            "against the chart."
        ),
        use_when=(
            "The dots follow one straight line, then another, with a change of slope.",
            "You want to know where the change is, with an interval.",
            "The two parts are joined, with no jump at the bend.",
        ),
        not_when=(
            "You know beforehand where the change is, such as the date of a new law. Use changes_at= (chapter "
            "18).",
            "The change is smooth, such as growth that levels off. Use of_kind=\"logistic growth\" (this "
            "chapter).",
            "You only want to show the shape. Use draw_smooth_line() (this chapter).",
        ),
        code=("underneath:table.fit_line with_bends=",),
        reading=(
            "Line 1 keeps the 25 rows of flask A: the density of cells, each hour from 0 to 24. The next line gives "
            "the bend at hour 15.8, with a 95 % interval from 13.8 to 17.8. The slope before the bend is 0.0821 an "
            "hour, and after it 0.00640. The interval of the second slope holds 0. So after the bend the density "
            "hardly changes. R squared is 0.97. Davies' test gives p < 0.0001. If the line truly had no bend, a "
            "change this big or bigger would turn up in fewer than 1 in 10,000 such studies. These cells grow "
            "along an S-shaped curve. So two straight parts are only a rough summary. The logistic curve, later in "
            "this chapter, describes them better. In a report, write it like this. \"The growth of the culture "
            "changed slope at hour 15.8 (95 % CI 13.8 to 17.8; Davies' test p < 0.0001).\""
        ),
        references=("muggeo2003", "davies1987"),
        terms=("bend", "Davies' test"),
        further=(
            "Think of a car driving on a motorway, then turning onto a slow road. Plot the distance against time. "
            "The line is steep at first, then flatter. The point where it changes is the bend.",
            "A line with a bend fits two straight parts that meet. The data choose where they meet.",
            "Because the data choose the spot, a bend can look real when it is only luck. Any cloud of dots has "
            "some spot where a bend fits a little better. A fair test must allow for that.",
            "A bend is a summary, not proof that something happened at that moment.",
        ),
    ),
    # ---------------------------------------------------------------- curves
    Entry(
        keys=("table.fit_curve", "fit_curve"),
        checklist=("J04",),
        title="A curve with one bend: the polynomial curve",
        question="Which curve with a bend follows the dots, and how well?",
        idea=(
            "Marks may rise fast with the first hours of study, then level off. A straight line cannot do that. A "
            "curve of degree 2 can. The degree is the highest power used: degree 2 uses hours, and hours times "
            "hours. So it adds a second column, hours times hours, and fits both by least squares. The curve bends "
            "once. If the number in front of hours times hours is below 0, it bends down. That means each extra "
            "hour adds a little less. A curve of degree 3 can turn up to twice, and so on. Higher degrees fit the dots "
            "better, but they wiggle, most of all at the ends. From degree 4 on, simplydata warns about that. The "
            "numbers of the curve are hard to read alone. Read the curve on a chart instead. R squared again gives "
            "the share explained. The adjusted R squared takes a little off for each extra number the curve uses. "
            "So a curve cannot win only by having more numbers. Use it to compare the curve with the straight "
            "line. A curve beyond the data is even less safe than a line. It can turn sharply just "
            "past the last dot."
        ),
        use_when=(
            "The dots follow a curve with one gentle bend, or two.",
            "You want a simple curve, not a formula from theory.",
            "The curve is only used inside the range of the data.",
        ),
        not_when=(
            "The curve follows a known law, such as growth that levels off. Use table.fit_formula or of_kind= "
            "(this chapter).",
            "You only want to show the shape, with no equation. Use draw_smooth_line() (this chapter).",
            "The curve must only go up, or only down. Use always= (this chapter).",
            "You want to allow for other columns too. Use table.explain (chapter 8).",
        ),
        code=("underneath:table.fit_curve", "help:fit_curve"),
        reading=(
            "Line 1 keeps the 18 children of Maths. Line 2 gives the curve: marks = 23.0 + 10.2 times hours - 0.420 "
            "times hours times hours. The number in front of hours times hours is below 0. So the curve bends down: "
            "each extra hour adds a little less. R squared is 0.80, against 0.78 for the straight line. The adjusted "
            "values are 0.77 and 0.76. So the bend adds little here. Line 3 gives the residual spread, under its "
            "textbook name: 7.73 marks. It is the typical distance of a dot from the curve. It rests "
            "on 15 degrees of freedom: 18 children minus the 3 numbers of the curve. The table holds each number "
            "with its interval. The chart uses the practice table \"weather\": the temperature of three cities "
            "by month. Each city gets its own curve. A curve with one bend suits a year of temperatures well. In a "
            "report, give the R squared of the straight line too. Write it like this. \"A curve of degree 2 "
            "explained 80 % of the spread in Maths marks (adjusted R squared 0.77), against 78 % for a straight "
            "line (adjusted 0.76).\""
        ),
        references=("nist_strd_lls",),
        terms=("polynomial curve",),
        further=(
            "A straight line climbs at the same rate all the way. Real things often slow down. The first hour of "
            "practice helps a lot. The tenth hour helps less.",
            "A curve with one bend can show this. It rises fast, then more slowly, or the other way round. It can "
            "also make a hill or a valley.",
            "You can let the curve bend more times. It will then follow the dots more closely. But it starts to "
            "chase every dot. At the ends, it can swing wildly.",
            "So keep the curve simple. One bend is often enough. Use a curve only inside the range of your data.",
        ),
    ),
    Entry(
        keys=("table.fit_curve always=",),
        checklist=("J13",),
        title="A curve that only goes up: isotonic regression",
        question="What is the closest curve to the dots that never goes down?",
        idea=(
            "Sometimes theory says a response can only rise with the dose. The dots may still dip here and there, "
            "by chance. always=\"rising\" fits the closest curve that never goes down. It is called isotonic "
            "regression. It makes no other assumption about the shape. It works by pooling. Walk along the dots from "
            "left to right. When a dot is lower than the one before, the two are averaged into one level. Keep "
            "going until no level is lower than the one before it. The result is a staircase. always=\"falling\" "
            "gives a curve that never goes up. The answer gives the fitted value of each row, and the sum of the "
            "squared distances. It gives no p-value and no interval. A staircase only describes. It does not test "
            "whether the response really rises. The staircase has as many levels as the data allow. With few rows, "
            "a dip can swallow several doses into one level. So read the levels as a summary of these doses. A new "
            "study would not find the same steps."
        ),
        use_when=(
            "Theory or the design says that the response can only rise, or only fall.",
            "You want no other assumption about the shape of the curve.",
            "You want the fitted value at each dot, such as a smoothed dose-response.",
        ),
        not_when=(
            "You want to test whether the values rise along ordered groups. Use test_method=\"jonckheere\" "
            "(chapter 5).",
            "You want a smooth curve with an equation. Use table.fit_dose_response or table.fit_formula (this "
            "chapter).",
            "The response may rise and then fall. Use table.fit_curve (this chapter).",
        ),
        code=("underneath:table.fit_curve always=",),
        reading=(
            "The code makes a small table: six doses with a response each. The responses are 1, 3, 2, 4, 3.5 and 5. "
            "They dip at dose 3 and again at dose 5. Line 1 says that the closest rising curve has 4 levels through "
            "the 6 rows. The sum of the squared distances is 0.625. Line 2 names the method: pool adjacent "
            "violators, from SciPy, as R's isoreg(). The dip at dose 3 pools doses 2 and 3 into one level, at their "
            "average. The dip at dose 5 pools doses 4 and 5 the same way. Doses 1 and 6 keep their own values. That "
            "makes 4 levels, and no level is lower than the one before. In a report, write it like this. \"The "
            "response was fitted by isotonic regression (pool adjacent violators).\" Then give the fitted levels."
        ),
        references=("ayer1955",),
        terms=("isotonic regression",),
        further=(
            "Imagine a staircase that may only go up. Some steps can be wide, but no step may go down.",
            "Now look at your dots from left to right. Most rise, but one dips a little below the one before. "
            "That breaks the rule.",
            "The fix is simple. Join the two dots into one step, at their average height. If that new step is "
            "lower than the one before, join that too. Carry on until every step is at least as high as the last.",
            "The result is the staircase closest to the dots that never goes down. It assumes nothing else about "
            "the shape.",
        ),
    ),
    Entry(
        keys=("table.fit_formula", "fit_formula", "draw_curve"),
        checklist=("J05",),
        title="A curve from your own formula: nonlinear least squares",
        question="What are the numbers of my formula that make its curve follow the dots best?",
        idea=(
            "Sometimes theory gives the shape. A population that grows by the same share each year follows a "
            "curve called exponential growth. Its formula has two unknown numbers: a, the size in 2000, and b, the "
            "growth rate. fit_formula() takes the formula as text. It finds the a and b whose curve lies closest to "
            "the dots, by least squares. Unlike a line, there is no direct way to solve it. So it starts from a "
            "guess and improves step by step until the curve stops getting closer. A poor start can end in the "
            "wrong place. You can give start= values. Each number gets a 95 % interval. These intervals use a "
            "shortcut. It works when small changes in a and b change the curve in a steady, even way. For some "
            "formulas they do not, and then the intervals can be off. R squared is "
            "printed, but it is only a rough guide for a curve. draw_curve() is the other way round. It draws a "
            "curve you already know, such as a bell curve with an average you chose. It fits nothing."
        ),
        use_when=(
            "Theory gives the formula, and you want its numbers from the data.",
            "The numbers mean something, such as a growth rate or a limit.",
            "Use draw_curve() to put a curve you already know on a chart.",
        ),
        not_when=(
            "The formula is a common shape, such as logistic growth. Use of_kind= (this chapter): it finds its own "
            "start values.",
            "The data are doses and responses. Use table.fit_dose_response (this chapter).",
            "You have no formula and only want the shape. Use draw_smooth_line() (this chapter).",
            "You want to fit a distribution to one column. Use table.fit_distribution_to (chapter 2).",
        ),
        code=("underneath:table.fit_formula", "help:fit_formula", "help:draw_curve"),
        reading=(
            "Line 1 keeps the 13 years of Applia. Line 2 gives the numbers. a = 12.0, with an interval from 11.8 "
            "to 12.2. That is the population in 2000. b = 0.0297, with an interval from 0.0289 to 0.0306. So the "
            "population grows by about 3 % a year: for a small b, the yearly growth is about b times 100 %. The "
            "residual spread is 0.179, on 11 degrees of freedom. R squared "
            "rounds to 1.00, but that is only a rough guide for a curve. The method line says that R's confint() "
            "can give slightly different intervals. The next part is the chart. It fits the same formula to each "
            "country, and prints a line for each. Dateland grows slowest: b = 0.00406. Cherria grows fastest: b = "
            "0.0443. The last chart is draw_curve(): a bell curve with average 60 and standard deviation 15 over "
            "the histogram of marks. It is drawn, not fitted. In a report, name the method: nonlinear least "
            "squares. Write it like this. \"Applia's population grew by 3.0 % a year (b = 0.0297, 95 % CI 0.0289 to "
            "0.0306).\""
        ),
        references=("bates1988", "nist_strd"),
        terms=("nonlinear least squares",),
        further=(
            "Some curves come from a rule you already know. Money in a savings account grows by the same share "
            "each year. So does a population with steady births and deaths.",
            "Such a rule has a few unknown numbers. Here they are the starting size and the yearly growth. Change them, and "
            "the curve changes.",
            "Fitting means trying numbers until the curve lies as close to the dots as it can. The computer starts "
            "from a guess and keeps improving it.",
            "If the guess is far off, it can get stuck in a poor place. Then give it a better start. Always look "
            "at the curve on the chart.",
        ),
    ),
    Entry(
        keys=('table.fit_curve of_kind="logistic growth"',),
        checklist=("J09",),
        title="Known shapes that find their own start: self-starting curves",
        question="How do I fit a common curve, such as logistic growth, without guessing start values?",
        idea=(
            "A culture of cells grows slowly, then fast, then levels off as food runs out. That is an S-shaped "
            "curve, called logistic growth. Its formula has three numbers. Asym is the level where it levels off. "
            "xmid is the time when it is half way up. scal says how fast it rises: smaller is steeper. Fitting a "
            "formula needs start values. For common shapes, R knows how to find them from the data. Such a curve "
            "is called self-starting. of_kind=\"logistic growth\" uses R's own start values, then least squares. "
            "Without R, simplydata searches the whole range for a start. For these data, both starts lead to the "
            "same numbers. Other "
            "shapes are offered by of_kind=, such as \"michaelis-menten\" for enzymes and \"rise to a limit\". The "
            "intervals rest on the same shortcut as for any formula. The curve says nothing beyond the hours "
            "measured."
        ),
        use_when=(
            "The dots follow a common shape, such as logistic growth or the Michaelis-Menten curve.",
            "You want the numbers of that shape, such as the level where growth stops.",
            "You do not want to guess start values.",
        ),
        not_when=(
            "Your formula is not one of the shapes offered. Use table.fit_formula (this chapter).",
            "The x column is a dose, and you want the ED50. Use table.fit_dose_response (this chapter).",
            "You want a test of whether growth differs between flasks. Use table.explain (chapter 8).",
        ),
        code=('underneath:table.fit_curve of_kind="logistic growth"',),
        reading=(
            "Line 1 keeps the 25 rows of flask A. Line 2 names the curve and its formula. Line 3 gives the three "
            "numbers. Asym = 1.15, with an interval from 1.14 to 1.17. That is the density where growth levels off. "
            "xmid = 9.59: the culture is half way up after about 9.6 hours. scal = 2.02. It takes about 2 hours to "
            "go from half way to 73 % of the way. Line 4 gives the residual spread, 0.0169, on 22 degrees of "
            "freedom: 25 rows minus 3 numbers. It also gives AIC = -128. AIC compares curves fitted to the same "
            "dots: lower is better. R squared rounds to 1.00, only a rough guide. The method line says how the start "
            "values were found. In a report, write it like this. \"The culture followed logistic growth. It "
            "levelled off at a density of 1.15 (95 % CI 1.14 to 1.17), half way after 9.6 hours.\""
        ),
        references=("pinheiro2000", "bates1988"),
        terms=("self-starting curve", "logistic growth curve"),
        further=(
            "Think of a few rabbits put on an empty island. At first there are few, so they grow in number slowly. "
            "Then there are many, and numbers shoot up. In the end food runs short, and numbers level off.",
            "On a chart this makes an S shape. Biologists see it in cells, plants and animals.",
            "The S shape has three numbers: where it levels off, when it is half way, and how steep it is. They are "
            "easy to explain to others.",
            "Fitting needs a first guess of the three numbers. For this shape, the computer can make a good guess "
            "from the dots. So you need not guess yourself.",
        ),
    ),
    Entry(
        keys=("table.fit_dose_response", "fit_dose_response"),
        checklist=("J08",),
        title="Dose and response: the log-logistic curve and the ED50",
        question="At which dose is the effect half of its full size, and how sure is that?",
        idea=(
            "A lab grew seedlings at eight doses of a chemical, from 0 to 32. Roots are long at low doses and short "
            "at high doses. The shape is an S on a log scale of dose, where each step doubles the dose: 1, 2, 4, 8 "
            "and so on. The usual model is the four-number "
            "log-logistic curve. d is the upper level, at very low doses. c is the lower level, at very high doses. "
            "e is the dose half way between them: the ED50. b says how steep the fall is. The ED50 is often the "
            "number a study wants. ED means effective dose. Read it from the fitted curve, with its interval, not "
            "from the raw averages. The numbers come from R's drc package. doses_for_effect=[10, 50] asks for the "
            "ED10 as well as the ED50. With outcome=\"yes or no\" and out_of=, the response is a count of deaths "
            "out of a number tested. Then the ED50 is the dose that kills half, often called the LD50. This holds "
            "when the curve runs from no deaths to all deaths. Other shapes are "
            "offered by of_kind=. The curve is only sure between the lowest and the highest dose tested. An ED50 "
            "outside that range is a guess, and its interval is then very wide. The doses should cover the whole "
            "fall, from little effect to nearly full effect."
        ),
        use_when=(
            "The rows are doses and responses, such as root length or deaths.",
            "The response falls, or rises, in an S shape as the dose grows.",
            "You want the ED50, or another ED, with its interval.",
            "There are at least four or five doses, spread over the range of the effect.",
        ),
        not_when=(
            "You only ask whether the response changes with dose. Use test_method=\"jonckheere\" (chapter 5).",
            "You want to know which doses differ from the control. Use against= (chapter 5).",
            "The curve has another known shape, such as logistic growth over time. Use of_kind= (this chapter).",
        ),
        code=("underneath:table.fit_dose_response", "help:fit_dose_response"),
        reading=(
            "Line 1 keeps the 24 rows of chemical A. The next line names the curve: R's four-number log-logistic "
            "curve. The ED50 is 3.92, with a 95 % interval from 3.11 to 4.73. So half the effect on the roots comes "
            "at about dose 4. The curve falls from an upper level of 41.9 to a lower level of 4.05. Its steepness b "
            "is 1.60. Then comes a test of whether the dose has any effect. If the dose truly had no effect, a "
            "change this big or bigger would turn up in fewer than 1 in 10,000 studies like this one. The last step keeps only "
            "the ED50 row of the result. The chart draws both chemicals, each with its own curve. Its legend gives "
            "each ED50 with its interval. Chemical B needs more than twice the dose: its ED50 is 9.35. The dose axis "
            "here is not on a log scale, so the S looks like a steep fall. In a report, write it like this. \"The "
            "ED50 of chemical A was 3.92 (95 % CI 3.11 to 4.73; four-parameter log-logistic model, R drc).\""
        ),
        references=("ritz2015", "oecd2006"),
        terms=("dose-response curve", "ED50", "log scale"),
        further=(
            "Give plants a little of a weed killer, and they barely notice. Give a lot, and they die. In between, "
            "more dose does more harm.",
            "Spread the doses so that each step doubles the dose: 1, 2, 4, 8 and so on. This is a log scale. On it, "
            "the root length often makes an S shape. It is flat at first, then falls fast, then flattens again.",
            "The middle of the S is the dose that gives half the effect. It is a handy single number to compare "
            "chemicals. A smaller one means a stronger chemical.",
            "Find it from the whole curve, not from one dish. The curve uses all the dishes at once, so it is "
            "steadier.",
        ),
    ),
    # ---------------------------------------------------------------- smooth lines
    Entry(
        keys=("draw_smooth_line", 'draw_smooth_line test_method="spline"',
              'draw_smooth_line test_method="loess", with_confidence_band='),
        checklist=("L06", "L07", "L08"),
        title="A smooth line through the dots: LOWESS, LOESS and the smoothing spline",
        question="What shape do the dots follow, without choosing a formula first?",
        idea=(
            "Sometimes you want to see the shape before you choose a model. A smooth line follows the dots without "
            "a formula. LOWESS, the default of draw_smooth_line(), does this in small pieces. At each point it "
            "takes the nearest two thirds of the dots. It fits a straight line to them, giving nearer dots more "
            "weight. Joining these pieces gives a smooth line. Then it checks for far-out dots and gives them less "
            "weight, three times over. So one odd dot barely moves the line. LOESS, from R's loess(), fits small "
            "curves to the nearest three quarters of the dots. By default it does not check for far-out dots. It "
            "can shade a 95 % band. The smoothing spline is a different "
            "idea. It is the curve that balances closeness to the dots against bending. R chooses that balance "
            "from the data, by a method called generalised cross-validation. Roughly, it leaves out dots in turn "
            "and checks how well the curve guesses them. LOESS and the spline with "
            "smoothness=\"auto\" need R. A smooth line shows a shape. It does not test it, and it gives no "
            "equation."
        ),
        use_when=(
            "You want to see the shape of the link before you choose a line or a formula.",
            "There are enough dots, about 20 or more, spread along the x column.",
            "Use test_method=\"loess\" when you want a band, and the spline for a curve without kinks.",
        ),
        not_when=(
            "You want numbers, such as a slope with an interval. Use table.fit_line or table.fit_curve (this "
            "chapter).",
            "The x column is time, and you want a smoothed column to work with. Use table.add_smoothed_column "
            "(chapter 18).",
            "There are only a few dots. A smooth line then follows chance. Use table.fit_line (this chapter).",
        ),
        code=("help:draw_smooth_line", 'underneath:draw_smooth_line test_method="spline"',
              'underneath:draw_smooth_line test_method="loess", with_confidence_band='),
        reading=(
            "The chart shows the rain in three made-up cities, month by month. Each city gets its own LOWESS line. "
            "Rainbridge is wettest in winter and driest in summer, like a valley. Sunnyvale is the other way round, "
            "a low hill. Frostby is a shallower valley, like Rainbridge. A straight line would miss all three "
            "shapes. Each city has only 12 dots. So the lines show the rough shape, not small wiggles. The other "
            "two charts are not saved in the book. The code shows the calls for the culture of flask A. The spline "
            "lets R choose how smooth it is. LOESS shades its 95 % band. In a report, say which smooth line you "
            "drew, such as \"LOWESS, as R lowess() with its defaults\". Do not report a smooth line as a test."
        ),
        references=("cleveland1979", "cleveland1988", "craven1978", "green1994"),
        terms=("LOWESS", "LOESS", "smoothing spline"),
        further=(
            "Picture walking along a row of dots with a small torch. The torch lights up only the dots near you. "
            "At each step you draw a short straight line through the lit dots, and mark where it passes you. Join "
            "the marks, and you get a smooth line.",
            "Such a line follows the dots without a rule for the shape. It can rise, fall and rise again.",
            "The width of the torch matters. A narrow torch follows every bump. A wide torch smooths too much and "
            "misses real bends.",
            "A smooth line is for looking. It helps you choose a model. It is not proof of a shape.",
        ),
    ),
    # ---------------------------------------------------------------- the best power
    Entry(
        keys=("table.find_best_power_of", 'table.find_best_power_of show="best by normal plot"',
              'table.find_best_power_of show="log-likelihood"',
              'table.find_best_power_of show="normal plot correlation"',
              'table.find_best_power_of test_method="tukey lambda"'),
        checklist=("J15",),
        title="Making values more bell-shaped: the Box-Cox power",
        question="Which power, such as the square root or the log, makes a lopsided column closest to bell-shaped?",
        idea=(
            "Many tests work best with bell-shaped values, and lines with bell-shaped residuals. Some measures are "
            "lopsided. C-reactive protein, a blood value that rises with infection, is like that. Most values are "
            "low, and a few are very high. Taking the square root or the log pulls the high ones in. Box and Cox "
            "put these in one family of powers. Power 1 leaves the values as they are. Power 0.5 is the square root. "
            "Power 0 stands for the log. Power -1 is one over the value. find_best_power_of() finds the power that "
            "brings the values closest to a bell shape, by maximum likelihood. It gives a 95 % interval. Then it "
            "picks a simple power inside the interval, which is easier to explain. Box-Cox needs values above 0. "
            "test_method=\"yeo-johnson\" works with 0 and below too. show=\"best by normal plot\" finds the power "
            "whose Q-Q plot is straightest. The power changes the scale of the results. So report the power you "
            "used."
        ),
        use_when=(
            "One column is lopsided, and a method you plan needs bell-shaped values.",
            "All values are above 0, or use test_method=\"yeo-johnson\".",
            "You want a simple power, such as the log or the square root, that you can explain.",
        ),
        not_when=(
            "The values are counts or shares. Use table.explain with outcome=\"counts\" or \"shares\" (chapter 10).",
            "Only the tests need care, not the values. Use based_on=\"ranks\" (chapter 4).",
            "The values are times until an event. Use table.explain_survival (chapter 11).",
        ),
        code=("help:table.find_best_power_of", 'underneath:table.find_best_power_of show="best by normal plot"'),
        reading=(
            "The column is the C-reactive protein (crp) of 200 patients in the practice table \"clinic\". Line 1 "
            "gives the best power, 0.0354, with a 95 % interval from -0.106 to 0.181. Line 2 picks the simple "
            "power nearby: the log, power 0. The next lines say that the log is inside the interval, and no "
            "change, power 1, is outside it. So the log suits these values. The method line names SciPy's "
            "boxcox(), as R's MASS::boxcox(). The note says that counts and shares do better with a model made for "
            "them. The second part is Yeo and Johnson's power, -0.515. It cannot be compared with the Box-Cox "
            "power here. For values above 0, Yeo and Johnson work on the value plus 1. So their power differs "
            "when the values are small, as here. It gives no interval. The last part finds the power with the "
            "straightest Q-Q plot: 0.0354, the same as the first to three digits. In a report, write: "
            "\"C-reactive protein was log-transformed (Box-Cox power 0.04, 95 % CI -0.11 to 0.18).\""
        ),
        references=("box1964", "yeo2000", "ohara2010", "filliben1975"),
        terms=("Box-Cox power",),
        further=(
            "Some columns have a long tail. Most hospital stays are short, but a few last months. On a chart, the "
            "values pile up on the left with a thin tail to the right.",
            "Taking the square root of every value pulls the long ones in more than the short ones. The log pulls "
            "them in even more. The pile becomes more even.",
            "The best power is the one that makes the pile most like a bell. Often a simple one, such as the "
            "square root, is nearly as good and easier to explain.",
            "After the change, results are on the new scale. Say so in your report, and turn answers back when "
            "you can.",
        ),
    ),
]
