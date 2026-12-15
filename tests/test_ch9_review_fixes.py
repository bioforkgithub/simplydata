"""Regression tests for chapter 9 of the statistics book (checking, comparing and choosing models).

P1  check_model_of(): the Goldfeld-Quandt, Harvey-Collier and Rainbow tests read the rows in table order (statsmodels'
    own setting). In the manual's own example, "school" is sorted by school, and the Harvey-Collier test flags
    "does a straight line fit?" (p = 0.007), but with the rows sorted by hours it gives p = 0.60, and the RESET test,
    which does not depend on the order, gives p = 0.73. The flag comes from the order of the rows (the schools differ),
    not from the form of the model. The printout now says so when one of these three flags a problem without
    sorted_by=. The numbers themselves are unchanged (statsmodels').
P2  check_model_of(outcome="yes or no") and the count outcomes: picture 2 (normal Q-Q, as R plot(glm)) was read as
    "dots on the line mean the residuals follow a bell curve", but the residuals of yes/no and counts need not follow
    one (the check of a mixed model leaves the picture out for that reason). The printout now says so.
"""

import pandas as pd
import pytest

import simplydata as sdata


def _said(capsys) -> str:
    return " ".join(capsys.readouterr().out.split())


NOTE = ("Note: the Harvey-Collier test reads the rows in table order, so its answer can change when the table is "
        "sorted another way. If the table is sorted by group or by time, a flag may come from that order, not from "
        "the model's form. The RESET test, White's tests and the Lagrange multiplier test of linearity do not depend "
        "on the order of the rows.")


def test_a_flag_of_a_test_that_reads_the_rows_in_order_says_so(capsys):
    table = sdata.get_example("school")
    numbers = table.check_model_of("marks", using=["hours", "breakfast"], show="numbers")
    out = _said(capsys)
    assert "Harvey-Collier test (t): does a straight line fit?" in out, out
    assert NOTE in out, out
    # the number is still statsmodels' linear_harvey_collier on the rows in table order
    import statsmodels.formula.api as smf
    from statsmodels.stats.diagnostic import linear_harvey_collier

    frame = sdata.get_example("school").as_pandas()
    expected = linear_harvey_collier(smf.ols("marks ~ hours + breakfast", frame).fit()).pvalue
    row = sdata.table(numbers).keep_rows_where("check", is_equal_to="Harvey-Collier test (t)")
    assert row.get_cell_at(row=0, column="p-value") == pytest.approx(expected, abs=1e-12)
    assert expected < 0.05
    # the same test with the rows sorted by hours does not flag: the flag came from the order
    by_hours = frame.sort_values("hours", kind="stable").reset_index(drop=True)
    assert linear_harvey_collier(smf.ols("marks ~ hours + breakfast", by_hours).fit()).pvalue > 0.5


def test_the_qq_picture_of_a_yes_or_no_model_is_not_read_as_a_bell_curve(capsys):
    table = sdata.get_example("school")
    table.check_model_of("passed", using=["hours", "breakfast"], outcome="yes or no")
    out = _said(capsys)
    assert ("2. normal Q-Q: for yes/no and counts the residuals need not follow a bell curve, so dots off the line "
            "are no sign of a problem here (R draws the picture all the same);") in out, out
    assert "dots on the line mean the residuals follow a bell curve" not in out, out
    # a least-squares model keeps the bell curve reading
    table.check_model_of("marks", using=["hours", "breakfast"])
    assert "2. normal Q-Q: dots on the line mean the residuals follow a bell curve;" in _said(capsys)


def test_no_flag_no_note(capsys):
    frame = pd.DataFrame({"x": [float(i) for i in range(1, 41)]})
    frame["y"] = 2 * frame["x"] + [(-1) ** i * (1 + i % 3) for i in range(40)]
    sdata.table(frame).check_model_of("y", using=["x"], show="numbers")
    out = _said(capsys)
    assert "reads the rows in table order" not in out and "read the rows in table order" not in out, out
