"""Fix batch "silent wrong answers 2" (2026-11-30, R side): every case found in the walk-throughs of the R field
guides (chapters 11 to 21) where simplydata gave another answer than the R package its sentence names, without a
word. Each now gives R's answer, stops and shows both readings, or says the difference (behaviour rule 3). Each case
has a test that fails on 0a209ec (the commit the batch starts from); the tests whose names say "still" guard what
must stay as it was."""

from __future__ import annotations

import numpy as np
import pytest

import simplydata as sdata
from conftest import r_table
from simplydata import SimplydataError


# ---------------------------------------------------------------- 1. four counts without names (epiR::epi.tests)
def test_four_counts_without_names_stop_and_show_both_readings():
    # before: read in simplydata's order (found, missed, false alarms, correct negatives): sensitivity 76.8 %, no word
    with pytest.raises(SimplydataError) as stopped:
        sdata.compare_to_truth(670, 202, 74, 640)
    said = str(stopped.value)
    assert "could mean two things" in said
    # R epi.tests(c(670, 202, 74, 640)): TP 670, FP 202, FN 74, TN 640 -> Se 670 / 744, Sp 640 / 842
    assert "As R epiR::epi.tests() reads them" in said and "sensitivity 90.1 %, specificity 76.0 %" in said
    assert "sdata.compare_to_truth(found=670, false_alarms=202, missed=74, correct_negatives=640)" in said
    assert "sensitivity 76.8 %, specificity 89.6 %" in said
    assert "sdata.compare_to_truth(found=670, missed=202, false_alarms=74, correct_negatives=640)" in said


@pytest.mark.parametrize("given", [(670,), (670, 202), (670, 202, 74, 640, 5)])
def test_counts_in_the_brackets_stop_and_ask_for_names(given):
    with pytest.raises(SimplydataError, match="takes the counts by name"):
        sdata.compare_to_truth(*given)


def test_the_named_counts_still_give_epi_tests_sensitivity(capsys):
    result = sdata.table(sdata.compare_to_truth(found=670, false_alarms=202, missed=74, correct_negatives=640))
    found = result.keep_rows_where("measure", is_equal_to="sensitivity")
    assert found.get_cell_at(row=0, column="estimate") == pytest.approx(670 / 744, rel=1e-12)
    capsys.readouterr()


# ---------------------------------------------------------------- 2. columns= on every community word
def _joined():
    """Counts beside a row-number column and a number that describes the samples (as after vegan's two tables are
    put side by side): neither may be counted as a species."""
    rng = np.random.default_rng(3)
    data = {f"sp{i}": rng.poisson(4, 12).tolist() for i in range(1, 6)}
    data.update({"n": list(range(1, 13)), "A1": rng.normal(5, 1, 12).round(2).tolist(),
                 "management": ["a", "b", "c"] * 4})
    return sdata.table(data)


@pytest.mark.parametrize("word", [
    lambda t: t.compare_profiles_of(for_each_group_in="management"),
    lambda t: t.add_nmds(),
    lambda t: t.find_distances_between_rows(),
], ids=["compare_profiles_of", "add_nmds", "find_distances_between_rows"])
def test_community_words_need_columns(word):
    # before: every number column was taken, the row numbers and A1 among them (R squared 0.413 instead of 0.342)
    with pytest.raises(SimplydataError) as stopped:
        word(_joined())
    said = str(stopped.value)
    assert "needs columns=" in said and "row number" in said
    assert '["sp1", "sp2", "sp3", "sp4", "sp5", "n", "A1"]' in said


def test_permanova_with_columns_is_still_vegans_after_the_join(needs_r, capsys):
    from simplydata._r import r_call

    dune = sdata.get_example("dune", from_r_package="vegan")
    species = dune.get_column_names()
    env = sdata.get_example("dune.env", from_r_package="vegan")
    with sdata.hide_answer_lines():
        dune.add_row_number_column("n")
        env.add_row_number_column("n")
        dune.join_with(env, using="n")
    row = dune.compare_profiles_of(columns=species, for_each_group_in="Management", permutations=99)
    r2 = r_call('e <- new.env(); utils::data(list = c("dune", "dune.env"), package = "vegan", envir = e); '
                "vegan::adonis2(e$dune ~ Management, data = e$dune.env, permutations = 99)$R2[1]",
                packages=("vegan",))
    assert row.get_cell_at(row=0, column="R squared") == pytest.approx(float(np.atleast_1d(r2)[0]), rel=1e-9)
    capsys.readouterr()


# ---------------------------------------------------------------- 3. SIMPER honours permutations=
def test_simper_gives_vegans_permutation_p_values(needs_r, capsys):
    # before: permutations=99 was dropped (method line: permutations = 0) and there was no p-value
    from simplydata._r import r_call

    dune = sdata.get_example("dune", from_r_package="vegan")
    species = dune.get_column_names()
    env = sdata.get_example("dune.env", from_r_package="vegan")
    with sdata.hide_answer_lines():
        dune.add_row_number_column("n")
        env.add_row_number_column("n")
        dune.join_with(env, using="n")
    capsys.readouterr()
    found = dune.compare_profiles_of(columns=species, for_each_group_in="Management", show="contributions",
                                     permutations=99, with_seed=2).as_pandas()
    out = capsys.readouterr().out
    assert "set.seed(2); vegan::simper(x, Management, permutations = 99)" in out
    assert "permutations = 0" not in out
    r = r_call('e <- new.env(); utils::data(list = c("dune", "dune.env"), package = "vegan", envir = e); '
               "set.seed(2); s <- summary(vegan::simper(e$dune, as.character(e$dune.env$Management), "
               "permutations = 99)); list(pair = rep(names(s), sapply(s, nrow)), "
               "column = unlist(lapply(s, rownames)), p = unlist(lapply(s, function(t) t$p)))", packages=("vegan",))
    expected = {(str(a), str(c)): float(p) for a, c, p in zip(r["pair"], r["column"], r["p"])}
    assert len(found) == len(expected)
    for _, row in found.iterrows():
        assert row["p-value"] == pytest.approx(expected[(f'{row["first group"]}_{row["second group"]}',
                                                         row["column"])], abs=1e-12, nan_ok=True)


# ---------------------------------------------------------------- 4. defaults that differ from the R package
def test_cramers_v_says_it_is_unadjusted(capsys):
    sdata.table({"a": ["x", "x", "y", "y", "z", "z"] * 5, "b": ["p", "q"] * 15}).compare_counts_of(
        "a", for_each_group_in="b")
    out = capsys.readouterr().out
    assert "Cramer's V = " in out and "unadjusted" in out
    assert "effectsize::cramers_v(adjust = FALSE)" in out and "(adjust = TRUE) corrects it for bias" in out


def test_nmds_says_what_metamds_would_transform(needs_r, capsys):
    varespec = sdata.get_example("varespec", from_r_package="vegan")
    species = [c for c in varespec.get_column_names() if c != "row name"]
    varespec.add_nmds(columns=species, show="numbers")
    out = capsys.readouterr().out
    assert "simplydata does not transform the counts (autotransform = FALSE)" in out
    assert "takes square roots and then Wisconsin-standardises" in out and "84.3, above 50" in out


def test_nmds_still_says_nothing_more_when_metamds_would_not_transform(needs_r, capsys):
    dune = sdata.get_example("dune", from_r_package="vegan")  # the largest count is 9: metaMDS does not transform
    dune.add_nmds(columns=dune.get_column_names(), show="numbers")
    assert "does not transform the counts" not in capsys.readouterr().out


def test_jaccard_is_called_presence_absence(capsys):
    data = sdata.table({"a": [1, 0, 3, 2], "b": [0, 2, 1, 0], "c": [5, 5, 0, 1]})
    data.find_distances_between_rows(columns=["a", "b", "c"], measure="jaccard")
    out = capsys.readouterr().out
    assert out.startswith("presence/absence Jaccard distances")
    assert 'without binary = TRUE, is the quantitative Jaccard' in out


def test_von_mises_fit_no_longer_says_as_circular(capsys):
    angles = sdata.table({"a": [-0.5, -1.2, 0.1, -0.8, -0.9, -0.3, -1.5, 0.4, -0.7, -1.0]})
    angles.fit_distribution_to("a", "von mises")
    out = capsys.readouterr().out
    assert "as R circular::mle.vonmises()" not in out
    assert "exactly, SciPy vonmises.fit" in out and "Best and Fisher's approximation" in out


def test_von_mises_kappa_is_still_the_exact_solution_not_circulars(needs_r, capsys):
    from simplydata._r import r_call

    turtles = sdata.get_example("turtles", from_r_package="circular")
    turtles.add_column("rad", formula="arrival * 3.141592653589793 / 180")
    kappa = turtles.fit_distribution_to("rad", "von mises").turn_into_table().get_cell_at(row=0,
                                                                                          column="concentration")
    r = r_call('e <- new.env(); utils::data("turtles", package = "circular", envir = e); '
               "x <- circular::circular(e$turtles$arrival * pi / 180); m <- circular::mle.vonmises(x); "
               "list(k = m$kappa)", packages=("circular",))
    assert float(r["k"][0]) == pytest.approx(3.109, abs=1e-3)  # Best and Fisher's approximation
    assert kappa == pytest.approx(3.1225, abs=1e-4)  # the exact solution of A1(kappa) = rbar
    from scipy.special import i0, i1

    x = np.asarray(turtles.get_column("rad"), dtype=float)
    rbar = np.hypot(np.cos(x).mean(), np.sin(x).mean())
    assert i1(kappa) / i0(kappa) == pytest.approx(rbar, rel=1e-9)
    capsys.readouterr()


def test_factor_analysis_says_psych_would_keep_the_rows(needs_r, capsys):
    frame = sdata.get_example("ability_tests").as_pandas()
    frame.loc[[0, 3, 7], "x2"] = np.nan
    sdata.table(frame).find_hidden_factors_behind([f"x{i}" for i in range(1, 10)], how_many=3)
    out = capsys.readouterr().out
    assert "the 3 with an empty cell are left out" in out and 'pairwise (use = "pairwise")' in out


def test_balance_and_caliper_say_how_they_differ_from_cobalt_and_matchit(needs_r, capsys):
    jobs = sdata.get_example("job_training")
    jobs.compare_balanced_groups_of("re78", for_each_group_in="treat", allowing_for=["age", "educ", "race", "married"],
                                    test_method="matching", effect_for="1", match_within=0.2)
    out = capsys.readouterr().out
    assert 'cobalt::bal.tab(binary = "std")' in out and 'binary = "raw", gives them as raw differences' in out
    assert "match_within= (caliper= in MatchIt) is on the logit of the score" in out


def test_egger_names_the_regtest_variant(needs_r, capsys):
    table = sdata.table(r_table("passive_smoking"))
    table.combine_studies(names="study", estimates="odds ratio", test_method="DL", interval_by="normal")
    out = capsys.readouterr().out
    assert 'as R metafor::regtest(model = "lm")' in out and "mixed-effects version" in out


def test_left_out_rows_say_the_parts_cv_glm_uses(needs_r, capsys):
    # before: "split into 10 parts" while R cv.glm(K = 10) on 32 rows sets K = 11
    from simplydata._r import r_call

    cars = sdata.get_example("mtcars", from_r_package="datasets")
    result = cars.compare_models("mpg", using=["wt", "hp"], against=["wt"], check_on_left_out_rows=True)
    out = capsys.readouterr().out
    assert "rows were split into 11 parts" in out and "K = 11" in out and "rows were split into 10" not in out
    r = r_call("d <- datasets::mtcars; set.seed(1); suppressWarnings(boot::cv.glm(d, stats::glm(mpg ~ wt + hp, "
               "data = d), K = 10))$delta[1]", packages=("boot",))
    first = sdata.table(result).get_cell_at(row=0, column="mean squared error on left-out rows")
    assert first == pytest.approx(float(np.atleast_1d(r)[0]), rel=1e-12)


def test_the_parts_rule_is_cv_glms(needs_r):
    from simplydata._r import r_call
    from simplydata.table.checking_more import _cv_glm_parts

    rows = list(range(20, 121))
    r = r_call("sapply(n, function(m) { kv <- unique(round(m / (1L:floor(m / 2)))); t <- abs(kv - 10); "
               "if (any(t == 0)) 10 else kv[t == min(t)][1L] })", n=np.array(rows, dtype=float))
    assert [_cv_glm_parts(n) for n in rows] == [int(k) for k in np.atleast_1d(r)]


def test_a_percent_width_under_one_stops_with_both_readings():
    # before: interval_width=0.05 was read as 0.05 percentage points: "you need 5,531,704 values"
    with pytest.raises(SimplydataError) as stopped:
        sdata.find_how_many_needed(interval_width=0.05, percents=[10])
    said = str(stopped.value)
    assert "could mean two things" in said and "0.05 percentage points" in said
    assert "presize::prec_prop(conf.width = 0.05)" in said
    assert "sdata.find_how_many_needed(interval_width=5, percents=[10])" in said


def test_a_percent_width_under_one_shows_presizes_numbers(needs_r):
    with pytest.raises(SimplydataError) as stopped:
        sdata.find_how_many_needed(interval_width=0.05, percents=[10])
    said = str(stopped.value)
    assert "5,531,704 values" in said and ": 557 values" in said


# ---------------------------------------------------------------- 5. ratios from counts: the note is true
def test_the_note_says_which_group_is_on_top_and_how_to_get_rs_way(capsys):
    # before: 'compared against "exposed" (the first given, as R takes counts in the order they are given)', which
    # was not true: epi.2by2 and prop.test put the first group given on top (risk ratio 4.01, not 0.250)
    first = sdata.table(sdata.compare_risks(events=[13, 5], out_of=[2176, 3354], names=["exposed", "not exposed"]))
    out = capsys.readouterr().out
    assert "as R takes counts" not in out
    assert ('compared against "exposed" (the first given), so each ratio is "not exposed" over "exposed"' in out
            and 'for that, give against="not exposed".' in out)
    ratio = first.keep_rows_where("measure", is_equal_to="risk ratio").get_cell_at(row=0, column="estimate")
    assert ratio == pytest.approx((5 / 3354) / (13 / 2176), rel=1e-12)  # the numbers are as before
    second = sdata.table(sdata.compare_risks(events=[13, 5], out_of=[2176, 3354], names=["exposed", "not exposed"],
                                             against="not exposed"))
    ratio = second.keep_rows_where("measure", is_equal_to="risk ratio").get_cell_at(row=0, column="estimate")
    assert ratio == pytest.approx((13 / 2176) / (5 / 3354), rel=1e-12)  # epi.2by2: 4.01
    capsys.readouterr()


def test_the_rates_note_is_true_too(capsys):
    sdata.compare_rates(events=[41, 15], time=[28010, 19017])
    out = capsys.readouterr().out
    assert "as R takes counts" not in out and "poisson.test()" in out
    assert 'so each ratio is "group 2" over "group 1"' in out and 'give against="group 2"' in out


# ---------------------------------------------------------------- 6. R datasets keep R's order of factor levels
def test_r_factors_keep_rs_levels_so_explain_takes_rs_baseline(needs_r, capsys):
    # before: tension became text, so "H" (A to Z) was the baseline; R lm(breaks ~ tension) takes "L"
    from simplydata._r import r_call
    from simplydata.table.models import category_order

    warp = sdata.get_example("warpbreaks", from_r_package="datasets")
    assert "categories in the order of R's levels" in capsys.readouterr().out
    assert category_order(warp, "tension") == ["L", "M", "H"]
    result = sdata.table(warp.explain("breaks", using=["tension"]))
    r = r_call("stats::coef(stats::lm(breaks ~ tension, data = datasets::warpbreaks))")
    out = capsys.readouterr().out
    assert 'tension "M" against "L"' in out and 'tension "H" against "L"' in out
    terms = list(result.get_column("term"))
    middle, high = terms.index("tension (M)") + 1, terms.index("tension (H)") + 1
    assert result.get_cell_at(row=middle, column="effect") == pytest.approx(float(r[1]), rel=1e-12)
    assert result.get_cell_at(row=high, column="effect") == pytest.approx(float(r[2]), rel=1e-12)
    capsys.readouterr()


def test_r_factor_values_still_read_as_their_text(needs_r, capsys):
    moore = sdata.get_example("Moore", from_r_package="carData")
    assert moore.get_cell_at(row=0, column="partner.status") == "low"
    capsys.readouterr()
