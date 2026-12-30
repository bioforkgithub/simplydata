"""The plan of the book "Statistics with simplydata": its 21 chapters, what counts as statistics, and where each word goes.

The book explains every statistics method simplydata has: what it does, when to use it, and how to read the
answer. One chapter holds one group of methods, in the order of a standard statistics course. One entry explains one
method (Entry below). The chapters are written one at a time; a chapter whose entries are written has built=True.

Three things are kept here, by hand:

* CHAPTERS: the chapters in order, with the home words of each (the chapter where a word is first taught).
* STATS_GROUPS: the groups of simplydata.learn.GROUPS whose words count as statistics. Every one of those words, and
  every option entry of them in simplydata._method_basis.BASIS and simplydata._underneath.UNDERNEATH, belongs to
  exactly one chapter: the home chapter of its word, or the chapter named in OPTION_CHAPTERS. LEFT_OUT names a word
  of those groups that is not a statistics method, with the reason.
* checklist.csv (beside this file): the topic checklist of statistics, one row per topic, with the chapter it belongs
  to. status "covered" or "partly": simplydata does it (an entry of that chapter explains it); "gap": simplydata does
  not do it yet, and the appendix "Not in simplydata yet" names the package that does it today (who_does_it_today),
  the official page of that function (learn_here) and how to carry on there with simplydata's hand-over words
  (how_today). "partly" topics are
  in their chapter, and the part that is missing is in the appendix too. When simplydata gains a method, its row
  changes from "gap" to "covered" and an entry of its chapter lists its ID.

A chapter's entries are in docs/stats_book/<folder>.py, in a list ENTRIES of Entry. tests/test_stats_book.py checks
all of this: every statistics word and option has one chapter, every topic is in one place, and the entries of a
written chapter cover exactly the words, options and topics of that chapter. The tests of a chapter not written yet
are skipped with the reason "chapter N not written yet".
"""

from __future__ import annotations

import csv
import importlib
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
CHECKLIST = HERE / "checklist.csv"
STATUSES = ("covered", "partly", "gap")

TITLE = "Statistics with simplydata"
SUBTITLE = "What each method does, when to use it, and how to read the answer"
TAGLINE = "Easy to do, and you know why you're doing it."

# The front of the book, written by hand (rule 1 of the template: as easy as possible)
FRONT = {
    "how": (
        "This book is for students and researchers who use statistics. It explains each statistics method that "
        "simplydata has. For each one, it says what the method does, when to use it, and how to read the answer. "
        "You need no maths beyond adding, multiplying and dividing. You need a little Python: enough to type a line "
        "and run it.",
        "The chapters follow the order of a statistics course. Chapter 1 describes data. Later chapters compare "
        "groups, fit lines and models, and plan studies. Each chapter explains a few ideas in plain words first. "
        "Then come the methods, one entry each.",
        "Every entry has the same parts, in the same order. “Your question” says what the method answers, in "
        "everyday words. “The idea” explains how it works, starting from an example. “Use it when” and “Do not "
        "use it when” say which data it fits, and what to use instead. “In simplydata” gives the code, and below "
        "it what the code printed. “Reading the answer” goes through that answer line by line. “Underneath” names "
        "the package that does the work. “Sources” lists the papers and books behind the method.",
        "“The data” says what a made-up practice table holds. Then every entry has a shaded box called “Further "
        "explanation”. It is for "
        "readers new to statistics. It explains the ideas behind the method from the very start. It uses everyday "
        "words and examples, and no formulas. If you know these ideas already, skip the box and go on to “The "
        "idea”. The rest of the entry reads well without it.",
        "Every example runs as it is. Install simplydata with pip install simplydata, start Python and type the "
        "lines. The examples use practice tables that come with simplydata, read with sdata.get_example(...). So "
        "you need no files of your own.",
        "Some methods come from R, because no Python package gives them. For those, install R, then "
        "pip install \"simplydata[r]\". Without R, simplydata says what is missing and how to add it. This book was "
        "made with R, so it shows the answers that use R.",
        "Statistics is large, and simplydata does not do all of it yet. The appendix “Not in simplydata yet” lists "
        "the topics it lacks. For each one it names a package that does it today.",
    ),
    "questions": (
        "Do you know your question, but not the name of the method? Find the question here. It points to the "
        "method, the simplydata word and the page."),
    "appendix": (
        "These topics of statistics are not in simplydata yet. Each line names a package that does it today. "
        "The code in front of a topic, such as U10, is its number in the list this book was planned from. “Learn it” "
        "gives the official page of that function. “How to do it today” shows how to carry your table "
        "over and carry on in that package. Coming soon: a topic leaves this list when simplydata gains it, and its "
        "chapter then explains it. The importance "
        "is 1 for topics taught in most courses, 2 for topics common in some fields and 3 for specialist topics."),
}


class Entry(NamedTuple):
    """One method of the book, written by hand in a chapter file.

    keys:       the keys of simplydata.learn, BASIS and UNDERNEATH that this entry explains ("table.compare_averages_of",
                'table.explain outcome="counts"'). Each key of the chapter is in exactly one entry. An entry can have
                no key when its method is a case of a word taught elsewhere (one-way ANOVA is compare_averages_of with
                three groups).
    checklist:  the IDs of checklist.csv this entry covers (status covered or partly, in this chapter)
    title:      the plain name first, the textbook name second: "Two averages: Welch's t-test"
    question:   the question in the reader's words; it also makes the table "Which method for my question?"
    idea:       what the method does and why it works, in plain words, starting from an example
    use_when:   the kinds of data and design it fits (3 to 5 lines)
    not_when:   when not to use it, each line naming the simplydata word or option to use instead, and its chapter
    code:       where the code comes from, taken by key from an example that is already tested, in order:
                "help:<learn key>" (the manual's example of the word, simplydata.learn.HELP_EXAMPLES),
                "underneath:<key>" (the simplydata side of a "The same underneath" box, UNDERNEATH),
                "steps:<key>" (a step of the book "Understanding N Packages", docs/book/steps.py),
                "case:<word>|<title>" (a case of the reliability study, validation/cases*.py) or
                "example:<practice table>" (only table = sdata.get_example("<practice table>"), for steps that
                start from a table read before)
    reading:    how to read the printed answer, line by line, and what to write in a report
    references: keys of simplydata._method_basis.REFERENCES
    terms:      the terms of glossary.py this entry explains for the first time in its chapter
    further:    the box "Further explanation": the ideas the entry rests on, explained from zero for a reader new to
                statistics, one paragraph per string. Readers who know them skip it; the entry reads well without it.
    """

    keys: tuple
    checklist: tuple
    title: str
    question: str
    idea: str
    use_when: tuple
    not_when: tuple
    code: tuple
    reading: str
    references: tuple
    terms: tuple = ()
    further: tuple = ()


class Chapter(NamedTuple):
    number: int
    folder: str          # the chapter's file is docs/stats_book/<folder>.py
    title: str
    words: tuple         # the home words of the chapter: keys of simplydata.learn
    opening: str = ""    # "What this chapter is about", written with the chapter
    built: bool = False  # True when the chapter's entries are written


# ---------------------------------------------------------------- what counts as statistics
STATS_GROUPS = (
    "Statistics", "Summaries", "Statistical tests", "Risks and rates", "Diagnostic tests", "Agreement and reliability",
    "Fitting", "Distributions", "Models", "Patterns across columns", "Directions, places and extremes", "Survival",
    "Combining studies", "Smoothing and trend", "Forecasts", "Planning a study", "Planning and surveys", "Empty cells",
)

# Words of STATS_GROUPS that are not statistics methods: word -> the reason. None today. (Outside these groups, and
# so not in the book: table.keep_random_rows, the numbers words nums.find_average ... nums.turn_into_ranks and
# nums.make_random_picks, and the signal words of "Cycles and filters", which the manual teaches.)
LEFT_OUT: dict[str, str] = {}

# ---------------------------------------------------------------- the chapters, in the order of a statistics course
CHAPTERS = [
    Chapter(1, "ch01_describing_data", "Describing data", (
        "table.count_rows", "table.count_each", "table.find_average_of", "table.find_median_of",
        "table.find_total_of", "table.find_smallest_of", "table.find_biggest_of",
        "table.find_standard_deviation_of", "table.find_summary_of", "table.find_percent_of_rows_where",
        "table.count_different_values_in", "table.get_different_values_in", "table.find_percentile_of",
        "table.find_most_common_of", "table.count_empty_cells_in", "table.remove_rows_with_empty_cells_in",
        "table.fill_empty_cells_in", "table.add_is_empty_column", "table.remove_rows_that_are_all_empty",
        "table.remove_columns_that_are_all_empty", "table.fill_empty_cells_from",
        "table.show_rows_with_empty_cells_in", "show=", "error=", "draw_error_bars", "draw_density",
        "draw_count_bars", "draw_all_dots", "draw_side_histograms", "draw_cumulative_share",
        "sdata.draw_all_pairs", "draw_answer_bars"),
        opening=(
            "This chapter is about the first look at your data. Before any test, you want to know what the table "
            "holds. How many rows are there? Which values turn up, and how often? Where is the middle, and how far "
            "do the values spread? Are some values strange? Are some cells empty? Each entry answers one of these "
            "questions with simplydata words. The answers are counts, summaries, short tables and charts. None of "
            "them is a test. They describe the rows you have, and say nothing yet about the rows you did not "
            "measure. Chapter 3 takes that next step. The examples use practice tables that come with simplydata. "
            "The table \"marks\" holds the test marks of 18 made-up children in three classes, in three subjects. "
            "The table \"shop\" holds the daily sales of two made-up shops, with some cells left empty. Read the "
            "entries in order the first time. Later, use them to look things up."
        ),
        built=True),
    Chapter(2, "ch02_probability", "Probability and distributions", (
        "sdata.distribution", "table.fit_distribution_to", "table.compare_distributions_for",
        "table.find_likely_values_below_limit_of", "nums.fit_distribution", "dist.find_chance_that_value",
        "dist.find_density_at", "dist.find_percentile", "dist.find_cut_off", "dist.find_middle_range",
        "dist.find_average", "dist.find_median", "dist.find_standard_deviation", "dist.find_variance",
        "dist.show_summary", "dist.make_random_numbers", "dist.draw_chart", "dist.turn_into_table",
        "dist.show_parameters", "dist.take_function", "sdata.find_parameter_that_gives", "fit_distribution",
        "draw_qq_dots",
        # book gaps, batch B: the Venn diagram ("A and B", "A or B")
        "draw_shared_circles"),
        opening=(
            "Chapter 1 described the rows you have. This chapter is about the shapes that values can follow. A "
            "shape, such as the bell shape, is called a distribution. It says how likely each value is. Once you "
            "know the shape, you can ask it questions. How likely is a value above 80? Below which value do 95 % "
            "of values lie? What would values drawn from it look like? The first entry starts with chances you "
            "can count, by listing every outcome, as for two dice. The next entries ask the questions "
            "above of shapes you choose yourself. The later entries go the other way. They start from your data and find "
            "the shape that fits it, compare shapes, and check a shape by eye. Tests in later chapters rest on "
            "these ideas. A test asks how likely its answer would be if only chance were at work. The examples "
            "use shapes typed in the code, and practice tables such as \"shop\", \"marks\", \"trial\" and "
            "\"fruit\"."
        ),
        built=True),
    Chapter(3, "ch03_samples_and_tests", "Samples, confidence intervals and the idea of a test", (
        "table.find_interval_of", "table.compare_average_to", "table.compare_percent_to",
        "table.compare_shape_to", "table.check_random_order", "table.compare_counts_to"),
        opening=(
            "Chapters 1 and 2 described the rows you have and the shapes values can follow. This chapter takes "
            "the next step. Your rows are usually a sample: a few of the people or things you care about. All of "
            "them together are the population. You want to learn about the population from the sample. Two tools "
            "do most of this work. A confidence interval gives a range of values for the population that fit your "
            "sample well. A test asks whether one chosen value, such as an average of 60, fits your sample. Its "
            "answer is a p-value: how often data this far from the chosen value, or further, would turn up by chance "
            "alone, if that value were true. "
            "Both rest on one idea. A number from a sample wobbles: another sample would give another number. The "
            "first entries measure this wobble and turn it into intervals. Then come tests of one column: its "
            "average, its percent, its shape, its order and its counts. Chapter 4 compares two groups. The "
            "examples use the practice tables \"marks\", \"school\", \"shop\" and \"growth\"."
        ),
        built=True),
    Chapter(4, "ch04_two_groups", "One and two groups", (
        "table.compare_averages_of", "table.compare_before_and_after", "sdata.compare_averages",
        "table.compare_shapes_of",
        # book gaps, batch B: r from a reported t, z, d or odds ratio (effect size conversions)
        "sdata.find_correlation_from"),
        opening=(
            "Chapter 3 tested one column against a value chosen beforehand. This chapter compares two sets of "
            "values. There are two kinds of comparison. In the first, the groups hold different people, such as "
            "pupils with and without breakfast. These are independent groups. In the second, the same people are "
            "measured twice, such as pain before and after a treatment. This is paired data. The two kinds need "
            "different tests. The first entries compare two averages, then two groups by ranks. Then come tests "
            "for groups with different spreads or extreme values, and a test from a paper's summary numbers. "
            "Next come paired values: numbers, scores and yes or no answers. The last entries compare whole "
            "shapes, of two groups or more. The examples use the practice tables \"school\", \"marks\" and "
            "\"clinic\". Chapter 5 compares three groups or more."
        ),
        built=True),
    Chapter(5, "ch05_several_groups", "Several groups", (
        "table.compare_each_pair_of", "table.compare_spreads_of"),
        opening=(
            "Chapter 4 compared two groups. This chapter compares three groups or more. A study may count "
            "buttercups in three fields, or grow seedlings at eight doses. The first question is whether the "
            "groups differ at all. One overall test answers it for all the groups at once. The first entries give "
            "these overall tests: of averages, of ranks, of medians, of trimmed averages and of a trend. One more tests several "
            "columns together. Then come the follow-up tests. They ask which pairs of groups differ. Each pair is "
            "a new chance of a false alarm, so these tests allow for the number of pairs. The last entries "
            "compare spreads instead of averages. The examples use the practice tables \"meadow\", "
            "\"toxicity\", \"school\", \"clinic\", \"marks\" and \"admissions\". Chapter 6 turns to counts "
            "and percents."
        ),
        built=True),
    Chapter(6, "ch06_counts_risks_rates", "Counts and tables, risks and rates", (
        "table.compare_counts_of", "sdata.compare_counts", "table.compare_risks", "table.compare_rates",
        "table.find_rate_of", "sdata.compare_risks", "sdata.compare_rates",
        # book gaps, batch A: the mosaic plot of two columns of kinds
        "draw_share_tiles"),
        opening=(
            "Chapters 3 to 5 compared numbers, such as marks and waiting times. This chapter is about counts. "
            "Many questions ask how often something happens: who caught an infection, who died, who passed. The "
            "first entries ask whether two columns of kinds are linked, from a cross table of counts. One asks "
            "the same of three columns. They cover large tables and small ones, and show which cells and which "
            "pairs of groups stand out. Then come "
            "risks: how much more often an event happens in one group than in another. Some people are followed "
            "longer than others, so the next entries count events per unit of time. These are rates. The last "
            "entries make rates fair across ages, and give the share of each kind with intervals. The examples "
            "use the practice tables \"clinic\", \"marks\", \"school\" and \"deaths_by_age\". Chapter 7 "
            "turns to links between two columns of numbers."
        ),
        built=True),
    Chapter(7, "ch07_correlation_and_lines", "Correlation, lines and curves", (
        "table.find_correlation_between", "table.compare_correlations", "table.fit_line", "table.fit_curve",
        "table.fit_formula", "table.fit_dose_response", "table.find_best_power_of", "fit_line", "fit_curve",
        "fit_formula", "fit_dose_response", "draw_curve", "draw_smooth_line"),
        opening=(
            "Chapter 6 linked columns of kinds, such as ward and infection. This chapter links columns of numbers, "
            "such as hours of study and marks. The first entries measure how closely two columns go up or down "
            "together. That number is a correlation, and it runs from -1 to 1. There are kinds for straight links, "
            "for ranks, for ordered groups, for hidden bell curves and for links of any shape. Then come lines. A line through the dots "
            "says how much one column changes when the other goes up by one. Some lines suit two columns that both "
            "carry error, and some are hard for outliers to pull. Then come curves: curves with a bend, curves from "
            "a formula and dose-response curves. The last entries draw smooth lines and find a power that makes "
            "values more bell-shaped. A link between two columns never shows on its own that one causes the "
            "other. The examples use the practice tables \"marks\", \"clinic\", \"ability_tests\", "
            "\"course_feedback\", "
            "\"school\", \"culture\", \"growth\", \"toxicity\", \"weather\" and \"trial\". Chapter 8 "
            "fits models with many columns."
        ),
        built=True),
    Chapter(8, "ch08_regression", "Multiple regression, ANOVA tables and multiple imputation", (
        "table.explain", "table.add_predicted_column", "table.find_model_averages_of",
        "draw_interaction_lines"),
        opening=(
            "Chapter 7 fitted a line from one column. Real questions often have several columns at once. Do "
            "marks go with study time, once breakfast and class are held fixed? This chapter is about such "
            "models, all made with one word, table.explain. The first entries fit and read a model with several "
            "columns. Then come interactions, where one effect depends on another. ANOVA tables follow, with one "
            "test for each column, also on trimmed averages, and an ANCOVA without straight lines. Model averages compare groups with other columns held fixed, and predictions "
            "say what the model expects. The middle entries handle rows that are not all alike: weights, uneven "
            "spread, groups and neighbours in time. Then come lines that far-out rows cannot drag, lines for the "
            "top of the values, and curves. The last entries model several outcomes at once, split a gap between two "
            "groups, and fill empty cells many times over. Most examples use the practice table \"school\". Its "
            "pupils come from 12 schools, and pupils of one school are alike. To keep them simple, most examples "
            "leave the schools out; with real data like these, use grouped_by= (chapter 12). Chapter 9 checks, "
            "compares and chooses models."),
        built=True),
    Chapter(9, "ch09_checking_models", "Checking, comparing and choosing models", (
        "table.check_model_of", "table.show_rows_that_pull_model", "table.compare_models",
        "table.find_columns_that_predict"),
        opening=(
            "Chapter 8 fitted models with several columns. This chapter asks when to trust a model, and which "
            "model to choose. A model makes promises: the right form, the same spread everywhere, bell-shaped "
            "residuals and independent rows. The first entries check these promises, with pictures and with tests. "
            "Then come the rows that pull a model most. The middle entries compare models: a smaller one against a "
            "bigger one, two models with different columns, and a whole list of models. Fit measures, such as R "
            "squared and AIC, say how well a model fits. The last entries ask how well a model predicts new rows. "
            "They also show how to let the data choose columns without fooling yourself. Most examples use the "
            "practice table \"school\". Its pupils come from 12 schools, and pupils of one school are alike. To "
            "keep them simple, the examples mostly leave the schools out; with real data like these, use grouped_by= "
            "(chapter 12). Chapter 10 turns to outcomes that are not plain numbers."),
        built=True),
    Chapter(10, "ch10_other_outcomes", "Other outcomes: yes or no, counts, shares and ordered groups", (),
            opening=(
                "Chapter 8 explained numbers, such as marks, from several columns. Many outcomes are not plain "
                "numbers. A patient catches an infection or does not. A net holds 0, 1 or 12 fish. Clover covers a "
                "share of a plot. A student strongly agrees, or only agrees. Each kind needs its own model. All of "
                "them are run by table.explain, with outcome= naming the kind. The first entries are for yes or no: "
                "odds ratios, risk ratios, other curves and matched cases. Then come counts: rates, counts that "
                "vary a lot, and counts with many zeros or none. Then come shares, groups with and without an order, "
                "and positive amounts with long tails. Each model checks some of its own promises and says when "
                "another may fit better. Some examples use pupils from 12 schools or plots from 3 fields. To keep "
                "them simple, they leave the schools and fields out; with real data like these, use grouped_by= "
                "(chapter 12). Chapter 11 turns to times until an event."),
            built=True),
    Chapter(11, "ch11_survival", "Survival", (
        "table.find_survival_over_time", "table.compare_survival", "table.explain_survival",
        "draw_survival_curves", "table.add_time_and_event_columns", "table.find_risk_over_time",
        "draw_risk_curves"),
        opening=(
            "Chapter 10 turned to outcomes that are not plain numbers. This chapter is about time: how long until "
            "something happens. That something is the event. It may be a death, a relapse or a first infection. "
            "Survival data have one twist. Some people are still free of the event when the study ends. You only "
            "know that their time is longer than the time you saw. Such times are censored. The methods of this "
            "chapter use them without treating them as events. The first entry makes time and event columns from "
            "dates. Then come survival curves, survival at chosen times, and tests that compare curves. The Cox "
            "model explains the risk with several columns at once. Later entries handle strata, adjusted curves, "
            "the average time without the event, and late entry. The last entries handle events that compete, "
            "such as going home before a hospital infection. The examples use the practice tables \"trial\" and "
            "\"admissions\". Chapter 12 turns to repeated measures."),
        built=True),
    Chapter(12, "ch12_repeated_measures", "Repeated measures and mixed models", (
        "table.find_group_levels_of", "table.compare_matched_columns"),
        opening=(
            "Chapter 11 was about the time until an event. This chapter is about rows that come in groups. A "
            "patient scored at three visits gives three linked rows. So do pupils of one school, or samples from "
            "one rat. Most tests assume that each row brings new information. Linked rows break that promise, and "
            "the p-values come out too small. The first entry shows how much rows of a group are alike. Then come "
            "tests of the same people at several times: by averages, by trimmed averages, by ranks, and for yes "
            "or no answers. Error bars to match follow. Mixed models follow. They give each group its own level, "
            "and each group its own slope if needed. One entry splits a column into its parts within and "
            "between groups. Later "
            "entries handle groups inside groups, safer tests with few groups, and yes or no or count outcomes. "
            "GEE gives effects for the whole population instead of for a typical group. Rows in time order "
            "can be more alike when they are neighbours, in GEE and in mixed models. The last entries cover "
            "crossover trials and samples taken from the same unit. Most examples use the practice tables "
            "\"school\", \"clinic\" and \"marks\". Chapter 13 turns to agreement and diagnosis."),
        built=True),
    Chapter(13, "ch13_agreement_and_diagnosis", "Agreement, reliability and diagnostic accuracy", (
        "table.compare_to_truth", "table.compare_accuracy", "sdata.compare_to_truth", "draw_trade_off_curve",
        "table.find_agreement_between", "table.find_limits_of_agreement", "table.find_reliability_of",
        "draw_difference_dots"),
        opening=(
            "Chapter 12 measured the same people more than once. This chapter asks whether two ways of measuring give "
            "the same answer, and whether a test finds what is really there. Chapter 7 measured how closely two "
            "columns go up and down together. Agreement is stricter. Two devices can rise and fall together and "
            "still differ by a lot for every patient. The first entries are about agreement. Two raters sort the "
            "same patients into groups, or two devices measure the same patients. Kappa and the intraclass "
            "correlation say how far they agree beyond chance. Limits of agreement say how far apart two devices "
            "can be for one patient. Then comes reliability: do the questions of a questionnaire hang together? "
            "The last entries are about tests. They compare a test with the truth, known from a better test. They "
            "give the share of sick people the test finds, and the share of well people it clears. A test that "
            "gives a number gets a curve that tries every cut-off. Most examples use the practice table \"clinic\", "
            "with 200 made-up patients. The others use tables from R or counts typed in the code. Chapter 14 turns "
            "to resampling and many tests at once."),
        built=True),
    Chapter(14, "ch14_resampling_and_many_tests", "Resampling, many tests at once, and equivalence", (
        "table.add_adjusted_p_value_column",),
        opening=(
            "This chapter gathers three groups of methods. Each answers a question that a single usual test "
            "answers badly. The first group is about running many tests at once. Each test is one more chance of a "
            "false alarm, so the p-values need adjusting. Combining several p-values into one answer belongs here "
            "too. The second group finds p-values and intervals by computing, instead of leaning on a formula. The "
            "bootstrap and shuffling tests reuse your own rows many times. Monte Carlo tests make up new data in "
            "which the starting claim is true. The third group asks the opposite question to a usual test. Are two "
            "things the same, within a margin you set beforehand? A large p-value can never show that. The examples "
            "use the practice tables \"many_tests\", \"job_training\", \"marks\", \"clinic\", \"meadow\", "
            "\"course_feedback\", \"trial\" and \"drug_levels\", and one small table made in the code. "
            "Chapter 15 turns to planning studies."),
        built=True),
    Chapter(15, "ch15_planning_and_surveys", "Power, sample size, study designs and surveys", (
        "sdata.find_how_many_needed", "sdata.find_chance_of_finding", "sdata.make_design_table",
        "sdata.make_random_assignments", "table.use_survey_design"),
        opening=(
            "Chapters 3 to 14 analysed data that were already collected. This chapter is about the time before "
            "that. How many people does a study need? In what order should the tanks get their treatments? Who "
            "gets which treatment? The first entries plan the size of a study. A study that is too small will "
            "likely miss a real difference. A study that is too large wastes time and money, and may put people at "
            "risk for nothing. You choose the smallest difference that matters, and simplydata finds the number "
            "needed. There are plans for averages, percents, intervals, ranks, sameness, models, rates, survival, "
            "clusters and simulation. Then come designs: random samples, randomisation lists, and layouts for field, "
            "lab and computer experiments. The last entries analyse surveys. A survey that drew its rows by a plan, "
            "with weights and strata, needs answers that follow the plan. Most examples plan made-up studies. The "
            "others use the practice tables \"marks\", \"clinic\" and \"sampled_schools\". Chapter 16 turns to combining studies."),
        built=True),
    Chapter(16, "ch16_combining_studies", "Combining studies", (
        "table.combine_studies", "draw_forest_plot", "draw_funnel_plot"),
        opening=(
            "Earlier chapters looked at one study at a time. This chapter puts several finished studies together. This is a "
            "meta-analysis. One study rarely settles a question. Ten studies of the same question will each give "
            "a somewhat different answer. Part of that is chance, and part is real. The first entry combines the "
            "studies with random effects. It gives the average effect, how much the studies differ, and the range "
            "for a new study. A forest plot shows it all in one picture. Then come the ways in: counts, or "
            "estimates with their intervals. Later entries cover one common effect, other ways to find the spread, "
            "and the choice of interval. Mantel-Haenszel and Peto combine counts of rare events. Subgroups and "
            "meta-regression ask why studies differ. The funnel plot asks whether small studies are missing. "
            "Chapter 14 combined bare p-values; this chapter combines effects. The examples use the practice "
            "tables \"bcg\" and \"passive_smoking\". Both are made up, in the shape of real, published sets of "
            "studies. Chapter 17 turns to patterns across many columns."),
        built=True),
    Chapter(17, "ch17_many_columns", "Patterns across many columns", (
        "table.add_principal_components", "table.find_principal_components_of", "table.add_clusters",
        "table.find_distances_between_rows", "table.find_distances_to_rows_of", "table.add_nmds",
        "table.compare_profiles_of", "table.add_diversity_columns", "table.add_log_ratio_columns",
        "table.add_principal_coordinates", "table.explain_profiles_of",
        "table.find_correlation_between_profiles", "table.add_axes_that_separate_groups",
        "table.add_correspondence_axes", "table.find_hidden_factors_behind", "table.check_hidden_factors",
        "draw_cluster_tree", "draw_richness_curves"),
        opening=(
            "Earlier chapters looked at one column, or two, at a time. This chapter looks at many columns about "
            "the same rows at once. Ten plant counts in each plot are one example. The reads of 14 genes in each "
            "water sample are another. The entries answer seven questions. Can a few new columns sum up many? Do "
            "a few hidden factors lie behind them? Do the rows fall into groups? How far apart are two rows? Can the rows be drawn on a map? Do known "
            "groups differ across all the columns? How diverse is each row, and how do you handle parts of a "
            "whole? Many of these methods start from a distance between rows. Choosing it means choosing what "
            "alike means. Several methods use random starts or shuffles. Their code gives the seed, so the "
            "numbers come out the same each time. Two words need care. A cluster here is a group of similar rows "
            "that the computer finds. A hidden factor is an ability or cause that nobody measured directly. "
            "Neither is the grouping column or the cluster of a design from earlier chapters. The examples use "
            "the practice tables \"meadow\", \"resistome\", \"ability_tests\" and \"stations\". Chapter 18 turns to time series."),
        built=True),
    Chapter(18, "ch18_time_series", "Time series and forecasts", (
        "table.add_smoothed_column", "nums.smooth", "table.find_trend_of", "nums.remove_trend",
        "table.add_trend_and_season", "table.find_autocorrelation_of", "nums.find_autocorrelation",
        "table.check_steady_over_time", "table.find_change_points_in", "draw_trend_and_season",
        "draw_autocorrelation_bars", "draw_cross_correlation_bars", "draw_lag_dots", "table.forecast",
        "nums.forecast", "draw_forecast", "table.compare_forecasts_for"),
        opening=(
            "A time series is a run of readings taken one after another, such as visitors each month. Earlier "
            "chapters treated each row as new information. In a time series, each reading is often like the one "
            "before. So ordinary tests feel surer than they should. This chapter starts with simple steps: sums of "
            "the last few rows, earlier values and changes, and smooth lines. Then it asks whether a series rises "
            "or falls, and splits off a season that repeats. Next it asks how far back a series remembers its "
            "past. Then it asks whether a series stays steady, or jumped at some point. After that come "
            "forecasts, with intervals, and fair checks of them on held-back readings. The last entries take two "
            "series together. The examples use the practice tables \"weather\", \"visitors\", \"sensor\", "
            "\"river\" and \"fjord_logger\", and a few more. Chapter 19 turns to directions, places and "
            "extremes."),
        built=True),
    Chapter(19, "ch19_directions_places_extremes", "Directions, places and extremes", (
        "table.find_average_direction_of", "table.find_return_levels_of", "table.find_variogram_of",
        "table.find_nearest_rows_to", "table.find_fence_around", "table.find_triangles_between_points",
        "table.find_regions_around_points", "draw_variogram", "draw_threshold_check"),
        opening=(
            "Chapter 18 was about readings in time. This chapter takes three kinds of data that ordinary methods "
            "handle badly. The first is directions: compass bearings, times of day and months. They go round in a "
            "circle, so 359° lies next to 1°. Their average and spread need their own methods. The second is "
            "places on a map. Near places tend to be alike, so their rows are not independent. The entries ask "
            "whether nearby places are alike, and how fast that fades with distance. Then come tools for filling "
            "in between points, and for the geometry of points: nearest places, fences, triangles and regions. "
            "The third is extremes: the rare, very high values, such as floods and storms. They follow their own "
            "curves, and the entries give the level reached once in 100 years, on average. The examples use the practice "
            "tables \"stations\", \"sea_levels\", \"rain\" and \"island\", and two small tables made in the code. "
            "Chapter 20 turns to cause and effect."),
        built=True),
    Chapter(20, "ch20_cause_and_effect", "Cause and effect from observational data", (
        "table.compare_balanced_groups_of",),
        opening=(
            "Earlier chapters asked whether two things go together. This chapter asks whether one causes the "
            "other. That is much harder. People who choose a treatment often differ from those who do not. A "
            "randomised trial solves this, as chance decides who gets what. Then the groups are alike on average, "
            "even in things no one measured. Often a trial is not possible. You then have an observational study: "
            "it records who had a treatment, without choosing who gets it. You must make the groups alike "
            "yourself. The first entry does this by weighting, the second by matching on a score, the third by "
            "matching on the same values. All three use only the columns "
            "you measured. Weighting and matching cannot balance a column that was not measured. The fourth entry "
            "asks how a cause works: how much of an effect goes through a third column. Some methods are not in "
            "simplydata yet. Difference-in-differences compares the change over time in a treated group with the "
            "change in an untreated one. It assumes that both groups would have changed alike without the "
            "treatment. This is called parallel trends. Seven more methods of this field are missing too. "
            "Difference-in-differences and one of them, instrumental variables, can deal with some columns that "
            "were not measured, under assumptions of their own. The appendix names them all, with packages that do "
            "them. The examples use the made-up tables \"job_training\" and \"job_search\". Chapter 21 turns to "
            "Bayesian answers."),
        built=True),
    Chapter(21, "ch21_bayesian", "Bayesian answers", (),
            opening=(
                "Earlier chapters gave p-values and confidence intervals. This chapter gives Bayesian answers to "
                "the same questions. A Bayesian answer starts from a prior: what you believed before the data. The "
                "data then update it into a posterior. From the posterior come credible intervals, which say where "
                "a value lies with a 95 % chance, given the data, the model and the prior. Here a chance is how "
                "sure you may be, not how often something happens in the long run, as in chapter 2. The first "
                "entry shows this for "
                "one average. Then come Bayes factors. A Bayes factor weighs two claims, such as a difference and "
                "none, and can speak for either. The entries take two averages, before and after, one average, "
                "counts and a correlation. Then come Bayesian models, fitted with random draws, and the checks they "
                "need. Every Bayesian answer depends on its prior, so each entry names the prior it uses. The "
                "examples use the practice tables \"marks\", \"clinic\" and \"school\", all made up. This is the "
                "last chapter of the book."),
            built=True),
]

# Option entries taught in another chapter than their word's home: key -> chapter. Every other option entry of a
# statistics word is taught in its word's home chapter.
OPTION_CHAPTERS = {
    # chapter 3: the wobble of an average (find_summary_of is taught in chapter 1)
    'table.find_summary_of show="standard error"': 3,
    # chapter 5: several groups (compare_averages_of with three groups or more; MANOVA compares several columns at
    # once)
    'table.compare_averages_of for_each_group_in= with a list of columns': 5,
    'table.compare_averages_of based_on= (3 groups)': 5,
    'table.compare_averages_of test_method="alexander-govern"': 5,
    'table.compare_averages_of test_method="anova"': 5,
    'table.compare_averages_of test_method="jonckheere"': 5,
    'table.compare_averages_of test_method="median"': 5,
    # book gaps, batch A: trimmed averages of 3 or more groups (Wilcox's ANOVA), beside the other tests of several
    # groups; with 2 groups it is Yuen's test of chapter 4
    'table.compare_averages_of based_on="trimmed averages"': 5,
    # book gaps, batch C: the factorial and ANCOVA forms on trimmed averages beside the ANOVA tables and ANCOVA of
    # chapter 8, the matched and mixed forms beside the repeated-measures ANOVA of chapter 12, the bootstrap test
    # beside the other resampling tests of chapter 14 (Hartley's Fmax and the hidden bell curves stay in their
    # words' own chapters, 5 and 7)
    'table.compare_averages_of based_on="trimmed averages", for_each_group_in= a list': 8,
    "table.compare_averages_of allowing_for=": 8,
    'table.compare_averages_of based_on="trimmed averages", matched_by=': 12,
    'table.compare_each_pair_of based_on="trimmed averages", matched_by=': 12,
    'table.compare_averages_of based_on="trimmed averages", matched_by=, for_each_group_in= a list': 12,
    'table.compare_averages_of p_value_by="bootstrap"': 14,
    # chapter 6: counts (the share of each value with intervals that hold for all of them at once)
    "table.count_each interval=": 6,
    # chapter 6: counts (each pair of percents, beside the other tests of percents)
    'table.compare_each_pair_of based_on="percents"': 6,
    'table.compare_each_pair_of based_on="percents" against=': 6,
    # chapter 8: multiple imputation (a correlation from filled-in tables, beside the other uses of it)
    'table.find_correlation_between empty_cells="multiple imputation"': 8,
    # chapter 9: checking and comparing models
    'table.explain interval_by="profile"': 9,
    'table.explain p_value_by="likelihood ratio"': 9,
    'table.explain show="how well it fits"': 9,
    # book gaps, batch E2: tests of linear hypotheses, beside the comparison of nested models (the two show= values of
    # check_model_of are in chapter 9 already, their word's home)
    'table.explain test_whether=': 9,
    # chapter 10: other outcomes (generalised linear models)
    'table.explain link="cauchit"': 10,
    'table.explain robust_errors= with link="cauchit"': 10,
    'table.explain spread_power=': 10,
    'table.explain link="log-log"': 10,
    'table.explain matched_by=': 10,
    'table.explain matched_by= with outcome="counts"': 10,
    'table.explain outcome="counts (overdispersed)"': 10,
    'table.explain outcome="counts above zero that vary a lot"': 10,
    'table.explain outcome="counts above zero"': 10,
    'table.explain outcome="counts in two steps"': 10,
    'table.explain outcome="counts that vary a lot"': 10,
    'table.explain outcome="counts with any spread"': 10,
    'table.explain outcome="counts with many zeros and any spread"': 10,
    'table.explain outcome="counts with many zeros that vary a lot"': 10,
    'table.explain outcome="counts"': 10,
    'table.explain outcome="groups"': 10,
    'table.explain outcome="ordered groups"': 10,
    'table.explain outcome="positive numbers or zero"': 10,
    'table.explain outcome="positive numbers with a long tail"': 10,
    'table.explain outcome="positive numbers"': 10,
    'table.explain outcome="shares"': 10,
    'table.explain outcome="yes or no (overdispersed)"': 10,
    'table.explain outcome="yes or no"': 10,
    'table.explain show="risk ratios"': 10,
    'table.explain test_method="log-binomial"': 10,
    'table.explain zero_part_using=': 10,
    # chapter 12: repeated measures and mixed models (effects="for the whole population" is GEE, beside the mixed
    # models of grouped_by=)
    'table.add_predicted_column effects=': 12,
    'table.explain effects=': 12,
    'table.compare_averages_of grouped_by=': 12,
    'table.compare_averages_of matched_by=': 12,
    # book gaps, batch B: within-subject error bars (repeated measures) and AR(1) inside a mixed model
    'draw_error_bars matched_by=': 12,
    'table.explain neighbours_alike_in_order_of= with grouped_by=': 12,
    'table.compare_models grouped_by=': 12,
    'table.explain crossed_with=': 12,
    'table.explain grouped_by=': 12,
    'table.explain grouped_by= a list': 12,
    'table.explain grouped_by= with outcome="counts"': 12,
    'table.explain grouped_by= with outcome="yes or no"': 12,
    'table.explain own_slope_for=': 12,
    'table.explain p_value_by="satterthwaite"': 12,
    # book gaps, batch E1: the Huynh-Feldt correction and Kenward-Roger degrees of freedom, beside their siblings
    'table.compare_averages_of test_method="huynh-feldt"': 12,
    'table.explain p_value_by="kenward-roger"': 12,
    'table.explain grouped_by= a list with effects="for the whole population"': 12,
    'table.explain outcome="ordered groups" with grouped_by=': 12,
    'table.explain outcome="ordered groups" with within_groups="independent"': 12,
    'table.explain within_groups="by gap in time"': 12,
    'table.explain within_groups="each pair its own"': 12,
    'table.explain within_groups="in time order"': 12,
    # chapter 14: resampling, many tests at once, and equivalence (combining p-values is a way of handling many
    # tests, so it is taught here and not with combine_studies in chapter 16)
    'table.combine_studies p_values=': 14,
    'table.compare_counts_of p_value_by="shuffling" (small counts)': 14,
    'table.compare_shape_to shape="lognormal" (a blood test)': 14,
    'table.combine_studies p_values= with test_method="stouffer"': 14,
    'table.compare_before_and_after p_value_by="shuffling"': 14,
    'table.compare_before_and_after same_within=': 14,
    'table.compare_risks same_within=, not_higher=': 14,
    'table.find_correlation_between p_value_by="shuffling"': 14,
    'table.find_interval_of test_method="percentile bootstrap"': 14,
    'table.compare_averages_of period=': 14,
    'table.compare_averages_of same_within=': 14,
    'table.compare_averages_of same_within= (3 groups)': 14,
    'table.compare_percent_to same_within=': 14,
    'table.compare_percent_to same_within= with p_value_by="formula"': 14,
    'table.compare_risks same_within=': 14,
    'table.compare_spreads_of same_within=': 14,
    'table.explain interval_by="bootstrap"': 14,
    # chapter 15: surveys
    'table.compare_averages_of after use_survey_design()': 15,
    'table.compare_counts_of after use_survey_design()': 15,
    'table.count_rows after use_survey_design()': 15,
    'table.explain after use_survey_design()': 15,
    'table.find_average_of after use_survey_design()': 15,
    'table.find_median_of after use_survey_design()': 15,
    'table.find_percent_of_rows_where after use_survey_design()': 15,
    'table.find_percentile_of after use_survey_design()': 15,
    'table.find_total_of after use_survey_design()': 15,
    # chapter 17: many columns (tests of a whole covariance matrix, with no groups)
    'table.compare_spreads_of against= a list of lists': 17,
    'table.compare_spreads_of against="no links"': 17,
    'table.compare_spreads_of against="same spread and no links"': 17,
    # chapter 17: many columns (the canonical correlation of two sets of columns)
    "table.find_correlation_between two lists": 17,
    # chapter 18: time series (changes_at= is an interrupted time series)
    'table.explain changes_at=': 18,
    "table.fit_line changes_at=": 18,
    'table.explain show="long run"': 18,
    'table.explain sorted_by=, rows_back=': 18,
    # chapter 19: directions, places and extremes
    'table.compare_shape_to shape="even around the circle"': 19,
    # book gaps, batch D: several columns bell-shaped together (multivariate normality), beside MANOVA and the other
    # tests of several columns at once
    'table.compare_shape_to a list of columns': 17,
    'table.find_autocorrelation_of nearest=': 19,
    'table.find_autocorrelation_of on_globe=': 19,
    'table.find_autocorrelation_of x=': 19,
    'table.find_summary_of show="circular average"': 19,
    'table.fit_distribution_to distribution="generalised pareto"': 19,
    'table.fit_distribution_to distribution="gev"': 19,
    # chapter 20: cause and effect
    'table.explain through=': 20,
    # chapter 21: Bayesian answers
    'table.check_model_of test_method="bayesian"': 21,
    'table.compare_average_to test_method="bayesian"': 21,
    'table.compare_averages_of test_method="bayesian"': 21,
    'table.compare_before_and_after test_method="bayesian"': 21,
    'table.compare_counts_of test_method="bayesian"': 21,
    'table.explain test_method="bayesian"': 21,
    'table.explain test_method="bayesian", grouped_by=': 21,
    'table.find_correlation_between test_method="bayesian"': 21,
    'table.find_interval_of test_method="bayesian"': 21,
}


# ---------------------------------------------------------------- reading the plan
def chapter(number: int) -> Chapter:
    return CHAPTERS[number - 1]


def stats_words() -> list[str]:
    """The words of STATS_GROUPS that the book explains, in the order of simplydata.learn.GROUPS."""
    from simplydata import learn

    return [k for group, keys in learn.GROUPS if group in STATS_GROUPS for k in keys if k not in LEFT_OUT]


def option_keys() -> list[str]:
    """The option entries of the statistics words in BASIS and UNDERNEATH ("table.explain weights=")."""
    from simplydata._method_basis import BASIS
    from simplydata._underneath import UNDERNEATH

    words = set(stats_words())
    return sorted(k for k in set(BASIS) | set(UNDERNEATH) if k not in words and k.split(" ")[0] in words)


def home_of(word: str) -> int | None:
    """The chapter where a word is first taught."""
    found = [c.number for c in CHAPTERS if word in c.words]
    return found[0] if found else None


def chapter_of(key: str) -> int | None:
    """The chapter that explains a word or an option entry."""
    return OPTION_CHAPTERS.get(key) or home_of(key.split(" ")[0])


def keys_of(number: int) -> list[str]:
    """Every word and option entry chapter `number` explains."""
    words = [w for w in stats_words() if home_of(w) == number]
    return words + [k for k in option_keys() if chapter_of(k) == number]


def checklist() -> list[dict]:
    """The rows of checklist.csv, with the chapter and the importance as numbers."""
    with CHECKLIST.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        row["chapter"], row["importance"] = int(row["chapter"]), int(row["importance"])
    return rows


def methods_of(number: int) -> list[dict]:
    """The checklist topics simplydata does (covered or partly) that chapter `number` explains."""
    return [r for r in checklist() if r["chapter"] == number and r["status"] != "gap"]


def appendix() -> list[dict]:
    """The topics of "Not in simplydata yet": every gap, and the missing part of each partly covered topic."""
    return [r for r in checklist() if r["status"] != "covered"]


def entries(chapter: Chapter) -> list[Entry]:
    """The entries of a written chapter (none for a chapter not written yet)."""
    if not chapter.built:
        return []
    return list(importlib.import_module(f"stats_book.{chapter.folder}").ENTRIES)
