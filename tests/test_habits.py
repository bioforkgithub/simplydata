"""Habits batch (2026-11-30): what statsmodels, R, SciPy and pandas users type first, from the user-guide walk-throughs.

1. A statsmodels or R formula where a word expects a column name ("marks ~ hours + C(class)",
   "Reaction ~ Days + (Days | Subject)") is read, the simplydata call it means is printed ("In simplydata words:
   ...") and that call runs, so the numbers are the call's numbers. A part simplydata cannot run stops before
   anything runs, says which part, and gives the closest simplydata call.
2. Result habits (res.params, res.pvalue, res.conf_int(), res.x, sol.t, summary(), a, b = ...) point to the
   column of the table that came back.
3. Option names a model fixes for you (REML=, ddf=, correction=, m=, ties=, it=, chains=, adjust=), the pandas
   names a beginner guesses, and help("pairs") point to what simplydata does.
Each test here failed before the batch (on 5e17e0f).
"""

from __future__ import annotations

import pytest

import simplydata as sdata
from simplydata._errors import MissingWordError, SimplydataError
from simplydata.table._base import PickingError


def _values(table) -> dict:
    """Every cell, with an empty number (NaN) written as None so that two NaN cells compare equal."""
    return {name: [None if isinstance(v, float) and v != v else v for v in values]
            for name, values in table._frame.to_dict(as_series=False).items()}


def _quiet(make):
    with sdata.hide_answer_lines():
        return make()


def _same_numbers(formula_call, simplydata_call, capsys, said):
    """The formula call prints the simplydata call and gives the same table as that call."""
    capsys.readouterr()
    got = formula_call()
    out = capsys.readouterr().out
    assert f"In simplydata words: {said}" in out, out[:400]
    want = _quiet(simplydata_call)
    assert _values(got) == _values(want)


def test_the_formula_words_agree():
    from simplydata._errors import _FORMULA_WORDS
    from simplydata._formula_reading import FORMULA_WORDS

    assert set(FORMULA_WORDS) == set(_FORMULA_WORDS)


# ---------------------------------------------------------------- 1. formulas: read, said back, run

def test_statsmodels_formula_in_explain(capsys):  # sm m01.01
    t = sdata.get_example("school")
    _same_numbers(lambda: t.explain("marks ~ hours + breakfast"),
                  lambda: t.explain("marks", using=["hours", "breakfast"]), capsys,
                  'table.explain("marks", using=["hours", "breakfast"])')


def test_c_of_a_text_column_is_the_group_column(capsys):  # sm m01.26, m01.25
    t = sdata.get_example("school")
    _same_numbers(lambda: t.explain("marks ~ hours + C(class)"),
                  lambda: t.explain("marks", using=["hours", "class"]), capsys,
                  'table.explain("marks", using=["hours", "class"])')
    _same_numbers(lambda: t.explain("marks", using=["hours", "C(class)"]),
                  lambda: t.explain("marks", using=["hours", "class"]), capsys,
                  'table.explain("marks", using=["hours", "class"])')


def test_right_hand_side_as_text_in_using(capsys):  # sm m01.02
    t = sdata.get_example("school")
    _same_numbers(lambda: t.explain("marks", using="hours + breakfast"),
                  lambda: t.explain("marks", using=["hours", "breakfast"]), capsys,
                  'table.explain("marks", using=["hours", "breakfast"])')


def test_interaction_and_dot(capsys):
    t = sdata.get_example("school")
    _same_numbers(lambda: t.explain("marks ~ hours * breakfast"),
                  lambda: t.explain("marks", using="hours * breakfast"), capsys,
                  'table.explain("marks", using="hours * breakfast")')
    small = sdata.table({"y": [1.0, 2.5, 2.9, 4.2, 5.1, 5.8, 7.4, 8.1], "a": [1, 2, 3, 4, 5, 6, 7, 8],
                         "b": [2.0, 1.0, 4.0, 3.0, 6.0, 5.0, 8.0, 7.5]})
    _same_numbers(lambda: small.explain("y ~ ."), lambda: small.explain("y", using=["a", "b"]), capsys,
                  'table.explain("y", using=["a", "b"])')


def test_formula_with_other_options_kept(capsys):  # sm m10.22 (explain_survival with event=)
    t = sdata.get_example("trial")
    _same_numbers(lambda: t.explain_survival("days ~ age + treatment", event="died"),
                  lambda: t.explain_survival(time="days", event="died", using=["age", "treatment"]), capsys,
                  'table.explain_survival(time="days", event="died", using=["age", "treatment"])')


def test_two_columns_on_the_left_are_a_manova(capsys):  # sm m14.28
    t = sdata.get_example("ability_tests")
    _same_numbers(lambda: t.compare_averages_of("x1 + x2 ~ school"),
                  lambda: t.compare_averages_of(["x1", "x2"], for_each_group_in="school"), capsys,
                  'table.compare_averages_of(["x1", "x2"], for_each_group_in="school")')


def test_compare_averages_of_and_compare_to_truth(capsys):  # R 11-e.05, 15-r.01
    t = sdata.get_example("school")
    _same_numbers(lambda: t.compare_averages_of("marks ~ breakfast"),
                  lambda: t.compare_averages_of("marks", for_each_group_in="breakfast"), capsys,
                  'table.compare_averages_of("marks", for_each_group_in="breakfast")')
    c = sdata.get_example("clinic")
    _same_numbers(lambda: c.compare_to_truth("infected ~ rapid_test"),
                  lambda: c.compare_to_truth("rapid_test", truth="infected"), capsys,
                  'table.compare_to_truth("rapid_test", truth="infected")')


def test_nested_groups(capsys):  # (1 | a/b), statsmodels' nested mixed model
    t = sdata.get_example("school")
    _same_numbers(lambda: t.explain("marks ~ hours + (1 | school/class)"),
                  lambda: t.explain("marks", using="hours", grouped_by=["school", "class"]), capsys,
                  'table.explain("marks", using="hours", grouped_by=["school", "class"])')


def test_one_sided_formulas_in_options(capsys):  # R 16-w.04, 18-s.01
    t = sdata.get_example("school")
    _same_numbers(lambda: t.find_model_averages_of("marks", for_each_group_in="class", using="~ hours + class"),
                  lambda: t.find_model_averages_of("marks", for_each_group_in="class", using=["hours", "class"]),
                  capsys, 'table.find_model_averages_of("marks", for_each_group_in="class", using=["hours", "class"])')


@pytest.mark.parametrize("call, part, closest", [
    (lambda t: t.explain("marks ~ hours - 1"), '"- 1": simplydata models always keep the intercept',
     'table.explain("marks", using="hours")'),
    (lambda t: t.explain("marks", using=["hours", "-1"]), '"- 1"', 'table.explain("marks", using=["hours"])'),
    (lambda t: t.explain("marks", using=["np.log(hours)"]), '"np.log(hours)"',
     'table.add_column("log_hours", formula="log(hours)")'),
    (lambda t: t.explain("marks", using=["hours", "I(hours**2)"]), '"I(hours**2)"',
     'table.add_column("hours_squared", formula="hours**2")'),
    (lambda t: t.explain("marks", using=["hours", "C(class, Treatment('red'))"]), "C(class, Treatment('red'))",
     'table.turn_into_categories("class", in_order=["red", "blue", "green"])'),
    (lambda t: t.explain("days_absent ~ hours | sleep"), '"| sleep"', 'outcome="counts with many zeros"'),
    (lambda t: t.compare_averages_of("marks ~ class * breakfast"), "two group columns",
     'table.explain("marks", using="class * breakfast", table_of_tests="type 2")'),
    (lambda t: t.compare_balanced_groups_of("breakfast ~ hours + sleep"), "the formula for the groups",
     'for_each_group_in="breakfast", allowing_for=["hours", "sleep"]'),
    (lambda t: t.compare_profiles_of("scores ~ class"), '"scores": columns= takes the list',
     'table.compare_profiles_of(columns=[...], for_each_group_in="class")'),
    (lambda t: t.find_variogram_of("log(marks) ~ 1", x="hours", y="sleep"), '"log(marks)"',
     'table.find_variogram_of("log_marks", x="hours", y="sleep")'),
])
def test_a_part_that_cannot_run_stops_and_gives_the_closest_call(call, part, closest, capsys):
    # sm m01.28, m01.31, m01.32, m01.35, m01.36, m04.30; R 13-p.08, 12-a.05 (without Error), 16-w.04, 19-p.02, 20-g.02
    t = sdata.get_example("school")
    before = t.get_column_names()
    capsys.readouterr()
    with pytest.raises(SimplydataError) as info:
        call(t)
    said = str(info.value)
    assert "as a formula, but cannot run this part of it" in said, said
    assert part in said and closest in said, said
    assert t.get_column_names() == before  # nothing ran, nothing was added
    assert "In simplydata words" not in capsys.readouterr().out


def test_formula_and_the_same_option_twice_is_refused():
    t = sdata.get_example("school")
    with pytest.raises(SimplydataError, match="already gives using="):
        t.explain("marks ~ hours", using=["sleep"])


def test_a_column_with_a_tilde_in_its_name_is_still_a_column(capsys):
    t = sdata.table({"a ~ b": [1.0, 2.0, 3.5, 4.1, 5.2, 6.8], "x": [1, 2, 3, 4, 5, 6]})
    _quiet(lambda: t.explain("a ~ b", using="x"))
    assert "In simplydata words" not in capsys.readouterr().out


# formulas whose words run in R (needs_r): the same numbers as the simplydata call
def test_lmer_formula_with_own_slope(needs_r, capsys):  # R 12-l.02
    t = sdata.get_example("school")
    _same_numbers(lambda: t.explain("marks ~ hours + (hours | school)"),
                  lambda: t.explain("marks", using="hours", grouped_by="school", own_slope_for="hours"), capsys,
                  'table.explain("marks", using="hours", grouped_by="school", own_slope_for="hours")')


def test_crossed_groups(needs_r, capsys):
    t = sdata.get_example("school")
    _same_numbers(lambda: t.explain("marks ~ hours + (1 | school) + (1 | class)"),
                  lambda: t.explain("marks", using="hours", grouped_by="school", crossed_with="class"), capsys,
                  'table.explain("marks", using="hours", grouped_by="school", crossed_with="class")')


def test_cbind_is_out_of(needs_r, capsys):  # R 12-l.21
    t = sdata.get_example("toxicity")
    _same_numbers(lambda: t.explain("cbind(dead, seedlings - dead) ~ concentration + (1 | dish)"),
                  lambda: t.explain("dead", using="concentration", outcome="yes or no", grouped_by="dish",
                                    out_of="seedlings"), capsys,
                  'table.explain("dead", using="concentration", outcome="yes or no", grouped_by="dish", '
                  'out_of="seedlings")')


def test_s_is_curve_for(needs_r, capsys):  # R 13-g.02
    t = sdata.get_example("school")
    _same_numbers(lambda: t.explain("marks ~ s(hours) + sleep"),
                  lambda: t.explain("marks", using=["hours", "sleep"], curve_for="hours"), capsys,
                  'table.explain("marks", using=["hours", "sleep"], curve_for="hours")')


def test_error_term_is_matched_by(needs_r, capsys):  # R 12-a.05
    t = sdata.get_example("culture")
    _same_numbers(lambda: t.compare_averages_of("density ~ hour + Error(flask/hour)"),
                  lambda: t.compare_averages_of("density", for_each_group_in="hour", matched_by="flask"), capsys,
                  'table.compare_averages_of("density", for_each_group_in="hour", matched_by="flask")')


# ---------------------------------------------------------------- 2. result habits

@pytest.fixture(scope="module")
def model():
    return _quiet(lambda: sdata.get_example("school").explain("marks", using=["hours", "breakfast"]))


@pytest.mark.parametrize("habit, column", [
    ("params", '"effect" column'), ("pvalues", '"p-value" column'), ("bse", '"standard error" column'),
    ("conf_int", '"95 % CI low" and "95 % CI high" columns'), ("tvalues", '"statistic" column'),
    ("fixef", '"effect" column'), ("confint", '"95 % CI low" and "95 % CI high" columns'),
])
def test_model_result_attributes_point_to_the_column(model, habit, column):  # sm m01.11-15, R 12-l.12
    with pytest.raises(MissingWordError) as info:
        getattr(model, habit)
    said = str(info.value)
    assert column in said and "result.get_column(" in said, said


def test_the_written_way_gives_the_values(model):
    assert model.get_cell_at(row=2, column="p-value") < 0.001


@pytest.mark.parametrize("habit, said", [
    ("summary", "result.show()"), ("rsquared", "printed in the sentence"), ("aic", "printed in the sentence"),
    ("f_test", "table.compare_models("), ("VarCorr", "printed in the sentence"),
])
def test_model_summary_habits(model, habit, said):  # sm m01.49, R 12-l.12, 15-v2.02
    with pytest.raises(MissingWordError) as info:
        getattr(model, habit)
    assert said in str(info.value), str(info.value)


def test_scipy_result_attributes():  # SciPy s03.06, s02.44, s11.14, s13.09
    with sdata.hide_answer_lines():
        smallest = sdata.find_where_smallest("(1-a)**2 + 100*(b-a**2)**2", start={"a": 1.3, "b": 0.7})
        path = sdata.find_path_over_time("dN/dt = 0.3*N", at_start={"N": 10}, between=[0, 5])
        test = sdata.get_example("marks").compare_average_to("marks", value=60)
        interval = sdata.table({"x": [2.1, 3.4, 1.9, 5.6, 4.4, 3.3, 2.8, 4.9]}).find_interval_of("x", "median")
    for result, habit, said in [(smallest, "x", '"a" and "b" columns'), (smallest, "fun", '"smallest value" column'),
                                (path, "t", '"time" column'), (path, "y", '"N" column'),
                                (test, "pvalue", '"p-value" column'),
                                (interval, "confidence_interval", '"median of x 95 % CI low"')]:
        with pytest.raises(MissingWordError) as info:
            getattr(result, habit)
        assert said in str(info.value), (habit, str(info.value))
        assert "swap_rows_and_columns" not in str(info.value)  # sol.t was pointed to the transpose


def test_a_plain_table_keeps_its_other_pointers():
    marks = sdata.get_example("marks")
    with pytest.raises(MissingWordError) as info:
        marks.params
    assert "result.get_column" not in str(info.value)


def test_unpacking_a_result_says_how_to_take_its_columns():  # SciPy s07.23, s09.11
    eigen = _quiet(lambda: sdata.number_grid([[1, 2], [3, 4]]).find_eigenvalues())
    with pytest.raises(PickingError) as info:
        values, imaginary = eigen
    assert "a, b = ... does not split it" in str(info.value)
    assert "eigenvalue, imaginary part" in str(info.value)


# ---------------------------------------------------------------- 3. option pointers, pandas guesses, help("pairs")

@pytest.mark.parametrize("call, said", [
    (lambda t: t.explain("marks", using="hours", grouped_by="school", REML=False), "fits a mixed model by REML"),
    (lambda t: t.explain("marks", using="hours", grouped_by="school", reml=False), "fits a mixed model by REML"),
    (lambda t: t.explain("marks", using="hours", grouped_by="school", ddf="Kenward-Roger"),
     'p_value_by="satterthwaite"'),
    (lambda t: t.explain("marks", using=["hours", "sleep"], empty_cells="multiple imputation", m=10), "20 times"),
    (lambda t: t.explain("marks", using=["hours", "sleep"], empty_cells="multiple imputation", n_imputations=10),
     "20 times"),
    (lambda t: t.explain("marks", using=["hours"], test_method="bayesian", chains=2), "4 chains of 2000"),
    (lambda t: t.explain("marks", using=["hours"], test_method="bayesian", iter=1000), "4 chains of 2000"),
    (lambda t: t.compare_counts_of("passed", for_each_group_in="breakfast", correction=False), "Yates' correction"),
    (lambda t: t.find_model_averages_of("marks", for_each_group_in="class", using=["hours"], adjust="bonferroni"),
     "Tukey's adjustment"),
    (lambda t: t.add_smoothed_column("smooth", from_column="marks", test_method="lowess", sorted_by="hours", it=3),
     "3 robustness steps"),
    (lambda t: sdata.get_example("trial").explain_survival(time="days", event="died", using=["age"],
                                                           ties="breslow"), "Efron's method"),
    (lambda t: sdata.get_example("culture").compare_averages_of("density", for_each_group_in="hour",
                                                                 matched_by="flask", correction="GG"),
     "Greenhouse-Geisser"),
])
def test_options_a_model_fixes_point_to_what_simplydata_does(call, said):
    t = sdata.get_example("school")
    with pytest.raises(SimplydataError) as info:
        call(t)
    assert "a name from another tool" in str(info.value) and said in str(info.value), str(info.value)


@pytest.mark.parametrize("guess, word", [
    ("applymap", "change_column"), ("resample", "find_total_of"), ("ewm", "add_smoothed_column"),
    ("add_columns", "add_column"), ("find_count_of", "count_rows"), ("find_range_of", "find_summary_of"),
    ("set_value", "change_column"), ("set_cell", "change_column"), ("set_cell_at", "change_column"),
    ("change_cell_at", "change_column"), ("change_value", "change_column"), ("sort_columns", "move_columns"),
    ("pairs", "compare_each_pair_of"),
])
def test_pandas_guesses_point_to_the_word(guess, word):
    with pytest.raises(MissingWordError) as info:
        getattr(sdata.get_example("marks"), guess)
    assert f"In simplydata this is table.{word}(" in str(info.value), str(info.value)


def test_sdata_options_points_to_show():
    with pytest.raises(MissingWordError, match=r"table\.show\(rows=50\)"):
        sdata.options


def test_the_pointed_examples_run():
    marks = sdata.get_example("marks")
    with sdata.hide_answer_lines():
        marks.change_column("hours", by_running=lambda row: row["hours"] + 1)
        assert marks.get_cell_at(row=1, column="hours") == pytest.approx(7.3)
        marks.change_column("marks", value=75, in_rows_where="name == 'Asha'")
        assert marks.get_cell_at(row=1, column="marks") == 75
        marks.find_summary_of("marks", show=["range"])
        marks.move_columns("marks", "hours", to="start")
        assert marks.get_column_names()[:2] == ["marks", "hours"]


def test_help_pairs_offers_both_words(capsys):
    sdata.help("pairs")
    out = capsys.readouterr().out
    assert "draw_all_pairs" in out and "compare_each_pair_of" in out, out[:600]
