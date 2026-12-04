"""The reliability study for statsmodels batch 6 (approved by Manish 2026-12-03): equivalence, power and rates, and the
coordinator's step 0 (robust errors with the batch 4 links). Each case runs the word on real data (or, for the power
words, on the numbers written in the code) and compares it with statsmodels called directly and, where an R package
simplydata uses has the same method, with R (stats binom.test and prop.test, pwr).

cases.py loads this file and calls add_to(), which adds the cases below to its own CASES. birthwt is already in the
study; the power cases use the planning chapter's "checks against R" entry, which holds no data.
"""

from __future__ import annotations

CHECKS = "checks against R (no published example)"
NO_R_EQUIVALENCE = ("No R package simplydata uses has Wellek's equivalence test of several groups (R EQUIVNONINF has "
                    "it, outside simplydata's list).")


def _cases(Case):
    needed, chance = "sdata.find_how_many_needed", "sdata.find_chance_of_finding"
    first = "\n                 r = {call}.get_row(0)"  # the result's first row, as a dict of column: value
    return [
        # 6.1 one percent: equivalence and the z version
        Case("table.compare_percent_to", "same_within=10: is the share of low birth weights 30 % within 10 points? "
                                         "(two one-sided exact binomial tests)", "birthwt", "real data",
             option="same_within=",
             ours="""
                 r = sdata.table(data).compare_percent_to("low", percent=30, same_within=10).get_row(0)
                 {"p-value": r["p-value"], "p against the low margin": r["p-value against the low margin"],
                  "p against the high margin": r["p-value against the high margin"]}
             """,
             parent="""
                 from statsmodels.stats.proportion import binom_tost
                 p, low, high = binom_tost(int(data["low"].sum()), len(data), 0.2, 0.4)
                 {"p-value": p, "p against the low margin": low, "p against the high margin": high}
             """, parent_label="statsmodels binom_tost",
             r="""
                 a <- binom.test(sum(low), length(low), 0.2, alternative = "greater")$p.value
                 b <- binom.test(sum(low), length(low), 0.4, alternative = "less")$p.value
                 list(`p-value` = max(a, b), `p against the low margin` = a, `p against the high margin` = b)
             """, r_tolerance=1e-10),
        Case("table.compare_percent_to", "same_within=10, p_value_by=\"formula\": the share of low birth weights, two "
                                         "one-sided z-tests", "birthwt", "real data",
             option='same_within= with p_value_by="formula"',
             ours="""
                 r = sdata.table(data).compare_percent_to("low", percent=30, same_within=10,
                                                          p_value_by="formula").get_row(0)
                 {"p against the low margin": r["p-value against the low margin"],
                  "p against the high margin": r["p-value against the high margin"],
                  "90 % CI low": r["difference 90 % CI low"]}
             """,
             parent="""
                 from statsmodels.stats.proportion import proportion_confint, proportions_ztost
                 x, n = int(data["low"].sum()), len(data)
                 p, low, high = proportions_ztost(x, n, 0.2, 0.4, prop_var="limits")
                 {"p against the low margin": low[1], "p against the high margin": high[1],
                  "90 % CI low": proportion_confint(x, n, alpha=0.1, method="wilson")[0] * 100 - 30}
             """, parent_label="statsmodels proportions_ztost",
             r="""
                 a <- prop.test(sum(low), length(low), 0.2, alternative = "greater", correct = FALSE)$p.value
                 b <- prop.test(sum(low), length(low), 0.4, alternative = "less", correct = FALSE)$p.value
                 ci <- prop.test(sum(low), length(low), correct = FALSE, conf.level = 0.9)$conf.int
                 list(`p against the low margin` = a, `p against the high margin` = b, `90 % CI low` = ci[1] * 100 - 30)
             """, r_tolerance=1e-10,
             note="Each one-sided z-test takes the variance at its own margin (the score test), as R prop.test(correct "
                  "= FALSE); its interval is Wilson's."),
        Case("table.compare_percent_to", "p_value_by=\"formula\": is the share of low birth weights 25 %? (z-test)",
             "birthwt", "real data", option='p_value_by="formula"',
             ours="""
                 r = sdata.table(data).compare_percent_to("low", percent=25, p_value_by="formula").get_row(0)
                 {"z": r["statistic"], "p-value": r["p-value"]}
             """,
             parent="""
                 from statsmodels.stats.proportion import proportions_ztest
                 z, p = proportions_ztest(int(data["low"].sum()), len(data), value=0.25, prop_var=0.25)
                 {"z": z, "p-value": p}
             """, parent_label="statsmodels proportions_ztest(prop_var=value)",
             r="""
                 t <- prop.test(sum(low), length(low), 0.25, correct = FALSE)
                 list(z = sign(mean(low) - 0.25) * sqrt(unname(t$statistic)), `p-value` = t$p.value)
             """, r_tolerance=1e-10,
             note="statsmodels' own default (prop_var=False) takes the variance at the data's percent; simplydata "
                  "takes it at the percent tested, as R prop.test()."),
        # 6.4 several groups
        Case("table.compare_averages_of", "same_within=0.5: are the birth weights of the three races the same within "
                                          "Wellek's psi = 0.5?", "birthwt", "real data", option="same_within= (3 groups)",
             ours="""
                 r = sdata.table(data).compare_averages_of("bwt", for_each_group_in="race", same_within=0.5).get_row(0)
                 {"F": r["statistic"], "p-value": r["p-value"], "Wellek's psi squared": r["effect size"]}
             """,
             parent="""
                 from statsmodels.stats.oneway import equivalence_oneway
                 groups = [data.loc[data["race"] == g, "bwt"].to_numpy(float) for g in sorted(data["race"].unique())]
                 e = equivalence_oneway(groups, 0.5, use_var="unequal", margin_type="wellek")
                 {"F": e.statistic, "p-value": e.pvalue, "Wellek's psi squared": e.effectsize}
             """, parent_label="statsmodels equivalence_oneway", note=NO_R_EQUIVALENCE),
        Case("table.compare_spreads_of", "same_within=0.5: are the birth weights of the three races equally spread out "
                                         "within Wellek's psi = 0.5?", "birthwt", "real data", option="same_within=",
             ours="""
                 r = sdata.table(data).compare_spreads_of("bwt", for_each_group_in="race", same_within=0.5).get_row(0)
                 {"F": r["statistic"], "p-value": r["p-value"]}
             """,
             parent="""
                 from statsmodels.stats.oneway import equivalence_scale_oneway, wellek_to_f2
                 groups = [data.loc[data["race"] == g, "bwt"].to_numpy(float) for g in sorted(data["race"].unique())]
                 e = equivalence_scale_oneway(groups, wellek_to_f2(0.5, 3))
                 {"F": e.statistic, "p-value": e.pvalue}
             """, parent_label="statsmodels equivalence_scale_oneway", note=NO_R_EQUIVALENCE),
        # 6.2, 6.3, 6.4 power
        Case(needed, "for_test=\"compare_percent_to\": one percent the same as 50 % within 10 points, exact", CHECKS,
             "real data", option='for_test="compare_percent_to"',
             ours=first.format(call='sdata.find_how_many_needed(for_test="compare_percent_to", percents=[50], '
                                    'same_within=10)') + """
                 {"values per group": r["values per group"], "power with that many": r["power with that many"]}
             """,
             parent="""
                 from statsmodels.stats.proportion import power_binom_tost
                 n = next(n for n in range(1, 2000) if power_binom_tost(0.4, 0.6, n, p_alt=0.5) >= 0.8)
                 {"values per group": n, "power with that many": power_binom_tost(0.4, 0.6, n, p_alt=0.5)}
             """, parent_label="statsmodels power_binom_tost",
             note="statsmodels gives the power at a number, not the number needed: the answer is the first whole "
                  "number whose power reaches 80 %. No R package simplydata uses has this power."),
        Case(needed, "for_test=\"compare_rates\": rates 0.3 and 0.2 per unit of time, the ratio test", CHECKS,
             "real data", option="rates=",
             ours=first.format(call='sdata.find_how_many_needed(for_test="compare_rates", rates=[0.3, 0.2], '
                                    'time=2)') + """
                 {"values per group": r["values per group"], "power with that many": r["power with that many"]}
             """,
             parent="""
                 from statsmodels.stats.rates import power_poisson_ratio_2indep as p
                 n = next(n for n in range(1, 5000) if p(0.3, 0.2, n, exposure=2, value=1, alternative="two-sided",
                                                       return_results=False) >= 0.8)
                 {"values per group": n, "power with that many": p(0.3, 0.2, n, exposure=2, value=1,
                                                                   alternative="two-sided", return_results=False)}
             """, parent_label="statsmodels power_poisson_ratio_2indep",
             note="No R package simplydata uses has this power (Zhu and Lakkis 2014)."),
        Case(needed, "extra_spread=: negative binomial counts, rates 0.3 and 0.2, extra spread 0.5", CHECKS,
             "real data", option="extra_spread=",
             ours=first.format(call='sdata.find_how_many_needed(for_test="compare_rates", rates=[0.3, 0.2], '
                                    'outcome="counts that vary a lot", extra_spread=0.5)') + """
                 {"values per group": r["values per group"]}
             """,
             parent="""
                 from statsmodels.stats.rates import power_negbin_ratio_2indep as p
                 n = next(n for n in range(1, 5000) if p(0.3, 0.2, n, value=1, dispersion=0.5, alternative="two-sided",
                                                       return_results=False) >= 0.8)
                 {"values per group": n}
             """, parent_label="statsmodels power_negbin_ratio_2indep"),
        Case(chance, "same_within=: Wellek's test of 3 averages, psi 0.5, 50 values in each group", CHECKS,
             "real data", option="same_within= (3 groups)",
             ours=first.format(call='sdata.find_chance_of_finding(for_test="compare_averages", groups=3, '
                                    'same_within=0.5, values_per_group=50)') + """
                 {"power": r["power"]}
             """,
             parent="""
                 from statsmodels.stats.oneway import power_equivalence_oneway
                 {"power": power_equivalence_oneway(0.0, 0.5, 150, n_groups=3, margin_type="wellek")}
             """, parent_label="statsmodels power_equivalence_oneway", note=NO_R_EQUIVALENCE),
        # 6.5 normal (z) power
        Case(needed, "test_method=\"cohen's h\": 30 % against 15 %, 80 % power", CHECKS, "real data",
             option="test_method=\"cohen's h\"",
             ours=first.format(call='sdata.find_how_many_needed(for_test="compare_counts", percents=[30, 15], '
                                    'test_method="cohen' + "'" + 's h")') + """
                 {"values per group (exact)": r["values per group (exact)"]}
             """,
             parent="""
                 from statsmodels.stats.power import NormalIndPower
                 from statsmodels.stats.proportion import proportion_effectsize
                 {"values per group (exact)": NormalIndPower().solve_power(
                     effect_size=proportion_effectsize(0.30, 0.15), alpha=0.05, power=0.8)}
             """, parent_label="statsmodels NormalIndPower",
             r="""
                 list(`values per group (exact)` = pwr::pwr.2p.test(h = pwr::ES.h(0.30, 0.15), power = 0.8)$n)
             """, r_packages=("pwr",), r_tolerance=1e-5,
             note="R pwr's root search stops at about 6 digits."),
        Case(chance, "test_method=\"z\": one average, d = 0.5 with a known spread, 20 values", CHECKS, "real data",
             option='test_method="z"',
             ours=first.format(call='sdata.find_chance_of_finding(for_test="compare_average_to", effect_size=0.5, '
                                    'test_method="z", values_per_group=20)') + """
                 {"power": r["power"]}
             """,
             parent="""
                 from statsmodels.stats.power import NormalIndPower
                 {"power": NormalIndPower().power(0.5, 20, 0.05, ratio=0)}
             """, parent_label="statsmodels NormalIndPower(ratio=0)",
             r="""
                 list(power = pwr::pwr.norm.test(d = 0.5, n = 20)$power)
             """, r_packages=("pwr",), r_tolerance=1e-10),
        # step 0 (a): the batch 4 links take robust errors
        Case("table.explain", "robust_errors=True with link=\"cauchit\": low birth weight from the mother's weight",
             "birthwt", "real data", option='robust_errors= with link="cauchit"',
             ours="""
                 r = sdata.table(data).explain("low", using=["lwt"], outcome="yes or no", link="cauchit",
                                               robust_errors=True).as_pandas().set_index("term")
                 {"lwt": r.loc["lwt", "estimate (cauchit scale)"], "lwt SE": r.loc["lwt", "standard error"]}
             """,
             parent="""
                 import statsmodels.api as sm
                 f = sm.GLM(data["low"].to_numpy(float), sm.add_constant(data[["lwt"]].to_numpy(float)),
                            family=sm.families.Binomial(link=sm.families.links.Cauchy())).fit(
                     method="IRLS", tol=1e-10, maxiter=50, cov_type="HC0")
                 {"lwt": f.params[1], "lwt SE": f.bse[1]}
             """, parent_label="statsmodels GLM(cov_type=\"HC0\")", parent_tolerance=1e-7,
             note="statsmodels builds the sandwich on the observed Hessian, R sandwich::vcovHC on the expected "
                  "information, so for the cauchit link the two differ a little; R's meat between statsmodels' "
                  "bread is checked in tests/test_statsmodels_batch6.py."),
    ]


def add_to(namespace) -> None:
    """Add the statsmodels batch 6 cases to cases.py."""
    namespace["CASES"].extend(_cases(namespace["Case"]))
