"""The reliability study for book gaps, batch D (design BOOK_GAPS_DESIGN_2026-12-17): one case or more on real data, or
a closed-form answer, for each new option and word. Each case runs the word and compares it with the parent package
called another way (the published formula worked out in NumPy and SciPy, statsmodels fits of the chosen model, SciPy
quad, itertools), with R, and with a published exact value where there is one, never with simplydata's own code path.

The data: Anderson's irises (iris, the setosa flowers, MVN's own example), Holzinger & Swineford's ability tests (R
lavaan), the Swiss fertility data of 1888 (swiss) and the births of Hosmer & Lemeshow (MASS birthwt, Venables &
Ripley's stepAIC example); closed forms for the power set and the lengths of curves. The last three cases are the
statistics book's own examples, self-contained: the real Holzinger & Swineford scores read from R lavaan, swiss read
from R's datasets, and the power set of three toppings.

cases.py loads this file and calls add_to(), which adds the cases below to its own CASES.
"""

from __future__ import annotations

HS = "Holzinger & Swineford 1939 (lavaan)"
SETOSA = """
    import numpy as np
    flowers = data[data["Species"] == "setosa"]
    x = flowers[["Sepal.Length", "Sepal.Width", "Petal.Length", "Petal.Width"]].to_numpy(dtype=float)
    n, p = x.shape
    c = x - x.mean(axis=0)
    S = c.T @ c / n                                   # the spread with n in the divisor, as Henze-Zirkler and Mardia
    D = c @ np.linalg.inv(S) @ c.T                    # Mahalanobis products of every pair of rows
"""
SETOSA_OURS = """
    flowers = sdata.table(data)
    flowers.keep_rows_where("Species", is_equal_to="setosa")
"""
SETOSA_R = """
    d <- data.frame(Sepal.Length, Sepal.Width, Petal.Length, Petal.Width)[Species == "setosa", ]
"""
SWISS = '["Agriculture", "Examination", "Education", "Catholic", "Infant.Mortality"]'
SWISS_SEARCH = """
    import numpy as np
    import statsmodels.api as sm
    def fit(columns):
        return sm.OLS(data["Fertility"], sm.add_constant(data[columns].astype(float))).fit()
    def extract_aic(f):  # R extractAIC() of a straight-line model: n log(RSS / n) + 2 k
        return f.nobs * np.log(f.ssr / f.nobs) + 2 * len(f.params)
    every = ["Agriculture", "Examination", "Education", "Catholic", "Infant.Mortality"]
    kept, start = list(every), extract_aic(fit(every))
    now = start
    while True:  # the search itself, both ways: take out each kept column, put back each one taken out
        tries = {("out", c): extract_aic(fit([k for k in kept if k != c])) for c in kept}
        tries.update({("back", c): extract_aic(fit([k for k in every if k in kept or k == c]))
                      for c in every if c not in kept})
        best = min(tries, key=tries.get)
        if tries[best] >= now:
            break
        now = tries[best]
        kept = [k for k in kept if k != best[1]] if best[0] == "out" else [k for k in every if k in kept or k == best[1]]
    final = fit(kept)
"""
BIRTHS = ["age", "lwt", "race", "smoke", "ptl", "ht", "ui", "ftv"]


def _join(*parts: str) -> str:
    import textwrap

    return "\n".join(textwrap.dedent(p).strip("\n") for p in parts) + "\n"


def _cases(Case):
    return [
        # ---------------------------------------------------------------- F21: several columns bell-shaped together
        Case("table.compare_shape_to", "Anderson's irises: the four measures of the 50 setosa flowers together, "
             "Henze-Zirkler (MVN's own example)", "iris", "real data", option="a list of columns",
             ours=_join(SETOSA_OURS, """
                 r = flowers.compare_shape_to(["Sepal.Length", "Sepal.Width", "Petal.Length", "Petal.Width"], "normal")
                 assert r.count_rows() == 1
                 {"HZ": r.get_cell_at(row=0, column="statistic"), "p-value": r.get_cell_at(row=0, column="p-value")}
             """), ours_r=("MVN",),
             parent=_join(SETOSA, """
                 from scipy import stats
                 Dj = np.diag(D)
                 Djk = Dj[:, None] + Dj[None, :] - 2 * D      # squared distances between the rows
                 b = n ** (1 / (p + 4)) * ((2 * p + 1) / 4) ** (1 / (p + 4)) / np.sqrt(2)
                 hz = n * (np.exp(-b ** 2 / 2 * Djk).sum() / n ** 2
                           - 2 * (1 + b ** 2) ** (-p / 2) * np.exp(-b ** 2 / (2 * (1 + b ** 2)) * Dj).sum() / n
                           + (1 + 2 * b ** 2) ** (-p / 2))
                 a = 1 + 2 * b ** 2
                 wb = (1 + b ** 2) * (1 + 3 * b ** 2)
                 mu = 1 - a ** (-p / 2) * (1 + p * b ** 2 / a + p * (p + 2) * b ** 4 / (2 * a ** 2))
                 si2 = (2 * (1 + 4 * b ** 2) ** (-p / 2) + 2 * a ** (-p) * (1 + 2 * p * b ** 4 / a ** 2
                        + 3 * p * (p + 2) * b ** 8 / (4 * a ** 4)) - 4 * wb ** (-p / 2) * (1 + 3 * p * b ** 4 / (2 * wb)
                        + p * (p + 2) * b ** 8 / (2 * wb ** 2)))
                 pmu = np.log(np.sqrt(mu ** 4 / (si2 + mu ** 2)))
                 psi = np.sqrt(np.log((si2 + mu ** 2) / mu ** 2))
                 {"HZ": hz, "p-value": stats.lognorm.sf(hz, psi, scale=np.exp(pmu))}
             """), parent_label="Henze & Zirkler's (1990) statistic and its lognormal p-value, worked out in NumPy and "
                                "SciPy", parent_tolerance=1e-10,
             r=_join(SETOSA_R, """
                 a <- MVN::mvn(d, mvn_test = "hz", tidy = FALSE, descriptives = FALSE)$multivariate_normality
                 list(HZ = a$Statistic, `p-value` = a$p.value)
             """), r_packages=("MVN",), r_tolerance=1e-10,
             note="R runs MVN::mvn(mvn_test = \"hz\") itself, the dispatcher simplydata does not use (it calls "
                  "MVN::hz() directly because mvn()'s default tidy = TRUE rounds to 3 digits); the parent check works "
                  "the statistic out from Henze & Zirkler's formula. HZ = 0.949, p = 0.04995, just under 0.05: the four "
                  "measures together are just at the edge of a bell shape."),
        Case("table.compare_shape_to", "Anderson's irises: Mardia's skewness and kurtosis of the 50 setosa flowers",
             "iris", "real data", option="a list of columns",
             ours=_join(SETOSA_OURS, """
                 r = flowers.compare_shape_to(["Sepal.Length", "Sepal.Width", "Petal.Length", "Petal.Width"], "normal",
                                              test_method="mardia")
                 assert r.count_rows() == 2
                 {"skewness": r.get_cell_at(row=0, column="statistic"), "p of skewness": r.get_cell_at(row=0, column="p-value"),
                  "kurtosis": r.get_cell_at(row=1, column="statistic"), "p of kurtosis": r.get_cell_at(row=1, column="p-value")}
             """), ours_r=("MVN",),
             parent=_join(SETOSA, """
                 from scipy import stats
                 skew = n * (D ** 3).sum() / n ** 2 / 6       # 50 rows: no small-sample form (that is below 20)
                 kurt = ((np.diag(D) ** 2).sum() / n - p * (p + 2)) * np.sqrt(n / (8 * p * (p + 2)))
                 {"skewness": skew, "p of skewness": stats.chi2.sf(skew, p * (p + 1) * (p + 2) / 6),
                  "kurtosis": kurt, "p of kurtosis": 2 * stats.norm.sf(abs(kurt))}
             """), parent_label="Mardia's (1970) skewness and kurtosis, worked out in NumPy and SciPy",
             parent_tolerance=1e-10,
             r=_join(SETOSA_R, """
                 a <- MVN::mvn(d, mvn_test = "mardia", tidy = FALSE, descriptives = FALSE)$multivariate_normality
                 list(skewness = a$Statistic[1], `p of skewness` = a$p.value[1], kurtosis = a$Statistic[2],
                      `p of kurtosis` = a$p.value[2])
             """), r_packages=("MVN",), r_tolerance=1e-10,
             note="Skewness 25.66 (p = 0.18) and kurtosis 1.29 (p = 0.20): by Mardia's tests there is no clear sign that "
                  "the setosa measures are not bell-shaped together, while Henze-Zirkler's p is just under 0.05, so "
                  "the tests look at different things."),
        Case("table.compare_shape_to", "Holzinger & Swineford's ability tests: the three visual tests (x1-x3) of 301 "
             "pupils together, Henze-Zirkler and Royston", HS, "real data", option="a list of columns",
             ours="""
                 t = sdata.table(data)
                 hz = t.compare_shape_to(["x1", "x2", "x3"], "normal")
                 royston = t.compare_shape_to(["x1", "x2", "x3"], "normal", test_method="royston")
                 {"HZ": hz.get_cell_at(row=0, column="statistic"), "p of HZ": hz.get_cell_at(row=0, column="p-value"),
                  "H": royston.get_cell_at(row=0, column="statistic"),
                  "p of H": royston.get_cell_at(row=0, column="p-value")}
             """, ours_r=("MVN",),
             r="""
                 d <- data.frame(x1, x2, x3)
                 a <- MVN::mvn(d, mvn_test = "hz", tidy = FALSE, descriptives = FALSE)$multivariate_normality
                 b <- MVN::mvn(d, mvn_test = "royston", tidy = FALSE, descriptives = FALSE)$multivariate_normality
                 list(HZ = a$Statistic, `p of HZ` = a$p.value, H = b$Statistic, `p of H` = b$p.value)
             """, r_packages=("MVN",), r_tolerance=1e-10,
             note="Royston's test joins the Shapiro-Wilk (or, for a column with kurtosis above 3, Shapiro-Francia) "
                  "test of each column; no Python package has it, so R is the only reference."),
        # ---------------------------------------------------------------- F22: stepwise selection by AIC
        Case("table.find_columns_that_predict", "step by step: which social measures predict fertility (1888), from "
             "all five by AIC", "swiss", "real data", option='test_method="step by step"',
             ours=f"""
                 r = sdata.table(data).find_columns_that_predict("Fertility", using={SWISS}, test_method="step by step")
                 steps = r.make_copy()
                 steps.keep_rows_where("step", is_not_equal_to="model left")
                 final = r.make_copy()
                 final.keep_rows_where("step", is_equal_to="model left")
                 assert steps.count_rows() == 2 and final.count_rows() == 6
                 terms = [final.get_cell_at(row=i, column="term") for i in range(1, 6)]
                 assert terms == {SWISS}
                 {{"AIC at the start": steps.get_cell_at(row=0, column="AIC"),
                  "AIC at the end": steps.get_cell_at(row=1, column="AIC"),
                  "Education": final.get_cell_at(row=3, column="estimate"),
                  "Infant.Mortality": final.get_cell_at(row=5, column="estimate"),
                  "columns kept": sum(bool(final.get_cell_at(row=i, column="kept")) for i in range(1, 6)),
                  **{{f"{{c}} kept": float(bool(final.get_cell_at(row=i, column="kept")))
                     for i, c in enumerate(terms, 1)}}}}
             """,
             parent=_join(SWISS_SEARCH, """
                 {"AIC at the start": start, "AIC at the end": now,
                  "Education": final.params["Education"], "Infant.Mortality": final.params["Infant.Mortality"],
                  "columns kept": len(kept), **{f"{c} kept": float(c in kept) for c in every}}
             """), parent_label="the search worked out with statsmodels OLS fits and R's extractAIC formula, both "
                                "ways at each step", parent_tolerance=1e-10,
             r="""
                 m <- lm(Fertility ~ Agriculture + Examination + Education + Catholic + Infant.Mortality)
                 s <- MASS::stepAIC(m, direction = "both", trace = FALSE)
                 kept <- attr(terms(s), "term.labels")
                 list(`AIC at the start` = s$anova$AIC[1], `AIC at the end` = s$anova$AIC[nrow(s$anova)],
                      Education = coef(s)[["Education"]], Infant.Mortality = coef(s)[["Infant.Mortality"]],
                      `columns kept` = length(kept), `Agriculture kept` = as.numeric("Agriculture" %in% kept),
                      `Examination kept` = as.numeric("Examination" %in% kept),
                      `Education kept` = as.numeric("Education" %in% kept),
                      `Catholic kept` = as.numeric("Catholic" %in% kept),
                      `Infant.Mortality kept` = as.numeric("Infant.Mortality" %in% kept))
             """, r_packages=("MASS",), r_tolerance=1e-10,
             note="The search takes out Examination (AIC 190.69 to 189.86) and then stops. R's reference is MASS's "
                  "stepAIC(), not the stats::step() simplydata runs; the parent check runs the search itself with "
                  "statsmodels fits (each column out, each one taken out back in, the lowest AIC each step) and "
                  "compares the kept cell of every column."),
        Case("table.find_columns_that_predict", "step by step: low birth weight from eight columns, logistic (Venables "
             "& Ripley's stepAIC example)", "birthwt", "real data", option='test_method="step by step"',
             ours=f"""
                 births = data.assign(race=data["race"].map({{1: "white", 2: "black", 3: "other"}}))
                 r = sdata.table(births).find_columns_that_predict("low", using={BIRTHS}, outcome="yes or no",
                                                                   test_method="step by step")
                 steps = r.make_copy()
                 steps.keep_rows_where("step", is_not_equal_to="model left")
                 final = r.make_copy()
                 final.keep_rows_where("step", is_equal_to="model left")
                 # the rows of the final model in the order of the columns: (intercept), age, lwt, race (other),
                 # race (white), smoke, ptl, ht, ui, ftv
                 assert final.count_rows() == 10 and final.get_cell_at(row=7, column="term") == "ht"
                 {{"AIC at the end": steps.get_cell_at(row=steps.count_rows() - 1, column="AIC"),
                  "lwt": final.get_cell_at(row=2, column="estimate"), "smoke": final.get_cell_at(row=5, column="estimate"),
                  "ht": final.get_cell_at(row=7, column="estimate"), "steps": steps.count_rows() - 1}}
             """,
             parent="""
                 import statsmodels.api as sm
                 import statsmodels.formula.api as smf
                 births = data.assign(race=data["race"].map({1: "white", 2: "black", 3: "other"}))
                 final = smf.glm("low ~ lwt + race + smoke + ptl + ht + ui", births, family=sm.families.Binomial()).fit()
                 {"AIC at the end": final.aic, "lwt": final.params["lwt"], "smoke": final.params["smoke"],
                  "ht": final.params["ht"], "steps": 2}
             """, parent_label="statsmodels GLM (binomial) of the final model", parent_tolerance=1e-8,
             r="""
                 race <- factor(c("white", "black", "other")[race], levels = c("black", "other", "white"))
                 m <- glm(low ~ age + lwt + race + smoke + ptl + ht + ui + ftv, family = binomial)
                 s <- MASS::stepAIC(m, direction = "both", trace = FALSE)
                 list(`AIC at the end` = AIC(s), lwt = coef(s)[["lwt"]], smoke = coef(s)[["smoke"]], ht = coef(s)[["ht"]],
                      steps = nrow(s$anova) - 1)
             """, r_packages=("MASS",), r_tolerance=1e-8,
             note="Venables & Ripley (2002, section 7.1) run stepAIC on this model: ftv and age go, and the final model "
                  "is low ~ lwt + race + smoke + ptl + ht + ui. The race groups are in sorted order (black first), as "
                  "simplydata sorts text groups."),
        # ---------------------------------------------------------------- S4: the power set
        Case("sdata.list_ways_to_choose", "the power set of 5 things: 32 ways, of every size from none to all, in "
             "SymPy's order", "closed form (no data)", "published", option='how_many="all sizes"',
             ours="""
                 ways = sdata.list_ways_to_choose("all sizes", out_of=["a", "b", "c", "d", "e"])
                 rows = [tuple(v for v in row.values() if isinstance(v, str)) for row in ways.as_list()]
                 {"ways": len(rows), "ways of size 2": sum(len(w) == 2 for w in rows),
                  "ways of size 4": sum(len(w) == 4 for w in rows), "the same ways as itertools, in order":
                  float(rows == [w for k in range(6) for w in __import__("itertools").combinations("abcde", k)])}
             """,
             published={"ways": (32, 0, "2**5"), "ways of size 2": (10, 0, "5 choose 2"),
                        "ways of size 4": (5, 0, "5 choose 4")},
             parent="""
                 import itertools
                 import sympy as sp
                 ways = [tuple(w) for k in range(6) for w in sp.subsets(list("abcde"), k)]
                 {"ways": len(sp.FiniteSet(*"abcde").powerset()), "ways of size 2": sum(len(w) == 2 for w in ways),
                  "ways of size 4": sum(len(w) == 4 for w in ways),
                  "the same ways as itertools, in order": float(ways == [w for k in range(6)
                                                                       for w in itertools.combinations("abcde", k)])}
             """, parent_label="SymPy FiniteSet.powerset() and subsets, against Python itertools.combinations",
             parent_tolerance=0,
             r="""
                 list(ways = sum(choose(5, 0:5)), `ways of size 2` = ncol(combn(5, 2)), `ways of size 4` = ncol(combn(5, 4)))
             """, r_tolerance=0,
             note="Within each size the ways come in the order of itertools.combinations (SymPy subsets), the "
                  "smallest size first."),
        Case("sdata.count_ways_to_choose", "the power set of 20 and of 64 things: 2**20 and 2**64 ways, exactly",
             "closed form (no data)", "published", option='how_many="all sizes"',
             ours="""
                 {"2**20": sdata.count_ways_to_choose("all sizes", out_of=20),
                  "2**64": sdata.count_ways_to_choose("all sizes", out_of=64)}
             """,
             published={"2**20": (1048576, 0, "2**20"), "2**64": (18446744073709551616, 0, "2**64")},
             r="""
                 list(`2**20` = 2^20)
             """, r_tolerance=0,
             note="2**64 is beyond R's exact doubles (2**53), so R checks only 2**20; Python's exact integer is the "
                  "published value."),
        # ---------------------------------------------------------------- S7: the length of a curve
        Case("f.find_length_of_curve", "the parabola y = x**2 from 0 to 1: (2 sqrt(5) + asinh(2)) / 4",
             "closed form (no data)", "published",
             ours="""
                 {"length": sdata.formula("x**2").find_length_of_curve(between=[0, 1])}
             """,
             published={"length": (1.4789428575445974, 1e-15, "(2 sqrt(5) + asinh(2)) / 4, the arc length of a "
                                   "parabola worked out by hand")},
             parent="""
                 import numpy as np
                 from scipy import integrate
                 {"length": integrate.quad(lambda x: np.sqrt(1 + (2 * x) ** 2), 0, 1, epsabs=1e-14, epsrel=1e-14)[0]}
             """, parent_label="SciPy quad of the length element sqrt(1 + (2x)**2)", parent_tolerance=1e-12,
             r="""
                 list(length = pracma::arclength(function(t) c(t, t^2), 0, 1, tol = 1e-12)$length)
             """, r_packages=("pracma",), r_tolerance=1e-8,
             note="pracma's arclength() adds up chords with Richardson extrapolation (its default tol = 1e-5 gives "
                  "only 7 digits, so the check asks for 1e-12)."),
        Case("f.find_length_of_curve", "the semicubical parabola y = x**(3/2) from 0 to 1: (13 sqrt(13) - 8) / 27, "
             "and the exponential curve from 0 to 1", "closed form (no data)", "published",
             ours="""
                 {"x**(3/2)": sdata.formula("x**(3/2)").find_length_of_curve(between=[0, 1]),
                  "exp(x)": sdata.formula("exp(x)").find_length_of_curve(between=[0, 1])}
             """,
             published={"x**(3/2)": (1.4397098733715496, 1e-15, "(13 sqrt(13) - 8) / 27, Neile's parabola (1657)")},
             parent="""
                 import numpy as np
                 from scipy import integrate
                 {"x**(3/2)": integrate.quad(lambda x: np.sqrt(1 + 9 * x / 4), 0, 1, epsabs=1e-14, epsrel=1e-14)[0],
                  "exp(x)": integrate.quad(lambda x: np.sqrt(1 + np.exp(2 * x)), 0, 1, epsabs=1e-14, epsrel=1e-14)[0]}
             """, parent_label="SciPy quad of each length element", parent_tolerance=1e-12,
             r="""
                 list(`x**(3/2)` = pracma::arclength(function(t) c(t, t^(3/2)), 0, 1, tol = 1e-12)$length,
                      `exp(x)` = pracma::arclength(function(t) c(t, exp(t)), 0, 1, tol = 1e-12)$length)
             """, r_packages=("pracma",), r_tolerance=1e-8,
             note="SymPy finds both lengths exactly (for exp(x) with logs and square roots)."),
        # ---------------------------------------------------------------- the statistics book's own examples of
        # batch D, self-contained (each reads its table itself, or needs none)
        Case("table.compare_shape_to", "HolzingerSwineford1939, as the book reads it from R: Mardia's skewness and "
             "kurtosis of the three visual tests (x1-x3) of 301 pupils together", HS, "real data",
             option="a list of columns",
             ours="""
                 table = sdata.get_example("HolzingerSwineford1939", from_r_package="lavaan")
                 shape = table.compare_shape_to(["x1", "x2", "x3"], "normal", test_method="mardia")
                 {"skewness": shape.get_cell_at(row=0, column="statistic"),
                  "p of skewness": shape.get_cell_at(row=0, column="p-value"),
                  "kurtosis": shape.get_cell_at(row=1, column="statistic"),
                  "p of kurtosis": shape.get_cell_at(row=1, column="p-value")}
             """, ours_r=("MVN", "lavaan"),
             parent="""
                 import numpy as np
                 from scipy import stats
                 x = data[["x1", "x2", "x3"]].to_numpy(dtype=float)
                 n, p = x.shape
                 c = x - x.mean(axis=0)
                 D = c @ np.linalg.inv(c.T @ c / n) @ c.T      # Mahalanobis products, the spread with n in the divisor
                 skew = n * (D ** 3).sum() / n ** 2 / 6       # 301 rows: no small-sample form (that is below 20)
                 kurt = ((np.diag(D) ** 2).sum() / n - p * (p + 2)) * np.sqrt(n / (8 * p * (p + 2)))
                 {"skewness": skew, "p of skewness": stats.chi2.sf(skew, p * (p + 1) * (p + 2) / 6),
                  "kurtosis": kurt, "p of kurtosis": 2 * stats.norm.sf(abs(kurt))}
             """, parent_label="Mardia's (1970) skewness and kurtosis, worked out in NumPy and SciPy",
             parent_tolerance=1e-10,
             r="""
                 a <- MVN::mvn(data.frame(x1, x2, x3), mvn_test = "mardia", tidy = FALSE,
                               descriptives = FALSE)$multivariate_normality
                 list(skewness = a$Statistic[1], `p of skewness` = a$p.value[1], kurtosis = a$Statistic[2],
                      `p of kurtosis` = a$p.value[2])
             """, r_packages=("MVN",), r_tolerance=1e-10,
             note="The book's example (chapter 17), with the table read from R lavaan by "
                  "sdata.get_example(from_r_package=). The real scores are lopsided together (skewness p < 0.0001), "
                  "though their joint kurtosis gives no clear sign of a departure."),
        Case("table.find_columns_that_predict", "swiss, as the book reads it from R: which social measures predict "
             "fertility (1888), step by step from all five by AIC", "swiss", "real data",
             option='test_method="step by step"',
             ours=f"""
                 table = sdata.get_example("swiss", from_r_package="datasets")
                 chosen = table.find_columns_that_predict("Fertility", using={SWISS}, test_method="step by step")
                 chosen.show()
                 {{"AIC at the start": chosen.get_cell_at(row=0, column="AIC"),
                  "AIC at the end": chosen.get_cell_at(row=1, column="AIC"),
                  "Education": chosen.get_cell_at(row=5, column="estimate"),
                  "Infant.Mortality": chosen.get_cell_at(row=7, column="estimate")}}
             """, ours_r=(),
             parent=_join(SWISS_SEARCH, """
                 {"AIC at the start": start, "AIC at the end": now,
                  "Education": final.params["Education"], "Infant.Mortality": final.params["Infant.Mortality"]}
             """), parent_label="the search worked out with statsmodels OLS fits and R's extractAIC formula, both "
                                "ways at each step", parent_tolerance=1e-10,
             r="""
                 m <- lm(Fertility ~ Agriculture + Examination + Education + Catholic + Infant.Mortality)
                 s <- MASS::stepAIC(m, direction = "both", trace = FALSE)
                 list(`AIC at the start` = s$anova$AIC[1], `AIC at the end` = s$anova$AIC[nrow(s$anova)],
                      Education = coef(s)[["Education"]], Infant.Mortality = coef(s)[["Infant.Mortality"]])
             """, r_packages=("MASS",), r_tolerance=1e-10,
             note="The book's example (chapter 9), with the table read from R's datasets package by "
                  "sdata.get_example(from_r_package=); the rows of the result are read by position (0 the start, 1 "
                  "the step, 2 to 7 the final model)."),
        Case("sdata.list_ways_to_choose", "toppings: every choice of none, some or all of 3 toppings (8 ways), and "
             "the count for 10 toppings (1024)", "closed form (no data)", "closed form", option='how_many="all sizes"',
             ours="""
                 toppings = sdata.list_ways_to_choose("all sizes", out_of=["cheese", "ham", "olives"])
                 toppings.show()
                 ten = sdata.count_ways_to_choose("all sizes", out_of=10)
                 {"ways for 3": toppings.count_rows(), "ways for 10": ten}
             """,
             published={"ways for 3": (8, 0, "2**3, worked out by hand"),
                        "ways for 10": (1024, 0, "2**10, worked out by hand")},
             parent="""
                 import sympy as sp
                 {"ways for 3": len(sp.FiniteSet("cheese", "ham", "olives").powerset()),
                  "ways for 10": len(sp.FiniteSet(*range(10)).powerset())}
             """, parent_label="SymPy FiniteSet.powerset()", parent_tolerance=0,
             r="""
                 list(`ways for 3` = sum(choose(3, 0:3)), `ways for 10` = sum(choose(10, 0:10)))
             """, r_tolerance=0,
             note="The book's example (chapter 2). The parent counts the sets SymPy's powerset() builds, and R adds up "
                  "the ways of each size, so neither uses 2**n."),
    ]


def add_to(namespace) -> None:
    """Add the book-gaps batch D cases to cases.py (every dataset is already in the study)."""
    namespace["CASES"].extend(_cases(namespace["Case"]))
