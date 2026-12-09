"""The reliability study for statsmodels batch 1 (approved by Manish 2026-12-03): the one-job tasks that gained a word,
an option or a value. Each case runs the word on real data and compares it with the parent package called directly
(statsmodels, or R forecast for the Diebold-Mariano test) and, where R has the same method, with R.

cases.py loads this file and calls add_to(), which adds the dataset and cases below to its own DATASETS and CASES and
teaches load() the dataset read from R (LifeCycleSavings, from R's datasets package).
"""

from __future__ import annotations

import textwrap

import numpy as np
import pandas as pd

R_DATA_SM1 = {
    "LifeCycleSavings (R datasets)": ((), "d <- datasets::LifeCycleSavings; list(sr = d$sr, pop15 = d$pop15, "
                                          "pop75 = d$pop75, dpi = d$dpi, ddpi = d$ddpi)"),
    "InsectSprays (R datasets)": ((), "d <- datasets::InsectSprays; list(count = d$count)"),
    # statsmodels finishing (2026-12-03): values below a detection limit, for find_likely_values_below_limit_of
    "EPA manganese (EnvStats)": (("EnvStats",), "d <- EnvStats::EPA.09.Ex.15.1.manganese.df; "
                                                "list(manganese = d$Manganese.ppb, censored = as.numeric(d$Censored))"),
}
SMOKERS = """
    rows = [{"group": str(g), "smoker": "yes"} for g, s in zip(data["group"], data["smokers"]) for _ in range(s)]
    rows += [{"group": str(g), "smoker": "no"} for g, s, n in zip(data["group"], data["smokers"], data["patients"])
             for _ in range(n - s)]
"""


def _join(*parts) -> str:
    """Pieces of case code, each dedented, as one block."""
    return "\n".join(textwrap.dedent(part).strip("\n") for part in parts)


def _datasets(Dataset):
    return [
        Dataset("LifeCycleSavings (R datasets)", "",
                "savings ratio, population under 15 and over 75, income and its growth in 50 countries, 1960-1970",
                "Belsley, D. A., Kuh, E. & Welsch, R. E. (1980). Regression Diagnostics. Wiley; the data of R's "
                "cancor() help example (datasets::LifeCycleSavings).",
                "Published 1980 (facts); R's datasets copy is GPL-2 | GPL-3. Not stored here: read from R.",
                "https://stat.ethz.ch/R-manual/R-devel/library/datasets/html/LifeCycleSavings.html"),
        Dataset("InsectSprays (R datasets)", "",
                "the counts of insects in 72 agricultural experimental units treated with six insecticides",
                "Beall, G. (1942). The transformation of data from entomological field experiments. Biometrika 32, "
                "243-262; R's datasets::InsectSprays.",
                "Published 1942 (facts); R's datasets copy is GPL-2 | GPL-3. Not stored here: read from R.",
                "https://stat.ethz.ch/R-manual/R-devel/library/datasets/html/InsectSprays.html"),
        Dataset("EPA manganese (EnvStats)", "",
                "manganese (ppb) in 25 groundwater samples from five wells, 5 of them below the detection limit (the "
                "limit given as the value)",
                "USEPA (2009). Statistical Analysis of Groundwater Monitoring Data at RCRA Facilities, Unified "
                "Guidance, EPA 530/R-09-007, Example 15-1; shipped with the R package EnvStats (Millard 2013, "
                "EnvStats: An R Package for Environmental Statistics, Springer) as EPA.09.Ex.15.1.manganese.df.",
                "Published by the US EPA (a US government work); EnvStats' copy is GPL (>= 3). Not stored here: read "
                "from EnvStats, so it needs R.",
                "https://cran.r-project.org/package=EnvStats"),
    ]


def _cases(Case):
    return [
        # 1.4 Anderson-Darling for the normal shape
        Case("table.compare_shape_to", "Anderson-Darling test of a bell shape: Michelson's 100 speed-of-light "
                                       "measurements", "NIST Michelso", "real data",
             option='test_method="anderson-darling"',
             ours="""
                 r = sdata.table(data).compare_shape_to("y", "normal", test_method="anderson-darling").as_pandas()
                 {"A2": r["statistic"][0], "p-value": r["p-value"][0]}
             """,
             parent="""
                 from statsmodels.stats.diagnostic import normal_ad
                 a, p = normal_ad(data["y"].to_numpy(float))
                 {"A2": a, "p-value": p}
             """, parent_label="statsmodels normal_ad",
             r="""
                 t <- nortest::ad.test(y)
                 list(A2 = unname(t$statistic), `p-value` = t$p.value)
             """, r_packages=("nortest",), r_tolerance=1e-9),
        # 1.3 two-stage false discovery rate
        Case("table.add_adjusted_p_value_column", "the two-stage false discovery rate of 3170 gene p-values",
             "hedenfalk (qvalue)", "real data", option='test_method="two-stage"',
             ours="""
                 r = sdata.table(data).add_adjusted_p_value_column("q", from_column="p",
                                                                   test_method="two-stage").as_pandas()["q"]
                 {"smallest": r.min(), "median": r.median(), "below 0.05": float((r < 0.05).sum())}
             """,
             parent="""
                 from statsmodels.stats.multitest import fdrcorrection_twostage
                 q = pd.Series(fdrcorrection_twostage(data["p"].to_numpy(float), alpha=0.05, method="bky")[1])
                 {"smallest": q.min(), "median": q.median(), "below 0.05": float((q < 0.05).sum())}
             """, parent_label="statsmodels fdrcorrection_twostage(method=\"bky\")",
             note="Benjamini, Krieger & Yekutieli (2006); R p.adjust() has no two-stage method, so statsmodels is "
                  "the reference."),
        # 1.8 normal-scores and quadrant correlation
        Case("table.find_correlation_between", "normal-scores and quadrant correlation of sepal and petal length",
             "iris", "real data", option='test_method="normal scores"',
             ours="""
                 t = sdata.table(data)
                 {"normal scores": t.find_correlation_between("Sepal.Length", "Petal.Length",
                                                              test_method="normal scores"),
                  "signs around median": t.find_correlation_between("Sepal.Length", "Petal.Length",
                                                                    test_method="signs around median")}
             """,
             parent="""
                 from statsmodels.stats.covariance import corr_normal_scores, corr_quadrant
                 x = data[["Sepal.Length", "Petal.Length"]].to_numpy(float)
                 {"normal scores": corr_normal_scores(x)[0, 1], "signs around median": corr_quadrant(x)[0, 1]}
             """, parent_label="statsmodels corr_normal_scores, corr_quadrant",
             r="""
                 n <- length(Sepal.Length)
                 list(`normal scores` = cor(qnorm(rank(Sepal.Length) / (n + 1)), qnorm(rank(Petal.Length) / (n + 1))),
                      `signs around median` = mean(sign(Sepal.Length - median(Sepal.Length)) *
                                                   sign(Petal.Length - median(Petal.Length))))
             """, r_tolerance=1e-12,
             note="R has no function for either measure; the R side writes out their definitions (van der Waerden "
                  "scores of the mid-ranks; the mean product of the signs around the medians)."),
        # 1.9 lag columns
        Case("table.add_previous_value_column", "rows_back=[1, 2, 3]: Lake Huron's level 1, 2 and 3 years before",
             "Lake Huron", "real data", option="rows_back=",
             ours="""
                 r = sdata.table(data).add_previous_value_column("back", from_column="level", rows_back=[1, 2, 3],
                                                                 sorted_by="year").as_pandas()
                 {f"sum of back_{k}": r[f"back_{k}"].sum() for k in (1, 2, 3)}
             """,
             parent="""
                 from statsmodels.tsa.tsatools import lagmat
                 lags = lagmat(data.sort_values("year")["level"].to_numpy(float), maxlag=3, trim="forward",
                               original="ex")
                 {f"sum of back_{k}": lags[:, k - 1].sum() for k in (1, 2, 3)}
             """, parent_label="statsmodels lagmat",
             r="""
                 x <- level[order(year)]
                 b <- function(k) sum(head(x, -k))
                 list(`sum of back_1` = b(1), `sum of back_2` = b(2), `sum of back_3` = b(3))
             """, r_tolerance=1e-12),
        # 1.5 two-sample runs test
        Case("table.compare_shapes_of", "the Wald-Wolfowitz runs test of fuel use in cars with and without "
                                        "automatic gears", "mtcars", "real data", option='test_method="runs"',
             ours="""
                 r = sdata.table(data).compare_shapes_of("mpg", for_each_group_in="am", test_method="runs").as_pandas()
                 {"z": r["statistic"][0], "p-value": r["p-value"][0]}
             """,
             parent="""
                 import contextlib, io
                 from statsmodels.sandbox.stats.runs import runstest_2samp
                 with contextlib.redirect_stdout(io.StringIO()):
                     z, p = runstest_2samp(data.loc[data["am"] == 0, "mpg"].to_numpy(float),
                                           data.loc[data["am"] == 1, "mpg"].to_numpy(float))
                 {"z": z, "p-value": p}
             """, parent_label="statsmodels runstest_2samp",
             note="mpg has tied values, which statsmodels breaks both ways (keeping the larger p-value); R "
                  "DescTools::RunsTest() gives no reliable p-value with ties, so statsmodels is the reference."),
        # 1.11 each percent against a control group
        Case("table.compare_each_pair_of", "against=: smokers in three groups of lung-cancer patients against the "
                                           "first", "smokers (Fleiss)", "real data",
             option='based_on="percents" against=',
             ours=_join(SMOKERS, """
                 t = sdata.table(pd.DataFrame(rows))
                 first = str(data["group"][0])
                 r = t.compare_each_pair_of("smoker", for_each_group_in="group", based_on="percents", value="yes",
                                            against=first).as_pandas()
                 {**{f"p-value {g}": p for g, p in zip(r["group 2"], r["p-value"])},
                  **{f"Holm {g}": p for g, p in zip(r["group 2"], r["p-value (Holm)"])}}
             """),
             parent="""
                 from statsmodels.stats.proportion import proportions_chisquare_pairscontrol
                 names = [str(g) for g in data["group"]]
                 order = [0] + sorted(range(1, len(names)), key=lambda i: names[i])
                 found = proportions_chisquare_pairscontrol(data["smokers"].to_numpy()[order],
                                                            data["patients"].to_numpy()[order], multitest_method="holm")
                 {**{f"p-value {names[i]}": p for i, p in zip(order[1:], found.pvals_raw)},
                  **{f"Holm {names[i]}": p for i, p in zip(order[1:], found.pval_corrected())}}
             """, parent_label="statsmodels proportions_chisquare_pairscontrol",
             r="""
                 g <- as.character(group)
                 o <- c(1, setdiff(order(g), 1))
                 p <- sapply(o[-1], function(k) prop.test(smokers[c(1, k)], patients[c(1, k)], correct = FALSE)$p.value)
                 h <- p.adjust(p, "holm")
                 out <- c(as.list(setNames(p, paste("p-value", g[o[-1]]))), as.list(setNames(h, paste("Holm", g[o[-1]]))))
                 out
             """, r_tolerance=1e-9),
        # 1.14 cointegration
        Case("table.check_steady_over_time", "do front-seat and rear-seat casualties wander together? (UK road "
                                             "casualties, 1969-1984)", "Seatbelts", "real data",
             option="a list of columns",
             ours="""
                 r = sdata.table(data).check_steady_over_time(["front", "rear"], sorted_by="month").as_pandas()
                 {"statistic": r["statistic"][0], "p-value": r["p-value"][0]}
             """,
             parent="""
                 from statsmodels.tsa.stattools import coint
                 d = data.sort_values("month")
                 s, p, _ = coint(d["front"].to_numpy(float), d[["rear"]].to_numpy(float))
                 {"statistic": s, "p-value": p}
             """, parent_label="statsmodels coint",
             note="R has the Engle-Granger test only in packages simplydata does not use; statsmodels is the parent "
                  "(owner's judgement J4)."),
        # 1.12 canonical correlation
        Case("table.find_correlation_between", "two lists: canonical correlation of the population and the economic "
                                               "columns of LifeCycleSavings (R's cancor() example)",
             "LifeCycleSavings (R datasets)", "real data", option="two lists",
             ours="""
                 r = sdata.table(data).find_correlation_between(["pop15", "pop75"], ["sr", "dpi", "ddpi"]).as_pandas()
                 {"first": r["correlation"][0], "second": r["correlation"][1], "first p-value": r["p-value"][0]}
             """,
             parent="""
                 from statsmodels.multivariate.cancorr import CanCorr
                 s = CanCorr(data[["pop15", "pop75"]].to_numpy(float), data[["sr", "dpi", "ddpi"]].to_numpy(float)
                             ).corr_test().stats
                 {"first": float(s["Canonical Correlation"].iloc[0]), "second": float(s["Canonical Correlation"].iloc[1]),
                  "first p-value": float(s["Pr > F"].iloc[0])}
             """, parent_label="statsmodels CanCorr",
             r="""
                 r <- cancor(cbind(pop15, pop75), cbind(sr, dpi, ddpi))$cor
                 list(first = r[1], second = r[2])
             """, r_tolerance=1e-9),
        # 1.13 multivariate linear model
        Case("table.explain", "sepal and petal length explained together by sepal width and species (Pillai's trace)",
             "iris", "real data", option="a list of columns",
             ours="""
                 r = sdata.table(data).explain(["Sepal.Length", "Petal.Length"],
                                               using=["Sepal.Width", "Species"]).as_pandas().set_index("term")
                 {"Pillai Sepal.Width": r.loc["Sepal.Width (whole column)", "statistic"],
                  "Pillai Species": r.loc["Species (whole column)", "statistic"],
                  "p-value Sepal.Width": r.loc["Sepal.Width (whole column)", "p-value"]}
             """,
             parent="""
                 from statsmodels.multivariate.multivariate_ols import MultivariateLS
                 d = data.rename(columns={"Sepal.Length": "sl", "Petal.Length": "pl", "Sepal.Width": "sw"})
                 t = MultivariateLS.from_formula("sl + pl ~ sw + Species", data=d).fit().mv_test().results
                 {"Pillai Sepal.Width": float(t["sw"]["stat"].loc["Pillai's trace", "Value"]),
                  "Pillai Species": float(t["Species"]["stat"].loc["Pillai's trace", "Value"]),
                  "p-value Sepal.Width": float(t["sw"]["stat"].loc["Pillai's trace", "Pr > F"])}
             """, parent_label="statsmodels MultivariateLS mv_test", parent_tolerance=1e-8,
             r="""
                 m <- lm(cbind(Sepal.Length, Petal.Length) ~ Sepal.Width + Species)
                 a1 <- anova(m, update(m, . ~ . - Sepal.Width), test = "Pillai")
                 a2 <- anova(m, update(m, . ~ . - Species), test = "Pillai")
                 list(`Pillai Sepal.Width` = a1$Pillai[2], `Pillai Species` = a2$Pillai[2],
                      `p-value Sepal.Width` = a1$`Pr(>F)`[2])
             """, r_tolerance=1e-7),
        # 1.2 Oaxaca-Blinder
        Case("table.explain", "split_gap_between=: the gap in fuel use between manual and automatic cars, explained by "
                              "weight and horsepower", "mtcars", "real data", option="split_gap_between=",
             ours="""
                 r = sdata.table(data).explain("mpg", using=["wt", "hp"], split_gap_between="am").as_pandas()
                 dict(zip(r["term"], r["estimate"]))
             """,
             parent="""
                 from statsmodels.stats.oaxaca import OaxacaBlinder
                 u, e, g = OaxacaBlinder(data["mpg"].to_numpy(float), data[["am", "wt", "hp"]].astype(float), "am",
                                         hasconst=False).two_fold().params
                 {"gap": g, "explained part": e, "part not explained": u}
             """, parent_label="statsmodels OaxacaBlinder two_fold",
             note="R has the decomposition only in the oaxaca package, which simplydata does not use."),
        # 1.10 Diebold-Mariano
        Case("table.compare_forecasts_for", "the Diebold-Mariano test of two methods on 1960's air passengers",
             "AirPassengers", "real data", option="two methods",
             ours="""
                 r = sdata.table(data).compare_forecasts_for("passengers",  # the rows are in month order
                                                             test_method=["average", "last value"]).as_pandas()
                 row = r[r["method"].str.contains("Diebold-Mariano")].iloc[0]
                 {"DM": row["statistic"], "p-value": row["p-value"]}
             """,
             r="""
                 y <- passengers
                 y1 <- ts(y[1:(length(y) - 12)]); h <- y[(length(y) - 11):length(y)]
                 e1 <- h - forecast::meanf(y1, 12)$mean; e2 <- h - forecast::naive(y1, 12)$mean
                 d <- forecast::dm.test(e1, e2)
                 list(DM = unname(d$statistic), `p-value` = d$p.value)
             """, r_packages=("forecast",), r_tolerance=1e-9, ours_r=("forecast",),
             note="R forecast::dm.test() is the parent (owner's judgement J3); statsmodels diebold_mariano_test is "
                  "the same test."),
        # 1.6 cyclic curve (owner decision 2026-12-03)
        Case("table.explain", "repeats_every=: drivers killed each month on UK roads, a curve over the month of the "
                              "year whose December joins its January", "Seatbelts", "real data",
             option="repeats_every=", ours_r=("mgcv",),
             ours="""
                 r = sdata.table(data).explain("DriversKilled", using=["month_of_year"], curve_for="month_of_year",
                                               repeats_every=12).as_pandas().set_index("term")
                 {"intercept": r.loc["(intercept)", "estimate"],
                  "edf": r.loc["s(month_of_year)", "effective degrees of freedom"],
                  "F": r.loc["s(month_of_year)", "statistic"]}
             """,
             r="""
                 m <- mgcv::gam(DriversKilled ~ s(month_of_year, bs = "cc"), knots = list(month_of_year = c(0.5, 12.5)),
                                method = "REML")
                 s <- summary(m)
                 list(intercept = s$p.table[1, 1], edf = s$s.table[1, 1], F = s$s.table[1, 3])
             """, r_packages=("mgcv",), r_tolerance=1e-8,
             note="mgcv documents knots = list(x = c(0.5, 12.5)) for months 1 to 12; the word sets those ends itself."),
        # 1.7 counts against a fitted distribution (owner decision 2026-12-03)
        Case("table.compare_counts_to", "expected=a fitted Poisson: the counts of insects in 72 units",
             "InsectSprays (R datasets)", "real data", option="expected=a fitted distribution",
             ours="""
                 t = sdata.table(data)
                 fit = t.fit_distribution_to("count", "poisson")
                 r = t.compare_counts_to("count", expected=fit).as_pandas()
                 {"chi-square": r["statistic"][0], "df": r["degrees of freedom"][0], "p-value": r["p-value"][0]}
             """,
             parent="""
                 from scipy import stats
                 x = data["count"].to_numpy(float)
                 cells, observed = np.unique(x, return_counts=True)
                 ends = np.concatenate([[0.0], stats.poisson.cdf(cells[:-1], x.mean()), [1.0]])
                 c = stats.chisquare(observed, len(x) * np.diff(ends), ddof=1)
                 {"chi-square": c.statistic, "df": float(len(cells) - 2), "p-value": c.pvalue}
             """, parent_label="SciPy chisquare(ddof=1)",
             note="R fitdistrplus::gofstat(chisqbreaks =) gives the same numbers (tests/test_statsmodels_batch1.py, "
                  "where fitdistrplus is installed); it is not one of the R packages simplydata uses."),
        # 1.1 values below a detection limit (regression on order statistics)
        Case("table.find_likely_values_below_limit_of", "the likely values of the 5 manganese samples below the "
                                                        "detection limit, by regression on order statistics",
             "EPA manganese (EnvStats)", "real data",
             ours="""
                 t = sdata.table(data.assign(below=data["censored"] == 1))
                 r = t.find_likely_values_below_limit_of("manganese", flagged_in="below").as_pandas()["manganese"]
                 {"smallest": r.min(), "mean": r.mean(), "standard deviation": r.std(), "sum": r.sum()}
             """,
             parent="""
                 from statsmodels.imputation.ros import impute_ros
                 r = pd.Series(impute_ros(data["manganese"].to_numpy(float), data["censored"].to_numpy() == 1))
                 {"smallest": r.min(), "mean": r.mean(), "standard deviation": r.std(), "sum": r.sum()}
             """, parent_label="statsmodels impute_ros",
             note="R NADA::ros() gives the same values (tests/test_statsmodels_batch1.py, where NADA is installed); "
                  "NADA is archived on CRAN. R EnvStats elnormAltCensored(method = \"rROS\") places the values "
                  "below the limit with other plotting positions, so its mean (19.89) differs from the mean of "
                  "these values (19.83)."),
    ]


def add_to(namespace) -> None:
    """Add the statsmodels batch 1 dataset and cases to cases.py, and teach its load() the dataset read from R."""
    Dataset, Case = namespace["Dataset"], namespace["Case"]
    for d in _datasets(Dataset):
        namespace["DATASETS"][d.name] = d
    namespace["CASES"].extend(_cases(Case))
    namespace.setdefault("R_DATA", {}).update({name: packages for name, (packages, _) in R_DATA_SM1.items()})
    plain_load = namespace["load"]

    def load(name: str) -> pd.DataFrame:
        if name in R_DATA_SM1:
            from simplydata._r import need_r, r_call

            packages, code = R_DATA_SM1[name]
            need_r(packages, f"the {name} data")
            found = r_call(code, what=f"the {name} data")
            return pd.DataFrame({k: np.asarray(v, dtype=float) for k, v in found.items()})
        return plain_load(name)

    namespace["load"] = load
