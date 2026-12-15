"""Regression tests for chapter 10 of the statistics book (yes or no, counts, shares and ordered groups).

P1  explain(outcome="counts"): the note "only N rows for K effects; with fewer than 10 rows per effect the results are
    unstable" counted rows. A Poisson model's information grows with the counts, not with the rows: deaths in 24
    cells of age band and county (2,700 deaths in all) gave the note for 8 effects, although every interval is
    narrow and stable. The note now counts the events (the counts added up) for a Poisson model, as it already
    counts the rows in the smaller of yes and no for a yes-or-no model; a few small counts still get it.
P2  the notes on too few events said "for 1 effects"; they now say "for 1 effect".
P3  outcome="counts with any spread": alpha is read with its interval (see the test).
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
    assert "1 effects" not in said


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
