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
    return [row for row in found if row["step"] != "final model"]


def final_rows(found):
    return [row for row in found if row["step"] == "final model"]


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
