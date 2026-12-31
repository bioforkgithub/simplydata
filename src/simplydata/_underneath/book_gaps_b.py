"""Book gaps, batch B (design BOOK_GAPS_DESIGN_2026-12-17, approved by Manish 2026-12-17): the loglinear analysis of
compare_counts_of(for_each_group_in=[...]) (R MASS::loglm), within-subject error bars draw_error_bars(matched_by=)
(R Rmisc::summarySEwithin), AR(1) inside a mixed model explain(grouped_by=, neighbours_alike_in_order_of=) (R
nlme::lme), the new chart word draw_shared_circles (matplotlib-venn), the new words table.change_unit_in and
nums.change_unit (SciPy convert_temperature, SymPy convert_to) and sdata.find_correlation_from (R effectsize).
"""

from . import Entry

ENTRIES = [
    Entry(
        word="table.compare_counts_of",
        option="for_each_group_in= with a list of columns",
        data="clinic",
        ours="""
            table = sdata.get_example("clinic")
            table.compare_counts_of("infected", for_each_group_in=["ward", "age_group"])
        """,
        code={
            "R": """
                # compare_counts_of("infected", for_each_group_in=["ward", "age_group"]): the first step
                counts <- xtabs(~ infected + ward + age_group, data.frame(infected, ward, age_group))
                every <- MASS::loglm(~ infected * ward * age_group, data = counts, eps = 1e-10, iter = 1000)  # (1)
                pairs <- MASS::loglm(~ (infected + ward + age_group)^2, data = counts, eps = 1e-10, iter = 1000)
                step <- anova(pairs, every)
                list(chi = step[2, "Delta(Dev)"], df = step[2, "Delta(df)"], p = step[2, "P(> Delta(Dev)"])
            """,
            "Python": """
                {"statistic": chi, "degrees of freedom": df, "p-value": p}
            """,
        },
        r_inputs="""
            import pandas as pd
            df = pd.read_csv("clinic.csv").dropna(subset=["infected", "ward", "age_group"])
            infected = df["infected"].to_numpy(dtype=str)
            ward = df["ward"].to_numpy(dtype=str)
            age_group = df["age_group"].to_numpy(dtype=str)
        """,
        r_packages=("MASS",), compare="result", row="infected:ward:age_group",
        fields=("statistic", "degrees of freedom", "p-value"), tolerance=1e-8,
        choices=("each fit runs until the margins agree to 1e-10 (MASS's own default stops at 0.1), so the "
                 "deviances are those of the maximum-likelihood fit, as a Poisson GLM gives them.",),
        python_note="statsmodels fits the same models as Poisson GLMs (the same deviances), but has no loglinear "
                    "analysis that takes the interactions out step by step.",
        also="simplydata also gives the joint tests of all interactions of 3 and of 2 columns or more, goes on step "
             "by step (each time the interaction with the largest p-value of 0.05 or more is taken out and the "
             "model fitted again, keeping the hierarchy), names the final model with every column, gives its "
             "likelihood-ratio and Pearson chi-square against the saturated model, and says when cells hold fewer "
             "than 5 rows.",
    ),
    Entry(
        word="draw_error_bars",
        option="matched_by=",
        data="marks",
        ours="""
            chart = sdata.chart(sdata.get_example("marks"))
            chart.draw_dots(x="subject", y="marks")
            chart.draw_error_bars("confidence interval", matched_by="name")
        """,
        code={
            "R": """
                # draw_error_bars("confidence interval", matched_by="name")
                d <- data.frame(marks = marks, subject = factor(subject, levels = unique(subject)),
                                name = factor(name))
                w <- Rmisc::summarySEwithin(d, measurevar = "marks", withinvars = "subject",   # (1)
                                            idvar = "name")
                w <- w[match(levels(d$subject), w$subject), ]
                list(average = w$marks, half = w$ci)
            """,
            "matplotlib": """
                import matplotlib.pyplot as plt
                import pandas as pd
                import seaborn as sns
                df = pd.read_csv("marks.csv")
                fig, ax = plt.subplots()
                sns.scatterplot(df, x="subject", y="marks", ax=ax)
                ax.errorbar(pd.unique(df["subject"]), average, yerr=half, fmt="_", markersize=16,
                            markeredgewidth=2, capsize=4, elinewidth=1.5, capthick=1.5, zorder=3)
            """,
        },
        r_inputs="""
            import pandas as pd
            df = pd.read_csv("marks.csv")
            marks = df["marks"].to_numpy(dtype=float)
            subject = df["subject"].to_numpy(dtype=str)
            name = df["name"].to_numpy(dtype=str)
        """,
        r_packages=("Rmisc",), compare="chart", check=("segments", "lines"),
        choices=("each name's own average taken out and the grand average put back (Cousineau 2005), with Morey's "
                 "(2008) correction sqrt(k / (k - 1)); the bars around the averages of the marks themselves.",),
        python_note="Python has no within-subject error bars of its own, so their sizes come from R Rmisc.",
        also="simplydata also checks that every name has one mark for each subject (and says which is missing), "
             "and prints which bars were drawn and why.",
    ),
    Entry(
        word="table.explain",
        option="neighbours_alike_in_order_of= with grouped_by=",
        data="culture",
        ours="""
            table = sdata.get_example("culture")
            table.explain("density", using=["hour"], grouped_by="flask", neighbours_alike_in_order_of="hour")
        """,
        code={
            "R": """
                # explain("density", using=["hour"], grouped_by="flask", neighbours_alike_in_order_of="hour")
                d <- data.frame(density = density, hour = hour, flask = factor(flask))
                m <- nlme::lme(density ~ hour, random = ~ 1 | flask, data = d, method = "REML",
                               correlation = nlme::corAR1(form = ~ hour | flask))        # (1)
                list(b = nlme::fixef(m)[["hour"]], p = summary(m)$tTable["hour", "p-value"],
                     phi = coef(m$modelStruct$corStruct, unconstrained = FALSE)[[1]])
            """,
            "Python": """
                {"hour": {"estimate": b, "p-value": p},
                 'correlation of neighbours in "hour" order': {"estimate": phi}}
            """,
        },
        r_inputs="""
            import pandas as pd
            df = pd.read_csv("culture.csv").dropna(subset=["density", "hour", "flask"])
            density = df["density"].to_numpy(dtype=float)
            hour = df["hour"].to_numpy(dtype=float)
            flask = df["flask"].to_numpy(dtype=str)
        """,
        r_packages=("nlme",), compare="result",
        fields=(("hour", "estimate"), ("hour", "p-value"), ('correlation of neighbours in "hour" order', "estimate")),
        tolerance=1e-5,
        choices=("evenly spaced hours give corAR1, uneven gaps corCAR1; fitted by REML, as nlme's default.",),
        python_note="statsmodels MixedLM has no correlation between neighbouring rows inside a group, so the model "
                    "comes from R nlme.",
        also="simplydata also compares the model with the same mixed model without the correlation (AIC and the "
             "likelihood-ratio test of R anova()) and says when the spread between the groups is about 0.",
    ),
    Entry(
        word="draw_shared_circles",
        data="made-up",
        ours="""
            clubs = sdata.table({"pupil": ["Asha", "Ben", "Chen", "Dina", "Chen", "Dina", "Emil"],
                                 "club": ["chess", "chess", "chess", "chess", "music", "music", "music"]})
            chart = sdata.chart(clubs)
            chart.draw_shared_circles("pupil", colour="club")
        """,
        code={"matplotlib-venn": """
            import matplotlib.pyplot as plt
            import pandas as pd
            from matplotlib_venn import venn2
            df = pd.DataFrame({"pupil": ["Asha", "Ben", "Chen", "Dina", "Chen", "Dina", "Emil"],
                               "club": ["chess", "chess", "chess", "chess", "music", "music", "music"]})
            # draw_shared_circles("pupil", colour="club")
            clubs = pd.unique(df["club"])
            values = [set(df.loc[df["club"] == club, "pupil"]) for club in clubs]   # (1)
            fig, ax = plt.subplots()
            venn2(values, set_labels=clubs, ax=ax)
        """},
        compare="chart",
        check=("texts",),
        choices=("one circle for each colour group, in the order the groups first appear, holding the different "
                 "values of the column there; the parts sized by their counts (venn3 for three groups).",),
        also="simplydata also writes the counts and the group names, colours the circles in its own colours and "
             "stops with advice for 1 group or more than 3.",
    ),
    Entry(
        word="table.change_unit_in",
        data="weather",
        ours="""
            table = sdata.get_example("weather")
            table.change_unit_in("temperature", to="fahrenheit", recorded_in="celsius")
        """,
        code={"SciPy": """
            import pandas as pd
            from scipy.constants import convert_temperature
            df = pd.read_csv("weather.csv")
            # change_unit_in("temperature", to="fahrenheit", recorded_in="celsius")
            df["temperature"] = convert_temperature(df["temperature"], "Celsius", "Fahrenheit")   # (1)
            df
        """},
        compare="table",
        tolerance=1e-12,
        choices=("temperatures by SciPy convert_temperature, as readings (the zero point moves too); other units "
                 "(km/h, miles, pounds ...) by the exact factor of SymPy convert_to (simplydata[exact]).",),
        also="simplydata also prints one value before and after, says how to change a column of temperature "
             "differences instead (multiplied by 1.8, without the offset), keeps the change for undo(), keeps the "
             "letter case of unit symbols (\"Mm\" is not \"mm\") and stops with the units of the same kind when the "
             "two units do not match.",
    ),
    Entry(
        word="nums.change_unit",
        ours="""
            numbers = sdata.number_list([1, 2.5, 26.2])
            numbers.change_unit(to="km", recorded_in="miles")
        """,
        code={"SymPy": """
            import numpy as np
            from sympy.physics.units import convert_to, kilometer, mile
            # change_unit(to="km", recorded_in="miles")
            factor = float(convert_to(mile, kilometer) / kilometer)    # (1)
            np.array([1, 2.5, 26.2]) * factor
        """},
        compare="value",
        tolerance=1e-12,
        choices=("the exact SymPy factor (1 mile = 1.609344 km, as NIST SP 811 gives it); temperatures by SciPy "
                 "convert_temperature.",),
        also="simplydata also reads everyday spellings (miles, km/h, m^2, litres; unit words in any letter case, "
             "symbols only in their own), prints the exact factor as a fraction and a decimal, and stops with the "
             "units of the same kind when the two units do not match.",
    ),
    Entry(
        word="sdata.find_correlation_from",
        ours="""
            sdata.find_correlation_from(t=2.31, degrees_of_freedom=28)
        """,
        code={
            "R": """
                # find_correlation_from(t=2.31, degrees_of_freedom=28)
                x <- effectsize::t_to_r(t_value, df_error = df_error)      # (1)
                list(r = x$r, low = x$CI_low, high = x$CI_high)
            """,
            "Python": """
                {"r": r, "95 % CI low": low, "95 % CI high": high}
            """,
        },
        r_inputs="""
            import numpy as np
            t_value = np.array([2.31])    # the t and the degrees of freedom a paper reports
            df_error = np.array([28.0])
        """,
        r_packages=("effectsize",), compare="result",
        fields=("r", "95 % CI low", "95 % CI high"), tolerance=1e-9,
        choices=("r = t / sqrt(t^2 + df), with the 95 % interval from the noncentral t distribution, as "
                 "effectsize's default; z= with rows=, d= and odds_ratio= use z_to_r, d_to_r and oddsratio_to_r "
                 "(for z, effectsize's z / sqrt(z^2 + rows), which keeps r between -1 and 1; Rosenthal's (1991) "
                 "z / sqrt(rows), used in many textbooks, Field's among them, gives a slightly larger r: z = 2.1 on "
                 "40 rows gives 0.332 against 0.315).",),
        python_note="SciPy and statsmodels have no conversion of a reported statistic to r, so it comes from R "
                    "effectsize.",
        also="simplydata also says how strong the correlation is and which way it goes, for z how effectsize's form "
             "differs from Rosenthal's, and for d and the odds ratio what the conversion assumes (two groups of the "
             "same size; for the odds ratio a logistic distribution in each group, Chinn 2000).",
    ),
]
