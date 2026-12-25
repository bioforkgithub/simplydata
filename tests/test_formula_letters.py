"""A formula made from another one keeps the letters of the one it came from, also where they have dropped out."""

import pytest

import simplydata as sdata

pytest.importorskip("sympy")


@pytest.mark.parametrize("made, value", [
    (lambda: sdata.formula("0.6*t").find_slope_formula(), 0.6),
    (lambda: sdata.formula("t**2").find_slope_formula(how_many_times=2), 2),
    (lambda: sdata.formula("3*t").find_slope_formula(step=1), 3),
    (lambda: sdata.formula("sin(t)**2 + cos(t)**2").make_simpler(), 1),
    (lambda: sdata.formula("(t + 1)**2 - t**2 - 2*t").turn_into_sum(), 1),
    (lambda: sdata.formula("t**2 + 5").find_taylor_series(up_to_power=1), 5),
    (lambda: sdata.formula("t**2 + 3").divide_by("t**2 + 3", show="quotient"), 1),
    (lambda: sdata.formula("t + 1").split_into_top_and_bottom()[1], 1),
    (lambda: sdata.formula("t*x").find_slope_formula(for_letter="x").put_in(x=2).find_slope_formula(), 1)])
def test_a_letter_that_dropped_out_still_takes_a_value(made, value):
    formula = made()
    assert formula.find_value_at(t=5) == value
    assert formula.find_value_at(t=[1, 2]).as_numpy().tolist() == [value, value]


def test_two_letters_one_of_them_dropped():
    slope = sdata.formula("a*t + t**2").find_slope_formula(for_letter="a")  # t
    assert slope.find_value_at(t=3) == slope.find_value_at(t=3, a=7) == 3
    assert slope.find_value_at(t=3, a=[1, 2]).as_numpy().tolist() == [3, 3]
    with pytest.raises(sdata.SimplydataError, match="needs a value for every letter; t has none"):
        slope.find_value_at(a=7)


def test_a_letter_that_was_never_there_still_stops():
    with pytest.raises(sdata.SimplydataError, match="x is not a letter of 5"):
        sdata.formula("5").find_value_at(x=2)
    with pytest.raises(sdata.SimplydataError, match=r"x is not a letter of 0\.6\. Its letters: t\."):
        sdata.formula("0.6*t").find_slope_formula().find_value_at(x=2)
    with pytest.raises(sdata.SimplydataError, match="t is not a letter of"):  # t has its value already
        sdata.formula("t*x").put_in(t=2).find_value_at(t=3, x=1)


def test_what_letters_are_said_to_be_holds_after_they_drop_out():
    slope = sdata.formula("2*t", letters_are={"t": "positive"}).find_slope_formula()
    assert slope.find_value_at(t=1) == 2
    with pytest.raises(sdata.SimplydataError, match="the formula says t is positive"):
        slope.find_value_at(t=-1)
