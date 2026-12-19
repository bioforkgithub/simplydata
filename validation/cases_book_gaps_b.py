"""The reliability study for book gaps, batch B (design BOOK_GAPS_DESIGN_2026-12-17): one case on real data for each new
option and word. Each case runs the word and compares it with the parent package called directly (statsmodels, SciPy,
SymPy, matplotlib-venn, or the published formula worked out in NumPy), with R, or with a published exact value,
never with simplydata's own code path.

The data: Snee's hair and eye colours (HairEyeColor) and the Berkeley admissions (UCBAdmissions), Student's sleep
data, mtcars, Lake Huron's levels and Nottingham's temperatures (all R datasets), the rats' body weights of R nlme
(BodyWeight), and the exact conversion factors of NIST Special Publication 811 (no data).

cases.py loads this file and calls add_to(), which adds the cases below to its own CASES.
"""

from __future__ import annotations

NIST_811 = ("Thompson, A. & Taylor, B. N. (2008). Guide for the Use of the International System of Units (SI). NIST "
            "Special Publication 811, appendix B.8 (exact factors)")


def _join(*parts: str) -> str:
    import textwrap

    return "\n".join(textwrap.dedent(p).strip("\n") for p in parts) + "\n"


LOGLINEAR_PARENT = """
    import pandas as pd
    import statsmodels.api as sm
    import statsmodels.formula.api as smf
    cells = data.value_counts().rename("n").reset_index()
    full = pd.MultiIndex.from_product([sorted(set(data[c])) for c in data.columns], names=list(data.columns))
    cells = cells.set_index(list(data.columns)).reindex(full, fill_value=0).reset_index()
    def deviance(formula):
        return smf.glm("n ~ " + formula, data=cells, family=sm.families.Poisson()).fit().deviance
"""


def _cases(Case):
    return [
        # ---------------------------------------------------------------- F8: the loglinear analysis
        Case("table.compare_counts_of", "HairEyeColor: hair colour, eye colour and sex of 592 students (Snee 1974), "
             "the three-way and each two-way interaction", "HairEyeColor", "real data",
             option="for_each_group_in= with a list of columns",
             ours="""
                 r = sdata.table(data).compare_counts_of("hair", for_each_group_in=["eye", "sex"])
                 # rows 0-1 the joint tests, row 2 step 1 (the three-way term), rows 3-5 step 2 (each two-way term)
                 assert [r.get_cell_at(row=i, column="term") for i in (2, 3, 4, 5)] == \
                     ["hair:eye:sex", "hair:eye", "hair:sex", "eye:sex"]
                 assert r.get_cell_at(row=3, column="step") == "step 2"
                 {"hair:eye:sex": r.get_cell_at(row=2, column="statistic"),
                  "hair:eye": r.get_cell_at(row=3, column="statistic"),
                  "hair:sex": r.get_cell_at(row=4, column="statistic"),
                  "eye:sex": r.get_cell_at(row=5, column="statistic"),
                  "p of hair:eye:sex": r.get_cell_at(row=2, column="p-value"),
                  "p of eye:sex": r.get_cell_at(row=5, column="p-value")}
             """, ours_r=("MASS",),
             parent=_join(LOGLINEAR_PARENT, """
                 from scipy import stats
                 two = deviance("(hair + eye + sex)**2")
                 three = deviance("hair * eye * sex")
                 {"hair:eye:sex": two - three, "hair:eye": deviance("(hair + eye + sex)**2 - hair:eye") - two,
                  "hair:sex": deviance("(hair + eye + sex)**2 - hair:sex") - two,
                  "eye:sex": deviance("(hair + eye + sex)**2 - eye:sex") - two,
                  "p of hair:eye:sex": stats.chi2.sf(two - three, 9),
                  "p of eye:sex": stats.chi2.sf(deviance("(hair + eye + sex)**2 - eye:sex") - two, 3)}
             """), parent_label="statsmodels GLM (Poisson): differences of the deviances of nested models",
             parent_tolerance=1e-6,
             r="""
                 t <- xtabs(~ hair + eye + sex)
                 fit <- function(f) MASS::loglm(f, data = t, eps = 1e-10, iter = 1000)
                 two <- fit(~ (hair + eye + sex)^2)
                 step <- function(f) anova(fit(f), two)[2, ]
                 three <- anova(two, fit(~ hair * eye * sex))[2, ]
                 es <- step(~ (hair + eye + sex)^2 - eye:sex)
                 list(`hair:eye:sex` = three[["Delta(Dev)"]], `hair:eye` = step(~ (hair + eye + sex)^2 - hair:eye)[["Delta(Dev)"]],
                      `hair:sex` = step(~ (hair + eye + sex)^2 - hair:sex)[["Delta(Dev)"]], `eye:sex` = es[["Delta(Dev)"]],
                      `p of hair:eye:sex` = three[["P(> Delta(Dev)"]], `p of eye:sex` = es[["P(> Delta(Dev)"]])
             """, r_packages=("MASS",), r_tolerance=1e-6,
             note="The three-way interaction does not matter here, so it is taken out first and step 2 tests each "
                  "two-way interaction against the model with all of them (backward elimination, Bishop, Fienberg & "
                  "Holland). The parent check "
                  "fits the same models as Poisson GLMs, whose deviances equal loglm's at the maximum-likelihood fit."),
        Case("table.compare_counts_of", "HairEyeColor: step 3 and the final model of the backward elimination "
             "(hair:eye + hair:sex) and its fit against the saturated model", "HairEyeColor", "real data",
             option="for_each_group_in= with a list of columns",
             ours="""
                 r = sdata.table(data).compare_counts_of("hair", for_each_group_in=["eye", "sex"])
                 # row 5: eye:sex taken out at step 2; rows 6-7 step 3; rows 8-9 the final model
                 assert r.get_cell_at(row=5, column="what happened") == "taken out"
                 assert r.get_cell_at(row=8, column="term") == "hair:eye + hair:sex"
                 {"step 3, hair:sex": r.get_cell_at(row=7, column="statistic"),
                  "final model, likelihood-ratio chi-square": r.get_cell_at(row=8, column="statistic"),
                  "final model, Pearson chi-square": r.get_cell_at(row=9, column="statistic"),
                  "final model, degrees of freedom": r.get_cell_at(row=8, column="degrees of freedom")}
             """, ours_r=("MASS",),
             parent=_join(LOGLINEAR_PARENT, """
                 final = smf.glm("n ~ hair * eye + hair * sex", data=cells, family=sm.families.Poisson()).fit()
                 {"step 3, hair:sex": deviance("hair * eye + sex") - final.deviance,
                  "final model, likelihood-ratio chi-square": final.deviance,
                  "final model, Pearson chi-square": final.pearson_chi2,
                  "final model, degrees of freedom": final.df_resid}
             """), parent_label="statsmodels GLM (Poisson): deviance and Pearson chi-square of the final model",
             parent_tolerance=1e-6,
             r="""
                 t <- xtabs(~ hair + eye + sex)
                 fit <- function(f) MASS::loglm(f, data = t, eps = 1e-10, iter = 1000)
                 final <- fit(~ hair * eye + hair * sex)
                 list(`step 3, hair:sex` = anova(fit(~ hair * eye + sex), final)[2, "Delta(Dev)"],
                      `final model, likelihood-ratio chi-square` = final$lrt,
                      `final model, Pearson chi-square` = final$pearson, `final model, degrees of freedom` = final$df)
             """, r_packages=("MASS",), r_tolerance=1e-6,
             note="Backward elimination takes out the three-way term (p = 0.66), then eye:sex (p = 0.17), and stops "
                  "at step 3 with hair:eye and hair:sex kept; the final model fits the counts about as well as the "
                  "saturated one. Field's own example (cats and dogs dancing) is not in a public R dataset, so the "
                  "check is against loglm and a Poisson GLM."),
        Case("table.compare_counts_of", "UCBAdmissions: admission, gender and department of 4526 applicants to "
             "Berkeley (Bickel et al. 1975), the three-way interaction", "UCBAdmissions", "real data",
             option="for_each_group_in= with a list of columns",
             ours="""
                 r = sdata.table(data).compare_counts_of("admit", for_each_group_in=["gender", "dept"])
                 assert r.get_cell_at(row=2, column="step") == "step 1"   # rows 0-1: the joint tests
                 {"statistic": r.get_cell_at(row=2, column="statistic"),
                  "degrees of freedom": r.get_cell_at(row=2, column="degrees of freedom"),
                  "p-value": r.get_cell_at(row=2, column="p-value")}
             """, ours_r=("MASS",),
             parent=_join(LOGLINEAR_PARENT, """
                 from scipy import stats
                 chi = deviance("(admit + gender + dept)**2") - deviance("admit * gender * dept")
                 {"statistic": chi, "degrees of freedom": 5, "p-value": stats.chi2.sf(chi, 5)}
             """), parent_label="statsmodels GLM (Poisson): differences of the deviances of nested models",
             parent_tolerance=1e-6,
             r="""
                 t <- xtabs(~ admit + gender + dept)
                 x <- anova(MASS::loglm(~ (admit + gender + dept)^2, data = t, eps = 1e-10, iter = 1000),
                            MASS::loglm(~ admit * gender * dept, data = t, eps = 1e-10, iter = 1000))
                 list(statistic = x[2, "Delta(Dev)"], `degrees of freedom` = x[2, "Delta(df)"],
                      `p-value` = x[2, "P(> Delta(Dev)"])
             """, r_packages=("MASS",), r_tolerance=1e-6,
             note="The link of admission to gender differs between the departments (Simpson's paradox in these data), "
                  "so the three-way interaction matters and the elimination stops at its first step."),
        # ---------------------------------------------------------------- F10: within-subject error bars
        Case("draw_error_bars", "Student's sleep data: the same 10 patients with each drug, within-subject 95 % "
             "intervals (Cousineau 2005, Morey 2008)", "Student's sleep data", "real data", option="matched_by=",
             ours="""
                 chart = sdata.chart(data)
                 chart.draw_dots(x="group", y="extra").draw_error_bars("confidence interval", matched_by="ID")
                 segments = chart._render().axes[0].containers[-1].lines[2][0].get_segments()
                 {"half width, drug 1": (segments[0][1][1] - segments[0][0][1]) / 2,
                  "half width, drug 2": (segments[1][1][1] - segments[1][0][1]) / 2,
                  "average, drug 2": (segments[1][1][1] + segments[1][0][1]) / 2}
             """, ours_r=("Rmisc",),
             parent="""
                 import numpy as np
                 from scipy import stats
                 y = data["extra"].to_numpy(dtype=float)
                 normed = y - data.groupby("ID")["extra"].transform("mean").to_numpy() + y.mean()
                 k = data["group"].nunique()
                 out = {}
                 for g in ("drug 1", "drug 2"):
                     z = normed[(data["group"] == g).to_numpy()]
                     se = np.std(z, ddof=1) / np.sqrt(len(z)) * np.sqrt(k / (k - 1))
                     out[f"half width, {g}"] = se * stats.t.ppf(0.975, len(z) - 1)
                 out["average, drug 2"] = y[(data["group"] == "drug 2").to_numpy()].mean()
                 out
             """, parent_label="Cousineau's normalising and Morey's correction, worked out in NumPy, with the SciPy "
                               "t quantile", parent_tolerance=1e-10,
             r="""
                 d <- data.frame(extra = extra, group = factor(group), ID = factor(ID))
                 w <- Rmisc::summarySEwithin(d, measurevar = "extra", withinvars = "group", idvar = "ID")
                 list(`half width, drug 1` = w$ci[w$group == "drug 1"], `half width, drug 2` = w$ci[w$group == "drug 2"],
                      `average, drug 2` = w$extra[w$group == "drug 2"])
             """, r_packages=("Rmisc",), r_tolerance=1e-9,
             note="The bars are read back from the drawn chart. With two conditions Morey's correction is sqrt(2)."),
        # ---------------------------------------------------------------- F12: AR(1) inside a mixed model
        Case("table.explain", "BodyWeight: the weights of 16 rats over 64 days, weighed on uneven days (Hand & "
             "Crowder 1996), a random intercept for each rat and continuous-time AR(1) inside each rat",
             "BodyWeight (nlme)", "real data", option="neighbours_alike_in_order_of= with grouped_by=",
             ours="""
                 d = data.assign(rat=data["rat"].astype(str))
                 r = sdata.table(d).explain("weight", using=["time"], grouped_by="rat",
                                            neighbours_alike_in_order_of="time").as_pandas().set_index("term")
                 {"time": r.loc["time", "estimate"], "time standard error": r.loc["time", "standard error"],
                  "correlation of neighbours": r.loc['correlation of neighbours in "time" order', "estimate"]}
             """, ours_r=("nlme",),
             r="""
                 d <- data.frame(weight = weight, time = time, rat = factor(rat))
                 m <- nlme::lme(weight ~ time, random = ~ 1 | rat, data = d, method = "REML",
                                correlation = nlme::corCAR1(form = ~ time | rat))
                 tt <- summary(m)$tTable
                 list(time = tt["time", "Value"], `time standard error` = tt["time", "Std.Error"],
                      `correlation of neighbours` = coef(m$modelStruct$corStruct, unconstrained = FALSE)[[1]])
             """, r_packages=("nlme",), r_tolerance=1e-5,
             note="The rats were weighed on days 1, 8, 15 ... 43, 44 ... 64, so the gaps are uneven and simplydata uses "
                  "corCAR1, as Pinheiro & Bates (2000, section 6.3.2) do for these data. Python has no mixed model with "
                  "correlated neighbours, so the check is R alone."),
        # ---------------------------------------------------------------- S2: the Venn diagram
        Case("draw_shared_circles", "mtcars: the numbers of carburettors found among the cars with a manual and with "
             "an automatic gearbox", "mtcars", "real data",
             ours="""
                 d = data.assign(gearbox=data["am"].map({0: "automatic", 1: "manual"}))
                 ax = sdata.chart(d).draw_shared_circles("carb", colour="gearbox")._render().axes[0]
                 shown = sorted((t.get_position()[0], int(t.get_text())) for t in ax.texts
                                if t.get_visible() and t.get_text().strip().isdigit())
                 {"only in the first group": shown[0][1], "in both": shown[1][1],
                  "only in the second group": shown[2][1]}
             """,
             parent="""
                 import matplotlib.pyplot as plt
                 import pandas as pd
                 from matplotlib_venn import venn2
                 groups = [set(data.loc[data["am"] == a, "carb"]) for a in pd.unique(data["am"])]
                 diagram = venn2(groups, ax=plt.subplots()[1])
                 {"only in the first group": int(diagram.get_label_by_id("10").get_text()),
                  "in both": int(diagram.get_label_by_id("11").get_text()),
                  "only in the second group": int(diagram.get_label_by_id("01").get_text())}
             """, parent_label="matplotlib-venn venn2", parent_tolerance=0,
             r="""
                 a <- carb[am == am[1]]; b <- carb[am != am[1]]
                 list(`only in the first group` = length(setdiff(a, b)), `in both` = length(intersect(a, b)),
                      `only in the second group` = length(setdiff(b, a)))
             """, r_tolerance=0,
             note="The counts are read back from the drawn chart, from left to right; the first group is the one that "
                  "comes first in the table (manual, the Mazda RX4)."),
        # ---------------------------------------------------------------- S3: changing units
        Case("table.change_unit_in", "Lake Huron: the yearly levels 1875-1972, from feet into metres", "Lake Huron",
             "real data",
             ours="""
                 t = sdata.table(data).change_unit_in("level", to="m", recorded_in="feet")
                 {"first level": t.get_cell_at(row=0, column="level"), "last level": t.get_cell_at(row=97, column="level")}
             """,
             published={"first level": (580.38 * 0.3048, 1e-9, NIST_811 + ": 1 ft = 0.3048 m")},
             parent="""
                 from scipy import constants
                 {"first level": data["level"].iloc[0] * constants.foot, "last level": data["level"].iloc[97] * constants.foot}
             """, parent_label="SciPy scipy.constants.foot", parent_tolerance=1e-15,
             r="""
                 list(`first level` = level[1] * 0.3048, `last level` = level[98] * 0.3048)
             """, r_tolerance=1e-15,
             note="Lake Huron's levels are in feet (R's LakeHuron, 580.38 ft in 1875). The factor is exact, so the "
                  "result agrees with SciPy to rounding."),
        Case("nums.change_unit", "Nottingham: 20 years of monthly air temperatures (1920-1939), from Fahrenheit into "
             "Celsius", "nottem", "real data",
             ours="""
                 n = sdata.number_list(data["temperature"].tolist()).change_unit(to="celsius", recorded_in="fahrenheit")
                 v = n.as_numpy()
                 {"first month": v[0], "average": v.mean(), "warmest": v.max()}
             """,
             published={"first month": ((40.6 - 32) / 1.8, 1e-9, NIST_811 + ", 4.2.1.1: t/degC = (t/degF - 32) / 1.8")},
             parent="""
                 from scipy.constants import convert_temperature
                 v = convert_temperature(data["temperature"].to_numpy(dtype=float), "Fahrenheit", "Celsius")
                 {"first month": v[0], "average": v.mean(), "warmest": v.max()}
             """, parent_label="SciPy convert_temperature", parent_tolerance=1e-12,
             r="""
                 v <- (temperature - 32) * 5 / 9
                 list(`first month` = v[1], average = mean(v), warmest = max(v))
             """, r_tolerance=1e-12,
             note="R's nottem is in degrees Fahrenheit (40.6 in January 1920)."),
        Case("nums.change_unit", "the exact factors of NIST SP 811: one mile, inch, foot, pound and mile an hour",
             "closed form (no data)", "published",
             ours="""
                 def one(a, b):
                     return float(sdata.number_list([1.0]).change_unit(to=b, recorded_in=a).as_numpy()[0])
                 {"mile in km": one("miles", "km"), "inch in cm": one("inch", "cm"), "foot in m": one("feet", "m"),
                  "pound in kg": one("pounds", "kg"), "mph in km/h": one("mph", "km/h"),
                  "hectare in m^2": one("hectares", "m^2")}
             """,
             published={"mile in km": (1.609344, 1e-15, NIST_811), "inch in cm": (2.54, 1e-15, NIST_811),
                        "foot in m": (0.3048, 1e-15, NIST_811), "pound in kg": (0.45359237, 1e-15, NIST_811),
                        "mph in km/h": (1.609344, 1e-15, NIST_811), "hectare in m^2": (10000.0, 1e-9, NIST_811)},
             note="Each factor is exact by definition (the international inch of 1959 is 2.54 cm, the pound "
                  "0.45359237 kg), so simplydata's SymPy factor must give it to the last digit."),
        # ---------------------------------------------------------------- F17: r from a reported statistic
        Case("sdata.find_correlation_from", "Student's sleep data: r from Student's t of the two drugs (18 degrees "
             "of freedom), against the point-biserial correlation of the rows", "Student's sleep data", "real data",
             ours="""
                 t = sdata.table(data).compare_averages_of("extra", for_each_group_in="group", test_method="student")
                 r = sdata.find_correlation_from(t=t.get_cell_at(row=0, column="statistic"), degrees_of_freedom=18)
                 {"r": r.get_cell_at(row=0, column="r"), "95 % CI low": r.get_cell_at(row=0, column="95 % CI low"),
                  "95 % CI high": r.get_cell_at(row=0, column="95 % CI high")}
             """, ours_r=("effectsize",),
             parent="""
                 from scipy import stats
                 found = stats.pointbiserialr((data["group"] == "drug 1").astype(int), data["extra"])
                 {"r": found.statistic}
             """, parent_label="SciPy pointbiserialr (drug 1 as 1, so r has the sign of drug 1 minus drug 2)",
             parent_tolerance=1e-10,
             r="""
                 x <- effectsize::t_to_r(t.test(extra[group == "drug 1"], extra[group == "drug 2"],
                                                var.equal = TRUE)$statistic, df_error = 18)
                 list(r = x$r, `95 % CI low` = x$CI_low, `95 % CI high` = x$CI_high)
             """, r_packages=("effectsize",), r_tolerance=1e-9,
             note="For Student's t of two groups, r = t / sqrt(t^2 + df) equals the correlation of the values with the "
                  "group (point-biserial), so the rows themselves check the conversion."),
    ]


def _datasets(Dataset):
    r_datasets = "R's datasets package (GPL-2 | GPL-3). Published counts and measurements (facts)."
    return [
        Dataset("HairEyeColor", "hair_eye_color.csv",
                "hair colour, eye colour and sex of 592 statistics students, one row for each student",
                "Snee, R. D. (1974). Graphical display of two-way contingency tables. The American Statistician "
                "28(1), 9-12. Copy from R's datasets package (HairEyeColor).", r_datasets,
                "https://stat.ethz.ch/R-manual/R-devel/library/datasets/html/HairEyeColor.html"),
        Dataset("UCBAdmissions", "ucb_admissions.csv",
                "admission, gender and department of the 4526 applicants to graduate school at Berkeley in 1973 (the "
                "six largest departments), one row for each applicant",
                "Bickel, P. J., Hammel, E. A. & O'Connell, J. W. (1975). Sex bias in graduate admissions: data from "
                "Berkeley. Science 187, 398-403. Copy from R's datasets package (UCBAdmissions).", r_datasets,
                "https://stat.ethz.ch/R-manual/R-devel/library/datasets/html/UCBAdmissions.html"),
        Dataset("BodyWeight (nlme)", "body_weight.csv",
                "the body weights of 16 rats on three diets, weighed 11 times over 64 days",
                "Hand, D. & Crowder, M. (1996). Practical Longitudinal Data Analysis. Chapman & Hall, table A.2; "
                "shipped with the R package nlme (Pinheiro, J. C. & Bates, D. M. (2000). Mixed-Effects Models in S "
                "and S-PLUS. Springer).", "Published measurements (facts). GPL >= 2 (nlme's copy).",
                "https://cran.r-project.org/package=nlme"),
        Dataset("nottem", "nottem.csv",
                "average monthly air temperatures at Nottingham Castle, 1920-1939, in degrees Fahrenheit",
                "Anderson, O. D. (1976). Time Series Analysis and Forecasting: The Box-Jenkins Approach. Butterworths, "
                "series R. Copy from R's datasets package (nottem).", r_datasets,
                "https://stat.ethz.ch/R-manual/R-devel/library/datasets/html/nottem.html"),
    ]


def add_to(namespace) -> None:
    """Add the book-gaps batch B datasets and cases to cases.py (the tables are read from the installed R packages by
    validation/r_data.py, as every table of a GPL package is)."""
    for d in _datasets(namespace["Dataset"]):
        namespace["DATASETS"][d.name] = d
    namespace["CASES"].extend(_cases(namespace["Case"]))
