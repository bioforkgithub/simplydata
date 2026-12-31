"""Chapter 17 of "Statistics with simplydata": patterns across many columns (multivariate statistics).

One Entry per method (docs/stats_book/plan.py says what an entry holds). The code of each entry is taken by key from
an example that a test already runs; the text is written for this book (CC BY 4.0, docs/stats_book/LICENSE).
"""

from __future__ import annotations

from stats_book.plan import Entry

ENTRIES = [
    # ---------------------------------------------------------------- summing up many columns in a few
    Entry(
        keys=("table.add_principal_components", "table.find_principal_components_of"),
        checklist=("Y01",),
        title="A few columns that hold most of the spread: principal component analysis (PCA)",
        question="I counted ten plants in each plot. Can a few new columns sum up most of what the ten show?",
        idea=(
            "Say each of 30 plots has counts of ten plants. Some plants rise and fall together. Where thistles are "
            "many, nettles are often many too. So ten columns hold less news than it seems. Principal component "
            "analysis, or PCA, makes new columns called principal components. Each one is a weighted sum of the old "
            "columns. PC1 is the direction in which the rows spread most. PC2 is the direction of most spread that "
            "is left, at right angles to PC1. And so on. The weight of a column says how much it counts in a "
            "component. The share of the spread explained says how much each component holds. If the first two hold "
            "most of it, a picture of PC1 against PC2 shows most of the table. PCA depends on the scale of each "
            "column. A column measured in grams would swamp one measured in kilograms. So simplydata puts each "
            "column on the same scale first: average 0 and standard deviation 1. same_scale=False skips this, for "
            "columns in the same units. A component is a direction of spread. It is not a cause, and it is not a "
            "group. The sign of each component is arbitrary."
        ),
        use_when=(
            "You have many number columns about the same rows, and many of them are linked.",
            "You want a picture of the rows in two dimensions, or fewer columns for a later model.",
            "The columns are roughly bell-shaped, without many zeros, so straight-line distances make sense.",
        ),
        not_when=(
            "You believe a few hidden causes lie behind the columns, and want to find them. Use "
            "table.find_hidden_factors_behind (this chapter).",
            "The columns are counts of species with many zeros. Use table.add_principal_coordinates or "
            "table.add_nmds with measure=\"bray-curtis\" (this chapter).",
            "The columns are shares of a whole, such as the reads of each gene. Use table.add_log_ratio_columns "
            "first, or measure=\"aitchison\" in table.add_principal_coordinates (this chapter).",
            "You want to know which columns separate known groups. Use table.add_axes_that_separate_groups "
            "(this chapter).",
        ),
        code=("help:table.add_principal_components", "underneath:table.find_principal_components_of"),
        reading=(
            "The meadow counts have few zeros, so PCA suits them. Each plant was put on the same scale first. PC1 "
            "holds 29.9 % of the spread and PC2 15.2 %. Together they hold 45.1 %. So the picture shows less than "
            "half of the spread. The other 8 components hold the rest. PC1 weighs most on thistle (0.45), orchid "
            "(0.45) and nettle (0.41). PC2 weighs most on buttercup (0.54) and clover (0.47), against dandelion "
            "(-0.51). In the picture, grazed plots lie mostly on the left of PC1, and ungrazed ones on the right. "
            "So thistles, orchids and nettles go with plots that sheep do not graze. At the other end, clover, daisy and "
            "yarrow go with the grazed plots. PCA did not know about grazing. It found the direction of most spread, and grazing happens to line up with it. That is a "
            "pattern, not proof of a cause. The second line comes from find_principal_components_of. It gives "
            "back a table of all ten components and their weights. In a report, write it like this. \"A principal "
            "component analysis of the ten standardised plant counts gave a first component with 29.9 % of the "
            "spread, and a second with 15.2 %.\""
        ),
        references=("jolliffe2016",),
        terms=("principal component analysis", "principal component", "component weight",
               "share of the spread explained"),
        further=(
            "Think of a cloud of dots in a room. The dots are spread out more along one wall than up and down.",
            "Now take a photo of the cloud. You can stand anywhere. The best photo shows the long side of the "
            "cloud. Then the dots overlap least, and you see most of how they differ.",
            "PCA picks that view for you. The first new column runs along the longest side of the cloud. The second "
            "runs along the next longest side, across the first.",
            "With ten columns, the cloud lives in ten dimensions. Nobody can picture that. But a photo along the "
            "two longest sides can still show much of it.",
            "The photo is not the cloud. Some of the spread stays hidden. The share of the spread explained tells "
            "you how much the photo shows.",
        ),
    ),
    Entry(
        keys=('table.compare_spreads_of against="no links"', 'table.compare_spreads_of against="same spread and no '
              'links"', "table.compare_spreads_of against= a list of lists"),
        checklist=(),
        title="Are the columns linked at all: Bartlett's test of sphericity and other tests of a covariance matrix",
        question="Before I look for hidden factors, are my test scores linked at all?",
        idea=(
            "Factor analysis and PCA look for columns that move together. If no columns are linked, there is "
            "nothing to find. A covariance matrix is a square table. It holds the spread of each column, and the "
            "covariance of every pair. compare_spreads_of with against= tests this whole table against a simple "
            "starting claim. against=\"no links\" claims that no two columns are linked. It is the same test as "
            "Bartlett's test of sphericity, often run before factor analysis. Its sphericity is not the sphericity of "
            "repeated measures in chapter 12. against=\"same spread and no links\" "
            "claims more: no links, and the same spread in every column. against= with a list of lists claims "
            "that columns of one block are not linked to columns of another block. All three use a chi-square "
            "number, which assumes bell-shaped columns. With many rows, these tests find even tiny links. So a "
            "small p-value only says that the links are not all zero. It does not say that they are strong "
            "enough for factor analysis. Look at the correlations themselves too."
        ),
        use_when=(
            "You plan a factor analysis or PCA, and want to check that the columns are linked at all.",
            "You want to test that two blocks of columns are not linked to each other.",
            "The columns are numbers that are roughly bell-shaped, and the rows are independent.",
        ),
        not_when=(
            "You want to compare the spread of one column between groups. Use table.compare_spreads_of with "
            "for_each_group_in= (chapter 5).",
            "You want to know how strongly two columns are linked. Use table.find_correlation_between (chapter 7).",
            "You want to check sphericity for repeated measures. Use Mauchly's test, which comes with "
            "table.compare_averages_of and matched_by= (chapter 12).",
            "The columns are far from bell-shaped. These tests can then give small p-values for the shape alone. "
            "Look at table.find_correlation_between with test_method=\"spearman\" (chapter 7).",
        ),
        code=('underneath:table.compare_spreads_of against="no links"',
              "underneath:table.compare_spreads_of against= a list of lists"),
        reading=(
            "The table \"ability_tests\" holds nine test scores of 301 made-up pupils. The first test asks whether "
            "x1, x2 and x3 are unlinked. The chi-square is 139 with 3 degrees of freedom. Say the three scores were "
            "truly unlinked. Then links this strong or stronger would turn up in fewer than 1 study in 10,000 (p < 0.0001). So "
            "the links are not all zero. Whether they are strong enough for factor analysis, the correlations "
            "themselves show. The second test splits four "
            "scores into two blocks: x1 with x3, and x2 with x4. It claims the two blocks are unlinked. The "
            "chi-square is 95.5 with 4 degrees of freedom, and p < 0.0001 again. So the blocks are linked. Both "
            "tests say only that the links are not zero. With 301 rows, weak links give small p-values too. The "
            "note says these tests assume bell-shaped values. In a report, write it like this. \"Bartlett's test "
            "of sphericity showed that x1 to x3 were correlated (chi-square = 139, df = 3, p < 0.0001).\""
        ),
        references=("bartlett1954", "mauchly1940", "rencher2012"),
        terms=("covariance matrix", "Bartlett's test of sphericity"),
        further=(
            "Picture a class that takes three tests: drawing, puzzles and maps. Do pupils who do well in one also "
            "do well in the others?",
            "If not, each test measures its own thing. Then there is no common skill to look for. Any search for "
            "one would find only noise.",
            "This test asks that first question. It looks at all the pairs of tests at once. It asks whether all "
            "the links could be zero.",
            "A yes or no answer is not much. With many pupils, even very weak links give a small p-value. So also look "
            "at how strong the links are.",
        ),
    ),
    Entry(
        keys=("table.compare_shape_to a list of columns",),
        checklist=("Y18",),
        title="Several columns bell-shaped together: tests of multivariate normality",
        question="Do my test scores, taken together, follow the bell shape for several columns?",
        idea=(
            "Some methods for several columns assume one shape for all of them at once. Bartlett's test above is "
            "one. MANOVA, with a list of columns in compare_averages_of (chapter 5), is another. The shape is the "
            "bell shape for several values, met in chapter 2 as the multivariate normal. Each column must be "
            "bell-shaped, but that is not enough. Each pair of columns must also make an oval cloud of dots, and "
            "more besides. Being bell-shaped together is what textbooks call multivariate normality. So it asks more "
            "than each column alone. Give compare_shape_to a list of columns and \"normal\", and it tests them "
            "together. The default is the Henze-Zirkler test. It compares the distances between the rows with those "
            "the bell shape gives. test_method=\"mardia\" runs Mardia's two tests. One looks at how lopsided the "
            "columns are together, the other at their tails. With fewer than 20 rows, the skewness test uses a "
            "small-sample form. test_method=\"royston\" joins the Shapiro-Wilk test of each column, or a close "
            "cousin of it, into one. simplydata runs it, as R MVN does, for 4 to 2000 rows. Rows with an empty cell "
            "are left out, with a note. A column with one value stops it. So does a column that is a weighted sum of "
            "the others, such as their total. To check one column, name it alone."
        ),
        use_when=(
            "You plan a method that assumes several columns are bell-shaped together, such as MANOVA.",
            "You have number columns measured on the same rows, and the rows are independent.",
            "You want one test for the columns together, not one test for each column.",
            "There are more rows than columns.",
        ),
        not_when=(
            "You want to check one column. Name it alone, as in table.compare_shape_to(\"x1\", \"normal\") "
            "(chapter 3).",
            "You want to decide from the p-value alone. With hundreds of rows, even a mild departure gives a small "
            "p-value; look at every pair with sdata.draw_all_pairs (chapter 1) too.",
            "You want to test each group of rows. for_each_group_in= stops with advice: keep one group's rows and "
            "test it alone (this chapter).",
            "The columns are shares of a whole, which cannot be bell-shaped. Use table.add_log_ratio_columns "
            "first (this chapter).",
        ),
        code=("underneath:table.compare_shape_to a list of columns",
              "case:table.compare_shape_to|HolzingerSwineford1939, as the book reads it from R: Mardia's skewness "
              "and kurtosis of the three visual tests (x1-x3) of 301 pupils together"),
        reading=(
            "The first code tests x1, x2 and x3 of the made-up table \"ability_tests\" together. These scores were "
            "made from bell shapes, so they should usually pass. All 301 rows are used. The Henze-Zirkler test gives "
            "HZ = 0.7734 and p = 0.550. Say the scores truly were bell-shaped together. Then a shape this far from "
            "the bell shape, or further, would turn up in about 55 studies of 100. So there is no clear sign of a "
            "departure. That is not proof of a bell shape. The second code reads the real scores of Holzinger and "
            "Swineford from R. Their scores were published in 1939. The code runs Mardia's two tests. The skewness "
            "test gives a chi-square of 39.34. That would turn up in fewer than 1 study in 10,000 if the bell shape "
            "held (p < 0.0001). So the real scores lean to one side together. With 301 rows, the test notices even a "
            "mild lean. So look at a chart of every pair before you drop a method. The kurtosis test gives z = "
            "0.3851 and p = 0.700. So the tails show no clear sign of a departure. One small p-value is enough to "
            "doubt the bell shape, as the printout says. The last line repeats the four numbers. In a report, write: "
            "\"By Mardia's test, x1 to x3 departed from a joint bell shape (skewness chi-square = 39.34, p < "
            "0.0001).\""
        ),
        references=("henze1990", "mardia1970", "royston1983", "korkmaz2014"),
        terms=("bell-shaped together", "Henze-Zirkler test", "Mardia's test", "Royston's test"),
        further=(
            "Think of the heights and weights of many adults. Each column alone may be bell-shaped. Now plot one "
            "against the other. The dots make an oval cloud. It is thickest in the middle and thins out evenly "
            "towards the edges. That cloud is the bell shape for two columns at once.",
            "Now picture a different cloud. Each column alone is still bell-shaped. But the dots form a cross, like "
            "the letter X. The columns are bell-shaped one by one, but not together. A test of one column at a "
            "time cannot see this.",
            "A test of the joint shape looks at all the columns at once. A small p-value says that the cloud is "
            "probably not the right shape. A large p-value says only that the data show no clear sign of a wrong shape.",
            "With many rows, these tests notice even tiny bends in the cloud. Those may not matter for the method "
            "you plan. So look at a chart of every pair of columns too.",
        ),
    ),
    Entry(
        keys=("table.find_hidden_factors_behind", "table.find_hidden_factors_behind how_many=",
              "table.find_hidden_factors_behind rotation=", "table.find_hidden_factors_behind test_method="),
        checklist=("Y06", "Q11"),
        title="Hidden factors behind many columns: exploratory factor analysis",
        question="Nine tests were given to 301 made-up pupils. Do a few hidden abilities lie behind the nine scores?",
        idea=(
            "Say pupils who do well in one word test also do well in two others. Perhaps one hidden skill lies "
            "behind all three. Factor analysis looks for such hidden factors. A hidden factor here is something, such "
            "as an ability, that you cannot measure directly. It is not the grouping column that other chapters call a factor. Factor "
            "analysis is not PCA. PCA sums up all the spread of the columns. Factor analysis splits each column "
            "into two parts. The shared part, or communality, comes from the hidden factors. The rest is the column's own part: its noise, and "
            "anything only it measures. A "
            "loading says how strongly a column goes with a factor. How many factors? That is a judgment. "
            "simplydata suggests a number by parallel analysis. It keeps the factors that stand out more than in "
            "random data of the same size. how_many= sets the number yourself. A rotation turns the factors so "
            "that each column loads on few of them. It changes the loadings, but not how well the factors fit. "
            "rotation=\"oblimin\", the default, lets the factors correlate. rotation=\"varimax\" keeps them "
            "unlinked. By default simplydata fits by minimum residual, or minres. It makes the gaps between the "
            "model's correlations and the data's as small as it can. test_method=\"maximum likelihood\" fits by "
            "maximum likelihood instead. The "
            "factors have no names. People name them, by the columns that load on each."
        ),
        use_when=(
            "You have several columns that you think measure a few hidden things, such as items of a "
            "questionnaire.",
            "You do not know beforehand which column goes with which factor.",
            "You have many rows: a few hundred is common, and more is needed when loadings are weak.",
            "The columns are numbers, roughly bell-shaped, and the rows are independent.",
        ),
        not_when=(
            "You only want fewer columns that keep most of the spread. Use table.add_principal_components "
            "(this chapter).",
            "You already know which column goes with which factor, and want to test that. Use "
            "table.check_hidden_factors (this chapter).",
            "You want one reliability number for a set of items. Use table.find_reliability_of (chapter 13).",
            "The columns are not linked at all. Check first with table.compare_spreads_of and "
            "against=\"no links\" (this chapter).",
        ),
        code=("help:table.find_hidden_factors_behind", "underneath:table.find_hidden_factors_behind rotation="),
        reading=(
            "Parallel analysis suggests 3 factors, and simplydata fits 3. Factor 1 goes with x4, x5 and x6, with "
            "loadings from 0.78 to 0.86. Factor 2 goes with x7, x8 and x9. Factor 3 goes with x1, x2 and x3. "
            "Blank cells are loadings below 0.3. The shared part of x2 is 0.36. So the factors explain about a "
            "third of its spread, and the rest is its own. Together the factors hold 55 % of the spread. They "
            "correlate from 0.32 to 0.38, so oblimin was a fair choice. The second run uses varimax. Its "
            "loadings differ a little, and x9 now loads on two factors (0.64 and 0.38). Yet the shared parts are "
            "the same, and the factors still hold 55 %. A rotation moves the loadings, not the fit. The data are "
            "made up after a famous study of word, visual and speed tests. You would name the factors that way. "
            "The names are yours, not the method's. In a report, write it like this. \"Parallel analysis "
            "suggested three factors. A minres factor analysis with oblimin rotation gave three correlated "
            "factors.\""
        ),
        references=("fabrigar1999", "horn1965", "maccallum1999"),
        terms=("hidden factor", "factor analysis", "loading", "shared part", "parallel analysis", "rotation"),
        further=(
            "Think of a school report with marks in nine subjects. Pupils who are good at French are often good at "
            "German too. Pupils who are good at maths are often good at physics.",
            "Perhaps a few hidden things lie behind the nine marks. One could be a gift for languages. Another "
            "could be a gift for numbers.",
            "You cannot see these gifts. You only see the marks. Factor analysis works back from the marks to the "
            "gifts. It asks which marks rise and fall together.",
            "Each mark is partly the gift and partly luck on the day. Factor analysis keeps these two parts apart.",
            "It does not tell you what the gifts are. It gives you groups of marks. You look at each group and "
            "give it a name. Two people may name the same group in two ways.",
        ),
    ),
    Entry(
        keys=("table.check_hidden_factors", "table.check_hidden_factors formula="),
        checklist=("Q12",),
        title="Checking a model of hidden factors: confirmatory factor analysis and structural equation models",
        question="I think x1 to x3 measure one ability, x4 to x6 another and x7 to x9 a third. Do the data agree?",
        idea=(
            "The factor analysis of the previous entry searched for factors. Here you say beforehand which column goes "
            "with which factor. This is confirmatory factor analysis. measured_by= takes a dictionary: each "
            "factor's name, and its columns. The model lets each column load only on its own factor. simplydata fits "
            "it with lavaan, an R package, by maximum likelihood. Then it asks how well the model matches the "
            "data. The chi-square test asks whether the model is exactly right. With many rows it nearly always "
            "says no, even for a useful model. So other numbers matter more. CFI and TLI, the Tucker-Lewis index, say "
            "how much better the model fits than one with no links. RMSEA is the misfit for each degree of freedom. SRMR is the "
            "average gap between the model's correlations and the real ones. Hu and Bentler gave cut-offs for "
            "these. Many use them as pass marks. Marsh and colleagues warned against that. Modification indices say what the "
            "model leaves out. formula= takes a model in lavaan's own words. It can add paths between factors, "
            "which makes it a structural equation model."
        ),
        use_when=(
            "You know beforehand which column measures which hidden factor, from theory or an earlier study.",
            "You want to test a questionnaire's structure in new data.",
            "You want paths between hidden factors (formula=), such as one ability explaining another.",
            "You have many rows, often 200 or more, and roughly bell-shaped columns.",
        ),
        not_when=(
            "You do not know which column goes with which factor. Use table.find_hidden_factors_behind "
            "(this chapter).",
            "The hidden factors are not the question, and you have measured columns only. Use table.explain "
            "(chapter 8).",
            "You found the model in the same data, and now want to test it there. Split the rows: find the model in "
            "one half with table.find_hidden_factors_behind, and check it in the other half (this chapter).",
        ),
        code=("help:table.check_hidden_factors",),
        reading=(
            "The model has three factors: visual, textual and speed. The chi-square is 44.6 with 24 degrees of "
            "freedom. Say the model were exactly right. Then a gap this big or bigger would turn up in about 7 studies of "
            "1000 (p = 0.007). So the model is not exactly right. With 301 rows that is expected. CFI is 0.977 "
            "and TLI 0.965, both above the 0.95 of Hu and Bentler. RMSEA is 0.053, with a 90 % interval from 0.028 "
            "to 0.077. Its upper end is above their 0.06. SRMR is 0.042, below their 0.08. So the fit is good by "
            "most guides, but not perfect. The loadings run from 0.57 to 0.84. The factors correlate from 0.36 to "
            "0.46. The note gives the largest misfit: visual may also be measured by x9. The data were made up "
            "with that built in. Add it only if you can defend it, and test the change on new data. In a "
            "report, write it like this. \"The three-factor model fitted acceptably by most guides (chi-square = "
            "44.6, df = 24, "
            "p = 0.007; CFI = 0.977; RMSEA = 0.053, 90 % CI 0.028 to 0.077; SRMR = 0.042).\""
        ),
        references=("hu1999", "marsh2004", "rosseel2012"),
        terms=("confirmatory factor analysis", "structural equation model", "CFI", "TLI", "RMSEA", "SRMR",
               "modification index"),
        further=(
            "In the previous entry, you went looking for groups of marks. Here you come with a plan. You say: these "
            "three marks show one gift, and those three show another.",
            "Then you check the plan against the marks. Do the marks you put together really rise and fall "
            "together? Do the others stay apart?",
            "No plan fits real data perfectly. So the question is not yes or no. It is how close the plan comes.",
            "Several numbers say how close. Each looks at the gap in its own way. Read them together, and do not "
            "treat any one as a pass mark.",
            "If you change the plan to fit better, you have learned from these data. Check the new plan on other "
            "data before you trust it.",
        ),
    ),
    Entry(
        keys=("table.find_correlation_between two lists",),
        checklist=("Y09",),
        title="How two sets of columns are linked: canonical correlation",
        question="Are three visual tests, taken together, linked to three speed tests of the same pupils?",
        idea=(
            "Chapter 7 linked one column with one other. Here you have two sets of columns. find_correlation_"
            "between with two lists finds the canonical correlations. It makes one weighted sum of the first set, "
            "and one of the second. It picks the weights so that the two sums are as strongly correlated as they "
            "can be. That is pair 1. Then it finds the best pair left that is not correlated with pair 1. There "
            "are as many pairs as columns in the smaller set. Each pair gets a test. It asks whether this pair and "
            "all after it are zero. The method picks the best weights it can find. So with few rows for each "
            "column, the first correlation can be high by chance alone. The tests assume bell-shaped columns and "
            "independent rows. Like every correlation, a canonical correlation does not show a cause."
        ),
        use_when=(
            "You have two sets of number columns measured on the same rows.",
            "You want to know how strongly the two sets are linked as wholes.",
            "You have many rows for each column, and the rows are independent.",
        ),
        not_when=(
            "One set holds outcomes and the other explains them. Use table.explain with a list of outcomes for a "
            "multivariate linear model (chapter 8).",
            "The rows come in groups, such as pupils of the same school. The p-values then come out too small, "
            "and a version for grouped rows is not in simplydata yet. Read the canonical correlations of "
            "table.find_correlation_between as a description only (this chapter).",
            "The two sets are counts of species and the water they live in. Use table.explain_profiles_of or "
            "table.find_correlation_between_profiles (this chapter).",
        ),
        code=("underneath:table.find_correlation_between two lists",),
        reading=(
            "The table \"ability_tests\" holds nine test scores of 301 made-up pupils, one row each. The first set "
            "is the three visual tests, x1 to x3. The second is the three speed tests, x7 to x9. That gives about "
            "50 rows for each column. Pair 1 has a canonical correlation of 0.430. Say the two sets were truly "
            "unlinked. Then a link this strong or stronger would turn up in fewer than 1 study in 10,000 (p < 0.0001). Pair 2 "
            "has a correlation of 0.0699, and pair 3 of 0.0175. Say these two were truly zero. Then pairs this "
            "strong or stronger would turn up in about 82 of 100 studies (p = 0.819). So the data show one link between the "
            "sets. They cannot tell whether there is a second. simplydata does not give the weights of the columns "
            "yet, so it cannot say which columns carry pair 1. R cancor() gives them. In a report, write it like "
            "this. \"The first canonical correlation between the visual and the speed tests was 0.430 (301 "
            "pupils, p < 0.0001).\""
        ),
        references=("hotelling1936", "rencher2012"),
        terms=("canonical correlation",),
        further=(
            "A correlation links two columns, such as hours of study and marks. But sometimes each side has "
            "several columns.",
            "On one side are study habits: hours and sleep. On the other side are results: marks and days away "
            "from school.",
            "You could look at all four pairs one by one. Or you could ask one bigger question. Is there some mix "
            "of habits that goes with some mix of results?",
            "The method tries every mix and keeps the best. Then it looks for a second mix, unlinked to the first.",
            "Because it keeps the best of many tries, it can find a link by luck. So it needs many rows.",
        ),
    ),
    # ---------------------------------------------------------------- finding groups of rows
    Entry(
        keys=("table.add_clusters",),
        checklist=("Y02",),
        title="Groups of similar rows: k-means clustering and the silhouette width",
        question="Do my 30 plots fall into a few groups of plots with similar plants?",
        idea=(
            "Say you know nothing about grazing. You only have the plant counts of 30 plots. Are there groups of "
            "plots with similar plants? add_clusters looks for them. Each group is a cluster of similar rows. Earlier "
            "chapters used the word cluster for rows that belong together by design, such as pupils of one "
            "school. Here the computer finds the clusters. k-means is the default. You choose the number of "
            "clusters beforehand, with how_many=. k-means puts each row in the cluster with the nearest average. "
            "It finds round clusters of similar size best. Its answer depends on where it starts. So simplydata "
            "starts it 25 times and keeps the best, from a seed you can give with with_seed=. Each column is put on "
            "the same scale first. The silhouette width says how well each row sits in its cluster. Near 1, it "
            "sits well inside. Near 0, it sits between two clusters. Below 0, it may be in the wrong one. The average width says how clear the "
            "clusters are. k-means always finds clusters, even in random data. A high width helps choose the "
            "number. It does not prove that the groups are real."
        ),
        use_when=(
            "You want to sort rows into groups that nobody has named yet.",
            "The columns are numbers, and straight-line distances make sense for them.",
            "You can choose the number of clusters, or try a few and compare their silhouette widths.",
        ),
        not_when=(
            "The groups are known, and you want to test whether they differ. Use table.compare_profiles_of "
            "(this chapter).",
            "You want to see how rows join step by step, or need distances for counts. Use "
            "test_method=\"hierarchical\" in table.add_clusters, and chart.draw_cluster_tree (this chapter).",
            "The clusters may be long or curved. k-means then splits them badly. Use test_method=\"hierarchical\" "
            "with linkage=\"single\" (this chapter), which can chain through stray rows.",
            "The clusters may differ a lot in size or spread, or you want each row's chance of each cluster. "
            "That needs a mixture model, which is not in simplydata yet (R mclust). Meanwhile, show=\"silhouette\" "
            "in table.add_clusters shows the rows that sit badly (this chapter).",
        ),
        code=("help:table.add_clusters",),
        reading=(
            "The code asks for 2 clusters, because two kinds of plot may exist. With your own data, try a few "
            "numbers and compare their silhouette widths. The meadow counts have few zeros (19 of 300 cells), "
            "so straight-line distances are fair here. k-means made 2 clusters of 14 and 16 plots. 24.4 % of "
            "the spread lies between them. The count table "
            "shows that cluster 1 holds 14 grazed plots and no ungrazed one. Cluster 2 holds 15 ungrazed plots "
            "and 1 grazed one. So the plants alone almost find the grazing. Yet the average silhouette width is "
            "0.20. Kaufman and Rousseeuw's guide calls that no real structure. These two facts do not clash. The "
            "clusters overlap a lot, so many plots sit near the border. The width says the groups are not well "
            "apart. It does not say grazing has no effect. The seed was 1, with 25 starts. In R, seeds 2 to 6 "
            "gave the same two clusters, only with their numbers swapped. The last line makes 2 clusters by a "
            "tree instead, of 15 plots each. The next entry explains trees. In a report, write it like this. \"k-means clustering "
            "(two clusters, 25 random starts, seed 1) of the standardised plant counts gave clusters that almost "
            "matched grazing. The average silhouette width was 0.20.\""
        ),
        references=("hartigan1979", "jain2010", "rousseeuw1987", "kaufman1990"),
        terms=("cluster of similar rows", "k-means", "silhouette width"),
        further=(
            "Picture a heap of buttons on a table. You are asked to sort them into three piles.",
            "You do not know what the piles should be. You just put alike buttons together. Big ones go with big "
            "ones, and red ones with red ones.",
            "A computer can do this too. It needs to know how many piles you want. It puts a marker for each pile "
            "on the table. Each button goes to its nearest marker. Then each marker moves to the middle of its "
            "pile. This repeats until nothing changes.",
            "Where the markers start matters. So the computer starts again many times and keeps the best piles.",
            "There is a catch. Ask for three piles, and you get three piles, even from a heap of alike buttons. "
            "So the piles alone do not show that real groups exist.",
        ),
    ),
    Entry(
        keys=("draw_cluster_tree", "draw_cluster_tree order_leaves_best=", 'table.add_clusters how_many="automatic"',
              'table.add_clusters linkage="centroid"', 'table.add_clusters linkage="median"',
              'table.add_clusters linkage="weighted"', "table.add_clusters measure=",
              'table.add_clusters show="tree fit"'),
        checklist=("Y14",),
        title="A tree of rows that join step by step: hierarchical clustering and the cluster tree",
        question="How do my plots join into groups, step by step, and where should I cut?",
        idea=(
            "Hierarchical clustering starts with each row alone. It joins the two closest rows. Then it joins the "
            "next closest pair, of rows or of groups. It goes on until all rows are in one group. The cluster "
            "tree, or dendrogram, draws this. Two rows that join low down are very alike. The height of a join is the distance "
            "at which the groups meet. Two choices change the tree. The first is the distance between rows. "
            "measure= takes the measures of find_distances_between_rows, such as \"bray-curtis\" for counts. The "
            "second is the linkage: how far apart two groups are. \"average\" takes the average distance of "
            "their rows. \"ward\" keeps the groups tight, but needs straight-line distances. \"single\", "
            "\"complete\", \"weighted\", \"centroid\" and \"median\" are others. The last two can give a tree "
            "with an inversion, where a later join is lower. add_clusters with test_method=\"hierarchical\" cuts "
            "the tree into how_many= clusters. how_many=\"automatic\" keeps the number with the largest silhouette "
            "width. show=\"tree fit\" gives the cophenetic correlation. It says how well the tree keeps the "
            "distances. order_leaves_best=True turns the branches so that alike rows sit side by side."
        ),
        use_when=(
            "You want to see how the rows group at every level, not at one number of clusters.",
            "Your columns are counts of species, and you want Bray-Curtis or another distance for counts.",
            "You have up to a few hundred rows, so that the tree can still be read.",
        ),
        not_when=(
            "You have thousands of rows. The tree cannot be read then. Use table.add_clusters with k-means "
            "(this chapter).",
            "You want to test whether known groups differ. Use table.compare_profiles_of (this chapter).",
            "You want a map of the rows rather than a tree. Use table.add_nmds (this chapter).",
        ),
        code=("help:draw_cluster_tree", 'underneath:table.add_clusters show="tree fit"'),
        reading=(
            "The tree uses Bray-Curtis distances and average linkage. The second letter of each plot name is G for "
            "grazed or U for ungrazed. The top split cuts off four plots. Below it, ungrazed plots join on one side, and grazed "
            "plots on the other. The cophenetic correlation is 0.74, so the tree keeps the distances fairly well. "
            "The note says the plots have different totals, and comes once for each line of code. For plants, a "
            "total is a real amount. So keep raw counts if the amounts matter, and use shares if only the mix of "
            "plants does. The second code cuts the same tree into 3 clusters, of 12, 4 and 14 plots. The "
            "silhouette width is 0.253, on the border of Kaufman and Rousseeuw's 0.25. So it is at best a weak "
            "structure, which the method could have made. The tree "
            "fit gives the cophenetic correlation with three decimals: 0.742. In a report, write it like this. "
            "\"Hierarchical clustering (Bray-Curtis distances, average linkage) gave a tree that largely "
            "separated grazed from ungrazed plots (cophenetic correlation 0.742).\""
        ),
        references=("borcard2018", "murtagh2014", "kaufman1990"),
        terms=("hierarchical clustering", "cluster tree", "linkage", "inversion", "cophenetic correlation"),
        further=(
            "Think of a family tree, drawn upside down. At the bottom stands each person. Higher up, brothers and "
            "sisters join. Higher still, cousins join.",
            "A cluster tree is built the same way. Rows that are much alike join near the bottom. Rows that are "
            "less alike join higher up.",
            "To get groups, you cut the tree across at some height. Every branch below the cut is one group. Cut "
            "low, and you get many small groups. Cut high, and you get a few big ones.",
            "The tree depends on how you measure alike. It also depends on how you measure the gap between two "
            "groups. Change either one, and the tree can change.",
        ),
    ),
    # ---------------------------------------------------------------- how far apart rows are
    Entry(
        keys=("table.find_distances_between_rows", 'table.find_distances_between_rows measure="correlation"',
              'table.find_distances_between_rows measure="dice"',
              'table.find_distances_between_rows measure="jensen-shannon"',
              'table.find_distances_between_rows measure="mahalanobis"',
              'table.find_distances_between_rows measure="minkowski"',
              'table.find_distances_between_rows measure="rogers-tanimoto"',
              'table.find_distances_between_rows measure="russell-rao"',
              'table.find_distances_between_rows measure="sokal-sneath"',
              'table.find_distances_between_rows measure="squared euclidean"',
              'table.find_distances_between_rows measure="standardized euclidean"',
              'table.find_distances_between_rows measure="yule"'),
        checklist=("Y03", "Y15"),
        title="How different two rows are: Bray-Curtis, Jaccard, Euclidean and other distances",
        question="How different is each plot from every other plot, in its plants?",
        idea=(
            "Most methods of this chapter start from a distance between rows. find_distances_between_rows gives a "
            "square table of them. Choosing the measure means choosing what alike means. Euclidean distance is the "
            "straight line between two rows. It suits measurements such as height. It suits species counts badly. "
            "Two plots that both lack orchids look alike to it, by a double zero. But the lack of a plant says "
            "little: it may grow there and not have been found. Bray-Curtis distance, the default, ignores double "
            "zeros. It is 0 when two rows have the same counts and 1 when they share nothing. Jaccard distance "
            "uses only present or absent. Other measures for present or absent are \"dice\", \"yule\", "
            "\"rogers-tanimoto\", \"russell-rao\" and \"sokal-sneath\". For numbers there are \"manhattan\", "
            "\"minkowski\", \"correlation\" and the \"standardized\" or \"squared euclidean\". "
            "\"jensen-shannon\" compares shares. Mahalanobis distance is a straight line that allows for linked "
            "columns. A row far from all others by it may be an outlier. simplydata gives it between rows. The "
            "distance of each row to the centre is not in simplydata yet."
        ),
        use_when=(
            "You want to see how alike rows are, or feed the distances to a later method.",
            "Your rows are plots, samples or people, each described by many columns.",
            "You can say what alike should mean for your data, and pick the measure for it.",
        ),
        not_when=(
            "The rows are of two tables, such as samples and sites. Use table.find_distances_to_rows_of "
            "(this chapter).",
            "The counts are reads of genes, and the samples got very different numbers of reads. Use "
            "measure=\"aitchison\" (this chapter).",
            "You want a picture of the distances. Use table.add_nmds or table.add_principal_coordinates "
            "(this chapter).",
            "You want each row's distance to the centre, to screen for outliers. That is not in simplydata yet "
            "(R stats::mahalanobis); see table.find_distances_to_rows_of (this chapter).",
        ),
        code=("help:table.find_distances_between_rows",),
        reading=(
            "The first table holds the Bray-Curtis distances between the 30 plots. The code shows its first 3 "
            "rows. NG1 and NG2 are 0.336 apart. NG1 and NG3 are 0.281 apart, so NG3 is closer to NG1 than NG2 is. "
            "NG2 and RU4 are 0.602 apart, so they share much less. The note says the plots have totals from 60 "
            "to 136. For plants a total is a real amount, so raw counts can stay, as the note says. For reads "
            "of genes a total is the depth of sequencing. Then shares or Aitchison distances are better. The last line makes the Mahalanobis distances "
            "and keeps them in a table called allowing. It prints only what it did. Mahalanobis needs more rows "
            "than columns, and here there are 30 rows for 10 columns. With counts that have many zeros it suits "
            "badly, as Euclidean does. In a report, write it like this. \"Distances between plots were Bray-Curtis "
            "distances on raw counts.\""
        ),
        references=("borcard2018", "faith1987", "legendre2001"),
        terms=("distance", "Euclidean distance", "double zero", "Bray-Curtis distance", "Jaccard distance",
               "Mahalanobis distance"),
        further=(
            "How far is London from Paris? On a map, you draw a line. That line is one kind of distance.",
            "But you could also ask how long the trip takes. Or how many changes of train it needs. Each answer "
            "is a distance too. Each one fits its own question.",
            "Rows are the same. Two plots can be near in one sense and far in another. One measure looks at "
            "how many plants of each kind there are. Another only asks which kinds are there at all.",
            "There is a trap with plants. Two plots that both lack a plant are not alike because of that. The "
            "plant may just be rare. Good measures for plants ignore such shared gaps.",
        ),
    ),
    Entry(
        keys=("table.find_distances_to_rows_of", 'table.find_distances_to_rows_of test_method="hausdorff"'),
        checklist=(),
        title="Distances from the rows of one table to the rows of another: cross distances and the Hausdorff "
              "distance",
        question="How far is each of my sampling stations from each of a few other stations?",
        idea=(
            "find_distances_between_rows compares the rows of one table with each other. "
            "find_distances_to_rows_of compares the rows of one table with the rows of another. You get one row "
            "for each row of this table, and one column for each row of the other. using= names the columns both "
            "tables have. test_method= chooses the measure. \"euclidean\" is the straight line and the default. "
            "\"manhattan\", \"chebyshev\", \"bray-curtis\", \"canberra\" and \"cosine\" are others. One use is "
            "places: how far each sample lies from each source. Another is profiles: how far each new plot lies "
            "from a few reference plots. test_method=\"hausdorff\" compares the two sets of rows as wholes. Take "
            "the row of one table that is farthest from its nearest row in the other. That distance is the one-way "
            "distance. "
            "Do the same the other way round. The Hausdorff distance is the larger of the two. It is 0 only when "
            "the two sets are the same. One far-out row is enough to make it large."
        ),
        use_when=(
            "You have two tables with the same columns, such as samples and sites.",
            "You want the distance from each row of one to each row of the other.",
            "You want one number for how far apart two sets of points are (test_method=\"hausdorff\").",
        ),
        not_when=(
            "All the rows are in one table. Use table.find_distances_between_rows (this chapter).",
            "You want only the nearest rows to one place. Use table.find_nearest_rows_to (chapter 19).",
            "The columns are longitude and latitude in degrees. Straight lines on degrees are wrong away from the "
            "equator. Use columns in metres, as table.find_nearest_rows_to does with east and north (chapter 19).",
        ),
        code=("help:table.find_distances_to_rows_of",),
        reading=(
            "The code keeps the first 3 stations in one table and the last 2 in the other. east and north are in "
            "metres. The first call gives back a table of 3 rows and 2 columns: each distance in metres. The "
            "printout says only what was done. The second call gives the Hausdorff distance, 3222.37 metres. Each "
            "of the 3 stations lies within 2035.78 metres of one of the other 2. But one of the 2 stations lies "
            "3222.37 metres from its nearest station among the 3. The larger of these is the Hausdorff distance. "
            "So the two sets are not equally close each way. The table given back names the stations that are "
            "that far apart. In a report, write it like this. \"Every station of the first set lay within about "
            "2,036 metres of the second set. The Hausdorff distance between the two sets was about 3,222 "
            "metres.\""
        ),
        references=("huttenlocher1993",),
        terms=("Hausdorff distance",),
        further=(
            "Picture two groups of houses in a valley. You want to know how far apart the two groups are.",
            "For any one house, you can find the nearest house of the other group. Most houses have a near "
            "neighbour across the way.",
            "But one house may stand alone, far from the other group. The Hausdorff distance looks for that "
            "lonely house. It gives the walk from it to its nearest neighbour.",
            "So it asks how far you might ever have to walk. It does not ask about the average walk.",
        ),
    ),
    # ---------------------------------------------------------------- maps of rows
    Entry(
        keys=("table.add_nmds",),
        checklist=("Y04",),
        title="A map in which close rows are similar rows: non-metric multidimensional scaling (NMDS)",
        question="Can I draw my 30 plots on a map, so that plots with similar plants lie close together?",
        idea=(
            "Say you have the Bray-Curtis distances between 30 plots. You want a flat map, with one point for each "
            "plot. Close points should be similar plots. NMDS, non-metric multidimensional scaling, draws such a "
            "map. It uses only the order of the distances, not their size. If plot A is closer to B than to C in "
            "the data, it tries to keep A closer to B on the map. Stress says how badly the map keeps that order. "
            "0 is perfect. Clarke gave a rough guide: below 0.05 excellent, below 0.1 good, below 0.2 usable. "
            "Above 0.2 the map is hard to trust. These are rules of thumb, not tests. NMDS can get stuck in a "
            "poor map. So simplydata starts from a metric map, then from at least 20 random maps. It goes on, "
            "up to 100, until the best map turns up twice, and keeps the best. with_seed= makes the starts the same every time. The axes have no units, "
            "and their turn and signs are arbitrary. Only the closeness of points counts. dimensions= asks for "
            "a map with more axes, which lowers the stress."
        ),
        use_when=(
            "You want a picture of how alike many rows are, from any distance.",
            "Your columns are species counts, and Bray-Curtis or Jaccard suits them.",
            "Only the order of the distances matters to you, not their size.",
        ),
        not_when=(
            "You want the axes to keep the distances themselves, with shares of the differences. Use "
            "table.add_principal_coordinates (this chapter).",
            "The columns are measurements in a few units. Use table.add_principal_components (this chapter).",
            "You want to test whether groups on the map differ. Use table.compare_profiles_of (this chapter).",
            "You have thousands of rows. NMDS is then slow. Use table.add_principal_coordinates (this chapter).",
        ),
        code=("help:table.add_nmds",),
        reading=(
            "The map has a stress of 0.195. By Clarke's guide that is usable, but close to hard to trust. Do "
            "not read much into small details. In the picture, grazed plots lie mostly on the left, and ungrazed "
            "ones on the right. A few grazed plots sit high up, near some ungrazed ones. The seed was 1. In R, "
            "seeds 2 to 5 gave the same stress, so this map is not a lucky start. The first note says simplydata "
            "does not transform the counts. Here the largest count is above 50. So R's metaMDS would by default "
            "take square roots and then rescale them (Wisconsin standardisation), and its map would differ. The "
            "second note is the one of the last entries about totals. In a report, write it like "
            "this. \"An NMDS of Bray-Curtis distances (two dimensions, at least 20 random starts, seed 1) had "
            "a stress of 0.195. Grazed and ungrazed plots lay largely apart.\""
        ),
        references=("kruskal1964", "clarke1993"),
        terms=("NMDS", "stress"),
        further=(
            "Picture a list of how far apart some towns are, with no map. Could you draw the map from the list?",
            "Yes, roughly. Put two towns down. Then place each next town so that the gaps fit the list as well as "
            "you can.",
            "NMDS does this for rows. It does not even need the exact gaps. It only needs to know which pairs are "
            "closer than which.",
            "The map is rarely perfect. Stress says how far it is from perfect. A map with low stress can be "
            "trusted more.",
            "The map has no north. You could turn it or flip it, and nothing would change. Only who is near whom "
            "counts.",
        ),
    ),
    Entry(
        keys=("table.add_principal_coordinates", 'table.add_principal_coordinates measure="aitchison"',
              'table.find_distances_between_rows measure="aitchison"'),
        checklist=("Y12", "AC07"),
        title="A map that keeps the distances: principal coordinate analysis (PCoA) and Aitchison distances",
        question="How do my 24 water samples differ in their resistance genes, drawn on two axes?",
        idea=(
            "Principal coordinate analysis, or PCoA, also draws a map from distances. Unlike NMDS, it keeps the "
            "size of the distances as well as it can. Its first axis, PCo1, shows the largest share of the "
            "differences between rows. PCo2 shows the next largest. With straight-line distances, PCoA gives the "
            "same map as PCA without rescaling (same_scale=False). Bray-Curtis distances, the default, cannot "
            "always be drawn exactly with straight lines, however many axes you use. Then some eigenvalues are "
            "negative. An eigenvalue is the amount of the differences an axis holds. simplydata gives each "
            "axis's share of the positive eigenvalues. When some are negative, a note also gives the share "
            "counted with them, as other packages do. measure=\"aitchison\" is for "
            "counts that are parts of a whole. The reads of each gene are such parts: a sample with more reads "
            "has more of every gene. The Aitchison distance is the straight-line distance between the log ratios "
            "of two rows. The next entries explain log ratios. Zeros have no log, so they are replaced by small "
            "values first. PCoA on Aitchison distances is the PCA of compositional data. find_distances_between_"
            "rows with measure=\"aitchison\" gives the distances themselves."
        ),
        use_when=(
            "You want a map in which the distances keep their size, from any distance.",
            "Your columns are reads or shares, and you want the Aitchison distance (measure=\"aitchison\").",
            "You have many rows, where NMDS would be slow.",
        ),
        not_when=(
            "Only the order of the distances should count. Use table.add_nmds (this chapter).",
            "The columns are measurements in a few units. Use table.add_principal_components (this chapter).",
            "Your columns are counts of plants, and the totals are real amounts. Use the default "
            "measure=\"bray-curtis\" in table.add_principal_coordinates (this chapter).",
        ),
        code=('underneath:table.add_principal_coordinates measure="aitchison"',),
        reading=(
            "The table \"resistome\" holds reads of 14 genes in 24 made-up water samples. 27 of the 336 cells are "
            "zero. They were replaced by estimated small values first, with R's zCompositions. PCo1 shows 43.6 % "
            "of the differences between samples. PCo1 and PCo2 together show 66.1 %. So the map shows about two "
            "thirds of the differences. No eigenvalue is negative, because Aitchison distances are straight "
            "lines. So the map is the PCA of the log ratios. The code keeps only PCo1 and PCo2. A picture of the "
            "two, coloured by site, shows how the samples group. Another way of replacing zeros would move the "
            "map a little. In a report, write it like this. \"A principal coordinate analysis of Aitchison "
            "distances showed 43.6 % of the differences on the first axis, and 66.1 % on the first two. Zeros "
            "were first replaced by the geometric Bayesian multiplicative (GBM) method.\""
        ),
        references=("gower1966", "aitchison1982", "gloor2017"),
        terms=("principal coordinate analysis", "eigenvalue", "compositional data", "Aitchison distance"),
        further=(
            "Think again of a map made from a list of distances between towns. This time you want the gaps on "
            "the map to match the real gaps, not just their order.",
            "Sometimes that cannot be done on flat paper. Picture three towns on a hill and a fourth in a valley. "
            "No flat drawing fits all the gaps exactly.",
            "PCoA does the best it can. It also says how much of the real gaps the flat map shows.",
            "Gene reads bring a twist. A sample that was read more deeply has more of every gene. That is not a "
            "real difference. The Aitchison distance looks only at how the genes compare within each sample.",
        ),
    ),
    Entry(
        keys=("table.add_correspondence_axes", 'table.add_correspondence_axes show="numbers"'),
        checklist=("Y10",),
        title="A map of the rows of a table of counts: correspondence analysis (CA and MCA)",
        question="Which samples have similar mixes of genes, judged by the shares of each gene?",
        idea=(
            "Correspondence analysis, or CA, is made for a table of counts. Each row is turned into its profile: "
            "the share of each column in it. So a sample with many reads and one with few compare fairly. But a "
            "row with a larger total weighs more in finding the axes. CA then draws the rows on axes CA1, CA2 "
            "and so on. Rows with alike profiles lie close. The distance it keeps is the chi-square distance. "
            "It compares two profiles, and weighs the gap in each column by how rare that column is. The total "
            "inertia says how different the profiles "
            "are in all. Each axis holds a share of it, shown by its eigenvalue. CA weighs rare columns strongly. "
            "A gene found in only a few samples can pull the map. CA also suits kinds that each peak somewhere "
            "along one long change, such as plants along a slope. Give columns of groups instead of counts, such as answers to questions, and you get "
            "multiple correspondence analysis, or MCA. show=\"numbers\" gives back the eigenvalues as a table "
            "and leaves the table itself as it was."
        ),
        use_when=(
            "Your columns are counts of kinds in each row, such as reads of genes or species.",
            "You want to compare the rows by their shares, not their totals.",
            "Your columns are groups, such as answers to a survey, and you want a map (MCA).",
        ),
        not_when=(
            "The columns are measurements, not counts. Use table.add_principal_components (this chapter).",
            "Rare kinds should not pull the map. Use table.add_principal_coordinates with its default Bray-Curtis "
            "distances, or with measure=\"hellinger\" (this chapter).",
            "You have two columns of groups and want a test. Use table.compare_counts_of (chapter 6).",
            "You want the axes to follow columns such as temperature. Use test_method=\"canonical "
            "correspondence\" in table.explain_profiles_of (this chapter).",
        ),
        code=("help:table.add_correspondence_axes",),
        reading=(
            "This code uses six genes of the 24 samples. The total inertia is 0.406. CA1 holds 41.4 % of it, "
            "with an eigenvalue of 0.168. CA2 holds 27.1 %, with an eigenvalue of 0.110. So the two axes show "
            "about two thirds of the differences in the profiles. The code adds CA1 and CA2 to the table. A "
            "picture of them, coloured by site, would show how the profiles group. The signs of the axes are "
            "arbitrary. CA compares shares, so a sample's read total does not change its profile. But samples "
            "with more reads weigh more in finding the axes, and here some have many times the reads of others. In a report, write it like this. \"A correspondence analysis of the six genes showed 41.4 % "
            "of the total inertia on the first axis and 27.1 % on the second.\""
        ),
        references=("hill1973b", "terbraak1985"),
        terms=("correspondence analysis", "profile", "chi-square distance", "total inertia",
               "multiple correspondence analysis"),
        further=(
            "Two shops sell bread, milk and eggs. One shop sells ten times as much as the other. Are the shops "
            "alike?",
            "In size, no. But look at the shares. Maybe both sell half bread, a third milk and the rest eggs. In "
            "their mix, they are the same.",
            "Correspondence analysis looks at the mix only. It turns each row into shares first. Then it puts "
            "rows with alike mixes close together on a map.",
            "A rare item can matter a lot here. If only two shops sell honey, those two stand out.",
        ),
    ),
    # ---------------------------------------------------------------- comparing groups on many columns at once
    Entry(
        keys=("table.compare_profiles_of", 'table.compare_profiles_of measure="aitchison"'),
        checklist=("Y05", "H04", "Y07"),
        title="Do groups differ in their make-up: PERMANOVA, with a check of the spread",
        question="Do grazed and ungrazed plots differ in their mix of plants, across all ten plants at once?",
        idea=(
            "Say you want to compare grazed and ungrazed plots on ten plants at once. The make-up of a plot is "
            "its whole set of counts. PERMANOVA compares the make-up of groups through the distances between "
            "rows. It asks how much of the differences between rows lie between the groups. R squared gives that "
            "share. Pseudo-F compares the differences between groups with those within them. The p-value comes "
            "from shuffling the group labels 999 times. It needs no bell shape. PERMANOVA has one weak point. It "
            "also reacts when the groups differ in spread, not in centre. So simplydata always adds a spread "
            "check. It gives each group's average distance to its centre, with a test. For bell-shaped "
            "measurements, the classic test is MANOVA in chapter 5. With two groups, MANOVA gives the same test as "
            "the two-group form of Hotelling's T-squared test. Chapter 3 shows its one-group form. measure=\"aitchison\" suits reads of genes. The plots of "
            "the example lie in three fields. simplydata cannot yet shuffle within fields, so it treats the plots "
            "as independent."
        ),
        use_when=(
            "You want to know whether known groups differ in many columns at once.",
            "The columns are counts of species or genes, or anything with a sensible distance.",
            "The groups are about the same size, so that a difference in spread misleads little.",
            "The rows are independent, such as separate plots or samples.",
        ),
        not_when=(
            "The columns are a few roughly bell-shaped measurements. Use table.compare_averages_of with a list of "
            "columns (MANOVA, chapter 5).",
            "The spread check gives a small p-value, and the groups differ in size. Then PERMANOVA can mislead. "
            "Look at table.add_nmds (this chapter) before you trust it.",
            "You want to know which columns make the difference. Use show=\"contributions\" in "
            "table.compare_profiles_of (this chapter).",
            "You want to explain the make-up by number columns, such as temperature. Use "
            "table.explain_profiles_of (this chapter).",
        ),
        code=("help:table.compare_profiles_of", 'underneath:table.compare_profiles_of measure="aitchison"'),
        reading=(
            "Grazing explains 24.6 % of the differences between the plots (R squared = 0.246, pseudo-F = 9.14). "
            "Say grazed and ungrazed plots truly had the same make-up. Then a difference this big or bigger would turn up "
            "in at most about 1 of 1000 studies (p = 0.001). That is the smallest p-value 999 shuffles can give. "
            "The spread check gives 0.240 for ungrazed and 0.278 for grazed plots. Its p-value is 0.124, so the "
            "data cannot tell whether the spreads differ. Seeds 2 to 4 moved that p-value by about one hundredth. The groups "
            "have 15 plots each, so a difference in spread would mislead PERMANOVA little. The plots lie in three fields. In R, shuffling only "
            "within fields gave the same smallest p-value. The second code compares the 4 sites of the "
            "\"resistome\" table on Aitchison distances. Site explains 53.6 % of the differences (p = 0.001). The "
            "spread check gives p = 0.753, so the data cannot tell whether the sites differ in spread. In a report, write "
            "it like this. \"Grazing explained 24.6 % of the differences in plant make-up (PERMANOVA on "
            "Bray-Curtis distances, pseudo-F = 9.14, p = 0.001, 999 shuffles). The spread did not clearly differ "
            "(p = 0.124).\""
        ),
        references=("anderson2001", "anderson2006", "anderson2013", "hotelling1931"),
        terms=("make-up", "PERMANOVA", "pseudo-F", "spread check"),
        further=(
            "Picture two gardens. Each has many kinds of flowers, in different numbers. Do the two gardens hold "
            "the same mix?",
            "You could compare roses, then tulips, then daisies, one at a time. But that is many tests, and the "
            "mix is about all of them together.",
            "Instead, measure how different each pair of flower beds is. Beds of the same garden should be more "
            "alike than beds of two gardens, if the gardens truly differ.",
            "To see whether the gap is bigger than luck, shuffle the garden labels on the beds. Do it many times. "
            "If the real gap beats nearly all the shuffled ones, luck alone is an unlikely explanation.",
            "One more check is needed. One garden may just be more varied than the other. That can look like a "
            "difference in mix, so the spread is checked too.",
        ),
    ),
    Entry(
        keys=('table.compare_profiles_of test_method="anosim"', 'table.compare_profiles_of show="contributions"'),
        checklist=("Y13",),
        title="Ranks of distances, and which columns add most: ANOSIM and SIMPER",
        question="Do grazed and ungrazed plots differ by ANOSIM too, and which plants add most to the difference?",
        idea=(
            "ANOSIM is an older test of the same question as PERMANOVA. It ranks all the distances between rows. "
            "Then it compares the ranks between groups with the ranks within groups. Its R usually lies between 0 "
            "and 1. At 0 the groups are as different as the rows within them. At 1 they are completely apart. R "
            "can fall below 0, though rarely. Then rows are less alike within groups than between them. This R "
            "is not R squared. ANOSIM is even more thrown by differences in spread than PERMANOVA. It is usually less "
            "able to find a real difference, too. So PERMANOVA is the better first choice. SIMPER answers another "
            "question: which columns add most to the Bray-Curtis difference between two groups? show="
            "\"contributions\" gives each pair of groups, with what each column adds, and a p-value from "
            "shuffles. SIMPER mixes a difference between groups with how variable a column is. Columns with large, "
            "variable counts rise to the top even when the groups do not differ in them. So read SIMPER as a "
            "description, not a test."
        ),
        use_when=(
            "You need ANOSIM to compare with an older study that used it.",
            "You want to know which columns add most to the difference between groups (SIMPER).",
            "The groups are known, and the columns are counts with a sensible distance.",
        ),
        not_when=(
            "You want the main test of whether groups differ. Use table.compare_profiles_of without "
            "test_method= (PERMANOVA, this chapter).",
            "You want to test each column on its own. Use table.compare_averages_of on each column, then "
            "table.add_adjusted_p_value_column (chapter 14).",
            "The samples got very different numbers of reads. SIMPER uses Bray-Curtis on raw counts. Use "
            "measure=\"aitchison\" in table.compare_profiles_of (this chapter).",
        ),
        code=('underneath:table.compare_profiles_of test_method="anosim"',
              'underneath:table.compare_profiles_of show="contributions"'),
        reading=(
            "This code uses the meadow plots again. Plants are real amounts, so Bray-Curtis on raw counts suits "
            "them. ANOSIM R is 0.555 for grazed against ungrazed plots. Say the two kinds of plot did not differ. "
            "Then an R this big or bigger would turn up in at most about 1 of 1000 studies (p = 0.001). The spread check is "
            "the one of the previous entry, with p = 0.124. So the data cannot tell whether the spreads differ. "
            "PERMANOVA gave the same answer in the previous entry. The note about totals comes once for each line of "
            "code; for plants, raw counts are right. SIMPER then lists the plants that add most to the "
            "Bray-Curtis difference. Clover adds most (0.085), then thistle (0.062) and daisy (0.059). Each has "
            "a p-value from shuffles. But SIMPER mixes a difference with how variable a plant is. So read the "
            "list as a description, and test single plants with table.compare_averages_of. In a report, write it "
            "like this. \"ANOSIM separated grazed from ungrazed plots (R = 0.555, p = 0.001, 999 shuffles). By "
            "SIMPER, clover, thistle and daisy added most to the Bray-Curtis difference.\""
        ),
        references=("clarke1993", "anderson2013", "warton2012"),
        terms=("ANOSIM", "SIMPER"),
        further=(
            "Picture again the beds of two gardens. List every pair of beds, from the most alike to the least.",
            "ANOSIM uses only the places on this list. If the pairs from the same garden sit near the top, the "
            "gardens differ.",
            "SIMPER asks a different thing. It splits each gap between two beds into parts, one for each kind of "
            "flower. Then it says which flowers make up most of the gap.",
            "A flower that comes in huge, changing numbers always makes up a big part. That is true even when both "
            "gardens have the same amount of it. So SIMPER describes. It does not test.",
        ),
    ),
    Entry(
        keys=("table.add_axes_that_separate_groups",),
        checklist=("Y08",),
        title="Axes that separate known groups: linear discriminant analysis (LDA)",
        question="Which mix of temperature and salinity best tells the four sites apart?",
        idea=(
            "PCA finds the directions of most spread, with no groups in mind. Linear discriminant analysis, or "
            "LDA, finds the directions that best separate known groups. LD1 separates them most. LD2 does the "
            "best with what is left. The share of the separation says how much each axis does. LDA also gives a "
            "rule that puts a new row in a group. How good is that rule? Testing it on the rows that made it is "
            "too kind. The rule has learned those rows. So simplydata uses leave-one-out. It makes the rule "
            "without one row, then puts that row in a group. It does this for every row. The share it gets right "
            "is a fair guess for new rows. LDA assumes that the groups have about the same spread, and roughly "
            "bell-shaped columns. With many columns and few rows, the axes fit chance. The share right on the rows "
            "that made the rule is then far too high. Leave-one-out gives a lower, more honest share. It stays "
            "honest only if any choice of columns is made again each time. The two-group Hotelling's T-squared "
            "test makes the same assumptions."
        ),
        use_when=(
            "You have known groups and several number columns.",
            "You want the mix of columns that tells the groups apart, or a rule to place new rows.",
            "You have many more rows than columns in each group.",
        ),
        not_when=(
            "There are no known groups. Use table.add_principal_components or table.add_clusters (this chapter).",
            "You want to test whether the groups differ. Use table.compare_averages_of with a list of columns "
            "(chapter 5) or table.compare_profiles_of (this chapter).",
            "You want the chance of each group from a model. Use outcome=\"groups\" in table.explain "
            "(chapter 10).",
            "The columns are counts of species. Use table.compare_profiles_of (this chapter).",
            "The groups differ a lot in spread. LDA then places rows badly. Quadratic discriminant analysis is "
            "not in simplydata yet (R MASS::qda). outcome=\"groups\" in table.explain does not need equal spreads "
            "(chapter 10).",
        ),
        code=("help:table.add_axes_that_separate_groups",),
        reading=(
            "LD1 does 99.6 % of the separation, and LD2 only 0.4 %. So one mix of temperature and salinity does "
            "nearly all the work. Leave-one-out put 100.0 % of the 24 samples in the right site. Always guessing "
            "the largest group would get 25.0 %. The table shows no mistakes at all. This is a very easy case. "
            "Hospital effluent is warm and fresh, and the fjord is cold and salty. Any rule would find that. But "
            "the sites differ in spread too. Salinity varies about 25 times more at sea than in the treatment "
            "plant. That breaks the assumption of equal spread badly. With such clear groups it changes "
            "little, but the axes should not be read too finely. The prior chances are the group shares, 0.25 "
            "each. In a report, write it like this. \"Linear discriminant analysis of temperature and salinity "
            "placed all 24 samples in their site under leave-one-out.\""
        ),
        references=("fisher1936", "venables2002", "rencher2012"),
        terms=("linear discriminant analysis", "leave-one-out"),
        further=(
            "Picture red and blue marbles scattered on a table. You want to draw one straight line that keeps "
            "the reds on one side and the blues on the other.",
            "Some lines work better than others. The best line is the one that splits the colours most cleanly.",
            "LDA finds that line, even when there are many columns and many colours.",
            "Then you want to know how good the line is. Checking it on the same marbles is too kind. So you hide "
            "one marble, draw the line without it, and see where the hidden marble falls. You do that for every "
            "marble.",
        ),
    ),
    Entry(
        keys=("table.explain_profiles_of", "table.explain_profiles_of allowing_for=",
              'table.explain_profiles_of measure="hellinger"',
              'table.explain_profiles_of test_method="canonical correspondence"'),
        checklist=("Y11",),
        title="How much number columns explain of the make-up: redundancy analysis (RDA, db-RDA, CCA)",
        question="How much of the differences in genes between samples go with temperature and salinity?",
        idea=(
            "PERMANOVA tests known groups. explain_profiles_of uses number columns instead, such as temperature. "
            "It asks how much of the differences in make-up they explain. This is redundancy analysis, or RDA. "
            "It is like a regression, with a whole make-up as the outcome. The adjusted R squared gives the share "
            "explained, allowing for the number of columns. The p-values come from shuffling. Each column is "
            "tested after all the others. By default, simplydata uses distance-based RDA on Bray-Curtis distances. "
            "measure=\"hellinger\" first takes the square roots of the shares in each row. That is the Hellinger "
            "transformation, which suits counts with many zeros. test_method=\"canonical correspondence\" gives "
            "canonical correspondence analysis. It works on the shares, like CA. allowing_for= takes out a column "
            "first, such as site, and asks what is left for the others. Columns that overlap strongly share what "
            "they explain. Each one's own test is then weak. The data are observed, so a link is not a cause."
        ),
        use_when=(
            "Your outcome is a make-up, such as counts of genes or species.",
            "You have number columns that may explain it, such as temperature or depth.",
            "You want the share of the make-up they explain, and a test of each one.",
        ),
        not_when=(
            "The explaining column is a set of groups only. Use table.compare_profiles_of (this chapter).",
            "The outcome is one number column. Use table.explain (chapter 8).",
            "You only want to know whether two sets of distances go together. Use "
            "table.find_correlation_between_profiles (this chapter).",
            "You chose measure=\"euclidean\" for raw counts. The double zeros then mislead. Use "
            "measure=\"hellinger\" in table.explain_profiles_of (this chapter).",
        ),
        code=('underneath:table.explain_profiles_of measure="hellinger"',),
        reading=(
            "Temperature and salinity together explain 33.7 % of the differences in make-up, after adjusting. "
            "Before adjusting it is 39.5 %. Say these columns had no link with the make-up. Then a link this "
            "strong or stronger would turn up in at most about 1 of 1000 studies (p = 0.001). Each column is then tested after "
            "the other. Temperature has pseudo-F = 2.59. Say it had no link once salinity is allowed for. Then a "
            "link this strong or stronger would turn up in about 5 of 100 studies (p = 0.046). Salinity has pseudo-F = 1.51 "
            "and p = 0.189. So the data cannot tell whether salinity has a link of its own. In these sites, temperature and salinity go together. So most of what they explain, they "
            "explain together. Neither can claim it alone. The Hellinger shares make the read totals of the "
            "samples matter much less. The 24 samples come from four sites, six each. Temperature and salinity "
            "differ mostly between sites. The shuffles treat the 24 samples as independent, so these p-values "
            "are too small. simplydata cannot yet shuffle within sites. So read the 33.7 % as a description: "
            "it largely says that the sites differ. In a report, write it like this. \"Temperature and salinity explained "
            "33.7 % of the variation in gene make-up (RDA on Hellinger-transformed counts, adjusted R squared). The "
            "24 samples came from only four sites, so this is a description, without a p-value.\""
        ),
        references=("legendre1999", "legendre2001", "terbraak1986", "peresneto2006"),
        terms=("redundancy analysis", "Hellinger transformation", "canonical correspondence analysis"),
        further=(
            "Think of a choir. Each singer's voice is one column, and the whole sound is the make-up.",
            "Now the hall gets warmer and the air gets drier. Does the sound change with them?",
            "This method asks how much of the change in the whole sound goes with heat and dryness. It gives a "
            "share, like the R squared of a regression line.",
            "When heat and dryness always change together, you cannot tell which one does the work. Each one "
            "alone then looks weak, even when the pair is strong.",
        ),
    ),
    Entry(
        keys=("table.find_correlation_between_profiles",
              'table.find_correlation_between_profiles test_method="procrustes"'),
        checklist=(),
        title="Do two sets of differences go together: the Mantel test and Procrustes analysis",
        question="Are samples with very different genes also samples with very different water?",
        idea=(
            "Say you have two sets of columns about the same rows: genes, and water chemistry. Turn each set into "
            "distances between rows. The Mantel test correlates the two tables of distances. A high Mantel r "
            "means that rows far apart in genes are also far apart in water. The p-value comes from shuffling "
            "the rows of one table. Mantel answers a question about distances. It does not say which gene goes "
            "with which part of the water. It is also weak: a real link in the raw columns often gives only a "
            "small Mantel r. So use it only when your question is about distances, such as distance in space. "
            "test_method=\"procrustes\" draws a map of the rows from each set. Then it turns and scales one map "
            "to fit the other as well as it can. The Procrustes correlation says how well they match. It has more "
            "power than Mantel: it often finds a real match that Mantel misses. measure= sets the distance of first=. second= gets straight-line "
            "distances on the same scale, unless it holds counts too."
        ),
        use_when=(
            "Your question is about distances, such as whether nearby sites have alike genes.",
            "You have two sets of columns about the same rows, and want to know if their patterns match.",
            "You want to compare two maps of the same rows (Procrustes).",
        ),
        not_when=(
            "You want to know how much the water explains of the genes. Use table.explain_profiles_of "
            "(this chapter).",
            "You want to link single columns. Use table.find_correlation_between (chapter 7).",
            "Both sets are a few measurements. Use table.find_correlation_between with two lists for the "
            "canonical correlation (this chapter).",
        ),
        code=("underneath:table.find_correlation_between_profiles",
              'underneath:table.find_correlation_between_profiles test_method="procrustes"'),
        reading=(
            "The genes get Aitchison distances (measure=\"aitchison\"), because their read totals differ a lot. "
            "Their zeros are replaced first, as in the PCoA entry. The line about second= says that temperature "
            "and salinity get straight-line distances, after each is put on the same scale. The Mantel r is "
            "0.483. Say the two sets of differences were unrelated. Then a correlation this big or bigger would turn up in "
            "at most about 1 of 1000 studies (p = 0.001). So samples that differ in genes also tend to differ in "
            "water. The note says this is about distances, not single genes. The Procrustes correlation is 0.713, "
            "also with p = 0.001. The two maps match fairly well. But the 24 samples come from four sites, and "
            "the shuffles treat them as independent. In R, shuffling only within sites gave the Mantel test a "
            "p-value of 0.68. So these numbers mostly say that the four sites differ. In a report, write it like "
            "this. \"Differences in genes (Aitchison distances) went with differences in temperature and "
            "salinity (Mantel r = 0.483, Procrustes correlation 0.713; p = 0.001 with 999 free shuffles). Most "
            "of both sets of differences lay between the four sites.\""
        ),
        references=("legendre2015", "peresneto2001"),
        terms=("Mantel test", "Procrustes analysis"),
        further=(
            "Picture two maps of the same towns. One map puts towns close when they have alike weather. The other "
            "puts towns close when people speak alike.",
            "Do the two maps look the same? If towns with alike weather also speak alike, they would.",
            "One way to check is to compare every pair of towns on both maps. Another is to lay one map over the "
            "other, turning it until it fits best.",
            "Both only say whether the maps match. They do not say why, or which part of the weather matters.",
        ),
    ),
    # ---------------------------------------------------------------- diversity and compositions
    Entry(
        keys=("table.add_diversity_columns", 'table.add_diversity_columns show="hill numbers"'),
        checklist=("Y16",),
        title="How many kinds, and how even: richness, Shannon and Simpson diversity, and Hill numbers",
        question="How many different genes does each sample hold, and how evenly are its reads spread over them?",
        idea=(
            "Diversity has two sides. Richness is the number of kinds present. Evenness is how equally the counts "
            "spread over them. A sample with 14 genes, one of which has nearly all the reads, is rich but not "
            "even. Shannon diversity mixes both, using logs of the shares. Simpson's index is the chance that two "
            "reads drawn at random are of different genes. These two numbers are hard to compare. Hill numbers "
            "put them on one scale: a number of equally common kinds. Hill number 0 is the richness. Hill number "
            "1 comes from Shannon, and counts kinds by their share. Hill number 2 comes from Simpson, and counts "
            "mostly the common kinds. Each is an effective number of kinds. show=\"hill numbers\" adds the three. "
            "Richness depends on how many counts a row has. A sample with more reads finds more rare genes. So "
            "compare richness at the same total, which the next entry explains."
        ),
        use_when=(
            "Your columns are counts of kinds, such as species or genes, in each row.",
            "You want one number for how diverse each row is, to compare or to model.",
            "You want numbers you can compare across orders of diversity (Hill numbers).",
        ),
        not_when=(
            "The rows have very different totals, and you compare richness. Use at_total_count= in "
            "table.add_diversity_columns (this chapter).",
            "You want the number of kinds that sampling has not found yet. Use show=\"chao1\" in "
            "table.add_diversity_columns (this chapter).",
            "You want to compare whole make-ups, not one number. Use table.compare_profiles_of (this chapter).",
        ),
        code=("underneath:table.add_diversity_columns", 'underneath:table.add_diversity_columns show="hill numbers"'),
        reading=(
            "The samples hold on average 12.9 of the 14 genes, from 11 to 14. Shannon diversity averages 1.99. "
            "On average, each sample is as diverse as 7.4 equally common genes. Simpson's index averages 0.83. "
            "Two reads drawn at random are of different genes 83 times in 100. On average, each sample is as "
            "diverse as 6.1 equally common genes. The second code gives the three Hill numbers: 12.9, 7.4 and "
            "6.1. They fall from left to right. Hill numbers never rise with the order, and stay equal only "
            "when all kinds are equally common. The gap says the reads are spread unevenly: a few genes hold many of them. The "
            "note warns that the samples have from 1,285 to 59,389 reads. So each sample's richness should not be "
            "compared with another's as it is. In a report, write it like this. \"On average the samples "
            "held 12.9 genes, with a Shannon diversity of 1.99 (on average 7.4 effective genes) and a Simpson index of "
            "0.83.\""
        ),
        references=("hill1973", "jost2006", "shannon1948", "simpson1949"),
        terms=("richness", "evenness", "Shannon diversity", "Simpson's index", "Hill number",
               "effective number of kinds"),
        further=(
            "Two woods each have ten kinds of tree. In the first wood, each kind makes up a tenth of the trees. "
            "In the second, one kind makes up nearly all of them.",
            "Both woods have the same number of kinds. But the first one feels far more mixed. A walk there shows "
            "you many kinds. A walk in the second shows you mostly one.",
            "So a good measure looks at two things. How many kinds are there, and how fairly are the trees shared "
            "among them?",
            "One handy way to say it is this. The second wood is as mixed as a wood with, say, two equally common "
            "kinds. That is easy to picture and to compare.",
        ),
    ),
    Entry(
        keys=("draw_richness_curves", "table.add_diversity_columns at_total_count=",
              'table.add_diversity_columns show="chao1"'),
        checklist=(),
        title="Richness at the same sampling effort: rarefaction, richness curves and Chao1",
        question="One sample got many more reads than another. How do I compare their numbers of genes fairly?",
        idea=(
            "The more you sample, the more kinds you find. A sample with 50,000 reads finds rare genes that one "
            "with 1,000 reads misses. So raw richness rewards effort. Rarefaction answers a fair question: how "
            "many kinds would each sample show at the same total count? at_total_count= gives the expected "
            "richness at that total. It is the expected value, worked out by a formula, not by drawing at random. A "
            "row with fewer counts "
            "than the total is left empty. The richness curve draws this for every total, one curve per row. A "
            "curve that still climbs at its end would find more kinds with more counts. A flat curve has found "
            "most of what is there. Chao1 looks the other way. It estimates how many kinds there are in all, "
            "seen and unseen. It leans on the kinds seen once or twice. Many such kinds mean many kinds still "
            "unseen. Chao1 is a lower bound: the true number can be higher. Rarefying by random draws throws "
            "counts away. McMurdie and Holmes advise against it before testing single genes. The expected "
            "value used here draws nothing. But it still judges every sample at the smallest total."
        ),
        use_when=(
            "Your rows are samples with very different numbers of counts.",
            "You want to compare richness at the same sampling effort.",
            "You want to know whether more sampling would find more kinds.",
            "The values are raw whole counts, not shares or normalised numbers.",
        ),
        not_when=(
            "Your values are shares or normalised numbers. Rarefaction and Chao1 need raw counts. Use "
            "table.add_diversity_columns without show= (this chapter).",
            "You want to test whether whole make-ups differ. Use table.compare_profiles_of with "
            "measure=\"aitchison\" (this chapter).",
            "Your sample has almost no kinds seen once or twice. Chao1 then adds nothing to the richness. Use "
            "at_total_count= in table.add_diversity_columns (this chapter).",
        ),
        code=("underneath:draw_richness_curves", "underneath:table.add_diversity_columns at_total_count=",
              'underneath:table.add_diversity_columns show="chao1"'),
        reading=(
            "The first line describes the richness curves of the 24 samples. The smallest total is 1,285 reads. "
            "It suggests comparing richness at that total or below. The code draws the curves but does not save "
            "them. The second code asks for the expected richness at 1,285 reads, so every sample is kept. It "
            "averages 11.9, against 12.9 seen in the same 24 samples. So part of the richness seen comes from "
            "deeper reading. The third code gives Chao1. It averages 12.9 genes, almost the same as seen. A few "
            "samples have a gene seen only once, so Chao1 adds a little there. It is a lower bound, so the true "
            "number can be higher. With 14 genes and thousands of reads, nearly every gene is found. With rare "
            "species in small samples, Chao1 would add more. In a report, write it like this. \"At 1,285 reads, "
            "the expected richness averaged 11.9 genes (rarefaction). Chao1 suggested few or no unseen genes.\""
        ),
        references=("hurlbert1971", "chao1987", "chao2014", "mcmurdie2014"),
        terms=("rarefaction", "richness curve", "Chao1"),
        further=(
            "Two people go bird-watching. One watches for an hour, the other for a whole day. The second sees "
            "more kinds of birds. That does not mean the second wood has more kinds.",
            "To be fair, ask how many kinds each would have seen in the same hour. That is the idea of a fair "
            "comparison at the same effort.",
            "Another question is how many kinds were missed. If you saw many kinds only once, more are probably "
            "hiding. If you saw every kind many times, you probably found nearly all.",
            "Such a guess is a floor, not a ceiling. There could always be more.",
        ),
    ),
    Entry(
        keys=("table.add_log_ratio_columns", 'table.add_log_ratio_columns test_method="alr"',
              'table.add_log_ratio_columns test_method="ilr"',
              'table.add_log_ratio_columns zeros_replaced_by="adding 1"'),
        checklist=("AC06",),
        title="Parts of a whole: log-ratio columns (clr, alr, ilr) and replacing zeros",
        question="My gene reads depend on how deeply each sample was read. How do I compare the genes fairly?",
        idea=(
            "Say a sample got twice as many reads. Every gene then gets about twice as many reads. The counts tell "
            "you only how genes compare within a sample. Such data are compositional: parts of a whole. Shares "
            "that add to a fixed total give false links. If one share goes up, the others must go down. So two "
            "genes can look linked when they are not. Log ratios fix this. The clr, the centred log ratio, is the "
            "log of each value over the row's geometric mean. Above 0 means more than the row's typical gene. "
            "test_method=\"alr\" divides by one gene you choose, with against=. test_method=\"ilr\" gives "
            "columns that suit later methods, but each is hard to read on its own. Zeros have no log. So "
            "simplydata replaces them first by estimated small values. zeros_replaced_by=\"adding 1\" adds 1 to "
            "every count instead. The choice changes the answer, most of all when zeros are common."
        ),
        use_when=(
            "Your columns are parts of a whole, such as reads of genes, shares of a budget or minerals in a rock.",
            "The totals of the rows say nothing, or come from the way you measured.",
            "You want correlations, PCA or models on such parts.",
        ),
        not_when=(
            "The totals are real amounts that matter, such as plants in a plot. Use the counts with "
            "measure=\"bray-curtis\" (this chapter).",
            "You only want distances or a test on log ratios. Use measure=\"aitchison\" in "
            "table.compare_profiles_of (this chapter), which does it itself.",
            "Your outcome is one share between 0 and 1. Use outcome=\"shares\" in table.explain (chapter 10).",
            "Most cells are zero. Any replacement then decides much of the answer. Use measure=\"jaccard\" in "
            "table.find_distances_between_rows (this chapter).",
        ),
        code=("underneath:table.add_log_ratio_columns",
              'underneath:table.add_log_ratio_columns zeros_replaced_by="adding 1"'),
        reading=(
            "27 of the 336 cells are zero. The first code replaces them with estimated small values, by the GBM "
            "method of R's zCompositions. Then it adds 14 clr columns, one per gene. The counts stay in the "
            "table. The code keeps the clr columns only. The second code adds 1 to every count instead. The note "
            "says the answer depends on that 1. Compare the two tables cell by cell. The choice moves the cells "
            "that were zero most. A gene with a zero gets a very low clr either way. How low depends on "
            "the method. The next line points to measure=\"aitchison\". It does the log ratios inside the other "
            "words. In a report, write it like this. \"Zero counts (27 of 336) were replaced by the "
            "geometric Bayesian multiplicative method, and the counts were turned into centred log ratios.\""
        ),
        references=("aitchison1982", "egozcue2003", "martinfernandez2015", "lubbe2021"),
        terms=("log ratio", "centred log ratio", "zero replacement", "pseudocount"),
        further=(
            "Picture a cake cut into slices for some friends. If one friend gets a bigger slice, someone else "
            "must get less. The slices are tied together by the size of the cake.",
            "So if you look at the slices alone, you will find false links. It will look as if one friend's "
            "slice shrinks whenever another's grows.",
            "The way out is to compare slices with each other, not with the whole. How many times bigger is "
            "Ann's slice than Ben's? Such a ratio does not care how big the cake was.",
            "A friend with no slice at all is a problem. You cannot divide by nothing. So you give them a tiny "
            "crumb first. How big the crumb is changes the answer, sometimes a lot.",
        ),
    ),
]
