"""Regression tests for chapter 10 of the statistics book (yes or no, counts, shares and ordered groups).

P1  explain(outcome="counts"): the note "only N rows for K effects; with fewer than 10 rows per effect the results are
    unstable" counted rows. A Poisson model's information grows with the counts, not with the rows: deaths in 24
    cells of age band and county (2,700 deaths in all) gave the note for 8 effects, although every interval is
    narrow and stable. The note now counts the events (the counts added up) for a Poisson model, as it already
    counts the rows in the smaller of yes and no for a yes-or-no model; a few small counts still get it.
P2  the notes on too few events said "for 1 effects"; they now say "for 1 effect".
P3  outcome="counts with any spread": alpha is read with its interval (see the test).
P4  (fix round) that interval followed 95 % whatever interval= asked for, and a standard error that could not be
    worked out would have printed "CI nan to nan" with "no clear sign".
P5  (fix round) show="risk ratios" and test_method="log-binomial" counted rows for the note on too few, not the rows in
    the smaller of yes and no: 200 rows with 5 yes got no note.
P6  (fix round) robust_errors= with link="cauchit" now says that R sandwich works from the expected information, and
    the quasi-Poisson test of a whole column says it is R drop1()'s F test, with the dispersion as deviance / df.
"""

import simplydata as sdata


def _said(capsys) -> str:
    return " ".join(capsys.readouterr().out.split())


def test_poisson_counts_events_not_rows(capsys):
    table = sdata.get_example("deaths_by_age")
    table.explain("deaths", using=["age_band", "county"], outcome="counts", time="person_years")
    said = _said(capsys)
    assert "rows for 8 effects" not in said
    assert "per effect the results are unstable" not in said


def test_poisson_with_few_events_still_gets_the_note(capsys):
    table = sdata.table({"count": [0, 1, 0, 2, 1, 0, 1, 0, 3, 0, 1, 0],
                         "x": [1.0, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12],
                         "z": [3.0, 1, 4, 1, 5, 9, 2, 6, 5, 3, 5, 8]})
    table.explain("count", using=["x", "z"], outcome="counts")
    said = _said(capsys)
    assert "the counts add up to only 9 for 2 effects" in said
    assert "with fewer than 10 per effect the results are unstable" in said


def test_one_effect_is_singular(capsys):
    table = sdata.table({"pair": [1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 8, 8],
                         "case": [1, 0] * 8,
                         "smoker": [1, 0, 1, 1, 0, 0, 1, 0, 0, 1, 1, 0, 1, 0, 0, 0]})
    table.explain("case", using=["smoker"], outcome="yes or no", matched_by="pair")
    said = _said(capsys)
    assert "for 1 effect;" in said and "1 effects" not in said
    school = sdata.get_example("school").keep_rows_where("school", is_equal_to="School A")
    school.explain("passed", using=["hours"], outcome="yes or no")
    said = _said(capsys)
    assert "for 1 effect;" in said and "1 effects" not in said


def test_one_effect_is_singular_in_the_rows_note(capsys):
    """P2, the third branch: "only N rows for 1 effect" (here a negative binomial on 8 rows)."""
    table = sdata.table({"count": [0, 3, 1, 7, 2, 12, 0, 9], "x": [1.0, 2, 3, 4, 5, 6, 7, 8]})
    table.explain("count", using=["x"], outcome="counts that vary a lot")
    said = _said(capsys)
    assert "only 8 rows for 1 effect;" in said and "1 effects" not in said


def test_generalised_poisson_alpha_near_0_is_not_called_more_spread(capsys):
    """P3: outcome="counts with any spread" said "the counts vary more than Poisson allows" from the sign of alpha
    alone (alpha 0.00445 for days absent from hours, as good as Poisson). It now gives alpha's Wald interval and
    says more or less only when the interval leaves 0 out."""
    table = sdata.get_example("school")
    table.explain("days_absent", using=["hours"], outcome="counts with any spread")
    said = _said(capsys)
    assert "vary more than Poisson allows" not in said
    assert "no clear sign that the counts vary more or less than Poisson allows" in said
    assert "Alpha 0.00445 (95 % CI " in said


def test_generalised_poisson_alpha_interval_follows_interval(capsys):
    """P4: the alpha line gives the level asked for in interval=."""
    table = sdata.get_example("school")
    table.explain("days_absent", using=["hours"], outcome="counts with any spread", interval=90)
    said = _said(capsys)
    assert "Alpha 0.00445 (90 % CI " in said
    assert "Alpha 0.00445 (95 % CI " not in said


def test_generalised_poisson_alpha_without_a_standard_error_prints_no_nan():
    """P4: a standard error that is not a number gives alpha without an interval or a verdict, not "CI nan"."""
    from simplydata.table.models_families import _alpha_line

    line = _alpha_line(0.2, None, float("nan"))
    assert "nan" not in line and "no clear sign" not in line and "more than Poisson allows" not in line
    assert line.startswith("Alpha 0.200")


def test_risk_ratios_count_the_rarer_answer_for_the_note(capsys):
    """P5: 200 rows, 5 of them yes, one column: the note on too few now counts the 5 rows of yes."""
    table = sdata.table({"yes": [1] * 5 + [0] * 195, "x": [float(i % 7) for i in range(200)]})
    table.explain("yes", using=["x"], outcome="yes or no", show="risk ratios")
    said = _said(capsys)
    assert "only 5 rows in the smaller of yes and no for 1 effect;" in said


def test_robust_cauchit_and_quasi_poisson_name_their_r_counterparts(capsys):
    """P6: the printouts say where R differs or which R test they are."""
    table = sdata.get_example("school")
    table.explain("passed", using=["hours"], outcome="yes or no", link="cauchit", robust_errors=True)
    said = _said(capsys)
    assert "R sandwich::vcovHC() works from the expected information instead" in said
    table = sdata.get_example("resistome")
    table.explain("blaTEM", using=["site"], outcome="counts (overdispersed)", time="reads")
    said = _said(capsys)
    assert 'site, all groups together: drop-one F test, as R drop1(test = "F"), the dispersion taken as deviance / df' \
        in said
