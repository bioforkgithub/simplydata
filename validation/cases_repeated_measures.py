"""The reliability study for chapter 12 of the statistics book (repeated measures and mixed models): one case on real
data for each "same underneath" entry the chapter added. Each case runs the word and compares it with R (lme4,
lmerTest, afex, geepack, stats) or with the Python package called directly.

The data: sleepstudy (lme4), Oats (nlme) and ohio (geepack), already in the study, the rounding first base times of
Hollander & Wolfe (already in the study), and lme4's grouseticks. The R tables come from GPL packages, so they are
read from the installed packages, not stored (as validation/r_data.py does).

cases.py loads this file and calls add_to(), which adds the dataset and cases below to its own DATASETS and CASES and
teaches load() to read grouseticks from R.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

R_DATA_CH12 = {
    "grouseticks (lme4)": (("lme4",), "d <- lme4::grouseticks; list(ticks = as.integer(d$TICKS), "
                                      "brood = paste0('b', as.character(d$BROOD)), height = d$HEIGHT, "
                                      "year = paste0('y', as.character(d$YEAR)))"),
}


def _datasets(Dataset):
    return [
        Dataset("grouseticks (lme4)", "",
                "the number of ticks on the heads of 403 red grouse chicks in 118 broods, with the height of their "
                "site above sea level and the year (403 rows)",
                "Elston, D. A., Moss, R., Boulinier, T., Arrowsmith, C. & Lambin, X. (2001). Analysis of "
                "aggregation, a worked example: numbers of ticks on red grouse chicks. Parasitology 122, 563-569. "
                "Shipped with the R package lme4.",
                "GPL (>= 2) (lme4). Not stored here: read from lme4, so it needs R.",
                "https://doi.org/10.1017/S0031182001007740"),
    ]


def _cases(Case):
    return [
        Case("table.explain", "grouped_by=: reaction time over days of short sleep, a random intercept for each "
                              "driver (linear mixed model, REML)", "sleepstudy (lme4)", "real data",
             option="grouped_by=",
             ours="""
                 t = sdata.table(data)
                 r = t.explain("Reaction", using=["Days"], grouped_by="Subject").as_pandas().set_index("term")
                 m = t.explain("Reaction", using=["Days"], grouped_by="Subject",
                               show="how well it fits").as_pandas().set_index("measure")
                 {"Days": r.loc["Days", "estimate"], "Days SE": r.loc["Days", "standard error"],
                  "between": m.loc["variance between groups", "value"],
                  "within": m.loc["variance within groups", "value"]}
             """,
             r="""
                 m <- lme4::lmer(Reaction ~ Days + (1 | Subject))
                 v <- as.data.frame(lme4::VarCorr(m))
                 list(Days = unname(lme4::fixef(m)[2]), `Days SE` = unname(sqrt(diag(as.matrix(vcov(m))))[2]),
                      between = v$vcov[1], within = v$vcov[2])
             """, r_packages=("lme4",), r_tolerance=1e-6,
             note="simplydata fits this model with statsmodels MixedLM by REML; lme4 reaches the same optimum to "
                  "about 7 digits."),
        Case("table.explain", "own_slope_for=: reaction time over days of short sleep, each driver with an own "
                              "starting level and an own slope (random slopes, REML)", "sleepstudy (lme4)",
             "real data", option="own_slope_for=", ours_r=("lme4",),
             ours="""
                 t = sdata.table(data)
                 r = t.explain("Reaction", using=["Days"], grouped_by="Subject",
                               own_slope_for="Days").as_pandas().set_index("term")
                 m = t.explain("Reaction", using=["Days"], grouped_by="Subject", own_slope_for="Days",
                               show="how well it fits").as_pandas().set_index("measure")
                 {"Days": r.loc["Days", "estimate"], "Days SE": r.loc["Days", "standard error"],
                  "between": m.loc["variance between groups", "value"],
                  "within": m.loc["variance within groups", "value"]}
             """,
             r="""
                 m <- lme4::lmer(Reaction ~ Days + (1 + Days | Subject))
                 v <- as.data.frame(lme4::VarCorr(m))
                 list(Days = unname(lme4::fixef(m)[2]), `Days SE` = unname(sqrt(diag(as.matrix(vcov(m))))[2]),
                      between = v$vcov[1], within = v$vcov[4])
             """, r_packages=("lme4",), r_tolerance=1e-6,
             note="simplydata runs lme4 itself for random slopes; this case checks the model R gets from explain() "
                  "against R's own formula."),
        Case("table.explain", "grouped_by= a list: oat yield from nitrogen, plots of a variety inside blocks "
                              "(nested random effects, REML)", "Oats (nlme)", "real data",
             option="grouped_by= a list",
             ours="""
                 t = sdata.table(data)
                 r = t.explain("yield", using=["nitro"], grouped_by=["block", "variety"]).as_pandas()
                 r = r.set_index("term")
                 m = t.explain("yield", using=["nitro"], grouped_by=["block", "variety"],
                               show="how well it fits").as_pandas().set_index("measure")
                 {"nitro": r.loc["nitro", "estimate"], "nitro SE": r.loc["nitro", "standard error"],
                  "between blocks": m.loc["variance between groups", "value"],
                  "within": m.loc["variance within groups", "value"]}
             """,
             r="""
                 block <- factor(block); variety <- factor(variety)
                 # lme4's default optimiser stops early on these data: tighter tolerances reach the optimum
                 tight <- lme4::lmerControl(optimizer = "nloptwrap",
                                            optCtrl = list(xtol_abs = 1e-12, ftol_abs = 1e-14, xtol_rel = 1e-12,
                                                           maxeval = 1e5))
                 m <- lme4::lmer(yield ~ nitro + (1 | block/variety), control = tight)
                 v <- as.data.frame(lme4::VarCorr(m))
                 list(nitro = unname(lme4::fixef(m)[2]), `nitro SE` = unname(sqrt(diag(as.matrix(vcov(m))))[2]),
                      `between blocks` = v$vcov[v$grp == "block"], within = v$vcov[v$grp == "Residual"])
             """, r_packages=("lme4",), r_tolerance=1e-6,
             note="simplydata fits the nested model with statsmodels MixedLM (a variance component for the plots "
                  "inside each block). lme4's default optimiser stops about 5 digits short on these data; with "
                  "tighter tolerances it gives simplydata's (statsmodels MixedLM's) numbers to 7 digits."),
        Case("table.explain", 'p_value_by="satterthwaite": reaction time over days, t-test with Satterthwaite '
                              "degrees of freedom", "sleepstudy (lme4)", "real data",
             option='p_value_by="satterthwaite"', ours_r=("lmerTest",),
             ours="""
                 r = sdata.table(data).explain("Reaction", using=["Days"], grouped_by="Subject",
                                               p_value_by="satterthwaite").as_pandas().set_index("term")
                 {"Days df": r.loc["Days", "degrees of freedom"], "Days t": r.loc["Days", "statistic"],
                  "intercept df": r.loc["(intercept)", "degrees of freedom"],
                  "intercept p-value": r.loc["(intercept)", "p-value"]}
             """,
             r="""
                 m <- lmerTest::lmer(Reaction ~ Days + (1 | Subject))
                 s <- summary(m)$coefficients
                 list(`Days df` = s["Days", "df"], `Days t` = s["Days", "t value"],
                      `intercept df` = s["(Intercept)", "df"], `intercept p-value` = s["(Intercept)", "Pr(>|t|)"])
             """, r_packages=("lmerTest",), r_tolerance=1e-6),
        Case("table.explain", 'grouped_by= with outcome="yes or no": wheeze of 537 children from age and the '
                              "mother's smoking, a random intercept for each child (logistic mixed model)",
             "ohio (geepack)", "real data", option='grouped_by= with outcome="yes or no"', ours_r=("lme4",),
             ours="""
                 r = sdata.table(data).explain("wheeze", using=["age", "smoke"], outcome="yes or no",
                                               grouped_by="id").as_pandas().set_index("term")
                 {"age": r.loc["age", "log odds ratio"], "smoke": r.loc["smoke", "log odds ratio"],
                  "smoke SE": r.loc["smoke", "standard error"]}
             """,
             r="""
                 id <- factor(id)
                 m <- lme4::glmer(wheeze == "yes" ~ age + smoke + (1 | id), family = binomial)
                 list(age = unname(lme4::fixef(m)[2]), smoke = unname(lme4::fixef(m)[3]),
                      `smoke SE` = unname(sqrt(diag(as.matrix(vcov(m))))[3]))
             """, r_packages=("lme4",), r_tolerance=1e-5,
             note="simplydata runs lme4 itself (Laplace approximation); this case checks the model R gets from "
                  "explain() against R's own formula."),
        Case("table.explain", 'grouped_by= with outcome="counts": ticks on red grouse chicks in three years, a '
                              "random intercept for each brood (Poisson mixed model)", "grouseticks (lme4)",
             "real data", option='grouped_by= with outcome="counts"', ours_r=("lme4",),
             ours="""
                 r = sdata.table(data).explain("ticks", using=["year"], outcome="counts",
                                               grouped_by="brood").as_pandas().set_index("term")
                 {"1996": r.loc["year (y96)", "log rate ratio"], "1997": r.loc["year (y97)", "log rate ratio"],
                  "1996 SE": r.loc["year (y96)", "standard error"]}
             """,
             r="""
                 brood <- factor(brood)
                 m <- lme4::glmer(ticks ~ year + (1 | brood), family = poisson)
                 list(`1996` = unname(lme4::fixef(m)[2]), `1997` = unname(lme4::fixef(m)[3]),
                      `1996 SE` = unname(sqrt(diag(as.matrix(vcov(m))))[2]))
             """, r_packages=("lme4",), r_tolerance=1e-5,
             note="simplydata runs lme4 itself (Laplace approximation); this case checks the model R gets from "
                  "explain() against R's own formula."),
        Case("table.explain", 'effects="for the whole population": wheeze of 537 children from age and the '
                              "mother's smoking, rows of a child alike (exchangeable GEE)", "ohio (geepack)",
             "real data", option="effects=",
             ours="""
                 r = sdata.table(data).explain("wheeze", using=["age", "smoke"], outcome="yes or no", grouped_by="id",
                                               effects="for the whole population").as_pandas().set_index("term")
                 {"age": r.loc["age", "log odds ratio"], "smoke": r.loc["smoke", "log odds ratio"],
                  "smoke SE": r.loc["smoke", "standard error"]}
             """,
             parent="""
                 import statsmodels.api as sm
                 f = sm.GEE((data["wheeze"] == "yes").to_numpy(float), sm.add_constant(data[["age", "smoke"]]),
                            groups=data["id"], family=sm.families.Binomial(),
                            cov_struct=sm.cov_struct.Exchangeable()).fit(maxiter=200, ctol=1e-10, ddof_scale=0)
                 {"age": f.params["age"], "smoke": f.params["smoke"], "smoke SE": f.bse["smoke"]}
             """, parent_label="statsmodels GEE(cov_struct=Exchangeable())", parent_tolerance=1e-6,
             r="""
                 y <- as.integer(wheeze == "yes"); id <- factor(id, levels = unique(id))
                 f <- geepack::geeglm(y ~ age + smoke, id = id, family = binomial, corstr = "exchangeable")
                 s <- summary(f)$coefficients
                 list(age = s["age", "Estimate"], smoke = s["smoke", "Estimate"], `smoke SE` = s["smoke", "Std.err"])
             """, r_packages=("geepack",), r_tolerance=1e-3,
             note="statsmodels and geepack estimate the working correlation in slightly different ways, so they "
                  "agree to about 4 digits."),
        Case("table.explain", 'within_groups="in time order": wheeze of 537 children at ages 7 to 10 from age and '
                              "the mother's smoking, neighbouring ages more alike (AR-1 GEE)", "ohio (geepack)",
             "real data", option='within_groups="in time order"', ours_r=("geepack",),
             ours="""
                 r = sdata.table(data).explain("wheeze", using=["age", "smoke"], outcome="yes or no", grouped_by="id",
                                               effects="for the whole population",
                                               within_groups="in time order").as_pandas().set_index("term")
                 {"age": r.loc["age", "log odds ratio"], "smoke": r.loc["smoke", "log odds ratio"],
                  "smoke SE": r.loc["smoke", "standard error"]}
             """,
             r="""
                 y <- as.integer(wheeze == "yes"); id <- factor(id, levels = unique(id))
                 f <- geepack::geeglm(y ~ age + smoke, id = id, family = binomial, corstr = "ar1")
                 s <- summary(f)$coefficients
                 list(age = s["age", "Estimate"], smoke = s["smoke", "Estimate"], `smoke SE` = s["smoke", "Std.err"])
             """, r_packages=("geepack",), r_tolerance=1e-6,
             note="simplydata runs geepack itself for an AR-1 working correlation (statsmodels estimates it in "
                  "another way); the rows of each child are in age order. This case checks the model R gets from "
                  "explain() against R's own formula."),
        Case("table.compare_models", "grouped_by=: does the variety help explain oat yield, plots in blocks "
                                     "(likelihood-ratio test of two mixed models refitted by maximum likelihood)",
             "Oats (nlme)", "real data", option="grouped_by=",
             ours="""
                 r = sdata.table(data).compare_models("yield", using=["nitro"], against=["nitro", "variety"],
                                                      grouped_by="block").as_pandas().iloc[-1]
                 {"chi-square": r["statistic"], "degrees of freedom": r["degrees of freedom"], "p-value": r["p-value"]}
             """,
             r="""
                 block <- factor(block); variety <- factor(variety)
                 m0 <- lme4::lmer(yield ~ nitro + (1 | block)); m1 <- lme4::lmer(yield ~ nitro + variety + (1 | block))
                 a <- anova(m0, m1)
                 list(`chi-square` = a$Chisq[2], `degrees of freedom` = a$Df[2], `p-value` = a$`Pr(>Chisq)`[2])
             """, r_packages=("lme4",), r_tolerance=1e-5),
        Case("table.compare_averages_of", "matched_by=: reaction time of 18 drivers on each of 10 days of short "
                                          "sleep (repeated-measures ANOVA, Greenhouse-Geisser)", "sleepstudy (lme4)",
             "real data", option="matched_by=", ours_r=("afex",),
             ours="""
                 d = data.assign(day="day " + data["Days"].astype(int).astype(str))
                 r = sdata.table(d).compare_averages_of("Reaction", for_each_group_in="day",
                                                         matched_by="Subject").as_pandas().iloc[0]
                 {"F": r["statistic"], "df 1": r["degrees of freedom 1"], "df 2": r["degrees of freedom 2"],
                  "p-value": r["p-value"], "epsilon": r["Greenhouse-Geisser epsilon"], "Mauchly W": r["Mauchly W"]}
             """,
             r="""
                 d <- data.frame(Reaction = Reaction, Subject = Subject, day = paste("day", Days))
                 a <- afex::aov_ez(id = "Subject", dv = "Reaction", data = d, within = "day")
                 t <- anova(a, correction = "GG")
                 s <- summary(a)
                 list(F = t$F[1], `df 1` = t$`num Df`[1], `df 2` = t$`den Df`[1], `p-value` = t$`Pr(>F)`[1],
                      epsilon = s$pval.adjustments[1, "GG eps"], `Mauchly W` = s$sphericity.tests[1, "Test statistic"])
             """, r_packages=("afex",), r_tolerance=1e-6,
             note="simplydata runs afex itself; this case checks the table R gets from compare_averages_of() "
                  "against R's own call."),
        Case("table.compare_matched_columns", 'test_method="quade": rounding first base, 22 players, three routes',
             "rounding first base", "real data", option='test_method="quade"', ours_r=("effectsize",),
             ours="""
                 r = sdata.table(data).compare_matched_columns("round_out", "narrow_angle", "wide_angle",
                                                               test_method="quade").as_pandas().iloc[0]
                 {"F": r["statistic"], "p-value": r["p-value"]}
             """,
             r="""
                 q <- stats::quade.test(cbind(round_out, narrow_angle, wide_angle))
                 list(F = unname(q$statistic), `p-value` = q$p.value)
             """, r_tolerance=1e-10),
        Case("table.compare_matched_columns", 'test_method="page": rounding first base, 22 players, a rise from '
                                              "the wide angle to the round out", "rounding first base", "real data",
             option='test_method="page"',
             ours="""
                 r = sdata.table(data).compare_matched_columns("wide_angle", "narrow_angle", "round_out",
                                                               test_method="page").as_pandas().iloc[0]
                 {"L": r["statistic"], "p-value": r["p-value"]}
             """,
             parent="""
                 from scipy import stats
                 res = stats.page_trend_test(data[["wide_angle", "narrow_angle", "round_out"]].to_numpy(dtype=float))
                 {"L": res.statistic, "p-value": res.pvalue}
             """, parent_label="SciPy page_trend_test", parent_tolerance=1e-12),
        Case("table.compare_matched_columns", "with yes/no columns: wheeze of 537 children at ages 7, 8, 9 and 10 "
                                              "(Cochran's Q test)", "ohio (geepack)", "real data",
             option="with yes/no columns",
             ours="""
                 w = data.pivot(index="id", columns="age", values="wheeze")   # one row per child
                 w.columns = [f"age_{int(a) + 9}" for a in w.columns]
                 r = sdata.table(w.reset_index()).compare_matched_columns(
                     "age_7", "age_8", "age_9", "age_10").as_pandas().iloc[0]
                 {"Q": r["statistic"], "degrees of freedom": r["degrees of freedom"], "p-value": r["p-value"]}
             """,
             parent="""
                 from statsmodels.stats.contingency_tables import cochrans_q
                 w = data.pivot(index="id", columns="age", values="wheeze")
                 w.columns = [f"age_{int(a) + 9}" for a in w.columns]
                 res = cochrans_q((w[["age_7", "age_8", "age_9", "age_10"]] == "yes").astype(int).to_numpy())
                 {"Q": res.statistic, "degrees of freedom": res.df, "p-value": res.pvalue}
             """, parent_label="statsmodels cochrans_q", parent_tolerance=1e-12),
    ]


def add_to(namespace) -> None:
    """Add the chapter 12 dataset and cases to cases.py, and teach its load() the dataset read from R."""
    Dataset, Case = namespace["Dataset"], namespace["Case"]
    for d in _datasets(Dataset):
        namespace["DATASETS"][d.name] = d
    namespace["CASES"].extend(_cases(Case))
    namespace.setdefault("R_DATA", {}).update({name: packages for name, (packages, _) in R_DATA_CH12.items()})
    plain_load = namespace["load"]

    def load(name: str) -> pd.DataFrame:
        if name in R_DATA_CH12:
            from simplydata._r import need_r, r_call

            packages, code = R_DATA_CH12[name]
            need_r(packages, f"the {name} data")
            found = r_call(code, what=f"the {name} data")
            return pd.DataFrame({k: (np.asarray(v, dtype=float) if np.asarray(v).dtype.kind in "iuf" else list(v))
                                 for k, v in found.items()})
        return plain_load(name)

    namespace["load"] = load
