"""Book gaps, batch B (design BOOK_GAPS_DESIGN_2026-12-17, approved by Manish 2026-12-17).

F8  compare_counts_of(column, for_each_group_in=[two or more columns]): the hierarchical loglinear analysis, R
    MASS::loglm() and anova() of nested fits (checked against statsmodels GLM Poisson deviances).
F10 chart.draw_error_bars(..., matched_by=): within-subject error bars (Cousineau 2005, Morey 2008), R
    Rmisc::summarySEwithin().
F12 explain(grouped_by=, neighbours_alike_in_order_of=): AR(1) inside a mixed model, R nlme::lme() with corAR1 or
    corCAR1 (form = ~ order | group); own_slope_for= as the random slope.
S2  chart.draw_shared_circles: a Venn diagram of the values each group holds (matplotlib-venn venn2 / venn3).
S3  table.change_unit_of and numbers.change_unit: SymPy convert_to (lengths, masses, times, speeds, areas,
    volumes) and SciPy convert_temperature (temperatures).
F17 sdata.find_correlation_from(t= | z= | d= | odds_ratio=): R effectsize t_to_r, z_to_r, d_to_r, oddsratio_to_r.

Each expected number is worked out here from the parent package, R or an exact published factor (NIST SP 811),
never from simplydata.
"""

import sys

import numpy as np
import pandas as pd
import pytest

import simplydata as sdata
from simplydata import SimplydataError


def one_row(result):
    return result.as_pandas().iloc[0].to_dict()


def r(code, packages=(), **values):
    from simplydata._r import r_call

    return r_call(code, packages=packages, what="the test's own R check", _cite=False, **values)


def first(value):
    return float(np.atleast_1d(value)[0])


# ---------------------------------------------------------------------------------------------------------------- F17
def test_correlation_from_t_matches_effectsize(needs_r, capsys):
    found = one_row(sdata.find_correlation_from(t=2.31, degrees_of_freedom=28))
    want = r("x <- as.data.frame(effectsize::t_to_r(2.31, 28)); list(r = x$r, low = x$CI_low, high = x$CI_high)",
             packages=("effectsize",))
    assert np.isclose(found["r"], first(want["r"]), rtol=1e-12)
    assert np.isclose(found["95 % CI low"], first(want["low"]), rtol=1e-9)
    assert np.isclose(found["95 % CI high"], first(want["high"]), rtol=1e-9)
    assert found["statistic name"] == "t" and found["statistic"] == 2.31 and found["degrees of freedom"] == 28
    out = capsys.readouterr().out
    assert "effectsize::t_to_r" in out and "t / sqrt(t^2 + df)" in out


def test_correlation_from_t_keeps_its_sign(needs_r):
    found = one_row(sdata.find_correlation_from(t=-2.31, degrees_of_freedom=28))
    assert found["r"] < 0 and found["95 % CI high"] < 0


def test_correlation_from_z_matches_effectsize(needs_r):
    found = one_row(sdata.find_correlation_from(z=2.1, rows=40))
    want = r("x <- as.data.frame(effectsize::z_to_r(2.1, 40)); list(r = x$r, low = x$CI_low, high = x$CI_high)",
             packages=("effectsize",))
    assert np.isclose(found["r"], first(want["r"]), rtol=1e-12)
    assert np.isclose(found["95 % CI low"], first(want["low"]), rtol=1e-9)
    assert np.isclose(found["95 % CI high"], first(want["high"]), rtol=1e-9)
    assert found["rows"] == 40


@pytest.mark.parametrize("given, call", [({"d": 0.5}, "effectsize::d_to_r(0.5)"),
                                         ({"d": -1.2}, "effectsize::d_to_r(-1.2)"),
                                         ({"odds_ratio": 2.0}, "effectsize::oddsratio_to_r(2)"),
                                         ({"odds_ratio": 0.4}, "effectsize::oddsratio_to_r(0.4)")])
def test_correlation_from_d_and_odds_ratio_match_effectsize(needs_r, given, call):
    found = one_row(sdata.find_correlation_from(**given))
    assert np.isclose(found["r"], first(r(call, packages=("effectsize",))), rtol=1e-12)


def test_correlation_from_t_is_the_point_biserial_r(needs_r):
    """Student's sleep data: the t of the equal-spread t-test turned into r equals the correlation of the outcome with
    the 0/1 group column, both from R."""
    want = r("tt <- t.test(extra ~ group, data = sleep, var.equal = TRUE); "
             "list(t = unname(tt$statistic), df = unname(tt$parameter), "
             "r = cor(sleep$extra, as.numeric(sleep$group == '1')))")
    found = one_row(sdata.find_correlation_from(t=first(want["t"]), degrees_of_freedom=first(want["df"])))
    assert np.isclose(abs(found["r"]), abs(first(want["r"])), rtol=1e-12)


@pytest.mark.parametrize("given, words", [
    ({}, "exactly one"),
    ({"t": 2.0, "degrees_of_freedom": 10, "d": 0.5}, "exactly one"),
    ({"t": 2.0}, "degrees_of_freedom="),
    ({"z": 2.0}, "rows="),
    ({"d": 0.5, "rows": 40}, "rows= goes with z="),
    ({"z": 2.0, "rows": 40, "degrees_of_freedom": 10}, "degrees_of_freedom= goes with t="),
    ({"t": 2.0, "degrees_of_freedom": 0}, "above 0"),
    ({"z": 2.0, "rows": 2.5}, "whole number"),
    ({"odds_ratio": 0}, "above 0"),
    ({"d": "big"}, "a number"),
])
def test_correlation_from_stops_with_advice(given, words):
    with pytest.raises(SimplydataError, match=words):
        sdata.find_correlation_from(**given)


# ---------------------------------------------------------------------------------------------------------------- S3
def test_change_unit_of_temperature_matches_scipy(capsys):
    from scipy.constants import convert_temperature

    table = sdata.get_example("weather")
    before = table.as_pandas()["temperature"].to_numpy(dtype=float)
    table.change_unit_of("temperature", from_unit="celsius", to_unit="fahrenheit")
    after = table.as_pandas()["temperature"].to_numpy(dtype=float)
    assert np.allclose(after, convert_temperature(before, "Celsius", "Fahrenheit"), rtol=0, atol=1e-12)
    # NIST SP 811 (2008), 4.2.1.1: t/degF = 1.8 t/degC + 32, exactly
    assert np.allclose(after, before * 1.8 + 32, rtol=0, atol=1e-9)
    out = capsys.readouterr().out
    assert f"{before[0]:g} celsius is" in out and "fahrenheit" in out and "convert_temperature" in out
    table.undo()
    assert np.array_equal(table.as_pandas()["temperature"].to_numpy(dtype=float), before)


def test_change_unit_of_speed_uses_sympy_exact_factor(needs_sympy, capsys):
    table = sdata.get_example("weather")
    before = table.as_pandas()["wind_speed"].to_numpy(dtype=float)
    table.change_unit_of("wind_speed", from_unit="km/h", to_unit="m/s")
    after = table.as_pandas()["wind_speed"].to_numpy(dtype=float)
    assert np.allclose(after, before * 1000 / 3600, rtol=1e-15)  # 1 km/h = 1000 m / 3600 s
    assert "convert_to" in capsys.readouterr().out


@pytest.mark.parametrize("from_unit, to_unit, factor", [
    ("miles", "km", 1.609344),       # NIST SP 811 (2008), B.8: 1 mile (international) = 1.609344 km, exactly
    ("inch", "cm", 2.54),            # 1 inch = 2.54 cm, exactly
    ("feet", "m", 0.3048),           # 1 foot = 0.3048 m, exactly
    ("pounds", "kg", 0.45359237),    # 1 pound (avoirdupois) = 0.45359237 kg, exactly
    ("hours", "minutes", 60.0),
    ("hectares", "m^2", 10000.0),
    ("litres", "ml", 1000.0),
    ("mph", "km/h", 1.609344),
])
def test_numbers_change_unit_matches_nist_exact_factors(needs_sympy, from_unit, to_unit, factor):
    numbers = sdata.number_list([1.0, 2.5, 10.0])
    numbers.change_unit(from_unit=from_unit, to_unit=to_unit)
    assert np.allclose(numbers.as_numpy(), np.array([1.0, 2.5, 10.0]) * factor, rtol=1e-15)


def test_numbers_change_unit_undo():
    numbers = sdata.number_list([0.0, 100.0])
    numbers.change_unit(from_unit="celsius", to_unit="kelvin")
    assert np.allclose(numbers.as_numpy(), [273.15, 373.15])
    numbers.undo()
    assert np.allclose(numbers.as_numpy(), [0.0, 100.0])


def test_change_unit_of_different_kinds_stops_with_units_of_the_same_kind(needs_sympy):
    table = sdata.get_example("weather")
    with pytest.raises(SimplydataError, match=r"(?s)mass.*length.*pound"):
        table.change_unit_of("rain", from_unit="kg", to_unit="m")
    with pytest.raises(SimplydataError, match=r"(?s)temperature.*fahrenheit"):
        table.change_unit_of("temperature", from_unit="celsius", to_unit="km")


def test_change_unit_of_unknown_unit_lists_the_units():
    table = sdata.get_example("weather")
    with pytest.raises(SimplydataError, match=r"(?s)furlong.*celsius"):
        table.change_unit_of("rain", from_unit="furlong", to_unit="m")


def test_change_unit_of_needs_numbers():
    table = sdata.get_example("weather")
    with pytest.raises(SimplydataError, match="numbers"):
        table.change_unit_of("city", from_unit="km", to_unit="m")


def test_change_unit_without_sympy_says_how_to_install(monkeypatch):
    monkeypatch.setitem(sys.modules, "sympy", None)
    numbers = sdata.number_list([1.0])
    with pytest.raises(SimplydataError, match=r"simplydata\[exact\]"):
        numbers.change_unit(from_unit="km", to_unit="m")
    numbers.change_unit(from_unit="celsius", to_unit="fahrenheit")  # SciPy alone
    assert np.allclose(numbers.as_numpy(), [33.8])


# ---------------------------------------------------------------------------------------------------------------- S2
def _numbers_on(ax):
    return sorted(int(t.get_text()) for t in ax.texts if t.get_visible() and t.get_text().strip().isdigit())


def test_shared_circles_two_groups_match_the_sets(needs_venn, capsys):
    table = sdata.get_example("fruit")
    data = table.as_pandas()
    a, b = (set(data.loc[data["shop"] == s, "fruit"]) for s in pd.unique(data["shop"]))
    chart = sdata.chart(table)
    chart.draw_shared_circles("fruit", colour="shop")
    ax = chart._render().axes[0]
    want = sorted([len(a - b), len(b - a), len(a & b)])  # matplotlib-venn writes 0 in an empty part
    assert _numbers_on(ax) == want
    shown = {t.get_text() for t in ax.texts}
    assert set(pd.unique(data["shop"])) <= shown
    assert "matplotlib-venn" in capsys.readouterr().out


def test_shared_circles_three_groups_match_the_sets(needs_venn):
    data = pd.DataFrame({"gene": list("ABCDEFG") + list("CDEHI") + list("AEIJ"),
                         "site": ["river"] * 7 + ["sea"] * 5 + ["lake"] * 4})
    a, b, c = set("ABCDEFG"), set("CDEHI"), set("AEIJ")
    chart = sdata.chart(data)
    chart.draw_shared_circles("gene", colour="site")
    ax = chart._render().axes[0]
    regions = [a - b - c, b - a - c, (a & b) - c, c - a - b, (a & c) - b, (b & c) - a, a & b & c]
    assert _numbers_on(ax) == sorted(len(s) for s in regions)


@pytest.mark.parametrize("groups", [1, 4])
def test_shared_circles_need_two_or_three_groups(needs_venn, groups):
    data = pd.DataFrame({"gene": list("ABCD") * groups, "site": np.repeat([f"s{i}" for i in range(groups)], 4)})
    with pytest.raises(SimplydataError, match="2 or 3 groups"):
        sdata.chart(data).draw_shared_circles("gene", colour="site")._render()


def test_shared_circles_without_matplotlib_venn_say_how_to_install(monkeypatch):
    monkeypatch.setitem(sys.modules, "matplotlib_venn", None)
    with pytest.raises(SimplydataError, match=r"simplydata\[venn\]"):
        sdata.chart(sdata.get_example("fruit")).draw_shared_circles("fruit", colour="shop")._render()


# ---------------------------------------------------------------------------------------------------------------- F8
def _clinic_counts():
    data = sdata.get_example("clinic").as_pandas()
    return data["infected"].astype(str).to_numpy(), data["ward"].astype(str).to_numpy(), \
        data["age_group"].astype(str).to_numpy()


def test_loglinear_analysis_matches_mass_loglm(needs_r, capsys):
    table = sdata.get_example("clinic")
    found = table.compare_counts_of("infected", for_each_group_in=["ward", "age_group"]).as_pandas()
    a, b, c = _clinic_counts()
    want = r("t <- xtabs(~ a + b + c); "
             "m3 <- MASS::loglm(~ a * b * c, data = t, eps = 1e-10, iter = 1000); "
             "m2 <- MASS::loglm(~ (a + b + c)^2, data = t, eps = 1e-10, iter = 1000); "
             "x <- anova(m2, m3); list(chi = x[2, 'Delta(Dev)'], df = x[2, 'Delta(df)'], p = x[2, 'P(> Delta(Dev)'])",
             packages=("MASS",), a=a, b=b, c=c)
    three = found.iloc[0]
    assert three["term"] == "infected:ward:age_group"
    assert np.isclose(three["statistic"], first(want["chi"]), rtol=1e-6)
    assert three["degrees of freedom"] == first(want["df"])
    assert np.isclose(three["p-value"], first(want["p"]), rtol=1e-5)
    out = capsys.readouterr().out
    assert "MASS::loglm" in out and "likelihood-ratio" in out


def test_loglinear_two_way_terms_match_r_and_statsmodels(needs_r):
    import statsmodels.api as sm
    import statsmodels.formula.api as smf

    table = sdata.get_example("clinic")
    found = table.compare_counts_of("infected", for_each_group_in=["ward", "age_group"]).as_pandas()
    a, b, c = _clinic_counts()
    cells = pd.DataFrame({"a": a, "b": b, "c": c}).value_counts().rename("n").reset_index()
    full = pd.MultiIndex.from_product([sorted(set(a)), sorted(set(b)), sorted(set(c))], names=["a", "b", "c"])
    cells = cells.set_index(["a", "b", "c"]).reindex(full, fill_value=0).reset_index()
    base = smf.glm("n ~ (a + b + c)**2", data=cells, family=sm.families.Poisson()).fit()
    rows = found.set_index("term")
    if len(found) > 1:  # the three-way term did not matter, so each two-way term was tested
        for term, without in [("infected:ward", "n ~ (a + b + c)**2 - a:b"),
                              ("infected:age_group", "n ~ (a + b + c)**2 - a:c"),
                              ("ward:age_group", "n ~ (a + b + c)**2 - b:c")]:
            reduced = smf.glm(without, data=cells, family=sm.families.Poisson()).fit()
            assert np.isclose(rows.loc[term, "statistic"], reduced.deviance - base.deviance, rtol=1e-5, atol=1e-8)
            want = r(f"t <- xtabs(~ a + b + c); m2 <- MASS::loglm(~ (a + b + c)^2, data = t, eps = 1e-10, "
                     f"iter = 1000); m1 <- MASS::loglm({without.replace('n ', '').replace('**', '^')}, data = t, "
                     "eps = 1e-10, iter = 1000); x <- anova(m1, m2); list(chi = x[2, 'Delta(Dev)'], "
                     "p = x[2, 'P(> Delta(Dev)'])", packages=("MASS",), a=a, b=b, c=c)
            assert np.isclose(rows.loc[term, "statistic"], first(want["chi"]), rtol=1e-6)
            assert np.isclose(rows.loc[term, "p-value"], first(want["p"]), rtol=1e-5)


def test_loglinear_matches_hair_eye_colour(needs_r):
    """R HairEyeColor, the classic three-way table (Snee 1974): the three-way term does not matter, and every
    two-way term is tested against the model with all two-way terms."""
    want = r("t <- as.data.frame(HairEyeColor); list(hair = as.character(rep(t$Hair, t$Freq)), "
             "eye = as.character(rep(t$Eye, t$Freq)), sex = as.character(rep(t$Sex, t$Freq)))")
    data = {k: list(np.asarray(v).astype(str)) for k, v in want.items()}
    found = sdata.table(data).compare_counts_of("hair", for_each_group_in=["eye", "sex"]).as_pandas()
    check = r("t <- HairEyeColor; m3 <- MASS::loglm(~ Hair * Eye * Sex, data = t, eps = 1e-10, iter = 1000); "
              "m2 <- MASS::loglm(~ (Hair + Eye + Sex)^2, data = t, eps = 1e-10, iter = 1000); "
              "m1 <- MASS::loglm(~ (Hair + Eye + Sex)^2 - Eye:Sex, data = t, eps = 1e-10, iter = 1000); "
              "list(three = anova(m2, m3)[2, 'Delta(Dev)'], es = anova(m1, m2)[2, 'Delta(Dev)'])", packages=("MASS",))
    rows = found.set_index("term")
    assert np.isclose(rows.loc["hair:eye:sex", "statistic"], first(check["three"]), rtol=1e-6)
    assert np.isclose(rows.loc["eye:sex", "statistic"], first(check["es"]), rtol=1e-6)


def test_loglinear_stops_with_cells_and_other_options():
    table = sdata.get_example("clinic")
    with pytest.raises(SimplydataError, match=r'show="cells".*two columns'):
        table.compare_counts_of("infected", for_each_group_in=["ward", "age_group"], show="cells")
    with pytest.raises(SimplydataError, match="test_method="):
        table.compare_counts_of("infected", for_each_group_in=["ward", "age_group"], test_method="fisher")
    with pytest.raises(SimplydataError, match="different columns"):
        table.compare_counts_of("infected", for_each_group_in=["ward", "infected"])


# ---------------------------------------------------------------------------------------------------------------- F10
def _bar_halves(ax):
    container = ax.containers[-1]
    segs = container.lines[2][0].get_segments()
    return np.array([(s[1][1] - s[0][1]) / 2 for s in segs]), np.array([(s[1][1] + s[0][1]) / 2 for s in segs])


@pytest.mark.parametrize("kind, column", [("confidence interval", "ci"), ("standard error", "se")])
def test_within_subject_error_bars_match_rmisc(needs_r, capsys, kind, column):
    table = sdata.get_example("marks")
    chart = sdata.chart(table)
    chart.draw_dots(x="subject", y="marks").draw_error_bars(kind, matched_by="name")
    halves, middles = _bar_halves(chart._render().axes[0])
    data = table.as_pandas()
    want = r("d <- data.frame(y = y, s = factor(s, levels = unique(s)), id = factor(id)); "
             "w <- Rmisc::summarySEwithin(d, measurevar = 'y', withinvars = 's', idvar = 'id'); "
             f"w <- w[match(levels(d$s), w$s), ]; list(half = w${column}, mid = w$y)", packages=("Rmisc",),
             y=data["marks"].to_numpy(dtype=float), s=data["subject"].to_numpy(dtype=str),
             id=data["name"].to_numpy(dtype=str))
    assert np.allclose(halves, np.asarray(want["half"], dtype=float), rtol=1e-9)
    assert np.allclose(middles, np.asarray(want["mid"], dtype=float), rtol=1e-9)
    out = capsys.readouterr().out
    assert "Cousineau" in out and "Morey" in out and "Rmisc::summarySEwithin" in out


def test_within_subject_error_bars_on_sleep_data(needs_r):
    want = r("w <- Rmisc::summarySEwithin(sleep, measurevar = 'extra', withinvars = 'group', idvar = 'ID'); "
             "list(ci = w$ci, extra = sleep$extra, group = as.character(sleep$group), id = as.character(sleep$ID))",
             packages=("Rmisc",))
    table = sdata.table({"extra": list(np.asarray(want["extra"], dtype=float)),
                         "group": list(np.asarray(want["group"]).astype(str)),
                         "ID": list(np.asarray(want["id"]).astype(str))})
    chart = sdata.chart(table)
    chart.draw_dots(x="group", y="extra").draw_error_bars("confidence interval", matched_by="ID")
    halves, _ = _bar_halves(chart._render().axes[0])
    assert np.allclose(halves, np.asarray(want["ci"], dtype=float), rtol=1e-9)


def test_within_subject_error_bars_stop_with_advice():
    table = sdata.get_example("marks")
    with pytest.raises(SimplydataError, match="standard error"):
        sdata.chart(table).draw_dots(x="subject", y="marks").draw_error_bars("standard deviation", matched_by="name")
    with pytest.raises(SimplydataError, match="column"):
        sdata.chart(table).draw_dots(x="subject", y="marks").draw_error_bars(column="marks", matched_by="name")
    with pytest.raises(SimplydataError, match="nmae"):
        sdata.chart(table).draw_dots(x="subject", y="marks").draw_error_bars("standard error", matched_by="nmae")


def test_within_subject_error_bars_need_every_subject_at_every_x(needs_r):
    data = sdata.get_example("marks").as_pandas()
    gap = data.drop(index=data.index[0])  # Asha has no Maths mark
    with pytest.raises(SimplydataError, match=r'"Asha".*"Maths"'):
        sdata.chart(gap).draw_dots(x="subject", y="marks").draw_error_bars("standard error",
                                                                           matched_by="name")._render()


# ---------------------------------------------------------------------------------------------------------------- F12
def _culture():
    data = sdata.get_example("culture").as_pandas()
    return data["density"].to_numpy(dtype=float), data["hour"].to_numpy(dtype=float), data["flask"].astype(str)


def test_ar1_inside_mixed_model_matches_nlme(needs_r, capsys):
    table = sdata.get_example("culture")
    found = table.explain("density", using=["hour"], grouped_by="flask",
                          neighbours_alike_in_order_of="hour").as_pandas().set_index("term")
    y, hour, flask = _culture()
    want = r("d <- data.frame(y = y, x = x, h = h, g = factor(g)); "
             "m <- nlme::lme(y ~ x, random = ~ 1 | g, data = d, correlation = nlme::corAR1(form = ~ h | g), "
             "method = 'REML'); tt <- summary(m)$tTable; "
             "list(b = unname(tt[, 1]), p = unname(tt[, 5]), "
             "phi = unname(coef(m$modelStruct$corStruct, unconstrained = FALSE)))",
             packages=("nlme",), y=y, x=hour, h=hour - hour.min() + 1, g=flask.to_numpy())
    assert np.isclose(found.loc["(intercept)", "estimate"], first(want["b"]), rtol=1e-6)
    assert np.isclose(found.loc["hour", "estimate"], np.asarray(want["b"])[1], rtol=1e-6)
    assert np.isclose(found.loc["hour", "p-value"], np.asarray(want["p"])[1], rtol=1e-5)
    assert np.isclose(found.loc['correlation of neighbours in "hour" order', "estimate"], first(want["phi"]),
                      rtol=1e-5)
    out = capsys.readouterr().out
    assert "nlme::lme" in out and "corAR1(form = ~ hour | flask)" in out


def test_ar1_inside_mixed_model_with_own_slope(needs_r):
    table = sdata.get_example("culture")
    found = table.explain("density", using=["hour"], grouped_by="flask", own_slope_for="hour",
                          neighbours_alike_in_order_of="hour").as_pandas().set_index("term")
    y, hour, flask = _culture()
    want = r("d <- data.frame(y = y, x = x, h = h, g = factor(g)); "
             "m <- nlme::lme(y ~ x, random = ~ x | g, data = d, correlation = nlme::corAR1(form = ~ h | g), "
             "method = 'REML'); list(b = unname(nlme::fixef(m)), "
             "phi = unname(coef(m$modelStruct$corStruct, unconstrained = FALSE)))",
             packages=("nlme",), y=y, x=hour, h=hour - hour.min() + 1, g=flask.to_numpy())
    assert np.isclose(found.loc["hour", "estimate"], np.asarray(want["b"])[1], rtol=1e-5)
    assert np.isclose(found.loc['correlation of neighbours in "hour" order', "estimate"], first(want["phi"]),
                      rtol=1e-4)


def test_ar1_inside_mixed_model_uneven_gaps_use_corcar1(needs_r, capsys):
    data = sdata.get_example("culture").as_pandas()
    data = data[~data["hour"].isin([3, 7])]  # uneven gaps
    y = data["density"].to_numpy(dtype=float)
    found = sdata.table(data).explain("density", using=["hour"], grouped_by="flask",
                                      neighbours_alike_in_order_of="hour").as_pandas().set_index("term")
    want = r("d <- data.frame(y = y, h = h, g = factor(g)); "
             "m <- nlme::lme(y ~ h, random = ~ 1 | g, data = d, correlation = nlme::corCAR1(form = ~ h | g), "
             "method = 'REML'); list(b = unname(nlme::fixef(m)), "
             "phi = unname(coef(m$modelStruct$corStruct, unconstrained = FALSE)))",
             packages=("nlme",), y=y, h=data["hour"].to_numpy(dtype=float), g=data["flask"].astype(str).to_numpy())
    assert np.isclose(found.loc["hour", "estimate"], np.asarray(want["b"])[1], rtol=1e-5)
    assert "corCAR1" in capsys.readouterr().out


def test_ar1_inside_mixed_model_stops_with_advice():
    table = sdata.get_example("culture")
    with pytest.raises(SimplydataError, match="repeated"):
        sdata.table({"y": [1.0, 2, 3, 4, 5, 6], "t": [1, 1, 2, 1, 2, 3], "g": list("aaabbb")}).explain(
            "y", using=["t"], grouped_by="g", neighbours_alike_in_order_of="t")
    with pytest.raises(SimplydataError, match="spread_changes_with="):
        table.explain("density", using=["hour"], grouped_by="flask", spread_changes_with="hour")
