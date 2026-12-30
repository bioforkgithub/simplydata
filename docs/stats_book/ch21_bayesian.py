"""Chapter 21 of "Statistics with simplydata": Bayesian answers.

One Entry per method (docs/stats_book/plan.py says what an entry holds). The code of each entry is taken by key from
an example that a test already runs; the text is written for this book (CC BY 4.0, docs/stats_book/LICENSE).
"""

from __future__ import annotations

from stats_book.plan import Entry

ENTRIES = [
    # ---------------------------------------------------------------- what a Bayesian answer is
    Entry(
        keys=('table.find_interval_of test_method="bayesian"',),
        checklist=("Z01",),
        title="Where an average probably lies: the posterior and the credible interval",
        question="Given my data, where does the true average probably lie?",
        idea=(
            "Say 18 children sat a Maths test, and their average mark was 62.78. Where does the average of all "
            "such children lie? Chapter 3 answered with a confidence interval. This chapter answers the Bayesian "
            "way. You start with a prior: what you believed about the value before the data. The data then speak "
            "through the likelihood. It says how likely these marks are for each possible average. Combine the "
            "two, and you get the posterior. It says how likely each value is after the data. Its middle 95 % is "
            "the credible interval. Note that the likelihood here is not the likelihood ratio of a diagnostic "
            "test in chapter 13. table.find_interval_of with test_method=\"bayesian\" uses an uninformative prior. "
            "It treats every average as equally likely beforehand, so the data decide alone. With this prior, "
            "the credible interval of an average has the same ends as the t interval of chapter 3. Only the "
            "meaning differs. In this chapter, a chance is how sure you may be, given the data, the model and the "
            "prior. It is not how often something happens in the long run, as in chapter 2. A credible interval "
            "says that the average lies in it with a 95 % chance. A confidence interval speaks about the method. Of many such intervals from "
            "new samples, 95 % would hold the true value. \"variance\" and \"standard deviation\" give their "
            "credible intervals in the same way."
        ),
        use_when=(
            "You want a range for an average, a variance or a standard deviation, read as a chance.",
            "The values are roughly bell-shaped, and each row is a separate person or thing.",
            "You want the data to speak alone, with no knowledge from earlier studies built in.",
        ),
        not_when=(
            "You want to build in what earlier studies found, as a prior of your own. simplydata cannot take your "
            "own prior yet; R brms can. table.find_interval_of (this chapter) gives the answer with the "
            "uninformative prior only.",
            "The values are lopsided, and the median describes them better. Use table.find_interval_of with "
            "\"median\" (chapter 3).",
            "The rows are not independent, such as three marks of the same child. Use table.explain with "
            "grouped_by= and test_method=\"bayesian\" (this chapter).",
            "You want to weigh one claim against another, such as an average of 60 or not. Use "
            "table.compare_average_to with test_method=\"bayesian\" (this chapter).",
        ),
        code=('underneath:table.find_interval_of test_method="bayesian"',),
        reading=(
            "The first line says that the 18 Maths rows were kept, one per child. The full table has three marks for each "
            "child, so its rows are not independent. The next line gives the average, 62.78, with its 95 % "
            "credible interval: 54.69 to 70.87. Read it like this. Given these 18 marks and the uninformative "
            "prior, the average Maths mark lies between 54.69 and 70.87 with a 95 % chance. That holds only if "
            "the model is right: independent children and roughly bell-shaped marks. The method line calls it "
            "the Jeffreys prior, after Harold Jeffreys, who proposed it. For this simple model the posterior has a formula, so "
            "no random draws are needed. The SciPy routine bayes_mvs does the work. The line also says that this is the usual t "
            "interval. Chapter 3 gave the same ends for the same marks. With this prior the numbers agree, and "
            "only the reading changes. The last line prints the lower end alone. The marks are made up. In a "
            "report, write it like this. \"The average Maths mark was 62.78 (95 % credible interval 54.69 to "
            "70.87, uninformative prior, 18 children).\""
        ),
        references=("oliphant2006", "morey2016", "gelman2013"),
        terms=("prior", "likelihood", "posterior", "credible interval", "uninformative prior", "Bayesian"),
        further=(
            "Say a friend tosses a coin 10 times and gets 7 heads. Is the coin fair? Before the tosses, you were "
            "fairly sure it was. That belief is your prior.",
            "The tosses are your data. Some coins would give 7 heads in 10 more often than others. How well each "
            "kind of coin explains the tosses is the likelihood.",
            "Put the two together, and you get the posterior. It is your belief after the data. A firm prior "
            "moves little. A vague prior lets the data lead.",
            "With many tosses, the data win, whatever the prior. With few tosses, the prior matters more. So "
            "always say which prior you used.",
            "The posterior is a curve over all the possible values. The credible interval holds its middle 95 %. "
            "You may say the value lies in it with a 95 % chance. That holds only if the model and the prior "
            "are right.",
            "Methods that work this way are called Bayesian, after Thomas Bayes. His essay on the idea was read "
            "out in 1763, after his death, and printed in 1764.",
        ),
    ),
    # ---------------------------------------------------------------- Bayes factors for tests
    Entry(
        keys=('table.compare_averages_of test_method="bayesian"',),
        checklist=("Z02",),
        title="Two averages, weighed both ways: the Bayes factor t-test",
        question="Do two groups differ on average? Can the data speak for no difference too?",
        idea=(
            "Say two wards measure the blood pressure of their patients. Do the wards differ on average? A "
            "t-test gives a p-value. A large p-value only says the data cannot tell. It never speaks for no "
            "difference. A Bayes factor can. It compares two claims: the averages differ, or they do not. It asks "
            "how well each claim predicted the data you got. A Bayes factor of 5 means the data are 5 times as "
            "likely if the averages differ. A Bayes factor of 0.2 means they are 5 times as likely if they do not. "
            "Near 1, the data cannot tell. To predict anything, the claim that they differ must say by how much. "
            "That is its prior. Here it is a Cauchy curve on the effect size: a bell shape with long tails. "
            "Rouder and colleagues used this JZS prior with width 1. R BayesFactor takes width 0.707 by default, "
            "and so does simplydata. It puts half its weight on effects smaller in size than 0.707 "
            "standard deviations. prior_width= makes it \"wide\" (1) or \"ultrawide\" (1.41). A wider "
            "prior expects bigger gaps, so a small gap speaks more for no difference. A Bayes factor depends on "
            "its prior far more than a posterior does. So always report the width. The test assumes independent "
            "rows and roughly bell-shaped values in each group. Like Student's t-test, it also assumes about the "
            "same spread in both groups."
        ),
        use_when=(
            "You want to know whether two groups differ on average, and the data should be able to speak for no "
            "difference.",
            "Each row is a separate person or thing, in one of two groups.",
            "The values are roughly bell-shaped in each group, or each group has many rows and is not strongly "
            "lopsided.",
            "The two groups have about the same spread.",
        ),
        not_when=(
            "You have three groups or more. simplydata has no Bayes factor for them yet; use "
            "table.compare_averages_of without test_method= (chapter 5).",
            "The spreads differ a lot between the groups. simplydata has no Bayes factor for that yet; use "
            "table.compare_averages_of without test_method= (Welch's t-test, chapter 4).",
            "Each row is measured twice, before and after. Use table.compare_before_and_after with "
            "test_method=\"bayesian\" (this chapter).",
            "The values are strongly lopsided, and the groups are small. Use table.compare_averages_of with "
            "test_method=\"mann-whitney\" (chapter 4); it has no Bayes factor.",
            "You must report a p-value, as some journals ask. Use table.compare_averages_of without test_method= "
            "(chapter 4).",
        ),
        code=('underneath:table.compare_averages_of test_method="bayesian"',),
        reading=(
            "The first line says what is compared: blood pressure from device A, with 100 patients in each ward. "
            "The next line gives the answer. The data are 6.32 times as likely if the wards do not differ as if "
            "they do. The Bayes factor for a difference is 0.158, which is 1 divided by 6.32. So the data speak "
            "for no difference. The same line names the prior: a Cauchy curve of width 0.707. The next line gives "
            "the credible interval of the gap, ward A minus ward B: -3.63 to 4.56 mmHg. It supposes there is some "
            "gap, and shows how big it could be. Its middle is 0.501 mmHg. "
            "The effect size lies between -0.241 and 0.302 standard deviations. So any real gap is probably less "
            "than a third of a standard deviation. Welch's t-test of chapter 4 gives a large p-value here. That "
            "says only that the data cannot tell. The method line names R BayesFactor and the seed of the 10,000 "
            "random draws behind the interval. The Bayes factor itself uses no random draws. With "
            "prior_width=\"wide\", it leans further towards no difference. In a report, write it like this. "
            "\"The data favoured no difference in blood pressure between the wards (Bayes factor 6.3 for no difference; JZS prior of "
            "width 0.707). The difference was 0.5 mmHg (95 % credible interval -3.6 to 4.6).\""
        ),
        references=("rouder2009", "wagenmakers2018", "kass1995"),
        terms=("Bayes factor", "prior width", "JZS prior", "prior odds", "posterior odds"),
        further=(
            "Take a coin that will be tossed 20 times. One claim says it is fair. Another says it lands on heads "
            "more often. After the tosses, ask which claim made the result less of a surprise. A Bayes factor "
            "puts a number on that.",
            "Each claim says which data it expects. One says the groups have the same average. The other says "
            "they differ, and roughly by how much. Then the data come in. The claim that expected these data more "
            "gets the higher score.",
            "The Bayes factor is the ratio of the two scores. It is not the chance that a claim is true. For that "
            "you need your odds before the data, the prior odds. Multiply them by the Bayes factor. You get the "
            "odds after the data, the posterior odds. Chapter 13 used the same rule for a diagnostic test, with "
            "its likelihood ratio.",
            "Say you thought both claims equally likely before. Then a Bayes factor of 6 gives odds of 6 to 1 "
            "after the data.",
            "A vague claim spreads its bets over many sizes of gap. So it expects any one gap less. That is why "
            "the width of the prior changes the Bayes factor.",
        ),
    ),
    Entry(
        keys=('table.compare_before_and_after test_method="bayesian"',
              'table.compare_average_to test_method="bayesian"'),
        checklist=(),
        title="Before and after, and one average against a number: the paired and one-sample Bayes factor",
        question="Did the values change from before to after? Does my average differ from a number I chose "
                 "beforehand?",
        idea=(
            "Say 200 patients rate their pain at the start and again 4 weeks later. Did the pain change? "
            "table.compare_before_and_after with test_method=\"bayesian\" takes the change in each row. Then it "
            "weighs two claims: the average change is 0, or it is not. The prior is the same JZS prior as in the "
            "previous entry, now on the effect size of the change. table.compare_average_to with "
            "test_method=\"bayesian\" asks a similar question of one column. Does the average differ from a number "
            "known beforehand, such as 120 mmHg? It takes the number away from each value. Then it asks whether "
            "what is left averages 0. Some Bayes factors come out huge. Some books put names on sizes of Bayes "
            "factor. One common table, from Lee and Wagenmakers after Jeffreys, calls 1 to 3 anecdotal and 3 to "
            "10 moderate. It calls 10 to 30 strong, 30 to 100 very strong and over 100 extreme. Below 1, the "
            "data favour the other claim: read 1 divided by the Bayes factor on the same table. These words "
            "are conventions, not rules. simplydata prints the number and no such word. Both tests need what "
            "their t-tests need. The rows must be independent of each other. The changes, or the values, must be "
            "roughly bell-shaped, unless there are many rows."
        ),
        use_when=(
            "Each row is measured twice, such as before and after, and you want to weigh a change against none.",
            "You want to weigh one average against a number chosen before you saw the data.",
            "The changes, or the values, are roughly bell-shaped, or there are many rows.",
        ),
        not_when=(
            "The two columns hold different people. Use table.compare_averages_of with test_method=\"bayesian\" "
            "(this chapter).",
            "The values are yes or no, such as in pain or not. Use table.compare_before_and_after without "
            "test_method= for McNemar's test (chapter 4); it has no Bayes factor.",
            "There is no comparison group, and you want to say a treatment caused the change. No test can show "
            "that. Compare a treated and an untreated group with table.compare_averages_of (chapter 4).",
            "You chose the number after looking at the data. Report the credible interval of "
            "table.find_interval_of with test_method=\"bayesian\" (this chapter) instead.",
        ),
        code=('underneath:table.compare_before_and_after test_method="bayesian"',
              'underneath:table.compare_average_to test_method="bayesian"'),
        reading=(
            "The first part compares the pain of 200 patients at the start and 4 weeks later. The data are more "
            "than a million times as likely if the pain changed. The Bayes factor is 8.92e+24. That is far above 100, "
            "where the table of the idea says extreme. The exact size adds little. The average change is -1.17 points. Its "
            "credible interval runs from -1.35 to -0.984. So the pain went down by about 1 point on a 0 to 10 "
            "scale. These patients had no comparison group, though. Pain often eases on its own, so the change "
            "does not show that a treatment worked. The second part compares blood pressure from device A with "
            "120 mmHg. The data are 42,175 times as likely if the average is not 120. The average minus 120 lies "
            "between 3.49 and 7.69 mmHg, with its middle at 5.61. The data are made up. In a report, write it "
            "like this. \"The average change in pain was -1.17 points (95 % credible interval -1.35 to -0.98). "
            "The Bayes factor for a change was 8.9e+24 (JZS prior of width 0.707; 200 patients).\""
        ),
        references=("rouder2009", "lee2013", "wagenmakers2018"),
        terms=(),
        further=(
            "When the same people are measured twice, look at the change in each person. Some go up, some go "
            "down. The question is whether the changes average out at 0.",
            "This turns two columns into one column of changes. The test then works like a test of one average "
            "against 0.",
            "A test of one average against a number works the same way. Take the number away from each value. "
            "Then ask whether what is left averages 0.",
            "A Bayes factor can grow without end as the data pile up. A number like 8.92e+24 is about a 9 followed by "
            "24 zeros. It says only that the data are clear.",
            "The Bayes factor says nothing about how big the change is. A tiny change, measured on many people, "
            "can give a huge Bayes factor. So read the credible interval as well.",
        ),
    ),
    Entry(
        keys=('table.compare_counts_of test_method="bayesian"',),
        checklist=(),
        title="Shares in groups: the Bayes factor for a table of counts",
        question="Do the groups differ in how often something happens, or do the data say they are alike?",
        idea=(
            "Say two wards each have 100 patients, and some caught an infection. Does the share infected differ "
            "between the wards? Chapter 6 used a chi-square test. table.compare_counts_of with "
            "test_method=\"bayesian\" gives a Bayes factor instead. It weighs two claims: the shares differ "
            "between the groups, or they are the same. A Bayes factor for counts depends on how the data were "
            "collected: the sampling plan. simplydata uses one plan. The number of rows in each group is fixed "
            "beforehand, as when each ward takes 100 patients. Textbooks call this independent multinomial "
            "sampling. Other plans fix only the grand total, or nothing at all. The hypergeometric plan fixes both "
            "the group totals and the value totals. They give other Bayes factors. "
            "R BayesFactor offers them, but simplydata does not yet. The prior is the Gunel-Dickey prior with "
            "concentration 1. Before the data, it takes every share, or every mix of shares, as equally likely. For each "
            "group, simplydata also gives the share of each value, with its credible interval. Like the "
            "chi-square test, it needs independent rows: each patient counted once."
        ),
        use_when=(
            "You have a column of groups and a column of values, such as wards and infected yes or no.",
            "The number of rows in each group was fixed before the data came in.",
            "Each row is a separate person or thing, counted once.",
        ),
        not_when=(
            "Only the grand total was fixed, both sets of totals were, or nothing was. simplydata has only the plan "
            "with fixed group totals; use table.compare_counts_of without test_method= (chapter 6), or R "
            "BayesFactor.",
            "The same people are counted twice, such as before and after. Use table.compare_before_and_after "
            "for McNemar's test (chapter 4).",
            "You want how much higher the risk is in one group. Use table.compare_risks (chapter 6).",
        ),
        code=('underneath:table.compare_counts_of test_method="bayesian"',),
        reading=(
            "The second line gives the answer. The data are 1.76 times as likely if the wards do not differ as if "
            "they do. The Bayes factor for a difference is 0.568. That is close to 1. So the data can hardly tell "
            "the two claims apart. They lean a little towards no difference, but not enough to say so. The line "
            "also names the sampling plan: each ward's total fixed. Here each ward had 100 patients. We take these "
            "totals as fixed by the design, so that plan fits. The next lines give the share infected in each ward. In ward A it is 0.204, with a credible "
            "interval from 0.134 to 0.291. In ward B it is 0.303, from 0.220 to 0.398. Each share is the "
            "posterior median, the middle of the posterior. The data are made up. In a report, write it like "
            "this. \"The share infected was 0.20 in ward A and 0.30 in ward B. The Bayes factor was 1.76 for no "
            "difference (independent multinomial sampling; Gunel-Dickey prior of concentration 1).\""
        ),
        references=("gunel1974", "jamil2017", "wagenmakers2018"),
        terms=("sampling plan", "posterior median"),
        further=(
            "Imagine three ways to collect the same table. In the first, you take 100 patients from each ward. "
            "In the second, you take 200 patients and only then see which ward each was in. In the third, you "
            "count everyone who comes in for a month.",
            "The tables may look alike. But in each plan, different things could have come out differently. In "
            "the first, the ward totals could not change. In the third, even the grand total could.",
            "A Bayes factor asks how well each claim predicted the data. What could have happened differs between "
            "the plans, so the predictions differ too. That is why the plan must be named.",
            "A Bayes factor near 1 is an honest answer. It says these data cannot choose. More rows would help.",
        ),
    ),
    Entry(
        keys=('table.find_correlation_between test_method="bayesian"',),
        checklist=(),
        title="A link between two columns: the Bayes factor for a correlation",
        question="Do two columns go up and down together, and how strong is the evidence?",
        idea=(
            "Say each patient has two blood tests, CRP and procalcitonin. Do they go up and down together? "
            "table.find_correlation_between with test_method=\"bayesian\" weighs two claims. The correlation is "
            "0, or it is not. It also gives the credible interval of Pearson's r in the population. The prior is "
            "a stretched beta curve on the correlation, of width 1/3. Width 1 takes every correlation from -1 to 1 "
            "as equally likely. Width 1/3 favours values nearer 0. It is the default of R BayesFactor. JASP, "
            "a free program for Bayesian tests, uses width 1 by default. So its Bayes factors differ, and the "
            "printout says so. prior_width=\"ultrawide\" gives width 1. Pearson's r assumes a straight-line link, and values without long tails. Both "
            "blood tests are lopsided, with a few very high values. So the example first takes the log of each. "
            "The logs are close to bell-shaped. The Bayes factor and a p-value can tell different stories. A "
            "p-value just under 5 in 100 often goes with a Bayes factor near 1. Such a p-value is weaker evidence "
            "than it looks."
        ),
        use_when=(
            "You want to weigh a link between two number columns against no link.",
            "The dots lie roughly along a straight line, with no long tails, perhaps after taking logs.",
            "Each row is a separate person or thing.",
        ),
        not_when=(
            "The link is curved, or ranks suit the data better. Use table.find_correlation_between with "
            "test_method=\"spearman\" (chapter 7); it has no Bayes factor.",
            "You want to know how one column changes with another. Use table.explain with test_method=\"bayesian\" "
            "(this chapter).",
            "You have more than two columns. The Bayesian way takes exactly two; use table.find_correlation_between "
            "without test_method= for a correlation table (chapter 7).",
        ),
        code=('underneath:table.find_correlation_between test_method="bayesian"',),
        reading=(
            "The first lines add the log of each blood test as a new column. The answer says the data are 3.04 "
            "times as likely if the logs are correlated as if they are not. So the data lean towards a link, but "
            "not strongly. The same line names the prior, a stretched beta of width 0.333. It also warns that "
            "JASP's default width gives other Bayes factors. The next line gives the correlation. Its middle "
            "value is 0.168, and its credible interval runs from 0.0339 to 0.300. So the link could be weak or "
            "moderate; the data cannot pin it down. Pearson's test of chapter 7 gives p = 0.014 for the same "
            "columns. If there were truly no link, a link this strong or stronger would turn up in about 14 "
            "studies of 1000. Yet the Bayes factor is only about 3. A "
            "small p-value is not always strong evidence. With prior_width=\"ultrawide\", the Bayes factor here "
            "falls closer to 1. The data are made up. In a report, write it like this. \"The logs of CRP and "
            "procalcitonin were correlated (r = 0.17, 95 % credible interval 0.03 to 0.30). The Bayes factor was "
            "3.0 (stretched beta prior of width 1/3).\""
        ),
        references=("ly2016", "wagenmakers2018"),
        terms=("stretched beta prior",),
        further=(
            "A link between two columns can be strong or weak. The correlation runs from minus 1 to 1, with 0 for "
            "no straight-line link.",
            "The claim that a link exists must say how strong it might be. That is its prior. A narrow prior "
            "expects weak links. A wide prior also allows strong ones.",
            "Very high values pull a correlation around. A log shrinks them. On the log scale, a link means this. "
            "When one test is several times higher, the other tends to be several times higher too.",
            "A p-value asks only whether the data fit no link badly. The Bayes factor also asks how well they fit "
            "a link. A small p-value can come with a Bayes factor near 1. Then neither claim predicted the data "
            "well.",
        ),
    ),
    # ---------------------------------------------------------------- Bayesian models
    Entry(
        keys=('table.explain test_method="bayesian"',),
        checklist=("Z03",),
        title="A model the Bayesian way: Bayesian regression with draws from the posterior",
        question="How do several columns go with an outcome, with a credible interval for each effect?",
        idea=(
            "Say marks go up with hours of study, and with eating breakfast. table.explain with "
            "test_method=\"bayesian\" fits the model of chapter 8 the Bayesian way. With these priors, no formula "
            "gives the posterior. So R rstanarm draws values from it, one after another. Each run of such draws is a "
            "chain. Textbooks call the method Markov chain Monte Carlo (MCMC). rstanarm runs 4 chains of 2000 steps. "
            "The first 1000 steps of each are a warm-up and are thrown away. That leaves 4,000 draws. Each effect "
            "is the median of its draws, with the middle 95 % as its credible interval. The draws are random, so "
            "the seed is printed. with_seed= sets it. Then come three checks. R-hat compares the chains. Near 1, "
            "they agree; the guide is below 1.01. The number of effective draws says how many independent "
            "draws the chains are worth; textbooks call this the effective sample size. The guide is 400 or more. "
            "A divergent transition is a step where the chain could not follow the posterior. Even a few may bias "
            "the draws, so never ignore them. simplydata warns "
            "before any number if a check fails. The priors are weakly informative. They are scaled to the data, "
            "and keep values within a broad range. They do not stop every impossible value, as entry 8 shows. "
            "The outcome may be numbers, yes or no, or "
            "counts. The model needs what chapter 8 needs, such as independent rows."
        ),
        use_when=(
            "You want each effect of a model with a credible interval, read as a chance.",
            "You want the priors and the convergence checks printed with the answer.",
            "The outcome is numbers, yes or no, or counts, and the rows are independent.",
        ),
        not_when=(
            "Rows come in groups, such as pupils in schools. Use table.explain with grouped_by= and "
            "test_method=\"bayesian\" (this chapter).",
            "You want priors of your own. simplydata uses rstanarm's defaults only; R rstanarm and brms take your "
            "own. Use table.explain with test_method=\"bayesian\" (this chapter) only when its default priors suit "
            "you.",
            "The outcome is groups, ordered groups or shares. Use table.explain with outcome= (chapter 10); there "
            "is no Bayesian version yet.",
            "Counts vary more than a Poisson model allows. Use table.explain with outcome=\"counts that vary a "
            "lot\" (chapter 10); the Bayesian way fits a Poisson model only.",
        ),
        code=('underneath:table.explain test_method="bayesian"',),
        reading=(
            "A caution first, which the printout does not give: the 180 pupils come from 12 schools. Pupils in one school are alike, so these rows are "
            "not independent. This model ignores that, and its intervals cannot be fully trusted. The next entry "
            "allows for the schools. Each line gives the median and the credible interval. Each 1 more hour goes "
            "with 2.82 more marks, from 2.30 to 3.33. Pupils who ate breakfast score 3.18 marks higher, from 0.494 "
            "to 5.84. The spread around the model, sigma, is 8.67. Then come the priors. The specified ones are "
            "rstanarm's defaults. The adjusted ones are scaled to the data, and they are the ones used. For "
            "example, the prior of hours is a normal curve of scale 11.39 around 0. The "
            "convergence line comes next. R-hat is at most 1.005, below the guide. The chains have at least 4581 "
            "effective draws in the middle, for the median, and 2605 in the tails, for the interval's ends. "
            "Effective draws can exceed the 4,000 real draws, as here. There "
            "are 0 divergent transitions. So nothing argues against the draws. The method line names the seed. The "
            "data are made up. For rows that are truly independent, a report would say this. \"Each hour of "
            "study went with 2.82 more marks (95 % credible interval 2.30 to 3.33; rstanarm default priors; R-hat "
            "1.005).\""
        ),
        references=("gelman2008prior", "vehtari2021", "kruschke2021"),
        terms=("chain", "draws", "R-hat", "effective draws", "divergent transition", "weakly informative prior"),
        further=(
            "For most models, no formula gives the posterior. But a computer can draw values from it, one after "
            "another. Each new draw starts from the last. Over time, the draws visit each value as often as the "
            "posterior says they should.",
            "Think of a walker in hilly country at night. She steps more often onto high ground than low. After "
            "many steps, her path shows the shape of the hills. The first steps still depend on where she "
            "started. So they are thrown away as a warm-up.",
            "Send out four walkers from different places. If their paths cover the same hills, they agree. R-hat "
            "measures that. If one walker is stuck on a hill of her own, R-hat rises above 1.",
            "Steps close together are alike. So 1000 steps hold less news than 1000 separate draws. The number of "
            "effective draws says how many separate draws they are worth.",
            "A prior that is weakly informative keeps values within a broad range, on the scale of the data. It "
            "makes a mark of a million very unlikely. But it may still allow some impossible values, such as "
            "marks below 0. It leaves the rest to the data.",
        ),
    ),
    Entry(
        keys=('table.explain test_method="bayesian", grouped_by=',),
        checklist=("Z04",),
        title="Rows in groups, the Bayesian way: the Bayesian mixed model",
        question="My rows come in groups, such as pupils in schools. How do I fit a Bayesian model that allows for "
                 "that?",
        idea=(
            "Say pupils in the same school tend to have similar marks. A model that ignores the schools treats "
            "every pupil as new information. That is wrong. Chapter 12 gave each school its own starting level, "
            "in a mixed model. table.explain with grouped_by= and test_method=\"bayesian\" does the same the "
            "Bayesian way, with R rstanarm. Each school gets its own random intercept. The model also estimates "
            "how far apart the schools' levels are: the variance between the groups. Its prior is rstanarm's "
            "decov prior, a default for such spreads. Everything else is as in the previous entry: 4 chains, 4,000 "
            "draws, a seed and the same checks. The checks now cover every school's own level too. Only one "
            "grouped_by= column is taken. Each group gets its own starting level, but not its own slope. "
            "Variances are in squared units. Take the square root to get a spread in the units of the outcome."
        ),
        use_when=(
            "Rows come in groups, such as pupils in schools or patients in clinics.",
            "You want the effects with credible intervals, and the spread between the groups.",
            "There is one grouping column, and each group needs only its own starting level.",
        ),
        not_when=(
            "Each group needs its own slope too. Use table.explain with own_slope_for= (chapter 12); it has no "
            "Bayesian version yet.",
            "There are two grouping columns. Use table.explain with grouped_by= a list (chapter 12).",
            "You want the average effect over the whole population, not within groups, for a yes-or-no or count "
            "outcome. Use table.explain with effects= (chapter 12).",
        ),
        code=('underneath:table.explain test_method="bayesian", grouped_by=',),
        reading=(
            "The model has hours and breakfast, as in the previous entry. It also gives each of the 12 "
            "schools its own starting level. Each 1 more hour goes with 2.80 more marks, from 2.39 to 3.24. The "
            "middle is almost the same as in the previous entry. The interval is narrower, though. Hours vary within "
            "each school, so taking out the school differences makes this effect sharper. For a column that is "
            "the same for a whole school, the interval would usually get wider. The spread around the model, sigma, "
            "is now 6.86, not 8.67. Part of what looked like noise "
            "was the difference between schools. The variance between the schools is 32.4, from 13.3 to 92.2. "
            "That is in squared marks. Its square root, about 6 marks, is the spread of the school levels. The "
            "interval is wide, because 12 schools tell little about a spread. The convergence line covers all 17 "
            "parameters. R-hat is at most 1.004, below the guide "
            "of 1.01. There are at least 871 effective draws in the middle and 1454 in the tails, and 0 "
            "divergent transitions. These numbers come from the Linux computer that builds this book. In a "
            "report, write it like this. \"Allowing for schools, each hour went with 2.80 more marks (95 % "
            "credible interval 2.39 to 3.24). The model was fitted with rstanarm (4 chains; R-hat at most "
            "1.004).\""
        ),
        references=("vehtari2021", "kruschke2021", "gelman2013"),
        terms=("variance between the groups",),
        further=(
            "Pupils in one school share teachers, buildings and neighbours. So their marks are more alike than "
            "the marks of pupils from different schools.",
            "A model that ignores this counts each pupil as fresh news. For things shared by a whole school, it "
            "then feels surer than it should. For things that vary within each school, it can be less sure than "
            "it could be.",
            "A mixed model gives each school its own level, around an overall level. It also learns how far the "
            "school levels spread.",
            "Small schools borrow strength from the others. Their own levels are pulled towards the overall "
            "level, more so when they have few pupils.",
            "The Bayesian way gives every one of these numbers a posterior, with a credible interval.",
        ),
    ),
    # ---------------------------------------------------------------- checking a Bayesian model
    Entry(
        keys=('table.check_model_of test_method="bayesian"',),
        checklist=("Z05", "Z06"),
        title="Does the model make data like mine: posterior and prior predictive checks",
        question="Does my Bayesian model make data that look like the real data, and do its priors make sense?",
        idea=(
            "Say a model has been fitted, and its chains agree. Does it describe the data well? "
            "table.check_model_of with test_method=\"bayesian\" asks the model to make up new data. It takes 50 "
            "draws from the posterior, and makes one set of outcomes from each. The chart lays the 50 sets over "
            "the real data. If the model fits, the real data look like one more set. A gap that every set shows, "
            "such as a second hump or a longer tail, is what the model misses. This is the posterior predictive "
            "check. show=\"prior check\" does the same from the prior alone, before the data. That is the prior "
            "predictive check. It shows what the priors allow. The sets should cover every possible value, and "
            "not go far beyond. Such a check looks only at the shape of the outcome. It cannot see that rows in "
            "a group are alike. So a good-looking check does not show that the model is right. Choosing priors of "
            "your own is not in simplydata yet."
        ),
        use_when=(
            "You have fitted a model with table.explain and test_method=\"bayesian\", and want to see how well it "
            "fits.",
            "You want to see what the default priors allow before the data.",
            "You want a picture rather than one number for the fit.",
        ),
        not_when=(
            "The model is not Bayesian. Use table.check_model_of without test_method= (chapter 9).",
            "You want to compare two Bayesian models. simplydata has no LOO or WAIC yet (scores of how well a model "
            "would predict new data); compare usual models with "
            "table.compare_models (chapter 9).",
            "The chains do not agree. Fix them first, as the warnings of table.explain with "
            "test_method=\"bayesian\" (this chapter) say.",
        ),
        code=("example:school", 'steps:table.check_model_of test_method="bayesian"',
              'steps:doc:check_model_of(test_method="bayesian", show="prior check") - rstanarm, posterior'),
        reading=(
            "The first line reads the school table. The second part fits the model of entry 6 again, with the "
            "same seed, and checks it. In the first chart, the dark line is the real marks. The 50 light lines "
            "are sets made up by the model. The dark line lies among the light ones, with its peak a little to "
            "the left of most. So the shape of the marks shows no clear sign of misfit. Recall, though, that this "
            "model ignores the schools. The check cannot see that, so it does not show the model is right. The "
            "printout repeats the priors and the convergence line of entry 6. The third part makes marks from the priors "
            "alone. In the second chart, many made-up sets reach below 0, and some far above 100. No mark can be "
            "below 0. So rstanarm's default priors are wider than marks need. With 180 rows the data outweigh "
            "them, as the narrow intervals of entry 6 show. With few rows, priors of your own would matter more. "
            "In a report, write it like this. \"Posterior predictive checks showed no clear misfit of the "
            "distribution of marks (the check cannot see the clustering by school).\""
        ),
        references=("gabry2019", "gelman2013", "vehtari2021"),
        terms=("posterior predictive check", "prior predictive check"),
        further=(
            "A model is a machine for making data. Feed it values drawn from the posterior, and it makes new "
            "outcomes. If the "
            "model is good, its made-up data look like the real data.",
            "So make many sets of made-up data, and draw them all. Then draw the real data on top. Does the real "
            "line hide among the made-up lines? Or does it stand out?",
            "If every made-up set misses a second hump that the real data have, the model misses something. "
            "Perhaps a group column is left out.",
            "The same trick works before the data. Make data from the prior alone. If the made-up values are "
            "absurd, such as marks of minus 200, the prior allows too much.",
            "A check of this kind looks at one picture of the data. Problems it does not draw stay hidden. Pupils "
            "who share a school are one such problem.",
        ),
    ),
]
