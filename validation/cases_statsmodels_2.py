"""The reliability study for statsmodels batch 2 (approved by Manish 2026-12-03): regression checks, robust errors and
non-nested models. Each case runs the word on real data and compares it with statsmodels called directly and, where R
has the same method, with R (lmtest, sandwich).

cases.py loads this file and calls add_to(), which adds the cases below to its own CASES. The datasets (Seatbelts,
mtcars and sleepstudy) are already in the study.
"""

from __future__ import annotations


def _cases(Case):
    return [
        # 2.1 to 2.4: the tests of time order, rows in month order
        Case("table.check_model_of", "sorted_by=, rows_back=: drivers killed or seriously injured in Great Britain "
                                     "each month, 1969-1984, against the front-seat passengers killed or "
                                     "injured; tests of time order",
             "Seatbelts", "real data", option="sorted_by=",
             ours="""
                 r = sdata.table(data).check_model_of("drivers", using=["front"], sorted_by="month", rows_back=12,
                                                      show="numbers").as_pandas().set_index("check")
                 {"Durbin-Watson": r.loc["Durbin-Watson statistic", "value"],
                  "Breusch-Godfrey": r.loc["Breusch-Godfrey test (chi-square)", "value"],
                  "Breusch-Godfrey p": r.loc["Breusch-Godfrey test (chi-square)", "p-value"],
                  "Goldfeld-Quandt": r.loc["Goldfeld-Quandt test (F)", "value"]}
             """,
             parent="""
                 import statsmodels.api as sm
                 from statsmodels.stats import diagnostic as d
                 from statsmodels.stats.stattools import durbin_watson
                 ordered = data.sort_values("month", kind="stable")
                 y, X = ordered["drivers"].to_numpy(float), sm.add_constant(ordered["front"].to_numpy(float))
                 fit = sm.OLS(y, X).fit()
                 bg = d.acorr_breusch_godfrey(fit, nlags=12)
                 {"Durbin-Watson": durbin_watson(fit.resid), "Breusch-Godfrey": bg[0], "Breusch-Godfrey p": bg[1],
                  "Goldfeld-Quandt": d.het_goldfeldquandt(y, X)[0]}
             """, parent_label="statsmodels.stats.diagnostic",
             r="""
                 m <- lm(drivers ~ front)
                 b <- lmtest::bgtest(m, order = 12)
                 list(`Durbin-Watson` = unname(lmtest::dwtest(m)$statistic), `Breusch-Godfrey` = unname(b$statistic),
                      `Breusch-Godfrey p` = b$p.value, `Goldfeld-Quandt` = unname(lmtest::gqtest(m)$statistic))
             """, r_packages=("lmtest",), r_tolerance=1e-9,
             note="The rows come in month order; R gets them in the same order. (With the 0/1 law column the first half "
                  "of the rows has no law months, so Goldfeld-Quandt's first regression would have a column of "
                  "zeros; front-seat casualties are used instead.)"),
        # 2.6: the tests of a straight line, rows in table order
        Case("table.check_model_of", "show=\"numbers\": the RESET and Harvey-Collier tests of a straight line for "
                                     "fuel use against weight and horse power in 32 cars",
             "mtcars", "real data", option='show="numbers"',
             ours="""
                 r = sdata.table(data).check_model_of("mpg", using=["wt", "hp"],
                                                      show="numbers").as_pandas().set_index("check")
                 {"RESET": r.loc["RESET test (F)", "value"], "RESET p": r.loc["RESET test (F)", "p-value"],
                  "Harvey-Collier": r.loc["Harvey-Collier test (t)", "value"],
                  "Harvey-Collier p": r.loc["Harvey-Collier test (t)", "p-value"]}
             """,
             parent="""
                 import statsmodels.api as sm
                 from statsmodels.stats import diagnostic as d
                 fit = sm.OLS(data["mpg"].to_numpy(float), sm.add_constant(data[["wt", "hp"]].to_numpy(float))).fit()
                 from scipy import stats
                 reset = d.linear_reset(fit, power=3, use_f=True)
                 k = fit.model.exog.shape[1]  # Harvey-Collier: the t-test of all n - k recursive residuals
                 hc = stats.ttest_1samp(d.recursive_olsresiduals(fit, skip=k)[3][k:], 0)
                 {"RESET": float(reset.fvalue), "RESET p": float(reset.pvalue), "Harvey-Collier": abs(hc.statistic),
                  "Harvey-Collier p": hc.pvalue}
             """, parent_label="statsmodels linear_reset and recursive_olsresiduals",
             r="""
                 m <- lm(mpg ~ wt + hp)
                 a <- lmtest::resettest(m); h <- lmtest::harvtest(m)
                 list(RESET = unname(a$statistic), `RESET p` = a$p.value, `Harvey-Collier` = unname(h$statistic),
                      `Harvey-Collier p` = h$p.value)
             """, r_packages=("lmtest",), r_tolerance=1e-7,
             note="statsmodels and R build the powers of the fitted values for RESET in their own way; they agree "
                  "to about 1e-9. The Harvey-Collier test is R lmtest::harvtest() (without R, statsmodels' recursive "
                  "residuals from row k on with a one-sample t-test, the same test): statsmodels' own "
                  "linear_harvey_collier() takes its t-test from index 3 of the recursive residuals whatever the "
                  "number of model values k, so it agrees only when k = 3."),
        # 2.3 and 2.6: where statsmodels (the parent) and R lmtest differ, and why (an explained difference)
        Case("table.check_model_of", "show=\"numbers\": Rainbow, Goldfeld-Quandt and Harvey-Collier on Brownlee's "
                                     "21 days of a plant oxidising ammonia, where statsmodels and R lmtest differ",
             "stackloss", "real data", option='show="numbers" (Rainbow, Goldfeld-Quandt, Harvey-Collier)',
             ours="""
                 r = sdata.table(data).check_model_of("stack_loss", using=["air_flow", "water_temp", "acid_conc"],
                                                      show="numbers").as_pandas().set_index("check")
                 {"Rainbow": r.loc["Rainbow test (F)", "value"], "Goldfeld-Quandt p": r.loc["Goldfeld-Quandt test (F)", "p-value"],
                  "Harvey-Collier": r.loc["Harvey-Collier test (t)", "value"]}
             """,
             parent="""
                 import statsmodels.api as sm
                 from statsmodels.stats import diagnostic as d
                 y = data["stack_loss"].to_numpy(float)
                 X = sm.add_constant(data[["air_flow", "water_temp", "acid_conc"]].to_numpy(float))
                 fit = sm.OLS(y, X).fit()
                 from scipy import stats
                 f, _, _, store = d.het_goldfeldquandt(y, X, store=True)  # its own p has the two df swapped
                 k = X.shape[1]  # Harvey-Collier: the t-test of all n - k recursive residuals, as harvtest
                 {"Rainbow": d.linear_rainbow(fit)[0], "Goldfeld-Quandt p": stats.f.sf(f, *store.df_fval),
                  "Harvey-Collier": abs(stats.ttest_1samp(d.recursive_olsresiduals(fit, skip=k)[3][k:], 0).statistic)}
             """, parent_label="statsmodels linear_rainbow, het_goldfeldquandt, recursive_olsresiduals",
             r="""
                 m <- lm(stack_loss ~ air_flow + water_temp + acid_conc)
                 n <- length(stack_loss); k <- 4
                 low <- ceiling(0.25 * n)  # statsmodels' 0-based start of the middle half
                 g <- lmtest::gqtest(m)
                 h <- lmtest::harvtest(m)
                 list(Rainbow = unname(lmtest::raintest(m)$statistic),
                      `Rainbow (statsmodels' rules)` = unname(lmtest::raintest(m, center = 0.25 + (low - 0.5) / (n - 1))$statistic),
                      `Goldfeld-Quandt p` = g$p.value,
                      `Goldfeld-Quandt p (statsmodels' rules)` = g$p.value,  # the word gives gqtest's own
                      `Harvey-Collier` = unname(h$statistic),
                      `Harvey-Collier (statsmodels' rules)` = unname(h$statistic))  # the word gives harvtest's own
             """, r_packages=("lmtest",), r_tolerance=1e-7,
             r_explained=(" (statsmodels' rules)",
                          "statsmodels and R lmtest differ in one setting: linear_rainbow starts the middle half "
                          "at row ceil(n / 4) + 1, raintest at the ceiling of the first quartile of 1..n (raintest "
                          "center = 0.25 + (ceil(n / 4) - 0.5) / (n - 1) gives statsmodels' rows). simplydata gives "
                          "statsmodels' number, its parent's."),
             note="The explained difference is statsmodels' own setting; the word keeps statsmodels' number. "
                  "Goldfeld-Quandt: F is statsmodels', and the p-value is F's with the degrees of freedom of its "
                  "store.df_fval, as R gqtest gives it: het_goldfeldquandt() itself takes its p-value with the two "
                  "degrees of freedom the wrong way round, which matters when n is odd. "
                  "The Harvey-Collier test is R harvtest's (without R, statsmodels' recursive residuals from row k on "
                  "with a one-sample t-test): statsmodels' own linear_harvey_collier() takes its t-test from index 3 "
                  "of the recursive residuals whatever the number of model values k (here 4), so it would hold the "
                  "start fit's own residual, about 0, as one more."),
        # 2.8 Newey-West errors
        Case("table.explain", "robust_errors=\"in time order\": the seat-belt law and the drivers killed or seriously "
                              "injured each month, with errors that allow nearby months to be alike",
             "Seatbelts", "real data", option='robust_errors="in time order"',
             ours="""
                 r = sdata.table(data).explain("drivers", using=["law"], robust_errors="in time order",
                                               rows_back=12).as_pandas()
                 {"standard error (intercept)": r["standard error"][0], "standard error (law)": r["standard error"][1]}
             """,
             parent="""
                 import statsmodels.api as sm
                 fit = sm.OLS(data["drivers"].to_numpy(float), sm.add_constant(data["law"].to_numpy(float))).fit(
                     cov_type="HAC", cov_kwds={"maxlags": 12})
                 {"standard error (intercept)": fit.bse[0], "standard error (law)": fit.bse[1]}
             """, parent_label='statsmodels OLS(cov_type="HAC")',
             r="""
                 s <- sqrt(diag(sandwich::NeweyWest(lm(drivers ~ law), lag = 12, prewhite = FALSE, adjust = FALSE)))
                 list(`standard error (intercept)` = unname(s[1]), `standard error (law)` = unname(s[2]))
             """, r_packages=("sandwich",), r_tolerance=1e-9),
        # 2.9 two-way clusters and Newey-West within each group
        Case("table.explain", "robust_errors=[\"Subject\", \"Days\"]: reaction time over 10 days of sleep "
                              "deprivation, with errors clustered by person and by day",
             "sleepstudy (lme4)", "real data", option='robust_errors=["a", "b"]',
             ours="""
                 r = sdata.table(data).explain("Reaction", using=["Days"],
                                               robust_errors=["Subject", "Days"]).as_pandas()
                 {"standard error (intercept)": r["standard error"][0], "standard error (Days)": r["standard error"][1],
                  "p-value (Days)": r["p-value"][1]}
             """,
             parent="""
                 import statsmodels.api as sm
                 groups = np.column_stack([pd.factorize(data["Subject"])[0], pd.factorize(data["Days"])[0]])
                 fit = sm.OLS(data["Reaction"].to_numpy(float), sm.add_constant(data["Days"].to_numpy(float))).fit(
                     cov_type="cluster", cov_kwds={"groups": groups}, use_t=True)
                 {"standard error (intercept)": fit.bse[0], "standard error (Days)": fit.bse[1],
                  "p-value (Days)": fit.pvalues[1]}
             """, parent_label="statsmodels cov_cluster_2groups",
             r="""
                 m <- lm(Reaction ~ Days)
                 v <- sandwich::vcovCL(m, cluster = ~ Subject + Days)
                 s <- sqrt(diag(v))
                 groups <- min(length(unique(Subject)), length(unique(Days)))
                 ct <- lmtest::coeftest(m, vcov. = v, df = groups - 1)
                 list(`standard error (intercept)` = unname(s[1]), `standard error (Days)` = unname(s[2]),
                      `p-value (Days)` = ct[2, 4])
             """, r_packages=("sandwich", "lmtest"), r_tolerance=1e-9,
             note="t-tests with the smaller number of groups - 1 (9 days) as degrees of freedom, as statsmodels gives "
                  "them; R lmtest::coeftest(df = 9)."),
        Case("table.explain", "robust_errors=[\"Subject\", \"in time order\"]: reaction time over 10 days, with "
                              "errors that allow nearby days of the same person to be alike",
             "sleepstudy (lme4)", "real data", option='robust_errors=["a", "in time order"]',
             ours="""
                 r = sdata.table(data).explain("Reaction", using=["Days"], robust_errors=["Subject", "in time order"],
                                               rows_back=2).as_pandas()
                 {"standard error (intercept)": r["standard error"][0], "standard error (Days)": r["standard error"][1]}
             """,
             parent="""
                 import statsmodels.api as sm
                 fit = sm.OLS(data["Reaction"].to_numpy(float), sm.add_constant(data["Days"].to_numpy(float))).fit(
                     cov_type="hac-panel", cov_kwds={"groups": pd.factorize(data["Subject"])[0], "maxlags": 2})
                 {"standard error (intercept)": fit.bse[0], "standard error (Days)": fit.bse[1]}
             """, parent_label='statsmodels OLS(cov_type="hac-panel")',
             note="R sandwich has no estimator with the same weights (vcovPL is the Driscoll-Kraay form); statsmodels "
                  "is the parent."),
        # 2.10 non-nested models
        Case("table.compare_models", "test_method=\"j\": fuel use from weight or from horse power, two models where "
                                     "neither holds the other's columns",
             "mtcars", "real data", option='test_method="j"',
             ours="""
                 r = sdata.table(data).compare_models("mpg", using=["wt"], against=["hp"],
                                                      test_method="j").as_pandas()
                 {"t (hp adds to wt)": r["statistic"][2], "p (hp adds to wt)": r["p-value"][2],
                  "t (wt adds to hp)": r["statistic"][3], "p (wt adds to hp)": r["p-value"][3]}
             """,
             parent="""
                 import statsmodels.api as sm
                 from statsmodels.stats.diagnostic import compare_j
                 y = data["mpg"].to_numpy(float)
                 a = sm.OLS(y, sm.add_constant(data["wt"].to_numpy(float))).fit()
                 b = sm.OLS(y, sm.add_constant(data["hp"].to_numpy(float))).fit()
                 one, two = compare_j(b, a, result_object=True), compare_j(a, b, result_object=True)
                 {"t (hp adds to wt)": one[0], "p (hp adds to wt)": one[1], "t (wt adds to hp)": two[0],
                  "p (wt adds to hp)": two[1]}
             """, parent_label="statsmodels compare_j",
             r="""
                 j <- as.matrix(lmtest::jtest(lm(mpg ~ wt), lm(mpg ~ hp)))
                 list(`t (hp adds to wt)` = j[1, 3], `p (hp adds to wt)` = j[1, 4], `t (wt adds to hp)` = j[2, 3],
                      `p (wt adds to hp)` = j[2, 4])
             """, r_packages=("lmtest",), r_tolerance=1e-8),
        Case("table.compare_models", "test_method=\"cox\" and \"combined model\": fuel use from weight or from horse "
                                     "power",
             "mtcars", "real data", option='test_method="cox"',
             ours="""
                 t = sdata.table(data)
                 c = t.compare_models("mpg", using=["wt"], against=["hp"], test_method="cox").as_pandas()
                 e = t.compare_models("mpg", using=["wt"], against=["hp"], test_method="combined model").as_pandas()
                 {"Cox z (wt right)": c["statistic"][2], "Cox z (hp right)": c["statistic"][3],
                  "combined F (wt)": e["statistic"][2], "combined F (hp)": e["statistic"][3]}
             """,
             parent="""
                 import statsmodels.api as sm
                 from statsmodels.stats.diagnostic import compare_cox, compare_encompassing
                 y = data["mpg"].to_numpy(float)
                 a = sm.OLS(y, sm.add_constant(data["wt"].to_numpy(float))).fit()
                 b = sm.OLS(y, sm.add_constant(data["hp"].to_numpy(float))).fit()
                 e = compare_encompassing(a, b)
                 {"Cox z (wt right)": compare_cox(a, b, result_object=True)[0],
                  "Cox z (hp right)": compare_cox(b, a, result_object=True)[0],
                  "combined F (wt)": e.iloc[0, 0], "combined F (hp)": e.iloc[1, 0]}
             """, parent_label="statsmodels compare_cox and compare_encompassing",
             r="""
                 c <- as.matrix(lmtest::coxtest(lm(mpg ~ wt), lm(mpg ~ hp)))
                 e <- as.matrix(lmtest::encomptest(lm(mpg ~ wt), lm(mpg ~ hp)))
                 list(`Cox z (wt right)` = c[1, 3], `Cox z (hp right)` = c[2, 3], `combined F (wt)` = e[1, 3],
                      `combined F (hp)` = e[2, 3])
             """, r_packages=("lmtest",), r_tolerance=1e-8),
    ]


def add_to(namespace) -> None:
    """Add the statsmodels batch 2 cases to cases.py."""
    namespace["CASES"].extend(_cases(namespace["Case"]))
