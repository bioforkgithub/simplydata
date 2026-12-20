"""The reliability study for book gaps, batches E1 and E2 (design BATCH_E_DESIGN_2026-12-20): cases on real data, or with a
published answer, for each new option value. Each case runs the word and compares it with the parent package called
directly in R (afex, car, lmerTest, pbkrtest, trend), never with simplydata's own code path; where there is a second
route (R car for the Huynh-Feldt epsilon, pbkrtest itself for the Kenward-Roger degrees of freedom, the published
values of Pettitt 1979 and the known 1898 drop of the Nile) it is a case of its own.

The data: Potvin's grasses (R datasets CO2: CO2 uptake of 12 plants at 7 concentrations, 2 types and 2 treatments), the
exercise of teenage girls by Blackmore and Davis (R carData, unequal visits), sleepstudy (lme4, balanced), the Nile's
yearly flow (R datasets) and Page's simulated series as Pettitt (1979) analysed it (R trend). The GPL tables are read
from the installed R packages (r_data.py), not stored.

Batch E2: tests of linear hypotheses (explain(test_whether=), against R car::linearHypothesis() and, as a second route,
R anova() of the model with one shared slope) on Duncan's occupations (carData) and birthwt (MASS), and the
added-variable and component-plus-residual pictures (check_model_of(show=)) against the residuals R car avPlots() and
crPlots() draw, on Duncan and Prestige (carData).

cases.py loads this file and calls add_to(), which adds the datasets and cases below to its own.
"""

from __future__ import annotations

CO2_OURS = """
    table = sdata.table(data)
    r = table.compare_averages_of("uptake", for_each_group_in=["conc", "Type", "Treatment"], matched_by="Plant",
                                  test_method="huynh-feldt")
    assert r.count_rows() == 7
    assert r.get_cell_at(row=3, column="term") == "conc" and r.get_cell_at(row=4, column="term") == "Type : conc"
"""
CO2_R = """
    d <- data.frame(Plant, Type, Treatment, conc = factor(conc), uptake)
"""
BLACKMORE_OURS = """
    table = sdata.table(data)
    table.add_column("lex", "log(exercise + 5/60) / log(2)")
    r = table.explain("lex", using=["age", "group", "age : group"], grouped_by="subject", p_value_by="kenward-roger")
    assert r.count_rows() == 4 and r.get_cell_at(row=3, column="term") == "age : group (patient)"
"""
BLACKMORE_R = """
    d <- data.frame(subject = factor(subject), age, group = factor(group), lex = log2(exercise + 5/60))
    m <- lmerTest::lmer(lex ~ age * group + (1 | subject), data = d, REML = TRUE)
"""


DUNCAN_TEST = """
    r = sdata.table(data).explain("prestige", using=["income", "education"], {options})
    assert r.count_rows() == 4 and r.get_cell_at(row=3, column="term").endswith("(test)")
"""
DUNCAN_F = """
    {"F": r.get_cell_at(row=3, column="statistic"), "df 1": r.get_cell_at(row=3, column="degrees of freedom 1"),
     "df 2": r.get_cell_at(row=3, column="degrees of freedom 2"), "p-value": r.get_cell_at(row=3, column="p-value")}
"""
DUNCAN_R = """
    m <- lm(prestige ~ income + education)
"""


def _join(*parts: str) -> str:
    import textwrap

    return "\n".join(textwrap.dedent(p).strip("\n") for p in parts) + "\n"


def _cases(Case):
    return [
        # ---------------------------------------------------------------- N05: the Huynh-Feldt correction
        Case("table.compare_averages_of", "CO2: uptake of 12 grasses at 7 CO2 concentrations, by type and chilling, "
             "the mixed ANOVA with the Huynh-Feldt correction (afex)", "CO2", "real data",
             option='test_method="huynh-feldt"',
             ours=_join(CO2_OURS, """
                 {"conc F": r.get_cell_at(row=3, column="statistic"),
                  "conc df 1": r.get_cell_at(row=3, column="degrees of freedom 1"),
                  "conc df 2": r.get_cell_at(row=3, column="degrees of freedom 2"),
                  "conc p-value": r.get_cell_at(row=3, column="p-value"),
                  "Type : conc p-value": r.get_cell_at(row=4, column="p-value"),
                  "Huynh-Feldt epsilon": r.get_cell_at(row=3, column="Huynh-Feldt epsilon")}
             """), ours_r=("afex",),
             r=_join(CO2_R, """
                 a <- afex::aov_ez(id = "Plant", dv = "uptake", data = d, within = "conc",
                                   between = c("Type", "Treatment"))
                 t <- anova(a, correction = "HF", es = "ges")
                 adj <- suppressWarnings(summary(a))$pval.adjustments
                 list(`conc F` = t["conc", "F"], `conc df 1` = t["conc", "num Df"], `conc df 2` = t["conc", "den Df"],
                      `conc p-value` = t["conc", "Pr(>F)"], `Type : conc p-value` = t["Type:conc", "Pr(>F)"],
                      `Huynh-Feldt epsilon` = adj["conc", "HF eps"])
             """), r_packages=("afex",), r_tolerance=1e-9,
             note="Sphericity is clearly not met here (HF epsilon 0.80), so the correction matters; the df are the "
                  "plain df times the epsilon."),
        Case("table.compare_averages_of", "CO2: the Huynh-Feldt epsilon and p-value of concentration, by R car's "
             "Anova() of the multivariate model (a second route)", "CO2", "real data",
             option='test_method="huynh-feldt"',
             ours=_join(CO2_OURS, """
                 {"Huynh-Feldt epsilon": r.get_cell_at(row=3, column="Huynh-Feldt epsilon"),
                  "conc p-value": r.get_cell_at(row=3, column="p-value"),
                  "Type : conc p-value": r.get_cell_at(row=4, column="p-value")}
             """), ours_r=("afex",),
             r=_join(CO2_R, """
                 x <- stats::xtabs(uptake ~ Plant + conc, data = d)
                 y <- matrix(unclass(x), nrow = nrow(x), dimnames = dimnames(x))
                 who <- unique(d[, c("Plant", "Type", "Treatment")]); who <- who[match(rownames(y), who$Plant), ]
                 m <- lm(y ~ Type * Treatment, data = who, contrasts = list(Type = "contr.sum", Treatment = "contr.sum"))
                 idata <- data.frame(conc = factor(colnames(y), levels = colnames(y)))
                 a <- car::Anova(m, idata = idata, idesign = ~ conc, type = 3)
                 adj <- suppressWarnings(summary(a, multivariate = FALSE))$pval.adjustments
                 list(`Huynh-Feldt epsilon` = adj["conc", "HF eps"], `conc p-value` = adj["conc", "Pr(>F[HF])"],
                      `Type : conc p-value` = adj["Type:conc", "Pr(>F[HF])"])
             """), r_packages=("car",), r_tolerance=1e-8,
             note="car's summary(multivariate = FALSE) works the epsilon out from the wide model, the route afex calls; "
                  "here it is called by hand with sum-to-zero contrasts, as afex sets them."),
        # ---------------------------------------------------------------- M06: Kenward-Roger
        Case("table.explain", "Blackmore: exercise of 231 teenage girls at unequal visits, by age and group, "
             "Kenward-Roger t-tests (lmerTest)", "Blackmore (carData)", "real data", option='p_value_by="kenward-roger"',
             ours=_join(BLACKMORE_OURS, """
                 {name: r.get_cell_at(row=i, column=column) for i, row in enumerate(["age", "group", "age : group"], 1)
                  for name, column in ((f"{row} standard error", "standard error"),
                                       (f"{row} degrees of freedom", "degrees of freedom"),
                                       (f"{row} p-value", "p-value"))}
             """), ours_r=("lmerTest", "pbkrtest", "performance"),
             r=_join(BLACKMORE_R, """
                 s <- coef(summary(m, ddf = "Kenward-Roger"))
                 out <- list()
                 for (i in 2:4) { row <- c("age", "group", "age : group")[i - 1]
                   out[[paste(row, "standard error")]] <- s[i, "Std. Error"]
                   out[[paste(row, "degrees of freedom")]] <- s[i, "df"]
                   out[[paste(row, "p-value")]] <- s[i, "Pr(>|t|)"] }
                 out
             """), r_packages=("lmerTest", "pbkrtest", "carData"), r_tolerance=1e-6,
             note="Unequal numbers of visits, so Kenward-Roger's df and standard errors differ from Satterthwaite's. "
                  "The tolerance is that of the REML optimum (simplydata fits on its own model matrix)."),
        Case("table.explain", "Blackmore: the Kenward-Roger df and adjusted standard error of age : group, from "
             "pbkrtest itself (a second route)", "Blackmore (carData)", "real data", option='p_value_by="kenward-roger"',
             ours=_join(BLACKMORE_OURS, """
                 {"degrees of freedom": r.get_cell_at(row=3, column="degrees of freedom"),
                  "standard error": r.get_cell_at(row=3, column="standard error")}
             """), ours_r=("lmerTest", "pbkrtest", "performance"),
             r=_join(BLACKMORE_R, """
                 L <- matrix(c(0, 0, 0, 1), nrow = 1)
                 list(`degrees of freedom` = pbkrtest::get_Lb_ddf(m, L),
                      `standard error` = sqrt(as.matrix(pbkrtest::vcovAdj(m))[4, 4]))
             """), r_packages=("lmerTest", "pbkrtest", "carData"), r_tolerance=1e-6,
             note="pbkrtest's own df for one effect and its adjusted covariance, without lmerTest."),
        Case("table.explain", "sleepstudy: reaction times of 18 drivers over 10 days, Kenward-Roger t-tests of a "
             "balanced design", "sleepstudy (lme4)", "real data", option='p_value_by="kenward-roger"',
             ours="""
                 r = sdata.table(data).explain("Reaction", using=["Days"], grouped_by="Subject", p_value_by="kenward-roger")
                 assert r.count_rows() == 2
                 {"Days degrees of freedom": r.get_cell_at(row=1, column="degrees of freedom"),
                  "Days standard error": r.get_cell_at(row=1, column="standard error"),
                  "Days 95 % CI low": r.get_cell_at(row=1, column="95 % CI low"),
                  "Days 95 % CI high": r.get_cell_at(row=1, column="95 % CI high")}
             """, ours_r=("lmerTest", "pbkrtest", "performance"),
             r="""
                 d <- data.frame(Reaction, Days, Subject = factor(Subject))
                 m <- lmerTest::lmer(Reaction ~ Days + (1 | Subject), data = d, REML = TRUE)
                 s <- coef(summary(m, ddf = "Kenward-Roger"))
                 ci <- lmerTest::contest1D(m, c(0, 1), ddf = "Kenward-Roger", confint = TRUE)
                 list(`Days degrees of freedom` = s["Days", "df"], `Days standard error` = s["Days", "Std. Error"],
                      `Days 95 % CI low` = ci$lower, `Days 95 % CI high` = ci$upper)
             """, r_packages=("lmerTest", "pbkrtest"), r_tolerance=1e-6,
             note="Balanced: Kenward-Roger gives the same df (161) and standard error as Satterthwaite here."),
        # ---------------------------------------------------------------- AA15: Pettitt's test
        Case("table.find_change_points_in", "the Nile at Aswan, 1871-1970: Pettitt's test of one change in the "
             "yearly flow", "Nile", "published", option='based_on="ranks"',
             ours="""
                 r = sdata.table(data).find_change_points_in("Nile", sorted_by="time", based_on="ranks")
                 assert r.count_rows() == 2
                 {"last year before the change": r.get_cell_at(row=0, column="to"),
                  "U*": r.get_cell_at(row=0, column="statistic"), "p-value": r.get_cell_at(row=0, column="p-value"),
                  "average before": r.get_cell_at(row=0, column="average"),
                  "average after": r.get_cell_at(row=1, column="average")}
             """, ours_r=("trend",),
             published={"last year before the change": (1898, 0, "Cobb (1978): the flow drops after 1898 (the first "
                                                                  "Aswan dam)")},
             r="""
                 p <- trend::pettitt.test(Nile)
                 k <- p$estimate[[1]]
                 list(`last year before the change` = time[k], `U*` = unname(p$statistic), `p-value` = p$p.value,
                      `average before` = mean(Nile[1:k]), `average after` = mean(Nile[(k + 1):length(Nile)]))
             """, r_packages=("trend",), r_tolerance=1e-12,
             note="trend's own help example: U* = 1617, K = 28 (1898), p = 3.6e-7."),
        Case("table.find_change_points_in", "Page's series of 40 values as Pettitt (1979, table 1) analysed it: the "
             "change at 17", "PagesData (trend)", "published", option='based_on="ranks"',
             ours="""
                 r = sdata.table(data).find_change_points_in("value", based_on="ranks")
                 assert r.count_rows() == 2
                 {"K": r.get_cell_at(row=0, column="readings"), "U*": r.get_cell_at(row=0, column="statistic"),
                  "p-value": r.get_cell_at(row=0, column="p-value")}
             """, ours_r=("trend",),
             published={"K": (17, 0, "Pettitt (1979), table 1")},
             r="""
                 p <- trend::pettitt.test(value)
                 list(K = p$estimate[[1]], `U*` = unname(p$statistic), `p-value` = p$p.value)
             """, r_packages=("trend",), r_tolerance=1e-12,
             note="The data are simulated (Page 1955), published with Pettitt's analysis; trend's help says it gives "
                  "Pettitt's U of table 1, row 4. trend's help gives the published p as 0.014; Pettitt's "
                  "approximation gives 0.01456, which does not round to it, so the p-value is checked against R only."),
        # ---------------------------------------------------------------- batch E2, O21: tests of linear hypotheses
        Case("table.explain", "Duncan: are the effects of income and education on prestige the same size? (Fox's own "
             "car::linearHypothesis example)", "Duncan", "real data", option="test_whether=",
             ours=_join(DUNCAN_TEST.format(options='test_whether="income = education"'), DUNCAN_F),
             r=_join(DUNCAN_R, """
                 h <- car::linearHypothesis(m, "income = education")
                 list(F = h$F[2], `df 1` = h$Df[2], `df 2` = h$Res.Df[2], `p-value` = h[["Pr(>F)"]][2])
             """), r_packages=("car",), r_tolerance=1e-9,
             note="A large p-value: no clear sign that the two effects differ (the data cannot tell)."),
        Case("table.explain", "Duncan: income = education as the F test of the model with one shared slope against "
             "the full model (a second route, R anova of two lm fits)", "Duncan", "real data", option="test_whether=",
             ours=_join(DUNCAN_TEST.format(options='test_whether="income = education"'), DUNCAN_F),
             r=_join(DUNCAN_R, """
                 a <- stats::anova(lm(prestige ~ I(income + education)), m)
                 list(F = a$F[2], `df 1` = a$Df[2], `df 2` = a$Res.Df[2], `p-value` = a[["Pr(>F)"]][2])
             """), r_tolerance=1e-9),
        Case("table.explain", "Duncan: income and education both 0, tested together", "Duncan", "real data",
             option="test_whether=",
             ours=_join(DUNCAN_TEST.format(options='test_whether=["income = 0", "education = 0"]'), DUNCAN_F),
             r=_join(DUNCAN_R, """
                 h <- car::linearHypothesis(m, c("income = 0", "education = 0"))
                 list(F = h$F[2], `df 1` = h$Df[2], `df 2` = h$Res.Df[2], `p-value` = h[["Pr(>F)"]][2])
             """), r_packages=("car",), r_tolerance=1e-9),
        Case("table.explain", "Duncan: income = education with robust (HC3) errors", "Duncan", "real data",
             option="test_whether= with robust_errors=",
             ours=_join(DUNCAN_TEST.format(options='test_whether="income = education", robust_errors=True'),
                        DUNCAN_F),
             r=_join(DUNCAN_R, """
                 h <- car::linearHypothesis(m, "income = education", vcov. = sandwich::vcovHC(m, type = "HC3"))
                 list(F = h$F[2], `df 1` = h$Df[2], `df 2` = h$Res.Df[2], `p-value` = h[["Pr(>F)"]][2])
             """), r_packages=("car", "sandwich"), r_tolerance=1e-9),
        Case("table.explain", "birthwt: is the effect of smoking on low birth weight the size of the effect of high "
             "blood pressure? (log odds, Wald chi-square)", "birthwt", "real data", option="test_whether=",
             ours=_join("""
                 r = sdata.table(data).explain("low", using=["age", "lwt", "smoke", "ht"], outcome="yes or no",
                                               test_whether="smoke = ht")
                 assert r.count_rows() == 6 and r.get_cell_at(row=5, column="term") == "smoke = ht (test)"
                 {"chi-square": r.get_cell_at(row=5, column="statistic"),
                  "df": r.get_cell_at(row=5, column="degrees of freedom 1"),
                  "p-value": r.get_cell_at(row=5, column="p-value")}
             """),
             r=_join("""
                 m <- glm(low ~ age + lwt + smoke + ht, family = binomial,
                          control = glm.control(epsilon = 1e-14, maxit = 100))
                 h <- car::linearHypothesis(m, "smoke = ht")
                 list(`chi-square` = h$Chisq[2], df = h$Df[2], `p-value` = h[["Pr(>Chisq)"]][2])
             """), r_packages=("car",), r_tolerance=1e-7,
             note="Both fits stop by a convergence rule (statsmodels IRLS, R glm.control), so they agree to about "
                  "1e-8, not to the last digit."),
        # ---------------------------------------------------------------- batch E2, O20: one picture per column
        Case("table.check_model_of", "Duncan: the added-variable picture of income (what income adds once education "
             "is in the model), its dots and slope", "Duncan", "real data", option='show="what each column adds"',
             ours=_join("""
                 page = sdata.table(data).check_model_of("prestige", using=["income", "education"],
                                                         show="what each column adds")
                 n = page._check_numbers["income"]
                 assert len(n["x"]) == 45
                 {"slope": n["slope"], "first x": n["x"][0], "first y": n["y"][0], "last x": n["x"][-1],
                  "last y": n["y"][-1], "sum of x * y": float((n["x"] * n["y"]).sum())}
             """),
             r=_join(DUNCAN_R, """
                 x <- residuals(lm(income ~ education)); y <- residuals(lm(prestige ~ education))
                 list(slope = unname(coef(m)["income"]), `first x` = x[[1]], `first y` = y[[1]],
                      `last x` = x[[45]], `last y` = y[[45]], `sum of x * y` = sum(x * y))
             """), r_tolerance=1e-9,
             note="R car::avPlots() draws these residuals; the slope equals income's effect in the full model "
                  "(Frisch-Waugh-Lovell)."),
        Case("table.check_model_of", "Prestige: the component-plus-residual picture of income (Fox's crPlots example, "
             "where income bends), its slope and the spread of its dots", "Prestige", "real data",
             option='show="bends in each column"',
             ours=_join("""
                 page = sdata.table(data).check_model_of("prestige", using=["income", "education", "women"],
                                                         show="bends in each column")
                 n = page._check_numbers["income"]
                 assert len(n["y"]) == 102
                 centred = n["y"] - n["y"].mean()  # R centres the part, statsmodels does not
                 {"slope": n["slope"], "first y, centred": centred[0], "last y, centred": centred[-1],
                  "sum of squares of y, centred": float((centred ** 2).sum())}
             """),
             r=_join("""
                 m <- lm(prestige ~ income + education + women)
                 y <- residuals(m, type = "partial")[, "income"]
                 y <- y - mean(y)
                 list(slope = unname(coef(m)["income"]), `first y, centred` = y[[1]], `last y, centred` = y[[102]],
                      `sum of squares of y, centred` = sum(y^2))
             """), r_tolerance=1e-9,
             note="statsmodels plot_ccpr draws the part without centring and R car crPlots() centres it, so both are "
                  "compared after centring."),
    ]


def _datasets(Dataset):
    return [
        Dataset("CO2", "co2.csv",
                "CO2 uptake of 12 plants of the grass Echinochloa crus-galli, from Quebec and Mississippi, chilled or "
                "not, each measured at 7 CO2 concentrations (84 rows)",
                "Potvin, C., Lechowicz, M. J. & Tardif, S. (1990). The statistical analysis of ecophysiological "
                "response curves obtained from experiments involving repeated measures. Ecology 71, 1389-1400; copy "
                "from R's datasets package (CO2).",
                "R's datasets package (GPL-2 | GPL-3). Published measurements (facts).",
                "https://doi.org/10.2307/1938276"),
        Dataset("Blackmore (carData)", "blackmore.csv",
                "exercise (hours a week) of 231 teenage girls, eating-disordered patients and controls, at ages 8 "
                "to 18, a different number of visits each (945 rows)",
                "Personal communication from Elizabeth Blackmore and Caroline Davis, York University; shipped with "
                "the R package carData (Fox, J. & Weisberg, S. (2019). An R Companion to Applied Regression, 3rd ed. "
                "Sage).",
                "Measurements (facts). GPL (>= 2) (carData's copy).",
                "https://cran.r-project.org/package=carData"),
        Dataset("Nile", "nile.csv",
                "yearly flow of the Nile at Aswan, 1871-1970, in 10^8 cubic metres",
                "Cobb, G. W. (1978). The problem of the Nile: conditional solution to a changepoint problem. "
                "Biometrika 65, 243-251; copy from R's datasets package (Nile).",
                "R's datasets package (GPL-2 | GPL-3). Published measurements (facts).",
                "https://doi.org/10.1093/biomet/65.2.243"),
        Dataset("PagesData (trend)", "pages_data.csv",
                "40 simulated values with a change in level, Page's test example",
                "Page, E. S. (1955). A test for a change in a parameter occurring at an unknown point. Biometrika "
                "42, 523-527; analysed in Pettitt, A. N. "
                "(1979). A non-parametric approach to the change-point problem. Applied Statistics 28, 126-135, "
                "table 1; shipped with the R package trend (PagesData).",
                "Simulated values from a publication. GPL-3 (trend's copy).",
                "https://doi.org/10.2307/2346729"),
        # batch E2
        Dataset("Duncan", "duncan.csv",
                "prestige, income and education of 45 US occupations in 1950, with their type (blue collar, "
                "professional, white collar)",
                "Duncan, O. D. (1961). A socioeconomic index for all occupations. In Reiss, A. J., Jr. (ed.) "
                "Occupations and Social Status. Free Press; shipped with the R package carData (Fox, J. & Weisberg, "
                "S. (2019). An R Companion to Applied Regression, 3rd ed. Sage).",
                "Published measurements (facts). GPL (>= 2) (carData's copy).",
                "https://cran.r-project.org/package=carData"),
        Dataset("Prestige", "prestige.csv",
                "prestige, education, income and share of women of 102 Canadian occupations in 1971",
                "Canada (1971) Census of Canada, vol. 3, part 6; Pineo-Porter prestige scores; shipped with the R "
                "package carData (Fox, J. & Weisberg, S. (2019). An R Companion to Applied Regression, 3rd ed. Sage).",
                "Published measurements (facts). GPL (>= 2) (carData's copy).",
                "https://cran.r-project.org/package=carData"),
    ]


def add_to(namespace) -> None:
    """Add the book-gaps batch E1 datasets and cases to cases.py (the tables are read from the installed R packages by
    validation/r_data.py)."""
    for d in _datasets(namespace["Dataset"]):
        namespace["DATASETS"][d.name] = d
    namespace["CASES"].extend(_cases(namespace["Case"]))
