"""Book gaps, batch E1 (design BATCH_E_DESIGN_2026-12-20, approved by Manish 2026-12-20): the Huynh-Feldt correction of
compare_averages_of(matched_by=, test_method="huynh-feldt") (R afex), Kenward-Roger t-tests of explain(grouped_by=,
p_value_by="kenward-roger") (R lmerTest with pbkrtest) and Pettitt's test of find_change_points_in(based_on="ranks")
(R trend). Each runs on R's own copy of a table that suits the method: afex's obk.long (sphericity clearly not met, so
the correction matters), datasets' ChickWeight (unequal groups) and the Nile's yearly flow (one known drop, 1898).
"""

from . import Entry

SENTENCE = "simplydata also says the answer in words, with the p-value sentence."

ENTRIES = [
    Entry(
        word="table.compare_averages_of", option='test_method="huynh-feldt"',
        ours="""
            table = sdata.get_example("obk.long", from_r_package="afex")
            table.compare_averages_of("value", for_each_group_in=["phase", "hour", "treatment", "gender"],
                                      matched_by="id", test_method="huynh-feldt")
        """,
        code={
            "R": """
                # compare_averages_of("value", for_each_group_in=["phase", "hour", "treatment", "gender"],
                #                     matched_by="id", test_method="huynh-feldt")
                a <- afex::aov_ez(id = "id", dv = "value", data = afex::obk.long, within = c("phase", "hour"),
                                  between = c("treatment", "gender"))
                t <- anova(a, correction = "HF", es = "ges")                       # (1)
                list(f = t["phase", "F"], df1 = t["phase", "num Df"], df2 = t["phase", "den Df"],
                     p = t["phase", "Pr(>F)"])
            """,
            "Python": """
                {"statistic": f, "degrees of freedom 1": df1, "degrees of freedom 2": df2, "p-value": p}
            """,
        },
        r_inputs="pass  # nothing from Python: R reads afex's obk.long itself",
        r_packages=("afex",),
        compare="result", row="phase", fields=("statistic", "degrees of freedom 1", "degrees of freedom 2", "p-value"),
        tolerance=1e-9,
        choices=("the Huynh-Feldt correction, anova(correction = \"HF\"); an epsilon above 1 is used as 1, as afex "
                 "and car do.",),
        python_note="statsmodels AnovaRM has no sphericity correction, so the ANOVA comes from R afex.",
        also="simplydata also gives both epsilons (Greenhouse-Geisser and Huynh-Feldt) and Mauchly's test in the "
             "table, and says in words when an epsilon above 1 means no correction. " + SENTENCE,
    ),
    Entry(
        word="table.explain", option='p_value_by="kenward-roger"',
        ours="""
            table = sdata.get_example("ChickWeight", from_r_package="datasets")
            table.explain("weight", using=["Time", "Diet"], grouped_by="Chick", p_value_by="kenward-roger")
        """,
        code={
            "R": """
                # explain("weight", using=["Time", "Diet"], grouped_by="Chick", p_value_by="kenward-roger")
                m <- lmerTest::lmer(weight ~ Time + Diet + (1 | Chick),
                                    data = datasets::ChickWeight)
                s <- summary(m, ddf = "Kenward-Roger")$coefficients            # (1)
                list(se = s["Diet3", "Std. Error"], df = s["Diet3", "df"], p = s["Diet3", "Pr(>|t|)"])
            """,
            "Python": """
                {"standard error": se, "degrees of freedom": df, "p-value": p}
            """,
        },
        r_inputs="pass  # nothing from Python: R reads datasets' ChickWeight itself",
        r_packages=("lmerTest", "pbkrtest"),
        ours_r=("lmerTest", "pbkrtest", "performance"),
        compare="result", row="Diet (3)", fields=("standard error", "degrees of freedom", "p-value"), tolerance=1e-6,
        choices=("t-tests with Kenward-Roger's degrees of freedom and adjusted standard errors (pbkrtest), from the "
                 "REML fit.",),
        python_note="statsmodels has no Kenward-Roger degrees of freedom for MixedLM, so simplydata runs lmerTest "
                    "with pbkrtest.",
        also="simplydata also gives each effect's interval from the same t distribution, tests a group column with "
             "three or more groups as a whole (lmerTest contest(ddf = \"Kenward-Roger\")), and notes when a large "
             "table makes Kenward-Roger slow. " + SENTENCE,
    ),
    Entry(
        word="table.find_change_points_in", option='based_on="ranks"',
        ours="""
            table = sdata.get_example("Nile", from_r_package="datasets")
            table.find_change_points_in("Nile", sorted_by="time", based_on="ranks")
        """,
        code={
            "R": """
                # find_change_points_in("Nile", sorted_by="time", based_on="ranks")
                found <- trend::pettitt.test(datasets::Nile)                     # (1)
                k <- found$estimate[[1]]
                list(to = stats::time(datasets::Nile)[k], statistic = unname(found$statistic), p = found$p.value)
            """,
            "Python": """
                {"to": to, "statistic": statistic, "p-value": p}
            """,
        },
        r_inputs="pass  # nothing from Python: R reads datasets' Nile itself",
        r_packages=("trend",),
        compare="result", fields=("to", "statistic", "p-value"), tolerance=1e-9,
        choices=("Pettitt's test of one change in level, from the ranks of the readings (trend's only method); the "
                 "change is after the reading K that trend gives.",),
        python_note="SciPy and statsmodels have no Pettitt test, so it comes from R trend.",
        also="simplydata also gives the average and standard deviation of the two pieces (R mean() and sd()), says "
             "that the p-value is an approximation and that the test finds one change only. " + SENTENCE,
    ),
]
