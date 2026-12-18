"""The reliability study for book gaps, batch A (design BOOK_GAPS_DESIGN_2026-12-17): one case on real data for each new
option and word. Each case runs the word and compares it with the parent package called directly (statsmodels, SciPy,
or the published formula worked out in NumPy) and with R, never with simplydata's own code path.

The data: Belsley, Kuh & Welsch's LifeCycleSavings (R datasets), WRS2's own eurosoccer, spider and hangover (read
from the installed WRS2, as r_data.py reads every table of a GPL package), and the study's swiss, birthwt and mtcars.

cases.py loads this file and calls add_to(), which adds the cases below to its own CASES.
"""

from __future__ import annotations

HANGOVER_PAIRS = """
    import pandas as pd
    a = data[data["group"] == "alcoholic"]
    d = pd.DataFrame({"time 1": a[a["time"] == 1].sort_values("id")["symptoms"].to_numpy(dtype=float),
                      "time 2": a[a["time"] == 2].sort_values("id")["symptoms"].to_numpy(dtype=float)})
"""
BIRTHWT_LOW = """
    import pandas as pd
    d = pd.DataFrame({"low": data["low"].map({1: "yes", 0: "no"}), "age": data["age"].astype(float),
                      "lwt": data["lwt"].astype(float)})
"""
MTCARS_GROUPS = """
    import pandas as pd
    d = pd.DataFrame({"gear": data["gear"].astype(str), "gearbox": data["am"].map({0: "automatic", 1: "manual"})})
"""


def _join(*parts: str) -> str:
    import textwrap

    return "\n".join(textwrap.dedent(p).strip("\n") for p in parts) + "\n"


def _cases(Case):
    return [
        # ---------------------------------------------------------------- F1: every measure of a row's pull
        Case("table.show_rows_that_pull_model", "LifeCycleSavings: the savings ratio on the four economic measures "
             "of Belsley, Kuh & Welsch, the DFBETAS, DFFITS and covariance ratio of Libya (row 49)",
             "LifeCycleSavings (R datasets)", "real data", option='show="all measures"',
             ours="""
                 r = sdata.table(data).show_rows_that_pull_model("sr", using=["pop15", "pop75", "dpi", "ddpi"],
                                                                 show="all measures")
                 {name: r.get_cell_at(row=48, column=name)
                  for name in ("pull on pop15", "pull on ddpi", "pull on own prediction", "pull on errors")}
             """,
             parent="""
                 import statsmodels.api as sm
                 from statsmodels.stats.outliers_influence import OLSInfluence
                 fit = sm.OLS(data["sr"], sm.add_constant(data[["pop15", "pop75", "dpi", "ddpi"]])).fit()
                 i = OLSInfluence(fit)
                 {"pull on pop15": i.dfbetas[48, 1], "pull on ddpi": i.dfbetas[48, 4],
                  "pull on own prediction": i.dffits[0][48], "pull on errors": i.cov_ratio[48]}
             """, parent_label="statsmodels OLSInfluence", parent_tolerance=1e-10,
             r="""
                 m <- lm(sr ~ pop15 + pop75 + dpi + ddpi)
                 list(`pull on pop15` = unname(dfbetas(m)[49, "pop15"]), `pull on ddpi` = unname(dfbetas(m)[49, "ddpi"]),
                      `pull on own prediction` = unname(dffits(m)[49]), `pull on errors` = unname(covratio(m)[49]))
             """, r_tolerance=1e-9,
             note="Belsley, Kuh & Welsch (1980) use these data to show the measures; Libya is the row they single "
                  "out."),
        Case("table.show_rows_that_pull_model", "birthwt: low birth weight on the mother's age and weight (logistic), "
             "the pull of the first birth", "birthwt", "real data", option='show="all measures" (yes or no)',
             ours=_join(BIRTHWT_LOW, """
                 r = sdata.table(d).show_rows_that_pull_model("low", using=["age", "lwt"], outcome="yes or no",
                                                              show="all measures")
                 {"pull on age": r.get_cell_at(row=0, column="pull on age"),
                  "pull on lwt": r.get_cell_at(row=0, column="pull on lwt"),
                  "pull on own prediction": r.get_cell_at(row=0, column="pull on own prediction"),
                  "pull on errors": r.get_cell_at(row=0, column="pull on errors")}
             """), ours_r=(),
             r="""
                 m <- glm(low ~ age + lwt, family = binomial)
                 f <- influence.measures(m)$infmat
                 list(`pull on age` = unname(f[1, "dfb.age"]), `pull on lwt` = unname(f[1, "dfb.lwt"]),
                      `pull on own prediction` = unname(f[1, "dffit"]), `pull on errors` = unname(f[1, "cov.r"]))
             """, r_tolerance=1e-8,
             note="statsmodels has no DFFITS or covariance ratio for a GLM that matches R's, so simplydata takes them "
                  "from R influence.measures(), here run on R's own glm() fit."),
        # ---------------------------------------------------------------- F3: trimmed averages, 3 or more groups
        Case("table.compare_averages_of", "eurosoccer: goals a game in five European leagues (2008/09), Wilcox's "
             "one-way ANOVA on 20 % trimmed averages", "eurosoccer (WRS2)", "real data",
             option='based_on="trimmed averages"',
             ours="""
                 r = sdata.table(data).compare_averages_of("GoalsGame", for_each_group_in="League",
                                                           based_on="trimmed averages")
                 {name: r.get_cell_at(row=0, column=name)
                  for name in ("statistic", "degrees of freedom 1", "degrees of freedom 2", "p-value")}
             """, ours_r=("WRS2",),
             parent="""
                 import numpy as np
                 from scipy import stats
                 w, h, m = [], [], []
                 for _, y in data.groupby("League", sort=False)["GoalsGame"]:
                     y = np.sort(y.to_numpy(dtype=float)); n = len(y); g = int(np.floor(0.2 * n))
                     wins = np.clip(y, y[g], y[n - g - 1])
                     h.append(n - 2 * g); m.append(stats.trim_mean(y, 0.2))
                     w.append(1 / ((n - 1) * np.var(wins, ddof=1) / (h[-1] * (h[-1] - 1))))
                 w, h, m, J = np.array(w), np.array(h), np.array(m), len(w)
                 U = w.sum(); xt = (w * m).sum() / U
                 A = (w * (m - xt) ** 2).sum() / (J - 1)
                 s = ((1 - w / U) ** 2 / (h - 1)).sum()
                 F = A / (1 + 2 * (J - 2) * s / (J ** 2 - 1)); df2 = 1 / (3 * s / (J ** 2 - 1))
                 {"statistic": F, "degrees of freedom 1": J - 1, "degrees of freedom 2": df2,
                  "p-value": stats.f.sf(F, J - 1, df2)}
             """, parent_label="Wilcox's heteroscedastic F for trimmed averages, worked out in NumPy, with SciPy "
                               "trim_mean",
             parent_tolerance=1e-10,
             r="""
                 f <- WRS2::t1way(GoalsGame ~ League, data = data.frame(GoalsGame, League), tr = 0.2, nboot = 2)
                 list(statistic = f$test, `degrees of freedom 1` = f$df1, `degrees of freedom 2` = f$df2,
                      `p-value` = f$p.value)
             """, r_packages=("WRS2",), r_tolerance=1e-9,
             note="Python has no test of 3 or more trimmed averages: the parent check works out Wilcox's "
                  "heteroscedastic F from its published formula. The effect size and its interval come from random "
                  "subsamples and bootstrap resamples, so they are checked against R's own t1way with the same seed in "
                  "tests/test_book_gaps_a.py (test_trimmed_averages_effect_size_interval_matches_wrs2_default_alpha), "
                  "not here."),
        Case("table.compare_averages_of", "spider: anxiety with a real spider and with a picture, Yuen's test of 20 % "
             "trimmed averages (2 groups)", "spider (WRS2)", "real data", option='based_on="trimmed averages"',
             ours="""
                 r = sdata.table(data).compare_averages_of("Anxiety", for_each_group_in="Group",
                                                           based_on="trimmed averages")
                 {"statistic": r.get_cell_at(row=0, column="statistic"),
                  "p-value": r.get_cell_at(row=0, column="p-value")}
             """,
             parent="""
                 from scipy import stats
                 a = data.loc[data["Group"] == "Picture", "Anxiety"].to_numpy(dtype=float)
                 b = data.loc[data["Group"] == "Real Spider", "Anxiety"].to_numpy(dtype=float)
                 found = stats.ttest_ind(a, b, trim=0.2, equal_var=False)
                 {"statistic": found.statistic, "p-value": found.pvalue}
             """, parent_label="SciPy ttest_ind(trim=0.2)", parent_tolerance=1e-12,
             r="""
                 f <- WRS2::yuen(Anxiety ~ Group, data = data.frame(Anxiety, Group = factor(Group)), tr = 0.2)
                 list(statistic = sign(f$diff) * f$test, `p-value` = f$p.value)
             """, r_packages=("WRS2",), r_tolerance=1e-9,
             note="With 2 groups the trimmed test is Yuen's, from SciPy without R; WRS2 gives the same (its yuen() "
                  "prints t without its sign, so R's check gives it the sign of the difference)."),
        Case("table.compare_each_pair_of", "eurosoccer: goals a game, England against Italy, Yuen's test of 20 % "
             "trimmed averages with Hochberg's adjustment", "eurosoccer (WRS2)", "real data",
             option='based_on="trimmed averages"',
             ours="""
                 r = sdata.table(data).compare_each_pair_of("GoalsGame", for_each_group_in="League",
                                                            based_on="trimmed averages")
                 r.keep_rows_where("group 1", is_equal_to="England")
                 r.keep_rows_where("group 2", is_equal_to="Italy")
                 {name: r.get_cell_at(row=0, column=name)
                  for name in ("difference", "p-value", "p-value (Hochberg)", "difference 95 % CI low",
                               "difference 95 % CI high")}
             """, ours_r=("WRS2",),
             parent="""
                 from itertools import combinations
                 from scipy import stats
                 from statsmodels.stats.multitest import multipletests
                 y = {g: v.to_numpy(dtype=float) for g, v in data.groupby("League", sort=False)["GoalsGame"]}
                 pairs = list(combinations(y, 2))
                 p = [stats.ttest_ind(y[a], y[b], trim=0.2, equal_var=False).pvalue for a, b in pairs]
                 i = pairs.index(("England", "Italy"))
                 {"difference": stats.trim_mean(y["England"], 0.2) - stats.trim_mean(y["Italy"], 0.2),
                  "p-value": p[i], "p-value (Hochberg)": multipletests(p, method="simes-hochberg")[1][i]}
             """, parent_label="SciPy ttest_ind(trim=0.2) and statsmodels multipletests(\"simes-hochberg\")",
             parent_tolerance=1e-10,
             r="""
                 d <- data.frame(GoalsGame, League = factor(League, levels = unique(League)))
                 h <- WRS2::lincon(GoalsGame ~ League, data = d, tr = 0.2)$comp
                 list(difference = h[1, 3], `p-value (Hochberg)` = h[1, 6], `difference 95 % CI low` = h[1, 4],
                      `difference 95 % CI high` = h[1, 5],
                      `p-value` = WRS2::lincon(GoalsGame ~ League, data = d, tr = 0.2, method = "none")$comp[1, 6])
             """, r_packages=("WRS2",), r_tolerance=1e-9,
             note="The intervals for all pairs at once use the studentized maximum modulus distribution, which only "
                  "R WRS2 gives, so they are checked against R."),
        # ---------------------------------------------------------------- F6: trimmed averages, paired
        Case("table.compare_before_and_after", "hangover: symptoms of the 20 people of the alcoholic group at the "
             "first and the second time, Yuen's paired test of 20 % trimmed averages", "hangover (WRS2)", "real data",
             option='based_on="trimmed averages"',
             ours=_join(HANGOVER_PAIRS, """
                 r = sdata.table(d).compare_before_and_after("time 1", "time 2", based_on="trimmed averages")
                 {name: r.get_cell_at(row=0, column=name)
                  for name in ("statistic", "degrees of freedom", "p-value", "difference in trimmed averages")}
             """), ours_r=("WRS2",),
             parent=_join(HANGOVER_PAIRS, """
                 import numpy as np
                 from scipy import stats
                 x, y = d["time 2"].to_numpy(), d["time 1"].to_numpy(); n = len(x); g = int(np.floor(0.2 * n))
                 h = n - 2 * g
                 wx = np.clip(x, np.sort(x)[g], np.sort(x)[n - g - 1])
                 wy = np.clip(y, np.sort(y)[g], np.sort(y)[n - g - 1])
                 q = lambda a, b: ((a - a.mean()) * (b - b.mean())).sum() / (h * (h - 1))
                 diff = stats.trim_mean(x, 0.2) - stats.trim_mean(y, 0.2)
                 t = diff / np.sqrt(q(wx, wx) + q(wy, wy) - 2 * q(wx, wy))
                 {"statistic": t, "degrees of freedom": h - 1, "p-value": 2 * stats.t.sf(abs(t), h - 1),
                  "difference in trimmed averages": diff}
             """), parent_label="Yuen's paired formula, worked out in NumPy, with SciPy trim_mean",
             parent_tolerance=1e-10,
             r="""
                 a <- group == "alcoholic"
                 f <- WRS2::yuend(symptoms[a & time == 2][order(id[a & time == 2])],
                                  symptoms[a & time == 1][order(id[a & time == 1])], tr = 0.2)
                 list(statistic = f$test, `degrees of freedom` = f$df, `p-value` = f$p.value,
                      `difference in trimmed averages` = f$diff)
             """, r_packages=("WRS2",), r_tolerance=1e-9),
        # ---------------------------------------------------------------- F2: the semi-partial correlation
        Case("table.find_correlation_between", "swiss: fertility and education, agriculture taken out of education "
             "only (semi-partial)", "swiss", "real data", option="allowing_for=, taken_out_of=",
             ours="""
                 r = sdata.table(data).find_correlation_between("Fertility", "Education", allowing_for="Agriculture",
                                                                taken_out_of="Education", show="result table")
                 {"r": r.get_cell_at(row=0, column="r"), "p-value": r.get_cell_at(row=0, column="p-value")}
             """, ours_r=("ppcor",),
             parent="""
                 import numpy as np
                 import statsmodels.api as sm
                 from scipy import stats
                 left = sm.OLS(data["Education"], sm.add_constant(data["Agriculture"])).fit().resid
                 r = np.corrcoef(data["Fertility"], left)[0, 1]
                 n = len(data); t = r * np.sqrt((n - 3) / (1 - r ** 2))
                 {"r": r, "p-value": 2 * stats.t.sf(abs(t), n - 3)}
             """, parent_label="statsmodels OLS residuals and NumPy corrcoef", parent_tolerance=1e-10,
             r="""
                 full <- summary(lm(Fertility ~ Education + Agriculture))$r.squared
                 part <- summary(lm(Fertility ~ Agriculture))$r.squared
                 e <- resid(lm(Education ~ Agriculture))
                 r <- sign(cov(Fertility, e)) * sqrt(full - part)
                 n <- length(Fertility); t <- r * sqrt((n - 3) / (1 - r^2))
                 list(r = r, `p-value` = 2 * pt(-abs(t), n - 3))
             """, r_tolerance=1e-9,
             note="R checks the semi-partial r as the square root of the R-squared that Education adds to "
                  "Agriculture in two lm() fits (ppcor::spcor.test gives the same). The semi-partial r is the correlation of Fertility with what is left of Education after "
                  "Agriculture; its t-test has n - 3 degrees of freedom, as ppcor's."),
        # ---------------------------------------------------------------- F9: Box-Tidwell
        Case("table.check_model_of", "birthwt: low birth weight on the mother's age and weight, is the log-odds "
             "straight in age? (Box-Tidwell)", "birthwt", "real data", option='outcome="yes or no" (Box-Tidwell)',
             ours=_join(BIRTHWT_LOW, """
                 r = sdata.table(d).check_model_of("low", using=["age", "lwt"], outcome="yes or no", show="numbers")
                 r.keep_rows_where("check", is_equal_to="Box-Tidwell test of a straight log-odds link")
                 {"z (age)": r.get_cell_at(row=0, column="value"), "p-value (age)": r.get_cell_at(row=0, column="p-value"),
                  "z (lwt)": r.get_cell_at(row=1, column="value"), "p-value (lwt)": r.get_cell_at(row=1, column="p-value")}
             """),
             parent=_join(BIRTHWT_LOW, """
                 import numpy as np
                 import statsmodels.api as sm
                 X = sm.add_constant(pd.DataFrame({"age": d["age"], "lwt": d["lwt"],
                                                   "age log": d["age"] * np.log(d["age"]),
                                                   "lwt log": d["lwt"] * np.log(d["lwt"])}))
                 fit = sm.GLM((d["low"] == "yes").astype(float), X, family=sm.families.Binomial()).fit()
                 {"z (age)": fit.tvalues["age log"], "p-value (age)": fit.pvalues["age log"],
                  "z (lwt)": fit.tvalues["lwt log"], "p-value (lwt)": fit.pvalues["lwt log"]}
             """), parent_label="statsmodels GLM(family=Binomial) with x log(x) terms", parent_tolerance=1e-8,
             r="""
                 m <- summary(glm(low ~ age + lwt + I(age * log(age)) + I(lwt * log(lwt)), family = binomial,
                              control = glm.control(epsilon = 1e-14, maxit = 100)))$coef
                 list(`z (age)` = m[4, 3], `p-value (age)` = m[4, 4], `z (lwt)` = m[5, 3], `p-value (lwt)` = m[5, 4])
             """, r_tolerance=1e-6,
             note="Box & Tidwell (1962): the x log(x) term of each column, added in one refit, tests a straight "
                  "log-odds link; R glm() fits the same model (car::boxTidwell is for least squares only)."),
        # ---------------------------------------------------------------- F11: the mosaic plot
        Case("draw_share_tiles", "mtcars: gears by gearbox, the width of each column of tiles and the share of manual "
             "cars in it", "mtcars", "real data",
             ours=_join(MTCARS_GROUPS, """
                 import numpy as np
                 chart = sdata.chart(d)
                 chart.draw_share_tiles(x="gear", colour="gearbox")
                 ax = chart.as_matplotlib().axes[0]
                 keys = {t.get_text(): tuple(h.get_facecolor()) for t, h in zip(ax.get_legend().get_texts(),
                                                                                ax.get_legend().legend_handles)}
                 names = {round(p, 9): t.get_text() for p, t in zip(ax.get_xticks(), ax.get_xticklabels())}
                 cols = {}
                 for p in ax.patches:
                     cols.setdefault(names[round(p.get_x() + p.get_width() / 2, 9)], []).append(p)
                 total = sum(c[0].get_width() for c in cols.values())
                 out = {}
                 for gear, tiles in cols.items():
                     out[f"width {gear}"] = tiles[0].get_width() / total
                     manual = [t.get_height() for t in tiles if tuple(t.get_facecolor()) == keys["manual"]]
                     out[f"manual in {gear}"] = (manual[0] if manual else 0.0) / sum(t.get_height() for t in tiles)
                 out
             """),
             parent=_join(MTCARS_GROUPS, """
                 import matplotlib.pyplot as plt
                 from statsmodels.graphics.mosaicplot import mosaic
                 _, rects = mosaic(d, index=["gear", "gearbox"], gap=0.01, ax=plt.subplots()[1], axes_label=False,
                                   labelizer=lambda key: "")
                 width = {g: rects[(g, "manual")][2] if (g, "manual") in rects else rects[(g, "automatic")][2]
                          for g in d["gear"].unique()}
                 out = {}
                 for g in width:
                     tall = {k[1]: v[3] for k, v in rects.items() if k[0] == g}
                     out[f"width {g}"] = width[g] / sum(width.values())
                     out[f"manual in {g}"] = tall.get("manual", 0.0) / sum(tall.values())
                 out
             """), parent_label="statsmodels mosaicplot.mosaic", parent_tolerance=1e-12,
             r="""
                 g <- as.character(gear); m <- ifelse(am == 1, "manual", "automatic")
                 w <- table(g) / length(g); s <- prop.table(table(g, m), 1)[, "manual"]
                 list(`width 3` = w[["3"]], `width 4` = w[["4"]], `width 5` = w[["5"]],
                      `manual in 3` = s[["3"]], `manual in 4` = s[["4"]], `manual in 5` = s[["5"]])
             """, r_tolerance=1e-12,
             note="The gaps between the tiles take the same room from each column and each tile, so the shares of the "
                  "drawn widths and heights equal the shares of the rows."),
    ]


def _datasets(Dataset):
    wrs2 = ("GPL-3 (WRS2's copy). The stored copy is not passed on.")
    return [
        Dataset("eurosoccer (WRS2)", "eurosoccer.csv",
                "goals scored a game by the 96 teams of five European football leagues in the 2008/09 season",
                "League tables of the 2008/09 season (facts), as shipped with the R package WRS2 (Mair, P. & "
                "Wilcox, R. (2020). Robust statistical methods in R using the WRS2 package. Behavior Research "
                "Methods 52, 464-488).", "League results (facts). " + wrs2,
                "https://cran.r-project.org/package=WRS2"),
        Dataset("spider (WRS2)", "spider.csv",
                "the anxiety of 12 people shown a real spider and 12 shown a picture of one",
                "Field, A., Miles, J. & Field, Z. (2012). Discovering Statistics Using R. Sage; shipped with the R "
                "package WRS2.", wrs2, "https://cran.r-project.org/package=WRS2"),
        Dataset("hangover (WRS2)", "hangover.csv",
                "hangover symptoms of 20 sons of alcoholics and 20 controls, each measured three times",
                "Wilcox, R. (2012). Introduction to Robust Estimation and Hypothesis Testing (3rd ed.). Elsevier; "
                "shipped with the R package WRS2.", wrs2, "https://cran.r-project.org/package=WRS2"),
    ]


def add_to(namespace) -> None:
    """Add the book-gaps batch A datasets and cases to cases.py (the WRS2 tables are read from the installed WRS2 by
    validation/r_data.py, as every table of a GPL package is)."""
    for d in _datasets(namespace["Dataset"]):
        namespace["DATASETS"][d.name] = d
    namespace["CASES"].extend(_cases(namespace["Case"]))
