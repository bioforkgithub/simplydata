"""The reliability study for book gaps, batches E1 and E2 (design BATCH_E_DESIGN_2026-12-20): cases on real data, or with a
published answer, for each new option value. Each case runs the word and compares it with the parent package called
directly in R (afex, car, lmerTest, pbkrtest, trend), never with simplydata's own code path; where there is a second
route (R car for the Huynh-Feldt epsilon, pbkrtest itself for the Kenward-Roger degrees of freedom, the published
values of Pettitt 1979 and the known 1898 drop of the Nile) it is a case of its own. The two cases of the statistics
book (Orthodont and the Nile, "as the book reads it from R") also have a route worked out in NumPy and SciPy from the
definitions, the independent check of every number the book quotes; their R route for the ANOVA is car's Anova(), the
code afex itself calls, so it checks the call, not the method.

The data: Potvin's grasses (R datasets CO2: CO2 uptake of 12 plants at 7 concentrations, 2 types and 2 treatments), the
exercise of teenage girls by Blackmore and Davis (R carData, unequal visits), sleepstudy (lme4, balanced), the Nile's
yearly flow (R datasets), Page's simulated series as Pettitt (1979) analysed it (R trend) and Potthoff and Roy's growth
data (R nlme Orthodont). The GPL tables are read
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
ORTHODONT_BY_HAND = """
    import numpy as np
    from scipy import stats
    wide = data.pivot_table(index="Subject", columns="age", values="distance")
    sex = data.drop_duplicates("Subject").set_index("Subject").loc[wide.index, "Sex"].to_numpy()
    y = wide.to_numpy(dtype=float)
    n, k = y.shape
    d = k - 1
    q, _ = np.linalg.qr(np.column_stack([np.ones(k), np.eye(k)[:, :k - 1]]))
    z = y @ q[:, 1:]                               # orthonormal contrasts, each orthogonal to the mean
    x = np.column_stack([np.ones(n), np.where(sex == "Male", 1.0, -1.0)])   # sum-to-zero coding (type 3)
    b = np.linalg.lstsq(x, z, rcond=None)[0]
    resid = z - x @ b
    df_error = n - 2
    e = resid.T @ resid
    s = e / df_error
    gg = np.trace(s) ** 2 / (d * np.trace(s @ s))
    hf = min(1.0, ((df_error + 1) * d * gg - 2) / (d * (df_error - d * gg)))   # Lecoutre (1991): N - g + 1
    hf_1976 = (n * d * gg - 2) / (d * (n - 2 - d * gg))                       # Huynh & Feldt (1976): N
    w = np.linalg.det(s) / (np.trace(s) / d) ** d                             # Mauchly (1940)
    rho = 1 - (2 * d ** 2 + d + 2) / (6 * d * df_error)                       # Anderson's second-order chi-square
    # R's mauchly.test has 3 * p in one term, with p the columns before the contrasts (here k = 4), where Anderson's
    # formula has the d contrasts; the route follows R (with 3 * d the p-value moves in the 5th digit)
    w2 = (d + 2) * (d - 1) * (d - 2) * (2 * d ** 3 + 6 * d ** 2 + 3 * k + 2) / (288 * (df_error * d * rho) ** 2)
    chi = -df_error * rho * np.log(w)
    f = d * (d + 1) / 2 - 1
    w_p = stats.chi2.sf(chi, f) + w2 * (stats.chi2.sf(chi, f + 4) - stats.chi2.sf(chi, f))
    xtx = np.linalg.inv(x.T @ x)
    def test(row):                                 # the univariate F of one row of b, from its hypothesis matrix
        h = np.outer(b[row], b[row]) / xtx[row, row]
        return (np.trace(h) / d) / (np.trace(e) / (d * df_error))
    f_age, f_sex_age = test(0), test(1)
    {"Mauchly W": w, "Mauchly p-value": w_p, "Greenhouse-Geisser epsilon": gg, "Huynh-Feldt epsilon": hf,
     "Huynh-Feldt epsilon, 1976 formula": hf_1976, "age F": f_age,
     "Sex : age p-value": stats.f.sf(f_sex_age, d * hf, d * df_error * hf)}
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
DUNCAN_BY_HAND = """
    import numpy as np
    from scipy import stats
    def f_test(d, rows):
        x = np.column_stack([np.ones(len(d)), d["income"], d["education"]])
        y = d["prestige"].to_numpy(dtype=float)
        b = np.linalg.lstsq(x, y, rcond=None)[0]
        df = len(y) - 3
        s2 = ((y - x @ b) ** 2).sum() / df
        r = np.atleast_2d(np.asarray(rows, dtype=float))
        rb = r @ b
        f = rb @ np.linalg.solve(r @ np.linalg.inv(x.T @ x) @ r.T, rb) / (len(r) * s2)
        return f, stats.f.sf(f, len(r), df)
    f, p = f_test(data, [0, 1, -1])
    f2, p2 = f_test(data[~data["occupation"].isin(["minister", "conductor"])], [0, 1, -1])
    {"F": f, "p-value": p, "F without minister and conductor": f2,
     "p-value without minister and conductor": p2}
"""
DUNCAN_R = """
    m <- lm(prestige ~ income + education)
"""


def _school_csv() -> str:
    """The practice table school as shipped with simplydata, for R to read itself (forward slashes for R)."""
    from importlib.resources import files

    return str(files("simplydata.data") / "school.csv").replace("\\", "/")


SCHOOL_CSV = _school_csv()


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
        Case("table.compare_averages_of", "Orthodont, as the book reads it from R: a skull distance of 27 children at "
             "ages 8 to 14, by sex, the mixed ANOVA with the Huynh-Feldt correction", "Orthodont (nlme)", "real data",
             option='test_method="huynh-feldt"',
             ours="""
                 table = sdata.get_example("Orthodont", from_r_package="nlme")
                 anova = table.compare_averages_of("distance", for_each_group_in=["age", "Sex"], matched_by="Subject",
                                                   test_method="huynh-feldt")
                 gg = anova.get_cell_at(row=1, column="Greenhouse-Geisser epsilon")
                 {"Mauchly W": anova.get_cell_at(row=1, column="Mauchly W"),
                  "Mauchly p-value": anova.get_cell_at(row=1, column="Mauchly p-value"),
                  "Greenhouse-Geisser epsilon": gg,
                  "Huynh-Feldt epsilon": anova.get_cell_at(row=1, column="Huynh-Feldt epsilon"),
                  "Huynh-Feldt epsilon, 1976 formula": (27 * 3 * gg - 2) / (3 * (27 - 2 - 3 * gg)),
                  "age F": anova.get_cell_at(row=1, column="statistic"),
                  "Sex : age p-value": anova.get_cell_at(row=2, column="p-value")}
             """, ours_r=("afex",),
             parent=ORTHODONT_BY_HAND, parent_label="Mauchly's test, both epsilons, the 1976 epsilon and the F tests "
                                                    "worked out in NumPy and SciPy from the children's values on "
                                                    "orthonormal contrasts", parent_tolerance=1e-9,
             r="""
                 d <- data.frame(Subject, Sex, age = factor(age), distance)
                 y <- stats::reshape(d[, c("Subject", "age", "distance")], idvar = "Subject", timevar = "age",
                                     direction = "wide")
                 who <- unique(d[, c("Subject", "Sex")]); who <- who[match(y$Subject, who$Subject), ]
                 y <- as.matrix(y[, -1])
                 m <- lm(y ~ Sex, data = who, contrasts = list(Sex = "contr.sum"))
                 idata <- data.frame(age = factor(colnames(y), levels = colnames(y)))
                 a <- car::Anova(m, idata = idata, idesign = ~ age, type = 3)
                 s <- suppressWarnings(summary(a, multivariate = FALSE))
                 gg <- s$pval.adjustments["age", "GG eps"]
                 mt <- stats::mauchly.test(m, X = ~ 1)
                 list(`Mauchly W` = unname(mt$statistic), `Mauchly p-value` = mt$p.value,
                      `Greenhouse-Geisser epsilon` = gg, `Huynh-Feldt epsilon` = s$pval.adjustments["age", "HF eps"],
                      `Huynh-Feldt epsilon, 1976 formula` = (27 * 3 * gg - 2) / (3 * (27 - 2 - 3 * gg)),
                      `age F` = s$univariate.tests["age", "F value"],
                      `Sex : age p-value` = s$pval.adjustments["Sex:age", "Pr(>F[HF])"])
             """, r_packages=("car", "nlme"), r_tolerance=1e-8,
             note="The statistics book's example (chapter 12): Greenhouse-Geisser's epsilon is about 0.87, a mild lack "
                  "of sphericity, where Huynh-Feldt is the usual choice. The R route is car's Anova() of the wide model, "
                  "the code afex itself calls, with R's own mauchly.test(); the NumPy route is the independent check of "
                  "every number. The 1976 epsilon (N in place of Lecoutre's N - g + 1) is the one Dalgaard (2007) says "
                  "SPSS used then."),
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
        # ---------------------------------------------------------------- batch E2: the statistics book's examples
        Case("table.explain", "Duncan, as the book reads it from R: are the effects of income and education the same "
             "size, with and without the two occupations that pull the model most", "Duncan",
             "real data", option="test_whether=",
             ours="""
                 table = sdata.get_example("Duncan", from_r_package="carData")
                 same = table.explain("prestige", using=["income", "education"], test_whether="income = education")
                 table.show_rows_that_pull_model("prestige", using=["income", "education"])
                 table.remove_rows_where("row name", is_one_of=["minister", "conductor"])
                 fewer = table.explain("prestige", using=["income", "education"], test_whether="income = education")
                 {"F": same.get_cell_at(row=3, column="statistic"), "p-value": same.get_cell_at(row=3, column="p-value"),
                  "F without minister and conductor": fewer.get_cell_at(row=3, column="statistic"),
                  "p-value without minister and conductor": fewer.get_cell_at(row=3, column="p-value")}
             """, ours_r=("carData",),
             parent=DUNCAN_BY_HAND, parent_label="the F tests worked out in NumPy and SciPy from the least-squares fit: "
                                                 "(Rb)' [R (X'X)^-1 R']^-1 (Rb) / (q s^2)", parent_tolerance=1e-9,
             r="""
                 m <- lm(prestige ~ income + education)
                 h <- car::linearHypothesis(m, "income = education")
                 keep <- !(occupation %in% c("minister", "conductor"))
                 f <- car::linearHypothesis(lm(prestige ~ income + education, subset = keep), "income = education")
                 list(F = h$F[2], `p-value` = h[["Pr(>F)"]][2],
                      `F without minister and conductor` = f$F[2],
                      `p-value without minister and conductor` = f[["Pr(>F)"]][2])
             """, r_packages=("car",), r_tolerance=1e-9,
             note="The statistics book's example (chapter 9). Income and education are both percentages of the men in "
                  "an occupation, so an equal effect is a fair question. Fox and Weisberg refit the model without "
                  "minister and conductor, the rows that pull it most; the book shows both fits."),
        Case("table.explain", "school: does an hour of study go with as many more marks as an hour of sleep, with "
             "errors that allow pupils of one school to be alike (the numbers the statistics book quotes, chapter 9)", "made-up", "made-up",
             option="test_whether= with robust_errors=",
             ours="""
                 table = sdata.get_example("school")
                 test = table.explain("marks", using=["hours", "sleep"], robust_errors="school",
                                      test_whether="hours = sleep")
                 f = test.get_cell_at(row=3, column="statistic")
                 residual_df = sdata.distribution("F", degrees_of_freedom_1=1, degrees_of_freedom_2=161 - 3)
                 {"F": f, "degrees of freedom 2": test.get_cell_at(row=3, column="degrees of freedom 2"),
                  "p-value": test.get_cell_at(row=3, column="p-value"),
                  "p-value with the rows less the effects": residual_df.find_chance_that_value(is_above=f)}
             """,
             parent="""
                 import numpy as np
                 from scipy import stats
                 import simplydata as sdata
                 d = sdata.get_example("school").as_pandas().dropna(subset=["marks", "hours", "sleep"])
                 x = np.column_stack([np.ones(len(d)), d["hours"], d["sleep"]])
                 y = d["marks"].to_numpy(dtype=float)
                 b = np.linalg.lstsq(x, y, rcond=None)[0]
                 u = y - x @ b
                 bread = np.linalg.inv(x.T @ x)
                 school = d["school"].to_numpy()
                 groups = sorted(set(school))
                 n, k, g = len(y), x.shape[1], len(groups)
                 meat = sum(np.outer(x[school == s].T @ u[school == s], x[school == s].T @ u[school == s])
                            for s in groups)
                 v = bread @ meat @ bread * g / (g - 1) * (n - 1) / (n - k)   # CR1, the cluster correction
                 r = np.array([0.0, 1.0, -1.0])
                 f = (r @ b) ** 2 / (r @ v @ r)
                 {"F": f, "degrees of freedom 2": g - 1, "p-value": stats.f.sf(f, 1, g - 1)}
             """, parent_label="the cluster-robust (CR1) F test worked out in NumPy and SciPy, against F with "
                               "groups - 1 degrees of freedom", parent_tolerance=1e-9,
             r=f"""
                 d <- utils::read.csv("{SCHOOL_CSV}")
                 m <- lm(marks ~ hours + sleep, data = d)
                 h <- car::linearHypothesis(m, "hours = sleep", vcov. = sandwich::vcovCL(m, cluster = ~ school))
                 list(F = h$F[2], `p-value with the rows less the effects` = h[["Pr(>F)"]][2])
             """, r_packages=("car", "sandwich"), r_tolerance=1e-9,
             note="The numbers the statistics book quotes (chapter 9) for a test with cluster-robust errors, on the made-up "
                  "practice table school (12 schools, pupils of one school alike). R car::linearHypothesis() with "
                  "sandwich::vcovCL() gives the same F but uses the residual degrees of freedom (158), so its p-value "
                  "is checked against the F distribution on 158 degrees of freedom."),
        Case("table.check_model_of", "Prestige, as the book reads it from R: the effects of income, education and women that "
             "the lines of the added-variable pictures have as their slopes (the pictures are drawn, not compared)", "Prestige", "real data", option='show="bends in each column"',
             ours="""
                 table = sdata.get_example("Prestige", from_r_package="carData")
                 straight = table.explain("prestige", using=["income", "education", "women"])
                 adds = table.check_model_of("prestige", using=["income", "education", "women"],
                                             show="what each column adds")
                 adds.save("what_each_column_adds.png")
                 bends = table.check_model_of("prestige", using=["income", "education", "women"],
                                              show="bends in each column")
                 bends.save("bends_in_each_column.png")
                 table.explain("prestige", using=["income", "education", "women"], curve_for="income")
                 {"income": straight.get_cell_at(row=1, column="estimate"),
                  "education": straight.get_cell_at(row=2, column="estimate"),
                  "women": straight.get_cell_at(row=3, column="estimate")}
             """, ours_r=("carData", "mgcv"),
             parent="""
                 import numpy as np
                 x = np.column_stack([np.ones(len(data)), data["income"], data["education"], data["women"]])
                 b = np.linalg.lstsq(x, data["prestige"].to_numpy(dtype=float), rcond=None)[0]
                 {"income": b[1], "education": b[2], "women": b[3]}
             """, parent_label="the least-squares effects worked out in NumPy; each is the slope of its "
                               "added-variable picture", parent_tolerance=1e-9,
             r="""
                 m <- lm(prestige ~ income + education + women)
                 list(income = coef(m)[["income"]], education = coef(m)[["education"]], women = coef(m)[["women"]])
             """, r_tolerance=1e-9,
             note="The statistics book's example (chapter 9), Fox's own crPlots example, where income bends. The "
                  "pictures' dots are checked against R in the two cases above; this case checks the effects each "
                  "line's slope equals. The pictures are saved for the book."),
        Case("table.find_change_points_in", "the Nile, as the book reads it from R: Pettitt's test, the PELT search and "
             "the autocorrelation of each piece", "Nile", "real data", option='based_on="ranks"',
             ours="""
                 table = sdata.get_example("Nile", from_r_package="datasets")
                 found = table.find_change_points_in("Nile", sorted_by="time", based_on="ranks")
                 searched = table.find_change_points_in("Nile", sorted_by="time")
                 table.keep_rows_where("time <= 1898")
                 early = table.find_autocorrelation_of("Nile", sorted_by="time", rows_back=5)
                 table.undo()
                 table.keep_rows_where("time > 1898")
                 late = table.find_autocorrelation_of("Nile", sorted_by="time", rows_back=5)
                 {"Pettitt: last year before the change": found.get_cell_at(row=0, column="to"),
                  "PELT: last year before the change": searched.get_cell_at(row=0, column="to"),
                  "lag 1 up to 1898": early.get_cell_at(row=0, column="correlation"),
                  "lag 1 from 1899": late.get_cell_at(row=0, column="correlation"),
                  "lag 4 from 1899": late.get_cell_at(row=3, column="correlation")}
             """, ours_r=("trend", "changepoint"),
             parent="""
                 import numpy as np
                 x = data.sort_values("time")["Nile"].to_numpy(dtype=float)
                 def acf(v, lag):                           # R acf(): the sums over n - lag pairs, divided by all n
                     c = v - v.mean()
                     return (c[:-lag] * c[lag:]).sum() / (c * c).sum()
                 early, late = x[:28], x[28:]
                 {"lag 1 up to 1898": acf(early, 1), "lag 1 from 1899": acf(late, 1), "lag 4 from 1899": acf(late, 4)}
             """, parent_label="the autocorrelations worked out in NumPy from their definition",
             parent_tolerance=1e-10,
             r="""
                 p <- trend::pettitt.test(Nile)
                 s <- stats::mad(diff(Nile)) / sqrt(2)
                 cp <- changepoint::cpts(changepoint::cpt.mean(Nile / s, method = "PELT", penalty = "MBIC"))
                 k <- p$estimate[[1]]
                 a1 <- stats::acf(Nile[1:k], lag.max = 5, plot = FALSE)$acf
                 a2 <- stats::acf(Nile[(k + 1):length(Nile)], lag.max = 5, plot = FALSE)$acf
                 list(`Pettitt: last year before the change` = time[k], `PELT: last year before the change` = time[cp],
                      `lag 1 up to 1898` = a1[2], `lag 1 from 1899` = a2[2], `lag 4 from 1899` = a2[5])
             """, r_packages=("trend", "changepoint"), r_tolerance=1e-10,
             note="The statistics book's example (chapter 18). PELT runs on the flows divided by a noise size read from "
                  "the differences between neighbours, as simplydata does and its Method line says; on the raw flows "
                  "cpt.mean would find many changes."),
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
        Dataset("Orthodont (nlme)", "orthodont.csv",
                "the distance from the pituitary to the pterygomaxillary fissure (mm), read from X-rays of 27 children "
                "(16 boys, 11 girls) at ages 8, 10, 12 and 14 (108 rows)",
                "Potthoff, R. F. & Roy, S. N. (1964). A generalized multivariate analysis of variance model useful "
                "especially for growth curve problems. Biometrika 51, 313-326; shipped with the R package nlme "
                "(Orthodont).",
                "Published measurements (facts). GPL (>= 2) (nlme's copy).",
                "https://doi.org/10.1093/biomet/51.3-4.313"),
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
