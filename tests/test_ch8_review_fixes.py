"""Regression tests for chapter 8 of the statistics book (multiple regression, ANOVA tables and multiple imputation).

P1  explain() with an interaction ("class * breakfast"): the line above the effects says that each effect holds the
    other columns fixed, but the effect printed for a column inside the interaction holds only where the other columns
    of the interaction are at their first group (or 0), as R's coefficients do. The printout now says where; without
    an interaction it says nothing new. The numbers themselves are unchanged (they are R lm()'s).
"""

import pytest

import simplydata as sdata


def _said(capsys) -> str:
    return " ".join(capsys.readouterr().out.split())


def test_an_interaction_says_where_the_effects_of_its_columns_hold(capsys):
    table = sdata.get_example("school")
    result = table.explain("marks", using=["class * breakfast"])
    out = _said(capsys)
    assert ("Note: the model has an interaction, so the effect printed for a column inside it holds only where the "
            "other columns of the interaction are at the values named here, not over all the rows: "
            '"class" where "breakfast" is "no"; "breakfast" where "class" is "blue".') in out, out
    assert "find_model_averages_of() gives the averages of a group column over the other groups." in out
    # the effects are still R lm(marks ~ class * breakfast)'s: breakfast "yes" against "no" in class blue
    assert result.get_cell_at("breakfast (yes)", "estimate") == pytest.approx(5.875, abs=1e-9)


def test_a_number_column_in_an_interaction_is_taken_at_0(capsys):
    sdata.get_example("school").explain("marks", using=["hours * breakfast"])
    out = _said(capsys)
    assert '"hours" where "breakfast" is "no"; "breakfast" where "hours" is 0.' in out, out


def test_no_interaction_no_note(capsys):
    sdata.get_example("school").explain("marks", using=["hours", "breakfast", "class"])
    assert "the model has an interaction" not in _said(capsys)


def test_a_column_with_its_interaction_but_no_main_effect_of_the_other(capsys):
    # R's rule: hours + hours:breakfast codes breakfast by its contrast, so the hours slope is the one of "no"
    sdata.get_example("school").explain("marks", using=["hours", "hours : breakfast"])
    out = _said(capsys)
    assert 'not over all the rows: "hours" where "breakfast" is "no".' in out, out

