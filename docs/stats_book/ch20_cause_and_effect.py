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
        question="Men chose for themselves whether to take a job training. Did it raise their earnings, or were "
                 "they different to start with?",
        idea=(
            "Say the men who took a job training earned less later than the men who did not. That does not show "
            "that the training lowered their earnings. The trained men were younger, had less schooling and earned "
            "less before. Each of these goes with both taking the training and earning less. Such a column is a "
            "confounder (chapter 6). A plain comparison mixes the training with who took it. In a randomised "
            "trial, chance decides who is trained. Then the groups are alike on average, even in things no one "
            "measured. Here the men chose. table.compare_balanced_groups_of tries to make the groups alike in the "
            "columns you name in allowing_for=. First it works out each man's propensity score: his chance of "
            "being trained, given those columns. Then each man gets a weight: 1 divided by his chance of being in "
            "the group he is in. A trained man who looked unlikely to be trained counts for more. This is weighting "
            "by the propensity score. The weighted groups both look like the whole table. So the answer is the "
            "effect for everyone, the ATE. It needs overlap of the groups: every kind of man had some chance of "
            "each group. The balance table shows how far apart each column is, before and after "
            "weighting. Each gap is a standardised difference: the gap between the averages, in standard "
            "deviations. The wobble comes from robust errors (chapter 8) that also allow for the weights being "
            "estimated."
        ),
        use_when=(
            "Chance did not decide the groups, as in an observational study.",
            "You measured the columns that drive both who got the treatment and the outcome, before the "
            "treatment began.",
            "There is overlap of the groups: every kind of person had some chance of each treatment.",
            "You want the effect for everyone. With effect_for= naming a group, you get the effect among that "
            "group.",
        ),
        not_when=(
            "Chance decided the groups, as in a randomised trial. Compare them directly with "
            "table.compare_averages_of (chapter 4).",
            "A column that matters was not measured. allowing_for= cannot balance it, and no method can. A check "
            "of how strong it would need to be (the E-value) is not in simplydata yet (this chapter).",
            "A column in allowing_for= was changed by the treatment, such as earnings after the training began. "
            "Leave it out: it can bias the effect (this chapter, third entry).",
            "The balance table still shows columns more than 0.1 apart. Do not report the effect yet. Try "
            "test_method=\"matching\" with match_within= (this chapter), or a model with table.explain (chapter "
            "8).",
            "A few rows get very large weights. Look at the overlap line first. simplydata cannot trim or "
            "stabilise the weights yet; match_within= in matching leaves out rows with no close partner (this "
            "chapter).",
        ),
        code=("help:table.compare_balanced_groups_of",),
        reading=(
            "The table is made up. 185 men took a job training and 429 did not. Its description says the "
            "training adds 1800 dollars to the 1978 earnings. The first lines say which columns were made alike, "
            "and how the scores were found. The overlap line says that 33 trained men and 70 others have no one "
            "like them in the other group. The balance table matters most. Earnings in 1974 had a standardised "
            "difference of -0.890 before weighting, and 0.027 after. But age went from -0.232 to 0.228. It "
            "changed side and stayed apart. Seven of the nine rows are still more than 0.1 apart. Four men have "
            "weights above 20, the largest 177. So the answer rests on a few men. The effect is 1347 dollars, "
            "with a 95 % interval from -937 to 3631. Say the training truly made no difference. Then a gap this "
            "big or bigger would turn up in about 25 of 100 studies like this one (p = 0.248). The data cannot "
            "tell. The groups are not yet alike, so this effect should not be reported as it is. In a report, "
            "write it like this. \"After weighting on the propensity score, seven of nine columns stayed "
            "over 0.1 apart (largest standardised difference 0.252), so no effect is reported.\""
        ),
        references=("hernan2020", "rosenbaum1983", "austin2015iptw", "cole2008"),
        terms=("counterfactual", "propensity score", "weighting by the propensity score",
               "effect for everyone",
               "standardised difference", "balance table", "overlap of the groups"),
        further=(
            "On hot days people buy more ice cream. On hot days more people swim, and so more people drown. So "
            "ice cream sales and drownings rise together. Yet ice cream does not cause drowning. The heat drives "
            "both.",
            "Something that drives both sides is a confounder. It makes two things go together when one does not "
            "cause the other. So a link alone is no proof of a cause.",
            "Think of one man who took a job training. To see what it did for him, you would need two lives. In "
            "one he takes it, and in the other he does not. We only ever see one of them. The life we do not see "
            "is the counterfactual.",
            "A randomised trial gets round this. A coin says who is trained. Then the two groups are alike on the "
            "whole, even in things no one wrote down. A gap in pay must then come from the training or from "
            "chance.",
            "Without a coin, people choose. Weighting makes the groups alike again, but only in the columns you "
            "have. Nothing can balance a column you do not have.",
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
            "each trained man, it finds the untrained man whose propensity score is closest. The two form a pair. "
            "Each untrained man is used once at most. Men left without a pair are not used. This is matching on "
            "the propensity score. test_method=\"matching\" gives one partner each, as R MatchIt does by default. "
            "The pairs are built around one group, so the answer is about that group only. effect_for= names it. "
            "With effect_for=1, the answer is the effect among the treated: here, the trained men. Textbooks call "
            "it the ATT. It can differ from the effect for everyone, when the training helps some kinds of men "
            "more than others. The balance table then shows how alike the pairs are, column by column. Matching "
            "only helps if this table is good. The two men of a pair are alike, so the wobble treats each pair as "
            "a cluster. These are cluster-robust errors (chapter 8). match_within= sets a caliper: the largest gap "
            "allowed between partners, in standard deviations of the log odds of the score. match_within=0.2 is a "
            "common choice. Men with no partner that close are left out. Then the answer is about the matched men "
            "only, and the printout says how many were left out."
        ),
        use_when=(
            "You want the effect among one group, such as the people who were treated.",
            "The other group has many more rows than the group you match, so each row can find a close partner.",
            "You measured the columns that drive both who got the treatment and the outcome.",
        ),
        not_when=(
            "You want the effect for everyone. Use the default, test_method=\"weighting\" (this chapter).",
            "The other group is smaller than the group you match. Rows are then left without a partner. Use "
            "weighting with effect_for= instead (this chapter).",
            "The balance table still shows columns more than 0.1 apart. Try match_within=0.2 (this chapter), and "
            "say how many rows were left out.",
            "A column that matters was not measured. Matching cannot pair on it, since allowing_for= holds only "
            "measured columns (this chapter).",
            "Chance decided the groups. Compare them directly with table.compare_averages_of (chapter 4).",
        ),
        code=('underneath:table.compare_balanced_groups_of test_method="matching"',),
        reading=(
            "The table and the columns are those of the last entry. Each of the 185 trained men got one partner. "
            "So more than half of the 429 untrained men were not used. The differences before matching are not "
            "those of the last entry. Here each one is in standard deviations of the trained men only, as suits "
            "their effect. After matching, married is within 0.1. But eight rows are still more than 0.1 apart. "
            "Race black is 0.521 apart, and earnings in 1974 -0.282. The effect among the trained men is 1006 "
            "dollars, with a 95 % interval from 283 to 1728. Say the pairs truly did not differ. Then a gap this "
            "big or bigger would turn up in about 1 of 100 studies like this one (p = 0.007). Yet the training "
            "truly adds 1800 dollars, above the whole interval. The trained men still earned less before and had "
            "less schooling than their partners. That alone lowers their 1978 earnings, so it pulls the answer "
            "down. A small p-value does not make up for poor balance. In a report, write it like this. "
            "\"Nearest-neighbour matching left eight of nine columns more than 0.1 apart (largest standardised "
            "difference 0.521), so no effect is reported.\""
        ),
        references=("stuart2010", "austin2009", "austin2011", "ho2011"),
        terms=("matching on the propensity score", "effect among the treated", "caliper"),
        further=(
            "Think of a test of a new running shoe. Ten runners chose it, and many more did not. You could compare "
            "them all. But the ten may be younger and fitter.",
            "So find for each of the ten a runner who did not choose it but looks the same. Same age, same speed "
            "last year. Then compare each pair.",
            "The propensity score makes this easy. It boils many columns down to one number: how likely a person "
            "was to choose the shoe. Two people with the same score are alike in those columns on the whole. They "
            "need not match on each one.",
            "Runners who find no partner are left out. So the answer is about the runners who chose the shoe, and "
            "only those with a partner. Say this when you write it up.",
        ),
    ),
    # ---------------------------------------------------------------- how a cause works: mediation
    Entry(
        keys=("table.explain through=",),
        checklist=("AD07",),
        title="How a cause works: direct and indirect effects (mediation)",
        question="A job-search workshop lowered depression. How much of that came through the workers' "
                 "confidence in finding a job?",
        idea=(
            "Say a workshop lowers depression. It might work by raising the workers' confidence in finding a job. "
            "A column that carries an effect like this is a mediator. The indirect effect is the part that goes "
            "through the mediator. The direct effect is the rest. Together they make the total effect. "
            "table.explain with using= naming the treatment and through= naming the mediator splits them. It fits "
            "two models. The first explains the mediator from the treatment. The second explains the outcome from "
            "the treatment and the mediator. Then it simulates from both models 1000 times, with a fixed seed, as "
            "R mediation does. The share through the mediator is the indirect effect divided by the total. "
            "allowing_for= names columns, measured before the treatment, that may drive the mediator or the "
            "outcome. Do not just add the mediator to an ordinary model with using= (chapter 8). That takes the "
            "indirect part away and hides it. Worse, allowing for a column that both the treatment and the "
            "outcome change creates a false link. Such a column is a collider. The answer rests on strong "
            "assumptions. Nothing unmeasured may drive both the treatment and the mediator, the treatment and the "
            "outcome, or the mediator and the outcome. A randomised treatment guards against the first two. "
            "It does not guard against the third."
        ),
        use_when=(
            "You have a treatment with two values, an outcome, and a column the treatment may change on the way.",
            "The treatment came first, then the mediator, then the outcome.",
            "The treatment was randomised, or you measured what drives it.",
            "You measured what drives both the mediator and the outcome, and the treatment does not change it.",
        ),
        not_when=(
            "You only want to know whether the treatment works. Compare the groups with "
            "table.compare_averages_of (chapter 4).",
            "The treatment has more than two values. through= needs two in using=, so simplydata cannot split "
            "such an effect yet (this chapter).",
            "Something unmeasured may drive both the mediator and the outcome. through= cannot fix that, even "
            "after randomising the treatment. A check of how strong it would need to be is not in simplydata yet "
            "(this chapter).",
            "The mediator was measured at the same time as the outcome, so it may not come first. Describe the "
            "link with table.explain and using= instead (chapter 8).",
            "The rows come in groups, such as workers from the same office. through= treats rows as independent; "
            "use table.explain with grouped_by= for the total effect (chapter 12).",
        ),
        code=("underneath:table.explain through=",),
        reading=(
            "The table is made up, with 899 workers. Chance decided who was offered the workshop. Its description "
            "gives the effects built in. The workshop lowers depression by about 0.09 through confidence, and by "
            "0.04 directly. The first line names the treatment, the mediator and the columns allowed for. The "
            "indirect effect is -0.0942, with a 95 % interval from -0.131 to -0.0600. So part of the effect seems "
            "to go through confidence. The direct effect is -0.0215, from -0.101 to 0.0460. That interval holds "
            "0, so the data cannot tell whether the workshop also worked another way. The total effect is -0.116. "
            "The share through confidence is 0.826. Its interval runs up to 1.99. A share above 1 can happen when "
            "the direct effect points the other way. The next line gives the p-value. In none of the 1000 "
            "simulations did the indirect effect cross 0, so the p-value is below about 0.002. The last lines "
            "list the assumptions. A clear indirect effect shows the path only if they hold. Chance decided the "
            "workshop, not the confidence. In a report, write it like this. \"The workshop's total effect on "
            "depression was -0.116; -0.0942 (95 % interval -0.131 to -0.0600) went through job-search "
            "confidence.\""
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
        ),
    ),
]
