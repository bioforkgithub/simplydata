"""The statsmodels batches 1 to 7 and their follow-ups (2026-12-03): one entry for each new word, option and option
value that changes what a word calls, keyed as the reliability study's cases in validation/cases_statsmodels_1.py to
_7.py key them, so each entry has its case on real data. Practice tables: "school", "sea_levels", "sensor", "shop",
"growth", "visitors", "weather", "many_tests", "job_training", "deaths_by_age", "fruit", "meadow", "trial", "island",
"ability_tests", "course_feedback" (made up); the word find_likely_values_below_limit_of runs on a few values written
in its code.
"""

from . import Entry

# the count models of explain() are fitted the same way
COUNT_CHOICE = ("each count model is fitted as explain() fits them all: BFGS, then Newton from there (statsmodels "
                "fit(method=\"bfgs\"), then fit(method=\"newton\")).")

ENTRIES = [
    # ================================================================ batch 1
    Entry(
        word="table.compare_shape_to", option='test_method="anderson-darling"',
        data="school",
        ours="""
            table = sdata.get_example("school")
            table.compare_shape_to("marks", "normal", test_method="anderson-darling")
        """,
        code={"statsmodels": """
            import pandas as pd
            from statsmodels.stats.diagnostic import normal_ad
            df = pd.read_csv("school.csv")
            # compare_shape_to("marks", "normal", test_method="anderson-darling")
            a2, p = normal_ad(df["marks"].dropna().to_numpy(float))   # (1)
            {"statistic": a2, "p-value": p}
        """},
        compare="result", fields=("statistic", "p-value"), tolerance=1e-12,
        choices=("the Anderson-Darling test with the average and standard deviation estimated from the values, and "
                 "its p-value from Stephens' formulas (statsmodels normal_ad, as R nortest::ad.test()).",),
        also="simplydata needs at least 8 values, as R ad.test does, and says what the p-value means in words.",
    ),
    Entry(
        word="table.add_adjusted_p_value_column", option='test_method="two-stage"',
        data="many_tests",
        ours="""
            table = sdata.get_example("many_tests")
            table.add_adjusted_p_value_column(test_method="two-stage")
        """,
        code={"statsmodels": """
            import pandas as pd
            from statsmodels.stats.multitest import fdrcorrection_twostage
            df = pd.read_csv("many_tests.csv")
            # add_adjusted_p_value_column(test_method="two-stage")
            q = fdrcorrection_twostage(df["p-value"].to_numpy(float), alpha=0.05,
                                       method="bky")[1]                     # (1)
            df["p-value (two-stage)"] = q
            df
        """},
        compare="table", tolerance=1e-12,
        choices=("the two-stage false discovery rate of Benjamini, Krieger and Yekutieli at 0.05 (statsmodels "
                 "fdrcorrection_twostage(method=\"bky\")); R p.adjust() has no two-stage method.",),
        also="simplydata also says how many tests the first stage takes as true nulls.",
    ),
    Entry(
        word="table.find_correlation_between", option='test_method="normal scores"',
        data="school",
        ours="""
            table = sdata.get_example("school")
            table.find_correlation_between("hours", "sleep", test_method="normal scores")
        """,
        code={"statsmodels": """
            import pandas as pd
            from statsmodels.stats.covariance import corr_normal_scores
            df = pd.read_csv("school.csv")
            # find_correlation_between("hours", "sleep", test_method="normal scores")
            x = df[["hours", "sleep"]].dropna().to_numpy(float)            # (1)
            corr_normal_scores(x)[0, 1]
        """},
        compare="value", tolerance=1e-12,
        choices=("rows with an empty cell in either column are left out first, as for the other correlations.",),
        also='test_method="signs around median" gives the quadrant correlation (statsmodels corr_quadrant).',
    ),
    Entry(
        word="table.add_previous_value_column", option="rows_back=",
        data="sea_levels",
        ours="""
            table = sdata.get_example("sea_levels")
            table.add_previous_value_column("back", from_column="sea_level", rows_back=[1, 2, 3])
        """,
        code={"pandas": """
            import pandas as pd
            df = pd.read_csv("sea_levels.csv")
            # add_previous_value_column("back", from_column="sea_level", rows_back=[1, 2, 3])
            for k in (1, 2, 3):                                             # (1)
                df[f"back_{k}"] = df["sea_level"].shift(k)
            df
        """},
        compare="table", tolerance=1e-12,
        choices=("one column for each number in rows_back=, named back_1, back_2 ..., the same as one call for each; "
                 "statsmodels lagmat gives the same values as one grid, with 0 where simplydata leaves a cell "
                 "empty.",),
        also="simplydata refuses a number given twice and rows_back= with rows_ahead=, and names the new columns.",
    ),
    Entry(
        word="table.compare_shapes_of", option='test_method="runs"',
        data="school",
        ours="""
            table = sdata.get_example("school")
            table.compare_shapes_of("marks", for_each_group_in="breakfast", test_method="runs")
        """,
        code={"statsmodels": """
            import contextlib, io
            import pandas as pd
            from statsmodels.sandbox.stats.runs import runstest_2samp
            df = pd.read_csv("school.csv").dropna(subset=["marks", "breakfast"])
            # compare_shapes_of("marks", for_each_group_in="breakfast", test_method="runs")
            with contextlib.redirect_stdout(io.StringIO()):                 # (1)
                z, p = runstest_2samp(df.loc[df["breakfast"] == "no", "marks"].to_numpy(float),
                                      df.loc[df["breakfast"] == "yes", "marks"].to_numpy(float))
            {"statistic": z, "p-value": p}
        """},
        compare="result", fields=("statistic", "p-value"), tolerance=1e-12,
        choices=("with tied values across the groups statsmodels runstest_2samp tries both orders of the ties and "
                 "keeps the larger p-value; simplydata says so in a sentence instead of statsmodels' printed "
                 "note, and a note says the runs test is unreliable with values tied across the groups, with "
                 "test_method=\"epps-singleton\" as the advice.",),
        also="simplydata says what the runs test asks and that it compares exactly two groups.",
    ),
    Entry(
        word="table.compare_each_pair_of", option='based_on="percents" against=',
        data="school",
        ours="""
            table = sdata.get_example("school")
            table.compare_each_pair_of("passed", for_each_group_in="class", based_on="percents", value="yes",
                                       against="red")
        """,
        code={"statsmodels": """
            import numpy as np, pandas as pd
            from statsmodels.stats.proportion import proportions_chisquare_pairscontrol
            df = pd.read_csv("school.csv").dropna(subset=["passed", "class"])
            # compare_each_pair_of("passed", ..., based_on="percents", value="yes", against="red")
            order = ["red"] + sorted(set(df["class"]) - {"red"})          # (1)
            count = np.array([(df.loc[df["class"] == g, "passed"] == "yes").sum() for g in order])
            nobs = np.array([(df["class"] == g).sum() for g in order])
            r = proportions_chisquare_pairscontrol(count, nobs, multitest_method="holm")   # (2)
            {"p-value": r.pvals_raw[0], "p-value (Holm)": r.pval_corrected()[0]}
        """},
        compare="result", fields=("p-value", "p-value (Holm)"), tolerance=1e-12,
        choices=("the against= group first, the others in sorted order: one row for each against the control.",
                 "chi-square tests of each pair without continuity correction, adjusted by Holm's method (statsmodels "
                 "proportions_chisquare_pairscontrol, as R prop.test(correct = FALSE) with p.adjust(\"holm\")).",),
        also="simplydata gives the same columns as without against=, and names the control group.",
    ),
    Entry(
        word="table.check_steady_over_time", option="a list of columns",
        data="fjord_logger",
        ours="""
            table = sdata.get_example("fjord_logger")
            table.check_steady_over_time("oxygen", sorted_by="time_utc")
            table.check_steady_over_time("temperature", sorted_by="time_utc")
            table.check_steady_over_time(["oxygen", "temperature"], sorted_by="time_utc")
        """,
        code={"statsmodels": """
            import pandas as pd
            from statsmodels.tsa.stattools import coint
            df = pd.read_csv("fjord_logger.csv").sort_values("time_utc", kind="stable")
            # check_steady_over_time(["oxygen", "temperature"], sorted_by="time_utc")
            t, p, _ = coint(df["oxygen"].to_numpy(float),
                            df[["temperature"]].to_numpy(float), trend="c")   # (1)
            {"statistic": t, "p-value": p}
        """},
        compare="result", fields=("statistic", "p-value"), tolerance=1e-12,
        ours_r=("urca", "tseries"),  # the one-column checks before it (R urca::ur.df, tseries::kpss.test)
        choices=("the Engle-Granger test: the first column on the others, a unit-root test of the residuals with a "
                 "constant (statsmodels coint(trend=\"c\")); around=\"straight line\" adds a trend (trend=\"ct\").",),
        also="simplydata says in words whether the columns wander together.",
    ),
    Entry(
        word="table.find_correlation_between", option="two lists",
        data="ability_tests",
        ours="""
            table = sdata.get_example("ability_tests")
            table.find_correlation_between(["x1", "x2", "x3"], ["x7", "x8", "x9"])
        """,
        code={"statsmodels": """
            import pandas as pd
            from statsmodels.multivariate.cancorr import CanCorr
            df = pd.read_csv("ability_tests.csv")
            # find_correlation_between(["x1", "x2", "x3"], ["x7", "x8", "x9"])
            x = df[["x1", "x2", "x3", "x7", "x8", "x9"]].dropna().to_numpy(float)   # (1)
            s = CanCorr(x[:, :3], x[:, 3:]).corr_test().stats
            {"correlation": float(s["Canonical Correlation"].iloc[0]), "p-value": float(s["Pr > F"].iloc[0])}
        """},
        compare="result", fields=("correlation", "p-value"), tolerance=1e-10,
        choices=("rows with an empty cell in any of the columns are left out; the tests are Wilks' lambda F tests of "
                 "statsmodels CanCorr.corr_test() (as R cancor() for the correlations).",),
        also="simplydata gives one row for each pair of combinations and says how many rows it left out.",
    ),
    Entry(
        word="table.explain", option="a list of columns",
        data="school",
        ours="""
            table = sdata.get_example("school")
            table.explain(["marks", "hours"], using=["sleep", "class"])
        """,
        code={"statsmodels": """
            import pandas as pd
            from statsmodels.multivariate.multivariate_ols import MultivariateLS
            df = pd.read_csv("school.csv").rename(columns={"class": "cls"})
            # explain(["marks", "hours"], using=["sleep", "class"])
            df = df.dropna(subset=["marks", "hours", "sleep", "cls"])
            fit = MultivariateLS.from_formula("marks + hours ~ sleep + C(cls)", data=df).fit()   # (1)
            {"estimate": fit.params.loc["sleep"].iloc[0], "standard error": fit.bse.loc["sleep"].iloc[0]}
        """},
        compare="result", row="sleep", fields=("estimate", "standard error"), tolerance=1e-10,
        choices=("one least-squares model for the columns together (statsmodels MultivariateLS), with Pillai's trace "
                 "for each using= column (mv_test(), as R car::Manova() when there is no "
                 "interaction).",),
        also="The row compared is the first column's (marks); simplydata gives the rows of each column, then one test "
             "row for each using= column.",
    ),
    Entry(
        word="table.explain", option="split_gap_between=",
        data="school",
        ours="""
            table = sdata.get_example("school")
            table.explain("marks", using=["hours", "sleep"], split_gap_between="breakfast")
        """,
        code={"statsmodels": """
            import pandas as pd
            from statsmodels.stats.oaxaca import OaxacaBlinder
            df = pd.read_csv("school.csv").dropna(subset=["marks", "hours", "sleep", "breakfast"])
            # explain("marks", using=["hours", "sleep"], split_gap_between="breakfast")
            X = pd.DataFrame({"yes": (df["breakfast"] == "yes").astype(float), "hours": df["hours"],
                              "sleep": df["sleep"]})
            parts = OaxacaBlinder(df["marks"].to_numpy(float), X, "yes",
                                  hasconst=False).two_fold().params    # (1)
            {"estimate": parts[1]}
        """},
        compare="result", row="explained part", fields=("estimate",), tolerance=1e-10,
        choices=("the two-fold Oaxaca-Blinder split with the pooled model as the reference (statsmodels "
                 "OaxacaBlinder.two_fold()): the gap, the part the using= columns explain and the part they do "
                 "not.",),
        also="simplydata says which group is higher and by how much, in words.",
    ),
    Entry(
        word="table.compare_forecasts_for", option="two methods",
        data="visitors",
        ours="""
            table = sdata.get_example("visitors")
            table.keep_rows_where("museum", is_equal_to="Harbour Museum")
            result = table.compare_forecasts_for("visitors", sorted_by="month", repeats_every="year",
                                                 test_method=["exponential smoothing", "same season last time"])
            result.keep_rows_where("method", contains="Diebold-Mariano")
        """,
        code={
            "R": """
                # compare_forecasts_for(..., test_method=["exponential smoothing", "same season last time"]): the test
                y1 <- ts(y[1:(length(y) - 12)], frequency = 12); h <- y[(length(y) - 11):length(y)]
                e1 <- h - forecast::forecast(stats::HoltWinters(y1), h = 12)$mean
                e2 <- h - forecast::snaive(y1, 12)$mean
                d <- forecast::dm.test(e1, e2)                                    # (1)
                list(statistic = unname(d$statistic), p = d$p.value)
            """,
            "Python": """
                {"statistic": statistic, "p-value": p}
            """,
        },
        r_inputs="""
            import pandas as pd
            df = pd.read_csv("visitors.csv")
            y = df[df["museum"] == "Harbour Museum"].sort_values("month")["visitors"].to_numpy(dtype=float)
        """,
        r_packages=("forecast",),
        compare="result", fields=("statistic", "p-value"), tolerance=1e-9,
        choices=("the Diebold-Mariano test of the two methods' errors on the last 12 rows, squared errors, treated "
                 "as one-step errors (R forecast::dm.test() defaults, h = 1); the 12 errors come from one forecast, 1 "
                 "to 12 steps ahead, so they are linked and the p-value is too small.",),
        python_note="statsmodels has no Diebold-Mariano test, so the test comes from R forecast.",
        also="With two methods simplydata adds the test as a third row; with three or more it adds none.",
    ),
    Entry(
        word="table.explain", option="repeats_every=",
        data="weather",
        ours="""
            table = sdata.get_example("weather")
            table.explain("temperature", using=["month_number"], curve_for="month_number", repeats_every=12)
        """,
        code={
            "R": """
                # explain("temperature", using=["month_number"], curve_for="month_number", repeats_every=12)
                m <- mgcv::gam(y ~ s(x, bs = "cc"), knots = list(x = c(0.5, 12.5)),
                               method = "REML")                                   # (1)
                s <- summary(m)
                list(edf = s$s.table[1, 1], f = s$s.table[1, 3], p = s$s.table[1, 4])
            """,
            "Python": """
                {"effective degrees of freedom": edf, "statistic": f, "p-value": p}
            """,
        },
        r_inputs="""
            import pandas as pd
            df = pd.read_csv("weather.csv").dropna(subset=["temperature", "month_number"])
            y = df["temperature"].to_numpy(dtype=float)
            x = df["month_number"].to_numpy(dtype=float)
        """,
        r_packages=("mgcv",),
        compare="result", row="s(month_number)", fields=("effective degrees of freedom", "statistic", "p-value"),
        tolerance=1e-6,
        choices=("a cyclic cubic spline whose ends are one cycle apart, starting half the smallest gap before the "
                 "first value (knots 0.5 and 12.5 for months 1 to 12), fitted by REML.",),
        python_note="statsmodels GLMGam has CyclicCubicSplines but chooses its smoothness another way, so the curve "
                    "comes from R mgcv.",
        also="simplydata prints the ends it used.",
    ),
    Entry(
        word="table.compare_counts_to", option="expected=a fitted distribution",
        data="school",
        ours="""
            table = sdata.get_example("school")
            fit = table.fit_distribution_to("days_absent", "poisson")
            table.compare_counts_to("days_absent", expected=fit)
        """,
        code={"SciPy": """
            import numpy as np, pandas as pd
            from scipy import stats
            x = pd.read_csv("school.csv")["days_absent"].dropna().to_numpy(float)
            # compare_counts_to("days_absent", expected=fit), fit a Poisson
            cells, observed = np.unique(x, return_counts=True)             # (1)
            ends = np.concatenate([[0.0], stats.poisson.cdf(cells[:-1], x.mean()), [1.0]])
            r = stats.chisquare(observed, len(x) * np.diff(ends), ddof=1)   # (2)
            {"statistic": r.statistic, "p-value": r.pvalue}
        """},
        compare="result", fields=("statistic", "p-value"), tolerance=1e-9,
        choices=("one cell for each value that turns up, the first and the last holding the tails.",
                 "one degree of freedom less for each fitted parameter (SciPy chisquare(ddof=), as R "
                 "fitdistrplus::gofstat()).",),
        also="simplydata says how many parameters were fitted and refuses a distribution that is not of counts.",
    ),
    # ================================================================ batch 2
    Entry(
        word="table.check_model_of", option="sorted_by=",
        data="shop",
        ours="""
            table = sdata.get_example("shop")
            table.keep_rows_where("shop", is_equal_to="Northgate")
            checks = table.check_model_of("sales", using=["customers"], sorted_by="date", rows_back=4, show="numbers")
            checks.keep_rows_where("check", is_equal_to="Breusch-Godfrey test (chi-square)")
        """,
        code={"statsmodels": """
            import pandas as pd, statsmodels.api as sm
            from statsmodels.stats.diagnostic import acorr_breusch_godfrey
            df = pd.read_csv("shop.csv")
            df = df[df["shop"] == "Northgate"].sort_values("date", kind="stable").dropna(subset=["sales", "customers"])
            # check_model_of("sales", using=["customers"], sorted_by="date", rows_back=4, show="numbers")
            fit = sm.OLS(df["sales"].to_numpy(float), sm.add_constant(df["customers"].to_numpy(float))).fit()
            bg = acorr_breusch_godfrey(fit, nlags=4)                        # (1)
            {"value": bg[0], "p-value": bg[1]}
        """},
        compare="result", fields=("value", "p-value"), tolerance=1e-10,
        choices=("with sorted_by= the rows are put in that order and the time-order tests are added: Breusch-Godfrey "
                 "with rows_back= lags (statsmodels acorr_breusch_godfrey, as R lmtest::bgtest()), acorr_lm, ARCH, "
                 "OLS-CUSUM and Hansen's test.",),
        also="simplydata adds each test as a row of show=\"numbers\" and names only the tests that flag a problem.",
    ),
    Entry(
        word="table.check_model_of", option='show="numbers" (Rainbow, Goldfeld-Quandt, Harvey-Collier)',
        data="school",
        ours="""
            table = sdata.get_example("school")
            checks = table.check_model_of("marks", using=["hours", "sleep"], show="numbers")
            checks.keep_rows_where("check", is_equal_to="Rainbow test (F)")
        """,
        code={"statsmodels": """
            import pandas as pd, statsmodels.api as sm
            from statsmodels.stats.diagnostic import linear_rainbow
            df = pd.read_csv("school.csv").dropna(subset=["marks", "hours", "sleep"])
            # check_model_of("marks", using=["hours", "sleep"], show="numbers"): the Rainbow row
            fit = sm.OLS(df["marks"].to_numpy(float), sm.add_constant(df[["hours", "sleep"]].to_numpy(float))).fit()
            f, p = linear_rainbow(fit)                                      # (1)
            {"value": f, "p-value": p}
        """},
        compare="result", fields=("value", "p-value"), tolerance=1e-10,
        choices=("statsmodels' own settings, rows in table order: the Rainbow test's middle half starts at ceil(n/4) "
                 "+ 1 (R lmtest::raintest(center =) gives the same) and Goldfeld-Quandt splits at the middle, its "
                 "p-value as R lmtest::gqtest() (statsmodels 0.15 takes its two degrees of freedom the wrong way "
                 "round, so its own p-value differs when the number of rows is odd). "
                 "The Harvey-Collier test is R lmtest::harvtest() (without R, statsmodels' recursive_olsresiduals() "
                 "from row k on, all n - k of them, with a one-sample t-test, the same test). statsmodels 0.15 "
                 "linear_harvey_collier() takes its t-test from index 3 whatever the number of model values k, so its "
                 "answer differs from Harvey & Collier (1977) and R whenever the model does not have exactly 3 "
                 "values.",),
        also="show=\"numbers\" also gives Durbin-Watson, Goldfeld-Quandt, White's test, RESET, Harvey-Collier and the "
             "linearity test, one row each, after the five rows of before.",
    ),
    Entry(
        word="table.explain", option='robust_errors="in time order"',
        data="shop",
        ours="""
            table = sdata.get_example("shop")
            table.keep_rows_where("shop", is_equal_to="Northgate")   # one shop, its days in time order
            table.explain("sales", using=["customers"], robust_errors="in time order")
        """,
        code={"statsmodels": """
            import numpy as np, pandas as pd, statsmodels.api as sm
            df = pd.read_csv("shop.csv")
            df = df[df["shop"] == "Northgate"].dropna(subset=["sales", "customers"])
            # explain("sales", using=["customers"], robust_errors="in time order")
            lag = int(np.floor(4 * (len(df) / 100) ** (2 / 9)))             # (1)
            fit = sm.OLS(df["sales"].to_numpy(float), sm.add_constant(df["customers"].to_numpy(float))).fit(
                cov_type="HAC", cov_kwds={"maxlags": lag})                  # (2)
            {"estimate": fit.params[1], "standard error": fit.bse[1]}
        """},
        compare="result", row="customers", fields=("estimate", "standard error"), tolerance=1e-10,
        choices=("Newey and West's (1994) lag, floor(4 (n / 100)^(2/9)), the rule statsmodels uses in S_hac_simple, "
                 "unless rows_back= gives it.",
                 "Newey-West errors with Bartlett weights in table order (statsmodels cov_type=\"HAC\", as R "
                 "sandwich::NeweyWest(m, lag = , prewhite = FALSE, adjust = FALSE)).",),
        also="simplydata says the rows must be in time order, names the lag it used, and says when rows left out for "
             "empty cells leave gaps, whose rows on either side then count as next-door rows.",
    ),
    Entry(
        word="table.explain", option='robust_errors=["a", "b"]',
        data="growth",
        ours="""
            table = sdata.get_example("growth")
            table.explain("forest", using=["population"], robust_errors=["country", "year"])
        """,
        code={"statsmodels": """
            import numpy as np, pandas as pd, statsmodels.api as sm
            df = pd.read_csv("growth.csv").dropna(subset=["forest", "population"])
            # explain("forest", using=["population"], robust_errors=["country", "year"])
            groups = np.column_stack([pd.factorize(df["country"])[0], pd.factorize(df["year"])[0]])
            fit = sm.OLS(df["forest"].to_numpy(float), sm.add_constant(df["population"].to_numpy(float))).fit(
                cov_type="cluster", cov_kwds={"groups": groups},   # (1)
                use_t=True)   # (2)
            {"estimate": fit.params[1], "standard error": fit.bse[1], "p-value": fit.pvalues[1]}
        """},
        compare="result", row="population", fields=("estimate", "standard error", "p-value"), tolerance=1e-10,
        choices=("two-way cluster-robust errors, rows alike within a country and within a year (statsmodels "
                 "cov_type=\"cluster\" with two group columns, as R sandwich::vcovCL(cluster = ~country + year)).",
                 "t-tests with the smaller number of groups - 1 as degrees of freedom, as statsmodels gives them "
                 "(use_t=True).",),
        also="simplydata warns when a cluster column has few groups.",
    ),
    Entry(
        word="table.explain", option='robust_errors=["a", "in time order"]',
        data="shop",
        ours="""
            table = sdata.get_example("shop")
            table.explain("sales", using=["customers"], robust_errors=["shop", "in time order"], rows_back=3)
        """,
        code={"statsmodels": """
            import pandas as pd, statsmodels.api as sm
            df = pd.read_csv("shop.csv").dropna(subset=["sales", "customers"])
            # explain("sales", using=["customers"], robust_errors=["shop", "in time order"], rows_back=3)
            fit = sm.OLS(df["sales"].to_numpy(float), sm.add_constant(df["customers"].to_numpy(float))).fit(
                cov_type="hac-panel",
                cov_kwds={"groups": pd.factorize(df["shop"])[0], "maxlags": 3})   # (1)
            {"estimate": fit.params[1], "standard error": fit.bse[1]}
        """},
        compare="result", row="customers", fields=("estimate", "standard error"), tolerance=1e-10,
        choices=("Newey-West errors within each shop, rows in table order (statsmodels cov_type=\"hac-panel\"); "
                 "simplydata then gives t-tests with the residual degrees of freedom (statsmodels itself gives "
                 "z-tests here).",),
        also="simplydata checks that the rows of each shop come together, says how many rows the shortest shop has "
             "(these errors rest on long runs of rows, not on many groups), and says when rows left out for empty "
             "cells leave gaps.",
    ),
    Entry(
        word="table.compare_models", option='test_method="j"',
        data="school",
        ours="""
            table = sdata.get_example("school")
            tests = table.compare_models("marks", using=["hours"], against=["sleep"], test_method="j")
            tests.keep_rows_where("statistic name", is_equal_to="t")
        """,
        code={"statsmodels": """
            import pandas as pd, statsmodels.api as sm
            from statsmodels.stats.diagnostic import compare_j
            df = pd.read_csv("school.csv").dropna(subset=["marks", "hours", "sleep"])
            # compare_models("marks", using=["hours"], against=["sleep"], test_method="j")
            y = df["marks"].to_numpy(float)
            first = sm.OLS(y, sm.add_constant(df[["hours"]].to_numpy(float))).fit()
            second = sm.OLS(y, sm.add_constant(df[["sleep"]].to_numpy(float))).fit()
            t, p = compare_j(second, first, result_object=True)[:2]         # (1)
            {"statistic": t, "p-value": p}
        """},
        compare="result", fields=("statistic", "p-value"), tolerance=1e-10,
        choices=("Davidson and MacKinnon's J test both ways; the row compared asks whether the against= model adds "
                 "to the using= model (statsmodels compare_j, as R lmtest::jtest()).",),
        also="simplydata gives the two models first, then one test row each way, and says which model the data "
             "prefer.",
    ),
    Entry(
        word="table.compare_models", option='test_method="cox"',
        data="school",
        ours="""
            table = sdata.get_example("school")
            tests = table.compare_models("marks", using=["hours"], against=["sleep"], test_method="cox")
            tests.keep_rows_where("statistic name", is_equal_to="z")
        """,
        code={"statsmodels": """
            import pandas as pd, statsmodels.api as sm
            from statsmodels.stats.diagnostic import compare_cox
            df = pd.read_csv("school.csv").dropna(subset=["marks", "hours", "sleep"])
            # compare_models("marks", using=["hours"], against=["sleep"], test_method="cox")
            y = df["marks"].to_numpy(float)
            first = sm.OLS(y, sm.add_constant(df[["hours"]].to_numpy(float))).fit()
            second = sm.OLS(y, sm.add_constant(df[["sleep"]].to_numpy(float))).fit()
            z, p = compare_cox(first, second, result_object=True)[:2]       # (1)
            {"statistic": z, "p-value": p}
        """},
        compare="result", fields=("statistic", "p-value"), tolerance=1e-10,
        choices=("Cox's test both ways (statsmodels compare_cox, as R lmtest::coxtest()); test_method=\"combined "
                 "model\" is the encompassing test (compare_encompassing, as R lmtest::encomptest()).",),
        also="simplydata gives the two models first, then one test row each way.",
    ),
    # ================================================================ batch 3
    Entry(
        word="table.forecast", option='trend="automatic", season="automatic"',
        data="visitors",
        ours="""
            table = sdata.get_example("visitors")
            table.keep_rows_where("museum", is_equal_to="Harbour Museum")
            table.forecast("visitors", sorted_by="month", repeats_every="year", trend="automatic", season="automatic",
                           steps_ahead=6)
        """,
        code={
            "R": """
                # forecast("visitors", repeats_every="year", trend="automatic", season="automatic", steps_ahead=6)
                fit <- forecast::ets(stats::ts(x, frequency = 12), model = "ZZZ")   # (1)
                f <- forecast::forecast(fit, h = 6, level = 95)
                list(mean = f$mean[1], low = f$lower[1], high = f$upper[1])
            """,
            "Python": """
                {"forecast": mean, "forecast 95 % prediction low": low, "forecast 95 % prediction high": high}
            """,
        },
        r_inputs="""
            import pandas as pd
            df = pd.read_csv("visitors.csv")
            x = df[df["museum"] == "Harbour Museum"].sort_values("month")["visitors"].to_numpy(dtype=float)
        """,
        r_packages=("forecast",),
        compare="result", fields=("forecast", "forecast 95 % prediction low", "forecast 95 % prediction high"),
        tolerance=1e-9,
        choices=("R forecast::ets chooses the form (errors, trend, season) by AICc, model = \"ZZZ\".",),
        python_note="statsmodels ETSModel fits one form you choose; it does not choose the form itself.",
        also="The row compared is the first step ahead; simplydata names the form ets chose, such as ETS(M,Ad,M).",
    ),
    Entry(
        word="table.forecast", option='test_method="season removed first"',
        data="visitors",
        ours="""
            table = sdata.get_example("visitors")
            table.keep_rows_where("museum", is_equal_to="Harbour Museum")
            table.forecast("visitors", sorted_by="month", repeats_every="year", test_method="season removed first",
                           steps_ahead=6)
        """,
        code={
            "R": """
                # forecast("visitors", repeats_every="year", test_method="season removed first", steps_ahead=6)
                f <- forecast::stlf(stats::ts(x, frequency = 12), h = 6, level = 95,
                                    s.window = 7)                                 # (1)
                list(mean = f$mean[1], low = f$lower[1], high = f$upper[1])
            """,
            "Python": """
                {"forecast": mean, "forecast 95 % prediction low": low, "forecast 95 % prediction high": high}
            """,
        },
        r_inputs="""
            import pandas as pd
            df = pd.read_csv("visitors.csv")
            x = df[df["museum"] == "Harbour Museum"].sort_values("month")["visitors"].to_numpy(dtype=float)
        """,
        r_packages=("forecast",),
        compare="result", fields=("forecast", "forecast 95 % prediction low", "forecast 95 % prediction high"),
        tolerance=1e-9,
        choices=("STL with s.window = 7 takes the season out, ets chooses the form for what is left, and the season "
                 "is put back (R forecast::stlf()).",),
        python_note="statsmodels STLForecast needs the model for what is left chosen by hand.",
        also="The row compared is the first step ahead; simplydata names the form ets chose for what is left.",
    ),
    Entry(
        word="table.forecast", option="using=",
        data="fjord_logger",
        ours="""
            table = sdata.get_example("fjord_logger")
            table.forecast("oxygen", sorted_by="time_utc", test_method="arima", order=(1, 1, 0), check_on_last=12)
            table.forecast("oxygen", sorted_by="time_utc", test_method="arima", order=(1, 1, 0),
                           using=["temperature"], check_on_last=12)
        """,
        code={
            "R": """
                # forecast("oxygen", test_method="arima", order=(1, 1, 0), using=["temperature"], check_on_last=12)
                n <- length(y); X <- matrix(x, ncol = 1); colnames(X) <- "temperature"
                m <- forecast::Arima(y[1:(n - 12)], order = c(1, 1, 0), xreg = X[1:(n - 12), , drop = FALSE],
                                     method = "ML")                               # (1)
                f <- forecast::forecast(m, xreg = X[(n - 11):n, , drop = FALSE], level = 95)
                list(mean = f$mean[1], high = f$upper[1])
            """,
            "Python": """
                {"forecast": mean, "forecast 95 % prediction high": high}
            """,
        },
        r_inputs="""
            import pandas as pd
            df = pd.read_csv("fjord_logger.csv").sort_values("time_utc")
            y = df["oxygen"].to_numpy(dtype=float)
            x = df["temperature"].to_numpy(dtype=float)
        """,
        r_packages=("forecast",),
        compare="result", fields=("forecast", "forecast 95 % prediction high"), tolerance=1e-9,
        choices=("ARIMA with the using= columns as regressors, fitted by maximum likelihood (R forecast::Arima(xreg "
                 "=, method = \"ML\")), as statsmodels SARIMAX(exog=).",),
        python_note="statsmodels SARIMAX(exog=) fits the same model with its own starting values; its forecasts agree "
                    "to about 1e-3.",
        also="The row compared is the first of the 12 rows checked; simplydata adds the actual values and the errors.",
    ),
    Entry(
        word="table.forecast", option="a list of columns",
        data="sensor",
        ours="""
            table = sdata.get_example("sensor")
            table.forecast(["signal", "vibration"], sorted_by="time", rows_back=2, steps_ahead=4)
        """,
        code={"statsmodels": """
            import pandas as pd
            from statsmodels.tsa.api import VAR
            df = pd.read_csv("sensor.csv").sort_values("time", kind="stable")
            # forecast(["signal", "vibration"], sorted_by="time", rows_back=2, steps_ahead=4)
            fit = VAR(df[["signal", "vibration"]].reset_index(drop=True)).fit(2)   # (1)
            mean, low, high = fit.forecast_interval(fit.endog[-2:], 4, alpha=0.05)
            {"forecast": mean[0, 0], "forecast 95 % prediction low": low[0, 0],
             "forecast 95 % prediction high": high[0, 0]}
        """},
        compare="result", fields=("forecast", "forecast 95 % prediction low", "forecast 95 % prediction high"),
        tolerance=1e-10,
        choices=("a vector autoregression with a constant and rows_back= past values of every column (statsmodels "
                 "VAR(...).fit(2)).",),
        also="The row compared is the first column's first step; order= fits VARMAX and wander_together=True VECM.",
    ),
    Entry(
        word="table.forecast", option='show="what helps predict"',
        data="sensor",
        ours="""
            table = sdata.get_example("sensor")
            table.forecast(["signal", "vibration"], sorted_by="time", rows_back=3, show="what helps predict")
        """,
        code={"statsmodels": """
            import pandas as pd
            from statsmodels.tsa.stattools import grangercausalitytests
            df = pd.read_csv("sensor.csv").sort_values("time", kind="stable")
            # forecast(["signal", "vibration"], rows_back=3, show="what helps predict"): the first row
            r = grangercausalitytests(df[["signal", "vibration"]], maxlag=[3])   # (1)
            f, p = r[3][0]["ssr_ftest"][:2]
            {"statistic": f, "p-value": p}
        """},
        compare="result", fields=("statistic", "p-value"), tolerance=1e-12,
        choices=("the F test of the Granger test with rows_back= lags (statsmodels grangercausalitytests, "
                 "\"ssr_ftest\", as R lmtest::grangertest()).",),
        also="The first row asks whether vibration helps predict signal; simplydata says that helping to predict is "
             "not the same as causing.",
    ),
    Entry(
        word="table.check_steady_over_time", option='test_method="one break"',
        data="sensor",
        ours="""
            table = sdata.get_example("sensor")
            table.check_steady_over_time("signal", sorted_by="time", test_method="one break")
        """,
        code={"statsmodels": """
            import pandas as pd
            from statsmodels.tsa.stattools import zivot_andrews
            df = pd.read_csv("sensor.csv").sort_values("time", kind="stable")
            # check_steady_over_time("signal", sorted_by="time", test_method="one break")
            statistic, p, _, lags, place = zivot_andrews(df["signal"].to_numpy(float),
                                                         regression="c")    # (1)
            {"statistic": statistic, "p-value": p, "rows back": lags}
        """},
        compare="result", fields=("statistic", "p-value", "rows back"), tolerance=1e-12,
        choices=("the Zivot-Andrews test with one break in the level (statsmodels zivot_andrews(regression=\"c\"); "
                 "around=\"straight line\" is \"ct\"), the rows back by AIC.",),
        also="simplydata says where the break is placed, in the units of sorted_by=.",
    ),
    Entry(
        word="table.check_steady_over_time", option='test_method="range", "leybourne"',
        data="sensor",
        ours="""
            table = sdata.get_example("sensor")
            table.check_steady_over_time("signal", sorted_by="time", test_method="range")
            table.check_steady_over_time("signal", sorted_by="time", test_method="leybourne")
        """,
        code={"statsmodels": """
            import pandas as pd
            from statsmodels.tsa.stattools import leybourne, range_unit_root_test
            df = pd.read_csv("sensor.csv").sort_values("time", kind="stable")
            # check_steady_over_time("signal", sorted_by="time", test_method="range")
            range_statistic, range_p = range_unit_root_test(df["signal"].to_numpy(float), result_object=False)[:2]
            # check_steady_over_time("signal", sorted_by="time", test_method="leybourne")
            statistic, p, lags, _ = leybourne(df["signal"].to_numpy(float),
                                              regression="c")               # (1)
            {"statistic": statistic, "p-value": p, "rows back": lags}
        """},
        compare="result", fields=("statistic", "p-value", "rows back"), tolerance=1e-12,
        choices=("the Leybourne-McCabe test of a steady series around a level (statsmodels leybourne(regression="
                 "\"c\")); test_method=\"range\" is statsmodels range_unit_root_test.",),
        also="simplydata reads the p-value of the range test at the ends of its table as below or above.",
    ),
    Entry(
        word="table.explain", option="sorted_by=, rows_back=",
        data="fjord_logger",
        ours="""
            table = sdata.get_example("fjord_logger")
            table.explain("oxygen", using=["temperature"], sorted_by="time_utc", rows_back=2)
        """,
        code={"statsmodels": """
            import pandas as pd
            from statsmodels.tsa.api import ARDL
            df = pd.read_csv("fjord_logger.csv").sort_values("time_utc", kind="stable").reset_index(drop=True)
            # explain("oxygen", using=["temperature"], sorted_by="time_utc", rows_back=2)
            fit = ARDL(df["oxygen"], 2, df[["temperature"]], 2).fit()       # (1)
            {"estimate": fit.params["temperature.L1"], "standard error": fit.bse["temperature.L1"]}
        """},
        compare="result", row="temperature.L1", fields=("estimate", "standard error"), tolerance=1e-12,
        choices=("an autoregressive distributed lag model with rows_back= past values of the column and of each using= "
                 "column, and a constant (statsmodels ARDL); rows_back=\"automatic\" chooses them by AIC "
                 "(ardl_select_order).",),
        also="simplydata names each row by its column and lag, as statsmodels does.",
    ),
    Entry(
        word="table.explain", option='show="long run"',
        data="fjord_logger",
        ours="""
            table = sdata.get_example("fjord_logger")
            table.explain("oxygen", using=["temperature"], sorted_by="time_utc", rows_back=2, show="long run")
        """,
        code={"statsmodels": """
            import pandas as pd
            from statsmodels.tsa.api import ARDL, UECM
            df = pd.read_csv("fjord_logger.csv").sort_values("time_utc", kind="stable").reset_index(drop=True)
            # explain("oxygen", using=["temperature"], sorted_by="time_utc", rows_back=2, show="long run")
            fit = UECM.from_ardl(ARDL(df["oxygen"], 2, df[["temperature"]], 2)).fit()   # (1)
            {"estimate": fit.ci_params["temperature"], "p-value": fit.ci_pvalues["temperature"]}
        """},
        compare="result", row="temperature (long-run relation)", fields=("estimate", "p-value"), tolerance=1e-8,
        choices=("the error-correction form of the ARDL model and its long-run relation (statsmodels UECM.from_ardl, "
                 "ci_params), with the bounds test of case 3 (bounds_test(case=3)).",),
        also="simplydata says how far oxygen moves in the long run for each 1 of temperature, and adds the bounds "
             "test rows.",
    ),
    Entry(
        word="table.add_rolling_column", option='show="slope"',
        data="sensor",
        ours="""
            table = sdata.get_example("sensor")
            table.add_rolling_column("b", from_column="signal", with_column="vibration", window=50, show="slope")
        """,
        code={"statsmodels": """
            import pandas as pd, statsmodels.api as sm
            from statsmodels.regression.rolling import RollingOLS
            df = pd.read_csv("sensor.csv")
            # add_rolling_column("b", from_column="signal", with_column="vibration", window=50, show="slope")
            fit = RollingOLS(df["signal"].to_numpy(float), sm.add_constant(df["vibration"].to_numpy(float)),
                             window=50).fit()                               # (1)
            df["b"] = fit.params[:, 1]
            df
        """},
        compare="table", tolerance=1e-10,
        choices=("the least-squares slope in each window of 50 rows, empty until the window is full (statsmodels "
                 "RollingOLS; weight_of_each_row= RollingWLS).",),
        also="A window with an empty cell gives an empty cell; for_each_group_in= fits each group on its own.",
    ),
    Entry(
        word="table.add_running_column", option='show="slope"',
        data="sensor",
        ours="""
            table = sdata.get_example("sensor")
            table.add_running_column("b", from_column="signal", with_column="vibration", show="slope")
        """,
        code={"statsmodels": """
            import numpy as np, pandas as pd, statsmodels.api as sm
            df = pd.read_csv("sensor.csv")
            # add_running_column("b", from_column="signal", with_column="vibration", show="slope")
            fit = sm.RecursiveLS(df["signal"].to_numpy(float),
                                 sm.add_constant(df["vibration"].to_numpy(float))).fit()   # (1)
            b = np.asarray(fit.recursive_coefficients.filtered[1], dtype=float)
            b[:int(fit.nobs_diffuse)] = np.nan
            df["b"] = b
            df
        """},
        compare="table", tolerance=1e-8,
        choices=("the least-squares slope of the rows so far (statsmodels RecursiveLS), empty for the first rows "
                 "that cannot give one.",),
        also="An empty cell's row stays empty and is left out of the rows after it.",
    ),
    # ================================================================ batch 4
    Entry(
        word="table.explain", option='outcome="positive numbers or zero"',
        data="job_training",
        ours="""
            table = sdata.get_example("job_training")
            table.explain("re78", using=["treat", "age"], outcome="positive numbers or zero")
        """,
        code={"statsmodels": """
            import pandas as pd, statsmodels.api as sm
            df = pd.read_csv("job_training.csv")
            # explain("re78", using=["treat", "age"], outcome="positive numbers or zero")
            fit = sm.GLM(df["re78"], sm.add_constant(df[["treat", "age"]]),
                         family=sm.families.Tweedie(var_power=1.5, link=sm.families.links.Log())   # (1)
                         ).fit(method="IRLS", tol=1e-10, maxiter=100, scale="X2", use_t=True)       # (2)
            {"log ratio of averages": fit.params["treat"], "standard error": fit.bse["treat"]}
        """},
        compare="result", row="treat", fields=("log ratio of averages", "standard error"), tolerance=1e-9,
        choices=("the Tweedie family with spread_power=1.5 and a log link (as R statmod::tweedie(var.power = 1.5, "
                 "link.power = 0)); spread_power= sets the power.",
                 "the dispersion from the Pearson chi-square and t-based p-values, as R summary.glm().",),
        also="simplydata says Tweedie has no AIC in R (NA) and why.",
    ),
    Entry(
        word="table.explain", option='outcome="positive numbers with a long tail"',
        data="school",
        ours="""
            table = sdata.get_example("school")
            table.explain("marks", using=["hours"], outcome="positive numbers with a long tail")
        """,
        code={"statsmodels": """
            import pandas as pd, statsmodels.api as sm
            df = pd.read_csv("school.csv")
            # explain("marks", using=["hours"], outcome="positive numbers with a long tail")
            fit = sm.GLM(df["marks"], sm.add_constant(df[["hours"]]),
                         family=sm.families.InverseGaussian(link=sm.families.links.Log())   # (1)
                         ).fit(method="IRLS", tol=1e-10, maxiter=100, scale="X2", use_t=True)
            {"log ratio of averages": fit.params["hours"], "standard error": fit.bse["hours"]}
        """},
        compare="result", row="hours", fields=("log ratio of averages", "standard error"), tolerance=1e-9,
        choices=("the inverse Gaussian family with a log link, so effects multiply the average (R glm(family = "
                 "inverse.gaussian(link = \"log\"))); link=\"inverse squared\" is the family's canonical link.",),
        also="simplydata says the inverse Gaussian has a longer tail than Gamma.",
    ),
    Entry(
        word="table.explain", option='link="cauchit"',
        data="school",
        ours="""
            table = sdata.get_example("school")
            table.explain("passed", using=["hours"], outcome="yes or no")
            table.explain("passed", using=["hours"], outcome="yes or no", link="cauchit")
        """,
        code={"statsmodels": """
            import pandas as pd, statsmodels.api as sm
            df = pd.read_csv("school.csv")
            # explain("passed", using=["hours"], outcome="yes or no", link="cauchit")
            y = (df["passed"] == "yes").astype(float)
            fit = sm.GLM(y, sm.add_constant(df[["hours"]]),
                         family=sm.families.Binomial(link=sm.families.links.Cauchy())   # (1)
                         ).fit(method="IRLS", tol=1e-10, maxiter=50)
            {"estimate (cauchit scale)": fit.params["hours"], "standard error": fit.bse["hours"]}
        """},
        compare="result", row="hours", fields=("estimate (cauchit scale)", "standard error"), tolerance=1e-8,
        choices=("the Cauchy link (statsmodels links.Cauchy(), as R binomial(link = \"cauchit\")).",),
        also="The first line fits the usual logistic model, for its AIC. simplydata says the effects are on the "
             "cauchit scale, not odds ratios.",
    ),
    Entry(
        word="table.explain", option='link="log-log"',
        data="school",
        ours="""
            table = sdata.get_example("school")
            table.explain("passed", using=["hours"], outcome="yes or no", link="log-log")
        """,
        code={"statsmodels": """
            import pandas as pd, statsmodels.api as sm
            df = pd.read_csv("school.csv")
            # explain("passed", using=["hours"], outcome="yes or no", link="log-log")
            y = (df["passed"] == "yes").astype(float)
            fit = sm.GLM(y, sm.add_constant(df[["hours"]]),
                         family=sm.families.Binomial(link=sm.families.links.LogLog())   # (1)
                         ).fit(method="IRLS", tol=1e-10, maxiter=50)
            {"estimate (log-log scale)": fit.params["hours"], "standard error": fit.bse["hours"]}
        """},
        compare="result", row="hours", fields=("estimate (log-log scale)", "standard error"), tolerance=1e-8,
        choices=("the log-log link, -log(-log(p)) (statsmodels links.LogLog(); R has no log-log link of its own, "
                 "so R checks it as glm on 1 - y with the cloglog link).",),
        also="link=\"log of one minus\" is statsmodels links.LogC().",
    ),
    Entry(
        word="table.explain", option='outcome="counts with any spread"',
        data="school",
        ours="""
            table = sdata.get_example("school")
            table.explain("days_absent", using=["hours"], outcome="counts with any spread")
        """,
        code={"statsmodels": """
            import pandas as pd, statsmodels.api as sm
            from statsmodels.discrete.discrete_model import GeneralizedPoisson
            df = pd.read_csv("school.csv")
            # explain("days_absent", using=["hours"], outcome="counts with any spread")
            model = GeneralizedPoisson(df["days_absent"], sm.add_constant(df[["hours"]]), p=1)   # (2)
            first = model.fit(method="bfgs", maxiter=5000, gtol=1e-10, disp=0)          # (1)
            fit = model.fit(start_params=first.params, method="newton", maxiter=200, disp=0)
            {"log rate ratio": fit.params["hours"], "standard error": fit.bse["hours"]}
        """},
        compare="result", row="hours", fields=("log rate ratio", "standard error"), tolerance=1e-6,
        choices=(COUNT_CHOICE,
                 "generalised Poisson with p=1 (GP-1, as R VGAM genpoisson1), for counts that vary less or more than "
                 "Poisson allows.",),
        also="simplydata prints alpha and says whether the counts vary less or more than Poisson.",
    ),
    Entry(
        word="table.explain", option="spread_power=",
        data="school",
        ours="""
            table = sdata.get_example("school")
            table.explain("days_absent", using=["hours"], outcome="counts that vary a lot", spread_power=1)
        """,
        code={"statsmodels": """
            import pandas as pd, statsmodels.api as sm
            from statsmodels.discrete.discrete_model import NegativeBinomialP
            df = pd.read_csv("school.csv")
            # explain("days_absent", using=["hours"], outcome="counts that vary a lot", spread_power=1)
            model = NegativeBinomialP(df["days_absent"], sm.add_constant(df[["hours"]]), p=1)   # (2)
            first = model.fit(method="bfgs", maxiter=5000, gtol=1e-10, disp=0)          # (1)
            fit = model.fit(start_params=first.params, method="newton", maxiter=200, disp=0)
            {"log rate ratio": fit.params["hours"], "standard error": fit.bse["hours"]}
        """},
        compare="result", row="hours", fields=("log rate ratio", "standard error"), tolerance=1e-6,
        choices=(COUNT_CHOICE,
                 "NB1, the spread growing in step with the average (statsmodels NegativeBinomialP(p=1)); "
                 "spread_power=2 is the usual NB2 of R MASS::glm.nb().",),
        also="simplydata refuses spread_power= with the outcomes that do not take it, and says which do.",
    ),
    Entry(
        word="table.explain", option='outcome="counts above zero"',
        data="fruit",
        ours="""
            table = sdata.get_example("fruit")
            table.explain("count", using=["price"], outcome="counts above zero")
        """,
        code={"statsmodels": """
            import pandas as pd, statsmodels.api as sm
            from statsmodels.discrete.truncated_model import TruncatedLFPoisson
            df = pd.read_csv("fruit.csv")
            # explain("count", using=["price"], outcome="counts above zero")
            model = TruncatedLFPoisson(df["count"], sm.add_constant(df[["price"]]), truncation=0)   # (2)
            first = model.fit(method="bfgs", maxiter=5000, gtol=1e-10, disp=0)          # (1)
            fit = model.fit(start_params=first.params, method="newton", maxiter=200, disp=0)
            {"log rate ratio": fit.params["price"], "standard error": fit.bse["price"]}
        """},
        compare="result", row="price", fields=("log rate ratio", "standard error"), tolerance=1e-6,
        choices=(COUNT_CHOICE,
                 "zero-truncated Poisson, for counts that cannot be 0 (statsmodels TruncatedLFPoisson(truncation=0), "
                 "as R VGAM pospoisson).",),
        also="simplydata refuses a column with zeros and points to outcome=\"counts\".",
    ),
    Entry(
        word="table.explain", option='outcome="counts above zero that vary a lot"',
        data="fruit",
        ours="""
            table = sdata.get_example("fruit")
            table.explain("count", using=["price"], outcome="counts above zero that vary a lot")
        """,
        code={"statsmodels": """
            import pandas as pd, statsmodels.api as sm
            from statsmodels.discrete.truncated_model import TruncatedLFNegativeBinomialP
            df = pd.read_csv("fruit.csv")
            # explain("count", using=["price"], outcome="counts above zero that vary a lot")
            model = TruncatedLFNegativeBinomialP(df["count"], sm.add_constant(df[["price"]]),
                                                 truncation=0)              # (2)
            first = model.fit(method="bfgs", maxiter=5000, gtol=1e-10, disp=0)          # (1)
            fit = model.fit(start_params=first.params, method="newton", maxiter=200, disp=0)
            {"log rate ratio": fit.params["price"], "standard error": fit.bse["price"]}
        """},
        compare="result", row="price", fields=("log rate ratio", "standard error"), tolerance=1e-5,
        choices=(COUNT_CHOICE,
                 "zero-truncated negative binomial (statsmodels TruncatedLFNegativeBinomialP, NB2, as R VGAM "
                 "posnegbinomial).",),
        also="simplydata prints the spread parameter and refuses a column with zeros.",
    ),
    Entry(
        word="table.explain", option='outcome="counts with many zeros and any spread"',
        data="meadow",
        ours="""
            table = sdata.get_example("meadow")
            table.explain("thistle", using=["nettle"], outcome="counts with many zeros and any spread",
                          zero_part_using=["moss"])
        """,
        code={"statsmodels": """
            import pandas as pd, statsmodels.api as sm
            from statsmodels.discrete.count_model import ZeroInflatedGeneralizedPoisson
            df = pd.read_csv("meadow.csv")
            # explain("thistle", using=["nettle"], outcome="counts with many zeros and any spread", ...)
            model = ZeroInflatedGeneralizedPoisson(df["thistle"], sm.add_constant(df[["nettle"]]),
                                                   exog_infl=sm.add_constant(df[["moss"]]),
                                                   inflation="logit", p=1)  # (2)
            first = model.fit(method="bfgs", maxiter=5000, gtol=1e-10, disp=0)          # (1)
            fit = model.fit(start_params=first.params, method="newton", maxiter=200, disp=0)
            {"log ratio": fit.params["nettle"], "standard error": fit.bse["nettle"]}
        """},
        compare="result", row="nettle", fields=("log ratio", "standard error"), tolerance=1e-5,
        choices=(COUNT_CHOICE,
                 "zero-inflated generalised Poisson with p=1 and a logistic zero part (statsmodels "
                 "ZeroInflatedGeneralizedPoisson; its own default is p=2), zero_part_using= the zero part's "
                 "columns.",),
        also="The row compared is the count part; simplydata prints both parts.",
    ),
    Entry(
        word="table.explain", option='matched_by= with outcome="counts"',
        data="deaths_by_age",
        ours="""
            table = sdata.get_example("deaths_by_age")
            table.explain("deaths", using=["age_band"], outcome="counts", matched_by="county")
        """,
        code={"statsmodels": """
            import pandas as pd
            from statsmodels.discrete.conditional_models import ConditionalPoisson
            df = pd.read_csv("deaths_by_age.csv")
            # explain("deaths", using=["age_band"], outcome="counts", matched_by="county")
            X = pd.get_dummies(df["age_band"], drop_first=True, dtype=float)
            fit = ConditionalPoisson(df["deaths"], X, groups=df["county"]).fit(
                method="newton", maxiter=200, disp=0)                       # (1)
            {"log rate ratio": fit.params.iloc[0], "standard error": fit.bse.iloc[0]}
        """},
        compare="result", fields=("log rate ratio", "standard error"), tolerance=1e-9,
        choices=("conditional Poisson regression, each county compared only with itself (statsmodels "
                 "ConditionalPoisson, Newton's method; the same effects as R glm(family = poisson) with one level "
                 "per county).",),
        also="The row compared is the second age band against the first. The numbers of deaths are compared, not "
             "deaths per person, so it is a ratio of rates only when the groups are the same size. simplydata "
             "refuses sets over 8 rows for "
             "outcome=\"groups\" (statsmodels ConditionalMNLogit goes through every ordering).",
    ),
    # ================================================================ batch 5
    Entry(
        word="table.find_correlation_between", option="giving_outliers_less_weight=",
        data="ability_tests",
        ours="""
            table = sdata.get_example("ability_tests")
            table.find_correlation_between("x1", "x2", "x3", show="covariance", giving_outliers_less_weight=True)
        """,
        code={"statsmodels": """
            import pandas as pd
            from statsmodels.robust.covariance import CovDetMCD
            df = pd.read_csv("ability_tests.csv")
            # find_correlation_between("x1", "x2", "x3", show="covariance", giving_outliers_less_weight=True)
            fit = CovDetMCD(df[["x1", "x2", "x3"]].to_numpy(float)).fit(None)   # (1)
            pd.DataFrame(fit.cov, columns=["x1", "x2", "x3"]).assign(column=["x1", "x2", "x3"])[
                ["column", "x1", "x2", "x3"]]
        """},
        compare="table", tolerance=1e-12,
        choices=("the minimum covariance determinant estimate with statsmodels' defaults (statsmodels "
                 "robust.covariance.CovDetMCD().fit(None), the shape of R robustbase::covMcd()).",),
        also="simplydata also prints the robust averages and says which rows were given less weight.",
    ),
    Entry(
        word="table.find_correlation_between", option='giving_outliers_less_weight="MM"',
        data="ability_tests",
        ours="""
            table = sdata.get_example("ability_tests")
            table.find_correlation_between("x1", "x2", "x3", show="covariance", giving_outliers_less_weight="MM")
        """,
        code={"statsmodels": """
            import pandas as pd
            from statsmodels.robust.covariance import CovDetMM
            df = pd.read_csv("ability_tests.csv")
            # find_correlation_between("x1", "x2", "x3", show="covariance", giving_outliers_less_weight="MM")
            fit = CovDetMM(df[["x1", "x2", "x3"]].to_numpy(float)).fit()   # (1)
            pd.DataFrame(fit.cov, columns=["x1", "x2", "x3"]).assign(column=["x1", "x2", "x3"])[
                ["column", "x1", "x2", "x3"]]
        """},
        compare="table", tolerance=1e-12,
        choices=("the MM-estimate of the covariance with statsmodels' defaults (statsmodels "
                 "robust.covariance.CovDetMM); \"S\" is CovDetS and \"M\" CovM.",),
        also="simplydata says when the M-estimator does not settle, instead of giving its last step.",
    ),
    Entry(
        word="table.explain", option='giving_outliers_less_weight="MM"',
        data="school",
        ours="""
            table = sdata.get_example("school")
            table.explain("marks", using=["hours", "sleep"], giving_outliers_less_weight="MM")
        """,
        code={"statsmodels": """
            import pandas as pd, statsmodels.api as sm
            from statsmodels.robust import RLMDetSMM
            df = pd.read_csv("school.csv").dropna(subset=["marks", "hours", "sleep"])
            # explain("marks", using=["hours", "sleep"], giving_outliers_less_weight="MM")
            fit = RLMDetSMM(df["marks"].to_numpy(float),
                            sm.add_constant(df[["hours", "sleep"]].to_numpy(float))).fit()   # (1)
            {"estimate": fit.params[1], "standard error": fit.bse[1]}
        """},
        compare="result", row="hours", fields=("estimate", "standard error"), tolerance=1e-10,
        choices=("the MM-estimator with statsmodels' defaults, an S-estimate to start then Tukey's biweight at 95 % "
                 "efficiency (statsmodels RLMDetSMM, the method of R robustbase::lmrob()).",),
        also="simplydata prints the S-estimator's scale and says the MM-estimator also resists unusual values in the "
             "using= columns.",
    ),
    Entry(
        word="table.explain", option='giving_outliers_less_weight="S"',
        data="school",
        ours="""
            table = sdata.get_example("school")
            table.explain("marks", using=["hours", "sleep"], giving_outliers_less_weight="S")
        """,
        code={"statsmodels": """
            import pandas as pd, statsmodels.api as sm
            from statsmodels.robust import RLMDetS
            df = pd.read_csv("school.csv").dropna(subset=["marks", "hours", "sleep"])
            # explain("marks", using=["hours", "sleep"], giving_outliers_less_weight="S")
            y, X = df["marks"].to_numpy(float), sm.add_constant(df[["hours", "sleep"]].to_numpy(float))
            fit = RLMDetS(y, X).fit(h=max(len(y) // 2 + 1, X.shape[1] + 1))   # (1)
            {"estimate": fit.params[1], "standard error": fit.bse[1]}
        """},
        compare="result", row="hours", fields=("estimate", "standard error"), tolerance=1e-10,
        choices=("the S-estimator with half the rows plus one in each start (statsmodels RLMDetS().fit(h=)).",),
        also="simplydata says the S-estimator is there for experts and the MM-estimator is the usual choice.",
    ),
    Entry(
        word="table.find_summary_of", option='show="huber scale"',
        data="school",
        ours="""
            table = sdata.get_example("school")
            table.find_summary_of("marks", show=["huber scale"])
        """,
        code={"statsmodels": """
            import pandas as pd, statsmodels.api as sm
            df = pd.read_csv("school.csv")
            # find_summary_of("marks", show=["huber scale"])
            location, scale = sm.robust.scale.huber(df["marks"].dropna().to_numpy(float))   # (1)
            {"huber scale": float(scale)}
        """},
        compare="result", fields=("huber scale",), tolerance=1e-12,
        choices=("Huber's proposal 2 for the location and the scale together (statsmodels robust.scale.huber, as R "
                 "MASS::hubers()).",),
        also="Values that do not differ give an empty cell with the reason.",
    ),
    Entry(
        word="table.fit_distribution_to", option="a list of columns",
        data="island",
        ours="""
            table = sdata.get_example("island")
            density = table.fit_distribution_to(["east", "north"], "kernel density")
            density.find_density_at({"east": [4, 10], "north": [7, 2.5]})
        """,
        code={"statsmodels": """
            import numpy as np, pandas as pd
            from statsmodels.nonparametric.kernel_density import KDEMultivariate
            df = pd.read_csv("island.csv")
            # fit_distribution_to(["east", "north"], "kernel density"), then the density at two points
            kde = KDEMultivariate(df[["east", "north"]].to_numpy(float), var_type="cc",
                                  bw="normal_reference")                    # (1)
            list(kde.pdf(np.array([[4.0, 7.0], [10.0, 2.5]])))
        """},
        compare="value", tolerance=1e-12,
        choices=("normal-reference bandwidths, one for each column (statsmodels KDEMultivariate(bw="
                 "\"normal_reference\")); smoothness= gives them.",),
        also="The density of several columns answers find_density_at and find_chance_that_value with a dictionary; "
             "the words that need one column say so.",
    ),
    Entry(
        word="table.fit_distribution_to", option="given=",
        data="school",
        ours="""
            table = sdata.get_example("school")
            density = table.fit_distribution_to("marks", "kernel density", given="hours")
            density.find_density_at({"marks": 60, "hours": 5})
        """,
        code={"statsmodels": """
            import numpy as np, pandas as pd
            from statsmodels.nonparametric.kernel_density import KDEMultivariateConditional
            df = pd.read_csv("school.csv")[["marks", "hours"]].dropna()
            # fit_distribution_to("marks", "kernel density", given="hours"), then the density at a point
            kde = KDEMultivariateConditional(endog=df[["marks"]].to_numpy(float), exog=df[["hours"]].to_numpy(float),
                                             dep_type="c", indep_type="c", bw="normal_reference")   # (1)
            float(np.ravel(kde.pdf(np.array([[60.0]]), np.array([[5.0]])))[0])
        """},
        compare="value", tolerance=1e-12,
        choices=("the conditional kernel density with normal-reference bandwidths (statsmodels "
                 "KDEMultivariateConditional).",),
        also="simplydata says the density is of marks for each value of hours.",
    ),
    Entry(
        word="table.fit_distribution_to", option='window_shape="gamma"',
        data="trial",
        ours="""
            table = sdata.get_example("trial")
            density = table.fit_distribution_to("days", "kernel density", window_shape="gamma", smoothness=20)
            density.find_density_at([10, 300])
        """,
        code={"statsmodels": """
            import numpy as np, pandas as pd
            from statsmodels.nonparametric.kernels_asymmetric import pdf_kernel_asym
            x = pd.read_csv("trial.csv")["days"].dropna().to_numpy(float)
            # fit_distribution_to("days", "kernel density", window_shape="gamma", smoothness=20), at 10 and 300
            list(pdf_kernel_asym(np.array([10.0, 300.0]), x, 20.0, "gamma"))   # (1)
        """},
        compare="value", tolerance=1e-12,
        choices=("Chen's gamma kernel with the bandwidth smoothness= (statsmodels pdf_kernel_asym and cdf_kernel_asym, "
                 "kernel_type=\"gamma\"), so values below 0 get no density.",),
        also="simplydata needs smoothness= with the gamma kernel and refuses values below 0.",
    ),
    Entry(
        word="table.add_smoothed_column", option='test_method="kernel"',
        data="trial",
        ours="""
            table = sdata.get_example("trial")
            table.add_smoothed_column("days_smoothed", from_column="days", test_method="kernel", sorted_by="age")
        """,
        code={"statsmodels": """
            import numpy as np, pandas as pd
            from statsmodels.nonparametric.kernel_regression import KernelReg
            df = pd.read_csv("trial.csv")
            # add_smoothed_column("days_smoothed", from_column="days", test_method="kernel", sorted_by="age")
            model = KernelReg(df["days"].to_numpy(float), df["age"].to_numpy(float), var_type="c")   # (1)
            df["days_smoothed"] = np.asarray(model.fit(data_predict=df["age"].to_numpy(float))[0])
            df
        """},
        compare="table", tolerance=1e-10,
        choices=("local linear kernel regression with the bandwidth by least-squares cross-validation, statsmodels "
                 "KernelReg's defaults.",),
        also="simplydata prints the bandwidth; for_each_group_in= fits each group on its own.",
    ),
    Entry(
        word="table.compare_spreads_of", option='against="no links"',
        data="ability_tests",
        ours="""
            table = sdata.get_example("ability_tests")
            table.compare_spreads_of(["x1", "x2", "x3"], against="no links")
        """,
        code={"statsmodels": """
            import numpy as np, pandas as pd
            from statsmodels.stats.multivariate import test_cov_diagonal
            x = pd.read_csv("ability_tests.csv")[["x1", "x2", "x3"]].dropna().to_numpy(float)
            # compare_spreads_of(["x1", "x2", "x3"], against="no links")
            r = test_cov_diagonal(np.cov(x, rowvar=False, ddof=1), len(x))   # (1)
            {"statistic": float(r.statistic), "p-value": float(r.pvalue)}
        """},
        compare="result", fields=("statistic", "p-value"), tolerance=1e-12,
        choices=("the likelihood-ratio test of a diagonal covariance matrix (statsmodels test_cov_diagonal, as R "
                 "psych::cortest.bartlett()).",),
        also="simplydata gives the same columns as Box's M test, its sibling.",
    ),
    Entry(
        word="table.compare_spreads_of", option='against="same spread and no links"',
        data="ability_tests",
        ours="""
            table = sdata.get_example("ability_tests")
            table.compare_spreads_of(["x1", "x2", "x3"], against="same spread and no links")
        """,
        code={"statsmodels": """
            import numpy as np, pandas as pd
            from statsmodels.stats.multivariate import test_cov_spherical
            x = pd.read_csv("ability_tests.csv")[["x1", "x2", "x3"]].dropna().to_numpy(float)
            # compare_spreads_of(["x1", "x2", "x3"], against="same spread and no links")
            r = test_cov_spherical(np.cov(x, rowvar=False, ddof=1), len(x))   # (1)
            {"statistic": float(r.statistic), "p-value": float(r.pvalue)}
        """},
        compare="result", fields=("statistic", "p-value"), tolerance=1e-12,
        choices=("the test of a spherical covariance matrix (statsmodels test_cov_spherical; the statistic of R "
                 "mauchly.test(), whose p-value adds Box's second-order term).",),
        also="simplydata gives the same columns as Box's M test, its sibling.",
    ),
    Entry(
        word="table.compare_spreads_of", option="against= a list of lists",
        data="ability_tests",
        ours="""
            table = sdata.get_example("ability_tests")
            table.compare_spreads_of(["x1", "x2", "x3", "x4"], against=[["x1", "x3"], ["x2", "x4"]])
        """,
        code={"statsmodels": """
            import numpy as np, pandas as pd
            from statsmodels.stats.multivariate import test_cov_blockdiagonal
            x = pd.read_csv("ability_tests.csv")[["x1", "x3", "x2", "x4"]].dropna().to_numpy(float)
            # compare_spreads_of(["x1", "x2", "x3", "x4"], against=[["x1", "x3"], ["x2", "x4"]])
            r = test_cov_blockdiagonal(np.cov(x, rowvar=False, ddof=1), len(x), [2, 2])   # (1)
            {"statistic": float(r.statistic), "p-value": float(r.pvalue)}
        """},
        compare="result", fields=("statistic", "p-value"), tolerance=1e-12,
        choices=("the columns put in the order of the blocks, then the test of a block-diagonal covariance matrix "
                 "(statsmodels test_cov_blockdiagonal); a grid is test_cov.",),
        also="simplydata refuses blocks that do not hold each listed column once.",
    ),
    Entry(
        word="table.compare_average_to", option="a list of columns",
        data="school",
        ours="""
            table = sdata.get_example("school")
            table.compare_average_to(["marks", "sleep"], [60, 8])
        """,
        code={"statsmodels": """
            import pandas as pd
            from statsmodels.stats.multivariate import confint_mvmean, test_mvmean
            x = pd.read_csv("school.csv")[["marks", "sleep"]].dropna().to_numpy(float)
            # compare_average_to(["marks", "sleep"], [60, 8])
            t = test_mvmean(x, [60, 8])                                     # (1)
            low, high, _ = confint_mvmean(x, alpha=0.05)                   # (2)
            {"p-value": float(t.pvalue), "average of marks 95 % CI low": float(low[0]),
             "average of sleep 95 % CI high": float(high[1])}
        """},
        compare="result", fields=("p-value", "average of marks 95 % CI low", "average of sleep 95 % CI high"),
        tolerance=1e-12,
        choices=("Hotelling's test of several averages at once (statsmodels test_mvmean, as R "
                 "DescTools::HotellingsT2Test()).",
                 "the interval of each average on its own (statsmodels confint_mvmean, as R t.test()); interval= "
                 "sets their level.",),
        also="simplydata names each average against its value.",
    ),
    # ================================================================ batch 6
    Entry(
        word="table.compare_percent_to", option="same_within=",
        data="clinic",
        ours="""
            table = sdata.get_example("clinic")
            table.compare_percent_to("infected", value="yes", percent=30, same_within=10)
        """,
        code={"statsmodels": """
            import pandas as pd
            from statsmodels.stats.proportion import binom_tost
            df = pd.read_csv("clinic.csv").dropna(subset=["infected"])
            # compare_percent_to("infected", value="yes", percent=30, same_within=10)
            hits, n = int((df["infected"] == "yes").sum()), len(df)
            p, p_low, p_high = binom_tost(hits, n, 0.20, 0.40)              # (1)
            {"p-value": float(p), "p-value against the low margin": float(p_low),
             "p-value against the high margin": float(p_high)}
        """},
        compare="result", fields=("p-value", "p-value against the low margin", "p-value against the high margin"),
        tolerance=1e-12,
        choices=("two one-sided exact binomial tests at percent= minus and plus same_within= (statsmodels "
                 "binom_tost), with the 90 % exact interval that goes with them.",),
        also="The answer is one of three: the same within the margin, different, or the data cannot tell.",
    ),
    Entry(
        word="table.compare_percent_to", option='same_within= with p_value_by="formula"',
        data="clinic",
        ours="""
            table = sdata.get_example("clinic")
            table.compare_percent_to("infected", value="yes", percent=20, same_within=[-5, 10], p_value_by="formula")
        """,
        code={"statsmodels": """
            import pandas as pd
            from statsmodels.stats.proportion import proportions_ztost
            df = pd.read_csv("clinic.csv").dropna(subset=["infected"])
            # compare_percent_to("infected", value="yes", percent=20, same_within=[-5, 10], p_value_by="formula")
            hits, n = int((df["infected"] == "yes").sum()), len(df)
            p, low, high = proportions_ztost(hits, n, 0.15, 0.30, prop_var="limits")   # (1)
            {"p-value": float(p), "p-value against the low margin": float(low[1]),
             "p-value against the high margin": float(high[1])}
        """},
        compare="result", fields=("p-value", "p-value against the low margin", "p-value against the high margin"),
        tolerance=1e-12,
        choices=("two one-sided z-tests with the variance at each margin (statsmodels proportions_ztost(prop_var="
                 "\"limits\")), with the 90 % Wilson interval.",),
        also="A margin given as [-5, 10] is lopsided: 5 points below and 10 above.",
    ),
    Entry(
        word="table.compare_percent_to", option='p_value_by="formula"',
        data="school",
        ours="""
            table = sdata.get_example("school")
            table.compare_percent_to("passed", value="yes", percent=50, p_value_by="formula")
        """,
        code={"statsmodels": """
            import pandas as pd
            from statsmodels.stats.proportion import proportions_ztest
            df = pd.read_csv("school.csv").dropna(subset=["passed"])
            # compare_percent_to("passed", value="yes", percent=50, p_value_by="formula")
            hits, n = int((df["passed"] == "yes").sum()), len(df)
            z, p = proportions_ztest(hits, n, value=0.5, prop_var=0.5)      # (1)
            {"statistic": float(z), "p-value": float(p)}
        """},
        compare="result", fields=("statistic", "p-value"), tolerance=1e-12,
        choices=("the z-test with the variance at the percent tested (statsmodels proportions_ztest(prop_var=0.5), as "
                 "R prop.test(correct = FALSE)); statsmodels' own default takes it at the data's percent.",),
        also="Without p_value_by= simplydata gives the exact binomial test, the safer test for small counts.",
    ),
    Entry(
        word="table.compare_averages_of", option="same_within= (3 groups)",
        data="clinic",
        ours="""
            table = sdata.get_example("clinic")
            table.compare_averages_of("pain_week_0", for_each_group_in="age_group", same_within=0.5)
        """,
        code={"statsmodels": """
            import pandas as pd
            from statsmodels.stats.oneway import equivalence_oneway
            df = pd.read_csv("clinic.csv").dropna(subset=["pain_week_0", "age_group"])
            # compare_averages_of("pain_week_0", for_each_group_in="age_group", same_within=0.5)
            groups = [df.loc[df["age_group"] == g, "pain_week_0"].to_numpy(float)
                      for g in sorted(df["age_group"].unique())]
            r = equivalence_oneway(groups, 0.5, use_var="unequal", margin_type="wellek")   # (1)
            {"statistic": float(r.statistic), "p-value": float(r.pvalue), "effect size": float(r.effectsize)}
        """},
        compare="result", fields=("statistic", "p-value", "effect size"), tolerance=1e-12,
        choices=("Wellek's equivalence test of 3 or more averages, the margin in standard deviations, with Welch's "
                 "ANOVA (statsmodels equivalence_oneway(use_var=\"unequal\", margin_type=\"wellek\")); "
                 "test_method=\"anova\" uses equal spreads.",),
        also="The effect size is Wellek's psi squared; simplydata says whether the groups are the same within the "
             "margin.",
    ),
    Entry(
        word="table.compare_spreads_of", option="same_within=",
        data="clinic",
        ours="""
            table = sdata.get_example("clinic")
            table.compare_spreads_of("pain_week_0", for_each_group_in="age_group", same_within=0.5)
        """,
        code={"statsmodels": """
            import pandas as pd
            from statsmodels.stats.oneway import equivalence_scale_oneway, wellek_to_f2
            df = pd.read_csv("clinic.csv").dropna(subset=["pain_week_0", "age_group"])
            # compare_spreads_of("pain_week_0", for_each_group_in="age_group", same_within=0.5)
            groups = [df.loc[df["age_group"] == g, "pain_week_0"].to_numpy(float)
                      for g in sorted(df["age_group"].unique())]
            r = equivalence_scale_oneway(groups, wellek_to_f2(0.5, 3))      # (1)
            {"statistic": float(r.statistic), "p-value": float(r.pvalue), "effect size": float(r.effectsize)}
        """},
        compare="result", fields=("statistic", "p-value", "effect size"), tolerance=1e-12,
        choices=("the equivalence test of the spreads, the margin given as Wellek's psi and turned into Cohen's f "
                 "squared (statsmodels equivalence_scale_oneway with wellek_to_f2).",),
        also="The effect size is Cohen's f squared.",
    ),
    Entry(
        word="sdata.find_how_many_needed", option='for_test="compare_percent_to"',
        ours="""
            sdata.find_how_many_needed(for_test="compare_percent_to", percents=[50], same_within=10)
        """,
        code={"statsmodels": """
            from statsmodels.stats.proportion import power_binom_tost
            # find_how_many_needed(for_test="compare_percent_to", percents=[50], same_within=10)
            n = 1
            while power_binom_tost(0.4, 0.6, n, p_alt=0.5, alpha=0.05) < 0.8:   # (1)
                n += 1
            {"values per group": n, "power with that many": float(power_binom_tost(0.4, 0.6, n, p_alt=0.5))}
        """},
        compare="result", fields=("values per group", "power with that many"), tolerance=1e-12,
        choices=("statsmodels has no solver for this power, so the number is the first whole number whose power "
                 "(statsmodels power_binom_tost) reaches power=; test_method=\"z\" uses power_ztost_prop.",),
        also="simplydata asks up to 1,000,000 values and says when no number reaches the power.",
    ),
    Entry(
        word="sdata.find_how_many_needed", option="rates=",
        ours="""
            sdata.find_how_many_needed(for_test="compare_rates", rates=[0.3, 0.2], time=2)
        """,
        code={"statsmodels": """
            from statsmodels.stats.rates import power_poisson_ratio_2indep
            # find_how_many_needed(for_test="compare_rates", rates=[0.3, 0.2], time=2)
            def power(n):
                return float(power_poisson_ratio_2indep(0.3, 0.2, n, exposure=2, value=1, alternative="two-sided",
                                                        return_results=False))   # (1)
            n = 1
            while power(n) < 0.8:
                n += 1
            {"values per group": n, "power with that many": power(n)}
        """},
        compare="result", fields=("values per group", "power with that many"), tolerance=1e-12,
        choices=("the power of the test of the ratio of two rates (statsmodels power_poisson_ratio_2indep), and the "
                 "first whole number whose power reaches power=.",),
        also="same_within= plans their equivalence; rates=[0.3], difference=0.1 the difference of the rates.",
    ),
    Entry(
        word="sdata.find_how_many_needed", option="extra_spread=",
        ours="""
            sdata.find_how_many_needed(for_test="compare_rates", rates=[0.3, 0.2], outcome="counts that vary a lot",
                                       extra_spread=0.5, time=2)
        """,
        code={"statsmodels": """
            from statsmodels.stats.rates import power_negbin_ratio_2indep
            # find_how_many_needed(for_test="compare_rates", rates=[0.3, 0.2], ..., extra_spread=0.5, time=2)
            def power(n):
                return float(power_negbin_ratio_2indep(0.3, 0.2, n, exposure=2, value=1, dispersion=0.5,
                                                       alternative="two-sided", return_results=False))   # (1)
            n = 1
            while power(n) < 0.8:
                n += 1
            {"values per group": n, "power with that many": power(n)}
        """},
        compare="result", fields=("values per group", "power with that many"), tolerance=1e-12,
        choices=("negative binomial counts with the dispersion extra_spread= (statsmodels power_negbin_ratio_2indep), "
                 "and the first whole number whose power reaches power=.",),
        also="extra_spread= goes with outcome=\"counts that vary a lot\"; simplydata names the rates and the spread.",
    ),
    Entry(
        word="sdata.find_chance_of_finding", option="same_within= (3 groups)",
        ours="""
            sdata.find_chance_of_finding(for_test="compare_averages", groups=4, same_within=0.4, values_per_group=50)
        """,
        code={"statsmodels": """
            from statsmodels.stats.oneway import power_equivalence_oneway
            # find_chance_of_finding(for_test="compare_averages", groups=4, same_within=0.4, values_per_group=50)
            power = power_equivalence_oneway(0.0, 0.4, 200, n_groups=4, margin_type="wellek")   # (1)
            {"power": float(power)}
        """},
        compare="result", fields=("power",), tolerance=1e-12,
        choices=("the power of Wellek's equivalence test of several averages, all the values together (statsmodels "
                 "power_equivalence_oneway(margin_type=\"wellek\")); effect_size= is Cohen's f of the true "
                 "differences, 0 by default.",),
        also="simplydata says the margin is in standard deviations.",
    ),
    Entry(
        word="sdata.find_how_many_needed", option='test_method="cohen\'s h"',
        ours="""
            sdata.find_how_many_needed(for_test="compare_counts", percents=[30, 15], test_method="cohen's h")
        """,
        code={"statsmodels": """
            from statsmodels.stats.power import NormalIndPower
            from statsmodels.stats.proportion import proportion_effectsize
            # find_how_many_needed(for_test="compare_counts", percents=[30, 15], test_method="cohen's h")
            h = proportion_effectsize(0.30, 0.15)                           # (1)
            n = NormalIndPower().solve_power(effect_size=h, alpha=0.05, power=0.8)
            {"values per group (exact)": float(n)}
        """},
        compare="result", fields=("values per group (exact)",), tolerance=1e-10,
        choices=("Cohen's h, the difference of the two percents on the arcsine scale, and the normal (z) power "
                 "(statsmodels NormalIndPower, as R pwr::pwr.2p.test()).",),
        also="Without test_method= the same call is R power.prop.test(); simplydata rounds the number up.",
    ),
    Entry(
        word="sdata.find_chance_of_finding", option='test_method="z"',
        ours="""
            sdata.find_chance_of_finding(for_test="compare_averages", effect_size=0.4, sides=1, test_method="z",
                                         values_per_group=40)
        """,
        code={"statsmodels": """
            from statsmodels.stats.power import NormalIndPower
            # find_chance_of_finding(for_test="compare_averages", effect_size=0.4, sides=1, test_method="z", ...)
            power = NormalIndPower().solve_power(effect_size=0.4, nobs1=40, alpha=0.05, ratio=1.0, alternative="larger")   # (1)
            {"power": float(power)}
        """},
        compare="result", fields=("power",), tolerance=1e-12,
        choices=("the power of the z-test with a known spread (statsmodels NormalIndPower, as R pwr.norm.test()); "
                 "one sample and before and after use ratio=0.",),
        also="simplydata says the z-test needs the spread known beforehand.",
    ),
    Entry(
        word="table.explain", option='robust_errors= with link="cauchit"',
        data="school",
        ours="""
            table = sdata.get_example("school")
            table.explain("passed", using=["hours"], outcome="yes or no", link="cauchit", robust_errors=True)
        """,
        code={"statsmodels": """
            import pandas as pd, statsmodels.api as sm
            df = pd.read_csv("school.csv")
            # explain("passed", using=["hours"], outcome="yes or no", link="cauchit", robust_errors=True)
            y = (df["passed"] == "yes").astype(float)
            fit = sm.GLM(y, sm.add_constant(df[["hours"]]),
                         family=sm.families.Binomial(link=sm.families.links.Cauchy())).fit(
                method="IRLS", tol=1e-10, maxiter=50, cov_type="HC0")       # (1)
            {"estimate (cauchit scale)": fit.params["hours"], "standard error": fit.bse["hours"]}
        """},
        compare="result", row="hours", fields=("estimate (cauchit scale)", "standard error"), tolerance=1e-7,
        choices=("the HC0 sandwich of statsmodels GLM (fit(cov_type=\"HC0\")); a column gives cluster-robust errors; "
                 "HC1 to HC3 name the parent's limit.",),
        also="simplydata says the intervals are z-based with these errors.",
    ),
    # ================================================================ batch 7
    Entry(
        word="table.explain", option='within_groups="each pair its own"',
        data="clinic",
        ours="""
            table = sdata.get_example("clinic")
            table.gather_into_rows(["pain_week_0", "pain_week_4", "pain_week_8"], names_to="week", values_to="pain")
            table.sort_by("patient", "week")
            table.explain("pain", using=["week"], grouped_by="patient", effects="for the whole population",
                          within_groups="each pair its own")
        """,
        code={"statsmodels": """
            import pandas as pd, statsmodels.api as sm
            df = pd.read_csv("clinic.csv").melt(id_vars="patient", var_name="week", value_name="pain",
                                                value_vars=["pain_week_0", "pain_week_4", "pain_week_8"])
            df = df.sort_values(["patient", "week"], kind="stable").dropna(subset=["pain"])
            # explain("pain", using=["week"], grouped_by="patient", ..., within_groups="each pair its own")
            X = sm.add_constant(pd.get_dummies(df["week"], drop_first=True, dtype=float))
            fit = sm.GEE(df["pain"], X, groups=df["patient"],
                         cov_struct=sm.cov_struct.Unstructured(),
                         time=df.groupby("patient").cumcount().to_numpy()   # (1)
                         ).fit(maxiter=200, ctol=1e-10, ddof_scale=0)       # (2)
            {"estimate": fit.params["pain_week_8"], "standard error": fit.bse["pain_week_8"]}
        """},
        compare="result", row="week (pain_week_8)", fields=("estimate", "standard error"), tolerance=1e-9,
        choices=("each pair of positions in a group its own correlation, the position of each row in its group in "
                 "table order (statsmodels cov_struct=Unstructured() with time=).",
                 "robust (sandwich) standard errors and the scale without a degrees-of-freedom correction, as R "
                 "geepack.",),
        also="simplydata prints the correlation of each pair of positions.",
    ),
    Entry(
        word="table.explain", option='within_groups="by gap in time"',
        data="clinic",
        ours="""
            table = sdata.get_example("clinic")
            table.gather_into_rows(["pain_week_0", "pain_week_4", "pain_week_8"], names_to="week", values_to="pain")
            table.sort_by("patient", "week")
            table.explain("pain", using=["week"], grouped_by="patient", effects="for the whole population",
                          within_groups="by gap in time")
        """,
        code={"statsmodels": """
            import pandas as pd, statsmodels.api as sm
            df = pd.read_csv("clinic.csv").melt(id_vars="patient", var_name="week", value_name="pain",
                                                value_vars=["pain_week_0", "pain_week_4", "pain_week_8"])
            df = df.sort_values(["patient", "week"], kind="stable").dropna(subset=["pain"])
            # explain("pain", using=["week"], grouped_by="patient", ..., within_groups="by gap in time")
            X = sm.add_constant(pd.get_dummies(df["week"], drop_first=True, dtype=float))
            fit = sm.GEE(df["pain"], X, groups=df["patient"],
                         cov_struct=sm.cov_struct.Stationary(max_lag=1, grid=True)   # (1)
                         ).fit(maxiter=200, ctol=1e-10, ddof_scale=0)
            {"estimate": fit.params["pain_week_8"], "standard error": fit.bse["pain_week_8"]}
        """},
        compare="result", row="week (pain_week_8)", fields=("estimate", "standard error"), tolerance=1e-9,
        choices=("one correlation for each gap between rows of a group, up to rows_back= rows apart and 0 further "
                 "(statsmodels cov_struct=Stationary(max_lag=, grid=True)); rows_back= is 1 unless given.",),
        also="simplydata prints the correlation of each gap and notes when they make no valid correlation matrix.",
    ),
    Entry(
        word="table.explain", option='grouped_by= a list with effects="for the whole population"',
        data="school",
        ours="""
            table = sdata.get_example("school")
            table.explain("marks", using=["hours"], grouped_by=["school", "class"], effects="for the whole population")
        """,
        code={"statsmodels": """
            import pandas as pd, statsmodels.api as sm
            df = pd.read_csv("school.csv").dropna(subset=["marks", "hours", "school", "class"])
            # explain("marks", using=["hours"], grouped_by=["school", "class"], effects="for the whole population")
            fit = sm.GEE(df["marks"], sm.add_constant(df[["hours"]]), groups=df["school"],
                         dep_data=df["class"].to_numpy(),
                         cov_struct=sm.cov_struct.Nested()).fit(maxiter=200, ctol=1e-10, ddof_scale=0)   # (1)
            {"estimate": fit.params["hours"], "standard error": fit.bse["hours"]}
        """},
        compare="result", row="hours", fields=("estimate", "standard error"), tolerance=1e-9,
        choices=("GEE with classes inside schools (statsmodels cov_struct=Nested() with dep_data= the inner groups); "
                 "its variance parts are fit measures.",),
        also="simplydata prints the variance between schools, between classes inside them and within.",
    ),
    Entry(
        word="table.explain", option='outcome="ordered groups" with grouped_by=',
        data="course_feedback",
        ours="""
            table = sdata.get_example("course_feedback")
            table.explain("teaching", using=["would_recommend"], outcome="ordered groups",
                          in_order=["strongly disagree", "disagree", "neutral", "agree", "strongly agree"],
                          grouped_by="programme", effects="for the whole population")
        """,
        code={"statsmodels": """
            import numpy as np, pandas as pd, statsmodels.api as sm
            df = pd.read_csv("course_feedback.csv").dropna(subset=["teaching", "would_recommend", "programme"])
            # explain("teaching", using=["would_recommend"], outcome="ordered groups", ..., grouped_by="programme")
            order = ["strongly disagree", "disagree", "neutral", "agree", "strongly agree"]
            y = df["teaching"].map({v: float(i) for i, v in enumerate(order)}).to_numpy()
            X = pd.get_dummies(df["would_recommend"], drop_first=True, dtype=float).to_numpy()
            fit = sm.OrdinalGEE(y, X, groups=df["programme"],
                                cov_struct=sm.cov_struct.GlobalOddsRatio("ordinal")).fit(maxiter=200, ctol=1e-10)   # (1)
            {"log odds ratio": np.asarray(fit.params)[4], "standard error": np.asarray(fit.bse)[4]}
        """},
        compare="result", fields=("log odds ratio", "standard error"), tolerance=1e-9,
        choices=("ordinal GEE with one global odds ratio between rows of the same group (statsmodels OrdinalGEE with "
                 "GlobalOddsRatio(\"ordinal\")); the cut-points are given on R polr's scale, statsmodels' "
                 "intercepts with the other sign.",),
        also="The row compared is the first effect; simplydata says the global odds ratio follows the row order.",
    ),
    Entry(
        word="table.explain", option='outcome="ordered groups" with within_groups="independent"',
        data="course_feedback",
        ours="""
            table = sdata.get_example("course_feedback")
            table.explain("teaching", using=["would_recommend"], outcome="ordered groups",
                          in_order=["strongly disagree", "disagree", "neutral", "agree", "strongly agree"],
                          grouped_by="programme", effects="for the whole population", within_groups="independent")
        """,
        code={"statsmodels": """
            import numpy as np, pandas as pd, statsmodels.api as sm
            df = pd.read_csv("course_feedback.csv").dropna(subset=["teaching", "would_recommend", "programme"])
            # explain("teaching", ..., outcome="ordered groups", grouped_by="programme", within_groups="independent")
            order = ["strongly disagree", "disagree", "neutral", "agree", "strongly agree"]
            y = df["teaching"].map({v: float(i) for i, v in enumerate(order)}).to_numpy()
            X = pd.get_dummies(df["would_recommend"], drop_first=True, dtype=float).to_numpy()
            fit = sm.OrdinalGEE(y, X, groups=df["programme"],
                                cov_struct=sm.cov_struct.OrdinalIndependence()).fit(maxiter=200, ctol=1e-10)   # (1)
            {"log odds ratio": np.asarray(fit.params)[4], "standard error": np.asarray(fit.bse)[4]}
        """},
        compare="result", fields=("log odds ratio", "standard error"), tolerance=1e-9,
        choices=("ordinal GEE with independence (statsmodels OrdinalGEE with OrdinalIndependence()): the estimates of "
                 "R MASS::polr with robust standard errors.",),
        also="The row compared is the first effect.",
    ),
    # ================================================================ batch 1, 1.1: the new word
    Entry(
        word="table.find_likely_values_below_limit_of",
        ours="""
            table = sdata.table({"arsenic": [1.0, 1.0, 2.0, 3.1, 2.0, 5.2, 7.4, 1.0, 9.9, 4.3, 2.0, 6.1, 12.0, 3.3, 8.8],
                                 "below_limit": [True, True, True, False, True, False, False, True, False, False,
                                                 False, False, False, False, False]})
            table.find_likely_values_below_limit_of("arsenic", flagged_in="below_limit")
        """,
        code={"statsmodels": """
            import numpy as np, pandas as pd
            from statsmodels.imputation.ros import impute_ros
            x = np.array([1.0, 1.0, 2.0, 3.1, 2.0, 5.2, 7.4, 1.0, 9.9, 4.3, 2.0, 6.1, 12.0, 3.3, 8.8])
            below = np.array([True, True, True, False, True] + [False, False, True] + [False] * 7)
            # find_likely_values_below_limit_of("arsenic", flagged_in="below_limit")
            pd.DataFrame({"arsenic": impute_ros(x, below)})                # (1)
        """},
        compare="table", tolerance=1e-12,
        choices=("regression on order statistics with a lognormal model, the values given back in statsmodels' own "
                 "order, not put back into the rows (statsmodels impute_ros, the same values as R NADA::ros); with "
                 "too few measured values each value below a limit is half its limit, as statsmodels does.",),
        also="simplydata says the values are not put back into rows and needs a True/False column in flagged_in=.",
    ),
    # ================================================================ follow-ups: effects= on the model words
    Entry(
        word="table.add_predicted_column", option="effects=",
        data="school",
        ours="""
            table = sdata.get_example("school")
            table.add_predicted_column("marks", using=["hours"], grouped_by="school", effects="for the whole population")
        """,
        code={"statsmodels": """
            import pandas as pd, statsmodels.api as sm
            df = pd.read_csv("school.csv")
            # add_predicted_column("marks", using=["hours"], grouped_by="school", effects="for the whole population")
            fit = sm.GEE(df["marks"], sm.add_constant(df[["hours"]]), groups=df["school"],
                         cov_struct=sm.cov_struct.Exchangeable()).fit(maxiter=200, ctol=1e-10, ddof_scale=0)   # (1)
            df["predicted marks"] = fit.fittedvalues
            df
        """},
        compare="table", tolerance=1e-9,
        choices=("explain()'s GEE with within_groups=\"alike\" (statsmodels GEE with an exchangeable working "
                 "correlation), its fitted values; show=\"residuals\" gives resid_response.",),
        also="simplydata refuses effects= without grouped_by= and says which values it takes.",
    ),
    Entry(
        word="table.compare_models", option="effects=",
        data="school",
        ours="""
            table = sdata.get_example("school")
            tests = table.compare_models("marks", using=["hours"], against=["hours", "breakfast"], grouped_by="school",
                                         effects="for the whole population")
            tests.keep_rows_where("statistic name", is_equal_to="chi-square")
        """,
        code={"statsmodels": """
            import pandas as pd, statsmodels.api as sm
            df = pd.read_csv("school.csv")
            # compare_models("marks", using=["hours"], against=["hours", "breakfast"], grouped_by="school", ...)
            X = sm.add_constant(df[["hours"]].assign(breakfast=(df["breakfast"] == "yes").astype(float)))
            small = sm.GEE(df["marks"], X[["const", "hours"]], groups=df["school"],
                           cov_struct=sm.cov_struct.Exchangeable()).fit(maxiter=200, ctol=1e-10, ddof_scale=0)
            big = sm.GEE(df["marks"], X, groups=df["school"], cov_struct=sm.cov_struct.Exchangeable())
            t = big.compare_score_test(small)                               # (1)
            {"statistic": t["statistic"], "p-value": t["p-value"]}
        """},
        compare="result", fields=("statistic", "p-value"), tolerance=1e-9,
        choices=("the generalised score test of the smaller GEE against the bigger (statsmodels "
                 "GEE.compare_score_test()); GEE has no likelihood, so there is no AIC or BIC.",),
        also="simplydata refuses models that are not nested and gives a call to copy instead.",
    ),
]
