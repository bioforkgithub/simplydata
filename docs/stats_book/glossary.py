"""The glossary of "Statistics with simplydata": every statistics term of the book, in plain words.

Each term has one or two plain sentences, the chapter where the book first explains it, and, when the book teaches
it under an everyday name, the textbook name it is paired with once (the sampling "wobble" of an average is what
textbooks call its standard error). An entry lists the terms it explains in its `terms` field; tests/test_stats_book.py
checks that each of them is here, and that the textbook name of a term appears exactly once in the written chapters,
next to the everyday name. Terms are added with the chapter that explains them; the book prints the terms of the
chapters already written.
"""

from __future__ import annotations

from typing import NamedTuple


class Term(NamedTuple):
    plain: str          # one or two short sentences, in everyday words
    chapter: int        # the chapter that first explains it
    textbook: str = ""  # the textbook name, when the book uses an everyday name


TERMS: dict[str, Term] = {
    # chapter 7: correlation, lines and curves
    "correlation": Term("A number from -1 to 1 for how closely two columns go up or down together. 0 means no "
                        "link of that kind.", 7),
    "Pearson's r": Term("The usual correlation. It measures how close the dots lie to a straight line.", 7),
    "Spearman's rho": Term("Pearson's r worked out on the ranks of the values instead of the values.", 7),
    "Kendall's tau": Term("A correlation from pairs of rows: the share of pairs in the same order in both columns "
                          "minus the share in the opposite order.", 7),
    "Somers' d": Term("A one-way measure for ordered groups: how well the order of one column predicts the order "
                      "of the other.", 7),
    "Goodman and Kruskal's gamma": Term("A measure for ordered groups that counts pairs in the same and in the "
                                        "opposite order, and leaves tied pairs out.", 7),
    "correlation table": Term("A square table with the correlation of every pair of columns.", 7),
    "robust covariance": Term("A covariance worked out so that a few far-out rows pull it little.", 7),
    "partial correlation": Term("The correlation of two columns that is left after taking out what both share "
                                "with a third column.", 7),
    "Fisher's z test": Term("A test of whether two correlations from two separate groups differ.", 7),
    "Chatterjee's xi": Term("A measure from 0 to 1 of how well one column follows from another, in any shape.",
                            7),
    "multiscale graph correlation": Term("A measure of any kind of link between two columns, straight or not, "
                                         "with a p-value from shuffling.", 7),
    "least-squares line": Term("The straight line that makes the squared up-and-down distances of the dots from "
                               "it as small as possible.", 7),
    "slope": Term("How much the line goes up when the column across goes up by one.", 7),
    "intercept": Term("Where the line crosses the value 0 of the column across.", 7),
    "residual": Term("The up-and-down distance of a dot from the line or curve fitted through the dots.", 7),
    "R squared": Term("The share of the differences in one column that a line or curve explains, from 0 to 1.", 7),
    "extrapolation": Term("Using a line or curve beyond the range of the data. It often goes wrong.", 7),
    "confidence band": Term("A shaded band around a line that shows where the true line could lie.", 7),
    "standardised major axis": Term("A line for two columns that both carry error, when neither predicts the "
                                    "other.", 7),
    "Deming regression": Term("A line for comparing two ways to measure the same thing, when both carry error.",
                              7),
    "Passing-Bablok regression": Term("A line from ranks for comparing two measuring methods. Outliers pull it "
                                      "little.", 7),
    "Theil-Sen line": Term("A straight line whose slope is the middle one of the slopes between every pair of "
                           "dots. Outliers pull it little.", 7),
    "bend": Term("A point where a line changes its slope.", 7, textbook="breakpoint"),
    "Davies' test": Term("A test of whether a line bends at all, which allows for the data choosing the bend.", 7),
    "polynomial curve": Term("A curve made of powers of one column, such as hours and hours times hours.", 7),
    "isotonic regression": Term("The closest curve to the dots that only goes up, or only goes down.", 7),
    "nonlinear least squares": Term("Fitting the numbers in a formula of your own by making the squared "
                                    "distances of the dots from the curve as small as possible.", 7),
    "self-starting curve": Term("A curve of a known shape that finds its own starting values from the data.", 7),
    "logistic growth curve": Term("An S-shaped curve that rises slowly, then fast, then levels off.", 7),
    "dose-response curve": Term("A curve of how a response changes as the dose of something rises.", 7),
    "ED50": Term("The dose that gives half of the full effect.", 7),
    "log scale": Term("An axis on which each step multiplies by the same amount, so that a ratio of 2 and of 0.5 "
                      "lie the same distance from 1.", 7),
    "LOWESS": Term("A smooth line made of many small straight lines, each fitted to the nearest dots.", 7),
    "LOESS": Term("A smooth line made of small curves fitted to the nearest dots. It can show a band.", 7),
    "smoothing spline": Term("A smooth curve that balances staying close to the dots against bending too much.",
                             7),
    "Box-Cox power": Term("The power to raise values to, such as 0.5 for the square root, that makes them closest "
                          "to bell-shaped.", 7),
    "semi-partial correlation": Term("The correlation of one column with what is left of another, once a third column is taken out of that other column only. It is also called the part correlation.", 7),
    "polychoric correlation": Term("The correlation of two hidden bell-shaped scales behind two columns of ordered groups.", 7),
    "tetrachoric correlation": Term("The polychoric correlation of two yes-or-no columns.", 7),
    "polyserial correlation": Term("The correlation of a number column with the hidden bell-shaped scale behind a column of ordered groups.", 7),
    "biserial correlation": Term("The polyserial correlation of a number column with a yes-or-no column.", 7),
    # chapter 1: describing data
    "frequency table": Term("A list of each value of a column with how many rows have it.", 1),
    "cross table": Term("A table that counts the rows of each pair of groups of two columns, such as each shop with "
                        "each kind of fruit.", 1),
    "summary table": Term("A table of several summaries, such as the count, average and standard deviation, with one "
                          "line for each group.", 1),
    "average": Term("The sum of the values divided by how many there are. One very large value pulls it.", 1),
    "median": Term("The middle value when the values are sorted: half lie below it and half above.", 1),
    "most common value": Term("The value that turns up most often in a column.", 1),
    "lopsided": Term("Values are lopsided when a few of them lie far out on one side, such as long waiting times.",
                     1, textbook="skewed"),
    "spread": Term("How far the values lie from each other and from their middle.", 1),
    "range": Term("The biggest value minus the smallest.", 1),
    "standard deviation": Term("Roughly, the typical distance of a value from the average. simplydata divides by "
                               "the number of values minus one.", 1),
    "variance": Term("The standard deviation times itself. Its unit is squared.", 1),
    "bell-shaped": Term("Values are bell-shaped when most lie near the middle and fewer further out, the same on "
                        "both sides.", 1),
    "percentile": Term("The value below which a given percent of the values lie: 90 % of the values lie below the "
                       "90th percentile.", 1),
    "quartile": Term("The 25th or the 75th percentile: they cut off the lowest and the highest quarter of the "
                     "values.", 1),
    "middle half": Term("The values between the two quartiles. Its width is a spread that ignores the extreme "
                        "quarter at each end.", 1, textbook="interquartile range"),
    "bin": Term("A stretch of a scale, such as 2 to 4 hours, that values are sorted into for counting.", 1),
    "trimmed average": Term("The average after cutting a share of the lowest and the highest values.", 1),
    "winsorised average": Term("The average after the lowest and highest values are set to the nearest value "
                               "kept.", 1),
    "geometric mean": Term("The average for values that multiply, such as growth factors: multiply the values, "
                           "then take the root.", 1),
    "harmonic mean": Term("The average for rates, such as speeds over the same distance.", 1),
    "coefficient of variation": Term("The standard deviation divided by the average: a spread without units.", 1),
    "median absolute deviation": Term("The median distance of the values from their median, a spread that extreme "
                                      "values hardly move. simplydata scales it to match the standard deviation of "
                                      "bell-shaped values.", 1),
    "skewness": Term("A number for how lopsided the values are: 0 for values the same on both sides, above 0 when "
                     "the long side is on the right.", 1),
    "kurtosis": Term("A number for how heavy the tails are. simplydata gives the excess kurtosis, 0 for a bell "
                     "shape.", 1),
    "tails": Term("The far ends of a set of values, where the rare low and high values lie.", 1),
    "weight": Term("How much a row counts in a summary, such as how many pieces one sale stands for. In a survey, "
                   "it is how many rows of the population one row stands for.", 1),
    "z-score": Term("How many standard deviations a value lies above (or, below 0, under) the average.", 1),
    "outlier": Term("A value far from the others. It may be an error or a real, unusual value.", 1),
    "Likert scale": Term("Answers in ordered steps, such as from strongly disagree to strongly agree.", 1),
    "histogram": Term("A chart that sorts values into bins and draws a bar for each, as tall as its count.", 1),
    "box plot": Term("A chart of the median, the middle half as a box, whiskers to the last values inside the "
                     "fences, and dots for the values beyond.", 1),
    "Q-Q plot": Term("A chart of the sorted values against where they would lie if they were bell-shaped. "
                     "Bell-shaped values lie close to a straight line.", 1),
    "density curve": Term("A smooth outline of where the values crowd together, made by adding a small bump for "
                          "each value.", 1),
    "bandwidth": Term("The width of the bumps that make a density curve: small shows every wiggle, large smooths "
                      "them away.", 1),
    "cumulative share": Term("For each value, the share of values at or below it, climbing from 0 to 1.", 1,
                             textbook="empirical distribution function"),
    "side histograms": Term("Small histograms of each column along the edges of a dot chart.", 1),
    "pairs chart": Term("A grid of dot charts, one for each pair of columns, with each column's own shape on the "
                        "diagonal.", 1),
    "error bar": Term("A line above and below a point or a bar. It can show a standard deviation, how sure we are "
                      "of an average, or a confidence interval, so the caption must say which.", 1),
    "empty cell": Term("A cell with no value: missing, not a number, or only spaces.", 1, textbook="missing value"),
    "pattern of empty cells": Term("A set of columns that are empty together in one row.", 1),
    "complete case": Term("A row with no empty cell in the columns used.", 1),
    "filling": Term("Putting one value into each empty cell, such as the median or the value above.", 1,
                    textbook="single imputation"),
    # chapter 2: probability and distributions
    "distribution": Term("A rule that says how likely each value, or each stretch of values, is.", 2),
    "chance": Term("How often something would happen in the long run, from 0 % (never) to 100 % (always). In a "
                   "Bayesian answer (chapter 21), it is how sure you may be, given the data, the model and the prior.", 2,
                   textbook="probability"),
    "density": Term("The height of a distribution's curve at a value. It shows where values crowd; it is not a "
                    "chance, which is an area under the curve.", 2),
    "family": Term("A set of distributions with the same kind of shape, such as all bell shapes. The parameters "
                   "pick one member.", 2),
    "parameter": Term("One of the few numbers that pick one member of a family, such as the average and the "
                      "standard deviation of a normal distribution.", 2),
    "normal distribution": Term("The bell-shaped family, picked by its average and its standard deviation.", 2),
    "percentile of a distribution": Term("The value with a given chance below it, such as the 95th percentile "
                                         "with 95 % below it.", 2),
    "cut-off": Term("A value with a chosen chance beyond it, such as 2.5 % above it. Tests compare their answers "
                    "with cut-offs.", 2, textbook="critical value"),
    "middle range": Term("The values between two cut-offs that leave the same small chance at each end, such as "
                         "the middle 95 %.", 2),
    "binomial distribution": Term("The chances of each number of successes in a fixed number of tries, each "
                                  "with the same chance of success.", 2),
    "t distribution": Term("A bell shape with heavier tails, picked by its degrees of freedom. Many tests use "
                           "it.", 2),
    "gamma distribution": Term("A family of values above 0 with a long tail to the right, such as waiting "
                               "times.", 2),
    "random numbers": Term("Numbers drawn by the computer so that they follow a chosen distribution.", 2),
    "seed": Term("The starting number of random numbers. The same seed gives the same numbers again.", 2),
    "simulation": Term("Learning about a distribution or a method by drawing many random numbers and looking at "
                       "the results.", 2),
    "joint distribution": Term("A distribution of several values at once, such as height and weight. It also "
                               "says how they go together.", 2),
    "covariance": Term("A number for how two values move together: above 0 when they tend to rise together.", 2),
    "multinomial distribution": Term("The chances of each set of counts when a number of tries fall into three "
                                     "or more groups.", 2),
    "mixture": Term("A distribution made of two or more distributions, each with a share, such as two groups in "
                    "one column.", 2),
    "truncated distribution": Term("A distribution cut off at one or both ends, for values that cannot pass a "
                                   "limit.", 2),
    "transformed distribution": Term("The distribution of a function of a value, such as its log, worked out "
                                     "from the distribution of the value.", 2),
    "order statistic": Term("The value at a given place when several values are sorted, such as the smallest "
                            "of 5.", 2),
    "lognormal distribution": Term("A family of values above 0 whose logs are bell-shaped.", 2),
    "fitting": Term("Choosing the parameters of a distribution or a model so that it matches the data as well "
                    "as possible.", 2),
    "maximum likelihood": Term("The usual way of fitting: the parameters under which the data seen are most "
                               "likely.", 2),
    "log-likelihood": Term("The log of how likely the data are under a fitted distribution. It is only "
                           "compared between fits to the same values.", 2),
    "censored value": Term("A value you only know to lie above (or below) a limit, such as the time of a "
                           "patient still alive at the end of a study.", 2),
    "detection limit": Term("The smallest amount a lab method can measure. Below it, the lab reports only "
                            "\"below the limit\".", 2),
    "Weibull distribution": Term("A family of times until an event, with values above 0.", 2),
    "AIC": Term("A score for comparing fits to the same values: minus twice the log-likelihood, plus 2 for each "
                "parameter. Lower is better.", 2),
    "kernel density": Term("A smooth distribution made from the data by putting a small bump on each value.", 2),
    "Wasserstein distance": Term("How far the values of one group must move, on average, to match the other "
                                 "group, in the units of the values.", 2),
    "energy distance": Term("A distance between two groups' values from the gaps between values within and "
                            "across the groups. 0 means the same values.", 2),
    "list of every outcome": Term("Every way a chance event can turn out, such as the 36 ways two dice can land.", 2, textbook="sample space"),
    "Venn diagram": Term("Circles that overlap, one for each set. The overlap holds what the sets share.", 2),
    "subset": Term("Any group taken from a set of things. It may hold none of them, some of them or all of them.", 2),
    "list of every subset": Term("Every group that can be taken from a set of things, from the empty group to the "
                                 "whole set. A set of n things has 2 to the power n subsets.", 2,
                                 textbook="power set"),
    "length of a curve": Term("How long a curve is between two points, as a string laid along it would measure.", 2,
                              textbook="arc length"),
    # chapter 3
    "sample": Term("The rows you measured: a few of the people or things you want to learn about.", 3),
    "population": Term("All the people or things you want to learn about, of which your rows are a sample.", 3),
    "wobble": Term("How much a number worked out from a sample, such as an average, would move if you took another "
                   "sample of the same size. Bigger samples wobble less.", 3, textbook="standard error"),
    "confidence interval": Term("A range of values for the population that are in line with the sample. A 95 % "
                                "interval holds the true value in about 95 of 100 studies.", 3),
    "t interval": Term("The usual confidence interval of an average: the average plus and minus about two "
                       "wobbles, from the t distribution.", 3),
    "bootstrap": Term("Finding the wobble of a summary by drawing the rows again at random, with replacement, many "
                      "times.", 3),
    "resample": Term("One draw of the bootstrap: as many rows as you have, drawn at random, each one put back after "
                     "it is drawn.", 3),
    "test": Term("A method that supposes there is nothing to find, and asks how surprising the data would then "
                 "be.", 3),
    "starting claim": Term("The claim a test starts from: that there is nothing to find, such as no gap from the "
                           "number chosen.", 3, textbook="null hypothesis"),
    "p-value": Term("How often data this far from the starting claim (the null hypothesis), or further, would turn "
                    "up by chance alone if the claim were true. It is not the chance that the claim is true.", 3),
    "t-test": Term("A test that measures a gap between averages in wobbles, and compares it with the t "
                   "distribution.", 3),
    "degrees of freedom": Term("A number that picks the member of a test's family, such as t or chi-square. It "
                               "often grows with the number of rows.", 3),
    "z-test": Term("A test like the t-test, for when the spread is known beforehand; it uses the bell shape "
                   "instead of t.", 3),
    "Cohen's d": Term("The gap divided by the standard deviation. It tells how big the gap is, whatever the "
                      "units.", 3),
    "false alarm": Term("A small p-value when there is nothing to find. Each extra test is one more chance of "
                        "one.", 3),
    "Hotelling's T-squared test": Term("The t-test for several columns at once. It asks whether their "
                                       "averages, together, are the numbers given.", 3),
    "exact binomial test": Term("A test of one percent that adds up the exact chances of the binomial "
                                "distribution, so it holds at any size.", 3),
    "Cohen's h": Term("The size of the gap between two percents, on a scale made for percents; 0.2 counts as "
                      "small.", 3),
    "Shapiro-Wilk test": Term("A test of the bell shape that compares the sorted values with those a bell shape "
                              "would give.", 3),
    "central limit theorem": Term("Averages of many values are close to bell-shaped, even when the values are "
                                  "not. So methods for averages work well with many values.", 3),
    "Jarque-Bera test": Term("A test of the bell shape from the skewness and the kurtosis together.", 3),
    "skewness test": Term("A test of whether values lean to one side more than a bell shape allows (D'Agostino's "
                          "test).", 3),
    "kurtosis test": Term("A test of whether the tails are heavier or lighter than those of a bell shape "
                          "(the Anscombe-Glynn test).", 3),
    "Anderson-Darling test": Term("A test of a shape that compares the cumulative share of the values with that "
                                  "of the shape, with extra weight on the tails.", 3),
    "Kolmogorov-Smirnov test": Term("A test of a fixed distribution from the biggest gap between the cumulative "
                                    "share of the values and that of the distribution.", 3),
    "Cramér-von Mises test": Term("A test of a fixed distribution from the squared gaps between the cumulative "
                                  "shares, added up along the whole range.", 3),
    "run": Term("A stretch of values on the same side of the median, one after the other.", 3),
    "runs test": Term("A test of whether values above and below the median follow each other at random, from "
                      "the number of runs.", 3),
    "chi-square goodness-of-fit test": Term("A test of whether the counts of each value match the counts "
                                            "expected from chosen shares.", 3),
    "chi-square": Term("The number a chi-square test adds up: each squared gap between a count seen and a count "
                       "expected, divided by the count expected.", 3),
    "expected count": Term("The count a value would have if the chosen shares were exactly true: the share times "
                           "the total.", 3),
    "G-test": Term("A test like the chi-square test, with the gap between counts measured with logs.", 3),
    "Cohen's w": Term("The size of the gap between counts and expected shares, whatever the number of rows; 0.1 "
                      "counts as small.", 3),
    "Poisson distribution": Term("A family for counts of events, such as days absent, with one parameter: the "
                                 "average count.", 3),
    "independent groups": Term("Groups with different people or things in each, so that no value in one group "
                               "is linked to a value in the other.", 4),
    "Welch's t-test": Term("A test of whether two averages differ, which lets each group keep its own spread.", 4),
    "Student's t-test": Term("The older test of two averages, which pools the two spreads into one.", 4),
    "effect size": Term("A number for how big a gap or link is, whatever the units of the values.", 4),
    "Hedges' g": Term("Cohen's d for two groups, with a small correction for small groups; 0.2 counts as small "
                      "and 0.5 as medium.", 4),
    "two-sided test": Term("A test that looks for a gap in either direction.", 4),
    "one-sided test": Term("A test that looks for a gap in one direction only, chosen before the data are seen.", 4),
    "shuffling test": Term("A test that shuffles the group labels many times and asks how often the shuffled gap "
                           "is as big as the real one.", 4, "permutation test"),
    "rank": Term("The place of a value when all values are put in order, from low to high.", 4),
    "tied values": Term("Values that are exactly equal. With ranks, they share the average of their places.", 4),
    "Mann-Whitney U test": Term("A rank test of whether values of one group tend to lie higher than values of "
                                "another.", 4),
    "Wilcoxon rank-sum test": Term("The Mann-Whitney U test, written as a sum of the ranks of one group.", 4),
    "Hodges-Lehmann shift": Term("The median of the gaps between every value of one group and every value of the "
                                 "other.", 4),
    "rank-biserial correlation": Term("An effect size for rank tests, from -1 to 1; 0 means neither side tends "
                                      "higher.", 4),
    "Brunner-Munzel test": Term("A rank test of whether one group tends to lie higher, which allows different "
                                "spreads.", 4),
    "Yuen's test": Term("A t-test of trimmed averages, which lets each group keep its own spread.", 4),
    "Baumgartner-Weiss-Schindler test": Term("A rank test of two groups that looks closely at the ends of the "
                                             "groups.", 4),
    "summary numbers": Term("The average, standard deviation and count of each group, as papers often give them.", 4),
    "paired data": Term("Two values that belong together, such as the same person measured twice.", 4),
    "paired t-test": Term("A test of whether the average change within pairs is 0.", 4),
    "Cohen's d_z": Term("The average change divided by the standard deviation of the changes.", 4),
    "Wilcoxon signed-rank test": Term("A rank test of paired changes, which assumes they spread evenly about "
                                      "their centre.", 4),
    "sign test": Term("A test of paired changes from the counts of ups and downs alone.", 4),
    "McNemar's test": Term("A test of whether a share of yes changed, from the people whose answer changed.", 4),
    "two-sample Kolmogorov-Smirnov test": Term("A test of whether two groups share a shape, from the biggest gap "
                                               "between their cumulative shares.", 4),
    "two-sample Cramér-von Mises test": Term("A test of whether two groups share a shape, from the squared gaps "
                                             "between their cumulative shares.", 4),
    "Epps-Singleton test": Term("A test of whether two groups share a shape, built from waves; it copes with tied "
                                "values.", 4),
    "k-sample Anderson-Darling test": Term("A test of whether several groups share a shape, with extra weight on "
                                           "the ends.", 4),
    "Wald-Wolfowitz runs test": Term("A test of whether two groups mix like random draws, from the number of runs "
                                     "in the sorted values.", 4),
    "randomised trial": Term("A study where chance alone, such as a coin, decides who goes in which group.", 4),
    "analysis of variance": Term("A test of whether three averages or more differ, ANOVA for short. It compares two "
                                 "kinds of spread, and chapter 5 explains it.", 4),
    "continuity correction": Term("A small fix to a p-value from the smooth bell shape, when the numbers behind "
                                  "it can only take whole steps.", 4),
    "matched-pairs rank-biserial correlation": Term("An effect size for paired changes, from -1 to 1: the rank "
                                                    "total of the rises minus that of the falls, as a share of all "
                                                    "the ranks.", 4),
    "mid-p test": Term("A version of an exact test that counts only half the chance of the result seen, so it is "
                       "less cautious.", 4),
    "Bowker's test": Term("McNemar's test for answers of three kinds or more, asked twice of the same people.", 4),
    "percentage point": Term("One step on the percent scale: from 50 % to 40 % is a fall of 10 percentage points.",
                             4),
    "k-sample": Term("Of any number of groups; k stands for the number of groups.", 4),
    "effect size conversion": Term("Turning a test result or an effect size into another effect size, such as t or d into a correlation r, so studies can be set side by side.", 4),
    "explanatory measure of effect size": Term("Wilcox and Tian's effect size for trimmed averages, where 0 means no difference. By the marks of Mair and Wilcox (2020), about 0.10, 0.30 and 0.50 are small, medium and large.", 4),
    # chapter 5: several groups
    "one-way ANOVA": Term("The analysis of variance with one column that sorts the rows into groups. The classic "
                          "form pools one spread for all the groups.", 5),
    "Welch's ANOVA": Term("The one-way ANOVA that lets each group keep its own spread, as Welch's t-test does.", 5),
    "F": Term("The number an ANOVA works out: how far apart the group averages lie, compared with the spread inside "
              "the groups.", 5),
    "omega-squared": Term("An effect size for several groups: the share of the differences in a column that the "
                          "groups explain, from about 0 to 1 (shown as 0 when it falls below).", 5),
    "Alexander-Govern test": Term("A test of several averages that, like Welch's ANOVA, lets each group keep its "
                                  "own spread.", 5),
    "Kruskal-Wallis test": Term("A rank test of whether the values of some of several groups tend to lie higher "
                                "than others.", 5),
    "epsilon-squared": Term("An effect size for the Kruskal-Wallis test: the share of the differences in the ranks "
                            "that the groups explain.", 5),
    "Mood's median test": Term("A test that counts, in each group, the values above the median of all the values "
                               "together.", 5),
    "trend": Term("A rise or fall along an order, such as time or dose.", 5),
    "Jonckheere-Terpstra test": Term("A rank test of whether values rise or fall along groups in a natural "
                                     "order.", 5),
    "MANOVA": Term("A test of whether groups differ in several columns taken together.", 5),
    "Pillai's trace": Term("The number a MANOVA usually reports. It is the safest of four choices when groups "
                           "differ in size or spread.", 5),
    "partial eta-squared": Term("An effect size: the share of the differences that one part of a model explains, "
                                "leaving out what the other parts explain.", 5),
    "follow-up test": Term("A test of which groups differ, run after an overall test found a difference.", 5,
                           textbook="post hoc test"),
    "Bonferroni method": Term("The simplest way of adjusting p-values for many tests: multiply each by the number "
                              "of tests.", 5),
    "Holm's method": Term("A way of adjusting p-values for many tests. It keeps the chance of any false alarm at "
                          "5 % or less.", 5),
    "adjusted p-value": Term("A p-value made larger to allow for the number of tests run.", 5),
    "Tukey's test": Term("A test of every pair of averages, with intervals that hold for all the pairs at once. It "
                         "assumes equal spreads.", 5),
    "Tukey-Kramer test": Term("Tukey's test for groups of different sizes.", 5),
    "Games-Howell test": Term("Tukey's test for groups with different spreads: each pair keeps its own spread.", 5),
    "Scheffé's test": Term("A cautious follow-up test whose intervals hold for every comparison of the averages, "
                           "not only the pairs.", 5),
    "Fisher's least significant difference": Term("A t-test for each pair, with a pooled spread and no adjustment "
                                                  "for the number of pairs.", 5),
    "Dunn's test": Term("A rank test of each pair of groups, from the mean ranks of all the groups together.", 5),
    "mean rank": Term("The average of the ranks of a group's values, when all the groups are ranked together.", 5),
    "control group": Term("The group that gets no treatment, or the usual one. The other groups are judged against "
                          "it.", 5),
    "Dunnett's test": Term("A test of each group against one control group, with intervals that hold for all the "
                           "comparisons at once.", 5),
    "group letters": Term("Letters next to each group: groups that share a letter do not differ clearly.", 5,
                          textbook="compact letter display"),
    "Friedman test": Term("A rank test of whether matched groups differ, such as the same patients at three visits. "
                          "It ranks the groups within each row.", 5),
    "Nemenyi's test": Term("A rank test of each pair of matched groups that allows for all the pairs at once, like "
                           "Tukey's test.", 5),
    "Conover's test": Term("A t-test on the ranks within each matched row, for each pair of groups.", 5),
    "Levene's test": Term("A test of whether groups differ in spread, from each value's distance to its group's "
                          "middle.", 5),
    "Brown-Forsythe test": Term("Levene's test with the median as the middle. It copes with values that are not "
                                "bell-shaped.", 5),
    "O'Brien's test": Term("A test of spread: a one-way ANOVA on a score whose group average is the group's "
                           "variance.", 5),
    "Bartlett's test": Term("A test of whether groups differ in variance. It is badly misled by values that are not "
                            "bell-shaped.", 5),
    "Fligner-Killeen test": Term("A rank test of whether groups differ in spread. It copes with lopsided values and "
                                 "outliers.", 5),
    "F test of two variances": Term("A test of the ratio of two groups' variances. It needs bell-shaped values.", 5),
    "Ansari-Bradley test": Term("A rank test of whether one of two groups spreads more. It assumes both share the "
                                "same middle.", 5),
    "Mood's test of scale": Term("A rank test of whether one of two groups spreads more, from squared distances to "
                                 "the middle rank.", 5),
    "ANOVA on trimmed averages": Term("An analysis of variance that compares trimmed averages and lets each group keep its own spread.", 5),
    "Hartley's Fmax": Term("The biggest group variance divided by the smallest. It needs equal group sizes and bell-shaped values.", 5),
    # chapter 6: counts and tables, risks and rates
    "independent": Term("Two columns are independent when knowing one tells you nothing about the other.", 6),
    "chi-square test of independence": Term("A test of whether two columns of kinds are linked, from the gaps "
                                            "between the counts of a cross table and the counts no link gives.", 6),
    "Yates' continuity correction": Term("A small change to the chi-square test on a table of two rows and two "
                                         "columns: each gap is made half a count smaller before it is squared. It "
                                         "makes the p-value a little larger.", 6),
    "Cramér's V": Term("The strength of the link between two columns of kinds, from 0 for none to 1 for a complete "
                       "link.", 6),
    "power": Term("The chance that a test finds a real difference. A test with more power misses fewer real "
                  "differences.", 6),
    "Fisher's exact test": Term("A test of a cross table that keeps all its row and column totals fixed and counts "
                                "every way to fill the cells.", 6),
    "unconditional exact test": Term("An exact test that keeps only the group sizes fixed, so it is less cautious "
                                     "than Fisher's exact test.", 6),
    "Barnard's test": Term("An unconditional exact test of two groups' shares of yes, which measures how uneven a "
                           "table is with a z-score.", 6),
    "Boschloo's test": Term("An unconditional exact test of two groups' shares of yes, which uses Fisher's p-value "
                            "as its measure. It is never weaker than Fisher's test.", 6),
    "random tables": Term("Tables made by dealing the rows out again at random, keeping every row and column "
                          "total.", 6),
    "standardised residual": Term("A cell's count minus its expected count, divided by how much that gap wobbles "
                                  "when there is no link.", 6),
    "Cochran-Armitage test": Term("A test of whether a share of yes rises or falls steadily across groups in a "
                                  "natural order.", 6),
    "Newcombe's interval": Term("An interval for the difference between two percents, built from the Wilson "
                                "interval of each.", 6),
    "risk": Term("The share of people who have an event, such as 25 of 60 who died.", 6),
    "risk difference": Term("One group's risk minus another's, in percentage points (15.0) or as a share (0.15).", 6),
    "risk ratio": Term("One group's risk divided by another's. A ratio of 1 means the same risk.", 6),
    "odds": Term("The chance of an event divided by the chance of no event: 25 deaths and 35 survivors give odds "
                 "of 25 to 35.", 6),
    "odds ratio": Term("One group's odds divided by another's. For rare events it is close to the risk ratio.", 6),
    "number needed to treat": Term("How many people must have a treatment for one event fewer: 1 divided by the "
                                   "size of the risk difference, rounded up.", 6),
    "prevalence": Term("The share of people who have a condition at one time.", 6),
    "confounder": Term("A third column that goes with both the groups and the outcome, and so can make a "
                       "comparison look stronger or weaker than it is.", 6),
    "Mantel-Haenszel method": Term("A way to compare two groups inside each group of a third column, then pool the "
                                   "comparisons into one.", 6),
    "Breslow-Day test": Term("A test of whether an odds ratio changes from one group of a third column to "
                             "another.", 6),
    "exposure": Term("Anything people meet that may change their risk, such as a ward, a medicine or a habit.", 6),
    "attributable fraction": Term("The share of the events among the exposed that goes with the exposure.", 6),
    "population attributable fraction": Term("The share of all the events, exposed or not, that goes with the "
                                             "exposure.", 6),
    "cohort study": Term("A study that follows people with and without an exposure, and counts the events that "
                         "follow.", 6),
    "rate": Term("The number of events divided by the time followed, such as 2 infections per 1000 patient-days.",
                 6),
    "person-time": Term("The time of all the people followed, added up, such as patient-days or person-years.", 6),
    "rate ratio": Term("One group's rate divided by another's. A ratio of 1 means the same rate.", 6),
    "E-test": Term("A test of two rates that lets the total number of events vary, so it is less cautious than the "
                   "exact test.", 6),
    "crude rate": Term("The events divided by the time, with no allowance for age or anything else.", 6),
    "direct standardisation": Term("The rate each group would have with one standard age mix.", 6),
    "indirect standardisation": Term("The events a group would have with standard rates for each age band, compared "
                                     "with the events it had.", 6),
    "standardised mortality ratio": Term("The deaths a group had divided by the deaths standard rates would give "
                                         "it.", 6),
    "simultaneous intervals": Term("Intervals made to hold the truth all together, not each on its own, 95 times "
                                   "in 100.", 6),
    "saturated model": Term("A model with every possible link (interaction) between the columns, so it fits the counts exactly.", 6),
    "backward elimination": Term("Starting from a full model and taking out the weakest part, one step at a time, while the fit stays good enough.", 6),
    "mosaic plot": Term("A chart of a cross table as tiles. Widths show the size of each group, and heights the share of each kind in it.", 6),
    # chapter 8: multiple regression, ANOVA tables and multiple imputation
    "multiple regression": Term("A model that explains one column of numbers from several columns at once. Each "
                                "effect holds the other columns fixed.", 8),
    "baseline group": Term("The group that the other groups of a column are compared with in a model. simplydata "
                           "takes the first group in sorted order.", 8),
    "adjusted R squared": Term("R squared with a little taken off for each column in the model, so that adding "
                               "columns does not raise it by itself.", 8),
    "standardised effect": Term("An effect counted in standard deviations of the outcome, for one standard "
                                "deviation more of the column.", 8),
    "interaction": Term("When the effect of one column depends on the value of another column.", 8),
    "interaction lines": Term("A chart of the average of each group of one column, with one line for each group of "
                              "another. Lines that are not parallel hint at an interaction.", 8),
    "simple effect": Term("The effect of one column within one group of another column.", 8),
    "ANOVA table": Term("A table with one test for each column of a model, each column tested as a whole.", 8),
    "balanced": Term("Data are balanced when every combination of groups has the same number of rows.", 8),
    "type 2 test": Term("A test of a column after the other columns, but not after its own interactions.", 8),
    "type 3 test": Term("A test of a column after all the other columns and interactions, with sum-to-zero "
                        "coding.", 8),
    "sum-to-zero coding": Term("A way to put a group column in a model in which each group is compared with the "
                               "average of all groups, not with a baseline group.", 8),
    "block": Term("A set of rows that are alike before the study starts, such as plots in one field. Each block "
                  "gets every treatment.", 8),
    "model average": Term("The average a model expects for a group, with the other columns held at chosen values.",
                          8, textbook="estimated marginal mean"),
    "ANCOVA": Term("A comparison of group averages with a number column held fixed in a model.", 8),
    "contrast": Term("A planned comparison of group averages, such as each group against a control.", 8),
    "predicted value": Term("The value a model expects for given values of the other columns.", 8),
    "prediction interval": Term("A range where one new row with given values would fall, 95 times in 100; in a "
                                "meta-analysis, where the true effect of a new study like these would lie. It is "
                                "wider than the confidence interval of the average.", 8),
    "change in chance": Term("How much the chance of yes moves when a column changes (from the first group, or "
                             "per one unit of a number column), averaged over the rows. The table and the chart "
                             "give it as a share, the printout in percentage points: 0.143 is 14.3 points.", 8,
                             textbook="average marginal effect"),
    "weighted least squares": Term("Least squares in which some rows count more than others, by their weights.", 8),
    "precision weight": Term("A weight that says how precise a row is: a row with weight 2 counts like the average "
                             "of 2 rows, so its variance is half as large.", 8),
    "robust errors": Term("A way of working out the wobble of the effects that stays right when the spread is "
                          "uneven.", 8),
    "cluster-robust errors": Term("Robust errors that also allow rows of the same group to be alike. They need many "
                                  "groups, 20 to 50 or more.", 8),
    "Newey-West errors": Term("Robust errors that also allow neighbouring rows in time to be alike.", 8),
    "generalised least squares": Term("Least squares with an uneven spread or alike neighbours built into the "
                                      "model.", 8),
    "robust regression": Term("A model that gives rows far from it less weight, so that they cannot drag it.", 8),
    "quantile regression": Term("A model of a percentile of the outcome, such as the median or the 90th "
                                "percentile, instead of its average.", 8),
    "generalised additive model": Term("A model in which a number column can follow a smooth curve whose shape the "
                                       "data choose.", 8),
    "effective degrees of freedom": Term("How bendy a smooth curve is. A value of 1 is a straight line.", 8),
    "natural spline": Term("A curve made of smoothly joined pieces that runs straight beyond its outer knots.", 8),
    "knot": Term("A point where two pieces of a spline curve join.", 8),
    "multivariate linear model": Term("A model of several outcome columns at once, with one joint test for each "
                                      "column.", 8),
    "Oaxaca-Blinder decomposition": Term("A split of the gap between two groups into a part explained by the other "
                                         "columns and a part not explained.", 8),
    "multiple imputation": Term("Filling each empty cell many times, fitting the model to each filled-in table and "
                                "pooling the answers.", 8),
    "predictive mean matching": Term("Filling an empty cell with the value of a similar row, chosen at random from "
                                     "a few close ones.", 8),
    "Rubin's rules": Term("The rules that pool the answers of the filled-in tables. The wobble adds the spread "
                          "between the tables to the wobble within them.", 8),
    "missing at random": Term("Cells are missing at random when, once you know the other columns, whether a cell is "
                              "empty has nothing more to do with what would have been in it. It cannot be checked "
                              "from the data.", 8),
    "Johansen's test": Term("A test of a term, here on trimmed averages, that lets each group keep its own spread.", 8),
    "ANCOVA on trimmed averages": Term("A comparison of two groups at a few chosen values of a number column, on the rows close to each value, with no straight lines.", 8),
    # chapter 9: checking, comparing and choosing models
    "scale-location picture": Term("A chart of the size of each residual against the model's guess. A flat line "
                                   "means the spread is the same everywhere.", 9),
    "calibration": Term("How well a model's predicted chances match what happens: of rows given a 30 % chance, "
                        "about 30 % should be yes.", 9),
    "Brier score": Term("The average squared distance between a predicted chance and what happened, 1 or 0. Smaller "
                        "is better.", 9),
    "Hosmer-Lemeshow test": Term("A test of calibration that sorts the rows into ten groups by predicted chance and "
                                 "compares the yes counted with the yes expected. A large p-value is no proof of a "
                                 "good fit.", 9),
    "Breusch-Pagan test": Term("A test of whether the size of the residuals goes with the columns of the model.", 9),
    "White's test": Term("A test of equal spread that also tries the squares and products of the columns.", 9),
    "linked columns": Term("Columns of a model that move together, so the model cannot tell their effects apart.", 9,
                           textbook="collinearity"),
    "variance inflation factor": Term("How much the wobble of an effect, squared, grows because its column is linked "
                                      "with the others. 1 means no link.", 9),
    "RESET test": Term("A test of a straight-line model that adds the squares and cubes of its guesses and asks if "
                       "they help.", 9),
    "Harvey-Collier test": Term("A test of a straight-line model that guesses each row from the rows before it, in "
                                "table order.", 9),
    "Rainbow test": Term("A test of a straight-line model that compares the fit of the middle half of the rows with "
                         "the fit of all of them.", 9),
    "Goldfeld-Quandt test": Term("A test of whether the second half of the rows is more spread out than the first.",
                                 9),
    "Durbin-Watson statistic": Term("A number that says if next-door residuals are alike. Near 2 means not alike.",
                                    9),
    "Breusch-Godfrey test": Term("A test of whether residuals a few rows apart in time are alike.", 9),
    "CUSUM test": Term("A test of whether the effects of a model stay the same over time, from the running sum of "
                       "its residuals.", 9),
    "leverage": Term("How unusual a row's values are in the columns a model uses. It runs from 0 to 1.", 9),
    "studentised residual": Term("A row's residual in wobbles of that residual, from a model fitted "
                                 "without the row.", 9),
    "Cook's distance": Term("How much all the effects of a model would move if one row were left out.", 9),
    "nested models": Term("Two models where the bigger one holds every column of the smaller one, and more.", 9),
    "likelihood-ratio test": Term("A test of two nested models that compares how likely the data are under each.", 9),
    "BIC": Term("Like AIC, a score for how well a model fits with a cost for each value estimated, but a higher "
                "cost. Smaller is better.", 9),
    "generalised score test": Term("A test of nested models that fits only the smaller one and asks how hard the "
                                   "extra columns would pull on it.", 9),
    "non-nested models": Term("Two models where neither holds every column of the other.", 9),
    "J test": Term("A test of two non-nested models that adds one model's guesses to the other and asks if they "
                   "help.", 9),
    "Cox test": Term("A test of two non-nested models that compares their likelihoods.", 9),
    "AICc": Term("AIC with a correction for small samples. It costs more for each value estimated.", 9),
    "Akaike weight": Term("How strongly the data favour one model among a set, as shares that add up to 1 over "
                          "the set. It is not the chance that the model is true.", 9),
    "Wald interval": Term("An interval made as the estimate plus or minus about two wobbles.", 9),
    "added-variable picture": Term("A picture of what is left of the outcome against what is left of one column, "
                                   "once the other columns are taken out of both. Its slope is that column's effect "
                                   "in the whole model.", 9, "partial regression plot"),
    "component-plus-residual picture": Term("A picture of one column's part of a model's guess plus the residuals, "
                                            "against the column. A bend in it says the column may need a curve.", 9,
                                            "partial residual plot"),
    "linear hypothesis": Term("An equation about the effects of one model, such as two effects being equal. Its "
                              "test asks whether the data argue against it.", 9),
    "Wald chi-square test": Term("A test of effects that uses only one fitted model: its effects and their "
                                 "wobbles. It needs no second fit.", 9),
    "profile-likelihood interval": Term("An interval made from the values of an effect where the fit becomes "
                                        "clearly worse. It follows the real shape of the likelihood.", 9),
    "pseudo R squared": Term("A number from 0 up that says how much better a yes-or-no or count model fits than "
                             "no columns. It is not a share of the variance explained.", 9),
    "overfitting": Term("A model fitting the chance ups and downs of its own rows, so it predicts new rows worse "
                        "than it seems.", 9),
    "cross-validation": Term("Checking a model on rows left out of its fit, each part of the rows in turn.", 9),
    "stepwise selection": Term("Adding or dropping columns one at a time by their p-values or AIC. Its p-values come out "
                               "too small.", 9),
    "lasso": Term("A model fit with a penalty that pushes weak effects to exactly 0, which drops their columns.", 9),
    "penalty": Term("A cost a model pays for big effects, so it keeps them small unless the data clearly need "
                    "them.", 9),
    "elastic net": Term("A mix of the lasso and ridge regression.", 9),
    "ridge regression": Term("A model fit with a penalty that shrinks effects towards 0 but never drops a "
                             "column.", 9),
    "Box-Tidwell test": Term("A test of whether a number column is straight on the log-odds scale, by adding the column times its log.", 9),
    "DFBETAS": Term("How far one effect of a model would move without a row, in wobbles of that effect.", 9),
    "DFFITS": Term("How far a row's own predicted value would move without that row, in wobbles.", 9),
    "covariance ratio": Term("Whether a row makes the wobbles of the effects smaller (above 1) or bigger (below 1).", 9),
    # chapter 10: other outcomes: yes or no, counts, shares and ordered groups
    "logistic regression": Term("A model for a yes-or-no outcome. It fits a straight line to the log of the odds, so "
                                "each effect is an odds ratio.", 10),
    "generalised linear model": Term("A model that fits a straight line on the scale of a link, with a shape that "
                                     "suits the outcome, such as counts or yes and no.", 10),
    "link": Term("The scale on which a generalised linear model draws its straight line, such as the log of the "
                 "odds.", 10),
    "residual deviance": Term("How far a model's guesses lie from the data, on the scale of the likelihood. For "
                              "counts, and for yes counts out of tries, it should be close to its degrees of "
                              "freedom; with one yes or no per row, this check does not work.", 10),
    "separation": Term("When a column splits the yes and the no rows perfectly. The odds ratio then grows without "
                       "end and cannot be estimated.", 10),
    "Firth's method": Term("A penalised logistic regression that gives finite odds ratios even with separation.",
                           10),
    "modified Poisson regression": Term("A Poisson model of a yes-or-no outcome with robust wobbles. It gives risk "
                                        "ratios with other columns held fixed.", 10),
    "log-binomial model": Term("A binomial model with a log link. It gives risk ratios, but often fails to fit.",
                               10),
    "probit link": Term("A link that uses the bell curve. Its S-shaped curve is almost the same as the logistic "
                        "one.", 10),
    "complementary log-log link": Term("A link whose S-shaped curve rises slowly at first and then fast towards "
                                       "1.", 10),
    "log-log link": Term("A link whose S-shaped curve rises fast at first and then slowly towards 1.", 10),
    "cauchit link": Term("A link with long tails, so a few rows far from the rest pull the curve less.", 10),
    "case-control study": Term("A study that starts from people with a disease (cases) and people without it "
                               "(controls), and looks back at what they were exposed to.", 10),
    "matched set": Term("A case and the controls chosen to be like it, such as in age and sex.", 10),
    "conditional logistic regression": Term("Logistic regression that compares each case only with the controls of "
                                            "its own matched set.", 10),
    "binomial model": Term("Logistic regression for counts of yes out of a known number of tries.", 10),
    "overdispersion": Term("Counts that spread more than the model expects, which makes its intervals too narrow.",
                           10),
    "quasi-binomial model": Term("The binomial model with each wobble widened by the extra spread measured in the "
                                 "data.", 10),
    "dispersion": Term("How much the data spread around the model. For counts and yes counts, 1 means as the "
                       "model expects; in gamma and similar models, it sets the size of the spread.", 10),
    "Poisson regression": Term("A model for counts. It fits a straight line to the log of the expected count, so "
                               "each effect is a rate ratio.", 10),
    "offset": Term("A column, such as person-time, that a count model divides by, so it compares rates instead of "
                   "counts.", 10),
    "log-linear model": Term("A Poisson model of the counts in a cross table, to see which columns are linked.",
                             10),
    "quasi-Poisson model": Term("The Poisson model with each wobble widened by the extra spread measured in the "
                                "data. It has no AIC.", 10),
    "negative binomial regression": Term("A model for counts that vary more than Poisson allows. One extra number, "
                                         "theta, measures the extra spread.", 10),
    "theta": Term("The extra-spread number of a negative binomial model. The smaller it is, the more the counts "
                  "vary.", 10),
    "generalised Poisson regression": Term("A model for counts that may vary less or more than Poisson allows.", 10),
    "alpha": Term("The extra-spread number of a generalised Poisson model, and of some negative binomial "
                  "printouts, where it is 1 divided by theta. 0 means as Poisson allows.", 10),
    "zero-inflated model": Term("A count model with two parts: one for extra zeros, where a count could not "
                                "happen, and one for the counts.", 10),
    "extra zero": Term("A 0 from a place where the count could not happen at all, not a 0 by luck.", 10),
    "zero part": Term("The part of a zero-inflated or hurdle model that explains the zeros.", 10),
    "count part": Term("The part of a zero-inflated or hurdle model that explains how many.", 10),
    "hurdle model": Term("A count model in two steps: first 0 or more than 0, then how many among the counts above "
                         "0.", 10),
    "zero-truncated model": Term("A count model for counts that cannot be 0, such as items in a sale.", 10),
    "conditional Poisson regression": Term("A Poisson model that compares counts only within each set, so the level "
                                           "of each set drops out.", 10),
    "beta regression": Term("A model for shares strictly between 0 and 1. Each effect is an odds ratio of the "
                            "share.", 10),
    "precision": Term("In beta regression, how tightly the shares gather around their average. Bigger is "
                      "tighter.", 10),
    "multinomial logistic regression": Term("A model for an outcome of three or more groups with no order. Each "
                                            "group is compared with a baseline group.", 10),
    "proportional-odds model": Term("A model for ordered groups. Each column gets one odds ratio for a higher "
                                    "group, the same at every step.", 10),
    "cut-point": Term("In a model for ordered groups, the place on the hidden scale where one group ends and the "
                      "next begins.", 10),
    "proportional-odds assumption": Term("The assumption that a column's odds ratio is the same at every cut-point "
                                         "of an ordered outcome.", 10),
    "gamma regression": Term("A model for positive amounts whose typical distance from the average grows in step "
                             "with the average. Its spread, the variance, grows with the square of the average.", 10),
    "ratio of averages": Term("How many times as high the average is, for a step in a column. A ratio of 0.9 is "
                              "10 % lower.", 10),
    "inverse Gaussian regression": Term("A model for positive amounts with a very long tail, whose spread grows "
                                        "faster than in gamma regression.", 10),
    "Tweedie model": Term("A model for amounts that are often exactly 0 and otherwise positive, such as insurance "
                          "claims.", 10),
    "spread power": Term("How fast the spread, the variance, grows with the average: 1 as in Poisson, 2 as in "
                         "gamma. It is set in a Tweedie model, and in some negative binomial ones.", 10),
    # chapter 11: survival
    "event": Term("The thing whose time a survival study measures, such as a death or a first infection.", 11),
    "follow-up": Term("The time a person is watched in a study, from the start until the event or the end of "
                      "watching.", 11),
    "censoring": Term("Losing sight of a person before the event, so you only know it had not happened by then. The "
                      "methods assume it has nothing to do with the chance of the event.", 11),
    "survival curve": Term("The share of people still free of the event at each time. It starts at 1 and steps down "
                           "at each event.", 11),
    "Kaplan-Meier estimate": Term("The usual survival curve. At each event it takes away the share of those still "
                                  "followed who had the event then.", 11),
    "number at risk": Term("The number of people still followed, and free of the event, just before a given time.",
                           11),
    "median survival time": Term("The time by which half the people have had the event: where the survival curve "
                                 "crosses one half.", 11),
    "censor mark": Term("A small tick on a survival curve at the time a person was censored.", 11),
    "life table": Term("A table of survival by intervals of time, such as years. It counts who started, who had the "
                       "event and who was lost in each.", 11),
    "actuarial assumption": Term("In a life table, people lost during an interval count as followed for half of it.",
                                 11),
    "interval-censored time": Term("A time known only to lie between two visits, such as an infection found at a "
                                   "check-up.", 11),
    "log-rank test": Term("A test of whether survival curves differ. It compares the events seen in each group with "
                          "those expected if the groups were alike.", 11),
    "expected events": Term("The events a group would have if every group had the same risk at each moment.", 11),
    "stratum": Term("A group of similar rows, such as an age group, that is sampled or analysed on its own before "
                    "the results are added up. The plural is strata.", 11),
    "stratified log-rank test": Term("A log-rank test done within each stratum and added up, so that groups are "
                                     "compared only like with like.", 11),
    "hazard": Term("The risk of the event at a given moment for someone still free of it. It is like the speed at "
                   "which events happen.", 11),
    "hazard ratio": Term("One hazard divided by another. A ratio of 2 means events happen twice as fast at every "
                         "moment; it is not a ratio of risks.", 11),
    "Cox model": Term("A model of survival in which each column multiplies the hazard by a fixed number, its hazard "
                      "ratio.", 11),
    "proportional hazards": Term("The promise of a Cox model that each hazard ratio stays the same over the whole "
                                 "follow-up.", 11),
    "Efron's method": Term("A way to handle events on the same day in a Cox model. It is R's default.", 11),
    "Harrell's C": Term("The share of comparable pairs of people (the earlier time is an event) in which the model "
                        "gives the higher risk to the one who had the event first. It depends on how much is "
                        "censored, and 0.5 is a coin toss.", 11),
    "baseline hazard": Term("The hazard over time of a reference patient: one in the first group of each group "
                            "column, with each number column at 0. The other columns multiply it.", 11),
    "stratified Cox model": Term("A Cox model in which each stratum has its own baseline hazard, so the stratifying "
                                 "column gets no hazard ratio.", 11),
    "adjusted survival curve": Term("The survival curve a group would have with the same mix of other columns as "
                                    "all the rows together.", 11),
    "direct adjustment": Term("Predicting each person's curve in every group and averaging over all people, so the "
                              "groups share one mix.", 11),
    "restricted mean survival time": Term("The average time without the event up to a chosen day: the area under "
                                          "the survival curve up to it.", 11),
    "horizon": Term("The last day of interest, chosen beforehand, up to which an average time is measured.", 11),
    "delayed entry": Term("A person coming under watch only after the clock started, such as joining at age 70 "
                          "when age is the clock.", 11),
    "time scale": Term("The clock of a survival study, such as the time since joining, or age.", 11),
    "immortal time": Term("Time counted in someone's follow-up in which the event could not have been seen. It makes "
                          "survival look too good.", 11),
    "start-stop rows": Term("Rows that each cover one period of a person's follow-up, from a start time to a stop "
                            "time.", 11),
    "accelerated failure time model": Term("A survival model in which each column stretches or shrinks the time "
                                           "until the event.", 11),
    "time ratio": Term("How many times as long the time until the event is, for one more unit of a column.", 11),
    "competing event": Term("An event that stops the event studied from ever happening, such as going home before a "
                            "hospital infection.", 11),
    "cumulative incidence": Term("The chance of having had a given event by a given time, when other events can "
                                 "come first.", 11),
    "Aalen-Johansen estimate": Term("The usual estimate of cumulative incidence. It counts a competing event as an "
                                    "ending of its own, not as censoring.", 11),
    "Gray's test": Term("A test of whether the cumulative incidence of an event differs between groups.", 11),
    "cause-specific hazard ratio": Term("A hazard ratio for one event among people still free of every event. It "
                                        "suits questions about causes.", 11),
    "Fine-Gray model": Term("A model of the chance of an event by each time, when other events can come first.", 11),
    "subdistribution hazard ratio": Term("The effect of a column in a Fine-Gray model. Above 1 means a higher chance "
                                         "of the event, but its size is not a ratio of chances.", 11),
    # chapter 12: repeated measures and mixed models
    "mixed model": Term("A model with ordinary effects for the columns and, for the groups, a spread of their own "
                        "levels, such as one per school.", 12),
    "random intercept": Term("A starting level of its own for each group in a mixed model.", 12),
    "random effect": Term("A group's own departure from the average in a mixed model. The model estimates how much "
                          "these vary, not each one as an effect of its own.", 12),
    "REML": Term("The usual way to fit a mixed model. It allows for the effects being estimated when it estimates "
                 "the variances.", 12),
    "intraclass correlation": Term("The share of the leftover differences that lies between groups, such as "
                                   "schools, which says how alike two rows of the same group are. In chapter 13 "
                                   "each rated row is a group, so 1 means the raters agree perfectly.", 12),
    "marginal R squared": Term("In a mixed model, the share explained by the columns alone.", 12),
    "conditional R squared": Term("In a mixed model, the share explained by the columns and the groups "
                                  "together.", 12),
    "repeated measures": Term("Several values from the same person or thing, such as pain scored at three "
                              "visits.", 12),
    "repeated-measures ANOVA": Term("An ANOVA of the same people at several times. It takes away each person's own "
                                    "level first, so it tests the changes within people.", 12),
    "sphericity": Term("The promise of a repeated-measures ANOVA that the changes between any two times are equally "
                       "spread.", 12),
    "Mauchly's test": Term("A test of sphericity. With few people it misses real problems.", 12),
    "Greenhouse-Geisser correction": Term("A correction of a repeated-measures ANOVA for a lack of sphericity. It "
                                          "multiplies the degrees of freedom by a number called epsilon.", 12),
    "epsilon": Term("In a repeated-measures ANOVA, the number a sphericity correction multiplies the degrees of "
                    "freedom by. 1 means no correction, and a lower value a larger one.", 12),
    "mixed ANOVA": Term("An ANOVA with times measured within people and groups, such as wards, that differ between "
                        "people.", 12),
    "generalised eta-squared": Term("The share of the differences explained by a column in an ANOVA, worked out so "
                                    "that designs with and without repeated measures can be compared.", 12),
    "Kendall's W": Term("How alike the rows rank the columns, from 0 (no common order) to 1 (every row ranks the "
                        "columns the same way).", 12),
    "Quade test": Term("A rank test of matched columns like the Friedman test, in which rows that vary more count "
                       "for more.", 12),
    "Page's test": Term("A rank test of matched columns that only asks whether values rise from the first column to "
                        "the last, in a given order.", 12),
    "Cochran's Q test": Term("A test of whether the share of yes differs between three or more matched yes or no "
                             "columns.", 12),
    "group level": Term("A group's own level as the mixed model predicts it, pulled towards the average.", 12),
    "BLUP": Term("Best linear unbiased prediction: the statisticians' name for a group level.", 12),
    "shrinkage": Term("Pulling each group's level part of the way back to the average. Small and noisy groups are "
                      "pulled more.", 12),
    "random slope": Term("A slope of its own for each group in a mixed model.", 12),
    "singular fit": Term("A mixed model fit with a variance of 0, or a link of -1 or 1. It is a sign the model is "
                         "richer than the data can support.", 12),
    "nested groups": Term("Groups that sit inside other groups, such as classes inside schools.", 12),
    "crossed groups": Term("Two groupings that cut across each other, such as pupils of many schools rated by "
                           "several examiners.", 12),
    "Satterthwaite degrees of freedom": Term("Degrees of freedom of a test in a mixed model, worked out from how "
                                             "much the data say about each effect.", 12),
    "Kenward-Roger method": Term("Tests for mixed models that allow for the uncertainty in the estimated variances. "
                                "They adjust the wobble of each effect, then pick degrees of freedom to match.", 12),
    "generalised linear mixed model": Term("A mixed model for yes or no, or count outcomes.", 12),
    "Laplace approximation": Term("A quick way to work out the likelihood of a generalised linear mixed model, "
                                  "which has to average over every possible level of each group. It is the default "
                                  "of R lme4.", 12),
    "subject-specific effect": Term("The effect of a column within one group, as a mixed model gives it.", 12),
    "population-average effect": Term("The effect of a column averaged over all groups, as GEE gives it.", 12),
    "GEE": Term("Generalised estimating equations: a model for rows in groups that weights the rows of a group by "
                "an assumed working correlation and uses cluster-robust errors, giving population-average "
                "effects.", 12),
    "working correlation": Term("The pattern of likeness between rows of a group that GEE is told to assume.", 12),
    "exchangeable": Term("A working correlation in which every two rows of a group are equally alike.", 12),
    "AR(1)": Term("Short for autoregressive of order 1: a pattern in which rows next to each other are most alike, and the likeness fades with each step "
                  "apart.", 12),
    "unstructured": Term("A working correlation in which every pair of positions in a group gets its own "
                         "correlation.", 12),
    "ordinal GEE": Term("GEE for ordered outcomes, such as ratings from strongly disagree to strongly agree.", 12),
    "global odds ratio": Term("An odds ratio for how much more likely two rows of a group are to fall on the same "
                              "side of a cut-point between ordered groups. 1 means no link.", 12),
    "crossover trial": Term("A trial in which each person gets both treatments, one after the other, in a random "
                            "order.", 12),
    "washout": Term("A break between the periods of a crossover trial, long enough for the first treatment to leave "
                    "the body.", 12),
    "period effect": Term("A drift of the values from the first period of a crossover trial to the second, "
                          "whatever the treatment.", 12),
    "bioequivalence": Term("Two medicines giving drug levels close enough to count as the same, usually within 80 % "
                           "to 125 %.", 12),
    "carry-over": Term("An effect of the first period of a crossover trial that lasts into the second.", 12),
    "within-subject CV": Term("How much one person's value varies from one period to the next, as a percentage.",
                              12),
    "nested ANOVA": Term("An ANOVA in which a treatment given to whole units, such as rats, is tested against the "
                         "differences between units.", 12),
    "pseudoreplication": Term("Counting repeated samples from one unit as if they were separate units. It makes "
                              "p-values far too small.", 12),
    "Huynh-Feldt correction": Term("A correction for a lack of sphericity that is less strict than "
                                   "Greenhouse-Geisser's. Its epsilon is never below theirs, and above 1 it is used as 1.", 12),
    "Lecoutre's form": Term("Lecoutre's 1991 form of the Huynh-Feldt epsilon, for designs with groups that stay the "
                            "same within a person. R car and afex use it; SPSS, at least up to 2007, did not.", 12),
    "within-subject confidence interval": Term("An error bar for repeated measures that takes each person's own level away first, so it matches the test.", 12),
    "group-mean centring": Term("Taking each group's average away from a column, so it says how far a row lies from its group.", 12),
    "grand-mean centring": Term("Taking the average of all rows away from a column, which moves its zero to the average.", 12),
    # chapter 13: agreement, reliability and diagnostic accuracy
    "rater": Term("A person or a device that scores or sorts the same rows as others, such as a nurse who rates "
                  "each patient.", 13),
    "raw agreement": Term("The share of rows on which the raters give the same answer.", 13),
    "chance agreement": Term("The share of rows on which raters would agree if each guessed, using each answer as "
                             "often as they really do.", 13),
    "Cohen's kappa": Term("How far two raters got from chance agreement towards perfect agreement: 0 is no better "
                          "than chance and 1 is perfect.", 13),
    "prevalence paradox": Term("When one answer is very common, chance agreement is high, so kappa can be low even "
                               "though the raters agree on nearly every row.", 13),
    "weighted kappa": Term("Cohen's kappa for ordered groups, in which a near miss counts as partly right.", 13),
    "Fleiss' kappa": Term("A kappa for three raters or more who sort the same rows into groups.", 13),
    "Krippendorff's alpha": Term("A measure of agreement beyond chance for any number of raters, for groups, "
                                 "ordered groups or numbers.", 13),
    "ICC form": Term("Which kind of intraclass correlation is meant: which raters, absolute agreement or "
                     "consistency, and one rater or their average. Each form gives another value.", 13),
    "absolute agreement": Term("Agreement in which a rater who always reads higher by the same amount counts as "
                               "disagreeing.", 13),
    "limits of agreement": Term("The range in which about 95 % of the differences between two ways of measuring "
                                "lie: the average difference plus and minus 1.96 standard deviations.", 13),
    "Lin's concordance correlation": Term("A correlation that is 1 only when the pairs lie on the line of equal "
                                          "values. It drops when one method reads higher than the other.", 13),
    "Bland-Altman plot": Term("A chart of the difference between two readings against their average, one dot per "
                              "row, with the limits of agreement as lines.", 13),
    "item": Term("One question of a questionnaire, whose answers are added up with the others into a score.", 13),
    "reliability": Term("The share of the spread of a score that is real, not noise from the way it was "
                        "measured.", 13),
    "Cronbach's alpha": Term("An estimate of the reliability of a sum of items, from how strongly the items go "
                             "together. It rises with the number of items.", 13),
    "McDonald's omega": Term("An estimate of reliability that lets each item be tied to the trait with its "
                             "own strength. simplydata does not give it yet.", 13),
    "reference standard": Term("The best available way to know who truly has the condition, against which a "
                               "test is checked.", 13),
    "true positive": Term("A positive test result in someone who has the condition.", 13),
    "false negative": Term("A negative test result in someone who has the condition: a missed case.", 13),
    "false positive": Term("A positive test result in someone who does not have the condition.", 13),
    "true negative": Term("A negative test result in someone who does not have the condition.", 13),
    "sensitivity": Term("The share of people with the condition whom a test finds.", 13),
    "specificity": Term("The share of people without the condition whom a test clears.", 13),
    "positive predictive value": Term("The share of positive test results that are right. It depends on how "
                                      "common the condition is.", 13),
    "negative predictive value": Term("The share of negative test results that are right. It depends on how "
                                      "common the condition is.", 13),
    "likelihood ratio": Term("How many times as common a test result is in people with the condition as in people "
                             "without. Far from 1 means the result tells a lot.", 13),
    "diagnostic odds ratio": Term("The odds of a positive result in people with the condition, divided by those "
                                  "odds in people without: one number for the whole test. It equals the "
                                  "positive likelihood ratio divided by the negative one.", 13),
    "test cut-off": Term("The value of a score at or above which a test counts as positive. It is chosen for the "
                         "test, unlike the cut-off of a distribution in chapter 2.", 13),
    "ROC curve": Term("A curve of a score's sensitivity against 1 minus its specificity, one point for "
                      "each possible test cut-off.", 13),
    "AUC": Term("The area under the ROC curve: the chance that a person with the condition scores higher than one "
                "without (a tie counts as half). 0.5 is a coin toss and 1 is perfect.", 13),
    "Youden's index": Term("Sensitivity plus specificity minus 1. The cut-off where it is largest is often called "
                           "the best.", 13),
    "DeLong's test": Term("A test of whether two AUCs from the same people differ, which allows for their being "
                          "linked.", 13),
    "calibration intercept": Term("A number that says whether predicted chances are too high or too low overall. 0 "
                                  "is right; below 0 they are too high, above 0 too low.", 13,
                                  textbook="calibration in the large"),
    "calibration slope": Term("A number that says whether predicted chances spread too far. 1 is right; below 1 they "
                              "are too extreme, above 1 too cautious.", 13),
    # chapter 14: resampling, many tests at once, and equivalence
    "family-wise error rate": Term("The chance of even one false alarm among all the tests of a study.", 14),
    "false discovery rate": Term("The share of false alarms among the findings, on average over many studies.", 14),
    "Benjamini-Hochberg method": Term("A way of adjusting p-values that keeps the false discovery rate at 5 % or "
                                      "less. It needs tests that are independent or linked in the same direction.",
                                      14),
    "Benjamini-Yekutieli method": Term("A stricter form of the Benjamini-Hochberg method. It keeps its promise "
                                       "however the tests are linked.", 14),
    "Hochberg's method": Term("A way of adjusting p-values with the same promise as Holm's method, but only when the "
                              "tests are independent or linked in the same direction. It finds a little more.", 14),
    "Hommel's method": Term("A way of adjusting p-values with the same promise as Holm's method, but only when the "
                            "tests are independent or linked in the same direction. It finds at least as much as "
                            "Hochberg's method.", 14),
    "true null": Term("A test with truly nothing to find, where the starting claim is true.", 14),
    "q-value": Term("The smallest false discovery rate at which this test, and every test with a p-value this "
                    "small or smaller, counts as a finding.", 14),
    "local false discovery rate": Term("The chance that one given test, on its own, is a false alarm.", 14),
    "two-stage method": Term("A way of keeping the false discovery rate that first estimates how many tests are true "
                             "nulls, then adjusts with that number.", 14),
    "combined p-value": Term("One p-value from several, for the claim that none of the effects behind them is "
                             "real.", 14),
    "Fisher's method of combining p-values": Term("A combined p-value that in effect multiplies the p-values, so "
                                                  "one very small p-value weighs a lot.", 14),
    "Stouffer's method": Term("A combined p-value from adding a z for each p-value: the point on the bell shape "
                              "with that much area beyond it. Many small effects in the same direction weigh a lot.",
                              14),
    "percentile interval": Term("A bootstrap interval made of the middle 95 % of the resampled summaries.", 14),
    "BCa interval": Term("A bootstrap interval whose ends are moved to correct for resampled summaries that lean "
                         "to one side or sit off-centre. BCa stands for bias-corrected and accelerated.", 14),
    "case resampling": Term("A bootstrap of a model that draws whole rows, so each row keeps its columns "
                            "together.", 14),
    "jackknife": Term("Leaving out one row at a time and working out the summary again, to see how much it "
                      "moves.", 14),
    "Monte Carlo p-value": Term("A p-value found by making up many data sets in which the starting claim is true, "
                                "and counting how often they look as extreme as yours.", 14),
    "equivalence test": Term("A test of whether a difference lies inside a margin set beforehand, so that two "
                             "things count as the same.", 14),
    "equivalence margin": Term("The largest difference that would not matter, fixed from subject knowledge before "
                               "the data are seen.", 14),
    "two one-sided tests": Term("An equivalence test made of one one-sided test at each end of the margin. Both "
                                "must give a small p-value.", 14),
    "Wellek's test": Term("An equivalence test of three groups or more, with the margin in standard deviations.",
                          14),
    "Cohen's f squared": Term("How far group values lie apart: the spread of the group values next to the spread "
                              "within the groups, squared.", 14),
    "non-inferiority test": Term("A one-sided test of whether a new treatment is not worse than another by more "
                                 "than a margin set beforehand.", 14),
    "Cmax": Term("The highest level of a drug in the blood after one dose.", 14),
    "bootstrap-t": Term("A bootstrap that redraws the rows many times, from groups shifted to have no difference, and works out t each time.", 14),
    # chapter 15: power, sample size, study designs and surveys
    "sample size": Term("The number of people, rows or things a study measures.", 15),
    "smallest difference that matters": Term("The smallest effect that would change what people do, chosen from "
                                             "subject knowledge or earlier studies before a study. The study is "
                                             "planned to find it.", 15),
    "drop-out": Term("A person who leaves a study before the end, so that their outcome is not measured.", 15),
    "Cohen's f": Term("An effect size for several group averages: how far they spread, in standard deviations. "
                      "Cohen called 0.1 small, 0.25 medium and 0.4 large.", 15),
    "post hoc power": Term("Power worked out after a study from the effect it found. It follows from the p-value "
                           "and adds nothing to it.", 15),
    "Monte Carlo error": Term("The wobble of an answer found by simulation, which comes from making only so many "
                              "made-up studies. More tries make it smaller.", 15),
    "Wilson interval": Term("An interval for a percent that keeps its 95 % promise better than the simple textbook "
                            "interval, also near 0 or 100 %.", 15),
    "regression f-squared": Term("An effect size for a set of columns in a model: what they explain, next to what "
                                 "the model leaves unexplained. Cohen called 0.15 medium.", 15),
    "Schoenfeld's formula": Term("A formula for the number of events a log-rank test needs to find a given hazard "
                                 "ratio.", 15),
    "Freedman's formula": Term("Another formula for the number of events a log-rank test needs, which are then "
                               "turned into people. It gives slightly larger numbers than Schoenfeld's.", 15),
    "cluster": Term("A group of rows that were picked or treated together, such as the pupils of one class. Rows of "
                    "a cluster tend to be alike.", 15),
    "cluster randomised trial": Term("A trial in which whole clusters, such as classes or wards, get the treatment, "
                                     "not single people.", 15),
    "design effect": Term("How many times larger the squared wobble of an estimate is under a survey or cluster "
                          "design than under a simple random sample of the same size, so how many times as many rows "
                          "the design needs. For clusters of one size: take 1 from the cluster size, multiply by the "
                          "intraclass correlation, then add 1.", 15),
    "simple random sample": Term("A sample picked by chance alone, so that every row of the list has the same "
                                 "chance to be in it.", 15),
    "stratified random sample": Term("A sample picked by chance within each group of the list, so that every "
                                     "group is in it.", 15),
    "randomisation list": Term("A list, made before a trial starts, that says which treatment each new person "
                               "will get.", 15),
    "permuted block": Term("A short run of places in a randomisation list that holds each treatment equally "
                           "often, in a random order.", 15),
    "stratified randomisation": Term("A separate randomisation list for each group of people, such as each "
                                     "centre, so the treatments stay balanced within each group.", 15),
    "allocation concealment": Term("Keeping the randomisation list hidden from the people who recruit, so that "
                                   "nobody knows the next treatment in advance.", 15),
    "factor (of an experiment)": Term("Something an experiment sets on purpose, such as temperature. Its settings "
                                      "are its levels.", 15),
    "full factorial design": Term("An experiment that tries every combination of the levels of its factors.", 15),
    "replicate": Term("A separate plot, tank or animal that gets the same treatment. Readings from one tank are not "
                      "replicates.", 15),
    "completely randomised design": Term("An experiment in which all runs are put in one random order.", 15),
    "randomised block design": Term("An experiment in which each block holds every treatment once, in its own "
                                    "random order.", 15),
    "Latin square": Term("A layout in a grid in which each treatment is once in every row and once in every "
                         "column.", 15),
    "split plot": Term("A layout in which a factor that is hard to change goes on whole plots, and another factor "
                       "on the parts of each whole plot.", 15),
    "Latin hypercube sample": Term("A set of runs in which the range of each input is cut into as many slices as "
                                   "there are runs, with one run in each slice.", 15),
    "discrepancy": Term("A measure of how far a set of points is from being perfectly even. Smaller is more even.",
                        15),
    "survey design": Term("The plan by which a survey picked its rows: its weights, strata, clusters and "
                          "population sizes.", 15),
    "population size": Term("The number of rows in the population, or in one stratum of it. When much of it was "
                            "sampled, it makes the wobble smaller.", 15),
    "design-based estimate": Term("A number for the population worked out from the survey design. It describes "
                                  "the population that was sampled, not cause and effect.", 15),
    "design degrees of freedom": Term("The degrees of freedom of a survey design: the number of clusters, or of "
                                      "rows when there are none, minus the number of strata.", 15),
    "Woodruff interval": Term("An interval for a median or percentile from a survey, found by turning an interval "
                              "for a share back into values.", 15),
    "Rao-Scott correction": Term("A change to the chi-square test for survey data, so that its false alarms keep "
                                 "to the stated rate.", 15),
    "survey-weighted model": Term("A model in which each row counts by its weight, with the wobble of each effect "
                                  "taken from the survey design.", 15),
    # chapter 16: combining studies
    "meta-analysis": Term("Combining the results of several studies of the same question into one answer.", 16),
    "random-effects model": Term("A meta-analysis that lets each study have its own true effect. It estimates the "
                                 "average of the true effects and how much they differ.", 16),
    "between-study spread": Term("How much the true effects of the studies differ, beyond chance. Its usual names "
                                 "are tau and, for its square, tau-squared.", 16),
    "Q test": Term("A test of whether the studies of a meta-analysis differ by more than chance. Its starting claim "
                   "is that they all measured the same effect.", 16),
    "I-squared": Term("The share of the spread in the study results that is beyond chance. It says how much of the "
                      "spread is real, not how big the spread is.", 16),
    "Hartung-Knapp interval": Term("A confidence interval of a combined effect that allows for the between-study "
                                   "spread being estimated. simplydata never lets it be narrower than the older "
                                   "interval.", 16),
    "forest plot": Term("A picture of each study's result and interval, one row each, with the combined effect as a "
                        "diamond.", 16),
    "common-effect model": Term("A meta-analysis that assumes every study measured one and the same true effect. "
                                "It is also called a fixed-effect model.", 16),
    "DerSimonian-Laird method": Term("The classic way to estimate the between-study spread, in one step from the Q "
                                     "test. It tends to give too small a spread.", 16),
    "Paule-Mandel method": Term("A way to estimate the between-study spread by trying values until the studies "
                                "fit.", 16),
    "Peto's method": Term("A quick way to combine odds ratios from counts, from the events seen and expected in each "
                          "study. It suits rare events, groups of like size and small effects.", 16),
    "subgroup analysis": Term("Combining the studies of each group on its own, such as trials of each design.", 16),
    "test of subgroup difference": Term("A test of whether groups of studies differ in their combined effect.", 16),
    "meta-regression": Term("A line through the results of the studies against a number that describes each study, "
                            "such as its latitude.", 16),
    "meta-regression R squared": Term("The share of the between-study spread that the columns of a meta-regression "
                                      "account for. It is not the R squared of a line through rows.", 16),
    "funnel plot": Term("A picture of each study's result against its wobble, with the big studies at the top. "
                        "When small and large studies agree, it looks like an upside-down funnel.", 16),
    "publication bias": Term("Studies that found nothing being less often published, so that a combined effect of "
                             "the published ones is too big.", 16),
    "small-study effects": Term("Small studies finding different effects from large ones. Publication bias is one "
                                "cause among several.", 16),
    "Egger's test": Term("A test of whether a funnel plot is lopsided: whether small studies find different "
                         "effects.", 16),
    "Peters' test": Term("A test like Egger's, made for odds ratios from counts, with study size in place of the "
                         "wobble. simplydata also uses it for risk ratios.", 16),
    "trim and fill": Term("A what-if that guesses how many studies are missing from a lopsided funnel and adds "
                          "mirror images of them.", 16),
    # chapter 19: directions, places and extremes
    "circular data": Term("Values that go round in a circle, such as compass directions, times of day or months, "
                          "so that the largest value lies next to the smallest.", 19),
    "average direction": Term("The way the average of the directions points, when each direction is taken as an "
                              "arrow of length 1. Textbooks call it the circular mean.", 19),
    "resultant length": Term("The length of the average arrow of a set of directions, from 0 to 1. Near 1 the "
                             "directions point nearly the same way; near 0 they have no clear average direction.",
                             19),
    "circular standard deviation": Term("How widely directions spread around their average direction, in degrees "
                                        "or hours. It grows as the resultant length shrinks.", 19),
    "rose diagram": Term("A chart of directions with a bar round a compass for each slice of directions, as long "
                         "as the number of values in it.", 19),
    "Rayleigh test": Term("A test of whether directions favour one way, against the starting claim that every "
                          "direction is as likely as any other. It misses two clumps on opposite sides.", 19),
    "von Mises distribution": Term("The usual shape of one clump of directions round a circle: the circle's "
                                   "cousin of the bell curve.", 19),
    "von Mises concentration": Term("How tightly a von Mises shape gathers round its average direction. 0 means "
                                    "evenly spread.", 19),
    "spatial autocorrelation": Term("Values at nearby places being more alike than values at places far apart.",
                                    19),
    "Moran's I": Term("A measure of spatial autocorrelation: about 0 when values are scattered over the places at "
                      "random, above 0 when nearby values are alike, and below 0 when they are unlike.", 19),
    "spatial weights": Term("The choice of which places count as neighbours of each place, and how much each "
                            "one counts.", 19),
    "longitude and latitude": Term("A place on the earth given in degrees: longitude east or west, from -180 to "
                                   "180, and latitude north or south, from -90 to 90.", 19),
    "great-circle distance": Term("The shortest distance between two places over the round surface of the earth.",
                                  19),
    "variogram": Term("A curve of how much the values of two places differ, against how far apart the places "
                      "are.", 19),
    "semivariance": Term("Half the average squared difference between the values of pairs of places a given "
                         "distance apart.", 19),
    "nugget": Term("Where a variogram starts, at distance 0: the semivariance left between two samples from almost "
                   "the same spot.", 19),
    "partial sill": Term("How far a variogram rises above its nugget before it levels off.", 19),
    "variogram range": Term("The distance at which a variogram levels off. Places further apart than this are "
                            "unrelated.", 19),
    "kriging": Term("Filling in values between places from a fitted variogram, with an interval for each "
                    "filled-in value.", 19),
    "interpolation": Term("Filling in values between known points, such as the height between measured spots.",
                          19),
    "thin-plate spline": Term("A smooth, bendy surface laid through all the known points, used to fill in values "
                              "between them.", 19),
    "nearest neighbours": Term("The rows whose places lie closest to a given point.", 19),
    "convex hull": Term("The shortest fence around a set of points: the shape a rubber band takes when stretched "
                        "around them.", 19),
    "Delaunay triangles": Term("A way of joining points into triangles that avoids long thin ones: no point lies "
                               "inside the circle through any triangle's corners.", 19),
    "Voronoi region": Term("The part of an area that is closer to one point than to any other point.", 19),
    "block maxima": Term("The largest value of each block of time, such as the highest sea level of each year.",
                         19),
    "GEV distribution": Term("The family of curves that the largest values of many blocks follow. GEV stands for "
                             "generalised extreme value.", 19),
    "extreme-value shape": Term("The number that says how heavy the upper tail of a curve for extremes is: above 0 "
                                "a heavy tail, below 0 an upper limit.", 19),
    "return level": Term("A level with a chance of 1 in N of being reached in any one year, for an N-year return "
                         "period.", 19),
    "return period": Term("The N of an N-year return level: the average time between years that reach it.", 19),
    "threshold": Term("A level chosen so that only the values above it count as extremes.", 19),
    "mean excess": Term("The average amount by which the values above a threshold exceed it.", 19),
    "peaks over threshold": Term("Studying extremes from every value above a threshold, instead of only the "
                                 "largest value of each year.", 19),
    "generalised Pareto distribution": Term("The family of curves that the amounts above a high threshold follow.",
                                            19),
    "extremal index": Term("A number from 0 to 1 for how far extremes come in bursts. 1 means they come one at a "
                           "time.", 19),
    "declustering": Term("Keeping one peak from each burst of extremes, so that one storm counts once.", 19),
    # chapter 18: time series and forecasts
    "time series": Term("Readings of one thing taken one after another in time, usually at even steps.", 18),
    "window": Term("The few neighbouring rows that a rolling summary or a smoother uses at each row.", 18),
    "rolling summary": Term("A summary, such as a total, of the last few rows, worked out again at each row as the "
                            "window moves on.", 18),
    "lag": Term("An earlier reading put next to the current one, such as last month's value next to this "
                "month's.", 18),
    "differencing": Term("Replacing each reading by its change from the reading before. The changes often stay "
                         "around one level even when the readings climb.", 18),
    "smoother": Term("A method that replaces each reading by a summary of its neighbours, so that noise shrinks.",
                     18),
    "moving average": Term("The average of a few neighbouring readings, worked out again at each row.", 18),
    "running median": Term("The median of a few neighbouring readings at each row. It removes single spikes.", 18),
    "Savitzky-Golay filter": Term("A smoother that fits a small curve to each window, so that the height of peaks "
                                  "is kept.", 18),
    "exponential smoothing": Term("A weighted average of past readings in which the weights shrink the further "
                                  "back you go.", 18),
    "kernel regression": Term("A smooth curve in which each value is a weighted average of nearby values, nearer "
                              "ones counting more.", 18),
    "Mann-Kendall test": Term("A test of a rise or fall over time that compares every earlier reading with every "
                              "later one.", 18),
    "Sen's slope": Term("The median of the slopes between every pair of readings. A few odd readings hardly move "
                        "it.", 18),
    "seasonal Mann-Kendall test": Term("The Mann-Kendall test done within each season, such as each month compared "
                                       "only with the same month in other years.", 18),
    "season": Term("A pattern that repeats every cycle, such as more visitors each summer.", 18),
    "detrending": Term("Taking a fitted straight line away from a series, so that only the ups and downs around it "
                       "are left.", 18),
    "decomposition": Term("Splitting a series into a trend, a season and the rest, which add up to the series.",
                          18),
    "STL": Term("A decomposition that finds the season and the trend by loess. The name stands for season and "
                "trend by loess.", 18),
    "autocorrelation": Term("The correlation of a series with itself some rows back.", 18),
    "noise band": Term("The range that autocorrelations of pure noise stay within about 19 times in 20.", 18),
    "partial autocorrelation": Term("The autocorrelation some rows back once the links over fewer rows are taken "
                                    "into account.", 18),
    "Ljung-Box test": Term("A test of whether the first few autocorrelations, taken together, could come from pure "
                           "noise.", 18),
    "lag-dot chart": Term("A chart of each reading against the reading some rows earlier.", 18),
    "cross-correlation": Term("The correlation of one series with another shifted by some rows, for each "
                              "shift.", 18),
    "frequency of a cycle": Term("How often a cycle repeats in one unit of time, such as 5 times a second.", 18),
    "periodogram": Term("A chart or table of how much of the spread of a series each frequency carries.", 18),
    "Lomb-Scargle periodogram": Term("A periodogram for readings taken at uneven times.", 18),
    "steady series": Term("A series that keeps the same average and spread over time, and comes back to its level "
                          "after each swing.", 18, textbook="stationary"),
    "unit root": Term("The way a series wanders when each reading is the one before plus a new random step.", 18),
    "ADF test": Term("The augmented Dickey-Fuller test. It starts from the claim that a series wanders, so a small "
                     "p-value says steady.", 18),
    "KPSS test": Term("A test that starts from the claim that a series is steady, so a small p-value says it "
                      "wanders.", 18),
    "Zivot-Andrews test": Term("An ADF test that allows one jump in the level, placed by the test itself.", 18),
    "range unit-root test": Term("A test of wandering that counts how often a series sets new highs and lows.",
                                 18),
    "Leybourne-McCabe test": Term("A test like KPSS that starts from a steady series, and lets each reading depend "
                                  "on the ones before.", 18),
    "change point": Term("A place in a series where the level jumps to a new value.", 18),
    "PELT": Term("A fast search that finds the best set of change points for a given penalty.", 18),
    "change-point penalty": Term("The price each extra change point must pay. A larger penalty finds fewer "
                                 "points.", 18),
    "Pettitt's test": Term("A rank test of whether a series has one change in its level. It tries every split and "
                           "keeps the one where the ranks before and after differ most.", 18),
    "interrupted time series": Term("A study of a series before and after an event of known date, asking whether "
                                    "the level or the trend changed.", 18),
    "level change": Term("In an interrupted time series, the jump of the line at the event.", 18),
    "slope change": Term("In an interrupted time series, how much steeper or flatter the line is after the "
                         "event.", 18),
    "comparison series": Term("A series like the one studied, but without the event, used to rule out other "
                              "causes.", 18),
    "forecast": Term("A best guess of future readings, worked out from the past of the series.", 18),
    "Holt-Winters exponential smoothing": Term("Exponential smoothing with a running level, trend and season, "
                                               "each nudged towards every new reading.", 18),
    "smoothing weight": Term("A number from 0 to 1 that says how far an estimate moves towards each new reading. "
                             "Near 0, it hardly moves.", 18),
    "ARIMA model": Term("A forecast model built from past readings, differences and past forecast errors.", 18),
    "seasonal ARIMA": Term("An ARIMA model with extra parts one season back, such as 12 months.", 18),
    "drift": Term("A slow rise or fall over time. In an ARIMA model, the rise per step that the forecast carries "
                  "on.", 18),
    "ETS form": Term("The kind of exponential smoothing: added or multiplied errors, the kind of trend and the kind "
                     "of season.", 18),
    "damped trend": Term("A trend that flattens out the further ahead the forecast looks.", 18),
    "held-back readings": Term("The last readings of a series, hidden from a forecast method so that its forecasts "
                               "can be checked on them.", 18),
    "MASE": Term("The average forecast error divided by the average one-step error of a simple forecast within the "
                 "fitted readings. Below 1 means smaller errors than that yardstick.", 18),
    "Diebold-Mariano test": Term("A test of whether two forecast methods made errors of different size on the same "
                                 "readings.", 18),
    "vector autoregression": Term("A model in which each of several series is explained by the past of all of "
                                  "them.", 18),
    "Granger test": Term("A test of whether the past of one series helps predict another, beyond that series' own "
                         "past. It is about prediction, not cause.", 18),
    "autoregressive distributed lag model": Term("A model that explains a series by its own past and by another "
                                                 "series now and in the past.", 18),
    "outside column": Term("A column that helps a forecast of another column. Its future values must be "
                           "known.", 18),
    "wander together": Term("Two series wander together when each one wanders but the gap between them stays "
                            "steady.", 18, textbook="cointegrated"),
    "Engle-Granger test": Term("A test of whether series wander together. It asks whether the gap between them "
                               "wanders.", 18),
    "long-run effect": Term("How far one series moves for each 1 of another, once things have settled.", 18),
    "bounds test": Term("A test of a long-run link between series, with one p-value if they are steady and one if "
                        "they wander.", 18),
    # chapter 20: cause and effect from observational data
    "observational study": Term("A study that records who had a treatment, without choosing who gets it.", 20),
    "counterfactual": Term("What would have happened to the same person under the other treatment. It can never be "
                           "seen.", 20),
    "propensity score": Term("A row's chance of being in the treated group, given the columns you measured.", 20),
    "weighting by the propensity score": Term("Giving each row a weight of 1 divided by its chance of being in its "
                                              "own group, so that, if the propensity model is right, the groups "
                                              "become alike on average in the measured columns and the answer is the "
                                              "effect for everyone. Textbooks call it inverse probability "
                                              "weighting.", 20),
    "effect for everyone": Term("The average effect of a treatment if everyone in the table had it, against if no "
                                "one had. Textbooks call it the ATE.", 20),
    "standardised difference": Term("The gap between two groups' averages of a column, in standard deviations, "
                                    "like Cohen's d (chapter 4). Within 0.1 is the usual guide for balance of the "
                                    "measured columns.", 20),
    "balance of the measured columns": Term("Two groups have it when they are alike in each measured column: every "
                                            "standardised difference within about 0.1. Not the balanced data of "
                                            "chapter 8, which is about equal numbers of rows.", 20),
    "balance table": Term("A table of the standardised difference of each column, before and after making the "
                          "groups alike.", 20),
    "overlap of the groups": Term("Every kind of person in the table had some chance of each treatment. Textbooks "
                                  "call it positivity.", 20),
    "matching on the propensity score": Term("Pairing each row of one group with the row of the other group whose "
                                             "propensity score is closest, among those not yet used, then comparing "
                                             "the pairs.", 20),
    "effect among the treated": Term("The average effect of a treatment among the people who had it. Textbooks "
                                     "call it the ATT.", 20),
    "caliper": Term("The largest gap allowed between the propensity scores of two partners in matching, in "
                    "standard deviations of the log odds of the score.", 20),
    "exact matching": Term("Comparing each row only with rows of the other group that have the same value in every "
                           "matched column.", 20),
    "coarsened exact matching": Term("Exact matching after a number column is cut into a few groups, so that rows "
                                     "in the same group count as alike.", 20),
    "effect in the rows that found a match": Term("The effect among the rows left after matching, when some rows "
                                                  "of the group the effect is about (for everyone, of either group) "
                                                  "found no partner. MatchIt calls it the ATM.", 20),
    "mediator": Term("A column through which a treatment works, such as confidence between a workshop and "
                     "depression.", 20),
    "indirect effect": Term("The part of a treatment's effect that goes through a mediator.", 20),
    "direct effect": Term("The part of a treatment's effect that does not go through the mediator.", 20),
    "total effect": Term("The whole effect of a treatment: its direct and indirect effects together.", 20),
    "collider": Term("A column that two other columns both change. Allowing for it can create a link between them "
                     "that is not there.", 20),
    "difference-in-differences": Term("The change over time in a treated group minus the change in an untreated "
                                      "group.", 20),
    "parallel trends": Term("The assumption of difference-in-differences: without the treatment, both groups would "
                            "have changed alike.", 20),
    # chapter 21: Bayesian answers
    "Bayesian": Term("A way of doing statistics that joins what was believed before the data with the data, and "
                     "gives answers as chances, given the data and the prior.", 21),
    "prior": Term("What is believed about a value before the data, given as a curve over its possible values.", 21),
    "likelihood": Term("How likely the data are for each possible value. It is not the likelihood ratio of a "
                       "diagnostic test.", 21),
    "posterior": Term("What is believed about a value after the data: the prior and the likelihood joined.", 21),
    "credible interval": Term("The middle 95 % of the posterior. Given the data, the model and the prior, the value "
                              "lies in it with a 95 % chance.", 21),
    "uninformative prior": Term("A prior that adds as little as it can, so that the data decide almost alone. "
                                "For an average it takes every value as equally likely; for a spread it is vague but "
                                "not flat (the Jeffreys prior).", 21),
    "Bayes factor": Term("How many times as likely the data are under one claim as under another. Near 1, the data "
                         "cannot tell the two apart.", 21),
    "prior width": Term("How large the effects are that the prior of a Bayes factor expects. A wider prior expects "
                        "larger effects.", 21),
    "JZS prior": Term("The usual prior of a Bayes factor t-test: a Cauchy curve on the effect size, of width 0.707 "
                      "by default. A Cauchy curve is a bell shape with long tails.", 21),
    "prior odds": Term("How many times as likely one claim is as another, before the data.", 21),
    "posterior odds": Term("How many times as likely one claim is as another, after the data: the prior odds times "
                           "the Bayes factor.", 21),
    "sampling plan": Term("How a table of counts was collected: which totals were fixed before the data came "
                          "in.", 21),
    "posterior median": Term("The middle of the posterior: the value with half the posterior on each side.", 21),
    "stretched beta prior": Term("The usual prior of a Bayes factor for a correlation: a curve over the values from "
                                 "-1 to 1. Width 1 takes them all as equally likely; smaller widths favour values near "
                                 "0.", 21),
    "chain": Term("A run of draws from a posterior, each new draw starting from the last.", 21,
                  textbook="Markov chain Monte Carlo"),
    "draws": Term("Values a computer takes at random: rows for the bootstrap (chapter 3), or values from a "
                  "posterior to learn its shape (chapter 21).", 21),
    "R-hat": Term("A check of whether several chains agree. Near 1 they do; the guide is below 1.01.", 21),
    "effective draws": Term("How many independent draws the chains are worth. The guide is 400 or more.", 21,
                            textbook="effective sample size"),
    "divergent transition": Term("A step where a chain could not follow the posterior. Even a few may bias the "
                                 "draws, so they must never be ignored.", 21),
    "weakly informative prior": Term("A prior that keeps values within a broad range, on the scale of the data, and "
                                     "leaves the rest to the data. It does not stop every impossible value.", 21),
    "variance between the groups": Term("How far the groups' own levels spread in a mixed model, in squared units "
                                        "of the outcome.", 21),
    "posterior predictive check": Term("A picture of the real data over many sets of data made up by the fitted "
                                       "model. If the model fits, the real data look like one more set.", 21),
    "prior predictive check": Term("A picture of data made up from the priors alone, before the data, to see "
                                   "what the priors allow.", 21),
    # chapter 17: patterns across many columns
    "principal component analysis": Term("A method that turns many linked number columns into a few new columns "
                                         "that hold most of their spread.", 17),
    "principal component": Term("One of the new columns of a principal component analysis: a weighted sum of the "
                                "old columns, along a direction in which the rows spread a lot.", 17),
    "component weight": Term("How much one old column counts in a principal component.", 17),
    "share of the spread explained": Term("The part of the total spread of the columns that one component or "
                                          "axis holds, in %.", 17),
    "covariance matrix": Term("A square table with the spread of each column and the covariance of every pair of "
                              "columns.", 17),
    "Bartlett's test of sphericity": Term("A test of whether a set of columns is linked at all, against the "
                                          "claim that every correlation between them is 0. It is neither "
                                          "Bartlett's test of equal spreads nor the sphericity of repeated measures.",
                                          17),
    "bell-shaped together": Term("Several columns are bell-shaped together when each column, and every weighted "
                                 "sum of them, is bell-shaped. Each pair then makes an oval cloud of dots.", 17,
                                 textbook="multivariate normality"),
    "Henze-Zirkler test": Term("A test of whether several columns are bell-shaped together. It compares the "
                               "distances between the rows with those a joint bell shape gives.", 17),
    "Mardia's test": Term("Two tests of whether several columns are bell-shaped together: one of how lopsided they "
                          "are together, one of their tails.", 17),
    "Royston's test": Term("A test of whether several columns are bell-shaped together that joins the Shapiro-Wilk "
                           "test of each column, or a close cousin of it, into one.", 17),
    "hidden factor": Term("In factor analysis, an ability or cause that nobody measured directly, seen only "
                          "through the columns it drives. It is not a grouping column.", 17),
    "factor analysis": Term("A method that looks for a few hidden factors behind many linked columns, and splits "
                            "each column into a shared part and its own part.", 17),
    "loading": Term("How strongly one column goes with one hidden factor, usually between -1 and 1.", 17),
    "shared part": Term("The share of a column's spread that comes from the hidden factors.", 17, "communality"),
    "parallel analysis": Term("A way to choose the number of hidden factors: keep those that stand out more than "
                              "in random data of the same size.", 17),
    "rotation": Term("Turning the hidden factors so that each column loads on few of them. It changes the "
                     "loadings, not the fit.", 17),
    "confirmatory factor analysis": Term("Factor analysis in which you say beforehand which column goes with "
                                         "which hidden factor, and then test how well that fits.", 17),
    "structural equation model": Term("A model of hidden factors with paths between them, such as one factor "
                                      "explaining another.", 17),
    "CFI": Term("The comparative fit index: how much better a model fits than one in which the columns are "
                "unrelated, up to 1.", 17),
    "TLI": Term("The Tucker-Lewis index: like the CFI, but with a penalty for each value the model estimates.",
                17),
    "RMSEA": Term("The root mean square error of approximation: the misfit of a model for each degree of "
                  "freedom. 0 means none.", 17),
    "SRMR": Term("The standardised root mean square residual: the average gap between the correlations a model "
                 "implies and those in the data.", 17),
    "modification index": Term("How much the chi-square of a model would drop if one more path were added.", 17),
    "canonical correlation": Term("The correlation between a weighted sum of one set of columns and a weighted "
                                  "sum of another, with the weights chosen to make it as large as it can be.", 17),
    "cluster of similar rows": Term("A group of rows that a clustering method puts together because they are "
                                    "alike. Not a cluster of a study design, such as a school.", 17),
    "k-means": Term("A clustering method that puts each row in the cluster with the nearest average. You choose "
                    "the number of clusters beforehand.", 17),
    "silhouette width": Term("How well a row sits in its cluster: near 1 well inside, near 0 between two "
                             "clusters, below 0 probably in the wrong one.", 17),
    "hierarchical clustering": Term("Clustering that joins the closest rows or groups step by step until all "
                                    "rows are in one group.", 17),
    "cluster tree": Term("A picture of hierarchical clustering: the height of each join is the distance at "
                         "which two groups meet.", 17, "dendrogram"),
    "linkage": Term("How hierarchical clustering measures the distance between two groups of rows, such as the "
                    "average distance between their rows.", 17),
    "inversion": Term("A join in a cluster tree that is lower than an earlier one. Centroid and median linkage "
                      "can give it.", 17),
    "cophenetic correlation": Term("The correlation between the distances of the rows and the heights at which "
                                   "the cluster tree joins them: how well the tree keeps the distances.", 17),
    "distance": Term("A number for how different two rows are across many columns. 0 means the same.", 17),
    "Euclidean distance": Term("The straight-line distance between two rows, as with a ruler.", 17),
    "double zero": Term("A kind that two rows both lack. For species it says little about how alike the rows "
                        "are.", 17),
    "Bray-Curtis distance": Term("A distance for counts, from 0 (the same counts) to 1 (nothing shared). It "
                                 "ignores double zeros.", 17),
    "Jaccard distance": Term("A distance from present or absent only: the share of the kinds found in either "
                             "row that are found in only one.", 17),
    "Mahalanobis distance": Term("A straight-line distance that allows for the spread and the links of the "
                                 "columns.", 17),
    "Hausdorff distance": Term("How far apart two sets of points are: the longest way from a point of one set "
                               "to its nearest point of the other.", 17),
    "NMDS": Term("Non-metric multidimensional scaling: a map of the rows that keeps the order of their "
                 "distances.", 17),
    "stress": Term("How badly an NMDS map keeps the order of the distances. 0 is perfect.", 17),
    "principal coordinate analysis": Term("A map of the rows that keeps the size of their distances as well as "
                                          "it can. With straight-line distances it is the same as PCA.", 17),
    "eigenvalue": Term("The amount of the differences between rows that one axis of a map holds.", 17),
    "compositional data": Term("Columns that are parts of a whole, such as shares or reads, so that only how "
                               "they compare within a row means something.", 17),
    "Aitchison distance": Term("The straight-line distance between the centred log ratios of two rows. It suits "
                               "compositional data.", 17),
    "correspondence analysis": Term("A map of the rows of a table of counts by their profiles, using "
                                    "chi-square distances.", 17),
    "profile": Term("A row of counts turned into shares of its total.", 17),
    "chi-square distance": Term("A distance between two profiles in which the gap in each column is weighed by "
                                "how rare that column is.", 17),
    "total inertia": Term("How different the profiles of a table are in all. Each axis of a correspondence "
                          "analysis holds a share of it.", 17),
    "multiple correspondence analysis": Term("Correspondence analysis of several columns of groups, such as the "
                                             "answers to a survey.", 17),
    "make-up": Term("The whole set of counts of a row, such as all the plants of a plot.", 17),
    "PERMANOVA": Term("A test of whether groups differ in make-up, from the distances between rows and a "
                      "p-value from shuffles.", 17),
    "pseudo-F": Term("The number PERMANOVA and redundancy analysis test: the explained differences next to the "
                     "leftover ones.", 17),
    "spread check": Term("A test of whether groups differ in the spread of their rows around each group's "
                         "centre, as with vegan's betadisper.", 17),
    "ANOSIM": Term("A test of whether groups differ, from the ranks of the distances between rows. Its R runs "
                   "from -1 to 1, and is usually between 0 and 1.", 17),
    "SIMPER": Term("A list of how much each column adds to the Bray-Curtis difference between two groups. A "
                   "description, not a test.", 17),
    "linear discriminant analysis": Term("A method that finds the mixes of columns that best separate known "
                                         "groups, and a rule to place new rows in them.", 17),
    "leave-one-out": Term("Checking a rule by making it without one row, testing it on that row, and doing this "
                          "for every row.", 17),
    "redundancy analysis": Term("A regression with a whole make-up as the outcome: how much of the differences "
                                "between rows some number columns explain.", 17),
    "Hellinger transformation": Term("Turning each row's counts into the square roots of their shares, so that "
                                     "straight-line methods suit species counts.", 17),
    "canonical correspondence analysis": Term("Redundancy analysis on the profiles of a table of counts, as in "
                                              "correspondence analysis.", 17),
    "Mantel test": Term("A test of whether two tables of distances between the same rows are correlated.", 17),
    "Procrustes analysis": Term("Turning and scaling one map of the rows to fit another, and saying how well "
                                "they match.", 17),
    "richness": Term("The number of kinds present in a row.", 17),
    "evenness": Term("How equally the counts of a row are spread over its kinds.", 17),
    "Shannon diversity": Term("A diversity number from the logs of the shares, which grows with both richness "
                              "and evenness.", 17),
    "Simpson's index": Term("The chance that two counts drawn at random from a row are of different kinds. "
                            "Simpson's own number is 1 minus this.", 17),
    "Hill number": Term("A diversity number given as a number of equally common kinds. Order 0 is the richness, "
                        "order 1 comes from Shannon and order 2 from Simpson.", 17),
    "effective number of kinds": Term("The number of equally common kinds that would give the same diversity.",
                                      17),
    "rarefaction": Term("The richness a row would be expected to show at a smaller, fixed total count.", 17),
    "richness curve": Term("A curve of the expected richness of a row at each total count.", 17),
    "Chao1": Term("An estimate of how many kinds there are in all, seen and unseen, from the kinds seen once or "
                  "twice. It is a lower bound.", 17),
    "log ratio": Term("The log of one part over another, or over the typical part of the row.", 17),
    "centred log ratio": Term("The log of each part of a row over the geometric mean of the row (clr).", 17),
    "zero replacement": Term("Putting a small value in place of a zero count, so that its log exists.", 17),
    "pseudocount": Term("A number, such as 1, added to every count so that no count is zero.", 17),
}
