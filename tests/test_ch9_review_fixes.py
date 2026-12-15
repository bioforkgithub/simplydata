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

Fix round (reviews of 2026-12-15):
P3  the row-order note also says that on a table sorted by group a flag can mean the rows of a group are alike, and
    points to grouped_by= (or robust_errors=). In "school" the flag reflects pupils of one school being alike.
P4  Harvey-Collier: statsmodels 0.15 linear_harvey_collier() takes its t-test from index 3 of the recursive residuals
    whatever the number of model values k, so it is wrong unless k = 3 (marks from hours on 161 rows: 2.72, p =
    0.007, against R lmtest::harvtest() 2.55, p = 0.012). The word now gives R harvtest's test (without R,
    statsmodels' recursive residuals from row k on with a one-sample t-test, the same test).
P5  check_model_of(outcome="yes or no") stopped with "R stopped with: ... 'breaks' are not unique" when many rows
    share one predicted chance (a model of group columns only): R performance::performance_hosmer() cannot cut them
    into 10 groups. The check now draws its pictures and says the test cannot be worked out.
P6  the Q-Q line of count models: with large counts the residuals are close to a bell curve, so the picture helps.
"""

import pandas as pd
import pytest

import simplydata as sdata


def _said(capsys) -> str:
    return " ".join(capsys.readouterr().out.split())


NOTE = ("Note: the Harvey-Collier test reads the rows in table order, so its answer can change when the table is "
        "sorted another way. If the table is sorted by group or by time, a flag may come from that order, not from "
        "the model's form. If the table is sorted by group, a flag can mean the rows of a group are alike: use "
        "grouped_by= (or robust_errors=). The RESET test, White's tests and the Lagrange multiplier test of linearity do not depend "
        "on the order of the rows.")


def test_a_flag_of_a_test_that_reads_the_rows_in_order_says_so(capsys):
    table = sdata.get_example("school")
    numbers = table.check_model_of("marks", using=["hours", "breakfast"], show="numbers")
    out = _said(capsys)
    assert "Harvey-Collier test (t): does a straight line fit?" in out, out
    assert NOTE in out, out
    # the number is still the Harvey-Collier test on the rows in table order (a model of 3 values, where statsmodels'
    # linear_harvey_collier is right too)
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
    assert ("2. normal Q-Q: for yes/no the residuals need not follow a bell curve, so dots off the line are no sign "
            "of a problem here (R draws the picture all the same);") in out, out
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


# ---------------------------------------------------------------- fix round (2026-12-15)
def test_no_note_when_sorted_by_is_given(capsys):
    frame = sdata.get_example("school").as_pandas()
    frame["row"] = [float(i) for i in range(len(frame))]  # the table's own order, named
    numbers = sdata.table(frame).check_model_of("marks", using=["hours", "breakfast"], sorted_by="row",
                                                show="numbers")
    out = _said(capsys)
    row = sdata.table(numbers).keep_rows_where("check", is_equal_to="Harvey-Collier test (t)")
    assert row.get_cell_at(row=0, column="p-value") < 0.05  # it still flags, in the order named
    assert "Harvey-Collier test (t): does a straight line fit?" in out, out
    assert "read the rows in table order" not in out and "reads the rows in table order" not in out, out


def test_the_note_names_two_tests_in_the_plural(capsys):
    # Northgate's days in date order, without sorted_by=: Goldfeld-Quandt and Rainbow both flag (as in chapter 9,
    # entry 4, where sorted_by="date" gives the same order)
    frame = sdata.get_example("shop").as_pandas()
    frame = frame[frame["shop"] == "Northgate"].sort_values("date", kind="stable").reset_index(drop=True)
    sdata.table(frame).check_model_of("sales", using=["customers"])
    out = _said(capsys)
    assert ("Note: the Goldfeld-Quandt test and Rainbow test read the rows in table order, so their answer can "
            "change when the table is sorted another way.") in out, out


def test_the_qq_line_of_a_count_model(capsys):
    table = sdata.get_example("school")
    table.check_model_of("days_absent", using=["hours"], outcome="counts")
    out = _said(capsys)
    assert ("2. normal Q-Q: for counts with large values the residuals are close to a bell curve, so the picture "
            "still helps; for small counts they need not follow one, so dots off the line are no sign of a problem "
            "there;") in out, out
    assert "for yes/no the residuals" not in out, out


def test_harvey_collier_of_a_one_column_model_equals_r_harvtest(capsys):
    # R 4.6.2: d <- school rows with marks, hours, sleep and days_absent; lmtest::harvtest(marks ~ hours, data = d)
    # gives HC = 2.5478366935695673 (df 158), p = 0.011793638116557592. statsmodels 0.15 linear_harvey_collier()
    # gives 2.72 (p = 0.0072): it starts its t-test at index 3 of the recursive residuals, one late for k = 2.
    frame = sdata.get_example("school").as_pandas().dropna(subset=["marks", "hours", "sleep", "days_absent"])
    numbers = sdata.table(frame.reset_index(drop=True)).check_model_of("marks", using=["hours"], show="numbers")
    row = sdata.table(numbers).keep_rows_where("check", is_equal_to="Harvey-Collier test (t)")
    assert row.get_cell_at(row=0, column="value") == pytest.approx(2.5478366935695673, rel=1e-9)
    assert row.get_cell_at(row=0, column="df") == 158
    assert row.get_cell_at(row=0, column="p-value") == pytest.approx(0.011793638116557592, rel=1e-9)
    assert "The Harvey-Collier test:" in _said(capsys)


def test_harvey_collier_with_r_is_r_harvtest(needs_r, capsys):
    from simplydata._r import r_call

    frame = sdata.get_example("school").as_pandas()
    numbers = sdata.table(frame).check_model_of("marks", using=["hours"], show="numbers")
    row = sdata.table(numbers).keep_rows_where("check", is_equal_to="Harvey-Collier test (t)")
    r = r_call("h <- lmtest::harvtest(y ~ x); c(unname(h$statistic), h$p.value)", packages=("lmtest",),
               y=frame["marks"].to_numpy(float), x=frame["hours"].to_numpy(float))
    assert row.get_cell_at(row=0, column="value") == pytest.approx(float(r[0]), rel=1e-12)
    assert row.get_cell_at(row=0, column="p-value") == pytest.approx(float(r[1]), rel=1e-12)
    assert "The Harvey-Collier test: R lmtest::harvtest()" in _said(capsys)


def test_hosmer_lemeshow_with_tied_predicted_chances_keeps_the_pictures(needs_r, capsys):
    # glm(passed ~ breakfast): two predicted chances only, so R performance::performance_hosmer() stops with
    # "'breaks' are not unique"; the check stopped with it before
    page = sdata.get_example("school").check_model_of("passed", using=["breakfast"], outcome="yes or no")
    out = _said(capsys)
    assert ("Note: the Hosmer-Lemeshow test cannot be worked out here: too many rows share the same predicted chance "
            "(the model gives 2 different ones) to cut the rows into 10 groups") in out, out
    assert "5. calibration:" in out and "Brier score" in out, out
    assert "hosmer" not in page._check_numbers and "brier" in page._check_numbers
