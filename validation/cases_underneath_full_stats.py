"""The reliability study for the families for 100 % plan, batches 3-4 (approved by Manish 2026-11-28): the scipy.stats
tests, summaries, bins, best powers, distances, sensitivity and censored fits of plan section 2.2, each run on real,
published data.

cases_underneath.py loads this file and adds the cases. Each new option value is compared with the SciPy function its
box names and, where base R (or R survival) does the same thing in a few plain lines, with R. The datasets are the
study's own (validation/README.md): NIST's Michelson measurements of the speed of light, mtcars, iris, warpbreaks,
lung (R survival) and the hedenfalk p-values (R qvalue); the Ishigami function's Sobol' indices are published in
closed form (Saltelli et al. 2010).

The simplydata side reads its results only with simplydata words (get_cell_at, get_column ...).
"""

from __future__ import annotations

import textwrap

MICHELSON = "NIST Michelso"


def _code(*parts: str) -> str:
    return "\n".join(textwrap.dedent(part).strip("\n") for part in parts if part and part.strip())
SUMMARY = """
    s = sdata.table(data).find_summary_of("y", show=["{measure}"])
    {{"value": s.get_cell_at(row=0, column="{measure}")}}
"""


def _summary(Case, measure, title, parent, parent_label, r="", tolerance=1e-12, r_tolerance=1e-10, option=None,
             needs=()):
    """A find_summary_of(show=) case on Michelson's measurements; option= is the label of the measure's box in the
    manual ("power mean p"), the measure's own name when it takes no number."""
    return Case("table.find_summary_of", f"Michelson's speed of light (NIST): {title}", MICHELSON, "real data",
                option=f'show="{option or measure}"',
                ours=SUMMARY.format(measure=measure),
                parent="from scipy import stats\ny = data[\"y\"].to_numpy(float)\n" + parent,
                parent_label=parent_label, parent_tolerance=tolerance, r=r, r_tolerance=r_tolerance, needs=needs)


def _summaries(Case):
    return [
        _summary(Case, "geometric standard deviation", "the geometric standard deviation",
                 '{"value": stats.gstd(y)}', "SciPy stats.gstd", r="list(value = exp(sd(log(y))))"),
        _summary(Case, "power mean 3", "the power mean of order 3", '{"value": stats.pmean(y, 3)}',
                 "SciPy stats.pmean", r="list(value = mean(y^3)^(1/3))", option="power mean p"),

        _summary(Case, "l-skewness", "the L-skewness (the third L-moment ratio)",
                 '{"value": stats.lmoment(y, order=3)}', "SciPy stats.lmoment",
                 r="x <- sort(y); n <- length(x); i <- 0:(n - 1); b0 <- mean(x); b1 <- sum(i * x) / (n * (n - 1)); "
                   "b2 <- sum(i * (i - 1) * x) / (n * (n - 1) * (n - 2)); "
                   "list(value = (6 * b2 - 6 * b1 + b0) / (2 * b1 - b0))", r_tolerance=1e-7, option="l-skewness"),

        _summary(Case, "l-moment 2", "the second L-moment", '{"value": stats.lmoment(y, order=2)}',
                 "SciPy stats.lmoment",
                 r="x <- sort(y); n <- length(x); b1 <- sum((0:(n - 1)) * x) / (n * (n - 1)); "
                   "list(value = 2 * b1 - mean(x))", r_tolerance=1e-9, option="l-moment k"),
        _summary(Case, "central moment 3", "the third central moment", '{"value": stats.moment(y, order=3)}',
                 "SciPy stats.moment", r="list(value = mean((y - mean(y))^3))", r_tolerance=1e-8,
                 option="central moment k"),
        _summary(Case, "expectile 90", "the 90 % expectile", '{"value": stats.expectile(y, alpha=0.9)}',
                 "SciPy stats.expectile",
                 r="f <- function(t) 0.9 * sum(pmax(y - t, 0)) - 0.1 * sum(pmax(t - y, 0)); "
                   "list(value = uniroot(f, range(y), tol = 1e-13)$root)", r_tolerance=1e-10, option="expectile p"),
        _summary(Case, "average between 299.8 and 299.9", "the average of the values from 299.8 to 299.9",
                 '{"value": stats.tmean(y, (299.8, 299.9))}', "SciPy stats.tmean",
                 r="list(value = mean(y[y >= 299.8 & y <= 299.9]))", option="average between a and b"),
        _summary(Case, "standard deviation between 299.8 and 299.9", "the standard deviation of the values from "
                 "299.8 to 299.9", '{"value": stats.tstd(y, (299.8, 299.9))}', "SciPy stats.tstd",
                 r="list(value = sd(y[y >= 299.8 & y <= 299.9]))", r_tolerance=1e-9, option="average between a and b"),
        _summary(Case, "smallest from 299.9", "the smallest value of at least 299.9",
                 '{"value": stats.tmin(y, lowerlimit=299.9)}', "SciPy stats.tmin",
                 r="list(value = min(y[y >= 299.9]))", option="smallest from a"),
        _summary(Case, "differential entropy", "the differential entropy",
                 '{"value": stats.differential_entropy(y)}', "SciPy stats.differential_entropy"),
        _summary(Case, "percentile rank 299.875", "the percentile rank of 299.875 (the inverse of R type 7)",
                 '{"value": float(stats.estimated_cdf(y, 299.875)) * 100}', "SciPy stats.estimated_cdf",
                 r="list(value = 100 * uniroot(function(p) quantile(y, p, type = 7, names = FALSE) - 299.875, "
                   "c(0, 1), tol = 1e-14)$root)", r_tolerance=1e-8, option="percentile rank v",
                 needs=("scipy 1.18",)),
        _summary(Case, "percent at or below 299.9", "the percent of values at or below 299.9",
                 '{"value": stats.percentileofscore(y, 299.9, kind="weak")}', "SciPy stats.percentileofscore",
                 r="list(value = 100 * mean(y <= 299.9))", option="percent at or below v"),
        _summary(Case, "sigma-clipped average 2", "the average after clipping at 2 standard deviations",
                 '{"value": stats.sigmaclip(y, 2, 2).clipped.mean()}', "SciPy stats.sigmaclip",
                 r="x <- y; repeat { m <- mean(x); s <- sqrt(mean((x - m)^2)); "
                   "k <- x[x >= m - 2 * s & x <= m + 2 * s]; "
                   "if (length(k) == length(x)) break; x <- k }; list(value = mean(x))", r_tolerance=1e-10,
                 option="sigma-clipped average"),
    ]


def _classic(Case):
    """The classic find_summary_of(show=) measures and find_percentile_of(test_method=) on Michelson's measurements, each
    against SciPy or NumPy and against base R (the statistics book, chapter 1, takes its examples from these boxes)."""
    def one(measure, column, title, parent, parent_label, r, option, r_tolerance=1e-10):
        return Case("table.find_summary_of", f"Michelson's speed of light (NIST): {title}", MICHELSON, "real data",
                    option=f'show="{option}"',
                    ours=f"""
                        s = sdata.table(data).find_summary_of("y", show=["{measure}"])
                        {{"value": s.get_cell_at(row=0, column="{column}")}}
                    """,
                    parent="import numpy as np\nfrom scipy import stats\ny = data[\"y\"].to_numpy(float)\n" + parent,
                    parent_label=parent_label, parent_tolerance=1e-12, r=r, r_tolerance=r_tolerance)

    moments = "n <- length(y); d <- y - mean(y); m2 <- mean(d^2); "
    return [
        one("geometric mean", "geometric mean", "the geometric mean", '{"value": stats.gmean(y)}', "SciPy stats.gmean",
            "list(value = exp(mean(log(y))))", "geometric mean"),
        one("harmonic mean", "harmonic mean", "the harmonic mean", '{"value": stats.hmean(y)}', "SciPy stats.hmean",
            "list(value = 1 / mean(1 / y))", "harmonic mean"),
        one("trimmed average", "trimmed average 10 %", "the 10 % trimmed average",
            '{"value": stats.trim_mean(y, 0.1)}', "SciPy stats.trim_mean", "list(value = mean(y, trim = 0.1))",
            "trimmed average"),
        one("winsorised average", "winsorised average 20 %", "the 20 % winsorised average",
            '{"value": float(stats.mstats.winsorize(y, limits=(0.2, 0.2)).mean())}', "SciPy stats.mstats.winsorize",
            "x <- sort(y); n <- length(x); g <- floor(0.2 * n); x[1:g] <- x[g + 1]; x[(n - g + 1):n] <- x[n - g]; "
            "list(value = mean(x))", "winsorised average"),
        one("skewness", "skewness", "the sample skewness G1", '{"value": stats.skew(y, bias=False)}',
            "SciPy stats.skew", moments + "g1 <- mean(d^3) / m2^1.5; list(value = g1 * sqrt(n * (n - 1)) / (n - 2))",
            "skewness", r_tolerance=1e-8),
        one("kurtosis", "kurtosis", "the excess kurtosis G2", '{"value": stats.kurtosis(y, bias=False)}',
            "SciPy stats.kurtosis", moments + "g2 <- mean(d^4) / m2^2 - 3; "
            "list(value = ((n + 1) * g2 + 6) * (n - 1) / ((n - 2) * (n - 3)))", "kurtosis", r_tolerance=1e-8),
        one("coefficient of variation", "coefficient of variation", "the coefficient of variation",
            '{"value": stats.variation(y, ddof=1)}', "SciPy stats.variation", "list(value = sd(y) / mean(y))",
            "coefficient of variation", r_tolerance=1e-8),
        one("median absolute deviation", "median absolute deviation", "the median absolute deviation (as R mad())",
            '{"value": stats.median_abs_deviation(y) * 1.4826}', "SciPy stats.median_abs_deviation",
            "list(value = mad(y))", "median absolute deviation"),
        Case("table.find_percentile_of", "Michelson's speed of light (NIST): the 90th percentile by R's type 6",
             MICHELSON, "real data", option="test_method=",
             ours="""
                 {"value": sdata.table(data).find_percentile_of("y", 90, test_method=6)}
             """,
             parent='import numpy as np\n{"value": np.percentile(data["y"].to_numpy(float), 90, method="weibull")}',
             parent_label="NumPy percentile(method=\"weibull\")", parent_tolerance=1e-12,
             r="list(value = unname(quantile(y, 0.9, type = 6)))", r_tolerance=1e-12),
    ]


MTCARS_BINS = """
    import numpy as np
    from scipy import stats
    edges = np.arange(1, 7, 1.0)  # wt runs from 1.513 to 5.424: bins 1 wide from 1 to 6
"""


def _cumulants(Case):
    """The k-statistics on mtcars' fuel use (SciPy kstat works from power sums, which lose digits on values that differ
    only in their fourth digit, as Michelson's do)."""
    def one(measure, title, parent, r, option):
        return Case("table.find_summary_of", f"mtcars: {title} of fuel use", "mtcars", "real data",
                    option=f'show="{option}"',
                    ours=f"""
                        s = sdata.table(data).find_summary_of("mpg", show=["{measure}"])
                        {{"value": s.get_cell_at(row=0, column="{measure}")}}
                    """,
                    parent="from scipy import stats\ny = data[\"mpg\"].to_numpy(float)\n" + parent,
                    parent_label="SciPy stats.kstat" if "kstatvar" not in parent else "SciPy stats.kstatvar",
                    parent_tolerance=1e-12, r=r, r_tolerance=1e-10)

    return [
        one("cumulant 2", "the second k-statistic (the variance)", '{"value": stats.kstat(y, 2)}',
            "list(value = var(mpg))", "cumulant k"),
        one("cumulant 3", "the third k-statistic", '{"value": stats.kstat(y, 3)}',
            "y <- mpg; n <- length(y); list(value = n^2 / ((n - 1) * (n - 2)) * mean((y - mean(y))^3))", "cumulant k"),
        one("cumulant variance 2", "the variance of the second k-statistic", '{"value": stats.kstatvar(y, 2)}', "",
            "cumulant variance k"),
    ]


def _circular(Case):
    return [
        Case("table.find_summary_of", "turtles: the circular average and spread of 10 homing directions (degrees)",
             "turtles (circular)", "real data", option='show="circular average"',
             ours="""
                 s = sdata.table(data).find_summary_of("arrival", show=["circular average in degrees",
                                                                        "circular variance in degrees"])
                 {"average": s.get_cell_at(row=0, column="circular average in degrees"),
                  "variance": s.get_cell_at(row=0, column="circular variance in degrees")}
             """,
             parent="""
                 from scipy import stats
                 a = data["arrival"].to_numpy(float)
                 {"average": stats.circmean(a, high=360, low=0), "variance": stats.circvar(a, high=360, low=0)}
             """, parent_label="SciPy stats.circmean, stats.circvar",
             r="""
                 a <- arrival * pi / 180; m <- atan2(mean(sin(a)), mean(cos(a))) * 180 / pi
                 list(average = m %% 360, variance = 1 - sqrt(mean(sin(a))^2 + mean(cos(a))^2))
             """, r_tolerance=1e-10,
             note="The circular variance is 1 minus the mean resultant length, as R circular::var.circular."),
    ]


def _bins(Case):
    return [
        Case("table.find_summary_of", "mtcars: the average fuel use in bins of 1000 lb of weight", "mtcars",
             "real data", option="in_bins_of=",
             ours="""
                 s = sdata.table(data).find_summary_of("mpg", show=["average"], in_bins_of={"wt": 1})
                 {"first": s.get_cell_at(row=0, column="average"), "last": s.get_cell_at(row=4, column="average"),
                  "bins": s.count_rows()}
             """,
             parent=_code(MTCARS_BINS, """
                 found = stats.binned_statistic(data["wt"], data["mpg"], "mean", bins=edges).statistic
                 {"first": found[0], "last": found[4], "bins": int((~np.isnan(found)).sum())}
             """), parent_label="SciPy stats.binned_statistic",
             r="""
                 m <- tapply(mpg, cut(wt, 1:6, right = FALSE, include.lowest = TRUE), mean)
                 list(first = unname(m[1]), last = unname(m[5]), bins = sum(!is.na(m)))
             """, r_tolerance=1e-12),
        Case("table.find_summary_of", "mtcars: the average fuel use in bins of weight and horsepower", "mtcars",
             "real data", option="in_bins_of= two columns",
             ours="""
                 s = sdata.table(data).find_summary_of("mpg", show=["average", "count"],
                                                       in_bins_of={"wt": 1, "hp": 100})
                 {"first": s.get_cell_at(row=0, column="average"), "cells": s.count_rows()}
             """,
             parent=_code(MTCARS_BINS, """
                 found = stats.binned_statistic_2d(data["wt"], data["hp"], data["mpg"], "mean",
                                                   bins=[edges, np.arange(0, 500, 100.0)]).statistic
                 {"first": found[~np.isnan(found)][0], "cells": int((~np.isnan(found)).sum())}
             """), parent_label="SciPy stats.binned_statistic_2d",
             r="""
                 m <- tapply(mpg, list(cut(wt, 1:6, right = FALSE, include.lowest = TRUE),
                                       cut(hp, c(0, 100, 200, 300, 400), right = FALSE, include.lowest = TRUE)), mean)
                 list(first = t(m)[!is.na(t(m))][1], cells = sum(!is.na(m)))
             """, r_tolerance=1e-12),
        Case("table.find_summary_of", "mtcars: the running count of the cars in bins of weight", "mtcars",
             "real data", option='show="running count"',
             ours="""
                 s = sdata.table(data).find_summary_of("wt", show=["running count"], in_bins_of={"wt": 1})
                 {"after 3 bins": s.get_cell_at(row=2, column="running count"),
                  "after 5 bins": s.get_cell_at(row=4, column="running count")}
             """,
             parent=_code(MTCARS_BINS, """
                 running = stats.cumfreq(data["wt"], numbins=5, defaultreallimits=(1, 6)).cumcount
                 {"after 3 bins": running[2], "after 5 bins": running[4]}
             """), parent_label="SciPy stats.cumfreq",
             r="""
                 k <- table(cut(wt, 1:6, right = FALSE, include.lowest = TRUE))
                 list(`after 3 bins` = cumsum(k)[[3]], `after 5 bins` = cumsum(k)[[5]])
             """, r_tolerance=1e-12),
        Case("table.find_summary_of", "mtcars: the share of the cars in each bin of weight", "mtcars",
             "real data", option='show="share of values"',
             ours="""
                 s = sdata.table(data).find_summary_of("wt", show=["share of values"], in_bins_of={"wt": 1})
                 {"bin 2": s.get_cell_at(row=1, column="share of values"),
                  "bin 3": s.get_cell_at(row=2, column="share of values")}
             """,
             parent=_code(MTCARS_BINS, """
                 share = stats.relfreq(data["wt"], numbins=5, defaultreallimits=(1, 6)).frequency
                 {"bin 2": share[1], "bin 3": share[2]}
             """), parent_label="SciPy stats.relfreq",
             r="""
                 k <- prop.table(table(cut(wt, 1:6, right = FALSE, include.lowest = TRUE)))
                 list(`bin 2` = k[[2]], `bin 3` = k[[3]])
             """, r_tolerance=1e-12),
    ]


TWO_SPECIES = """
    t = sdata.table(data)
    t.keep_rows_where("Species", is_one_of=["versicolor", "virginica"])
"""
TWO_SPECIES_DF = """
    from scipy import stats
    a = data.loc[data["Species"] == "versicolor", "Sepal.Width"].to_numpy(float)
    b = data.loc[data["Species"] == "virginica", "Sepal.Width"].to_numpy(float)
"""


def _tests(Case):
    return [
        Case("table.compare_averages_of", "Fisher's iris: the sepal widths of versicolor and virginica, the "
             "Wilcoxon rank-sum test", "iris", "real data", option='test_method="wilcoxon rank sum"',
             ours=_code(TWO_SPECIES, """
                 r = t.compare_averages_of("Sepal.Width", for_each_group_in="Species", test_method="wilcoxon rank sum")
                 {"z": r.get_cell_at(row=0, column="statistic"), "p-value": r.get_cell_at(row=0, column="p-value")}
             """),
             parent=_code(TWO_SPECIES_DF, """
                 found = stats.ranksums(a, b)
                 {"z": found.statistic, "p-value": found.pvalue}
             """), parent_label="SciPy stats.ranksums",
             r="""
                 a <- Sepal.Width[Species == "versicolor"]; b <- Sepal.Width[Species == "virginica"]
                 r <- rank(c(a, b)); n1 <- length(a); n2 <- length(b)
                 z <- (sum(r[1:n1]) - n1 * (n1 + n2 + 1) / 2) / sqrt(n1 * n2 * (n1 + n2 + 1) / 12)
                 list(z = z, `p-value` = 2 * pnorm(-abs(z)))
             """, r_tolerance=1e-12,
             note="SciPy ranksums leaves out the tie correction that R wilcox.test(exact = FALSE) makes, so R is "
                  "written out as the plain rank-sum z."),
        Case("table.compare_averages_of", "Fisher's iris: the Baumgartner-Weiss-Schindler test of the sepal widths",
             "iris", "real data", option='test_method="baumgartner-weiss-schindler"',
             ours=_code(TWO_SPECIES, """
                 r = t.compare_averages_of("Sepal.Width", for_each_group_in="Species",
                                           test_method="baumgartner-weiss-schindler")
                 {"B": r.get_cell_at(row=0, column="statistic"), "p-value": r.get_cell_at(row=0, column="p-value")}
             """),
             parent=_code(TWO_SPECIES_DF, """
                 import numpy as np
                 found = stats.bws_test(a, b, method=stats.PermutationMethod(n_resamples=9999,
                                                                               rng=np.random.default_rng(1)))
                 {"B": found.statistic, "p-value": found.pvalue}
             """), parent_label="SciPy stats.bws_test"),
        Case("table.compare_shapes_of", "Fisher's iris: do the sepal widths of versicolor and virginica differ in "
             "shape (Cramer-von Mises)?", "iris", "real data", option='test_method="cramer-von mises"',
             ours=_code(TWO_SPECIES, """
                 r = t.compare_shapes_of("Sepal.Width", for_each_group_in="Species", test_method="cramer-von mises")
                 {"T": r.get_cell_at(row=0, column="statistic"), "p-value": r.get_cell_at(row=0, column="p-value")}
             """),
             parent=_code(TWO_SPECIES_DF, """
                 found = stats.cramervonmises_2samp(a, b)
                 {"T": found.statistic, "p-value": found.pvalue}
             """), parent_label="SciPy stats.cramervonmises_2samp"),
        Case("table.compare_shapes_of", "Fisher's iris: the Epps-Singleton test of the sepal widths", "iris",
             "real data", option='test_method="epps-singleton"',
             ours=_code(TWO_SPECIES, """
                 r = t.compare_shapes_of("Sepal.Width", for_each_group_in="Species", test_method="epps-singleton")
                 {"W2": r.get_cell_at(row=0, column="statistic"), "p-value": r.get_cell_at(row=0, column="p-value")}
             """),
             parent=_code(TWO_SPECIES_DF, """
                 found = stats.epps_singleton_2samp(a, b)
                 {"W2": found.statistic, "p-value": found.pvalue}
             """), parent_label="SciPy stats.epps_singleton_2samp"),
        Case("table.compare_shape_to", "Michelson's speed of light (NIST): D'Agostino's skewness test", MICHELSON,
             "real data", option='test_method="skewness"',
             ours="""
                 r = sdata.table(data).compare_shape_to("y", "normal", test_method="skewness")
                 {"z": r.get_cell_at(row=0, column="statistic"), "p-value": r.get_cell_at(row=0, column="p-value")}
             """,
             parent="""
                 from scipy import stats
                 found = stats.skewtest(data["y"])
                 {"z": found.statistic, "p-value": found.pvalue}
             """, parent_label="SciPy stats.skewtest"),
        Case("table.compare_shape_to", "Michelson's speed of light (NIST): the Anscombe-Glynn kurtosis test",
             MICHELSON, "real data", option='test_method="kurtosis"',
             ours="""
                 r = sdata.table(data).compare_shape_to("y", "normal", test_method="kurtosis")
                 {"z": r.get_cell_at(row=0, column="statistic"), "p-value": r.get_cell_at(row=0, column="p-value")}
             """,
             parent="""
                 from scipy import stats
                 found = stats.kurtosistest(data["y"])
                 {"z": found.statistic, "p-value": found.pvalue}
             """, parent_label="SciPy stats.kurtosistest"),
        Case("table.compare_counts_to", "mtcars: are the cars spread evenly over 3, 4 and 5 gears (G-test)?",
             "mtcars", "real data", option='test_method="g"',
             ours="""
                 r = sdata.table(data).compare_counts_to("gear", test_method="g")
                 {"G": r.get_cell_at(row=0, column="statistic"), "p-value": r.get_cell_at(row=0, column="p-value")}
             """,
             parent="""
                 from scipy import stats
                 seen = data["gear"].value_counts().sort_index().to_numpy(float)
                 found = stats.power_divergence(seen, lambda_="log-likelihood")
                 {"G": found.statistic, "p-value": found.pvalue}
             """, parent_label="SciPy stats.power_divergence",
             r="""
                 o <- as.numeric(table(gear)); e <- rep(sum(o) / length(o), length(o))
                 g <- 2 * sum(o * log(o / e))
                 list(G = g, `p-value` = pchisq(g, length(o) - 1, lower.tail = FALSE))
             """, r_tolerance=1e-12),
        Case("table.compare_spreads_of", "warpbreaks: do the breaks spread differently at the three tensions "
             "(O'Brien's test)?", "warpbreaks", "real data", option='test_method="o\'brien"',
             ours="""
                 r = sdata.table(data).compare_spreads_of("breaks", for_each_group_in="tension", test_method="o'brien")
                 {"F": r.get_cell_at(row=0, column="statistic"), "p-value": r.get_cell_at(row=0, column="p-value")}
             """,
             parent="""
                 from scipy import stats
                 groups = [g["breaks"].to_numpy(float) for _, g in data.groupby("tension")]
                 found = stats.f_oneway(*stats.obrientransform(*groups))
                 {"F": found.statistic, "p-value": found.pvalue}
             """, parent_label="SciPy stats.obrientransform, then stats.f_oneway",
             r="""
                 score <- function(x) { n <- length(x); m <- mean(x); v <- var(x)
                                        ((n - 1.5) * n * (x - m)^2 - 0.5 * v * (n - 1)) / ((n - 1) * (n - 2)) }
                 ob <- ave(as.numeric(breaks), tension, FUN = score)
                 a <- anova(lm(ob ~ factor(tension)))
                 list(F = a$`F value`[1], `p-value` = a$`Pr(>F)`[1])
             """, r_tolerance=1e-10),
        Case("table.find_correlation_between", "mtcars: Chatterjee's xi of fuel use given weight", "mtcars",
             "real data", option='test_method="chatterjee xi"',
             ours="""
                 {"xi": sdata.table(data).find_correlation_between("wt", "mpg", test_method="chatterjee xi")}
             """,
             parent="""
                 from scipy import stats
                 {"xi": stats.chatterjeexi(data["wt"], data["mpg"]).statistic}
             """, parent_label="SciPy stats.chatterjeexi"),
        Case("table.find_correlation_between", "mtcars: the weighted Kendall's tau of weight and fuel use", "mtcars",
             "real data", option='test_method="weighted kendall"',
             ours="""
                 {"tau": sdata.table(data).find_correlation_between("wt", "mpg", test_method="weighted kendall")}
             """,
             parent="""
                 from scipy import stats
                 {"tau": stats.weightedtau(data["wt"], data["mpg"]).statistic}
             """, parent_label="SciPy stats.weightedtau"),
        Case("table.find_correlation_between", "mtcars: the multiscale graph correlation of weight and fuel use",
             "mtcars", "real data", option='test_method="multiscale graph"',
             ours="""
                 {"MGC": sdata.table(data).find_correlation_between("wt", "mpg", test_method="multiscale graph")}
             """,
             parent="""
                 import numpy as np
                 from scipy import stats
                 x, y = data["wt"].to_numpy(float), data["mpg"].to_numpy(float)
                 {"MGC": stats.multiscale_graphcorr(x, y, reps=1000, random_state=np.random.default_rng(1)).statistic}
             """, parent_label="SciPy stats.multiscale_graphcorr", parent_tolerance=1e-10),
        Case("table.compare_rates", "lung (R survival): deaths per day of follow-up in men and women, the E-test",
             "lung (survival)", "real data", option='test_method="e-test"',
             ours="""
                 t = sdata.table(data.assign(death=(data["died"] == "yes").astype(int)))
                 r = t.compare_rates("death", time="time", for_each_group_in="sex", against="female",
                                     test_method="e-test")
                 {"z": r.get_cell_at(row=0, column="statistic"), "p-value": r.get_cell_at(row=0, column="p-value")}
             """,
             parent="""
                 from scipy import stats
                 d = data.assign(death=(data["died"] == "yes").astype(int)).groupby("sex")[["death", "time"]].sum()
                 found = stats.poisson_means_test(int(d.loc["male", "death"]), d.loc["male", "time"],
                                                  int(d.loc["female", "death"]), d.loc["female", "time"])
                 {"z": found.statistic, "p-value": found.pvalue}
             """, parent_label="SciPy stats.poisson_means_test"),
        Case("table.find_interval_of", "Michelson's speed of light (NIST): the Bayesian interval of the average",
             MICHELSON, "real data", option='test_method="bayesian"',
             ours="""
                 i = sdata.table(data).find_interval_of("y", "average", test_method="bayesian")
                 {"low": i.get_cell_at(row=0, column="y 95 % CI low"),
                  "high": i.get_cell_at(row=0, column="y 95 % CI high")}
             """,
             parent="""
                 from scipy import stats
                 average = stats.bayes_mvs(data["y"], alpha=0.95)[0]
                 {"low": average.minmax[0], "high": average.minmax[1]}
             """, parent_label="SciPy stats.bayes_mvs",
             r="""
                 ci <- t.test(y)$conf.int
                 list(low = ci[1], high = ci[2])
             """, r_tolerance=1e-12,
             note="With Jeffreys' prior the credible interval of the average is the t interval (R t.test)."),
        Case("table.combine_studies", "the first 20 gene p-values of Hedenfalk et al. (2001), combined by Fisher's "
             "method", "hedenfalk (qvalue)", "real data", option="p_values=",
             ours="""
                 t = sdata.table(data.head(20).assign(gene=range(20)))
                 r = t.combine_studies(names="gene", p_values="p", test_method="fisher")
                 {"chi-square": r.get_cell_at(row=0, column="statistic"),
                  "p-value": r.get_cell_at(row=0, column="p-value")}
             """,
             parent="""
                 from scipy import stats
                 found = stats.combine_pvalues(data["p"].head(20), method="fisher")
                 {"chi-square": found.statistic, "p-value": found.pvalue}
             """, parent_label="SciPy stats.combine_pvalues",
             r="""
                 q <- p[1:20]; x <- -2 * sum(log(q))
                 list(`chi-square` = x, `p-value` = pchisq(x, 2 * length(q), lower.tail = FALSE))
             """, r_tolerance=1e-12),
    ]


def _powers_and_distances(Case):
    return [
        Case("table.find_best_power_of", "mtcars: the Box-Cox log-likelihood of the log of fuel use", "mtcars",
             "real data", option='show="log-likelihood"',
             ours="""
                 p = sdata.table(data).find_best_power_of("mpg", show="log-likelihood")
                 {"at 0": p.get_cell_at(row=20, column="log-likelihood"),
                  "at 1": p.get_cell_at(row=30, column="log-likelihood")}
             """,
             parent="""
                 from scipy import stats
                 {"at 0": stats.boxcox_llf(0.0, data["mpg"]), "at 1": stats.boxcox_llf(1.0, data["mpg"])}
             """, parent_label="SciPy stats.boxcox_llf",
             r="""
                 llf <- function(l) { yt <- if (l == 0) log(mpg) else (mpg^l - 1) / l
                                      (l - 1) * sum(log(mpg)) - length(mpg) / 2 * log(mean((yt - mean(yt))^2)) }
                 list(`at 0` = llf(0), `at 1` = llf(1))
             """, r_tolerance=1e-12),
        Case("table.find_best_power_of", "mtcars: how straight the normal plot of fuel use is for each power",
             "mtcars", "real data", option='show="normal plot correlation"',
             ours="""
                 p = sdata.table(data).find_best_power_of("mpg", show="normal plot correlation")
                 {"at -1": p.get_cell_at(row=10, column="normal plot correlation"),
                  "at 0.5": p.get_cell_at(row=25, column="normal plot correlation")}
             """,
             parent="""
                 from scipy import stats
                 powers, found = stats.boxcox_normplot(data["mpg"], -2, 2, N=41)
                 {"at -1": found[10], "at 0.5": found[25]}
             """, parent_label="SciPy stats.boxcox_normplot"),
        Case("table.find_best_power_of", "mtcars: the Box-Cox power of fuel use with the straightest normal plot",
             "mtcars", "real data", option='show="best by normal plot"',
             ours="""
                 p = sdata.table(data).find_best_power_of("mpg", show="best by normal plot")
                 {"power": p.get_cell_at(row=0, column="power")}
             """,
             parent="""
                 from scipy import stats
                 {"power": stats.boxcox_normmax(data["mpg"], method="pearsonr")}
             """, parent_label="SciPy stats.boxcox_normmax", parent_tolerance=1e-9),
        Case("table.find_best_power_of", "Michelson's speed of light (NIST): the Tukey lambda shape with the "
             "straightest probability plot", MICHELSON, "real data", option='test_method="tukey lambda"',
             ours="""
                 p = sdata.table(data).find_best_power_of("y", test_method="tukey lambda")
                 {"lambda": p.get_cell_at(row=0, column="lambda")}
             """,
             parent="""
                 from scipy import stats
                 {"lambda": stats.ppcc_max(data["y"])}
             """, parent_label="SciPy stats.ppcc_max", parent_tolerance=1e-9),
        Case("table.compare_distributions_for", "Fisher's iris: the Wasserstein distance between the sepal lengths "
             "of the species", "iris", "real data", option='show="wasserstein distance"',
             ours="""
                 r = sdata.table(data).compare_distributions_for("Sepal.Length", for_each_group_in="Species",
                                                                 show="wasserstein distance")
                 {"setosa-versicolor": r.get_cell_at(row=0, column="wasserstein distance"),
                  "versicolor-virginica": r.get_cell_at(row=2, column="wasserstein distance")}
             """,
             parent="""
                 from scipy import stats
                 s, v, g = (data.loc[data["Species"] == k, "Sepal.Length"]
                            for k in ("setosa", "versicolor", "virginica"))
                 {"setosa-versicolor": stats.wasserstein_distance(s, v),
                  "versicolor-virginica": stats.wasserstein_distance(v, g)}
             """, parent_label="SciPy stats.wasserstein_distance",
             r="""
                 w <- function(a, b) mean(abs(sort(a) - sort(b)))
                 s <- Sepal.Length[Species == "setosa"]; v <- Sepal.Length[Species == "versicolor"]
                 g <- Sepal.Length[Species == "virginica"]
                 list(`setosa-versicolor` = w(s, v), `versicolor-virginica` = w(v, g))
             """, r_tolerance=1e-12,
             note="With 50 flowers of each species the distance is the average gap between the sorted values."),
        Case("table.compare_distributions_for", "Fisher's iris: the energy distance between the sepal lengths of the "
             "species", "iris", "real data", option='show="energy distance"',
             ours="""
                 r = sdata.table(data).compare_distributions_for("Sepal.Length", for_each_group_in="Species",
                                                                 show="energy distance")
                 {"setosa-versicolor": r.get_cell_at(row=0, column="energy distance")}
             """,
             parent="""
                 from scipy import stats
                 s, v = (data.loc[data["Species"] == k, "Sepal.Length"] for k in ("setosa", "versicolor"))
                 {"setosa-versicolor": stats.energy_distance(s, v)}
             """, parent_label="SciPy stats.energy_distance",
             r="""
                 e <- function(a, b) sqrt(2 * mean(abs(outer(a, b, "-"))) - mean(abs(outer(a, a, "-")))
                                          - mean(abs(outer(b, b, "-"))))
                 list(`setosa-versicolor` = e(Sepal.Length[Species == "setosa"], Sepal.Length[Species == "versicolor"]))
             """, r_tolerance=1e-10),
    ]


def _sensitivity_and_censoring(Case):
    return [
        Case("sdata.find_sensitivity_of", "the Ishigami function: Sobol' indices against their exact values",
             "closed form (no data)", "published",
             ours="""
                 import math
                 r = sdata.find_sensitivity_of("sin(x1) + 7*sin(x2)**2 + 0.1*x3**4*sin(x1)",
                                               ranges={n: [-math.pi, math.pi] for n in ("x1", "x2", "x3")},
                                               how_many=16384)
                 {"S1 x1": r.get_cell_at(row=0, column="first-order index"),
                  "S1 x2": r.get_cell_at(row=1, column="first-order index"),
                  "ST x3": r.get_cell_at(row=2, column="total index")}
             """,
             published={"S1 x1": (0.3139, 0.01, "Saltelli et al. (2010), Ishigami a = 7, b = 0.1"),
                        "S1 x2": (0.4424, 0.01, "Saltelli et al. (2010)"),
                        "ST x3": (0.2437, 0.01, "Saltelli et al. (2010)")},
             parent="""
                 import math
                 import numpy as np
                 from scipy import stats
                 def f(x):
                     return (np.sin(x[0]) + 7 * np.sin(x[1]) ** 2 + 0.1 * x[2] ** 4 * np.sin(x[0])).reshape(1, -1)
                 found = stats.sobol_indices(func=f, n=16384, dists=[stats.uniform(-math.pi, 2 * math.pi)] * 3,
                                             rng=np.random.default_rng(1))
                 {"S1 x1": found.first_order.ravel()[0], "S1 x2": found.first_order.ravel()[1],
                  "ST x3": found.total_order.ravel()[2]}
             """, parent_label="SciPy stats.sobol_indices", parent_tolerance=1e-10,
             note="The indices come from a quasi-random sample, so they match the exact values to about 2 decimals."),
        Case("sdata.find_sensitivity_of", "mtcars: does weight or horsepower matter more for fuel use, over the "
             "cars' own ranges (the straight line of R lm(mpg ~ wt + hp))?", "mtcars", "real data",
             ours="""
                 ranges = {"wt": [data["wt"].min(), data["wt"].max()], "hp": [data["hp"].min(), data["hp"].max()]}
                 r = sdata.find_sensitivity_of("37.22727012 - 3.877830742*wt - 0.03177294704*hp", ranges=ranges,
                                               how_many=8192)
                 {"S1 wt": r.get_cell_at(row=0, column="first-order index"),
                  "S1 hp": r.get_cell_at(row=1, column="first-order index")}
             """,
             published={"S1 wt": (0.7399, 0.01, "a straight line: b^2 var(x) / the sum over both, var = range^2 / 12"),
                        "S1 hp": (0.2601, 0.01, "the same formula")},
             parent="""
                 import numpy as np
                 from scipy import stats
                 def f(x):
                     return (37.22727012 - 3.877830742 * x[0] - 0.03177294704 * x[1]).reshape(1, -1)
                 dists = [stats.uniform(data["wt"].min(), np.ptp(data["wt"])), stats.uniform(data["hp"].min(),
                                                                                        np.ptp(data["hp"]))]
                 found = stats.sobol_indices(func=f, n=8192, dists=dists, rng=np.random.default_rng(1)).first_order
                 {"S1 wt": found.ravel()[0], "S1 hp": found.ravel()[1]}
             """, parent_label="SciPy stats.sobol_indices", parent_tolerance=1e-10,
             note="The line's numbers are R lm(mpg ~ wt + hp) on mtcars; the exact indices of a straight line with "
                  "inputs spread evenly come from its formula."),
        Case("table.fit_distribution_to", "lung (R survival): a Weibull fit to the survival times, the living "
             "censored", "lung (survival)", "real data", option="censored_by=",
             ours="""
                 t = sdata.table(data)
                 t.add_group_column("still_alive", rules={'died == "no"': "yes"}, otherwise="no")
                 fit = t.fit_distribution_to("time", "weibull", censored_by="still_alive")
                 p = fit.show_parameters()
                 {"shape": p["shape"], "scale": p["scale"]}
             """,
             parent="""
                 from scipy import stats
                 seen = data.loc[data["died"] == "yes", "time"].to_numpy(float)
                 alive = data.loc[data["died"] == "no", "time"].to_numpy(float)
                 c, _, scale = stats.weibull_min.fit(stats.CensoredData(uncensored=seen, right=alive), floc=0)
                 {"shape": c, "scale": scale}
             """, parent_label="SciPy weibull_min.fit(CensoredData)", parent_tolerance=1e-4,
             r="""
                 f <- survival::survreg(survival::Surv(time, died == "yes") ~ 1, dist = "weibull")
                 list(shape = 1 / f$scale, scale = exp(unname(coef(f))))
             """, r_packages=("survival",), r_tolerance=1e-5,
             note="SciPy's search stops near the maximum; simplydata polishes it, so the fits agree to 4 or 5 digits."),
    ]


def _chapter_3(Case):
    """The new underneath boxes of the statistics book, chapter 3 (the standard error, the interval of a standard
    deviation, the z-test, Wilson's interval of a percent, the Anderson-Darling test of a fitted lognormal and the
    Kolmogorov-Smirnov test against a given normal distribution), each against SciPy and, where R does the same job
    in a few plain lines, against R."""
    return [
        Case("table.find_summary_of", "Michelson's speed of light (NIST): the standard error and the t interval of "
             "the average", MICHELSON, "real data", option='show="standard error"',
             ours="""
                 s = sdata.table(data).find_summary_of("y", show=["average", "standard error", "confidence interval"])
                 {"standard error": s.get_cell_at(row=0, column="standard error"),
                  "low": s.get_cell_at(row=0, column="average 95 % CI low"),
                  "high": s.get_cell_at(row=0, column="average 95 % CI high")}
             """,
             parent="""
                 from scipy import stats
                 y = data["y"].to_numpy(float)
                 low, high = stats.t.interval(0.95, len(y) - 1, loc=y.mean(), scale=stats.sem(y))
                 {"standard error": stats.sem(y), "low": low, "high": high}
             """, parent_label="SciPy stats.sem and stats.t.interval", parent_tolerance=1e-12,
             r="""
                 ci <- t.test(y)$conf.int
                 list(`standard error` = sd(y) / sqrt(length(y)), low = ci[1], high = ci[2])
             """, r_tolerance=1e-10),
        Case("table.find_interval_of", "Michelson's speed of light (NIST): the standard deviation with a 95 % BCa "
             "bootstrap interval", MICHELSON, "real data", option='summary="standard deviation"',
             ours="""
                 s = sdata.table(data).find_interval_of("y", "standard deviation")
                 {"standard deviation": s.get_cell_at(row=0, column="y"),
                  "low": s.get_cell_at(row=0, column="y 95 % CI low"),
                  "high": s.get_cell_at(row=0, column="y 95 % CI high")}
             """,
             parent="""
                 import numpy as np
                 from scipy import stats
                 y = data["y"].to_numpy(float)
                 ci = stats.bootstrap((y,), lambda v: np.std(v, ddof=1), n_resamples=9999, method="BCa",
                                      vectorized=False, rng=np.random.default_rng(1)).confidence_interval
                 {"standard deviation": np.std(y, ddof=1), "low": ci.low, "high": ci.high}
             """, parent_label="SciPy stats.bootstrap (BCa, 9999 resamples, seed 1)", parent_tolerance=1e-12,
             note="R boot::boot.ci() draws other random rows, so only SciPy, with the same seed, gives the same "
                  "interval."),
        Case("table.compare_average_to", "Michelson's speed of light (NIST): the z-test of the average against "
             "299.792458 (thousand km/s) with a known standard deviation of 0.08", MICHELSON, "real data",
             option='test_method="z"', ours_r=("BSDA",),
             ours="""
                 r = sdata.table(data).compare_average_to("y", 299.792458, test_method="z", standard_deviation=0.08)
                 {"z": r.get_cell_at(row=0, column="statistic"), "p-value": r.get_cell_at(row=0, column="p-value"),
                  "low": r.get_cell_at(row=0, column="average 95 % CI low"),
                  "high": r.get_cell_at(row=0, column="average 95 % CI high")}
             """,
             parent="""
                 import numpy as np
                 from scipy import stats
                 y = data["y"].to_numpy(float)
                 se = 0.08 / np.sqrt(len(y))
                 z = (y.mean() - 299.792458) / se
                 {"z": z, "p-value": 2 * stats.norm.sf(abs(z)), "low": y.mean() - stats.norm.ppf(0.975) * se,
                  "high": y.mean() + stats.norm.ppf(0.975) * se}
             """, parent_label="SciPy stats.norm (the z formula)", parent_tolerance=1e-10,
             r="""
                 z <- BSDA::z.test(y, mu = 299.792458, sigma.x = 0.08)
                 list(z = unname(z$statistic), `p-value` = z$p.value, low = z$conf.int[1], high = z$conf.int[2])
             """, r_packages=("BSDA",), r_tolerance=1e-10),
        Case("table.compare_percent_to", "interval_by=\"wilson\": the percent of low birth weights against 30 %, with "
             "Wilson's interval", "birthwt", "real data", option='interval_by="wilson"',
             ours="""
                 r = sdata.table(data).compare_percent_to("low", percent=30, interval_by="wilson").get_row(0)
                 {"p-value": r["p-value"], "low": r["percent 95 % CI low"], "high": r["percent 95 % CI high"]}
             """,
             parent="""
                 from scipy import stats
                 res = stats.binomtest(int(data["low"].sum()), len(data), 0.3)
                 ci = res.proportion_ci(confidence_level=0.95, method="wilson")
                 {"p-value": res.pvalue, "low": ci.low * 100, "high": ci.high * 100}
             """, parent_label="SciPy stats.binomtest and proportion_ci(method=\"wilson\")", parent_tolerance=1e-10,
             r="""
                 ci <- prop.test(sum(low), length(low), correct = FALSE)$conf.int
                 list(`p-value` = binom.test(sum(low), length(low), 0.3)$p.value, low = ci[1] * 100,
                      high = ci[2] * 100)
             """, r_tolerance=1e-10,
             note="R prop.test(correct = FALSE) gives Wilson's interval; the test stays the exact binomial test."),
        Case("table.compare_shape_to", "mtcars: is the horsepower lognormal? (Anderson-Darling with a simulated "
             "p-value)", "mtcars", "real data", option='shape="lognormal"',
             ours="""
                 r = sdata.table(data).compare_shape_to("hp", "lognormal")
                 {"A2": r.get_cell_at(row=0, column="statistic"), "p-value": r.get_cell_at(row=0, column="p-value")}
             """,
             parent="""
                 import numpy as np
                 from scipy import stats
                 x = data["hp"].to_numpy(float)
                 s, _, scale = stats.lognorm.fit(x, floc=0)
                 found = stats.goodness_of_fit(stats.lognorm, x, known_params={"loc": 0},
                                               fit_params={"s": s, "scale": scale}, statistic="ad",
                                               n_mc_samples=9999, rng=np.random.default_rng(1))
                 {"A2": found.statistic, "p-value": found.pvalue}
             """, parent_label="SciPy stats.goodness_of_fit (statistic=\"ad\", 9999 samples, seed 1)",
             parent_tolerance=1e-9,
             r="""
                 m <- mean(log(hp)); s <- sqrt(mean((log(hp) - m)^2))
                 list(A2 = unname(goftest::ad.test(hp, "plnorm", meanlog = m, sdlog = s)$statistic))
             """, r_packages=("goftest",), r_tolerance=1e-9,
             note="R goftest::ad.test() gives the statistic from the fitted lognormal (maximum likelihood); the "
                  "simulated p-value comes from SciPy alone, with the same seed."),
        Case("table.compare_shape_to", "Michelson's speed of light (NIST): Kolmogorov-Smirnov test against a normal "
             "distribution with average 299.85 and standard deviation 0.08", MICHELSON, "real data",
             option="shape=a distribution",
             ours="""
                 r = sdata.table(data).compare_shape_to("y", sdata.distribution("normal", average=299.85,
                                                                               standard_deviation=0.08))
                 {"D": r.get_cell_at(row=0, column="statistic"), "p-value": r.get_cell_at(row=0, column="p-value")}
             """,
             parent="""
                 from scipy import stats
                 found = stats.ks_1samp(data["y"].to_numpy(float), stats.norm(299.85, 0.08).cdf, method="asymp")
                 {"D": found.statistic, "p-value": found.pvalue}
             """, parent_label="SciPy stats.ks_1samp", parent_tolerance=1e-10,
             r="""
                 k <- suppressWarnings(ks.test(y, "pnorm", 299.85, 0.08))
                 list(D = unname(k$statistic), `p-value` = k$p.value)
             """, r_tolerance=1e-8,
             note="Michelson's values have ties, so R ks.test() uses the limiting distribution, as simplydata does."),
    ]


SLEEP = "Student's sleep data"
SLEEP_WIDE = 't = sdata.table(data).spread_into_columns(names_from="group", values_from="extra")'
IRIS_TWO = """
    t = sdata.table(data)
    t.keep_rows_where("Species", is_one_of=["versicolor", "virginica"])
"""
IRIS_AB = """
    from scipy import stats
    a, b = (data.loc[data["Species"] == s, "Sepal.Width"].to_numpy(float) for s in ("versicolor", "virginica"))
"""


def _chapter_4(Case):
    """The new underneath boxes of the statistics book, chapter 4 (Student's t-test, the one-sided test, the p-value
    from shuffling, the Mann-Whitney U test, the Brunner-Munzel and Yuen tests, the Wilcoxon signed-rank test, the sign
    test and McNemar's test), each against SciPy or statsmodels and, where base R or R DescTools does the same job in a
    few plain lines, against R."""
    return [
        Case("table.compare_averages_of", "Student's sleep data: the two drugs as two groups, Student's t-test (one "
             "spread for both)", SLEEP, "real data", option='test_method="student"',
             ours="""
                 r = sdata.table(data).compare_averages_of("extra", for_each_group_in="group", test_method="student")
                 {"t": r.get_cell_at(row=0, column="statistic"), "p-value": r.get_cell_at(row=0, column="p-value"),
                  "low": r.get_cell_at(row=0, column="difference 95 % CI low")}
             """,
             parent="""
                 from scipy import stats
                 a, b = (data.loc[data["group"] == g, "extra"] for g in ("drug 1", "drug 2"))
                 found = stats.ttest_ind(a, b, equal_var=True)
                 {"t": found.statistic, "p-value": found.pvalue, "low": found.confidence_interval(0.95).low}
             """, parent_label="SciPy stats.ttest_ind(equal_var=True)", parent_tolerance=1e-10,
             r="""
                 t <- t.test(extra[group == "drug 1"], extra[group == "drug 2"], var.equal = TRUE)
                 list(t = unname(t$statistic), `p-value` = t$p.value, low = t$conf.int[1])
             """, r_tolerance=1e-10),
        Case("table.compare_averages_of", "Student's sleep data: is drug 2 higher? Welch's t-test on one side",
             SLEEP, "real data", option="sides=",
             ours="""
                 r = sdata.table(data).compare_averages_of("extra", for_each_group_in="group", sides=1,
                                                           higher="drug 2")
                 {"t": r.get_cell_at(row=0, column="statistic"), "p-value": r.get_cell_at(row=0, column="p-value"),
                  "high": r.get_cell_at(row=0, column="difference 95 % CI high")}
             """,
             parent="""
                 from scipy import stats
                 a, b = (data.loc[data["group"] == g, "extra"] for g in ("drug 1", "drug 2"))
                 found = stats.ttest_ind(a, b, equal_var=False, alternative="less")
                 {"t": found.statistic, "p-value": found.pvalue, "high": found.confidence_interval(0.95).high}
             """, parent_label='SciPy stats.ttest_ind(alternative="less")', parent_tolerance=1e-10,
             r="""
                 t <- t.test(extra[group == "drug 1"], extra[group == "drug 2"], alternative = "less")
                 list(t = unname(t$statistic), `p-value` = t$p.value, high = t$conf.int[2])
             """, r_tolerance=1e-10),
        Case("table.compare_averages_of", "Student's sleep data: the p-value of the difference in averages from "
             "9999 shuffles of the drug labels (seed 1)", SLEEP, "real data", option="p_value_by=",
             ours="""
                 r = sdata.table(data).compare_averages_of("extra", for_each_group_in="group", p_value_by="shuffling")
                 {"p-value": r.get_cell_at(row=0, column="p-value")}
             """,
             parent="""
                 import numpy as np
                 from scipy import stats
                 a, b = (data.loc[data["group"] == g, "extra"].to_numpy(float) for g in ("drug 1", "drug 2"))
                 found = stats.permutation_test((a, b), lambda x, y, axis=-1: x.mean(axis=axis) - y.mean(axis=axis),
                                                permutation_type="independent", n_resamples=9999,
                                                rng=np.random.default_rng(1))
                 {"p-value": found.pvalue}
             """, parent_label="SciPy stats.permutation_test (9999 shuffles, seed 1)", parent_tolerance=1e-12,
             note="R perm::permTS() draws other random shuffles, so only SciPy, with the same seed, gives the same "
                  "p-value."),
        Case("table.compare_averages_of", "Fisher's iris: the sepal widths of versicolor and virginica, the "
             "Mann-Whitney U test", "iris", "real data", option="based_on=",
             ours=_code(IRIS_TWO, """
                 r = t.compare_averages_of("Sepal.Width", for_each_group_in="Species", based_on="ranks")
                 {"U": r.get_cell_at(row=0, column="statistic"), "p-value": r.get_cell_at(row=0, column="p-value")}
             """),
             parent=_code(IRIS_AB, """
                 found = stats.mannwhitneyu(a, b, method="asymptotic", use_continuity=True)
                 {"U": found.statistic, "p-value": found.pvalue}
             """), parent_label="SciPy stats.mannwhitneyu (normal approximation, continuity correction)",
             parent_tolerance=1e-10,
             r="""
                 w <- wilcox.test(Sepal.Width[Species == "versicolor"], Sepal.Width[Species == "virginica"],
                                  exact = FALSE, correct = TRUE)
                 list(U = unname(w$statistic), `p-value` = w$p.value)
             """, r_tolerance=1e-10,
             note="50 flowers in each group, so the normal approximation with continuity correction, as R gives it."),
        Case("table.compare_averages_of", "Fisher's iris: the sepal widths of versicolor and virginica, the "
             "Brunner-Munzel test", "iris", "real data", option='test_method="brunner-munzel"',
             ours=_code(IRIS_TWO, """
                 r = t.compare_averages_of("Sepal.Width", for_each_group_in="Species", test_method="brunner-munzel")
                 {"W": r.get_cell_at(row=0, column="statistic"), "p-value": r.get_cell_at(row=0, column="p-value")}
             """),
             parent=_code(IRIS_AB, """
                 found = stats.brunnermunzel(a, b)
                 {"W": found.statistic, "p-value": found.pvalue}
             """), parent_label="SciPy stats.brunnermunzel", parent_tolerance=1e-10),
        Case("table.compare_averages_of", "Fisher's iris: the sepal widths of versicolor and virginica, Yuen's test "
             "of the 20 % trimmed averages", "iris", "real data", option='test_method="yuen"',
             ours=_code(IRIS_TWO, """
                 r = t.compare_averages_of("Sepal.Width", for_each_group_in="Species", test_method="yuen")
                 {"t": r.get_cell_at(row=0, column="statistic"), "p-value": r.get_cell_at(row=0, column="p-value"),
                  "degrees of freedom": r.get_cell_at(row=0, column="degrees of freedom")}
             """),
             parent=_code(IRIS_AB, """
                 found = stats.ttest_ind(a, b, equal_var=False, trim=0.2)
                 {"t": found.statistic, "p-value": found.pvalue, "degrees of freedom": found.df}
             """), parent_label="SciPy stats.ttest_ind(trim=0.2)", parent_tolerance=1e-10,
             r="""
                 y <- DescTools::YuenTTest(Sepal.Width[Species == "versicolor"], Sepal.Width[Species == "virginica"],
                                           trim = 0.2)
                 list(t = unname(y$statistic), `p-value` = y$p.value, `degrees of freedom` = unname(y$parameter))
             """, r_packages=("DescTools",), r_tolerance=1e-9),
        Case("table.compare_before_and_after", "Student's sleep data: each patient on both drugs, the Wilcoxon "
             "signed-rank test (one patient with no change, tied changes)", SLEEP, "real data", option="based_on=",
             ours=_code(SLEEP_WIDE, """
                 r = t.compare_before_and_after("drug 1", "drug 2", based_on="ranks")
                 {"V": r.get_cell_at(row=0, column="statistic"), "p-value": r.get_cell_at(row=0, column="p-value")}
             """),
             parent="""
                 from scipy import stats
                 wide = data.pivot(index="ID", columns="group", values="extra")
                 change = (wide["drug 2"] - wide["drug 1"]).to_numpy(float)
                 found = stats.wilcoxon(change[change != 0], zero_method="wilcox", correction=True, method="approx")
                 {"p-value": found.pvalue}
             """, parent_label="SciPy stats.wilcoxon (zero changes left out, normal approximation)",
             parent_tolerance=1e-10,
             r="""
                 x <- extra[group == "drug 1"][order(ID[group == "drug 1"])]
                 y <- extra[group == "drug 2"][order(ID[group == "drug 2"])]
                 w <- suppressWarnings(wilcox.test(y, x, paired = TRUE, exact = FALSE, correct = TRUE))
                 list(V = unname(w$statistic), `p-value` = w$p.value)
             """, r_tolerance=1e-10,
             note="R's default now differs: since R 4.6.0, wilcox.test() gives an exact conditional p-value with "
                  "ties (p = 0.003906 here), where simplydata, like R wilcox.test(exact = FALSE) and R before 4.6.0, "
                  "uses the normal approximation with continuity correction (p = 0.00909)."),
        Case("table.compare_before_and_after", "Student's sleep data: each patient on both drugs, the sign test",
             SLEEP, "real data", option='test_method="sign"',
             ours=_code(SLEEP_WIDE, """
                 r = t.compare_before_and_after("drug 1", "drug 2", test_method="sign")
                 {"p-value": r.get_cell_at(row=0, column="p-value")}
             """),
             parent="""
                 from scipy import stats
                 wide = data.pivot(index="ID", columns="group", values="extra")
                 change = (wide["drug 2"] - wide["drug 1"]).to_numpy(float)
                 {"p-value": stats.binomtest(int((change > 0).sum()), int((change != 0).sum())).pvalue}
             """, parent_label="SciPy stats.binomtest on the rows that changed", parent_tolerance=1e-12,
             r="""
                 d <- extra[group == "drug 2"][order(ID[group == "drug 2"])] -
                      extra[group == "drug 1"][order(ID[group == "drug 1"])]
                 list(`p-value` = binom.test(sum(d > 0), sum(d != 0))$p.value)
             """, r_tolerance=1e-12),
        Case("table.compare_before_and_after", "Agresti's presidential approval: 1600 people asked twice, McNemar's "
             "test", "presidential approval (Agresti)", "real data", option="yes or no columns",
             ours="""
                 t = sdata.table(data)
                 t.repeat_each_row_by("count")
                 r = t.compare_before_and_after("approve_first", "approve_second")
                 {"chi-square": r.get_cell_at(row=0, column="statistic"),
                  "p-value": r.get_cell_at(row=0, column="p-value")}
             """,
             parent="""
                 from statsmodels.stats.contingency_tables import mcnemar
                 counts = data.pivot(index="approve_first", columns="approve_second", values="count").to_numpy()
                 found = mcnemar(counts, exact=False, correction=True)
                 {"chi-square": found.statistic, "p-value": found.pvalue}
             """, parent_label="statsmodels mcnemar(exact=False, correction=True)", parent_tolerance=1e-10,
             r="""
                 m <- mcnemar.test(matrix(count, nrow = 2))
                 list(`chi-square` = unname(m$statistic), `p-value` = m$p.value)
             """, r_tolerance=1e-10,
             note="R's mcnemar.test help gives the same table: McNemar's chi-squared = 16.818, p-value = 4.115e-05."),
    ]


WARP = """
    t = sdata.table(data)
"""
WARP_GROUPS = """
    from scipy import stats
    groups = [g["breaks"].to_numpy(float) for _, g in data.groupby("tension")]
"""
WARP_RESULT = '{{"{a}": r.get_cell_at(row=0, column="statistic"), "p-value": r.get_cell_at(row=0, column="p-value")}}'
# the pairs of the three tensions in sorted order, H vs L, H vs M, L vs M, as base R works them out from their formulas
WARP_PAIRS_R = """
    lv <- sort(unique(tension)); k <- length(lv); y <- as.numeric(breaks)
    m <- tapply(y, tension, mean)[lv]; v <- tapply(y, tension, var)[lv]; n <- tapply(y, tension, length)[lv]
    mse <- sum((n - 1) * v) / (sum(n) - k)
    i <- c(1, 1, 2); j <- c(2, 3, 3); d <- m[i] - m[j]
"""
IRIS_SPREAD = """
    t = sdata.table(data)
    t.keep_rows_where("Species", is_one_of=["versicolor", "virginica"])
"""


def _chapter_5(Case):
    """The new underneath boxes of the statistics book, chapter 5 (the one-way ANOVA, the Alexander-Govern, Kruskal-Wallis,
    median and Jonckheere-Terpstra tests; Welch's t-tests with Holm, Tukey, Games-Howell, Scheffé, Fisher's LSD, Dunn
    and Dunnett for the pairs, and the letters; the Bartlett, Fligner-Killeen, F, Ansari-Bradley and Mood tests of
    spread), each on warpbreaks (the breaks at the three tensions) or on iris, against the parent package and, where
    base R or an R package other than simplydata's own does the same job, against R."""
    def warp(word, title, option, *ours, parent="", parent_label="", r="", r_packages=(), ours_r=None, note="",
             parent_tolerance=1e-10, r_tolerance=1e-10):
        return Case(word, f"warpbreaks: {title}", "warpbreaks", "real data", option=option, ours=_code(WARP, *ours),
                    parent=parent, parent_label=parent_label, parent_tolerance=parent_tolerance, r=r,
                    r_packages=r_packages, r_tolerance=r_tolerance, ours_r=ours_r, note=note)

    def iris(title, option, test, parent, parent_label, r, ours_r=None, note=""):
        return Case("table.compare_spreads_of", f"Fisher's iris: the sepal widths of versicolor and virginica, {title}",
                    "iris", "real data", option=option,
                    ours=_code(IRIS_SPREAD, f"""
                        r = t.compare_spreads_of("Sepal.Width", for_each_group_in="Species", test_method="{test}")
                    """, WARP_RESULT.format(a="statistic")),
                    parent=_code(IRIS_AB, parent) if parent else "", parent_label=parent_label,
                    parent_tolerance=1e-10, r=r, r_tolerance=1e-10, ours_r=ours_r, note=note)

    pairs_ours = """
        r = t.compare_each_pair_of("breaks", for_each_group_in="tension"{options})
        {{"H vs L": r.get_cell_at(row=0, column="{p}"), "H vs M": r.get_cell_at(row=1, column="{p}"),
         "L vs M": r.get_cell_at(row=2, column="{p}")}}
    """
    return [
        warp("table.compare_averages_of", "the breaks at the three tensions, the one-way ANOVA (one spread for all)",
             'test_method="anova"', """
                 r = t.compare_averages_of("breaks", for_each_group_in="tension", test_method="anova")
             """, WARP_RESULT.format(a="F"),
             parent=_code(WARP_GROUPS, """
                 found = stats.f_oneway(*groups)
                 {"F": found.statistic, "p-value": found.pvalue}
             """), parent_label="SciPy stats.f_oneway",
             r="""
                 a <- oneway.test(breaks ~ factor(tension), var.equal = TRUE)
                 list(F = unname(a$statistic), `p-value` = a$p.value)
             """),
        warp("table.compare_averages_of", "the breaks at the three tensions, the Alexander-Govern test",
             'test_method="alexander-govern"', """
                 r = t.compare_averages_of("breaks", for_each_group_in="tension", test_method="alexander-govern")
             """, WARP_RESULT.format(a="A"),
             parent=_code(WARP_GROUPS, """
                 found = stats.alexandergovern(*groups)
                 {"A": found.statistic, "p-value": found.pvalue}
             """), parent_label="SciPy stats.alexandergovern",
             note="R onewaytests::ag.test() does the same test; it is not one of the R packages the study installs, so "
                  "the check is against SciPy only."),
        warp("table.compare_averages_of", "the breaks at the three tensions, the Kruskal-Wallis test",
             "based_on= (3 groups)", """
                 r = t.compare_averages_of("breaks", for_each_group_in="tension", based_on="ranks")
             """, WARP_RESULT.format(a="H"),
             parent=_code(WARP_GROUPS, """
                 found = stats.kruskal(*groups)
                 {"H": found.statistic, "p-value": found.pvalue}
             """), parent_label="SciPy stats.kruskal",
             r="""
                 k <- kruskal.test(breaks ~ factor(tension))
                 list(H = unname(k$statistic), `p-value` = k$p.value)
             """),
        warp("table.compare_averages_of", "the breaks at the three tensions, Mood's median test",
             'test_method="median"', """
                 r = t.compare_averages_of("breaks", for_each_group_in="tension", test_method="median")
             """, WARP_RESULT.format(a="chi-square"),
             parent=_code(WARP_GROUPS, """
                 found = stats.median_test(*groups)
                 {"chi-square": found.statistic, "p-value": found.pvalue}
             """), parent_label="SciPy stats.median_test",
             r="""
                 c <- chisq.test(table(tension, breaks > median(breaks)))
                 list(`chi-square` = unname(c$statistic), `p-value` = c$p.value)
             """),
        warp("table.compare_averages_of", "do the breaks fall from low to medium to high tension? The "
             "Jonckheere-Terpstra test", 'test_method="jonckheere"', """
                 r = t.compare_averages_of("breaks", for_each_group_in="tension", test_method="jonckheere",
                                           in_order=["L", "M", "H"])
             """, WARP_RESULT.format(a="JT"),
             parent="""
                 from statsmodels.stats.nonparametric import jonckheere_terpstra
                 found = jonckheere_terpstra([data.loc[data["tension"] == g, "breaks"].to_numpy(float)
                                              for g in ("L", "M", "H")], alternative="two-sided")
                 {"JT": found.statistic, "p-value": found.pvalue}
             """, parent_label="statsmodels jonckheere_terpstra",
             r="""
                 x <- split(as.numeric(breaks), factor(tension, levels = c("L", "M", "H")))
                 jt <- 0
                 for (a in 1:2) for (b in (a + 1):3) jt <- jt + sum(outer(x[[a]], x[[b]], "<")) +
                     0.5 * sum(outer(x[[a]], x[[b]], "=="))
                 list(JT = jt)
             """,
             note="R clinfun::jonckheere.test() is not one of the R packages the study installs; base R checks the "
                  "statistic (the pairs in order, ties counted as one half), statsmodels the p-value."),
        warp("table.compare_each_pair_of", "Welch's t-test for each pair of tensions, adjusted with Holm's method",
             "", pairs_ours.format(options="", p="p-value (Holm)"),
             parent=_code(WARP_GROUPS, """
                 from statsmodels.stats.multitest import multipletests
                 p = [stats.ttest_ind(groups[i], groups[j], equal_var=False).pvalue for i, j in ((0, 1), (0, 2), (1, 2))]
                 h = multipletests(p, method="holm")[1]
                 {"H vs L": h[0], "H vs M": h[1], "L vs M": h[2]}
             """), parent_label="SciPy stats.ttest_ind and statsmodels multipletests(method=\"holm\")",
             r="""
                 p <- pairwise.t.test(breaks, factor(tension), pool.sd = FALSE, p.adjust.method = "holm")$p.value
                 list(`H vs L` = p[1, 1], `H vs M` = p[2, 1], `L vs M` = p[2, 2])
             """),
        warp("table.compare_each_pair_of", "Tukey's honest significant difference for each pair of tensions",
             'test_method="tukey"', pairs_ours.format(options=', test_method="tukey"', p="p-value (Tukey)"),
             parent=_code(WARP_GROUPS, """
                 found = stats.tukey_hsd(*groups)
                 {"H vs L": found.pvalue[0, 1], "H vs M": found.pvalue[0, 2], "L vs M": found.pvalue[1, 2]}
             """), parent_label="SciPy stats.tukey_hsd", parent_tolerance=1e-8,
             r="""
                 p <- TukeyHSD(aov(breaks ~ factor(tension)))[[1]][, "p adj"]
                 list(`H vs L` = p[["L-H"]], `H vs M` = p[["M-H"]], `L vs M` = p[["M-L"]])
             """, r_tolerance=1e-6,
             note="R's ptukey and SciPy's studentized range are worked out in different ways, so they agree to about 6 "
                  "digits."),
        warp("table.compare_each_pair_of", "the Games-Howell test for each pair of tensions",
             'test_method="games-howell"', pairs_ours.format(options=', test_method="games-howell"',
                                                            p="p-value (adjusted)"),
             r=WARP_PAIRS_R + """
                 se <- sqrt((v[i] / n[i] + v[j] / n[j]) / 2)
                 df <- (v[i] / n[i] + v[j] / n[j])^2 / ((v[i] / n[i])^2 / (n[i] - 1) + (v[j] / n[j])^2 / (n[j] - 1))
                 p <- ptukey(abs(d) / se, k, df, lower.tail = FALSE)
                 list(`H vs L` = p[[1]], `H vs M` = p[[2]], `L vs M` = p[[3]])
             """, ours_r=("rstatix",), r_tolerance=1e-8,
             note="base R from the formula of Games & Howell (1976): the studentized range with each pair's own spread "
                  "and Welch's degrees of freedom; simplydata runs rstatix::games_howell_test()."),
        warp("table.compare_each_pair_of", "Scheffé's test for each pair of tensions", 'test_method="scheffe"',
             pairs_ours.format(options=', test_method="scheffe"', p="p-value (adjusted)"),
             r=WARP_PAIRS_R + """
                 f <- d^2 / (mse * (1 / n[i] + 1 / n[j])) / (k - 1)
                 p <- pf(f, k - 1, sum(n) - k, lower.tail = FALSE)
                 list(`H vs L` = p[[1]], `H vs M` = p[[2]], `L vs M` = p[[3]])
             """, ours_r=("DescTools",),
             note="base R from Scheffé's formula; simplydata runs DescTools::ScheffeTest()."),
        warp("table.compare_each_pair_of", "Fisher's least significant difference for each pair of tensions",
             'test_method="lsd"', pairs_ours.format(options=', test_method="lsd"', p="p-value"),
             r=WARP_PAIRS_R + """
                 p <- 2 * pt(-abs(d) / sqrt(mse * (1 / n[i] + 1 / n[j])), sum(n) - k)
                 list(`H vs L` = p[[1]], `H vs M` = p[[2]], `L vs M` = p[[3]])
             """, ours_r=("DescTools",),
             note="base R: t-tests with the spread pooled from all three groups, not adjusted; simplydata runs "
                  "DescTools::PostHocTest(method = \"lsd\")."),
        warp("table.compare_each_pair_of", "Dunn's test for each pair of tensions, adjusted with Holm's method",
             'test_method="dunn"', pairs_ours.format(options=', test_method="dunn"', p="p-value (adjusted)"),
             r="""
                 p <- PMCMRplus::kwAllPairsDunnTest(as.numeric(breaks), factor(tension),
                                                    p.adjust.method = "holm")$p.value
                 list(`H vs L` = p[1, 1], `H vs M` = p[2, 1], `L vs M` = p[2, 2])
             """, r_packages=("PMCMRplus",), ours_r=("FSA",),
             note="PMCMRplus::kwAllPairsDunnTest() works the test out on its own; simplydata runs FSA::dunnTest() with "
                  "R p.adjust(method = \"holm\")."),
        warp("table.compare_each_pair_of", "Dunnett's test of medium and high tension against low tension",
             "against=", """
                 r = t.compare_each_pair_of("breaks", for_each_group_in="tension", against="L")
                 {"H vs L": r.get_cell_at(row=0, column="p-value (adjusted)"),
                  "M vs L": r.get_cell_at(row=1, column="p-value (adjusted)")}
             """,
             parent=_code(WARP_GROUPS, """
                 import numpy as np
                 found = stats.dunnett(groups[0], groups[2], control=groups[1], rng=np.random.default_rng(1))
                 {"H vs L": found.pvalue[0], "M vs L": found.pvalue[1]}
             """), parent_label="SciPy stats.dunnett (seed 1)",
             note="R multcomp::glht(mcp(tension = \"Dunnett\")) works the p-values out with other random numbers and "
                  "is not one of the R packages the study installs, so only SciPy, with the same seed, gives the same "
                  "digits."),
        warp("table.compare_each_pair_of", "letters for the three tensions from Tukey's test",
             'show="letters"', """
                 r = t.compare_each_pair_of("breaks", for_each_group_in="tension", test_method="tukey",
                                            show="letters")
                 {g + " has " + c: float(c in r.get_cell_at(row=k, column="letters"))
                  for k, g in enumerate(["H", "L", "M"]) for c in "ab"}
             """,
             r="""
                 tukey <- TukeyHSD(aov(breaks ~ factor(tension)))[[1]]
                 lv <- c("H", "L", "M"); p <- matrix(1, 3, 3, dimnames = list(lv, lv))
                 p[lower.tri(p)] <- tukey[, "p adj"]; p[upper.tri(p)] <- t(p)[upper.tri(p)]
                 l <- multcompView::multcompLetters(p, threshold = 0.05)$Letters
                 out <- list()
                 for (g in lv) for (c in c("a", "b")) out[[paste(g, "has", c)]] <- as.numeric(grepl(c, l[[g]]))
                 out
             """, r_packages=("multcompView",), ours_r=("multcompView",), r_tolerance=0,
             note="R TukeyHSD's p-values give the same letters as SciPy's."),
        warp("table.compare_spreads_of", "do the breaks spread differently at the three tensions (Bartlett's test)?",
             'test_method="bartlett"', """
                 r = t.compare_spreads_of("breaks", for_each_group_in="tension", test_method="bartlett")
             """, WARP_RESULT.format(a="K-squared"),
             parent=_code(WARP_GROUPS, """
                 found = stats.bartlett(*groups)
                 {"K-squared": found.statistic, "p-value": found.pvalue}
             """), parent_label="SciPy stats.bartlett",
             r="""
                 b <- bartlett.test(breaks ~ factor(tension))
                 list(`K-squared` = unname(b$statistic), `p-value` = b$p.value)
             """),
        warp("table.compare_spreads_of", "do the breaks spread differently at the three tensions (the "
             "Fligner-Killeen test)?", 'test_method="fligner"', """
                 r = t.compare_spreads_of("breaks", for_each_group_in="tension", test_method="fligner")
             """, WARP_RESULT.format(a="chi-square"),
             parent=_code(WARP_GROUPS, """
                 found = stats.fligner(*groups, center="median")
                 {"chi-square": found.statistic, "p-value": found.pvalue}
             """), parent_label="SciPy stats.fligner(center=\"median\")",
             r="""
                 f <- fligner.test(breaks ~ factor(tension))
                 list(`chi-square` = unname(f$statistic), `p-value` = f$p.value)
             """),
        iris("the F test of two variances", 'test_method="f"', "f", """
                 ratio = a.var(ddof=1) / b.var(ddof=1)
                 df_a, df_b = len(a) - 1, len(b) - 1
                 p = 2 * min(stats.f.cdf(ratio, df_a, df_b), stats.f.sf(ratio, df_a, df_b))
                 {"statistic": ratio, "p-value": p}
             """, "SciPy stats.f (the F test worked out from its formula)", """
                 f <- var.test(Sepal.Width[Species == "versicolor"], Sepal.Width[Species == "virginica"])
                 list(statistic = unname(f$statistic), `p-value` = f$p.value)
             """, ours_r=(),
             note="simplydata runs R var.test() itself, so the R check is the same R call on the same values; SciPy "
                  "has no F test of two variances, so the independent check works it out from the F distribution: "
                  "the ratio of the two variances, and twice the smaller tail."),
        iris("the Ansari-Bradley test", 'test_method="ansari"', "ansari", """
                 found = stats.ansari(a, b)
                 {"statistic": found.statistic, "p-value": found.pvalue}
             """, "SciPy stats.ansari", "",
             note="Not checked against R: the sepal widths have tied values, and then R ansari.test() gives p = 0.7385 "
                  "where SciPy gives 0.6626. With ties SciPy keeps the average of AB for untied values, while R takes it "
                  "from the tied ranks; 200,000 shuffles of the groups give p = 0.740, as R does. simplydata gives "
                  "SciPy's p-value, as its parent package does."),
        iris("Mood's test of scale", 'test_method="mood"', "mood", """
                 found = stats.mood(a, b)
                 {"statistic": found.statistic, "p-value": found.pvalue}
             """, "SciPy stats.mood", """
                 m <- mood.test(Sepal.Width[Species == "versicolor"], Sepal.Width[Species == "virginica"])
                 list(statistic = unname(m$statistic), `p-value` = m$p.value)
             """),
    ]


def cases(Case):
    return (_summaries(Case) + _classic(Case) + _cumulants(Case) + _circular(Case) + _bins(Case) + _tests(Case)
            + _powers_and_distances(Case)
            + _sensitivity_and_censoring(Case) + _chapter_3(Case) + _chapter_4(Case) + _chapter_5(Case)
            + _chapter_6(Case))


# ---------------------------------------------------------------- the statistics book, chapter 6
SMOKERS_ROWS = """
    import pandas as pd
    rows = [{"group": str(g), "smoker": "yes"} for g, s in zip(data["group"], data["smokers"]) for _ in range(s)]
    rows += [{"group": str(g), "smoker": "no"} for g, s, n in zip(data["group"], data["smokers"], data["patients"])
             for _ in range(n - s)]
    t = sdata.table(pd.DataFrame(rows))
"""
SMOKERS_TABLE = """
    import numpy as np
    counts = np.array([data["smokers"], data["patients"] - data["smokers"]])   # yes, no as rows; groups as columns
"""
MTCARS_EXACT = """
    r = sdata.table(data).compare_counts_of("am", for_each_group_in="vs", test_method="{method}")
    {{"p-value": r.get_cell_at(row=0, column="p-value")}}
"""


def _chapter_6(Case):
    """The new underneath boxes of the statistics book, chapter 6 (the chi-square test of independence, Fisher's,
    Barnard's and Boschloo's tests, the G-test, the p-value from random tables, standardised residuals, the trend
    test, the Mantel-Haenszel method and Sison and Glaz's intervals), on Fleiss's smokers, mtcars, birthwt and
    Quetelet's chest sizes, against SciPy or statsmodels and R."""
    smokers = "smokers (Fleiss)"
    return [
        Case("table.compare_counts_of", "Fleiss's smokers: four groups of patients, the chi-square test of "
             "independence", smokers, "real data",
             ours=_code(SMOKERS_ROWS, """
                 r = t.compare_counts_of("smoker", for_each_group_in="group")
                 {"chi-square": r.get_cell_at(row=0, column="statistic"),
                  "p-value": r.get_cell_at(row=0, column="p-value"),
                  "Cramer's V": r.get_cell_at(row=0, column="effect size")}
             """),
             published={"chi-square": (12.6, 0.05, "R prop.test help (smokers): X-squared = 12.6"),
                        "p-value": (0.005585, 5e-7, "R prop.test help (smokers): p-value = 0.005585")},
             parent=_code(SMOKERS_TABLE, """
                 from scipy import stats
                 from scipy.stats.contingency import association
                 found = stats.chi2_contingency(counts)
                 {"chi-square": found.statistic, "p-value": found.pvalue,
                  "Cramer's V": association(counts, method="cramer")}
             """), parent_label="SciPy chi2_contingency and contingency.association", parent_tolerance=1e-10,
             r="""
                 t <- prop.test(smokers, patients)
                 list(`chi-square` = unname(t$statistic), `p-value` = t$p.value)
             """, r_tolerance=1e-10,
             note="A 2 x 4 table: no continuity correction, in R as in simplydata."),
        Case("table.compare_counts_of", "mtcars: gearbox by engine shape (2 x 2), Fisher's exact test", "mtcars",
             "real data", option='test_method="fisher"',
             ours=MTCARS_EXACT.format(method="fisher"),
             parent="""
                 import pandas as pd
                 from scipy import stats
                 {"p-value": stats.fisher_exact(pd.crosstab(data["vs"], data["am"]).to_numpy()).pvalue}
             """, parent_label="SciPy fisher_exact", parent_tolerance=1e-10,
             r="""
                 list(`p-value` = fisher.test(table(vs, am))$p.value)
             """, r_tolerance=1e-10),
        Case("table.compare_counts_of", "mtcars: gearbox by engine shape (2 x 2), Barnard's exact test", "mtcars",
             "real data", option='test_method="barnard"', ours_r=("Exact",),
             ours=MTCARS_EXACT.format(method="barnard"),
             parent="""
                 import pandas as pd
                 from scipy import stats
                 counts = pd.crosstab(data["am"], data["vs"]).to_numpy()   # the engine shapes as the columns
                 {"p-value": stats.barnard_exact(counts, pooled=True).pvalue}
             """, parent_label="SciPy barnard_exact(pooled=True), the groups as its columns", parent_tolerance=1e-6,
             r="""
                 list(`p-value` = Exact::exact.test(table(vs, am), method = "z-pooled", to.plot = FALSE)$p.value)
             """, r_packages=("Exact",), r_tolerance=1e-8),
        Case("table.compare_counts_of", "mtcars: gearbox by engine shape (2 x 2), Boschloo's exact test", "mtcars",
             "real data", option='test_method="boschloo"', ours_r=("Exact",),
             ours=MTCARS_EXACT.format(method="boschloo"),
             r="""
                 list(`p-value` = Exact::exact.test(table(vs, am), method = "boschloo", to.plot = FALSE)$p.value)
             """, r_packages=("Exact",), r_tolerance=1e-8,
             note="Not compared with SciPy: its boschloo_exact gives the two-sided p-value as twice the smaller "
                  "one-sided p-value (0.376 here), not R Exact's two-sided test (0.426)."),
        Case("table.compare_counts_of", "Fleiss's smokers: the G-test (likelihood ratio)", smokers, "real data",
             option='test_method="g"',
             ours=_code(SMOKERS_ROWS, """
                 r = t.compare_counts_of("smoker", for_each_group_in="group", test_method="g")
                 {"G": r.get_cell_at(row=0, column="statistic"), "p-value": r.get_cell_at(row=0, column="p-value")}
             """),
             parent=_code(SMOKERS_TABLE, """
                 from scipy import stats
                 found = stats.chi2_contingency(counts, lambda_="log-likelihood")
                 {"G": found.statistic, "p-value": found.pvalue}
             """), parent_label="SciPy chi2_contingency(lambda_=\"log-likelihood\")", parent_tolerance=1e-10,
             r="""
                 o <- rbind(smokers, patients - smokers)
                 e <- outer(rowSums(o), colSums(o)) / sum(o)
                 g <- 2 * sum(o * log(o / e))
                 list(G = g, `p-value` = pchisq(g, df = 3, lower.tail = FALSE))
             """, r_tolerance=1e-10,
             note="The R side writes out G = 2 sum(observed log(observed / expected)), as DescTools::GTest()."),
        Case("table.compare_counts_of", "Fleiss's smokers: the chi-square p-value from 9999 random tables",
             smokers, "real data", option='p_value_by="shuffling"',
             ours=_code(SMOKERS_ROWS, """
                 r = t.compare_counts_of("smoker", for_each_group_in="group", p_value_by="shuffling")
                 {"chi-square": r.get_cell_at(row=0, column="statistic"),
                  "p-value": r.get_cell_at(row=0, column="p-value")}
             """),
             parent=_code("""
                 import numpy as np
                 counts = np.array([data["patients"] - data["smokers"], data["smokers"]])   # no, yes as rows
             """, """
                 from scipy import stats
                 plain = stats.chi2_contingency(counts, correction=False)
                 found = stats.chi2_contingency(counts, correction=False, method=stats.MonteCarloMethod(
                     n_resamples=9999, rng=np.random.default_rng(1)))
                 {"chi-square": plain.statistic, "p-value": found.pvalue}
             """), parent_label="SciPy chi2_contingency(method=MonteCarloMethod(n_resamples=9999, seed 1))",
             parent_tolerance=1e-10,
             r="""
                 set.seed(1)
                 t <- chisq.test(rbind(smokers, patients - smokers), simulate.p.value = TRUE, B = 9999)
                 list(`p-value` = t$p.value, `p-value MCSE` = sqrt(t$p.value * (1 - t$p.value) / 9999))
             """, r_tolerance="4 mcse",
             note="R draws other random tables, so its p-value agrees within Monte Carlo error only."),
        Case("table.compare_counts_of", "Fleiss's smokers: the standardised residual of each cell", smokers,
             "real data", option='show="cells"',
             ours=_code(SMOKERS_ROWS, """
                 r = t.compare_counts_of("smoker", for_each_group_in="group", show="cells").as_pandas()
                 cell = lambda v, g: float(r.loc[(r["smoker"] == v) & (r["group"] == g), "standardised residual"].iloc[0])
                 {"yes, group 4": cell("yes", "4"), "yes, group 1": cell("yes", "1")}
             """),
             parent=_code(SMOKERS_TABLE, """
                 from statsmodels.stats.contingency_tables import Table
                 found = Table(counts.astype(float), shift_zeros=False).standardized_resids
                 {"yes, group 4": found[0, 3], "yes, group 1": found[0, 0]}
             """), parent_label="statsmodels Table(shift_zeros=False).standardized_resids", parent_tolerance=1e-10,
             r="""
                 s <- chisq.test(rbind(smokers, patients - smokers))$stdres
                 list(`yes, group 4` = unname(s[1, 4]), `yes, group 1` = unname(s[1, 1]))
             """, r_tolerance=1e-10),
        Case("table.compare_counts_of", "Fleiss's smokers: a trend in the percent of smokers across the four groups",
             smokers, "real data", option='test_method="trend"', ours_r=(),
             ours=_code(SMOKERS_ROWS, """
                 r = t.compare_counts_of("smoker", for_each_group_in="group", test_method="trend",
                                         in_order=["1", "2", "3", "4"])
                 {"chi-square": r.get_cell_at(row=0, column="statistic"),
                  "p-value": r.get_cell_at(row=0, column="p-value")}
             """),
             published={"chi-square": (8.2249, 5e-5, "R prop.trend.test help (smokers): X-squared = 8.2249"),
                        "p-value": (0.004132, 5e-7, "R prop.trend.test help (smokers): p-value = 0.004132")},
             r="""
                 t <- prop.trend.test(smokers, patients)
                 list(`chi-square` = unname(t$statistic), `p-value` = t$p.value)
             """, r_tolerance=1e-10),
        Case("table.compare_risks", "birthwt: low birth weight by smoking, allowing for race (Mantel-Haenszel)",
             "birthwt", "real data", option="allowing_for=",
             ours="""
                 import pandas as pd
                 d = pd.DataFrame({"low": data["low"].map({1: "yes", 0: "no"}),
                                   "smoke": data["smoke"].map({1: "smoker", 0: "non-smoker"}),
                                   "race": data["race"].astype(str)})
                 r = sdata.table(d).compare_risks("low", for_each_group_in="smoke", against="non-smoker",
                                                 allowing_for="race").as_pandas().set_index("measure")
                 {"odds ratio": r.loc["odds ratio allowing for race", "estimate"],
                  "low": r.loc["odds ratio allowing for race", "estimate 95 % CI low"],
                  "p-value": r.loc["odds ratio allowing for race", "p-value"]}
             """,
             parent="""
                 import pandas as pd
                 from statsmodels.stats.contingency_tables import StratifiedTable
                 tables = [pd.crosstab(part["smoke"], part["low"]).loc[[1, 0], [1, 0]].to_numpy()
                           for _, part in data.groupby("race")]
                 found = StratifiedTable(tables)
                 {"odds ratio": found.oddsratio_pooled, "low": found.oddsratio_pooled_confint(alpha=0.05)[0],
                  "p-value": found.test_null_odds(correction=True).pvalue}
             """, parent_label="statsmodels StratifiedTable", parent_tolerance=1e-10,
             r="""
                 m <- mantelhaen.test(table(factor(smoke, levels = c(1, 0)), factor(low, levels = c(1, 0)), race))
                 list(`odds ratio` = unname(m$estimate), low = m$conf.int[1], `p-value` = m$p.value)
             """, r_tolerance=1e-8,
             note="R mantelhaen.test() gives the same odds ratio and p-value; its interval is Robins, Breslow and "
                  "Greenland's, as statsmodels'."),
        Case("table.count_each", "Quetelet's chest sizes: the share of each girth, with Sison and Glaz's intervals",
             "Quetelet's chest sizes", "real data", option="interval=",
             ours="""
                 t = sdata.table(data)
                 t.repeat_each_row_by("count")
                 r = t.count_each("chest", in_percent=True, interval=95).as_pandas().set_index("chest")
                 {"40 low": r.loc[40, "percent 95 % CI low"], "40 high": r.loc[40, "percent 95 % CI high"],
                  "33 high": r.loc[33, "percent 95 % CI high"]}
             """,
             parent="""
                 from statsmodels.stats.proportion import multinomial_proportions_confint
                 ci = 100 * multinomial_proportions_confint(data["count"].to_numpy(), alpha=0.05, method="sison-glaz")
                 at = {c: i for i, c in enumerate(data["chest"])}
                 {"40 low": ci[at[40], 0], "40 high": ci[at[40], 1], "33 high": ci[at[33], 1]}
             """, parent_label="statsmodels multinomial_proportions_confint(method=\"sison-glaz\")",
             parent_tolerance=1e-10,
             r="""
                 ci <- 100 * DescTools::MultinomCI(count, conf.level = 0.95, method = "sisonglaz")
                 list(`40 low` = unname(ci[chest == 40, "lwr.ci"]), `40 high` = unname(ci[chest == 40, "upr.ci"]),
                      `33 high` = unname(ci[chest == 33, "upr.ci"]))
             """, r_packages=("DescTools",), r_tolerance=1e-6),
    ]
