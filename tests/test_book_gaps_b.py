"""Book gaps, batch B (design BOOK_GAPS_DESIGN_2026-12-17, approved by Manish 2026-12-17).

F8  compare_counts_of(column, for_each_group_in=[two or more columns]): the hierarchical loglinear analysis, R
    MASS::loglm() and anova() of nested fits (checked against statsmodels GLM Poisson deviances).
F10 chart.draw_error_bars(..., matched_by=): within-subject error bars (Cousineau 2005, Morey 2008), R
    Rmisc::summarySEwithin().
F12 explain(grouped_by=, neighbours_alike_in_order_of=): AR(1) inside a mixed model, R nlme::lme() with corAR1 or
    corCAR1 (form = ~ order | group); own_slope_for= as the random slope.
S2  chart.draw_shared_circles: a Venn diagram of the values each group holds (matplotlib-venn venn2 / venn3).
S3  table.change_unit_in and numbers.change_unit: SymPy convert_to (lengths, masses, times, speeds, areas,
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


def test_correlation_from_says_which_formula_and_what_it_assumes(needs_r, capsys):
    """Review fix (F17): effectsize's z / sqrt(z^2 + n) is named against Rosenthal's z / sqrt(N) (z = 2.1, N = 40:
    0.315 against 0.332, the larger one Rosenthal's); the odds-ratio note names the logistic assumption (Chinn 2000)."""
    found = one_row(sdata.find_correlation_from(z=2.1, rows=40))
    out = capsys.readouterr().out
    assert np.isclose(found["r"], 2.1 / np.sqrt(2.1 ** 2 + 40), rtol=1e-12)  # effectsize's form, 0.315
    assert round(found["r"], 3) == 0.315 and round(2.1 / np.sqrt(40), 3) == 0.332  # the numbers the note gives
    assert "Rosenthal" in out and "z / sqrt(rows)" in out and "slightly larger r" in out
    assert "0.332 against 0.315" in out
    sdata.find_correlation_from(odds_ratio=2.0)
    out = capsys.readouterr().out
    assert "logistic distribution" in out and "Chinn 2000" in out and "same size" in out
    sdata.find_correlation_from(d=0.5)
    assert "same size" in capsys.readouterr().out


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
def test_change_unit_in_temperature_matches_scipy(capsys):
    from scipy.constants import convert_temperature

    table = sdata.get_example("weather")
    before = table.as_pandas()["temperature"].to_numpy(dtype=float)
    table.change_unit_in("temperature", to="fahrenheit", recorded_in="celsius")
    after = table.as_pandas()["temperature"].to_numpy(dtype=float)
    assert np.allclose(after, convert_temperature(before, "Celsius", "Fahrenheit"), rtol=0, atol=1e-12)
    # NIST SP 811 (2008), 4.2.1.1: t/degF = 1.8 t/degC + 32, exactly
    assert np.allclose(after, before * 1.8 + 32, rtol=0, atol=1e-9)
    out = capsys.readouterr().out
    # review fix: the units as words for one or more ("degrees Celsius"), 10 significant digits
    assert (f"{before[0]:.10g} degrees Celsius is {after[0]:.10g} degrees Fahrenheit" in out
            and "convert_temperature" in out)
    table.undo()
    assert np.array_equal(table.as_pandas()["temperature"].to_numpy(dtype=float), before)


def test_change_unit_in_speed_uses_sympy_exact_factor(needs_sympy, capsys):
    table = sdata.get_example("weather")
    before = table.as_pandas()["wind_speed"].to_numpy(dtype=float)
    table.change_unit_in("wind_speed", to="m/s", recorded_in="km/h")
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
    numbers.change_unit(to=to_unit, recorded_in=from_unit)
    assert np.allclose(numbers.as_numpy(), np.array([1.0, 2.5, 10.0]) * factor, rtol=1e-15)


def test_numbers_change_unit_undo():
    numbers = sdata.number_list([0.0, 100.0])
    numbers.change_unit(to="kelvin", recorded_in="celsius")
    assert np.allclose(numbers.as_numpy(), [273.15, 373.15])
    numbers.undo()
    assert np.allclose(numbers.as_numpy(), [0.0, 100.0])


def test_change_unit_in_different_kinds_stops_with_units_of_the_same_kind(needs_sympy):
    table = sdata.get_example("weather")
    with pytest.raises(SimplydataError, match=r"(?s)mass.*length.*pound"):
        table.change_unit_in("rain", to="m", recorded_in="kg")
    with pytest.raises(SimplydataError, match=r"(?s)temperature.*fahrenheit"):
        table.change_unit_in("temperature", to="km", recorded_in="celsius")


def test_change_unit_in_unknown_unit_lists_the_units():
    table = sdata.get_example("weather")
    with pytest.raises(SimplydataError, match=r"(?s)furlong.*celsius"):
        table.change_unit_in("rain", to="m", recorded_in="furlong")


def test_change_unit_in_needs_numbers():
    table = sdata.get_example("weather")
    with pytest.raises(SimplydataError, match="numbers"):
        table.change_unit_in("city", to="m", recorded_in="km")


def test_change_unit_without_sympy_says_how_to_install(monkeypatch):
    monkeypatch.setitem(sys.modules, "sympy", None)
    numbers = sdata.number_list([1.0])
    with pytest.raises(SimplydataError, match=r"simplydata\[exact\]"):
        numbers.change_unit(to="m", recorded_in="km")
    numbers.change_unit(to="fahrenheit", recorded_in="celsius")  # SciPy alone
    assert np.allclose(numbers.as_numpy(), [33.8])


def test_change_unit_says_one_mile_and_the_decimal_factor(needs_sympy, capsys):
    """Review fix (S3): "1 mile" not "1 miles", the example to 10 digits, and the exact factor as a decimal too."""
    sdata.number_list([1.0, 2.0]).change_unit(to="km", recorded_in="miles")
    out = capsys.readouterr().out
    assert "For example 1 mile is 1.609344 km." in out  # NIST SP 811: 1 mile = 1.609344 km exactly
    assert "25146/15625 (= 1.609344)" in out
    assert "now in km (they were in miles)" in out
    sdata.number_list([2.0]).change_unit(to="feet", recorded_in="yards")
    assert "For example 2 yards is 6 feet." in capsys.readouterr().out
    sdata.number_list([1.0]).change_unit(to="m/s", recorded_in="km/h")
    assert "5/18 (about 0.2777777778)" in capsys.readouterr().out


@pytest.mark.parametrize("written", ["Mm", "MM", "KM", "Kg", "M", "H"])
def test_change_unit_keeps_the_letter_case_of_symbols(needs_sympy, written):
    """Review fix (S3): "Mm" is a megametre, not "mm" (old code: lower-cased to mm, a factor of 10^9 out, silently)."""
    with pytest.raises(SimplydataError, match=r"(?s)letter case.*Did you mean"):
        sdata.number_list([1.0]).change_unit(to="m", recorded_in=written)


@pytest.mark.parametrize("written, factor", [("Miles", 1609.344), ("MILES", 1609.344), ("mm", 0.001),
                                             ("Kilometres", 1000.0), ("FT", 0.3048)])
def test_change_unit_reads_unit_words_in_any_case(needs_sympy, written, factor):
    numbers = sdata.number_list([1.0])
    numbers.change_unit(to="m", recorded_in=written)
    assert np.allclose(numbers.as_numpy(), [factor], rtol=1e-15)


def test_change_unit_reads_litre_symbols_and_temperature_letters(needs_sympy):
    numbers = sdata.number_list([1.0])
    numbers.change_unit(to="mL", recorded_in="L")
    assert np.allclose(numbers.as_numpy(), [1000.0])
    numbers = sdata.number_list([100.0])
    numbers.change_unit(to="F", recorded_in="C")
    assert np.allclose(numbers.as_numpy(), [212.0])


def test_change_unit_in_temperature_says_how_to_change_differences(capsys):
    """Review fix (S3): readings move their zero point; a column of differences is multiplied by SciPy's size of one
    degree (1.8 for celsius into fahrenheit, NIST SP 811) with existing words."""
    table = sdata.get_example("weather")
    table.change_unit_in("temperature", to="fahrenheit", recorded_in="celsius")
    out = capsys.readouterr().out
    assert "differences" in out and 'table.change_column("rise", by_multiplying=1.8)' in out
    assert "numbers.times(1.8)" in out
    rise = sdata.number_list([2.0])
    rise.times(1.8)  # the advice, followed: a rise of 2 celsius is a rise of 3.6 fahrenheit
    assert np.allclose(rise.as_numpy(), [3.6])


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


def test_shared_circles_count_groups_after_leaving_out_empty_cells(needs_venn):
    """Review NICE 18: a group whose values are all empty is not a circle (old code: it passed the count and drew a
    circle of 0)."""
    data = pd.DataFrame({"gene": list("ABCD") + list("CDEF") + [None] * 3,
                         "site": ["river"] * 4 + ["sea"] * 4 + ["lake"] * 3})
    chart = sdata.chart(data)
    chart.draw_shared_circles("gene", colour="site")
    shown = {t.get_text() for t in chart._render().axes[0].texts}
    assert {"river", "sea"} <= shown and "lake" not in shown
    with pytest.raises(SimplydataError, match="2 or 3 groups"):
        sdata.chart(data[data["site"] != "sea"]).draw_shared_circles("gene", colour="site")._render()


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
    three = found[found["step"] == "step 1"].iloc[0]
    assert three["term"] == "infected:ward:age_group" and (found["step"] == "step 1").sum() == 1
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
    # review fix: the row count first, so the checks below always run (the three-way term does not matter here, so
    # step 2 tests each two-way term against the model with all of them)
    assert len(found) == 11
    rows = found[found["step"] == "step 2"].set_index("term")
    assert len(rows) == 3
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
    step1 = found[found["step"] == "step 1"].set_index("term")
    step2 = found[found["step"] == "step 2"].set_index("term")
    assert np.isclose(step1.loc["hair:eye:sex", "statistic"], first(check["three"]), rtol=1e-6)
    assert np.isclose(step2.loc["eye:sex", "statistic"], first(check["es"]), rtol=1e-6)


def test_loglinear_stops_with_cells_and_other_options():
    table = sdata.get_example("clinic")
    with pytest.raises(SimplydataError, match=r'show="cells".*two columns'):
        table.compare_counts_of("infected", for_each_group_in=["ward", "age_group"], show="cells")
    with pytest.raises(SimplydataError, match="test_method="):
        table.compare_counts_of("infected", for_each_group_in=["ward", "age_group"], test_method="fisher")
    with pytest.raises(SimplydataError, match="different columns"):
        table.compare_counts_of("infected", for_each_group_in=["ward", "infected"])


# Review fix (F8): true backward elimination, checked step by step against an independent R route: a Poisson GLM
# with stats::drop1(test = "LRT"), whose drop.scope() keeps the hierarchy (main effects are never taken out).
R_ELIMINATION = """
elim <- function(d) {
  t <- as.data.frame(xtabs(~ ., d))
  vars <- names(d)
  ctl <- glm.control(epsilon = 1e-12, maxit = 100)
  m <- glm(as.formula(paste("Freq ~", paste(vars, collapse = "*"))), poisson, data = t, control = ctl)
  step <- numeric(0); term <- character(0); chi <- numeric(0); df <- numeric(0); p <- numeric(0)
  k <- 0
  repeat {
    s <- drop.scope(m); s <- s[grepl(":", s)]
    if (!length(s)) break
    k <- k + 1
    a <- drop1(m, scope = s, test = "LRT")[-1, ]
    step <- c(step, rep(k, nrow(a))); term <- c(term, rownames(a)); chi <- c(chi, a[["LRT"]])
    df <- c(df, a[["Df"]]); p <- c(p, a[["Pr(>Chi)"]])
    j <- which.max(a[["Pr(>Chi)"]])
    if (a[["Pr(>Chi)"]][j] < 0.05) break
    m <- update(m, as.formula(paste(". ~ . -", rownames(a)[j])), control = ctl)
  }
  labels <- attr(terms(m), "term.labels")
  top <- labels[!sapply(labels, function(l) any(sapply(labels, function(o) o != l &&
      all(strsplit(l, ":")[[1]] %in% strsplit(o, ":")[[1]]))))]
  list(step = step, term = term, chi = chi, df = df, p = p, final = top, lrt = deviance(m),
       pearson = sum(residuals(m, type = "pearson")^2), final_df = df.residual(m))
}
"""


def _elimination_matches_r(data, column, groups):
    found = sdata.table(data).compare_counts_of(column, for_each_group_in=groups).as_pandas()
    names = [column] + groups
    want = r(R_ELIMINATION + "d <- data.frame(" + ", ".join(f"{n} = factor({n})" for n in names) + "); elim(d)",
             **{n: np.asarray(data[n], dtype=object) for n in names})
    steps = found[found["step"].str.startswith("step")]
    assert len(steps) == len(np.atleast_1d(want["term"]))
    for k, term, chi, df, p in zip(np.atleast_1d(want["step"]), np.atleast_1d(want["term"]),
                                   np.atleast_1d(want["chi"]), np.atleast_1d(want["df"]), np.atleast_1d(want["p"])):
        mine = steps[(steps["step"] == f"step {int(k)}") & (steps["term"] == str(term))]
        assert len(mine) == 1, (k, term)
        assert np.isclose(mine["statistic"].iloc[0], chi, rtol=1e-6, atol=1e-9)
        assert mine["degrees of freedom"].iloc[0] == df
        assert np.isclose(mine["p-value"].iloc[0], p, rtol=1e-5, atol=1e-12)
    final = found[found["step"] == "model left"]
    kept = set(np.atleast_1d(want["final"]).astype(str))
    assert set(final["term"].iloc[0].split(" + ")) == kept
    if len(final) == 2:
        lrt, pearson = final.iloc[0], final.iloc[1]
        assert lrt["statistic name"] == "likelihood-ratio chi-square"
        assert pearson["statistic name"] == "Pearson chi-square"
        assert np.isclose(lrt["statistic"], first(want["lrt"]), rtol=1e-6)
        assert np.isclose(pearson["statistic"], first(want["pearson"]), rtol=1e-6)
        assert lrt["degrees of freedom"] == first(want["final_df"])
    return found


def test_loglinear_takes_out_one_interaction_at_a_time_clinic(needs_r):
    """clinic: ward:age_group goes at step 2; infected:ward, tested again without it, at step 3 (old code: all
    two-way terms tested once, together, and no final model)."""
    data = sdata.get_example("clinic").as_pandas()[["infected", "ward", "age_group"]].dropna().astype(str)
    found = _elimination_matches_r(data, "infected", ["ward", "age_group"])
    out = found[found["what happened"] == "taken out"]["term"].tolist()
    assert out == ["infected:ward:age_group", "ward:age_group", "infected:ward", "infected:age_group"]
    assert found[found["step"] == "model left"]["term"].iloc[0] == "infected + ward + age_group"


def test_loglinear_final_model_keeps_a_link_and_names_every_column(needs_r, capsys):
    """A made-up table where a and b are linked and c is not: the final model is a:b + c, and its fit against the
    saturated model is R's."""
    cells = {("x", "p", "u"): 20, ("x", "p", "v"): 18, ("x", "q", "u"): 1, ("x", "q", "v"): 2, ("y", "p", "u"): 3,
             ("y", "p", "v"): 4, ("y", "q", "u"): 25, ("y", "q", "v"): 22}
    data = pd.DataFrame([k for k, n in cells.items() for _ in range(n)], columns=["a", "b", "c"])
    found = _elimination_matches_r(data, "a", ["b", "c"])
    assert found[found["step"] == "model left"]["term"].iloc[0] == "a:b + c"
    assert found[(found["step"] == "step 4") & (found["term"] == "a:b")]["what happened"].iloc[0] == "kept"
    out = capsys.readouterr().out
    assert "Model left (the final model): a:b + c." in out and '"c" is in it on its own' in out
    assert "Pearson chi-square" in out
    assert "backward elimination" in out and "simplest model that fits" not in out


def test_loglinear_four_columns_keep_the_hierarchy(needs_r):
    """Four columns: a three-way term can go only while no larger term holds it, and each step matches R drop1."""
    counts = r("set.seed(4); g <- expand.grid(a = c('a1', 'a2'), b = c('b1', 'b2'), c = c('c1', 'c2'), "
               "e = c('e1', 'e2')); mu <- exp(3 + 0.9 * (g$a == 'a2') * (g$b == 'b2') + "
               "0.8 * (g$c == 'c2') * (g$e == 'e2')); "
               "list(a = as.character(g$a), b = as.character(g$b), c = as.character(g$c), e = as.character(g$e), "
               "n = rpois(16, mu))")
    reps = np.asarray(counts["n"], dtype=int)
    data = pd.DataFrame({k: np.repeat(np.asarray(counts[k]).astype(str), reps) for k in "abce"})
    found = _elimination_matches_r(data, "a", ["b", "c", "e"])
    assert set(found[found["step"] == "model left"]["term"].iloc[0].split(" + ")) == {"a:b", "c:e"}


def test_loglinear_joint_tests_match_loglm(needs_r):
    """The K-way and higher joint tests: the model with every interaction of fewer columns against the saturated
    one, R anova() of MASS::loglm() fits."""
    found = sdata.get_example("clinic").compare_counts_of("infected", for_each_group_in=["ward", "age_group"])
    joint = found.as_pandas()
    joint = joint[joint["step"] == "all at once"].set_index("term")
    a, b, c = _clinic_counts()
    want = r("t <- xtabs(~ a + b + c); f <- function(x) MASS::loglm(x, data = t, eps = 1e-10, iter = 1000); "
             "s <- f(~ a * b * c); x3 <- anova(f(~ a:b + a:c + b:c), s); x2 <- anova(f(~ a + b + c), s); "
             "list(chi = c(x3[2, 'Delta(Dev)'], x2[2, 'Delta(Dev)']), df = c(x3[2, 'Delta(df)'], x2[2, 'Delta(df)']))",
             packages=("MASS",), a=a, b=b, c=c)
    got = joint.loc[["all 3-way interactions", "all 2-way and larger interactions"]]
    assert np.allclose(got["statistic"], np.asarray(want["chi"], dtype=float), rtol=1e-6)
    assert np.allclose(got["degrees of freedom"], np.asarray(want["df"], dtype=float))


def test_loglinear_says_when_a_two_column_combination_is_empty(needs_r, capsys):
    """Review NICE 16: an empty margin of two columns gets a note on the degrees of freedom."""
    cells = {("x", "p", "u"): 12, ("x", "p", "v"): 9, ("y", "p", "u"): 7, ("y", "p", "v"): 11, ("y", "q", "u"): 8,
             ("y", "q", "v"): 10}
    data = pd.DataFrame([k for k, n in cells.items() for _ in range(n)], columns=["a", "b", "c"])
    sdata.table(data).compare_counts_of("a", for_each_group_in=["b", "c"])
    assert "a whole combination of a and b is empty" in capsys.readouterr().out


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


def _all_bars(ax):
    """(average, half width) of every error bar on the chart, from every errorbar container, sorted."""
    from matplotlib.container import ErrorbarContainer

    pairs = []
    for container in ax.containers:
        if isinstance(container, ErrorbarContainer):
            for seg in container.lines[2][0].get_segments():
                pairs.append(((seg[1][1] + seg[0][1]) / 2, (seg[1][1] - seg[0][1]) / 2))
    return np.array(sorted(pairs))


def test_within_subject_bars_with_a_between_subjects_colour_match_rmisc(needs_r, capsys):
    """Review fix (F10): colour="class" holds different pupils, so Rmisc's betweenvars; the printout says the bars
    are not for comparing the classes."""
    table = sdata.get_example("marks")
    chart = sdata.chart(table)
    chart.draw_dots(x="subject", y="marks", colour="class").draw_error_bars("confidence interval", matched_by="name")
    got = _all_bars(chart._render().axes[0])
    data = table.as_pandas()
    want = r("d <- data.frame(y = y, s = factor(s), c = factor(c), id = factor(id)); "
             "w <- Rmisc::summarySEwithin(d, measurevar = 'y', betweenvars = 'c', withinvars = 's', idvar = 'id'); "
             "list(mid = w$y, half = w$ci)", packages=("Rmisc",), y=data["marks"].to_numpy(dtype=float),
             s=data["subject"].to_numpy(dtype=str), c=data["class"].to_numpy(dtype=str),
             id=data["name"].to_numpy(dtype=str))
    expected = np.array(sorted(zip(np.asarray(want["mid"], dtype=float), np.asarray(want["half"], dtype=float))))
    assert got.shape == expected.shape and np.allclose(got, expected, rtol=1e-9)
    out = capsys.readouterr().out
    assert '"class" is a between-subjects column' in out and 'not for comparing the "class" groups' in out


def _two_within():
    rng = np.random.default_rng(7)
    rows = [(f"p{i}", t, c, 10 + i + 2 * j + 3 * k + rng.normal()) for i in range(8)
            for j, t in enumerate(["week 0", "week 4", "week 8"]) for k, c in enumerate(["low", "high"])]
    return pd.DataFrame(rows, columns=["person", "week", "dose", "score"])


def test_within_subject_bars_with_a_second_repeated_colour_match_rmisc(needs_r, capsys):
    """Review fix (F10): every person at every week and dose, so dose is a second within column (Rmisc withinvars of
    two columns, Morey's k = 6)."""
    data = _two_within()
    chart = sdata.chart(data)
    chart.draw_dots(x="week", y="score", colour="dose").draw_error_bars("standard error", matched_by="person")
    got = _all_bars(chart._render().axes[0])
    want = r("d <- data.frame(y = y, w = factor(w), k = factor(k), id = factor(id)); "
             "x <- Rmisc::summarySEwithin(d, measurevar = 'y', withinvars = c('w', 'k'), idvar = 'id'); "
             "list(mid = x$y, half = x$se)", packages=("Rmisc",), y=data["score"].to_numpy(dtype=float),
             w=data["week"].to_numpy(dtype=str), k=data["dose"].to_numpy(dtype=str),
             id=data["person"].to_numpy(dtype=str))
    expected = np.array(sorted(zip(np.asarray(want["mid"], dtype=float), np.asarray(want["half"], dtype=float))))
    assert got.shape == (6, 2) and np.allclose(got, expected, rtol=1e-9)
    assert "between-subjects" not in capsys.readouterr().out


def test_within_subject_bars_stop_when_a_whole_combination_is_missing(needs_r):
    """Review fix (F10): nobody has dose "high" at week 8, so Morey's k would be wrong; stop with advice (old code:
    drew bars with the wrong correction)."""
    data = _two_within()
    data = data[~((data["week"] == "week 8") & (data["dose"] == "high"))]
    with pytest.raises(SimplydataError, match=r'(?s)No subject has a value at "week 8" of "week" and "high" of '
                                              r'"dose".*Morey'):
        sdata.chart(data).draw_dots(x="week", y="score", colour="dose").draw_error_bars(
            "standard error", matched_by="person")._render()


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
    # review fix: phi of corCAR1 checked too
    assert np.isclose(found.loc['correlation of neighbours in "hour" order', "estimate"], first(want["phi"]),
                      rtol=1e-4)
    out = capsys.readouterr().out
    assert "corCAR1" in out and "not all the same inside the groups" in out


def test_ar1_inside_mixed_model_aic_and_likelihood_ratio_match_anova(needs_r):
    """Review fix: the AIC rows and the test row against R anova(m0, m) of the two REML fits."""
    table = sdata.get_example("culture")
    found = table.explain("density", using=["hour"], grouped_by="flask",
                          neighbours_alike_in_order_of="hour").as_pandas().set_index("term")
    y, hour, flask = _culture()
    want = r("d <- data.frame(y = y, x = x, h = h, g = factor(g)); "
             "m0 <- nlme::lme(y ~ x, random = ~ 1 | g, data = d, method = 'REML'); "
             "m <- nlme::lme(y ~ x, random = ~ 1 | g, data = d, correlation = nlme::corAR1(form = ~ h | g), "
             "method = 'REML'); a <- anova(m0, m); "
             "list(aic = AIC(m), aic0 = AIC(m0), lr = a$L.Ratio[2], df = a$df[2] - a$df[1], p = a$`p-value`[2])",
             packages=("nlme",), y=y, x=hour, h=hour - hour.min() + 1, g=flask.to_numpy())
    assert np.isclose(found.loc["AIC (REML) of this model", "estimate"], first(want["aic"]), rtol=1e-6)
    assert np.isclose(found.loc["AIC (REML) without this part", "estimate"], first(want["aic0"]), rtol=1e-6)
    test = found.loc["test: with this part against without"]
    assert np.isclose(test["statistic"], first(want["lr"]), rtol=1e-5)
    assert test["degrees of freedom"] == first(want["df"])
    assert np.isclose(test["p-value"], first(want["p"]), rtol=1e-4)


def test_ar1_inside_mixed_model_groups_that_start_later(needs_r):
    """Review fix (F12): every group evenly spaced every 2 hours, half of them starting an hour later. The AR(1) steps
    count from each group's own start (old code: R stopped, repeated positions inside a group)."""
    rng = np.random.default_rng(1)
    h = [0, 2, 4, 6, 8, 10] * 3 + [1, 3, 5, 7, 9, 11] * 3
    g = [x for x in "abc" for _ in range(6)] + [x for x in "def" for _ in range(6)]
    y = list(np.array(h) * 0.5 + rng.normal(size=36))
    found = sdata.table({"y": y, "h": h, "g": g}).explain(
        "y", using=["h"], grouped_by="g", neighbours_alike_in_order_of="h").as_pandas().set_index("term")
    want = r("d <- data.frame(y = y, x = x, g = factor(g)); "
             "d$p <- ave(d$x, d$g, FUN = function(v) (v - min(v)) / 2 + 1); "
             "m <- nlme::lme(y ~ x, random = ~ 1 | g, data = d, correlation = nlme::corAR1(form = ~ p | g), "
             "method = 'REML'); list(b = unname(nlme::fixef(m)), "
             "phi = unname(coef(m$modelStruct$corStruct, unconstrained = FALSE)))",
             packages=("nlme",), y=np.array(y), x=np.array(h, dtype=float), g=np.array(g, dtype=object))
    assert np.isclose(found.loc["h", "estimate"], np.asarray(want["b"])[1], rtol=1e-5)
    assert np.isclose(found.loc['correlation of neighbours in "h" order', "estimate"], first(want["phi"]), rtol=1e-4)


def test_ar1_inside_mixed_model_says_why_no_interval(monkeypatch, capsys, needs_r):
    """Review fix: when R intervals() fails, the printout gives the fuller reason (simulated by emptying its
    interval; the model itself is R's)."""
    from simplydata.table import checking_r

    real = checking_r.lme_ar1

    def no_interval(*args, **kwargs):
        out = real(*args, **kwargs)
        out["phi_low"], out["phi_high"] = np.array([np.nan]), np.array([np.nan])
        return out

    monkeypatch.setattr(checking_r, "lme_ar1", no_interval)
    sdata.get_example("culture").explain("density", using=["hour"], grouped_by="flask",
                                         neighbours_alike_in_order_of="hour")
    out = capsys.readouterr().out
    assert "approximate covariance matrix is not usable" in out and "near 1 or -1" in out


def test_ar1_inside_mixed_model_stops_with_advice():
    table = sdata.get_example("culture")
    with pytest.raises(SimplydataError, match="repeated"):
        sdata.table({"y": [1.0, 2, 3, 4, 5, 6], "t": [1, 1, 2, 1, 2, 3], "g": list("aaabbb")}).explain(
            "y", using=["t"], grouped_by="g", neighbours_alike_in_order_of="t")
    with pytest.raises(SimplydataError, match="spread_changes_with="):
        table.explain("density", using=["hour"], grouped_by="flask", spread_changes_with="hour")
