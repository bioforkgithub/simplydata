"""Families for 100 %, batches 3-4 (approved by Manish 2026-11-28): the scipy.stats tests, summaries, bins, best powers,
distances, sensitivity and censored fits of plan section 2.2, each next to the SciPy code that does the same job."""

from . import Entry

TOLD = "simplydata also says the answer in a sentence, with the method it used."
TESTED = "simplydata also prints the answer in words, with the test it used, and gives back a one-row result table."
PAIRS = "simplydata also prints the answer in words, with the test it used, and gives back a table with one row per pair."


def _summary(option, measure, call, data="marks", column="marks", tolerance=1e-12, choices=(), also=TOLD,
             needs=()):
    """An entry for a find_summary_of(show=) measure: the measure of one column against one SciPy call."""
    return Entry(
        word="table.find_summary_of",
        option=option,
        data=data,
        needs=needs,
        ours=f"""
            table = sdata.get_example("{data}")
            summary = table.find_summary_of("{column}", show=["{measure}"])
            summary.get_cell_at(row=0, column="{measure}")
        """,
        code={"SciPy": f"""
            import pandas as pd
            from scipy import stats
            df = pd.read_csv("{data}.csv")
            # find_summary_of("{column}", show=["{measure}"])
            values = df["{column}"].dropna().to_numpy(dtype=float)
            {call}
        """},
        compare="value",
        tolerance=tolerance,
        choices=choices,
        also=also,
    )


def _test(word, option, ours, call, data="marks", setup="", field="p-value", tolerance=1e-12, choices=(), also=TESTED):
    """An entry for a new test_method= value: one number of the result table against SciPy."""
    return Entry(
        word=word,
        option=option,
        data=data,
        ours=f"""
            table = sdata.get_example("{data}")
            {ours}
            result.get_cell_at(row=0, column="{field}")
        """,
        code={"SciPy": f"""
            import pandas as pd
            from scipy import stats
            df = pd.read_csv("{data}.csv")
            {setup}
            {call}
        """},
        compare="value",
        tolerance=tolerance,
        choices=choices,
        also=also,
    )


MATHS = 'table.keep_rows_where("subject", is_equal_to="Maths")'
MATHS_DF = 'maths = df[df["subject"] == "Maths"]'
TWO_CLASSES = ('table.keep_rows_where("subject", is_equal_to="Maths")\n'
               '            table.keep_rows_where("class", is_one_of=["A", "B"])')
TWO_DF = ('maths = df[df["subject"] == "Maths"]\n'
          '            a, b = (maths.loc[maths["class"] == g, "marks"].dropna() for g in ("A", "B"))')

ENTRIES = [
    # ---------------------------------------------------------------- find_summary_of: the scipy.stats measures
    _summary('show="geometric standard deviation"', "geometric standard deviation",
             "stats.gstd(values)                                    # (1)",
             choices=("the standard deviation of the logs with n - 1 (SciPy's default ddof=1), as R exp(sd(log(x)));"
                      " only for numbers above 0.",)),
    _summary('show="power mean p"', "power mean 3", "stats.pmean(values, 3)"),
    _summary('show="cumulant k"', "cumulant 2",
             "stats.kstat(values, 2)                                # (1)",
             choices=("the unbiased estimate of the cumulant (k-statistic); \"cumulant variance 2\" gives its "
                      "variance (SciPy kstatvar).",)),
    _summary('show="cumulant variance k"', "cumulant variance 2", "stats.kstatvar(values, 2)"),
    _summary('show="l-moment k"', "l-moment 3",
             "stats.lmoment(values, order=3, standardize=False)      # (1)",
             choices=("the L-moment lambda_k itself (standardize=False); \"l-skewness\" and \"l-kurtosis\" are the "
                      "ratios tau_3 and tau_4, SciPy's default and R lmom::samlmu's.",)),
    _summary('show="central moment k"', "central moment 3",
             "stats.moment(values, order=3)                          # (1)",
             choices=("divided by n, around the average (SciPy moment's center=None).",)),
    _summary('show="expectile p"', "expectile 90",
             "stats.expectile(values, alpha=0.9)                     # (1)",
             choices=("written in percent, as percentile 90: expectile 90 is alpha = 0.9.",)),
    _summary('show="average between a and b"', "average between 40 and 80",
             "stats.tmean(values, (40, 80))                          # (1)",
             choices=("both limits included (SciPy's inclusive=(True, True)); the standard deviation, variance "
                      "and standard error the same with n - 1 (tstd, tvar, tsem).",)),
    _summary('show="smallest from a"', "smallest from 50",
             "stats.tmin(values, lowerlimit=50)                      # (1)",
             choices=("the limit included; \"biggest up to 80\" is SciPy tmax(upperlimit=80).",)),
    _summary('show="circular average"', "circular average in degrees",
             "stats.circmean(values, high=360, low=0)                # (1)",
             choices=("angles from 0 to 360 with \"in degrees\" (2 pi \"in radians\", 24 \"in hours\"; a circular "
                      "measure without its unit is refused); circstd and circvar the same.",)),
    _summary('show="differential entropy"', "differential entropy",
             "stats.differential_entropy(values)                     # (1)",
             choices=("SciPy's automatic estimator (van Es up to 10 values, Ebrahimi from 11 to 1000, Vasicek "
                      "above 1000).",)),
    _summary('show="percentile rank v"', "percentile rank 70",
             "float(stats.estimated_cdf(values, 70)) * 100           # (1)",
             choices=("the inverse of \"percentile p\" (R type 7, SciPy method=\"linear\"), in percent.",),
             needs=("scipy 1.18",)),
    _summary('show="percent at or below v"', "percent at or below 70",
             'stats.percentileofscore(values, 70, kind="weak")      # (1)',
             choices=("the values at or below 70 count (kind=\"weak\"), so it is a plain share in percent.",)),
    _summary('show="sigma-clipped average"', "sigma-clipped average",
             "stats.sigmaclip(values).clipped.mean()                 # (1)",
             choices=("values more than 4 standard deviations from the average are cut, again until none is "
                      "(SciPy's default low=4, high=4); \"sigma-clipped average 3\" cuts at 3.",)),
    # ---------------------------------------------------------------- find_summary_of: the classic measures, one tested
    # example each, whose choices are those of BASIS["table.find_summary_of"] (the statistics book, chapter 1, takes
    # its code from here)
    _summary('show="geometric mean"', "geometric mean", "stats.gmean(values)"),
    _summary('show="harmonic mean"', "harmonic mean", "stats.hmean(values)"),
    _summary('show="skewness"', "skewness", "stats.skew(values, bias=False)"),
    _summary('show="kurtosis"', "kurtosis", "stats.kurtosis(values, bias=False)"),
    _summary('show="coefficient of variation"', "coefficient of variation",
             "stats.variation(values, ddof=1)"),
    _summary('show="median absolute deviation"', "median absolute deviation",
             "stats.median_abs_deviation(values) * 1.4826"),
    Entry(
        word="table.find_summary_of",
        option='show="trimmed average"',
        data="marks",
        ours="""
            table = sdata.get_example("marks")
            summary = table.find_summary_of("marks", show=["average", "trimmed average"])
            summary.get_cell_at(row=0, column="trimmed average 10 %")
        """,
        code={"SciPy": """
            import pandas as pd
            from scipy import stats
            df = pd.read_csv("marks.csv")
            # find_summary_of("marks", show=["average", "trimmed average"])
            values = df["marks"].dropna().to_numpy(dtype=float)
            stats.trim_mean(values, 0.1)
        """},
        compare="value",
        tolerance=1e-12,
        also=TOLD,
    ),
    Entry(
        word="table.find_summary_of",
        option='show="winsorised average"',
        data="marks",
        ours="""
            table = sdata.get_example("marks")
            summary = table.find_summary_of("marks", show=["average", "winsorised average"])
            summary.get_cell_at(row=0, column="winsorised average 20 %")
        """,
        code={"SciPy": """
            import pandas as pd
            from scipy import stats
            df = pd.read_csv("marks.csv")
            # find_summary_of("marks", show=["average", "winsorised average"])
            values = df["marks"].dropna().to_numpy(dtype=float)
            stats.mstats.winsorize(values, limits=(0.2, 0.2)).mean()
        """},
        compare="value",
        tolerance=1e-12,
        also=TOLD,
    ),
    Entry(
        word="table.find_percentile_of",
        option="test_method=",
        data="marks",
        ours="""
            table = sdata.get_example("marks")
            table.find_percentile_of("marks", 90)
            table.find_percentile_of("marks", 90, test_method=6)
        """,
        code={"NumPy": """
            import numpy as np
            import pandas as pd
            df = pd.read_csv("marks.csv")
            # find_percentile_of("marks", 90, test_method=6)
            values = df["marks"].dropna().to_numpy(dtype=float)
            np.percentile(values, 90, method="weibull")
        """},
        compare="value",
        tolerance=1e-12,
        also=TOLD,
    ),
    # ---------------------------------------------------------------- find_summary_of(in_bins_of=)
    Entry(
        word="table.find_summary_of",
        option="in_bins_of=",
        data="marks",
        ours="""
            table = sdata.get_example("marks")
            summary = table.find_summary_of("marks", show=["average"], in_bins_of={"hours": 2})
            summary.get_cell_at(row=1, column="average")
        """,
        code={"SciPy": """
            import numpy as np
            import pandas as pd
            from scipy import stats
            df = pd.read_csv("marks.csv").dropna(subset=["marks", "hours"])
            # find_summary_of("marks", show=["average"], in_bins_of={"hours": 2})
            edges = np.arange(0, 12, 2)                            # (1)
            found = stats.binned_statistic(df["hours"], df["marks"], "mean", bins=edges)
            found.statistic[1]                                     # (2)
        """},
        compare="value",
        tolerance=1e-12,
        choices=("bins 2 wide from the multiple of 2 at or below the smallest value to the first at or above the "
                 "biggest; a bin holds its lower edge, the last one its upper edge too (as binned_statistic).",
                 "bins with no values are left out, where SciPy gives an empty number (NaN).",),
        also="Each row names its bin (\"hours from\", \"hours to\"); every find_summary_of measure works per bin, and "
             "two columns or more make bins of each (binned_statistic_2d, binned_statistic_dd).",
    ),
    Entry(
        word="table.find_summary_of",
        option="in_bins_of= two columns",
        data="marks",
        ours="""
            table = sdata.get_example("marks")
            summary = table.find_summary_of("marks", show=["average"], in_bins_of={"hours": 5, "height": 20})
            summary.get_cell_at(row=0, column="average")
        """,
        code={"SciPy": """
            import numpy as np
            import pandas as pd
            from scipy import stats
            df = pd.read_csv("marks.csv").dropna(subset=["marks", "hours", "height"])
            # find_summary_of("marks", show=["average"], in_bins_of={"hours": 5, "height": 20})
            low = np.floor(df["height"].min() / 20) * 20
            edges = [np.arange(0, 15, 5), np.arange(low, df["height"].max() + 20, 20)]   # (1)
            found = stats.binned_statistic_2d(df["hours"], df["height"], df["marks"], "mean", bins=edges)
            found.statistic[~np.isnan(found.statistic)][0]          # (2)
        """},
        compare="value",
        tolerance=1e-12,
        choices=("each column cut as with one column: bins 5 and 20 wide from a multiple of the width.",
                 "the rows go bin after bin of the first column, then of the second, the empty bins left out.",),
        also=TOLD,
    ),
    Entry(
        word="table.find_summary_of",
        option='show="running count"',
        data="marks",
        ours="""
            table = sdata.get_example("marks")
            summary = table.find_summary_of("hours", show=["running count"], in_bins_of={"hours": 2})
            summary.get_cell_at(row=2, column="running count")
        """,
        code={"SciPy": """
            import pandas as pd
            from scipy import stats
            df = pd.read_csv("marks.csv")
            # find_summary_of("hours", show=["running count"], in_bins_of={"hours": 2})
            found = stats.cumfreq(df["hours"].dropna(), numbins=5, defaultreallimits=(0, 10))   # (1)
            found.cumcount[2]
        """},
        compare="value",
        tolerance=0.0,
        choices=("the counts of the bins of in_bins_of= added up in their order; \"share of values\" gives each "
                 "bin's share instead (SciPy relfreq).",),
        also=TOLD,
    ),
    Entry(
        word="table.find_summary_of",
        option='show="share of values"',
        data="marks",
        ours="""
            table = sdata.get_example("marks")
            summary = table.find_summary_of("hours", show=["share of values"], in_bins_of={"hours": 2})
            summary.get_cell_at(row=3, column="share of values")
        """,
        code={"SciPy": """
            import pandas as pd
            from scipy import stats
            df = pd.read_csv("marks.csv")
            # find_summary_of("hours", show=["share of values"], in_bins_of={"hours": 2})
            found = stats.relfreq(df["hours"].dropna(), numbins=5, defaultreallimits=(0, 10))   # (1)
            found.frequency[3]
        """},
        compare="value",
        tolerance=1e-12,
        choices=("each bin's count divided by all the values in the bins.",),
        also=TOLD,
    ),
    # ---------------------------------------------------------------- new test_method= values
    _test("table.compare_averages_of", 'test_method="wilcoxon rank sum"',
          TWO_CLASSES + '\n            result = table.compare_averages_of("marks", for_each_group_in="class", '
                        'test_method="wilcoxon rank sum")',
          "stats.ranksums(a, b).pvalue                              # (1)",
          setup=TWO_DF + "\n            # compare_averages_of(\"marks\", for_each_group_in=\"class\", "
                         "test_method=\"wilcoxon rank sum\")",
          choices=("the rank sum against the normal curve, with no continuity correction and no allowance for ties "
                   "(SciPy ranksums); test_method=\"mann-whitney\" is exact for small groups.",)),
    _test("table.compare_averages_of", 'test_method="baumgartner-weiss-schindler"',
          TWO_CLASSES + '\n            result = table.compare_averages_of("marks", for_each_group_in="class", '
                        'test_method="baumgartner-weiss-schindler")',
          "stats.bws_test(a, b, method=shuffles).pvalue             # (1)",
          setup=TWO_DF + "\n            # compare_averages_of(\"marks\", for_each_group_in=\"class\", "
                         "test_method=\"baumgartner-weiss-schindler\")\n"
                         "            import numpy as np\n"
                         "            rng = np.random.default_rng(1)\n"
                         "            shuffles = stats.PermutationMethod(n_resamples=9999, rng=rng)",
          choices=("the p-value from shuffling the group labels: every way when there are fewer than 9999, "
                   "otherwise 9999 random ways with seed 1.",)),
    _test("table.compare_shapes_of", 'test_method="cramer-von mises"',
          TWO_CLASSES + '\n            result = table.compare_shapes_of("marks", for_each_group_in="class", '
                        'test_method="cramer-von mises")',
          "stats.cramervonmises_2samp(a, b).pvalue                  # (1)",
          setup=TWO_DF + "\n            # compare_shapes_of(\"marks\", for_each_group_in=\"class\", "
                         "test_method=\"cramer-von mises\")",
          choices=("SciPy's method=\"auto\": exact when both groups have 20 values or fewer.",)),
    _test("table.compare_shapes_of", 'test_method="epps-singleton"',
          TWO_CLASSES + '\n            result = table.compare_shapes_of("marks", for_each_group_in="class", '
                        'test_method="epps-singleton")',
          "stats.epps_singleton_2samp(a, b).pvalue                  # (1)",
          setup=TWO_DF + "\n            # compare_shapes_of(\"marks\", for_each_group_in=\"class\", "
                         "test_method=\"epps-singleton\")",
          choices=("SciPy's two points t = (0.4, 0.8) and its small-sample correction.",)),
    _test("table.compare_shape_to", 'test_method="skewness"',
          MATHS + '\n            result = table.compare_shape_to("marks", "normal", test_method="skewness")',
          "stats.skewtest(maths[\"marks\"].dropna()).pvalue         # (1)",
          setup=MATHS_DF + '\n            # compare_shape_to("marks", "normal", test_method="skewness")',
          choices=("D'Agostino's test of the skewness alone, from 8 values (as SciPy skewtest).",)),
    _test("table.compare_shape_to", 'test_method="kurtosis"',
          MATHS + '\n            result = table.compare_shape_to("marks", "normal", test_method="kurtosis")',
          "stats.kurtosistest(maths[\"marks\"].dropna()).pvalue     # (1)",
          setup=MATHS_DF + '\n            # compare_shape_to("marks", "normal", test_method="kurtosis")',
          choices=("the Anscombe-Glynn test of the kurtosis alone (SciPy kurtosistest; its warning below 20 values "
                   "is left out).",)),
    _test("table.compare_counts_to", 'test_method="g"',
          'result = table.compare_counts_to("breakfast", expected={"yes": 0.6, "no": 0.4}, test_method="g")',
          'stats.power_divergence(seen, seen.sum() * shares, lambda_="log-likelihood").pvalue   # (1)',
          data="school",
          setup='# compare_counts_to("breakfast", expected={"yes": 0.6, "no": 0.4}, test_method="g")\n'
                '            counts = df["breakfast"].value_counts()\n'
                '            seen = counts[["no", "yes"]].to_numpy(float)\n'
                "            shares = pd.Series([0.4, 0.6]).to_numpy()",
          choices=("the G-test (lambda_=\"log-likelihood\"); \"freeman-tukey\", \"neyman\", \"modified g\" and "
                   "\"cressie-read\" are the other lambda_ values of power_divergence.",)),
    _test("table.compare_spreads_of", 'test_method="o\'brien"',
          MATHS + '\n            result = table.compare_spreads_of("marks", for_each_group_in="class", '
                  "test_method=\"o'brien\")",
          "stats.f_oneway(*stats.obrientransform(*groups)).pvalue  # (1)",
          setup=MATHS_DF + "\n            # compare_spreads_of(\"marks\", for_each_group_in=\"class\", "
                           "test_method=\"o'brien\")\n"
                           '            groups = [g["marks"].dropna() for _, g in maths.groupby("class")]',
          choices=("the one-way ANOVA of O'Brien's scores, whose group averages are the group variances.",)),
    Entry(
        word="table.find_correlation_between",
        option='test_method="chatterjee xi"',
        data="marks",
        ours="""
            table = sdata.get_example("marks")
            table.keep_rows_where("subject", is_equal_to="Maths")
            table.find_correlation_between("hours", "marks", test_method="chatterjee xi")
        """,
        code={"SciPy": """
            import pandas as pd
            from scipy import stats
            df = pd.read_csv("marks.csv")
            # find_correlation_between("hours", "marks", test_method="chatterjee xi")
            maths = df[df["subject"] == "Maths"].dropna(subset=["hours", "marks"])
            stats.chatterjeexi(maths["hours"], maths["marks"]).statistic   # (1)
        """},
        compare="value",
        tolerance=1e-12,
        choices=("xi of the second column given the first (it is not symmetric); ties broken as SciPy does, "
                 "y_continuous=False.",),
        also="simplydata also prints the p-value and what xi measures.",
    ),
    Entry(
        word="table.find_correlation_between",
        option='test_method="weighted kendall"',
        data="marks",
        ours="""
            table = sdata.get_example("marks")
            table.keep_rows_where("subject", is_equal_to="Maths")
            table.find_correlation_between("hours", "marks", test_method="weighted kendall")
        """,
        code={"SciPy": """
            import pandas as pd
            from scipy import stats
            df = pd.read_csv("marks.csv")
            # find_correlation_between("hours", "marks", test_method="weighted kendall")
            maths = df[df["subject"] == "Maths"].dropna(subset=["hours", "marks"])
            stats.weightedtau(maths["hours"], maths["marks"]).statistic    # (1)
        """},
        compare="value",
        tolerance=1e-12,
        choices=("SciPy's hyperbolic weights, ranked by both columns (rank=True).",),
        also=TOLD,
    ),
    Entry(
        word="table.find_correlation_between",
        option='test_method="multiscale graph"',
        data="marks",
        ours="""
            table = sdata.get_example("marks")
            table.keep_rows_where("subject", is_equal_to="Maths")
            table.find_correlation_between("hours", "marks", test_method="multiscale graph")
        """,
        code={"SciPy": """
            import numpy as np
            import pandas as pd
            from scipy import stats
            df = pd.read_csv("marks.csv")
            # find_correlation_between("hours", "marks", test_method="multiscale graph")
            maths = df[df["subject"] == "Maths"].dropna(subset=["hours", "marks"])
            x, y = maths["hours"].to_numpy(), maths["marks"].to_numpy()
            stats.multiscale_graphcorr(x, y, reps=1000, random_state=np.random.default_rng(1)).statistic   # (1)
        """},
        compare="value",
        tolerance=1e-10,
        choices=("1000 shuffles for the p-value, seed 1 (printed).",),
        also="simplydata also prints the p-value.",
    ),
    _test("table.compare_rates", 'test_method="e-test"',
          'result = table.compare_rates("infections", time="patient_days", for_each_group_in="ward", '
          'against="ward A", test_method="e-test")',
          "stats.poisson_means_test(k1, n1, k2, n2).pvalue          # (1)",
          data="clinic",
          setup='# compare_rates("infections", time="patient_days", for_each_group_in="ward", test_method="e-test")\n'
                '            sums = df.groupby("ward")[["infections", "patient_days"]].sum()\n'
                '            (k1, n1), (k2, n2) = sums.loc["ward B"], sums.loc["ward A"]',
          choices=("the other group against against=, with diff=0 (equal rates).",)),
    Entry(
        word="table.find_interval_of",
        option='test_method="bayesian"',
        data="marks",
        ours="""
            table = sdata.get_example("marks")
            table.keep_rows_where("subject", is_equal_to="Maths")
            interval = table.find_interval_of("marks", "average", test_method="bayesian")
            interval.get_cell_at(row=0, column="marks 95 % CI low")
        """,
        code={"SciPy": """
            import pandas as pd
            from scipy import stats
            df = pd.read_csv("marks.csv")
            df = df[df["subject"] == "Maths"]                       # one row per child
            # find_interval_of("marks", "average", test_method="bayesian")
            average, variance, spread = stats.bayes_mvs(df["marks"].dropna(), alpha=0.95)
            average.minmax[0]                                       # (1)
        """},
        compare="value",
        tolerance=1e-12,
        choices=("Jeffreys' uninformative prior, as SciPy bayes_mvs; \"variance\" and \"standard deviation\" take "
                 "its other two parts.",),
        also=TOLD,
    ),
    Entry(
        word="table.combine_studies",
        option="p_values=",
        ours="""
            table = sdata.table({"study": ["trial 1", "trial 2", "trial 3", "trial 4", "trial 5", "trial 6"],
                                 "p-value": [0.08, 0.12, 0.06, 0.30, 0.07, 0.15]})
            result = table.combine_studies(names="study", p_values="p-value", test_method="fisher")
            result.get_cell_at(row=0, column="p-value")
        """,
        code={"SciPy": """
            import pandas as pd
            from scipy import stats
            df = pd.DataFrame({"study": ["trial 1", "trial 2", "trial 3", "trial 4", "trial 5", "trial 6"],
                               "p-value": [0.08, 0.12, 0.06, 0.30, 0.07, 0.15]})
            # combine_studies(names="study", p_values="p-value", test_method="fisher")
            stats.combine_pvalues(df["p-value"], method="fisher").pvalue   # (1)
        """},
        compare="value",
        tolerance=1e-12,
        choices=("Fisher's method when test_method= is left out (\"stouffer\", \"pearson\", \"tippett\" and "
                 "\"mudholkar-george\" are SciPy's others); no R needed.",),
        also=TESTED,
    ),
    # ---------------------------------------------------------------- find_best_power_of
    Entry(
        word="table.find_best_power_of",
        option='show="log-likelihood"',
        data="clinic",
        ours="""
            table = sdata.get_example("clinic")
            powers = table.find_best_power_of("crp", show="log-likelihood")
            powers.get_cell_at(row=20, column="log-likelihood")
        """,
        code={"SciPy": """
            import pandas as pd
            from scipy import stats
            df = pd.read_csv("clinic.csv")
            # find_best_power_of("crp", show="log-likelihood")
            stats.boxcox_llf(0.0, df["crp"].dropna())               # (1)
        """},
        compare="value",
        tolerance=1e-12,
        choices=("the powers -2 to 2 in steps of 0.1 (row 20 is power 0, the log); yeojohnson_llf with "
                 "test_method=\"yeo-johnson\".",),
        also=TOLD,
    ),
    Entry(
        word="table.find_best_power_of",
        option='show="normal plot correlation"',
        data="clinic",
        ours="""
            table = sdata.get_example("clinic")
            powers = table.find_best_power_of("crp", show="normal plot correlation")
            powers.get_cell_at(row=30, column="normal plot correlation")
        """,
        code={"SciPy": """
            import pandas as pd
            from scipy import stats
            df = pd.read_csv("clinic.csv")
            # find_best_power_of("crp", show="normal plot correlation")
            powers, found = stats.boxcox_normplot(df["crp"].dropna(), -2, 2, N=41)   # (1)
            found[30]
        """},
        compare="value",
        tolerance=1e-12,
        choices=("41 powers from -2 to 2 (SciPy N=41); yeojohnson_normplot with test_method=\"yeo-johnson\" and "
                 "ppcc_plot of the Tukey lambda shape with test_method=\"tukey lambda\".",),
        also=TOLD,
    ),
    Entry(
        word="table.find_best_power_of",
        option='show="best by normal plot"',
        data="clinic",
        ours="""
            table = sdata.get_example("clinic")
            best = table.find_best_power_of("crp", show="best by normal plot")
            best.get_cell_at(row=0, column="power")
        """,
        code={"SciPy": """
            import pandas as pd
            from scipy import stats
            df = pd.read_csv("clinic.csv")
            # find_best_power_of("crp", show="best by normal plot")
            stats.boxcox_normmax(df["crp"].dropna(), method="pearsonr")   # (1)
        """},
        compare="value",
        tolerance=1e-9,
        choices=("the Box-Cox power with the straightest normal probability plot; show=\"power\" (the default) is "
                 "the one by maximum likelihood.",),
        also=TOLD,
    ),
    Entry(
        word="table.find_best_power_of",
        option='test_method="tukey lambda"',
        data="clinic",
        ours="""
            table = sdata.get_example("clinic")
            best = table.find_best_power_of("crp", test_method="tukey lambda")
            best.get_cell_at(row=0, column="lambda")
        """,
        code={"SciPy": """
            import pandas as pd
            from scipy import stats
            df = pd.read_csv("clinic.csv")
            # find_best_power_of("crp", test_method="tukey lambda")
            stats.ppcc_max(df["crp"].dropna())                       # (1)
        """},
        compare="value",
        tolerance=1e-9,
        choices=("the Tukey lambda shape (SciPy's default dist=\"tukeylambda\") whose probability plot correlation "
                 "is biggest.",),
        also="simplydata also says which usual shape the lambda is close to (Cauchy, logistic, normal, uniform).",
    ),
    # ---------------------------------------------------------------- compare_distributions_for(show=)
    Entry(
        word="table.compare_distributions_for",
        option='show="wasserstein distance"',
        data="marks",
        ours="""
            table = sdata.get_example("marks")
            result = table.compare_distributions_for("marks", for_each_group_in="class", show="wasserstein distance")
            result.get_cell_at(row=0, column="wasserstein distance")
        """,
        code={"SciPy": """
            import pandas as pd
            from scipy import stats
            df = pd.read_csv("marks.csv").dropna(subset=["marks"])
            # compare_distributions_for("marks", for_each_group_in="class", show="wasserstein distance")
            a, b = (df.loc[df["class"] == g, "marks"] for g in ("A", "B"))   # (1)
            stats.wasserstein_distance(a, b)
        """},
        compare="value",
        tolerance=1e-12,
        choices=("one row per pair of groups, in sorted order (A and B first); a list of columns uses "
                 "wasserstein_distance_nd.",),
        also=TOLD,
    ),
    Entry(
        word="table.compare_distributions_for",
        option='show="energy distance"',
        data="marks",
        ours="""
            table = sdata.get_example("marks")
            result = table.compare_distributions_for("marks", for_each_group_in="class", show="energy distance")
            result.get_cell_at(row=2, column="energy distance")
        """,
        code={"SciPy": """
            import pandas as pd
            from scipy import stats
            df = pd.read_csv("marks.csv").dropna(subset=["marks"])
            # compare_distributions_for("marks", for_each_group_in="class", show="energy distance")
            b, c = (df.loc[df["class"] == g, "marks"] for g in ("B", "C"))   # (1)
            stats.energy_distance(b, c)
        """},
        compare="value",
        tolerance=1e-12,
        choices=("the pairs in sorted order: A and B, A and C, then B and C (row 2).",),
        also=TOLD,
    ),
    # ---------------------------------------------------------------- the new word and the censored fit
    Entry(
        word="sdata.find_sensitivity_of",
        ours="""
            answer = sdata.find_sensitivity_of("a * x**2 + b", ranges={"a": [0, 1], "b": [0, 5], "x": [0, 2]})
            answer.get_cell_at(row=2, column="total index")
        """,
        code={"SciPy": """
            import numpy as np
            from scipy import stats
            # find_sensitivity_of("a * x**2 + b", ranges={"a": [0, 1], "b": [0, 5], "x": [0, 2]})
            def formula(p):                                       # (1): a, x, b
                return (p[0] * p[1] ** 2 + p[2]).reshape(1, -1)
            dists = [stats.uniform(0, 1), stats.uniform(0, 2), stats.uniform(0, 5)]
            found = stats.sobol_indices(func=formula, n=1024, dists=dists, rng=np.random.default_rng(1))   # (2)
            found.total_order.ravel()[2]
        """},
        compare="value",
        tolerance=1e-12,
        choices=("the names in the order they first turn up in the formula, each spread evenly over its range.",
                 "1024 points in each base sample and seed 1 unless how_many= and with_seed= say otherwise.",),
        also="simplydata also names the input that matters most and gives a table with both indices per input.",
    ),
    Entry(
        word="table.fit_distribution_to",
        option="censored_by=",
        data="trial",
        ours="""
            table = sdata.get_example("trial")
            table.add_group_column("still_alive", rules={'died == "no"': "yes"}, otherwise="no")
            fit = table.fit_distribution_to("days", "weibull", censored_by="still_alive")
            fit.find_percentile(50)
        """,
        code={"SciPy": """
            import pandas as pd
            from scipy import stats
            df = pd.read_csv("trial.csv")
            # fit_distribution_to("days", "weibull", censored_by="still_alive")
            seen, alive = df.loc[df["died"] == "yes", "days"], df.loc[df["died"] == "no", "days"]
            data = stats.CensoredData(uncensored=seen, right=alive)          # (1)
            shape, _, scale = stats.weibull_min.fit(data, floc=0)            # (2)
            stats.weibull_min(shape, scale=scale).ppf(0.5)                  # the middle value
        """},
        compare="value",
        tolerance=1e-4,
        choices=("the rows where censored_by= says yes are right-censored: their value is only a lower limit.",
                 "no location for the Weibull, as R; simplydata polishes SciPy's search, so the two agree to about "
                 "5 digits.",),
        also="The column still_alive is made first: table.add_group_column(\"still_alive\", rules={'died == \"no\"': "
             "\"yes\"}, otherwise=\"no\"). "
             "simplydata also gives the log-likelihood and AIC and says how many values were censored; it gives no "
             "standard errors for a censored fit (no package it uses gives them).",
    ),
]


MATHS_X = """
    import pandas as pd
    df = pd.read_csv("marks.csv")
    x = df.loc[df["subject"] == "Maths", "marks"].dropna().to_numpy(dtype=float)   # the 18 Maths marks
"""

# ---------------------------------------------------------------- the statistics book, chapter 3: one tested example for
# each method of the chapter that had none (samples, confidence intervals and tests of one column); the choices are those
# of the word's own BASIS entry
ENTRIES += [
    Entry(
        word="table.find_summary_of",
        option='show="standard error"',
        data="marks",
        ours="""
            table = sdata.get_example("marks")
            table.keep_rows_where("subject", is_equal_to="Maths")
            summary = table.find_summary_of("marks", show=["average", "standard error", "confidence interval"])
            summary.get_cell_at(row=0, column="standard error")
        """,
        code={"SciPy": """
            import pandas as pd
            from scipy import stats
            df = pd.read_csv("marks.csv")
            maths = df[df["subject"] == "Maths"]                     # one row per child
            # find_summary_of("marks", show=["average", "standard error", "confidence interval"])
            values = maths["marks"].dropna().to_numpy(dtype=float)
            stats.sem(values)
        """},
        compare="value",
        tolerance=1e-12,
        also="simplydata also prints the average and its 95 % t interval (\"confidence interval\", as R t.test()) in "
             "a sentence.",
    ),
    Entry(
        word="table.find_interval_of",
        option='summary="standard deviation"',
        data="marks",
        ours="""
            table = sdata.get_example("marks")
            table.keep_rows_where("subject", is_equal_to="Maths")
            table.find_interval_of("marks", "standard deviation")
        """,
        code={"SciPy": """
            import numpy as np
            import pandas as pd
            from scipy import stats
            df = pd.read_csv("marks.csv")
            df = df[df["subject"] == "Maths"].reset_index(drop=True)   # one row per child
            # find_interval_of("marks", "standard deviation")
            x = df["marks"].dropna().to_numpy(dtype=float)
            ci = stats.bootstrap((x,), lambda v: np.std(v, ddof=1), n_resamples=9999,
                                 method="BCa", vectorized=False,
                                 rng=np.random.default_rng(1)).confidence_interval
            pd.DataFrame({"marks": [np.std(x, ddof=1)], "marks 95 % CI low": [ci.low],
                          "marks 95 % CI high": [ci.high], "count": [len(x)]})
        """},
        compare="table",
        tolerance=1e-12,
        also="simplydata also prints the interval in a sentence, with a note below 20 values; the standard "
             "deviation is the one with n - 1, as find_standard_deviation_of().",
    ),
    Entry(
        word="table.compare_average_to",
        option='test_method="z"',
        data="marks",
        ours="""
            table = sdata.get_example("marks")
            table.keep_rows_where("subject", is_equal_to="Maths")
            table.compare_average_to("marks", 60, test_method="z", standard_deviation=15)
        """,
        code={
            "R": """
                # compare_average_to("marks", 60, test_method="z", standard_deviation=15)
                # x: the 18 Maths marks
                z <- BSDA::z.test(x, mu = 60, sigma.x = 15)
                list(z = unname(z$statistic), p = z$p.value, average = mean(x), n = length(x),
                     low = z$conf.int[1], high = z$conf.int[2])
            """,
            "SciPy": """
                import numpy as np
                from scipy import stats
                z_scipy = (average - 60) / (15 / np.sqrt(n))                 # the known 15, not the data's spread
                p_scipy = 2 * stats.norm.sf(abs(z_scipy))                    # the same as R's z and p
                {"statistic": z, "p-value": p,
                 "average 95 % CI low": low, "average 95 % CI high": high}
            """,
        },
        r_inputs=MATHS_X,
        r_packages=("BSDA",),
        compare="result",
        fields=("statistic", "p-value", "average 95 % CI low", "average 95 % CI high"),
        tolerance=1e-9,
        python_note="statsmodels ztest uses the standard deviation of the values, not a known one, so the test "
                    "comes from R BSDA::z.test(); SciPy's normal distribution gives the same z and p-value.",
        also="simplydata also prints the average, the interval and the test in sentences.",
    ),
    Entry(
        word="table.compare_percent_to",
        option='interval_by="wilson"',
        data="school",
        ours="""
            table = sdata.get_example("school")
            table.compare_percent_to("passed", value="yes", percent=50, interval_by="wilson")
        """,
        code={"SciPy": """
            import pandas as pd
            from scipy import stats
            df = pd.read_csv("school.csv")
            # compare_percent_to("passed", value="yes", percent=50, interval_by="wilson")
            passed = df["passed"].dropna()
            hits, n = int((passed == "yes").sum()), len(passed)
            res = stats.binomtest(hits, n, 0.5)
            ci = res.proportion_ci(confidence_level=0.95, method="wilson")
            {"p-value": res.pvalue, "percent 95 % CI low": ci.low * 100, "percent 95 % CI high": ci.high * 100}
        """},
        compare="result",
        fields=("p-value", "percent 95 % CI low", "percent 95 % CI high"),
        tolerance=1e-10,
        also="The test stays the exact binomial test; only the interval changes (Wilson's, as R prop.test(correct = "
             "FALSE)). " + TESTED,
    ),
    Entry(
        word="table.compare_shape_to",
        option='shape="lognormal"',
        data="shop",
        ours="""
            table = sdata.get_example("shop")
            table.compare_shape_to("sales", "lognormal")
        """,
        code={"SciPy": """
            import numpy as np
            import pandas as pd
            from scipy import stats
            df = pd.read_csv("shop.csv")
            # compare_shape_to("sales", "lognormal")
            x = df["sales"].dropna().to_numpy(dtype=float)
            s, _, scale = stats.lognorm.fit(x, floc=0)
            found = stats.goodness_of_fit(stats.lognorm, x, known_params={"loc": 0},
                                          fit_params={"s": s, "scale": scale}, statistic="ad",
                                          n_mc_samples=9999, rng=np.random.default_rng(1))
            {"statistic": found.statistic, "p-value": found.pvalue}
        """},
        compare="result",
        fields=("statistic", "p-value"),
        tolerance=1e-9,
        also="The p-value comes from 9999 simulated samples, each fitted again (seed 1). " + TESTED,
    ),
    Entry(
        word="table.compare_shape_to",
        option="shape=a distribution",
        data="marks",
        ours="""
            table = sdata.get_example("marks")
            table.keep_rows_where("subject", is_equal_to="Maths")
            table.compare_shape_to("marks", sdata.distribution("normal", average=60, standard_deviation=15))
        """,
        code={"SciPy": """
            import pandas as pd
            from scipy import stats
            df = pd.read_csv("marks.csv")
            maths = df[df["subject"] == "Maths"]                     # one row per child
            # compare_shape_to("marks", a normal distribution with average 60 and standard deviation 15)
            x = maths["marks"].dropna().to_numpy(dtype=float)
            found = stats.ks_1samp(x, stats.norm(60, 15).cdf, method="asymp")
            {"statistic": found.statistic, "p-value": found.pvalue}
        """},
        compare="result",
        fields=("statistic", "p-value"),
        tolerance=1e-10,
        also="As R ks.test(), the p-value is exact below 100 values without ties, otherwise from the limiting "
             "distribution (these marks have ties). " + TESTED,
    ),
]

BREAKFAST_DF = ('df = pd.read_csv("school.csv")\n'
                '            no, yes = (df.loc[df["breakfast"] == g, "marks"].dropna() for g in ("no", "yes"))'
                '   # (1)')
BREAKFAST_ORDER = "the groups in sorted order, no then yes, so a difference is no minus yes."
PAIN_DF = ('df = pd.read_csv("clinic.csv")\n'
           '            change = (df["pain_week_8"] - df["pain_week_0"]).dropna()')

# ---------------------------------------------------------------- the statistics book, chapter 4: one tested example for
# each method of the chapter that had none (one and two groups); the choices are those of the word's own BASIS entry and
# of its help
ENTRIES += [
    Entry(
        word="table.compare_averages_of",
        option='test_method="student"',
        data="school",
        ours="""
            table = sdata.get_example("school")
            table.compare_averages_of("marks", for_each_group_in="breakfast")
            table.compare_averages_of("marks", for_each_group_in="breakfast", test_method="student")
        """,
        code={"SciPy": f"""
            import pandas as pd
            from scipy import stats
            {BREAKFAST_DF}
            # compare_averages_of("marks", for_each_group_in="breakfast"): Welch's t-test, the word's default
            welch = stats.ttest_ind(no, yes, equal_var=False)
            # compare_averages_of(..., test_method="student"): Student's t-test, one spread for both groups
            found = stats.ttest_ind(no, yes, equal_var=True)
            low, high = found.confidence_interval(0.95)
            {{"statistic": found.statistic, "degrees of freedom": found.df, "p-value": found.pvalue,
             "difference 95 % CI low": low, "difference 95 % CI high": high}}
        """},
        compare="result",
        fields=("statistic", "degrees of freedom", "p-value", "difference 95 % CI low", "difference 95 % CI high"),
        tolerance=1e-10,
        choices=(BREAKFAST_ORDER,),
        also="The first line is Welch's t-test, the default, for comparison; Hedges' g with its interval comes from R "
             "effectsize. " + TESTED,
    ),
    Entry(
        word="table.compare_averages_of",
        option="sides=",
        data="school",
        ours="""
            table = sdata.get_example("school")
            table.compare_averages_of("marks", for_each_group_in="breakfast", sides=1, higher="yes")
        """,
        code={"SciPy": f"""
            import pandas as pd
            from scipy import stats
            {BREAKFAST_DF}
            # compare_averages_of("marks", for_each_group_in="breakfast", sides=1, higher="yes")
            found = stats.ttest_ind(no, yes, equal_var=False, alternative="less")   # (2)
            low, high = found.confidence_interval(0.95)
            {{"statistic": found.statistic, "p-value": found.pvalue, "difference 95 % CI high": high}}
        """},
        compare="result",
        fields=("statistic", "p-value", "difference 95 % CI high"),
        tolerance=1e-10,
        choices=(BREAKFAST_ORDER,
                 "higher=\"yes\" asks whether yes is higher, so no minus yes is tested for being below 0; the interval "
                 "is one-sided too (no upper end for yes higher, so no lower end here)."),
        also="simplydata also says in a sentence that the test looks in one direction only, as asked before seeing "
             "the data. " + TESTED,
    ),
    Entry(
        word="table.compare_averages_of",
        option="p_value_by=",
        data="school",
        ours="""
            table = sdata.get_example("school")
            table.compare_averages_of("marks", for_each_group_in="breakfast", p_value_by="shuffling")
        """,
        code={"SciPy": f"""
            import numpy as np
            import pandas as pd
            from scipy import stats
            {BREAKFAST_DF}
            # compare_averages_of("marks", for_each_group_in="breakfast", p_value_by="shuffling")
            def difference(x, y, axis=-1):
                return np.mean(x, axis=axis) - np.mean(y, axis=axis)
            found = stats.permutation_test((no.to_numpy(float), yes.to_numpy(float)), difference,
                                           permutation_type="independent", n_resamples=9999,
                                           rng=np.random.default_rng(1))                # (2)
            {{"p-value": found.pvalue}}
        """},
        compare="result",
        fields=("p-value",),
        tolerance=1e-12,
        choices=(BREAKFAST_ORDER,
                 "9999 shuffles of the group labels with seed 1; every arrangement when there are no more than that."),
        also="The t, the interval and Hedges' g stay those of Welch's t-test; only the p-value comes from shuffling. "
             + TESTED,
    ),
    Entry(
        word="table.compare_averages_of",
        option="based_on=",
        data="school",
        ours="""
            table = sdata.get_example("school")
            table.compare_averages_of("marks", for_each_group_in="breakfast", based_on="ranks")
        """,
        code={"SciPy": f"""
            import pandas as pd
            from scipy import stats
            {BREAKFAST_DF}
            # compare_averages_of("marks", for_each_group_in="breakfast", based_on="ranks")
            found = stats.mannwhitneyu(no, yes, method="asymptotic", use_continuity=True)   # (2)
            {{"statistic": found.statistic, "p-value": found.pvalue}}
        """},
        compare="result",
        fields=("statistic", "p-value"),
        tolerance=1e-10,
        choices=(BREAKFAST_ORDER,
                 "with 50 values or more in either group, the normal approximation with continuity correction, as "
                 "R wilcox.test(); below 50, the exact p-value (from SciPy without ties; with ties the exact "
                 "conditional one from R, or the normal approximation when R is not there)."),
        also="The rank-biserial correlation and the Hodges-Lehmann shift, each with its interval, come from R "
             "(effectsize and wilcox.test(conf.int = TRUE)). " + TESTED,
    ),
    Entry(
        word="table.compare_averages_of",
        option='test_method="brunner-munzel"',
        data="school",
        ours="""
            table = sdata.get_example("school")
            table.compare_averages_of("marks", for_each_group_in="breakfast", test_method="brunner-munzel")
        """,
        code={"SciPy": f"""
            import pandas as pd
            from scipy import stats
            {BREAKFAST_DF}
            # compare_averages_of("marks", for_each_group_in="breakfast", test_method="brunner-munzel")
            found = stats.brunnermunzel(no, yes)                     # (2)
            {{"statistic": found.statistic, "p-value": found.pvalue}}
        """},
        compare="result",
        fields=("statistic", "p-value"),
        tolerance=1e-10,
        choices=(BREAKFAST_ORDER, "the t distribution for the p-value (SciPy's default), as R brunnermunzel.test()."),
        also=TESTED,
    ),
    Entry(
        word="table.compare_averages_of",
        option='test_method="yuen"',
        data="school",
        ours="""
            table = sdata.get_example("school")
            table.compare_averages_of("marks", for_each_group_in="breakfast", test_method="yuen")
        """,
        code={"SciPy": f"""
            import pandas as pd
            from scipy import stats
            {BREAKFAST_DF}
            # compare_averages_of("marks", for_each_group_in="breakfast", test_method="yuen")
            found = stats.ttest_ind(no, yes, equal_var=False, trim=0.2)   # (2)
            low, high = found.confidence_interval(0.95)
            {{"statistic": found.statistic, "degrees of freedom": found.df, "p-value": found.pvalue,
             "difference 95 % CI low": low, "difference 95 % CI high": high}}
        """},
        compare="result",
        fields=("statistic", "degrees of freedom", "p-value", "difference 95 % CI low", "difference 95 % CI high"),
        tolerance=1e-10,
        choices=(BREAKFAST_ORDER, "20 % cut from each end of each group, as R WRS2::yuen(tr = 0.2)."),
        also="simplydata also gives the trimmed average of each group. " + TESTED,
    ),
    Entry(
        word="table.compare_before_and_after",
        option="based_on=",
        data="clinic",
        ours="""
            table = sdata.get_example("clinic")
            table.compare_before_and_after("pain_week_0", "pain_week_8", based_on="ranks")
        """,
        code={"SciPy": f"""
            import pandas as pd
            from scipy import stats
            {PAIN_DF}
            # compare_before_and_after("pain_week_0", "pain_week_8", based_on="ranks")
            moved = change[change != 0]                                  # (1)
            found = stats.wilcoxon(moved, zero_method="wilcox", correction=True, method="approx")   # (2)
            {{"p-value": found.pvalue}}
        """},
        compare="result",
        fields=("p-value",),
        tolerance=1e-10,
        choices=("rows with no change are left out, as R wilcox.test() does.",
                 "with 50 changes or more (176 here), the normal approximation with continuity correction, as R "
                 "wilcox.test(). Below 50 rows: the exact p-value, from SciPy without ties or zero changes, and with "
                 "them R 4.6's exact conditional p-value, run in R wilcox.test() (without R the normal "
                 "approximation, and the printout says so)."),
        also="simplydata also gives V (the sum of the ranks of the rises, as R) and the matched-pairs rank-biserial "
             "correlation with its interval (R effectsize). " + TESTED,
    ),
    Entry(
        word="table.compare_before_and_after",
        option='test_method="sign"',
        data="clinic",
        ours="""
            table = sdata.get_example("clinic")
            table.compare_before_and_after("pain_week_0", "pain_week_8", test_method="sign")
        """,
        code={"statsmodels": f"""
            import pandas as pd
            from statsmodels.stats.descriptivestats import sign_test
            {PAIN_DF}
            # compare_before_and_after("pain_week_0", "pain_week_8", test_method="sign")
            m, p = sign_test(change.to_numpy(float), 0)                  # (1)
            {{"p-value": p}}
        """},
        compare="result",
        fields=("p-value",),
        tolerance=1e-10,
        choices=("rows with no change are left out; the p-value is the exact binomial one, as R DescTools::SignTest().",),
        also="simplydata also counts the rows that went up, went down and did not change. " + TESTED,
    ),
    Entry(
        word="table.compare_before_and_after",
        option="yes or no columns",
        data="clinic",
        ours="""
            table = sdata.get_example("clinic")
            table.compare_before_and_after("in_pain_before", "in_pain_after")
        """,
        code={"statsmodels": """
            import pandas as pd
            from statsmodels.stats.contingency_tables import mcnemar
            df = pd.read_csv("clinic.csv")
            # compare_before_and_after("in_pain_before", "in_pain_after"): two yes/no columns
            counts = pd.crosstab(df["in_pain_before"], df["in_pain_after"])
            found = mcnemar(counts.to_numpy(), exact=False, correction=True)    # (1)
            {"statistic": found.statistic, "p-value": found.pvalue}
        """},
        compare="result",
        fields=("statistic", "p-value"),
        tolerance=1e-10,
        choices=("McNemar's test with continuity correction, as R mcnemar.test(); p_value_by=\"exact\" gives the "
                 "exact binomial test on the rows that changed. With as many changes one way as the other nothing is "
                 "corrected (statistic 0, p-value 1), as in R.",),
        also="simplydata also gives the change in the percent of yes, with its 95 % interval from R exact2x2 "
             "(mcnemarExactDP). " + TESTED,
    ),
]

MEADOW_DF = ('df = pd.read_csv("meadow.csv")\n'
             '            north, river, south = (df.loc[df["field"] == f, "buttercup"].astype(float)\n'
             '                                   for f in ("North field", "River field", "South field"))   # (1)')
MEADOW_ORDER = "the fields in sorted order (North, River, South)."
MEADOW_PAIRS = "the fields in sorted order (North, River, South), so a difference is the first minus the second."
MEADOW_R = """
    import pandas as pd
    df = pd.read_csv("meadow.csv")
    y = df["buttercup"].to_numpy(dtype=float)
    g = df["field"].to_numpy(dtype=str)
"""
POST_HOC_NOTE = ("SciPy has Tukey's test (test_method=\"tukey\") and Dunnett's (against=) but not this one, so the numbers "
                 "come from R; without R, leave out test_method= for Welch's t-tests with Holm's correction.")
TOXICITY_OURS = """
            table = sdata.get_example("toxicity")
            table.keep_rows_where("chemical", is_equal_to="A")
"""
TOXICITY_DF = ('df = pd.read_csv("toxicity.csv")\n'
               '            a = df[df["chemical"] == "A"]\n'
               '            doses = [a.loc[a["concentration"] == c, "root_length"]\n'
               '                     for c in sorted(a["concentration"].unique())]       # (1)')
TOXICITY_ORDER = "the concentrations in the order of their numbers, from 0 to 32."
WARD_DF = ('df = pd.read_csv("admissions.csv")\n'
           '            icu, surgery = (df.loc[df["ward"] == w, "age"] for w in ("intensive care", "surgery"))   # (1)')
WARD_ORDER = "the wards in sorted order (intensive care, then surgery), so a ratio is intensive care over surgery."

# ---------------------------------------------------------------- the statistics book, chapter 5: one tested example for
# each method of the chapter that had none (several groups: their averages, their pairs and their spreads); the choices
# are those of the word's own BASIS entry and of its help
ENTRIES += [
    Entry(
        word="table.compare_averages_of",
        option='test_method="anova"',
        data="meadow",
        ours="""
            table = sdata.get_example("meadow")
            table.compare_averages_of("buttercup", for_each_group_in="field")
            table.compare_averages_of("buttercup", for_each_group_in="field", test_method="anova")
        """,
        code={"SciPy": f"""
            import pandas as pd
            from scipy import stats
            {MEADOW_DF}
            # compare_averages_of("buttercup", for_each_group_in="field"): Welch's ANOVA, the word's default
            welch = stats.f_oneway(north, river, south, equal_var=False)
            # compare_averages_of(..., test_method="anova"): the one-way ANOVA, one spread for all groups
            found = stats.f_oneway(north, river, south)                    # (2)
            {{"statistic": found.statistic, "p-value": found.pvalue}}
        """},
        compare="result",
        fields=("statistic", "p-value"),
        tolerance=1e-10,
        choices=(MEADOW_ORDER, "one spread pooled from all the groups, as R summary(aov()) and oneway.test(var.equal "
                               "= TRUE)."),
        also="The first line is Welch's ANOVA, the default, for comparison; omega-squared with its interval comes from R "
             "effectsize. " + TESTED,
    ),
    Entry(
        word="table.compare_averages_of",
        option='test_method="alexander-govern"',
        data="meadow",
        ours="""
            table = sdata.get_example("meadow")
            table.compare_averages_of("buttercup", for_each_group_in="field", test_method="alexander-govern")
        """,
        code={"SciPy": f"""
            import pandas as pd
            from scipy import stats
            {MEADOW_DF}
            # compare_averages_of("buttercup", for_each_group_in="field", test_method="alexander-govern")
            found = stats.alexandergovern(north, river, south)
            {{"statistic": found.statistic, "p-value": found.pvalue}}
        """},
        compare="result",
        fields=("statistic", "p-value"),
        tolerance=1e-10,
        choices=(MEADOW_ORDER,),
        also=TESTED,
    ),
    Entry(
        word="table.compare_averages_of",
        option="based_on= (3 groups)",
        data="meadow",
        ours="""
            table = sdata.get_example("meadow")
            table.compare_averages_of("buttercup", for_each_group_in="field", based_on="ranks")
        """,
        code={"SciPy": f"""
            import pandas as pd
            from scipy import stats
            {MEADOW_DF}
            # compare_averages_of("buttercup", for_each_group_in="field", based_on="ranks")
            found = stats.kruskal(north, river, south)                     # (2)
            {{"statistic": found.statistic, "p-value": found.pvalue}}
        """},
        compare="result",
        fields=("statistic", "p-value"),
        tolerance=1e-10,
        choices=(MEADOW_ORDER, "the Kruskal-Wallis test with the correction for tied values, as R kruskal.test()."),
        also="simplydata also gives each group's median and rank epsilon-squared with its bootstrap interval (R "
             "effectsize, seed 1). " + TESTED,
    ),
    Entry(
        word="table.compare_averages_of",
        option='test_method="median"',
        data="meadow",
        ours="""
            table = sdata.get_example("meadow")
            table.compare_averages_of("buttercup", for_each_group_in="field", test_method="median")
        """,
        code={"SciPy": f"""
            import pandas as pd
            from scipy import stats
            {MEADOW_DF}
            # compare_averages_of("buttercup", for_each_group_in="field", test_method="median")
            found = stats.median_test(north, river, south)                 # (2)
            {{"statistic": found.statistic, "p-value": found.pvalue}}
        """},
        compare="result",
        fields=("statistic", "p-value"),
        tolerance=1e-10,
        choices=(MEADOW_ORDER,
                 "values equal to the overall median count as not above it, and the chi-square test of those counts "
                 "(SciPy's defaults), as R chisq.test(table(group, x > median(x)))."),
        also="simplydata also counts the values above the overall median in each group. " + TESTED,
    ),
    Entry(
        word="table.compare_averages_of",
        option='test_method="jonckheere"',
        data="toxicity",
        ours=TOXICITY_OURS + """
            table.compare_averages_of("root_length", for_each_group_in="concentration", test_method="jonckheere",
                                      in_order=["0.0", "0.5", "1.0", "2.0", "4.0", "8.0", "16.0", "32.0"])
        """,
        code={"statsmodels": f"""
            import pandas as pd
            from statsmodels.stats.nonparametric import jonckheere_terpstra
            {TOXICITY_DF}
            # compare_averages_of("root_length", ..., test_method="jonckheere", in_order=[...])
            found = jonckheere_terpstra(doses, alternative="two-sided")    # (2)
            {{"statistic": found.statistic, "p-value": found.pvalue}}
        """},
        compare="result",
        fields=("statistic", "p-value"),
        tolerance=1e-10,
        choices=(TOXICITY_ORDER + " in_order= gives that order; the test needs it.",
                 "two-sided, with the normal approximation (statsmodels' way with ties); R clinfun::jonckheere.test() "
                 "agrees to about 4 digits, as the two allow for ties a little differently."),
        also="simplydata also gives the median of each group, in the order given. " + TESTED,
    ),
    Entry(
        word="table.compare_each_pair_of",
        data="meadow",
        ours="""
            table = sdata.get_example("meadow")
            table.compare_each_pair_of("buttercup", for_each_group_in="field")
        """,
        code={"SciPy and statsmodels": f"""
            import pandas as pd
            from scipy import stats
            from statsmodels.stats.multitest import multipletests
            {MEADOW_DF}
            # compare_each_pair_of("buttercup", for_each_group_in="field")
            pairs = [(north, river), (north, south), (river, south)]
            found = [stats.ttest_ind(a, b, equal_var=False) for a, b in pairs]   # (2)
            holm = multipletests([f.pvalue for f in found], method="holm")[1]    # (3)
            {{"statistic": found[0].statistic, "p-value": found[0].pvalue, "p-value (Holm)": holm[0]}}
        """},
        compare="result",
        fields=("statistic", "p-value", "p-value (Holm)"),
        tolerance=1e-10,
        choices=(MEADOW_PAIRS + " The pairs come in that order too.",
                 "Welch's t-test for each pair, each with its own spread, as R pairwise.t.test(pool.sd = FALSE).",
                 "Holm's adjustment for the number of pairs, as R pairwise.t.test(p.adjust.method = \"holm\")."),
        also="simplydata also gives each difference with its 95 % interval, and says the result for each pair in a "
             "sentence; it gives back one row per pair.",
    ),
    Entry(
        word="table.compare_each_pair_of",
        option='test_method="tukey"',
        data="meadow",
        ours="""
            table = sdata.get_example("meadow")
            table.compare_each_pair_of("buttercup", for_each_group_in="field", test_method="tukey")
        """,
        code={"SciPy": f"""
            import pandas as pd
            from scipy import stats
            {MEADOW_DF}
            # compare_each_pair_of("buttercup", for_each_group_in="field", test_method="tukey")
            found = stats.tukey_hsd(north, river, south)                    # (2)
            ci = found.confidence_interval(0.95)
            {{"difference": found.statistic[0, 1], "p-value (Tukey)": found.pvalue[0, 1],
             "difference 95 % CI low": ci.low[0, 1], "difference 95 % CI high": ci.high[0, 1]}}
        """},
        compare="result",
        fields=("difference", "p-value (Tukey)", "difference 95 % CI low", "difference 95 % CI high"),
        tolerance=1e-8,
        choices=(MEADOW_ORDER,
                 "Tukey's honest significant difference with one pooled spread (the Tukey-Kramer form when the groups "
                 "differ in size), as R TukeyHSD(aov())."),
        also="simplydata also notes when the biggest standard deviation is more than twice the smallest. " + PAIRS,
    ),
    Entry(
        word="table.compare_each_pair_of",
        option='test_method="games-howell"',
        data="meadow",
        ours="""
            table = sdata.get_example("meadow")
            table.compare_each_pair_of("buttercup", for_each_group_in="field", test_method="games-howell")
        """,
        code={
            "R": """
                # compare_each_pair_of("buttercup", for_each_group_in="field", test_method="games-howell")
                r <- rstatix::games_howell_test(data.frame(y = y, g = factor(g)), y ~ g)   # (1)
                list(d = -r$estimate[1], p = r$p.adj[1], low = -r$conf.high[1], high = -r$conf.low[1])
            """,
            "Python": """
                {"difference": d, "p-value (adjusted)": p, "difference 95 % CI low": low,
                 "difference 95 % CI high": high}
            """,
        },
        r_inputs=MEADOW_R, r_packages=("rstatix",), compare="result",
        fields=("difference", "p-value (adjusted)", "difference 95 % CI low", "difference 95 % CI high"),
        tolerance=1e-9,
        choices=("the groups in sorted order; rstatix gives the second group minus the first, so its difference and "
                 "interval are turned round to give the first minus the second.",),
        python_note=POST_HOC_NOTE,
        also=PAIRS,
    ),
    Entry(
        word="table.compare_each_pair_of",
        option='test_method="scheffe"',
        data="meadow",
        ours="""
            table = sdata.get_example("meadow")
            table.compare_each_pair_of("buttercup", for_each_group_in="field", test_method="scheffe")
        """,
        code={
            "R": """
                # compare_each_pair_of("buttercup", for_each_group_in="field", test_method="scheffe")
                r <- DescTools::ScheffeTest(aov(y ~ factor(g)))[[1]]                # (1)
                list(d = -r[1, "diff"], p = r[1, "pval"], low = -r[1, "upr.ci"], high = -r[1, "lwr.ci"])
            """,
            "Python": """
                {"difference": d, "p-value (adjusted)": p, "difference 95 % CI low": low,
                 "difference 95 % CI high": high}
            """,
        },
        r_inputs=MEADOW_R, r_packages=("DescTools",), compare="result",
        fields=("difference", "p-value (adjusted)", "difference 95 % CI low", "difference 95 % CI high"),
        tolerance=1e-9,
        choices=("the groups in sorted order; DescTools gives the second group minus the first, so its difference and "
                 "interval are turned round.",),
        python_note=POST_HOC_NOTE,
        also=PAIRS,
    ),
    Entry(
        word="table.compare_each_pair_of",
        option='test_method="lsd"',
        data="meadow",
        ours="""
            table = sdata.get_example("meadow")
            table.compare_each_pair_of("buttercup", for_each_group_in="field", test_method="lsd")
        """,
        code={
            "R": """
                # compare_each_pair_of("buttercup", for_each_group_in="field", test_method="lsd")
                r <- DescTools::PostHocTest(aov(y ~ factor(g)), method = "lsd")[[1]]   # (1)
                list(d = -r[1, "diff"], p = r[1, "pval"], low = -r[1, "upr.ci"], high = -r[1, "lwr.ci"])
            """,
            "Python": """
                {"difference": d, "p-value": p, "difference 95 % CI low": low, "difference 95 % CI high": high}
            """,
        },
        r_inputs=MEADOW_R, r_packages=("DescTools",), compare="result",
        fields=("difference", "p-value", "difference 95 % CI low", "difference 95 % CI high"),
        tolerance=1e-9,
        choices=("the groups in sorted order; DescTools gives the second group minus the first, so its difference and "
                 "interval are turned round. The p-values are not adjusted for the number of pairs.",),
        python_note=POST_HOC_NOTE,
        also="simplydata also says in its sentence that the p-values are NOT adjusted. " + PAIRS,
    ),
    Entry(
        word="table.compare_each_pair_of",
        option='test_method="dunn"',
        data="meadow",
        ours="""
            table = sdata.get_example("meadow")
            table.compare_each_pair_of("buttercup", for_each_group_in="field", test_method="dunn")
        """,
        code={
            "R": """
                # compare_each_pair_of("buttercup", for_each_group_in="field", test_method="dunn")
                r <- FSA::dunnTest(y ~ factor(g), method = "none")$res               # (1)
                holm <- p.adjust(r$P.unadj, method = "holm")                         # (2)
                list(z = r$Z[1], p = r$P.unadj[1], p_holm = holm[1])
            """,
            "Python": """
                {"statistic": z, "p-value": p, "p-value (adjusted)": p_holm}
            """,
        },
        r_inputs=MEADOW_R, r_packages=("FSA",), compare="result",
        fields=("statistic", "p-value", "p-value (adjusted)"),
        tolerance=1e-9,
        choices=("Dunn's z from the mean ranks of all the groups together, with the correction for tied values, "
                 "first group minus second.",
                 "Holm's adjustment from R's own p.adjust(), as PMCMRplus::kwAllPairsDunnTest(p.adjust.method = "
                 "\"holm\"); FSA's own \"holm\" leaves out Holm's running maximum."),
        python_note=POST_HOC_NOTE,
        also="simplydata also gives the difference in medians of each pair. " + PAIRS,
    ),
    Entry(
        word="table.compare_each_pair_of",
        option="against=",
        data="toxicity",
        ours=TOXICITY_OURS + """
            table.compare_each_pair_of("root_length", for_each_group_in="concentration", against="0.0")
        """,
        code={"SciPy": f"""
            import numpy as np
            import pandas as pd
            from scipy import stats
            {TOXICITY_DF}
            # compare_each_pair_of("root_length", for_each_group_in="concentration", against="0.0")
            found = stats.dunnett(*doses[1:], control=doses[0],
                                  rng=np.random.default_rng(1))              # (2)
            {{"statistic": found.statistic[0], "p-value (adjusted)": found.pvalue[0]}}
        """},
        compare="result",
        fields=("statistic", "p-value (adjusted)"),
        tolerance=1e-10,
        choices=(TOXICITY_ORDER + " Each other group is compared with the one named in against=.",
                 "SciPy works the p-values out with random numbers, so they are seeded (with_seed=1, printed); R "
                 "multcomp::glht(mcp(group = \"Dunnett\")) can differ in the last digit."),
        also="simplydata also gives each difference with its interval that holds for all the comparisons at once. "
             + PAIRS,
    ),
    Entry(
        word="table.compare_each_pair_of",
        option='show="letters"',
        data="meadow",
        ours="""
            table = sdata.get_example("meadow")
            table.compare_each_pair_of("buttercup", for_each_group_in="field", test_method="tukey", show="letters")
        """,
        code={
            "R": """
                # compare_each_pair_of("buttercup", for_each_group_in="field", test_method="tukey", show="letters")
                tukey <- TukeyHSD(aov(y ~ factor(g)))[[1]]
                lv <- sort(unique(g))
                p <- matrix(1, 3, 3, dimnames = list(lv, lv))
                p[lower.tri(p)] <- tukey[, "p adj"]
                p[upper.tri(p)] <- t(p)[upper.tri(p)]
                l <- multcompView::multcompLetters(p, threshold = 0.05)$Letters      # (1)
                list(a = grepl("a", l[["North field"]]), b = grepl("b", l[["North field"]]))
            """,
            "Python": """
                {"letters": "a" * bool(a) + "b" * bool(b)}
            """,
        },
        r_inputs=MEADOW_R, r_packages=("multcompView",), compare="result", fields=("letters",),
        choices=("groups that share a letter have an adjusted p-value of 0.05 or more between them "
                 "(multcompLetters' default threshold).",),
        python_note="No Python package gives the letters, so they come from R multcompView; without R, leave out "
                    "show= to see each pair with its p-value.",
        also="simplydata also prints every pair first, and gives back one row per group with its letters, its average "
             "and its count.",
    ),
    Entry(
        word="table.compare_spreads_of",
        option='test_method="bartlett"',
        data="meadow",
        ours="""
            table = sdata.get_example("meadow")
            table.compare_spreads_of("buttercup", for_each_group_in="field")
            table.compare_spreads_of("buttercup", for_each_group_in="field", test_method="bartlett")
        """,
        code={"SciPy": f"""
            import pandas as pd
            from scipy import stats
            {MEADOW_DF}
            # compare_spreads_of("buttercup", for_each_group_in="field"): Levene's test, the word's default
            levene = stats.levene(north, river, south, center="median")
            # compare_spreads_of(..., test_method="bartlett")
            found = stats.bartlett(north, river, south)
            {{"statistic": found.statistic, "p-value": found.pvalue}}
        """},
        compare="result",
        fields=("statistic", "p-value"),
        tolerance=1e-10,
        choices=(MEADOW_ORDER,),
        also="The first line is Levene's test, the default, for comparison. simplydata also notes each group that does "
             "not look bell-shaped, as Bartlett's test is easily fooled by that. " + TESTED,
    ),
    Entry(
        word="table.compare_spreads_of",
        option='test_method="fligner"',
        data="meadow",
        ours="""
            table = sdata.get_example("meadow")
            table.compare_spreads_of("buttercup", for_each_group_in="field", test_method="fligner")
        """,
        code={"SciPy": f"""
            import pandas as pd
            from scipy import stats
            {MEADOW_DF}
            # compare_spreads_of("buttercup", for_each_group_in="field", test_method="fligner")
            found = stats.fligner(north, river, south, center="median")      # (2)
            {{"statistic": found.statistic, "p-value": found.pvalue}}
        """},
        compare="result",
        fields=("statistic", "p-value"),
        tolerance=1e-10,
        choices=(MEADOW_ORDER, "the distances from each group's median, as R fligner.test()."),
        also=TESTED,
    ),
    Entry(
        word="table.compare_spreads_of",
        option='test_method="f"',
        data="admissions",
        ours="""
            table = sdata.get_example("admissions")
            table.compare_spreads_of("age", for_each_group_in="ward", test_method="f")
        """,
        code={
            "R": """
                # compare_spreads_of("age", for_each_group_in="ward", test_method="f")
                f <- stats::var.test(age[ward == "intensive care"], age[ward == "surgery"])   # (1)
                list(f = unname(f$statistic), p = f$p.value, low = f$conf.int[1], high = f$conf.int[2])
            """,
            "Python": """
                {"statistic": f, "p-value": p, "ratio 95 % CI low": low, "ratio 95 % CI high": high}
            """,
        },
        r_inputs="""
            import pandas as pd
            df = pd.read_csv("admissions.csv")
            age = df["age"].to_numpy(dtype=float)
            ward = df["ward"].to_numpy(dtype=str)
        """,
        compare="result",
        fields=("statistic", "p-value", "ratio 95 % CI low", "ratio 95 % CI high"),
        tolerance=1e-10,
        choices=(WARD_ORDER,),
        python_note="SciPy has no F test of two variances, so it runs in R; Levene's test (the default) needs no R.",
        also=TESTED,
    ),
    Entry(
        word="table.compare_spreads_of",
        option='test_method="ansari"',
        data="admissions",
        ours="""
            table = sdata.get_example("admissions")
            table.compare_spreads_of("age", for_each_group_in="ward", test_method="ansari")
        """,
        code={
            "R": """
                # compare_spreads_of("age", for_each_group_in="ward", test_method="ansari")
                r <- stats::ansari.test(age[ward == "intensive care"], age[ward == "surgery"])   # (1) (2)
                list(ab = unname(r$statistic), p = r$p.value)
            """,
            "Python": """
                {"statistic": ab, "p-value": p}
            """,
        },
        r_inputs="""
            import pandas as pd
            df = pd.read_csv("admissions.csv")
            age = df["age"].to_numpy(dtype=float)
            ward = df["ward"].to_numpy(dtype=str)
        """,
        compare="result",
        fields=("statistic", "p-value"),
        tolerance=1e-10,
        choices=("the wards in sorted order (intensive care, then surgery), as R ansari.test(x, y) with x the first.",
                 "the ages have tied values, so the test runs in R ansari.test() (p = 0.000179): with ties R takes the "
                 "average of AB from the tied ranks, while SciPy ansari keeps the one for untied values (p = "
                 "0.000171 here; on the iris sepal widths of versicolor and virginica SciPy 0.66, R 0.74). Without "
                 "ties and below 50 values per group (or from 55) SciPy ansari gives R's numbers and needs no R."),
        python_note="Without R simplydata gives SciPy ansari's p-value and says how R's differs.",
        also=TESTED,
    ),
    Entry(
        word="table.compare_spreads_of",
        option='test_method="mood"',
        data="admissions",
        ours="""
            table = sdata.get_example("admissions")
            table.compare_spreads_of("age", for_each_group_in="ward", test_method="mood")
        """,
        code={"SciPy": f"""
            import pandas as pd
            from scipy import stats
            {WARD_DF}
            # compare_spreads_of("age", for_each_group_in="ward", test_method="mood")
            found = stats.mood(icu, surgery)
            {{"statistic": found.statistic, "p-value": found.pvalue}}
        """},
        compare="result",
        fields=("statistic", "p-value"),
        tolerance=1e-10,
        choices=("the wards in sorted order (intensive care, then surgery), as R mood.test(x, y) with x the first.",),
        also=TESTED,
    ),
]

INFECTED_DF = ('df = pd.read_csv("clinic.csv")\n'
               '            counts = pd.crosstab(df["infected"], df["age_group"]).to_numpy()   # (1)')
INFECTED_ORDER = ("the values of the column and the groups each in sorted order (no, yes; 50 to 69, 70 or over, under "
                  "50), one row per value and one column per group, as pd.crosstab() gives them.")
INFECTED_OURS = """
            table = sdata.get_example("clinic")
"""
TWO_CLASSES_OURS = """
            table = sdata.get_example("marks")
            table.keep_rows_where("subject", is_equal_to="Maths")
            table.add_group_column("result", from_column="marks", cut_at=[60], names=["below 60", "60 or more"])
            table.keep_rows_where("class", is_one_of=["A", "C"])
"""
TWO_CLASSES_R = """
    import numpy as np
    import pandas as pd
    df = pd.read_csv("marks.csv")
    maths = df[(df["subject"] == "Maths") & df["class"].isin(["A", "C"])]
    result = np.where(maths["marks"] >= 60, "60 or more", "below 60")
    n = pd.crosstab(maths["class"], result).to_numpy(dtype=float).ravel()   # the classes as the rows
"""
EXACT_NOTE = ("SciPy barnard_exact takes the two columns as the two samples. With the groups as the columns it can "
              "give R's p-value, but its answer can change with the order of the rows (SciPy 1.18.1: 0.146 for "
              "[[5, 2], [1, 4]], 0.114 for [[1, 4], [5, 2]]). SciPy boschloo_exact gives the two-sided p-value as "
              "twice the smaller one-sided one, which can differ from R's. simplydata runs R Exact::exact.test().")

# ---------------------------------------------------------------- the statistics book, chapter 6: one tested example for
# each method of the chapter that had none (tables of counts, and the share of each value); the choices are those of the
# word's own BASIS entry and of its help
ENTRIES += [
    Entry(
        word="table.compare_counts_of",
        data="clinic",
        ours=INFECTED_OURS + """
            table.compare_counts_of("infected", for_each_group_in="age_group")
        """,
        code={"SciPy": f"""
            import pandas as pd
            from scipy import stats
            {INFECTED_DF}
            # compare_counts_of("infected", for_each_group_in="age_group")
            found = stats.chi2_contingency(counts, correction=True)                # (2)
            v = stats.contingency.association(counts, method="cramer", correction=False)   # (3)
            {{"statistic": found.statistic, "degrees of freedom": found.dof, "p-value": found.pvalue,
             "effect size": v}}
        """},
        compare="result",
        fields=("statistic", "degrees of freedom", "p-value", "effect size"),
        tolerance=1e-10,
        choices=(INFECTED_ORDER,
                 "the chi-square test of independence, with Yates' continuity correction only for 2 x 2 tables, as R "
                 "chisq.test() (here 2 x 3, so none).",
                 "Cramér's V without the bias correction, as R effectsize::cramers_v(adjust = FALSE)."),
        also="simplydata also gives the interval of Cramér's V (R effectsize) and the smallest expected count, with "
             "a note when an expected count is below 5. " + TESTED,
    ),
    Entry(
        word="table.compare_counts_of",
        option='test_method="fisher"',
        data="marks",
        ours="""
            table = sdata.get_example("marks")
            table.keep_rows_where("subject", is_equal_to="Maths")
            table.add_group_column("result", from_column="marks", cut_at=[60], names=["below 60", "60 or more"])
            table.compare_counts_of("result", for_each_group_in="class", test_method="fisher")
            table.keep_rows_where("class", is_one_of=["A", "C"])
            table.compare_counts_of("result", for_each_group_in="class", test_method="fisher")
        """,
        code={"SciPy": """
            import numpy as np
            import pandas as pd
            from scipy import stats
            df = pd.read_csv("marks.csv")
            maths = df[(df["subject"] == "Maths") & df["class"].isin(["A", "C"])]
            result = np.where(maths["marks"] >= 60, "60 or more", "below 60")
            counts = pd.crosstab(result, maths["class"]).to_numpy()              # (1)
            # compare_counts_of("result", for_each_group_in="class", test_method="fisher")
            found = stats.fisher_exact(counts)                                    # (2)
            {"statistic": found.statistic, "p-value": found.pvalue}
        """},
        compare="result",
        fields=("statistic", "p-value"),
        tolerance=1e-10,
        choices=("the values of the column and the groups each in sorted order (60 or more, below 60; A, C), as "
                 "pd.crosstab() gives them.",
                 "on a 2 x 2 table, Fisher's exact test, two-sided, as R fisher.test(); on a bigger table its "
                 "p-value comes from 100,000 random tables with the same totals (seed 1), and p_value_by=\"exact\" "
                 "counts every table in R."),
        also="The first line is the test on all three classes, a 2 x 3 table, with its p-value from random tables. "
             "simplydata also gives Cramér's V and the smallest expected count. " + TESTED,
    ),
    Entry(
        word="table.compare_counts_of",
        option='test_method="barnard"',
        data="marks",
        ours=TWO_CLASSES_OURS + """
            table.compare_counts_of("result", for_each_group_in="class", test_method="barnard")
        """,
        code={
            "R": """
                # compare_counts_of("result", for_each_group_in="class", test_method="barnard")
                x <- matrix(n, nrow = 2, byrow = TRUE)                              # (1)
                list(p = Exact::exact.test(x, method = "z-pooled", to.plot = FALSE)$p.value)   # (2)
            """,
            "Python": """
                {"p-value": p}
            """,
        },
        r_inputs=TWO_CLASSES_R, r_packages=("Exact",), compare="result", fields=("p-value",), tolerance=1e-8,
        choices=("the two groups of for_each_group_in= (A, C) as the rows, so their totals are fixed: the two "
                 "samples of the test.",
                 "Barnard's test with the pooled z statistic, as R Exact::exact.test(method = \"z-pooled\")."),
        python_note=EXACT_NOTE,
        also=TESTED,
    ),
    Entry(
        word="table.compare_counts_of",
        option='test_method="boschloo"',
        data="marks",
        ours=TWO_CLASSES_OURS + """
            table.compare_counts_of("result", for_each_group_in="class", test_method="boschloo")
        """,
        code={
            "R": """
                # compare_counts_of("result", for_each_group_in="class", test_method="boschloo")
                x <- matrix(n, nrow = 2, byrow = TRUE)                              # (1)
                list(p = Exact::exact.test(x, method = "boschloo", to.plot = FALSE)$p.value)
            """,
            "Python": """
                {"p-value": p}
            """,
        },
        r_inputs=TWO_CLASSES_R, r_packages=("Exact",), compare="result", fields=("p-value",), tolerance=1e-8,
        choices=("the two groups of for_each_group_in= (A, C) as the rows, so their totals are fixed: the two "
                 "samples of the test.",),
        python_note=EXACT_NOTE,
        also=TESTED,
    ),
    Entry(
        word="table.compare_counts_of",
        option='test_method="g"',
        data="clinic",
        ours=INFECTED_OURS + """
            table.compare_counts_of("infected", for_each_group_in="age_group", test_method="g")
        """,
        code={"SciPy": f"""
            import pandas as pd
            from scipy import stats
            {INFECTED_DF}
            # compare_counts_of("infected", for_each_group_in="age_group", test_method="g")
            found = stats.chi2_contingency(counts, lambda_="log-likelihood", correction=False)   # (2)
            {{"statistic": found.statistic, "degrees of freedom": found.dof, "p-value": found.pvalue}}
        """},
        compare="result",
        fields=("statistic", "degrees of freedom", "p-value"),
        tolerance=1e-10,
        choices=(INFECTED_ORDER, "the G-test without a continuity correction, as R DescTools::GTest()."),
        also="simplydata also gives Cramér's V. " + TESTED,
    ),
    Entry(
        word="table.compare_counts_of",
        option='p_value_by="shuffling"',
        data="clinic",
        ours=INFECTED_OURS + """
            table.compare_counts_of("infected", for_each_group_in="age_group", p_value_by="shuffling")
        """,
        code={"SciPy": f"""
            import numpy as np
            import pandas as pd
            from scipy import stats
            {INFECTED_DF}
            # compare_counts_of("infected", for_each_group_in="age_group", p_value_by="shuffling")
            plain = stats.chi2_contingency(counts, correction=False)
            found = stats.chi2_contingency(counts, correction=False, method=stats.MonteCarloMethod(
                n_resamples=9999, rng=np.random.default_rng(1)))                 # (2)
            {{"statistic": plain.statistic, "p-value": found.pvalue}}
        """},
        compare="result",
        fields=("statistic", "p-value"),
        tolerance=1e-10,
        choices=(INFECTED_ORDER,
                 "9999 random tables with the same row and column totals, seed 1, and no continuity correction, as R "
                 "chisq.test(simulate.p.value = TRUE)."),
        also="The chi-square and Cramér's V stay those of the usual test; only the p-value comes from the random "
             "tables. " + TESTED,
    ),
    Entry(
        word="table.compare_counts_of",
        option='show="cells"',
        data="clinic",
        ours=INFECTED_OURS + """
            cells = table.compare_counts_of("infected", for_each_group_in="age_group", show="cells")
            cells.show_first_rows(6)
        """,
        code={"statsmodels": f"""
            import pandas as pd
            from statsmodels.stats.contingency_tables import Table
            df = pd.read_csv("clinic.csv")
            crossed = pd.crosstab(df["infected"], df["age_group"])               # (1)
            # compare_counts_of("infected", for_each_group_in="age_group", show="cells")
            found = Table(crossed.to_numpy(dtype=float), shift_zeros=False)      # (2)
            residuals = pd.DataFrame(found.standardized_resids, index=crossed.index, columns=crossed.columns)
            expected = pd.DataFrame(found.fittedvalues, index=crossed.index, columns=crossed.columns)
            pd.DataFrame({{"infected": crossed.stack().index.get_level_values(0),
                          "age_group": crossed.stack().index.get_level_values(1),
                          "count": crossed.stack().to_numpy(), "expected count": expected.stack().to_numpy(),
                          "standardised residual": residuals.stack().to_numpy()}})
        """},
        compare="table",
        tolerance=1e-10,
        choices=(INFECTED_ORDER,
                 "the standardised (adjusted) residuals of R chisq.test()$stdres, with nothing added to an empty "
                 "cell (shift_zeros=False)."),
        also="simplydata also runs the chi-square test first, and names the cells beyond 2 or -2.",
    ),
    Entry(
        word="table.compare_counts_of",
        option='test_method="trend"',
        data="clinic",
        ours=INFECTED_OURS + """
            table.compare_counts_of("infected", for_each_group_in="age_group", test_method="trend",
                                    in_order=["under 50", "50 to 69", "70 or over"])
        """,
        code={
            "R": """
                # compare_counts_of("infected", for_each_group_in="age_group", test_method="trend", in_order=[...])
                t <- stats::prop.trend.test(x, n)                                    # (1)
                list(chi = unname(t$statistic), p = t$p.value)
            """,
            "Python": """
                {"statistic": chi, "p-value": p}
            """,
        },
        r_inputs="""
            import numpy as np
            import pandas as pd
            df = pd.read_csv("clinic.csv")
            order = ["under 50", "50 to 69", "70 or over"]
            x = np.array([(df.loc[df["age_group"] == g, "infected"] == "yes").sum() for g in order], dtype=float)
            n = np.array([(df["age_group"] == g).sum() for g in order], dtype=float)
        """,
        compare="result",
        fields=("statistic", "p-value"),
        tolerance=1e-10,
        choices=("the groups in the order of in_order=, scored 1, 2, 3, and the percent of the yes-like value "
                 "(\"yes\"), as R prop.trend.test(x, n).",),
        python_note="statsmodels test_ordinal_association is the linear-by-linear test, a different statistic, so the "
                    "Cochran-Armitage test comes from R.",
        also="simplydata also gives the percent of yes in each group, in order. " + TESTED,
    ),
    Entry(
        word="table.compare_risks",
        option="allowing_for=",
        data="clinic",
        ours="""
            table = sdata.get_example("clinic")
            table.compare_risks("infected", for_each_group_in="ward", allowing_for="age_group")
        """,
        code={"statsmodels": """
            import pandas as pd
            from statsmodels.stats.contingency_tables import StratifiedTable
            df = pd.read_csv("clinic.csv")
            # compare_risks("infected", for_each_group_in="ward", allowing_for="age_group")
            tables = [pd.crosstab(part["ward"], part["infected"]).loc[["ward B", "ward A"], ["yes", "no"]].to_numpy()
                      for _, part in df.groupby("age_group")]                     # (1)
            found = StratifiedTable(tables)
            low, high = found.oddsratio_pooled_confint(alpha=0.05)
            {"estimate": found.oddsratio_pooled, "estimate 95 % CI low": low, "estimate 95 % CI high": high,
             "p-value": found.test_null_odds(correction=True).pvalue}            # (2)
        """},
        compare="result",
        row="odds ratio allowing for age_group",
        fields=("estimate", "estimate 95 % CI low", "estimate 95 % CI high", "p-value"),
        tolerance=1e-10,
        choices=("ward B against ward A, the first in sorted order; one 2 x 2 table for each age group, the event "
                 "(yes) first.",
                 "the Mantel-Haenszel test with continuity correction, as R mantelhaen.test()."),
        also="simplydata also gives the crude comparison, the Mantel-Haenszel risk ratio (its interval from R epiR) "
             "and the Breslow-Day test that the odds ratio is the same in each age group.",
    ),
    Entry(
        word="table.count_each",
        option="interval=",
        data="clinic",
        ours="""
            table = sdata.get_example("clinic")
            shares = table.count_each("age_group", in_percent=True, interval=95)
            shares.show_first_rows(3)
        """,
        code={"statsmodels": """
            import pandas as pd
            from statsmodels.stats.proportion import multinomial_proportions_confint
            df = pd.read_csv("clinic.csv")
            # count_each("age_group", in_percent=True, interval=95)
            counts = df["age_group"].value_counts()                               # (1)
            ci = multinomial_proportions_confint(counts.to_numpy(), alpha=0.05, method="sison-glaz")   # (2)
            pd.DataFrame({"age_group": counts.index, "count": counts.to_numpy(),
                          "percent": (100 * counts.to_numpy() / len(df)).round(1),
                          "percent 95 % CI low": 100 * ci[:, 0], "percent 95 % CI high": 100 * ci[:, 1]})
        """},
        compare="table",
        tolerance=1e-10,
        choices=("the values from the most common to the least, as pandas value_counts(); each percent rounded to 1 "
                 "decimal place.",
                 "Sison and Glaz's intervals, which hold for all the percents at once, as R DescTools::MultinomCI()."),
        also="simplydata also says in a sentence that the intervals hold for all the percents together.",
    ),
]
