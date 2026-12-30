"""Chapter 10 of "Statistics with simplydata": other outcomes: yes or no, counts, shares and ordered groups.

One Entry per method (docs/stats_book/plan.py says what an entry holds). The code of each entry is taken by key from
an example that a test already runs; the text is written for this book (CC BY 4.0, docs/stats_book/LICENSE).
"""

from __future__ import annotations

from stats_book.plan import Entry

ENTRIES = [
    # ---------------------------------------------------------------- yes or no
    Entry(
        keys=('table.explain outcome="yes or no"',),
        checklist=("K01",),
        title="Yes or no from several columns: logistic regression",
        question="How do several columns change the chance of a yes, such as catching an infection?",
        idea=(
            "In the practice table \"clinic\", some of 200 patients caught an infection in hospital. Did ward B or a "
            "longer stay raise the chance? A straight line is a poor model here. It could give chances below 0 or "
            "above 1. Logistic regression works on the odds instead (chapter 6). It models the log of the odds as a "
            "straight line. Back on the everyday scale, each effect is an odds ratio. An odds ratio of 2 doubles "
            "the odds. Each effect holds the other columns fixed, as in chapter 8. This model is one of a family. "
            "Textbooks call them generalised linear models. Each has a link, the scale on which the line is "
            "straight, and a shape for the outcome. The printout also checks two dangers. With few yes or few no "
            "rows for each effect, the answers are unstable. A common rule asks for 10 or more per effect. It is a "
            "rough guide, not a law. The second danger is separation. A column then splits the yes and the no rows "
            "perfectly. The odds ratio "
            "grows without end, and the model cannot give it. Firth's penalised method gives a finite answer. "
            "simplydata does not have it yet. R's logistf package does."
        ),
        use_when=(
            "The outcome has two values, such as yes and no, or died and lived.",
            "You want the effect of several columns at once, each with the others held fixed.",
            "Each row is a different person or thing.",
            "There are at least about 10 rows of the rarer answer for each effect.",
        ),
        not_when=(
            "You want how many times as likely, not odds, and the yes answer is common. Use show=\"risk ratios\" "
            "(this chapter).",
            "Each case was matched to its own controls. Use matched_by= (this chapter).",
            "The rows come in groups, such as pupils in schools. Use grouped_by= (chapter 12).",
            "One column splits the yes and no rows perfectly. Merge groups or use fewer columns in using=; "
            "Firth's method is not in simplydata yet (this chapter).",
        ),
        code=('underneath:table.explain outcome="yes or no"',),
        reading=(
            "The model explains infection from ward and length of stay, on 200 rows. Patients in ward B had 5.80 "
            "times the odds of patients in ward A (95 % CI 1.81 to 18.6). If ward truly made no difference, a gap "
            "this big or bigger would turn up in about 3 studies of 1000 (p = 0.003). Each extra day in hospital "
            "multiplies the odds by 1.10 (95 % CI 1.03 to 1.18, p = 0.006). The interval for ward is wide, "
            "because few patients caught an infection. The residual deviance is 113 on 197 degrees of freedom. "
            "With one yes or no per row, this pair does not check the spread. "
            "With no columns it was 130. The drop gives a likelihood-ratio chi-square of 17.2 with 2 degrees of "
            "freedom (p = 0.0002). McFadden's pseudo R squared is 0.132, Nagelkerke's 0.172 and Tjur's 0.093. "
            "None of them is a share of the variation explained. No note appears, so there is no sign of separation. "
            "In a report, "
            "write it like this. \"Ward B had higher odds of infection than ward A, with stay held fixed (odds "
            "ratio 5.80, 95 % CI 1.81 to 18.6).\""
        ),
        references=("hosmer2013", "peduzzi1996", "albert1984", "heinze2002"),
        terms=("logistic regression", "generalised linear model", "link", "residual deviance", "separation",
               "Firth's method"),
        further=(
            "Some outcomes have only two answers. A patient catches an infection or does not. A seed grows or "
            "does not. You want to know what makes a yes more likely.",
            "Chances are awkward to model. They cannot go below 0 or above 1. A straight line through them would "
            "soon break those limits.",
            "Odds work better. A chance of 1 in 5 gives odds of 1 to 4. A chance of 4 in 5 gives odds of 4 to 1. "
            "Odds can grow as large as they like. Their log can also fall below 0, as far as it likes. So a "
            "straight line on the log odds never breaks a limit.",
            "The model reports each effect as an odds ratio. A ratio of 1 means no effect. A ratio of 3 means the "
            "odds are three times as high. A ratio below 1 means lower odds.",
            "Odds ratios are not risk ratios. When yes is rare, the two are close. When yes is common, the odds "
            "ratio lies further from 1. The next entry gives risk ratios.",
        ),
    ),
    Entry(
        keys=('table.explain show="risk ratios"', 'table.explain test_method="log-binomial"'),
        checklist=("K18",),
        title="How many times as likely: risk ratios from modified Poisson and log-binomial models",
        question="How many times as likely is a yes in one group, with other columns held fixed?",
        idea=(
            "An odds ratio is hard to explain. Most readers hear \"times as likely\". That is a risk ratio "
            "(chapter 6). The two agree only when yes is rare. When yes is common, the odds ratio lies further "
            "from 1. show=\"risk ratios\" gives risk ratios with other columns held fixed. Its usual method is "
            "modified Poisson regression. It fits a Poisson model to the 0 and 1 values. A Poisson model gives "
            "ratios, so its effects are risk ratios. Its wobble would be wrong for 0 and 1 values. So simplydata "
            "uses robust errors (chapter 8), which do not trust the Poisson shape. This method almost always works. "
            "test_method=\"log-binomial\" fits a binomial model with a log link instead. It gives risk ratios "
            "directly. But it often fails to fit when some chances come close to 1. simplydata then says so and "
            "points back to modified Poisson. A Poisson model can give chances above 1 for some rows. The ratios "
            "are still fine; do not use it to predict chances."
        ),
        use_when=(
            "The outcome is yes or no, and you want how many times as likely.",
            "Yes is common, say more than 1 row in 10, so odds and risks differ.",
            "The rows come from a cohort or a trial, where risks can be measured.",
        ),
        not_when=(
            "The study is a case-control study. Its risks cannot be measured; use odds ratios with "
            "outcome=\"yes or no\" (this chapter).",
            "You want the predicted chance of each row. Use outcome=\"yes or no\" and table.add_predicted_column "
            "(chapter 8).",
            "There is one group column and nothing to hold fixed. Use table.compare_risks (chapter 6).",
        ),
        code=('underneath:table.explain show="risk ratios"', 'underneath:table.explain test_method="log-binomial"'),
        reading=(
            "The first part uses the model of the entry before, with risk ratios. Patients in ward B were 4.63 "
            "times as likely to catch an infection (95 % CI 1.65 to 13.0). Say ward truly made "
            "no difference. Then a ratio this far from 1 would turn up in about 4 studies of 1000 (p = 0.004). The "
            "odds "
            "ratio was 5.80, further from 1, as expected. Each extra day in hospital multiplies the risk by 1.08 "
            "(95 % CI 1.03 to 1.15). The model as a whole gives a Wald chi-square of 19.1 with 2 degrees of "
            "freedom (p < 0.0001). There is no AIC, because the Poisson model is only a tool for the ratios. The "
            "second part "
            "fits a log-binomial model of passing from breakfast, on the 180 pupils of \"school\". Pupils who ate "
            "breakfast were 1.20 times as likely to pass (95 % CI 0.831 to 1.73). A ratio this far from 1 would "
            "turn up in about 33 studies of 100 (p = 0.332). So there is no clear sign of a difference. The pupils "
            "come from 12 schools; with real data like these, use grouped_by= (chapter 12). In a report, write it "
            "like this. \"Infection was 4.63 times as likely in ward B as in ward A (risk ratio, 95 % CI 1.65 to "
            "13.0).\""
        ),
        references=("zou2004", "mcnutt2003", "zhang1998"),
        terms=("modified Poisson regression", "log-binomial model"),
        further=(
            "Think of 100 patients in each of two wards. In one ward, 10 fall ill. In the other, 40 fall ill. The "
            "risk is four times as high in the second ward. That is the risk ratio.",
            "The odds tell the same story in another way. In the first ward, 10 fall ill for every 90 who stay "
            "well. In the second, 40 fall ill for every 60. The odds ratio is six, not four.",
            "So the two ratios differ when illness is common. When it is rare, they are almost the same. People "
            "read both as times as likely. Only the risk ratio means that.",
            "A risk ratio needs a study that follows people forward, such as a trial. Then the share who fall ill "
            "in each group is known. A survey at one moment gives a similar ratio of shares.",
        ),
    ),
    Entry(
        keys=('table.explain link="cauchit"', 'table.explain link="log-log"',
              'table.explain robust_errors= with link="cauchit"'),
        checklist=("K14",),
        title="Other scales for a yes or no: probit, complementary log-log, cauchit and log-log links",
        question="Does another curve from 0 to 1 fit my yes or no outcome better than the logistic one?",
        idea=(
            "A model for yes or no draws an S-shaped curve of the chance against a column. The link sets the shape "
            "of that S. The logit link gives the usual S, the same at both ends. Other links give other shapes. "
            "link=\"probit\" uses the bell curve. Its S is almost the same as the logistic one. Some fields, such "
            "as toxicology, report it by habit. link=\"cloglog\", complementary log-log, gives an S that rises "
            "slowly and then fast towards 1. link=\"log-log\" is its mirror image: fast at first, then slow. "
            "link=\"cauchit\" has long tails. A surprising yes or no, far out on a column, then pulls the curve less. "
            "The effects "
            "are no longer odds ratios. They are steps on the scale of the link, which few readers know. So choose "
            "another link only for a reason. Theory may call for it, or the fit may be clearly better. Compare the "
            "fits by AIC, on the same rows. A small AIC difference is no reason to switch."
        ),
        use_when=(
            "The outcome is yes or no.",
            "Theory or your field calls for another link, such as probit in dose-response work.",
            "You want to check that the answer does not hang on the logistic shape.",
        ),
        not_when=(
            "You want effects that readers can follow. Keep the logistic link of outcome=\"yes or no\" (this "
            "chapter).",
            "You want risk ratios. Use show=\"risk ratios\" (this chapter).",
            "The chance follows a dose and you want an ED50, the dose that gives half the full effect. Use "
            "table.fit_dose_response (chapter 7).",
        ),
        code=('underneath:table.explain link="cauchit"', 'underneath:table.explain link="log-log"',
              'underneath:table.explain robust_errors= with link="cauchit"'),
        reading=(
            "The first model is the usual logistic one, for comparison. Its AIC is 204. The next two explain "
            "passing from hours with other links, on the 180 pupils of \"school\". With the cauchit link, each "
            "extra hour raises the cauchit of the chance by 0.523 (95 % CI 0.273 to 0.774). With the log-log "
            "link, each extra hour raises the log-log of the chance by 0.329 (95 % CI 0.219 to 0.439). In both, "
            "more hours go with passing more often. If hours truly made no difference, this would turn up in fewer "
            "than 1 study in 10,000 (p < 0.0001). The sizes cannot be compared with each other. Each is on its own "
            "scale. The fits can be compared. The cauchit model has AIC 204 and the log-log model 205. That is no "
            "better than the logistic model. So keep the logistic link, whose odds ratios readers know. The last "
            "model adds robust_errors=True (chapter 8). The effect stays 0.523. Its interval widens a little, to "
            "0.268 to 0.779. These errors are statsmodels' own; R's sandwich package gives slightly different ones "
            "for this link. The pupils come from 12 schools; with real data like these, use grouped_by= (chapter "
            "12). In a report, write it like this. \"The cauchit and log-log links fitted no better than the "
            "logistic link (AIC 204, 205 and 204).\""
        ),
        references=("mccullagh1989", "sm_link_cauchy", "sm_link_loglog", "koenker2009"),
        terms=("probit link", "complementary log-log link", "log-log link", "cauchit link"),
        further=(
            "Picture the chance of passing as hours of study go up. With few hours it is near 0. With many hours "
            "it is near 1. In between it climbs. The curve looks like a stretched letter S.",
            "Not every S is the same. One may climb slowly at first and then fast. Another may climb fast at "
            "first and then slowly. One may have long flat ends.",
            "The link chooses which S the model draws. The usual choice is the logistic S, which is even at both "
            "ends. It gives odds ratios, which many readers know.",
            "Other links are useful when you have a reason. Then compare how well each fits. If they fit about "
            "equally well, stay with the usual one.",
        ),
    ),
    Entry(
        keys=("table.explain matched_by=",),
        checklist=("K16",),
        title="Cases matched to their own controls: conditional logistic regression",
        question="In a matched case-control study, does a column go with being a case?",
        idea=(
            "In a case-control study, people with a disease are the cases. People without it are the controls. "
            "Often each case gets a control of the same age and sex. These are matched sets. The match means the "
            "groups are alike in age and sex by design. Ordinary logistic regression would ignore the sets. "
            "matched_by= fits conditional logistic regression instead. It compares each case only with its own "
            "controls. The level of each set drops out. A pair in which both smoke, or neither does, then adds "
            "nothing. Only sets where case and control differ carry the answer. So a study can be large and still "
            "have little information. The answer is an odds ratio. Risks cannot be measured in a case-control "
            "study, because the researcher chose how many cases to take. A column that is the same within every "
            "set, such as the matched age, cannot be estimated. The method handles sets of any size. The order of "
            "the rows within a set does not matter."
        ),
        use_when=(
            "Each case was matched to one or more controls, by design.",
            "A column holds the name or number of each matched set.",
            "The outcome is case or control, as yes or no.",
        ),
        not_when=(
            "The cases and controls were not matched. Use outcome=\"yes or no\" with the matching columns in using= "
            "(this chapter).",
            "The outcome is a count in each set, such as deaths. Use matched_by= with outcome=\"counts\" (this "
            "chapter).",
            "The same people were measured again and again. Use grouped_by= (chapter 12).",
        ),
        code=("underneath:table.explain matched_by=",),
        reading=(
            "The code types a small made-up table of 8 pairs, each a case and its control. The model explains being "
            "a case "
            "from smoking, within the 8 matched sets. Smoking goes with 4.00 times the odds of being a case (95 % "
            "CI 0.447 to 35.8). If smoking truly made no difference, a ratio this far from 1 would turn up in "
            "about 1 in 5 studies (p = 0.215). So there is no clear sign that smoking goes with being a case. The "
            "interval is very wide. Only pairs where case and control differ in smoking count, and only 5 of the 8 "
            "do. The model as a "
            "whole gives a likelihood-ratio chi-square of 1.93 (p = 0.165). The note warns of too few rows for the "
            "effect. In a report, write it like this. \"In 8 matched pairs, smoking was not clearly linked with "
            "being a case (conditional odds ratio 4.00, 95 % CI 0.447 to 35.8).\""
        ),
        references=("breslow1980", "gail1981"),
        terms=("case-control study", "matched set", "conditional logistic regression"),
        further=(
            "Suppose a rare illness strikes 50 people. Waiting for more cases would take years. Instead, you find "
            "the 50 cases. For each one, you find a healthy person of the same age and sex. You then ask both "
            "about their past, such as smoking.",
            "Each case and its healthy partner form a pair. Within a pair, age and sex are the same. So any gap "
            "in smoking within a pair cannot come from age or sex.",
            "The model looks only inside the pairs. A pair where both smoke tells nothing. A pair where only the "
            "case smokes points one way. A pair where only the healthy partner smokes points the other way.",
            "The answer is an odds ratio. You chose how many cases to study. So the share of people who fall ill "
            "cannot be read from the data.",
        ),
    ),
    Entry(
        keys=('table.explain outcome="yes or no (overdispersed)"',),
        checklist=("K06", "K07"),
        title="A number of yes out of a number of tries: binomial and quasi-binomial models",
        question="How do columns change the share of yes, when each row holds a count of yes out of several tries?",
        idea=(
            "In the practice table \"toxicity\", each dish holds 20 seedlings. Each row says how many of them died. "
            "So each row is not one yes or no, but a count of yes out of tries. out_of= names the column of tries. "
            "outcome=\"yes or no\" with out_of= fits the binomial model. It is logistic regression, with each "
            "seedling as one try. The model expects a certain spread of the counts. If the seedlings of one dish "
            "share their fate, the counts spread more. A dish may get a little more chemical, or a weaker batch of "
            "seeds. Extra spread like this is overdispersion. The model then trusts the data too much. Its "
            "intervals are too narrow. simplydata checks the residual deviance. If it is more than 1.5 times its "
            "degrees of freedom, a note says so. outcome=\"yes or no (overdispersed)\" then fits the quasi-binomial "
            "model. It keeps the same odds ratios. It widens each wobble by the extra spread it measures. Extra "
            "spread can also mean the model has the wrong form, such as a missed curve."
        ),
        use_when=(
            "Each row holds a count of yes out of a known number of tries.",
            "You want odds ratios for the share of yes.",
            "For the quasi-binomial model: the binomial model's note says the counts vary more than it allows.",
        ),
        not_when=(
            "Each row is one person with a yes or no answer. Use outcome=\"yes or no\" without out_of= (this "
            "chapter).",
            "The share was measured, not counted, such as the share of ground covered. Use outcome=\"shares\" "
            "(this chapter).",
            "You want the dose that kills half. Use table.fit_dose_response (chapter 7).",
            "You want to compare models by AIC. The quasi-binomial model has none; use the binomial model and "
            "table.compare_models (chapter 9).",
        ),
        code=('underneath:table.explain outcome="yes or no (overdispersed)"',),
        reading=(
            "Both models explain the dead seedlings in each dish from concentration and chemical, on 48 dishes. "
            "In the binomial model, each extra milligram per litre multiplies the odds of death by 1.24 (95 % CI "
            "1.21 to 1.28). Chemical B has 0.198 times the odds of chemical A (95 % CI 0.128 to 0.306). The "
            "residual deviance is 136 on 45 degrees of freedom. The note gives the ratio as 3.02, so the counts "
            "spread more than the binomial allows. The quasi-binomial model keeps the same odds ratios. It "
            "measures a dispersion of 3.16, close to the note's 3.02 but worked out another way. It widens "
            "every interval. For concentration the interval is now 1.18 "
            "to 1.31. For chemical B it is 0.0913 to 0.429 (p = 0.0002). The conclusions stand, with honest "
            "intervals. A straight line on the odds scale may also miss the curve of a dose-response. So the "
            "extra spread may partly be a wrong form. In a report, write it like this. \"Chemical B gave lower "
            "odds of death than chemical A (odds ratio 0.198, 95 % CI 0.0913 to 0.429, quasi-binomial).\""
        ),
        references=("wedderburn1974", "mccullagh1989"),
        terms=("binomial model", "overdispersion", "quasi-binomial model", "dispersion"),
        further=(
            "Flip a fair coin 20 times. You expect about 10 heads. You might get 8 or 13, but rarely 2 or 19. Luck "
            "alone gives a certain spread.",
            "Seedlings in a dish are like the flips. If each seedling dies by its own luck, the dead counts spread "
            "like coin flips.",
            "But the seedlings of one dish share a lot. They share the same water, the same light and the same "
            "batch. If one dish is a little harsher, many of its seedlings die together. Then the counts spread "
            "more than coin flips would.",
            "A model that expects coin-flip spread is then too sure of itself. The fix keeps its answers but "
            "widens their intervals by the extra spread.",
        ),
    ),
    # ---------------------------------------------------------------- counts
    Entry(
        keys=('table.explain outcome="counts"',),
        checklist=("K02", "K05", "D15"),
        title="Counts and rates: Poisson regression with person-time",
        question="How do several columns change a count, or a rate per unit of time?",
        idea=(
            "The practice table \"deaths_by_age\" counts deaths in 4 counties and 6 age bands. Each cell also holds "
            "its person-years: the number of people times the years they were watched. A county with more people "
            "has more deaths for that reason alone. So the fair measure is a rate: deaths per person-year. "
            "outcome=\"counts\" fits Poisson regression. It models the log of the expected count as a straight "
            "line, so each effect is a rate ratio. time= names the person-time. The model then compares rates, "
            "not raw counts. Textbooks call this an offset. The same works for any exposure, such as area or "
            "sequencing depth. A Poisson model expects the spread of the counts to equal their average. The "
            "printout checks this: a residual deviance much above its degrees of freedom gets a note. A Poisson "
            "model of the counts in a cross table is also called a log-linear model. simplydata fits such models "
            "through outcome=\"counts\". It has no word of its own for them."
        ),
        use_when=(
            "The outcome is a count: 0, 1, 2 and so on.",
            "You want rate ratios, with other columns held fixed.",
            "Rows differ in time watched, people at risk or area; name that column in time=.",
            "The counts do not vary much more than their average.",
        ),
        not_when=(
            "The counts vary much more than the model allows; the printout then says so. Use outcome=\"counts "
            "that vary a lot\" (this chapter).",
            "There is one group column and nothing to hold fixed. Use table.compare_rates (chapter 6).",
            "You want rates fair across ages, from a standard population. Use table.find_rate_of with "
            "standard_population= (chapter 6).",
            "The same places or people are counted again and again. Use grouped_by= (chapter 12).",
        ),
        code=('underneath:table.explain outcome="counts"',),
        reading=(
            "The model explains deaths from age band and county, with person-years as the time, on 24 rows. Each "
            "age band is compared with the youngest. People aged 20-39 die at 4.07 times the rate (95 % CI 2.46 to "
            "6.74). For 80 and over, the rate is 401 times as high (95 % CI 251 to 639). Northvale has 1.21 times "
            "the death rate of Eastmere, with age held fixed (95 % CI 1.09 to 1.35, p = 0.0004). Southby has 1.00 "
            "times the rate. A ratio this far from 1 would turn up in about 94 studies of 100 (p = 0.944). So there "
            "is no clear sign that Southby differs. The likelihood-ratio test of county as a whole gives "
            "chi-square = 13.8 with 3 degrees of freedom (p = 0.003). The residual deviance is 13.4 on 15 degrees "
            "of freedom, so there is no sign of extra spread. In a report, write it like this. "
            "\"With age held fixed, Northvale's death rate was 1.21 times Eastmere's (95 % CI 1.09 to 1.35).\""
        ),
        references=("mccullagh1989", "ohara2010"),
        terms=("Poisson regression", "offset", "log-linear model"),
        further=(
            "Some outcomes are counts. How many deaths in a town? How many fish in a net? How many visits to a "
            "doctor? A count is a whole number, 0 or more.",
            "A big town has more deaths than a small one, just because more people live there. That says nothing "
            "about danger. A fair comparison divides the deaths by the people and the years they were watched. "
            "That gives a rate.",
            "The model does this for you. You give it the counts and the time. It works out how the rate changes "
            "with each column.",
            "The answer is a rate ratio. A ratio of 2 means twice the rate. A ratio of 1 means the same rate.",
        ),
    ),
    Entry(
        keys=('table.explain outcome="counts (overdispersed)"', 'table.explain outcome="counts that vary a lot"'),
        checklist=("K03", "K04", "O16"),
        title="Counts that vary more than Poisson allows: quasi-Poisson and negative binomial models",
        question="My counts vary far more than their average; how do I get honest intervals?",
        idea=(
            "A Poisson model expects the spread of the counts to match their average. Real counts often spread "
            "much more. Genes, animals and hospital visits come in clumps. This is overdispersion again. A plain "
            "Poisson model then gives intervals that are far too narrow. The printout checks for it: a residual "
            "deviance above 1.5 times its degrees of freedom gets a note. The note never switches the model for "
            "you. Two models allow for extra spread. outcome=\"counts (overdispersed)\" fits quasi-Poisson. It keeps "
            "the Poisson effects and widens each wobble by the measured dispersion. It has no AIC. "
            "outcome=\"counts that vary a lot\" fits negative binomial regression. It adds one number, theta, for "
            "the extra spread. A small theta means much extra spread. Its effects can differ from the Poisson ones, "
            "because it weights the rows in another way. Quasi-Poisson lets the spread grow in step with the "
            "average. The negative binomial lets it grow faster. Both are sound; choose one before you look at the "
            "p-values. The same check exists for yes counts out of tries."
        ),
        use_when=(
            "The outcome is a count, and the Poisson model's note says the counts vary more than it allows.",
            "You want rate ratios with intervals you can trust.",
            "For the negative binomial: you want an AIC, to compare models.",
        ),
        not_when=(
            "The counts vary as a Poisson model expects. Use outcome=\"counts\" (this chapter).",
            "The extra spread comes from places where a count could never happen. Use outcome=\"counts with "
            "many zeros that vary a lot\" (this chapter).",
            "The extra spread comes from rows in groups, such as samples from the same site over time. Use "
            "grouped_by= (chapter 12).",
        ),
        code=('underneath:table.explain outcome="counts (overdispersed)"',
              'underneath:table.explain outcome="counts that vary a lot"'),
        reading=(
            "Each model explains the blaTEM reads of 24 samples from their site. The gene blaTEM lets bacteria "
            "resist penicillin-type antibiotics. The reads of each sample, in millions, go in time=, as the "
            "exposure. The Poisson model comes first. It finds hospital effluent at 18.0 times the rate of fjord "
            "sediment (95 % CI 17.1 to 19.0). But its residual deviance is 17550 on 20 degrees of freedom. The "
            "note gives a ratio of 877, so these intervals are far too narrow. The quasi-Poisson model keeps the "
            "ratios and measures a dispersion of 917. The interval for hospital effluent widens to 3.91 to 83.3. "
            "The harbour now gives p = 0.552, so there is no clear sign it differs from the sediment. Its test of "
            "site as a whole is R's drop-one F test. The negative binomial model gives theta = 2.82. It finds "
            "hospital effluent at 14.2 times the rate (95 % CI 7.20 to 27.9) and the treatment plant at 13.0 "
            "times. For the harbour, there is no clear sign of a difference (p = 0.615). These two models warn "
            "that 24 rows are few for 3 effects. The Poisson model gave no such warning: it draws its information "
            "from the counts. In a report, write it "
            "like this. \"Hospital effluent had 14.2 times the blaTEM rate of fjord sediment (95 % CI 7.20 to "
            "27.9; negative binomial).\""
        ),
        references=("wedderburn1974", "verhoef2007", "venables2002"),
        terms=("quasi-Poisson model", "negative binomial regression", "theta"),
        further=(
            "Count fish in ten nets cast in one lake. If fish swim alone and at random, most nets hold a similar "
            "number. The spread of the counts is about the same size as their average.",
            "But fish swim in schools. One net catches a whole school, the next catches none. Now the counts "
            "spread far more than their average.",
            "A model that expects fish to swim alone is then much too sure. It sees a big difference where luck "
            "alone could give one.",
            "The two fixes both admit the extra spread. One widens the intervals by a measured amount. The other "
            "builds the clumping into the model itself. Both give more honest answers than the plain model.",
        ),
    ),
    Entry(
        keys=('table.explain outcome="counts with any spread"',
              'table.explain outcome="counts with many zeros and any spread"', "table.explain spread_power="),
        checklist=(),
        title="Counts that may vary less or more: generalised Poisson regression",
        question="My counts may vary less than Poisson allows, or more; which model takes both?",
        idea=(
            "The negative binomial model allows only more spread than Poisson. Some counts spread less. Eggs laid "
            "in a nest, or visits booked at fixed times, can be very even. outcome=\"counts with any spread\" fits "
            "generalised Poisson regression. It adds one number, alpha. Alpha below 0 means less spread than "
            "Poisson. Alpha above 0 means more. At 0 the model is plain Poisson. Alpha can go only a little below 0, "
            "so strongly even counts need another model. The printout gives alpha with its interval. If a narrow "
            "interval holds 0, there is no clear sign of more or less spread. Then a plain Poisson model will do. "
            "spread_power=1 fits a negative binomial whose spread grows in step with the average, as here. It "
            "allows only more spread. outcome=\"counts with many zeros and any spread\" adds a part for extra zeros, "
            "as the "
            "next entry explains. zero_part_using= gives that part its own columns. Generalised Poisson is less "
            "common than the negative binomial. Its effects are still rate ratios. Report which model you used, "
            "and why."
        ),
        use_when=(
            "The outcome is a count, and it may vary less than Poisson allows.",
            "You want one model that allows less or more spread.",
            "With extra zeros: many rows are 0 because the event could not happen there.",
        ),
        not_when=(
            "The counts clearly vary more than Poisson allows. The negative binomial is better known; use "
            "outcome=\"counts that vary a lot\" (this chapter).",
            "The counts vary as Poisson allows. Use outcome=\"counts\" (this chapter).",
            "Every count is above 0 by design. Use outcome=\"counts above zero\" (this chapter).",
        ),
        code=('underneath:table.explain outcome="counts with any spread"',
              'underneath:table.explain outcome="counts with many zeros and any spread"',
              "underneath:table.explain spread_power="),
        reading=(
            "The first model explains days absent from hours of study, on 180 pupils. Each extra hour multiplies "
            "the expected days absent by 0.861 (95 % CI 0.828 to 0.896). Alpha is 0.00445, with an interval from "
            "-0.0993 to 0.108. The interval holds 0, so there is no clear sign of more or less spread. A plain "
            "Poisson model would do here. The pupils come from 12 schools; with real data like these, use "
            "grouped_by= (chapter 12). The second model explains thistles from nettles in 30 plots. Six plots have "
            "no thistle. Each extra nettle multiplies the expected thistles by 1.06 (95 % CI 1.03 to 1.10, p = "
            "0.0001). The zero part uses moss. Each extra unit of moss multiplies the odds of an extra zero by "
            "1.02. A ratio this far from 1 would turn up in about 80 studies of 100 (p = 0.799). Alpha is 1.34 "
            "(95 % CI 0.331 to 2.35), so these counts vary more than Poisson allows. The last model fits days "
            "absent again, with spread_power=1. It gives the same 0.861 and the same AIC, 694. Its alpha, 0.00891, "
            "is close to 0. In a report, write it like this. \"Thistle counts rose with nettle counts (rate ratio "
            "1.06 per nettle, 95 % CI 1.03 to 1.10; zero-inflated generalised Poisson regression).\""
        ),
        references=("consul1973", "consul1992", "famoye1993", "famoye2006"),
        terms=("generalised Poisson regression", "alpha"),
        further=(
            "Most counts are messy. They spread at least as much as pure luck would make them. But some counts are "
            "tidier than luck.",
            "Think of a bus that comes every ten minutes. Count the buses in each hour. You get six nearly every "
            "time. The counts hardly spread at all.",
            "A model for counts must know how much they spread. If it expects too much spread, its intervals are "
            "too wide. If it expects too little, they are too narrow.",
            "This model measures the spread from the data, whichever way it goes. Then it uses that spread for its "
            "intervals.",
        ),
    ),
    Entry(
        keys=('table.explain outcome="counts with many zeros that vary a lot"', "table.explain zero_part_using="),
        checklist=("K10",),
        title="Counts with extra zeros: zero-inflated Poisson and negative binomial models",
        question="Many of my counts are 0; are some places simply without any chance of a count?",
        idea=(
            "Thistles are missing from some plots of the practice table \"meadow\". A 0 can arise in two ways. A "
            "plot may suit thistles, but by luck none grew there this year. Or a plot may never have thistles at "
            "all, because they cannot grow there. Those are extra zeros. A zero-inflated model has two parts. The "
            "count part says how many thistles grow where they can. It gives rate ratios. The zero part says how "
            "likely a plot is to be one of the extra zeros. It gives odds ratios for being an extra zero. outcome="
            "\"counts with many zeros\" uses a Poisson count part. outcome=\"counts with many zeros that vary a "
            "lot\" uses a negative binomial one. Without zero_part_using=, both parts use the columns of using=. "
            "zero_part_using= gives the zero part its own columns. Many zeros alone do not prove extra zeros. A "
            "negative binomial model with a low average also gives many zeros. Use this model when it makes sense "
            "that some rows could never have a count."
        ),
        use_when=(
            "The outcome is a count with more zeros than a count model expects.",
            "Some rows could never have a count, such as plots where a plant cannot grow.",
            "You want separate answers for whether a count can happen and for how many.",
        ),
        not_when=(
            "Every zero means the same thing: nothing happened. Whether a count starts and how big it gets are "
            "separate steps. Use outcome=\"counts in two steps\" (this chapter).",
            "The zeros fit a plain count model. Use outcome=\"counts that vary a lot\" (this chapter).",
            "The counts may also vary less than Poisson allows. Use outcome=\"counts with many zeros and any "
            "spread\" (this chapter).",
        ),
        code=('underneath:table.explain outcome="counts with many zeros that vary a lot"',
              "underneath:table.explain zero_part_using="),
        reading=(
            "The first model explains thistles from grazing and nettles, in 30 plots, with a negative binomial "
            "count part. Where thistles can grow, grazed plots have 0.195 times the expected thistles of plots "
            "left alone (95 % CI 0.105 to 0.363). Suppose grazing truly made no difference. Then a ratio this far "
            "from 1 "
            "would turn up in fewer than 1 study in 10,000 (p < 0.0001). Nettles show no clear sign of an effect "
            "(p = 0.472). In the zero part, grazed plots have 4.68 times the odds of being an extra zero. The "
            "interval runs from 0.135 to 162, so the data say almost nothing about it. Theta is 9.29, fairly large, "
            "so the "
            "extra spread is modest. The second "
            "model uses a Poisson count part, and only grazing in the zero part. Its count part gives 0.207 for "
            "grazing (95 % CI 0.127 to 0.337). Only 30 plots support all these effects. In a report, write it like "
            "this. \"Where thistles grew, grazed plots had fewer of them (rate ratio 0.195, 95 % CI 0.105 to 0.363; "
            "zero-inflated negative binomial model).\""
        ),
        references=("lambert1992", "zeileis2008"),
        terms=("zero-inflated model", "extra zero", "zero part", "count part"),
        further=(
            "Count the frogs in 30 ponds. Many ponds have none. Why?",
            "Some ponds are fine for frogs, but no frog happened to be there on the day. Others are dry in summer, "
            "and a frog could never live there.",
            "Both kinds of pond show 0. But they mean different things. A model with two parts keeps them apart. "
            "One part asks which ponds can hold frogs at all. The other asks how many frogs live in the ponds that "
            "can.",
            "Each part can depend on its own columns. Water depth may decide whether frogs can live there. Food may "
            "decide how many do.",
        ),
    ),
    Entry(
        keys=('table.explain outcome="counts in two steps"',),
        checklist=("K11",),
        title="Counts in two steps: hurdle models",
        question="Does a column change whether a count happens at all, and how big it is once it happens?",
        idea=(
            "Some counts come in two steps. First, does anything happen at all? Then, if it does, how much? A "
            "patient first decides to see a doctor. After that, the doctor decides how many visits follow. A hurdle "
            "model fits the two steps apart. The first step is a logistic model for 0 against more than 0. It gives "
            "odds ratios for a count above 0. The second step models the counts above 0 alone. It is a count model "
            "with 0 left out, as in the next entry. It gives rate ratios. They are about the count as if 0 could "
            "happen, not about the average of the counts above 0. Here every 0 "
            "comes from the first step. That is the difference "
            "from a zero-inflated model, where a 0 can come from either part. outcome=\"counts in two steps\" uses "
            "a Poisson second step. \"counts in two steps that vary a lot\" uses a negative binomial one. "
            "zero_part_using= gives the first step its own columns. A column can matter in one step and not the "
            "other."
        ),
        use_when=(
            "The count can be 0, and a 0 means one thing only: nothing happened.",
            "Whether something happens and how much may have different causes.",
            "There are enough zeros and enough counts above 0 to fit both steps.",
        ),
        not_when=(
            "Some zeros come from places where a count could never happen. Use outcome=\"counts with many zeros\" "
            "(this "
            "chapter).",
            "Every count is above 0 by design. Use outcome=\"counts above zero\" (this chapter).",
            "The zeros fit a plain count model. Use outcome=\"counts\" (this chapter).",
        ),
        code=('underneath:table.explain outcome="counts in two steps"',),
        reading=(
            "The model explains thistles from grazing and nettles, in 30 plots, in two steps. The first step asks "
            "whether a plot has any thistle. Grazed plots have 0.116 times the odds of a count above 0 (95 % CI "
            "0.00508 to 2.65). A ratio this far from 1 would turn up in about 18 studies of 100 (p = 0.177). So "
            "the data cannot tell whether grazing changes whether thistles appear. Only 6 plots have no thistle, so "
            "this step has little to go on. The second step uses the plots with thistles. As if 0 could happen, "
            "grazed plots have 0.206 times the expected thistles (95 % CI 0.127 to 0.336, p < 0.0001). The plots "
            "with thistles average 2.70 when grazed and 13.6 when not, nearly the same ratio. With counts close to "
            "0, the two can lie far apart. Nettles show no clear "
            "sign of an effect in either step. So grazed plots clearly had fewer thistles. Whether they also more "
            "often had none, these 30 plots cannot say. In a report, write it like this. \"Grazed plots had fewer "
            "thistles (rate ratio 0.206, 95 % CI 0.127 to 0.336; count part of a hurdle model, as if 0 could "
            "happen).\""
        ),
        references=("mullahy1986", "zeileis2008"),
        terms=("hurdle model",),
        further=(
            "Think of how often people go to the doctor in a year. Many go zero times. Those who go once often go "
            "again.",
            "Two separate choices are at work. First, a person chooses to go at all. Then, once in the system, "
            "the doctor sets the follow-up visits.",
            "A hurdle model copies this. It first asks who clears the hurdle of a first visit. Then it asks how "
            "many visits those people make.",
            "The two answers can differ. Living far away may stop people from going at all. It may not change how "
            "many visits follow once they go.",
        ),
    ),
    Entry(
        keys=('table.explain outcome="counts above zero"', 'table.explain outcome="counts above zero that vary a lot"'),
        checklist=(),
        title="Counts that cannot be zero: zero-truncated models",
        question="Every row has a count of at least 1 by design; how do I model those counts?",
        idea=(
            "In the practice table \"fruit\", each row is one sale. A sale holds at least one piece of fruit. So "
            "a count of 0 cannot appear. A Poisson model would expect some zeros. Without them, its average can be "
            "pushed up and its effects can be off. A zero-truncated model knows that 0 cannot appear. It models the "
            "counts behind the rows as if 0 could happen, and then leaves 0 out. Its effects are rate ratios of "
            "those counts behind. outcome=\"counts above zero\" uses a Poisson shape. outcome=\"counts above zero "
            "that vary a lot\" uses a negative binomial one. Its extra spread is printed as alpha, which is 1 divided "
            "by theta. The same applies to "
            "the number of days in hospital, or the size of a group seen. In each case, the row exists only "
            "because the count is at least 1. Do not use it when zeros could appear but did not by chance."
        ),
        use_when=(
            "Each row exists only because its count is at least 1, such as items in a sale.",
            "You want rate ratios for the counts behind the rows.",
            "With \"that vary a lot\": the counts vary more than Poisson allows.",
        ),
        not_when=(
            "Zeros could appear but happen to be rare. Use outcome=\"counts\" (this chapter).",
            "Zeros appear, and a 0 means nothing happened. Use outcome=\"counts in two steps\" (this chapter).",
            "The rows come in groups, such as sales of the same fruit. Use grouped_by= (chapter 12).",
        ),
        code=('underneath:table.explain outcome="counts above zero"',
              'underneath:table.explain outcome="counts above zero that vary a lot"'),
        reading=(
            "Both models explain the pieces of fruit in each sale from the price, on 33 sales. The Poisson model "
            "says each extra unit of price multiplies the expected count by 1.48 (95 % CI 0.956 to 2.28). A gap "
            "this big or bigger would turn up in about 8 studies of 100 (p = 0.079). The negative binomial model "
            "gives 1.54 (95 % CI 0.522 to 4.56, p = 0.432). Its alpha is 0.189. Its AIC is 258, against 345 for "
            "the Poisson model. So the counts vary more than Poisson allows, and the negative binomial model "
            "fits much better. Its wider interval is the honest one. There is no clear sign that price goes "
            "with the size of a sale. Each sale here holds several pieces, far from 0. So leaving 0 out changes "
            "little; a plain Poisson model gives almost the same 1.48. The correction matters when many counts are "
            "1 or 2. Each fruit sells at nearly one price, so price and fruit can hardly be told apart. "
            "Sales of the same fruit may be alike too. In a report, write it like this. \"Price was not clearly linked "
            "with the size of a sale (rate ratio 1.54, 95 % CI 0.522 to 4.56).\""
        ),
        references=("grogger1991",),
        terms=("zero-truncated model",),
        further=(
            "Look at the receipts of a shop. Every receipt lists at least one item. Nobody gets a receipt for "
            "buying nothing.",
            "So your counts start at 1. A model that expects some zeros gets confused. It sees no zeros and "
            "thinks the counts must be large.",
            "A model for counts above zero knows why the zeros are missing. It takes that into account. Its "
            "answers then describe the counts as if a 0 could have happened.",
            "This fixes only the missing zeros. If big buyers are also more likely to be in your sample, that is "
            "a second problem. It needs its own correction.",
        ),
    ),
    Entry(
        keys=('table.explain matched_by= with outcome="counts"',),
        checklist=(),
        title="Counts compared within sets: conditional Poisson regression",
        question="How do counts differ across groups, when each set, such as a county, is compared only with itself?",
        idea=(
            "Some counts come in sets. Each county has its own level of deaths, for many reasons. You may care only "
            "about the age bands within each county. matched_by= with outcome=\"counts\" fits conditional Poisson "
            "regression. It compares the counts within each set and lets the level of each set drop out. So no "
            "effect is given for the sets themselves. The age effects equal those of a Poisson model with a column "
            "for each county. It does not estimate a level for each set. So it stays fast with thousands of sets, "
            "such as "
            "people followed over years. A column that is the same within every set cannot be estimated. The "
            "answers are ratios of expected counts. simplydata's form takes no time=. So if the rows differ in "
            "person-time, the ratios mix rates with how many people each row holds. Read them as ratios of "
            "counts, not of rates."
        ),
        use_when=(
            "The counts come in sets, such as counties, people or shops.",
            "You care about columns that change within the sets, not about the sets.",
            "There are many sets, each with a few rows.",
        ),
        not_when=(
            "You want rates per person-year. Use outcome=\"counts\" with time= and the sets as a column (this "
            "chapter).",
            "The outcome is yes or no, in matched sets. Use matched_by= with outcome=\"yes or no\" (this chapter).",
            "You want to know how much the sets differ. Use grouped_by= (chapter 12).",
        ),
        code=('underneath:table.explain matched_by= with outcome="counts"',),
        reading=(
            "The model explains deaths from age band within the 4 counties, on 24 rows. Within a county, the 20-39 "
            "band has 5.28 times the deaths of the youngest band (95 % CI 3.19 to 8.74). The band of 80 and "
            "over has 65.6 times as many (95 % CI 41.2 to 104). The likelihood-ratio chi-square is 2063 with 5 "
            "degrees of freedom. If age truly made no difference, this would turn up in fewer than 1 study in "
            "10,000 (p < 0.0001). These are ratios of deaths, not of death rates. The age bands hold different "
            "person-years, so these ratios differ from the rate ratios of the Poisson entry. Some are larger, and "
            "the oldest is far smaller. That entry gave 401 for the oldest band, with time= and county as a "
            "column. Use that form when you want "
            "rates. The AIC of 7580 comes from a different likelihood. Compare it only with another conditional "
            "model of the same sets. In a report, write it like this. \"Within counties, the 80+ band had 65.6 "
            "times the deaths of the 0-19 band (count ratio, 95 % CI 41.2 to 104).\""
        ),
        references=("hausman1984", "armstrong2014"),
        terms=("conditional Poisson regression",),
        further=(
            "Picture four towns. One town is large, so it has many deaths in every age group. Another is small. "
            "The towns differ for many reasons you do not care about here.",
            "You only want to know how deaths change with age. So you look inside each town on its own. How do its "
            "old compare with its young? Then you combine what the towns say.",
            "This way, the size of each town never enters the answer. Only the comparisons inside each town do.",
        ),
    ),
    # ---------------------------------------------------------------- shares
    Entry(
        keys=('table.explain outcome="shares"',),
        checklist=("K13",),
        title="Shares between 0 and 1: beta regression",
        question="How do columns change a share that was measured, such as the part of the ground a plant covers?",
        idea=(
            "Some outcomes are shares, between 0 and 1. The share of a country covered by forest is one example. The "
            "share of a budget spent on food is another. They are measured, not counted from tries. A straight "
            "line can give shares below 0 or above 1. The spread of shares also shrinks near 0 and 1. Beta "
            "regression is built for this. It models the log odds of the average share as a straight line. So its "
            "effects are odds ratios of the share. The odds of a share are the share divided by the rest: 0.25 gives "
            "odds of 1 to 3. It adds a precision, which says how tightly the shares gather "
            "around their average. A bigger precision means a tighter spread. The shares must lie strictly "
            "between 0 and 1. simplydata refuses 0 and 1 themselves, and percents above 1. Divide percents by 100 "
            "first. The model runs in R, with the betareg package."
        ),
        use_when=(
            "The outcome is a share strictly between 0 and 1.",
            "The share was measured, such as a cover or a fraction of a budget.",
            "You want odds ratios for the average share.",
        ),
        not_when=(
            "The share is a count of yes out of a known number of tries. Use outcome=\"yes or no\" with out_of= "
            "(this chapter).",
            "Some shares are exactly 0 or 1. Plain beta regression cannot take them. If they come from counts, use "
            "out_of= (this chapter). Otherwise a common fix moves them slightly inside 0 and 1, and says so. R's "
            "betareg 3.2 and later can take them; simplydata cannot yet.",
            "The shares of several parts add up to 1, such as the shares of several plants. Use "
            "table.add_log_ratio_columns (chapter 17).",
        ),
        code=('underneath:table.explain outcome="shares"',),
        reading=(
            "The code first adds a column: the forest share of each country, its forest percent divided by 100. "
            "The model explains that share from year and country, on 52 rows. Each extra year multiplies the odds "
            "of the forest share by 0.980 (95 % CI 0.977 to 0.984). So the forest share shrinks a little each "
            "year. If year truly made no difference, this would turn up in fewer than 1 study in 10,000 (p < "
            "0.0001). The precision is 436, a very tight spread. The pseudo R squared is 0.983. Most of that comes "
            "from the large gaps between the countries. The same 4 countries are measured every two years. Rows "
            "of one country are alike, and near years are alike too. With real data like these, use grouped_by= "
            "(chapter 12). In a report, write it like this. \"With country held fixed, each year multiplied the "
            "odds of the forest share by 0.980 (95 % CI 0.977 to 0.984; beta regression).\""
        ),
        references=("ferrari2004", "cribari2010", "smithson2006", "kosmidis2026"),
        terms=("beta regression", "precision"),
        further=(
            "A share is a part of a whole. Forest may cover a third of a country. A family may spend a quarter of "
            "its money on food. Shares run from 0, none of it, to 1, all of it.",
            "Shares behave in a special way near their ends. A share near 0 cannot fall much further. A share "
            "near 1 cannot rise much further. So shares near the ends spread less than shares in the middle.",
            "An ordinary straight line ignores this. It can even predict a share above 1, which makes no sense.",
            "Beta regression respects both ends. Its answers always stay between 0 and 1.",
        ),
    ),
    # ---------------------------------------------------------------- groups
    Entry(
        keys=('table.explain outcome="groups"',),
        checklist=("K09",),
        title="One of several groups with no order: multinomial logistic regression",
        question="Which of three or more groups is a row likely to be in, given its other columns?",
        idea=(
            "Some outcomes name one of several groups, with no order. A plot lies in one of three fields. A "
            "patient takes one of four routes to hospital. outcome=\"groups\" fits multinomial logistic "
            "regression. It picks one group as the baseline: the first in sorted order. "
            "Then it fits one logistic model for each other group against the baseline. Each model "
            "gives odds ratios: the odds of being in that group rather than the baseline. So with three groups, "
            "each column gets two odds ratios. The models are fitted together, so the chances of all groups add "
            "up to 1. The model needs many rows. Each column costs one effect for each group but one. A small "
            "table soon has too few rows for so many effects. Then the intervals grow very wide. With ordered "
            "groups, use the next entry; it needs "
            "far fewer effects. The model assumes that adding or removing a group does not change the odds between "
            "the others. The order of the rows does not change the answer."
        ),
        use_when=(
            "The outcome names one of three or more groups, with no natural order.",
            "You want odds ratios for each group against a baseline group.",
            "There are many rows in every group.",
        ),
        not_when=(
            "The groups have an order, such as mild, moderate and severe. Use outcome=\"ordered groups\" (this "
            "chapter).",
            "There are only two groups. Use outcome=\"yes or no\" (this chapter).",
            "You only want to know if the groups differ in one other column of kinds. Use "
            "table.compare_counts_of (chapter 6).",
        ),
        code=('underneath:table.explain outcome="groups"',),
        reading=(
            "The model explains which field a plot lies in from its clover and nettle counts, on 30 plots. North "
            "field is the baseline. For River field against North field, each extra nettle multiplies the odds by "
            "1.22 (95 % CI 0.983 to 1.53). A ratio this far from 1 would turn up in about 7 studies of 100 (p = "
            "0.071). Each extra clover multiplies them by 1.04 (p = 0.264). For South field against North field, "
            "the odds ratios are 0.978 for clover and 1.10 for nettle. Neither shows a clear sign of an effect. The "
            "pseudo R squared is 0.107. With 30 plots and 6 numbers to estimate, the data say little. A larger study "
            "would be needed to tell the fields "
            "apart, if they differ at all. In a report, write it like this. \"Clover and nettle counts did not "
            "clearly tell the fields apart (multinomial logistic regression).\""
        ),
        references=("hosmer2013", "venables2002"),
        terms=("multinomial logistic regression",),
        further=(
            "Some answers are names of groups. A shopper picks apples, pears or plums. A student picks biology, "
            "chemistry or medicine. The groups have no order: no one is higher than another.",
            "The model takes one group as the yardstick. Then it asks, for each other group: what makes this "
            "group more likely than the yardstick?",
            "With three groups, that is two questions, each with its own answers. A column may push towards pears "
            "but have no effect on plums.",
            "So the model needs many rows. Each extra group and each extra column add more answers to estimate.",
        ),
    ),
    Entry(
        keys=('table.explain outcome="ordered groups"',),
        checklist=("K08",),
        title="Ordered groups, such as answers on a scale: the proportional-odds model",
        question="How do columns move an answer up or down an ordered scale, such as from disagree to agree?",
        idea=(
            "Many answers are ordered groups: strongly disagree, disagree, neutral, agree and strongly agree. The "
            "steps between them need not be equal. So the answers are not numbers, but their order matters. "
            "outcome=\"ordered groups\" fits the proportional-odds model, also called ordinal logistic regression. "
            "Give the order with in_order=, lowest first. The model draws cut-points between the groups on a "
            "hidden scale. Each column shifts a row up or down that scale. So each column gets one odds ratio: the "
            "odds of a higher answer, at every cut-point at once. An odds ratio above 1 moves answers up. The "
            "model assumes this odds ratio is the same at every cut-point. That is the proportional-odds "
            "assumption. simplydata does not test it yet; R's brant package or VGAM can. Each cut-point is the log "
            "odds of an answer at or below that step. It holds for a baseline row: every number column at 0 and "
            "every group column at its first group."
        ),
        use_when=(
            "The outcome is ordered groups, such as answers on a scale or stages of a disease.",
            "There are three groups or more.",
            "One odds ratio per column, the same at every step, is a fair summary.",
        ),
        not_when=(
            "The groups have no order. Use outcome=\"groups\" (this chapter).",
            "The same people answered several times, or come in groups. Use outcome=\"ordered groups\" with "
            "grouped_by= (chapter 12).",
            "You only want to compare two groups on one ordered answer. Use table.compare_averages_of with "
            "based_on=\"ranks\" (chapter 4).",
        ),
        code=('underneath:table.explain outcome="ordered groups"',),
        reading=(
            "The model explains how strongly 120 students would recommend the course, from their programme. "
            "Biology is the baseline. Chemistry students have 0.510 times the odds of a higher answer (95 % CI "
            "0.231 to 1.13). If programme truly made no difference, a ratio this far from 1 would turn up in about "
            "10 studies of 100 (p = 0.096). Medicine students have 0.470 times the odds (95 % CI 0.212 to 1.04, "
            "p = 0.063). So both lean towards lower answers than biology, but neither shows a clear sign. The "
            "cut-points run from -3.60 to 0.325. The highest cut-point is near 0, so many biology students "
            "strongly agree. The pseudo R squared is 0.013. In a report, write it like this. \"Programme showed no "
            "clear link with recommending the course (odds ratios 0.510 and 0.470 against biology; both 95 % CIs "
            "include 1).\""
        ),
        references=("mccullagh1980", "venables2002"),
        terms=("proportional-odds model", "cut-point", "proportional-odds assumption"),
        further=(
            "Many surveys ask you to pick an answer on a scale. Strongly disagree, disagree, neutral, agree, "
            "strongly agree. The answers have an order. But nobody knows if the step from neutral to agree is as "
            "big as the step from agree to strongly agree.",
            "So the answers are not proper numbers. Taking their average treats them as if they were.",
            "This model only uses the order. Picture a hidden slider behind each answer. Where the slider stops "
            "decides the answer.",
            "Each column pushes the slider up or down. The model says how hard each column pushes. It reports this "
            "push as an odds ratio for a higher answer.",
        ),
    ),
    # ---------------------------------------------------------------- positive numbers
    Entry(
        keys=('table.explain outcome="positive numbers"',),
        checklist=("K12",),
        title="Positive numbers whose spread grows with their size: gamma regression",
        question="How do columns change a positive amount, such as a length or a cost, whose spread grows with it?",
        idea=(
            "Some outcomes are positive amounts: lengths, costs, times or weights. Big amounts often spread more "
            "than small ones. Costs of 1000 vary by hundreds; costs of 10 vary by a few. A straight line by least "
            "squares assumes the same spread everywhere. outcome=\"positive numbers\" fits gamma regression. Its "
            "typical distance from the average grows in step with the average. So each value varies by about "
            "the same percentage. In the terms of the next entry, its spread, the variance, grows with the "
            "square of the average. simplydata uses a log link, so each effect multiplies the "
            "average. The effects are ratios of averages. A ratio of 0.9 means 10 % lower. This differs from "
            "taking logs of the values and fitting a line. That would model the average of the logs, not the log "
            "of the average. Gamma regression gives ratios of plain averages, which are easier to report. The "
            "values must be above 0. simplydata refuses 0 and below. The printout gives t-tests, as R does, with "
            "a dispersion worked out from the data."
        ),
        use_when=(
            "The outcome is a positive amount, such as a length, a cost or a time.",
            "Big values spread more than small ones.",
            "You want each effect as a ratio of averages.",
        ),
        not_when=(
            "Some values are exactly 0. Use outcome=\"positive numbers or zero\" (this chapter).",
            "The spread is about the same everywhere. Use table.explain with no outcome= (chapter 8).",
            "The values are times until an event, and some are cut off. Use table.explain_survival (chapter 11).",
        ),
        code=('underneath:table.explain outcome="positive numbers"',),
        reading=(
            "The model explains the average root length in each dish from concentration and chemical, on 48 "
            "dishes. Each extra milligram per litre multiplies the expected root length by 0.937 (95 % CI 0.930 "
            "to 0.944). So the roots get shorter as the dose rises. Suppose concentration truly made no "
            "difference. Then a ratio this far from 1 would turn up in fewer than 1 study in 10,000 (p < 0.0001). "
            "Chemical B gives roots 1.18 times as long as chemical A, at the same concentration (95 % CI 1.00 to "
            "1.38). A ratio this far from 1 would turn up in about 5 studies of 100 (p = 0.051). So the sign for "
            "the chemical is borderline. The dispersion is 0.0786. It sets the size of the spread here; 1 is not the "
            "mark for this family. The residual deviance is 4.20 on 45 degrees "
            "of freedom. In a report, write it like this. \"Each extra mg per litre multiplied root length by "
            "0.937 (95 % CI 0.930 to 0.944; gamma regression).\""
        ),
        references=("mccullagh1989",),
        terms=("gamma regression", "ratio of averages"),
        further=(
            "Think of the price of houses. Cheap houses differ by a few thousand. Expensive houses differ by a "
            "few hundred thousand. The spread grows with the price.",
            "An ordinary straight line expects the same spread everywhere. It would be too sure about expensive "
            "houses and too unsure about cheap ones.",
            "This model expects the spread to grow with the size. It also works with ratios. A garden may add a "
            "tenth to the price, whether the house is cheap or dear.",
            "That matches how such amounts often behave. Effects multiply rather than add.",
        ),
    ),
    Entry(
        keys=('table.explain outcome="positive numbers with a long tail"',
              'table.explain outcome="positive numbers or zero"'),
        checklist=("K15",),
        title="Long tails and exact zeros: inverse Gaussian and Tweedie models",
        question="My positive amounts have a very long tail, or many are exactly 0; which model fits?",
        idea=(
            "Two more families extend gamma regression. outcome=\"positive numbers with a long tail\" fits inverse "
            "Gaussian regression. Its spread grows even faster with the average than in the gamma model. It suits "
            "amounts with a few very large values, such as some waiting times. outcome=\"positive numbers or zero\" "
            "fits a Tweedie model. Many amounts are exactly 0 for some rows and positive for others. Insurance "
            "claims and yearly earnings are examples. The Tweedie model takes both in one model. spread_power= "
            "sets how fast the spread, the variance, grows with the average. The default 1.5 lies between "
            "Poisson (1) and gamma (2). Both "
            "models use a log link, so each effect is a ratio of averages. simplydata gives no AIC for the Tweedie "
            "model. Its likelihood has no closed form, and statsmodels does not work it out. So compare it with "
            "other models by their residual pictures and "
            "subject sense."
        ),
        use_when=(
            "The outcome is a positive amount with a few very large values.",
            "Or: many rows are exactly 0, and the rest are positive amounts.",
            "You want each effect as a ratio of averages.",
        ),
        not_when=(
            "Big values vary more, by about the same percentage, and none is 0. Use outcome=\"positive numbers\" "
            "(this chapter).",
            "You want to model separately whether a value is 0, and how big it is when it is not. Use outcome=\"yes "
            "or no\" for the "
            "first and outcome=\"positive numbers\" for the second (this chapter).",
            "You want the effect of a treatment from data that are not a trial. Use table.compare_balanced_groups_of "
            "(chapter 20).",
        ),
        code=('underneath:table.explain outcome="positive numbers with a long tail"',
              'underneath:table.explain outcome="positive numbers or zero"'),
        reading=(
            "The first model explains marks from hours, on 180 pupils, with the inverse Gaussian family. Each "
            "extra hour multiplies the expected mark by 1.06 (95 % CI 1.05 to 1.07). The pupils come from 12 "
            "schools; with real data like these, use grouped_by= (chapter 12). The second model explains 1978 "
            "earnings in the table \"job_training\", on 614 men. Of these, 45 earned nothing. Trained men earned "
            "0.696 times as much as the others, on average (95 % CI 0.603 to 0.803). "
            "Age shows no clear sign of an effect (p = 0.686). The spread power is 1.5, the default. That answer looks "
            "like harm from the training. But the trained men differed from the others before the training. "
            "They were younger, and they had earned less. A plain model mixes the training with who took it. "
            "Chapter 20 shows how to compare like with like. In a report, write it like this. \"Without allowance "
            "for differences before training, trained men earned less (ratio of averages 0.696, 95 % CI 0.603 to "
            "0.803; Tweedie model).\""
        ),
        references=("jorgensen1987", "dunn2005", "mccullagh1989"),
        terms=("inverse Gaussian regression", "Tweedie model", "spread power"),
        further=(
            "Look at the money people claim from their car insurance in a year. Most claim nothing. Some claim a "
            "little. A few claim a great deal after a crash.",
            "Two things are mixed here: whether a claim happens, and how big it is. Most models handle only one of "
            "them.",
            "The Tweedie model handles both at once. It expects many zeros and a long tail of large amounts.",
            "Other amounts have no zeros but a very long tail. A few waiting times may be ten times the usual one. "
            "The inverse Gaussian model expects such a tail.",
        ),
    ),
]
