"""Model options (S3a): explain() with an option that changes what it calls underneath.

Each entry is one option of table.explain, keyed "table.explain weights=" and so on: the box shows the call
in statsmodels, SciPy, patsy or R that gives the numbers of one row of explain()'s result table. Where no
practice table fits (matched sets), the simplydata side types its own small table with sdata.table and the box makes
the same table with pandas. The entries for the outcome= values themselves (yes or no, counts, ordered groups ...)
come last: the book "Statistics with simplydata" takes its chapter 10 examples from them.
"""

from . import Entry

SENTENCE = "simplydata also writes each effect as a sentence with its interval and p-value, and names the method."
PAIRS = """\
pairs = pd.DataFrame({"pair": [1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 8, 8],
                      "case": [1, 0] * 8,
                      "smoker": [1, 0, 1, 1, 0, 0, 1, 0, 0, 1, 1, 0, 1, 0, 0, 0]})"""


MEADOW = """
    import pandas as pd
    df = pd.read_csv("meadow.csv")
    thistle = df["thistle"].to_numpy(dtype=float)
    grazed = df["grazed"].to_numpy(dtype=object)
    nettle = df["nettle"].to_numpy(dtype=float)
"""


SCHOOL_MARKS = """
            import pandas as pd
            df = pd.read_csv("school.csv")
            marks = df["marks"].to_numpy(dtype=float)
            hours = df["hours"].to_numpy(dtype=float)
            school = df["school"].to_numpy(dtype=object)
"""


def _indent(text: str, by: str = "            ") -> str:
    return "\n".join(by + line for line in text.splitlines())


ENTRIES = [
    Entry(
        word="table.explain", option="weights=",
        data="school",
        ours="""
            table = sdata.get_example("school")
            averages = table.find_average_of("marks", for_each_group_in=["school", "breakfast"], interval=95)
            averages.explain("marks", using=["breakfast"], weights="count")
        """,
        code={"statsmodels": """
            import statsmodels.api as sm
            import pandas as pd
            df = pd.read_csv("school.csv")
            # find_average_of("marks", for_each_group_in=["school", "breakfast"], interval=95): each row an average
            averages = df.groupby(["school", "breakfast"], as_index=False).agg(
                marks=("marks", "mean"), count=("marks", "count"))
            # explain("marks", using=["breakfast"], weights="count")
            X = sm.add_constant((averages["breakfast"] == "yes").astype(float))
            fit = sm.WLS(averages["marks"], X, weights=averages["count"]).fit()     # (1)
            {"estimate": fit.params.iloc[1], "standard error": fit.bse.iloc[1],
             "p-value": fit.pvalues.iloc[1]}
        """},
        compare="result", row="breakfast (yes)", fields=("estimate", "standard error", "p-value"),
        tolerance=1e-9,
        choices=("precision weights, as R lm(weights =): statsmodels WLS; for the other outcomes GLM(var_weights=). "
                 "Not freq_weights, which would change the degrees of freedom.",),
        python_note="simplydata's standard errors of a least-squares fit are R's method, summary.lm()'s chol2inv() of "
                    "the QR factor, done with NumPy's QR and LAPACK's dpotri (approved by Manish 2026-11-22); "
                    "statsmodels' WLS above gives the same numbers here, to 1e-9.",
        also="Rows with weight 0 are left out first, as R does (statsmodels would count them in the degrees of "
             "freedom); negative weights are refused. " + SENTENCE,
    ),
    Entry(
        word="table.explain", option='outcome="yes or no (overdispersed)"',
        data="toxicity",
        ours="""
            table = sdata.get_example("toxicity")
            table.explain("dead", using=["concentration", "chemical"], outcome="yes or no", out_of="seedlings")
            table.explain("dead", using=["concentration", "chemical"], outcome="yes or no (overdispersed)",
                          out_of="seedlings")
        """,
        code={"statsmodels": """
            import pandas as pd
            import statsmodels.api as sm
            df = pd.read_csv("toxicity.csv")
            # explain("dead", using=["concentration", "chemical"], outcome="yes or no (overdispersed)", out_of="seedlings")
            X = sm.add_constant(df[["concentration"]].assign(B=(df["chemical"] == "B") * 1.0))
            share = df["dead"] / df["seedlings"]
            fit = sm.GLM(share, X, family=sm.families.Binomial(),
                         var_weights=df["seedlings"]).fit(scale="X2")   # (1)
            {"log odds ratio": fit.params.iloc[2], "standard error": fit.bse.iloc[2]}
        """},
        compare="result", row="chemical (B)", fields=("log odds ratio", "standard error"), tolerance=1e-8,
        choices=("quasi-binomial as R glm(family = quasibinomial): the shares, with the tries as var_weights and the "
                 "Pearson dispersion (scale=\"X2\"). A two-column endog would give statsmodels another dispersion.",),
        also="simplydata also gives t-based p-values with the residual degrees of freedom, as R summary(), and says "
             "that quasi-binomial has no AIC. The first line fits the plain binomial model of the dead seedlings out "
             "of the seedlings in each dish, whose note says the counts vary more than the binomial allows. "
             + SENTENCE,
    ),
    Entry(
        word="table.explain", option="matched_by=",
        ours="""
            table = sdata.table({"pair": [1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 8, 8],
                                 "case": [1, 0] * 8,
                                 "smoker": [1, 0, 1, 1, 0, 0, 1, 0, 0, 1, 1, 0, 1, 0, 0, 0]})
            table.explain("case", using=["smoker"], outcome="yes or no", matched_by="pair")
        """,
        code={"statsmodels": f"""
            import pandas as pd
            from statsmodels.discrete.conditional_models import ConditionalLogit
{_indent(PAIRS)}
            # explain("case", using=["smoker"], outcome="yes or no", matched_by="pair")
            model = ConditionalLogit(pairs["case"], pairs[["smoker"]],
                                     groups=pairs["pair"])          # (1)
            fit = model.fit(method="newton", disp=0)                  # (2)
            {{"log odds ratio": fit.params.iloc[0], "standard error": fit.bse.iloc[0]}}
        """},
        compare="result", row="smoker", fields=("log odds ratio", "standard error"), tolerance=1e-6,
        choices=("conditional logistic regression with the exact conditional likelihood, as R survival::clogit() "
                 "(its default method = \"exact\"); no intercept, each pair compared only with itself.",
                 "fitted by Newton's method to the end; statsmodels' default (BFGS) stops a little short of the "
                 "best estimates.",),
        also="Pairs with no case or no control are left out first and counted (they add nothing); a column that "
             "does not change within any pair is refused. " + SENTENCE,
    ),
    Entry(
        word="table.explain", option='show="risk ratios"',
        data="clinic",
        ours="""
            table = sdata.get_example("clinic")
            table.explain("caught_infection", using=["ward", "patient_days"], outcome="yes or no",
                          show="risk ratios")
        """,
        code={"statsmodels": """
            import statsmodels.api as sm
            import pandas as pd
            df = pd.read_csv("clinic.csv")
            # explain("caught_infection", using=["ward", "patient_days"], outcome="yes or no", show="risk ratios")
            X = sm.add_constant(df[["patient_days"]].assign(b=(df["ward"] == "ward B") * 1.0))
            y = (df["caught_infection"] == "yes").astype(float)
            fit = sm.GLM(y, X, family=sm.families.Poisson()).fit(cov_type="HC0")   # (1)
            {"log risk ratio": fit.params.iloc[2], "standard error": fit.bse.iloc[2]}
        """},
        compare="result", row="ward (ward B)", fields=("log risk ratio", "standard error"), tolerance=1e-6,
        choices=("modified Poisson regression (Zou 2004): a Poisson model for the 0/1 column with robust (HC0) "
                 "standard errors, as R glm(family = poisson) with sandwich::vcovHC(type = \"HC0\"); it always "
                 "converges, where log-binomial (test_method=\"log-binomial\") often does not.",),
        also="simplydata also prints the risk ratios (exp of the effects) and their intervals, and leaves out the "
             "AIC: the Poisson model is used only for its ratios. " + SENTENCE,
    ),
    Entry(
        word="table.explain", option='test_method="log-binomial"',
        data="school",
        ours="""
            table = sdata.get_example("school")
            table.explain("passed", using=["breakfast"], outcome="yes or no", show="risk ratios",
                          test_method="log-binomial")
        """,
        code={"statsmodels": """
            import statsmodels.api as sm
            import pandas as pd
            df = pd.read_csv("school.csv")
            # explain("passed", using=["breakfast"], outcome="yes or no", show="risk ratios", test_method="log-binomial")
            X = sm.add_constant((df["breakfast"] == "yes").astype(float))
            y = (df["passed"] == "yes").astype(float)
            log = sm.families.links.Log()
            fit = sm.GLM(y, X, family=sm.families.Binomial(link=log)).fit()   # (1)
            {"log risk ratio": fit.params.iloc[1], "standard error": fit.bse.iloc[1]}
        """},
        compare="result", row="breakfast (yes)", fields=("log risk ratio", "standard error"), tolerance=1e-6,
        choices=("a binomial model with a log link, as R glm(family = binomial(link = \"log\")); when it does not "
                 "converge (a predicted chance reaches 1), simplydata says so and points to the default modified "
                 "Poisson regression.",),
        also=SENTENCE,
    ),
    Entry(
        word="table.explain", option="giving_outliers_less_weight=",
        data="marks",
        ours="""
            table = sdata.get_example("marks")
            table.keep_rows_where("subject", is_equal_to="Maths")
            table.explain("marks", using=["hours"], giving_outliers_less_weight=True)
        """,
        code={"statsmodels": """
            import statsmodels.api as sm
            import pandas as pd
            df = pd.read_csv("marks.csv")
            df = df[df["subject"] == "Maths"].reset_index(drop=True)   # one row per child
            # explain("marks", using=["hours"], giving_outliers_less_weight=True)
            X = sm.add_constant(df["hours"])
            huber = sm.robust.norms.HuberT()                          # (1)
            fit = sm.RLM(df["marks"], X, M=huber).fit(scale_est="mad", cov="H1",
                                                       maxiter=200, tol=1e-10)   # (2)
            {"estimate": fit.params.iloc[1], "standard error": fit.bse.iloc[1],
             "p-value": fit.pvalues.iloc[1]}
        """},
        compare="result", row="hours", fields=("estimate", "standard error", "p-value"), tolerance=1e-9,
        choices=("Huber's weights with k = 1.345, the default of statsmodels and of R MASS::rlm().",
                 "the scale by the median absolute deviation and Huber's H1 covariance; R's summary(rlm) uses a "
                 "slightly different small-sample correction, so its standard errors differ in the third digit.",),
        also="simplydata also lists the rows given less weight, by their row number, and names "
             "show_rows_that_pull_model() for unusual values in the using= columns, which Huber's method does not "
             "resist. " + SENTENCE,
    ),
    Entry(
        word="table.explain", option="with_knots=",
        data="school",
        ours="""
            table = sdata.get_example("school")
            table.explain("marks", using=["hours", "breakfast"], curve_for="hours", with_knots=3)
        """,
        code={"patsy and statsmodels": """
            import numpy as np
            import statsmodels.api as sm
            from patsy import dmatrix
            import pandas as pd
            df = pd.read_csv("school.csv")
            # explain("marks", using=["hours", "breakfast"], curve_for="hours", with_knots=3)
            knots = np.quantile(df["hours"], [0.25, 0.5, 0.75])               # (1)
            curve = dmatrix("cr(hours, knots=knots, constraints='center') - 1", df)   # (2)
            X = sm.add_constant(np.column_stack([curve, df["breakfast"] == "yes"]))
            fit = sm.OLS(df["marks"], X.astype(float)).fit()
            {"estimate": fit.params.iloc[-1], "standard error": fit.bse.iloc[-1]}
        """},
        compare="result", row="breakfast (yes)", fields=("estimate", "standard error"), tolerance=1e-9,
        choices=("the knots at the quantiles of all the values, as R splines::ns() places them; patsy's own df= "
                 "would take the quantiles of the distinct values (mgcv's rule) and give another curve.",
                 "a natural cubic spline without its constant (constraints=\"center\"): the same curves as R "
                 "lm(marks ~ splines::ns(hours, df = 4) + breakfast), so the fitted values and the other effects "
                 "are R's.",),
        also="simplydata also tests the whole curve (is it flat?) with an F test, and leaves the spline's own "
             "numbers out of the printout: they depend on the basis and mean little. " + SENTENCE,
    ),
    Entry(
        word="table.explain", option='show="standardised effects"',
        data="school",
        ours="""
            table = sdata.get_example("school")
            table.explain("marks", using=["hours", "breakfast"], show="standardised effects")
        """,
        code={"statsmodels": """
            import statsmodels.api as sm
            import pandas as pd
            df = pd.read_csv("school.csv")
            # explain("marks", using=["hours", "breakfast"], show="standardised effects")
            def z(v):
                return (v - v.mean()) / v.std()                       # (1)
            X = sm.add_constant(df[["hours"]].apply(z).assign(b=(df["breakfast"] == "yes") * 1.0))
            fit = sm.OLS(z(df["marks"]), X).fit()                     # (2)
            {"estimate": fit.params.iloc[1], "standard error": fit.bse.iloc[1]}
        """},
        compare="result", row="hours", fields=("estimate", "standard error"), tolerance=1e-9,
        choices=("z-scores with the standard deviation of n - 1 (pandas' std(), R's sd()), on the rows the model "
                 "uses.",
                 "the model fitted again on the z-scores, as R effectsize::standardize_parameters(method = "
                 "\"refit\"); group columns stay as they are, and the outcome is standardised only for numbers.",),
        also="simplydata also prints what one standard deviation is in each column and the warning that "
             "standardised effects depend on the sample's spread (Greenland et al. 1986). " + SENTENCE,
    ),
    Entry(
        word="table.explain", option='show="how well it fits"',
        data="school",
        ours="""
            table = sdata.get_example("school")
            table.explain("marks", using=["hours", "breakfast"], show="how well it fits")
        """,
        code={"statsmodels": """
            import statsmodels.formula.api as smf
            import pandas as pd
            df = pd.read_csv("school.csv")
            # explain("marks", using=["hours", "breakfast"], show="how well it fits")
            fit = smf.ols("marks ~ hours + breakfast", data=df).fit()
            {"value": fit.rsquared}                                   # (1)
        """},
        compare="result", row="R squared", fields=("value",), tolerance=1e-9,
        choices=("one row per fit measure, in the order the printout says them, as R broom::glance(); the effects "
                 "stay in explain()'s own table, one row per term (broom::tidy()). AIC and BIC are R's AIC() and "
                 "BIC(), which count the standard deviation too (statsmodels' fit.aic + 2).",),
        also="simplydata also gives the adjusted R squared, the F test of the model as a whole (fit.fvalue, "
             "fit.f_pvalue), AIC, BIC and the rows used (fit.nobs) in the same table, and prints them in words.",
    ),
    Entry(
        word="table.explain", option='interval_by="bootstrap"',
        data="marks",
        ours="""
            table = sdata.get_example("marks")
            table.keep_rows_where("subject", is_equal_to="Maths")
            table.explain("marks", using=["hours"], interval_by="bootstrap", resamples=999, with_seed=1)
        """,
        code={"SciPy and statsmodels": """
            import numpy as np
            import statsmodels.api as sm
            from scipy import stats
            import pandas as pd
            df = pd.read_csv("marks.csv")
            df = df[df["subject"] == "Maths"].reset_index(drop=True)   # one row per child
            # explain("marks", using=["hours"], interval_by="bootstrap", resamples=999, with_seed=1)
            X, y = sm.add_constant(df["hours"]).to_numpy(), df["marks"].to_numpy()
            def refit(rows):                                          # (1)
                return sm.OLS(y[rows], X[rows]).fit().params
            res = stats.bootstrap((np.arange(len(y)),), refit, n_resamples=999, method="BCa",
                                  vectorized=False, rng=np.random.default_rng(1))   # (2)
            {"95 % CI low": res.confidence_interval.low[1], "95 % CI high": res.confidence_interval.high[1]}
        """},
        compare="result", row="hours", fields=("95 % CI low", "95 % CI high"), tolerance=1e-9,
        choices=("the rows are drawn again whole (case resampling), and the same model is fitted to each new "
                 "table.",
                 "BCa intervals (bias-corrected and accelerated), as R boot::boot.ci(type = \"bca\"); with_seed= "
                 "fixes the random draws.",),
        also="The p-values stay the model's usual ones; simplydata says so, and how many times the rows were "
             "drawn. " + SENTENCE,
    ),
    Entry(
        word="table.explain", option='interval_by="profile"',
        data="school",
        ours="""
            table = sdata.get_example("school")
            table.explain("passed", using=["hours"], outcome="yes or no", interval_by="profile")
        """,
        code={
            "R": """
                # explain("passed", using=["hours"], outcome="yes or no", interval_by="profile")
                # passed (1 = yes) and hours: two columns of sdata.get_example("school")
                m <- stats::glm(passed ~ hours, family = stats::binomial)
                ci <- stats::confint(m)                             # (1)
                list(low = ci[2, 1], high = ci[2, 2])
            """,
            "Python": """
                import math
                {"95 % CI low": math.exp(low), "95 % CI high": math.exp(high)}   # odds ratios
            """,
        },
        r_inputs="""
            import pandas as pd
            school = pd.read_csv("school.csv")
            passed = (school["passed"] == "yes").to_numpy(dtype=float)
            hours = school["hours"].to_numpy(dtype=float)
        """,
        r_packages=(),  # base R (stats) only
        compare="result", row="hours", fields=("95 % CI low", "95 % CI high"), tolerance=1e-7,
        choices=("profile-likelihood intervals, R's confint() of a glm (in stats since R 4.4; before, in MASS); "
                 "safer than Wald intervals with few rows or effects far from 1.",),
        python_note="statsmodels gives Wald intervals only, so the profile intervals come from R.",
        also="The p-values stay the usual ones. " + SENTENCE,
    ),
    Entry(
        word="table.explain", option='p_value_by="likelihood ratio"',
        data="school",
        ours="""
            table = sdata.get_example("school")
            table.explain("passed", using=["hours", "breakfast"], outcome="yes or no",
                          p_value_by="likelihood ratio")
        """,
        code={"statsmodels and SciPy": """
            import statsmodels.api as sm
            from scipy import stats
            import pandas as pd
            df = pd.read_csv("school.csv")
            # explain("passed", using=["hours", "breakfast"], outcome="yes or no", p_value_by="likelihood ratio")
            y = (df["passed"] == "yes").astype(float)
            X = sm.add_constant(df[["hours"]].assign(b=(df["breakfast"] == "yes") * 1.0))
            full = sm.GLM(y, X, family=sm.families.Binomial()).fit()
            small = sm.GLM(y, X.drop(columns="hours"), family=sm.families.Binomial()).fit()   # (1)
            {"p-value": stats.chi2.sf(small.deviance - full.deviance, 1)}
        """},
        compare="result", row="hours", fields=("p-value",), tolerance=1e-8,
        choices=("each column left out in turn and the deviances compared (chi-square, 1 df), as R drop1(m, test = "
                 "\"LRT\"); a group column is tested whole, and a column inside an interaction is not tested alone.",),
        also=SENTENCE,
    ),
    Entry(
        word="table.explain", option="crossed_with=",
        ours="""
            table = sdata.get_example("VerbAgg", from_r_package="lme4")
            table.explain("r2", using=["Anger", "Gender"], outcome="yes or no", grouped_by="id", crossed_with="item")
        """,
        code={
            "R": """
                # explain("r2", using=["Anger", "Gender"], outcome="yes or no", grouped_by="id", crossed_with="item")
                d <- lme4::VerbAgg
                d$id <- factor(as.character(d$id))       # simplydata hands the groups to R as text,
                d$item <- factor(as.character(d$item))   # so their order is that of text
                m <- lme4::glmer(r2 ~ Anger + Gender + (1 | id) + (1 | item),
                                 family = binomial, data = d)                  # (1)
                list(b = lme4::fixef(m)[2], se = sqrt(diag(as.matrix(vcov(m))))[2])
            """,
            "Python": """
                {"log odds ratio": b, "standard error": se}
            """,
        },
        r_inputs="pass  # nothing from Python: R reads lme4's VerbAgg itself",
        r_packages=("lme4",),
        ours_r=("lme4", "performance"),
        compare="result", row="Anger", fields=("log odds ratio", "standard error"), tolerance=1e-6,
        choices=("two groupings crossed with each other, (1 | id) + (1 | item): each person answers every item, "
                 "fitted in R lme4 (glmer for yes or no, lmer by REML for numbers); statsmodels MixedLM takes one "
                 "grouping (or groups inside groups), so R fits it.",),
        python_note="statsmodels MixedLM fits one grouping or groups inside groups, not two crossed ones.",
        also="simplydata also prints the variance of each grouping and of the rows, the share of each, and a note "
             "for a grouping with fewer than 5 groups. " + SENTENCE,
    ),
    Entry(
        word="table.explain", option='outcome="counts with many zeros that vary a lot"',
        data="meadow",
        ours="""
            table = sdata.get_example("meadow")
            table.explain("thistle", using=["grazed", "nettle"], outcome="counts with many zeros that vary a lot")
        """,
        code={
            "R": """
                # explain("thistle", using=["grazed", "nettle"], outcome="counts with many zeros that vary a lot")
                # thistle, grazed and nettle: three columns of sdata.get_example("meadow")
                z <- pscl::zeroinfl(thistle ~ grazed + nettle, dist = "negbin")   # (1)
                list(b = coef(z, model = "count")[2], se = sqrt(diag(vcov(z)))[2])
            """,
            "Python": """
                {"log ratio": b, "standard error": se}
            """,
        },
        r_inputs=MEADOW,
        r_packages=("pscl",),
        compare="result", row="grazed (yes)", fields=("log ratio", "standard error"), tolerance=1e-9,
        choices=("zero-inflated negative binomial regression with a logistic zero part and the same columns in "
                 "both parts, pscl::zeroinfl(dist = \"negbin\")'s defaults.",),
        python_note="statsmodels ZeroInflatedNegativeBinomialP gives the same estimates but other standard errors.",
        also="The row compared is the count part; simplydata prints both parts in two blocks, and theta in words. "
             + SENTENCE,
    ),
    Entry(
        word="table.explain", option='outcome="counts in two steps"',
        data="meadow",
        ours="""
            table = sdata.get_example("meadow")
            table.explain("thistle", using=["grazed", "nettle"], outcome="counts in two steps")
        """,
        code={
            "R": """
                # explain("thistle", using=["grazed", "nettle"], outcome="counts in two steps")
                # thistle, grazed and nettle: three columns of sdata.get_example("meadow")
                h <- pscl::hurdle(thistle ~ grazed + nettle, dist = "poisson",
                                  zero.dist = "binomial")                 # (1)
                list(b = coef(h, model = "count")[2], se = sqrt(diag(vcov(h)))[2])
            """,
            "Python": """
                {"log ratio": b, "standard error": se}
            """,
        },
        r_inputs=MEADOW,
        r_packages=("pscl",),
        compare="result", row="grazed (yes)", fields=("log ratio", "standard error"), tolerance=1e-9,
        choices=("a hurdle model: a logistic part for zero or not (pscl's binomial zero part, the textbook form) "
                 "and a Poisson part cut off at 1 for the counts above 0.",),
        python_note="statsmodels HurdleCountModel has no logistic zero part (its default zero part is Poisson).",
        also="The row compared is the second step (how many, when not zero); simplydata prints both steps in two "
             "blocks. " + SENTENCE,
    ),
    Entry(
        word="table.explain", option="zero_part_using=",
        data="meadow",
        ours="""
            table = sdata.get_example("meadow")
            table.explain("thistle", using=["grazed", "nettle"], outcome="counts with many zeros",
                          zero_part_using=["grazed"])
        """,
        code={
            "R": """
                # explain("thistle", using=["grazed", "nettle"], outcome="counts with many zeros", zero_part_using=["grazed"])
                # thistle, grazed and nettle: three columns of sdata.get_example("meadow")
                z <- pscl::zeroinfl(thistle ~ grazed + nettle | grazed,
                                    dist = "poisson")                     # (1)
                list(b = coef(z, model = "count")[2], se = sqrt(diag(vcov(z)))[2])
            """,
            "Python": """
                {"log ratio": b, "standard error": se}
            """,
        },
        r_inputs=MEADOW,
        r_packages=("pscl",),
        compare="result", row="grazed (yes)", fields=("log ratio", "standard error"), tolerance=1e-9,
        choices=("the zero part gets its own columns, pscl's y ~ x | z; without zero_part_using= both parts use "
                 "the columns of using=.",),
        python_note="statsmodels ZeroInflatedPoisson takes exog_infl= for the zero part too, with other standard "
                    "errors.",
        also=SENTENCE,
    ),
    # ---------------------------------------------------------------- the outcome= values (chapter 10 of the book)
    Entry(
        word="table.explain", option='outcome="yes or no"',
        data="clinic",
        ours="""
            table = sdata.get_example("clinic")
            table.explain("caught_infection", using=["ward", "patient_days"], outcome="yes or no")
        """,
        code={"statsmodels": """
            import statsmodels.api as sm
            import pandas as pd
            df = pd.read_csv("clinic.csv")
            # explain("caught_infection", using=["ward", "patient_days"], outcome="yes or no")
            X = sm.add_constant(df[["patient_days"]].assign(b=(df["ward"] == "ward B") * 1.0))
            y = (df["caught_infection"] == "yes").astype(float)
            fit = sm.GLM(y, X, family=sm.families.Binomial()).fit(tol=1e-10)   # (1)
            {"log odds ratio": fit.params.iloc[2], "standard error": fit.bse.iloc[2]}
        """},
        compare="result", row="ward (ward B)", fields=("log odds ratio", "standard error"), tolerance=1e-8,
        choices=("logistic regression as R glm(family = binomial), fitted by IRLS (statsmodels GLM) to a change of "
                 "1e-10 (statsmodels' own default, 1e-8, stops a little sooner, in the sixth digit of the standard "
                 "errors); odds ratios with Wald intervals as R confint.default().",),
        also="simplydata also counts the rows in the smaller of yes and no for each effect, checks for separation "
             "and says when an odds ratio is not a risk ratio. " + SENTENCE,
    ),
    Entry(
        word="table.explain", option='outcome="counts"',
        data="deaths_by_age",
        ours="""
            table = sdata.get_example("deaths_by_age")
            table.explain("deaths", using=["age_band", "county"], outcome="counts", time="person_years")
        """,
        code={"statsmodels": """
            import numpy as np
            import statsmodels.api as sm
            import pandas as pd
            df = pd.read_csv("deaths_by_age.csv")
            # explain("deaths", using=["age_band", "county"], outcome="counts", time="person_years")
            X = sm.add_constant(pd.get_dummies(df[["age_band", "county"]], drop_first=True, dtype=float))
            fit = sm.GLM(df["deaths"], X, family=sm.families.Poisson(),
                         exposure=df["person_years"]).fit()          # (1)
            {"log rate ratio": fit.params["county_Northvale"], "standard error": fit.bse["county_Northvale"]}
        """},
        compare="result", row="county (Northvale)", fields=("log rate ratio", "standard error"), tolerance=1e-8,
        choices=("Poisson regression as R glm(family = poisson) with offset = log(person_years): time= is the "
                 "exposure, so the ratios compare rates per person-year.",),
        also="simplydata also tests each group column as a whole by a likelihood-ratio test and checks the residual "
             "deviance for counts that vary more than Poisson allows. " + SENTENCE,
    ),
    Entry(
        word="table.explain", option='outcome="counts (overdispersed)"',
        data="resistome",
        ours="""
            table = sdata.get_example("resistome")
            table.explain("blaTEM", using=["site"], outcome="counts", time="reads")
            table.explain("blaTEM", using=["site"], outcome="counts (overdispersed)", time="reads")
        """,
        code={"statsmodels": """
            import statsmodels.api as sm
            import pandas as pd
            df = pd.read_csv("resistome.csv")
            # explain("blaTEM", using=["site"], outcome="counts (overdispersed)", time="reads")
            X = sm.add_constant(pd.get_dummies(df["site"], drop_first=True, dtype=float))
            fit = sm.GLM(df["blaTEM"], X, family=sm.families.Poisson(),
                         exposure=df["reads"]).fit(scale="X2")      # (1)
            {"log rate ratio": fit.params["hospital effluent"], "standard error": fit.bse["hospital effluent"]}
        """},
        compare="result", row="site (hospital effluent)", fields=("log rate ratio", "standard error"),
        tolerance=1e-8,
        choices=("quasi-Poisson as R glm(family = quasipoisson): the Poisson estimates, with the Pearson dispersion "
                 "(scale=\"X2\") widening the standard errors.",),
        also="The first line fits the plain Poisson model, whose note says the counts vary more than Poisson allows. "
             "simplydata also gives t-based p-values and says that quasi-Poisson has no AIC. " + SENTENCE,
    ),
    Entry(
        word="table.explain", option='outcome="counts that vary a lot"',
        data="resistome",
        ours="""
            table = sdata.get_example("resistome")
            table.explain("blaTEM", using=["site"], outcome="counts that vary a lot", time="reads")
        """,
        code={"statsmodels": """
            import numpy as np
            import statsmodels.api as sm
            import pandas as pd
            from statsmodels.discrete.discrete_model import NegativeBinomial
            df = pd.read_csv("resistome.csv")
            # explain("blaTEM", using=["site"], outcome="counts that vary a lot", time="reads")
            X = sm.add_constant(pd.get_dummies(df["site"], drop_first=True, dtype=float))
            nb = NegativeBinomial(df["blaTEM"], X, exposure=df["reads"], loglike_method="nb2")
            first = nb.fit(method="bfgs", maxiter=1000, gtol=1e-10, disp=0)
            alpha = nb.fit(start_params=first.params, method="newton", disp=0).params.iloc[-1]   # (1)
            fit = sm.GLM(df["blaTEM"], X, family=sm.families.NegativeBinomial(alpha=alpha),
                         exposure=df["reads"]).fit()                 # (2)
            {"log rate ratio": fit.params["hospital effluent"], "standard error": fit.bse["hospital effluent"]}
        """},
        compare="result", row="site (hospital effluent)", fields=("log rate ratio", "standard error"),
        tolerance=1e-6,
        choices=("negative binomial (NB2) as R MASS::glm.nb(): theta (1 / alpha) by maximum likelihood, BFGS and then "
                 "Newton's method to the end.",
                 "the GLM with that theta held, whose standard errors are the ones glm.nb reports.",),
        also="simplydata also prints theta, and refuses the fit (pointing to outcome=\"counts\") when the counts do "
             "not vary more than Poisson allows. " + SENTENCE,
    ),
    Entry(
        word="table.explain", option='outcome="ordered groups"',
        data="course_feedback",
        ours="""
            table = sdata.get_example("course_feedback")
            table.explain("would_recommend", using=["programme"], outcome="ordered groups",
                          in_order=["strongly disagree", "disagree", "neutral", "agree", "strongly agree"])
        """,
        code={"statsmodels": """
            import numpy as np
            import pandas as pd
            from statsmodels.miscmodels.ordinal_model import OrderedModel
            df = pd.read_csv("course_feedback.csv")
            # explain("would_recommend", using=["programme"], outcome="ordered groups", in_order=[...])
            order = ["strongly disagree", "disagree", "neutral", "agree", "strongly agree"]
            y = df["would_recommend"].map({v: i for i, v in enumerate(order)}).to_numpy()
            X = pd.get_dummies(df["programme"], drop_first=True, dtype=float).to_numpy()
            model = OrderedModel(y, X, distr="logit")                   # (1)
            first = model.fit(method="bfgs", disp=0, maxiter=5000, gtol=1e-10)
            fit = model.fit(start_params=first.params, method="newton", disp=0)
            {"log odds ratio": np.asarray(fit.params)[0], "standard error": np.asarray(fit.bse)[0]}
        """},
        compare="result", row="programme (chemistry)", fields=("log odds ratio", "standard error"), tolerance=1e-6,
        choices=("the proportional-odds model with a logit link, as R MASS::polr(): no intercept, the cut-points take "
                 "its place; one odds ratio per column for being in a higher group.",),
        also="simplydata also prints the cut-points between the groups on polr's scale. " + SENTENCE,
    ),
    Entry(
        word="table.explain", option='outcome="groups"',
        data="meadow",
        ours="""
            table = sdata.get_example("meadow")
            table.explain("field", using=["clover", "nettle"], outcome="groups")
        """,
        code={"statsmodels": """
            import numpy as np
            import statsmodels.api as sm
            import pandas as pd
            from statsmodels.discrete.discrete_model import MNLogit
            df = pd.read_csv("meadow.csv")
            # explain("field", using=["clover", "nettle"], outcome="groups")
            y = df["field"].map({"North field": 0, "River field": 1, "South field": 2})
            fit = MNLogit(y, sm.add_constant(df[["clover", "nettle"]])).fit(method="newton", disp=0)   # (1)
            {"log odds ratio": np.asarray(fit.params)[2, 0], "standard error": np.asarray(fit.bse)[2, 0]}
        """},
        compare="result", row="nettle", fields=("log odds ratio", "standard error"), tolerance=1e-6,
        choices=("multinomial logistic regression, as R nnet::multinom(): each group against the first in sorted "
                 "order (statsmodels MNLogit).",),
        also="The row compared is \"River field\" against \"North field\"; simplydata prints one block per group. "
             + SENTENCE,
    ),
    Entry(
        word="table.explain", option='outcome="positive numbers"',
        data="toxicity",
        ours="""
            table = sdata.get_example("toxicity")
            table.explain("root_length", using=["concentration", "chemical"], outcome="positive numbers")
        """,
        code={"statsmodels": """
            import statsmodels.api as sm
            import pandas as pd
            df = pd.read_csv("toxicity.csv")
            # explain("root_length", using=["concentration", "chemical"], outcome="positive numbers")
            X = sm.add_constant(df[["concentration"]].assign(B=(df["chemical"] == "B") * 1.0))
            log = sm.families.links.Log()
            fit = sm.GLM(df["root_length"], X, family=sm.families.Gamma(link=log)).fit(scale="X2")   # (1)
            {"log ratio of averages": fit.params.iloc[1], "standard error": fit.bse.iloc[1]}
        """},
        compare="result", row="concentration", fields=("log ratio of averages", "standard error"), tolerance=1e-8,
        choices=("Gamma regression with a log link, as R glm(family = Gamma(link = \"log\")), with the Pearson "
                 "dispersion (scale=\"X2\"), as R summary.glm().",),
        also="simplydata also gives t-based p-values, as R summary(). " + SENTENCE,
    ),
    Entry(
        word="table.explain", option='outcome="shares"',
        data="growth",
        ours="""
            table = sdata.get_example("growth")
            table.add_column("forest_share", "forest / 100")
            table.explain("forest_share", using=["year", "country"], outcome="shares")
        """,
        code={
            "R": """
                # explain("forest_share", using=["year", "country"], outcome="shares")
                # share, year and country: made from sdata.get_example("growth")
                b <- betareg::betareg(share ~ year + country)               # (1)
                list(b = coef(b)[2], se = sqrt(diag(vcov(b)))[2])
            """,
            "Python": """
                {"log odds ratio": b, "standard error": se}
            """,
        },
        r_inputs="""
            import pandas as pd
            df = pd.read_csv("growth.csv")
            share = (df["forest"] / 100).to_numpy(dtype=float)
            year = df["year"].to_numpy(dtype=float)
            country = df["country"].to_numpy(dtype=object)
        """,
        r_packages=("betareg",),
        compare="result", row="year", fields=("log odds ratio", "standard error"), tolerance=1e-6,
        choices=("beta regression with a logit link and one precision for every row, R betareg::betareg()'s "
                 "defaults.",),
        python_note="statsmodels BetaModel gives the same estimates but other standard errors.",
        also="simplydata also prints the precision and the pseudo R squared of betareg. " + SENTENCE,
    ),
    # ------------------------------------------------------------------ the statistics book, chapter 8: the
    # options that had no tested example of their own (using= with several columns: multiple regression)
    Entry(
        word="table.explain", option="using=",
        data="school",
        ours="""
            table = sdata.get_example("school")
            table.explain("marks", using=["hours", "breakfast", "class"])
        """,
        code={"statsmodels": """
            import statsmodels.api as sm
            import pandas as pd
            df = pd.read_csv("school.csv")
            # explain("marks", using=["hours", "breakfast", "class"])
            X = pd.get_dummies(df[["hours", "breakfast", "class"]], drop_first=True, dtype=float)   # (1)
            fit = sm.OLS(df["marks"], sm.add_constant(X)).fit()                                  # (2)
            {"estimate": fit.params["class_green"], "standard error": fit.bse["class_green"],
             "p-value": fit.pvalues["class_green"]}
        """},
        compare="result", row="class (green)", fields=("estimate", "standard error", "p-value"), tolerance=1e-9,
        choices=("each group column is compared with its first group in sorted order (\"no\", \"blue\"), as R's "
                 "treatment contrasts: pandas get_dummies(drop_first=True) makes the same columns.",
                 "a linear model by least squares, as R lm(marks ~ hours + breakfast + class).",),
        python_note="simplydata's standard errors of a least-squares fit are R's method, summary.lm()'s chol2inv() of "
                    "the QR factor, done with NumPy's QR and LAPACK's dpotri (approved by Manish 2026-11-22); "
                    "statsmodels' OLS above gives the same numbers here, to 1e-9.",
        also="simplydata also tests each group column as a whole (an F test), gives R squared, AIC and BIC, and "
             "checks the model (residuals, rows per effect, columns that say the same thing). " + SENTENCE,
    ),
    Entry(
        word="table.explain", option="table_of_tests=",
        data="school",
        ours="""
            table = sdata.get_example("school")
            table.explain("marks", using=["class * breakfast"], table_of_tests="type 2")
            table.explain("marks", using=["class * breakfast"], table_of_tests="type 3")
        """,
        code={"statsmodels": """
            import statsmodels.formula.api as smf
            from statsmodels.stats.anova import anova_lm
            import pandas as pd
            df = pd.read_csv("school.csv").rename(columns={"class": "group"})
            # explain("marks", using=["class * breakfast"], table_of_tests="type 3")
            fit = smf.ols("marks ~ C(group, Sum) * C(breakfast, Sum)", data=df).fit()   # (1)
            a = anova_lm(fit, typ=3)                                                    # (2)
            {"statistic": a["F"].iloc[1], "p-value": a["PR(>F)"].iloc[1]}
        """},
        compare="result", row="class (test, type 3)", fields=("statistic", "p-value"), tolerance=1e-9,
        choices=("type 3 tests need sum-to-zero coding to mean anything, so simplydata sets it for them (as R "
                 "car::Anova(type = 3) after options(contrasts = c(\"contr.sum\", \"contr.poly\"))); type 2, R car's "
                 "default, does not depend on the coding.",
                 "statsmodels anova_lm(typ=1, 2 or 3) on the same least-squares model gives the F tests and sums "
                 "of squares.",),
        python_note="statsmodels has no eta-squared: simplydata takes the partial eta-squared from R "
                    "effectsize::eta_squared(partial = TRUE) and leaves it out, with a note, without R.",
        also="simplydata also prints the model itself above the table, names the type of test, and gives each "
             "column's partial eta-squared. " + SENTENCE,
    ),
    Entry(
        word="table.explain", option="robust_errors=",
        data="school",
        ours="""
            table = sdata.get_example("school")
            table.explain("marks", using=["hours", "breakfast", "class"], robust_errors=True)
            table.explain("marks", using=["hours", "breakfast", "class"], robust_errors="school")
        """,
        code={"statsmodels": """
            import statsmodels.api as sm
            import pandas as pd
            df = pd.read_csv("school.csv")
            # explain("marks", using=["hours", "breakfast", "class"], robust_errors="school")
            X = sm.add_constant(pd.get_dummies(df[["hours", "breakfast", "class"]], drop_first=True, dtype=float))
            fit = sm.OLS(df["marks"], X).fit(cov_type="cluster", use_t=True,
                                             cov_kwds={"groups": pd.factorize(df["school"])[0]})   # (1)
            {"estimate": fit.params["breakfast_yes"], "standard error": fit.bse["breakfast_yes"],
             "p-value": fit.pvalues["breakfast_yes"]}
        """},
        compare="result", row="breakfast (yes)", fields=("estimate", "standard error", "p-value"), tolerance=1e-9,
        choices=("a column gives errors that allow rows of the same group to be alike (cluster-robust, as R "
                 "sandwich::vcovCL(m, cluster = ~school)); robust_errors=True gives HC3 errors instead (statsmodels "
                 "cov_type=\"HC3\", as R sandwich::vcovHC(m, type = \"HC3\")).",),
        python_note="statsmodels' cluster errors use the same small-sample factor as R vcovCL()'s default (HC1 "
                    "with the cluster adjustment). With use_t=True its t-tests use the number of groups - 1 as "
                    "degrees of freedom (11 here), as simplydata's do; R lmtest::coeftest() needs df = 11 for that.",
        also="simplydata also tests each group column as a whole with the robust errors (a Wald F test), keeps the "
             "effects themselves, and warns when there are fewer than about 20 groups. " + SENTENCE,
    ),
    Entry(
        word="table.explain", option="empty_cells=",
        data="school",
        ours="""
            table = sdata.get_example("school")
            table.explain("marks", using=["hours", "sleep"], empty_cells="multiple imputation")
        """,
        code={
            "R": """
                # explain("marks", using=["hours", "sleep"], empty_cells="multiple imputation")
                # q, u: the estimates and their variances from the 20 filled-in tables (statsmodels MICEData)
                p <- mice::pool.scalar(q[, 3], u[, 3], n = 180, k = 3)    # (1)
                list(b = p$qbar, se = sqrt(p$t), df = p$df)
            """,
            "Python": """
                {"estimate": b, "standard error": se, "degrees of freedom": df}
            """,
        },
        r_inputs="""
            import numpy as np
            import pandas as pd
            import statsmodels.api as sm
            import statsmodels.imputation.mice as mice
            from unittest import mock
            df = pd.read_csv("school.csv")
            class StableSort:                         # as simplydata: tied predictions keep their row order,
                def __getattr__(self, name):          # so the same seed fills in the same values on every
                    return getattr(np, name)          # computer (NumPy's default sort is not stable)
                def argsort(self, a, axis=-1):
                    return np.argsort(a, axis=axis, kind="stable")
            q, u = [], []
            with mock.patch.object(mice, "np", StableSort()):
                imputer = mice.MICEData(pd.DataFrame({"v0": df["marks"].astype(float), "v1": df["hours"],
                                                      "v2": df["sleep"]}), k_pmm=5, rng=1)
                imputer.update_all(10)                                      # 10 cycles before the first table
                for _ in range(20):                                         # 20 tables, 3 cycles apart
                    imputer.update_all(3)
                    d = imputer.data
                    fit = sm.OLS(d["v0"], sm.add_constant(d[["v1", "v2"]])).fit()
                    q.append(fit.params.to_numpy())
                    u.append(fit.bse.to_numpy() ** 2)
            q, u = np.array(q), np.array(u)
        """,
        r_packages=("mice",),
        compare="result", row="sleep", fields=("estimate", "standard error", "degrees of freedom"), tolerance=1e-6,
        choices=("Rubin's rules with the Barnard-Rubin degrees of freedom, as R mice::pool(): the estimate is the "
                 "average over the 20 filled-in tables, and its variance adds the spread between the tables to the "
                 "average variance within them.",),
        python_note="statsmodels fills in the empty cells (MICEData, predictive mean matching with 5 donors, as R "
                    "mice()'s default, with its two sorts made stable so that ties come out the same on every "
                    "computer); statsmodels MICE pools with Rubin's rules but without the Barnard-Rubin degrees of "
                    "freedom, so the pooling comes from R mice.",
        also="simplydata also says how many rows had cells filled in and how much of each effect's variance comes "
             "from the filling-in, and leaves out rows whose empty cells are in text columns, with a note. " + SENTENCE,
    ),
    Entry(
        word="table.add_predicted_column", option="for_new_rows=",
        data="school",
        ours="""
            table = sdata.get_example("school")
            table.add_predicted_column("marks", using=["hours", "breakfast"], name="new pupil", interval=95,
                                       for_new_rows=True)
            table.keep_columns(contains="new pupil")
            table.show_first_rows(3)
        """,
        code={"statsmodels": """
            import statsmodels.formula.api as smf
            import pandas as pd
            df = pd.read_csv("school.csv")
            # add_predicted_column("marks", using=["hours", "breakfast"], name="new pupil", interval=95,
            #                      for_new_rows=True)
            fit = smf.ols("marks ~ hours + breakfast", data=df).fit()
            p = fit.get_prediction(df).summary_frame(alpha=0.05)                            # (1)
            out = pd.DataFrame({"new pupil": p["mean"],                                   # for_new_rows=True:
                                "new pupil 95 % prediction low": p["obs_ci_lower"],         # one new row
                                "new pupil 95 % prediction high": p["obs_ci_upper"]})
            out.head(3)
        """},
        compare="table",
        tolerance=1e-9,
        choices=("for_new_rows=True gives the 95 % prediction interval, where one new row like this one would fall "
                 "(statsmodels get_prediction() obs_ci_lower and obs_ci_upper, as R predict(interval = "
                 "\"prediction\")); without it, interval=95 gives the confidence interval of the average.",),
        also="simplydata also says which model it fitted on how many rows, and that the prediction interval is "
             "wider than the confidence interval.",
    ),
    # ------------------------------------------------------------------ the statistics book, chapter 12: the mixed
    # models and GEE of explain() and compare_models() that had no tested example of their own
    Entry(
        word="table.explain", option="grouped_by=",
        data="school",
        ours="""
            table = sdata.get_example("school")
            table.explain("marks", using=["hours"], grouped_by="school")
        """,
        code={
            "R": """
                # explain("marks", using=["hours"], grouped_by="school")
                # marks, hours and school: three columns of sdata.get_example("school")
                m <- lme4::lmer(marks ~ hours + (1 | school))             # (1)
                list(b = lme4::fixef(m)[2], se = sqrt(diag(as.matrix(vcov(m))))[2])
            """,
            "Python": """
                {"estimate": b, "standard error": se}
            """,
        },
        r_inputs=SCHOOL_MARKS,
        r_packages=("lme4",),
        compare="result", row="hours", fields=("estimate", "standard error"), tolerance=1e-6,
        choices=("a random intercept for each school, fitted by REML, as R lme4::lmer()'s default; simplydata fits "
                 "it with statsmodels MixedLM and takes the standard errors from the fixed-effects block, as lme4 "
                 "vcov().",),
        python_note="statsmodels MixedLM(reml=True) finds the same two variances; its own standard errors of the "
                    "effects come from the joint information of effects and variances, so simplydata takes lme4's.",
        also="simplydata also prints the variance between and within the groups, the intraclass correlation, and "
             "Nakagawa's marginal and conditional R squared (R performance). " + SENTENCE,
    ),
    Entry(
        word="table.explain", option="own_slope_for=",
        ours="""
            table = sdata.get_example("sleepstudy", from_r_package="lme4")
            table.explain("Reaction", using=["Days"], grouped_by="Subject", own_slope_for="Days")
        """,
        code={
            "R": """
                # explain("Reaction", using=["Days"], grouped_by="Subject", own_slope_for="Days")
                m <- lme4::lmer(Reaction ~ Days + (1 + Days | Subject),
                                data = lme4::sleepstudy)                  # (1)
                list(b = lme4::fixef(m)[2], se = sqrt(diag(as.matrix(vcov(m))))[2])
            """,
            "Python": """
                {"estimate": b, "standard error": se}
            """,
        },
        r_inputs="pass  # nothing from Python: R reads lme4's sleepstudy itself",
        r_packages=("lme4",),
        ours_r=("lme4", "performance"),
        compare="result", row="Days", fields=("estimate", "standard error"), tolerance=1e-6,
        choices=("each subject gets its own starting level and its own slope for Days, and the two may be "
                 "correlated: (1 + Days | Subject), fitted by REML in R lme4 itself.",),
        python_note="statsmodels MixedLM takes random slopes too (re_formula=), but its optimiser can stop at "
                    "another optimum than lme4's, so simplydata asks lme4.",
        also="simplydata also prints the variance of the starting levels and of the slopes, their correlation, a "
             "note when the fit is singular, and Nakagawa's R squared. " + SENTENCE,
    ),
    Entry(
        word="table.explain", option="grouped_by= a list",
        data="school",
        ours="""
            table = sdata.get_example("school")
            table.explain("marks", using=["hours"], grouped_by=["school", "class"])
        """,
        code={
            "R": """
                # explain("marks", using=["hours"], grouped_by=["school", "class"])
                m <- lme4::lmer(marks ~ hours + (1 | school/class_))       # (1)
                list(b = lme4::fixef(m)[2], se = sqrt(diag(as.matrix(vcov(m))))[2])
            """,
            "Python": """
                {"estimate": b, "standard error": se}
            """,
        },
        r_inputs=SCHOOL_MARKS + """
            class_ = df["class"].to_numpy(dtype=object)  # "class" is a word R keeps for itself
        """,
        r_packages=("lme4",),
        compare="result", row="hours", fields=("estimate", "standard error"), tolerance=1e-6,
        choices=("classes inside schools, (1 | school/class): a class \"red\" of one school is not the class \"red\" "
                 "of another; simplydata fits it with statsmodels MixedLM (a variance component for the classes "
                 "within each school), which reaches lme4's REML optimum.",),
        python_note="statsmodels MixedLM(exog_vc=) fits the same model; the box shows lme4, the model simplydata "
                    "names.",
        also="simplydata also prints the three variances (schools, classes inside them, pupils) and the share of "
             "each. " + SENTENCE,
    ),
    Entry(
        word="table.explain", option='p_value_by="satterthwaite"',
        ours="""
            table = sdata.get_example("ChickWeight", from_r_package="datasets")
            table.explain("weight", using=["Time", "Diet"], grouped_by="Chick", p_value_by="satterthwaite")
        """,
        code={
            "R": """
                # explain("weight", using=["Time", "Diet"], grouped_by="Chick", p_value_by="satterthwaite")
                m <- lmerTest::lmer(weight ~ Time + Diet + (1 | Chick),
                                    data = datasets::ChickWeight)               # (1)
                s <- summary(m)$coefficients
                list(df = s["Diet3", "df"], p = s["Diet3", "Pr(>|t|)"])
            """,
            "Python": """
                {"degrees of freedom": df, "p-value": p}
            """,
        },
        r_inputs="pass  # nothing from Python: R reads datasets' ChickWeight itself",
        r_packages=("lmerTest",),
        ours_r=("lmerTest", "performance"),
        compare="result", row="Diet (3)", fields=("degrees of freedom", "p-value"), tolerance=1e-6,
        choices=("t-tests with Satterthwaite's degrees of freedom, lmerTest's default, instead of Wald z-tests: "
                 "safer when there are few groups.",),
        python_note="statsmodels has no Satterthwaite or Kenward-Roger degrees of freedom for MixedLM, so "
                    "simplydata runs lmerTest.",
        also="simplydata also gives each effect's interval from the same t distribution, and tests a group column "
             "with three or more groups as a whole (lmerTest contest()). " + SENTENCE,
    ),
    Entry(
        word="table.explain", option='grouped_by= with outcome="yes or no"',
        data="school",
        ours="""
            table = sdata.get_example("school")
            table.explain("passed", using=["hours"], outcome="yes or no", grouped_by="school")
        """,
        code={
            "R": """
                # explain("passed", using=["hours"], outcome="yes or no", grouped_by="school")
                m <- lme4::glmer(passed ~ hours + (1 | school), family = binomial)   # (1)
                list(b = lme4::fixef(m)[2], se = sqrt(diag(as.matrix(vcov(m))))[2])
            """,
            "Python": """
                {"log odds ratio": b, "standard error": se}
            """,
        },
        r_inputs="""
            import pandas as pd
            df = pd.read_csv("school.csv")
            passed = (df["passed"] == "yes").to_numpy(dtype=float)
            hours = df["hours"].to_numpy(dtype=float)
            school = df["school"].to_numpy(dtype=object)
        """,
        r_packages=("lme4",),
        ours_r=("lme4", "performance"),
        compare="result", row="hours", fields=("log odds ratio", "standard error"), tolerance=1e-5,
        choices=("a logistic mixed model with the Laplace approximation, R lme4::glmer()'s default; \"yes\" is "
                 "counted as yes.",),
        python_note="statsmodels has only Bayesian approximations for mixed logistic models "
                    "(BinomialBayesMixedGLM), which give other numbers, so simplydata runs lme4.",
        also="simplydata also gives odds ratios with their intervals, the variance between groups on the log-odds "
             "scale and Nakagawa's R squared. " + SENTENCE,
    ),
    Entry(
        word="table.explain", option='grouped_by= with outcome="counts"',
        data="school",
        ours="""
            table = sdata.get_example("school")
            table.explain("days_absent", using=["hours"], outcome="counts", grouped_by="school")
        """,
        code={
            "R": """
                # explain("days_absent", using=["hours"], outcome="counts", grouped_by="school")
                m <- lme4::glmer(days_absent ~ hours + (1 | school), family = poisson)   # (1)
                list(b = lme4::fixef(m)[2], se = sqrt(diag(as.matrix(vcov(m))))[2])
            """,
            "Python": """
                {"log rate ratio": b, "standard error": se}
            """,
        },
        r_inputs="""
            import pandas as pd
            df = pd.read_csv("school.csv")
            days_absent = df["days_absent"].to_numpy(dtype=float)
            hours = df["hours"].to_numpy(dtype=float)
            school = df["school"].to_numpy(dtype=object)
        """,
        r_packages=("lme4",),
        ours_r=("lme4", "performance"),
        compare="result", row="hours", fields=("log rate ratio", "standard error"), tolerance=1e-5,
        choices=("a Poisson mixed model with the Laplace approximation, R lme4::glmer()'s default.",),
        python_note="statsmodels has only Bayesian approximations for mixed Poisson models (PoissonBayesMixedGLM), "
                    "which give other numbers, so simplydata runs lme4.",
        also="simplydata also gives rate ratios with their intervals and the variance between groups on the log "
             "scale, and says when that variance is about 0 (a singular fit). " + SENTENCE,
    ),
    Entry(
        word="table.explain", option="effects=",
        data="school",
        ours="""
            table = sdata.get_example("school")
            table.explain("passed", using=["hours"], outcome="yes or no", grouped_by="school",
                          effects="for the whole population")
        """,
        code={"statsmodels": """
            import statsmodels.api as sm
            import pandas as pd
            df = pd.read_csv("school.csv")
            # explain("passed", using=["hours"], outcome="yes or no", grouped_by="school", effects="for the whole ...")
            fit = sm.GEE((df["passed"] == "yes").astype(float), sm.add_constant(df[["hours"]]), groups=df["school"],
                         family=sm.families.Binomial(),
                         cov_struct=sm.cov_struct.Exchangeable()).fit(maxiter=200, ctol=1e-10, ddof_scale=0)   # (1)
            {"log odds ratio": fit.params["hours"], "standard error": fit.bse["hours"]}
        """},
        compare="result", row="hours", fields=("log odds ratio", "standard error"), tolerance=1e-6,
        choices=("GEE with rows of a school alike (exchangeable working correlation) and robust (sandwich) standard "
                 "errors, as R geepack::geeglm(corstr = \"exchangeable\"); for numbers the scale without a "
                 "degrees-of-freedom correction (ddof_scale=0), as geepack estimates it.",),
        also="simplydata also prints the working correlation, warns when there are fewer than about 20 groups for "
             "the robust errors, and says the effects are for the whole population. " + SENTENCE,
    ),
    Entry(
        word="table.explain", option='within_groups="in time order"',
        data="clinic",
        ours="""
            table = sdata.get_example("clinic")
            table.gather_into_rows(["pain_week_0", "pain_week_4", "pain_week_8"], names_to="week", values_to="pain")
            table.sort_by("patient", "week")
            table.explain("pain", using=["week"], grouped_by="patient", effects="for the whole population",
                          within_groups="in time order")
        """,
        code={
            "R": """
                # explain("pain", using=["week"], grouped_by="patient", ..., within_groups="in time order")
                # pain, week and patient: one row per patient and week, the weeks of a patient in time order
                m <- geepack::geeglm(pain ~ week, id = factor(patient, levels = unique(patient)),
                                     family = stats::gaussian, corstr = "ar1")   # (1)
                list(b = unname(coef(m)[3]), se = unname(sqrt(diag(vcov(m)))[3]))
            """,
            "Python": """
                {"estimate": b, "standard error": se}
            """,
        },
        r_inputs="""
            import pandas as pd
            df = pd.read_csv("clinic.csv").melt(id_vars="patient", var_name="week", value_name="pain",
                                                value_vars=["pain_week_0", "pain_week_4", "pain_week_8"])
            df = df.sort_values(["patient", "week"], kind="stable").dropna(subset=["pain"])
            pain = df["pain"].to_numpy(dtype=float)
            week = df["week"].to_numpy(dtype=object)
            patient = df["patient"].to_numpy(dtype=object)
        """,
        r_packages=("geepack",),
        compare="result", row="week (pain_week_8)", fields=("estimate", "standard error"), tolerance=1e-6,
        choices=("an AR-1 working correlation: rows one step apart in a group correlate by one value, two steps "
                 "apart by its square, in table order (R geepack::geeglm(corstr = \"ar1\"), run in R itself, "
                 "because statsmodels' estimator of it differs from geepack's).",),
        python_note="statsmodels GEE has an Autoregressive working correlation, but it estimates it in another way "
                    "than geepack, so simplydata runs geepack.",
        also="simplydata also prints the working correlation of neighbouring rows and says the effects are for the "
             "whole population. " + SENTENCE,
    ),
    Entry(
        word="table.compare_models", option="grouped_by=",
        data="school",
        ours="""
            table = sdata.get_example("school")
            tests = table.compare_models("marks", using=["hours"], against=["hours", "breakfast"], grouped_by="school")
            tests.keep_rows_where("statistic name", is_equal_to="chi-square")
        """,
        code={
            "R": """
                # compare_models("marks", using=["hours"], against=["hours", "breakfast"], grouped_by="school")
                m0 <- lme4::lmer(marks ~ hours + (1 | school))
                m1 <- lme4::lmer(marks ~ hours + breakfast + (1 | school))
                a <- anova(m0, m1)                                         # (1)
                list(chisq = a$Chisq[2], df = a$Df[2], p = a[["Pr(>Chisq)"]][2])
            """,
            "Python": """
                {"statistic": chisq, "degrees of freedom": df, "p-value": p}
            """,
        },
        r_inputs=SCHOOL_MARKS + """
            breakfast = df["breakfast"].to_numpy(dtype=object)
        """,
        r_packages=("lme4",),
        compare="result", fields=("statistic", "degrees of freedom", "p-value"), tolerance=1e-5,
        choices=("both mixed models are fitted again by maximum likelihood before the likelihood-ratio test, as R "
                 "anova() refits lme4 models (REML likelihoods of models with different effects cannot be "
                 "compared).",),
        python_note="statsmodels MixedLM(reml=False) gives the same maximum-likelihood fits; simplydata uses it, and "
                    "the box shows lme4's anova(), which reviewers know.",
        also="simplydata also prints the AIC and BIC of both maximum-likelihood fits and names the refit.",
    ),
]
