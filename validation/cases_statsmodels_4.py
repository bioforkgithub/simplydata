"""The reliability study for statsmodels batch 4 (approved by Manish 2026-12-03): GLM families, links and count
models. Each case runs the word on real data and compares it with statsmodels called directly and, where an R package
simplydata uses has the same model, with R (glm). The checks against R statmod and VGAM, which simplydata does not
use, are in tests/test_statsmodels_batch4.py, where those packages are installed.

cases.py loads this file and calls add_to(), which adds the cases below to its own CASES. The datasets (lalonde,
mtcars, birthwt, NMES 1988 and Seatbelts; for chapter 10 of the statistics book also warpbreaks, iris,
koch, poisons and Engel's food expenditure) are already in the study.
"""

from __future__ import annotations


def _cases(Case):
    return [
        # 4.1 Tweedie
        Case("table.explain", "outcome=\"positive numbers or zero\": 1978 earnings of the job-training study (many "
                              "exactly 0) from treatment, age and years of school, a Tweedie model",
             "lalonde", "real data", option='outcome="positive numbers or zero"',
             ours="""
                 r = sdata.table(data).explain("re78", using=["treat", "age", "educ"],
                                               outcome="positive numbers or zero").as_pandas().set_index("term")
                 {"treat": r.loc["treat", "log ratio of averages"], "educ": r.loc["educ", "log ratio of averages"],
                  "treat SE": r.loc["treat", "standard error"], "educ p": r.loc["educ", "p-value"]}
             """,
             parent="""
                 import statsmodels.api as sm
                 X = sm.add_constant(data[["treat", "age", "educ"]].astype(float))
                 f = sm.GLM(data["re78"].astype(float), X, family=sm.families.Tweedie(
                     var_power=1.5, link=sm.families.links.Log())).fit(tol=1e-10, scale="X2", use_t=True)
                 {"treat": f.params["treat"], "educ": f.params["educ"], "treat SE": f.bse["treat"],
                  "educ p": f.pvalues["educ"]}
             """, parent_label="statsmodels GLM Tweedie",
             note="R statmod::tweedie is not an R package simplydata uses; its check (the same estimates to 6 digits) "
                  "stays in tests/test_statsmodels_batch4.py, where it is installed."),
        # 4.2 inverse Gaussian
        Case("table.explain", "outcome=\"positive numbers with a long tail\": miles per gallon from weight, an "
                              "inverse Gaussian model with a log link",
             "mtcars", "real data", option='outcome="positive numbers with a long tail"',
             ours="""
                 import io, contextlib
                 with contextlib.redirect_stdout(io.StringIO()) as said:
                     r = sdata.table(data).explain("mpg", using=["wt"],
                                                   outcome="positive numbers with a long tail").as_pandas()
                 r = r.set_index("term")
                 {"wt": r.loc["wt", "log ratio of averages"], "wt SE": r.loc["wt", "standard error"],
                  "AIC": float(said.getvalue().split("AIC ")[1].split(",")[0])}
             """,
             parent="""
                 import statsmodels.api as sm
                 X = sm.add_constant(data[["wt"]].astype(float))
                 y = data["mpg"].astype(float)
                 f = sm.GLM(y, X, family=sm.families.InverseGaussian(link=sm.families.links.Log())).fit(
                     tol=1e-10, scale="X2")
                 ll = f.family.loglike(y, f.fittedvalues, scale=f.deviance / len(y))
                 {"wt": f.params["wt"], "wt SE": f.bse["wt"], "AIC": round(-2 * ll + 2 * 3)}
             """, parent_label="statsmodels GLM InverseGaussian",
             r="""
                 m <- glm(mpg ~ wt, family = inverse.gaussian(link = "log"),
                          control = glm.control(epsilon = 1e-14, maxit = 100))
                 s <- summary(m)$coefficients
                 list(wt = s["wt", 1], `wt SE` = s["wt", 2], AIC = round(AIC(m)))
             """, r_tolerance=1e-7,
             note="The printout gives AIC to 3 significant figures (rounded here on both sides); AIC as R logLik(), "
                  "the dispersion taken as deviance / n and counted as one more value."),
        # 4.3 links
        Case("table.explain", "link=\"cauchit\": low birth weight from the mother's weight and smoking",
             "birthwt", "real data", option='link="cauchit"',
             ours="""
                 r = sdata.table(data).explain("low", using=["lwt", "smoke"], outcome="yes or no",
                                               link="cauchit").as_pandas().set_index("term")
                 {"lwt": r.loc["lwt", "estimate (cauchit scale)"], "smoke": r.loc["smoke", "estimate (cauchit scale)"],
                  "smoke SE": r.loc["smoke", "standard error"]}
             """,
             parent="""
                 import statsmodels.api as sm
                 f = sm.GLM(data["low"].astype(float), sm.add_constant(data[["lwt", "smoke"]].astype(float)),
                            family=sm.families.Binomial(link=sm.families.links.Cauchy())).fit(tol=1e-10)
                 {"lwt": f.params["lwt"], "smoke": f.params["smoke"], "smoke SE": f.bse["smoke"]}
             """, parent_label="statsmodels GLM Binomial(Cauchy)",
             r="""
                 s <- summary(glm(low ~ lwt + smoke, family = binomial("cauchit"),
                                  control = glm.control(epsilon = 1e-14, maxit = 100)))$coefficients
                 list(lwt = s["lwt", 1], smoke = s["smoke", 1], `smoke SE` = s["smoke", 2])
             """, r_tolerance=1e-6),
        Case("table.explain", "link=\"log-log\": low birth weight from the mother's weight and smoking",
             "birthwt", "real data", option='link="log-log"',
             ours="""
                 r = sdata.table(data).explain("low", using=["lwt", "smoke"], outcome="yes or no",
                                               link="log-log").as_pandas().set_index("term")
                 {"lwt": r.loc["lwt", "estimate (log-log scale)"], "smoke": r.loc["smoke", "estimate (log-log scale)"],
                  "smoke SE": r.loc["smoke", "standard error"]}
             """,
             parent="""
                 import statsmodels.api as sm
                 f = sm.GLM(data["low"].astype(float), sm.add_constant(data[["lwt", "smoke"]].astype(float)),
                            family=sm.families.Binomial(link=sm.families.links.LogLog())).fit(tol=1e-10)
                 {"lwt": f.params["lwt"], "smoke": f.params["smoke"], "smoke SE": f.bse["smoke"]}
             """, parent_label="statsmodels GLM Binomial(LogLog)",
             r="""
                 s <- summary(glm(I(1 - low) ~ lwt + smoke, family = binomial("cloglog"),
                                  control = glm.control(epsilon = 1e-14, maxit = 100)))$coefficients
                 list(lwt = -s["lwt", 1], smoke = -s["smoke", 1], `smoke SE` = s["smoke", 2])
             """, r_tolerance=1e-6,
             note="R's binomial() has no log-log link: the log-log of yes is minus the complementary log-log of no."),
        # 4.4 generalised Poisson
        Case("table.explain", "outcome=\"counts with any spread\": physician office visits of the elderly from chronic "
                              "conditions and hospital stays, a generalised Poisson model",
             "NMES 1988", "real data", option='outcome="counts with any spread"',
             ours="""
                 r = sdata.table(data).explain("visits", using=["chronic", "hospital"],
                                               outcome="counts with any spread").as_pandas().set_index("term")
                 {"chronic": r.loc["chronic", "log rate ratio"], "hospital": r.loc["hospital", "log rate ratio"]}
             """,
             parent="""
                 import statsmodels.api as sm
                 from statsmodels.discrete.discrete_model import GeneralizedPoisson
                 m = GeneralizedPoisson(data["visits"].astype(float),
                                        sm.add_constant(data[["chronic", "hospital"]].astype(float)), p=1)
                 f = m.fit(method="bfgs", maxiter=5000, gtol=1e-10, disp=0)
                 f = m.fit(start_params=f.params, method="newton", maxiter=200, disp=0)
                 {"chronic": f.params["chronic"], "hospital": f.params["hospital"]}
             """, parent_label="statsmodels GeneralizedPoisson(p=1)", parent_tolerance=1e-8,
             note="R VGAM is not an R package simplydata uses; its check (the same estimates as VGAM genpoisson1) stays "
                  "in tests/test_statsmodels_batch4.py, where it is installed. VGAM's standard errors come from the "
                  "expected information, statsmodels' from the observed Hessian, so they differ by a few percent."),
        # 4.5 NB1
        Case("table.explain", "outcome=\"counts that vary a lot\", spread_power=1: physician office visits, NB1",
             "NMES 1988", "real data", option="spread_power=",
             ours="""
                 r = sdata.table(data).explain("visits", using=["chronic", "hospital"], outcome="counts that vary a lot",
                                               spread_power=1).as_pandas().set_index("term")
                 {"chronic": r.loc["chronic", "log rate ratio"], "chronic SE": r.loc["chronic", "standard error"]}
             """,
             parent="""
                 import statsmodels.api as sm
                 from statsmodels.discrete.discrete_model import NegativeBinomialP
                 m = NegativeBinomialP(data["visits"].astype(float),
                                       sm.add_constant(data[["chronic", "hospital"]].astype(float)), p=1)
                 f = m.fit(method="bfgs", maxiter=5000, gtol=1e-10, disp=0)
                 f = m.fit(start_params=f.params, method="newton", maxiter=200, disp=0)
                 {"chronic": f.params["chronic"], "chronic SE": f.bse["chronic"]}
             """, parent_label="statsmodels NegativeBinomialP(p=1)", parent_tolerance=1e-8,
             note="No R check: the R packages with NB1 (glmmTMB, countreg) are not ones simplydata uses."),
        # 4.6 zero-truncated counts
        Case("table.explain", "outcome=\"counts above zero\": physician office visits of the people with at least "
                              "one, a zero-truncated Poisson model",
             "NMES 1988", "real data", option='outcome="counts above zero"',
             ours="""
                 t = sdata.table(data).keep_rows_where("visits", is_above=0)
                 r = t.explain("visits", using=["chronic", "hospital"], outcome="counts above zero").as_pandas()
                 r = r.set_index("term")
                 {"chronic": r.loc["chronic", "log rate ratio"], "chronic SE": r.loc["chronic", "standard error"]}
             """,
             parent="""
                 import statsmodels.api as sm
                 from statsmodels.discrete.truncated_model import TruncatedLFPoisson
                 d = data[data["visits"] > 0]
                 m = TruncatedLFPoisson(d["visits"].astype(float), sm.add_constant(d[["chronic", "hospital"]].astype(
                     float)), truncation=0)
                 f = m.fit(method="bfgs", maxiter=5000, gtol=1e-10, disp=0)
                 f = m.fit(start_params=f.params, method="newton", maxiter=200, disp=0)
                 {"chronic": f.params["chronic"], "chronic SE": f.bse["chronic"]}
             """, parent_label="statsmodels TruncatedLFPoisson", parent_tolerance=1e-8,
             note="R VGAM is not an R package simplydata uses; its check (VGAM pospoisson, the same estimates and "
                  "standard errors) stays in tests/test_statsmodels_batch4.py, where it is installed."),
        Case("table.explain", "outcome=\"counts above zero that vary a lot\": physician office visits of the people "
                              "with at least one, a zero-truncated negative binomial model",
             "NMES 1988", "real data", option='outcome="counts above zero that vary a lot"',
             ours="""
                 t = sdata.table(data).keep_rows_where("visits", is_above=0)
                 r = t.explain("visits", using=["chronic", "hospital"],
                               outcome="counts above zero that vary a lot").as_pandas().set_index("term")
                 {"chronic": r.loc["chronic", "log rate ratio"], "hospital": r.loc["hospital", "log rate ratio"]}
             """,
             parent="""
                 import statsmodels.api as sm
                 from statsmodels.discrete.truncated_model import TruncatedLFNegativeBinomialP
                 d = data[data["visits"] > 0]
                 m = TruncatedLFNegativeBinomialP(d["visits"].astype(float), sm.add_constant(
                     d[["chronic", "hospital"]].astype(float)), truncation=0, p=2)
                 f = m.fit(method="bfgs", maxiter=5000, gtol=1e-10, disp=0)
                 f = m.fit(start_params=f.params, method="newton", maxiter=200, disp=0)
                 {"chronic": f.params["chronic"], "hospital": f.params["hospital"]}
             """, parent_label="statsmodels TruncatedLFNegativeBinomialP", parent_tolerance=1e-8,
             note="R VGAM is not an R package simplydata uses; its check (VGAM posnegbinomial, the same estimates) "
                  "stays in tests/test_statsmodels_batch4.py, where it is installed."),
        # 4.7 zero-inflated generalised Poisson
        Case("table.explain", "outcome=\"counts with many zeros and any spread\": physician office visits, a "
                              "zero-inflated generalised Poisson model",
             "NMES 1988", "real data", option='outcome="counts with many zeros and any spread"',
             ours="""
                 r = sdata.table(data).explain("visits", using=["chronic", "hospital"],
                                               outcome="counts with many zeros and any spread").as_pandas()
                 c = r[r["part"] == "count"].set_index("term")
                 z = r[r["part"] == "extra zeros"].set_index("term")
                 {"chronic": c.loc["chronic", "log ratio"], "chronic (extra zeros)": z.loc["chronic", "log ratio"]}
             """,
             parent="""
                 import statsmodels.api as sm
                 from statsmodels.discrete.count_model import ZeroInflatedGeneralizedPoisson
                 X = sm.add_constant(data[["chronic", "hospital"]].astype(float))
                 m = ZeroInflatedGeneralizedPoisson(data["visits"].astype(float), X, exog_infl=X, inflation="logit",
                                                    p=1)
                 f = m.fit(method="bfgs", maxiter=5000, gtol=1e-10, disp=0)
                 f = m.fit(start_params=f.params, method="newton", maxiter=200, disp=0)
                 {"chronic": f.params["chronic"], "chronic (extra zeros)": f.params["inflate_chronic"]}
             """, parent_label="statsmodels ZeroInflatedGeneralizedPoisson(p=1)", parent_tolerance=1e-8,
             note="No R check: pscl's zeroinfl has no generalised Poisson count part."),
        # 4.8 conditional Poisson
        Case("table.explain", "outcome=\"counts\", matched_by=\"year\": drivers killed each month, compared only "
                              "within the same year, from the seat-belt law and front-seat casualties",
             "Seatbelts", "real data", option='matched_by= with outcome="counts"',
             ours="""
                 r = sdata.table(data).explain("DriversKilled", using=["law", "front"], outcome="counts",
                                               matched_by="year").as_pandas().set_index("term")
                 {"law": r.loc["law", "log rate ratio"], "front": r.loc["front", "log rate ratio"],
                  "front SE": r.loc["front", "standard error"]}
             """,
             parent="""
                 from statsmodels.discrete.conditional_models import ConditionalPoisson
                 f = ConditionalPoisson(data["DriversKilled"].astype(float), data[["law", "front"]].to_numpy(float),
                                        groups=data["year"].to_numpy()).fit(method="newton", maxiter=200, disp=0)
                 b, se = list(f.params), list(f.bse)
                 {"law": b[0], "front": b[1], "front SE": se[1]}
             """, parent_label="statsmodels ConditionalPoisson",
             r="""
                 s <- summary(glm(DriversKilled ~ law + front + factor(year), family = poisson,
                                  control = glm.control(epsilon = 1e-14, maxit = 100)))$coefficients
                 list(law = s["law", 1], front = s["front", 1], `front SE` = s["front", 2])
             """, r_tolerance=1e-6,
             note="For Poisson counts the conditional likelihood gives the same effects and standard errors as a "
                  "Poisson model with one level per set."),
        # 4.7 the outcome= values taught in chapter 10 of the statistics book (added 2026-12-16); the datasets
        # warpbreaks, iris, koch (geepack), poisons (boot) and Engel food expenditure are read by the other files
        Case("table.explain", 'outcome="yes or no": low birth weight from the mother\'s age, weight and smoking, '
                              "logistic regression", "birthwt", "real data", option='outcome="yes or no"',
             ours="""
                 r = sdata.table(data).explain("low", using=["age", "lwt", "smoke"],
                                               outcome="yes or no").as_pandas().set_index("term")
                 {"smoke": r.loc["smoke", "log odds ratio"], "lwt": r.loc["lwt", "log odds ratio"],
                  "smoke SE": r.loc["smoke", "standard error"]}
             """,
             parent="""
                 import statsmodels.api as sm
                 f = sm.GLM(data["low"].astype(float), sm.add_constant(data[["age", "lwt", "smoke"]].astype(float)),
                            family=sm.families.Binomial()).fit(tol=1e-10)
                 {"smoke": f.params["smoke"], "lwt": f.params["lwt"], "smoke SE": f.bse["smoke"]}
             """, parent_label="statsmodels GLM Binomial", parent_tolerance=1e-8,
             r="""
                 s <- summary(glm(low ~ age + lwt + smoke, family = binomial,
                                  control = glm.control(epsilon = 1e-14, maxit = 100)))$coefficients
                 list(smoke = s["smoke", 1], lwt = s["lwt", 1], `smoke SE` = s["smoke", 2])
             """, r_tolerance=1e-6,
             note="The estimates agree to 1e-10; the standard errors to about 1e-7, as R's summary() takes them from "
                  "the weights of the last IRLS step and statsmodels from the final estimates."),
        Case("table.explain", 'outcome="counts": warp breaks per loom from wool and tension, Poisson regression',
             "warpbreaks", "real data", option='outcome="counts"',
             ours="""
                 r = sdata.table(data).explain("breaks", using=["wool", "tension"],
                                               outcome="counts").as_pandas().set_index("term")
                 {"wool B": r.loc["wool (B)", "log rate ratio"], "tension L": r.loc["tension (L)", "log rate ratio"],
                  "wool B SE": r.loc["wool (B)", "standard error"]}
             """,
             parent="""
                 import statsmodels.api as sm
                 X = sm.add_constant(pd.get_dummies(data[["wool", "tension"]], drop_first=True, dtype=float))
                 f = sm.GLM(data["breaks"].astype(float), X, family=sm.families.Poisson()).fit(tol=1e-10)
                 {"wool B": f.params["wool_B"], "tension L": f.params["tension_L"], "wool B SE": f.bse["wool_B"]}
             """, parent_label="statsmodels GLM Poisson", parent_tolerance=1e-8,
             r="""
                 s <- summary(glm(breaks ~ wool + factor(tension), family = poisson,
                                  control = glm.control(epsilon = 1e-14, maxit = 100)))$coefficients
                 list(`wool B` = s["woolB", 1], `tension L` = s["factor(tension)L", 1], `wool B SE` = s["woolB", 2])
             """, r_tolerance=1e-6,
             note="The baseline tension is H, the first in sorted order, as R's factor() of the text column. The "
                  "standard errors agree to about 1e-7, as R's summary() takes them from the weights of the last IRLS "
                  "step."),
        Case("table.explain", 'outcome="counts (overdispersed)": warp breaks per loom from wool and tension, '
                              "quasi-Poisson regression", "warpbreaks", "real data",
             option='outcome="counts (overdispersed)"',
             ours="""
                 r = sdata.table(data).explain("breaks", using=["wool", "tension"],
                                               outcome="counts (overdispersed)").as_pandas().set_index("term")
                 {"wool B": r.loc["wool (B)", "log rate ratio"], "wool B SE": r.loc["wool (B)", "standard error"],
                  "wool B p": r.loc["wool (B)", "p-value"]}
             """,
             parent="""
                 import statsmodels.api as sm
                 X = sm.add_constant(pd.get_dummies(data[["wool", "tension"]], drop_first=True, dtype=float))
                 f = sm.GLM(data["breaks"].astype(float), X, family=sm.families.Poisson()).fit(
                     tol=1e-10, scale="X2", use_t=True)
                 {"wool B": f.params["wool_B"], "wool B SE": f.bse["wool_B"], "wool B p": f.pvalues["wool_B"]}
             """, parent_label="statsmodels GLM Poisson, scale=\"X2\"", parent_tolerance=1e-8,
             r="""
                 s <- summary(glm(breaks ~ wool + factor(tension), family = quasipoisson,
                                  control = glm.control(epsilon = 1e-14, maxit = 100)))$coefficients
                 list(`wool B` = s["woolB", 1], `wool B SE` = s["woolB", 2], `wool B p` = s["woolB", 4])
             """, r_tolerance=1e-7),
        Case("table.explain", 'outcome="counts that vary a lot": warp breaks per loom from wool and tension, '
                              "negative binomial regression", "warpbreaks", "real data",
             option='outcome="counts that vary a lot"',
             ours="""
                 r = sdata.table(data).explain("breaks", using=["wool", "tension"],
                                               outcome="counts that vary a lot").as_pandas().set_index("term")
                 {"wool B": r.loc["wool (B)", "log rate ratio"], "tension L": r.loc["tension (L)", "log rate ratio"],
                  "wool B SE": r.loc["wool (B)", "standard error"]}
             """,
             r="""
                 m <- MASS::glm.nb(breaks ~ wool + factor(tension), control = glm.control(epsilon = 1e-14, maxit = 100))
                 s <- summary(m)$coefficients
                 list(`wool B` = s["woolB", 1], `tension L` = s["factor(tension)L", 1], `wool B SE` = s["woolB", 2])
             """, r_packages=("MASS",), r_tolerance=1e-5,
             note="theta by maximum likelihood on both sides (R 9.94); the estimates agree to the 1e-6 that glm.nb's "
                  "alternating fit reaches."),
        Case("table.explain", 'outcome="ordered groups": the state (poor, fair, good) of 72 patients from treatment '
                              "and day, the proportional-odds model", "koch (geepack)", "real data",
             option='outcome="ordered groups"',
             ours="""
                 r = sdata.table(data).explain("state", using=["trt", "day"], outcome="ordered groups",
                                               in_order=["poor", "fair", "good"]).as_pandas().set_index("term")
                 {"trt": r.loc["trt", "log odds ratio"], "trt SE": r.loc["trt", "standard error"],
                  "cut-point poor | fair": r.loc["cut-point poor | fair", "log odds ratio"]}
             """,
             r="""
                 p <- MASS::polr(factor(state, levels = c("poor", "fair", "good"), ordered = TRUE) ~ trt + day,
                                 Hess = TRUE, control = list(reltol = 1e-14))
                 s <- summary(p)$coefficients
                 list(trt = s["trt", 1], `trt SE` = s["trt", 2], `cut-point poor | fair` = s["poor|fair", 1])
             """, r_packages=("MASS",), r_tolerance=1e-5,
             note="Each patient is counted on four days, so the rows are not independent: this case checks the "
                  "computation only; the GEE cases above allow for the patients."),
        Case("table.explain", 'outcome="groups": the species of 150 irises from the width of the sepal, multinomial '
                              "logistic regression", "iris", "real data", option='outcome="groups"',
             ours="""
                 r = sdata.table(data).explain("Species", using=["Sepal.Width"], outcome="groups").as_pandas()
                 v = r[r["group"] == "versicolor"].set_index("term")
                 {"versicolor: Sepal.Width": v.loc["Sepal.Width", "log odds ratio"],
                  "versicolor: Sepal.Width SE": v.loc["Sepal.Width", "standard error"]}
             """,
             r="""
                 n <- nnet::multinom(factor(Species) ~ Sepal.Width, reltol = 1e-14, maxit = 1000, trace = FALSE)
                 list(`versicolor: Sepal.Width` = coef(n)["versicolor", "Sepal.Width"],
                      `versicolor: Sepal.Width SE` = sqrt(diag(vcov(n)))[["versicolor:Sepal.Width"]])
             """, r_packages=("nnet",), r_tolerance=1e-5,
             note="setosa, first in sorted order, is the baseline on both sides; nnet's optimiser stops at about "
                  "1e-6."),
        Case("table.explain", 'outcome="positive numbers": survival times of animals from poison and treatment '
                              "(Box & Cox), gamma regression with a log link", "poisons (boot)", "real data",
             option='outcome="positive numbers"',
             ours="""
                 r = sdata.table(data).explain("time", using=["poison", "treat"],
                                               outcome="positive numbers").as_pandas().set_index("term")
                 {"treat B": r.loc["treat (B)", "log ratio of averages"],
                  "treat B SE": r.loc["treat (B)", "standard error"], "poison 2 p": r.loc["poison (2)", "p-value"]}
             """,
             parent="""
                 import statsmodels.api as sm
                 X = sm.add_constant(pd.get_dummies(data[["poison", "treat"]], drop_first=True, dtype=float))
                 f = sm.GLM(data["time"].astype(float), X, family=sm.families.Gamma(link=sm.families.links.Log())).fit(
                     tol=1e-10, scale="X2", use_t=True)
                 {"treat B": f.params["treat_B"], "treat B SE": f.bse["treat_B"], "poison 2 p": f.pvalues["poison_2"]}
             """, parent_label="statsmodels GLM Gamma(Log), scale=\"X2\"", parent_tolerance=1e-7,
             r="""
                 s <- summary(glm(time ~ factor(poison) + factor(treat), family = Gamma(link = "log"),
                                  control = glm.control(epsilon = 1e-14, maxit = 100)))$coefficients
                 list(`treat B` = s["factor(treat)B", 1], `treat B SE` = s["factor(treat)B", 2],
                      `poison 2 p` = s["factor(poison)2", 4])
             """, r_tolerance=1e-7),
        Case("table.explain", 'outcome="shares": the share of income spent on food in 235 Belgian households '
                              "(Engel) from income, beta regression", "Engel food expenditure", "real data",
             option='outcome="shares"', ours_r=("betareg",),
             ours="""
                 t = sdata.table(data)
                 t.add_column("share", "foodexp / income")
                 r = t.explain("share", using=["income"], outcome="shares").as_pandas().set_index("term")
                 {"income": r.loc["income", "log odds ratio"], "income SE": r.loc["income", "standard error"]}
             """,
             r="""
                 b <- betareg::betareg(I(foodexp / income) ~ income)
                 list(income = coef(b)[["income"]], `income SE` = sqrt(diag(vcov(b)))[["income"]])
             """, r_packages=("betareg",), r_tolerance=1e-6,
             note="simplydata runs R betareg itself; the case checks that the share column it makes and the model "
                  "it calls give R's numbers."),
    ]


def add_to(namespace) -> None:
    """Add the statsmodels batch 4 cases to cases.py."""
    namespace["CASES"].extend(_cases(namespace["Case"]))
