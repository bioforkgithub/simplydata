"""Lines and curves (phase S3a-2): the new words fit_dose_response (table and chart) and find_best_power_of, and
one entry for each new option of fit_line, fit_curve, explain, add_smoothed_column and draw_smooth_line
(keyed by word and option, as in models.py: "table.fit_line with_bends=").
"""

from . import Entry

SENTENCE = "simplydata also writes the result as sentences, with the p-value in words, and names the method."
CHEMICAL_A = """
    import pandas as pd
    tox = pd.read_csv("toxicity.csv")
    a = tox[tox["chemical"] == "A"]
    concentration = a["concentration"].to_numpy(dtype=float)
    root_length = a["root_length"].to_numpy(dtype=float)
"""
FLASK_A = """
    import pandas as pd
    culture = pd.read_csv("culture.csv")
    a = culture[culture["flask"] == "A"]
    hour = a["hour"].to_numpy(dtype=float)
    density = a["density"].to_numpy(dtype=float)
"""
MARKS = """
    import pandas as pd
    marks_table = pd.read_csv("marks.csv")
    marks_table = marks_table[marks_table["subject"] == "Maths"].reset_index(drop=True)
    hours = marks_table["hours"].to_numpy(dtype=float)
    marks = marks_table["marks"].to_numpy(dtype=float)
"""
SCHOOL = """
    import pandas as pd
    school = pd.read_csv("school.csv")
    hours = school["hours"].to_numpy(dtype=float)
    marks = school["marks"].to_numpy(dtype=float)
"""

ENTRIES = [
    Entry(
        word="table.fit_dose_response",
        data="toxicity",
        ours="""
            table = sdata.get_example("toxicity")
            table.keep_rows_where("chemical", is_equal_to="A")
            table.fit_dose_response(x="concentration", y="root_length").keep_rows_where("term", is_equal_to="ED50")
        """,
        code={
            "R": """
                # fit_dose_response(x="concentration", y="root_length")
                # concentration and root_length: chemical A of sdata.get_example("toxicity")
                m <- drc::drm(root_length ~ concentration, fct = drc::LL.4(),  # (1)
                              control = drc::drmc(relTol = 1e-15,
                                                  maxIt = 10000))             # (3)
                e <- drc::ED(m, 50, interval = "delta", display = FALSE)       # (2)
                list(estimate = e[1, 1], se = e[1, 2], low = e[1, 3], high = e[1, 4])
            """,
            "Python": """
                {"estimate": estimate, "standard error": se, "95 % CI low": low, "95 % CI high": high}
            """,
        },
        r_inputs=CHEMICAL_A,
        r_packages=("drc",),
        compare="result",
        fields=("estimate", "standard error", "95 % CI low", "95 % CI high"),
        tolerance=1e-9,
        choices=("the 4 parameter log-logistic curve, the usual one in ecotoxicology (drc's LL.4); "
                 "of_kind= chooses another.",
                 "the ED50 with its delta-method interval: drc's ED() gives no interval unless asked "
                 "(interval = \"none\" is its default).",
                 "a tighter stopping rule than drc's default (relTol 1e-7), so that the fit has converged; the method "
                 "is the same."),
        python_note="Python has no dose-response package with drc's ED intervals: SciPy curve_fit fits the curve "
                    "but gives no ED50 interval, so the numbers come from R.",
        also="simplydata also prints the upper and lower limits, a test of no dose effect (drc::noEffect) and a "
             "note when an ED lies outside the doses tested. " + SENTENCE,
    ),
    Entry(
        word="fit_dose_response",
        data="toxicity",
        ours="""
            tox = sdata.get_example("toxicity")
            tox.keep_rows_where("chemical", is_equal_to="A")
            chart = sdata.chart(tox)
            chart.draw_dots(x="concentration", y="root_length")
            chart.fit_dose_response()
        """,
        code={
            "R": """
                # fit_dose_response(); root_length and concentration: the rows of chemical A
                m <- drc::drm(root_length ~ concentration, fct = drc::LL.4(),
                              control = drc::drmc(relTol = 1e-15,
                                                  maxIt = 10000))      # (1)
                low_dose <- min(concentration[concentration > 0])
                at <- c(0, exp(seq(log(low_dose), log(max(concentration)), length.out = 300)))  # (2)
                e <- drc::ED(m, 50, interval = "delta", display = FALSE)
                list(at = at, fitted = unname(predict(m, newdata = data.frame(concentration = at))),
                     ed50 = e[1, 1], low = e[1, 3], high = e[1, 4])
            """,
            "matplotlib": """
                import matplotlib.pyplot as plt
                fig, ax = plt.subplots()
                ax.plot(at, fitted)          # the fitted curve
            """,
        },
        r_inputs=CHEMICAL_A,
        r_packages=("drc",),
        compare="chart",
        check=("lines",),
        legend_pattern=r"ED50 (\S+) \(95 % CI (\S+) to (\S+)\)",
        legend_numbers=("ed50", "low", "high"),
        tolerance=1e-6,
        choices=("the 4 parameter log-logistic curve (drc's LL.4), with the same tighter stopping rule, as "
                 "table.fit_dose_response.",
                 "the curve is drawn over 300 doses spaced evenly on a log scale (and dose 0), so it stays smooth on "
                 "a log dose axis too; the ED50 and its delta-method interval go in the legend."),
        python_note="Python has no dose-response package with drc's ED intervals, so the curve comes from R.",
        also="simplydata also fits one curve per colour group and labels each with its ED50.",
    ),
    Entry(
        word="table.find_best_power_of",
        data="clinic",
        ours="""
            table = sdata.get_example("clinic")
            table.find_best_power_of("crp")
        """,
        code={"SciPy": """
            from scipy import stats
            import pandas as pd
            df = pd.read_csv("clinic.csv")
            # find_best_power_of("crp")
            _, power, (low, high) = stats.boxcox(df["crp"].dropna(), alpha=0.05)   # (1)
            {"power": power, "95 % CI low": low, "95 % CI high": high}
        """},
        compare="result",
        fields=("power", "95 % CI low", "95 % CI high"),
        tolerance=1e-9,
        choices=("the power's 95 % interval from the profile likelihood (alpha=0.05); without alpha= SciPy gives "
                 "no interval.",),
        also="simplydata also names the simple power inside the interval (such as the square root), says whether "
             "log and no change are inside it, and with using= asks R car::powerTransform() for the model's power. "
             + SENTENCE,
    ),
]


OPTION_ENTRIES = [
    Entry(
        word="table.fit_line",
        option='test_method="theil-sen"',
        data="marks",
        ours="""
            table = sdata.get_example("marks")
            table.keep_rows_where("subject", is_equal_to="Maths")
            table.fit_line(x="hours", y="marks", test_method="theil-sen")
        """,
        code={"SciPy": """
            from scipy import stats
            import pandas as pd
            df = pd.read_csv("marks.csv")
            df = df[df["subject"] == "Maths"].reset_index(drop=True)   # one row per child
            # fit_line(x="hours", y="marks", test_method="theil-sen")
            fit = stats.theilslopes(df["marks"], df["hours"], alpha=0.95,      # (1)
                                    method="separate")                        # (2)
            {"hours": {"estimate": fit.slope, "95 % CI low": fit.low_slope, "95 % CI high": fit.high_slope},
             "(intercept)": {"estimate": fit.intercept}}
        """},
        compare="result",
        fields=(("hours", "estimate"), ("(intercept)", "estimate"), ("hours", "95 % CI low"),
                ("hours", "95 % CI high")),
        choices=("SciPy's alpha= is the confidence level (0.95), not the error rate.",
                 "the intercept is median(y) - slope * median(x) (Conover; SciPy's default); R mblm takes the "
                 "median of y - slope * x instead."),
        also="test_method=\"siegel\" is SciPy stats.siegelslopes(method=\"hierarchical\") in the same way. " + SENTENCE,
    ),
    Entry(
        word="table.fit_line",
        option='test_method="standardised major axis"',
        data="marks",
        ours="""
            table = sdata.get_example("marks")
            table.keep_rows_where("subject", is_equal_to="Maths")
            table.fit_line(x="hours", y="marks", test_method="standardised major axis")
        """,
        code={
            "R": """
                # fit_line(x="hours", y="marks", test_method="standardised major axis")
                f <- smatr::sma(marks ~ hours, method = "SMA")       # (1)
                k <- f$coef[[1]]
                list(slope = k[2, 1], low = k[2, 2], high = k[2, 3], intercept = k[1, 1])
            """,
            "Python": """
                {"hours": {"estimate": slope, "95 % CI low": low, "95 % CI high": high},
                 "(intercept)": {"estimate": intercept}}
            """,
        },
        r_inputs=MARKS,
        r_packages=("smatr",),
        compare="result",
        fields=(("hours", "estimate"), ("hours", "95 % CI low"), ("hours", "95 % CI high"),
                ("(intercept)", "estimate")),
        choices=("smatr's own 95 % intervals (Warton et al. 2006); test_method=\"major axis\" is method = \"MA\".",),
        python_note="Python has no standardised major axis line with smatr's intervals, so the numbers come from R.",
        also="simplydata also says which question the line answers and tests the correlation. " + SENTENCE,
    ),
    Entry(
        word="table.fit_line",
        option='test_method="deming", y_error_over_x_error=',
        data="marks",
        ours="""
            table = sdata.get_example("marks")
            table.keep_rows_where("subject", is_equal_to="Maths")
            table.fit_line(x="hours", y="marks", test_method="deming", y_error_over_x_error=4)
        """,
        code={
            "R": """
                # fit_line(x="hours", y="marks", test_method="deming", y_error_over_x_error=4)
                m <- mcr::mcreg(hours, marks, error.ratio = 1 / 4,          # (1)
                                method.reg = "Deming", method.ci = "analytical")   # (2)
                list(slope = m@para[2, "EST"], se = m@para[2, "SE"], intercept = m@para[1, "EST"])
            """,
            "Python": """
                {"hours": {"estimate": slope, "standard error": se}, "(intercept)": {"estimate": intercept}}
            """,
        },
        r_inputs=MARKS,
        r_packages=("mcr",),
        compare="result",
        fields=(("hours", "estimate"), ("hours", "standard error"), ("(intercept)", "estimate")),
        choices=("mcr's error.ratio is the error variance of x over that of y, the other way round from "
                 "y_error_over_x_error=, so it gets 1 / 4.",
                 "mcr's analytical intervals; its default (bootstrap) is random and differs from run to run."),
        python_note="Python has no Deming line with mcr's intervals, so the numbers come from R.",
        also="simplydata also says which question the line answers. " + SENTENCE,
    ),
    Entry(
        word="table.fit_line",
        option='test_method="passing-bablok"',
        data="marks",
        ours="""
            table = sdata.get_example("marks")
            table.keep_rows_where("subject", is_equal_to="Maths")
            table.fit_line(x="hours", y="marks", test_method="passing-bablok")
        """,
        code={
            "R": """
                # fit_line(x="hours", y="marks", test_method="passing-bablok")
                m <- mcr::mcreg(hours, marks, method.reg = "PaBa",
                                method.ci = "analytical")          # (1)
                list(slope = m@para[2, "EST"], low = m@para[2, "LCI"], intercept = m@para[1, "EST"])
            """,
            "Python": """
                {"hours": {"estimate": slope, "95 % CI low": low}, "(intercept)": {"estimate": intercept}}
            """,
        },
        r_inputs=MARKS,
        r_packages=("mcr",),
        compare="result",
        fields=(("hours", "estimate"), ("hours", "95 % CI low"), ("(intercept)", "estimate")),
        choices=("Passing and Bablok's own rank-based intervals (mcr's \"analytical\" for PaBa); mcr's default "
                 "bootstrap is random.",),
        python_note="Python has no Passing-Bablok line with mcr's intervals, so the numbers come from R.",
        also="simplydata also warns below 30 pairs and refuses fewer than 10. " + SENTENCE,
    ),
    Entry(
        word="table.fit_line",
        option="with_bends=",
        data="culture",
        ours="""
            table = sdata.get_example("culture")
            table.keep_rows_where("flask", is_equal_to="A")
            table.fit_line(x="hour", y="density", with_bends=1)
        """,
        code={
            "R": """
                # fit_line(x="hour", y="density", with_bends=1)
                o <- lm(density ~ hour)
                s <- segmented::segmented(o, seg.Z = ~ hour, npsi = 1,
                                          control = segmented::seg.control(seed = 1))   # (1)
                sl <- segmented::slope(s, digits = 15)$hour
                list(bend = s$psi[1, "Est."], before = sl[1, 1], after = sl[2, 1],
                     davies = segmented::davies.test(o, seg.Z = ~ hour)$p.value)   # (2)
            """,
            "Python": """
                {"bend 1": {"estimate": bend}, "slope 1": {"estimate": before}, "slope 2": {"estimate": after},
                 "(intercept)": {"Davies p-value": davies}}
            """,
        },
        r_inputs=FLASK_A,
        r_packages=("segmented",),
        compare="result",
        fields=(("bend 1", "estimate"), ("slope 1", "estimate"), ("slope 2", "estimate"),
                ("(intercept)", "Davies p-value")),
        tolerance=1e-9,
        choices=("a continuous line: it bends, it does not jump (segmented's model); seed 1 fixes segmented's "
                 "random restarts.",
                 "Davies' test of \"no bend at all\": the bend's own p-value is not valid, because the data chose "
                 "where it is."),
        python_note="Python has no segmented regression with the bend's interval and Davies' test, so the numbers "
                    "come from R.",
        also="simplydata also prints the bend's 95 % interval and each slope's. " + SENTENCE,
    ),
    Entry(
        word="table.fit_line",
        option="changes_at=",
        data="river",
        ours="""
            table = sdata.get_example("river")
            table.keep_rows_where("station", is_equal_to="Station B")
            table.fit_line(x="date", y="nitrate", changes_at="2025-04-01")
        """,
        code={"statsmodels": """
            import statsmodels.formula.api as smf
            import pandas as pd
            df = pd.read_csv("river.csv", parse_dates=["date"]).query("station == 'Station B'")
            # fit_line(x="date", y="nitrate", changes_at="2025-04-01")
            df = df.dropna(subset=["nitrate"])
            df = df.assign(day=(df["date"] - df["date"].min()).dt.days)  # dates as days since the first
            at = (pd.Timestamp("2025-04-01") - df["date"].min()).days
            df = df.assign(after=(df["day"] >= at) * 1.0)                # (1)
            df = df.assign(since=df["after"] * (df["day"] - at))
            fit = smf.ols("nitrate ~ day + after + since", df).fit()
            {"level change": {"estimate": fit.params["after"], "p-value": fit.pvalues["after"]},
             "slope change": {"estimate": fit.params["since"]}}
        """},
        compare="result",
        fields=(("level change", "estimate"), ("slope change", "estimate"), ("level change", "p-value")),
        choices=("the change starts at the point itself: rows on 2025-04-01 or later count as after; dates count "
                 "as days since the first date.",),
        also="simplydata also prints the lag-1 autocorrelation of the leftovers (statsmodels acf), which an "
             "interrupted time series must check (Lopez Bernal et al. 2017). " + SENTENCE,
    ),
    Entry(
        word="table.fit_curve",
        option='of_kind="logistic growth"',
        data="culture",
        ours="""
            table = sdata.get_example("culture")
            table.keep_rows_where("flask", is_equal_to="A")
            table.fit_curve(x="hour", y="density", of_kind="logistic growth")
        """,
        code={"SciPy": """
            import numpy as np
            from scipy import optimize
            import pandas as pd
            df = pd.read_csv("culture.csv").query("flask == 'A'")
            # fit_curve(x="hour", y="density", of_kind="logistic growth")
            def logistic(x, Asym, xmid, scal):                  # R's SSlogis
                return Asym / (1 + np.exp((xmid - x) / scal))
            found, cov = optimize.curve_fit(logistic, df["hour"], df["density"],
                                            p0=[1, 10, 2], method="lm",    # (1)
                                            xtol=1e-12, ftol=1e-12, maxfev=20000)
            {"estimate": found[0], "standard error": np.sqrt(cov[0, 0])}
        """},
        compare="result",
        fields=("estimate", "standard error"),
        # other start values (R getInitial() in the word): two converged searches agree to 1e-7
        tolerance=1e-6,
        choices=("start values: simplydata takes them from R's self-starting model (stats::getInitial()), or "
                 "searches the whole range without R; the least-squares answer is the same.",),
        also="simplydata also writes the formula, says what each value means and gives its 95 % interval. "
             + SENTENCE,
    ),
    Entry(
        word="table.explain",
        option="for_percentile=",
        data="school",
        ours="""
            table = sdata.get_example("school")
            table.explain("marks", using=["hours"], for_percentile=90)
        """,
        code={
            "R": """
                # explain("marks", using=["hours"], for_percentile=90)
                f <- quantreg::rq(marks ~ hours, tau = 0.9)           # (1)
                s <- summary(f, se = "nid")$coefficients             # (2)
                list(estimate = s[1, 1], se = s[1, 2], p = s[1, 4])
            """,
            "Python": """
                {"estimate": estimate, "standard error": se, "p-value": p}
            """,
        },
        r_inputs=SCHOOL,
        r_packages=("quantreg",),
        compare="result",
        fields=("estimate", "standard error", "p-value"),
        choices=("R quantreg's exact simplex (Barrodale-Roberts); statsmodels QuantReg gives the same line to "
                 "about 1e-7 but none of R's standard errors.",
                 "standard errors by \"nid\" for every number of rows (R's default below 1001 rows is \"rank\", "
                 "intervals only)."),
        python_note="statsmodels QuantReg gives the same lines but other standard errors, so the numbers come "
                    "from R.",
        also="simplydata also says what a percentile line is and gives one block per percentile. " + SENTENCE,
    ),
    Entry(
        word="table.explain",
        option="changes_at=",
        data="river",
        ours="""
            table = sdata.get_example("river")
            table.keep_rows_where("station", is_equal_to="Station B")
            table.explain("nitrate", using=["date"], changes_at={"date": "2025-04-01"}).keep_rows_where(
                "term", is_equal_to="after date 2025-04-01")
        """,
        code={"statsmodels": """
            import statsmodels.formula.api as smf
            import pandas as pd
            df = pd.read_csv("river.csv", parse_dates=["date"]).query("station == 'Station B'")
            # explain("nitrate", using=["date"], changes_at={"date": "2025-04-01"})
            df = df.dropna(subset=["nitrate"])
            df = df.assign(day=(df["date"] - df["date"].min()).dt.days)  # dates as days since the first
            at = (pd.Timestamp("2025-04-01") - df["date"].min()).days
            df = df.assign(after=(df["day"] >= at) * 1.0)                # (1)
            df = df.assign(since=df["after"] * (df["day"] - at))
            fit = smf.ols("nitrate ~ day + after + since", df).fit()
            {"estimate": fit.params["after"], "standard error": fit.bse["after"], "p-value": fit.pvalues["after"]}
        """},
        compare="result",
        fields=("estimate", "standard error", "p-value"),
        choices=("the change starts at the point itself: rows on 2025-04-01 or later count as after; dates count "
                 "as days since the first date.",),
        also="simplydata also works for counts (outcome=\"counts\", time=) and prints the lag-1 autocorrelation "
             "of the leftovers. " + SENTENCE,
    ),
    Entry(
        word="table.add_smoothed_column",
        option='test_method="loess", interval=',
        data="culture",
        ours="""
            table = sdata.get_example("culture")
            table.keep_rows_where("flask", is_equal_to="A")
            table.add_smoothed_column("smooth", from_column="density", sorted_by="hour", test_method="loess",
                                      interval=95)
        """,
        code={
            "R": """
                # add_smoothed_column("smooth", from_column="density", test_method="loess", interval=95)
                m <- stats::loess(density ~ hour, span = 0.75, degree = 2)     # (1)
                p <- stats::predict(m, se = TRUE)
                q <- stats::qt(0.975, m$one.delta^2 / m$two.delta)            # (2)
                list(fit = p$fit[1], low = p$fit[1] - q * p$se.fit[1])
            """,
            "Python": """
                {"smooth": fit, "smooth 95 % CI low": low}
            """,
        },
        r_inputs=FLASK_A,
        r_packages=(),  # base R (stats) only
        compare="result",
        fields=("smooth", "smooth 95 % CI low"),
        choices=("R loess's own defaults: span 0.75 (smoothness=), local curves of degree 2, no robustness steps.",
                 "the band uses loess's own degrees of freedom, as R's predict.loess intervals do."),
        python_note="statsmodels lowess has no standard errors and fits local straight lines with robustness steps, "
                    "so loess comes from R.",
        also="simplydata also adds the band's high end and says how loess differs from lowess.",
    ),
    Entry(
        word="draw_smooth_line",
        option='test_method="loess", with_confidence_band=',
        data="culture",
        ours="""
            culture = sdata.get_example("culture")
            culture.keep_rows_where("flask", is_equal_to="A")
            chart = sdata.chart(culture)
            chart.draw_dots(x="hour", y="density")
            chart.draw_smooth_line(test_method="loess", with_confidence_band=True)
        """,
        code={
            "R": """
                # draw_smooth_line(test_method="loess", with_confidence_band=True)
                # hour and density: the rows of flask A in the culture table
                m <- stats::loess(density ~ hour, span = 0.75, degree = 2)          # (1)
                at <- seq(min(hour), max(hour), length.out = 200)
                list(at = at, fitted = unname(stats::predict(m, newdata = data.frame(hour = at))))
            """,
            "matplotlib": """
                import matplotlib.pyplot as plt
                fig, ax = plt.subplots()
                ax.plot(at, fitted)     # the band is predict(se = TRUE) +/- t x se, shaded
            """,
        },
        r_inputs=FLASK_A,
        r_packages=(),  # base R (stats) only
        compare="chart",
        check=("lines",),
        tolerance=1e-9,
        choices=("R loess's own defaults: span 0.75, local curves of degree 2, no robustness steps (not lowess).",),
        python_note="statsmodels lowess has no confidence band, so loess comes from R.",
        also="simplydata also draws one line per colour group.",
    ),
]

ENTRIES = ENTRIES + OPTION_ENTRIES

# ---------------------------------------------------------------- the statistics book, chapter 7: one tested example for
# each method of the chapter that had none (Pearson's, Spearman's and Kendall's correlations, Somers' d and gamma, the
# correlation table, the curve of degree 2, LOWESS and the smoothing spline); the choices are those of the word's own
# BASIS entry and of its help
PAIN = """
    import pandas as pd
    clinic = pd.read_csv("clinic.csv").dropna(subset=["pain_week_0", "pain_week_8"])
    pain_0 = clinic["pain_week_0"].to_numpy(dtype=float)
    pain_8 = clinic["pain_week_8"].to_numpy(dtype=float)
"""
MATHS_OURS = """
            table = sdata.get_example("marks")
            table.keep_rows_where("subject", is_equal_to="Maths")
"""
MATHS_SCIPY = """
            import pandas as pd
            from scipy import stats
            df = pd.read_csv("marks.csv")
            maths = df[df["subject"] == "Maths"].dropna(subset=["hours", "marks"])   # one row per child"""

ENTRIES += [
    Entry(
        word="table.find_correlation_between",
        data="marks",
        ours=MATHS_OURS + """
            table.find_correlation_between("hours", "marks")
        """,
        code={"SciPy": MATHS_SCIPY + """
            # find_correlation_between("hours", "marks")
            stats.pearsonr(maths["hours"], maths["marks"]).statistic   # (1)
        """},
        compare="value",
        tolerance=1e-12,
        choices=("Pearson's r, the usual measure of a straight-line link; test_method= chooses another.",),
        also="simplydata also prints the 95 % interval of r (Fisher's z, SciPy pearsonr), the two-sided p-value "
             "and the strength of the link in words.",
    ),
    Entry(
        word="table.find_correlation_between",
        option='test_method="spearman"',
        data="marks",
        ours=MATHS_OURS + """
            table.find_correlation_between("hours", "marks", test_method="spearman")
        """,
        code={"SciPy": MATHS_SCIPY + """
            # find_correlation_between("hours", "marks", test_method="spearman")
            stats.spearmanr(maths["hours"], maths["marks"]).statistic   # (1)
        """},
        compare="value",
        tolerance=1e-12,
        choices=("Spearman's rho: Pearson's r of the ranks, tied values sharing the average of their places.",),
        also="simplydata also prints the p-value (from R cor.test() for fewer than 1290 rows without tied values, "
             "SciPy's t approximation otherwise), the 95 % interval (R DescTools) and the strength in words.",
    ),
    Entry(
        word="table.find_correlation_between",
        option='test_method="kendall"',
        data="marks",
        ours=MATHS_OURS + """
            table.find_correlation_between("hours", "marks", test_method="kendall")
        """,
        code={"SciPy": MATHS_SCIPY + """
            # find_correlation_between("hours", "marks", test_method="kendall")
            stats.kendalltau(maths["hours"], maths["marks"]).statistic   # (1)
        """},
        compare="value",
        tolerance=1e-12,
        choices=("Kendall's tau-b, which allows for tied values (SciPy kendalltau's default, as R "
                 "cor.test(method = \"kendall\")).",),
        also="simplydata also prints the p-value (SciPy kendalltau), the 95 % interval (R DescTools) and the "
             "strength in words.",
    ),
    Entry(
        word="table.find_correlation_between",
        option='test_method="somers"',
        data="clinic",
        ours="""
            table = sdata.get_example("clinic")
            table.find_correlation_between("pain_week_0", "pain_week_8", test_method="somers")
        """,
        code={
            "R": """
                # find_correlation_between("pain_week_0", "pain_week_8", test_method="somers")
                d <- DescTools::SomersDelta(pain_0, pain_8, direction = "column",
                                            conf.level = 0.95)                # (1)
                list(d = unname(d[1]))
            """,
            "Python": """
                d
            """,
        },
        r_inputs=PAIN,
        r_packages=("DescTools",),
        compare="value",
        tolerance=1e-10,
        choices=("Somers' d of the second column given the first: of the pairs of rows that differ in the first "
                 "column, the share where the second goes the same way minus the share where it goes the other way.",),
        python_note="SciPy somersd gives the same d without an interval, so simplydata asks R DescTools for both.",
        also="simplydata also prints the 95 % interval (R DescTools) and says whether it leaves out 0.",
    ),
    Entry(
        word="table.find_correlation_between",
        option='test_method="gamma"',
        data="clinic",
        ours="""
            table = sdata.get_example("clinic")
            table.find_correlation_between("pain_week_0", "pain_week_8", test_method="gamma")
        """,
        code={
            "R": """
                # find_correlation_between("pain_week_0", "pain_week_8", test_method="gamma")
                g <- DescTools::GoodmanKruskalGamma(pain_0, pain_8, conf.level = 0.95)   # (1)
                list(g = unname(g[1]))
            """,
            "Python": """
                g
            """,
        },
        r_inputs=PAIN,
        r_packages=("DescTools",),
        compare="value",
        tolerance=1e-10,
        choices=("Goodman and Kruskal's gamma: of the pairs of rows that differ in both columns, the share in the "
                 "same order minus the share in the opposite order (tied pairs left out).",),
        python_note="Python has no Goodman and Kruskal's gamma, so it comes from R DescTools.",
        also="simplydata also prints the 95 % interval (R DescTools) and says whether it leaves out 0.",
    ),
    Entry(
        word="table.find_correlation_between",
        option="three or more columns",
        data="marks",
        ours=MATHS_OURS + """
            table.find_correlation_between("hours", "marks", "height")
        """,
        code={"pandas": """
            import pandas as pd
            df = pd.read_csv("marks.csv")
            df = df[df["subject"] == "Maths"].reset_index(drop=True)   # one row per child
            # find_correlation_between("hours", "marks", "height")
            r = df[["hours", "marks", "height"]].corr(method="pearson")   # (1)
            r.rename_axis("column").reset_index()
        """},
        compare="table",
        tolerance=1e-12,
        choices=("Pearson's r for each pair, on the rows where both columns have a number (pandas corr, as R "
                 "cor(use = \"pairwise.complete.obs\")).",),
        also="simplydata also prints the strongest pairs with their p-values, and how to adjust the p-values for "
             "the number of pairs; show=\"p-value\" gives the table of p-values instead.",
    ),
    Entry(
        word="table.fit_curve",
        data="marks",
        ours=MATHS_OURS + """
            table.fit_curve(x="hours", y="marks", of_degree=2)
        """,
        code={"statsmodels": """
            import pandas as pd
            import statsmodels.formula.api as smf
            df = pd.read_csv("marks.csv")
            maths = df[df["subject"] == "Maths"].reset_index(drop=True)   # one row per child
            # fit_curve(x="hours", y="marks", of_degree=2)
            fit = smf.ols("marks ~ hours + I(hours ** 2)", maths).fit()   # (1)
            {"estimate": fit.params["I(hours ** 2)"], "standard error": fit.bse["I(hours ** 2)"]}
        """},
        compare="result",
        fields=("estimate", "standard error"),
        row="hours**2",
        tolerance=1e-9,
        choices=("least squares on the raw powers of x, as R lm(marks ~ poly(hours, 2, raw = TRUE)); simplydata "
                 "fits them on x mapped onto -1 to 1 and turns the answer back, which keeps the digits.",),
        also="simplydata also gives the intercept and the slope of hours with their 95 % intervals, R squared and "
             "the residual standard error, and writes the curve as an equation.",
    ),
    Entry(
        word="draw_smooth_line",
        data="culture",
        ours="""
            culture = sdata.get_example("culture")
            culture.keep_rows_where("flask", is_equal_to="A")
            chart = sdata.chart(culture)
            chart.draw_dots(x="hour", y="density")
            chart.draw_smooth_line()
        """,
        code={"statsmodels": """
            import matplotlib.pyplot as plt
            import numpy as np
            import pandas as pd
            from statsmodels.nonparametric.smoothers_lowess import lowess
            df = pd.read_csv("culture.csv")
            a = df[df["flask"] == "A"].sort_values("hour", kind="stable")
            fig, ax = plt.subplots()
            # draw_smooth_line()
            fitted = lowess(a["density"], a["hour"], frac=2 / 3, it=3,
                            delta=0.01 * np.ptp(a["hour"]), return_sorted=False)   # (1)
            ax.plot(a["hour"], fitted)
        """},
        compare="chart",
        check=("lines",),
        tolerance=1e-9,
        choices=("LOWESS as R lowess() with its defaults: the nearest 2/3 of the dots, 3 robustness steps, and "
                 "delta = 1 % of the x range (points that close are joined, not fitted).",),
        also="simplydata also draws one line per colour group, through the x values of the dots.",
    ),
    Entry(
        word="draw_smooth_line",
        option='test_method="spline"',
        data="culture",
        ours="""
            culture = sdata.get_example("culture")
            culture.keep_rows_where("flask", is_equal_to="A")
            chart = sdata.chart(culture)
            chart.draw_dots(x="hour", y="density")
            chart.draw_smooth_line(test_method="spline")
        """,
        code={
            "R": """
                # draw_smooth_line(test_method="spline")
                # hour and density: the rows of flask A in the culture table
                f <- stats::smooth.spline(hour, density, all.knots = TRUE)        # (1)
                list(lam = f$lambda, hour = hour, density = density)
            """,
            "matplotlib": """
                import matplotlib.pyplot as plt
                import numpy as np
                from scipy.interpolate import make_smoothing_spline
                low, size = hour.min(), np.ptp(hour)
                curve = make_smoothing_spline((hour - low) / size, density, lam=lam)   # (2)
                xs = np.linspace(low, hour.max(), 200)
                fig, ax = plt.subplots()
                ax.plot(xs, curve((xs - low) / size))
            """,
        },
        r_inputs=FLASK_A,
        r_packages=(),  # base R (stats) only
        compare="chart",
        check=("lines",),
        tolerance=1e-9,
        choices=("smoothness=\"auto\": R smooth.spline() chooses how smooth by generalised cross-validation.",
                 "the curve is SciPy's make_smoothing_spline at R's lambda, on x rescaled to run from 0 to 1 as R "
                 "does, drawn at 200 points over the range of x."),
        python_note="SciPy chooses its own lambda, which lands elsewhere; R's choice by generalised cross-validation "
                    "is the one simplydata uses. A number for smoothness= is R's lambda and needs no R.",
        also="simplydata also draws one line per colour group.",
    ),
]
