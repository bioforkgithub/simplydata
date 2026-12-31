"""Chapter 13 of "Statistics with simplydata": agreement, reliability and diagnostic accuracy.

One Entry per method (docs/stats_book/plan.py says what an entry holds). The code of each entry is taken by key from
an example that a test already runs; the text is written for this book (CC BY 4.0, docs/stats_book/LICENSE).
"""

from __future__ import annotations

from stats_book.plan import Entry

ENTRIES = [
    # ---------------------------------------------------------------- agreement between raters
    Entry(
        keys=("table.find_agreement_between",),
        checklist=("Q01", "Q02", "Q03", "Q04"),
        title="Do two raters agree on groups: Cohen's kappa, weighted kappa, Fleiss' kappa and Krippendorff's alpha",
        question="A nurse and a doctor each rated the same patients as mild, moderate or severe. How well do they "
                 "agree?",
        idea=(
            "Say a nurse and a doctor sort 200 patients into three groups. They give the same answer for 136 of "
            "them. That is 68 %, but some of it is luck. Two raters who guessed would still agree now and then. "
            "How often depends on how often each one uses each answer. Cohen's kappa allows for this chance "
            "agreement. It is 0 when the raters agree only as often as chance would give. Below 0, they agree less "
            "often than chance. It is 1 when they agree "
            "on every row. In between, it says how far they got from chance towards perfect. Kappa has a trap. It "
            "depends on how common each answer is. When one answer is very common, chance agreement is high. Then "
            "kappa can be low even when the raters agree on nearly every row. This is the prevalence paradox. So "
            "simplydata prints the raw agreement beside kappa. With ordered groups, mild against severe is a worse "
            "miss than mild against moderate. near_misses=\"linear\" or \"quadratic\" counts near misses as partly "
            "right. This is weighted kappa. \"quadratic\" counts far misses much worse than near ones. Give the order "
            "with in_order=. Give three columns or more, and you get Fleiss' kappa. "
            "test_method=\"krippendorff\" gives Krippendorff's alpha. It suits any number of raters, and groups, "
            "ordered groups or numbers. It uses every rating, also in rows where a rater is missing. The other "
            "measures leave such rows out."
        ),
        use_when=(
            "Two or more raters each put the same rows into groups, such as mild, moderate or severe.",
            "You want agreement beyond what chance alone would give.",
            "The groups are ordered, and a near miss should count less than a far miss. Add near_misses=.",
        ),
        not_when=(
            "The raters give numbers, such as a blood pressure. Use table.find_agreement_between on columns of "
            "numbers for the intraclass correlation (this chapter).",
            "One of the two columns is the truth, such as a lab result. Use table.compare_to_truth (this chapter).",
            "You want to know whether the raters disagree more often in one direction, such as the nurse rating "
            "higher. Use table.compare_before_and_after for McNemar's or Bowker's test (chapter 4).",
            "You want to know whether two columns are linked, not whether they agree. Use table.compare_counts_of "
            "(chapter 6).",
        ),
        code=("help:table.find_agreement_between",),
        reading=(
            "The nurse and the doctor give the same rating for 136 of the 200 patients. That is 68.0 %. Raters "
            "who guessed with the same habits would agree on about 33.9 %. Cohen's kappa is 0.516, with a 95 % "
            "interval from 0.418 to 0.614. So they got about half of the way from chance to perfect. Say the two "
            "agreed only by chance. Then agreement this high or higher would turn up in fewer than 1 study in 10,000 "
            "(p < 0.0001). That only shows that they agree better than chance. It does not show that they agree "
            "well. Look at the 32 % of patients they rated differently. The second part of the output is for two "
            "columns of numbers. It gives the intraclass correlation of two devices, which the next entry "
            "explains. In a report, write it like this. \"The nurse and the doctor agreed on 136 of 200 patients "
            "(68.0 %). Cohen's kappa was 0.516 (95 % CI 0.418 to 0.614).\""
        ),
        references=("cohen1960", "fleiss1971", "feinstein1990", "hayes2007"),
        terms=("rater", "raw agreement", "chance agreement", "Cohen's kappa", "prevalence paradox", "weighted kappa",
               "Fleiss' kappa", "Krippendorff's alpha"),
        further=(
            "Two doctors look at the same 100 X-rays. Each says broken or not broken. They agree on 90 of them. "
            "That sounds good.",
            "But say 95 of the 100 X-rays show no break. Two doctors who nearly always say not broken will then "
            "agree most of the time. They would agree even without looking closely.",
            "So some agreement comes from chance and habit alone. Kappa asks how much better the raters did than "
            "that. It puts chance agreement at 0 and perfect agreement at 1. This is why a high share of agreement can "
            "go with a low kappa.",
            "A kappa of one half means they went half the way from chance to perfect. Always look at both "
            "numbers: the share of agreement and kappa.",
        ),
    ),
    Entry(
        keys=("table.find_agreement_between columns of numbers",),
        checklist=("Q05",),
        title="Do two devices agree on numbers: the intraclass correlation (ICC)",
        question="Two devices measured the same 200 patients. How well do their readings agree?",
        idea=(
            "Say two devices measure the same patients. A correlation (chapter 7) is not enough here. It stays high "
            "when one device always reads 10 higher. The intraclass correlation, or ICC, asks a stricter question. "
            "Chapter 12 met the ICC as the share of the spread that lies between groups. Here each patient is a "
            "group, and the two readings are its rows. "
            "How much of the spread of the readings comes from real differences between patients? The rest comes "
            "from the devices disagreeing. The ICC usually runs from 0 to 1, and 1 means perfect agreement. There are "
            "several forms of the ICC, and they give different answers. So a report must name the form, and "
            "simplydata always prints it. By default it gives ICC(A,1). That is absolute agreement for one rater, "
            "with the raters a sample of many possible ones. Shrout and Fleiss call it ICC(2,1). It answers the "
            "usual question: can I use one device and trust its reading? Absolute agreement counts a device that "
            "always reads higher as disagreeing. checking_for=\"consistency\" ignores such a fixed gap. "
            "of=\"average of raters\" gives the ICC of the average reading. raters=\"different per row\" suits "
            "rows that each had their own raters. The interval follows McGraw and Wong. The error of one reading, "
            "and the smallest change you can trust, are not in simplydata yet."
        ),
        use_when=(
            "Two or more raters or devices give numbers for the same rows.",
            "You want one number for how well they agree, with its interval.",
            "You plan to use one device's reading on its own and want to know if you can trust it.",
        ),
        not_when=(
            "The raters put rows into groups. Use table.find_agreement_between on columns of groups for kappa "
            "(this chapter).",
            "You want to know how far apart two devices can be for one patient. Use table.find_limits_of_agreement "
            "(this chapter).",
            "The patients differ little from each other. The ICC is then low even when the devices agree well. "
            "Report table.find_limits_of_agreement too (this chapter).",
            "You only want to know whether two columns go up together. Use table.find_correlation_between "
            "(chapter 7).",
        ),
        code=("underneath:table.find_agreement_between columns of numbers",),
        reading=(
            "The first line names the form: ICC(A,1), two-way random. The ICC is 0.939, with a 95 % interval from "
            "0.894 to 0.962. So most of the spread of the readings comes from real differences between patients. "
            "By Koo and Li's guide, the interval runs from good to excellent. Such labels are rough. What is "
            "good enough depends on what the readings are used for. Report the interval, not only the "
            "best guess. The p-value tests an ICC of 0. Say there were truly no agreement. Then an ICC this high or higher "
            "would turn up in fewer than 1 study in 10,000 (p < 0.0001). That is a low bar, so the p-value says "
            "little here. The last line names the form again, in McGraw and Wong's words and in Shrout and "
            "Fleiss' words. The ICC does not say how far apart the devices are, in the units of the reading. The "
            "next entry gives that. In a report, write it like this. \"Agreement between the devices was ICC(A,1) "
            "= 0.939 (two-way random effects, absolute agreement, single measurement; 95 % CI 0.894 to 0.962).\""
        ),
        references=("shrout1979", "mcgraw1996", "koo2016"),
        terms=("intraclass correlation", "ICC form", "absolute agreement"),
        further=(
            "Picture 20 patients, each measured by two devices. The patients differ a lot. Some have low readings "
            "and some have high ones.",
            "The devices differ only a little. For one patient, one device reads 120 and the other 123.",
            "The ICC compares these two kinds of difference. If the gaps between the devices are small next to the "
            "gaps between the patients, the ICC is close to 1. If they are large, it is close to 0.",
            "This has a side effect. Say all the patients are much alike. Then even small gaps between the devices "
            "give a low ICC. So the same two devices can get a high ICC in one study and a low one in another. The "
            "limits of agreement of the next entry do not have this problem.",
        ),
    ),
    Entry(
        keys=("table.find_limits_of_agreement",),
        checklist=("Q06", "Q07"),
        title="How far apart two methods can be: Bland-Altman limits of agreement and Lin's concordance",
        question="If I swap one device for the other, how far apart can the two readings be for one patient?",
        idea=(
            "Take each patient and subtract the reading of device b from that of device a. The average of these "
            "differences says how much device a reads higher or lower, on average. The differences also spread "
            "around that average. find_limits_of_agreement gives the range in which about 95 % of the differences "
            "lie. It is the average difference plus and minus 1.96 standard deviations of the differences. These "
            "are the limits of agreement. They answer a practical question, in the units of the reading. For one "
            "patient, how far apart can the two devices be? Each limit comes with a 95 % interval, because a "
            "sample gives only an estimate. With few rows, these intervals are a little too narrow. The limits "
            "are not a test. They do not say whether the devices agree well enough. That is a question for your "
            "field, and it should be settled beforehand. Say you decide beforehand that a gap of up to 10 is "
            "harmless. Then both limits should lie between -10 and 10. To be safe, the far ends of their intervals "
            "should too. The limits assume that the differences are roughly "
            "bell-shaped, and of the same size across the range. The picture of the next entry checks that. The "
            "output also gives Lin's concordance correlation. It is like a correlation, but it drops when one "
            "device reads higher than the other. test_method=\"lin\" on find_agreement_between gives it alone."
        ),
        use_when=(
            "Two ways of measuring give numbers in the same units for the same rows.",
            "You want to know whether one method can replace the other.",
            "You know beforehand how big a difference would matter.",
        ),
        not_when=(
            "The two columns measure in different units, such as a score and a level. Use "
            "table.find_correlation_between or table.fit_line (chapter 7).",
            "The gaps grow with the size of the reading. Then one pair of limits does not fit all readings. Check "
            "this with chart.draw_difference_dots (this chapter).",
            "Each patient was measured several times by each method. These limits count each row as a new "
            "patient. Limits for repeated readings are not in simplydata yet; chapter 12 covers repeated measures "
            "with grouped_by=.",
            "You want one number for agreement. Use table.find_agreement_between for the ICC (this chapter).",
        ),
        code=("help:table.find_limits_of_agreement",),
        reading=(
            "Device a reads on average 2.18 lower than device b. The 95 % interval of this average difference runs "
            "from -2.86 to -1.50. It does not reach 0, so device a reads a little lower. For about 95 % of patients "
            "like these, a minus b lies between -11.7 and 7.33. These are the limits of agreement. So for one patient, device a "
            "may read up to about 12 lower or 7 higher than device b. The lower limit has a 95 % interval from "
            "-12.9 to -10.5. The upper limit has one from 6.16 to 8.50. Whether gaps of this size matter is for "
            "the field to judge. Lin's concordance correlation is 0.939 (95 % CI 0.920 to 0.953). It matches the "
            "ICC of the previous entry. The two are close cousins, and both drop when the patients differ little. "
            "In a report, write it like this. \"Device a read on average 2.18 units lower than device b (95 % CI -2.86 to "
            "-1.50). The 95 % limits of agreement were -11.7 to 7.33.\""
        ),
        references=("bland1986", "bland1999", "carkeet2015", "lin1989"),
        terms=("limits of agreement", "Lin's concordance correlation"),
        further=(
            "Two scales weigh the same parcels. On average, scale A shows a little less than scale B. That average "
            "hides the gaps for single parcels.",
            "For some parcels the two scales differ by almost nothing. For others they differ by half a kilo. The "
            "limits of agreement show the range of these gaps. They are set so that about 95 in 100 parcels fall "
            "inside.",
            "A correlation cannot tell you this. Two scales can rise and fall together and still differ by a kilo "
            "every time.",
            "Whether the limits are good enough is not a question for statistics. A gap that is harmless for "
            "parcels may matter a lot for babies. Decide what gap you can live with before you look.",
        ),
    ),
    Entry(
        keys=("draw_difference_dots",),
        checklist=(),
        title="Drawing the differences: the Bland-Altman plot",
        question="How do I see whether two methods disagree more for some patients than for others?",
        idea=(
            "The limits of agreement rest on two promises. The differences should be about the same size across "
            "the range of readings. And they should be roughly bell-shaped. draw_difference_dots shows whether "
            "they are. Each dot is one patient. Across, it puts the average of the two readings. Up, it puts the "
            "difference, first minus second. One line marks the average difference, and two more mark the limits "
            "of agreement. Shaded bands show the 95 % interval of each limit. Why the average across, and not one "
            "of the readings? When both methods carry error, the average is the best guess of the true value. "
            "Plotting the difference against one reading alone makes a false slope appear. Look for three things. "
            "Do the dots form an even band? Does the band widen to the right? Do the dots slope up or down? A "
            "widening band means the gap grows with the size of the reading. A slope often means one method reads "
            "higher for high values and lower for low ones. It can also mean that one method has more random "
            "error. Either way, one pair of limits does not suit all patients."
        ),
        use_when=(
            "You have found the limits of agreement and want to check their promises.",
            "You want a picture of how two methods compare, patient by patient.",
            "You want to show readers the gaps, not only the limits.",
        ),
        not_when=(
            "You want the limits as numbers with their intervals. Use table.find_limits_of_agreement (this "
            "chapter).",
            "The two methods measure in different units. Draw one against the other with chart.draw_dots "
            "(chapter 7).",
            "The methods give groups, not numbers. Use table.find_agreement_between (this chapter).",
        ),
        code=("help:draw_difference_dots",),
        reading=(
            "Each dot is one of the 200 patients. Across is the average of the two devices, from about 90 to "
            "165. Up is device a minus device b. The middle line, below 0, marks the average difference of the "
            "previous entry. The two outer lines are the limits of agreement. The grey bands around them show "
            "their 95 % intervals. The dots form an even band. There is no clear sign that it widens to the right "
            "or slopes. So one pair of limits looks fit for small and large readings alike. A few dots lie "
            "outside the limits. That is expected. The limits are meant to hold 95 in every 100 patients, so some "
            "10 of the 200 may fall outside. Had the band opened like a funnel, the limits would be too wide for "
            "small readings and too narrow for large ones. In a report, write it like this. \"Figure 1 shows the "
            "differences between the devices against their average. The differences showed no clear change in "
            "spread or level with the size of the readings.\""
        ),
        references=("bland1986", "bland1995", "bland1999"),
        terms=("Bland-Altman plot",),
        further=(
            "Picture one dot for each patient. Its height is the gap between the two readings. Its place across is "
            "the size of the reading.",
            "If the dots form a flat, even band, one pair of limits fits everyone.",
            "Sometimes the band opens like a funnel. Small readings then differ by little, and large readings by a "
            "lot. One pair of limits would be too wide for small readings and too narrow for large ones.",
            "Sometimes the band tilts. Then one method may read higher at one end and lower at the other. Or one "
            "method may just have more random error than the other.",
            "The picture shows these problems at once. The numbers alone hide them.",
        ),
    ),
    # ---------------------------------------------------------------- reliability of a questionnaire
    Entry(
        keys=("table.find_reliability_of",),
        checklist=("Q08", "Q09"),
        title="Do the items of a questionnaire hang together: Cronbach's alpha",
        question="My questionnaire has five questions that should measure the same thing. Do the answers hang "
                 "together?",
        idea=(
            "Say five questions all ask about pain, each scored from 1 to 5. In this book, each question is an "
            "item. A patient in much pain should score high on most items. If the items measure the same thing, "
            "their scores go up and down together across patients. Cronbach's alpha turns this into one number, "
            "usually between 0 and 1. It is high when the items go together, and when there are many of them. "
            "find_reliability_of gives alpha with Feldt's 95 % interval. It also gives alpha with each item left "
            "out. If leaving one out raises alpha, that item may not fit with the rest. Alpha has limits. It rises "
            "with the number of items, even when they go together no better. A high alpha does not show that the "
            "items measure one thing. Two separate traits can give a high alpha too. Items that share wording can push "
            "alpha up too. Alpha also assumes that every item is tied equally strongly to the trait. If not, alpha "
            "tends to come out too low. McDonald's omega drops that assumption, and many methodologists "
            "prefer it. simplydata does not give omega yet. Models of single items, such as the Rasch model, are "
            "not in simplydata yet either."
        ),
        use_when=(
            "Several items are meant to measure one trait, such as pain or worry.",
            "Each row is one person and each column one item, scored as numbers.",
            "You want the usual summary of how the items hang together, with an interval.",
        ),
        not_when=(
            "You want to know how many traits the items measure. Use table.find_hidden_factors_behind (chapter "
            "17).",
            "You want to know whether two raters agree. Use table.find_agreement_between (this chapter).",
            "The items are tied to the trait with very different strengths. Alpha then gives too low a value, and "
            "omega fits better. table.find_hidden_factors_behind shows these strengths (chapter 17).",
        ),
        code=("help:table.find_reliability_of",),
        reading=(
            "Cronbach's alpha for the five items is 0.865. Its 95 % interval runs from 0.833 to 0.893, by Feldt's "
            "method. The output counts 5 items and 200 rows. The next line looks at each item in turn. No item "
            "raises alpha when it is left out. The highest alpha without one item is 0.848, without item_1. So "
            "every item adds to how the scale hangs together. The last line repeats a warning. Alpha rises with "
            "the number of items. It does not show that the items measure one thing. To check that, look for "
            "hidden factors (chapter 17). The table given back holds alpha, and alpha without each item. In a "
            "report, write it like this. \"The five items had a Cronbach's alpha of 0.865 (95 % CI 0.833 to "
            "0.893, Feldt). No item raised alpha when it was left out.\""
        ),
        references=("cronbach1951", "feldt1965", "feldt1987", "mcneish2018"),
        terms=("item", "reliability", "Cronbach's alpha", "McDonald's omega"),
        further=(
            "A questionnaire often asks the same thing in several ways. I am often on edge. My thoughts will not "
            "stop. I find it hard to relax.",
            "Each answer alone is a rough measure. Added up, the answers make a better one. The chance ups and "
            "downs of single answers partly cancel out.",
            "That only works if the items measure the same thing. If they do, people who score high on one item "
            "tend to score high on the others.",
            "Reliability is the share of the spread of the total score that is real, not noise. Cronbach's alpha "
            "estimates it from how strongly the items go together.",
            "More items give a higher alpha. So a long questionnaire can look good even when its items are weak.",
        ),
    ),
    # ---------------------------------------------------------------- diagnostic tests: a yes-or-no test
    Entry(
        keys=("table.compare_to_truth",),
        checklist=("R01",),
        title="How well a yes-or-no test finds the truth: sensitivity, specificity and predictive values",
        question="My rapid test says positive or negative. How often is it right, compared with what was really "
                 "there?",
        idea=(
            "Say 200 patients take a rapid test. A better test shows who is really infected. That better test is "
            "the reference standard. Each patient falls into one of four cells of a two-by-two table. The test is positive in an "
            "infected patient: a true positive. It misses an infected patient: a false negative. It is positive "
            "in a patient without infection: a false positive. Or it rightly clears a patient: a true negative. "
            "Sensitivity is the share of infected patients that the test finds. Specificity is the share of the "
            "others that it clears. The positive predictive value is the share of positive results that are "
            "right. The negative predictive value is the share of negative results that are right. "
            "compare_to_truth gives all four, each with an exact 95 % interval. It writes them as counts out of "
            "1000 people, which are easier to read than shares. It also gives the likelihood ratios of the next "
            "entry. The predictive values depend on how common the condition is. In this table, 25 % are infected. "
            "Where only 1 % are infected, most positive results would be wrong. prevalence= gives the predictive "
            "values for another share. Sensitivity and specificity do not depend on how common the condition is. "
            "But they can change with the mix of patients. A test finds severe cases more easily than mild ones."
        ),
        use_when=(
            "A test gives a yes-or-no answer, and a better test shows the truth for the same people.",
            "You want the share of cases the test finds, and the share of others it clears.",
            "You report a study of a test's accuracy, which needs these shares with their intervals.",
        ),
        not_when=(
            "The test gives a number, such as a blood level. Use table.compare_to_truth on that column for the "
            "ROC curve (this chapter).",
            "You only have the four counts from a paper. Use sdata.compare_to_truth (this chapter).",
            "Neither column is the truth: both are tests of equal standing. Use table.find_agreement_between for "
            "kappa (this chapter).",
        ),
        code=("underneath:table.compare_to_truth",),
        reading=(
            "The first line says what counts as positive: a positive rapid test, against infected = yes. Then come "
            "the four shares, as counts out of 1000 people like these. Of 250 infected people, the test finds 195. "
            "That is a sensitivity of 78.0 % (95 % CI 64.0 % to 88.5 %). Of 750 people without infection, it "
            "clears 700. That is a specificity of 93.3 % (88.1 % to 96.8 %). Of 245 positive results, 195 are "
            "right. That is a positive predictive value of 79.6 %. Of 755 negative results, 700 are right: a "
            "negative predictive value of 92.7 %. The interval of the sensitivity is wide, because only 50 of the 200 patients were "
            "infected. The predictive values hold only where 25 % are infected. The code then keeps the row of "
            "sensitivity from the table that the word gives back. In a report, write it like this. \"Against "
            "the reference standard, the rapid test had a sensitivity of 78.0 % (95 % CI 64.0 % to 88.5 %). Its "
            "specificity was 93.3 % (95 % CI 88.1 % to 96.8 %).\""
        ),
        references=("bossuyt2015", "clopper1934", "gigerenzer1995", "altman1994"),
        terms=("reference standard", "true positive", "false negative", "false positive", "true negative",
               "sensitivity", "specificity", "positive predictive value", "negative predictive value"),
        further=(
            "Picture a test for an infection. It can go right in two ways and wrong in two ways.",
            "It can say yes to someone who has the infection, or no to someone who does not. Those are the right "
            "answers. It can say no to someone who has it. That is a false negative: a missed case. It can say yes to someone who "
            "does not have it. That is a false positive.",
            "Sensitivity looks only at the people who have the infection. It asks what share of them the test "
            "finds. Specificity looks only at the people who do not. It asks what share of them the test clears.",
            "A patient with a positive result asks a different question. How likely is it that I really have it? "
            "That is the positive predictive value. It depends on how common the infection is.",
        ),
    ),
    Entry(
        keys=("sdata.compare_to_truth",),
        checklist=("R02",),
        title="From four counts, and for another setting: likelihood ratios and the diagnostic odds ratio",
        question="A paper gives the four counts of a test. How much does a positive or a negative result change "
                 "the chance of disease?",
        idea=(
            "Sometimes you have no table, only four counts from a paper. sdata.compare_to_truth takes them by name. "
            "found counts the true positives and missed the false negatives. false_alarms counts the false "
            "positives and correct_negatives the true negatives. A false alarm here is a positive result in someone "
            "without the condition. It is the false alarm of chapter 3, for one person instead of one test. The "
            "word gives the same shares as the previous "
            "entry, and the likelihood ratios. The positive likelihood ratio says how many times as common a "
            "positive result is in people with the condition as in people without. As a rough guide, a value of 10 "
            "or more makes the condition much more likely. The negative likelihood ratio says the same for a "
            "negative result. A value below 0.1 makes it much less likely. How much depends on how likely it was "
            "before the test. Unlike the predictive values, the likelihood ratios "
            "do not depend directly on how common the condition is. The diagnostic odds ratio divides the positive "
            "likelihood ratio by the negative one. It gives one number for the whole test, but hides which kind of "
            "mistake the test makes. It is in the table that the word gives back. The second form takes sensitivity, specificity "
            "and prevalence, in percent. It shows what the test would do where the condition is rarer. It gives "
            "no intervals, because there are no counts behind it."
        ),
        use_when=(
            "A paper or a report gives the four counts of a test against the truth.",
            "You want the likelihood ratios, with their intervals.",
            "You want to see how the predictive values change where the condition is rarer or more common.",
        ),
        not_when=(
            "You have the rows of the patients. Use table.compare_to_truth (this chapter), which counts them for "
            "you.",
            "The counts come from several studies. Combining studies is in chapter 16, with table.combine_studies. "
            "A joint model of sensitivity and specificity across studies is not in simplydata yet.",
            "The test gives a number. Use table.compare_to_truth on that column (this chapter).",
        ),
        code=("help:sdata.compare_to_truth",),
        reading=(
            "The first part reads the four counts. Of the 1000 people, 50 have the condition. The test finds 45 of "
            "them: a sensitivity of 90.0 %. It clears 920 of the 950 others: a specificity of 96.8 %. The positive "
            "likelihood ratio is 28.5 (95 % CI 19.8 to 41.0). So a positive result is 28.5 times as common in "
            "people with the condition as in people without. The negative likelihood ratio is 0.103 (0.0450 to "
            "0.237). Still, only 45 of the 75 positive results are right: 60.0 %. The condition is rare here, at "
            "5.00 %, so the false positives add up. The second part puts a test with a sensitivity of 90 % and a "
            "specificity of 95 % where 1 % have the condition. Then only some 9 of 59 positive results are right: "
            "15.4 %. In a report, write it like this. \"The positive likelihood ratio was 28.5 (95 % CI 19.8 to 41.0). The negative "
            "likelihood ratio was 0.103 (95 % CI 0.0450 to 0.237).\""
        ),
        references=("deeks2004", "glas2003", "altman1994", "gigerenzer1995"),
        terms=("likelihood ratio", "diagnostic odds ratio"),
        further=(
            "Before a test, a doctor has a rough idea of how likely a disease is. Say it is 1 in 10.",
            "The test result should change that idea. A positive result should raise it, and a negative result "
            "should lower it. The likelihood ratio says by how much.",
            "Say the positive likelihood ratio is 10. A positive result is then ten times as common in sick people "
            "as in healthy ones. That turns odds of 1 to 9 into odds of 10 to 9. The chance of disease is now a bit "
            "more than one half.",
            "A ratio of 1 means the result changes nothing. So a ratio far above 1, or far below it, moves the "
            "chance a lot. A ratio near 1 hardly moves it.",
        ),
    ),
    # ---------------------------------------------------------------- diagnostic tests: a test that gives a number
    Entry(
        keys=("table.compare_to_truth a column of numbers",),
        checklist=("R03", "R05"),
        title="A test that gives a number: the ROC curve, the AUC and the best cut-off",
        question="CRP is a blood level, not a yes or no. How well does it pick out infected patients, and where "
                 "should the cut-off be?",
        idea=(
            "Many tests give a number, such as a CRP level. To get a yes or no, you choose a test cut-off. Values "
            "at or above it count as positive. A low cut-off finds more of the infected patients, but clears fewer "
            "of the others. A high cut-off does the opposite. The ROC curve tries every cut-off and shows this "
            "trade-off. The area under it, the AUC, sums up the whole curve. This is not the AUC of drug levels in "
            "chapter 12. It is the chance that a random "
            "infected patient scores higher than a random patient without infection. An AUC of 0.5 is no better "
            "than tossing a coin, and 1 is perfect. compare_to_truth gives the AUC with DeLong's 95 % interval. "
            "Higher scores count as positive, and positive_when=\"lower\" turns that round. It also finds the best "
            "cut-off by Youden's index. That is the cut-off with the largest sensitivity plus specificity. Then it "
            "gives the shares of the previous entries at that cut-off. A cut-off chosen on the same data looks "
            "better here than it will on new patients. So check it in new data, or give a cut-off chosen "
            "beforehand with cut_off=. Other rules choose other cut-offs, so say which rule you used."
        ),
        use_when=(
            "A test gives a number or a score, and a better test shows the truth.",
            "You want one number for how well the score separates the two groups, with its interval.",
            "You want a cut-off to propose, knowing that it needs checking in new data.",
        ),
        not_when=(
            "You want to know whether one score beats another on the same patients. Use table.compare_accuracy "
            "(this chapter).",
            "Your cut-off was fixed beforehand. Give it with cut_off= (this chapter).",
            "The condition is rare and the positive results matter most. A precision-recall curve suits that, and "
            "it is not in simplydata yet. cut_off= gives the predictive values at one cut-off (this chapter).",
            "The score is a predicted chance from a model. Check whether the chances are right with "
            "table.check_model_of (chapter 9).",
        ),
        code=("underneath:table.compare_to_truth a column of numbers",),
        reading=(
            "The AUC of CRP is 0.893 (95 % CI 0.845 to 0.940). Pick one infected and one uninfected patient at "
            "random. In some 89 of 100 such pairs, the infected one has the higher CRP. The best cut-off by Youden's index is "
            "2.15. So a CRP of 2.15 or more counts as positive. At that cut-off, the sensitivity is 90.0 % (78.2 % "
            "to 96.7 %). The specificity is 78.0 % (70.5 % to 84.3 %). Of 390 positive results per 1000 people, "
            "225 are right. That is a positive predictive value of 57.7 %. The positive likelihood ratio is 4.09 "
            "(2.98 to 5.61). The output warns that a cut-off chosen on these data looks better here than it will "
            "on new data. In a report, write it like this. \"The AUC of CRP was 0.893 (95 % CI 0.845 to 0.940). "
            "At the cut-off with the highest Youden's index, 2.15, the sensitivity was 90.0 % and the specificity "
            "78.0 %. This cut-off was chosen on the same data.\""
        ),
        references=("hanley1982", "youden1950", "perkins2006", "leeflang2008"),
        terms=("test cut-off", "ROC curve", "AUC", "Youden's index"),
        further=(
            "Picture the CRP levels of infected and uninfected patients as two heaps on one line. The infected heap "
            "lies further right, but the heaps overlap.",
            "A cut-off puts a mark through them. Everyone right of the mark counts as positive. Move the mark left, "
            "and you catch more infected people. But you also catch more people who are well. Move it right, and "
            "the opposite happens.",
            "No mark is perfect when the heaps overlap. The ROC curve shows every possible mark at once.",
            "The less the heaps overlap, the higher the area under the curve. It is the share of pairs, one from "
            "each heap, in which the infected person has the higher value.",
        ),
    ),
    Entry(
        keys=("draw_trade_off_curve", "draw_trade_off_curve get_numbers_drawn()"),
        checklist=(),
        title="Drawing the ROC curve: found cases against false positives",
        question="How do I draw the ROC curves of two scores, and read off the best cut-off?",
        idea=(
            "draw_trade_off_curve draws the ROC curve of one score or several. Across, it puts the share of "
            "people without the condition who test positive. That is 1 minus the specificity. Up, it puts the "
            "sensitivity. Each point of the curve is one cut-off. The curve starts at the bottom left, where "
            "nobody counts as positive. It ends at the top right, where everybody does. A useless score follows "
            "the diagonal. A good one bends towards the top left corner. The legend gives the AUC of each score, "
            "with DeLong's 95 % interval. A dot marks the best cut-off by Youden's index. That is the point "
            "furthest above the diagonal. get_numbers_drawn() gives back the numbers of the chart as a table. Its "
            "row of the dot holds the best cut-off, with the sensitivity there. Curves of two scores on one chart "
            "show where one beats the other. Whether the gap between their AUCs is more than chance is for the "
            "next entry. Decision curves weigh the costs of the two kinds of mistake. They are not in simplydata "
            "yet."
        ),
        use_when=(
            "You want to show how a score trades found cases against false positives.",
            "You want to compare the curves of two or more scores on the same people by eye.",
            "You want the best cut-off as a number, read from get_numbers_drawn().",
        ),
        not_when=(
            "You want a test of the gap between the AUCs of two scores. Use table.compare_accuracy (this chapter).",
            "You want the shares at one cut-off. Use table.compare_to_truth with cut_off= (this chapter).",
            "Lower scores mean the condition. Add positive_when=\"lower\" (this chapter), or the curve falls below "
            "the diagonal.",
        ),
        code=("help:draw_trade_off_curve", "underneath:draw_trade_off_curve get_numbers_drawn()"),
        reading=(
            "The chart shows one curve for CRP and one for procalcitonin. Both lie above the diagonal, which is no "
            "better than chance. The chart calls the share across false alarms: 1 minus the specificity. The "
            "curve of CRP lies above the other almost everywhere. So at nearly any share of false alarms among "
            "the uninfected, CRP finds more of the infected patients. The legend gives each AUC with its 95 % "
            "interval, as in the entries before. Each curve has a dot at its best cut-off by Youden's index. For "
            "CRP it is 2.15, where 9 in 10 infected patients are found. For procalcitonin it is 0.375, where "
            "only some 6 in 10 are found. The second part draws CRP alone and asks for the numbers drawn. The "
            "first line says the chart holds 72 points in 3 layers: the curve, the diagonal and the dot. The code "
            "keeps the row of the dot. Its value column holds the best cut-off. Its y column holds the "
            "sensitivity, and its x column 1 minus the specificity. In a report, write it like this. \"Figure 1 shows the ROC "
            "curves of CRP and procalcitonin. The cut-off with the highest Youden's index is marked on each.\""
        ),
        references=("delong1988", "youden1950", "perkins2006", "leeflang2008"),
        terms=(),
        further=(
            "Every test with a cut-off trades two kinds of mistake. Lower the cut-off, and fewer sick people are "
            "missed. But more healthy people get a positive result.",
            "The curve draws this trade for every cut-off at once. Its height is the share of sick people found. "
            "Its place across is the share of healthy people wrongly flagged.",
            "A perfect test would jump straight to the top left corner: all found, none wrongly flagged. A test "
            "that guesses would follow the diagonal.",
            "The best cut-off depends on what each mistake costs. Missing a cancer is worse than a second test for "
            "a healthy person. Youden's index gives sensitivity and specificity the same weight. That weighs the "
            "two mistakes alike only when half the people have the condition. When they cost different amounts, "
            "use the curve to pick the point whose trade suits your costs.",
        ),
    ),
    Entry(
        keys=("table.compare_accuracy",),
        checklist=("R04",),
        title="Which of two scores is better: comparing two AUCs with DeLong's test",
        question="CRP and procalcitonin were measured in the same patients. Which one picks out infection better?",
        idea=(
            "Two scores measured in the same patients each have an AUC. compare_accuracy tests whether the two "
            "AUCs differ. The same patients give both scores, so the two AUCs are linked. A patient who is hard to "
            "sort for one score is often hard for the other too. DeLong's test allows for this link. It gives the "
            "difference in AUC with its 95 % interval, a z value and a p-value. It makes no assumption about the "
            "shape of the scores. Higher scores count as positive for both, and positive_when=\"lower\" turns "
            "that round. A higher AUC means better sorting of patients. It does not mean better predicted chances. "
            "Say a model gives each patient a chance of infection. Two more questions then matter. Are the "
            "chances right, group by group? That is calibration. How far are the chances from what happened? The "
            "Brier score measures that. table.check_model_of gives both for a yes-or-no model (chapter 9). The "
            "next entry gives both for a column of chances made elsewhere."
        ),
        use_when=(
            "Two scores were measured on the same people, and the truth is known.",
            "You want to know whether one score separates the groups better than the other.",
            "You want the difference in AUC with its interval, not only two separate AUCs.",
        ),
        not_when=(
            "The two scores come from different people. This test is for the same people. The unpaired DeLong "
            "test, R pROC roc.test(paired = FALSE), is not in simplydata yet. Report each AUC with its interval "
            "from table.compare_to_truth (this chapter). Overlapping intervals do not show that the AUCs are "
            "equal.",
            "One score is a model, and the other the same model plus one column. DeLong's test is then too "
            "cautious. Compare the two models with table.compare_models (chapter 9).",
            "You want to know whether predicted chances are right. Use show=\"how true the chances are\" in "
            "table.compare_to_truth (next entry, this chapter), or table.check_model_of for your own model "
            "(chapter 9).",
            "You want to see where one score beats the other. Draw both with chart.draw_trade_off_curve (this "
            "chapter).",
        ),
        code=("help:table.compare_accuracy",),
        reading=(
            "The AUC of CRP is 0.893 (95 % CI 0.845 to 0.940). The AUC of procalcitonin is 0.715 (0.636 to "
            "0.795). The difference is 0.177, with a 95 % interval from 0.0853 to 0.270. Both AUCs come from the "
            "same 200 patients, and DeLong's test allows for that. Say the two scores were truly equally good. "
            "Then a difference this big or bigger would turn up in fewer than 1 study in 1000 (p = 0.0002). So "
            "CRP sorts the patients better. The gain could be as small as 0.0853 or as large as 0.270. The test "
            "gives z = 3.77. Note that this says nothing about the best cut-off of either score. In a report, "
            "write it like this. \"The AUC was 0.893 (95 % CI 0.845 to 0.940) for CRP. It was 0.715 (95 % CI 0.636 to "
            "0.795) for procalcitonin. The difference was 0.177 (95 % CI 0.0853 to 0.270; DeLong's test, "
            "p = 0.0002).\""
        ),
        references=("delong1988", "vancalster2019", "brier1950"),
        terms=("DeLong's test",),
        further=(
            "Two blood tests are tried on the same patients. Each gets an area under its ROC curve. One area is "
            "larger. Is that test truly better, or was it luck?",
            "The two areas come from the same people. A patient whom one test gets wrong is often hard for the "
            "other test too. "
            "So the two areas move together from sample to sample.",
            "A fair comparison must allow for that. DeLong's test does. With the same people in both, even a "
            "smaller real gap can be found.",
            "The area only measures how well a test puts sick people above well people. It does not say whether a "
            "predicted chance of 30 % means 30 in 100.",
        ),
    ),
    # ---------------------------------------------------------------- book gaps, batch E3: R07 (chances made elsewhere)
    Entry(
        keys=('table.compare_to_truth show="how true the chances are"', "table.compare_to_truth with_picture="),
        checklist=("R07",),
        title="Are chances made elsewhere right: the Brier score and the calibration slope",
        question="A model made on other women gives each of my women a chance of diabetes. Are these chances "
                 "right for my women?",
        idea=(
            "Say a model made on other women gives each of 332 women a chance of diabetes. You know which women have "
            "it. Are the chances right? compare_to_truth with show=\"how true the chances are\" checks a column of "
            "chances from 0 to 1. Its other name is show=\"calibration\". The answer has three parts. The Brier score "
            "is the average squared distance between each chance and what happened: 1 for yes, 0 for no. 0 is "
            "perfect. Beside it stands the Brier score of giving every row the same chance, the share of yes in these "
            "rows. R DescTools works out both, as check_model_of does (chapter 9). Then two logistic regressions "
            "(chapter 10) of the truth on the log odds of the chances give two more numbers. The calibration "
            "intercept asks whether the chances are too high or too low overall. The calibration intercept is also "
            "called calibration in the large. 0 is right. Below 0, the chances are too high; above 0, too low. The "
            "calibration slope, which Cox proposed in 1958, asks whether the chances spread too far. 1 is right. "
            "Below 1, they are too extreme. Above 1, they are too cautious. with_picture=True draws the calibration "
            "picture instead (chapter 9). Chances of exactly 0 or 1 have no log odds. So those rows are left out of "
            "the intercept and slope, and a note says so. If those two fits fail, a note says so; the Brier score is "
            "still given."
        ),
        use_when=(
            "The chances come from somewhere else: another study, a paper or another program.",
            "You know for each row what really happened, yes or no.",
            "There are at least 100 rows with yes and 100 with no. Vergouwe and colleagues suggest this as a "
            "minimum, so the check can find chances that are clearly off.",
            "You want to know whether the chances can be read as they stand, not only whether they sort the rows.",
        ),
        not_when=(
            "The chances come from your own model of the same rows. Use table.check_model_of, which also gives the "
            "Hosmer-Lemeshow test (chapter 9).",
            "The column holds percents, from 0 to 100. simplydata then stops; divide it by 100 first with "
            "table.add_column, as the stop shows (this chapter).",
            "You only want to know how well a score sorts the rows. Use the AUC of table.compare_to_truth without "
            "show= (this chapter).",
            "There are fewer than about 100 rows with yes or with no. Every number of the check is then unsteady, "
            "the Brier score too. Report all three with their intervals, read the with_picture= picture with care, "
            "and say the sample is small (this chapter).",
        ),
        code=("case:table.compare_to_truth|Pima.te, as the book reads it from R: chances of diabetes for 332 women "
              "from a model of 200 other women (Pima.tr), the Brier score and the calibration intercept and slope",),
        reading=(
            "The code fits a model to the 200 women of \"Pima.tr\". It uses seven measures, such as glucose and age. "
            "Then it gives each of the 332 women of \"Pima.te\" a chance of diabetes, in the column \"risk\". The "
            "model never saw these women. But both sets come from one study, split at random. So this is a fair test "
            "on new women of the same group, not in another place or time. The Brier score is 0.139. Giving every "
            "woman the share with diabetes among these 332, 0.328, would give 0.221. So the chances beat that dull "
            "guess. The calibration slope is 0.953 (95 % CI 0.738 to 1.17). The interval includes 1, so the data "
            "cannot tell whether the chances are too extreme. The calibration intercept is -0.0646 (95 % CI -0.355 to "
            "0.225). There is no clear sign that they are too high or too low overall. There are 109 women with "
            "diabetes and 223 without, so no note about few rows appears. The second call's picture has ten dots, "
            "most close to the diagonal. In a report, write it like this. \"On 332 women the model had not seen, the "
            "Brier score was 0.139. It was 0.221 if every woman got the same chance, the share of yes. The "
            "calibration slope was 0.953 (95 % CI 0.738 to 1.17), and the intercept -0.0646 (95 % CI -0.355 to "
            "0.225).\""
        ),
        references=("brier1950", "cox1958", "vancalster2019", "vergouwe2005"),
        terms=("calibration intercept", "calibration slope"),
        further=(
            "A weather forecast says there is a 30 % chance of rain. Is that forecast any good? One day cannot "
            "tell you. It rains, or it does not.",
            "But take all the days given a 30 % chance. If it rained on about 30 in 100 of them, the forecasts "
            "were right. That is calibration.",
            "Chances can go wrong in two ways. They can all be too high, or all too low. Or they can be too bold: "
            "the high ones too high and the low ones too low.",
            "The Brier score averages how far the chances were from what happened, in one number. Smaller is "
            "better. On its own, it is hard to judge. So compare it with a dull forecast that gives everyone the "
            "same chance.",
            "A model often looks better on the rows it was made from. So check its chances on rows it never saw. "
            "New people of the same group are a fair test. People from another place or time are a harder one.",
        ),
    ),
]
