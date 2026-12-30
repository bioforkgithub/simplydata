"""Chapter 1 of "Statistics with simplydata": describing data.

One Entry per method (docs/stats_book/plan.py says what an entry holds). The code of each entry is taken by key from
an example that a test already runs; the text is written for this book (CC BY 4.0, docs/stats_book/LICENSE).
"""

from __future__ import annotations

from stats_book.plan import Entry

ENTRIES = [
    # ---------------------------------------------------------------- counting
    Entry(
        keys=("table.count_rows", "table.count_each", "table.count_different_values_in",
              "table.get_different_values_in"),
        checklist=("A19",),
        title="Counting rows and values: frequency tables",
        question="How many rows do I have, and how often does each value turn up?",
        idea=(
            "Take the practice table \"fruit\". Each row is one sale at one of two shops, with the kind of fruit "
            "sold. The first question is simple: how many sales are there of each kind? A list of each value with "
            "its count is a frequency table. It is the first thing to make for any column of groups. It shows "
            "typing errors at once, such as \"Apple\" next to \"apple\". It shows rare groups, which may be too "
            "small to compare. It also shows how the rows are shared between the groups. Counting rows gives the "
            "size of the table, or of each group. Counting the different values says how many groups there are. A "
            "percent says the same as a count, but out of 100. Percents help when two tables differ in size. "
            "Always give the count next to the percent. Half of 4 rows is not the same news as half of 400."
        ),
        use_when=(
            "A column holds groups or names, such as a class, a kind of fruit or a yes/no answer.",
            "You want the size of the table, or of each group, before any other step.",
            "You want to check the spelling of the groups, and find groups with very few rows.",
            "A column holds whole numbers with few different values, such as the number of children.",
        ),
        not_when=(
            "You want to count each pair of groups, such as each shop with each fruit. Use "
            "count_rows(across=) (cross tables, this chapter).",
            "The answers are on a scale, such as from \"strongly disagree\" to \"strongly agree\". Use "
            "table.count_each(columns=, in_order=) (answers on a scale, this chapter).",
            "You want to test whether the counts differ from the counts you expected. Use "
            "table.compare_counts_to (chapter 3).",
            "The column holds measured numbers with many different values. Count them in bins with "
            "find_summary_of(in_bins_of=) (this chapter).",
        ),
        code=("help:table.count_rows", "help:table.count_each", "help:table.count_different_values_in"),
        reading=(
            "The first line gives the size of the table \"marks\": 54 rows. The second line splits them by class: "
            "18 rows in each. So the three classes are the same size. The third line counts each kind of fruit in "
            "the table \"fruit\". It starts with the most common kind: 9 sales of apples. It ends with the rarest: "
            "3 sales of pears. The line also says there are 6 different kinds. The last line counts the different "
            "names in each class: 6 children in each. So each child has 3 rows, one for each subject. That matters "
            "later. Rows of the same child are not independent of each other: they share the child. A count of "
            "your own rows is exact, so it needs no interval. A percent is different when it stands for a larger "
            "group, such as all pupils. Chapter 3 gives it a range of likely values. In a report, give each count "
            "with its percent, for example “apples: 9 of 33 sales (27 %)”. in_percent=True adds the percents."
        ),
        references=("lang2015", "sison1995"),
        terms=("frequency table",),
        further=(
            "A table of data is like a spreadsheet. Each row is one thing you looked at. That may be one person, one "
            "sale or one day. Each column is one fact about it, such as a name, a kind of fruit or a price. Some "
            "columns hold groups. The kind of fruit is one: apple, pear, grape. Textbooks call such a column "
            "categorical. Other columns hold numbers, such as a price.",
            "The frequency of a group is how often it turns up. If 9 rows say apple, the frequency of apple is 9. A "
            "percent is a count out of 100. Divide the count by the number of rows, then multiply by 100. So 9 apples"
            " in 33 sales are about 27 %. Counting is where all statistics starts. Before any clever question, you "
            "need to know how many rows you have, and in which groups.",
        ),
    ),
    Entry(
        keys=("table.count_rows with_totals=", "draw_count_bars"),
        checklist=("A20",),
        title="Counts of two columns at once: cross tables",
        question="How are the rows shared between the groups of two columns?",
        idea=(
            "The fruit is sold by two shops. Each sale has a kind of fruit and a shop. A frequency table of each "
            "column alone hides how the two go together. Does one shop sell more grapes? To see that, count each "
            "pair: each shop with each kind of fruit. The answer is a cross table. It has one line for each "
            "group of the first column and one column for each group of the second. Each cell counts the rows "
            "with that pair. The totals at the right and at the bottom are the frequency tables of each column "
            "alone. Other books call it a contingency table or a two-way table. A chart of count bars shows the "
            "same numbers as bars. Bars side by side, one colour for each shop, make the pattern easy to see. A "
            "cross table is the start of most work with two columns of groups. It describes the pattern. Chapter "
            "6 asks whether the pattern could be chance."
        ),
        use_when=(
            "Two columns hold groups, such as shop and kind of fruit, or ward and yes/no.",
            "You want to see how the rows are shared between the pairs of groups.",
            "You want the totals of each line and each column next to the counts.",
            "You plan a test of two columns of groups, and want to see the counts first.",
        ),
        not_when=(
            "You want to know whether the pattern is more than chance. Use table.compare_counts_of (chapter 6).",
            "The rows come in pairs, such as the same people asked twice. The counts then need a paired test. Use "
            "table.compare_before_and_after (chapter 4).",
            "One column holds measured numbers. Summarise it for each group with "
            "find_summary_of(for_each_group_in=) (summary tables, this chapter).",
            "You want the risk of an event in two groups, and the ratio of the risks. Use table.compare_risks "
            "(chapter 6).",
        ),
        code=("underneath:table.count_rows with_totals=", "help:draw_count_bars"),
        reading=(
            "The table has one line for each shop and one column for each kind of fruit. The Corner shop made 14 "
            "sales in all, the Market stall 19. The line \"(total)\" holds the totals of each kind: 9 apples, 8 "
            "bananas and so on. Its last number is the size of the whole table: 33 sales. These totals are the "
            "counts of the frequency table in the previous entry. Now read along the lines. The Corner shop has more "
            "sales of apples, 5 against 4. The Market stall has more of grapes, 4 against 1, and of bananas, 5 "
            "against 3. The counts are small, so gaps like these can easily be chance. A cross table only "
            "describes; it does not test. Rows with an empty shop or fruit would stay in the table, as a group "
            "called \"(empty)\". The chart shows the same counts as bars, one colour for each shop. In a report, "
            "give the cross table with its totals, and say what one row stands for: here one sale."
        ),
        references=("lang2015",),
        terms=("cross table",),
        further=(
            "A cross table counts two things at once. Think of a class of pupils. Each pupil has a hair colour and a "
            "favourite sport. One count says how many have dark hair. Another says how many like football. Neither "
            "says whether dark-haired pupils like football more than other pupils.",
            "For that, count each pair: dark hair with football, dark hair with tennis, and so on. Put the counts in "
            "a grid. Each line of the grid is one hair colour. Each column is one sport. Each box of the grid is a "
            "cell. It holds the number of pupils with that pair. Add up a line, and you get the count of that hair "
            "colour alone. Add up a column, and you get the count of that sport. These totals sit at the edges of the"
            " grid. Textbooks call them the margins.",
            "Suppose every hair colour splits between the sports in the same shares. Then hair and sport do not go "
            "together. If the shares differ from line to line, they may go together. Chapter 6 shows how to test "
            "that.",
        ),
    ),
    # ---------------------------------------------------------------- the middle and the spread
    Entry(
        keys=("table.find_average_of", "table.find_median_of", "table.find_most_common_of", "table.find_total_of"),
        checklist=("A01",),
        title="The middle of the values: average, median and most common value",
        question="What is a typical value of this column?",
        idea=(
            "Look at the 18 marks of class A in the table \"marks\". One number to stand for them all is useful. "
            "There are three common choices. The average adds the values and divides by how many there are. It "
            "uses every value, so one very large value pulls it up. The median is the middle value when the "
            "values are sorted. Half the values lie below it and half above. One very large value does not move "
            "it. The most common value is the value that turns up most often. It suits counts and groups. It "
            "suits measured numbers less, where every value may differ. When most values sit near the middle, the "
            "average and the median are close. When they differ a lot, the values are lopsided: a few values "
            "lie far out on one side. Then the median is often the better summary, and it is good to give both. "
            "The total, the sum of all the values, answers another question: how much in all."
        ),
        use_when=(
            "A column holds numbers, and you want one value that stands for them.",
            "You want a typical value for each group, such as each class.",
            "The average: the values are not far from symmetric, and every value should count.",
            "The median: some values lie far out, or the values are lopsided, such as incomes or waiting times.",
            "The most common value: the column holds counts or groups.",
        ),
        not_when=(
            "You want a range of likely values for the average of everyone, not just your rows. Use "
            "table.find_interval_of (chapter 3).",
            "You want to compare the averages of two groups. Use table.compare_averages_of (chapter 4).",
            "A few values are extreme, but you still want an average. Use "
            "find_summary_of(show=[\"trimmed average\"]) (this chapter).",
            "The values are growth factors or ratios that multiply. Use "
            "find_summary_of(show=[\"geometric mean\"]) (this chapter).",
            "Some rows count more than others, such as the rows of a survey. Use weights= (weighted summaries, "
            "this chapter).",
        ),
        code=("help:table.find_average_of", "help:table.find_median_of", "help:table.find_most_common_of"),
        reading=(
            "The first line gives the average of all 54 marks: 64.91. The next line gives the average of each "
            "class: 71.83 in class A, 64.28 in B and 58.61 in C. The table under it holds the same three averages "
            "with more decimals. It is a simplydata table, so you can keep working with it. The medians come next: "
            "74, 68.5 and 57. In classes A and B the median is above the average. So a few low marks pull those "
            "averages down. In class C the two are close. The last line comes from the table \"school\". It gives "
            "the most common number of days absent in each school: 3 days in School A, 2 in School B, and so on. "
            "When two values tie, simplydata gives the smallest and names the others in a note. Empty cells are "
            "skipped, and a note says how many. In a report, give the average with the standard deviation (next "
            "entry), or the median with the quartiles (percentiles, this chapter). Say which one you give."
        ),
        references=("wilcox2003", "lang2015"),
        terms=("average", "median", "most common value", "lopsided"),
        further=(
            "Five friends have pocket money of 2, 3, 3, 4 and 18 euros. What is a typical amount? The average, also "
            "called the mean, shares the total out equally. The total is 30 euros. Shared by five, that is 6 euros "
            "each. But four of the five have 4 euros or less. The one rich friend pulls the average up.",
            "The median comes from sorting. Line the amounts up from small to large. The one in the middle is the "
            "median: here 3 euros. With an even number of values, two sit in the middle. The median is then halfway "
            "between them. The rich friend could have 1000 euros, and the median would still be 3.",
            "The most common value, also called the mode, is the amount that turns up most often. Here it is 3, "
            "because two friends have 3. Each answers its own question. The average asks what each would get if all "
            "were shared equally. The median asks what the middle person has. The mode asks what is most usual.",
        ),
    ),
    Entry(
        keys=("table.find_standard_deviation_of", "table.find_smallest_of", "table.find_biggest_of"),
        checklist=("A02", "A04"),
        title="How far the values spread: standard deviation, variance and range",
        question="How far do the values lie from each other, and from their middle?",
        idea=(
            "Two classes can have the same average mark and still be very different. In one, every child scores "
            "near 65. In the other, marks run from 30 to 98. The spread tells them apart. The simplest spread is "
            "the range: the biggest value minus the smallest. It uses only two values, so one odd value changes "
            "it a lot. It also grows as you add rows. The standard deviation uses every value. Roughly, it is "
            "the typical distance of a value from the average. Values are bell-shaped when most lie near the "
            "middle and fewer further out, the same on both sides. For bell-shaped values, about two in three lie "
            "within one standard deviation of the average. About 95 in 100 lie within two. The variance is the "
            "standard deviation times itself. Many methods use it inside, but its unit is squared, so it is hard "
            "to read. simplydata divides by the number of values minus one (n - 1), as R and pandas do. This makes "
            "up for a small bias: values lie a little closer to their own average than to the true one."
        ),
        use_when=(
            "A column holds measured numbers, and you want to say how much they vary.",
            "You report an average: give the standard deviation next to it.",
            "You want the spread of each group, such as each class.",
            "The smallest and biggest values: you check a new table for impossible values.",
        ),
        not_when=(
            "You want to know how sure you are of the average itself. That is another number; use "
            "table.find_interval_of (chapter 3).",
            "Some values are extreme, or the values are lopsided. Use "
            "find_summary_of(show=[\"median absolute deviation\"]) or the quartiles (this chapter).",
            "You want to compare the spreads of groups with a test. Use table.compare_spreads_of (chapter 5).",
            "You want to compare the spreads of columns in different units. Use "
            "find_summary_of(show=[\"coefficient of variation\"]) (this chapter).",
        ),
        code=("help:table.find_standard_deviation_of", "help:table.find_smallest_of", "help:table.find_biggest_of"),
        reading=(
            "The first line gives the standard deviation of the marks in each class: 13.74 in A, 14.86 in B and "
            "14.18 in C. So the three spreads are much alike, about 14 marks. Class A has an average of 71.8. If "
            "its marks were bell-shaped, about two in three would lie between 58 and 86. The second line says how "
            "the number was worked out: divided by n - 1. NumPy divides by n unless told otherwise, so it gives a "
            "slightly smaller number. The next two lines come from the table \"weather\". They give the lowest "
            "and the highest monthly temperature of each city. Frostby runs from -11.6 to 12.7 degrees, a range "
            "of 24.3 degrees. Sunnyvale runs from 8.3 to 26.5, a range of 18.2. Look at the smallest and biggest "
            "values of every new table. A height of 1500 cm or an age below 0 is a typing error. In a report, "
            "give the average with the standard deviation, for example “71.8 (SD 13.7)”. "
            "find_summary_of(show=[\"variance\", \"range\"]) gives the other two."
        ),
        references=("gum2008", "lang2015"),
        terms=("spread", "range", "standard deviation", "variance", "bell-shaped"),
        further=(
            "Two buses both take 30 minutes on average. The first always takes 29 to 31 minutes. The second takes "
            "anything from 15 to 45. You would plan your day very differently. The spread of the values tells them "
            "apart.",
            "The range is the easiest spread. It is the biggest value minus the smallest. For the second bus that is "
            "45 minus 15: 30 minutes. The standard deviation looks at every value. Here is the idea in words. Find "
            "how far each value lies from the average. Some lie above and some below. Square each distance: multiply "
            "it by itself. This makes every distance positive, and it gives big distances more weight. Add the "
            "squares up. Divide by the number of values minus one. That is the variance. Dividing by one less than "
            "the count corrects a small bias: an error that always goes the same way. Without it, the variance comes "
            "out a little too small on average.",
            "The variance is in squared units, such as minutes times minutes. So take its square root to get back to "
            "minutes. That is the standard deviation. Roughly, it is the typical distance of a value from the "
            "average. A small one means the values huddle together. A large one means they scatter widely.",
        ),
    ),
    # ---------------------------------------------------------------- where a value stands
    Entry(
        keys=("table.find_percentile_of", "table.find_percent_of_rows_where",
              'table.find_summary_of show="percentile rank v"', 'table.find_summary_of show="percent at or below v"',
              'table.find_summary_of show="expectile p"'),
        checklist=("A05",),
        title="Where a value stands: percentiles and quartiles",
        question="Below which value do 90 % of the values lie, and what share lies above a limit?",
        idea=(
            "Sort the marks of class A from low to high. The value one tenth of the way up is the 10th "
            "percentile. The value nine tenths of the way up is the 90th percentile: 90 % of the marks lie "
            "below it. The median is the 50th percentile. The 25th and 75th percentiles are the quartiles. They "
            "cut off the lowest quarter and the highest quarter. Between them lies the middle half of the "
            "values. The width of the middle half is what textbooks call the interquartile range. It is a spread "
            "that ignores the extreme quarter at each end. Percentiles answer questions like “how high is a high "
            "mark?” Growth charts for children work the same way. The question can also go the other way round. "
            "Instead of the value at a share, you want the share above a value. What percent of the marks are "
            "above 60? That is a percent of rows."
        ),
        use_when=(
            "A column holds numbers, and you want to know where a value stands among them.",
            "You want a spread that ignores the extreme values: the quartiles and the middle half.",
            "You want the value that 90 % (or any percent) of the values lie below.",
            "You want the percent of rows above or below a limit, such as a pass mark.",
        ),
        not_when=(
            "You want a range of likely values for a percentile of everyone. Use interval= (chapter 3).",
            "You want a percentile by another rule, such as the one SPSS uses. Use test_method= (the nine "
            "rules, this chapter).",
            "Some rows count more than others. Use weights= (weighted summaries, this chapter).",
            "You want to test whether a percent differs from a given value. Use table.compare_percent_to "
            "(chapter 3).",
        ),
        code=("help:table.find_percentile_of", "help:table.find_percent_of_rows_where"),
        reading=(
            "The first line gives the 90th percentile of the marks in each class: 86.3 in A, 78.2 in B and 73.2 "
            "in C. So in class A, 9 marks in 10 are below 86.3. The second line says how a percentile is found "
            "when it falls between two marks: on a straight line between them. This is the rule of R, NumPy and "
            "pandas, so they give the same numbers. The third line turns the question round. In class A, 77.8 % "
            "of the marks are above 60: 14 of 18. In class C only 44.4 % are: 8 of 18. “Above” means strictly "
            "above, so a mark of exactly 60 does not count. The new table also holds an exact 95 % confidence "
            "interval for each percent. Chapter 3 explains it. It takes the 18 marks as separate, but they are 3 "
            "marks from each of 6 children, so here it may be too narrow. Three more measures live in "
            "find_summary_of. "
            "show=[\"percent at or below 70\"] gives the share of values at or below 70. "
            "show=[\"percentile rank 70\"] says what percent of values lie below 70, read off the same straight-line rule. show=[\"expectile 90\"] gives "
            "a measure like a percentile; skip it unless your field uses it."
        ),
        references=("hyndman1996", "clopper1934"),
        terms=("percentile", "quartile", "middle half"),
        further=(
            "A hundred runners finish a race. Sort their times from fastest to slowest. The time of the 90th runner "
            "is near the 90th percentile. About 90 % of the runners were as fast or faster. A percentile is a value "
            "with a given share of the values below it. Growth charts for babies use them. A baby on the 75th "
            "percentile for weight is heavier than about 75 in 100 babies of the same age.",
            "Three percentiles have names of their own. The 25th is the lower quartile. The 50th is the median. The "
            "75th is the upper quartile. The quartiles cut the sorted values into four equal parts. The middle half "
            "lies between the two quartiles. Its width is the interquartile range. Unlike the range, it ignores the "
            "most extreme quarter at each end. So one odd value hardly moves it.",
            "A percentile goes from a share to a value. The opposite question goes from a value to a share. What "
            "share of the runners finished in under an hour? The answer is a share, not a value.",
        ),
    ),
    Entry(
        keys=("table.find_percentile_of test_method=",),
        checklist=("A06",),
        title="Nine ways to find a percentile: the quantile rules",
        question="Why does another program give a slightly different percentile, and how do I get its number?",
        idea=(
            "Take the 54 marks and ask for the 90th percentile. 90 % of 54 is 48.6. So the answer lies near the "
            "49th of the 54 sorted marks, but where exactly? There is no single right answer. Statistics programs "
            "use different rules. Hyndman and Fan compared nine rules in common use, and R numbers them type 1 to "
            "type 9. Types 1 to 3 give one of the marks, or the average of two. Types 4 to 9 draw a straight line "
            "between two marks and read a point on it. They differ in where along the line they read. R, NumPy, "
            "pandas and simplydata use type 7 unless told otherwise. SPSS and Minitab use type 6. Hyndman and Fan "
            "themselves recommended type 8. With many values, the rules agree closely. With few values, and far "
            "out at the ends, they can differ. None of them is wrong. What matters is to keep to one rule, and to "
            "say which one."
        ),
        use_when=(
            "You must match a number from another program, such as SPSS or Minitab.",
            "A journal, a standard or a protocol names the rule to use.",
            "You have few values, so the rules give clearly different answers.",
            "You check a result by hand and need to know which rule was used.",
        ),
        not_when=(
            "You have no reason to change the rule. Keep the default, type 7, of table.find_percentile_of (this "
            "chapter).",
            "You want a range of likely values for the percentile of everyone. Use interval= (chapter 3).",
            "The rows have weights. Use weights= (weighted summaries, this chapter); it has a rule of its own.",
        ),
        code=("underneath:table.find_percentile_of test_method=",),
        reading=(
            "The code asks twice for the 90th percentile of all 54 marks. The first line uses the usual rule and "
            "gives 81. The second line says which rule that was: a straight line between two marks, R's type 7. "
            "The third line uses test_method=6 and gives 83.5. It names the rule twice: NumPy's name, \"weibull\", "
            "and R's number, type 6. So the two rules differ by 2.5 marks here. That is not a mistake by either "
            "one. With 54 values and a high percentile, the rules look at slightly different places among the "
            "sorted marks. Which rule should a report use? Keep the usual rule unless someone asks for another. "
            "Then write it in your methods, for example “the 90th percentile (R type 6)”. test_method= takes "
            "R's number, from 1 to 9, or NumPy's name of the rule. Both give the same answer. The same option "
            "works with for_each_group_in= for each group."
        ),
        references=("hyndman1996",),
        further=(
            "Take four sorted values: 10, 20, 30 and 40. Where is the median? No value sits in the middle. Most "
            "people say 25, halfway between 20 and 30. That is already a rule. When the answer falls between two "
            "values, read a point between them.",
            "Now ask for the 90th percentile of the four values. It lies between 30 and 40, but where? One rule says "
            "37. Another says 36. Several say 40. Each rule starts from its own idea of where each sorted value "
            "stands. Some say the smallest value stands at 0 % and the largest at 100 %. Others leave a little room "
            "beyond each end.",
            "None of them is the one true answer. With only four values, nobody can know the 90th percentile of "
            "everyone well anyway. With thousands of values, the rules give almost the same number. The differences "
            "matter only with few values, or far out at the ends. The safe habit is simple. Keep to one rule, and "
            "write down which one.",
        ),
    ),
    # ---------------------------------------------------------------- many summaries at once
    Entry(
        keys=("table.find_summary_of", "table.find_summary_of show=", "table.find_summary_of show={column: measures}",
              'table.find_summary_of show="joined text"', 'table.find_summary_of show="product"'),
        checklist=("A21",),
        title="Many summaries at once: summary tables",
        question="Can I get several summaries of a column, for each group, in one table?",
        idea=(
            "Many papers have a “Table 1”. It gives the count, the average and the standard deviation of each "
            "measure, group by group. Making it one number at a time is slow, and it is easy to get one wrong. "
            "find_summary_of makes such a table in one step. You name the column, the groups and the measures. "
            "Without show=, it gives six measures: the count, the average, the standard deviation, the smallest "
            "value, the median and the biggest value. With show=, you choose from many more: percentiles, the "
            "range, the variance, the trimmed average and the others in the next entries. The answer is a table "
            "with one line for each group. So you can save it, chart it or copy it into a report. Another way to "
            "start is describe_columns. It looks at every column of the table at once. For each column it gives "
            "its kind and its empty cells. For a column of numbers, it adds the smallest, biggest and average "
            "values. It is the quickest first look at a new table."
        ),
        use_when=(
            "You want several summaries of one or more columns in one tidy table.",
            "You want them for each group, such as each class or each month.",
            "You are making a table of the groups for a report or a paper.",
            "You open a new table and want a first look at every column (describe_columns).",
        ),
        not_when=(
            "You want one summary only. The single words, such as table.find_average_of, print a plain "
            "sentence (this chapter).",
            "You want to know whether the groups differ. Use table.compare_averages_of (chapter 4) or "
            "table.compare_each_pair_of (chapter 5).",
            "The columns hold answers on a scale. Use table.count_each(columns=, in_order=) (this chapter).",
            "The rows come from a survey with weights. Use table.use_survey_design first (chapter 15).",
        ),
        code=("help:table.find_summary_of", "help:table.describe_columns"),
        reading=(
            "The first block is the summary table of the marks for each class. Each line is one class, with the "
            "three measures asked for. Class A has the highest average, 71.83, and the smallest standard "
            "deviation, 13.74. Each class has 18 marks, so no mark is empty. The second block comes from "
            "describe_columns. Its first line gives the size: 54 rows and 6 columns. Then comes one line for each "
            "column. Three columns hold text: name, class and subject. For them it counts the different values: "
            "18 names, 3 classes and 3 subjects. Three columns hold numbers: hours, marks and height. For them it "
            "gives the smallest, the biggest and the average. No column has an empty cell. Hours run from 0.5 to "
            "9.4, so no value looks impossible. show= takes more than measures. A dict gives different measures "
            "for different columns. \"first\" and \"last\" give the first and last filled values. \"joined text\" "
            "joins the texts of a group, and \"product\" multiplies the values."
        ),
        references=("lang2015",),
        terms=("summary table",),
        further=(
            "A summary is one number that stands for many. The average, the median and the standard deviation are all"
            " summaries. Often you want several of them at once, for each group. Think of a school report on three "
            "classes. For each class it gives the number of pupils, the average mark and the spread of the marks. "
            "That is a summary table: one line for each group, one column for each summary.",
            "Medical papers nearly always show one early on. It is often called Table 1. It describes who was in the "
            "study, group by group, before any test. Readers use it to see whether the groups were alike at the "
            "start. It helps you too. It is a quick check that the data look sensible.",
            "A column of numbers and a column of text need different summaries. For numbers you give an average or a "
            "median. For text you count the different values. So a first look at a new table also names the kind of "
            "each column.",
        ),
    ),
    Entry(
        keys=("table.find_summary_of in_bins_of=", "table.find_summary_of in_bins_of= two columns",
              'table.find_summary_of show="running count"', 'table.find_summary_of show="share of values"'),
        checklist=(),
        title="Summaries in bins: counts and averages along a scale",
        question="How do the values, or their averages, change along the scale of another column?",
        idea=(
            "The children in the table \"marks\" say how many hours they studied. Do the marks go up with the "
            "hours? One way to look is to cut the hours into bins: 0 to 2 hours, 2 to 4, and so on. Then give "
            "the average mark in each bin. Each bin is a group made from a column of numbers. The counts in the "
            "bins are the numbers behind a histogram. The share of values in each bin is the count divided by all "
            "the values. The shares add up to 1, so tables of different sizes can be compared. A running count "
            "adds the counts up from the first bin on. It says how many values lie below the end of each bin. "
            "Bins of a round width, such as 2 hours, are easy to read. simplydata starts the first bin at a "
            "multiple of the width. A value on an edge goes into the bin above it. The last bin keeps its upper edge. Bins with no values are left "
            "out. Two columns can be cut at once, into bins of each pair."
        ),
        use_when=(
            "You want summaries along a scale, such as the average mark for each 2 hours of study.",
            "You want the counts or shares behind a histogram as numbers in a table.",
            "You want to know how many values lie below each step of a scale (the running count).",
            "You want bins of two columns of numbers at once.",
        ),
        not_when=(
            "The column already holds groups. Use for_each_group_in= (summary tables, this chapter).",
            "You want to see the shape of one column. A chart is quicker: chart.draw_histogram (charts of one column, "
            "this chapter).",
            "You want to know how strongly two columns of numbers go together. Use "
            "table.find_correlation_between (chapter 7).",
            "You want a line through the points rather than bins. Use table.fit_line (chapter 7).",
        ),
        code=("underneath:table.find_summary_of in_bins_of=", 'underneath:table.find_summary_of show="share of values"'),
        reading=(
            "The first block gives the average mark in each bin of hours. The bins are 2 hours wide, from 0 to "
            "10. The marks that go with under 2 hours of study have an average of 40.67. Those that go with 8 hours "
            "or more have an average of 82.5. The averages rise at every step. The method line says what happens to "
            "a "
            "value on an edge. The number under the block, 53.6 with all its decimals, is the average of the "
            "second bin. It is read from the result table with get_cell_at. The second block counts the hours in "
            "each bin: 6, 13, 8, 19 and 8. These are the bars of a histogram of hours with these bins. They add "
            "up to 54, every row. The number under it is the share of values in the fourth bin, 6 to 8 hours: 19 "
            "of 54, or 0.35. Bins only describe. A rise in the averages does not prove that study causes higher "
            "marks. Chapter 7 fits a line, and chapter 20 is about cause and effect."
        ),
        references=("sturges1926", "freedman1981"),
        terms=("bin",),
        further=(
            "Ages are numbers, but people often talk about age groups: under 20, 20 to 39, 40 to 59, and so on. "
            "Cutting a scale of numbers into such pieces is called binning. Each piece is a bin. It has a lower edge "
            "and an upper edge. Every value falls into exactly one bin. A value right on an edge needs a rule, so "
            "that it is not counted twice.",
            "Once the values are in bins, each bin is a group. You can count the values in it. Or you can give the "
            "average of another column, such as the average income of each age group. The share of a bin is its count"
            " divided by the count of all the values. All the shares add up to 1, which is 100 %. The running count "
            "adds up the counts as you go along the scale. After the bin 20 to 39, it says how many people are under "
            "40.",
            "Bins throw away some detail. Everyone aged 20 to 39 is treated alike. Narrow bins keep more detail, but "
            "each holds fewer values.",
        ),
    ),
    # ---------------------------------------------------------------- other averages and spreads
    Entry(
        keys=('table.find_summary_of show="trimmed average"', 'table.find_summary_of show="winsorised average"',
              'table.find_summary_of show="sigma-clipped average"',
              'table.find_summary_of show="average between a and b"', 'table.find_summary_of show="smallest from a"'),
        checklist=("A09", "A10"),
        title="Averages that resist extreme values: trimmed and winsorised averages",
        question="How do I get an average that a few extreme values cannot pull away?",
        idea=(
            "Ten children take a test. Nine score between 60 and 70. One scores 5, because she was ill. That one "
            "child drops the average by about 6 marks. The median does not move, but it ignores the size of every "
            "other value. A trimmed average is a middle way. Sort the values, cut a share from each end, and "
            "average the rest. A 10 % trimmed average cuts the lowest 10 % and the highest 10 %. A winsorised "
            "average does not cut. It pulls the extreme values in instead. The lowest 20 % are set to the lowest "
            "value kept, and the highest 20 % to the highest value kept. Then it takes the average. Both keep most "
            "of what the average knows, and both resist a few wild values. The more you cut, the closer you get "
            "to the median. Decide the share before you look at the data, and report it."
        ),
        use_when=(
            "A column holds numbers with a few extreme values on one or both sides.",
            "You want a summary close to the average, but not pulled by those values.",
            "You want to show that a result does not hang on a few extreme values.",
            "Odd values may be errors, but you cannot check them against their source.",
        ),
        not_when=(
            "The extreme values are errors you can find and fix. Find them with table.show_rows_with_outliers "
            "(unusual values, this chapter), and correct them.",
            "The values are lopsided by nature, such as incomes. Give the median, table.find_median_of (this "
            "chapter).",
            "You want to compare groups. That needs a test, not a summary; see table.compare_averages_of "
            "(chapter 4).",
            "You want a range of likely values for the average. Use table.find_interval_of (chapter 3).",
        ),
        code=('underneath:table.find_summary_of show="trimmed average"',
              'underneath:table.find_summary_of show="winsorised average"'),
        reading=(
            "Each block prints the usual average next to the new one. The average of all 54 marks is 64.91. The "
            "10 % trimmed average is 65.2. It leaves out the lowest and highest 10 % of the marks. The note under "
            "it says so, and names the R function that gives the same number. The winsorised average is 64.72. "
            "It pulls in the lowest and highest 20 % of the marks. The numbers under each block are the same "
            "values with all their decimals. Here all three averages lie within half a mark. So no extreme marks "
            "pull the average. That is a useful check in itself. When the averages differ a lot, look at the "
            "extreme values before you choose. simplydata has no winsorised variance yet; the appendix names a "
            "package that has one. Three relatives exist. show=[\"sigma-clipped average\"] cuts values far from "
            "the average, again and again. show=[\"average between 40 and 80\"] uses only the values in that "
            "range. show=[\"smallest from 50\"] gives the smallest value of at least 50."
        ),
        references=("wilcox2003",),
        terms=("trimmed average", "winsorised average"),
        further=(
            "Ten people sit in a room, and their average income is modest. Then a billionaire walks in. The average "
            "income jumps to many millions. Nobody got richer. A rich person just walked in. The plain average reacts"
            " to every value. A single extreme one can drag it far.",
            "A summary that a few wild values cannot drag far is called robust. The median is very robust. But it "
            "ignores the sizes of most values. Trimming is a middle way. Sort the values, drop a few at each end, and"
            " average the rest. Some sports judges work like this: they drop the highest and lowest scores and use "
            "the rest. Winsorising is a gentler cousin. It does not drop the end values. It moves them in instead. "
            "Each one is set to the most extreme value that was kept on its own side. Then all the values are "
            "averaged.",
            "Choose how much to cut before you see the data. Otherwise you could pick the cut that gives the answer "
            "you like.",
        ),
    ),
    Entry(
        keys=('table.find_summary_of show="geometric mean"', 'table.find_summary_of show="harmonic mean"',
              'table.find_summary_of show="power mean p"',
              'table.find_summary_of show="geometric standard deviation"'),
        checklist=("A07", "A08"),
        title="Averages of growth and of rates: geometric and harmonic means",
        question="What is the average of values that multiply, such as growth factors, or of rates such as speeds?",
        idea=(
            "A culture of bacteria doubles on day one and grows by half on day two. Its growth factors are 2 and "
            "1.5. The plain average is 1.75. But 1.75 times 1.75 is about 3.06, while the culture really grew 2 "
            "times 1.5, which is 3. The geometric mean fits this case. Multiply the values, then take the root: "
            "the square root for two values. For 2 and 1.5 it gives about 1.73, and 1.73 times 1.73 is 3. It is "
            "the right average for values that multiply. It also suits values that spread over many sizes, such "
            "as counts of bacteria. The harmonic mean fits rates. Drive 60 km at 60 km/h, then 60 km back at "
            "30 km/h. The average speed is 40 km/h, not 45. That is the harmonic mean of 60 and 30. Both means "
            "need numbers above zero. For the same values, the harmonic mean is never above the geometric mean, "
            "and that is never above the plain average."
        ),
        use_when=(
            "The values are growth factors, ratios or changes that build on each other.",
            "The values spread over many sizes, such as counts of bacteria or concentrations.",
            "The harmonic mean: the values are rates, such as speeds over the same distance.",
            "Every value is above zero.",
        ),
        not_when=(
            "Some values are zero or below. These means are of no use then, and simplydata leaves them empty. Use "
            "table.find_median_of (this chapter).",
            "The values add up rather than multiply, such as marks. Use table.find_average_of (this chapter).",
            "You want to compare groups on a log scale. Use table.compare_averages_of on the logs of the values "
            "(chapter 4).",
            "The rates come from different amounts of time, such as infections per patient-day. Use "
            "table.find_rate_of (chapter 6).",
        ),
        code=('underneath:table.find_summary_of show="geometric mean"',
              'underneath:table.find_summary_of show="harmonic mean"'),
        reading=(
            "Each block gives one mean of all 54 marks. The geometric mean is 63.02 and the harmonic mean is "
            "60.93. The plain average, from an earlier entry, is 64.91. So the order is as expected: harmonic "
            "below geometric below the plain average. The gaps are small because the marks do not spread over "
            "many sizes. Marks add up; they do not multiply. So for marks the plain average is the right choice. "
            "Here the two means only show how the three relate. On growth factors or counts of bacteria the gaps "
            "would be much larger. The numbers under each block have all their decimals. In a report, say which "
            "mean you used and why. Give the geometric mean with the geometric standard deviation, "
            "show=[\"geometric standard deviation\"]. It is a factor, not a distance: 2 means “within a factor of "
            "2”. For values with the usual lopsided shape of growth data, about two-thirds lie between the "
            "geometric mean divided by this factor and the geometric mean times it. show=[\"power mean 3\"] gives the whole family. Power 1 is the plain average, and power -1 the "
            "harmonic mean."
        ),
        references=("limpert2001", "ferger1931"),
        terms=("geometric mean", "harmonic mean"),
        further=(
            "Most numbers we average add up. Marks, heights and prices are like this. Some numbers multiply instead. "
            "Money in a savings account grows by a factor each year. A factor of 1.1 means 10 % more. Over two years "
            "the factors multiply, such as 1.1 times 1.2.",
            "For numbers that multiply, the fair average is the one factor that gives the same end result when used "
            "every time. That is the geometric mean. In words: multiply all the values, then take a root. For two "
            "values it is the square root, for three the cube root, and so on. Logs give another view. A log to base "
            "ten counts how many times you multiply by ten, starting from 1, to reach a number. The log of 100 is 2, "
            "and the log of 1000 is 3. Logs turn multiplying into adding. The geometric mean is the plain average of "
            "the logs, turned back into a value. Any kind of log gives the same geometric mean.",
            "Rates such as speeds need a third kind of average. Drive the same distance at two speeds. You spend more"
            " time at the slow speed, so it should count for more. The harmonic mean does exactly that. It averages "
            "one divided by each value. Then it divides one by that average. Drive 60 km at 60 km/h and 60 km at 30 "
            "km/h. The trip averages 40 km/h, not 45.",
        ),
    ),
    Entry(
        keys=('table.find_summary_of show="coefficient of variation"',
              'table.find_summary_of show="median absolute deviation"', 'table.find_summary_of show="huber scale"',
              'table.find_summary_of show="entropy"', 'table.find_summary_of show="differential entropy"'),
        checklist=("A12", "A13"),
        title="Spread in other forms: coefficient of variation and median absolute deviation",
        question="How do I compare spreads in different units, or measure a spread that extreme values cannot pull?",
        idea=(
            "Is height or weight more variable in a class? The standard deviation of height is in cm, that of "
            "weight in kg. The two numbers cannot be compared. The coefficient of variation divides the "
            "standard deviation by the average. The units cancel, so it is a plain ratio. A value of 0.1 means "
            "the values typically lie about 10 % from their average. It only makes sense for values measured from "
            "a true zero, such as weight or time. It makes no sense for temperatures in degrees Celsius. The "
            "median absolute deviation (MAD) is a spread that resists extreme values. Find the median. Find the "
            "distance of each value from it. The MAD is the median of those distances. simplydata multiplies it "
            "by 1.4826, as R does. Then, for bell-shaped values, it is close to the standard deviation. So the "
            "two can be compared. One wild value changes the standard deviation a lot, but the MAD hardly at all."
        ),
        use_when=(
            "The coefficient of variation: you compare the spread of columns in different units, or of very "
            "different sizes.",
            "It is often used for the precision of a lab method, given as a percent.",
            "The MAD: a few values are extreme, and you want a spread they cannot pull.",
            "The MAD: you want a robust rule for unusual values. Leys et al. 2013 suggest the median plus or "
            "minus 2.5 MAD; some use 3.",
        ),
        not_when=(
            "The values can be below zero or have no true zero, such as temperatures. Use "
            "table.find_standard_deviation_of (this chapter).",
            "The values are bell-shaped with no extreme ones. The standard deviation, "
            "table.find_standard_deviation_of (this chapter), then uses the data better.",
            "You want to test whether two groups differ in spread. Use table.compare_spreads_of (chapter 5).",
        ),
        code=('underneath:table.find_summary_of show="coefficient of variation"',
              'underneath:table.find_summary_of show="median absolute deviation"'),
        reading=(
            "The first block gives the coefficient of variation of all the marks: 0.23. So the marks typically "
            "lie about 23 % from their average. The second block gives the MAD: 14.83. The standard deviations "
            "of the classes were about 14, and that of all the marks is about 15. So the MAD and the standard "
            "deviation agree. That suggests the marks hold no wild values. If the two disagreed a lot, the "
            "standard deviation would be the one pulled by extreme values. The numbers under each block are the "
            "same values with all their decimals. Three more spreads live in find_summary_of. "
            "show=[\"huber scale\"] is a spread that gives values far out less weight. show=[\"entropy\"] says "
            "how evenly a total is shared out between the rows. show=[\"differential entropy\"] is a spread "
            "used in signal and coding work; it is rarely needed here. In a report, give the coefficient of variation as a percent if your field "
            "does: here 23 %."
        ),
        references=("rousseeuw1993", "leys2013", "huber1964", "shannon1948"),
        terms=("coefficient of variation", "median absolute deviation"),
        further=(
            "A spread such as the standard deviation has a unit. The spread of heights is in cm, of weights in kg. Is"
            " 7 cm more spread than 9 kg? Nobody can say. One fix is to compare each spread with its own average. A "
            "spread of 7 cm around 170 cm is small. A spread of 9 kg around 60 kg is larger, for its size. That "
            "ratio, the spread divided by the average, is the coefficient of variation. It has no unit, so any two "
            "can be compared.",
            "It needs a true zero, though. Zero kg means no weight at all. Zero degrees Celsius does not mean no "
            "heat. So the ratio means nothing for degrees Celsius.",
            "The median absolute deviation, or MAD, solves another problem. The standard deviation squares the "
            "distances. So one far-out value counts heavily. The MAD uses medians instead. First find the median of "
            "the values. Then find the distance of each value from it. The median of those distances is the MAD. "
            "simplydata then multiplies it by 1.4826. For bell-shaped values, like heights, this makes it close to "
            "the standard deviation. A bell shape is high in the middle and low at both sides. A few wild values "
            "hardly change it.",
        ),
    ),
    Entry(
        keys=('table.find_summary_of show="skewness"', 'table.find_summary_of show="kurtosis"',
              'table.find_summary_of show="central moment k"', 'table.find_summary_of show="cumulant k"',
              'table.find_summary_of show="cumulant variance k"', 'table.find_summary_of show="l-moment k"'),
        checklist=("A11",),
        title="The shape of the values: skewness and kurtosis",
        question="Are the values lopsided, and do they have long tails?",
        idea=(
            "Waiting times at a clinic are often short, but now and then very long. Drawn as a histogram, the "
            "bars pile up on the left and trail off far to the right. The values are lopsided, which textbooks "
            "call skewed. Skewness puts a number on it. It is 0 for values that are the same on both sides. It "
            "is above 0 when the long side is on the right, as for waiting times. It is below 0 when the long side "
            "is on the left, as for the marks of an easy test. Kurtosis says how heavy the far ends, the "
            "tails, are. simplydata gives the excess kurtosis: kurtosis minus 3, so that a bell shape gives 0. It is above 0 when "
            "extreme values are more common than in a bell shape, and below 0 when they are rarer. Both numbers "
            "change a lot from sample to sample when samples are small. Then a chart often tells you more. Use "
            "them to describe, and look at a chart too."
        ),
        use_when=(
            "You want to describe the shape of a column of numbers with a number.",
            "You compare shapes between groups or between studies.",
            "You report a column that is far from bell-shaped, and want to say how far.",
            "You have a fair number of values, say 50 or more.",
        ),
        not_when=(
            "You want to test whether the values could come from a bell shape. Use table.compare_shape_to "
            "(chapter 3).",
            "You want to see the shape. Draw it with chart.draw_histogram or chart.draw_qq_dots (charts of one column, this "
            "chapter).",
            "You want to choose a shape for the values, such as log-normal. Use table.fit_distribution_to "
            "(chapter 2).",
            "The values are lopsided and you need a typical value. Use table.find_median_of (this chapter).",
        ),
        code=('underneath:table.find_summary_of show="skewness"', 'underneath:table.find_summary_of show="kurtosis"'),
        reading=(
            "The first block gives the skewness of all 54 marks: -0.25. It is a little below 0. So the marks trail "
            "off slightly further on the low side. That fits the earlier entries: in classes A and B the median "
            "was above the average. The second block gives the kurtosis: -0.36. It is a little below 0, so "
            "extreme marks are slightly rarer than in a bell shape. Both values are small. With 54 marks, values "
            "this close to 0 are well within what chance gives. So the marks are close enough to a bell shape for "
            "most purposes. The numbers under each block have all their decimals. Both are the corrected forms "
            "that SAS, SPSS and the R package e1071 (type 2) give, so they match those programs. More shape "
            "measures exist. show=[\"l-skewness\"] and show=[\"l-kurtosis\"] are L-moments, which extreme values "
            "pull less. \"central moment 3\", \"cumulant 3\" and \"cumulant variance 2\" also exist. These "
            "are the parts the shape numbers are made from."
        ),
        references=("joanes1998", "hosking1990"),
        terms=("skewness", "kurtosis", "tails"),
        further=(
            "Draw the values as a histogram: bars as tall as the counts. Its shape tells a story. The heights of "
            "adults give a shape that is the same on both sides of the middle. Heights make a bell shape: high in the"
            " middle, low at both sides. Such a shape is symmetric. House prices are different. Most houses cost a "
            "moderate amount, and a few cost a great deal. The bars rise quickly on the left and trail off slowly to "
            "the right. This shape is skewed, or lopsided. The long trailing part is called a tail.",
            "Skewness is a number for lopsidedness. A symmetric shape gives zero. A long tail on the right gives a "
            "number above zero. A long tail on the left gives a number below zero.",
            "Kurtosis is about the tails, not the middle. Some shapes have heavier tails than the bell shape. Then "
            "extreme values turn up more often than a bell would suggest. Daily changes in stock prices are an "
            "example. Kurtosis is high for such shapes. simplydata gives 0 for a bell shape, and a number above 0 for"
            " heavier tails. Both numbers are easy to fool with few values. A few values can change them a lot.",
        ),
    ),
    Entry(
        keys=('table.find_median_of weights=', 'table.find_percentile_of weights=',
              'table.find_percentile_of weight_kind="analytic"'),
        checklist=("A14",),
        title="When rows count differently: weighted summaries",
        question="How do I summarise a column when some rows stand for more than others?",
        idea=(
            "In the table \"fruit\", each row is one sale. The column \"price\" is the price of one piece, and "
            "\"count\" is how many pieces were sold. A sale of 39 apples stands for 39 pieces. A plain median of "
            "the prices treats it as one. A weight says how much each row counts. There are two kinds. "
            "A frequency weight is a count: a weight of 3 makes the row count three times, as if it were written "
            "three times. A survey weight says how many people in a larger whole a row stands for. It can have "
            "decimals. simplydata calls these analytic weights, with weight_kind=\"analytic\". Stata uses "
            "\"analytic weights\" for something else: rows that are averages. simplydata gives weighted summaries "
            "with weights=. With frequency weights, it repeats the rows and uses the usual rule. So weights of 1 "
            "change nothing. For the median and percentiles the default is analytic weights. They use one rule "
            "for any weight: a step from value to value, with no line between. A real "
            "survey often has strata and clusters too: the groups the survey was sampled in. Weights alone are then not enough."
        ),
        use_when=(
            "Each row stands for several cases, such as a sale of many pieces.",
            "Rows come from a survey, and each has a weight for how many people it stands for.",
            "You want the weighted median, percentiles, average or standard deviation of a column.",
            "The weights are known and fixed before you look at the values.",
        ),
        not_when=(
            "The survey has strata or clusters as well as weights. Use table.use_survey_design (chapter 15).",
            "The weights say how precise each value is, as in a model. Use table.explain with weights= "
            "(chapter 8).",
            "Every row counts the same. Leave out weights=, as in table.find_median_of (this chapter).",
            "You combine the results of several studies, each with its own weight. Use table.combine_studies "
            "(chapter 16).",
        ),
        code=("underneath:table.find_percentile_of weights=", "underneath:table.find_median_of weights="),
        reading=(
            "The first line gives the 90th percentile of price, weighted by count: 0.44. So 90 % of the pieces of "
            "fruit sold cost 0.44 or less. The text in brackets says how. Each row counted as often as its "
            "weight, then the usual straight-line rule was used. It names the same work in R. The second line "
            "gives the weighted median price: 0.36. At most half of all pieces sold cost less than that. Both lines use "
            "weight_kind=\"frequency\", because each count is a whole number of pieces. Without weight_kind=, "
            "the median and percentiles read the weights as analytic weights. Then they use NumPy's weighted "
            "step rule, the rule "
            "of the R package survey. That rule gives a slightly different answer, even with all weights 1. So "
            "say which kind of weight you used. weights= also works on table.find_average_of and "
            "table.find_standard_deviation_of; the second reads them as frequency weights unless told. In a report write, for example, “median price per piece sold "
            "0.36 (weighted by the number of pieces)”."
        ),
        references=("hyndman1996", "lumley2004"),
        terms=("weight",),
        further=(
            "A shop sells 1 box of fruit at 5 euros and 99 boxes at 2 euros. What is the typical price of a box sold?"
            " The two prices alone suggest 3.50. But almost every box went for 2 euros. Each price should count as "
            "often as it was paid. That is a weight: a number that says how much a row counts. A weight of 99 makes "
            "the row count like 99 rows. Here the weighted average is just over 2 euros.",
            "Surveys use weights for another reason. Say a survey asks 100 people, and only 10 of them are young. But"
            " young people are a third of the country. So each young person in the survey stands for more people than"
            " an older one. A larger weight for each young answer makes up for that.",
            "Weights matter only when the rows differ in weight. If every weight is the same, the weighted average "
            "equals the plain average.",
        ),
    ),
    # ---------------------------------------------------------------- single values: z-scores and outliers
    Entry(
        keys=(),
        # AE03 (unit conversion, table.change_unit_in, a manual word) sits here, the entry on putting columns in
        # different units on one scale (review of batch B: it was on "Filling empty cells")
        checklist=("A24", "AE03"),
        title="Distance from the average in standard deviations: z-scores",
        question="How far is each value from the average, measured in standard deviations?",
        idea=(
            "Asha scored 61 in Maths and 77 in English. Which is the better result? It depends on how the other "
            "children did. If the Maths test was hard, 61 may be a good mark. A z-score puts each value on a "
            "common scale. Take the value, subtract the average, and divide by the standard deviation. A z-score "
            "of 0 is exactly average. A z-score of 1 is one standard deviation above the average, and -1 is one "
            "below. Now marks from different subjects can be compared. So can columns in different units. For "
            "bell-shaped values, z-scores beyond 2 or -2 are uncommon: about 1 value in 20. Beyond 3 or -3 they "
            "are rare. z-scores are also used before methods that need columns on the same scale. They change the "
            "scale of a column, not its shape: lopsided values stay lopsided. Sometimes you need the same unit "
            "instead, such as degrees Fahrenheit for every temperature. table.change_unit_in turns a column into "
            "another unit. A temperature reading moves its zero point "
            "too: 0 degrees Celsius is 32 degrees Fahrenheit. A difference of temperatures does not. "
            "Unit symbols keep their capitals: \"mm\" is a millimetre, but \"Mm\" is a megametre."
        ),
        use_when=(
            "You compare values from groups with different averages or spreads, such as marks in different "
            "subjects.",
            "You put columns in different units on one scale.",
            "You prepare columns for a method that needs a common scale, such as principal components (a few new columns that sum up many).",
            "You want a first, rough look at how unusual a value is.",
            "You need a column in another unit, such as km/h into m/s: use table.change_unit_in.",
        ),
        not_when=(
            "You want to find unusual values. Use table.show_rows_with_outliers (this chapter): extreme values "
            "inflate the standard deviation and so hide in z-scores.",
            "The values are lopsided. Then the same z-score means a different rarity above and below the average; "
            "use table.find_percentile_of (this chapter).",
            "You want to compare groups. Use table.compare_averages_of (chapter 4).",
        ),
        code=("help:table.add_z_score_column", "help:table.change_unit_in"),
        reading=(
            "The first line says what the new column \"marks_z\" holds. It is the distance of each mark from the "
            "average of its subject, in standard deviations. It also names the same work in SciPy and R. The "
            "table shows the first five rows. Asha's Maths mark, 61, has a z-score of -0.11: just below the Maths "
            "average. Her English mark, 77, has a z-score of 1.09: about one standard deviation above the English "
            "average. So her English mark is the better result, compared with the other children. Ben's Science "
            "mark, 98, has a z-score of 1.90. That is high, but not beyond 2. A z-score depends on the group it "
            "is taken in. Here each subject is its own group, because of for_each_group_in=\"subject\". Without "
            "it, the z-scores would use the average of all the marks. In a report, say which groups the averages "
            "came from. The second code changes two columns of the made-up table \"weather\". The temperatures go "
            "from degrees Celsius into degrees Fahrenheit: 8.3 becomes 46.94. A note says that the zero point "
            "moved too. A column of rises in temperature would only be multiplied by 1.8. The wind speeds go from "
            "km/h into m/s: 21 km/h is 5.833333333 m/s. SymPy gives the exact factor, 5/18. The table shows the "
            "first three rows in the new units."
        ),
        references=("leys2013", "thompson2008si"),
        terms=("z-score",),
        further=(
            "You are 185 cm tall, and your cousin weighs 90 kg. Who is more unusual? Height and weight are in "
            "different units. So they cannot be compared directly. But each can be compared with its own group. "
            "Suppose adults are 175 cm on average, with a standard deviation of 7 cm. Then 185 cm is 10 cm above the "
            "average. That is about one and a half standard deviations.",
            "This number is the z-score: the distance from the average, counted in standard deviations. A z-score of "
            "0 is exactly average. Plus 2 is two standard deviations above. Minus 1 is one below. Now height and "
            "weight speak the same language. If your cousin's z-score is 2, your cousin is more unusual than you.",
            "A z-score moves the zero to the average and changes the unit. It does not change the shape. Values that "
            "were lopsided stay lopsided. And a z-score depends on its group: 185 cm is ordinary among basketball "
            "players.",
            "Changing a unit is a different job. A length in miles becomes a length in kilometres when you "
            "multiply it by one number. Temperature is trickier. Zero degrees Celsius is 32 degrees Fahrenheit, so "
            "the zero moves as well. But a rise of 1 degree Celsius is a rise of 1.8 degrees Fahrenheit, with no "
            "shift.",
        ),
    ),
    Entry(
        keys=(),
        checklist=("A22", "A23"),
        title="Unusual values: the box-plot rule and outlier tests",
        question="Which values lie unusually far from the others?",
        idea=(
            "A child's height of 15 cm is surely a typing error for 150. Other odd values are real: a child in a "
            "strong class may really score 47. An outlier is a value far from the others. The usual rule is "
            "Tukey's, the rule that box plots use. Find the quartiles, and the width of the middle half between "
            "them, the IQR. A value more than 1.5 IQR below the lower quartile, or above the upper one, is "
            "flagged. The rule uses quartiles, so the outliers themselves cannot move it. For bell-shaped values "
            "it flags about 7 values in 1000. So in large tables, clean values get flagged too. A flag is a "
            "reason to look, not a reason to delete. Check the value against its source. Correct errors. Keep "
            "real values, and if needed show the results with and without them. simplydata can also run formal "
            "outlier tests in R: Grubbs, Dixon and Rosner. They assume that the other values are bell-shaped."
        ),
        use_when=(
            "You check a new table for typing errors and odd values.",
            "You look for values that may pull an average or a model.",
            "Within groups: each group has its own middle and spread, such as each class.",
            "The tests: the values are bell-shaped apart from the suspect ones, and there are few suspects.",
        ),
        not_when=(
            "You have decided to remove the flagged rows. Use table.remove_rows_with_outliers (this chapter), "
            "and report it.",
            "You want a summary that resists extreme values. Use find_summary_of(show=[\"trimmed average\"]) "
            "(this chapter).",
            "You look for rows that pull a fitted model. Use table.show_rows_that_pull_model (chapter 9).",
        ),
        code=("help:table.show_rows_with_outliers",),
        reading=(
            "The first line says the table now holds only the Maths rows: 18 of 54. The next two lines state the "
            "rule and explain IQR. Then come the fences of each class. In class A, the lower quartile is 64 and "
            "the upper is 74. So the middle half is 10 marks wide, and the fences lie 15 marks out: below 49 or "
            "above 89. One row is found. In classes B and C the fences are wider, because their marks spread "
            "more, and no row is found. The table at the end shows the flagged row: Emil, class A, Maths, 47 "
            "marks. 47 is low for class A, but nothing suggests an error. So keep it, and say in the report that "
            "it was checked. The number on the left is Emil's place in the whole table. The tests run with "
            "test_method=\"grubbs\", \"dixon\" or \"rosner\" on the same word. They need R; without it, "
            "simplydata says how to add it."
        ),
        references=("hoaglin1986", "hoaglin1987", "ich_e9"),
        terms=("outlier",),
        further=(
            "An outlier is a value that lies far from the rest. Some outliers are mistakes. An age of 250 years is "
            "surely a typing error. Others are real and important. A patient who reacts very badly to a drug is a "
            "real outlier. Such a value must not be hidden. So the first job is to find outliers. The second is to "
            "ask why they are there.",
            "How far is far? A common answer uses the quartiles. The middle half of the values lies between the lower"
            " and the upper quartile. Its width is the interquartile range, or IQR. Build a fence one and a half IQR "
            "below the lower quartile. Build another one and a half IQR above the upper quartile. Values beyond the "
            "fences are flagged. The fences come from the middle of the data. So the outliers cannot push the fences "
            "out and hide.",
            "Formal outlier tests exist too. They ask how likely so extreme a value would be if all the values came "
            "from one bell shape.",
        ),
    ),
    # ---------------------------------------------------------------- answers on a scale
    Entry(
        keys=("table.count_each columns=, in_order=", "draw_answer_bars"),
        checklist=("W06",),
        title="Answers on a scale: Likert summaries and answer bars",
        question="How do I summarise answers such as \"strongly disagree\" to \"strongly agree\"?",
        idea=(
            "A course survey asks 120 students to rate five statements. Each answer is one of five steps, from "
            "\"strongly disagree\" to \"strongly agree\". This is a Likert scale. It is tempting to code the "
            "steps 1 to 5 and take the average. But is the step from \"neutral\" to \"agree\" as big as the step "
            "from \"agree\" to \"strongly agree\"? Nobody knows. So the safe summaries use only the order of the "
            "answers. The first is the count and percent of each answer. The second is the share in the top two "
            "answers, \"agree\" or \"strongly agree\". The third is the median answer: the answer of the middle "
            "student when all are sorted. It is always a real answer. A chart of diverging bars shows all five "
            "shares at once. Disagreement goes left of a middle line and agreement goes right. \"neutral\" is "
            "split across the middle. The statements line up, so they are easy to compare."
        ),
        use_when=(
            "Columns hold answers on an ordered scale, such as a Likert item or mild, moderate and severe.",
            "You want counts, percents and the median answer for several statements at once.",
            "You want a chart that compares agreement across statements.",
            "Some answers are empty, and you want percents of the answers given.",
        ),
        not_when=(
            "You want to compare the answers of two groups, such as two programmes. Use "
            "table.compare_averages_of with based_on=\"ranks\" (chapter 4).",
            "The answers are groups with no order, such as a programme. Use table.count_each (this chapter).",
            "Several statements are added into one score. Check the score with table.find_reliability_of "
            "(chapter 13).",
            "The answers are numbers on a real scale, such as hours. Use table.find_summary_of (this chapter).",
        ),
        code=("underneath:table.count_each columns=, in_order=", "help:draw_answer_bars"),
        reading=(
            "The first line says what was counted: 5 statements on a scale of 5 steps. Each percent is out of the "
            "answers given. Then comes one line for each statement. For \"teaching\", 69.17 % of the students "
            "gave one of the top two answers, and the median answer is \"agree\". For \"pace\", only 36.75 % did, "
            "and the median is \"neutral\". \"workload\" scores lowest: 25.83 % agree, median \"disagree\". The "
            "number of answers differs, 117 or 120, because some answers are empty. The note at the end says 6 "
            "empty cells were not counted. The line before it says why no averages are given. The new table holds "
            "the count and percent of every answer, for a full report. The last line describes the answer bars of "
            "three statements. \"neutral\" is split half and half across 0. In a report, give the percent in the "
            "top two answers with the median, for example “teaching: 69 % agreed (median: agree)”."
        ),
        references=("jamieson2004", "norman2010", "heiberger2014"),
        terms=("Likert scale",),
        further=(
            "Some answers have an order but no real distance. Think of a pain scale: none, mild, moderate, severe. "
            "Severe is worse than moderate. But is the gap from mild to moderate the same as from moderate to severe?"
            " Nobody can say. Such answers are on an ordinal scale: ordered, but not measured.",
            "A Likert scale is a common case. People say how much they agree with a statement, often in five steps. "
            "Numbers such as 1 to 5 are only labels for the steps. Their average treats the gaps as equal. That may "
            "be fine, or it may mislead. Researchers still argue about it.",
            "The safe summaries use only the order. Count how many chose each step. Give the share who agree or "
            "strongly agree. Give the median: sort all the answers, and take the one in the middle. These summaries "
            "hold whatever the true gaps are.",
        ),
    ),
    # ---------------------------------------------------------------- charts
    Entry(
        keys=("draw_all_dots",),
        checklist=("A27",),
        title="Charts of one column: histogram, box plot and Q-Q plot",
        question="What does the whole set of values look like?",
        idea=(
            "Numbers like the average hide the shape of the values. Two columns can share an average and a "
            "standard deviation, but look nothing alike. A chart shows the shape. A histogram cuts the values "
            "into bins and draws a bar for each, as tall as its count. It shows where the values pile up, whether "
            "they are lopsided, and whether there are gaps or two peaks. A box plot draws the median as a line "
            "and the middle half as a box. Whiskers reach out to the last value inside the fences, and dots mark "
            "the values beyond them. Box plots side by side compare groups well. But a box hides how many values "
            "it holds. So draw every value as a dot on top. A Q-Q plot compares the values with a bell shape. "
            "Each sorted value is drawn against where it would lie if the values were bell-shaped. Bell-shaped "
            "values lie close to a straight line. Bends show lopsided values or long tails."
        ),
        use_when=(
            "Always, before any summary or test: look at the values first.",
            "The histogram: one column of numbers, with enough values to fill the bins.",
            "The box plot with all the dots: a column of numbers in several groups.",
            "The Q-Q plot: you want to judge whether the values are close to bell-shaped.",
        ),
        not_when=(
            "You want a smooth outline instead of bars. Use chart.draw_density (this chapter).",
            "You compare the whole spread of values of several groups. Use chart.draw_cumulative_share (this "
            "chapter).",
            "You want a test of the bell shape, not a picture. Use table.compare_shape_to (chapter 3).",
            "The column holds groups, not numbers. Use chart.draw_count_bars (cross tables, this chapter).",
        ),
        code=("help:draw_histogram", "help:draw_all_dots", "help:draw_qq_dots"),
        reading=(
            "This code prints nothing; it draws three charts. The histogram shows all 54 marks in 10 bins. Most "
            "marks lie between about 45 and 85, with the highest bars between 65 and 78. A few marks lie in the "
            "low 30s. The second chart has a box for each class, with every mark as a dot on top. The line in "
            "each box is the median, and the box holds the middle half. The boxes step down from class A to "
            "class C. In class B one mark, 33, lies below the whisker: an outlier by the box rule. Emil's 47 lies "
            "inside the whiskers of class A here. The previous entry flagged it among the Maths marks only. Here all "
            "three subjects share the box. The third chart is the Q-Q plot of all the marks. The dots lie close "
            "to the straight line, with small bends. That fits a skewness and a kurtosis near 0. draw_violins "
            "draws violins: a box with the outline of the values around it. In a report, show a chart of the "
            "data next to any summary."
        ),
        references=("mcgill1978", "wilk1968", "weissgerber2015", "hintze1998"),
        terms=("histogram", "box plot", "Q-Q plot"),
        further=(
            "A column of numbers is hard to take in by reading it. A picture shows its shape at a glance. A histogram"
            " is the most common picture. Cut the scale into bins of equal width. Draw a bar over each bin, as tall "
            "as the number of values in it. Tall bars show where the values crowd.",
            "A box plot is a summary drawn as a picture. A line inside a box marks the median. The box holds the "
            "middle half of the values, from the lower to the upper quartile. Lines called whiskers reach out to the "
            "furthest values inside the fences of the outlier rule. Separate dots mark the values beyond them.",
            "A Q-Q plot answers one question: are these values bell-shaped? It sorts the values. Then it sets each "
            "one against the value a perfect bell shape would put in the same place. If the values are bell-shaped, "
            "the dots follow a straight line. If they curve away, the shape differs from a bell. Q-Q stands for "
            "quantile-quantile. A quantile is the same idea as a percentile, given as a share instead of a percent.",
        ),
    ),
    Entry(
        keys=("draw_density", "draw_density y=", "draw_cumulative_share"),
        checklist=(),
        title="Smooth outlines and cumulative shares: density curves and cumulative share charts",
        question="How do I compare the shape of the values of several groups in one chart?",
        idea=(
            "Histograms of three classes on top of each other are hard to read. The bars hide each other. A "
            "density curve is a smooth outline instead. Think of each value as a small bell-shaped bump, and "
            "add all the bumps up. Where values crowd together, the curve is high. Each group's curve has an area "
            "of 1, so groups of any size can be compared. The width of the bumps is the bandwidth. A small "
            "width shows every wiggle; a large width smooths away real detail. simplydata uses Scott's rule, as "
            "seaborn and SciPy do. A cumulative share chart works differently. For each value along the "
            "bottom, it shows the share of values at or below it. The line climbs from 0 to 1. It needs no bins "
            "and no bandwidth, and every value counts. The cumulative share is what textbooks call the empirical "
            "distribution function. The median is where the line crosses 0.5. A line further right means higher "
            "values."
        ),
        use_when=(
            "You compare the shape of one column of numbers between a few groups.",
            "The density curve: each group has enough values, say 30 or more, for a smooth picture.",
            "The cumulative share: groups of any size, even small, and you want to read off shares and medians.",
            "You want to see whether one group is shifted up or down from another.",
        ),
        not_when=(
            "You have few values. A density curve then shows bumps that are not real. Use chart.draw_all_dots (charts "
            "of one column, this chapter).",
            "The values cannot go below a limit, such as 0. The curve may spill past it; chart.draw_histogram (this "
            "chapter) does not.",
            "You want to test whether two groups have the same shape. Use table.compare_shapes_of (chapter 4).",
        ),
        code=("help:draw_density", "help:draw_cumulative_share"),
        reading=(
            "This code draws two charts and prints nothing. The first has one density curve for each class. The "
            "curve of class A lies furthest right, so its marks are highest. Class C lies furthest left, and its "
            "curve is the flattest. The curves overlap a lot: many children in class C score more than many "
            "in class A. The curves run past the lowest and highest marks, even above 100. That is how density "
            "curves work; no child scored there. The second chart has one cumulative share line for each class. "
            "Read across at 0.5 to find the median of each class. Read up from 60 marks to find the share of "
            "each class at or below 60: about 0.56 in class C, 0.39 in B and 0.22 in A. Class C's line rises "
            "first, so more of its marks are low. Both charts put the classes in the order of their averages. "
            "draw_density(x=, y=) draws the density of two columns at once, as contour lines."
        ),
        references=("scott1992", "silverman1986"),
        terms=("density curve", "bandwidth", "cumulative share"),
        further=(
            "A histogram depends on where you cut the bins. Move the cuts a little, and the bars can change shape. A "
            "density curve avoids the cuts. Picture each value as a small bump, shaped like a bell. Stack all the "
            "bumps on one line. Where many values sit close together, the bumps pile up high. The outline of all the "
            "bumps is the density curve. The bump is called the kernel. The width of each bump is the bandwidth. Wide"
            " bumps blur into one smooth hill. Narrow bumps leave a spike for each value. The area under the whole "
            "curve is 1, which stands for all the values.",
            "A cumulative share chart works another way. Walk along the scale from the lowest value. At each point, "
            "ask what share of the values you have passed. The line starts at 0 and climbs to 1. It climbs fast where"
            " values crowd, and slowly where they are sparse. It needs no bins and no bandwidth. Every value lifts "
            "the line by the same small amount.",
        ),
    ),
    Entry(
        keys=("draw_side_histograms", "draw_side_histograms drawn_as=", "sdata.draw_all_pairs"),
        checklist=(),
        title="Two columns at once: side histograms and the pairs chart",
        question="How do I see the shape of two columns, and how they go together, in one chart?",
        idea=(
            "Do children who study more get higher marks? A dot chart answers that: one dot for each row, hours "
            "along the bottom, marks up the side. But the dots alone hide the shape of each column. Do most "
            "children study 6 hours, or 3? Side histograms add a small histogram of each column along the edges "
            "of the dot chart. Hours go along the top, marks along the right. Now one chart shows each column and "
            "the two together. With more columns of numbers, look at every pair at once. The pairs chart draws "
            "a grid with one small dot chart for each pair of columns. On the diagonal, where a column meets "
            "itself, it draws that column's own shape. It is a quick map of a new table. It shows which columns "
            "go together, which are lopsided, and which hold odd values. It also shows rows that repeat, such as "
            "one child measured three times."
        ),
        use_when=(
            "Two columns of numbers, and you want their shapes and how they relate in one picture.",
            "A new table with several columns of numbers: the pairs chart gives a first map.",
            "You want to spot pairs of columns that move together before you fit a line.",
            "You colour the dots by a group, such as a class.",
        ),
        not_when=(
            "You want a number for how strongly two columns go together. Use table.find_correlation_between "
            "(chapter 7).",
            "You want a line through the dots. Use chart.fit_line (chapter 7).",
            "You have many columns, say more than 8. The grid gets too small; choose columns, or use "
            "table.add_principal_components (chapter 17).",
            "You want the shape of one column only. Use chart.draw_histogram (charts of one column, this chapter).",
        ),
        code=("help:draw_side_histograms", "help:sdata.draw_all_pairs"),
        reading=(
            "This code draws two charts and prints nothing. The first is a dot chart of marks against hours, with "
            "a histogram along each edge. The dots rise from left to right: children who studied longer tend to "
            "have higher marks. The bins of an earlier entry showed the same rise. The histogram along the top "
            "peaks at about 6 to 7 hours. The one on the right peaks at marks of about 70 to 80. The second chart "
            "is the pairs chart of the table \"marks\", coloured by class. It has a line and a column for each "
            "column of numbers: hours, marks and height. Each small chart off the diagonal is one pair. Hours and "
            "marks rise together. Height goes with neither. On the diagonal, each class has a density curve. The "
            "curve of height in class B has a sharp peak. That is because each child has three rows with the same "
            "height. drawn_as=\"density\" draws density curves along the edges instead of histograms."
        ),
        references=("sturges1926", "freedman1981", "scott1992"),
        terms=("side histograms", "pairs chart"),
        further=(
            "A dot chart, also called a scatter plot, shows two columns at once. Each row becomes one dot. Its place "
            "across the page is its value in one column. Its height is its value in the other. Think of hours of "
            "sleep across and mood up the side. If the dots rise from left to right, the two go up together. If they "
            "fall, one goes down as the other goes up. A shapeless cloud means no clear link.",
            "A dot chart shows how two columns relate. It hides how each column is spread on its own. Side histograms"
            " add that. Each edge of the chart gets a small histogram of its column. So you see each column alone, "
            "and the two together.",
            "A pairs chart goes further. It makes a small dot chart for each pair of columns, laid out in a grid. "
            "With four columns in the table, the grid has four by four small charts. Across and down, the grid lists "
            "the same four columns in the same order. The squares on the diagonal show each column alone.",
        ),
    ),
    Entry(
        keys=("show=", "error=", "draw_error_bars", "draw_error_bars column=", "draw_error_bars column_x=",
              "draw_error_bars column_z=", "draw_error_bars drawn_as=", "draw_error_bars every=",
              "draw_error_bars with_arrow="),
        checklist=(),
        title="Bars of a summary with error bars: bar charts and error bars",
        question="How do I draw a summary of each group, with bars that show the spread?",
        idea=(
            "A bar chart of the average mark of each class is common. But a bar shows only one number. It hides "
            "how many values there are and how far they spread. So people add error bars: a line above and "
            "below the top of each bar. The trouble is that error bars can mean different things. They can show "
            "the standard deviation, which describes how far the values spread. They can show how sure we are of "
            "each average, which shrinks as groups get bigger (chapter 3). Or they can show a confidence "
            "interval. The same picture then means very different things. A study of published researchers found "
            "that many misjudge what error bars show, and mix up the kinds. So simplydata has no default kind on "
            "bars. You must "
            "name one, and it prints the kind for the caption. show= chooses what the bar stands for, such as the "
            "median or the total. Better still, draw every value as a dot with draw_all_dots."
        ),
        use_when=(
            "You show a summary of each group, such as an average, with its spread or its precision.",
            "You draw lines through the averages of groups, such as marks across subjects.",
            "You have error sizes of your own in a column, such as limits from a lab.",
            "A journal asks for bars of averages; say in the caption which error bars you drew.",
        ),
        not_when=(
            "The groups are small. Show every value instead: chart.draw_all_dots (charts of one column, this chapter).",
            "You want to compare the averages with a test. Use table.compare_averages_of (chapter 4).",
            "You want the interval as numbers. Use table.find_interval_of (chapter 3).",
            "The values are lopsided. An average with even bars misleads; use chart.draw_boxes (charts of one column, "
            "this chapter).",
        ),
        code=("help:error=", "help:draw_error_bars"),
        reading=(
            "The first chart has one bar for each class, as tall as its average mark. The first printed line says "
            "what the error bars show: the standard deviation of the marks. The note says each bar is the average "
            "of 18 rows, and that show= changes what a bar stands for. The second chart draws a line for each "
            "class across the three subjects, with error bars at each point. Its printed line says these bars "
            "show how sure we are about each average. They are shorter than the bars of the first chart. The "
            "uncertainty of an average shrinks as the number of values grows. Copy the printed line into the "
            "caption. Without it, a reader cannot tell the two kinds apart. draw_error_bars can also take the "
            "sizes from your own columns: column= for bars up and down, column_x= along the bottom, and "
            "column_z= on 3-D charts. drawn_as=\"rectangles\" draws boxes, every= puts a bar on every n-th "
            "point, and with_arrow= marks a value that is only a limit."
        ),
        references=("cumming2007", "belia2005", "weissgerber2015"),
        terms=("error bar",),
        further=(
            "An error bar is a line drawn above and below a point, or the top of a bar. It shows spread or "
            "uncertainty. The trouble is that it can mean three different things.",
            "First, it can show the standard deviation. That describes how much the single values vary. It stays "
            "about the same however many values you collect. Second, it can show the standard error. That is how much"
            " the average itself would wobble if you repeated the study. It shrinks as you collect more values. With "
            "100 values it is a tenth of the standard deviation. Third, it can show a confidence interval: a range of"
            " likely values for the true average. The true average is the average of everyone, not just your sample. "
            "Your sample is the values you happen to have. For large groups, a 95 % interval reaches about two "
            "standard errors on each side.",
            "So the same chart can carry bars of very different lengths. A reader cannot tell which kind they are "
            "unless you say. That is why a caption must always name the kind of error bar.",
        ),
    ),
    # ---------------------------------------------------------------- empty cells
    Entry(
        keys=("table.count_empty_cells_in", "table.count_empty_cells_in columns=",
              'table.count_empty_cells_in show="patterns"', "table.show_rows_with_empty_cells_in"),
        checklist=("X01", "X06"),
        title="Finding empty cells: counts, patterns and a map",
        question="Which cells of my table are empty, and are they empty together?",
        idea=(
            "A shop writes down its sales every day. On some days the till broke, so the sales cell is empty. On "
            "others nobody counted the customers. An empty cell is what textbooks call a missing value. Every "
            "real table has some. Before any summary, count them, column by column. Then look at the rows that "
            "have them. Are they spread at random? Or do they all come from one shop, one month, one kind of "
            "person? That matters. If the rows with empty cells differ from the others, leaving them out changes "
            "the answer. A pattern of empty cells is a set of columns that are empty together in one row. A "
            "table of patterns shows whether cells go empty one at a time or in blocks. A map of empty cells "
            "draws the whole table, with each empty cell marked. simplydata counts a cell of only spaces as empty "
            "too, because a spreadsheet shows it as empty."
        ),
        use_when=(
            "Always, as the first check of a new table.",
            "Before you remove or fill empty cells: to see how many there are, and where.",
            "Several columns have empty cells, and you want to know whether they are empty together.",
            "You report your data: say how many values each column lacks.",
        ),
        not_when=(
            "You want to remove the rows with empty cells. Use table.remove_rows_with_empty_cells_in (this "
            "chapter).",
            "You want to fill the empty cells. Use table.fill_empty_cells_in (this chapter).",
            "You fit a model and want to keep the rows. Use empty_cells=\"multiple imputation\" on table.explain "
            "(chapter 8).",
        ),
        code=("help:table.count_empty_cells_in", 'underneath:table.count_empty_cells_in show="patterns"',
              "help:draw_map_of_empty_cells"),
        reading=(
            "The first block counts the empty cells of each column of the table \"shop\". Date and shop are "
            "complete. Sales has 10 empty cells and customers 5: 15 in all. The second block looks at patterns. "
            "It finds 3 patterns in 180 rows, and 165 rows have no empty cell. So 15 rows have a gap. With 15 "
            "empty cells in 15 rows, no row lacks both sales and customers. The counts follow, then a line on why "
            "it matters. It points to multiple imputation, which keeps the rows in a model. The new table holds "
            "one line for each pattern, with its count. The chart draws the map: one line for each row, the "
            "empty cells in a strong colour, with their count under each column. On the map you can see whether "
            "gaps bunch together in time. table.show_rows_with_empty_cells_in lists the rows with a gap. "
            "columns= limits the count to the columns you name. In a report, give the empty cells of each column "
            "you use."
        ),
        references=("vanbuuren2011", "schafer2002"),
        terms=("empty cell", "pattern of empty cells"),
        further=(
            "Real data have holes. A patient skips a visit. A sensor runs out of battery. Someone leaves a question "
            "blank. Each hole is an empty cell, or in textbook words, a missing value.",
            "Holes matter for two reasons. The first is plain: fewer values mean less information. The second is "
            "subtle. The holes may not fall at random. Suppose people with high incomes skip the income question more"
            " often. Then the incomes you see are lower, on average, than the true ones. Any summary of them is "
            "biased: wrong in one direction.",
            "Textbooks sort holes by why they happen. Some are missing completely at random, as if by a coin toss. "
            "Some depend on things you can see, such as age. Some depend on the missing value itself, like the high "
            "incomes. The last kind is the hardest to deal with. You can rarely prove which kind you have. But where "
            "the holes fall gives strong hints. That is why the first step is always to count them and chart where "
            "they fall.",
        ),
    ),
    Entry(
        keys=("table.remove_rows_with_empty_cells_in", "table.remove_rows_that_are_all_empty",
              "table.remove_columns_that_are_all_empty"),
        checklist=("X02",),
        title="Leaving out rows with empty cells: complete cases",
        question="Can I just leave out the rows with empty cells?",
        idea=(
            "The simplest way to deal with empty cells is to leave those rows out. Only the full rows, the "
            "complete cases, are used. Most programs do this by themselves, often without saying so. simplydata "
            "says how many rows it left out. Leaving rows out is fine when only a few have gaps, and when the "
            "gaps came by chance. A till that broke on random days is such a case. It is not fine when the rows "
            "with gaps differ. Suppose the sickest patients miss a follow-up visit. Then the complete rows look "
            "healthier than the patients really are, and the answer is biased. Leaving rows out also wastes the "
            "filled cells in those rows. A second, simpler job is tidying. Spreadsheet exports often hold rows or "
            "columns that are empty from end to end. They hold no information. Removing them changes no result, "
            "and it makes the counts honest."
        ),
        use_when=(
            "Few rows have empty cells, say under 5 %, and the gaps have nothing to do with the values.",
            "You need the complete rows of a few columns for one piece of work.",
            "A row or a column is empty from end to end, such as a blank line in a spreadsheet export.",
            "You report how many rows were left out, and why.",
        ),
        not_when=(
            "Many rows have empty cells, or the gaps depend on the values. Use empty_cells=\"multiple "
            "imputation\" on table.explain (chapter 8).",
            "You want to keep the rows and fill a few gaps in a series over time. Use table.fill_empty_cells_in "
            "(this chapter).",
            "You have not looked at the empty cells yet. First use table.count_empty_cells_in (this chapter).",
        ),
        code=("help:table.remove_rows_with_empty_cells_in", "help:table.remove_rows_that_are_all_empty"),
        reading=(
            "The first line says 10 of the 180 rows of \"shop\" had an empty sales cell and were removed. 170 rows "
            "are left. It also says how to take the step back: table.undo(). The table printed below shows the "
            "first 10 rows that remain. Row 8 has an empty customers cell, shown as NaN. It stays, because only "
            "sales was checked. The next part uses the table \"fjord_lab\", a messy lab export. It has 244 rows. "
            "Two rows are empty from end to end, and remove_rows_that_are_all_empty takes them out: 242 are left. "
            "The count of empty cells follows. The column ct has 54 empty cells: samples where nothing was found. "
            "The column checked_by is empty in all 242 rows, because nobody filled it in. "
            "table.remove_columns_that_are_all_empty removes such a column. In a report, say how many rows were "
            "left out and why. For example: “10 days without a sales record were left out (the till broke)”."
        ),
        references=("schafer2002",),
        terms=("complete case",),
        further=(
            "The quickest way to deal with holes is to drop every row that has one in the columns you need. The rows "
            "left are the complete cases: rows with nothing missing. Most programs do this quietly.",
            "It is safest when the holes have nothing to do with the values. A machine that broke on random days is "
            "such a case. The rows left are then a smaller but fair sample of the whole.",
            "When the holes are linked to the values, dropping rows misleads. Imagine a weight-loss study. People who"
            " fail to lose weight may stop coming. Drop them, and the treatment looks better than it is. Dropping "
            "rows also wastes data. A row with one empty cell may hold ten good ones. If many columns each have a few"
            " holes, a large part of the table can be lost. So always say how many rows you dropped, and why you "
            "think the holes are there.",
        ),
    ),
    Entry(
        keys=("table.fill_empty_cells_in", 'table.fill_empty_cells_in with_the="value above"',
              "table.fill_empty_cells_from", "table.add_is_empty_column"),
        checklist=("X03",),
        title="Filling empty cells: one value for each gap",
        question="How do I fill an empty cell with a sensible value?",
        idea=(
            "Sometimes a gap needs a value. A daily series of sales with one day missing is easier to chart and "
            "to smooth when that day has a value. Filling puts one value into each empty cell. The value can be "
            "the average or the median of the column. It can be the value above: the last known value carries "
            "on. It can lie on a straight line between the neighbours before and after. Choose the rule that fits "
            "how the values behave. For a series over time, the line between neighbours is often sensible. In "
            "each case one value stands in for an unknown one. This filling with one value is what textbooks call "
            "single imputation. It makes the column look more certain than it is. The filled values have no "
            "scatter of their own, so the spread shrinks, and later tests are too sure. So simplydata never fills "
            "by itself: you choose the rule, and it says how many cells it filled."
        ),
        use_when=(
            "A few cells are empty in a series over time, and a chart or a smoother needs a full series.",
            "The rule fits the data, such as the value above for a reading that stays the same until it changes.",
            "Another table holds the right values for the gaps (fill_empty_cells_from).",
            "You mark which cells were filled, so that the report can say so (add_is_empty_column).",
        ),
        not_when=(
            "You fit a model or run a test on the filled column. The answer will be too sure; use "
            "empty_cells=\"multiple imputation\" on table.explain (chapter 8).",
            "Many cells are empty. Look at them first with table.count_empty_cells_in (this chapter).",
            "Whole rows of a series are missing, not single cells. Add the rows first with "
            "table.add_missing_dates, then fill as in this chapter.",
        ),
        code=("help:table.fill_empty_cells_in",),
        reading=(
            "The first line fills the 5 empty customers cells with the median, 65. The second fills sales on a "
            "line between neighbours, in order of date, for each shop on its own. It fills 8 cells. The note says "
            "2 stayed empty: they sit at the start or the end of a shop's series. A line needs a neighbour on "
            "both sides. The count confirms it: 2 cells are left. Then two undo steps take both fillings back. "
            "The last filling uses the value above, within each shop. It fills the 5 customers cells, and sales "
            "keeps its 10 gaps. Which rule is right? Customers jump from day to day, so the median of all days is "
            "a plain guess. For sales, the line between neighbours keeps the local level. add_is_empty_column "
            "marks the cells before you fill them. fill_empty_cells_from fills gaps from another table, matched "
            "by a key column, and never changes a filled cell. In a report, say how many cells were filled and "
            "by which rule."
        ),
        references=("schafer2002", "vanbuuren2011"),
        terms=("filling",),
        further=(
            "Filling an empty cell means writing in a guess. The guess can come from the column, such as its average "
            "or its median. It can come from the row above, if the value tends to stay the same. In a series over "
            "time, it can lie on a straight line between the days before and after. A filled table is easier to chart"
            " and to work with.",
            "But a guess is not a measurement. A filled value is too tidy. It sits right at the middle, or on a neat "
            "line. Real values would have scattered around it. So a filled column looks less spread out than it "
            "really is. Filling with the average also weakens the links between columns, which textbooks call "
            "correlations. Tests built on it act more sure than they should. Textbooks call this single imputation: "
            "one guess for each hole.",
            "A better method makes several sets of guesses, each with some natural scatter. It analyses each set, "
            "then combines the answers. That is multiple imputation, and chapter 8 uses it. Single imputation is "
            "usually acceptable for charts, and when only a few cells are empty.",
        ),
    ),
]
