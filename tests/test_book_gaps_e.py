"""Book gaps, batch E1 (design BATCH_E_DESIGN_2026-12-20, approved by Manish 2026-12-20: "Yes start E").

N05 compare_averages_of(matched_by=, test_method="huynh-feldt"): the repeated-measures ANOVA with the Huynh-Feldt
    correction, R afex anova(correction = "HF"), checked against afex itself and against R car::Anova() of the wide
    lm (its summary(multivariate = FALSE) gives the HF epsilon and the HF p-value).
M06 explain(grouped_by=, p_value_by="kenward-roger"): t-tests with Kenward-Roger degrees of freedom and standard errors,
    R lmerTest contest(ddf = "Kenward-Roger") with pbkrtest, checked against lmerTest summary(ddf = "Kenward-Roger") and
    pbkrtest KRmodcomp().
AA15 find_change_points_in(based_on="ranks"): Pettitt's rank test for one change in level, R trend::pettitt.test().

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


def by_term(result):
    frame = result.as_pandas()
    return {row["term"]: row for row in frame.to_dict("records")}


# ---------------------------------------------------------------------------------------------------------------- N05
OBK_R = ("d <- afex::obk.long; "
         "a <- afex::aov_ez(id = 'id', dv = 'value', data = d, within = c('phase', 'hour'), "
         "between = c('treatment', 'gender')); "
         "t <- suppressWarnings(anova(a, correction = '{code}', es = 'ges')); s <- suppressWarnings(summary(a)); "
         "adj <- s$pval.adjustments; "
         "list(term = rownames(t), numdf = t[['num Df']], dendf = t[['den Df']], f = t$F, ges = t$ges, "
         "p = t[['Pr(>F)']], adj_term = rownames(adj), gg = unname(adj[, 'GG eps']), hf = unname(adj[, 'HF eps']), "
         "p_hf = unname(adj[, 'Pr(>F[HF])']))")


def obk():
    return sdata.get_example("obk.long", from_r_package="afex")


def obk_r(code):
    found = r(OBK_R.format(code=code), packages=("afex",))
    terms = [str(t).replace(":", " : ") for t in np.atleast_1d(found["term"])]
    return found, terms


OBK_GROUPS = ["phase", "hour", "treatment", "gender"]


def test_huynh_feldt_matches_afex_on_obk_long(needs_r, capsys):
    found, terms = obk_r("HF")
    result = obk().compare_averages_of("value", for_each_group_in=OBK_GROUPS, matched_by="id",
                                       test_method="huynh-feldt")
    got = by_term(result)
    assert len(terms) == 15 and result.count_rows() == 15
    for i, term in enumerate(terms):
        row = got[term]
        assert row["statistic"] == pytest.approx(float(found["f"][i]), rel=1e-9), term
        assert row["degrees of freedom 1"] == pytest.approx(float(found["numdf"][i]), rel=1e-9), term
        assert row["degrees of freedom 2"] == pytest.approx(float(found["dendf"][i]), rel=1e-9), term
        assert row["p-value"] == pytest.approx(float(found["p"][i]), rel=1e-9), term
        assert row["generalised eta-squared"] == pytest.approx(float(found["ges"][i]), rel=1e-9), term
    epsilons = dict(zip((str(t).replace(":", " : ") for t in found["adj_term"]), np.asarray(found["hf"], float)))
    gg = dict(zip((str(t).replace(":", " : ") for t in found["adj_term"]), np.asarray(found["gg"], float)))
    assert len(epsilons) == 12
    for term, eps in epsilons.items():
        assert got[term]["Huynh-Feldt epsilon"] == pytest.approx(eps, rel=1e-9), term
        assert got[term]["Greenhouse-Geisser epsilon"] == pytest.approx(gg[term], rel=1e-9), term
    # the help example of afex: HF eps 0.928 for phase, 0.559 for hour (checked in the design)
    assert got["phase"]["Huynh-Feldt epsilon"] == pytest.approx(0.927859403950418, rel=1e-9)
    assert got["hour"]["Huynh-Feldt epsilon"] == pytest.approx(0.559280181294146, rel=1e-9)
    out = capsys.readouterr().out
    assert '"phase": F = 16.1, df = 1.86 and 18.6 (Huynh-Feldt corrected)' in out
    assert 'anova(correction = "HF")' in out and 'anova(correction = "GG")' not in out
    assert "Greenhouse-Geisser corrected" not in out


def test_huynh_feldt_agrees_with_car_anova_of_the_wide_model(needs_r):
    # a second route: R car::Anova() of lm(cbind(...) ~ treatment * gender) with idata= and idesign=, whose
    # summary(multivariate = FALSE) gives the HF epsilon and the HF p-value (the code afex calls for its correction)
    found = r("d <- afex::obk.long; "
              "x <- stats::xtabs(value ~ id + interaction(phase, hour, sep = '_'), data = d); "
              "y <- matrix(unclass(x), nrow = nrow(x), dimnames = dimnames(x)); "
              "who <- unique(d[, c('id', 'treatment', 'gender')]); who <- who[match(rownames(y), who$id), ]; "
              "m <- lm(y ~ treatment * gender, data = who, contrasts = list(treatment = 'contr.sum', "
              "gender = 'contr.sum')); "
              "cells <- strsplit(colnames(y), '_'); idata <- data.frame(phase = factor(sapply(cells, `[`, 1)), "
              "hour = factor(sapply(cells, `[`, 2))); "
              "a <- car::Anova(m, idata = idata, idesign = ~ phase * hour, type = 3); "
              "s <- suppressWarnings(summary(a, multivariate = FALSE)); adj <- s$pval.adjustments; "
              "list(term = rownames(adj), hf = unname(adj[, 'HF eps']), p_hf = unname(adj[, 'Pr(>F[HF])']))",
              packages=("afex", "car"))
    car_hf = dict(zip(np.atleast_1d(found["term"]), np.asarray(found["hf"], float)))
    car_p = dict(zip(np.atleast_1d(found["term"]), np.asarray(found["p_hf"], float)))
    got = by_term(quiet(obk().compare_averages_of, "value", for_each_group_in=OBK_GROUPS, matched_by="id",
                        test_method="huynh-feldt"))
    assert len(car_hf) == 12
    for term in ("phase", "hour", "phase:hour", "treatment:phase", "gender:hour"):
        ours = got[term.replace(":", " : ")]
        assert ours["Huynh-Feldt epsilon"] == pytest.approx(car_hf[term], rel=1e-8), term
        assert ours["p-value"] == pytest.approx(car_p[term], rel=1e-8), term


def test_huynh_feldt_does_not_depend_on_row_order(needs_r):
    frame = obk().as_pandas()
    shuffled = frame.sample(frac=1, random_state=3).reset_index(drop=True)
    a = by_term(quiet(sdata.table(frame).compare_averages_of, "value", for_each_group_in=OBK_GROUPS, matched_by="id",
                      test_method="huynh-feldt"))
    b = by_term(quiet(sdata.table(shuffled).compare_averages_of, "value", for_each_group_in=OBK_GROUPS,
                      matched_by="id", test_method="huynh-feldt"))
    assert len(a) == 15 and set(a) == set(b)
    for term in a:
        assert b[term]["p-value"] == pytest.approx(a[term]["p-value"], rel=1e-12), term


def test_huynh_feldt_epsilon_above_1_is_used_as_1_and_said(needs_r, capsys):
    # the marks practice table: R afex summary(a)$pval.adjustments gives HF eps 1.01243336603657 for subject, and
    # anova(a, correction = "HF") uses 1 (car warns "HF eps > 1 treated as 1"): df 2 and 34, p = Pr(>F[HF])
    found = r("d <- data.frame(y = y, id = id, s = s); a <- afex::aov_ez(id = 'id', dv = 'y', data = d, within = 's'); "
              "t <- suppressWarnings(anova(a, correction = 'HF')); adj <- suppressWarnings(summary(a))$pval.adjustments; "
              "list(hf = adj[1, 'HF eps'], p = t[['Pr(>F)']], numdf = t[['num Df']], dendf = t[['den Df']])",
              packages=("afex",), **_marks_values())
    assert first(found["hf"]) > 1
    marks = sdata.get_example("marks")
    got = marks.compare_averages_of("marks", for_each_group_in="subject", matched_by="name", test_method="huynh-feldt")
    row = got.as_pandas().iloc[0]
    assert got.count_rows() == 1
    assert row["Huynh-Feldt epsilon"] == pytest.approx(first(found["hf"]), rel=1e-9)
    assert row["degrees of freedom 1"] == pytest.approx(first(found["numdf"]), rel=1e-12) == 2
    assert row["degrees of freedom 2"] == pytest.approx(first(found["dendf"]), rel=1e-12) == 34
    assert row["p-value"] == pytest.approx(first(found["p"]), rel=1e-9)
    out = capsys.readouterr().out
    assert "(Huynh-Feldt epsilon 1.01, used as 1, so no correction is made)" in out
    assert "HF eps > 1" not in out  # R's own warning is said in plain words instead
    assert "corrected)" not in out


def _marks_values():
    frame = sdata.get_example("marks").as_pandas()
    return {"y": frame["marks"].to_numpy(dtype=float), "id": frame["name"].to_numpy(dtype=object),
            "s": frame["subject"].to_numpy(dtype=object)}


def test_greenhouse_geisser_stays_the_default_and_can_be_named(needs_r, capsys):
    marks = sdata.get_example("marks")
    default = marks.compare_averages_of("marks", for_each_group_in="subject", matched_by="name").as_pandas()
    out = capsys.readouterr().out
    named = quiet(marks.compare_averages_of, "marks", for_each_group_in="subject", matched_by="name",
                  test_method="greenhouse-geisser").as_pandas()
    assert len(default) == 1
    assert default.iloc[0]["degrees of freedom 2"] == pytest.approx(30.92087921751, rel=1e-9)
    assert named.iloc[0]["degrees of freedom 2"] == default.iloc[0]["degrees of freedom 2"]
    # both epsilons in the table and on the sphericity line, whatever the correction
    assert default.iloc[0]["Huynh-Feldt epsilon"] == pytest.approx(1.01243336603657, rel=1e-9)
    assert "Greenhouse-Geisser epsilon 0.909, Huynh-Feldt epsilon 1.01." in out
    assert "(Greenhouse-Geisser corrected)" in out


@pytest.mark.parametrize("given, chosen", [("hf", "huynh-feldt"), ("HF", "huynh-feldt"), ("huynh feldt", "huynh-feldt"),
                                           ("Huynh-Feldt", "huynh-feldt"), ("less strict", "huynh-feldt"),
                                           ("gg", "greenhouse-geisser"), ("greenhouse geisser", "greenhouse-geisser")])
def test_repeated_corrections_read_their_other_names(needs_r, given, chosen):
    marks = sdata.get_example("marks")
    a = quiet(marks.compare_averages_of, "marks", for_each_group_in=["subject", "class"], matched_by="name",
              test_method=given).as_pandas()
    b = quiet(marks.compare_averages_of, "marks", for_each_group_in=["subject", "class"], matched_by="name",
              test_method=chosen).as_pandas()
    assert len(a) == 3
    assert list(a["degrees of freedom 2"]) == list(b["degrees of freedom 2"])


def test_huynh_feldt_in_a_mixed_design_with_epsilon_below_1(needs_r, capsys):
    found, terms = obk_r("HF")
    got = by_term(obk().compare_averages_of("value", for_each_group_in=OBK_GROUPS, matched_by="id",
                                            test_method="huynh-feldt"))
    out = capsys.readouterr().out
    i = terms.index("treatment : phase")
    assert got["treatment : phase"]["degrees of freedom 2"] == pytest.approx(float(found["dendf"][i]), rel=1e-9)
    assert "the interaction treatment : phase: F = 4.85, df = 3.71 and 18.6 (Huynh-Feldt corrected)" in out
    assert '"treatment": F = 3.94, df = 2.00 and 10.0, generalised' in out  # independent groups: nothing to correct
    assert "Huynh-Feldt epsilon 0.928" in out and "Greenhouse-Geisser epsilon 0.800" in out


def test_huynh_feldt_says_when_there_is_nothing_to_correct(needs_r, capsys):
    # Student's sleep data: two repeated groups, so afex gives no epsilon and keeps df 1 and 9
    extra = [0.7, -1.6, -0.2, -1.2, -0.1, 3.4, 3.7, 0.8, 0.0, 2.0, 1.9, 0.8, 1.1, 0.1, -0.1, 4.4, 5.5, 1.6, 4.6, 3.4]
    sleep = sdata.table(pd.DataFrame({"extra": extra, "group": [1] * 10 + [2] * 10, "ID": list(range(1, 11)) * 2}))
    sleep.compare_averages_of("extra", for_each_group_in="group", matched_by="ID", test_method="huynh-feldt")
    out = capsys.readouterr().out
    assert '"group": F = 16.5, df = 1.00 and 9.00 (two matched groups, so no correction is needed)' in out
    assert "nothing for Huynh-Feldt's correction to correct" in out
    assert "Greenhouse-Geisser" not in out
    # 3 people, 5 groups: no epsilon from afex
    rows = [{"id": s, "t": t} for s in range(3) for t in "abcde"]
    frame = pd.DataFrame(rows).assign(y=[float((i * 7) % 11) / 2 for i in range(len(rows))])
    sdata.table(frame).compare_averages_of("y", for_each_group_in="t", matched_by="id", test_method="huynh-feldt")
    out = capsys.readouterr().out
    assert ('"t": F = 0.968, df = 4.00 and 8.00 (afex could not estimate Huynh-Feldt\'s epsilon, so the degrees of '
            "freedom are not corrected)") in out


@pytest.mark.parametrize("options, words", [
    ({"for_each_group_in": "class", "test_method": "huynh-feldt"}, "goes with matched_by="),
    ({"for_each_group_in": "subject", "matched_by": "name", "test_method": "huynh-feld"},
     '"greenhouse-geisser" (the default) or "huynh-feldt"'),
    ({"for_each_group_in": "subject", "matched_by": "name", "test_method": "welch"},
     '"greenhouse-geisser" (the default) or "huynh-feldt"'),
    ({"for_each_group_in": "subject", "matched_by": "name", "test_method": "huynh-feldt",
      "based_on": "trimmed averages"}, "WRS2::rmanova"),
    ({"for_each_group_in": "subject", "matched_by": "name", "based_on": "ranks"}, "leave out based_on="),
])
def test_huynh_feldt_stops_with_advice(options, words):
    marks = sdata.get_example("marks")
    with pytest.raises(SimplydataError) as stop:
        marks.compare_averages_of("marks", **options)
    assert words in str(stop.value)


def test_huynh_feldt_without_matched_by_names_the_call_that_works():
    with pytest.raises(SimplydataError) as stop:
        sdata.get_example("marks").compare_averages_of("marks", for_each_group_in="subject", test_method="hf")
    said = str(stop.value)
    assert 'matched_by="name", test_method="huynh-feldt")' in said
    assert said[0].isupper()


# ---------------------------------------------------------------------------------------------------------------- M06
SLEEP_KR = ("m <- lmerTest::lmer(Reaction ~ Days + (1 | Subject), data = lme4::sleepstudy, REML = TRUE); "
            "s <- coef(summary(m, ddf = '{ddf}')); "
            "ci <- lmerTest::contest(m, c(0, 1), ddf = '{ddf}', confint = TRUE, joint = FALSE); "
            "list(b = s[, 'Estimate'], se = s[, 'Std. Error'], df = s[, 'df'], p = s[, 'Pr(>|t|)'], "
            "low = ci$lower, high = ci$upper)")


def sleepstudy():
    return sdata.get_example("sleepstudy", from_r_package="lme4")


def test_kenward_roger_matches_lmertest_on_sleepstudy(needs_r, capsys):
    want = r(SLEEP_KR.format(ddf="Kenward-Roger"), packages=("lmerTest", "pbkrtest"))
    result = sleepstudy().explain("Reaction", using=["Days"], grouped_by="Subject", p_value_by="kenward-roger")
    got = by_term(result)
    assert result.count_rows() == 2
    for i, term in enumerate(["(intercept)", "Days"]):
        assert got[term]["estimate"] == pytest.approx(float(want["b"][i]), rel=1e-6), term
        assert got[term]["standard error"] == pytest.approx(float(want["se"][i]), rel=1e-6), term
        assert got[term]["degrees of freedom"] == pytest.approx(float(want["df"][i]), rel=1e-6), term
        assert got[term]["p-value"] == pytest.approx(float(want["p"][i]), rel=1e-6), term
    assert got["Days"]["95 % CI low"] == pytest.approx(first(want["low"]), rel=1e-6)
    assert got["Days"]["95 % CI high"] == pytest.approx(first(want["high"]), rel=1e-6)
    # balanced: Kenward-Roger and Satterthwaite give the same df here (161 for Days)
    satt = r(SLEEP_KR.format(ddf="Satterthwaite"), packages=("lmerTest",))
    assert got["Days"]["degrees of freedom"] == pytest.approx(float(satt["df"][1]), rel=1e-6)
    assert got["Days"]["degrees of freedom"] == pytest.approx(161, rel=1e-6)
    out = capsys.readouterr().out
    assert "Kenward-Roger degrees of freedom and standard errors" in out
    assert 'contest(ddf = "Kenward-Roger")' in out and "pbkrtest" in out
    assert "REML" in out


def blackmore():
    frame = sdata.get_example("Blackmore", from_r_package="carData").as_pandas()
    frame["lex"] = np.log2(frame["exercise"] + 5 / 60)
    return sdata.table(frame)


BLACKMORE_R = ("d <- carData::Blackmore; d$lex <- log2(d$exercise + 5/60); "
               "m <- lmerTest::lmer(lex ~ age * group + (1 | subject), data = d, REML = TRUE); "
               "s <- coef(summary(m, ddf = '{ddf}')); "
               "list(b = s[, 'Estimate'], se = s[, 'Std. Error'], df = s[, 'df'], p = s[, 'Pr(>|t|)'])")


def test_kenward_roger_on_unbalanced_data_differs_from_satterthwaite_as_lmertest_says(needs_r):
    want = r(BLACKMORE_R.format(ddf="Kenward-Roger"), packages=("lmerTest", "pbkrtest", "carData"))
    satt = r(BLACKMORE_R.format(ddf="Satterthwaite"), packages=("lmerTest", "carData"))
    result = quiet(blackmore().explain, "lex", using=["age", "group", "age : group"], grouped_by="subject",
                   p_value_by="kenward-roger")
    got = by_term(result)
    terms = ["(intercept)", "age", "group (patient)", "age : group (patient)"]
    assert result.count_rows() == 4
    for i, term in enumerate(terms):
        assert got[term]["standard error"] == pytest.approx(float(want["se"][i]), rel=1e-6), term
        assert got[term]["degrees of freedom"] == pytest.approx(float(want["df"][i]), rel=1e-6), term
        assert got[term]["p-value"] == pytest.approx(float(want["p"][i]), rel=1e-6), term
    # simplydata's adjusted standard error is larger than lmerTest's Satterthwaite one, and the df differ
    assert got["age"]["standard error"] > float(satt["se"][1])
    assert got["age"]["degrees of freedom"] != pytest.approx(float(satt["df"][1]), rel=1e-4)


def test_kenward_roger_whole_column_test_matches_pbkrtest_krmodcomp(needs_r, capsys):
    # Diet has 4 groups: one F test of the whole column, R pbkrtest KRmodcomp(m, m0) and lmerTest anova(ddf = "KR")
    want = r("d <- datasets::ChickWeight; m <- lmerTest::lmer(weight ~ Time + Diet + (1 | Chick), data = d); "
             "m0 <- lme4::lmer(weight ~ Time + (1 | Chick), data = d); k <- pbkrtest::KRmodcomp(m, m0)$test; "
             "a <- anova(m, ddf = 'Kenward-Roger'); "
             "list(f = k['Ftest', 'stat'], ddf = k['Ftest', 'ddf'], p = k['Ftest', 'p.value'], "
             "f_a = a['Diet', 'F value'], ddf_a = a['Diet', 'DenDF'])",
             packages=("lmerTest", "pbkrtest"))
    chicks = sdata.get_example("ChickWeight", from_r_package="datasets")
    got = by_term(chicks.explain("weight", using=["Time", "Diet"], grouped_by="Chick", p_value_by="kenward-roger"))
    out = capsys.readouterr().out
    whole = got["Diet (whole column)"]
    assert whole["statistic"] == pytest.approx(first(want["f_a"]), rel=1e-6)
    assert whole["statistic"] == pytest.approx(first(want["f"]), rel=1e-6)
    assert whole["degrees of freedom"] == 3
    assert whole["p-value"] == pytest.approx(first(want["p"]), rel=1e-6)
    # the denominator df is printed (the result table keeps one df column, as with Satterthwaite)
    assert first(want["ddf_a"]) == pytest.approx(first(want["ddf"]), rel=1e-6)
    assert f"F test (Kenward-Roger) (F = 6.27, df = 3 and {first(want['ddf']):.3g})" in out


def test_kenward_roger_with_own_slopes_matches_lmertest(needs_r):
    want = r("m <- lmerTest::lmer(Reaction ~ Days + (Days | Subject), data = lme4::sleepstudy, REML = TRUE); "
             "s <- coef(summary(m, ddf = 'Kenward-Roger')); list(se = s[, 'Std. Error'], df = s[, 'df'])",
             packages=("lmerTest", "pbkrtest"))
    got = by_term(quiet(sleepstudy().explain, "Reaction", using=["Days"], grouped_by="Subject", own_slope_for="Days",
                        p_value_by="kenward-roger"))
    assert len(got) == 2
    assert got["Days"]["degrees of freedom"] == pytest.approx(float(want["df"][1]), rel=1e-5)
    assert got["Days"]["standard error"] == pytest.approx(float(want["se"][1]), rel=1e-5)


@pytest.mark.parametrize("given", ["kr", "KR", "Kenward Roger", "Kenward-Roger", "few groups, adjusted errors"])
def test_kenward_roger_reads_its_other_names(needs_r, given):
    a = by_term(quiet(sleepstudy().explain, "Reaction", using=["Days"], grouped_by="Subject", p_value_by=given))
    assert len(a) == 2
    want = r(SLEEP_KR.format(ddf="Kenward-Roger"), packages=("lmerTest", "pbkrtest"))
    assert a["Days"]["degrees of freedom"] == pytest.approx(float(want["df"][1]), rel=1e-6)


def test_kenward_roger_notes_large_tables(needs_r, capsys, monkeypatch):
    from simplydata.table import models

    monkeypatch.setattr(models, "KENWARD_ROGER_NOTE_ROWS", 100)  # sleepstudy has 180 rows
    sleepstudy().explain("Reaction", using=["Days"], grouped_by="Subject", p_value_by="kenward-roger")
    out = capsys.readouterr().out
    assert "Note: Kenward-Roger works with a matrix of 180 by 180 rows" in out
    assert 'p_value_by="satterthwaite"' in out
    monkeypatch.setattr(models, "KENWARD_ROGER_NOTE_ROWS", 3000)
    sleepstudy().explain("Reaction", using=["Days"], grouped_by="Subject", p_value_by="kenward-roger")
    assert "Note: Kenward-Roger works with a matrix" not in capsys.readouterr().out


@pytest.mark.parametrize("options, words", [
    ({"p_value_by": "kenward-roger"}, "Kenward-Roger is for mixed models"),
    ({"p_value_by": "kenward-roger", "outcome": "yes or no"}, 'not for outcome="yes or no". Leave out p_value_by='),
    ({"p_value_by": "kenward-roger", "grouped_by": "school", "outcome": "yes or no"},
     'p_value_by="kenward-roger" is for outcome="numbers"'),
    ({"p_value_by": "kenward-rogers", "grouped_by": "school"},
     '"wald" (the default, Wald z-tests), "satterthwaite"'),
    ({"p_value_by": "kenward-rogers", "grouped_by": "school"}, '"kenward-roger"'),
    ({"p_value_by": "kenward-roger", "grouped_by": "school", "effects": "for the whole population"},
     "not for GEE"),
])
def test_kenward_roger_stops_with_advice(options, words):
    school = sdata.get_example("school")
    column = "passed" if options.get("outcome") == "yes or no" else "marks"
    with pytest.raises(SimplydataError) as stop:
        school.explain(column, using=["hours"], **options)
    assert words in str(stop.value)


# --------------------------------------------------------------------------------------------------------------- AA15
PETTITT_R = ("p <- trend::pettitt.test(x); k <- unname(p$estimate); n <- length(x); "
             "list(u = unname(p$statistic), p = p$p.value, k = k, a1 = mean(x[1:k[1]]), a2 = mean(x[(k[1] + 1):n]), "
             "s1 = stats::sd(x[1:k[1]]), s2 = stats::sd(x[(k[1] + 1):n]))")


def nile():
    return sdata.get_example("Nile", from_r_package="datasets")


def test_pettitt_matches_trend_on_the_nile(needs_r, capsys):
    want = r("x <- as.numeric(datasets::Nile); " + PETTITT_R, packages=("trend",))
    assert first(want["u"]) == 1617 and first(want["k"]) == 28  # trend's help: the change after 1898 (Cobb 1978)
    result = nile().find_change_points_in("Nile", sorted_by="time", based_on="ranks")
    rows = result.as_pandas().to_dict("records")
    assert len(rows) == 2
    one, two = rows
    assert (one["piece"], one["from"], one["to"], one["readings"]) == (1, 1871, 1898, 28)
    assert (two["piece"], two["from"], two["to"], two["readings"]) == (2, 1899, 1970, 72)
    assert one["average"] == pytest.approx(first(want["a1"]), rel=1e-12)
    assert two["average"] == pytest.approx(first(want["a2"]), rel=1e-12)
    assert one["standard deviation"] == pytest.approx(first(want["s1"]), rel=1e-12)
    assert two["standard deviation"] == pytest.approx(first(want["s2"]), rel=1e-12)
    for row in rows:
        assert row["statistic"] == pytest.approx(1617, rel=1e-12)
        assert row["p-value"] == pytest.approx(first(want["p"]), rel=1e-12)
    assert first(want["p"]) == pytest.approx(3.59102217693629e-07, rel=1e-9)
    out = capsys.readouterr().out
    assert ('The most likely change in "Nile" is after 1898: the average is 1098 up to 1898, then 850 from 1899 on '
            "(Pettitt's test, U* = 1617).") in out
    assert "fewer than 1 in 10,000" in out and "p < 0.0001" in out
    assert "approximation" in out and "one change" in out
    assert "trend::pettitt.test" in out


def test_pettitt_without_sorted_by_counts_positions_from_0(needs_r):
    pages = [float(v) for v in np.atleast_1d(r("e <- new.env(); utils::data('PagesData', package = 'trend', envir = e); as.numeric(e$PagesData)", packages=("trend",)))]
    want = r(PETTITT_R, packages=("trend",), x=np.asarray(pages))
    assert len(pages) == 40 and first(want["k"]) == 17
    rows = quiet(sdata.table({"x": pages}).find_change_points_in, "x", based_on="ranks").as_pandas()
    assert len(rows) == 2
    assert (rows.loc[0, "from"], rows.loc[0, "to"], rows.loc[1, "from"], rows.loc[1, "to"]) == (0, 16, 17, 39)
    assert rows.loc[0, "statistic"] == pytest.approx(first(want["u"]), rel=1e-12) == 232
    assert rows.loc[0, "p-value"] == pytest.approx(first(want["p"]), rel=1e-12)


def test_pettitt_sorts_by_sorted_by_first(needs_r):
    frame = nile().as_pandas()
    shuffled = frame.sample(frac=1, random_state=7).reset_index(drop=True)
    a = quiet(sdata.table(frame).find_change_points_in, "Nile", sorted_by="time", based_on="ranks").as_pandas()
    b = quiet(sdata.table(shuffled).find_change_points_in, "Nile", sorted_by="time", based_on="ranks").as_pandas()
    assert len(a) == 2
    pd.testing.assert_frame_equal(a, b)


def test_pettitt_for_each_group_tests_each_group(needs_r):
    river = sdata.get_example("river")
    frame = river.as_pandas()
    result = quiet(river.find_change_points_in, "nitrate", sorted_by="date", for_each_group_in="station",
                   based_on="ranks").as_pandas()
    stations = sorted(frame["station"].unique())
    assert len(stations) >= 2 and len(result) == 2 * len(stations)
    for station in stations:
        part = frame[frame["station"] == station].sort_values("date")
        want = r(PETTITT_R, packages=("trend",), x=part["nitrate"].to_numpy(dtype=float))
        mine = result[result["station"] == station]
        assert len(mine) == 2
        assert mine["statistic"].iloc[0] == pytest.approx(first(want["u"]), rel=1e-12), station
        assert mine["p-value"].iloc[0] == pytest.approx(first(want["p"]), rel=1e-12), station
        assert int(mine["readings"].iloc[0]) == int(first(want["k"])), station


def test_pettitt_large_p_value_says_the_data_cannot_tell(needs_r, capsys):
    x = [5.0, 7.0, 6.0, 8.0, 5.5, 7.5, 6.5, 6.0, 7.0, 5.0, 8.0, 6.0]
    want = r(PETTITT_R, packages=("trend",), x=np.asarray(x))
    assert first(want["p"]) > 0.05
    quiet_result = sdata.table({"x": x}).find_change_points_in("x", based_on="ranks")
    out = capsys.readouterr().out
    assert quiet_result.count_rows() == 2
    assert "no clear sign of a change in level" in out
    assert "only the most likely place if there is one" in out


def test_pettitt_says_when_the_largest_statistic_is_at_several_places(needs_r, capsys):
    # R: pettitt.test(c(1, 2, 1, 2)) gives K = 1 and 3 (|U| = 2 at both)
    want = r(PETTITT_R, packages=("trend",), x=np.asarray([1.0, 2.0, 1.0, 2.0]))
    assert list(np.atleast_1d(want["k"]).astype(int)) == [1, 3]
    rows = sdata.table({"x": [1.0, 2.0, 1.0, 2.0]}).find_change_points_in("x", based_on="ranks").as_pandas()
    out = capsys.readouterr().out
    assert len(rows) == 2 and rows.loc[0, "to"] == 0
    assert "as large after reading 0 and after reading 2" in out


def test_pettitt_notes_many_ties(needs_r, capsys):
    x = [1.0, 1.0, 1.0, 1.0, 2.0, 2.0, 2.0, 3.0, 3.0, 3.0, 3.0, 4.0]
    sdata.table({"x": x}).find_change_points_in("x", based_on="ranks")
    assert "share their value with another" in capsys.readouterr().out


@pytest.mark.parametrize("options, words", [
    ({"based_on": "ranks", "penalty": "bic"}, "Leave out penalty="),
    ({"based_on": "ranks", "change": "average and spread"}, "one shift in level"),
    ({"based_on": "medians"}, '"averages"'),
    ({"based_on": "medians"}, '"ranks"'),
])
def test_pettitt_stops_with_advice(options, words):
    with pytest.raises(SimplydataError) as stop:
        sdata.table({"x": [1.0, 2.0, 3.0, 4.0, 5.0]}).find_change_points_in("x", **options)
    assert words in str(stop.value)


def test_pettitt_needs_readings_that_vary_and_at_least_4(needs_r):
    with pytest.raises(SimplydataError, match="at least 4 readings"):
        sdata.table({"x": [1.0, 2.0, 3.0]}).find_change_points_in("x", based_on="ranks")
    with pytest.raises(SimplydataError, match="readings that vary"):
        sdata.table({"x": [2.0] * 6}).find_change_points_in("x", based_on="ranks")


# ---------------------------------------------------------------- the fix round of the review of PR #171 (2026-12-20)
def test_kenward_roger_stop_without_groups_makes_no_claim_about_exact_tests():
    school = sdata.get_example("school")
    for column, outcome in (("marks", "numbers"), ("passed", "yes or no"), ("days_absent", "counts")):
        with pytest.raises(SimplydataError) as stop:
            school.explain(column, using=["hours"], outcome=outcome, p_value_by="kenward-roger")
        text = str(stop.value)
        assert "exact t-tests" not in text, outcome  # yes/no and count models get Wald z-tests
        assert text[0].isupper(), text


def test_kenward_roger_printout_names_only_what_runs(needs_r, capsys):
    sleepstudy().explain("Reaction", using=["Days"], grouped_by="Subject", p_value_by="kenward-roger")
    out = capsys.readouterr().out
    line = next(x for x in out.splitlines() if x.startswith("P-values:"))
    assert "summary()" not in line
    assert 'contest(ddf = "Kenward-Roger")' in line and "vcovAdj()" in line


def test_kenward_roger_with_crossed_groups_matches_lmertest(needs_r):
    # the crossed branch of lmer_r: R lmerTest lmer(distance ~ age + (1 | Subject) + (1 | Sex)), summary(ddf = "KR")
    want = r("d <- as.data.frame(nlme::Orthodont); d$Subject <- as.character(d$Subject); "
             "d$Sex <- as.character(d$Sex); "
             "m <- lmerTest::lmer(distance ~ age + (1 | Subject) + (1 | Sex), data = d, REML = TRUE); "
             "s <- coef(summary(m, ddf = 'Kenward-Roger')); "
             "list(b = s[, 'Estimate'], se = s[, 'Std. Error'], df = s[, 'df'], p = s[, 'Pr(>|t|)'])",
             packages=("lmerTest", "pbkrtest", "nlme"))
    table = sdata.get_example("Orthodont", from_r_package="nlme")
    result = quiet(table.explain, "distance", using=["age"], grouped_by="Subject", crossed_with="Sex",
                   p_value_by="kenward-roger")
    got = by_term(result)
    assert result.count_rows() == 2
    for i, term in enumerate(["(intercept)", "age"]):
        assert got[term]["estimate"] == pytest.approx(float(want["b"][i]), rel=1e-6), term
        assert got[term]["standard error"] == pytest.approx(float(want["se"][i]), rel=1e-6), term
        assert got[term]["degrees of freedom"] == pytest.approx(float(want["df"][i]), rel=1e-6), term
        assert got[term]["p-value"] == pytest.approx(float(want["p"][i]), rel=1e-6), term


@pytest.mark.parametrize("x, k", [([10.0, 1.0, 2.0, 1.0, 2.0], 1), ([2.0, 1.0, 2.0, 1.0, 10.0], 4)])
def test_pettitt_change_at_either_end_gives_a_piece_of_one_reading(needs_r, x, k):
    want = r(PETTITT_R, packages=("trend",), x=np.asarray(x))
    assert int(first(want["k"])) == k and first(want["u"]) == 4 and first(want["p"]) == 1
    rows = quiet(sdata.table({"x": x}).find_change_points_in, "x", based_on="ranks").as_pandas()
    assert len(rows) == 2
    assert list(rows["from"]) == [0, k] and list(rows["to"]) == [k - 1, len(x) - 1]
    assert list(rows["readings"]) == [k, len(x) - k]
    assert rows.loc[0, "average"] == pytest.approx(first(want["a1"]), rel=1e-12)
    assert rows.loc[1, "average"] == pytest.approx(first(want["a2"]), rel=1e-12)
    one = 0 if k == 1 else 1  # the piece of one reading has no standard deviation, as R sd() of one value
    assert np.isnan(rows.loc[one, "standard deviation"])
    assert rows.loc[1 - one, "standard deviation"] == pytest.approx(first(want["s2" if one == 0 else "s1"]),
                                                                     rel=1e-12)
    assert list(rows["statistic"]) == [4, 4] and list(rows["p-value"]) == [1, 1]


def test_pettitt_p_value_above_one_half_is_not_printed_as_exact(needs_r, capsys):
    x = [1.0, 4.0, 2.0, 3.0, 1.0, 4.0, 2.0, 3.0]
    want = r(PETTITT_R, packages=("trend",), x=np.asarray(x))
    assert first(want["p"]) == 1  # trend's min(1, 2 exp(...)): the cap
    rows = sdata.table({"x": x}).find_change_points_in("x", based_on="ranks").as_pandas()
    out = capsys.readouterr().out
    assert len(rows) == 2 and list(rows["p-value"]) == [1, 1]  # the result keeps trend's value
    assert "p = 1.000" not in out and "almost all of 100" not in out
    assert "0.5 or more" in out and "only a rough guide" in out and "the most the formula allows" in out
    # above 0.5 but below the cap (R: p = 0.708): rough, with no cap words and no number given as exact
    y = [-0.62, -2.21, 1.12, -0.04, -0.02, 0.94, 0.82, 0.59, 0.92, 0.78, 0.07, -1.99]
    p = first(r(PETTITT_R, packages=("trend",), x=np.asarray(y))["p"])
    assert 0.5 < p < 1
    sdata.table({"x": y}).find_change_points_in("x", based_on="ranks")
    out = capsys.readouterr().out
    assert "only a rough guide" in out and "the most the formula allows" not in out and "p = 0.7" not in out
    # below 0.5 the p-value sentence is given as before (PagesData: p = 0.0146)
    e = r("e <- new.env(); utils::data('PagesData', package = 'trend', envir = e); as.numeric(e$PagesData)",
          packages=("trend",))
    sdata.table({"x": np.asarray(e, float)}).find_change_points_in("x", based_on="ranks")
    out = capsys.readouterr().out
    assert "(p = 0.015)" in out and "only a rough guide" not in out


# the book said the three methods were missing; the checklist marks them covered, so the book must not say so
MISSING_CLAIMS = {"N05": ("Huynh-Feldt", "ch12_repeated_measures"), "M06": ("Kenward-Roger", "ch12_repeated_measures"),
                  "AA15": ("Pettitt", "ch18_time_series"),
                  # batch E2: tests of linear hypotheses and the added-variable / component-plus-residual pictures
                  "O21": ("linear hypothes", "ch09_checking_models"), "O20": ("added-variable", "ch09_checking_models"),
                  # batch E3: charts of model averages, chances made elsewhere, exact matching
                  "O18": ("draw", "ch08_regression"), "R07": ("chances made elsewhere", "ch13_agreement_and_diagnosis"),
                  "AD02": ("xact matching", "ch20_cause_and_effect")}


@pytest.mark.parametrize("row", sorted(MISSING_CLAIMS))
def test_the_book_does_not_call_a_covered_method_missing(row):
    import re
    import sys
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(root / "docs"))
    from stats_book import plan

    status = {r["id"]: r["status"] for r in plan.checklist()}
    assert status[row] == "covered"
    name, chapter = MISSING_CLAIMS[row]
    text = " ".join((root / "docs" / "stats_book" / f"{chapter}.py").read_text(encoding="utf-8").split())
    text = text.replace('" "', "")  # join the pieces of each Python string
    sentences = re.split(r"(?<=[.;])\s+", text)
    missing = re.compile(r"not in (simplydata|explain\(\))|not yet in simplydata|simplydata lacks|R's trend package|"
                         r"gives neither yet")
    wrong = [s for s in sentences if name in s and missing.search(s)]
    assert not wrong, f"{row} is covered, but the book says {name} is missing: {wrong}"


# ================================================================================================ batch E2
# O21 explain(test_whether=): tests of linear hypotheses, statsmodels f_test() / wald_test(scalar=True), checked against
#     R car::linearHypothesis() itself (Fox's own example, Duncan: "income = education").
# O20 check_model_of(show="what each column adds" / "bends in each column"): added-variable and
#     component-plus-residual pictures, statsmodels plot_partregress / plot_ccpr, checked against the numbers behind
#     R car avPlots() / crPlots(): residuals(lm(y ~ others)), residuals(lm(x ~ others)) and residuals(m, "partial").

def duncan():
    return sdata.get_example("Duncan", from_r_package="carData")


# made-up tables in the shape of Duncan and mtcars, for the checks that need no R (they run without R too)
def made_up_duncan():
    rng = np.random.default_rng(173)
    kind = np.array(["bc", "prof", "wc"] * 15)
    income, education = rng.uniform(5, 80, 45), rng.uniform(5, 100, 45)
    prestige = 0.6 * income + 0.5 * education + 10 * (kind == "prof") + rng.normal(0, 10, 45)
    return sdata.table(pd.DataFrame({"prestige": prestige, "income": income, "education": education, "type": kind}))


def made_up_cars():
    rng = np.random.default_rng(32)
    wt, hp, qsec = rng.uniform(1.5, 5.5, 32), rng.uniform(50, 330, 32), rng.uniform(14.5, 23, 32)
    mpg = 37 - 3.9 * wt - 0.03 * hp + 0.5 * (qsec - 18) + rng.normal(0, 2.5, 32)
    am = rng.binomial(1, 1 / (1 + np.exp(-(6 - 2 * wt)))).astype(float)
    cyl = np.repeat([4.0, 6.0, 8.0], [11, 7, 14])
    return sdata.table(pd.DataFrame({"mpg": mpg, "wt": wt, "hp": hp, "qsec": qsec, "cyl": cyl, "am": am}))


LH_LM = ("m <- lm({formula}, data = {data}{weights}); h <- car::linearHypothesis(m, hyp{vcov}); "
         "list(f = h$F[2], df = h$Df[2], df2 = h$Res.Df[2], p = h[['Pr(>F)']][2])")
LH_GLM = ("m <- {fit}; h <- car::linearHypothesis(m, hyp{vcov}); "
          "list(chi = h$Chisq[2], df = h$Df[2], p = h[['Pr(>Chisq)']][2])")


def lh_lm(hyp, formula="prestige ~ income + education", data="carData::Duncan", weights="", vcov=""):
    return r(LH_LM.format(formula=formula, data=data, weights=weights, vcov=vcov), packages=("car", "carData", "sandwich"),
             hyp=np.asarray(hyp, dtype=object).astype(str))


def hypothesis_row(result):
    frame = result.as_pandas()
    rows = frame[frame["term"].str.endswith("(test)")]
    assert len(rows) == 1
    return rows.iloc[0]


@pytest.mark.parametrize("ours, theirs", [
    ("income = education", ["income = education"]),
    (["income = 0", "education = 0"], ["income = 0", "education = 0"]),
    ("income = 2 * education", ["income = 2 * education"]),
    ("income + education = 1", ["income + education = 1"]),
    ("(intercept) = -6", ["(Intercept) = -6"]),
])
def test_linear_hypothesis_matches_car_on_duncan(needs_r, capsys, ours, theirs):
    want = lh_lm(theirs)
    result = duncan().explain("prestige", using=["income", "education"], test_whether=ours)
    assert result.count_rows() == 4  # the 3 effects and the test
    row = hypothesis_row(result)
    assert row["statistic name"] == "F"
    assert row["statistic"] == pytest.approx(first(want["f"]), rel=1e-9)
    assert row["degrees of freedom 1"] == pytest.approx(first(want["df"]), rel=1e-12)
    assert row["degrees of freedom 2"] == pytest.approx(first(want["df2"]), rel=1e-12)
    assert row["p-value"] == pytest.approx(first(want["p"]), rel=1e-9)
    out = capsys.readouterr().out
    assert "Method: statsmodels OLS f_test(" in out and "car::linearHypothesis(m, " in out


def test_linear_hypothesis_printout_is_true_for_a_large_and_a_small_p_value(needs_r, capsys):
    duncan().explain("prestige", using=["income", "education"], test_whether="income = education")
    out = capsys.readouterr().out
    line = [t for t in out.splitlines() if t.startswith("Test of")]
    assert len(line) == 1
    assert 'Test of "income = education": F = 0.0682, df = 1 and 42.' in line[0]
    assert "(p = 0.795)" in line[0] and "the data cannot tell" in line[0]
    assert "does not show that" in line[0] and "are equal" not in out and "is equal" not in out
    duncan().explain("prestige", using=["income", "education"], test_whether=["income = 0", "education = 0"])
    out = capsys.readouterr().out
    line = [t for t in out.splitlines() if t.startswith("Test of")]
    assert len(line) == 1
    assert '"income = 0" and "education = 0" together: F = 101, df = 2 and 42' in line[0]
    assert "fewer than 1 in 10,000" in line[0] and "(p < 0.0001)" in line[0] and "cannot tell" not in line[0]
    assert 'f_test(["income = 0", "education = 0"])' in out
    assert 'linearHypothesis(m, c("income = 0", "education = 0"))' in out


def test_linear_hypothesis_with_robust_errors_matches_car_with_sandwich(needs_r, capsys):
    want = lh_lm(["income = education"], vcov=", vcov. = sandwich::vcovHC(m, type = 'HC3')")
    row = hypothesis_row(duncan().explain("prestige", using=["income", "education"], robust_errors=True,
                                    test_whether="income = education"))
    assert row["statistic"] == pytest.approx(first(want["f"]), rel=1e-9)
    assert row["degrees of freedom 2"] == pytest.approx(first(want["df2"]), rel=1e-12)
    assert row["p-value"] == pytest.approx(first(want["p"]), rel=1e-9)
    out = capsys.readouterr().out
    assert 'with the robust errors above (cov_type="HC3")' in out and 'vcov. = sandwich::vcovHC(m, type = "HC3"))' in out


def test_linear_hypothesis_with_weights_matches_car(needs_r):
    want = lh_lm(["income = education"], weights=", weights = education")
    frame = duncan().as_pandas()
    frame["w"] = frame["education"]  # a weights= column cannot also be in using=
    row = hypothesis_row(sdata.table(frame).explain("prestige", using=["income", "education"], weights="w",
                                                    test_whether="income = education"))
    assert row["statistic"] == pytest.approx(first(want["f"]), rel=1e-9)
    assert row["p-value"] == pytest.approx(first(want["p"]), rel=1e-9)


def test_linear_hypothesis_with_cluster_errors_is_statsmodels_with_groups_minus_1_df():
    import statsmodels.api as sm

    frame = made_up_duncan().as_pandas()
    result = made_up_duncan().explain("prestige", using=["income", "education"], robust_errors="type",
                              test_whether="income = education")
    row = hypothesis_row(result)
    X = sm.add_constant(frame[["income", "education"]].to_numpy(dtype=float))
    codes = pd.factorize(frame["type"])[0]
    fit = sm.OLS(frame["prestige"].to_numpy(dtype=float), X).fit(cov_type="cluster", cov_kwds={"groups": codes},
                                                                 use_t=True)
    want = fit.f_test(np.array([[0.0, 1.0, -1.0]]))
    assert row["statistic"] == pytest.approx(float(want.fvalue), rel=1e-9)
    assert row["degrees of freedom 2"] == 2  # 3 types - 1
    assert row["p-value"] == pytest.approx(float(want.pvalue), rel=1e-9)


def test_linear_hypothesis_of_a_yes_or_no_model_matches_car_chi_square(needs_r, capsys):
    want = r(LH_GLM.format(fit="glm(low ~ age + lwt + smoke + ht, family = binomial, data = MASS::birthwt, "
                           "control = glm.control(epsilon = 1e-14, maxit = 100))", vcov=""),
             packages=("car", "MASS"), hyp=np.asarray(["smoke = ht"], dtype=object))
    table = sdata.get_example("birthwt", from_r_package="MASS")
    result = table.explain("low", using=["age", "lwt", "smoke", "ht"], outcome="yes or no", test_whether="smoke = ht")
    assert result.count_rows() == 6
    row = hypothesis_row(result)
    assert row["statistic name"] == "chi-square"
    assert row["statistic"] == pytest.approx(first(want["chi"]), rel=1e-8)
    assert row["degrees of freedom 1"] == pytest.approx(first(want["df"]), rel=1e-12)
    assert row["p-value"] == pytest.approx(first(want["p"]), rel=1e-8)
    out = capsys.readouterr().out
    assert 'GLM wald_test("smoke = ht", scalar=True), a Wald chi-square test' in out
    assert "log-odds scale" in out and "an odds ratio of 1" in out


@pytest.mark.parametrize("outcome, family", [("counts", "poisson"), ("counts (overdispersed)", "quasipoisson")])
def test_linear_hypothesis_of_group_effects_in_count_models_matches_car(needs_r, capsys, outcome, family):
    want = r(LH_GLM.format(fit=f"glm(breaks ~ wool + tension, family = {family}, data = datasets::warpbreaks, "
                           "control = glm.control(epsilon = 1e-14, maxit = 100))",
                           vcov=""), packages=("car",), hyp=np.asarray(["tensionM = tensionH"], dtype=object))
    table = sdata.get_example("warpbreaks", from_r_package="datasets")
    result = table.explain("breaks", using=["wool", "tension"], outcome=outcome,
                           test_whether="tension (M) = tension (H)")
    row = hypothesis_row(result)
    # both fits stop by a convergence rule (statsmodels IRLS tol=1e-10, R epsilon): agreement to about 1e-7
    assert row["statistic"] == pytest.approx(first(want["chi"]), rel=1e-6)
    assert row["p-value"] == pytest.approx(first(want["p"]), rel=1e-6)
    assert "a rate ratio of 1" in capsys.readouterr().out


def test_linear_hypothesis_of_standardised_effects_matches_car_on_scaled_columns(needs_r):
    want = lh_lm(["income = education"], data="as.data.frame(scale(carData::Duncan[c('prestige', 'income', "
                                              "'education')]))")
    row = hypothesis_row(duncan().explain("prestige", using=["income", "education"], show="standardised effects",
                                    test_whether="income = education"))
    assert row["statistic"] == pytest.approx(first(want["f"]), rel=1e-9)
    assert row["p-value"] == pytest.approx(first(want["p"]), rel=1e-9)


def test_linear_hypothesis_reads_names_with_spaces_and_signs_and_ignores_shifts():
    frame = made_up_duncan().as_pandas()[["prestige", "income", "education"]]
    plain = hypothesis_row(made_up_duncan().explain("prestige", using=["income", "education"], test_whether="income = education"))
    odd = sdata.table(pd.DataFrame({"prestige": frame["prestige"], "income (per 1000)": frame["income"] + 500,
                                    "x-1": frame["education"]}))
    row = hypothesis_row(odd.explain("prestige", using=["income (per 1000)", "x-1"], test_whether="income (per 1000) = x-1"))
    assert row["statistic"] == pytest.approx(plain["statistic"], rel=1e-9)  # a shift changes no slope
    assert row["p-value"] == pytest.approx(plain["p-value"], rel=1e-9)
    # a name that is part of a longer one: "x" and "x2" are told apart
    two = sdata.table(pd.DataFrame({"y": frame["prestige"], "x": frame["income"], "x2": frame["education"]}))
    row = hypothesis_row(two.explain("y", using=["x2", "x"], test_whether="x = 2 * x2"))
    want = hypothesis_row(made_up_duncan().explain("prestige", using=["income", "education"], test_whether="income = 2 * education"))
    assert row["statistic"] == pytest.approx(want["statistic"], rel=1e-9)


@pytest.mark.parametrize("options, words", [
    (dict(grouped_by="type"), ['test_whether= cannot be used with grouped_by= yet', 'robust_errors="type"']),
    (dict(curve_for="income"), ["test_whether= cannot be used with curve_for="]),
    (dict(test_method="bayesian"), ["test_whether= cannot be used with test_method="]),
    (dict(empty_cells="multiple imputation"), ["test_whether= cannot be used with empty_cells="]),
    (dict(giving_outliers_less_weight=True), ["test_whether= cannot be used with giving_outliers_less_weight="]),
    (dict(for_percentile=90), ["test_whether= cannot be used with for_percentile="]),
    (dict(show="how well it fits"), ["test_whether= cannot be used with show="]),
    (dict(outcome="ordered groups", in_order=[1, 2]), ['outcome= "numbers"', 'not outcome="ordered groups"']),
    (dict(test_whether="income = educatoin"), ['names "educatoin"', '"(intercept)", "income" and "education"']),
    (dict(test_whether="income == 2"), ["statsmodels could not read", "expected a noun"]),
    (dict(test_whether=["income = 0", "income = 0"]), ["the same equation twice"]),
    (dict(test_whether=["income = 0", "2 * income = 0"]), ["not 2 separate questions", "full rank"]),
    (dict(test_whether=3), ["test_whether= is an equation"]),
    (dict(test_whether=" "), ["an empty equation"]),
])
def test_linear_hypothesis_stops_with_advice_and_prints_nothing(capsys, options, words):
    kwargs = dict(using=["income", "education"], test_whether="income = education")
    kwargs.update(options)
    with pytest.raises(SimplydataError) as error:
        made_up_duncan().explain("prestige", **kwargs)
    for word in words:
        assert word in str(error.value)
    assert "Explaining" not in capsys.readouterr().out


def test_linear_hypothesis_of_a_whole_group_column_needs_its_terms():
    with pytest.raises(SimplydataError) as error:
        made_up_duncan().explain("prestige", using=["income", "type"], test_whether="type = 0")
    text = str(error.value)
    assert 'names "type"' in text and '"type (prof)" and "type (wc)"' in text and "table_of_tests=" in text
    row = hypothesis_row(quiet(made_up_duncan().explain, "prestige", using=["income", "type"],
                         test_whether=["type (prof) = 0", "type (wc) = 0"]))
    assert row["degrees of freedom 1"] == 2


# ---------------------------------------------------------------------------------------------------------------- O20
AV_R = ("d <- carData::Duncan; m <- lm(prestige ~ income + education, data = d); "
        "list(x = residuals(lm(income ~ education, data = d)), y = residuals(lm(prestige ~ education, data = d)), "
        "x2 = residuals(lm(education ~ income, data = d)), y2 = residuals(lm(prestige ~ income, data = d)), "
        "b = unname(coef(m)[c('income', 'education')]))")


def drawn_dots(page, i):
    from matplotlib.figure import Figure

    chart = page._charts[i]
    figure = Figure()
    ax = figure.add_subplot(projection=chart._settings["projection"])
    chart._draw_panel(figure, ax)
    return np.asarray(ax.collections[0].get_offsets(), dtype=float), ax


def test_added_variable_pictures_match_car_numbers_on_duncan(needs_r, capsys):
    want = r(AV_R, packages=("carData",))
    page = duncan().check_model_of("prestige", using=["income", "education"], show="what each column adds")
    numbers = page._check_numbers
    assert list(numbers) == ["income", "education"] and len(page._charts) == 2
    for key, (x, y, b) in {"income": ("x", "y", 0), "education": ("x2", "y2", 1)}.items():
        assert len(numbers[key]["x"]) == 45
        assert numbers[key]["x"] == pytest.approx(np.asarray(want[x], float), rel=1e-9, abs=1e-9)
        assert numbers[key]["y"] == pytest.approx(np.asarray(want[y], float), rel=1e-9, abs=1e-9)
        assert numbers[key]["slope"] == pytest.approx(float(want["b"][b]), rel=1e-9)  # Frisch-Waugh-Lovell
    dots, _ = drawn_dots(page, 0)  # the drawn points, read back from the chart
    assert dots.shape == (45, 2)
    assert dots[:, 0] == pytest.approx(np.asarray(want["x"], float), rel=1e-9, abs=1e-9)
    assert dots[:, 1] == pytest.approx(np.asarray(want["y"], float), rel=1e-9, abs=1e-9)
    out = capsys.readouterr().out
    assert "car::avPlots(lm(prestige ~ income + education))" in out and "plot_partregress" in out
    assert "a dot far from the rest pulls the effect" in out and "p =" not in out


def test_added_variable_pictures_give_a_group_column_one_picture_per_effect(needs_r):
    want = r("d <- carData::Duncan; X <- model.matrix(~ income + type, d); "
             "list(x = residuals(lm(X[, 'typeprof'] ~ X[, c('income', 'typewc')])), "
             "y = residuals(lm(d$prestige ~ X[, c('income', 'typewc')])))", packages=("carData",))
    page = quiet(duncan().check_model_of, "prestige", using=["income", "type"], show="what each column adds")
    assert list(page._check_numbers) == ["income", "type (prof)", "type (wc)"]
    assert page._check_numbers["type (prof)"]["x"] == pytest.approx(np.asarray(want["x"], float), rel=1e-9, abs=1e-9)
    assert page._check_numbers["type (prof)"]["y"] == pytest.approx(np.asarray(want["y"], float), rel=1e-9, abs=1e-9)


CR_R = ("d <- carData::Prestige; m <- lm(prestige ~ income + education + women, data = d); "
        "pr <- residuals(m, type = 'partial'); "
        "list(income = pr[, 'income'], education = pr[, 'education'], women = pr[, 'women'], b = unname(coef(m)[-1]))")


def test_component_plus_residual_pictures_match_car_up_to_its_centring(needs_r, capsys):
    want = r(CR_R, packages=("carData",))
    table = sdata.get_example("Prestige", from_r_package="carData")
    page = table.check_model_of("prestige", using=["income", "education", "women"], show="bends in each column")
    frame = table.as_pandas()
    numbers = page._check_numbers
    assert list(numbers) == ["income", "education", "women"] and len(page._charts) == 3
    for i, key in enumerate(numbers):
        ours, theirs = numbers[key]["y"], np.asarray(want[key], float)
        assert len(ours) == 102
        assert numbers[key]["x"] == pytest.approx(frame[key].to_numpy(dtype=float), rel=1e-12)
        shift = ours - theirs  # R centres the part, statsmodels does not: a fixed shift
        assert shift == pytest.approx(np.full(102, shift[0]), abs=1e-8)
        assert numbers[key]["slope"] == pytest.approx(float(want["b"][i]), rel=1e-9)
    _, ax = drawn_dots(page, 0)
    assert len(ax.lines) >= 2  # the straight line and the LOWESS line
    out = capsys.readouterr().out
    assert "car::crPlots(" in out and 'curve_for="income"' in out and "not centred" in out and "p =" not in out


def test_bends_leave_out_group_columns_with_a_note(capsys):
    page = made_up_duncan().check_model_of("prestige", using=["income", "type"], show="bends in each column")
    assert list(page._check_numbers) == ["income"]
    assert 'the group column "type" is left out' in capsys.readouterr().out
    with pytest.raises(SimplydataError, match="draws number columns only"):
        made_up_duncan().check_model_of("prestige", using=["type"], show="bends in each column")


@pytest.mark.parametrize("options, words", [
    (dict(outcome="yes or no", column="passed"), ['need outcome="numbers"']),
    (dict(grouped_by="school"), ["leave out grouped_by="]),
    (dict(sorted_by="hours"), ["leave out sorted_by="]),
    (dict(test_method="bayesian"), ["leave out test_method="]),
    (dict(using=["hours * sleep"]), ["without interactions"]),
    (dict(show="bends in each colum"), ['"what each column adds"', '"bends in each column"', '"numbers"',
                                        '"prior check"']),
])
def test_column_pictures_stop_with_advice(options, words):
    kwargs = dict(column="marks", using=["hours", "sleep"], show="bends in each column")
    kwargs.update(options)
    with pytest.raises(SimplydataError) as error:
        quiet(sdata.get_example("school").check_model_of, **kwargs)
    for word in words:
        assert word in str(error.value)


def test_column_pictures_stop_above_12_pictures():
    rng = np.random.default_rng(1)
    frame = pd.DataFrame(rng.normal(size=(40, 14)), columns=[f"c{i}" for i in range(14)])
    with pytest.raises(SimplydataError, match="13 pictures, more than 12"):
        sdata.table(frame).check_model_of("c0", using=[f"c{i}" for i in range(1, 14)], show="what each column adds")


# ------------------------------------------------------------------------------- O21 and O20: fixes of the review
# (independent review of PR #173): numbers and alike names are never guessed, the true reason of each rank stop, an R
# call that runs in R, what differs from R with cluster errors, and the robust GLM, Gamma, negative binomial,
# two-way and Newey-West paths, each against R.
def mtcars():
    frame = sdata.get_example("mtcars", from_r_package="datasets").as_pandas()
    frame["cylf"] = frame["cyl"].astype(int).astype(str)  # R factor(cyl): its terms are cylf6 and cylf8 in R
    return sdata.table(frame)


R_MTCARS = "d <- datasets::mtcars; d$cylf <- factor(d$cyl); "


def printed_r_call(out):
    """The R call of the Method line, R car::linearHypothesis(...), cut out of the printout."""
    text = " ".join(out.split())
    start = text.index("R car::linearHypothesis(m, ") + 2
    depth, quoted = 0, False
    for i in range(start, len(text)):
        if text[i] == '"':
            quoted = not quoted
        elif not quoted and text[i] == "(":
            depth += 1
        elif not quoted and text[i] == ")":
            depth -= 1
            if depth == 0:
                return text[start:i + 1]
    raise AssertionError("no whole R call in the printout")


def run_printed_call(out, model, f_test=True):
    """Runs the printed R call in R on the same model; gives back R's statistic and p-value."""
    call = printed_r_call(out)
    pick = ("list(s = h$F[2], p = h[['Pr(>F)']][2])" if f_test else "list(s = h$Chisq[2], p = h[['Pr(>Chisq)']][2])")
    found = r(f"{R_MTCARS}m <- {model}; h <- {call}; {pick}", packages=("car", "sandwich"))
    return first(found["s"]), first(found["p"])


TIGHT = "control = glm.control(epsilon = 1e-14, maxit = 100)"


@pytest.mark.parametrize("options, model", [
    (dict(using=["wt", "qsec", "cylf"], test_whether=["(intercept) = 30", "cylf (6) = cylf (8)", "wt = 2 * qsec"]),
     "lm(mpg ~ wt + qsec + cylf, data = d)"),
    (dict(using=["wt * hp"], test_whether="wt : hp = 0"), "lm(mpg ~ wt * hp, data = d)"),
    (dict(using=["wt", "qsec"], test_whether="wt - 0.5 * qsec = -1", robust_errors=True),
     "lm(mpg ~ wt + qsec, data = d)"),
    (dict(using=["wt", "hp"], test_whether=["wt = 0", "hp = 0"], robust_errors="in time order", rows_back=2),
     "lm(mpg ~ wt + hp, data = d)"),
])
def test_linear_hypothesis_prints_an_r_call_that_runs_in_r_and_gives_the_same_test(needs_r, capsys, options, model):
    row = hypothesis_row(mtcars().explain("mpg", **options))
    out = capsys.readouterr().out
    statistic, p = run_printed_call(out, model)
    assert row["statistic"] == pytest.approx(statistic, rel=1e-9)
    assert row["p-value"] == pytest.approx(p, rel=1e-9)
    assert "(intercept)" not in printed_r_call(out) and "cylf (" not in printed_r_call(out)


@pytest.mark.parametrize("options, model", [
    (dict(using=["wt", "hp"], outcome="yes or no", test_whether="hp = 0.01"),
     f"glm(am ~ wt + hp, family = binomial, data = d, {TIGHT})"),
    (dict(using=["wt", "hp"], outcome="yes or no", test_whether="hp = 0.01", robust_errors="gear"),
     f"glm(am ~ wt + hp, family = binomial, data = d, {TIGHT})"),
    (dict(using=["wt", "hp"], outcome="positive numbers", test_whether="wt = 10 * hp"),
     f"glm(mpg ~ wt + hp, family = Gamma(link = 'log'), data = d, {TIGHT})"),
])
def test_linear_hypothesis_of_glms_prints_an_r_call_that_runs_in_r(needs_r, capsys, options, model):
    column = "am" if options["outcome"] == "yes or no" else "mpg"
    row = hypothesis_row(mtcars().explain(column, **options))
    out = capsys.readouterr().out
    statistic, p = run_printed_call(out, model, f_test=False)
    assert row["statistic"] == pytest.approx(statistic, rel=1e-8)
    assert row["p-value"] == pytest.approx(p, rel=1e-8)


def test_linear_hypothesis_of_a_yes_or_no_model_with_hc3_errors_matches_r_sandwich(needs_r, capsys):
    # simplydata's GLM HC3 errors are R sandwich::vcovHC(type = "HC3") of R's own refit (R glm's default stop),
    # with statsmodels' effects: the two fits agree to about 1e-8
    want = r(f"{R_MTCARS}m <- glm(am ~ wt + hp, family = binomial, data = d); "
             "h <- car::linearHypothesis(m, 'hp = 0.01', vcov. = sandwich::vcovHC(m, type = 'HC3')); "
             "list(s = h$Chisq[2], p = h[['Pr(>Chisq)']][2])", packages=("car", "sandwich"))
    row = hypothesis_row(mtcars().explain("am", using=["wt", "hp"], outcome="yes or no", robust_errors=True,
                                          test_whether="hp = 0.01"))
    assert row["statistic"] == pytest.approx(first(want["s"]), rel=1e-7)
    assert row["p-value"] == pytest.approx(first(want["p"]), rel=1e-7)
    out = " ".join(capsys.readouterr().out.split())
    assert 'with the robust errors above (R sandwich::vcovHC(m, type = "HC3"))' in out


def test_linear_hypothesis_of_a_negative_binomial_model_matches_r_glm_nb(needs_r):
    # the theta of the negative binomial is found by each program with its own stopping rule (statsmodels and R
    # glm.nb): their tests agree to about 2e-7
    want = r("m <- MASS::glm.nb(Days ~ Sex + Age + Lrn, data = MASS::quine); "
             "h <- car::linearHypothesis(m, 'AgeF1 = AgeF2'); "
             "list(s = h$Chisq[2], df = h$Df[2], p = h[['Pr(>Chisq)']][2])", packages=("car", "MASS"))
    table = sdata.get_example("quine", from_r_package="MASS")
    row = hypothesis_row(quiet(table.explain, "Days", using=["Sex", "Age", "Lrn"], outcome="counts that vary a lot",
                               test_whether="Age (F1) = Age (F2)"))
    assert row["statistic name"] == "chi-square" and row["degrees of freedom 1"] == first(want["df"])
    assert row["statistic"] == pytest.approx(first(want["s"]), rel=1e-6)
    assert row["p-value"] == pytest.approx(first(want["p"]), rel=1e-6)


@pytest.mark.parametrize("robust, groups", [("gear", "~ gear"), (["gear", "carb"], "~ gear + carb")])
def test_linear_hypothesis_with_cluster_errors_says_how_it_differs_from_r(needs_r, capsys, robust, groups):
    want = r(f"{R_MTCARS}m <- lm(mpg ~ wt + hp, data = d); "
             f"h <- car::linearHypothesis(m, 'wt = 0', vcov. = sandwich::vcovCL(m, cluster = {groups})); "
             "list(f = h$F[2], df2 = h$Res.Df[2], p = h[['Pr(>F)']][2], ours = pf(h$F[2], 1, 2, lower.tail = FALSE))",
             packages=("car", "sandwich"))
    row = hypothesis_row(mtcars().explain("mpg", using=["wt", "hp"], robust_errors=robust, test_whether="wt = 0"))
    assert row["statistic"] == pytest.approx(first(want["f"]), rel=1e-9)  # the same F as R
    assert row["degrees of freedom 2"] == 2  # 3 gears - 1, as statsmodels; R takes the residual df
    assert first(want["df2"]) == 29
    assert row["p-value"] == pytest.approx(first(want["ours"]), rel=1e-9)
    assert row["p-value"] > first(want["p"])
    out = " ".join(capsys.readouterr().out.split())
    method = out[out.index("Method: statsmodels OLS f_test"):]
    assert "as R car" not in method and "gives the same F but compares it with 29 degrees of freedom" in method
    assert "so its p-value is smaller" in method and "takes 2" in method
    if isinstance(robust, list):
        assert 'cov_type="cluster" with the two group columns "gear" and "carb"' in method
        assert "two-way" not in method and "the smaller number of groups - 1" in method
    else:
        assert 'cov_type="cluster", groups from "gear"' in method


def test_a_bare_number_always_means_the_number_and_a_column_named_like_one_stops():
    rng = np.random.default_rng(1)
    a, b = rng.normal(size=50), rng.normal(size=50)
    frame = pd.DataFrame({"y": 1 + 2 * a + 3 * b + rng.normal(size=50), "a": a, "2": b})
    with pytest.raises(SimplydataError) as error:
        quiet(sdata.table(frame).explain, "y", using=["a", "2"], test_whether="a = 2")
    assert 'has "2", which is a number and also the name of a column' in str(error.value)
    assert 'table.rename_column("2", to="column 2")' in str(error.value)
    renamed = sdata.table(frame.rename(columns={"2": "b"}))
    row = hypothesis_row(quiet(renamed.explain, "y", using=["a", "b"], test_whether="a = 2"))
    import statsmodels.api as sm

    fit = sm.OLS(frame["y"].to_numpy(), sm.add_constant(np.column_stack([a, b]))).fit()
    assert row["statistic"] == pytest.approx(float(fit.f_test("x1 = 2").fvalue), rel=1e-9)  # a = 2, the number


def test_two_terms_with_one_name_stop_and_name_both():
    rng = np.random.default_rng(2)
    frame = pd.DataFrame({"y": rng.normal(size=60), "class": np.array(["blue", "green", "red"] * 20),
                          "class (green)": rng.normal(size=60)})
    with pytest.raises(SimplydataError) as error:
        quiet(sdata.table(frame).explain, "y", using=["class", "class (green)"], test_whether="class (green) = 0")
    text = str(error.value)
    assert '"class (green)" is the name of 2 terms of this model' in text
    assert 'the group "green" of the column "class"' in text and 'the number column "class (green)"' in text


@pytest.mark.parametrize("options, words", [
    (dict(robust_errors="cyl", test_whether=["wt = 0", "hp = 0", "qsec = 0"]),
     ['from the 3 groups of "cyl" can test at most 2 equations together', "test_whether= has 3"]),
    (dict(test_whether=["wt = 0", "wt = 1"]), ["contradict each other"]),
    (dict(test_whether=["wt = 0", "2 * wt = 0"]), ["not 2 separate questions: one follows from the others"]),
])
def test_rank_stops_give_their_true_reason(capsys, options, words):
    with pytest.raises(SimplydataError) as error:
        made_up_cars().explain("mpg", using=["wt", "hp", "qsec"], **options)
    for word in words:
        assert word in str(error.value)
    if "wt = 1" in options["test_whether"] or "robust_errors" in options:
        assert "follows from the others" not in str(error.value)
    assert "Explaining" not in capsys.readouterr().out


def test_an_r_call_is_shown_only_when_r_reads_the_equation(capsys):
    quiet(made_up_cars().explain, "mpg", using=["wt", "qsec"], test_whether="wt = qsec")
    made_up_cars().explain("mpg", using=["wt", "qsec"], test_whether="wt = qsec / 2")
    out = " ".join(capsys.readouterr().out.split())
    assert "car::linearHypothesis(m, " not in out and "so no R call is shown" in out


@pytest.mark.parametrize("given, words", [
    ("(Intercept) = 1", ['the intercept is written "(intercept)", in small letters']),
    ("wt:hp = 0", ['with spaces around ":"', "this model has none"]),
    ("wt = qsec = 0", ['has 2 "=" signs', 'test_whether=["wt = qsec", "qsec = 0"]']),
])
def test_linear_hypothesis_stops_say_the_right_spelling(given, words):
    with pytest.raises(SimplydataError) as error:
        quiet(made_up_cars().explain, "mpg", using=["wt", "hp", "qsec"], test_whether=given)
    for word in words:
        assert word in str(error.value)


def test_linear_hypothesis_printout_reads_well(capsys):
    row = hypothesis_row(made_up_cars().explain("mpg", using=["wt", "qsec"], test_whether="wt"))
    assert row["term"] == "wt = 0 (test)"
    assert 'Test of "wt = 0"' in capsys.readouterr().out
    made_up_cars().explain("mpg", using=["wt", "qsec", "hp"], test_whether=["hp = 0", "qsec = 0"])
    out = " ".join(capsys.readouterr().out.split())
    assert 'If "hp = 0" and "qsec = 0" were both truly so' in out
    frame = made_up_cars().as_pandas()
    frame["x-1"] = frame["qsec"]
    sdata.table(frame).explain("mpg", using=["wt", "x-1"], test_whether="x-1 = 0")
    out = " ".join(capsys.readouterr().out.split())
    assert 'Note: "x-1" is read as the name of the column "x-1"' in out and "write spaces around + and -" in out
    made_up_cars().explain("am", using=["wt", "hp"], outcome="yes or no", show="standardised effects", test_whether="wt = hp")
    out = " ".join(capsys.readouterr().out.split())
    assert "standardised effects above (each per standard deviation), on the log-odds scale" in out
    assert "a Wald chi-square test (from the effects and their covariance, not a likelihood-ratio test" in out
    assert "with m fitted on the z-scores of the number columns" in out


def test_linear_hypothesis_result_has_degrees_of_freedom_1_and_2_as_its_siblings():
    row = hypothesis_row(quiet(made_up_duncan().explain, "prestige", using=["income", "education"],
                               test_whether="income = education"))
    assert row["degrees of freedom 1"] == 1 and row["degrees of freedom 2"] == 42
    assert np.isnan(row["degrees of freedom"])  # that column holds the t-tests' residual df of the terms


def test_glht_points_to_test_whether_and_says_what_differs(capsys):
    sdata.help("glht")
    out = " ".join(capsys.readouterr().out.split())
    assert "R multcomp::glht() instead gives each equation its own test, adjusted for testing several" in out


def test_added_variable_pictures_draw_an_interaction_as_r_car_avplots(needs_r, capsys):
    want = r(f"{R_MTCARS}X <- model.matrix(~ wt * hp, d); "
             "list(x = residuals(lm(X[, 'wt:hp'] ~ X[, c('wt', 'hp')])), y = residuals(lm(d$mpg ~ X[, c('wt', 'hp')])),"
             " b = unname(coef(lm(mpg ~ wt * hp, d))['wt:hp']))", packages=())
    page = mtcars().check_model_of("mpg", using=["wt * hp"], show="what each column adds")
    assert list(page._check_numbers) == ["wt", "hp", "wt : hp"]
    numbers = page._check_numbers["wt : hp"]
    assert numbers["x"] == pytest.approx(np.asarray(want["x"], float), rel=1e-9, abs=1e-9)
    assert numbers["y"] == pytest.approx(np.asarray(want["y"], float), rel=1e-9, abs=1e-9)
    assert numbers["slope"] == pytest.approx(first(want["b"]), rel=1e-9)
    assert "a group column has one for each group but the first" in " ".join(capsys.readouterr().out.split())


def test_column_picture_stops_are_true_for_the_picture_they_stop(capsys):
    table = sdata.get_example("school")
    with pytest.raises(SimplydataError) as error:
        table.check_model_of("passed", using=["hours"], outcome="yes or no", show="what each column adds")
    text = " ".join(str(error.value).split())
    assert "R car avPlots() and crPlots() also draw generalised linear models" in text and "are for lm()" not in text
    with pytest.raises(SimplydataError) as error:
        table.check_model_of("marks", using=["hours * sleep"], show="bends in each column")
    assert "R car crPlots() refuses them too" in str(error.value) and 'show="what each column adds"' in str(error.value)
    quiet(table.check_model_of, "marks", using=["hours"], show="bends in each column")
    page = table.check_model_of("marks", using=["hours", "sleep"], show="bends in each column")
    out = " ".join(capsys.readouterr().out.split())
    assert "one for each number column (group columns cannot bend)" in out
    assert "R crPlots() draws a loess line instead" in out and "as R lowess()" not in out
    assert list(page._check_numbers) == ["hours", "sleep"]
