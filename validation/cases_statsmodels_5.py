"""The reliability study for statsmodels batch 5 (approved by Manish 2026-12-03): robust, multivariate and kernel
methods. Each case runs the word on real data and compares it with statsmodels called directly and, where an R package
simplydata uses has the same method, with R (MASS, psych, stats). The checks against R robustbase, which simplydata
does not use, are in tests/test_statsmodels_batch5.py, where it is installed.

cases.py loads this file and calls add_to(), which adds the cases below to its own CASES. The datasets (iris, mtcars,
stackloss and Lake Huron) are already in the study.
"""

from __future__ import annotations

ROBUSTBASE_NOTE = ("R robustbase is not an R package simplydata uses; its check stays in "
                   "tests/test_statsmodels_batch5.py, where it is installed.")


def _cases(Case):
    return [
        # 5.1 robust covariance
        Case("table.find_correlation_between", "giving_outliers_less_weight=True: the robust covariance (minimum "
                                               "covariance determinant) of the sepal and petal lengths of the irises",
             "iris", "real data", option="giving_outliers_less_weight=",
             ours="""
                 r = sdata.table(data).find_correlation_between("Sepal.Length", "Sepal.Width", "Petal.Length",
                                                                show="covariance", giving_outliers_less_weight=True)
                 r = r.as_pandas().set_index("column")
                 {"sepal length": r.loc["Sepal.Length", "Sepal.Length"],
                  "sepal length and width": r.loc["Sepal.Length", "Sepal.Width"],
                  "petal length": r.loc["Petal.Length", "Petal.Length"]}
             """,
             parent="""
                 from statsmodels.robust.covariance import CovDetMCD
                 c = CovDetMCD(data[["Sepal.Length", "Sepal.Width", "Petal.Length"]].to_numpy(float)).fit(None).cov
                 {"sepal length": c[0, 0], "sepal length and width": c[0, 1], "petal length": c[2, 2]}
             """, parent_label="statsmodels CovDetMCD",
             note="R robustbase::covMcd(nsamp = \"deterministic\") gives the same shape, its size scaled by another "
                  "correction for the rows left out; " + ROBUSTBASE_NOTE),
        Case("table.find_correlation_between", "giving_outliers_less_weight=\"MM\": the MM-estimate of the covariance "
                                               "of the sepal and petal lengths of the irises",
             "iris", "real data", option='giving_outliers_less_weight="MM"',
             ours="""
                 r = sdata.table(data).find_correlation_between("Sepal.Length", "Sepal.Width", "Petal.Length",
                                                                show="covariance", giving_outliers_less_weight="MM")
                 r = r.as_pandas().set_index("column")
                 {"sepal length": r.loc["Sepal.Length", "Sepal.Length"],
                  "sepal and petal length": r.loc["Sepal.Length", "Petal.Length"]}
             """,
             parent="""
                 import warnings
                 from statsmodels.robust.covariance import CovDetMM
                 with warnings.catch_warnings():
                     warnings.simplefilter("ignore")
                     c = CovDetMM(data[["Sepal.Length", "Sepal.Width", "Petal.Length"]].to_numpy(float)).fit().cov
                 {"sepal length": c[0, 0], "sepal and petal length": c[0, 2]}
             """, parent_label="statsmodels CovDetMM",
             note="R rrcov::CovMMest is not an R package simplydata uses."),
        # 5.2 S and MM regression, Huber's scale
        Case("table.explain", "giving_outliers_less_weight=\"MM\": miles per gallon from weight and horsepower, the "
                              "MM-estimator", "mtcars", "real data", option='giving_outliers_less_weight="MM"',
             ours="""
                 r = sdata.table(data).explain("mpg", using=["wt", "hp"],
                                               giving_outliers_less_weight="MM").as_pandas().set_index("term")
                 {"wt": r.loc["wt", "estimate"], "hp": r.loc["hp", "estimate"], "wt SE": r.loc["wt", "standard error"]}
             """,
             parent="""
                 import warnings
                 import statsmodels.api as sm
                 from statsmodels.robust import RLMDetSMM
                 with warnings.catch_warnings():
                     warnings.simplefilter("ignore")
                     f = RLMDetSMM(data["mpg"].to_numpy(float),
                                   sm.add_constant(data[["wt", "hp"]].to_numpy(float))).fit()
                 {"wt": f.params[1], "hp": f.params[2], "wt SE": f.bse[1]}
             """, parent_label="statsmodels RLMDetSMM",
             note="R robustbase::lmrob() starts from random subsets, statsmodels from deterministic ones (the effects "
                  "agree to about 3 digits); " + ROBUSTBASE_NOTE),
        Case("table.explain", "giving_outliers_less_weight=\"S\": stack loss from air flow and water temperature, the "
                              "S-estimator", "stackloss", "real data", option='giving_outliers_less_weight="S"',
             ours="""
                 r = sdata.table(data).explain("stack_loss", using=["air_flow", "water_temp"],
                                               giving_outliers_less_weight="S").as_pandas().set_index("term")
                 {"air flow": r.loc["air_flow", "estimate"], "water temperature": r.loc["water_temp", "estimate"]}
             """,
             parent="""
                 import warnings
                 import statsmodels.api as sm
                 from statsmodels.robust import RLMDetS
                 y, X = data["stack_loss"].to_numpy(float), sm.add_constant(data[["air_flow", "water_temp"]].to_numpy(float))
                 with warnings.catch_warnings():
                     warnings.simplefilter("ignore")
                     f = RLMDetS(y, X).fit(h=max(len(y) // 2 + 1, X.shape[1] + 1))
                 {"air flow": f.params[1], "water temperature": f.params[2]}
             """, parent_label="statsmodels RLMDetS",
             note="The subset size h is the one statsmodels RLMDetSMM uses by default, max(n // 2 + 1, columns + 1). "
                  + ROBUSTBASE_NOTE),
        Case("table.find_summary_of", "show=[\"huber scale\"]: Huber's proposal 2 scale of miles per gallon", "mtcars",
             "real data", option='show="huber scale"',
             ours="""
                 r = sdata.table(data).find_summary_of("mpg", show=["huber scale"]).as_pandas()
                 {"huber scale": r.loc[0, "huber scale"]}
             """,
             parent="""
                 import statsmodels.api as sm
                 {"huber scale": float(sm.robust.scale.huber(data["mpg"].to_numpy(float))[1])}
             """, parent_label="statsmodels robust.scale.huber",
             r="""
                 list(`huber scale` = MASS::hubers(mpg)$s)
             """, r_packages=("MASS",), r_tolerance=1e-5,
             note="statsmodels stops when a step changes the scale by less than 1e-8, R hubers() at tol = 1e-6 of the "
                  "scale; they agree to those stopping rules."),
        # 5.3 kernel densities of several columns
        Case("table.fit_distribution_to", "a list of columns: the kernel density of sepal length and width together",
             "iris", "real data", option="a list of columns",
             ours="""
                 d = sdata.table(data).fit_distribution_to(["Sepal.Length", "Sepal.Width"], "kernel density")
                 {"density at 5.8, 3": d.find_density_at({"Sepal.Length": 5.8, "Sepal.Width": 3.0}),
                  "chance at most 5.8 and 3": d.find_chance_that_value(is_at_most={"Sepal.Length": 5.8,
                                                                                   "Sepal.Width": 3.0})}
             """,
             parent="""
                 import numpy as np
                 from statsmodels.nonparametric.kernel_density import KDEMultivariate
                 import warnings
                 with warnings.catch_warnings():
                     warnings.simplefilter("ignore")
                     k = KDEMultivariate(data[["Sepal.Length", "Sepal.Width"]].to_numpy(float), var_type="cc",
                                         bw="normal_reference")
                 at = np.array([[5.8, 3.0]])
                 {"density at 5.8, 3": np.ravel(k.pdf(at))[0], "chance at most 5.8 and 3": np.ravel(k.cdf(at))[0]}
             """, parent_label="statsmodels KDEMultivariate",
             note="R ks and np, which do the same job, are not R packages simplydata uses."),
        Case("table.fit_distribution_to", "given=: the density of petal length for a sepal length of 6", "iris",
             "real data", option="given=",
             ours="""
                 d = sdata.table(data).fit_distribution_to("Petal.Length", "kernel density", given="Sepal.Length")
                 {"density at 4.5 given 6": d.find_density_at({"Petal.Length": 4.5, "Sepal.Length": 6.0})}
             """,
             parent="""
                 import numpy as np
                 import warnings
                 from statsmodels.nonparametric.kernel_density import KDEMultivariateConditional
                 with warnings.catch_warnings():
                     warnings.simplefilter("ignore")
                     k = KDEMultivariateConditional(endog=data[["Petal.Length"]].to_numpy(float),
                                                    exog=data[["Sepal.Length"]].to_numpy(float), dep_type="c",
                                                    indep_type="c", bw="normal_reference")
                 {"density at 4.5 given 6": np.ravel(k.pdf(np.array([[4.5]]), np.array([[6.0]])))[0]}
             """, parent_label="statsmodels KDEMultivariateConditional",
             note="The bandwidths by the normal-reference rule, the default of statsmodels KDEMultivariate (the "
                  "conditional class has no default). R np::npcdens is not an R package simplydata uses."),
        # 5.4 the gamma kernel
        Case("table.fit_distribution_to", "window_shape=\"gamma\": the kernel density of miles per gallon with the "
                                          "gamma kernel", "mtcars", "real data", option='window_shape="gamma"',
             ours="""
                 d = sdata.table(data).fit_distribution_to("mpg", "kernel density", window_shape="gamma",
                                                           smoothness=2)
                 {"density at 20": d.find_density_at(20), "chance at most 20": d.find_chance_that_value(is_at_most=20)}
             """,
             parent="""
                 import numpy as np
                 from statsmodels.nonparametric.kernels_asymmetric import cdf_kernel_asym, pdf_kernel_asym
                 x = data["mpg"].to_numpy(float)
                 {"density at 20": np.ravel(pdf_kernel_asym(np.array([20.0]), x, 2.0, "gamma"))[0],
                  "chance at most 20": np.ravel(cdf_kernel_asym(np.array([20.0]), x, 2.0, "gamma"))[0]}
             """, parent_label="statsmodels pdf_kernel_asym, cdf_kernel_asym",
             note="Chen's gamma kernel has no R function in an R package simplydata uses."),
        # 5.5 kernel regression
        Case("table.add_smoothed_column", "test_method=\"kernel\": the level of Lake Huron smoothed over the years by "
                                          "kernel regression", "Lake Huron", "real data", option='test_method="kernel"',
             ours="""
                 t = sdata.table(data)
                 t.add_smoothed_column("smooth", from_column="level", test_method="kernel", sorted_by="year")
                 s = t.as_pandas()["smooth"]
                 {"first year": s.iloc[0], "year 50": s.iloc[49], "last year": s.iloc[-1]}
             """,
             parent="""
                 import numpy as np
                 import warnings
                 from statsmodels.nonparametric.kernel_regression import KernelReg
                 y, x = data["level"].to_numpy(float), data["year"].to_numpy(float)
                 with warnings.catch_warnings():
                     warnings.simplefilter("ignore")
                     m = KernelReg(y, x, var_type="c")
                     f = m.fit(data_predict=x)[0]
                 {"first year": f[0], "year 50": f[49], "last year": f[-1]}
             """, parent_label="statsmodels KernelReg", parent_tolerance=1e-8,
             note="Local linear with the bandwidth by least-squares cross-validation (statsmodels' defaults); the "
                  "cross-validation search stops at its own tolerance. R np::npreg is not an R package simplydata "
                  "uses."),
        # 5.6 tests on one covariance matrix
        Case("table.compare_spreads_of", "against=\"no links\": are the sepal and petal measurements of the irises "
                                         "unlinked?", "iris", "real data", option='against="no links"',
             ours="""
                 r = sdata.table(data).compare_spreads_of(["Sepal.Length", "Sepal.Width", "Petal.Length"],
                                                          against="no links").as_pandas()
                 {"chi-square": r.loc[0, "statistic"], "df": r.loc[0, "degrees of freedom 1"]}
             """,
             parent="""
                 import numpy as np
                 from statsmodels.stats.multivariate import test_cov_diagonal
                 z = data[["Sepal.Length", "Sepal.Width", "Petal.Length"]].to_numpy(float)
                 t = test_cov_diagonal(np.cov(z, rowvar=False, ddof=1), len(z))
                 {"chi-square": t.statistic, "df": t.df}
             """, parent_label="statsmodels test_cov_diagonal",
             r="""
                 t <- psych::cortest.bartlett(cor(cbind(Sepal.Length, Sepal.Width, Petal.Length)),
                                              n = length(Sepal.Length))
                 list(`chi-square` = t$chisq, df = t$df)
             """, r_packages=("psych",),
             note="Bartlett's test of sphericity of the correlation matrix: the same test."),
        Case("table.compare_spreads_of", "against=\"same spread and no links\": a spherical covariance matrix of the "
                                         "sepal and petal measurements", "iris", "real data",
             option='against="same spread and no links"',
             ours="""
                 r = sdata.table(data).compare_spreads_of(["Sepal.Length", "Sepal.Width", "Petal.Length"],
                                                          against="same spread and no links").as_pandas()
                 {"chi-square": r.loc[0, "statistic"]}
             """,
             parent="""
                 import numpy as np
                 from statsmodels.stats.multivariate import test_cov_spherical
                 z = data[["Sepal.Length", "Sepal.Width", "Petal.Length"]].to_numpy(float)
                 {"chi-square": test_cov_spherical(np.cov(z, rowvar=False, ddof=1), len(z)).statistic}
             """, parent_label="statsmodels test_cov_spherical",
             r="""
                 z <- cbind(Sepal.Length, Sepal.Width, Petal.Length)
                 w <- mauchly.test(lm(z ~ 1), X = ~0)$statistic
                 n <- nrow(z); p <- 3
                 list(`chi-square` = unname(-(n - 1 - (2 * p^2 + p + 2) / (6 * p)) * log(w)))
             """,
             note="R mauchly.test() gives Mauchly's W; the R side turns it into the chi-square statistic with the "
                  "Bartlett factor. R's p-value adds Box's second-order term, so the p-values are not compared."),
        Case("table.compare_spreads_of", "against= blocks: no links between the sepal and the petal measurements",
             "iris", "real data", option="against= a list of lists",
             ours="""
                 r = sdata.table(data).compare_spreads_of(
                     ["Sepal.Length", "Sepal.Width", "Petal.Length", "Petal.Width"],
                     against=[["Sepal.Length", "Sepal.Width"], ["Petal.Length", "Petal.Width"]]).as_pandas()
                 {"chi-square": r.loc[0, "statistic"], "p-value": r.loc[0, "p-value"]}
             """,
             parent="""
                 import numpy as np
                 from statsmodels.stats.multivariate import test_cov_blockdiagonal
                 z = data[["Sepal.Length", "Sepal.Width", "Petal.Length", "Petal.Width"]].to_numpy(float)
                 t = test_cov_blockdiagonal(np.cov(z, rowvar=False, ddof=1), len(z), [2, 2])
                 {"chi-square": t.statistic, "p-value": t.pvalue}
             """, parent_label="statsmodels test_cov_blockdiagonal",
             note="No R function in an R package simplydata uses."),
        # 5.6 intervals of several averages
        Case("table.compare_average_to", "a list of columns: the interval of each average with Hotelling's test, "
                                         "sepal length and width", "iris", "real data", option="a list of columns",
             ours="""
                 r = sdata.table(data).compare_average_to(["Sepal.Length", "Sepal.Width"], [6, 3]).as_pandas()
                 {"sepal length low": r.loc[0, "average of Sepal.Length 95 % CI low"],
                  "sepal length high": r.loc[0, "average of Sepal.Length 95 % CI high"],
                  "sepal width low": r.loc[0, "average of Sepal.Width 95 % CI low"]}
             """,
             parent="""
                 from statsmodels.stats.multivariate import confint_mvmean
                 low, high, _ = confint_mvmean(data[["Sepal.Length", "Sepal.Width"]].to_numpy(float))
                 {"sepal length low": low[0], "sepal length high": high[0], "sepal width low": low[1]}
             """, parent_label="statsmodels confint_mvmean",
             r="""
                 a <- t.test(Sepal.Length)$conf.int
                 b <- t.test(Sepal.Width)$conf.int
                 list(`sepal length low` = a[1], `sepal length high` = a[2], `sepal width low` = b[1])
             """,
             note="Each average's interval on its own (Johnson and Wichern (5-21)), the t-interval of R t.test()."),
    ]


def add_to(namespace) -> None:
    """Add the statsmodels batch 5 cases to cases.py."""
    namespace["CASES"].extend(_cases(namespace["Case"]))
