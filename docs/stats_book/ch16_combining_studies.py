"""Chapter 16 of "Statistics with simplydata": combining studies (meta-analysis).

One Entry per method (docs/stats_book/plan.py says what an entry holds). The code of each entry is taken by key from
an example that a test already runs; the text is written for this book (CC BY 4.0, docs/stats_book/LICENSE).
"""

from __future__ import annotations

from stats_book.plan import Entry

ENTRIES = [
    # ---------------------------------------------------------------- the combined effect
    Entry(
        keys=("table.combine_studies",),
        checklist=("T03", "T04"),
        title="One answer from several studies: random-effects meta-analysis with REML",
        question="Thirteen trials tested the same vaccine. What do they say together, and how much do they differ?",
        idea=(
            "Say 13 trials each give a risk ratio for a vaccine. A "
            "meta-analysis combines them into one answer. A "
            "random-effects model says that each trial has its own true effect. Places, people and doses differ, "
            "so the true effects differ too. The model estimates the average of the true effects. It also "
            "estimates their between-study spread, called tau. simplydata finds tau with REML, which chapter 12 "
            "met for mixed models. Each study's weight is one over the sum of two parts: the square of its "
            "wobble, and tau-squared. This is the precision weight of chapter 8 with the spread added. So a big "
            "trial counts more than a small one, but less so when the studies differ a lot. Two numbers say how "
            "much the studies differ. The Q test asks whether they "
            "differ by more than chance. I-squared is the share of the spread in the results that is beyond "
            "chance. It is a share, not an amount. It grows as the studies grow, even when tau stays the same. The "
            "prediction interval of chapter 8 comes back here. It says where the true effect of a new study like "
            "these may lie. It is usually much wider than the confidence interval, so always show it. The interval "
            "of the average is a Hartung-Knapp interval. It allows for the spread being estimated. simplydata also "
            "never lets it be narrower than the older normal interval."
        ),
        use_when=(
            "You have several studies of the same question, each with its own result.",
            "The studies measured the same thing on the same scale, such as the risk of tuberculosis.",
            "You expect the true effects to differ from study to study, as they nearly always do.",
            "You want the average effect, how much the studies differ, and the range for a new study.",
        ),
        not_when=(
            "The rows are people, not studies. Compare the groups with table.compare_risks (chapter 6) or a model "
            "with table.explain (chapter 10).",
            "You are sure every study measured one and the same effect, and you decided so beforehand. Use "
            "test_method=\"common effect\" (this chapter).",
            "The studies are small, their events very rare, and you expect beforehand that they share one effect. "
            "Use test_method=\"mantel-haenszel\" or test_method=\"peto\" (this chapter).",
            "You have only p-values. Use p_values= in table.combine_studies (chapter 14).",
            "Several results come from the same study, or you compare many treatments at once. These need a "
            "multilevel or network meta-analysis, which simplydata does not do yet (R metafor's rma.mv(), or "
            "netmeta). Until then, give table.combine_studies one result per study (this chapter).",
            "You want to see how much one study moves the answer. simplydata has no leave-one-out yet; take the "
            "study out with table.remove_rows_where and run table.combine_studies again (this chapter).",
        ),
        code=("help:table.combine_studies",),
        reading=(
            "The table is made up, in the shape of the famous trials of the BCG vaccine against tuberculosis. All 13 trials are combined. The combined "
            "risk ratio is 0.472, with a 95 % interval from 0.358 to 0.623. On average, the vaccine about halves "
            "the risk. Say the vaccine truly did nothing on average. Then a combined effect this far from 1 would "
            "turn up in fewer than 1 in 10,000 sets of studies like these. The prediction interval runs from 0.188 "
            "to 1.19. In a new place, the vaccine might cut the risk by four fifths, or even raise it a little. Tau is 0.403 "
            "on the log scale. So the true risk ratios typically differ from the average by a factor of about "
            "1.50. I-squared is 89 %, with an interval from 76 to 96 %. Most of the spread is real, not chance. "
            "The Q test agrees: Q = 94.0 with 12 degrees of freedom. If every trial measured the same effect, "
            "differences this big or bigger would turn up in fewer than 1 in 10,000 sets of trials like these. The lines on small-study effects are for the "
            "funnel plot entry. In a report, write it like this. \"Across 13 trials the combined risk ratio was "
            "0.47 (95 % CI 0.36 to 0.62). The 95 % prediction interval was 0.19 to 1.19, and I-squared was 89 %.\""
        ),
        references=("borenstein2010", "riley2011", "rucker2008", "langan2019"),
        terms=("meta-analysis", "random-effects model", "between-study spread", "Q test", "I-squared",
               "Hartung-Knapp interval"),
        further=(
            "Ten bakers bake cakes from the same recipe. Each one measures how high their cake rises. The rises "
            "are not all the same.",
            "Part of that is luck. Two cakes from one oven still differ a little. But part is real. Ovens differ, "
            "and so does flour.",
            "If you want to know what the recipe does, you put the ten results together. A baker who made many "
            "cakes tells you more than one who made a single cake. So that baker counts more.",
            "You also want to know how much the kitchens truly differ. That is the spread between kitchens. If it "
            "is large, the average says little about your own kitchen.",
            "So a good answer has two parts. One part is the typical result. The other part is the range a new "
            "kitchen could get. The second part is often the more useful one.",
        ),
    ),
    Entry(
        keys=("draw_forest_plot",),
        checklist=("T05",),
        title="Each study and the combined effect in one picture: the forest plot",
        question="How can I show every study, its interval and the combined effect in one picture?",
        idea=(
            "A table of 13 risk ratios is hard to read. A forest plot draws them. Each study gets one row. Its "
            "result is a square, and its 95 % interval a line. The size of the square shows the study's weight. "
            "Big squares are the studies that count most. The combined effect is a diamond at the bottom. Its "
            "width is its confidence interval. Below it, a thin line shows the prediction interval. A dashed "
            "line marks no effect. For ratios that is 1, and the axis is a log scale. On a log scale, a ratio of "
            "2 and a ratio of 0.5 lie the same distance from 1. So halving and doubling look alike. Look at three "
            "things. Do most squares sit on one side of the line? Do the intervals overlap, or do some studies "
            "disagree? And how wide is the prediction line next to the diamond? A forest plot also works on other "
            "result tables with intervals. One is the pairs of groups that compare_each_pair_of gives in chapter 5."
        ),
        use_when=(
            "You have combined studies with table.combine_studies and want to show the result.",
            "You want readers to see each study, not only the combined number.",
            "You have any result table with an estimate and its interval in each row.",
        ),
        not_when=(
            "You want to judge whether small studies differ from large ones. Use chart.draw_funnel_plot (this chapter).",
            "Your rows are people, not results with intervals. Use chart.draw_all_dots (chapter 1).",
            "You want to show a trend across a number column, such as latitude. Use using= in "
            "table.combine_studies (this chapter), then chart.draw_dots (chapter 7).",
        ),
        code=("help:draw_forest_plot",),
        reading=(
            "The code combines the 13 trials, then draws the result. The printout is the one of the first entry. "
            "In the picture, every square lies to the left of 1, on the side of benefit. Ten intervals stay clear "
            "of 1. Three cross it: the trials E, I and J. Trial I has a big square and a short line. It is large "
            "and precise, and it found little benefit. Trial G found the biggest benefit, yet its square is only a little smaller than I's. With this "
            "much spread, random effects give big and small trials fairly similar weights. The "
            "diamond sits at 0.472, from 0.358 to 0.623. The prediction line below it is much longer. It runs from "
            "0.188 to past 1. The squares are scattered more widely than their lines would suggest. That is the "
            "between-study spread, which tau measures. I-squared says that most of this scatter is real. A reader "
            "sees at once that this made-up vaccine helps on average, but by very different amounts. In a report, "
            "put the forest plot next to the numbers. Say in "
            "its caption what the squares, the diamond and the thin line show. Say too that the axis is a log "
            "scale."
        ),
        references=("lewis2001", "cochrane10"),
        terms=("forest plot",),
        further=(
            "Think of a row of thermometers. Each one hangs in a different room of a house. Each shows a reading "
            "and a small band of doubt.",
            "If you list the numbers, the eye gets lost. If you draw them one under the other, you see at once "
            "which rooms are warm. You also see which ones agree.",
            "A forest plot does this for studies. Each study is one thermometer. A trusted study gets a bigger mark, "
            "so the eye goes to it first.",
            "At the bottom sits the summary of the whole house. Below it is the range you might find in a room "
            "you have not yet checked.",
        ),
    ),
    # ---------------------------------------------------------------- what goes in
    Entry(
        keys=("table.combine_studies estimates=",),
        checklist=("T01",),
        title="Studies that report only an estimate and its interval: effect sizes from study summaries",
        question="Each paper gives only an odds ratio with its 95 % interval. Can I still combine them?",
        idea=(
            "Most papers do not give their raw data. They give a summary, such as an odds ratio and its 95 % "
            "interval. estimates= takes that column, and finds the interval columns beside it. From the interval "
            "it works out each study's wobble. Ratios are first turned into log ratios, as on the log scale of a "
            "forest plot. There they are close to the bell shape. The answer is turned back into a ratio at the "
            "end. A column whose name holds the word \"ratio\", or OR, RR or HR, counts as a ratio; "
            "estimates_are_ratios= overrides it. Other ways in work out the effect "
            "for you. With events= and out_of=, show= gives risk ratios (the default), odds ratios or risk "
            "differences. With averages=, standard_deviations= and counts=, show= gives Hedges' g (the default) "
            "or differences in averages. Hedges' g, from chapter 4, puts studies with different units on one "
            "scale. A difference in averages keeps the units, so every study must use the same units. Whatever "
            "the way in, the studies must measure the same thing. Lung cancer in one paper and all cancers in "
            "another do not combine."
        ),
        use_when=(
            "Each study reports an estimate with its 95 % interval, or with its wobble (standard_errors=).",
            "The estimates are of the same kind, such as all odds ratios for the same outcome.",
            "You have only published summaries, not the rows of each study.",
        ),
        not_when=(
            "You have the counts of events in each group. Give events= and out_of= in table.combine_studies "
            "(this chapter), so the effect is worked out the same way in every study.",
            "Some studies give odds ratios and others risk ratios, and events are common, so the two differ. If "
            "you have the counts, give events= and out_of= in table.combine_studies instead (this chapter). If "
            "not, combine each kind on its own and report both.",
            "The studies measured different outcomes, or the same outcome in units that cannot be converted. "
            "Report them one by one with chart.draw_forest_plot (this chapter) instead of combining them.",
        ),
        code=("underneath:table.combine_studies estimates=",),
        reading=(
            "The table is made up, in the shape of 37 real studies of lung cancer in non-smoking wives of smokers. "
            "Each gives an odds ratio with its interval. The combined odds ratio is 1.33, from 1.23 to 1.43. So the "
            "odds of lung cancer were about a third higher. Say there were truly no effect on average. Then a "
            "combined effect this far from 1 would turn up in fewer than 1 in 10,000 sets of studies like these. "
            "The studies hardly differ. Tau is 0.0222 on the log scale, and I-squared is 1 %. The Q test gives "
            "p = 0.220. If every study measured the same effect, differences this big or bigger would turn up in about 22 of "
            "100 sets of studies. So there is no clear sign of a spread, though that is no proof that none exists. "
            "The prediction interval, 1.22 to 1.45, is barely wider than the confidence interval. As with the 13 "
            "trials, the small-study lines appear. The funnel plot entry explains them. In a report, write it like "
            "this. \"The combined odds ratio of 37 studies was 1.33 (95 % CI 1.23 to 1.43; I-squared 1 %).\""
        ),
        references=("cochrane10", "deeks2002", "hedges1981", "viechtbauer2010"),
        terms=(),
        further=(
            "Two shops sell jam at 2 pounds. One doubles its price, to 4. The other halves it, to 1. In money, one "
            "moved 2 and the other 1.",
            "Yet both moved by the same factor: times two, and divided by two. For ratios, the factor is what "
            "counts.",
            "Logs turn each factor into a step. Times two and divided by two become steps of the same size, in "
            "opposite directions. We do the sums there, and turn back to ratios at the end.",
            "One more rule. You can only add up things that are alike. Studies of lung cancer and studies of all "
            "cancers ask two questions, so they give two answers.",
        ),
    ),
    Entry(
        keys=('table.combine_studies test_method="common effect"',),
        checklist=("T02",),
        title="One effect shared by every study: the common-effect (fixed-effect) model",
        question="If all the studies measured one and the same effect, what is it?",
        idea=(
            "The first entry let each study have its own true effect. The common-effect model assumes one true "
            "effect behind every study. Studies differ only by chance. Each study counts by its precision weight, "
            "one over the square of its wobble. The two models answer different questions. The common-effect model "
            "asks: what is the one effect these studies share? The random-effects model asks: what is the average "
            "of effects that differ, and how much do they differ? Choose the model before you see the data, from "
            "what you know of the studies. Do not choose it by the Q test, which has little power with few studies. "
            "When the studies truly differ, a common-effect model gives too narrow an interval. It also gives big "
            "studies too much say. It has no between-study spread and no prediction interval. The Q test and "
            "I-squared are still printed. Q is the same in both models. I-squared is not: the common-effect model "
            "works it out from Q, the random-effects model from tau."
        ),
        use_when=(
            "The studies are alike in people, treatment and outcome, and you expect one true effect.",
            "You decided on this model before you looked at the results.",
            "You want the effect in these studies, not in a wider set of possible studies.",
        ),
        not_when=(
            "The studies differ in place, people or dose, so their true effects likely differ. Leave out "
            "test_method= for random effects (this chapter).",
            "You want the range for a new study. Only random effects give a prediction interval; leave out "
            "test_method= (this chapter).",
            "You have counts with rare events. Use test_method=\"mantel-haenszel\" or test_method=\"peto\", which "
            "are common-effect methods for counts (this chapter).",
        ),
        code=('underneath:table.combine_studies test_method="common effect"',),
        reading=(
            "The 37 made-up studies of passive smoking are combined again, now with one common effect. These studies "
            "come "
            "from several countries and two designs. So by this entry's own advice, random effects stay the main "
            "analysis. The common-effect model is fitted here only to compare. The combined odds ratio is 1.33, "
            "from 1.24 to 1.42. With random effects it was 1.33, from 1.23 to 1.43. The two answers are nearly the "
            "same, because the studies hardly differ. When they do differ, the two answers can be far apart. The "
            "printout says that there is no prediction interval and no between-study spread. Q is 42.2, as in the "
            "previous entry. I-squared is 15 % here, and 1 % in the previous entry. The common-effect model takes "
            "it from Q, the random-effects model from tau. The Q test gives p = 0.220. If every study measured the "
            "same effect, differences this big or bigger would turn up in about 22 of 100 sets of studies. So the data "
            "cannot tell whether the studies differ. In a report, write it like this. \"As a check, a "
            "common-effect model gave an odds ratio of 1.33 (95 % CI 1.24 to 1.42); random effects gave 1.33 "
            "(1.23 to 1.43).\""
        ),
        references=("borenstein2010", "cochrane10"),
        terms=("common-effect model",),
        further=(
            "Think of one coin, tossed by ten people. Each one counts heads in their own tosses. Their shares of "
            "heads differ, but only by luck. There is one true chance of heads behind all of them.",
            "Now think of ten coins, each a little bent in its own way. Each one has its own true chance of heads. "
            "The shares differ by luck and also because the coins differ.",
            "In the first case, you want the one true chance. In the second case, you want the typical chance, "
            "and how much the coins differ.",
            "These are two different questions. Which one you ask depends on what you know about the coins before "
            "you toss them.",
        ),
    ),
    # ---------------------------------------------------------------- how the spread and the interval are found
    Entry(
        keys=("table.combine_studies test_method=",),
        checklist=(),
        title="Other ways to find the spread between studies: DerSimonian-Laird and Paule-Mandel",
        question="An older paper used DerSimonian-Laird. Does the way of finding the spread change my answer?",
        idea=(
            "A random-effects model needs the between-study spread before it can weigh the studies. There are "
            "several ways to find it. The DerSimonian-Laird method is the classic and quickest one. It works the spread "
            "out from the Q test in one step. Many older papers used it. But it tends to give too small a spread, "
            "for example when the studies are small or the events rare. Too small a spread means too narrow an "
            "interval. The Paule-Mandel method finds the spread by trying values until the studies fit. It does "
            "well for many kinds of data, but it can give too large a spread when study sizes differ a lot. Two "
            "reviews cited here recommend REML or Paule-Mandel over DerSimonian-Laird. REML is the default. "
            "test_method=\"dersimonian-laird\" and "
            "test_method=\"paule-mandel\" choose the others. With few studies, every method finds the spread "
            "poorly. When the studies hardly differ, all three find a spread near zero, and the answers agree. They "
            "part most when the studies differ a lot. Read the spread with care, and look at its interval. Use these options to repeat an older "
            "analysis, or to check how much the choice matters."
        ),
        use_when=(
            "You want to repeat a published analysis that used DerSimonian-Laird.",
            "You want to see whether the answer depends on how the spread is found.",
            "REML does not settle on a spread; the error message then suggests these two.",
            "You report a sensitivity check: the main answer with REML, and the others beside it.",
        ),
        not_when=(
            "You want one common effect, with no spread. Use test_method=\"common effect\" (this chapter).",
            "You want to change the interval, not the spread. Use interval_by=\"normal\" (this chapter).",
            "You have counts with rare events. Use test_method=\"mantel-haenszel\" (this chapter).",
        ),
        code=("underneath:table.combine_studies test_method=",),
        reading=(
            "The 13 made-up vaccine trials are combined with DerSimonian-Laird. The combined risk ratio is 0.474, "
            "from "
            "0.360 to 0.625. With REML it was 0.472, from 0.358 to 0.623. The spread is smaller here: "
            "tau-squared is 0.140, against 0.162 with REML. So the prediction interval is a little narrower, from "
            "0.201 to 1.12. I-squared is 87 %, against 89 % with REML. The interval of tau-squared, 0.0644 to "
            "0.540, is the same for both methods. It is found from a version of Q that does not "
            "depend on the method. These "
            "differences are small, because 13 trials give a fair amount of information. With few trials they "
            "can be larger. The last line is the combined row of the result table. In a report, name the "
            "method. \"Random effects (DerSimonian-Laird) gave a risk ratio of 0.47 (95 % CI 0.36 to 0.63); REML "
            "gave 0.47 (0.36 to 0.62).\""
        ),
        references=("dersimonian1986", "paule1982", "veroniki2016", "langan2019"),
        terms=("DerSimonian-Laird method", "Paule-Mandel method"),
        further=(
            "Picture a teacher who wants to know how much classes truly differ in a test. Pupils within a class "
            "already differ by luck.",
            "One quick way is to look once at how far the class marks lie apart, and take off what luck would "
            "give. That is fast, but it often guesses too little.",
            "A slower way tries one answer, checks how well it fits all the classes, and tries again. It stops "
            "when the fit is right.",
            "With many classes, the ways agree. With few classes, none of them can tell much. Then the guess of how "
            "much the classes differ is shaky, whatever the way.",
        ),
    ),
    Entry(
        keys=("table.combine_studies interval_by=",),
        checklist=(),
        title="A cautious interval or the older one: Hartung-Knapp against the normal interval",
        question="Why is my interval wider than in an older meta-analysis of the same studies?",
        idea=(
            "The usual interval of older papers treats the between-study spread as known. It is not known. It is "
            "estimated, often from a handful of studies. So that interval is too narrow, most of all when there "
            "are few studies. The Hartung-Knapp interval, the default with random effects, allows for this. It "
            "uses a t distribution with one degree of freedom fewer than the number of studies. It also uses "
            "how far the studies lie from the combined effect. simplydata never lets it be narrower than the "
            "normal interval. Sidik and Jonkman found the same interval on their own, so papers also call it HKSJ. "
            "With 13 studies the two differ a little. With very few studies the Hartung-Knapp "
            "interval becomes very wide. With two studies it can run from almost nothing to almost anything. That "
            "is honest, but such an interval can tell you little. interval_by=\"normal\" gives the older interval "
            "and its p-value. Use it mainly to compare with an older paper, or to show "
            "how much the choice matters."
        ),
        use_when=(
            "You want to repeat an older meta-analysis that used the normal interval.",
            "You want to show how much the choice of interval matters.",
            "A reviewer asks whether your conclusion depends on the kind of interval.",
        ),
        not_when=(
            "You want the interval to report. Leave out interval_by= for Hartung-Knapp (this chapter).",
            "You use test_method=\"common effect\". It has the normal interval already; interval_by=\"Hartung-Knapp\" "
            "is refused with it (this chapter).",
            "You have only two or three studies and want random effects. No interval of the average is good "
            "then; say so, and show each study with "
            "chart.draw_forest_plot (this chapter).",
        ),
        code=("underneath:table.combine_studies interval_by=",),
        reading=(
            "The 13 made-up vaccine trials are combined again, with the normal interval. The combined risk ratio is "
            "still "
            "0.472. The interval now runs from 0.369 to 0.604. With Hartung-Knapp it ran from 0.358 to 0.623. "
            "So the default interval is a little wider. The prediction interval changes too. It runs from 0.206 "
            "to 1.08 here, against 0.188 to 1.19 with Hartung-Knapp. The between-study spread and I-squared do not "
            "change: tau-squared is still 0.162 and I-squared 89 %. Only the intervals and the p-value change. "
            "With either interval, the p-value stays below 1 in 10,000, so the conclusion stands. "
            "With 13 trials the gap is small. The subgroup entry of this chapter shows groups of two trials, where "
            "Hartung-Knapp intervals become very wide. In a report, name the interval. \"The combined risk ratio "
            "was 0.47 (95 % CI 0.36 to 0.62, Hartung-Knapp).\""
        ),
        references=("hartung2001", "inthout2014", "rover2015", "bender2018"),
        terms=(),
        further=(
            "Suppose you guess how tall the people of a town are from a few you meet. You also need to guess how "
            "much they differ.",
            "If you meet many people, both guesses are good. If you meet only three, your guess of how much they "
            "differ is shaky too.",
            "An honest range has to allow for both doubts. So it must be wider when you met only a few people.",
            "The older way forgot the second doubt. The newer way keeps it. With very few people, the honest "
            "range can be so wide that it tells you almost nothing. That is a true answer: you do not know.",
        ),
    ),
    # ---------------------------------------------------------------- counts
    Entry(
        keys=('table.combine_studies test_method="mantel-haenszel"', 'table.combine_studies test_method="peto"'),
        checklist=("T08",),
        title="Combining two-by-two tables directly: the Mantel-Haenszel and Peto methods",
        question="My studies give counts of rare events in two groups. How do I combine them without patching the "
                 "small studies' zeros?",
        idea=(
            "With counts, simplydata can work from each study's two-by-two table. The default first turns each "
            "table into a log ratio and its wobble. With rare events that works badly. A study with no event in "
            "one group needs a half added to every cell. Its wobble is then poorly known. The Mantel-Haenszel "
            "method of chapter 6 avoids that step. It pools the tables directly, with weights that suit counts "
            "with few events. Peto's method is a quick way to pool odds ratios. It compares the events seen in each "
            "treated group with the events expected. It works best when events are rare, the groups are of like "
            "size, and the effect is not large. It can be biased when the groups differ much in size, or the "
            "effect is large. Both are common-effect methods. They assume one true effect, and give no "
            "prediction interval. So use them when you expect, before seeing the results, "
            "that the studies share one effect. The example takes the three trials nearest "
            "the equator. Tuberculosis is rare in all of them, the groups are of like size, and the effect is "
            "small."
        ),
        use_when=(
            "Each study gives the events and the people in two groups.",
            "Events are rare, a few in 100 or fewer.",
            "The studies are alike and you expect one common effect.",
            "For Peto's method also: groups of about the same size, and an odds ratio not far from 1.",
        ),
        not_when=(
            "The true effects likely differ between studies. Leave out test_method= for random effects (this "
            "chapter).",
            "The groups differ a lot in size, or the effect is large. Peto's method is biased then; use "
            "test_method=\"mantel-haenszel\" (this chapter).",
            "You have only estimates with intervals, not counts. Use estimates= (this chapter).",
            "The counts come from groups of one study, not from separate studies. Use allowing_for= in "
            "table.compare_risks (chapter 6).",
        ),
        code=('underneath:table.combine_studies test_method="mantel-haenszel"',
              'underneath:table.combine_studies test_method="peto"'),
        reading=(
            "Both parts first keep the trials below latitude 30: the trials E, I and L. The Mantel-Haenszel risk "
            "ratio is 0.846, from 0.755 to 0.947. So the vaccine cut the risk by about 15 % in these three made-up "
            "trials. The numbers say nothing about a real vaccine. Say "
            "it truly did nothing. Then a combined effect this far from 1 would turn up in about 4 of 1000 sets "
            "of studies like these. I-squared is 0 %, and the Q test gives p = 0.582. If the trials measured the same "
            "effect, differences this big or bigger would turn up in about 58 of 100 sets of studies. With only three "
            "trials, that test can find little, so the data cannot tell whether they differ. These trials are "
            "large and have no empty group, so this example does not show the rare-event case. The default way "
            "would give nearly the same answer here. The gain from these methods shows with small trials and "
            "zero counts. Peto's odds "
            "ratio is 0.843, from 0.751 to 0.946. It is close to the risk ratio, as it should be with rare events. "
            "Both parts say that there are too few studies to judge small-study effects. In a report, write it "
            "like this. \"Three trials, combined by the Mantel-Haenszel method, gave a risk ratio of 0.85 (95 % CI "
            "0.75 to 0.95).\""
        ),
        references=("greenland1985", "yusuf1985", "bradburn2007", "cochrane10"),
        terms=("Peto's method",),
        further=(
            "Three schools each count how many pupils caught a cold this winter. Each school has two groups: those "
            "who took a vitamin and those who did not.",
            "Colds were rare. In one small school, no one in one group caught a cold at all. That school still "
            "tells you something.",
            "One way first turns each school into a single ratio. A zero makes that ratio hard to work out, so the "
            "small school gets a patched-up number.",
            "Other ways go straight to the counts. One of them, Peto's, adds up what was seen and what was "
            "expected across all the schools. Zeros then cause no trouble.",
            "These ways assume the vitamin works the same in every school. If the schools truly differ, you need a "
            "way that allows for it.",
        ),
    ),
    # ---------------------------------------------------------------- why studies differ
    Entry(
        keys=("table.combine_studies for_each_group_in=",),
        checklist=("T07",),
        title="Do groups of studies differ: subgroup analysis and the test of subgroup difference",
        question="Do trials that put people into groups at random find a different effect from the others?",
        idea=(
            "The results may differ because the studies differ in some known way. Some used random allocation, others "
            "did not. for_each_group_in= combines the studies of each group on its own. This is a subgroup "
            "analysis. Each group gets its own combined effect and its own between-study spread. Then comes the "
            "test that matters: the test of subgroup difference. Its starting claim is that the groups share one "
            "average effect. Do not compare the groups by which interval crosses 1. One group can cross 1 and "
            "another not, by chance alone. A subgroup difference is an observational finding, even when each "
            "study was a randomised trial. The groups may differ in many other ways too. So plan the subgroups "
            "before you see the results, and keep them few. A group with few studies gives a poor guess of its "
            "spread. With two studies, its Hartung-Knapp interval is very wide."
        ),
        use_when=(
            "A feature of the studies may change the effect, such as the design or the kind of patient.",
            "You named the subgroups before you saw the results.",
            "Each subgroup has several studies.",
        ),
        not_when=(
            "The feature is a number, such as latitude or dose. Use using= for a meta-regression (this chapter).",
            "You picked the groups after looking at the results. Any difference is then likely chance; report it "
            "only as an idea for a new study, and use the plain table.combine_studies (this chapter).",
            "You want the effect in groups of people inside each study. That needs the rows of each study; use "
            "table.explain with an interaction (chapter 8).",
        ),
        code=("underneath:table.combine_studies for_each_group_in=",),
        reading=(
            "The 13 trials fall into three groups by allocation. The test of subgroup difference comes first: Q = "
            "1.30 with 2 degrees of freedom, p = 0.521. Say the groups truly shared one average effect. Then "
            "differences this big or bigger would turn up in about 52 of 100 sets of studies like these. So the data cannot "
            "tell the groups apart. That is not proof that they are the same. The nine trials with random "
            "allocation give a risk ratio of 0.456, from 0.319 to 0.652. Systematic trials chose people by a rule, "
            "such as their date of birth. The two systematic trials give 0.621, from 0.0250 to 15.4. The trials are "
            "made up. The alternate ones gave the vaccine to every second person. The two alternate trials give "
            "0.390, from 0.000769 to "
            "198. Two of the groups have only two trials, which breaks this entry's "
            "own advice, and their intervals show why. Two trials cannot pin down a spread, and the "
            "printout says so. Their tau-squared intervals reach above 100, the end of metafor's search: the data "
            "set no upper limit. Borenstein and Higgins advise one shared spread for all groups then; simplydata "
            "gives each group its own. The last part repeats the result for all 13 trials. "
            "In a report, write it like this. \"The data could not tell whether the effect "
            "differed by allocation (test of subgroup difference, p = 0.52; two groups had only two trials).\""
        ),
        references=("borenstein2013", "sun2010", "cochrane10"),
        terms=("subgroup analysis", "test of subgroup difference"),
        further=(
            "A gardener tries a new plant food in twelve gardens. Some gardens are by the sea, some are inland.",
            "The food seems to help more inland. Is that real? The inland gardens may differ in many ways. They "
            "may have better soil, more sun, or keener gardeners.",
            "So a gap between the two kinds of garden does not prove that the sea is the cause. It is a clue, not "
            "a proof.",
            "There is a second trap. If you split the gardens in many ways, one split will look odd by chance. So "
            "decide on the splits before you look, and use as few as you can.",
        ),
    ),
    Entry(
        keys=("table.combine_studies using=",),
        checklist=(),
        title="Does the effect change with a feature of the studies: meta-regression",
        question="Does the vaccine work better in trials further from the equator?",
        idea=(
            "A subgroup analysis splits the studies into groups. A meta-regression uses a number column instead, "
            "such as latitude. using=[\"latitude\"] fits a line through the studies' log ratios, with each study "
            "weighted. The slope says how the effect changes for each step of the column. For ratios simplydata "
            "also gives the factor: how much the ratio is multiplied per step. A meta-regression R squared says how "
            "much of the between-study spread the column accounts for. It is not the R squared of chapter 7, which "
            "is about the differences in one column. With few studies it is a rough guess. This is a link between studies, not "
            "within them. Places further from the equator differ in many ways, not only in latitude. So a slope "
            "does not show what would happen to one person who moved. It is observational, like a subgroup "
            "analysis. With few studies, meta-regression easily finds links that are only chance. A common rule "
            "asks for at least ten studies, and more for each extra column. simplydata adds a note when there are "
            "fewer than ten for each column."
        ),
        use_when=(
            "A number feature of the studies may change the effect, such as latitude, dose or year.",
            "You have at least ten studies, and more for each extra column you put in.",
            "You chose the columns before you looked at the results.",
        ),
        not_when=(
            "The feature is a set of groups, such as design. Use for_each_group_in= (this chapter).",
            "You have fewer than ten studies. Report the plain combined effect with "
            "table.combine_studies (this chapter), and show the studies with chart.draw_forest_plot (this chapter).",
            "You want the effect of the feature on people. That needs the rows of each study; use table.explain "
            "(chapter 8).",
        ),
        code=("underneath:table.combine_studies using=",),
        reading=(
            "The table is made up, with a link to latitude built in. The slope of the log risk ratio is -0.0389 for "
            "each degree of latitude, from -0.0502 to -0.0275. For each degree further from the equator, the risk "
            "ratio is multiplied by 0.962. Ten degrees further, the risk ratio is about a third lower. Say latitude "
            "were truly unrelated to the effect. Then a link this strong or stronger would turn up in fewer than 1 in 10,000 "
            "sets of studies like these. Latitude accounts for almost all of the "
            "between-study spread; the printout rounds it to 100 %. The spread left "
            "is tiny: tau-squared is 0.000128. With real data that would be rare. Here the made-up link explains "
            "nearly all of it. The printout adds the warning. The link is between trials, not within them. In a "
            "report, write it like this. \"In a meta-regression of 13 trials, the risk ratio was multiplied by "
            "0.962 (95 % CI 0.951 to 0.973) for each degree of latitude.\""
        ),
        references=("knapp2003", "thompson2002", "cochrane10"),
        terms=("meta-regression", "meta-regression R squared"),
        further=(
            "Picture a chart of countries. Across, how much chocolate people eat. Up, how many prizes the country "
            "wins. The dots may rise from left to right.",
            "Does chocolate win prizes? Almost surely not. Rich countries eat more chocolate, and they also fund "
            "more science. The link is between countries, not between people.",
            "A meta-regression is a chart like this, with studies instead of countries. It can show that studies "
            "in one kind of place found more benefit.",
            "It cannot show why. Nor can it show what would happen to one person. And with few dots, a line can "
            "slope by chance alone.",
        ),
    ),
    # ---------------------------------------------------------------- small-study effects
    Entry(
        keys=("draw_funnel_plot",),
        checklist=("T06",),
        title="Do small studies find bigger effects: the funnel plot, Egger's and Peters' tests, and trim and fill",
        question="Are small studies that found nothing missing from my meta-analysis?",
        idea=(
            "Studies that found nothing are less often published. A meta-analysis of the published ones then "
            "finds too big an effect. This is publication bias. A funnel plot looks for a sign of it. It draws "
            "each study's effect across, and its wobble on the upright axis. Big studies, with small wobble, are "
            "at the top. Big studies lie close "
            "to the combined effect. Small ones scatter wider, so the dots form a funnel. If small studies with "
            "small effects are missing, one lower corner is empty. Egger's test checks for this lopsided shape. "
            "Peters' test does the same for odds ratios from counts; simplydata also uses it for risk ratios. "
            "simplydata runs them only when there are ten studies or more. With fewer, they can find almost nothing. Even with more, a lopsided funnel has many "
            "causes. Small studies may differ in people or care, or chance may do it. These are called "
            "small-study effects. Trim and fill guesses how many studies are missing and adds mirror images of "
            "them. It is a what-if, not a correction. It works poorly when studies differ a lot."
        ),
        use_when=(
            "You have combined ten or more studies with table.combine_studies.",
            "You want to see whether small studies found different effects from large ones.",
            "You want to show readers the evidence on publication bias, with its limits.",
        ),
        not_when=(
            "You have fewer than ten studies. The tests have too little power; show the studies with "
            "chart.draw_forest_plot (this chapter) and say that small-study effects could not be judged.",
            "You want to fix the combined effect for missing studies. No method can do this reliably; report trim and fill as a "
            "what-if beside the plain table.combine_studies result (this chapter).",
            "The studies differ a lot for known reasons. Look at those first, with for_each_group_in= or using= "
            "(this chapter).",
        ),
        code=("help:draw_funnel_plot",),
        reading=(
            "The 37 made-up studies of passive smoking are combined as in the third entry, and then drawn. They "
            "hardly "
            "differ, so the funnel can be read. In the picture, the dots form a fairly even funnel. Nearly all lie "
            "inside the dashed lines, and both lower corners hold small studies. Egger's test is used, because "
            "the estimates come with intervals, not counts. It gives t = -0.783 with 35 degrees of freedom, and "
            "p = 0.439. Say small and large studies truly found the same effect. Then a link this strong or stronger would "
            "turn up in about 44 of 100 sets of studies like these. So the data cannot tell whether there are "
            "small-study effects. Trim and fill finds no study missing. With counts of risk or odds ratios, as in "
            "the vaccine trials, Peters' test would be used instead. Those trials suit no funnel plot: latitude "
            "explains their spread, as the previous entry showed. In a report, write it like this. \"Egger's test "
            "could not tell whether there were small-study effects (p = 0.44; 37 studies), and trim and fill found "
            "no study missing.\""
        ),
        references=("sterne2011", "egger1997", "peters2006", "peters2007"),
        terms=("funnel plot", "publication bias", "small-study effects", "Egger's test", "Peters' test",
               "trim and fill"),
        further=(
            "A cook asks friends to taste a new soup. The ones who loved it write back. The ones who did not like "
            "it stay quiet.",
            "If the cook reads only the letters, the soup seems better than it is. The quiet friends are missing.",
            "Science can work like this. A small study that found nothing may never be printed. A small study "
            "that found a big effect is more likely to be printed.",
            "So we look at the small studies on their own. If they all found big effects, while large ones found "
            "small effects, some small studies may be missing.",
            "But there are other reasons too. Small studies may test keener patients, or be run with more care. "
            "So a lopsided picture is a warning, not a proof.",
        ),
    ),
]
