"""Book gaps, batch E3 (design BATCH_E_DESIGN_2026-12-20, approved by Manish 2026-12-20: "Yes start E").

O18 find_model_averages_of(with_picture=True): the chart of the model averages (a line with its band along
    over_range_of=, or one dot with its interval for each group), drawn from R emmeans' numbers; checked by reading
    the drawn chart back against R emmeans called directly, and for a model of numbers only against R predict(m,
    interval = "confidence"). The marginal-effects chain explain(show="changes in chance") -> draw_forest_plot works.
R07 compare_to_truth(show="how true the chances are"): the Brier score (R DescTools::BrierScore(), the same route
    as check_model_of now uses), the calibration intercept and slope (statsmodels GLM Binomial), checked against R
    glm() and confint.default(), and against R rms::val.prob() where rms is installed (decision 2: no new CI package).
AD02 compare_balanced_groups_of(test_method="matching on same values") and match_exactly_on=: R MatchIt
    matchit(method = "exact") with HC3 robust errors, and matchit(exact = ~ ...) with errors clustered on the pairs,
    checked against MatchIt, sandwich and lmtest called directly.

Each expected number is worked out here from the parent package or R called directly, never from simplydata.
"""

import contextlib
import io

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


def quiet(call, *args, **kwargs):
    with contextlib.redirect_stdout(io.StringIO()):
        return call(*args, **kwargs)


def drawn(chart):
    """The chart drawn on a fresh matplotlib axes, to read back what it shows."""
    from matplotlib.figure import Figure

    figure = Figure()
    ax = figure.add_subplot()
    chart._draw_panel(figure, ax)
    return ax


def band_edges(collection, x):
    """The lower and upper edges of a fill_between band at the points x (its outline, read back)."""
    path = collection.get_paths()[0].vertices
    low, high = [], []
    for v in x:
        ys = path[np.isclose(path[:, 0], v, rtol=0, atol=1e-9), 1]
        low.append(ys.min())
        high.append(ys.max())
    return np.array(low), np.array(high)


# ---------------------------------------------------------------------------------------------------------------- O18
PRESTIGE_R = ("d <- carData::Prestige; d <- d[!is.na(d$type), ]; m <- lm(prestige ~ income + type, data = d); "
              "g <- seq(min(d$income), max(d$income), length.out = 50); "
              "e <- as.data.frame(emmeans::emmeans(m, ~ income, at = list(income = g))); "
              "t <- as.data.frame(emmeans::emmeans(m, ~ type)); "
              "list(x = e$income, y = e$emmean, low = e$lower.CL, high = e$upper.CL, "
              "type = as.character(t$type), ty = t$emmean, tlow = t$lower.CL, thigh = t$upper.CL)")


def prestige():
    return sdata.get_example("Prestige", from_r_package="carData")  # 4 rows without a type are skipped, as in R


def test_picture_along_a_column_draws_emmeans_line_and_band_on_prestige(needs_r, capsys):
    want = r(PRESTIGE_R, packages=("carData", "emmeans"))
    chart = prestige().find_model_averages_of("prestige", over_range_of="income", using=["income", "type"],
                                              with_picture=True)
    out = capsys.readouterr().out
    assert "Gives back the chart" in out and "leave out with_picture= for the table" in out
    assert "To draw them" not in out  # the chain is drawn, not only printed
    ax = drawn(chart)
    assert len(ax.lines) == 1 and len(ax.collections) == 1
    xy = ax.lines[0].get_xydata()
    assert xy.shape == (50, 2)
    np.testing.assert_allclose(xy[:, 0], np.asarray(want["x"], float), rtol=1e-12)
    np.testing.assert_allclose(xy[:, 1], np.asarray(want["y"], float), rtol=1e-9)
    low, high = band_edges(ax.collections[0], xy[:, 0])
    np.testing.assert_allclose(low, np.asarray(want["low"], float), rtol=1e-9)
    np.testing.assert_allclose(high, np.asarray(want["high"], float), rtol=1e-9)


def test_picture_line_matches_r_predict_for_a_model_of_numbers(needs_r):
    # second route: for lm with number columns only, emmeans at the average of education is R predict()
    want = r("d <- carData::Prestige; m <- lm(prestige ~ income + education, data = d); "
             "g <- seq(min(d$income), max(d$income), length.out = 50); "
             "p <- predict(m, newdata = data.frame(income = g, education = mean(d$education)), interval = 'confidence'); "
             "list(x = g, fit = unname(p[, 1]), low = unname(p[, 2]), high = unname(p[, 3]))", packages=("carData",))
    table = sdata.get_example("Prestige", from_r_package="carData")
    ax = drawn(quiet(table.find_model_averages_of, "prestige", over_range_of="income", using=["income", "education"],
                     with_picture=True))
    xy = ax.lines[0].get_xydata()
    assert xy.shape == (50, 2)
    np.testing.assert_allclose(xy[:, 1], np.asarray(want["fit"], float), rtol=1e-9)
    low, high = band_edges(ax.collections[0], xy[:, 0])
    np.testing.assert_allclose(low, np.asarray(want["low"], float), rtol=1e-9)
    np.testing.assert_allclose(high, np.asarray(want["high"], float), rtol=1e-9)


def test_picture_along_a_column_draws_one_line_per_group(needs_r):
    table = sdata.get_example("school")
    result = quiet(table.find_model_averages_of, "marks", over_range_of="hours", for_each_group_in="breakfast",
                   using=["hours", "breakfast"])
    chart = quiet(table.find_model_averages_of, "marks", over_range_of="hours", for_each_group_in="breakfast",
                  using=["hours", "breakfast"], with_picture=True)
    frame = result.as_pandas()
    ax = drawn(chart)
    lines = [line for line in ax.lines if len(line.get_xydata()) == 50]  # the legend keys are lines too
    assert len(frame) == 100 and len(lines) == 2 and len(ax.collections) == 2
    for line, group in zip(lines, ["no", "yes"]):
        rows = frame[frame["breakfast"] == group]
        np.testing.assert_allclose(line.get_xydata()[:, 1], rows["model average"].to_numpy(), rtol=1e-12)


def test_picture_of_group_averages_matches_emmeans_on_prestige(needs_r, capsys):
    want = r(PRESTIGE_R, packages=("carData", "emmeans"))
    chart = prestige().find_model_averages_of("prestige", for_each_group_in="type", using=["income", "type"],
                                              with_picture=True)
    assert "the pairs are not drawn" in capsys.readouterr().out
    ax = drawn(chart)
    dots = np.asarray(ax.collections[0].get_offsets(), dtype=float)
    assert dots.shape == (3, 2)
    labels = [t.get_text() for t in ax.get_xticklabels()]
    assert labels == [str(v) for v in np.atleast_1d(want["type"])]
    np.testing.assert_allclose(dots[:, 1], np.asarray(want["ty"], float), rtol=1e-9)
    segments = ax.collections[1].get_segments()
    assert len(segments) == 3
    np.testing.assert_allclose([s[:, 1].min() for s in segments], np.asarray(want["tlow"], float), rtol=1e-9)
    np.testing.assert_allclose([s[:, 1].max() for s in segments], np.asarray(want["thigh"], float), rtol=1e-9)


def test_picture_keeps_groups_named_like_numbers_apart_and_in_emmeans_order(needs_r):
    rng = np.random.default_rng(3)
    groups = np.repeat(["1", "2", "10"], 20)
    frame = pd.DataFrame({"g": groups, "x": rng.normal(size=60)})
    frame["y"] = frame["x"] + frame["g"].map({"1": 0.0, "2": 1.0, "10": 3.0}) + rng.normal(size=60)
    table = sdata.table(frame)
    result = quiet(table.find_model_averages_of, "y", for_each_group_in="g", using=["x", "g"]).as_pandas()
    ax = drawn(quiet(table.find_model_averages_of, "y", for_each_group_in="g", using=["x", "g"], with_picture=True))
    averages = result[result["model average"].notna()]
    assert len(averages) == 3
    labels = [t.get_text() for t in ax.get_xticklabels()]
    # the order is the one R emmeans gives (its factor levels); each name keeps its own average
    assert labels == averages["term"].tolist() and sorted(labels) == ["1", "10", "2"]
    dots = np.asarray(ax.collections[0].get_offsets(), dtype=float)
    np.testing.assert_allclose(dots[:, 1], averages["model average"].to_numpy(), rtol=1e-12)


def test_picture_with_in_order_draws_the_groups_in_that_order(needs_r):
    table = sdata.get_example("school")
    ax = drawn(quiet(table.find_model_averages_of, "marks", for_each_group_in="breakfast", using=["hours", "breakfast"],
                     in_order=["yes", "no"], with_picture=True))
    assert [t.get_text() for t in ax.get_xticklabels()] == ["yes", "no"]


def test_picture_of_chances_of_groups_has_a_colour_for_each_outcome_group(needs_r):
    table = sdata.get_example("school")
    result = quiet(table.find_model_averages_of, "class", for_each_group_in="breakfast", using=["hours", "breakfast"],
                   outcome="groups").as_pandas()
    chances = result[result["model chance"].notna()]
    ax = drawn(quiet(table.find_model_averages_of, "class", for_each_group_in="breakfast",
                     using=["hours", "breakfast"], outcome="groups", with_picture=True))
    dots = np.vstack([np.asarray(c.get_offsets(), dtype=float) for c in ax.collections
                      if type(c).__name__ == "PathCollection"])
    assert len(chances) == 6 and dots.shape == (6, 2)
    np.testing.assert_allclose(np.sort(dots[:, 1]), np.sort(chances["model chance"].to_numpy()), rtol=1e-12)


@pytest.mark.parametrize("options, words", [
    ({"comparing": "each with the first"}, "draws the model averages, not comparisons"),
    ({"within_each_group_in": "class"}, "draws the model averages, not comparisons"),
    ({"with_picture": "yes"}, "True or False"),
])
def test_picture_stops_with_advice(options, words):
    table = sdata.get_example("school")
    with pytest.raises(SimplydataError, match=words):
        table.find_model_averages_of("marks", for_each_group_in="breakfast", using=["hours", "breakfast"],
                                     **{"with_picture": True, **options})


def test_marginal_effects_chain_draws_each_change_with_its_interval():
    table = sdata.get_example("school")
    result = quiet(table.explain, "passed", using=["hours", "sleep"], outcome="yes or no", show="changes in chance")
    frame = result.as_pandas()
    ax = drawn(result.start_chart().draw_forest_plot(x="change in chance", y="term"))
    dots = np.vstack([line.get_xydata() for line in ax.lines if line.get_marker() == "o"])
    assert len(frame) == 2 and dots.shape == (2, 2)
    np.testing.assert_allclose(np.sort(dots[:, 0]), np.sort(frame["change in chance"].to_numpy()), rtol=1e-12)
    # a column the interval does not belong to is refused, not drawn with someone else's interval
    with pytest.raises(SimplydataError, match="CI low"):
        result.start_chart().draw_forest_plot(x="standard error", y="term")


# ---------------------------------------------------------------------------------------------------------------- R07
# the chances are made in R from one half of birthwt (every other row) and checked on the other half
BIRTHWT_R = ("d <- MASS::birthwt; n <- nrow(d); a <- d[seq(1, n, 2), ]; b <- d[seq(2, n, 2), ]; "
             "f <- glm(low ~ age + lwt + smoke + ht + ui, family = binomial, data = a); "
             "p <- unname(predict(f, newdata = b, type = 'response')); y <- b$low; ")
CALIBRATION_R = ("s <- glm(y ~ qlogis(p), family = binomial); i <- glm(y ~ 1 + offset(qlogis(p)), family = binomial); "
                 "cs <- confint.default(s, level = level); ci <- confint.default(i, level = level); "
                 "list(p = p, y = y, brier = DescTools::BrierScore(y, p), "
                 "ref = DescTools::BrierScore(y, rep(mean(y), length(y))), "
                 "slope = unname(coef(s)[2]), slope_low = cs[2, 1], slope_high = cs[2, 2], "
                 "int = unname(coef(i)[1]), int_low = ci[1, 1], int_high = ci[1, 2])")


def birthwt_chances(level=0.95):
    found = r(BIRTHWT_R + CALIBRATION_R, packages=("MASS", "DescTools"), level=level)
    table = sdata.table({"risk": np.asarray(found["p"], float), "low": np.asarray(found["y"], int)})
    return table, found


def by_measure(result):
    return {row["measure"]: row for row in result.as_pandas().to_dict("records")}


@pytest.mark.parametrize("interval, level", [(95, 0.95), (90, 0.9)])
def test_chances_match_r_glm_and_desctools_on_birthwt(needs_r, capsys, interval, level):
    table, want = birthwt_chances(level)
    result = table.compare_to_truth("risk", truth="low", show="how true the chances are", interval=interval)
    rows = by_measure(result)
    assert len(rows) == 4
    ci = f"{interval} % CI"
    assert rows["Brier score"]["estimate"] == pytest.approx(first(want["brier"]), rel=1e-12)
    assert rows["Brier score of always predicting the share of yes"]["estimate"] == pytest.approx(first(want["ref"]),
                                                                                                   rel=1e-12)
    for measure, key in (("calibration slope", "slope"), ("calibration intercept", "int")):
        assert rows[measure]["estimate"] == pytest.approx(first(want[key]), rel=1e-8)
        assert rows[measure][f"estimate {ci} low"] == pytest.approx(first(want[f"{key}_low"]), rel=1e-8)
        assert rows[measure][f"estimate {ci} high"] == pytest.approx(first(want[f"{key}_high"]), rel=1e-8)
    out = capsys.readouterr().out
    assert "Brier score 0.224" in out and "Calibration slope 0.378" in out and "Calibration intercept 0.0744" in out
    assert f"Wald {interval} % intervals" in out
    assert "no clear sign that the chances are too high or too low overall" in out
    assert "too extreme" in out  # the slope's interval lies below 1 at both levels


def test_chances_slope_is_rms_val_prob_slope_where_rms_is_installed(needs_r):
    from simplydata._r import r_ready

    table, want = birthwt_chances()
    rows = by_measure(quiet(table.compare_to_truth, "risk", truth="low", show="how true the chances are"))
    assert rows["calibration slope"]["estimate"] == pytest.approx(first(want["slope"]), rel=1e-8)
    if r_ready(("rms",)):  # decision 2: rms is not in CI; where it is installed it is a third check
        v = r(BIRTHWT_R + "v <- rms::val.prob(p, y, pl = FALSE); list(slope = unname(v['Slope']), "
              "brier = unname(v['Brier']), int = unname(v['Intercept']))", packages=("MASS", "rms"))
        assert rows["calibration slope"]["estimate"] == pytest.approx(first(v["slope"]), rel=1e-8)
        assert rows["Brier score"]["estimate"] == pytest.approx(first(v["brier"]), rel=1e-10)
        # val.prob's "Intercept" belongs to the slope model; the calibration intercept is another number
        assert abs(rows["calibration intercept"]["estimate"] - first(v["int"])) > 0.1


def test_check_model_of_and_compare_to_truth_give_the_same_brier_score(needs_r, capsys, monkeypatch):
    from simplydata.table import checking_more

    seen = []  # the outcomes and chances check_model_of hands to the shared Brier route
    shared = checking_more.brier_scores
    monkeypatch.setattr(checking_more, "brier_scores", lambda y, p: seen.append((y, p)) or shared(y, p))
    table = sdata.get_example("birthwt", from_r_package="MASS")
    page = table.check_model_of("low", using=["age", "lwt", "smoke"], outcome="yes or no")
    out = capsys.readouterr().out
    assert len(seen) == 1
    want = r("d <- MASS::birthwt; m <- glm(low ~ age + lwt + smoke, family = binomial, data = d); "
             "list(p = unname(fitted(m)), y = d$low, b = DescTools::BrierScore(m), "
             "r = DescTools::BrierScore(d$low, rep(mean(d$low), nrow(d))))", packages=("MASS", "DescTools"))
    assert page._check_numbers["brier"] == pytest.approx(first(want["b"]), rel=1e-12)
    assert "Brier scores from R DescTools::BrierScore()" in out
    assert "would give 0.215)" in out  # the reference, printed as before
    y, p = (np.asarray(v, dtype=float) for v in seen[0])
    assert len(p) == 189 and p == pytest.approx(np.asarray(want["p"], float), rel=1e-9)
    chances = sdata.table({"chance": p, "low": y.astype(int)})  # the very chances check_model_of scored
    rows = by_measure(quiet(chances.compare_to_truth, "chance", truth="low", show="how true the chances are"))
    assert len(seen) == 2  # compare_to_truth took the same route
    assert rows["Brier score"]["estimate"] == page._check_numbers["brier"]
    assert rows["Brier score of always predicting the share of yes"]["estimate"] == pytest.approx(first(want["r"]),
                                                                                                   rel=1e-12)


def test_without_r_the_brier_score_says_which_route_was_used(monkeypatch, capsys):
    import simplydata._r as bridge

    def missing(*args, **kwargs):
        raise bridge.RMissing("no R here")

    monkeypatch.setattr(bridge, "r_call", missing)
    y = np.array([0, 0, 1, 1, 0, 1, 0, 1, 1, 0] * 3)
    p = np.array([0.1, 0.3, 0.7, 0.6, 0.2, 0.9, 0.4, 0.55, 0.8, 0.35] * 3)
    rows = by_measure(sdata.table({"risk": p, "died": y}).compare_to_truth("risk", truth="died",
                                                                         show="how true the chances are"))
    out = capsys.readouterr().out
    assert rows["Brier score"]["estimate"] == pytest.approx(float(np.mean((p - y) ** 2)), rel=1e-15)
    assert "worked out here" in out and "because R with DescTools is not ready here" in out
    assert "from R DescTools::BrierScore()" not in out
    assert "worked out here" in rows["Brier score"]["method"]


def test_chances_of_exactly_0_or_1_are_left_out_of_the_slope_only(needs_r, capsys):
    table, want = birthwt_chances()
    p = np.asarray(want["p"], float).copy()
    y = np.asarray(want["y"], int)
    p[:2] = [0.0, 1.0]
    expected = r("k <- p > 0 & p < 1; s <- glm(y[k] ~ qlogis(p[k]), family = binomial); "
                 "list(slope = unname(coef(s)[2]), brier = DescTools::BrierScore(y, p))", packages=("DescTools",),
                 p=p, y=y.astype(float))
    rows = by_measure(sdata.table({"risk": p, "low": y}).compare_to_truth("risk", truth="low",
                                                                        show="how true the chances are"))
    out = capsys.readouterr().out
    assert "2 rows with a chance of exactly 0 or 1" in out and "the Brier score uses every row" in out
    assert rows["calibration slope"]["estimate"] == pytest.approx(first(expected["slope"]), rel=1e-8)
    assert rows["calibration slope"]["count"] == len(y) - 2
    assert rows["Brier score"]["estimate"] == pytest.approx(first(expected["brier"]), rel=1e-12)


def test_chances_that_separate_the_outcomes_say_the_calibration_cannot_be_worked_out(needs_r, capsys):
    y = np.array([0] * 10 + [1] * 10)
    p = np.r_[np.linspace(0.05, 0.4, 10), np.linspace(0.6, 0.95, 10)]
    rows = by_measure(sdata.table({"risk": p, "died": y}).compare_to_truth("risk", truth="died",
                                                                         show="how true the chances are"))
    out = capsys.readouterr().out
    assert "cannot be worked out here" in out and "The Brier score still holds" in out
    assert np.isnan(rows["calibration slope"]["estimate"]) and rows["Brier score"]["estimate"] > 0
    assert "Calibration slope" not in out


def test_chances_note_few_events(needs_r, capsys):
    table, _ = birthwt_chances()
    table.compare_to_truth("risk", truth="low", show="how true the chances are")
    out = capsys.readouterr().out
    assert "29 of the 94 rows the calibration slope uses have it" in out and "unsteady" in out


def test_the_few_events_note_does_not_send_the_reader_to_the_brier_score_alone(needs_r, capsys):
    # fix round of PR #178: with few events the Brier score is unsteady too, so the note says to report every number
    table, _ = birthwt_chances()
    table.compare_to_truth("risk", truth="low", show="how true the chances are")
    out = capsys.readouterr().out
    assert "the Brier score too" in out and "report them with their intervals" in out
    assert "say the sample is small" in out and "calibration slope and picture are unsteady" not in out


def test_a_slope_printed_as_1_is_not_called_above_or_below_1(needs_r, capsys):
    # chances from a model of the same rows: the slope is 1 and the intercept 0, up to the last digit of the fit
    table = sdata.get_example("clinic")
    table.add_predicted_column("infected", using=["crp"], outcome="yes or no", name="chance")
    capsys.readouterr()
    r = table.compare_to_truth("chance", truth="infected", show="how true the chances are")
    out = capsys.readouterr().out
    assert r.count_rows() == 4
    assert r.get_cell_at(row=3, column="estimate") == pytest.approx(1, abs=1e-6)
    line = next(t for t in out.splitlines() if t.startswith("Calibration slope"))
    assert "Calibration slope 1.00 " in line and "about 1, as it should be" in line
    assert "above 1" not in line and "below 1" not in line and "cautious" not in line and "extreme" not in line


def test_chances_picture_shows_tenths_of_the_chances(needs_r, capsys):
    table, want = birthwt_chances()
    chart = table.compare_to_truth("risk", truth="low", show="how true the chances are", with_picture=True)
    assert "Gives back the calibration picture" in capsys.readouterr().out
    p, y = np.asarray(want["p"], float), np.asarray(want["y"], float)
    groups = pd.qcut(p, 10, duplicates="drop")
    expected = pd.DataFrame({"p": p, "y": y, "g": groups}).groupby("g", observed=True).mean()
    dots = np.asarray(drawn(chart).collections[0].get_offsets(), dtype=float)
    assert dots.shape == (len(expected), 2) and len(expected) == 10
    np.testing.assert_allclose(dots[:, 0], expected["p"].to_numpy(), rtol=1e-12)
    np.testing.assert_allclose(dots[:, 1], expected["y"].to_numpy(), rtol=1e-12)


def test_chances_with_words_for_the_truth_and_positive(needs_r):
    table, want = birthwt_chances()
    words = sdata.table({"risk": np.asarray(want["p"], float),
                         "1": np.where(np.asarray(want["y"]) == 1, "low weight", "normal")})
    rows = by_measure(quiet(words.compare_to_truth, "risk", truth="1", positive="low weight",
                            show="how true the chances are"))
    assert rows["calibration slope"]["estimate"] == pytest.approx(first(want["slope"]), rel=1e-8)
    assert rows["Brier score"]["estimate"] == pytest.approx(first(want["brier"]), rel=1e-12)


def test_a_score_between_0_and_1_points_to_the_chance_check(needs_r, capsys):
    table, _ = birthwt_chances()
    table.compare_to_truth("risk", truth="low")
    assert 'show="how true the chances are" checks them' in capsys.readouterr().out
    clinic = sdata.get_example("clinic")
    clinic.compare_to_truth("crp", truth="infected")
    assert "how true the chances are" not in capsys.readouterr().out


@pytest.mark.parametrize("column, options, words", [
    ("percent", {}, "Did you mean percents"),
    ("minus", {}, "from 0 to 1"),
    ("label", {}, "holds text"),
    ("result", {}, "holds only 0 and 1"),
    ("risk", {"cut_off": 0.3}, "cut_off= is for a test or a score"),
    ("risk", {"show": "calibrate"}, '"how true the chances are"'),
    ("risk", {"show": None, "with_picture": True}, "goes with show="),
])
def test_chances_stop_with_advice(column, options, words):
    frame = pd.DataFrame({"risk": [0.2, 0.4, 0.6, 0.8] * 3, "died": [0, 1, 0, 1] * 3})
    frame["percent"] = frame["risk"] * 100
    frame["minus"] = frame["risk"] - 0.5
    frame["label"] = ["a", "b", "c", "d"] * 3
    frame["result"] = [0, 1, 1, 0] * 3
    with pytest.raises(SimplydataError, match=words):
        sdata.table(frame).compare_to_truth(column, truth="died", **{"show": "how true the chances are", **options})


def test_chances_take_calibration_as_another_name(needs_r, capsys):
    table, want = birthwt_chances()
    rows = by_measure(table.compare_to_truth("risk", truth="low", show="calibration"))
    assert 'show="calibration" is show="how true the chances are" in simplydata' in capsys.readouterr().out
    assert rows["Brier score"]["estimate"] == pytest.approx(first(want["brier"]), rel=1e-12)


# ---------------------------------------------------------------------------------------------------------------- AD02
EXACT_R = ("d <- MatchIt::lalonde; d$t <- as.numeric(d$treat == focal); "
           "fit <- MatchIt::matchit(t ~ race + married + nodegree, data = d, method = 'exact', estimand = est); "
           "md <- MatchIt::match.data(fit); m <- lm(re78 ~ t, data = md, weights = weights); "
           "V <- sandwich::vcovHC(m, type = 'HC3'); co <- lmtest::coeftest(m, vcov. = V); "
           "ci <- lmtest::coefci(m, vcov. = V, level = 0.95); nn <- summary(fit)$nn; "
           "bt <- cobalt::bal.tab(fit, un = TRUE, binary = 'std', continuous = 'std')$Balance; "
           "list(est = co['t', 1], se = co['t', 2], p = co['t', 4], low = ci['t', 1], high = ci['t', 2], "
           "kept = unname(nn['Matched', ]), all = unname(nn['All', ]), "
           "sub = as.numeric(table(md$t)), after = bt$Diff.Adj, before = bt$Diff.Un)")


def lalonde():
    return sdata.get_example("lalonde", from_r_package="MatchIt")


@pytest.mark.parametrize("effect_for, est, focal", [("1", "ATT", 1), ("everyone", "ATE", 1), ("0", "ATT", 0)])
def test_matching_on_same_values_matches_matchit_exact_on_lalonde(needs_r, capsys, effect_for, est, focal):
    want = r(EXACT_R, packages=("MatchIt", "sandwich", "lmtest", "cobalt"), est=est, focal=float(focal))
    result = lalonde().compare_balanced_groups_of("re78", for_each_group_in="treat",
                                                  allowing_for=["race", "married", "nodegree"],
                                                  test_method="matching on same values", effect_for=effect_for,
                                                  **({"against": "0"} if effect_for == "everyone" else {}))
    frame = result.as_pandas()
    assert len(frame) == 1
    row = frame.iloc[0]
    assert row["estimate"] == pytest.approx(first(want["est"]), rel=1e-9)
    assert row["standard error"] == pytest.approx(first(want["se"]), rel=1e-9)
    assert row["p-value"] == pytest.approx(first(want["p"]), rel=1e-9)
    assert row["estimate 95 % CI low"] == pytest.approx(first(want["low"]), rel=1e-9)
    assert row["estimate 95 % CI high"] == pytest.approx(first(want["high"]), rel=1e-9)
    out = capsys.readouterr().out
    kept, every = np.asarray(want["kept"], float), np.asarray(want["all"], float)
    # second route: the rows MatchIt's match.data() keeps, counted with table() in R, are the counts printed
    np.testing.assert_array_equal(np.asarray(want["sub"], float), kept)
    other = 1 - focal
    assert (f'{int(kept[1])} of {int(every[1])} rows of "treat" = {focal} and {int(kept[0])} of {int(every[0])} rows '
            f'of "treat" = {other} found a match with the same race, married and nodegree.') in out
    assert f'method = "exact", estimand = "{est}"' in out and 'vcovHC(type = "HC3")' in out
    assert "Propensity score" not in out and "the propensity model is right" not in out
    assert "Rows with no match are left out" not in out  # every row of lalonde finds a match on these three


def test_matching_on_same_values_says_when_rows_are_left_out(needs_r, capsys):
    # keep the rows of lalonde where few controls are married hispanics: some subclasses have no control
    want = r("d <- MatchIt::lalonde; d <- d[!(d$race == 'hispan' & d$married == 1 & d$treat == 0), ]; "
             "fit <- MatchIt::matchit(treat ~ race + married + nodegree, data = d, method = 'exact', estimand = 'ATT'); "
             "md <- MatchIt::match.data(fit); m <- lm(re78 ~ treat, data = md, weights = weights); "
             "co <- lmtest::coeftest(m, vcov. = sandwich::vcovHC(m, type = 'HC3')); nn <- summary(fit)$nn; "
             "list(est = co['treat', 1], se = co['treat', 2], kept = unname(nn['Matched', ]), "
             "all = unname(nn['All', ]))", packages=("MatchIt", "sandwich", "lmtest"))
    frame = lalonde().as_pandas()
    table = sdata.table(frame[~((frame["race"] == "hispan") & (frame["married"] == 1) & (frame["treat"] == 0))])
    frame = table.compare_balanced_groups_of("re78", for_each_group_in="treat",
                                             allowing_for=["race", "married", "nodegree"],
                                             test_method="matching on same values", effect_for="1").as_pandas()
    out = capsys.readouterr().out
    kept, every = np.asarray(want["kept"], float), np.asarray(want["all"], float)
    assert kept[1] < every[1]
    assert f'{int(kept[1])} of {int(every[1])} rows of "treat" = 1' in out
    assert 'not for the whole "1" group' in out and 'the rows of "1" that found a match' in out
    assert frame.iloc[0]["effect for"] == "rows that found a match (ATM)"
    assert frame.iloc[0]["estimate"] == pytest.approx(first(want["est"]), rel=1e-9)
    assert frame.iloc[0]["standard error"] == pytest.approx(first(want["se"]), rel=1e-9)


def test_match_exactly_on_matches_matchit_nearest_with_exact_on_lalonde(needs_r, capsys):
    want = r("d <- MatchIt::lalonde; "
             "fit <- MatchIt::matchit(treat ~ age + educ + race + married + nodegree + re74 + re75, data = d, "
             "method = 'nearest', distance = 'glm', exact = ~ race + married, estimand = 'ATT'); "
             "md <- MatchIt::match.data(fit); m <- lm(re78 ~ treat, data = md, weights = weights); "
             "V <- sandwich::vcovCL(m, cluster = ~subclass); co <- lmtest::coeftest(m, vcov. = V); "
             "ci <- lmtest::coefci(m, vcov. = V); nn <- summary(fit)$nn; "
             "list(est = co['treat', 1], se = co['treat', 2], p = co['treat', 4], low = ci['treat', 1], "
             "high = ci['treat', 2], left = unname(nn['Unmatched', 'Treated']), "
             "same = all(tapply(paste(md$race, md$married), md$subclass, function(v) length(unique(v)) == 1)))",
             packages=("MatchIt", "sandwich", "lmtest"))
    assert bool(np.atleast_1d(want["same"])[0])  # MatchIt's own pairs share race and married
    frame = lalonde().compare_balanced_groups_of(
        "re78", for_each_group_in="treat", allowing_for=["age", "educ", "race", "married", "nodegree", "re74", "re75"],
        test_method="matching", effect_for="1", match_exactly_on=["race", "married"]).as_pandas()
    row = frame.iloc[0]
    for column, key in (("estimate", "est"), ("standard error", "se"), ("p-value", "p"),
                        ("estimate 95 % CI low", "low"), ("estimate 95 % CI high", "high")):
        assert row[column] == pytest.approx(first(want[key]), rel=1e-9), column
    out = capsys.readouterr().out
    left = int(first(want["left"]))
    assert left == 69 and f'{left} rows of "1" had no partner left with the same race and married' in out
    assert "exact = ~ race + married" in out and "only among rows with the same race and married" in out
    assert "exactly on race and married" in row["method"]


@pytest.mark.parametrize("options, words", [
    ({"test_method": "matching on same values"}, "Say whose effect you want with effect_for="),
    ({"test_method": "matching on same values", "effect_for": "1", "match_within": 0.2}, "uses no score"),
    ({"test_method": "matching on same values", "effect_for": "1", "allowing_for": ["age", "race"]},
     r'"age" has \d+ different values'),
    ({"test_method": "matching", "effect_for": "1", "match_exactly_on": ["age"]}, r'"age" has \d+ different values'),
    ({"test_method": "matching", "effect_for": "1", "match_exactly_on": "educ"}, "is not in it"),
    ({"test_method": "weighting", "match_exactly_on": "race"}, 'add test_method="matching"'),
    ({"test_method": "matching on same values", "effect_for": "1", "match_exactly_on": "race"},
     "already matches every allowing_for= column"),
    ({"test_method": "matching on same values", "effect_for": "1", "show": "propensity scores"}, "uses no propensity"),
    ({"test_method": "matching on same valus", "effect_for": "1"}, '"matching on same values"'),
])
def test_exact_matching_stops_with_advice(options, words):
    data = sdata.get_example("job_training")
    settings = {"allowing_for": ["age", "race", "married"], **options}
    with pytest.raises(SimplydataError, match=words):
        data.compare_balanced_groups_of("re78", for_each_group_in="treat", **settings)


def test_exact_matching_with_no_match_at_all_stops_with_advice(needs_r):
    frame = pd.DataFrame({"y": np.arange(24, dtype=float), "t": [0, 1] * 12,
                          "g": [f"a{i}" for i in range(24)]})
    with pytest.raises(SimplydataError, match="No row found a row of the other group with the same values"):
        quiet(sdata.table(frame).compare_balanced_groups_of, "y", for_each_group_in="t", allowing_for=["g"],
              test_method="matching on same values", effect_for="1")


def test_exact_matching_refuses_values_written_the_same_way():
    frame = pd.DataFrame({"y": np.arange(24, dtype=float), "t": [0, 1] * 12,
                          "g": [1, "1", "b"] * 8})
    with pytest.raises(SimplydataError, match="written the same way"):
        sdata.table(frame).compare_balanced_groups_of("y", for_each_group_in="t", allowing_for=["g"],
                                                      test_method="matching on same values", effect_for="1")


def test_exact_matching_takes_exact_as_another_name(needs_r):
    want = r(EXACT_R, packages=("MatchIt", "sandwich", "lmtest", "cobalt"), est="ATT", focal=1.0)
    frame = quiet(lalonde().compare_balanced_groups_of, "re78", for_each_group_in="treat",
                  allowing_for=["race", "married", "nodegree"], test_method="exact", effect_for="1").as_pandas()
    assert frame.iloc[0]["estimate"] == pytest.approx(first(want["est"]), rel=1e-9)


# ---------------------------------------------------------------------------------------------------------------- the
# fix round after the independent review of PR #174 (each test failed on the head the review read)
def test_forest_plot_refuses_a_bare_interval_that_is_another_columns():
    # explain() of yes/no gives "odds ratio", "log odds ratio" and the odds ratio's bare 95 % pair; with this seed the
    # log odds happen to lie inside the odds-ratio intervals, which must not make the pair theirs
    rng = np.random.default_rng(103)
    x = rng.normal(size=30)
    y = (rng.random(30) < 1 / (1 + np.exp(-(0.4 + 0.3 * x)))).astype(int)
    result = quiet(sdata.table({"y": y, "x": x}).explain, "y", using=["x"], outcome="yes or no")
    frame = result.as_pandas()
    assert len(frame) == 2
    inside = (frame["95 % CI low"] <= frame["log odds ratio"]) & (frame["log odds ratio"] <= frame["95 % CI high"])
    assert inside.all()  # the case of the review: the old guard took the pair for the log odds
    with pytest.raises(SimplydataError, match="CI low"):
        result.start_chart().draw_forest_plot(x="log odds ratio", y="term")


LALONDE_LESS = "d <- MatchIt::lalonde; d <- d[!(d$race == 'hispan' & d$married == 1 & d$treat == 0), ]; "


def lalonde_less():
    frame = lalonde().as_pandas()
    return sdata.table(frame[~((frame["race"] == "hispan") & (frame["married"] == 1) & (frame["treat"] == 0))])


def test_exact_matching_that_loses_rows_of_everyone_is_the_effect_in_the_matched_rows(needs_r, capsys):
    want = r(LALONDE_LESS + "fit <- MatchIt::matchit(treat ~ race + married + nodegree, data = d, method = 'exact', "
             "estimand = 'ATE'); md <- MatchIt::match.data(fit); m <- lm(re78 ~ treat, data = md, weights = weights); "
             "co <- lmtest::coeftest(m, vcov. = sandwich::vcovHC(m, type = 'HC3')); nn <- summary(fit)$nn; "
             "list(est = co['treat', 1], se = co['treat', 2], kept = unname(nn['Matched', ]), all = unname(nn['All', ]))",
             packages=("MatchIt", "sandwich", "lmtest"))
    frame = lalonde_less().compare_balanced_groups_of("re78", for_each_group_in="treat",
                                                      allowing_for=["race", "married", "nodegree"],
                                                      test_method="matching on same values", effect_for="everyone",
                                                      against="0").as_pandas()
    assert len(frame) == 1
    kept, every = np.asarray(want["kept"], float), np.asarray(want["all"], float)
    assert kept.sum() < every.sum()
    row = frame.iloc[0]
    assert row["effect for"] == "rows that found a match (ATM)"  # not "everyone (ATE)": the vignette's ATM
    assert row["rows"] == int(every.sum()) and row["rows that found a match"] == int(kept.sum())
    assert row["estimate"] == pytest.approx(first(want["est"]), rel=1e-9)
    assert row["standard error"] == pytest.approx(first(want["se"]), rel=1e-9)
    out = capsys.readouterr().out
    assert "the effect is for the rows that found a match only, not for everyone" in out
    assert "Effect for the rows that found a match" in out
    assert "with a z test in place of the t test" in out  # what the vignette's avg_comparisons() does instead


def test_exact_matching_att_whose_other_group_loses_rows_is_still_the_att(needs_r, capsys):
    want = r(LALONDE_LESS + "d$t <- as.numeric(d$treat == 0); "
             "fit <- MatchIt::matchit(t ~ race + married + nodegree, data = d, method = 'exact', estimand = 'ATT'); "
             "md <- MatchIt::match.data(fit); m <- lm(re78 ~ t, data = md, weights = weights); "
             "co <- lmtest::coeftest(m, vcov. = sandwich::vcovHC(m, type = 'HC3')); nn <- summary(fit)$nn; "
             "list(est = co['t', 1], kept = unname(nn['Matched', ]), all = unname(nn['All', ]))",
             packages=("MatchIt", "sandwich", "lmtest"))
    kept, every = np.asarray(want["kept"], float), np.asarray(want["all"], float)
    assert kept[1] == every[1] and kept[0] < every[0]  # every row of "0" matched; rows of "1" left out
    frame = lalonde_less().compare_balanced_groups_of("re78", for_each_group_in="treat",
                                                      allowing_for=["race", "married", "nodegree"],
                                                      test_method="matching on same values", effect_for="0").as_pandas()
    assert len(frame) == 1
    assert frame.iloc[0]["effect for"] == "0 (ATT)"
    assert frame.iloc[0]["estimate"] == pytest.approx(first(want["est"]), rel=1e-9)
    out = capsys.readouterr().out
    assert "found a match only" not in out and "(rows with no match are left out)" not in out
    assert 'Every row of "0" found a match; the rows of "1" with no match are left out' in out
    assert 'Effect for those in "0" (the effect among them, ATT)' in out


@pytest.mark.parametrize("options", [{"test_method": "weighting"}, {"test_method": "matching", "effect_for": "1"},
                                     {"test_method": "matching on same values", "effect_for": "1"}])
def test_a_column_of_one_value_stops_in_plain_words(options):
    frame = sdata.get_example("job_training").as_pandas().assign(same="x")
    with pytest.raises(SimplydataError, match='"same" has one value in every row used, so it cannot make the groups '
                                              'more alike; leave it out of allowing_for='):
        sdata.table(frame).compare_balanced_groups_of("re78", for_each_group_in="treat",
                                                      allowing_for=["race", "same"], **options)


@pytest.mark.parametrize("name", ["below", "above", "model average"])
def test_picture_of_group_averages_with_a_group_column_named_like_its_own_columns(needs_r, name):
    table = sdata.get_example("school")
    plain = drawn(quiet(table.find_model_averages_of, "marks", for_each_group_in="breakfast",
                        using=["hours", "breakfast"], with_picture=True))
    renamed = sdata.table(table.as_pandas().rename(columns={"breakfast": name}))
    ax = drawn(quiet(renamed.find_model_averages_of, "marks", for_each_group_in=name, using=["hours", name],
                     with_picture=True))
    want, got = plain.collections[0].get_offsets(), ax.collections[0].get_offsets()
    assert np.asarray(got).shape == (2, 2)
    np.testing.assert_allclose(got, want, rtol=1e-12)
    np.testing.assert_allclose(np.vstack(ax.collections[1].get_segments()),
                               np.vstack(plain.collections[1].get_segments()), rtol=1e-12)
    assert [t.get_text() for t in ax.get_xticklabels()] == [t.get_text() for t in plain.get_xticklabels()]


def test_exact_matching_at_90_matches_both_ends_of_r(needs_r):
    want = r("d <- MatchIt::lalonde; fit <- MatchIt::matchit(treat ~ race + married + nodegree, data = d, "
             "method = 'exact', estimand = 'ATT'); md <- MatchIt::match.data(fit); "
             "m <- lm(re78 ~ treat, data = md, weights = weights); V <- sandwich::vcovHC(m, type = 'HC3'); "
             "ci <- lmtest::coefci(m, vcov. = V, level = 0.9); list(low = ci['treat', 1], high = ci['treat', 2])",
             packages=("MatchIt", "sandwich", "lmtest"))
    frame = quiet(lalonde().compare_balanced_groups_of, "re78", for_each_group_in="treat",
                  allowing_for=["race", "married", "nodegree"], test_method="matching on same values", effect_for="1",
                  interval=90).as_pandas()
    assert len(frame) == 1
    assert frame.iloc[0]["estimate 90 % CI low"] == pytest.approx(first(want["low"]), rel=1e-9)
    assert frame.iloc[0]["estimate 90 % CI high"] == pytest.approx(first(want["high"]), rel=1e-9)


@pytest.mark.parametrize("make, measure, words", [
    (lambda z: z + 1.5, "calibration intercept", "below 0, so the chances are too high overall"),
    (lambda z: -z, "calibration slope", "below 0, so higher chances go with fewer that have it: the chances point "
                                        "the wrong way"),
    (lambda z: z / 3, "calibration slope", "above 1, so the chances are too cautious"),
])
def test_chances_say_which_way_they_are_off(needs_r, capsys, make, measure, words):
    rng = np.random.default_rng(7)
    z = rng.normal(size=2000)
    y = (rng.random(2000) < 1 / (1 + np.exp(-z))).astype(int)
    p = 1 / (1 + np.exp(-make(z)))
    want = r("s <- glm(y ~ qlogis(p), family = binomial); i <- glm(y ~ 1 + offset(qlogis(p)), family = binomial); "
             "list(slope = unname(coef(s)[2]), int = unname(coef(i)[1]))", p=p, y=y.astype(float))
    rows = by_measure(sdata.table({"risk": p, "died": y}).compare_to_truth("risk", truth="died",
                                                                          show="how true the chances are"))
    assert len(rows) == 4
    assert rows["calibration slope"]["estimate"] == pytest.approx(first(want["slope"]), rel=1e-8)
    assert rows["calibration intercept"]["estimate"] == pytest.approx(first(want["int"]), rel=1e-8)
    line = next(t for t in capsys.readouterr().out.splitlines() if t.startswith(measure.capitalize()))
    assert words in line


def test_show_given_as_a_list_stops_with_the_value_to_use():
    table = sdata.table({"risk": [0.1, 0.4, 0.8, 0.3] * 5, "died": [0, 0, 1, 1] * 5})
    with pytest.raises(SimplydataError, match='show= takes one value, written as text; you can use: '
                                              'show="how true the chances are"'):
        table.compare_to_truth("risk", truth="died", show=["calibration"])


def test_method_line_writes_a_column_name_with_a_space_as_r_reads_it(needs_r, capsys):
    frame = lalonde().as_pandas().rename(columns={"race": "race group"})
    quiet_out = sdata.table(frame).compare_balanced_groups_of(
        "re78", for_each_group_in="treat", allowing_for=["age", "educ", "race group", "married", "re74"],
        test_method="matching", effect_for="1", match_exactly_on=["race group"])
    assert quiet_out.count_rows() == 1
    line = next(t for t in capsys.readouterr().out.splitlines() if t.startswith("Method: 1:1 nearest"))
    shown = line.split("exact = ", 1)[1].split(")")[0]
    assert shown == "~ `race group`"
    parsed = r("f <- eval(parse(text = s)); list(terms = all.vars(f))", s=shown)
    assert list(np.atleast_1d(parsed["terms"])) == ["race group"]


def test_few_events_note_counts_the_rows_the_slope_uses(needs_r, capsys):
    _, want = birthwt_chances()
    p = np.asarray(want["p"], float).copy()
    y = np.asarray(want["y"], int)
    p[np.flatnonzero(y == 1)[:9]] = 1.0  # 9 rows that have it leave the slope
    sdata.table({"risk": p, "low": y}).compare_to_truth("risk", truth="low", show="how true the chances are")
    out = capsys.readouterr().out
    used = (p > 0) & (p < 1)
    assert used.sum() == 85 and int(y[used].sum()) == 20
    assert "20 of the 85 rows the calibration slope uses have it" in out


def test_chapter_20_points_to_the_entry_that_explains_both_exact_ways():
    """The pointer in the matching entry was "still to come" until the book entry on exact matching was written
    (statistics book, gaps E3): it now names the next entry, and that entry explains both ways."""
    import importlib
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "docs"))
    chapter = importlib.import_module("stats_book.ch20_cause_and_effect")
    where = [(i, line) for i, e in enumerate(chapter.ENTRIES) for line in e.not_when if "match_exactly_on=" in line]
    assert len(where) == 1 and "(next entry, this chapter)." in where[0][1]
    following = chapter.ENTRIES[where[0][0] + 1]
    assert set(following.keys) == {'table.compare_balanced_groups_of test_method="matching on same values"',
                                   "table.compare_balanced_groups_of match_exactly_on="}
    assert 'test_method="matching on same values"' in following.idea and "match_exactly_on=" in following.idea
    text = sdata.table({"a": [1]}).compare_balanced_groups_of.__doc__
    assert 'test_method="matching on same values"' in text and "match_exactly_on=" in text


def test_balance_table_never_prints_minus_zero(needs_r, capsys):
    """The statistics book, chapter 20: exact matching on groups made with add_group_column left differences of about
    -1e-17 after matching, printed as -0.000. A difference that rounds to 0 is printed as 0.000."""
    table = lalonde()
    quiet(table.add_group_column, "earned in 1974", from_column="re74", cut_at=[1], names=["no", "yes"])
    quiet(table.add_group_column, "earned in 1975", from_column="re75", cut_at=[1], names=["no", "yes"])
    capsys.readouterr()
    balance = table.compare_balanced_groups_of(
        "re78", for_each_group_in="treat", allowing_for=["race", "married", "nodegree", "earned in 1974",
                                                         "earned in 1975"],
        test_method="matching on same values", effect_for="1", show="balance").as_pandas()
    out = capsys.readouterr().out
    assert len(balance) == 7 and (balance["difference after"].abs() < 1e-12).all()
    assert (balance["difference after"] < 0).any()  # the case of the book: a tiny negative difference
    rows = [line for line in out.splitlines() if line.startswith("  ") and line.rstrip().endswith("0.000")]
    assert len(rows) == 7, out
    assert "-0.000" not in out


def test_a_difference_that_rounds_to_zero_is_printed_without_a_sign():
    from simplydata.table.causal_words import _difference

    assert _difference(-1e-17) == " 0.000" and _difference(-0.0004) == " 0.000" and _difference(0.0) == " 0.000"
    assert _difference(-0.0006) == "-0.001" and _difference(0.0004) == " 0.000" and _difference(-1.762) == "-1.762"
