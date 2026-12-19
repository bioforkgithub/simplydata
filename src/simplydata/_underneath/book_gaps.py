"""Book gaps, batch A (design BOOK_GAPS_DESIGN_2026-12-17, approved by Manish 2026-12-17): show_rows_that_pull_model(
show="all measures"), based_on="trimmed averages" on compare_averages_of, compare_each_pair_of and
compare_before_and_after (R WRS2), find_correlation_between(taken_out_of=) (R ppcor), the Box-Tidwell check of
check_model_of(outcome="yes or no") and the new chart word draw_share_tiles (statsmodels mosaic).
"""

from . import Entry

TESTS_ALSO = "simplydata also writes the result as sentences, with the p-value as a count of studies, and names the test."

ENTRIES = [
    Entry(
        word="table.show_rows_that_pull_model",
        option='show="all measures"',
        data="school",
        ours="""
            table = sdata.get_example("school")
            found = table.show_rows_that_pull_model("marks", using=["hours", "sleep"], show="all measures")
            found.keep_columns("row", "pull on hours", "pull on own prediction", "pull on errors")
        """,
        code={"statsmodels": """
            import pandas as pd
            import statsmodels.api as sm
            from statsmodels.stats.outliers_influence import OLSInfluence
            df = pd.read_csv("school.csv").dropna(subset=["marks", "hours", "sleep"])
            # show_rows_that_pull_model("marks", using=["hours", "sleep"], show="all measures")
            fit = sm.OLS(df["marks"], sm.add_constant(df[["hours", "sleep"]])).fit()
            influence = OLSInfluence(fit)
            pd.DataFrame({"row": df.index.to_numpy(), "pull on hours": influence.dfbetas[:, 1],   # (1)
                          "pull on own prediction": influence.dffits[0],
                          "pull on errors": influence.cov_ratio})
        """},
        compare="table",
        tolerance=1e-9,
        choices=("every row in table order, numbered from 0 in the whole table (empty cells included); DFBETAS scaled "
                 "by each effect's standard error without the row, as R dfbetas().",),
        also="simplydata also gives the pull on every other effect, Cook's distance, leverage and the studentised "
             "residual, counts the rows beyond the usual cut-offs (2 / sqrt(n), 2 * sqrt(p / n), 3 * p / n), and for "
             "the other outcomes takes the numbers from R influence.measures().",
    ),
    Entry(
        word="table.compare_averages_of",
        option='based_on="trimmed averages"',
        data="meadow",
        ours="""
            table = sdata.get_example("meadow")
            table.compare_averages_of("clover", for_each_group_in="field", based_on="trimmed averages")
        """,
        code={
            "R": """
                # compare_averages_of("clover", for_each_group_in="field", based_on="trimmed averages")
                d <- data.frame(clover = clover, field = factor(field))
                set.seed(1)
                f <- WRS2::t1way(clover ~ field, data = d, tr = 0.2)        # (1)
                list(F = f$test, df1 = f$df1, df2 = f$df2, p = f$p.value, es = f$effsize)
            """,
            "Python": """
                {"statistic": F, "degrees of freedom 1": df1, "degrees of freedom 2": df2, "p-value": p,
                 "effect size": es}
            """,
        },
        r_inputs="""
            import pandas as pd
            df = pd.read_csv("meadow.csv").dropna(subset=["clover", "field"])
            clover = df["clover"].to_numpy(dtype=float)
            field = df["field"].to_numpy(dtype=str)
        """,
        r_packages=("WRS2",), compare="result",
        fields=("statistic", "degrees of freedom 1", "degrees of freedom 2", "p-value", "effect size"), tolerance=1e-9,
        choices=("20 % set aside at each end of each group (\"trimmed averages 10\": 10 %), WRS2's own default; the "
                 "interval of the effect size from 100 bootstrap resamples with seed 1 (with_seed=).",),
        python_note="SciPy and statsmodels have no test of 3 or more trimmed averages, so the numbers come from R WRS2 "
                    "(2 groups: Yuen's test, SciPy ttest_ind(trim=0.2), without R).",
        also=TESTS_ALSO,
    ),
    Entry(
        word="table.compare_each_pair_of",
        option='based_on="trimmed averages"',
        data="meadow",
        ours="""
            table = sdata.get_example("meadow")
            table.compare_each_pair_of("clover", for_each_group_in="field", based_on="trimmed averages")
        """,
        code={
            "R": """
                # compare_each_pair_of("clover", for_each_group_in="field", based_on="trimmed averages")
                d <- data.frame(clover = clover, field = factor(field))
                h <- WRS2::lincon(clover ~ field, data = d, tr = 0.2)$comp               # (1)
                n <- WRS2::lincon(clover ~ field, data = d, tr = 0.2, method = "none")$comp
                list(d = h[1, 3], lo = h[1, 4], hi = h[1, 5], p = n[1, 6], ph = h[1, 6])
            """,
            "Python": """
                {"difference": d, "difference 95 % CI low": lo, "difference 95 % CI high": hi, "p-value": p,
                 "p-value (Hochberg)": ph}
            """,
        },
        r_inputs="""
            import pandas as pd
            df = pd.read_csv("meadow.csv").dropna(subset=["clover", "field"])
            clover = df["clover"].to_numpy(dtype=float)
            field = df["field"].to_numpy(dtype=str)
        """,
        r_packages=("WRS2",), compare="result",
        fields=("difference", "difference 95 % CI low", "difference 95 % CI high", "p-value", "p-value (Hochberg)"),
        tolerance=1e-9,
        choices=("Hochberg's adjustment, WRS2::lincon's own default (the default pair tests of compare_each_pair_of use "
                 "Holm's; the printout says so), and 95 % intervals that hold for all the pairs at once.",),
        python_note="Python has no pairwise test of trimmed averages with intervals for all pairs at once, so the "
                    "numbers come from R WRS2.",
        also="simplydata also gives the p-value before the adjustment and the count in each group, one row per pair, "
             "and says each pair in a sentence.",
    ),
    Entry(
        word="table.compare_before_and_after",
        option='based_on="trimmed averages"',
        data="clinic",
        ours="""
            table = sdata.get_example("clinic")
            table.compare_before_and_after("pain_week_0", "pain_week_4", based_on="trimmed averages")
        """,
        code={
            "R": """
                # compare_before_and_after("pain_week_0", "pain_week_4", based_on="trimmed averages")
                f <- WRS2::yuend(after, before, tr = 0.2)                    # (1)
                list(t = f$test, df = f$df, p = f$p.value, diff = f$diff, es = f$effsize)
            """,
            "Python": """
                {"statistic": t, "degrees of freedom": df, "p-value": p, "difference in trimmed averages": diff,
                 "effect size": es}
            """,
        },
        r_inputs="""
            import pandas as pd
            df = pd.read_csv("clinic.csv").dropna(subset=["pain_week_0", "pain_week_4"])
            before = df["pain_week_0"].to_numpy(dtype=float)
            after = df["pain_week_4"].to_numpy(dtype=float)
        """,
        r_packages=("WRS2",), compare="result",
        fields=("statistic", "degrees of freedom", "p-value", "difference in trimmed averages", "effect size"),
        tolerance=1e-9,
        choices=("the second column first, so the difference is the trimmed average after minus before, as for the "
                 "paired t-test.",),
        python_note="SciPy and statsmodels have no paired test of trimmed averages, so the numbers come from R WRS2.",
        also=TESTS_ALSO,
    ),
    Entry(
        word="table.find_correlation_between",
        option="allowing_for=, taken_out_of=",
        data="marks",
        ours="""
            table = sdata.get_example("marks")
            table.keep_rows_where("subject", is_equal_to="Maths")
            table.find_correlation_between("hours", "marks", allowing_for="height", taken_out_of="marks",
                                           show="result table")
        """,
        code={
            "R": """
                # find_correlation_between("hours", "marks", allowing_for="height", taken_out_of="marks")
                p <- ppcor::spcor.test(hours, marks, height, method = "pearson")      # (1)
                list(r = p$estimate, statistic = p$statistic, p = p$p.value, rows = p$n)
            """,
            "Python": """
                {"r": r, "statistic": statistic, "p-value": p, "rows": rows}
            """,
        },
        r_inputs="""
            import pandas as pd
            df = pd.read_csv("marks.csv").dropna(subset=["hours", "marks", "height"])
            df = df[df["subject"] == "Maths"].reset_index(drop=True)   # one row per child
            hours = df["hours"].to_numpy(dtype=float)
            marks = df["marks"].to_numpy(dtype=float)
            height = df["height"].to_numpy(dtype=float)
        """,
        r_packages=("ppcor",), compare="result", fields=("r", "statistic", "p-value", "rows"), tolerance=1e-9,
        choices=("the column named in taken_out_of= goes second: ppcor::spcor.test(x, y, z) takes z out of y only.",),
        python_note="SciPy and statsmodels have no semi-partial correlation test, so the numbers come from R ppcor.",
        also="simplydata also prints the correlation without taking the third column out, on the same rows, and "
             "says the strength in words.",
    ),
    Entry(
        word="table.check_model_of",
        option='outcome="yes or no" (Box-Tidwell)',
        data="school",
        ours="""
            table = sdata.get_example("school")
            numbers = table.check_model_of("passed", using=["hours", "sleep"], outcome="yes or no", show="numbers")
            numbers.keep_rows_where("check", is_equal_to="Box-Tidwell test of a straight log-odds link")
            numbers.keep_rows_where("term", is_equal_to="hours")
        """,
        code={"statsmodels": """
            import numpy as np
            import pandas as pd
            import statsmodels.api as sm
            df = pd.read_csv("school.csv").dropna(subset=["passed", "hours", "sleep"])
            # check_model_of("passed", using=["hours", "sleep"], outcome="yes or no"): the Box-Tidwell rows
            h, s = df["hours"], df["sleep"]
            X = sm.add_constant(pd.DataFrame({"hours": h, "sleep": s, "hours x log": h * np.log(h),
                                              "sleep x log": s * np.log(s)}))                # (1)
            fit = sm.GLM((df["passed"] == "yes").astype(float), X, family=sm.families.Binomial()).fit()
            {"value": fit.tvalues["hours x log"], "p-value": fit.pvalues["hours x log"]}
        """},
        compare="result",
        fields=("value", "p-value"),
        tolerance=1e-8,
        choices=("each number column with every value above 0 gets the column times its log, all in one refit, and "
                 "its Wald z is the test (as R glm(... + hours:log(hours) + sleep:log(sleep), family = binomial)).",),
        also="simplydata also names only the columns that bend, leaves out columns with 0 or below with a note, and "
             "gives the pictures, the calibration check and the Hosmer-Lemeshow test of a yes/no model.",
    ),
    Entry(
        word="draw_share_tiles",
        data="clinic",
        ours="""
            chart = sdata.chart(sdata.get_example("clinic"))
            chart.draw_share_tiles(x="ward", colour="infected")
        """,
        code={"statsmodels": """
            import matplotlib.pyplot as plt
            import pandas as pd
            from statsmodels.graphics.mosaicplot import mosaic
            df = pd.read_csv("clinic.csv").dropna(subset=["ward", "infected"])
            fig, ax = plt.subplots()
            # draw_share_tiles(x="ward", colour="infected")
            colours = {"yes": "#0072B2", "no": "#E69F00"}
            mosaic(df, index=["ward", "infected"], ax=ax, gap=0.01, axes_label=False,      # (1)
                   labelizer=lambda key: "", properties=lambda key: {"color": colours[key[1]]})
        """},
        compare="chart",
        check=("bars",),
        choices=("a gap of 0.01 between the tiles, no words written on them; the groups in the order they first "
                 "appear in the table.",),
        also="simplydata also writes each x group under its column of tiles, names both axes and gives a legend of "
             "the colour groups beside the tiles.",
    ),
]
