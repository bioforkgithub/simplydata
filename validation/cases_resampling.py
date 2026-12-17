"""The reliability study for chapter 14 of the statistics book (resampling, many tests at once, and equivalence): one
case on real data for each "same underneath" entry the chapter added. Each case runs the word and compares it with the
Python package called directly (statsmodels, SciPy) and, where R gives the same number without random draws, with R.

The data are the study's own: Hedenfalk's gene p-values (qvalue), birthwt, Student's sleep data and mtcars. The
shuffling, Monte Carlo and bootstrap cases give the parent package the same seed (1), so its answer is the same to the
last digit; R draws other random numbers, so those cases are checked against the parent package only.

cases.py loads this file and calls add_to(), which adds the cases below to its own CASES.
"""

from __future__ import annotations

BIRTHWT_SMOKE = """
    import pandas as pd
    d = pd.DataFrame({"bwt": data["bwt"], "smoke": data["smoke"].map({1: "smoker", 0: "non-smoker"}),
                      "low": data["low"].map({1: "yes", 0: "no"})})
"""
SLEEP_PAIRS = """
    import pandas as pd
    group = data["group"].astype(str)
    d = pd.DataFrame({"drug 1": data.loc[group == "drug 1", "extra"].to_numpy(dtype=float),
                      "drug 2": data.loc[group == "drug 2", "extra"].to_numpy(dtype=float)})
"""


def _join(*parts: str) -> str:
    import textwrap

    return "\n".join(textwrap.dedent(p).strip("\n") for p in parts) + "\n"


def _cases(Case):
    return [
        # ---------------------------------------------------------------- many tests at once
        Case("table.add_adjusted_p_value_column", "Hedenfalk's 3170 gene p-values adjusted by Holm's method (the "
             "default)", "hedenfalk (qvalue)", "real data",
             ours="""
                 import numpy as np
                 r = sdata.table(data).add_adjusted_p_value_column(from_column="p").as_pandas()
                 q = np.sort(r["p (Holm)"].to_numpy())
                 {"smallest": q[0], "second": q[1], "third": q[2], "below 0.05": int((q < 0.05).sum())}
             """,
             parent="""
                 import numpy as np
                 from statsmodels.stats.multitest import multipletests
                 q = np.sort(multipletests(data["p"], method="holm")[1])
                 {"smallest": q[0], "second": q[1], "third": q[2], "below 0.05": int((q < 0.05).sum())}
             """, parent_label="statsmodels multipletests(method=\"holm\")", parent_tolerance=1e-12,
             r="""
                 q <- sort(p.adjust(p, method = "holm"))
                 list(smallest = q[1], second = q[2], third = q[3], `below 0.05` = sum(q < 0.05))
             """, r_tolerance=1e-12),
        Case("table.combine_studies", "the first 20 gene p-values of Hedenfalk et al. (2001), combined by Stouffer's "
             "method", "hedenfalk (qvalue)", "real data", option='p_values= with test_method="stouffer"',
             ours="""
                 t = sdata.table(data.head(20).assign(gene=range(20)))
                 r = t.combine_studies(names="gene", p_values="p", test_method="stouffer")
                 {"z": r.get_cell_at(row=0, column="statistic"), "p-value": r.get_cell_at(row=0, column="p-value")}
             """,
             parent="""
                 from scipy import stats
                 found = stats.combine_pvalues(data["p"].head(20), method="stouffer")
                 {"z": found.statistic, "p-value": found.pvalue}
             """, parent_label="SciPy stats.combine_pvalues", parent_tolerance=1e-12,
             r="""
                 q <- p[1:20]; z <- sum(qnorm(q, lower.tail = FALSE)) / sqrt(length(q))
                 list(z = z, `p-value` = pnorm(z, lower.tail = FALSE))
             """, r_tolerance=1e-12),
        # ---------------------------------------------------------------- equivalence and non-inferiority
        Case("table.compare_averages_of", "birthwt: are the birth weights of smokers' and non-smokers' babies the "
             "same within 200 g? (TOST, Welch)", "birthwt", "real data", option="same_within=",
             ours=_join(BIRTHWT_SMOKE, """
                 r = sdata.table(d).compare_averages_of("bwt", for_each_group_in="smoke", same_within=200)
                 {"p-value": r.get_cell_at(row=0, column="p-value"),
                  "p-value against the low margin": r.get_cell_at(row=0, column="p-value against the low margin"),
                  "p-value against the high margin": r.get_cell_at(row=0, column="p-value against the high margin")}
             """),
             parent="""
                 from statsmodels.stats.weightstats import ttost_ind
                 a, b = data.loc[data["smoke"] == 0, "bwt"], data.loc[data["smoke"] == 1, "bwt"]
                 p, low, high = ttost_ind(a, b, -200, 200, usevar="unequal")
                 {"p-value": p, "p-value against the low margin": low[1], "p-value against the high margin": high[1]}
             """, parent_label="statsmodels ttost_ind(usevar=\"unequal\")", parent_tolerance=1e-10,
             r="""
                 a <- bwt[smoke == 0]; b <- bwt[smoke == 1]
                 low <- t.test(a, b, mu = -200, alternative = "greater")$p.value
                 high <- t.test(a, b, mu = 200, alternative = "less")$p.value
                 list(`p-value` = max(low, high), `p-value against the low margin` = low,
                      `p-value against the high margin` = high)
             """, r_tolerance=1e-8,
             note="Two one-sided Welch t-tests, the larger p-value counting (Schuirmann 1987); R t.test() twice."),
        Case("table.compare_before_and_after", "Student's sleep data: is the extra sleep on the two drugs the same "
             "within 1 hour? (TOST, paired)", "Student's sleep data", "real data", option="same_within=",
             ours=_join(SLEEP_PAIRS, """
                 r = sdata.table(d).compare_before_and_after("drug 1", "drug 2", same_within=1)
                 {"p-value": r.get_cell_at(row=0, column="p-value"),
                  "p-value against the low margin": r.get_cell_at(row=0, column="p-value against the low margin"),
                  "p-value against the high margin": r.get_cell_at(row=0, column="p-value against the high margin")}
             """),
             parent=_join(SLEEP_PAIRS, """
                 from statsmodels.stats.weightstats import ttost_paired
                 p, low, high = ttost_paired(d["drug 2"], d["drug 1"], -1, 1)
                 {"p-value": p, "p-value against the low margin": low[1], "p-value against the high margin": high[1]}
             """), parent_label="statsmodels ttost_paired", parent_tolerance=1e-10,
             r="""
                 a <- extra[group == "drug 1"]; b <- extra[group == "drug 2"]
                 low <- t.test(b, a, paired = TRUE, mu = -1, alternative = "greater")$p.value
                 high <- t.test(b, a, paired = TRUE, mu = 1, alternative = "less")$p.value
                 list(`p-value` = max(low, high), `p-value against the low margin` = low,
                      `p-value against the high margin` = high)
             """, r_tolerance=1e-8),
        Case("table.compare_risks", "birthwt: is the risk of a low birth weight in smokers not higher than in "
             "non-smokers by more than 5 points? (non-inferiority)", "birthwt", "real data",
             option="same_within=, not_higher=",
             ours=_join(BIRTHWT_SMOKE, """
                 r = sdata.table(d).compare_risks("low", for_each_group_in="smoke", against="non-smoker",
                                                  same_within=5, not_higher="smoker")
                 {"p-value": r.get_cell_at(row=2, column="p-value"),
                  "one-sided 95 % CI high": r.get_cell_at(row=2, column="estimate one-sided 95 % CI high")}
             """),
             parent="""
                 from statsmodels.stats.proportion import confint_proportions_2indep, test_proportions_2indep
                 smoker, other = data[data["smoke"] == 1], data[data["smoke"] == 0]
                 counts = (int(smoker["low"].sum()), len(smoker), int(other["low"].sum()), len(other))
                 res = test_proportions_2indep(*counts, value=0.05, method="wald", alternative="smaller")
                 high = confint_proportions_2indep(*counts, method="wald", compare="diff", alpha=0.10)[1]
                 {"p-value": res.pvalue, "one-sided 95 % CI high": high * 100}
             """, parent_label="statsmodels test_proportions_2indep(method=\"wald\")", parent_tolerance=1e-10,
             r="""
                 p1 <- mean(low[smoke == 1]); n1 <- sum(smoke == 1); p2 <- mean(low[smoke == 0]); n2 <- sum(smoke == 0)
                 se <- sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2)
                 list(`p-value` = pnorm((p1 - p2 - 0.05) / se),
                      `one-sided 95 % CI high` = 100 * (p1 - p2 + qnorm(0.95) * se))
             """, r_tolerance=1e-10,
             note="The Wald z-test of a risk difference against the margin, worked out in R from the counts."),
        # ---------------------------------------------------------------- shuffling, Monte Carlo and the bootstrap
        Case("table.compare_before_and_after", "Student's sleep data: the change in extra sleep, its p-value from all "
             "1,024 ways of swapping the two drugs within each person", "Student's sleep data", "real data",
             option='p_value_by="shuffling"',
             ours=_join(SLEEP_PAIRS, """
                 r = sdata.table(d).compare_before_and_after("drug 1", "drug 2", p_value_by="shuffling")
                 {"p-value": r.get_cell_at(row=0, column="p-value")}
             """),
             parent=_join(SLEEP_PAIRS, """
                 import numpy as np
                 from scipy import stats
                 change = (d["drug 2"] - d["drug 1"]).to_numpy(dtype=float)
                 found = stats.permutation_test((change,), np.mean, permutation_type="samples", n_resamples=9999,
                                                rng=np.random.default_rng(1))
                 {"p-value": found.pvalue}
             """), parent_label="SciPy stats.permutation_test", parent_tolerance=1e-12,
             r="""
                 d <- extra[group == "drug 2"] - extra[group == "drug 1"]
                 signs <- as.matrix(expand.grid(rep(list(c(-1, 1)), length(d))))
                 list(`p-value` = mean(abs(signs %*% d) >= abs(sum(d)) - 1e-9))
             """, r_tolerance=1e-12,
             note="With 10 pairs all 1,024 sign swaps are counted, so the p-value is exact (4 of 1,024) and R, "
                  "counting them in base R, gives the same."),
        Case("table.compare_counts_of", "mtcars: gears by carburettors, a sparse 3 x 6 table, its p-value from 9999 "
             "random tables", "mtcars", "real data", option='p_value_by="shuffling" (small counts)',
             ours="""
                 r = sdata.table(data).compare_counts_of("gear", for_each_group_in="carb", p_value_by="shuffling")
                 {"chi-square": r.get_cell_at(row=0, column="statistic"),
                  "p-value": r.get_cell_at(row=0, column="p-value")}
             """,
             parent="""
                 import numpy as np
                 import pandas as pd
                 from scipy import stats
                 counts = pd.crosstab(data["gear"], data["carb"]).to_numpy()
                 plain = stats.chi2_contingency(counts, correction=False)
                 found = stats.chi2_contingency(counts, correction=False, method=stats.MonteCarloMethod(
                     n_resamples=9999, rng=np.random.default_rng(1)))
                 {"chi-square": plain.statistic, "p-value": found.pvalue}
             """, parent_label="SciPy chi2_contingency(method=MonteCarloMethod)", parent_tolerance=1e-12,
             note="R chisq.test(simulate.p.value = TRUE) draws other random tables, so the p-value is checked against "
                  "SciPy with the same seed."),
        Case("table.compare_shape_to", "mtcars: does horsepower follow a lognormal shape? (Anderson-Darling, Monte "
             "Carlo p-value)", "mtcars", "real data", option='shape="lognormal" (a blood test)',
             ours="""
                 r = sdata.table(data).compare_shape_to("hp", "lognormal")
                 {"A": r.get_cell_at(row=0, column="statistic"), "p-value": r.get_cell_at(row=0, column="p-value")}
             """,
             parent="""
                 import numpy as np
                 from scipy import stats
                 x = data["hp"].to_numpy(dtype=float)
                 s, _, scale = stats.lognorm.fit(x, floc=0)
                 found = stats.goodness_of_fit(stats.lognorm, x, known_params={"loc": 0},
                                               fit_params={"s": s, "scale": scale}, statistic="ad",
                                               n_mc_samples=9999, rng=np.random.default_rng(1))
                 {"A": found.statistic, "p-value": found.pvalue}
             """, parent_label="SciPy stats.goodness_of_fit", parent_tolerance=1e-10),
        Case("table.find_correlation_between", "mtcars: fuel use and weight, the p-value of Pearson's r from 9999 "
             "shuffles", "mtcars", "real data", option='p_value_by="shuffling"',
             ours="""
                 r = sdata.table(data).find_correlation_between("mpg", "wt", p_value_by="shuffling",
                                                                show="result table")
                 {"r": r.get_cell_at(row=0, column="r"), "p-value": r.get_cell_at(row=0, column="p-value")}
             """,
             parent="""
                 import numpy as np
                 from scipy import stats
                 x, y = data["mpg"].to_numpy(dtype=float), data["wt"].to_numpy(dtype=float)
                 def r(y, axis=-1):
                     return stats.pearsonr(np.broadcast_to(x, np.shape(y)), y, axis=axis).statistic
                 found = stats.permutation_test((y,), r, permutation_type="pairings", n_resamples=9999,
                                                rng=np.random.default_rng(1))
                 {"r": found.statistic, "p-value": found.pvalue}
             """, parent_label="SciPy stats.permutation_test", parent_tolerance=1e-10),
        Case("table.find_interval_of", "mtcars: the standard deviation of fuel use, a 95 % percentile bootstrap "
             "interval from 9999 resamples", "mtcars", "real data", option='test_method="percentile bootstrap"',
             ours="""
                 r = sdata.table(data).find_interval_of("mpg", "standard deviation",
                                                        test_method="percentile bootstrap")
                 {"standard deviation": r.get_cell_at(row=0, column="mpg"),
                  "low": r.get_cell_at(row=0, column="mpg 95 % CI low"),
                  "high": r.get_cell_at(row=0, column="mpg 95 % CI high")}
             """,
             parent="""
                 import numpy as np
                 from scipy import stats
                 x = data["mpg"].to_numpy(dtype=float)
                 ci = stats.bootstrap((x,), lambda v: np.std(v, ddof=1), n_resamples=9999, method="percentile",
                                      vectorized=False, rng=np.random.default_rng(1)).confidence_interval
                 {"standard deviation": np.std(x, ddof=1), "low": ci.low, "high": ci.high}
             """, parent_label="SciPy stats.bootstrap(method=\"percentile\")", parent_tolerance=1e-10),
    ]


def add_to(namespace) -> None:
    """Add the chapter 14 cases to cases.py."""
    namespace["CASES"].extend(_cases(namespace["Case"]))
