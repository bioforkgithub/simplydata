"""The reliability study for statsmodels batch 7 (approved by Manish 2026-12-03): GEE working correlations and ordinal
GEE. Each case runs the word on real data and compares it with statsmodels called directly and, where an R package
simplydata uses has the same method, with R (MASS polr for ordinal GEE with independence).

The data are the classic GEE examples of R geepack (ohio: wheeze of 537 children at ages 7 to 10; koch: an ordered
outcome of 72 patients on four days) and nlme's Oats (oat yield, plots inside blocks). They come from GPL
packages, so they are read from the installed packages, not stored (as validation/r_data.py does).

cases.py loads this file and calls add_to(), which adds the datasets and cases below to its own DATASETS and CASES and
teaches load() to read them from R.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

R_DATA_BATCH_7 = {
    "ohio (geepack)": (("geepack",), "e <- new.env(); utils::data('ohio', package = 'geepack', envir = e); "
                                     "d <- e$ohio; list(wheeze = ifelse(d$resp == 1, 'yes', 'no'), "
                                     "id = paste0('c', d$id), age = d$age, smoke = d$smoke)"),
    "koch (geepack)": (("geepack",), "e <- new.env(); utils::data('koch', package = 'geepack', envir = e); "
                                     "d <- e$koch; list(state = c('poor', 'fair', 'good')[d$y], "
                                     "id = paste0('p', d$id), trt = d$trt, day = d$day)"),
    "Oats (nlme)": (("nlme",), "d <- nlme::Oats; list(yield = d$yield, nitro = d$nitro, "
                               "block = as.character(d$Block), variety = as.character(d$Variety))"),
}
NO_R = "No R package simplydata uses has {what} (R geepack has {other})."


def _datasets(Dataset):
    gpl = "GPL (>= 3) (geepack). Not stored here: read from geepack, so it needs R."
    return [
        Dataset("ohio (geepack)", "",
                "wheeze (yes or no) of 537 children at ages 7, 8, 9 and 10, and whether the mother smoked (2148 rows)",
                "Ware, J. H., Dockery, D. W., Spiro, A., Speizer, F. E. & Ferris, B. G. (1984). Passive smoking, gas "
                "cooking and respiratory health of children living in six cities. American Review of Respiratory "
                "Disease 129, 366-374. Shipped with the R package geepack (Halekoh, Hojsgaard & Yan 2006, Journal of "
                "Statistical Software 15(2)).", gpl, "https://doi.org/10.18637/jss.v015.i02"),
        Dataset("koch (geepack)", "",
                "an ordered outcome (1 to 3) of 72 patients on days 3, 7, 10 and 14, with their treatment (288 rows)",
                "Koch, G. G. et al., as published with the R package geepack (Halekoh, Hojsgaard & Yan 2006, "
                "Journal of Statistical Software 15(2)), the example of geepack::ordgee.", gpl,
                "https://doi.org/10.18637/jss.v015.i02"),
        Dataset("Oats (nlme)", "",
                "yield of oats in a split-plot trial: 6 blocks, 3 varieties (whole plots) inside each block, 4 levels "
                "of nitrogen inside each plot (72 rows)",
                "Yates, F. (1935). Complex experiments. Journal of the Royal Statistical Society Supplement 2, "
                "181-247. Shipped with the R package nlme (Pinheiro & Bates 2000, Mixed-Effects Models in S and "
                "S-PLUS, Springer).", "GPL (>= 2) (nlme). Not stored here: read from nlme, so it needs R.",
                "https://cran.r-project.org/package=nlme"),
    ]


def _cases(Case):
    gee = 'grouped_by="id", effects="for the whole population"'
    return [
        # 7.1 each pair its own
        Case("table.explain", 'within_groups="each pair its own": wheeze from age and smoking, each pair of ages its '
                              "own correlation (unstructured GEE)", "ohio (geepack)", "real data",
             option='within_groups="each pair its own"',
             ours=f"""
                 r = sdata.table(data).explain("wheeze", using=["age", "smoke"], outcome="yes or no", {gee},
                                               within_groups="each pair its own").as_pandas().set_index("term")
                 {{"age": r.loc["age", "log odds ratio"], "smoke": r.loc["smoke", "log odds ratio"],
                  "smoke SE": r.loc["smoke", "standard error"]}}
             """,
             parent="""
                 import statsmodels.api as sm
                 f = sm.GEE((data["wheeze"] == "yes").to_numpy(float), sm.add_constant(data[["age", "smoke"]]),
                            groups=data["id"], family=sm.families.Binomial(), cov_struct=sm.cov_struct.Unstructured(),
                            time=data.groupby("id").cumcount().to_numpy()).fit(maxiter=200, ctol=1e-10, ddof_scale=0)
                 {"age": f.params["age"], "smoke": f.params["smoke"], "smoke SE": f.bse["smoke"]}
             """, parent_label="statsmodels GEE(cov_struct=Unstructured())",
             note='R geepack::geeglm(corstr = "unstructured") scales every pair of ages by one common variance, '
                  "statsmodels by the variance of each age, so their correlations (0.470 against 0.440 for ages 8 "
                  "and 9) and estimates differ a little; tests/test_statsmodels_batch7.py shows that from geepack's "
                  "own residuals."),
        # 7.2 by gap in time
        Case("table.explain", 'within_groups="by gap in time", rows_back=2: wheeze from age and smoking, one '
                              "correlation for each gap of up to 2 years (stationary GEE)", "ohio (geepack)",
             "real data", option='within_groups="by gap in time"',
             ours=f"""
                 r = sdata.table(data).explain("wheeze", using=["age", "smoke"], outcome="yes or no", {gee},
                                               within_groups="by gap in time", rows_back=2).as_pandas()
                 r = r.set_index("term")
                 {{"age": r.loc["age", "log odds ratio"], "smoke": r.loc["smoke", "log odds ratio"],
                  "smoke SE": r.loc["smoke", "standard error"]}}
             """,
             parent="""
                 import statsmodels.api as sm
                 f = sm.GEE((data["wheeze"] == "yes").to_numpy(float), sm.add_constant(data[["age", "smoke"]]),
                            groups=data["id"], family=sm.families.Binomial(),
                            cov_struct=sm.cov_struct.Stationary(max_lag=2, grid=True)).fit(maxiter=200, ctol=1e-10,
                                                                                          ddof_scale=0)
                 {"age": f.params["age"], "smoke": f.params["smoke"], "smoke SE": f.bse["smoke"]}
             """, parent_label="statsmodels GEE(cov_struct=Stationary(max_lag=2, grid=True))",
             note=NO_R.format(what="a correlation for each gap up to a longest gap", other="ar1 and unstructured")),
        # 7.3 groups inside groups
        Case("table.explain", 'grouped_by=["block", "variety"] with effects="for the whole population": oat yield '
                              "from nitrogen, plots inside blocks (nested GEE)", "Oats (nlme)", "real data",
             option='grouped_by= a list with effects="for the whole population"',
             ours="""
                 import io, contextlib
                 with contextlib.redirect_stdout(io.StringIO()) as said:
                     t = sdata.table(data)
                     r = t.explain("yield", using=["nitro"], grouped_by=["block", "variety"],
                                   effects="for the whole population").as_pandas().set_index("term")
                     m = t.explain("yield", using=["nitro"], grouped_by=["block", "variety"],
                                   effects="for the whole population",
                                   show="how well it fits").as_pandas().set_index("measure")
                 {"nitro": r.loc["nitro", "estimate"], "nitro SE": r.loc["nitro", "standard error"],
                  "between blocks": m.loc["variance between groups", "value"],
                  "between plots": m.loc["variance between groups inside groups", "value"],
                  "within": m.loc["variance within groups", "value"]}
             """,
             parent="""
                 import statsmodels.api as sm
                 s = sm.cov_struct.Nested()
                 f = sm.GEE(data["yield"], sm.add_constant(data[["nitro"]]), groups=data["block"],
                            dep_data=data["variety"].to_numpy(), cov_struct=s).fit(maxiter=200, ctol=1e-10,
                                                                                   ddof_scale=0)
                 v = s.summary()["Variance"]
                 {"nitro": f.params["nitro"], "nitro SE": f.bse["nitro"], "between blocks": v.iloc[0],
                  "between plots": v.iloc[1], "within": v.iloc[2]}
             """, parent_label="statsmodels GEE(cov_struct=Nested()).summary()",
             note=NO_R.format(what="GEE with groups inside groups", other="no nested structure") + " The mixed "
                  "model (lme4 lmer(yield ~ nitro + (1 | block/variety))) estimates the same parts by REML; GEE's are "
                  "moment estimates from the Pearson residuals."),
        # 7.4 ordered groups with GEE
        Case("table.explain", 'outcome="ordered groups" with effects="for the whole population": the state of 72 '
                              "patients over four days, one global odds ratio for every pair of days (ordinal GEE)",
             "koch (geepack)", "real data", option='outcome="ordered groups" with grouped_by=',
             ours=f"""
                 r = sdata.table(data).explain("state", using=["trt", "day"], outcome="ordered groups",
                                               in_order=["poor", "fair", "good"], {gee}).as_pandas()
                 r = r.set_index("term")
                 {{"trt": r.loc["trt", "log odds ratio"], "day": r.loc["day", "log odds ratio"],
                  "trt SE": r.loc["trt", "standard error"],
                  "cut-point poor | fair": r.loc["cut-point poor | fair", "log odds ratio"]}}
             """,
             parent="""
                 import statsmodels.api as sm
                 y = data["state"].map({"poor": 1.0, "fair": 2.0, "good": 3.0}).to_numpy()
                 f = sm.OrdinalGEE(y, data[["trt", "day"]].to_numpy(float), groups=data["id"],
                                   cov_struct=sm.cov_struct.GlobalOddsRatio("ordinal")).fit(maxiter=200, ctol=1e-10)
                 p, b = np.asarray(f.params), np.asarray(f.bse)
                 {"trt": p[2], "day": p[3], "trt SE": b[2], "cut-point poor | fair": -p[0]}
             """, parent_label='statsmodels OrdinalGEE(cov_struct=GlobalOddsRatio("ordinal"))',
             note="statsmodels gives the cut-points as intercepts of the chance of a higher group, with the other "
                  "sign (R polr's zeta). " + NO_R.format(
                      what="the global odds ratio of statsmodels", other="ordgee, Heagerty and Zeger's other "
                      "estimating equations, whose estimates differ")),
        Case("table.explain", 'outcome="ordered groups", within_groups="independent": the state of 72 patients over '
                              "four days, ordinal GEE with independence (the estimates of R polr)",
             "koch (geepack)", "real data", option='outcome="ordered groups" with within_groups="independent"',
             ours=f"""
                 r = sdata.table(data).explain("state", using=["trt", "day"], outcome="ordered groups",
                                               in_order=["poor", "fair", "good"], {gee},
                                               within_groups="independent").as_pandas().set_index("term")
                 {{"trt": r.loc["trt", "log odds ratio"], "day": r.loc["day", "log odds ratio"],
                  "cut-point poor | fair": r.loc["cut-point poor | fair", "log odds ratio"],
                  "cut-point fair | good": r.loc["cut-point fair | good", "log odds ratio"]}}
             """,
             parent="""
                 import statsmodels.api as sm
                 y = data["state"].map({"poor": 1.0, "fair": 2.0, "good": 3.0}).to_numpy()
                 f = sm.OrdinalGEE(y, data[["trt", "day"]].to_numpy(float), groups=data["id"],
                                   cov_struct=sm.cov_struct.OrdinalIndependence()).fit(maxiter=200, ctol=1e-10)
                 p = np.asarray(f.params)
                 {"trt": p[2], "day": p[3], "cut-point poor | fair": -p[0], "cut-point fair | good": -p[1]}
             """, parent_label="statsmodels OrdinalGEE(cov_struct=OrdinalIndependence())",
             r="""
                 p <- MASS::polr(factor(state, levels = c("poor", "fair", "good"), ordered = TRUE) ~ trt + day,
                                 control = list(reltol = 1e-14))
                 list(trt = unname(coef(p)["trt"]), day = unname(coef(p)["day"]),
                      `cut-point poor | fair` = unname(p$zeta[1]), `cut-point fair | good` = unname(p$zeta[2]))
             """, r_packages=("MASS",), r_tolerance=1e-6,
             note="With independence the estimating equations are polr's score equations, so the estimates are R "
                  "MASS::polr's (to the 1e-6 its optimiser reaches). The robust standard errors differ from R "
                  "sandwich::vcovCL(polr) only by the bread (statsmodels the expected information, sandwich polr's "
                  "observed Hessian), shown in tests/test_statsmodels_batch7.py."),
        # follow-ups (2026-12-03): effects="for the whole population" on add_predicted_column and compare_models
        Case("table.add_predicted_column", 'effects="for the whole population": the chance of wheeze each child '
                                           "has at each age, from GEE with one correlation between ages",
             "ohio (geepack)", "real data", option="effects=",
             ours=f"""
                 r = sdata.table(data).add_predicted_column("wheeze", using=["age", "smoke"], outcome="yes or no",
                                                            {gee}).as_pandas()["predicted wheeze"]
                 {{"first": r.iloc[0], "mean": r.mean(), "smallest": r.min(), "largest": r.max()}}
             """,
             parent="""
                 import statsmodels.api as sm
                 f = sm.GEE((data["wheeze"] == "yes").to_numpy(float), sm.add_constant(data[["age", "smoke"]]),
                            groups=data["id"], family=sm.families.Binomial(),
                            cov_struct=sm.cov_struct.Exchangeable()).fit(maxiter=200, ctol=1e-10, ddof_scale=0)
                 r = pd.Series(np.asarray(f.fittedvalues))
                 {"first": r.iloc[0], "mean": r.mean(), "smallest": r.min(), "largest": r.max()}
             """, parent_label="statsmodels GEE(cov_struct=Exchangeable()).fittedvalues",
             note="explain()'s GEE with within_groups=\"alike\" (exchangeable), as the follow-up made it; R "
                  "geepack::geeglm(corstr = \"exchangeable\") estimates the correlation by its own moment formula, "
                  "so it is not the reference here."),
        Case("table.compare_models", 'effects="for the whole population": does smoking add to age in GEE for wheeze? '
                                     "The generalised score test", "ohio (geepack)", "real data", option="effects=",
             ours=f"""
                 r = sdata.table(data).compare_models("wheeze", using=["age"], against=["age", "smoke"],
                                                      outcome="yes or no", {gee}).as_pandas().iloc[-1]
                 {{"statistic": r["statistic"], "p-value": r["p-value"]}}
             """,
             parent="""
                 import statsmodels.api as sm
                 y = (data["wheeze"] == "yes").to_numpy(float)
                 small = sm.GEE(y, sm.add_constant(data[["age"]]), groups=data["id"], family=sm.families.Binomial(),
                                cov_struct=sm.cov_struct.Exchangeable()).fit(maxiter=200, ctol=1e-10, ddof_scale=0)
                 big = sm.GEE(y, sm.add_constant(data[["age", "smoke"]]), groups=data["id"],
                              family=sm.families.Binomial(), cov_struct=sm.cov_struct.Exchangeable())
                 t = big.compare_score_test(small)
                 {"statistic": t["statistic"], "p-value": t["p-value"]}
             """, parent_label="statsmodels GEE.compare_score_test()",
             note="GEE has no likelihood, so there is no likelihood-ratio test, AIC or BIC; R geepack's anova.geeglm "
                  "gives a Wald test instead of the score test."),
    ]


def add_to(namespace) -> None:
    """Add the statsmodels batch 7 datasets and cases to cases.py, and teach its load() the datasets read from R."""
    Dataset, Case = namespace["Dataset"], namespace["Case"]
    for d in _datasets(Dataset):
        namespace["DATASETS"][d.name] = d
    namespace["CASES"].extend(_cases(Case))
    namespace.setdefault("R_DATA", {}).update({name: packages for name, (packages, _) in R_DATA_BATCH_7.items()})
    plain_load = namespace["load"]

    def load(name: str) -> pd.DataFrame:
        if name in R_DATA_BATCH_7:
            from simplydata._r import need_r, r_call

            packages, code = R_DATA_BATCH_7[name]
            need_r(packages, f"the {name} data")
            found = r_call(code, what=f"the {name} data")
            return pd.DataFrame({k: (np.asarray(v, dtype=float) if np.asarray(v).dtype.kind in "iuf" else list(v))
                                 for k, v in found.items()})
        return plain_load(name)

    namespace["load"] = load
