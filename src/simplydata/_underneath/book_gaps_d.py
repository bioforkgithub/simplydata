"""Book gaps, batch D (design BOOK_GAPS_DESIGN_2026-12-17, approved by Manish 2026-12-17): the multivariate normality
tests of compare_shape_to([columns], "normal") (R MVN), stepwise selection find_columns_that_predict(test_method="step
by step") (R stats::step), the power set how_many="all sizes" of list_ways_to_choose and count_ways_to_choose (SymPy)
and the new formula word find_length_of_curve (SymPy line_integrate).
"""

from . import Entry

ENTRIES = [
    Entry(
        word="table.compare_shape_to",
        option="a list of columns",
        data="ability_tests",
        ours="""
            table = sdata.get_example("ability_tests")
            table.compare_shape_to(["x1", "x2", "x3"], "normal")
        """,
        code={
            "R": """
                # compare_shape_to(["x1", "x2", "x3"], "normal"): the three columns together
                found <- MVN::hz(data.frame(x1, x2, x3))                          # (1)
                list(statistic = found$Statistic, p = found$p.value)
            """,
            "Python": """
                {"statistic": statistic, "p-value": p}
            """,
        },
        r_inputs="""
            import pandas as pd
            df = pd.read_csv("ability_tests.csv").dropna(subset=["x1", "x2", "x3"])
            x1 = df["x1"].to_numpy(dtype=float)
            x2 = df["x2"].to_numpy(dtype=float)
            x3 = df["x3"].to_numpy(dtype=float)
        """,
        r_packages=("MVN",), compare="result", fields=("statistic", "p-value"), tolerance=1e-10,
        choices=("the Henze-Zirkler test, MVN's own default (MVN::mvn(mvn_test = \"hz\") runs MVN::hz()); "
                 "test_method=\"mardia\" and \"royston\" run MVN::mardia() and MVN::royston(). simplydata calls them "
                 "directly, because MVN::mvn() with its default tidy = TRUE rounds to 3 digits.",),
        python_note="SciPy and statsmodels have no multivariate normality test, so it comes from R MVN (6.0 or "
                    "newer).",
        also="simplydata also leaves out the rows with an empty cell (with a note), stops when one column is a "
             "straight-line mix of the others (MVN would give numbers with no meaning), and says the answer in "
             "words with the p-value sentence.",
    ),
    Entry(
        word="table.find_columns_that_predict",
        option='test_method="step by step"',
        data="school",
        ours="""
            table = sdata.get_example("school")
            table.find_columns_that_predict("marks", using=["hours", "sleep", "breakfast"], test_method="step by step")
        """,
        code={
            "R": """
                # find_columns_that_predict("marks", using=["hours", "sleep", "breakfast"], test_method="step by step")
                full <- lm(marks ~ hours + sleep + breakfast)
                chosen <- stats::step(full, direction = "both", trace = 0)              # (1)
                b <- summary(chosen)$coefficients
                list(estimate = b["hours", 1], se = b["hours", 2], p = b["hours", 4])
            """,
            "Python": """
                {"estimate": estimate, "standard error": se, "p-value": p}
            """,
        },
        r_inputs="""
            import pandas as pd
            df = pd.read_csv("school.csv").dropna(subset=["marks", "hours", "sleep", "breakfast"])
            marks = df["marks"].to_numpy(dtype=float)
            hours = df["hours"].to_numpy(dtype=float)
            sleep = df["sleep"].to_numpy(dtype=float)
            breakfast = df["breakfast"].to_numpy(dtype=object)
        """,
        compare="result", row="hours", fields=("estimate", "standard error", "p-value"), tolerance=1e-9,
        choices=("direction = \"both\" from the model with every column, by AIC (k = 2), as R step() and "
                 "MASS::stepAIC() do by default.",),
        python_note="statsmodels has no stepwise selection, so the steps come from R's own stats::step().",
        also="simplydata also prints every step with its AIC, keeps a text column as one term, and warns that the "
             "p-values after the search are too small, pointing to the lasso.",
    ),
    Entry(
        word="sdata.list_ways_to_choose", option='how_many="all sizes"',
        ours="""
            ways = sdata.list_ways_to_choose("all sizes", out_of=["A", "B", "C"])
            [[v for v in row.values() if isinstance(v, str)] for row in ways.as_list()]
        """,
        code={"SymPy": """
            import sympy as sp
            # list_ways_to_choose("all sizes", out_of=["A", "B", "C"])
            [list(way) for size in range(4) for way in sp.subsets(["A", "B", "C"], size)]
        """},
        compare="value",
        also="simplydata also counts the ways first (SymPy Pow, 2**n) and refuses more than 100,000.",
    ),
    Entry(
        word="sdata.count_ways_to_choose", option='how_many="all sizes"',
        ours="""
            sdata.count_ways_to_choose("all sizes", out_of=10)
        """,
        code={"SymPy": """
            import sympy as sp
            # count_ways_to_choose("all sizes", out_of=10)
            int(sp.Pow(2, 10))
        """},
        compare="value", tolerance=0,
        also="Exact whole numbers however big (SymPy integers).",
    ),
    Entry(
        word="f.find_length_of_curve",
        ours="""
            formula = sdata.formula("x**2")
            formula.find_length_of_curve(between=[0, 1])
        """,
        code={"SymPy": """
            import sympy as sp
            x, a, b = sp.symbols("x a b")
            # formula.find_length_of_curve(between=[0, 1])
            curve = sp.Curve([x, x**2], (x, 0, 1))
            float(sp.line_integrate(1, curve, [a, b]))
        """},
        compare="value",
        tolerance=1e-15,
        also="simplydata also prints the exact length, and when SymPy finds none it gives the find_area_under call "
             "that adds up the same length element as a decimal.",
    ),
]
