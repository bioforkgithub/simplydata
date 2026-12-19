"""The reliability study for book gaps, batch C (design BOOK_GAPS_DESIGN_2026-12-17): one case on real data for each new
option. Each case runs the word and compares it with the parent package called directly (R WRS2, polycor and
PMCMRplus, or NumPy for Hartley's ratio), never with simplydata's own code path.

The data: warpbreaks, npk and PlantGrowth (R datasets), WRS2's own hangover and the study's birthwt (both read from
the installed packages, as r_data.py reads every table of a GPL package) and MASS's survey of students.

Two more cases are the statistics book's own examples of the book-only topics, which need no new word: chances from a
list of every outcome (two dice, a closed form) and centring a column within groups (the made-up practice table
school, checked against pandas). Five more are the book's own, self-contained examples of the new options, each on a
table that suits its method: warpbreaks, birthwt, sleepstudy and sleep read from R, and two fields of meadow.

cases.py loads this file and calls add_to(), which adds the cases below to its own CASES.
"""

from __future__ import annotations

HANGOVER_ALCOHOLIC = """
    d = data[data["group"] == "alcoholic"]
"""
BIRTHWT_SMOKE = """
    import pandas as pd
    d = pd.DataFrame({"bwt": data["bwt"].astype(float), "lwt": data["lwt"].astype(float),
                      "smoke": data["smoke"].map({1: "smoker", 0: "non-smoker"})})
"""
SURVEY_ORDER = """
    t = sdata.table(data)
    t.turn_into_categories("Exer", in_order=["None", "Some", "Freq"])
    t.turn_into_categories("Smoke", in_order=["Never", "Occas", "Regul", "Heavy"])
"""


def _join(*parts: str) -> str:
    import textwrap

    return "\n".join(textwrap.dedent(p).strip("\n") for p in parts) + "\n"


def _rows(names):
    """The ours= lines that read the statistic and the p-value of each term (row) of a result table."""
    pairs = ", ".join(f'"{n} statistic": r.get_cell_at(row={i}, column="statistic"), '
                      f'"{n} p-value": r.get_cell_at(row={i}, column="p-value")' for i, n in enumerate(names))
    return "{" + pairs + "}"


def _cases(Case):
    return [
        # ---------------------------------------------------------------- F4: two and three group columns
        Case("table.compare_averages_of", "warpbreaks: breaks of warp yarn by wool and by tension, Wilcox's two-way "
             "ANOVA on 20 % trimmed averages", "warpbreaks", "real data",
             option='based_on="trimmed averages", for_each_group_in= a list',
             ours=_join("""
                 r = sdata.table(data).compare_averages_of("breaks", for_each_group_in=["wool", "tension"],
                                                           based_on="trimmed averages")
                 assert r.count_rows() == 3
             """, _rows(("wool", "tension", "wool : tension"))), ours_r=("WRS2",),
             r="""
                 d <- data.frame(breaks, wool = factor(wool), tension = factor(tension))
                 f <- WRS2::t2way(breaks ~ wool * tension, data = d, tr = 0.2)
                 list(`wool statistic` = f$Qa, `wool p-value` = f$A.p.value, `tension statistic` = f$Qb,
                      `tension p-value` = f$B.p.value, `wool : tension statistic` = f$Qab,
                      `wool : tension p-value` = f$AB.p.value)
             """, r_packages=("WRS2",), r_tolerance=1e-9,
             note="Python has no factorial ANOVA on trimmed averages, so the check is WRS2's own t2way. Its p-values "
                  "come in steps of 0.001 (0.001 means 0.001 or less)."),
        Case("table.compare_averages_of", "npk: pea yields of 24 plots with and without nitrogen, phosphate and "
             "potash, Wilcox's three-way ANOVA on 20 % trimmed averages", "npk", "real data",
             option='based_on="trimmed averages", for_each_group_in= a list',
             ours=_join("""
                 r = sdata.table(data).compare_averages_of("yield", for_each_group_in=["N", "P", "K"],
                                                           based_on="trimmed averages")
                 assert r.count_rows() == 7
             """, _rows(("N", "P", "K", "N : P", "N : K", "P : K", "N : P : K"))), ours_r=("WRS2",),
             r="""
                 d <- data.frame(yield, N = factor(N), P = factor(P), K = factor(K))
                 f <- WRS2::t3way(yield ~ N * P * K, data = d, tr = 0.2)
                 list(`N statistic` = f$Qa, `N p-value` = f$A.p.value, `P statistic` = f$Qb, `P p-value` = f$B.p.value,
                      `K statistic` = f$Qc, `K p-value` = f$C.p.value, `N : P statistic` = f$Qab,
                      `N : P p-value` = f$AB.p.value, `N : K statistic` = f$Qac, `N : K p-value` = f$AC.p.value,
                      `P : K statistic` = f$Qbc, `P : K p-value` = f$BC.p.value, `N : P : K statistic` = f$Qabc,
                      `N : P : K p-value` = f$ABC.p.value)
             """, r_packages=("WRS2",), r_tolerance=1e-9,
             note="The three-way form, WRS2's own t3way; the six blocks of the field trial are left aside, as t3way "
                  "has no blocks."),
        # ---------------------------------------------------------------- F5: the same people in every group
        Case("table.compare_averages_of", "hangover: symptoms of the 20 sons of alcoholics, each measured three "
             "times, Wilcox's repeated-measures ANOVA on 20 % trimmed averages", "hangover (WRS2)", "real data",
             option='based_on="trimmed averages", matched_by=',
             ours=_join(HANGOVER_ALCOHOLIC, """
                 r = sdata.table(d).compare_averages_of("symptoms", for_each_group_in="time", matched_by="id",
                                                        based_on="trimmed averages")
                 {name: r.get_cell_at(row=0, column=name)
                  for name in ("statistic", "degrees of freedom 1", "degrees of freedom 2", "p-value")}
             """), ours_r=("WRS2",),
             r="""
                 a <- group == "alcoholic"
                 f <- WRS2::rmanova(symptoms[a], time[a], id[a], tr = 0.2)
                 list(statistic = f$test, `degrees of freedom 1` = f$df1, `degrees of freedom 2` = f$df2,
                      `p-value` = f$p.value)
             """, r_packages=("WRS2",), r_tolerance=1e-9,
             note="Python has no repeated-measures test of trimmed averages; the check is WRS2's own rmanova."),
        Case("table.compare_each_pair_of", "hangover: each pair of the three times for the 20 sons of alcoholics, by "
             "the trimmed average of each person's differences, Hochberg's adjustment", "hangover (WRS2)",
             "real data", option='based_on="trimmed averages", matched_by=',
             ours=_join(HANGOVER_ALCOHOLIC, """
                 r = sdata.table(d).compare_each_pair_of("symptoms", for_each_group_in="time", matched_by="id",
                                                         based_on="trimmed averages")
                 assert r.count_rows() == 3
                 {f"{name} {i}": r.get_cell_at(row=i, column=name) for i in range(3)
                  for name in ("trimmed average of the differences", "difference 95 % CI low", "p-value",
                               "p-value (Hochberg)")}
             """), ours_r=("WRS2",),
             r="""
                 a <- group == "alcoholic"
                 f <- WRS2::rmmcp(symptoms[a], time[a], id[a], tr = 0.2)$comp
                 ph <- p.adjust(f[, "p.value"], method = "hochberg")
                 out <- list()
                 for (i in 1:3) {
                     out[[paste("trimmed average of the differences", i - 1)]] <- f[i, "psihat"]
                     out[[paste("difference 95 % CI low", i - 1)]] <- f[i, "ci.lower"]
                     out[[paste("p-value", i - 1)]] <- f[i, "p.value"]
                     out[[paste("p-value (Hochberg)", i - 1)]] <- ph[i]
                 }
                 out
             """, r_packages=("WRS2",), r_tolerance=1e-9,
             note="The pairs in rmmcp's own order; the adjusted p-values from R p.adjust(method = \"hochberg\"), the "
                  "method rmmcp's own significance column uses."),
        # ---------------------------------------------------------------- F19: a mixed design
        Case("table.compare_averages_of", "hangover: symptoms of sons of alcoholics and of controls, each measured "
             "three times, a mixed design on 20 % trimmed averages", "hangover (WRS2)", "real data",
             option='based_on="trimmed averages", matched_by=, for_each_group_in= a list',
             ours=_join("""
                 r = sdata.table(data).compare_averages_of("symptoms", for_each_group_in=["time", "group"],
                                                           matched_by="id", based_on="trimmed averages")
                 assert r.count_rows() == 3
             """, _rows(("group", "time", "group : time"))), ours_r=("WRS2",),
             r="""
                 d <- data.frame(symptoms, group = factor(group), time = factor(time), id = factor(id))
                 f <- WRS2::bwtrim(symptoms ~ group * time, id = id, data = d, tr = 0.2)
                 list(`group statistic` = f$Qa, `group p-value` = f$A.p.value, `time statistic` = f$Qb,
                      `time p-value` = f$B.p.value, `group : time statistic` = f$Qab,
                      `group : time p-value` = f$AB.p.value)
             """, r_packages=("WRS2",), r_tolerance=1e-9,
             note="WRS2's own bwtrim on the table as WRS2 ships it; simplydata sorts the rows first, so this also "
                  "checks that the sorting changes nothing."),
        # ---------------------------------------------------------------- F7: another column allowed for
        Case("table.compare_averages_of", "birthwt: birth weights of babies of smokers and non-smokers, allowing for "
             "the mother's weight, Wilcox's ANCOVA on 20 % trimmed averages", "birthwt", "real data",
             option="allowing_for=",
             ours=_join(BIRTHWT_SMOKE, """
                 r = sdata.table(d).compare_averages_of("bwt", for_each_group_in="smoke", allowing_for="lwt",
                                                        based_on="trimmed averages")
                 assert r.count_rows() == 5
                 {f"{name} {i}": r.get_cell_at(row=i, column=name) for i in range(5)
                  for name in ("lwt", "difference", "difference 95 % CI low", "p-value")}
             """), ours_r=("WRS2",),
             r="""
                 d <- data.frame(bwt, smoke = factor(ifelse(smoke == 1, "smoker", "non-smoker")), lwt)
                 f <- WRS2::ancova(bwt ~ smoke + lwt, data = d, tr = 0.2)
                 out <- list()
                 for (i in 1:5) {
                     out[[paste("lwt", i - 1)]] <- f$evalpts[i]
                     out[[paste("difference", i - 1)]] <- f$trDiff[i]
                     out[[paste("difference 95 % CI low", i - 1)]] <- f$ci.low[i]
                     out[[paste("p-value", i - 1)]] <- f$p.vals[i]
                 }
                 out
             """, r_packages=("WRS2",), r_tolerance=1e-9,
             note="Python has no ANCOVA on trimmed averages; the check is WRS2's own ancova at its own 5 points of "
                  "the mother's weight."),
        # ---------------------------------------------------------------- F18: bootstrap tests
        Case("table.compare_averages_of", "warpbreaks: breaks of warp yarn of wool A and wool B, the bootstrap test "
             "of 20 % trimmed averages (599 resamples, R seed 1)", "warpbreaks", "real data",
             option='p_value_by="bootstrap"',
             ours="""
                 r = sdata.table(data).compare_averages_of("breaks", for_each_group_in="wool",
                                                           based_on="trimmed averages", p_value_by="bootstrap")
                 {name: r.get_cell_at(row=0, column=name)
                  for name in ("statistic", "p-value", "difference 95 % CI low", "difference 95 % CI high")}
             """, ours_r=("WRS2",),
             r="""
                 set.seed(1)
                 f <- WRS2::yuenbt(breaks ~ wool, data = data.frame(breaks, wool = factor(wool)), tr = 0.2,
                                   nboot = 599)
                 list(statistic = f$test, `p-value` = f$p.value, `difference 95 % CI low` = f$conf.int[1],
                      `difference 95 % CI high` = f$conf.int[2])
             """, r_packages=("WRS2",), r_tolerance=1e-9,
             note="The result is random; with the same seed (R set.seed(1)) and the same 599 resamples WRS2 gives the "
                  "same numbers."),
        # ---------------------------------------------------------------- F14 / F15: hidden bell curves
        Case("table.find_correlation_between", "survey: how often 209 students exercise and how much they smoke, the "
             "polychoric correlation", "survey (MASS)", "real data", option='test_method="hidden bell curves"',
             ours=_join(SURVEY_ORDER, """
                 r = t.find_correlation_between("Exer", "Smoke", test_method="hidden bell curves",
                                                show="result table")
                 {name: r.get_cell_at(row=0, column=name)
                  for name in ("r", "standard error", "bell shape check chi-square", "bell shape check p-value")}
             """), ours_r=("polycor",),
             r="""
                 x <- as.integer(factor(Exer, levels = c("None", "Some", "Freq")))
                 y <- as.integer(factor(Smoke, levels = c("Never", "Occas", "Regul", "Heavy")))
                 f <- polycor::polychor(x, y, ML = TRUE, std.err = TRUE)
                 list(r = f$rho, `standard error` = sqrt(f$var[1, 1]), `bell shape check chi-square` = f$chisq,
                      `bell shape check p-value` = pchisq(f$chisq, f$df, lower.tail = FALSE))
             """, r_packages=("polycor",), r_tolerance=1e-6,
             note="Python has no polychoric correlation; the check is polycor's own polychor, maximum likelihood, the "
                  "p-value of its check as polycor prints it. Tolerance 1e-6: polycor's optimiser stops there."),
        Case("table.find_correlation_between", "survey: the height of 209 students and how often they exercise, the "
             "polyserial correlation", "survey (MASS)", "real data", option='test_method="hidden bell curves"',
             ours=_join(SURVEY_ORDER, """
                 r = t.find_correlation_between("Height", "Exer", test_method="hidden bell curves",
                                                show="result table")
                 {name: r.get_cell_at(row=0, column=name) for name in ("r", "standard error")}
             """), ours_r=("polycor",),
             r="""
                 y <- as.integer(factor(Exer, levels = c("None", "Some", "Freq")))
                 f <- polycor::polyserial(Height, y, ML = TRUE, std.err = TRUE)
                 list(r = f$rho, `standard error` = sqrt(f$var[1, 1]))
             """, r_packages=("polycor",), r_tolerance=1e-6,
             note="Python has no polyserial correlation; the check is polycor's own polyserial."),
        # ---------------------------------------------------------------- F13: Hartley's Fmax
        Case("table.compare_spreads_of", "PlantGrowth: dried weights of plants under a control and two treatments, "
             "10 plants each, Hartley's Fmax", "PlantGrowth", "real data",
             option='test_method="biggest over smallest spread"',
             ours="""
                 r = sdata.table(data).compare_spreads_of("weight", for_each_group_in="group",
                                                          test_method="biggest over smallest spread")
                 {"statistic": r.get_cell_at(row=0, column="statistic"),
                  "p-value": r.get_cell_at(row=0, column="p-value")}
             """, ours_r=("PMCMRplus",),
             parent="""
                 v = data.groupby("group")["weight"].var(ddof=1)
                 {"statistic": v.max() / v.min()}
             """, parent_label="pandas: the biggest group variance over the smallest", parent_tolerance=1e-12,
             r="""
                 f <- PMCMRplus::hartleyTest(weight, factor(group))
                 list(statistic = unname(f$statistic), `p-value` = f$p.value)
             """, r_packages=("PMCMRplus",), r_tolerance=1e-12,
             note="The ratio itself is checked by plain arithmetic; its p-value, from Hartley's distribution, by "
                  "PMCMRplus."),
        # ---------------------------------------------------------------- book-only topics: the statistics book's
        # own examples of S1 (chances from a list of every outcome) and F12 (centring), which need no new word
        Case("sdata.list_ways_to_choose", "two dice: a total of 7 in 6 of the 36 outcomes, and 7 or 11 in 8",
             "closed form (no data)", "closed form", option="one_from_each=",
             ours="""
                 dice = sdata.list_ways_to_choose(one_from_each=[[1, 2, 3, 4, 5, 6], [1, 2, 3, 4, 5, 6]])
                 dice.add_row_summary_column("total", columns=["1st", "2nd"], show="total")
                 seven = dice.find_percent_of_rows_where("total", is_equal_to=7)
                 seven_or_eleven = dice.find_percent_of_rows_where("total", is_one_of=[7, 11])
                 {"seven": seven, "seven or eleven": seven_or_eleven}
             """,
             published={"seven": (100 * 6 / 36, 1e-12, "exact: worked out by hand, 6 of the 36 outcomes"),
                        "seven or eleven": (100 * 8 / 36, 1e-12, "exact: worked out by hand, 6 + 2 of the 36 "
                                                                 "outcomes")},
             parent="""
                 import sympy as sp
                 from sympy.stats import Die, P
                 a, b = Die("a", 6), Die("b", 6)
                 {"seven": float(100 * P(sp.Eq(a + b, 7))),
                  "seven or eleven": float(100 * (P(sp.Eq(a + b, 7)) + P(sp.Eq(a + b, 11))))}
             """, parent_label="SymPy sympy.stats (two fair dice)", parent_tolerance=1e-12,
             r="""
                 s <- rowSums(expand.grid(1:6, 1:6))
                 list(seven = 100 * mean(s == 7), `seven or eleven` = 100 * mean(s %in% c(7, 11)))
             """, r_tolerance=1e-12,
             note="The book's example of chances from a list of every outcome (chapter 2): each of the 36 rows is "
                  "equally likely, so a chance is the percent of rows."),
        Case("table.add_column", "school: each pupil's hours less the school's average (group-mean centring), and "
             "the school's average itself", "made-up", "made-up", option="for_each_group_in=",
             ours="""
                 table = sdata.get_example("school")
                 table.add_column("hours_overall", "hours - average(hours)")
                 table.add_column("hours_in_school", "hours - average(hours)", for_each_group_in="school")
                 table.add_column("school_hours", "average(hours)", for_each_group_in="school")
                 table.explain("marks", using=["hours_in_school", "school_hours"], grouped_by="school",
                               p_value_by="satterthwaite")
                 {"pupil 1, centred overall": table.get_cell_at(row=0, column="hours_overall"),
                  "pupil 1, centred in school": table.get_cell_at(row=0, column="hours_in_school"),
                  "pupil 1, school average": table.get_cell_at(row=0, column="school_hours")}
             """,
             parent="""
                 import simplydata as sdata
                 d = sdata.get_example("school").as_pandas()
                 school = d.groupby("school")["hours"].transform("mean")
                 {"pupil 1, centred overall": d["hours"].iloc[0] - d["hours"].mean(),
                  "pupil 1, centred in school": d["hours"].iloc[0] - school.iloc[0],
                  "pupil 1, school average": school.iloc[0]}
             """, parent_label="pandas groupby().transform(\"mean\")", parent_tolerance=1e-12,
             ours_r=("lmerTest",),
             note="The book's example of centring for a mixed model (chapter 12), on the made-up practice table "
                  "school: the centred columns are checked against pandas on the same table. The model uses "
                  "Satterthwaite degrees of freedom, as the book advises with 12 schools."),
        # ---------------------------------------------------------------- the statistics book's own examples of
        # batches A to C, self-contained (each reads its table itself), on tables that suit the method
        Case("table.compare_averages_of", "warpbreaks, as the book reads it from R: breaks of warp yarn by wool and "
             "by tension, Wilcox's two-way ANOVA on 20 % trimmed averages", "warpbreaks", "real data",
             option='based_on="trimmed averages", for_each_group_in= a list',
             ours=_join("""
                 table = sdata.get_example("warpbreaks", from_r_package="datasets")
                 r = table.compare_averages_of("breaks", for_each_group_in=["wool", "tension"],
                                               based_on="trimmed averages")
             """, _rows(("wool", "tension", "wool : tension"))), ours_r=("WRS2",),
             r="""
                 d <- data.frame(breaks, wool = factor(wool), tension = factor(tension))
                 f <- WRS2::t2way(breaks ~ wool * tension, data = d, tr = 0.2)
                 list(`wool statistic` = f$Qa, `wool p-value` = f$A.p.value, `tension statistic` = f$Qb,
                      `tension p-value` = f$B.p.value, `wool : tension statistic` = f$Qab,
                      `wool : tension p-value` = f$AB.p.value)
             """, r_packages=("WRS2",), r_tolerance=1e-9,
             note="The book's example (chapter 8): the same check as the case above, with the table read from R's "
                  "datasets package by sdata.get_example(from_r_package=)."),
        Case("table.compare_averages_of", "birthwt, as the book reads it from R: birth weights of babies of mothers "
             "who did and did not smoke, allowing for the mother's weight, Wilcox's ANCOVA on 20 % trimmed "
             "averages", "birthwt", "real data", option="allowing_for=",
             ours="""
                 table = sdata.get_example("birthwt", from_r_package="MASS")
                 r = table.compare_averages_of("bwt", for_each_group_in="smoke", allowing_for="lwt",
                                               based_on="trimmed averages")
                 {f"{name} {i}": r.get_cell_at(row=i, column=name) for i in range(5)
                  for name in ("lwt", "difference", "p-value")}
             """, ours_r=("WRS2", "MASS"),
             r="""
                 d <- data.frame(bwt, smoke = factor(smoke), lwt)
                 f <- WRS2::ancova(bwt ~ smoke + lwt, data = d, tr = 0.2)
                 out <- list()
                 for (i in 1:5) {
                     out[[paste("lwt", i - 1)]] <- f$evalpts[i]
                     out[[paste("difference", i - 1)]] <- f$trDiff[i]
                     out[[paste("p-value", i - 1)]] <- f$p.vals[i]
                 }
                 out
             """, r_packages=("WRS2",), r_tolerance=1e-9,
             note="The book's example (chapter 8), with smoke as MASS ships it (0 no, 1 yes)."),
        Case("table.compare_averages_of", "meadow: clover in the 10 plots of North field and the 10 of River field, "
             "the bootstrap test of 10 % trimmed averages (599 resamples, R seed 1)", "made-up", "made-up",
             option='p_value_by="bootstrap"',
             ours="""
                 table = sdata.get_example("meadow")
                 table.keep_rows_where("field", is_one_of=["North field", "River field"])
                 r = table.compare_averages_of("clover", for_each_group_in="field", based_on="trimmed averages 10",
                                               p_value_by="bootstrap")
                 {name: r.get_cell_at(row=0, column=name)
                  for name in ("statistic", "p-value", "difference 95 % CI low", "difference 95 % CI high")}
             """, ours_r=("WRS2",),
             r="""
                 # the clover counts of the made-up practice table meadow, in its row order
                 clover <- c(20, 51, 22, 4, 42, 6, 10, 1, 15, 3, 41, 12, 43, 16, 25, 14, 11, 9, 3, 24)
                 field <- factor(rep(c("North field", "River field"), each = 10))
                 set.seed(1)
                 f <- WRS2::yuenbt(clover ~ field, data = data.frame(clover, field), tr = 0.1, nboot = 599)
                 list(statistic = f$test, `p-value` = f$p.value, `difference 95 % CI low` = f$conf.int[1],
                      `difference 95 % CI high` = f$conf.int[2])
             """, r_packages=("WRS2",), r_tolerance=1e-9,
             note="The book's example (chapter 14): two small, lopsided made-up fields and little trimming, where "
                  "WRS2 suggests the bootstrap-t; the counts are typed into R in the table's own row order."),
        Case("table.explain", "sleepstudy, as the book reads it from R: reaction times of 18 people over 10 days, a "
             "random intercept for each person and AR(1) inside each person", "sleepstudy (lme4)", "real data",
             option="neighbours_alike_in_order_of= with grouped_by=",
             ours="""
                 table = sdata.get_example("sleepstudy", from_r_package="lme4")
                 r = table.explain("Reaction", using=["Days"], grouped_by="Subject",
                                   neighbours_alike_in_order_of="Days")
                 {"Days": r.get_cell_at(row=1, column="estimate"),
                  "Days standard error": r.get_cell_at(row=1, column="standard error"),
                  "correlation of neighbours": r.get_cell_at(row=2, column="estimate")}
             """, ours_r=("nlme", "lme4"),
             r="""
                 d <- data.frame(Reaction = Reaction, Days = Days, Subject = factor(Subject))
                 m <- nlme::lme(Reaction ~ Days, random = ~ 1 | Subject, data = d, method = "REML",
                                correlation = nlme::corAR1(form = ~ Days | Subject))
                 tt <- summary(m)$tTable
                 list(Days = tt["Days", "Value"], `Days standard error` = tt["Days", "Std.Error"],
                      `correlation of neighbours` = coef(m$modelStruct$corStruct, unconstrained = FALSE)[[1]])
             """, r_packages=("nlme",), r_tolerance=1e-5,
             note="The book's example (chapter 12): days are evenly spaced, so simplydata uses corAR1. Python has no "
                  "mixed model with correlated neighbours, so the check is R alone."),
        Case("draw_error_bars", "sleep, as the book reads it from R: the same 10 patients with each of two drugs, "
             "plain and within-subject 95 % intervals, read back from the charts", "Student's sleep data",
             "real data", option="matched_by=",
             ours="""
                 table = sdata.get_example("sleep", from_r_package="datasets")
                 plain = sdata.chart(table)
                 plain.draw_dots(x="group", y="extra").draw_error_bars("confidence interval")
                 within = sdata.chart(table)
                 within.draw_dots(x="group", y="extra").draw_error_bars("confidence interval", matched_by="ID")
                 plain_bars = plain.get_numbers_drawn()
                 plain_bars.keep_rows_where("kind", is_equal_to="error bar")
                 within_bars = within.get_numbers_drawn()
                 within_bars.keep_rows_where("kind", is_equal_to="error bar")
                 {"plain half width, drug 1": (plain_bars.get_cell_at(row=0, column="high")
                                               - plain_bars.get_cell_at(row=0, column="low")) / 2,
                  "plain half width, drug 2": (plain_bars.get_cell_at(row=1, column="high")
                                               - plain_bars.get_cell_at(row=1, column="low")) / 2,
                  "within-subject half width, drug 1": (within_bars.get_cell_at(row=0, column="high")
                                                        - within_bars.get_cell_at(row=0, column="low")) / 2,
                  "within-subject half width, drug 2": (within_bars.get_cell_at(row=1, column="high")
                                                        - within_bars.get_cell_at(row=1, column="low")) / 2}
             """, ours_r=("Rmisc",),
             r="""
                 d <- data.frame(extra = extra, group = factor(group), ID = factor(ID))
                 w <- Rmisc::summarySEwithin(d, measurevar = "extra", withinvars = "group", idvar = "ID")
                 h <- function(x) qt(0.975, length(x) - 1) * sd(x) / sqrt(length(x))
                 g <- levels(d$group)
                 list(`plain half width, drug 1` = h(d$extra[d$group == g[1]]),
                      `plain half width, drug 2` = h(d$extra[d$group == g[2]]),
                      `within-subject half width, drug 1` = w$ci[1], `within-subject half width, drug 2` = w$ci[2])
             """, r_packages=("Rmisc",), r_tolerance=1e-9,
             note="The book's example (chapter 12): plain and within-subject bars read back with get_numbers_drawn(), the "
                  "table read from R's datasets package; the plain bars are t intervals of each group."),
    ]


def _datasets(Dataset):
    return [
        Dataset("npk", "npk.csv",
                "pea yields of 24 plots in a field trial of nitrogen, phosphate and potash, in 6 blocks",
                "Yates, F. (1935). Complex experiments. Supplement to the Journal of the Royal Statistical Society "
                "2, 181-247; copy from R's datasets package (npk).",
                "R's datasets package (GPL-2 | GPL-3). Published measurements (facts).",
                "https://stat.ethz.ch/R-manual/R-devel/library/datasets/html/npk.html"),
        Dataset("survey (MASS)", "mass_survey.csv",
                "answers of statistics students at the University of Adelaide: how often they exercise, how much "
                "they smoke and their height (the 209 students who gave all three)",
                "Venables, W. N. & Ripley, B. D. (2002). Modern Applied Statistics with S (4th ed.). Springer; "
                "shipped with the R package MASS (survey).",
                "Survey answers (facts). GPL-2 | GPL-3 (MASS's copy); read from the installed package.",
                "https://cran.r-project.org/package=MASS"),
        Dataset("PlantGrowth", "plant_growth.csv",
                "the dried weights of 30 plants, 10 under a control and 10 under each of two treatments",
                "Dobson, A. J. (1983). An Introduction to Statistical Modelling. Chapman & Hall, table 2.1; copy from "
                "R's datasets package (PlantGrowth).",
                "R's datasets package (GPL-2 | GPL-3). Published measurements (facts).",
                "https://stat.ethz.ch/R-manual/R-devel/library/datasets/html/PlantGrowth.html"),
    ]


def add_to(namespace) -> None:
    """Add the book-gaps batch C datasets and cases to cases.py (the MASS table is read from the installed package by
    validation/r_data.py, as every table of a GPL package is)."""
    for d in _datasets(namespace["Dataset"]):
        namespace["DATASETS"][d.name] = d
    namespace["CASES"].extend(_cases(namespace["Case"]))
