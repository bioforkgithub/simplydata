"""Small faults in simplydata's own messages and tables: what is said and shown, never what is worked out."""

from __future__ import annotations

import numpy as np
import pytest

import simplydata as sdata


def said_by(capsys, call) -> str:
    capsys.readouterr()
    call()
    return capsys.readouterr().out


# ---- a rewriting that takes a gap away
@pytest.mark.parametrize("rewrite", ["make_simpler", "turn_into_product", "turn_into_partial_fractions"])
def test_a_rewriting_that_takes_a_gap_away_says_so(capsys, rewrite):
    formula = sdata.formula("(x**2 + x - 12)/(x - 3)")
    out = said_by(capsys, getattr(formula, rewrite))
    assert str(formula) == "x + 4"  # the answer stays SymPy's
    assert "Note: (x**2 + x - 12)/(x - 3) has no value at x = 3, but x + 4 has one there." in out


def test_a_gap_that_depends_on_another_letter_is_named(capsys):
    out = said_by(capsys, sdata.formula("(x**2 - y**2)/(x - y)").make_simpler)
    assert "has no value at x = y, but x + y has one there." in out


@pytest.mark.parametrize("text", ["(x**2 - 1)/(x - 2)", "sin(x)**2 + cos(x)**2", "2*x + 3*x", "1/x + 1/(x + 1)",
                                  "(x**2 - 1)/(x**2 + 1)", "log(x) + 1"])
def test_a_rewriting_that_keeps_its_gaps_says_nothing(capsys, text):
    assert "has no value at" not in said_by(capsys, sdata.formula(text).make_simpler)
    assert "has no value at" not in said_by(capsys, sdata.formula(text).turn_into_product)


# ---- sentences that ran together
def test_a_group_named_by_a_number_does_not_run_into_its_value(capsys):
    table = sdata.table({"house": [1, 1, 2], "marks": [4, 6, 7]})
    out = said_by(capsys, lambda: table.find_average_of("marks", for_each_group_in="house"))
    assert "1: 5, 2: 7." in out
    assert "2: 3, 3: 1" in said_by(capsys, lambda: sdata.table({"n": [2, 2, 2, 3]}).count_each("n"))
    named = sdata.table({"house": ["a", "b"], "marks": [5, 7]})
    assert "a 5, b 7." in said_by(capsys, lambda: named.find_average_of("marks", for_each_group_in="house"))


def test_a_summary_name_that_ends_in_a_number_does_not_run_into_its_value(capsys):
    table = sdata.table({"marks": [1, 3, 5, 9]})
    out = said_by(capsys, lambda: table.find_summary_of("marks", show=["central moment 2", "average"]))
    assert "central moment 2 = 8.75, average 4.5" in out


def test_columns_named_by_a_number_are_told_from_numbers_in_a_condition(capsys):
    table = sdata.table({"1st": [1, 2, 3], "2nd": [1, 5, 3]})
    out = said_by(capsys, lambda: table.keep_rows_where("`1st` == `2nd`"))
    assert 'Kept 2 of 3 rows where column "1st" is column "2nd".' in out


@pytest.mark.parametrize("columns, words", [("a", 'The column "a" now holds the totals.'),
                                            (["a", "b"], 'The columns "a" and "b" now hold the totals.')])
def test_a_summary_of_groups_leaves_the_table_as_it_was(capsys, columns, words):
    table = sdata.table({"g": ["x", "x"], "a": [1, 2], "b": [3, 4]})
    out = said_by(capsys, lambda: table.find_total_of(columns, for_each_group_in="g"))
    assert words in out
    assert table.count_rows() == 2  # the table itself is as it was


# ---- exact answers written plainly
def test_a_decimal_on_its_own_has_no_row_of_zeros(capsys):
    assert str(sdata.formula("4**0.5")) == "2.0"
    assert str(sdata.formula("0.1")) == "0.1"
    assert str(sdata.formula("x/3 + 0.5").put_in(x=3)) == "1.5"
    terms = sdata.formula("0.1*n").list_terms(between=[1, 3])
    assert list(terms.get_column("term exactly")) == ["0.1", "0.2", "0.3"]
    assert "00000" not in capsys.readouterr().out


def test_an_exact_answer_is_not_repeated_as_a_decimal(capsys):
    out = said_by(capsys, lambda: sdata.find_sum_of_series("2*k", between=[1, 3]))
    assert ": 12   (SymPy summation)" in out
    out = said_by(capsys, lambda: sdata.find_product_of_series("k", between=[1, 3]))
    assert ": 6   (SymPy product)" in out
    out = said_by(capsys, lambda: sdata.number_grid([[2, 1], [1, 2]]).find_determinant(exactly=True))
    assert "exactly: 3   (SymPy det" in out
    out = said_by(capsys, lambda: sdata.formula("12").find_value_at())
    assert "\nThe value of the formula: 12 " in out
    out = said_by(capsys, lambda: sdata.find_sum_of_series("1/k", between=[1, 3]))
    assert "11/6 (about 1.833333333)" in out  # a decimal that adds something is still said
    assert "sqrt(2) as a decimal: 1.414213562" in said_by(capsys, lambda: sdata.formula("sqrt(2)").find_value_at())


# ---- numbers too small for the decimal places asked for
@pytest.mark.parametrize("rows", [None, [0, 1, 2]])
@pytest.mark.parametrize("engine", ["pandas", "polars"])
def test_small_numbers_shown_as_zero_are_named(capsys, rows, engine):
    table = sdata.table({"mass": [9.1e-31, 0.0, 1.5, None], "n": [0, 1, 2, 3]}, fast=engine == "polars")
    out = said_by(capsys, lambda: table.show(rows=rows, with_decimals=2))
    assert "(1 number shown as 0 is not 0, only too small for 2 decimal places)" in out
    assert "shown as 0" not in said_by(capsys, lambda: table.show(rows=rows))
    whole = sdata.table({"mass": [0.0, 1.5]}, fast=engine == "polars")
    assert "shown as 0" not in said_by(capsys, lambda: whole.show(with_decimals=1))


# ---- advice that points the right way
def test_equations_without_a_start_are_told_of_exactly():
    with pytest.raises(sdata.SimplydataError, match="exactly=True") as info:
        sdata.solve(["x**2 + y**2 = 25", "x + y = 7"])
    assert "needs a start value for x and y" in str(info.value)
    assert sdata.solve(["x**2 + y**2 = 25", "x + y = 7"], exactly=True).count_rows() == 2  # the advice works


def test_a_tank_that_empties_is_told_how_to_stop():
    tank = dict(at_start={"h": 0.8}, between=[0, 2000])
    with pytest.raises(sdata.SimplydataError, match=r"stopped early at t = 10\d\d") as info:
        sdata.find_path_over_time("dh/dt = -0.0001/0.25*sqrt(2*9.8*h)", stop_when="h <= 0", **tank)
    assert 'stop_when="h <= 0.001"' in str(info.value)
    path = sdata.find_path_over_time("dh/dt = -0.0001/0.25*sqrt(2*9.8*h)", stop_when="h <= 0.001", **tank)
    assert path.get_column("h")[-1] == pytest.approx(0.001)


@pytest.mark.parametrize("text, rule", [("sqrt(6 - 2*x)/(x + 1)", "6 - 2*x >= 0"), ("1/sqrt(x - 1)", "x - 1 > 0"),
                                        ("log(x - 2)", "x - 2 > 0")])
def test_where_undefined_says_what_a_root_or_a_log_needs(capsys, text, rule):
    out = said_by(capsys, sdata.formula(text).find_where_undefined)
    assert f'The formula also needs {rule}: sdata.solve("{rule}", exactly=True)' in out
    assert sdata.solve(rule, exactly=True).count_rows() == 1  # the advice works


@pytest.mark.parametrize("text", ["1/(x**2 - 1)", "sqrt(x**2 + 1)/x", "(x - 1)**(1/3)", "log(x**2 + 1)"])
def test_where_undefined_without_a_need_says_nothing_more(capsys, text):
    assert "also needs" not in said_by(capsys, sdata.formula(text).find_where_undefined)


TOO_BIG = {
    "find_average_of": lambda t: t.find_average_of("mass"),
    "find_summary_of": lambda t: t.find_summary_of("mass"),
    "add_column": lambda t: t.add_column("twice", "mass * 2"),
    "draw_histogram": lambda t: sdata.chart(t).draw_histogram(x="mass"),
    "keep_rows_where": lambda t: t.keep_rows_where("mass", is_above=8),
    "keep_rows_where, between": lambda t: t.keep_rows_where("mass", is_between=[1, 9]),
    "keep_rows_where, written": lambda t: t.keep_rows_where("mass > 8"),
    "keep_rows_where, written equal": lambda t: t.keep_rows_where("mass == 7"),
}


@pytest.mark.parametrize("word", TOO_BIG)
def test_words_name_a_whole_number_too_big_for_its_column(word):
    table = sdata.table({"mass": [5972 * 10 ** 21 + 1, 7, None]})
    with pytest.raises(sdata.SimplydataError, match="too big for a column of whole numbers") as info:
        TOO_BIG[word](table)
    assert 'table.turn_into_numbers("mass")' in str(info.value)
    TOO_BIG[word](table.turn_into_numbers("mass"))  # the advice works


@pytest.mark.parametrize("masses", [[5972 * 10 ** 21 + 1, 7], [1.5, 5972 * 10 ** 21 + 1]])
def test_a_fast_table_names_a_whole_number_too_big_for_it(masses):
    with pytest.raises(sdata.SimplydataError, match="too big for a column of whole numbers") as info:
        sdata.table({"n": [1, 2], "mass": masses}, fast=True)
    assert '"mass"' in str(info.value) and "without fast=True first" in str(info.value)
    table = sdata.table({"n": [1, 2], "mass": masses}).turn_into_numbers("mass")  # the advice works
    assert list(sdata.table(table, fast=True).get_column("mass")) == [float(m) for m in masses]


@pytest.mark.parametrize("word", TOO_BIG)
def test_a_column_of_mixed_things_keeps_its_own_message(word):
    table = sdata.table({"mass": [5972 * 10 ** 21 + 1, "heavy"]})  # turn_into_numbers() could not read "heavy"
    with pytest.raises(sdata.SimplydataError) as info:
        TOO_BIG[word](table)
    assert "too big" not in str(info.value)


def test_a_whole_number_too_big_for_a_column_is_named():
    table = sdata.table({"mass": [5972 * 10 ** 21 + 1, 7]})
    with pytest.raises(sdata.SimplydataError, match="too big for a column of whole numbers") as info:
        table.change_unit_in("mass", to="g", recorded_in="kg")
    assert 'table.turn_into_numbers("mass")' in str(info.value)
    table.turn_into_numbers("mass").change_unit_in("mass", to="g", recorded_in="kg")  # the advice works
    assert table.get_column("mass")[1] == 7000


# ---- a note outside the axes
def _dots():
    return sdata.chart(sdata.table({"x": [1, 2, 3], "y": [4, 5, 6], "g": ["a", "a", "b"]})).draw_dots(x="x", y="y")


def test_a_note_outside_the_axes_is_said(capsys):
    said = 'Note: "far" is written at a place outside the axes'
    assert said in said_by(capsys, lambda: _dots().write_note("far", x=20, y=5).as_matplotlib())
    assert said in said_by(capsys, lambda: _dots().write_note("far", x=3, y=5).set_range_x(0, 2).as_matplotlib())
    page = sdata.put_side_by_side(_dots().write_note("far", x=20, y=5), _dots())
    assert said in said_by(capsys, page.as_matplotlib)


def test_a_note_that_can_be_seen_is_not_named(capsys):
    for chart in (_dots().write_note("near", x=2, y=5), _dots().write_note("far", x=20, y=5).set_range_x(0, 30),
                  _dots().write_note("corner", where="top left"),
                  _dots().write_note("near", x=1, y=4).draw_one_chart_for_each_group_in("g", same_x=False)):
        assert "outside the axes" not in said_by(capsys, chart.as_matplotlib)


# ---- a range where a list is taken
def test_one_from_each_takes_ranges_and_number_lists():
    listed = sdata.list_ways_to_choose(one_from_each=[[0, 1], [0, 1, 2]]).as_pandas()
    for groups in ([range(0, 2), range(0, 3)], [[0, 1], range(0, 3)],
                   [sdata.number_list([0, 1]), sdata.number_list([0, 1, 2])]):
        assert sdata.list_ways_to_choose(one_from_each=groups).as_pandas().equals(listed)
    assert sdata.list_ways_to_choose(one_from_each=[range(0, 8), range(0, 21)]).count_rows() == 168
    with pytest.raises(sdata.SimplydataError, match="needs two or more lists"):
        sdata.list_ways_to_choose(one_from_each=[range(0), range(3)])


@pytest.mark.parametrize("word", ["list_ways_to_choose", "list_ways_to_order"])
def test_out_of_takes_a_range(word):
    ways = getattr(sdata, word)
    assert ways(2, out_of=range(4)).as_pandas().equals(ways(2, out_of=[0, 1, 2, 3]).as_pandas())
    with pytest.raises(sdata.SimplydataError, match="this range has more"):
        ways(2, out_of=range(10 ** 30))


# ---- the limit of a formula with cases, where one case ends
LESS_OR_EQUAL = "Piecewise((8*x, x <= 20), (20*x, True))"
LESS = "Piecewise((8*x, x < 20), (20*x, True))"
THREE = "Piecewise((x, x < 1), (5, x <= 2), (x**2, True))"


@pytest.mark.parametrize("text, place, above, below", [
    (LESS_OR_EQUAL, 20, 400, 160), (LESS, 20, 400, 160), (THREE, 1, 5, 1), (THREE, 2, 4, 5),
    ("Piecewise((1, x**2 <= 400), (2, True))", 20, 2, 1), ("Piecewise((1, x**2 <= 400), (2, True))", -20, 1, 2),
    ("3 + Piecewise((1, x <= 0), (2, True))/2", 0, 4, 3.5), ("Piecewise((1/x, x > 0), (7, True))", 0, float("inf"), 7),
    ("Piecewise((1, 0.1*x <= 0.3), (2, True))", 3, 2, 1)])
def test_each_side_of_a_limit_has_its_own_case(text, place, above, below):
    formula = sdata.formula(text)
    assert formula.find_limit_as("x", goes_to=place, from_side="above") == above
    assert formula.find_limit_as("x", goes_to=place, from_side="below") == below
    with pytest.raises(sdata.SimplydataError, match="comes to different values from the two sides") as info:
        formula.find_limit_as("x", goes_to=place)
    assert "from above" in str(info.value) and "from below" in str(info.value)


@pytest.mark.parametrize("text, place, value", [
    ("Piecewise((2*x, x <= 3), (x + 3, True))", 3, 6), ("Piecewise((sin(x)/x, x > 0), (1, True))", 0, 1),
    ("Piecewise((sqrt(3 + 2*sqrt(2)), x < 1), (1 + sqrt(2), True))", 1, 1 + 2 ** 0.5),
    (LESS_OR_EQUAL, 5, 40), (LESS, 21, 420), ("Piecewise((1, sin(x) > 0), (2, True))", 1, 1),
    ("Piecewise((1, floor(x) > 2), (2, True))", 3.5, 1)])
def test_cases_that_meet_have_one_limit(capsys, text, place, value):
    formula = sdata.formula(text)
    assert formula.find_limit_as("x", goes_to=place) == pytest.approx(value)
    assert "from both sides" in capsys.readouterr().out


def test_a_formula_with_cases_has_a_limit_at_infinity():
    formula = sdata.formula("Piecewise((3 + 1/x, x <= 20), (1/x, True))")
    assert formula.find_limit_as("x", goes_to="infinity") == 0
    assert formula.find_limit_as("x", goes_to="-infinity") == 3


def test_a_limit_where_no_case_holds_or_a_letter_decides_is_not_a_number():
    with pytest.raises(sdata.SimplydataError, match="no case holds there"):
        sdata.formula("Piecewise((8*x, x < 20), (20*x, x > 21))").find_limit_as("x", goes_to=20)
    formula = sdata.formula("Piecewise((1, x < a), (2, True))")
    with pytest.raises(sdata.SimplydataError, match="depends on a") as info:
        formula.find_limit_as("x", goes_to=3)
    assert "formula.put_in(a=1)" in str(info.value)
    assert formula.put_in(a=5).find_limit_as("x", goes_to=3) == 1


# ---- points are named in the order of the table
@pytest.mark.parametrize("word, text", [("find_turning_points", "x**3 - 37.5*x**2 + 360*x"),
                                        ("find_turning_points", "x**4 - 200*x**2"),
                                        ("find_where_undefined", "1/((x - 10)*(x - 9)*(x + 2)*(x + 10))")])
def test_the_sentence_names_the_points_in_the_order_of_the_table(capsys, word, text):
    formula = sdata.formula(text)
    capsys.readouterr()
    table = getattr(formula, word)()
    named = capsys.readouterr().out.split(": ")[1].split("   (")[0]
    assert named.split(", ") == list(table.get_column("at exactly"))
    assert list(table.get_column("at")) == sorted(table.get_column("at"))


# ---- formulas with a sign between them
@pytest.mark.parametrize("sign", ["+", "-", "*", "/", "**"])
def test_formulas_with_a_sign_between_them_get_advice(sign):
    import operator

    join = {"+": operator.add, "-": operator.sub, "*": operator.mul, "/": operator.truediv, "**": operator.pow}[sign]
    left, right = sdata.formula("x + 2"), sdata.formula("sqrt(x)")
    for one, other, text in ((left, right, f"(x + 2) {sign} (sqrt(x))"), (left, 3, f"(x + 2) {sign} (3)"),
                             (3, left, f"(3) {sign} (x + 2)")):
        with pytest.raises(sdata.SimplydataError, match="one formula text") as info:
            join(one, other)
        assert isinstance(info.value, TypeError)  # as Python's own error was
        assert f'sdata.formula("{text}")' in str(info.value)
        sdata.formula(text)  # the advice can be copied
    for many in (np.array([1.0, 2.0]), sdata.number_list([1, 2])):
        for one, other in ((many, left), (left, many)):
            with pytest.raises(sdata.SimplydataError, match="one formula text"):
                join(one, other)


# ---- equations that contradict each other
@pytest.mark.parametrize("equations, find", [
    (["x - y = 50.5", "y - z = 30", "z - x = -70"], None), (["0.1*x + 0.2*y = 0.3", "0.1*x + 0.2*y = 0.4"], None),
    (["x - y = 50", "y - z = 30", "z - x = -70"], ["x", "y"])])
def test_equations_proved_to_contradict_each_other_have_no_solution(capsys, equations, find):
    out = said_by(capsys, lambda: sdata.solve(equations, for_letter=find, exactly=True))
    assert "there is no solution. The equations contradict each other" in out


def test_equations_that_another_letter_could_save_are_not_called_impossible(capsys):
    out = said_by(capsys, lambda: sdata.solve(["x + y = a", "x + y = 2"], for_letter=["x", "y"], exactly=True))
    assert "there is no solution" not in out  # a = 2 has solutions
    out = said_by(capsys, lambda: sdata.solve(["0.1*x + 0.2*y = 0.3", "0.2*x + 0.4*y = 0.6"], exactly=True))
    assert "there is no solution" not in out  # the same line twice


# ---- other spellings of a function
@pytest.mark.parametrize("name", ["atn", "arctg"])
def test_other_spellings_of_arctan_lead_to_arctan(name):
    table = sdata.table({"x": [0.1, 0.5]})
    for ask in (lambda: table.add_column("y", f"{name}(x)"), lambda: sdata.formula(f"{name}(x)"),
                lambda: table.keep_rows_where(f"{name}(x) > 1"), lambda: sdata.solve(f"{name}(x) = 1", start=1)):
        with pytest.raises(sdata.SimplydataError, match=r"it is written arctan\(\)") as info:
            ask()
        assert "Did you mean" not in str(info.value)


# ---- log2 beside log10
@pytest.mark.parametrize("engine", ["pandas", "polars"])
def test_log2_in_a_column_is_numpys(engine):
    values = [1.0, 8.0, 3.0, 2.0 ** 29, 1e-300]
    table = sdata.table({"x": values}, fast=engine == "polars").add_column("y", "log2(x)")
    assert list(table.get_column("y")) == list(np.log2(values))
    empty = sdata.table({"x": [0.0, -1.0]}, fast=engine == "polars")
    assert empty.add_column("y", "log2(x)").as_pandas()["y"].isna().all()  # as log10(x)


def test_log2_works_in_the_other_formula_texts():
    assert sdata.formula("log2(8)").find_value_at() == 3
    assert sdata.formula("log2(x)").find_value_at(x=[1, 8, 3]).as_numpy() == pytest.approx(np.log2([1, 8, 3]))
    assert sdata.solve("log2(x) = 3", between=[1, 20]).get_column("x")[0] == pytest.approx(8)


def test_log2_without_brackets_is_still_a_name():
    table = sdata.table({"log2": [1.0, 8.0]}).add_column("twice", "log2 * 2").add_column("y", "log2(log2)")
    assert list(table.get_column("twice")) == [2, 16] and list(table.get_column("y")) == [0, 3]
    assert str(sdata.formula("log2*2")) == "2*log2"
    assert sdata.solve("log2 * 2 = 8", start=1).get_column("log2")[0] == pytest.approx(4)
