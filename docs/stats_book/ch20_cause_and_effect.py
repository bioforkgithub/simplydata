"""Chapter 20 of "Statistics with simplydata": cause and effect from observational data.

One Entry per method (docs/stats_book/plan.py says what an entry holds). The code of each entry is taken by key from
an example that a test already runs; the text is written for this book (CC BY 4.0, docs/stats_book/LICENSE).
"""

from __future__ import annotations

from stats_book.plan import Entry

ENTRIES = [
    # ---------------------------------------------------------------- why "goes with" is not "causes", and making
    # groups comparable: propensity scores and weighting
    Entry(
        keys=("table.compare_balanced_groups_of",),
        checklist=("AD01", "AD03"),
        title="Making two groups alike by weighting: propensity scores and inverse probability weighting",
        question="Men chose for themselves whether to take the job training. Did it raise their earnings, or were "
                 "they different to start with?",
        idea=(
            "The men who took the job training were younger, had less schooling and earned less before. Each of "
            "these columns goes with both the training and later earnings. Such a column is a confounder (chapter"
            " 6). A plain comparison mixes the training with who took it. table.compare_balanced_groups_of tries "
            "to make the groups alike in the columns you name in allowing_for=. First it works out each man's "
            "propensity score: his chance of being trained, given those columns. Then each man gets a weight: 1 "
            "divided by his chance of being in the group he is in. A trained man who looked unlikely to be "
            "trained counts for more. This is weighting by the propensity score. If the propensity model is "
            "right, the weighted groups both look like the whole table in those columns. So the answer is the "
            "effect for everyone, the ATE (average treatment effect). It needs overlap of the groups: every kind "
            "of man could have been in either group. The balance table shows how far apart each column is, before"
            " and after weighting. Each gap is a standardised difference: the gap between the averages, in "
            "standard deviations. Groups with every gap within 0.1, the usual guide, have balance of the measured"
            " columns, not the balanced data of chapter 8. If a column stays further apart, do not report the "
            "effect yet. The wobble comes from robust errors (chapter 8) that also allow for the weights being "
            "estimated."
        ),
        use_when=(
            "Chance did not decide the groups, as in an observational study.",
            "You measured the columns that drive both who got the treatment and the outcome, before the "
            "treatment began.",
            "There is overlap of the groups: every kind of person had some chance of getting each treatment.",
            "You want the effect for everyone. With effect_for= naming a group, you get the effect among that "
            "group.",
        ),
        not_when=(
            "Chance decided the groups, as in a randomised trial. Compare them directly with "
            "table.compare_averages_of (chapter 4).",
            "A column that matters was not measured. No weighting or matching with allowing_for= can balance it. "
            "The E-value says how strong it would need to be. Difference-in-differences or instrumental variables "
            "may get round it. None of them is in simplydata yet (appendix, this chapter's part).",
            "A column in allowing_for= was changed by the treatment, such as earnings after the training began. "
            "Leave it out: it can bias the effect (see mediation, the fourth entry of this chapter).",
            "The balance table still shows columns more than 0.1 apart. Do not report the effect yet. First add "
            "squares or groups of those columns to allowing_for=, and look again. Matching (this chapter) answers "
            "another question: the effect among the treated. A model with table.explain (chapter 8) does not fix "
            "poor balance either.",
            "A few rows get very large weights. Look at the overlap line first. simplydata cannot trim the weights "
            "yet; R WeightIt::trim() can (appendix, this chapter's part). match_within= in matching leaves out "
            "rows with no close partner, but then the answer is about the matched rows only (this chapter).",
        ),
        code=("help:table.compare_balanced_groups_of",),
        reading=(
            "The table is made up. 185 men took the job training and 429 did not. It was built so that the "
            "training adds 1800 dollars to the 1978 earnings. But earnings cannot go below 0. So the effect "
            "actually in this table is about 1630 among the trained men, and about 1680 for everyone. The overlap "
            "line says that 33 "
            "trained men and 70 others have scores beyond the other group's range. The balance table matters "
            "most. Earnings in 1974 had a standardised difference of -0.890 before weighting, and 0.027 after. But "
            "age went from -0.232 to 0.228. It changed sides and stayed apart. Seven of the nine rows are still "
            "more than 0.1 apart; race gives three rows. Four men have weights above 20, the largest 177. So the "
            "answer rests on a few men. The effect is 1347 dollars, with a 95 % interval from -937 to 3631. Say the "
            "training truly made no difference. Then a gap this big or bigger would turn up in about 25 studies of "
            "100 (p = 0.248). The data cannot tell. The interval holds the true 1680, but it is far too wide. The "
            "groups are not yet alike, so do not report this effect. In a report, write it like this. \"After "
            "weighting on the propensity score, seven of nine balance rows stayed over 0.1 apart (largest "
            "standardised difference 0.252), so no effect is reported.\""
        ),
        references=("rosenbaum1983", "lunceford2004", "austin2015iptw", "cole2008"),
        terms=("counterfactual", "propensity score", "weighting by the propensity score",
               "effect for everyone",
               "standardised difference", "balance table", "balance of the measured columns",
               "overlap of the groups"),
        further=(
            "On hot days people buy more ice cream. On hot days more people swim, and so more people drown. So "
            "ice cream sales and drownings rise together. Yet ice cream does not cause drowning. The heat drives "
            "both.",
            "Something that drives both sides is a confounder (chapter 6). It makes two things go together when "
            "one does not cause the other. So a link alone is no proof of a cause.",
            "Think of one man who took the job training. To see what it did for him, you would need two lives. In "
            "one he takes it, and in the other he does not. We only ever see one of them. The life we do not see "
            "is the counterfactual.",
            "A randomised trial gets round this. A coin says who is trained. Then the two groups are alike on the "
            "whole, even in things no one wrote down. A gap in pay must then come from the training or from "
            "chance.",
            "Without a coin, people choose. Weighting makes the groups alike, but only in the columns you have. "
            "Weighting cannot balance a column you do not have.",
            "A trained man who looked unlikely to be trained stands in for many like him who were not trained. So "
            "he counts for more. In the same way, an untrained man who looked likely to be trained counts for more "
            "too.",
        ),
    ),
    Entry(
        keys=('table.compare_balanced_groups_of test_method="matching"',),
        checklist=("AD02",),
        title="Pairs that look alike: matching on the propensity score",
        question="Can I pair each trained man with an untrained man who looked just as likely to be trained, and "
                 "compare the pairs?",
        idea=(
            "Weighting keeps every row and changes how much each one counts. Matching does something else. For "
            "each trained man, it finds the untrained man whose propensity score is closest, among those not yet "
            "used. The two form a pair. Each untrained man is used once at most. Men left without a pair are not "
            "used. This is matching on the propensity score. test_method=\"matching\" gives one partner each, as R "
            "MatchIt does by default. The pairs are built around one group, so the answer is about that group "
            "only. effect_for= names it. With effect_for=1, the answer is the effect among the treated: here, the "
            "trained men. Textbooks call it the ATT (average treatment effect among the treated). It can differ "
            "from the effect for everyone, when the training helps some kinds of men more than others. The "
            "balance table then shows how alike the pairs are, column by column. Matching only helps if this "
            "table is good. The two men of a pair are alike, so the wobble treats each pair as a cluster. These "
            "are cluster-robust errors (chapter 8). match_within= sets a caliper: the largest gap allowed between "
            "partners, in standard deviations of the log odds of the score. match_within=0.2 is a common choice. "
            "Men with no partner that close are left out. Then the answer is about the matched men only, and the "
            "printout says how many were left out."
        ),
        use_when=(
            "You want the effect among one group, such as the people who were treated.",
            "The other group has many more rows than the group you match, say three times as many. Then each row "
            "is more likely to find a close partner.",
            "You measured the columns that drive both who got the treatment and the outcome.",
        ),
        not_when=(
            "You want the effect for everyone. Use the default, test_method=\"weighting\" (this chapter).",
            "The other group is smaller than the group you match. Rows are then left without a partner. Use "
            "weighting with effect_for= instead (this chapter).",
            "The balance table still shows columns more than 0.1 apart. Do not report the effect yet. Try "
            "match_within=0.2 (this chapter); the answer is then about the matched rows only, so say how many "
            "were left out.",
            "You need partners that agree exactly in a column, such as the same sex. Add match_exactly_on=[\"sex\"], "
            "or match every column exactly with test_method=\"matching on same values\" (next entry, this "
            "chapter).",
            "A column that matters was not measured. Matching cannot pair on it, since allowing_for= holds only "
            "measured columns (this chapter).",
            "Chance decided the groups. Compare them directly with table.compare_averages_of (chapter 4).",
        ),
        code=('underneath:table.compare_balanced_groups_of test_method="matching"',),
        reading=(
            "Each of the 185 trained men got one partner, so most of the 429 untrained men were not used. The "
            "differences before matching now use the "
            "trained men's standard deviation, as is usual for their effect. After matching, married is within "
            "0.1. But eight of the nine rows are still more than 0.1 apart. Race black is 0.521 apart, and earnings "
            "in 1974 -0.282. The effect among the trained men is 1006 dollars, with a 95 % interval from 283 to "
            "1728. Say the pairs truly did not differ. Then a gap this big or bigger would turn up in about 7 "
            "studies of 1000 (p = 0.007). The true effect among the trained men is about 1630. The interval holds "
            "it, but the estimate is about 600 below it. The trained men still earned less before and had less "
            "schooling than their partners, which likely pulls the answer down. A small p-value does not make up "
            "for poor balance. So do not report this effect either. Nine in ten men gain the full 1800. So the "
            "effect for everyone and among the treated differ by only about 50 dollars. The gap between 1347 and "
            "1006 is small beside their wide intervals. Chance can explain it, and so can the poor balance in both. "
            "In a report, write it like this. \"Nearest-neighbour matching "
            "left eight of nine balance rows more than 0.1 apart (largest standardised difference 0.521), so no "
            "effect is reported.\""
        ),
        references=("stuart2010", "austin2009", "austin2011", "abadie2022"),
        terms=("matching on the propensity score", "effect among the treated", "caliper"),
        further=(
            "Think of a test of a new running shoe. Ten runners chose it, and many more did not. You could compare "
            "them all. But the ten may be younger and fitter.",
            "So find for each of the ten a runner who did not choose it but looks the same. Same age, same speed "
            "last year. Then compare each pair.",
            "The propensity score makes this easy. It boils many columns down to one number: how likely a person "
            "was to choose the shoe. People with the same score are, as a group, alike in those columns. Two of "
            "them need not match on each one.",
            "With a caliper, runners who find no close partner are left out. So the answer is about the runners "
            "who chose the shoe, and only those with a partner. Say this when you write it up.",
        ),
    ),
    # ---------------------------------------------------------------- book gaps, batch E3: AD02 (exact matching)
    Entry(
        keys=('table.compare_balanced_groups_of test_method="matching on same values"',
              "table.compare_balanced_groups_of match_exactly_on="),
        checklist=(),
        title="Partners with the same values: exact matching",
        question="Did first-class passengers of the Titanic survive more often than third-class passengers of the "
                 "same sex and age?",
        idea=(
            "First-class passengers of the Titanic survived more often than third-class ones. But the classes "
            "differed in sex and age, which matter too. Exact matching is stricter than matching on the score (last "
            "entry). Each first-class passenger is compared only with third-class passengers who share every value of "
            "allowing_for=. So no propensity model is needed. test_method=\"matching on same values\" does this, as R "
            "MatchIt does with method = \"exact\". Rows with the same values form a set; a set with only one group is "
            "left out. Inside a set, the other group's rows are weighted to count as much as the matched rows. So the "
            "matched columns end up exactly alike. effect_for= says whose effect you want: a group, such as "
            "effect_for=\"1st\" (the effect among the treated, ATT), or \"everyone\". If rows of that group find no "
            "partner, the answer is the effect in the rows that found a match. The price is rows. Each extra column "
            "splits the rows into smaller sets. More sets then lack a partner. So simplydata stops when a number "
            "column has more than 10 different values. Cut it into groups first with add_group_column. This is "
            "coarsened exact matching. The balance table then shows the groups, not the numbers. The wobble comes "
            "from robust (HC3) errors, as MatchIt's guide advises, since there are no pairs. match_exactly_on= mixes "
            "the two ways. With test_method=\"matching\", it pairs rows on the score, but only within sets of the "
            "same values."
        ),
        use_when=(
            "The columns that drive both the group and the outcome have only a few values each, such as sex.",
            "The other group is large, so most rows find partners with the same values.",
            "You want the measured columns exactly alike, not only close on average.",
            "You need pairs inside a subgroup, such as one sex, for a later look at that subgroup: use "
            "match_exactly_on=.",
        ),
        not_when=(
            "A column that matters has many values, such as age in years. Cut it into groups with "
            "table.add_group_column (chapter 11), or match on the score with test_method=\"matching\" (previous entry, "
            "this chapter).",
            "Many rows of the group you match find no partner. Use fewer columns in allowing_for=, cut number "
            "columns into fewer groups, or match on the score with test_method=\"matching\" (previous entry, this "
            "chapter).",
            "You need the effect for everyone, but rows of either group are left out. Use test_method=\"weighting\" "
            "(this chapter).",
            "A column that matters was not measured. allowing_for= holds only measured columns, so exact matching "
            "cannot make the groups alike in it (this chapter).",
        ),
        code=("case:table.compare_balanced_groups_of|Titanic, as the book reads it from R: first against third class, "
              "exact matching on sex and age (child or adult) (MatchIt exact, HC3 errors)",),
        reading=(
            "The code reads R's \"Titanic\": counts of all 2201 people on board, crew included. repeat_each_row_by "
            "makes one row per person. keep_rows_where keeps the 325 first-class and 706 third-class passengers. Age "
            "is only child or adult. Every passenger found a match, so the effect is for all first-class passengers "
            "(ATT). Before matching, first class held fewer men and fewer children: -0.339 and -0.694. The second "
            "looks big because so few first-class passengers were children. After matching, both are 0.000. So the "
            "classes hold the same share of men and of children. Adults may still differ in age. Survived is yes or "
            "no, so the effect is a risk difference (chapter 6). First class had a chance of surviving 0.328 higher "
            "than like third-class passengers (95 % CI 0.261 to 0.394). Say class truly made no difference. Then a "
            "gap this big or bigger would turn up in fewer than 1 study in 10,000. These are all the passengers, not "
            "a sample. The interval treats them as one draw of such a ship. Class is not one treatment, either: it "
            "bundles fare, deck, language and more. Unmeasured differences may also drive survival. In a report, "
            "write it like this. \"Exact matching on sex and age group kept all 325 first-class and 706 third-class "
            "passengers. First class went with a 0.328 higher chance of surviving (95 % CI 0.261 to 0.394; p < "
            "0.0001).\""
        ),
        references=("stuart2010", "iacus2012", "ho2011", "greifer2026"),
        terms=("exact matching", "coarsened exact matching", "effect in the rows that found a match"),
        further=(
            "Think again of the test of a running shoe. Matching on the score pairs runners who were equally "
            "likely to choose the shoe. Each pair is alike on the whole, but not in every detail.",
            "Exact matching is stricter. A runner who chose the shoe is compared only with runners of the same sex, "
            "the same club and the same level. Nothing about those three can then explain a gap.",
            "The cost is that some runners find nobody who fits. They drop out. The answer is then about the "
            "runners who stayed, not about everyone who chose the shoe.",
            "Ages in years make exact partners rare. So put ages into a few groups first, such as under 25, 25 to "
            "34, and 35 or more. Then runners in the same group count as alike in age.",
        ),
    ),
    # ---------------------------------------------------------------- how a cause works: mediation
    Entry(
        keys=("table.explain through=",),
        checklist=("AD07",),
        title="How a cause works: direct and indirect effects (mediation)",
        question="A job-search workshop lowered depression. How much of that came through the workers' "
                 "confidence in searching for a job?",
        idea=(
            "Say a workshop lowers depression. It might work by raising the workers' confidence in searching for a "
            "job. A column that carries an effect like this is a mediator. The indirect effect is the part that "
            "goes through the mediator. The direct effect is the rest. Together they make the total effect. "
            "table.explain with using= naming the treatment and through= naming the mediator splits them. It fits "
            "two models: the mediator from the treatment, and the outcome from both. For the intervals, it "
            "simulates from both models 1000 times, as R mediation does. The share through the mediator is the "
            "indirect effect divided by the total. It is the middle value of the 1000 simulated shares. So it can "
            "differ a little from dividing the two printed effects. allowing_for= names columns, measured before "
            "the treatment, that may drive the mediator or the outcome. The answer rests on "
            "strong assumptions. Nothing unmeasured may drive both the treatment and the mediator, the treatment "
            "and the outcome, or the mediator and the outcome. Nor may the treatment change something that drives "
            "both the mediator and the outcome. A randomised treatment guards against the first two. It does not "
            "guard against the others. Say something unmeasured drives both the mediator and the outcome. Then the "
            "mediator is a collider: a column that two others change, here the treatment and that unmeasured "
            "thing. Allowing for the mediator then creates a false link between those two. through= has this same "
            "weakness."
        ),
        use_when=(
            "You have a treatment with two values, an outcome, and a column the treatment may change on the way.",
            "The treatment came first, then the mediator, then the outcome.",
            "The treatment was randomised, or you measured what drives it.",
            "You measured what drives both the mediator and the outcome, and the treatment does not change it.",
        ),
        not_when=(
            "You only want to know whether the treatment works, and chance decided the treatment. Compare the "
            "groups with table.compare_averages_of (chapter 4).",
            "The treatment has more than two values. through= needs two in using=, so simplydata cannot split "
            "such an effect yet (this chapter).",
            "Something unmeasured may drive both the mediator and the outcome. through= cannot fix that, even "
            "after randomising the treatment. A sensitivity analysis, R mediation::medsens(), shows how strong it "
            "would need to be. It is not in simplydata yet (appendix, this chapter's part).",
            "The mediator was measured at the same time as the outcome, so it may not come first. Describe the "
            "link with table.explain and using= instead (chapter 8).",
            "The rows come in groups, such as workers from the same office. through= treats rows as independent; "
            "use table.explain with grouped_by= for the total effect (chapter 12).",
        ),
        code=("underneath:table.explain through=",),
        reading=(
            "The table is made up, with 899 workers. Chance decided who was offered the workshop. Its description "
            "gives the effects built in: about 0.09 through confidence, and 0.04 directly. In these data econ_hard "
            "drives both confidence and depression, so it is allowed for. Depression before the study drives only "
            "the later depression, so it can be left out. The indirect effect is -0.0942, with a 95 % interval from "
            "-0.131 to -0.0600. So part of the effect seems to go through confidence. The direct effect is -0.0215, "
            "from -0.101 to 0.0460. That interval holds 0, so the data cannot tell whether the workshop also "
            "worked another way. The total effect is -0.116. The share through confidence is 0.826, up to 1.99. A "
            "share above 1 can happen when the direct effect points the other way, or when the total effect is "
            "close to 0. None of the 1000 simulations put the indirect effect on the other side of 0. So its "
            "p-value is too small for them to measure. The last lines list the assumptions. A clear indirect "
            "effect shows the path only if they hold. Chance decided the workshop, not the confidence. In a "
            "report, write it like this. \"The workshop's total effect on depression was -0.116 (95 % interval "
            "-0.199 to -0.0393). If nothing unmeasured drives both confidence and depression, -0.0942 (-0.131 to "
            "-0.0600) went through job-search confidence.\""
        ),
        references=("imai2010", "tingley2014", "schisterman2009", "cole2010"),
        terms=("mediator", "indirect effect", "direct effect", "total effect", "collider"),
        further=(
            "A painkiller can help you sleep in two ways. It eases the pain, and less pain lets you sleep. It may "
            "also make you drowsy, whatever your pain.",
            "The first way goes through the pain. That is the indirect path. The second way skips the pain. That "
            "is the direct path. The two add up to the whole effect.",
            "To split them, you must know what drives both the pain and the sleep. Say stress keeps people awake "
            "and also makes their pain worse. Then pain and sleep go together partly because of stress. If no one "
            "wrote down the stress, the split will be wrong.",
            "Giving the pill by chance does not fix this. Chance says who gets the pill. It does not say how much "
            "pain each person has.",
            "Do not just put the pain into an ordinary model of sleep next to the pill (chapter 8). The part of the "
            "pill's effect that goes through the pain is then taken away and hidden.",
        ),
    ),
]
