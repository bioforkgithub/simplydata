"""Book gaps, batch C (design BOOK_GAPS_DESIGN_2026-12-17, approved by Manish 2026-12-17): the rest of the
trimmed-average family on compare_averages_of and compare_each_pair_of (R WRS2 t2way, t3way, rmanova, rmmcp, bwtrim,
ancova, yuenbt, t1waybt and ancboot), find_correlation_between(test_method="hidden bell curves") (R polycor) and
compare_spreads_of(test_method="biggest over smallest spread") (Hartley's Fmax, R PMCMRplus).
"""

from . import Entry

TESTS_ALSO = "simplydata also writes the result as sentences, with the p-value as a count of studies, and names the test."

ENTRIES = [
    Entry(
        word="table.compare_averages_of",
        option='based_on="trimmed averages", for_each_group_in= a list',
        data="school",
        ours="""
            table = sdata.get_example("school")
            table.compare_averages_of("marks", for_each_group_in=["breakfast", "class"], based_on="trimmed averages")
        """,
        code={
            "R": """
                # compare_averages_of("marks", for_each_group_in=["breakfast", "class"], based_on="trimmed averages")
                d <- data.frame(marks = marks, breakfast = factor(breakfast), class = factor(klass))
                f <- WRS2::t2way(marks ~ breakfast * class, data = d, tr = 0.2)        # (1)
                list(qa = f$Qa, pa = f$A.p.value, qb = f$Qb, pb = f$B.p.value, qab = f$Qab, pab = f$AB.p.value)
            """,
            "Python": """
                {"breakfast": {"statistic": qa, "p-value": pa}, "class": {"statistic": qb, "p-value": pb},
                 "breakfast : class": {"statistic": qab, "p-value": pab}}
            """,
        },
        r_inputs="""
            import pandas as pd
            df = pd.read_csv("school.csv").dropna(subset=["marks", "breakfast", "class"])
            marks = df["marks"].to_numpy(dtype=float)
            breakfast = df["breakfast"].to_numpy(dtype=str)
            klass = df["class"].to_numpy(dtype=str)
        """,
        r_packages=("WRS2",), compare="result",
        fields=(("breakfast", "statistic"), ("breakfast", "p-value"), ("class", "statistic"), ("class", "p-value"),
                ("breakfast : class", "statistic"), ("breakfast : class", "p-value")),
        tolerance=1e-9,
        choices=("2 group columns: WRS2 t2way, 3: t3way, 20 % trimmed (\"trimmed averages 10\": 10 %); the p-values "
                 "are WRS2's, which come in steps of 0.001 (0.001 means 0.001 or less).",),
        python_note="SciPy and statsmodels have no factorial ANOVA on trimmed averages, so the numbers come from R "
                    "WRS2.",
        also=TESTS_ALSO + " It also gives the trimmed average of every combination of groups.",
    ),
    Entry(
        word="table.compare_averages_of",
        option='based_on="trimmed averages", matched_by=',
        data="marks",
        ours="""
            table = sdata.get_example("marks")
            table.compare_averages_of("marks", for_each_group_in="subject", matched_by="name",
                                      based_on="trimmed averages")
        """,
        code={
            "R": """
                # compare_averages_of("marks", for_each_group_in="subject", matched_by="name",
                #                     based_on="trimmed averages")
                f <- WRS2::rmanova(marks, subject, name, tr = 0.2)        # (1)
                list(F = f$test, df1 = f$df1, df2 = f$df2, p = f$p.value)
            """,
            "Python": """
                {"statistic": F, "degrees of freedom 1": df1, "degrees of freedom 2": df2, "p-value": p}
            """,
        },
        r_inputs="""
            import pandas as pd
            df = pd.read_csv("marks.csv").dropna(subset=["marks", "subject", "name"])
            marks = df["marks"].to_numpy(dtype=float)
            subject = df["subject"].to_numpy(dtype=str)
            name = df["name"].to_numpy(dtype=str)
        """,
        r_packages=("WRS2",), compare="result",
        fields=("statistic", "degrees of freedom 1", "degrees of freedom 2", "p-value"), tolerance=1e-9,
        choices=("20 % trimmed; the degrees of freedom corrected by WRS2's own estimate from the Winsorised values "
                 "(so no separate check of sphericity); names not in every group are left out first, with a note.",),
        python_note="SciPy and statsmodels have no repeated-measures test of trimmed averages, so the numbers come "
                    "from R WRS2.",
        also=TESTS_ALSO + " It also gives the trimmed average of each group and points to the pairs.",
    ),
    Entry(
        word="table.compare_each_pair_of",
        option='based_on="trimmed averages", matched_by=',
        data="marks",
        ours="""
            table = sdata.get_example("marks")
            table.compare_each_pair_of("marks", for_each_group_in="subject", matched_by="name",
                                       based_on="trimmed averages")
        """,
        code={
            "R": """
                # compare_each_pair_of("marks", for_each_group_in="subject", matched_by="name",
                #                      based_on="trimmed averages")
                f <- WRS2::rmmcp(marks, subject, name, tr = 0.2)$comp        # (1)
                list(d = f[1, "psihat"], lo = f[1, "ci.lower"], hi = f[1, "ci.upper"], p = f[1, "p.value"],
                     ph = p.adjust(f[, "p.value"], method = "hochberg")[1])
            """,
            "Python": """
                {"trimmed average of the differences": d, "difference 95 % CI low": lo,
                 "difference 95 % CI high": hi, "p-value": p, "p-value (Hochberg)": ph}
            """,
        },
        r_inputs="""
            import pandas as pd
            df = pd.read_csv("marks.csv").dropna(subset=["marks", "subject", "name"])
            df = df.sort_values(["name", "subject"])    # rmmcp takes the groups in the order they come
            marks = df["marks"].to_numpy(dtype=float)
            subject = df["subject"].to_numpy(dtype=str)
            name = df["name"].to_numpy(dtype=str)
        """,
        r_packages=("WRS2",), compare="result",
        fields=("trimmed average of the differences", "difference 95 % CI low", "difference 95 % CI high", "p-value",
                "p-value (Hochberg)"), tolerance=1e-9,
        choices=("the 20 % trimmed average of each person's differences, with rmmcp's Bonferroni intervals and "
                 "Hochberg-adjusted p-values (R p.adjust(method = \"hochberg\"); rmmcp's own significance column "
                 "intends Rom's step-up method (Rom 1990), but in WRS2 1.1.7 its critical values are worked out from "
                 "the wrong column, so they are not used); the groups sorted first (by value when every name is a number, else "
                 "alphabetically), so the pairs and the signs of their differences do not depend on the order of "
                 "the rows.",),
        python_note="Python has no pairwise test of matched trimmed averages, so the numbers come from R WRS2.",
        also="simplydata also says which adjustment the intervals and the p-values use, and that it differs from the "
             "Holm adjustment of the other pair tests.",
    ),
    Entry(
        word="table.compare_averages_of",
        option='based_on="trimmed averages", matched_by=, for_each_group_in= a list',
        data="marks",
        ours="""
            table = sdata.get_example("marks")
            table.compare_averages_of("marks", for_each_group_in=["subject", "class"], matched_by="name",
                                      based_on="trimmed averages")
        """,
        code={
            "R": """
                # compare_averages_of("marks", for_each_group_in=["subject", "class"], matched_by="name",
                #                     based_on="trimmed averages")
                d <- data.frame(marks = marks, class = factor(klass), subject = factor(subject), name = factor(name))
                f <- WRS2::bwtrim(marks ~ class * subject, id = name, data = d, tr = 0.2)        # (1)
                list(qa = f$Qa, pa = f$A.p.value, qb = f$Qb, pb = f$B.p.value, qab = f$Qab, pab = f$AB.p.value)
            """,
            "Python": """
                {"class": {"statistic": qa, "p-value": pa}, "subject": {"statistic": qb, "p-value": pb},
                 "class : subject": {"statistic": qab, "p-value": pab}}
            """,
        },
        r_inputs="""
            import pandas as pd
            df = pd.read_csv("marks.csv").dropna(subset=["marks", "subject", "class", "name"])
            df = df.sort_values(["class", "name", "subject"])    # bwtrim reads each person at the same place
            marks = df["marks"].to_numpy(dtype=float)
            klass = df["class"].to_numpy(dtype=str)
            subject = df["subject"].to_numpy(dtype=str)
            name = df["name"].to_numpy(dtype=str)
        """,
        r_packages=("WRS2",), compare="result",
        fields=(("class", "statistic"), ("class", "p-value"), ("subject", "statistic"), ("subject", "p-value"),
                ("class : subject", "statistic"), ("class : subject", "p-value")),
        tolerance=1e-9,
        choices=("the column with more than one row for each name is the matched one, the other the between "
                 "column; rows are sorted first (bwtrim reads each person at the same place in every group); 20 % "
                 "trimmed; between groups with different numbers of people stop with advice (WRS2 1.1.7 bwtrim "
                 "takes every group's size from the first group then).",),
        python_note="Python has no mixed design on trimmed averages, so the numbers come from R WRS2.",
        also=TESTS_ALSO + " Two matched columns stop with advice, and so do the pairs of a mixed design.",
    ),
    Entry(
        word="table.compare_averages_of",
        option="allowing_for=",
        data="school",
        ours="""
            table = sdata.get_example("school")
            table.compare_averages_of("marks", for_each_group_in="breakfast", allowing_for="hours",
                                      based_on="trimmed averages")
        """,
        code={
            "R": """
                # compare_averages_of("marks", for_each_group_in="breakfast", allowing_for="hours",
                #                     based_on="trimmed averages")
                d <- data.frame(marks = marks, breakfast = factor(breakfast), hours = hours)
                f <- WRS2::ancova(marks ~ breakfast + hours, data = d, tr = 0.2)        # (1)
                list(x = f$evalpts[1], d = f$trDiff[1], lo = f$ci.low[1], hi = f$ci.hi[1], t = f$test[1],
                     p = f$p.vals[1])
            """,
            "Python": """
                {"hours": x, "difference": d, "difference 95 % CI low": lo, "difference 95 % CI high": hi,
                 "statistic": t, "p-value": p}
            """,
        },
        r_inputs="""
            import pandas as pd
            df = pd.read_csv("school.csv").dropna(subset=["marks", "breakfast", "hours"])
            marks = df["marks"].to_numpy(dtype=float)
            breakfast = df["breakfast"].to_numpy(dtype=str)
            hours = df["hours"].to_numpy(dtype=float)
        """,
        r_packages=("WRS2",), compare="result",
        fields=("hours", "difference", "difference 95 % CI low", "difference 95 % CI high", "statistic", "p-value"),
        tolerance=1e-9,
        choices=("WRS2 ancova's own points of the other column (up to 5, from the larger group: the lowest and "
                 "highest where both groups have at least 12 rows close by, within one R mad() (the median absolute "
                 "deviation times 1.4826), and 3 spread by rank between them), 20 % trimmed, intervals that hold for "
                 "all the points at once, p-values not adjusted; the "
                 "groups in WRS2's order.",),
        python_note="Python has no ANCOVA on trimmed averages, so the numbers come from R WRS2.",
        also="simplydata also says how many rows are close by in each group at each point, and stops with the "
             "reason when too few are.",
    ),
    Entry(
        word="table.compare_averages_of",
        option='p_value_by="bootstrap"',
        data="school",
        ours="""
            table = sdata.get_example("school")
            table.compare_averages_of("marks", for_each_group_in="breakfast", based_on="trimmed averages",
                                      p_value_by="bootstrap")
        """,
        code={
            "R": """
                # compare_averages_of("marks", for_each_group_in="breakfast", based_on="trimmed averages",
                #                     p_value_by="bootstrap")
                d <- data.frame(marks = marks, breakfast = factor(breakfast))
                set.seed(1)
                f <- WRS2::yuenbt(marks ~ breakfast, data = d, tr = 0.2, nboot = 599)        # (1)
                list(t = f$test, p = f$p.value, lo = f$conf.int[1], hi = f$conf.int[2])
            """,
            "Python": """
                {"statistic": t, "p-value": p, "difference 95 % CI low": lo, "difference 95 % CI high": hi}
            """,
        },
        r_inputs="""
            import pandas as pd
            df = pd.read_csv("school.csv").dropna(subset=["marks", "breakfast"])
            marks = df["marks"].to_numpy(dtype=float)
            breakfast = df["breakfast"].to_numpy(dtype=str)
        """,
        r_packages=("WRS2",), compare="result",
        fields=("statistic", "p-value", "difference 95 % CI low", "difference 95 % CI high"), tolerance=1e-12,
        choices=("599 resamples (resamples=) with R seed 1 (with_seed=), WRS2's own default number; 2 groups yuenbt, "
                 "3 or more t1waybt, with allowing_for= ancboot (which always uses its own fixed seed, set.seed(2) "
                 "inside WRS2's linconb, so with_seed= stops there).",),
        python_note="Python has no bootstrap test of trimmed averages, so the numbers come from R WRS2.",
        also=TESTS_ALSO + " The printout says the result is random and which seed gives it again.",
    ),
    Entry(
        word="table.find_correlation_between",
        option='test_method="hidden bell curves"',
        data="course_feedback",
        ours="""
            table = sdata.get_example("course_feedback")
            table.turn_into_categories(["teaching", "materials"],
                                       in_order=["strongly disagree", "disagree", "neutral", "agree",
                                                 "strongly agree"])
            table.find_correlation_between("teaching", "materials", test_method="hidden bell curves")
        """,
        code={
            "R": """
                # find_correlation_between("teaching", "materials", test_method="hidden bell curves")
                list(r = polycor::polychor(teaching, materials, ML = TRUE))        # (1)
            """,
            "Python": """
                r
            """,
        },
        r_inputs="""
            import pandas as pd
            order = ["strongly disagree", "disagree", "neutral", "agree", "strongly agree"]
            df = pd.read_csv("course_feedback.csv").dropna(subset=["teaching", "materials"])
            teaching = df["teaching"].map({v: i + 1 for i, v in enumerate(order)}).to_numpy(dtype=float)
            materials = df["materials"].map({v: i + 1 for i, v in enumerate(order)}).to_numpy(dtype=float)
        """,
        r_packages=("polycor",), compare="value", tolerance=1e-6,
        choices=("polycor's maximum-likelihood estimate (ML = TRUE) with its standard error; two groups columns "
                 "give the polychoric correlation (tetrachoric for two columns of two values), a number column and "
                 "a groups column the polyserial (biserial for two values).",),
        python_note="SciPy and statsmodels have no polychoric or polyserial correlation, so it comes from R polycor.",
        also="simplydata also prints the order of the groups it used and polycor's check that the hidden scales are "
             "bell-shaped together (none for a 2 x 2 table).",
    ),
    Entry(
        word="table.compare_spreads_of",
        option='test_method="biggest over smallest spread"',
        data="marks",
        ours="""
            table = sdata.get_example("marks")
            table.keep_rows_where("subject", is_equal_to="Maths")
            table.compare_spreads_of("marks", for_each_group_in="class", test_method="biggest over smallest spread")
        """,
        code={
            "R": """
                # compare_spreads_of("marks", for_each_group_in="class", test_method="biggest over smallest spread")
                t <- PMCMRplus::hartleyTest(marks, factor(klass))        # (1)
                list(f = t$statistic, df = t$parameter[1], p = t$p.value)
            """,
            "Python": """
                {"statistic": f, "degrees of freedom": df, "p-value": p}
            """,
        },
        r_inputs="""
            import pandas as pd
            df = pd.read_csv("marks.csv").dropna(subset=["marks", "class"])
            df = df[df["subject"] == "Maths"]
            marks = df["marks"].to_numpy(dtype=float)
            klass = df["class"].to_numpy(dtype=str)
        """,
        r_packages=("PMCMRplus",), compare="result", fields=("statistic", "degrees of freedom", "p-value"),
        tolerance=1e-12,
        choices=("Hartley's Fmax, the biggest variance over the smallest, with its p-value from Hartley's "
                 "distribution (PMCMRplus hartleyTest); groups of the same size only.",),
        python_note="SciPy and statsmodels have no Hartley's Fmax, so it comes from R PMCMRplus (Levene's test, the "
                    "default, needs no R).",
        also=TESTS_ALSO + " Groups of different sizes stop with advice (Levene's test).",
    ),
]
