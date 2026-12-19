"""Book gaps, batch D (design BOOK_GAPS_DESIGN_2026-12-17, approved by Manish 2026-12-17).

F21 compare_shape_to([columns], "normal"): the multivariate normality tests of R MVN (>= 6.0): Henze-Zirkler (the
    default, MVN::hz), Mardia's skewness and kurtosis (MVN::mardia) and Royston's (MVN::royston), the functions
    MVN::mvn(mvn_test=) runs.
F22 find_columns_that_predict(test_method="step by step"): stepwise selection by AIC, R stats::step(direction =
    "both") from the model with every using= column, checked against MASS::stepAIC().
S4  how_many="all sizes" on sdata.list_ways_to_choose and sdata.count_ways_to_choose: the power set, SymPy subsets for
    each size 0 to n, counted by SymPy as 2**n.
S7  formula.find_length_of_curve(between=[a, b]): the length of y = f(x), SymPy line_integrate(1, Curve([x, f(x)])),
    checked against R pracma::arclength().

Each expected number is worked out here from the parent package or R called directly, never from simplydata.
"""

import contextlib
import io
import math

import numpy as np
import pandas as pd
import pytest

import simplydata as sdata
from simplydata import SimplydataError


def r(code, packages=(), **values):
    from simplydata._r import r_call

    return r_call(code, packages=packages, what="the test's own R check", _cite=False, **values)


def first(value):
    return float(np.atleast_1d(value)[0])


def rows_of(result):
    return result.as_pandas().to_dict("records")


def quiet(call, *args, **kwargs):
    with contextlib.redirect_stdout(io.StringIO()):
        return call(*args, **kwargs)


# ---------------------------------------------------------------------------------------------------------------- F21
MVN_R = ("d <- as.data.frame(x); "
         "a <- MVN::mvn(d, mvn_test = test, tidy = FALSE, descriptives = FALSE)$multivariate_normality; "
         "list(test = a$Test, statistic = a$Statistic, p = a$p.value)")


def abilities():
    return sdata.get_example("ability_tests")


def r_mvn(x, test):
    return r(MVN_R, packages=("MVN",), x=np.asarray(x, dtype=float), test=test)


def setosa():
    found = r("d <- iris[iris$Species == 'setosa', 1:4]; list(sl = d[, 1], sw = d[, 2], pl = d[, 3], pw = d[, 4])")
    return pd.DataFrame({k: np.asarray(v, dtype=float) for k, v in found.items()})


def test_joint_shape_henze_zirkler_is_the_default_and_matches_mvn(needs_r, capsys):
    table = abilities()
    found = rows_of(table.compare_shape_to(["x1", "x2", "x3"], "normal"))
    x = table.as_pandas()[["x1", "x2", "x3"]].to_numpy(dtype=float)
    want = r_mvn(x, "hz")
    assert len(found) == 1
    assert found[0]["test"] == "Henze-Zirkler test" and found[0]["statistic name"] == "HZ"
    assert np.isclose(found[0]["statistic"], first(want["statistic"]), rtol=1e-10)
    assert np.isclose(found[0]["p-value"], first(want["p"]), rtol=1e-10)
    assert found[0]["rows"] == len(x)
    out = capsys.readouterr().out
    assert "MVN::hz" in out and "together" in out and "Henze-Zirkler" in out


def test_joint_shape_keeps_every_digit_that_mvn_tidy_rounds(needs_r):
    """MVN::mvn() with its default tidy = TRUE rounds to 3 digits (and writes "<0.001"); simplydata must not."""
    data = setosa()
    found = rows_of(sdata.table(data).compare_shape_to(["sl", "sw", "pl", "pw"], "normal", test_method="royston"))
    want = r_mvn(data.to_numpy(), "royston")
    assert len(found) == 1
    assert np.isclose(found[0]["p-value"], first(want["p"]), rtol=1e-10)
    assert found[0]["p-value"] < 0.001 and found[0]["p-value"] != 0  # tidy = TRUE would give the text "<0.001"
    assert found[0]["statistic"] != round(found[0]["statistic"], 3)


def test_joint_shape_mardia_gives_skewness_and_kurtosis_rows(needs_r, capsys):
    data = setosa()
    found = rows_of(sdata.table(data).compare_shape_to(["sl", "sw", "pl", "pw"], "normal", test_method="mardia"))
    want = r_mvn(data.to_numpy(), "mardia")
    assert len(found) == 2
    assert [row["test"] for row in found] == ["Mardia's skewness test", "Mardia's kurtosis test"]
    for row, stat, p in zip(found, np.atleast_1d(want["statistic"]), np.atleast_1d(want["p"])):
        assert np.isclose(row["statistic"], stat, rtol=1e-10) and np.isclose(row["p-value"], p, rtol=1e-10)
        assert row["rows"] == 50
    out = capsys.readouterr().out
    assert "MVN::mardia" in out and "small-sample" not in out  # 50 rows: no correction


def test_joint_shape_mardia_says_when_the_small_sample_skewness_is_used(needs_r, capsys):
    data = setosa().head(15)
    found = rows_of(sdata.table(data).compare_shape_to(["sl", "sw", "pl"], "normal", test_method="mardia"))
    want = r_mvn(data[["sl", "sw", "pl"]].to_numpy(), "mardia")
    assert len(found) == 2
    assert np.isclose(found[0]["statistic"], np.atleast_1d(want["statistic"])[0], rtol=1e-10)
    assert "small-sample" in capsys.readouterr().out


def test_joint_shape_royston_says_which_column_test_it_joins(needs_r, capsys):
    table = abilities()
    found = rows_of(table.compare_shape_to(["x4", "x5", "x6"], "normal", test_method="royston"))
    want = r_mvn(table.as_pandas()[["x4", "x5", "x6"]].to_numpy(dtype=float), "royston")
    assert len(found) == 1 and found[0]["statistic name"] == "H"
    assert np.isclose(found[0]["statistic"], first(want["statistic"]), rtol=1e-10)
    assert np.isclose(found[0]["p-value"], first(want["p"]), rtol=1e-10)
    out = capsys.readouterr().out
    assert "MVN::royston" in out and "Shapiro-Francia" in out and "Shapiro-Wilk" in out


@pytest.mark.parametrize("given, test", [("hz", "hz"), ("Henze-Zirkler", "hz"), ("henze zirkler", "hz"),
                                         ("MARDIA", "mardia"), ("royston", "royston")])
def test_joint_shape_reads_the_test_names(needs_r, given, test):
    table = abilities()
    found = rows_of(quiet(table.compare_shape_to, ["x1", "x2"], "normal", test_method=given))
    want = r_mvn(table.as_pandas()[["x1", "x2"]].to_numpy(dtype=float), test)
    assert len(found) == len(np.atleast_1d(want["statistic"]))
    assert np.allclose([row["statistic"] for row in found], np.atleast_1d(want["statistic"]), rtol=1e-10)


def test_joint_shape_leaves_out_rows_with_an_empty_cell_and_says_so(needs_r, capsys):
    data = setosa()
    data.loc[[3, 17], "sw"] = np.nan
    data.loc[30, "pl"] = np.nan
    found = rows_of(sdata.table(data).compare_shape_to(["sl", "sw", "pl"], "normal"))
    complete = data[["sl", "sw", "pl"]].dropna().to_numpy()
    assert complete.shape == (47, 3)
    want = r_mvn(complete, "hz")
    assert len(found) == 1 and found[0]["rows"] == 47
    assert np.isclose(found[0]["statistic"], first(want["statistic"]), rtol=1e-10)
    assert "3 rows with an empty cell" in capsys.readouterr().out


@pytest.mark.parametrize("test", ["henze-zirkler", "mardia", "royston"])
def test_joint_shape_does_not_change_with_units_or_column_order(needs_r, test):
    """The three tests do not depend on the units of the columns (shifted and scaled) or their order."""
    data = setosa()
    moved = pd.DataFrame({"pw": data["pw"] * 10 - 3, "pl": data["pl"] * 2.54 + 100, "sw": data["sw"] / 7,
                          "sl": data["sl"] + 1000})
    one = rows_of(quiet(sdata.table(data).compare_shape_to, ["sl", "sw", "pl", "pw"], "normal", test_method=test))
    two = rows_of(quiet(sdata.table(moved).compare_shape_to, ["pw", "pl", "sw", "sl"], "normal", test_method=test))
    assert len(one) == len(two) >= 1
    for a, b in zip(one, two):
        assert np.isclose(a["statistic"], b["statistic"], rtol=1e-8)
        assert np.isclose(a["p-value"], b["p-value"], rtol=1e-8)


def test_joint_shape_p_value_sentence_uses_the_books_words(needs_r, capsys):
    abilities().compare_shape_to(["x1", "x2", "x3"], "normal")
    out = capsys.readouterr().out
    assert "studies like this one" in out and "together" in out


@pytest.mark.parametrize("call, words", [
    (dict(column=["x1"]), "two or more columns"),
    (dict(column=["x1", "x1"]), "twice"),
    (dict(column=["x1", "school"]), "numbers"),
    (dict(column=["x1", "x2"], test_method="shapiro-wilk"), '"henze-zirkler", "mardia", "royston"'),
    (dict(column=["x1", "x2"], test_method="mardai"), 'Did you mean test_method="mardia"'),
    (dict(column=["x1", "x2"], for_each_group_in="school"), 'keep_rows_where("school"'),
    (dict(column=["x1", "x2"], samples=999), "would change nothing"),
    (dict(column=["x1", "x2"], with_seed=2), "would change nothing"),
])
def test_joint_shape_stops_with_advice(call, words):
    with pytest.raises(SimplydataError, match=words.replace("(", r"\(").replace(".", r"\.")):
        abilities().compare_shape_to(shape="normal", **call)


def test_joint_shape_misspelled_test_lists_every_allowed_value():
    with pytest.raises(SimplydataError) as stop:
        abilities().compare_shape_to(["x1", "x2"], "normal", test_method="roysten")
    said = str(stop.value)
    assert 'Did you mean test_method="royston"' in said
    assert all(f'"{v}"' in said for v in ("henze-zirkler", "mardia", "royston"))


def test_joint_shape_needs_more_rows_than_columns():
    data = pd.DataFrame({"a": [1.0, 2.0, 4.0], "b": [3.0, 1.0, 2.0], "c": [5.0, 5.5, 4.0]})
    with pytest.raises(SimplydataError, match="more rows than columns"):
        sdata.table(data).compare_shape_to(["a", "b", "c"], "normal")


def test_joint_shape_royston_stops_above_2000_rows_with_advice():
    rng = np.random.default_rng(1)
    data = pd.DataFrame(rng.normal(size=(2001, 2)), columns=["a", "b"])
    with pytest.raises(SimplydataError, match="2000 rows") as stop:
        sdata.table(data).compare_shape_to(["a", "b"], "normal", test_method="royston")
    assert 'test_method="henze-zirkler"' in str(stop.value)


@pytest.mark.parametrize("test", ["henze-zirkler", "mardia"])
def test_joint_shape_of_a_column_that_is_a_mix_of_others_stops_plainly(test):
    """MVN inverts the spread with solve(tol = 1e-25), which lets this through and gives numbers with no meaning
    (HZ = 16.5 with p = 5e-50, and a negative Mardia skewness, on these data): stop instead."""
    rng = np.random.default_rng(3)
    data = pd.DataFrame(rng.normal(size=(50, 2)), columns=["sl", "sw"])
    data["twice"] = data["sl"] * 2 + data["sw"]
    with pytest.raises(SimplydataError, match="straight-line mix"):
        quiet(sdata.table(data).compare_shape_to, ["sl", "sw", "twice"], "normal", test_method=test)


def test_a_list_with_another_shape_still_shows_one_call_per_column():
    with pytest.raises(SimplydataError, match="compares one column at a time") as stop:
        abilities().compare_shape_to(["x1", "x2"], "gamma")
    assert 'table.compare_shape_to("x1", "gamma")' in str(stop.value)


# ---------------------------------------------------------------------------------------------------------------- F22
SWISS = ["Agriculture", "Examination", "Education", "Catholic", "Infant.Mortality"]


def swiss():
    found = r("d <- datasets::swiss; list(Fertility = d$Fertility, Agriculture = d$Agriculture, Examination = "
              "d$Examination, Education = d$Education, Catholic = d$Catholic, Infant.Mortality = d$Infant.Mortality)")
    return pd.DataFrame({k: np.asarray(v, dtype=float) for k, v in found.items()})


STEP_R = ("m <- {fit}; s <- stats::step(m, direction = 'both', trace = 0); "
          "a <- MASS::stepAIC(m, direction = 'both', trace = FALSE); "
          "list(aic = s$anova$AIC, steps = as.character(s$anova$Step), kept = attr(stats::terms(s), 'term.labels'), "
          "coef = unname(stats::coef(s)), names = names(stats::coef(s)), mass_aic = a$anova$AIC, "
          "mass_kept = attr(stats::terms(a), 'term.labels'), p = unname(summary(s)$coefficients[, 4]))")


def step_rows(found):
    return [row for row in found if row["step"] != "model left"]


def final_rows(found):
    return [row for row in found if row["step"] == "model left"]


def test_step_by_step_matches_r_step_and_mass_stepaic_on_swiss(needs_r, capsys):
    data = swiss()
    found = rows_of(sdata.table(data).find_columns_that_predict("Fertility", using=SWISS, test_method="step by step"))
    want = r("d <- datasets::swiss; " + STEP_R.format(fit="stats::lm(Fertility ~ ., data = d)"), packages=("MASS",))
    steps = step_rows(found)
    assert len(steps) == len(np.atleast_1d(want["aic"])) == 2  # the start and one step (Examination out)
    assert np.allclose([row["AIC"] for row in steps], np.atleast_1d(want["aic"]), rtol=1e-12)
    assert np.allclose([row["AIC"] for row in steps], np.atleast_1d(want["mass_aic"]), rtol=1e-12)
    assert steps[1]["term"] == "Examination" and steps[1]["what happened"] == "taken out"
    final = final_rows(found)
    assert len(final) == 6
    kept = [row["term"] for row in final if row["kept"]]
    assert kept == ["Agriculture", "Education", "Catholic", "Infant.Mortality"]
    assert sorted(kept) == sorted(np.atleast_1d(want["kept"]).tolist()) == sorted(
        np.atleast_1d(want["mass_kept"]).tolist())
    estimates = [row["estimate"] for row in final if row["kept"] is not False]
    assert np.allclose(estimates, np.atleast_1d(want["coef"]), rtol=1e-10)
    p_values = [row["p-value"] for row in final if row["kept"] is not False]
    assert np.allclose(p_values, np.atleast_1d(want["p"]), rtol=1e-8)
    dropped = [row for row in final if row["kept"] is False]
    assert len(dropped) == 1 and math.isnan(dropped[0]["estimate"])
    out = capsys.readouterr().out
    assert "stats::step" in out and 'direction = "both"' in out and "too small" in out and "lasso" in out
    assert 'took out "Examination"' in out


def test_step_by_step_drops_a_group_column_as_one_term(needs_r):
    table = sdata.get_example("school")
    found = rows_of(quiet(table.find_columns_that_predict, "marks", using=["hours", "sleep", "breakfast", "class"],
                          test_method="step by step"))
    d = table.as_pandas().dropna(subset=["marks", "hours", "sleep", "breakfast", "class"])
    assert len(d) == 161
    want = r(STEP_R.format(fit="stats::lm(marks ~ hours + sleep + breakfast + class, data = data.frame(marks, hours, "
                               "sleep, breakfast = factor(breakfast), class = factor(class, levels = c('blue', "
                               "'green', 'red'))))"), packages=("MASS",),
             marks=d["marks"].to_numpy(float), hours=d["hours"].to_numpy(float), sleep=d["sleep"].to_numpy(float),
             breakfast=d["breakfast"].to_numpy(str), **{"class": d["class"].to_numpy(str)})
    final = final_rows(found)
    assert len(final) == 6
    by_term = {row["term"]: row["kept"] for row in final}
    assert by_term["class (green)"] == by_term["class (red)"]  # one term: both groups go or stay together
    kept = sorted({row["term"].split(" (")[0] for row in final if row["kept"]})
    assert kept == sorted(np.atleast_1d(want["kept"]).tolist())
    assert np.allclose([row["AIC"] for row in step_rows(found)], np.atleast_1d(want["aic"]), rtol=1e-12)


def test_step_by_step_yes_or_no_matches_stepaic_on_birth_weights(needs_r, capsys):
    """Venables & Ripley's own example: stepAIC of the logistic model of low birth weight (MASS birthwt)."""
    b = r("b <- MASS::birthwt; list(low = b$low, age = b$age, lwt = b$lwt, race = c('white', 'black', 'other')[b$race], "
          "smoke = b$smoke, ptl = b$ptl, ht = b$ht, ui = b$ui, ftv = b$ftv)", packages=("MASS",))
    data = pd.DataFrame({k: (np.asarray(v, dtype=str) if k == "race" else np.asarray(v, dtype=float))
                         for k, v in b.items()})
    using = ["age", "lwt", "race", "smoke", "ptl", "ht", "ui", "ftv"]
    found = rows_of(sdata.table(data).find_columns_that_predict("low", using=using, outcome="yes or no",
                                                                 test_method="step by step"))
    want = r("b <- MASS::birthwt; b$race <- factor(c('white', 'black', 'other')[b$race], levels = c('black', 'other', "
             "'white')); " + STEP_R.format(fit="stats::glm(low ~ age + lwt + race + smoke + ptl + ht + ui + ftv, "
                                               "family = stats::binomial, data = b)"), packages=("MASS",))
    steps = step_rows(found)
    assert len(steps) == len(np.atleast_1d(want["aic"])) >= 2
    assert np.allclose([row["AIC"] for row in steps], np.atleast_1d(want["aic"]), rtol=1e-10)
    assert np.allclose([row["AIC"] for row in steps], np.atleast_1d(want["mass_aic"]), rtol=1e-10)
    kept = sorted({row["term"].split(" (")[0] for row in final_rows(found) if row["kept"]})
    assert kept == sorted(np.atleast_1d(want["kept"]).tolist())
    out = capsys.readouterr().out
    assert "glm(low ~ " in out and "family = binomial" in out


def test_step_by_step_counts_match_r_step(needs_r):
    w = r("d <- datasets::warpbreaks; list(breaks = d$breaks, wool = as.character(d$wool), "
          "tension = as.character(d$tension))")
    data = pd.DataFrame({"breaks": np.asarray(w["breaks"], float), "wool": np.asarray(w["wool"], str),
                         "tension": np.asarray(w["tension"], str)})
    found = rows_of(quiet(sdata.table(data).find_columns_that_predict, "breaks", using=["wool", "tension"],
                          outcome="counts", test_method="step by step"))
    want = r("d <- datasets::warpbreaks; d$tension <- factor(d$tension, levels = c('H', 'L', 'M')); "
             + STEP_R.format(fit="stats::glm(breaks ~ wool + tension, family = stats::poisson, data = d)"),
             packages=("MASS",))
    steps = step_rows(found)
    assert len(steps) == len(np.atleast_1d(want["aic"]))
    assert np.allclose([row["AIC"] for row in steps], np.atleast_1d(want["aic"]), rtol=1e-10)
    final = [row for row in final_rows(found) if row["kept"] is not False]
    assert np.allclose([row["estimate"] for row in final], np.atleast_1d(want["coef"]), rtol=1e-8)


def test_step_by_step_reads_other_names_and_says_when_nothing_is_taken_out(needs_r, capsys):
    data = swiss()
    found = rows_of(sdata.table(data).find_columns_that_predict("Fertility", using=["Education", "Catholic"],
                                                                 test_method="stepwise"))
    assert len(step_rows(found)) == 1
    assert all(row["kept"] in (True, None) for row in final_rows(found))
    assert "kept every column" in capsys.readouterr().out


@pytest.mark.parametrize("given, words", [
    (dict(with_seed=3), "no random part"),
    (dict(using=["Education"]), "at least two"),
    (dict(test_method="stp by step"), 'Did you mean test_method="step by step"'),
])
def test_step_by_step_stops_with_advice(given, words):
    data = pd.DataFrame({"Fertility": np.arange(20.0), "Education": np.arange(20.0) % 7,
                         "Catholic": np.arange(20.0) % 5})
    options = {"using": ["Education", "Catholic"], "test_method": "step by step", **given}
    with pytest.raises(SimplydataError, match=words):
        sdata.table(data).find_columns_that_predict("Fertility", **options)


# ---------------------------------------------------------------------------------------------------------------- S4
def test_all_sizes_lists_the_power_set_in_sympys_order(needs_sympy, capsys):
    import sympy as sp

    things = ["A", "B", "C"]
    found = sdata.list_ways_to_choose("all sizes", out_of=things).as_pandas()
    want = [tuple(s) for k in range(len(things) + 1) for s in sp.subsets(things, k)]
    assert found.shape == (8, 3) == (len(sp.FiniteSet(*things).powerset()), 3)
    assert list(found.columns) == ["1st", "2nd", "3rd"]
    rows = [tuple(v for v in row if isinstance(v, str)) for row in found.itertuples(index=False)]
    assert rows == want
    assert rows[0] == () and rows[-1] == ("A", "B", "C")
    out = capsys.readouterr().out
    assert "8 ways" in out and "SymPy subsets" in out and "every size" in out


def test_all_sizes_of_a_whole_number(needs_sympy):
    found = quiet(sdata.list_ways_to_choose, "all sizes", out_of=4).as_pandas()
    assert found.shape == (16, 4)
    sizes = found.notna().sum(axis=1).tolist()
    assert sizes == sorted(sizes) and sizes.count(2) == 6  # sizes 0 to 4 in order, 4 choose 2 = 6


def test_all_sizes_keeps_the_100000_way_guard(needs_sympy):
    with pytest.raises(SimplydataError, match="131,072"):
        sdata.list_ways_to_choose("all sizes", out_of=17)


def test_count_all_sizes_is_two_to_the_n(needs_sympy, capsys):
    assert sdata.count_ways_to_choose("all sizes", out_of=10) == 1024
    assert "SymPy" in capsys.readouterr().out
    assert quiet(sdata.count_ways_to_choose, "all sizes", out_of=0) == 1
    assert quiet(sdata.count_ways_to_choose, "all sizes", out_of=200) == 2 ** 200


@pytest.mark.parametrize("call, words", [
    (lambda: sdata.list_ways_to_choose("all size", out_of=["A", "B"]), '"all sizes"'),
    (lambda: sdata.list_ways_to_choose("all sizes", out_of=["A", "B"], with_repeats=True), "endless"),
    (lambda: sdata.count_ways_to_choose("all sizes", 3, out_of=5), '"all sizes" takes'),
    (lambda: sdata.count_ways_to_choose("everything", out_of=5), '"all sizes"'),
])
def test_all_sizes_stops_with_advice(needs_sympy, call, words):
    with pytest.raises(SimplydataError, match=words):
        call()


# ---------------------------------------------------------------------------------------------------------------- S7
def test_length_of_curve_is_sympy_line_integrate(needs_sympy, capsys):
    import sympy as sp

    x, u, v = sp.symbols("x u v")
    found = sdata.formula("x**2").find_length_of_curve(between=[0, 1])
    want = sp.line_integrate(1, sp.Curve([x, x ** 2], (x, 0, 1)), [u, v])
    assert found == pytest.approx(float(want), rel=1e-15)
    assert found == pytest.approx(float((2 * sp.sqrt(5) + sp.asinh(2)) / 4), rel=1e-15)
    out = capsys.readouterr().out
    assert "line_integrate" in out and "asinh(2)/4 + sqrt(5)/2" in out and "1.4789" in out


@pytest.mark.parametrize("text, between, exact", [("2*x + 1", [0, 1], math.sqrt(5)), ("5", [2, 7], 5.0),
                                                  ("t**(3/2)", [0, 1], (13 * math.sqrt(13) - 8) / 27),
                                                  ("sqrt(1 - x**2)", [0, 1], math.pi / 2)])
def test_length_of_curve_known_lengths(needs_sympy, text, between, exact):
    assert quiet(sdata.formula(text).find_length_of_curve, between=between) == pytest.approx(exact, rel=1e-12)


@pytest.mark.parametrize("text, r_fun", [("x**2", "c(t, t^2)"), ("exp(x)", "c(t, exp(t))")])
def test_length_of_curve_matches_pracma_arclength(needs_r, needs_sympy, text, r_fun):
    found = quiet(sdata.formula(text).find_length_of_curve, between=[0, 1])
    want = r(f"pracma::arclength(function(t) {r_fun}, 0, 1, tol = 1e-12)$length", packages=("pracma",))
    assert found == pytest.approx(first(want), rel=1e-8)


def test_length_of_curve_without_an_exact_answer_stops_with_a_call_that_works(needs_sympy):
    import sympy as sp

    with pytest.raises(SimplydataError) as stop:
        quiet(sdata.formula("sin(x)").find_length_of_curve, between=[0, 1])
    said = str(stop.value)
    assert "no exact length" in said and "sdata.find_area_under(" in said
    advised = said.split("sdata.find_area_under(", 1)[1].split(")\n")[0].rstrip(")")
    formula_text = advised.split('"')[1]
    number = quiet(sdata.find_area_under, formula_text, between=[0, 1])
    t = sp.Symbol("t")
    assert number == pytest.approx(float(sp.Integral(sp.sqrt(1 + sp.cos(t) ** 2), (t, 0, 1)).evalf(30)), rel=1e-10)


@pytest.mark.parametrize("text, between, words", [("x*y", [0, 1], "one letter"), ("x**2", None, "between="),
                                                  ("x**2", [1, 0], "low end to the high end")])
def test_length_of_curve_stops_with_advice(needs_sympy, text, between, words):
    with pytest.raises(SimplydataError, match=words):
        quiet(sdata.formula(text).find_length_of_curve, between=between)


# ================================================================================ review fix round (PR #165, 2026-12-19)
# Each test below failed on the code before the fix round (batchD/prefix_src).

# ---------------------------------------------------------------- S7: breaks, real values and corners (findings 1, 2, 7)
@pytest.mark.parametrize("text, between, where", [("1/x", [-1, 1], "x = 0"), ("tan(x)", [0, 3], "pi/2")])
def test_length_of_curve_stops_at_a_break_inside_the_range(needs_sympy, text, between, where):
    """SymPy's line_integrate adds up across the break of 1/x at 0 (1.694, though each half is endlessly long), and the
    no-exact-answer advice for tan(x) on [0, 3] would add up across pi/2 (SciPy: probably divergent). The break is
    found by SymPy continuous_domain, and no number is suggested."""
    with pytest.raises(SimplydataError) as stop:
        quiet(sdata.formula(text).find_length_of_curve, between=between)
    said = str(stop.value)
    assert where in said and "break" in said and "find_area_under" not in said


@pytest.mark.parametrize("text, between", [("sqrt(x)", [-1, 0]), ("log(x)", [-2, -1])])
def test_length_of_curve_never_gives_a_complex_length(needs_sympy, text, between):
    with pytest.raises(SimplydataError, match="no real value"):
        quiet(sdata.formula(text).find_length_of_curve, between=between)


def test_length_of_curve_with_a_complex_answer_from_sympy_stops(needs_sympy):
    """SymPy reads x**(2/3) of a negative x as a complex number, so its "length" on [-1, -0.5] is complex: stop."""
    with pytest.raises(SimplydataError, match="complex"):
        quiet(sdata.formula("x**(2/3)").find_length_of_curve, between=[-1, "-1/2"])


def test_length_of_curve_with_a_corner_inside_gives_the_pieces_that_work(needs_sympy):
    """(x**2)**(1/3) has a sharp point at 0 (its slope runs off there, SymPy continuous_domain of the slope): stop
    and give the two pieces; each piece then has a real length, the same as SciPy quad of the length element."""
    from scipy import integrate

    with pytest.raises(SimplydataError) as stop:
        quiet(sdata.formula("(x**2)**(1/3)").find_length_of_curve, between=[-1, 1])
    said = str(stop.value)
    assert "x = 0" in said and "between=[-1, 0]" in said and "between=[0, 1]" in said
    want = integrate.quad(lambda t: math.sqrt(1 + (2 / 3 * t ** (-1 / 3)) ** 2), 0, 1)[0]
    assert quiet(sdata.formula("(x**2)**(1/3)").find_length_of_curve, between=[0, 1]) == pytest.approx(want, rel=1e-8)
    with pytest.raises(SimplydataError) as left:  # SymPy finds no exact length of the left piece: follow the advice
        quiet(sdata.formula("(x**2)**(1/3)").find_length_of_curve, between=[-1, 0])
    advised = str(left.value).split('sdata.find_area_under("', 1)[1].split('"', 1)[0]
    assert quiet(sdata.find_area_under, advised, between=[-1, 0]) == pytest.approx(want, rel=1e-8)


@pytest.mark.parametrize("text", ["abs(x)", "Piecewise((x, x < 0), (x**2, True))"])
def test_length_of_curve_that_sympy_cannot_check_stops_with_advice(needs_sympy, text):
    """abs(x) gave a raw TypeError (line_integrate left Subs(Derivative(...)))."""
    with pytest.raises(SimplydataError, match="each smooth piece"):
        quiet(sdata.formula(text).find_length_of_curve, between=[-1, 1])


@pytest.mark.parametrize("text, between", [("log(x)", [0, 1]), ("1/(x - 5)", [0, 1]), ("sqrt(x)", [0, 1])])
def test_length_of_curve_still_measures_up_to_an_end_and_away_from_a_break(needs_sympy, text, between):
    """Guards that held before: a curve that only starts at a bad point (log x at 0: endless; sqrt x at 0) and one
    whose break lies outside the range are measured as before."""
    import sympy as sp

    found = quiet(sdata.formula(text).find_length_of_curve, between=between)
    x = sp.Symbol("x")
    want = sp.line_integrate(1, sp.Curve([x, sp.sympify(text)], (x, *between)), sp.symbols("u v"))
    assert found == pytest.approx(float(want)) if want != sp.oo else found == math.inf


# ---------------------------------------------------------------- S4: huge counts (finding 11)
@pytest.mark.parametrize("call, want", [
    (lambda: sdata.count_ways_to_choose("all sizes", out_of=20000), lambda: 2 ** 20000),
    (lambda: sdata.count_ways_to_choose(10000, out_of=20000), lambda: math.comb(20000, 10000)),
    (lambda: sdata.count_ways_to_order(10000, out_of=20000), lambda: math.perm(20000, 10000)),
])
def test_a_count_too_long_to_print_still_comes_back_exactly(needs_sympy, call, want, capsys):
    assert call() == want()
    out = capsys.readouterr().out
    assert "digits" in out and "too long to print" in out


# ---------------------------------------------------------------- F21: a constant column, units, words (findings 3, 8, 9)
@pytest.mark.parametrize("test", ["henze-zirkler", "mardia", "royston"])
def test_joint_shape_of_a_column_with_one_value_says_so(test):
    rng = np.random.default_rng(5)
    data = pd.DataFrame(rng.normal(size=(60, 2)), columns=["a", "b"])
    data["k"] = 3.0
    with pytest.raises(SimplydataError, match=r'"k" has the same value \(3\) in every row') as stop:
        quiet(sdata.table(data).compare_shape_to, ["a", "b", "k"], "normal", test_method=test)
    assert "straight-line mix" not in str(stop.value) and "R stopped" not in str(stop.value)


@pytest.mark.parametrize("test", ["henze-zirkler", "mardia", "royston"])
def test_joint_shape_rank_guard_does_not_depend_on_units(needs_r, test):
    """a in tens of millions and b in ten-millionths are not a straight-line mix: the rank guard (on the columns put on
    one scale) lets them through. MVN then either gives the answer of the same columns in plain units, or its own
    solve() calls the spread singular; that stops with advice on the units, never "straight-line mix" or a raw R error."""
    rng = np.random.default_rng(7)
    z = rng.normal(size=(60, 2))
    scaled = pd.DataFrame({"a": z[:, 0] * 1e7, "b": z[:, 1] / 1e7})
    plain = pd.DataFrame({"a": z[:, 0], "b": z[:, 1]})
    want = rows_of(quiet(sdata.table(plain).compare_shape_to, ["a", "b"], "normal", test_method=test))
    try:
        found = rows_of(quiet(sdata.table(scaled).compare_shape_to, ["a", "b"], "normal", test_method=test))
    except SimplydataError as stop:
        said = str(stop)
        assert "units" in said and "one of them is a straight-line mix" not in said and "R stopped" not in said
    else:
        assert [row["p-value"] for row in found] == pytest.approx([row["p-value"] for row in want], rel=1e-6)


def test_joint_shape_stop_words_read_well():
    rng = np.random.default_rng(3)
    data = pd.DataFrame(rng.normal(size=(50, 2)), columns=["sl", "sw"])
    data["twice"] = data["sl"] * 2 + data["sw"]
    with pytest.raises(SimplydataError) as stop:
        quiet(sdata.table(data).compare_shape_to, ["sl", "sw", "twice"], "normal", test_method="mardia")
    assert str(stop.value).startswith("Mardia's test cannot") and "The Mardia's" not in str(stop.value)


def test_joint_shape_result_lines_name_the_whole_test(needs_r, capsys):
    abilities().compare_shape_to(["x4", "x5", "x6"], "normal", test_method="royston")
    out = capsys.readouterr().out
    assert "  Royston's test: H = " in out and "  Royston's: " not in out


def test_joint_shape_small_sample_note_cites_a_source_with_a_reference(needs_r, capsys):
    sdata.table(setosa().head(15)).compare_shape_to(["sl", "sw", "pl"], "normal", test_method="mardia")
    assert "Korkmaz et al. 2014" in capsys.readouterr().out


# ---------------------------------------------------------------- the other names of "normal" (findings 6, 14)
@pytest.mark.parametrize("alias", ["gaussian", "bell", "Gaussian"])
def test_other_names_of_normal_test_a_list_together_like_normal(needs_r, alias):
    table = abilities()
    by_alias = rows_of(quiet(table.compare_shape_to, ["x1", "x2", "x3"], alias))
    by_normal = rows_of(quiet(table.compare_shape_to, ["x1", "x2", "x3"], "normal"))
    assert by_alias == by_normal


@pytest.mark.parametrize("alias", ["gaussian", "bell", "norm"])
def test_other_names_of_normal_run_the_same_one_column_test(alias):
    table = sdata.get_example("school")
    by_alias = rows_of(quiet(table.compare_shape_to, "marks", alias))
    by_normal = rows_of(quiet(table.compare_shape_to, "marks", "normal"))
    assert by_alias == by_normal and by_alias[0]["test"] == "Shapiro-Wilk test"


# ---------------------------------------------------------------- F22: names and interactions (findings 4, 5)
def test_step_by_step_rows_use_the_loglinear_names(needs_r):
    found = rows_of(quiet(sdata.table(swiss()).find_columns_that_predict, "Fertility", using=SWISS,
                          test_method="step by step"))
    start = found[0]
    assert (start["step"], start["term"]) == ("start", "all columns")
    assert start["what happened"] is None or (isinstance(start["what happened"], float)
                                              and math.isnan(start["what happened"]))
    assert {row["step"] for row in found[2:]} == {"model left"} and len(found[2:]) == 6
    assert "final model" not in {row["step"] for row in found}


def test_step_by_step_with_an_interaction_matches_r_step_and_reads_well(needs_r, capsys):
    table = sdata.get_example("school")
    found = rows_of(table.find_columns_that_predict("marks", using=["hours*breakfast", "sleep"],
                                                    test_method="step by step"))
    d = table.as_pandas().dropna(subset=["marks", "hours", "sleep", "breakfast"])
    want = r(STEP_R.format(fit="stats::lm(marks ~ hours * breakfast + sleep, data = data.frame(marks, hours, sleep, "
                               "breakfast = factor(breakfast)))"), packages=("MASS",),
             marks=d["marks"].to_numpy(float), hours=d["hours"].to_numpy(float), sleep=d["sleep"].to_numpy(float),
             breakfast=d["breakfast"].to_numpy(str))
    steps = [row for row in found if row["step"] != "model left"]
    assert np.allclose([row["AIC"] for row in steps], np.atleast_1d(want["aic"]), rtol=1e-12)
    assert steps[1]["term"] == "hours : breakfast" and steps[1]["what happened"] == "taken out"
    out = capsys.readouterr().out
    assert '""' not in out
    assert "4 terms to choose from (3 columns and 1 interaction)" in out
    assert 'took out the interaction of "hours" and "breakfast"' in out
    assert "kept 3 of 4 terms" in out


# ---------------------------------------------------------------- S7: the same SymPy path every time (PR #165 CI)
def test_length_of_curve_fixes_sympys_random_path_first(needs_sympy, monkeypatch):
    """SymPy's integration tries random points, and the helper process keeps their state from earlier jobs: exp(x) on
    [0, 1] took 0.3 s or 2.8 s with SymPy's seed, and once on a slow CI runner ran past the 60-second limit. The word
    sets SymPy's own seed (sympy.core.random.seed(0)) before its first SymPy call, so its path does not depend on what
    ran before."""
    from sympy.core import random as sympy_random

    from simplydata import _time_limit

    calls = []
    real = _time_limit.run_with_time_limit

    def spy(call, *values, **named):
        calls.append((call, values))
        return real(call, *values, **named)

    monkeypatch.setattr(_time_limit, "run_with_time_limit", spy)
    quiet(sdata.formula("exp(x)").find_length_of_curve, between=[0, 1])
    assert calls[0] == (sympy_random.seed, (0,))
    assert any(getattr(call, "__name__", "") == "line_integrate" for call, _ in calls)


def test_length_of_curve_case_of_the_reliability_study_is_quick(needs_sympy):
    """The reliability-study case (x**(3/2) and exp(x) on [0, 1]) takes about 2 s here; a third of the time limit is
    the bar, so a slow SymPy path shows up here before it reaches the limit."""
    import time

    from simplydata import _time_limit

    started = time.monotonic()
    quiet(sdata.formula("x**(3/2)").find_length_of_curve, between=[0, 1])
    quiet(sdata.formula("exp(x)").find_length_of_curve, between=[0, 1])
    assert time.monotonic() - started < _time_limit.TIME_LIMIT / 3


# ------------------------------------------------------- review of PR #167: the limit of the power set, and the words
# of a large p-value ("the data cannot tell", never "could well be bell-shaped" or "could well be steady")
def test_all_sizes_lists_15_things_and_stops_at_16_with_advice(needs_sympy):
    """The book says 15 things are listed and 16 stop: 2**16 ways of 16 things each pass MAX_WAY_CELLS, though
    2**16 ways alone are under MAX_WAYS (review of PR #167)."""
    from simplydata._solve_more import MAX_WAY_CELLS, MAX_WAYS

    assert 2 ** 15 * 15 <= MAX_WAY_CELLS < 2 ** 16 * 16 and 2 ** 16 <= MAX_WAYS
    found = quiet(sdata.list_ways_to_choose, "all sizes", out_of=list(range(15))).as_pandas()
    assert found.shape == (2 ** 15, 15)
    with pytest.raises(SimplydataError, match="1,048,576 cells") as stop:
        sdata.list_ways_to_choose("all sizes", out_of=list(range(16)))
    assert "65,536 ways of 16 things" in str(stop.value) and "Choose fewer things" in str(stop.value)


def test_joint_shape_with_a_large_p_value_says_there_is_no_clear_sign(needs_r, capsys):
    found = rows_of(abilities().compare_shape_to(["x1", "x2", "x3"], "normal"))
    assert found[0]["p-value"] >= 0.05  # 0.5495 (MVN::hz, as test_joint_shape_henze_zirkler_... checks)
    out = capsys.readouterr().out
    assert "\nSo there is no clear sign that the columns are not bell-shaped together.\n" in out
    assert "could well" not in out


SHAPIRO_LARGE_P = [61, 66, 77, 73, 98, 55, 42, 88, 70, 64, 59, 81, 93, 47, 52, 68, 74, 79, 85, 90]  # R: p = 0.981


def test_one_column_shape_with_a_large_p_value_says_there_is_no_clear_sign(capsys):
    from scipy import stats

    assert stats.shapiro(SHAPIRO_LARGE_P).pvalue >= 0.05
    table = sdata.table(pd.DataFrame({"v": SHAPIRO_LARGE_P}))
    table.compare_shape_to("v")
    out = capsys.readouterr().out
    assert 'There is no clear sign that the column "v" is not bell-shaped (normal) (Shapiro-Wilk W = 0.985, 20 ' \
           "values)." in out
    table.compare_shape_to("v", sdata.distribution("normal", average=70, standard_deviation=15))
    out += capsys.readouterr().out
    assert 'There is no clear sign that the column "v" does not come from the given distribution (normal, average ' \
           "70, standard deviation 15)" in out
    groups = sdata.table(pd.DataFrame({"v": SHAPIRO_LARGE_P * 2, "g": ["a"] * 20 + ["b"] * 20}))
    groups.compare_shape_to("v", for_each_group_in="g")
    out += capsys.readouterr().out
    assert "  a: no clear sign that the column is not bell-shaped (W = 0.985, p = 0.981, 20 values)" in out
    assert "could well" not in out


def test_leybourne_with_a_large_p_value_says_there_is_no_clear_sign(capsys):
    from statsmodels.tsa.stattools import leybourne

    steady = np.random.default_rng(1).normal(size=200)
    assert leybourne(steady, regression="c")[1] >= 0.05
    table = sdata.table(pd.DataFrame({"day": np.arange(200), "steady": steady}))
    row = table.check_steady_over_time("steady", sorted_by="day", test_method="leybourne").as_pandas().iloc[0]
    out = capsys.readouterr().out
    assert row["p-value"] >= 0.05
    assert 'There is no clear sign that "steady" is not steady (Leybourne-McCabe, ' in out
    assert "could well" not in out
