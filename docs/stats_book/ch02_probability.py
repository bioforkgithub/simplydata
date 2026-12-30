"""Chapter 2 of "Statistics with simplydata": probability and distributions.

One Entry per method (docs/stats_book/plan.py says what an entry holds). The code of each entry is taken by key from
an example that a test already runs; the text is written for this book (CC BY 4.0, docs/stats_book/LICENSE).
"""

from __future__ import annotations

from stats_book.plan import Entry

ENTRIES = [
    # ---------------------------------------------------------------- book gaps: S1, S4 (one from each) and S2
    Entry(
        keys=("draw_shared_circles",),
        checklist=("AE01", "AE02"),
        title="Chances from a list of every outcome: sample spaces and Venn diagrams",
        question="How likely is a result, when you can list every outcome and each is equally likely?",
        idea=(
            "A chance says how likely something is. It runs from 0 % (practically never) to 100 % (practically "
            "always). Throw two dice. What is the chance that they add up to 7? Start by listing every way the "
            "dice can land. The first die shows 1 to 6, and so does the second. Each face of the first goes with "
            "each face of the second. That makes 6 times 6, or 36 outcomes. sdata.list_ways_to_choose("
            "one_from_each=) makes such a list, with SymPy underneath. Textbooks call such a list of every outcome "
            "the sample space. With fair dice, the 36 outcomes are equally likely. So the chance of a result is "
            "the share of the outcomes that give it. Six outcomes add up to 7, so the chance is 6 in 36. Results "
            "can be joined. \"7 or 11\" counts the outcomes that give either total. They cannot both happen in "
            "one throw, so their chances simply add. Call two results A and B. \"A and B\" counts only the "
            "outcomes that give both. A Venn diagram draws such sets as circles. The overlap holds what both "
            "share. draw_shared_circles draws the same idea for your data: the values that groups share."
        ),
        use_when=(
            "You can list every outcome, and each is equally likely, as with fair dice, coins or cards.",
            "You want the chance of a result that several outcomes give, such as a total of 7.",
            "You want to see which values two or three groups share, as circles that overlap.",
        ),
        not_when=(
            "You want a count whose values are not equally likely, such as the number of heads in 10 throws. Use "
            "sdata.distribution (this chapter).",
            "The list would be too long: simplydata lists up to 100,000 outcomes. Simulate the throws with "
            "dist.make_random_numbers instead (this chapter).",
            "Your rows are a sample, not every outcome. Their percent is then an estimate; read it with the "
            "interval of table.find_percent_of_rows_where (chapter 1).",
            "You have more than three groups. draw_shared_circles takes two or three; count each group's values "
            "with table.count_different_values_in (chapter 1).",
        ),
        code=("case:sdata.list_ways_to_choose|two dice: a total of 7 in 6 of the 36 outcomes, and 7 or 11 in 8",
              "help:draw_shared_circles"),
        reading=(
            "The first line says the list has 36 rows: one face from each die. The next line adds the column "
            "\"total\". The third line gives 16.7 % for a total of 7: 6 of the 36 rows. That is the chance, one in "
            "six. The line also gives a 95 % interval. Ignore it here. It treats the rows as a sample, but these "
            "36 rows are every outcome. The fourth line gives 22.2 % for 7 or 11: 8 of 36. A total of 11 comes "
            "from 5 and 6, or from 6 and 5. So 6 rows and 2 rows make 8. The next line shows both percents with "
            "all their digits. The second code keeps Monday, Tuesday and Friday of the made-up table \"fruit\". "
            "It draws one circle for each day, holding the kinds of fruit sold that day. The 2 in the middle are "
            "apple and banana: all three days sold them. The 1 in Monday's circle alone is pear. The circles need "
            "an extra package: pip install \"simplydata[venn]\". In a report, write: \"With two fair dice, a total "
            "of 7 has a chance of 6 in 36 (16.7 %).\""
        ),
        references=("meurer2017", "venn1880"),
        terms=("list of every outcome", "Venn diagram"),
        further=(
            "A chance is a number for how likely something is, from 0 % to 100 %. Some chances can be worked out "
            "by counting. Think of a fair coin. It has two sides, and neither is "
            "more likely. So heads has a chance of 1 in 2.",
            "Two dice work the same way, with more outcomes. Write down every pair of faces: 1 and 1, 1 and 2, up "
            "to 6 and 6. There are 36 pairs, and with fair dice each is as likely as any other. To find a chance, "
            "count the pairs that give the result, and divide by 36.",
            "This only works when every outcome is equally likely. A total of 7 is far more likely than a total of "
            "2. Six pairs give 7, but only one pair gives 2. That is why you count pairs, not totals.",
            "Sets of outcomes can overlap. Picture two circles on paper. One holds the throws whose total is even. "
            "The other holds the throws with a 6 on the first die. Throws in both circles are even and have a 6. "
            "Throws in either circle are even, or have a 6, or both.",
        ),
    ),
    # ---------------------------------------------------------------- book gaps, batch D: S4 (the power set) and S7
    Entry(
        keys=(),
        checklist=("AE04",),
        title="Every group you could pick: the power set",
        question="How many different groups can I make from a few things, counting none of them and all of them?",
        idea=(
            "A pizza place offers three toppings: cheese, ham and olives. You may take any of them, or none. How "
            "many different pizzas can you order? Each topping is either on or off. That makes 2 choices for "
            "cheese, times 2 for ham, times 2 for olives. So there are 8 pizzas. With 10 toppings there are ten 2s "
            "multiplied together: 1,024. A group taken from a set of things is a subset. It can hold "
            "none of them, some of them or all of them. The list of every subset is what textbooks call the power "
            "set. sdata.list_ways_to_choose(\"all sizes\", out_of=[...]) makes this list, with SymPy underneath. "
            "The rows come in order of size. The empty group comes first, then each single thing, then the pairs, "
            "and so on. sdata.count_ways_to_choose(\"all sizes\", out_of=n) only counts them. The count doubles "
            "with each new thing, so it grows fast. simplydata lists all the groups of up to 15 things. With 16 "
            "things the table would hold over a million cells, so it stops. A count with more than 4,000 digits is "
            "given as its number of digits. This links to chances. A result such as \"a total of 7\" is a subset "
            "of the list of every outcome (entry 1)."
        ),
        use_when=(
            "You want every group that can be made from a few things, from none of them to all of them.",
            "You want to count such groups, for any number of things.",
            "You want every result you could ask about in a small chance experiment, as sets of its outcomes.",
        ),
        not_when=(
            "You want groups of one size only, such as every pair. Give how_many= a number in "
            "sdata.list_ways_to_choose (this chapter).",
            "You want one thing from each of several lists, such as a size and a colour. Use one_from_each= in "
            "sdata.list_ways_to_choose (this chapter).",
            "The order matters, as with first, second and third place. A subset has no order, so this chapter's "
            "list does not fit; sdata.count_ways_to_order counts them.",
            "There are more than 15 things. The table would be too big; count the groups with "
            "sdata.count_ways_to_choose instead (this chapter).",
        ),
        code=("case:sdata.list_ways_to_choose|toppings: every choice of none, some or all of 3 toppings (8 ways), "
              "and the count for 10 toppings (1024)",),
        reading=(
            "The first line says there are 8 ways to choose some of the 3 toppings. It counts every size, from "
            "none to all 3. The order of the toppings does not matter. It also names the SymPy functions "
            "underneath. The table lists the 8 ways, one in each row. Row 0 is empty: the plain pizza. Rows 1 to "
            "3 hold one topping each. Rows 4 to 6 hold the pairs, and row 7 holds all three. An empty cell, shown "
            "as NaN, means no further topping. Within each size, the rows keep the order of the list you gave. "
            "The next line counts the ways for 10 toppings: 1,024. The last line comes from count_rows: 8 rows. Say you "
            "toss a fair coin for each topping, to put it on or leave it off. Then every pizza is equally likely, "
            "and each has a chance of 1 in 8. In a report, write: \"Three toppings give 8 possible pizzas, the "
            "plain one included.\""
        ),
        references=("kirk2023", "meurer2017"),
        terms=("subset", "list of every subset"),
        further=(
            "A set is a collection of things, such as the toppings on a menu. A subset is some of them. It may "
            "hold none of them, one of them, or all of them.",
            "To count the subsets, go through the things one by one. Each one is either in or out. That gives two "
            "choices for the first, two for the second, and so on. Three things give two times two times two. "
            "That is eight.",
            "Each new thing doubles the count. Ten things give over a thousand subsets. Twenty give over a "
            "million. So a list of every subset soon becomes too long to print.",
            "Two subsets are easy to forget. One is the empty one, with nothing in it. The other is the whole set. "
            "Both of them count.",
        ),
    ),
    Entry(
        keys=(),
        checklist=("AE07",),
        title="How long a curved line is: the length of a curve",
        question="How long is the curve that a formula draws between two points?",
        idea=(
            "Draw the curve y = x**2 (x times x; Python writes powers with **) from x = 0 to x = 1. How long is "
            "it, if you laid a string along it? A straight line between the two ends is about 1.414 long. "
            "The curve bends, so it is longer. To measure it, cut the curve into many tiny pieces. Each piece is almost straight. Its length comes from its "
            "step across and its step up, as for the long side of a right-angled triangle. Add up all the "
            "pieces, and let them get ever smaller. This sum gives the length of a curve, which textbooks call the "
            "arc length. Make the formula with sdata.formula(\"x**2\"). Its find_length_of_curve(between=[a, b]) "
            "works out the length. The formula may use one letter only. SymPy does the adding up. It gives the "
            "exact answer, and the same answer as a decimal. For many curves, such as y = sin(x), no exact formula "
            "with roots and logs gives the length. simplydata then stops. It gives the sdata.find_area_under call "
            "(the manual) that adds up the same pieces as a decimal. The curve must be one smooth piece between "
            "the two ends. A break, a sharp corner, or a stretch with no value, such as the square root of a "
            "negative number, stops it, with advice. A length is not a chance. It sits here with the other maths basics of this chapter."
        ),
        use_when=(
            "You have a formula y = f(x), and want the length of its curve between two values of x.",
            "You want the exact length, with square roots and logs, when there is one.",
            "The curve is one smooth piece between the two ends, with no breaks or sharp corners.",
        ),
        not_when=(
            "You want the area under a curve. Use sdata.find_area_under (the manual); for a chance from a density "
            "curve, use dist.find_chance_that_value (this chapter).",
            "The curve has a sharp corner between the ends. simplydata stops and names the smooth pieces; measure "
            "each with its own between= and add the lengths (this chapter).",
            "You want how far apart the values of two groups are. Use table.compare_distributions_for with "
            "show=\"wasserstein distance\" (this chapter).",
        ),
        code=("help:f.find_length_of_curve",),
        reading=(
            "The first line names the formula, x**2, and its one letter, x. The second line gives the length of "
            "the curve from x = 0 to x = 1. The exact answer is asinh(2)/4 + sqrt(5)/2. Like sqrt, asinh is a "
            "function on a scientific calculator. As a decimal, the length is about 1.47894. So the curve is "
            "about 1.479 long. The straight line between the same ends is about 1.414 long. So the bend adds "
            "about 0.065. The line also names the SymPy call underneath: line_integrate of 1 along the curve. The "
            "length is in the units of x and y, so both must be in the same unit. If x is in metres and y in "
            "seconds, a length has no meaning. In a report, write: \"The curve y = x squared, from x "
            "= 0 to 1, is 1.479 long.\""
        ),
        references=("strang2016", "meurer2017"),
        terms=("length of a curve",),
        further=(
            "Lay a piece of string along a curved road on a map. Then pull the string straight and measure it. "
            "That is the length of the road.",
            "A computer cannot lay string. So it cuts the curve into many short pieces. Each short piece is almost "
            "a straight line. Its length is easy to find from how far it goes across and how far it goes up.",
            "Add up the lengths of all the pieces. Then cut the curve into still shorter pieces, and add them up "
            "again. The total settles down to one number. That number is the length of the curve.",
            "A straight line is the shortest way between two points. So a curve between the same two points is "
            "always at least as long as the straight line.",
        ),
    ),
    # ---------------------------------------------------------------- a distribution and what it tells you
    Entry(
        keys=("sdata.distribution", "dist.find_chance_that_value", "dist.find_density_at", "dist.draw_chart"),
        checklist=("AB01",),
        title="Chances from a distribution: probability distributions",
        question="If values follow a known shape, how likely is a value in a given stretch?",
        idea=(
            "Throw a fair die. Each side comes up about one time in six. Now think of the heights of adults, or "
            "the marks in a large test. Most values sit near the middle, and fewer lie further out. A distribution "
            "is a rule that says how likely each value is. A chance runs from 0 % (practically never) to 100 % "
            "(practically always). A "
            "chance is what textbooks call a probability. Some distributions are for counts, such as the number "
            "of heads in 10 throws of a coin. Each count then has a chance of its own. Other distributions are for "
            "measured numbers, such as a weight. There, one exact value has no chance of its own. You ask for a "
            "stretch of values instead, such as \"between 40 and 60\". The chance of a stretch is the area under "
            "the curve above it. The height of the curve is the density. It shows where values crowd, but it is "
            "not a chance. A distribution comes from a family, such as the normal family: the bell shape. A few "
            "numbers, the parameters, pick one member. For the normal family they are the average and the "
            "standard deviation."
        ),
        use_when=(
            "You know, or assume, the shape of the values, and want the chance of a value in a stretch.",
            "You want the chance of a count, such as 3 heads or fewer in 10 throws.",
            "You want a picture of a distribution, to see its shape before you use it.",
            "You teach or learn how a distribution behaves when its parameters change.",
        ),
        not_when=(
            "You want the share of your own rows in a stretch, not a chance from a shape. Use "
            "table.find_percent_of_rows_where (chapter 1).",
            "You do not know the parameters, but you have data. Fit them first with table.fit_distribution_to "
            "(this chapter).",
            "You want to test whether your values follow the shape. Use table.compare_shape_to (chapter 3).",
            "You want to know whether a difference between groups could be chance. That is a test; use "
            "table.compare_averages_of (chapter 4).",
        ),
        code=("help:dist.find_chance_that_value", "underneath:sdata.distribution", "help:dist.find_density_at",
              "help:dist.draw_chart"),
        reading=(
            "The first distribution is normal, with average 50 and standard deviation 10. The first line gives "
            "the chance of a value above 80: 0.135 %. That is about 1 value in 740. 80 is three standard "
            "deviations above the average, so it lies far out in the tail. The tail is the far end of a "
            "distribution, where rare values lie. The second line gives the chance of a value between 40 and 60: "
            "68.3 %. That stretch is one standard deviation on each side of the average. So about two values in "
            "three lie within one standard deviation, as chapter 1 said. The dice line gives 16.7 % for a 6: one "
            "in six. The coin line gives 17.2 % for 3 heads or fewer in 10 throws. Each line ends with the same "
            "call in R, so you can check it there. The next line gives the height of the curve at 60: 0.0242. The "
            "line itself warns that this is not a chance. The chart shows the bell shape of the normal "
            "distribution, with the average in the middle."
        ),
        references=("venables2002", "forbes2010"),
        terms=("distribution", "chance", "density", "family", "parameter", "normal distribution"),
        further=(
            "A chance is a number for how likely something is. It runs from 0, which means it practically never "
            "happens, to 1, which means it practically always happens. Textbooks call a chance a probability. In "
            "percent, that is 0 % to 100 %. A fair coin lands heads with a chance of one half.",
            "Now think of all the possible results at once. A distribution lists every possible result and how likely"
            " each is. For a die the list is short: six sides, each with a chance of one in six. The chances of all "
            "the results add up to 1.",
            "Some things are measured, not counted, such as height. A height can be 170 cm, or 170.1, or 170.12. "
            "There are endless possible values. So the chance of one exact value is zero. Instead you ask about a "
            "stretch, such as between 165 and 175 cm. Picture a smooth curve over the scale. The chance of a stretch "
            "is the area under the curve above it. The height of the curve is the density. Where the curve is high, "
            "values are common.",
            "Many distributions belong to named families. A family is one kind of shape that you can move, stretch or"
            " bend. A few numbers, the parameters, choose one member. For example, they say where it sits and how "
            "wide it is.",
        ),
    ),
    Entry(
        keys=("dist.find_percentile", "dist.find_cut_off", "dist.find_middle_range",
              'sdata.distribution "studentized range"'),
        checklist=(),
        title="Values with a given chance: percentiles, cut-offs and middle ranges",
        question="Which value has a given chance below it, or above it?",
        idea=(
            "The previous entry went from a value to a chance. Often you need the other way round. A school wants the "
            "mark that only the top 2.5 % of pupils reach. A lab wants the range that holds 95 % of healthy "
            "people. These are values with a chosen chance on one side. The percentile of a distribution is the "
            "value with a given chance below it. The 95th percentile has 95 % of the distribution below it. A "
            "cut-off is the same idea, said from either side: \"the value with a 2.5 % chance above it\". A "
            "cut-off is what textbooks call a critical value. Tests use cut-offs all the time. A middle range "
            "cuts off the same small chance at each end. The middle 95 % leaves 2.5 % below and 2.5 % above. "
            "Chapter 1 found percentiles of your own rows. Here they come from a shape, not from rows. Some "
            "distributions exist mainly to give cut-offs for tests. The studentized range is one of them. It "
            "gives the cut-off of Tukey's test, which compares each pair of groups."
        ),
        use_when=(
            "You want the value with a given chance below it in a known distribution.",
            "You need a cut-off for a test, such as the value with a 5 % chance above it.",
            "You want the middle range that holds, say, 95 % of a distribution.",
            "You want the cut-off of a named test distribution, such as t, chi-square or the studentized range.",
        ),
        not_when=(
            "You want percentiles of your own rows, not of a shape. Use table.find_percentile_of (chapter 1).",
            "You want a range of likely values for an average from your data. That is a confidence interval; "
            "use table.find_interval_of (chapter 3).",
            "You want to compare each pair of groups. Tukey's test does it for you with "
            "table.compare_each_pair_of (chapter 5).",
            "You know the chance and the value, and want the parameter. Use sdata.find_parameter_that_gives "
            "(this chapter).",
        ),
        code=("help:dist.find_percentile", "help:dist.find_cut_off", "help:dist.find_middle_range",
              'underneath:sdata.distribution "studentized range"'),
        reading=(
            "All but the last line use the normal distribution with average 50 and standard deviation 10. The "
            "first line says 95 % of the distribution lies below 66.4. The second line gives three percentiles at "
            "once: 33.6, 50 and 66.4. The 50th percentile is the median. Here it is the same as the average, "
            "because the bell is the same on both sides. The 5th and 95th percentiles lie 16.4 from the middle, "
            "one on each side. The next line gives the cut-off with a 2.5 % chance above it: 69.6. The line after "
            "gives the cut-off with a 5 % chance below it: 33.6, the same as the 5th percentile. The middle 95 % "
            "runs from 30.4 to 69.6. So 69.6 is both the top of the middle 95 % and the cut-off with 2.5 % above "
            "it. Each line names the R call that gives the same number. The last line is for the studentized "
            "range with 3 groups and 20 degrees of freedom. Degrees of freedom are a parameter of many test "
            "distributions; later chapters explain them. Its 95th percentile is 3.58."
        ),
        references=("venables2002", "forbes2010"),
        terms=("percentile of a distribution", "cut-off", "middle range"),
        further=(
            "The previous entry asked: given a value, what is the chance? This entry asks the reverse: given a "
            "chance, what is the value? A builder wants a door that 99 % of adults can pass without ducking. Adult "
            "heights follow a bell shape. Textbooks call the bell shape the normal distribution. So the builder needs"
            " the height with 99 % of the distribution below it. That is the 99th percentile.",
            "A cut-off is the same kind of value. It is often given from the top: the value with only a 1 % chance "
            "above it. Tests in later chapters use cut-offs a lot. A result past a cut-off would be rare by chance "
            "alone.",
            "A middle range holds a chosen share of the distribution in its centre. The middle 95 % leaves 2.5 % out "
            "at each end. For a bell shape, it runs from about two standard deviations below the average to two "
            "above. Labs set the normal range of a blood test in much this way, from the values of healthy people.",
        ),
    ),
    Entry(
        keys=("sdata.find_parameter_that_gives",),
        checklist=(),
        title="The parameter that gives a chance: solving for a parameter",
        question="Which value of a parameter makes a given chance come true?",
        idea=(
            "Sometimes you know the chance you want, and the value, but not the parameter. A teacher wants 90 % "
            "of pupils below 60 marks, with an average of 50. How small must the spread be? Or a seed bank sows wild seeds in trays "
            "of 10. In 30 % of trays, 3 seeds or fewer sprout. Which sprouting rate per seed fits that? A "
            "parameter is one of the numbers that pick a member of a family. You know the chance, the "
            "value, and every parameter but one. simplydata then finds the one parameter left. It does not run a "
            "loop of its own. It uses SciPy's tested solving functions. Then it puts the answer back into the distribution, and checks that it gives the chance again. This is "
            "useful when you plan, and when an old paper gives only a chance and a value."
        ),
        use_when=(
            "You know the chance, the value and all parameters but one.",
            "You plan a process, and want the spread or rate that gives a chosen chance.",
            "You want the degrees of freedom of t that make a given cut-off.",
        ),
        not_when=(
            "You want to find parameters from data. Use table.fit_distribution_to (fitting, this chapter).",
            "You want how many people a study needs. Use sdata.find_how_many_needed (chapter 15).",
            "You know all the parameters, and want a chance. Use find_chance_that_value() (this chapter).",
        ),
        code=("help:sdata.find_parameter_that_gives",),
        reading=(
            "Each line names the parameter it found, the distribution and the chance. The first line works with "
            "the t distribution. The t distribution is a bell shape with heavier tails. Its parameter is the "
            "degrees of freedom. The line says 18.1 degrees of freedom put a chance of 0.975 below 2.1. The "
            "answer has decimals, because this parameter can take any value, not only whole numbers. The second "
            "line works with the binomial distribution: 10 tries, each a success or not. It gives the chance of "
            "success per try: 0.434. With that chance, 3 successes or fewer happen 30 % of the time. So a sprouting rate "
            "of about 43 % per seed does that. The third line answers the teacher. With an average of 50, a "
            "standard deviation of 7.80 puts 90 % of values below 60. Each line also says which SciPy function "
            "solved it. It says that the answer, put back in, gives the chance again. That is the check you "
            "would make by hand."
        ),
        references=("virtanen2020",),
        terms=("binomial distribution", "t distribution"),
        further=(
            "A distribution has inputs and outputs. The inputs are its parameters, such as the average and the "
            "standard deviation. The outputs are chances and values. Usually you give the inputs and read the "
            "outputs. Sometimes you know an output and want an input.",
            "A coffee machine fills cups with an average of 200 ml. The amount varies a little each time, in a bell "
            "shape. The owner wants at most 1 cup in 100 to hold less than 190 ml. How small must the spread be? You "
            "know the value, 190 ml. You know the chance, 1 %. You know the average. Only the standard deviation is "
            "unknown. It must be at most about 4.3 ml.",
            "Solving means trying values of the unknown parameter until the chance comes out right. A computer tries "
            "them in a clever order, so it closes in on the answer fast. Then it puts the answer back in, as a check."
            " The same idea works for any family with one parameter unknown.",
        ),
    ),
    Entry(
        keys=("dist.find_average", "dist.find_median", "dist.find_standard_deviation", "dist.find_variance",
              "dist.show_summary", "dist.show_parameters"),
        checklist=(),
        title="The middle and spread of a distribution: mean, variance and other properties",
        question="What are the average, the median and the spread of a distribution?",
        idea=(
            "Chapter 1 found the average and the spread of your own rows. A distribution has an average and a "
            "spread too. They are not worked out from rows. They follow from the shape and its parameters. Take "
            "the gamma family. It holds values above 0 with a long tail to the right, such as waiting times or "
            "rainfall. Its parameters are a shape and a rate. Neither of them is the average. So you ask the "
            "distribution for its average, its median and its standard deviation. For a long right tail, the "
            "average lies above the median, as chapter 1 showed for rows. A summary gives all these at once, "
            "with the skewness and the kurtosis of chapter 1. It also gives the lowest and highest possible "
            "values. The parameters themselves can come back as plain names and numbers, ready for other code. "
            "A table of the distribution keeps them next to each other."
        ),
        use_when=(
            "You want the average, median, standard deviation or variance of a known distribution.",
            "The parameters of a family are not its average and spread, as for the gamma.",
            "You want all the main properties of a distribution in one line.",
            "You want the parameters of a distribution back, for a report or for other code.",
        ),
        not_when=(
            "You want the average or spread of your own rows. Use table.find_average_of or "
            "table.find_standard_deviation_of (chapter 1).",
            "You want how sure you are of an average from data. Use table.find_interval_of (chapter 3).",
            "You want the skewness of your rows. Use find_summary_of(show=[\"skewness\"]) (chapter 1).",
        ),
        code=("underneath:dist.find_average", "underneath:dist.find_median", "underneath:dist.find_standard_deviation",
              "underneath:dist.find_variance", "underneath:dist.show_summary", "help:dist.show_parameters"),
        reading=(
            "The first lines use a gamma distribution with shape 2 and rate 0.5. Its average is 4. Its median is "
            "3.36. The median lies below the average, because the long tail to the right pulls the average up. "
            "The standard deviation is 2.83. The variance is the standard deviation times itself: 8. The summary "
            "line repeats these and adds more. The skewness is 1.41: above 0, so the long side is on the right. "
            "The excess kurtosis is 3. So the tails are heavier than those of a bell shape, which would give 0. "
            "The values run from 0 to infinity, so a gamma value is never below 0. A table follows with the same "
            "numbers. It has 11 columns, so only the first and the last ones are shown; the table keeps all of "
            "them. The last line comes from the normal distribution of entry 4. Its parameters come back "
            "with plain names: average 50 and standard deviation 10. In a report, name the family and its "
            "parameters, such as \"gamma, shape 2, rate 0.5\"."
        ),
        references=("forbes2010", "virtanen2020"),
        terms=("gamma distribution",),
        further=(
            "A distribution has an average, just like a column of numbers. Think of it as the long-run average. Draw "
            "values from the distribution again and again, and average them. The more you draw, the closer that "
            "average comes to one fixed number. That number is the average of the distribution. Textbooks also call "
            "it the mean or the expected value. The median, the standard deviation and the variance work the same "
            "way. They describe the shape itself, not one sample. A few odd distributions have no average at all, but"
            " you will rarely meet them.",
            "This entry uses the gamma distribution, so here it is from the start. The gamma family is for amounts "
            "that are never below zero and often lopsided. Think of the time until the next bus, when buses come at "
            "random. Or think of the rain on a rainy day, or the size of an insurance claim. Most values are small or"
            " moderate. A few are large. So the shape has a long tail to the right.",
            "The family has two parameters. The first is called the shape parameter. It says how lopsided the curve "
            "is. A shape parameter of 1 is the simplest case. Then most values lie near zero, and fewer and fewer lie"
            " further out. A larger shape parameter moves the peak away from zero and makes the curve less lopsided. "
            "With a very large shape parameter, it looks almost like a bell. The second parameter is the rate. It "
            "says how fast things happen. A higher rate squeezes the curve towards zero, so the values get smaller.",
            "Here is one way to picture it. You wait for several events that happen at random, such as 2 buses. The "
            "total waiting time has a gamma shape. The shape parameter is how many events you wait for. The rate is "
            "how many happen per minute, on average. Wait for 2 buses that arrive at random, at a rate of 0.5 per "
            "minute: one every 2 minutes, on average. Each wait takes 2 minutes on average, so 4 in all. With a shape"
            " parameter of 1, you wait for just one event. That special case is called the exponential distribution.",
        ),
    ),
    Entry(
        keys=("dist.make_random_numbers",),
        checklist=(),
        title="Random numbers from a distribution: simulation",
        question="What would values drawn from this distribution look like?",
        idea=(
            "Some questions are hard to answer with a formula. How often does a method's 95 % range miss the true "
            "value, when the data are lopsided? A simple way is to try it many times. Draw values at random "
            "from the distribution, work out what you want, and repeat. This is simulation. The computer makes "
            "random numbers from a starting number, the seed. The same seed gives the same numbers again, so "
            "others can repeat your work. Without a seed, every run gives new numbers. simplydata uses no seed "
            "unless you give one. That is on purpose: a fixed seed in a loop would draw the same numbers each "
            "time. Random numbers from a distribution do not match it exactly. Their average wobbles around the "
            "true average. The more numbers you draw, the less it wobbles."
        ),
        use_when=(
            "You want example values from a distribution, to see what data like this could look like.",
            "You want to try out a method many times on values with a known answer.",
            "A question has no simple formula, such as how often a method's 95 % range misses the true value.",
            "You want made-up data for teaching, with with_seed= so others get the same numbers.",
        ),
        not_when=(
            "You want an exact chance and the distribution can give it. Use find_chance_that_value() (this "
            "chapter): it has no random wobble.",
            "You want to pick random rows of a table. Use table.keep_random_rows (the manual; chapter 15 for "
            "random samples).",
            "You want to put people into groups at random. Use sdata.make_random_assignments (chapter 15).",
            "You want a range of likely values by drawing from your own rows again and again. Use "
            "interval_by=\"bootstrap\" (chapter 14).",
        ),
        code=("help:dist.make_random_numbers",),
        reading=(
            "The code draws 100 numbers from the normal distribution with average 50 and standard deviation 10. "
            "The first line says what was drawn, and that the seed was 1. It also names the R call that draws "
            "such numbers. It warns that R's numbers will differ. R makes random numbers in another way, so the "
            "same seed does not give the same numbers there. The second line gives the average of the 100 "
            "numbers: 49.26. It is close to 50, but not exactly 50. That gap is the wobble of an average of 100 "
            "random values. Draw again with another seed, and you get another average near 50. With 10,000 "
            "numbers, the average would usually lie closer to 50. Run the code again with with_seed=1 and you get "
            "49.26 again. In a report of a simulation, give the seed, the number of draws and the distribution "
            "with its parameters. Then a reader can repeat it."
        ),
        references=("metropolis1949", "harris2020"),
        terms=("random numbers", "seed", "simulation"),
        further=(
            "Random means you cannot predict the next value, even though the overall pattern is known. A fair die is "
            "random. You cannot say what the next throw will show. But over many throws, each side comes up about one"
            " time in six.",
            "Computers cannot really throw dice. They follow a fixed recipe that turns one number into the next. The "
            "numbers look random, and good recipes pass strict tests of randomness. Textbooks call them "
            "pseudo-random. The recipe needs a first number to start from. That is the seed. Start from the same "
            "seed, and you get exactly the same numbers again. So others can repeat your work.",
            "Simulation means using random numbers to study a question. Suppose you want to know how often a method "
            "fails. Make up a thousand sets of data where you know the true answer. Run the method on each. Count how"
            " often it gets it wrong. The more sets you make, the more precise your count.",
        ),
    ),
    # ---------------------------------------------------------------- more kinds of distribution
    Entry(
        keys=('sdata.distribution "multivariate normal"', 'sdata.distribution "multinomial"',
              'sdata.distribution "wishart"'),
        checklist=("AB05",),
        title="Several values at once: multivariate normal, multinomial and Wishart distributions",
        question="How likely is a set of values that come together, such as height and weight?",
        idea=(
            "Height and weight go together: taller people tend to weigh more. A distribution of one value at a "
            "time cannot show that. A joint distribution gives the chance of several values at once. The "
            "multivariate normal is the bell shape for two or more values. Its parameters are an average for "
            "each value and a covariance grid. The covariance of two values says how they move together. It is "
            "above 0 when they tend to rise together. The diagonal of the grid holds the variance of each value. "
            "The multinomial is a joint distribution for counts. Throw 32 things into three boxes, each box with "
            "its own chance. It gives the chance of each set of counts, such as 15, 12 and 5. A related family, "
            "the Dirichlet, is for shares that add up to 1. The Wishart distribution is for a grid of sums of "
            "squares and products of bell-shaped values. It says how such a grid varies from sample to sample. "
            "Tests of many columns use it."
        ),
        use_when=(
            "Two or more values come together, and you know or assume their averages and covariance.",
            "Counts fall into three or more groups, and you want the chance of one set of counts.",
            "You want random sets of values that go together, for a simulation.",
            "You want shares that add up to 1, from the related Dirichlet family (not shown here).",
        ),
        not_when=(
            "You want to measure how two columns of your rows go together. Use "
            "table.find_correlation_between (chapter 7).",
            "You want to test whether counts in groups match expected shares. Use table.compare_counts_to "
            "(chapter 3).",
            "Only one value matters at a time. Use a one-value family of sdata.distribution (this chapter).",
            "You want a smooth joint shape from data, with no family assumed. Use "
            "fit_distribution_to(columns, \"kernel density\") (this chapter).",
        ),
        code=('underneath:sdata.distribution "multivariate normal"', 'underneath:sdata.distribution "multinomial"',
              'underneath:sdata.distribution "wishart"'),
        reading=(
            "The first line is for two values with averages 0 and 0. Their covariance grid has variances 1 and 2, "
            "and a covariance of 0.5 between them. So the two values tend to rise together. The height of the "
            "joint density at the point 1 and 2 is 0.0384. As for one value, this height is not a chance. A "
            "chance is the volume under the surface over an area. The second line gives the chance of exactly "
            "15, 12 and 5 in three groups, out of 32 tries, when each group has a chance of one third. The "
            "chance is 0.00189, about 2 in 1,000. With 32 tries there are 561 possible sets of counts. So each "
            "set alone has a small chance, and a small chance like this does not mean the shares are wrong. A "
            "chi-square test (chapter 3) asks how far the counts are from the expected ones. The last line is the "
            "height of a Wishart density at one grid of numbers: 0.00280. It is used inside tests, not read on "
            "its own. Each line names the SciPy function that gives it."
        ),
        references=("wishart1928", "virtanen2020"),
        terms=("joint distribution", "covariance", "multinomial distribution"),
        further=(
            "So far each distribution was about one value at a time. But values often come in sets. A person has a "
            "height and a weight. A joint distribution describes such a set. It gives the chance of each combination "
            "of values at once.",
            "The key new idea is how values move together. Tall people tend to be heavier. So a tall, light person is"
            " less likely than a tall, heavy one. The covariance measures this. It is above zero when two values tend"
            " to rise together. It is below zero when one tends to fall as the other rises. It is zero when there is "
            "no straight-line link.",
            "For two values, picture a bell-shaped hill standing on a flat map. Seen from above, a hill with no link "
            "has its outline lined up with the edges of the map. A hill with a link is stretched along a slanted "
            "line. That hill is the bell shape for several values at once: the multivariate normal.",
            "The multinomial is for counts. Throw 30 balls into three buckets, each with a set chance. It gives the "
            "chance of each way the counts can fall. The Wishart distribution is for a grid, or matrix, with one "
            "number for each pair of columns. Each number is a covariance times the sample size minus one. The grid "
            "is worked out from a sample of bell-shaped values. It says how that grid varies from sample to sample.",
        ),
    ),
    Entry(
        keys=('sdata.distribution "mixture"', 'sdata.distribution "from values"', 'sdata.distribution "histogram"'),
        checklist=("AB06",),
        title="Building your own distribution: mixtures, truncated and hand-made distributions",
        question="How do I make a distribution that no single family gives?",
        idea=(
            "A column can hold two groups at once. Think of the weights of fish from two year classes. Young fish "
            "make one bell, older fish another. Together they make a shape with two humps. A mixture is such a "
            "distribution: two or more distributions, each with a share. With shares 0.3 and 0.7, three values "
            "in ten come from the first. Sometimes values cannot pass a limit. A scale may stop at 0, or a test "
            "may stop at 100 marks. A truncated distribution is a family cut off at one or both ends. In "
            "simplydata the family \"truncated normal\" takes lower_end= and upper_end=, in the units of the "
            "values. You can also make a distribution by hand. List the values and the chance of each, such as "
            "the gears of a car. Or give counts in bins, as in a histogram. Values are then spread evenly within "
            "each bin. Each of these answers questions like any other distribution."
        ),
        use_when=(
            "Values come from two or more groups, and you know the share and shape of each.",
            "Values cannot pass a limit, such as 0 or a top mark, and a family fits the rest.",
            "You have a short list of values with a chance for each.",
            "You only have counts in bins, as in a published histogram.",
        ),
        not_when=(
            "You want to find the groups in your data, with no shares known. Use table.add_clusters "
            "(chapter 17).",
            "The values are below a lab's detection limit, but not cut off. Use "
            "table.find_likely_values_below_limit_of (this chapter).",
            "You have the raw values, and want a smooth shape without a family. Use fit_distribution_to(column, "
            "\"kernel density\") (this chapter).",
            "Your values come from one known family. Use sdata.distribution with that family (this chapter).",
        ),
        code=('underneath:sdata.distribution "mixture"', 'underneath:sdata.distribution "from values"',
              'underneath:sdata.distribution "histogram"'),
        reading=(
            "The first line is for a mixture. 30 % of values come from a bell with average 0, and 70 % from a bell "
            "with average 3. Both have standard deviation 1. The chance of a value below 1 is 26.8 %. Most of it "
            "comes from the first bell. Most of that bell lies below 1, but little of the second does. The line "
            "repeats the parts and their shares, so a reader sees what was mixed. The second line is for a "
            "hand-made distribution of gears. Half the cars have 3 gears, 30 % have 4 and 20 % have 5. The "
            "average is 3.70 gears. The line lists each value with its chance, as a check. The third line uses "
            "three bins, from 0 to 1, 1 to 2 and 2 to 3. They hold 3, 9 and 4 values. Half the values lie below "
            "1.56. That is inside the middle bin, which holds the most values. A histogram distribution is only "
            "as fine as its bins. Narrow bins follow the data closely, wide bins only roughly. The truncated "
            "families have no example here: give lower_end= and upper_end= to sdata.distribution."
        ),
        references=("mclachlan2000", "virtanen2020"),
        terms=("mixture", "truncated distribution"),
        further=(
            "Real data do not always fit one neat shape. Think of the heights of everyone at a school, children and "
            "teachers together. The children make one bell. The adults make another, higher up. A histogram of all "
            "the heights shows two humps.",
            "A mixture describes this. It is a blend of two or more distributions, each with its share. If 90 % of "
            "the people are children, the bell of the children gets a share of 0.9. To draw one value from a mixture,"
            " first pick a group by its share. Then draw a value from the shape of that group.",
            "A truncated distribution is a shape with an end cut off. Think of fish caught in a net. Fish smaller "
            "than the holes slip through. So the catch holds no fish below that size. The part of the shape below the"
            " cut is gone. The rest is scaled up, so that its area is still 1.",
            "A hand-made distribution needs no family. You simply list the possible values and the chance of each. Or"
            " you give counts in bins, and the values are spread evenly within each bin.",
        ),
    ),
    Entry(
        keys=("dist.take_function", 'dist.take_function "order statistic"'),
        checklist=(),
        title="The distribution of changed values: transformed distributions and order statistics",
        question="If values follow one shape, what shape do their logs, or their smallest, follow?",
        idea=(
            "Growth often works by multiplying. Then the log of a value may be bell-shaped, while the value itself "
            "has a long right tail. If you know the shape of one, you know the shape of the other. Taking a "
            "function of a distribution does this exactly. The exp of a bell-shaped value has the lognormal "
            "shape. The log of a lognormal value is bell-shaped again. The size of a value, with its sign dropped (its "
            "absolute value), "
            "is another function. No random numbers are needed: the chances follow from the old distribution. "
            "Sorting is a kind of change too. Draw 5 values and sort them. The second smallest has a distribution "
            "of its own, called an order statistic. It answers questions such as: how low is the weakest of 5 "
            "parts likely to be? The new distribution answers chances, percentiles and random numbers like any "
            "other."
        ),
        use_when=(
            "You know the shape of the values, and need the shape of their log, exp or size.",
            "You want the chance for the smallest, the largest or another sorted place of several values.",
            "You want an exact answer instead of a simulation.",
        ),
        not_when=(
            "You want to change a column of your table, such as take its logs. Use table.add_column (the "
            "manual; chapter 1 for summaries).",
            "You want the largest values of real data over years, such as floods. Use table.find_return_levels_of "
            "(chapter 19).",
            "The change is not one of the functions simplydata offers. Draw random numbers with "
            "make_random_numbers() and change them (simulation, this chapter).",
        ),
        code=("help:dist.take_function", "underneath:dist.take_function",
              'underneath:dist.take_function "order statistic"'),
        reading=(
            "The first line makes the distribution of the size of a normal value. It says it can answer chances, "
            "percentiles and random numbers like any distribution. The second line does the same for the log of "
            "a lognormal value with log average 2. The third line asks that new distribution for its median: 2. "
            "That is the log average, as it should be. The log of a lognormal value is bell-shaped, with its "
            "median at the log average. The next two lines take the exp of a bell-shaped value with average 1 "
            "and standard deviation 0.5. The chance of a result below 2 is 27 %. The last two lines are for the "
            "second smallest of 5 values from that same bell. The chance that it lies below 1 is 81.2 %. A single "
            "value lies below 1 half the time, because 1 is the average. The second smallest of 5 is lower than "
            "most, so it lies below 1 far more often. Each line names the SciPy function that does the change."
        ),
        references=("david2003", "virtanen2020"),
        terms=("transformed distribution", "order statistic", "lognormal distribution"),
        further=(
            "If you know the shape of some values, you also know the shape of anything worked out from them. Take "
            "prices with a known shape. Double every price, and the shape keeps its form but stretches to twice the "
            "width.",
            "Other changes bend the shape. The log is one. A log turns multiplying into adding. Values that grow by "
            "multiplying often have a long tail to the right. Their logs often have a bell shape instead. Such values"
            " have a lognormal shape: their logs follow the bell shape, the normal distribution. Undoing the log is "
            "called taking the exp. It turns the bell back into the lopsided shape.",
            "Sorting is another kind of change. You buy 5 light bulbs. Sort them by how long they last. The first to "
            "fail is the smallest of 5. The smallest of 5 is called an order statistic. Its lifetime has a "
            "distribution of its own. The smallest of 5 tends to be lower than a single bulb. The largest of 5 tends "
            "to be higher. Engineers use this to plan for the weakest part.",
        ),
    ),
    # ---------------------------------------------------------------- from data to a distribution
    Entry(
        keys=("table.fit_distribution_to", "nums.fit_distribution", "fit_distribution", "dist.turn_into_table"),
        checklist=("AB02",),
        title="Fitting a distribution to data: maximum likelihood",
        question="Which member of a family matches my values best?",
        idea=(
            "The daily sales of a shop are all above 0, with a few very good days. The lognormal family has this "
            "shape. But which lognormal? Fitting finds the parameters that match the data best. The usual way is "
            "maximum likelihood. Try a set of parameters, and ask how likely your values would be under them. "
            "Then move the parameters until that is as large as it can be. The log-likelihood is the log of that "
            "best value. On its own it means little. It helps to compare fits to the same values. Each "
            "parameter comes with a number in brackets. It says how much the parameter would wobble in another "
            "sample of the same size. Chapter 3 explains this wobble. Once fitted, the distribution answers "
            "chances and percentiles like any other. Fitting does not prove that the family is right. It only "
            "finds the best member of the family you chose."
        ),
        use_when=(
            "A column holds measured numbers, and you want a distribution that describes them.",
            "You want chances beyond your data, such as the chance of a day above 600 sales. Far out in the "
            "tail the answer rests on the family you chose; check it with a Q-Q plot.",
            "Theory or past work names a family, such as lognormal for sizes or gamma for waiting times.",
            "You have a list of numbers, not a table: use nums.fit_distribution.",
        ),
        not_when=(
            "You do not know which family to fit. Compare several with table.compare_distributions_for "
            "(this chapter).",
            "Some values are only known to be above a limit, such as patients still alive. Use "
            "censored_by= (this chapter).",
            "You want the largest values per year, such as yearly floods. Use "
            "fit_distribution_to(distribution=\"gev\") (chapter 19).",
            "The values depend on other columns, such as sales on the day of the week. Use table.explain "
            "(chapter 8).",
        ),
        code=("help:table.fit_distribution_to", "help:fit_distribution"),
        reading=(
            "The first line says 10 rows of \"sales\" were empty and were skipped. The next line gives the fit: a "
            "lognormal on 170 values. Its parameters are on the log scale: log average 6.08 and log standard "
            "deviation 0.273. The numbers in brackets, 0.0209 and 0.0148, are their wobble. The log-likelihood "
            "is -1053.6 and the AIC is 2111.1; the entry after next uses the AIC. The method line names the R "
            "call that gives the same fit. It also points to a test of the shape. The fitted distribution says a "
            "day above 600 sales has a chance of 12.1 %. The table that follows comes from turn_into_table(). It holds the fit, in 13 columns. The "
            "chart code fits a normal distribution to all 54 marks. The average is 64.9 and the standard "
            "deviation 14.9. A note warns that maximum likelihood divides by n, not n - 1. So this standard "
            "deviation is a little smaller than R sd() gives. The chart draws the fitted curve over the "
            "histogram. In a report, give the family, the parameters with their wobble, and the method."
        ),
        references=("venables2002", "delignette2015", "limpert2001"),
        terms=("fitting", "maximum likelihood", "log-likelihood"),
        further=(
            "A family is one kind of shape that you can move, stretch or bend. Fitting means finding the member that "
            "best matches your data. Imagine a bell shape drawn on a clear sheet. You slide it along your histogram, "
            "and change its width, until it lies over the bars as well as it can.",
            "Maximum likelihood is a precise way to do this. Pick some values for the parameters. Ask how likely your"
            " actual data would be if those values were true. That number is the likelihood. Now try other values. "
            "Keep the ones that make your data most likely.",
            "A simple case shows the idea. You toss a coin 10 times and see 7 heads. Which chance of heads makes 7 "
            "out of 10 most likely? The answer is 0.7, and maximum likelihood picks it. The likelihood is often a "
            "tiny number. So programs use its log, which is easier to handle. Fitting always gives an answer, even "
            "when the family is wrong. So check the fit with a chart afterwards.",
        ),
    ),
    Entry(
        keys=("table.fit_distribution_to censored_by=", "table.find_likely_values_below_limit_of"),
        checklist=(),
        title="Values you know only in part: censored fits and values below a detection limit",
        question="How do I use values that I only know to be above or below a limit?",
        idea=(
            "In a trial, some patients are still alive when the study ends. You know they lived at least that "
            "long, but not how long. Their times are censored: you only know a limit. Dropping them throws away "
            "the patients who did best. Treating the limit as the real time makes the times too short. A "
            "censored fit uses each kind of value as it is. Its score is the log-likelihood of the fitting entry. "
            "A time you saw adds the log of its density to the score. A censored time adds the log of the chance "
            "of living longer than its limit. Labs meet the same problem from below. A "
            "detection limit is the smallest amount a lab can measure. Below it, the lab only reports \"below "
            "the limit\". Regression on order statistics fills in likely values for those. It fits a line to the "
            "values it can see, on a log scale, and reads the hidden ones from the line. The filled values are "
            "for summaries of the whole set, not for single rows."
        ),
        use_when=(
            "Some values are only known to be above a limit, such as times of patients still alive.",
            "You want the shape of times until an event, with a family such as the Weibull.",
            "Some lab values are reported as below a detection limit.",
            "You want an average or spread of lab values that include values below the limit.",
        ),
        not_when=(
            "You want the share still alive over time, with no family assumed. Use "
            "table.find_survival_over_time (chapter 11).",
            "You want to compare times until an event between groups. Use table.compare_survival "
            "(chapter 11).",
            "No value is censored. Use table.fit_distribution_to without censored_by= (this chapter).",
            "Cells are empty for other reasons, not below a limit. See table.count_empty_cells_in "
            "(chapter 1).",
        ),
        code=("underneath:table.fit_distribution_to censored_by=", "help:table.find_likely_values_below_limit_of"),
        reading=(
            "The table \"trial\" has a column \"died\". The code makes the column \"still_alive\": 61 rows say "
            "yes and 59 say no. The next line says the rows with yes are censored. The fit is a Weibull, a family "
            "for times until an event. It used 120 values, 61 of them censored. The shape is 1.13 and the scale "
            "916 days. No wobble is given for these two numbers, and the line after says why. The method line "
            "says how the fit works. It also names the R calls that give the same fit. The fitted Weibull puts "
            "half its values below 661 days. That is the median time, with the censored patients counted "
            "fairly. The second part uses 10 arsenic values typed in the code. 5 of them are flagged as below the "
            "limit. The method line names regression on order statistics. The next line warns that the filled "
            "values do not go back into their rows. The average of all 10 values is 3.69. In a report, say how "
            "many values were censored or below the limit, and the method."
        ),
        references=("kalbfleisch2002", "helsel1988", "helsel2005", "delignette2015"),
        terms=("censored value", "detection limit", "Weibull distribution"),
        further=(
            "Sometimes you know only part of a value. A study follows patients for five years. One patient is still "
            "well when the study ends. You know she stayed well for at least five years. You do not know for how "
            "long. Her time is censored: you know a limit, not the value.",
            "Throwing such patients out would drop the ones who did best. Counting their five years as the real time "
            "would make the times too short. A censored fit uses what you do know. The fit adds up a score. A time "
            "you saw adds the log of the height of the curve at that time. A censored time adds the log of the chance"
            " of lasting longer than its limit. Chapter 1 explained logs, in the box on the geometric mean.",
            "Labs meet the same problem at the low end. Every test has a detection limit: the smallest amount it can "
            "see. Below it, the lab only says that the value is less than the limit. Setting those values to zero, or"
            " to the limit, gives wrong averages. Better methods use the values that were seen to fit the whole "
            "shape, the hidden part included.",
        ),
    ),
    Entry(
        keys=("table.compare_distributions_for",),
        checklist=("AB03",),
        title="Which family fits best: comparing fitted distributions",
        question="Which of several families describes my values best?",
        idea=(
            "The sales from the fitting entry could be lognormal. But a gamma or a Weibull shape might fit as "
            "well. Comparing fits answers which of a few families matches best. simplydata fits the normal, "
            "lognormal, gamma and Weibull families to the same values, each by maximum likelihood. It then ranks "
            "them by AIC. The AIC starts from minus twice the log-likelihood and adds 2 for each parameter. So a "
            "family does not win only by being more flexible. Lower AIC is better. Only the differences between "
            "AICs matter, and only for fits to the same values. A difference below 2 is too small to choose. The "
            "best AIC is only the best of the families you tried. It can still fit badly. So look at a picture "
            "too, such as a Q-Q plot."
        ),
        use_when=(
            "A column holds measured numbers, and you must choose a family to describe them.",
            "You want the best of the common families, ranked in one line.",
            "You plan a fit, and want to see first whether the choice of family matters.",
        ),
        not_when=(
            "You want to know whether one family fits at all. Use table.compare_shape_to (chapter 3).",
            "You want to compare the values of two groups, not families. Use table.compare_shapes_of "
            "(chapter 4).",
            "You want to know how far apart the values of groups are. Use show=\"wasserstein distance\" "
            "(this chapter).",
            "You want to choose between models with other columns. Use table.compare_models (chapter 9).",
        ),
        code=("help:table.compare_distributions_for",),
        reading=(
            "The first line says 10 empty rows of \"sales\" were skipped, as in the fitting entry. The second line "
            "is the answer. The lognormal has the lowest AIC, 2111.1, the same as in the fitting entry. Then come "
            "the gamma, 3.1 higher, the normal, 21.0 higher, and the Weibull, 28.0 higher. So the lognormal is "
            "best. The gap to the gamma is a little more than 2, so the lognormal is the better choice, "
            "but not by much. The normal and the Weibull are clearly worse. The last line repeats the rule that "
            "a difference below 2 is too small to choose. It names the R function that makes the same "
            "comparison. Check the winner with a picture as well. A Q-Q plot against the lognormal is the next "
            "step. In a report, give the families compared, the AIC differences and the family chosen. Say also "
            "that the choice was made on the same data that you then describe."
        ),
        references=("akaike1974", "burnham2002", "delignette2015"),
        terms=("AIC",),
        further=(
            "You can fit several families to the same data. Each gives its best member. Which family is best? A "
            "natural idea is to pick the one with the highest likelihood. But a family with more parameters can bend "
            "more. It nearly always matches the data a bit better, even when the extra bending only follows chance. "
            "That is overfitting: matching the noise, not the pattern. Noise means the chance ups and downs in any "
            "data.",
            "The AIC, short for Akaike information criterion, balances the two. It rewards a good match, and it "
            "charges a penalty for each parameter. Lower is better. Think of a tailor who charges for every change to"
            " a suit. Ten changes may make it fit a little better. But is that worth the price? The AIC asks the same"
            " of each extra parameter.",
            "Only the differences between AIC values on the same data mean anything. Their size on its own does not. "
            "And the winner is only the best of the families you tried. It may still fit badly.",
        ),
    ),
    Entry(
        keys=("draw_qq_dots",),
        checklist=("AB04",),
        title="Checking a shape by eye: the Q-Q plot",
        question="Do my values follow the bell shape, and where do they depart from it?",
        idea=(
            "Fitting and comparing give numbers. A picture shows where a shape fits and where it does not. The "
            "Q-Q plot (quantile-quantile: value against value) sorts your values from small to large. It puts "
            "each one next to the value a bell shape "
            "would give in that place. The smallest of 54 values sits next to the smallest a bell shape would "
            "give for 54 values, and so on. If your values are bell-shaped, the dots lie close to a straight "
            "line. If they bend away from the line at one end, that tail differs from the bell. Dots below the "
            "line at the left end mean the low values are lower than a bell gives. Dots below the line at the "
            "right end mean the high values are lower than a bell gives. A few dots off the line at the ends are "
            "normal, even for bell-shaped values, because the ends hold few values."
        ),
        use_when=(
            "You want to see whether values are close to bell-shaped before a method that assumes it.",
            "You want to see which end of the values departs from the bell shape.",
            "You want a picture to go with a fit or a test of the shape.",
        ),
        not_when=(
            "You want a number and a test of the bell shape. Use table.compare_shape_to (chapter 3).",
            "You want to check the leftovers of a model, not raw values. Use table.check_model_of (chapter 9).",
            "You want the overall shape of the values, humps and all. Use draw_histogram() or draw_density() "
            "(chapter 1).",
            "You want to choose among several families. Use table.compare_distributions_for (this chapter).",
        ),
        code=("help:draw_qq_dots",),
        reading=(
            "The chart shows all 54 marks of the table \"marks\". Most dots lie close to the straight line. So the "
            "marks are near a bell shape. At the left end, the lowest few marks lie below the line. They are "
            "lower than a bell shape would give. At the right end, the highest marks also lie a little below the "
            "line. They are not as high as a bell shape would give. Both ends point the same way: the low tail is "
            "longer than the high tail. Chapter 1 saw the same from another side: in two classes the median was "
            "above the average. In the middle, a run of dots sits a little above the line. With 54 values, gaps "
            "this small are common, so do not read too much into them. The marks also hold 3 rows for each "
            "child, so they are not 54 separate children. In a report, a Q-Q plot goes in the supplement. Say "
            "what it showed in one sentence."
        ),
        references=("wilk1968", "filliben1975"),
        terms=(),
        further=(
            "A Q-Q plot compares two sets of values, place by place. Here one set is your data. The other is what a "
            "perfect bell shape would give. Sort your values from smallest to largest. Now imagine a perfect "
            "bell-shaped sample of the same size, also sorted. Pair them up: smallest with smallest, second with "
            "second, and so on. Draw each pair as a dot.",
            "If your data are bell-shaped, each value sits about where the bell puts its partner. Then the dots lie "
            "on a straight line. If your data differ, the dots bend away. The place of the bend says where. A bend at"
            " the ends means the tails differ from a bell. Dots that curve like a bow mean the values are lopsided.",
            "The name means quantile against quantile. A quantile is a value with a given share below it, like a "
            "percentile. Small wobbles are expected, because a random sample is never perfect. Judge the overall "
            "pattern, not every dot.",
        ),
    ),
    Entry(
        keys=('table.fit_distribution_to window_shape="gamma"', "table.fit_distribution_to a list of columns",
              "table.fit_distribution_to given="),
        checklist=("A26",),
        title="A smooth shape from the data: kernel density estimates as numbers",
        question="What is the shape of my values, without choosing a family first?",
        idea=(
            "Chapter 1 drew a density curve: a small bump on each value, added up. A kernel density is that curve, "
            "kept as a distribution you can ask questions. It needs no family. It follows the data, humps and "
            "all. The width of the bumps is the bandwidth. A small bandwidth shows every wiggle, a large one "
            "smooths them away. Bell-shaped bumps can spill below 0. That is wrong for times or amounts, which "
            "cannot be below 0. A gamma-shaped bump stays above 0, so window_shape=\"gamma\" suits such values. "
            "A kernel density can cover two columns at once, such as east and north on a map. It then gives "
            "the height of a surface. It can also give the shape of one column for a chosen value of another, "
            "such as marks for pupils who study 5 hours."
        ),
        use_when=(
            "No family fits, or you do not want to choose one.",
            "You want heights and chances from the smooth curve of chapter 1, as numbers.",
            "Values cannot be below 0, such as days or amounts: use window_shape=\"gamma\".",
            "You want the joint shape of two columns, or the shape of one for a value of another.",
        ),
        not_when=(
            "Theory names a family, or you want a few parameters to report. Use table.fit_distribution_to with "
            "that family (this chapter).",
            "You only want a picture. Use draw_density() (chapter 1).",
            "You want the average of one column for each value of another. Use table.fit_curve (chapter 7).",
            "You have very few values. The curve then depends mostly on the bandwidth you choose; a family with "
            "table.fit_distribution_to is steadier (this chapter).",
        ),
        code=('underneath:table.fit_distribution_to window_shape="gamma"',
              "underneath:table.fit_distribution_to a list of columns", "underneath:table.fit_distribution_to given="),
        reading=(
            "The first part uses the 120 days of the table \"trial\". The first line says the curve is made of "
            "small gamma curves, one on each value, so it never falls below 0. The bandwidth is 20 days, chosen "
            "in the code. The method line names the statsmodels functions underneath. The heights of the curve "
            "at 10 and 300 days are 0.000726 and 0.00144. So the curve is about twice as high at 300 days. The "
            "second part covers two columns of the table \"island\" together, 225 rows. Each column has the "
            "bandwidth 1.86. This comes from a rule of thumb, named in the method line. The heights of the "
            "surface are 0.00441 at east 4, north 7, and 0.00419 at east 10, north 2.5. The third part gives the shape of \"marks\" for "
            "a given value of \"hours\", from 180 rows of the table \"school\". The height at 60 marks, for 5 "
            "hours, is 0.0199. The line warns again that a height is not a chance. In a report, give the "
            "bandwidth and how it was chosen."
        ),
        references=("silverman1986", "chen2000", "hall2004"),
        terms=("kernel density",),
        further=(
            "A family gives a smooth shape with a few parameters. But sometimes no family fits. The data may have two"
            " humps, or an odd tail. A kernel density makes a smooth shape from the data alone. Place a small smooth "
            "bump on every value. Add all the bumps up. Where values crowd, the bumps pile up high. Where values are "
            "few, the curve stays low. The bump is called the kernel.",
            "The width of each bump is the bandwidth. It is the one big choice you make. Too narrow, and the curve "
            "shows a spike for each value, which is mostly noise. Too wide, and real humps melt into one smooth hill."
            " Rules of thumb pick a sensible width from the data.",
            "Usually the bump is a little bell. But a bell placed near zero spills over below zero. For amounts that "
            "cannot be below zero, such as days or weights, a lopsided bump that stays above zero works better. The "
            "same idea works for two columns at once. The bumps then become little hills on a map.",
        ),
    ),
    Entry(
        keys=('table.compare_distributions_for show="wasserstein distance"',
              'table.compare_distributions_for show="energy distance"'),
        checklist=(),
        title="How far apart two groups' values are: Wasserstein and energy distances",
        question="How different are the whole sets of values of two groups, not just their averages?",
        idea=(
            "Two classes can have the same average mark but different spreads. An average misses that. A "
            "distance between distributions looks at all the values. The Wasserstein distance asks how far the "
            "values of one group must move to match the other. With groups of the same size, it is the average "
            "gap between the sorted values: smallest with smallest, and so on. It is in the units of the values, "
            "here marks. It is never smaller than the gap between the averages. It equals that gap when one "
            "group is at least as high at every place in the sorted order. The energy distance comes from the "
            "gaps between values within each group and across the groups. It is in the square root of the units: "
            "for marks, the square root of a mark. "
            "For both, 0 means the same values, and bigger means further apart. Neither is a test. They measure "
            "how far apart, not whether it could be chance."
        ),
        use_when=(
            "You want one number for how different two groups' values are, in all respects.",
            "The groups may differ in spread or shape, not only in their averages.",
            "You want to rank pairs of groups by how far apart they are.",
        ),
        not_when=(
            "You want to test whether two groups' values differ in shape. Use table.compare_shapes_of "
            "(chapter 4).",
            "You only care about the averages. Use table.compare_averages_of (chapter 4).",
            "You compare whole rows of many columns, such as species counts. Use "
            "table.find_distances_between_rows (chapter 17).",
        ),
        code=('underneath:table.compare_distributions_for show="wasserstein distance"',
              'underneath:table.compare_distributions_for show="energy distance"'),
        reading=(
            "The first lines give the Wasserstein distance of the marks for each pair of classes. A and B are "
            "7.556 marks apart, A and C 13.22, and B and C 6.111. Chapter 1 gave the averages: 71.83, 64.28 and "
            "58.61. A and B differ by 7.55 in average, and A and C by 13.22. Both match their distances. So class "
            "A is at least as high as B and C at every place in the sorted order. B and C differ by only 5.67 in "
            "average, but their distance is 6.111. So their values also differ in another way. A note warns that "
            "each child has 3 rows, so the rows may not be independent. Its \"lesson 14\" is a lesson inside "
            "simplydata; sdata.show_lesson(14) prints it. The number after the note is the "
            "distance of A and B again, read from the result table. The energy distances follow: 1.606, 2.764 "
            "and 1.47. They rank the pairs in the same order. Their unit is the square root of a mark, so compare "
            "them only with each other. The last number is the energy distance of B and C, read from its table."
        ),
        references=("ramdas2017", "szekely2013"),
        terms=("Wasserstein distance", "energy distance"),
        further=(
            "An average sums up a whole group in one number. Two groups can share an average and still look very "
            "different. In one class all the marks may lie near 60. In another they may be split between 30 and 90. A"
            " distance between distributions compares the whole groups.",
            "The Wasserstein distance has a simple picture. Think of the values of each group as piles of earth along"
            " a line. How much earth must you move, and how far, to turn one set of piles into the other? The least "
            "total effort is the distance. So it is also called the earth mover's distance. Its unit is the unit of "
            "the values.",
            "The energy distance takes another route. Pick one value from each group, and measure the gap between "
            "them. That is a gap across the groups. Now pick two values from the same group. That is a gap within a "
            "group. If the groups are alike, gaps across are about as big as gaps within. If they differ, gaps across"
            " are bigger. The energy distance measures that extra size.",
            "For both distances, zero means the two sets of values match exactly. Two samples from one distribution "
            "give a value near zero, but rarely exactly zero. Both distances grow as the groups differ more, in any "
            "way at all.",
        ),
    ),
]
