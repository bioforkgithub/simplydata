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
    "weight": Term("How much a row counts in a summary, such as how many pieces one sale stands for.", 1),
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
    # chapter 3
    "wobble": Term("How much a number worked out from a sample, such as an average, would move if you took another "
                   "sample of the same size. Bigger samples wobble less.", 3, textbook="standard error"),
}
