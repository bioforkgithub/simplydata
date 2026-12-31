"""S3d-1, planning an experiment and survey answers: sdata.make_random_assignments (R blockrand),
sdata.make_design_table (R agricolae), keep_random_rows(for_each_group_in=, percent=) (pandas),
count_empty_cells_in(show="patterns") (pandas, as R mice::md.pattern), count_each(columns=, in_order=) and
chart.draw_answer_bars (pandas, matplotlib) and table.use_survey_design with the survey words (R survey).

The design words have no published answer (a random list): their tests check the properties (every block holds
every group equally often, each latin row and column holds each level once) and that R gives the same list for the
same seed. The survey numbers are checked against R survey on its own api data (Lumley 2010) here and in the
reliability study.
"""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import simplydata as sdata
from conftest import r_table
from simplydata import SimplydataError
from conftest import example_frame

DATA = Path(__file__).resolve().parents[1] / "validation" / "data"
LEVELS = ["strongly disagree", "disagree", "neutral", "agree", "strongly agree"]
QUESTIONS = ["teaching", "materials", "pace", "workload", "would_recommend"]
DESIGN = dict(weights="weight", strata="school_type", population_sizes="schools_of_type")


def _r(code, packages=(), **values):
    from simplydata._r import r_call

    return r_call(code, packages=packages, **values)


def _schools():
    t = sdata.table(r_table("sampled_schools"))
    t.use_survey_design(**DESIGN)
    return t


# ---------------------------------------------------------------- V02: stratified random rows (no R)
def test_rows_from_each_group_are_pandas_groupby_sample():
    df = example_frame("marks")
    t = sdata.table(df)
    t.keep_random_rows(2, for_each_group_in="class", with_seed=1)
    expected = df.groupby("class").sample(n=2, random_state=1).sort_index().reset_index(drop=True)
    pd.testing.assert_frame_equal(t.as_pandas(), expected)


def test_percent_of_each_group_and_at_least_one_row(capsys):
    df = pd.DataFrame({"site": ["a"] * 20 + ["b"] * 3, "x": range(23)})
    t = sdata.table(df)
    t.keep_random_rows(percent=10, for_each_group_in="site", with_seed=1)
    kept = t.as_pandas()["site"].value_counts()
    assert kept["a"] == 2 and kept["b"] == 1
    assert "too small" in capsys.readouterr().out


def test_a_small_group_is_kept_whole_with_a_note(capsys):
    df = pd.DataFrame({"site": ["a"] * 6 + ["b"] * 2, "x": range(8)})
    t = sdata.table(df)
    t.keep_random_rows(3, for_each_group_in="site", with_seed=1)
    assert t.as_pandas()["site"].value_counts().to_dict() == {"a": 3, "b": 2}
    assert "all its rows are kept: b" in capsys.readouterr().out


def test_grouped_rows_are_the_same_on_polars():
    pytest.importorskip("polars")
    a = sdata.table(sdata.get_example("marks"))
    b = sdata.table(sdata.get_example("marks"), fast=True)
    a.keep_random_rows(3, for_each_group_in=["class", "subject"], with_seed=4)
    b.keep_random_rows(3, for_each_group_in=["class", "subject"], with_seed=4)
    pd.testing.assert_frame_equal(a.as_pandas(), b.as_pandas())


def test_percent_without_groups_and_the_refusals():
    t = sdata.table(sdata.get_example("marks"))
    t.keep_random_rows(percent=50, with_seed=1)
    assert len(t) == 27
    t = sdata.table(sdata.get_example("marks"))
    with pytest.raises(SimplydataError, match="not both"):
        t.keep_random_rows(3, percent=10)
    with pytest.raises(SimplydataError, match="above 0 and up to"):
        t.keep_random_rows(percent=150)
    with pytest.raises(SimplydataError, match="column name in quotes"):
        t.keep_random_rows(2, for_each_group_in=3)


# ---------------------------------------------------------------- X06: patterns of empty cells (no R)
def test_patterns_match_isna_value_counts():
    df = r_table("nhanes.csv")
    found = sdata.table(df).count_empty_cells_in(show="patterns").as_pandas()
    assert found["rows with this pattern"].tolist() == [13, 3, 1, 1, 7]
    assert found["empty cells"].tolist() == [0, 1, 1, 2, 3]
    assert found["rows with this pattern"].sum() == len(df)
    pattern = found.loc[found["empty cells"] == 3, ["age", "hyp", "bmi", "chl"]].iloc[0].tolist()
    assert pattern == ["filled", "empty", "empty", "empty"]
    expected = df.isna().value_counts()
    assert sorted(found["rows with this pattern"]) == sorted(expected.tolist())


def test_patterns_count_blank_text_as_empty_and_refuse_other_values():
    df = pd.DataFrame({"a": ["x", " ", None, "y"], "b": [1.0, 2.0, np.nan, 4.0]})
    found = sdata.table(df).count_empty_cells_in(show="patterns").as_pandas()
    assert found["rows with this pattern"].tolist() == [2, 1, 1]
    with pytest.raises(SimplydataError):
        sdata.table(df).count_empty_cells_in(show="pattern of everything")


# ---------------------------------------------------------------- W06: answers on a scale (no R)
def test_answer_counts_percents_top_two_and_median():
    df = example_frame("course_feedback")
    found = sdata.table(df).count_each(columns=QUESTIONS, in_order=LEVELS, in_percent=True).as_pandas()  # owner, 2026-12-02, rank 11
    assert found["question"].tolist() == QUESTIONS
    for _, row in found.iterrows():
        x = df[row["question"]].dropna()
        counts = x.value_counts().reindex(LEVELS, fill_value=0)
        assert [row[lv] for lv in LEVELS] == counts.tolist()
        assert row["answers"] == len(x)
        assert row["percent agree"] == pytest.approx(counts["agree"] * 100 / len(x))
        assert row["percent in top two"] == pytest.approx(x.isin(LEVELS[-2:]).mean() * 100)
        places = x.map({v: i for i, v in enumerate(LEVELS)}).to_numpy()
        assert row["median answer"] == LEVELS[int(np.quantile(places, 0.5, method="inverted_cdf"))]


def test_answers_need_in_order_and_refuse_unknown_answers():
    t = sdata.table(sdata.get_example("course_feedback"))
    with pytest.raises(SimplydataError, match="in_order="):
        t.count_each(columns=["teaching"])
    with pytest.raises(SimplydataError, match="not in in_order="):
        t.count_each(columns=["teaching"], in_order=LEVELS[:4])
    with pytest.raises(SimplydataError, match="at least 3"):
        t.count_each(columns=["teaching"], in_order=["no", "yes"])
    with pytest.raises(SimplydataError, match="interval="):
        t.count_each(columns=["teaching"], in_order=LEVELS, interval=95)


def test_the_median_answer_matches_r_quantile_type_1_and_the_old_count_each_still_works(capsys):
    t = sdata.table(pd.DataFrame({"q": ["no", "no", "maybe", "yes"]}))
    found = t.count_each(columns=["q"], in_order=["no", "maybe", "yes"]).as_pandas()
    assert found["median answer"][0] == "no"  # quantile(c(1, 1, 2, 3), 0.5, type = 1) is 1
    out = sdata.table(sdata.get_example("fruit")).count_each("fruit", in_percent=True).as_pandas()  # owner, 2026-12-02, rank 11
    assert list(out.columns) == ["fruit", "count", "percent"]


def test_answer_bars_are_centred_on_the_middle_answer():
    df = example_frame("course_feedback")
    chart = sdata.chart(df).draw_answer_bars(columns=["teaching", "pace"], in_order=LEVELS)
    from simplydata._underneath.check import _axes_of, chart_facts

    facts = chart_facts(_axes_of(chart))
    bars = facts["bars"]
    assert len(bars) == 10
    p = df["teaching"].value_counts(normalize=True).reindex(LEVELS, fill_value=0) * 100
    middle = [b for b in bars if abs(b[2] - p["neutral"]) < 1e-9 and b[1] > 0.5]
    assert middle and middle[0][0] == pytest.approx(-p["neutral"] / 2)


def test_answer_colours_mirror_each_other():
    from simplydata.words.answer_charts import MIDDLE_COLOUR, answer_colours

    for k in (3, 4, 5, 6, 7):
        colours = answer_colours(k)
        assert len(colours) == k
        assert (MIDDLE_COLOUR in colours) == bool(k % 2)


# ---------------------------------------------------------------- V03: random assignments (R blockrand)
def test_assignments_are_blockrand_with_the_seed(needs_r):
    t = sdata.make_random_assignments(how_many=30, groups=["A", "B", "C"], in_blocks_of=[3, 6], with_seed=7)
    found = _r('set.seed(7, kind = "Mersenne-Twister", normal.kind = "Inversion", sample.kind = "Rejection"); '
               'b <- blockrand::blockrand(n = 30, num.levels = 3, levels = c("A", "B", "C"), block.sizes = c(1, 2)); '
               "list(g = as.character(b$treatment), s = b$block.size)", ("blockrand",))
    df = t.as_pandas()
    assert df["group"].tolist() == list(found["g"])
    assert df["block size"].tolist() == [int(v) for v in found["s"]]


def test_every_block_holds_every_group_equally_often(needs_r):
    df = sdata.make_random_assignments(how_many=50, groups=["A", "B"], for_each_of=["Bergen", "Oslo"],
                                       with_seed=3).as_pandas()
    assert set(df["list"]) == {"Bergen", "Oslo"}
    for (_, _), block in df.groupby(["list", "block"]):
        counts = block["group"].value_counts()
        assert len(counts) == 2 and counts.nunique() == 1 and len(block) == block["block size"].iloc[0]
    assert set(df["block size"]) <= {4, 6}
    assert (df.groupby("list").size() >= 50).all()


def test_the_first_line_says_the_count_is_for_all_the_lists_together(needs_r, capsys):
    """Book chapter 15 (2026-12-16): "84 assignments ... for each of Bergen and Oslo" read as 84 in each list."""
    df = sdata.make_random_assignments(how_many=40, groups=2, for_each_of=["Bergen", "Oslo"], with_seed=1).as_pandas()
    text = capsys.readouterr().out
    assert f"{len(df)} assignments to A and B in 2 lists, one for each of Bergen and Oslo, in random blocks" in text
    sdata.make_random_assignments(how_many=8, groups=2, for_each_of=["Bergen"], with_seed=1)
    assert "assignments to A and B for Bergen, in random blocks" in capsys.readouterr().out


def test_assignments_printout_names_r_3_6_0_and_does_not_promise_unguessable_blocks(needs_r, capsys):
    """Book chapter 15 fix round (2026-12-17): the note printed the running R as the lower bound ("R 4.6.2 or newer")
    and said random block sizes make the end of a block impossible to guess."""
    sdata.make_random_assignments(how_many=40, groups=2, with_seed=1)
    text = capsys.readouterr().out
    assert "with_seed=1 makes the same list again in R 3.6.0 or newer, where R's sample() works as here" in text
    assert "or newer (R's" not in text
    assert ("of random sizes, so the end of a block is hard to guess; in an open trial larger blocks are safer "
            "(Schulz & Grimes 2002), such as in_blocks_of=[6, 10].") in text
    assert "cannot be guessed" not in text


def test_assignments_refuse_bad_block_sizes_and_take_a_number_of_groups(needs_r):
    with pytest.raises(SimplydataError, match="multiple of the number of groups"):
        sdata.make_random_assignments(how_many=20, groups=3, in_blocks_of=[4])
    with pytest.raises(SimplydataError, match="how_many="):
        sdata.make_random_assignments(groups=2)
    df = sdata.make_random_assignments(how_many=8, groups=2, in_blocks_of=4, with_seed=1).as_pandas()
    assert set(df["group"]) == {"A", "B"} and list(df.columns) == ["number", "block", "block size", "group"]


# ---------------------------------------------------------------- V04 / V06: design tables (R agricolae)
def test_full_factorial_has_every_combination_repeats_times(needs_r):
    df = sdata.make_design_table({"temperature": [10, 20], "salinity": [30, 35], "dose": [0, 1, 2]}, repeats=2,
                                 with_seed=1).as_pandas()
    assert len(df) == 24 and sorted(df["plot"]) == list(range(1, 25))
    assert (df.groupby(["temperature", "salinity", "dose"]).size() == 2).all()
    # the standard order is R expand.grid() order: the first factor changes fastest
    first = df.loc[df["standard order"] == 2].iloc[0]
    assert (first["temperature"], first["salinity"], first["dose"]) == (20, 30, 0)
    assert df["temperature"].dtype.kind in "iu"


def test_randomised_blocks_hold_each_combination_once(needs_r):
    df = sdata.make_design_table({"temperature": [10, 20], "salinity": [30, 35]}, repeats=3,
                                 of_kind="randomised blocks", with_seed=2).as_pandas()
    assert (df.groupby(["block", "temperature", "salinity"]).size() == 1).all()
    assert sorted(df["block"].unique()) == [1, 2, 3]


def test_latin_square_has_each_level_once_in_every_row_and_column(needs_r):
    df = sdata.make_design_table({"variety": ["A", "B", "C", "D", "E"]}, of_kind="latin square",
                                 with_seed=5).as_pandas()
    assert len(df) == 25
    assert (df.groupby("row")["variety"].nunique() == 5).all()
    assert (df.groupby("column")["variety"].nunique() == 5).all()


def test_split_plot_puts_the_named_factor_on_whole_plots(needs_r):
    df = sdata.make_design_table({"variety": ["A", "B", "C"], "irrigation": ["dry", "wet"]}, repeats=2,
                                 of_kind="split plot", whole_plots="irrigation", with_seed=1).as_pandas()
    assert list(df.columns) == ["whole plot", "part of plot", "block", "irrigation", "variety"]
    assert (df.groupby("whole plot")["irrigation"].nunique() == 1).all()
    assert (df.groupby("whole plot")["variety"].nunique() == 3).all()


def test_design_table_refusals(needs_r):
    with pytest.raises(SimplydataError, match="one factor"):
        sdata.make_design_table({"a": [1, 2, 3], "b": [1, 2]}, of_kind="latin square")
    with pytest.raises(SimplydataError, match="whole_plots="):
        sdata.make_design_table({"a": [1, 2], "b": [1, 2]}, repeats=2, of_kind="split plot")
    with pytest.raises(SimplydataError, match="repeats="):
        sdata.make_design_table({"a": [1, 2]})
    with pytest.raises(SimplydataError, match="the table makes itself"):
        sdata.make_design_table({"block": [1, 2]}, repeats=2)
    with pytest.raises(SimplydataError):
        sdata.make_design_table({"a": [1, 2]}, repeats=2, of_kind="random everything")


def test_the_same_seed_gives_the_same_table(needs_r):
    a = sdata.make_design_table({"a": ["x", "y", "z"]}, repeats=3, with_seed=9).as_pandas()
    b = sdata.make_design_table({"a": ["x", "y", "z"]}, repeats=3, with_seed=9).as_pandas()
    pd.testing.assert_frame_equal(a, b)


# ---------------------------------------------------------------- W01 / W02: survey designs (R survey)
API_R = ('d <- survey::svydesign(ids = ~1, strata = ~stype, weights = ~pw, fpc = ~fpc, data = '
         'data.frame(stype, pw, fpc, api00, enroll, sch, awards, meals, ell)); ')


def _api():
    df = r_table("apistrat.csv")
    return dict(stype=df["stype"].to_numpy(dtype=object), pw=df["pw"].to_numpy(dtype=float),
                fpc=df["fpc"].to_numpy(dtype=float), api00=df["api00"].to_numpy(dtype=float),
                enroll=df["enroll"].to_numpy(dtype=float), sch=(df["sch.wide"] == "Yes").to_numpy(dtype=float),
                awards=df["awards"].to_numpy(dtype=object), meals=df["meals"].to_numpy(dtype=float),
                ell=df["ell"].to_numpy(dtype=float))


def test_survey_average_and_total_are_lumleys_numbers(needs_r):
    t = _schools()
    mean = t.find_average_of("score_2000").as_pandas().iloc[0]
    assert mean["score_2000"] == pytest.approx(662.287363, abs=5e-6)
    assert mean["standard error"] == pytest.approx(9.408941, abs=5e-6)  # Lumley 2010, the survey help: 662.29 (9.41)
    total = t.find_total_of("pupils").as_pandas().iloc[0]
    assert total["pupils"] == pytest.approx(3687178, abs=1)
    assert total["standard error"] == pytest.approx(114642, abs=1)
    found = _r(API_R + "m <- survey::svymean(~api00, d); ci <- confint(m, df = survey::degf(d)); "
                       "list(low = ci[1], high = ci[2])", ("survey",), **_api())
    assert mean["score_2000 95 % CI low"] == pytest.approx(float(found["low"][0]), rel=1e-10)
    assert mean["score_2000 95 % CI high"] == pytest.approx(float(found["high"][0]), rel=1e-10)
    assert mean["degrees of freedom"] == 197


def test_survey_groups_quantiles_and_percents_match_r(needs_r):
    t = _schools()
    by = t.find_average_of("score_2000", for_each_group_in="award").as_pandas()
    found = _r(API_R + "m <- survey::svyby(~api00, ~awards, d, survey::svymean); list(est = coef(m), se = survey::SE(m))",
               ("survey",), **_api())
    assert by["score_2000"].tolist() == pytest.approx(list(found["est"]), rel=1e-10)
    assert by["standard error"].tolist() == pytest.approx(list(found["se"]), rel=1e-10)
    med = t.find_median_of("score_2000").as_pandas().iloc[0]
    q = _r(API_R + 'q <- survey::svyquantile(~api00, d, quantiles = 0.5, qrule = "math", ci = TRUE, '
                   "df = survey::degf(d))$api00; list(q = q[1, 1], low = q[1, 2], high = q[1, 3])", ("survey",), **_api())
    assert (med["score_2000"], med["score_2000 95 % CI low"],
            med["score_2000 95 % CI high"]) == pytest.approx((float(q["q"][0]), float(q["low"][0]),
                                                                         float(q["high"][0])))
    pct = t.find_percent_of_rows_where("met_target", is_equal_to="yes").as_pandas().iloc[0]
    p = _r(API_R + 'p <- survey::svyciprop(~sch, d, method = "logit"); list(est = coef(p), ci = attr(p, "ci"))',
           ("survey",), **_api())
    assert pct["percent"] == pytest.approx(float(p["est"][0]) * 100, rel=1e-10)
    assert pct["percent 95 % CI low"] == pytest.approx(float(p["ci"][0]) * 100, rel=1e-10)
    assert round(pct["percent"], 1) == 82.8  # the survey help: 0.828 (0.775 to 0.871)


def test_survey_counts_models_and_tests_match_r(needs_r):
    t = _schools()
    count = t.count_rows().as_pandas().iloc[0]
    assert count["population count"] == pytest.approx(6194, abs=1e-3)
    share = t.count_rows(for_each_group_in="award", in_percent=True).as_pandas()
    assert share["percent"].sum() == pytest.approx(100)
    fit = t.explain("score_2000", using=["english_learners", "free_meals"]).as_pandas().set_index("term")
    assert fit.loc["free_meals", "estimate"] == pytest.approx(-3.1106, abs=5e-5)  # Lumley 2010 / survey help
    assert fit.loc["(Intercept)", "estimate"] == pytest.approx(823.8579, abs=5e-5)
    tt = t.compare_averages_of("score_2000", for_each_group_in="award").as_pandas().iloc[0]
    assert tt["t"] == pytest.approx(2.3036, abs=5e-5) and tt["degrees of freedom"] == 196
    chi = t.compare_counts_of("award", for_each_group_in="school_type").as_pandas().iloc[0]
    assert chi["F"] == pytest.approx(14.169, abs=5e-4)


def test_a_cluster_design_matches_lumleys_numbers(needs_r):
    df = r_table("apiclus1.csv")
    t = sdata.table(df)
    t.use_survey_design(weights="pw", clusters="dnum", population_sizes="fpc")
    mean = t.find_average_of("api00").as_pandas().iloc[0]
    assert mean["api00"] == pytest.approx(644.17, abs=0.005)  # Lumley 2010: 644.17 (23.54)
    assert mean["standard error"] == pytest.approx(23.54, abs=0.005)
    assert mean["degrees of freedom"] == 14


def test_other_statistics_words_refuse_under_a_survey_design(needs_r, capsys):
    t = _schools()
    with pytest.raises(SimplydataError, match="does not use survey designs"):
        t.find_standard_deviation_of("score_2000")
    with pytest.raises(SimplydataError, match="count_rows"):
        t.count_each("award")
    with pytest.raises(SimplydataError, match="takes only"):
        t.find_average_of("score_2000", interval=95)
    with pytest.raises(SimplydataError, match="two groups"):
        t.compare_averages_of("score_2000", for_each_group_in="school_type")
    t.show_first_rows(2)  # data words still work
    assert "a survey" in repr(t)
    t.keep_rows_where("pupils", is_above=500)
    with pytest.raises(SimplydataError, match="removing rows"):
        t.find_average_of("score_2000")
    t.undo()
    t.use_survey_design()
    assert "off" in capsys.readouterr().out
    assert t.find_average_of("score_2000") == pytest.approx(652.82)


def test_survey_design_refuses_empty_design_cells_and_bad_weights(needs_r):
    df = r_table("sampled_schools")
    bad = df.copy()
    bad.loc[3, "weight"] = np.nan
    with pytest.raises(SimplydataError, match="empty cell"):
        sdata.table(bad).use_survey_design(weights="weight")
    bad = df.copy()
    bad.loc[3, "weight"] = 0
    with pytest.raises(SimplydataError, match="above 0"):
        sdata.table(bad).use_survey_design(weights="weight")
    with pytest.raises(SimplydataError, match="one column name"):
        sdata.table(df).use_survey_design(clusters=["district", "school"])


def test_a_lonely_cluster_is_adjusted_with_a_note(needs_r, capsys):
    df = pd.DataFrame({"s": ["a", "a", "b", "c", "c"], "c": ["1", "2", "3", "4", "5"], "w": [2.0] * 5,
                       "y": [1.0, 2.0, 3.0, 4.0, 6.0]})
    t = sdata.table(df)
    t.use_survey_design(weights="w", strata="s", clusters="c")
    assert "only one cluster" in capsys.readouterr().out
    found = t.find_average_of("y").as_pandas().iloc[0]
    r = _r('options(survey.lonely.psu = "adjust"); d <- survey::svydesign(ids = ~c, strata = ~s, weights = ~w, '
           "data = data.frame(s, c, w, y), nest = TRUE); m <- survey::svymean(~y, d); list(se = survey::SE(m))",
           ("survey",), s=df["s"].to_numpy(dtype=object), c=df["c"].to_numpy(dtype=object),
           w=df["w"].to_numpy(dtype=float), y=df["y"].to_numpy(dtype=float))
    assert found["standard error"] == pytest.approx(float(np.ravel(r["se"])[0]), rel=1e-10)


def test_agricolae_leaves_r_formulas_working_for_other_words(needs_r):
    """agricolae imports AlgDesign, whose own model.matrix.formula broke R metafor's formulas for the rest of the
    session (combine_studies with subgroups); simplydata takes that method out again."""
    sdata.make_design_table({"a": [1, 2]}, repeats=2, with_seed=1)
    found = _r("fit <- metafor::rma(est, sei = sei, mods = ~ lev, method = 'EE'); list(b = as.numeric(fit$b))",
               ("metafor",), est=np.array([0.1, 0.3, 0.2, 0.5]), sei=np.array([0.1, 0.1, 0.2, 0.2]),
               lev=np.array(["a", "a", "b", "b"], dtype=object))
    assert len(np.ravel(found["b"])) == 2


# ---------------------------------------------------------------- independent review (fixed)
def test_sorting_or_reversing_a_survey_table_keeps_each_weight_with_its_row(needs_r):
    t = _schools()
    t.sort_by("score_2000")
    t.reverse_rows()
    assert t.find_average_of("score_2000").as_pandas().iloc[0]["score_2000"] == pytest.approx(
        662.287363, abs=5e-6)


def test_survey_model_with_a_column_named_like_an_internal_name(needs_r):
    df = r_table("sampled_schools").rename(columns={"free_meals": "y", "english_learners": "g"})
    t = sdata.table(df)
    t.use_survey_design(**DESIGN)
    fit = t.explain("score_2000", using=["g", "y"]).as_pandas().set_index("term")
    assert fit.loc["y", "estimate"] == pytest.approx(-3.1106, abs=5e-5)
    assert list(fit.index) == ["(Intercept)", "g", "y"]


def test_a_survey_table_can_still_start_a_chart_with_sdata_chart(needs_r):
    t = _schools()
    sdata.chart(t).draw_dots(x="free_meals", y="score_2000")


def test_grouped_survey_percents_use_the_design_degrees_of_freedom(needs_r):
    t = _schools()
    found = t.find_percent_of_rows_where("met_target", is_equal_to="yes", for_each_group_in="award").as_pandas()
    r = _r(API_R + 'm <- survey::svyby(~sch, ~awards, d, survey::svyciprop, vartype = "ci", method = "logit", '
                   "df = survey::degf(d)); list(low = m$ci_l, high = m$ci_u)", ("survey",), **_api())
    assert found["percent 95 % CI low"].tolist() == pytest.approx([v * 100 for v in np.ravel(r["low"])], rel=1e-9)
    assert found["percent 95 % CI high"].tolist() == pytest.approx([v * 100 for v in np.ravel(r["high"])], rel=1e-9)


def test_design_table_seed_zero_is_refused_and_plot_numbers_never_repeat(needs_r):
    with pytest.raises(SimplydataError, match="1 or more"):
        sdata.make_design_table({"a": [1, 2]}, repeats=2, with_seed=0)
    df = sdata.make_design_table({"v": list("ABCDEFGHIJKL")}, repeats=2, of_kind="randomised blocks",
                                 with_seed=1).as_pandas()
    assert df["plot"].tolist() == list(range(1, 25))
    sq = sdata.make_design_table({"v": list("ABCDEFGHIJ")}, of_kind="latin square", with_seed=1).as_pandas()
    assert sq["plot"].is_unique


def test_percent_of_groups_with_an_empty_group_value_on_two_columns():
    df = pd.DataFrame({"a": ["x", "x", None, None, "y", "y"] * 2, "b": ["p", "q"] * 6, "v": range(12)})
    t = sdata.table(df)
    t.keep_random_rows(percent=50, for_each_group_in=["a", "b"], with_seed=1)
    assert len(t) >= 4


def test_numeric_answers_with_an_empty_cell_still_match_in_order():
    df = pd.DataFrame({"q": [1, 2, 3, 4, 5, None, 4, 5]})
    found = sdata.table(df).count_each(columns=["q"], in_order=[1, 2, 3, 4, 5]).as_pandas().iloc[0]
    assert found["answers"] == 7 and found["5"] == 2


def test_long_scales_never_repeat_a_colour_next_to_another():
    from simplydata.words.answer_charts import answer_colours

    for k in range(3, 12):
        colours = answer_colours(k)
        assert all(a != b for a, b in zip(colours, colours[1:])), k


# ---------------------------------------------------------------- survey answers on unusual data
def _survey(data, fast, **more):
    t = sdata.table(pd.DataFrame({**data, **more}), fast=fast)
    t.use_survey_design(weights="w")
    return t


@pytest.mark.parametrize("fast", [False, True])
def test_a_survey_group_without_values_stays_empty(needs_r, capsys, fast):
    rng = np.random.default_rng(3)
    data = {"y": rng.normal(20, 4, 30), "g": np.repeat(["a", "b", "c"], 10), "w": rng.uniform(1, 5, 30)}
    data["y"][10:20] = np.nan  # no value in group b: R svyby(na.rm = TRUE) gives 0 with 0 to 0
    t = _survey(data, fast)
    kept = {k: v[data["g"] != "b"] for k, v in data.items()}
    kept["g"] = kept["g"].astype(object)
    for word, r_word in (("find_average_of", "svymean"), ("find_total_of", "svytotal")):
        capsys.readouterr()
        got = getattr(t, word)("y", for_each_group_in="g").as_pandas()
        out = capsys.readouterr().out
        want = _r("d <- survey::svydesign(ids = ~1, weights = ~w, data = data.frame(w, y, g)); "
                  f"m <- survey::svyby(~y, ~g, d, survey::{r_word}); as.numeric(coef(m))", ("survey",), **kept)
        assert got["g"].tolist() == ["a", "b", "c"]
        assert got["y"].tolist()[::2] == pytest.approx(list(want), rel=1e-10)
        assert got.loc[1, ["y", "standard error", "y 95 % CI low", "y 95 % CI high"]].isna().all()
        assert "b: empty" in out and 'Note: "y" has no filled value in the group "b"' in out
    assert np.isnan(t.find_median_of("y", for_each_group_in="g").as_pandas()["y"][1])
    percent = t.find_percent_of_rows_where("y", is_above=20, for_each_group_in="g").as_pandas()["percent"]
    assert np.isnan(percent[1]) and 0 < percent[0] < 100 and 0 < percent[2] < 100
    # rows are counted whatever "y" holds, as the ordinary count_rows() does
    counted = t.count_rows(for_each_group_in="g").as_pandas()["population count"]
    assert counted.tolist() == pytest.approx([data["w"][i:i + 10].sum() for i in (0, 10, 20)])


@pytest.mark.parametrize("fast", [False, True])
def test_a_survey_column_without_values_stays_empty(needs_r, capsys, fast):
    data = {"y": [np.nan] * 12, "g": ["a", "b"] * 6, "w": [2.0, 3.0, 4.0] * 4}
    t = _survey(data, fast)
    for word in ("find_average_of", "find_total_of", "find_median_of"):
        whole = getattr(t, word)("y").as_pandas()
        assert len(whole) == 1 and whole[["y", "y 95 % CI low", "y 95 % CI high"]].isna().all(axis=None)
        assert 'Note: "y" has no filled value' in capsys.readouterr().out
        groups = getattr(t, word)("y", for_each_group_in="g").as_pandas()
        assert groups["g"].tolist() == ["a", "b"] and groups["y"].isna().all()
        assert 'in the groups "a" and "b"' in capsys.readouterr().out


@pytest.mark.parametrize("fast", [False, True])
@pytest.mark.parametrize("y", [[2.0, 2.0], [0.1 + 0.2, 0.3], [2.0, 3.0]])
def test_survey_averages_of_constant_values_stop_as_the_ordinary_word(needs_r, fast, y):
    # R svyttest() gives a difference of -2.2e-17 with p < 0.0001 for the first two
    data = {"y": y * 6, "g": ["a", "b"] * 6, "w": [2.0, 3.0, 4.0] * 4}
    for t in (sdata.table(pd.DataFrame(data), fast=fast), _survey(data, fast)):
        with pytest.raises(SimplydataError, match='Every value is the same within "a" and "b"'):
            t.compare_averages_of("y", for_each_group_in="g")


@pytest.mark.parametrize("fast", [False, True])
def test_a_survey_comparison_with_an_empty_group_stops_with_advice(needs_r, fast):
    data = {"y": [1.0, np.nan, 2.0, np.nan] * 3, "g": ["a", "b"] * 6, "w": [2.0, 3.0, 4.0] * 4}
    with pytest.raises(SimplydataError, match='"b" has no filled "y"'):
        _survey(data, fast).compare_averages_of("y", for_each_group_in="g")


@pytest.mark.parametrize("fast", [False, True])
def test_survey_models_of_a_constant_column_stop(needs_r, fast):
    # R svyglm() gives a slope of 1e-17 with p < 0.0001
    more = {"x": range(12), "w": [2.0, 3.0, 4.0] * 4}
    for outcome, y in (("numbers", [2.0] * 12), ("numbers", [0.1 + 0.2, 0.3] * 6), ("counts", [2] * 12)):
        with pytest.raises(SimplydataError, match="the same"):
            _survey({"y": y}, fast, **more).explain("y", using=["x"], outcome=outcome)
    with pytest.raises(SimplydataError, match='exactly 2 different values; it has only "yes"'):
        _survey({"y": ["yes"] * 12}, fast, **more).explain("y", using=["x"], outcome="yes or no")


@pytest.mark.parametrize("fast", [False, True])
def test_survey_model_terms_keep_their_own_names(needs_r, capsys, fast):
    rng = np.random.default_rng(5)
    n = 80
    grade = rng.choice(["1", "2", "3"], n).astype(object)
    y, w = rng.normal(50, 5, n) + 3 * (grade == "3"), rng.uniform(1, 4, n)
    fit = _survey({"y": y, "grade": grade, "w": w}, fast).explain("y", using=["grade"]).as_pandas().set_index("term")
    want = _r("d <- survey::svydesign(ids = ~1, weights = ~w, data = data.frame(w, y, grade)); "
              "as.numeric(coef(survey::svyglm(y ~ grade, design = d)))", ("survey",), y=y, w=w, grade=grade)
    assert list(fit.index) == ["(Intercept)", "grade2", "grade3"]
    assert fit["estimate"].tolist() == pytest.approx(list(want), rel=1e-9)
    assert "for grade 2 against 1" in capsys.readouterr().out


@pytest.mark.parametrize("fast", [False, True])
def test_empty_text_cells_are_no_group_of_their_own_in_a_survey_model(needs_r, fast):
    # on pandas they were a group called "nan"
    rng = np.random.default_rng(1)
    y, g = rng.normal(size=30), rng.choice(["a", "b"], 30).astype(object)
    g[:6] = np.nan
    fit = _survey({"y": y, "g": g, "w": [2.0] * 30}, fast).explain("y", using=["g"]).as_pandas()
    want = _r("d <- survey::svydesign(ids = ~1, weights = ~w, data = data.frame(w = rep(2, 30), y, g)); "
              "as.numeric(coef(survey::svyglm(y ~ g, design = d)))", ("survey",), y=y,
              g=np.array([None if isinstance(v, float) else v for v in g], dtype=object))
    assert fit["term"].tolist() == ["(Intercept)", "gb"]
    assert fit["estimate"].tolist() == pytest.approx(list(want), rel=1e-9)


@pytest.mark.parametrize("fast", [False, True])
def test_a_survey_model_of_eleven_columns_never_swaps_names(needs_r, fast):
    # level "1" of the first column was printed under the name of the eleventh
    rng = np.random.default_rng(5)
    n = 80
    y, w = rng.normal(50, 5, n), rng.uniform(1, 4, n)
    first = rng.choice(["0", "1"], n).astype(object)
    others = {f"c{i}": rng.normal(size=n) for i in range(2, 12)}
    y = y + 4 * (first == "1") + 2 * others["c11"]
    fit = _survey({"y": y, "kind": first, **others, "w": w}, fast).explain("y", using=["kind", *others])
    fit = fit.as_pandas().set_index("term")
    want = _r("x <- data.frame(w, y, kind, " + ", ".join(others) + "); "
              "d <- survey::svydesign(ids = ~1, weights = ~w, data = x); "
              "m <- survey::svyglm(y ~ kind + " + " + ".join(others) + ", design = d); ci <- confint(m); "
              "list(names = names(coef(m)), est = as.numeric(coef(m)), low = as.numeric(ci[, 1]))", ("survey",),
              y=y, w=w, kind=first, **others)
    assert list(fit.index) == [str(v) for v in want["names"]] == ["(Intercept)", "kind1", *others]
    assert fit["estimate"].tolist() == pytest.approx(list(want["est"]), rel=1e-9)
    assert fit["95 % CI low"].tolist() == pytest.approx(list(want["low"]), rel=1e-9)


@pytest.mark.parametrize("fast", [False, True])
def test_survey_models_name_a_column_that_svyglm_leaves_out(needs_r, fast):
    rng = np.random.default_rng(2)
    data = {"y": rng.normal(size=20), "x": rng.normal(size=20), "one": [4.0] * 20, "w": rng.uniform(1, 3, 20)}
    data["again"] = data["x"] * 2
    for extra in ("one", "again"):
        with pytest.raises(SimplydataError, match=f'cannot separate the effects of "{extra}"'):
            _survey(data, fast).explain("y", using=["x", extra])


def test_survey_words_stop_at_a_number_beside_the_same_text(needs_r):
    data = {"y": [10.0, 20.0] * 6, "g": [1, "1"] * 6, "h": ["a", "b", "b"] * 4, "yes": ["yes", "no", "no"] * 4,
            "w": [2.0] * 12}
    for call in (lambda t: t.find_average_of("y", for_each_group_in="g"),  # "1: 15 (95 % CI 15 to 15)"
                 lambda t: t.count_rows(for_each_group_in="g"),
                 lambda t: t.compare_counts_of("g", for_each_group_in="h"),
                 lambda t: t.explain("y", using=["g"])):
        with pytest.raises(SimplydataError, match="written the same way"):
            call(_survey(data, False))
    for option in ("strata", "clusters"):
        with pytest.raises(SimplydataError, match="written the same way"):
            sdata.table(pd.DataFrame(data)).use_survey_design(weights="w", **{option: "g"})


@pytest.mark.parametrize("fast", [False, True])
def test_survey_intervals_without_width_are_not_to_be_trusted(needs_r, capsys, fast):
    data = {"v": ["no"] * 10 + ["yes", "no"] * 5, "g": ["a"] * 10 + ["b"] * 10, "n": [0] * 10 + [1, 3] * 5,
            "w": [1.0, 2.0, 3.0, 2.0] * 5}
    t = _survey(data, fast)
    capsys.readouterr()
    got = t.find_percent_of_rows_where("v", is_equal_to="yes", for_each_group_in="g").as_pandas()
    out = capsys.readouterr().out
    assert got["percent 95 % CI high"][0] == pytest.approx(0, abs=1e-6)  # R svyciprop()'s own number
    assert 'none of the sampled rows in "a" meet this' in out and "not to be trusted" in out
    t.find_percent_of_rows_where("v", is_equal_to="yes")
    assert "not to be trusted" not in capsys.readouterr().out
    t.explain("v", using=["g"], outcome="yes or no")
    assert 'there is no yes in "g" a' in capsys.readouterr().out
    t.explain("n", using=["g"], outcome="counts")
    assert 'there is only 0 in "g" a' in capsys.readouterr().out


@pytest.mark.parametrize("fast", [False, True])
def test_survey_words_give_advice_where_r_stops(needs_r, fast):
    data = {"y": [1.0, 2.0, 4.0, 3.0] * 3, "x": [1.0, 5.0, 2.0] * 4, "g": ["a", "b"] * 6, "one": ["a"] * 12,
            "none": [np.nan] * 12, "small": [5.0] * 12, "w": [2.0, 3.0, 4.0] * 4}
    data["big"] = [np.inf] + data["y"][1:]
    t = _survey(data, fast)
    for call, words in ((lambda: t.explain("big", using=["x"]), '"big" holds 1 infinite value'),
                        (lambda: t.explain("y", using=["big"]), '"big" holds 1 infinite value'),
                        (lambda: t.compare_averages_of("big", for_each_group_in="g"), '"big" holds 1 infinite value'),
                        (lambda: t.explain("none", using=["x"]), "No row has a filled value"),
                        (lambda: t.explain("y", using=["one"]), "only one group"),
                        (lambda: t.compare_counts_of("one", for_each_group_in="g"), 'different values in "one"'),
                        (lambda: t.compare_counts_of("g", for_each_group_in="one"), 'different values in "one"'),
                        (lambda: t.count_rows(for_each_group_in="one", in_percent=True), 'only "a"')):
        with pytest.raises(SimplydataError, match=words):
            call()
    frame = pd.DataFrame(data)
    with pytest.raises(SimplydataError, match="population has 5 rows, but 12 were sampled"):
        sdata.table(frame, fast=fast).use_survey_design(weights="w", population_sizes="small")
    with pytest.raises(SimplydataError, match='"one" has only one cluster'):
        sdata.table(frame, fast=fast).use_survey_design(weights="w", clusters="one")


def _small_survey(**design):
    y = [3.0, 1.0, 4.0, 1.5, 5.0, 9.0, 2.0, 6.0, 5.5, 3.5, 5.0, 8.0]
    table = sdata.table({"y": y, "c": ["k1"] * 6 + ["k2"] * 6, "s": ["s1"] * 6 + ["s2"] * 6, "g": ["u", "v"] * 6,
                         "row": list(range(12))})
    return table.use_survey_design(**design)


def test_a_survey_without_degrees_of_freedom_says_so(needs_r, capsys):
    note = "Note: no degrees of freedom are left"
    words = [lambda t: t.find_average_of("y"), lambda t: t.find_median_of("y"), lambda t: t.count_rows(for_each_group_in="g"),
             lambda t: t.find_percent_of_rows_where("y", is_above=4), lambda t: t.count_rows(for_each_group_in="g", in_percent=True),
             lambda t: t.explain("y", using=["g"]), lambda t: t.compare_averages_of("y", for_each_group_in="g")]
    for word in words:
        word(_small_survey(clusters="c", strata="s"))
        assert capsys.readouterr().out.count(note) == 1
        word(_small_survey(strata="s"))
        assert note not in capsys.readouterr().out


def test_a_survey_difference_says_lower_or_higher(needs_r, capsys):
    table = _small_survey(strata="s")
    out = table.compare_averages_of("y", for_each_group_in="g").as_pandas()
    difference = float(out["difference"][0])
    said = capsys.readouterr().out
    assert difference > 0 and "higher for v than for u (v minus u: " in said and "means lower" not in said
    turned = sdata.table({"y": [3.0, 1.0, 4.0, 1.5, 5.0, 2.0, 2.5, 0.5], "g": ["u", "v"] * 4, "s": ["s"] * 8})
    turned.use_survey_design(strata="s")
    capsys.readouterr()
    assert float(turned.compare_averages_of("y", for_each_group_in="g").as_pandas()["difference"][0]) < 0
    assert "lower for v than for u (v minus u: -" in capsys.readouterr().out


def test_levels_that_are_one_number_or_empty_are_refused(needs_r, capsys):  # 1 beside 1.0: two treatments both called 1
    for levels, said in (([1, 1.0], "the number 1 twice"), ([float("nan"), 2], "an empty name")):
        with pytest.raises(SimplydataError, match=said):
            sdata.make_design_table({"f": levels}, repeats=2, with_seed=1)
    assert len(sdata.make_design_table({"f": [1, 1.5]}, repeats=2, with_seed=1)) == 4
    sdata.make_random_assignments(how_many=1, groups=["a", "b"], in_blocks_of=2, with_seed=1)
    assert "1 place long" in capsys.readouterr().out
