"""Book gaps, batch E3 (design BATCH_E_DESIGN_2026-12-20, approved by Manish 2026-12-20): the chart of
find_model_averages_of(over_range_of=, with_picture=True) (R emmeans), the Brier score and calibration of chances made
elsewhere, compare_to_truth(show="how true the chances are") (R DescTools, statsmodels GLM as R glm()), and exact
matching, compare_balanced_groups_of(test_method="matching on same values") (R MatchIt method = "exact"). Each runs
on a table that suits the method: the school practice table (marks rise with hours), MASS's birthwt (chances from a
model of white mothers, checked on the other mothers, so they were made outside the rows they are checked on) and
MatchIt's lalonde (race, married and nodegree have few values, so every row finds an exact partner).
"""

from . import Entry

SENTENCE = "simplydata also says the answer in words."

ENTRIES = [
    Entry(
        word="table.find_model_averages_of", option="with_picture=",
        data="school",
        ours="""
            table = sdata.get_example("school")
            table.find_model_averages_of("marks", over_range_of="hours", using=["hours", "breakfast"],
                                         with_picture=True)
        """,
        code={
            "R": """
                # find_model_averages_of("marks", over_range_of="hours", using=["hours", "breakfast"])
                d <- na.omit(data.frame(marks = marks, hours = hours, breakfast = breakfast))
                m <- lm(marks ~ hours + breakfast, data = d)
                g <- seq(min(d$hours), max(d$hours), length.out = 50)
                e <- as.data.frame(emmeans::emmeans(m, ~ hours, at = list(hours = g)))   # (1)
                list(x = e$hours, y = e$emmean, low = e$lower.CL, high = e$upper.CL)
            """,
            "matplotlib": """
                import matplotlib.pyplot as plt
                fig, ax = plt.subplots()
                ax.plot(x, y)
                ax.fill_between(x, low, high, alpha=0.3)
            """,
        },
        r_inputs="""
            import pandas as pd
            df = pd.read_csv("school.csv")
            marks = df["marks"].to_numpy(dtype=float)
            hours = df["hours"].to_numpy(dtype=float)
            breakfast = df["breakfast"].astype(str).to_numpy()
        """,
        r_packages=("emmeans",), compare="chart", check=("lines",), tolerance=1e-9,
        choices=("the model averages of emmeans at 50 evenly spaced values of hours, with the groups of breakfast "
                 "counted equally, drawn as a line with its 95 % band.",),
        python_note="Python has no reference grid as emmeans makes it, so the averages come from R emmeans.",
        also="simplydata also prints three of the averages with their intervals and the R call, and draws one line "
             "and band for each group of for_each_group_in=. " + SENTENCE,
    ),
    Entry(
        word="table.compare_to_truth", option='show="how true the chances are"',
        ours="""
            table = sdata.get_example("birthwt", from_r_package="MASS")
            white = table.make_copy().keep_rows_where("race", is_equal_to=1)
            model = white.explain("low", using=["age", "lwt", "smoke", "ht", "ui"], outcome="yes or no")
            table.keep_rows_where("race", is_not_equal_to=1)
            table.add_predicted_column("low", using=model, name="risk")
            table.compare_to_truth("risk", truth="low", show="how true the chances are")
        """,
        code={
            "R": """
                # compare_to_truth("risk", truth="low", show="how true the chances are")
                d <- MASS::birthwt
                f <- stats::glm(low ~ age + lwt + smoke + ht + ui, family = binomial, data = d[d$race == 1, ])
                o <- d[d$race != 1, ]
                p <- unname(stats::predict(f, newdata = o, type = "response"))
                s <- stats::glm(o$low ~ qlogis(p), family = binomial)            # (1)
                ci <- stats::confint.default(s)                                   # (2)
                list(estimate = unname(stats::coef(s)[2]), low = ci[2, 1], high = ci[2, 2])
            """,
            "Python": """
                {"estimate": estimate, "estimate 95 % CI low": low, "estimate 95 % CI high": high}
            """,
        },
        r_inputs="pass  # nothing from Python: R reads MASS's birthwt itself",
        r_packages=("MASS",),
        ours_r=("DescTools",),
        compare="result", row="calibration slope",
        fields=("estimate", "estimate 95 % CI low", "estimate 95 % CI high"), tolerance=1e-8,
        choices=("the calibration slope: the logistic regression of what happened on the log-odds of the chances "
                 "(statsmodels GLM Binomial, as R glm()).",
                 "Wald intervals, as R confint.default() (R's confint() of a glm gives profile intervals instead).",),
        python_note="statsmodels gives the slope and intercept; the Brier score comes from R DescTools::BrierScore(), "
                    "the same route check_model_of uses.",
        also="simplydata also gives the Brier score with the score of always predicting the share of yes, the "
             "calibration intercept (calibration in the large), notes on chances of exactly 0 or 1 and on few "
             "events, and the calibration picture with with_picture=True. " + SENTENCE,
    ),
    Entry(
        word="table.compare_balanced_groups_of", option='test_method="matching on same values"',
        ours="""
            table = sdata.get_example("lalonde", from_r_package="MatchIt")
            table.compare_balanced_groups_of("re78", for_each_group_in="treat",
                                             allowing_for=["race", "married", "nodegree"],
                                             test_method="matching on same values", effect_for="1")
        """,
        code={
            "R": """
                # compare_balanced_groups_of("re78", for_each_group_in="treat",
                #     allowing_for=["race", "married", "nodegree"], test_method="matching on same values",
                #     effect_for="1")
                fit <- MatchIt::matchit(treat ~ race + married + nodegree, data = MatchIt::lalonde,
                                        method = "exact", estimand = "ATT")      # (1)
                md <- MatchIt::match.data(fit)
                m <- lm(re78 ~ treat, data = md, weights = weights)
                co <- lmtest::coeftest(m, vcov. = sandwich::vcovHC(m, type = "HC3"))   # (2)
                list(estimate = co["treat", 1], se = co["treat", 2], p = co["treat", 4])
            """,
            "Python": """
                {"estimate": estimate, "standard error": se, "p-value": p}
            """,
        },
        r_inputs="pass  # nothing from Python: R reads MatchIt's lalonde itself",
        r_packages=("MatchIt", "sandwich", "lmtest"),
        ours_r=("MatchIt", "cobalt", "sandwich", "lmtest"),
        compare="result", fields=("estimate", "standard error", "p-value"), tolerance=1e-9,
        choices=("exact matching: one subclass for each combination of race, married and nodegree; rows with no "
                 "partner in their subclass are left out.",
                 "HC3 robust standard errors, as the MatchIt vignette advises for exact matching (no pairs).",),
        python_note="Python has no MatchIt; the matching and the balance table come from R MatchIt and cobalt.",
        also="simplydata also prints the balance table (R cobalt), how many rows of each group found a match, and "
             "what the effect rests on. " + SENTENCE,
    ),
]
