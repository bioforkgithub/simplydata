"""The reliability study for book gaps, batch E3 (design BATCH_E_DESIGN_2026-12-20): cases on real data for each new
option and value. Each case runs the word and compares it with the parent package called directly in R (emmeans,
DescTools, glm, MatchIt, sandwich, lmtest), never with simplydata's own code path; the second routes are R predict()
for the chart of a model of numbers only, statsmodels' Logit and NumPy for the chances, and the weighted averages of
the matched rows for exact matching. The three cases of the statistics book ("as the book reads it from R") read their
tables with sdata.get_example, as the book does, and are checked against R called directly: emmeans and the average
change in chance worked out from the glm fit by its definition (chapter 8), DescTools and glm on Pima women's chances
from a model of other women (chapter 13), and MatchIt, sandwich and lmtest on the Titanic's first and third class
(chapter 20).

The data: LaLonde's job-training men (R MatchIt lalonde: earnings by age and race for the chart; race, marriage and
degree for exact matching) and the births of Hosmer and Lemeshow (R MASS birthwt: chances of a low birth weight from
a model of the white mothers, checked on the other mothers), and Smith et al.'s Pima women (R MASS Pima.te: the 332
women of the test set, with chances from a model of the 200 women of Pima.tr) and the Titanic's passengers (R
datasets Titanic). The GPL tables are read from the installed R packages
(r_data.py), not stored.

cases.py loads this file and calls add_to(), which adds the cases below to its own.
"""

from __future__ import annotations

PICTURE_READ = """
    from matplotlib.figure import Figure
    figure = Figure()
    ax = figure.add_subplot()
    chart._draw_panel(figure, ax)
"""
LINE_OURS = """
    table = sdata.table(data)
    chart = table.find_model_averages_of("re78", over_range_of="age", using=["age", "race"], with_picture=True)
""" + PICTURE_READ + """
    xy = ax.lines[0].get_xydata()
    path = ax.collections[0].get_paths()[0].vertices
    def edges(x):
        ys = path[abs(path[:, 0] - x) < 1e-9, 1]
        return ys.min(), ys.max()
    assert xy.shape == (50, 2)
    (low1, high1), (low25, high25), (low50, high50) = edges(xy[0, 0]), edges(xy[24, 0]), edges(xy[49, 0])
    {"average at age 16": xy[0, 1], "average at the 25th age": xy[24, 1], "average at age 55": xy[49, 1],
     "low at age 16": low1, "high at age 16": high1, "low at the 25th age": low25, "high at the 25th age": high25,
     "low at age 55": low50, "high at age 55": high50}
"""
LINE_R = """
    d <- data.frame(re78, age, race, educ)
    m <- lm(re78 ~ age + race, data = d)
    g <- seq(min(d$age), max(d$age), length.out = 50)
    e <- as.data.frame(emmeans::emmeans(m, ~ age, at = list(age = g)))
    list(`average at age 16` = e$emmean[1], `average at the 25th age` = e$emmean[25], `average at age 55` = e$emmean[50],
         `low at age 16` = e$lower.CL[1], `high at age 16` = e$upper.CL[1], `low at the 25th age` = e$lower.CL[25],
         `high at the 25th age` = e$upper.CL[25], `low at age 55` = e$lower.CL[50], `high at age 55` = e$upper.CL[50])
"""
CHANCES_OURS = """
    table = sdata.table(data)
    white = table.make_copy().keep_rows_where("race", is_equal_to=1)
    model = white.explain("low", using=["age", "lwt", "smoke", "ht", "ui"], outcome="yes or no")
    table.keep_rows_where("race", is_not_equal_to=1)
    table.add_predicted_column("low", using=model, name="risk")
    r = table.compare_to_truth("risk", truth="low", show="how true the chances are")
    assert r.count_rows() == 4 and r.get_cell_at(row=3, column="measure") == "calibration slope"
    {"Brier score": r.get_cell_at(row=0, column="estimate"),
     "Brier score of always predicting the share": r.get_cell_at(row=1, column="estimate"),
     "calibration intercept": r.get_cell_at(row=2, column="estimate"),
     "calibration intercept low": r.get_cell_at(row=2, column="estimate 95 % CI low"),
     "calibration intercept high": r.get_cell_at(row=2, column="estimate 95 % CI high"),
     "calibration slope": r.get_cell_at(row=3, column="estimate"),
     "calibration slope low": r.get_cell_at(row=3, column="estimate 95 % CI low"),
     "calibration slope high": r.get_cell_at(row=3, column="estimate 95 % CI high")}
"""
EXACT_R = """
    d <- data.frame(treat, race, married, nodegree, re78)
    fit <- MatchIt::matchit(treat ~ race + married + nodegree, data = d, method = "exact", estimand = "{est}")
    md <- MatchIt::match.data(fit)
"""


def _join(*parts: str) -> str:
    import textwrap

    return "\n".join(textwrap.dedent(p).strip("\n") for p in parts) + "\n"


def _exact_ours(effect_for):
    against = ', against="0"' if effect_for == "everyone" else ""
    return f"""
        r = sdata.table(data).compare_balanced_groups_of("re78", for_each_group_in="treat",
                                                         allowing_for=["race", "married", "nodegree"],
                                                         test_method="matching on same values",
                                                         effect_for="{effect_for}"{against})
        assert r.count_rows() == 1
        {{"estimate": r.get_cell_at(row=0, column="estimate"),
          "standard error": r.get_cell_at(row=0, column="standard error"),
          "p-value": r.get_cell_at(row=0, column="p-value"),
          "95 % CI low": r.get_cell_at(row=0, column="estimate 95 % CI low"),
          "95 % CI high": r.get_cell_at(row=0, column="estimate 95 % CI high")}}
    """


def _exact_r(est):
    return _join(EXACT_R.replace("{est}", est), """
        m <- lm(re78 ~ treat, data = md, weights = weights)
        V <- sandwich::vcovHC(m, type = "HC3")
        co <- lmtest::coeftest(m, vcov. = V)
        ci <- lmtest::coefci(m, vcov. = V, level = 0.95)
        list(estimate = co["treat", 1], `standard error` = co["treat", 2], `p-value` = co["treat", 4],
             `95 % CI low` = ci["treat", 1], `95 % CI high` = ci["treat", 2])
    """)


def _cases(Case):
    return [
        # ---------------------------------------------------------------- O18: the chart of model averages
        Case("table.find_model_averages_of", "lalonde: earnings in 1978 by age, allowing for race; the line of "
             "model averages and its 95 % band, read back from the chart (emmeans)", "lalonde", "real data",
             option="with_picture=", ours=LINE_OURS, ours_r=("emmeans",),
             r=LINE_R, r_packages=("emmeans",), r_tolerance=1e-9,
             note="The chart draws emmeans' own numbers; the line and the edges of the band are read back from the "
                  "drawn chart at the first, 25th and last of the 50 ages."),
        Case("table.find_model_averages_of", "lalonde: earnings in 1978 by age with schooling held at its average; "
             "the line and band against R predict(interval = \"confidence\") (a second route)", "lalonde",
             "real data", option="with_picture=",
             ours=_join("""
                 table = sdata.table(data)
                 chart = table.find_model_averages_of("re78", over_range_of="age", using=["age", "educ"],
                                                      with_picture=True)
             """, PICTURE_READ, """
                 xy = ax.lines[0].get_xydata()
                 path = ax.collections[0].get_paths()[0].vertices
                 ys = path[abs(path[:, 0] - xy[49, 0]) < 1e-9, 1]
                 assert xy.shape == (50, 2)
                 {"average at age 16": xy[0, 1], "average at age 55": xy[49, 1], "low at age 55": ys.min(),
                  "high at age 55": ys.max()}
             """), ours_r=("emmeans",),
             r="""
                 m <- lm(re78 ~ age + educ)
                 g <- seq(min(age), max(age), length.out = 50)
                 p <- predict(m, newdata = data.frame(age = g, educ = mean(educ)), interval = "confidence")
                 list(`average at age 16` = p[1, "fit"], `average at age 55` = p[50, "fit"],
                      `low at age 55` = p[50, "lwr"], `high at age 55` = p[50, "upr"])
             """, r_tolerance=1e-9,
             note="For a least-squares model of number columns only, emmeans at the average of the other column is "
                  "the prediction of R predict(); this route does not call emmeans."),
        Case("table.find_model_averages_of", "lalonde: the model average of earnings in 1978 for each race, allowing "
             "for age, drawn as dots with their 95 % intervals (emmeans)", "lalonde", "real data",
             option="with_picture=",
             ours=_join("""
                 table = sdata.table(data)
                 chart = table.find_model_averages_of("re78", for_each_group_in="race", using=["age", "race"],
                                                      with_picture=True)
             """, PICTURE_READ, """
                 dots = ax.collections[0].get_offsets()
                 bars = ax.collections[1].get_segments()
                 names = [t.get_text() for t in ax.get_xticklabels()]
                 assert names == ["black", "hispan", "white"] and len(bars) == 3
                 {f"{n} {what}": v for i, n in enumerate(names)
                  for what, v in (("average", dots[i][1]), ("low", bars[i][:, 1].min()), ("high", bars[i][:, 1].max()))}
             """), ours_r=("emmeans",),
             r="""
                 d <- data.frame(re78, age, race)
                 e <- as.data.frame(emmeans::emmeans(lm(re78 ~ age + race, data = d), ~ race))
                 out <- list()
                 for (i in seq_len(nrow(e))) { n <- as.character(e$race[i])
                   out[[paste(n, "average")]] <- e$emmean[i]; out[[paste(n, "low")]] <- e$lower.CL[i]
                   out[[paste(n, "high")]] <- e$upper.CL[i] }
                 out
             """, r_packages=("emmeans",), r_tolerance=1e-9),
        # ---------------------------------------------------------------- R07: chances made elsewhere
        Case("table.compare_to_truth", "birthwt: chances of a low birth weight from a model of the white mothers, "
             "checked on the other mothers: Brier score (DescTools), calibration intercept and slope (R glm)",
             "birthwt", "real data", option='show="how true the chances are"', ours=CHANCES_OURS,
             ours_r=("DescTools",),
             r="""
                 d <- data.frame(low, age, lwt, race, smoke, ht, ui)
                 f <- glm(low ~ age + lwt + smoke + ht + ui, family = binomial, data = d[d$race == 1, ])
                 o <- d[d$race != 1, ]
                 p <- unname(predict(f, newdata = o, type = "response")); y <- o$low
                 s <- glm(y ~ qlogis(p), family = binomial); i <- glm(y ~ 1 + offset(qlogis(p)), family = binomial)
                 cs <- confint.default(s); ci <- confint.default(i)
                 list(`Brier score` = DescTools::BrierScore(y, p),
                      `Brier score of always predicting the share` = DescTools::BrierScore(y, rep(mean(y), length(y))),
                      `calibration intercept` = unname(coef(i)[1]), `calibration intercept low` = ci[1, 1],
                      `calibration intercept high` = ci[1, 2], `calibration slope` = unname(coef(s)[2]),
                      `calibration slope low` = cs[2, 1], `calibration slope high` = cs[2, 2])
             """, r_packages=("DescTools",), r_tolerance=1e-8,
             note="The chances are made outside the rows they are checked on (the white mothers' model, checked on "
                  "the 93 other mothers), as chances from another study would be. The tolerance is that of the "
                  "logistic fits."),
        Case("table.compare_to_truth", "birthwt: the same Brier score and calibration slope, from statsmodels' "
             "Logit and NumPy (a second route)", "birthwt", "real data", option='show="how true the chances are"',
             ours=_join(CHANCES_OURS.replace('''     "calibration intercept": r.get_cell_at(row=2, column="estimate"),
     "calibration intercept low": r.get_cell_at(row=2, column="estimate 95 % CI low"),
     "calibration intercept high": r.get_cell_at(row=2, column="estimate 95 % CI high"),
''', "").replace('''     "calibration slope low": r.get_cell_at(row=3, column="estimate 95 % CI low"),
     "calibration slope high": r.get_cell_at(row=3, column="estimate 95 % CI high")''', "").replace(
                 '''     "calibration slope": r.get_cell_at(row=3, column="estimate"),
''', '''     "calibration slope": r.get_cell_at(row=3, column="estimate")''')), ours_r=("DescTools",),
             parent="""
                 import numpy as np
                 import statsmodels.api as sm
                 cols = ["age", "lwt", "smoke", "ht", "ui"]
                 white, other = data[data["race"] == 1], data[data["race"] != 1]
                 fit = sm.Logit(white["low"], sm.add_constant(white[cols])).fit(disp=0)
                 p = fit.predict(sm.add_constant(other[cols])).to_numpy()
                 y = other["low"].to_numpy(dtype=float)
                 slope = sm.Logit(y, sm.add_constant(np.log(p / (1 - p)))).fit(disp=0).params[1]
                 {"Brier score": np.mean((p - y) ** 2),
                  "Brier score of always predicting the share": np.mean((y.mean() - y) ** 2),
                  "calibration slope": slope}
             """, parent_label="statsmodels Logit (not the GLM simplydata calls) and NumPy's mean of squared "
                               "distances", parent_tolerance=1e-6),
        # ---------------------------------------------------------------- AD02: exact matching
        Case("table.compare_balanced_groups_of", "lalonde: the effect of job training on earnings in 1978 among the "
             "trained (ATT), matching on the same race, marriage and degree (MatchIt exact, HC3 errors)", "lalonde",
             "real data", option='test_method="matching on same values"', ours=_exact_ours("1"),
             ours_r=("MatchIt", "cobalt", "sandwich", "lmtest"), r=_exact_r("ATT"),
             r_packages=("MatchIt", "sandwich", "lmtest"), r_tolerance=1e-9,
             note="Every man finds a partner with the same race, marriage and degree here; HC3 robust errors, as the "
                  "MatchIt vignette advises for exact matching."),
        Case("table.compare_balanced_groups_of", "lalonde: the same matching for everyone (ATE)", "lalonde",
             "real data", option='test_method="matching on same values"', ours=_exact_ours("everyone"),
             ours_r=("MatchIt", "cobalt", "sandwich", "lmtest"), r=_exact_r("ATE"),
             r_packages=("MatchIt", "sandwich", "lmtest"), r_tolerance=1e-9),
        Case("table.compare_balanced_groups_of", "lalonde: the ATT of exact matching as the difference of the "
             "weighted averages of the matched rows (a second route)", "lalonde", "real data",
             option='test_method="matching on same values"',
             ours=_join(_exact_ours("1"), ""), ours_r=("MatchIt", "cobalt", "sandwich", "lmtest"),
             r=_join(EXACT_R.replace("{est}", "ATT"), """
                 t1 <- md$treat == 1
                 list(estimate = stats::weighted.mean(md$re78[t1], md$weights[t1]) -
                          stats::weighted.mean(md$re78[!t1], md$weights[!t1]))
             """), r_packages=("MatchIt",), r_tolerance=1e-9,
             note="The weighted least-squares slope of one 0/1 column is the difference of the two weighted averages."),
        Case("table.compare_balanced_groups_of", "lalonde: nearest-neighbour matching on the propensity score, "
             "only among men of the same race and marriage (MatchIt exact =), errors clustered on the pairs",
             "lalonde", "real data", option="match_exactly_on=",
             ours="""
                 r = sdata.table(data).compare_balanced_groups_of(
                     "re78", for_each_group_in="treat",
                     allowing_for=["age", "educ", "race", "married", "nodegree", "re74", "re75"],
                     test_method="matching", effect_for="1", match_exactly_on=["race", "married"])
                 assert r.count_rows() == 1
                 {"estimate": r.get_cell_at(row=0, column="estimate"),
                  "standard error": r.get_cell_at(row=0, column="standard error"),
                  "p-value": r.get_cell_at(row=0, column="p-value")}
             """, ours_r=("MatchIt", "cobalt", "sandwich", "lmtest"),
             r="""
                 d <- data.frame(treat, age, educ, race, married, nodegree, re74, re75, re78)
                 fit <- MatchIt::matchit(treat ~ age + educ + race + married + nodegree + re74 + re75, data = d,
                                         method = "nearest", distance = "glm", exact = ~ race + married)
                 md <- MatchIt::match.data(fit)
                 m <- lm(re78 ~ treat, data = md, weights = weights)
                 co <- lmtest::coeftest(m, vcov. = sandwich::vcovCL(m, cluster = ~subclass))
                 list(estimate = co["treat", 1], `standard error` = co["treat", 2], `p-value` = co["treat", 4])
             """, r_packages=("MatchIt", "sandwich", "lmtest"), r_tolerance=1e-9,
             note="69 trained men find no partner left with the same race and marriage, and leave; the printout "
                  "counts them."),
    ]


# ---------------------------------------------------------------- the statistics book's three examples
BOOK_MODEL_AVERAGES = """
    table = sdata.get_example("birthwt", from_r_package="MASS")
    table.turn_into_text("smoke").replace_values_in("smoke", {"0": "no", "1": "yes"})
    changes = table.explain("low", using=["lwt", "smoke"], outcome="yes or no", show="changes in chance")
    forest = changes.start_chart().draw_forest_plot(x="change in chance", y="term")
    forest.save("changes_in_chance.pdf")
    table.keep_rows_where("lwt", is_between=[85, 241])
    lines = table.find_model_averages_of("bwt", over_range_of="lwt", for_each_group_in="smoke", using=["lwt", "smoke"],
                                         with_picture=True)
    lines.save("model_averages.pdf")
    band = lines.get_numbers_drawn().keep_rows_where("kind", is_equal_to="band")
    bars = forest.get_numbers_drawn().keep_rows_where("kind", is_equal_to="error bar")
    {"non-smokers at 85 pounds, band low": band.get_cell_at(row=0, column="low"),
     "non-smokers at 85 pounds, band high": band.get_cell_at(row=0, column="high"),
     "smoking: change in chance": changes.get_cell_at(row=1, column="change in chance"),
     "smoking: its standard error": changes.get_cell_at(row=1, column="standard error"),
     "smoking: interval high, drawn": bars.get_cell_at(row=1, column="high")}
"""
BOOK_MODEL_AVERAGES_R = """
    d <- data.frame(bwt, lwt, low, smoke = factor(ifelse(smoke == 1, "yes", "no")))
    k <- d[d$lwt >= 85 & d$lwt <= 241, ]  # the range of the non-smokers' weights, inside the smokers' too
    e <- as.data.frame(emmeans::emmeans(lm(bwt ~ lwt + smoke, data = k), ~ lwt | smoke,
                                        at = list(lwt = seq(min(k$lwt), max(k$lwt), length.out = 50))))
    e <- e[e$smoke == "no", ]
    # the average change in chance from no to yes, and its delta-method interval, from the definition
    f <- glm(low ~ lwt + smoke, family = binomial, data = d)
    x1 <- x0 <- model.matrix(f); x1[, "smokeyes"] <- 1; x0[, "smokeyes"] <- 0
    p1 <- plogis(drop(x1 %*% coef(f))); p0 <- plogis(drop(x0 %*% coef(f)))
    g <- colMeans(p1 * (1 - p1) * x1 - p0 * (1 - p0) * x0)
    ame <- mean(p1 - p0); se <- sqrt(drop(g %*% vcov(f) %*% g)); z <- qnorm(0.975)
    list(`non-smokers at 85 pounds, band low` = e$lower.CL[1], `non-smokers at 85 pounds, band high` = e$upper.CL[1],
         `smoking: change in chance` = ame, `smoking: its standard error` = se,
         `smoking: interval high, drawn` = ame + z * se)
"""
BOOK_CHANCES = """
    training = sdata.get_example("Pima.tr", from_r_package="MASS")
    model = training.explain("type", using=["npreg", "glu", "bp", "skin", "bmi", "ped", "age"], outcome="yes or no")
    table = sdata.get_example("Pima.te", from_r_package="MASS")
    table.add_predicted_column("type", using=model, name="risk")
    result = table.compare_to_truth("risk", truth="type", show="how true the chances are")
    picture = table.compare_to_truth("risk", truth="type", show="how true the chances are", with_picture=True)
    picture.save("calibration.pdf")
    {"Brier score": result.get_cell_at(row=0, column="estimate"),
     "Brier score of always predicting the share": result.get_cell_at(row=1, column="estimate"),
     "calibration intercept": result.get_cell_at(row=2, column="estimate"),
     "calibration slope": result.get_cell_at(row=3, column="estimate"),
     "calibration slope low": result.get_cell_at(row=3, column="estimate 95 % CI low"),
     "calibration slope high": result.get_cell_at(row=3, column="estimate 95 % CI high")}
"""
BOOK_CHANCES_R = """
    te <- data.frame(npreg, glu, bp, skin, bmi, ped, age, type)
    f <- glm(type ~ npreg + glu + bp + skin + bmi + ped + age, family = binomial, data = MASS::Pima.tr)
    p <- unname(predict(f, newdata = te, type = "response")); y <- as.integer(te$type == "Yes")
    s <- glm(y ~ qlogis(p), family = binomial); i <- glm(y ~ 1 + offset(qlogis(p)), family = binomial)
    cs <- confint.default(s)
    list(`Brier score` = DescTools::BrierScore(y, p),
         `Brier score of always predicting the share` = DescTools::BrierScore(y, rep(mean(y), length(y))),
         `calibration intercept` = unname(coef(i)[1]), `calibration slope` = unname(coef(s)[2]),
         `calibration slope low` = cs[2, 1], `calibration slope high` = cs[2, 2])
"""
BOOK_EXACT = """
    table = sdata.get_example("Titanic", from_r_package="datasets")
    table.repeat_each_row_by("Freq")
    table.keep_rows_where("Class", is_one_of=["1st", "3rd"])
    effect = table.compare_balanced_groups_of("Survived", for_each_group_in="Class", allowing_for=["Sex", "Age"],
                                              test_method="matching on same values", effect_for="1st")
    {"estimate": effect.get_cell_at(row=0, column="estimate"),
     "standard error": effect.get_cell_at(row=0, column="standard error"),
     "p-value": effect.get_cell_at(row=0, column="p-value"),
     "rows that found a match": effect.get_cell_at(row=0, column="rows that found a match")}
"""
BOOK_EXACT_R = """
    d <- data.frame(Class, Sex, Age, Survived)[rep(seq_along(Freq), Freq), ]
    d <- d[d$Class %in% c("1st", "3rd"), ]
    d$first <- as.integer(d$Class == "1st"); d$y <- as.integer(d$Survived == "Yes")
    fit <- MatchIt::matchit(first ~ Sex + Age, data = d, method = "exact", estimand = "ATT")
    md <- MatchIt::match.data(fit)
    m <- lm(y ~ first, data = md, weights = weights)
    co <- lmtest::coeftest(m, vcov. = sandwich::vcovHC(m, type = "HC3"))
    list(estimate = co["first", 1], `standard error` = co["first", 2], `p-value` = co["first", 4],
         `rows that found a match` = nrow(md))
"""


def _book_cases(Case):
    return [
        Case("table.find_model_averages_of", "birthwt, as the book reads it from R: birth weight by the mother's "
             "weight, one line for smokers and one for non-smokers, and the forest plot of the change in the chance of "
             "a low birth weight, read back from the charts", "birthwt", "real data", option="with_picture=",
             ours=BOOK_MODEL_AVERAGES, ours_r=("emmeans",), r=BOOK_MODEL_AVERAGES_R, r_packages=("emmeans",),
             r_tolerance=1e-6,
             note="The book's example (chapter 8). The band comes from emmeans; the change in chance and its delta-"
                  "method interval are worked out in R from the glm fit by their definition (the mean of the two "
                  "predicted chances' difference, and its gradient), not by the code simplydata calls (statsmodels "
                  "get_margeff, whose gradient is numerical, hence the tolerance; the low end of the interval lies "
                  "near 0, where a relative tolerance says little, so the standard error is compared instead)."),
        Case("table.compare_to_truth", "Pima.te, as the book reads it from R: chances of diabetes for 332 women from a "
             "model of 200 other women (Pima.tr), the Brier score and the calibration intercept and slope",
             "Pima.te (MASS)", "real data", option='show="how true the chances are"', ours=BOOK_CHANCES,
             ours_r=("DescTools",), r=BOOK_CHANCES_R, r_packages=("DescTools",), r_tolerance=1e-8,
             note="The book's example (chapter 13): the chances come from a model fitted on other women, so they are "
                  "checked on rows the model never saw. The tolerance is that of the logistic fits."),
        Case("table.compare_balanced_groups_of", "Titanic, as the book reads it from R: first against third class, "
             "exact matching on sex and age (child or adult) (MatchIt exact, HC3 errors)", "Titanic", "real data",
             option='test_method="matching on same values"', ours=BOOK_EXACT,
             ours_r=("MatchIt", "cobalt", "sandwich", "lmtest"), r=BOOK_EXACT_R,
             r_packages=("MatchIt", "sandwich", "lmtest"), r_tolerance=1e-9,
             note="The book's example (chapter 20): the counts become one row per person (repeat_each_row_by), and "
                  "every passenger of either class finds a partner of the same sex and age group."),
    ]


def _datasets(Dataset):
    return [
        Dataset("Titanic", "titanic.csv",
                "the 2201 people on board the Titanic (1912), counted by class (1st, 2nd, 3rd, crew), sex, age "
                "(child or adult) and survival (32 counts)",
                "British Board of Trade (1990). Report on the Loss of the 'Titanic' (S.S.). British Board of Trade "
                "Inquiry Report (reprint). Allan Sutton Publishing, Gloucester; checked by Dawson, R. J. M. (1995). "
                "The 'unusual episode' data revisited. Journal of Statistics Education 3(3); copy from R's datasets "
                "package (Titanic).",
                "R's datasets package (GPL-2 | GPL-3). Published counts (facts).",
                "https://doi.org/10.1080/10691898.1995.11910499"),
        Dataset("Pima.te (MASS)", "pima_te.csv",
                "332 women of Pima Indian heritage, aged 21 or over, near Phoenix, Arizona: pregnancies, glucose, "
                "blood pressure, skin fold, BMI, diabetes pedigree, age and diabetes by the WHO criteria (the test "
                "set; the 200 women of Pima.tr are the training set)",
                "Smith, J. W. et al. (1988). Using the ADAP learning algorithm to forecast the onset of diabetes "
                "mellitus. Proceedings of the Symposium on Computer Applications in Medical Care, 261-265; as split by "
                "Ripley, B. D. (1996). Pattern Recognition and Neural Networks. Cambridge University Press; shipped "
                "with the R package MASS (Pima.te).",
                "Published measurements (facts). GPL-2 | GPL-3 (MASS's copy).",
                "https://cran.r-project.org/package=MASS"),
    ]


def add_to(namespace) -> None:
    """Add the book-gaps batch E3 datasets and cases to cases.py (lalonde and birthwt are datasets of the study
    already; Pima.te and Titanic are new; the tables are read from the installed R packages by validation/r_data.py)."""
    for d in _datasets(namespace["Dataset"]):
        namespace["DATASETS"][d.name] = d
    namespace["CASES"].extend(_cases(namespace["Case"]) + _book_cases(namespace["Case"]))
